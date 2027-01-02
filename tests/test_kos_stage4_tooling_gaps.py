#!/usr/bin/env python3
"""CLEANUP-STAGE-4 regression tests for four KOS tooling gaps.

Each class covers one gap and includes a case that shows the pre-fix state
would have been accepted (the "before red" evidence) next to the new refusal.

  1. inputs.sha256 self-hash   (kos_inputs_manifest.py)
  2. proxy badge release       (kos_board.py claim ledger + audit)
  3. batch state conflicts     (kos_batch_state_audit.py)
  4. dispatch preflight        (kos_dispatch_preflight.py + kos_block.sh --preflight)

All fixtures are temporary directories; no live KOS state is read or written.
"""

import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import kos_batch_state_audit as kba  # noqa: E402
import kos_board  # noqa: E402
import kos_dispatch_preflight as kdp  # noqa: E402
import kos_inputs_manifest as kim  # noqa: E402

BOARD = SCRIPTS / "kos_board.py"
PREFLIGHT = SCRIPTS / "kos_dispatch_preflight.py"
INPUTS_MANIFEST = SCRIPTS / "kos_inputs_manifest.py"
BATCH_AUDIT = SCRIPTS / "kos_batch_state_audit.py"
BLOCK_SH = SCRIPTS / "kos_block.sh"


def _run(args, env_extra=None, cwd=None):
    env = os.environ.copy()
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    if env_extra:
        env.update(env_extra)
    return subprocess.run(args, capture_output=True, text=True, env=env, cwd=cwd)


# ---------------------------------------------------------------- shared fixtures

def make_work_dir(path: Path) -> Path:
    """Minimal board root: KOS-ROLES-001/BOARD.md + roles/ROSTER.md."""
    roles = path / "KOS-ROLES-001"
    (roles / "roles").mkdir(parents=True, exist_ok=True)
    names = [("Alice", "Executor（代码）"), ("Bob", "Executor（代码）"), ("Quinn", "Quality")]
    board = ["# 岗位牌子", "| 名字 | 牌子 | 任务 | 更新时间 | 备注 |", "|---|---|---|---|---|"]
    for name, _role in names:
        board.append("| %s | 空闲 |  |  |  |" % name)
    (roles / "BOARD.md").write_text("\n".join(board) + "\n", encoding="utf-8")
    roster = ["# 名册（测试用）", "", "| 名字 | 角色 | 当前担任者 | 角色卡 |", "|---|---|---|---|"]
    for name, role in names:
        roster.append("| %s | %s | Tester | %s.md |" % (name, role, name))
    (roles / "roles" / "ROSTER.md").write_text("\n".join(roster) + "\n", encoding="utf-8")
    return path


def _claim(work_dir: Path, task: str, role: str = "Executor（代码）"):
    proc = _run([sys.executable, str(BOARD), "claim", "--role", role, "--task", task,
                 "--emit-claim-id", "--work-dir", str(work_dir)])
    claim_id = ""
    match = re.search(r"CLAIM_ID:\s*([0-9a-f]+)", proc.stdout)
    if match:
        claim_id = match.group(1)
    return proc, claim_id


def _board_text(work_dir: Path) -> str:
    return (work_dir / "KOS-ROLES-001" / "BOARD.md").read_text(encoding="utf-8")


def _set(work_dir: Path, name: str, mode: str, task: str, extra=None):
    return _run([sys.executable, str(BOARD), "set", name, mode, task,
                 "--work-dir", str(work_dir)] + (extra or []))


# ---------------------------------------------------------------- 1. self-hash manifest

