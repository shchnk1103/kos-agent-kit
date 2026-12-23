#!/usr/bin/env python3
"""kos_validate_dispatch.py — fail-closed validation of a PM dispatch block.

PMs run this immediately before sending a five-line KOS dispatch block:

    python3 scripts/kos_validate_dispatch.py \
        --block <block.txt> --packet <instructions/mock-r1.md> \
        --task <TASK-ID> --role "Executor（代码）" \
        [--inputs-manifest <instructions/inputs.sha256>]

The validator recomputes the packet SHA-256 from the frozen instruction file,
requires exactly 64 lowercase hex characters, parses the five-line block, and
compares task ID, role, packet path, packet SHA, claim task ID and self-release
task ID.  It rejects self-referential inputs manifests (a manifest that lists
itself) and stale or missing packets.  Any problem exits non-zero with a
readable reason — the block must never be sent when validation fails.

Exit codes: 0 valid; 2 usage/IO error; 3 structural block error;
4 hash/manifest error.  All failures print ``REFUSED: <reason>``.
"""

from __future__ import annotations

import argparse
import hashlib
import re
import sys
from pathlib import Path

HEX64 = re.compile(r"^[0-9a-f]{64}$")
ROLE_LINE_RE = re.compile(r"^角色：\s*(.+?)\s*$")
PACKAGE_LINE_RE = re.compile(r"^包路径：\s*(.+?)\s*$")
SHA_LINE_RE = re.compile(r"^SHA-256：\s*([0-9A-Fa-f]+)\s*$")
CLAIM_RE = re.compile(r"claim\s+--role\s+(\S+)\s+--task\s+([0-9A-Za-z._-]+)")
RELEASE_RE = re.compile(r"set\s+(\S+)\s+idle\s+([0-9A-Za-z._-]+)")
TASK_LINE_RE = re.compile(r"^任务：\s*(\S+)\s*$")
AUTH_LINE_RE = re.compile(r"^授权，直接执行\s*$")

REQUIRED_TASK_KEYS = ("任务：", "角色：", "包路径：", "SHA-256：", "授权，直接执行")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def check_inputs_manifest(manifest: Path) -> str | None:
    """Reject a self-referential manifest and stale/unreadable entries.

    Returns None when the manifest is acceptable, else the failure reason.
    A missing manifest is not an error here (the packet alone is authoritative
    for the block); an existing manifest must be sane.
    """
    if not manifest.is_file():
        return None
    for raw in manifest.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line:
            continue
        parts = line.split(None, 1)
        if len(parts) != 2:
            return f"inputs manifest has a malformed line: {raw!r}"
        digest, name = parts[0], parts[1].strip()
        if not HEX64.match(digest):
            return f"inputs manifest digest is not 64 lowercase hex: {digest!r}"
        # Real KOS manifests are checked from the task root
        # (entries like "instructions/mock-r1.md" while the manifest itself
        # lives in instructions/), so resolve against the manifest's own
        # directory first and then against the task root above it.
        target = manifest.parent / name
        if not target.is_file():
            parent_candidate = manifest.parent.parent / name
            if parent_candidate.is_file():
                target = parent_candidate
        if not target.is_file():
            return f"inputs manifest lists a missing file: {name}"
        if target == manifest:
            return "inputs manifest is self-referential (lists itself); a self-hash cannot verify"
        if hashlib.sha256(target.read_bytes()).hexdigest() != digest:
            return f"inputs manifest digest mismatch for {name}"
    return None


