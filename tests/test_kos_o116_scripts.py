"""KOS-O116-SCRIPTS-MIGRATE-001: migrated zero-coupling generic KOS scripts.

Covers the 4 scripts migrated from the Universe Keyboard repo (O116 first batch):
- kos_contains.py  (regex line-containment check, CLI only — module body runs on import)
- kos_impact.py    (fixed-string git grep hit classification)
- verify_tree.py   (directory vs sha256 inventory / zip verification)
- claim_check.py   (mechanical provenance check for fact-bearing doc changes)

Fixture git repositories are throw-away temp repos; standard library only, read-only
against the repo under test.
"""

import contextlib
import hashlib
import io
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))

import claim_check  # noqa: E402
import kos_impact  # noqa: E402
import verify_tree  # noqa: E402


def run_cli(script: str, args: list) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPTS / script)] + args,
        capture_output=True, text=True,
    )


def init_git_repo(path: Path) -> str:
    """Init a throw-away git repo and return its path; first commit done by caller."""
    path.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ)
    env["GIT_AUTHOR_NAME"] = env["GIT_COMMITTER_NAME"] = "test"
    env["GIT_AUTHOR_EMAIL"] = env["GIT_COMMITTER_EMAIL"] = "test@example.com"
    env["GIT_CONFIG_GLOBAL"] = "/dev/null"

    def git(*args: str, cwd: Path = path) -> subprocess.CompletedProcess:
        return subprocess.run(["git", *args], cwd=cwd, env=env, capture_output=True, text=True, check=True)

    git("init", "-q")
    git("config", "user.email", "test@example.com")
    git("config", "user.name", "test")
    return env


class TestKosContains(unittest.TestCase):
    """kos_contains.py：<正则> <日志> <对照>；日志中匹配行是否逐字出现在对照文件。CLI-only（模块体随导入执行）。"""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="kos-contains-test-"))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_all_matched_lines_present(self):
        log = self.tmp / "log.md"
        ref = self.tmp / "ref.md"
        log.write_text("执行结果：PASS abc\n无关行\n执行结果：DONE 42\n", encoding="utf-8")
        ref.write_text("执行结果：PASS abc\n执行结果：DONE 42\n其他内容\n", encoding="utf-8")
        proc = run_cli("kos_contains.py", ["执行结果：", str(log), str(ref)])
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("匹配 2 行，缺失 0 行", proc.stdout)

    def test_missing_line_reported_and_exit_1(self):
        log = self.tmp / "log.md"
        ref = self.tmp / "ref.md"
        log.write_text("结论 SHA abcdef1234\n结论 SHA 0000ffff11\n", encoding="utf-8")
        ref.write_text("结论 SHA abcdef1234\n", encoding="utf-8")
        proc = run_cli("kos_contains.py", ["结论 SHA", str(log), str(ref)])
        self.assertEqual(proc.returncode, 1)
        self.assertIn("缺失 1 行", proc.stdout)
        self.assertIn("0000ffff11", proc.stdout)

    def test_regex_filters_rows(self):
        log = self.tmp / "log.md"
        ref = self.tmp / "ref.md"
        log.write_text("skip-me\nSHA deadbeef01\n", encoding="utf-8")
        ref.write_text("SHA deadbeef01\n", encoding="utf-8")
        proc = run_cli("kos_contains.py", [r"SHA\s\w+", str(log), str(ref)])
        self.assertEqual(proc.returncode, 0)
        self.assertIn("匹配 1 行", proc.stdout)


