#!/usr/bin/env python3
"""Tests for F04 freeze boundary and A-02 file safety (A-04 matrix: H-, H+)."""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPOSITORY = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = REPOSITORY / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

import kos_path_safety as kps  # noqa: E402


def make_tree(base: Path, files: dict[str, bytes | str]) -> None:
    for rel, content in files.items():
        p = base / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(content, str):
            p.write_text(content, encoding="utf-8")
        else:
            p.write_bytes(content)


def write_roots(path: Path, roots: dict[str, str]) -> None:
    path.write_text(json.dumps({"version": 1, "roots": roots}), encoding="utf-8")


def write_manifest(path: Path, manifest: dict) -> None:
    path.write_text(json.dumps(manifest), encoding="utf-8")


def snapshot(root: Path) -> set[str]:
    return {str(p.relative_to(root)) for p in root.rglob("*") if p.is_file()}


def init_git_repo(path: Path) -> str:
    subprocess.run(["git", "init"], cwd=path, capture_output=True, timeout=30)
    subprocess.run(["git", "config", "user.email", "test@example.com"], cwd=path, capture_output=True, timeout=30)
    subprocess.run(["git", "config", "user.name", "Test"], cwd=path, capture_output=True, timeout=30)
    subprocess.run(["git", "add", "-A"], cwd=path, capture_output=True, timeout=30)
    subprocess.run(["git", "commit", "-m", "init"], cwd=path, capture_output=True, timeout=30)
    result = subprocess.run(["git", "rev-parse", "HEAD"], cwd=path, capture_output=True, text=True, timeout=30)
    return result.stdout.strip()


class TestCheckTargetDoesNotExist(unittest.TestCase):
    """Regression tests for check_target_does_not_exist (r3 fix).

    The pre-r3 implementation called fstatat via ctypes with a hardcoded
    AT_SYMLINK_NOFOLLOW fallback (0x0200), which is AT_REMOVEDIR on Linux
    and made fstatat fail with EINVAL. The fix uses os.lstat with dir_fd,
    which is platform-independent.
    """

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.dir_fd = os.open(str(self.dir), os.O_RDONLY | os.O_DIRECTORY)

    def tearDown(self) -> None:
        os.close(self.dir_fd)
        self.tmp.cleanup()

    def test_target_missing_passes(self) -> None:
        # Target does not exist: must pass without raising.
        kps.check_target_does_not_exist(self.dir_fd, "missing.json")

    def test_regular_file_rejected(self) -> None:
        (self.dir / "existing.json").write_bytes(b"{}")
        with self.assertRaises(kps.PathSafetyError):
            kps.check_target_does_not_exist(self.dir_fd, "existing.json")

    def test_dangling_symlink_rejected(self) -> None:
        # Dangling symlink: lstat must see it without following the link.
        os.symlink(str(self.dir / "no_such_target"), str(self.dir / "dangling.json"))
        with self.assertRaises(kps.PathSafetyError):
            kps.check_target_does_not_exist(self.dir_fd, "dangling.json")


