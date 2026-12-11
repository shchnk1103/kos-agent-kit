"""KOS-RECONCILE-KIT-001：看板与 CURRENT 的只读对账。

全部用例用临时目录，不读写真实 ~/.kos-work，也不调用 kos-pm-poll ack。
"""
from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "kos_reconcile.py"

BOARD_HEADER = (
    "# 岗位牌子（测试用）\n"
    "| 名字 | 牌子 | 任务 | 更新时间 | 备注 |\n"
    "|---|---|---|---|---|\n"
)

ROSTER = (
    "| 名字 | 角色 | 备注 |\n"
    "|---|---|---|\n"
    "| Cole | Executor（代码） | 代码 |\n"
    "| Ivy | Executor（记录/文档） | 文档 |\n"
)


def load_reconcile():
    spec = importlib.util.spec_from_file_location("kos_reconcile_under_test", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class ReconcileTestBase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.work = Path(self._tmp.name)
        roles = self.work / "KOS-ROLES-001" / "roles"
        roles.mkdir(parents=True)
        (roles / "ROSTER.md").write_text(ROSTER, encoding="utf-8")
        self.write_board([])

    def tearDown(self):
        self._tmp.cleanup()

    def write_board(self, rows):
        body = "".join("| " + " | ".join(row) + " |\n" for row in rows)
        board = self.work / "KOS-ROLES-001" / "BOARD.md"
        board.write_text(BOARD_HEADER + body, encoding="utf-8")

    def write_current(self, task, **overrides):
        task_dir = self.work / task
        task_dir.mkdir(parents=True, exist_ok=True)
        data = {
            "task_id": task,
            "role": "Executor（代码）",
            "state": "READY_TO_DISPATCH",
            "claimed_by": None,
            "claimed_at": None,
            "package_path": None,
            "updated_at": "2026-12-10T09:50:00+08:00",
        }
        data.update(overrides)
        (task_dir / "CURRENT.json").write_text(
            json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        return task_dir

    def kinds(self, result):
        return [d["kind"] for d in result.drifts]

    def collect(self):
        module = load_reconcile()
        return module, module.collect_drifts(str(self.work))

    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, "-I", "-B", str(SCRIPT), *args],
            capture_output=True, text=True, check=False,
        )


