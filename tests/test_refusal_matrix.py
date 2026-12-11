"""Debt item 4: the refusal-matrix totals are generated, and CI fails when they drift.

Two sources must agree: the cleanup table in ops/cleanup-refusal-matrix.md, and the
test methods that the pinned rows name. scripts/check_refusal_matrix.py re-derives the
counts and checks every pinned row's cited test file, line range and test symbol.
"""

import ast
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import check_refusal_matrix as checker  # noqa: E402

# Matrix rows pinned by a named test in this tree. The checker fails if the matrix
# calls one of them a gap, or if the test method disappears.
NAMED_PINS = {
    "55": "GuardTests.test_b_item4_floor_exclusion_pins",
    "25": "CleanupFix1Tests.test_b03_remote_and_submodule_guards",
    "26": "CleanupFix1Tests.test_b03_remote_and_submodule_guards",
    "56": "CleanupFix2Tests.test_fix2_git_subprocesses_run_without_inherited_git_variables",
    **{str(n): "GuardTests.test_b_item4_floor_exclusion_pins" for n in range(61, 70)},
}


class RefusalMatrixCountsTest(unittest.TestCase):
    def test_generated_counts_match_the_matrix_and_the_tests(self):
        text = checker.MATRIX.read_text()
        counts, errors = checker.evaluate(text)
        self.assertEqual(errors, [], "\n".join(errors))
        self.assertEqual(counts["gap"], 0)
        self.assertGreater(counts["pinned"], counts["recorded"])

        rows = dict(checker.cleanup_rows(text))
        tree = ast.parse((ROOT / "tests" / "test_kos_cleanup.py").read_text())
        methods = {node.name for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)}
        for number, spec in NAMED_PINS.items():
            self.assertTrue(rows[number].startswith("有"), f"row {number} lost its pin")
            self.assertIn(spec, rows[number])
            self.assertIn(spec.split(".")[1], methods)


if __name__ == "__main__":
    unittest.main()
