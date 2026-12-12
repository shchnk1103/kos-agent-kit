#!/usr/bin/env python3
"""Freeze a KOS task package whose baseline commit lives in another repository.

Why this exists: the packet format tools (freeze.py, kos-pkg-lint.py) ship with
the product repository, but KOS tooling itself changes in this kit. When the
package's baseline is a kit commit, the product-side freeze.py calls its gate
with only ``--start``; the checker then falls back to "the repository this
script lives in" and reports E11 for a baseline that does exist -- just not
there. The checker already supports ``--repo-root``; the freeze step never
passes it.

This entry reuses the authoritative freeze.py unchanged for every freezing
rule (placeholder resolution, clause lint, exclusive write, fail-closed gate)
and changes exactly two things:

1. the gate is re-run with ``--repo-root <target repo>``, so E11 resolves the
   baseline commit in the repository that actually contains it;
2. ``--repo`` defaults to the target repo, so the baseline is that repo's HEAD
   instead of the caller's working directory.

The upstream option to skip package lint is rejected. If the checker fails,
the package is removed and the exit status is non-zero, as in the original tool.

Usage:
    python3 -I kos_packet_freeze_repo.py DRAFT OUT --title T --role R \
        --tool-repo REPO_WITH_scripts/kos/freeze.py --repo-root TARGET_REPO \
        [any other freeze.py arguments]

Exit codes: 0 = frozen, 1 = lint/gate failure or bad arguments.
"""

from __future__ import annotations

import importlib.util
import os
import subprocess
import sys

USAGE = (
    "usage: kos_packet_freeze_repo.py DRAFT OUT --title T --role R "
    "--tool-repo REPO --repo-root REPO [freeze.py arguments]"
)


def pop_option(argv: list[str], name: str) -> tuple[str | None, list[str]]:
    """Remove ``--name VALUE`` or ``--name=VALUE`` from argv and return the value.

    Hand-rolled on purpose: the remaining arguments belong to the upstream
    freeze.py parser, and re-parsing them here could reinterpret positional
    values (for example the list after ``--forbid``). ``--name`` without a
    value is a hard error rather than a silent skip.
    """
    out: list[str] = []
    value: str | None = None
    i = 0
    while i < len(argv):
        token = argv[i]
        if token == name:
            if i + 1 >= len(argv):
                raise SystemExit(f"{name} requires a value\n{USAGE}")
            value = argv[i + 1]
            i += 2
            continue
        if token.startswith(name + "="):
            value = token[len(name) + 1:]
            i += 1
            continue
        out.append(token)
        i += 1
    return value, out


def has_option(argv: list[str], name: str) -> bool:
    """True when argv already carries ``--name VALUE`` or ``--name=VALUE``."""
    return any(t == name or t.startswith(name + "=") for t in argv)


def has_abbreviation(argv: list[str], name: str) -> bool:
    """True for the option or any prefix argparse would accept for it.

    The upstream parsers use argparse, which resolves unambiguous prefixes:
    ``--no-pkg-l`` means ``--no-pkg-lint``. Checking only the full spelling
    would leave that door open. No other upstream option shares a prefix with
    this one, so any prefix match is this option.
    """
    for token in argv:
        if not token.startswith("--") or token == "--":
            continue
        head = token.split("=", 1)[0]
        if name.startswith(head):
            return True
    return False


def load_freeze_tool(tool_repo: str):
    """Load the authoritative freeze.py from the product repository.

    The module is executed from its real path, so its own ``sys.path`` insert
    makes ``clauses_spec`` importable next to it and ``PKG_LINT``/``VERIFY``
    keep pointing at that repository's scripts.
    """
    path = os.path.join(tool_repo, "scripts", "kos", "freeze.py")
    if not os.path.isfile(path):
        raise SystemExit(f"freeze tool not found: {path}")
    spec = importlib.util.spec_from_file_location("_kos_authoritative_freeze", path)
    if spec is None or spec.loader is None:
        raise SystemExit(f"cannot load freeze tool: {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def make_gate(repo_root: str, pkg_lint: str):
    """Build the replacement gate: same checker, now told which repo to trust.

    Only the repository argument changes; on any non-zero result the package is
    removed and the process stops, so a failing gate can never leave a frozen
    package behind.
    """
    def gate(out_path: str, start: str) -> None:
        result = subprocess.run(
            [sys.executable, "-I", pkg_lint, "--start", start,
             "--repo-root", repo_root, out_path],
            capture_output=True, text=True,
        )
        if result.returncode != 0:
            os.remove(out_path)
            raise SystemExit(
                "pkg-lint failed, package not frozen (fail closed):\n"
                + result.stdout + result.stderr
            )
    return gate


def is_git_repository(path: str) -> bool:
    """A directory git accepts as a repository (an empty repo is still fine)."""
    if not os.path.isdir(path):
        return False
    result = subprocess.run(
        ["git", "-C", path, "rev-parse", "--git-dir"],
        capture_output=True, text=True,
    )
    return result.returncode == 0


def main() -> int:
    repo_root, argv = pop_option(sys.argv[1:], "--repo-root")
    tool_repo, argv = pop_option(argv, "--tool-repo")
    if not repo_root:
        raise SystemExit(f"--repo-root is required\n{USAGE}")
    if not tool_repo:
        raise SystemExit(f"--tool-repo is required\n{USAGE}")
    if has_abbreviation(argv, "--no-pkg-lint"):
        raise SystemExit(
            "--no-pkg-lint is not allowed (including argparse prefixes such as "
            "--no-pkg-l): the package gate is required"
        )
    if not is_git_repository(repo_root):
        raise SystemExit(f"--repo-root is not a git repository: {repo_root}")

    freeze = load_freeze_tool(tool_repo)
    for attr in ("pkg_lint_gate", "main"):
        if not hasattr(freeze, attr):
            raise SystemExit(
                f"{tool_repo}/scripts/kos/freeze.py has no {attr}; "
                "refusing to freeze through an unknown tool"
            )

    # Retarget only the gate; every other step stays the upstream one.
    freeze.pkg_lint_gate = make_gate(repo_root, freeze.PKG_LINT)
    if not has_option(argv, "--repo"):
        argv += ["--repo", repo_root]

    print(
        f"[kos_packet_freeze_repo] pkg-lint gate --repo-root={repo_root}",
        file=sys.stderr,
    )
    sys.argv = [os.path.join(tool_repo, "scripts", "kos", "freeze.py"), *argv]
    freeze.main()
    return 0


if __name__ == "__main__":
    sys.exit(main())
