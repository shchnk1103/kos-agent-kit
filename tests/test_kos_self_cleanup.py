#!/usr/bin/env python3
"""CLEANUP-STAGE-6 acceptance tests for the employee self-service cleanup.

Each acceptance point has its own class:

  identity isolation · dry-run · pause/resume · idempotent repeat calls ·
  yield on high load and low space · manifest with per-item SHA-256 ·
  recovery after an interrupted run · badge release after the cleanup.

All fixtures are temporary directories; nothing outside them is read or written.
"""

import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
import unittest.mock
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import kos_self_cleanup as ksc  # noqa: E402

TOOL = SCRIPTS / "kos_self_cleanup.py"
BOARD = SCRIPTS / "kos_board.py"


def _run(args, cwd=None):
    env = os.environ.copy()
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    return subprocess.run([sys.executable, str(TOOL)] + args, capture_output=True,
                          text=True, env=env, cwd=cwd)


def _old(path: Path, days: float = 30.0) -> None:
    stamp = time.time() - days * 86400
    os.utime(path, (stamp, stamp))


def build_scratch(root: Path) -> Path:
    """A scratch tree with deletable residue and protected material."""
    (root / "__pycache__").mkdir(parents=True)
    (root / "__pycache__" / "mod.cpython-312.pyc").write_bytes(b"cache")
    (root / "tmp").mkdir()
    (root / "tmp" / "build.log").write_text("log\n", encoding="utf-8")
    (root / "tmp" / "same.bin").write_bytes(b"dup")
    (root / "tmp" / "same-copy.bin").write_bytes(b"dup")
    (root / "old-scratch.txt").write_text("old\n", encoding="utf-8")
    (root / "reports").mkdir()
    (root / "reports" / "mock-r1.md").write_text("PASS\n", encoding="utf-8")
    (root / "fixtures").mkdir()
    (root / "fixtures" / "fixture.bin").write_bytes(b"fixture")
    (root / "save.patch").write_text("patch\n", encoding="utf-8")
    (root / "evidence").mkdir()
    (root / "evidence" / "release.json").write_text("{}\n", encoding="utf-8")
    (root / "Source.swift").write_text("// source\n", encoding="utf-8")
    (root / "ROADMAP.md").write_text("roadmap\n", encoding="utf-8")
    (root / "CURRENT.json").write_text("{}\n", encoding="utf-8")
    (root / "fresh-notes.txt").write_text("just now\n", encoding="utf-8")
    for name in ("old-scratch.txt", "save.patch", "Source.swift", "ROADMAP.md",
                 "CURRENT.json", "fixtures/fixture.bin", "evidence/release.json",
                 "reports/mock-r1.md"):
        _old(root / name)
    _old(root / "tmp" / "same.bin")
    _old(root / "tmp" / "same-copy.bin")
    _old(root / "__pycache__" / "mod.cpython-312.pyc")
    return root


def rel_set(paths, root: Path):
    return sorted(os.path.relpath(p, root) for p in paths if os.path.exists(p))


