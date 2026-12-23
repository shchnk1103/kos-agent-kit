#!/usr/bin/env python3
"""Employee self-service scratch cleanup (CLEANUP-STAGE-6).

Only the registered task/batch's own scratch root is ever scanned or deleted.
The defaults are deliberately narrow:

  * dry-run unless ``--execute`` is given;
  * small batches (``--batch-size``), so a run can be paused between batches;
  * yield to the machine: pause and record the interruption point when the
    5-minute load average or the free disk crosses the configured gate;
  * a hard exclusion list: reports, sources, fixtures, unique patches,
    release evidence, roadmap/state files and recent (possibly unfinished)
    work are never candidates;
  * every deletion is preceded by a manifest (path, bytes, SHA-256, reason,
    task identity) and followed by an append-only log line.

State lives under ``<scratch-root>/.kos-self-cleanup/`` and is excluded from
cleanup itself:

    registration.json  task_id / batch_id / worktree / scratch root
    state.json         status, cursor, deleted items, last yield
    control.json       pause / resume / abort requests
    manifests/         one manifest per plan/run
    cleanup-log.jsonl  append-only action log

Usage:
    kos_self_cleanup.py register --task-id ID --batch-id ID --scratch-root DIR [--worktree DIR]
    kos_self_cleanup.py plan  [--state-dir DIR] [--stale-days N] [--json]
    kos_self_cleanup.py run   [--execute] [--batch-size N] [--max-load L] [--min-free-gib G]
    kos_self_cleanup.py pause | resume | abort | status

Exit codes:
    0 ok / planned ; 1 nothing to do ; 2 usage/IO/identity error ;
    3 yielded (load or space) ; 4 paused by control ; 5 aborted by control
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

STATE_DIRNAME = ".kos-self-cleanup"

# Whole directories that are regenerable build/cache residue inside a scratch.
CACHE_DIRS = {
    "__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache", ".cache",
    "DerivedData", ".build", "build", "dd", "tmp", "temp", "cas-cache",
    ".cas-cache",
}
CACHE_FILE_SUFFIXES = (".pyc", ".pyo", ".o", ".d", ".tmp", ".log", ".dSYM")
CACHE_FILE_NAMES = {".DS_Store"}

# Anything matching these is never a candidate, whatever its age or size.
PROTECTED_DIRS = {
    "reports", "instructions", "packets", "retention", "evidence", "release",
    "docs", "docs-reviews", "fixtures", "Fixtures", "sources", "Sources",
    STATE_DIRNAME,
}
PROTECTED_SUFFIXES = (".md", ".swift", ".c", ".h", ".m", ".mm", ".py", ".sh",
                      ".patch", ".diff", ".json", ".plist", ".strings", ".pbxproj")
PROTECTED_MARKERS = ("roadmap", "ROADMAP", "QUEUE.json", "PRIORITY", "CURRENT.json")
PROTECTED_RECENT_HOURS = 24.0


# --------------------------------------------------------------- state helpers

def state_dir_for(scratch_root: str) -> str:
    return os.path.join(os.path.abspath(os.path.expanduser(scratch_root)), STATE_DIRNAME)


def _read_json(path: str, default=None):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return default


def _write_json(path: str, data: dict) -> None:
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    os.replace(tmp, path)


def _append_log(state_dir: str, record: dict) -> None:
    with open(os.path.join(state_dir, "cleanup-log.jsonl"), "a", encoding="utf-8") as fh:
        fh.write(json.dumps(record, ensure_ascii=False) + "\n")


def _sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _tree_bytes_and_sha(path: str):
    """(bytes, sha256-over-sorted-relative-file-hashes) for a directory."""
    total = 0
    names = []
    for root, dirs, files in os.walk(path):
        dirs.sort()
        for name in sorted(files):
            full = os.path.join(root, name)
            if os.path.islink(full):
                continue
            try:
                total += os.path.getsize(full)
                names.append("%s %s" % (os.path.relpath(full, path), _sha256_file(full)))
            except OSError:
                continue
    return total, hashlib.sha256("\n".join(names).encode("utf-8")).hexdigest()


# --------------------------------------------------------------- registration

def _validate_owned_scratch_root(scratch_root: str) -> str:
    """Reject forbidden non-scratch roots (PM-LOG, live KOS dirs, worktrees, reports, etc.)."""
    if not scratch_root or ".." in scratch_root.split(os.sep):
        raise ValueError("scratch_root must not be empty or contain '..'")
    real = os.path.realpath(os.path.expanduser(scratch_root))
    parts = [p for p in real.split(os.sep) if p]
    forbidden_names = {
        "PM-LOG", "PM-SELF", "worktree", "worktrees", ".git",
        "reports", "instructions", "packets", "release", "evidence",
        "fixtures", "Fixtures", "sources", "Sources", "patches",
    }
    if parts and parts[-1] in forbidden_names:
        raise ValueError("refusing forbidden scratch_root target: %s" % parts[-1])
    for seg in ("PM-LOG", "PM-SELF"):
        if seg in parts:
            raise ValueError("refusing scratch_root inside %s" % seg)
    return real


def verify_plan_manifest(plan_path: str, expected_sha256: str | None,
                         registration: dict) -> dict:
    """Verify a plan manifest's SHA-256 and identity binding before restricted execute."""
    if not os.path.isfile(plan_path):
        raise ValueError("plan manifest not found: %s" % plan_path)
    actual_sha = _sha256_file(plan_path)
    if expected_sha256:
        if actual_sha.lower() != expected_sha256.strip().lower():
            raise ValueError(
                "plan manifest SHA-256 mismatch: expected %s got %s"
                % (expected_sha256.strip().lower(), actual_sha)
            )
    payload = _read_json(plan_path)
    if not isinstance(payload, dict):
        raise ValueError("plan manifest is not valid JSON object: %s" % plan_path)
    if payload.get("label") != "plan":
        raise ValueError("plan manifest label must be 'plan', got %r" % payload.get("label"))
    for key in ("task_id", "batch_id", "scratch_root"):
        if payload.get(key) != registration.get(key):
            raise ValueError(
                "plan manifest %s mismatch: %r != %r"
                % (key, payload.get(key), registration.get(key))
            )
    return {"path": os.path.abspath(plan_path), "sha256": actual_sha, "payload": payload}


