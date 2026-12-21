"""KOS-KIT-RETENTION-PLAN-IMPLEMENT-013: read-only planner tests (scripts/kos_retention.py).

Every test method names the r3 policy section or design-009 stage it covers in its docstring.
Fixtures are rendered into throw-away temporary directories; git is used only on a throw-away
local repository. No network, no product tree, and nothing is mutated outside the temporary
directory.
"""

from __future__ import annotations

import contextlib
import hashlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import kos_retention as kr  # noqa: E402


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


class World:
    """A temporary task workspace root plus a receipt ledger."""

    def __init__(self, tmp: str) -> None:
        self.tmp = tmp
        self.root = Path(tmp) / "root"
        self.ledger = Path(tmp) / "REPORT_ACK.json"
        self.root.mkdir(parents=True, exist_ok=True)
        self.write_ledger({})

    def write_ledger(self, acked: dict) -> None:
        self.ledger.write_text(json.dumps({"acked": acked}), encoding="utf-8")

    def task(self, name: str) -> Path:
        task_dir = self.root / name
        (task_dir / "instructions").mkdir(parents=True, exist_ok=True)
        return task_dir

    def report(self, task_dir: Path, name: str, text: str) -> str:
        path = task_dir / "reports" / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return sha256_file(path)

    def current(self, task_dir: Path, state: str, report: str | None, sha: str | None) -> None:
        payload = {"schema": 2, "state": state, "revision": 1}
        if report is not None:
            payload["report_path"] = str(task_dir / "reports" / report)
            payload["report_sha256"] = sha
        (task_dir / "CURRENT.json").write_text(json.dumps(payload), encoding="utf-8")

    def terminal_task(self, name: str, report: str = "code-r1.md", text: str = "DONE\n") -> tuple[Path, str]:
        """A terminal task with a bound, acked report (ledger rewritten to only this entry)."""
        task = self.task(name)
        sha = self.report(task, report, text)
        self.current(task, "COMPLETED", report, sha)
        self.write_ledger({f"{name}/reports/{report}": {"sha256": sha, "acked_at": "t"}})
        return task, sha

    def argv(self, *extra: str, load_limit: str = "100") -> list[str]:
        return [
            "--root",
            str(self.root),
            "--ledger",
            str(self.ledger),
            "--max-age-hours",
            "0",
            "--load-limit",
            load_limit,
            "--sample-interval",
            "0",
            *extra,
        ]


# Deterministic load for admission tests (KOS-KIT-RETENTION-DETERMINISTIC-QA-061 plan).
# Above zero so the --load-limit 0.0001 refusal test still refuses; below every admit ratio.
QUIET_TEST_LOAD = 0.5
REAL_COLLECT_RESOURCE_SAMPLE = kr.collect_resource_sample


def load_injected_sampler(load1: float, load5: float, load15: float | None = None):
    """Wrap the real sampler, replacing only the load averages (disk readings stay real)."""
    real = REAL_COLLECT_RESOURCE_SAMPLE

    def sampler(root: str, avail0: int | None = None) -> dict:
        sample = dict(real(root, avail0))
        sample["load1"] = float(load1)
        sample["load5"] = float(load5)
        sample["load15"] = float(load5 if load15 is None else load15)
        return sample

    return sampler


