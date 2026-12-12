"""KOS-HOME-MIGRATION-001 Step 2 前置改动的测试。

被测试的行为分四组：

1. ``kos_state_home.task_workspace``——任务目录根与看板根分家（Step 2 只迁运行态）。
2. 工具接入 ``KOS_STATE_HOME``：``kos_q.py`` / ``kos_signals.py`` 新增，
   ``kos_suggest.py`` 修正「未归一成看板根」的落点错误。
3. ``kos_state_seed.py``——新现场补齐运行态文件（只补缺、不覆盖、不删除、幂等）。
4. 端到端：设了 ``KOS_STATE_HOME`` 之后，报告扫描仍看旧现场的任务目录
   （否则看板显示「工作中」、报告永远销不掉）。

全部用临时目录 + 临时 HOME，不读写真实的 ``~/.kos`` 与 ``~/.kos-work``。
"""
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))

import kos_board  # noqa: E402
import kos_state_home  # noqa: E402
import kos_suggest  # noqa: E402
import kos_state_seed  # noqa: E402

STATE_ENV = ("KOS_STATE_HOME", "KOS_WORK_DIR", "KOS_HOME", "KOS_QUEUE_ROOT")
BOARD = SCRIPTS / "kos_board.py"
SEED = SCRIPTS / "kos_state_seed.py"
BOARD_MARKER = "KOS-ROLES-001/BOARD.md"


class EnvMixin:
    """现场类环境变量保存/清空/恢复，测试之间不串味。"""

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


def make_board_root(path, names=("Alice", "Bob"), busy=None):
    """造一个最小看板根：KOS-ROLES-001/BOARD.md + roles/ROSTER.md。

    ``busy``：{名字: (任务, 更新时间)}，用来造「工作中」的牌子。
    """
    busy = busy or {}
    roles = Path(path) / "KOS-ROLES-001"
    (roles / "roles").mkdir(parents=True, exist_ok=True)
    board = ["# 岗位牌子",
             "| 名字 | 牌子 | 任务 | 更新时间 | 备注 |",
             "|---|---|---|---|---|"]
    for n in names:
        if n in busy:
            task, since = busy[n]
            board.append("| %s | 工作中 | %s | %s |  |" % (n, task, since))
        else:
            board.append("| %s | 空闲 |  |  |  |" % n)
    (roles / "BOARD.md").write_text("\n".join(board) + "\n", encoding="utf-8")
    roster = ["# 名册（测试用）", "",
              "| 名字 | 角色 | 当前担任者 | 角色卡 |", "|---|---|---|---|"]
    for n in names:
        roster.append("| %s | Executor（代码） | Tester | %s.md |" % (n, n))
    (roles / "roles" / "ROSTER.md").write_text("\n".join(roster) + "\n", encoding="utf-8")
    return Path(path)


# ------------------------------------------------------- 1. task_workspace


class TaskWorkspaceTests(unittest.TestCase):
    """任务目录根：KOS_HOME 优先；迁移中回落旧现场；无 env 时就是看板根。"""

    def test_kos_home_wins(self):
        env = {"KOS_HOME": "/tmp/tasks", "KOS_STATE_HOME": "/tmp/state"}
        self.assertEqual(kos_state_home.task_workspace("/tmp/board", env=env), "/tmp/tasks")

    def test_state_home_env_keeps_tasks_on_legacy(self):
        """迁移进行中（设了 KOS_STATE_HOME）：任务目录仍在旧现场，不跟看板跑。"""
        env = {"KOS_STATE_HOME": "~/.kos"}
        self.assertEqual(kos_state_home.task_workspace("/x/kanban", env=env),
                         os.path.expanduser(kos_state_home.LEGACY_STATE_HOME))

    def test_work_dir_env_also_counts_as_migration(self):
        env = {"KOS_WORK_DIR": "/somewhere"}
        self.assertEqual(kos_state_home.task_workspace("/x", env=env),
                         os.path.expanduser(kos_state_home.LEGACY_STATE_HOME))

    def test_no_env_returns_state_root(self):
        """无任何 env：任务根 == 看板根（今天的单根行为不变）。"""
        self.assertEqual(kos_state_home.task_workspace("/board", env={}), "/board")

    def test_tilde_in_kos_home_is_expanded(self):
        self.assertEqual(kos_state_home.task_workspace("/board", env={"KOS_HOME": "~/tasks"}),
                         os.path.expanduser("~/tasks"))


