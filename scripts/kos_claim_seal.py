#!/usr/bin/env python3
"""Write one immutable claim seal next to CURRENT.json.

The seal records the bound CURRENT identity and the SHA-256 of the verify and
claim outputs supplied by the caller. It does not invent a receipt. If a seal
for that claim_id already exists with different bytes, it refuses.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import stat
import sys
from pathlib import Path


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def seal(task_dir: Path, verify_text: str, claim_text: str) -> Path:
    current_path = task_dir / "CURRENT.json"
    current = json.loads(current_path.read_text(encoding="utf-8"))
    if current.get("state") != "CLAIMED":
        raise SystemExit(f"STOPPED: state is {current.get('state')}, not CLAIMED")
    claim_id = current.get("claim_id")
    claimed_by = current.get("claimed_by")
    if not claim_id or not claimed_by:
        raise SystemExit("STOPPED: CURRENT is missing claim_id or claimed_by")
    if claimed_by not in claim_text:
        raise SystemExit("STOPPED: claim output does not name claimed_by")
    body = {
        "kind": "claim_seal",
        "task_id": current.get("task_id"),
        "revision": current.get("revision"),
        "active_step": current.get("active_step"),
        "claimed_by": claimed_by,
        "claim_id": claim_id,
        "claimed_at": current.get("claimed_at"),
        "package_sha256": current.get("package_sha256"),
        "verify_sha256": _sha(verify_text),
        "claim_sha256": _sha(claim_text),
        "label": "claim-time seal of supplied command output, not a later reconstruction",
    }
    encoded = json.dumps(body, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    receipts = task_dir / "receipts"
    receipts.mkdir(mode=0o755, exist_ok=True)
    path = receipts / f"claim-seal-{claim_id}.json"
    if path.exists():
        existing = path.read_text(encoding="utf-8")
        if existing != encoded:
            raise SystemExit(f"STOPPED: seal already exists and differs: {path}")
        return path
    path.write_text(encoded, encoding="utf-8")
    os.chmod(path, stat.S_IRUSR | stat.S_IRGRP | stat.S_IROTH)
    return path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--task-dir", type=Path, required=True)
    parser.add_argument("--verify-file", type=Path, required=True)
    parser.add_argument("--claim-file", type=Path, required=True)
    args = parser.parse_args(argv)
    path = seal(
        args.task_dir,
        args.verify_file.read_text(encoding="utf-8"),
        args.claim_file.read_text(encoding="utf-8"),
    )
    print(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
