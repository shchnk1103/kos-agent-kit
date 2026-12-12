"""KOS-STATE-HOME-KANBAN-ROOT-001：KOS_STATE_HOME 的「看板根」语义归一测试。

覆盖任务书要求的四个用例、KOSBar parity 矩阵，以及「KOS_HOME 语义没被这次改动碰到」的回归。

- 现场根 = env 指的那一层（~/.kos）；看板根 = 真正放着 KOS-ROLES-001/BOARD.md 的那层。
- 归一规则与 KOSBar（SettingsStore.resolveKanbanDir）逐条一致。

全部使用临时目录（临时 HOME + 临时现场），不读写真实 ~/.kos 与 ~/.kos-work。
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))

import kos_state_home  # noqa: E402
import kos_board  # noqa: E402

VERIFY = SCRIPTS / "kos_state_verify.py"
BOARD = SCRIPTS / "kos_board.py"
NEW_TASK_DIR = SCRIPTS / "new_task_dir.sh"

# 看板标记文件（相对看板根）——与 KOSBar 的 workDirMarker 同一份约定。
MARKER = "KOS-ROLES-001/BOARD.md"


# ---------------------------------------------------------------- helpers

def make_board_root(path, names=("Alice", "Bob")):
    """造一个「看板根」布局：<path>/KOS-ROLES-001/BOARD.md + roles/ROSTER.md。

    少了 roles/ROSTER.md 的话 kos_board 的 members 恒为空（名册驱动输出），
    「看板非空」就无从断言，所以这里一并造最小名册。
    """
    roles = Path(path) / "KOS-ROLES-001"
    (roles / "roles").mkdir(parents=True, exist_ok=True)
    board = ["# 岗位牌子",
             "| 名字 | 牌子 | 任务 | 更新时间 | 备注 |",
             "|---|---|---|---|---|"]
    for n in names:
        board.append("| %s | 空闲 |  |  |  |" % n)
    (roles / "BOARD.md").write_text("\n".join(board) + "\n", encoding="utf-8")
    roster = ["# 名册（测试用）",
              "",
              "| 名字 | 角色 | 当前担任者 | 角色卡 |",
              "|---|---|---|---|"]
    for n in names:
        roster.append("| %s | Executor（代码） | Tester | %s.md |" % (n, n))
    (roles / "roles" / "ROSTER.md").write_text("\n".join(roster) + "\n", encoding="utf-8")
    return Path(path)


def board_members(work_dir):
    """用 kos_board 的读路径取成员表（空表说明看板没读到）。"""
    return json.loads(kos_board.show_json(str(work_dir)))["members"]


def swift_reference_board_root(value, file_exists):
    """按 KOSBar SettingsStore.resolveKanbanDir 的写法独立实现一遍。

    Swift 版保留 env 值的书写风格（"~/.kos" → "~/.kos/kanban"），
    这里照抄它的判断顺序与返回值写法，用来跟 Python 版逐条对拍。
    """
    expanded = os.path.expanduser(value)
    if file_exists(os.path.join(expanded, MARKER)):
        return value
    kanban = os.path.join(expanded, "kanban")
    if file_exists(os.path.join(kanban, MARKER)):
        return os.path.join(value, "kanban")
    return value


# ---------------------------------------------------------------- 归一规则本身

class BoardRootNormalizationTests(unittest.TestCase):
    """resolve_board_root 的三条规则（与 KOSBar 一致）。"""

    def test_marker_at_root_keeps_root(self):
        """标记文件在根上 → 根就是看板根。"""
        with tempfile.TemporaryDirectory() as tmp:
            make_board_root(tmp)
            self.assertEqual(kos_state_home.resolve_board_root(tmp),
                             os.path.expanduser(tmp))

    def test_marker_under_kanban_appends_kanban(self):
        """标记文件在 kanban/ 下 → 看板根是 <值>/kanban。"""
        with tempfile.TemporaryDirectory() as tmp:
            make_board_root(os.path.join(tmp, "kanban"))
            self.assertEqual(kos_state_home.resolve_board_root(tmp),
                             os.path.join(os.path.expanduser(tmp), "kanban"))

    def test_no_marker_passes_through(self):
        """两边都没有标记 → 原值透传（fail-closed：不回落、不创建）。"""
        with tempfile.TemporaryDirectory() as tmp:
            resolved = kos_state_home.resolve_board_root(tmp)
            self.assertEqual(resolved, os.path.expanduser(tmp))
            # 解析器只读不写：没有凭空造出 kanban/ 子目录
            self.assertFalse(os.path.exists(os.path.join(tmp, "kanban")))

    def test_kanban_root_is_not_nested_twice(self):
        """<值>/kanban 已经是看板根时不能再套一层 kanban/kanban。"""
        with tempfile.TemporaryDirectory() as tmp:
            make_board_root(os.path.join(tmp, "kanban"))
            resolved = kos_state_home.resolve_board_root(os.path.join(tmp, "kanban"))
            self.assertEqual(resolved, os.path.join(os.path.expanduser(tmp), "kanban"))
            self.assertNotIn("kanban/kanban", resolved)

    def test_injected_file_exists_drives_all_three_rules(self):
        """判定函数可注入 → 三条规则不依赖真实文件系统。"""
        def only_root(p):
            return p == os.path.join("/site", MARKER)

        def only_kanban(p):
            return p == os.path.join("/site", "kanban", MARKER)

        def nothing(p):
            return False

        self.assertEqual(kos_state_home.resolve_board_root("/site", file_exists=only_root), "/site")
        self.assertEqual(kos_state_home.resolve_board_root("/site", file_exists=only_kanban), "/site/kanban")
        self.assertEqual(kos_state_home.resolve_board_root("/site", file_exists=nothing), "/site")

    def test_resolve_does_not_normalize_explicit_or_legacy_default(self):
        """显式参数与旧默认都不做归一（保证无 env 时行为与今天逐字相同）。"""
        with tempfile.TemporaryDirectory() as tmp:
            make_board_root(os.path.join(tmp, "kanban"))
            env = {"KOS_STATE_HOME": os.path.join(tmp, "kanban")}
            self.assertEqual(kos_state_home.resolve(explicit=tmp, env=env),
                             os.path.expanduser(tmp))
            self.assertEqual(kos_state_home.resolve(env={}),
                             os.path.expanduser(kos_state_home.LEGACY_STATE_HOME))


# ---------------------------------------------------------------- 任务书的四个用例

class FourRequiredCasesTests(unittest.TestCase):
    """任务书「必须覆盖的四个用例」逐条落地。"""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.home = Path(self._tmp.name)
        # 新现场布局：看板在 <HOME>/.kos/kanban 下（与真实现场一致）。
        make_board_root(self.home / ".kos" / "kanban")
        (self.home / ".kos" / "kanban" / "QUEUE.json").write_text('{"lines": []}', encoding="utf-8")
        # 旧现场布局：看板直接在 <HOME>/.kos-work/Universe-Keyboard 下。
        make_board_root(self.home / ".kos-work" / "Universe-Keyboard")
        (self.home / ".kos-work" / "Universe-Keyboard" / "QUEUE.json").write_text(
            '{"lines": []}', encoding="utf-8")

    def _env(self, **extra):
        """一份只带指定变量的环境（KOS_STATE_HOME / KOS_WORK_DIR 默认不设）。"""
        env = {"PATH": os.environ.get("PATH", ""), "HOME": str(self.home)}
        env.update(extra)
        return env

    def test_case1_legacy_fallback_unchanged(self):
        """用例 1：未设 env → 旧默认路径，逐字相同，看板非空。"""
        env = self._env()
        with patch.dict(os.environ, env, clear=True):
            resolved = kos_state_home.resolve(env=env)
            self.assertEqual(resolved,
                             os.path.join(str(self.home), ".kos-work", "Universe-Keyboard"))
            self.assertTrue(board_members(resolved), "旧默认路径下看板应可读")

    def test_case2_new_state_home_resolves_to_kanban(self):
        """用例 2：KOS_STATE_HOME=~/.kos → ~/.kos/kanban，看板非空（与 KOSBar 一致）。"""
        env = self._env(KOS_STATE_HOME="~/.kos")
        with patch.dict(os.environ, env, clear=True):
            resolved = kos_state_home.resolve(env=env)
            self.assertEqual(resolved, os.path.join(str(self.home), ".kos", "kanban"))
            self.assertTrue(board_members(resolved), "新现场路径下看板应可读")

    def test_case3_kanban_root_not_nested(self):
        """用例 3：KOS_STATE_HOME=~/.kos/kanban → 原样，不得 kanban/kanban 套娃。"""
        env = self._env(KOS_STATE_HOME="~/.kos/kanban")
        with patch.dict(os.environ, env, clear=True):
            resolved = kos_state_home.resolve(env=env)
            self.assertEqual(resolved, os.path.join(str(self.home), ".kos", "kanban"))
            self.assertNotIn("kanban/kanban", resolved)
            self.assertTrue(board_members(resolved), "看板根下看板应可读")

    def test_case4_invalid_dir_fails_closed(self):
        """用例 4：KOS_STATE_HOME=~/.kos/does-not-exist → 明确报错，不创建、不回落。"""
        missing = self.home / ".kos" / "does-not-exist"
        env = self._env(KOS_STATE_HOME="~/.kos/does-not-exist")
        with patch.dict(os.environ, env, clear=True):
            args = kos_board.argparse.Namespace(work_dir=None)
            with self.assertRaises(FileNotFoundError) as ctx:
                kos_board.resolve_work_dir(args)
            self.assertIn(str(missing), str(ctx.exception))
            self.assertFalse(missing.exists(), "不得凭空创建目录")
            # 没被回落成旧默认：报错里的路径必须是无效路径本身，而不是旧默认现场根。
            # 只断言本测试临时 HOME 下的旧默认路径（<home>/.kos-work），
            # 不能用裸字符串 ".kos-work"：TMPDIR 若本身位于某个 .kos-work 目录下，
            # 无效路径里天然带这段文字，会误判成回落。
            self.assertNotIn(os.path.join(str(self.home), ".kos-work"), str(ctx.exception))
            # 没被回落成旧默认：报错里出现的是无效路径本身
            # 旧裸断言原文保留（append-only）。只在输入异常路径本身不含 ".kos-work"
            # 时执行：TMPDIR 可能位于 .kos-work 目录下（例如 KOS 的任务暂存区），
            # 此时无效路径天然带这段片段；上面的精确断言已经覆盖回落检查。
            if ".kos-work" not in str(missing): \
            self.assertNotIn(".kos-work", str(ctx.exception))

    def test_case4_cli_exit_code_nonzero_and_no_creation(self):
        """用例 4 的命令行面：退出码非 0，且不创建任何目录。"""
        missing = self.home / ".kos" / "does-not-exist"
        env = self._env(KOS_STATE_HOME=str(missing))
        proc = subprocess.run([sys.executable, str(BOARD), "show", "--json"],
                              capture_output=True, text=True, env=env)
        self.assertNotEqual(proc.returncode, 0, proc.stdout)
        self.assertFalse(missing.exists(), "命令行也不得创建目录")


class TmpdirContainingKosWorkTests(unittest.TestCase):
    """回归：TMPDIR 位于 .kos-work 路径下时，用例 4 不得把路径片段误判成回落。

    KOS 的任务暂存区本身常叫 .kos-work；临时 HOME 若也在其下，无效路径会天然
    包含 ".kos-work"。这里把子进程的 TMPDIR 指到这种布局，确认用例 4 仍然通过。
    """

    def test_case4_passes_when_tmpdir_contains_kos_work(self):
        with tempfile.TemporaryDirectory() as base:
            tmpdir = Path(base) / ".kos-work" / "tmp"
            tmpdir.mkdir(parents=True)
            env = dict(os.environ, TMPDIR=str(tmpdir))
            proc = subprocess.run(
                [sys.executable, str(Path(__file__).resolve()),
                 "FourRequiredCasesTests.test_case4_invalid_dir_fails_closed"],
                capture_output=True, text=True, env=env)
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)


# ---------------------------------------------------------------- 与 KOSBar 对拍

class KosBarParityTests(unittest.TestCase):
    """Python 归一规则与 KOSBar SettingsStore.resolveKanbanDir 逐条一致。"""

    LAYOUTS = (
        ("marker_at_root", ()),
        ("marker_under_kanban", ("kanban",)),
        ("both", ("", "kanban")),
        ("neither", None),   # None 表示两边都没有标记
    )

    def _fake_exists(self, value, subdirs):
        """按「相对 <值> 的子目录」造一个 file_exists 判定。"""
        if subdirs is None:
            present = set()
        else:
            present = {os.path.join(os.path.expanduser(value), sub, "KOS-ROLES-001", "BOARD.md")
                       for sub in subdirs}
        return lambda p: os.path.normpath(p) in {os.path.normpath(x) for x in present}

    def test_parity_matrix_over_layouts_and_values(self):
        """布局 × env 取值 的矩阵上，Python 与 Swift 选到同一个目录。"""
        for label, subdirs in self.LAYOUTS:
            for value in ("/site", "~/site"):
                with self.subTest(layout=label, value=value):
                    exists = self._fake_exists(value, subdirs)
                    py = kos_state_home.resolve_board_root(value, file_exists=exists)
                    swift = swift_reference_board_root(value, exists)
                    self.assertEqual(os.path.abspath(os.path.expanduser(py)),
                                     os.path.abspath(os.path.expanduser(swift)))

    def test_parity_of_resolution_order(self):
        """优先级一致：KOS_STATE_HOME > KOS_WORK_DIR > 旧默认。"""
        with tempfile.TemporaryDirectory() as tmp:
            make_board_root(os.path.join(tmp, "kanban"))
            env = {"KOS_STATE_HOME": os.path.join(tmp, "kanban"),
                   "KOS_WORK_DIR": "/tmp/other"}
            self.assertEqual(kos_state_home.resolve(env=env),
                             os.path.join(os.path.expanduser(tmp), "kanban"))
            env.pop("KOS_STATE_HOME")
            self.assertEqual(kos_state_home.resolve(env=env), "/tmp/other")


# ---------------------------------------------------------------- KOS_HOME 语义未被波及

class KosHomeUntouchedTests(unittest.TestCase):
    """KOS_HOME（任务工作区根 ~/.kos-work 一族）语义没被这次改动碰到。"""

    def test_resolve_ignores_kos_home(self):
        """现场根解析器完全无视 KOS_HOME。"""
        env = {"KOS_HOME": "/tmp/kos-home", "KOS_STATE_HOME": "/tmp/state"}
        self.assertEqual(kos_state_home.resolve(env=env), "/tmp/state")
        env = {"KOS_HOME": "/tmp/kos-home"}
        self.assertEqual(kos_state_home.resolve(env=env),
                         os.path.expanduser(kos_state_home.LEGACY_STATE_HOME))

    def test_kos_q_queue_root_still_uses_kos_home(self):
        """kos_q.queue_root() 的 KOS_HOME 分支不受影响。"""
        import kos_q
        env = {"PATH": os.environ.get("PATH", ""), "HOME": os.path.expanduser("~"),
               "KOS_HOME": "/tmp/kos-home"}
        with patch.dict(os.environ, env, clear=True):
            self.assertEqual(kos_q.queue_root(), "/tmp/kos-home")

    def test_new_task_dir_still_uses_kos_home(self):
        """new_task_dir.sh 仍按 KOS_HOME 建任务目录。"""
        with tempfile.TemporaryDirectory() as tmp:
            env = dict(os.environ)
            env["KOS_HOME"] = tmp
            env["KOS_PROJECT"] = "proj"
            proc = subprocess.run(["bash", str(NEW_TASK_DIR), "TASK-ID-001"],
                                  capture_output=True, text=True, env=env, cwd=tmp)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertTrue((Path(tmp) / "proj" / "TASK-ID-001" / "reports").is_dir())


# ---------------------------------------------------------------- 工具读侧真的读到看板

class BoardToolIntegrationTests(unittest.TestCase):
    """工具面：新现场布局下，CLI 读到的看板不再是空的。"""

    def _new_site(self, site_root):
        """新现场布局：看板在 <site_root>/kanban 下，QUEUE.json 也在看板根（与真实现场一致）。"""
        board_root = site_root / "kanban"
        make_board_root(board_root)
        (board_root / "QUEUE.json").write_text('{"lines": []}', encoding="utf-8")
        return board_root

    def test_kos_board_cli_reads_members_under_new_state_home(self):
        """KOS_STATE_HOME=~/.kos 时 kos_board show --json 的 members 非空。"""
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            self._new_site(home / ".kos")
            env = dict(os.environ)
            env["HOME"] = str(home)
            env["KOS_STATE_HOME"] = "~/.kos"
            env.pop("KOS_WORK_DIR", None)
            proc = subprocess.run([sys.executable, str(BOARD), "show", "--json"],
                                  capture_output=True, text=True, env=env)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            data = json.loads(proc.stdout)
            self.assertEqual(data["work_dir"], str(home / ".kos" / "kanban"))
            self.assertTrue(data["members"], "新现场下 members 不应为空")

    def test_explicit_work_dir_is_used_verbatim(self):
        """显式 --work-dir 不做归一（调用者点名了目录）。"""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._new_site(root / "site")
            env = dict(os.environ)
            env["KOS_STATE_HOME"] = str(root / "site")
            proc = subprocess.run([sys.executable, str(BOARD), "show", "--json",
                                   "--work-dir", str(root / "site")],
                                  capture_output=True, text=True, env=env)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            data = json.loads(proc.stdout)
            self.assertEqual(data["work_dir"], str(root / "site"))

    def test_state_verify_uses_the_same_board_root(self):
        """kos_state_verify 与 kos_board 用同一个看板根解析器（不再各自拼 kanban）。"""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._new_site(root / "a")
            # 旧现场布局：看板直接在根上
            make_board_root(root / "b")
            (root / "b" / "QUEUE.json").write_text('{"lines": []}', encoding="utf-8")
            env = dict(os.environ)
            env["KOS_STATE_HOME"] = str(root / "a")
            proc = subprocess.run([sys.executable, str(VERIFY), "--legacy", str(root / "b"), "--json"],
                                  capture_output=True, text=True, env=env)
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            result = json.loads(proc.stdout)
            self.assertEqual(result["home"], str(root / "a" / "kanban"))
            self.assertEqual(result["legacy"], str(root / "b"))
            self.assertTrue(result["identical"])


if __name__ == "__main__":
    unittest.main()
