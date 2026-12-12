"""KOS-HOME-MIGRATION-001 Step 2 前置：kos_suggest.py 接入 KOS_STATE_HOME 解析链的测试。

覆盖：
- 解析顺序：--root > KOS_STATE_HOME > KOS_WORK_DIR > KOS_HOME > ~/.kos-work/default
- KOS_STATE_HOME 指向不存在的目录 -> fail-closed（明确报错，不静默创建、不回落）
- env 未设时行为与改动前完全一致（回落 ~/.kos-work/default，绝不落到 Universe-Keyboard）
- 端到端：设 KOS_STATE_HOME 后 add 的数据确实落到新现场

只使用标准库与临时目录。
"""

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))

import kos_suggest  # noqa: E402

SUGGEST = SCRIPTS / "kos_suggest.py"

ENV_KEYS = ("KOS_STATE_HOME", "KOS_WORK_DIR", "KOS_HOME")


class EnvCleanUpMixin:
    """保存/恢复现场类环境变量，测试互不串扰。"""

    def save_env(self):
        self._saved = {k: os.environ.get(k) for k in ENV_KEYS}
        for k in ENV_KEYS:
            os.environ.pop(k, None)

    def restore_env(self):
        for k, v in self._saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


class ResolveOrderTests(EnvCleanUpMixin, unittest.TestCase):
    """解析顺序与 fail-closed。"""

    def setUp(self):
        self.save_env()

    def tearDown(self):
        self.restore_env()

    def test_explicit_root_wins(self):
        """--root 显式参数优先于一切 env，包括 KOS_STATE_HOME。"""
        with tempfile.TemporaryDirectory() as state:
            os.environ["KOS_STATE_HOME"] = state
            self.assertEqual(kos_suggest.resolve_root("/tmp/explicit"), "/tmp/explicit")

    def test_state_home_beats_work_dir_and_home(self):
        """KOS_STATE_HOME 存在且目录存在时，优先于 KOS_WORK_DIR 和 KOS_HOME。"""
        with tempfile.TemporaryDirectory() as state:
            os.environ["KOS_STATE_HOME"] = state
            os.environ["KOS_WORK_DIR"] = "/tmp/work"
            os.environ["KOS_HOME"] = "/tmp/home"
            self.assertEqual(kos_suggest.resolve_root(None), state)

    def test_work_dir_used_when_state_home_unset(self):
        """KOS_STATE_HOME 未设时，KOS_WORK_DIR 仍然生效。"""
        os.environ["KOS_WORK_DIR"] = "/tmp/work"
        os.environ["KOS_HOME"] = "/tmp/home"
        self.assertEqual(kos_suggest.resolve_root(None), "/tmp/work")

    def test_home_used_when_state_and_work_unset(self):
        """KOS_STATE_HOME 和 KOS_WORK_DIR 均未设时，KOS_HOME 生效。"""
        os.environ["KOS_HOME"] = "/tmp/home"
        self.assertEqual(kos_suggest.resolve_root(None), "/tmp/home")

    def test_default_unchanged_when_env_unset(self):
        """改动红线：env 全未设时回落 ~/.kos-work/default，行为与改动前一致。"""
        self.assertEqual(
            kos_suggest.resolve_root(None),
            os.path.join(os.path.expanduser("~"), ".kos-work", "default"))
        # 不能落到旧 Universe-Keyboard 现场
        self.assertNotIn("Universe", kos_suggest.resolve_root(None))

    def test_state_home_missing_dir_fails_closed(self):
        """KOS_STATE_HOME 指向不存在的目录：明确报错，不静默创建、不回落。"""
        with tempfile.TemporaryDirectory() as tmp:
            missing = os.path.join(tmp, "missing-home")
            os.environ["KOS_STATE_HOME"] = missing
            with self.assertRaises(FileNotFoundError) as ctx:
                kos_suggest.resolve_root(None)
            self.assertIn(missing, str(ctx.exception))
            self.assertFalse(os.path.exists(missing))  # 未被创建

    def test_state_home_tilde_expansion(self):
        """KOS_STATE_HOME 中 ~ 展开后的真实路径可被正确接受。"""
        with tempfile.TemporaryDirectory() as tmp, mock.patch.dict(os.environ, {"HOME": tmp}):
            state = Path(tmp) / "state-home"
            state.mkdir()
            os.environ["KOS_STATE_HOME"] = "~/state-home"
            self.assertEqual(kos_suggest.resolve_root(None), str(state))


class CliEndToEndTest(EnvCleanUpMixin, unittest.TestCase):
    """设 KOS_STATE_HOME 后，add 的数据确实落在新现场。"""

    def setUp(self):
        self.save_env()
        self.tmp = Path(tempfile.mkdtemp(prefix="kos-suggest-state-home-"))

    def tearDown(self):
        self.restore_env()
        import shutil
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_add_writes_into_state_home(self):
        """KOS_STATE_HOME 有效时，SUGGESTIONS.json 落到新现场，不落到默认 default/。"""
        new_state = self.tmp / "new-state"
        new_state.mkdir()
        os.environ["KOS_STATE_HOME"] = str(new_state)
        report = self.tmp / "rep.md"
        report.write_text("DONE\n身份行\n", encoding="utf-8")
        env = dict(os.environ)
        proc = subprocess.run(
            [sys.executable, str(SUGGEST), "add", "--task", "T-1",
             "--report", str(report), "--text", "状态家落地", "--topic", "state-home"],
            capture_output=True, text=True, env=env)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        data = new_state / "SUGGESTIONS.json"
        self.assertTrue(data.exists(), "SUGGESTIONS.json 应落在 KOS_STATE_HOME 现场")
        self.assertIn("state-home", data.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
