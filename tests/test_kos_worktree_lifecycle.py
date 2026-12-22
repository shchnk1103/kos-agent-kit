"""Unit & adversarial regression tests for kos_worktree_lifecycle.py (GUARD-108 / FIX-110)."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import kos_worktree_lifecycle as wl  # noqa: E402


class TestKosWorktreeLifecycle(unittest.TestCase):
    # --- Original GUARD-108 coverage ---

    def test_duplicate_active_worktree_blocked_without_continuation(self):
        prior = wl.WorktreeRecord(
            task_id="TASK-A",
            owning_badge="Ivy",
            branch="feat/a",
            worktree_path="/wt/task-a-1",
            state="active",
            dirty=True,
        )
        decision = wl.check_create_worktree("TASK-A", "/wt/task-a-2", "Ivy", [prior])
        self.assertFalse(decision.allowed)
        self.assertEqual(decision.code, "DUPLICATE_ACTIVE_WORKTREE")
        self.assertIn("/wt/task-a-1", decision.blockers)

    def test_continuation_link_allows_second_worktree_when_explicit_and_valid(self):
        prior = wl.WorktreeRecord(
            task_id="TASK-A",
            owning_badge="Ivy",
            branch="feat/a",
            worktree_path="/wt/task-a-1",
            state="handoff",
            dirty=True,
        )
        cont = wl.ContinuationRecord(
            record_type="continuation",
            task_id="TASK-A",
            prior_worktree_path="/wt/task-a-1",
            new_worktree_path="/wt/task-a-2",
            owning_badge="Ivy",
            reason="resuming after isolated base rebase",
            created_at="2026-12-22T08:00:00Z",
        )
        decision = wl.check_create_worktree("TASK-A", "/wt/task-a-2", "Ivy", [prior], cont)
        self.assertTrue(decision.allowed)
        self.assertEqual(decision.code, "ALLOW_CONTINUATION")

    def test_invalid_continuation_link_fails_closed(self):
        prior = wl.WorktreeRecord(
            task_id="TASK-A",
            owning_badge="Ivy",
            branch="feat/a",
            worktree_path="/wt/task-a-1",
            state="active",
            dirty=False,
        )
        cont = wl.ContinuationRecord(
            record_type="continuation",
            task_id="TASK-A",
            prior_worktree_path="/wt/task-a-1",
            new_worktree_path="/wt/task-a-2",
            owning_badge="Cole",
            reason="",
            created_at="2026-12-22T08:00:00Z",
        )
        decision = wl.check_create_worktree("TASK-A", "/wt/task-a-2", "Ivy", [prior], cont)
        self.assertFalse(decision.allowed)
        self.assertEqual(decision.code, "INVALID_CONTINUATION_LINK")

    def test_abandoned_worktree_never_silently_cleanup_eligible(self):
        rec = wl.AbandonmentRecord(
            record_type="abandonment",
            task_id="TASK-HALF",
            worktree_path="/wt/task-half",
            owning_badge="Cole",
            reason="paused pending PM triage",
            triage_owner="Jack",
            created_at="2026-12-22T08:00:00Z",
            cleanup_eligible=True,
        )
        errors = rec.validate()
        self.assertTrue(any("cleanup_eligible" in e for e in errors))

        wt = wl.WorktreeRecord(
            task_id="TASK-HALF",
            owning_badge="Cole",
            branch="spike/half",
            worktree_path="/wt/task-half",
            state="abandoned",
            dirty=False,
            terminal_report_present=True,
        )
        self.assertFalse(wl.preflight_worktree(wt)["cleanup_eligible"])

    def test_identity_mismatch_fails_closed_in_preflight_and_cleanup(self):
        wt = wl.WorktreeRecord(
            task_id="TASK-X",
            owning_badge="Ivy",
            expected_badge="Lucy",
            branch="feat/x",
            worktree_path="/wt/task-x",
            state="completed",
            dirty=False,
            terminal_report_present=True,
        )
        report = wl.preflight_worktree(wt)
        self.assertFalse(report["identity_ok"])
        self.assertIn("identity_mismatch", report["blockers"])
        self.assertFalse(report["cleanup_eligible"])

        scope = wl.check_cleanup_scope("TASK-OTHER", [], [wt])
        self.assertFalse(scope.allowed)
        self.assertTrue(any("identity_mismatch" in b for b in scope.blockers))

    def test_dirty_unrelated_worktree_does_not_block_scoped_cleanup(self):
        unrelated = wl.WorktreeRecord(
            task_id="TASK-UNRELATED",
            owning_badge="Cole",
            branch="feat/unrelated",
            worktree_path="/wt/unrelated",
            state="handoff",
            dirty=True,
            uncommitted_count=3,
        )
        decision = wl.check_cleanup_scope("T9-P4A-READABILITY-098", [], [unrelated])
        self.assertTrue(decision.allowed)
        self.assertEqual(decision.code, "ALLOW_SCOPED_CLEANUP")
        self.assertEqual(decision.details["ignored_unrelated_dirty"], ["/wt/unrelated"])

    def test_dirty_dependent_or_unknown_owner_still_blocks_cleanup(self):
        dep = wl.WorktreeRecord(
            task_id="TASK-DEP",
            owning_badge="Lucy",
            branch="feat/dep",
            worktree_path="/wt/dep",
            state="handoff",
            dirty=True,
        )
        decision_dep = wl.check_cleanup_scope("TASK-CLEAN", ["TASK-DEP"], [dep])
        self.assertFalse(decision_dep.allowed)
        self.assertTrue(any("dependent_protected_or_dirty" in b for b in decision_dep.blockers))

        unknown = wl.WorktreeRecord(
            task_id=None,
            owning_badge=None,
            branch="wip/unknown",
            worktree_path="/wt/unknown",
            state="active",
            dirty=True,
        )
        decision_unknown = wl.check_cleanup_scope("TASK-CLEAN", [], [unknown])
        self.assertFalse(decision_unknown.allowed)
        self.assertTrue(any("unknown_task_id" in b for b in decision_unknown.blockers))

    def test_safe_release_after_terminal_report_and_blocks_when_dirty(self):
        ready = wl.WorktreeRecord(
            task_id="TASK-DONE",
            owning_badge="Ivy",
            branch="feat/done",
            worktree_path="/wt/done",
            state="completed",
            dirty=False,
            uncommitted_count=0,
            terminal_report_present=True,
            downstream_references=(),
        )
        self.assertTrue(wl.check_safe_release(ready).allowed)

        dirty = wl.WorktreeRecord(
            task_id="TASK-DONE",
            owning_badge="Ivy",
            branch="feat/done",
            worktree_path="/wt/done",
            state="completed",
            dirty=True,
            uncommitted_count=1,
            terminal_report_present=True,
        )
        blocked = wl.check_safe_release(dirty)
        self.assertFalse(blocked.allowed)
        self.assertIn("dirty_worktree", blocked.blockers)

        no_report = wl.WorktreeRecord(
            task_id="TASK-DONE",
            owning_badge="Ivy",
            branch="feat/done",
            worktree_path="/wt/done",
            state="archived",
            dirty=False,
            terminal_report_present=False,
        )
        self.assertFalse(wl.check_safe_release(no_report).allowed)
        self.assertIn("missing_terminal_report", wl.check_safe_release(no_report).blockers)

    def test_canonical_lifecycle_transitions(self):
        self.assertTrue(wl.is_valid_transition("create", "active"))
        self.assertTrue(wl.is_valid_transition("active", "handoff"))
        self.assertTrue(wl.is_valid_transition("active", "abandoned"))
        self.assertTrue(wl.is_valid_transition("completed", "released"))
        self.assertTrue(wl.is_valid_transition("abandoned", "archived"))
        self.assertFalse(wl.is_valid_transition("released", "active"))
        self.assertFalse(wl.is_valid_transition("active", "released"))

    # --- FIX-110 adversarial regression tests (F1-F5) ---

    def test_f1_clean_protected_and_noncanonical_states_block_cleanup(self):
        for state in ("handoff", "abandoned", "bogus_state"):
            own = wl.WorktreeRecord(
                task_id="TASK-CLEAN",
                owning_badge="Cole",
                branch="feat/clean",
                worktree_path=f"/wt/{state}",
                state=state,
                dirty=False,
                uncommitted_count=0,
            )
            decision = wl.check_cleanup_scope("TASK-CLEAN", [], [own])
            self.assertFalse(decision.allowed, f"clean state={state} must block own cleanup")

        dep = wl.WorktreeRecord(
            task_id="TASK-DEP",
            owning_badge="Cole",
            branch="feat/dep",
            worktree_path="/wt/dep-clean",
            state="handoff",
            dirty=False,
        )
        self.assertFalse(wl.check_cleanup_scope("TASK-CLEAN", ["TASK-DEP"], [dep]).allowed)

        invalid_unrelated = wl.WorktreeRecord(
            task_id="TASK-OTHER",
            owning_badge="Cole",
            branch="feat/other",
            worktree_path="/wt/invalid",
            state="not_a_state",
            dirty=False,
        )
        self.assertFalse(wl.check_cleanup_scope("TASK-CLEAN", [], [invalid_unrelated]).allowed)

    def test_f2_preflight_cleanup_eligible_requires_all_safe_release_conditions(self):
        with_refs = wl.WorktreeRecord(
            task_id="TASK-1",
            owning_badge="Cole",
            branch="feat/1",
            worktree_path="/wt/1",
            state="completed",
            dirty=False,
            uncommitted_count=0,
            terminal_report_present=True,
            downstream_references=("TASK-2",),
        )
        self.assertFalse(wl.preflight_worktree(with_refs)["cleanup_eligible"])

        with_uncommitted = wl.WorktreeRecord(
            task_id="TASK-1",
            owning_badge="Cole",
            branch="feat/1",
            worktree_path="/wt/1",
            state="completed",
            dirty=False,
            uncommitted_count=2,
            terminal_report_present=True,
        )
        self.assertFalse(wl.preflight_worktree(with_uncommitted)["cleanup_eligible"])

    def test_f3_multiple_live_worktrees_and_naive_timestamps_rejected(self):
        wt1 = wl.WorktreeRecord(
            task_id="TASK-M", owning_badge="Cole", branch="feat/m1", worktree_path="/wt/m1", state="active", dirty=False
        )
        wt2 = wl.WorktreeRecord(
            task_id="TASK-M", owning_badge="Cole", branch="feat/m2", worktree_path="/wt/m2", state="handoff", dirty=False
        )
        cont = wl.ContinuationRecord(
            record_type="continuation",
            task_id="TASK-M",
            prior_worktree_path="/wt/m1",
            new_worktree_path="/wt/m3",
            owning_badge="Cole",
            reason="continue",
            created_at="2026-12-22T08:00:00Z",
        )
        decision = wl.check_create_worktree("TASK-M", "/wt/m3", "Cole", [wt1, wt2], cont)
        self.assertFalse(decision.allowed)
        self.assertEqual(decision.code, "MULTIPLE_ACTIVE_WORKTREES")

        naive = wl.ContinuationRecord(
            record_type="continuation",
            task_id="TASK-M",
            prior_worktree_path="/wt/m1",
            new_worktree_path="/wt/m2",
            owning_badge="Cole",
            reason="continue",
            created_at="2026-12-22T08:00:00",  # missing timezone
        )
        self.assertTrue(any("timezone-aware" in e for e in naive.validate()))

    def test_f4_invalid_source_or_target_states_fail_transition(self):
        self.assertFalse(wl.is_valid_transition("unknown", "active"))
        self.assertFalse(wl.is_valid_transition("active", "unknown"))
        self.assertFalse(wl.is_valid_transition("archived", "active"))

    def test_f5_empty_branch_and_empty_path_fail_closed(self):
        empty_branch = wl.WorktreeRecord(
            task_id="TASK-E",
            owning_badge="Cole",
            branch="   ",
            worktree_path="/wt/e",
            state="completed",
            dirty=False,
            terminal_report_present=True,
        )
        self.assertIn("empty_branch", wl.preflight_worktree(empty_branch)["blockers"])
        self.assertFalse(wl.preflight_worktree(empty_branch)["cleanup_eligible"])
        self.assertFalse(wl.check_cleanup_scope("TASK-OTHER", [], [empty_branch]).allowed)

        empty_path = wl.WorktreeRecord(
            task_id="TASK-E",
            owning_badge="Cole",
            branch="feat/e",
            worktree_path="",
            state="completed",
            dirty=False,
            terminal_report_present=True,
        )
        self.assertIn("empty_worktree_path", wl.preflight_worktree(empty_path)["blockers"])
        self.assertFalse(wl.check_safe_release(empty_path).allowed)
        self.assertFalse(wl.check_cleanup_scope("TASK-OTHER", [], [empty_path]).allowed)

    # --- INTEGRATE-112 (QA-111 non-blocking observations + registry loader) ---

    def test_preflight_folds_safe_release_blockers(self):
        wt = wl.WorktreeRecord(
            task_id="TASK-R",
            owning_badge="Lucy",
            branch="feat/r",
            worktree_path="/wt/r",
            state="completed",
            dirty=False,
            terminal_report_present=False,
            downstream_references=("TASK-NEXT",),
        )
        report = wl.preflight_worktree(wt)
        self.assertFalse(report["cleanup_eligible"])
        self.assertIn("missing_terminal_report", report["blockers"])
        self.assertIn("downstream_references_present", report["blockers"])

    def test_create_rejects_blank_args_and_unresolved_abandoned(self):
        bad = wl.check_create_worktree("  ", "/wt/x", "Lucy", [])
        self.assertFalse(bad.allowed)
        self.assertEqual(bad.code, "INVALID_CREATE_ARGS")

        abandoned = wl.WorktreeRecord(
            task_id="TASK-AB",
            owning_badge="Lucy",
            branch="feat/ab",
            worktree_path="/wt/ab",
            state="abandoned",
            dirty=False,
        )
        blocked = wl.check_create_worktree("TASK-AB", "/wt/ab2", "Lucy", [abandoned])
        self.assertFalse(blocked.allowed)
        self.assertEqual(blocked.code, "UNRESOLVED_PRIOR_WORKTREE")

    def test_parse_worktree_porcelain_read_only_and_fail_closed(self):
        sample = (
            "worktree /repo/main\n"
            "HEAD 1111111122222222333333334444444455555555\n"
            "branch refs/heads/main\n\n"
            "worktree /repo/detached\n"
            "HEAD aaaabbbbccccddddeeeeffff0000111122223333\n"
            "detached\n"
        )
        records = wl.parse_worktree_porcelain(sample)
        self.assertEqual(len(records), 2)
        self.assertEqual(records[0].branch, "main")
        self.assertEqual(records[1].branch, "detached@aaaabbbb")
        self.assertIsNone(records[0].task_id)
        self.assertIsNone(records[0].owning_badge)
        # Unbound registry entries must always block cleanup (fail closed).
        self.assertFalse(wl.check_cleanup_scope("TASK-1", [], records).allowed)


if __name__ == "__main__":
    unittest.main()
