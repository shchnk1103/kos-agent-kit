#!/usr/bin/env python3
"""Hash-bound, size-bounded sparse CAS archive pack/unpack helper.

Handles LLVM OnDiskCAS sparse files (tens of GiB apparent, tens of MiB
allocated) using POSIX SEEK_DATA/SEEK_HOLE without relying on GNU tar.
"""

from __future__ import annotations

import argparse
import errno
import gzip
import hashlib
import json
import os
import struct
import sys
import time
from pathlib import Path
from typing import Any

MAGIC = b"KOSCAS01"
SCHEMA = "kos-cas-sparse-archive-v1"
ARCHIVE_NAME = "cas.sparse.gz"
MANIFEST_NAME = "cas.manifest.json"
DEFAULT_MAX_ARCHIVE_BYTES = 100 * 1024 * 1024      # 100 MiB compressed
DEFAULT_MAX_ALLOCATED_BYTES = 256 * 1024 * 1024    # 256 MiB allocated on disk
CHUNK_SIZE = 1024 * 1024                           # 1 MiB
SCAN_BLOCK = 64 * 1024                             # 64 KiB fallback zero-block scan

ENTRY_EOF = 0
ENTRY_DIR = 1
ENTRY_FILE = 2


def measure_tree(root: Path) -> dict[str, int]:
    """Return file_count, apparent_bytes, and allocated_bytes for a directory."""
    file_count = 0
    apparent = 0
    allocated = 0
    if not root.exists():
        return {"file_count": 0, "apparent_bytes": 0, "allocated_bytes": 0}
    for dirpath, _dirnames, filenames in os.walk(root):
        for name in filenames:
            p = os.path.join(dirpath, name)
            try:
                st = os.lstat(p)
            except FileNotFoundError:
                continue
            if os.path.isfile(p) and not os.path.islink(p):
                file_count += 1
                apparent += st.st_size
                allocated += getattr(st, "st_blocks", 0) * 512
    return {
        "file_count": file_count,
        "apparent_bytes": apparent,
        "allocated_bytes": allocated,
    }


def _iter_extents(fd: int, file_size: int):
    """Yield (offset, data) non-zero extents using SEEK_DATA/SEEK_HOLE with fallback."""
    if file_size <= 0:
        return
    seek_data = getattr(os, "SEEK_DATA", None)
    seek_hole = getattr(os, "SEEK_HOLE", None)
    use_seek = seek_data is not None and seek_hole is not None
    pos = 0
    if use_seek:
        while pos < file_size:
            try:
                data_start = os.lseek(fd, pos, seek_data)
            except OSError as exc:
                if exc.errno == errno.ENXIO:
                    return
                use_seek = False
                break
            if data_start >= file_size:
                return
            try:
                hole_start = os.lseek(fd, data_start, seek_hole)
            except OSError:
                hole_start = file_size
            end = min(hole_start, file_size)
            cur = data_start
            os.lseek(fd, cur, os.SEEK_SET)
            while cur < end:
                to_read = min(CHUNK_SIZE, end - cur)
                buf = os.read(fd, to_read)
                if not buf:
                    break
                yield cur, buf
                cur += len(buf)
            pos = end
        if use_seek:
            return

    # Portable fallback: skip all-zero 64 KiB blocks.
    os.lseek(fd, 0, os.SEEK_SET)
    offset = 0
    while offset < file_size:
        buf = os.read(fd, SCAN_BLOCK)
        if not buf:
            break
        if any(buf):
            yield offset, buf
        offset += len(buf)


def _sha256_file(path: Path) -> tuple[str, int]:
    h = hashlib.sha256()
    total = 0
    with path.open("rb") as f:
        while True:
            chunk = f.read(CHUNK_SIZE)
            if not chunk:
                break
            h.update(chunk)
            total += len(chunk)
    return h.hexdigest(), total


