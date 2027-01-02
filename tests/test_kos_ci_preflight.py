"""Shift Left preflight tests for scripts/kos_ci_preflight.py.

Fixtures reproduce the concrete UK-CI-LINUX-BENCH-161 defects: a subset that
misses KeyboardType / RimeShuangpinVariant, the 79-vs-76 count drift, raw logs
that keep only `error: Build failed` / `error: fatalError`, and a native failure
misclassified as LINUX_INCOMPATIBLE.
"""

import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import kos_ci_preflight as preflight  # noqa: E402


ENGLISH_AUTOSPACE = (
    "struct EnglishAutospace {\n"
    "    let type: KeyboardType\n"
    "    func apply(_ text: String) -> String { text }\n"
    "}\n"
)
KEYBOARD_STATE = "enum KeyboardType {\n    case alphabet\n}\n"
SHUANGPIN_TABLE = (
    "struct ShuangpinLegendTable {\n"
    "    let variant: RimeShuangpinVariant\n"
    "}\n"
)
RIME_BASE = "enum RimeShuangpinVariant {\n    case none\n}\n"

DIAG_A = "Sources/KeyboardCore/EnglishAutospace.swift:62:53: error: cannot find type 'KeyboardType' in scope\n"
DIAG_B = "Sources/KeyboardCore/ShuangpinLegendTable.swift:88:43: error: cannot find type 'RimeShuangpinVariant' in scope\n"
FATAL_TAIL = "error: Build failed\nerror: fatalError\n"

REQUIRED_DIAGS = [
    {"file": "Sources/KeyboardCore/EnglishAutospace.swift", "line": 62, "column": 53,
     "message": "cannot find type 'KeyboardType' in scope"},
    {"file": "Sources/KeyboardCore/ShuangpinLegendTable.swift", "line": 88, "column": 43,
     "message": "cannot find type 'RimeShuangpinVariant' in scope"},
]


def _sources():
    return {
        "Sources/KeyboardCore/EnglishAutospace.swift": ENGLISH_AUTOSPACE,
        "Sources/KeyboardCore/KeyboardState.swift": KEYBOARD_STATE,
        "Sources/KeyboardCore/ShuangpinLegendTable.swift": SHUANGPIN_TABLE,
        "Sources/KeyboardCore/RimeBaseSchemaTemplates.swift": RIME_BASE,
    }


def _groups_161():
    groups = [{"name": "g%d" % i, "files": ["Sources/KeyboardCore/File%d.swift" % i]} for i in range(74)]
    groups[0]["files"] += ["Sources/KeyboardCore/ExtraA.swift", "Sources/KeyboardCore/ExtraB.swift"]
    groups[1]["files"].append("Sources/KeyboardCore/File0.swift")
    return groups  # 74 groups, 76 unique paths, one duplicate reference


class DependencyClosureTests(unittest.TestCase):
    def test_positive_closure_passes(self):
        result = preflight.check_dependency_closure(_sources(), list(_sources()))
        self.assertTrue(result["ok"])
        self.assertEqual(result["missing_types"], [])

    def test_161_keyboard_type_missed_type_is_caught(self):
        subset = ["Sources/KeyboardCore/EnglishAutospace.swift"]
        result = preflight.check_dependency_closure(
            _sources(), subset, declared_dependencies={"EnglishAutospace": []})
        self.assertFalse(result["ok"])
        self.assertEqual([m["type"] for m in result["missing_types"]], ["KeyboardType"])
        self.assertEqual(result["missing_types"][0]["referenced_in"], subset)
        self.assertEqual(result["missing_types"][0]["defined_outside"], ["Sources/KeyboardCore/KeyboardState.swift"])

    def test_161_rime_shuangpin_variant_missed_type_is_caught(self):
        subset = ["Sources/KeyboardCore/ShuangpinLegendTable.swift"]
        result = preflight.check_dependency_closure(
            _sources(), subset, declared_dependencies={"ShuangpinLegendTable": []})
        self.assertFalse(result["ok"])
        self.assertEqual([m["type"] for m in result["missing_types"]], ["RimeShuangpinVariant"])
        self.assertEqual(result["missing_types"][0]["defined_outside"],
                         ["Sources/KeyboardCore/RimeBaseSchemaTemplates.swift"])
        self.assertIn("missing_type", [f["code"] for f in result["findings"]])

    def test_comment_and_string_references_are_ignored(self):
        sources = _sources()
        sources["Sources/KeyboardCore/EnglishAutospace.swift"] = (
            "// KeyboardType is mentioned only in a comment\n"
            "struct EnglishAutospace {\n"
            '    let note = "KeyboardType is a string literal"\n'
            "}\n"
        )
        result = preflight.check_dependency_closure(sources, ["Sources/KeyboardCore/EnglishAutospace.swift"])
        self.assertTrue(result["ok"])
        self.assertEqual(result["missing_types"], [])

    def test_unknown_subset_file_is_refused(self):
        result = preflight.check_dependency_closure(_sources(), ["Sources/KeyboardCore/Missing.swift"])
        self.assertFalse(result["ok"])
        self.assertIn("unknown_subset_file", [f["code"] for f in result["findings"]])

    def test_empty_subset_is_refused(self):
        result = preflight.check_dependency_closure(_sources(), [])
        self.assertFalse(result["ok"])
        self.assertIn("empty_subset", [f["code"] for f in result["findings"]])


