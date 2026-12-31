"""kit 侧 ack 子命令（G1）测试：销账写入 REPORT_ACK.json。

覆盖：
- 两根分离：报告在任务根（KOS_HOME），台账写看板根（KOS_STATE_HOME 归一）；
- 幂等：(rel, sha256) 双匹配 → ACK-NOOP；
- HASH-DRIFT：报告改动后普通 ack 拒绝、--reack 显式重冻结；
- lint 闸门：失败拦截、--no-lint-gate 豁免留痕、--reack 豁免留痕；
- 首行终态校验：裸状态词 / legacy 尾缀 / CJK 前缀；非终态拒绝；
- 报告越出任务根 → 拒绝；显式 --work-dir 单根行为不变。
全部在临时目录里跑，不碰 ~/.kos 与 ~/.kos-work。
"""

import contextlib
import hashlib
import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))

import kos_pm_poll  # noqa: E402

STATE_ENV = ("KOS_STATE_HOME", "KOS_WORK_DIR", "KOS_HOME")


class EnvMixin:
    def save_env(self):
        self._saved = {k: os.environ.get(k) for k in STATE_ENV}
        for k in STATE_ENV:
            os.environ.pop(k, None)

    def restore_env(self):
        for k, v in self._saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


def make_board_root(path):
    """最小看板根：KOS-ROLES-001/BOARD.md + roles/ROSTER.md。"""
    roles = Path(path) / "KOS-ROLES-001"
    (roles / "roles").mkdir(parents=True, exist_ok=True)
    (roles / "BOARD.md").write_text(
        "# 岗位牌子\n| 名字 | 牌子 | 任务 | 更新时间 | 备注 |\n|---|---|---|---|---|\n",
        encoding="utf-8")
    (roles / "roles" / "ROSTER.md").write_text(
        "# 名册\n\n| 名字 | 角色 | 当前担任者 | 角色卡 |\n|---|---|---|---|\n",
        encoding="utf-8")
    return Path(path)


def write_report(path, first_line="DONE", second_line="Tester (Executor)",
                 body="body\n\n看板角色：Tester 已交卸\n"):
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(f"{first_line}\n{second_line}\n\n{body}", encoding="utf-8")
    return p


