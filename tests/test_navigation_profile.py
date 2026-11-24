#!/usr/bin/env python3
"""Tests for F01 navigation profile checking (A-04 matrix: N+, N, N-)."""

from __future__ import annotations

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

import kos_navigation_check as knc  # noqa: E402
import kos_path_safety as kps  # noqa: E402


def make_tree(base: Path, files: dict[str, str]) -> None:
    """Create files under base from {relpath: content}."""
    for rel, content in files.items():
        p = base / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")


def write_roots(path: Path, roots: dict[str, str]) -> None:
    path.write_text(json.dumps({"version": 1, "roots": roots}), encoding="utf-8")


def write_profile(path: Path, profile: dict) -> None:
    path.write_text(json.dumps(profile), encoding="utf-8")


def snapshot(root: Path) -> set[str]:
    """Return set of all file paths relative to root."""
    return {str(p.relative_to(root)) for p in root.rglob("*") if p.is_file()}


class TestNavigationProfile(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_two_profiles(self) -> None:
        """N+: Two projects with different entries and maps; exit 0, zero writes."""
        # Project A
        proj_a = self.base / "projA"
        make_tree(proj_a, {
            "AGENTS.md": "# Project A rules",
            "docs/KNOWLEDGE_INDEX.md": "# Index A",
            "docs/READING_MAPS.md": "# Maps A",
        })
        # Project B
        proj_b = self.base / "projB"
        make_tree(proj_b, {
            "AGENTS.md": "# Project B rules",
            "docs/KNOWLEDGE_INDEX.md": "# Index B",
            "docs/READING_MAPS.md": "# Maps B",
        })
        roots_file = self.base / "roots.json"
        write_roots(roots_file, {"projA": str(proj_a), "projB": str(proj_b)})

        # Profile A — placed inside projA so relative paths resolve correctly
        profile_a = proj_a / "nav_profile.json"
        write_profile(profile_a, {
            "version": 1,
            "entry": "AGENTS.md",
            "read_maps": ["docs/READING_MAPS.md"],
            "routes": [
                {"id": "r1", "from": "AGENTS.md", "to": "docs/KNOWLEDGE_INDEX.md"},
                {"id": "r2", "from": "docs/KNOWLEDGE_INDEX.md", "to": "docs/READING_MAPS.md"},
            ],
        })

        # Profile B — placed inside projB
        profile_b = proj_b / "nav_profile.json"
        write_profile(profile_b, {
            "version": 1,
            "entry": "AGENTS.md",
            "read_maps": ["docs/READING_MAPS.md"],
            "routes": [
                {"id": "r1", "from": "AGENTS.md", "to": "docs/KNOWLEDGE_INDEX.md"},
            ],
        })

        snap_a = snapshot(proj_a)
        snap_b = snapshot(proj_b)

        # Run check for profile A
        result_a = subprocess.run(
            [sys.executable, str(SCRIPTS_DIR / "kos_navigation_check.py"),
             "--profile", str(profile_a), "--roots", str(roots_file)],
            capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(result_a.returncode, 0, f"Profile A failed: {result_a.stderr}")
        out_a = json.loads(result_a.stdout)
        self.assertEqual(out_a["status"], "MATCH")

        # Run check for profile B
        result_b = subprocess.run(
            [sys.executable, str(SCRIPTS_DIR / "kos_navigation_check.py"),
             "--profile", str(profile_b), "--roots", str(roots_file)],
            capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(result_b.returncode, 0, f"Profile B failed: {result_b.stderr}")
        out_b = json.loads(result_b.stdout)
        self.assertEqual(out_b["status"], "MATCH")

        # Zero writes: trees unchanged
        self.assertEqual(snapshot(proj_a), snap_a)
        self.assertEqual(snapshot(proj_b), snap_b)

    def test_unadopted_and_pinned(self) -> None:
        """N: Old pinned/unadopted profile; entry results and bytes unchanged, zero writes."""
        proj = self.base / "proj"
        make_tree(proj, {
            "AGENTS.md": "# Old project rules\n",
            "docs/KNOWLEDGE_INDEX.md": "# Old index\n",
        })
        roots_file = self.base / "roots.json"
        write_roots(roots_file, {"proj": str(proj)})

        # Old pinned profile — placed inside proj so relative paths resolve
        old_profile = proj / "old_profile.json"
        old_profile_content = {
            "version": 1,
            "entry": "AGENTS.md",
            "read_maps": [],
            "routes": [
                {"id": "old1", "from": "AGENTS.md", "to": "docs/KNOWLEDGE_INDEX.md"},
            ],
        }
        old_profile.write_text(json.dumps(old_profile_content), encoding="utf-8")

        agents_before = (proj / "AGENTS.md").read_bytes()
        snap = snapshot(proj)

        result = subprocess.run(
            [sys.executable, str(SCRIPTS_DIR / "kos_navigation_check.py"),
             "--profile", str(old_profile), "--roots", str(roots_file)],
            capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(result.returncode, 0, f"Old profile failed: {result.stderr}")

        # Bytes unchanged
        self.assertEqual((proj / "AGENTS.md").read_bytes(), agents_before)
        # Zero writes
        self.assertEqual(snapshot(proj), snap)

    def test_bad_profiles(self) -> None:
        """N-: Missing entry, cycle, out-of-bounds, unknown version; each non-zero."""
        proj = self.base / "proj"
        make_tree(proj, {
            "AGENTS.md": "# rules",
            "docs/A.md": "# A",
            "docs/B.md": "# B",
        })
        roots_file = self.base / "roots.json"
        write_roots(roots_file, {"proj": str(proj)})

        # 1. Missing entry file
        bad1 = proj / "bad_missing_entry.json"
        write_profile(bad1, {
            "version": 1,
            "entry": "NONEXISTENT.md",
            "read_maps": [],
            "routes": [],
        })
        result1 = subprocess.run(
            [sys.executable, str(SCRIPTS_DIR / "kos_navigation_check.py"),
             "--profile", str(bad1), "--roots", str(roots_file)],
            capture_output=True, text=True, timeout=30,
        )
        self.assertNotEqual(result1.returncode, 0, "Missing entry should fail")
        out1 = json.loads(result1.stdout)
        self.assertNotEqual(out1["status"], "MATCH")

        # 2. Cycle in routes
        bad2 = proj / "bad_cycle.json"
        write_profile(bad2, {
            "version": 1,
            "entry": "AGENTS.md",
            "read_maps": [],
            "routes": [
                {"id": "r1", "from": "docs/A.md", "to": "docs/B.md"},
                {"id": "r2", "from": "docs/B.md", "to": "docs/A.md"},
            ],
        })
        result2 = subprocess.run(
            [sys.executable, str(SCRIPTS_DIR / "kos_navigation_check.py"),
             "--profile", str(bad2), "--roots", str(roots_file)],
            capture_output=True, text=True, timeout=30,
        )
        self.assertNotEqual(result2.returncode, 0, "Cycle should fail")

        # 3. Out-of-bounds (entry outside root via ..)
        bad3 = proj / "bad_oob.json"
        write_profile(bad3, {
            "version": 1,
            "entry": "../../../etc/passwd",
            "read_maps": [],
            "routes": [],
        })
        result3 = subprocess.run(
            [sys.executable, str(SCRIPTS_DIR / "kos_navigation_check.py"),
             "--profile", str(bad3), "--roots", str(roots_file)],
            capture_output=True, text=True, timeout=30,
        )
        self.assertNotEqual(result3.returncode, 0, "Out-of-bounds should fail")

        # 4. Unknown version
        bad4 = proj / "bad_version.json"
        bad4.write_text(json.dumps({
            "version": 99,
            "entry": "AGENTS.md",
            "read_maps": [],
            "routes": [],
        }), encoding="utf-8")
        result4 = subprocess.run(
            [sys.executable, str(SCRIPTS_DIR / "kos_navigation_check.py"),
             "--profile", str(bad4), "--roots", str(roots_file)],
            capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(result4.returncode, 2, "Unknown version should be error (exit 2)")


if __name__ == "__main__":
    unittest.main()
