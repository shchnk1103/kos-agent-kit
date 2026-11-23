#!/usr/bin/env python3
"""KOS identity check tool (F05 / A-01).

Checks git author and committer identity of a specific commit against
expected identity files. Read-only. Git metadata does not prove runtime
identity, human identity, model or review independence — those remain
UNKNOWN in non_claims and require human independent verification.

Usage:
    kos_identity_check.py --roots ABS --repo ABS --revision FULL40 \
        --expect-author ABS --expect-committer ABS

Expected identity files are UTF-8 bytes in format: ``Name <email>\n``
(only a single trailing LF is stripped; contents are never printed).

Output: single versioned JSON to stdout, diagnostics to stderr.
Exit codes: 0 = all MATCH, 1 = at least one non-MATCH, 2 = error.
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from typing import Any

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import kos_path_safety as kps  # noqa: E402


def read_identity_file(path: str, roots: kps.RootsConfig) -> str:
    """Read an identity file from a trusted root.

    Returns the identity string with a single trailing LF stripped.
    Never prints the content.
    """
    # Find which root the file is under
    path_abs = os.path.realpath(path)
    for _name, root_path in roots.roots.items():
        root_real = os.path.realpath(root_path)
        if kps.is_path_under_root(root_real, path_abs):
            rel = os.path.relpath(path_abs, root_real)
            components = kps.validate_relative_path(rel)
            root_fd = kps.open_root_fd(root_real)
            try:
                data = kps.read_file_bytes(root_fd, components)
            finally:
                try:
                    os.close(root_fd)
                except OSError:
                    pass
            text = data.decode("utf-8")
            # Strip exactly one trailing LF
            if text.endswith("\n"):
                text = text[:-1]
            return text
    raise kps.PathSafetyError(f"identity file {path} not under any trusted root")


def get_git_identity(repo_abs: str, revision: str, field: str) -> str | None:
    """Get author or committer identity from git for a specific commit.

    field is 'author' or 'committer'.
    Returns 'Name <email>' or None on error.
    """
    fmt = "%an <%ae>" if field == "author" else "%cn <%ce>"
    try:
        result = subprocess.run(
            ["git", "-C", repo_abs, "log", "-1", f"--format={fmt}", revision],
            capture_output=True, text=True, timeout=30,
        )
        if result.returncode != 0:
            return None
        return result.stdout.strip()
    except (subprocess.TimeoutExpired, FileNotFoundError):
        return None


def verify_git_head_is_commit(repo_abs: str, revision: str) -> tuple[bool, str]:
    """Verify revision is HEAD and is a commit."""
    try:
        result = subprocess.run(
            ["git", "-C", repo_abs, "rev-parse", "HEAD"],
            capture_output=True, text=True, timeout=30,
        )
        if result.returncode != 0:
            return False, "git rev-parse failed"
        head = result.stdout.strip()
        if head != revision:
            return False, f"HEAD {head} != revision {revision}"
        result2 = subprocess.run(
            ["git", "-C", repo_abs, "cat-file", "-t", revision],
            capture_output=True, text=True, timeout=30,
        )
        if result2.returncode != 0 or result2.stdout.strip() != "commit":
            return False, f"revision is not a commit: {result2.stdout.strip()}"
        return True, head
    except (subprocess.TimeoutExpired, FileNotFoundError):
        return False, "git unavailable"


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Check git author/committer identity (read-only)"
    )
    parser.add_argument("--roots", required=True, type=str)
    parser.add_argument("--repo", required=True, type=str)
    parser.add_argument("--revision", required=True, type=str)
    parser.add_argument("--expect-author", required=True, type=str, help="Absolute path to expected author file")
    parser.add_argument("--expect-committer", required=True, type=str, help="Absolute path to expected committer file")
    args = parser.parse_args()

    for arg_name in ("roots", "repo", "expect_author", "expect_committer"):
        val = getattr(args, arg_name)
        if not os.path.isabs(val):
            print(f"--{arg_name.replace('_', '-')} must be absolute", file=sys.stderr)
            print(kps.emit_error(f"--{arg_name.replace('_', '-')} not absolute"), file=sys.stdout)
            return 2

    if not kps.is_full_git_commit_id(args.revision):
        print(f"--revision must be 40-char hex: {args.revision!r}", file=sys.stderr)
        print(kps.emit_error("invalid revision"), file=sys.stdout)
        return 2

    try:
        kps._check_platform()
    except kps.PathSafetyError as exc:
        print(f"platform check failed: {exc}", file=sys.stderr)
        print(kps.emit_error(str(exc)), file=sys.stdout)
        return 2

    try:
        roots = kps.RootsConfig.load(args.roots)
    except (kps.PathSafetyError, kps.StrictJSONError) as exc:
        print(f"roots config error: {exc}", file=sys.stderr)
        print(kps.emit_error(str(exc)), file=sys.stdout)
        return 2

    # Verify git HEAD and commit type
    head_ok, head_msg = verify_git_head_is_commit(args.repo, args.revision)
    if not head_ok:
        print(f"git verification failed: {head_msg}", file=sys.stderr)
        items = [kps.CheckItem(id="git_head", status="MISMATCH", reason=head_msg)]
        status = kps.aggregate_status(items)
        print(kps.emit_json(items, status), file=sys.stdout)
        return kps.exit_code_for_status(status, items)

    items: list[kps.CheckItem] = []

    # Read expected identity files from trusted roots
    try:
        expected_author = read_identity_file(args.expect_author, roots)
    except kps.PathSafetyError as exc:
        msg = str(exc)
        print(f"cannot read author file: {msg}", file=sys.stderr)
        if "not found" in msg:
            items.append(kps.CheckItem(id="author", status="MISSING", reason=msg))
        else:
            items.append(kps.CheckItem(id="author", status="UNKNOWN", reason=msg))
        expected_author = None

    try:
        expected_committer = read_identity_file(args.expect_committer, roots)
    except kps.PathSafetyError as exc:
        msg = str(exc)
        print(f"cannot read committer file: {msg}", file=sys.stderr)
        if "not found" in msg:
            items.append(kps.CheckItem(id="committer", status="MISSING", reason=msg))
        else:
            items.append(kps.CheckItem(id="committer", status="UNKNOWN", reason=msg))
        expected_committer = None

    # Check author
    if expected_author is not None:
        actual_author = get_git_identity(args.repo, args.revision, "author")
        if actual_author is None:
            items.append(kps.CheckItem(id="author", status="UNKNOWN", reason="cannot read git author"))
        elif actual_author == expected_author:
            items.append(kps.CheckItem(id="author", status="MATCH", reason=""))
        else:
            items.append(kps.CheckItem(id="author", status="MISMATCH", reason="author mismatch"))

    # Check committer
    if expected_committer is not None:
        actual_committer = get_git_identity(args.repo, args.revision, "committer")
        if actual_committer is None:
            items.append(kps.CheckItem(id="committer", status="UNKNOWN", reason="cannot read git committer"))
        elif actual_committer == expected_committer:
            items.append(kps.CheckItem(id="committer", status="MATCH", reason=""))
        else:
            items.append(kps.CheckItem(id="committer", status="MISMATCH", reason="committer mismatch"))

    status = kps.aggregate_status(items)
    print(kps.emit_json(items, status), file=sys.stdout)
    return kps.exit_code_for_status(status, items)


if __name__ == "__main__":
    sys.exit(main())
