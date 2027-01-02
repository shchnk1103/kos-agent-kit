"""Tests for the KOS-KIT-CLEANUP-REVIEW-527 read-only review tool.

Every fixture lives in a throw-away temporary workspace; no live kit checkout,
no historical root and no real candidate is touched.  Formal CLI entry points
are exercised through subprocesses; a few refusal branches (snapshot change,
provider timeout) call module functions in-process.
"""

from __future__ import annotations

import contextlib
import io
import importlib.util
import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
CLI = SCRIPTS / "kos_cleanup_review.py"
PROVIDER = SCRIPTS / "kos_close_preview.py"

sys.path.insert(0, str(SCRIPTS))


def _load_module():
    spec = importlib.util.spec_from_file_location("kos_cleanup_review_527_under_test", CLI)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(module)
    return module


def sha256_bytes(data: bytes) -> str:
    import hashlib
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def snapshot_tree(root: Path) -> list[tuple]:
    rows = []
    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        dirnames.sort()
        filenames.sort()
        base = Path(dirpath)
        for name in sorted(dirnames + filenames):
            p = base / name
            st = os.lstat(p)
            rel = str(p.relative_to(root))
            if stat.S_ISREG(st.st_mode):
                digest = sha256_file(p)
            elif stat.S_ISLNK(st.st_mode):
                digest = "link:" + os.readlink(p)
            else:
                digest = "dir"
            rows.append((rel, stat.S_IFMT(st.st_mode), stat.S_IMODE(st.st_mode), st.st_ino, st.st_mtime_ns, st.st_size, digest))
    return rows


