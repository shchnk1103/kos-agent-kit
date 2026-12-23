#!/usr/bin/env python3
"""Self-contained non-product SwiftPM fixture benchmark for real GitHub Actions runners.

Measures baseline-nocas, cold, and warm builds using kos_resource_policy.py,
kos_cas_entry.py, and kos_cas_archive.py without touching Universe Keyboard.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import kos_cas_archive
import kos_cas_entry
import kos_ci_scaled_fixture
import kos_resource_policy

FIXTURE_VERSION = "kos-ci-fixture-150-v1"


def _run_text(cmd: list[str], cwd: Path | None = None) -> tuple[int, str]:
    try:
        proc = subprocess.run(cmd, cwd=str(cwd) if cwd else None, capture_output=True, text=True)
        return proc.returncode, ((proc.stdout or "") + "\n" + (proc.stderr or "")).strip()
    except FileNotFoundError as exc:
        return 127, str(exc)


def generate_fixture(root: Path) -> dict[str, Any]:
    """Generate a deterministic 3-library + 1-executable (24-file) SwiftPM package."""
    if root.exists():
        shutil.rmtree(root)
    root.mkdir(parents=True, exist_ok=True)

    package_swift = """// swift-tools-version: 5.9
import PackageDescription

let package = Package(
    name: "KosCasPilotFixture",
    targets: [
        .target(name: "CoreModels"),
        .target(name: "MathEngine", dependencies: ["CoreModels"]),
        .target(name: "TextCodec", dependencies: ["CoreModels", "MathEngine"]),
        .executableTarget(name: "BenchCLI", dependencies: ["CoreModels", "MathEngine", "TextCodec"]),
    ]
)
"""
    (root / "Package.swift").write_text(package_swift, encoding="utf-8")

    # 8 files in CoreModels
    core_dir = root / "Sources" / "CoreModels"
    core_dir.mkdir(parents=True, exist_ok=True)
    for i in range(8):
        src = f"""import Foundation

public protocol CoreEntity{i}: Sendable, Hashable {{
    associatedtype Payload: Sendable & Hashable
    var id: Int {{ get }}
    var payload: Payload {{ get }}
    func checksum() -> UInt64
}}

public enum CoreState{i}: Int, Codable, Sendable, CaseIterable {{
    case idle = 0
    case active = 1
    case paused = 2
    case completed = 3

    public func next() -> CoreState{i} {{
        CoreState{i}(rawValue: (self.rawValue + 1) % 4) ?? .idle
    }}
}}

public struct CoreRecord{i}<T: Sendable & Hashable>: CoreEntity{i} {{
    public let id: Int
    public let payload: T
    public let state: CoreState{i}
    public let weights: [Double]

    public init(id: Int, payload: T, state: CoreState{i} = .idle, weights: [Double] = [1.0, 2.0, 3.0]) {{
        self.id = id
        self.payload = payload
        self.state = state
        self.weights = weights
    }}

    public func checksum() -> UInt64 {{
        var acc: UInt64 = UInt64(bitPattern: Int64(id)) &* 1099511628211
        acc ^= UInt64(state.rawValue + {i + 1})
        for w in weights {{
            acc = (acc &* 31) ^ w.bitPattern
        }}
        return acc
    }}

    public func transformed(_ scale: Double) -> CoreRecord{i}<T> {{
        CoreRecord{i}(id: id + 1, payload: payload, state: state.next(), weights: weights.map {{ $0 * scale + Double({i}) }})
    }}
}}
"""
        (core_dir / f"CoreModels{i}.swift").write_text(src, encoding="utf-8")

    # 8 files in MathEngine
    math_dir = root / "Sources" / "MathEngine"
    math_dir.mkdir(parents=True, exist_ok=True)
    for i in range(8):
        src = f"""import CoreModels

public struct MatrixKernel{i}: Sendable {{
    public let bias: Double
    public init(bias: Double = Double({i + 1}) * 0.25) {{
        self.bias = bias
    }}

