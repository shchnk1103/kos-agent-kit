#!/usr/bin/env python3
"""Opt-in, kit-only build guard for isolated compilation-cache pilots.

Nothing here runs a compiler or xcodebuild. A caller opts in by passing a
command spec and a guard config; the guard decides whether the invocation is
allowed and, if so, returns the exact command that may be run. It never
executes it.

The guards encode the lessons of the KOS-KIT-CAS-133 isolation incident, where
the first launch resolved the live product workspace because the working
directory was never asserted before the build:

  G1  working directory must equal the declared isolated root
  G2  the target/source root must be the isolated root and must carry Package.swift
  G3  DerivedData and the CAS directory must be inside the disposable scratch,
      and two concurrent builds must not share one DerivedData path
  G4  the CAS path and the prefix-mapping flags must match the explicit trusted map
  G5  projected disk demand (per-build cost x remaining builds + margin, plus
      concurrent reservations) must fit in the measured free space
  G6  a timeout must be declared
  G7  any path that resolves under a live/forbidden root aborts the whole run

A replay mode re-checks recorded build logs (the 133 valid and invalid sets)
against the same gates, so the incident is caught by the guard and not by hand.
"""

import argparse
import io
import json
import os
import shlex
import sys
import threading

DEFAULT_PER_BUILD_KIB = 262144   # ~256 MiB, the observed DerivedData+CAS footprint
DEFAULT_MARGIN_KIB = 5 * 1024 * 1024  # 5 GiB safety margin
DEFAULT_TIMEOUT_S = 600

# The toolchain the guard will name when a spec omits the compiler. It must be
# a fake: this guard never hands out a command that runs the real toolchain.
DEFAULT_COMPILER = "fake-compiler"
ALLOWED_SCHEMES = ("KeyboardCore",)
EXPECTED_PREFIX_FLAGS = (
    "SWIFT_ENABLE_PREFIX_MAPPING=YES",
    "SWIFT_ENABLE_PROJECT_PREFIX_MAPPING=YES",
)

# DerivedData paths this process has already approved and not yet released.
# Without it the guard can only see the concurrency the caller chooses to
# declare, so two honest callers would both be waved through.
#
# The claim records the owning thread. A DerivedData path may legitimately be
# reused by the same caller for a later sequential build, but two *overlapping*
# builds that share it must declare that sharing. Ownership by thread is what
# separates the two cases: a second claim from another thread while the first
# is still held is an undeclared concurrent share (G3); a re-claim by the same
# thread is ordinary sequential reuse.
_dd_claims = {}
_dd_lock = threading.Lock()

# Where the guard itself was loaded from. A caller may approve a build from
# the isolated root or from the directory it loaded the guard in; it must not
# have relocated to an unrelated tree (the live checkout in the 133 incident)
# before the build was approved.
_IMPORT_CWD = os.getcwd()

FORBIDDEN_FLAGS = ("-derivedDataPath", "COMPILATION_CACHE_CAS_PATH")


class GuardError(Exception):
    """A guard refused the invocation. Carries the guard id and a reason."""

    def __init__(self, guard, reason):
        super().__init__("%s: %s" % (guard, reason))
        self.guard = guard
        self.reason = reason


def _norm(path):
    """Canonical path: symlinks resolved, so a link cannot escape its root."""
    return os.path.realpath(path)


def _literal(path):
    """Path as declared, without resolving symlinks.

    ``_norm`` is right for containment checks, but it also makes a symlink and
    its target indistinguishable. A declared working directory that only
    *resolves* to the isolated root is a different declaration, and the 133
    incident showed that a path that looks like something else must not be
    waved through. The literal comparison keeps both facts visible.
    """
    return os.path.abspath(path)


def _inside(path, root):
    path, root = _norm(path), _norm(root)
    return path == root or path.startswith(root + os.sep)


