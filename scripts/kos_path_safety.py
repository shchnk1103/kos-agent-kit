#!/usr/bin/env python3
"""Shared path-security primitives for KOS backflow tools (A-02).

This module implements the file-boundary and concurrency contract from the
frozen design (A-02):

* All read roots are explicitly provided via ``--roots`` config.
* The repo root is read-only and is NOT automatically a write root.
* Roots must be pre-existing non-symlink directories.
* Every path component rejects symlinks (parent chain and leaf).
* Containment is checked by real component traversal, never by string prefix.
* Only regular files are accepted as read leaves; missing → MISSING.
* Write targets: parent must exist as non-symlink dirs, target must not exist.
* Output uses ``O_CREAT|O_EXCL|O_NOFOLLOW`` temp, fsync, verify bytes,
  then atomic no-replace publish (``linkat`` / hard link), then clean temp.
* Failure only cleans temp files created by THIS call; never deletes
  pre-existing files.
* Platform without equivalent safe primitives → fail closed.

Standard library only. No network, no project state mutation.
"""

from __future__ import annotations

import ctypes
import ctypes.util
import errno
import hashlib
import json
import os
import stat
import sys
from dataclasses import dataclass, field
from pathlib import PurePosixPath
from typing import Any

# ---------------------------------------------------------------------------
# OS-level constants and libc bindings
# ---------------------------------------------------------------------------

_libc = ctypes.CDLL(ctypes.util.find_library("c"), use_errno=True)

# File-open flags — use os module for platform-correct values
_O_RDONLY = os.O_RDONLY
_O_WRONLY = os.O_WRONLY
_O_CREAT = getattr(os, "O_CREAT", 0o100)
_O_EXCL = getattr(os, "O_EXCL", 0o200)
_O_NOFOLLOW = getattr(os, "O_NOFOLLOW", 0)
_O_DIRECTORY = getattr(os, "O_DIRECTORY", 0)
_O_CLOEXEC = getattr(os, "O_CLOEXEC", 0)

# AT_FDCWD and AT_ flags
_AT_FDCWD = getattr(os, "AT_FDCWD", -100)
# AT_SYMLINK_NOFOLLOW: macOS/BSD = 0x0200, Linux = 0x1000
_AT_SYMLINK_NOFOLLOW = getattr(os, "AT_SYMLINK_NOFOLLOW", 0x0200)

# linkat signature: int linkat(int olddirfd, const char *oldpath,
#                                int newdirfd, const char *newpath, int flags)
_libc.linkat.argtypes = [
    ctypes.c_int, ctypes.c_char_p,
    ctypes.c_int, ctypes.c_char_p, ctypes.c_int,
]
_libc.linkat.restype = ctypes.c_int

_libc.openat.argtypes = [ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_int]
_libc.openat.restype = ctypes.c_int

_libc.fstat.argtypes = [ctypes.c_int, ctypes.c_void_p]
_libc.fstat.restype = ctypes.c_int

_libc.fstatat.argtypes = [ctypes.c_int, ctypes.c_char_p, ctypes.c_void_p, ctypes.c_int]
_libc.fstatat.restype = ctypes.c_int

_libc.unlinkat.argtypes = [ctypes.c_int, ctypes.c_char_p, ctypes.c_int]
_libc.unlinkat.restype = ctypes.c_int

# _AT_REMOVEDIR for unlinkat
_AT_REMOVEDIR = 0x200


def _check_platform() -> None:
    """Verify the platform supports the safe primitives we need."""
    if sys.platform != "darwin" and not sys.platform.startswith("linux"):
        raise PathSafetyError(
            "platform does not provide required safe primitives (openat/O_NOFOLLOW/linkat)"
        )
    if _libc._handle is None or not hasattr(_libc, "linkat"):
        raise PathSafetyError("libc linkat not available")


class PathSafetyError(Exception):
    """Raised when a path-safety contract violation is detected."""


# ---------------------------------------------------------------------------
# Stat result wrapper
# ---------------------------------------------------------------------------