class RetentionTestBase(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory(prefix="kos-ret013-")
        self.addCleanup(self._tmp.cleanup)
        self.world = World(self._tmp.name)
        # Test-process-only seam: no production flag, env var or threshold changes.
        self.inject_load(QUIET_TEST_LOAD, QUIET_TEST_LOAD)

    def inject_load(self, load1: float, load5: float, load15: float | None = None):
        """Patch kr.collect_resource_sample for this test with fixed load averages."""
        patcher = mock.patch.object(
            kr, "collect_resource_sample", side_effect=load_injected_sampler(load1, load5, load15)
        )
        patched = patcher.start()
        self.addCleanup(patcher.stop)
        return patched

    def run_cli(self, argv: list[str]) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = kr.main(argv)
        return code, out.getvalue(), err.getvalue()

    def plan(self, *extra: str, **kwargs: str) -> tuple[int, dict]:
        load_limit = kwargs.get("load_limit", "100")
        code, out, err = self.run_cli(["plan"] + self.world.argv(*extra, load_limit=load_limit))
        self.assertEqual(err, "")
        return code, json.loads(out)

    def row(self, plan: dict, task: str) -> dict:
        return next(item for item in plan["rows"] if item["task"] == task)


class TestStateGate(RetentionTestBase):
    def test_missing_current_is_legacy_unknown(self) -> None:
        """r3 §C1.2 step 1/5: a task without CURRENT.json stays blocked (LEGACY_UNKNOWN_STATE)."""
        task = self.world.task("T-LEGACY")
        self.world.report(task, "code-r1.md", "DONE\n")
        code, plan = self.plan()
        self.assertEqual(code, kr.EXIT_BLOCKED)
        row = self.row(plan, "T-LEGACY")
        self.assertEqual(row["disposition"], "blocked")
        self.assertIn("LEGACY_UNKNOWN_STATE", row["reasons"])
        self.assertEqual(row["state_status"], "unknown")

    def test_malformed_current_is_unknown_state(self) -> None:
        """r3 §C1.2 step 1/4: malformed JSON and unrecognised states fail closed."""
        broken = self.world.task("T-BROKEN")
        (broken / "CURRENT.json").write_text("{not json", encoding="utf-8")
        weird = self.world.task("T-WEIRD")
        (weird / "CURRENT.json").write_text(json.dumps({"state": "FROBNICATED"}), encoding="utf-8")
        code, plan = self.plan()
        self.assertEqual(code, kr.EXIT_BLOCKED)
        self.assertIn("UNKNOWN_TASK_STATE", self.row(plan, "T-BROKEN")["reasons"])
        self.assertIn("UNKNOWN_TASK_STATE", self.row(plan, "T-WEIRD")["reasons"])

    def test_non_terminal_state_is_retained_not_candidate(self) -> None:
        """r3 §C1.2 step 2: non-terminal states retain with NON_TERMINAL_STATE."""
        for name, state in (("T-CLAIMED", "CLAIMED"), ("T-AWAITING", "AWAITING_REVIEW")):
            task = self.world.task(name)
            (task / "CURRENT.json").write_text(json.dumps({"state": state}), encoding="utf-8")
        code, plan = self.plan()
        self.assertEqual(code, kr.EXIT_BLOCKED)
        for name in ("T-CLAIMED", "T-AWAITING"):
            self.assertIn("NON_TERMINAL_STATE", self.row(plan, name)["reasons"])

    def test_terminal_binding_states(self) -> None:
        """r3 §C1.2 step 3: bound / no binding / hash mismatch are distinguishable."""
        bound, sha = self.world.terminal_task("T-BOUND")
        missing = self.world.task("T-NOBIND")
        self.world.current(missing, "DONE", None, None)
        mismatch = self.world.task("T-MISMATCH")
        self.world.report(mismatch, "code-r1.md", "PASS\n")
        self.world.current(mismatch, "COMPLETED", "code-r1.md", "0" * 64)
        code, plan = self.plan()
        bound_row = self.row(plan, "T-BOUND")
        self.assertEqual(bound_row["disposition"], "retain")
        self.assertEqual(bound_row["report_binding"]["status"], "bound")
        self.assertIn("NO_VALID_REPORT_BINDING", self.row(plan, "T-NOBIND")["reasons"])
        self.assertIn("REPORT_BINDING_HASH_MISMATCH", self.row(plan, "T-MISMATCH")["reasons"])


class TestReceipts(RetentionTestBase):
    def test_ack_drift_blocks_and_freezes(self) -> None:
        """r3 §C3: a stored hash that differs from disk blocks the task (ACK_HASH_DRIFT)."""
        self.world.terminal_task("T-DRIFT")
        self.world.write_ledger({"T-DRIFT/reports/code-r1.md": {"sha256": "a" * 64, "acked_at": "t"}})
        code, plan = self.plan()
        row = self.row(plan, "T-DRIFT")
        self.assertEqual(code, kr.EXIT_BLOCKED)
        self.assertIn("ACK_HASH_DRIFT", row["reasons"])
        self.assertEqual(row["receipt"]["drift"][0]["acked_sha256"], "a" * 64)

    def test_unacked_report_is_receipt_pending(self) -> None:
        """r3 §C3: an unacked report is not disposable (UNACKED_RECEIPT)."""
        task = self.world.task("T-UNACKED")
        sha = self.world.report(task, "code-r1.md", "DONE\n")
        self.world.current(task, "COMPLETED", "code-r1.md", sha)
        code, plan = self.plan()
        self.assertIn("UNACKED_RECEIPT", self.row(plan, "T-UNACKED")["reasons"])

    def test_orphan_ack_entry_is_warning_only(self) -> None:
        """r3 §C3: a ledger key whose file is gone is ORPHAN_ACK_ENTRY, never drift."""
        _, sha = self.world.terminal_task("T-ORPHAN")
        self.world.write_ledger(
            {
                "T-ORPHAN/reports/code-r1.md": {"sha256": sha, "acked_at": "t"},
                "T-GONE/reports/x.md": {"sha256": "b" * 64, "acked_at": "t"},
            }
        )
        code, plan = self.plan()
        self.assertEqual(self.row(plan, "T-ORPHAN")["disposition"], "retain")
        self.assertEqual([w["code"] for w in plan["warnings"]], ["ORPHAN_ACK_ENTRY"])

    def test_unreadable_ledger_is_global_blocker(self) -> None:
        """r3 §4 / design 009 §3.1: an unreadable receipt ledger is UNKNOWN_REFERENCE, exit 2."""
        self.world.task("T-ANY")
        missing = self.world.ledger.parent / "absent.json"
        code, _, err = self.run_cli(
            [
                "plan",
                "--root",
                str(self.world.root),
                "--sample-interval",
                "0",
                "--ledger",
                str(missing),
                "--max-age-hours",
                "0",
                "--load-limit",
                "100",
            ]
        )
        self.assertEqual(code, kr.EXIT_BLOCKED)
        self.assertIn("UNKNOWN_REFERENCE", err)

    def test_malformed_ledger_is_global_blocker(self) -> None:
        """r3 §4: a malformed receipt ledger fails closed, never as "no receipts"."""
        self.world.task("T-ANY")
        self.world.ledger.write_text("[]", encoding="utf-8")
        code, _, err = self.run_cli(["plan"] + self.world.argv())
        self.assertEqual(code, kr.EXIT_BLOCKED)
        self.assertIn("UNKNOWN_REFERENCE", err)


class TestSnapshotsAndScratch(RetentionTestBase):
    def test_nested_snapshot_is_frozen_and_not_traversed(self) -> None:
        """r3 §C4: snapshot trees retain with SNAPSHOT_FROZEN_C4 and are never hashed."""
        task, _ = self.world.terminal_task("T-SNAP")
        snapshot = task / "instructions" / "snapshot"
        snapshot.mkdir(parents=True)
        (snapshot / "payload.md").write_text("frozen\n", encoding="utf-8")
        code, plan = self.plan()
        row = self.row(plan, "T-SNAP")
        self.assertEqual(row["disposition"], "retain")
        self.assertIn("SNAPSHOT_FROZEN_C4", row["reasons"])
        self.assertNotIn("instructions/snapshot/payload.md", json.dumps(plan["rows"]))
        self.assertEqual(plan["deferred"][0]["category"], "NESTED_SNAPSHOT_C4")

    def test_explain_snapshot_reports_c4(self) -> None:
        """design 009 §3.7: explain of a nested snapshot answers SNAPSHOT_FROZEN_C4 without hashing."""
        task = self.world.task("T-EXPLAIN")
        snapshot = task / "instructions" / "snapshot"
        snapshot.mkdir(parents=True)
        payload = snapshot / "payload.md"
        payload.write_text("frozen\n", encoding="utf-8")
        code, out, err = self.run_cli(["explain", "--path", str(payload)] + self.world.argv())
        self.assertEqual(code, kr.EXIT_OK)
        self.assertEqual(err, "")
        self.assertEqual(json.loads(out)["reasons"], ["SNAPSHOT_FROZEN_C4"])

    def test_scratch_without_rebuild_proof_is_blocked(self) -> None:
        """r3 §C5 gate 5: no rebuild command means SCRATCH_NOT_REPRODUCIBLE, never a candidate."""
        task, _ = self.world.terminal_task("T-SCRATCH")
        scratch = task / "scratch"
        scratch.mkdir()
        (scratch / "leftover.log").write_text("build log\n", encoding="utf-8")
        code, plan = self.plan()
        row = self.row(plan, "T-SCRATCH")
        self.assertEqual(row["disposition"], "blocked")
        self.assertIn("SCRATCH_NOT_REPRODUCIBLE", row["reasons"])

    def test_scratch_referenced_by_another_task_blocks(self) -> None:
        """r3 §C5 gate 4: a scratch file cited by another task is SCRATCH_REFERENCED."""
        task, _ = self.world.terminal_task("T-SCRREF")
        scratch = task / "scratch"
        scratch.mkdir()
        (scratch / "leftover.log").write_text("log\n", encoding="utf-8")
        citer = self.world.task("T-CITER")
        self.world.report(citer, "code-r1.md", "See T-SCRREF/scratch/leftover.log for the log.\n")
        code, plan = self.plan()
        self.assertIn("SCRATCH_REFERENCED", self.row(plan, "T-SCRREF")["reasons"])

    def test_symlink_is_recorded_but_never_followed(self) -> None:
        """r3 §3.4 guard 1: a symlink target is never hashed through."""
        task, _ = self.world.terminal_task("T-LINK")
        outside = Path(self._tmp.name) / "outside.txt"
        outside.write_text("secret\n", encoding="utf-8")
        (task / "scratch").mkdir(exist_ok=True)
        os.symlink(outside, task / "scratch" / "link.txt")
        code, plan = self.plan()
        row = self.row(plan, "T-LINK")
        self.assertEqual(row["disposition"], "blocked")
        self.assertIn("SCRATCH_NOT_REPRODUCIBLE", row["reasons"])

    def test_deferred_build_tree_is_recorded_not_hashed(self) -> None:
        """design 009 §3.3 T2: build-output trees are deferred once and never hashed."""
        task, _ = self.world.terminal_task("T-BUILD")
        build = task / "scratch" / "DerivedData-abc"
        build.mkdir(parents=True)
        (build / "object.o").write_bytes(b"x" * 2048)
        code, plan = self.plan("--payload-stats", "size")
        deferred = [entry for entry in plan["deferred"] if entry["task"] == "T-BUILD"]
        self.assertEqual(deferred[0]["category"], "DEFERRED_PREFLIGHT_SCOPE")
        self.assertEqual(deferred[0]["bytes"], 2048)
        self.assertNotIn("DerivedData-abc/object.o", json.dumps(plan["rows"]))

    def test_fast_scan_reports_payload_trees_unmeasured(self) -> None:
        """design 009 §3.3: the default scan names payload trees without walking them."""
        task, _ = self.world.terminal_task("T-FAST")
        build = task / "scratch" / "DerivedData-abc"
        build.mkdir(parents=True)
        (build / "object.o").write_bytes(b"x" * 2048)
        code, plan = self.plan()
        self.assertEqual(plan["scan"]["payload_stats"], "none")
        self.assertEqual(plan["scan"]["deferred_bytes"], 0)  # payload bytes are not measured
        deferred = [entry for entry in plan["deferred"] if entry["task"] == "T-FAST"]
        self.assertEqual(deferred[0]["rel"], "scratch/DerivedData-abc")
        self.assertIsNone(deferred[0]["bytes"])
        self.assertFalse(deferred[0]["measured"])


class TestArchiveCandidate(RetentionTestBase):
    def test_supersession_makes_archive_candidate(self) -> None:
        """r3 §C2: only an explicit successor record makes a report superseded."""
        task = self.world.task("T-SUPERSEDE")
        sha1 = self.world.report(task, "publish-r1.md", "old\n")
        sha2 = self.world.report(
            task, "publish-r2.md", "This replaces publish-r1.md; supersede the earlier revision.\n"
        )
        self.world.current(task, "COMPLETED", "publish-r2.md", sha2)
        self.world.write_ledger(
            {
                "T-SUPERSEDE/reports/publish-r1.md": {"sha256": sha1, "acked_at": "t"},
                "T-SUPERSEDE/reports/publish-r2.md": {"sha256": sha2, "acked_at": "t"},
            }
        )
        code, plan = self.plan()
        row = self.row(plan, "T-SUPERSEDE")
        self.assertEqual(row["disposition"], "archive-candidate")
        self.assertEqual(row["superseded"], ["reports/publish-r1.md"])

    def test_plain_second_report_is_not_supersession(self) -> None:
        """r3 §C2: a later report alone is not supersession (no explicit replacement text)."""
        task = self.world.task("T-NOSUPER")
        sha1 = self.world.report(task, "code-r1.md", "first\n")
        sha2 = self.world.report(task, "code-r2.md", "second report, unrelated content\n")
        self.world.current(task, "COMPLETED", "code-r2.md", sha2)
        self.world.write_ledger(
            {
                "T-NOSUPER/reports/code-r1.md": {"sha256": sha1, "acked_at": "t"},
                "T-NOSUPER/reports/code-r2.md": {"sha256": sha2, "acked_at": "t"},
            }
        )
        code, plan = self.plan()
        self.assertEqual(self.row(plan, "T-NOSUPER")["disposition"], "retain")


class TestWorktrees(RetentionTestBase):
    def test_unresolved_worktree_blocks_the_plan(self) -> None:
        """r3 §C1.3 step 2/4: a worktree basename with no task match is UNRESOLVED_WORKTREE."""
        repo = Path(self._tmp.name) / "repo"
        repo.mkdir()
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        env.update(
            {
                "GIT_CONFIG_NOSYSTEM": "1",
                "GIT_AUTHOR_NAME": "t",
                "GIT_AUTHOR_EMAIL": "t@example.invalid",
                "GIT_COMMITTER_NAME": "t",
                "GIT_COMMITTER_EMAIL": "t@example.invalid",
            }
        )

        def git(*args: str) -> None:
            subprocess.run(
                ["git", "-C", str(repo), *args], check=True, capture_output=True, text=True, env=env
            )

        git("init", "-q")
        (repo / "seed.txt").write_text("seed\n", encoding="utf-8")
        git("add", "seed.txt")
        git("-c", "commit.gpgsign=false", "commit", "-q", "-m", "seed")
        git("worktree", "add", str(Path(self._tmp.name) / "orphan-worktree"), "-b", "topic")
        self.world.task("T-PRESENT")
        code, plan = self.plan("--git-dir", str(repo))
        self.assertEqual(code, kr.EXIT_BLOCKED)
        self.assertEqual(plan["status"], "blocked")
        self.assertTrue(any(b["code"] == "UNRESOLVED_WORKTREE" for b in plan["blockers"]))

    def test_mapped_worktree_protects_its_task(self) -> None:
        """r3 §C1.3 step 3: a mapped worktree retains its task whatever CURRENT.json says."""
        worktree_map = kr.WorktreeMap([])
        worktree_map.entries = [
            {"path": "/tmp/T-MAPPED-abcdef", "git_dir": "/repo", "basename": "T-MAPPED-abcdef"}
        ]
        worktree_map.map_to_tasks(["T-MAPPED"])
        self.assertEqual(worktree_map.entries[0]["mapping"], "T-MAPPED")
        self.assertEqual(worktree_map.blockers, [])

    def test_longest_prefix_candidate_wins(self) -> None:
        """r3 §C1.3 step 2: several prefix candidates resolve to the longest task id."""
        worktree_map = kr.WorktreeMap([])
        worktree_map.entries = [
            {"path": "/tmp/shared-a-xyz", "git_dir": "/repo", "basename": "shared-a-xyz"}
        ]
        worktree_map.map_to_tasks(["SHARED", "SHARED-A"])
        self.assertEqual(worktree_map.entries[0]["mapping"], "SHARED-A")
        self.assertEqual(worktree_map.blockers, [])


class TestResourceGate(RetentionTestBase):
    def test_unsafe_disk_gate_makes_the_run_a_noop(self) -> None:
        """design 009 §3.1: avail below need_avail is a no-op with exit 2, nothing written."""
        self.world.task("T-OK")
        code, out, err = self.run_cli(
            ["plan", "--min-free-bytes", str(10**18)] + self.world.argv()
        )
        payload = json.loads(out)
        self.assertEqual(err, "")
        self.assertEqual(code, kr.EXIT_BLOCKED)
        self.assertEqual(payload["status"], "noop")
        self.assertIn("RESOURCE_GATE_DISK", payload["resource_gate"]["reasons"])
        # Stage 0 runs before the scan: a refused gate pays for no walk at all.
        self.assertEqual(payload["rows"], [])
        self.assertTrue(payload["scan"]["gate_short_circuit"])

    def test_load_limit_is_enforced_from_the_cli_value(self) -> None:
        """design 009 §3.1: load1 above --load-limit x cpu_count stops the run."""
        self.world.task("T-OK")
        code, out, _ = self.run_cli(
            ["plan", "--load-limit", "0.0001"] + self.world.argv(load_limit="0.0001")
        )
        payload = json.loads(out)
        self.assertEqual(code, kr.EXIT_BLOCKED)
        self.assertEqual(payload["status"], "noop")
        self.assertIn("RESOURCE_GATE_LOAD", payload["resource_gate"]["reasons"])

    def assert_load_refused(self, payload: dict, code: int) -> None:
        self.assertEqual(code, kr.EXIT_BLOCKED)
        self.assertEqual(payload["status"], "noop")
        self.assertEqual(payload["rows"], [])
        self.assertIn("RESOURCE_GATE_LOAD", payload["resource_gate"]["reasons"])
        self.assertTrue(payload["scan"]["gate_short_circuit"])

    def test_injected_high_load_refuses_plan_tier_end_to_end(self) -> None:
        """061 plan: high injected load1/load5 makes a plan-tier run a RESOURCE_GATE_LOAD no-op."""
        self.world.terminal_task("T-LOAD")
        self.inject_load(40.0, 40.0)
        code, out, err = self.run_cli(["plan"] + self.world.argv())
        self.assertEqual(err, "")
        payload = json.loads(out)
        self.assertEqual(payload["resource_gate"]["tier"], "plan")
        self.assert_load_refused(payload, code)
        self.assertTrue(all(s["load5"] == 40.0 for s in payload["resource_gate"]["samples"]))

    def test_injected_high_load5_only_refuses_plan_tier_end_to_end(self) -> None:
        """061 plan: load5 alone above the plan-tier admit ratio still refuses (load1 quiet)."""
        self.world.terminal_task("T-LOAD5")
        cpus = os.cpu_count() or 1
        self.inject_load(QUIET_TEST_LOAD, 4.0 * cpus)
        code, out, err = self.run_cli(["plan"] + self.world.argv())
        payload = json.loads(out)
        self.assert_load_refused(payload, code)

    def test_quiet_injection_keeps_real_disk_readings_and_is_scoped_to_the_test(self) -> None:
        """061 plan: the seam replaces only load averages; the real sampler stays reachable."""
        sample = kr.collect_resource_sample(str(self.world.root))
        real = REAL_COLLECT_RESOURCE_SAMPLE(str(self.world.root))
        self.assertEqual(sample["load1"], QUIET_TEST_LOAD)
        self.assertEqual(sample["load5"], QUIET_TEST_LOAD)
        self.assertGreater(QUIET_TEST_LOAD, 0.0)
        for key in ("avail_bytes", "total_bytes", "capacity_pct", "ncpu"):
            self.assertEqual(sample[key], real[key])
        self.assertIsNot(kr.collect_resource_sample, REAL_COLLECT_RESOURCE_SAMPLE)


class TestPlanOutput(RetentionTestBase):
    def test_plan_hash_is_reproducible_for_an_unchanged_root(self) -> None:
        """design 009 §3.6: the plan hash is stable across runs on an unchanged root."""
        self.world.terminal_task("T-STABLE")
        first = self.plan()[1]["plan_hash"]
        second = self.plan()[1]["plan_hash"]
        self.assertEqual(first, second)

    def test_plan_out_is_never_overwritten(self) -> None:
        """kit convention / design 009 §3.6: the plan file is published no-replace."""
        self.world.task("T-OUT")
        out_path = Path(self._tmp.name) / "plan.json"
        out_path.write_text("sentinel\n", encoding="utf-8")
        code, _, err = self.run_cli(["plan", "--out", str(out_path)] + self.world.argv())
        self.assertEqual(code, kr.EXIT_BLOCKED)
        self.assertIn("already exists", err)
        self.assertEqual(out_path.read_text(encoding="utf-8"), "sentinel\n")

    def test_plan_out_write_and_verify_detects_drift(self) -> None:
        """r3 §3.1 commands 1-2: a written plan verifies OK and detects drift afterwards."""
        task, sha = self.world.terminal_task("T-VERIFY")
        out_path = Path(self._tmp.name) / "plan.json"
        code, _, err = self.run_cli(["plan", "--out", str(out_path)] + self.world.argv())
        self.assertEqual(code, kr.EXIT_OK)
        self.assertEqual(err, "")
        code, out, _ = self.run_cli(["verify-plan", "--plan", str(out_path)] + self.world.argv())
        self.assertEqual(code, kr.EXIT_OK)
        self.assertEqual(json.loads(out)["status"], "ok")
        (task / "reports" / "code-r1.md").write_text("DONE but changed\n", encoding="utf-8")
        code, out, _ = self.run_cli(["verify-plan", "--plan", str(out_path)] + self.world.argv())
        self.assertEqual(code, kr.EXIT_BLOCKED)
        self.assertEqual(json.loads(out)["status"], "drift")

    def test_verify_plan_rejects_a_tampered_plan(self) -> None:
        """r3 §3.1 command 2: a plan whose own hash no longer matches is refused."""
        self.world.terminal_task("T-TAMPER")
        out_path = Path(self._tmp.name) / "plan.json"
        self.run_cli(["plan", "--out", str(out_path)] + self.world.argv())
        payload = json.loads(out_path.read_text(encoding="utf-8"))
        payload["rows"][0]["disposition"] = "archive-candidate"
        out_path.write_text(json.dumps(payload), encoding="utf-8")
        code, _, err = self.run_cli(["verify-plan", "--plan", str(out_path)] + self.world.argv())
        self.assertEqual(code, kr.EXIT_BLOCKED)
        self.assertIn("PLAN_HASH_MISMATCH", err)

    def test_hash_cache_reuses_identity_matches(self) -> None:
        """design 009 §3.4: the cache hits only on an exact identity tuple."""
        self.world.terminal_task("T-CACHE")
        cache = Path(self._tmp.name) / "hashcache.jsonl"
        _, first = self.plan("--cache", str(cache))
        self.assertEqual(first["scan"]["hash_cache_misses"], 2)
        _, second = self.plan("--cache", str(cache))
        self.assertEqual(second["scan"]["hash_cache_hits"], 2)
        self.assertEqual(second["scan"]["hash_cache_misses"], 0)


class TestRefusalsAndUsage(RetentionTestBase):
    def test_apply_and_rollback_are_refused(self) -> None:
        """r3 §3.1 commands 6-7: mutation is never authorized by this policy."""
        cases = (("apply", "APPLY_NOT_AUTHORIZED"), ("rollback", "ROLLBACK_NOT_AUTHORIZED"))
        for mode, reason in cases:
            exit_code, out, _ = self.run_cli([mode])
            self.assertEqual(exit_code, kr.EXIT_BLOCKED)
            self.assertEqual(json.loads(out)["reason"], reason)

    def test_missing_root_is_usage_error(self) -> None:
        """r3 §3.2: invalid arguments are exit 64."""
        code, _, _ = self.run_cli(["plan"])
        self.assertEqual(code, kr.EXIT_USAGE)

    def test_negative_gate_options_are_usage_error(self) -> None:
        """r3 §3.2: a nonsensical gate option is refused before any scan."""
        code, _, err = self.run_cli(["plan", *self.world.argv(), "--load-limit", "0"])
        self.assertEqual(code, kr.EXIT_USAGE)
        self.assertIn("load limit", err)

    def test_non_positive_batch_is_usage_error(self) -> None:
        """r3 §3.2: batch/entry budgets must be positive."""
        for flag in ("--max-batch", "--max-entries"):
            code, _, _ = self.run_cli(["plan", *self.world.argv(), flag, "0"])
            self.assertEqual(code, kr.EXIT_USAGE)


class TestBoardProtection(RetentionTestBase):
    def test_board_row_protects_a_task(self) -> None:
        """r3 §C1.1: a task named on the board is retained regardless of its state."""
        self.world.terminal_task("T-BOARDED")
        board = Path(self._tmp.name) / "BOARD.md"
        board.write_text("| Ivy | 工作中 | T-BOARDED | 2026-12-21 |\n", encoding="utf-8")
        code, plan = self.plan("--board-file", str(board))
        row = self.row(plan, "T-BOARDED")
        self.assertTrue(row["board_protected"])
        self.assertIn("BOARD_PROTECTED", row["reasons"])

    def test_unreadable_board_is_a_blocker(self) -> None:
        """r3 §C1.1: an unreadable board cannot be treated as an empty board."""
        self.world.task("T-ANY")
        code, _, err = self.run_cli(
            ["plan", "--board-file", str(Path(self._tmp.name) / "absent-board.md")] + self.world.argv()
        )
        self.assertEqual(code, kr.EXIT_BLOCKED)
        self.assertIn("BOARD_PROTECTED", err)


class TestAdaptivePerCoreGates(RetentionTestBase):
    @staticmethod
    def _sample(
        load1: float,
        load5: float = 1.0,
        ncpu: int = 8,
        avail_gb: float = 16.0,
        avail0_gb: float = 16.0,
        capacity_pct: float = 80.0,
    ) -> dict[str, object]:
        avail = int(avail_gb * 1024**3)
        avail0 = int(avail0_gb * 1024**3)
        drop_pct = round(100.0 * (avail0 - avail) / avail0, 3) if avail0 > 0 else 0.0
        return {
            "timestamp": "2026-12-21T17:45:00+08:00",
            "load1": load1,
            "load5": load5,
            "load15": load5,
            "ncpu": ncpu,
            "avail_bytes": avail,
            "total_bytes": int(460 * 1024**3),
            "capacity_pct": capacity_pct,
            "avail0_bytes": avail0,
            "avail_drop_pct": drop_pct,
        }

    def _write_auth(self, expires_at: str = "2099-01-01T00:00:00+00:00", omit: str | None = None) -> str:
        payload: dict[str, object] = {
            "transaction_id": "pilot-qa010-r1",
            "plan_hash": "abc123",
            "paths": {"source": "/tmp/s", "quarantine": "/tmp/q", "restore": "/tmp/r", "journal": "/tmp/j"},
            "action_class": "quarantine-move",
            "expires_at": expires_at,
        }
        if omit:
            payload.pop(omit, None)
        path = Path(self._tmp.name) / f"auth-{omit or 'valid'}-{expires_at[:4]}.json"
        path.write_text(json.dumps(payload), encoding="utf-8")
        return str(path)

    def test_tier_matrix_defaults_and_consecutive_samples(self) -> None:
        self.assertEqual(kr.GATE_TIERS["preflight"]["consecutive_samples"], 1)
        self.assertEqual(kr.GATE_TIERS["plan"]["consecutive_samples"], 2)
        self.assertEqual(kr.GATE_TIERS["verify"]["consecutive_samples"], 2)
        self.assertEqual(kr.GATE_TIERS["mutate"]["consecutive_samples"], 3)

        # Insufficient samples fail closed.
        res = kr.evaluate_adaptive_gate(
            samples=[self._sample(load1=2.0)],
            tier="plan",
            need_avail_bytes=2 * 1024**3,
            admit_load1_ratio=1.0,
            stop_load1_ratio=1.25,
            admit_load5_ratio=1.0,
            max_avail_drop_pct=10.0,
        )
        self.assertEqual(res["decision"], "blocked")
        self.assertIn("RESOURCE_GATE_SAMPLES_INSUFFICIENT", res["reasons"])

        # Two passing samples admit T2; one bad sample in pair blocks T2.
        ok = kr.evaluate_adaptive_gate(
            samples=[self._sample(load1=6.0, load5=6.0), self._sample(load1=7.5, load5=7.0)],
            tier="plan",
            need_avail_bytes=2 * 1024**3,
            admit_load1_ratio=1.0,
            stop_load1_ratio=1.25,
            admit_load5_ratio=1.0,
            max_avail_drop_pct=10.0,
        )
        self.assertEqual(ok["decision"], "admitted")
        self.assertEqual(ok["hysteresis_state"], "admit")

        bad = kr.evaluate_adaptive_gate(
            samples=[self._sample(load1=6.0, load5=6.0), self._sample(load1=9.0, load5=6.0)],
            tier="plan",
            need_avail_bytes=2 * 1024**3,
            admit_load1_ratio=1.0,
            stop_load1_ratio=1.25,
            admit_load5_ratio=1.0,
            max_avail_drop_pct=10.0,
        )
        self.assertEqual(bad["decision"], "blocked")
        self.assertEqual(bad["hysteresis_state"], "hysteresis_hold")
        self.assertIn("RESOURCE_GATE_LOAD", bad["reasons"])

    def test_hysteresis_mid_run_stop_and_spike_abort(self) -> None:
        # Single mid-run sample above stop does not abort.
        single_over = kr.evaluate_adaptive_gate(
            samples=[self._sample(load1=11.0), self._sample(load1=6.0)],
            tier="plan",
            need_avail_bytes=2 * 1024**3,
            admit_load1_ratio=1.0,
            stop_load1_ratio=1.25,
            admit_load5_ratio=1.0,
            max_avail_drop_pct=10.0,
            mid_run=True,
        )
        self.assertEqual(single_over["decision"], "admitted")

        # Two consecutive mid-run samples above stop abort.
        two_over = kr.evaluate_adaptive_gate(
            samples=[self._sample(load1=11.0), self._sample(load1=11.5)],
            tier="plan",
            need_avail_bytes=2 * 1024**3,
            admit_load1_ratio=1.0,
            stop_load1_ratio=1.25,
            admit_load5_ratio=1.0,
            max_avail_drop_pct=10.0,
            mid_run=True,
        )
        self.assertEqual(two_over["decision"], "blocked")
        self.assertEqual(two_over["hysteresis_state"], "abort_stop")
        self.assertIn("RESOURCE_GATE_LOAD_STOP", two_over["reasons"])

        # Single extreme spike > 1.5x stop aborts immediately.
        spike = kr.evaluate_adaptive_gate(
            samples=[self._sample(load1=16.0), self._sample(load1=4.0)],
            tier="plan",
            need_avail_bytes=2 * 1024**3,
            admit_load1_ratio=1.0,
            stop_load1_ratio=1.25,
            admit_load5_ratio=1.0,
            max_avail_drop_pct=10.0,
            mid_run=True,
        )
        self.assertEqual(spike["decision"], "blocked")
        self.assertIn("RESOURCE_GATE_LOAD_STOP", spike["reasons"])

    def test_disk_drop_stop_and_headroom_caution(self) -> None:
        drop = kr.evaluate_adaptive_gate(
            samples=[self._sample(load1=3.0, avail_gb=14.0, avail0_gb=16.0, capacity_pct=97.2),
                     self._sample(load1=3.0, avail_gb=14.0, avail0_gb=16.0, capacity_pct=97.2)],
            tier="plan",
            need_avail_bytes=2 * 1024**3,
            admit_load1_ratio=1.0,
            stop_load1_ratio=1.25,
            admit_load5_ratio=1.0,
            max_avail_drop_pct=10.0,
        )
        self.assertEqual(drop["decision"], "blocked")
        self.assertIn("RESOURCE_GATE_DISK_DROP", drop["reasons"])
        self.assertIn("DISK_HEADROOM_CAUTION", drop["cautions"])

        # T4 stops whenever avail < 4 GiB even if drop_pct == 0.
        t4_low = kr.evaluate_adaptive_gate(
            samples=[self._sample(load1=3.0, avail_gb=3.5, avail0_gb=3.5)] * 3,
            tier="mutate",
            need_avail_bytes=8 * 1024**3,
            admit_load1_ratio=0.75,
            stop_load1_ratio=0.90,
            admit_load5_ratio=0.75,
            max_avail_drop_pct=5.0,
            absolute_stop_free_bytes=4 * 1024**3,
            human_auth_path=self._write_auth(),
        )
        self.assertEqual(t4_low["decision"], "blocked")
        self.assertIn("RESOURCE_GATE_DISK_DROP", t4_low["reasons"])

    def test_t4_requires_explicit_unexpired_human_auth_and_apply_stays_refused(self) -> None:
        samples = [self._sample(load1=3.0, load5=3.0, avail_gb=16.0, avail0_gb=16.0)] * 3
        # Missing auth
        missing = kr.evaluate_adaptive_gate(
            samples=samples, tier="mutate", need_avail_bytes=8 * 1024**3,
            admit_load1_ratio=0.75, stop_load1_ratio=0.90, admit_load5_ratio=0.75,
            max_avail_drop_pct=5.0, absolute_stop_free_bytes=4 * 1024**3, human_auth_path=None,
        )
        self.assertEqual(missing["decision"], "blocked")
        self.assertIn("HUMAN_AUTH_REQUIRED", missing["reasons"])

        # Expired auth
        expired = kr.evaluate_adaptive_gate(
            samples=samples, tier="mutate", need_avail_bytes=8 * 1024**3,
            admit_load1_ratio=0.75, stop_load1_ratio=0.90, admit_load5_ratio=0.75,
            max_avail_drop_pct=5.0, absolute_stop_free_bytes=4 * 1024**3,
            human_auth_path=self._write_auth(expires_at="2020-01-01T00:00:00+00:00"),
        )
        self.assertEqual(expired["decision"], "blocked")
        self.assertIn("HUMAN_AUTH_EXPIRED", expired["reasons"])

        # Missing required field
        incomplete = kr.evaluate_adaptive_gate(
            samples=samples, tier="mutate", need_avail_bytes=8 * 1024**3,
            admit_load1_ratio=0.75, stop_load1_ratio=0.90, admit_load5_ratio=0.75,
            max_avail_drop_pct=5.0, absolute_stop_free_bytes=4 * 1024**3,
            human_auth_path=self._write_auth(omit="plan_hash"),
        )
        self.assertEqual(incomplete["decision"], "blocked")
        self.assertIn("HUMAN_AUTH_REQUIRED", incomplete["reasons"])

        # Valid auth + 3 good samples admits the gate check itself
        admitted = kr.evaluate_adaptive_gate(
            samples=samples, tier="mutate", need_avail_bytes=8 * 1024**3,
            admit_load1_ratio=0.75, stop_load1_ratio=0.90, admit_load5_ratio=0.75,
            max_avail_drop_pct=5.0, absolute_stop_free_bytes=4 * 1024**3,
            human_auth_path=self._write_auth(),
        )
        self.assertEqual(admitted["decision"], "admitted")

        # apply / rollback remain unconditionally refused (fail-closed)
        for mode, reason in (("apply", "APPLY_NOT_AUTHORIZED"), ("rollback", "ROLLBACK_NOT_AUTHORIZED")):
            code, out, _ = self.run_cli([mode])
            self.assertEqual(code, kr.EXIT_BLOCKED)
            self.assertEqual(json.loads(out)["reason"], reason)

    def test_cli_tier_flag_and_negative_sample_interval(self) -> None:
        self.world.terminal_task("T-TIER")
        code, out, _ = self.run_cli(["plan", "--tier", "preflight"] + self.world.argv())
        self.assertEqual(code, kr.EXIT_OK)
        gate = json.loads(out)["resource_gate"]
        self.assertEqual(gate["tier"], "preflight")
        self.assertEqual(gate["tier_code"], "T1")
        self.assertEqual(len(gate["samples"]), 1)

        code_bad, _, err = self.run_cli(["plan", "--root", str(self.world.root), "--sample-interval", "-1"])
        self.assertEqual(code_bad, kr.EXIT_USAGE)
        self.assertIn("sample-interval", err)

        # CLI --tier mutate without --human-auth fails closed
        code_t4, out_t4, _ = self.run_cli(["plan", "--tier", "mutate"] + self.world.argv())
        self.assertEqual(code_t4, kr.EXIT_BLOCKED)
        self.assertIn("HUMAN_AUTH_REQUIRED", json.loads(out_t4)["resource_gate"]["reasons"])


class ResourceSchedulerTests(unittest.TestCase):
    """Focused tests for bounded multicore scheduling controls (KOS-KIT-RESOURCE-SCHEDULER-037)."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.world = World(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def run_cli(self, argv: list[str]) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = kr.main(argv)
        return code, out.getvalue(), err.getvalue()

    @staticmethod
    def _sample(
        load1: float = 4.0,
        load5: float = 4.0,
        ncpu: int = 8,
        avail_gb: float = 16.0,
        drop_pct: float = 0.0,
        capacity_pct: float = 80.0,
        cpu_idle_pct: float | None = 50.0,
        active_kos_tasks: int = 1,
    ) -> dict:
        return {
            "timestamp": "2026-12-21T10:00:00+00:00",
            "load1": load1,
            "load5": load5,
            "load15": load5,
            "ncpu": ncpu,
            "avail_bytes": int(avail_gb * 1024**3),
            "total_bytes": int(100 * 1024**3),
            "capacity_pct": capacity_pct,
            "avail0_bytes": int(16 * 1024**3),
            "avail_drop_pct": drop_pct,
            "cpu_idle_pct": cpu_idle_pct,
            "active_kos_tasks": active_kos_tasks,
        }

    def test_metadata_lighter_than_hash_and_mutate_stricter(self) -> None:
        # load1/N = 1.0, load5/N = 1.0, idle = 25%, active_tasks = 3, avail = 16 GiB:
        # metadata admits; hash pauses (load, idle, active tasks); mutate blocks (no auth + stop load).
        samples = [self._sample(load1=8.0, load5=8.0, ncpu=8, cpu_idle_pct=25.0, active_kos_tasks=3)]

        meta = kr.evaluate_scheduler_gate(samples, work_class="metadata")
        self.assertEqual(meta["decision"], "admitted")

        hashing = kr.evaluate_scheduler_gate(samples, work_class="hash")
        self.assertEqual(hashing["decision"], "pause")
        self.assertIn("RESOURCE_GATE_LOAD", hashing["reasons"])
        self.assertIn("RESOURCE_GATE_CPU_IDLE", hashing["reasons"])
        self.assertIn("RESOURCE_GATE_ACTIVE_TASKS", hashing["reasons"])

        mutate = kr.evaluate_scheduler_gate(samples, work_class="mutate")
        self.assertEqual(mutate["decision"], "blocked")
        self.assertIn("RESOURCE_GATE_LOAD_STOP", mutate["reasons"])
        self.assertIn("HUMAN_AUTH_REQUIRED", mutate["reasons"])

    def test_cpu_idle_low_pauses_and_missing_idle_fails_closed_for_hash(self) -> None:
        low_idle = [self._sample(load1=2.0, load5=2.0, cpu_idle_pct=10.0)]
        meta_low = kr.evaluate_scheduler_gate(low_idle, work_class="metadata")
        self.assertEqual(meta_low["decision"], "pause")
        self.assertIn("RESOURCE_GATE_CPU_IDLE", meta_low["reasons"])

        missing_idle = [self._sample(load1=2.0, load5=2.0, cpu_idle_pct=None)]
        meta_none = kr.evaluate_scheduler_gate(missing_idle, work_class="metadata")
        self.assertEqual(meta_none["decision"], "admitted")
        self.assertIn("CPU_IDLE_UNAVAILABLE", meta_none["cautions"])

        hash_none = kr.evaluate_scheduler_gate(missing_idle, work_class="hash")
        self.assertEqual(hash_none["decision"], "blocked")
        self.assertIn("RESOURCE_GATE_CPU_IDLE_UNKNOWN", hash_none["reasons"])

    def test_load_trend_rising_fails_closed_falling_and_flat_admitted(self) -> None:
        rising = [
            self._sample(load1=2.0, load5=2.0, ncpu=8),  # 0.25
            self._sample(load1=4.8, load5=2.5, ncpu=8),  # 0.60 (+0.35 > 0.25)
        ]
        res_rising = kr.evaluate_scheduler_gate(rising, work_class="metadata")
        self.assertEqual(res_rising["decision"], "blocked")
        self.assertEqual(res_rising["load_trend"]["direction"], "rising")
        self.assertIn("RESOURCE_GATE_LOAD_RISING", res_rising["reasons"])

        falling = [
            self._sample(load1=6.0, load5=5.0, ncpu=8),  # 0.75
            self._sample(load1=3.0, load5=4.0, ncpu=8),  # 0.375
        ]
        res_falling = kr.evaluate_scheduler_gate(falling, work_class="hash")
        self.assertEqual(res_falling["decision"], "admitted")
        self.assertEqual(res_falling["load_trend"]["direction"], "falling")

        flat = [
            self._sample(load1=3.2, load5=3.2, ncpu=8),
            self._sample(load1=3.2, load5=3.2, ncpu=8),
        ]
        res_flat = kr.evaluate_scheduler_gate(flat, work_class="hash")
        self.assertEqual(res_flat["decision"], "admitted")
        self.assertEqual(res_flat["load_trend"]["direction"], "flat")

    def test_active_kos_task_count_limits_and_board_json_parsing(self) -> None:
        board_json = Path(self._tmp.name) / "board.json"
        board_json.write_text(
            json.dumps(
                {
                    "members": {
                        "Lucy": {"state": "busy"},
                        "Cole": {"state": "claimed"},
                        "Iris": {"state": "idle"},
                        "Quinn": {"state": "working"},
                    }
                }
            ),
            encoding="utf-8",
        )
        self.assertEqual(kr.count_active_kos_tasks(str(board_json)), 3)
        self.assertEqual(kr.count_active_kos_tasks(None), 0)

        too_many = [self._sample(load1=2.0, load5=2.0, active_kos_tasks=3)]
        res = kr.evaluate_scheduler_gate(too_many, work_class="hash")
        self.assertEqual(res["decision"], "pause")
        self.assertIn("RESOURCE_GATE_ACTIVE_TASKS", res["reasons"])

    def test_disk_drop_and_low_free_fail_closed(self) -> None:
        dropped = [self._sample(load1=2.0, load5=2.0, avail_gb=12.0, drop_pct=12.0)]
        res_drop = kr.evaluate_scheduler_gate(dropped, work_class="metadata")
        self.assertEqual(res_drop["decision"], "blocked")
        self.assertIn("RESOURCE_GATE_DISK_DROP", res_drop["reasons"])

        low_disk = [self._sample(load1=2.0, load5=2.0, avail_gb=2.0, drop_pct=0.0)]
        res_low = kr.evaluate_scheduler_gate(low_disk, work_class="hash")
        self.assertEqual(res_low["decision"], "blocked")
        self.assertIn("RESOURCE_GATE_DISK", res_low["reasons"])

    def test_batch_scheduler_pauses_resumes_and_applies_cooldown(self) -> None:
        samples = iter(
            [
                self._sample(load1=4.0, load5=4.0, cpu_idle_pct=60.0),  # batch 1 admitted
                self._sample(load1=4.0, load5=4.0, cpu_idle_pct=10.0),  # batch 2 low idle -> pause
                self._sample(load1=3.0, load5=3.0, cpu_idle_pct=60.0),  # batch 2 retry admitted
            ]
        )
        sleeps: list[float] = []
        out = kr.run_scheduled_batches(
            items=["A", "B", "C", "D"],
            batch_size=2,
            process_batch=lambda b: [f"done:{x}" for x in b],
            sample_fn=lambda: next(samples),
            work_class="hash",
            max_pauses=2,
            pause_seconds=5.0,
            batch_pause_seconds=1.5,
            sleep_fn=sleeps.append,
        )
        self.assertEqual(out["status"], "ok")
        self.assertEqual(out["results"], ["done:A", "done:B", "done:C", "done:D"])
        self.assertEqual(out["batches_completed"], 2)
        self.assertEqual(out["pauses_used"], 1)
        self.assertEqual(out["cooldown_sleeps"], 1)
        self.assertEqual(sleeps, [1.5, 5.0])

    def test_batch_scheduler_pause_exhaustion_fails_closed(self) -> None:
        sleeps: list[float] = []
        out = kr.run_scheduled_batches(
            items=["A", "B"],
            batch_size=1,
            process_batch=lambda b: b,
            sample_fn=lambda: self._sample(load1=4.0, load5=4.0, cpu_idle_pct=5.0),
            work_class="hash",
            max_pauses=2,
            pause_seconds=2.0,
            sleep_fn=sleeps.append,
        )
        self.assertEqual(out["status"], "stopped")
        self.assertEqual(out["stopped_reason"], "SCHEDULER_PAUSE_EXHAUSTED")
        self.assertEqual(out["batches_completed"], 0)
        self.assertEqual(out["pauses_used"], 2)
        self.assertEqual(sleeps, [2.0, 2.0])

    def test_batch_scheduler_stops_immediately_on_rising_load_or_disk_drop(self) -> None:
        rising_seq = iter(
            [
                self._sample(load1=2.0, load5=2.0, ncpu=8),
                self._sample(load1=5.0, load5=2.5, ncpu=8),  # +0.375 -> hard stop
            ]
        )
        sleeps: list[float] = []
        out_rising = kr.run_scheduled_batches(
            items=["A", "B"],
            batch_size=1,
            process_batch=lambda b: b,
            sample_fn=lambda: next(rising_seq),
            work_class="metadata",
            max_pauses=3,
            pause_seconds=10.0,
            sleep_fn=sleeps.append,
        )
        self.assertEqual(out_rising["status"], "stopped")
        self.assertEqual(out_rising["stopped_reason"], "RESOURCE_GATE_LOAD_RISING")
        self.assertEqual(out_rising["batches_completed"], 1)
        self.assertEqual(out_rising["pauses_used"], 0)
        self.assertEqual(sleeps, [])

        drop_seq = iter(
            [
                self._sample(load1=2.0, load5=2.0, avail_gb=16.0, drop_pct=0.0),
                self._sample(load1=2.0, load5=2.0, avail_gb=14.0, drop_pct=12.5),
            ]
        )
        out_drop = kr.run_scheduled_batches(
            items=["A", "B"],
            batch_size=1,
            process_batch=lambda b: b,
            sample_fn=lambda: next(drop_seq),
            work_class="metadata",
            max_pauses=3,
            pause_seconds=10.0,
            sleep_fn=sleeps.append,
        )
        self.assertEqual(out_drop["status"], "stopped")
        self.assertEqual(out_drop["stopped_reason"], "RESOURCE_GATE_DISK_DROP")
        self.assertEqual(out_drop["batches_completed"], 1)
        self.assertEqual(out_drop["pauses_used"], 0)

    def test_cli_scheduler_flags_and_apply_rollback_still_refused(self) -> None:
        for flag in ("--max-pauses", "--pause-seconds", "--batch-pause-seconds"):
            code, _, _ = self.run_cli(["plan", "--root", str(self.world.root), flag, "-1"])
            self.assertEqual(code, kr.EXIT_USAGE)

        for mode, reason in (("apply", "APPLY_NOT_AUTHORIZED"), ("rollback", "ROLLBACK_NOT_AUTHORIZED")):
            code, out, _ = self.run_cli([mode])
            self.assertEqual(code, kr.EXIT_BLOCKED)
            self.assertEqual(json.loads(out)["reason"], reason)


if __name__ == "__main__":
    unittest.main()