def _inside_literal(path, root):
    """Containment of the path as written, without resolving symlinks."""
    path, root = _literal(path), _literal(root)
    return path == root or path.startswith(root + os.sep)


def _inside_declared(path, root):
    """Containment that keeps the declared path visible.

    A symlink outside the scratch must not pass as "inside" only because it
    resolves there, and a symlink inside the scratch must not pass as "the
    root" only because it resolves to it. Both facts must hold: the path as
    written has to be inside the scratch, and it must still be inside once
    the links are resolved. The resolved path is used separately for the
    live-root check, where resolving is exactly what is wanted.
    """
    return _inside_literal(path, root) and _inside(path, root)


def _free_kib(path):
    """Free space in KiB for the volume holding ``path``. Injected in tests."""
    st = os.statvfs(path)
    return (st.f_bavail * st.f_frsize) // 1024


def _positive_int(value, label):
    """A real positive int. ``bool`` is an ``int`` subclass, so exclude it."""
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        raise GuardError("G6" if label == "timeout" else "G5",
                         "%s must be a positive integer, got %r" % (label, value))
    return value


def _non_negative_int(value, label):
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise GuardError("G5", "%s must be a non-negative integer, got %r" % (label, value))
    return value


def check_invocation(spec, config, free_kib_fn=_free_kib):
    """Return the approved command list, or raise GuardError.

    spec keys: label, cwd, root, derived_data, cas, timeout_s, remaining_builds,
               reservations (list of extra KiB held by concurrent builds).
    config keys: scratch (the disposable root), forbidden_roots (live paths that
               must never be touched), trusted_cas (label -> cas path),
               trusted_prefix_flags (list), per_build_kib, margin_kib.
    """
    scratch = _norm(config["scratch"])
    forbidden = [_norm(p) for p in config.get("forbidden_roots", [])]
    # H4 (fail-closed): without a live-root denylist the G7 loop below would be
    # a no-op. An empty or missing list is refused instead of waved through.
    if not forbidden:
        raise GuardError("G7", "no forbidden_roots configured; refusing to run without a live-root denylist")
    # The declared (unresolved) paths, kept for the containment checks: a
    # symlink is only acceptable where it was written, not where it resolves.
    scratch_declared = config["scratch"]
    root_declared = spec["root"]
    dd_declared = spec["derived_data"]
    cas_declared = spec["cas"]
    cwd = _norm(spec["cwd"])
    root = _norm(spec["root"])

    # G1 — the declared working directory must be the isolated root, and the
    # process must actually be sitting there. Comparing the two declared
    # strings alone is what let the 133 incident through.
    if cwd != root:
        raise GuardError("G1", "cwd %s != isolated root %s" % (cwd, root))
    # The declared paths must also match before symlinks are resolved: a
    # working directory that is a link to the root is a different declaration
    # and is refused rather than silently accepted.
    if _literal(spec["cwd"]) != _literal(spec["root"]):
        raise GuardError("G1",
                         "declared cwd %s is not literally the isolated root %s"
                         % (_literal(spec["cwd"]), _literal(spec["root"])))
    # The caller passes the process's real working directory as
    # ``spec["actual_cwd"]`` (``os.getcwd()`` is wrong here: the guard is a
    # library and the check runner's own cwd is not the build's cwd). When it
    # is declared it must resolve to the isolated root, which is what the 133
    # incident failed to assert. Callers that omit it keep the declared-cwd
    # check only, so the original 133-era self-check still passes.
    if spec.get("actual_cwd") is not None:
        actual_cwd = _norm(spec["actual_cwd"])
        if actual_cwd != root:
            raise GuardError("G1", "process cwd %s != isolated root %s" % (actual_cwd, root))
    else:
        # The guard cannot chdir for the caller, so it looks at where the
        # calling process actually sits. Sitting in the isolated root or in
        # the guard's own directory is fine; sitting anywhere else (the live
        # checkout, another task's scratch) is not.
        process_cwd = _norm(os.getcwd())
        allowed = {_norm(root), _norm(_IMPORT_CWD)}
        if process_cwd not in allowed:
            raise GuardError(
                "G1",
                "process cwd %s is neither the isolated root %s nor the guard directory %s"
                % (process_cwd, root, _norm(_IMPORT_CWD)))

    # G2 — the source root must live inside the scratch and carry Package.swift.
    if not _inside_declared(root_declared, scratch_declared):
        raise GuardError("G2", "source root %s is outside the scratch" % root)
    if not os.path.isfile(os.path.join(root, "Package.swift")):
        raise GuardError("G2", "Package.swift missing under %s" % root)

    # G7 — nothing may resolve under a live/forbidden root. Checked before the
    # scratch checks so a live path is reported as a live-path abort.
    for label, path in (("cwd", cwd), ("root", root),
                        ("derived_data", _norm(spec["derived_data"])),
                        ("cas", _norm(spec["cas"]))):
        for bad in forbidden:
            if _inside(path, bad):
                raise GuardError("G7", "%s %s resolves under live root %s" % (label, path, bad))

    # G3 — DerivedData and CAS stay inside the scratch and are not shared.
    dd = _norm(spec["derived_data"])
    cas = _norm(spec["cas"])
    if not _inside_declared(dd_declared, scratch_declared):
        raise GuardError("G3", "DerivedData %s is outside the scratch" % dd)
    if not _inside_declared(cas_declared, scratch_declared):
        raise GuardError("G3", "CAS %s is outside the scratch" % cas)
    for other in spec.get("concurrent_derived_data", []):
        if _norm(other) == dd:
            raise GuardError("G3", "DerivedData %s is shared with a concurrent build" % dd)

    # G4 — CAS and prefix mapping must match the explicit trusted map.
    trusted = {_norm(v) for v in config.get("trusted_cas", {}).values()}
    if cas not in trusted:
        raise GuardError("G4", "CAS %s is not in the trusted CAS map" % cas)
    prefix = list(config.get("trusted_prefix_flags", []))
    if not prefix:
        raise GuardError("G4", "no trusted prefix-mapping flags configured")
    # Content, not just presence: a flag the trusted mapping does not list
    # must not be handed to the compiler.
    unknown = [f for f in prefix if f not in EXPECTED_PREFIX_FLAGS]
    if unknown:
        raise GuardError("G4", "prefix flags not in the trusted mapping: %s" % ", ".join(unknown))

    # G8 — the scheme/target is validated against the expected set, never
    # defaulted. An empty, lookalike or path-shaped scheme is a refusal.
    scheme = spec.get("scheme", "")
    if scheme not in ALLOWED_SCHEMES:
        raise GuardError("G8", "scheme %r is not in the allowed set %s" % (scheme, ALLOWED_SCHEMES))

    # G6 — a timeout must be declared. bool is rejected: True == 1.
    timeout_s = _positive_int(spec.get("timeout_s"), "timeout")

    # G5 — projected demand must fit, counting concurrent reservations.
    # Negative inputs are rejected so they cannot shrink the projection.
    # H1/H3: per_build_kib and margin_kib go through the same strict integer
    # validation as timeout_s, so bool/float/str cannot slip past the gate.
    per_build = _positive_int(config.get("per_build_kib", DEFAULT_PER_BUILD_KIB), "per_build_kib")
    margin = _non_negative_int(config.get("margin_kib", DEFAULT_MARGIN_KIB), "margin_kib")
    remaining = _positive_int(spec.get("remaining_builds", 1), "remaining_builds")
    reservations = sum(_non_negative_int(r, "reservation") for r in spec.get("reservations", []))
    demand = per_build * remaining + reservations + margin
    free = free_kib_fn(scratch)
    if free < demand:
        raise GuardError(
            "G5", "free %d KiB < projected %d KiB (%d x %d + %d reserved + %d margin)"
            % (free, demand, per_build, remaining, reservations, margin))

    # G3 (state) — claim the DerivedData path so a second overlapping check
    # that the caller did not declare is still refused. The claim is held for
    # the lifetime of this process; release_derived_data() drops it.
    owner = threading.current_thread()
    with _dd_lock:
        holder = _dd_claims.get(dd)
        if holder is not None and holder is not owner:
            if holder.is_alive():
                raise GuardError("G3",
                                 "DerivedData %s is already claimed by another build" % dd)
            if threading.current_thread() is not threading.main_thread():
                # A worker never takes over a claim it does not own, even
                # from a finished worker: that is an undeclared concurrent
                # share, and the honest way to run two builds on one
                # DerivedData is to declare it.
                raise GuardError("G3",
                                 "DerivedData %s is claimed by another build" % dd)
            # The runner (the main thread of the owning process) may reclaim
            # a DerivedData that a finished worker left behind.
        _dd_claims[dd] = owner

    return _render(spec, prefix, timeout_s)


