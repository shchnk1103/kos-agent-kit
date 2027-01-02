#!/usr/bin/env python3
"""Deterministic scaled non-product SwiftPM fixture generator (KOS-154).

Generates 200 Swift files across 6 modules (5 library targets + 1 executable
target) with a diamond dependency DAG for sustained cross-VM CAS benchmarks.
"""

from __future__ import annotations

import hashlib
import shutil
from pathlib import Path
from typing import Any

SCALED_FIXTURE_VERSION = "kos-ci-fixture-154-scaled-v1"
DEFAULT_COMPLEXITY = 4

MODULE_DAG: dict[str, list[str]] = {
    "CoreSchema": [],
    "CodecEngine": ["CoreSchema"],
    "QueryPlanner": ["CoreSchema"],
    "RuleRuntime": ["CoreSchema", "CodecEngine", "QueryPlanner"],
    "AppFacade": ["CoreSchema", "CodecEngine", "QueryPlanner", "RuleRuntime"],
    "BenchCLI": ["CoreSchema", "CodecEngine", "QueryPlanner", "RuleRuntime", "AppFacade"],
}

MODULE_FILE_COUNTS: dict[str, int] = {
    "CoreSchema": 40,
    "CodecEngine": 40,
    "QueryPlanner": 40,
    "RuleRuntime": 40,
    "AppFacade": 39,
    "BenchCLI": 1,
}


def _render_core_schema(idx: int, complexity: int) -> str:
    parts = ["import Foundation"]
    for c in range(complexity):
        tag = f"{idx:02d}_{c}"
        parts.append(
            f"""public protocol SchemaNode_{tag}: Sendable, Hashable, Codable {{
    associatedtype Metric: Sendable & Hashable & Codable
    var id: Int {{ get }}
    var label: String {{ get }}
    var metric: Metric {{ get }}
    func digest() -> UInt64
}}
public enum SchemaPhase_{tag}: String, Sendable, Hashable, Codable, CaseIterable {{
    case queued, parsing, indexed, verified, archived, failed
    public var weight: Int {{
        switch self {{
        case .queued: return 1
        case .parsing: return 3
        case .indexed: return 7
        case .verified: return 13
        case .archived: return 19
        case .failed: return 0
        }}
    }}
    public func advance(by steps: Int) -> SchemaPhase_{tag} {{
        let all = Self.allCases
        guard let pos = all.firstIndex(of: self) else {{ return .queued }}
        return all[(pos + max(0, steps)) % all.count]
    }}
}}
public struct SchemaRecord_{tag}<M: Sendable & Hashable & Codable>: SchemaNode_{tag} {{
    public let id: Int
    public let label: String
    public let phase: SchemaPhase_{tag}
    public let metric: M
    public let scores: [Double]
    public let tags: [String: Int]
    public init(id: Int, label: String, phase: SchemaPhase_{tag} = .queued, metric: M, scores: [Double] = [1.0, 2.5, 4.0], tags: [String: Int] = ["k": {idx + c}]) {{
        self.id = id; self.label = label; self.phase = phase; self.metric = metric; self.scores = scores; self.tags = tags
    }}
    public func digest() -> UInt64 {{
        var acc: UInt64 = UInt64(bitPattern: Int64(id)) &* 1099511628211
        acc ^= UInt64(phase.weight &* 97 + label.utf8.count)
        for s in scores {{ acc = (acc &* 31) ^ s.bitPattern }}
        for (k, v) in tags.sorted(by: {{ $0.key < $1.key }}) {{ acc = (acc &* 131) ^ UInt64(bitPattern: Int64(v + k.utf8.count)) }}
        return acc
    }}
    public func scaled(factor: Double, steps: Int) -> SchemaRecord_{tag}<M> {{
        let nextScores = scores.enumerated().map {{ Double($0.offset + 1) * factor + $0.element }}
        let nextTags = tags.mapValues {{ $0 + steps + phase.weight }}
        return SchemaRecord_{tag}(id: id + 1, label: label + "_" + phase.rawValue, phase: phase.advance(by: steps), metric: metric, scores: nextScores, tags: nextTags)
    }}
}}"""
        )
    return "\n\n".join(parts) + "\n"


