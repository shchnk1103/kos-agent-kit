#!/usr/bin/env python3
"""Stand-in for ``kos-pkg-lint.py``'s E11 baseline check (tests only).

It answers one question the way the real checker does: does the baseline
commit exist in the repository named by ``--repo-root``? Without that flag it
falls back to its own directory -- the cross-repository defect under test.

Every invocation appends its argv to ``$PACKET_LINT_LOG`` when that is set, so
tests can assert exactly which repository the gate was told to trust.
"""

import os
import subprocess
import sys


def opt(args, name):
    if name in args:
        i = args.index(name)
        if i + 1 >= len(args):
            return None
        value = args[i + 1]
        del args[i:i + 2]
        return value
    return None


def main():
    args = sys.argv[1:]
    log = os.environ.get("PACKET_LINT_LOG")
    if log:
        with open(log, "a", encoding="utf-8") as f:
            f.write(" ".join(args) + "\n")

    start = opt(args, "--start")
    repo_root = opt(args, "--repo-root")
    if repo_root is None:
        repo_root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
        print(f"E11 cannot locate --repo-root, fell back to {repo_root}")
    if start is None:
        print("usage error: --start is required")
        return 1
    if not os.path.exists(os.path.join(repo_root, ".git")):
        print(f"E11 no .git under --repo-root={repo_root} (fail-closed)")
        return 1
    ok = subprocess.run(
        ["git", "-C", repo_root, "cat-file", "-e", start + "^{commit}"],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    ).returncode == 0
    if not ok:
        print(f"E11 baseline SHA not in {repo_root}: {start}")
        return 1
    print(f"ok baseline {start[:8]} in {repo_root}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
