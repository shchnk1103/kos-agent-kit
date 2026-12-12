#!/usr/bin/env python3
"""kos-cleanup: L-01 task-resource cleanup (phase doc KOS-WORKSPACE-001-PHASE-R2, S5; guards of section 4.1).

Modes:

* dry-run (default)  inventory every ``live`` ledger row of the Assignment, evaluate the section 4.1 guards and report
                     per row ``res_id / action / result / token`` plus the orphans under the task root. Read-only: no
                     file, index or ref is written (``git --no-optional-locks``), nothing is fetched; a local branch
                     that is not an ancestor of ``<remote>/<default>`` is checked against the remote's archive tags with
                     a read-only ``git ls-remote``.
* ``--apply``        Design Rev 3 D:385-401 and phase doc section 4.1: records the trigger (``--triggered-by``), runs
                     ``git fetch <remote> <default>`` and records that commit, reads the records *at that commit*,
                     resolves Assignment -> AUTH (``cleanup_task_resources``, ``kos.resource-ledger`` slot) -> accepted
                     Decision through A-01 with the fixed 18-token exclusion floor, checks the snapshot digest of the
                     rows at ``--snapshot-commit`` against the AUTH extension and its ``artifact_bindings``, then
                     deletes only rows inside the snapshot (``res_ids``) or the bounded ``future_rows`` class whose
                     ``release_trigger`` fired and that pass every guard. Anything unresolvable is UNKNOWN (exit 2) and
                     nothing is deleted. ``"1.0-proposed"``, ``--accept-proposed`` and ``--as-of`` are never accepted.
                     A ``cleanup_receipt`` (schema ``kos-workspace-reports-v1``) is emitted for every run that reached
                     the default-branch commit and the snapshot digest; the tool never writes records, so the AUTH stays
                     ``unconsumed`` (the record writer appends the receipt and marks consumption, V-L01-20).
* ``verify-worktrees``  inventories verification worktrees created by ``kos_verify_worktree.py``.
                     Matching owner, task and expiry are reported for review. With ``--apply`` (which requires both
                     ``--owner`` and ``--task-id``) only entries whose freshly re-read marker still matches the owner,
                     the task and the TTL are removed, each through ``kos_verify_worktree.cmd_remove``. Before any
                     deletion a bounded ledger-membership check runs over the marker repository's Profile record roots
                     (or explicit ``--records-root``): every ``kos.resource-ledger`` row locator that is an absolute
                     path is compared with the candidate. A hit, an unreadable records root or an undecidable check
                     turns the entry into ``manual`` (``ledger_member`` / ``records_unreadable``) and it is never
                     deleted. This rests on the namespace Decision recorded in ``ops/agent-execution.md``:
                     ``~/.kos-verify`` is a dedicated namespace outside the L-01 resource ledger.

Guards (all fail-closed; first hit per row is its token): realpath inside ``--task-root`` or a ``--provider-root``
that is itself a ledger row, target not a symlink (``symlink_or_root_escape``); same ``st_dev`` as the root, no mount
point inside, file-system type in the allowlist (``virtual_or_foreign_mount``); no write in 24 h / no future timestamp
(``recent_write_24h`` / ``clock_skew``); caller cwd and every process outside the target with global visibility
(``open_files`` / ``tool_unavailable``); worktrees clean, no ignored files, not main, not locked; local branches
(locator ``refs/heads/<b>``) an ancestor of the fetched default commit or pointed at by a pushed ``archive/*`` tag,
not checked out anywhere and not HEAD; remote locators (``<remote>:<ref>``) are always skipped
(``remote_branch_delete``); evidence-hold / keep rows are never touched. Before each deletion the target is re-checked
(``inventory_changed``). Command builders never carry force-type arguments (``force_flags``).

FIX-1 (AUTH-KOS-WORKSPACE-001-R2-E1-FIX): ``clone`` rows also pass a git-state guard (uncommitted, untracked, ignored,
unpushed commits, stash: ``dirty_worktree`` / ``ignored_files_in_worktree``; a failed probe is ``tool_unavailable``,
never "clean"); with an AUTH, ``--host`` must be one of the AUTH ``hosts`` and ``--task-root`` must equal the AUTH
``future_rows.task_root_prefix`` (``authorization_target_mismatch`` / ``record_unreadable``, exit 2, nothing deleted);
the operator parameters are echoed in ``bound_parameters``; a branch is re-checked with ``git worktree list`` and
``symbolic-ref`` right before ``update-ref -d``; directories are removed through an fd-based walk that re-checks the target identity on the opened
descriptor and never crosses a device; an ``--apply`` run without a receipt reports why in ``receipt_status`` with an
exit-2 ``tool_result``.

FIX-2 (AUTH-KOS-WORKSPACE-001-R2-FIX-2): ``--trigger`` / ``--closeout`` stay echoed only (R2F1-01 stopped, known
limitation: deriving them fail-closed from the records fails existing ``--apply`` tests, whose fixture Assignment is
``active`` and whose rows need not record a merged PR, and those tests may only be appended to). The clone probe for
unpushed commits also counts commits reachable only from tags, notes or other non-remote refs (``--exclude=refs/remotes/*
--exclude=refs/stash --all``), and both ``git status`` probes run with ``--ignore-submodules=none``. Every git
subprocess runs without inherited ``GIT_*`` variables (``GIT_DIR`` / ``GIT_WORK_TREE`` injection). Clone cleanup also verifies remote-tracking refs against the remote and checks recursive submodule commits.

B16 (documented output marker): every ``tool_unavailable`` diagnostic of this tool carries the message prefix
``probe unavailable: `` (``kw.PREFIX_TOOL_UNAVAILABLE``), so a caller can recognise "probe unavailable" without parsing
prose. No other exit-1 token carries that prefix, and the exit code of ``tool_unavailable`` stays 1 (KOS3517); moving
it to 2 would need a separate substantive Decision.

Exit codes (section 3.3): 0 pass (info tokens such as ``orphan_reported`` allowed), 1 at least one blocking token,
2 UNKNOWN, 64 usage. Output is deterministic JSON (sorted keys) with a ``tool_result``. Standard library only;
Python >= 3.10.
"""

from __future__ import annotations

import argparse
import contextlib
import hashlib
import io
import math
import os
import re
import shutil
import socket
import stat
import subprocess
import sys
import tempfile
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Callable, Iterable, Mapping

sys.path.insert(0, str(Path(__file__).resolve().parent))

import re

import kos_verify_worktree as vw  # noqa: E402
import kos_workspace as kw  # noqa: E402

# Scope is free text. Tokens are pieces between separators, compared whole, so a shorter id cannot hide inside a longer one.
_SCOPE_SPLIT = re.compile(r"[\s,;:()\[\]{}]+")


def scope_tokens(scope: str) -> set[str]:
    return {piece for piece in _SCOPE_SPLIT.split(scope) if piece}


def _absent(tokens: set[str], values: Iterable[Any]) -> list[str]:
    """Values the extension grants that are not whole scope tokens. ``RES-1`` does not cover ``RES-10``."""
    return [str(value) for value in values if str(value) not in tokens]


def scope_extension_mismatches(scope: str, tokens: set[str], ext: Mapping[str, Any]) -> list[str]:
    """Fail closed: every checkable grant in the extension must appear as an exact scope token.

    A field the scope simply omits is a mismatch, not a pass. Comparison is whole tokens split on
    separators, never a substring.
    """
    mismatches: list[str] = []
    if not isinstance(scope, str):
        return ["scope is not text"]
    missing_ids = _absent(tokens, ext.get("res_ids") or [])
    if missing_ids:
        mismatches.append("res_ids not named in scope: " + ", ".join(missing_ids))
    missing_hosts = _absent(tokens, ext.get("hosts") or [])
    if missing_hosts:
        mismatches.append("hosts not named in scope: " + ", ".join(missing_hosts))
    digest = ext.get("snapshot_sha256")
    if isinstance(digest, str) and digest and digest not in tokens:
        mismatches.append("snapshot_sha256 in scope is not the extension digest")
    future = ext.get("future_rows")
    if isinstance(future, Mapping):
        missing_kinds = _absent(tokens, future.get("kinds") or [])
        if missing_kinds:
            mismatches.append("future_rows.kinds not named in scope: " + ", ".join(missing_kinds))
        retention = future.get("retention")
        if isinstance(retention, str) and retention not in tokens:
            mismatches.append(f"future_rows.retention {retention!r} is not a scope token")
        prefix = future.get("task_root_prefix")
        if isinstance(prefix, str) and prefix not in tokens:
            mismatches.append("future_rows.task_root_prefix is not a scope token")
        for key in ("max_rows", "max_bytes"):
            value = future.get(key)
            if value is not None and str(value) not in tokens:
                mismatches.append(f"future_rows.{key} {value!r} is not a scope token")
    return mismatches

TOOL = "kos-cleanup"
LEDGER = "kos.resource-ledger"
ACTION = "cleanup_task_resources"
DAY = 86400
SKEW = 300
# Tokens that leave a row untouched by policy (action "skip"); every other token is a guard hit ("release-failed").
SKIP_TOKENS = frozenset({"remote_branch_delete", "row_outside_snapshot_or_bounds", "other_task", "keep_row",
                         "evidence_hold_original", "operate_non_leased_resource"})


class UsageError(Exception):
    pass


Runner = Callable[[list[str]], "tuple[int, str, str]"]


def scrubbed_environment() -> dict[str, str]:
    """FIX-2 R2F1-02: the process environment without any ``GIT_*`` variable, so an inherited ``GIT_DIR``,
    ``GIT_WORK_TREE``, ``GIT_INDEX_FILE``, ``GIT_CONFIG_*`` ... cannot redirect a probe to another repository."""
    return {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}


def run(command: list[str]) -> tuple[int, str, str]:
    try:
        completed = subprocess.run(command, capture_output=True, text=True, timeout=120, check=False, env=scrubbed_environment())
    except (OSError, subprocess.TimeoutExpired) as error:
        return 127, "", str(error)
    return completed.returncode, completed.stdout, completed.stderr


# --------------------------------------------------------------------------
# Command builders (V-L01-12: none of them may carry a force-type argument).
# --------------------------------------------------------------------------
def git_cmd(repo: str, *args: str) -> list[str]:
    return ["git", "--no-optional-locks", "-C", repo, *args]


def cmd_status(path: str) -> list[str]:
    return git_cmd(path, "status", "--porcelain", "--untracked-files=all", "--ignore-submodules=none")


def cmd_status_ignored(path: str) -> list[str]:
    return git_cmd(path, "status", "--porcelain", "--ignored", "--ignore-submodules=none")


def cmd_worktree_list(repo: str) -> list[str]:
    return git_cmd(repo, "worktree", "list", "--porcelain")


def cmd_worktree_remove(main: str, path: str) -> list[str]:
    return git_cmd(main, "worktree", "remove", path)