class StatResult:
    __slots__ = ("st_mode", "st_ino", "st_dev", "st_size")

    def __init__(self, buf: ctypes.Array) -> None:
        # struct stat layout differs by platform, but st_mode, st_ino,
        # st_dev, st_size are always near the start. We use fstatat via
        # the C struct. On macOS, struct stat is 144 bytes; on Linux 128/144.
        # Instead of parsing the raw buffer, we fall back to os.fstat which
        # Python wraps correctly. This is safe because we already hold the fd.
        pass

    @staticmethod
    def from_fd(fd: int) -> os.stat_result:
        return os.fstat(fd)


# ---------------------------------------------------------------------------
# JSON loading with strict parsing (no duplicate keys, UTF-8)
# ---------------------------------------------------------------------------

class StrictJSONError(Exception):
    """Raised when JSON is malformed or contains duplicate keys."""


def _check_duplicate_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    seen: set[str] = set()
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in seen:
            raise StrictJSONError(f"duplicate key: {key!r}")
        seen.add(key)
        result[key] = value
    return result


def load_strict_json(path: str) -> Any:
    """Load JSON from a file path with strict UTF-8 parsing and duplicate-key rejection."""
    try:
        with open(path, "rb") as f:
            raw = f.read()
    except OSError as exc:
        raise PathSafetyError(f"cannot read {path}: {exc}") from exc
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise StrictJSONError(f"not valid UTF-8: {path}") from exc
    try:
        return json.loads(text, object_pairs_hook=_check_duplicate_keys)
    except json.JSONDecodeError as exc:
        raise StrictJSONError(f"invalid JSON: {path}: {exc}") from exc


# ---------------------------------------------------------------------------
# Roots configuration
# ---------------------------------------------------------------------------

@dataclass
class RootsConfig:
    """Parsed ``--roots`` configuration: ``{version:1, roots:{name:absolute_path}}``."""

    roots: dict[str, str] = field(default_factory=dict)

    @classmethod
    def load(cls, path: str) -> "RootsConfig":
        data = load_strict_json(path)
        if not isinstance(data, dict):
            raise PathSafetyError("roots config must be a JSON object")
        if data.get("version") != 1:
            raise PathSafetyError(f"unsupported roots version: {data.get('version')!r}")
        roots = data.get("roots")
        if not isinstance(roots, dict) or not roots:
            raise PathSafetyError("roots must be a non-empty object")
        validated: dict[str, str] = {}
        for name, val in roots.items():
            if not isinstance(name, str) or not name:
                raise PathSafetyError("root name must be non-empty string")
            if not isinstance(val, str) or not val:
                raise PathSafetyError(f"root {name!r} path must be non-empty string")
            if not os.path.isabs(val):
                raise PathSafetyError(f"root {name!r} path must be absolute: {val}")
            validated[name] = val
        return cls(roots=validated)

    def get_root(self, name: str) -> str:
        if name not in self.roots:
            raise PathSafetyError(f"unknown root: {name!r}")
        return self.roots[name]


# ---------------------------------------------------------------------------
# Path component validation
# ---------------------------------------------------------------------------

def validate_relative_path(rel: str) -> list[str]:
    """Validate a relative path: no empty components, no '.', no '..', not absolute."""
    if not rel:
        raise PathSafetyError("relative path is empty")
    if os.path.isabs(rel):
        raise PathSafetyError(f"relative path must not be absolute: {rel}")
    parts = PurePosixPath(rel).parts
    components: list[str] = []
    for part in parts:
        if not part:
            raise PathSafetyError(f"empty component in path: {rel}")
        if part == ".":
            raise PathSafetyError(f"'.' component not allowed: {rel}")
        if part == "..":
            raise PathSafetyError(f"'..' component not allowed: {rel}")
        components.append(part)
    if not components:
        raise PathSafetyError(f"no valid components in path: {rel}")
    return components


def is_path_under_root(root_abs: str, target_abs: str) -> bool:
    """Check if target_abs is genuinely under root_abs by component comparison.

    This does NOT use string prefix: ``/a/root2`` is NOT under ``/a/root``.
    """
    root_parts = PurePosixPath(root_abs).parts
    target_parts = PurePosixPath(target_abs).parts
    if len(target_parts) <= len(root_parts):
        return False
    return target_parts[: len(root_parts)] == root_parts


