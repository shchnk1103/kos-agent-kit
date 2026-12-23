#!/usr/bin/env python3
"""Tests for kos_validate_dispatch.py — the fail-closed dispatch block validator.

Covers the six required cases (one-character extra SHA, wrong task ID, wrong
path, wrong claim task ID, self-hash manifest, valid block) plus structural
refusals.
"""

from __future__ import annotations

import hashlib
import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
spec = importlib.util.spec_from_file_location(
    "kos_validate_dispatch", SCRIPTS / "kos_validate_dispatch.py")
vd = importlib.util.module_from_spec(spec)
spec.loader.exec_module(vd)

TASK = "KOS-KIT-DEMO-001"
ROLE = "Executor（代码）"


def write_packet(root: Path, body: str = "# demo packet\n") -> Path:
    p = root / "instructions" / "mock-r1.md"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(body, encoding="utf-8")
    return p


def write_block(root: Path, *, task: str = TASK, role: str = ROLE,
                pkg: str | None = None, sha: str | None = None,
                claim_task: str | None = None, release_task: str | None = None) -> Path:
    packet = root / "instructions" / "mock-r1.md"
    pkg = pkg or str(packet)
    sha = sha or hashlib.sha256(packet.read_bytes()).hexdigest()
    claim_task = claim_task or task
    release_task = release_task or task
    block = root / "block.txt"
    block.write_text(
        f"任务：{task}\n"
        f"角色：{role}\n"
        f"包路径：{pkg}\n"
        f"SHA-256：{sha}\n"
        "授权，直接执行\n"
        f"领取：本人原子领岗——python3 tools/kos-board.py claim --role {role} --task {claim_task}；实名领取，禁止代领。\n"
        f"终态报告落盘后立即本人交牌：python3 tools/kos-board.py set <name> idle {release_task}。\n",
        encoding="utf-8")
    return block


