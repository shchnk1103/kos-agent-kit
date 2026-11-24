#!/usr/bin/env python3
"""Tests for F05 report check and identity check (A-04 matrix: R+, R-)."""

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


def write_json(path: Path, data: dict) -> None:
    path.write_text(json.dumps(data), encoding="utf-8")


def snapshot(root: Path) -> set[str]:
    return {str(p.relative_to(root)) for p in root.rglob("*") if p.is_file()}


def init_git_repo(path: Path, author: str = "Test Author", email: str = "test@example.com") -> str:
    path.mkdir(parents=True, exist_ok=True)
    subprocess.run(["git", "init"], cwd=path, capture_output=True, timeout=30)
    subprocess.run(["git", "config", "user.email", email], cwd=path, capture_output=True, timeout=30)
    subprocess.run(["git", "config", "user.name", author], cwd=path, capture_output=True, timeout=30)
    make_tree(path, {"README.md": "# test\n"})
    subprocess.run(["git", "add", "-A"], cwd=path, capture_output=True, timeout=30)
    subprocess.run(["git", "commit", "-m", "init"], cwd=path, capture_output=True, timeout=30)
    result = subprocess.run(["git", "rev-parse", "HEAD"], cwd=path, capture_output=True, text=True, timeout=30)
    return result.stdout.strip()


