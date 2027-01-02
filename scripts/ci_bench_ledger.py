#!/usr/bin/env python3
"""Raw CI benchmark ledger: evidence-only ingestion and validation.

Separates three evidence classes and never mixes them:
  paired_161                native macOS vs Linux Docker ARM64 paired trials
  local_noncomparable_160   single local Linux observations, explicitly non-comparable
  historical_529            historical CI audit / trigger context only

Fail-closed rules: unattributed or collapsed per-run overhead, coverage drift
between paired runs, duplicate records/runs/evidence, inconsistent fail status,
stale or missing artifact hashes, missing fields/log references, empty timing
arrays, and misclassified non-comparable or historical records.

This module is evidence analysis only. It never emits CI adoption, cleanup or
merge authority.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import statistics
import sys
from pathlib import Path

SCHEMA = "kos.ci_bench_ledger.record.v1"
RESULT_SCHEMA = "kos.ci_bench_ledger.result.v1"
TASK_FOR_CLASS = {
    "paired_161": "UK-CI-LINUX-BENCH-161",
    "local_noncomparable_160": "KOS-KIT-CI-LINUX-PORT-160",
    "historical_529": "UK-CI-LINUX-AUDIT-529",
}
PAIRED_PLATFORMS = ("native_macos_arm64", "linux_docker_arm64")
REQUIRED_COMMON = (
    "schema", "record_id", "task_id", "evidence_class", "run_id", "platform",
    "command", "exit_code", "status", "evidence_refs",
)
# Tokens that would indicate the ledger is claiming authority it does not have.
FORBIDDEN_OUTPUT_TOKENS = (
    "adoption", "adopt", "merge_authorized", "merge_approved", "approved_for_merge",
    "cleanup_authorized", "cleanup_approved", "eligible_for_cleanup",
    "authorizes_adoption", "ci_adoption", "grant_authority",
)


class LedgerError(Exception):
    """Raised only for programming errors, never for record validation."""


def _err(code: str, record_id, detail: str) -> dict:
    return {"code": code, "record_id": record_id, "detail": detail}


def _is_number(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _resolve_under(root: Path, rel: str) -> Path | None:
    """Resolve a record reference under root, refusing traversal escapes."""
    if not isinstance(rel, str) or not rel or os.path.isabs(rel):
        return None
    candidate = (root / rel).resolve()
    root_resolved = root.resolve()
    if candidate != root_resolved and root_resolved not in candidate.parents:
        return None
    return candidate


def _check_refs(rid, refs, root: Path, kind: str, errors: list) -> list[str]:
    """Validate one reference list; return evidence fingerprints."""
    if not isinstance(refs, list) or not refs:
        errors.append(_err("missing_log_ref" if kind == "log" else "missing_reference", rid,
                           f"{kind}_refs must be a non-empty list"))
        return []
    fingerprints = []
    for i, ref in enumerate(refs):
        if not isinstance(ref, dict) or "path" not in ref or "sha256" not in ref:
            errors.append(_err("missing_reference", rid, f"{kind}_refs[{i}] needs path and sha256"))
            continue
        path = _resolve_under(root, ref["path"])
        if path is None or not path.is_file():
            errors.append(_err("missing_reference", rid, f"{kind}_refs[{i}] missing: {ref['path']}"))
            continue
        actual = _sha256_file(path)
        if actual != ref["sha256"]:
            errors.append(_err("stale_hash", rid,
                               f"{kind}_refs[{i}] {ref['path']} recorded {ref['sha256'][:12]} actual {actual[:12]}"))
            continue
        fingerprints.append(actual)
    return fingerprints


def _check_timings(rid, timings, required_keys, errors: list) -> None:
    if not isinstance(timings, dict) or not timings:
        errors.append(_err("empty_timing", rid, "timings must be a non-empty object"))
        return
    for key in required_keys:
        values = timings.get(key)
        if not isinstance(values, list) or not values:
            errors.append(_err("empty_timing", rid, f"timings[{key}] is missing, null or empty"))
            return
    for key, values in timings.items():
        if not isinstance(values, list) or not values:
            errors.append(_err("empty_timing", rid, f"timings[{key}] empty"))
            return
        for v in values:
            if not _is_number(v) or v <= 0:
                errors.append(_err("empty_timing", rid, f"timings[{key}] has non-positive value {v!r}"))
                return


def _check_coverage(rid, coverage, errors: list, allow_zero: bool = False) -> None:
    if not isinstance(coverage, dict):
        errors.append(_err("missing_field", rid, "coverage missing"))
        return
    tc = coverage.get("test_count")
    names = coverage.get("test_names")
    scope = coverage.get("target_scope")
    valid_tc = isinstance(tc, int) and not isinstance(tc, bool) and (tc > 0 or (allow_zero and tc == 0))
    if not valid_tc:
        errors.append(_err("coverage_drift", rid, "coverage.test_count must be a positive integer"))
    if not isinstance(names, list) or not all(isinstance(n, str) and n for n in names):
        errors.append(_err("coverage_drift", rid, "coverage.test_names must be a string list"))
    elif isinstance(tc, int) and valid_tc and len(names) != tc:
        errors.append(_err("coverage_drift", rid, "coverage.test_names length differs from test_count"))
    if not isinstance(scope, str) or not scope:
        errors.append(_err("coverage_drift", rid, "coverage.target_scope must be a non-empty string"))


def validate_record(rec: dict, root: Path) -> tuple[list, list[str]]:
    """Return (errors, evidence fingerprints) for a single record."""
    errors: list = []
    if not isinstance(rec, dict):
        return [_err("malformed_record", None, "record is not an object")], []
    rid = rec.get("record_id")
    for field in REQUIRED_COMMON:
        if field not in rec or rec.get(field) in (None, ""):
            errors.append(_err("missing_field", rid, f"required field {field} missing"))
    if errors:
        return errors, []
    if rec.get("schema") != SCHEMA:
        errors.append(_err("malformed_record", rid, f"schema must be {SCHEMA}"))
    cls = rec.get("evidence_class")
    if cls not in TASK_FOR_CLASS:
        errors.append(_err("malformed_record", rid, f"unknown evidence_class {cls!r}"))
        return errors, []
    if rec.get("task_id") != TASK_FOR_CLASS[cls]:
        errors.append(_err("class_task_mismatch", rid,
                           f"{cls} requires task_id {TASK_FOR_CLASS[cls]}"))
    fingerprints = _check_refs(rid, rec.get("evidence_refs"), root, "evidence", errors)
    if "log_refs" in rec and rec["log_refs"]:
        fingerprints += _check_refs(rid, rec["log_refs"], root, "log", errors)

    if cls == "historical_529":
        # Historical context never carries timings and never joins timing series.
        if rec.get("timings") or rec.get("pair_id") or rec.get("evidence_class") == "paired_161":
            errors.append(_err("historical_merge_refused", rid,
                               "historical record must not carry timings or a pair_id"))
        if not rec.get("verdict") or not rec.get("hosted_readiness"):
            errors.append(_err("missing_field", rid, "historical record needs verdict and hosted_readiness"))
        return errors, fingerprints

    # Timing-bearing classes: 161 paired and 160 non-comparable.
    wall = rec.get("wall_seconds")
    if not _is_number(wall) or wall <= 0:
        errors.append(_err("empty_timing", rid, "wall_seconds must be a positive number"))
    overhead = rec.get("overhead_seconds")
    if not _is_number(overhead) or overhead < 0:
        errors.append(_err("overhead_unattributed", rid,
                           "overhead_seconds must be an explicit non-negative number"))
    elif _is_number(wall) and overhead >= wall:
        errors.append(_err("overhead_collapsed", rid,
                           f"overhead_seconds {overhead} >= wall_seconds {wall}"))
    _check_timings(rid, rec.get("timings"), ("warm",) if cls == "paired_161" else (), errors)
    _check_coverage(rid, rec.get("coverage"), errors, allow_zero=(rec.get("exit_code") != 0))
    if rec.get("status") not in ("pass", "fail"):
        errors.append(_err("status_inconsistent", rid, "status must be pass or fail"))
    else:
        ec = rec.get("exit_code")
        failed = ec != 0
        if failed != (rec["status"] == "fail"):
            errors.append(_err("status_inconsistent", rid,
                               f"exit_code {ec} inconsistent with status {rec['status']}"))
    if not (isinstance(rec.get("log_refs"), list) and rec["log_refs"]):
        errors.append(_err("missing_log_ref", rid, "log_refs must be a non-empty list"))

    if cls == "paired_161":
        if rec.get("platform") not in PAIRED_PLATFORMS:
            errors.append(_err("malformed_record", rid, f"paired platform {rec.get('platform')!r} invalid"))
        if not rec.get("pair_id"):
            errors.append(_err("missing_field", rid, "paired record needs pair_id"))
    else:
        if rec.get("comparability") != "non_comparable":
            errors.append(_err("non_comparable_misclassified", rid,
                               "160 record must declare comparability=non_comparable"))
        if rec.get("pair_id"):
            errors.append(_err("non_comparable_misclassified", rid,
                               "160 record must not claim a paired pair_id"))
    return errors, fingerprints


def _coverage_key(coverage: dict) -> tuple:
    return (coverage["test_count"], tuple(coverage["test_names"]), coverage["target_scope"])


def _median(values: list) -> float:
    return float(statistics.median(values))


def ingest(records: list, root: Path) -> dict:
    """Validate every record and produce the non-authorizing ledger document."""
    errors: list = []
    fingerprints: list[str] = []
    seen_record: set = set()
    seen_run: set = set()
    seen_evidence: set = set()

    for rec in records:
        rec_errors, rec_fps = validate_record(rec, root)
        errors.extend(rec_errors)
        rid = rec.get("record_id") if isinstance(rec, dict) else None
        if isinstance(rec, dict) and rid:
            if rid in seen_record:
                errors.append(_err("duplicate_record", rid, "record_id seen before"))
            seen_record.add(rid)
            run_key = (rec.get("task_id"), rec.get("run_id"))
            if all(run_key):
                if run_key in seen_run:
                    errors.append(_err("duplicate_run", rid, f"duplicate run {run_key}"))
                seen_run.add(run_key)
        if rec_fps and isinstance(rec, dict):
            payload = {k: rec.get(k) for k in (
                "task_id", "platform", "pair_id", "wall_seconds", "overhead_seconds",
                "timings", "coverage", "evidence_refs")}
            fp = hashlib.sha256(json.dumps(payload, sort_keys=True).encode("utf-8")).hexdigest()
            if fp in seen_evidence:
                errors.append(_err("duplicate_evidence", rid, "identical evidence record seen before"))
            seen_evidence.add(fp)
            fingerprints.extend(rec_fps)

    if errors:
        result = {
            "schema": RESULT_SCHEMA, "status": "REFUSED", "errors": errors,
            "error_codes": sorted({e["code"] for e in errors}),
            "non_authorizing": True, "authorization": "none",
            "buckets": {"paired_161": [], "local_noncomparable_160": [], "historical_529": []},
            "paired_statistics": None,
        }
        assert_non_authorizing(result)
        return result

    buckets = {"paired_161": [], "local_noncomparable_160": [], "historical_529": []}
    for rec in records:
        buckets[rec["evidence_class"]].append(rec)

    paired = buckets["paired_161"]
    by_pair: dict = {}
    for rec in paired:
        by_pair.setdefault(rec["pair_id"], {}).setdefault(rec["platform"], []).append(rec)

    pair_errors: list = []
    ratios_warm: list = []
    ratios_clean: list = []
    pair_rows: list = []
    excluded_pairs: list = []
    coverage_ref = None
    for pair_id in sorted(by_pair):
        sides = by_pair[pair_id]
        if set(sides) != set(PAIRED_PLATFORMS) or any(len(v) != 1 for v in sides.values()):
            pair_errors.append(_err("incomplete_pair", pair_id, "pair needs exactly one record per platform"))
            continue
        native = sides["native_macos_arm64"][0]
        linux = sides["linux_docker_arm64"][0]
        if _coverage_key(native["coverage"]) != _coverage_key(linux["coverage"]):
            pair_errors.append(_err("coverage_drift", pair_id, "native and linux coverage differ"))
            continue
        key = _coverage_key(native["coverage"])
        if coverage_ref is None:
            coverage_ref = key
        elif key != coverage_ref:
            pair_errors.append(_err("coverage_drift", pair_id, "pair coverage differs from earlier pairs"))
            continue
        if native["status"] != "pass" or linux["status"] != "pass":
            excluded_pairs.append({"pair_id": pair_id,
                                   "native_status": native["status"], "linux_status": linux["status"]})
            continue
        n_warm = native["timings"]["warm"][0]
        l_warm = linux["timings"]["warm"][0]
        row = {"pair_id": pair_id,
               "native_warm_seconds": n_warm, "linux_warm_seconds": l_warm,
               "warm_ratio_linux_over_native": round(l_warm / n_warm, 6)}
        ratios_warm.append(l_warm / n_warm)
        if "clean" in native["timings"] and "clean" in linux["timings"]:
            n_clean = native["timings"]["clean"][0]
            l_clean = linux["timings"]["clean"][0]
            row["native_clean_seconds"] = n_clean
            row["linux_clean_seconds"] = l_clean
            row["clean_ratio_linux_over_native"] = round(l_clean / n_clean, 6)
            ratios_clean.append(l_clean / n_clean)
        pair_rows.append(row)

    if pair_errors:
        result = {
            "schema": RESULT_SCHEMA, "status": "REFUSED", "errors": pair_errors,
            "error_codes": sorted({e["code"] for e in pair_errors}),
            "non_authorizing": True, "authorization": "none",
            "buckets": {"paired_161": [], "local_noncomparable_160": [], "historical_529": []},
            "paired_statistics": None,
        }
        assert_non_authorizing(result)
        return result

    paired_statistics = {
        "metric": "linux_over_native wall ratio, lower is faster on Linux",
        "paired_success_count": len(ratios_warm),
        "excluded_pairs": excluded_pairs,
        "per_pair": pair_rows,
        "median_warm_ratio_linux_over_native": round(_median(ratios_warm), 6) if ratios_warm else None,
        "median_clean_ratio_linux_over_native": round(_median(ratios_clean), 6) if ratios_clean else None,
        "coverage_reference": {
            "test_count": coverage_ref[0], "test_names": list(coverage_ref[1]),
            "target_scope": coverage_ref[2],
        } if coverage_ref else None,
        "failures_preserved": sorted(
            r["record_id"] for r in records if r.get("status") == "fail"),
        "failures_excluded_from_medians": True,
        "input_classes_used": ["paired_161"],
    }
    result = {
        "schema": RESULT_SCHEMA, "status": "VALIDATED", "errors": [], "error_codes": [],
        "non_authorizing": True, "authorization": "none",
        "record_count": len(records),
        "buckets": {
            "paired_161": sorted(r["record_id"] for r in buckets["paired_161"]),
            "local_noncomparable_160": sorted(r["record_id"] for r in buckets["local_noncomparable_160"]),
            "historical_529": sorted(r["record_id"] for r in buckets["historical_529"]),
        },
        "bucket_tags": {
            "paired_161": "comparable_pair_series",
            "local_noncomparable_160": "non_comparable_excluded_from_paired_stats",
            "historical_529": "historical_context_only_not_timing_series",
        },
        "paired_statistics": paired_statistics,
        "historical_context": [
            {"record_id": r["record_id"], "verdict": r.get("verdict"),
             "hosted_readiness": r.get("hosted_readiness")}
            for r in buckets["historical_529"]
        ],
        "evidence_fingerprints": sorted(set(fingerprints)),
        "flags": sorted(
            ({"record_id": r["record_id"], "flag": "overhead_estimated_from_report"}
             for r in records if r.get("overhead_measured") is False),
            key=lambda x: x["record_id"]),
    }
    assert_non_authorizing(result)
    return result


def assert_non_authorizing(document: dict) -> None:
    """Fail closed if any key or string value claims authority tokens."""
    def walk(node):
        if isinstance(node, dict):
            for k, v in node.items():
                yield str(k)
                yield from walk(v)
        elif isinstance(node, list):
            for item in node:
                yield from walk(item)
        elif isinstance(node, str):
            yield node

    for text in walk(document):
        lowered = text.lower()
        for token in FORBIDDEN_OUTPUT_TOKENS:
            if token in lowered:
                raise LedgerError(f"forbidden authority token {token!r} in ledger output: {text[:80]}")


def load_records(paths: list[Path]) -> tuple[list, list]:
    records, errors = [], []
    for path in paths:
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except OSError as exc:
            errors.append(_err("missing_reference", None, f"cannot read {path}: {exc}"))
            continue
        for lineno, line in enumerate(lines, 1):
            if not line.strip():
                continue
            try:
                rec = json.loads(line)
            except json.JSONDecodeError as exc:
                errors.append(_err("malformed_record", None, f"{path.name}:{lineno} {exc.msg}"))
                continue
            records.append(rec)
    return records, errors


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Validate and bucket raw CI benchmark records.")
    parser.add_argument("--records", nargs="+", required=True,
                        help="JSONL record files; all references resolve under --evidence-root")
    parser.add_argument("--evidence-root", required=True)
    parser.add_argument("--out", help="write result JSON here instead of stdout")
    args = parser.parse_args(argv)
    root = Path(args.evidence_root).expanduser().resolve()
    paths = [Path(p).expanduser() for p in args.records]
    records, load_errors = load_records(paths)
    if load_errors:
        result = {
            "schema": RESULT_SCHEMA, "status": "REFUSED", "errors": load_errors,
            "error_codes": sorted({e["code"] for e in load_errors}),
            "non_authorizing": True, "authorization": "none",
            "buckets": {"paired_161": [], "local_noncomparable_160": [], "historical_529": []},
            "paired_statistics": None,
        }
        assert_non_authorizing(result)
    else:
        result = ingest(records, root)
    text = json.dumps(result, indent=2, sort_keys=True) + "\n"
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
    else:
        sys.stdout.write(text)
    return 0 if result["status"] == "VALIDATED" else 2


if __name__ == "__main__":
    raise SystemExit(main())
