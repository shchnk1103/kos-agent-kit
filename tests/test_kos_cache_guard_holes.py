#!/usr/bin/env python3
"""H1-H8 probes for the build-cache guard holes (KOS-KIT-CAS-FIX-009 follow-up).

Every case uses temporary directories, a fake compiler/command prefix, and an
injected free-space probe. No real xcodebuild, CAS, simulator, or device is run.
Each hole has a negative case that fails before the fix and a control that must
keep passing after it.
"""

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

import kos_build_guard as kbg
import kos_cas_benchmark as kcb
import kos_current
import kos_report_check
import kos_xcode_guard as kxg


def _guard_spec(root: Path, scratch: Path, **overrides):
    spec = {
        "label": "H-probe",
        "cwd": str(root),
        "actual_cwd": str(root),
        "root": str(root),
        "derived_data": str(scratch / "dd"),
        "cas": str(scratch / "cas"),
        "timeout_s": 600,
        "remaining_builds": 1,
        "reservations": [],
        "scheme": "KeyboardCore",
        "compiler": "fake-compiler",
    }
    spec.update(overrides)
    return spec


def _guard_config(scratch: Path, **overrides):
    config = {
        "scratch": str(scratch),
        "forbidden_roots": [str(scratch.parent / "live-root-never-used")],
        "trusted_cas": {"main": str(scratch / "cas")},
        "trusted_prefix_flags": list(kbg.EXPECTED_PREFIX_FLAGS),
        "per_build_kib": 1024,
        "margin_kib": 1024,
    }
    config.update(overrides)
    return config


