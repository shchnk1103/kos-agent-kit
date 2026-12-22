#!/usr/bin/env python3
"""Guard a shasum-format ``inputs.sha256`` manifest against self-hashing.

A manifest that lists its own path can never verify: the file's hash changes
the moment that line is written, so ``shasum -a 256 -c inputs.sha256`` always
fails with a cryptic "FAILED" line.  This tool reads such a manifest and
reports the problem in plain words, and its ``generate`` subcommand refuses to
write a manifest that lists itself.

Usage:
    kos_inputs_manifest.py check <manifest>
    kos_inputs_manifest.py generate <manifest> <file> [<file> ...]

Exit codes: 0 = manifest is valid / written; 1 = manifest has a problem;
2 = usage or I/O error.
"""

from __future__ import annotations

import argparse
import hashlib
import os
import re
import sys

# shasum writes "<64 hex><two spaces or ' *'><path>"; accept a single space too
# so a hand-written manifest is parsed rather than called malformed.
LINE_RE = re.compile(r"^([0-9a-fA-F]{64}) [ *](.+)$")


def _sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _is_self_reference(entry_path: str, manifest_abs: str) -> bool:
    """True when ``entry_path`` names the manifest itself.

    Two ways to name it: the resolved path is the manifest (covers ``./x``,
    ``dir/../x`` and symlinks), or the bare basename equals the manifest's
    basename (the manifest may not exist while a draft is being checked).
    """
    manifest_abs = os.path.abspath(manifest_abs)
    if os.path.isabs(entry_path):
        candidate = entry_path
    else:
        candidate = os.path.join(os.path.dirname(manifest_abs), entry_path)
    if os.path.realpath(candidate) == os.path.realpath(manifest_abs):
        return True
    if os.path.dirname(entry_path) in ("", ".") and entry_path == os.path.basename(manifest_abs):
        return True
    return False


def check_manifest(manifest: str) -> list[dict]:
    """Return a list of problem dicts for ``manifest`` (empty list = valid)."""
    manifest_abs = os.path.abspath(manifest)
    problems: list[dict] = []
    try:
        with open(manifest_abs, encoding="utf-8") as fh:
            lines = fh.read().splitlines()
    except OSError as exc:
        return [{"kind": "io", "line": 0, "path": manifest,
                 "message": "cannot read manifest: %s" % exc}]

    seen: dict[str, int] = {}
    for number, line in enumerate(lines, 1):
        if not line.strip():
            continue
        match = LINE_RE.match(line)
        if not match:
            problems.append({
                "kind": "malformed", "line": number, "path": "",
                "message": "line %d is not '<64-hex>  <path>': %r" % (number, line[:80]),
            })
            continue
        path = match.group(2).strip()
        if _is_self_reference(path, manifest_abs):
            problems.append({
                "kind": "self_hash", "line": number, "path": path,
                "message": (
                    "line %d lists the manifest itself (%s) — a manifest cannot contain its "
                    "own SHA-256; remove this line, otherwise 'shasum -a 256 -c %s' will "
                    "always fail" % (number, path, os.path.basename(manifest_abs))
                ),
            })
            continue
        key = os.path.normpath(path)
        if key in seen:
            problems.append({
                "kind": "duplicate", "line": number, "path": path,
                "message": "line %d repeats path %s (first seen on line %d)"
                           % (number, path, seen[key]),
            })
            continue
        seen[key] = number
    return problems


def generate_manifest(manifest: str, paths: list[str]) -> list[dict]:
    """Write ``manifest`` for ``paths``; refuse self-reference and duplicates."""
    manifest_abs = os.path.abspath(manifest)
    problems: list[dict] = []
    seen: set[str] = set()
    rows: list[str] = []
    for path in paths:
        if _is_self_reference(path, manifest_abs):
            problems.append({
                "kind": "self_hash", "line": 0, "path": path,
                "message": (
                    "refusing to write %s: %s is the manifest itself — a manifest cannot "
                    "contain its own SHA-256 (a file cannot hash itself)"
                    % (os.path.basename(manifest_abs), path)
                ),
            })
            continue
        key = os.path.normpath(path)
        if key in seen:
            problems.append({
                "kind": "duplicate", "line": 0, "path": path,
                "message": "duplicate path %s in the manifest" % path,
            })
            continue
        seen.add(key)
        if not os.path.isfile(path):
            problems.append({
                "kind": "io", "line": 0, "path": path,
                "message": "file does not exist: %s" % path,
            })
            continue
        rows.append("%s  %s" % (_sha256(path), path))
    if problems:
        return problems
    with open(manifest_abs, "w", encoding="utf-8") as fh:
        fh.write("\n".join(rows) + "\n")
    return []


_DISPLAY_KIND = {"self_hash": "SELF-HASH", "duplicate": "DUPLICATE",
                 "malformed": "MALFORMED", "io": "IO"}


def _print_problems(problems: list[dict]) -> None:
    for problem in problems:
        label = _DISPLAY_KIND.get(problem["kind"], problem["kind"].upper())
        print("%s: %s" % (label, problem["message"]), file=sys.stderr)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Check/generate a shasum-format inputs.sha256 manifest (no self-hash).")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_check = sub.add_parser("check", help="validate a manifest; exit 1 on any problem")
    p_check.add_argument("manifest")

    p_gen = sub.add_parser("generate", help="write a manifest for the given files")
    p_gen.add_argument("manifest")
    p_gen.add_argument("paths", nargs="+")

    args = parser.parse_args(argv)

    if args.cmd == "check":
        problems = check_manifest(args.manifest)
        if problems:
            _print_problems(problems)
            print("INVALID: %d problem(s) in %s" % (len(problems), args.manifest), file=sys.stderr)
            return 1
        print("OK: %s" % args.manifest)
        return 0

    problems = generate_manifest(args.manifest, args.paths)
    if problems:
        _print_problems(problems)
        print("REFUSED: %s not written" % args.manifest, file=sys.stderr)
        return 2
    print("WROTE: %s" % args.manifest)
    return 0


if __name__ == "__main__":
    sys.exit(main())
