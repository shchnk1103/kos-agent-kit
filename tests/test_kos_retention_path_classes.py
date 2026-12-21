import json
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parents[1] / "scripts"
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import kos_retention_path_classes as pc


class TestRetentionPathClasses(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.base = Path(self._tmp.name)
        self.repo_root = self.base / "Universe Keyboard"
        self.repo_root.mkdir()
        self.task_root = self.base / "tasks"
        self.task_root.mkdir()

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_repo_root_is_permanently_excluded_and_never_deleted(self) -> None:
        res = pc.classify_worktree_path(
            str(self.repo_root),
            repo_root=str(self.repo_root),
            task_root=str(self.task_root),
            known_tasks=set(),
        )
        self.assertEqual(res["classification"], pc.CLASS_REPO_ROOT)
        self.assertTrue(res["excluded"])
        self.assertTrue(res["never_delete"])
        self.assertFalse(res["blocks_plan"])
        self.assertTrue(res["preserve"])

    def test_task_local_never_excluded_and_preserves_unmerged_or_dirty_or_unverified(self) -> None:
        wt = self.task_root / "XMAS-SKIN-SIM-PREVIEW-003" / "worktree"
        wt.mkdir(parents=True)
        known = {"XMAS-SKIN-SIM-PREVIEW-003"}

        # Unmerged commits -> preserved, not excluded
        res_unmerged = pc.classify_worktree_path(
            str(wt),
            repo_root=str(self.repo_root),
            task_root=str(self.task_root),
            known_tasks=known,
            has_unmerged_commits=True,
            is_dirty=False,
        )
        self.assertEqual(res_unmerged["classification"], pc.CLASS_TASK_LOCAL)
        self.assertFalse(res_unmerged["excluded"])
        self.assertTrue(res_unmerged["preserve"])
        self.assertEqual(res_unmerged["owner_task"], "XMAS-SKIN-SIM-PREVIEW-003")

        # Unverified git state (None) -> fails safe to preserve=True
        res_unverified = pc.classify_worktree_path(
            str(wt),
            repo_root=str(self.repo_root),
            task_root=str(self.task_root),
            known_tasks=known,
        )
        self.assertTrue(res_unverified["preserve"])
        self.assertEqual(res_unverified["reason"], "TASK_LOCAL_PRESERVE_WORK")

        # Clean verified task-local -> still governed (not excluded), preserve=False
        res_clean = pc.classify_worktree_path(
            str(wt),
            repo_root=str(self.repo_root),
            task_root=str(self.task_root),
            known_tasks=known,
            has_unmerged_commits=False,
            is_dirty=False,
        )
        self.assertFalse(res_clean["excluded"])
        self.assertFalse(res_clean["preserve"])
        self.assertEqual(res_clean["reason"], "TASK_LOCAL_CLEAN_GOVERNED")

    def test_ownership_registry_explicit_and_malformed_fails_closed(self) -> None:
        orphan = self.base / "Universe Keyboard-bug108-device"
        orphan.mkdir()
        reg_path = self.base / "registry.json"
        reg_path.write_text(
            json.dumps(
                {
                    "entries": [
                        {
                            "path": str(orphan),
                            "owner": "Human",
                            "preserve": True,
                            "blocks_plan": True,
                            "reason": "CRITICAL_ORPHAN_37BB6DD",
                        }
                    ]
                }
            ),
            encoding="utf-8",
        )
        registry, errors = pc.load_ownership_registry(str(reg_path))
        self.assertEqual(errors, [])
        res = pc.classify_worktree_path(
            str(orphan),
            repo_root=str(self.repo_root),
            registry=registry,
            registry_errors=errors,
        )
        self.assertEqual(res["classification"], pc.CLASS_OWNERSHIP_REGISTRY)
        self.assertTrue(res["preserve"])
        self.assertTrue(res["blocks_plan"])
        self.assertEqual(res["owner_task"], "Human")

        # Malformed registry fails closed as UNKNOWN_BLOCKED
        bad_reg = self.base / "bad.json"
        bad_reg.write_text("{not-json", encoding="utf-8")
        reg2, err2 = pc.load_ownership_registry(str(bad_reg))
        self.assertTrue(err2)
        res_bad = pc.classify_worktree_path(
            str(orphan),
            repo_root=str(self.repo_root),
            registry=reg2,
            registry_errors=err2,
        )
        self.assertEqual(res_bad["classification"], pc.CLASS_UNKNOWN_BLOCKED)
        self.assertTrue(res_bad["blocks_plan"])

    def test_unknown_paths_stay_blocked(self) -> None:
        stray = self.base / "Universe Keyboard-merge-gate"
        stray.mkdir()
        res = pc.classify_worktree_path(
            str(stray),
            repo_root=str(self.repo_root),
            task_root=str(self.task_root),
            known_tasks={"SOME-OTHER-TASK-001"},
        )
        self.assertEqual(res["classification"], pc.CLASS_UNKNOWN_BLOCKED)
        self.assertFalse(res["excluded"])
        self.assertTrue(res["blocks_plan"])
        self.assertTrue(res["never_delete"])
        self.assertEqual(res["reason"], "UNRESOLVED_WORKTREE")


if __name__ == "__main__":
    unittest.main()
