"""V-COV-1: every V-ID listed in tests/fixtures/kos_workspace_vrows.json is referenced by at least one test.

A reference is the V-ID appearing as a whole token in the docstring of a ``test_*`` method of a ``unittest``
test module ``tests/test_*.py`` (parsed with ``ast``, never imported). S2 starts the list; later steps append
their IDs; S8 adds the full-equality assertion against the 60 V-IDs of phase doc section 6.1.
"""

import ast
import json
import re
import unittest
from pathlib import Path

TESTS = Path(__file__).resolve().parent
VROWS = TESTS / "fixtures" / "kos_workspace_vrows.json"
VID = re.compile(r"^V-[A-Z0-9]+(?:-[0-9]+)?$")


def referenced_ids(text):
    return set(re.findall(r"(?<![A-Za-z0-9-])V-[A-Z0-9]+(?:-[0-9]+)?(?![A-Za-z0-9])", text))


def test_docstrings():
    found = {}
    for path in sorted(TESTS.glob("test_*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test_"):
                doc = ast.get_docstring(node) or ""
                for vid in referenced_ids(doc):
                    found.setdefault(vid, []).append(f"{path.name}::{node.name}")
    return found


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

    def test_reference_matching_is_whole_token(self):
        """V-COV-1: V-L01-2 does not count as a reference to V-L01-24 and vice versa."""
        self.assertEqual(referenced_ids("covers V-L01-24 and V-X-1"), {"V-L01-24", "V-X-1"})
        self.assertNotIn("V-L01-2", referenced_ids("V-L01-24"))
        self.assertEqual(referenced_ids("V-X-10"), {"V-X-10"})


if __name__ == "__main__":
    unittest.main()
