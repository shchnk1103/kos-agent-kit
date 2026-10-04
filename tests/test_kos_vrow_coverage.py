"""V-COV-1: every V-ID listed in tests/fixtures/kos_workspace_vrows.json is referenced by at least one test.

A reference is the V-ID appearing as a whole token in the docstring of a ``test_*`` method of a ``unittest``
test module ``tests/test_*.py`` (parsed with ``ast``, never imported). S2 starts the list; later steps append
their IDs; S8 adds the full-equality assertion against the 60 V-IDs of phase doc section 6.1.

S8 (Human ruling 2026-10-03 22:30 +08:00, option A, recorded as a D-13 (a) deviation): the module-level docstring of
a test module that defines at least one ``test_*`` method also counts as a reference, so that S1's CI-pin row (named only in
the module docstring of ``tests/test_ci_workflow_pins.py``) is covered; the fixture backfills an ``"S1"`` entry for it.
"""

import ast
import json
import re
import unittest
from pathlib import Path

TESTS = Path(__file__).resolve().parent
VROWS = TESTS / "fixtures" / "kos_workspace_vrows.json"
VID = re.compile(r"^V-[A-Z0-9]+(?:-[0-9]+)?$")
PHASE_DOC = TESTS.parent / "docs" / "design" / "kos-workspace-001-phase-R2.md"

# Phase doc section 6.1: the 60 V-IDs (V-L01 27, V-L02 13, V-F01 7, V-X 5, plus V-MIG-1, V-SCH-1/2, V-REG-1/2, V-TPL-1, V-CI-1, V-COV-1).
ALL_VIDS = frozenset(
    [f"V-L01-{n}" for n in range(1, 28)]
    + [f"V-L02-{n}" for n in range(1, 14)]
    + [f"V-F01-{n}" for n in range(1, 8)]
    + [f"V-X-{n}" for n in range(1, 6)]
    + ["V-MIG-1", "V-SCH-1", "V-SCH-2", "V-REG-1", "V-REG-2", "V-TPL-1", "V-CI-1", "V-COV-1"]
)


def referenced_ids(text):
    return set(re.findall(r"(?<![A-Za-z0-9-])V-[A-Z0-9]+(?:-[0-9]+)?(?![A-Za-z0-9-])", text))


def test_docstrings(tests_dir=TESTS):
    found = {}
    for path in sorted(tests_dir.glob("test_*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        has_tests = bool(testcase_methods(tree))  # FIX-2 R2S8-03 (1): only test_* methods of unittest.TestCase subclasses
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test_"):
                doc = ast.get_docstring(node) or ""
                for vid in referenced_ids(doc):
                    found.setdefault(vid, []).append(f"{path.name}::{node.name}")
        if has_tests:
            for vid in referenced_ids(ast.get_docstring(tree) or ""):
                found.setdefault(vid, []).append(f"{path.name}::<module>")
    return found


def testcase_methods(tree):
    """``test_*`` methods defined directly in classes deriving from ``unittest.TestCase`` / ``TestCase`` (FIX-2 R2S8-03 (1))."""
    found = []
    for node in tree.body:
        if isinstance(node, ast.ClassDef) and any(ast.unparse(base) in ("unittest.TestCase", "TestCase") for base in node.bases):
            found.extend(item.name for item in node.body
                         if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)) and item.name.startswith("test_"))
    return found


