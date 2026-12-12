"""KOS-HOME-MIGRATION-001 Step 1：KOS_STATE_HOME 解析器与双读校验工具的测试。

覆盖：
- 解析顺序：显式参数 > KOS_STATE_HOME > KOS_WORK_DIR > 旧默认
- KOS_STATE_HOME 指向不存在的目录 -> 明确报错，不静默创建、不回落
- kos_board.resolve_work_dir 接入新解析链
- kos_state_verify.py 文件比对与退出码（临时 fixture，不碰真实现场）

只使用标准库与临时目录。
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
import kos_state_verify  # noqa: E402

VERIFY = SCRIPTS / "kos_state_verify.py"


class ResolveOrderTests(unittest.TestCase):
    """解析顺序：显式参数 > KOS_STATE_HOME > KOS_WORK_DIR > 旧默认。"""

    def test_explicit_argument_wins(self):
        env = {"KOS_STATE_HOME": "/tmp/state", "KOS_WORK_DIR": "/tmp/work"}
        self.assertEqual(
            kos_state_home.resolve(explicit="/tmp/explicit", env=env), "/tmp/explicit")

    def test_env_state_home_beats_work_dir(self):
        env = {"KOS_STATE_HOME": "/tmp/state", "KOS_WORK_DIR": "/tmp/work"}
        self.assertEqual(kos_state_home.resolve(env=env), "/tmp/state")

    def test_env_work_dir_used_when_state_home_unset(self):
        env = {"KOS_WORK_DIR": "/tmp/work"}
        self.assertEqual(kos_state_home.resolve(env=env), "/tmp/work")

    def test_falls_back_to_legacy_default(self):
        env = {"PATH": os.environ.get("PATH", "")}
        self.assertEqual(
            kos_state_home.resolve(env=env),
            os.path.expanduser(kos_state_home.LEGACY_STATE_HOME))

    def test_tilde_expansion(self):
        """~ 展开成绝对路径。

        这里把 HOME 指向临时目录：真实家目录下的 ~/.kos 是**新现场**，
        看板在 ~/.kos/kanban 下，解析结果会按看板根归一加上 /kanban，
        与本用例「只验证 ~ 展开」的意图无关。先归一测试见 test_kos_board_root.py。
        两行被移进 with 块（仅缩进变化），授权标记见 docs/append-only-review-kanban-root.md。
        """
        with tempfile.TemporaryDirectory() as tmp:
            with patch.dict(os.environ, {"HOME": tmp}):
                env = {"KOS_STATE_HOME": "~/.kos"}
                self.assertEqual(kos_state_home.resolve(env=env), os.path.expanduser("~/.kos"))

    def test_nothing_is_created(self):
        """解析器绝不创建目录。"""
        with tempfile.TemporaryDirectory() as tmp:
            env = {"KOS_STATE_HOME": os.path.join(tmp, "nope")}
            resolved = kos_state_home.resolve(env=env)
            self.assertFalse(os.path.exists(resolved))


class FailClosedTests(unittest.TestCase):
    """env 指向不存在的目录：明确报错，绝不静默创建或回落到错误位置。"""

    def test_require_existing_dir_rejects_missing(self):
        with tempfile.TemporaryDirectory() as tmp:
            missing = os.path.join(tmp, "missing-home")
            with self.assertRaises(FileNotFoundError) as ctx:
                kos_state_home.require_existing_dir(missing)
            self.assertIn(missing, str(ctx.exception))
            self.assertFalse(os.path.exists(missing))  # 未被创建

    def test_require_existing_dir_accepts_real_dir(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(kos_state_home.require_existing_dir(tmp), tmp)

    def test_kos_board_refuses_nonexistent_state_home(self):
        """resolve_work_dir 在 KOS_STATE_HOME 指向不存在目录时 fail-closed。"""
        with tempfile.TemporaryDirectory() as tmp:
            missing = os.path.join(tmp, "missing-home")
            old = os.environ.get("KOS_STATE_HOME")
            os.environ["KOS_STATE_HOME"] = missing
            try:
                args = kos_board.argparse.Namespace(work_dir=None)
                with self.assertRaises(FileNotFoundError):
                    kos_board.resolve_work_dir(args)
            finally:
                if old is None:
                    del os.environ["KOS_STATE_HOME"]
                else:
                    os.environ["KOS_STATE_HOME"] = old


class KosBoardIntegrationTests(unittest.TestCase):
    """kos_board.resolve_work_dir 的解析链。"""

    def setUp(self):
        self._old = {k: os.environ.get(k) for k in ("KOS_STATE_HOME", "KOS_WORK_DIR")}
        for k in ("KOS_STATE_HOME", "KOS_WORK_DIR"):
            os.environ.pop(k, None)

    def tearDown(self):
        for k, v in self._old.items():
            if v is None:
                os.environ.pop(k, None)
                continue
            os.environ[k] = v

    def test_work_dir_argument_wins(self):
        args = kos_board.argparse.Namespace(work_dir="/tmp/explicit")
        self.assertEqual(kos_board.resolve_work_dir(args), "/tmp/explicit")

    def test_state_home_env_used(self):
        with tempfile.TemporaryDirectory() as tmp:
            os.environ["KOS_STATE_HOME"] = tmp
            args = kos_board.argparse.Namespace(work_dir=None)
            self.assertEqual(kos_board.resolve_work_dir(args), tmp)

    def test_work_dir_env_used_when_state_home_unset(self):
        os.environ["KOS_WORK_DIR"] = "/tmp/work"
        args = kos_board.argparse.Namespace(work_dir=None)
        self.assertEqual(kos_board.resolve_work_dir(args), "/tmp/work")

    def test_legacy_default_when_nothing_set(self):
        args = kos_board.argparse.Namespace(work_dir=None)
        self.assertEqual(
            kos_board.resolve_work_dir(args),
            os.path.expanduser(kos_state_home.LEGACY_STATE_HOME))


class VerifyToolTests(unittest.TestCase):
    """kos_state_verify.py：文件层比对与退出码（临时 fixture）。"""

    def _make_home(self, root, with_board=True, with_queue=True):
        home = root / "kanban"
        roles = home / "KOS-ROLES-001"
        if with_board:
            roles.mkdir(parents=True)
            (roles / "BOARD.md").write_text("# 岗位牌子\n| 名字 | 牌子 |\n", encoding="utf-8")
        if with_queue:
            home.mkdir(parents=True, exist_ok=True)
            (home / "QUEUE.json").write_text('{"lines": []}', encoding="utf-8")
        return home

    def test_identical_homes_exit_zero(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._make_home(root / "a")
            self._make_home(root / "b")
            proc = subprocess.run(
                [sys.executable, str(VERIFY), "--home", str(root / "a" / "kanban"),
                 "--legacy", str(root / "b" / "kanban"), "--json"],
                capture_output=True, text=True)
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            result = json.loads(proc.stdout)
            self.assertTrue(result["identical"])
            self.assertTrue(result["files_identical"])

    def test_differing_queue_exits_one(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._make_home(root / "a")
            self._make_home(root / "b")
            (root / "b" / "kanban" / "QUEUE.json").write_text('{"lines": [1]}', encoding="utf-8")
            proc = subprocess.run(
                [sys.executable, str(VERIFY), "--home", str(root / "a" / "kanban"),
                 "--legacy", str(root / "b" / "kanban"), "--json"],
                capture_output=True, text=True)
            self.assertEqual(proc.returncode, 1)
            result = json.loads(proc.stdout)
            self.assertFalse(result["identical"])
            by_file = {c["file"]: c for c in result["file_checks"]}
            self.assertEqual(by_file["QUEUE.json"]["status"], "differ")

    def test_missing_on_one_side_exits_one(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._make_home(root / "a", with_queue=False)
            self._make_home(root / "b")
            proc = subprocess.run(
                [sys.executable, str(VERIFY), "--home", str(root / "a" / "kanban"),
                 "--legacy", str(root / "b" / "kanban"), "--json"],
                capture_output=True, text=True)
            self.assertEqual(proc.returncode, 1)
            result = json.loads(proc.stdout)
            by_file = {c["file"]: c for c in result["file_checks"]}
            self.assertEqual(by_file["QUEUE.json"]["status"], "missing_one_side")

    def test_nonexistent_new_home_exits_two(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._make_home(root / "b")
            proc = subprocess.run(
                [sys.executable, str(VERIFY), "--home", str(root / "nope"),
                 "--legacy", str(root / "b" / "kanban")],
                capture_output=True, text=True)
            self.assertEqual(proc.returncode, 2)
            self.assertIn("不存在", proc.stderr)

    def test_same_home_exits_two(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._make_home(root / "a")
            proc = subprocess.run(
                [sys.executable, str(VERIFY), "--home", str(root / "a" / "kanban"),
                 "--legacy", str(root / "a" / "kanban")],
                capture_output=True, text=True)
            self.assertEqual(proc.returncode, 2)

    def test_tool_comparison_ignores_read_metadata_but_detects_state_changes(self):
        first = {"work_dir": "a", "generated_at": "00:00:00", "members": ["Alice"]}
        second = {"work_dir": "b", "generated_at": "00:00:01", "members": ["Alice"]}
        with patch.object(kos_state_verify, "normalized_board_json", side_effect=[first, second]):
            self.assertTrue(kos_state_verify.compare_tool_reads("a", "b")["identical"])

        first = {"generated_at": "00:00:00", "members": ["Alice"]}
        second = {"generated_at": "00:00:01", "members": ["Bob"]}
        with patch.object(kos_state_verify, "normalized_board_json", side_effect=[first, second]):
            self.assertFalse(kos_state_verify.compare_tool_reads("a", "b")["identical"])

    def test_work_dir_key_excluded_from_tool_compare(self):
        """work_dir 是工具自报路径，剔除后不影响一致性判定。"""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            home = self._make_home(root / "a")
            self._make_home(root / "b")
            proc = subprocess.run(
                [sys.executable, str(VERIFY), "--home", str(home),
                 "--legacy", str(root / "b" / "kanban"), "--json"],
                capture_output=True, text=True)
            result = json.loads(proc.stdout)
            self.assertTrue(result["tool_read_identical"], proc.stdout)


if __name__ == "__main__":
    unittest.main()
