"""KOS-O116-SCRIPTS-MIGRATE-003: third batch of parameterized generic KOS scripts.

Covers the 4 scripts migrated from the host project's kos scripts (O116 third batch):
- kos_q.py        (O54 unfinished-work register; root comes from --work-dir / KOS_WORK_DIR /
                   KOS_QUEUE_ROOT / KOS_HOME / default — no host project path hardcoding)
- kos_block.sh    (params file + dispatch block generator; hashes are measured, never copied;
                   delegates root resolution to sibling kos_q.py / kos_current.py)
- kos_signals.py  (O17 signal discovery; root comes from --root / KOS_WORK_DIR / KOS_HOME / default)
- kos_current.py  (O41 atomic CURRENT.json state machine; live-root default no longer hardcodes
                   a single host project path)

Shell scripts run through bash subprocesses; Python scripts run both as CLI subprocesses
and imported modules. Fixture roots are throw-away temp directories; standard library
only, no network.
"""

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))

import kos_current  # noqa: E402
import kos_q  # noqa: E402
import kos_signals  # noqa: E402

KOS_ENV_KEYS = (
    "KOS_HOME",
    "KOS_PROJECT",
    "KOS_WORK_DIR",
    "KOS_QUEUE_ROOT",
    "KOS_WORK_ROOT",
    "KOS_STATE_HOME",
    "KOS_ALLOW_LIVE_WRITE",
    "KOS_BLOCK_FORCE",
    "KOS_Q_GATE",
    "KOS_Q_WHY",
)


def clean_env(extra=None):
    env = dict(os.environ)
    for key in KOS_ENV_KEYS:
        env.pop(key, None)
    if extra:
        env.update(extra)
    return env


def run_bash(script: str, args: list, cwd=None, env=None):
    return subprocess.run(
        ["bash", str(SCRIPTS / script)] + args,
        capture_output=True, text=True, cwd=cwd, env=clean_env(env),
    )


def run_cli(script: str, args: list, cwd=None, env=None):
    return subprocess.run(
        [sys.executable, str(SCRIPTS / script)] + args,
        capture_output=True, text=True, cwd=cwd, env=clean_env(env),
    )