def register(task_id: str, batch_id: str, scratch_root: str, worktree: str | None) -> dict:
    root = _validate_owned_scratch_root(scratch_root)
    if not os.path.isdir(root):
        raise OSError("scratch root is not a directory: %s" % root)
    state_dir = state_dir_for(root)
    os.makedirs(os.path.join(state_dir, "manifests"), exist_ok=True)
    reg_path = os.path.join(state_dir, "registration.json")
    existing = _read_json(reg_path)
    if existing and (existing.get("task_id") != task_id or existing.get("batch_id") != batch_id):
        raise ValueError(
            "refusing to re-register %s as %s/%s: it already belongs to %s/%s"
            % (state_dir, task_id, batch_id, existing.get("task_id"), existing.get("batch_id")))
    registration = {
        "task_id": task_id, "batch_id": batch_id, "scratch_root": root,
        "worktree": os.path.abspath(worktree) if worktree else None,
        "registered_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
    }
    _write_json(reg_path, registration)
    if _read_json(os.path.join(state_dir, "state.json")) is None:
        _write_json(os.path.join(state_dir, "state.json"),
                    {"status": "registered", "cursor": 0, "deleted": [],
                     "last_yield": None, "last_manifest": None})
    return registration


def _load_registration(state_dir: str) -> dict:
    reg = _read_json(os.path.join(state_dir, "registration.json"))
    if not reg:
        raise ValueError("no registration under %s — run 'register' first" % state_dir)
    return reg


# --------------------------------------------------------------- classification

def _is_protected(rel_path: str, mtime: float, now: float) -> str | None:
    """Return a protection reason, or None when the path may be considered."""
    parts = rel_path.split(os.sep)
    if any(part in PROTECTED_DIRS for part in parts[:-1]):
        return "protected_dir"
    if any(marker in rel_path for marker in PROTECTED_MARKERS):
        return "roadmap_or_state"
    if rel_path.endswith(PROTECTED_SUFFIXES):
        return "protected_suffix"
    if now - mtime < PROTECTED_RECENT_HOURS * 3600 and not _is_cache_like(rel_path):
        return "recent_possibly_unfinished"
    return None