class BuildGuardHoleTests(unittest.TestCase):
    """H1-H4 live in scripts/kos_build_guard.py."""

    def _scratch(self, tmp: Path) -> Path:
        scratch = tmp / "scratch"
        root = scratch / "pkg"
        root.mkdir(parents=True)
        (root / "Package.swift").write_text("// package\n", encoding="utf-8")
        return scratch

    def test_h1_per_build_kib_rejects_bad_types(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            scratch = self._scratch(Path(tmp))
            root = scratch / "pkg"
            for bad in (-1, 1.5, "1024"):
                with self.subTest(per_build_kib=bad):
                    with self.assertRaises(kbg.GuardError) as ctx:
                        kbg.check_invocation(
                            _guard_spec(root, scratch),
                            _guard_config(scratch, per_build_kib=bad),
                            free_kib_fn=lambda _: 10 ** 12,
                        )
                    self.assertEqual(ctx.exception.guard, "G5")
            kbg.release_derived_data(str(scratch / "dd"))

    def test_h3_negative_value_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            scratch = self._scratch(Path(tmp))
            root = scratch / "pkg"
            with self.assertRaises(kbg.GuardError):
                kbg.check_invocation(
                    _guard_spec(root, scratch),
                    _guard_config(scratch, per_build_kib=-5),
                    free_kib_fn=lambda _: 10 ** 12,
                )
            with self.assertRaises(kbg.GuardError):
                kbg.check_invocation(
                    _guard_spec(root, scratch),
                    _guard_config(scratch, margin_kib=-1),
                    free_kib_fn=lambda _: 10 ** 12,
                )

    def test_h3_fraction_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            scratch = self._scratch(Path(tmp))
            root = scratch / "pkg"
            with self.assertRaises(kbg.GuardError):
                kbg.check_invocation(
                    _guard_spec(root, scratch),
                    _guard_config(scratch, per_build_kib=2.5),
                    free_kib_fn=lambda _: 10 ** 12,
                )
            # bool is an int subclass: True would pass an unguarded int check.
            with self.assertRaises(kbg.GuardError):
                kbg.check_invocation(
                    _guard_spec(root, scratch),
                    _guard_config(scratch, margin_kib=True),
                    free_kib_fn=lambda _: 10 ** 12,
                )

    def test_h3_string_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            scratch = self._scratch(Path(tmp))
            root = scratch / "pkg"
            for key in ("per_build_kib", "margin_kib"):
                with self.subTest(key=key):
                    with self.assertRaises(kbg.GuardError):
                        kbg.check_invocation(
                            _guard_spec(root, scratch),
                            _guard_config(scratch, **{key: "4096"}),
                            free_kib_fn=lambda _: 10 ** 12,
                        )

    def test_h1_control_valid_demand_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            scratch = self._scratch(Path(tmp))
            root = scratch / "pkg"
            verdict = kbg.check_invocation(
                _guard_spec(root, scratch),
                _guard_config(scratch),
                free_kib_fn=lambda _: 10 ** 12,
            )
            self.assertEqual(verdict["command"][3], "fake-compiler")
            kbg.release_derived_data(str(scratch / "dd"))

    def test_h2_real_compiler_names_refused(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            scratch = self._scratch(Path(tmp))
            root = scratch / "pkg"
            for bad in ("xcodebuild", "/usr/bin/xcodebuild", "xcodebuild-sim", "gcc"):
                with self.subTest(compiler=bad):
                    with self.assertRaises(kbg.GuardError) as ctx:
                        kbg.check_invocation(
                            _guard_spec(root, scratch, compiler=bad),
                            _guard_config(scratch),
                            free_kib_fn=lambda _: 10 ** 12,
                        )
                    self.assertIn("never runs the real toolchain", ctx.exception.reason)

    def test_h2_control_fake_compiler_only(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            scratch = self._scratch(Path(tmp))
            root = scratch / "pkg"
            spec = _guard_spec(root, scratch)
            del spec["compiler"]
            verdict = kbg.check_invocation(
                spec, _guard_config(scratch), free_kib_fn=lambda _: 10 ** 12
            )
            self.assertEqual(verdict["command"][3], "fake-compiler")
            self.assertNotIn("compiler_substituted", verdict)
            kbg.release_derived_data(str(scratch / "dd"))

    def test_h4_missing_or_empty_forbidden_roots_refused(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            scratch = self._scratch(Path(tmp))
            root = scratch / "pkg"
            for config in (
                _guard_config(scratch, forbidden_roots=[]),
                {k: v for k, v in _guard_config(scratch).items() if k != "forbidden_roots"},
            ):
                with self.subTest(keys=sorted(config)):
                    with self.assertRaises(kbg.GuardError) as ctx:
                        kbg.check_invocation(
                            _guard_spec(root, scratch),
                            config,
                            free_kib_fn=lambda _: 10 ** 12,
                        )
                    self.assertEqual(ctx.exception.guard, "G7")


class CasBenchmarkHoleTests(unittest.TestCase):
    """H5 lives in scripts/kos_cas_benchmark.py."""

    @classmethod
    def setUpClass(cls) -> None:
        cls._tmp = tempfile.TemporaryDirectory()
        base = Path(cls._tmp.name)
        repo_a = base / "repo-a"
        repo_a.mkdir()
        (repo_a / "pkg.txt").write_text("hello\n", encoding="utf-8")
        # A committed symlink: the copy keeps it and the guard must refuse it.
        (repo_a / "pkg-link.txt").symlink_to("pkg.txt")
        env = dict(
            os.environ,
            GIT_AUTHOR_NAME="probe",
            GIT_AUTHOR_EMAIL="probe@example.invalid",
            GIT_COMMITTER_NAME="probe",
            GIT_COMMITTER_EMAIL="probe@example.invalid",
        )
        subprocess.run(["git", "-C", str(repo_a), "init", "-q"], check=True, env=env)
        subprocess.run(["git", "-C", str(repo_a), "add", "."], check=True, env=env)
        subprocess.run(
            ["git", "-C", str(repo_a), "commit", "-qm", "init"], check=True, env=env
        )
        repo_b = base / "repo-b"
        subprocess.run(
            ["git", "clone", "-q", str(repo_a), str(repo_b)], check=True, env=env
        )
        cls.base = base
        cls.repo_a = repo_a
        cls.repo_b = repo_b

    @classmethod
    def tearDownClass(cls) -> None:
        cls._tmp.cleanup()

    def _run(self, out_dir: Path, negative_rel):
        cas = self.base / "shared-cas"
        dd_base = out_dir / "dd-base"
        dd_base.mkdir(parents=True, exist_ok=True)
        return kcb.run_cas_benchmark(
            worktree_a=self.repo_a,
            worktree_b=self.repo_b,
            cas_path=cas,
            dd_base=dd_base,
            scheme="S",
            destination="D",
            out_json=out_dir / "out.json",
            negative_source_rel=negative_rel,
            command_prefix_fn=lambda *_args: [sys.executable, "-c", "import sys; sys.exit(0)"],
            free_gib_fn=lambda _: 50.0,
            dir_bytes_fn=lambda _: 0,
        )

    def test_h5_absolute_or_dotdot_rel_refused(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp)
            for rel in ("/etc/passwd", "../escape.txt", "sub/../../escape.txt"):
                with self.subTest(rel=rel):
                    with self.assertRaises(kxg.GuardError) as ctx:
                        self._run(out_dir, rel)
                    self.assertEqual(ctx.exception.code, "INVALID_NEGATIVE_SOURCE_REL")

    def test_h5_symlink_target_refused(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp)
            with self.assertRaises(kxg.GuardError) as ctx:
                self._run(out_dir, "pkg-link.txt")
            self.assertEqual(ctx.exception.code, "MISSING_NEGATIVE_FIXTURE")

    def test_h5_control_regular_file_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp)
            report = self._run(out_dir, "pkg.txt")
            self.assertEqual(report["negative_source_rel"], "pkg.txt")
            self.assertEqual(report["steps"]["negative_source_change"]["status"], "PASSED")


class ReceiptHoleTests(unittest.TestCase):
    """H6/H7 live in kos_xcode_guard.validate_build_receipt and its callers."""

    def _valid_receipt(self, root: Path, cas: Path, dd: Path, **cfg_overrides):
        code = (
            "import os; wd=os.path.realpath(os.getcwd()); "
            f"dd=os.path.realpath({str(dd)!r}); "
            "print('-scanner-prefix-map-sdk /^sdk -scanner-prefix-map-toolchain /^toolchain "
            "-scanner-prefix-map '+wd+'=/^src -scanner-prefix-map '+dd+'=/^derived')"
        )
        cfg = kxg.XcodeGuardConfig(
            task_id="H6-001",
            run_nonce="H6-001-n1",
            claim_id="claim-h6",
            cas_path=str(cas),
            derived_data_path=str(dd),
            scheme="S",
            destination="D",
            timeout_sec=30.0,
        )
        for key, value in cfg_overrides.items():
            setattr(cfg, key, value)
        receipt_path = root / "receipt.json"
        receipt = kxg.run_guarded_phases(
            cfg,
            phases=[("build", ("build",))],
            cwd=root,
            receipt_path=receipt_path,
            free_gib_fn=lambda _: 50.0,
            dir_bytes_fn=lambda _: 0,
            command_prefix=[sys.executable, "-c", code],
        )
        return receipt_path, receipt

    def _validate(self, receipt: dict, root: Path):
        bad = root / "bad.json"
        bad.write_text(json.dumps(receipt), encoding="utf-8")
        return kxg.validate_build_receipt(
            bad, "H6-001", "H6-001-n1", "claim-h6",
            receipt["derived_data_path"], receipt["cas_path"],
            expected_intent_type="xcodebuild", require_prefix_mapping=True,
        )

    def test_h6_duplicate_canonical_setting_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cas, dd = root / "cas", root / "dd"
            _, receipt = self._valid_receipt(root, cas, dd)
            self.assertTrue(receipt["compiler_prefix_mapping"]["verified"])
            bad = json.loads(json.dumps(receipt))
            bad["phases_executed"][0]["argv"].append("COMPILATION_CACHE_ENABLE_CACHING=YES")
            bad["receipt_sha256"] = kxg.compute_receipt_digest(bad)
            ok, reasons = self._validate(bad, root)
            self.assertFalse(ok)
            self.assertTrue(any("phase_argv_canonical_setting_not_exact" in r for r in reasons), reasons)

    def test_h6_conflicting_override_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cas, dd = root / "cas", root / "dd"
            _, receipt = self._valid_receipt(root, cas, dd)
            bad = json.loads(json.dumps(receipt))
            # Full canonical set plus one conflicting override used to pass.
            bad["phases_executed"][0]["argv"].append("SWIFT_ENABLE_PREFIX_MAPPING=NO")
            bad["receipt_sha256"] = kxg.compute_receipt_digest(bad)
            ok, reasons = self._validate(bad, root)
            self.assertFalse(ok)
            self.assertTrue(
                any("phase_argv_canonical_setting_not_exact" in r
                    or "phase_argv_forbidden_override" in r for r in reasons), reasons)

    def test_h6_second_derived_data_flag_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cas, dd = root / "cas", root / "dd"
            _, receipt = self._valid_receipt(root, cas, dd)
            bad = json.loads(json.dumps(receipt))
            bad["phases_executed"][0]["argv"].extend(["-derivedDataPath", str(root / "other-dd")])
            bad["receipt_sha256"] = kxg.compute_receipt_digest(bad)
            ok, reasons = self._validate(bad, root)
            self.assertFalse(ok)
            self.assertTrue(any("phase_argv_missing_dd" in r for r in reasons), reasons)

    def test_h6_control_exact_mapping_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cas, dd = root / "cas", root / "dd"
            _, receipt = self._valid_receipt(root, cas, dd)
            ok, reasons = self._validate(receipt, root)
            self.assertTrue(ok, reasons)

    def test_h7_report_check_requires_prefix_mapping(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cas, dd = root / "cas", root / "dd"
            receipt_path, receipt = self._valid_receipt(root, cas, dd)
            current = {
                "task_id": "H6-001",
                "claim_id": "claim-h6",
                "build_intent": {
                    "type": "xcodebuild",
                    "run_nonce": "H6-001-n1",
                    "receipt_path": str(receipt_path),
                    "derived_data_path": str(dd),
                    "cas_path": str(cas),
                },
            }
            cur_path = root / "CURRENT.json"
            cur_path.write_text(json.dumps(current), encoding="utf-8")
            self.assertEqual(
                kos_report_check.check_build_receipt(str(cur_path)).status, "MATCH"
            )
            unverified = json.loads(json.dumps(receipt))
            unverified["compiler_prefix_mapping"]["verified"] = False
            unverified["receipt_sha256"] = kxg.compute_receipt_digest(unverified)
            receipt_path.write_text(json.dumps(unverified), encoding="utf-8")
            # The report path must reject what plain validate would accept.
            plain_ok, _ = kxg.validate_build_receipt(
                receipt_path, "H6-001", "H6-001-n1", "claim-h6", str(dd), str(cas),
                expected_intent_type="xcodebuild",
            )
            self.assertTrue(plain_ok)
            self.assertEqual(
                kos_report_check.check_build_receipt(str(cur_path)).status, "MISMATCH"
            )

    def test_h7_complete_requires_prefix_mapping(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            task_dir = root / "task"
            task_dir.mkdir()
            pkg, prm, auth = task_dir / "pkg.md", task_dir / "params.txt", task_dir / "auth.md"
            for p in (pkg, prm, auth):
                p.write_text("ok\n", encoding="utf-8")
            cas = root / "cas"
            dd = task_dir / "scratch" / "dd"
            self.assertEqual(
                kos_current.main([
                    "dispatch", "--task-dir", str(task_dir), "--task-id", "H7-001",
                    "--active-step", "r1", "--role", "Exec", "--package-path", str(pkg),
                    "--params-path", str(prm), "--authorization-path", str(auth),
                    "--updated-by", "Jack", "--build-intent", "xcodebuild",
                    "--cas-path", str(cas), "--derived-data-path", str(dd),
                    "--scheme", "S", "--destination", "D",
                ]),
                0,
            )
            self.assertEqual(
                kos_current.main([
                    "claim", "--task-dir", str(task_dir), "--role", "Exec", "--claimed-by", "Lucy",
                ]),
                0,
            )
            cur = json.loads((task_dir / "CURRENT.json").read_text(encoding="utf-8"))
            intent = cur["build_intent"]
            receipt_path = Path(intent["receipt_path"])
            receipt = kxg.run_guarded_phases(
                kxg.XcodeGuardConfig(
                    task_id="H7-001", run_nonce=intent["run_nonce"],
                    claim_id=cur["claim_id"], cas_path=str(cas),
                    derived_data_path=str(dd), scheme="S", destination="D",
                ),
                phases=[("build", ("build",))],
                cwd=task_dir,
                receipt_path=receipt_path,
                free_gib_fn=lambda _: 50.0,
                dir_bytes_fn=lambda _: 0,
                command_prefix=[sys.executable, "-c", "import sys; sys.exit(0)"],
            )
            receipt["compiler_prefix_mapping"]["verified"] = False
            receipt["receipt_sha256"] = kxg.compute_receipt_digest(receipt)
            receipt_path.write_text(json.dumps(receipt), encoding="utf-8")
            self.assertEqual(
                kos_current.main([
                    "complete", "--task-dir", str(task_dir), "--expect-rev",
                    str(cur["revision"]), "--claim-id", cur["claim_id"], "--updated-by", "Lucy",
                ]),
                7,
            )


class DefaultIntentHoleTests(unittest.TestCase):
    """H8 lives in kos_current dispatch."""

    def _dispatch(self, task_dir: Path, *extra):
        pkg, prm, auth = task_dir / "pkg.md", task_dir / "params.txt", task_dir / "auth.md"
        for p in (pkg, prm, auth):
            p.write_text("ok\n", encoding="utf-8")
        return kos_current.main([
            "dispatch", "--task-dir", str(task_dir), "--task-id", "H8-001",
            "--active-step", "r1", "--role", "Exec", "--package-path", str(pkg),
            "--params-path", str(prm), "--authorization-path", str(auth),
            "--updated-by", "Jack",
        ] + list(extra))

    def test_h8_defaulted_nonbuild_intent_written_and_enforced(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            task_dir = Path(tmp) / "task"
            task_dir.mkdir()
            self.assertEqual(self._dispatch(task_dir), 0)
            cur = json.loads((task_dir / "CURRENT.json").read_text(encoding="utf-8"))
            self.assertEqual(cur["build_intent"], {"type": "none", "defaulted": True})
            self.assertEqual(
                kos_current.main([
                    "claim", "--task-dir", str(task_dir), "--role", "Exec", "--claimed-by", "Lucy",
                ]),
                0,
            )
            cur = json.loads((task_dir / "CURRENT.json").read_text(encoding="utf-8"))
            scratch = task_dir / "scratch"
            scratch.mkdir(exist_ok=True)
            (scratch / "receipt-leftover.json").write_text("{}", encoding="utf-8")
            self.assertEqual(
                kos_current.main([
                    "complete", "--task-dir", str(task_dir), "--expect-rev",
                    str(cur["revision"]), "--claim-id", cur["claim_id"], "--updated-by", "Lucy",
                ]),
                7,
            )

    def test_h8_control_clean_nonbuild_completes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            task_dir = Path(tmp) / "task"
            task_dir.mkdir()
            self.assertEqual(self._dispatch(task_dir), 0)
            self.assertEqual(
                kos_current.main([
                    "claim", "--task-dir", str(task_dir), "--role", "Exec", "--claimed-by", "Lucy",
                ]),
                0,
            )
            cur = json.loads((task_dir / "CURRENT.json").read_text(encoding="utf-8"))
            self.assertEqual(
                kos_current.main([
                    "complete", "--task-dir", str(task_dir), "--expect-rev",
                    str(cur["revision"]), "--claim-id", cur["claim_id"], "--updated-by", "Lucy",
                ]),
                0,
            )


if __name__ == "__main__":
    unittest.main()