    public func evaluate<T: Sendable & Hashable>(records: [CoreRecord{i}<T>]) -> (sum: Double, hash: UInt64) {{
        var sum = bias
        var hash: UInt64 = 1469598103934665603
        for (idx, rec) in records.enumerated() {{
            let step = rec.transformed(1.0 + Double(idx) * 0.05)
            for (j, w) in step.weights.enumerated() {{
                sum += (w * Double(j + 1)) / Double(idx + 2)
            }}
            hash = (hash ^ step.checksum()) &* 1099511628211
        }}
        return (sum, hash)
    }}

    public func series(count: Int) -> [Double] {{
        var out: [Double] = []
        out.reserveCapacity(max(0, count))
        var cur = bias
        for k in 0..<max(0, count) {{
            cur = (cur * 1.0001) + Double((k + {i}) % 17) * 0.125
            out.append(cur)
        }}
        return out
    }}
}}
"""
        (math_dir / f"MathEngine{i}.swift").write_text(src, encoding="utf-8")

    # 7 files in TextCodec
    codec_dir = root / "Sources" / "TextCodec"
    codec_dir.mkdir(parents=True, exist_ok=True)
    for i in range(7):
        src = f"""import Foundation
import CoreModels
import MathEngine

public struct CodecPipeline{i}: Sendable {{
    public let tag: String
    public init(tag: String = "codec-{i}") {{
        self.tag = tag
    }}