def cmd_toplevel(repo: str) -> list[str]:
    return git_cmd(repo, "rev-parse", "--show-toplevel")


def cmd_rev_parse(repo: str, rev: str) -> list[str]:
    return git_cmd(repo, "rev-parse", "--verify", "--quiet", rev)


def cmd_symbolic_head(repo: str) -> list[str]:
    return git_cmd(repo, "symbolic-ref", "-q", "HEAD")


def cmd_is_ancestor(repo: str, commit: str, tip: str) -> list[str]:
    return git_cmd(repo, "merge-base", "--is-ancestor", commit, tip)


def cmd_archive_tags(repo: str, remote: str) -> list[str]:
    return git_cmd(repo, "ls-remote", "--tags", remote, "refs/tags/archive/*")


def cmd_fetch(repo: str, remote: str, default: str) -> list[str]:
    return git_cmd(repo, "fetch", "--no-tags", remote, f"refs/heads/{default}")


def cmd_ls_tree(repo: str, commit: str, roots: Iterable[str]) -> list[str]:
    return git_cmd(repo, "ls-tree", "-r", "--full-tree", commit, "--", *roots)


def cmd_show(repo: str, commit: str, path: str) -> list[str]:
    return git_cmd(repo, "show", f"{commit}:{path}")


def cmd_branch_delete(repo: str, branch: str, expected: str) -> list[str]:
    return git_cmd(repo, "update-ref", "-d", f"refs/heads/{branch}", expected)


def cmd_unpushed(repo: str) -> list[str]:
    """FIX-1 R2S5-01: commits on any local branch or HEAD that no remote-tracking ref contains. FIX-2 R2F1-02: also the
    commits reachable from any other non-remote ref (tags, notes, replace refs ...; the stash is probed separately):
    the second ``--not`` turns the following ``--all`` back to a positive set, so the probe is
    ``branches + HEAD + (all refs except refs/remotes/* and refs/stash)`` minus ``--remotes``."""
    return git_cmd(repo, "rev-list", "--branches", "HEAD", "--not", "--remotes", "--not",
                   "--exclude=refs/remotes/*", "--exclude=refs/stash", "--all")


def cmd_stash_list(repo: str) -> list[str]:
    return git_cmd(repo, "stash", "list")


BUILDERS: tuple[Callable[..., list[str]], ...] = (
    cmd_status, cmd_status_ignored, cmd_worktree_list, cmd_worktree_remove, cmd_toplevel, cmd_rev_parse,
    cmd_symbolic_head, cmd_is_ancestor, cmd_archive_tags, cmd_fetch, cmd_ls_tree, cmd_show, cmd_branch_delete,
    cmd_unpushed, cmd_stash_list,
)


def force_arguments(command: Iterable[str]) -> list[str]:
    return [item for item in command if item in kw.FORCE_ARGUMENTS or item.startswith("+")]


# --------------------------------------------------------------------------
# Probes (tests inject fakes; the CLI always uses this class).
# --------------------------------------------------------------------------
def within(path: str, root: str) -> bool:
    return path == root or path.startswith(root.rstrip(os.sep) + os.sep)


def _unescape_mount(text: str) -> str:
    return text.replace("\\040", " ").replace("\\011", "\t").replace("\\012", "\n").replace("\\134", "\\")


class Probes:
    """Read-only host probes. Every method either answers or raises / returns ``None``; callers map that to
    ``tool_unavailable``."""

    def __init__(self, runner: Runner = run, proc_root: str = "/proc", platform: str = sys.platform) -> None:
        self.runner = runner
        self.proc_root = proc_root
        self.platform = platform

    # clock and process
    def now(self) -> datetime:
        return datetime.now(timezone.utc)

    def cwd(self) -> str:
        return os.path.realpath(os.getcwd())

    def euid(self) -> int:
        return os.geteuid() if hasattr(os, "geteuid") else -1

    # file system
    def lstat(self, path: str) -> os.stat_result:
        return os.lstat(path)

    def scandir(self, path: str) -> list[os.DirEntry]:
        with os.scandir(path) as entries:
            return list(entries)

    def ismount(self, path: str) -> bool:
        return os.path.ismount(path)

    def listdir(self, path: str) -> list[str]:
        return os.listdir(path)

    def readlink(self, path: str) -> str:
        return os.readlink(path)

    def mount_table(self) -> list[tuple[str, str]] | None:
        """``(mount point, fstype)`` pairs, or ``None`` when the probe is unavailable or unparsable."""
        if self.platform.startswith("linux"):
            try:
                text = Path(self.proc_root, "self", "mountinfo").read_text(encoding="utf-8")
            except OSError:
                return None
            table = []
            for line in text.splitlines():
                left, sep, right = line.partition(" - ")
                fields, tail = left.split(), right.split()
                if not sep or len(fields) < 5 or not tail:
                    return None
                table.append((_unescape_mount(fields[4]), tail[0]))
            return table or None
        if self.platform == "darwin":
            code, out, _err = self.runner(["/sbin/mount"])
            if code != 0:
                return None
            table = []
            for line in out.splitlines():
                head, sep, rest = line.partition(" on ")
                point, sep2, options = rest.rpartition(" (")
                if not sep or not sep2 or not options:
                    return None
                table.append((point, options.split(",")[0].strip(" )")))
            return table or None
        return None

    def fstype(self, path: str) -> str | None:
        table = self.mount_table()
        if not table:
            return None
        matches = [(len(point), kind) for point, kind in table if within(path, point) or point == "/"]
        return max(matches)[1] if matches else None

    def open_holders(self, target: str) -> tuple[list[str] | None, str]:
        """Holders of ``target`` (``None`` when the probe failed) and the visibility (``global`` / ``partial``)."""
        if self.platform.startswith("linux"):
            return self._linux_holders(target)
        if self.platform == "darwin":
            return self._lsof_holders(target)
        return None, "partial"

    def _linux_holders(self, target: str) -> tuple[list[str] | None, str]:
        try:
            pids = sorted(name for name in self.listdir(self.proc_root) if name.isdigit())
        except OSError:
            return None, "partial"
        holders: list[str] = []
        partial = False

        def link(path: str) -> str | None:
            nonlocal partial
            try:
                return self.readlink(path).removesuffix(" (deleted)")
            except FileNotFoundError:
                return None
            except OSError:
                partial = True
                return None

        for pid in pids:
            base = os.path.join(self.proc_root, pid)
            cwd = link(os.path.join(base, "cwd"))
            if cwd is not None and within(cwd, target):
                holders.append(f"{pid}:cwd")
            try:
                fds = self.listdir(os.path.join(base, "fd"))
            except FileNotFoundError:
                continue
            except OSError:
                partial = True
                continue
            for fd in fds:
                name = link(os.path.join(base, "fd", fd))
                if name is not None and within(name, target):
                    holders.append(f"{pid}:{fd}")
        return holders, "partial" if partial else "global"

    def _lsof_holders(self, target: str) -> tuple[list[str] | None, str]:
        visibility = "global" if self.euid() == 0 else "partial"
        code, out, err = self.runner(["lsof", "-n", "-P", "-F", "pn", "+D", target])
        if code == 1 and not out and not err:
            return [], visibility
        if code != 0:
            return None, visibility
        holders = [line[1:] for line in out.splitlines() if line.startswith("p")]
        if not holders:
            return None, visibility
        return holders, visibility

    def rmtree_safe(self) -> bool:
        return getattr(shutil.rmtree, "avoids_symlink_attacks", False) is True

    def remove_tree(self, path: str) -> None:
        shutil.rmtree(path)

    def remove_file(self, path: str) -> None:
        os.unlink(path)

    def fstat(self, fd: int) -> os.stat_result:
        return os.fstat(fd)

    def record_identity_check(self, item: "Item", observation: dict[str, Any]) -> None:
        """Persist the delete-time identity observation on the row (B04).

        Called after the matched re-lstat and before any deletion. A refusal here must abort the row:
        deleting without a recordable identity observation is not allowed.
        """
        item.detail["identity_check"] = observation

    def remove_checked(self, path: str, identity: tuple[int, int], is_dir: bool,
                       before_unlink: Callable[[], None] | None = None,
                       before_rmdir: Callable[[], None] | None = None) -> None:
        """Delete only after comparing the opened / parent-relative object with ``identity``.

        ``before_unlink`` / ``before_rmdir`` are test seams between the final identity check and its name-based
        unlink / rmdir. No production callback is supplied: these seams do not add a lock or make the two system
        calls atomic. Directories are emptied through descriptors and never across a device. The final unlink /
        rmdir remains a documented, bounded name-resolution window (R2S5-09, B04).
        """
        parent, name = os.path.split(path.rstrip(os.sep))
        parent_fd = os.open(parent or os.sep, os.O_RDONLY | os.O_DIRECTORY)
        try:
            if not is_dir:
                info = os.lstat(name, dir_fd=parent_fd)
                if stat.S_ISLNK(info.st_mode) or (self.identity_dev(info), info.st_ino) != identity:
                    raise ChangedError("target was replaced right before unlink")
                if before_unlink is not None:
                    before_unlink()
                os.unlink(name, dir_fd=parent_fd)
                return
            fd = os.open(name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent_fd)
            try:
                info = self.fstat(fd)
                if (self.identity_dev(info), info.st_ino) != identity:
                    raise ChangedError("target was replaced right before delete (identity of the opened directory differs)")
                self._empty_dir(fd, os.fstat(fd).st_dev)
            finally:
                os.close(fd)
            if before_rmdir is not None:
                before_rmdir()
            os.rmdir(name, dir_fd=parent_fd)
        finally:
            os.close(parent_fd)

    def identity_dev(self, info: os.stat_result) -> int:
        return info.st_dev

    def _empty_dir(self, fd: int, device: int) -> None:
        with os.scandir(fd) as entries:
            items = sorted(entries, key=lambda entry: entry.name)
        for entry in items:
            info = os.lstat(entry.name, dir_fd=fd)
            if stat.S_ISDIR(info.st_mode):
                if info.st_dev != device:
                    raise ChangedError(f"{entry.name} is on another device")
                child = os.open(entry.name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=fd)
                try:
                    opened = os.fstat(child)
                    if (opened.st_dev, opened.st_ino) != (info.st_dev, info.st_ino):
                        raise ChangedError(f"{entry.name} changed while walking")
                    self._empty_dir(child, device)
                finally:
                    os.close(child)
                os.rmdir(entry.name, dir_fd=fd)
            else:
                os.unlink(entry.name, dir_fd=fd)


class ChangedError(OSError):
    """The delete target (or a descendant) is not the object the guards inspected."""


