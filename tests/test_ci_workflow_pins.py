"""V-CI-1: CI workflow pins (KOS-WORKSPACE-001 R2 S1, phase doc section 6.1).

Text assertions only (standard library, no YAML parser):
- every ``uses:`` reference is pinned to a 40-character hexadecimal commit SHA;
- every job runs on ``ubuntu-24.04``;
- a Python version matrix exists and contains ``3.10`` (and ``3.12``);
- ``actions/setup-python`` consumes the matrix value.
"""

import re
import unittest
from pathlib import Path

WORKFLOW = Path(__file__).resolve().parent.parent / ".github" / "workflows" / "tests.yml"
USES = re.compile(r"^\s*(?:-\s*)?uses:\s*(\S+)", re.MULTILINE)
PINNED = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_./-]+@[0-9a-f]{40}$")
RUNS_ON = re.compile(r"^\s*runs-on:\s*(\S+)\s*$", re.MULTILINE)
MATRIX = re.compile(r"^\s*python-version:\s*\[([^\]]*)\]\s*$", re.MULTILINE)


def pinned(ref):
    return bool(PINNED.match(ref))


class CIWorkflowPinTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = WORKFLOW.read_text(encoding="utf-8")

    def test_every_uses_is_pinned_to_full_commit_sha(self):
        refs = USES.findall(self.text)
        self.assertTrue(refs, "workflow must contain at least one uses: step")
        for ref in refs:
            with self.subTest(ref=ref):
                self.assertTrue(pinned(ref), f"not pinned to a 40-hex commit SHA: {ref}")

    def test_checkout_and_setup_python_are_present(self):
        names = [ref.split("@", 1)[0] for ref in USES.findall(self.text)]
        self.assertIn("actions/checkout", names)
        self.assertIn("actions/setup-python", names)

    def test_runs_on_ubuntu_24_04(self):
        runners = RUNS_ON.findall(self.text)
        self.assertTrue(runners)
        for runner in runners:
            with self.subTest(runner=runner):
                self.assertEqual(runner, "ubuntu-24.04")

    def test_python_matrix_contains_3_10_and_3_12(self):
        found = MATRIX.findall(self.text)
        self.assertEqual(len(found), 1, "exactly one python-version matrix expected")
        versions = [v.strip().strip("'\"") for v in found[0].split(",") if v.strip()]
        self.assertIn("3.10", versions)
        self.assertIn("3.12", versions)

    def test_setup_python_uses_matrix_value(self):
        self.assertRegex(self.text, r"python-version:\s*\$\{\{\s*matrix\.python-version\s*\}\}")

    def test_pin_checker_rejects_tags_and_short_shas(self):
        for bad in ("actions/checkout@v4", "actions/checkout@3d3c42e", "actions/checkout@main",
                    "actions/checkout@" + "g" * 40, "actions/checkout"):
            with self.subTest(ref=bad):
                self.assertFalse(pinned(bad))
        self.assertTrue(pinned("actions/checkout@" + "0" * 40))


if __name__ == "__main__":
    unittest.main()