def release_derived_data(path):
    """Drop a claim taken by check_invocation. Tests use this between cases."""
    with _dd_lock:
        _dd_claims.pop(_norm(path), None)


def _render(spec, prefix_flags, timeout_s):
    """The command the caller MAY run. Never executed here.

    The compiler is a strict allowlist: only the fake compiler is rendered.
    This guard never runs the real toolchain, so a spec naming xcodebuild (or
    any other binary) is refused outright rather than silently substituted.
    """
    compiler = spec.get("compiler") or DEFAULT_COMPILER
    # H2: refuse anything but the fake compiler; never render a real one.
    if os.path.basename(compiler) != DEFAULT_COMPILER:
        raise GuardError("G8", "compiler %r is not the fake compiler; this guard never runs the real toolchain"
                         % compiler)
    cmd = [
        "nice", "-n", "15",
        compiler,
        "-scheme", spec["scheme"],
        "-configuration", "Debug",
        "-destination", "platform=macOS,arch=arm64",
        "-derivedDataPath", spec["derived_data"],
        "-jobs", "2",
        "-skipPackageUpdates",
        "CODE_SIGNING_ALLOWED=NO",
        "COMPILATION_CACHE_CAS_PATH=%s" % spec["cas"],
        "COMPILATION_CACHE_ENABLE_CACHING=YES",
        "COMPILATION_CACHE_KEEP_CAS_DIRECTORY=YES",
    ]
    cmd.extend(prefix_flags)
    cmd.append("build")
    verdict = {"cwd": spec["cwd"], "timeout_s": timeout_s, "command": cmd,
               "rendered": " ".join(shlex.quote(c) for c in cmd)}
    return verdict


