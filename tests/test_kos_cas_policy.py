#!/usr/bin/env python3
"""Offline tests for KOS-KIT-CAS-POLICY-008 (block->current->entry->report, root/DD/CAS, 074 metrics, benchmark)."""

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

import kos_cas_benchmark as kcb
import kos_current
import kos_report_check
import kos_xcode_guard as kxg

BLOCK_SH = SCRIPTS_DIR / "kos_block.sh"


def _git_env() -> dict[str, str]:
    env = os.environ.copy()
    env.setdefault("GIT_AUTHOR_NAME", "Test")
    env.setdefault("GIT_AUTHOR_EMAIL", "test@example.com")
    env.setdefault("GIT_COMMITTER_NAME", "Test")
    env.setdefault("GIT_COMMITTER_EMAIL", "test@example.com")
    return env


class KosCasPolicyTests(unittest.TestCase):
    def test_block_current_entry_report_and_nonbuild_evidence_detection(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            td = root / "T-008-FLOW"
            td.mkdir()
            pkg = td / "pkg.md"
            prm = td / "params.txt"
            blk = td / "block.txt"
            auth = td / "auth.md"
            pkg.write_text("# pkg\n", encoding="utf-8")
            auth.write_text("ok\n", encoding="utf-8")

            # 1. Missing --build-intent on kos_block.sh with --task-dir MUST fail.
            missing = subprocess.run(
                [
                    "bash", str(BLOCK_SH), "Cole", "step", str(pkg), str(prm), str(blk),
                    "--task-dir", str(td), "--task-id", "T-008-FLOW", "--active-step", "r1",
                    "--role", "Exec", "--auth-path", str(auth), "--updated-by", "Jack",
                ],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                check=False,
            )
            self.assertNotEqual(missing.returncode, 0)

            # 2. Explicit --build-intent none succeeds and detects undeclared build evidence.
            ok_nb = subprocess.run(
                [
                    "bash", str(BLOCK_SH), "Cole", "step", str(pkg), str(prm), str(blk),
                    "--task-dir", str(td), "--task-id", "T-008-FLOW", "--active-step", "r1",
                    "--role", "Exec", "--auth-path", str(auth), "--updated-by", "Jack",
                    "--build-intent", "none",
                ],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                check=False,
            )
            self.assertEqual(ok_nb.returncode, 0, ok_nb.stderr)
            cur = json.loads((td / "CURRENT.json").read_text(encoding="utf-8"))
            self.assertEqual(cur["build_intent"], {"type": "none"})
            self.assertEqual(
                kos_report_check.check_build_receipt(str(td / "CURRENT.json"), report_text="pure python").status,
                "MATCH",
            )
            self.assertEqual(
                kos_report_check.check_build_receipt(
                    str(td / "CURRENT.json"), report_text="CompilationCacheMetrics 10 hits"
                ).status,
                "MISMATCH",
            )

            # Claim and try completing nonbuild with a stray receipt in scratch -> rejected!
            self.assertEqual(
                kos_current.main(["claim", "--task-dir", str(td), "--role", "Exec", "--claimed-by", "Cole"]),
                0,
            )
            cur = json.loads((td / "CURRENT.json").read_text(encoding="utf-8"))
            (td / "scratch").mkdir()
            (td / "scratch" / "receipt-stray.json").write_text("{}", encoding="utf-8")
            self.assertEqual(
                kos_current.main([
                    "complete", "--task-dir", str(td), "--expect-rev", "2",
                    "--claim-id", cur["claim_id"], "--updated-by", "Cole",
                ]),
                7,
            )

    def test_root_resolution_disjoint_dd_lease_and_shared_cas(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            wt = root / "wt-a"
            nested = wt / "Packages" / "RimeBridge"
            nested.mkdir(parents=True)
            subprocess.run(["git", "init", str(wt)], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            res_git = kxg.resolve_build_root(nested)
            self.assertEqual(res_git["kind"], "git_worktree")
            self.assertEqual(res_git["root"], os.path.realpath(str(wt)))

            non_git = root / "scratch-only"
            non_git.mkdir()
            res_sc = kxg.resolve_build_root(non_git, explicit_scratch_root=non_git)
            self.assertEqual(res_sc["kind"], "isolated_scratch")
            self.assertEqual(res_sc["root"], os.path.realpath(str(non_git)))

            dd_a = kxg.derive_disjoint_dd_path(wt, root / "dd-base")
            dd_b = kxg.derive_disjoint_dd_path(non_git, root / "dd-base")
            self.assertNotEqual(dd_a, dd_b)

            lease1 = kxg.DerivedDataLease(dd_a)
            lease2 = kxg.DerivedDataLease(dd_a)
            lease1.acquire()
            try:
                with self.assertRaises(kxg.GuardError):
                    lease2.acquire()
            finally:
                lease1.release()

            cas_dir = root / "cas"
            self.assertEqual(
                kxg.resolve_shared_cas_path(cas_dir, wt, [wt]),
                os.path.realpath(str(cas_dir)),
            )
            with self.assertRaises(kxg.GuardError):
                kxg.resolve_shared_cas_path(cas_dir, non_git, [wt])

    def test_parse_074_metrics_and_compiler_prefix_mapping(self) -> None:
        sample_log = (
            "swiftc -scanner-prefix-map-sdk /^sdk -scanner-prefix-map-toolchain /^toolchain "
            "-scanner-prefix-map /tmp/wt-a\\=/^src -scanner-prefix-map /tmp/dd-a\\=/^derived\n"
            "CompilationCacheMetrics\n"
            "note: 132 hits / 159 cacheable tasks (83%)\n"
        )
        parsed = kxg.parse_cas_metrics(sample_log, log_sha256="abc")
        self.assertEqual(parsed["status"], "PARSED")
        self.assertEqual(parsed["hits"], 132)
        self.assertEqual(parsed["total"], 159)
        self.assertEqual(parsed["misses"], 27)
        self.assertEqual(parsed["hit_rate_pct"], 83)

        absent = kxg.parse_cas_metrics("Build succeeded\n")
        self.assertEqual(absent["status"], "UNKNOWN")
        self.assertIsNone(absent["hits"])

        pm = kxg.inspect_compiler_prefix_mapping(sample_log, "/tmp/wt-a", "/tmp/dd-a")
        self.assertTrue(pm["verified"])
        self.assertTrue(pm["preserves_filepath_resources"])

        # -file-prefix-map violates #filePath preservation; missing scanner map fails verification.
        bad_pm = kxg.inspect_compiler_prefix_mapping(
            "swiftc -file-prefix-map /tmp/wt-a=/kos-src\n", "/tmp/wt-a", "/tmp/dd-a"
        )
        self.assertFalse(bad_pm["verified"])
        self.assertFalse(bad_pm["preserves_filepath_resources"])

    def test_fake_cold_a_warm_b_and_negative_source_change_benchmark(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            env = _git_env()
            wt_a = root / "wt-a"
            wt_b = root / "wt-b"
            for wt in (wt_a, wt_b):
                wt.mkdir()
                subprocess.run(["git", "init", str(wt)], env=env, check=True, stdout=subprocess.PIPE)
                (wt / "hello.swift").write_text("let x = 1\n", encoding="utf-8")
                subprocess.run(["git", "-C", str(wt), "add", "hello.swift"], env=env, check=True)
                subprocess.run(
                    ["git", "-C", str(wt), "commit", "--date", "2026-01-01T00:00:00Z", "-m", "init"],
                    env=env,
                    check=True,
                    stdout=subprocess.PIPE,
                )
            # Force identical commit hash via bundle/reset or use same repo cloned? Let's clone wt_a -> wt_b!
        with tempfile.TemporaryDirectory() as tmp2:
            root = Path(tmp2)
            env = _git_env()
            wt_a = root / "wt-a"
            wt_b = root / "wt-b"
            wt_a.mkdir()
            subprocess.run(["git", "init", str(wt_a)], env=env, check=True, stdout=subprocess.PIPE)
            (wt_a / "hello.swift").write_text("let x = 1\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(wt_a), "add", "hello.swift"], env=env, check=True)
            subprocess.run(["git", "-C", str(wt_a), "commit", "-m", "init"], env=env, check=True, stdout=subprocess.PIPE)
            subprocess.run(["git", "clone", str(wt_a), str(wt_b)], env=env, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

            cas_dir = root / "cas"
            cas_dir.mkdir()
            dd_base = root / "dd-base"
            out_json = root / "bench" / "report.json"

            def fake_cmd(step_name: str, wt_root: Path, dd_path: Path) -> list[str]:
                hits_map = {"cold_a": (0, 159, 0), "warm_b": (132, 159, 83), "negative_source_change": (10, 159, 6)}
                h, t, p = hits_map[step_name]
                py = (
                    f"print('swiftc -scanner-prefix-map-sdk /^sdk -scanner-prefix-map-toolchain /^toolchain "
                    f"-scanner-prefix-map {wt_root}=/^src -scanner-prefix-map {dd_path}=/^derived'); "
                    f"print('CompilationCacheMetrics'); "
                    f"print('note: {h} hits / {t} cacheable tasks ({p}%)')"
                )
                return [sys.executable, "-c", py]

            rep = kcb.run_cas_benchmark(
                worktree_a=wt_a,
                worktree_b=wt_b,
                cas_path=cas_dir,
                dd_base=dd_base,
                scheme="RimeBridgeTests",
                destination="platform=iOS Simulator,id=SIM-1",
                out_json=out_json,
                negative_source_rel="hello.swift",
                command_prefix_fn=fake_cmd,
                free_gib_fn=lambda _: 25.0,
                dir_bytes_fn=lambda _: 100,
            )
            self.assertEqual(rep["steps"]["cold_a"]["cas_metrics"]["hits"], 0)
            self.assertEqual(rep["steps"]["warm_b"]["cas_metrics"]["hits"], 132)
            self.assertEqual(rep["steps"]["warm_b"]["miss_breakdown"]["misses"], 27)
            self.assertTrue(rep["steps"]["warm_b"]["miss_breakdown"]["prefix_mapping_verified"])
            self.assertEqual(rep["steps"]["negative_source_change"]["cas_metrics"]["hits"], 10)
            ev = rep["steps"]["negative_source_change"]["source_change_evidence"]
            self.assertNotEqual(ev["before_sha256"], ev["after_sha256"])
            self.assertTrue(ev["rebuilt"])
            # User worktree wt_b MUST remain unmodified.
            self.assertEqual((wt_b / "hello.swift").read_text(encoding="utf-8"), "let x = 1\n")
            self.assertNotEqual(
                rep["steps"]["cold_a"]["derived_data_path"],
                rep["steps"]["warm_b"]["derived_data_path"],
            )

            # Dirty worktree MUST be rejected.
            (wt_b / "hello.swift").write_text("let x = 2\n", encoding="utf-8")
            with self.assertRaises(kxg.GuardError) as ctx_dirty:
                kcb.run_cas_benchmark(
                    worktree_a=wt_a, worktree_b=wt_b, cas_path=cas_dir, dd_base=root / "dd2",
                    scheme="RimeBridgeTests", destination="platform=iOS Simulator,id=SIM-1",
                    out_json=root / "bench2" / "report.json",
                    command_prefix_fn=fake_cmd, free_gib_fn=lambda _: 25.0, dir_bytes_fn=lambda _: 100,
                )
            self.assertEqual(ctx_dirty.exception.code, "DIRTY_WORKTREE")
            (wt_b / "hello.swift").write_text("let x = 1\n", encoding="utf-8")

            # Step failure MUST stop immediately without running warm_b.
            called_steps: list[str] = []
            def failing_cmd(step_name: str, _wt: Path, _dd: Path) -> list[str]:
                called_steps.append(step_name)
                return [sys.executable, "-c", "import sys; sys.exit(65)"]
            with self.assertRaises(kxg.GuardError) as ctx_fail:
                kcb.run_cas_benchmark(
                    worktree_a=wt_a, worktree_b=wt_b, cas_path=cas_dir, dd_base=root / "dd3",
                    scheme="RimeBridgeTests", destination="platform=iOS Simulator,id=SIM-1",
                    out_json=root / "bench3" / "report.json",
                    command_prefix_fn=failing_cmd, free_gib_fn=lambda _: 25.0, dir_bytes_fn=lambda _: 100,
                )
            self.assertEqual(ctx_fail.exception.code, "BENCHMARK_STEP_FAILED")
            self.assertEqual(called_steps, ["cold_a"])


if __name__ == "__main__":
    unittest.main()