def tree_entries(probes: Probes, target: str) -> list[tuple[str, os.stat_result]]:
    """``target`` and every descendant (``scandir`` without following symlinks), each with its ``lstat``."""
    first = probes.lstat(target)
    entries = [(target, first)]
    stack = [target] if stat.S_ISDIR(first.st_mode) else []
    while stack:
        current = stack.pop()
        for entry in sorted(probes.scandir(current), key=lambda item: item.name):
            info = probes.lstat(entry.path)
            entries.append((entry.path, info))
            if stat.S_ISDIR(info.st_mode):
                stack.append(entry.path)
    return entries


def tree_snapshot(root: str) -> list[tuple[str, int, int, int]]:
    """``(path, size, mtime_ns, mode)`` of ``root`` and its descendants (V-L01-6 / V-X-5)."""
    found = []
    for current, dirnames, filenames in os.walk(root, followlinks=False):
        for name in sorted(dirnames) + sorted(filenames):
            path = os.path.join(current, name)
            info = os.lstat(path)
            found.append((os.path.relpath(path, root), info.st_size, info.st_mtime_ns, info.st_mode))
    return sorted(found)


# --------------------------------------------------------------------------
# Rows
# --------------------------------------------------------------------------
@dataclass
class Item:
    res_id: str
    row: Mapping[str, Any]
    action: str = "delete"
    result: str = "pending"
    token: str | None = None
    message: str = ""
    coverage: str | None = None
    target: str | None = None
    identity: tuple[int, int] | str | None = None
    is_dir: bool = False
    size: int = 0
    detail: dict[str, Any] = field(default_factory=dict)

    def stop(self, token: str | None, message: str = "") -> None:
        if self.result != "pending":
            return
        self.token, self.message = token, message
        if token is None or token in SKIP_TOKENS:
            self.action, self.result = "skip", "skipped"
        else:
            self.result = "release-failed"

    @property
    def open(self) -> bool:
        return self.result == "pending"


@dataclass
class Options:
    assignment_id: str
    task_root: str
    records_roots: list[str]
    project_root: str = "."
    git_dir: str | None = None
    auth: str | None = None
    apply: bool = False
    accept_proposed: bool = False
    as_of: datetime | None = None
    remote: str = "origin"
    default_branch: str = "main"
    provider_roots: list[str] = field(default_factory=list)
    triggers: list[str] = field(default_factory=list)
    # Receipt fields are operator-supplied and never defaulted. A cleanup receipt names exactly one
    # closed-set trigger; the repeatable --trigger list still decides which rows have fired.
    receipt_trigger: str | None = None
    evidence: str | None = None
    evidence_sha256: str | None = None
    scope_hash: str | None = None
    closeout: bool = False
    snapshot_commit: str | None = None
    triggered_by: str | None = None
    run_id: str | None = None
    host: str = ""
    fstype_deny: list[str] = field(default_factory=list)


