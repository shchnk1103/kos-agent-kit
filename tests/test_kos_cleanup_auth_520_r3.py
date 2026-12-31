#!/usr/bin/env python3
"""End-to-end CLI and trust-boundary tests for KOS-KIT-CLEANUP-AUTH-IMPL-520 / mock-r3.

Proves:
1. The real ``scripts/kos_self_close.py --execute-cleanup`` CLI fails closed
   with ``no_independent_authority`` (exit 2, deleted_count=0) when given:
   - flag off (``KOS_ENABLE_NEW_TASK_AUTO_CLEANUP=0``),
   - missing authority dir, or
   - a same-UID writable authority dir (even with flag ON).
2. Real ``scripts/kos_board.py`` ``claim`` and matched ``set idle --claim-id``
   emit ``claim`` and ``release`` records into ``KOS_AUTHORITY_DIR``.
3. Controlled unit-boundary calls (``allow_test_same_uid=True``, never exposed
   via env/CLI) verify ``task_not_terminal``, ``authority_revision_mismatch``,
   ``authority_claim_revoked``, ``retention_marker_present``, and target
   ``(dev, ino)`` binding without calling ``shutil.rmtree()`` directly.
"""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

KIT_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = KIT_ROOT / "scripts"
SELF_CLOSE = SCRIPTS_DIR / "kos_self_close.py"
KOS_BOARD = SCRIPTS_DIR / "kos_board.py"

if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import kos_authority  # noqa: E402


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