def phase_doc_vids(text):
    """Expand the first column of the phase doc section 6.1 table (e.g. "V-L01-3 / 4 / 5", "V-L02-1..3、5..8")."""
    section = text.split("### 6.1 ", 1)[1].split("### 6.2 ", 1)[0]
    ids = set()
    for line in section.splitlines():
        if not line.startswith("| V-"):
            continue
        cell = line.split("|")[1].strip()
        prefix = None
        for part in re.split(r"、|，|,", cell):
            for token in [item.strip() for item in part.split("/")]:
                match = re.fullmatch(r"(V-[A-Z0-9]+)-([0-9]+)(?:\.\.([0-9]+))?", token)
                if match:
                    prefix = match.group(1)
                    low, high = int(match.group(2)), int(match.group(3) or match.group(2))
                else:
                    match = re.fullmatch(r"([0-9]+)(?:\.\.([0-9]+))?", token)
                    if not match or prefix is None:
                        raise ValueError(f"unparsed V-ID token {token!r} in {cell!r}")
                    low, high = int(match.group(1)), int(match.group(2) or match.group(1))
                ids.update(f"{prefix}-{n}" for n in range(low, high + 1))
    return ids


def listed_ids(data):
    return [vid for step in data["steps"].values() for vid in step]


class VRowCoverageTests(unittest.TestCase):
    def test_vrow_list_is_well_formed(self):
        """V-COV-1: the V-ID list is versioned, per step, without duplicates and in V-ID syntax."""
        data = json.loads(VROWS.read_text(encoding="utf-8"))
        self.assertEqual(data["version"], 1)
        self.assertIn("S2", data["steps"])
        ids = [vid for step in data["steps"].values() for vid in step]
        self.assertEqual(len(ids), len(set(ids)))
        for vid in ids:
            self.assertRegex(vid, VID)

    def test_every_listed_vrow_is_referenced_by_a_test(self):
        """V-COV-1: each listed V-ID appears in at least one test method docstring."""
        data = json.loads(VROWS.read_text(encoding="utf-8"))
        found = test_docstrings()
        for step, ids in sorted(data["steps"].items()):
            for vid in ids:
                with self.subTest(step=step, vid=vid):
                    self.assertIn(vid, found, f"{vid} ({step}) is not referenced by any test method docstring")

    def test_vrow_list_equals_all_phase_doc_vrows(self):
        """V-COV-1: full equality - the listed V-IDs are exactly the 60 V-IDs of phase doc section 6.1, no more and no fewer."""
        data = json.loads(VROWS.read_text(encoding="utf-8"))
        ids = listed_ids(data)
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(sorted(set(ALL_VIDS) - set(ids)), [], "V-IDs missing from the list")
        self.assertEqual(sorted(set(ids) - set(ALL_VIDS)), [], "V-IDs not in phase doc section 6.1")
        self.assertEqual(len(ids), 60)

    def test_expected_vrows_match_phase_doc_table(self):
        """V-COV-1: the 60-ID constant equals the first column of the phase doc section 6.1 table, expanded."""
        self.assertEqual(len(ALL_VIDS), 60)
        self.assertEqual(phase_doc_vids(PHASE_DOC.read_text(encoding="utf-8")), set(ALL_VIDS))

    def test_module_docstring_counts_only_in_modules_with_tests(self):
        """V-COV-1: a module docstring counts as a reference only when the module defines a test_* method of a unittest.TestCase
        subclass (S8 ruling, option A; FIX-2 R2S8-03 (1): a module-level test_* function or a method of a plain class does not count)."""
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "test_with.py").write_text('"""V-X-9: module doc."""\nimport unittest\n\n\nclass T(unittest.TestCase):\n    def test_a(self):\n        pass\n', encoding="utf-8")
            (folder / "test_without.py").write_text('"""V-X-8: module doc."""\n\ndef helper():\n    pass\n\n\ndef test_b():\n    pass\n\n\nclass N:\n    def test_c(self):\n        pass\n', encoding="utf-8")
            found = test_docstrings(folder)
        self.assertEqual(found, {"V-X-9": ["test_with.py::<module>"]})
        found = test_docstrings()
        self.assertIn("test_ci_workflow_pins.py::<module>", found.get("V-CI-1", []))
        listed = listed_ids(json.loads(VROWS.read_text(encoding="utf-8")))
        module_only = sorted(vid for vid in listed if all(ref.endswith("::<module>") for ref in found.get(vid, ["::<module>"])))
        self.assertEqual(module_only, ["V-CI-1"], "only the S1 CI-pin row may rely on a module docstring alone")

    def test_reference_matching_is_whole_token(self):
        """V-COV-1: V-L01-2 does not count as a reference to V-L01-24 and vice versa."""
        self.assertEqual(referenced_ids("covers V-L01-24 and V-X-1"), {"V-L01-24", "V-X-1"})
        self.assertNotIn("V-L01-2", referenced_ids("V-L01-24"))
        self.assertEqual(referenced_ids("V-X-10"), {"V-X-10"})



