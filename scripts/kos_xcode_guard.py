#!/usr/bin/env python3
"""Offline-testable Xcode build policy, supervisor, CAS metrics parser, and receipt guard for KOS kit."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import signal
import subprocess
import sys
import time
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple
import uuid

REQUIRED_CACHE_SETTINGS: Tuple[str, ...] = (
    "COMPILATION_CACHE_ENABLE_CACHING=YES",
    "COMPILATION_CACHE_KEEP_CAS_DIRECTORY=YES",
    "SWIFT_ENABLE_PREFIX_MAPPING=YES",
    "SWIFT_ENABLE_PROJECT_PREFIX_MAPPING=YES",
)
CAS_PATH_KEY = "COMPILATION_CACHE_CAS_PATH"
OVERRIDE_FORBIDDEN_KEYS = {
    "COMPILATION_CACHE_ENABLE_CACHING",
    "COMPILATION_CACHE_CAS_PATH",
    "COMPILATION_CACHE_KEEP_CAS_DIRECTORY",
    "SWIFT_ENABLE_PREFIX_MAPPING",
    "SWIFT_ENABLE_PROJECT_PREFIX_MAPPING",
    "-derivedDataPath",
}
BUILD_INTENT_TYPES = ("xcodebuild", "xcode_test")
ALL_INTENT_TYPES = ("none", "xcodebuild", "xcode_test")
CAS_METRICS_RE = re.compile(
    r"CompilationCacheMetrics\s*\n\s*note:\s*(\d+)\s+hits\s*/\s*(\d+)\s+cacheable tasks\s*\((\d+)%\)"
)


class GuardError(Exception):
    def __init__(self, code: str, detail: str = "") -> None:
        super().__init__(code)
        self.code = code
        self.detail = detail


@dataclass(frozen=True)
class XcodeGuardConfig:
    task_id: str
    run_nonce: str
    claim_id: str
    cas_path: str
    derived_data_path: str
    scheme: str
    destination: str
    project_or_workspace_args: Tuple[str, ...] = ()
    extra_args: Tuple[str, ...] = ()
    no_vendor_mutation: bool = True
    min_free_gib: float = 15.0
    max_private_dd_bytes: int = 4 * 1024 * 1024 * 1024
    timeout_sec: float = 600.0
    poll_interval_sec: float = 0.5


def canonical_settings(cas_path: str) -> List[str]:
    if not cas_path:
        raise GuardError("MISSING_CAS_PATH", "cas_path must be non-empty")
    return [
        "COMPILATION_CACHE_ENABLE_CACHING=YES",
        f"{CAS_PATH_KEY}={cas_path}",
        "COMPILATION_CACHE_KEEP_CAS_DIRECTORY=YES",
        "SWIFT_ENABLE_PREFIX_MAPPING=YES",
        "SWIFT_ENABLE_PROJECT_PREFIX_MAPPING=YES",
    ]


def resolve_build_root(start_path: Path, explicit_scratch_root: Optional[Path] = None) -> Dict[str, str]:
    """Resolve canonical Git worktree root (even from nested package/project) or explicit isolated scratch root."""
    probe = start_path if start_path.is_dir() else start_path.parent
    proc = subprocess.run(
        ["git", "-C", str(probe), "rev-parse", "--show-toplevel"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        check=False,
    )
    if proc.returncode == 0 and proc.stdout.strip():
        return {"kind": "git_worktree", "root": os.path.realpath(proc.stdout.strip())}
    if explicit_scratch_root is not None:
        return {"kind": "isolated_scratch", "root": os.path.realpath(str(explicit_scratch_root))}
    return {"kind": "isolated_scratch", "root": os.path.realpath(str(probe))}


def derive_disjoint_dd_path(
    resolved_root: Path,
    dd_base_dir: Path,
    run_nonce: Optional[str] = None,
) -> Path:
    """Derive a stable disjoint DerivedData path per canonical root (plus optional run_nonce isolation)."""
    canonical = os.path.realpath(str(resolved_root))
    digest = hashlib.sha256(canonical.encode("utf-8")).hexdigest()[:12]
    root_dd = dd_base_dir / f"dd-{digest}"
    return root_dd / run_nonce if run_nonce else root_dd


class DerivedDataLease:
    """Exclusive non-blocking lockfile lease for a shared per-root DerivedData directory."""

    def __init__(self, dd_path: Path) -> None:
        self.lock_path = dd_path.parent / f".{dd_path.name}.lock"
        self._fd: Optional[int] = None

    def acquire(self) -> None:
        self.lock_path.parent.mkdir(parents=True, exist_ok=True)
        fd = os.open(str(self.lock_path), os.O_CREAT | os.O_RDWR, 0o644)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            os.close(fd)
            raise GuardError("DD_LEASE_BUSY", f"DerivedData locked: {self.lock_path}") from exc
        self._fd = fd

    def release(self) -> None:
        if self._fd is not None:
            try:
                fcntl.flock(self._fd, fcntl.LOCK_UN)
            finally:
                os.close(self._fd)
                self._fd = None


def resolve_shared_cas_path(
    cas_root: Path,
    resolved_root: Path,
    trusted_roots: Sequence[Path],
) -> str:
    """Ensure shared CAS is only used for trusted canonical roots."""
    real_target = os.path.realpath(str(resolved_root))
    for tr in trusted_roots:
        real_tr = os.path.realpath(str(tr))
        if real_target == real_tr or real_target.startswith(real_tr + os.sep):
            return os.path.realpath(str(cas_root))
    raise GuardError("UNTRUSTED_CAS_ROOT", f"Root {real_target} is not in trusted_roots")


def parse_cas_metrics(log_text: str, log_sha256: Optional[str] = None) -> Dict[str, Any]:
    """Parse real Xcode CompilationCacheMetrics (`132 hits / 159 cacheable tasks (83%)`); UNKNOWN when absent."""
    matches = CAS_METRICS_RE.findall(log_text)
    if not matches:
        return {
            "status": "UNKNOWN",
            "hits": None,
            "total": None,
            "misses": None,
            "hit_rate_pct": None,
            "log_sha256": log_sha256,
        }
    hits_s, total_s, pct_s = matches[-1]
    hits = int(hits_s)
    total = int(total_s)
    return {
        "status": "PARSED",
        "hits": hits,
        "total": total,
        "misses": max(0, total - hits),
        "hit_rate_pct": int(pct_s),
        "log_sha256": log_sha256,
    }


def inspect_compiler_prefix_mapping(
    log_text: str,
    worktree_root: str,
    derived_data_path: str,
) -> Dict[str, Any]:
    """Verify actual compiler prefix-mapping flags in xcodebuild log separately from requested build settings."""
    normalized = log_text.replace("\\=", "=")
    has_sdk = "-scanner-prefix-map-sdk" in normalized
    has_toolchain = "-scanner-prefix-map-toolchain" in normalized
    real_root = os.path.realpath(worktree_root)
    real_dd = os.path.realpath(derived_data_path)
    has_src = (
        f"-scanner-prefix-map {worktree_root}=/^src" in normalized
        or f"-scanner-prefix-map {real_root}=/^src" in normalized
    )
    has_derived = (
        f"-scanner-prefix-map {derived_data_path}" in normalized
        or f"-scanner-prefix-map {real_dd}" in normalized
    )
    preserves_filepath = "-file-prefix-map" not in normalized
    verified = has_sdk and has_toolchain and has_src and has_derived and preserves_filepath
    return {
        "verified": verified,
        "sdk_mapped": has_sdk,
        "toolchain_mapped": has_toolchain,
        "worktree_root_mapped": has_src,
        "derived_data_mapped": has_derived,
        "preserves_filepath_resources": preserves_filepath,
    }


def validate_no_override_args(extra_args: Sequence[str]) -> None:
    for arg in extra_args:
        key = arg.split("=", 1)[0].strip()
        if key in OVERRIDE_FORBIDDEN_KEYS or arg.strip() in OVERRIDE_FORBIDDEN_KEYS:
            raise GuardError("OVERRIDE_ATTEMPT_REJECTED", f"Caller cannot override {arg}")


def build_xcodebuild_argv(cfg: XcodeGuardConfig, action_args: Sequence[str]) -> List[str]:
    if not cfg.derived_data_path:
        raise GuardError("MISSING_PRIVATE_DD", "derived_data_path is required")
    validate_no_override_args(cfg.extra_args)
    argv: List[str] = ["xcodebuild"]
    argv.extend(cfg.project_or_workspace_args)
    argv.extend([
        "-scheme",
        cfg.scheme,
        "-destination",
        cfg.destination,
        "-derivedDataPath",
        cfg.derived_data_path,
    ])
    argv.extend(canonical_settings(cfg.cas_path))
    argv.extend(cfg.extra_args)
    argv.extend(action_args)
    return argv


def default_free_gib(path: Path) -> float:
    probe = path if path.exists() else path.parent
    while not probe.exists() and probe != probe.parent:
        probe = probe.parent
    st = os.statvfs(str(probe))
    return (st.f_bavail * st.f_frsize) / (1024.0 ** 3)


def default_dir_bytes(path: Path) -> int:
    if not path.exists():
        return 0
    total = 0
    for p in path.rglob("*"):
        if p.is_file() and not p.is_symlink():
            total += p.stat().st_size
    return total


def _terminate_process_group(pid: int) -> None:
    try:
        pgid = os.getpgid(pid)
        os.killpg(pgid, signal.SIGTERM)
    except ProcessLookupError:
        return
    deadline = time.monotonic() + 2.0
    while time.monotonic() < deadline:
        try:
            pid_done, _ = os.waitpid(pid, os.WNOHANG)
            if pid_done == pid:
                return
        except ChildProcessError:
            return
        time.sleep(0.05)
    try:
        pgid = os.getpgid(pid)
        os.killpg(pgid, signal.SIGKILL)
    except ProcessLookupError:
        pass


def run_supervised_phase(
    cmd: Sequence[str],
    cwd: Path,
    dd_path: Path,
    free_probe_path: Path,
    min_free_gib: float,
    max_private_dd_bytes: int,
    timeout_sec: float,
    poll_interval_sec: float = 0.2,
    free_gib_fn: Callable[[Path], float] = default_free_gib,
    dir_bytes_fn: Callable[[Path], int] = default_dir_bytes,
    env: Optional[Dict[str, str]] = None,
) -> Dict[str, Any]:
    """Run one build/test phase synchronously while supervising its owned process group."""
    proc = subprocess.Popen(
        list(cmd),
        cwd=str(cwd),
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        start_new_session=True,
    )
    min_free = free_gib_fn(free_probe_path)
    peak_dd_bytes = dir_bytes_fn(dd_path)
    samples = 0
    stop_reason: Optional[str] = None
    consecutive_floor_breaches = 0
    deadline = time.monotonic() + timeout_sec

    while proc.poll() is None:
        samples += 1
        cur_free = free_gib_fn(free_probe_path)
        cur_dd = dir_bytes_fn(dd_path)
        min_free = min(min_free, cur_free)
        peak_dd_bytes = max(peak_dd_bytes, cur_dd)

        if cur_dd > max_private_dd_bytes:
            stop_reason = f"private_dd_exceeded:{cur_dd}>{max_private_dd_bytes}"
            _terminate_process_group(proc.pid)
            break

        if cur_free < min_free_gib:
            consecutive_floor_breaches += 1
            if consecutive_floor_breaches >= 2:
                stop_reason = f"disk_floor_breached:{cur_free:.3f}<{min_free_gib:.3f}"
                _terminate_process_group(proc.pid)
                break
        else:
            consecutive_floor_breaches = 0

        if time.monotonic() > deadline:
            stop_reason = f"timeout_exceeded:{timeout_sec}"
            _terminate_process_group(proc.pid)
            break
        time.sleep(poll_interval_sec)

    stdout, stderr = proc.communicate()
    if stop_reason is None:
        end_free = free_gib_fn(free_probe_path)
        end_dd = dir_bytes_fn(dd_path)
        min_free = min(min_free, end_free)
        peak_dd_bytes = max(peak_dd_bytes, end_dd)
        if end_dd > max_private_dd_bytes:
            stop_reason = f"private_dd_exceeded_post:{end_dd}>{max_private_dd_bytes}"

    return {
        "returncode": proc.returncode if proc.returncode is not None else -1,
        "stdout": stdout,
        "stderr": stderr,
        "min_free_gib": round(min_free, 3),
        "peak_private_dd_bytes": int(peak_dd_bytes),
        "samples": samples,
        "stop_reason": stop_reason,
    }


def compute_receipt_digest(receipt: Dict[str, Any]) -> str:
    payload = {k: v for k, v in receipt.items() if k != "receipt_sha256"}
    raw = json.dumps(payload, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def run_guarded_phases(
    cfg: XcodeGuardConfig,
    phases: Sequence[Tuple[str, Sequence[str]]],
    cwd: Path,
    receipt_path: Path,
    log_path: Optional[Path] = None,
    free_gib_fn: Callable[[Path], float] = default_free_gib,
    dir_bytes_fn: Callable[[Path], int] = default_dir_bytes,
    command_prefix: Sequence[str] = (),
) -> Dict[str, Any]:
    """Execute phases sequentially; stop immediately on failure or watchdog abort with no later phase."""
    cas_dir = Path(cfg.cas_path)
    dd_dir = Path(cfg.derived_data_path)
    cas_before = dir_bytes_fn(cas_dir) if cas_dir.exists() else None
    resolved = resolve_build_root(cwd)

    phases_executed: List[Dict[str, Any]] = []
    phases_skipped: List[str] = []
    overall_stop: Optional[str] = None
    min_free = free_gib_fn(dd_dir)
    peak_dd = 0
    total_samples = 0
    combined_log: List[str] = []

    for idx, (phase_name, action_args) in enumerate(phases):
        argv = list(command_prefix) + build_xcodebuild_argv(cfg, action_args)
        res = run_supervised_phase(
            argv,
            cwd=cwd,
            dd_path=dd_dir,
            free_probe_path=dd_dir,
            min_free_gib=cfg.min_free_gib,
            max_private_dd_bytes=cfg.max_private_dd_bytes,
            timeout_sec=cfg.timeout_sec,
            poll_interval_sec=cfg.poll_interval_sec,
            free_gib_fn=free_gib_fn,
            dir_bytes_fn=dir_bytes_fn,
        )
        combined_log.append(res["stdout"])
        combined_log.append(res["stderr"])
        min_free = min(min_free, res["min_free_gib"])
        peak_dd = max(peak_dd, res["peak_private_dd_bytes"])
        total_samples += res["samples"]
        phases_executed.append({
            "phase": phase_name,
            "returncode": res["returncode"],
            "stop_reason": res["stop_reason"],
            "argv": argv,
        })
        if res["stop_reason"] is not None or res["returncode"] != 0:
            overall_stop = res["stop_reason"] or f"phase_failed:{phase_name}:{res['returncode']}"
            phases_skipped = [name for name, _ in phases[idx + 1 :]]
            break

    log_text = "\n".join(combined_log)
    log_sha256 = hashlib.sha256(log_text.encode("utf-8")).hexdigest()
    if log_path is not None:
        log_path.parent.mkdir(parents=True, exist_ok=True)
        log_path.write_text(log_text, encoding="utf-8")

    cas_after = dir_bytes_fn(cas_dir) if cas_dir.exists() else None
    if cas_before is None or cas_after is None:
        cas_activity = "UNKNOWN"
    elif cas_after > cas_before:
        cas_activity = "CONFIRMED_WRITTEN"
    else:
        cas_activity = "NO_CHANGE"

    cas_metrics = parse_cas_metrics(log_text, log_sha256=log_sha256)
    prefix_mapping = inspect_compiler_prefix_mapping(log_text, resolved["root"], cfg.derived_data_path)

    receipt: Dict[str, Any] = {
        "schema_version": 2,
        "task_id": cfg.task_id,
        "run_nonce": cfg.run_nonce,
        "claim_id": cfg.claim_id,
        "status": "PASSED" if overall_stop is None else "FAILED",
        "stop_reason": overall_stop,
        "resolved_root": resolved,
        "derived_data_path": cfg.derived_data_path,
        "cas_path": cfg.cas_path,
        "effective_settings": canonical_settings(cfg.cas_path),
        "cas_activity": cas_activity,
        "cas_hits": cas_metrics["hits"] if cas_metrics["status"] == "PARSED" else "UNKNOWN",
        "cas_metrics": cas_metrics,
        "compiler_prefix_mapping": prefix_mapping,
        "log_sha256": log_sha256,
        "no_vendor_mutation": cfg.no_vendor_mutation,
        "phases_executed": phases_executed,
        "phases_skipped_after_stop": phases_skipped,
        "watchdog": {
            "min_free_gib": round(min_free, 3),
            "peak_private_dd_bytes": int(peak_dd),
            "samples": total_samples,
        },
    }
    receipt["receipt_sha256"] = compute_receipt_digest(receipt)
    receipt_path.parent.mkdir(parents=True, exist_ok=True)
    receipt_path.write_text(json.dumps(receipt, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return receipt


def _parse_kv_settings(settings: Any) -> Tuple[Optional[Dict[str, str]], Optional[str]]:
    if not isinstance(settings, list):
        return (None, "effective_settings_not_list")
    kv: Dict[str, str] = {}
    for item in settings:
        if not isinstance(item, str) or "=" not in item:
            return (None, "malformed_effective_setting")
        k, v = item.split("=", 1)
        if k in kv:
            return (None, f"duplicate_effective_setting:{k}")
        kv[k] = v
    return (kv, None)


def validate_task_private_dd_path(task_dir: str, derived_data_path: str) -> str:
    real_task = os.path.realpath(task_dir)
    real_dd = os.path.realpath(derived_data_path)
    try:
        common = os.path.commonpath([real_task, real_dd])
    except ValueError as exc:
        raise GuardError("INVALID_DERIVED_DATA_PATH", f"DerivedData outside task dir: {derived_data_path}") from exc
    if common != real_task or real_dd == real_task:
        raise GuardError(
            "INVALID_DERIVED_DATA_PATH",
            f"DerivedData must be strictly inside task dir ({real_task}): {derived_data_path}",
        )
    return real_dd


def _validate_phase_argv(
    argv: Any,
    expected_map: Optional[Dict[str, str]],
    expected_dd_path: str,
) -> str:
    """H6: the phase argv must map settings exactly, not merely contain them.

    Every canonical setting appears once with its expected value; no forbidden
    override key may repeat or appear with an unexpected value. A canonical set
    plus one conflicting override is refused. Returns "" when valid.
    """
    if not isinstance(argv, list):
        return "phase_argv_not_a_list"
    occurrences: Dict[str, List[str]] = {}
    dd_values: List[Any] = []
    i = 0
    while i < len(argv):
        tok = argv[i]
        if not isinstance(tok, str):
            return "phase_argv_non_string"
        if tok == "-derivedDataPath":
            if i + 1 >= len(argv):
                return "phase_argv_missing_dd"
            dd_values.append(argv[i + 1])
            i += 2
            continue
        if tok.startswith("-derivedDataPath="):
            dd_values.append(tok.split("=", 1)[1])
        elif "=" in tok:
            key, value = tok.split("=", 1)
            occurrences.setdefault(key, []).append(value)
        i += 1
    for key, value in (expected_map or {}).items():
        if occurrences.get(key) != [value]:
            return "phase_argv_canonical_setting_not_exact"
    # Any forbidden override key outside the canonical map, or repeated, is a
    # conflicting override even when the canonical settings are all present.
    for key in OVERRIDE_FORBIDDEN_KEYS:
        if key == "-derivedDataPath":
            continue
        values = occurrences.get(key)
        if values is not None and (key not in (expected_map or {}) or len(values) != 1):
            return "phase_argv_forbidden_override"
    if dd_values != [expected_dd_path]:
        return "phase_argv_missing_dd"
    return ""


def validate_build_receipt(
    receipt_path: Path,
    expected_task_id: str,
    expected_run_nonce: str,
    expected_claim_id: Optional[str],
    expected_dd_path: str,
    expected_cas_path: str,
    require_log_sha256: Optional[str] = None,
    expected_intent_type: Optional[str] = None,
    require_prefix_mapping: bool = False,
) -> Tuple[bool, List[str]]:
    reasons: List[str] = []
    if not receipt_path.is_file():
        return (False, [f"missing_receipt:{receipt_path}"])
    try:
        data = json.loads(receipt_path.read_text(encoding="utf-8"))
    except Exception:
        return (False, ["malformed_receipt_json"])
    if not isinstance(data, dict):
        return (False, ["non_dict_receipt"])

    if data.get("schema_version") != 2:
        reasons.append(f"invalid_schema_version:{data.get('schema_version')}")
    if data.get("receipt_sha256") != compute_receipt_digest(data):
        reasons.append("receipt_digest_mismatch")
    if data.get("task_id") != expected_task_id:
        reasons.append(f"wrong_task_id:{data.get('task_id')}")
    if data.get("run_nonce") != expected_run_nonce:
        reasons.append(f"stale_or_replayed_nonce:{data.get('run_nonce')}")
    if expected_claim_id and data.get("claim_id") != expected_claim_id:
        reasons.append(f"wrong_claim_id:{data.get('claim_id')}")
    if data.get("status") != "PASSED":
        reasons.append(f"receipt_status:{data.get('status')}")
    if data.get("derived_data_path") != expected_dd_path:
        reasons.append("derived_data_path_mismatch")
    if data.get("cas_path") != expected_cas_path:
        reasons.append("cas_path_mismatch")
    if data.get("no_vendor_mutation") is not True:
        reasons.append("vendor_mutation_not_verified")
    if data.get("cas_activity") not in ("CONFIRMED_WRITTEN", "NO_CHANGE", "UNKNOWN"):
        reasons.append(f"invalid_cas_activity:{data.get('cas_activity')}")

    log_digest = data.get("log_sha256")
    if not isinstance(log_digest, str) or not re.fullmatch(r"[0-9a-f]{64}", log_digest):
        reasons.append("missing_or_invalid_log_sha256")
    elif require_log_sha256 and log_digest != require_log_sha256:
        reasons.append("log_sha256_mismatch")

    cas_metrics = data.get("cas_metrics")
    if isinstance(cas_metrics, dict):
        if cas_metrics.get("status") == "UNKNOWN" and data.get("cas_hits") != "UNKNOWN":
            reasons.append(f"inferred_cas_hits_without_metrics:{data.get('cas_hits')}")
        if cas_metrics.get("status") == "PARSED":
            if data.get("cas_hits") != cas_metrics.get("hits"):
                reasons.append("cas_hits_metrics_mismatch")
            if isinstance(log_digest, str) and cas_metrics.get("log_sha256") != log_digest:
                reasons.append("cas_metrics_log_sha256_mismatch")
    elif data.get("cas_hits") != "UNKNOWN":
        reasons.append(f"invalid_cas_hits_claim:{data.get('cas_hits')}")

    if require_prefix_mapping:
        pm = data.get("compiler_prefix_mapping")
        if not isinstance(pm, dict) or pm.get("verified") is not True:
            reasons.append("prefix_mapping_not_verified")

    eff_map, eff_err = _parse_kv_settings(data.get("effective_settings"))
    expected_eff = canonical_settings(expected_cas_path)
    expected_map, _ = _parse_kv_settings(expected_eff)
    if eff_err is not None:
        reasons.append(eff_err)
    elif eff_map != expected_map:
        missing = [k for k in (expected_map or {}) if k not in (eff_map or {}) or eff_map[k] != expected_map[k]]
        extra = [k for k in (eff_map or {}) if k not in (expected_map or {})]
        if missing:
            reasons.append("missing_required_cache_or_prefix_settings")
        if extra:
            reasons.append(f"conflicting_or_extra_settings:{','.join(sorted(extra))}")

    phases = data.get("phases_executed")
    skipped = data.get("phases_skipped_after_stop")
    if not isinstance(phases, list) or not phases:
        reasons.append("no_phases_executed")
    else:
        executed_names: List[str] = []
        for idx, ph in enumerate(phases):
            if not isinstance(ph, dict):
                reasons.append(f"malformed_phase_{idx}")
                continue
            executed_names.append(str(ph.get("phase", "")))
            if ph.get("returncode") != 0 or ph.get("stop_reason") is not None:
                reasons.append(f"phase_failed_or_stopped:{ph.get('phase')}")
            argv = ph.get("argv")
            argv_reason = _validate_phase_argv(argv, expected_map, expected_dd_path)
            if argv_reason:
                reasons.append(f"{argv_reason}:{ph.get('phase')}")
        if expected_intent_type == "xcodebuild" and "build" not in executed_names:
            reasons.append("missing_required_build_phase")
        elif expected_intent_type == "xcode_test" and executed_names != ["build", "test"]:
            reasons.append(f"missing_required_test_phases:{executed_names}")
    if skipped != []:
        reasons.append("phases_skipped_after_stop_nonempty")

    return (len(reasons) == 0, reasons)


def generate_entry_script(
    entry_path: Path,
    task_dir: Path,
) -> Path:
    """Generate a claim-bound runnable entry script safely quoting paths with spaces."""
    entry_path.parent.mkdir(parents=True, exist_ok=True)
    guard_script = Path(__file__).resolve()
    lines = [
        "#!/usr/bin/env bash",
        "set -euo pipefail",
        f"exec python3 {shlex.quote(str(guard_script))} run --task-dir {shlex.quote(str(task_dir))} \"$@\"",
    ]
    entry_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    os.chmod(entry_path, 0o755)
    return entry_path


def make_build_intent(
    intent_type: str,
    task_dir: str,
    task_id: str,
    cas_path: Optional[str] = None,
    derived_data_path: Optional[str] = None,
    scheme: Optional[str] = None,
    destination: Optional[str] = None,
) -> Dict[str, Any]:
    if intent_type not in ALL_INTENT_TYPES:
        raise GuardError("INVALID_BUILD_INTENT", f"Unsupported intent: {intent_type}")
    if intent_type == "none":
        return {"type": "none"}
    if not cas_path or not derived_data_path or not scheme or not destination:
        raise GuardError("MISSING_BUILD_PARAMS", "cas_path, derived_data_path, scheme, destination required")
    validate_task_private_dd_path(task_dir, derived_data_path)
    if os.path.realpath(cas_path) == os.path.realpath(derived_data_path):
        raise GuardError("INVALID_CAS_PATH", "cas_path must not equal derived_data_path")
    run_nonce = f"{task_id}-{uuid.uuid4().hex[:10]}"
    td = Path(task_dir)
    entry_path = td / "scratch" / f"run-{run_nonce}.sh"
    receipt_path = td / "scratch" / f"receipt-{run_nonce}.json"
    generate_entry_script(entry_path, td)
    return {
        "type": intent_type,
        "run_nonce": run_nonce,
        "cas_path": cas_path,
        "derived_data_path": derived_data_path,
        "scheme": scheme,
        "destination": destination,
        "settings": canonical_settings(cas_path),
        "entry_script_path": str(entry_path),
        "receipt_path": str(receipt_path),
    }


def detect_undeclared_build_evidence(task_dir: Path, report_text: str = "") -> List[str]:
    """Detect build evidence in scratch/report when a task declared build_intent=none."""
    findings: List[str] = []
    scratch = task_dir / "scratch"
    if scratch.is_dir():
        for pat in ("receipt-*.json", "*.xcresult"):
            if any(scratch.rglob(pat)):
                findings.append(f"scratch_contains:{pat}")
    for tok in ("CompilationCacheMetrics", "build-for-testing", "test-without-building", "xcodebuild"):
        if tok in report_text:
            findings.append(f"report_mentions:{tok}")
    return findings


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="KOS Xcode build policy guard")
    sub = parser.add_subparsers(dest="cmd", required=True)
    p_vc = sub.add_parser("verify-config")
    p_vc.add_argument("--task-dir", required=True)
    p_run = sub.add_parser("run")
    p_run.add_argument("--task-dir", required=True)
    p_run.add_argument("--cwd", default=None)
    p_run.add_argument("--log-path", default=None)
    p_run.add_argument("--command-prefix", action="append", default=[])
    args = parser.parse_args(argv)
    cur_path = Path(args.task_dir) / "CURRENT.json"
    if not cur_path.is_file():
        print(f"MISSING CURRENT.json: {cur_path}", file=sys.stderr)
        return 2
    cur = json.loads(cur_path.read_text(encoding="utf-8"))
    if args.cmd == "verify-config":
        print(json.dumps({"task_id": cur.get("task_id"), "build_intent": cur.get("build_intent")}, ensure_ascii=False))
        return 0
    if args.cmd == "run":
        if cur.get("state") != "CLAIMED" or not cur.get("claim_id"):
            print(f"DENIED: CURRENT.json must be CLAIMED with active claim_id (state={cur.get('state')})", file=sys.stderr)
            return 4
        bi = cur.get("build_intent")
        if not isinstance(bi, dict) or bi.get("type") not in BUILD_INTENT_TYPES:
            print("DENIED: build_intent must be xcodebuild or xcode_test", file=sys.stderr)
            return 2
        intent_type = bi["type"]
        phases: List[Tuple[str, Sequence[str]]] = (
            [("build", ("build",))]
            if intent_type == "xcodebuild"
            else [("build", ("build-for-testing",)), ("test", ("test-without-building",))]
        )
        cfg = XcodeGuardConfig(
            task_id=str(cur.get("task_id", "")),
            run_nonce=str(bi.get("run_nonce", "")),
            claim_id=str(cur.get("claim_id", "")),
            cas_path=str(bi.get("cas_path", "")),
            derived_data_path=str(bi.get("derived_data_path", "")),
            scheme=str(bi.get("scheme", "")),
            destination=str(bi.get("destination", "")),
        )
        cwd = Path(args.cwd) if args.cwd else Path(args.task_dir)
        receipt_path = Path(bi["receipt_path"])
        log_path = Path(args.log_path) if args.log_path else Path(args.task_dir) / "scratch" / f"xcodebuild-{cfg.run_nonce}.log"
        receipt = run_guarded_phases(
            cfg,
            phases=phases,
            cwd=cwd,
            receipt_path=receipt_path,
            log_path=log_path,
            command_prefix=tuple(args.command_prefix),
        )
        print(json.dumps({"status": receipt["status"], "receipt_path": str(receipt_path), "claim_id": cfg.claim_id}, ensure_ascii=False))
        return 0 if receipt["status"] == "PASSED" else 1
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