class FileCountReconciliationTests(unittest.TestCase):
    def test_positive_deduplicated_count_reconciles(self):
        result = preflight.check_file_count_reconciliation(76, _groups_161())
        self.assertTrue(result["ok"])
        self.assertEqual(result["deduplicated_file_count"], 76)
        self.assertEqual(result["group_count"], 74)
        self.assertEqual(result["duplicate_references"], 1)

    def test_161_79_vs_76_drift_fails_closed(self):
        result = preflight.check_file_count_reconciliation(79, _groups_161())
        self.assertFalse(result["ok"])
        self.assertEqual(result["deduplicated_file_count"], 76)
        self.assertIn("narrative_count_mismatch", [f["code"] for f in result["findings"]])

    def test_declared_group_count_drift_fails_closed(self):
        result = preflight.check_file_count_reconciliation(
            76, _groups_161(), declared_counts={"group_count": 147, "file_count": 76})
        self.assertFalse(result["ok"])
        self.assertIn("declared_group_count_mismatch", [f["code"] for f in result["findings"]])

    def test_duplicate_entries_do_not_inflate_count(self):
        groups = [
            {"name": "a", "files": ["Sources/A.swift", "Sources/B.swift"]},
            {"name": "b", "files": ["Sources/B.swift", "Sources/B.swift"]},
        ]
        result = preflight.check_file_count_reconciliation(3, groups)
        self.assertFalse(result["ok"])
        self.assertEqual(result["deduplicated_file_count"], 2)


class DiagnosticPreservationTests(unittest.TestCase):
    def test_positive_file_line_diagnostics_preserved(self):
        result = preflight.check_diagnostic_preservation(
            "", DIAG_A + DIAG_B + FATAL_TAIL, REQUIRED_DIAGS, exit_code=1)
        self.assertTrue(result["ok"])
        self.assertEqual(result["required_found"], 2)

    def test_stdout_diagnostics_are_accepted(self):
        result = preflight.check_diagnostic_preservation(
            DIAG_A + DIAG_B, "", REQUIRED_DIAGS, exit_code=1)
        self.assertTrue(result["ok"])

    def test_161_fatal_tail_only_is_refused(self):
        result = preflight.check_diagnostic_preservation("", FATAL_TAIL, REQUIRED_DIAGS, exit_code=1)
        self.assertFalse(result["ok"])
        codes = [f["code"] for f in result["findings"]]
        self.assertIn("fatal_only_tail", codes)
        self.assertIn("missing_required_diagnostic", codes)
        self.assertEqual(result["required_found"], 0)

    def test_only_one_diagnostic_survives_is_refused(self):
        result = preflight.check_diagnostic_preservation("", DIAG_A + FATAL_TAIL, REQUIRED_DIAGS, exit_code=1)
        self.assertFalse(result["ok"])
        self.assertEqual(result["required_found"], 1)
        missing = [f for f in result["findings"] if f["code"] == "missing_required_diagnostic"]
        self.assertEqual(len(missing), 1)
        self.assertEqual(missing[0]["file"], "Sources/KeyboardCore/ShuangpinLegendTable.swift")

    def test_empty_logs_with_failure_are_refused(self):
        result = preflight.check_diagnostic_preservation("", "", REQUIRED_DIAGS, exit_code=1)
        self.assertFalse(result["ok"])
        self.assertIn("no_file_line_diagnostic", [f["code"] for f in result["findings"]])


