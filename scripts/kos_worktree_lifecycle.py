#!/usr/bin/env python3
"""kos-worktree-lifecycle: Canonical lifecycle guard prototype for task worktrees.

Read-only prototype (KOS-KIT-WORKTREE-LIFECYCLE-GUARD-108 / FIX-110):
- Never creates, deletes, moves, renames, cleans, or modifies any worktree or live KOS record.
- Emits deterministic JSON diagnostics and migration recommendations only.
- Standard library only; Python >= 3.9.

Canonical lifecycle states (documentation & validation rules; no state-write path yet):
    create    -> active | abandoned
    active    -> handoff | completed | abandoned
    handoff   -> active | completed | abandoned
    completed -> archived | released
    abandoned -> active | archived
    archived  -> released
    released  -> (terminal)
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, Iterable, List, Optional, Sequence, Set, Tuple

CANONICAL_STATES: Tuple[str, ...] = (
    "create",
    "active",
    "handoff",
    "completed",
    "abandoned",
    "archived",
    "released",
)

ALLOWED_TRANSITIONS: Dict[str, Set[str]] = {
    "create": {"active", "abandoned"},
    "active": {"handoff", "completed", "abandoned"},
    "handoff": {"active", "completed", "abandoned"},
    "completed": {"archived", "released"},
    "abandoned": {"active", "archived"},
    "archived": {"released"},
    "released": set(),
}

# States in which a task is considered to still own a live worktree.
LIVE_STATES: Set[str] = {"create", "active", "handoff"}

# States that are never silently eligible for cleanup without explicit triage/archive.
PROTECTED_STATES: Set[str] = {"create", "active", "handoff", "abandoned"}


def _is_tz_aware_iso8601(value: str) -> bool:
    """Return True iff `value` is a valid ISO-8601 timestamp with explicit timezone info."""
    if not isinstance(value, str):
        return False
    raw = value.strip()
    if not raw:
        return False
    if raw.endswith("Z"):
        raw = raw[:-1] + "+00:00"
    try:
        parsed = datetime.fromisoformat(raw)
    except ValueError:
        return False
    return parsed.tzinfo is not None and parsed.utcoffset() is not None


@dataclass(frozen=True)
class ContinuationRecord:
    """Explicit link allowing a task to continue work in a new worktree."""

    record_type: str  # "continuation"
    task_id: str
    prior_worktree_path: str
    new_worktree_path: str
    owning_badge: str
    reason: str
    created_at: str

    def validate(self) -> List[str]:
        errors: List[str] = []
        if self.record_type != "continuation":
            errors.append("record_type must be 'continuation'")
        for name, value in (
            ("task_id", self.task_id),
            ("prior_worktree_path", self.prior_worktree_path),
            ("new_worktree_path", self.new_worktree_path),
            ("owning_badge", self.owning_badge),
            ("reason", self.reason),
            ("created_at", self.created_at),
        ):
            if not isinstance(value, str) or not value.strip():
                errors.append(f"missing required field: {name}")
        if self.created_at and self.created_at.strip() and not _is_tz_aware_iso8601(self.created_at):
            errors.append("created_at must be a timezone-aware ISO-8601 timestamp")
        if (
            self.prior_worktree_path
            and self.new_worktree_path
            and self.prior_worktree_path == self.new_worktree_path
        ):
            errors.append("new_worktree_path must differ from prior_worktree_path")
        return errors


@dataclass(frozen=True)
class AbandonmentRecord:
    """Explicit triage record for half-finished work. Never implies cleanup eligibility."""

    record_type: str  # "abandonment"
    task_id: str
    worktree_path: str
    owning_badge: str
    reason: str
    triage_owner: str
    created_at: str
    cleanup_eligible: bool = False

    def validate(self) -> List[str]:
        errors: List[str] = []
        if self.record_type != "abandonment":
            errors.append("record_type must be 'abandonment'")
        for name, value in (
            ("task_id", self.task_id),
            ("worktree_path", self.worktree_path),
            ("owning_badge", self.owning_badge),
            ("reason", self.reason),
            ("triage_owner", self.triage_owner),
            ("created_at", self.created_at),
        ):
            if not isinstance(value, str) or not value.strip():
                errors.append(f"missing required field: {name}")
        if self.created_at and self.created_at.strip() and not _is_tz_aware_iso8601(self.created_at):
            errors.append("created_at must be a timezone-aware ISO-8601 timestamp")
        if self.cleanup_eligible:
            errors.append("abandonment record cannot silently mark cleanup_eligible=True")
        return errors


@dataclass(frozen=True)
class WorktreeRecord:
    """Read-only snapshot of a registered worktree."""

    task_id: Optional[str]
    owning_badge: Optional[str]
    branch: str
    worktree_path: str
    state: str
    dirty: bool
    uncommitted_count: int = 0
    last_activity: Optional[str] = None
    linked_current: Optional[str] = None
    downstream_references: Tuple[str, ...] = ()
    expected_badge: Optional[str] = None
    terminal_report_present: bool = False


@dataclass(frozen=True)
class GuardDecision:
    allowed: bool
    code: str
    reason: str
    blockers: Tuple[str, ...] = ()
    details: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "allowed": self.allowed,
            "code": self.code,
            "reason": self.reason,
            "blockers": list(self.blockers),
            "details": dict(self.details),
        }


def is_valid_transition(current: str, target: str) -> bool:
    if current not in ALLOWED_TRANSITIONS or target not in CANONICAL_STATES:
        return False
    return target in ALLOWED_TRANSITIONS[current]


def _identity_and_location_blockers(record: WorktreeRecord) -> List[str]:
    """Fail-closed checks shared across preflight, scope, and safe-release."""
    blockers: List[str] = []
    if record.state not in CANONICAL_STATES:
        blockers.append(f"invalid_state:{record.state}")
    if not record.task_id or not record.task_id.strip():
        blockers.append("unknown_task_id")
    if not record.owning_badge or not record.owning_badge.strip():
        blockers.append("unknown_owning_badge")
    if (
        record.expected_badge
        and record.owning_badge
        and record.expected_badge != record.owning_badge
    ):
        blockers.append("identity_mismatch")
    if not isinstance(record.branch, str) or not record.branch.strip():
        blockers.append("empty_branch")
    if not isinstance(record.worktree_path, str) or not record.worktree_path.strip():
        blockers.append("empty_worktree_path")
    return blockers


def check_safe_release(record: WorktreeRecord) -> GuardDecision:
    """Verify a worktree can safely transition to `released`."""
    blockers = _identity_and_location_blockers(record)
    if record.state in CANONICAL_STATES and record.state not in {"completed", "archived"}:
        blockers.append(f"state_not_releasable:{record.state}")
    if record.dirty or record.uncommitted_count > 0:
        blockers.append("dirty_worktree")
    if not record.terminal_report_present:
        blockers.append("missing_terminal_report")
    if record.downstream_references:
        blockers.append("downstream_references_present")

    if blockers:
        return GuardDecision(
            allowed=False,
            code="RELEASE_BLOCKED",
            reason="worktree does not meet safe-release preconditions",
            blockers=tuple(blockers),
        )
    return GuardDecision(
        allowed=True,
        code="ALLOW_RELEASE",
        reason="clean completed/archived worktree with terminal report and no downstream references",
        details={"task_id": record.task_id, "worktree_path": record.worktree_path},
    )


def preflight_worktree(record: WorktreeRecord) -> Dict[str, Any]:
    """Emit structured preflight report; fail closed on unknown, empty, or conflicting fields.

    Safe-release blockers are folded into `blockers` so callers checking exit code or
    `blockers` fail closed whenever `cleanup_eligible` is False.
    """
    release = check_safe_release(record)
    blockers = list(release.blockers)

    return {
        "task_id": record.task_id or "UNKNOWN",
        "owning_badge_identity": record.owning_badge or "UNKNOWN",
        "branch": record.branch or "UNKNOWN",
        "worktree_path": record.worktree_path or "UNKNOWN",
        "state": record.state,
        "dirty": record.dirty,
        "uncommitted_count": record.uncommitted_count,
        "last_activity": record.last_activity or "UNKNOWN",
        "linked_current": record.linked_current or "NONE",
        "downstream_references": list(record.downstream_references),
        "cleanup_eligible": release.allowed,
        "identity_ok": not any(
            b in blockers for b in ("unknown_task_id", "unknown_owning_badge", "identity_mismatch")
        ),
        "blockers": blockers,
    }


def check_create_worktree(
    task_id: str,
    new_worktree_path: str,
    owning_badge: str,
    existing_worktrees: Sequence[WorktreeRecord],
    continuation: Optional[ContinuationRecord] = None,
) -> GuardDecision:
    """Prevent duplicate active or unresolved worktrees unless an explicit continuation link exists."""
    arg_errors: List[str] = []
    for name, value in (
        ("task_id", task_id),
        ("new_worktree_path", new_worktree_path),
        ("owning_badge", owning_badge),
    ):
        if not isinstance(value, str) or not value.strip():
            arg_errors.append(f"blank required argument: {name}")
    if arg_errors:
        return GuardDecision(
            allowed=False,
            code="INVALID_CREATE_ARGS",
            reason="; ".join(arg_errors),
            blockers=tuple(arg_errors),
        )

    unresolved_for_task = [
        wt for wt in existing_worktrees if wt.task_id == task_id and wt.state == "abandoned"
    ]
    if unresolved_for_task and continuation is None:
        return GuardDecision(
            allowed=False,
            code="UNRESOLVED_PRIOR_WORKTREE",
            reason="task has an abandoned worktree requiring triage or explicit continuation",
            blockers=tuple(wt.worktree_path or "UNKNOWN" for wt in unresolved_for_task),
            details={"task_id": task_id, "unresolved_count": len(unresolved_for_task)},
        )

    active_for_task = [
        wt for wt in existing_worktrees if wt.task_id == task_id and wt.state in LIVE_STATES
    ]
    if not active_for_task:
        return GuardDecision(
            allowed=True,
            code="ALLOW_CREATE",
            reason="no prior active worktree for task",
            details={"task_id": task_id, "new_worktree_path": new_worktree_path},
        )

    if len(active_for_task) > 1:
        return GuardDecision(
            allowed=False,
            code="MULTIPLE_ACTIVE_WORKTREES",
            reason="task already has more than one live worktree; triage before creating another",
            blockers=tuple(wt.worktree_path or "UNKNOWN" for wt in active_for_task),
            details={"task_id": task_id, "live_count": len(active_for_task)},
        )

    prior = active_for_task[0]
    if continuation is None:
        return GuardDecision(
            allowed=False,
            code="DUPLICATE_ACTIVE_WORKTREE",
            reason="task already owns an active worktree without an explicit continuation link",
            blockers=(prior.worktree_path,),
            details={"task_id": task_id, "prior_state": prior.state},
        )

    errors = continuation.validate()
    if continuation.task_id != task_id:
        errors.append("continuation task_id mismatch")
    if continuation.prior_worktree_path != prior.worktree_path:
        errors.append("continuation prior_worktree_path does not match active worktree")
    if continuation.new_worktree_path != new_worktree_path:
        errors.append("continuation new_worktree_path does not match requested path")
    if continuation.owning_badge != owning_badge:
        errors.append("continuation owning_badge mismatch")

    if errors:
        return GuardDecision(
            allowed=False,
            code="INVALID_CONTINUATION_LINK",
            reason="; ".join(errors),
            blockers=(prior.worktree_path,),
            details={"task_id": task_id, "validation_errors": errors},
        )

    return GuardDecision(
        allowed=True,
        code="ALLOW_CONTINUATION",
        reason="explicit valid continuation link provided",
        details={
            "task_id": task_id,
            "prior_worktree_path": prior.worktree_path,
            "new_worktree_path": new_worktree_path,
            "continuation_reason": continuation.reason,
        },
    )


def check_cleanup_scope(
    target_task_id: str,
    target_dependencies: Iterable[str],
    all_worktrees: Sequence[WorktreeRecord],
) -> GuardDecision:
    """Scope-aware cleanup blocking (fail-closed for unknown/invalid/own/dependent).

    - Unknown owner, identity mismatch, non-canonical state, or empty branch/path
      ALWAYS blocks globally regardless of `dirty`.
    - Own or dependent worktrees ALWAYS block when dirty, uncommitted_count > 0,
      or in a PROTECTED_STATES state (`create`, `active`, `handoff`, `abandoned`),
      regardless of `dirty`.
    - Known-owner, valid-state unrelated worktrees do NOT block `target_task_id`.
    """
    deps = set(target_dependencies)
    blocking: List[str] = []
    ignored_unrelated: List[str] = []

    for wt in all_worktrees:
        base_blockers = _identity_and_location_blockers(wt)
        if base_blockers:
            label = wt.worktree_path or "UNKNOWN"
            blocking.append(f"{base_blockers[0]}:{label}")
            continue
        if wt.task_id == target_task_id:
            if wt.dirty or wt.uncommitted_count > 0 or wt.state in PROTECTED_STATES:
                blocking.append(f"owned_protected_or_dirty:{wt.worktree_path}")
            continue
        if wt.task_id in deps:
            if wt.dirty or wt.uncommitted_count > 0 or wt.state in PROTECTED_STATES:
                blocking.append(f"dependent_protected_or_dirty:{wt.worktree_path}")
            continue
        if wt.dirty or wt.uncommitted_count > 0 or wt.state in PROTECTED_STATES:
            ignored_unrelated.append(wt.worktree_path)

    if blocking:
        return GuardDecision(
            allowed=False,
            code="CLEANUP_BLOCKED",
            reason="blocked by own, dependent, protected, invalid, or unknown-owner worktree(s)",
            blockers=tuple(blocking),
            details={"ignored_unrelated_dirty": ignored_unrelated},
        )

    return GuardDecision(
        allowed=True,
        code="ALLOW_SCOPED_CLEANUP",
        reason="no own, dependent, invalid, or unknown-owner worktrees block this scope",
        details={"ignored_unrelated_dirty": ignored_unrelated},
    )


def parse_worktree_porcelain(text: str) -> List[WorktreeRecord]:
    """Parse `git worktree list --porcelain` into read-only WorktreeRecord snapshots.

    Registry entries do not carry verified KOS ownership metadata, so `task_id` and
    `owning_badge` remain None (fail-closed) until bound by an authoritative record.
    """
    records: List[WorktreeRecord] = []
    current_path: Optional[str] = None
    current_branch = ""
    current_head = ""

    def flush() -> None:
        nonlocal current_path, current_branch, current_head
        if current_path is None:
            return
        branch = current_branch or (f"detached@{current_head[:8]}" if current_head else "")
        records.append(
            WorktreeRecord(
                task_id=None,
                owning_badge=None,
                branch=branch,
                worktree_path=current_path,
                state="active",
                dirty=False,
            )
        )
        current_path = None
        current_branch = ""
        current_head = ""

    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            flush()
            continue
        if line.startswith("worktree "):
            flush()
            current_path = line[len("worktree ") :].strip()
        elif line.startswith("HEAD "):
            current_head = line[len("HEAD ") :].strip()
        elif line.startswith("branch "):
            ref = line[len("branch ") :].strip()
            current_branch = ref[len("refs/heads/") :] if ref.startswith("refs/heads/") else ref
        elif line == "detached":
            current_branch = ""
    flush()
    return records


def load_worktree_registry(repo_path: str) -> List[WorktreeRecord]:
    """Read-only live registry loader using `git --no-optional-locks worktree list --porcelain`."""
    proc = subprocess.run(
        ["git", "-C", repo_path, "--no-optional-locks", "worktree", "list", "--porcelain"],
        check=True,
        capture_output=True,
        text=True,
        timeout=30,
    )
    return parse_worktree_porcelain(proc.stdout)


def _record_to_dict(rec: WorktreeRecord) -> Dict[str, Any]:
    return {
        "task_id": rec.task_id,
        "owning_badge": rec.owning_badge,
        "branch": rec.branch,
        "worktree_path": rec.worktree_path,
        "state": rec.state,
        "dirty": rec.dirty,
        "uncommitted_count": rec.uncommitted_count,
        "last_activity": rec.last_activity,
        "linked_current": rec.linked_current,
        "downstream_references": list(rec.downstream_references),
        "expected_badge": rec.expected_badge,
        "terminal_report_present": rec.terminal_report_present,
    }


def _main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="KOS worktree lifecycle guard (read-only prototype)")
    parser.add_argument(
        "command",
        choices=("states", "preflight", "registry", "plan-scope"),
        help="Read-only diagnostic command to execute.",
    )
    parser.add_argument("--input", help="Optional JSON file describing a WorktreeRecord for preflight.")
    parser.add_argument("--repo", help="Git repository path for read-only registry / plan-scope commands.")
    parser.add_argument("--task-id", help="Target task id for plan-scope.")
    parser.add_argument("--dep", action="append", default=[], help="Dependent task id for plan-scope.")
    args = parser.parse_args(argv)

    if args.command == "states":
        print(
            json.dumps(
                {
                    "canonical_states": list(CANONICAL_STATES),
                    "allowed_transitions": {k: sorted(v) for k, v in sorted(ALLOWED_TRANSITIONS.items())},
                    "live_states": sorted(LIVE_STATES),
                    "protected_states": sorted(PROTECTED_STATES),
                },
                indent=2,
                sort_keys=True,
            )
        )
        return 0

    if args.command == "registry":
        if not args.repo:
            parser.error("registry requires --repo <path>")
        records = load_worktree_registry(args.repo)
        print(
            json.dumps(
                {"count": len(records), "mode": "read-only", "worktrees": [_record_to_dict(r) for r in records]},
                indent=2,
                sort_keys=True,
            )
        )
        return 0

    if args.command == "plan-scope":
        if not args.repo or not args.task_id:
            parser.error("plan-scope requires --repo <path> and --task-id <id>")
        records = load_worktree_registry(args.repo)
        decision = check_cleanup_scope(args.task_id, args.dep, records)
        payload = decision.to_dict()
        payload["mode"] = "plan-only"
        payload["deletion_enabled"] = False
        payload["registry_count"] = len(records)
        print(json.dumps(payload, indent=2, sort_keys=True))
        return 0 if decision.allowed else 1

    if not args.input:
        parser.error("preflight requires --input <record.json>")
    with open(args.input, "r", encoding="utf-8") as handle:
        raw = json.load(handle)
    rec = WorktreeRecord(
        task_id=raw.get("task_id"),
        owning_badge=raw.get("owning_badge"),
        branch=raw.get("branch", ""),
        worktree_path=raw.get("worktree_path", ""),
        state=raw.get("state", "unknown"),
        dirty=bool(raw.get("dirty", False)),
        uncommitted_count=int(raw.get("uncommitted_count", 0)),
        last_activity=raw.get("last_activity"),
        linked_current=raw.get("linked_current"),
        downstream_references=tuple(raw.get("downstream_references") or ()),
        expected_badge=raw.get("expected_badge"),
        terminal_report_present=bool(raw.get("terminal_report_present", False)),
    )
    report = preflight_worktree(rec)
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if not report["blockers"] else 1


if __name__ == "__main__":
    sys.exit(_main())
