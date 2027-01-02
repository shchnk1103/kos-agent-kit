"""17-failure classification and non-destructive interception proof (514).

The frozen 509 patch made `verify_identity_binding` fail closed with
`no_independent_authority`, so 16 legacy cases diverge at that earlier refusal.
One case (`test_current_symlink_ancestor_refused`) was a genuine regression: the
canonical-name check ran before the symlink-ancestor check and changed the
reported reason code. This module keeps both observations reproducible with
synthetic fixtures and test-only interception of destructive path operations.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

KIT_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = KIT_ROOT / "scripts"
TESTS = KIT_ROOT / "tests"
INTERCEPT_DIR = TESTS / "kos_intercept_514"
SHIM = INTERCEPT_DIR / "shim.py"
SELF_CLOSE = SCRIPTS / "kos_self_close.py"
DESTRUCTIVE_LOG = Path(
    os.environ.get(
        "KOS_INTERCEPT_LOG",
        os.path.join(tempfile.gettempdir(), "kos_intercept_514_destructive_calls.jsonl"),
    )
)

TIGHTENING = "intentional_tightening"
REGRESSION = "regression"
EARLY_REFUSAL = "verify_identity_binding -> no_independent_authority (rc=2), before ledger/run checks"
ORDERING_MASK = "run_wrapper canonical-name loop raised current_alternate_path_refused before symlink-ancestor check"

FAILURE_MATRIX = [
    dict(test="test02_execute_cleanup_cleans_only_own_root_and_preserves_sibling",
         invariant="cleanup removes only the declared disposable root; sibling survives",
         divergence=EARLY_REFUSAL, reason="no independent authoritative identity service exists", cls=TIGHTENING),
    dict(test="test05_command_failure_preserves_all_files",
         invariant="command rc=7 preserves all files",
         divergence=EARLY_REFUSAL, reason="the command never runs without independent authority", cls=TIGHTENING),
    dict(test="test06_missing_or_tampered_evidence_preserves",
         invariant="evidence manifest missing/hash mismatch preserves the tree",
         divergence=EARLY_REFUSAL, reason="evidence checks are downstream of the new refusal", cls=TIGHTENING),
    dict(test="test07_symlink_inside_root_refused_and_target_untouched",
         invariant="symlink_in_root refusal leaves the external target untouched",
         divergence=EARLY_REFUSAL, reason="disposable tree inspection never starts", cls=TIGHTENING),
    dict(test="test08_hardlink_inside_root_refused_and_external_untouched",
         invariant="hardlink_in_root refusal leaves the external target untouched",
         divergence=EARLY_REFUSAL, reason="disposable tree inspection never starts", cls=TIGHTENING),
    dict(test="test09_external_reference_refused",
         invariant="protected_reference refusal preserves the referenced file",
         divergence=EARLY_REFUSAL, reason="post-run evidence checks never start", cls=TIGHTENING),
    dict(test="test10_concurrent_lock_refused",
         invariant="concurrent_writer refusal when the lock is held",
         divergence=EARLY_REFUSAL, reason="lock acquisition is downstream of the new refusal", cls=TIGHTENING),
    dict(test="test11_corrupt_ledger_refused",
         invariant="ledger_corrupt refusal",
         divergence=EARLY_REFUSAL, reason="ledger validation is downstream of the new refusal", cls=TIGHTENING),
    dict(test="test12_ancestry_swap_refused",
         invariant="ancestry_changed refusal after a mid-run swap",
         divergence=EARLY_REFUSAL, reason="ancestry snapshot is downstream of the new refusal", cls=TIGHTENING),
    dict(test="test_b2_changed_claim_and_board_mid_run_refused",
         invariant="post-run claim/board change refusal",
         divergence=EARLY_REFUSAL, reason="post-run identity re-check is downstream", cls=TIGHTENING),
    dict(test="test_b3_manifest_outside_workspace_and_traversal_refused",
         invariant="evidence_manifest_outside_workspace refusal and no traversal",
         divergence=EARLY_REFUSAL, reason="manifest checks are downstream", cls=TIGHTENING),
    dict(test="test_g4_short_name_external_reference_honored_without_false_positive",
         invariant="short-name external reference does not cause a false positive refusal",
         divergence=EARLY_REFUSAL, reason="successful cleanup is no longer reachable at all", cls=TIGHTENING),
    dict(test="test_current_symlink_ancestor_refused",
         invariant="current_symlink_ancestor is the reported reason code",
         divergence=ORDERING_MASK, reason="509 canonical-path loop ran before check_no_symlink_components",
         cls=REGRESSION),
    dict(test="test_external_reference_refused",
         invariant="protected_reference refusal keeps the referenced file",
         divergence=EARLY_REFUSAL, reason="post-run evidence checks never start", cls=TIGHTENING),
    dict(test="test_hardlink_only_in_disposable_root_refused",
         invariant="hardlink_in_root refusal leaves the external target untouched",
         divergence=EARLY_REFUSAL, reason="disposable tree inspection never starts", cls=TIGHTENING),
    dict(test="test_matching_control_cleans_only_disposable_root",
         invariant="matching identity control cleans only the disposable root",
         divergence=EARLY_REFUSAL, reason="no cleanup path may run without independent authority", cls=TIGHTENING),
    dict(test="test_mid_run_claim_change_refused",
         invariant="post_run_current_claim_mismatch refusal",
         divergence=EARLY_REFUSAL, reason="post-run identity re-check is downstream", cls=TIGHTENING),
]

EXPECTED_17 = {
    "test02_execute_cleanup_cleans_only_own_root_and_preserves_sibling",
    "test05_command_failure_preserves_all_files",
    "test06_missing_or_tampered_evidence_preserves",
    "test07_symlink_inside_root_refused_and_target_untouched",
    "test08_hardlink_inside_root_refused_and_external_untouched",
    "test09_external_reference_refused",
    "test10_concurrent_lock_refused",
    "test11_corrupt_ledger_refused",
    "test12_ancestry_swap_refused",
    "test_b2_changed_claim_and_board_mid_run_refused",
    "test_b3_manifest_outside_workspace_and_traversal_refused",
    "test_g4_short_name_external_reference_honored_without_false_positive",
    "test_current_symlink_ancestor_refused",
    "test_external_reference_refused",
    "test_hardlink_only_in_disposable_root_refused",
    "test_matching_control_cleans_only_disposable_root",
    "test_mid_run_claim_change_refused",
}

OBSOLETE_SUCCESS = {
    "test02_execute_cleanup_cleans_only_own_root_and_preserves_sibling",
    "test_g4_short_name_external_reference_honored_without_false_positive",
    "test_matching_control_cleans_only_disposable_root",
}

SYMLINK_FIX_BLOCK = """        try:
            check_no_symlink_components(target, stop_at=ws_root)
        except SelfCloseError as exc:
            raise SelfCloseError(f"{label}_symlink_ancestor", exc.message) from exc