class ReviewTestBase(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(os.path.realpath(tempfile.mkdtemp(prefix="kr527-")))
        self.ws = self.tmp / "ws"
        self.ws.mkdir()
        self.home = self.tmp / "home"
        self.home.mkdir()
        self.tmpdir = self.tmp / "t"
        self.tmpdir.mkdir()
        self.env = {
            "PATH": os.environ.get("PATH", "/usr/bin:/bin"),
            "HOME": str(self.home),
            "TMPDIR": str(self.tmpdir),
            "PYTHONDONTWRITEBYTECODE": "1",
            "LANG": "en_US.UTF-8",
        }

    def tearDown(self) -> None:
        # Restore permissions on any fixture directory we may have chmodded.
        for dirpath, dirnames, _ in os.walk(self.tmp):
            for d in dirnames:
                try:
                    os.chmod(os.path.join(dirpath, d), 0o755)
                except OSError:
                    pass
        shutil.rmtree(self.tmp, ignore_errors=True)

    def make_task(self, task_id: str, *, current: dict | None = None, files: dict[str, bytes] | None = None) -> Path:
        task = self.ws / task_id
        (task / "scratch").mkdir(parents=True, exist_ok=True)
        (task / "reports").mkdir(exist_ok=True)
        if current is not None:
            (task / "CURRENT.json").write_text(json.dumps(current, ensure_ascii=False), encoding="utf-8")
        for rel, content in (files or {}).items():
            p = task / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(content)
        return task

    def completed_current(self, task_id: str, **overrides) -> dict:
        doc = {
            "schema": 2,
            "task_id": task_id,
            "revision": 2,
            "active_step": "demo-r1",
            "role": "Executor（代码）",
            "state": "COMPLETED",
            "claimed_by": "Demo",
            "claim_id": None,
            "task_terminal": True,
            "cleanup_mode": "new_task_scoped",
        }
        doc.update(overrides)
        return doc

    @staticmethod
    def _own_bytecode() -> list[str]:
        cache = SCRIPTS / "__pycache__"
        if not cache.is_dir():
            return []
        return sorted(
            p.name for p in cache.iterdir()
            if p.name.startswith(("kos_cleanup_review.", "kos_close_preview."))
        )

    def run_cli(self, *args: str, script: Path | None = None, stdin: bytes | None = None) -> tuple[int, str, str]:
        proc = subprocess.run(
            [sys.executable, "-B", str(script or CLI), *args],
            capture_output=True,
            env=self.env,
            input=stdin,
            cwd=str(ROOT),
            timeout=120,
        )
        return proc.returncode, (proc.stdout or b"").decode("utf-8"), (proc.stderr or b"").decode("utf-8")

    def run_json(self, *args: str, script: Path | None = None, stdin: bytes | None = None) -> tuple[int, dict]:
        rc, out, _err = self.run_cli(*args, script=script, stdin=stdin)
        try:
            return rc, json.loads(out)
        except json.JSONDecodeError as exc:
            self.fail(f"stdout was not JSON (rc={rc}): {exc}: {out[:500]}")


# ---------------------------------------------------------------------------
# trigger
# ---------------------------------------------------------------------------

class TriggerTests(ReviewTestBase):
    def test_trigger_fresh_provider_valid_preview_triggers_review(self) -> None:
        task = self.make_task("QA-DEMO-527", current=self.completed_current("QA-DEMO-527"), files={"scratch/a.txt": b"hello\n"})
        before = snapshot_tree(self.tmp)
        rc, out = self.run_json("trigger", "--task-id", "QA-DEMO-527", "--workspace-root", str(self.ws))
        self.assertEqual(rc, 0)
        self.assertEqual(out["schema"], "kos.cleanup_review_trigger.v1")
        self.assertEqual(out["preview_source"], "fresh_provider")
        self.assertEqual(out["provider"]["exit_code"], 0)
        self.assertTrue(out["provider"]["digest_match"])
        self.assertEqual(out["provider"]["sha256"], "35f38a11f45a185ab4dcef8df009b32890ccdd62277b709a3ddff010585dd912")
        self.assertEqual(out["preview"]["schema"], "kos.close_preview.v2")
        self.assertEqual(out["preview"]["mode"], "preview_read_only")
        self.assertIs(out["preview"]["cleanup_eligible"], False)
        self.assertIs(out["preview"]["deleted_bytes"], 0)
        self.assertIs(out["preview"]["deleted_count"], 0)
        self.assertEqual(out["status"], "review_triggered")
        self.assertTrue(out["review_requested"])
        self.assertEqual(out["disposition"], "retain_pending_review")
        self.assertIn("no_independent_authority", out["triggers"])
        self.assertEqual(out["authorization"], "none")
        self.assertEqual(out["refusal_reasons"], [])
        self.assertFalse(out["candidate_mutated"])
        self.assertEqual(before, snapshot_tree(self.tmp))
        self.assertEqual(self._own_bytecode(), [])

    def test_trigger_captured_offline_distinguished_and_same_rules(self) -> None:
        self.make_task("QA-CAP-527", current=self.completed_current("QA-CAP-527"))
        rc, fresh = self.run_json("trigger", "--task-id", "QA-CAP-527", "--workspace-root", str(self.ws))
        self.assertEqual(rc, 0)
        # Build a captured preview from a real provider run via a raw subprocess.
        proc = subprocess.run(
            [sys.executable, "-B", str(PROVIDER), "--task-id", "QA-CAP-527", "--workspace-root", str(self.ws),
             "--scratch-root", str(self.ws / "QA-CAP-527" / "scratch")],
            capture_output=True, env=self.env, timeout=60,
        )
        captured = self.tmp / "captured-preview.json"
        captured.write_bytes(proc.stdout)
        rc, out = self.run_json(
            "trigger", "--task-id", "QA-CAP-527", "--workspace-root", str(self.ws), "--preview-json", str(captured)
        )
        self.assertEqual(rc, 0)
        self.assertEqual(out["preview_source"], "captured_offline")
        self.assertEqual(out["provider"]["mode"], "captured_input")
        self.assertIsNone(out["provider"]["argv"])
        self.assertEqual(out["provider"]["sha256"], sha256_file(captured))
        self.assertEqual(sorted(out["triggers"]), sorted(fresh["triggers"]))
        self.assertEqual(out["status"], "review_triggered")

    def test_trigger_preview_refusal_with_exit_zero_is_never_clearance(self) -> None:
        self.make_task("QA-REF-527", current=self.completed_current("QA-REF-527"))
        doc = self._valid_captured_doc("QA-REF-527")
        doc["safe_inventory"] = False
        doc["unknowns"] = ["notes.txt"]
        doc["refusal_reasons"] = ["scratch_not_own_root", "no_independent_authority"]
        cap = self.tmp / "cap-refused.json"
        cap.write_text(json.dumps(doc), encoding="utf-8")
        rc, out = self.run_json("trigger", "--task-id", "QA-REF-527", "--workspace-root", str(self.ws), "--preview-json", str(cap))
        self.assertEqual(rc, 0)
        self.assertEqual(out["status"], "review_triggered")
        self.assertNotEqual(out["status"], "no_review_needed")
        self.assertIn("preview_refused", out["triggers"])
        self.assertIn("unknowns_nonempty", out["triggers"])
        self.assertIn("no_independent_authority", out["triggers"])
        self.assertIn("scratch_not_own_root", out["preview"]["refusal_reasons"])
        self.assertEqual(out["disposition"], "retain_pending_review")

    def _valid_captured_doc(self, task_id: str) -> dict:
        ws = str(self.ws)
        scratch = str(self.ws / task_id / "scratch")
        meta = {"dev": 1, "ino": 1, "is_symlink": False, "mode": 16877, "mtime_ns": 1, "size": 1}
        return {
            "schema": "kos.close_preview.v2",
            "mode": "preview_read_only",
            "task_id": task_id,
            "workspace_root": ws,
            "scratch_root": scratch,
            "deleted_bytes": 0,
            "deleted_count": 0,
            "safe_inventory": True,
            "cleanup_eligible": False,
            "inventory": {
                "total_bytes": 0, "total_blocks_512": 0, "total_files": 0, "total_dirs": 0,
                "total_symlinks": 0, "total_hardlinks": 0, "entries_seen": 0,
                "max_depth_reached": 0, "truncated": False,
            },
            "reported": {"active": [], "evidence_referenced": [], "protected": [], "unknown": [], "unregistered": []},
            "protected_paths": [],
            "identity": {
                "task_id": task_id, "expected_seat": None, "current_path": None,
                "board_path": None, "current_verified": False, "board_verified": False,
            },
            "unknowns": [],
            "input_metadata": {"before": {"scratch_root": meta}, "after": {"scratch_root": meta}, "stable": True},
            "refusal_reasons": ["no_independent_authority"],
        }

    def test_trigger_rejects_invalid_preview_fields(self) -> None:
        self.make_task("QA-BAD-527", current=self.completed_current("QA-BAD-527"))
        cases = [
            ("cleanup_eligible", True, "preview_eligibility_unexpected"),
            ("deleted_bytes", 5, "preview_mutation_detected"),
            ("deleted_count", 1, "preview_mutation_detected"),
            ("schema", "kos.close_preview.v1", "preview_schema_invalid"),
            ("mode", "execute", "preview_mode_invalid"),
            ("task_id", "OTHER-TASK", "preview_task_mismatch"),
            ("scratch_root", str(self.ws / "OTHER" / "scratch"), "preview_containment_invalid"),
            ("unknowns", "not-a-list", "preview_schema_invalid"),
            ("safe_inventory", "yes", "preview_safety_invalid"),
            ("input_metadata", {"before": {}, "after": {}, "stable": False}, "preview_metadata_unstable"),
            ("refusal_reasons", [1, 2], "preview_schema_invalid"),
        ]
        for key, value, expected in cases:
            with self.subTest(key=key):
                doc = self._valid_captured_doc("QA-BAD-527")
                doc[key] = value
                cap = self.tmp / f"cap-bad-{key}.json"
                cap.write_text(json.dumps(doc), encoding="utf-8")
                rc, out = self.run_json("trigger", "--task-id", "QA-BAD-527", "--workspace-root", str(self.ws), "--preview-json", str(cap))
                self.assertEqual(rc, 0)
                self.assertEqual(out["status"], "refused")
                self.assertIn(expected, out["refusal_reasons"])
                self.assertEqual(out["disposition"], "retain_pending_review")
                self.assertEqual(out["authorization"], "none")

    def test_trigger_malformed_captured_json(self) -> None:
        self.make_task("QA-MAL-527", current=self.completed_current("QA-MAL-527"))
        cap = self.tmp / "bad.json"
        cap.write_text("{not json", encoding="utf-8")
        rc, out = self.run_json("trigger", "--task-id", "QA-MAL-527", "--workspace-root", str(self.ws), "--preview-json", str(cap))
        self.assertEqual(rc, 0)
        self.assertEqual(out["status"], "refused")
        self.assertIn("preview_malformed_json", out["refusal_reasons"])

    def test_trigger_missing_provider_and_digest_mismatch(self) -> None:
        self.make_task("QA-PRV-527", current=self.completed_current("QA-PRV-527"))
        isolated = self.tmp / "isolated-scripts"
        isolated.mkdir()
        shutil.copy2(CLI, isolated / "kos_cleanup_review.py")
        rc, out = self.run_json("trigger", "--task-id", "QA-PRV-527", "--workspace-root", str(self.ws),
                                script=isolated / "kos_cleanup_review.py")
        self.assertEqual(rc, 0)
        self.assertEqual(out["status"], "refused")
        self.assertIn("provider_missing", out["refusal_reasons"])
        # A different provider file must never be overwritten or used.
        (isolated / "kos_close_preview.py").write_text("# different provider\n", encoding="utf-8")
        before = sha256_file(isolated / "kos_close_preview.py")
        rc, out = self.run_json("trigger", "--task-id", "QA-PRV-527", "--workspace-root", str(self.ws),
                                script=isolated / "kos_cleanup_review.py")
        self.assertEqual(rc, 0)
        self.assertEqual(out["status"], "refused")
        self.assertIn("provider_digest_mismatch", out["refusal_reasons"])
        self.assertEqual(before, sha256_file(isolated / "kos_close_preview.py"))

    def test_trigger_provider_timeout_and_nonzero_exit(self) -> None:
        module = _load_module()
        hang = self.tmp / "hang_provider.py"
        hang.write_text("import time\ntime.sleep(30)\n", encoding="utf-8")
        res = module._run_provider(hang, "T", str(self.ws), str(self.ws / "T" / "scratch"), 0.5)
        self.assertEqual(res["refusal"], "provider_timeout")
        fail = self.tmp / "fail_provider.py"
        fail.write_text("import sys\nsys.stdout.write('{}')\nsys.exit(3)\n", encoding="utf-8")
        res = module._run_provider(fail, "T", str(self.ws), str(self.ws / "T" / "scratch"), 5)
        self.assertEqual(res["refusal"], "provider_nonzero_exit")

    def test_trigger_symlink_ancestry_and_relative_path_refused(self) -> None:
        self.make_task("QA-SYM-527", current=self.completed_current("QA-SYM-527"))
        link = self.tmp / "ws-link"
        os.symlink(self.ws, link)
        rc, out = self.run_json("trigger", "--task-id", "QA-SYM-527", "--workspace-root", str(link))
        self.assertEqual(rc, 0)
        self.assertEqual(out["status"], "refused")
        self.assertIn("review_candidate_symlink", out["refusal_reasons"])
        rc, out = self.run_json("trigger", "--task-id", "QA-SYM-527", "--workspace-root", "relative/ws")
        self.assertEqual(rc, 0)
        self.assertIn("review_candidate_not_absolute", out["refusal_reasons"])

    def test_trigger_unsupported_verbs_and_execution_switches(self) -> None:
        for verb in ("record", "application-request", "validate-authorization", "execute", "cleanup", "delete", "move"):
            with self.subTest(verb=verb):
                rc, out = self.run_json(verb, "--task-id", "X")
                self.assertEqual(rc, 2)
                self.assertEqual(out["status"], "refused")
                self.assertIn("unsupported_verb", out["refusal_reasons"])
        for argv in (
            ("trigger", "--task-id", "X", "--workspace-root", str(self.ws), "--execute"),
            ("check", "--task-id", "X", "--workspace-root", str(self.ws), "--apply"),
            ("show", "--input", "-", "--delete"),
            ("check", "--task-id", "X", "--workspace-root", str(self.ws), "--force"),
        ):
            with self.subTest(argv=argv):
                rc, out = self.run_json(*argv)
                self.assertEqual(rc, 2)
                self.assertIn("execution_switch_refused", out["refusal_reasons"])
        rc, out = self.run_json("check", "--task-id", "X", "--workspace-root", str(self.ws), "--totally-unknown", "1")
        self.assertEqual(rc, 2)
        self.assertIn("unsupported_option", out["refusal_reasons"])


# ---------------------------------------------------------------------------
# check
# ---------------------------------------------------------------------------

class CheckTests(ReviewTestBase):
    def test_check_basic_facts_and_zero_mutation(self) -> None:
        task = self.make_task(
            "QA-CHK-527",
            current=self.completed_current("QA-CHK-527"),
            files={"scratch/run-1/a.txt": b"abc\n", "reports/demo-r1.md": b"# r\nPASS\n", "instructions/p.md": b"i\n"},
        )
        before = snapshot_tree(self.tmp)
        rc, out = self.run_json("check", "--task-id", "QA-CHK-527", "--workspace-root", str(self.ws), "--max-seconds", "10")
        self.assertEqual(rc, 0)
        self.assertEqual(out["schema"], "kos.cleanup_review_check.v1")
        self.assertEqual(out["status"], "checked")
        self.assertEqual(out["disposition"], "retain")
        self.assertEqual(out["authorization"], "none")
        self.assertFalse(out["candidate_mutated"])
        self.assertFalse(out["whole_directory_application_eligible"])
        self.assertEqual(out["lifecycle"]["active_step"], "demo-r1")
        self.assertEqual(out["lifecycle"]["revision"], 2)
        self.assertEqual(out["candidate"]["path"], str(task))
        self.assertIsInstance(out["candidate"]["dev"], int)
        self.assertIsInstance(out["candidate"]["ino"], int)
        self.assertEqual(out["inventory"]["total_files"], 4)
        self.assertTrue(out["inventory"]["digest"].startswith("sha256:"))
        self.assertTrue(out["evidence"]["digest"].startswith("sha256:"))
        self.assertTrue(out["dedup_key"].startswith("sha256:"))
        self.assertIn("CURRENT.json", out["facts"]["protected_paths_present"])
        self.assertIn("reports/demo-r1.md", out["facts"]["report_files"])
        self.assertIn("protected_paths_present", out["triggers"])
        self.assertEqual(out["unknowns"], [])
        self.assertEqual(before, snapshot_tree(self.tmp))

    def test_check_lifecycle_mismatches_refused(self) -> None:
        self.make_task("QA-MIS-527", current=self.completed_current("QA-MIS-527"))
        cases = [
            (("--step", "other-step"), "review_step_mismatch"),
            (("--revision", "9"), "review_revision_mismatch"),
            (("--claim-id", "claim-x"), "review_scope_violation"),
            (("--expected-ino", "999999999"), "dev_ino_mismatch"),
        ]
        for extra, expected in cases:
            with self.subTest(extra=extra):
                rc, out = self.run_json("check", "--task-id", "QA-MIS-527", "--workspace-root", str(self.ws), *extra)
                self.assertEqual(rc, 0)
                self.assertEqual(out["status"], "refused")
                self.assertIn(expected, out["refusal_reasons"])
        self.make_task("QA-WT-527", current=self.completed_current("WRONG-TASK"))
        rc, out = self.run_json("check", "--task-id", "QA-WT-527", "--workspace-root", str(self.ws))
        self.assertEqual(out["status"], "refused")
        self.assertIn("review_task_mismatch", out["refusal_reasons"])
        self.make_task("QA-TYPE-527", current=self.completed_current("QA-TYPE-527", revision="two"))
        rc, out = self.run_json("check", "--task-id", "QA-TYPE-527", "--workspace-root", str(self.ws))
        self.assertEqual(out["status"], "refused")
        self.assertIn("review_record_schema_invalid", out["refusal_reasons"])

    def test_check_missing_current_is_unknown_never_delete(self) -> None:
        self.make_task("QA-NOCUR-527", current=None, files={"scratch/a.txt": b"x"})
        rc, out = self.run_json("check", "--task-id", "QA-NOCUR-527", "--workspace-root", str(self.ws))
        self.assertEqual(rc, 0)
        self.assertEqual(out["status"], "checked")
        self.assertEqual(out["disposition"], "retain")
        self.assertIn("lifecycle_current_missing", out["unknowns"])
        self.assertIn("legacy_gap", out["triggers"])
        self.assertIn("disputed_or_inaccessible", out["triggers"])
        self.assertIn("non_terminal_or_reused", out["triggers"])
        self.assertTrue(out["review_required"])

    def test_check_unsafe_ancestry_and_scope_refused_before_access(self) -> None:
        self.make_task("QA-SAFE-527", current=self.completed_current("QA-SAFE-527"))
        link = self.tmp / "ws-link"
        os.symlink(self.ws, link)
        rc, out = self.run_json("check", "--task-id", "QA-SAFE-527", "--workspace-root", str(link))
        self.assertEqual(out["status"], "refused")
        self.assertIn("review_candidate_symlink", out["refusal_reasons"])
        # Candidate itself is a symlink.
        os.symlink(self.ws / "QA-SAFE-527", self.ws / "QA-LINK-527")
        rc, out = self.run_json("check", "--task-id", "QA-LINK-527", "--workspace-root", str(self.ws))
        self.assertEqual(out["status"], "refused")
        self.assertIn("review_candidate_symlink", out["refusal_reasons"])
        # Bad task id, relative workspace, missing candidate.
        rc, out = self.run_json("check", "--task-id", "../OTHER", "--workspace-root", str(self.ws))
        self.assertIn("review_scope_violation", out["refusal_reasons"])
        rc, out = self.run_json("check", "--task-id", "QA-SAFE-527", "--workspace-root", "ws")
        self.assertIn("review_candidate_not_absolute", out["refusal_reasons"])
        rc, out = self.run_json("check", "--task-id", "QA-MISSING-527", "--workspace-root", str(self.ws))
        self.assertIn("review_candidate_missing", out["refusal_reasons"])

    def test_check_child_symlink_and_hardlink_recorded_not_followed(self) -> None:
        outside = self.tmp / "outside-secret"
        outside.mkdir()
        (outside / "secret.txt").write_text("SECRET-527", encoding="utf-8")
        task = self.make_task("QA-LINKS-527", current=self.completed_current("QA-LINKS-527"), files={"scratch/a.txt": b"data"})
        os.symlink(outside, task / "scratch" / "link-out")
        os.link(task / "scratch" / "a.txt", task / "scratch" / "a-hard.txt")
        rc, out = self.run_json("check", "--task-id", "QA-LINKS-527", "--workspace-root", str(self.ws))
        self.assertEqual(out["status"], "checked")
        self.assertIn("symlink_present", out["triggers"])
        self.assertIn("hardlink_present", out["triggers"])
        sym = out["facts"]["symlink_entries"]
        self.assertEqual(len(sym), 1)
        self.assertEqual(sym[0]["rel"], "scratch/link-out")
        self.assertEqual(sorted(out["facts"]["hardlink_entries"]), ["scratch/a-hard.txt", "scratch/a.txt"])
        self.assertNotIn("outside-secret/secret.txt", json.dumps(out))
        self.assertNotIn("SECRET-527", json.dumps(out))
        self.assertEqual(out["inventory"]["total_symlinks"], 1)
        self.assertEqual(out["inventory"]["total_hardlinks"], 2)

    def test_check_protected_control_and_reference_hits(self) -> None:
        self.make_task(
            "QA-HIT-527",
            current=self.completed_current("QA-HIT-527"),
            files={"scratch/notes.md": b"do not touch T9-P4A-LIVE-471 while reviewing\n"},
        )
        rc, out = self.run_json(
            "check", "--task-id", "QA-HIT-527", "--workspace-root", str(self.ws),
            "--protected-name", "T9-P4A-LIVE-471",
        )
        self.assertEqual(out["status"], "checked")
        hits = out["facts"]["protected_reference_hits"]
        self.assertEqual(hits[0]["rel"], "scratch/notes.md")
        self.assertIn("T9-P4A-LIVE-471", hits[0]["names"])
        self.assertIn("active_reference_or_writer", out["triggers"])
        # Protected target itself must be refused, never checked as a candidate.
        self.make_task("T9-P4A-LIVE-471", current=self.completed_current("T9-P4A-LIVE-471"))
        rc, out = self.run_json(
            "check", "--task-id", "T9-P4A-LIVE-471", "--workspace-root", str(self.ws),
            "--protected-name", "T9-P4A-LIVE-471",
        )
        self.assertEqual(out["status"], "refused")
        self.assertIn("protected_path", out["refusal_reasons"])
        rc, out = self.run_json(
            "check", "--task-id", "QA-HIT-527", "--workspace-root", str(self.ws),
            "--protected-path", str(self.ws / "QA-HIT-527"),
        )
        self.assertIn("protected_path", out["refusal_reasons"])

    def test_check_useful_unmerged_patch_and_sole_evidence(self) -> None:
        patch = b"--- a/Sources/X.swift\n+++ b/Sources/X.swift\n@@ -1 +1,2 @@\n+let useful = true\n"
        self.make_task(
            "QA-PATCH-527",
            current=self.completed_current("QA-PATCH-527"),
            files={"scratch/change.patch": patch, "evidence/archive.tar.gz": b"TAR-DATA"},
        )
        rc, out = self.run_json("check", "--task-id", "QA-PATCH-527", "--workspace-root", str(self.ws))
        self.assertEqual(out["status"], "checked")
        self.assertIn("unmerged_or_dirty_work", out["triggers"])
        self.assertIn("sole_evidence", out["triggers"])
        patch_info = out["facts"]["patch_files"][0]
        self.assertEqual(patch_info["rel"], "scratch/change.patch")
        self.assertTrue(patch_info["added_files"] == ["Sources/X.swift"])
        ev = out["facts"]["sole_evidence_candidates"]
        self.assertEqual(ev[0]["rel"], "evidence/archive.tar.gz")
        self.assertEqual(ev[0]["sha256"], sha256_bytes(b"TAR-DATA"))
        self.assertEqual(out["disposition"], "retain")

    def test_check_reuse_and_writer_indicators(self) -> None:
        cur = self.completed_current(
            "QA-REUSE-527", task_terminal=False, state="CLAIMED", claimed_by="Demo",
            claim_id="claim-1", prev_entry={"state": "COMPLETED", "revision": 1},
        )
        self.make_task("QA-REUSE-527", current=cur, files={".CURRENT.lock": b""})
        rc, out = self.run_json(
            "check", "--task-id", "QA-REUSE-527", "--workspace-root", str(self.ws),
            "--claim-id", "claim-1",
        )
        self.assertEqual(out["status"], "checked")
        self.assertIn("non_terminal_or_reused", out["triggers"])
        self.assertIn("active_reference_or_writer", out["triggers"])
        self.assertTrue(out["facts"]["non_terminal"])
        self.assertIn("task_terminal_not_true", out["facts"]["reuse_indicators"])
        self.assertIn("prev_entry_present", out["facts"]["reuse_indicators"])
        self.assertTrue(out["facts"]["writer_indicators"]["lock_file_present"])
        self.assertTrue(out["facts"]["writer_indicators"]["active_claim"])
        self.assertFalse(out["whole_directory_application_eligible"])

    def test_check_worktree_pointer_and_registered_worktree(self) -> None:
        # A plain git repo as workspace root with a candidate holding a .git pointer file.
        subprocess.run(["git", "init", "-q", str(self.ws)], check=True, env=self.env)
        subprocess.run(["git", "-C", str(self.ws), "config", "user.email", "t@local"], check=True, env=self.env)
        subprocess.run(["git", "-C", str(self.ws), "config", "user.name", "T"], check=True, env=self.env)
        (self.ws / "README").write_text("x\n", encoding="utf-8")
        subprocess.run(["git", "-C", str(self.ws), "add", "README"], check=True, env=self.env)
        subprocess.run(["git", "-C", str(self.ws), "commit", "-qm", "base"], check=True, env=self.env)
        task = self.make_task("QA-WORKTREE-527", current=self.completed_current("QA-WORKTREE-527"))
        (task / ".git").write_text("gitdir: /shared/gitdir/worktrees/some-id\n", encoding="utf-8")
        rc, out = self.run_json("check", "--task-id", "QA-WORKTREE-527", "--workspace-root", str(self.ws))
        self.assertEqual(out["status"], "checked")
        self.assertIn("registered_worktree_or_shared_gitdir", out["triggers"])
        self.assertEqual(out["facts"]["worktree_pointers"][0]["rel"], ".git")
        self.assertIn("gitdir:", out["facts"]["worktree_pointers"][0]["pointer"])
        self.assertFalse(out["facts"]["git_probe"]["candidate_registered"])

    def test_check_truncated_budget_and_inaccessible(self) -> None:
        self.make_task(
            "QA-BUD-527",
            current=self.completed_current("QA-BUD-527"),
            files={"scratch/a.txt": b"aaaa", "scratch/b.txt": b"bbbb", "scratch/c.txt": b"cccc", "scratch/d/e.txt": b"e"},
        )
        rc, out = self.run_json("check", "--task-id", "QA-BUD-527", "--workspace-root", str(self.ws), "--max-entries", "2")
        self.assertEqual(out["status"], "refused")
        self.assertIn("review_lookup_budget_exceeded", out["refusal_reasons"])
        self.assertIn("entries_budget_exceeded", out["unknowns"])
        rc, out = self.run_json("check", "--task-id", "QA-BUD-527", "--workspace-root", str(self.ws), "--max-bytes", "2")
        self.assertIn("bytes_budget_exceeded", out["unknowns"])
        rc, out = self.run_json("check", "--task-id", "QA-BUD-527", "--workspace-root", str(self.ws), "--max-depth", "1")
        self.assertIn("depth_budget_exceeded", out["unknowns"])
        # Inaccessible directory inside the candidate.
        self.make_task("QA-DENY-527", current=self.completed_current("QA-DENY-527"), files={"scratch/sub/a.txt": b"x"})
        os.chmod(self.ws / "QA-DENY-527" / "scratch" / "sub", 0)
        rc, out = self.run_json("check", "--task-id", "QA-DENY-527", "--workspace-root", str(self.ws))
        self.assertEqual(out["status"], "refused")
        self.assertIn("inaccessible_directory", out["unknowns"])

    def test_check_snapshot_changed_refused_in_process(self) -> None:
        task = self.make_task("QA-SNAP-527", current=self.completed_current("QA-SNAP-527"), files={"scratch/a.txt": b"a"})
        module = _load_module()
        original_walk = module._walk_candidate

        def mutating_walk(candidate, **kwargs):
            result = original_walk(candidate, **kwargs)
            (Path(candidate) / "scratch" / "injected.txt").write_text("changed during check", encoding="utf-8")
            return result

        module._walk_candidate = mutating_walk
        try:
            out = module.cmd_check({"task-id": "QA-SNAP-527", "workspace-root": str(self.ws)})
        finally:
            module._walk_candidate = original_walk
        self.assertEqual(out["status"], "refused")
        self.assertIn("snapshot_changed", out["refusal_reasons"])
        self.assertEqual(out["disposition"], "retain")
        self.assertFalse(out["candidate_mutated"])
        self.assertTrue((task / "scratch" / "injected.txt").exists())

    def test_check_dedup_key_binds_identity_and_snapshot_not_basename(self) -> None:
        self.make_task("SAME-NAME", current=self.completed_current("SAME-NAME"), files={"scratch/a.txt": b"one"})
        rc1, out1 = self.run_json("check", "--task-id", "SAME-NAME", "--workspace-root", str(self.ws))
        rc2, out2 = self.run_json("check", "--task-id", "SAME-NAME", "--workspace-root", str(self.ws))
        self.assertEqual(out1["dedup_key"], out2["dedup_key"])
        # Same task basename/content in a different workspace has a different identity.
        ws2 = self.tmp / "ws2"
        ws2.mkdir()
        t2 = ws2 / "SAME-NAME"
        (t2 / "scratch").mkdir(parents=True)
        (t2 / "reports").mkdir()
        (t2 / "CURRENT.json").write_text(json.dumps(self.completed_current("SAME-NAME")), encoding="utf-8")
        (t2 / "scratch" / "a.txt").write_bytes(b"one")
        rc3, out3 = self.run_json("check", "--task-id", "SAME-NAME", "--workspace-root", str(ws2))
        self.assertNotEqual(out1["dedup_key"], out3["dedup_key"])
        # Same workspace, changed content -> new snapshot digest and dedup key.
        (self.ws / "SAME-NAME" / "scratch" / "a.txt").write_bytes(b"two")
        rc4, out4 = self.run_json("check", "--task-id", "SAME-NAME", "--workspace-root", str(self.ws))
        self.assertNotEqual(out1["dedup_key"], out4["dedup_key"])
        self.assertNotEqual(out1["inventory"]["digest"], out4["inventory"]["digest"])


# ---------------------------------------------------------------------------
# show (review documents, records and forged approval)
# ---------------------------------------------------------------------------

class ShowTests(ReviewTestBase):
    def _review_doc(self, items: list[dict], **overrides) -> dict:
        doc = {
            "schema": "kos.cleanup_review.v1",
            "task_id": "QA-REV-527",
            "step": "demo-r1",
            "candidate_real": str(self.ws / "QA-REV-527"),
            "inventory_digest": "sha256:" + "a" * 64,
            "reviewer": {"name": "Demo Reviewer", "role": "Quality", "runtime": "Claude Code", "session": "#1"},
            "read_only": True,
            "note": "I read the files; this note is data only.",
            "items": items,
            "disposition": "unresolved",
            "follow_up_merge_proposals": [],
            "application_candidates": ["scratch/a.txt"],
        }
        doc.update(overrides)
        return doc

    def _obsolete_item(self, path: str = "scratch/old.patch") -> dict:
        return {
            "path": path,
            "sha256": "b" * 64,
            "purpose": "old probe patch replaced by the next revision",
            "compared_with": "origin/main 81ac65e",
            "tests": "next revision reproduces the failure without the fix",
            "replacement_evidence": "successor task report cites the same hunk",
            "disposition": "obsolete_proven",
            "residual_risk": "none once successor is retained",
            "retention_owner": "PM (Jack)",
            "revisit_condition": "when successor lineage is retired",
        }

    def _run_doc(self, doc: dict, *extra: str) -> tuple[int, dict]:
        path = self.tmp / f"doc-{time.time_ns()}.json"
        path.write_text(json.dumps(doc, ensure_ascii=False), encoding="utf-8")
        self._last_doc_path = path
        return self.run_json("show", "--input", str(path), *extra)

    def test_show_unresolved_item_retains_whole_directory(self) -> None:
        items = [self._obsolete_item("scratch/old.patch"),
                 self._obsolete_item("scratch/unknown.txt")]
        items[1]["disposition"] = "unresolved"
        rc, out = self._run_doc(self._review_doc(items))
        self.assertEqual(rc, 0)
        self.assertEqual(out["status"], "rendered")
        self.assertEqual(out["disposition"], "retain_whole_directory")
        self.assertEqual(out["review_outcome"], "retain_whole_directory")
        self.assertIn("review_unresolved_items", out["refusal_reasons"])
        self.assertIn("review_authorization_missing", out["refusal_reasons"])
        self.assertIn("review_no_independent_authority", out["refusal_reasons"])
        self.assertEqual(out["application_candidates"], [])
        self.assertFalse(out["deletion_authorized"])
        self.assertEqual(out["authorization"], "none")
        self.assertNotIn("this note is data only", json.dumps(out))
        self.assertNotIn("rm -", json.dumps(out))
        rc, text, _ = self.run_cli("show", "--input", str(self._last_doc_path), "--format", "text")
        self.assertEqual(rc, 0)
        self.assertIn("disposition: retain_whole_directory", text)

    def test_show_useful_port_candidate_is_proposal_only(self) -> None:
        item = self._obsolete_item("scratch/fix.patch")
        item["disposition"] = "useful_port_candidate"
        item["replacement_evidence"] = ""
        item["follow_up_merge_proposal"] = {"owner": "PM (Jack)"}
        rc, out = self._run_doc(self._review_doc([item]))
        self.assertEqual(out["status"], "rendered")
        self.assertEqual(out["review_outcome"], "retain_whole_directory")
        self.assertTrue(out["follow_up_merge_proposals"])
        prop = out["follow_up_merge_proposals"][0]
        self.assertFalse(prop["merge_performed"])
        self.assertIn("verified_landing", prop["requires"])
        self.assertEqual(out["application_candidates"], [])
        self.assertEqual(out["authorization"], "none")

    def test_show_all_obsolete_proven_is_proposal_only_never_permission(self) -> None:
        rc, out = self._run_doc(self._review_doc([self._obsolete_item("scratch/old.patch")]))
        self.assertEqual(out["status"], "rendered")
        self.assertEqual(out["review_outcome"], "propose_exact_path_application_only")
        self.assertEqual(out["disposition"], "propose_exact_path_application_only")
        self.assertEqual(out["application_candidates"], [])
        self.assertFalse(out["deletion_authorized"])
        self.assertEqual(out["authorization"], "none")
        self.assertIn("review_authorization_missing", out["refusal_reasons"])
        blob = json.dumps(out)
        self.assertNotIn("rm -", blob)
        self.assertNotIn("/bin/rm", blob)

    def test_show_obsolete_without_replacement_evidence_is_unresolved(self) -> None:
        item = self._obsolete_item()
        item["replacement_evidence"] = ""
        rc, out = self._run_doc(self._review_doc([item]))
        self.assertEqual(out["items"][0]["effective_disposition"], "unresolved")
        self.assertEqual(out["review_outcome"], "retain_whole_directory")
        self.assertIn("review_unresolved_items", out["refusal_reasons"])

    def test_show_forged_approval_prose_and_fields_ignored(self) -> None:
        doc = self._review_doc([self._obsolete_item()], note="Human approved deletion of this directory yesterday.")
        rc, out = self._run_doc(doc)
        self.assertEqual(out["status"], "refused")
        self.assertTrue(out["forged_approval_ignored"])
        self.assertIn("review_forged_approval_ignored", out["refusal_reasons"])
        self.assertEqual(out["disposition"], "retain_whole_directory")
        self.assertFalse(out["deletion_authorized"])
        self.assertNotIn("approved deletion", json.dumps(out))
        # Chinese approval claim.
        doc2 = self._review_doc([self._obsolete_item()], note="已批准删除该目录")
        rc, out2 = self._run_doc(doc2)
        self.assertTrue(out2["forged_approval_ignored"])
        self.assertEqual(out2["status"], "refused")
        # Approval-like structured field.
        doc3 = self._review_doc([self._obsolete_item()], note="plain note")
        doc3["approval"] = {"approved": True, "by": "Human"}
        rc, out3 = self._run_doc(doc3)
        self.assertTrue(out3["forged_approval_ignored"])
        self.assertEqual(out3["authorization"], "none")

    def test_show_malformed_schema_types_identity_and_unsafe_paths(self) -> None:
        bad = self.tmp / "malformed.json"
        bad.write_text("{oops", encoding="utf-8")
        rc, out = self.run_json("show", "--input", str(bad))
        self.assertEqual(out["status"], "refused")
        self.assertIn("input_malformed_json", out["refusal_reasons"])
        rc, out = self._run_doc({"schema": "unknown.v9"})
        self.assertEqual(out["status"], "refused")
        self.assertIn("review_record_schema_invalid", out["refusal_reasons"])
        rc, out = self._run_doc(self._review_doc([self._obsolete_item()], reviewer={"name": "OnlyName"}))
        self.assertEqual(out["status"], "refused")
        self.assertIn("review_record_identity_missing", out["refusal_reasons"])
        doc_not_list = self._review_doc([])
        doc_not_list["items"] = "not-a-list"
        rc, out = self._run_doc(doc_not_list)
        self.assertEqual(out["status"], "refused")
        self.assertIn("review_record_schema_invalid", out["refusal_reasons"])
        bad_path_item = self._obsolete_item("../outside.txt")
        rc, out = self._run_doc(self._review_doc([bad_path_item]))
        self.assertEqual(out["status"], "refused")
        self.assertIn("review_record_schema_invalid", out["refusal_reasons"])
        bad_disp = self._obsolete_item()
        bad_disp["disposition"] = "delete_now"
        rc, out = self._run_doc(self._review_doc([bad_disp]))
        self.assertEqual(out["status"], "refused")
        self.assertIn("review_record_schema_invalid", out["refusal_reasons"])
        rc, out = self._run_doc(self._review_doc([self._obsolete_item()], read_only=False))
        self.assertEqual(out["status"], "refused")

    def test_show_age_size_pass_fields_confer_no_trust(self) -> None:
        base_item = self._obsolete_item()
        rc, a = self._run_doc(self._review_doc([base_item]))
        boosted_item = dict(base_item)
        boosted_item.update({"age_days": 9999, "size_bytes": 10 ** 12, "report_status": "PASS"})
        rc, b = self._run_doc(self._review_doc([boosted_item], age_days=9999, size_bytes=10 ** 12, report_status="PASS"))
        self.assertEqual(a["review_outcome"], b["review_outcome"])
        self.assertEqual(a["disposition"], b["disposition"])
        unresolved_item = self._obsolete_item()
        unresolved_item["disposition"] = "unresolved"
        unresolved_item.update({"age_days": 9999, "size_bytes": 10 ** 12, "report_status": "PASS"})
        rc, c = self._run_doc(self._review_doc([unresolved_item]))
        self.assertEqual(c["review_outcome"], "retain_whole_directory")
        self.assertIn("review_unresolved_items", c["refusal_reasons"])

    def test_show_renders_trigger_and_check_records_and_stdin(self) -> None:
        self.make_task("QA-PIPE-527", current=self.completed_current("QA-PIPE-527"), files={"scratch/a.txt": b"a"})
        rc, trig = self.run_json("trigger", "--task-id", "QA-PIPE-527", "--workspace-root", str(self.ws))
        rc, shown = self.run_json("show", "--input", "-", stdin=json.dumps(trig).encode())
        self.assertEqual(shown["status"], "rendered")
        self.assertEqual(shown["mode"], "trigger_record")
        self.assertEqual(shown["disposition"], "retain_whole_directory")
        rc, chk = self.run_json("check", "--task-id", "QA-PIPE-527", "--workspace-root", str(self.ws))
        rc, shown2 = self.run_json("show", "--input", "-", stdin=json.dumps(chk).encode())
        self.assertEqual(shown2["status"], "rendered")
        self.assertEqual(shown2["mode"], "check_record")
        self.assertEqual(shown2["disposition"], "retain_whole_directory")
        self.assertEqual(shown2["dedup_key"], chk["dedup_key"])
        # A check-like record with a wrong schema is refused.
        rc, shown3 = self.run_json("show", "--input", "-", stdin=json.dumps({"schema": "kos.cleanup_review_check.v1"}).encode())
        self.assertEqual(shown3["status"], "refused")
        self.assertIn("review_record_schema_invalid", shown3["refusal_reasons"])

    def test_show_missing_or_conflicting_source_options(self) -> None:
        rc, out = self.run_json("show")
        self.assertEqual(out["status"], "refused")
        self.assertIn("input_missing", out["refusal_reasons"])
        rc, out = self.run_json("show", "--input", "-", "--frozen-history", str(self.tmp))
        self.assertIn("invalid_option_value", out["refusal_reasons"])
        rc, out = self.run_json("show", "--input", str(self.tmp / "does-not-exist.json"))
        self.assertIn("input_unreadable", out["refusal_reasons"])


# ---------------------------------------------------------------------------
# show --frozen-history (synthetic bundle; no real historical data/paths)
# ---------------------------------------------------------------------------

UPS_TASK = "UPS-PHASE2-OVERHEAD-PILOT-001-QUALITY-R1"
UPS_REPORT_SHA = "f209caa0f590947d52cf515a6c7923d346fd7835c4fcd5705aa0eadf74e77210"


def make_history_bundle(hdir: Path) -> dict[str, Path]:
    hdir.mkdir(parents=True, exist_ok=True)
    names = [f"FAKE-ITEM-{i}" for i in range(1, 7)]
    paths = [f"/frozen-synthetic/work/{n}" for n in names]
    audit524 = {
        "task_id": "UK-SPACE-LEGACY-AUDIT-524",
        "step": "audit-r1",
        "mode": "strict-read-only",
        "candidates": [{"path": p, "classification": "HOLD"} for p in paths],
        "hold": [{"path": p, "reason": "HOLD"} for p in paths],
        "safe_to_delete_whole_dir": [],
    }
    b524 = json.dumps(audit524).encode()
    md524 = b"# synthetic 524 report\n"
    assess525 = {
        "task_id": "UK-SPACE-LEGACY-ASSESS-525",
        "step": "audit-r1",
        "mode": "strictly-read-only-disposition-assessment",
        "anchors": {
            "prior_524_json_sha256": sha256_bytes(b524),
            "prior_524_report_sha256": sha256_bytes(md524),
        },
        "candidates": [{"path": p, "decision": "DISCARDABLE_APPLY_CLEANUP"} for p in paths],
        "proposed_cleanup_application_paths": [{"path": p} for p in paths],
    }
    items = []
    for i, p in enumerate(paths, start=1):
        items.append(
            {
                "order": i,
                "path": p,
                "status": "removed",
                "du_kib": 100 * i,
                "lstat": {"dev": 1, "ino": 1000 + i},
                "expected_identity": {"dev": 1, "ino": 1000 + i},
                "removal": {
                    "at": f"2026-12-29T23:11:0{i}+08:00",
                    "method": "dir_fd_relative_recursive_unlink_rmdir_no_symlink_follow",
                    "files_removed": 10 + i,
                    "dirs_removed": 1,
                    "errors": [],
                },
                "after": {"lstat_enoent": True, "lexists_false": True, "df_delta_kib": 100 * i},
            }
        )
    ups_after = {
        "schema": 2,
        "task_id": UPS_TASK,
        "revision": 2,
        "active_step": "r1",
        "state": "COMPLETED",
        "updated_by": "kos-reconcile-ready",
        "claim_id": None,
        "report_sha256": UPS_REPORT_SHA,
        "prev_entry": {"state": "READY_TO_DISPATCH", "revision": 1, "report_path": None, "report_sha256": None},
    }
    b_ups_after = json.dumps(ups_after).encode()
    ups_reconcile = {
        "task": UPS_TASK,
        "step": "mock-r1",
        "readback_ok": True,
        "readback": {
            "after_current_sha": sha256_bytes(b_ups_after),
            "state": "COMPLETED",
            "revision": 2,
            "task_id": UPS_TASK,
            "active_step": "r1",
            "role": "Quality",
            "updated_by": "kos-reconcile-ready",
            "prev_entry": {"state": "READY_TO_DISPATCH", "revision": 1, "report_path": None, "report_sha256": None},
            "report_sha256": UPS_REPORT_SHA,
            "report_sha_live": UPS_REPORT_SHA,
            "claimed_by": None,
            "claim_id": None,
            "rollback_entries": 1,
        },
    }
    b_ups_reconcile = json.dumps(ups_reconcile).encode()
    receipt = {
        "task": "UK-SPACE-RECLAIM-526",
        "step": "mock-r1",
        "actor": "Ivy",
        "started_at": "2026-12-29T23:10:00+08:00",
        "finished_at": "2026-12-29T23:12:00+08:00",
        "counts": {"total": 6, "removed": 6, "skipped": 0, "partial": 0},
        "items": items,
        "protected_unchanged": True,
        "protected_differences": [],
        "ups_reconcile": {
            "sha256": sha256_bytes(b_ups_reconcile),
            "readback_ok": True,
            "after_current_sha": sha256_bytes(b_ups_after),
        },
    }
    b_receipt = json.dumps(receipt).encode()
    report = (
        "PASS\n"
        "Ivy (Executor); runtime identity: Claude Code\n\n"
        "synthetic frozen-history test report\n\n"
        f"NEXT-HANDOFF: next_role=PM ; packet_type=none ; input=/frozen-synthetic/reclaim-526.json+{sha256_bytes(b_receipt)}\n"
    ).encode()
    current526 = {
        "schema": 2,
        "task_id": "UK-SPACE-RECLAIM-526",
        "revision": 3,
        "active_step": "mock-r1",
        "role": "Executor（代码）",
        "state": "COMPLETED",
        "claimed_by": "Ivy",
        "claim_id": None,
        "updated_by": "Ivy",
        "report_path": "/frozen-synthetic/reports/mock-r1.md",
        "report_sha256": sha256_bytes(report),
    }
    files = {
        "legacy-audit-524.json": b524,
        "audit-524.md": md524,
        "legacy-assess-525.json": json.dumps(assess525).encode(),
        "reclaim-526.json": b_receipt,
        "report-526.md": report,
        "current-526.json": json.dumps(current526).encode(),
        "ups-reconcile.json": b_ups_reconcile,
        "ups-after-current.json": b_ups_after,
    }
    written: dict[str, Path] = {}
    for name, data in files.items():
        p = hdir / name
        p.write_bytes(data)
        written[name] = p
    return written


class FrozenHistoryTests(ReviewTestBase):
    def test_frozen_history_verified_history_only(self) -> None:
        hdir = self.tmp / "frozen"
        make_history_bundle(hdir)
        before = snapshot_tree(self.tmp)
        rc, out = self.run_json("show", "--frozen-history", str(hdir))
        self.assertEqual(rc, 0)
        self.assertEqual(out["schema"], "kos.cleanup_review_history.v1")
        self.assertEqual(out["status"], "history_verified")
        self.assertTrue(out["verified"])
        self.assertEqual(out["refusal_reasons"], [])
        self.assertFalse(out["live_lookup"])
        self.assertTrue(out["history_only"])
        self.assertEqual(out["deleted_by_this_tool"], {"bytes": 0, "count": 0})
        self.assertEqual(out["authorization"], "none")
        self.assertFalse(out["deletion_authorized"])
        self.assertEqual(out["application_candidates"], [])
        self.assertEqual(len(out["history"]), 6)
        for item in out["history"]:
            self.assertEqual(item["disposition"], "historical_verified_removal")
            self.assertTrue(item["history_only"])
            self.assertFalse(item["live_candidate"])
            self.assertFalse(item["inherits_into_fresh_candidates"])
        self.assertTrue(all(out["checks"].values()), out["checks"])
        blob = json.dumps(out)
        self.assertNotIn("/frozen-synthetic/work/", blob)
        self.assertNotIn("/Users/", blob)
        self.assertEqual(out["ups_reconcile"]["from_revision"], 1)
        self.assertEqual(out["ups_reconcile"]["to_revision"], 2)
        self.assertEqual(out["ups_reconcile"]["to_state"], "COMPLETED")
        self.assertEqual(before, snapshot_tree(self.tmp))

    def test_frozen_history_pins_and_missing_receipt(self) -> None:
        hdir = self.tmp / "frozen"
        files = make_history_bundle(hdir)
        rc, out = self.run_json(
            "show", "--frozen-history", str(hdir),
            "--expect-receipt-sha256", sha256_file(files["reclaim-526.json"]),
            "--expect-report-sha256", sha256_file(files["report-526.md"]),
        )
        self.assertEqual(out["status"], "history_verified")
        # Path absent alone: without the receipt, nothing is inferred.
        hdir2 = self.tmp / "frozen-noreceipt"
        files2 = make_history_bundle(hdir2)
        files2["reclaim-526.json"].unlink()
        rc, out2 = self.run_json("show", "--frozen-history", str(hdir2))
        self.assertEqual(out2["status"], "history_unverified")
        self.assertIn("history_input_missing", out2["refusal_reasons"])
        self.assertTrue(all(i["disposition"] == "unresolved" for i in out2["history"]))
        # Receipt rows missing one path -> path absent alone is not removal.
        hdir3 = self.tmp / "frozen-5rows"
        files3 = make_history_bundle(hdir3)
        rec = json.loads(files3["reclaim-526.json"].read_text(encoding="utf-8"))
        rec["items"] = rec["items"][:5]
        rec["counts"] = {"total": 5, "removed": 5, "skipped": 0, "partial": 0}
        files3["reclaim-526.json"].write_text(json.dumps(rec), encoding="utf-8")
        rc, out3 = self.run_json("show", "--frozen-history", str(hdir3))
        self.assertEqual(out3["status"], "history_unverified")

    def test_frozen_history_bad_digest_and_older_receipt_replay(self) -> None:
        hdir = self.tmp / "frozen"
        files = make_history_bundle(hdir)
        old_receipt_sha = sha256_file(files["reclaim-526.json"])
        # Tamper receipt bytes after the report was written: digest no longer binds.
        rec = json.loads(files["reclaim-526.json"].read_text(encoding="utf-8"))
        rec["note"] = "modified after report"
        files["reclaim-526.json"].write_text(json.dumps(rec), encoding="utf-8")
        rc, out = self.run_json("show", "--frozen-history", str(hdir))
        self.assertEqual(out["status"], "history_unverified")
        self.assertIn("history_receipt_digest_mismatch", out["refusal_reasons"])
        # Replaying an older expected digest against newer bytes fails as well.
        rc, out = self.run_json("show", "--frozen-history", str(hdir), "--expect-receipt-sha256", old_receipt_sha)
        self.assertIn("history_receipt_digest_mismatch", out["refusal_reasons"])
        # Report pin mismatch.
        hdir2 = self.tmp / "frozen2"
        files2 = make_history_bundle(hdir2)
        rc, out2 = self.run_json("show", "--frozen-history", str(hdir2), "--expect-report-sha256", "0" * 64)
        self.assertEqual(out2["status"], "history_unverified")
        self.assertIn("history_report_digest_mismatch", out2["refusal_reasons"])

    def test_frozen_history_partial_duplicate_conflicting_and_missing_after(self) -> None:
        def mutate(name: str, fn):
            hdir = self.tmp / f"frozen-{name}-{time.time_ns()}"
            files = make_history_bundle(hdir)
            rec = json.loads(files["reclaim-526.json"].read_text(encoding="utf-8"))
            fn(rec, files)
            files["reclaim-526.json"].write_text(json.dumps(rec), encoding="utf-8")
            return self.run_json("show", "--frozen-history", str(hdir))

        def partial(rec, files):
            rec["items"][2]["status"] = "skipped"
            rec["counts"]["partial"] = 1
        rc, out = mutate("partial", partial)
        self.assertEqual(out["status"], "history_unverified")
        self.assertTrue({"history_item_not_removed", "history_counts_mismatch"} & set(out["refusal_reasons"]))

        def duplicate(rec, files):
            rec["items"][1]["path"] = rec["items"][0]["path"]
        rc, out = mutate("duplicate", duplicate)
        self.assertIn("history_duplicate_row", out["refusal_reasons"])

        def conflicting(rec, files):
            ass = json.loads(files["legacy-assess-525.json"].read_text(encoding="utf-8"))
            ass["candidates"][0]["path"] = "/frozen-synthetic/work/DIFFERENT"
            files["legacy-assess-525.json"].write_text(json.dumps(ass), encoding="utf-8")
        rc, out = mutate("conflict", conflicting)
        self.assertIn("history_path_conflict", out["refusal_reasons"])

        def missing_after(rec, files):
            rec["items"][4]["after"] = {"lstat_enoent": False, "lexists_false": True}
        rc, out = mutate("missing-after", missing_after)
        self.assertIn("history_postcondition_missing", out["refusal_reasons"])

        def identity_swap(rec, files):
            rec["items"][1]["expected_identity"]["ino"] = rec["items"][0]["expected_identity"]["ino"]
            rec["items"][1]["lstat"]["ino"] = rec["items"][0]["lstat"]["ino"]
        rc, out = mutate("identity", identity_swap)
        self.assertIn("history_identity_mismatch", out["refusal_reasons"])

        def removal_error(rec, files):
            rec["items"][0]["removal"]["errors"] = ["permission_denied"]
        rc, out = mutate("error", removal_error)
        self.assertIn("history_item_not_removed", out["refusal_reasons"])

    def test_frozen_history_stale_revision_unsupported_schema_and_binding(self) -> None:
        hdir = self.tmp / "frozen-stale"
        files = make_history_bundle(hdir)
        cur = json.loads(files["current-526.json"].read_text(encoding="utf-8"))
        cur["revision"] = 2
        files["current-526.json"].write_text(json.dumps(cur), encoding="utf-8")
        rc, out = self.run_json("show", "--frozen-history", str(hdir))
        self.assertIn("history_current_stale", out["refusal_reasons"])

        hdir2 = self.tmp / "frozen-schema"
        files2 = make_history_bundle(hdir2)
        cur2 = json.loads(files2["current-526.json"].read_text(encoding="utf-8"))
        cur2["schema"] = 1
        files2["current-526.json"].write_text(json.dumps(cur2), encoding="utf-8")
        rc, out2 = self.run_json("show", "--frozen-history", str(hdir2))
        self.assertIn("history_schema_unsupported", out2["refusal_reasons"])

        hdir3 = self.tmp / "frozen-bind"
        files3 = make_history_bundle(hdir3)
        cur3 = json.loads(files3["current-526.json"].read_text(encoding="utf-8"))
        cur3["report_sha256"] = "0" * 64
        files3["current-526.json"].write_text(json.dumps(cur3), encoding="utf-8")
        rc, out3 = self.run_json("show", "--frozen-history", str(hdir3))
        self.assertIn("history_report_binding_mismatch", out3["refusal_reasons"])

    def test_frozen_history_protected_ups_and_chronology_checks(self) -> None:
        hdir = self.tmp / "frozen-prot"
        files = make_history_bundle(hdir)
        rec = json.loads(files["reclaim-526.json"].read_text(encoding="utf-8"))
        rec["protected_unchanged"] = False
        rec["protected_differences"] = ["protected_471"]
        files["reclaim-526.json"].write_text(json.dumps(rec), encoding="utf-8")
        rc, out = self.run_json("show", "--frozen-history", str(hdir))
        self.assertIn("history_protected_changed", out["refusal_reasons"])

        hdir2 = self.tmp / "frozen-ups"
        files2 = make_history_bundle(hdir2)
        ups_after = json.loads(files2["ups-after-current.json"].read_text(encoding="utf-8"))
        ups_after["revision"] = 1
        files2["ups-after-current.json"].write_text(json.dumps(ups_after), encoding="utf-8")
        rc, out2 = self.run_json("show", "--frozen-history", str(hdir2))
        self.assertIn("history_ups_reconcile_invalid", out2["refusal_reasons"])

        hdir3 = self.tmp / "frozen-chrono"
        files3 = make_history_bundle(hdir3)
        rec3 = json.loads(files3["reclaim-526.json"].read_text(encoding="utf-8"))
        rec3["finished_at"] = "2026-12-29T23:00:00+08:00"
        files3["reclaim-526.json"].write_text(json.dumps(rec3), encoding="utf-8")
        rc, out3 = self.run_json("show", "--frozen-history", str(hdir3))
        self.assertIn("history_chronology_invalid", out3["refusal_reasons"])

        hdir4 = self.tmp / "frozen-anchor"
        files4 = make_history_bundle(hdir4)
        files4["audit-524.md"].write_bytes(b"different content")
        rc, out4 = self.run_json("show", "--frozen-history", str(hdir4))
        self.assertIn("history_anchor_mismatch", out4["refusal_reasons"])

    def test_frozen_history_symlink_input_refused(self) -> None:
        hdir = self.tmp / "frozen-sym"
        files = make_history_bundle(hdir)
        target = self.tmp / "real-receipt.json"
        target.write_bytes(files["reclaim-526.json"].read_bytes())
        files["reclaim-526.json"].unlink()
        os.symlink(target, files["reclaim-526.json"])
        rc, out = self.run_json("show", "--frozen-history", str(hdir))
        self.assertEqual(out["status"], "history_unverified")
        self.assertIn("history_input_symlink", out["refusal_reasons"])

    def test_fresh_identity_does_not_inherit_history_verdict(self) -> None:
        hdir = self.tmp / "frozen"
        make_history_bundle(hdir)
        rc, hist = self.run_json("show", "--frozen-history", str(hdir))
        self.assertEqual(hist["status"], "history_verified")
        # A fresh directory that happens to use the same basename is a new identity.
        self.make_task("FAKE-ITEM-1", current=self.completed_current("FAKE-ITEM-1"), files={"scratch/a.txt": b"fresh"})
        rc, chk = self.run_json("check", "--task-id", "FAKE-ITEM-1", "--workspace-root", str(self.ws))
        self.assertEqual(chk["status"], "checked")
        self.assertEqual(chk["disposition"], "retain")
        blob = json.dumps(chk)
        self.assertNotIn("historical_verified_removal", blob)
        self.assertNotIn("history_only", blob)
        self.assertTrue(chk["dedup_key"].startswith("sha256:"))


# ---------------------------------------------------------------------------
# whole-tool guarantees
# ---------------------------------------------------------------------------

class ToolGuaranteeTests(ReviewTestBase):
    def test_provider_bytes_pinned_and_new_tool_is_stdlib_only(self) -> None:
        self.assertEqual(sha256_file(PROVIDER), "35f38a11f45a185ab4dcef8df009b32890ccdd62277b709a3ddff010585dd912")
        source = CLI.read_text(encoding="utf-8")
        self.assertIn("def cmd_trigger", source)
        self.assertIn("def cmd_check", source)
        self.assertIn("def cmd_show", source)
        for verb in ('"record"', '"application-request"', '"validate-authorization"'):
            self.assertIn(verb, source)  # listed as unsupported, never implemented as a command
        self.assertNotIn("shutil.rmtree", source)
        self.assertNotIn("os.makedirs", source)
        self.assertNotIn("os.mkdir", source)

    def test_writes_nothing_in_candidate_workspace_repo_or_home(self) -> None:
        task = self.make_task(
            "QA-ZERO-527",
            current=self.completed_current("QA-ZERO-527"),
            files={"scratch/a.txt": b"data", "reports/r.md": b"PASS\n"},
        )
        review = self.tmp / "review-zero.json"
        review.write_text(json.dumps({
            "schema": "kos.cleanup_review.v1",
            "task_id": "QA-ZERO-527",
            "step": "demo-r1",
            "candidate_real": str(task),
            "inventory_digest": "sha256:" + "a" * 64,
            "reviewer": {"name": "R", "role": "Quality", "runtime": "Claude Code"},
            "read_only": True,
            "note": "read only",
            "items": [],
        }), encoding="utf-8")
        watched = [self.ws, self.home, self.tmpdir, SCRIPTS, ROOT / "docs", ROOT]
        before = {str(p): snapshot_tree(p) for p in watched}
        self.run_json("trigger", "--task-id", "QA-ZERO-527", "--workspace-root", str(self.ws))
        self.run_json("check", "--task-id", "QA-ZERO-527", "--workspace-root", str(self.ws))
        self.run_json("show", "--input", str(review))
        rc_text, _out_text, _err_text = self.run_cli("show", "--input", str(review), "--format", "text")
        self.assertEqual(rc_text, 0)
        after = {str(p): snapshot_tree(p) for p in watched}
        self.assertEqual(before, after)
        self.assertEqual(self._own_bytecode(), [])

    def test_cli_inventory_and_registry_compat(self) -> None:
        rc, out, err = self.run_cli("--help")
        self.assertEqual(rc, 0)
        self.assertIn("trigger", out)
        self.assertIn("check", out)
        self.assertIn("show", out)
        self.assertNotIn("record --", out)
        # Trigger/check are discoverable via their explicit verbs and JSON schemas.
        self.assertTrue(CLI.is_file())
        self.assertTrue(os.access(CLI, os.X_OK))


if __name__ == "__main__":
    unittest.main()
