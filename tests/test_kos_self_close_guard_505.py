import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "kos_self_close.py"


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


class KosSelfCloseGuard505Tests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="kos-505-"))
        self.ws = self.tmp / "ws"
        self.outside = self.tmp / "outside"
        self.scratch = self.ws / "scratch"
        self.evidence_dir = self.ws / "evidence"
        self.reports_dir = self.ws / "reports"
        self.sibling_dir = self.scratch / "sibling"
        for d in (self.ws, self.outside, self.scratch, self.evidence_dir, self.reports_dir, self.sibling_dir):
            d.mkdir(parents=True, exist_ok=True)

        self.sentinel = self.ws / "SENTINEL.txt"
        self.sentinel.write_text("do-not-delete\n", encoding="utf-8")
        self.sibling_file = self.sibling_dir / "keep.txt"
        self.sibling_file.write_text("keep-sibling\n", encoding="utf-8")
        self.report_file = self.reports_dir / "mock-r1.md"
        self.report_file.write_text("keep-report\n", encoding="utf-8")

        self.evidence_file = self.evidence_dir / "ev.txt"
        self.evidence_file.write_text("evidence-ok\n", encoding="utf-8")
        self.manifest = self.evidence_dir / "SHA256SUMS"
        self.manifest.write_text(f"{sha256_file(self.evidence_file)}  ev.txt\n", encoding="utf-8")

        self.task_id = "KOS-505-TEST"
        self.seat = "Lucy"
        self.claim_id = "claim505abcdef123456"
        self.session_id = "sess505abcdef123456"

        self.current_path = self.ws / "CURRENT.json"
        self.current_path.write_text(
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
        self.board_path = self.ws / "BOARD.md"
        self.board_path.write_text(
            f"{self.seat} 工作中 {self.task_id} 2026-12-29 13:40\n",
            encoding="utf-8",
        )
        self.disp = self.scratch / "disp-505"

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def run_close(
        self,
        *,
        execute: bool = False,
        current_path: Path | None = None,
        board_path: Path | None = None,
        ref_files: list[Path] | None = None,
        cmd: list[str] | None = None,
    ) -> tuple[int, dict]:
        argv = [
            sys.executable,
            "-B",
            str(SCRIPT),
            "--task-id", self.task_id,
            "--seat", self.seat,
            "--claim-id", self.claim_id,
            "--session-id", self.session_id,
            "--workspace-root", str(self.ws),
            "--scratch-root", str(self.scratch),
            "--disposable-root", str(self.disp),
            "--evidence-manifest", str(self.manifest),
            "--current-path", str(current_path or self.current_path),
            "--board-path", str(board_path or self.board_path),
        ]
        for rf in ref_files or []:
            argv.extend(["--ref-file", str(rf)])
        if execute:
            argv.append("--execute-cleanup")
        argv.append("--")
        argv.extend(
            cmd
            or [
                sys.executable,
                "-c",
                "import os, pathlib; (pathlib.Path(os.environ['KOS_SELF_CLOSE_ROOT'])/'temp.bin').write_bytes(b'x'*32)",
            ]
        )
        proc = subprocess.run(argv, capture_output=True, text=True)
        payload = json.loads(proc.stdout)
        return proc.returncode, payload

    def assert_preserved(self) -> None:
        self.assertTrue(self.sentinel.exists())
        self.assertTrue(self.evidence_file.exists())
        self.assertTrue(self.sibling_file.exists())
        self.assertTrue(self.report_file.exists())

    def test_default_dry_run_preserves_all(self) -> None:
        rc, data = self.run_close(execute=False)
        self.assertEqual(rc, 0)
        self.assertEqual(data["mode"], "dry_run")
        self.assertEqual(data["status"], "dry_run_ready")
        self.assertEqual(data["deleted_count"], 0)
        self.assertTrue(self.disp.exists())
        self.assert_preserved()

    def test_untrusted_current_path_outside_workspace_refused(self) -> None:
        forged = self.outside / "CURRENT.json"
        forged.write_text(self.current_path.read_text(encoding="utf-8"), encoding="utf-8")
        rc, data = self.run_close(execute=True, current_path=forged)
        self.assertEqual(rc, 2)
        self.assertEqual(data["error_code"], "current_outside_workspace")
        self.assertEqual(data["deleted_count"], 0)
        self.assertFalse(self.disp.exists())
        self.assert_preserved()

    def test_untrusted_board_path_outside_workspace_refused(self) -> None:
        forged = self.outside / "BOARD.md"
        forged.write_text(self.board_path.read_text(encoding="utf-8"), encoding="utf-8")
        rc, data = self.run_close(execute=True, board_path=forged)
        self.assertEqual(rc, 2)
        self.assertEqual(data["error_code"], "board_outside_workspace")
        self.assertEqual(data["deleted_count"], 0)
        self.assertFalse(self.disp.exists())
        self.assert_preserved()

    def test_current_symlink_ancestor_refused(self) -> None:
        link_dir = self.ws / "linkdir"
        link_dir.symlink_to(self.outside)
        forged = self.outside / "CURRENT.json"
        forged.write_text(self.current_path.read_text(encoding="utf-8"), encoding="utf-8")
        rc, data = self.run_close(execute=True, current_path=link_dir / "CURRENT.json")
        self.assertEqual(rc, 2)
        self.assertEqual(data["error_code"], "current_symlink_ancestor")
        self.assertEqual(data["deleted_count"], 0)
        self.assert_preserved()

    def test_absent_session_id_in_real_kit_schema_refused(self) -> None:
        real_schema = json.loads(self.current_path.read_text(encoding="utf-8"))
        del real_schema["session_id"]
        self.current_path.write_text(json.dumps(real_schema), encoding="utf-8")
        rc, data = self.run_close(execute=True)
        self.assertEqual(rc, 2)
        self.assertEqual(data["error_code"], "current_session_missing")
        self.assertEqual(data["deleted_count"], 0)
        self.assert_preserved()

    def test_mid_run_claim_change_refused(self) -> None:
        mutate_cmd = [
            sys.executable,
            "-c",
            (
                "import json, os, pathlib; "
                "(pathlib.Path(os.environ['KOS_SELF_CLOSE_ROOT'])/'temp.bin').write_bytes(b'x'*32); "
                f"p=pathlib.Path({str(self.current_path)!r}); "
                "d=json.loads(p.read_text()); d['claim_id']='mutated-claim-id'; p.write_text(json.dumps(d))"
            ),
        ]
        rc, data = self.run_close(execute=True, cmd=mutate_cmd)
        self.assertEqual(rc, 3)
        self.assertEqual(data["status"], "preserved_refused")
        self.assertEqual(data["deleted_count"], 0)
        self.assertIn("post_run_current_claim_mismatch", data["skip_reasons"])
        self.assertTrue((self.disp / "temp.bin").exists())
        self.assert_preserved()

    def test_hardlink_only_in_disposable_root_refused(self) -> None:
        hardlink_cmd = [
            sys.executable,
            "-c",
            (
                "import os, pathlib; "
                "src=pathlib.Path(os.environ['KOS_SELF_CLOSE_ROOT'])/'a.bin'; "
                "src.write_bytes(b'y'*16); "
                "os.link(src, pathlib.Path(os.environ['KOS_SELF_CLOSE_ROOT'])/'b.bin')"
            ),
        ]
        rc, data = self.run_close(execute=True, cmd=hardlink_cmd)
        self.assertEqual(rc, 3)
        self.assertEqual(data["status"], "preserved_refused")
        self.assertEqual(data["deleted_count"], 0)
        self.assertTrue(any(r.startswith("hardlink_in_root:") for r in data["skip_reasons"]))
        self.assert_preserved()

    def test_external_reference_refused(self) -> None:
        ref = self.reports_dir / "ref.txt"
        ref.write_text(f"depends on {self.disp.name}\n", encoding="utf-8")
        rc, data = self.run_close(execute=True, ref_files=[ref])
        self.assertEqual(rc, 3)
        self.assertEqual(data["status"], "preserved_refused")
        self.assertEqual(data["deleted_count"], 0)
        self.assertIn("external_reference:ref.txt", data["skip_reasons"])
        self.assert_preserved()

    def test_matching_control_cleans_only_disposable_root(self) -> None:
        rc, data = self.run_close(execute=True)
        self.assertEqual(rc, 0)
        self.assertEqual(data["status"], "cleaned")
        self.assertEqual(data["deleted_count"], 1)
        self.assertEqual(data["deleted_bytes"], 32)
        self.assertFalse(self.disp.exists())
        self.assert_preserved()


if __name__ == "__main__":
    unittest.main()