# ---------------------------------------------------------------------------
# Safe directory fd opening with O_NOFOLLOW | O_DIRECTORY
# ---------------------------------------------------------------------------

def open_dir_fd(parent_fd: int, name: str) -> int:
    """Open a directory by name relative to parent_fd, with O_NOFOLLOW | O_DIRECTORY."""
    flags = _O_RDONLY | _O_NOFOLLOW | _O_DIRECTORY | _O_CLOEXEC
    try:
        fd = os.open(name, flags, dir_fd=parent_fd)
    except OSError as exc:
        raise PathSafetyError(
            f"openat(O_NOFOLLOW|O_DIRECTORY) failed for {name!r}: {exc}"
        ) from exc
    return fd


def open_root_fd(root_abs: str) -> int:
    """Open a root directory fd by walking from '/' with O_NOFOLLOW | O_DIRECTORY.

    This verifies every component of the root path is a non-symlink directory.
    """
    parts = [p for p in PurePosixPath(root_abs).parts if p]
    try:
        fd = os.open("/", _O_RDONLY | _O_NOFOLLOW | _O_DIRECTORY | _O_CLOEXEC)
    except OSError as exc:
        raise PathSafetyError(f"cannot open '/': {exc}") from exc
    try:
        for part in parts:
            child_fd = open_dir_fd(fd, part)
            os.close(fd)
            fd = child_fd
    except Exception:
        os.close(fd)
        raise
    return fd


def open_regular_file_fd(parent_fd: int, name: str) -> tuple[int, os.stat_result]:
    """Open a regular file relative to parent_fd with O_NOFOLLOW.

    Returns (fd, stat_result). Rejects symlinks, directories, FIFOs, devices.
    """
    flags = _O_RDONLY | _O_NOFOLLOW | _O_CLOEXEC
    try:
        fd = os.open(name, flags, dir_fd=parent_fd)
    except OSError as exc:
        err = exc.errno
        if err == errno.ENOENT:
            raise PathSafetyError(f"file not found: {name!r}") from exc
        if err == errno.ELOOP:
            raise PathSafetyError(f"symlink rejected (ELOOP): {name!r}") from exc
        raise PathSafetyError(
            f"openat(O_NOFOLLOW) failed for {name!r}: {exc}"
        ) from exc
    st = os.fstat(fd)
    mode = st.st_mode
    if stat.S_ISLNK(mode):
        os.close(fd)
        raise PathSafetyError(f"symlink rejected: {name!r}")
    if not stat.S_ISREG(mode):
        os.close(fd)
        raise PathSafetyError(
            f"not a regular file: {name!r} (mode={oct(mode)})"
        )
    return fd, st


def read_file_bytes(parent_fd: int, components: list[str]) -> bytes:
    """Safely read file bytes by walking components with O_NOFOLLOW.

    Opens each intermediate directory with O_NOFOLLOW | O_DIRECTORY,
    then opens the leaf with O_NOFOLLOW and verifies it's a regular file.
    """
    if not components:
        raise PathSafetyError("no path components")
    cur_fd = parent_fd
    opened_fds: list[int] = []
    try:
        for comp in components[:-1]:
            child_fd = open_dir_fd(cur_fd, comp)
            opened_fds.append(child_fd)
            cur_fd = child_fd
        fd, _st = open_regular_file_fd(cur_fd, components[-1])
        try:
            return os.read(fd, 1024 * 1024 * 64)  # 64 MiB cap
        finally:
            os.close(fd)
    finally:
        for fd in reversed(opened_fds):
            try:
                os.close(fd)
            except OSError:
                pass


def sha256_bytes(data: bytes) -> str:
    """Compute hex SHA-256 of raw bytes."""
    return hashlib.sha256(data).hexdigest()


def sha256_hex_is_valid(value: str) -> bool:
    """Check if a string is a valid 64-char lowercase hex SHA-256."""
    if not isinstance(value, str) or len(value) != 64:
        return False
    try:
        int(value, 16)
    except (ValueError, TypeError):
        return False
    return value.lower() == value


def is_full_git_commit_id(value: str) -> bool:
    """Check if a string is a valid 40-char lowercase hex git commit ID."""
    if not isinstance(value, str) or len(value) != 40:
        return False
    try:
        int(value, 16)
    except (ValueError, TypeError):
        return False
    return value.lower() == value