class Base(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.packet = write_packet(self.root)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def run_validate(self, block, packet=None, task=TASK, role=ROLE, manifest=None):
        return vd.validate(block, packet or self.packet, task, role, manifest)


class ValidTests(Base):
    def test_valid_block_passes(self) -> None:
        block = write_block(self.root)
        code, reason = self.run_validate(block)
        self.assertEqual(code, 0, reason)
        self.assertIn("VALID", reason)
        self.assertIn(f"sha={hashlib.sha256(self.packet.read_bytes()).hexdigest()}", reason)

    def test_valid_block_with_clean_manifest_passes(self) -> None:
        other = self.root / "instructions" / "other.md"
        other.parent.mkdir(parents=True, exist_ok=True)
        other.write_text("# other\n", encoding="utf-8")
        packet2 = other
        manifest = self.root / "instructions" / "inputs.sha256"
        manifest.write_text(
            f"{hashlib.sha256(self.packet.read_bytes()).hexdigest()}  instructions/mock-r1.md\n"
            f"{hashlib.sha256(packet2.read_bytes()).hexdigest()}  instructions/other.md\n",
            encoding="utf-8")
        block = write_block(self.root)
        code, reason = self.run_validate(block, manifest=manifest)
        self.assertEqual(code, 0, reason)


class RequiredNegativeTests(Base):
    def test_one_character_extra_sha_is_rejected(self) -> None:
        real = hashlib.sha256(self.packet.read_bytes()).hexdigest()
        block = write_block(self.root, sha=real + "a")
        code, reason = self.run_validate(block)
        self.assertEqual(code, 3)
        self.assertIn("64 lowercase hex", reason)

    def test_wrong_task_id_is_rejected(self) -> None:
        block = write_block(self.root, task="KOS-KIT-OTHER-002")
        code, reason = self.run_validate(block)
        self.assertEqual(code, 3)
        self.assertIn("task id", reason)

    def test_wrong_packet_path_is_rejected(self) -> None:
        block = write_block(self.root, pkg="/nonexistent/elsewhere/mock-r1.md")
        code, reason = self.run_validate(block)
        self.assertEqual(code, 3)
        self.assertIn("package path", reason)

    def test_wrong_claim_task_id_is_rejected(self) -> None:
        block = write_block(self.root, claim_task="KOS-KIT-OTHER-002")
        code, reason = self.run_validate(block)
        self.assertEqual(code, 3)
        self.assertIn("claim task id", reason)

    def test_self_hash_manifest_is_rejected(self) -> None:
        manifest = self.root / "instructions" / "inputs.sha256"
        manifest.write_text("", encoding="utf-8")  # the file must exist first
        digest = hashlib.sha256(manifest.read_bytes()).hexdigest()
        manifest.write_text(f"{digest}  inputs.sha256\n", encoding="utf-8")
        block = write_block(self.root)
        code, reason = self.run_validate(block, manifest=manifest)
        self.assertEqual(code, 4)
        self.assertIn("self-referential", reason)

    def test_wrong_release_task_id_is_rejected(self) -> None:
        block = write_block(self.root, release_task="KOS-KIT-OTHER-002")
        code, reason = self.run_validate(block)
        self.assertEqual(code, 3)
        self.assertIn("self-release task id", reason)


class StructuralTests(Base):
    def test_missing_block_file(self) -> None:
        code, reason = self.run_validate(self.root / "nope.txt")
        self.assertEqual(code, 2)

    def test_missing_packet_is_stale_refused(self) -> None:
        block = write_block(self.root)
        self.packet.unlink()
        code, reason = self.run_validate(block)
        self.assertEqual(code, 2)
        self.assertIn("packet missing", reason)

    def test_sha_mismatch_rejected(self) -> None:
        block = write_block(self.root, sha="0" * 64)
        code, reason = self.run_validate(block)
        self.assertEqual(code, 4)
        self.assertIn("SHA-256 mismatch", reason)

    def test_wrong_role_rejected(self) -> None:
        block = write_block(self.root, role="Quality")
        code, reason = self.run_validate(block, role=ROLE)
        self.assertEqual(code, 3)
        self.assertIn("role", reason)

    def test_missing_core_line_rejected(self) -> None:
        block = write_block(self.root)
        lines = block.read_text(encoding="utf-8").splitlines()
        # drop the SHA-256 core line
        block.write_text("\n".join(l for l in lines if not l.startswith("SHA-256：")),
                         encoding="utf-8")
        code, reason = self.run_validate(block)
        self.assertEqual(code, 3)
        self.assertIn("SHA-256：", reason)

    def test_manifest_digest_mismatch_rejected(self) -> None:
        packet2 = self.root / "instructions" / "other.md"
        packet2.parent.mkdir(parents=True, exist_ok=True)
        packet2.write_text("# second\n", encoding="utf-8")
        manifest = self.root / "instructions" / "inputs.sha256"
        manifest.write_text(
            f"{hashlib.sha256(self.packet.read_bytes()).hexdigest()}  instructions/mock-r1.md\n"
            f"{'9' * 64}  instructions/other.md\n", encoding="utf-8")
        packet2.write_text("# actually different\n", encoding="utf-8")
        block = write_block(self.root)
        code, reason = self.run_validate(block, manifest=manifest)
        self.assertEqual(code, 4)
        self.assertIn("digest mismatch", reason)

    def test_manifest_missing_entry_rejected(self) -> None:
        manifest = self.root / "instructions" / "inputs.sha256"
        manifest.write_text(f"{'a' * 64}  instructions/gone.md\n", encoding="utf-8")
        block = write_block(self.root)
        code, reason = self.run_validate(block, manifest=manifest)
        self.assertEqual(code, 4)
        self.assertIn("missing file", reason)

    def test_relative_package_path_rejected(self) -> None:
        block = write_block(self.root, pkg="instructions/mock-r1.md")
        code, reason = self.run_validate(block)
        self.assertEqual(code, 3)
        self.assertIn("absolute", reason)

    def test_uppercase_sha_rejected(self) -> None:
        block = write_block(self.root,
                            sha=hashlib.sha256(self.packet.read_bytes()).hexdigest().upper())
        code, reason = self.run_validate(block)
        self.assertEqual(code, 3)
        self.assertIn("64 lowercase hex", reason)


if __name__ == "__main__":
    unittest.main()
