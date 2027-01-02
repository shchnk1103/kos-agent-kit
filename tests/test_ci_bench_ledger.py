#!/usr/bin/env python3
"""Tests for the raw CI benchmark ledger.

When KOS_CI_LEDGER_EVIDENCE points at the frozen 163 evidence tree, records are
built from the real frozen 161/160/529 files (copied byte-identically into a
temp dir so the run is read-only). Otherwise an embedded copy of the same
values is used, so the suite still runs inside an unpacked kit.
"""
from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
# Kit layout: tests/ -> sibling scripts/; scratch layout: same dir.
for _cand in (HERE, HERE.parent / "scripts"):
    if (_cand / "ci_bench_ledger.py").is_file():
        if str(_cand) not in sys.path:
            sys.path.insert(0, str(_cand))
        break

import ci_bench_ledger as L  # noqa: E402

FROZEN_ENV = os.environ.get("KOS_CI_LEDGER_EVIDENCE")

EMBEDDED_161_TRIALS = [
    {"platform": "native", "i": 1, "clean": 10.691924791783094, "warm": 1.2251147499773651,
     "noop": 0.007550624897703528, "normal": 1.1935812081210315, "validation": 0.5185500828083605,
     "skip": 0.8457747909706086, "validated": 1.364324873778969},
    {"platform": "linux", "i": 1, "clean": 6.349655791884288, "warm": 1.6477379591669887,
     "noop": 0.19467887515202165, "normal": 1.0042050830088556, "validation": 0.3792692089919001,
     "skip": 0.6973251251038164, "validated": 1.0765943340957165},
    {"platform": "linux", "i": 2, "clean": 6.109448542119935, "warm": 0.9787494170013815,
     "noop": 0.1791429161094129, "validation": 0.3767054998315871, "skip": 0.8074727079365402,
     "normal": 1.0028923330828547, "validated": 1.1841782077681273},
    {"platform": "native", "i": 2, "clean": 10.456526957917958, "warm": 1.3705617091618478,
     "noop": 0.006208415841683745, "validation": 0.5304370829835534, "skip": 0.826082665938884,
     "normal": 1.3257292918860912, "validated": 1.3565197489224374},
    {"platform": "native", "i": 3, "clean": 10.522943292045966, "warm": 1.3640114581212401,
     "noop": 0.006138416938483715, "normal": 1.191439290996641, "validation": 0.5135141250211746,
     "skip": 0.8423102910164744, "validated": 1.355824416037649},
    {"platform": "linux", "i": 3, "clean": 6.228176208911464, "warm": 1.0791300409473479,
     "noop": 0.5108687088359147, "normal": 1.0066885000560433, "validation": 0.36757987504824996,
     "skip": 0.9003985829185694, "validated": 1.2679784579668194},
]
EMBEDDED_160 = {
    "subset": {
        "subset-build-cold": {"exit_code": 0, "wall_seconds": 6.992},
        "subset-build-warm": {"exit_code": 0, "wall_seconds": 1.321},
        "subset-test-cold": {"exit_code": 0, "wall_seconds": 7.068},
        "subset-test-warm": {"exit_code": 0, "wall_seconds": 1.456},
    },
    "smoke": {
        "smoke-failing": {"exit_code": 1, "wall_seconds": 6.689},
        "smoke-passing": {"exit_code": 0, "wall_seconds": 1.892},
    },
    "full_package": {
        "full-build-cold": {"exit_code": 1, "wall_seconds": 6.046},
        "full-build-retry": {"exit_code": 1, "wall_seconds": 4.447},
        "full-test-cold": {"exit_code": 1, "wall_seconds": 6.136},
        "full-test-retry": {"exit_code": 1, "wall_seconds": 4.221},
    },
}
FOUR = [
    "DeleteScrubPlayheadTests.testLedgerCapBoundsTargetUnits",
    "DeleteScrubPlayheadTests.testLeftwardDisplacementMapsToUnitsNotSpeed",
    "DeleteScrubPlayheadTests.testLockRequiresTenPoints",
    "T9PathViewportTests.testVisibilityAndReset",
]
SCOPE = "KeyboardCore subset: DeleteScrubPlayhead.swift + T9PathViewport.swift (4 tests)"


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _ref(root: Path, rel: str) -> dict:
    return {"path": rel, "sha256": _sha(root / rel), "bytes": (root / rel).stat().st_size}