# ---------------------------------------------------------------------------
# Write-side: exclusive temp + atomic no-replace publish
# ---------------------------------------------------------------------------

def atomic_publish(
    write_root_fd: int,
    target_name: str,
    source_bytes: bytes,
) -> str:
    """Write source_bytes to target_name under write_root_fd atomically.

    Steps:
    1. Create temp file with O_CREAT|O_EXCL|O_NOFOLLOW in same dir.
    2. Write all bytes, fsync.
    3. Verify bytes match by re-reading.
    4. Publish via linkat (hard link) — fails if target exists (no replace).
    5. Unlink the temp file (cleanup this call's own object).
    6. Re-open target via parent fd, verify regular file + byte hash.

    Raises PathSafetyError on any failure. Only cleans up temp files
    created by THIS call. Never deletes pre-existing files.
    """
    import secrets

    temp_name = f".kos_freeze_tmp_{secrets.token_hex(16)}"

    # Step 1: Create temp with O_EXCL — use os.open for correct mode handling
    # (ctypes variadic openat can drop the mode arg on some platforms)
    open_flags = _O_WRONLY | _O_CREAT | _O_EXCL | _O_NOFOLLOW | _O_CLOEXEC
    try:
        temp_fd = os.open(temp_name, open_flags, 0o600, dir_fd=write_root_fd)
    except OSError as exc:
        raise PathSafetyError(f"cannot create temp file: {exc}") from exc

    try:
        # Step 2: Write all bytes
        written = 0
        view = memoryview(source_bytes)
        while written < len(source_bytes):
            n = os.write(temp_fd, view[written:])
            if n <= 0:
                raise PathSafetyError("short write during temp creation")
            written += n
        os.fsync(temp_fd)
        os.close(temp_fd)
        temp_fd = -1

        # Step 3: Verify temp bytes match
        temp_bytes = _read_via_fd(write_root_fd, [temp_name])
        if temp_bytes != source_bytes:
            raise PathSafetyError("temp file byte verification failed after write")

        # Step 4: Publish via linkat (no-replace atomic)
        # linkat with AT_SYMLINK_NOFOLLOW: creates hard link, fails if target exists
        rc = _libc.linkat(
            write_root_fd, temp_name.encode("utf-8"),
            write_root_fd, target_name.encode("utf-8"),
            0,  # no flags needed; linkat fails if target exists
        )
        if rc < 0:
            err = ctypes.get_errno()
            if err == errno.EEXIST:
                raise PathSafetyError(
                    f"target already exists, cannot publish: {target_name!r}"
                )
            raise PathSafetyError(
                f"linkat failed: {os.strerror(err)}"
            )

    finally:
        # Step 5: Clean up temp file (this call's own object)
        if temp_fd >= 0:
            try:
                os.close(temp_fd)
            except OSError:
                pass
        rc = _libc.unlinkat(write_root_fd, temp_name.encode("utf-8"), 0)
        if rc < 0:
            err = ctypes.get_errno()
            if err != errno.ENOENT:
                # Temp cleanup failed but we can't do much; report it
                pass

    # Step 6: Re-open target and verify
    final_bytes = _read_via_fd(write_root_fd, [target_name])
    if final_bytes != source_bytes:
        raise PathSafetyError("final output byte verification failed")

    return target_name


def _read_via_fd(parent_fd: int, components: list[str]) -> bytes:
    """Read file bytes via fd walk (reuses read_file_bytes)."""
    return read_file_bytes(parent_fd, components)


def check_target_does_not_exist(parent_fd: int, name: str) -> None:
    """Verify that target does not exist (regular file, symlink, or otherwise)."""
    # Use fstatat with AT_SYMLINK_NOFOLLOW to check existence without following.
    # Buffer must be large enough for struct stat (144+ bytes on macOS/Linux).
    buf = ctypes.create_string_buffer(512)
    ctypes.set_errno(0)
    rc = _libc.fstatat(parent_fd, name.encode("utf-8"), buf, _AT_SYMLINK_NOFOLLOW)
    if rc == 0:
        raise PathSafetyError(f"target already exists: {name!r}")
    err = ctypes.get_errno()
    if err != errno.ENOENT:
        raise PathSafetyError(
            f"fstatat failed for {name!r}: {os.strerror(err)}"
        )


