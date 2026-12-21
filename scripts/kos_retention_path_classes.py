#!/usr/bin/env python3
"""Minimal retention path classification helper for KOS-KIT-RETENTION-RULE-IMPLEMENT-050.

Implements the three explicit worktree path classes defined by rule 019 / audit 047:
- REPO_ROOT: permanent read-only scan exclusion (never delete, never mutate).
- TASK_LOCAL: mapped to its owning task under <task_root>/<TASK_ID>/worktree*;
  NEVER excluded from governance, and preserves unmerged/dirty/unverified work.
- OWNERSHIP_REGISTRY: explicit JSON registry entry for known non-task-local paths;
  malformed entries fail closed as UNKNOWN_BLOCKED.
- UNKNOWN_BLOCKED: any other path stays blocked with UNRESOLVED_WORKTREE.

Standard library only; zero mutations or git writes.
"""

from __future__ import annotations

import json
import os
from typing import Any

CLASS_REPO_ROOT = "REPO_ROOT"
CLASS_TASK_LOCAL = "TASK_LOCAL"
CLASS_OWNERSHIP_REGISTRY = "OWNERSHIP_REGISTRY"
CLASS_UNKNOWN_BLOCKED = "UNKNOWN_BLOCKED"

_REQUIRED_REGISTRY_FIELDS = ("path", "owner", "preserve", "reason")


def _norm(path: str) -> str:
    return os.path.realpath(os.path.abspath(path))


def load_ownership_registry(registry_path: str | None) -> tuple[dict[str, dict[str, Any]], list[str]]:
    """Load an explicit ownership registry JSON file fail-closed."""
    if not registry_path:
        return {}, []
    if not os.path.isfile(registry_path):
        return {}, [f"OWNERSHIP_REGISTRY_MISSING:{registry_path}"]
    try:
        with open(registry_path, "r", encoding="utf-8") as handle:
            raw = json.load(handle)
    except (OSError, json.JSONDecodeError) as exc:
        return {}, [f"OWNERSHIP_REGISTRY_MALFORMED:{exc}"]
    if not isinstance(raw, dict) or not isinstance(raw.get("entries"), list):
        return {}, ["OWNERSHIP_REGISTRY_MALFORMED:expected object with entries list"]

    mapping: dict[str, dict[str, Any]] = {}
    errors: list[str] = []
    for idx, entry in enumerate(raw["entries"]):
        if not isinstance(entry, dict) or any(
            field not in entry or entry[field] in (None, "") for field in _REQUIRED_REGISTRY_FIELDS
        ):
            errors.append(f"OWNERSHIP_REGISTRY_ENTRY_INVALID:index={idx}")
            continue
        key = _norm(str(entry["path"]))
        if key in mapping:
            errors.append(f"OWNERSHIP_REGISTRY_DUPLICATE:{key}")
            continue
        mapping[key] = dict(entry)
    return mapping, errors


def classify_worktree_path(
    path: str,
    *,
    repo_root: str,
    task_root: str | None = None,
    known_tasks: set[str] | None = None,
    registry: dict[str, dict[str, Any]] | None = None,
    registry_errors: list[str] | None = None,
    has_unmerged_commits: bool | None = None,
    is_dirty: bool | None = None,
) -> dict[str, Any]:
    """Classify one worktree path strictly into REPO_ROOT, TASK_LOCAL, OWNERSHIP_REGISTRY, or UNKNOWN_BLOCKED."""
    norm_path = _norm(path)
    norm_repo = _norm(repo_root)

    # 1. REPO_ROOT: permanent never-delete scan exclusion.
    if norm_path == norm_repo:
        return {
            "path": norm_path,
            "classification": CLASS_REPO_ROOT,
            "excluded": True,
            "never_delete": True,
            "blocks_plan": False,
            "preserve": True,
            "owner_task": None,
            "reason": "REPO_ROOT_PERMANENT_EXCLUSION",
        }

    # 2. TASK_LOCAL: <task_root>/<TASK_ID>/worktree (or worktrees/<name>).
    # Never excluded from governance; preserve unmerged/dirty/unverified work.
    if task_root and known_tasks:
        norm_task_root = _norm(task_root)
        prefix = norm_task_root.rstrip(os.sep) + os.sep
        if norm_path.startswith(prefix):
            rel_parts = norm_path[len(prefix) :].split(os.sep)
            if len(rel_parts) >= 2 and rel_parts[1] in ("worktree", "worktrees"):
                task_id = rel_parts[0]
                folded = {t.casefold(): t for t in known_tasks}
                matched = folded.get(task_id.casefold())
                if matched is not None:
                    unverified = has_unmerged_commits is None or is_dirty is None
                    must_preserve = bool(has_unmerged_commits) or bool(is_dirty) or unverified
                    return {
                        "path": norm_path,
                        "classification": CLASS_TASK_LOCAL,
                        "excluded": False,
                        "never_delete": False,
                        "blocks_plan": False,
                        "preserve": must_preserve,
                        "owner_task": matched,
                        "reason": (
                            "TASK_LOCAL_PRESERVE_WORK"
                            if must_preserve
                            else "TASK_LOCAL_CLEAN_GOVERNED"
                        ),
                    }

    # Fail closed if registry itself had errors.
    if registry_errors:
        return {
            "path": norm_path,
            "classification": CLASS_UNKNOWN_BLOCKED,
            "excluded": False,
            "never_delete": True,
            "blocks_plan": True,
            "preserve": True,
            "owner_task": None,
            "reason": registry_errors[0],
        }

    # 3. Explicit ownership registry (exact realpath match only).
    if registry and norm_path in registry:
        entry = registry[norm_path]
        preserve = bool(entry["preserve"])
        blocks = bool(entry.get("blocks_plan", preserve))
        return {
            "path": norm_path,
            "classification": CLASS_OWNERSHIP_REGISTRY,
            "excluded": False,
            "never_delete": preserve,
            "blocks_plan": blocks,
            "preserve": preserve,
            "owner_task": str(entry["owner"]),
            "reason": str(entry["reason"]),
        }

    # 4. Unknown / unregistered paths remain strictly blocked.
    return {
        "path": norm_path,
        "classification": CLASS_UNKNOWN_BLOCKED,
        "excluded": False,
        "never_delete": True,
        "blocks_plan": True,
        "preserve": True,
        "owner_task": None,
        "reason": "UNRESOLVED_WORKTREE",
    }
