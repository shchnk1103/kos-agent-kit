#!/usr/bin/env python3
"""Create, list and remove *owned* verification worktrees (Python 3.9+).

Why this exists
---------------
Verification worktrees used to be created directly under ``/private/tmp``.
On 2026-12-11 a parallel session saw another task's
``/private/tmp/kos-main-pr78-tests`` in ``git worktree list``, treated it as
its own and ran ``git worktree remove`` on it while the first session was
still testing.  The result was a wall of ``FileNotFoundError`` failures.

The fix is an executable convention, not a rule people have to remember:

* every verification worktree lives under ``~/.kos-verify/`` (never under a
  temporary directory that the OS may clear);
* ``create`` writes an ownership marker (``.kos-verify-owner``) with the task
  id, owner, session/pane and creation time;
* ``remove`` refuses directories without a valid marker and directories whose
  marker names a different owner (or a different task id, when one is given);
* there is deliberately no ``--force`` that could remove someone else's tree.

Usage
-----
::

    # create (prints the path on stdout)
    python3 -I kos_verify_worktree.py create \
        --repo /path/to/repo --ref origin/main \
        --task-id KOS-EXAMPLE-001 --purpose premerge-tests \
        --owner "pane:abc123"
    # -> /Users/you/.kos-verify/KOS-EXAMPLE-001-premerge-tests-1a2b3c4d

    python3 -I kos_verify_worktree.py list [--json] [--ttl-hours 24]
    python3 -I kos_verify_worktree.py remove PATH --owner "pane:abc123" \
        [--task-id KOS-EXAMPLE-001]

Owner resolution: ``--owner``, else ``KOS_VERIFY_OWNER``, else the first
available of ``HERDR_PANE_ID`` / ``CLAUDE_SESSION_ID`` / ``KOS_SESSION_ID`` /
``TERM_SESSION_ID``.  If none is available, the command fails closed instead
of guessing.  Use one stable owner token per agent session and pass it to
``remove`` from that same session.

Exit codes: 0 = success, 1 = refusal or failure, 2 = argument error.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import secrets
import math
import stat
import subprocess
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional

MARKER_NAME = ".kos-verify-owner"
MARKER_SCHEMA = "kos-verify-owner-v1"
DEFAULT_ROOT = os.path.join("~", ".kos-verify")
DEFAULT_TTL_HOURS = 24.0
MAX_MARKER_BYTES = 64 * 1024
NAME_ATTEMPTS = 8
GIT_TIMEOUT_SECONDS = 120

# Git variables that would redirect a command away from ``-C <repo>``.
_GIT_ENV_BLOCKLIST = (
    "GIT_DIR",
    "GIT_WORK_TREE",
    "GIT_INDEX_FILE",
    "GIT_OBJECT_DIRECTORY",
    "GIT_ALTERNATE_OBJECT_DIRECTORIES",
    "GIT_COMMON_DIR",
    "GIT_NAMESPACE",
)

_NAME_UNSAFE = re.compile(r"[^A-Za-z0-9._-]+")


class VerifyError(Exception):
    """A refusal or failure that should be reported without a traceback."""


# ---------------------------------------------------------------------------
# Time helpers (stored as UTC, rendered as ISO-8601 with a trailing Z)
# ---------------------------------------------------------------------------


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _iso(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _parse_iso(text: str) -> datetime:
    """Parse the ISO form we write, accepting an explicit offset as well."""
    raw = text.strip()
    if raw.endswith("Z"):
        raw = raw[:-1] + "+00:00"
    parsed = datetime.fromisoformat(raw)
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def _human_age(seconds: float) -> str:
    seconds = max(0, int(seconds))
    if seconds < 60:
        return "<1m"
    minutes = seconds // 60
    if minutes < 60:
        return "%dm" % minutes
    hours = minutes // 60
    if hours < 24:
        return "%dh%02dm" % (hours, minutes % 60)
    return "%dd%02dh" % (hours // 24, hours % 24)


# ---------------------------------------------------------------------------
# Root and ownership safety checks
# ---------------------------------------------------------------------------


def _real(path: str) -> str:
    return os.path.realpath(os.path.abspath(os.path.expanduser(path)))


def _is_within(path: str, parent: str) -> bool:
    try:
        return os.path.commonpath([path, parent]) == parent
    except ValueError:  # different drives on Windows
        return False


def _temporary_roots() -> List[str]:
    """Directories the OS may clear; a verification worktree may not live there."""
    candidates = [tempfile.gettempdir(), "/tmp", "/private/tmp"]
    tmpdir = os.environ.get("TMPDIR", "").strip()
    if tmpdir:
        candidates.append(tmpdir)
    roots: List[str] = []
    for candidate in candidates:
        if not candidate:
            continue
        try:
            resolved = os.path.realpath(candidate)
        except OSError:
            continue
        if resolved not in roots:
            roots.append(resolved)
    return roots


def _refuse_temporary_root(path: str) -> None:
    resolved = _real(path)
    for temp_root in _temporary_roots():
        if resolved == temp_root or _is_within(resolved, temp_root):
            raise VerifyError(
                "refusing root under a temporary directory (%s); "
                "verification worktrees must survive for the whole test run"
                % temp_root
            )


def resolve_root(raw: str, create: bool) -> str:
    """Validate (and optionally create) the worktree root, returning its real path."""
    _refuse_temporary_root(raw)
    raw_root = os.path.abspath(os.path.expanduser(raw))
    if os.path.islink(raw_root):
        raise VerifyError("verification root must not be a symlink: %s" % raw_root)
    root = _real(raw)
    if not os.path.lexists(root):
        if not create:
            return root
        os.makedirs(root, mode=0o700, exist_ok=True)
    st = os.lstat(root)
    if stat.S_ISLNK(st.st_mode):
        raise VerifyError("verification root must not be a symlink: %s" % root)
    if not stat.S_ISDIR(st.st_mode):
        raise VerifyError("verification root is not a directory: %s" % root)
    if st.st_uid != os.getuid():
        raise VerifyError("verification root is not owned by the current user: %s" % root)
    if st.st_mode & 0o022:
        raise VerifyError(
            "verification root must not be group/world writable: %s (mode %o)"
            % (root, stat.S_IMODE(st.st_mode))
        )
    return root


def resolve_owner(explicit: Optional[str]) -> str:
    """Resolve a stable owner token, or fail closed rather than guess."""
    owner = (explicit or os.environ.get("KOS_VERIFY_OWNER", "")).strip()
    if owner:
        return owner
    for variable, prefix in (
        ("HERDR_PANE_ID", "pane:"),
        ("CLAUDE_SESSION_ID", "session:"),
        ("KOS_SESSION_ID", "session:"),
        ("TERM_SESSION_ID", "term:"),
    ):
        value = os.environ.get(variable, "").strip()
        if value:
            return prefix + value
    raise VerifyError(
        "cannot determine owner; pass --owner or set KOS_VERIFY_OWNER"
    )


def _session_fields() -> Dict[str, str]:
    return {
        "session": (
            os.environ.get("CLAUDE_SESSION_ID", "")
            or os.environ.get("KOS_SESSION_ID", "")
        ),
        "pane": os.environ.get("HERDR_PANE_ID", ""),
    }


# ---------------------------------------------------------------------------
# Git helpers
# ---------------------------------------------------------------------------


def git(repo: str, *args: str) -> subprocess.CompletedProcess:
    env = {
        key: value
        for key, value in os.environ.items()
        if key not in _GIT_ENV_BLOCKLIST
    }
    env["GIT_TERMINAL_PROMPT"] = "0"
    try:
        return subprocess.run(
            ["git", "-C", repo] + list(args),
            capture_output=True,
            text=True,
            env=env,
            timeout=GIT_TIMEOUT_SECONDS,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise VerifyError("git %s failed: %s" % (" ".join(args), exc))


def require_repo(repo: str) -> str:
    path = _real(repo)
    if not os.path.isdir(path):
        raise VerifyError("repository is not a directory: %s" % path)
    probed = git(path, "rev-parse", "--show-toplevel")
    if probed.returncode != 0:
        raise VerifyError("not a git repository: %s" % path)
    return path


def resolve_ref(repo: str, ref: str) -> str:
    spec = ref if ref.endswith("^{commit}") else ref + "^{commit}"
    probed = git(repo, "rev-parse", "--verify", spec)
    if probed.returncode != 0:
        raise VerifyError("cannot resolve ref %r in %s" % (ref, repo))
    sha = probed.stdout.strip()
    if not re.fullmatch(r"[0-9a-f]{40,64}", sha):
        raise VerifyError("ref %r did not resolve to a commit" % ref)
    return sha


def registered_worktrees(repo: str) -> List[str]:
    """Return the worktree paths git currently records for ``repo``."""
    probed = git(repo, "worktree", "list", "--porcelain", "-z")
    if probed.returncode != 0:
        raise VerifyError("cannot list worktrees in %s" % repo)
    paths: List[str] = []
    for line in probed.stdout.split("\0"):
        if line.startswith("worktree "):
            paths.append(_real(line[len("worktree ") :]))
    return paths


# ---------------------------------------------------------------------------
# Name and marker helpers
# ---------------------------------------------------------------------------


def clean_field(value: str, label: str) -> str:
    text = (value or "").strip()
    if not text:
        raise VerifyError("%s must not be empty" % label)
    if len(text) > 120:
        raise VerifyError("%s is too long (max 120 characters)" % label)
    if any(ord(ch) < 32 for ch in text):
        raise VerifyError("%s contains control characters" % label)
    return text


def _slug(text: str) -> str:
    """Make a component safe and readable; never empty, never hidden."""
    slug = _NAME_UNSAFE.sub("-", text).strip("-._")
    if not slug:
        raise VerifyError("value has no characters usable in a path: %r" % text)
    return slug[:48]


def _write_marker(worktree: str, data: Dict[str, Any]) -> None:
    body = (json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode(
        "utf-8"
    )
    path = os.path.join(worktree, MARKER_NAME)
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
    flags |= getattr(os, "O_NOFOLLOW", 0)
    fd = os.open(path, flags, 0o600)
    try:
        os.write(fd, body)
        os.fsync(fd)
    finally:
        os.close(fd)


def _restore_marker(worktree: str, marker: Dict[str, Any]) -> None:
    """Best-effort restore after a refused removal; never mask the refusal."""
    try:
        _write_marker(worktree, marker)
    except OSError as exc:
        print(
            "kos_verify_worktree: warning: could not restore owner marker: %s" % exc,
            file=sys.stderr,
        )


def _read_marker(worktree: str) -> Dict[str, Any]:
    """Read and validate the ownership marker, refusing links and odd files."""
    path = os.path.join(worktree, MARKER_NAME)
    if os.path.islink(path):
        raise VerifyError("owner marker is a symlink; refusing: %s" % path)
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    try:
        fd = os.open(path, flags)
    except FileNotFoundError:
        raise VerifyError("no owner marker (%s); refusing to delete" % MARKER_NAME)
    except OSError as exc:
        raise VerifyError("cannot open owner marker: %s" % exc)
    try:
        st = os.fstat(fd)
        if not stat.S_ISREG(st.st_mode):
            raise VerifyError("owner marker is not a regular file: %s" % path)
        if st.st_size > MAX_MARKER_BYTES:
            raise VerifyError("owner marker is too large: %s" % path)
        chunks = []
        total = 0
        while True:
            chunk = os.read(fd, 65536)
            if not chunk:
                break
            total += len(chunk)
            if total > MAX_MARKER_BYTES:
                raise VerifyError("owner marker is too large: %s" % path)
            chunks.append(chunk)
    finally:
        os.close(fd)

    try:
        data = json.loads(b"".join(chunks).decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise VerifyError("owner marker is not valid JSON: %s" % exc)
    if not isinstance(data, dict) or data.get("schema") != MARKER_SCHEMA:
        raise VerifyError("owner marker has an unknown schema; refusing")
    for key in ("task_id", "owner", "repo", "worktree", "created_at"):
        if not isinstance(data.get(key), str) or not data[key].strip():
            raise VerifyError("owner marker is missing %s; refusing" % key)
    return data


# ---------------------------------------------------------------------------
# Commands
# ---------------------------------------------------------------------------


def cmd_create(args: argparse.Namespace) -> int:
    root = resolve_root(args.root, create=True)
    owner = resolve_owner(args.owner)
    task_id = clean_field(args.task_id, "task id")
    purpose = clean_field(args.purpose, "purpose")
    repo = require_repo(args.repo)
    sha = resolve_ref(repo, args.ref)
    if not math.isfinite(args.ttl_hours) or args.ttl_hours <= 0:
        raise VerifyError("--ttl-hours must be greater than zero")

    worktree = ""
    last_error = ""
    for _ in range(NAME_ATTEMPTS):
        name = "%s-%s-%s" % (_slug(task_id), _slug(purpose), secrets.token_hex(4))
        candidate = os.path.join(root, name)
        if os.path.lexists(candidate):
            continue
        added = git(repo, "worktree", "add", "--detach", candidate, sha)
        if added.returncode == 0:
            worktree = _real(candidate)
            break
        last_error = (added.stderr or added.stdout).strip()
    if not worktree:
        raise VerifyError("git worktree add failed: %s" % (last_error or "unknown error"))

    marker = {
        "schema": MARKER_SCHEMA,
        "task_id": task_id,
        "purpose": purpose,
        "owner": owner,
        "created_at": _iso(_utc_now()),
        "ttl_hours": float(args.ttl_hours),
        "repo": repo,
        "requested_ref": args.ref,
        "ref": sha,
        "worktree": worktree,
    }
    marker.update(_session_fields())
    try:
        _write_marker(worktree, marker)
    except Exception:
        # Only the tree this call just created is removed; never touch a
        # pre-existing directory (the name was checked to be absent above).
        git(repo, "worktree", "remove", worktree)
        raise

    if args.json:
        print(json.dumps({"ok": True, "path": worktree, "marker": marker}, ensure_ascii=False))
    else:
        print(worktree)
    return 0


def _list_items(root: str, ttl_override: Optional[float]) -> List[Dict[str, Any]]:
    if not os.path.isdir(root):
        return []
    items: List[Dict[str, Any]] = []
    for name in sorted(os.listdir(root)):
        path = os.path.join(root, name)
        if os.path.islink(path):
            items.append({"name": name, "path": path, "status": "symlink"})
            continue
        try:
            st = os.lstat(path)
        except OSError as exc:
            items.append({"name": name, "path": path, "status": "unreadable: %s" % exc})
            continue
        if not stat.S_ISDIR(st.st_mode):
            continue
        item: Dict[str, Any] = {"name": name, "path": path}
        try:
            marker = _read_marker(path)
        except VerifyError as exc:
            item["status"] = "unmarked" if "no owner marker" in str(exc) else "invalid"
            item["detail"] = str(exc)
            items.append(item)
            continue
        ttl = ttl_override
        if ttl is None:
            raw_ttl = marker.get("ttl_hours", DEFAULT_TTL_HOURS)
            ttl = float(raw_ttl) if isinstance(raw_ttl, (int, float)) else DEFAULT_TTL_HOURS
        try:
            if not math.isfinite(ttl) or ttl <= 0:
                raise ValueError("invalid TTL")
            created = _parse_iso(marker["created_at"])
            expires = created + timedelta(hours=ttl)
        except (ValueError, OverflowError, TypeError) as exc:
            item.update({"status": "invalid", "detail": str(exc)})
            items.append(item)
            continue
        now = _utc_now()
        item.update(
            {
                "status": "ok",
                "task_id": marker["task_id"],
                "purpose": marker.get("purpose", ""),
                "owner": marker["owner"],
                "repo": marker["repo"],
                "created_at": marker["created_at"],
                "age_seconds": int((now - created).total_seconds()),
                "expires_at": _iso(expires),
                "expired": now >= expires,
            }
        )
        items.append(item)
    return items


def cmd_list(args: argparse.Namespace) -> int:
    root = resolve_root(args.root, create=False)
    ttl_override = args.ttl_hours
    if ttl_override is not None and (not math.isfinite(ttl_override) or ttl_override <= 0):
        raise VerifyError("--ttl-hours must be greater than zero")
    items = _list_items(root, ttl_override)

    if args.json:
        print(json.dumps({"root": root, "items": items}, ensure_ascii=False, indent=2))
        return 0
    if not items:
        print("no verification worktrees under %s" % root)
        return 0
    print(
        "%-42s %-24s %-22s %-8s %-9s %s"
        % ("NAME", "TASK", "OWNER", "AGE", "EXPIRED", "STATUS")
    )
    for item in items:
        if item["status"] != "ok":
            print(
                "%-42s %-24s %-22s %-8s %-9s %s"
                % (item["name"], "-", "-", "-", "-", item["status"])
            )
            continue
        print(
            "%-42s %-24s %-22s %-8s %-9s %s"
            % (
                item["name"],
                item["task_id"][:24],
                item["owner"][:22],
                _human_age(item["age_seconds"]),
                "yes" if item["expired"] else "no",
                "ok",
            )
        )
    return 0


def _target_inside_root(root: str, raw_path: str) -> str:
    """Return the real path of a direct child of root, or refuse."""
    target = os.path.abspath(os.path.expanduser(raw_path))
    if os.path.islink(target):
        raise VerifyError("refusing to remove a symlink: %s" % target)
    real = _real(target)
    if os.path.dirname(real) != root or os.path.basename(real) != os.path.basename(target):
        raise VerifyError("path is not a direct child of %s: %s" % (root, target))
    return real


def cmd_remove(args: argparse.Namespace) -> int:
    root = resolve_root(args.root, create=False)
    owner = resolve_owner(args.owner)
    task_filter = clean_field(args.task_id, "task id") if args.task_id else None
    target = _target_inside_root(root, args.path)

    if not os.path.lexists(target):
        raise VerifyError("worktree is already missing: %s" % target)
    st = os.lstat(target)
    if not stat.S_ISDIR(st.st_mode):
        raise VerifyError("not a directory: %s" % target)

    marker = _read_marker(target)
    if marker["owner"] != owner:
        raise VerifyError(
            "owner marker names %r, not %r; refusing to delete another owner's worktree"
            % (marker["owner"], owner)
        )
    if task_filter is not None and marker["task_id"] != task_filter:
        raise VerifyError(
            "owner marker names task %r, not %r; refusing"
            % (marker["task_id"], task_filter)
        )
    if _real(marker["worktree"]) != target:
        raise VerifyError("owner marker points at a different worktree; refusing")
    repo = require_repo(marker["repo"])
    if args.repo is not None and require_repo(args.repo) != repo:
        raise VerifyError("--repo does not match the repository in the owner marker")
    if _real(marker["repo"]) != repo:
        raise VerifyError("owner marker repository is not the canonical path; refusing")

    registered = registered_worktrees(repo)
    if target in registered:
        ignored = git(target, "ls-files", "--others", "--ignored", "--exclude-standard", "-z")
        if ignored.returncode != 0:
            raise VerifyError("cannot inspect ignored files; refusing")
        if any(name and name != MARKER_NAME for name in ignored.stdout.split("\0")):
            raise VerifyError("ignored files exist in worktree; refusing")
        # Last-chance hook for callers driving this primitive (kos-cleanup's
        # verify-worktrees sweep): re-read the marker and re-check every gate on
        # the freshest content right before the marker is unlinked.
        validator = getattr(args, "marker_validator", None)
        if validator is not None:
            latest = _read_marker(target)
            if latest != marker:
                raise VerifyError("owner marker changed during removal; refusing")
            validator(latest)
        # Git considers the marker an untracked file. Remove only this marker
        # temporarily, restoring it if Git refuses a dirty or locked tree.
        marker_path = os.path.join(target, MARKER_NAME)
        try:
            os.unlink(marker_path)
        except OSError as exc:
            raise VerifyError("cannot temporarily remove the owner marker: %s" % exc)
        try:
            removed = git(repo, "worktree", "remove", target)
        except Exception:
            _restore_marker(target, marker)
            raise
        if removed.returncode != 0:
            _restore_marker(target, marker)
            detail = (removed.stderr or removed.stdout).strip()
            raise VerifyError(
                "git worktree remove refused (dirty tree or lock?); "
                "inspect it yourself, this tool does not force: %s" % detail
            )
    else:
        raise VerifyError("worktree is not registered in the marked repository; refusing")

    if os.path.lexists(target):
        raise VerifyError("git reported success but the directory still exists: %s" % target)

    # Do not prune: it would also remove other missing worktree records.
    if target in registered_worktrees(repo):
        raise VerifyError("git worktree record still lists %s" % target)

    if args.json:
        print(json.dumps({"ok": True, "path": target, "repo": repo}, ensure_ascii=False))
    else:
        print("removed %s" % target)
    return 0


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def _add_common(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--root",
        default=os.environ.get("KOS_VERIFY_HOME") or DEFAULT_ROOT,
        help="worktree root (default: ~/.kos-verify or $KOS_VERIFY_HOME)",
    )
    parser.add_argument(
        "--owner",
        default=None,
        help="stable owner token; defaults to $KOS_VERIFY_OWNER or the current session id",
    )
    parser.add_argument("--json", action="store_true", help="emit one JSON object")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="kos_verify_worktree.py",
        description="Create and list owned verification worktrees; use kos_cleanup.py for routine cleanup.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    create = sub.add_parser("create", help="create a detached worktree with an owner marker")
    create.add_argument("--repo", required=True, help="repository to create the worktree from")
    create.add_argument("--ref", default="HEAD", help="commit-ish to check out (default: HEAD)")
    create.add_argument("--task-id", required=True, help="task id recorded in the marker")
    create.add_argument("--purpose", required=True, help="short purpose, e.g. premerge-tests")
    create.add_argument(
        "--ttl-hours",
        type=float,
        default=DEFAULT_TTL_HOURS,
        help="age at which list marks the worktree expired (default: 24)",
    )
    _add_common(create)
    create.set_defaults(func=cmd_create)

    listing = sub.add_parser("list", help="list worktrees, owners and expiry")
    listing.add_argument(
        "--ttl-hours",
        type=float,
        default=None,
        help="override the marker TTL when computing expiry",
    )
    _add_common(listing)
    listing.set_defaults(func=cmd_list)

    remove = sub.add_parser("remove", help="low-level removal primitive; use kos_cleanup.py for routine cleanup")
    remove.add_argument("path", help="worktree path returned by create")
    remove.add_argument("--task-id", default=None, help="also require this task id")
    remove.add_argument("--repo", default=None, help="also require this repository")
    _add_common(remove)
    remove.set_defaults(func=cmd_remove)
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except VerifyError as exc:
        print("kos_verify_worktree: %s" % exc, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
