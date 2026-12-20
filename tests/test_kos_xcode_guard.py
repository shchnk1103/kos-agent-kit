#!/usr/bin/env python3
"""Offline tests for kos_xcode_guard, kos_current build_intent, and kos_report_check (KOS-KIT-XCODE-GUARD-006)."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPTS_DIR = Path(__file__).resolve().parents[1] / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import kos_current
import kos_report_check
import kos_xcode_guard as kxg


class KosXcodeGuardTests(unittest.TestCase):
    def test_non_git_scratch_paths_with_spaces_and_single_source_of_settings(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "non git scratch"
            cas = root / "cas dir"
            dd = root / "private dd"
            cfg = kxg.XcodeGuardConfig(
                task_id="T-SPACE-001",
                run_nonce="T-SPACE-001-abc123",
                claim_id="claim-1",
                cas_path=str(cas),
                derived_data_path=str(dd),
                scheme="Universe Keyboard",
                destination="platform=iOS Simulator,id=SIM-1",
            )
            argv = kxg.build_xcodebuild_argv(cfg, ["build-for-testing"])
            self.assertIn("-derivedDataPath", argv)
            self.assertIn(str(dd), argv)
            for s in kxg.canonical_settings(str(cas)):
                self.assertIn(s, argv)

    def test_override_attempts_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            for bad in (
                ["COMPILATION_CACHE_ENABLE_CACHING=NO"],
                ["SWIFT_ENABLE_PREFIX_MAPPING=NO"],
                ["SWIFT_ENABLE_PROJECT_PREFIX_MAPPING=NO"],
                ["-derivedDataPath", "/tmp/shared"],
            ):
                cfg = kxg.XcodeGuardConfig(
                    task_id="T-OVR-001",
                    run_nonce="T-OVR-001-1",
                    claim_id="c1",
                    cas_path=tmp,
                    derived_data_path=tmp,
                    scheme="S",
                    destination="D",
                    extra_args=tuple(bad),
                )
                with self.assertRaises(kxg.GuardError):
                    kxg.build_xcodebuild_argv(cfg, ["test"])

    def test_071_regression_missing_prefix_mapping_and_cas_hits_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            rpath = Path(tmp) / "receipt.json"
            base = {
                "schema_version": 1,
                "task_id": "T-071",
                "run_nonce": "nonce-1",
                "claim_id": "claim-1",
                "status": "PASSED",
                "stop_reason": None,
                "derived_data_path": "/tmp/dd",
                "cas_path": "/tmp/cas",
                # 071 regression: omitted SWIFT_ENABLE_PREFIX_MAPPING & SWIFT_ENABLE_PROJECT_PREFIX_MAPPING
                "effective_settings": [
                    "COMPILATION_CACHE_ENABLE_CACHING=YES",
                    "COMPILATION_CACHE_CAS_PATH=/tmp/cas",
                    "COMPILATION_CACHE_KEEP_CAS_DIRECTORY=YES",
                ],
                "cas_activity": "CONFIRMED_WRITTEN",
                "cas_hits": "UNKNOWN",
            }
            base["receipt_sha256"] = kxg.compute_receipt_digest(base)
            rpath.write_text(json.dumps(base), encoding="utf-8")
            ok, reasons = kxg.validate_build_receipt(rpath, "T-071", "nonce-1", "claim-1", "/tmp/dd", "/tmp/cas")
            self.assertFalse(ok)
            self.assertIn("missing_required_cache_or_prefix_settings", reasons)

            # Claiming CAS hits from size is rejected.
            bad_hits = dict(base)
            bad_hits["effective_settings"] = kxg.canonical_settings("/tmp/cas")
            bad_hits["cas_hits"] = "42"
            bad_hits["receipt_sha256"] = kxg.compute_receipt_digest(bad_hits)
            rpath.write_text(json.dumps(bad_hits), encoding="utf-8")
            ok2, reasons2 = kxg.validate_build_receipt(rpath, "T-071", "nonce-1", "claim-1", "/tmp/dd", "/tmp/cas")
            self.assertFalse(ok2)
            self.assertIn("invalid_cas_hits_claim:42", reasons2)

    def test_dispatch_complete_receipt_enforcement_legacy_and_blocked_upgrade(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "work root"
            task_dir = root / "TASK SPACE 001"
            task_dir.mkdir(parents=True)
            pkg = task_dir / "pkg.md"
            prm = task_dir / "params.txt"
            auth = task_dir / "auth.md"
            for p in (pkg, prm, auth):
                p.write_text("ok\n", encoding="utf-8")

            cas_dir = root / "cas"
            dd_dir = task_dir / "scratch" / "dd"
            cas_dir.mkdir()

            # 1. Legacy non-build task still works with zero build_intent.
            legacy_dir = root / "LEGACY-001"
            legacy_dir.mkdir()
            self.assertEqual(
                kos_current.main([
                    "dispatch", "--task-dir", str(legacy_dir), "--task-id", "LEGACY-001",
                    "--active-step", "s1", "--role", "Exec", "--package-path", str(pkg),
                    "--params-path", str(prm), "--authorization-path", str(auth), "--updated-by", "Jack",
                ]),
                0,
            )
            self.assertEqual(
                kos_current.main([
                    "claim", "--task-dir", str(legacy_dir), "--role", "Exec", "--claimed-by", "Lucy",
                ]),
                0,
            )
            cur_legacy = json.loads((legacy_dir / "CURRENT.json").read_text(encoding="utf-8"))
            self.assertEqual(cur_legacy["build_intent"], {"type": "none", "defaulted": True})
            self.assertEqual(
                kos_current.main([
                    "complete", "--task-dir", str(legacy_dir), "--expect-rev", "2",
                    "--claim-id", cur_legacy["claim_id"], "--updated-by", "Lucy",
                ]),
                0,
            )

            # 2. Declared Xcode task requires typed build intent & generates runnable entry.
            self.assertEqual(
                kos_current.main([
                    "dispatch", "--task-dir", str(task_dir), "--task-id", "TASK-SPACE-001",
                    "--active-step", "r1", "--role", "Exec", "--package-path", str(pkg),
                    "--params-path", str(prm), "--authorization-path", str(auth), "--updated-by", "Jack",
                    "--build-intent", "xcode_test", "--cas-path", str(cas_dir),
                    "--derived-data-path", str(dd_dir), "--scheme", "RimeBridgeTests",
                    "--destination", "platform=iOS Simulator,id=SIM-1",
                ]),
                0,
            )
            cur = json.loads((task_dir / "CURRENT.json").read_text(encoding="utf-8"))
            entry_script = Path(cur["build_intent"]["entry_script_path"])
            self.assertTrue(entry_script.is_file())
            # Claim-bound entry script MUST fail before claim (exit 4).
            self.assertEqual(subprocess.run([str(entry_script)], check=False).returncode, 4)

            self.assertEqual(
                kos_current.main([
                    "claim", "--task-dir", str(task_dir), "--role", "Exec", "--claimed-by", "Lucy",
                ]),
                0,
            )
            cur = json.loads((task_dir / "CURRENT.json").read_text(encoding="utf-8"))
            claim_id = cur["claim_id"]

            # Direct completion without receipt MUST be rejected.
            self.assertEqual(
                kos_current.main([
                    "complete", "--task-dir", str(task_dir), "--expect-rev", "2",
                    "--claim-id", claim_id, "--updated-by", "Lucy",
                ]),
                7,
            )

            # After claim, entry script runs real claim-bound execution and writes a valid receipt.
            self.assertEqual(
                subprocess.run([str(entry_script), "--command-prefix", "echo"], check=False).returncode,
                0,
            )
            # Replayed / stale nonce receipt MUST be rejected.
            stale_receipt = Path(cur["build_intent"]["receipt_path"])
            stale_data = {
                "schema_version": 1,
                "task_id": "TASK-SPACE-001",
                "run_nonce": "stale-nonce",
                "claim_id": claim_id,
                "status": "PASSED",
                "derived_data_path": str(dd_dir),
                "cas_path": str(cas_dir),
                "effective_settings": kxg.canonical_settings(str(cas_dir)),
                "cas_activity": "NO_CHANGE",
                "cas_hits": "UNKNOWN",
            }
            stale_data["receipt_sha256"] = kxg.compute_receipt_digest(stale_data)
            stale_receipt.write_text(json.dumps(stale_data), encoding="utf-8")
            self.assertEqual(
                kos_current.main([
                    "complete", "--task-dir", str(task_dir), "--expect-rev", "2",
                    "--claim-id", claim_id, "--updated-by", "Lucy",
                ]),
                7,
            )
            self.assertEqual(kos_report_check.check_build_receipt(str(task_dir / "CURRENT.json")).status, "MISMATCH")

            # Blocked reporting (upgrade) succeeds even without a passing receipt.
            self.assertEqual(
                kos_current.main([
                    "upgrade", "--task-dir", str(task_dir), "--expect-rev", "2",
                    "--claim-id", claim_id, "--updated-by", "Lucy", "--reason", "blocked_by_disk",
                ]),
                0,
            )

    def test_supervised_process_group_watchdog_stops_only_owned_and_skips_later_phase(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cas = root / "cas"
            dd = root / "dd"
            cas.mkdir()
            dd.mkdir()
            receipt_path = root / "receipt.json"

            # Launch an unrelated sibling process that MUST survive watchdog stop.
            unrelated = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(10)"])
            try:
                cfg = kxg.XcodeGuardConfig(
                    task_id="T-WD-001",
                    run_nonce="T-WD-001-n1",
                    claim_id="c1",
                    cas_path=str(cas),
                    derived_data_path=str(dd),
                    scheme="S",
                    destination="D",
                    min_free_gib=15.0,
                    max_private_dd_bytes=1024,
                    timeout_sec=10.0,
                    poll_interval_sec=0.02,
                )
                fake_runner = [sys.executable, "-c", "import sys, time; time.sleep(5)"]
                receipt = kxg.run_guarded_phases(
                    cfg,
                    phases=[("build", ("build-for-testing",)), ("test", ("test-without-building",))],
                    cwd=root,
                    receipt_path=receipt_path,
                    free_gib_fn=lambda _: 14.0,  # sustained breach
                    dir_bytes_fn=lambda _: 100,
                    command_prefix=fake_runner,
                )
                self.assertEqual(receipt["status"], "FAILED")
                self.assertIn("disk_floor_breached", receipt["stop_reason"])
                self.assertEqual(len(receipt["phases_executed"]), 1)
                self.assertEqual(receipt["phases_skipped_after_stop"], ["test"])
                self.assertIsNone(unrelated.poll(), "Unrelated process must survive owned killpg")
            finally:
                unrelated.terminate()
                unrelated.wait(timeout=5)

    def test_private_dd_breach_timeout_and_happy_path_cas_activity(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cas = root / "cas"
            dd = root / "dd"
            cas.mkdir()
            dd.mkdir()
            cfg = kxg.XcodeGuardConfig(
                task_id="T-HAPPY-001",
                run_nonce="T-HAPPY-001-n1",
                claim_id="c1",
                cas_path=str(cas),
                derived_data_path=str(dd),
                scheme="S",
                destination="D",
                min_free_gib=15.0,
                max_private_dd_bytes=500,
                timeout_sec=0.15,
                poll_interval_sec=0.02,
            )
            # 1. Private DD exceeded stops build and skips test.
            r_dd = kxg.run_guarded_phases(
                cfg,
                phases=[("build", ("build-for-testing",)), ("test", ("test-without-building",))],
                cwd=root,
                receipt_path=root / "r_dd.json",
                free_gib_fn=lambda _: 25.0,
                dir_bytes_fn=lambda p: 1000 if p == dd else 0,
                command_prefix=[sys.executable, "-c", "import time; time.sleep(5)"],
            )
            self.assertEqual(r_dd["status"], "FAILED")
            self.assertIn("private_dd_exceeded", r_dd["stop_reason"])
            self.assertEqual(r_dd["phases_skipped_after_stop"], ["test"])

            # 2. Happy path: immediate exit 0, CAS grows, cas_hits stays UNKNOWN.
            cas_sizes = iter([100, 500])
            r_ok = kxg.run_guarded_phases(
                cfg,
                phases=[("build", ("build-for-testing",)), ("test", ("test-without-building",))],
                cwd=root,
                receipt_path=root / "r_ok.json",
                free_gib_fn=lambda _: 25.0,
                dir_bytes_fn=lambda p: 100 if p == dd else next(cas_sizes, 500),
                command_prefix=[sys.executable, "-c", "import sys; sys.exit(0)"],
            )
            self.assertEqual(r_ok["status"], "PASSED")
            self.assertEqual(r_ok["cas_activity"], "CONFIRMED_WRITTEN")
            self.assertEqual(r_ok["cas_hits"], "UNKNOWN")
            ok_v, reasons = kxg.validate_build_receipt(
                root / "r_ok.json", "T-HAPPY-001", "T-HAPPY-001-n1", "c1", str(dd), str(cas)
            )
            self.assertTrue(ok_v, reasons)

    def test_007_f1_to_f5_probes_and_end_to_end_fake_compiler(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "space root"
            nested_root = root / "nested repo" / "sub pkg"
            task_dir = root / "T-009-E2E"
            nested_root.mkdir(parents=True)
            task_dir.mkdir(parents=True)
            pkg = task_dir / "pkg.md"
            prm = task_dir / "params.txt"
            auth = task_dir / "auth.md"
            for p in (pkg, prm, auth):
                p.write_text("ok\n", encoding="utf-8")
            cas_dir = root / "shared cas"
            cas_dir.mkdir()
            dd_dir = task_dir / "scratch" / "dd private"

            # F3: dispatch with DD outside task_dir MUST be rejected (exit 2).
            self.assertEqual(
                kos_current.main([
                    "dispatch", "--task-dir", str(task_dir), "--task-id", "T-009-E2E",
                    "--active-step", "r1", "--role", "Exec", "--package-path", str(pkg),
                    "--params-path", str(prm), "--authorization-path", str(auth), "--updated-by", "Jack",
                    "--build-intent", "xcode_test", "--cas-path", str(cas_dir),
                    "--derived-data-path", str(root / "shared-dd"), "--scheme", "RimeBridgeTests",
                    "--destination", "platform=iOS Simulator,id=SIM-1",
                ]),
                2,
            )

            # Dispatch with task-private DD, claim, and run generated entry script via fake compiler.
            self.assertEqual(
                kos_current.main([
                    "dispatch", "--task-dir", str(task_dir), "--task-id", "T-009-E2E",
                    "--active-step", "r1", "--role", "Exec", "--package-path", str(pkg),
                    "--params-path", str(prm), "--authorization-path", str(auth), "--updated-by", "Jack",
                    "--require-explicit-intent",
                    "--build-intent", "xcode_test", "--cas-path", str(cas_dir),
                    "--derived-data-path", str(dd_dir), "--scheme", "RimeBridgeTests",
                    "--destination", "platform=iOS Simulator,id=SIM-1",
                ]),
                0,
            )
            self.assertEqual(
                kos_current.main(["claim", "--task-dir", str(task_dir), "--role", "Exec", "--claimed-by", "Lucy"]),
                0,
            )
            cur = json.loads((task_dir / "CURRENT.json").read_text(encoding="utf-8"))
            claim_id = cur["claim_id"]
            nonce = cur["build_intent"]["run_nonce"]
            entry_script = Path(cur["build_intent"]["entry_script_path"])
            receipt_path = Path(cur["build_intent"]["receipt_path"])

            fake_compiler = root / "fake_xcodebuild.py"
            fake_compiler.write_text(
                "import os, sys\n"
                "cwd = os.path.realpath(os.getcwd())\n"
                f"dd = os.path.realpath({str(dd_dir)!r})\n"
                "print(f'-scanner-prefix-map-sdk /^sdk -scanner-prefix-map-toolchain /^toolchain -scanner-prefix-map {cwd}=/^src -scanner-prefix-map {dd}=/^derived')\n"
                "print('CompilationCacheMetrics')\n"
                "print('note: 132 hits / 159 cacheable tasks (83%)')\n",
                encoding="utf-8",
            )
            res = subprocess.run(
                [str(entry_script), "--cwd", str(nested_root), "--command-prefix", sys.executable, "--command-prefix", str(fake_compiler)],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
            self.assertEqual(receipt["cas_hits"], 132)
            self.assertTrue(receipt["compiler_prefix_mapping"]["verified"])

            ok_full, reasons_full = kxg.validate_build_receipt(
                receipt_path, "T-009-E2E", nonce, claim_id, str(dd_dir), str(cas_dir),
                expected_intent_type="xcode_test", require_prefix_mapping=True,
            )
            self.assertTrue(ok_full, reasons_full)

            # F1 probe: conflicting extra effective setting rejected.
            f1_bad = dict(receipt)
            f1_bad["effective_settings"] = list(receipt["effective_settings"]) + ["COMPILATION_CACHE_ENABLE_CACHING=NO"]
            f1_bad["receipt_sha256"] = kxg.compute_receipt_digest(f1_bad)
            bad_p = root / "f1_bad.json"
            bad_p.write_text(json.dumps(f1_bad), encoding="utf-8")
            ok_f1, r_f1 = kxg.validate_build_receipt(bad_p, "T-009-E2E", nonce, claim_id, str(dd_dir), str(cas_dir))
            self.assertFalse(ok_f1)
            self.assertTrue(any("duplicate_effective_setting" in x or "conflicting_or_extra_settings" in x for x in r_f1), r_f1)

            # F2 probe: failed phase or skipped phase or missing test phase rejected even if status=PASSED.
            f2_bad = dict(receipt)
            f2_bad["phases_executed"] = [receipt["phases_executed"][0]]
            f2_bad["phases_skipped_after_stop"] = ["test"]
            f2_bad["receipt_sha256"] = kxg.compute_receipt_digest(f2_bad)
            bad_p.write_text(json.dumps(f2_bad), encoding="utf-8")
            ok_f2, r_f2 = kxg.validate_build_receipt(
                bad_p, "T-009-E2E", nonce, claim_id, str(dd_dir), str(cas_dir), expected_intent_type="xcode_test"
            )
            self.assertFalse(ok_f2)
            self.assertIn("phases_skipped_after_stop_nonempty", r_f2)
            self.assertTrue(any("missing_required_test_phases" in x for x in r_f2), r_f2)

            # F5 probe: invalid cas_activity and no_vendor_mutation=False rejected.
            f5_bad = dict(receipt)
            f5_bad["cas_activity"] = "BOGUS"
            f5_bad["no_vendor_mutation"] = False
            f5_bad["receipt_sha256"] = kxg.compute_receipt_digest(f5_bad)
            bad_p.write_text(json.dumps(f5_bad), encoding="utf-8")
            ok_f5, r_f5 = kxg.validate_build_receipt(bad_p, "T-009-E2E", nonce, claim_id, str(dd_dir), str(cas_dir))
            self.assertFalse(ok_f5)
            self.assertIn("vendor_mutation_not_verified", r_f5)
            self.assertIn("invalid_cas_activity:BOGUS", r_f5)

            # Complete succeeds with real claim-bound receipt.
            self.assertEqual(
                kos_current.main([
                    "complete", "--task-dir", str(task_dir), "--expect-rev", "2",
                    "--claim-id", claim_id, "--updated-by", "Lucy",
                ]),
                0,
            )


if __name__ == "__main__":
    unittest.main()