def run_ack(argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        rc = kos_pm_poll.main(argv)
    return rc, out.getvalue(), err.getvalue()


class AckTwoRootsTests(EnvMixin, unittest.TestCase):
    """KOS_STATE_HOME（看板根） + KOS_HOME（任务根）分离下 ack 的落点与内容。"""

    def setUp(self):
        self.save_env()
        self.tmp = tempfile.TemporaryDirectory()
        base = Path(self.tmp.name)
        self.state = base / "state"
        make_board_root(self.state / "kanban")
        self.tasks = base / "tasks"
        self.report = write_report(self.tasks / "TASK-001" / "reports" / "code-r1.md")
        os.environ["KOS_STATE_HOME"] = str(self.state)
        os.environ["KOS_HOME"] = str(self.tasks)

    def tearDown(self):
        self.restore_env()
        self.tmp.cleanup()

    def ledger(self):
        return self.state / "kanban" / "REPORT_ACK.json"

    def test_ack_writes_ledger_to_board_root_keyed_by_task_root_rel(self):
        rc, out, err = run_ack(["ack", str(self.report)])
        self.assertEqual(rc, 0, err)
        self.assertTrue(out.startswith("ACKED TASK-001/reports/code-r1.md status=DONE sha256="), out)
        self.assertTrue(self.ledger().is_file())
        # 台账只落在看板根；任务根里不留 REPORT_ACK.json
        self.assertFalse((self.tasks / "REPORT_ACK.json").exists())
        book = json.loads(self.ledger().read_text(encoding="utf-8"))
        rec = book["acked"]["TASK-001/reports/code-r1.md"]
        self.assertEqual(rec["sha256"], hashlib.sha256(self.report.read_bytes()).hexdigest())
        self.assertEqual(rec["lint_gate"], "passed")
        self.assertIn("acked_at", rec)
        self.assertNotIn("legacy", rec)

    def test_ack_preserves_unrelated_ledger_entries(self):
        self.ledger().write_text(json.dumps(
            {"acked": {"OTHER-001/reports/x.md": {"sha256": "0" * 64, "acked_at": "x"}}},
            indent=2), encoding="utf-8")
        rc, out, err = run_ack(["ack", str(self.report)])
        self.assertEqual(rc, 0, err)
        book = json.loads(self.ledger().read_text(encoding="utf-8"))
        self.assertIn("OTHER-001/reports/x.md", book["acked"])
        self.assertIn("TASK-001/reports/code-r1.md", book["acked"])

    def test_ack_is_idempotent_noop(self):
        rc1, _, err = run_ack(["ack", str(self.report)])
        self.assertEqual(rc1, 0, err)
        before = self.ledger().read_bytes()
        rc2, out, err = run_ack(["ack", str(self.report)])
        self.assertEqual(rc2, 0, err)
        self.assertTrue(out.startswith("ACK-NOOP TASK-001/reports/code-r1.md sha256="), out)
        self.assertEqual(self.ledger().read_bytes(), before)

    def test_hash_drift_refused_then_reack(self):
        rc1, _, err = run_ack(["ack", str(self.report)])
        self.assertEqual(rc1, 0, err)
        old_sha = json.loads(self.ledger().read_text(encoding="utf-8"))["acked"][
            "TASK-001/reports/code-r1.md"]["sha256"]
        before = self.ledger().read_bytes()
        with open(self.report, "a", encoding="utf-8") as fh:
            fh.write("drifted\n")
        rc2, out, err = run_ack(["ack", str(self.report)])
        self.assertEqual(rc2, 1)
        self.assertIn("HASH-DRIFT", err)
        self.assertEqual(self.ledger().read_bytes(), before, "drift 被拒时不得改台账")
        rc3, out, err = run_ack(["ack", str(self.report), "--reack"])
        self.assertEqual(rc3, 0, err)
        self.assertTrue(out.startswith("REACKED TASK-001/reports/code-r1.md"), out)
        self.assertIn(f"(was {old_sha})", out)
        rec = json.loads(self.ledger().read_text(encoding="utf-8"))["acked"][
            "TASK-001/reports/code-r1.md"]
        self.assertEqual(rec["sha256"], hashlib.sha256(self.report.read_bytes()).hexdigest())
        self.assertEqual(rec["lint_gate"], "skipped:reack")

    def test_non_terminal_first_line_rejected(self):
        bad = write_report(self.tasks / "TASK-002" / "reports" / "x.md", first_line="IN-PROGRESS")
        rc, out, err = run_ack(["ack", str(bad)])
        self.assertEqual(rc, 1)
        self.assertIn("not a terminal-state report", err)
        self.assertIn("HINT:", err)
        self.assertFalse(self.ledger().exists())

    def test_doneish_is_not_terminal(self):
        bad = write_report(self.tasks / "TASK-002" / "reports" / "y.md", first_line="DONEISH")
        rc, _, _ = run_ack(["ack", str(bad)])
        self.assertEqual(rc, 1)
        self.assertFalse(self.ledger().exists())

    def test_report_outside_task_root_rejected(self):
        with tempfile.TemporaryDirectory() as other:
            stray = write_report(Path(other) / "TASK-001" / "reports" / "z.md")
            rc, out, err = run_ack(["ack", str(stray)])
        self.assertEqual(rc, 1)
        self.assertIn("outside managed task root", err)
        self.assertFalse(self.ledger().exists())

    def test_missing_report_arg_returns_2(self):
        rc, _, _ = run_ack(["ack"])
        self.assertEqual(rc, 2)

    def test_missing_report_file_returns_1(self):
        rc, _, err = run_ack(["ack", str(self.tasks / "nope" / "reports" / "x.md")])
        self.assertEqual(rc, 1)
        self.assertIn("report not found", err)


class AckGatesTests(EnvMixin, unittest.TestCase):
    """lint 闸门 / legacy 首行 的行为。"""

    def setUp(self):
        self.save_env()
        self.tmp = tempfile.TemporaryDirectory()
        base = Path(self.tmp.name)
        self.state = base / "state"
        make_board_root(self.state / "kanban")
        self.tasks = base / "tasks"
        os.environ["KOS_STATE_HOME"] = str(self.state)
        os.environ["KOS_HOME"] = str(self.tasks)

    def tearDown(self):
        self.restore_env()
        self.tmp.cleanup()

    def ledger(self):
        return self.state / "kanban" / "REPORT_ACK.json"

    def test_lint_gate_blocks_bad_report_then_bypass_records_skip(self):
        # 首行终态可过 ack 校验，但第二行为空 → kit lint 判「第二行为空」
        bad = write_report(self.tasks / "TASK-003" / "reports" / "x.md", second_line="")
        rc, out, err = run_ack(["ack", str(bad)])
        self.assertEqual(rc, 1)
        self.assertIn("LINT-GATE:", err)
        self.assertFalse(self.ledger().exists())
        rc2, out, _ = run_ack(["ack", str(bad), "--no-lint-gate"])
        self.assertEqual(rc2, 0)
        rec = json.loads(self.ledger().read_text(encoding="utf-8"))["acked"][
            "TASK-003/reports/x.md"]
        self.assertEqual(rec["lint_gate"], "skipped:no-lint-gate")

    def test_legacy_suffix_first_line_accepted_and_recorded(self):
        p = write_report(self.tasks / "TASK-004" / "reports" / "x.md",
                         first_line="DONE — done with note")
        rc, out, err = run_ack(["ack", str(p)])
        self.assertEqual(rc, 0, err)
        self.assertIn("status=DONE", out)
        self.assertTrue(out.rstrip().endswith(" legacy"), out)
        rec = json.loads(self.ledger().read_text(encoding="utf-8"))["acked"][
            "TASK-004/reports/x.md"]
        self.assertTrue(rec.get("legacy"))

    def test_cjk_prefix_first_line_accepted_as_legacy(self):
        # kit lint 的合法首行表尚未接 CJK 前缀，所以走 --no-lint-gate 只验分类
        p = write_report(self.tasks / "TASK-005" / "reports" / "x.md",
                         first_line="终态 PASS — 已复核", second_line="Tester (Executor)")
        rc, out, err = run_ack(["ack", str(p), "--no-lint-gate"])
        self.assertEqual(rc, 0, err)
        self.assertIn("status=PASS", out)
        rec = json.loads(self.ledger().read_text(encoding="utf-8"))["acked"][
            "TASK-005/reports/x.md"]
        self.assertTrue(rec.get("legacy"))


class AckExplicitWorkDirTests(EnvMixin, unittest.TestCase):
    """显式 --work-dir 保持旧的单根行为（任务根 = 看板根）。"""

    def setUp(self):
        self.save_env()
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name) / "root"
        make_board_root(self.root)
        self.report = write_report(self.root / "TASK-006" / "reports" / "x.md")

    def tearDown(self):
        self.restore_env()
        self.tmp.cleanup()

    def test_work_dir_before_subcommand(self):
        rc, out, err = run_ack(["--work-dir", str(self.root), "ack", str(self.report)])
        self.assertEqual(rc, 0, err)
        self.assertIn("ACKED TASK-006/reports/x.md", out)
        self.assertTrue((self.root / "REPORT_ACK.json").is_file())

    def test_work_dir_after_subcommand(self):
        rc, out, err = run_ack(["ack", str(self.report), "--work-dir", str(self.root)])
        self.assertEqual(rc, 0, err)
        self.assertTrue((self.root / "REPORT_ACK.json").is_file())

    def test_poll_json_still_works(self):
        rc, out, err = run_ack(["--work-dir", str(self.root), "--json"])
        self.assertEqual(rc, 0, err)
        data = json.loads(out)
        self.assertIn("active_lines", data)


if __name__ == "__main__":
    unittest.main()