class TestReportIdentity(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_exact_match(self) -> None:
        """R+: HEAD, dual identity, source hash, count → all MATCH, exit 0; non_claims UNKNOWN."""
        repo = self.base / "repo"
        author_name = "Test Author"
        author_email = "test@example.com"
        head = init_git_repo(repo, author_name, author_email)

        # Create identity files in a trusted root
        id_root = self.base / "id_root"
        make_tree(id_root, {
            "author.txt": f"{author_name} <{author_email}>\n",
            "committer.txt": f"{author_name} <{author_email}>\n",
        })

        # Create a report in a report root
        report_root = self.base / "report_root"
        report_content = "DONE\nAll items verified.\n"
        make_tree(report_root, {"report.md": report_content})

        # Create a source file for sha256 check in a data root
        data_root = self.base / "data_root"
        data_content = b"source data\n"
        make_tree(data_root, {"data.txt": data_content})
        data_sha = hashlib.sha256(data_content).hexdigest()

        roots_file = self.base / "roots.json"
        write_roots(roots_file, {
            "repo": str(repo),
            "id": str(id_root),
            "report": str(report_root),
            "data": str(data_root),
        })

        # Create profile for report check
        profile = self.base / "profile.json"
        write_json(profile, {
            "version": 1,
            "repo_id": "test",
            "revision": head,
            "report_root": "report",
            "required": [
                {"id": "lit1", "kind": "literal", "expected": "DONE"},
                {"id": "gh1", "kind": "git_head", "expected": head},
                {"id": "sh1", "kind": "sha256", "expected": {
                    "root": "data", "path": "data.txt", "sha256": data_sha,
                }},
                {"id": "cnt1", "kind": "count", "expected": {
                    "root": "report", "path": "report.md", "needle": "DONE", "count": 1,
                }},
            ],
        })

        report_path = report_root / "report.md"
        snap = snapshot(self.base)

        # Run report check
        result = subprocess.run(
            [sys.executable, str(SCRIPTS_DIR / "kos_report_check.py"),
             "--profile", str(profile),
             "--report", str(report_path),
             "--roots", str(roots_file),
             "--repo", str(repo),
             "--revision", head],
            capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(result.returncode, 0, f"report check failed: {result.stderr}")
        out = json.loads(result.stdout)
        self.assertEqual(out["status"], "MATCH")
        self.assertTrue(all(i["status"] == "MATCH" for i in out["items"]))

        # non_claims must all be UNKNOWN
        for key in ("runtime_identity", "independence", "human_auth"):
            self.assertEqual(out["non_claims"][key], "UNKNOWN")

        # Zero writes
        self.assertEqual(snapshot(self.base), snap)

        # Run identity check
        result_id = subprocess.run(
            [sys.executable, str(SCRIPTS_DIR / "kos_identity_check.py"),
             "--roots", str(roots_file),
             "--repo", str(repo),
             "--revision", head,
             "--expect-author", str(id_root / "author.txt"),
             "--expect-committer", str(id_root / "committer.txt")],
            capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(result_id.returncode, 0, f"identity check failed: {result_id.stderr}")
        out_id = json.loads(result_id.stdout)
        self.assertEqual(out_id["status"], "MATCH")
        self.assertTrue(all(i["status"] == "MATCH" for i in out_id["items"]))

        # non_claims must all be UNKNOWN
        for key in ("runtime_identity", "independence", "human_auth"):
            self.assertEqual(out_id["non_claims"][key], "UNKNOWN")

    def test_missing_mismatch_unknown(self) -> None:
        """R-: Missing --roots, identity file outside root, author-only match, wrong HEAD, etc."""
        repo = self.base / "repo"
        author_name = "Test Author"
        committer_name = "Other Committer"
        head = init_git_repo(repo, author_name, "test@example.com")

        id_root = self.base / "id_root"
        make_tree(id_root, {
            "author.txt": f"{author_name} <test@example.com>\n",
            "committer.txt": f"Wrong Name <wrong@example.com>\n",
        })

        # Identity file outside trusted root
        outside = self.base / "outside"
        outside.mkdir()
        (outside / "author.txt").write_text(f"{author_name} <test@example.com>\n", encoding="utf-8")

        roots_file = self.base / "roots.json"
        write_roots(roots_file, {
            "repo": str(repo),
            "id": str(id_root),
        })

        # 1. Wrong HEAD
        wrong_head = "a" * 40
        result = subprocess.run(
            [sys.executable, str(SCRIPTS_DIR / "kos_identity_check.py"),
             "--roots", str(roots_file),
             "--repo", str(repo),
             "--revision", head,
             "--expect-author", str(id_root / "author.txt"),
             "--expect-committer", str(id_root / "committer.txt")],
            capture_output=True, text=True, timeout=30,
        )
        self.assertNotEqual(result.returncode, 0, "Committer mismatch should fail")
        out = json.loads(result.stdout)
        # Author matches but committer doesn't → overall MISMATCH
        self.assertNotEqual(out["status"], "MATCH")

        # 2. Identity file outside trusted root
        result2 = subprocess.run(
            [sys.executable, str(SCRIPTS_DIR / "kos_identity_check.py"),
             "--roots", str(roots_file),
             "--repo", str(repo),
             "--revision", head,
             "--expect-author", str(outside / "author.txt"),
             "--expect-committer", str(id_root / "committer.txt")],
            capture_output=True, text=True, timeout=30,
        )
        self.assertNotEqual(result2.returncode, 0, "Identity file outside root should fail")

        # 3. Wrong HEAD (revision != HEAD)
        result3 = subprocess.run(
            [sys.executable, str(SCRIPTS_DIR / "kos_identity_check.py"),
             "--roots", str(roots_file),
             "--repo", str(repo),
             "--revision", wrong_head,
             "--expect-author", str(id_root / "author.txt"),
             "--expect-committer", str(id_root / "committer.txt")],
            capture_output=True, text=True, timeout=30,
        )
        self.assertNotEqual(result3.returncode, 0, "Wrong HEAD should fail")

        # 4. Report check with false "all green" claim
        report_root = self.base / "report_root"
        make_tree(report_root, {"report.md": "FAIL\nNothing verified.\n"})
        write_roots(roots_file, {
            "repo": str(repo),
            "report": str(report_root),
        })
        profile = self.base / "profile.json"
        write_json(profile, {
            "version": 1,
            "repo_id": "test",
            "revision": head,
            "report_root": "report",
            "required": [
                {"id": "lit1", "kind": "literal", "expected": "DONE"},
            ],
        })
        result4 = subprocess.run(
            [sys.executable, str(SCRIPTS_DIR / "kos_report_check.py"),
             "--profile", str(profile),
             "--report", str(report_root / "report.md"),
             "--roots", str(roots_file),
             "--repo", str(repo),
             "--revision", head],
            capture_output=True, text=True, timeout=30,
        )
        self.assertNotEqual(result4.returncode, 0, "False claim should fail")
        out4 = json.loads(result4.stdout)
        self.assertNotEqual(out4["status"], "MATCH")


if __name__ == "__main__":
    unittest.main()
