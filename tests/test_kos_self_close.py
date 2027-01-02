from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "kos_self_close.py"


def sha256_of(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


class KosSelfCloseTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.base = Path(self._tmp.name)
        self.ws = self.base / "ws"
        self.scratch = self.ws / "scratch"
        self.evidence_dir = self.ws / "evidence"
        self.ws.mkdir()
        self.scratch.mkdir()
        self.evidence_dir.mkdir()
        self.ev_file = self.evidence_dir / "summary.txt"
        self.ev_file.write_text("ok-evidence\n", encoding="utf-8")
        self.manifest = self.evidence_dir / "SHA256SUMS"
        self.manifest.write_text(f"{sha256_of(self.ev_file)}  summary.txt\n", encoding="utf-8")
        (self.ws / "CURRENT.json").write_text(
            json.dumps({
                "schema": 2,
                "task_id": "TEST-TASK-480",
                "state": "CLAIMED",
                "claimed_by": "Cole",
                "claim_id": "claim123456",
                "session_id": "sess123456",
                "badge_claimed_by": "Cole",
            }),
            encoding="utf-8",
        )
        (self.ws / "BOARD.md").write_text(
            "Cole   工作中  TEST-TASK-480 2026-12-29 10:00\n",
            encoding="utf-8",
        )

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def _run(self, extra: list[str], cmd: list[str] | None = None) -> subprocess.CompletedProcess[str]:
        full = [
            sys.executable,
            str(SCRIPT),
            "--task-id", "TEST-TASK-480",
            "--seat", "Cole",
            "--claim-id", "claim123456",
            "--session-id", "sess123456",
            "--workspace-root", str(self.ws),
            "--scratch-root", str(self.scratch),
            *extra,
        ]
        if cmd:
            full.extend(["--", *cmd])
        return subprocess.run(full, capture_output=True, text=True)

    def test01_default_dry_run_deletes_nothing(self) -> None:
        disp = self.scratch / "disp-dry"
        res = self._run(
            ["--disposable-root", str(disp), "--evidence-manifest", str(self.manifest)],
            [sys.executable, "-c", "import os,pathlib; pathlib.Path(os.environ['KOS_SELF_CLOSE_ROOT'],'a.tmp').write_text('hello')"],
        )
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        data = json.loads(res.stdout)
        self.assertEqual(data["mode"], "dry_run")
        self.assertEqual(data["status"], "dry_run_ready")
        self.assertEqual(data["deleted_count"], 0)
        self.assertEqual(data["candidate_bytes"], 5)
        self.assertEqual(data["retained_bytes"], 5)
        self.assertTrue((disp / "a.tmp").exists())

    def test02_execute_cleanup_cleans_only_own_root_and_preserves_sibling(self) -> None:
        sibling = self.scratch / "unknown-root"
        sibling.mkdir()
        (sibling / "keep.txt").write_text("keep", encoding="utf-8")
        disp = self.scratch / "disp-clean"
        res = self._run(
            ["--disposable-root", str(disp), "--evidence-manifest", str(self.manifest), "--execute-cleanup"],
            [sys.executable, "-c", "import os,pathlib; pathlib.Path(os.environ['KOS_SELF_CLOSE_ROOT'],'sub').mkdir(); pathlib.Path(os.environ['KOS_SELF_CLOSE_ROOT'],'sub','b.tmp').write_text('123456')"],
        )
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        data = json.loads(res.stdout)
        self.assertEqual(data["status"], "cleaned")
        self.assertEqual(data["deleted_count"], 1)
        self.assertEqual(data["deleted_bytes"], 6)
        self.assertEqual(data["retained_bytes"], 0)
        self.assertFalse(disp.exists())
        self.assertTrue((sibling / "keep.txt").exists())

    def test03_existing_disposable_root_refused(self) -> None:
        disp = self.scratch / "disp-existing"
        disp.mkdir()
        (disp / "keep.txt").write_text("dont-touch", encoding="utf-8")
        res = self._run(["--disposable-root", str(disp), "--execute-cleanup"])
        self.assertNotEqual(res.returncode, 0)
        data = json.loads(res.stdout)
        self.assertEqual(data["error_code"], "existing_state")
        self.assertTrue((disp / "keep.txt").exists())

    def test04_missing_session_refused(self) -> None:
        disp = self.scratch / "disp-nosess"
        full = [
            sys.executable, str(SCRIPT),
            "--task-id", "TEST-TASK-480",
            "--seat", "Cole",
            "--claim-id", "claim123",
            "--session-id", "",
            "--workspace-root", str(self.ws),
            "--scratch-root", str(self.scratch),
            "--disposable-root", str(disp),
        ]
        res = subprocess.run(full, capture_output=True, text=True)
        self.assertNotEqual(res.returncode, 0)
        self.assertEqual(json.loads(res.stdout)["error_code"], "invalid_identity")
        self.assertFalse(disp.exists())

    def test05_command_failure_preserves_all_files(self) -> None:
        disp = self.scratch / "disp-fail"
        res = self._run(
            ["--disposable-root", str(disp), "--evidence-manifest", str(self.manifest), "--execute-cleanup"],
            [sys.executable, "-c", "import os,pathlib,sys; pathlib.Path(os.environ['KOS_SELF_CLOSE_ROOT'],'crash.log').write_text('boom'); sys.exit(7)"],
        )
        self.assertEqual(res.returncode, 7)
        data = json.loads(res.stdout)
        self.assertEqual(data["status"], "preserved_failure")
        self.assertEqual(data["deleted_count"], 0)
        self.assertTrue((disp / "crash.log").exists())

    def test06_missing_or_tampered_evidence_preserves(self) -> None:
        disp = self.scratch / "disp-badev"
        bad = self.evidence_dir / "BADSUMS"
        bad.write_text(("0" * 64) + "  summary.txt\n", encoding="utf-8")
        res = self._run(
            ["--disposable-root", str(disp), "--evidence-manifest", str(bad), "--execute-cleanup"],
            [sys.executable, "-c", "import os,pathlib; pathlib.Path(os.environ['KOS_SELF_CLOSE_ROOT'],'x.tmp').write_text('x')"],
        )
        self.assertEqual(res.returncode, 3)
        data = json.loads(res.stdout)
        self.assertEqual(data["status"], "preserved_refused")
        self.assertIn("evidence_hash_mismatch", data["skip_reasons"])
        self.assertTrue((disp / "x.tmp").exists())

    def test07_symlink_inside_root_refused_and_target_untouched(self) -> None:
        outside = self.base / "secret.txt"
        outside.write_text("do-not-delete", encoding="utf-8")
        disp = self.scratch / "disp-sym"
        res = self._run(
            ["--disposable-root", str(disp), "--evidence-manifest", str(self.manifest), "--execute-cleanup"],
            [sys.executable, "-c", f"import os; os.symlink({str(outside)!r}, os.path.join(os.environ['KOS_SELF_CLOSE_ROOT'], 'link'))"],
        )
        self.assertEqual(res.returncode, 3)
        data = json.loads(res.stdout)
        self.assertEqual(data["deleted_count"], 0)
        self.assertTrue(any(r.startswith("symlink_in_root:") for r in data["skip_reasons"]))
        self.assertTrue(outside.exists())

    def test08_hardlink_inside_root_refused_and_external_untouched(self) -> None:
        outside = self.ws / "hard_orig.txt"
        outside.write_text("orig", encoding="utf-8")
        disp = self.scratch / "disp-hard"
        res = self._run(
            ["--disposable-root", str(disp), "--evidence-manifest", str(self.manifest), "--execute-cleanup"],
            [sys.executable, "-c", f"import os; os.link({str(outside)!r}, os.path.join(os.environ['KOS_SELF_CLOSE_ROOT'], 'hl'))"],
        )
        self.assertEqual(res.returncode, 3)
        data = json.loads(res.stdout)
        self.assertEqual(data["deleted_count"], 0)
        self.assertTrue(any(r.startswith("hardlink_in_root:") for r in data["skip_reasons"]))
        self.assertTrue(outside.exists())

    def test09_external_reference_refused(self) -> None:
        disp = self.scratch / "disp-ref-unique99"
        ref = self.ws / "refs.txt"
        ref.write_text(f"still referenced: {disp}\n", encoding="utf-8")
        res = self._run(
            ["--disposable-root", str(disp), "--evidence-manifest", str(self.manifest), "--ref-file", str(ref), "--execute-cleanup"],
            [sys.executable, "-c", "import os,pathlib; pathlib.Path(os.environ['KOS_SELF_CLOSE_ROOT'],'f.tmp').write_text('f')"],
        )
        self.assertEqual(res.returncode, 3)
        data = json.loads(res.stdout)
        self.assertEqual(data["deleted_count"], 0)
        self.assertTrue(any(r.startswith("external_reference:") for r in data["skip_reasons"]))
        self.assertTrue((disp / "f.tmp").exists())

    def test10_concurrent_lock_refused(self) -> None:
        disp = self.scratch / "disp-locked"
        lock = self.scratch / f".{disp.name}.selfclose.lock"
        lock.write_text('{"nonce":"other"}\n', encoding="utf-8")
        res = self._run(["--disposable-root", str(disp), "--execute-cleanup"])
        self.assertNotEqual(res.returncode, 0)
        self.assertEqual(json.loads(res.stdout)["error_code"], "concurrent_writer")
        self.assertFalse(disp.exists())

    def test11_corrupt_ledger_refused(self) -> None:
        disp = self.scratch / "disp-badledger"
        ledger = self.scratch / ".kos-self-close-ledger.jsonl"
        ledger.write_text("{not-valid-json\n", encoding="utf-8")
        res = self._run(["--disposable-root", str(disp), "--execute-cleanup"])
        self.assertNotEqual(res.returncode, 0)
        self.assertEqual(json.loads(res.stdout)["error_code"], "ledger_corrupt")
        self.assertFalse(disp.exists())

    def test12_ancestry_swap_refused(self) -> None:
        parent = self.scratch / "parent"
        parent.mkdir()
        disp = parent / "disp-swap"
        moved = self.scratch / "parent-moved"
        code = (
            "import os,pathlib;"
            "d=pathlib.Path(os.environ['KOS_SELF_CLOSE_ROOT']);"
            "(d/'keep.tmp').write_text('swap');"
            f"os.rename({str(parent)!r}, {str(moved)!r});"
            f"pathlib.Path({str(parent)!r}).mkdir();"
            f"os.rename({str(moved / 'disp-swap')!r}, str(d))"
        )
        res = self._run(
            ["--disposable-root", str(disp), "--evidence-manifest", str(self.manifest), "--execute-cleanup"],
            [sys.executable, "-c", code],
        )
        self.assertEqual(res.returncode, 3)
        data = json.loads(res.stdout)
        self.assertEqual(data["deleted_count"], 0)
        self.assertIn("ancestry_changed", data["skip_reasons"])
        self.assertTrue((disp / "keep.tmp").exists())

    def test13_symlink_ancestor_under_workspace_refused(self) -> None:
        real_dir = self.ws / "real_scratch"
        real_dir.mkdir()
        sym_parent = self.scratch / "sym_parent"
        sym_parent.symlink_to(real_dir)
        disp = sym_parent / "disp-under-sym"
        res = self._run(["--disposable-root", str(disp), "--execute-cleanup"])
        self.assertNotEqual(res.returncode, 0)
        self.assertEqual(json.loads(res.stdout)["error_code"], "symlink_ancestor")
        self.assertFalse(disp.exists())


if __name__ == "__main__":
    unittest.main()
