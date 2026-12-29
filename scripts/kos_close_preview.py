#!/usr/bin/env python3
"""Standalone, strictly read-only closeout inventory for one declared scratch root.

Contract:
- One command; no execute switch, deletion path, subprocess or wrapper import.
- Traversal is bounded to the declared own scratch root (no workspace scans).
- Traversal uses os.lstat / os.scandir without following symlinks and never reads
  file contents. Canonical identity inputs at the workspace root are checked with
  metadata and a small JSON/text read; they are inputs, not part of the traversal.
- Always reports deleted_bytes=0 / deleted_count=0 and exits 0 with JSON.
- safe_inventory means the read-only accounting completed; cleanup_eligible is
  always false because no independent authoritative identity service exists.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path
from typing import Any

SCHEMA_VERSION = "kos.close_preview.v2"
DEFAULT_MAX_ENTRIES = 50000
DEFAULT_MAX_DEPTH = 32
SAFE_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$")
ACTIVE_CURRENT_STATES = frozenset({"CLAIMED", "IN_PROGRESS"})
ACTIVE_BOARD_STATES = frozenset({"工作中", "WORKING", "CLAIMED", "ACTIVE", "BUSY"})

EMPTY_INVENTORY: dict[str, Any] = {
    "total_bytes": 0,
    "total_blocks_512": 0,
    "total_files": 0,
    "total_dirs": 0,
    "total_symlinks": 0,
    "total_hardlinks": 0,
    "entries_seen": 0,
    "max_depth_reached": 0,
    "truncated": False,
}


def _empty_inventory() -> dict[str, Any]:
    return dict(EMPTY_INVENTORY)


def _empty_reported() -> dict[str, list[Any]]:
    return {
        "protected": [],
        "active": [],
        "unknown": [],
        "unregistered": [],
        "evidence_referenced": [],
    }


def _empty_scan() -> dict[str, Any]:
    return {
        "safe_inventory": False,
        "refusal_reasons": [],
        "unknowns": [],
        "inventory": _empty_inventory(),
        "reported": _empty_reported(),
    }


def _is_within(path: Path, root: Path) -> bool:
    try:
        path.relative_to(root)
        return True
    except ValueError:
        return False


def _has_symlink_ancestor(path: Path, stop_at: Path) -> bool:
    cur = path
    while True:
        if cur.is_symlink():
            return True
        if cur == stop_at or cur.parent == cur:
            break
        cur = cur.parent
    return False


def _has_symlink_in_declared_path(path: Path, stop_at: Path) -> bool:
    """Check components of a caller-supplied path before realpath collapsing."""
    cur = path
    while cur != stop_at and cur.parent != cur:
        if os.path.islink(cur):
            return True
        cur = cur.parent
    return False


def _stat_meta(path: Path) -> dict[str, Any] | None:
    try:
        st = os.lstat(path)
    except OSError:
        return None
    return {
        "dev": int(st.st_dev),
        "ino": int(st.st_ino),
        "mode": int(st.st_mode),
        "size": int(st.st_size),
        "mtime_ns": int(st.st_mtime_ns),
        "is_symlink": bool(os.path.islink(path)),
    }


def _snapshot_inputs(ws_real: Path, scratch_root: Path) -> dict[str, Any]:
    return {
        "workspace_root": _stat_meta(ws_real),
        "scratch_root": _stat_meta(scratch_root),
        "CURRENT.json": _stat_meta(ws_real / "CURRENT.json"),
        "BOARD.md": _stat_meta(ws_real / "BOARD.md"),
    }


def _board_row_matches(board: Path, task_id: str, seat: str | None) -> bool:
    if not board.is_file() or board.is_symlink():
        return False
    try:
        raw = board.read_text(encoding="utf-8")
    except OSError:
        return False
    stripped = raw.strip()
    if stripped.startswith("{") or stripped.startswith("["):
        try:
            payload = json.loads(stripped)
        except json.JSONDecodeError:
            return False
        rows = payload if isinstance(payload, list) else (
            payload.get("rows") if isinstance(payload, dict) and isinstance(payload.get("rows"), list) else []
        )
        for row in rows:
            if not isinstance(row, dict):
                continue
            if str(row.get("task_id") or row.get("task") or "").strip() != task_id:
                continue
            if str(row.get("state") or row.get("status") or "").strip() not in ACTIVE_BOARD_STATES:
                continue
            if seat and str(row.get("seat") or "").strip() != seat:
                continue
            return True
        return False
    for line in raw.splitlines():
        s = line.strip()
        if not s or s.startswith("#") or s.startswith("---"):
            continue
        cols = [c.strip() for c in s.strip("|").split("|")] if "|" in s else s.split()
        if len(cols) < 3:
            continue
        r_seat, r_state, r_task = cols[0], cols[1], cols[2].split()[0] if cols[2].split() else ""
        if r_task == task_id and r_state in ACTIVE_BOARD_STATES and (not seat or r_seat == seat):
            return True
    return False


def check_identity_inputs(
    args: argparse.Namespace,
    ws_real: Path,
    ws_abs: Path,
    refusals: list[str],
) -> dict[str, Any]:
    """Check canonical identity inputs only; refuse swaps, spoofing and gaps."""
    identity: dict[str, Any] = {
        "task_id": args.task_id,
        "expected_seat": args.expected_seat,
        "current_path": str(ws_real / "CURRENT.json"),
        "board_path": str(ws_real / "BOARD.md"),
        "current_verified": False,
        "board_verified": False,
    }

    for label, raw_value, canonical in (
        ("current", args.current_path, ws_real / "CURRENT.json"),
        ("board", args.board_path, ws_real / "BOARD.md"),
    ):
        if not raw_value:
            continue
        raw = Path(os.path.abspath(raw_value))
        mapped = ws_real / raw.relative_to(ws_abs) if _is_within(raw, ws_abs) else raw
        if not _is_within(mapped, ws_real):
            refusals.append(f"{label}_outside_workspace")
        elif mapped != canonical:
            refusals.append(f"{label}_alternate_path_refused")
        if _has_symlink_ancestor(mapped, ws_real):
            refusals.append(f"{label}_symlink_ancestor")

    current = ws_real / "CURRENT.json"
    board = ws_real / "BOARD.md"
    if current.is_symlink():
        refusals.append("current_symlink_ancestor")
    elif not current.is_file():
        refusals.append("current_missing")
    if board.is_symlink():
        refusals.append("board_symlink_ancestor")
    elif not board.is_file():
        refusals.append("board_missing")

    seat = args.expected_seat
    if current.is_file() and not current.is_symlink():
        try:
            cur = json.loads(current.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            refusals.append("current_corrupt")
            cur = None
        if isinstance(cur, dict):
            if str(cur.get("task_id") or "") != args.task_id:
                refusals.append("current_task_mismatch")
            if str(cur.get("state") or "") not in ACTIVE_CURRENT_STATES:
                refusals.append("current_state_invalid")
            if not str(cur.get("session_id") or ""):
                refusals.append("current_session_missing")
            claimed_by = str(cur.get("claimed_by") or "")
            if seat and claimed_by != seat:
                refusals.append("current_seat_mismatch")
            if args.expected_claim_id and str(cur.get("claim_id") or "") != args.expected_claim_id:
                refusals.append("current_claim_mismatch")
            if args.expected_session_id and str(cur.get("session_id") or "") != args.expected_session_id:
                refusals.append("current_session_mismatch")
            badge = cur.get("badge_claimed_by")
            if badge is not None and claimed_by and str(badge) != claimed_by:
                refusals.append("current_badge_mismatch")
            if not seat:
                seat = claimed_by
            identity["current_verified"] = True
            identity["current_state"] = str(cur.get("state") or "")
            identity["session_present"] = bool(str(cur.get("session_id") or ""))
        elif cur is not None:
            refusals.append("current_corrupt")

    if board.is_file() and not board.is_symlink() and not _board_row_matches(board, args.task_id, seat):
        refusals.append("board_identity_mismatch")
    elif board.is_file() and not board.is_symlink():
        identity["board_verified"] = True

    if args.stale_claim:
        refusals.append("stale_claim")
    if args.session_absent:
        refusals.append("current_session_missing")
    if args.evidence_referenced or args.evidence_reference:
        refusals.append("evidence_reference_present")
    return identity


def scan_scratch_root(
    scratch_root: Path,
    *,
    registered_names: set[str] | None = None,
    active_names: set[str] | None = None,
    protected_paths: list[str] | None = None,
    evidence_references: list[str] | None = None,
    max_entries: int = DEFAULT_MAX_ENTRIES,
    max_depth: int = DEFAULT_MAX_DEPTH,
) -> dict[str, Any]:
    """Bounded lstat-only traversal; never reads file contents or follows links."""
    refusals: list[str] = []
    unknowns: list[dict[str, str]] = []
    reported = _empty_reported()
    reg = registered_names or set()
    active = active_names or set()

    for raw in protected_paths or []:
        if not isinstance(raw, str) or not raw.strip():
            refusals.append("invalid_protected_path")
            continue
        p = Path(raw)
        meta = _stat_meta(p)
        reported["protected"].append({"path": raw, "exists": meta is not None, "size": (meta or {}).get("size", 0)})
        if meta is not None and meta["is_symlink"]:
            refusals.append("protected_path_symlink")
    for raw in evidence_references or []:
        if not isinstance(raw, str) or not raw.strip():
            refusals.append("invalid_evidence_reference")
            continue
        p = Path(raw)
        meta = _stat_meta(p)
        reported["evidence_referenced"].append({"path": raw, "exists": meta is not None, "size": (meta or {}).get("size", 0)})

    total_bytes = 0
    total_blocks_512 = 0
    total_files = 0
    total_dirs = 0
    total_symlinks = 0
    total_hardlinks = 0
    entries_seen = 0
    max_depth_reached = 0
    truncated = False

    if not scratch_root.exists() and not scratch_root.is_symlink():
        refusals.append("scratch_missing")
        return {"safe_inventory": False, "refusal_reasons": refusals, "unknowns": unknowns,
                "inventory": _empty_inventory(), "reported": reported}
    if scratch_root.is_symlink():
        refusals.append("scratch_root_symlink")
        return {"safe_inventory": False, "refusal_reasons": refusals, "unknowns": unknowns,
                "inventory": {**_empty_inventory(), "total_symlinks": 1, "entries_seen": 1}, "reported": reported}
    if not scratch_root.is_dir():
        refusals.append("scratch_not_directory")
        return {"safe_inventory": False, "refusal_reasons": refusals, "unknowns": unknowns,
                "inventory": _empty_inventory(), "reported": reported}
    try:
        root_dev = int(os.lstat(scratch_root).st_dev)
    except OSError:
        refusals.append("scratch_unreadable")
        return {"safe_inventory": False, "refusal_reasons": refusals, "unknowns": unknowns,
                "inventory": _empty_inventory(), "reported": reported}

    stack: list[tuple[Path, int]] = [(scratch_root, 0)]
    while stack:
        current_dir, depth = stack.pop()
        if depth > max_depth_reached:
            max_depth_reached = depth
        if depth > max_depth:
            truncated = True
            refusals.append("inventory_depth_truncated")
            continue
        try:
            with os.scandir(current_dir) as it:
                for entry in it:
                    entries_seen += 1
                    if entries_seen > max_entries:
                        truncated = True
                        refusals.append("inventory_entries_truncated")
                        stack.clear()
                        break
                    ep = Path(entry.path)
                    rel = str(ep.relative_to(scratch_root))
                    top_name = ep.relative_to(scratch_root).parts[0]
                    if depth == 0:
                        if top_name in active:
                            unknowns.append({"path": rel, "reason": "active_output"})
                            reported["active"].append(rel)
                            refusals.append("active_output_present")
                        elif reg and top_name not in reg:
                            unknowns.append({"path": rel, "reason": "unregistered_output"})
                            reported["unregistered"].append(rel)
                            refusals.append("unregistered_output_present")
                    try:
                        st = os.lstat(ep)
                    except OSError:
                        refusals.append("entry_unreadable")
                        unknowns.append({"path": rel, "reason": "unreadable"})
                        reported["unknown"].append(rel)
                        continue
                    if int(st.st_dev) != root_dev:
                        refusals.append("cross_device_entry")
                        unknowns.append({"path": rel, "reason": "cross_device"})
                        reported["unknown"].append(rel)
                        continue
                    if entry.is_symlink():
                        total_symlinks += 1
                        refusals.append("symlink_in_scratch")
                        reported["unknown"].append(rel)
                        continue
                    if entry.is_dir(follow_symlinks=False):
                        total_dirs += 1
                        stack.append((ep, depth + 1))
                    elif entry.is_file(follow_symlinks=False):
                        total_files += 1
                        total_bytes += int(st.st_size)
                        total_blocks_512 += int(getattr(st, "st_blocks", 0))
                        if int(st.st_nlink) > 1:
                            total_hardlinks += 1
                            refusals.append("hardlink_in_scratch")
                            reported["unknown"].append(rel)
        except OSError:
            refusals.append("dir_unreadable")

    safe_inventory = not any(
        r in {
            "inventory_depth_truncated",
            "inventory_entries_truncated",
            "dir_unreadable",
            "entry_unreadable",
            "symlink_in_scratch",
            "hardlink_in_scratch",
            "cross_device_entry",
        }
        for r in refusals
    )
    return {
        "safe_inventory": safe_inventory,
        "refusal_reasons": sorted(set(refusals)),
        "unknowns": unknowns,
        "inventory": {
            "total_bytes": total_bytes,
            "total_blocks_512": total_blocks_512,
            "total_files": total_files,
            "total_dirs": total_dirs,
            "total_symlinks": total_symlinks,
            "total_hardlinks": total_hardlinks,
            "entries_seen": entries_seen,
            "max_depth_reached": max_depth_reached,
            "truncated": truncated,
        },
        "reported": reported,
    }


def _own_scratch(scratch_root: Path, ws_real: Path, task_id: str) -> bool:
    """Declared scratch must be the task's own scratch root or a subtree of it."""
    if not _is_within(scratch_root, ws_real) or scratch_root == ws_real:
        return False
    rel = scratch_root.relative_to(ws_real)
    if not rel.parts:
        return False
    head = rel.parts[0]
    if head == "scratch":
        return True
    return head == task_id and bool(SAFE_ID_RE.match(task_id))