class TestKosImpact(unittest.TestCase):
    """kos_impact.py：git grep 固定串命中分类（ALLOWED/LATER/IGNORED/UNCLASSIFIED）。"""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="kos-impact-test-"))
        self.env = init_git_repo(self.tmp)
        (self.tmp / "docs.md").write_text("TODO one\nTODO two\nfine\n", encoding="utf-8")
        (self.tmp / "notes.txt").write_text("TODO three\n", encoding="utf-8")
        subprocess.run(["git", "add", "."], cwd=self.tmp, env=self.env, capture_output=True, check=True)
        subprocess.run(["git", "commit", "-qm", "init"], cwd=self.tmp, env=self.env, capture_output=True, check=True)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_classify_priority(self):
        self.assertEqual(kos_impact.classify("a.md", {"a.md"}, set(), []), "ALLOWED")
        self.assertEqual(kos_impact.classify("b.md", set(), {"b.md"}, []), "LATER")
        self.assertEqual(kos_impact.classify("gen/x.md", set(), set(), ["gen/"]), "IGNORED")
        self.assertEqual(kos_impact.classify("other.md", set(), set(), ["gen/"]), "UNCLASSIFIED")
        # allowed 优先于 later
        self.assertEqual(kos_impact.classify("a.md", {"a.md"}, {"a.md"}, []), "ALLOWED")

    def test_grep_counts_hits(self):
        hits = kos_impact.grep(str(self.tmp), "TODO", None)
        counts = dict(hits)
        self.assertEqual(counts.get("docs.md"), 2)
        self.assertEqual(counts.get("notes.txt"), 1)

    def test_cli_unclassified_exit_1(self):
        proc = run_cli("kos_impact.py", ["--repo", str(self.tmp), "--term", "TODO"])
        self.assertEqual(proc.returncode, 1)
        self.assertIn("UNCLASSIFIED: docs.md notes.txt", proc.stdout)
        self.assertIn("SUMMARY unclassified=2", proc.stdout)

    def test_cli_all_allowed_exit_0(self):
        proc = run_cli("kos_impact.py", ["--repo", str(self.tmp), "--term", "TODO",
                                         "--allowed", "docs.md", "--later", "notes.txt"])
        self.assertEqual(proc.returncode, 0)
        self.assertIn("ALLOWED docs.md (2)", proc.stdout)
        self.assertIn("LATER notes.txt (1)", proc.stdout)

    def test_cli_requires_git_repo(self):
        empty = Path(tempfile.mkdtemp(prefix="kos-impact-empty-"))
        try:
            proc = run_cli("kos_impact.py", ["--repo", str(empty), "--term", "x"])
            self.assertEqual(proc.returncode, 2)
            self.assertIn("不是 git 仓库", proc.stderr)
        finally:
            shutil.rmtree(empty, ignore_errors=True)


class TestVerifyTree(unittest.TestCase):
    """verify_tree.py：目录对照 sha256 清单 / zip；symlink 判 LINK；缺/多/不符各自报告。"""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="verify-tree-test-"))
        self.dir = self.tmp / "tree"
        (self.dir / "sub").mkdir(parents=True)
        (self.dir / "a.txt").write_bytes(b"alpha")
        (self.dir / "sub" / "b.txt").write_bytes(b"beta")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _inventory(self, path: Path, root: Path):
        lines = []
        for p in sorted(root.rglob("*")):
            if p.is_file():
                lines.append(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(root)}")
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        return path

    def test_tree_hashes_and_symlinks(self):
        os.symlink(self.dir / "a.txt", self.dir / "link.txt")
        tree = verify_tree.tree(str(self.dir))
        self.assertEqual(tree["a.txt"], hashlib.sha256(b"alpha").hexdigest())
        self.assertEqual(tree["sub/b.txt"], hashlib.sha256(b"beta").hexdigest())
        self.assertEqual(tree["link.txt"], "LINK")

    def test_inventory_match_exit_0(self):
        inv = self._inventory(self.tmp / "inv.txt", self.dir)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            with self.assertRaises(SystemExit) as cm:
                verify_tree.main(["prog", str(self.dir), "--inventory", str(inv)])
        self.assertEqual(cm.exception.code, 0)
        self.assertIn("missing=0 extra=0 mismatch=0", buf.getvalue())

    def test_inventory_mismatch_exit_1(self):
        inv = self._inventory(self.tmp / "inv.txt", self.dir)
        (self.dir / "a.txt").write_bytes(b"CHANGED")  # 清单建好后再改 → mismatch
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            with self.assertRaises(SystemExit) as cm:
                verify_tree.main(["prog", str(self.dir), "--inventory", str(inv)])
        self.assertEqual(cm.exception.code, 1)
        self.assertIn("mismatch=1", buf.getvalue())
        self.assertIn("mismatch: a.txt", buf.getvalue())

    def test_zip_mode(self):
        (self.dir / "a.txt").write_bytes(b"alpha")  # restore
        zpath = self.tmp / "src.zip"
        with zipfile.ZipFile(zpath, "w") as z:
            z.write(self.dir / "a.txt", "a.txt")
            z.write(self.dir / "sub" / "b.txt", "sub/b.txt")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            with self.assertRaises(SystemExit) as cm:
                verify_tree.main(["prog", str(self.dir), "--zip", str(zpath)])
        self.assertEqual(cm.exception.code, 0)


