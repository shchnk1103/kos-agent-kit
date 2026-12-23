#!/usr/bin/env python3
"""Sustained CI benchmark aggregation and fairness/gate evaluator (KOS-152).

Separates queue, restore, unpack, setup, compiler, total wall time, cache
hit/miss, archive transfer, bytes written, and runner load across multiple
baseline-nocas, cold, and warm runs on the same runner class.
"""

from __future__ import annotations

import argparse
import json
import statistics
import sys
from pathlib import Path
from typing import Any

MIN_HIT_RATE_PCT = 80.0
MIN_MEDIAN_SPEEDUP_PCT = 20.0
DEFAULT_MIN_RUNS_PER_MODE = 3


def _median_or_none(values: list[float | int | None]) -> float | None:
    clean = [float(v) for v in values if v is not None]
    if not clean:
        return None
    return round(float(statistics.median(clean)), 4)


def _pct_improvement(ref: float | None, cand: float | None) -> float | None:
    if ref is None or cand is None or ref <= 0.0:
        return None
    return round(((ref - cand) / ref) * 100.0, 2)


def _run_condition(run: dict[str, Any]) -> tuple[int | None, str | None, bool, bool]:
    suggested_j = run.get("suggested_j")
    decision = run.get("policy_decision")
    waited = bool(run.get("policy_waited", (run.get("policy_wait_s") or 0.0) > 0.0))
    initial = run.get("policy_initial_decision", decision)
    mode_changed = bool(run.get("policy_mode_changed", initial != decision))
    return (
        int(suggested_j) if suggested_j is not None else None,
        str(decision) if decision is not None else None,
        waited,
        mode_changed,
    )


def _select_fair_runs(
    runs: list[dict[str, Any]],
) -> tuple[dict[str, list[dict[str, Any]]], list[dict[str, Any]], dict[str, Any]]:
    """Filter runs to a fair comparable concurrency/policy cohort.

    Rules:
    - Normalize concurrency so baseline-nocas, cold, and warm share the same suggested_j.
    - Exclude runs where the policy waited or changed mode unless all required modes
      share that exact same condition.
    """
    by_mode: dict[str, list[dict[str, Any]]] = {"baseline-nocas": [], "cold": [], "warm": []}
    for r in runs:
        mode = r.get("mode")
        if mode in by_mode:
            by_mode[mode].append(r)

    # First preference: clean runs (not waited, not mode_changed, decision == "admit")
    # sharing the most common suggested_j across cold & warm (and baseline if present).
    clean_j_counts: dict[int, int] = {}
    for mode in ("cold", "warm", "baseline-nocas"):
        for r in by_mode[mode]:
            j, dec, waited, changed = _run_condition(r)
            if j is not None and not waited and not changed and dec == "admit":
                clean_j_counts[j] = clean_j_counts.get(j, 0) + 1

    target_cond: tuple[int | None, str | None, bool, bool] | None = None
    if clean_j_counts:
        # Prefer the j that maximizes min(cold_count, warm_count) among clean admit runs.
        def _score_j(j_val: int) -> tuple[int, int, int]:
            c_cnt = sum(1 for r in by_mode["cold"] if _run_condition(r) == (j_val, "admit", False, False))
            w_cnt = sum(1 for r in by_mode["warm"] if _run_condition(r) == (j_val, "admit", False, False))
            b_cnt = sum(1 for r in by_mode["baseline-nocas"] if _run_condition(r) == (j_val, "admit", False, False))
            return (min(c_cnt, w_cnt), min(c_cnt, w_cnt, b_cnt), clean_j_counts[j_val])

        best_j = max(clean_j_counts.keys(), key=_score_j)
        target_cond = (best_j, "admit", False, False)
    else:
        # Fallback: only allow non-clean condition if both cold and warm share it identically.
        cold_conds = {_run_condition(r) for r in by_mode["cold"]}
        warm_conds = {_run_condition(r) for r in by_mode["warm"]}
        shared = cold_conds & warm_conds
        if shared:
            target_cond = max(
                shared,
                key=lambda c: min(
                    sum(1 for r in by_mode["cold"] if _run_condition(r) == c),
                    sum(1 for r in by_mode["warm"] if _run_condition(r) == c),
                ),
            )

    comparable: dict[str, list[dict[str, Any]]] = {"baseline-nocas": [], "cold": [], "warm": []}
    excluded: list[dict[str, Any]] = []

    for mode in ("baseline-nocas", "cold", "warm"):
        for r in by_mode[mode]:
            cond = _run_condition(r)
            if target_cond is not None and cond == target_cond:
                comparable[mode].append(r)
            else:
                j, dec, waited, changed = cond
                reasons: list[str] = []
                if waited:
                    reasons.append(f"policy_waited({r.get('policy_wait_s', 0)}s)")
                if changed:
                    reasons.append(
                        f"policy_mode_changed({r.get('policy_initial_decision')}->{dec})"
                    )
                if target_cond is not None and j != target_cond[0]:
                    reasons.append(f"suggested_j_mismatch({j}!={target_cond[0]})")
                if target_cond is not None and dec != target_cond[1] and not changed:
                    reasons.append(f"policy_decision_mismatch({dec}!={target_cond[1]})")
                if not reasons:
                    reasons.append("no_shared_condition")
                excluded.append(
                    {
                        "mode": mode,
                        "job_name": r.get("job_name"),
                        "run_index": r.get("run_index"),
                        "suggested_j": j,
                        "policy_decision": dec,
                        "policy_initial_decision": r.get("policy_initial_decision"),
                        "policy_wait_s": r.get("policy_wait_s", 0.0),
                        "reasons": reasons,
                    }
                )

    cohort_info = {
        "target_suggested_j": target_cond[0] if target_cond else None,
        "target_policy_decision": target_cond[1] if target_cond else None,
        "target_policy_waited": target_cond[2] if target_cond else None,
        "target_policy_mode_changed": target_cond[3] if target_cond else None,
    }
    return comparable, excluded, cohort_info


