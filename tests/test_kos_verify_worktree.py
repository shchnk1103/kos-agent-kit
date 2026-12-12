"""Exercise verification worktrees in an isolated, disposable repository."""
import concurrent.futures
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "kos_verify_worktree.py"


class VerifyWorktreeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="kos-verify-test-", dir=str(Path.home()))
        self.base = Path(self.temp.name)
        self.repo = self.base / "repo"
        self.repo.mkdir()
        self.root = self.base / "worktrees"
        self.git("init", "-q")
        self.git("config", "user.email", "test@example.invalid")
        self.git("config", "user.name", "Test")
        (self.repo / "tracked").write_text("test\n")
        self.git("add", "tracked")
        self.git("commit", "-qm", "initial")

    def tearDown(self):
        self.temp.cleanup()

    def git(self, *args):
        return subprocess.run(["git", "-C", str(self.repo), *args], check=True,
                              capture_output=True, text=True)

    def tool(self, *args):
        return subprocess.run([sys.executable, "-I", str(SCRIPT), *args, "--root", str(self.root)],
                              capture_output=True, text=True, timeout=120)

    def create(self, task, owner):
        result = self.tool("create", "--repo", str(self.repo), "--task-id", task,
                           "--purpose", "tests", "--owner", owner)
        self.assertEqual(result.returncode, 0, result.stderr)
        return Path(result.stdout.strip())

    def test_concurrent_creation_and_owner_checked_removal(self):
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
            a = pool.submit(self.create, "TASK-A", "owner-a")
            b = pool.submit(self.create, "TASK-B", "owner-b")
            first, second = a.result(), b.result()
        self.assertNotEqual(first, second)
        listing = self.tool("list", "--json")
        self.assertEqual(listing.returncode, 0, listing.stderr)
        self.assertEqual({item["task_id"] for item in json.loads(listing.stdout)["items"]},
                         {"TASK-A", "TASK-B"})
        refused = self.tool("remove", str(first), "--owner", "owner-b")
        self.assertNotEqual(refused.returncode, 0)
        self.assertTrue(first.exists())
        for path, owner in ((first, "owner-a"), (second, "owner-b")):
            removed = self.tool("remove", str(path), "--owner", owner)
            self.assertEqual(removed.returncode, 0, removed.stderr)
            self.assertFalse(path.exists())
            self.assertNotIn(str(path), self.git("worktree", "list", "--porcelain").stdout)

    def test_dirty_worktree_is_preserved_with_marker(self):
        path = self.create("TASK-DIRTY", "owner-a")
        (path / "untracked").write_text("keep")
        result = self.tool("remove", str(path), "--owner", "owner-a")
        self.assertNotEqual(result.returncode, 0)
        self.assertTrue((path / "untracked").exists())
        self.assertTrue((path / ".kos-verify-owner").exists())

    def test_unmarked_directory_is_preserved(self):
        self.root.mkdir()
        target = self.root / "unmarked"
        target.mkdir()
        (target / "keep").write_text("keep")
        result = self.tool("remove", str(target), "--owner", "owner-a")
        self.assertNotEqual(result.returncode, 0)
        self.assertTrue((target / "keep").exists())

    def test_temporary_root_is_rejected(self):
        result = subprocess.run([sys.executable, "-I", str(SCRIPT), "list", "--root",
                                 os.path.join(tempfile.gettempdir(), "kos-verify-test")],
                                capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)


if __name__ == "__main__":
    unittest.main()