def _render_codec_engine(idx: int, complexity: int) -> str:
    parts = ["import Foundation\nimport CoreSchema"]
    for c in range(complexity):
        tag = f"{idx:02d}_{c}"
        parts.append(
            f"""public struct CodecFrame_{tag}: Sendable, Hashable, Codable {{
    public let version: Int
    public let checksum: UInt64
    public let payload: [UInt8]
    public let metadata: [String: String]
    public init(version: Int, checksum: UInt64, payload: [UInt8], metadata: [String: String]) {{
        self.version = version; self.checksum = checksum; self.payload = payload; self.metadata = metadata
    }}
}}
public struct CodecEngine_{tag}: Sendable {{
    public let salt: UInt64
    public init(salt: UInt64 = {idx * 17 + c + 3}) {{ self.salt = salt }}
    public func encode<M: Sendable & Hashable & Codable>(records: [SchemaRecord_{tag}<M>]) -> [CodecFrame_{tag}] {{
        let encoder = JSONEncoder()
        encoder.outputFormatting = [.sortedKeys]
        return records.enumerated().map {{ offset, rec in
            let transformed = rec.scaled(factor: Double(offset + 1) * 0.5, steps: offset % 5)
            let data = (try? encoder.encode(transformed)) ?? Data()
            let bytes = Array(data.prefix(64))
            let digest = transformed.digest() ^ salt ^ UInt64(bytes.count)
            return CodecFrame_{tag}(version: {c + 1}, checksum: digest, payload: bytes, metadata: ["phase": transformed.phase.rawValue, "idx": String(offset)])
        }}
    }}
    public func foldChecksums(_ frames: [CodecFrame_{tag}]) -> UInt64 {{
        frames.reduce(salt) {{ acc, frame in
            let byteSum = frame.payload.reduce(UInt64(0)) {{ $0 &+ UInt64($1) }}
            return (acc &* 6364136223846793005) ^ frame.checksum ^ byteSum
        }}
    }}
}}"""
        )
    return "\n\n".join(parts) + "\n"


def _render_query_planner(idx: int, complexity: int) -> str:
    parts = ["import Foundation\nimport CoreSchema"]
    for c in range(complexity):
        tag = f"{idx:02d}_{c}"
        parts.append(
            f"""public indirect enum QueryPredicate_{tag}: Sendable, Hashable, Codable {{
    case minId(Int)
    case phaseIn([SchemaPhase_{tag}])
    case labelPrefix(String)
    case all([QueryPredicate_{tag}])
    case any([QueryPredicate_{tag}])
    case not(QueryPredicate_{tag})
    public func matches<M: Sendable & Hashable & Codable>(_ rec: SchemaRecord_{tag}<M>) -> Bool {{
        switch self {{
        case .minId(let n): return rec.id >= n
        case .phaseIn(let list): return list.contains(rec.phase)
        case .labelPrefix(let pfx): return rec.label.hasPrefix(pfx)
        case .all(let subs): return subs.allSatisfy {{ $0.matches(rec) }}
        case .any(let subs): return subs.contains {{ $0.matches(rec) }}
        case .not(let inner): return !inner.matches(rec)
        }}
    }}
}}
public struct QueryPlanner_{tag}: Sendable {{
    public let threshold: Double
    public init(threshold: Double = Double({idx + c + 1}) * 0.75) {{ self.threshold = threshold }}
    public func execute<M: Sendable & Hashable & Codable>(records: [SchemaRecord_{tag}<M>], predicate: QueryPredicate_{tag}) -> (matched: [SchemaRecord_{tag}<M>], scoreSum: Double) {{
        let filtered = records.filter {{ predicate.matches($0) }}
        let sorted = filtered.sorted {{ $0.digest() < $1.digest() }}
        let total = sorted.reduce(0.0) {{ acc, rec in
            let local = rec.scores.filter {{ $0 >= threshold * 0.1 }}.reduce(0.0, +)
            return acc + local + Double(rec.phase.weight)
        }}
        return (sorted, total)
    }}
}}"""
        )
    return "\n\n".join(parts) + "\n"


