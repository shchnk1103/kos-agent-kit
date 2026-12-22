#!/usr/bin/env python3
"""Pre-dispatch gate for a KOS dispatch block (CLEANUP-STAGE-4).

Before a block is generated three facts must hold; if any one is missing the
block must not be emitted, and the reason is printed:

  1. a free seat exists in the target department (same matching rule as
     ``kos_board.py claim``: an idle roster member whose role matches);
  2. the task is not claimed already (the board row or CURRENT.json);
  3. the task has no terminal report yet (a report whose first line is a
     terminal status word under ``<task-dir>/reports/*.md``).

Usage:
    kos_dispatch_preflight.py --task-id ID --role ROLE [--task-dir DIR] [--work-dir DIR] [--json]

Exit codes: 0 = allowed, 1 = REFUSED (one or more reasons), 2 = usage/I-O error.
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import sys
from types import SimpleNamespace

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import kos_board  # noqa: E402

# A terminal status word on the first line of a report.  WAITING_CI is
# deliberately not terminal here: the task is still in flight.
TERMINAL_WORDS = ("DONE", "PASS", "FAIL", "STOPPED", "BLOCKED", "PARTIAL",
                  "CHANGES_REQUESTED")


def _active_rows(work_dir: str) -> dict:
    roles_dir = kos_board.roles_dir_for(work_dir)
    return kos_board.board_load(roles_dir)


def _free_seats(work_dir: str, role: str) -> list[str]:
    """Idle roster members whose role matches the requested role (claim rule)."""
    raw_role = (role or "").strip()
    target_role = kos_board.ROLE_ALIASES.get(raw_role.lower(), raw_role)
    target_kw = target_role.lower()
    rows = _active_rows(work_dir)
    q_owners = kos_board._queue_owners(work_dir)
    free = []
    for name, member_role in kos_board.load_roster(work_dir).roles.items():
        if name.lower() == "jack":
            continue
        row = rows.get(name, [name, "空闲", "", "", ""])
        state = row[1] if len(row) > 1 else "空闲"
        if state in ("工作中", "已预占") or name.lower() in q_owners:
            continue
        if target_kw == member_role.lower() or (
                raw_role.lower() not in kos_board.ROLE_ALIASES and target_kw in member_role.lower()):
            free.append(name)
    return free


def _board_claims_task(work_dir: str, task_id: str) -> list[str]:
    owners = []
    for name, row in _active_rows(work_dir).items():
        if len(row) > 2 and row[1] == "工作中" and row[2] == task_id:
            owners.append(name)
    return owners


def _terminal_reports(task_dir: str) -> list[str]:
    hits = []
    for path in sorted(glob.glob(os.path.join(task_dir, "reports", "*.md"))):
        try:
            with open(path, encoding="utf-8", errors="replace") as fh:
                first = fh.readline().strip().split()
        except OSError:
            continue
        if first and first[0] in TERMINAL_WORDS:
            hits.append(os.path.basename(path))
    return hits


def preflight(task_id: str, role: str, task_dir: str | None = None,
              work_dir: str | None = None) -> dict:
    """Return {'ok': bool, 'reasons': [str], 'checks': {...}}."""
    args = SimpleNamespace(work_dir=work_dir)
    state_root = kos_board.resolve_work_dir(args)
    reasons: list[str] = []
    checks: dict = {"work_dir": state_root, "task_id": task_id, "role": role}

    if not os.path.isdir(state_root):
        return {"ok": False, "reasons": ["state dir missing: %s" % state_root], "checks": checks}

    free = _free_seats(state_root, role)
    checks["free_seats"] = free
    if not free:
        reasons.append("no free seat for role %r in %s" % (role, state_root))

    board_owners = _board_claims_task(state_root, task_id)
    checks["board_claimants"] = board_owners
    if board_owners:
        reasons.append("task %s is already claimed on the board by %s"
                       % (task_id, ", ".join(board_owners)))

    if task_dir:
        current_path = os.path.join(task_dir, "CURRENT.json")
        if os.path.isfile(current_path):
            try:
                with open(current_path, encoding="utf-8") as fh:
                    current = json.load(fh)
            except (OSError, ValueError) as exc:
                reasons.append("CURRENT.json unreadable: %s" % exc)
                current = {}
            if isinstance(current, dict):
                state = current.get("state")
                checks["current_state"] = state
                if state == "CLAIMED":
                    reasons.append("CURRENT state is CLAIMED (claimed_by=%s)"
                                   % current.get("claimed_by"))
                elif state in ("COMPLETED", "UPGRADED_TO_PM"):
                    reasons.append("CURRENT state is %s (already finished)" % state)
        reports = _terminal_reports(task_dir)
        checks["terminal_reports"] = reports
        if reports:
            reasons.append("terminal report already exists: %s" % ", ".join(reports))

    return {"ok": not reasons, "reasons": reasons, "checks": checks}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Pre-dispatch gate for a KOS dispatch block.")
    parser.add_argument("--task-id", required=True)
    parser.add_argument("--role", required=True)
    parser.add_argument("--task-dir", default=None)
    parser.add_argument("--work-dir", default=None)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    try:
        report = preflight(args.task_id, args.role, args.task_dir, args.work_dir)
    except OSError as exc:
        print("ERROR: %s" % exc, file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        if report["ok"]:
            print("PREFLIGHT OK: task %s role %s (free seats: %s)"
                  % (args.task_id, args.role, ", ".join(report["checks"].get("free_seats", []))))
        else:
            for reason in report["reasons"]:
                print("REFUSED: %s" % reason, file=sys.stderr)
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