def _mode_medians(runs: list[dict[str, Any]]) -> dict[str, Any]:
    timings = [r.get("timings_s") or {} for r in runs]
    cache = [r.get("cache") or {} for r in runs]
    b = [r.get("bytes") or {} for r in runs]
    gh = [r.get("github") or {} for r in runs]
    lb = [r.get("load_before") or {} for r in runs]
    la = [r.get("load_after") or {} for r in runs]

    benchmark_totals: list[float | None] = []
    for t, g in zip(timings, gh):
        st = t.get("script_total_s")
        rs = g.get("restore_s")
        if st is not None:
            benchmark_totals.append(round(float(st) + float(rs or 0.0), 4))
        else:
            benchmark_totals.append(None)

    return {
        "count": len(runs),
        "queue_s": _median_or_none([g.get("queue_s") for g in gh]),
        "restore_s": _median_or_none([g.get("restore_s") for g in gh]),
        "save_s": _median_or_none([g.get("save_s") for g in gh]),
        "unpack_verify_s": _median_or_none([t.get("unpack_verify_s") for t in timings]),
        "setup_s": _median_or_none([t.get("setup_s") for t in timings]),
        "compiler_s": _median_or_none([t.get("compiler_s") for t in timings]),
        "pack_s": _median_or_none([t.get("pack_s") for t in timings]),
        "script_total_s": _median_or_none([t.get("script_total_s") for t in timings]),
        "benchmark_total_s": _median_or_none(benchmark_totals),
        "job_wall_s": _median_or_none([g.get("job_wall_s") for g in gh]),
        "e2e_from_created_s": _median_or_none([g.get("e2e_from_created_s") for g in gh]),
        "hit_rate_pct": _median_or_none([c.get("hit_rate_pct") for c in cache]),
        "hits": _median_or_none([c.get("hits") for c in cache]),
        "misses": _median_or_none([c.get("misses") for c in cache]),
        "total_tasks": _median_or_none([c.get("total_tasks") for c in cache]),
        "archive_transfer_bytes": _median_or_none([x.get("archive_transfer_bytes") for x in b]),
        "cas_allocated_bytes": _median_or_none([x.get("cas_allocated_bytes") for x in b]),
        "dd_allocated_bytes": _median_or_none([x.get("dd_allocated_bytes") for x in b]),
        "load1_before": _median_or_none([x.get("load1") for x in lb]),
        "load1_after": _median_or_none([x.get("load1") for x in la]),
    }


