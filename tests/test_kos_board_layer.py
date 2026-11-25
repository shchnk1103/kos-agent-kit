"""KOS-AGENT-KIT-BOARD-LAYER-001: generic KOS board data layer in kos-agent-kit.

Covers:
- work-dir resolution (--work-dir / KOS_WORK_DIR, no hard-coded Universe Keyboard path)
- ROSTER.md department resolution (department pools with fallback to the person-table role)
- ``lines`` text table carries the 5-column layout with ``部门``
- ``show --json`` / ``lines --json`` / ``kos_pm_poll.py --json`` field completeness
- low-disk warning threshold logic (< 15 GiB available)

Standard library only; everything runs inside temporary fixture directories.
"""

import contextlib
import json
import os
import sys
import shutil
import tempfile
import subprocess
import threading
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import kos_board  # noqa: E402
import kos_pm_poll  # noqa: E402

ROSTER_CONTENT = """# 名册（试行）
| 名字 | 角色 | 当前担任者 | 角色卡 |
|---|---|---|---|
| Jack | PM | Claude | Jack.md |
| Lucy | Executor（代码） | Alma-Lucy | Lucy.md |
| Cole | Executor（代码） | Codex | Cole.md |
| Wendy | Executor（记录/文档） | Alma Developer | Wendy.md |
| Quinn | Quality | Evaluator | Quinn.md |
| Nick | Architect | Gemini | Nick.md |
| Alex | 独立 Architecture 审查 | Antigravity | Alex.md |

## 部门池与流转规则

| 部门池 | 全员名单 | 对应单卡 |
|---|---|---|
| Preflight 部门 | Pete、Reed | Pete.md、Reed.md |
| Executor（代码）部门 | Cole、Lucy、Ivy | Cole.md、Lucy.md、Ivy.md |
| Executor（文档）部门 | Sam、Wendy | Sam.md、Wendy.md |
| Quality 部门 | Quinn、Maya | Quinn.md、Maya.md |
| 架构 / 设计 | Nick（设计）、Alex（架构审查） | Nick.md、Alex.md |
"""

BOARD_CONTENT = """# 岗位牌子
| 名字 | 牌子 | 任务 | 更新时间 | 备注 |
|---|---|---|---|---|
| Lucy | 工作中 | KOS-DEMO-TASK-001 | {ts} | 执行中 |
| Cole | 空闲 | | | |
| Wendy | 空闲 | | | |
| Quinn | 空闲 | | | |
| Nick | 空闲 | | | |
| Alex | 空闲 | | | |
| Jack | 空闲 | | | |
"""


@contextlib.contextmanager
def make_work_dir(roster_in_roles_subdir=True, with_report=False, terminal_status="DONE"):
    """Build a throw-away KOS work directory fixture."""
    tmp = tempfile.mkdtemp(prefix="kos-board-fixture-")
    roles = Path(tmp) / "KOS-ROLES-001"
    roster_path = roles / ("roles/ROSTER.md" if roster_in_roles_subdir else "ROSTER.md")
    roster_path.parent.mkdir(parents=True, exist_ok=True)
    roster_path.write_text(ROSTER_CONTENT, encoding="utf-8")
    ts = time.strftime("%Y-%m-%d %H:%M")
    (roles / "BOARD.md").write_text(BOARD_CONTENT.format(ts=ts), encoding="utf-8")
    if with_report:
        rpt = Path(tmp) / "KOS-DEMO-TASK-001" / "reports" / "demo-r1.md"
        rpt.parent.mkdir(parents=True, exist_ok=True)
        rpt.write_text(f"{terminal_status} 实名：测试\nSHA-256：abc\n", encoding="utf-8")
    try:
        yield tmp
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


