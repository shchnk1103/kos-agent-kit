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

    def test_special_path_is_checked_and_can_be_authorized(self):
        path = "tests/test 空.py"
        old = "    assert value"
        self.write(path, "def test_extra():\n" + old + "\n")
        self.git("add", ".")
        self.git("commit", "-qm", "add special path")
        self.base = self.git("rev-parse", "HEAD").strip()
        self.write(path, "def test_extra():\n    pass\n")
        result = self.check()
        self.assertEqual(result.returncode, 1)
        self.assertIn(path, result.stdout)
        marker = hashlib.sha256(old.encode()).hexdigest()
        self.write("authorization.txt", f"append-only-authorize: {path} {marker} reviewed removal\n")
        result = self.check()
        self.assertEqual(result.returncode, 0)
        self.assertIn("AUTHORIZED", result.stdout)

    def test_blank_line_does_not_hide_deletion(self):
        self.write("tests/test_example.py", "def test_one():\n    call()\n")
        self.git("add", ".")
        self.git("commit", "-qm", "add call")
        self.base = self.git("rev-parse", "HEAD").strip()
        self.write("tests/test_example.py", "def test_one():\n\n")
        self.assertEqual(self.check().returncode, 1)

    def test_binary_attribute_does_not_hide_assertion(self):
        self.write(".gitattributes", "tests/test_example.py binary\n")
        self.write("tests/test_example.py", "def test_one():\n    pass\n")
        self.assertEqual(self.check().returncode, 1)

    def test_nul_in_protected_diff_is_error(self):
        self.write("tests/test_example.py", "def test_one():\n    assert result == 1\x00\n")
        self.assertEqual(self.check().returncode, 2)

    def test_unicode_separator_does_not_hide_assertion(self):
        self.write("tests/test_example.py", 'def test_one():\n    x = " "; assert value\n')
        self.git("add", ".")
        self.git("commit", "-qm", "add unicode separator")
        self.base = self.git("rev-parse", "HEAD").strip()
        self.write("tests/test_example.py", "def test_one():\n    pass\n")
        self.assertEqual(self.check().returncode, 1)

    def test_unicode_separator_cannot_forge_authorization(self):
        old = "    assert result == 1"
        marker = hashlib.sha256(old.encode()).hexdigest()
        self.write("tests/test_example.py", "def test_one():\n    pass\n")
        self.write("authorization.txt", f"ordinary text +append-only-authorize: tests/test_example.py {marker} invented\n")
        self.assertEqual(self.check().returncode, 1)

    def test_each_authorization_covers_only_one_removal(self):
        old = "    assert value"
        self.write("tests/test_example.py", f"def test_one():\n{old}\n{old}\n")
        self.git("add", ".")
        self.git("commit", "-qm", "add repeated assertions")
        self.base = self.git("rev-parse", "HEAD").strip()
        self.write("tests/test_example.py", "def test_one():\n    pass\n")
        marker = hashlib.sha256(old.encode()).hexdigest()
        line = f"append-only-authorize: tests/test_example.py {marker} reviewed\n"
        self.write("authorization.txt", line)
        result = self.check()
        self.assertEqual(result.returncode, 1)
        self.assertIn("AUTHORIZED", result.stdout)
        self.assertIn("BLOCK", result.stdout)
        self.write("authorization.txt", line * 2)
        self.assertEqual(self.check().returncode, 0)


if __name__ == "__main__":
    unittest.main()