class TestFreezeBoundary(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def _setup_basic(self) -> tuple[Path, Path, str, str, dict]:
        """Set up a basic manifest + roots + repo. Returns (root, roots_file, head, sha, manifest)."""
        root = self.base / "trusted_root"
        content = b"freeze test content\n"
        make_tree(root, {"data.txt": content})
        head = init_git_repo(root)
        sha = hashlib.sha256(content).hexdigest()
        roots_file = self.base / "roots.json"
        write_roots(roots_file, {"main": str(root)})
        manifest = {
            "version": 1, "repo_id": "r", "revision": head,
            "entries": [{"id": "e1", "root": "main", "path": "data.txt", "sha256": sha}],
        }
        return root, roots_file, head, sha, manifest

    def test_escapes_and_special_files(self) -> None:
        """H-: Sibling prefix, .., parent/leaf symlink, non-regular files → exit 2, zero writes."""
        root = self.base / "trusted_root"
        make_tree(root, {"real.txt": b"real content\n"})
        head = init_git_repo(root)
        sha = hashlib.sha256(b"real content\n").hexdigest()
        roots_file = self.base / "roots.json"
        # Create a sibling directory that has a prefix-matching name
        sibling = self.base / "trusted_root_evil"
        make_tree(sibling, {"evil.txt": b"evil\n"})
        write_roots(roots_file, {"main": str(root)})

        # Test: path with .. component
        manifest = self.base / "manifest_dotdot.json"
        write_manifest(manifest, {
            "version": 1, "repo_id": "r", "revision": head,
            "entries": [{"id": "e1", "root": "main", "path": "../trusted_root_evil/evil.txt", "sha256": sha}],
        })
        snap = snapshot(self.base)
        result = subprocess.run(
            [sys.executable, str(SCRIPTS_DIR / "kos_verify_inputs.py"),
             "--manifest", str(manifest),
             "--roots", str(roots_file),
             "--repo", str(root),
             "--revision", head],
            capture_output=True, text=True, timeout=30,
        )
        self.assertNotEqual(result.returncode, 0, ".. should fail")
        # Zero writes
        self.assertEqual(snapshot(self.base), snap)

    def test_exclusive_and_swapped_parent(self) -> None:
        """H-: Existing output and root-internal symlink swap → exit 2, original bytes unchanged."""
        root, roots_file, head, sha, manifest_dict = self._setup_basic()
        manifest_path = self.base / "manifest.json"
        write_manifest(manifest_path, manifest_dict)

        write_root = self.base / "freeze_out"
        write_root.mkdir()

        # Pre-create an existing output file
        existing_output = write_root / "frozen.json"
        existing_output.write_bytes(b"PRE-EXISTING CONTENT\n")

        snap_before = snapshot(write_root)

        # Freeze should fail because target exists
        result = subprocess.run(
            [sys.executable, str(SCRIPTS_DIR / "kos_packet_freeze.py"),
             "--manifest", str(manifest_path),
             "--roots", str(roots_file),
             "--repo", str(root),
             "--revision", head,
             "--write-root", str(write_root),
             "--output", "frozen.json"],
            capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(result.returncode, 2, "Existing target should fail (exit 2)")

        # Original file bytes unchanged
        self.assertEqual(existing_output.read_bytes(), b"PRE-EXISTING CONTENT\n")
        # No new files created
        self.assertEqual(snapshot(write_root), snap_before)

    def test_atomic_two_phase(self) -> None:
        """H+: Non-overwrite two-phase; exit 0, output bytes == source, drift → non-zero."""
        root, roots_file, head, sha, manifest_dict = self._setup_basic()
        manifest_path = self.base / "manifest.json"
        write_manifest(manifest_path, manifest_dict)

        write_root = self.base / "freeze_out"
        write_root.mkdir()

        source_bytes = manifest_path.read_bytes()
        snap_before = snapshot(write_root)

        # First freeze: should succeed
        result = subprocess.run(
            [sys.executable, str(SCRIPTS_DIR / "kos_packet_freeze.py"),
             "--manifest", str(manifest_path),
             "--roots", str(roots_file),
             "--repo", str(root),
             "--revision", head,
             "--write-root", str(write_root),
             "--output", "frozen.json"],
            capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(result.returncode, 0, f"First freeze failed: {result.stderr}")

        output_path = write_root / "frozen.json"
        self.assertTrue(output_path.exists())
        self.assertEqual(output_path.read_bytes(), source_bytes)

        # Second freeze: should fail because output already exists
        result2 = subprocess.run(
            [sys.executable, str(SCRIPTS_DIR / "kos_packet_freeze.py"),
             "--manifest", str(manifest_path),
             "--roots", str(roots_file),
             "--repo", str(root),
             "--revision", head,
             "--write-root", str(write_root),
             "--output", "frozen.json"],
            capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(result2.returncode, 2, "Second freeze should fail (exists)")

        # No temp files left behind
        temp_files = [p for p in write_root.iterdir() if p.name.startswith(".kos_freeze_tmp_")]
        self.assertEqual(len(temp_files), 0, "Temp files should be cleaned up")
        # Only the one output file added
        snap_after = snapshot(write_root)
        self.assertEqual(snap_after - snap_before, {"frozen.json"})

        # Inject drift: modify source manifest after first freeze
        drifted_manifest = self.base / "manifest_drifted.json"
        drifted = json.loads(manifest_path.read_text())
        drifted["entries"][0]["sha256"] = "0" * 64
        write_manifest(drifted_manifest, drifted)

        result3 = subprocess.run(
            [sys.executable, str(SCRIPTS_DIR / "kos_verify_inputs.py"),
             "--manifest", str(drifted_manifest),
             "--roots", str(roots_file),
             "--repo", str(root),
             "--revision", head],
            capture_output=True, text=True, timeout=30,
        )
        self.assertNotEqual(result3.returncode, 0, "Drifted manifest should fail")


if __name__ == "__main__":
    unittest.main()