class Cleanup:
    def __init__(self, options: Options, probes: Probes, runner: Runner, before_delete: Callable[[], None] | None = None) -> None:
        self.o = options
        self.probes = probes
        self.runner = runner
        self.before_delete = before_delete
        self.diagnostics: list[kw.Diagnostic] = []
        self.non_authoritative = False
        self.commands: list[list[str]] = []
        self.output: dict[str, Any] = {}
        self.ext: Mapping[str, Any] | None = None
        self.auth: Mapping[str, Any] | None = None
        self.default_commit: str | None = None
        self.repo: str | None = None
        self.chain: list[dict[str, Any]] = []
        self.snapshot_digest: str | None = None
        self.items: list[Item] = []
        self.task_root = os.path.realpath(options.task_root)
        self.provider_roots: list[str] = []
        self.binding_failed = False
        profile, profile_found = kw.read_profile(Path(options.project_root))
        for item in profile_found:
            self.add(item.token, item.path, item.message, item.res_id)
        self.limits = kw.profile_limits(profile)
        # None: no filesystem block, so no extra narrowing. (): present but unparseable, which denies below.
        self.filesystem = kw.profile_filesystem(profile)

    # helpers ------------------------------------------------------------
    def add(self, token: str, path: str, message: str = "", res_id: str | None = None) -> None:
        item = kw.diag(token, path, res_id, message)
        if item not in self.diagnostics:
            self.diagnostics.append(item)

    @property
    def fatal(self) -> bool:
        return kw.exit_code_for(self.diagnostics) == kw.EXIT_UNKNOWN

    def git(self, command: list[str]) -> tuple[int, str, str]:
        forced = force_arguments(command)
        if forced:
            self.add("force_flags", "$command", f"refused to run a command with {forced}")
            return 126, "", "force-type argument refused"
        self.commands.append(list(command))
        return self.runner(command)

    # records ------------------------------------------------------------
    def load_working_tree(self) -> list[dict[str, Any]]:
        records, found = kw.load_records_checked(Path(self.o.project_root), self.o.records_roots, limits=self.limits)
        self.diagnostics.extend(found)
        return records

    def load_at_commit(self, commit: str) -> tuple[list[dict[str, Any]], dict[str, tuple[str, str]]]:
        """Records of ``commit`` (written into a private temporary directory) and record_id -> (path, blob)."""
        assert self.repo is not None
        code, out, err = self.git(cmd_ls_tree(self.repo, commit, self.o.records_roots))
        if code != 0:
            self.add("record_unreadable", "$git", f"git ls-tree {commit} failed: {err.strip()[:200]}")
            return [], {}
        blobs: dict[str, tuple[str, str]] = {}
        with tempfile.TemporaryDirectory(prefix="kos-cleanup-records-") as temp:
            for line in out.splitlines():
                meta, _tab, path = line.partition("\t")
                parts = meta.split()
                if len(parts) != 3 or parts[1] != "blob" or not path.endswith(".md"):
                    continue
                code, text, err = self.git(cmd_show(self.repo, commit, path))
                if code != 0:
                    self.add("record_unreadable", path, f"git show failed: {err.strip()[:200]}")
                    continue
                destination = Path(temp, path)
                destination.parent.mkdir(parents=True, exist_ok=True)
                destination.write_text(text, encoding="utf-8")
                envelope = kw.record_envelope_text(text, limits=self.limits)
                if isinstance(envelope, dict) and isinstance(envelope.get("record_id"), str):
                    blobs.setdefault(envelope["record_id"], (path, parts[2]))
            for root in self.o.records_roots:
                Path(temp, root).mkdir(parents=True, exist_ok=True)
            records, found = kw.load_records_checked(Path(temp), self.o.records_roots, limits=self.limits)
        self.diagnostics.extend(found)
        return records, blobs

    # A-01 ----------------------------------------------------------------
    def resolve(self, records: list[dict[str, Any]], assignment: Mapping[str, Any], as_of: datetime,
                blobs: Mapping[str, tuple[str, str]] | None) -> None:
        assert self.o.auth is not None
        resolution = kw.resolve_authorization(records, assignment, self.o.auth, slot=LEDGER, as_of=as_of,
                                              required_action=ACTION, accept_proposed=self.o.accept_proposed)
        self.diagnostics.extend(resolution.diagnostics)
        self.non_authoritative |= resolution.non_authoritative
        if not resolution.ok or resolution.authorization is None:
            return
        self.auth = resolution.authorization
        self.diagnostics.extend(kw.check_exclusion_floor(self.auth, ACTION))
        view = kw.interpret_extensions(self.auth, f"$.{self.o.auth}", accept_proposed=self.o.accept_proposed, record_type="authorization")
        ext = view.values.get(LEDGER)
        if ext is None or "snapshot_sha256" not in ext or "hosts" not in ext:
            self.add("extension_schema_invalid", f"$.{self.o.auth}.extensions",
                     "the AUTH carries no cleanup_task_resources kos.resource-ledger form")
            return
        self.ext = ext
        self.check_scope_matches_extension()
        if blobs is not None:
            body = self.auth.get("authorization") or {}
            ids = [assignment.get("record_id"), self.o.auth, *resolution.chain, body.get("decision_source")]
            for record_id in ids:
                if isinstance(record_id, str):
                    path, blob = blobs.get(record_id, ("", None))
                    self.chain.append({"record_id": record_id, "path": path or "(not found)", "git_blob": blob})

    def check_scope_matches_extension(self) -> None:
        """Fail closed unless every checkable extension grant is an exact scope token: res_ids, hosts,
        snapshot_sha256, and, when future_rows is present, its kinds, retention, task_root_prefix,
        max_rows and max_bytes. Omitting the field from the scope is a mismatch. ``RES-1`` does not grant
        ``RES-10`` or match ``XRES-1``. ``1 MB`` is not the token ``1048576``."""
        if self.ext is None or self.auth is None:
            return
        scope = (self.auth.get("authorization") or {}).get("scope")
        if not isinstance(scope, str) or not scope.strip():
            self.add("authorization_scope_mismatch", f"$.{self.o.auth}.scope",
                     "cleanup AUTH scope is missing; it cannot be checked against the extension")
            return
        tokens = scope_tokens(scope)
        mismatches = scope_extension_mismatches(scope, tokens, self.ext)
        if mismatches:
            self.add("authorization_scope_mismatch", f"$.{self.o.auth}.scope",
                     "scope text does not restate the cleanup extension: " + "; ".join(mismatches))

    def check_snapshot(self, rows: list[Mapping[str, Any]], assignment_path: str | None) -> None:
        if self.ext is None or self.o.snapshot_commit is None:
            return
        if self.repo is None or assignment_path is None:
            self.add("snapshot_digest_mismatch", "$snapshot", "no git repository or Assignment path for --snapshot-commit")
            return
        code, text, err = self.git(cmd_show(self.repo, self.o.snapshot_commit, assignment_path))
        envelope = kw.record_envelope_text(text, limits=self.limits) if code == 0 else None
        try:
            snapshot_rows = envelope["extensions"][LEDGER]["rows"]  # type: ignore[index]
            digest = kw.rows_digest(snapshot_rows)
        except (TypeError, KeyError, ValueError):
            self.add("snapshot_digest_mismatch", "$snapshot", f"rows at {self.o.snapshot_commit} unreadable: {err.strip()[:200]}")
            return
        self.snapshot_digest = digest
        bindings = (self.auth or {}).get("authorization", {}).get("artifact_bindings") or []
        bound = any(isinstance(item, Mapping) and item.get("kind") == "sha256" and item.get("sha256") == digest for item in bindings)
        if digest != self.ext.get("snapshot_sha256") or not bound:
            self.add("snapshot_digest_mismatch", "$snapshot", f"rows digest {digest} at {self.o.snapshot_commit} != AUTH snapshot_sha256 / artifact_bindings")
            return
        current = {row.get("res_id"): row for row in rows if isinstance(row, Mapping)}
        before = {row.get("res_id"): row for row in snapshot_rows if isinstance(row, Mapping)}
        for res_id in self.ext.get("res_ids") or []:
            old, new = before.get(res_id), current.get(res_id)
            keys = ("kind", "host", "locator", "retention", "owner")
            if old is None or new is None or any(old.get(key) != new.get(key) for key in keys):
                self.add("snapshot_row_changed", f"$snapshot.{res_id}", "row missing from the snapshot or its kind / host / locator / retention / owner changed", res_id)

    # inventory -------------------------------------------------------------
    def registered_paths(self, rows: list[Mapping[str, Any]]) -> list[str]:
        return [os.path.realpath(row["locator"]) for row in rows
                if isinstance(row.get("locator"), str) and os.path.isabs(row["locator"])]

    def set_provider_roots(self, rows: list[Mapping[str, Any]]) -> None:
        registered = set(self.registered_paths(rows))
        for root in self.o.provider_roots:
            real = os.path.realpath(root)
            if real in registered:
                self.provider_roots.append(real)
            else:
                self.add("path_not_in_ledger", root, "a provider root must itself be a ledger row")

    def coverage(self, item: Item) -> None:
        if self.ext is None:
            item.coverage = None
            return
        row = item.row
        if item.res_id in (self.ext.get("res_ids") or []):
            item.coverage = "snapshot"
        else:
            future = self.ext.get("future_rows")
            locator = row.get("locator")
            prefix = os.path.realpath(os.path.expanduser(future["task_root_prefix"])) if future else None
            if (future and row.get("kind") in future.get("kinds", []) and (row.get("retention") or {}).get("class") == "ephemeral"
                    and isinstance(locator, str) and os.path.isabs(locator) and prefix and within(os.path.realpath(locator), prefix)
                    and os.path.realpath(locator) != prefix):
                item.coverage = "future_rows"
            else:
                item.stop("row_outside_snapshot_or_bounds", "row is neither in the AUTH snapshot res_ids nor in the bounded future_rows class")
                return
        if row.get("host") not in (self.ext.get("hosts") or []):
            item.stop("row_outside_snapshot_or_bounds", f"host {row.get('host')!r} is not in the AUTH hosts")

    def evaluate(self, rows: list[Mapping[str, Any]], as_of: datetime) -> None:
        prefix = f"{self.o.assignment_id}/"
        for row in rows:
            if not isinstance(row, Mapping) or row.get("state") != "live":
                continue
            item = Item(str(row.get("res_id")), row)
            self.items.append(item)
            if not (str(row.get("owner", "")).startswith(prefix) and str(row.get("owner_lane", "")).startswith(prefix)):
                item.stop("other_task", "owner / owner_lane belong to another task")
                continue
            if self.o.triggers and row.get("release_trigger") not in self.o.triggers:
                item.stop(None, f"release_trigger {row.get('release_trigger')!r} has not fired")
                continue
            self.coverage(item)
            if not item.open:
                continue
            if row.get("kind") == "branch" and kw._split_locator(row.get("locator")) is not None:
                item.stop("remote_branch_delete", "kos-cleanup never deletes remote branches")
                continue
            if row.get("host") != self.o.host:
                item.stop("row_outside_snapshot_or_bounds", f"row host {row.get('host')!r} is not this host {self.o.host!r}")
                continue
            retention = (row.get("retention") or {}).get("class")
            if retention == "evidence-hold":
                item.stop("evidence_hold_original", "evidence-hold originals are never deleted in R2")
                continue
            if retention == "keep":
                item.stop("keep_row")
                continue
            if retention != "ephemeral":
                item.stop("row_unresolved_field", f"retention {retention!r}")
                continue
            kind = row.get("kind")
            if kind == "branch":
                self.branch_guards(item)
            elif kind in ("env_clone", "lease"):
                item.stop("operate_non_leased_resource", f"{kind} rows are not held by a lease of this task in R2")
            elif kind == "worktree":
                if self.path_guards(item, as_of):
                    self.worktree_guards(item)
            elif kind == "clone":
                if self.path_guards(item, as_of):
                    self.clone_guards(item)
            elif kind in kw.CLEANUP_PATH_KINDS:
                self.path_guards(item, as_of)
            else:
                item.stop("row_unresolved_field", f"kind {kind!r}")
        self.future_bounds()
        for item in self.items:
            if item.open:
                item.result = "would_release"

    def future_bounds(self) -> None:
        future = (self.ext or {}).get("future_rows")
        members = [item for item in self.items if item.coverage == "future_rows" and item.open]
        if not future or not members:
            return
        count, total = len(members), sum(item.size for item in members)
        if count > future["max_rows"] or total > future["max_bytes"]:
            for item in members:
                item.stop("future_rows_bound_exceeded", f"{count} rows / {total} bytes exceed max_rows {future['max_rows']} / max_bytes {future['max_bytes']}")

    def filesystem_scope(self, item: Item, target: str) -> bool:
        """Profile ``filesystem`` narrowing. Deny wins, and comparison happens only after normalisation.

        ``.`` and ``..`` are collapsed and symlinks are resolved (``realpath``) before any comparison, so a symlink
        whose resolved path leaves every ``allowed_root`` is denied. A target inside a ``deny`` path is denied even
        when an allowed root also covers it. No block, or a block that did not parse, denies rather than allows."""
        if self.filesystem == ():
            item.stop("symlink_or_root_escape", "profile filesystem block is unparseable; file-system clean-up is denied")
            return False
        if self.filesystem is None:
            return True
        allowed_roots, deny = self.filesystem
        try:
            real = os.path.realpath(target)
            denied = [os.path.realpath(path) for path in deny]
            allowed = [os.path.realpath(path) for path in allowed_roots]
        except OSError as error:
            item.stop("tool_unavailable", kw.PREFIX_TOOL_UNAVAILABLE + f"cannot resolve filesystem scope: {error}")
            return False
        if any(within(real, root) for root in denied):
            item.stop("symlink_or_root_escape", f"realpath {real} is inside a denied path")
            return False
        if not any(within(real, root) and real != root for root in allowed):
            item.stop("symlink_or_root_escape", f"realpath {real} is outside every allowed root")
            return False
        return True

    def path_guards(self, item: Item, as_of: datetime) -> bool:
        row = item.row
        target = row.get("locator")
        if not isinstance(target, str) or not os.path.isabs(target):
            item.stop("row_unresolved_field", "locator is not an absolute path")
            return False
        item.target = target
        try:
            first = self.probes.lstat(target)
        except FileNotFoundError:
            item.stop("target_absent", "target does not exist (reconcile with kos-ledger-check)")
            return False
        except OSError as error:
            item.stop("tool_unavailable", kw.PREFIX_TOOL_UNAVAILABLE + f"lstat failed: {error}")
            return False
        if stat.S_ISLNK(first.st_mode):
            item.stop("symlink_or_root_escape", "target is a symlink")
            return False
        if not self.filesystem_scope(item, target):
            return False
        real = os.path.realpath(target)
        roots = [root for root in [self.task_root, *self.provider_roots] if within(real, root) and real != root]
        if not roots:
            item.stop("symlink_or_root_escape", f"realpath {real} is not inside the task root or a registered provider root")
            return False
        try:
            root_dev = self.probes.lstat(roots[0]).st_dev
            entries = tree_entries(self.probes, target)
        except OSError as error:
            item.stop("tool_unavailable", kw.PREFIX_TOOL_UNAVAILABLE + f"inventory failed: {error}")
            return False
        for path, info in entries:
            if info.st_dev != root_dev:
                item.stop("virtual_or_foreign_mount", f"{path} is on another device")
                return False
            if stat.S_ISDIR(info.st_mode) and self.probes.ismount(path):
                item.stop("virtual_or_foreign_mount", f"{path} is a mount point")
                return False
        fstype = self.probes.fstype(real)
        if fstype is None:
            item.stop("tool_unavailable", kw.PREFIX_TOOL_UNAVAILABLE + "file-system type probe unavailable or unparsable")
            return False
        if fstype not in kw.CLEANUP_FSTYPE_ALLOWLIST - set(self.o.fstype_deny):
            item.stop("virtual_or_foreign_mount", f"file-system type {fstype!r} is not in the allowlist")
            return False
        now = as_of.timestamp()
        newest = max(max(info.st_mtime, info.st_ctime) for _path, info in entries)
        if any(max(info.st_mtime, info.st_ctime) > now + SKEW for _path, info in entries):
            item.stop("clock_skew", "a timestamp is later than now + 300 s")
            return False
        exempt = (self.o.closeout and row.get("kind") in kw.CLOSEOUT_EXEMPT_KINDS and not row.get("evidence_refs"))
        if now - newest < DAY and not exempt:
            item.stop("recent_write_24h", f"last write {int(now - newest)} s ago")
            return False
        if within(self.probes.cwd(), real):
            item.stop("open_files", "the caller's cwd is inside the target")
            return False
        holders, visibility = self.probes.open_holders(real)
        item.detail["visibility"] = visibility
        if holders is None or visibility != "global":
            item.stop("tool_unavailable", kw.PREFIX_TOOL_UNAVAILABLE + f"open-file probe unavailable or visibility {visibility}")
            return False
        if holders:
            item.stop("open_files", f"held by {holders[:5]}")
            return False
        item.identity = (first.st_dev, first.st_ino)
        item.is_dir = stat.S_ISDIR(first.st_mode)
        item.size = sum(info.st_size for _path, info in entries)
        return True

    def worktree_guards(self, item: Item) -> None:
        target = str(item.target)
        code, out, _err = self.git(cmd_status(target))
        if code != 0:
            item.stop("tool_unavailable", kw.PREFIX_TOOL_UNAVAILABLE + "git status failed")
            return
        if out.strip():
            item.stop("dirty_worktree")
            return
        code, out, _err = self.git(cmd_status_ignored(target))
        if code != 0:
            item.stop("tool_unavailable", kw.PREFIX_TOOL_UNAVAILABLE + "git status --ignored failed")
            return
        if any(line.startswith("!! ") for line in out.splitlines()):
            item.stop("ignored_files_in_worktree")
            return
        code, out, _err = self.git(cmd_worktree_list(target))
        blocks = [block.splitlines() for block in out.strip().split("\n\n") if block.strip()] if code == 0 else []
        if not blocks or not blocks[0][0].startswith("worktree "):
            item.stop("tool_unavailable", kw.PREFIX_TOOL_UNAVAILABLE + "git worktree list failed or is unparsable")
            return
        real = os.path.realpath(target)
        main = blocks[0][0][len("worktree "):]
        if os.path.realpath(main) == real:
            item.stop("main_or_locked_worktree", "target is the main worktree")
            return
        mine = [block for block in blocks if block[0] == f"worktree {target}" or os.path.realpath(block[0][len("worktree "):]) == real]
        if not mine:
            item.stop("tool_unavailable", kw.PREFIX_TOOL_UNAVAILABLE + "target is not listed by git worktree list")
            return
        if any(line == "locked" or line.startswith("locked ") for line in mine[0]):
            item.stop("main_or_locked_worktree", "worktree is locked")
            return
        item.detail["main"] = main

    def clone_remote_guards(self, item: Item, repo: str) -> bool:
        """Verify every tracking ref against its configured remote before trusting it."""
        code, out, _ = self.git(git_cmd(repo, "for-each-ref", "--format=%(refname) %(objectname) %(symref)", "refs/remotes/"))
        if code:
            item.stop("tool_unavailable", kw.PREFIX_TOOL_UNAVAILABLE + "cannot enumerate remote-tracking refs")
            return False
        refs = []
        for line in out.splitlines():
            parts = line.split()
            if len(parts) == 3:  # symbolic refs such as origin/HEAD are not evidence
                continue
            if len(parts) != 2:
                item.stop("tool_unavailable", kw.PREFIX_TOOL_UNAVAILABLE + "invalid remote-tracking ref output")
                return False
            refs.append(parts)
        if not refs:
            return True
        code, out, _ = self.git(git_cmd(repo, "remote"))
        if code:
            item.stop("tool_unavailable", kw.PREFIX_TOOL_UNAVAILABLE + "cannot enumerate remotes")
            return False
        mappings = []
        for remote in out.splitlines():
            code, specs, _ = self.git(git_cmd(repo, "config", "--get-all", "remote." + remote + ".fetch"))
            if code not in (0, 1):
                item.stop("tool_unavailable", kw.PREFIX_TOOL_UNAVAILABLE + "cannot read remote fetch configuration")
                return False
            for spec in specs.splitlines():
                spec = spec.lstrip("+")
                if spec.startswith("^") or spec.count(":") != 1:
                    item.stop("tool_unavailable", kw.PREFIX_TOOL_UNAVAILABLE + "unsupported remote fetch configuration")
                    return False
                src, dst = spec.split(":")
                if src.count("*") != dst.count("*") or src.count("*") > 1:
                    item.stop("tool_unavailable", kw.PREFIX_TOOL_UNAVAILABLE + "unsupported remote fetch mapping")
                    return False
                mappings.append((remote, src, dst))
        advertised = {}
        for ref, oid in refs:
            matches = []
            for remote, src, dst in mappings:
                if "*" in dst:
                    prefix, suffix = dst.split("*")
                    if not ref.startswith(prefix) or not ref.endswith(suffix) or len(ref) < len(prefix) + len(suffix):
                        continue
                    part = ref[len(prefix):len(ref)-len(suffix) if suffix else None]
                    matches.append((remote, src.replace("*", part)))
                elif ref == dst:
                    matches.append((remote, src))
            if len(matches) != 1:
                item.stop("tool_unavailable", kw.PREFIX_TOOL_UNAVAILABLE + "remote-tracking ref has no unique fetch mapping")
                return False
            remote, source = matches[0]
            if remote not in advertised:
                code, listing, _ = self.git(git_cmd(repo, "ls-remote", "--refs", remote))
                if code:
                    item.stop("tool_unavailable", kw.PREFIX_TOOL_UNAVAILABLE + "cannot query remote refs")
                    return False
                advertised[remote] = {}
                for line in listing.splitlines():
                    fields = line.split()
                    if len(fields) != 2 or fields[1] in advertised[remote]:
                        item.stop("tool_unavailable", kw.PREFIX_TOOL_UNAVAILABLE + "invalid remote ref output")
                        return False
                    advertised[remote][fields[1]] = fields[0]
            if advertised[remote].get(source) != oid:
                item.stop("dirty_worktree", "remote-tracking ref differs from remote")
                return False
        return True

    def clone_submodule_guards(self, item: Item, repo: str) -> bool:
        code, out, _ = self.git(git_cmd(repo, "submodule", "status", "--recursive"))
        if code:
            item.stop("tool_unavailable", kw.PREFIX_TOOL_UNAVAILABLE + "cannot inspect recursive submodules")
            return False
        for line in out.splitlines():
            if not line or line[0] not in " +":
                item.stop("tool_unavailable", kw.PREFIX_TOOL_UNAVAILABLE + "submodule is uninitialized or conflicted")
                return False
            # Git appends one trailing description. A path containing parentheses cannot be
            # separated from that description, so those lines fail closed instead of checking another directory.
            match = re.fullmatch(r"[ +][0-9a-fA-F]+ (.+) \([^()\n]*\)", line)
            if not match or "(" in match.group(1) or ")" in match.group(1):
                item.stop("tool_unavailable", kw.PREFIX_TOOL_UNAVAILABLE + "ambiguous or invalid submodule path")
                return False
            path = os.path.realpath(os.path.join(repo, match.group(1)))
            if not within(path, os.path.realpath(repo)) or not os.path.isdir(path):
                item.stop("tool_unavailable", kw.PREFIX_TOOL_UNAVAILABLE + "invalid submodule path")
                return False
            code, top, _ = self.git(cmd_toplevel(path))
            if code or os.path.realpath(top.strip()) != path:
                item.stop("tool_unavailable", kw.PREFIX_TOOL_UNAVAILABLE + "submodule is not an independent worktree")
                return False
            if not self.clone_remote_guards(item, path):
                return False
            code, commits, _ = self.git(cmd_unpushed(path))
            if code:
                item.stop("tool_unavailable", kw.PREFIX_TOOL_UNAVAILABLE + "cannot inspect submodule commits")
                return False
            if commits.strip():
                item.stop("dirty_worktree", "submodule contains unpushed commits")
                return False
            code, stashes, _ = self.git(cmd_stash_list(path))
            if code:
                item.stop("tool_unavailable", kw.PREFIX_TOOL_UNAVAILABLE + "cannot inspect submodule stash")
                return False
            if stashes.strip():
                item.stop("dirty_worktree", "submodule contains stash entries")
                return False
        return True

    def clone_guards(self, item: Item) -> None:
        """FIX-1 R2S5-01: a clone is deleted only when git proves it clean: the target is its own work-tree top level, and
        there is nothing uncommitted / untracked (``dirty_worktree``), no ignored file (``ignored_files_in_worktree``), no
        unpushed commit and no stash (``dirty_worktree``). Any failed probe is ``tool_unavailable``, never clean."""
        target = str(item.target)
        real = os.path.realpath(target)
        code, out, _err = self.git(cmd_toplevel(target))
        if code != 0 or os.path.realpath(out.strip()) != real:
            item.stop("tool_unavailable", kw.PREFIX_TOOL_UNAVAILABLE + "clone is not a git work tree of its own (rev-parse --show-toplevel)")
            return
        code, out, _err = self.git(cmd_status(target))
        if code != 0:
            item.stop("tool_unavailable", kw.PREFIX_TOOL_UNAVAILABLE + "git status failed")
            return
        if out.strip():
            item.stop("dirty_worktree", "uncommitted or untracked changes")
            return
        code, out, _err = self.git(cmd_status_ignored(target))
        if code != 0:
            item.stop("tool_unavailable", kw.PREFIX_TOOL_UNAVAILABLE + "git status --ignored failed")
            return
        if any(line.startswith("!! ") for line in out.splitlines()):
            item.stop("ignored_files_in_worktree")
            return
        if not self.clone_remote_guards(item, target) or not self.clone_submodule_guards(item, target):
            return
        code, out, _err = self.git(cmd_unpushed(target))
        if code != 0:
            item.stop("tool_unavailable", kw.PREFIX_TOOL_UNAVAILABLE + "git rev-list (unpushed commits) failed")
            return
        if out.strip():
            item.stop("dirty_worktree", "commits not contained in any remote-tracking ref")
            return
        code, out, _err = self.git(cmd_stash_list(target))
        if code != 0:
            item.stop("tool_unavailable", kw.PREFIX_TOOL_UNAVAILABLE + "git stash list failed")
            return
        if out.strip():
            item.stop("dirty_worktree", "stash entries present")
            return

    def bind_parameters(self) -> None:
        """FIX-1 R2S5-02: with a resolved cleanup AUTH, ``--host`` must be one of its ``hosts`` and ``--task-root`` must equal
        its ``future_rows.task_root_prefix``; otherwise exit 2 and nothing is deleted. ``--trigger`` / ``--closeout`` are
        echoed only (the records do not state which triggers fired: known limitation, carried; FIX-2 stopped R2F1-01, see
        the module docstring)."""
        bound: dict[str, Any] = {"host": self.o.host, "task_root": self.task_root, "triggers": list(self.o.triggers),
                                 "closeout": self.o.closeout, "triggered_by": self.o.triggered_by,
                                 "bound": {"host": None, "task_root": None, "triggers": "not_bound", "closeout": "not_bound"}}
        self.output["bound_parameters"] = bound
        if self.ext is None:
            return
        hosts = self.ext.get("hosts") or []
        bound["bound"]["host"] = self.o.host in hosts
        if self.o.host not in hosts:
            self.binding_failed = True
            self.add("authorization_target_mismatch", "$.host", f"--host {self.o.host!r} is not one of the AUTH hosts {list(hosts)}")
        future = self.ext.get("future_rows")
        prefix = future.get("task_root_prefix") if isinstance(future, Mapping) else None
        if not isinstance(prefix, str):
            bound["bound"]["task_root"] = False
            self.binding_failed = True
            self.add("record_unreadable", "$.task_root", "the AUTH names no task root (future_rows.task_root_prefix); --task-root cannot be bound")
        else:
            matches = os.path.realpath(os.path.expanduser(prefix)) == self.task_root
            bound["bound"]["task_root"] = matches
            if not matches:
                self.binding_failed = True
                self.add("authorization_target_mismatch", "$.task_root", f"--task-root {self.task_root!r} != AUTH task_root_prefix {prefix!r}")

    def branch_guards(self, item: Item) -> None:
        locator = item.row.get("locator")
        if kw._split_locator(locator) is not None:
            item.stop("remote_branch_delete", "kos-cleanup never deletes remote branches")
            return
        if not isinstance(locator, str) or not locator.startswith("refs/heads/") or len(locator) <= len("refs/heads/"):
            item.stop("row_unresolved_field", "branch locator must be <remote>:<ref> (remote) or refs/heads/<b> (local)")
            return
        branch = locator[len("refs/heads/"):]
        if self.repo is None:
            item.stop("tool_unavailable", kw.PREFIX_TOOL_UNAVAILABLE + "no --git-dir for a local branch row")
            return
        code, sha, _err = self.git(cmd_rev_parse(self.repo, f"refs/heads/{branch}^{{commit}}"))
        if code != 0:
            if code == 1:
                item.stop("target_absent", "branch does not resolve")
            else:
                item.stop("tool_unavailable", kw.PREFIX_TOOL_UNAVAILABLE + "branch does not resolve")
            return
        sha = sha.strip()
        code, head, _err = self.git(cmd_symbolic_head(self.repo))
        if code not in (0, 1):
            item.stop("tool_unavailable", kw.PREFIX_TOOL_UNAVAILABLE + "git symbolic-ref failed")
            return
        if head.strip() == locator:
            item.stop("branch_checked_out", "branch is the current HEAD")
            return
        code, out, _err = self.git(cmd_worktree_list(self.repo))
        if code != 0:
            item.stop("tool_unavailable", kw.PREFIX_TOOL_UNAVAILABLE + "git worktree list failed")
            return
        if f"branch {locator}" in out.splitlines():
            item.stop("branch_checked_out", "branch is checked out in a worktree")
            return
        if self.default_commit is None:
            item.stop("tool_unavailable", kw.PREFIX_TOOL_UNAVAILABLE + f"{self.o.remote}/{self.o.default_branch} commit unknown")
            return
        code, _out, _err = self.git(cmd_is_ancestor(self.repo, sha, self.default_commit))
        if code == 0:
            item.detail["deletable_because"] = "ancestor"
        elif code == 1:
            code, out, _err = self.git(cmd_archive_tags(self.repo, self.o.remote))
            if code not in (0, 2):
                item.stop("tool_unavailable", kw.PREFIX_TOOL_UNAVAILABLE + "git ls-remote --tags failed")
                return
            archive = [line.split("\t") for line in out.splitlines() if "\t" in line]
            if not any(parts[0] == sha and parts[1].strip().startswith("refs/tags/archive/") for parts in archive):
                item.stop("unmerged_or_unarchived_branch", "not an ancestor of the default branch and no pushed archive tag points at its head")
                return
            item.detail["deletable_because"] = "archive_tag"
        else:
            item.stop("tool_unavailable", kw.PREFIX_TOOL_UNAVAILABLE + "git merge-base --is-ancestor failed")
            return
        item.target, item.identity = branch, sha

    def orphans(self, rows: list[Mapping[str, Any]]) -> list[str]:
        registered = self.registered_paths(rows)
        found: list[str] = []
        stack = [self.task_root]
        while stack:
            current = stack.pop()
            try:
                entries = self.probes.scandir(current)
            except OSError as error:
                self.add("tool_unavailable", current, kw.PREFIX_TOOL_UNAVAILABLE + f"task root scan failed: {error}")
                return found
            for entry in sorted(entries, key=lambda item: item.name):
                real = os.path.realpath(entry.path) if not entry.is_symlink() else entry.path
                if real in registered:
                    continue
                if entry.is_dir(follow_symlinks=False) and any(within(path, real) for path in registered):
                    stack.append(entry.path)
                    continue
                found.append(os.path.relpath(entry.path, self.task_root))
        for path in sorted(found):
            self.add("orphan_reported", path, "unregistered content under the task root; reported, never deleted")
        return sorted(found)

    # apply ------------------------------------------------------------------
    def delete(self) -> None:
        pending = [item for item in self.items if item.result == "would_release"]
        if self.before_delete is not None:
            self.before_delete()
        for item in pending:
            item.result = "pending"
            kind = item.row.get("kind")
            if kind == "branch":
                assert isinstance(item.identity, str) and self.repo is not None
                # FIX-1 S5-Q-02: re-check right before update-ref -d (git does not refuse a branch checked out elsewhere)
                code, head, _err = self.git(cmd_symbolic_head(self.repo))
                code2, listed, _err2 = self.git(cmd_worktree_list(self.repo))
                if code not in (0, 1) or code2 != 0:
                    item.stop("tool_unavailable", kw.PREFIX_TOOL_UNAVAILABLE + "symbolic-ref / worktree list failed right before update-ref -d")
                    continue
                if head.strip() == f"refs/heads/{item.target}" or f"branch refs/heads/{item.target}" in listed.splitlines():
                    item.stop("branch_checked_out", "branch became checked out between inventory and delete")
                    continue
                code, _out, err = self.git(cmd_branch_delete(self.repo, str(item.target), item.identity))
                if code != 0:
                    item.stop("inventory_changed", f"update-ref -d with the expected SHA failed: {err.strip()[:200]}")
                continue
            target = str(item.target)
            try:
                again = self.probes.lstat(target)
            except OSError as error:
                item.stop("inventory_changed", f"target vanished before delete: {error}")
                continue
            if stat.S_ISLNK(again.st_mode) or (again.st_dev, again.st_ino) != item.identity:
                item.stop("inventory_changed", "target was replaced between inventory and delete")
                continue
            # B04: persist the exact identity observed at the delete-time lstat, not just the earlier inventory.
            # Recording goes through probes so a test (or a future durable recorder) can refuse; a refusal aborts
            # the row before any unlink. The observation covers this lstat only, never the later name-based syscall.
            observation = {
                "check": "pre_delete_lstat",
                "result": "matched",
                "identity": {"st_dev": again.st_dev, "st_ino": again.st_ino},
            }
            try:
                if not isinstance(again.st_dev, int) or not isinstance(again.st_ino, int):
                    raise TypeError("lstat identity is not an integer pair")
                self.probes.record_identity_check(item, observation)
            except (TypeError, ValueError, OverflowError, OSError) as error:
                item.stop("record_unreadable", f"identity check could not be recorded: {error}")
                continue
            if kind == "worktree":
                code, _out, err = self.git(cmd_worktree_remove(item.detail["main"], target))
                if code != 0:
                    item.stop("tool_unavailable", kw.PREFIX_TOOL_UNAVAILABLE + f"git worktree remove failed: {err.strip()[:200]}")
                continue
            try:
                if item.is_dir and not self.probes.rmtree_safe():
                    item.stop("tool_unavailable", kw.PREFIX_TOOL_UNAVAILABLE + "shutil.rmtree.avoids_symlink_attacks is not True")
                    continue
                assert isinstance(item.identity, tuple)
                self.probes.remove_checked(target, item.identity, item.is_dir)
            except ChangedError as error:
                item.stop("inventory_changed", str(error))
            except OSError as error:
                item.stop("tool_unavailable", kw.PREFIX_TOOL_UNAVAILABLE + f"delete failed: {error}")
        for item in pending:
            if item.result == "pending":
                item.result = "released"

    # driver -------------------------------------------------------------------
    def find_assignment(self, records: list[dict[str, Any]]) -> Mapping[str, Any] | None:
        assignment = next((item for item in records if item.get("record_id") == self.o.assignment_id
                           and item.get("record_type") == "assignment"), None)
        if assignment is None:
            self.add("record_unreadable", f"$.{self.o.assignment_id}", "assignment not found under the records roots")
        return assignment

    def ledger_rows(self, assignment: Mapping[str, Any]) -> list[Mapping[str, Any]] | None:
        view = kw.interpret_extensions(assignment, "$assignment", accept_proposed=self.o.accept_proposed, record_type="assignment")
        self.diagnostics.extend(view.diagnostics)
        self.non_authoritative |= view.non_authoritative
        ledger = view.values.get(LEDGER)
        if ledger is None:
            if not any(diag.exit_code == kw.EXIT_UNKNOWN for diag in view.diagnostics):
                self.add("record_unreadable", "$assignment.extensions", "no interpretable kos.resource-ledger extension")
            return None
        return list(ledger.get("rows") or [])

    def execute(self) -> dict[str, Any]:
        o = self.o
        # Profile read failures are exit 2. Stop before any git command or host probe (phase doc 3.4 (6)).
        if self.fatal:
            return self.finish(o.as_of or datetime.now(timezone.utc))
        as_of = self.probes.now() if o.apply else (o.as_of or self.probes.now())
        if o.git_dir:
            code, out, _err = self.git(cmd_toplevel(o.git_dir))
            if code != 0:
                self.add("record_unreadable", "$git", f"--git-dir {o.git_dir} is not a git work tree")
            else:
                self.repo = out.strip()
        blobs = None
        assignment_path = None
        if o.apply:
            if self.repo is None:
                self.add("record_unreadable", "$git", "--apply needs --git-dir")
                return self.finish(as_of)
            code, _out, err = self.git(cmd_fetch(self.repo, o.remote, o.default_branch))
            code2, sha, _err2 = self.git(cmd_rev_parse(self.repo, "FETCH_HEAD^{commit}")) if code == 0 else (1, "", "")
            if code != 0 or code2 != 0:
                self.add("record_unreadable", "$git", f"git fetch {o.remote} {o.default_branch} failed: {err.strip()[:200]}")
                return self.finish(as_of)
            self.default_commit = sha.strip()
            records, blobs = self.load_at_commit(self.default_commit)
            assignment_path = blobs.get(o.assignment_id, (None, None))[0]
        else:
            records = self.load_working_tree()
            if self.repo is not None:
                code, sha, _err = self.git(cmd_rev_parse(self.repo, f"refs/remotes/{o.remote}/{o.default_branch}^{{commit}}"))
                self.default_commit = sha.strip() if code == 0 else None
                found = kw_record_path(Path(o.project_root), o.records_roots, o.assignment_id, limits=self.limits)
                if found is not None:
                    try:
                        assignment_path = found.resolve().relative_to(Path(self.repo).resolve()).as_posix()
                    except ValueError:
                        assignment_path = None
        assignment = self.find_assignment(records)
        if assignment is None or self.fatal:
            return self.finish(as_of)
        rows = self.ledger_rows(assignment)
        if rows is None or self.fatal:
            return self.finish(as_of)
        if o.auth:
            self.resolve(records, assignment, as_of, blobs)
            self.check_snapshot(rows, assignment_path)
        if self.fatal:
            return self.finish(as_of)
        self.set_provider_roots(rows)
        self.bind_parameters()
        self.evaluate(rows, as_of)
        self.output["orphans"] = self.orphans(rows)
        if self.binding_failed:
            for item in self.items:
                if item.result == "would_release":
                    item.action, item.result = "skip", "skipped"
                    item.token, item.message = None, "not deleted: operator parameters do not match the AUTH"
        if o.apply and not self.binding_failed:
            # Refuse the receipt before any deletion. Missing or unmatched fields are not filled in.
            self._receipt_checked = self.receipt_inputs()
            if self._receipt_checked[3]:
                gaps = ", ".join(self._receipt_checked[3])
                self.add("record_unreadable", "$receipt", f"cleanup receipt refused: {gaps} not established")
            else:
                self.delete()
        for item in self.items:
            if item.token is not None:
                self.add(item.token, f"$.rows.{item.res_id}", item.message, item.res_id)
        return self.finish(as_of)

    def receipt_inputs(self) -> tuple[str | None, dict[str, str] | None, str | None, list[str]]:
        """Closed-set trigger, evidence whose sha256 matches the file, and scope_hash. No defaults."""
        missing: list[str] = []
        trigger = self.o.receipt_trigger
        if trigger not in kw.TERMINAL_TRIGGERS:
            missing.append("trigger")
            trigger = None
        evidence = None
        claimed = self.o.evidence_sha256
        if not self.o.evidence or not claimed or kw.SHA256.fullmatch(claimed) is None:
            missing.append("evidence")
        else:
            try:
                actual = hashlib.sha256(Path(self.o.evidence).read_bytes()).hexdigest()
            except OSError:
                actual = None
            if actual != claimed:
                missing.append("evidence")
            else:
                evidence = {"path": self.o.evidence, "sha256": actual}
        scope = self.o.scope_hash
        if not scope or kw.SHA256.fullmatch(scope) is None:
            missing.append("scope_hash")
            scope = None
        return trigger, evidence, scope, missing

    def finish(self, as_of: datetime) -> dict[str, Any]:
        rows = [{"res_id": item.res_id, "action": item.action, "result": item.result, "token": item.token,
                 "message": item.message, "coverage": item.coverage, **({"visibility": item.detail["visibility"]} if "visibility" in item.detail else {}),
                 **({"identity_check": item.detail["identity_check"]} if "identity_check" in item.detail else {})}
                for item in self.items]
        if self.o.apply:
            receipt = None
            trigger, evidence, scope_hash, gaps = getattr(self, "_receipt_checked", None) or self.receipt_inputs()
            if self.default_commit and self.snapshot_digest and self.chain and not gaps:
                receipt = {
                    "report_type": "cleanup_receipt", "run_id": self.o.run_id or uuid.uuid4().hex, "auth_id": self.o.auth,
                    "a01_chain": self.chain, "default_branch_commit": self.default_commit, "triggered_by": self.o.triggered_by,
                    "snapshot_sha256": self.snapshot_digest, "executed_at": self.probes.now().astimezone().isoformat(timespec="seconds"),
                    "trigger": trigger, "evidence": evidence, "scope_hash": scope_hash,
                    "rows": [{key: row[key] for key in ("res_id", "action", "result", "token", "identity_check") if key in row} for row in rows],
                }
                errors = kw.evaluate_report(receipt)
                if errors:
                    raise RuntimeError(f"internal error: cleanup_receipt does not match its schema: {errors}")
            self.output["receipt"] = receipt
            if receipt is None:
                # FIX-1 S5-Q-05: say deterministically that no receipt was produced and why; never exit 0 / 1 without one
                _trigger, _evidence, _scope, gaps = getattr(self, "_receipt_checked", None) or self.receipt_inputs()
                missing = [name for name, value in (("default_branch_commit", self.default_commit), ("snapshot_sha256", self.snapshot_digest),
                                                    ("a01_chain", self.chain)) if not value]
                missing.extend(gap for gap in gaps if gap not in missing)
                self.output["receipt_status"] = {"produced": False, "missing": missing,
                                                 "reason": "no cleanup_receipt: " + ", ".join(missing) + " not established"}
                if kw.exit_code_for(self.diagnostics) != kw.EXIT_UNKNOWN:
                    self.add("record_unreadable", "$receipt", "no cleanup_receipt produced: " + ", ".join(missing) + " not established")
            else:
                self.output["receipt_status"] = {"produced": True, "missing": [], "reason": ""}
            self.output["executed_rows"] = rows
        else:
            self.output["plan"] = {"rows": rows, "default_branch_commit": self.default_commit, "auth_id": self.o.auth,
                                   "snapshot_sha256": self.snapshot_digest}
        result = kw.tool_result(TOOL, "apply" if self.o.apply else "dry_run", self.diagnostics, non_authoritative=self.non_authoritative)
        self.output.update({"tool_result": result, "as_of": as_of.isoformat(), "assignment_id": self.o.assignment_id,
                            "commands": [" ".join(command) for command in self.commands]})
        return self.output


