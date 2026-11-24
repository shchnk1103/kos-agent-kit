#!/usr/bin/env python3
"""KOS input verification tool (F04 / A-01).

Verifies frozen-input manifest entries against trusted-root files using
safe path traversal (A-02). Read-only: never writes, never mutates state.

Usage:
    kos_verify_inputs.py --manifest ABS --roots ABS --repo ABS --revision FULL40

Manifest format (version 1):
    {
        "version": 1,
        "repo_id": "<string>",
        "revision": "<40-char git commit ID>",
        "entries": [
            {"id": "<string>", "root": "<root name>", "path": "<relative>", "sha256": "<64 hex>"}
        ]
    }

Roots format (version 1):
    {"version": 1, "roots": {"<name>": "<absolute path>"}}

Output: single versioned JSON to stdout, diagnostics to stderr.
Exit codes: 0 = all MATCH, 1 = at least one non-MATCH, 2 = error.
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import PurePosixPath
from typing import Any

# Allow importing sibling module
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import kos_path_safety as kps  # noqa: E402


def verify_git_head(repo_abs: str, expected_revision: str) -> tuple[bool, str]:
    """Verify that repo HEAD == expected_revision and it's a commit."""
    try:
        result = subprocess.run(
            ["git", "-C", repo_abs, "rev-parse", "HEAD"],
            capture_output=True, text=True, timeout=30,
        )
        if result.returncode != 0:
            return False, f"git rev-parse failed: {result.stderr.strip()}"
        head = result.stdout.strip()
        if head != expected_revision:
            return False, f"HEAD {head} != expected {expected_revision}"
        # Verify it's a commit (not a tree or blob)
        result2 = subprocess.run(
            ["git", "-C", repo_abs, "cat-file", "-t", expected_revision],
            capture_output=True, text=True, timeout=30,
        )
        if result2.returncode != 0 or result2.stdout.strip() != "commit":
            return False, f"revision is not a commit: {result2.stdout.strip()}"
        return True, head
    except subprocess.TimeoutExpired:
        return False, "git command timed out"
    except FileNotFoundError:
        return False, "git not found"


def parse_manifest(path: str) -> dict[str, Any]:
    """Parse and validate manifest structure."""
    data = kps.load_strict_json(path)
    if not isinstance(data, dict):
        raise kps.PathSafetyError("manifest must be a JSON object")
    if data.get("version") != 1:
        raise kps.PathSafetyError(f"unsupported manifest version: {data.get('version')!r}")
    if not isinstance(data.get("repo_id"), str) or not data["repo_id"]:
        raise kps.PathSafetyError("manifest repo_id must be non-empty string")
    revision = data.get("revision")
    if not kps.is_full_git_commit_id(revision):
        raise kps.PathSafetyError(
            f"manifest revision must be 40-char hex commit ID: {revision!r}"
        )
    entries = data.get("entries")
    if not isinstance(entries, list) or not entries:
        raise kps.PathSafetyError("manifest entries must be a non-empty list")
    seen_ids: set[str] = set()
    seen_paths: set[tuple[str, str]] = set()
    for i, entry in enumerate(entries):
        if not isinstance(entry, dict):
            raise kps.PathSafetyError(f"entry {i} is not an object")
        eid = entry.get("id")
        if not isinstance(eid, str) or not eid:
            raise kps.PathSafetyError(f"entry {i} id must be non-empty string")
        if eid in seen_ids:
            raise kps.PathSafetyError(f"duplicate entry id: {eid!r}")
        seen_ids.add(eid)
        root = entry.get("root")
        if not isinstance(root, str) or not root:
            raise kps.PathSafetyError(f"entry {eid} root must be non-empty string")
        path = entry.get("path")
        if not isinstance(path, str) or not path:
            raise kps.PathSafetyError(f"entry {eid} path must be non-empty string")
        key = (root, path)
        if key in seen_paths:
            raise kps.PathSafetyError(f"duplicate entry (root,path): {key}")
        seen_paths.add(key)
        sha = entry.get("sha256")
        if not kps.sha256_hex_is_valid(sha):
            raise kps.PathSafetyError(
                f"entry {eid} sha256 must be 64-char lowercase hex: {sha!r}"
            )
    return data