class WorkDirResolutionTest(unittest.TestCase):
    """--work-dir 与 KOS_WORK_DIR 环境变量均可指定项目目录；默认回落到 ~/.kos-work/Universe-Keyboard。"""

    def test_work_dir_flag_wins_over_env(self):
        with make_work_dir() as wd_flag, make_work_dir() as wd_env:
            argv = ["show", "--work-dir", wd_flag]
            parsed = kos_board.parse_args(argv)
            self.assertEqual(kos_board.resolve_work_dir(parsed), wd_flag)

    def test_env_used_when_no_flag(self):
        with make_work_dir() as wd:
            old = os.environ.get("KOS_WORK_DIR")
            os.environ["KOS_WORK_DIR"] = wd
            try:
                parsed = kos_board.parse_args(["show"])
                self.assertEqual(kos_board.resolve_work_dir(parsed), wd)
            finally:
                if old is None:
                    os.environ.pop("KOS_WORK_DIR", None)
                else:
                    os.environ["KOS_WORK_DIR"] = old

    def test_default_without_flag_or_env_is_universe_keyboard_home(self):
        old = os.environ.get("KOS_WORK_DIR")
        os.environ.pop("KOS_WORK_DIR", None)
        try:
            parsed = kos_board.parse_args(["show"])
            self.assertEqual(kos_board.resolve_work_dir(parsed),
                             os.path.expanduser("~/.kos-work/Universe-Keyboard"))
        finally:
            if old is not None:
                os.environ["KOS_WORK_DIR"] = old


class RosterDepartmentTest(unittest.TestCase):
    """ROSTER.md 部门解析：部门池优先，人员表角色兜底，两处位置均支持。"""

    def test_department_from_pool_table(self):
        with make_work_dir() as wd:
            roster = kos_board.load_roster(wd)
            deps = dict(roster.departments)
            self.assertEqual(deps["Lucy"], "Executor（代码）部门")
            self.assertEqual(deps["Wendy"], "Executor（文档）部门")
            self.assertEqual(deps["Quinn"], "Quality 部门")

    def test_department_falls_back_to_person_role_when_no_pool(self):
        with make_work_dir() as wd:
            roster = kos_board.load_roster(wd)
            deps = dict(roster.departments)
            # Jack 不在任何部门池 → 回退人员表角色
            self.assertEqual(deps["Jack"], "PM")

    def test_roster_at_roles_subdir_and_top_level_both_supported(self):
        with make_work_dir(roster_in_roles_subdir=True) as wd1, make_work_dir(roster_in_roles_subdir=False) as wd2:
            r1 = kos_board.load_roster(wd1)
            r2 = kos_board.load_roster(wd2)
            self.assertEqual(dict(r1.departments), dict(r2.departments))

    def test_names_cover_all_roster_rows(self):
        with make_work_dir() as wd:
            roster = kos_board.load_roster(wd)
            self.assertIn("Lucy", roster.names)
            self.assertIn("Alex", roster.names)


class LinesTextTableTest(unittest.TestCase):
    """lines 文本表输出 5 列：| 线 | 部门 | 成员 | 任务 | 挂牌时间 |。"""

    def test_lines_has_department_column(self):
        with make_work_dir() as wd:
            out = kos_board.cmd_lines_output(wd, target=3)
            self.assertIn("| 线 | 部门 | 成员 | 任务 | 挂牌时间 |", out)
            self.assertIn("Executor（代码）部门", out)
            self.assertIn("Lucy", out)

    def test_lines_text_via_cli_stdout(self):
        with make_work_dir() as wd:
            import io
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                kos_board.main(["lines", "--work-dir", wd, "--no-reports"])
            out = buf.getvalue()
            self.assertIn("| 线 | 部门 | 成员 | 任务 | 挂牌时间 |", out)
            self.assertIn("KOS-DEMO-TASK-001", out)