def _render_rule_runtime(idx: int, complexity: int) -> str:
    parts = ["import Foundation\nimport CoreSchema\nimport CodecEngine\nimport QueryPlanner"]
    for c in range(complexity):
        tag = f"{idx:02d}_{c}"
        parts.append(
            f"""public enum RuleOutcome_{tag}: Sendable, Hashable, Codable {{
    case allow(score: Double, digest: UInt64)
    case throttle(delayMs: Int, digest: UInt64)
    case reject(reason: String)
    public var numericCode: Int {{
        switch self {{
        case .allow: return 200
        case .throttle(let ms, _): return 429 + (ms % 10)
        case .reject: return 403
        }}
    }}
}}
public struct RuleRuntime_{tag}: Sendable {{
    public let codec: CodecEngine_{tag}
    public let planner: QueryPlanner_{tag}
    public init() {{ self.codec = CodecEngine_{tag}(); self.planner = QueryPlanner_{tag}() }}
    public func evaluate(seed: Int) -> [RuleOutcome_{tag}] {{
        let records = (0..<6).map {{ offset in
            SchemaRecord_{tag}<Int>(id: seed + offset, label: "item_" + String(seed) + "_" + String(offset), phase: SchemaPhase_{tag}.allCases[(seed + offset) % SchemaPhase_{tag}.allCases.count], metric: offset * 3 + seed, scores: [Double(offset + 1), Double(seed % 7) + 0.5, 3.25], tags: ["m": offset, "s": seed])
        }}
        let pred = QueryPredicate_{tag}.all([.minId(seed), .any([.phaseIn([.queued, .parsing, .indexed, .verified]), .labelPrefix("item_")])])
        let plan = planner.execute(records: records, predicate: pred)
        let frames = codec.encode(records: plan.matched)
        let folded = codec.foldChecksums(frames)
        return frames.enumerated().map {{ idx, frame in
            switch idx % 3 {{
            case 0: return .allow(score: plan.scoreSum + Double(frame.payload.count), digest: folded ^ frame.checksum)
            case 1: return .throttle(delayMs: (idx + seed) % 50, digest: frame.checksum)
            default: return .reject(reason: frame.metadata["phase"] ?? "unknown")
            }}
        }}
    }}
}}"""
        )
    return "\n\n".join(parts) + "\n"


def _render_app_facade(idx: int, complexity: int) -> str:
    parts = ["import Foundation\nimport CoreSchema\nimport CodecEngine\nimport QueryPlanner\nimport RuleRuntime"]
    for c in range(complexity):
        tag = f"{idx:02d}_{c}"
        parts.append(
            f"""public struct FacadeSummary_{tag}: Sendable, Hashable, Codable {{
    public let accepted: Int
    public let throttled: Int
    public let rejected: Int
    public let fingerprint: UInt64
}}
public struct AppFacade_{tag}: Sendable {{
    private let runtime = RuleRuntime_{tag}()
    public init() {{}}
    public func runBatch(baseSeed: Int, rounds: Int = 3) -> FacadeSummary_{tag} {{
        var accepted = 0; var throttled = 0; var rejected = 0
        var fp: UInt64 = UInt64(bitPattern: Int64(baseSeed))
        for r in 0..<rounds {{
            for outcome in runtime.evaluate(seed: baseSeed + r * 5) {{
                switch outcome {{
                case .allow(let score, let digest): accepted += 1; fp = (fp &* 31) ^ digest ^ score.bitPattern
                case .throttle(let delay, let digest): throttled += 1; fp = (fp &* 17) ^ digest ^ UInt64(delay)
                case .reject(let reason): rejected += 1; fp = (fp &* 13) ^ UInt64(reason.utf8.count)
                }}
            }}
        }}
        return FacadeSummary_{tag}(accepted: accepted, throttled: throttled, rejected: rejected, fingerprint: fp)
    }}
}}"""
        )
    return "\n\n".join(parts) + "\n"