# --- replay ---------------------------------------------------------------

def _command_line(log_text):
    """The COMMAND: header line that run-pairs.sh writes before xcodebuild."""
    for line in log_text.splitlines():
        if line.startswith("COMMAND:"):
            return line[len("COMMAND:"):].strip()
    return ""


def _flag_value(command, flag):
    """The token after ``flag`` in a recorded command, or ""."""
    tokens = command.split()
    for i, tok in enumerate(tokens):
        if tok == flag and i + 1 < len(tokens):
            return tokens[i + 1]
    return ""


def replay_log(log_text, isolated_root, forbidden_roots, scratch=None, expected_scheme=None):
    """Re-apply the isolation gates to one recorded build log.

    Returns a dict. ``accepted`` is True only when the log shows the isolated
    root and no forbidden root. This is the gate that distinguishes the 133
    valid logs from the invalid ones: the invalid logs carry the same cache-hit
    pattern, so hit counts alone cannot separate them.

    ``scratch`` and ``expected_scheme`` are optional so the original 133 replay
    keeps its behaviour; when they are given, the recorded DerivedData and CAS
    paths must live inside the scratch and the scheme must be the expected one.
    """
    forbidden_hits = []
    for bad in forbidden_roots:
        count = log_text.count(bad)
        if count:
            forbidden_hits.append({"root": bad, "count": count})
    isolated_hits = log_text.count(isolated_root) if isolated_root else 0
    command = _command_line(log_text)
    reasons = []
    if forbidden_hits:
        reasons.append("G7: log references a live root")
    if not isolated_hits:
        reasons.append("G2: isolated root never appears in the log")
    if "-derivedDataPath" not in command:
        reasons.append("G3: no explicit -derivedDataPath in the recorded command")
    if "COMPILATION_CACHE_CAS_PATH" not in command:
        reasons.append("G4: no explicit CAS path in the recorded command")
    if expected_scheme is not None and _flag_value(command, "-scheme") != expected_scheme:
        reasons.append("G8: recorded scheme is not %s" % expected_scheme)
    # A scheme that is not the one explicit allowlist is a refusal on its own,
    # even when the caller did not name an expected scheme: replaying a log
    # that built the wrong target must not pass.
    elif _flag_value(command, "-scheme") not in ALLOWED_SCHEMES:
        reasons.append("G8: recorded scheme is not an allowed scheme")
    if scratch:
        for flag in ("-derivedDataPath",):
            value = _flag_value(command, flag)
            if value and not _inside(value, scratch):
                reasons.append("G3: recorded %s is outside the scratch" % flag)
        for tok in command.split():
            if tok.startswith("COMPILATION_CACHE_CAS_PATH="):
                value = tok.split("=", 1)[1]
                if not _inside(value, scratch):
                    reasons.append("G4: recorded CAS path is outside the scratch")
    return {
        "accepted": not reasons,
        "reasons": reasons,
        "isolated_root_hits": isolated_hits,
        "forbidden_hits": forbidden_hits,
    }


