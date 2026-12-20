#!/usr/bin/env python3
"""Runnable Cold A / Warm B / Negative Source-Change CAS benchmark harness (KOS-KIT-CAS-POLICY-008)."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
from typing import Any, Callable, Dict, List, Optional, Sequence

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import kos_xcode_guard as kxg


def _git_head(repo: Path) -> str:
    proc = subprocess.run(
        ["git", "-C", str(repo), "rev-parse", "HEAD"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        check=False,
    )
    if proc.returncode != 0 or not proc.stdout.strip():
        raise kxg.GuardError("NOT_A_GIT_WORKTREE", str(repo))
    return proc.stdout.strip()


def _git_is_clean(repo: Path) -> bool:
    proc = subprocess.run(
        ["git", "-C", str(repo), "status", "--porcelain"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        raise kxg.GuardError("NOT_A_GIT_WORKTREE", str(repo))
    return proc.stdout.strip() == ""


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run_cas_benchmark(
    worktree_a: Path,
    worktree_b: Path,
    cas_path: Path,
    dd_base: Path,
    scheme: str,
    destination: str,
    out_json: Path,
    negative_source_rel: Optional[str] = None,
    command_prefix_fn: Optional[Callable[[str, Path, Path], Sequence[str]]] = None,
    free_gib_fn: Callable[[Path], float] = kxg.default_free_gib,
    dir_bytes_fn: Callable[[Path], int] = kxg.default_dir_bytes,
) -> Dict[str, Any]:
    """Run Cold A (wt-a), Warm B (wt-b), and optional negative source-change C on controlled CAS."""
    if not _git_is_clean(worktree_a):
        raise kxg.GuardError("DIRTY_WORKTREE", str(worktree_a))
    if not _git_is_clean(worktree_b):
        raise kxg.GuardError("DIRTY_WORKTREE", str(worktree_b))

    rev_a = _git_head(worktree_a)
    rev_b = _git_head(worktree_b)
    if rev_a != rev_b:
        raise kxg.GuardError("WORKTREE_REVISION_MISMATCH", f"{rev_a} != {rev_b}")

    root_a = Path(kxg.resolve_build_root(worktree_a)["root"])
    root_b = Path(kxg.resolve_build_root(worktree_b)["root"])
    if os.path.realpath(str(root_a)) == os.path.realpath(str(root_b)):
        raise kxg.GuardError("SAME_WORKTREE_ROOT", str(root_a))

    shared_cas = kxg.resolve_shared_cas_path(cas_path, root_a, [root_a, root_b])
    _ = kxg.resolve_shared_cas_path(cas_path, root_b, [root_a, root_b])

    dd_a = kxg.derive_disjoint_dd_path(root_a, dd_base, "cold-a")
    dd_b = kxg.derive_disjoint_dd_path(root_b, dd_base, "warm-b")
    assert dd_a != dd_b

    results: Dict[str, Any] = {}
    steps: List[tuple[str, Path, Path, Optional[Dict[str, Any]]]] = [
        ("cold_a", root_a, dd_a, None),
        ("warm_b", root_b, dd_b, None),
    ]
    if negative_source_rel:
        disposable_root = out_json.parent / "disposable-neg-wt"
        # H5: the fixture must be a relative path with no ".." component, and
        # must stay inside the disposable copy after symlinks are resolved.
        rel = Path(negative_source_rel)
        if rel.is_absolute() or not rel.parts or ".." in rel.parts:
            raise kxg.GuardError("INVALID_NEGATIVE_SOURCE_REL", str(negative_source_rel))
        if disposable_root.exists():
            shutil.rmtree(disposable_root)
        shutil.copytree(root_b, disposable_root, symlinks=True)
        target_file = disposable_root / rel
        # Both sides realpath'd: the target must be strictly inside the copy.
        real_root = os.path.realpath(str(disposable_root))
        real_target = os.path.realpath(str(target_file))
        if real_target == real_root or not real_target.startswith(real_root + os.sep):
            raise kxg.GuardError("NEGATIVE_FIXTURE_ESCAPES_DISPOSABLE_ROOT", str(target_file))
        # A regular file only: a symlink or directory is refused before the
        # append below writes anything.
        if target_file.is_symlink() or not target_file.is_file():
            raise kxg.GuardError("MISSING_NEGATIVE_FIXTURE", str(target_file))
        before_hash = _sha256_file(target_file)
        with target_file.open("a", encoding="utf-8") as fh:
            fh.write("\n// cas-negative-source-change-probe\n")
        after_hash = _sha256_file(target_file)
        if before_hash == after_hash:
            raise kxg.GuardError("NEGATIVE_FIXTURE_UNCHANGED", str(target_file))
        dd_neg = kxg.derive_disjoint_dd_path(disposable_root, dd_base, "neg-source-change")
        steps.append((
            "negative_source_change",
            disposable_root,
            dd_neg,
            {
                "fixture_rel": negative_source_rel,
                "disposable_root": str(disposable_root),
                "before_sha256": before_hash,
                "after_sha256": after_hash,
                "rebuilt": True,
            },
        ))

    for step_name, wt_root, dd_path, change_ev in steps:
        if dd_path.exists():
            raise kxg.GuardError("NON_FRESH_DERIVED_DATA", str(dd_path))
        t0 = time.monotonic()
        cfg = kxg.XcodeGuardConfig(
            task_id=f"CAS-BENCH-{step_name}",
            run_nonce=f"bench-{step_name}",
            claim_id="bench",
            cas_path=shared_cas,
            derived_data_path=str(dd_path),
            scheme=scheme,
            destination=destination,
        )
        prefix = tuple(command_prefix_fn(step_name, wt_root, dd_path)) if command_prefix_fn else ()
        receipt = kxg.run_guarded_phases(
            cfg,
            phases=[("build", ("build-for-testing",))],
            cwd=wt_root,
            receipt_path=out_json.parent / f"receipt-{step_name}.json",
            log_path=out_json.parent / f"xcodebuild-{step_name}.log",
            free_gib_fn=free_gib_fn,
            dir_bytes_fn=dir_bytes_fn,
            command_prefix=prefix,
        )
        if receipt["status"] != "PASSED":
            raise kxg.GuardError("BENCHMARK_STEP_FAILED", f"{step_name}:{receipt.get('stop_reason')}")
        elapsed = round(time.monotonic() - t0, 4)
        metrics = receipt["cas_metrics"]
        step_rec: Dict[str, Any] = {
            "worktree_root": str(wt_root),
            "derived_data_path": str(dd_path),
            "elapsed_sec": elapsed,
            "status": receipt["status"],
            "cas_metrics": metrics,
            "miss_breakdown": {
                "misses": metrics["misses"],
                "total": metrics["total"],
                "prefix_mapping_verified": receipt["compiler_prefix_mapping"]["verified"],
            },
        }
        if change_ev is not None:
            step_rec["source_change_evidence"] = change_ev
        results[step_name] = step_rec

    report = {
        "schema_version": 1,
        "revision": rev_a,
        "cas_path": shared_cas,
        "negative_source_rel": negative_source_rel,
        "steps": results,
    }
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return report


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Cold A / Warm B CAS benchmark")
    parser.add_argument("--worktree-a", required=True)
    parser.add_argument("--worktree-b", required=True)
    parser.add_argument("--cas-path", required=True)
    parser.add_argument("--dd-base", required=True)
    parser.add_argument("--scheme", required=True)
    parser.add_argument("--destination", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--negative-source-rel", default=None)
    args = parser.parse_args(argv)
    rep = run_cas_benchmark(
        worktree_a=Path(args.worktree_a),
        worktree_b=Path(args.worktree_b),
        cas_path=Path(args.cas_path),
        dd_base=Path(args.dd_base),
        scheme=args.scheme,
        destination=args.destination,
        out_json=Path(args.out),
        negative_source_rel=args.negative_source_rel,
    )
    print(json.dumps(rep, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