class RegisterAndIdentityTests(unittest.TestCase):
    def test_register_rejects_a_second_identity(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.assertEqual(ksc.register("T-A", "B-1", str(root), None)["task_id"], "T-A")
            with self.assertRaises(ValueError):
                ksc.register("T-B", "B-2", str(root), None)
            proc = _run(["register", "--task-id", "T-B", "--batch-id", "B-2",
                         "--scratch-root", str(root)])
            self.assertEqual(proc.returncode, 2)

    def test_two_batches_only_clean_their_own_scratch(self):
        with tempfile.TemporaryDirectory() as tmp:
            a = build_scratch(Path(tmp) / "a")
            b = build_scratch(Path(tmp) / "b")
            _run(["register", "--task-id", "T-A", "--batch-id", "B-A", "--scratch-root", str(a)])
            _run(["register", "--task-id", "T-B", "--batch-id", "B-B", "--scratch-root", str(b)])
            proc = _run(["run", "--execute", "--state-dir", str(ksc.state_dir_for(str(a))),
                         "--max-load", "1e9", "--min-free-gib", "0"])
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            # A's cache residue is gone, A's protected files stay
            self.assertFalse((a / "__pycache__").exists())
            self.assertTrue((a / "reports" / "mock-r1.md").exists())
            # B is completely untouched
            self.assertTrue((b / "__pycache__" / "mod.cpython-312.pyc").exists())
            self.assertTrue((b / "old-scratch.txt").exists())
            self.assertTrue((b / "reports" / "mock-r1.md").exists())


class DryRunTests(unittest.TestCase):
    def test_plan_deletes_nothing_and_writes_a_manifest(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = build_scratch(Path(tmp))
            ksc.register("T-DRY", "B-1", str(root), None)
            proc = _run(["plan", "--state-dir", str(ksc.state_dir_for(str(root))), "--json"])
            self.assertEqual(proc.returncode, 0, proc.stderr)
            data = json.loads(proc.stdout)
            self.assertTrue(data["dry_run"])
            self.assertGreater(data["items"], 0)
            self.assertGreater(data["protected"], 0)
            self.assertGreater(data["skipped"], 0)
            self.assertTrue(os.path.exists(data["manifest"]))
            self.assertTrue((root / "__pycache__").exists())


class ManifestTests(unittest.TestCase):
    def test_manifest_carries_identity_sizes_and_sha256(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = build_scratch(Path(tmp))
            ksc.register("T-MAN", "B-1", str(root), str(root / "wt"))
            state_dir = ksc.state_dir_for(str(root))
            proc = _run(["run", "--execute", "--state-dir", state_dir,
                         "--max-load", "1e9", "--min-free-gib", "0", "--json"])
            self.assertEqual(proc.returncode, 0, proc.stderr)
            manifest = json.loads(Path(json.loads(proc.stdout)["manifest"]).read_text(encoding="utf-8"))
            self.assertEqual(manifest["task_id"], "T-MAN")
            self.assertEqual(manifest["batch_id"], "B-1")
            self.assertEqual(manifest["item_count"], len(manifest["items"]))
            self.assertEqual(manifest["total_bytes"], sum(i["bytes"] for i in manifest["items"]))
            for item in manifest["items"]:
                self.assertRegex(item["sha256"], r"^[0-9a-f]{64}$")
                self.assertTrue(item["reason"])
            log = (Path(state_dir) / "cleanup-log.jsonl").read_text(encoding="utf-8").splitlines()
            records = [json.loads(l) for l in log]
            self.assertTrue(any(r.get("action") == "delete" and r.get("task_id") == "T-MAN"
                                for r in records))


class ProtectionTests(unittest.TestCase):
    def test_reports_sources_fixtures_patches_evidence_roadmap_and_fresh_files_survive(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = build_scratch(Path(tmp))
            ksc.register("T-PROT", "B-1", str(root), None)
            proc = _run(["run", "--execute", "--state-dir", str(ksc.state_dir_for(str(root))),
                         "--max-load", "1e9", "--min-free-gib", "0"])
            self.assertEqual(proc.returncode, 0, proc.stderr)
            survivors = [
                root / "reports" / "mock-r1.md", root / "Source.swift",
                root / "fixtures" / "fixture.bin", root / "save.patch",
                root / "evidence" / "release.json", root / "ROADMAP.md",
                root / "CURRENT.json", root / "fresh-notes.txt",
                root / ksc.STATE_DIRNAME / "registration.json",
            ]
            for path in survivors:
                self.assertTrue(path.exists(), "must survive: %s" % path)
            self.assertFalse((root / "__pycache__").exists())
            self.assertFalse((root / "old-scratch.txt").exists())


class PauseResumeTests(unittest.TestCase):
    def test_pause_then_resume_finishes_the_remainder(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = build_scratch(Path(tmp))
            ksc.register("T-PAUSE", "B-1", str(root), None)
            state_dir = ksc.state_dir_for(str(root))
            self.assertEqual(_run(["pause", "--state-dir", state_dir]).returncode, 0)
            first = _run(["run", "--execute", "--state-dir", state_dir,
                          "--max-load", "1e9", "--min-free-gib", "0"])
            self.assertEqual(first.returncode, 4, first.stdout + first.stderr)
            state = json.loads(Path(state_dir, "state.json").read_text(encoding="utf-8"))
            self.assertEqual(state["status"], "paused")
            self.assertTrue((root / "__pycache__").exists())

            self.assertEqual(_run(["resume", "--state-dir", state_dir]).returncode, 0)
            second = _run(["run", "--execute", "--state-dir", state_dir,
                           "--max-load", "1e9", "--min-free-gib", "0"])
            self.assertEqual(second.returncode, 0, second.stdout + second.stderr)
            self.assertFalse((root / "__pycache__").exists())
            self.assertFalse((root / "old-scratch.txt").exists())


class IdempotencyTests(unittest.TestCase):
    def test_second_run_deletes_nothing_and_keeps_both_manifests(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = build_scratch(Path(tmp))
            ksc.register("T-IDEM", "B-1", str(root), None)
            state_dir = ksc.state_dir_for(str(root))
            first = _run(["run", "--execute", "--state-dir", state_dir,
                          "--max-load", "1e9", "--min-free-gib", "0", "--json"])
            self.assertEqual(first.returncode, 0, first.stderr)
            manifests_after_first = sorted(os.listdir(Path(state_dir) / "manifests"))
            second = _run(["run", "--execute", "--state-dir", state_dir,
                           "--max-load", "1e9", "--min-free-gib", "0", "--json"])
            self.assertEqual(second.returncode, 0, second.stderr)
            self.assertEqual(json.loads(second.stdout)["deleted"], 0)
            manifests_after_second = sorted(os.listdir(Path(state_dir) / "manifests"))
            self.assertTrue(set(manifests_after_first) < set(manifests_after_second))
            log = (Path(state_dir) / "cleanup-log.jsonl").read_text(encoding="utf-8")
            deletes = len([l for l in log.splitlines() if '"action": "delete"' in l])
            self.assertEqual(deletes, json.loads(first.stdout)["deleted"])


class YieldTests(unittest.TestCase):
    def test_high_load_yields_and_records_the_point(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = build_scratch(Path(tmp))
            ksc.register("T-Y1", "B-1", str(root), None)
            state_dir = ksc.state_dir_for(str(root))
            proc = _run(["run", "--execute", "--state-dir", state_dir,
                         "--max-load", "0.000001", "--min-free-gib", "0"])
            self.assertEqual(proc.returncode, 3, proc.stdout + proc.stderr)
            self.assertIn("yield_high_load", proc.stdout)
            state = json.loads(Path(state_dir, "state.json").read_text(encoding="utf-8"))
            self.assertEqual(state["status"], "paused")
            self.assertIn("yield_high_load", state["last_yield"])
            # nothing was half-deleted: the tree is intact
            self.assertTrue((root / "__pycache__").exists())

    def test_low_space_yields(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = build_scratch(Path(tmp))
            ksc.register("T-Y2", "B-1", str(root), None)
            proc = _run(["run", "--execute", "--state-dir", ksc.state_dir_for(str(root)),
                         "--max-load", "1e9", "--min-free-gib", "1e9"])
            self.assertEqual(proc.returncode, 3, proc.stdout + proc.stderr)
            self.assertIn("yield_low_space", proc.stdout)


class InterruptionRecoveryTests(unittest.TestCase):
    def test_rerun_after_a_crash_continues_without_double_deleting(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = build_scratch(Path(tmp))
            ksc.register("T-REC", "B-1", str(root), None)
            state_dir = Path(ksc.state_dir_for(str(root)))
            # simulate a crash: a previous run deleted one candidate and stopped
            (root / "old-scratch.txt").unlink()
            (state_dir / "state.json").write_text(json.dumps(
                {"status": "running", "cursor": 1, "deleted": [str(root / "old-scratch.txt")],
                 "last_yield": None, "last_manifest": None}), encoding="utf-8")
            before = len((state_dir / "cleanup-log.jsonl").read_text(encoding="utf-8").splitlines()) \
                if (state_dir / "cleanup-log.jsonl").exists() else 0
            proc = _run(["run", "--execute", "--state-dir", str(state_dir),
                         "--max-load", "1e9", "--min-free-gib", "0"])
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertFalse((root / "__pycache__").exists())
            self.assertTrue((root / "reports" / "mock-r1.md").exists())
            lines = (state_dir / "cleanup-log.jsonl").read_text(encoding="utf-8").splitlines()
            records = [json.loads(l) for l in lines]
            self.assertFalse(any(r.get("action") == "error" for r in records))
            self.assertGreaterEqual(len(lines), before)
            self.assertTrue(list((state_dir / "manifests").glob("*.json")))


class BadgeReleaseAfterCleanupTests(unittest.TestCase):
    def test_cleanup_then_release_with_own_claim_id_is_verified(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = build_scratch(Path(tmp) / "scratch")
            state = Path(tmp) / "state"
            (state / "KOS-ROLES-001" / "roles").mkdir(parents=True)
            (state / "KOS-ROLES-001" / "BOARD.md").write_text(
                "# 岗位牌子\n| 名字 | 牌子 | 任务 | 更新时间 | 备注 |\n|---|---|---|---|---|\n"
                "| Alice | 空闲 |  |  |  |\n", encoding="utf-8")
            (state / "KOS-ROLES-001" / "roles" / "ROSTER.md").write_text(
                "# 名册\n\n| 名字 | 角色 | 当前担任者 | 角色卡 |\n|---|---|---|---|\n"
                "| Alice | Executor（代码） | Tester | a.md |\n", encoding="utf-8")
            claim = subprocess.run([sys.executable, str(BOARD), "claim", "--role",
                                    "Executor（代码）", "--task", "T-BADGE",
                                    "--emit-claim-id", "--work-dir", str(state)],
                                   capture_output=True, text=True)
            self.assertEqual(claim.returncode, 0, claim.stderr)
            claim_id = claim.stdout.split("CLAIM_ID:")[1].strip().split()[0]

            _run(["register", "--task-id", "T-BADGE", "--batch-id", "B-1",
                  "--scratch-root", str(root)])
            self.assertEqual(_run(["run", "--execute", "--state-dir",
                                   ksc.state_dir_for(str(root)), "--max-load", "1e9",
                                   "--min-free-gib", "0"]).returncode, 0)

            release = subprocess.run([sys.executable, str(BOARD), "set", "Alice", "idle",
                                      "T-BADGE", "--claim-id", claim_id,
                                      "--work-dir", str(state)],
                                     capture_output=True, text=True)
            self.assertEqual(release.returncode, 0, release.stderr)
            audit = subprocess.run([sys.executable, str(BOARD), "audit", "--json",
                                    "--work-dir", str(state)], capture_output=True, text=True)
            self.assertEqual(audit.returncode, 0, audit.stdout + audit.stderr)
            self.assertEqual(json.loads(audit.stdout)["unverified"], 0)


class NestedProtectionTests(unittest.TestCase):
    """F1: a protected file nested under a cache directory must survive and be itemised."""

    def test_protected_files_inside_build_dir_survive_and_are_manifested(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "build" / "reports").mkdir(parents=True)
            (root / "build" / "fixtures").mkdir(parents=True)
            (root / "build" / "reports" / "r1.md").write_text("PASS\n", encoding="utf-8")
            (root / "build" / "save.patch").write_text("patch\n", encoding="utf-8")
            (root / "build" / "fixtures" / "f.bin").write_bytes(b"fixture")
            (root / "build" / "obj.o").write_bytes(b"obj")
            (root / "stale.txt").write_text("stale\n", encoding="utf-8")
            for rel in ("build/reports/r1.md", "build/save.patch",
                        "build/fixtures/f.bin", "build/obj.o", "stale.txt"):
                _old(root / rel)
            ksc.register("T-NEST", "B-1", str(root), None)
            proc = _run(["run", "--execute", "--state-dir", str(ksc.state_dir_for(str(root))),
                         "--max-load", "1e9", "--min-free-gib", "0", "--json"])
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            out = json.loads(proc.stdout)
            # the nested protected files are still there; the cache file is gone
            for rel in ("build/reports/r1.md", "build/save.patch", "build/fixtures/f.bin"):
                self.assertTrue((root / rel).exists(), "must survive: %s" % rel)
            self.assertFalse((root / "build" / "obj.o").exists())
            self.assertFalse((root / "stale.txt").exists())
            manifest = json.loads(Path(out["manifest"]).read_text(encoding="utf-8"))
            skipped = {item["path"]: item["reason"] for item in manifest["skipped"]}
            self.assertEqual(set(skipped),
                             {"build/reports/r1.md", "build/save.patch", "build/fixtures/f.bin"})
            self.assertEqual(skipped["build/reports/r1.md"], "protected_dir")
            self.assertEqual(skipped["build/save.patch"], "protected_suffix")
            self.assertEqual(skipped["build/fixtures/f.bin"], "protected_dir")
            item_paths = {os.path.relpath(i["path"], str(root)) for i in manifest["items"]}
            self.assertNotIn("build/reports/r1.md", item_paths)
            text = Path(out["manifest"][:-5] + ".txt").read_text(encoding="utf-8")
            self.assertIn("SKIP  protected_dir  build/reports/r1.md", text)

    def test_clean_cache_dir_files_are_deleted_and_the_empty_dir_is_pruned(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "dd" / "sub").mkdir(parents=True)
            (root / "dd" / "sub" / "a.o").write_bytes(b"a")
            (root / "dd" / "x.log").write_text("log\n", encoding="utf-8")
            _old(root / "dd" / "sub" / "a.o")
            _old(root / "dd" / "x.log")
            ksc.register("T-PRUNE", "B-1", str(root), None)
            proc = _run(["run", "--execute", "--state-dir", str(ksc.state_dir_for(str(root))),
                         "--max-load", "1e9", "--min-free-gib", "0", "--json"])
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertFalse((root / "dd").exists())
            self.assertGreater(json.loads(proc.stdout)["pruned_dirs"], 0)


class AbortTests(unittest.TestCase):
    """F2: abort is implemented and must stop with exit 5 and zero deletions."""

    def test_abort_control_stops_with_exit_5_and_zero_deletions(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = build_scratch(Path(tmp))
            ksc.register("T-ABORT", "B-1", str(root), None)
            state_dir = ksc.state_dir_for(str(root))
            self.assertEqual(_run(["abort", "--state-dir", state_dir]).returncode, 0)
            proc = _run(["run", "--execute", "--state-dir", state_dir,
                         "--max-load", "1e9", "--min-free-gib", "0"])
            self.assertEqual(proc.returncode, 5, proc.stdout + proc.stderr)
            self.assertIn("ABORTED: 0 item(s) deleted", proc.stdout)
            state = json.loads(Path(state_dir, "state.json").read_text(encoding="utf-8"))
            self.assertEqual(state["status"], "aborted")
            self.assertTrue((root / "__pycache__" / "mod.cpython-312.pyc").exists())
            self.assertTrue((root / "old-scratch.txt").exists())
            log = (Path(state_dir) / "cleanup-log.jsonl").read_text(encoding="utf-8")
            self.assertNotIn('"action": "delete"', log)
            self.assertIn('"action": "abort"', log)


class DeleteErrorTests(unittest.TestCase):
    """F3: a delete-time OSError is logged and the run continues with the rest."""

    def test_delete_os_error_is_logged_and_the_run_continues(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "a.o").write_bytes(b"a")
            (root / "b.o").write_bytes(b"b")
            _old(root / "a.o")
            _old(root / "b.o")
            ksc.register("T-ERR", "B-1", str(root), None)
            state_dir = ksc.state_dir_for(str(root))
            real_remove = os.remove
            failed = []

            def flaky_remove(path, *args, **kwargs):
                if os.path.basename(str(path)) == "a.o" and not failed:
                    failed.append(path)
                    raise OSError("simulated EACCES")
                return real_remove(path, *args, **kwargs)

            with unittest.mock.patch("os.remove", side_effect=flaky_remove):
                rc = ksc.run(state_dir, execute=True, batch_size=25, max_load=1e9,
                             min_free_gib=0.0, stale_days=7.0, json_out=False)
            self.assertEqual(rc, 0)
            self.assertTrue(failed, "the simulated OSError was not triggered")
            self.assertTrue((root / "a.o").exists())
            self.assertFalse((root / "b.o").exists())
            records = [json.loads(line) for line in
                       Path(state_dir, "cleanup-log.jsonl").read_text(encoding="utf-8").splitlines()]
            self.assertTrue(any(r.get("action") == "error" and r["path"].endswith("a.o")
                                for r in records))
            self.assertTrue(any(r.get("action") == "delete" and r["path"].endswith("b.o")
                                for r in records))


class PilotBindingAndPathGuardTests(unittest.TestCase):
    def test_forbidden_scratch_roots_and_traversal_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            for bad in (
                os.path.join(tmp, "PM-LOG", "sub"),
                os.path.join(tmp, "reports"),
                os.path.join(tmp, "instructions"),
                os.path.join(tmp, "worktree"),
                os.path.join(tmp, "a", "..", "b"),
            ):
                with self.assertRaises(ValueError):
                    ksc.register("T-1", "B-1", bad, None)

    def test_plan_manifest_hash_binding_and_mismatch_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            scratch = os.path.join(tmp, "scratch")
            os.makedirs(scratch, exist_ok=True)
            stale = os.path.join(scratch, "old.tmp")
            with open(stale, "w", encoding="utf-8") as fh:
                fh.write("temp")
            old = time.time() - 10 * 86400
            os.utime(stale, (old, old))

            reg = ksc.register("T-PILOT", "B-1", scratch, None)
            state_dir = ksc.state_dir_for(scratch)
            rc = ksc.run(state_dir, execute=False, batch_size=5, max_load=999.0,
                         min_free_gib=0.0, stale_days=1.0)
            self.assertEqual(rc, 0)
            state = ksc._read_json(os.path.join(state_dir, "state.json"))
            plan_path = state["last_manifest"]
            self.assertTrue(os.path.isfile(plan_path + ".sha256"))
            good_sha = ksc._sha256_file(plan_path)

            # Hash mismatch must fail closed.
            with self.assertRaises(ValueError):
                ksc.run(state_dir, execute=True, batch_size=5, max_load=999.0,
                        min_free_gib=0.0, stale_days=1.0,
                        plan_manifest=plan_path, plan_manifest_sha256="0" * 64)
            self.assertTrue(os.path.isfile(stale))

            # Matching hash succeeds and records binding in execute manifest.
            rc_exec = ksc.run(state_dir, execute=True, batch_size=5, max_load=999.0,
                              min_free_gib=0.0, stale_days=1.0,
                              plan_manifest=plan_path, plan_manifest_sha256=good_sha)
            self.assertEqual(rc_exec, 0)
            self.assertFalse(os.path.isfile(stale))
            exec_state = ksc._read_json(os.path.join(state_dir, "state.json"))
            exec_manifest = ksc._read_json(exec_state["last_manifest"])
            self.assertEqual(exec_manifest["plan_manifest_sha256"], good_sha)


if __name__ == "__main__":
    unittest.main()