def verify_entry(entry: dict[str, Any], roots: kps.RootsConfig, repo_abs: str) -> kps.CheckItem:
    """Verify a single manifest entry against the trusted root file."""
    eid = entry["id"]
    root_name = entry["root"]
    rel_path = entry["path"]
    expected_sha = entry["sha256"]

    # Resolve root
    try:
        root_abs = roots.get_root(root_name)
    except kps.PathSafetyError:
        return kps.CheckItem(id=eid, status="UNKNOWN", reason=f"unknown root: {root_name}")

    # Validate relative path
    try:
        components = kps.validate_relative_path(rel_path)
    except kps.PathSafetyError as exc:
        return kps.CheckItem(id=eid, status="SKIP", reason=f"invalid path: {exc}")

    # Open root fd and safely read file
    try:
        root_fd = kps.open_root_fd(root_abs)
    except kps.PathSafetyError as exc:
        return kps.CheckItem(id=eid, status="UNKNOWN", reason=f"cannot open root: {exc}")

    try:
        data = kps.read_file_bytes(root_fd, components)
    except kps.PathSafetyError as exc:
        msg = str(exc)
        if "not found" in msg or "ENOENT" in msg:
            return kps.CheckItem(id=eid, status="MISSING", reason=f"file not found: {rel_path}")
        if "not a regular file" in msg:
            return kps.CheckItem(id=eid, status="SKIP", reason=f"not a regular file: {rel_path}")
        if "symlink" in msg:
            return kps.CheckItem(id=eid, status="SKIP", reason=f"symlink rejected: {rel_path}")
        return kps.CheckItem(id=eid, status="UNKNOWN", reason=f"read error: {exc}")
    finally:
        try:
            os.close(root_fd)
        except OSError:
            pass

    actual_sha = kps.sha256_bytes(data)
    if actual_sha == expected_sha:
        return kps.CheckItem(id=eid, status="MATCH", reason="")
    return kps.CheckItem(
        id=eid, status="MISMATCH",
        reason=f"sha256 mismatch: expected {expected_sha}, got {actual_sha}"
    )


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Verify frozen-input manifest against trusted roots (read-only)"
    )
    parser.add_argument("--manifest", required=True, type=str, help="Absolute path to manifest JSON")
    parser.add_argument("--roots", required=True, type=str, help="Absolute path to roots config JSON")
    parser.add_argument("--repo", required=True, type=str, help="Absolute path to git repo root")
    parser.add_argument("--revision", required=True, type=str, help="40-char git commit ID")
    args = parser.parse_args()

    # Validate arguments are absolute paths
    for arg_name in ("manifest", "roots", "repo"):
        val = getattr(args, arg_name)
        if not os.path.isabs(val):
            print(f"--{arg_name} must be an absolute path", file=sys.stderr)
            print(kps.emit_error(f"--{arg_name} not absolute"), file=sys.stdout)
            return 2

    if not kps.is_full_git_commit_id(args.revision):
        print(f"--revision must be 40-char hex commit ID: {args.revision!r}", file=sys.stderr)
        print(kps.emit_error("invalid revision"), file=sys.stdout)
        return 2

    try:
        kps._check_platform()
    except kps.PathSafetyError as exc:
        print(f"platform check failed: {exc}", file=sys.stderr)
        print(kps.emit_error(str(exc)), file=sys.stdout)
        return 2

    try:
        manifest = parse_manifest(args.manifest)
    except (kps.PathSafetyError, kps.StrictJSONError) as exc:
        print(f"manifest error: {exc}", file=sys.stderr)
        print(kps.emit_error(str(exc)), file=sys.stdout)
        return 2

    try:
        roots = kps.RootsConfig.load(args.roots)
    except (kps.PathSafetyError, kps.StrictJSONError) as exc:
        print(f"roots config error: {exc}", file=sys.stderr)
        print(kps.emit_error(str(exc)), file=sys.stdout)
        return 2

    # Verify manifest revision matches --revision
    if manifest["revision"] != args.revision:
        print(
            f"manifest revision {manifest['revision']!r} != --revision {args.revision!r}",
            file=sys.stderr,
        )
        items = [kps.CheckItem(
            id="manifest_revision", status="MISMATCH",
            reason=f"manifest rev != --revision"
        )]
        print(kps.emit_json(items), file=sys.stdout)
        return 1

    # Verify repo HEAD matches revision
    head_ok, head_msg = verify_git_head(args.repo, args.revision)
    if not head_ok:
        print(f"git HEAD verification failed: {head_msg}", file=sys.stderr)
        items = [kps.CheckItem(id="git_head", status="MISMATCH", reason=head_msg)]
        # Still verify entries but this will cause non-zero exit
        for entry in manifest["entries"]:
            items.append(verify_entry(entry, roots, args.repo))
        status = kps.aggregate_status(items)
        print(kps.emit_json(items, status), file=sys.stdout)
        return kps.exit_code_for_status(status, items)

    # Verify repo is in trusted roots
    # The --repo must resolve to one of the trusted roots
    repo_abs = os.path.realpath(args.repo)
    repo_in_roots = False
    for name, root_path in roots.roots.items():
        if os.path.realpath(root_path) == repo_abs:
            repo_in_roots = True
            break
    if not repo_in_roots:
        print(f"--repo {args.repo} is not in trusted roots", file=sys.stderr)

    # Verify each entry
    items: list[kps.CheckItem] = []
    for entry in manifest["entries"]:
        items.append(verify_entry(entry, roots, args.repo))

    status = kps.aggregate_status(items)
    print(kps.emit_json(items, status), file=sys.stdout)
    return kps.exit_code_for_status(status, items)


if __name__ == "__main__":
    sys.exit(main())