def phase_doc_steps(text):
    """V-ID -> the steps of its row in the S column of the phase doc section 6.1 table (e.g. "S2、S3" -> ["S2", "S3"])."""
    section = text.split("### 6.1 ", 1)[1].split("### 6.2 ", 1)[0]
    steps = {}
    for line in section.splitlines():
        if not line.startswith("| V-"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        row_steps = [item.strip() for item in re.split(r"、|，|,|/", cells[3]) if item.strip()]
        for vid in phase_doc_vids("### 6.1 \n| " + cells[0] + " |\n### 6.2 "):
            steps[vid] = row_steps
    return steps


class VRowCoverageFix2Tests(unittest.TestCase):
    """FIX-2 (AUTH-KOS-WORKSPACE-001-R2-FIX-2 section 2.7): step mapping (S8-Q-01), regex boundary (S8-Q-07) and the main
    guard of every test module (R2S8-02 / S8-Q-04)."""

    def test_fixture_steps_equal_the_phase_doc_step_column(self):
        """V-COV-1 / S8-Q-01: each V-ID is listed in the fixture under the first step of its phase doc section 6.1 row (rows
        naming several steps, e.g. "S2、S3", are listed under the step that first delivers them), and every step is S0b-S10."""
        steps = phase_doc_steps(PHASE_DOC.read_text(encoding="utf-8"))
        self.assertEqual(set(steps), set(ALL_VIDS))
        listed = {vid: step for step, ids in json.loads(VROWS.read_text(encoding="utf-8"))["steps"].items() for vid in ids}
        self.assertEqual(set(listed), set(ALL_VIDS))
        for vid in sorted(ALL_VIDS):
            with self.subTest(vid=vid):
                self.assertEqual(listed[vid], steps[vid][0], f"{vid}: fixture step {listed[vid]} != phase doc {steps[vid]}")
                for step in steps[vid]:
                    self.assertRegex(step, r"^S(0b|[0-9]|10)$")

    def test_reference_needs_a_boundary_after_the_number(self):
        """V-COV-1 / S8-Q-07: a V-ID followed by a hyphen or letter (V-CI-X, V-X-4b, V-L01-2-a) is not a reference."""
        self.assertEqual(referenced_ids("V-CI-X"), set())
        self.assertEqual(referenced_ids("V-X-4b and V-L01-2-a"), set())
        self.assertEqual(referenced_ids("V-CI-1: pins; V-X-4, (V-REG-1)."), {"V-CI-1", "V-X-4", "V-REG-1"})

    def test_every_test_module_ends_with_its_only_main_guard(self):
        """V-COV-1 / R2S8-02 / S8-Q-04: every tests/test_*.py has exactly one __main__ guard and it is the last top-level
        statement, so running a file directly runs the same test classes as unittest discovery."""
        paths = sorted(TESTS.glob("test_*.py"))
        self.assertGreaterEqual(len(paths), 12)
        for path in paths:
            with self.subTest(path=path.name):
                tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
                guards = [node for node in tree.body if isinstance(node, ast.If) and "__main__" in ast.unparse(node.test)]
                self.assertEqual(len(guards), 1)
                self.assertIs(tree.body[-1], guards[0])
                self.assertEqual(ast.unparse(guards[0].test), "__name__ == '__main__'")


if __name__ == "__main__":
    unittest.main()
