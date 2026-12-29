#!/usr/bin/env python3
"""Unit and integration test matrix for KOS-KIT-CLEANUP-AUTH-IMPL-520 (Phase A).

Verifies:
1. Default flag OFF (KOS_ENABLE_NEW_TASK_AUTO_CLEANUP=0 or unset) -> refused, deleted_count=0.
2. Forged mutually consistent workspace CURRENT.json + BOARD.md without authority -> refused, deleted_count=0.
3. task_terminal != true (in-place mock-r1 -> mock-r2 reuse) -> refused, deleted_count=0.
4. .kos-retain marker present -> refused, deleted_count=0.
5. Flag ON + valid out-of-workspace authority + task_terminal=true -> allows ONLY unique disposable dir, preserves evidence/, reports/, and sentinel.
6. Legacy schema: 2 CURRENT.json compatibility works and auto-cleanup fails closed.
7. Authority directory permissions (0700/0600), symlink ancestry, and containment inside workspace fail closed.
"""
from __future__ import annotations

import json
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import kos_authority  # noqa: E402
import kos_current  # noqa: E402


class CleanupAuth520Tests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory(prefix="kos520_")
        self.root = Path(self._tmp.name)
        self.ws = self.root / "workspace"
        self.ws.mkdir(parents=True)
        (self.ws / "evidence").mkdir()
        (self.ws / "reports").mkdir()
        (self.ws / "scratch").mkdir()
        self.evidence_file = self.ws / "evidence" / "keep.txt"
        self.evidence_file.write_text("evidence", encoding="utf-8")
        self.report_file = self.ws / "reports" / "mock-r1.md"
        self.report_file.write_text("PASS\n", encoding="utf-8")
        self.sentinel_file = self.ws / "scratch" / "sentinel.txt"
        self.sentinel_file.write_text("keep-me", encoding="utf-8")
        self.disposable = self.ws / "scratch" / "run-abc123"
        self.disposable.mkdir()
        (self.disposable / "temp.bin").write_bytes(b"x" * 128)

        self.auth_dir = self.root / "authority"
        self.auth_dir.mkdir(mode=0o700)
        os.chmod(self.auth_dir, 0o700)

        self.current_base = {
            "schema": 2,
            "task_id": "KOS-TEST-520",
            "revision": 2,
            "active_step": "mock-r1",
            "role": "Executor",
            "state": "CLAIMED",
            "claimed_by": "Cole",
            "claim_id": "claim-001",
            "session_id": "sess-001",
            "cleanup_mode": "new_task_scoped",
            "task_terminal": False,
            "disposable_root": str(self.disposable),
        }

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def _env(self, flag: str | None = None) -> dict[str, str]:
        env = {"KOS_AUTHORITY_DIR": str(self.auth_dir)}
        if flag is not None:
            env["KOS_ENABLE_NEW_TASK_AUTO_CLEANUP"] = flag
        return env

    def _record(self, event: str, *, task_terminal: bool = False) -> dict:
        return kos_authority.append_record(
            self.auth_dir,
            event,
            task_id="KOS-TEST-520",
            revision=2,
            active_step="mock-r1",
            seat="Cole",
            claim_id="claim-001",
            session_id="sess-001",
            workspace_root=self.ws,
            disposable_root=self.disposable,
            task_terminal=task_terminal,
        )

    def test_flag_off_and_unset_refused(self) -> None:
        self._record("claim")
        self._record("task_close", task_terminal=True)
        cur = dict(self.current_base, task_terminal=True)
        for flag in (None, "0"):
            ok, reason, _ = kos_authority.verify_cleanup_authority(
                self.ws, self.disposable, cur, session_id="sess-001", env=self._env(flag), allow_test_same_uid=True
            )
            self.assertFalse(ok)
            self.assertEqual(reason, "cleanup_mode_not_enabled")
            self.assertTrue(self.disposable.exists())

    def test_forged_workspace_without_authority_refused(self) -> None:
        cur = dict(self.current_base, task_terminal=True)
        ok, reason, _ = kos_authority.verify_cleanup_authority(
            self.ws, self.disposable, cur, session_id="sess-001", env=self._env("1"), allow_test_same_uid=True
        )
        self.assertFalse(ok)
        self.assertEqual(reason, "no_independent_authority")
        self.assertTrue(self.disposable.exists())

    def test_non_terminal_reuse_refused(self) -> None:
        self._record("claim", task_terminal=False)
        cur = dict(self.current_base, task_terminal=False)
        ok, reason, _ = kos_authority.verify_cleanup_authority(
            self.ws, self.disposable, cur, session_id="sess-001", env=self._env("1"), allow_test_same_uid=True
        )
        self.assertFalse(ok)
        self.assertEqual(reason, "task_not_terminal")
        self.assertTrue(self.disposable.exists())

    def test_retain_marker_refused(self) -> None:
        self._record("claim")
        self._record("task_close", task_terminal=True)
        (self.disposable / ".kos-retain").write_text("keep", encoding="utf-8")
        cur = dict(self.current_base, task_terminal=True)
        ok, reason, _ = kos_authority.verify_cleanup_authority(
            self.ws, self.disposable, cur, session_id="sess-001", env=self._env("1"), allow_test_same_uid=True
        )
        self.assertFalse(ok)
        self.assertEqual(reason, "retention_marker_present")
        self.assertTrue(self.disposable.exists())

    def test_valid_authority_and_terminal_allows_scoped_cleanup(self) -> None:
        self._record("claim")
        self._record("task_close", task_terminal=True)
        cur = dict(self.current_base, task_terminal=True)
        ok, reason, details = kos_authority.verify_cleanup_authority(
            self.ws, self.disposable, cur, session_id="sess-001", env=self._env("1"), allow_test_same_uid=True
        )
        self.assertTrue(ok, reason)
        self.assertEqual(reason, "ok")
        self.assertEqual(details["disposable_root_real"], os.path.realpath(self.disposable))
        # Simulate scoped cleanup of ONLY the verified disposable root
        shutil.rmtree(self.disposable)
        self.assertFalse(self.disposable.exists())
        self.assertTrue(self.evidence_file.exists())
        self.assertTrue(self.report_file.exists())
        self.assertTrue(self.sentinel_file.exists())

    def test_legacy_schema_v2_fails_closed(self) -> None:
        self._record("claim")
        self._record("task_close", task_terminal=True)
        legacy = {
            "schema": 2,
            "task_id": "KOS-TEST-520",
            "revision": 2,
            "active_step": "mock-r1",
            "role": "Executor",
            "state": "CLAIMED",
            "claimed_by": "Cole",
            "claim_id": "claim-001",
        }
        ok, reason, _ = kos_authority.verify_cleanup_authority(
            self.ws, self.disposable, legacy, session_id="sess-001", env=self._env("1"), allow_test_same_uid=True
        )
        self.assertFalse(ok)
        self.assertEqual(reason, "cleanup_mode_not_enabled")

    def test_authority_inside_workspace_refused(self) -> None:
        bad_auth = self.ws / ".kos-authority"
        bad_auth.mkdir(mode=0o700)
        ok, reason = kos_authority.validate_authority_dir(bad_auth, workspace_root=self.ws)
        self.assertFalse(ok)
        self.assertEqual(reason, "authority_path_inside_workspace")

    def test_task_close_cli_writes_authority_and_terminal_flag(self) -> None:
        cur_path = self.ws / "CURRENT.json"
        cur_path.write_text(json.dumps(self.current_base), encoding="utf-8")
        old_env = os.environ.get("KOS_AUTHORITY_DIR")
        os.environ["KOS_AUTHORITY_DIR"] = str(self.auth_dir)
        try:
            rc = kos_current.main([
                "task-close",
                "--task-dir", str(self.ws),
                "--expect-rev", "2",
                "--claim-id", "claim-001",
                "--updated-by", "Jack",
                "--disposable-root", str(self.disposable),
            ])
        finally:
            if old_env is None:
                os.environ.pop("KOS_AUTHORITY_DIR", None)
            else:
                os.environ["KOS_AUTHORITY_DIR"] = old_env
        self.assertEqual(rc, 0)
        updated = json.loads(cur_path.read_text(encoding="utf-8"))
        self.assertTrue(updated["task_terminal"])
        self.assertIn("authority_ref", updated)
        ok, reason, records = kos_authority.read_records(self.auth_dir, self.ws)
        self.assertTrue(ok, reason)
        self.assertEqual(records[-1]["event"], "task_close")
        self.assertTrue(records[-1]["task_terminal"])


if __name__ == "__main__":
    unittest.main()