def make_evidence(tmp: Path) -> Path:
    """Create a read-only-style evidence root either from frozen files or embedded data."""
    root = tmp / "evidence"
    files = ["161/summary.json", "161/mock-r1.md", "160/summary.json", "160/mock-r2.md",
             "529/summary.json", "529/audit-r1.md", "529/mock-r2.md"]
    if FROZEN_ENV:
        for rel in files:
            src = Path(FROZEN_ENV) / rel
            dst = root / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes(src.read_bytes())
        return root
    (root / "161").mkdir(parents=True)
    (root / "161/summary.json").write_text(json.dumps({"paired_trials": EMBEDDED_161_TRIALS}))
    (root / "161/mock-r1.md").write_text("embedded placeholder\n")
    (root / "160").mkdir(parents=True)
    (root / "160/summary.json").write_text(json.dumps(EMBEDDED_160))
    (root / "160/mock-r2.md").write_text("embedded placeholder\n")
    (root / "529").mkdir(parents=True)
    (root / "529/summary.json").write_text(json.dumps({
        "verdict": "PASS", "hosted_readiness": "UNKNOWN",
        "baseline": {"sha256": "b"}, "candidate": {"sha256": "c"}, "patch": {"sha256": "p"}}))
    (root / "529/audit-r1.md").write_text("embedded placeholder\n")
    (root / "529/mock-r2.md").write_text("embedded placeholder\n")
    return root


def build_records(root: Path) -> list:
    summary_161 = json.loads((root / "161/summary.json").read_text())
    recs = []
    for t in summary_161["paired_trials"]:
        plat = "native_macos_arm64" if t["platform"] == "native" else "linux_docker_arm64"
        recs.append({
            "schema": L.SCHEMA, "record_id": f"161-pair{t['i']}-{t['platform']}",
            "task_id": "UK-CI-LINUX-BENCH-161", "evidence_class": "paired_161",
            "run_id": f"161-pair{t['i']}-{t['platform']}", "pair_id": f"pair-{t['i']}",
            "platform": plat, "command": "swift test -j 2", "toolchain": "Swift 6.4.4",
            "exit_code": 0, "status": "pass", "wall_seconds": t["warm"],
            "overhead_seconds": t["noop"], "overhead_measured": True,
            "timings": {k: [t[k]] for k in ("warm", "clean", "noop", "normal", "validation", "skip", "validated")},
            "coverage": {"test_count": 4, "test_names": list(FOUR), "target_scope": SCOPE},
            "log_refs": [_ref(root, "161/summary.json")],
            "evidence_refs": [_ref(root, "161/mock-r1.md"), _ref(root, "161/summary.json")],
        })
    s160 = json.loads((root / "160/summary.json").read_text())
    for group, label in (("subset", "subset"), ("smoke", "smoke"), ("full_package", "full")):
        for tag, row in s160[group].items():
            if not isinstance(row, dict) or "exit_code" not in row:
                continue  # skip metadata keys like source_files / first_diagnostic
            n = 4 if group == "subset" else (1 if group == "smoke" else 0)
            names = FOUR if group == "subset" else (["SmokeLibTests.testAdds"] if group == "smoke" else [])
            scope = SCOPE if group == "subset" else ("synthetic SmokeLib smoke only" if group == "smoke"
                                                     else "full KeyboardCore package (compilation failed, 0 tests discovered)")
            recs.append({
                "schema": L.SCHEMA, "record_id": f"160-{tag}",
                "task_id": "KOS-KIT-CI-LINUX-PORT-160", "evidence_class": "local_noncomparable_160",
                "comparability": "non_comparable", "run_id": f"160-{tag}",
                "platform": "linux_docker_arm64", "command": "swift test", "toolchain": "Swift 6.4.4",
                "exit_code": row["exit_code"], "status": "pass" if row["exit_code"] == 0 else "fail",
                "wall_seconds": row["wall_seconds"], "overhead_seconds": 1.0, "overhead_measured": False,
                "timings": {"warm": [row["wall_seconds"]]},
                "coverage": {"test_count": n, "test_names": list(names), "target_scope": scope},
                "log_refs": [_ref(root, "160/summary.json")],
                "evidence_refs": [_ref(root, "160/summary.json"), _ref(root, "160/mock-r2.md")],
            })
    recs.append({
        "schema": L.SCHEMA, "record_id": "529-historical-audit",
        "task_id": "UK-CI-LINUX-AUDIT-529", "evidence_class": "historical_529",
        "run_id": "529-mock-r2-summary", "platform": "historical_context",
        "command": "offline audit record only", "exit_code": 0, "status": "pass",
        "verdict": "PASS", "hosted_readiness": "UNKNOWN",
        "evidence_refs": [_ref(root, "529/summary.json"), _ref(root, "529/audit-r1.md"), _ref(root, "529/mock-r2.md")],
        "log_refs": [_ref(root, "529/summary.json")],
    })
    return recs


class LedgerTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = make_evidence(Path(self._tmp.name))
        self.records = build_records(self.root)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def codes(self, records):
        res = L.ingest(records, self.root)
        return res["status"], set(res["error_codes"]), res

    def test_p1_positive_frozen_pairs_validated(self):
        status, codes, res = self.codes(self.records)
        self.assertEqual(status, "VALIDATED", codes)
        self.assertEqual(len(res["buckets"]["paired_161"]), 6)
        self.assertEqual(res["paired_statistics"]["paired_success_count"], 3)
        self.assertEqual(res["paired_statistics"]["coverage_reference"]["test_count"], 4)
        self.assertIsNotNone(res["paired_statistics"]["median_warm_ratio_linux_over_native"])
        self.assertEqual(res["paired_statistics"]["input_classes_used"], ["paired_161"])

    def test_p2_160_noncomparable_excluded_from_paired_stats(self):
        status, codes, res = self.codes(self.records)
        self.assertEqual(status, "VALIDATED")
        self.assertEqual(len(res["buckets"]["local_noncomparable_160"]), 10)
        self.assertEqual(res["paired_statistics"]["paired_success_count"], 3)
        self.assertEqual(res["bucket_tags"]["local_noncomparable_160"],
                         "non_comparable_excluded_from_paired_stats")

    def test_p3_529_historical_bucket_only(self):
        status, _, res = self.codes(self.records)
        self.assertEqual(status, "VALIDATED")
        self.assertEqual(res["buckets"]["historical_529"], ["529-historical-audit"])
        self.assertEqual(res["historical_context"][0]["hosted_readiness"], "UNKNOWN")

    def test_p4_explicit_overhead_accepted(self):
        rec = self.records[0]
        self.assertGreater(rec["wall_seconds"], rec["overhead_seconds"])
        status, codes, _ = self.codes(self.records)
        self.assertEqual(status, "VALIDATED", codes)

    def test_p5_failures_preserved_not_in_medians(self):
        status, _, res = self.codes(self.records)
        self.assertEqual(status, "VALIDATED")
        fails = res["paired_statistics"]["failures_preserved"]
        self.assertIn("160-smoke-failing", fails)
        self.assertIn("160-full-build-cold", fails)
        self.assertTrue(res["paired_statistics"]["failures_excluded_from_medians"])
        # median uses only the 3 passing 161 pairs
        ratios = [p["warm_ratio_linux_over_native"] for p in res["paired_statistics"]["per_pair"]]
        self.assertEqual(len(ratios), 3)

    def test_n1_missing_overhead_refused(self):
        r = copy.deepcopy(self.records); del r[0]["overhead_seconds"]
        status, codes, _ = self.codes(r)
        self.assertEqual(status, "REFUSED"); self.assertIn("overhead_unattributed", codes)

    def test_n1_null_overhead_refused(self):
        r = copy.deepcopy(self.records); r[0]["overhead_seconds"] = None
        status, codes, _ = self.codes(r)
        self.assertEqual(status, "REFUSED"); self.assertIn("overhead_unattributed", codes)

    def test_n2_overhead_collapsed_refused(self):
        r = copy.deepcopy(self.records); r[0]["overhead_seconds"] = r[0]["wall_seconds"]
        status, codes, _ = self.codes(r)
        self.assertEqual(status, "REFUSED"); self.assertIn("overhead_collapsed", codes)

    def _mutate_pair_field(self, mutate):
        r = copy.deepcopy(self.records)
        for rec in r:
            if rec["record_id"].startswith("161-pair1-") and rec["platform"] == "linux_docker_arm64":
                mutate(rec)
        return r

    def test_n3_coverage_count_drift(self):
        r = self._mutate_pair_field(lambda x: x["coverage"].update(test_count=3))
        status, codes, _ = self.codes(r)
        self.assertEqual(status, "REFUSED"); self.assertIn("coverage_drift", codes)

    def test_n4_coverage_names_drift(self):
        r = self._mutate_pair_field(lambda x: x["coverage"]["test_names"].__setitem__(0, "Other.test"))
        status, codes, _ = self.codes(r)
        self.assertEqual(status, "REFUSED"); self.assertIn("coverage_drift", codes)

    def test_n5_target_scope_drift(self):
        r = self._mutate_pair_field(lambda x: x["coverage"].update(target_scope="different scope"))
        status, codes, _ = self.codes(r)
        self.assertEqual(status, "REFUSED"); self.assertIn("coverage_drift", codes)

    def test_n6_duplicate_record_id(self):
        r = copy.deepcopy(self.records); r.append(copy.deepcopy(r[0]))
        status, codes, _ = self.codes(r)
        self.assertEqual(status, "REFUSED"); self.assertIn("duplicate_record", codes)

    def test_n7_duplicate_run(self):
        r = copy.deepcopy(self.records)
        dup = copy.deepcopy(r[0]); dup["record_id"] = "161-dup-run-different-id"; r.append(dup)
        status, codes, _ = self.codes(r)
        self.assertEqual(status, "REFUSED"); self.assertIn("duplicate_run", codes)

    def test_n8_duplicate_evidence(self):
        r = copy.deepcopy(self.records)
        dup = copy.deepcopy(r[0]); dup["record_id"] = "161-dup-evidence"; dup["run_id"] = "161-dup-evidence-run"
        r.append(dup)
        status, codes, _ = self.codes(r)
        self.assertEqual(status, "REFUSED"); self.assertIn("duplicate_evidence", codes)

    def test_n9_status_inconsistent(self):
        r = copy.deepcopy(self.records)
        for rec in r:
            if rec["record_id"] == "160-smoke-failing":
                rec["status"] = "pass"
        status, codes, _ = self.codes(r)
        self.assertEqual(status, "REFUSED"); self.assertIn("status_inconsistent", codes)

    def test_n10_stale_hash(self):
        r = copy.deepcopy(self.records); r[0]["evidence_refs"][0]["sha256"] = "0" * 64
        status, codes, _ = self.codes(r)
        self.assertEqual(status, "REFUSED"); self.assertIn("stale_hash", codes)

    def test_n11_missing_reference(self):
        r = copy.deepcopy(self.records); r[0]["evidence_refs"][0]["path"] = "161/nope.json"
        status, codes, _ = self.codes(r)
        self.assertEqual(status, "REFUSED"); self.assertIn("missing_reference", codes)

    def test_n12_missing_required_field(self):
        r = copy.deepcopy(self.records); del r[0]["run_id"]
        status, codes, _ = self.codes(r)
        self.assertEqual(status, "REFUSED"); self.assertIn("missing_field", codes)

    def test_n13_empty_log_refs(self):
        r = copy.deepcopy(self.records); r[0]["log_refs"] = []
        status, codes, _ = self.codes(r)
        self.assertEqual(status, "REFUSED"); self.assertIn("missing_log_ref", codes)

    def test_n14_empty_timing(self):
        r = copy.deepcopy(self.records); r[0]["timings"]["warm"] = []
        status, codes, _ = self.codes(r)
        self.assertEqual(status, "REFUSED"); self.assertIn("empty_timing", codes)

    def test_n14_null_timing(self):
        r = copy.deepcopy(self.records); r[0]["timings"]["warm"] = None
        status, codes, _ = self.codes(r)
        self.assertEqual(status, "REFUSED"); self.assertIn("empty_timing", codes)

    def test_n14_empty_timing_array_object(self):
        r = copy.deepcopy(self.records); r[0]["timings"] = {}
        status, codes, _ = self.codes(r)
        self.assertEqual(status, "REFUSED"); self.assertIn("empty_timing", codes)

    def test_n15_160_marked_paired_refused(self):
        r = copy.deepcopy(self.records)
        for rec in r:
            if rec["evidence_class"] == "local_noncomparable_160":
                rec["comparability"] = "comparable"; rec["pair_id"] = "pair-9"; break
        status, codes, _ = self.codes(r)
        self.assertEqual(status, "REFUSED")
        self.assertTrue({"non_comparable_misclassified", "missing_field"} & codes)

    def test_n16_529_in_paired_refused(self):
        r = copy.deepcopy(self.records)
        for rec in r:
            if rec["evidence_class"] == "historical_529":
                rec["timings"] = {"warm": [1.0]}
        status, codes, _ = self.codes(r)
        self.assertEqual(status, "REFUSED"); self.assertIn("historical_merge_refused", codes)

    def test_n17_malformed_json_refused(self):
        bad = Path(self._tmp.name) / "bad.jsonl"
        bad.write_text("{not json}\n", encoding="utf-8")
        _, load_errors = L.load_records([bad])
        self.assertTrue(load_errors)
        self.assertEqual(load_errors[0]["code"], "malformed_record")

    def test_n18_non_authorizing_output(self):
        status, _, res = self.codes(self.records)
        self.assertEqual(status, "VALIDATED")
        self.assertTrue(res["non_authorizing"])
        self.assertEqual(res["authorization"], "none")
        L.assert_non_authorizing(res)
        bad = {"status": "VALIDATED", "authorization": "adoption"}
        with self.assertRaises(L.LedgerError):
            L.assert_non_authorizing(bad)

    def test_n19_red_control_overhead_check_removed_accepts(self):
        ledger_path = L.__file__
        src = Path(ledger_path).read_text(encoding="utf-8")
        # Weaken the real validator: drop the explicit-overhead requirement entirely.
        needle = ('    if not _is_number(overhead) or overhead < 0:\n'
                  '        errors.append(_err("overhead_unattributed", rid,\n'
                  '                           "overhead_seconds must be an explicit non-negative number"))\n'
                  '    elif _is_number(wall) and overhead >= wall:\n'
                  '        errors.append(_err("overhead_collapsed", rid,\n'
                  '                           f"overhead_seconds {overhead} >= wall_seconds {wall}"))')
        weakened = src.replace(needle, "    pass")
        self.assertNotEqual(weakened, src, "red control: overhead check text not found in ledger source")
        path = Path(self._tmp.name) / "weakened_ledger.py"
        path.write_text(weakened, encoding="utf-8")
        spec = importlib.util.spec_from_file_location("weakened_ledger", path)
        weak = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(weak)
        r = copy.deepcopy(self.records); del r[0]["overhead_seconds"]
        weak_res = weak.ingest(r, self.root)
        self.assertEqual(weak_res["status"], "VALIDATED",
                         "red control: weakened validator should wrongly accept missing overhead")
        real_status, real_codes, _ = self.codes(r)
        self.assertEqual(real_status, "REFUSED")
        self.assertIn("overhead_unattributed", real_codes)


if __name__ == "__main__":
    unittest.main(verbosity=2)