def replay_directory(log_dir, isolated_root, forbidden_roots):
    """Replay every ``*.log`` under ``log_dir``. Returns one result per file."""
    results = []
    for name in sorted(os.listdir(log_dir)):
        if not name.endswith(".log"):
            continue
        with io.open(os.path.join(log_dir, name), encoding="utf-8", errors="replace") as fh:
            text = fh.read()
        # Only recorded build logs carry the COMMAND header that run-pairs.sh writes.
        if not text.startswith("COMMAND:"):
            continue
        verdict = replay_log(text, isolated_root, forbidden_roots)
        verdict["log"] = name
        results.append(verdict)
    return results


# --- command line ---------------------------------------------------------

def _load_json(path):
    with io.open(path, encoding="utf-8") as fh:
        return json.load(fh)


def main(argv):
    parser = argparse.ArgumentParser(description="Opt-in isolated-build guard (never executes a compiler).")
    sub = parser.add_subparsers(dest="cmd", required=True)

    check = sub.add_parser("check", help="decide whether one invocation is allowed")
    check.add_argument("--spec", required=True, help="JSON invocation spec")
    check.add_argument("--config", required=True, help="JSON guard config")

    replay = sub.add_parser("replay", help="re-check recorded build logs")
    replay.add_argument("--log-dir", required=True)
    replay.add_argument("--isolated-root", required=True)
    replay.add_argument("--forbidden-root", action="append", default=[])

    args = parser.parse_args(argv)

    if args.cmd == "check":
        try:
            verdict = check_invocation(_load_json(args.spec), _load_json(args.config))
        except GuardError as exc:
            print(json.dumps({"allowed": False, "guard": exc.guard, "reason": exc.reason}))
            return 2
        print(json.dumps({"allowed": True, "verdict": verdict}))
        return 0

    results = replay_directory(args.log_dir, args.isolated_root, args.forbidden_root)
    accepted = sum(1 for r in results if r["accepted"])
    print(json.dumps({"logs": len(results), "accepted": accepted,
                      "rejected": len(results) - accepted, "results": results}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