def verify_host_preconditions(write_root_abs: str) -> None:
    """Verify host ownership and directory write permission for write root.

    Per A-02: write-root and its legal ancestors must be held by a trusted
    host environment that enforces access control. We verify:
    - The write root is a real directory (not symlink)
    - The current process owns it or has write permission
    - It's not a symlink

    This does NOT prove resistance against a malicious actor with the same
    rename privileges on the host parent directory.
    """
    # Verify write root is not a symlink (lstat)
    try:
        lst = os.lstat(write_root_abs)
    except OSError as exc:
        raise PathSafetyError(
            f"cannot lstat write root: {write_root_abs}: {exc}"
        ) from exc
    if stat.S_ISLNK(lst.st_mode):
        raise PathSafetyError(f"write root is a symlink: {write_root_abs}")
    if not stat.S_ISDIR(lst.st_mode):
        raise PathSafetyError(f"write root is not a directory: {write_root_abs}")
    # Check write permission
    if not os.access(write_root_abs, os.W_OK):
        raise PathSafetyError(f"no write permission on write root: {write_root_abs}")


# ---------------------------------------------------------------------------
# Output JSON helpers
# ---------------------------------------------------------------------------

NON_CLAIMS: dict[str, str] = {
    "runtime_identity": "UNKNOWN",
    "independence": "UNKNOWN",
    "human_auth": "UNKNOWN",
}

STATUS_PRIORITY = {
    "ERROR": 5,
    "MISMATCH": 4,
    "MISSING": 3,
    "UNKNOWN": 2,
    "SKIP": 1,
    "MATCH": 0,
}


@dataclass
class CheckItem:
    """A single machine-checkable item in the output JSON."""

    id: str
    status: str  # MATCH | MISMATCH | MISSING | UNKNOWN | SKIP | ERROR
    reason: str = ""

    def to_dict(self) -> dict[str, str]:
        return {"id": self.id, "status": self.status, "reason": self.reason}


def aggregate_status(items: list[CheckItem]) -> str:
    """Compute overall status from items.

    Priority: ERROR > MISMATCH > MISSING > UNKNOWN > SKIP > MATCH.
    Zero items or all SKIP → overall non-MATCH (exit 1).
    At least one required MATCH and all MATCH → MATCH.
    """
    if not items:
        return "SKIP"
    worst = "MATCH"
    all_skip = True
    for item in items:
        if item.status != "SKIP":
            all_skip = False
        if STATUS_PRIORITY[item.status] > STATUS_PRIORITY[worst]:
            worst = item.status
    if all_skip:
        return "SKIP"
    return worst


def exit_code_for_status(status: str, items: list[CheckItem]) -> int:
    """Compute exit code from status and items.

    0 = all required items MATCH and at least one required item.
    1 = parsed but at least one MISMATCH/MISSING/UNKNOWN/SKIP, partial match,
        or zero items / all skip.
    2 = CLI, config, parse, path, version, duplicate conflict, IO or Git object error.
    """
    if status == "ERROR":
        return 2
    if status == "MATCH":
        # Must have at least one non-SKIP item that is MATCH
        has_match = any(i.status == "MATCH" for i in items)
        return 0 if has_match else 1
    # MISMATCH, MISSING, UNKNOWN, SKIP
    return 1


def emit_json(items: list[CheckItem], status: str | None = None) -> str:
    """Emit versioned JSON to stdout."""
    if status is None:
        status = aggregate_status(items)
    output = {
        "version": 1,
        "status": status,
        "items": [item.to_dict() for item in items],
        "non_claims": dict(NON_CLAIMS),
    }
    return json.dumps(output, ensure_ascii=False, sort_keys=True)


def emit_error(message: str) -> str:
    """Emit ERROR status JSON."""
    output = {
        "version": 1,
        "status": "ERROR",
        "items": [],
        "non_claims": dict(NON_CLAIMS),
    }
    return json.dumps(output, ensure_ascii=False, sort_keys=True)