class ResolveTaskRootTests(unittest.TestCase):
    """kos_board.resolve_task_root：显式 --work-dir 优先，否则看 env。"""

    class Args:
        def __init__(self, work_dir=None):
            self.work_dir = work_dir

    def test_explicit_work_dir_keeps_single_root(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(kos_board.resolve_task_root("/board", self.Args(tmp)),
                             os.path.expanduser(tmp))

    def test_no_explicit_uses_task_workspace(self):
        saved = {k: os.environ.get(k) for k in STATE_ENV}
        try:
            for k in STATE_ENV:
                os.environ.pop(k, None)
            os.environ["KOS_STATE_HOME"] = "/tmp/state"
            self.assertEqual(kos_board.resolve_task_root("/tmp/state/kanban", self.Args()),
                             os.path.expanduser(kos_state_home.LEGACY_STATE_HOME))
        finally:
            for k, v in saved.items():
                if v is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = v


# ------------------------------------------------------- 2. 工具接入 env


class KosQRootTests(EnvMixin, unittest.TestCase):
    """kos_q.queue_root：--work-dir > KOS_STATE_HOME > KOS_WORK_DIR > KOS_QUEUE_ROOT > KOS_HOME。"""

    def setUp(self):
        self.save_env()
        import kos_q
        self.kos_q = kos_q

    def tearDown(self):
        self.restore_env()

    def test_state_home_normalized_to_board_root(self):
        """KOS_STATE_HOME 是现场根时，队列根要归一到 <值>/kanban。"""
        with tempfile.TemporaryDirectory() as tmp:
            make_board_root(os.path.join(tmp, "kanban"))
            os.environ["KOS_STATE_HOME"] = tmp
            self.assertEqual(self.kos_q.queue_root(),
                             os.path.join(os.path.expanduser(tmp), "kanban"))

    def test_state_home_beats_work_dir(self):
        with tempfile.TemporaryDirectory() as tmp:
            os.environ["KOS_STATE_HOME"] = tmp
            os.environ["KOS_WORK_DIR"] = "/elsewhere"
            self.assertEqual(self.kos_q.queue_root(), os.path.expanduser(tmp))

    def test_explicit_beats_state_home(self):
        os.environ["KOS_STATE_HOME"] = "/tmp/state"
        self.assertEqual(self.kos_q.queue_root("/tmp/explicit"), "/tmp/explicit")

    def test_missing_state_home_fails_closed(self):
        os.environ["KOS_STATE_HOME"] = "/nonexistent/kos-state-home-xyz"
        with self.assertRaises(FileNotFoundError):
            self.kos_q.queue_root()

    def test_no_env_unchanged(self):
        """无 env：仍是 ~/.kos-work/default（改动前行为逐字相同）。"""
        self.assertEqual(self.kos_q.queue_root(),
                         os.path.join(os.path.expanduser("~"), ".kos-work", "default"))


class KosSignalsRootTests(EnvMixin, unittest.TestCase):
    """kos_signals.resolve_root 接入 KOS_STATE_HOME（并归一成看板根）。"""

    def setUp(self):
        self.save_env()
        import kos_signals
        self.kos_signals = kos_signals

    def tearDown(self):
        self.restore_env()

    def test_state_home_normalized(self):
        with tempfile.TemporaryDirectory() as tmp:
            make_board_root(os.path.join(tmp, "kanban"))
            os.environ["KOS_STATE_HOME"] = tmp
            self.assertEqual(self.kos_signals.resolve_root(),
                             os.path.join(os.path.expanduser(tmp), "kanban"))

    def test_missing_state_home_fails_closed(self):
        os.environ["KOS_STATE_HOME"] = "/nonexistent/kos-signals-home-xyz"
        with self.assertRaises(FileNotFoundError):
            self.kos_signals.resolve_root()

    def test_no_env_unchanged(self):
        self.assertEqual(self.kos_signals.resolve_root(),
                         os.path.join(os.path.expanduser("~"), ".kos-work", "default"))


class KosSuggestNormalizationTests(EnvMixin, unittest.TestCase):
    """kos_suggest.resolve_root：KOS_STATE_HOME 必须归一成看板根（PR #87 的落点修正）。"""

    def setUp(self):
        self.save_env()

    def tearDown(self):
        self.restore_env()

    def test_state_home_normalized_to_board_root(self):
        with tempfile.TemporaryDirectory() as tmp:
            make_board_root(os.path.join(tmp, "kanban"))
            os.environ["KOS_STATE_HOME"] = tmp
            self.assertEqual(kos_suggest.resolve_root(None),
                             os.path.join(os.path.expanduser(tmp), "kanban"))

    def test_state_home_without_kanban_dir_is_passthrough(self):
        """没有看板标记时原值透传，与 resolve_board_root 的 fail-closed 一致。"""
        with tempfile.TemporaryDirectory() as tmp:
            os.environ["KOS_STATE_HOME"] = tmp
            self.assertEqual(kos_suggest.resolve_root(None), os.path.expanduser(tmp))

    def test_missing_state_home_fails_closed(self):
        os.environ["KOS_STATE_HOME"] = "/nonexistent/kos-suggest-home-xyz"
        with self.assertRaises(FileNotFoundError):
            kos_suggest.resolve_root(None)


# ------------------------------------------------------- 3. kos_state_seed


class StateSeedTests(unittest.TestCase):
    """补齐工具：只补缺、不覆盖、不删除、幂等、冲突不解决。"""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = Path(self.tmp.name)
        self.source = base / "old"
        self.target = base / "new" / "kanban"
        self.source.mkdir(parents=True)
        self.target.mkdir(parents=True)

    def tearDown(self):
        self.tmp.cleanup()

    def _write(self, root, name, text):
        p = Path(root) / name
        p.write_text(text, encoding="utf-8")
        return p

    def _run(self, *args):
        return subprocess.run([sys.executable, str(SEED), *args],
                              capture_output=True, text=True)

    def test_dry_run_writes_nothing(self):
        self._write(self.source, "SUGGESTIONS.json", '{"topics": {}}')
        proc = self._run("--home", str(self.target), "--from", str(self.source))
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("pending", proc.stdout)
        self.assertFalse((self.target / "SUGGESTIONS.json").exists())

    def test_apply_copies_all_present_files_and_reports_identical(self):
        for name in ("REPORT_ACK.json", "PARALLEL_LIMIT.json", "SUGGESTIONS.json",
                     "PRIORITY.md", "QUEUE-LOG.md", "RECORDS.json"):
            self._write(self.source, name, "content of %s\n" % name)
        proc = self._run("--home", str(self.target), "--from", str(self.source), "--apply")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        for name in ("REPORT_ACK.json", "PARALLEL_LIMIT.json", "SUGGESTIONS.json",
                     "PRIORITY.md", "QUEUE-LOG.md", "RECORDS.json"):
            self.assertEqual((self.target / name).read_text(encoding="utf-8"),
                             "content of %s\n" % name)

        # 幂等：再跑一次全部 identical，且不改内容
        again = self._run("--home", str(self.target), "--from", str(self.source), "--apply")
        self.assertEqual(again.returncode, 0, again.stdout + again.stderr)
        self.assertIn("identical=6", again.stdout)
        self.assertEqual(
            kos_state_seed.sha256_of(self.target / "SUGGESTIONS.json"),
            kos_state_seed.sha256_of(self.source / "SUGGESTIONS.json"))

    def test_conflict_is_reported_and_nothing_is_overwritten(self):
        self._write(self.source, "PARALLEL_LIMIT.json", '{"limit": 8}')
        self._write(self.target, "PARALLEL_LIMIT.json", '{"limit": 4}')
        proc = self._run("--home", str(self.target), "--from", str(self.source), "--apply")
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("differ", proc.stdout)
        self.assertEqual((self.target / "PARALLEL_LIMIT.json").read_text(encoding="utf-8"),
                         '{"limit": 4}')
        self.assertEqual((self.source / "PARALLEL_LIMIT.json").read_text(encoding="utf-8"),
                         '{"limit": 8}')

    def test_absent_on_both_sides_is_not_an_error(self):
        proc = self._run("--home", str(self.target), "--from", str(self.source))
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("absent_both=6", proc.stdout)

    def test_target_only_file_is_left_alone(self):
        self._write(self.target, "QUEUE-LOG.md", "newer\n")
        proc = self._run("--home", str(self.target), "--from", str(self.source))
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("target_only", proc.stdout)
        self.assertEqual((self.target / "QUEUE-LOG.md").read_text(encoding="utf-8"), "newer\n")

    def test_same_root_is_refused(self):
        proc = self._run("--home", str(self.target), "--from", str(self.target))
        self.assertEqual(proc.returncode, 2)
        self.assertIn("同一个目录", proc.stderr)

    def test_missing_source_is_refused(self):
        """源不存在不能当成「全都一致」——那是最安静的假成功。"""
        proc = self._run("--home", str(self.target), "--from", str(self.tmp.name + "/nope"))
        self.assertEqual(proc.returncode, 2)
        self.assertIn("源现场不存在", proc.stderr)

    def test_state_root_arguments_are_normalized_to_board_root(self):
        """--home 传现场根（<根>/kanban 下才有看板）时，文件补到看板根。"""
        state_root = Path(self.tmp.name) / "state"
        make_board_root(state_root / "kanban")
        self._write(self.source, "SUGGESTIONS.json", '{"topics": {}}')
        proc = self._run("--home", str(state_root), "--from", str(self.source), "--apply")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertTrue((state_root / "kanban" / "SUGGESTIONS.json").exists())
        self.assertFalse((state_root / "SUGGESTIONS.json").exists())

    def test_json_output_shape(self):
        self._write(self.source, "SUGGESTIONS.json", "{}")
        proc = self._run("--home", str(self.target), "--from", str(self.source), "--json")
        data = json.loads(proc.stdout)
        self.assertEqual(data["target"], os.path.expanduser(str(self.target)))
        statuses = {e["file"]: e["status"] for e in data["entries"]}
        self.assertEqual(statuses["SUGGESTIONS.json"], "pending")


# ------------------------------------------------------- 4. 端到端：报告扫描


class ReportScanAfterStateHomeTests(EnvMixin, unittest.TestCase):
    """设了 KOS_STATE_HOME 后，报告扫描仍看旧现场的任务目录。

    这是 Step 2 最容易踩的坑：看板搬到新现场、任务目录还在旧现场。要是两块根合成
    一个，报告就全部「看不见」，看板永远显示「工作中」。
    """

    def setUp(self):
        self.save_env()
        self.tmp = tempfile.TemporaryDirectory()
        base = Path(self.tmp.name)
        self.state_root = base / "state"
        self.board_root = make_board_root(
            self.state_root / "kanban",
            busy={"Alice": ("TASK-ONE", "2026-01-01T00:00:00+0800")})
        # 旧的任务工作区（KOS_HOME 的旧语义）：任务目录与报告还在这里
        self.task_root = base / "legacy" / "Universe-Keyboard"
        task_dir = self.task_root / "TASK-ONE" / "reports"
        task_dir.mkdir(parents=True)
        report = task_dir / "code-r1.md"
        report.write_text("DONE\n身份行\n", encoding="utf-8")
        # 报告必须比挂牌时间新，才会被判「疑似忘了交卸」
        later = time.time() + 10
        os.utime(report, (later, later))
        # 不碰 HOME：改全局 HOME 会污染同进程里其它测试的 ~ 展开。
        os.environ["KOS_STATE_HOME"] = str(self.state_root)
        os.environ["KOS_HOME"] = str(self.task_root)

    def tearDown(self):
        self.restore_env()
        self.tmp.cleanup()

    def test_board_sees_report_in_legacy_task_root(self):
        proc = subprocess.run([sys.executable, str(BOARD), "show", "--json"],
                              capture_output=True, text=True, env=dict(os.environ))
        self.assertEqual(proc.returncode, 0, proc.stderr)
        members = json.loads(proc.stdout)["members"]
        alice = [m for m in members if m["name"] == "Alice"][0]
        self.assertTrue(alice["stale_report_warning"],
                        "报告在旧现场任务目录，看板应仍能看见：%s" % proc.stdout)

    def test_reports_are_not_looked_for_under_board_root(self):
        """反证：看板根下没有 TASK-ONE/reports，说明上一条不是靠看板根碰巧命中的。"""
        self.assertFalse((self.board_root / "TASK-ONE" / "reports").exists())


if __name__ == "__main__":
    unittest.main()