class BoardJsonTest(unittest.TestCase):
    """--json 输出结构自洽，字段完整，可被未来 SwiftUI KOSBar 直接解码。"""

    MEMBER_FIELDS = {"name", "department", "status", "task", "since", "note", "stale_report_warning"}
    TOP_FIELDS = {"work_dir", "generated_at", "members"}

    def test_show_json_field_completeness(self):
        with make_work_dir() as wd:
            data = json.loads(kos_board.show_json(wd))
            self.assertEqual(self.TOP_FIELDS, set(data.keys()))
            self.assertEqual(data["work_dir"], wd)
            names = {m["name"] for m in data["members"]}
            self.assertIn("Lucy", names)
            for m in data["members"]:
                self.assertEqual(self.MEMBER_FIELDS, set(m.keys()))

    def test_show_json_department_and_stale_warning(self):
        with make_work_dir(with_report=True) as wd:
            data = json.loads(kos_board.show_json(wd))
            lucy = next(m for m in data["members"] if m["name"] == "Lucy")
            self.assertEqual(lucy["department"], "Executor（代码）部门")
            self.assertEqual(lucy["status"], "工作中")
            self.assertEqual(lucy["task"], "KOS-DEMO-TASK-001")
            self.assertTrue(lucy["stale_report_warning"])

    def test_show_json_no_warning_without_report(self):
        with make_work_dir(with_report=False) as wd:
            data = json.loads(kos_board.show_json(wd))
            lucy = next(m for m in data["members"] if m["name"] == "Lucy")
            self.assertFalse(lucy["stale_report_warning"])

    def test_lines_json_field_completeness(self):
        with make_work_dir() as wd:
            data = json.loads(kos_board.lines_json(wd, target=3))
            self.assertIn("lines", data)
            self.assertIn("work_dir", data)
            self.assertIn("generated_at", data)
            self.assertEqual(len(data["lines"]), 1)
            entry = data["lines"][0]
            self.assertTrue(self.MEMBER_FIELDS <= set(entry.keys()))
            self.assertEqual(entry["name"], "Lucy")
            self.assertEqual(entry["department"], "Executor（代码）部门")

    def test_lines_json_via_cli_flag(self):
        with make_work_dir() as wd:
            import io
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                kos_board.main(["lines", "--json", "--work-dir", wd, "--no-reports"])
            data = json.loads(buf.getvalue())
            self.assertIn("lines", data)


class PmPollJsonTest(unittest.TestCase):
    """kos_pm_poll --json：recent_reports / active_lines（带 department）/ idle_count / disk。"""

    def test_poll_json_field_completeness(self):
        with make_work_dir(with_report=True) as wd:
            data = json.loads(kos_pm_poll.poll_json(wd))
            for key in ("work_dir", "generated_at", "recent_reports", "active_lines", "idle_count", "disk"):
                self.assertIn(key, data)
            self.assertEqual(data["work_dir"], wd)
            self.assertEqual(len(data["recent_reports"]), 1)
            self.assertEqual(data["active_lines"][0]["name"], "Lucy")
            self.assertIn("department", data["active_lines"][0])

    def test_poll_json_idle_count(self):
        with make_work_dir() as wd:
            data = json.loads(kos_pm_poll.poll_json(wd))
            # 7 名成员 1 人在跑 → 6 空闲
            self.assertEqual(data["idle_count"], 6)

    def test_disk_low_warning_threshold(self):
        self.assertTrue(kos_pm_poll.low_disk_warning(14.99))
        self.assertFalse(kos_pm_poll.low_disk_warning(15.0))
        self.assertFalse(kos_pm_poll.low_disk_warning(32.5))

    def test_disk_block_fields(self):
        with make_work_dir() as wd:
            data = json.loads(kos_pm_poll.poll_json(wd))
            disk = data["disk"]
            for key in ("available_gib", "total_gib", "used_percent", "low_disk_warning"):
                self.assertIn(key, disk)
            self.assertIsInstance(disk["low_disk_warning"], bool)

    def test_poll_json_via_cli_flag(self):
        with make_work_dir() as wd:
            import io
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = kos_pm_poll.main(["--work-dir", wd, "--json"])
            self.assertEqual(rc, 0)
            data = json.loads(buf.getvalue())
            self.assertIn("active_lines", data)




# ---------------------------------------------------------------- claim（O117/O118/O120）

BOARD_ALL_CODE_BUSY_CONTENT = """# 岗位牌子
| 名字 | 牌子 | 任务 | 更新时间 | 备注 |
|---|---|---|---|---|
| Lucy | 工作中 | KOS-OTHER-001 | {ts} | 执行中 |
| Cole | 工作中 | KOS-OTHER-002 | {ts} | 执行中 |
| Ivy | 工作中 | KOS-OTHER-003 | {ts} | 执行中 |
| Wendy | 空闲 | | | |
| Quinn | 空闲 | | | |
| Nick | 空闲 | | | |
| Alex | 空闲 | | | |
| Jack | 空闲 | | | |
"""

