#!/usr/bin/env python3
"""Planner-side wiring for the reviewed retention path classes (KOS-KIT-RETENTION-RULE-WIRE-053).

Connects kos_retention_path_classes (REPO_ROOT / TASK_LOCAL / OWNERSHIP_REGISTRY /
UNKNOWN_BLOCKED, from KOS-KIT-RETENTION-RULE-IMPLEMENT-050) to WorktreeMap and adds the
worker preflight checks that must pass before a plan is emitted:

* frozen inputs: every instructions/inputs.sha256 entry of the worker task re-hashes equal;
* report shape: the worker's terminal report follows the report contract
  (status first line, identity second line, NEXT-HANDOFF last non-empty line);
* path classes: path-class wiring is enabled, so every registered worktree is classified.

Read-only and standard library only. Git is invoked only with read-only plumbing commands
(rev-parse, status --porcelain, rev-list --count); nothing is written or deleted.
"""

from __future__ import annotations

import hashlib
import os
import re
import subprocess
from typing import Any, Iterable

import kos_retention_path_classes as pc

PREFLIGHT_FROZEN_INPUTS = "PREFLIGHT_FROZEN_INPUTS"
PREFLIGHT_REPORT_SHAPE = "PREFLIGHT_REPORT_SHAPE"
PREFLIGHT_PATH_CLASS = "PREFLIGHT_PATH_CLASS"

TERMINAL_STATUSES = frozenset(
    {
        "DONE",
        "PARTIAL",
        "BLOCKED",
        "STOPPED",
        "PASS",
        "CHANGES_REQUESTED",
        "FAIL",
        "APPROVE",
        "CONDITIONAL",
    }
)
_IDENTITY_RE = re.compile(r"^\S.*\s\([^()]+\)(?:（[^（）]+）)?;\s*runtime identity:\s*\S.*$")
_NEXT_HANDOFF_RE = re.compile(r"^NEXT-HANDOFF:\s*\S")
_MANIFEST_LINE_RE = re.compile(r"^([0-9a-fA-F]{64})\s+\*?(.+?)\s*$")
_CJK_RE = re.compile(r"[\u3000-\u303f\u3400-\u4dbf\u4e00-\u9fff\uff00-\uffef]")
_FENCE = chr(96) * 3

_KNOWN_CLASSES = frozenset(
    {pc.CLASS_REPO_ROOT, pc.CLASS_TASK_LOCAL, pc.CLASS_OWNERSHIP_REGISTRY, pc.CLASS_UNKNOWN_BLOCKED}
)