def validate(
    block_path: Path,
    packet_path: Path,
    task_id: str,
    role: str,
    inputs_manifest: Path | None,
) -> tuple[int, str]:
    if not block_path.is_file():
        return 2, f"block file missing: {block_path}"
    if not packet_path.is_file():
        return 2, f"packet missing: the block names a stale or absent instruction file: {packet_path}"

    manifest_reason = check_inputs_manifest(inputs_manifest) if inputs_manifest else None
    if manifest_reason:
        return 4, manifest_reason

    lines = [l.rstrip() for l in block_path.read_text(encoding="utf-8").splitlines()
             if l.strip()]
    if len(lines) < 5:
        return 3, f"block has {len(lines)} non-empty lines, expected at least the 5 core lines"
    for key in REQUIRED_TASK_KEYS:
        if not any(l.startswith(key) for l in lines):
            return 3, f"block is missing the required line starting with {key!r}"

    m_task = TASK_LINE_RE.match(lines[0])
    if not m_task:
        return 3, "first line must be 任务：<TASK-ID>"
    if m_task.group(1) != task_id:
        return 3, f"block task id {m_task.group(1)!r} != expected {task_id!r}"

    m_role = next((ROLE_LINE_RE.match(l) for l in lines if l.startswith("角色：")), None)
    if not m_role:
        return 3, "role line unreadable"
    if m_role.group(1) != role:
        return 3, f"block role {m_role.group(1)!r} != expected {role!r}"

    m_pkg = next((PACKAGE_LINE_RE.match(l) for l in lines if l.startswith("包路径：")), None)
    if not m_pkg:
        return 3, "package path line unreadable"
    block_pkg = Path(m_pkg.group(1))
    if not block_pkg.is_absolute():
        return 3, f"package path must be absolute: {m_pkg.group(1)!r}"
    if block_pkg != packet_path.resolve():
        return 3, (
            f"block package path {str(block_pkg)!r} != packet {str(packet_path.resolve())!r}"
        )

    m_sha = next((SHA_LINE_RE.match(l) for l in lines if l.startswith("SHA-256：")), None)
    if not m_sha:
        return 3, "SHA-256 line unreadable"
    declared = m_sha.group(1)
    if not HEX64.match(declared):
        return 3, f"declared SHA-256 must be 64 lowercase hex, got {declared!r}"
    actual = sha256_file(packet_path)
    if actual != declared:
        return 4, f"packet SHA-256 mismatch: declared {declared}, computed {actual}"

    if not any(AUTH_LINE_RE.match(l) for l in lines):
        return 3, "block must include the core line 授权，直接执行"

    text = block_path.read_text(encoding="utf-8")
    m_claim = CLAIM_RE.search(text)
    if not m_claim:
        return 3, "claim command (claim --role ... --task ...) not found in the block"
    claim_role, claim_task = m_claim.group(1), m_claim.group(2)
    if claim_role != role:
        return 3, f"claim role {claim_role!r} != block role {role!r}"
    if claim_task != task_id:
        return 3, f"claim task id {claim_task!r} != expected {task_id!r}"

    m_release = RELEASE_RE.search(text)
    if not m_release:
        return 3, "self-release command (set <name> idle <task>) not found in the block"
    release_task = m_release.group(2)
    if release_task != task_id:
        return 3, f"self-release task id {release_task!r} != expected {task_id!r}"

    return 0, (
        f"VALID: task={task_id} role={role} packet={packet_path} sha={actual} "
        f"claim_task={claim_task} release_task={release_task}"
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Fail-closed validation of a five-line PM dispatch block"
    )
    parser.add_argument("--block", required=True, type=Path, help="the five-line block file")
    parser.add_argument("--packet", required=True, type=Path,
                        help="the frozen instruction file the block names")
    parser.add_argument("--task", required=True, help="the expected task id")
    parser.add_argument("--role", required=True, help="the expected role string")
    parser.add_argument("--inputs-manifest", type=Path, default=None,
                        help="optional inputs.sha256 to cross-check (rejects self-hash)")
    args = parser.parse_args(argv)

    code, reason = validate(args.block, args.packet, args.task, args.role,
                            args.inputs_manifest)
    print(reason, file=sys.stderr if code else sys.stdout)
    return code


if __name__ == "__main__":
    sys.exit(main())
