#!/usr/bin/env python3
"""Unit tests for kos_cas_archive.py and kos_ci_real_runner_bench.py."""

from __future__ import annotations

import gzip
import json
import os
import struct
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import kos_cas_archive
import kos_ci_real_runner_bench
import kos_ci_sustained_summary


class TestKosCasArchive(unittest.TestCase):
    def test_sparse_round_trip_and_hash_verification(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cas_src = root / "cas-src"
            cas_dst = root / "cas-dst"
            arch_dir = root / "archive"
            (cas_src / "sub").mkdir(parents=True)

            # Create a 64 MiB apparent sparse file with only two small data extents.
            sparse_file = cas_src / "sub" / "v9.data"
            with open(sparse_file, "wb") as f:
                f.truncate(64 * 1024 * 1024)
                f.seek(4096)
                f.write(b"HEADER_EXTENT_150")
                f.seek(32 * 1024 * 1024)
                f.write(b"MIDDLE_EXTENT_150")

            small_file = cas_src / "meta.txt"
            small_file.write_text("cas-meta-ok\n", encoding="utf-8")

            packed = kos_cas_archive.pack_sparse_cas(
                cas_src,
                arch_dir,
                cache_scope="scope-abc",
            )
            self.assertTrue(packed["bounded_ok"])
            self.assertEqual(packed["file_count"], 2)
            self.assertEqual(packed["apparent_bytes"], 64 * 1024 * 1024 + len("cas-meta-ok\n"))
            self.assertLess(packed["archive_bytes"], 1024 * 1024)

            unpacked = kos_cas_archive.unpack_sparse_cas(
                arch_dir,
                cas_dst,
                expected_scope="scope-abc",
            )
            self.assertTrue(unpacked["verified"])
            self.assertEqual(unpacked["files_unpacked"], 2)
            self.assertEqual((cas_dst / "meta.txt").read_text(encoding="utf-8"), "cas-meta-ok\n")

            dst_sparse = cas_dst / "sub" / "v9.data"
            self.assertEqual(dst_sparse.stat().st_size, 64 * 1024 * 1024)
            with open(dst_sparse, "rb") as f:
                f.seek(4096)
                self.assertEqual(f.read(17), b"HEADER_EXTENT_150")
                f.seek(32 * 1024 * 1024)
                self.assertEqual(f.read(17), b"MIDDLE_EXTENT_150")

    def test_corrupted_archive_fails_closed_before_unpack(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cas_src = root / "cas-src"
            cas_dst = root / "cas-dst"
            arch_dir = root / "archive"
            cas_src.mkdir()
            (cas_src / "a.bin").write_bytes(b"hello world" * 100)

            kos_cas_archive.pack_sparse_cas(cas_src, arch_dir, cache_scope="s1")
            arch_file = arch_dir / kos_cas_archive.ARCHIVE_NAME
            raw = bytearray(arch_file.read_bytes())
            raw[-1] ^= 0xFF
            arch_file.write_bytes(bytes(raw))

            with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
                kos_cas_archive.unpack_sparse_cas(arch_dir, cas_dst, expected_scope="s1")
            self.assertFalse(cas_dst.exists())

    def test_size_caps_enforced_fail_closed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cas_src = root / "cas-src"
            arch_dir = root / "archive"
            cas_src.mkdir()
            (cas_src / "data.bin").write_bytes(os.urandom(64 * 1024))

            with self.assertRaisesRegex(ValueError, "exceed cap"):
                kos_cas_archive.pack_sparse_cas(
                    cas_src,
                    arch_dir,
                    max_archive_bytes=1024,
                )
            self.assertFalse((arch_dir / kos_cas_archive.ARCHIVE_NAME).exists())

    def test_path_traversal_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            arch_dir = root / "archive"
            cas_dst = root / "cas-dst"
            arch_dir.mkdir()
            arch_path = arch_dir / kos_cas_archive.ARCHIVE_NAME
            bad_name = b"../escape.txt"
            with gzip.open(arch_path, "wb") as gz:
                gz.write(kos_cas_archive.MAGIC)
                gz.write(struct.pack("<BI", kos_cas_archive.ENTRY_FILE, len(bad_name)))
                gz.write(bad_name)
                gz.write(struct.pack("<IQ", 0o644, 3))
                gz.write(struct.pack("<QQ", 0, 3))
                gz.write(b"abc")
                gz.write(struct.pack("<QQ", 0, 0))
                gz.write(struct.pack("<B", kos_cas_archive.ENTRY_EOF))
            sha, size = kos_cas_archive._sha256_file(arch_path)
            manifest = {
                "schema": kos_cas_archive.SCHEMA,
                "archive_filename": kos_cas_archive.ARCHIVE_NAME,
                "archive_sha256": sha,
                "archive_bytes": size,
                "file_count": 1,
                "apparent_bytes": 3,
                "allocated_bytes": 3,
                "cache_scope": "bad",
            }
            (arch_dir / kos_cas_archive.MANIFEST_NAME).write_text(json.dumps(manifest), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Path traversal"):
                kos_cas_archive.unpack_sparse_cas(arch_dir, cas_dst)

    def test_fixture_generation_is_deterministic(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            r1 = kos_ci_real_runner_bench.generate_fixture(Path(tmp) / "f1")
            r2 = kos_ci_real_runner_bench.generate_fixture(Path(tmp) / "f2")
            self.assertEqual(r1["fixture_sha256"], r2["fixture_sha256"])
            self.assertEqual(r1["file_count"], 25)  # Package.swift + 24 Swift files


    def test_scope_hash_binds_suggested_j(self) -> None:
        h1 = kos_ci_real_runner_bench.compute_scope_hash("abc123", suggested_j=1)
        h4 = kos_ci_real_runner_bench.compute_scope_hash("abc123", suggested_j=4)
        h4b = kos_ci_real_runner_bench.compute_scope_hash("abc123", suggested_j=4)
        self.assertNotEqual(h1["scope_hash"], h4["scope_hash"])
        self.assertEqual(h4["scope_hash"], h4b["scope_hash"])
        self.assertEqual(h4["suggested_j"], 4)

    def test_sustained_summary_excludes_policy_outliers_and_checks_gates(self) -> None:
        def make_run(mode, idx, j, dec, init_dec, wait_s, comp_s, script_s, restore_s, hit_pct):
            return {
                "mode": mode,
                "run_index": idx,
                "job_name": f"{mode} ({idx})",
                "suggested_j": j,
                "policy_decision": dec,
                "policy_initial_decision": init_dec,
                "policy_wait_s": wait_s,
                "timings_s": {
                    "setup_s": 0.5,
                    "unpack_verify_s": 0.15 if mode == "warm" else 0.0,
                    "compiler_s": comp_s,
                    "pack_s": 1.0 if mode == "cold" else 0.0,
                    "script_total_s": script_s,
                },
                "github": {"queue_s": 2.0, "restore_s": restore_s, "job_wall_s": script_s + 8.0, "e2e_from_created_s": script_s + 10.0},
                "cache": {"hits": 40 if mode == "warm" else 0, "misses": 0 if mode == "warm" else 28, "total_tasks": 40 if mode == "warm" else 28, "hit_rate_pct": hit_pct},
                "bytes": {"archive_transfer_bytes": 30_000_000 if mode != "baseline-nocas" else 0, "cas_allocated_bytes": 90_000_000 if mode != "baseline-nocas" else 0, "dd_allocated_bytes": 36_000_000},
                "load_before": {"load1": 2.0},
                "load_after": {"load1": 2.5},
            }

        runs = [
            make_run("baseline-nocas", 1, 4, "admit", "admit", 0.0, 10.0, 10.5, 0.0, None),
            make_run("baseline-nocas", 2, 4, "admit", "admit", 0.0, 10.2, 10.7, 0.0, None),
            make_run("baseline-nocas", 3, 4, "admit", "admit", 0.0, 9.8, 10.3, 0.0, None),
            # Outlier baseline with reduce (j=1): must be excluded
            make_run("baseline-nocas", 4, 1, "reduce", "reduce", 0.0, 18.0, 18.5, 0.0, None),
            make_run("cold", 1, 4, "admit", "admit", 0.0, 9.0, 10.5, 0.0, 0.0),
            make_run("cold", 2, 4, "admit", "admit", 0.0, 9.2, 10.7, 0.0, 0.0),
            make_run("cold", 3, 4, "admit", "admit", 0.0, 8.8, 10.3, 0.0, 0.0),
            # Outlier cold with pause->reduce wait: must be excluded
            make_run("cold", 4, 1, "reduce", "pause", 40.0, 15.0, 56.0, 0.0, 0.0),
            make_run("warm", 1, 4, "admit", "admit", 0.0, 5.0, 5.7, 1.0, 100.0),
            make_run("warm", 2, 4, "admit", "admit", 0.0, 5.2, 5.9, 1.0, 95.0),
            make_run("warm", 3, 4, "admit", "admit", 0.0, 4.8, 5.5, 1.0, 100.0),
        ]
        summary = kos_ci_sustained_summary.summarize_sustained_runs(runs, min_runs_per_mode=3)
        self.assertEqual(summary["cohort"]["target_suggested_j"], 4)
        self.assertEqual(summary["comparable_counts"], {"baseline-nocas": 3, "cold": 3, "warm": 3})
        self.assertEqual(summary["excluded_count"], 2)
        self.assertTrue(summary["gates"]["sufficient_samples"])
        self.assertTrue(summary["gates"]["hit_rate_ge_80_pct"])
        self.assertTrue(summary["gates"]["median_total_speedup_ge_20_pct"])
        self.assertTrue(summary["gates"]["ci_speedup_proven"])

        # Now test failing gate when hit rate < 80%
        runs_low_hit = [dict(r, cache={**(r["cache"]), "hit_rate_pct": 50.0}) if r["mode"] == "warm" else r for r in runs]
        summary_low = kos_ci_sustained_summary.summarize_sustained_runs(runs_low_hit, min_runs_per_mode=3)
        self.assertFalse(summary_low["gates"]["hit_rate_ge_80_pct"])
        self.assertFalse(summary_low["gates"]["ci_speedup_proven"])

    def test_parse_swift62_replay_remarks(self) -> None:
        sample = chr(10).join([
            "<unknown>:0: remark: replay output file '<cached-diagnostics>': key 'llvmcas://aaa'",
            "<unknown>:0: remark: replay output file '/dd/a.o': key 'llvmcas://aaa'",
            "<unknown>:0: remark: replay output file '<cached-diagnostics>': key 'llvmcas://bbb'",
            "<unknown>:0: remark: replay output file '/dd/b.o': key 'llvmcas://bbb'",
        ])
        parsed = kos_ci_real_runner_bench.parse_cache_metrics(sample)
        self.assertEqual(parsed["hits"], 2)
        self.assertEqual(parsed["misses"], 0)
        self.assertEqual(parsed["total_tasks"], 2)
        self.assertEqual(parsed["hit_rate_pct"], 100.0)
        self.assertEqual(parsed["metrics_source"], "swiftc_replay_remarks")

if __name__ == "__main__":
    unittest.main()
