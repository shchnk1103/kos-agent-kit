#!/usr/bin/env python3
from __future__ import annotations

import json
import os
import stat
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS))

import kos_claim_seal
import kos_packet_negative_check


def _good_tree(root: Path) -> None:
    fixtures = root / "fixtures"
    real = fixtures / "realdir"
    real.mkdir(parents=True)
    twin = real / "same.txt"
    twin.write_text("same", encoding="utf-8")
    (fixtures / "internal_symlink").symlink_to(twin)
    (fixtures / "linkdir").symlink_to(real, target_is_directory=True)
    blocked = fixtures / "unreadable_input"
    blocked.write_text("secret", encoding="utf-8")
    os.chmod(blocked, 0)
    (fixtures / "binding_mismatch.json").write_text(
        json.dumps({"task_id": "OTHER", "revision": 1}),
        encoding="utf-8",
    )
    (root / "negative-fixtures.json").write_text(
        json.dumps(
            {
                "cases": list(kos_packet_negative_check.REQUIRED),
                "expected_task_id": "TASK",
                "expected_revision": 2,
            }
        ),
        encoding="utf-8",
    )


class NegativeFixtureTests(unittest.TestCase):
    def tearDown(self) -> None:
        # temp trees are removed by TemporaryDirectory after chmod back
        return

    def test_complete_set_passes(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            _good_tree(root)
            try:
                self.assertEqual(kos_packet_negative_check.check(root), [])
            finally:
                os.chmod(root / "fixtures" / "unreadable_input", 0o644)

    def test_missing_dir_symlink_fails(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            _good_tree(root)
            (root / "fixtures" / "linkdir").unlink()
            try:
                errors = kos_packet_negative_check.check(root)
            finally:
                os.chmod(root / "fixtures" / "unreadable_input", 0o644)
            self.assertTrue(any("linkdir" in item for item in errors))

    def test_matching_binding_fails(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            _good_tree(root)
            (root / "fixtures" / "binding_mismatch.json").write_text(
                json.dumps({"task_id": "TASK", "revision": 2}),
                encoding="utf-8",
            )
            try:
                errors = kos_packet_negative_check.check(root)
            finally:
                os.chmod(root / "fixtures" / "unreadable_input", 0o644)
            self.assertTrue(any("matches the expected" in item for item in errors))


class ClaimSealTests(unittest.TestCase):
    def test_seal_is_immutable(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            task = Path(raw)
            current = {
                "state": "CLAIMED",
                "task_id": "TASK",
                "revision": 4,
                "active_step": "mock-r1",
                "claimed_by": "Cole",
                "claim_id": "abc",
                "claimed_at": "2027-01-01T23:00:00+08:00",
                "package_sha256": "deadbeef",
            }
            (task / "CURRENT.json").write_text(json.dumps(current), encoding="utf-8")
            path = kos_claim_seal.seal(task, "verify ok\n", "CLAIMED: Cole\n")
            self.assertEqual(stat.S_IMODE(path.stat().st_mode), 0o444)
            with self.assertRaises(SystemExit):
                kos_claim_seal.seal(task, "verify changed\n", "CLAIMED: Cole\n")
            again = kos_claim_seal.seal(task, "verify ok\n", "CLAIMED: Cole\n")
            self.assertEqual(again, path)

    def test_refuses_when_not_claimed(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            task = Path(raw)
            (task / "CURRENT.json").write_text(
                json.dumps({"state": "READY_TO_DISPATCH"}),
                encoding="utf-8",
            )
            with self.assertRaises(SystemExit):
                kos_claim_seal.seal(task, "verify\n", "CLAIMED: Cole\n")


if __name__ == "__main__":
    unittest.main()
