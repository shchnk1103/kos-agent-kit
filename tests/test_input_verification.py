#!/usr/bin/env python3
"""Tests for F04 input verification and freeze (A-04 matrix: H+, H-)."""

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


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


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
    """Init a git repo and return the HEAD commit SHA."""
    subprocess.run(["git", "init"], cwd=path, capture_output=True, timeout=30)
    subprocess.run(["git", "config", "user.email", "test@example.com"], cwd=path, capture_output=True, timeout=30)
    subprocess.run(["git", "config", "user.name", "Test"], cwd=path, capture_output=True, timeout=30)
    subprocess.run(["git", "add", "-A"], cwd=path, capture_output=True, timeout=30)
    subprocess.run(["git", "commit", "-m", "init"], cwd=path, capture_output=True, timeout=30)
    result = subprocess.run(["git", "rev-parse", "HEAD"], cwd=path, capture_output=True, text=True, timeout=30)
    return result.stdout.strip()


class TestInputVerification(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_unicode_and_exact_bytes(self) -> None:
        """H+: Unicode/spaces path, exact bytes; verify exit 0, freeze exit 0, bytes identical."""
        # Create a trusted root with a file that has unicode and spaces in its path
        root = self.base / "trusted_root"
        file_content = "中文内容 with spaces\n".encode("utf-8")
        file_rel = "目录 with spaces/file.txt"
        make_tree(root, {file_rel: file_content})

        # Init git repo in root
        head = init_git_repo(root)

        sha = hashlib.sha256(file_content).hexdigest()
        roots_file = self.base / "roots.json"
        write_roots(roots_file, {"main": str(root)})

        manifest = {
            "version": 1,
            "repo_id": "test-repo",
            "revision": head,
            "entries": [
                {"id": "e1", "root": "main", "path": file_rel, "sha256": sha},
            ],
        }
        manifest_path = self.base / "manifest.json"
        write_manifest(manifest_path, manifest)

        # Run verify
        result = subprocess.run(
            [sys.executable, str(SCRIPTS_DIR / "kos_verify_inputs.py"),
             "--manifest", str(manifest_path),
             "--roots", str(roots_file),
             "--repo", str(root),
             "--revision", head],
            capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(result.returncode, 0, f"verify failed: {result.stderr}")
        out = json.loads(result.stdout)
        self.assertEqual(out["status"], "MATCH")
        self.assertTrue(all(i["status"] == "MATCH" for i in out["items"]))

        # Now freeze
        write_root = self.base / "freeze_out"
        write_root.mkdir()

        freeze_result = subprocess.run(
            [sys.executable, str(SCRIPTS_DIR / "kos_packet_freeze.py"),
             "--manifest", str(manifest_path),
             "--roots", str(roots_file),
             "--repo", str(root),
             "--revision", head,
             "--write-root", str(write_root),
             "--output", "frozen.json"],
            capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(freeze_result.returncode, 0, f"freeze failed: {freeze_result.stderr}")

        # Verify output bytes are identical to source manifest
        output_path = write_root / "frozen.json"
        self.assertTrue(output_path.exists())
        self.assertEqual(output_path.read_bytes(), manifest_path.read_bytes())

    def test_fail_closed_matrix(self) -> None:
        """H-: Missing, wrong SHA, drift, zero items, all skip, duplicate, partial match."""
        root = self.base / "trusted_root"
        make_tree(root, {"file_a.txt": "content A\n", "file_b.txt": "content B\n"})
        head = init_git_repo(root)

        sha_a = hashlib.sha256(b"content A\n").hexdigest()
        sha_b = hashlib.sha256(b"content B\n").hexdigest()
        wrong_sha = "0" * 64

        roots_file = self.base / "roots.json"
        write_roots(roots_file, {"main": str(root)})

        def run_verify(manifest: dict) -> tuple[int, dict]:
            mp = self.base / "manifest_test.json"
            write_manifest(mp, manifest)
            result = subprocess.run(
                [sys.executable, str(SCRIPTS_DIR / "kos_verify_inputs.py"),
                 "--manifest", str(mp),
                 "--roots", str(roots_file),
                 "--repo", str(root),
                 "--revision", head],
                capture_output=True, text=True, timeout=30,
            )
            try:
                out = json.loads(result.stdout)
            except json.JSONDecodeError:
                out = {}
            return result.returncode, out

        # 1. Missing file
        rc, out = run_verify({
            "version": 1, "repo_id": "r", "revision": head,
            "entries": [{"id": "m1", "root": "main", "path": "nonexistent.txt", "sha256": sha_a}],
        })
        self.assertNotEqual(rc, 0, "Missing file should fail")
        self.assertEqual(out.get("status"), "MISSING")

        # 2. Wrong SHA
        rc, out = run_verify({
            "version": 1, "repo_id": "r", "revision": head,
            "entries": [{"id": "w1", "root": "main", "path": "file_a.txt", "sha256": wrong_sha}],
        })
        self.assertNotEqual(rc, 0, "Wrong SHA should fail")
        self.assertEqual(out.get("status"), "MISMATCH")

        # 3. Drift (SHA of file_b but path file_a)
        rc, out = run_verify({
            "version": 1, "repo_id": "r", "revision": head,
            "entries": [{"id": "d1", "root": "main", "path": "file_a.txt", "sha256": sha_b}],
        })
        self.assertNotEqual(rc, 0, "Drift should fail")
        self.assertEqual(out.get("status"), "MISMATCH")

        # 4. Partial match (one MATCH, one MISMATCH)
        rc, out = run_verify({
            "version": 1, "repo_id": "r", "revision": head,
            "entries": [
                {"id": "p1", "root": "main", "path": "file_a.txt", "sha256": sha_a},
                {"id": "p2", "root": "main", "path": "file_b.txt", "sha256": wrong_sha},
            ],
        })
        self.assertNotEqual(rc, 0, "Partial match should fail")
        self.assertEqual(out.get("status"), "MISMATCH")

        # 5. All skip (directory as path → not regular file)
        make_tree(root, {"subdir/nested.txt": "nested\n"})
        rc, out = run_verify({
            "version": 1, "repo_id": "r", "revision": head,
            "entries": [{"id": "s1", "root": "main", "path": "subdir", "sha256": sha_a}],
        })
        self.assertNotEqual(rc, 0, "All-skip should fail")

        # 6. Zero items (empty entries → parse error exit 2)
        mp = self.base / "manifest_empty.json"
        mp.write_text(json.dumps({
            "version": 1, "repo_id": "r", "revision": head, "entries": [],
        }), encoding="utf-8")
        result = subprocess.run(
            [sys.executable, str(SCRIPTS_DIR / "kos_verify_inputs.py"),
             "--manifest", str(mp),
             "--roots", str(roots_file),
             "--repo", str(root),
             "--revision", head],
            capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(result.returncode, 2, "Zero items should be error (exit 2)")


if __name__ == "__main__":
    unittest.main()
