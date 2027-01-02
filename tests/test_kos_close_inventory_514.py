"""Standalone closeout inventory contract (KOS-KIT-PREVIEW-FIX-514).

Every fixture here is a synthetic directory tree created by the test itself.
Destructive operations in the inventory are impossible: the tool has no execute
switch and no deletion path. The historical wrapper is invoked only to prove it
still refuses execution with no_independent_authority before doing any work.
"""

from __future__ import annotations

import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

KIT_ROOT = Path(__file__).resolve().parent.parent
PREVIEW = KIT_ROOT / "scripts" / "kos_close_preview.py"
SELF_CLOSE = KIT_ROOT / "scripts" / "kos_self_close.py"
TASK_ID = "KOS-KIT-PREVIEW-FIX-514"
INTERCEPT_DIR = KIT_ROOT / "tests" / "kos_intercept_514"


def _write_identity(
    ws: Path,
    *,
    task_id: str = TASK_ID,
    seat: str = "Cole",
    claim_id: str = "claim-514-fixed",
    session_id: str = "session-514-fixed",
    state: str = "CLAIMED",
    badge: str | None = None,
) -> None:
    ws.mkdir(parents=True, exist_ok=True)
    cur = {
        "schema": 2,
        "task_id": task_id,
        "revision": 2,
        "active_step": "mock-r1",
        "state": state,
        "claimed_by": seat,
        "claim_id": claim_id,
        "session_id": session_id,
        "badge_claimed_by": badge,
    }
    (ws / "CURRENT.json").write_text(json.dumps(cur, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    board = {"rows": [{"seat": seat, "state": "工作中", "task_id": task_id,
                       "claim_id": claim_id, "session_id": session_id}]}
    (ws / "BOARD.md").write_text(json.dumps(board, sort_keys=True, indent=2) + "\n", encoding="utf-8")


def _load_preview():
    spec = importlib.util.spec_from_file_location("kos_close_preview_514_under_test", PREVIEW)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _meta(paths: list[Path]) -> dict[str, tuple[int, int, int] | None]:
    out: dict[str, tuple[int, int, int] | None] = {}
    for p in paths:
        try:
            st = os.lstat(p)
            out[str(p)] = (int(st.st_ino), int(st.st_size), int(st.st_mtime_ns))
        except OSError:
            out[str(p)] = None
    return out


class CloseInventory514Tests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="kos-514-"))
        self.ws = self.tmp / "ws"
        self.scratch = self.ws / "scratch"
        self.out = self.tmp / "out"
        self.scratch.mkdir(parents=True)
        self.out.mkdir()
        _write_identity(self.ws)
        (self.scratch / "logs").mkdir()
        (self.scratch / "logs" / "a.log").write_bytes(b"A" * 100)

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def run_preview(self, scratch: Path | None = None, *extra: str, ws: Path | None = None,
                    receipt: str | None = None) -> tuple[int, dict]:
        cmd = [
            sys.executable, "-B", str(PREVIEW),
            "--task-id", TASK_ID,
            "--workspace-root", str(ws or self.ws),
            "--scratch-root", str(scratch or self.scratch),
            *extra,
        ]
        proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
        if receipt:
            (self.out / receipt).write_text(proc.stdout, encoding="utf-8")
        return proc.returncode, json.loads(proc.stdout)

    # --- PM fixture: owned scratch, outside workspace, sibling inside workspace ---

    def test_pm_fixture_task_owned_scratch_inventories_without_cleanup_authority(self) -> None:
        ws = self.tmp / "WS"
        scratch = ws / TASK_ID / "scratch"
        scratch.mkdir(parents=True)
        _write_identity(ws)
        (scratch / "inventory.bin").write_bytes(b"B" * 77)
        rc, data = self.run_preview(scratch, ws=ws, receipt="owned.json")
        self.assertEqual(rc, 0)
        self.assertTrue(data["safe_inventory"])
        self.assertFalse(data["cleanup_eligible"])
        self.assertEqual(data["deleted_bytes"], 0)
        self.assertEqual(data["deleted_count"], 0)
        self.assertEqual(data["inventory"]["total_bytes"], 77)
        self.assertEqual(data["inventory"]["total_files"], 1)
        self.assertIn("no_independent_authority", data["refusal_reasons"])
        self.assertTrue(data["input_metadata"]["stable"])

    def test_pm_fixture_scratch_outside_workspace_refused_in_json(self) -> None:
        outside = self.tmp / "outside"
        outside.mkdir()
        (outside / "kept.bin").write_bytes(b"K" * 64)
        rc, data = self.run_preview(outside, receipt="outside.json")
        self.assertEqual(rc, 0)
        self.assertFalse(data["safe_inventory"])
        self.assertFalse(data["cleanup_eligible"])
        self.assertIn("scratch_outside_workspace", data["refusal_reasons"])
        self.assertEqual(data["inventory"]["entries_seen"], 0)
        self.assertEqual(data["deleted_bytes"], 0)
        self.assertTrue((outside / "kept.bin").is_file())

    def test_sibling_inside_workspace_refused_without_traversal(self) -> None:
        sibling = self.ws / "OTHER" / "scratch"
        sibling.mkdir(parents=True)
        (sibling / "sibling.bin").write_bytes(b"S" * 500)
        rc, data = self.run_preview(sibling, receipt="sibling.json")
        self.assertEqual(rc, 0)
        self.assertFalse(data["safe_inventory"])
        self.assertFalse(data["cleanup_eligible"])
        self.assertIn("scratch_not_own_root", data["refusal_reasons"])
        self.assertEqual(data["inventory"]["entries_seen"], 0)
        self.assertNotIn("sibling.bin", json.dumps(data["reported"]))
        self.assertTrue((sibling / "sibling.bin").is_file())

    def test_own_scratch_subtree_is_allowed(self) -> None:
        rc, data = self.run_preview(self.scratch / "logs")
        self.assertEqual(rc, 0)
        self.assertTrue(data["safe_inventory"])
        self.assertEqual(data["inventory"]["total_bytes"], 100)
        self.assertFalse(data["cleanup_eligible"])

    # --- reporting completeness, isolation and no deletion path ---

    def test_inventory_reports_sizes_and_distinct_reported_buckets(self) -> None:
        (self.scratch / "active_dir").mkdir()
        (self.scratch / "unreg.tmp").write_bytes(b"U" * 10)
        os.link(self.scratch / "logs" / "a.log", self.scratch / "logs" / "linked.log")
        protected = self.ws / "instructions"
        protected.mkdir()
        (protected / "inputs.sha256").write_bytes(b"P" * 32)
        ref = self.ws / "reports" / "mock-r1.md"
        ref.parent.mkdir()
        ref.write_bytes(b"R" * 16)
        rc, data = self.run_preview(
            self.scratch,
            "--registered-name", "logs",
            "--active-name", "active_dir",
            "--protected-path", str(protected),
            "--evidence-reference", str(ref),
        )
        self.assertEqual(rc, 0)
        self.assertFalse(data["cleanup_eligible"])
        self.assertEqual(data["deleted_bytes"], 0)
        inv = data["inventory"]
        self.assertEqual(inv["total_bytes"], 210)
        self.assertEqual(inv["total_files"], 3)
        self.assertEqual(inv["total_dirs"], 2)
        self.assertGreater(inv["total_blocks_512"], 0)
        self.assertEqual(inv["total_hardlinks"], 2)
        rep = data["reported"]
        self.assertTrue(any("inputs.sha256" not in e["path"] and e["exists"] for e in rep["protected"]))
        self.assertTrue(any("mock-r1.md" in e["path"] and e["exists"] for e in rep["evidence_referenced"]))
        self.assertIn("active_dir", rep["active"])
        self.assertIn("unreg.tmp", rep["unregistered"])
        self.assertTrue(any("linked.log" in p for p in rep["unknown"]))
        self.assertTrue({"active_output_present", "unregistered_output_present", "hardlink_in_scratch",
                         "evidence_reference_present"}.issubset(set(data["refusal_reasons"])))
        self.assertEqual(data["protected_paths"], [str(protected)])

    def test_traversal_uses_only_stat_and_scans_only_declared_scratch(self) -> None:
        mod = _load_preview()
        args = mod.parse_args([
            "--task-id", TASK_ID, "--workspace-root", str(self.ws), "--scratch-root", str(self.scratch),
        ])
        orig_scandir = os.scandir
        orig_open = open

        guarded_root = Path(os.path.realpath(self.scratch))

        def guarded_scandir(path, *a, **kw):
            p = Path(os.path.realpath(path))
            if guarded_root not in p.parents and p != guarded_root:
                raise AssertionError(f"scan outside declared scratch: {p}")
            return orig_scandir(path, *a, **kw)

        def guarded_open(file, *a, **kw):
            p = Path(os.path.realpath(str(file)))
            if guarded_root in p.parents or p == guarded_root:
                raise AssertionError(f"content read inside scratch: {p}")
            return orig_open(file, *a, **kw)

        os.scandir = guarded_scandir
        import builtins
        builtins.open = guarded_open
        try:
            data = mod.build_preview_report(args)
        finally:
            os.scandir = orig_scandir
            builtins.open = orig_open
        self.assertTrue(data["safe_inventory"])
        self.assertEqual(data["inventory"]["total_bytes"], 100)

    def test_no_execute_switch_no_deletion_path_no_wrapper_dependency(self) -> None:
        source = PREVIEW.read_text(encoding="utf-8")
        for forbidden in ("import subprocess", "subprocess.run", "shutil.rmtree", "Path.unlink",
                          "rmdir(", "--execute-cleanup", "execute_cleanup", "kos_self_close", "os.walk("):
            self.assertFalse(forbidden in source, forbidden)
        mod = _load_preview()
        ns = mod.parse_args([
            "--task-id", TASK_ID, "--workspace-root", str(self.ws), "--scratch-root", str(self.scratch),
        ])
        self.assertFalse(hasattr(ns, "execute_cleanup"))
        self.assertEqual(mod.SCHEMA_VERSION, "kos.close_preview.v2")

    # --- identity trust: refusal even when canonical files agree ---

    def test_mutually_consistent_canonical_files_still_deny_execution(self) -> None:
        rc, data = self.run_preview(
            self.scratch,
            "--expected-seat", "Cole",
            "--expected-claim-id", "claim-514-fixed",
            "--expected-session-id", "session-514-fixed",
        )
        self.assertEqual(rc, 0)
        self.assertTrue(data["identity"]["current_verified"])
        self.assertTrue(data["identity"]["board_verified"])
        self.assertFalse(data["cleanup_eligible"])
        self.assertIn("no_independent_authority", data["refusal_reasons"])
        self.assertFalse(any(r.startswith("current_") or r.startswith("board_")
                             for r in data["refusal_reasons"]))

        disp = self.scratch / "disp-consistent"
        proc = subprocess.run([
            sys.executable, "-B", str(SELF_CLOSE),
            "--task-id", TASK_ID, "--seat", "Cole",
            "--claim-id", "claim-514-fixed", "--session-id", "session-514-fixed",
            "--workspace-root", str(self.ws), "--scratch-root", str(self.scratch),
            "--disposable-root", str(disp), "--execute-cleanup",
        ], capture_output=True, text=True, check=False)
        self.assertEqual(proc.returncode, 2)
        payload = json.loads(proc.stdout)
        self.assertEqual(payload["error_code"], "no_independent_authority")
        self.assertEqual(payload.get("deleted_count", 0), 0)
        self.assertFalse(disp.exists())
        self.assertTrue((self.scratch / "logs" / "a.log").is_file())

    def test_alternate_current_and_board_inputs_refused(self) -> None:
        alt_cur = self.ws / "CURRENT.alt.json"
        alt_brd = self.ws / "BOARD.alt.md"
        alt_cur.write_text("{}", encoding="utf-8")
        alt_brd.write_text("Cole 工作中 OTHER", encoding="utf-8")
        rc, data = self.run_preview(
            self.scratch,
            "--current-path", str(alt_cur), "--board-path", str(alt_brd),
            "--expected-seat", "SPOOF", "--expected-claim-id", "WRONG",
            "--expected-session-id", "FORGED", "--stale-claim",
        )
        self.assertEqual(rc, 0)
        self.assertFalse(data["cleanup_eligible"])
        self.assertTrue({"current_alternate_path_refused", "board_alternate_path_refused",
                         "current_seat_mismatch", "current_claim_mismatch",
                         "current_session_mismatch", "stale_claim",
                         "no_independent_authority"}.issubset(set(data["refusal_reasons"])))

    def test_spoofed_workspace_session_and_owner_refused(self) -> None:
        _write_identity(self.ws, task_id="OTHER-TASK", seat="SomeoneElse",
                        claim_id="claim-SPOOF", session_id="", state="COMPLETED")
        rc, data = self.run_preview(
            self.scratch,
            "--expected-seat", "Cole",
            "--expected-claim-id", "claim-514-fixed",
            "--expected-session-id", "session-514-fixed",
            "--session-absent",
        )
        self.assertEqual(rc, 0)
        self.assertFalse(data["cleanup_eligible"])
        self.assertTrue({"current_task_mismatch", "current_session_missing", "current_seat_mismatch",
                         "current_state_invalid", "current_claim_mismatch", "current_session_mismatch",
                         "board_identity_mismatch", "no_independent_authority"}.issubset(set(data["refusal_reasons"])))

    def test_missing_and_swapped_inputs_refused(self) -> None:
        (self.ws / "CURRENT.json").unlink()
        rc, data = self.run_preview(self.scratch)
        self.assertEqual(rc, 0)
        self.assertIn("current_missing", data["refusal_reasons"])
        self.assertFalse(data["cleanup_eligible"])
        self.assertEqual(data["deleted_bytes"], 0)

        _write_identity(self.ws)
        mod = _load_preview()
        args = mod.parse_args([
            "--task-id", TASK_ID, "--workspace-root", str(self.ws), "--scratch-root", str(self.scratch),
        ])
        orig = mod._snapshot_inputs
        calls = {"n": 0}

        def swapped(ws_real, scratch_root):
            calls["n"] += 1
            snap = orig(ws_real, scratch_root)
            if calls["n"] == 2:
                snap = dict(snap)
                snap["scratch_root"] = {"ino": -1, "mtime_ns": -1}
            return snap

        mod._snapshot_inputs = swapped
        try:
            data = mod.build_preview_report(args)
        finally:
            mod._snapshot_inputs = orig
        self.assertFalse(data["safe_inventory"])
        self.assertFalse(data["cleanup_eligible"])
        self.assertIn("input_swap_detected", data["refusal_reasons"])
        self.assertIn("scratch_root_swapped", data["refusal_reasons"])
        self.assertEqual(data["deleted_bytes"], 0)

    # --- links, escapes, truncation and no-write proof ---

    def test_symlink_hardlink_and_truncation_are_refused(self) -> None:
        (self.scratch / "escape").symlink_to(self.out)
        os.link(self.scratch / "logs" / "a.log", self.scratch / "hard.log")
        (self.scratch / "logs" / "b.log").write_bytes(b"B" * 10)
        rc, data = self.run_preview(self.scratch)
        self.assertEqual(rc, 0)
        self.assertFalse(data["cleanup_eligible"])
        self.assertIn("symlink_in_scratch", data["refusal_reasons"])
        self.assertIn("hardlink_in_scratch", data["refusal_reasons"])
        self.assertEqual(data["inventory"]["total_symlinks"], 1)
        self.assertEqual(data["inventory"]["total_hardlinks"], 2)
        self.assertEqual(data["deleted_bytes"], 0)

        rc2, trunc = self.run_preview(self.scratch, "--max-entries", "1")
        self.assertEqual(rc2, 0)
        self.assertFalse(trunc["safe_inventory"])
        self.assertIn("inventory_entries_truncated", trunc["refusal_reasons"])

        rc3, depth = self.run_preview(self.scratch, "--max-depth", "0")
        self.assertEqual(rc3, 0)
        self.assertFalse(depth["safe_inventory"])
        self.assertIn("inventory_depth_truncated", depth["refusal_reasons"])

        ancestor = self.ws / "link-ws"
        ancestor.symlink_to(self.ws, target_is_directory=True)
        rc4, swapped_ws = self.run_preview(ancestor / "scratch", ws=ancestor)
        self.assertEqual(rc4, 0)
        self.assertFalse(swapped_ws["safe_inventory"])
        self.assertIn("workspace_symlink_ancestor", swapped_ws["refusal_reasons"])
        self.assertEqual(swapped_ws["inventory"]["entries_seen"], 0)

        symdir = self.ws / "symdir"
        symdir.symlink_to(self.ws, target_is_directory=True)
        rc5, swapped_scratch = self.run_preview(symdir / "scratch")
        self.assertEqual(rc5, 0)
        self.assertFalse(swapped_scratch["safe_inventory"])
        self.assertIn("scratch_symlink_ancestor", swapped_scratch["refusal_reasons"])
        self.assertEqual(swapped_scratch["inventory"]["entries_seen"], 0)

    def test_before_after_metadata_and_receipts_outside_measured_tree(self) -> None:
        paths = [self.ws / "CURRENT.json", self.ws / "BOARD.md", self.scratch,
                 self.scratch / "logs", self.scratch / "logs" / "a.log"]
        before = _meta(paths)
        du_before = subprocess.run(["du", "-sk", str(self.scratch)], capture_output=True, text=True, check=True).stdout
        rc1, first = self.run_preview(self.scratch, receipt="receipt-a.json")
        rc2, second = self.run_preview(self.scratch, receipt="receipt-b.json")
        after = _meta(paths)
        du_after = subprocess.run(["du", "-sk", str(self.scratch)], capture_output=True, text=True, check=True).stdout
        self.assertEqual((rc1, rc2), (0, 0))
        self.assertEqual(first, second)
        self.assertEqual(before, after)
        self.assertEqual(du_before, du_after)
        self.assertEqual((self.out / "receipt-a.json").read_text(encoding="utf-8"),
                         (self.out / "receipt-b.json").read_text(encoding="utf-8"))
        self.assertTrue(first["safe_inventory"])
        self.assertFalse(first["cleanup_eligible"])
        self.assertTrue(first["input_metadata"]["stable"])
        alloc_kib = int(du_before.split()[0])
        logical_bytes = first["inventory"]["total_bytes"]
        blocks_bytes = first["inventory"]["total_blocks_512"] * 512
        self.assertGreaterEqual(alloc_kib * 1024, logical_bytes)
        self.assertGreaterEqual(blocks_bytes, 0)

    def test_frozen_505_and_509_layouts_are_inventoriable(self) -> None:
        ws505 = self.tmp / "snapshot"
        fixture = ws505 / "KOS-KIT-CLOSE-GUARD-505"
        fixture.mkdir(parents=True)
        (fixture / "a.md").write_bytes(b"5" * 100)
        (fixture / "b.md").write_bytes(b"0" * 50)
        mod = _load_preview()
        args = mod.parse_args([
            "--task-id", "KOS-KIT-CLOSE-GUARD-505",
            "--workspace-root", str(ws505), "--scratch-root", str(fixture),
        ])
        data505 = mod.build_preview_report(args)
        self.assertTrue(data505["safe_inventory"])
        self.assertEqual(data505["inventory"]["total_bytes"], 150)
        self.assertEqual(data505["inventory"]["total_files"], 2)
        self.assertFalse(data505["cleanup_eligible"])
        self.assertIn("current_missing", data505["refusal_reasons"])

        rc, data509 = self.run_preview(self.scratch)
        self.assertEqual(rc, 0)
        self.assertTrue(data509["safe_inventory"])
        self.assertEqual(data509["inventory"]["total_bytes"], 100)
        self.assertFalse(data509["cleanup_eligible"])
        self.assertEqual(data509["deleted_bytes"], 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