def _is_cache_like(rel_path: str) -> bool:
    parts = rel_path.split(os.sep)
    if any(part in CACHE_DIRS for part in parts[:-1]):
        return True
    name = parts[-1]
    return name in CACHE_FILE_NAMES or name.endswith(CACHE_FILE_SUFFIXES)


def _cache_dir_at_top(rel_path: str) -> bool:
    return any(part in CACHE_DIRS for part in rel_path.split(os.sep))


def collect(scratch_root: str, stale_days: float = 7.0) -> dict:
    """Classify every FILE under the scratch (never a whole directory at a glance).

    F1 fix (CLEANUP-STAGE-6 review): a cache directory used to be deleted with
    shutil.rmtree() without looking inside, so a report, patch or fixture that
    happened to live under ``build/`` was deleted unseen.  Collect now walks the
    whole tree (cache directories included) and classifies file by file:
    protected paths are recorded in ``skipped`` with their reason, everything
    else is deleted individually.  Empty directories left behind are pruned
    afterwards.
    """
    root = os.path.abspath(scratch_root)
    now = time.time()
    cutoff = now - stale_days * 86400
    candidates: list[dict] = []
    skipped: list[dict] = []

    for current, dirs, files in os.walk(root):
        dirs.sort()
        if os.path.abspath(current) == os.path.join(root, STATE_DIRNAME):
            dirs[:] = []
            continue
        keep = []
        for name in dirs:
            full = os.path.join(current, name)
            rel = os.path.relpath(full, root)
            if os.path.islink(full):
                skipped.append({"path": rel, "reason": "symlink"})
                continue
            keep.append(name)
        dirs[:] = keep
        for name in sorted(files):
            full = os.path.join(current, name)
            rel = os.path.relpath(full, root)
            if os.path.islink(full):
                skipped.append({"path": rel, "reason": "symlink"})
                continue
            try:
                mtime = os.path.getmtime(full)
                size = os.path.getsize(full)
            except OSError:
                continue
            reason = _is_protected(rel, mtime, now)
            if reason:
                skipped.append({"path": rel, "reason": reason})
                continue
            if _is_cache_like(rel):
                candidates.append({"path": full, "kind": "file", "bytes": size,
                                   "sha256": _sha256_file(full), "reason": "cache_residue"})
            elif mtime < cutoff:
                candidates.append({"path": full, "kind": "file", "bytes": size,
                                   "sha256": _sha256_file(full),
                                   "reason": "stale_scratch_older_than_%gd" % stale_days})

    # Duplicates: only inside temp/cache-like locations, keep the first path.
    seen: dict[str, str] = {}
    kept = []
    for cand in candidates:
        rel = os.path.relpath(cand["path"], root)
        if _cache_dir_at_top(rel):
            key = cand["sha256"]
            if key in seen:
                cand["reason"] = "duplicate_of:" + os.path.relpath(seen[key], root)
            else:
                seen[key] = cand["path"]
        kept.append(cand)
    return {"scratch_root": root, "candidates": kept, "skipped": skipped}


def _prune_empty_dirs(root: str, candidate_paths: list[str]) -> list[str]:
    """Remove directories that became empty after the file-level deletions.

    Only parents of deleted candidates (and their ancestors up to, not
    including, the scratch root) are attempted; a directory still holding a
    skipped protected file is never empty and therefore untouched.
    """
    root_abs = os.path.abspath(root)
    removed: list[str] = []
    parents = {os.path.dirname(p) for p in candidate_paths}
    for parent in sorted(parents, key=len, reverse=True):
        cur = os.path.abspath(parent)
        while cur != root_abs and cur.startswith(root_abs + os.sep):
            if cur == os.path.join(root_abs, STATE_DIRNAME) or \
                    cur.startswith(os.path.join(root_abs, STATE_DIRNAME) + os.sep):
                break
            try:
                if os.listdir(cur):
                    break
                os.rmdir(cur)
            except OSError:
                break
            removed.append(os.path.relpath(cur, root_abs))
            cur = os.path.dirname(cur)
    return removed