def build_preview_report(args: argparse.Namespace) -> dict[str, Any]:
    refusals: list[str] = ["no_independent_authority"]

    ws_abs = Path(os.path.abspath(args.workspace_root))
    ws_real = Path(os.path.realpath(args.workspace_root))
    scratch_raw = Path(os.path.abspath(args.scratch_root))
    if _is_within(scratch_raw, ws_abs):
        scratch_root = ws_real / scratch_raw.relative_to(ws_abs)
    else:
        scratch_root = scratch_raw

    if not ws_real.is_dir():
        refusals.append("workspace_missing")
    # A symlinked workspace root or declared scratch path is a spoofed boundary;
    # detect it before realpath() collapses those components.
    if os.path.islink(ws_abs):
        refusals.append("workspace_symlink_ancestor")
    if _has_symlink_in_declared_path(scratch_raw, ws_abs):
        refusals.append("scratch_symlink_ancestor")
    if not _is_within(scratch_root, ws_real):
        refusals.append("scratch_outside_workspace")
    if _has_symlink_ancestor(scratch_root, ws_real):
        refusals.append("scratch_symlink_ancestor")
    if not _own_scratch(scratch_root, ws_real, args.task_id):
        refusals.append("scratch_not_own_root")

    identity = check_identity_inputs(args, ws_real, ws_abs, refusals)
    protected_paths = [str(Path(os.path.abspath(p))) for p in (args.protected_path or [])]
    evidence_references = [str(Path(os.path.abspath(p))) for p in (args.evidence_reference or [])]

    blocked = any(
        r in {
            "workspace_missing", "workspace_symlink_ancestor", "scratch_outside_workspace",
            "scratch_symlink_ancestor", "scratch_not_own_root",
        }
        for r in refusals
    )
    metadata_before: dict[str, Any] = {}
    metadata_after: dict[str, Any] = {}
    if blocked:
        scan = _empty_scan()
        scan["reported"] = {
            **_empty_reported(),
            "protected": [{"path": p, "exists": _stat_meta(Path(p)) is not None,
                           "size": (_stat_meta(Path(p)) or {}).get("size", 0)} for p in protected_paths],
            "evidence_referenced": [{"path": p, "exists": _stat_meta(Path(p)) is not None,
                                     "size": (_stat_meta(Path(p)) or {}).get("size", 0)} for p in evidence_references],
        }
    else:
        metadata_before = _snapshot_inputs(ws_real, scratch_root)
        scan = scan_scratch_root(
            scratch_root,
            registered_names=set(args.registered_name or []),
            active_names=set(args.active_name or []),
            protected_paths=protected_paths,
            evidence_references=evidence_references,
            max_entries=args.max_entries,
            max_depth=args.max_depth,
        )
        metadata_after = _snapshot_inputs(ws_real, scratch_root)
        if metadata_before != metadata_after:
            refusals.append("input_swap_detected")
            scan["refusal_reasons"] = sorted(set(scan["refusal_reasons"]) | {"scratch_root_swapped"})
            scan["safe_inventory"] = False

    all_refusals = sorted(set(refusals) | set(scan["refusal_reasons"]))
    return {
        "schema": SCHEMA_VERSION,
        "mode": "preview_read_only",
        "task_id": args.task_id,
        "workspace_root": str(ws_real),
        "scratch_root": str(scratch_root),
        "deleted_bytes": 0,
        "deleted_count": 0,
        "safe_inventory": bool(scan["safe_inventory"]),
        "cleanup_eligible": False,
        "inventory": scan["inventory"],
        "reported": scan["reported"],
        "protected_paths": protected_paths,
        "identity": identity,
        "unknowns": scan["unknowns"],
        "input_metadata": {"before": metadata_before, "after": metadata_after,
                           "stable": metadata_before == metadata_after},
        "refusal_reasons": all_refusals,
    }


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Standalone strictly read-only closeout inventory (no execution, no deletion)."
    )
    parser.add_argument("--task-id", required=True)
    parser.add_argument("--workspace-root", required=True)
    parser.add_argument("--scratch-root", required=True)
    parser.add_argument("--current-path")
    parser.add_argument("--board-path")
    parser.add_argument("--expected-seat")
    parser.add_argument("--expected-claim-id")
    parser.add_argument("--expected-session-id")
    parser.add_argument("--protected-path", action="append", default=[])
    parser.add_argument("--registered-name", action="append", default=[])
    parser.add_argument("--active-name", action="append", default=[])
    parser.add_argument("--evidence-reference", action="append", default=[])
    parser.add_argument("--stale-claim", action="store_true")
    parser.add_argument("--session-absent", action="store_true")
    parser.add_argument("--evidence-referenced", action="store_true")
    parser.add_argument("--max-entries", type=int, default=DEFAULT_MAX_ENTRIES)
    parser.add_argument("--max-depth", type=int, default=DEFAULT_MAX_DEPTH)
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    report = build_preview_report(args)
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
