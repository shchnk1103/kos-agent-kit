#!/usr/bin/env python3
"""Three-level adaptive compile resource policy for kos-agent-kit.

Replaces fixed single-sample load rejection with a budgeted policy that uses
recent load trend (load1/load5/load15), CPU count, free disk space, active task
count, and requested job width.

Decisions:
  - admit:  normal build allowed under soft budget.
  - reduce: elevated or high-but-falling load; build proceeds with reduced -j
            and batch size.
  - pause:  machine is genuinely unsafe (disk below hard floor, or sustained
            severe overload). Hard-floor disk failures cannot be overridden.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
from pathlib import Path
from typing import Any

DECISION_ADMIT = "admit"
DECISION_REDUCE = "reduce"
DECISION_PAUSE = "pause"

DEFAULT_HARD_FLOOR_GIB = 16.0
DEFAULT_SOFT_DISK_GIB = 24.0
DEFAULT_MAX_ACTIVE_TASKS = 2


def _classify_trend(load1: float, load5: float, load15: float) -> str:
    """Classify recent load trend from 1m/5m/15m load averages."""
    baseline = max(load5, 0.01)
    if load1 < baseline * 0.90:
        return "falling"
    if load1 > baseline * 1.15 and load1 >= load15:
        return "rising"
    return "steady"


def evaluate_policy(
    *,
    load1: float,
    load5: float,
    load15: float,
    cpu_count: int,
    free_gib: float,
    active_tasks: int = 0,
    requested_j: int = 2,
    requested_batch_size: int = 1,
    hard_floor_gib: float = DEFAULT_HARD_FLOOR_GIB,
    soft_disk_gib: float = DEFAULT_SOFT_DISK_GIB,
    max_active_tasks: int = DEFAULT_MAX_ACTIVE_TASKS,
    allow_override: bool = False,
) -> dict[str, Any]:
    """Evaluate the three-level adaptive compile resource policy."""
    cpus = max(1, int(cpu_count))
    req_j = max(1, int(requested_j))
    req_batch = max(1, int(requested_batch_size))
    active = max(0, int(active_tasks))
    load1 = max(0.0, float(load1))
    load5 = max(0.0, float(load5))
    load15 = max(0.0, float(load15))
    free_gib = max(0.0, float(free_gib))
    hard_floor_gib = max(0.0, float(hard_floor_gib))
    soft_disk_gib = max(hard_floor_gib, float(soft_disk_gib))

    cpu_ratio = round(load1 / cpus, 3)
    trend = _classify_trend(load1, load5, load15)

    if free_gib < hard_floor_gib:
        disk_tier = "below_hard_floor"
    elif free_gib < soft_disk_gib:
        disk_tier = "soft_warning"
    else:
        disk_tier = "healthy"

    budget: dict[str, Any] = {
        "active_tasks": active,
        "cpu_count": cpus,
        "cpu_ratio": cpu_ratio,
        "free_gib": round(free_gib, 2),
        "hard_floor_gib": hard_floor_gib,
        "load1": round(load1, 2),
        "load5": round(load5, 2),
        "load15": round(load15, 2),
        "max_active_tasks": max_active_tasks,
        "disk_tier": disk_tier,
        "override_blocked": False,
        "soft_disk_gib": soft_disk_gib,
        "trend": trend,
    }

    # Hard floor: NEVER overridable.
    if free_gib < hard_floor_gib:
        budget["override_blocked"] = bool(allow_override)
        return {
            "budget": budget,
            "decision": DECISION_PAUSE,
            "reason": (
                f"free disk {free_gib:.2f} GiB is below hard floor "
                f"{hard_floor_gib:.2f} GiB (override forbidden)"
            ),
            "safe_to_proceed": False,
            "suggested_batch_size": 0,
            "suggested_j": 0,
        }

    # Sustained severe overload: pause unless explicitly falling.
    severe_threshold = cpus * 2.5
    if load1 >= severe_threshold and trend != "falling":
        return {
            "budget": budget,
            "decision": DECISION_PAUSE,
            "reason": (
                f"sustained overload: load1={load1:.2f} >= {severe_threshold:.2f} "
                f"(2.5x {cpus} CPUs) with trend={trend}"
            ),
            "safe_to_proceed": False,
            "suggested_batch_size": 0,
            "suggested_j": 0,
        }

    # Too many active tasks under elevated non-falling load.
    if active >= max_active_tasks and cpu_ratio >= 1.25 and trend != "falling":
        return {
            "budget": budget,
            "decision": DECISION_PAUSE,
            "reason": (
                f"active task limit reached ({active}/{max_active_tasks}) "
                f"under elevated load (ratio={cpu_ratio:.2f}, trend={trend})"
            ),
            "safe_to_proceed": False,
            "suggested_batch_size": 0,
            "suggested_j": 0,
        }

    # High-but-falling load or soft disk warning or elevated load: reduce parallelism.
    if (
        cpu_ratio >= 1.0
        or disk_tier == "soft_warning"
        or (active > 0 and cpu_ratio >= 0.75)
    ):
        suggested_j = 1 if cpu_ratio >= 1.5 or disk_tier == "soft_warning" else min(req_j, max(1, req_j // 2 if req_j > 2 else 1))
        suggested_batch = 1 if req_batch > 1 else req_batch
        if cpu_ratio >= 1.0 and trend == "falling":
            reason = (
                f"high-but-falling load (load1={load1:.2f}, load5={load5:.2f}, "
                f"ratio={cpu_ratio:.2f}); allowing bounded build with reduced -j={suggested_j}"
            )
        elif disk_tier == "soft_warning":
            reason = (
                f"free disk {free_gib:.2f} GiB is below soft budget "
                f"{soft_disk_gib:.2f} GiB; reducing -j={suggested_j}"
            )
        else:
            reason = (
                f"elevated load (ratio={cpu_ratio:.2f}, trend={trend}); "
                f"reducing -j={suggested_j}"
            )
        return {
            "budget": budget,
            "decision": DECISION_REDUCE,
            "reason": reason,
            "safe_to_proceed": True,
            "suggested_batch_size": suggested_batch,
            "suggested_j": suggested_j,
        }

    # Normal soft-budget admission.
    return {
        "budget": budget,
        "decision": DECISION_ADMIT,
        "reason": f"within soft budget (ratio={cpu_ratio:.2f}, trend={trend}, disk={disk_tier})",
        "safe_to_proceed": True,
        "suggested_batch_size": req_batch,
        "suggested_j": req_j,
    }


def sample_host(path: Path) -> dict[str, Any]:
    """Sample live host load, CPU count, and free disk space."""
    load1, load5, load15 = os.getloadavg()
    cpus = os.cpu_count() or 1
    free_gib = shutil.disk_usage(path).free / (1024 ** 3)
    return {
        "cpu_count": cpus,
        "free_gib": free_gib,
        "load1": load1,
        "load5": load5,
        "load15": load15,
    }


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Adaptive compile resource policy.")
    parser.add_argument("--path", default=".", help="Path used to sample free disk space.")
    parser.add_argument("--load1", type=float, default=None)
    parser.add_argument("--load5", type=float, default=None)
    parser.add_argument("--load15", type=float, default=None)
    parser.add_argument("--cpu-count", type=int, default=None)
    parser.add_argument("--free-gib", type=float, default=None)
    parser.add_argument("--active-tasks", type=int, default=0)
    parser.add_argument("--requested-j", type=int, default=2)
    parser.add_argument("--requested-batch-size", type=int, default=1)
    parser.add_argument("--hard-floor-gib", type=float, default=DEFAULT_HARD_FLOOR_GIB)
    parser.add_argument("--soft-disk-gib", type=float, default=DEFAULT_SOFT_DISK_GIB)
    parser.add_argument("--max-active-tasks", type=int, default=DEFAULT_MAX_ACTIVE_TASKS)
    parser.add_argument("--allow-override", action="store_true")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _build_parser().parse_args(argv)
    live = sample_host(Path(args.path))
    result = evaluate_policy(
        load1=live["load1"] if args.load1 is None else args.load1,
        load5=live["load5"] if args.load5 is None else args.load5,
        load15=live["load15"] if args.load15 is None else args.load15,
        cpu_count=live["cpu_count"] if args.cpu_count is None else args.cpu_count,
        free_gib=live["free_gib"] if args.free_gib is None else args.free_gib,
        active_tasks=args.active_tasks,
        requested_j=args.requested_j,
        requested_batch_size=args.requested_batch_size,
        hard_floor_gib=args.hard_floor_gib,
        soft_disk_gib=args.soft_disk_gib,
        max_active_tasks=args.max_active_tasks,
        allow_override=args.allow_override,
    )
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result["safe_to_proceed"] else 3


if __name__ == "__main__":
    raise SystemExit(main())
