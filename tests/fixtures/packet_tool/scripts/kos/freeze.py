#!/usr/bin/env python3
"""Stand-in for a product repository's ``scripts/kos/freeze.py`` (tests only).

It mirrors the interface ``kos_packet_freeze_repo.py`` depends on -- ``PKG_LINT``,
``lint_baseline``, the ``git-head`` placeholder, ``pkg_lint_gate`` and ``main`` --
and deliberately keeps the cross-repository defect: the gate is called without
``--repo-root``. The checker next to it therefore falls back to its own
repository, exactly like ``kos-pkg-lint.py`` does. A synthetic clause check
exercises delegation; it does not implement the upstream clause rules.
"""

import argparse
import hashlib
import os
import re
import subprocess
import sys

PKG_LINT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pkg-lint-stub.py")


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def git(wt, *args):
    return subprocess.run(
        ["git", "-C", wt, *args], capture_output=True, text=True, check=True
    ).stdout.strip()


def resolve(m):
    kind, arg = m.group(1), m.group(2)
    if kind == "git-head":
        return git(arg, "rev-parse", "HEAD")
    raise SystemExit(f"unknown placeholder {kind}")


def _head_of(repo):
    try:
        return git(repo, "rev-parse", "HEAD")
    except (subprocess.CalledProcessError, OSError):
        return None


def lint_baseline(draft_text, repo, override=None):
    if override:
        return override
    m = re.search(r"\{\{git-head:([^}]+)\}\}", draft_text)
    if m:
        head = _head_of(m.group(1))
        if head:
            return head
    head = _head_of(repo)
    if not head:
        raise SystemExit(f"pkg-lint baseline unavailable: {repo} has no readable HEAD (pass --start)")
    return head


def pkg_lint_gate(out_path, start):
    """The un-fixed gate: no --repo-root, so the checker trusts its own repo."""
    r = subprocess.run(
        [sys.executable, "-I", PKG_LINT, "--start", start, out_path],
        capture_output=True, text=True,
    )
    if r.returncode != 0:
        os.remove(out_path)
        raise SystemExit("pkg-lint failed, package not frozen (fail closed):\n" + r.stdout + r.stderr)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("draft")
    ap.add_argument("out")
    ap.add_argument("--title", required=True)
    ap.add_argument("--role", required=True)
    ap.add_argument("--forbid", nargs="*", default=[])
    ap.add_argument("--requires-commit", action="store_true")
    ap.add_argument("--readonly", action="store_true")
    ap.add_argument("--identity", default="stand-in")
    ap.add_argument("--repo", default=os.getcwd())
    ap.add_argument("--start", default=None)
    ap.add_argument("--no-pkg-lint", action="store_true")
    a = ap.parse_args()
    if os.path.exists(a.out):
        raise SystemExit(f"EXISTS: {a.out}")
    draft_text = open(a.draft, encoding="utf-8").read()
    if "FORBIDDEN_FIXTURE_CLAUSE" in draft_text:
        raise SystemExit("upstream clause check failed")
    start = None if a.no_pkg_lint else lint_baseline(draft_text, a.repo, a.start)
    text = re.sub(r"\{\{(sha|verify-zip|verify-inv|git-head|git-tree):([^}]+)\}\}", resolve, draft_text)
    left = re.findall(r"\{\{[^}]*\}\}", text)
    if left:
        raise SystemExit(f"unresolved placeholders: {left}")
    with open(a.out, "x", encoding="utf-8") as f:
        f.write(text)
    if start is not None:
        pkg_lint_gate(a.out, start)
    h = sha(a.out)
    print(h)
    print("\n```text\n" + a.title + "\n角色：" + a.role + "\n包：~/" + a.out + "\nSHA-256：" + h + "\n授权，直接执行\n```")


if __name__ == "__main__":
    main()