class NativeFirstPlatformGateTests(unittest.TestCase):
    def test_native_failure_claimed_linux_incompatible_is_refused(self):
        result = preflight.classify_platform(
            {"status": "FAIL", "exit_code": 1}, {"status": "LINUX_INCOMPATIBLE"})
        self.assertFalse(result["ok"])
        self.assertEqual(result["classification"], "UNTESTED")
        self.assertIn("linux_incompatible_claimed_after_native_failure",
                      [f["code"] for f in result["findings"]])

    def test_native_failure_with_untested_is_accepted(self):
        result = preflight.classify_platform({"status": "FAIL", "exit_code": 1}, {"status": "UNTESTED"})
        self.assertTrue(result["ok"])
        self.assertEqual(result["classification"], "UNTESTED")

    def test_native_pass_linux_pass_is_compatible(self):
        result = preflight.classify_platform({"status": "PASS", "exit_code": 0}, {"status": "PASS", "exit_code": 0})
        self.assertTrue(result["ok"])
        self.assertEqual(result["classification"], "LINUX_COMPATIBLE")

    def test_native_pass_linux_fail_is_incompatible(self):
        result = preflight.classify_platform({"status": "PASS", "exit_code": 0}, {"status": "FAIL", "exit_code": 1})
        self.assertTrue(result["ok"])
        self.assertEqual(result["classification"], "LINUX_INCOMPATIBLE")

    def test_unknown_native_status_is_refused(self):
        result = preflight.classify_platform({"status": "MAYBE"}, None)
        self.assertFalse(result["ok"])
        self.assertIn("invalid_native_status", [f["code"] for f in result["findings"]])


class CliTests(unittest.TestCase):
    def _run(self, argv):
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = preflight.main(argv)
        return rc, json.loads(buf.getvalue())

    def test_cli_manifest_negative_and_positive_exit_codes(self):
        with tempfile.TemporaryDirectory() as tmp:
            negative = Path(tmp) / "negative.json"
            negative.write_text(json.dumps({
                "counts": {"narrative_count": 79, "groups": _groups_161()},
                "closure": {"sources": _sources(), "subset_files": ["Sources/KeyboardCore/EnglishAutospace.swift"]},
                "diagnostics": {"stdout": "", "stderr": FATAL_TAIL, "exit_code": 1,
                                "required_diagnostics": REQUIRED_DIAGS},
                "platform": {"native": {"status": "FAIL", "exit_code": 1},
                             "linux": {"status": "LINUX_INCOMPATIBLE"}},
            }))
            rc, payload = self._run(["manifest", "--input", str(negative), "--json"])
            self.assertEqual(rc, 1)
            self.assertEqual(payload["status"], "REFUSED")
            self.assertFalse(payload["checks"]["counts"]["ok"])
            self.assertFalse(payload["checks"]["closure"]["ok"])
            self.assertFalse(payload["checks"]["diagnostics"]["ok"])
            self.assertFalse(payload["checks"]["platform"]["ok"])

            positive = Path(tmp) / "positive.json"
            positive.write_text(json.dumps({
                "counts": {"narrative_count": 76, "groups": _groups_161()},
                "closure": {"sources": _sources(), "subset_files": list(_sources())},
                "diagnostics": {"stdout": "", "stderr": DIAG_A + DIAG_B + FATAL_TAIL, "exit_code": 1,
                                "required_diagnostics": REQUIRED_DIAGS},
                "platform": {"native": {"status": "FAIL", "exit_code": 1},
                             "linux": {"status": "UNTESTED"}},
            }))
            rc, payload = self._run(["manifest", "--input", str(positive), "--json"])
            self.assertEqual(rc, 0)
            self.assertEqual(payload["status"], "PASS")

    def test_cli_malformed_input_is_exit_2(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "bad.json"
            bad.write_text("{not json")
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = preflight.main(["manifest", "--input", str(bad), "--json"])
            self.assertEqual(rc, 2)
            self.assertEqual(json.loads(buf.getvalue())["status"], "INPUT_ERROR")

    def test_cli_missing_file_is_exit_2(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = preflight.main(["counts", "--input", "/nonexistent/kos_ci_preflight.json", "--json"])
        self.assertEqual(rc, 2)


if __name__ == "__main__":
    unittest.main()
