"""KOS-O116-SCRIPTS-MIGRATE-002: second batch of parameterized generic KOS scripts.

Covers the 4 scripts migrated from the host project's kos scripts (O116 second batch):
- kos_run.sh          (generic command runner + full logger)
- new_task_dir.sh     (task directory scaffold; project name never hardcodes one project)
- kos_suggest.py      (suggestion register; root comes from --root / KOS_WORK_DIR / KOS_HOME / default)
- kos_report_lint.py  (summary-report lint; --require-o41 stays optional; no project hardcoding)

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

import kos_suggest  # noqa: E402

KOS_ENV_KEYS = ("KOS_HOME", "KOS_PROJECT", "KOS_WORK_DIR", "KOS_REQUIRE_O41")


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


def init_git_repo(path: Path) -> str:
    """Init a throw-away git repo with one commit; return the commit SHA."""
    path.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ)
    env["GIT_CONFIG_GLOBAL"] = "/dev/null"

    def git(*args):
        return subprocess.run(["git", *args], cwd=path, env=env,
                              capture_output=True, text=True, check=True)

    git("init", "-q")
    git("config", "user.email", "test@example.com")
    git("config", "user.name", "test")
    (path / "f.txt").write_text("x\n", encoding="utf-8")
    git("add", "f.txt")
    git("commit", "-q", "-m", "init")
    return git("rev-parse", "HEAD").stdout.strip()


class TestKosRun(unittest.TestCase):
    """kos_run.sh：执行命令并把命令行、HEAD、完整输出与退出码写入新日志（拒绝覆盖已有日志）。"""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="kos-run-test-"))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_writes_command_line_head_output_and_exit(self):
        sha = init_git_repo(self.tmp / "repo")
        log = self.tmp / "fresh-name-1.log"
        proc = run_bash("kos_run.sh", ["--log", str(log), "--cwd", str(self.tmp / "repo"),
                                       "--", "echo", "hello"])
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("hello", proc.stdout)
        text = log.read_text(encoding="utf-8")
        self.assertIn("echo hello", text)
        self.assertIn(f"HEAD={sha}", text)
        self.assertIn("EXIT:0", text)

    def test_refuses_to_overwrite_existing_log(self):
        log = self.tmp / "fresh-name-2.log"
        log.write_text("DO-NOT-OVERWRITE\n", encoding="utf-8")
        proc = run_bash("kos_run.sh", ["--log", str(log), "--", "echo", "hi"])
        self.assertEqual(proc.returncode, 3, proc.stdout + proc.stderr)
        self.assertEqual(log.read_text(encoding="utf-8"), "DO-NOT-OVERWRITE\n")

    def test_env_vars_passed_and_non_git_cwd_logs_head_none(self):
        log = self.tmp / "fresh-name-3.log"
        proc = run_bash("kos_run.sh", ["--log", str(log), "--cwd", str(self.tmp),
                                       "--env", "FOO=bar", "--", "sh", "-c", "echo $FOO"])
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("bar", proc.stdout)
        text = log.read_text(encoding="utf-8")
        self.assertIn("HEAD=NONE", text)
        self.assertIn("EXIT:0", text)

    def test_propagates_command_exit_code(self):
        log = self.tmp / "fresh-name-4.log"
        proc = run_bash("kos_run.sh", ["--log", str(log), "--", "sh", "-c", "exit 7"])
        self.assertEqual(proc.returncode, 7, proc.stdout + proc.stderr)
        self.assertIn("EXIT:7", log.read_text(encoding="utf-8"))

    def test_missing_log_argument_is_usage_error(self):
        proc = run_bash("kos_run.sh", ["--", "echo", "hi"])
        self.assertEqual(proc.returncode, 2, proc.stdout + proc.stderr)


class TestNewTaskDir(unittest.TestCase):
    """new_task_dir.sh：任务目录脚手架；项目名优先级 --project > KOS_PROJECT > 当前目录名 > default。"""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="new-task-dir-test-"))
        self.home = self.tmp / "koshome"

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_creates_standard_structure(self):
        proc = run_bash("new_task_dir.sh", ["--project", "demo", "KOS-TEST-001"],
                        cwd=self.tmp, env={"KOS_HOME": str(self.home)})
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        d = self.home / "demo" / "KOS-TEST-001"
        self.assertEqual(proc.stdout.strip(), str(d))
        for sub in ("instructions", "reports", "scratch", "packets"):
            self.assertTrue((d / sub).is_dir(), sub)

    def test_duplicate_id_rejected_without_overwrite(self):
        run_bash("new_task_dir.sh", ["--project", "demo", "KOS-TEST-001"],
                 cwd=self.tmp, env={"KOS_HOME": str(self.home)})
        marker = self.home / "demo" / "KOS-TEST-001" / "instructions" / "keep.md"
        marker.write_text("keep\n", encoding="utf-8")
        proc = run_bash("new_task_dir.sh", ["--project", "demo", "KOS-TEST-001"],
                        cwd=self.tmp, env={"KOS_HOME": str(self.home)})
        self.assertEqual(proc.returncode, 1)
        self.assertIn("EXISTS", proc.stderr)
        self.assertTrue(marker.exists())

    def test_project_defaults_to_current_directory_name(self):
        cwd = self.tmp / "myproj"
        cwd.mkdir()
        proc = run_bash("new_task_dir.sh", ["KOS-TEST-002"],
                        cwd=cwd, env={"KOS_HOME": str(self.home)})
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("/myproj/KOS-TEST-002", proc.stdout)

    def test_unsafe_current_directory_name_falls_back_to_default(self):
        cwd = self.tmp / "my proj"
        cwd.mkdir()
        proc = run_bash("new_task_dir.sh", ["KOS-TEST-003"],
                        cwd=cwd, env={"KOS_HOME": str(self.home)})
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("/default/KOS-TEST-003", proc.stdout)

    def test_kos_project_env_is_honored(self):
        proc = run_bash("new_task_dir.sh", ["KOS-TEST-004"],
                        cwd=self.tmp, env={"KOS_HOME": str(self.home), "KOS_PROJECT": "envproj"})
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("/envproj/KOS-TEST-004", proc.stdout)

    def test_cli_project_beats_kos_project_env(self):
        proc = run_bash("new_task_dir.sh", ["--project", "cliproj", "KOS-TEST-005"],
                        cwd=self.tmp, env={"KOS_HOME": str(self.home), "KOS_PROJECT": "envproj"})
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("/cliproj/KOS-TEST-005", proc.stdout)

    def test_invalid_task_id_rejected(self):
        proc = run_bash("new_task_dir.sh", ["--project", "demo", "lower-case-id"],
                        cwd=self.tmp, env={"KOS_HOME": str(self.home)})
        self.assertEqual(proc.returncode, 2)
        self.assertFalse((self.home / "demo" / "lower-case-id").exists())

    def test_invalid_project_name_rejected(self):
        proc = run_bash("new_task_dir.sh", ["--project", "bad name", "KOS-TEST-006"],
                        cwd=self.tmp, env={"KOS_HOME": str(self.home)})
        self.assertEqual(proc.returncode, 2)
        self.assertFalse((self.home / "bad name").exists())

    def test_no_project_name_hardcoded(self):
        source = (SCRIPTS / "new_task_dir.sh").read_text(encoding="utf-8")
        self.assertNotIn("Universe", source)


class TestKosSuggest(unittest.TestCase):
    """kos_suggest.py：登记观察与改进意见，重复计数；ROOT 支持 --root / KOS_WORK_DIR / KOS_HOME / default。"""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="kos-suggest-test-"))
        self.root = self.tmp / "work"
        (self.root / "PM-LOG").mkdir(parents=True)
        self._saved = {k: os.environ.get(k) for k in KOS_ENV_KEYS}
        for key in KOS_ENV_KEYS:
            os.environ.pop(key, None)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)
        for key, value in self._saved.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value

    def use_root(self):
        kos_suggest.use_root(str(self.root))

    def test_resolve_root_priority(self):
        self.assertEqual(kos_suggest.resolve_root("/tmp/r1"), "/tmp/r1")
        os.environ["KOS_WORK_DIR"] = "/tmp/r2"
        os.environ["KOS_HOME"] = "/tmp/r3"
        self.assertEqual(kos_suggest.resolve_root(None), "/tmp/r2")
        os.environ.pop("KOS_WORK_DIR")
        self.assertEqual(kos_suggest.resolve_root(None), "/tmp/r3")
        os.environ.pop("KOS_HOME")
        self.assertEqual(kos_suggest.resolve_root(None),
                         os.path.join(os.path.expanduser("~"), ".kos-work", "default"))
        self.assertNotIn("Universe", kos_suggest.resolve_root(None))

    def test_add_registers_suggestion_and_ledger_row(self):
        self.use_root()
        report = self.root / "rep.md"
        report.write_text("DONE\n身份行\n", encoding="utf-8")
        proc = run_cli("kos_suggest.py", ["--root", str(self.root), "add",
                                          "--task", "T-1", "--report", str(report),
                                          "--text", "先写测试", "--topic", "tdd"])
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        db = json.loads((self.root / "SUGGESTIONS.json").read_text(encoding="utf-8"))
        self.assertEqual(db["topics"]["tdd"]["count"], 1)
        ledger = (self.root / "PM-LOG" / "suggestions-ledger.md").read_text(encoding="utf-8")
        self.assertIn("先写测试", ledger)
        self.assertIn("tdd", ledger)

    def test_repeat_same_topic_increments_count(self):
        self.use_root()
        report = self.root / "rep.md"
        report.write_text("DONE\n身份行\n", encoding="utf-8")
        run_cli("kos_suggest.py", ["--root", str(self.root), "add",
                                   "--task", "T-1", "--report", str(report),
                                   "--text", "第一句", "--topic", "perf"])
        proc = run_cli("kos_suggest.py", ["--root", str(self.root), "add",
                                          "--task", "T-2", "--report", str(report),
                                          "--text", "第二句", "--topic", "perf"])
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        db = json.loads((self.root / "SUGGESTIONS.json").read_text(encoding="utf-8"))
        self.assertEqual(db["topics"]["perf"]["count"], 2)

    def test_pending_flags_unregistered_items(self):
        self.use_root()
        report = self.root / "rep.md"
        report.write_text(
            "DONE\n身份行\n\n## 观察与改进意见\n\n- 建议甲\n- 建议乙\n",
            encoding="utf-8",
        )
        proc = run_cli("kos_suggest.py", ["--root", str(self.root), "pending", str(report)])
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("建议甲", proc.stdout)
        self.assertIn("建议乙", proc.stdout)
        for text in ("建议甲", "建议乙"):
            run_cli("kos_suggest.py", ["--root", str(self.root), "add",
                                       "--task", "T-1", "--report", str(report),
                                       "--text", text, "--topic", f"topic-{text}"])
        proc = run_cli("kos_suggest.py", ["--root", str(self.root), "pending", str(report)])
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_pending_missing_section(self):
        self.use_root()
        report = self.root / "rep.md"
        report.write_text("DONE\n身份行\n", encoding="utf-8")
        proc = run_cli("kos_suggest.py", ["--root", str(self.root), "pending", str(report)])
        self.assertEqual(proc.returncode, 1)
        self.assertIn("MISSING_SECTION", proc.stdout)

    def test_digest_lists_repeats(self):
        self.use_root()
        report = self.root / "rep.md"
        report.write_text("DONE\n身份行\n", encoding="utf-8")
        for i in range(2):
            run_cli("kos_suggest.py", ["--root", str(self.root), "add",
                                       "--task", f"T-{i}", "--report", str(report),
                                       "--text", f"第{i}句", "--topic", "dup"])
        proc = run_cli("kos_suggest.py", ["--root", str(self.root), "digest"])
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("意见重复 2 次：dup", proc.stdout)


class TestKosReportLint(unittest.TestCase):
    """kos_report_lint.py：摘要报告机械检查；--require-o41 可选；无宿主项目硬编码。"""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="kos-report-lint-test-"))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def write(self, name, text):
        path = self.tmp / name
        path.write_text(text, encoding="utf-8")
        return path

    def test_compliant_report_passes(self):
        report = self.write("plain.md", "DONE\nCole（Executor）；运行时身份 X\n正文\n")
        proc = run_cli("kos_report_lint.py", [str(report)])
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("OK", proc.stdout)

    def test_first_line_must_be_status_word(self):
        report = self.write("bad1.md", "你好\n身份行\n")
        proc = run_cli("kos_report_lint.py", [str(report)])
        self.assertEqual(proc.returncode, 1)
        self.assertIn("第一行不是状态词", proc.stdout)

    def test_empty_second_line_flagged(self):
        report = self.write("bad2.md", "DONE\n\n正文\n")
        proc = run_cli("kos_report_lint.py", [str(report)])
        self.assertEqual(proc.returncode, 1)
        self.assertIn("第二行为空", proc.stdout)
        proc = run_cli("kos_report_lint.py", ["--no-identity-line", str(report)])
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_size_limit_and_explicit_override(self):
        big = "DONE\n身份行\n" + "x" * 13000
        report = self.write("big.md", big)
        proc = run_cli("kos_report_lint.py", [str(report)])
        self.assertEqual(proc.returncode, 1)
        self.assertIn("超过上限", proc.stdout)
        proc = run_cli("kos_report_lint.py", [str(report), "--max-bytes", "20000", "--warn-bytes", "15000"])
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_sha_reference_mismatch_flagged(self):
        log = self.tmp / "verify.log"
        log.write_text("内容\n", encoding="utf-8")
        wrong = hashlib.sha256(b"other").hexdigest()
        report = self.write("ref.md", f"DONE\n身份行\n日志 {log} SHA-256 `{wrong}`\n")
        proc = run_cli("kos_report_lint.py", [str(report)])
        self.assertEqual(proc.returncode, 1)
        self.assertIn("SHA 与实测不符", proc.stdout)
        good = hashlib.sha256(log.read_bytes()).hexdigest()
        report = self.write("ref-ok.md", f"DONE\n身份行\n日志 {log} SHA-256 `{good}`\n")
        proc = run_cli("kos_report_lint.py", [str(report)])
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_require_o41_is_optional(self):
        report = self.write("no-relay.md", "DONE\n身份行\n正文\n")
        proc = run_cli("kos_report_lint.py", [str(report)])
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        proc = run_cli("kos_report_lint.py", ["--require-o41", str(report)])
        self.assertEqual(proc.returncode, 1)
        self.assertIn("缺少 O41 接力节", proc.stdout)
        env = {"KOS_REQUIRE_O41": "1"}
        proc = run_cli("kos_report_lint.py", [str(report)], env=env)
        self.assertEqual(proc.returncode, 1)
        self.assertIn("缺少 O41 接力节", proc.stdout)

    def test_relay_section_checks(self):
        relay = ("## 下一站接力（O41）\n\nnext_role: Jack（PM）\n"
                 "next_step: 复核提交\n")
        body = "DONE\n身份行\n\n" + relay + "\n```text\n交回：X\n```\n"
        report = self.write("relay.md", body)
        proc = run_cli("kos_report_lint.py", [str(report)])
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        report = self.write("relay-norole.md",
                            "DONE\n身份行\n\n## 下一站接力（O41）\n\nnext_step: 复核\n")
        proc = run_cli("kos_report_lint.py", [str(report)])
        self.assertEqual(proc.returncode, 1)
        self.assertIn("缺少 next_role", proc.stdout)
        report = self.write("relay-nostep.md",
                            "DONE\n身份行\n\n## 下一站接力（O41）\n\nnext_role: Jack（PM）\n```text\n交回：X\n```\n")
        proc = run_cli("kos_report_lint.py", [str(report)])
        self.assertEqual(proc.returncode, 1)
        self.assertIn("缺少 next_step", proc.stdout)
        report = self.write("relay-nofinal.md",
                            "DONE\n身份行\n\n## 下一站接力（O41）\n\nnext_role: Jack（PM）\nnext_step: 复核\n")
        proc = run_cli("kos_report_lint.py", [str(report)])
        self.assertEqual(proc.returncode, 1)
        self.assertIn("末尾最终消息三行段", proc.stdout)

    def test_partial_status_requires_pm_role(self):
        report = self.write("partial.md",
                            "PARTIAL\n身份行\n\n## 下一站接力（O41）\n\nnext_role: Lucy（Executor）\nnext_step: 复核\n```text\n交回：X\n```\n")
        proc = run_cli("kos_report_lint.py", [str(report)])
        self.assertEqual(proc.returncode, 1)
        self.assertIn("必须交", proc.stdout)

    def test_no_project_hardcoding(self):
        source = (SCRIPTS / "kos_report_lint.py").read_text(encoding="utf-8")
        self.assertNotIn("Universe", source)


if __name__ == "__main__":
    unittest.main()