def sha256(path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def queue_fixture(touched="2026-11-20"):
    return {
        "focus": "",
        "items": [
            {"id": "KOS-DEMO-001", "zone": "queue", "rank": 1, "title": "第一项",
             "state": "", "next": "", "owner": "", "hold": "", "touched": touched},
            {"id": "KOS-DEMO-002", "zone": "queue", "rank": 2, "title": "第二项",
             "state": "", "next": "", "owner": "", "hold": "", "touched": touched},
        ],
    }


class EnvGuardMixin:
    """Save/restore KOS_* environment keys around import-level API tests."""

    def setUp(self):
        self._saved = {k: os.environ.get(k) for k in KOS_ENV_KEYS}
        for key in KOS_ENV_KEYS:
            os.environ.pop(key, None)

    def tearDown(self):
        for key, value in self._saved.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value


class TestKosQ(EnvGuardMixin, unittest.TestCase):
    """kos_q.py：未完成工作登记簿；root 优先级 --work-dir > KOS_WORK_DIR > KOS_QUEUE_ROOT >
    KOS_HOME > ~/.kos-work/default，不硬编码唯一项目路径。"""

    def test_root_resolution_priority(self):
        self.assertEqual(kos_q.queue_root("/tmp/r1"), "/tmp/r1")
        os.environ["KOS_WORK_DIR"] = "/tmp/r2"
        self.assertEqual(kos_q.queue_root(None), "/tmp/r2")
        os.environ["KOS_QUEUE_ROOT"] = "/tmp/r3"
        self.assertEqual(kos_q.queue_root(None), "/tmp/r2")  # 新标准 KOS_WORK_DIR 优先于 legacy
        os.environ.pop("KOS_WORK_DIR")
        self.assertEqual(kos_q.queue_root(None), "/tmp/r3")
        os.environ.pop("KOS_QUEUE_ROOT")
        os.environ["KOS_HOME"] = "/tmp/r4"
        self.assertEqual(kos_q.queue_root(None), "/tmp/r4")
        os.environ.pop("KOS_HOME")
        self.assertEqual(
            kos_q.queue_root(None),
            os.path.join(os.path.expanduser("~"), ".kos-work", "default"),
        )
        self.assertNotIn("Universe", kos_q.queue_root(None))

    def test_use_root_updates_data_paths(self):
        root = Path(tempfile.mkdtemp(prefix="kos-q-use-root-"))
        try:
            kos_q.use_root(str(root))
            self.assertEqual(kos_q.ROOT, str(root))
            self.assertEqual(kos_q.DATA, str(root / "QUEUE.json"))
            self.assertEqual(kos_q.LOG, str(root / "QUEUE-LOG.md"))
            self.assertEqual(kos_q.VIEW, str(root / "PRIORITY.md"))
        finally:
            shutil.rmtree(root, ignore_errors=True)
            kos_q.use_root(kos_q.queue_root(None))

    def test_add_list_gate_done_flow_via_work_dir(self):
        tmp = Path(tempfile.mkdtemp(prefix="kos-q-flow-"))
        try:
            root = tmp / "work"
            proc = run_cli("kos_q.py", ["--work-dir", str(root), "add",
                                        "KOS-DEMO-001", "--title", "第一项"])
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertTrue((root / "QUEUE.json").is_file())

            proc = run_cli("kos_q.py", ["--work-dir", str(root), "list"])
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertIn("KOS-DEMO-001", proc.stdout)

            proc = run_cli("kos_q.py", ["--work-dir", str(root), "gate", "KOS-DEMO-001"])
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertIn("gate ok", proc.stdout)

            proc = run_cli("kos_q.py", ["--work-dir", str(root), "done", "KOS-DEMO-001"])
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            proc = run_cli("kos_q.py", ["--work-dir", str(root), "list", "done"])
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertIn("[done] KOS-DEMO-001", proc.stdout)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_gate_registered_top_passes(self):
        tmp = Path(tempfile.mkdtemp(prefix="kos-q-gate-ok-"))
        try:
            root = tmp / "work"
            root.mkdir()
            (root / "QUEUE.json").write_text(
                json.dumps(queue_fixture(), ensure_ascii=False), encoding="utf-8")
            proc = run_cli("kos_q.py", ["--work-dir", str(root), "gate", "KOS-DEMO-001"])
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertIn("gate ok: KOS-DEMO-001", proc.stdout)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_gate_jump_requires_reason(self):
        tmp = Path(tempfile.mkdtemp(prefix="kos-q-gate-jump-"))
        try:
            root = tmp / "work"
            root.mkdir()
            (root / "QUEUE.json").write_text(
                json.dumps(queue_fixture(), ensure_ascii=False), encoding="utf-8")
            proc = run_cli("kos_q.py", ["--work-dir", str(root), "gate", "KOS-DEMO-002"])
            self.assertEqual(proc.returncode, 3, proc.stdout + proc.stderr)
            self.assertIn("越序", proc.stderr)
            proc = run_cli("kos_q.py", ["--work-dir", str(root), "gate",
                                        "KOS-DEMO-002", "--why", "Human 明令"])
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_gate_unregistered_exit_2(self):
        tmp = Path(tempfile.mkdtemp(prefix="kos-q-gate-missing-"))
        try:
            root = tmp / "work"
            root.mkdir()
            (root / "QUEUE.json").write_text(
                json.dumps(queue_fixture(), ensure_ascii=False), encoding="utf-8")
            proc = run_cli("kos_q.py", ["--work-dir", str(root), "gate", "KOS-NOPE-999"])
            self.assertEqual(proc.returncode, 2)
            self.assertIn("未登记", proc.stderr)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_render_writes_view_and_log(self):
        tmp = Path(tempfile.mkdtemp(prefix="kos-q-render-"))
        try:
            root = tmp / "work"
            proc = run_cli("kos_q.py", ["--work-dir", str(root), "add",
                                        "KOS-DEMO-001", "--title", "第一项"])
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertTrue((root / "QUEUE-LOG.md").is_file())
            self.assertTrue((root / "PRIORITY.md").is_file())
            view = (root / "PRIORITY.md").read_text(encoding="utf-8")
            self.assertIn("KOS-DEMO-001", view)
            self.assertIn("第一项", view)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_no_host_hardcode(self):
        source = (SCRIPTS / "kos_q.py").read_text(encoding="utf-8")
        self.assertNotIn("Universe", source)
        self.assertNotIn("/Users/", source)
        self.assertNotIn("doubleshy0n", source)


class TestKosBlock(unittest.TestCase):
    """kos_block.sh：参数文件 + 派发块；哈希一律实测；拒绝覆盖已存在的输出；
    KOS_Q_GATE=1 时经同目录 kos_q.py 把关（root 经 KOS_WORK_DIR 传入）。"""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="kos-block-test-"))
        self.pkg = self.tmp / "package.md"
        self.pkg.write_text("任务包正文\n", encoding="utf-8")
        self.params = self.tmp / "params-fresh.txt"
        self.block = self.tmp / "block-fresh.txt"

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_generates_params_and_block_with_measured_hashes(self):
        proc = run_bash("kos_block.sh", ["Maya（Quality Reviewer）", "A1 复核",
                                         str(self.pkg), str(self.params), str(self.block),
                                         "commit=abc123"])
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        params = self.params.read_text(encoding="utf-8")
        self.assertIn(f"package_path: {self.pkg}（SHA-256 {sha256(self.pkg)}）", params)
        self.assertIn("commit: abc123", params)
        self.assertIn(f"参数文件：{self.params}（SHA-256 {sha256(self.params)}）",
                      self.block.read_text(encoding="utf-8"))
        block = self.block.read_text(encoding="utf-8")
        self.assertIn("派给：Maya（Quality Reviewer） · A1 复核", block)
        self.assertIn("授权，直接执行", block)

    def test_path_key_is_hashed_plain_key_verbatim(self):
        report = self.tmp / "report.md"
        report.write_text("报告\n", encoding="utf-8")
        proc = run_bash("kos_block.sh", ["X", "步骤", str(self.pkg), str(self.params),
                                         str(self.block),
                                         f"report_path={report}", "N=3"])
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        params = self.params.read_text(encoding="utf-8")
        self.assertIn(f"report_path: {report}（SHA-256 {sha256(report)}）", params)
        self.assertIn("N: 3", params)

    def test_missing_path_value_exit_2(self):
        proc = run_bash("kos_block.sh", ["X", "步骤", str(self.pkg), str(self.params),
                                         str(self.block), "report_path=/no/such/file.md"])
        self.assertEqual(proc.returncode, 2)

    def test_refuses_to_overwrite_existing_outputs(self):
        self.params.write_text("DO-NOT-OVERWRITE\n", encoding="utf-8")
        proc = run_bash("kos_block.sh", ["X", "步骤", str(self.pkg), str(self.params),
                                         str(self.block)])
        self.assertEqual(proc.returncode, 3, proc.stdout + proc.stderr)
        self.assertEqual(self.params.read_text(encoding="utf-8"), "DO-NOT-OVERWRITE\n")
        self.assertFalse(self.block.exists())

    def test_missing_package_exit_2(self):
        proc = run_bash("kos_block.sh", ["X", "步骤", "/no/such/pkg.md", str(self.params),
                                         str(self.block)])
        self.assertEqual(proc.returncode, 2)

    def test_resource_fails_closed_when_lock_tool_missing(self):
        isolated = self.tmp / "scripts"
        isolated.mkdir()
        shutil.copy(SCRIPTS / "kos_block.sh", isolated / "kos_block.sh")
        proc = subprocess.run(
            ["bash", str(isolated / "kos_block.sh"), "X", "步骤", str(self.pkg),
             str(self.params), str(self.block), "--resource", "shared",
             "--task-id", "KOS-DEMO-001"],
            capture_output=True, text=True, env=clean_env(),
        )
        self.assertNotEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("kos-lock.py", proc.stderr)
        self.assertFalse(self.params.exists())
        self.assertFalse(self.block.exists())

    def test_resource_requires_task_id(self):
        proc = run_bash("kos_block.sh", ["X", "步骤", str(self.pkg), str(self.params),
                                         str(self.block), "--resource", "res-1"])
        self.assertEqual(proc.returncode, 2)
        self.assertIn("--task-id", proc.stderr)

    def test_gate_registered_top_passes_via_kos_work_dir(self):
        root = self.tmp / "work"
        root.mkdir()
        (root / "QUEUE.json").write_text(
            json.dumps(queue_fixture(), ensure_ascii=False), encoding="utf-8")
        proc = run_bash("kos_block.sh", ["X", "步骤", str(self.pkg), str(self.params),
                                         str(self.block),
                                         "--task-id", "KOS-DEMO-001"],
                        env={"KOS_Q_GATE": "1", "KOS_WORK_DIR": str(root)})
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertTrue(self.params.exists() and self.block.exists())

    def test_gate_unregistered_fails_closed(self):
        root = self.tmp / "work"
        root.mkdir()
        (root / "QUEUE.json").write_text(
            json.dumps(queue_fixture(), ensure_ascii=False), encoding="utf-8")
        proc = run_bash("kos_block.sh", ["X", "步骤", str(self.pkg), str(self.params),
                                         str(self.block),
                                         "--task-id", "KOS-NOPE-999"],
                        env={"KOS_Q_GATE": "1", "KOS_WORK_DIR": str(root)})
        self.assertEqual(proc.returncode, 2)
        self.assertIn("未登记", proc.stderr)
        self.assertFalse(self.params.exists())

    def test_gate_jump_blocked_without_reason(self):
        root = self.tmp / "work"
        root.mkdir()
        (root / "QUEUE.json").write_text(
            json.dumps(queue_fixture(), ensure_ascii=False), encoding="utf-8")
        proc = run_bash("kos_block.sh", ["X", "步骤", str(self.pkg), str(self.params),
                                         str(self.block),
                                         "--task-id", "KOS-DEMO-002"],
                        env={"KOS_Q_GATE": "1", "KOS_WORK_DIR": str(root)})
        self.assertEqual(proc.returncode, 3)
        self.assertIn("越序", proc.stderr)
        self.assertFalse(self.params.exists())

    def test_dispatch_updates_current_json(self):
        auth = self.tmp / "authorization.md"
        auth.write_text("授权\n", encoding="utf-8")
        task_dir = self.tmp / "KOS-DEMO-001"
        proc = run_bash("kos_block.sh", ["Maya（Quality Reviewer）", "复核",
                                         str(self.pkg), str(self.params), str(self.block),
                                         "--task-dir", str(task_dir),
                                         "--task-id", "KOS-DEMO-001",
                                         "--active-step", "A1",
                                         "--role", "Maya（Quality Reviewer）",
                                         "--auth-path", str(auth),
                                         "--updated-by", "Cole",
                                         # O41: live dispatch now requires an explicit build intent.
                                         "--build-intent", "none"],
                        env={"KOS_ALLOW_LIVE_WRITE": "1"})
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        current = json.loads((task_dir / "CURRENT.json").read_text(encoding="utf-8"))
        self.assertEqual(current["state"], "READY_TO_DISPATCH")
        self.assertEqual(current["revision"], 1)
        self.assertEqual(current["task_id"], "KOS-DEMO-001")
        self.assertEqual(current["package_sha256"], sha256(self.pkg))
        self.assertEqual(current["params_sha256"], sha256(self.params))
        self.assertEqual(current["authorization_sha256"], sha256(auth))

    def test_dispatch_missing_authorization_exit_2(self):
        task_dir = self.tmp / "KOS-DEMO-001"
        proc = run_bash("kos_block.sh", ["X", "步骤", str(self.pkg), str(self.params),
                                         str(self.block),
                                         "--task-dir", str(task_dir),
                                         "--task-id", "KOS-DEMO-001",
                                         "--active-step", "A1",
                                         "--role", "R",
                                         "--auth-path", "/no/such/auth.md",
                                         "--updated-by", "Cole"],
                        env={"KOS_ALLOW_LIVE_WRITE": "1"})
        self.assertEqual(proc.returncode, 2)
        self.assertFalse((task_dir / "CURRENT.json").exists())

    def test_no_host_hardcode(self):
        source = (SCRIPTS / "kos_block.sh").read_text(encoding="utf-8")
        self.assertNotIn("Universe", source)
        self.assertNotIn("/Users/", source)
        self.assertNotIn("doubleshy0n", source)


