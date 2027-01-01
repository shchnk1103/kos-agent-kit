#!/usr/bin/env python3
"""Fail closed unless a packet fixture set contains the reviewer-class negatives.

Required cases:
  internal_symlink          a symlink to another file inside the fixture root
  intermediate_dir_symlink  a directory symlink inside the fixture root
  unreadable_input          a file with mode 000
  binding_mismatch          a json file whose task_id or revision differs
                            from negative-fixtures.json expected_task_id / expected_revision
"""
from __future__ import annotations

import argparse
import json
import os
import stat
import sys
from pathlib import Path

REQUIRED = (
    "internal_symlink",
    "intermediate_dir_symlink",
    "unreadable_input",
    "binding_mismatch",
)


def check(root: Path) -> list[str]:
    manifest_path = root / "negative-fixtures.json"
    if not manifest_path.is_file():
        return ["missing negative-fixtures.json"]
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return [f"negative-fixtures.json is not json: {exc}"]
    cases = manifest.get("cases")
    if not isinstance(cases, list):
        return ["negative-fixtures.json cases must be a list"]
    errors = [f"missing case {name}" for name in REQUIRED if name not in cases]
    fixtures = root / "fixtures"
    errors.extend(_check_internal_symlink(fixtures))
    errors.extend(_check_dir_symlink(fixtures))
    errors.extend(_check_unreadable(fixtures))
    errors.extend(_check_binding(fixtures, manifest))
    return errors


def _inside(root: Path, path: Path) -> bool:
    try:
        path.resolve().relative_to(root.resolve())
        return True
    except ValueError:
        return False


def _check_internal_symlink(fixtures: Path) -> list[str]:
    link = fixtures / "internal_symlink"
    if not link.is_symlink():
        return ["fixtures/internal_symlink is not a symlink"]
    target = link.resolve()
    if not _inside(fixtures, target) or not target.is_file():
        return ["fixtures/internal_symlink must point at a file inside fixtures"]
    return []


def _check_dir_symlink(fixtures: Path) -> list[str]:
    link = fixtures / "linkdir"
    if not link.is_symlink() or not link.is_dir():
        return ["fixtures/linkdir is not a symlink to a directory"]
    if not _inside(fixtures, link.resolve()):
        return ["fixtures/linkdir must stay inside fixtures"]
    return []


def _check_unreadable(fixtures: Path) -> list[str]:
    path = fixtures / "unreadable_input"
    if not path.is_file() or path.is_symlink():
        return ["fixtures/unreadable_input must be a regular file"]
    mode = stat.S_IMODE(path.stat().st_mode)
    if mode != 0:
        return [f"fixtures/unreadable_input mode is {mode:o}, want 000"]
    return []


def _check_binding(fixtures: Path, manifest: dict) -> list[str]:
    path = fixtures / "binding_mismatch.json"
    if not path.is_file():
        return ["fixtures/binding_mismatch.json is missing"]
    try:
        body = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return [f"binding_mismatch.json is not json: {exc}"]
    expected_task = manifest.get("expected_task_id")
    expected_rev = manifest.get("expected_revision")
    if not expected_task or expected_rev is None:
        return ["manifest needs expected_task_id and expected_revision"]
    task_differs = body.get("task_id") != expected_task
    rev_differs = body.get("revision") != expected_rev
    if not (task_differs or rev_differs):
        return ["binding_mismatch.json matches the expected task and revision"]
    return []


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    args = parser.parse_args(argv)
    errors = check(args.root)
    if errors:
        for item in errors:
            print(f"NEGATIVE_FIXTURE: {item}", file=sys.stderr)
        return 2
    print("NEGATIVE_FIXTURES_OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