"""


def _write_identity(ws: Path, task_id: str, seat: str, claim_id: str, session_id: str) -> None:
    cur = {"schema": 2, "task_id": task_id, "revision": 2, "state": "CLAIMED",
           "claimed_by": seat, "claim_id": claim_id, "session_id": session_id,
           "badge_claimed_by": None}
    (ws / "CURRENT.json").write_text(json.dumps(cur, sort_keys=True) + "\n", encoding="utf-8")
    board = {"rows": [{"seat": seat, "state": "工作中", "task_id": task_id,
                       "claim_id": claim_id, "session_id": session_id}]}
    (ws / "BOARD.md").write_text(json.dumps(board, sort_keys=True) + "\n", encoding="utf-8")


def _intercepted_env() -> dict[str, str]:
    env = dict(os.environ)
    env["PYTHONPATH"] = str(INTERCEPT_DIR)
    env["KOS_INTERCEPT_ALLOW"] = "1"
    env.setdefault("KOS_INTERCEPT_LOG", str(DESTRUCTIVE_LOG))
    return env


class FailureMatrix514Tests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="kos-514-matrix-"))

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_matrix_covers_all_17_frozen_failures(self) -> None:
        self.assertEqual(len(FAILURE_MATRIX), 17)
        names = [e["test"] for e in FAILURE_MATRIX]
        self.assertEqual(len(set(names)), 17)
        self.assertEqual(set(names), EXPECTED_17)
        self.assertEqual(sum(e["cls"] == TIGHTENING for e in FAILURE_MATRIX), 16)
        self.assertEqual(sum(e["cls"] == REGRESSION for e in FAILURE_MATRIX), 1)
        for entry in FAILURE_MATRIX:
            self.assertTrue(entry["invariant"])
            self.assertTrue(entry["divergence"])
            self.assertTrue(entry["reason"])
        regression = [e for e in FAILURE_MATRIX if e["cls"] == REGRESSION][0]
        self.assertEqual(regression["test"], "test_current_symlink_ancestor_refused")
        self.assertIn("symlink-ancestor check", regression["divergence"])

    def test_exact_stronger_refusal_for_obsolete_success_expectations(self) -> None:
        checked = 0
        for name in sorted(OBSOLETE_SUCCESS):
            ws = self.tmp / name
            scratch = ws / "scratch"
            disp = scratch / ("disp-" + name[:8])
            scratch.mkdir(parents=True)
            (scratch / "keep.bin").write_bytes(b"K" * 64)
            _write_identity(ws, "TASK-514", "Cole", "claim-514", "session-514")
            proc = subprocess.run([
                sys.executable, "-B", str(SELF_CLOSE),
                "--task-id", "TASK-514", "--seat", "Cole",
                "--claim-id", "claim-514", "--session-id", "session-514",
                "--workspace-root", str(ws), "--scratch-root", str(scratch),
                "--disposable-root", str(disp), "--execute-cleanup",
            ], capture_output=True, text=True, check=False)
            payload = json.loads(proc.stdout)
            self.assertEqual(proc.returncode, 2, name)
            self.assertEqual(payload["error_code"], "no_independent_authority", name)
            self.assertEqual(payload.get("deleted_count", 0), 0, name)
            self.assertFalse(disp.exists(), name)
            self.assertTrue((scratch / "keep.bin").is_file(), name)
            checked += 1
        self.assertEqual(checked, len(OBSOLETE_SUCCESS))

    def test_intercepted_legacy_suite_preserves_downstream_invariants(self) -> None:
        # 523 retires the legacy Path.unlink/Path.rmdir sink in favour of a
        # reversible trash move gated by the auto-cleanup flag. The three
        # obsolete-success tests listed in OBSOLETE_SUCCESS therefore now end in
        # a refusal (rc 3, status cleaned_partial, zero deletions) even under the
        # interception shim; every other legacy test must stay green and the
        # shim must record zero destructive calls.
        DESTRUCTIVE_LOG.write_text("", encoding="utf-8")
        env = _intercepted_env()
        total = 0
        seen_failures: set[str] = set()
        # Exact file patterns: a wildcard here would also pick up this matrix
        # module and recursively spawn another discovery.
        for pattern, expected in (("test_kos_self_close.py", 13),
                                  ("test_kos_self_close_fix_488.py", 5),
                                  ("test_kos_self_close_guard_505.py", 9)):
            proc = subprocess.run([
                sys.executable, "-B", "-m", "unittest", "discover",
                "-s", "tests", "-p", pattern, "-v",
            ], cwd=KIT_ROOT, env=env, capture_output=True, text=True, check=False, timeout=120)
            self.assertIn(f"Ran {expected} tests", proc.stderr)
            lines = proc.stderr.splitlines()
            for line in lines:
                m = re.match(r"^FAIL: (\S+) \(", line)
                if m:
                    seen_failures.add(m.group(1).split(".")[-1])
                self.assertNotRegex(line, r"^(ERROR|FAILED \(errors=)")
            total += expected
        self.assertEqual(total, 27)
        self.assertEqual(seen_failures, OBSOLETE_SUCCESS)
        if DESTRUCTIVE_LOG.exists():
            logged = [json.loads(ln) for ln in DESTRUCTIVE_LOG.read_text(encoding="utf-8").splitlines() if ln.strip()]
        else:
            logged = []
        # 523 removed the tree-content unlink/rmdir sink; the only destructive
        # call left is the wrapper's own per-root lock-file unlink.
        self.assertTrue(logged)
        self.assertEqual({c["op"] for c in logged}, {"unlink"})
        for call in logged:
            self.assertTrue(call["path"].endswith(".selfclose.lock"), call)
        temp = Path(os.path.realpath(tempfile.gettempdir()))
        kit_real = Path(os.path.realpath(KIT_ROOT))
        for call in logged:
            p = Path(os.path.realpath(call["path"]))
            self.assertTrue(temp in p.parents or p == temp, call)
            self.assertTrue(kit_real not in p.parents and p != kit_real, call)

    def _run_single_guard_test(self, root: Path) -> tuple[int, str]:
        env = _intercepted_env()
        proc = subprocess.run([
            sys.executable, "-B", "-m", "unittest", "discover",
            "-s", str(root / "tests"), "-p", "test_kos_self_close_guard_505.py",
            "-k", "test_current_symlink_ancestor_refused", "-v",
        ], env=env, capture_output=True, text=True, check=False)
        return proc.returncode, proc.stdout + proc.stderr

    def test_guard_off_is_red_and_fixed_is_green(self) -> None:
        source = SELF_CLOSE.read_text(encoding="utf-8")
        self.assertIn(SYMLINK_FIX_BLOCK, source)
        broken = self._guard_off_tree(source.replace(SYMLINK_FIX_BLOCK, ""))
        rc_bad, out_bad = self._run_single_guard_test(broken)
        self.assertNotEqual(rc_bad, 0)
        self.assertIn("current_alternate_path_refused", out_bad)
        rc_good, out_good = self._run_single_guard_test(KIT_ROOT)
        self.assertEqual(rc_good, 0, out_good[-2000:])
        self.assertIn("OK", out_good)

    def _guard_off_tree(self, broken_source: str) -> Path:
        root = self.tmp / "guard-off"
        (root / "scripts").mkdir(parents=True)
        (root / "tests").mkdir()
        (root / "scripts" / "kos_self_close.py").write_text(broken_source, encoding="utf-8")
        shutil.copy(TESTS / "test_kos_self_close_guard_505.py", root / "tests")
        return root

    def test_interception_stops_when_isolation_cannot_be_established(self) -> None:
        env = {k: v for k, v in os.environ.items()
               if k not in {"KOS_INTERCEPT_ALLOW", "KOS_INTERCEPT_FIXTURE", "KOS_INTERCEPT_LOG"}}
        proc = subprocess.run([sys.executable, "-B", str(SHIM), str(SELF_CLOSE), "--help"],
                              env=env, capture_output=True, text=True, check=False)
        self.assertEqual(proc.returncode, 90)
        self.assertIn("INTERCEPT_ISOLATION_UNAVAILABLE", proc.stderr)

        env.update({"KOS_INTERCEPT_ALLOW": "1", "KOS_INTERCEPT_FIXTURE": str(self.tmp / "missing"),
                    "KOS_INTERCEPT_LOG": str(self.tmp / "calls.jsonl")})
        proc2 = subprocess.run([sys.executable, "-B", str(SHIM), str(SELF_CLOSE), "--help"],
                               env=env, capture_output=True, text=True, check=False)
        self.assertEqual(proc2.returncode, 90)
        self.assertIn("INTERCEPT_FIXTURE_MISSING", proc2.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)
