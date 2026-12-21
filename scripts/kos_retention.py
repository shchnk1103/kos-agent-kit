#!/usr/bin/env python3
"""kos-retention: read-only retention planner for policy r3 (plan / dry-run only).

Policy under test: ``KOS-KIT-RETENTION-FIX-REWORK-007/scratch/policy-r3.md`` (r3), applied
through the dry-run design of ``KOS-KIT-CLEANUP-DRYRUN-009`` (stage 0 preflight gate, tiered
scan, immutable hash cache, reference index, resumable output).

Modes:

* ``plan --root <root> [--out <plan.json>]``  read-only walk; emits one row per decision file,
  the task-level disposition in policy gate order (C1.2 state, C1.3 worktrees, C3 receipts,
  C4 snapshots, then C2/C5 eligibility), global blockers, deferred build trees and the
  resource-gate decision. Never writes outside ``--out``; ``--out`` is published atomically
  and never overwrites an existing file.
* ``verify-plan --plan <plan.json> --root <root>``  read-only re-check: the plan must still
  describe the live tree (same paths, sizes, mtimes and hashes for hashed rows) and the plan
  file itself must still match its own ``plan_hash``. Any drift → exit 2, no output written.
* ``explain --path <path> --root <root>``  read-only explanation of one path inside one task.
* ``apply`` / ``rollback``  refused by design. Policy r3 never authorizes mutation from this
  tool, so both always answer ``APPLY_NOT_AUTHORIZED`` / ``ROLLBACK_NOT_AUTHORIZED`` (exit 2).

Preflight gate (design 009 §3.1): ``status=noop`` and exit 2 when available bytes are below
``max(--min-free-bytes, 4 x projected_output)`` (projected output = 1.2 KiB per task row +
220 B per file row, capped at 64 MiB), when available bytes fell more than
``--max-avail-drop-pct`` percent since run start, or when ``load1`` exceeds
``--load-limit x cpu_count``. The gate decision and its thresholds are recorded in the plan.

Tiered scan (design 009 §3.3): T0 metadata only (lstat; no content read) for every task entry;
T1 SHA-256 only for decision bytes (``reports/**``, ``CURRENT.json``, ``inputs.sha256``,
``scratch/sha256-manifest.txt``, the ``report_path`` target); T2 never traversed
(``instructions/snapshot/**`` under C4, and build-output trees recorded once as
``DEFERRED_PREFLIGHT_SCOPE``). Hash cache keys are the live identity tuple
``(st_dev, st_ino, st_size, st_mtime_ns, st_ctime_ns)`` — a hit never trusts an earlier digest
across a touched, rewritten or reused inode.

Exit codes: 0 plan complete without blockers; 2 blocked / noop / refused / drift / unreadable
input; 64 usage. Output is deterministic JSON (sorted keys): two runs on an unchanged root
differ only in ``generated_at``, ``scan.elapsed_ms`` and the live probe fields.

Standard library only; Python >= 3.9 (kit runs 3.12 in CI and 3.9 on the macOS host).
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path, PurePosixPath
from typing import Any, Iterable, Iterator, Mapping

sys.dont_write_bytecode = True

sys.path.insert(0, str(Path(__file__).resolve().parent))

import kos_path_safety as kps  # noqa: E402
import kos_retention_wiring as krw  # noqa: E402

SCHEMA = "kos-retention-plan-v1"
POLICY_VERSION = "r3"

TERMINAL_STATES = ("COMPLETED", "DONE")
NON_TERMINAL_STATES = (
    "READY_TO_DISPATCH",
    "CLAIMED",
    "IN_PROGRESS",
    "AWAITING_REVIEW",
    "UPGRADED_TO_PM",
)

DEFAULT_MAX_BATCH = 100
DEFAULT_WORKERS = 2
DEFAULT_MIN_FREE_BYTES = 2 * 1024**3
DEFAULT_LOAD_LIMIT_PER_CPU = 1.0
DEFAULT_MAX_AVAIL_DROP_PCT = 10.0
DEFAULT_MAX_AGE_HOURS = 48.0
DEFAULT_GATE_TIER = "plan"
DEFAULT_SAMPLE_INTERVAL_SECONDS = 30.0
DISK_HEADROOM_CAUTION_PCT = 97.0
PROJECTED_ROW_BYTES = 1229  # 1.2 KiB per task row (design 009 §3.1)
PROJECTED_FILE_BYTES = 220  # 220 B per file row
PROJECTED_CAP_BYTES = 64 * 1024**2

# Adaptive per-core resource gates (KOS-KIT-ADAPTIVE-GATE-028 §3).
GATE_TIERS: dict[str, dict[str, Any]] = {
    "preflight": {
        "code": "T1",
        "admit_load1_ratio": 1.50,
        "stop_load1_ratio": 2.00,
        "admit_load5_ratio": 1.25,
        "consecutive_samples": 1,
        "min_free_bytes": 1 * 1024**3,
        "max_avail_drop_pct": 15.0,
        "absolute_stop_free_bytes": 0,
        "requires_human_auth": False,
    },
    "plan": {
        "code": "T2",
        "admit_load1_ratio": 1.00,
        "stop_load1_ratio": 1.25,
        "admit_load5_ratio": 1.00,
        "consecutive_samples": 2,
        "min_free_bytes": 2 * 1024**3,
        "max_avail_drop_pct": 10.0,
        "absolute_stop_free_bytes": 0,
        "requires_human_auth": False,
    },
    "verify": {
        "code": "T3",
        "admit_load1_ratio": 0.875,
        "stop_load1_ratio": 1.00,
        "admit_load5_ratio": 0.90,
        "consecutive_samples": 2,
        "min_free_bytes": 4 * 1024**3,
        "max_avail_drop_pct": 8.0,
        "absolute_stop_free_bytes": 0,
        "requires_human_auth": False,
    },
    "mutate": {
        "code": "T4",
        "admit_load1_ratio": 0.75,
        "stop_load1_ratio": 0.90,
        "admit_load5_ratio": 0.75,
        "consecutive_samples": 3,
        "min_free_bytes": 8 * 1024**3,
        "max_avail_drop_pct": 5.0,
        "absolute_stop_free_bytes": 4 * 1024**3,
        "requires_human_auth": True,
    },
}

# Bounded multicore scheduler work-class profiles (KOS-KIT-RESOURCE-SCHEDULER-037).
# Metadata scans are allowed under lighter gates; hash and mutation work stay stricter.
DEFAULT_WORK_CLASS = "metadata"
DEFAULT_MAX_PAUSES = 0
DEFAULT_PAUSE_SECONDS = 0.0
DEFAULT_BATCH_PAUSE_SECONDS = 0.0
LOAD_TREND_FLAT_EPSILON = 0.01

WORK_CLASS_GATES: dict[str, dict[str, Any]] = {
    "metadata": {
        "admit_load1_ratio": 1.50,
        "stop_load1_ratio": 2.00,
        "admit_load5_ratio": 1.25,
        "min_cpu_idle_pct": 15.0,
        "require_cpu_idle": False,
        "max_load1_ratio_delta": 0.25,
        "max_active_tasks": 4,
        "min_free_bytes": 1 * 1024**3,
        "max_avail_drop_pct": 10.0,
        "absolute_stop_free_bytes": 0,
        "requires_human_auth": False,
    },
    "hash": {
        "admit_load1_ratio": 0.875,
        "stop_load1_ratio": 1.00,
        "admit_load5_ratio": 0.90,
        "min_cpu_idle_pct": 30.0,
        "require_cpu_idle": True,
        "max_load1_ratio_delta": 0.10,
        "max_active_tasks": 2,
        "min_free_bytes": 4 * 1024**3,
        "max_avail_drop_pct": 8.0,
        "absolute_stop_free_bytes": 1 * 1024**3,
        "requires_human_auth": False,
    },
    "mutate": {
        "admit_load1_ratio": 0.75,
        "stop_load1_ratio": 0.90,
        "admit_load5_ratio": 0.75,
        "min_cpu_idle_pct": 40.0,
        "require_cpu_idle": True,
        "max_load1_ratio_delta": 0.05,
        "max_active_tasks": 1,
        "min_free_bytes": 8 * 1024**3,
        "max_avail_drop_pct": 5.0,
        "absolute_stop_free_bytes": 4 * 1024**3,
        "requires_human_auth": True,
    },
}

# Explicit shasum list? No: a manifest keeps its own path (root-relative from the task).
DECISION_FILE_NAMES = ("CURRENT.json", "inputs.sha256")
DECISION_MANIFEST = "sha256-manifest.txt"

DEFERRED_DIR_NAMES = (
    ".build",
    "build",
    "Build",
    "Products",
    "worktree",
    "worktrees",
    "node_modules",
    "__pycache__",
    ".git",
)
DEFERRED_DIR_PREFIXES = ("DerivedData",)
DEFERRED_SUFFIXES = (".app", ".dSYM", ".xcarchive")

NESTED_SNAPSHOT_NAME = "snapshot"
REPORTS_DIR = "reports"
INSTRUCTIONS_DIR = "instructions"
SCRATCH_DIR = "scratch"

# Surface enumeration guards: a task directory is recognised by one of these children.
TASK_MARKERS = (INSTRUCTIONS_DIR, REPORTS_DIR)

EXIT_OK = 0
EXIT_BLOCKED = 2
EXIT_USAGE = 64


class UsageError(Exception):
    """Command line or option problem (exit 64)."""


class InputError(Exception):
    """An input that must fail closed: unreadable or malformed (exit 2)."""


class StopBlocked(Exception):
    """A global blocker that stops the plan (exit 2)."""

    def __init__(self, code: str, detail: str, **fields: Any) -> None:
        super().__init__(detail)
        self.code = code
        self.detail = detail
        self.fields = fields


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def canonical_json(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def iso_now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%S%z", time.localtime())


def read_json(path: str) -> Any:
    try:
        with open(path, "rb") as handle:
            raw = handle.read()
    except OSError as exc:
        raise InputError(f"cannot read {path}: {exc}") from exc
    try:
        return json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise InputError(f"malformed JSON in {path}: {exc}") from exc


def read_text_limited(path: str, limit: int) -> str:
    """Read at most ``limit`` bytes of text, always closing the handle."""
    with open(path, "rb") as handle:
        return handle.read(limit).decode("utf-8", "replace")


def rel_posix(path: str, root: str) -> str:
    return PurePosixPath(os.path.relpath(path, root)).as_posix()


def is_deferred_dir(name: str) -> bool:
    return name in DEFERRED_DIR_NAMES or name.startswith(DEFERRED_DIR_PREFIXES)


def is_under(rel: str, base: str) -> bool:
    """True when ``rel`` is ``base`` itself or lives under ``base``."""
    return rel == base or rel.startswith(base + "/")


def tree_stats(path: str, max_entries: int = 100_000) -> dict[str, Any]:
    """Depth-first size/file estimate for a deferred tree (metadata only, bounded)."""
    files = 0
    total = 0
    truncated = False
    stack = [path]
    while stack:
        current = stack.pop()
        try:
            entries = os.scandir(current)
        except OSError:
            continue
        with entries:
            for entry in entries:
                try:
                    stat = entry.stat(follow_symlinks=False)
                except OSError:
                    continue
                if entry.is_dir(follow_symlinks=False):
                    stack.append(entry.path)
                else:
                    files += 1
                    total += stat.st_size
                    if files >= max_entries:
                        truncated = True
                        return {"files": files, "bytes": total, "size_partial": truncated}
    return {"files": files, "bytes": total, "size_partial": truncated}


def tree_summary(path: str, measure: bool) -> dict[str, Any]:
    """Payload-tree summary; ``measure=False`` keeps the fast scan and reports no size.

    The default plan never walks payload trees (scratch payloads, worktrees, build outputs):
    on the live workspace they are ~1.7 M files, which costs ~64 s of pure metadata I/O and
    buys nothing for a disposition that C5 gate 5 blocks anyway. ``--payload-stats size``
    opts into the full measurement.
    """
    if not measure:
        return {"files": None, "bytes": None, "size_partial": None, "measured": False}
    stats = tree_stats(path)
    return {**stats, "measured": True}


class HashCache:
    """Identity-keyed SHA-256 cache (design 009 §3.4).

    A cache entry is only reused when every identity field matches exactly, so a touched,
    rewritten or re-inode'd file is always re-hashed. Optionally persisted as JSONL when the
    caller names ``--cache``.
    """

    def __init__(self, path: str | None) -> None:
        self.path = path
        self.entries: dict[tuple[int, int, int, int, int], str] = {}
        self.hits = 0
        self.misses = 0
        self._dirty = 0
        self._lock = threading.Lock()
        if path and os.path.isfile(path):
            try:
                with open(path, "r", encoding="utf-8") as handle:
                    for line in handle:
                        line = line.strip()
                        if not line:
                            continue
                        try:
                            record = json.loads(line)
                        except json.JSONDecodeError:
                            raise InputError(f"malformed hash cache line in {path}")
                        key = record.get("key")
                        digest = record.get("sha256")
                        if (
                            isinstance(key, list)
                            and len(key) == 5
                            and all(isinstance(part, int) for part in key)
                            and isinstance(digest, str)
                            and kps.sha256_hex_is_valid(digest)
                        ):
                            self.entries[tuple(key)] = digest
            except OSError as exc:
                raise InputError(f"cannot read hash cache {path}: {exc}") from exc

    def key(self, stat: os.stat_result) -> tuple[int, int, int, int, int]:
        return (
            int(stat.st_dev),
            int(stat.st_ino),
            int(stat.st_size),
            int(stat.st_mtime_ns),
            int(stat.st_ctime_ns),
        )

    def digest(self, path: str, stat: os.stat_result) -> str:
        key = self.key(stat)
        with self._lock:
            cached = self.entries.get(key)
            if cached is not None:
                self.hits += 1
                return cached
            self.misses += 1
        digest = sha256_file(path)
        with self._lock:
            self.entries[key] = digest
            self._dirty += 1
            if self.path is not None and self._dirty >= 500:
                self.flush()
        return digest

    def flush(self) -> None:
        if self.path is None or self._dirty == 0:
            return
        with open(self.path, "a", encoding="utf-8") as handle:
            for key, digest in sorted(self.entries.items()):
                handle.write(canonical_json({"key": list(key), "sha256": digest}) + "\n")
            handle.flush()
            os.fsync(handle.fileno())
        self._dirty = 0


class WorktreeMap:
    """C1.3 worktree capture and basename -> task mapping.

    When path_classes is given (KOS-KIT-RETENTION-RULE-WIRE-053), mapping instead uses the
    reviewed REPO_ROOT / TASK_LOCAL / OWNERSHIP_REGISTRY / UNKNOWN_BLOCKED helper and the
    legacy basename heuristic is not consulted.
    """

    def __init__(
        self, git_dirs: Iterable[str], path_classes: Mapping[str, Any] | None = None
    ) -> None:
        self.entries: list[dict[str, Any]] = []
        self.blockers: list[dict[str, Any]] = []
        self._git_dirs = list(git_dirs)
        self._path_classes = dict(path_classes) if path_classes else None
        self.path_class_summary: dict[str, Any] = {"enabled": False}

    def capture(self) -> None:
        for git_dir in self._git_dirs:
            self.entries.extend(self._list(git_dir))

    def _list(self, git_dir: str) -> list[dict[str, Any]]:
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        env.update({"GIT_CONFIG_NOSYSTEM": "1", "GIT_TERMINAL_PROMPT": "0"})
        command = [
            "git",
            "--no-optional-locks",
            "-c",
            "gc.auto=0",
            "-C",
            git_dir,
            "worktree",
            "list",
            "--porcelain",
        ]
        try:
            result = subprocess.run(
                command, capture_output=True, text=True, env=env, timeout=60
            )
        except (OSError, subprocess.SubprocessError) as exc:
            raise StopBlocked(
                "UNRESOLVED_WORKTREE",
                f"git worktree list failed for {git_dir}: {exc}",
                source=git_dir,
            ) from exc
        if result.returncode != 0:
            raise StopBlocked(
                "UNRESOLVED_WORKTREE",
                f"git worktree list refused for {git_dir}: {result.stderr.strip()}",
                source=git_dir,
            )
        entries: list[dict[str, Any]] = []
        current: dict[str, Any] = {}
        for line in result.stdout.splitlines() + [""]:
            if not line.strip():
                if current:
                    entries.append(current)
                    current = {}
                continue
            key, _, value = line.partition(" ")
            if key == "worktree":
                current = {"path": value, "git_dir": git_dir}
            else:
                current.setdefault(key, value or True)
        return entries

    def map_to_tasks(self, task_ids: list[str]) -> None:
        """Classify each worktree and add UNRESOLVED_WORKTREE blockers (C1.3 step 2)."""
        if self._path_classes is not None:
            try:
                self.path_class_summary = krw.apply_path_classes(
                    self.entries,
                    self.blockers,
                    repo_root=self._path_classes["repo_root"],
                    task_root=self._path_classes["task_root"],
                    known_tasks=task_ids,
                    ownership_registry=self._path_classes.get("ownership_registry"),
                    base_ref=self._path_classes.get("base_ref"),
                    base_ref_commit=self._path_classes.get("base_ref_commit"),
                )
            except krw.BaseRefError as exc:
                # Fail closed before classification: no worktree is treated as merged.
                raise UsageError(str(exc)) from exc
            return
        folded = {task.casefold(): task for task in task_ids}
        for entry in self.entries:
            path = entry["path"]
            base = os.path.basename(path.rstrip("/")) or path
            candidates = [
                folded[name]
                for name in folded
                if base.casefold() == name or base.casefold().startswith(name + "-")
            ]
            entry["basename"] = base
            if not candidates:
                entry["mapping"] = "unresolved"
                self.blockers.append(
                    {
                        "code": "UNRESOLVED_WORKTREE",
                        "task": None,
                        "path": path,
                        "detail": f"no task directory matches basename {base!r}",
                        "source": entry["git_dir"],
                    }
                )
                continue
            longest = max(len(task) for task in candidates)
            best = [task for task in candidates if len(task) == longest]
            if len(best) > 1:
                entry["mapping"] = "ambiguous"
                self.blockers.append(
                    {
                        "code": "UNRESOLVED_WORKTREE",
                        "task": None,
                        "path": path,
                        "detail": f"ambiguous basename {base!r} -> {sorted(best)}",
                        "source": entry["git_dir"],
                    }
                )
                continue
            entry["mapping"] = best[0]


def load_receipts(path: str) -> dict[str, dict[str, Any]]:
    if not os.path.exists(path):
        raise StopBlocked("UNKNOWN_REFERENCE", f"receipt ledger missing: {path}")
    payload = read_json(path)
    if not isinstance(payload, dict) or not isinstance(payload.get("acked"), dict):
        raise StopBlocked("UNKNOWN_REFERENCE", f"receipt ledger malformed: {path}")
    acked: dict[str, dict[str, Any]] = {}
    for key, value in payload["acked"].items():
        if not isinstance(key, str) or not isinstance(value, dict):
            raise StopBlocked("UNKNOWN_REFERENCE", f"receipt ledger entry malformed: {path}")
        digest = value.get("sha256")
        if not isinstance(digest, str) or not kps.sha256_hex_is_valid(digest):
            raise StopBlocked("UNKNOWN_REFERENCE", f"receipt ledger hash invalid: {path}")
        acked[key] = value
    return acked


def scan_task(
    root: str,
    task_dir: str,
    cache: HashCache,
    max_entries: int,
    payload_stats: bool,
) -> dict[str, Any]:
    """Tiered scan of one task directory (design 009 §3.3).

    Decision files (``reports/**``, ``CURRENT.json``, ``inputs.sha256``,
    ``scratch/sha256-manifest.txt``) get one row each. Payload trees that can never change a
    disposition (``scratch/`` and ``instructions/`` outside the decision files) are aggregated
    per top-level entry instead of per file: 1.36 M workspace files must not become 1.36 M plan
    rows. Build-output trees are deferred (T2) and never walked.
    """
    scan: dict[str, Any] = {
        "task": os.path.basename(task_dir),
        "path": task_dir,
        "files": [],
        "trees": [],
        "deferred": [],
        "snapshot_present": False,
        "size_bytes": 0,
        "errors": [],
    }
    stack = [task_dir]
    seen = 0
    while stack:
        current = stack.pop()
        try:
            entries = os.scandir(current)
        except OSError as exc:
            scan["errors"].append(f"unreadable directory {current}: {exc}")
            continue
        with entries:
            for entry in entries:
                seen += 1
                if seen > max_entries:
                    scan["errors"].append(
                        f"scan of {task_dir} stopped at --max-entries {max_entries}"
                    )
                    return scan
                rel = rel_posix(entry.path, task_dir)
                try:
                    stat = entry.stat(follow_symlinks=False)
                except OSError as exc:
                    scan["errors"].append(f"unreadable entry {entry.path}: {exc}")
                    continue
                if entry.is_symlink():
                    # Never follow a symlink; record it, never hash through it.
                    scan["files"].append(
                        {
                            "rel": rel,
                            "type": "symlink",
                            "size": stat.st_size,
                            "mtime_ns": stat.st_mtime_ns,
                            "sha256": None,
                        }
                    )
                    continue
                if entry.is_dir(follow_symlinks=False):
                    parts = rel.split("/")
                    stats: dict[str, Any] | None = None
                    category: str | None = None
                    if NESTED_SNAPSHOT_NAME in parts:
                        # C4: every nested snapshot tree is frozen evidence, never traversed.
                        scan["snapshot_present"] = True
                        if parts[-1] == NESTED_SNAPSHOT_NAME:
                            stats = tree_summary(entry.path, payload_stats)
                            category = "NESTED_SNAPSHOT_C4"
                    elif is_deferred_dir(parts[-1]):
                        # T2: build outputs and registered worktrees are outside the plan scope.
                        stats = tree_summary(entry.path, payload_stats)
                        category = "DEFERRED_PREFLIGHT_SCOPE"
                    elif parts[0] == SCRATCH_DIR:
                        # Payload scratch aggregates per top-level entry; never walked file by
                        # file (a 1.36 M-file workspace must not become 1.36 M plan rows).
                        stats = tree_summary(entry.path, payload_stats)
                        scan["trees"].append(
                            {
                                "rel": rel,
                                "files": stats["files"],
                                "bytes": stats["bytes"],
                                "size_partial": stats["size_partial"],
                                "measured": stats["measured"],
                            }
                        )
                        scan["size_bytes"] += stats["bytes"] or 0
                        # Depth-1 build trees are still named once as deferred scope so the
                        # cleanup preflight can see them.
                        try:
                            with os.scandir(entry.path) as children:
                                for child in children:
                                    if child.is_dir(
                                        follow_symlinks=False
                                    ) and is_deferred_dir(child.name):
                                        child_stats = tree_summary(child.path, payload_stats)
                                        scan["deferred"].append(
                                            {
                                                "rel": rel_posix(child.path, task_dir),
                                                "category": "DEFERRED_PREFLIGHT_SCOPE",
                                                "files": child_stats["files"],
                                                "bytes": child_stats["bytes"],
                                                "size_partial": child_stats["size_partial"],
                                                "measured": child_stats["measured"],
                                            }
                                        )
                        except OSError:
                            pass
                        continue
                    if stats is not None:
                        scan["deferred"].append(
                            {
                                "rel": rel,
                                "category": category,
                                "files": stats["files"],
                                "bytes": stats["bytes"],
                                "size_partial": stats["size_partial"],
                                "measured": stats["measured"],
                            }
                        )
                        continue
                    stack.append(entry.path)
                    continue
                sha = None
                if _decision_bytes(rel):
                    try:
                        sha = cache.digest(entry.path, stat)
                    except OSError as exc:
                        scan["errors"].append(f"unreadable file {entry.path}: {exc}")
                if sha is not None:
                    scan["files"].append(
                        {
                            "rel": rel,
                            "type": "file",
                            "size": stat.st_size,
                            "mtime_ns": stat.st_mtime_ns,
                            "dev": int(stat.st_dev),
                            "ino": int(stat.st_ino),
                            "sha256": sha,
                        }
                    )
                else:
                    # A non-decision file outside scratch/instructions (e.g. block.txt) is
                    # recorded once without a digest.
                    scan["files"].append(
                        {
                            "rel": rel,
                            "type": "file",
                            "size": stat.st_size,
                            "mtime_ns": stat.st_mtime_ns,
                            "sha256": None,
                        }
                    )
                scan["size_bytes"] += stat.st_size
    return scan


def _decision_bytes(rel: str) -> bool:
    """T1 hashing policy: only bytes that can change a disposition."""
    if rel in DECISION_FILE_NAMES:
        return True
    if rel.startswith(f"{REPORTS_DIR}/"):
        return True
    if rel == f"{SCRATCH_DIR}/{DECISION_MANIFEST}":
        return True
    return False


def read_current(task_dir: str) -> dict[str, Any]:
    """C1.2 step 1: missing/unreadable/malformed CURRENT.json is fail-closed."""
    path = os.path.join(task_dir, "CURRENT.json")
    if not os.path.exists(path):
        return {"state_status": "unknown", "reason": "LEGACY_UNKNOWN_STATE", "state": None}
    try:
        payload = read_json(path)
    except InputError:
        return {"state_status": "unknown", "reason": "UNKNOWN_TASK_STATE", "state": None}
    if not isinstance(payload, dict) or not isinstance(payload.get("state"), str):
        return {"state_status": "unknown", "reason": "UNKNOWN_TASK_STATE", "state": None}
    return {"state_status": "known", "reason": None, "state": payload["state"], "payload": payload}


def evaluate_task(
    root: str,
    scan: Mapping[str, Any],
    worktree_map: WorktreeMap,
    receipts: Mapping[str, dict[str, Any]],
    references: Mapping[str, Any],
    board_tasks: set[str],
    now: float,
    max_age_hours: float,
) -> dict[str, Any]:
    """Apply the r3 gate order to one scanned task (C1.2 → C1.3 → C3 → C4 → C2/C5)."""
    task = scan["task"]
    task_dir = scan["path"]
    reasons: list[str] = []
    state = read_current(task_dir)
    files = scan["files"]
    by_rel = {row["rel"]: row for row in files}

    board_protected = task in board_tasks
    mapped = [entry for entry in worktree_map.entries if entry.get("mapping") == task]
    task_worktree_protected = bool(mapped)

    report_binding: dict[str, Any] = {"status": "none"}
    superseded: list[str] = []

    if state["state_status"] == "unknown":
        reasons.append(state["reason"] or "UNKNOWN_TASK_STATE")
    elif state["state"] in NON_TERMINAL_STATES:
        reasons.append("NON_TERMINAL_STATE")
    elif state["state"] in TERMINAL_STATES:
        binding = _report_binding(root, scan, state.get("payload") or {}, by_rel)
        report_binding = binding
        if binding["status"] != "bound":
            reasons.append(binding["status"])
        superseded = _superseded_reports(scan)
    else:
        reasons.append("UNKNOWN_TASK_STATE")

    if task_worktree_protected:
        reasons.append("WORKTREE_PROTECTED")
    if board_protected:
        reasons.append("BOARD_PROTECTED")

    age_hours = (now - os.stat(task_dir).st_mtime) / 3600.0
    if age_hours < max_age_hours:
        reasons.append("YOUNGER_THAN_48H")

    ack_rows = _receipt_status(task, files, receipts)
    if ack_rows["drift"]:
        reasons.append("ACK_HASH_DRIFT")
    elif ack_rows["unacked"]:
        reasons.append("UNACKED_RECEIPT")

    if scan["snapshot_present"]:
        # C4 precedence: frozen evidence is retained, never a candidate.
        reasons.append("SNAPSHOT_FROZEN_C4")

    scratch_rows = [row for row in files if is_under(row["rel"], SCRATCH_DIR)]
    scratch_trees = [tree for tree in scan["trees"] if is_under(tree["rel"], SCRATCH_DIR)]
    if scratch_rows or scratch_trees:
        referenced = _scratch_references(task, references)
        if referenced:
            reasons.append("SCRATCH_REFERENCED")
        # C5 gate 5: no report records a deterministic rebuild command, so nothing under
        # scratch can be proven rebuildable. Eligibility is never assumed.
        if not any(reason in reasons for reason in _BLOCKING_REASONS):
            reasons.append("SCRATCH_NOT_REPRODUCIBLE")

    if any(reason in reasons for reason in _BLOCKING_REASONS):
        disposition = "blocked"
    elif scan["snapshot_present"]:
        # C4: frozen evidence is retained in place; it is never an archive/compress candidate.
        disposition = "retain"
    elif scratch_rows or scratch_trees:
        disposition = "scratch-candidate"
    elif superseded:
        disposition = "archive-candidate"
    else:
        disposition = "retain"

    return {
        "task": task,
        "path": task_dir,
        "state": state.get("state"),
        "state_status": state["state_status"],
        "disposition": disposition,
        "reasons": sorted(set(reasons)),
        "report_binding": report_binding,
        "receipt": ack_rows,
        "age_hours": round(age_hours, 3),
        "size_bytes": scan["size_bytes"],
        "superseded": superseded,
        "board_protected": board_protected,
        "worktree_protected": task_worktree_protected,
        "deferred": scan["deferred"],
    }


_BLOCKING_REASONS = frozenset(
    {
        "LEGACY_UNKNOWN_STATE",
        "UNKNOWN_TASK_STATE",
        "NON_TERMINAL_STATE",
        "NO_VALID_REPORT_BINDING",
        "REPORT_BINDING_HASH_MISMATCH",
        "WORKTREE_PROTECTED",
        "BOARD_PROTECTED",
        "YOUNGER_THAN_48H",
        "ACK_HASH_DRIFT",
        "UNACKED_RECEIPT",
        "SCRATCH_NOT_REPRODUCIBLE",
        "SCRATCH_REFERENCED",
        "UNKNOWN_REFERENCE",
    }
)


def _report_binding(
    root: str,
    scan: Mapping[str, Any],
    payload: Mapping[str, Any],
    by_rel: Mapping[str, Mapping[str, Any]],
) -> dict[str, Any]:
    """C1.2 step 3: a terminal task needs a report path inside reports/ and a matching hash."""
    report_path = payload.get("report_path")
    report_sha = payload.get("report_sha256")
    if not isinstance(report_path, str) or not report_path:
        return {"status": "NO_VALID_REPORT_BINDING", "path": None, "sha256": None}
    absolute = os.path.realpath(report_path)
    reports_dir = os.path.realpath(os.path.join(scan["path"], REPORTS_DIR))
    if not kps.is_path_under_root(reports_dir, absolute):
        return {"status": "NO_VALID_REPORT_BINDING", "path": report_path, "sha256": None}
    rel = rel_posix(absolute, root)
    row = by_rel.get(os.path.relpath(absolute, scan["path"]).replace(os.sep, "/"))
    if row is None or not isinstance(report_sha, str) or not kps.sha256_hex_is_valid(report_sha):
        return {"status": "NO_VALID_REPORT_BINDING", "path": report_path, "sha256": None}
    if row.get("sha256") != report_sha:
        return {"status": "REPORT_BINDING_HASH_MISMATCH", "path": report_path, "sha256": row.get("sha256")}
    return {"status": "bound", "path": report_path, "sha256": report_sha, "rel": rel}


def _receipt_status(
    task: str,
    files: Iterable[Mapping[str, Any]],
    receipts: Mapping[str, dict[str, Any]],
) -> dict[str, Any]:
    """C3 receipt classification for every decision report of one task."""
    drift: list[dict[str, Any]] = []
    unacked: list[str] = []
    matched = 0
    for row in files:
        rel = row["rel"]
        if not rel.startswith(f"{REPORTS_DIR}/"):
            continue
        key = f"{task}/{rel}"
        entry = receipts.get(key)
        if entry is None:
            unacked.append(rel)
            continue
        if entry.get("sha256") != row.get("sha256"):
            drift.append(
                {"path": rel, "acked_sha256": entry.get("sha256"), "current_sha256": row.get("sha256")}
            )
        else:
            matched += 1
    return {"matched": matched, "unacked": unacked, "drift": drift}


def _superseded_reports(scan: Mapping[str, Any]) -> list[str]:
    """C2: a report is superseded only when a later report names it as replaced."""
    reports = sorted(
        row["rel"] for row in scan["files"] if row["rel"].startswith(f"{REPORTS_DIR}/")
    )
    superseded: list[str] = []
    for earlier in reports:
        name = os.path.basename(earlier)
        for later in reports:
            if later <= earlier:
                continue
            path = os.path.join(scan["path"], later)
            try:
                text = read_text_limited(path, 256 * 1024)
            except OSError:
                continue
            if name in text and ("supersede" in text or "replaces" in text):
                superseded.append(earlier)
                break
    return superseded


def _scratch_references(task: str, references: Mapping[str, Any]) -> list[str]:
    """C5 gate 4: a scratch path cited by another task is never a candidate.

    Payload bytes are deliberately not hashed (tiered scan), so a bare SHA-256 citation of a
    scratch file cannot be matched; every scratch row is already blocked by C5 gate 5 here.
    """
    prefix = f"{task}/{SCRATCH_DIR}/"
    hits = [
        token
        for token, citing in references["paths_cited"].items()
        if token.startswith(prefix) and any(other != task for other in citing)
    ]
    return sorted(hits)


def build_reference_index(
    root: str,
    scans: Iterable[Mapping[str, Any]],
) -> dict[str, Any]:
    """C5 gate 4 / policy §4: anchored index over reports and decision sources.

    Sources: every decision file row (paths and hashes), plus one anchored text pass over
    ``reports/**`` and the decision files for 64-hex tokens and task ids. An unreadable source
    raises ``UNKNOWN_REFERENCE`` — a partial scan is never a pass.
    """
    paths: dict[str, set[str]] = {}
    hashes: dict[str, set[str]] = {}
    cited: dict[str, set[str]] = {}
    scans = list(scans)
    tasks: dict[str, set[str]] = {scan["task"]: set() for scan in scans}
    keys = {
        f"{scan['task']}/{row['rel']}" for scan in scans for row in scan["files"]
    }
    task_names = sorted(tasks, key=len, reverse=True)
    sources = 0
    for scan in scans:
        for row in scan["files"]:
            rel = row["rel"]
            key = f"{scan['task']}/{rel}"
            if row.get("sha256"):
                hashes.setdefault(row["sha256"], set()).add(key)
            paths.setdefault(key, set()).add(scan["task"])
            if not (rel.startswith(f"{REPORTS_DIR}/") or rel in DECISION_FILE_NAMES):
                continue
            path = os.path.join(scan["path"], rel)
            try:
                text = read_text_limited(path, 512 * 1024)
            except OSError as exc:
                raise StopBlocked("UNKNOWN_REFERENCE", f"unreadable reference source {path}: {exc}")
            sources += 1
            for token in text.split():
                cleaned = token.strip("`'\"()[]<>,.;:")
                if len(cleaned) == 64 and kps.sha256_hex_is_valid(cleaned):
                    hashes.setdefault(cleaned, set()).add(key)
                if cleaned in keys and cleaned != key:
                    # A cross-task path citation (r3 §C5 gate 4 / §4).
                    paths.setdefault(cleaned, set()).add(scan["task"])
                    cited.setdefault(cleaned, set()).add(scan["task"])
                elif "/" in cleaned and any(
                    cleaned.startswith(name + "/") for name in task_names
                ):
                    # A path under a task directory, even when it is a payload tree we do not
                    # row per file (scratch/instructions).
                    cited.setdefault(cleaned, set()).add(scan["task"])
            for other in tasks:
                if other != scan["task"] and other in text:
                    tasks[other].add(scan["task"])
    return {
        "sources": sources,
        "paths": {key: sorted(value) for key, value in paths.items()},
        "hashes": {key: sorted(value) for key, value in hashes.items()},
        "tasks": {key: sorted(value) for key, value in tasks.items()},
        "paths_cited": {key: sorted(value) for key, value in cited.items()},
    }


def collect_task_dirs(root: str) -> list[str]:
    """Depth-1 task directories (has instructions/ or reports/), ordered by birthtime."""
    found: list[tuple[float, str]] = []
    try:
        entries = os.scandir(root)
    except OSError as exc:
        raise StopBlocked("UNKNOWN_REFERENCE", f"cannot read root {root}: {exc}") from exc
    with entries:
        for entry in entries:
            if not entry.is_dir(follow_symlinks=False):
                continue
            if not any(
                os.path.isdir(os.path.join(entry.path, marker)) for marker in TASK_MARKERS
            ):
                continue
            try:
                birth = entry.stat(follow_symlinks=False).st_birthtime
            except (AttributeError, OSError):
                birth = entry.stat(follow_symlinks=False).st_ctime
            found.append((birth, entry.path))
    found.sort(key=lambda item: (item[0], item[1]))
    return [path for _, path in found]


def disk_probe(root: str) -> dict[str, int]:
    usage = shutil.disk_usage(root)
    return {"avail_bytes": int(usage.free), "total_bytes": int(usage.total)}


def _parse_iso_datetime(value: str) -> dt.datetime | None:
    text = value.strip()
    if not text:
        return None
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    try:
        parsed = dt.datetime.fromisoformat(text)
    except ValueError:
        return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=dt.timezone.utc)
    return parsed


def validate_human_auth(path: str | None, now: dt.datetime | None = None) -> tuple[bool, list[str]]:
    """Fail-closed validation of explicit T4 Human authorization (ADAPTIVE-GATE-028 §4.4)."""
    if not path:
        return False, ["HUMAN_AUTH_REQUIRED"]
    try:
        data = read_json(path)
    except (OSError, InputError):
        return False, ["HUMAN_AUTH_REQUIRED"]
    if not isinstance(data, dict):
        return False, ["HUMAN_AUTH_REQUIRED"]
    required_keys = ("transaction_id", "plan_hash", "paths", "action_class", "expires_at")
    if any(not data.get(key) for key in required_keys):
        return False, ["HUMAN_AUTH_REQUIRED"]
    expiry = _parse_iso_datetime(str(data["expires_at"]))
    if expiry is None:
        return False, ["HUMAN_AUTH_REQUIRED"]
    current = now or dt.datetime.now(dt.timezone.utc)
    if expiry <= current:
        return False, ["HUMAN_AUTH_EXPIRED"]
    return True, []


def collect_resource_sample(root: str, avail0: int | None = None) -> dict[str, Any]:
    probe = disk_probe(root)
    avail = probe["avail_bytes"]
    total = probe["total_bytes"]
    capacity_pct = (100.0 * (total - avail) / total) if total > 0 else 0.0
    try:
        load1, load5, load15 = (float(x) for x in os.getloadavg())
    except OSError:
        load1, load5, load15 = 0.0, 0.0, 0.0
    cpus = os.cpu_count() or 1
    baseline = avail0 if avail0 is not None else avail
    drop_pct = (100.0 * (baseline - avail) / baseline) if baseline > 0 else 0.0
    return {
        "timestamp": iso_now(),
        "load1": round(load1, 3),
        "load5": round(load5, 3),
        "load15": round(load15, 3),
        "ncpu": cpus,
        "avail_bytes": avail,
        "total_bytes": total,
        "capacity_pct": round(capacity_pct, 2),
        "avail0_bytes": baseline,
        "avail_drop_pct": round(drop_pct, 3),
    }


def evaluate_adaptive_gate(
    samples: list[dict[str, Any]],
    tier: str,
    need_avail_bytes: int,
    admit_load1_ratio: float,
    stop_load1_ratio: float,
    admit_load5_ratio: float,
    max_avail_drop_pct: float,
    absolute_stop_free_bytes: int = 0,
    human_auth_path: str | None = None,
    mid_run: bool = False,
    now: dt.datetime | None = None,
) -> dict[str, Any]:
    """Evaluate T1-T4 adaptive gate with consecutive samples, hysteresis and disk-drop stops."""
    spec = GATE_TIERS[tier]
    required = int(spec["consecutive_samples"])
    reasons: list[str] = []
    cautions: list[str] = []
    hysteresis_state = "admit"

    if not samples or len(samples) < required:
        reasons.append("RESOURCE_GATE_SAMPLES_INSUFFICIENT")

    consecutive_stop = 0
    for sample in samples:
        cpus = max(1, int(sample.get("ncpu", 1)))
        l1_ratio = float(sample.get("load1", 0.0)) / cpus
        l5_ratio = float(sample.get("load5", 0.0)) / cpus
        avail = int(sample.get("avail_bytes", 0))
        drop_pct = float(sample.get("avail_drop_pct", 0.0))
        cap_pct = float(sample.get("capacity_pct", 0.0))

        if cap_pct >= DISK_HEADROOM_CAUTION_PCT and "DISK_HEADROOM_CAUTION" not in cautions:
            cautions.append("DISK_HEADROOM_CAUTION")
        if avail < need_avail_bytes and "RESOURCE_GATE_DISK" not in reasons:
            reasons.append("RESOURCE_GATE_DISK")
        if absolute_stop_free_bytes > 0 and avail < absolute_stop_free_bytes:
            if "RESOURCE_GATE_DISK_DROP" not in reasons:
                reasons.append("RESOURCE_GATE_DISK_DROP")
        if drop_pct > max_avail_drop_pct and "RESOURCE_GATE_DISK_DROP" not in reasons:
            reasons.append("RESOURCE_GATE_DISK_DROP")

        if l1_ratio > stop_load1_ratio:
            consecutive_stop += 1
            if l1_ratio > 1.5 * stop_load1_ratio or consecutive_stop >= 2 or not mid_run:
                hysteresis_state = "abort_stop"
                if "RESOURCE_GATE_LOAD" not in reasons:
                    reasons.append("RESOURCE_GATE_LOAD")
                if "RESOURCE_GATE_LOAD_STOP" not in reasons:
                    reasons.append("RESOURCE_GATE_LOAD_STOP")
        else:
            consecutive_stop = 0
            if not mid_run and (l1_ratio > admit_load1_ratio or l5_ratio > admit_load5_ratio):
                if hysteresis_state != "abort_stop":
                    hysteresis_state = "hysteresis_hold"
                if "RESOURCE_GATE_LOAD" not in reasons:
                    reasons.append("RESOURCE_GATE_LOAD")

    if spec["requires_human_auth"]:
        ok, auth_reasons = validate_human_auth(human_auth_path, now=now)
        if not ok:
            for code in auth_reasons:
                if code not in reasons:
                    reasons.append(code)

    latest = samples[-1] if samples else {"avail_bytes": 0, "total_bytes": 0, "load1": 0.0, "ncpu": 1, "avail0_bytes": 0, "avail_drop_pct": 0.0}
    return {
        "tier": tier,
        "tier_code": spec["code"],
        "ncpu": int(latest.get("ncpu", 1)),
        "samples": samples,
        "consecutive_samples_required": required,
        "admit_load1_ratio": admit_load1_ratio,
        "stop_load1_ratio": stop_load1_ratio,
        "admit_load5_ratio": admit_load5_ratio,
        "hysteresis_state": hysteresis_state,
        "avail0_bytes": int(latest.get("avail0_bytes", 0)),
        "avail_now_bytes": int(latest.get("avail_bytes", 0)),
        "avail_bytes": int(latest.get("avail_bytes", 0)),
        "total_bytes": int(latest.get("total_bytes", 0)),
        "load1": float(latest.get("load1", 0.0)),
        "cpu_count": int(latest.get("ncpu", 1)),
        "avail_drop_pct": float(latest.get("avail_drop_pct", 0.0)),
        "cautions": cautions,
        "decision": "blocked" if reasons else "admitted",
        "reasons": reasons,
    }


def resource_gate(
    root: str,
    task_count: int,
    file_rows: int,
    projected_rows: int,
    options: "PlanOptions",
    avail0: int | None = None,
    samples_override: list[dict[str, Any]] | None = None,
    mid_run: bool = False,
) -> dict[str, Any]:
    """Adaptive per-core preflight/mid-run gate (ADAPTIVE-GATE-028 §3-§5), recorded in the plan."""
    tier = options.tier
    spec = GATE_TIERS[tier]
    projected = min(
        PROJECTED_CAP_BYTES,
        task_count * PROJECTED_ROW_BYTES + file_rows * PROJECTED_FILE_BYTES,
    )
    need = max(options.min_free_bytes, 4 * projected)
    admit_l1 = options.load_limit
    stop_l1 = spec["stop_load1_ratio"] if options.load_limit == spec["admit_load1_ratio"] else round(admit_l1 * 1.25, 4)
    admit_l5 = spec["admit_load5_ratio"]
    required = int(spec["consecutive_samples"])

    if samples_override is not None:
        samples = samples_override
    else:
        samples = []
        base_avail = avail0
        for idx in range(required):
            if idx > 0 and options.sample_interval > 0:
                time.sleep(options.sample_interval)
            sample = collect_resource_sample(root, base_avail)
            if base_avail is None:
                base_avail = sample["avail_bytes"]
            samples.append(sample)

    evaluated = evaluate_adaptive_gate(
        samples=samples,
        tier=tier,
        need_avail_bytes=need,
        admit_load1_ratio=admit_l1,
        stop_load1_ratio=stop_l1,
        admit_load5_ratio=admit_l5,
        max_avail_drop_pct=options.max_avail_drop_pct,
        absolute_stop_free_bytes=int(spec.get("absolute_stop_free_bytes", 0)),
        human_auth_path=options.human_auth,
        mid_run=mid_run,
    )
    cpus = evaluated["cpu_count"]
    evaluated.update(
        {
            "projected_output_bytes": projected,
            "min_free_bytes": options.min_free_bytes,
            "need_avail_bytes": need,
            "load_limit": options.load_limit,
            "load_limit_absolute": round(admit_l1 * cpus, 3),
            "max_avail_drop_pct": options.max_avail_drop_pct,
            "planned_rows": projected_rows,
            "task_count": task_count,
        }
    )
    return evaluated


def probe_cpu_idle_pct() -> float | None:
    """Best-effort read-only CPU idle percentage probe (macOS top; Linux /proc/stat)."""
    proc_stat = "/proc/stat"
    if os.path.isfile(proc_stat):
        try:
            with open(proc_stat, "r", encoding="utf-8") as handle:
                first = handle.readline().split()
            if first and first[0] == "cpu" and len(first) >= 5:
                vals = [float(x) for x in first[1:8]]
                total = sum(vals)
                if total > 0:
                    return round(100.0 * vals[3] / total, 2)
        except (OSError, ValueError):
            return None
    try:
        proc = subprocess.run(
            ["top", "-l", "1", "-n", "0", "-stats", "cpu"],
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
        if proc.returncode == 0:
            match = re.search(r"([0-9]+(?:\.[0-9]+)?)%\s+idle", proc.stdout)
            if match:
                return round(float(match.group(1)), 2)
    except (OSError, subprocess.SubprocessError, ValueError):
        return None
    return None


def count_active_kos_tasks(board_file: str | None) -> int:
    """Count active KOS tasks/claims from an optional board file (0 if none)."""
    if not board_file:
        return 0
    if not os.path.isfile(board_file):
        return 0
    try:
        with open(board_file, "r", encoding="utf-8") as handle:
            text = handle.read()
    except OSError:
        raise StopBlocked("BOARD_PROTECTED", f"board file unreadable: {board_file}")
    stripped = text.strip()
    if stripped.startswith("{"):
        try:
            data = json.loads(stripped)
        except json.JSONDecodeError:
            data = None
        if isinstance(data, dict):
            if isinstance(data.get("active_tasks"), list):
                return len(data["active_tasks"])
            if isinstance(data.get("active_count"), int) and data["active_count"] >= 0:
                return data["active_count"]
            members = data.get("members")
            if isinstance(members, dict):
                return sum(
                    1
                    for entry in members.values()
                    if isinstance(entry, dict)
                    and str(entry.get("state", "")).lower() in ("busy", "claimed", "active", "working")
                )
    return len(board_tasks(board_file))


def compute_load_trend(samples: list[dict[str, Any]]) -> dict[str, Any]:
    """Summarize per-core load1 trend across consecutive resource samples."""
    if not samples:
        return {
            "direction": "unknown",
            "load1_ratio_start": 0.0,
            "load1_ratio_end": 0.0,
            "delta": 0.0,
            "max_step_delta": 0.0,
            "sample_count": 0,
        }
    ratios = [
        float(s.get("load1", 0.0)) / max(1, int(s.get("ncpu", 1)))
        for s in samples
    ]
    start = ratios[0]
    end = ratios[-1]
    delta = end - start
    step_deltas = [ratios[i] - ratios[i - 1] for i in range(1, len(ratios))]
    max_step = max(step_deltas) if step_deltas else 0.0
    if delta > LOAD_TREND_FLAT_EPSILON:
        direction = "rising"
    elif delta < -LOAD_TREND_FLAT_EPSILON:
        direction = "falling"
    else:
        direction = "flat"
    return {
        "direction": direction,
        "load1_ratio_start": round(start, 4),
        "load1_ratio_end": round(end, 4),
        "delta": round(delta, 4),
        "max_step_delta": round(max_step, 4),
        "sample_count": len(ratios),
    }


def collect_scheduler_sample(
    root: str,
    avail0: int | None = None,
    board_file: str | None = None,
    cpu_idle_probe: Any = None,
    active_tasks_probe: Any = None,
) -> dict[str, Any]:
    """Collect a resource sample enriched with CPU idle % and active KOS task count."""
    sample = collect_resource_sample(root, avail0)
    idle_fn = cpu_idle_probe if cpu_idle_probe is not None else probe_cpu_idle_pct
    tasks_fn = active_tasks_probe if active_tasks_probe is not None else (lambda: count_active_kos_tasks(board_file))
    sample["cpu_idle_pct"] = idle_fn()
    sample["active_kos_tasks"] = int(tasks_fn())
    return sample


def evaluate_scheduler_gate(
    samples: list[dict[str, Any]],
    work_class: str = DEFAULT_WORK_CLASS,
    need_avail_bytes: int | None = None,
    min_cpu_idle_pct: float | None = None,
    max_active_tasks: int | None = None,
    max_load1_ratio_delta: float | None = None,
    max_avail_drop_pct: float | None = None,
    human_auth_path: str | None = None,
    now: dt.datetime | None = None,
) -> dict[str, Any]:
    """Evaluate bounded multicore scheduler gate combining load, CPU idle, trend, disk, and active tasks.

    Returns ``decision`` in ``{"admitted", "pause", "blocked"}``:
    - ``blocked``: hard fail-closed stop (rising load trend beyond limit, stop load exceeded,
      disk below minimum or disk drop, missing required CPU idle, or missing/expired T4 auth).
    - ``pause``: transient pressure (admit load exceeded below stop, low CPU idle, or too many
      active KOS tasks) that may pause briefly within a bounded retry budget before failing closed.
    """
    if work_class not in WORK_CLASS_GATES:
        raise UsageError(f"unknown work class: {work_class}")
    spec = WORK_CLASS_GATES[work_class]
    admit_l1 = float(spec["admit_load1_ratio"])
    stop_l1 = float(spec["stop_load1_ratio"])
    admit_l5 = float(spec["admit_load5_ratio"])
    req_idle = float(spec["min_cpu_idle_pct"]) if min_cpu_idle_pct is None else float(min_cpu_idle_pct)
    require_idle = bool(spec["require_cpu_idle"])
    req_delta = float(spec["max_load1_ratio_delta"]) if max_load1_ratio_delta is None else float(max_load1_ratio_delta)
    req_active = int(spec["max_active_tasks"]) if max_active_tasks is None else int(max_active_tasks)
    req_avail = int(spec["min_free_bytes"]) if need_avail_bytes is None else int(need_avail_bytes)
    req_drop = float(spec["max_avail_drop_pct"]) if max_avail_drop_pct is None else float(max_avail_drop_pct)
    abs_stop_free = int(spec["absolute_stop_free_bytes"])

    blocked_reasons: list[str] = []
    pause_reasons: list[str] = []
    cautions: list[str] = []

    def add_unique(target: list[str], code: str) -> None:
        if code not in target:
            target.append(code)

    if not samples:
        add_unique(blocked_reasons, "RESOURCE_GATE_SAMPLES_INSUFFICIENT")

    trend = compute_load_trend(samples)
    if trend["sample_count"] >= 2 and (
        trend["delta"] > req_delta or trend["max_step_delta"] > req_delta
    ):
        add_unique(blocked_reasons, "RESOURCE_GATE_LOAD_RISING")

    for idx, sample in enumerate(samples):
        is_latest = idx == len(samples) - 1
        cpus = max(1, int(sample.get("ncpu", 1)))
        l1_ratio = float(sample.get("load1", 0.0)) / cpus
        l5_ratio = float(sample.get("load5", 0.0)) / cpus
        avail = int(sample.get("avail_bytes", 0))
        drop_pct = float(sample.get("avail_drop_pct", 0.0))
        cap_pct = float(sample.get("capacity_pct", 0.0))
        idle = sample.get("cpu_idle_pct")
        active_tasks = sample.get("active_kos_tasks")

        if cap_pct >= DISK_HEADROOM_CAUTION_PCT:
            add_unique(cautions, "DISK_HEADROOM_CAUTION")
        if avail < req_avail:
            add_unique(blocked_reasons, "RESOURCE_GATE_DISK")
        if abs_stop_free > 0 and avail < abs_stop_free:
            add_unique(blocked_reasons, "RESOURCE_GATE_DISK_DROP")
        if drop_pct > req_drop:
            add_unique(blocked_reasons, "RESOURCE_GATE_DISK_DROP")
        if l1_ratio > stop_l1:
            add_unique(blocked_reasons, "RESOURCE_GATE_LOAD_STOP")

        if is_latest:
            if l1_ratio <= stop_l1 and (l1_ratio > admit_l1 or l5_ratio > admit_l5):
                add_unique(pause_reasons, "RESOURCE_GATE_LOAD")
            if idle is None:
                if require_idle:
                    add_unique(blocked_reasons, "RESOURCE_GATE_CPU_IDLE_UNKNOWN")
                else:
                    add_unique(cautions, "CPU_IDLE_UNAVAILABLE")
            elif float(idle) < req_idle:
                add_unique(pause_reasons, "RESOURCE_GATE_CPU_IDLE")
            if active_tasks is not None and int(active_tasks) > req_active:
                add_unique(pause_reasons, "RESOURCE_GATE_ACTIVE_TASKS")

    if spec["requires_human_auth"]:
        ok, auth_reasons = validate_human_auth(human_auth_path, now=now)
        if not ok:
            for code in auth_reasons:
                add_unique(blocked_reasons, code)

    if blocked_reasons:
        decision = "blocked"
        reasons = blocked_reasons + [r for r in pause_reasons if r not in blocked_reasons]
        hysteresis_state = "abort_stop"
    elif pause_reasons:
        decision = "pause"
        reasons = pause_reasons
        hysteresis_state = "hysteresis_hold"
    else:
        decision = "admitted"
        reasons = []
        hysteresis_state = "admit"

    latest = samples[-1] if samples else {}
    return {
        "work_class": work_class,
        "decision": decision,
        "hysteresis_state": hysteresis_state,
        "reasons": reasons,
        "cautions": cautions,
        "load_trend": trend,
        "cpu_idle_pct": latest.get("cpu_idle_pct"),
        "active_kos_tasks": latest.get("active_kos_tasks"),
        "avail_bytes": int(latest.get("avail_bytes", 0)),
        "avail_drop_pct": float(latest.get("avail_drop_pct", 0.0)),
        "thresholds": {
            "admit_load1_ratio": admit_l1,
            "stop_load1_ratio": stop_l1,
            "admit_load5_ratio": admit_l5,
            "min_cpu_idle_pct": req_idle,
            "require_cpu_idle": require_idle,
            "max_load1_ratio_delta": req_delta,
            "max_active_tasks": req_active,
            "need_avail_bytes": req_avail,
            "max_avail_drop_pct": req_drop,
            "absolute_stop_free_bytes": abs_stop_free,
        },
    }


def run_scheduled_batches(
    items: list[Any],
    batch_size: int,
    process_batch: Any,
    sample_fn: Any,
    work_class: str = DEFAULT_WORK_CLASS,
    max_pauses: int = DEFAULT_MAX_PAUSES,
    pause_seconds: float = DEFAULT_PAUSE_SECONDS,
    batch_pause_seconds: float = DEFAULT_BATCH_PAUSE_SECONDS,
    sleep_fn: Any = time.sleep,
    **gate_kwargs: Any,
) -> dict[str, Any]:
    """Run ``items`` in bounded batches with inter-batch pauses and fail-closed gating.

    ``sample_fn()`` returns either a list of sample dicts or a single sample dict.
    """
    if batch_size <= 0:
        raise UsageError("batch_size must be positive")
    if max_pauses < 0:
        raise UsageError("max_pauses must be non-negative")
    batches = [items[i : i + batch_size] for i in range(0, len(items), batch_size)]
    results: list[Any] = []
    history: list[dict[str, Any]] = []
    pauses_used = 0
    cooldown_sleeps = 0
    completed = 0
    stopped_reason: str | None = None
    last_eval: dict[str, Any] | None = None

    for idx, batch in enumerate(batches):
        if idx > 0 and batch_pause_seconds > 0:
            sleep_fn(batch_pause_seconds)
            cooldown_sleeps += 1

        while True:
            raw = sample_fn()
            samples = raw if isinstance(raw, list) else [raw]
            if samples:
                history.extend(samples)
            # Keep a short sliding window across batch boundaries so trend checks catch rising load.
            window = history[-max(2, len(samples)) :] if len(history) >= 2 else samples
            evaluation = evaluate_scheduler_gate(
                samples=window,
                work_class=work_class,
                **gate_kwargs,
            )
            last_eval = evaluation
            if evaluation["decision"] == "admitted":
                break
            if evaluation["decision"] == "blocked":
                stopped_reason = evaluation["reasons"][0] if evaluation["reasons"] else "RESOURCE_GATE_BLOCKED"
                return {
                    "status": "stopped",
                    "results": results,
                    "batches_completed": completed,
                    "batches_total": len(batches),
                    "pauses_used": pauses_used,
                    "max_pauses": max_pauses,
                    "cooldown_sleeps": cooldown_sleeps,
                    "stopped_reason": stopped_reason,
                    "last_gate": last_eval,
                }
            # Transient pressure -> pause within budget, else fail closed.
            if pauses_used >= max_pauses:
                stopped_reason = "SCHEDULER_PAUSE_EXHAUSTED"
                return {
                    "status": "stopped",
                    "results": results,
                    "batches_completed": completed,
                    "batches_total": len(batches),
                    "pauses_used": pauses_used,
                    "max_pauses": max_pauses,
                    "cooldown_sleeps": cooldown_sleeps,
                    "stopped_reason": stopped_reason,
                    "last_gate": last_eval,
                }
            pauses_used += 1
            if pause_seconds > 0:
                sleep_fn(pause_seconds)

        results.extend(process_batch(batch))
        completed += 1

    return {
        "status": "ok",
        "results": results,
        "batches_completed": completed,
        "batches_total": len(batches),
        "pauses_used": pauses_used,
        "max_pauses": max_pauses,
        "cooldown_sleeps": cooldown_sleeps,
        "stopped_reason": None,
        "last_gate": last_eval,
    }


class PlanOptions:
    """Resolved plan options (CLI values plus derived defaults)."""

    def __init__(
        self,
        root: str,
        out: str | None,
        git_dirs: list[str],
        ledger: str,
        cache: str | None,
        max_batch: int,
        max_entries: int,
        min_free_bytes: int,
        load_limit: float,
        max_avail_drop_pct: float,
        max_age_hours: float,
        board_file: str | None,
        workers: int,
        payload_stats: bool,
        tier: str = DEFAULT_GATE_TIER,
        sample_interval: float = DEFAULT_SAMPLE_INTERVAL_SECONDS,
        human_auth: str | None = None,
        work_class: str = DEFAULT_WORK_CLASS,
        max_pauses: int = DEFAULT_MAX_PAUSES,
        pause_seconds: float = DEFAULT_PAUSE_SECONDS,
        batch_pause_seconds: float = DEFAULT_BATCH_PAUSE_SECONDS,
        max_active_tasks: int | None = None,
        min_cpu_idle_pct: float | None = None,
        repo_root: str | None = None,
        ownership_registry: str | None = None,
        worker_task: str | None = None,
        worker_report: str | None = None,
        base_ref: str | None = None,
        base_ref_commit: str | None = None,
    ) -> None:
        self.root = root
        self.out = out
        self.git_dirs = git_dirs
        self.ledger = ledger
        self.cache = cache
        self.max_batch = max_batch
        self.max_entries = max_entries
        self.min_free_bytes = min_free_bytes
        self.load_limit = load_limit
        self.max_avail_drop_pct = max_avail_drop_pct
        self.max_age_hours = max_age_hours
        self.board_file = board_file
        self.workers = workers
        self.payload_stats = payload_stats
        self.tier = tier
        self.sample_interval = sample_interval
        self.human_auth = human_auth
        self.work_class = work_class
        self.max_pauses = max_pauses
        self.pause_seconds = pause_seconds
        self.batch_pause_seconds = batch_pause_seconds
        self.max_active_tasks = max_active_tasks
        self.min_cpu_idle_pct = min_cpu_idle_pct
        self.repo_root = repo_root
        self.ownership_registry = ownership_registry
        self.worker_task = worker_task
        self.worker_report = worker_report
        self.base_ref = base_ref
        self.base_ref_commit = base_ref_commit

    def path_classes(self) -> dict[str, Any] | None:
        """Path-class wiring context, or None when --repo-root was not given."""
        if not self.repo_root:
            return None
        return {
            "repo_root": self.repo_root,
            "task_root": self.root,
            "ownership_registry": self.ownership_registry,
            "base_ref": self.base_ref,
            "base_ref_commit": self.base_ref_commit,
        }


def board_tasks(path: str | None) -> set[str]:
    """Task ids named on the board (C1.1 board protection)."""
    if not path:
        return set()
    try:
        with open(path, "r", encoding="utf-8") as handle:
            text = handle.read()
    except OSError as exc:
        raise StopBlocked("BOARD_PROTECTED", f"board file unreadable: {path}: {exc}") from exc
    found: set[str] = set()
    for token in text.split():
        cleaned = token.strip("`|,;:()[]<>\"'")
        # A task id is a multi-segment upper-case token, e.g. KOS-KIT-SPACE-137 / T9-P4A-001.
        if re.match(r"^[A-Z][A-Z0-9]*(-[A-Z0-9]+)+$", cleaned):
            found.add(cleaned)
    return found


def plan_hash(plan: Mapping[str, Any]) -> str:
    """Reproducible digest over the decision content (never over volatile probes)."""
    payload = {
        "schema": plan["schema"],
        "policy_version": plan["policy_version"],
        "root": plan["root"],
        "status": plan["status"],
        "exit_code": plan["exit_code"],
        "worktrees": plan["worktrees"],
        "rows": plan["rows"],
        "blockers": plan["blockers"],
        "deferred": plan["deferred"],
        "warnings": plan["warnings"],
        "resource_gate": {
            key: value
            for key, value in plan["resource_gate"].items()
            if key
            in (
                "decision",
                "reasons",
                "tier",
                "admit_load1_ratio",
                "stop_load1_ratio",
                "projected_output_bytes",
                "min_free_bytes",
                "need_avail_bytes",
                "load_limit",
                "max_avail_drop_pct",
                "planned_rows",
                "task_count",
            )
        },
    }
    return sha256_bytes(canonical_json(payload).encode("utf-8"))


def build_plan(options: PlanOptions) -> dict[str, Any]:
    started = time.monotonic()
    root = os.path.realpath(options.root)
    if not os.path.isdir(root):
        raise StopBlocked("UNKNOWN_REFERENCE", f"root is not a directory: {root}")
    avail0 = disk_probe(root)["avail_bytes"]

    # Worker preflight (KOS-KIT-RETENTION-RULE-WIRE-053): frozen inputs, report shape and
    # path-class wiring must pass before any scan runs or any plan is emitted.
    preflight: dict[str, Any] = {"enabled": False}
    if options.worker_task:
        preflight = krw.run_worker_preflight(
            options.worker_task,
            options.worker_report,
            path_classes_enabled=bool(options.repo_root),
        )
        if preflight["decision"] != "passed":
            plan = {
                "schema": SCHEMA,
                "policy_version": POLICY_VERSION,
                "generated_at": iso_now(),
                "root": root,
                "status": "noop",
                "exit_code": EXIT_BLOCKED,
                "worker_preflight": preflight,
                "resource_gate": {"decision": "not_run", "reasons": []},
                "worktrees": [],
                "rows": [],
                "blockers": list(preflight["failures"]),
                "deferred": [],
                "warnings": [],
                "references": {},
                "scan": {"tasks": 0, "files": 0, "preflight_short_circuit": True},
                "counters": {
                    "tasks": 0,
                    "candidate_tasks": 0,
                    "blocked_tasks": 0,
                    "retain_tasks": 0,
                },
            }
            plan["plan_hash"] = plan_hash(plan)
            return plan

    task_dirs = collect_task_dirs(root)
    # Stage 0 (design 009 §3.1): the preflight gate runs before any scan. A refused gate must
    # not pay for the walk, so an unsafe run emits a no-op plan with no rows.
    gate = resource_gate(root, len(task_dirs), 0, len(task_dirs), options, avail0)
    if gate["decision"] == "blocked":
        plan = {
            "schema": SCHEMA,
            "policy_version": POLICY_VERSION,
            "generated_at": iso_now(),
            "root": root,
            "status": "noop",
            "exit_code": EXIT_BLOCKED,
            "resource_gate": gate,
            "worktrees": [],
            "rows": [],
            "blockers": [
                {
                    "code": reason,
                    "task": None,
                    "path": root,
                    "detail": f"preflight gate refused the run: {reason}",
                    "source": "resource_gate",
                }
                for reason in gate["reasons"]
            ],
            "deferred": [],
            "warnings": [],
            "references": {},
            "scan": {
                "tasks": len(task_dirs),
                "files": 0,
                "trees": 0,
                "bytes_hashed": 0,
                "hash_cache_hits": 0,
                "hash_cache_misses": 0,
                "deferred_entries": 0,
                "deferred_bytes": 0,
                "payload_stats": "size" if options.payload_stats else "none",
                "workers": options.workers,
                "elapsed_ms": 0,
                "gate_short_circuit": True,
            },
            "counters": {
                "tasks": len(task_dirs),
                "candidate_tasks": 0,
                "blocked_tasks": 0,
                "retain_tasks": 0,
            },
        }
        plan["plan_hash"] = plan_hash(plan)
        return plan

    receipts = load_receipts(options.ledger)
    board = board_tasks(options.board_file)

    worktrees = WorktreeMap(options.git_dirs, options.path_classes())
    worktrees.capture()
    worktrees.map_to_tasks([os.path.basename(path) for path in task_dirs])

    cache = HashCache(options.cache)
    scans: list[dict[str, Any]] = []
    errors: list[dict[str, Any]] = []

    def scan_one(task_dir: str) -> dict[str, Any]:
        return scan_task(root, task_dir, cache, options.max_entries, options.payload_stats)

    def scan_batch(batch: list[str]) -> list[dict[str, Any]]:
        if options.workers > 1 and len(batch) > 1:
            # The walk is metadata/I-O bound; a small thread pool overlaps lstat syscalls without
            # starting any CPU-heavy work (every read stays read-only).
            with ThreadPoolExecutor(max_workers=options.workers) as pool:
                return list(pool.map(scan_one, batch))
        return [scan_one(task_dir) for task_dir in batch]

    use_scheduler = (
        len(task_dirs) > options.max_batch
        or options.batch_pause_seconds > 0
        or options.max_pauses > 0
        or options.work_class != DEFAULT_WORK_CLASS
        or options.max_active_tasks is not None
        or options.min_cpu_idle_pct is not None
    )
    scheduler_summary: dict[str, Any]
    scheduler_blocker: dict[str, Any] | None = None
    if use_scheduler and task_dirs:
        sched = run_scheduled_batches(
            items=task_dirs,
            batch_size=options.max_batch,
            process_batch=scan_batch,
            sample_fn=lambda: collect_scheduler_sample(
                root,
                avail0=avail0,
                board_file=options.board_file,
            ),
            work_class=options.work_class,
            max_pauses=options.max_pauses,
            pause_seconds=options.pause_seconds,
            batch_pause_seconds=options.batch_pause_seconds,
            min_cpu_idle_pct=options.min_cpu_idle_pct,
            max_active_tasks=options.max_active_tasks,
            max_avail_drop_pct=options.max_avail_drop_pct,
            human_auth_path=options.human_auth,
        )
        results = sched["results"]
        scheduler_summary = {
            "enabled": True,
            "work_class": options.work_class,
            "status": sched["status"],
            "batches_completed": sched["batches_completed"],
            "batches_total": sched["batches_total"],
            "pauses_used": sched["pauses_used"],
            "max_pauses": sched["max_pauses"],
            "cooldown_sleeps": sched["cooldown_sleeps"],
            "stopped_reason": sched["stopped_reason"],
        }
        if sched["status"] == "stopped":
            scheduler_blocker = {
                "code": sched["stopped_reason"] or "RESOURCE_GATE_BLOCKED",
                "task": None,
                "path": root,
                "detail": f"scheduler stopped before batch completion: {sched['stopped_reason']}",
                "source": "scheduler",
            }
    else:
        results = scan_batch(task_dirs)
        scheduler_summary = {
            "enabled": False,
            "work_class": options.work_class,
            "status": "ok",
            "batches_completed": 1 if task_dirs else 0,
            "batches_total": 1 if task_dirs else 0,
            "pauses_used": 0,
            "max_pauses": options.max_pauses,
            "cooldown_sleeps": 0,
            "stopped_reason": None,
        }
    for scan in results:
        scans.append(scan)
        for message in scan["errors"]:
            errors.append(
                {
                    "code": "UNKNOWN_REFERENCE",
                    "task": scan["task"],
                    "path": scan["path"],
                    "detail": message,
                    "source": "scan",
                }
            )

    # The reference index is built before disposition so C5 gate 4 can block a scratch row
    # that another task cites (path or hash).
    references = build_reference_index(root, scans)

    rows: list[dict[str, Any]] = []
    blockers: list[dict[str, Any]] = list(worktrees.blockers) + errors
    if scheduler_blocker is not None:
        blockers.append(scheduler_blocker)
    deferred: list[dict[str, Any]] = []
    counters = {"tasks": len(scans), "candidate_tasks": 0, "blocked_tasks": 0, "retain_tasks": 0}
    now = time.time()
    for scan in scans:
        evaluation = evaluate_task(
            root,
            scan,
            worktrees,
            receipts,
            references,
            board,
            now,
            options.max_age_hours,
        )
        rows.append(evaluation)
        if evaluation["disposition"] == "blocked":
            counters["blocked_tasks"] += 1
        elif evaluation["disposition"] in ("scratch-candidate", "archive-candidate"):
            counters["candidate_tasks"] += 1
        else:
            counters["retain_tasks"] += 1
        for entry in scan["deferred"]:
            deferred.append(
                {
                    "task": scan["task"],
                    "rel": entry["rel"],
                    "category": entry["category"],
                    "files": entry["files"],
                    "bytes": entry["bytes"],
                    "size_partial": entry["size_partial"],
                    "measured": entry.get("measured"),
                }
            )

    # The gate already admitted the run; record the realized projection without re-deciding.
    gate["planned_rows"] = len(scans)
    gate["projected_output_bytes"] = min(
        PROJECTED_CAP_BYTES,
        len(scans) * PROJECTED_ROW_BYTES
        + sum(len(scan["files"]) for scan in scans) * PROJECTED_FILE_BYTES,
    )

    if gate["decision"] == "blocked":
        status = "noop"
    elif blockers:
        status = "blocked"
    else:
        status = "ok"
    # Policy §3.2: any blocked disposition fails the plan, even without a global blocker.
    exit_code = EXIT_BLOCKED if status != "ok" or counters["blocked_tasks"] else EXIT_OK

    warnings = [
        {"code": "ORPHAN_ACK_ENTRY", "path": key}
        for key in sorted(receipts)
        if not os.path.isfile(os.path.join(root, key))
    ]

    plan: dict[str, Any] = {
        "schema": SCHEMA,
        "policy_version": POLICY_VERSION,
        "generated_at": iso_now(),
        "root": root,
        "status": status,
        "exit_code": exit_code,
        "resource_gate": gate,
        "worker_preflight": preflight,
        "path_classes": worktrees.path_class_summary,
        "worktrees": worktrees.entries,
        "rows": rows,
        "blockers": blockers,
        "deferred": deferred,
        "warnings": warnings,
        "references": {
            "sources": references["sources"],
            "path_count": len(references["paths"]),
            "hash_count": len(references["hashes"]),
            "task_count": len(references["tasks"]),
            "cited_path_count": len(references["paths_cited"]),
        },
        "scan": {
            "tasks": len(scans),
            "files": sum(len(scan["files"]) for scan in scans),
            "trees": sum(len(scan["trees"]) for scan in scans),
            "workers": options.workers,
            "bytes_hashed": sum(
                row["size"] for scan in scans for row in scan["files"] if row.get("sha256")
            ),
            "hash_cache_hits": cache.hits,
            "hash_cache_misses": cache.misses,
            "deferred_entries": len(deferred),
            "deferred_bytes": sum(entry["bytes"] or 0 for entry in deferred),
            "payload_stats": "size" if options.payload_stats else "none",
            "elapsed_ms": int((time.monotonic() - started) * 1000),
            "scheduler": scheduler_summary,
        },
        "counters": counters,
    }
    plan["plan_hash"] = plan_hash(plan)
    cache.flush()
    return plan


def write_plan(plan: Mapping[str, Any], out: str | None) -> None:
    payload = (json.dumps(plan, indent=2, sort_keys=True) + "\n").encode("utf-8")
    if out is None:
        sys.stdout.write(payload.decode("utf-8"))
        return
    directory = os.path.dirname(os.path.abspath(out)) or "."
    try:
        root_fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY)
    except OSError as exc:
        raise InputError(f"cannot open plan output directory {directory}: {exc}") from exc
    try:
        kps.atomic_publish(root_fd, os.path.basename(out), payload)
    except kps.PathSafetyError as exc:
        raise InputError(f"cannot publish plan output {out}: {exc}") from exc
    finally:
        os.close(root_fd)
    sys.stdout.write(canonical_json({"plan": out, "plan_hash": plan["plan_hash"]}) + "\n")


def verify_plan(plan_path: str, root: str, options: PlanOptions) -> dict[str, Any]:
    """Re-check a plan against the live tree without writing anything."""
    plan = read_json(plan_path)
    if not isinstance(plan, dict) or plan.get("schema") != SCHEMA:
        raise InputError(f"not a {SCHEMA} plan: {plan_path}")
    if not isinstance(plan.get("plan_hash"), str) or plan["plan_hash"] != plan_hash(plan):
        raise InputError("plan_hash does not match the plan file (PLAN_HASH_MISMATCH)")
    live = build_plan(options)
    drift: list[dict[str, Any]] = []
    if plan["root"] != live["root"]:
        drift.append({"code": "ROOT_DRIFT", "planned": plan["root"], "live": live["root"]})
    planned_rows = {row["task"]: row for row in plan["rows"]}
    live_rows = {row["task"]: row for row in live["rows"]}
    for task in sorted(set(planned_rows) | set(live_rows)):
        before = planned_rows.get(task)
        after = live_rows.get(task)
        if before is None or after is None:
            drift.append({"code": "TASK_SET_DRIFT", "task": task})
            continue
        if before["size_bytes"] != after["size_bytes"] or before["disposition"] != after["disposition"]:
            drift.append(
                {
                    "code": "TASK_STATE_DRIFT",
                    "task": task,
                    "planned": before["disposition"],
                    "live": after["disposition"],
                }
            )
    return {
        "schema": "kos-retention-verify-v1",
        "plan_hash": plan["plan_hash"],
        "live_plan_hash": live["plan_hash"],
        "status": "drift" if drift else "ok",
        "exit_code": EXIT_BLOCKED if drift else EXIT_OK,
        "drift": drift,
    }


def explain(path: str, options: PlanOptions) -> dict[str, Any]:
    root = os.path.realpath(options.root)
    absolute = os.path.realpath(path)
    if not kps.is_path_under_root(root, absolute):
        raise InputError(f"path is not under the declared root: {path}")
    parts = PurePosixPath(os.path.relpath(absolute, root)).parts
    if not parts:
        raise InputError("path resolves to the root itself")
    task_dir = os.path.join(root, parts[0])
    if not os.path.isdir(task_dir):
        raise InputError(f"no task directory owns {path}")
    receipts = load_receipts(options.ledger)
    board = board_tasks(options.board_file)
    worktrees = WorktreeMap(options.git_dirs, options.path_classes())
    worktrees.capture()
    worktrees.map_to_tasks([os.path.basename(task_dir)])
    cache = HashCache(None)
    # explain is a one-path question: measuring the owning task's payload is cheap and exact.
    scan = scan_task(root, task_dir, cache, options.max_entries, True)
    references = build_reference_index(root, [scan])
    evaluation = evaluate_task(
        root, scan, worktrees, receipts, references, board, time.time(), options.max_age_hours
    )
    rel = PurePosixPath(os.path.relpath(absolute, task_dir)).as_posix()
    row = next((item for item in scan["files"] if item["rel"] == rel), None)
    if row is None:
        for entry in scan["deferred"]:
            if rel == entry["rel"] or rel.startswith(entry["rel"] + "/"):
                return {
                    "schema": "kos-retention-explain-v1",
                    "path": absolute,
                    "task": evaluation["task"],
                    "file": None,
                    "deferred": entry,
                    "disposition": "retain",
                    "reasons": ["SNAPSHOT_FROZEN_C4"]
                    if entry["category"] == "NESTED_SNAPSHOT_C4"
                    else ["DEFERRED_PREFLIGHT_SCOPE"],
                }
        for tree in scan["trees"]:
            if rel == tree["rel"] or rel.startswith(tree["rel"] + "/"):
                return {
                    "schema": "kos-retention-explain-v1",
                    "path": absolute,
                    "task": evaluation["task"],
                    "file": None,
                    "tree": tree,
                    "disposition": evaluation["disposition"],
                    "reasons": evaluation["reasons"],
                    "report_binding": evaluation["report_binding"],
                    "receipt": evaluation["receipt"],
                }
        raise InputError(f"path is not a scanned file of {task_dir}: {path}")
    return {
        "schema": "kos-retention-explain-v1",
        "path": absolute,
        "task": evaluation["task"],
        "file": row,
        "disposition": evaluation["disposition"],
        "reasons": evaluation["reasons"],
        "report_binding": evaluation["report_binding"],
        "receipt": evaluation["receipt"],
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="kos_retention.py",
        description="Read-only retention plan/dry-run for policy r3.",
    )
    sub = parser.add_subparsers(dest="mode", required=True)

    def common(target: argparse.ArgumentParser) -> None:
        target.add_argument("--root", required=True, help="task workspace root")
        target.add_argument(
            "--git-dir",
            action="append",
            default=[],
            help="repository whose registered worktrees are captured (repeatable)",
        )
        target.add_argument(
            "--ledger",
            default=None,
            help="REPORT_ACK.json (default: <root>/../REPORT_ACK.json)",
        )
        target.add_argument("--cache", default=None, help="append-only hash cache JSONL")
        target.add_argument(
            "--board-file", default=None, help="optional board file naming protected tasks"
        )
        target.add_argument(
            "--max-batch", type=int, default=DEFAULT_MAX_BATCH, help="task batch size"
        )
        target.add_argument(
            "--max-entries", type=int, default=200_000, help="per-task scan entry budget"
        )
        target.add_argument(
            "--tier",
            choices=tuple(GATE_TIERS.keys()),
            default=DEFAULT_GATE_TIER,
            help="adaptive resource gate tier (ADAPTIVE-GATE-028; default: plan)",
        )
        target.add_argument(
            "--sample-interval",
            type=float,
            default=DEFAULT_SAMPLE_INTERVAL_SECONDS,
            help="seconds between consecutive resource samples (default: 30)",
        )
        target.add_argument(
            "--human-auth",
            default=None,
            help="explicit Human authorization JSON required for --tier mutate (T4)",
        )
        target.add_argument(
            "--work-class",
            choices=tuple(WORK_CLASS_GATES.keys()),
            default=DEFAULT_WORK_CLASS,
            help="scheduler work class (metadata lighter, hash/mutate stricter)",
        )
        target.add_argument(
            "--max-pauses",
            type=int,
            default=DEFAULT_MAX_PAUSES,
            help="maximum bounded scheduler pauses before failing closed (default: 0)",
        )
        target.add_argument(
            "--pause-seconds",
            type=float,
            default=DEFAULT_PAUSE_SECONDS,
            help="seconds to sleep during a scheduler pressure pause (default: 0)",
        )
        target.add_argument(
            "--batch-pause-seconds",
            type=float,
            default=DEFAULT_BATCH_PAUSE_SECONDS,
            help="cooldown seconds between consecutive batches (default: 0)",
        )
        target.add_argument(
            "--max-active-tasks",
            type=int,
            default=None,
            help="override maximum active KOS tasks allowed by scheduler gate",
        )
        target.add_argument(
            "--min-cpu-idle-pct",
            type=float,
            default=None,
            help="override minimum CPU idle percent allowed by scheduler gate",
        )
        target.add_argument(
            "--min-free-bytes", type=int, default=None
        )
        target.add_argument(
            "--load-limit",
            type=float,
            default=None,
            help="override tier admit load1 limit per CPU",
        )
        target.add_argument(
            "--max-avail-drop-pct",
            type=float,
            default=None,
            help="override tier max available-bytes drop percent",
        )
        target.add_argument(
            "--max-age-hours", type=float, default=DEFAULT_MAX_AGE_HOURS
        )
        target.add_argument(
            "--workers",
            type=int,
            default=DEFAULT_WORKERS,
            help="read-only scan threads (metadata/I-O bound; 1 disables the pool)",
        )
        target.add_argument(
            "--repo-root",
            default=None,
            help="canonical repository checkout; enables REPO_ROOT/TASK_LOCAL/OWNERSHIP_REGISTRY/"
            "UNKNOWN_BLOCKED worktree path classes",
        )
        target.add_argument(
            "--ownership-registry",
            default=None,
            help="explicit ownership registry JSON (requires --repo-root)",
        )
        target.add_argument(
            "--base-ref",
            default=None,
            help="explicit integration ref that TASK_LOCAL unmerged checks compare against "
            "(required with --repo-root; never defaults to HEAD or origin/main)",
        )
        target.add_argument(
            "--worker-task",
            default=None,
            help="worker task directory; enables frozen-input/report-shape/path-class preflight",
        )
        target.add_argument(
            "--worker-report",
            default=None,
            help="worker terminal report checked by the report-shape preflight",
        )
        target.add_argument(
            "--payload-stats",
            choices=("none", "size"),
            default="none",
            help="measure payload trees (size = full metadata walk, ~64 s on the live root)",
        )

    plan_parser = sub.add_parser("plan", help="read-only plan/dry-run")
    common(plan_parser)
    plan_parser.add_argument("--out", default=None, help="plan JSON path (never overwritten)")

    verify_parser = sub.add_parser("verify-plan", help="read-only re-check of a plan")
    common(verify_parser)
    verify_parser.add_argument("--plan", required=True)

    explain_parser = sub.add_parser("explain", help="read-only explanation of one path")
    common(explain_parser)
    explain_parser.add_argument("--path", required=True)

    sub.add_parser("apply", help="refused: policy r3 authorizes no mutation from this tool")
    sub.add_parser("rollback", help="refused: policy r3 authorizes no mutation from this tool")
    return parser


def options_from(args: argparse.Namespace) -> PlanOptions:
    root = os.path.realpath(args.root)
    ledger = args.ledger or os.path.join(os.path.dirname(root), "REPORT_ACK.json")
    tier = getattr(args, "tier", DEFAULT_GATE_TIER) or DEFAULT_GATE_TIER
    if tier not in GATE_TIERS:
        raise UsageError(f"unknown tier: {tier}")
    spec = GATE_TIERS[tier]
    min_free_bytes = int(spec["min_free_bytes"]) if args.min_free_bytes is None else args.min_free_bytes
    load_limit = float(spec["admit_load1_ratio"]) if args.load_limit is None else args.load_limit
    max_avail_drop_pct = (
        float(spec["max_avail_drop_pct"]) if args.max_avail_drop_pct is None else args.max_avail_drop_pct
    )
    sample_interval = getattr(args, "sample_interval", DEFAULT_SAMPLE_INTERVAL_SECONDS)
    if args.max_batch <= 0:
        raise UsageError("--max-batch must be positive")
    if args.max_entries <= 0:
        raise UsageError("--max-entries must be positive")
    if min_free_bytes < 0 or load_limit <= 0 or max_avail_drop_pct < 0:
        raise UsageError("resource gate options must be non-negative (load limit positive)")
    if sample_interval < 0:
        raise UsageError("--sample-interval must be non-negative")
    if getattr(args, "max_pauses", 0) < 0:
        raise UsageError("--max-pauses must be non-negative")
    if getattr(args, "pause_seconds", 0.0) < 0:
        raise UsageError("--pause-seconds must be non-negative")
    if getattr(args, "batch_pause_seconds", 0.0) < 0:
        raise UsageError("--batch-pause-seconds must be non-negative")
    if args.workers <= 0:
        raise UsageError("--workers must be positive")
    repo_root = getattr(args, "repo_root", None)
    ownership_registry = getattr(args, "ownership_registry", None)
    worker_task = getattr(args, "worker_task", None)
    worker_report = getattr(args, "worker_report", None)
    if ownership_registry and not repo_root:
        raise UsageError("--ownership-registry requires --repo-root")
    if repo_root and not os.path.isdir(repo_root):
        raise UsageError(f"--repo-root is not a directory: {repo_root}")
    if worker_report and not worker_task:
        raise UsageError("--worker-report requires --worker-task")
    if worker_task and not os.path.isdir(worker_task):
        raise UsageError(f"--worker-task is not a directory: {worker_task}")
    base_ref = getattr(args, "base_ref", None)
    base_ref_commit = None
    if repo_root and base_ref is None:
        raise UsageError(
            "--repo-root requires an explicit --base-ref (no fallback to HEAD or origin/main)"
        )
    if base_ref is not None and not repo_root:
        raise UsageError("--base-ref requires --repo-root")
    if base_ref is not None:
        # Resolve once, before any gate, scan or classification, so an unusable base ref
        # always fails closed as a usage error.
        try:
            base_ref_commit = krw.resolve_base_ref(os.path.realpath(repo_root), base_ref)
        except krw.BaseRefError as exc:
            raise UsageError(str(exc)) from exc
    return PlanOptions(
        root=root,
        out=getattr(args, "out", None),
        git_dirs=list(args.git_dir),
        ledger=ledger,
        cache=args.cache,
        max_batch=args.max_batch,
        max_entries=args.max_entries,
        min_free_bytes=min_free_bytes,
        load_limit=load_limit,
        max_avail_drop_pct=max_avail_drop_pct,
        max_age_hours=args.max_age_hours,
        board_file=args.board_file,
        workers=args.workers,
        payload_stats=args.payload_stats == "size",
        tier=tier,
        sample_interval=sample_interval,
        human_auth=getattr(args, "human_auth", None),
        work_class=getattr(args, "work_class", DEFAULT_WORK_CLASS),
        max_pauses=getattr(args, "max_pauses", DEFAULT_MAX_PAUSES),
        pause_seconds=getattr(args, "pause_seconds", DEFAULT_PAUSE_SECONDS),
        batch_pause_seconds=getattr(args, "batch_pause_seconds", DEFAULT_BATCH_PAUSE_SECONDS),
        max_active_tasks=getattr(args, "max_active_tasks", None),
        min_cpu_idle_pct=getattr(args, "min_cpu_idle_pct", None),
        repo_root=os.path.realpath(repo_root) if repo_root else None,
        ownership_registry=ownership_registry,
        worker_task=worker_task,
        worker_report=worker_report,
        base_ref=base_ref,
        base_ref_commit=base_ref_commit,
    )


def main(argv: list[str] | None = None, stdout: Any = None) -> int:
    parser = build_parser()
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        # argparse exits 0 for --help and 2 for bad usage; the kit convention is 64.
        code = int(exc.code or 0)
        return EXIT_OK if code == 0 else EXIT_USAGE
    try:
        if args.mode in ("apply", "rollback"):
            # Policy r3: mutation is never authorized by this tool.
            code = "APPLY_NOT_AUTHORIZED" if args.mode == "apply" else "ROLLBACK_NOT_AUTHORIZED"
            sys.stdout.write(
                canonical_json(
                    {
                        "schema": SCHEMA,
                        "policy_version": POLICY_VERSION,
                        "status": "refused",
                        "exit_code": EXIT_BLOCKED,
                        "reason": code,
                    }
                )
                + "\n"
            )
            return EXIT_BLOCKED
        options = options_from(args)
        if args.mode == "plan":
            plan = build_plan(options)
            preflight = plan.get("worker_preflight") or {}
            if preflight.get("decision") == "refused":
                # No plan file is emitted when the worker preflight refuses.
                sys.stdout.write(json.dumps(plan, indent=2, sort_keys=True) + "\n")
                return int(plan["exit_code"])
            write_plan(plan, options.out)
            return int(plan["exit_code"])
        if args.mode == "verify-plan":
            options.out = None
            result = verify_plan(args.plan, options.root, options)
            sys.stdout.write(canonical_json(result) + "\n")
            return int(result["exit_code"])
        if args.mode == "explain":
            result = explain(args.path, options)
            sys.stdout.write(canonical_json(result) + "\n")
            return EXIT_OK
    except UsageError as exc:
        sys.stderr.write(f"kos-retention: {exc}\n")
        return EXIT_USAGE
    except StopBlocked as exc:
        sys.stderr.write(
            canonical_json(
                {
                    "schema": SCHEMA,
                    "policy_version": POLICY_VERSION,
                    "status": "blocked",
                    "exit_code": EXIT_BLOCKED,
                    "blockers": [
                        {
                            "code": exc.code,
                            "detail": exc.detail,
                            **exc.fields,
                        }
                    ],
                }
            )
            + "\n"
        )
        return EXIT_BLOCKED
    except (InputError, kps.PathSafetyError, OSError) as exc:
        sys.stderr.write(
            canonical_json(
                {
                    "schema": SCHEMA,
                    "policy_version": POLICY_VERSION,
                    "status": "blocked",
                    "exit_code": EXIT_BLOCKED,
                    "blockers": [{"code": "UNKNOWN_REFERENCE", "detail": str(exc)}],
                }
            )
            + "\n"
        )
        return EXIT_BLOCKED
    return EXIT_USAGE


if __name__ == "__main__":
    sys.exit(main())