# --------------------------------------------------------------- manifests / log

def write_manifest(state_dir: str, label: str, registration: dict, report: dict,
                   plan_binding: dict | None = None) -> str:
    manifests = os.path.join(state_dir, "manifests")
    os.makedirs(manifests, exist_ok=True)
    stamp = time.strftime("%Y%m%dT%H%M%S")
    path = os.path.join(manifests, "%s-%s.json" % (label, stamp))
    # never overwrite evidence: two runs inside one second get distinct names
    sequence = 1
    while os.path.exists(path):
        sequence += 1
        path = os.path.join(manifests, "%s-%s-%d.json" % (label, stamp, sequence))
    total = sum(c["bytes"] for c in report["candidates"])
    payload = {
        "label": label, "task_id": registration["task_id"],
        "batch_id": registration["batch_id"], "scratch_root": registration["scratch_root"],
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "items": report["candidates"], "item_count": len(report["candidates"]),
        "total_bytes": total, "skipped": report["skipped"],
        "skipped_count": len(report["skipped"]),
    }
    if plan_binding is not None:
        payload["plan_manifest_path"] = plan_binding["path"]
        payload["plan_manifest_sha256"] = plan_binding["sha256"]
    _write_json(path, payload)
    sha = _sha256_file(path)
    with open(path + ".sha256", "w", encoding="utf-8") as fh:
        fh.write("%s  %s\n" % (sha, os.path.basename(path)))
    text_path = path[:-5] + ".txt"
    with open(text_path, "w", encoding="utf-8") as fh:
        fh.write("manifest %s %s/%s\n" % (label, registration["task_id"], registration["batch_id"]))
        for item in report["candidates"]:
            fh.write("%s  %s  %s  %s\n" % (item["sha256"], item["bytes"], item["reason"], item["path"]))
        for skip in report["skipped"]:
            fh.write("SKIP  %s  %s\n" % (skip["reason"], skip["path"]))
        fh.write("items=%d bytes=%d skipped=%d\n"
                 % (len(report["candidates"]), total, len(report["skipped"])))
    return path


# --------------------------------------------------------------- gates

def _gate(max_load: float, min_free_gib: float) -> str | None:
    """Return the yield reason when the machine is busy or tight on space."""
    try:
        load5 = os.getloadavg()[1]
    except (OSError, AttributeError):
        load5 = 0.0
    if load5 >= max_load:
        return "yield_high_load:%.2f>=%.2f" % (load5, max_load)
    free_gib = shutil.disk_usage(os.path.expanduser("~")).free / (1024 ** 3)
    if free_gib < min_free_gib:
        return "yield_low_space:%.2f<%.2f" % (free_gib, min_free_gib)
    return None


def _control(state_dir: str) -> str:
    data = _read_json(os.path.join(state_dir, "control.json"), {}) or {}
    return str(data.get("action") or "")


def _set_status(state_dir: str, status: str, **extra) -> dict:
    path = os.path.join(state_dir, "state.json")
    state = _read_json(path, {}) or {}
    state.update({"status": status})
    state.update(extra)
    _write_json(path, state)
    return state


# --------------------------------------------------------------- run