def _validate_rel_path(rel_path: str, dest_root: Path) -> Path:
    if not rel_path or rel_path.startswith("/") or "\\" in rel_path:
        raise ValueError(f"Unsafe archive path: {rel_path!r}")
    parts = Path(rel_path).parts
    if any(part in ("", ".", "..") for part in parts):
        raise ValueError(f"Path traversal in archive entry: {rel_path!r}")
    resolved_root = dest_root.resolve()
    target = (resolved_root / rel_path).resolve()
    if resolved_root != target and resolved_root not in target.parents:
        raise ValueError(f"Archive path escapes destination: {rel_path!r}")
    return target


def pack_sparse_cas(
    cas_root: Path,
    out_dir: Path,
    *,
    cache_scope: str = "",
    max_archive_bytes: int = DEFAULT_MAX_ARCHIVE_BYTES,
    max_allocated_bytes: int = DEFAULT_MAX_ALLOCATED_BYTES,
    compresslevel: int = 3,
) -> dict[str, Any]:
    """Pack cas_root into a hash-bound, size-bounded sparse archive."""
    t0 = time.monotonic()
    cas_root = cas_root.resolve()
    out_dir = out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    stats = measure_tree(cas_root)
    if stats["allocated_bytes"] > max_allocated_bytes:
        raise ValueError(
            f"CAS allocated bytes ({stats['allocated_bytes']}) exceed cap ({max_allocated_bytes})"
        )

    archive_path = out_dir / ARCHIVE_NAME
    manifest_path = out_dir / MANIFEST_NAME
    tmp_archive = out_dir / f".{ARCHIVE_NAME}.tmp"

    file_count = 0
    apparent_bytes = 0
    extents_written = 0
    raw_extent_bytes = 0

    try:
        with gzip.open(tmp_archive, "wb", compresslevel=compresslevel) as gz:
            gz.write(MAGIC)
            for dirpath, dirnames, filenames in os.walk(cas_root):
                dirnames.sort()
                filenames.sort()
                rel_dir = os.path.relpath(dirpath, cas_root)
                if rel_dir != ".":
                    rel_bytes = rel_dir.encode("utf-8")
                    st_d = os.lstat(dirpath)
                    gz.write(struct.pack("<BI", ENTRY_DIR, len(rel_bytes)))
                    gz.write(rel_bytes)
                    gz.write(struct.pack("<I", st_d.st_mode & 0o777))
                for name in filenames:
                    full = os.path.join(dirpath, name)
                    st = os.lstat(full)
                    if not os.path.isfile(full) or os.path.islink(full):
                        continue
                    rel = os.path.relpath(full, cas_root)
                    rel_bytes = rel.encode("utf-8")
                    gz.write(struct.pack("<BI", ENTRY_FILE, len(rel_bytes)))
                    gz.write(rel_bytes)
                    gz.write(struct.pack("<IQ", st.st_mode & 0o777, st.st_size))
                    fd = os.open(full, os.O_RDONLY)
                    try:
                        for ext_off, ext_buf in _iter_extents(fd, st.st_size):
                            gz.write(struct.pack("<QQ", ext_off, len(ext_buf)))
                            gz.write(ext_buf)
                            extents_written += 1
                            raw_extent_bytes += len(ext_buf)
                    finally:
                        os.close(fd)
                    gz.write(struct.pack("<QQ", 0, 0))
                    file_count += 1
                    apparent_bytes += st.st_size
            gz.write(struct.pack("<B", ENTRY_EOF))

        archive_sha256, archive_bytes = _sha256_file(tmp_archive)
        if archive_bytes > max_archive_bytes:
            tmp_archive.unlink(missing_ok=True)
            raise ValueError(
                f"Compressed archive bytes ({archive_bytes}) exceed cap ({max_archive_bytes})"
            )
        tmp_archive.replace(archive_path)
    except Exception:
        tmp_archive.unlink(missing_ok=True)
        raise

    manifest: dict[str, Any] = {
        "schema": SCHEMA,
        "archive_filename": ARCHIVE_NAME,
        "archive_sha256": archive_sha256,
        "archive_bytes": archive_bytes,
        "file_count": file_count,
        "apparent_bytes": apparent_bytes,
        "allocated_bytes": stats["allocated_bytes"],
        "raw_extent_bytes": raw_extent_bytes,
        "extents_written": extents_written,
        "max_archive_bytes": max_archive_bytes,
        "max_allocated_bytes": max_allocated_bytes,
        "cache_scope": cache_scope,
        "bounded_ok": True,
    }
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    manifest["pack_s"] = round(time.monotonic() - t0, 4)
    return manifest