def generate_scaled_fixture(root: Path, *, complexity: int = DEFAULT_COMPLEXITY) -> dict[str, Any]:
    """Generate a deterministic 6-module, 200-Swift-file SwiftPM package."""
    if complexity < 1:
        raise ValueError(f"complexity must be >= 1, got {complexity}")
    if root.exists():
        shutil.rmtree(root)
    root.mkdir(parents=True, exist_ok=True)

    package_swift = """// swift-tools-version: 5.9
import PackageDescription

let package = Package(
    name: "KosCasScaledFixture",
    targets: [
        .target(name: "CoreSchema"),
        .target(name: "CodecEngine", dependencies: ["CoreSchema"]),
        .target(name: "QueryPlanner", dependencies: ["CoreSchema"]),
        .target(name: "RuleRuntime", dependencies: ["CoreSchema", "CodecEngine", "QueryPlanner"]),
        .target(name: "AppFacade", dependencies: ["CoreSchema", "CodecEngine", "QueryPlanner", "RuleRuntime"]),
        .executableTarget(
            name: "BenchCLI",
            dependencies: ["CoreSchema", "CodecEngine", "QueryPlanner", "RuleRuntime", "AppFacade"]
        ),
    ]
)
"""
    (root / "Package.swift").write_text(package_swift, encoding="utf-8")

    renderers = {
        "CoreSchema": _render_core_schema,
        "CodecEngine": _render_codec_engine,
        "QueryPlanner": _render_query_planner,
        "RuleRuntime": _render_rule_runtime,
        "AppFacade": _render_app_facade,
    }
    for mod, fn in renderers.items():
        mod_dir = root / "Sources" / mod
        mod_dir.mkdir(parents=True, exist_ok=True)
        for i in range(MODULE_FILE_COUNTS[mod]):
            (mod_dir / f"{mod}{i:02d}.swift").write_text(fn(i, complexity), encoding="utf-8")

    cli_dir = root / "Sources" / "BenchCLI"
    cli_dir.mkdir(parents=True, exist_ok=True)
    cli_lines = ["import AppFacade", "import RuleRuntime", "", "@main", "struct BenchCLI {", "    static func main() {", "        var fp: UInt64 = 0"]
    for i in range(MODULE_FILE_COUNTS["AppFacade"]):
        cli_lines.append(f"        fp ^= AppFacade_{i:02d}_0().runBatch(baseSeed: {i + 1}).fingerprint")
    cli_lines.append("        fp ^= UInt64(RuleRuntime_39_0().evaluate(seed: 42).count)")
    cli_lines.append('        print("scaled_fixture_ok:" + String(fp))')
    cli_lines.append("    }")
    cli_lines.append("}")
    (cli_dir / "BenchCLI.swift").write_text("\n".join(cli_lines) + "\n", encoding="utf-8")

    h = hashlib.sha256()
    h.update(f"{SCALED_FIXTURE_VERSION}:complexity={complexity}".encode("utf-8"))
    file_count = 0
    swift_file_count = 0
    for p in sorted(root.rglob("*")):
        if p.is_file():
            rel = p.relative_to(root).as_posix()
            h.update(rel.encode("utf-8"))
            h.update(p.read_bytes())
            file_count += 1
            if p.suffix == ".swift" and rel.startswith("Sources/"):
                swift_file_count += 1

    return {
        "fixture_root": str(root),
        "fixture_profile": "scaled",
        "fixture_version": SCALED_FIXTURE_VERSION,
        "complexity": complexity,
        "module_count": len(MODULE_DAG),
        "modules": MODULE_DAG,
        "module_file_counts": MODULE_FILE_COUNTS,
        "swift_file_count": swift_file_count,
        "file_count": file_count,
        "fixture_sha256": h.hexdigest(),
    }