def run(state_dir: str, execute: bool, batch_size: int, max_load: float,
        min_free_gib: float, stale_days: float, json_out: bool = False,
        plan_manifest: str | None = None,
        plan_manifest_sha256: str | None = None) -> int:
    registration = _load_registration(state_dir)
    _validate_owned_scratch_root(registration["scratch_root"])
    plan_binding = None
    if execute and plan_manifest:
        plan_binding = verify_plan_manifest(plan_manifest, plan_manifest_sha256, registration)
    report = collect(registration["scratch_root"], stale_days)
    manifest = write_manifest(
        state_dir,
        "run" if execute else "plan",
        registration,
        report,
        plan_binding=plan_binding,
    )
    _set_status(state_dir, "running" if execute else "planned", last_manifest=manifest)

    if not execute:
        if json_out:
            print(json.dumps({"dry_run": True, "manifest": manifest,
                              "items": len(report["candidates"]),
                              "bytes": sum(c["bytes"] for c in report["candidates"]),
                              "skipped": len(report["skipped"]),
                              # older callers/summaries know the count as "protected"
                              "protected": len(report["skipped"])}, ensure_ascii=False, indent=2))
        else:
            print("DRY-RUN: %d item(s), %d bytes, %d skipped — manifest %s"
                  % (len(report["candidates"]),
                     sum(c["bytes"] for c in report["candidates"]),
                     len(report["skipped"]), manifest))
        return 0

    deleted = 0
    deleted_paths: list[str] = []
    for index, item in enumerate(report["candidates"], 1):
        action = _control(state_dir)
        if action == "pause":
            _set_status(state_dir, "paused", cursor=index - 1, last_yield="pause_control")
            _append_log(state_dir, {"action": "pause", "at": index,
                                    "time": time.strftime("%Y-%m-%dT%H:%M:%S%z")})
            print("PAUSED: %d item(s) deleted, cursor=%d" % (deleted, index - 1))
            return 4
        if action == "abort":
            _set_status(state_dir, "aborted", cursor=index - 1, last_yield="abort_control")
            _append_log(state_dir, {"action": "abort", "at": index,
                                    "time": time.strftime("%Y-%m-%dT%H:%M:%S%z")})
            print("ABORTED: %d item(s) deleted, cursor=%d" % (deleted, index - 1))
            return 5
        if (index - 1) % max(1, batch_size) == 0:
            reason = _gate(max_load, min_free_gib)
            if reason:
                _set_status(state_dir, "paused", cursor=index - 1, last_yield=reason)
                _append_log(state_dir, {"action": "yield", "reason": reason,
                                        "at": index, "manifest": manifest,
                                        "time": time.strftime("%Y-%m-%dT%H:%M:%S%z")})
                print("YIELDED: %s at item %d (manifest %s)" % (reason, index, manifest))
                return 3
        path = item["path"]
        absent = os.path.exists(path) is False
        if absent:
            # already gone (earlier run / concurrent cleanup): record, do not fail
            _append_log(state_dir, {"action": "already_absent", "path": path,
                                    "time": time.strftime("%Y-%m-%dT%H:%M:%S%z")})
            continue
        try:
            if item["kind"] != "file":
                # collect() only emits file candidates now; anything else is a refusal
                raise OSError("unexpected candidate kind %r (refusing to delete)" % item["kind"])
            os.remove(path)
        except OSError as exc:
            _append_log(state_dir, {"action": "error", "path": path, "error": str(exc),
                                    "time": time.strftime("%Y-%m-%dT%H:%M:%S%z")})
            continue
        deleted += 1
        deleted_paths.append(path)
        _append_log(state_dir, {"action": "delete", "path": path, "kind": item["kind"],
                                "bytes": item["bytes"], "sha256": item["sha256"],
                                "reason": item["reason"], "manifest": manifest,
                                "task_id": registration["task_id"],
                                "batch_id": registration["batch_id"],
                                "time": time.strftime("%Y-%m-%dT%H:%M:%S%z")})
        _set_status(state_dir, "running", cursor=index, last_manifest=manifest)

    pruned = _prune_empty_dirs(report["scratch_root"], deleted_paths)
    for rel in pruned:
        _append_log(state_dir, {"action": "prune_dir", "path": rel,
                                "task_id": registration["task_id"],
                                "time": time.strftime("%Y-%m-%dT%H:%M:%S%z")})
    _set_status(state_dir, "finished", cursor=len(report["candidates"]), last_manifest=manifest)
    _append_log(state_dir, {"action": "finish", "deleted": deleted, "pruned_dirs": len(pruned),
                            "manifest": manifest,
                            "time": time.strftime("%Y-%m-%dT%H:%M:%S%z")})
    if json_out:
        print(json.dumps({"deleted": deleted, "pruned_dirs": len(pruned),
                          "manifest": manifest,
                          "skipped": len(report["skipped"])}, ensure_ascii=False, indent=2))
    else:
        print("FINISHED: %d item(s) deleted, %d skipped, %d empty dir(s) pruned, manifest %s"
              % (deleted, len(report["skipped"]), len(pruned), manifest))
    return 0


