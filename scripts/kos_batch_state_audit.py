#!/usr/bin/env python3
"""Read-only conflict audit for a batch of KOS task directories.

When several sessions work a batch at once, a task directory can be written by
two of them: a packet file is overwritten after the dispatch recorded its hash,
or two directories claim the same task id.  This tool scans ``<task-root>/*/CURRENT.json``
and reports such conflicts instead of trusting the newest file silently.

Conflicts reported (each is a dict with kind/task/dir/detail):

  packet_modified_after_dispatch      CURRENT.package_sha256 != sha256(package_path)
  params_modified_after_dispatch      CURRENT.params_sha256 != sha256(params_path)
  authorization_modified_after_dispatch
  package_missing / params_missing / authorization_missing
  duplicate_task_id                   the same task_id appears in two directories
  task_id_dir_mismatch                CURRENT.task_id != directory name
  claim_identity_mismatch             claimed_by != badge_claimed_by while CLAIMED
  current_unreadable                  CURRENT.json cannot be parsed

Usage:
    kos_batch_state_audit.py --task-root DIR [--task-id ID ...] [--json]

Exit codes: 0 = no conflict, 1 = at least one conflict, 2 = usage/I-O error.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys


def _sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _conflict(kind: str, task: str, directory: str, detail: str) -> dict:
    return {"kind": kind, "task": task, "dir": directory, "detail": detail}


def _check_hashes(current: dict, directory: str, conflicts: list[dict]) -> None:
    """CURRENT records a hash for the dispatched files; a changed file is a conflict."""
    task = str(current.get("task_id") or os.path.basename(directory))
    for path_key, sha_key, kind in (
        ("package_path", "package_sha256", "packet_modified_after_dispatch"),
        ("params_path", "params_sha256", "params_modified_after_dispatch"),
        ("authorization_path", "authorization_sha256", "authorization_modified_after_dispatch"),
    ):
        expected = current.get(sha_key)
        path = current.get(path_key)
        if not expected or not path:
            continue
        if not os.path.isfile(path):
            conflicts.append(_conflict(kind.replace("_modified_after_dispatch", "_missing"),
                                       task, directory,
                                       "%s is missing: %s" % (path_key, path)))
            continue
        actual = _sha256(path)
        if actual != expected:
            conflicts.append(_conflict(kind, task, directory,
                                       "%s=%s but the file now hashes to %s (rewritten after dispatch)"
                                       % (sha_key, expected[:12], actual[:12])))


def audit_task_dir(directory: str, conflicts: list[dict]) -> str | None:
    """Audit one task directory; returns its task_id when CURRENT could be read."""
    current_path = os.path.join(directory, "CURRENT.json")
    try:
        with open(current_path, encoding="utf-8") as fh:
            current = json.load(fh)
    except (OSError, ValueError) as exc:
        conflicts.append(_conflict("current_unreadable", os.path.basename(directory), directory,
                                   "CURRENT.json cannot be read: %s" % exc))
        return None
    if not isinstance(current, dict):
        conflicts.append(_conflict("current_unreadable", os.path.basename(directory), directory,
                                   "CURRENT.json is not an object"))
        return None
    task_id = str(current.get("task_id") or "")
    dirname = os.path.basename(os.path.normpath(directory))
    if task_id and task_id != dirname:
        conflicts.append(_conflict("task_id_dir_mismatch", task_id, directory,
                                   "CURRENT.task_id=%s but the directory is %s" % (task_id, dirname)))
    if current.get("state") == "CLAIMED":
        claimed_by = current.get("claimed_by")
        badge_by = current.get("badge_claimed_by")
        if badge_by is not None and claimed_by != badge_by:
            conflicts.append(_conflict("claim_identity_mismatch", task_id or dirname, directory,
                                       "claimed_by=%r != badge_claimed_by=%r"
                                       % (claimed_by, badge_by)))
    _check_hashes(current, directory, conflicts)
    return task_id or dirname


def audit(task_root: str, task_ids: list[str] | None = None) -> dict:
    """Scan ``task_root/*/CURRENT.json`` and return the conflict report."""
    conflicts: list[dict] = []
    checked = 0
    seen: dict[str, str] = {}
    if not os.path.isdir(task_root):
        raise OSError("task root is not a directory: %s" % task_root)
    for name in sorted(os.listdir(task_root)):
        directory = os.path.join(task_root, name)
        if not os.path.isdir(directory) or not os.path.isfile(os.path.join(directory, "CURRENT.json")):
            continue
        if task_ids and name not in task_ids:
            continue
        checked += 1
        task_id = audit_task_dir(directory, conflicts)
        if not task_id:
            continue
        if task_id in seen:
            conflicts.append(_conflict("duplicate_task_id", task_id, directory,
                                       "task_id %s already appears in %s" % (task_id, seen[task_id])))
        else:
            seen[task_id] = directory
    return {"task_root": task_root, "checked": checked,
            "conflicts": conflicts, "ok": not conflicts}


def _format_text(report: dict) -> str:
    lines = ["checked %d task dir(s) under %s" % (report["checked"], report["task_root"])]
    for c in report["conflicts"]:
        lines.append("CONFLICT %s [%s]: %s" % (c["kind"], c["task"], c["detail"]))
    lines.append("RESULT: %s (%d conflict(s))"
                 % ("OK" if report["ok"] else "CONFLICT", len(report["conflicts"])))
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Read-only conflict audit for a KOS task batch.")
    parser.add_argument("--task-root", required=True, help="directory holding the task directories")
    parser.add_argument("--task-id", action="append", default=None, help="limit to these task ids")
    parser.add_argument("--json", action="store_true", help="machine-readable output")
    args = parser.parse_args(argv)
    try:
        report = audit(args.task_root, args.task_id)
    except OSError as exc:
        print("ERROR: %s" % exc, file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(_format_text(report))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