def _read_exact(stream, n: int) -> bytes:
    buf = stream.read(n)
    if len(buf) != n:
        raise ValueError(f"Unexpected EOF in archive (wanted {n} bytes, got {len(buf)})")
    return buf


def unpack_sparse_cas(
    archive_dir: Path,
    dest_root: Path,
    *,
    expected_scope: str | None = None,
    max_archive_bytes: int = DEFAULT_MAX_ARCHIVE_BYTES,
    max_allocated_bytes: int = DEFAULT_MAX_ALLOCATED_BYTES,
) -> dict[str, Any]:
    """Verify SHA-256 & bounds of sparse CAS archive, then unpack into dest_root."""
    t0 = time.monotonic()
    archive_dir = archive_dir.resolve()
    dest_root = dest_root.resolve()
    manifest_path = archive_dir / MANIFEST_NAME
    archive_path = archive_dir / ARCHIVE_NAME

    if not manifest_path.is_file() or not archive_path.is_file():
        return {
            "present": False,
            "verified": False,
            "reason": "archive_or_manifest_missing",
            "unpack_s": round(time.monotonic() - t0, 4),
        }

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest.get("schema") != SCHEMA:
        raise ValueError(f"Unsupported archive schema: {manifest.get('schema')!r}")
    if expected_scope and manifest.get("cache_scope") != expected_scope:
        raise ValueError(
            f"Cache scope mismatch: manifest={manifest.get('cache_scope')!r} expected={expected_scope!r}"
        )
    if int(manifest.get("allocated_bytes", 0)) > max_allocated_bytes:
        raise ValueError("Manifest allocated_bytes exceeds max_allocated_bytes cap")

    actual_sha256, actual_bytes = _sha256_file(archive_path)
    if actual_bytes > max_archive_bytes:
        raise ValueError(f"Archive bytes ({actual_bytes}) exceed max_archive_bytes ({max_archive_bytes})")
    if actual_bytes != int(manifest.get("archive_bytes", -1)):
        raise ValueError(
            f"Archive byte length mismatch: actual={actual_bytes} manifest={manifest.get('archive_bytes')}"
        )
    if actual_sha256 != manifest.get("archive_sha256"):
        raise ValueError(
            f"Archive SHA-256 mismatch: actual={actual_sha256} manifest={manifest.get('archive_sha256')}"
        )

    dest_root.mkdir(parents=True, exist_ok=True)
    files_unpacked = 0
    apparent_unpacked = 0
    raw_extent_unpacked = 0

    with gzip.open(archive_path, "rb") as gz:
        magic = _read_exact(gz, len(MAGIC))
        if magic != MAGIC:
            raise ValueError(f"Invalid archive magic: {magic!r}")
        while True:
            (etype,) = struct.unpack("<B", _read_exact(gz, 1))
            if etype == ENTRY_EOF:
                break
            (path_len,) = struct.unpack("<I", _read_exact(gz, 4))
            rel_path = _read_exact(gz, path_len).decode("utf-8")
            target = _validate_rel_path(rel_path, dest_root)
            if etype == ENTRY_DIR:
                (mode,) = struct.unpack("<I", _read_exact(gz, 4))
                target.mkdir(parents=True, exist_ok=True)
                os.chmod(target, mode & 0o777 or 0o755)
            elif etype == ENTRY_FILE:
                mode, file_size = struct.unpack("<IQ", _read_exact(gz, 12))
                target.parent.mkdir(parents=True, exist_ok=True)
                fd = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, mode & 0o777 or 0o644)
                try:
                    os.ftruncate(fd, file_size)
                    while True:
                        ext_off, ext_len = struct.unpack("<QQ", _read_exact(gz, 16))
                        if ext_off == 0 and ext_len == 0:
                            break
                        raw_extent_unpacked += ext_len
                        if raw_extent_unpacked > max_allocated_bytes * 2:
                            raise ValueError("Unpacked extent bytes exceed safety cap")
                        os.lseek(fd, ext_off, os.SEEK_SET)
                        rem = ext_len
                        while rem > 0:
                            chunk = _read_exact(gz, min(CHUNK_SIZE, rem))
                            written = 0
                            while written < len(chunk):
                                written += os.write(fd, chunk[written:])
                            rem -= len(chunk)
                finally:
                    os.close(fd)
                files_unpacked += 1
                apparent_unpacked += file_size
            else:
                raise ValueError(f"Unknown archive entry type: {etype}")

    if files_unpacked != int(manifest.get("file_count", -1)):
        raise ValueError(
            f"Unpacked file count mismatch: actual={files_unpacked} manifest={manifest.get('file_count')}"
        )
    if apparent_unpacked != int(manifest.get("apparent_bytes", -1)):
        raise ValueError(
            f"Unpacked apparent bytes mismatch: actual={apparent_unpacked} manifest={manifest.get('apparent_bytes')}"
        )

    post_stats = measure_tree(dest_root)
    return {
        "present": True,
        "verified": True,
        "archive_sha256": actual_sha256,
        "archive_bytes": actual_bytes,
        "files_unpacked": files_unpacked,
        "apparent_bytes": apparent_unpacked,
        "allocated_bytes_after_unpack": post_stats["allocated_bytes"],
        "bounded_ok": True,
        "unpack_s": round(time.monotonic() - t0, 4),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="kos_cas_archive.py")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_pack = sub.add_parser("pack")
    p_pack.add_argument("--cas-root", required=True)
    p_pack.add_argument("--out-dir", required=True)
    p_pack.add_argument("--cache-scope", default="")
    p_pack.add_argument("--max-archive-bytes", type=int, default=DEFAULT_MAX_ARCHIVE_BYTES)
    p_pack.add_argument("--max-allocated-bytes", type=int, default=DEFAULT_MAX_ALLOCATED_BYTES)

    p_unpack = sub.add_parser("unpack")
    p_unpack.add_argument("--archive-dir", required=True)
    p_unpack.add_argument("--dest-root", required=True)
    p_unpack.add_argument("--expected-scope", default=None)
    p_unpack.add_argument("--max-archive-bytes", type=int, default=DEFAULT_MAX_ARCHIVE_BYTES)
    p_unpack.add_argument("--max-allocated-bytes", type=int, default=DEFAULT_MAX_ALLOCATED_BYTES)

    args = parser.parse_args(argv)
    if args.cmd == "pack":
        res = pack_sparse_cas(
            Path(args.cas_root),
            Path(args.out_dir),
            cache_scope=args.cache_scope,
            max_archive_bytes=args.max_archive_bytes,
            max_allocated_bytes=args.max_allocated_bytes,
        )
        print(json.dumps(res, indent=2, sort_keys=True))
        return 0
    if args.cmd == "unpack":
        res = unpack_sparse_cas(
            Path(args.archive_dir),
            Path(args.dest_root),
            expected_scope=args.expected_scope,
            max_archive_bytes=args.max_archive_bytes,
            max_allocated_bytes=args.max_allocated_bytes,
        )
        print(json.dumps(res, indent=2, sort_keys=True))
        return 0 if res.get("verified") or not res.get("present") else 2
    return 64


if __name__ == "__main__":
    sys.exit(main())