def kw_record_path(project_root: Path, roots: Iterable[str], record_id: str, limits: Mapping[str, int] | None = None) -> Path | None:
    for root in roots:
        base = project_root / root
        if not base.is_dir() or base.is_symlink():
            continue
        for current, dirnames, filenames in os.walk(base, followlinks=False):
            dirnames[:] = sorted(name for name in dirnames if not (Path(current) / name).is_symlink())
            for name in sorted(filenames):
                path = Path(current) / name
                if name.endswith(".md") and not path.is_symlink():
                    envelope = kw.record_envelope_text(path.read_text(encoding="utf-8", errors="replace"), limits=limits)
                    if isinstance(envelope, dict) and envelope.get("record_id") == record_id:
                        return path
    return None


# --------------------------------------------------------------------------
# Verification-worktree sweep (isolated from the ledger cleanup)
# --------------------------------------------------------------------------
# ~/.kos-verify is a dedicated namespace declared outside the L-01 resource
# ledger (Decision of 2026-12-12, ops/agent-execution.md). Normal verification
# worktrees are therefore never ledger rows, but the check below still runs
# before every deletion: if a ledger does name a candidate, or the records it
# would be checked against cannot be read, the candidate goes to a human.

VERIFY_SUBCOMMAND = "verify-worktrees"
VERIFY_LEDGER = LEDGER


