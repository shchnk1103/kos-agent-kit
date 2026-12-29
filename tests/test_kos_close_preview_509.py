import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SELF_CLOSE = Path(__file__).resolve().parent.parent / "scripts" / "kos_self_close.py"
PREVIEW = Path(__file__).resolve().parent.parent / "scripts" / "kos_close_preview.py"


class KosClosePreview509Tests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="kos-509-"))
        self.ws = self.tmp / "ws"
        self.outside = self.tmp / "outside"
        self.scratch = self.ws / "scratch"
        self.reports = self.ws / "reports"
        for d in (self.ws, self.outside, self.scratch, self.reports):
            d.mkdir(parents=True, exist_ok=True)
        self.task_id = "KOS-509-TEST"
        self.seat = "Lucy"
        self.claim_id = "claim509abcdef123456"
        self.session_id = "sess509abcdef123456"
        self.current = self.ws / "CURRENT.json"
        self.current.write_text(
            json.dumps(
                {
                    "schema": 2,
                    "task_id": self.task_id,
                    "state": "CLAIMED",
                    "claimed_by": self.seat,
                    "claim_id": self.claim_id,
                    "session_id": self.session_id,
                    "badge_claimed_by": None,
                }
            ),
            encoding="utf-8",
        )
        self.board = self.ws / "BOARD.md"
        self.board.write_text(f"{self.seat} 工作中 {self.task_id} 2026-12-29 14:00\n", encoding="utf-8")
        (self.scratch / "logs").mkdir()
        (self.scratch / "logs" / "a.log").write_bytes(b"a" * 100)

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def run_preview(self, extra: list[str] | None = None) -> tuple[int, dict]:
        argv = [
            sys.executable, "-B", str(PREVIEW),
            "--task-id", self.task_id,
            "--workspace-root", str(self.ws),
            "--scratch-root", str(self.scratch),
        ] + (extra or [])
        proc = subprocess.run(argv, capture_output=True, text=True)
        return proc.returncode, json.loads(proc.stdout)

    def run_close(self, *, current_path: Path | None = None, board_path: Path | None = None, execute: bool = False) -> tuple[int, dict]:
        disp = self.scratch / "disp-509"
        argv = [
            sys.executable, "-B", str(SELF_CLOSE),
            "--task-id", self.task_id,
            "--seat", self.seat,
            "--claim-id", self.claim_id,
            "--session-id", self.session_id,
            "--workspace-root", str(self.ws),
            "--scratch-root", str(self.scratch),
            "--disposable-root", str(disp),
            "--current-path", str(current_path or self.current),
            "--board-path", str(board_path or self.board),
        ]
        if execute:
            argv.append("--execute-cleanup")
        argv.extend(["--", sys.executable, "-c", "pass"])
        proc = subprocess.run(argv, capture_output=True, text=True)
        return proc.returncode, json.loads(proc.stdout)

    def test_alternate_current_inside_ws_refused_in_dry_run(self) -> None:
        alt = self.ws / "CURRENT.alt.json"
        alt.write_text(self.current.read_text(encoding="utf-8"), encoding="utf-8")
        self.current.write_text("{}", encoding="utf-8")
        rc, data = self.run_close(current_path=alt, execute=False)
        self.assertEqual(rc, 2)
        self.assertEqual(data["error_code"], "current_alternate_path_refused")
        self.assertEqual(data["deleted_count"], 0)

    def test_alternate_board_inside_ws_refused_in_dry_run(self) -> None:
        alt = self.ws / "BOARD.alt.md"
        alt.write_text(self.board.read_text(encoding="utf-8"), encoding="utf-8")
        self.board.write_text("", encoding="utf-8")
        rc, data = self.run_close(board_path=alt, execute=False)
        self.assertEqual(rc, 2)
        self.assertEqual(data["error_code"], "board_alternate_path_refused")
        self.assertEqual(data["deleted_count"], 0)

    def test_execute_refused_without_independent_authority(self) -> None:
        rc, data = self.run_close(execute=True)
        self.assertEqual(rc, 2)
        self.assertEqual(data["error_code"], "no_independent_authority")
        self.assertEqual(data["deleted_count"], 0)

    def test_preview_read_only_inventory_and_zero_mutations(self) -> None:
        rc, before = self.run_preview(["--registered-name", "logs", "--protected-path", str(self.reports)])
        self.assertEqual(rc, 0)
        self.assertEqual(before["mode"], "preview_read_only")
        self.assertEqual(before["deleted_bytes"], 0)
        self.assertEqual(before["deleted_count"], 0)
        self.assertTrue(before["safe_inventory"])
        self.assertFalse(before["cleanup_eligible"])
        self.assertEqual(before["inventory"]["total_bytes"], 100)
        self.assertEqual(before["inventory"]["total_files"], 1)
        self.assertIn("no_independent_authority", before["refusal_reasons"])
        rc2, after = self.run_preview(["--registered-name", "logs", "--protected-path", str(self.reports)])
        self.assertEqual(rc2, 0)
        self.assertEqual(before, after)

    def test_preview_rejects_escape_hardlink_symlink_and_flags(self) -> None:
        rc, data = self.run_preview(["--scratch-root", str(self.outside)])
        self.assertEqual(rc, 0)
        self.assertFalse(data["safe_inventory"])
        self.assertFalse(data["cleanup_eligible"])
        self.assertIn("scratch_outside_workspace", data["refusal_reasons"])

        src = self.scratch / "logs" / "a.log"
        os.link(src, self.scratch / "logs" / "a.hardlink")
        (self.scratch / "logs" / "a.sym").symlink_to(self.outside)
        rc, data = self.run_preview([
            "--registered-name", "logs",
            "--stale-claim",
            "--session-absent",
            "--evidence-referenced",
            "--current-path", str(self.ws / "CURRENT.alt.json"),
            "--board-path", str(self.ws / "BOARD.alt.md"),
        ])
        self.assertEqual(rc, 0)
        self.assertFalse(data["cleanup_eligible"])
        for code in (
            "hardlink_in_scratch",
            "symlink_in_scratch",
            "stale_claim",
            "current_session_missing",
            "evidence_reference_present",
            "current_alternate_path_refused",
            "board_alternate_path_refused",
            "no_independent_authority",
        ):
            self.assertIn(code, data["refusal_reasons"])

    def test_preview_flags_unregistered_and_active_outputs(self) -> None:
        (self.scratch / "unreg.tmp").write_bytes(b"u")
        (self.scratch / "active_dir").mkdir()
        rc, data = self.run_preview(["--registered-name", "logs", "--active-name", "active_dir"])
        self.assertEqual(rc, 0)
        self.assertFalse(data["cleanup_eligible"])
        self.assertIn("unregistered_output_present", data["refusal_reasons"])
        self.assertIn("active_output_present", data["refusal_reasons"])


if __name__ == "__main__":
    unittest.main()
