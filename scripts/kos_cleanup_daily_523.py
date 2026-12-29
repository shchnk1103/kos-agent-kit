#!/usr/bin/env python3
"""KOS-KIT-CLEANUP-TRIAL-523 daily entry point: 517 preview -> terminal check -> preview -> optional move.

One command, no workspace scan, no glob, no broad ``--execute`` and no ``--force``.
Default invocation with ``KOS_ENABLE_NEW_TASK_AUTO_CLEANUP`` unset/``0`` is a pure
read-only preview (``moved_count=0``); only the exact value ``"1"`` enables the
single reversible move performed by ``kos_cleanup_trash.py``.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any

_SCRIPTS_DIR = str(Path(__file__).resolve().parent)
if _SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, _SCRIPTS_DIR)

import kos_cleanup_trash  # noqa: E402

RECEIPT_SCHEMA = "kos.cleanup_receipt.v1"
PREVIEW_SCRIPT = str(Path(__file__).resolve().parent / "kos_close_preview.py")


def _run_read_only_preview(
    *,
    ws_real: Path,
    task_id: str,
    current: dict[str, Any] | None,
    environment: dict[str, str],
) -> dict[str, Any]:
    """Consume the 517/514-r2 read-only preview JSON. Its exit code is never read."""
    argv = [
        sys.executable, "-B", PREVIEW_SCRIPT,
        "--task-id", task_id,
        "--workspace-root", str(ws_real),
        "--scratch-root", str(ws_real / "scratch"),
    ]
    if isinstance(current, dict):
        if current.get("claimed_by"):
            argv += ["--expected-seat", str(current["claimed_by"])]
        if current.get("claim_id"):
            argv += ["--expected-claim-id", str(current["claim_id"])]
        if current.get("session_id"):
            argv += ["--expected-session-id", str(current["session_id"])]
    try:
        proc = subprocess.run(argv, env=environment, capture_output=True, text=True)
        data = json.loads(proc.stdout)
    except (OSError, json.JSONDecodeError, ValueError):
        return {"error": "read_only_preview_unreadable"}
    if not isinstance(data, dict):
        return {"error": "read_only_preview_unreadable"}
    return {
        "schema": data.get("schema"),
        "safe_inventory": data.get("safe_inventory"),
        "cleanup_eligible": data.get("cleanup_eligible"),
        "refusal_reasons": data.get("refusal_reasons"),
        "inventory": data.get("inventory"),
        "unknowns": data.get("unknowns"),
        "deleted_count": data.get("deleted_count"),
        "deleted_bytes": data.get("deleted_bytes"),
    }


def _find_registered_entry(trash_root: Path, task_id: str) -> tuple[str | None, str]:
    ok, code, wl = kos_cleanup_trash._read_whitelist(trash_root)
    if not ok or wl is None:
        return None, code
    candidates = [
        e for e in wl.get("entries", [])
        if isinstance(e, dict) and e.get("task_id") == task_id and e.get("state") == "registered"
    ]
    if not candidates:
        return None, "whitelist_entry_missing"
    return str(candidates[0].get("entry_id")), "ok"


def run_daily(
    *,
    project_root: Path,
    task_id: str,
    allow_test_same_uid: bool = False,
    environment: dict[str, str] | None = None,
) -> tuple[int, dict[str, Any]]:
    env = os.environ if environment is None else environment
    ws = Path(os.path.realpath(str(project_root)))
    flag_on = kos_cleanup_trash.kos_authority.is_auto_cleanup_flag_enabled(env)
    receipt: dict[str, Any] = {
        "schema": RECEIPT_SCHEMA,
        "task_id": task_id,
        "entry_id": None,
        "mode": "move" if flag_on else "preview_only",
        "flag_enabled": bool(flag_on),
        "status": "refused",
        "refusal_code": None,
        "moved_count": 0,
        "moved_bytes": 0,
        "restore_command": None,
        "audit_line": None,
        "read_only_preview": None,
        "trash_preview": None,
    }

    current: dict[str, Any] | None = None
    cur_path = ws / "CURRENT.json"
    try:
        raw = json.loads(cur_path.read_text(encoding="utf-8"))
        if isinstance(raw, dict):
            current = raw
    except (OSError, json.JSONDecodeError):
        current = None

    # Step 1: consume the read-only 517/514-r2 preview JSON (exit code ignored).
    ro = _run_read_only_preview(ws_real=ws, task_id=task_id, current=current, environment=env)
    receipt["read_only_preview"] = ro

    def _finish(code: str | None, status: str, rc: int) -> tuple[int, dict[str, Any]]:
        receipt["refusal_code"] = code
        receipt["status"] = status
        return rc, receipt

    if ro.get("error"):
        rc = 2 if flag_on else 0
        return _finish("dry_run_unknowns" if flag_on else None, "refused" if flag_on else "preview_only", rc)

    # Step 2: garbage reads from CURRENT.json + authority record happen inside the
    # preview gates below; here only locate the single registered entry.
    trash_root = kos_cleanup_trash._resolve_trash_root(env)
    entry_id, entry_code = _find_registered_entry(trash_root, task_id)
    if entry_id is None:
        receipt["trash_preview"] = {"would_move": False, "refusal_reasons": [entry_code]}
        if not flag_on:
            return _finish(entry_code, "preview_only", 0)
        return _finish(entry_code, "refused", 2)
    receipt["entry_id"] = entry_id

    # Step 3: preview with --dry-run semantics (zero mutations beyond audit).
    preview = kos_cleanup_trash.preview_entry(
        entry_id=entry_id,
        workspace_root=ws,
        current_path=cur_path,
        environment=env,
        allow_test_same_uid=allow_test_same_uid,
        persist_state=flag_on,
    )
    receipt["trash_preview"] = {
        "would_move": preview.get("would_move"),
        "refusal_reasons": preview.get("refusal_reasons"),
        "unknowns": preview.get("unknowns"),
        "preview_sha256": preview.get("preview_sha256"),
        "restore_command": preview.get("restore_command"),
    }
    receipt["restore_command"] = preview.get("restore_command")

    if not flag_on:
        # Default OFF: pure preview. Never moves.
        return _finish(preview.get("refusal_code"), "preview_only", 0)

    if not preview.get("would_move"):
        return _finish(preview.get("refusal_code") or "dry_run_unknowns", "refused", 2)

    # Step 4: only if flag ON, all gates pass and task_terminal=true -> one move.
    moved = kos_cleanup_trash.move_entry(
        entry_id=entry_id,
        workspace_root=ws,
        current_path=cur_path,
        from_preview=preview.get("preview_sha256"),
        environment=env,
        allow_test_same_uid=allow_test_same_uid,
    )
    receipt["moved_count"] = int(moved.get("moved_count", 0))
    receipt["moved_bytes"] = int(moved.get("moved_bytes", 0))
    receipt["audit_line"] = moved.get("audit_line")
    receipt["restore_command"] = moved.get("restore_command") or receipt["restore_command"]
    if moved.get("ok"):
        return _finish(None, "moved", 0)
    return _finish(moved.get("refusal_code") or "move_refused", str(moved.get("status") or "refused"), int(moved.get("exit_code", 2)))


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="523 daily entry: read-only preview, optional reversible move")
    p.add_argument("--project-root", required=True)
    p.add_argument("--task-id", required=True)
    return p


def main(argv: list[str] | None = None, *, allow_test_same_uid: bool = False) -> int:
    """CLI entry. ``allow_test_same_uid`` is keyword-only and test-only."""
    args = build_parser().parse_args(argv)
    rc, receipt = run_daily(
        project_root=Path(args.project_root),
        task_id=args.task_id,
        allow_test_same_uid=allow_test_same_uid,
    )
    sys.stdout.write(json.dumps(receipt, indent=2, sort_keys=True, ensure_ascii=False) + "\n")
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