def _git_read(cwd: str, *args: str) -> tuple[int, str]:
    """Run one read-only git plumbing command; return (returncode, stdout)."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update({"GIT_CONFIG_NOSYSTEM": "1", "GIT_TERMINAL_PROMPT": "0"})
    try:
        result = subprocess.run(
            ["git", "--no-optional-locks", "-c", "gc.auto=0", "-C", cwd, *args],
            capture_output=True,
            text=True,
            env=env,
            timeout=60,
        )
    except (OSError, subprocess.SubprocessError):
        return 1, ""
    return result.returncode, result.stdout


def inspect_worktree_git_state(path: str, base_ref: str | None) -> tuple[bool | None, bool | None]:
    """Return (has_unmerged_commits, is_dirty); None means unverified (fails safe to preserve)."""
    if not os.path.isdir(path):
        return None, None
    code, status = _git_read(path, "status", "--porcelain", "--untracked-files=normal")
    is_dirty = bool(status.strip()) if code == 0 else None
    has_unmerged: bool | None = None
    if base_ref:
        code, head = _git_read(path, "rev-parse", "--verify", "HEAD")
        if code == 0 and head.strip():
            code, count = _git_read(path, "rev-list", "--count", base_ref + ".." + head.strip())
            if code == 0 and count.strip().isdigit():
                has_unmerged = int(count.strip()) > 0
    return has_unmerged, is_dirty


class BaseRefError(ValueError):
    """The explicit base ref is missing, unsafe or does not resolve to a commit."""


def resolve_base_ref(repo_root: str, base_ref: str | None) -> str:
    """Resolve an explicit base ref to a full commit id with read-only rev-parse.

    There is no fallback to HEAD or origin/main: a missing, blank, '-'-prefixed or
    unresolvable ref raises BaseRefError so callers fail closed before classification.
    """
    if not isinstance(base_ref, str) or not base_ref.strip():
        raise BaseRefError("BASE_REF_UNRESOLVED: --base-ref is required and must not be empty")
    if base_ref.startswith("-") or base_ref.strip().startswith("-"):
        raise BaseRefError(
            "BASE_REF_UNRESOLVED: --base-ref must not start with '-': " + repr(base_ref)
        )
    code, out = _git_read(
        repo_root, "rev-parse", "--verify", "--end-of-options", base_ref + "^{commit}"
    )
    lines = [line.strip() for line in out.splitlines() if line.strip()]
    if code != 0 or len(lines) != 1 or not re.fullmatch(r"[0-9a-fA-F]{40,64}", lines[0]):
        raise BaseRefError(
            "BASE_REF_UNRESOLVED: --base-ref does not resolve to a commit in --repo-root: "
            + repr(base_ref)
        )
    return lines[0].lower()


def _blocker(path: str, detail: str, source: str, code: str = "UNRESOLVED_WORKTREE") -> dict[str, Any]:
    return {"code": code, "task": None, "path": path, "detail": detail, "source": source}


def apply_path_classes(
    entries: list[dict[str, Any]],
    blockers: list[dict[str, Any]],
    *,
    repo_root: str,
    task_root: str,
    known_tasks: Iterable[str],
    ownership_registry: str | None,
    base_ref: str | None,
    base_ref_commit: str | None = None,
) -> dict[str, Any]:
    """Classify every registered worktree with the reviewed helper and append blockers.

    REPO_ROOT is a permanent read-only exclusion. TASK_LOCAL maps to its owning task (so the
    task stays WORKTREE_PROTECTED) and is blocked when its work is unmerged, dirty or unverified.
    OWNERSHIP_REGISTRY records the explicit owner and blocks when the entry preserves or blocks.
    Unmerged commits are counted against the explicit base_ref (resolved to base_ref_commit).
    Everything else, including any registry error, stays UNKNOWN_BLOCKED with UNRESOLVED_WORKTREE.
    """
    registry, registry_errors = pc.load_ownership_registry(ownership_registry)
    known = set(known_tasks)
    # Explicit base ref only (KOS-KIT-RETENTION-HARDEN-064): resolve it before any worktree is
    # inspected, and fail closed instead of falling back to repo-root HEAD or origin/main.
    if base_ref_commit is None:
        base_ref_commit = resolve_base_ref(repo_root, base_ref)
    elif (
        not isinstance(base_ref, str)
        or not base_ref.strip()
        or base_ref.startswith("-")
        or not re.fullmatch(r"[0-9a-f]{40,64}", str(base_ref_commit))
    ):
        raise BaseRefError("BASE_REF_UNRESOLVED: explicit --base-ref and resolved commit required")
    counts = {name: 0 for name in sorted(_KNOWN_CLASSES)}
    for entry in entries:
        path = entry["path"]
        source = entry.get("git_dir", "")
        entry["basename"] = os.path.basename(path.rstrip("/")) or path
        has_unmerged, is_dirty = inspect_worktree_git_state(path, base_ref_commit)
        result = pc.classify_worktree_path(
            path,
            repo_root=repo_root,
            task_root=task_root,
            known_tasks=known,
            registry=registry,
            registry_errors=registry_errors,
            has_unmerged_commits=has_unmerged,
            is_dirty=is_dirty,
        )
        klass = result["classification"]
        if klass not in _KNOWN_CLASSES:
            klass = pc.CLASS_UNKNOWN_BLOCKED
        counts[klass] += 1
        entry["path_class"] = klass
        entry["path_class_reason"] = result["reason"]
        entry["excluded"] = bool(result["excluded"])
        entry["never_delete"] = bool(result["never_delete"])
        entry["preserve"] = bool(result["preserve"])
        entry["blocks_plan"] = bool(result["blocks_plan"])
        entry["git_state"] = {"has_unmerged_commits": has_unmerged, "is_dirty": is_dirty}

        if klass == pc.CLASS_REPO_ROOT:
            entry["mapping"] = "repo_root"
            continue
        if klass == pc.CLASS_TASK_LOCAL:
            entry["mapping"] = result["owner_task"]
            entry["owner_task"] = result["owner_task"]
            if result["preserve"]:
                blockers.append(
                    _blocker(
                        path,
                        "TASK_LOCAL worktree of "
                        + str(result["owner_task"])
                        + " holds unmerged, dirty or unverified work (unmerged="
                        + str(has_unmerged)
                        + ", dirty="
                        + str(is_dirty)
                        + ")",
                        source,
                        code="WORKTREE_UNMERGED_OR_DIRTY",
                    )
                )
            continue
        if klass == pc.CLASS_OWNERSHIP_REGISTRY:
            owner = result["owner_task"]
            entry["owner"] = owner
            entry["mapping"] = owner if owner in known else "ownership_registry"
            if result["blocks_plan"] or result["preserve"]:
                blockers.append(
                    _blocker(
                        path,
                        "OWNERSHIP_REGISTRY entry for "
                        + repr(owner)
                        + " preserves or blocks: "
                        + str(result["reason"]),
                        source,
                        code="WORKTREE_REGISTRY_PRESERVED",
                    )
                )
            continue
        entry["mapping"] = "unresolved"
        blockers.append(
            _blocker(path, "UNKNOWN_BLOCKED worktree path class: " + str(result["reason"]), source)
        )
    return {
        "enabled": True,
        "repo_root": os.path.realpath(repo_root),
        "ownership_registry": ownership_registry,
        "registry_errors": list(registry_errors),
        "base_ref": base_ref,
        "base_ref_commit": base_ref_commit,
        "class_counts": counts,
    }


def _sha256_file(path: str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 16), b""):
            digest.update(chunk)
    return digest.hexdigest()


def check_frozen_inputs(task_dir: str) -> dict[str, Any]:
    """Re-verify <task_dir>/instructions/inputs.sha256; fail closed on any problem."""
    manifest = os.path.join(task_dir, "instructions", "inputs.sha256")
    failures: list[str] = []
    checked = 0
    if not os.path.isfile(manifest):
        return {"ok": False, "checked": 0, "failures": ["manifest missing: " + manifest]}
    try:
        with open(manifest, "r", encoding="utf-8") as handle:
            lines = handle.read().splitlines()
    except (OSError, UnicodeDecodeError) as exc:
        return {"ok": False, "checked": 0, "failures": ["manifest unreadable: " + str(exc)]}
    base = os.path.realpath(task_dir)
    for number, line in enumerate(lines, 1):
        if not line.strip():
            continue
        match = _MANIFEST_LINE_RE.match(line)
        if not match:
            failures.append("line " + str(number) + ": malformed manifest entry")
            continue
        expected, rel = match.group(1).lower(), match.group(2)
        target = os.path.realpath(os.path.join(base, rel))
        if os.path.isabs(rel) or not (target == base or target.startswith(base + os.sep)):
            failures.append("line " + str(number) + ": path escapes the task directory: " + rel)
            continue
        if not os.path.isfile(target):
            failures.append(rel + ": missing")
            continue
        checked += 1
        if _sha256_file(target) != expected:
            failures.append(rel + ": SHA-256 mismatch")
    if checked == 0 and not failures:
        failures.append("manifest has no entries")
    return {"ok": not failures, "checked": checked, "failures": failures}


def check_report_shape(report_path: str | None) -> dict[str, Any]:
    """Check the worker report contract: status line, identity line, final NEXT-HANDOFF line."""
    if not report_path:
        return {"ok": False, "failures": ["no worker report given (--worker-report)"]}
    if not os.path.isfile(report_path):
        return {"ok": False, "failures": ["report missing: " + report_path]}
    try:
        with open(report_path, "r", encoding="utf-8") as handle:
            lines = handle.read().splitlines()
    except (OSError, UnicodeDecodeError) as exc:
        return {"ok": False, "failures": ["report unreadable: " + str(exc)]}
    nonempty = [line for line in lines if line.strip()]
    if not nonempty:
        return {"ok": False, "failures": ["report is empty"]}
    failures: list[str] = []
    status = nonempty[0].strip().split()[0]
    if status not in TERMINAL_STATUSES:
        failures.append("first line is not a terminal status word")
    if len(lines) < 2 or not _IDENTITY_RE.match(lines[1].strip()):
        failures.append("second line is not '<name> (<role>); runtime identity: <runtime>'")
    if not _NEXT_HANDOFF_RE.match(nonempty[-1].strip()):
        failures.append("last non-empty line is not a NEXT-HANDOFF line")
    in_fence = False
    for line in lines:
        if line.lstrip().startswith(_FENCE):
            in_fence = not in_fence
            continue
        if not in_fence and _CJK_RE.search(line) and not line.startswith("NEXT-HANDOFF"):
            failures.append("report prose outside fenced code contains CJK characters")
            break
    return {"ok": not failures, "status": status, "failures": failures}


def run_worker_preflight(
    worker_task: str,
    worker_report: str | None,
    *,
    path_classes_enabled: bool,
) -> dict[str, Any]:
    """Run frozen-input, report-shape and path-class checks for the worker task."""
    frozen = check_frozen_inputs(worker_task)
    shape = check_report_shape(worker_report)
    path_class = {
        "ok": bool(path_classes_enabled),
        "failures": [] if path_classes_enabled else ["path-class wiring disabled: --repo-root missing"],
    }
    failures = (
        [
            _blocker(worker_task, detail, "worker_preflight", PREFLIGHT_FROZEN_INPUTS)
            for detail in frozen["failures"]
        ]
        + [
            _blocker(worker_report or worker_task, detail, "worker_preflight", PREFLIGHT_REPORT_SHAPE)
            for detail in shape["failures"]
        ]
        + [
            _blocker(worker_task, detail, "worker_preflight", PREFLIGHT_PATH_CLASS)
            for detail in path_class["failures"]
        ]
    )
    return {
        "enabled": True,
        "worker_task": os.path.realpath(worker_task),
        "worker_report": worker_report,
        "decision": "passed" if not failures else "refused",
        "checks": {"frozen_inputs": frozen, "report_shape": shape, "path_class": path_class},
        "failures": failures,
    }
