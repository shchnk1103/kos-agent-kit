"""KOS-KIT-RETENTION-RULE-WIRE-053: path-class wiring and worker preflight tests.

Covers the planner wiring of the reviewed REPO_ROOT / TASK_LOCAL / OWNERSHIP_REGISTRY /
UNKNOWN_BLOCKED helper and the worker preflight (frozen inputs, report shape, path classes)
that must pass before a plan can be emitted. Reuses the throw-away World fixture from
tests/test_kos_retention.py. Git runs only on throw-away local repositories. Read-only
planner modes only: apply/rollback are never exercised beyond their existing refusal.
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import kos_retention as kr  # noqa: E402
import kos_retention_wiring as krw  # noqa: E402
from test_kos_retention import RetentionTestBase, sha256_file  # noqa: E402

GIT_ENV = {
    "GIT_CONFIG_NOSYSTEM": "1",
    "GIT_AUTHOR_NAME": "t",
    "GIT_AUTHOR_EMAIL": "t@example.invalid",
    "GIT_COMMITTER_NAME": "t",
    "GIT_COMMITTER_EMAIL": "t@example.invalid",
}


def git(repo: Path, *args: str) -> str:
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_ENV)
    result = subprocess.run(
        ["git", "-C", str(repo), *args], check=True, capture_output=True, text=True, env=env
    )
    return result.stdout.strip()


class WireTestBase(RetentionTestBase):
    """Throw-away repo root with registered worktrees plus a frozen worker task."""

    def setUp(self) -> None:
        super().setUp()
        base = Path(self._tmp.name)
        self.repo = base / "Universe Keyboard"
        self.repo.mkdir()
        git(self.repo, "init", "-q")
        (self.repo / "seed.txt").write_text("seed\n", encoding="utf-8")
        git(self.repo, "add", "seed.txt")
        git(self.repo, "-c", "commit.gpgsign=false", "commit", "-q", "-m", "seed")
        # Explicit integration base ref (064): the seeded branch, passed on every wired call.
        self.base_ref = git(self.repo, "symbolic-ref", "--short", "HEAD")
        self.world.terminal_task("T-OWNER")

    def add_worktree(self, path: Path, branch: str) -> Path:
        path.parent.mkdir(parents=True, exist_ok=True)
        git(self.repo, "worktree", "add", "-q", str(path), "-b", branch)
        return path

    def commit_in(self, path: Path, name: str) -> None:
        (path / name).write_text(name + "\n", encoding="utf-8")
        git(path, "add", name)
        git(path, "-c", "commit.gpgsign=false", "commit", "-q", "-m", name)

    def worker_task(self, report_lines: list[str] | None = None) -> tuple[Path, Path]:
        task = Path(self._tmp.name) / "worker" / "WORKER-TASK-001"
        (task / "instructions").mkdir(parents=True)
        (task / "reports").mkdir()
        frozen = task / "instructions" / "task-r1.md"
        frozen.write_text("# worker task\n", encoding="utf-8")
        (task / "instructions" / "inputs.sha256").write_text(
            sha256_file(frozen) + "  instructions/task-r1.md\n", encoding="utf-8"
        )
        report = task / "reports" / "task-r1.md"
        lines = report_lines or [
            "DONE",
            "Cole (Executor); runtime identity: Grok Bot",
            "",
            "Body.",
            "",
            "NEXT-HANDOFF: next_role=Quality ; packet_type=quality-review ; input=x+" + "0" * 64,
        ]
        report.write_text("\n".join(lines) + "\n", encoding="utf-8")
        return task, report

    def wired_plan(self, *extra: str) -> tuple[int, dict, str]:
        # Default --tier plan (two gate samples) under the deterministic load seam.
        argv = ["plan"] + self.world.argv(
            "--git-dir",
            str(self.repo),
            "--repo-root",
            str(self.repo),
            "--base-ref",
            self.base_ref,
            *extra,
        )
        code, out, err = self.run_cli(argv)
        return code, json.loads(out) if out.strip() else {}, err

    def entry(self, plan: dict, path: Path) -> dict:
        real = os.path.realpath(path)
        return next(e for e in plan["worktrees"] if os.path.realpath(e["path"]) == real)


class TestPathClassWiring(WireTestBase):
    def test_repo_root_is_excluded_without_unresolved_blocker(self) -> None:
        code, plan, err = self.wired_plan()
        self.assertEqual(err, "")
        root_entry = self.entry(plan, self.repo)
        self.assertEqual(root_entry["path_class"], "REPO_ROOT")
        self.assertEqual(root_entry["mapping"], "repo_root")
        self.assertTrue(root_entry["excluded"])
        self.assertTrue(root_entry["never_delete"])
        self.assertFalse(
            any(os.path.realpath(b["path"]) == os.path.realpath(self.repo) for b in plan["blockers"])
        )
        self.assertTrue(plan["path_classes"]["enabled"])

    def test_unknown_worktree_stays_blocked_even_when_basename_matches_task(self) -> None:
        stray = self.add_worktree(Path(self._tmp.name) / "T-OWNER-stray", "stray")
        code, plan, err = self.wired_plan()
        item = self.entry(plan, stray)
        self.assertEqual(item["path_class"], "UNKNOWN_BLOCKED")
        self.assertEqual(item["mapping"], "unresolved")
        self.assertTrue(
            any(
                b["code"] == "UNRESOLVED_WORKTREE"
                and os.path.realpath(b["path"]) == os.path.realpath(stray)
                for b in plan["blockers"]
            )
        )
        self.assertEqual(plan["status"], "blocked")
        self.assertEqual(code, kr.EXIT_BLOCKED)

    def test_task_local_unmerged_or_dirty_worktree_stays_blocked(self) -> None:
        clean = self.add_worktree(self.world.root / "T-OWNER" / "worktree", "clean")
        code, plan, err = self.wired_plan()
        item = self.entry(plan, clean)
        self.assertEqual(item["path_class"], "TASK_LOCAL")
        self.assertEqual(item["mapping"], "T-OWNER")
        self.assertFalse(item["preserve"])
        self.assertIn("WORKTREE_PROTECTED", self.row(plan, "T-OWNER")["reasons"])

        self.commit_in(clean, "unmerged.txt")
        code, plan, err = self.wired_plan()
        item = self.entry(plan, clean)
        self.assertTrue(item["preserve"])
        self.assertTrue(item["git_state"]["has_unmerged_commits"])
        self.assertTrue(any(b["code"] == "WORKTREE_UNMERGED_OR_DIRTY" for b in plan["blockers"]))
        self.assertEqual(plan["status"], "blocked")

    def test_task_local_dirty_worktree_stays_blocked(self) -> None:
        dirty = self.add_worktree(self.world.root / "T-OWNER" / "worktrees" / "w1", "dirty")
        (dirty / "scratch.txt").write_text("x\n", encoding="utf-8")
        code, plan, err = self.wired_plan()
        item = self.entry(plan, dirty)
        self.assertEqual(item["path_class"], "TASK_LOCAL")
        self.assertTrue(item["git_state"]["is_dirty"])
        self.assertTrue(item["preserve"])
        self.assertTrue(any(b["code"] == "WORKTREE_UNMERGED_OR_DIRTY" for b in plan["blockers"]))

    def test_ownership_registry_records_owner_and_malformed_registry_fails_closed(self) -> None:
        orphan = self.add_worktree(Path(self._tmp.name) / "orphan-37bb6dd", "orphan")
        registry = Path(self._tmp.name) / "registry.json"
        registry.write_text(
            json.dumps(
                {
                    "entries": [
                        {
                            "path": str(orphan),
                            "owner": "Human",
                            "preserve": True,
                            "blocks_plan": True,
                            "reason": "CRITICAL_ORPHAN",
                        }
                    ]
                }
            ),
            encoding="utf-8",
        )
        code, plan, err = self.wired_plan("--ownership-registry", str(registry))
        item = self.entry(plan, orphan)
        self.assertEqual(item["path_class"], "OWNERSHIP_REGISTRY")
        self.assertEqual(item["owner"], "Human")
        self.assertTrue(any(b["code"] == "WORKTREE_REGISTRY_PRESERVED" for b in plan["blockers"]))

        bad = Path(self._tmp.name) / "bad.json"
        bad.write_text("{not-json", encoding="utf-8")
        code, plan, err = self.wired_plan("--ownership-registry", str(bad))
        item = self.entry(plan, orphan)
        self.assertEqual(item["path_class"], "UNKNOWN_BLOCKED")
        self.assertTrue(plan["path_classes"]["registry_errors"])
        self.assertTrue(any(b["code"] == "UNRESOLVED_WORKTREE" for b in plan["blockers"]))

    def test_without_repo_root_legacy_mapping_is_unchanged(self) -> None:
        code, out, err = self.run_cli(
            ["plan"] + self.world.argv("--git-dir", str(self.repo))
        )
        plan = json.loads(out)
        self.assertEqual(plan["path_classes"], {"enabled": False})
        self.assertNotIn("path_class", self.entry(plan, self.repo))

    def test_registry_without_repo_root_is_usage_error(self) -> None:
        code, out, err = self.run_cli(
            ["plan"] + self.world.argv("--ownership-registry", "/nonexistent.json")
        )
        self.assertEqual(code, kr.EXIT_USAGE)


class TestWorkerPreflight(WireTestBase):
    def preflight_plan(self, task: Path, report: Path | None, out: Path, *extra: str):
        args = ["--worker-task", str(task), "--out", str(out), *extra]
        if report is not None:
            args += ["--worker-report", str(report)]
        return self.wired_plan(*args)

    def test_passing_preflight_emits_plan_with_recorded_checks(self) -> None:
        task, report = self.worker_task()
        out = Path(self._tmp.name) / "plan-ok.json"
        code, plan, err = self.preflight_plan(task, report, out)
        self.assertTrue(out.is_file())
        written = json.loads(out.read_text(encoding="utf-8"))
        self.assertEqual(written["worker_preflight"]["decision"], "passed")
        checks = written["worker_preflight"]["checks"]
        self.assertTrue(checks["frozen_inputs"]["ok"])
        self.assertTrue(checks["report_shape"]["ok"])
        self.assertTrue(checks["path_class"]["ok"])

    def assert_refused(self, code: int, plan: dict, out: Path, blocker: str) -> None:
        self.assertEqual(code, kr.EXIT_BLOCKED)
        self.assertEqual(plan["worker_preflight"]["decision"], "refused")
        self.assertEqual(plan["status"], "noop")
        self.assertEqual(plan["rows"], [])
        self.assertTrue(any(b["code"] == blocker for b in plan["blockers"]), plan["blockers"])
        self.assertFalse(out.exists(), "no plan may be emitted when preflight refuses")

    def test_frozen_input_mismatch_refuses_plan(self) -> None:
        task, report = self.worker_task()
        (task / "instructions" / "task-r1.md").write_text("# changed\n", encoding="utf-8")
        out = Path(self._tmp.name) / "plan-frozen.json"
        code, plan, err = self.preflight_plan(task, report, out)
        self.assert_refused(code, plan, out, krw.PREFLIGHT_FROZEN_INPUTS)

    def test_missing_manifest_refuses_plan(self) -> None:
        task, report = self.worker_task()
        manifest = task / "instructions" / "inputs.sha256"
        manifest.write_text("", encoding="utf-8")
        out = Path(self._tmp.name) / "plan-empty.json"
        code, plan, err = self.preflight_plan(task, report, out)
        self.assert_refused(code, plan, out, krw.PREFLIGHT_FROZEN_INPUTS)

    def test_bad_report_shape_refuses_plan(self) -> None:
        task, report = self.worker_task(["DONE", "no identity line", "", "NEXT-HANDOFF: x"])
        out = Path(self._tmp.name) / "plan-shape.json"
        code, plan, err = self.preflight_plan(task, report, out)
        self.assert_refused(code, plan, out, krw.PREFLIGHT_REPORT_SHAPE)

    def test_report_without_final_next_handoff_refuses_plan(self) -> None:
        task, report = self.worker_task(
            ["DONE", "Cole (Executor); runtime identity: Grok Bot", "NEXT-HANDOFF: x", "trailing"]
        )
        out = Path(self._tmp.name) / "plan-tail.json"
        code, plan, err = self.preflight_plan(task, report, out)
        self.assert_refused(code, plan, out, krw.PREFLIGHT_REPORT_SHAPE)

    def test_missing_report_refuses_plan(self) -> None:
        task, report = self.worker_task()
        out = Path(self._tmp.name) / "plan-noreport.json"
        code, plan, err = self.preflight_plan(task, None, out)
        self.assert_refused(code, plan, out, krw.PREFLIGHT_REPORT_SHAPE)

    def test_path_class_check_requires_repo_root(self) -> None:
        task, report = self.worker_task()
        out = Path(self._tmp.name) / "plan-noclass.json"
        code, stdout, err = self.run_cli(
            ["plan"]
            + self.world.argv(
                "--git-dir",
                str(self.repo),
                "--worker-task",
                str(task),
                "--worker-report",
                str(report),
                "--out",
                str(out),
            )
        )
        self.assert_refused(code, json.loads(stdout), out, krw.PREFLIGHT_PATH_CLASS)

    def test_manifest_path_escape_fails_closed(self) -> None:
        task, report = self.worker_task()
        outside = Path(self._tmp.name) / "outside.txt"
        outside.write_text("o\n", encoding="utf-8")
        digest = hashlib.sha256(outside.read_bytes()).hexdigest()
        (task / "instructions" / "inputs.sha256").write_text(
            digest + "  ../outside.txt\n", encoding="utf-8"
        )
        result = krw.check_frozen_inputs(str(task))
        self.assertFalse(result["ok"])


class TestExplicitBaseRef(WireTestBase):
    """KOS-KIT-RETENTION-HARDEN-064: --repo-root requires an explicit, resolvable --base-ref."""

    def assert_usage(self, argv: list[str], needle: str | None = None) -> None:
        code, out, err = self.run_cli(argv)
        self.assertEqual(code, kr.EXIT_USAGE, err)
        self.assertEqual(out, "")
        if needle:
            self.assertIn(needle, err)

    def wired_argv(self, mode: str, *extra: str) -> list[str]:
        return [mode] + self.world.argv(
            "--git-dir", str(self.repo), "--repo-root", str(self.repo), *extra
        )

    def test_repo_root_without_base_ref_is_usage_error(self) -> None:
        modes = (
            ("plan", []),
            ("verify-plan", ["--plan", "missing.json"]),
            ("explain", ["--path", "x"]),
        )
        for mode, extra in modes:
            self.assert_usage(self.wired_argv(mode, *extra), "--base-ref")

    def test_base_ref_without_repo_root_is_usage_error(self) -> None:
        modes = (
            ("plan", []),
            ("verify-plan", ["--plan", "missing.json"]),
            ("explain", ["--path", "x"]),
        )
        for mode, extra in modes:
            self.assert_usage(
                [mode]
                + self.world.argv(
                    "--git-dir", str(self.repo), "--base-ref", self.base_ref, *extra
                ),
                "--repo-root",
            )

    def test_empty_or_dash_prefixed_base_ref_is_usage_error(self) -> None:
        for bad in ("", "   ", "-foo", "--all"):
            needle = "BASE_REF_UNRESOLVED" if bad.strip() else "--base-ref"
            self.assert_usage(self.wired_argv("plan", "--base-ref=" + bad), needle)
        # A separate option-looking value is rejected by the parser itself (usage error).
        self.assert_usage(self.wired_argv("plan", "--base-ref", "--all"))

    def test_unresolvable_base_ref_fails_closed_without_head_fallback(self) -> None:
        local = self.add_worktree(self.world.root / "T-OWNER" / "worktree", "local")
        self.commit_in(local, "unmerged.txt")
        out_path = Path(self._tmp.name) / "plan-badref.json"
        self.assert_usage(
            self.wired_argv("plan", "--base-ref", "no-such-ref-064", "--out", str(out_path)),
            "BASE_REF_UNRESOLVED",
        )
        self.assertFalse(out_path.exists())
        # Direct planner-side call without a base ref also fails closed before classification.
        with self.assertRaises(krw.BaseRefError):
            krw.apply_path_classes(
                [], [], repo_root=str(self.repo), task_root=str(self.world.root),
                known_tasks=[], ownership_registry=None, base_ref=None,
            )

    def test_branch_name_and_full_sha_resolve_and_are_recorded(self) -> None:
        sha = git(self.repo, "rev-parse", "HEAD")
        for ref in (self.base_ref, sha):
            code, plan, err = self.wired_plan("--base-ref", ref)
            self.assertEqual(err, "")
            self.assertEqual(plan["resource_gate"]["tier"], "plan")
            self.assertEqual(plan["path_classes"]["base_ref"], ref)
            self.assertEqual(plan["path_classes"]["base_ref_commit"], sha)

    def test_unmerged_is_judged_against_explicit_base_not_repo_head(self) -> None:
        # Repo-root HEAD moves to a feature branch; the integration branch stays at the seed.
        git(self.repo, "checkout", "-q", "-b", "feature-064")
        self.commit_in(self.repo, "feature.txt")
        feature = git(self.repo, "rev-parse", "HEAD")
        self.assertNotEqual(feature, git(self.repo, "rev-parse", self.base_ref))
        local = self.add_worktree(self.world.root / "T-OWNER" / "worktree", "local")
        self.assertEqual(git(local, "rev-parse", "HEAD"), feature)

        code, plan, err = self.wired_plan("--base-ref", self.base_ref)
        item = self.entry(plan, local)
        self.assertEqual(item["path_class"], "TASK_LOCAL")
        self.assertTrue(item["git_state"]["has_unmerged_commits"])
        self.assertTrue(item["preserve"])
        self.assertTrue(any(b["code"] == "WORKTREE_UNMERGED_OR_DIRTY" for b in plan["blockers"]))
        integration = git(self.repo, "rev-parse", self.base_ref)
        self.assertEqual(plan["path_classes"]["base_ref_commit"], integration)

        # The same commit is merged into the feature branch: not falsely flagged as unmerged.
        code, plan, err = self.wired_plan("--base-ref", "feature-064")
        item = self.entry(plan, local)
        self.assertFalse(item["git_state"]["has_unmerged_commits"])
        self.assertFalse(item["preserve"])
        self.assertFalse(any(b["code"] == "WORKTREE_UNMERGED_OR_DIRTY" for b in plan["blockers"]))
        self.assertEqual(plan["path_classes"]["base_ref_commit"], feature)

    def test_high_load_on_plan_tier_refuses_wired_plan(self) -> None:
        self.inject_load(40.0, 40.0)
        code, plan, err = self.wired_plan()
        self.assertEqual(code, kr.EXIT_BLOCKED)
        self.assertEqual(plan["status"], "noop")
        self.assertEqual(plan["resource_gate"]["tier"], "plan")
        self.assertIn("RESOURCE_GATE_LOAD", plan["resource_gate"]["reasons"])
        self.assertNotIn("path_classes", plan)


if __name__ == "__main__":
    unittest.main()
