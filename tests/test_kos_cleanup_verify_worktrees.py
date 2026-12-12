"""kos_cleanup.py verify-worktrees: ownership + TTL sweep, isolated from the ledger cleanup.

The tests create their own disposable repository and worktree root under a
private temporary directory in the home directory (outside the OS temp roots,
which ``kos_verify_worktree`` refuses). No pre-existing worktree is touched.
"""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLEANUP = ROOT / "scripts" / "kos_cleanup.py"
VERIFY = ROOT / "scripts" / "kos_verify_worktree.py"
MARKER = ".kos-verify-owner"

sys.path.insert(0, str(ROOT / "scripts"))

import kos_cleanup as kc  # noqa: E402


class VerifyWorktreeSweepTests(unittest.TestCase):
    def setUp(self):
        # Home, not /tmp: the verification root may not live under a temporary root.
        self.temp = tempfile.TemporaryDirectory(prefix="kos-cleanup-sweep-", dir=str(Path.home()))
        self.base = Path(self.temp.name)
        self.repo = self.base / "repo"
        self.repo.mkdir()
        self.root = self.base / "worktrees"
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.email", "test@example.invalid")
        self.git("config", "user.name", "Test")
        (self.repo / "tracked").write_text("tracked\n", encoding="utf-8")
        self.git("add", "tracked")
        self.git("commit", "-qm", "initial")

    def tearDown(self):
        self.temp.cleanup()

    # helpers ------------------------------------------------------------
    def git(self, *args):
        return subprocess.run(["git", "-C", str(self.repo), *args],
                              check=True, capture_output=True, text=True)

    def create(self, task, owner):
        result = subprocess.run(
            [sys.executable, "-I", str(VERIFY), "create", "--repo", str(self.repo),
             "--task-id", task, "--purpose", "tests", "--owner", owner, "--root", str(self.root)],
            capture_output=True, text=True, timeout=120,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        return Path(result.stdout.strip())

    def marker(self, path):
        return json.loads((path / MARKER).read_text(encoding="utf-8"))

    def write_marker(self, path, marker):
        (path / MARKER).write_text(json.dumps(marker), encoding="utf-8")

    def expire(self, path):
        """Move the marker's creation time into the past; the schema stays valid."""
        marker = self.marker(path)
        marker["ttl_hours"] = 1.0
        marker["created_at"] = "2020-01-01T00:00:00Z"
        self.write_marker(path, marker)

    def cleanup(self, *args):
        return subprocess.run(
            [sys.executable, "-I", str(CLEANUP), "verify-worktrees", "--root", str(self.root), *args],
            capture_output=True, text=True, timeout=120,
        )

    def sweep(self, *args):
        result = self.cleanup(*args)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def statuses(self, output):
        return {item["name"]: (item["status"], item["reason"]) for item in output["items"]}

    def registered(self):
        text = self.git("worktree", "list", "--porcelain").stdout
        return {line[len("worktree "):] for line in text.splitlines() if line.startswith("worktree ")}

    # tests --------------------------------------------------------------
    def test_dry_run_is_default_and_unfiltered_expired_is_manual(self):
        """A bare run never deletes; without --owner/--task-id even an expired tree is manual."""
        path = self.create("TASK-A", "owner-a")
        self.expire(path)

        output = self.sweep()

        self.assertEqual(output["mode"], "dry_run")
        self.assertEqual(output["summary"], {"eligible": 0, "removed": 0, "failed": 0, "manual": 1, "keep": 0})
        self.assertEqual(self.statuses(output)[path.name], ("manual", "owner_and_task_required"))
        self.assertTrue(path.exists())

    def test_apply_removes_only_matching_owner_task_and_expired(self):
        """The sweep removes exactly one tree: right owner, right task, past TTL."""
        eligible = self.create("TASK-A", "owner-a")
        other_owner = self.create("TASK-A", "owner-b")
        other_task = self.create("TASK-B", "owner-a")
        fresh = self.create("TASK-A", "owner-a")
        for path in (eligible, other_owner, other_task):
            self.expire(path)
        unmarked = self.root / "unmarked"
        unmarked.mkdir()
        (unmarked / "keep").write_text("keep", encoding="utf-8")

        dry = self.sweep("--owner", "owner-a", "--task-id", "TASK-A")
        self.assertEqual(self.statuses(dry)[eligible.name],
                         ("would_remove", "owned_by_requested_owner_task_and_expired"))
        self.assertEqual(self.statuses(dry)[other_owner.name], ("manual", "owner_mismatch"))
        self.assertEqual(self.statuses(dry)[other_task.name], ("manual", "task_mismatch"))
        self.assertEqual(self.statuses(dry)[fresh.name], ("manual", "not_expired"))
        self.assertEqual(self.statuses(dry)[unmarked.name][0], "manual")
        self.assertTrue(eligible.exists())

        applied = self.sweep("--owner", "owner-a", "--task-id", "TASK-A", "--apply")

        self.assertEqual(applied["mode"], "apply")
        self.assertEqual(applied["summary"]["removed"], 1)
        self.assertEqual(applied["summary"]["failed"], 0)
        self.assertEqual(self.statuses(applied)[eligible.name], ("removed", "removed"))
        self.assertFalse(eligible.exists())
        self.assertNotIn(str(eligible), self.registered())
        for path in (other_owner, other_task, fresh, unmarked):
            self.assertTrue(path.exists(), path)
        self.assertTrue((unmarked / "keep").exists())
        self.assertIn(str(other_owner), self.registered())

    def test_apply_revalidates_owner_and_ttl_from_a_fresh_marker(self):
        """A marker changed after the dry-run is not deleted by a later --apply."""
        path = self.create("TASK-A", "owner-a")
        self.expire(path)
        plan = self.sweep("--owner", "owner-a", "--task-id", "TASK-A")
        self.assertEqual(self.statuses(plan)[path.name][0], "would_remove")

        marker = self.marker(path)
        marker["owner"] = "owner-b"
        self.write_marker(path, marker)
        changed = self.sweep("--owner", "owner-a", "--task-id", "TASK-A", "--apply")
        self.assertEqual(self.statuses(changed)[path.name], ("manual", "owner_mismatch"))
        self.assertEqual(changed["summary"]["removed"], 0)
        self.assertTrue(path.exists())

        # Restore the owner but make the TTL fresh: still not removable.
        marker = self.marker(path)
        marker["owner"] = "owner-a"
        marker["created_at"] = kc.vw._iso(kc.vw._utc_now())
        self.write_marker(path, marker)
        fresh = self.sweep("--owner", "owner-a", "--task-id", "TASK-A", "--apply")
        self.assertEqual(self.statuses(fresh)[path.name], ("manual", "not_expired"))
        self.assertTrue(path.exists())

    def test_revalidation_helper_refuses_wrong_owner_task_and_unexpired(self):
        """The pre-removal gate itself re-checks owner, task and TTL."""
        path = self.create("TASK-A", "owner-a")
        self.expire(path)
        kc._revalidate_verify_item(str(path), "owner-a", "TASK-A")

        marker = self.marker(path)
        marker["owner"] = "owner-b"
        self.write_marker(path, marker)
        with self.assertRaisesRegex(kc.VerifyRevalidationError, "owner_mismatch"):
            kc._revalidate_verify_item(str(path), "owner-a", "TASK-A")

        marker["owner"] = "owner-a"
        marker["task_id"] = "TASK-B"
        self.write_marker(path, marker)
        with self.assertRaisesRegex(kc.VerifyRevalidationError, "task_mismatch"):
            kc._revalidate_verify_item(str(path), "owner-a", "TASK-A")

        marker["task_id"] = "TASK-A"
        marker["created_at"] = kc.vw._iso(kc.vw._utc_now())
        self.write_marker(path, marker)
        with self.assertRaisesRegex(kc.VerifyRevalidationError, "not_expired"):
            kc._revalidate_verify_item(str(path), "owner-a", "TASK-A")

    def test_invalid_ttl_and_non_directory_are_manual(self):
        path = self.create("TASK-A", "owner-a")
        self.expire(path)
        marker = self.marker(path)
        marker["ttl_hours"] = "1"
        self.write_marker(path, marker)
        (self.root / "ordinary-file").write_text("keep", encoding="utf-8")
        result = self.sweep("--owner", "owner-a", "--task-id", "TASK-A", "--apply")
        self.assertEqual(self.statuses(result)[path.name], ("manual", "invalid_marker"))
        self.assertEqual(self.statuses(result)["ordinary-file"], ("manual", "not_directory"))
        self.assertTrue(path.exists())

    def test_marker_change_inside_removal_is_refused(self):
        path = self.create("TASK-A", "owner-a")
        self.expire(path)
        original = kc.vw.registered_worktrees

        def change_marker(repo):
            result = original(repo)
            marker = self.marker(path)
            marker["created_at"] = kc.vw._iso(kc.vw._utc_now())
            self.write_marker(path, marker)
            return result

        options = kc.parse_verify_options(["--root", str(self.root), "--owner", "owner-a",
                                           "--task-id", "TASK-A", "--apply"])
        with mock.patch.object(kc.vw, "registered_worktrees", side_effect=change_marker):
            result = kc.verify_worktrees(options)
        self.assertEqual(result["summary"]["removed"], 0)
        self.assertTrue(path.exists())

    def test_apply_requires_both_owner_and_task(self):
        """--apply with a missing filter is a usage error (64) and deletes nothing."""
        path = self.create("TASK-A", "owner-a")
        self.expire(path)
        for extra in (["--apply"], ["--apply", "--owner", "owner-a"]):
            result = self.cleanup(*extra)
            self.assertEqual(result.returncode, 64, result.stderr)
            self.assertIn("usage error", result.stderr)
            self.assertTrue(path.exists())

    def test_sweep_has_no_ledger_authorization_flags(self):
        """The isolated subcommand rejects ledger flags instead of consuming an AUTH."""
        path = self.create("TASK-A", "owner-a")
        self.expire(path)
        result = self.cleanup("--apply", "--owner", "owner-a", "--task-id", "TASK-A",
                              "--auth", "AUTH-X", "--snapshot-commit", "deadbeef")
        self.assertEqual(result.returncode, 64, result.stderr)
        self.assertTrue(path.exists())

    def test_dirty_eligible_tree_is_reported_failed_and_preserved(self):
        """The existing primitive's refusal is surfaced as exit 1, not force-deleted."""
        path = self.create("TASK-A", "owner-a")
        self.expire(path)
        (path / "untracked").write_text("keep", encoding="utf-8")

        result = self.cleanup("--owner", "owner-a", "--task-id", "TASK-A", "--apply")

        self.assertEqual(result.returncode, 1, result.stderr)
        output = json.loads(result.stdout)
        self.assertEqual(self.statuses(output)[path.name], ("failed", "remove_refused"))
        self.assertTrue((path / "untracked").exists())
        self.assertTrue((path / MARKER).exists())


if __name__ == "__main__":
    unittest.main()