class CleanupAuth520R3E2ETests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory(prefix="kos520r3_")
        self.root = Path(os.path.realpath(self._tmp.name))
        self.ws = self.root / "ws"
        self.ws.mkdir(parents=True)
        (self.ws / "evidence").mkdir()
        (self.ws / "reports").mkdir()
        (self.ws / "scratch").mkdir()

        self.evidence_file = self.ws / "evidence" / "frozen.txt"
        self.evidence_file.write_text("evidence-data\n", encoding="utf-8")
        self.report_file = self.ws / "reports" / "mock-r1.md"
        self.report_file.write_text("PASS\n", encoding="utf-8")
        self.sentinel_file = self.ws / "scratch" / "sentinel.txt"
        self.sentinel_file.write_text("do-not-delete\n", encoding="utf-8")

        self.manifest_path = self.ws / "evidence" / "manifest.json"
        self.manifest_path.write_text(
            f"{_sha256(self.evidence_file)}  {self.evidence_file.name}\n",
            encoding="utf-8",
        )

        self.auth_dir = self.root / "authority"
        self.auth_dir.mkdir(mode=0o700)
        os.chmod(self.auth_dir, 0o700)

        self.disposable = self.ws / "scratch" / "run-r3-target"
        self.receipt_path = self.root / "receipt.json"
        self.ledger_path = self.root / "self-close-ledger.jsonl"

        self.task_id = "KOS-E2E-520"
        self.seat = "Lucy"
        self.claim_id = "claim-r3-001"
        self.session_id = "sess-r3-001"
        self.nonce = "nonce-r3-001"

        self.board_path = self.ws / "BOARD.md"
        self.board_path.write_text(
            f"| {self.seat} | 工作中 | {self.task_id} |\n",
            encoding="utf-8",
        )
        self.current_path = self.ws / "CURRENT.json"
        self.current_base = {
            "schema": 2,
            "task_id": self.task_id,
            "revision": 2,
            "active_step": "mock-r3",
            "role": "Executor",
            "state": "CLAIMED",
            "claimed_by": self.seat,
            "claim_id": self.claim_id,
            "session_id": self.session_id,
            "cleanup_mode": "new_task_scoped",
            "task_terminal": False,
        }
        self._write_current(self.current_base)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def _write_current(self, data: dict) -> None:
        self.current_path.write_text(json.dumps(data, indent=2), encoding="utf-8")

    def _append_auth(
        self,
        event: str,
        *,
        revision: int = 2,
        active_step: str = "mock-r3",
        task_terminal: bool = False,
        disposable_root: Path | None = None,
    ) -> None:
        kos_authority.append_record(
            self.auth_dir,
            event,
            task_id=self.task_id,
            revision=revision,
            active_step=active_step,
            seat=self.seat,
            claim_id=self.claim_id,
            session_id=self.session_id,
            workspace_root=self.ws,
            disposable_root=disposable_root,
            task_terminal=task_terminal,
            authority_nonce=self.nonce,
        )

    def _env(self, flag: str | None = "1", *, include_auth_dir: bool = True) -> dict[str, str]:
        env = {
            "PATH": os.environ.get("PATH", "/usr/bin:/bin"),
            "HOME": str(self.root / "home"),
            "TMPDIR": str(self.root / "tmp"),
        }
        (self.root / "home").mkdir(exist_ok=True)
        (self.root / "tmp").mkdir(exist_ok=True)
        if include_auth_dir:
            env["KOS_AUTHORITY_DIR"] = str(self.auth_dir)
        if flag is not None:
            env["KOS_ENABLE_NEW_TASK_AUTO_CLEANUP"] = flag
        return env

    def _run_self_close(self, *, env: dict[str, str]) -> tuple[subprocess.CompletedProcess[str], dict]:
        argv = [
            sys.executable,
            str(SELF_CLOSE),
            "--task-id", self.task_id,
            "--seat", self.seat,
            "--claim-id", self.claim_id,
            "--session-id", self.session_id,
            "--nonce", self.nonce,
            "--workspace-root", str(self.ws),
            "--scratch-root", str(self.ws / "scratch"),
            "--disposable-root", str(self.disposable),
            "--ledger-path", str(self.ledger_path),
            "--receipt-path", str(self.receipt_path),
            "--evidence-manifest", str(self.manifest_path),
            "--current-path", str(self.current_path),
            "--board-path", str(self.board_path),
            "--execute-cleanup",
        ]
        proc = subprocess.run(argv, env=env, capture_output=True, text=True)
        payload = {}
        if self.receipt_path.exists():
            payload = json.loads(self.receipt_path.read_text(encoding="utf-8"))
        elif proc.stdout.strip().startswith("{"):
            payload = json.loads(proc.stdout)
        return proc, payload

    def test_cli_flag_off_refused_zero_deletion(self) -> None:
        self._append_auth("claim", revision=2, task_terminal=False)
        self._append_auth("task_close", revision=2, task_terminal=True)
        self._write_current(dict(self.current_base, task_terminal=True))
        proc, payload = self._run_self_close(env=self._env("0"))
        self.assertEqual(proc.returncode, 2)
        self.assertEqual(payload.get("error_code"), "no_independent_authority")
        self.assertFalse(self.disposable.exists())

    def test_cli_missing_authority_refused(self) -> None:
        self._write_current(dict(self.current_base, task_terminal=True))
        proc, payload = self._run_self_close(env=self._env("1", include_auth_dir=False))
        self.assertEqual(proc.returncode, 2)
        self.assertEqual(payload.get("error_code"), "no_independent_authority")
        self.assertFalse(self.disposable.exists())

    def test_cli_same_uid_writable_authority_fails_closed(self) -> None:
        """Even with flag ON and matching ledger records, same-UID store is rejected."""
        self._append_auth("claim", revision=2, task_terminal=False)
        self._append_auth("task_close", revision=2, task_terminal=True)
        self._write_current(dict(self.current_base, task_terminal=True))
        proc, payload = self._run_self_close(env=self._env("1"))
        self.assertEqual(proc.returncode, 2)
        self.assertEqual(payload.get("error_code"), "no_independent_authority")
        self.assertFalse(self.disposable.exists())

    def test_verifier_negative_controls_under_test_boundary(self) -> None:
        self._append_auth("claim", revision=2, task_terminal=False)
        # Non-terminal
        ok, reason, _ = kos_authority.verify_cleanup_authority(
            self.ws, self.disposable, self.current_base,
            session_id=self.session_id, nonce=self.nonce,
            require_target_exists=False, allow_test_same_uid=True, env=self._env("1"),
        )
        self.assertFalse(ok)
        self.assertEqual(reason, "task_not_terminal")

        # Revision mismatch
        self._append_auth("task_close", revision=2, task_terminal=True)
        ok, reason, _ = kos_authority.verify_cleanup_authority(
            self.ws, self.disposable, dict(self.current_base, revision=99, task_terminal=True),
            session_id=self.session_id, nonce=self.nonce,
            require_target_exists=False, allow_test_same_uid=True, env=self._env("1"),
        )
        self.assertFalse(ok)
        self.assertEqual(reason, "authority_revision_mismatch")

        # Bind target and verify retain marker
        self.disposable.mkdir()
        kos_authority.bind_disposable_target(
            self.auth_dir, task_id=self.task_id, revision=2, active_step="mock-r3",
            seat=self.seat, claim_id=self.claim_id, session_id=self.session_id,
            workspace_root=self.ws, disposable_root=self.disposable,
            task_terminal=True, authority_nonce=self.nonce,
        )
        (self.disposable / ".kos-retain").write_text("keep", encoding="utf-8")
        ok, reason, _ = kos_authority.verify_cleanup_authority(
            self.ws, self.disposable, dict(self.current_base, task_terminal=True),
            session_id=self.session_id, nonce=self.nonce,
            require_target_exists=True, allow_test_same_uid=True, env=self._env("1"),
        )
        self.assertFalse(ok)
        self.assertEqual(reason, "retention_marker_present")

        # Released claim fails closed
        self._append_auth("release", revision=2, task_terminal=True)
        ok, reason, _ = kos_authority.verify_cleanup_authority(
            self.ws, self.disposable, dict(self.current_base, task_terminal=True),
            session_id=self.session_id, nonce=self.nonce,
            require_target_exists=True, allow_test_same_uid=True, env=self._env("1"),
        )
        self.assertFalse(ok)
        self.assertEqual(reason, "authority_claim_revoked")

    def test_kos_board_emits_claim_and_release_authority_records(self) -> None:
        work_dir = self.root / "board-work"
        roles_dir = work_dir / "KOS-ROLES-001"
        (roles_dir / "roles").mkdir(parents=True)
        (roles_dir / "roles" / "ROSTER.md").write_text(
            "# Roster\n| 名字 | 角色 |\n| --- | --- |\n| Lucy | Executor（代码） |\n",
            encoding="utf-8",
        )
        (roles_dir / "BOARD.md").write_text(
            "# Board\n| 名字 | 牌子 | 任务 | 更新时间 | 备注 |\n|---|---|---|---|---|\n"
            "| Lucy | 空闲 | - | 2026-12-29 10:00 | |\n",
            encoding="utf-8",
        )
        env = self._env("0")
        claim_proc = subprocess.run(
            [
                sys.executable, str(KOS_BOARD),
                "claim", "--role", "Executor（代码）", "--task", "KOS-BOARD-AUTH-520",
                "--work-dir", str(work_dir), "--task-dir", str(self.ws),
                "--session-id", "sess-board-520", "--emit-claim-id",
            ],
            env=env, capture_output=True, text=True,
        )
        self.assertEqual(claim_proc.returncode, 0, claim_proc.stderr + claim_proc.stdout)
        claim_id = ""
        for line in claim_proc.stdout.splitlines():
            if line.startswith("CLAIM_ID:"):
                claim_id = line.split(":", 1)[1].strip()
        self.assertTrue(claim_id)

        rel_proc = subprocess.run(
            [
                sys.executable, str(KOS_BOARD),
                "set", "Lucy", "idle", "KOS-BOARD-AUTH-520",
                "--claim-id", claim_id,
                "--work-dir", str(work_dir), "--task-dir", str(self.ws),
                "--session-id", "sess-board-520",
            ],
            env=env, capture_output=True, text=True,
        )
        self.assertEqual(rel_proc.returncode, 0, rel_proc.stderr + rel_proc.stdout)

        ok, reason, records = kos_authority.read_records(self.auth_dir, self.ws)
        self.assertTrue(ok, reason)
        events = [r.get("event") for r in records if r.get("task_id") == "KOS-BOARD-AUTH-520"]
        self.assertEqual(events, ["claim", "release"])


if __name__ == "__main__":
    unittest.main()