BOARD_LUCY_SAME_TASK_CONTENT = """# 岗位牌子
| 名字 | 牌子 | 任务 | 更新时间 | 备注 |
|---|---|---|---|---|
| Lucy | 工作中 | {task} | {ts} | 执行中 |
| Cole | 空闲 | | | |
| Ivy | 空闲 | | | |
| Wendy | 空闲 | | | |
| Quinn | 空闲 | | | |
| Nick | 空闲 | | | |
| Alex | 空闲 | | | |
| Jack | 空闲 | | | |
"""

BOARD_PATH = "KOS-ROLES-001/BOARD.md"


def _overwrite_board(work_dir: str, content: str) -> None:
    ts = time.strftime("%Y-%m-%d %H:%M")
    (Path(work_dir) / BOARD_PATH).write_text(content.format(ts=ts, task="KOS-WAIT-TASK-001"),
                                             encoding="utf-8")


def _run_claim(work_dir: str, extra: list, timeout: float = 15.0):
    proc = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "kos_board.py"),
         "claim", "--role", "Executor（代码）", "--task", "KOS-WAIT-TASK-001",
         "--work-dir", work_dir] + extra,
        capture_output=True, text=True, timeout=timeout)
    return proc


class ClaimWaitTest(unittest.TestCase):
    """O120：claim --wait 自动轮询排队（默认 --wait 0 保持立即失败）。"""

    def test_role_aliases_include_executor_and_publish(self):
        self.assertEqual(kos_board.ROLE_ALIASES.get("executor（代码）"), "Executor（代码）")
        self.assertEqual(kos_board.ROLE_ALIASES.get("executor（文档）"), "Executor（记录/文档）")
        self.assertEqual(kos_board.ROLE_ALIASES.get("publish"), "Executor（记录/文档）")

    def test_wait0_all_busy_fails_immediately(self):
        with make_work_dir() as wd:
            _overwrite_board(wd, BOARD_ALL_CODE_BUSY_CONTENT)
            t0 = time.monotonic()
            proc = _run_claim(wd, ["--wait", "0"])
            elapsed = time.monotonic() - t0
            self.assertEqual(proc.returncode, 1)
            self.assertIn("CLAIM: NONE", proc.stderr)
            self.assertLess(elapsed, 2.0)

    def test_wait_success_after_release(self):
        with make_work_dir() as wd:
            _overwrite_board(wd, BOARD_ALL_CODE_BUSY_CONTENT)
            board = Path(wd) / BOARD_PATH

            def release_cole_later():
                time.sleep(0.8)
                board.write_text(board.read_text(encoding="utf-8")
                                 .replace("| Cole | 工作中 |", "| Cole | 空闲 |"),
                                 encoding="utf-8")

            th = threading.Thread(target=release_cole_later, daemon=True)
            th.start()
            proc = _run_claim(wd, ["--wait", "6", "--interval", "0.2"])
            th.join()
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertIn("CLAIMED: Cole", proc.stdout)
            # 牌子确实被原子置为工作中
            self.assertIn("| Cole | 工作中 | KOS-WAIT-TASK-001 |",
                          board.read_text(encoding="utf-8"))

    def test_wait_timeout_exits_1(self):
        with make_work_dir() as wd:
            _overwrite_board(wd, BOARD_ALL_CODE_BUSY_CONTENT)
            proc = _run_claim(wd, ["--wait", "0.6", "--interval", "0.2"])
            self.assertEqual(proc.returncode, 1)
            self.assertIn("超时", proc.stderr)
            self.assertIn("CLAIM: NONE", proc.stderr)

    def test_already_active_blocks_even_with_wait(self):
        with make_work_dir() as wd:
            _overwrite_board(wd, BOARD_LUCY_SAME_TASK_CONTENT)
            t0 = time.monotonic()
            proc = _run_claim(wd, ["--wait", "5", "--interval", "0.2"])
            elapsed = time.monotonic() - t0
            self.assertEqual(proc.returncode, 1)
            self.assertIn("ALREADY_ACTIVE", proc.stderr)
            self.assertLess(elapsed, 2.0)
if __name__ == "__main__":
    unittest.main()