    public func encodeBatch(seed: Int) -> String {{
        let items = (0..<6).map {{ k in
            CoreRecord{i}(id: seed + k, payload: "\\(tag)-\\(k)", state: CoreState{i}(rawValue: k % 4) ?? .idle)
        }}
        let kernel = MatrixKernel{i}(bias: Double(seed % 11) + 0.5)
        let res = kernel.evaluate(records: items)
        let seq = kernel.series(count: 8).map {{ String(format: "%.3f", $0) }}.joined(separator: ",")
        return "\\(tag)|\\(String(format: "%.4f", res.sum))|\\(res.hash)|\\(seq)"
    }}
}}
"""
        (codec_dir / f"TextCodec{i}.swift").write_text(src, encoding="utf-8")

    # 1 executable file in BenchCLI
    cli_dir = root / "Sources" / "BenchCLI"
    cli_dir.mkdir(parents=True, exist_ok=True)
    cli_lines = ["import CoreModels", "import MathEngine", "import TextCodec", "", "@main", "struct BenchCLI {", "    static func main() {", "        var total = 0"]
    for i in range(7):
        cli_lines.append(f"        total += CodecPipeline{i}().encodeBatch(seed: {i + 10}).count")
    cli_lines.append("        let extra = MatrixKernel7().series(count: 16).count")
    cli_lines.append('        print("fixture_ok:\\(total + extra)")')
    cli_lines.append("    }")
    cli_lines.append("}")
    (cli_dir / "BenchCLI.swift").write_text("\n".join(cli_lines) + "\n", encoding="utf-8")

    h = hashlib.sha256()
    h.update(FIXTURE_VERSION.encode("utf-8"))
    file_count = 0
    for p in sorted(root.rglob("*")):
        if p.is_file():
            rel = p.relative_to(root).as_posix()
            h.update(rel.encode("utf-8"))
            h.update(p.read_bytes())
            file_count += 1

    return {"fixture_root": str(root), "file_count": file_count, "fixture_sha256": h.hexdigest()}



def generate_fixture_for_profile(
    root: Path,
    *,
    profile: str = "small",
    complexity: int | None = None,
) -> dict[str, Any]:
    if profile == "scaled":
        comp = kos_ci_scaled_fixture.DEFAULT_COMPLEXITY if complexity is None else int(complexity)
        return kos_ci_scaled_fixture.generate_scaled_fixture(root, complexity=comp)
    if profile == "small":
        info = generate_fixture(root)
        info.setdefault("fixture_profile", "small")
        info.setdefault("module_count", 4)
        info.setdefault("swift_file_count", 24)
        info.setdefault("complexity", None)
        return info
    raise ValueError(f"Unknown fixture profile: {profile!r}")


def compute_scope_hash(
    fixture_sha256: str,
    *,
    suggested_j: int | None = None,
    fixture_profile: str = "small",
) -> dict[str, Any]:
    _, swift_ver = _run_text(["swift", "--version"])
    _, xcode_ver = _run_text(["xcodebuild", "-version"])
    _, sw_ver = _run_text(["sw_vers"])
    h = hashlib.sha256()
    h.update(f"profile={fixture_profile}".encode("utf-8"))
    h.update(fixture_sha256.encode("utf-8"))
    h.update(swift_ver.encode("utf-8"))
    h.update(platform.machine().encode("utf-8"))
    if suggested_j is not None:
        h.update(f"suggested_j={int(suggested_j)}".encode("utf-8"))
    info: dict[str, Any] = {
        "fixture_profile": fixture_profile,
        "scope_hash": h.hexdigest()[:24],
        "swift_version": swift_ver.splitlines()[0] if swift_ver else "unknown",
        "xcode_version": " / ".join(xcode_ver.splitlines()[:2]) if xcode_ver else "unknown",
        "macos_version": " ".join(sw_ver.splitlines()) if sw_ver else platform.platform(),
    }
    if suggested_j is not None:
        info["suggested_j"] = int(suggested_j)
    return info


def settle_runner_load(
    *,
    target_ratio: float = 0.90,
    max_wait_s: float = 120.0,
    poll_interval_s: float = 5.0,
) -> dict[str, Any]:
    """Wait out transient ephemeral-VM boot load spikes before timed benchmarking."""
    t0 = time.monotonic()
    load_start = _sample_load()
    polls = 0
    cur = load_start
    while cur["cpu_ratio"] >= target_ratio and (time.monotonic() - t0) < max_wait_s:
        remaining = max_wait_s - (time.monotonic() - t0)
        if remaining <= 0:
            break
        time.sleep(min(poll_interval_s, remaining))
        polls += 1
        cur = _sample_load()
    return {
        "settled": cur["cpu_ratio"] < target_ratio,
        "target_ratio": target_ratio,
        "settle_s": round(time.monotonic() - t0, 4),
        "polls": polls,
        "load_start": load_start,
        "load_end": cur,
    }



def parse_cache_metrics(combined_out: str) -> dict[str, Any]:
    """Parse CAS hit/miss counts across Xcodebuild, Swift 6.4+, and Swift 6.2 replay remarks."""
    out_lines = combined_out.splitlines()
    remark_hits = sum(1 for line in out_lines if "remark: cache hit" in line.lower())
    remark_misses = sum(1 for line in out_lines if "remark: cache miss" in line.lower())
    remark_replays = sum(1 for line in out_lines if "remark: replay output" in line.lower())
    replay_diag_hits = sum(
        1
        for line in out_lines
        if "remark: replay output file '<cached-diagnostics>'" in line.lower()
    )
    sample_remarks = [
        line[:200]
        for line in out_lines
        if ("remark:" in line.lower() or "cache" in line.lower() or "replay" in line.lower())
    ][:12]
    xb_match = re.search(
        r"note:\s*(\d+)\s+hits\s*/\s*(\d+)\s+cacheable\s+tasks",
        combined_out,
        re.IGNORECASE,
    )
    if xb_match:
        hits = int(xb_match.group(1))
        hit_total = int(xb_match.group(2))
        misses = max(0, hit_total - hits)
        metrics_source = "xcodebuild_CompilationCacheMetrics"
    elif remark_hits > 0:
        hits = remark_hits
        misses = remark_misses
        hit_total = hits + misses
        metrics_source = "swiftc_remarks"
    elif replay_diag_hits > 0:
        hits = replay_diag_hits
        misses = remark_misses
        hit_total = hits + misses
        metrics_source = "swiftc_replay_remarks"
    else:
        hits = remark_hits
        misses = remark_misses
        hit_total = hits + misses
        metrics_source = "swiftc_remarks"
    hit_rate = round((hits / hit_total) * 100.0, 2) if hit_total > 0 else None
    return {
        "hits": hits,
        "misses": misses,
        "total_tasks": hit_total,
        "remark_hits": remark_hits,
        "remark_misses": remark_misses,
        "remark_replays": remark_replays,
        "replay_diag_hits": replay_diag_hits,
        "metrics_source": metrics_source,
        "hit_rate_pct": hit_rate,
        "sample_remarks": sample_remarks,
    }


def _supports_build_system_flag() -> bool:
    rc, out = _run_text(["swift", "build", "--help"])
    return rc == 0 and "--build-system" in out


def _sample_load() -> dict[str, Any]:
    cpus = os.cpu_count() or 1
    try:
        l1, l5, l15 = os.getloadavg()
    except OSError:
        l1 = l5 = l15 = 0.0
    return {
        "cpu_count": cpus,
        "load1": round(l1, 3),
        "load5": round(l5, 3),
        "load15": round(l15, 3),
        "cpu_ratio": round(l1 / cpus, 3),
    }


def run_benchmark(
    *,
    mode: str,
    fixture_root: Path,
    cas_root: Path,
    derived_data_root: Path,
    archive_dir: Path,
    out_json: Path,
    requested_j: int | None = None,
    expected_j: int | None = None,
    run_index: int | None = None,
    fixture_profile: str = "small",
    fixture_complexity: int | None = None,
    max_archive_bytes: int | None = None,
    max_allocated_bytes: int | None = None,
) -> dict[str, Any]:
    t_total = time.monotonic()
    load_before = _sample_load()

    t_setup = time.monotonic()
    fix = generate_fixture_for_profile(fixture_root, profile=fixture_profile, complexity=fixture_complexity)

    if derived_data_root.exists():
        shutil.rmtree(derived_data_root)
    derived_data_root.mkdir(parents=True, exist_ok=True)

    if mode in ("baseline-nocas", "cold") and cas_root.exists():
        shutil.rmtree(cas_root)
    cas_root.mkdir(parents=True, exist_ok=True)

    policy_wait_s = 0.0
    policy_retries = 0
    policy_initial_decision = None
    while True:
        live_host = kos_resource_policy.sample_host(derived_data_root)
        policy = kos_resource_policy.evaluate_policy(
            load1=live_host["load1"],
            load5=live_host["load5"],
            load15=live_host["load15"],
            cpu_count=live_host["cpu_count"],
            free_gib=live_host["free_gib"],
            requested_j=int(requested_j) if requested_j is not None else max(2, os.cpu_count() or 2),
            requested_batch_size=1,
        )
        if policy_initial_decision is None:
            policy_initial_decision = policy["decision"]
        if policy["safe_to_proceed"]:
            break
        # Ephemeral GitHub macOS VMs can exhibit transient boot load1 spikes (>2.5x CPUs).
        # Never bypass hard disk floor; only wait for transient CPU load to settle.
        if policy["budget"]["disk_tier"] == "below_hard_floor" or policy_retries >= 9:
            raise RuntimeError(f"Adaptive resource policy paused build after {policy_retries} retries: {policy}")
        policy_retries += 1
        time.sleep(10.0)
        policy_wait_s = round(policy_wait_s + 10.0, 4)

    effective_req_j = int(requested_j) if requested_j is not None else max(2, os.cpu_count() or 2)
    suggested_j = int(policy["suggested_j"])
    scope_info = compute_scope_hash(
        fix["fixture_sha256"],
        suggested_j=suggested_j if requested_j is not None else None,
        fixture_profile=fixture_profile,
    )
    prep = kos_cas_entry.prepare_build_env(
        str(fixture_root),
        derived_data_root=str(derived_data_root),
        cas_root=str(cas_root),
        max_load_per_cpu=2.5,
    )
    setup_s = round(time.monotonic() - t_setup, 4)

    unpack_info: dict[str, Any] = {"present": False, "verified": False, "unpack_s": 0.0}
    if mode == "warm":
        unpack_kwargs: dict[str, Any] = {"expected_scope": scope_info["scope_hash"]}
        if max_archive_bytes is not None:
            unpack_kwargs["max_archive_bytes"] = int(max_archive_bytes)
        elif fixture_profile == "scaled":
            unpack_kwargs["max_archive_bytes"] = 256 * 1024 * 1024
        if max_allocated_bytes is not None:
            unpack_kwargs["max_allocated_bytes"] = int(max_allocated_bytes)
        elif fixture_profile == "scaled":
            unpack_kwargs["max_allocated_bytes"] = 512 * 1024 * 1024
        unpack_info = kos_cas_archive.unpack_sparse_cas(
            archive_dir,
            cas_root,
            **unpack_kwargs,
        )
        if not unpack_info.get("verified"):
            raise RuntimeError(f"Warm mode requires verified CAS archive, got: {unpack_info}")
        builtin_cas = cas_root / "builtin"
        if builtin_cas.is_dir():
            v_rc, v_out = _run_text(["xcrun", "llvm-cas", "--cas", str(builtin_cas), "--validate"])
            unpack_info["llvm_cas_validate_rc"] = v_rc
            if v_rc != 0:
                print(f"post-unpack llvm-cas validate warning (rc={v_rc}): {v_out}", file=sys.stderr)

    use_bs_native = _supports_build_system_flag()
    scanner_prefix_map_stripped = False
    # Use SwiftPM native backend with explicit-module-build on Xcode 26.3 (Swift 6.2.4)
    # so LLVM OnDiskCAS sparse files are directly exercised across ephemeral VMs
    # without Xcode 26.3 SWBBuildService cross-VM replay crashes.
    cmd = ["swift", "build"]
    if use_bs_native:
        cmd.extend(["--build-system", "native"])
    if mode == "baseline-nocas":
        cmd.extend([
            "--scratch-path",
            str(Path(prep["derived_data_path"]) / "swiftpm"),
            "-j",
            str(suggested_j),
        ])
    else:
        if not prep["cas_enabled"]:
            raise RuntimeError(f"Toolchain CAS not enabled on runner: {prep['toolchain_cache_support']}")
        args = list(prep["swiftpm_args"])
        if "-j" in args:
            args[args.index("-j") + 1] = str(suggested_j)
        cmd.extend(["-Xswiftc", "-explicit-module-build"])
        cmd.extend(args)

    t_comp = time.monotonic()
    first_output_s: float | None = None
    building_start_s: float | None = None
    build_complete_s: float | None = None
    swiftpm_reported_s: float | None = None
    collected_lines: list[str] = []
    phase_timeline: list[dict[str, Any]] = []
    seen_milestones: set[str] = set()
    proc = subprocess.Popen(
        cmd,
        cwd=str(fixture_root),
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
    )
    assert proc.stdout is not None
    for raw_line in proc.stdout:
        now_rel = round(time.monotonic() - t_comp, 4)
        if first_output_s is None:
            first_output_s = now_rel
        if building_start_s is None and "Building for " in raw_line:
            building_start_s = now_rel
        if "Build complete!" in raw_line:
            build_complete_s = now_rel
            m_rep = re.search(r"Build complete!\s*\(([0-9.]+)s\)", raw_line)
            if m_rep:
                swiftpm_reported_s = float(m_rep.group(1))
        line_clean = raw_line.rstrip("\n")
        for key in ("Building for ", "Compiling CoreSchema", "Compiling CodecEngine", "Compiling QueryPlanner", "Compiling RuleRuntime", "Compiling AppFacade", "Compiling BenchCLI", "Linking BenchCLI", "Build complete!"):
            if key in line_clean and key not in seen_milestones:
                seen_milestones.add(key)
                phase_timeline.append({"t_s": now_rel, "event": key, "line": line_clean[:120]})
        collected_lines.append(line_clean)
    rc = proc.wait()
    compiler_s = round(time.monotonic() - t_comp, 4)
    combined_out = "\n".join(collected_lines)
    if rc != 0:
        sys.stderr.write(combined_out + "\n")
        raise RuntimeError(f"swift build failed (rc={rc})")

    parsed_cache = parse_cache_metrics(combined_out)
    hits = parsed_cache["hits"]
    misses = parsed_cache["misses"]
    hit_total = parsed_cache["total_tasks"]
    remark_hits = parsed_cache["remark_hits"]
    remark_misses = parsed_cache["remark_misses"]
    remark_replays = parsed_cache["remark_replays"]
    metrics_source = parsed_cache["metrics_source"]
    hit_rate = parsed_cache["hit_rate_pct"]
    out_lines = combined_out.splitlines()
    sample_remarks = parsed_cache["sample_remarks"]
    build_output_tail = [line[:200] for line in out_lines[-8:]]

    cas_stats = kos_cas_archive.measure_tree(cas_root)
    dd_stats = kos_cas_archive.measure_tree(derived_data_root)

    pack_info: dict[str, Any] = {}
    if mode == "cold":
        # Quiesce Xcode's background SWBBuildService daemon so OnDiskCAS mmap files
        # are cleanly flushed and unlocked before archiving.
        subprocess.run(["pkill", "-TERM", "-x", "SWBBuildService"], capture_output=True)
        time.sleep(1.0)
        builtin_cas = cas_root / "builtin"
        if builtin_cas.is_dir():
            v_rc, v_out = _run_text(["xcrun", "llvm-cas", "--cas", str(builtin_cas), "--validate"])
            if v_rc != 0:
                print(f"pre-pack llvm-cas validate warning (rc={v_rc}): {v_out}", file=sys.stderr)
        pack_kwargs: dict[str, Any] = {"cache_scope": scope_info["scope_hash"]}
        if max_archive_bytes is not None:
            pack_kwargs["max_archive_bytes"] = int(max_archive_bytes)
        elif fixture_profile == "scaled":
            pack_kwargs["max_archive_bytes"] = 256 * 1024 * 1024
        if max_allocated_bytes is not None:
            pack_kwargs["max_allocated_bytes"] = int(max_allocated_bytes)
        elif fixture_profile == "scaled":
            pack_kwargs["max_allocated_bytes"] = 512 * 1024 * 1024
        pack_info = kos_cas_archive.pack_sparse_cas(
            cas_root,
            archive_dir,
            **pack_kwargs,
        )

    load_after = _sample_load()
    script_total_s = round(time.monotonic() - t_total, 4)

    result: dict[str, Any] = {
        "schema": "kos-ci-real-runner-150-v1",
        "mode": mode,
        "runner_os": platform.system(),
        "runner_arch": platform.machine(),
        "macos_version": scope_info["macos_version"],
        "xcode_version": scope_info["xcode_version"],
        "swift_version": scope_info["swift_version"],
        "scope_hash": scope_info["scope_hash"],
        "fixture_profile": fix.get("fixture_profile", fixture_profile),
        "fixture_module_count": fix.get("module_count"),
        "fixture_swift_file_count": fix.get("swift_file_count"),
        "fixture_complexity": fix.get("complexity"),
        "fixture_file_count": fix["file_count"],
        "fixture_sha256": fix["fixture_sha256"],
        "backend": "swiftpm-native",
        "scanner_prefix_map_stripped": scanner_prefix_map_stripped,
        "run_index": run_index,
        "requested_j": effective_req_j,
        "expected_j": expected_j,
        "policy_decision": policy["decision"],
        "policy_initial_decision": policy_initial_decision,
        "policy_retries": policy_retries,
        "policy_wait_s": policy_wait_s,
        "policy_waited": policy_wait_s > 0.0,
        "policy_mode_changed": policy_initial_decision != policy["decision"],
        "suggested_j": suggested_j,
        "concurrency_matched": expected_j is None or suggested_j == expected_j,
        "fair_comparable": (
            policy_wait_s == 0.0
            and policy_initial_decision == policy["decision"]
            and (expected_j is None or suggested_j == expected_j)
        ),
        "free_gib": policy["budget"]["free_gib"],
        "cas_enabled": prep["cas_enabled"],
        "toolchain_cache_support": prep["toolchain_cache_support"],
        "load_before": load_before,
        "load_after": load_after,
        "timings_s": {
            "setup_s": setup_s,
            "unpack_verify_s": unpack_info.get("unpack_s", 0.0),
            "compiler_s": compiler_s,
            "compiler_first_output_s": first_output_s,
            "compiler_building_start_s": building_start_s,
            "compiler_build_complete_s": build_complete_s,
            "compiler_post_complete_s": (
                round(compiler_s - build_complete_s, 4) if build_complete_s is not None else None
            ),
            "swiftpm_reported_build_s": swiftpm_reported_s,
            "phase_timeline": phase_timeline,
            "pack_s": pack_info.get("pack_s", 0.0),
            "script_total_s": script_total_s,
        },
        "cache": {
            "hits": hits,
            "misses": misses,
            "total_tasks": hit_total,
            "remark_hits": remark_hits,
            "remark_misses": remark_misses,
            "remark_replays": remark_replays,
            "build_output_line_count": len(out_lines),
            "sample_remarks": sample_remarks,
            "build_output_tail": build_output_tail,
            "metrics_source": metrics_source,
            "hit_rate_pct": hit_rate,
        },
        "bytes": {
            "cas_file_count": cas_stats["file_count"],
            "cas_apparent_bytes": cas_stats["apparent_bytes"],
            "cas_allocated_bytes": cas_stats["allocated_bytes"],
            "dd_allocated_bytes": dd_stats["allocated_bytes"],
            "archive_transfer_bytes": (
                pack_info.get("archive_bytes", 0)
                if mode == "cold"
                else (unpack_info.get("archive_bytes", 0) if mode == "warm" else 0)
            ),
        },
        "archive": {
            "pack": pack_info if pack_info else None,
            "unpack": unpack_info if mode == "warm" else None,
        },
    }

    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print("BENCH_RESULT_JSON_BEGIN")
    print(json.dumps(result, indent=2, sort_keys=True))
    print("BENCH_RESULT_JSON_END")
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="kos_ci_real_runner_bench.py")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_scope = sub.add_parser("scope")
    p_scope.add_argument("--fixture-root", required=True)
    p_scope.add_argument("--requested-j", type=int, default=None)
    p_scope.add_argument("--fixture-profile", choices=("small", "scaled"), default="small")
    p_scope.add_argument("--fixture-complexity", type=int, default=None)

    p_settle = sub.add_parser("settle-load")
    p_settle.add_argument("--target-ratio", type=float, default=0.90)
    p_settle.add_argument("--max-wait-s", type=float, default=120.0)
    p_settle.add_argument("--poll-interval-s", type=float, default=5.0)

    p_run = sub.add_parser("run")
    p_run.add_argument("--mode", choices=("baseline-nocas", "cold", "warm"), required=True)
    p_run.add_argument("--fixture-root", required=True)
    p_run.add_argument("--cas-root", required=True)
    p_run.add_argument("--derived-data-root", required=True)
    p_run.add_argument("--archive-dir", required=True)
    p_run.add_argument("--out-json", required=True)
    p_run.add_argument("--requested-j", type=int, default=None)
    p_run.add_argument("--expected-j", type=int, default=None)
    p_run.add_argument("--run-index", type=int, default=None)
    p_run.add_argument("--fixture-profile", choices=("small", "scaled"), default="small")
    p_run.add_argument("--fixture-complexity", type=int, default=None)
    p_run.add_argument("--max-archive-bytes", type=int, default=None)
    p_run.add_argument("--max-allocated-bytes", type=int, default=None)

    args = parser.parse_args(argv)
    if args.cmd == "scope":
        fix = generate_fixture_for_profile(
            Path(args.fixture_root),
            profile=args.fixture_profile,
            complexity=args.fixture_complexity,
        )
        info = compute_scope_hash(
            fix["fixture_sha256"],
            suggested_j=args.requested_j,
            fixture_profile=args.fixture_profile,
        )
        info["fixture_sha256"] = fix["fixture_sha256"]
        info["fixture_swift_file_count"] = fix.get("swift_file_count")
        info["fixture_module_count"] = fix.get("module_count")
        print(json.dumps(info, indent=2, sort_keys=True))
        return 0
    if args.cmd == "settle-load":
        info = settle_runner_load(
            target_ratio=args.target_ratio,
            max_wait_s=args.max_wait_s,
            poll_interval_s=args.poll_interval_s,
        )
        print(json.dumps(info, indent=2, sort_keys=True))
        return 0
    if args.cmd == "run":
        run_benchmark(
            mode=args.mode,
            fixture_root=Path(args.fixture_root),
            cas_root=Path(args.cas_root),
            derived_data_root=Path(args.derived_data_root),
            archive_dir=Path(args.archive_dir),
            out_json=Path(args.out_json),
            requested_j=args.requested_j,
            expected_j=args.expected_j,
            run_index=args.run_index,
            fixture_profile=args.fixture_profile,
            fixture_complexity=args.fixture_complexity,
            max_archive_bytes=args.max_archive_bytes,
            max_allocated_bytes=args.max_allocated_bytes,
        )
        return 0
    return 64


if __name__ == "__main__":
    sys.exit(main())