class BoardCurrentReconcileTest(ReconcileTestBase):
    def test_consistent_state_has_no_drift_and_cli_exits_zero(self):
        self.write_current(
            "TASK-1", state="CLAIMED", claimed_by="Cole",
            claimed_at="2026-12-10T09:55:00+08:00",
        )
        self.write_current(
            "TASK-2", state="COMPLETED", claimed_by="Ivy",
            updated_at="2026-12-10T08:00:00+08:00",
        )
        self.write_board([
            ("Cole", "工作中", "TASK-1", "2026-12-10 09:56", "claim"),
            ("Ivy", "空闲", "TASK-2", "2026-12-10 08:01", "done"),
        ])
        module, result = self.collect()
        self.assertEqual(result.drifts, [])
        self.assertEqual(result.tasks, 2)
        self.assertEqual(result.board_rows, 2)
        out = module.format_report(result)
        self.assertIn("RECONCILE: OK tasks=2 board_rows=2", out)
        proc = self.run_cli("--work-dir", str(self.work))
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("RECONCILE: OK", proc.stdout)

    def test_alias_code_matches_executor_role(self):
        # code 和 Executor（代码）折成同一个规范角色，不算漂移。
        self.write_current(
            "TASK-1", state="CLAIMED", claimed_by="Cole",
            claimed_at="2026-12-10T09:55:00+08:00", role="code",
        )
        self.write_board([
            ("Cole", "工作中", "TASK-1", "2026-12-10 09:56", ""),
        ])
        _module, result = self.collect()
        self.assertEqual(result.drifts, [])

    def test_board_working_current_unclaimed(self):
        self.write_current("TASK-1", state="READY_TO_DISPATCH", claimed_by=None)
        self.write_board([
            ("Cole", "工作中", "TASK-1", "2026-12-10 09:58", ""),
        ])
        module, result = self.collect()
        self.assertIn("board-working-current-unclaimed", self.kinds(result))
        out = module.format_report(result)
        self.assertIn("看板工作中但 CURRENT 不是 CLAIMED", out)
        self.assertIn("Cole", out)
        self.assertIn("2026-12-10 09:58", out)

    def test_board_working_current_missing_claimed_by(self):
        self.write_current("TASK-1", state="CLAIMED", claimed_by="")
        self.write_board([
            ("Cole", "工作中", "TASK-1", "2026-12-10 09:58", ""),
        ])
        _module, result = self.collect()
        self.assertIn("board-working-current-unclaimed", self.kinds(result))

    def test_board_working_current_missing(self):
        (self.work / "TASK-9" / "reports").mkdir(parents=True)
        self.write_board([
            ("Cole", "工作中", "TASK-9", "2026-12-10 09:58", ""),
        ])
        module, result = self.collect()
        self.assertIn("board-working-current-missing", self.kinds(result))
        out = module.format_report(result)
        self.assertIn("CURRENT 缺失或不可读", out)
        self.assertIn("Cole", out)

    def test_board_working_current_terminal_completed(self):
        self.write_current(
            "TASK-1", state="COMPLETED", claimed_by="Cole",
            updated_at="2026-12-10T10:10:00+08:00",
        )
        self.write_board([
            ("Cole", "工作中", "TASK-1", "2026-12-10 09:58", ""),
        ])
        module, result = self.collect()
        self.assertIn("board-working-current-terminal", self.kinds(result))
        out = module.format_report(result)
        self.assertIn("已终态", out)
        self.assertIn("Cole", out)
        self.assertIn("2026-12-10T10:10:00+08:00", out)

    def test_board_working_current_terminal_upgraded(self):
        self.write_current(
            "TASK-1", state="UPGRADED_TO_PM", claimed_by="Cole",
            updated_at="2026-12-10T11:00:00+08:00",
        )
        self.write_board([
            ("Cole", "工作中", "TASK-1", "2026-12-10 10:00", ""),
        ])
        _module, result = self.collect()
        self.assertIn("board-working-current-terminal", self.kinds(result))

    def test_current_claimed_board_idle(self):
        self.write_current(
            "TASK-1", state="CLAIMED", claimed_by="Cole",
            claimed_at="2026-12-10T09:55:00+08:00",
        )
        self.write_board([
            ("Cole", "空闲", "TASK-1", "2026-12-10 09:56", ""),
        ])
        module, result = self.collect()
        self.assertIn("current-claimed-board-idle", self.kinds(result))
        out = module.format_report(result)
        self.assertIn("不是工作中", out)
        self.assertIn("Cole", out)
        self.assertIn("2026-12-10 09:56", out)

    def test_current_claimed_board_task_mismatch(self):
        self.write_current(
            "TASK-1", state="CLAIMED", claimed_by="Cole",
            claimed_at="2026-12-10T09:55:00+08:00",
        )
        self.write_board([
            ("Cole", "工作中", "OTHER", "2026-12-10 09:56", ""),
        ])
        # OTHER 没有 CURRENT，会另报「看板工作中但 CURRENT 缺失」。
        _module, result = self.collect()
        self.assertIn("current-claimed-board-idle", self.kinds(result))

    def test_current_claimed_board_missing(self):
        self.write_current(
            "TASK-1", state="CLAIMED", claimed_by="Cole",
            claimed_at="2026-12-10T09:55:00+08:00",
        )
        module, result = self.collect()
        self.assertIn("current-claimed-board-missing", self.kinds(result))
        out = module.format_report(result)
        self.assertIn("看板上没有这个人", out)
        self.assertIn("Cole", out)

    def test_claim_owner_mismatch(self):
        self.write_current(
            "TASK-1", state="CLAIMED", claimed_by="Ivy",
            claimed_at="2026-12-10T09:55:00+08:00",
            role="Executor（记录/文档）",
        )
        self.write_board([
            ("Cole", "工作中", "TASK-1", "2026-12-10 09:58", ""),
        ])
        module, result = self.collect()
        self.assertIn("claim-owner-mismatch", self.kinds(result))
        out = module.format_report(result)
        self.assertIn("不是同一个人", out)
        self.assertIn("Cole", out)
        self.assertIn("Ivy", out)
        self.assertIn("2026-12-10 09:58", out)

    def test_role_mismatch_roster(self):
        self.write_current(
            "TASK-1", state="CLAIMED", claimed_by="Cole",
            claimed_at="2026-12-10T09:55:00+08:00",
            role="Executor（记录/文档）",
        )
        self.write_board([
            ("Cole", "工作中", "TASK-1", "2026-12-10 09:58", ""),
        ])
        module, result = self.collect()
        self.assertIn("role-mismatch-roster", self.kinds(result))
        out = module.format_report(result)
        self.assertIn("名册", out)
        self.assertIn("Cole", out)

    def test_role_mismatch_packet(self):
        packet = self.work / "TASK-1" / "packet.md"
        self.write_current(
            "TASK-1", state="CLAIMED", claimed_by="Cole",
            claimed_at="2026-12-10T09:55:00+08:00",
            role="Executor（代码）", package_path="TASK-1/packet.md",
        )
        packet.write_text("- 角色：Publish\n", encoding="utf-8")
        module, result = self.collect()
        self.assertIn("role-mismatch-packet", self.kinds(result))
        out = module.format_report(result)
        self.assertIn("任务包", out)

    def test_department_suffix_is_the_same_role(self):
        # 「Quality 部门」和任务包里的「Quality」是同一个角色，不能报漂移。
        packet = self.work / "TASK-1" / "packet.md"
        self.write_current(
            "TASK-1", state="CLAIMED", claimed_by="Cole",
            claimed_at="2026-12-10T09:55:00+08:00",
            role="Quality 部门", package_path="TASK-1/packet.md",
        )
        packet.write_text("- 角色：Quality\n", encoding="utf-8")
        _module, result = self.collect()
        self.assertNotIn("role-mismatch-packet", self.kinds(result))

    def test_packet_heading_longest_prefix(self):
        packet = self.work / "TASK-1" / "packet.md"
        self.write_current(
            "TASK-1", state="CLAIMED", claimed_by="Cole",
            claimed_at="2026-12-10T09:55:00+08:00",
            role="code", package_path="TASK-1/packet.md",
        )
        packet.write_text(
            "**你的角色：Executor（代码）部门。你不是 PM。**\n",
            encoding="utf-8",
        )
        self.write_board([
            ("Cole", "工作中", "TASK-1", "2026-12-10 09:58", ""),
        ])
        _module, result = self.collect()
        self.assertEqual(result.drifts, [])

    def test_current_unreadable(self):
        task_dir = self.work / "TASK-1"
        task_dir.mkdir()
        (task_dir / "CURRENT.json").write_text("{not json", encoding="utf-8")
        module, result = self.collect()
        self.assertIn("current-unreadable", self.kinds(result))
        out = module.format_report(result)
        self.assertIn("无法读取", out)
        self.assertIn("TASK-1", out)

    def test_board_unreadable(self):
        board = self.work / "KOS-ROLES-001" / "BOARD.md"
        board.unlink()
        board.mkdir()
        module, result = self.collect()
        self.assertIn("board-unreadable", self.kinds(result))
        out = module.format_report(result)
        self.assertIn("看板无法读取", out)

    def test_fail_on_drift_exits_one(self):
        self.write_current("TASK-1", state="READY_TO_DISPATCH")
        self.write_board([
            ("Cole", "工作中", "TASK-1", "2026-12-10 09:58", ""),
        ])
        plain = self.run_cli("--work-dir", str(self.work))
        self.assertEqual(plain.returncode, 0, plain.stderr)
        self.assertIn("RECONCILE: DRIFT", plain.stdout)
        strict = self.run_cli("--work-dir", str(self.work), "--fail-on-drift")
        self.assertEqual(strict.returncode, 1, strict.stderr)

    def test_dot_directories_are_not_tasks(self):
        hidden = self.work / ".hidden"
        hidden.mkdir()
        (hidden / "CURRENT.json").write_text("{}", encoding="utf-8")
        module, result = self.collect()
        self.assertEqual(result.tasks, 0)
        self.assertNotIn(".hidden", module.format_report(result))