@dataclass
class VerifyOptions:
    root: str
    owner: str | None
    task_id: str | None
    apply: bool
    records_roots: list[str] = field(default_factory=list)


class VerifyRevalidationError(Exception):
    """The marker stopped matching the requested owner/task/TTL before removal."""


def build_verify_parser() -> argparse.ArgumentParser:
    parser = Parser(
        prog="kos_cleanup.py verify-worktrees",
        description=(
            "Inventory verification worktrees by owner, task and TTL, and with --apply remove only those "
            "owned by --owner, belonging to --task-id, past their marker TTL and absent from the ledger "
            "record roots. Dry-run by default; every other entry is listed for manual confirmation."
        ),
    )
    parser.add_argument(
        "--root",
        default=os.environ.get("KOS_VERIFY_HOME") or vw.DEFAULT_ROOT,
        help="verification worktree root (default: ~/.kos-verify or $KOS_VERIFY_HOME)",
    )
    parser.add_argument(
        "--owner",
        default=None,
        help="remove only worktrees whose ownership marker names exactly this owner",
    )
    parser.add_argument(
        "--task-id",
        default=None,
        help="remove only worktrees whose ownership marker names exactly this task id",
    )
    parser.add_argument(
        "--apply",
        action="store_true",
        help="remove eligible worktrees; requires both --owner and --task-id",
    )
    parser.add_argument(
        "--records-root",
        action="append",
        default=[],
        help="a records root with ledger rows to check against (repeatable; default: the marker repository's "
             "Profile record_roots, and the candidate goes to a human when a repository has none)",
    )
    return parser


