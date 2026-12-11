import hashlib
import pathlib
import subprocess
import tempfile
import unittest


SCRIPT = pathlib.Path(__file__).resolve().parents[1] / "scripts" / "kos_append_only.py"


class AppendOnlyTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = pathlib.Path(self.tmp.name)
        self.git("init", "-q")
        self.git("config", "user.email", "test@example.invalid")
        self.git("config", "user.name", "Test")
        self.write("tests/test_example.py", "def test_one():\n    assert result == 1\n")
        self.write("tests/fixtures/kos_plan_r2_allowlist.json", '{\n  "cases": [\n    "one",\n    "two"\n  ]\n}\n')
        self.git("add", ".")
        self.git("commit", "-qm", "base")
        self.base = self.git("rev-parse", "HEAD").strip()

    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.root, text=True)

    def write(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def check(self):
        self.git("add", ".")
        self.git("commit", "-qm", "candidate")
        return subprocess.run(["python3", str(SCRIPT), "--base", self.base], cwd=self.root,
                              capture_output=True, text=True)

    def test_removed_test_is_blocked(self):
        self.write("tests/test_example.py", "")
        result = self.check()
        self.assertEqual(result.returncode, 1)
        self.assertIn("def test_one", result.stdout)

    def test_weakened_assertion_is_blocked(self):
        self.write("tests/test_example.py", "def test_one():\n    assert True\n")
        result = self.check()
        self.assertEqual(result.returncode, 1)
        self.assertIn("assert result == 1", result.stdout)

    def test_removed_case_is_blocked(self):
        self.write("tests/fixtures/kos_plan_r2_allowlist.json", '{\n  "cases": [\n    "one"\n  ]\n}\n')
        result = self.check()
        self.assertEqual(result.returncode, 1)
        self.assertIn('"two"', result.stdout)

    def test_addition_passes(self):
        self.write("tests/test_example.py", "def test_one():\n    assert result == 1\n\ndef test_two():\n    assert result == 2\n")
        self.assertEqual(self.check().returncode, 0)

    def test_authorized_removal_passes(self):
        old = "    assert result == 1"
        self.write("tests/test_example.py", "def test_one():\n    pass\n")
        marker = hashlib.sha256(old.encode()).hexdigest()
        self.write("removal-authorization.txt", f"append-only-authorize: tests/test_example.py {marker} obsolete assertion replaced after review\n")
        result = self.check()
        self.assertEqual(result.returncode, 0)
        self.assertIn("AUTHORIZED", result.stdout)


if __name__ == "__main__":
    unittest.main()