class TestKosSignals(EnvGuardMixin, unittest.TestCase):
    """kos_signals.py：O17 信号发现（只读）；root 优先级 --root > KOS_WORK_DIR > KOS_HOME >
    ~/.kos-work/default；--inbox 只追加 SIGNALS-INBOX.md。"""

    def test_root_resolution_priority(self):
        self.assertEqual(kos_signals.resolve_root("/tmp/r1"), "/tmp/r1")
        os.environ["KOS_WORK_DIR"] = "/tmp/r2"
        self.assertEqual(kos_signals.resolve_root(None), "/tmp/r2")
        os.environ.pop("KOS_WORK_DIR")
        os.environ["KOS_HOME"] = "/tmp/r3"
        self.assertEqual(kos_signals.resolve_root(None), "/tmp/r3")
        os.environ.pop("KOS_HOME")
        self.assertEqual(
            kos_signals.resolve_root(None),
            os.path.join(os.path.expanduser("~"), ".kos-work", "default"),
        )
        self.assertNotIn("Universe", kos_signals.resolve_root(None))

    def test_inbox_appends_and_exits_zero(self):
        tmp = Path(tempfile.mkdtemp(prefix="kos-signals-inbox-"))
        try:
            root = tmp / "work"
            proc = run_cli("kos_signals.py", ["--root", str(root),
                                              "--inbox", "流程建议原话"])
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            text = (root / "SIGNALS-INBOX.md").read_text(encoding="utf-8")
            self.assertIn("Human：流程建议原话", text)
            self.assertIn("状态：待转 backlog", text)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_flags_untagged_fail_event(self):
        tmp = Path(tempfile.mkdtemp(prefix="kos-signals-untagged-"))
        try:
            root = tmp / "work"
            stage = root / "KOS-X-001"
            stage.mkdir(parents=True)
            (stage / "STAGE-LEDGER.md").write_text(
                "2026-11-25 10:00 | Lucy（Executor） | FAIL | /no/report.md | pkg | params | 实现失败\n",
                encoding="utf-8")
            proc = run_cli("kos_signals.py", ["--root", str(root)])
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertIn("升级/失败事件 1 个", proc.stdout)
            self.assertIn("未标原因的事件 1 个", proc.stdout)
            self.assertIn("KOS-X-001", proc.stdout)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_tagged_repeated_cause_calls_for_process_fix(self):
        tmp = Path(tempfile.mkdtemp(prefix="kos-signals-repeat-"))
        try:
            root = tmp / "work"
            (root / "KOS-X-001").mkdir(parents=True)
            (root / "KOS-X-002").mkdir(parents=True)
            (root / "CAUSE-TAGS.tsv").write_text("KOS-X-001|2026-11|工具缺陷\n", encoding="utf-8")
            (root / "KOS-X-001" / "STAGE-LEDGER.md").write_text(
                "2026-11-25 08:00 | Lucy | FAIL | /no.md | p | q | x\n"
                "2026-11-25 09:00 | Quinn | FAIL | /no.md | p | q | y\n",
                encoding="utf-8")
            proc = run_cli("kos_signals.py", ["--root", str(root)])
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertIn("工具缺陷: 2", proc.stdout)
            self.assertIn("重复原因，必须有流程修复", proc.stdout)
            self.assertNotIn("未标原因的事件", proc.stdout)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_big_report_flagged(self):
        tmp = Path(tempfile.mkdtemp(prefix="kos-signals-big-"))
        try:
            root = tmp / "work"
            stage = root / "KOS-X-001"
            stage.mkdir(parents=True)
            big = tmp / "executor-report-big.md"
            big.write_text("x" * 13000, encoding="utf-8")
            (stage / "STAGE-LEDGER.md").write_text(
                f"2026-11-25 10:00 | Lucy | DONE | {big} | pkg | params | ok\n",
                encoding="utf-8")
            proc = run_cli("kos_signals.py", ["--root", str(root)])
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertIn("超过 12288 字节的报告 1 份", proc.stdout)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_backlog_open_items_counted(self):
        tmp = Path(tempfile.mkdtemp(prefix="kos-signals-backlog-"))
        try:
            root = tmp / "work"
            root.mkdir(parents=True)
            (root / "KOS-IMPROVEMENT-BACKLOG.md").write_text(
                "状态：待 的事项甲\n状态：待 的事项乙\n状态：已完成 的事项丙\n",
                encoding="utf-8")
            proc = run_cli("kos_signals.py", ["--root", str(root)])
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertIn("状态仍为'待'的条目 2 个", proc.stdout)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_inbox_pending_counted(self):
        tmp = Path(tempfile.mkdtemp(prefix="kos-signals-pending-"))
        try:
            root = tmp / "work"
            root.mkdir(parents=True)
            (root / "SIGNALS-INBOX.md").write_text(
                "- 甲\n  状态：待转 backlog\n- 乙\n  状态：待转 backlog\n", encoding="utf-8")
            proc = run_cli("kos_signals.py", ["--root", str(root)])
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertIn("收件箱待转 2 条", proc.stdout)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_no_host_hardcode(self):
        source = (SCRIPTS / "kos_signals.py").read_text(encoding="utf-8")
        self.assertNotIn("Universe", source)
        self.assertNotIn("/Users/", source)
        self.assertNotIn("doubleshy0n", source)