class LiveDriftTest(ReconcileTestBase):
    def test_live_drift_hash_and_missing_sides(self):
        deploy = self.work / "deployed"
        deploy.mkdir()
        (deploy / "same.py").write_text("same\n", encoding="utf-8")
        (deploy / "diff.py").write_text("deploy-copy\n", encoding="utf-8")
        (deploy / "only-deploy.py").write_text("only deploy\n", encoding="utf-8")
        repo_scripts = self.work / "repo-scripts"
        repo_scripts.mkdir()
        (repo_scripts / "same.py").write_text("same\n", encoding="utf-8")
        (repo_scripts / "diff.py").write_text("repo-copy\n", encoding="utf-8")
        (repo_scripts / "only-repo.py").write_text("only repo\n", encoding="utf-8")
        module = load_reconcile()
        result = module.collect_live_drift(str(deploy), str(repo_scripts))
        names = {d["file"] for d in result.diffs}
        self.assertEqual(names, {"diff.py", "only-deploy.py", "only-repo.py"})
        out = module.format_live_report(result)
        self.assertIn("RECONCILE-LIVE: DRIFT 3", out)
        self.assertIn("缺失", out)
        self.assertIn("diff.py", out)
        before = {p.name: p.read_bytes() for p in deploy.glob("*.py")}
        proc = self.run_cli(
            "--work-dir", str(self.work),
            "--live-drift", "--deploy-dir", str(deploy),
            "--scripts-dir", str(repo_scripts),
        )
        after = {p.name: p.read_bytes() for p in deploy.glob("*.py")}
        self.assertEqual(before, after)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("RECONCILE-LIVE: DRIFT", proc.stdout)
        self.assertNotIn("RECONCILE: OK", proc.stdout)
        strict = self.run_cli(
            "--work-dir", str(self.work),
            "--live-drift", "--deploy-dir", str(deploy),
            "--scripts-dir", str(repo_scripts),
            "--fail-on-drift",
        )
        self.assertEqual(strict.returncode, 1)

    def test_forwarder_is_expected_and_does_not_fail(self):
        deploy = self.work / "deployed"
        deploy.mkdir()
        (deploy / "claim-check.py").write_text(
            "import os, sys\n"
            "TARGET = '/repo/scripts/kos/claim-check.py'\n"
            "os.execv(sys.executable, [sys.executable, '-I', TARGET])\n",
            encoding="utf-8",
        )
        repo_scripts = self.work / "repo-scripts"
        repo_scripts.mkdir()
        (repo_scripts / "claim-check.py").write_text("print('real tool')\n", encoding="utf-8")
        module = load_reconcile()
        result = module.collect_live_drift(str(deploy), str(repo_scripts))
        self.assertEqual([d["kind"] for d in result.diffs], ["forwarder"])
        out = module.format_live_report(result)
        self.assertIn("RECONCILE-LIVE: OK forwarders=1", out)
        self.assertIn("本就不同", out)
        strict = self.run_cli(
            "--live-drift", "--deploy-dir", str(deploy),
            "--scripts-dir", str(repo_scripts), "--fail-on-drift",
        )
        self.assertEqual(strict.returncode, 0, strict.stderr)
        self.assertIn("本就不同", strict.stdout)

    def test_without_live_drift_flag_skips_deploy_compare(self):
        # 不传 --live-drift 时，即使旁边有一份不一样的脚本，也不做哈希比较。
        proc = self.run_cli("--work-dir", str(self.work))
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertNotIn("RECONCILE-LIVE", proc.stdout)


if __name__ == "__main__":
    unittest.main()