def parse_verify_options(argv: list[str] | None) -> VerifyOptions:
    """Parse the isolated subcommand without touching the ledger parser."""
    args = build_verify_parser().parse_args(argv)
    owner = (args.owner or "").strip() or None
    task_id = (args.task_id or "").strip() or None
    try:
        if owner is not None:
            owner = vw.clean_field(owner, "owner")
        if task_id is not None:
            task_id = vw.clean_field(task_id, "task id")
    except vw.VerifyError as error:
        raise UsageError(str(error)) from error
    if args.apply and (owner is None or task_id is None):
        # A missing filter can only ever produce a listing; refusing here keeps
        # an accidental `verify-worktrees --apply` from sweeping a whole root.
        raise UsageError("--apply requires both --owner and --task-id; without both filters nothing may be deleted")
    return VerifyOptions(root=args.root, owner=owner, task_id=task_id, apply=args.apply,
                         records_roots=list(args.records_root))


def _verify_ledger_paths(repo: str, records_roots: list[str]) -> set[str] | None:
    """Absolute-path ledger locators of one repository, or ``None`` when undecidable.

    The marker repository's Profile (``.kos/project.json``) supplies the record roots
    unless ``--records-root`` was given; ``None`` (no roots at all), a Profile that
    cannot be read, or any ``record_unreadable`` diagnostic all mean the membership
    check is undecidable, which callers must treat fail-closed (manual review).
    """
    roots = list(records_roots)
    if not roots:
        profile, found = kw.read_profile(Path(repo))
        if found or not isinstance(profile, dict):
            return None
        envelopes = profile.get("record_envelopes") if isinstance(profile.get("record_envelopes"), dict) else {}
        profile_roots = envelopes.get("record_roots")
        if not (isinstance(profile_roots, list) and profile_roots and all(isinstance(item, str) for item in profile_roots)):
            return None
        roots = profile_roots
    try:
        envelopes, diagnostics = kw.load_records_checked(Path(repo), roots)
    except (OSError, ValueError) as error:
        return None
    if any(getattr(diagnostic, "token", diagnostic.code) == "record_unreadable" for diagnostic in diagnostics):
        return None
    paths: set[str] = set()
    for envelope in envelopes:
        extensions = envelope.get("extensions") if isinstance(envelope.get("extensions"), dict) else {}
        ledger = extensions.get(VERIFY_LEDGER) if isinstance(extensions.get(VERIFY_LEDGER), dict) else {}
        rows = ledger.get("rows") if isinstance(ledger.get("rows"), list) else []
        for row in rows:
            if not isinstance(row, dict):
                continue
            locator = row.get("locator")
            if isinstance(locator, str) and locator.startswith("/"):
                paths.add(os.path.realpath(locator))
    return paths


def _classify_verify_item(item: dict[str, Any], owner: str | None, task_id: str | None,
                          ledger_paths: dict[str, set[str] | None]) -> dict[str, Any]:
    """Turn one ``kos_verify_worktree._list_items`` entry into a sweep decision.

    Only ``would_remove`` may later be deleted. Everything else (unmarked,
    invalid, symlink, another owner, another task, not expired, a ledger row or
    an undecidable ledger check) stays in the listing with a reason and is
    left for a human.
    """
    row: dict[str, Any] = {"name": item["name"], "path": item["path"], "status": "manual", "reason": ""}
    if item.get("status") != "ok":
        # unmarked / invalid / symlink / unreadable; the detail is diagnostic only.
        row["reason"] = item.get("status") or "invalid_marker"
        if item.get("detail"):
            row["detail"] = item["detail"]
        return row

    for key in ("task_id", "owner", "repo", "created_at", "expires_at", "age_seconds", "expired"):
        row[key] = item.get(key)

    try:
        # Re-read the marker instead of trusting the listing: the marker could
        # have changed between the directory walk and this decision.
        marker = vw._read_marker(item["path"])
    except vw.VerifyError as error:
        row["reason"] = "invalid_marker"
        row["detail"] = str(error)
        return row

    if os.path.realpath(marker["worktree"]) != os.path.realpath(item["path"]):
        row["reason"] = "marker_worktree_mismatch"
        return row
    if owner is not None and marker["owner"] != owner:
        row["reason"] = "owner_mismatch"
        return row
    if task_id is not None and marker["task_id"] != task_id:
        row["reason"] = "task_mismatch"
        return row
    try:
        expires = _verify_expiry(marker)
    except VerifyRevalidationError as error:
        row["reason"] = str(error)
        return row
    row.update({"owner": marker["owner"], "task_id": marker["task_id"],
                "repo": marker["repo"], "created_at": marker["created_at"],
                "expires_at": vw._iso(expires), "expired": vw._utc_now() >= expires})
    if not row["expired"]:
        row["reason"] = "not_expired"
        return row
    if owner is None or task_id is None:
        row["reason"] = "owner_and_task_required"
        return row

    # Bounded ledger-membership check (namespace Decision, 2026-12-12): a
    # candidate that some ledger row names, or whose check is undecidable,
    # is never deleted automatically.
    membership = ledger_paths.get(marker["repo"])
    if membership is None:
        row["reason"] = "records_unreadable"
        row["detail"] = "the ledger records of %s could not be read; left for manual confirmation" % marker["repo"]
        return row
    if os.path.realpath(item["path"]) in membership:
        row["reason"] = "ledger_member"
        row["detail"] = "a ledger row locates this path; follow the resource-ledger contract"
        return row

    row["status"] = "would_remove"
    row["reason"] = "owned_by_requested_owner_task_and_expired"
    return row