# --------------------------------------------------------------- CLI

def _state_dir_arg(args) -> str:
    if args.state_dir:
        return os.path.abspath(os.path.expanduser(args.state_dir))
    if not args.scratch_root:
        raise ValueError("either --state-dir or --scratch-root is required")
    return state_dir_for(args.scratch_root)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Employee self-service scratch cleanup.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_reg = sub.add_parser("register", help="register this task/batch and its scratch root")
    p_reg.add_argument("--task-id", required=True)
    p_reg.add_argument("--batch-id", required=True)
    p_reg.add_argument("--scratch-root", required=True)
    p_reg.add_argument("--worktree", default=None)

    for name in ("plan", "run"):
        p = sub.add_parser(name, help="plan (dry-run)" if name == "plan" else "plan + delete")
        p.add_argument("--state-dir", default=None)
        p.add_argument("--scratch-root", default=None)
        p.add_argument("--stale-days", type=float, default=7.0)
        p.add_argument("--json", action="store_true")
        if name == "run":
            p.add_argument("--execute", action="store_true",
                           help="explicit restricted execute (only registered employee-owned scratch)")
            p.add_argument("--plan-manifest", default=None,
                           help="verified plan manifest JSON bound to this task/batch/scratch")
            p.add_argument("--plan-manifest-sha256", default=None,
                           help="expected SHA-256 hex digest of --plan-manifest")
            p.add_argument("--batch-size", type=int, default=25)
            p.add_argument("--max-load", type=float, default=8.0)
            p.add_argument("--min-free-gib", type=float, default=12.0)

    for name in ("pause", "resume", "abort", "status"):
        p = sub.add_parser(name)
        p.add_argument("--state-dir", default=None)
        p.add_argument("--scratch-root", default=None)
        p.add_argument("--json", action="store_true")

    args = parser.parse_args(argv)
    try:
        if args.cmd == "register":
            registration = register(args.task_id, args.batch_id, args.scratch_root, args.worktree)
            print(json.dumps(registration, ensure_ascii=False, indent=2))
            return 0
        state_dir = _state_dir_arg(args)
        os.makedirs(state_dir, exist_ok=True)
        if args.cmd == "plan":
            return run(state_dir, execute=False, batch_size=0, max_load=0.0,
                       min_free_gib=0.0, stale_days=args.stale_days, json_out=args.json)
        if args.cmd == "run":
            if args.batch_size < 1:
                print("ERROR: --batch-size must be >= 1", file=sys.stderr)
                return 2
            return run(state_dir, execute=args.execute, batch_size=args.batch_size,
                       max_load=args.max_load, min_free_gib=args.min_free_gib,
                       stale_days=args.stale_days, json_out=args.json,
                       plan_manifest=args.plan_manifest,
                       plan_manifest_sha256=args.plan_manifest_sha256)
        if args.cmd in ("pause", "resume", "abort"):
            action = "run" if args.cmd == "resume" else args.cmd
            _write_json(os.path.join(state_dir, "control.json"), {"action": action,
                                                                  "at": time.strftime("%Y-%m-%dT%H:%M:%S%z")})
            _append_log(state_dir, {"action": "control_" + args.cmd,
                                    "time": time.strftime("%Y-%m-%dT%H:%M:%S%z")})
            print("CONTROL: %s" % args.cmd)
            return 0
        # status
        state = _read_json(os.path.join(state_dir, "state.json"), {}) or {}
        registration = _read_json(os.path.join(state_dir, "registration.json"), {}) or {}
        payload = {"state": state, "registration": registration}
        if args.json:
            print(json.dumps(payload, ensure_ascii=False, indent=2))
        else:
            print("TASK: %s/%s" % (registration.get("task_id"), registration.get("batch_id")))
            print("STATE: %s cursor=%s deleted=%s last_yield=%s"
                  % (state.get("status"), state.get("cursor"),
                     len(state.get("deleted", [])), state.get("last_yield")))
        return 0
    except (OSError, ValueError) as exc:
        print("ERROR: %s" % exc, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
