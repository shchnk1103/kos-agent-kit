"""Verification cleanup safety tests using only disposable repositories."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
CLEANUP = ROOT / "scripts" / "kos_cleanup.py"
VERIFY = ROOT / "scripts" / "kos_verify_worktree.py"
sys.path.insert(0, str(ROOT / "scripts"))
import kos_cleanup as kc

# A records-root template: every non-template .md under the root is read as a
# kos-record envelope, so a ledger row is one fenced JSON object.
LEDGER_RECORD = """# ledger record

```kos-record
{
  "record_id": "%s",
  "record_type": "assignment",
  "extensions": {
    "kos.resource-ledger": {
      "version": "1.0",
      "rows": [{"res_id": "RES-1", "action": "cleanup", "locator": "%s", "state": "live"}]
    }
  }
}
```
"""

PROFILE = """{
  "version": 2,
  "project": {"name": "test", "repository": "test"},
  "record_envelopes": {
    "mode": "advisory",
    "supported_schema": {"major": 1, "minor": 0},
    "record_roots": ["records"],
    "include": ["**/*.md"],
    "exclude": [],
    "legacy_yaml_policy": "ignored",
    "intra_record_mirrors": "required",
    "cross_document_mirrors": "off"
  }
}
"""


class VerificationCleanupSafetyTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="kos-cleanup-test-", dir=str(Path.home()))
        self.base = Path(self.temp.name)
        self.repo = self.base / "repo"
        self.repo.mkdir()
        self.root = self.base / "trees"
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.email", "test@example.invalid")
        self.git("config", "user.name", "Test")
        (self.repo / ".gitignore").write_text("*.ignored\n", encoding="utf-8")
        self.git("add", ".gitignore")
        self.git("commit", "-qm", "initial")
        # Every test needs one matching expired marker; most also need a Profile
        # with an empty records root so the ledger check is decidable and empty.
        self.write_profile()
        result = self.command(VERIFY, "create", "--repo", str(self.repo), "--root", str(self.root),
                              "--owner", "owner-a", "--task-id", "TASK-A", "--purpose", "test")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.tree = Path(result.stdout.strip())
        self.marker = self.tree / ".kos-verify-owner"
        marker = json.loads(self.marker.read_text())
        marker.update(created_at="2020-01-01T00:00:00Z", ttl_hours=1)
        self.marker.write_text(json.dumps(marker))

    def tearDown(self):
        self.temp.cleanup()

    # -- fixtures -----------------------------------------------------------
    def git(self, *args):
        return subprocess.run(["git", "-C", str(self.repo), *args], check=True, capture_output=True, text=True)

    def command(self, script, *args):
        return subprocess.run([sys.executable, "-I", str(script), *args], capture_output=True, text=True, timeout=120)

    def sweep(self, *extra):
        return self.command(CLEANUP, "verify-worktrees", "--root", str(self.root),
                            "--owner", "owner-a", "--task-id", "TASK-A", *extra)

    def write_profile(self, roots=("records",)):
        (self.repo / ".kos").mkdir(exist_ok=True)
        (self.repo / ".kos" / "project.json").write_text(
            json.dumps({
                "version": 2,
                "project": {"name": "test", "repository": "test"},
                "record_envelopes": {
                    "mode": "advisory",
                    "supported_schema": {"major": 1, "minor": 0},
                    "record_roots": list(roots),
                    "include": ["**/*.md"],
                    "exclude": [],
                    "legacy_yaml_policy": "ignored",
                    "intra_record_mirrors": "required",
                    "cross_document_mirrors": "off",
                },
            })
        )
        for root in roots:
            (self.repo / root).mkdir(exist_ok=True)

    def write_ledger_row(self, locator, record_id="ASGN-1", root="records"):
        directory = self.repo / root
        directory.mkdir(exist_ok=True)
        (directory / (record_id + ".md")).write_text(LEDGER_RECORD % (record_id, locator), encoding="utf-8")

    # -- dry run and the three refusals -------------------------------------
    def test_matching_expired_marker_would_remove_in_dry_run(self):
        result = self.sweep()
        self.assertEqual(result.returncode, 0, result.stderr)
        row = json.loads(result.stdout)["items"][0]
        self.assertEqual((row["status"], row["reason"]), ("would_remove", "owned_by_requested_owner_task_and_expired"))
        self.assertTrue(self.tree.exists())
        self.assertTrue(self.marker.exists())

    def test_apply_removes_matching_expired_marker_and_git_registration(self):
        result = self.sweep("--apply")
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report["summary"]["removed"], 1)
        self.assertEqual(report["items"][0]["status"], "removed")
        self.assertFalse(self.tree.exists())
        self.assertNotIn(str(self.tree), self.git("worktree", "list", "--porcelain").stdout)

    def test_another_owner_task_or_not_expired_stays_manual(self):
        for owner, task in (("owner-b", "TASK-A"), ("owner-a", "TASK-B")):
            result = self.command(CLEANUP, "verify-worktrees", "--root", str(self.root),
                                  "--owner", owner, "--task-id", task, "--apply")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue(self.tree.exists())
        # An unexpired marker: restore the creation time before sweeping.
        marker = json.loads(self.marker.read_text())
        marker.update(created_at="2099-01-01T00:00:00Z", ttl_hours=1)
        self.marker.write_text(json.dumps(marker))
        result = self.sweep("--apply")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["items"][0]["reason"], "not_expired")
        self.assertTrue(self.tree.exists())

    def test_ledger_member_is_manual_and_survives_apply(self):
        self.write_ledger_row(str(self.tree))
        result = self.sweep()
        row = json.loads(result.stdout)["items"][0]
        self.assertEqual((row["status"], row["reason"]), ("manual", "ledger_member"))
        result = self.sweep("--apply")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(self.tree.exists())
        self.assertIn(str(self.tree), self.git("worktree", "list", "--porcelain").stdout)

    def test_records_root_unreadable_fails_closed(self):
        self.write_ledger_row(str(self.tree))
        # A symlinked record file makes load_records_checked report
        # record_unreadable; the candidate must fall back to manual.
        (self.repo / "records" / "ASGN-2.md").symlink_to(self.repo / "records" / "ASGN-1.md")
        result = self.sweep("--apply")
        self.assertEqual(result.returncode, 0, result.stderr)
        row = json.loads(result.stdout)["items"][0]
        self.assertEqual((row["status"], row["reason"]), ("manual", "records_unreadable"))
        self.assertTrue(self.tree.exists())

    def test_missing_profile_makes_apply_fail_closed(self):
        (self.repo / ".kos" / "project.json").unlink()
        result = self.sweep("--apply")
        self.assertEqual(result.returncode, 0, result.stderr)
        row = json.loads(result.stdout)["items"][0]
        self.assertEqual((row["status"], row["reason"]), ("manual", "records_unreadable"))
        self.assertTrue(self.tree.exists())

    # -- the removal primitive keeps its own guards -------------------------
    def test_invalid_marker_and_non_directory_are_manual(self):
        marker = json.loads(self.marker.read_text())
        marker["ttl_hours"] = "1"
        self.marker.write_text(json.dumps(marker))
        (self.root / "ordinary-file").write_text("keep")
        result = self.sweep()
        rows = {row["name"]: row for row in json.loads(result.stdout)["items"]}
        self.assertEqual(rows[self.tree.name]["reason"], "invalid_marker")
        self.assertEqual(rows["ordinary-file"]["reason"], "not_directory")

    def test_ignored_file_is_preserved_by_removal_primitive(self):
        ignored = self.tree / "valuable.ignored"
        ignored.write_text("preserve")
        result = self.command(VERIFY, "remove", str(self.tree), "--root", str(self.root),
                              "--owner", "owner-a", "--task-id", "TASK-A")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("ignored files", result.stderr)
        self.assertEqual(ignored.read_text(), "preserve")
        self.assertTrue(self.marker.exists())

    def test_failed_ignored_probe_refuses_removal(self):
        original = kc.vw.git
        def failing_probe(repo, *args):
            if args[:2] == ("ls-files", "--others"):
                return subprocess.CompletedProcess(args, 1, "", "probe failed")
            return original(repo, *args)
        import argparse
        args = argparse.Namespace(root=str(self.root), owner="owner-a", task_id="TASK-A",
                                  path=str(self.tree), repo=None, json=True)
        with mock.patch.object(kc.vw, "git", side_effect=failing_probe):
            with self.assertRaisesRegex(kc.vw.VerifyError, "cannot inspect ignored files"):
                kc.vw.cmd_remove(args)
        self.assertTrue(self.marker.exists())

    # -- CLI surface ---------------------------------------------------------
    def test_apply_needs_both_filters_and_rejects_ledger_flags(self):
        missing = self.command(CLEANUP, "verify-worktrees", "--root", str(self.root), "--apply")
        self.assertEqual(missing.returncode, 64)
        flags = self.sweep("--apply", "--auth", "AUTH-X")
        self.assertEqual(flags.returncode, 64)
        self.assertTrue(self.tree.exists())

    def test_explicit_records_root_overrides_profile(self):
        # --records-root points at a directory inside the marker repository
        # whose ledger row locates the candidate: even without a Profile, the
        # sweep must refuse to delete (an outside root fails closed instead).
        (self.repo / ".kos" / "project.json").unlink()
        records = self.repo / "extra-records"
        records.mkdir()
        (records / "ASGN-9.md").write_text(LEDGER_RECORD % ("ASGN-9", str(self.tree)), encoding="utf-8")
        result = self.sweep("--records-root", "extra-records", "--apply")
        self.assertEqual(result.returncode, 0, result.stderr)
        row = json.loads(result.stdout)["items"][0]
        self.assertEqual((row["status"], row["reason"]), ("manual", "ledger_member"))
        self.assertTrue(self.tree.exists())


if __name__ == "__main__":
    unittest.main()
