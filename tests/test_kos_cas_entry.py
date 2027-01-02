import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parents[1] / "scripts"
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import kos_cas_entry as ce


class TestKosCasEntry(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.base = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_path_mapping_and_worktree_isolation(self) -> None:
        wt_a = self.base / "wt-a"
        wt_b = self.base / "wt-b"
        wt_a.mkdir()
        wt_b.mkdir()
        dd_root = self.base / "dd"
        cas_root = self.base / "cas"

        env_a = ce.prepare_build_env(
            str(wt_a), derived_data_root=str(dd_root), cas_root=str(cas_root),
            load1_override=1.0, avail_bytes_override=10 * 1024**3,
        )
        env_b = ce.prepare_build_env(
            str(wt_b), derived_data_root=str(dd_root), cas_root=str(cas_root),
            load1_override=1.0, avail_bytes_override=10 * 1024**3,
        )
        self.assertNotEqual(env_a["derived_data_path"], env_b["derived_data_path"])
        self.assertEqual(env_a["cas_root"], env_b["cas_root"])
        self.assertTrue(any(f"={ce.CANONICAL_PREFIX}" in f for f in env_a["prefix_map_flags"]))

    def test_miss_fallback_when_cache_unavailable(self) -> None:
        wt = self.base / "wt"
        wt.mkdir()
        # Use a regular file as cas_root so makedirs fails cleanly.
        blocker = self.base / "not-a-dir"
        blocker.write_text("x", encoding="utf-8")
        env = ce.prepare_build_env(
            str(wt), derived_data_root=str(self.base / "dd"), cas_root=str(blocker),
            load1_override=1.0, avail_bytes_override=10 * 1024**3,
        )
        self.assertFalse(env["cache_available"])
        self.assertEqual(env["fallback_mode"], "direct_unaccelerated")

    def test_resource_gating_blocks_low_disk_and_high_load(self) -> None:
        low_disk = ce.check_resource_gate(str(self.base), min_free_bytes=8 * 1024**3, avail_bytes_override=1 * 1024**3, load1_override=1.0)
        self.assertFalse(low_disk["admitted"])
        self.assertIn("RESOURCE_GATE_DISK", low_disk["reasons"])

        high_load = ce.check_resource_gate(str(self.base), max_load_per_cpu=1.0, avail_bytes_override=10 * 1024**3, load1_override=100.0)
        self.assertFalse(high_load["admitted"])
        self.assertIn("RESOURCE_GATE_LOAD", high_load["reasons"])

    def test_ci_config_has_no_hardcoded_developer_paths(self) -> None:
        cfg = ce.generate_ci_config()
        rendered = json.dumps(cfg)
        self.assertNotIn("/Users/", rendered)
        self.assertIn("actions/cache@v4", rendered)
        self.assertIn("KOS_CAS_ROOT", rendered)

    def test_synthetic_cold_warm_and_cross_worktree_benchmark(self) -> None:
        bench = ce.run_synthetic_benchmark(str(self.base / "cas"))
        runs = {r["label"]: r for r in bench["runs"]}
        self.assertFalse(runs["cold_a"]["hit"])
        self.assertGreater(runs["cold_a"]["bytes_written"], 0)
        self.assertTrue(runs["warm_a"]["hit"])
        self.assertTrue(runs["cross_worktree_b"]["hit"])
        self.assertEqual(runs["cold_a"]["cache_key"], runs["cross_worktree_b"]["cache_key"])

    def test_supported_toolchain_wires_real_cas_flags(self) -> None:
        wt = self.base / "wt-cas"
        wt.mkdir()
        cas_root = self.base / "shared-cas"
        tc = ce.detect_toolchain_cache_support(
            help_output=(
                "-cache-compile-job\n-cas-path <path>\n-Rcache-compile-job\n"
                "-file-prefix-map <p=r>\n-debug-prefix-map <p=r>\n-scanner-prefix-map <p=r>\n"
            )
        )
        self.assertTrue(tc["supported"])
        env = ce.prepare_build_env(
            str(wt), derived_data_root=str(self.base / "dd"), cas_root=str(cas_root),
            load1_override=1.0, avail_bytes_override=10 * 1024**3, toolchain_support=tc,
        )
        self.assertTrue(env["cas_enabled"])
        self.assertIsNone(env["fallback_mode"])
        swift_args = env["swiftpm_args"]
        self.assertIn("-cache-compile-job", swift_args)
        self.assertIn("-cas-path", swift_args)
        self.assertIn(str(cas_root), swift_args)
        self.assertIn("-file-prefix-map", swift_args)
        self.assertIn("-file-compilation-dir", swift_args)
        self.assertIn(ce.CANONICAL_PREFIX, swift_args)
        self.assertTrue(any(a.endswith(f"={ce.CANONICAL_DD_PREFIX}") for a in swift_args))
        self.assertIn(f"COMPILATION_CACHE_CAS_PATH={cas_root}", env["xcodebuild_args"])
        self.assertTrue(any("OTHER_SWIFT_FLAGS=" in a and "-file-prefix-map" in a for a in env["xcodebuild_args"]))
        self.assertEqual(env["preferred_cas_backend"], "xcodebuild")

    def test_unsupported_toolchain_falls_back_safely(self) -> None:
        wt = self.base / "wt-nocas"
        wt.mkdir()
        cas_root = self.base / "shared-cas"
        tc = ce.detect_toolchain_cache_support(help_output="usage: swiftc [options]\n")
        self.assertFalse(tc["supported"])
        env = ce.prepare_build_env(
            str(wt), derived_data_root=str(self.base / "dd"), cas_root=str(cas_root),
            load1_override=1.0, avail_bytes_override=10 * 1024**3, toolchain_support=tc,
        )
        self.assertFalse(env["cas_enabled"])
        self.assertEqual(env["fallback_mode"], "toolchain_unsupported")
        self.assertNotIn("-cas-path", env["swiftpm_args"])
        self.assertFalse(any("COMPILATION_CACHE_CAS_PATH=" in a for a in env["xcodebuild_args"]))

    def test_remarks_default_on_and_opt_in_off(self) -> None:
        wt = self.base / "wt-remarks"
        wt.mkdir()
        cas_root = self.base / "shared-cas"
        tc = ce.detect_toolchain_cache_support(
            help_output=(
                "-cache-compile-job\n-cas-path <path>\n-Rcache-compile-job\n"
                "-file-prefix-map <p=r>\n-debug-prefix-map <p=r>\n-scanner-prefix-map <p=r>\n"
            )
        )
        env_default = ce.prepare_build_env(
            str(wt), derived_data_root=str(self.base / "dd"), cas_root=str(cas_root),
            load1_override=1.0, avail_bytes_override=10 * 1024**3, toolchain_support=tc,
        )
        self.assertTrue(env_default["cas_remarks_enabled"])
        self.assertIn("-Rcache-compile-job", env_default["swiftpm_args"])
        self.assertTrue(any("-Rcache-compile-job" in a for a in env_default["xcodebuild_args"]))

        env_quiet = ce.prepare_build_env(
            str(wt), derived_data_root=str(self.base / "dd"), cas_root=str(cas_root),
            load1_override=1.0, avail_bytes_override=10 * 1024**3, toolchain_support=tc,
            emit_remarks=False,
        )
        self.assertFalse(env_quiet["cas_remarks_enabled"])
        self.assertNotIn("-Rcache-compile-job", env_quiet["swiftpm_args"])
        self.assertIn("-cache-compile-job", env_quiet["swiftpm_args"])
        self.assertIn(str(cas_root), env_quiet["swiftpm_args"])
        self.assertFalse(any("-Rcache-compile-job" in a for a in env_quiet["xcodebuild_args"]))
        self.assertIn(f"COMPILATION_CACHE_CAS_PATH={cas_root}", env_quiet["xcodebuild_args"])


if __name__ == "__main__":
    unittest.main()
