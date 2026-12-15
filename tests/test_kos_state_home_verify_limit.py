"""KOS state-home rehearsal fixes: lines reads PARALLEL_LIMIT.json; verify normalizes --home.

Two gaps found during the Step 2 sandbox rehearsal (2026-12-15):
- `kos_board.py lines` ignored PARALLEL_LIMIT.json (always 3, while the keyboard
  repo reads the file and defaults to 4).
- `kos_state_verify.py --home` skipped the shared board-root normalizer, so
  passing a state root (like ~/.kos) reported every file as missing.

All tests use temporary directories only.
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
BOARD = SCRIPTS / "kos_board.py"
VERIFY = SCRIPTS / "kos_state_verify.py"


def make_board_root(path):
    roles = Path(path) / "KOS-ROLES-001"
    (roles / "roles").mkdir(parents=True, exist_ok=True)
    (roles / "BOARD.md").write_text(
        "# 岗位牌子\n| 名字 | 牌子 | 任务 | 更新时间 | 备注 |\n|---|---|---|---|---|\n"
        "| Alice | 空闲 |  |  |  |\n",
        encoding="utf-8",
    )
    (roles / "roles" / "ROSTER.md").write_text(
        "# 名册\n| 名字 | 角色 |\n|---|---|\n| Alice | Executor（代码） |\n",
        encoding="utf-8",
    )
    (Path(path) / "QUEUE.json").write_text('{"lines": []}', encoding="utf-8")


class LinesParallelLimitTests(unittest.TestCase):
    def _run_lines(self, root, *extra):
        proc = subprocess.run(
            [sys.executable, str(BOARD), "lines", "--work-dir", str(root), *extra],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        return proc.stdout

    def test_reads_limit_from_parallel_limit_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            make_board_root(tmp)
            (Path(tmp) / "PARALLEL_LIMIT.json").write_text('{"limit": 8}', encoding="utf-8")
            self.assertIn("目标 8 线", self._run_lines(tmp))

    def test_defaults_to_four_when_file_missing(self):
        with tempfile.TemporaryDirectory() as tmp:
            make_board_root(tmp)
            self.assertIn("目标 4 线", self._run_lines(tmp))

    def test_explicit_target_overrides_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            make_board_root(tmp)
            (Path(tmp) / "PARALLEL_LIMIT.json").write_text('{"limit": 8}', encoding="utf-8")
            self.assertIn("目标 2 线", self._run_lines(tmp, "--target", "2"))

    def test_invalid_limit_falls_back_to_four(self):
        with tempfile.TemporaryDirectory() as tmp:
            make_board_root(tmp)
            (Path(tmp) / "PARALLEL_LIMIT.json").write_text('{"limit": "x"}', encoding="utf-8")
            self.assertIn("目标 4 线", self._run_lines(tmp))


class VerifyHomeNormalizationTests(unittest.TestCase):
    def test_state_root_home_is_normalized_to_kanban(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            # new site: <state root>/kanban holds the board root
            make_board_root(root / "new" / "kanban")
            # legacy site: board root directly at the root
            make_board_root(root / "old")
            proc = subprocess.run(
                [sys.executable, str(VERIFY), "--home", str(root / "new"),
                 "--legacy", str(root / "old"), "--json"],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            result = json.loads(proc.stdout)
            self.assertEqual(result["home"], str(root / "new" / "kanban"))
            self.assertTrue(result["identical"])


if __name__ == "__main__":
    unittest.main()
