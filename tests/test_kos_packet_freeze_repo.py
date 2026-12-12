#!/usr/bin/env python3
"""Tests for the cross-repository packet freeze entry (scripts/kos_packet_freeze_repo.py).

The scenario: the package baseline is a commit in the kit, but the packet
format tools live in another repository. The tools' own freeze step calls the
checker without ``--repo-root``, so the checker looks in its own repository and
rejects the baseline. These tests pin both halves:

- the defect (a stand-in freeze.py without ``--repo-root`` fails on a foreign
  baseline), and
- the fix (the new entry passes the target repository to the gate, defaults the
  baseline lookup there, and still fails closed).
"""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPOSITORY = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = REPOSITORY / "scripts"
FIXTURE_TOOL = REPOSITORY / "tests" / "fixtures" / "packet_tool"
ENTRY = SCRIPTS_DIR / "kos_packet_freeze_repo.py"

sys.path.insert(0, str(SCRIPTS_DIR))

import kos_packet_freeze_repo as kpfr  # noqa: E402


def run(cmd, cwd=None, env=None):
    return subprocess.run(
        cmd, cwd=cwd, capture_output=True, text=True, env=env, timeout=120
    )


def init_repo(path: Path, filename: str, content: str) -> str:
    """Create a git repository with one commit and return that commit's SHA."""
    path.mkdir(parents=True, exist_ok=True)
    run(["git", "init", "-q"], cwd=path)
    run(["git", "config", "user.email", "tests@example.invalid"], cwd=path)
    run(["git", "config", "user.name", "KOS tests"], cwd=path)
    (path / filename).write_text(content, encoding="utf-8")
    run(["git", "add", "--", filename], cwd=path)
    run(["git", "commit", "-q", "-m", "fixture commit"], cwd=path)
    return run(["git", "rev-parse", "HEAD"], cwd=path).stdout.strip()


class PopOptionTest(unittest.TestCase):
    """The entry must strip only its own flags, leaving upstream argv intact."""

    def test_value_form_is_removed(self):
        value, rest = kpfr.pop_option(["--repo-root", "/r", "--title", "t"], "--repo-root")
        self.assertEqual(value, "/r")
        self.assertEqual(rest, ["--title", "t"])

    def test_equals_form_is_removed(self):
        value, rest = kpfr.pop_option(["--repo-root=/r", "--forbid", "old"], "--repo-root")
        self.assertEqual(value, "/r")
        self.assertEqual(rest, ["--forbid", "old"])

    def test_missing_value_is_an_error(self):
        with self.assertRaises(SystemExit):
            kpfr.pop_option(["--repo-root"], "--repo-root")

    def test_absent_option_leaves_argv_untouched(self):
        value, rest = kpfr.pop_option(["--forbid", "old"], "--repo-root")
        self.assertIsNone(value)
        self.assertEqual(rest, ["--forbid", "old"])

    def test_has_option_matches_both_forms(self):
        self.assertTrue(kpfr.has_option(["--repo", "/r"], "--repo"))
        self.assertTrue(kpfr.has_option(["--repo=/r"], "--repo"))
        self.assertFalse(kpfr.has_option(["--repo-root", "/r"], "--repo"))

    def test_abbreviation_covers_argparse_prefixes(self):
        """argparse accepts unambiguous prefixes; the guard must see them all."""
        for token in ("--no-pkg-lint", "--no-pkg-l", "--no-pkg", "--no-p", "--n"):
            self.assertTrue(kpfr.has_abbreviation([token], "--no-pkg-lint"), token)
        self.assertTrue(kpfr.has_abbreviation(["--no-pkg-l=1"], "--no-pkg-lint"))
        self.assertFalse(kpfr.has_abbreviation(["--title", "t"], "--no-pkg-lint"))


