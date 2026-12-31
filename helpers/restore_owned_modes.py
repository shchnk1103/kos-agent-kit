#!/usr/bin/env python3
"""Restore recorded initial modes on owned changed paths after byte verification.

Only paths listed in the patch's own changed-path set (passed as a manifest
file, one path per line) are considered.  A path that was absent from the
pre-apply inventory was added by the patch, so reverse application should have
removed it: it must be absent after reverse (a surviving added path is drift).

For each path present in the recorded inventory the type, size AND recorded
SHA-256 content digest must match the pre-apply inventory before any chmod is
applied.  Same-size content drift is rejected (nonzero exit, zero chmod), and
a recorded-but-now-missing path is rejected too.
"""
import hashlib
import json
import os
import stat
import sys


def load_inventory(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    if len(sys.argv) != 4:
        print("usage: restore_owned_modes.py <root> <pre_inventory.json> <owned_paths.txt>")
        return 2
    root, inv_path, owned_path = sys.argv[1], sys.argv[2], sys.argv[3]
    inv = load_inventory(inv_path)["entries"]
    with open(owned_path, encoding="utf-8") as f:
        owned = [line.strip() for line in f if line.strip()]
    problems = []
    planned = []
    added = []
    for rel in sorted(set(owned)):
        full = os.path.join(root, rel)
        if rel not in inv:
            # Path did not exist pre-apply => the patch added it; reverse must
            # have removed it.
            if os.path.lexists(full):
                problems.append(f"added owned path survived reverse: {rel}")
            else:
                added.append(rel)
            continue
        expected = inv[rel]
        if not os.path.lexists(full):
            problems.append(f"owned path missing after reverse: {rel}")
            continue
        st = os.lstat(full)
        mode = stat.S_IMODE(st.st_mode)
        if expected["type"] == "file":
            if not stat.S_ISREG(st.st_mode):
                problems.append(f"type drift: {rel}")
                continue
            if st.st_size != expected["size"]:
                problems.append(f"size drift: {rel}: {st.st_size} != {expected['size']}")
                continue
            actual_sha = sha256_file(full)
            if actual_sha != expected.get("sha256"):
                problems.append(
                    f"content drift: {rel}: sha256 {actual_sha} != {expected.get('sha256')}")
                continue
        elif expected["type"] == "symlink":
            if not stat.S_ISLNK(st.st_mode) or os.readlink(full) != expected.get("target"):
                problems.append(f"symlink drift: {rel}")
                continue
        elif expected["type"] == "dir":
            if not stat.S_ISDIR(st.st_mode):
                problems.append(f"type drift: {rel}")
                continue
        target_mode = int(expected["mode"], 8)
        if mode != target_mode:
            planned.append((full, mode, target_mode, rel))
    if problems:
        print(json.dumps({"status": "DRIFT", "problems": problems}, ensure_ascii=False, indent=2))
        return 1
    actions = []
    for full, old, new, rel in planned:
        os.chmod(full, new)
        actions.append({"path": rel, "from": f"0o{old:03o}", "to": f"0o{new:03o}"})
    print(json.dumps({"status": "RESTORED", "chmod": actions,
                      "added_absent_after_reverse": added},
                     ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