def summarize_sustained_runs(
    runs: list[dict[str, Any]],
    *,
    min_runs_per_mode: int = DEFAULT_MIN_RUNS_PER_MODE,
) -> dict[str, Any]:
    """Summarize sustained CI runs and evaluate hit-rate and median speedup gates."""
    comparable, excluded, cohort_info = _select_fair_runs(runs)
    medians = {mode: _mode_medians(comparable[mode]) for mode in ("baseline-nocas", "cold", "warm")}

    b_med = medians["baseline-nocas"]
    c_med = medians["cold"]
    w_med = medians["warm"]

    speedups = {
        "warm_vs_baseline_compiler_pct": _pct_improvement(b_med["compiler_s"], w_med["compiler_s"]),
        "warm_vs_baseline_script_total_pct": _pct_improvement(b_med["script_total_s"], w_med["script_total_s"]),
        "warm_vs_baseline_benchmark_total_pct": _pct_improvement(
            b_med["benchmark_total_s"], w_med["benchmark_total_s"]
        ),
        "warm_vs_baseline_job_wall_pct": _pct_improvement(b_med["job_wall_s"], w_med["job_wall_s"]),
        "warm_vs_cold_compiler_pct": _pct_improvement(c_med["compiler_s"], w_med["compiler_s"]),
        "warm_vs_cold_script_total_pct": _pct_improvement(c_med["script_total_s"], w_med["script_total_s"]),
        "warm_vs_cold_benchmark_total_pct": _pct_improvement(
            c_med["benchmark_total_s"], w_med["benchmark_total_s"]
        ),
        "warm_vs_cold_job_wall_pct": _pct_improvement(c_med["job_wall_s"], w_med["job_wall_s"]),
    }

    sufficient_samples = (
        len(comparable["cold"]) >= min_runs_per_mode
        and len(comparable["warm"]) >= min_runs_per_mode
    )
    warm_hit_rate = w_med["hit_rate_pct"]
    gate_hit_rate = warm_hit_rate is not None and warm_hit_rate >= MIN_HIT_RATE_PCT

    # Primary total build metric: benchmark_total_s (restore + setup + unpack + compiler + pack)
    # compared against baseline-nocas (or cold if baseline-nocas not present).
    primary_total_speedup = (
        speedups["warm_vs_baseline_benchmark_total_pct"]
        if speedups["warm_vs_baseline_benchmark_total_pct"] is not None
        else speedups["warm_vs_cold_benchmark_total_pct"]
    )
    gate_speedup = (
        primary_total_speedup is not None
        and primary_total_speedup >= MIN_MEDIAN_SPEEDUP_PCT
    )

    return {
        "schema": "kos-ci-sustained-summary-152-v1",
        "min_runs_per_mode": min_runs_per_mode,
        "cohort": cohort_info,
        "comparable_counts": {m: len(comparable[m]) for m in ("baseline-nocas", "cold", "warm")},
        "excluded_count": len(excluded),
        "excluded_runs": excluded,
        "medians": medians,
        "speedups_pct": speedups,
        "gates": {
            "sufficient_samples": sufficient_samples,
            "hit_rate_ge_80_pct": gate_hit_rate,
            "median_total_speedup_ge_20_pct": gate_speedup,
            "primary_total_speedup_pct": primary_total_speedup,
            "ci_speedup_proven": bool(sufficient_samples and gate_hit_rate and gate_speedup),
        },
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="kos_ci_sustained_summary.py")
    parser.add_argument("--input", nargs="+", required=True, help="Result JSON file(s)")
    parser.add_argument("--min-runs", type=int, default=DEFAULT_MIN_RUNS_PER_MODE)
    parser.add_argument("--out", help="Optional output JSON path")
    args = parser.parse_args(argv)

    runs: list[dict[str, Any]] = []
    for p in args.input:
        data = json.loads(Path(p).read_text(encoding="utf-8"))
        if isinstance(data, list):
            runs.extend(data)
        else:
            runs.append(data)

    summary = summarize_sustained_runs(runs, min_runs_per_mode=args.min_runs)
    text = json.dumps(summary, indent=2, sort_keys=True) + "\n"
    if args.out:
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(text, encoding="utf-8")
    sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