class TestKosCurrent(EnvGuardMixin, unittest.TestCase):
    """kos_current.py：O41 原子 CURRENT.json 状态机；live-root 默认不再硬编码宿主项目路径
    （KOS_WORK_ROOT > KOS_WORK_DIR > KOS_HOME > ~/.kos-work/default）。"""

    def make_inputs(self, tmp: Path):
        pkg = tmp / "package.md"
        params = tmp / "params.txt"
        auth = tmp / "authorization.md"
        pkg.write_text("包\n", encoding="utf-8")
        params.write_text("参数\n", encoding="utf-8")
        auth.write_text("授权\n", encoding="utf-8")
        return pkg, params, auth

    def dispatch(self, task_dir, pkg, params, auth, extra_args=None, env=None):
        args = ["dispatch",
                "--task-dir", str(task_dir),
                "--task-id", "KOS-DEMO-001",
                "--active-step", "A1",
                "--role", "Maya（Quality Reviewer）",
                "--package-path", str(pkg),
                "--params-path", str(params),
                "--authorization-path", str(auth),
                "--updated-by", "Cole",
                "--expect-rev", "0"]
        return run_cli("kos_current.py", args + (extra_args or []), env=env)

    def test_dispatch_creates_ready_to_dispatch(self):
        tmp = Path(tempfile.mkdtemp(prefix="kos-current-dispatch-"))
        try:
            pkg, params, auth = self.make_inputs(tmp)
            task_dir = tmp / "KOS-DEMO-001"
            proc = self.dispatch(task_dir, pkg, params, auth)
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            current = json.loads((task_dir / "CURRENT.json").read_text(encoding="utf-8"))
            self.assertEqual(current["schema"], 2)
            self.assertEqual(current["state"], "READY_TO_DISPATCH")
            self.assertEqual(current["revision"], 1)
            self.assertEqual(current["package_sha256"], sha256(pkg))
            self.assertEqual(current["params_sha256"], sha256(params))
            self.assertEqual(current["authorization_sha256"], sha256(auth))
            self.assertEqual(current["claimed_by"], None)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_dispatch_conflict_on_stale_expect_rev(self):
        tmp = Path(tempfile.mkdtemp(prefix="kos-current-conflict-"))
        try:
            pkg, params, auth = self.make_inputs(tmp)
            task_dir = tmp / "KOS-DEMO-001"
            task_dir.mkdir()
            first = self.dispatch(task_dir, pkg, params, auth)
            self.assertEqual(first.returncode, 0, first.stdout + first.stderr)
            proc = self.dispatch(task_dir, pkg, params, auth)  # expect-rev 0，已是 1
            self.assertEqual(proc.returncode, 3)
            self.assertIn("CONFLICT", proc.stderr)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_claim_complete_flow(self):
        tmp = Path(tempfile.mkdtemp(prefix="kos-current-claim-"))
        try:
            pkg, params, auth = self.make_inputs(tmp)
            task_dir = tmp / "KOS-DEMO-001"
            self.assertEqual(self.dispatch(task_dir, pkg, params, auth).returncode, 0)
            proc = run_cli("kos_current.py", ["claim",
                                              "--task-dir", str(task_dir),
                                              "--role", "Maya（Quality Reviewer）",
                                              "--claimed-by", "Maya",
                                              "--expect-rev", "1"])
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            current = json.loads((task_dir / "CURRENT.json").read_text(encoding="utf-8"))
            self.assertEqual(current["state"], "CLAIMED")
            claim_id = current["claim_id"]
            self.assertTrue(claim_id)
            # 重复 claim 拒绝
            proc = run_cli("kos_current.py", ["claim",
                                              "--task-dir", str(task_dir),
                                              "--role", "Maya（Quality Reviewer）",
                                              "--claimed-by", "Maya"])
            self.assertEqual(proc.returncode, 5)
            # claim_id 错误的 complete 拒绝
            proc = run_cli("kos_current.py", ["complete",
                                              "--task-dir", str(task_dir),
                                              "--expect-rev", "2",
                                              "--claim-id", "bogus",
                                              "--updated-by", "Maya"])
            self.assertEqual(proc.returncode, 4)
            proc = run_cli("kos_current.py", ["complete",
                                              "--task-dir", str(task_dir),
                                              "--expect-rev", "2",
                                              "--claim-id", claim_id,
                                              "--updated-by", "Maya"])
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            current = json.loads((task_dir / "CURRENT.json").read_text(encoding="utf-8"))
            self.assertEqual(current["state"], "COMPLETED")
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_claim_role_mismatch_exit_6(self):
        tmp = Path(tempfile.mkdtemp(prefix="kos-current-role-"))
        try:
            pkg, params, auth = self.make_inputs(tmp)
            task_dir = tmp / "KOS-DEMO-001"
            self.assertEqual(self.dispatch(task_dir, pkg, params, auth).returncode, 0)
            proc = run_cli("kos_current.py", ["claim",
                                              "--task-dir", str(task_dir),
                                              "--role", "Wrong（Role）",
                                              "--claimed-by", "W"])
            self.assertEqual(proc.returncode, 6)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_input_hash_mismatch_stops_claim(self):
        tmp = Path(tempfile.mkdtemp(prefix="kos-current-hash-"))
        try:
            pkg, params, auth = self.make_inputs(tmp)
            task_dir = tmp / "KOS-DEMO-001"
            self.assertEqual(self.dispatch(task_dir, pkg, params, auth).returncode, 0)
            pkg.write_text("包被改动\n", encoding="utf-8")  # 派发后篡改输入
            proc = run_cli("kos_current.py", ["claim",
                                              "--task-dir", str(task_dir),
                                              "--role", "Maya（Quality Reviewer）",
                                              "--claimed-by", "Maya"])
            self.assertEqual(proc.returncode, 8)
            self.assertIn("STOPPED", proc.stderr)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_recover_requires_flag_and_pm(self):
        tmp = Path(tempfile.mkdtemp(prefix="kos-current-recover-"))
        try:
            pkg, params, auth = self.make_inputs(tmp)
            task_dir = tmp / "KOS-DEMO-001"
            self.assertEqual(self.dispatch(task_dir, pkg, params, auth).returncode, 0)
            proc = run_cli("kos_current.py", ["recover",
                                              "--task-dir", str(task_dir),
                                              "--expect-rev", "1",
                                              "--updated-by", "Jack（PM）",
                                              "--resume-from-report", "/no/r.md"])
            self.assertEqual(proc.returncode, 6)
            self.assertIn("DENIED", proc.stderr)
            proc = run_cli("kos_current.py", ["recover", "--recover",
                                              "--task-dir", str(task_dir),
                                              "--expect-rev", "1",
                                              "--updated-by", "Jack（PM）",
                                              "--resume-from-report", "/no/r.md"])
            self.assertEqual(proc.returncode, 5)  # 非 CLAIMED 状态不可 recover
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_verify_ok_role_mismatch_and_stale_package(self):
        tmp = Path(tempfile.mkdtemp(prefix="kos-current-verify-"))
        try:
            pkg, params, auth = self.make_inputs(tmp)
            task_dir = tmp / "KOS-DEMO-001"
            self.assertEqual(self.dispatch(task_dir, pkg, params, auth).returncode, 0)
            proc = run_cli("kos_current.py", ["verify",
                                              "--task-dir", str(task_dir),
                                              "--role", "Maya（Quality Reviewer）"])
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertIn('"status": "OK"', proc.stdout)
            proc = run_cli("kos_current.py", ["verify",
                                              "--task-dir", str(task_dir),
                                              "--role", "Wrong（Role）"])
            self.assertEqual(proc.returncode, 6)
            other = tmp / "other-pkg.md"
            other.write_text("别的包\n", encoding="utf-8")
            proc = run_cli("kos_current.py", ["verify",
                                              "--task-dir", str(task_dir),
                                              "--role", "Maya（Quality Reviewer）",
                                              "--package-path", str(other)])
            self.assertEqual(proc.returncode, 7)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_kos_home_live_write_denied_and_root_priority(self):
        os.environ["KOS_HOME"] = "/tmp/kos-live-root"
        self.assertEqual(kos_current._ensure_writable_task_dir("/tmp/kos-live-root/task-1"), 9)
        os.environ["KOS_WORK_DIR"] = "/tmp/kos-work-dir"
        self.assertEqual(kos_current._ensure_writable_task_dir("/tmp/kos-work-dir/task-1"), 9)
        self.assertEqual(kos_current._ensure_writable_task_dir("/tmp/kos-live-root/task-1"), 0)
        os.environ["KOS_WORK_ROOT"] = "/tmp/kos-work-root"
        self.assertEqual(kos_current._ensure_writable_task_dir("/tmp/kos-work-root/task-1"), 9)
        self.assertEqual(kos_current._ensure_writable_task_dir("/tmp/kos-work-dir/task-1"), 0)

    def test_live_write_denied_by_default(self):
        tmp = Path(tempfile.mkdtemp(prefix="kos-current-live-"))
        try:
            pkg, params, auth = self.make_inputs(tmp)
            live = tmp / "live-root"
            live.mkdir()
            task_dir = live / "KOS-DEMO-001"
            proc = self.dispatch(task_dir, pkg, params, auth,
                                 env={"KOS_WORK_ROOT": str(live)})
            self.assertEqual(proc.returncode, 9)
            self.assertIn("DENIED", proc.stderr)
            # scratch 子目录默认放行
            scratch_dir = task_dir / "scratch"
            proc = self.dispatch(scratch_dir, pkg, params, auth,
                                 env={"KOS_WORK_ROOT": str(live)})
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_no_host_hardcode(self):
        source = (SCRIPTS / "kos_current.py").read_text(encoding="utf-8")
        self.assertNotIn("Universe", source)
        self.assertNotIn("/Users/", source)
        self.assertNotIn("doubleshy0n", source)


if __name__ == "__main__":
    unittest.main()
