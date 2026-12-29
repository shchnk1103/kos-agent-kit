from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "kos_self_close.py"


def sha256_of(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


class KosSelfCloseFix488Tests(unittest.TestCase):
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

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def _write_binding(
        self,
        task_id: str = "T-488",
        seat: str = "Ivy",
        claim_id: str = "claim488",
        session_id: str = "sess488",
        cur_state: str = "CLAIMED",
        board_state: str = "工作中",
    ) -> None:
        (self.ws / "CURRENT.json").write_text(
            json.dumps({
                "schema": 2,
                "task_id": task_id,
                "state": cur_state,
                "claimed_by": seat,
                "claim_id": claim_id,
                "session_id": session_id,
                "badge_claimed_by": seat,
            }),
            encoding="utf-8",
        )
        (self.ws / "BOARD.md").write_text(
            f"{seat}   {board_state}  {task_id} 2026-12-29 10:00\n",
            encoding="utf-8",
        )

    def _run(self, args: list[str], cmd: list[str] | None = None) -> tuple[int, dict]:
        full = [sys.executable, "-B", str(SCRIPT), *args]
        if cmd:
            full.extend(["--", *cmd])
        proc = subprocess.run(full, capture_output=True, text=True)
        return proc.returncode, json.loads(proc.stdout)

    def test_b1_forged_identity_and_missing_binding_refused(self) -> None:
        disp = self.scratch / "disp-b1-miss"
        rc, js = self._run([
            "--task-id", "FAKE-TASK", "--seat", "SPOOFED", "--claim-id", "00000000", "--session-id", "FORGED",
            "--workspace-root", str(self.ws), "--scratch-root", str(self.scratch),
            "--disposable-root", str(disp), "--evidence-manifest", str(self.manifest),
            "--execute-cleanup",
        ])
        self.assertEqual(rc, 2)
        self.assertEqual(js["status"], "refused")
        self.assertEqual(js["error_code"], "current_missing")
        self.assertEqual(js["deleted_count"], 0)
        self.assertFalse(disp.exists())

        self._write_binding()
        disp2 = self.scratch / "disp-b1-mismatch"
        rc2, js2 = self._run([
            "--task-id", "T-488", "--seat", "Ivy", "--claim-id", "WRONG", "--session-id", "sess488",
            "--workspace-root", str(self.ws), "--scratch-root", str(self.scratch),
            "--disposable-root", str(disp2), "--evidence-manifest", str(self.manifest),
            "--execute-cleanup",
        ])
        self.assertEqual(rc2, 2)
        self.assertEqual(js2["error_code"], "current_claim_mismatch")
        self.assertEqual(js2["deleted_count"], 0)

        self._write_binding(board_state="空闲")
        disp3 = self.scratch / "disp-b1-idle"
        rc3, js3 = self._run([
            "--task-id", "T-488", "--seat", "Ivy", "--claim-id", "claim488", "--session-id", "sess488",
            "--workspace-root", str(self.ws), "--scratch-root", str(self.scratch),
            "--disposable-root", str(disp3), "--evidence-manifest", str(self.manifest),
            "--execute-cleanup",
        ])
        self.assertEqual(rc3, 2)
        self.assertEqual(js3["error_code"], "board_identity_mismatch")
        self.assertEqual(js3["deleted_count"], 0)

        self._write_binding(cur_state="COMPLETED")
        disp4 = self.scratch / "disp-b1-done"
        rc4, js4 = self._run([
            "--task-id", "T-488", "--seat", "Ivy", "--claim-id", "claim488", "--session-id", "sess488",
            "--workspace-root", str(self.ws), "--scratch-root", str(self.scratch),
            "--disposable-root", str(disp4), "--evidence-manifest", str(self.manifest),
            "--execute-cleanup",
        ])
        self.assertEqual(rc4, 2)
        self.assertEqual(js4["error_code"], "current_state_invalid")
        self.assertEqual(js4["deleted_count"], 0)

    def test_b2_changed_claim_and_board_mid_run_refused(self) -> None:
        self._write_binding()
        disp = self.scratch / "disp-b2-claim"
        rc, js = self._run(
            [
                "--task-id", "T-488", "--seat", "Ivy", "--claim-id", "claim488", "--session-id", "sess488",
                "--workspace-root", str(self.ws), "--scratch-root", str(self.scratch),
                "--disposable-root", str(disp), "--evidence-manifest", str(self.manifest),
                "--execute-cleanup",
            ],
            cmd=[
                sys.executable, "-c",
                "import json, os, pathlib; "
                "d=pathlib.Path(os.environ['KOS_SELF_CLOSE_ROOT']); "
                "(d/'keep.bin').write_bytes(b'x'*16); "
                "(d.parent.parent/'CURRENT.json').write_text(json.dumps({"
                "'schema':2,'task_id':'T-488','state':'CLAIMED','claimed_by':'OTHER','claim_id':'NEW','session_id':'OTHER_S'}))",
            ],
        )
        self.assertEqual(rc, 3)
        self.assertEqual(js["status"], "preserved_refused")
        self.assertEqual(js["deleted_count"], 0)
        self.assertIn("post_run_current_claim_mismatch", js["skip_reasons"])
        self.assertTrue((disp / "keep.bin").exists())

        self._write_binding()
        disp2 = self.scratch / "disp-b2-board"
        rc2, js2 = self._run(
            [
                "--task-id", "T-488", "--seat", "Ivy", "--claim-id", "claim488", "--session-id", "sess488",
                "--workspace-root", str(self.ws), "--scratch-root", str(self.scratch),
                "--disposable-root", str(disp2), "--evidence-manifest", str(self.manifest),
                "--execute-cleanup",
            ],
            cmd=[
                sys.executable, "-c",
                "import os, pathlib; "
                "d=pathlib.Path(os.environ['KOS_SELF_CLOSE_ROOT']); "
                "(d/'keep.bin').write_bytes(b'x'*16); "
                "(d.parent.parent/'BOARD.md').write_text('Ivy   空闲  T-488 2026-12-29 10:01\\n')",
            ],
        )
        self.assertEqual(rc2, 3)
        self.assertEqual(js2["status"], "preserved_refused")
        self.assertEqual(js2["deleted_count"], 0)
        self.assertIn("post_run_board_identity_mismatch", js2["skip_reasons"])
        self.assertTrue((disp2 / "keep.bin").exists())

    def test_b3_manifest_outside_workspace_and_traversal_refused(self) -> None:
        self._write_binding()
        outside = self.base / "outside_secret.txt"
        outside.write_text("secret\n", encoding="utf-8")
        out_sha = sha256_of(outside)

        # Case A: manifest entry absolute path outside workspace
        man_abs = self.ws / "abs_escape.sha256"
        man_abs.write_text(f"{out_sha}  {outside}\n", encoding="utf-8")
        disp = self.scratch / "disp-b3-abs"
        rc, js = self._run(
            [
                "--task-id", "T-488", "--seat", "Ivy", "--claim-id", "claim488", "--session-id", "sess488",
                "--workspace-root", str(self.ws), "--scratch-root", str(self.scratch),
                "--disposable-root", str(disp), "--evidence-manifest", str(man_abs),
                "--execute-cleanup",
            ],
            cmd=[sys.executable, "-c", "import os, pathlib; (pathlib.Path(os.environ['KOS_SELF_CLOSE_ROOT'])/'a.bin').write_bytes(b'a')"],
        )
        self.assertEqual(rc, 3)
        self.assertEqual(js["deleted_count"], 0)
        self.assertIn("evidence_path_outside_workspace", js["skip_reasons"])

        # Case B: manifest entry uses .. traversal
        man_dotdot = self.ws / "dotdot.sha256"
        man_dotdot.write_text(f"{out_sha}  ../outside_secret.txt\n", encoding="utf-8")
        disp2 = self.scratch / "disp-b3-dotdot"
        rc2, js2 = self._run(
            [
                "--task-id", "T-488", "--seat", "Ivy", "--claim-id", "claim488", "--session-id", "sess488",
                "--workspace-root", str(self.ws), "--scratch-root", str(self.scratch),
                "--disposable-root", str(disp2), "--evidence-manifest", str(man_dotdot),
                "--execute-cleanup",
            ],
            cmd=[sys.executable, "-c", "import os, pathlib; (pathlib.Path(os.environ['KOS_SELF_CLOSE_ROOT'])/'a.bin').write_bytes(b'a')"],
        )
        self.assertEqual(rc2, 3)
        self.assertEqual(js2["deleted_count"], 0)
        self.assertIn("evidence_path_outside_workspace", js2["skip_reasons"])

        # Case C: manifest file itself lives outside workspace
        man_out = self.base / "outside.sha256"
        man_out.write_text(f"{out_sha}  outside_secret.txt\n", encoding="utf-8")
        disp3 = self.scratch / "disp-b3-manout"
        rc3, js3 = self._run(
            [
                "--task-id", "T-488", "--seat", "Ivy", "--claim-id", "claim488", "--session-id", "sess488",
                "--workspace-root", str(self.ws), "--scratch-root", str(self.scratch),
                "--disposable-root", str(disp3), "--evidence-manifest", str(man_out),
                "--execute-cleanup",
            ],
            cmd=[sys.executable, "-c", "import os, pathlib; (pathlib.Path(os.environ['KOS_SELF_CLOSE_ROOT'])/'a.bin').write_bytes(b'a')"],
        )
        self.assertEqual(rc3, 3)
        self.assertEqual(js3["deleted_count"], 0)
        self.assertIn("evidence_manifest_outside_workspace", js3["skip_reasons"])

    def test_g4_short_name_external_reference_honored_without_false_positive(self) -> None:
        self._write_binding()
        ref = self.ws / "refs.txt"
        ref.write_text("depends on disp1/temp.bin\n", encoding="utf-8")
        disp = self.scratch / "disp1"
        rc, js = self._run(
            [
                "--task-id", "T-488", "--seat", "Ivy", "--claim-id", "claim488", "--session-id", "sess488",
                "--workspace-root", str(self.ws), "--scratch-root", str(self.scratch),
                "--disposable-root", str(disp), "--evidence-manifest", str(self.manifest),
                "--ref-file", str(ref), "--execute-cleanup",
            ],
            cmd=[sys.executable, "-c", "import os, pathlib; (pathlib.Path(os.environ['KOS_SELF_CLOSE_ROOT'])/'temp.bin').write_bytes(b'x'*8)"],
        )
        self.assertEqual(rc, 3)
        self.assertEqual(js["status"], "preserved_refused")
        self.assertEqual(js["deleted_count"], 0)
        self.assertIn("external_reference:refs.txt", js["skip_reasons"])
        self.assertTrue((disp / "temp.bin").exists())

        # Non-matching word containing disp1 as substring must not false-positive block.
        ref2 = self.ws / "refs_ok.txt"
        ref2.write_text("unrelated token mydisp123 only\n", encoding="utf-8")
        disp2 = self.scratch / "disp2"
        ref2.write_text("unrelated token mydisp299 only\n", encoding="utf-8")
        rc2, js2 = self._run(
            [
                "--task-id", "T-488", "--seat", "Ivy", "--claim-id", "claim488", "--session-id", "sess488",
                "--workspace-root", str(self.ws), "--scratch-root", str(self.scratch),
                "--disposable-root", str(disp2), "--evidence-manifest", str(self.manifest),
                "--ref-file", str(ref2), "--execute-cleanup",
            ],
            cmd=[sys.executable, "-c", "import os, pathlib; (pathlib.Path(os.environ['KOS_SELF_CLOSE_ROOT'])/'temp.bin').write_bytes(b'x'*8)"],
        )
        self.assertEqual(rc2, 0)
        self.assertEqual(js2["status"], "cleaned")
        self.assertEqual(js2["deleted_count"], 1)

    def test_historical_no_delete_guard_blocks_completed_and_missing_session(self) -> None:
        # All 5 historical tasks in gate-482-replay.json have state=COMPLETED and session_id=null.
        (self.ws / "CURRENT.json").write_text(
            json.dumps({
                "schema": 2,
                "task_id": "T9-P4A-PREDICT-476",
                "state": "COMPLETED",
                "claimed_by": "Ivy",
                "claim_id": "old",
                "session_id": None,
            }),
            encoding="utf-8",
        )
        (self.ws / "BOARD.md").write_text("Ivy   空闲  T9-P4A-PREDICT-476 2026-12-29 08:42\n", encoding="utf-8")
        disp = self.scratch / "disp-hist"
        rc, js = self._run([
            "--task-id", "T9-P4A-PREDICT-476", "--seat", "Ivy", "--claim-id", "old", "--session-id", "s1",
            "--workspace-root", str(self.ws), "--scratch-root", str(self.scratch),
            "--disposable-root", str(disp), "--evidence-manifest", str(self.manifest),
            "--execute-cleanup",
        ])
        self.assertEqual(rc, 2)
        self.assertEqual(js["deleted_count"], 0)
        self.assertFalse(disp.exists())


if __name__ == "__main__":
    unittest.main()
