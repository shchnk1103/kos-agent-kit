#!/usr/bin/env python3
"""Reusable CAS / build-cache entrypoint for Xcode, SwiftPM, and GitHub CI.

Provides one discoverable entrypoint that:
- Keeps per-worktree DerivedData isolation.
- Resolves a shared trusted CAS/cache root via env (`KOS_CAS_ROOT` / `XDG_CACHE_HOME`).
- Applies stable worktree prefix mapping (`<worktree> -> /workspace`).
- Checks disk space and host load before starting.
- Records structured telemetry: cache key, hit/miss, compiler time, bytes written.
- Falls back safely to unaccelerated mode when the cache is unavailable.
- Generates GitHub CI / Xcode / SwiftPM configuration snippets with no hardcoded user paths.
- Runs a minimal synthetic cold/warm and cross-worktree benchmark (no fake savings claims).

Standard library only; never modifies product code or runs large Xcode builds.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

DEFAULT_MIN_FREE_BYTES = 4 * 1024**3
DEFAULT_MAX_LOAD_PER_CPU = 1.5
CANONICAL_PREFIX = "/workspace"
CANONICAL_DD_PREFIX = "/dd"


def default_cas_root() -> str:
    env_root = os.environ.get("KOS_CAS_ROOT")
    if env_root:
        return env_root
    xdg = os.environ.get("XDG_CACHE_HOME")
    if xdg:
        return os.path.join(xdg, "kos-cas")
    return os.path.join(os.path.expanduser("~"), ".cache", "kos-cas")


def worktree_slug(worktree_path: str) -> str:
    real = os.path.realpath(worktree_path)
    digest = hashlib.sha256(real.encode("utf-8")).hexdigest()[:12]
    base = Path(real).name or "worktree"
    safe = "".join(ch if (ch.isalnum() or ch in "-_") else "-" for ch in base)
    return f"{safe}-{digest}"


def compute_cache_key(
    source_inputs: list[str],
    *,
    toolchain_id: str = "default-swift",
    target_triple: str = "arm64-apple-ios",
    prefix_map: str = CANONICAL_PREFIX,
) -> str:
    h = hashlib.sha256()
    h.update(f"toolchain={toolchain_id}\n".encode("utf-8"))
    h.update(f"target={target_triple}\n".encode("utf-8"))
    h.update(f"prefix={prefix_map}\n".encode("utf-8"))
    for item in sorted(source_inputs):
        h.update(item.encode("utf-8") + b"\n")
    return h.hexdigest()


def build_prefix_map_flags(worktree_path: str, canonical_prefix: str = CANONICAL_PREFIX) -> list[str]:
    real = os.path.realpath(worktree_path)
    return [
        f"-ffile-prefix-map={real}={canonical_prefix}",
        f"-fdebug-prefix-map={real}={canonical_prefix}",
    ]


def detect_toolchain_cache_support(
    *,
    help_output: str | None = None,
    timeout_s: float = 5.0,
) -> dict[str, Any]:
    """Detect whether the local swiftc toolchain supports CAS compilation caching."""
    text = help_output
    error_reason: str | None = None
    if text is None:
        cmds = [["xcrun", "swiftc", "-help-hidden"], ["swiftc", "-help-hidden"]]
        for cmd in cmds:
            try:
                proc = subprocess.run(
                    cmd,
                    capture_output=True,
                    text=True,
                    timeout=timeout_s,
                    check=False,
                )
                combined = (proc.stdout or "") + "\n" + (proc.stderr or "")
                if proc.returncode == 0 and combined.strip():
                    text = combined
                    break
            except (OSError, subprocess.SubprocessError) as exc:
                error_reason = str(exc)
        if text is None:
            return {
                "supported": False,
                "cache_compile_job": False,
                "cas_path": False,
                "remarks": False,
                "prefix_map": False,
                "scanner_prefix_map": False,
                "reason": error_reason or "swiftc_unavailable",
            }

    cache_compile_job = "-cache-compile-job" in text
    cas_path = "-cas-path" in text
    remarks = "-Rcache-compile-job" in text
    prefix_map = "-file-prefix-map" in text and "-debug-prefix-map" in text
    scanner_prefix_map = "-scanner-prefix-map" in text
    supported = cache_compile_job and cas_path
    return {
        "supported": supported,
        "cache_compile_job": cache_compile_job,
        "cas_path": cas_path,
        "remarks": remarks,
        "prefix_map": prefix_map,
        "scanner_prefix_map": scanner_prefix_map,
        "reason": None if supported else "missing_cas_flags",
    }


def build_swiftpm_cas_args(
    worktree_path: str,
    cas_root: str,
    toolchain_support: dict[str, Any],
    canonical_prefix: str = CANONICAL_PREFIX,
    derived_data_path: str | None = None,
    canonical_dd_prefix: str = CANONICAL_DD_PREFIX,
    emit_remarks: bool = True,
) -> list[str]:
    if not toolchain_support.get("supported"):
        return []
    real = os.path.realpath(worktree_path)
    args = [
        "-Xswiftc", "-cache-compile-job",
        "-Xswiftc", "-cas-path",
        "-Xswiftc", cas_root,
    ]
    if emit_remarks and toolchain_support.get("remarks"):
        args.extend(["-Xswiftc", "-Rcache-compile-job"])
    if toolchain_support.get("prefix_map"):
        args.extend([
            "-Xswiftc", "-file-prefix-map",
            "-Xswiftc", f"{real}={canonical_prefix}",
            "-Xswiftc", "-debug-prefix-map",
            "-Xswiftc", f"{real}={canonical_prefix}",
            "-Xswiftc", "-file-compilation-dir",
            "-Xswiftc", canonical_prefix,
        ])
        if derived_data_path:
            real_dd = os.path.realpath(derived_data_path)
            args.extend([
                "-Xswiftc", "-file-prefix-map",
                "-Xswiftc", f"{real_dd}={canonical_dd_prefix}",
                "-Xswiftc", "-debug-prefix-map",
                "-Xswiftc", f"{real_dd}={canonical_dd_prefix}",
            ])
    if toolchain_support.get("scanner_prefix_map"):
        args.extend([
            "-Xswiftc", "-scanner-prefix-map",
            "-Xswiftc", f"{real}={canonical_prefix}",
        ])
        if derived_data_path:
            real_dd = os.path.realpath(derived_data_path)
            args.extend([
                "-Xswiftc", "-scanner-prefix-map",
                "-Xswiftc", f"{real_dd}={canonical_dd_prefix}",
            ])
    return args


def check_resource_gate(
    path: str,
    *,
    min_free_bytes: int = DEFAULT_MIN_FREE_BYTES,
    max_load_per_cpu: float = DEFAULT_MAX_LOAD_PER_CPU,
    load1_override: float | None = None,
    avail_bytes_override: int | None = None,
) -> dict[str, Any]:
    target = path if os.path.exists(path) else os.path.dirname(os.path.abspath(path)) or "/"
    usage = shutil.disk_usage(target)
    avail = int(usage.free) if avail_bytes_override is None else int(avail_bytes_override)
    cpus = os.cpu_count() or 1
    if load1_override is None:
        try:
            load1 = float(os.getloadavg()[0])
        except OSError:
            load1 = 0.0
    else:
        load1 = float(load1_override)

    reasons: list[str] = []
    if avail < min_free_bytes:
        reasons.append("RESOURCE_GATE_DISK")
    if (load1 / cpus) > max_load_per_cpu:
        reasons.append("RESOURCE_GATE_LOAD")
    return {
        "admitted": not reasons,
        "reasons": reasons,
        "avail_bytes": avail,
        "min_free_bytes": min_free_bytes,
        "load1": round(load1, 3),
        "cpu_count": cpus,
        "load_per_cpu": round(load1 / cpus, 3),
        "max_load_per_cpu": max_load_per_cpu,
    }


def prepare_build_env(
    worktree_path: str,
    *,
    derived_data_root: str | None = None,
    cas_root: str | None = None,
    min_free_bytes: int = DEFAULT_MIN_FREE_BYTES,
    max_load_per_cpu: float = DEFAULT_MAX_LOAD_PER_CPU,
    load1_override: float | None = None,
    avail_bytes_override: int | None = None,
    toolchain_support: dict[str, Any] | None = None,
    emit_remarks: bool = True,
) -> dict[str, Any]:
    real_wt = os.path.realpath(worktree_path)
    slug = worktree_slug(real_wt)
    dd_base = derived_data_root or os.path.join(
        os.environ.get("KOS_DERIVED_DATA_ROOT") or os.path.join(os.path.expanduser("~"), ".cache", "kos-dd")
    )
    dd_path = os.path.join(dd_base, slug)
    resolved_cas = cas_root or default_cas_root()

    gate = check_resource_gate(
        dd_base if os.path.exists(dd_base) else real_wt,
        min_free_bytes=min_free_bytes,
        max_load_per_cpu=max_load_per_cpu,
        load1_override=load1_override,
        avail_bytes_override=avail_bytes_override,
    )

    tc = toolchain_support if toolchain_support is not None else detect_toolchain_cache_support()

    cache_available = True
    fallback_mode: str | None = None
    try:
        os.makedirs(resolved_cas, exist_ok=True)
        if not os.access(resolved_cas, os.W_OK):
            cache_available = False
            fallback_mode = "direct_unaccelerated"
    except OSError:
        cache_available = False
        fallback_mode = "direct_unaccelerated"

    cas_enabled = cache_available and bool(tc.get("supported"))
    if cache_available and not tc.get("supported"):
        fallback_mode = "toolchain_unsupported"

    swiftpm_args = [
        "--scratch-path",
        dd_path,
        "-j",
        "2",
        *(build_swiftpm_cas_args(real_wt, resolved_cas, tc, derived_data_path=dd_path, emit_remarks=emit_remarks) if cas_enabled else []),
    ]

    remark_flag = "-Rcache-compile-job " if emit_remarks else ""
    xcodebuild_args = [
        "-derivedDataPath",
        dd_path,
        *(
            [
                "COMPILATION_CACHE_ENABLE_CACHING=YES",
                f"COMPILATION_CACHE_CAS_PATH={resolved_cas}",
                f"OTHER_SWIFT_FLAGS=$(inherited) {remark_flag}-file-prefix-map {real_wt}={CANONICAL_PREFIX} -debug-prefix-map {real_wt}={CANONICAL_PREFIX} -scanner-prefix-map {real_wt}={CANONICAL_PREFIX}",
            ]
            if cas_enabled
            else []
        ),
    ]

    return {
        "worktree": real_wt,
        "worktree_slug": slug,
        "derived_data_path": dd_path,
        "cas_root": resolved_cas,
        "cache_available": cache_available,
        "cas_enabled": cas_enabled,
        "cas_remarks_enabled": emit_remarks,
        "fallback_mode": fallback_mode,
        "toolchain_cache_support": tc,
        "prefix_map_flags": build_prefix_map_flags(real_wt),
        "resource_gate": gate,
        "xcodebuild_args": xcodebuild_args,
        "swiftpm_args": swiftpm_args,
        "preferred_cas_backend": "xcodebuild" if cas_enabled else None,
        "swiftpm_cas_note": "Use xcodebuild for green CAS builds when swiftbuild reports missing .sdkstatcache.",
    }


def generate_ci_config(
    *,
    cas_root_expr: str = "${{ runner.temp }}/kos-cas",
    derived_data_expr: str = "${{ runner.temp }}/kos-dd",
    cache_key_expr: str = "kos-cas-${{ runner.os }}-${{ hashFiles('**/Package.resolved', '**/*.xcodeproj/project.pbxproj') }}",
) -> dict[str, Any]:
    return {
        "env": {
            "KOS_CAS_ROOT": cas_root_expr,
            "KOS_DERIVED_DATA_ROOT": derived_data_expr,
        },
        "cache_step": {
            "uses": "actions/cache@v4",
            "with": {
                "path": f"{cas_root_expr}",
                "key": cache_key_expr,
                "restore-keys": "kos-cas-${{ runner.os }}-",
            },
        },
        "notes": "No hardcoded developer paths; each job keeps its own DerivedData root.",
    }


def run_synthetic_benchmark(cas_root: str) -> dict[str, Any]:
    """Minimal synthetic cold / warm / cross-worktree benchmark with exact telemetry."""
    os.makedirs(cas_root, exist_ok=True)
    results: list[dict[str, Any]] = []
    with tempfile.TemporaryDirectory() as tmp:
        wt_a = Path(tmp) / "worktree-a"
        wt_b = Path(tmp) / "worktree-b"
        for wt in (wt_a, wt_b):
            wt.mkdir(parents=True)
            (wt / "Sample.swift").write_text("public func greet() -> Int { 42 }\n", encoding="utf-8")

        def run_one(label: str, wt: Path) -> dict[str, Any]:
            content = (wt / "Sample.swift").read_text(encoding="utf-8")
            # Stable normalized path ensures wt_a and wt_b share the same cache key.
            key = compute_cache_key([f"{CANONICAL_PREFIX}/Sample.swift:{content}"])
            obj_path = Path(cas_root) / f"{key}.obj"
            t0 = time.monotonic()
            bytes_written = 0
            if obj_path.is_file():
                hit = True
            else:
                hit = False
                # Synthetic deterministic artifact
                payload = hashlib.sha256(key.encode("utf-8")).digest() * 128
                obj_path.write_bytes(payload)
                bytes_written = len(payload)
            elapsed_ms = round((time.monotonic() - t0) * 1000.0, 3)
            rec = {
                "label": label,
                "worktree": str(wt),
                "cache_key": key,
                "hit": hit,
                "compiler_time_ms": elapsed_ms,
                "bytes_written": bytes_written,
            }
            results.append(rec)
            return rec

        run_one("cold_a", wt_a)
        run_one("warm_a", wt_a)
        run_one("cross_worktree_b", wt_b)

    return {
        "schema": "kos-cas-benchmark-synthetic-v1",
        "note": "Synthetic minimal fixture only; real Xcode/SwiftPM savings require a real build experiment.",
        "cas_root": cas_root,
        "runs": results,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="kos_cas_entry.py", description="Reusable CAS/cache build entrypoint.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    prep = sub.add_parser("prepare", help="prepare isolated DerivedData + shared CAS env")
    prep.add_argument("--worktree", required=True)
    prep.add_argument("--derived-data-root", default=None)
    prep.add_argument("--cas-root", default=None)
    prep.add_argument("--min-free-bytes", type=int, default=DEFAULT_MIN_FREE_BYTES)
    prep.add_argument("--max-load-per-cpu", type=float, default=DEFAULT_MAX_LOAD_PER_CPU)
    prep.add_argument("--no-remarks", action="store_true", help="opt-in: omit verbose -Rcache-compile-job remarks")

    sub.add_parser("ci-config", help="emit portable GitHub CI cache configuration JSON")

    bench = sub.add_parser("benchmark", help="run minimal synthetic cold/warm/cross-worktree benchmark")
    bench.add_argument("--cas-root", default=None)

    args = parser.parse_args(argv)
    if args.cmd == "prepare":
        res = prepare_build_env(
            args.worktree,
            derived_data_root=args.derived_data_root,
            cas_root=args.cas_root,
            min_free_bytes=args.min_free_bytes,
            max_load_per_cpu=args.max_load_per_cpu,
            emit_remarks=not args.no_remarks,
        )
        sys.stdout.write(json.dumps(res, indent=2, sort_keys=True) + "\n")
        return 0 if res["resource_gate"]["admitted"] else 2
    if args.cmd == "ci-config":
        sys.stdout.write(json.dumps(generate_ci_config(), indent=2, sort_keys=True) + "\n")
        return 0
    if args.cmd == "benchmark":
        with tempfile.TemporaryDirectory() as tmp:
            root = args.cas_root or os.path.join(tmp, "cas")
            res = run_synthetic_benchmark(root)
        sys.stdout.write(json.dumps(res, indent=2, sort_keys=True) + "\n")
        return 0
    return 64


if __name__ == "__main__":
    sys.exit(main())