class TestClaimCheck(unittest.TestCase):
    """claim_check.py：新增行的事实 token 必须出现在来源文档或 base 版本中。"""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="claim-check-test-"))
        self.env = init_git_repo(self.tmp)
        (self.tmp / "doc.md").write_text("# 报告\n初始内容\n", encoding="utf-8")
        (self.tmp / "source-a.md").write_text("来源含 SHA abcdef1234 与日期 2026-11-25。\n", encoding="utf-8")
        subprocess.run(["git", "add", "."], cwd=self.tmp, env=self.env, capture_output=True, check=True)
        subprocess.run(["git", "commit", "-qm", "base"], cwd=self.tmp, env=self.env, capture_output=True, check=True)
        self.base = subprocess.run(["git", "rev-parse", "HEAD"], cwd=self.tmp, env=self.env,
                                   capture_output=True, text=True, check=True).stdout.strip()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _head(self):
        return subprocess.run(["git", "rev-parse", "HEAD"], cwd=self.tmp, env=self.env,
                              capture_output=True, text=True, check=True).stdout.strip()

    def _run_main(self, sources):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            claim_check.main([str(self.tmp), self.base, self._head()] + sources)
        return buf.getvalue()

    def test_supported_tokens_pass(self):
        (self.tmp / "doc.md").write_text("# 报告\n初始内容\n定稿 SHA abcdef1234 于 2026-11-25。\n", encoding="utf-8")
        subprocess.run(["git", "add", "."], cwd=self.tmp, env=self.env, capture_output=True, check=True)
        subprocess.run(["git", "commit", "-qm", "head"], cwd=self.tmp, env=self.env, capture_output=True, check=True)
        out = self._run_main([str(self.tmp / "source-a.md")])
        self.assertIn("== token check", out)
        self.assertIn("none", out)

    def test_unsupported_token_reported(self):
        token = "0011223344"
        (self.tmp / "doc.md").write_text(f"# 报告\n初始内容\n新增 SHA {token}。\n", encoding="utf-8")
        subprocess.run(["git", "add", "."], cwd=self.tmp, env=self.env, capture_output=True, check=True)
        subprocess.run(["git", "commit", "-qm", "head"], cwd=self.tmp, env=self.env, capture_output=True, check=True)
        out = self._run_main([str(self.tmp / "source-a.md")])
        self.assertIn("hex", out)
        self.assertIn(token, out)

    def test_lexicon_check_lists_causal_words(self):
        (self.tmp / "doc.md").write_text("# 报告\n初始内容\n这导致计数增加。\n", encoding="utf-8")
        subprocess.run(["git", "add", "."], cwd=self.tmp, env=self.env, capture_output=True, check=True)
        subprocess.run(["git", "commit", "-qm", "head"], cwd=self.tmp, env=self.env, capture_output=True, check=True)
        out = self._run_main([str(self.tmp / "source-a.md")])
        self.assertIn("== lexicon check", out)
        self.assertIn("导致", out)

    def test_table_cell_count_check(self):
        (self.tmp / "doc.md").write_text(
            "# 报告\n初始内容\n\n| A | B |\n|---|---|\n| 1 | 2 | 3 |\n", encoding="utf-8")
        subprocess.run(["git", "add", "."], cwd=self.tmp, env=self.env, capture_output=True, check=True)
        subprocess.run(["git", "commit", "-qm", "head"], cwd=self.tmp, env=self.env, capture_output=True, check=True)
        out = self._run_main([str(self.tmp / "source-a.md")])
        self.assertIn("== table check", out)
        self.assertIn("3 cells vs header 2", out)

    def test_recomputed_hashes_flag(self):
        token = "0011223344"
        (self.tmp / "doc.md").write_text(f"# 报告\n初始内容\n新增 SHA {token}。\n", encoding="utf-8")
        subprocess.run(["git", "add", "."], cwd=self.tmp, env=self.env, capture_output=True, check=True)
        subprocess.run(["git", "commit", "-qm", "head"], cwd=self.tmp, env=self.env, capture_output=True, check=True)
        hashes = self.tmp / "recomputed.txt"
        full64 = hashlib.sha256(b"recomputed").hexdigest()
        hashes.write_text(full64.upper() + "\n", encoding="utf-8")
        argv, recomputed = claim_check.parse_cli(["--recomputed-hashes", str(hashes), "repo", "b", "h", "s.md"])
        self.assertEqual(recomputed, str(hashes))
        self.assertEqual(argv, ["repo", "b", "h", "s.md"])
        # 合法 64-hex 行（大小写不敏感）入白名单；非法行按设计 sys.exit(2)
        self.assertEqual(claim_check.load_recomputed(str(hashes)), {full64})
        # 验证非法行退出码
        bad = self.tmp / "bad.txt"
        bad.write_text(token + "\n", encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaises(SystemExit) as cm2:
                claim_check.load_recomputed(str(bad))
        self.assertEqual(cm2.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