def _verify_expiry(marker: dict[str, Any]):
    ttl = marker.get("ttl_hours", vw.DEFAULT_TTL_HOURS)
    if isinstance(ttl, bool) or not isinstance(ttl, (int, float)):
        raise VerifyRevalidationError("invalid_marker")
    try:
        if not math.isfinite(ttl) or ttl <= 0:
            raise ValueError("invalid TTL")
        return vw._parse_iso(marker["created_at"]) + timedelta(hours=ttl)
    except (TypeError, ValueError, OverflowError) as error:
        raise VerifyRevalidationError("invalid_marker") from error


def _revalidate_verify_item(path: str, owner: str, task_id: str, marker: dict[str, Any] | None = None) -> None:
    """Re-check every gate on a freshly read marker immediately before removal.

    The removal primitive also invokes this check on its last marker read,
    after verifying the repository and immediately before removing the marker.
    """
    if marker is None:
        marker = vw._read_marker(path)
    if marker["owner"] != owner:
        raise VerifyRevalidationError("owner_mismatch")
    if marker["task_id"] != task_id:
        raise VerifyRevalidationError("task_mismatch")
    if os.path.realpath(marker["worktree"]) != os.path.realpath(path):
        raise VerifyRevalidationError("marker_worktree_mismatch")
    if vw._utc_now() < _verify_expiry(marker):
        raise VerifyRevalidationError("not_expired")


def _remove_verify_item(path: str, options: VerifyOptions) -> None:
    """Call the existing owner-checked removal primitive (never reimplement it)."""
    assert options.owner is not None and options.task_id is not None
    namespace = argparse.Namespace(
        root=options.root,
        owner=options.owner,
        path=path,
        task_id=options.task_id,
        repo=None,
        json=True,
        marker_validator=lambda marker: _revalidate_verify_item(path, options.owner, options.task_id, marker),
    )
    # cmd_remove prints a JSON success object; keep stdout clean for our own report.
    with contextlib.redirect_stdout(io.StringIO()):
        vw.cmd_remove(namespace)


def verify_worktrees(options: VerifyOptions) -> dict[str, Any]:
    """Build the sweep plan (dry-run) or execute only its eligible entries."""
    output: dict[str, Any] = {
        "tool": "kos-cleanup",
        "mode": "apply" if options.apply else "dry_run",
        "root": os.path.abspath(os.path.expanduser(options.root)),
        "owner": options.owner,
        "task_id": options.task_id,
        "items": [],
        "summary": {"eligible": 0, "removed": 0, "failed": 0, "manual": 0, "keep": 0},
        "exit_code": 0,
    }
    try:
        root = vw.resolve_root(options.root, create=False)
    except (vw.VerifyError, OSError) as error:
        # A root under /tmp, a symlink or a non-owned directory is UNKNOWN, not a plan.
        output["error"] = str(error)
        output["exit_code"] = 2
        return output
    output["root"] = root

    try:
        inventory = vw._list_items(root, None)
        known = {item["name"] for item in inventory}
        for name in sorted(os.listdir(root)) if os.path.isdir(root) else []:
            if name not in known:
                inventory.append({"name": name, "path": os.path.join(root, name), "status": "not_directory"})
        # One bounded ledger check per distinct marker repository; the marker is
        # re-read inside _classify_verify_item, so use the listing only to know
        # which repositories may appear. A repo missing here simply gets no
        # membership set and every one of its candidates fails closed.
        ledger_paths: dict[str, set[str] | None] = {}
        for item in inventory:
            repo = (item.get("repo") if isinstance(item, dict) else None)
            if isinstance(repo, str) and repo not in ledger_paths:
                ledger_paths[repo] = _verify_ledger_paths(repo, options.records_roots)
        items = [_classify_verify_item(item, options.owner, options.task_id, ledger_paths) for item in inventory]
    except OSError as error:
        output["error"] = str(error)
        output["exit_code"] = 2
        return output
    eligible = sum(1 for row in items if row["status"] == "would_remove")

    removed = 0
    failed = 0
    if options.apply:
        # This is a fresh decision from the current markers, not a replay of an
        # earlier dry-run: a marker that changed in between must not be deleted.
        assert options.owner is not None and options.task_id is not None
        for row in items:
            if row["status"] != "would_remove":
                continue
            try:
                _revalidate_verify_item(row["path"], options.owner, options.task_id)
                _remove_verify_item(row["path"], options)
            except VerifyRevalidationError as error:
                row["status"] = "manual"
                row["reason"] = str(error)
                row["detail"] = "marker changed after inventory; left for manual confirmation"
                continue
            except vw.VerifyError as error:
                row["status"] = "failed"
                row["reason"] = "remove_refused"
                row["detail"] = str(error)
                failed += 1
                continue
            except OSError as error:
                row["status"] = "failed"
                row["reason"] = "remove_failed"
                row["detail"] = str(error)
                failed += 1
                continue
            row["status"] = "removed"
            row["reason"] = "removed"
            removed += 1

    output["items"] = items
    output["summary"] = {
        "eligible": eligible,
        "removed": removed,
        "failed": failed,
        "manual": sum(1 for row in items if row["status"] == "manual"),
        "keep": sum(1 for row in items if row["status"] == "keep"),
    }
    # A refusal inside the sweep is a blocking failure (exit 1). Manual entries
    # are not failures: they are the expected "a human must decide" output.
    output["exit_code"] = 1 if failed else 0
    return output


# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------
class Parser(argparse.ArgumentParser):
    def error(self, message: str) -> None:  # usage errors exit 64 (section 3.3)
        raise UsageError(message)


def build_parser() -> argparse.ArgumentParser:
    parser = Parser(prog="kos_cleanup.py", description="L-01 task-resource cleanup; dry-run by default (exit 0 / 1 / 2 / 64). tool_unavailable messages start with 'probe unavailable: ' (B16).")
    parser.add_argument("assignment_id")
    parser.add_argument("--task-root", required=True)
    parser.add_argument("--records-root", action="append", default=[])
    parser.add_argument("--project-root", default=".")
    parser.add_argument("--git-dir")
    parser.add_argument("--auth")
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--accept-proposed", action="store_true", help="dry-run only; output is non_authoritative")
    parser.add_argument("--as-of", help="dry-run only")
    parser.add_argument("--remote", default="origin")
    parser.add_argument("--default-branch", default="main")
    parser.add_argument("--provider-root", action="append", default=[])
    parser.add_argument("--trigger", action="append", default=[], help="a release trigger that has fired (repeatable)")
    parser.add_argument("--receipt-trigger", help="the single closed-set trigger recorded on the cleanup receipt")
    parser.add_argument("--evidence", help="path of the evidence file named on the receipt")
    parser.add_argument("--evidence-sha256", help="sha256 the evidence file must match; never computed as a default")
    parser.add_argument("--scope-hash", help="sha256 over the cleanup scope this run covers")
    parser.add_argument("--closeout", action="store_true")
    parser.add_argument("--snapshot-commit")
    parser.add_argument("--triggered-by")
    parser.add_argument("--run-id")
    parser.add_argument("--host", default=socket.gethostname())
    parser.add_argument("--fstype-deny", action="append", default=[], help="remove a type from the allowlist (never adds)")
    return parser


def parse_options(argv: list[str] | None) -> Options:
    args = build_parser().parse_args(argv)
    if not args.records_root:
        raise UsageError("at least one --records-root is required")
    as_of = None
    if args.as_of is not None:
        try:
            as_of = kw.parse_datetime(args.as_of)
        except ValueError as error:
            raise UsageError(str(error)) from error
    if args.apply:
        if args.accept_proposed or args.as_of is not None:
            raise UsageError("--apply never accepts --accept-proposed or --as-of")
        missing = [name for name in ("auth", "git_dir", "snapshot_commit", "triggered_by") if not getattr(args, name)]
        if missing or not args.trigger:
            raise UsageError(f"--apply needs --auth, --git-dir, --snapshot-commit, --triggered-by and --trigger (missing {missing or ['--trigger']})")
    return Options(assignment_id=args.assignment_id, task_root=args.task_root, records_roots=list(args.records_root),
                   project_root=args.project_root, git_dir=args.git_dir, auth=args.auth, apply=args.apply,
                   accept_proposed=args.accept_proposed, as_of=as_of, remote=args.remote, default_branch=args.default_branch,
                   provider_roots=list(args.provider_root), triggers=list(args.trigger), closeout=args.closeout,
                   receipt_trigger=args.receipt_trigger, evidence=args.evidence,
                   evidence_sha256=args.evidence_sha256, scope_hash=args.scope_hash,
                   snapshot_commit=args.snapshot_commit, triggered_by=args.triggered_by, run_id=args.run_id, host=args.host,
                   fstype_deny=list(args.fstype_deny))


def execute(argv: list[str] | None, *, probes: Probes | None = None, runner: Runner = run,
            before_delete: Callable[[], None] | None = None) -> tuple[int, dict[str, Any] | None]:
    """Python API used by the tests (fake probes, clock and hooks). ``main`` always passes the real probes."""
    arguments = list(sys.argv[1:] if argv is None else argv)
    if arguments and arguments[0] == VERIFY_SUBCOMMAND:
        # Dispatch before the ledger parser: the sweep never reaches Cleanup and
        # never consumes (or bypasses) a cleanup AUTH.
        try:
            verify_options = parse_verify_options(arguments[1:])
        except UsageError as error:
            print(f"usage error: {error}", file=sys.stderr)
            return kw.EXIT_USAGE, None
        output = verify_worktrees(verify_options)
        return output["exit_code"], output
    try:
        options = parse_options(arguments)
    except UsageError as error:
        print(f"usage error: {error}", file=sys.stderr)
        return kw.EXIT_USAGE, None
    output = Cleanup(options, probes or Probes(runner), runner, before_delete).execute()
    return output["tool_result"]["exit_code"], output


def main(argv: list[str] | None = None, stdout: Any = None) -> int:
    code, output = execute(argv)
    if output is not None:
        print(kw.dumps(output), file=stdout or sys.stdout)
    return code


if __name__ == "__main__":
    sys.exit(main())