class CrossRepoFreezeTest(unittest.TestCase):
    """End-to-end runs of the entry against two repositories with different HEADs."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)
        # Target repository: the baseline the package is frozen against.
        self.target = self.tmp / "target-repo"
        self.target_head = init_repo(self.target, "kit.txt", "kit side\n")
        # Decoy repository: a different HEAD, and the working directory we run
        # from, so a lookup that falls back to cwd resolves the wrong commit.
        self.decoy = self.tmp / "decoy-repo"
        self.decoy_head = init_repo(self.decoy, "other.txt", "other side\n")
        # Copy the decoy's commit into the target repository so a run that
        # deliberately resolves the baseline from the decoy still has it
        # vouched for by --repo-root; this isolates "where the baseline was
        # read from" from "which repository may attest to it".
        fetched = run(["git", "-C", str(self.target), "fetch", "-q", str(self.decoy), "HEAD"])
        self.assertEqual(fetched.returncode, 0, fetched.stderr)
        self.log = self.tmp / "lint.log"
        self.env = dict(os.environ)
        self.env["PYTHONDONTWRITEBYTECODE"] = "1"
        self.env["PACKET_LINT_LOG"] = str(self.log)

    def tearDown(self):
        self._tmp.cleanup()

    def write_draft(self, name: str, pin_worktree: Path | None) -> Path:
        body = "包草稿\n"
        if pin_worktree is not None:
            body += f"起点：{{{{git-head:{pin_worktree}}}}}\n"
        draft = self.tmp / name
        draft.write_text(body, encoding="utf-8")
        return draft

    def freeze(self, draft: Path, out: Path, extra: list[str]) -> subprocess.CompletedProcess:
        return run(
            [sys.executable, "-I", "-B", str(ENTRY), str(draft), str(out),
             "--title", "跨仓库冻结", "--role", "Quality Reviewer",
             "--tool-repo", str(FIXTURE_TOOL), *extra],
            cwd=self.decoy, env=self.env,
        )

    def gate_argv(self) -> list[str]:
        lines = self.log.read_text(encoding="utf-8").splitlines()
        self.assertTrue(lines, "the gate was never invoked")
        return lines[-1].split()

    def test_red_without_repo_root_the_gate_cannot_see_the_baseline(self):
        """The defect itself: the tool's own gate has no way to name the baseline repo."""
        draft = self.write_draft("red.md", self.target)
        out = self.tmp / "red.frozen.md"
        result = run(
            [sys.executable, "-I", "-B",
             str(FIXTURE_TOOL / "scripts" / "kos" / "freeze.py"),
             str(draft), str(out), "--title", "t", "--role", "r",
             "--repo", str(self.target)],
            cwd=self.decoy, env=self.env,
        )
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("E11", result.stderr)
        self.assertFalse(out.exists(), "a failed gate must not leave a frozen package")
        self.assertNotIn("--repo-root", self.gate_argv())

    def test_gate_is_told_the_target_repository(self):
        draft = self.write_draft("green.md", self.target)
        out = self.tmp / "green.frozen.md"
        result = self.freeze(draft, out, ["--repo-root", str(self.target)])
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertTrue(out.exists())
        argv = self.gate_argv()
        self.assertIn("--repo-root", argv)
        self.assertEqual(argv[argv.index("--repo-root") + 1], str(self.target))
        self.assertEqual(argv[argv.index("--start") + 1], self.target_head)

    def test_baseline_defaults_to_target_repo_not_working_directory(self):
        """Without a git-head pin, --repo must be the target repo, not cwd."""
        draft = self.write_draft("unpinned.md", None)
        out = self.tmp / "unpinned.frozen.md"
        result = self.freeze(draft, out, ["--repo-root", str(self.target)])
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        start = self.gate_argv()[self.gate_argv().index("--start") + 1]
        self.assertEqual(start, self.target_head)
        self.assertNotEqual(start, self.decoy_head)

    def test_explicit_repo_argument_is_respected(self):
        draft = self.write_draft("pinned.md", None)
        out = self.tmp / "pinned.frozen.md"
        result = self.freeze(
            draft, out, ["--repo-root", str(self.target), "--repo", str(self.decoy)]
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        start = self.gate_argv()[self.gate_argv().index("--start") + 1]
        self.assertEqual(start, self.decoy_head)
        # The gate is still told which repository may vouch for baseline SHAs.
        argv = self.gate_argv()
        self.assertEqual(argv[argv.index("--repo-root") + 1], str(self.target))

    def test_failure_still_fails_closed(self):
        """A baseline that exists nowhere must abort and remove the package."""
        draft = self.write_draft("bad.md", None)
        out = self.tmp / "bad.frozen.md"
        missing = "0" * 40
        result = self.freeze(
            draft, out, ["--repo-root", str(self.target), "--start", missing]
        )
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("E11", result.stderr)
        self.assertFalse(out.exists())

    def test_repo_root_is_required(self):
        draft = self.write_draft("norepo.md", None)
        result = self.freeze(draft, self.tmp / "norepo.frozen.md", [])
        self.assertEqual(result.returncode, 1)
        self.assertIn("--repo-root", result.stderr)
        self.assertFalse(self.log.exists(), "the gate must not run without a target repo")

    def test_repo_root_must_be_a_git_repository(self):
        plain = self.tmp / "not-a-repo"
        plain.mkdir()
        draft = self.write_draft("plain.md", None)
        result = self.freeze(draft, self.tmp / "plain.frozen.md", ["--repo-root", str(plain)])
        self.assertEqual(result.returncode, 1)
        self.assertIn("not a git repository", result.stderr)

    def test_skip_gate_is_rejected(self):
        draft = self.write_draft("skip.md", None)
        out = self.tmp / "skip.frozen.md"
        result = self.freeze(draft, out, ["--repo-root", str(self.target), "--no-pkg-lint"])
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("--no-pkg-lint is not allowed", result.stderr)
        self.assertFalse(out.exists())

    def test_skip_gate_abbreviation_is_rejected(self):
        """argparse prefixes bypass a literal check; the entry must still refuse."""
        draft = self.write_draft("skip-abbrev.md", None)
        out = self.tmp / "skip-abbrev.frozen.md"
        result = self.freeze(draft, out, ["--repo-root", str(self.target), "--no-pkg-l"])
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("--no-pkg-lint is not allowed", result.stderr)
        self.assertFalse(out.exists())

    def test_upstream_parser_really_accepts_the_abbreviation(self):
        """Proof the guard is needed: the upstream parser treats --no-pkg-l as the flag."""
        draft = self.write_draft("upstream-abbrev.md", None)
        out = self.tmp / "upstream-abbrev.frozen.md"
        result = run(
            [sys.executable, "-I", "-B",
             str(FIXTURE_TOOL / "scripts" / "kos" / "freeze.py"),
             str(draft), str(out), "--title", "t", "--role", "r",
             "--repo", str(self.target), "--no-pkg-l"],
            cwd=self.decoy, env=self.env,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertTrue(out.exists())
        self.assertFalse(self.log.exists(), "the gate ran although the flag skipped it")

    def test_upstream_clause_check_still_runs(self):
        draft = self.write_draft("clause.md", None)
        draft.write_text("FORBIDDEN_FIXTURE_CLAUSE", encoding="utf-8")
        out = self.tmp / "clause.frozen.md"
        result = self.freeze(draft, out, ["--repo-root", str(self.target)])
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("upstream clause check failed", result.stderr)
        self.assertFalse(out.exists())

    def test_tool_repo_option_is_required(self):
        draft = self.write_draft("missing-option.md", None)
        result = run([sys.executable, "-I", str(ENTRY), str(draft),
                      str(self.tmp / "out.md"), "--repo-root", str(self.target)],
                     cwd=self.decoy, env=self.env)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("--tool-repo is required", result.stderr)

    def test_missing_tool_file_fails_with_the_path(self):
        draft = self.write_draft("notool.md", None)
        empty_tool = self.tmp / "empty-tool"
        empty_tool.mkdir()
        result = self.freeze(
            draft, self.tmp / "notool.frozen.md",
            ["--repo-root", str(self.target), "--tool-repo", str(empty_tool)],
        )
        self.assertEqual(result.returncode, 1)
        self.assertIn("freeze tool not found", result.stderr)


@unittest.skipUnless(os.environ.get("KOS_PACKET_TOOL_REPO"),
                     "set KOS_PACKET_TOOL_REPO to run the authoritative tool tests")
class AuthoritativeCrossRepoTest(unittest.TestCase):
    """Exercise the real freeze and lint scripts with separate git object stores."""

    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmpdir.cleanup)
        self.tmp = Path(self.tmpdir.name)
        self.target = self.tmp / "target"
        self.decoy = self.tmp / "decoy"
        self.target_head = init_repo(self.target, "kit.txt", "target\n")
        init_repo(self.decoy, "other.txt", "decoy\n")
        self.tool_repo = Path(os.environ["KOS_PACKET_TOOL_REPO"])
        for name in ("freeze.py", "kos-pkg-lint.py", "clauses_spec.py"):
            self.assertTrue((self.tool_repo / "scripts" / "kos" / name).is_file(), name)
        absent = run(["git", "-C", str(self.decoy), "cat-file", "-e",
                      self.target_head + "^{commit}"])
        self.assertNotEqual(absent.returncode, 0, "target commit leaked into decoy")
        self.draft = self.tmp / "draft.md"
        self.draft.write_text(
            "# 测试包\n\n**你的角色：Quality Reviewer。你不是 PM。**\n\n"
            "最终消息只写一句话：状态 + 报告路径 + SHA-256。\n\n"
            "写入被拒时立即停止。不主动写 /tmp。\n\n"
            "授权原文另存 `reports/x.md` 并算 SHA-256。报告写入 `reports/x.md`。\n\n"
            "报告最后一行按检查器要求填写 NEXT-HANDOFF。\n", encoding="utf-8")

    def freeze(self, extra):
        out = self.tmp / "frozen.md"
        result = run([sys.executable, "-I", str(ENTRY), str(self.draft), str(out),
                      "--title", "cross repo", "--role", "Quality Reviewer",
                      "--tool-repo", str(self.tool_repo), *extra], cwd=self.decoy)
        return result, out

    def test_target_commit_passes_authoritative_gate(self):
        result, out = self.freeze(["--repo-root", str(self.target)])
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertTrue(out.exists())
        self.assertIn("pkg-lint gate --repo-root=" + str(self.target), result.stdout + result.stderr)

    def test_wrong_commit_and_wrong_repository_fail_closed(self):
        for extra in (["--repo-root", str(self.target), "--start", "0" * 40],
                      ["--repo-root", str(self.decoy), "--start", self.target_head]):
            with self.subTest(extra=extra):
                result, out = self.freeze(extra)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("E11", result.stdout + result.stderr)
                self.assertFalse(out.exists())

    def test_skip_gate_and_abbreviation_are_rejected(self):
        for flag in ("--no-pkg-lint", "--no-pkg-l"):
            with self.subTest(flag=flag):
                result, out = self.freeze(["--repo-root", str(self.target), flag])
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("--no-pkg-lint is not allowed", result.stderr)
                self.assertFalse(out.exists())


if __name__ == "__main__":
    unittest.main()