class InputsManifestSelfHashTests(unittest.TestCase):
    def test_self_hash_line_is_reported_and_shasum_would_fail(self):
        """Before the guard a self line shipped; shasum -c can never pass it."""
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            (d / "a.md").write_text("alpha\n", encoding="utf-8")
            manifest = d / "inputs.sha256"
            assert kim.generate_manifest(str(manifest), [str(d / "a.md")]) == []
            original = manifest.read_text(encoding="utf-8")
            # a self-hash line, exactly what shasum would write for the manifest
            self_line = "%s  inputs.sha256\n" % kim._sha256(str(manifest))
            manifest.write_text(original + self_line, encoding="utf-8")

            # the old world: shasum -c fails
            shasum = _run(["shasum", "-a", "256", "-c", "inputs.sha256"], cwd=str(d))
            self.assertNotEqual(shasum.returncode, 0)

            # the new guard names the problem in plain words
            problems = kim.check_manifest(str(manifest))
            self.assertEqual([p["kind"] for p in problems], ["self_hash"])
            self.assertIn("cannot contain its own SHA-256", problems[0]["message"])
            proc = _run([sys.executable, str(INPUTS_MANIFEST), "check", str(manifest)])
            self.assertEqual(proc.returncode, 1)
            self.assertIn("SELF-HASH", proc.stderr)

    def test_generate_refuses_to_list_the_manifest_itself(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            (d / "a.md").write_text("alpha\n", encoding="utf-8")
            manifest = d / "inputs.sha256"
            problems = kim.generate_manifest(str(manifest), [str(d / "a.md"), str(manifest)])
            self.assertEqual([p["kind"] for p in problems], ["self_hash"])
            self.assertFalse(manifest.exists())
            proc = _run([sys.executable, str(INPUTS_MANIFEST), "generate", str(manifest),
                         str(d / "a.md"), str(manifest)])
            self.assertEqual(proc.returncode, 2)
            self.assertIn("SELF-HASH", proc.stderr)
            self.assertFalse(manifest.exists())

    def test_generate_round_trip_verifies_with_shasum(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            (d / "a.md").write_text("alpha\n", encoding="utf-8")
            (d / "b.md").write_text("beta\n", encoding="utf-8")
            manifest = d / "inputs.sha256"
            proc = _run([sys.executable, str(INPUTS_MANIFEST), "generate", str(manifest),
                         str(d / "a.md"), str(d / "b.md")])
            self.assertEqual(proc.returncode, 0, proc.stderr)
            check = _run(["shasum", "-a", "256", "-c", "inputs.sha256"], cwd=str(d))
            self.assertEqual(check.returncode, 0, check.stdout + check.stderr)
            ok = _run([sys.executable, str(INPUTS_MANIFEST), "check", str(manifest)])
            self.assertEqual(ok.returncode, 0, ok.stderr)

    def test_duplicate_and_malformed_are_problems(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            (d / "a.md").write_text("alpha\n", encoding="utf-8")
            digest = kim._sha256(str(d / "a.md"))
            manifest = d / "inputs.sha256"
            manifest.write_text(
                "%s  a.md\n%s  a.md\nnot-a-hash a.md\n" % (digest, digest),
                encoding="utf-8")
            kinds = [p["kind"] for p in kim.check_manifest(str(manifest))]
            self.assertEqual(kinds, ["duplicate", "malformed"])


# ---------------------------------------------------------------- 2. proxy badge release audit

class BadgeReleaseAuditTests(unittest.TestCase):
    def test_claim_issues_claim_id_and_verified_release_passes_audit(self):
        with tempfile.TemporaryDirectory() as tmp:
            wd = make_work_dir(Path(tmp))
            proc, claim_id = _claim(wd, "T-STAGE4-1")
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertIn("CLAIMED: Alice", proc.stdout)
            self.assertRegex(claim_id, r"^[0-9a-f]{32}$")

            done = _set(wd, "Alice", "idle", "T-STAGE4-1", ["--claim-id", claim_id])
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertNotIn("AUDIT-WARNING", done.stderr)
            self.assertIn("| Alice | 空闲 |", _board_text(wd))

            audit = _run([sys.executable, str(BOARD), "audit", "--json", "--work-dir", str(wd)])
            self.assertEqual(audit.returncode, 0, audit.stdout + audit.stderr)
            data = json.loads(audit.stdout)
            self.assertEqual((data["claims"], data["releases"], data["verified"], data["unverified"]),
                             (1, 1, 1, 0))

    def test_release_with_wrong_claim_id_is_denied(self):
        with tempfile.TemporaryDirectory() as tmp:
            wd = make_work_dir(Path(tmp))
            proc, _claim_id = _claim(wd, "T-STAGE4-2")
            self.assertEqual(proc.returncode, 0, proc.stderr)

            bad = _set(wd, "Alice", "idle", "T-STAGE4-2", ["--claim-id", "deadbeef" * 4])
            self.assertEqual(bad.returncode, 2)
            self.assertIn("DENIED", bad.stderr)
            self.assertIn("| Alice | 工作中 | T-STAGE4-2 |", _board_text(wd))

    def test_release_without_claim_id_is_flagged_as_unverified(self):
        """Before: set idle silently accepted a proxy release. After: audit flags it."""
        with tempfile.TemporaryDirectory() as tmp:
            wd = make_work_dir(Path(tmp))
            proc, _claim_id = _claim(wd, "T-STAGE4-3")
            self.assertEqual(proc.returncode, 0, proc.stderr)

            # proxy release: another name, no claim_id
            proxy = _set(wd, "Bob", "idle", "T-STAGE4-3", ["--audit-warning"])
            self.assertEqual(proxy.returncode, 0)
            self.assertIn("AUDIT-WARNING", proxy.stderr)
            self.assertIn("no --claim-id", proxy.stderr)

            audit = _run([sys.executable, str(BOARD), "audit", "--work-dir", str(wd)])
            self.assertEqual(audit.returncode, 1)
            self.assertIn("release_without_claim_id", audit.stdout)
            audit_json = _run([sys.executable, str(BOARD), "audit", "--json", "--work-dir", str(wd)])
            self.assertEqual(audit_json.returncode, 1)
            data = json.loads(audit_json.stdout)
            self.assertEqual(data["unverified"], 1)
            self.assertEqual(data["unverified_releases"][0]["name"], "Bob")
            self.assertEqual(data["unverified_releases"][0]["reason"], "unknown_claim")

    def test_someone_elses_claim_id_is_denied(self):
        with tempfile.TemporaryDirectory() as tmp:
            wd = make_work_dir(Path(tmp))
            proc, alice_claim = _claim(wd, "T-STAGE4-4")
            self.assertEqual(proc.returncode, 0, proc.stderr)
            bad = _set(wd, "Bob", "idle", "T-STAGE4-4", ["--claim-id", alice_claim])
            self.assertEqual(bad.returncode, 2)
            self.assertIn("DENIED", bad.stderr)


# ---------------------------------------------------------------- 3. batch state audit

class BatchStateAuditTests(unittest.TestCase):
    @staticmethod
    def _write_current(dirpath: Path, **overrides):
        data = {
            "schema": 2, "task_id": dirpath.name, "revision": 1, "state": "READY_TO_DISPATCH",
            "claimed_by": None, "claim_id": None, "badge_claimed_by": None,
            "package_path": str(dirpath / "pkg.md"), "package_sha256": "",
            "params_path": str(dirpath / "params.txt"), "params_sha256": "",
            "authorization_path": str(dirpath / "auth.md"), "authorization_sha256": "",
        }
        data.update(overrides)
        (dirpath / "CURRENT.json").write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        return data

    def _mk_dir(self, root: Path, name: str):
        d = root / name
        d.mkdir(parents=True)
        (d / "pkg.md").write_text("pkg %s\n" % name, encoding="utf-8")
        (d / "params.txt").write_text("params\n", encoding="utf-8")
        (d / "auth.md").write_text("auth\n", encoding="utf-8")
        return d

    def _current(self, d: Path):
        return self._write_current(
            d, package_sha256=kim._sha256(str(d / "pkg.md")),
            params_sha256=kim._sha256(str(d / "params.txt")),
            authorization_sha256=kim._sha256(str(d / "auth.md")))

    def test_clean_batch_is_ok(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ("T-A", "T-B"):
                d = self._mk_dir(root, name)
                self._current(d)
            report = kba.audit(str(root))
            self.assertTrue(report["ok"], report["conflicts"])
            self.assertEqual(report["checked"], 2)
            proc = _run([sys.executable, str(BATCH_AUDIT), "--task-root", str(root)])
            self.assertEqual(proc.returncode, 0)

    def test_packet_rewritten_after_dispatch_is_a_conflict(self):
        """Before: an overwritten packet passed every check. After: conflict reported."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            d = self._mk_dir(root, "T-OVER")
            self._current(d)
            (d / "pkg.md").write_text("pkg T-OVER\n# overwritten by another session\n",
                                      encoding="utf-8")
            report = kba.audit(str(root))
            self.assertFalse(report["ok"])
            kinds = [c["kind"] for c in report["conflicts"]]
            self.assertEqual(kinds, ["packet_modified_after_dispatch"])
            proc = _run([sys.executable, str(BATCH_AUDIT), "--task-root", str(root)])
            self.assertEqual(proc.returncode, 1)
            self.assertIn("CONFLICT packet_modified_after_dispatch", proc.stdout)

    def test_duplicate_task_id_across_directories(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            d1 = self._mk_dir(root, "T-DUP-1")
            d2 = self._mk_dir(root, "T-DUP-2")
            self._write_current(d1, task_id="T-DUP", package_sha256=kim._sha256(str(d1 / "pkg.md")),
                                params_sha256=kim._sha256(str(d1 / "params.txt")),
                                authorization_sha256=kim._sha256(str(d1 / "auth.md")))
            self._write_current(d2, task_id="T-DUP", package_sha256=kim._sha256(str(d2 / "pkg.md")),
                                params_sha256=kim._sha256(str(d2 / "params.txt")),
                                authorization_sha256=kim._sha256(str(d2 / "auth.md")))
            kinds = sorted({c["kind"] for c in kba.audit(str(root))["conflicts"]})
            self.assertIn("duplicate_task_id", kinds)
            self.assertIn("task_id_dir_mismatch", kinds)

    def test_claim_identity_mismatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            d = self._mk_dir(root, "T-CLAIM")
            self._write_current(d, state="CLAIMED", claimed_by="Alice",
                                badge_claimed_by="Bob",
                                package_sha256=kim._sha256(str(d / "pkg.md")),
                                params_sha256=kim._sha256(str(d / "params.txt")),
                                authorization_sha256=kim._sha256(str(d / "auth.md")))
            kinds = [c["kind"] for c in kba.audit(str(root))["conflicts"]]
            self.assertEqual(kinds, ["claim_identity_mismatch"])


# ---------------------------------------------------------------- 4. dispatch preflight

class DispatchPreflightTests(unittest.TestCase):
    def _task_dir(self, root: Path, name: str):
        d = root / name
        (d / "reports").mkdir(parents=True)
        return d

    def test_free_seat_clean_task_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            wd = make_work_dir(root / "state")
            td = self._task_dir(root, "T-PF-1")
            report = kdp.preflight("T-PF-1", "Executor（代码）", task_dir=str(td),
                                   work_dir=str(wd))
            self.assertTrue(report["ok"], report["reasons"])
            self.assertEqual(report["checks"]["free_seats"], ["Alice", "Bob"])
            proc = _run([sys.executable, str(PREFLIGHT), "--task-id", "T-PF-1",
                         "--role", "Executor（代码）", "--task-dir", str(td),
                         "--work-dir", str(wd)])
            self.assertEqual(proc.returncode, 0)

    def test_no_free_seat_refuses(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            wd = make_work_dir(root / "state")
            board = wd / "KOS-ROLES-001" / "BOARD.md"
            txt = board.read_text(encoding="utf-8")
            txt = txt.replace("| Alice | 空闲 |  |", "| Alice | 工作中 | OTHER-1 |")
            txt = txt.replace("| Bob | 空闲 |  |", "| Bob | 工作中 | OTHER-2 |")
            board.write_text(txt, encoding="utf-8")
            td = self._task_dir(root, "T-PF-2")
            report = kdp.preflight("T-PF-2", "Executor（代码）", task_dir=str(td),
                                   work_dir=str(wd))
            self.assertFalse(report["ok"])
            self.assertTrue(any("no free seat" in r for r in report["reasons"]))
            proc = _run([sys.executable, str(PREFLIGHT), "--task-id", "T-PF-2",
                         "--role", "Executor（代码）", "--work-dir", str(wd)])
            self.assertEqual(proc.returncode, 1)
            self.assertIn("REFUSED", proc.stderr)

    def test_task_already_claimed_in_current_refuses(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            wd = make_work_dir(root / "state")
            td = self._task_dir(root, "T-PF-3")
            (td / "CURRENT.json").write_text(json.dumps({"state": "CLAIMED", "claimed_by": "Alice"}),
                                             encoding="utf-8")
            report = kdp.preflight("T-PF-3", "Executor（代码）", task_dir=str(td),
                                   work_dir=str(wd))
            self.assertFalse(report["ok"])
            self.assertTrue(any("CLAIMED" in r for r in report["reasons"]))

    def test_terminal_report_refuses_but_running_report_does_not(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            wd = make_work_dir(root / "state")
            td = self._task_dir(root, "T-PF-4")
            (td / "reports" / "wip-r1.md").write_text("WIP notes\n", encoding="utf-8")
            self.assertTrue(kdp.preflight("T-PF-4", "Executor（代码）", task_dir=str(td),
                                          work_dir=str(wd))["ok"])
            (td / "reports" / "pass-r1.md").write_text("PASS\nAlice\n", encoding="utf-8")
            report = kdp.preflight("T-PF-4", "Executor（代码）", task_dir=str(td),
                                   work_dir=str(wd))
            self.assertFalse(report["ok"])
            self.assertTrue(any("terminal report" in r for r in report["reasons"]))

    def test_block_sh_preflight_refuses_without_creating_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            wd = make_work_dir(root / "state")
            td = self._task_dir(root, "T-PF-5")
            (td / "reports" / "done-r1.md").write_text("DONE\n", encoding="utf-8")
            pkg = td / "pkg.md"
            pkg.write_text("# pkg\n", encoding="utf-8")
            auth = td / "auth.md"
            auth.write_text("auth\n", encoding="utf-8")
            params = root / "params.txt"
            block = root / "block.txt"
            proc = _run(["bash", str(BLOCK_SH), "Alice", "step", str(pkg), str(params),
                         str(block), "--task-id", "T-PF-5", "--role", "Executor（代码）",
                         "--task-dir", str(td), "--active-step", "r1",
                         "--auth-path", str(auth), "--updated-by", "Jack",
                         "--build-intent", "none", "--preflight"],
                        env_extra={"KOS_WORK_DIR": str(wd), "KOS_ALLOW_LIVE_WRITE": "1"})
            self.assertEqual(proc.returncode, 4, proc.stdout + proc.stderr)
            self.assertIn("PREFLIGHT REFUSED", proc.stderr)
            self.assertFalse(params.exists())
            self.assertFalse(block.exists())

    def test_block_sh_preflight_allows_when_clear(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            wd = make_work_dir(root / "state")
            td = self._task_dir(root, "T-PF-6")
            pkg = td / "pkg.md"
            pkg.write_text("# pkg\n", encoding="utf-8")
            auth = td / "auth.md"
            auth.write_text("auth\n", encoding="utf-8")
            params = root / "params.txt"
            block = root / "block.txt"
            proc = _run(["bash", str(BLOCK_SH), "Alice", "step", str(pkg), str(params),
                         str(block), "--task-id", "T-PF-6", "--role", "Executor（代码）",
                         "--task-dir", str(td), "--active-step", "r1",
                         "--auth-path", str(auth), "--updated-by", "Jack",
                         "--build-intent", "none", "--preflight"],
                        env_extra={"KOS_WORK_DIR": str(wd), "KOS_ALLOW_LIVE_WRITE": "1"})
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertTrue(params.exists() and block.exists())


if __name__ == "__main__":
    unittest.main()
