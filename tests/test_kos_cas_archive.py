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


if __name__ == "__main__":
    unittest.main()
