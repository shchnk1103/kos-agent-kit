#!/usr/bin/env python3
"""KOS-KIT-CLEANUP-TRIAL-523: reversible move-to-trash, whitelist hard-stop, JSONL audit.

Design source: KOS-KIT-CLEANUP-TRIAL-523 / audit-r1 design (cleanup-trial-design-523.md).

Safety contract
---------------
- The only mutation the automatic path may perform is ONE same-volume, no-overwrite
  ``os.rename`` of a whitelisted, registered disposable root into a project-private
  trash root. There is no permanent-delete subcommand and no disable switch.
- Every refusal exits 2 with ``moved_count=0`` / ``moved_bytes=0`` and appends a
  ``refusal`` record to ``cleanup-audit.jsonl`` (``kos.cleanup_audit.v1``).
  Exit 3 is reserved for an honest partial move.
- ``no_independent_authority`` from 520 r4 is never relaxed: the same-UID authority
  gate still fails closed. ``allow_test_same_uid`` is a keyword-only unit-test
  parameter (never parseable from argv or environment).
- The audit log is observability evidence only, never a trust root.

Subcommands: register, preview, move, restore, verify-log.
"""
from __future__ import annotations

import argparse
import datetime as dt
import errno
import hashlib
import json
import os
import re
import shlex
import stat
import sys
import uuid
from pathlib import Path
from typing import Any

_SCRIPTS_DIR = str(Path(__file__).resolve().parent)
if _SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, _SCRIPTS_DIR)

import kos_authority  # noqa: E402

WHITELIST_SCHEMA = "kos.cleanup_whitelist.v1"
AUDIT_SCHEMA = "kos.cleanup_audit.v1"
PREVIEW_SCHEMA = "kos.cleanup_preview.v1"
RECEIPT_SCHEMA = "kos.cleanup_receipt.v1"

WHITELIST_FILENAME = "cleanup-whitelist.v1.json"
AUDIT_FILENAME = "cleanup-audit.jsonl"
ITEMS_DIRNAME = "items"
RESTORE_DIRNAME = "restore"
LOCKS_DIRNAME = "locks"
PREVIEWS_DIRNAME = "previews"
TRASH_DIRNAME = ".kos-trash-523"

# Test-only trash-root override: honoured only when BOTH variables are set, so a
# normal invocation can never redirect the trash root through a stray env var.
TRASH_DIR_ENV = "KOS_CLEANUP_TRASH_DIR"
TRASH_TEST_ENV = "KOS_CLEANUP_TRASH_TEST_MODE"

RETENTION_DAYS = 14
PREVIEW_MAX_AGE_SECONDS = 300
DEFAULT_MAX_ENTRIES = 50_000
DEFAULT_MAX_DEPTH = 32
DEFAULT_MAX_BYTES = 100 * 1024 * 1024

PROTECTED_NAMES = frozenset({
    "CURRENT.json",
    "BOARD.md",
    "instructions",
    "reports",
    "checkpoints.json",
    ".kos-retain",
})

_SAFE_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$")
_CONTROL_NAMES = {"\n": "\\n", "\r": "\\r", "\t": "\\t", "\\": "\\\\"}


# --------------------------------------------------------------------- small utils

def _now() -> dt.datetime:
    return dt.datetime.now(dt.timezone.utc).astimezone()


def _now_iso() -> str:
    return _now().isoformat(timespec="seconds")


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _escape_control(text: str) -> str:
    """Escape control bytes and backslash so a filename can never forge a log line."""
    out: list[str] = []
    for ch in text:
        if ch in _CONTROL_NAMES:
            out.append(_CONTROL_NAMES[ch])
        elif ord(ch) < 0x20 or 0x7F <= ord(ch) <= 0x9F:
            out.append("\\x%02x" % ord(ch))
        else:
            out.append(ch)
    return "".join(out)


def _sanitize(value: Any) -> Any:
    if isinstance(value, str):
        return _escape_control(value)
    if isinstance(value, dict):
        return {str(k): _sanitize(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_sanitize(v) for v in value]
    return value


def _is_within(child: Path, parent: Path) -> bool:
    try:
        child.relative_to(parent)
        return True
    except ValueError:
        return False


def _real(path: Path | str) -> Path:
    return Path(os.path.realpath(str(path)))


def _resolve_trash_root(environment: dict[str, str] | None = None) -> Path:
    env = os.environ if environment is None else environment
    if env.get(TRASH_TEST_ENV) == "1" and env.get(TRASH_DIR_ENV):
        return Path(env[TRASH_DIR_ENV])
    home = Path(env.get("HOME") or str(Path.home()))
    return home / ".kos-work" / "Universe-Keyboard" / TRASH_DIRNAME


def _flag_enabled(environment: dict[str, str] | None = None) -> bool:
    return kos_authority.is_auto_cleanup_flag_enabled(environment)


# ------------------------------------------------------------------ path handling

def normalize_declared_path(raw: str) -> tuple[bool, str, str]:
    """Collapse ``//`` and ``.``, strip trailing slash, reject relative/``..``."""
    if not raw or not raw.startswith("/"):
        return False, "path_normalization_failed", ""
    parts: list[str] = []
    for seg in raw.split("/"):
        if seg in ("", "."):
            continue
        if seg == "..":
            return False, "path_normalization_failed", ""
        parts.append(seg)
    if not parts:
        return False, "path_normalization_failed", ""
    return True, "ok", "/" + "/".join(parts)


def _has_symlink_component(path: Path) -> bool:
    cur = Path(path.anchor) if path.is_absolute() else Path(".")
    for part in path.parts:
        if part == path.anchor:
            continue
        cur = cur / part
        if cur.exists() or cur.is_symlink():
            try:
                st = os.lstat(cur)
            except OSError:
                return True
            if stat.S_ISLNK(st.st_mode):
                return True
    return False


def _is_protected(declared_norm: str, ws_real: str, trash_real: str) -> bool:
    p = Path(declared_norm)
    ws = Path(ws_real)
    if not _is_within(p, ws):
        return True
    rel = p.relative_to(ws)
    if not rel.parts or rel.parts[0] != "scratch":
        return True
    if len(rel.parts) < 2:
        return True
    for part in rel.parts:
        if part in PROTECTED_NAMES or part.startswith(".kos-retain"):
            return True
    tr = Path(trash_real)
    if p == tr or _is_within(p, tr) or _is_within(tr, p):
        return True
    return False


# ----------------------------------------------------------------------- trash layout

def _ensure_layout(trash_root: Path) -> None:
    trash_root.mkdir(parents=True, exist_ok=True)
    os.chmod(trash_root, 0o700)
    for name in (ITEMS_DIRNAME, RESTORE_DIRNAME, LOCKS_DIRNAME, PREVIEWS_DIRNAME):
        d = trash_root / name
        d.mkdir(exist_ok=True)
        os.chmod(d, 0o700)


def _whitelist_path(trash_root: Path) -> Path:
    return trash_root / WHITELIST_FILENAME


def _read_whitelist(trash_root: Path) -> tuple[bool, str, dict[str, Any] | None]:
    path = _whitelist_path(trash_root)
    if not path.exists():
        return False, "whitelist_unreadable", None
    if path.is_symlink() or not path.is_file():
        return False, "whitelist_unreadable", None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        return False, "whitelist_unreadable", None
    if not isinstance(data, dict) or data.get("schema") != WHITELIST_SCHEMA:
        return False, "whitelist_unreadable", None
    if not isinstance(data.get("entries"), list):
        return False, "whitelist_unreadable", None
    return True, "ok", data


def _write_whitelist(trash_root: Path, data: dict[str, Any]) -> None:
    target = _whitelist_path(trash_root)
    tmp = trash_root / (".%s.tmp.%d.%s" % (WHITELIST_FILENAME, os.getpid(), uuid.uuid4().hex[:8]))
    payload = json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    fd = os.open(str(tmp), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        os.write(fd, payload.encode("utf-8"))
        os.fsync(fd)
    finally:
        os.close(fd)
    os.replace(str(tmp), str(target))
    os.chmod(target, 0o600)
    dfd = os.open(str(trash_root), os.O_RDONLY)
    try:
        os.fsync(dfd)
    finally:
        os.close(dfd)


def _find_entry(whitelist: dict[str, Any], entry_id: str) -> dict[str, Any] | None:
    for entry in whitelist.get("entries", []):
        if isinstance(entry, dict) and entry.get("entry_id") == entry_id:
            return entry
    return None


def _update_entry(trash_root: Path, entry_id: str, **changes: Any) -> tuple[bool, str]:
    ok, code, wl = _read_whitelist(trash_root)
    if not ok or wl is None:
        return False, code
    entry = _find_entry(wl, entry_id)
    if entry is None:
        return False, "whitelist_entry_missing"
    entry.update(changes)
    wl["updated_at"] = _now_iso()
    try:
        _write_whitelist(trash_root, wl)
    except OSError:
        return False, "whitelist_unreadable"
    return True, "ok"


# ------------------------------------------------------------------------ audit log

def _audit_path(trash_root: Path) -> Path:
    return trash_root / AUDIT_FILENAME


def _append_audit(trash_root: Path, record: dict[str, Any]) -> tuple[bool, str | None, str | None]:
    """Append one kos.cleanup_audit.v1 record with prev_sha256 chain.

    Returns ``(ok, raw_line_without_newline, error_code)``.
    """
    audit = _audit_path(trash_root)
    if audit.exists() and (audit.is_symlink() or not audit.is_file()):
        return False, None, "audit_log_unavailable"
    prev_sha: str | None = None
    try:
        if audit.exists():
            raw = audit.read_bytes()
            lines = raw.splitlines()
            if lines:
                prev_sha = _sha256_bytes(lines[-1])
        rec = dict(record)
        rec["schema"] = AUDIT_SCHEMA
        rec["ts"] = rec.get("ts") or _now_iso()
        rec["run_id"] = rec.get("run_id") or uuid.uuid4().hex
        rec.setdefault("attribution", "auto_close")
        rec.setdefault("action", "refusal")
        rec.setdefault("step", "")
        rec.setdefault("task_id", "")
        rec.setdefault("claim_id", None)
        rec.setdefault("session_id", None)
        rec.setdefault("seat", None)
        rec.setdefault("reason", "")
        rec.setdefault("source_real", None)
        rec.setdefault("dev", None)
        rec.setdefault("ino", None)
        rec.setdefault("size_bytes", 0)
        rec.setdefault("entry_count", 0)
        rec.setdefault("sink_real", None)
        rec.setdefault("restore_command", None)
        rec.setdefault("result", "ok")
        rec["prev_sha256"] = prev_sha
        safe = _sanitize(rec)
        line = json.dumps(safe, ensure_ascii=True, separators=(",", ":"), sort_keys=True)
        fd = os.open(str(audit), os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
        try:
            os.write(fd, (line + "\n").encode("utf-8"))
            os.fsync(fd)
        finally:
            os.close(fd)
        try:
            os.chmod(audit, 0o600)
        except OSError:
            pass
        return True, line, None
    except OSError:
        return False, None, "audit_append_failed"


def _probe_audit_writable(trash_root: Path) -> bool:
    audit = _audit_path(trash_root)
    if audit.exists() and (audit.is_symlink() or not audit.is_file()):
        return False
    try:
        fd = os.open(str(audit), os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
    except OSError:
        return False
    try:
        os.fsync(fd)
    except OSError:
        return False
    finally:
        os.close(fd)
    return True


# ---------------------------------------------------------------------- entry lock

def _acquire_entry_lock(trash_root: Path, entry_id: str, payload: dict[str, Any]) -> tuple[bool, Path]:
    """O_CREAT|O_EXCL per-entry lock. An existing lock is a hard stop, never stolen."""
    locks = trash_root / LOCKS_DIRNAME
    locks.mkdir(exist_ok=True)
    os.chmod(locks, 0o700)
    lock_path = locks / (entry_id + ".lock")
    try:
        fd = os.open(str(lock_path), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except FileExistsError:
        return False, lock_path
    except OSError:
        return False, lock_path
    try:
        os.write(fd, (json.dumps(payload, sort_keys=True) + "\n").encode("utf-8"))
        os.fsync(fd)
    finally:
        os.close(fd)
    return True, lock_path


def _release_entry_lock(lock_path: Path, token: str) -> None:
    try:
        data = json.loads(lock_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return
    if data.get("lock_token") == token:
        try:
            os.unlink(lock_path)
        except OSError:
            pass


# ------------------------------------------------------------------- bounded inventory

def _is_retain_marker(name: str) -> bool:
    return name == ".kos-retain" or name.startswith(".kos-retain")


def _bounded_inventory(
    root: Path,
    *,
    max_entries: int = DEFAULT_MAX_ENTRIES,
    max_depth: int = DEFAULT_MAX_DEPTH,
) -> dict[str, Any]:
    """lstat-only bounded inventory of one registered root. Never follows symlinks."""
    unknowns: list[str] = []
    paths: list[str] = []
    snapshot: dict[str, list[int]] = {}
    total_bytes = 0
    entry_count = 0
    stopped = False
    try:
        root_st = os.lstat(root)
    except OSError:
        return {
            "unknowns": ["root_missing"],
            "paths": [],
            "snapshot": {},
            "total_bytes": 0,
            "entry_count": 0,
        }
    if stat.S_ISLNK(root_st.st_mode) or not stat.S_ISDIR(root_st.st_mode):
        return {
            "unknowns": ["root_symlink_or_not_dir"],
            "paths": [],
            "snapshot": {},
            "total_bytes": 0,
            "entry_count": 0,
        }
    root_dev = int(root_st.st_dev)

    def _walk(dirp: Path, rel_prefix: str, depth: int) -> None:
        nonlocal total_bytes, entry_count, stopped
        if stopped:
            return
        try:
            entries = sorted(os.scandir(dirp), key=lambda e: e.name)
        except OSError:
            unknowns.append("unreadable_dir:%s" % rel_prefix)
            return
        for entry in entries:
            if stopped:
                return
            rel = (rel_prefix + "/" + entry.name) if rel_prefix else entry.name
            entry_count += 1
            if entry_count > max_entries:
                unknowns.append("entry_cap_exceeded")
                stopped = True
                return
            try:
                st = entry.stat(follow_symlinks=False)
            except OSError:
                unknowns.append("unreadable_entry:%s" % rel)
                continue
            if stat.S_ISLNK(st.st_mode):
                unknowns.append("symlink:%s" % rel)
                continue
            if int(st.st_dev) != root_dev:
                unknowns.append("cross_device:%s" % rel)
                continue
            if stat.S_ISDIR(st.st_mode):
                if _is_retain_marker(entry.name):
                    unknowns.append("retain_marker:%s" % rel)
                if depth + 1 > max_depth:
                    unknowns.append("depth_cap_exceeded:%s" % rel)
                    continue
                paths.append(rel)
                snapshot[rel] = [int(st.st_dev), int(st.st_ino), int(st.st_size), int(st.st_mtime_ns), int(st.st_nlink)]
                _walk(Path(entry.path), rel, depth + 1)
            elif stat.S_ISREG(st.st_mode):
                if _is_retain_marker(entry.name):
                    unknowns.append("retain_marker:%s" % rel)
                if int(st.st_nlink) > 1:
                    unknowns.append("hardlink:%s" % rel)
                    continue
                total_bytes += int(st.st_size)
                paths.append(rel)
                snapshot[rel] = [int(st.st_dev), int(st.st_ino), int(st.st_size), int(st.st_mtime_ns), int(st.st_nlink)]
            else:
                unknowns.append("non_regular:%s" % rel)

    _walk(root, "", 0)
    return {
        "unknowns": unknowns,
        "paths": paths,
        "snapshot": snapshot,
        "total_bytes": total_bytes,
        "entry_count": entry_count,
    }


def _classify_unknown(code: str) -> str:
    if code.startswith("symlink"):
        return "symlink_in_path"
    if code.startswith("hardlink"):
        return "hardlink_in_tree"
    if code.startswith("cross_device"):
        return "cross_volume_refused"
    if code.startswith("retain_marker"):
        return "retention_marker_present"
    return "unknown_item_hard_stop"


def _has_retain_marker(root: Path) -> bool:
    try:
        if _is_retain_marker(root.name) and root.exists():
            pass
        for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
            for name in list(dirnames) + list(filenames):
                if _is_retain_marker(name):
                    return True
    except OSError:
        return False
    return False


def _paths_digest(inv: dict[str, Any]) -> str:
    payload = json.dumps(inv["snapshot"], sort_keys=True, separators=(",", ":"))
    return _sha256_bytes(payload.encode("utf-8"))


# ---------------------------------------------------------------- restore command

def _restore_command(entry_id: str, source_real: str) -> str:
    return "python3 %s restore --entry-id %s --to %s" % (
        shlex.quote(str(Path(__file__).resolve())),
        shlex.quote(entry_id),
        shlex.quote(source_real),
    )


def _sink_path(trash_root: Path, entry_id: str, source_real: str) -> Path:
    return trash_root / ITEMS_DIRNAME / entry_id / Path(source_real).name


# ------------------------------------------------------------------ gate evaluation

def _read_current(current_path: Path) -> tuple[bool, str, dict[str, Any] | None]:
    if not current_path.exists() or current_path.is_symlink() or not current_path.is_file():
        return False, "task_not_terminal", None
    try:
        data = json.loads(current_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return False, "task_not_terminal", None
    if not isinstance(data, dict):
        return False, "task_not_terminal", None
    return True, "ok", data


def _collect(
    *,
    entry_id: str,
    workspace_root: Path,
    current_path: Path | None,
    environment: dict[str, str] | None,
    allow_test_same_uid: bool,
) -> dict[str, Any]:
    """Evaluate every hard gate in design order; the first refusal is the reason code."""
    env = os.environ if environment is None else environment
    trash_root = _resolve_trash_root(env)
    refusals: list[str] = []
    unknowns: list[str] = []

    ws_real = _real(workspace_root)
    trash_real = _real(trash_root) if trash_root.exists() else trash_root
    if trash_root.exists() and _is_within(trash_real, ws_real):
        refusals.append("protected_path")

    ctx: dict[str, Any] = {
        "entry_id": entry_id,
        "trash_root": trash_root,
        "workspace_root_real": str(ws_real),
        "task_id": None,
        "step": None,
        "claim_id": None,
        "session_id": None,
        "seat": None,
        "entry": None,
        "source_real": None,
        "dev": None,
        "ino": None,
        "bytes": 0,
        "entry_count": 0,
        "paths": [],
        "paths_digest": None,
        "restore_command": None,
        "sink_real": None,
        "refusals": refusals,
        "unknowns": unknowns,
    }

    # G1: exact flag.
    if not _flag_enabled(env):
        refusals.append("cleanup_mode_not_enabled")

    # G2: mandatory whitelist.
    ok_wl, code_wl, wl = _read_whitelist(trash_root)
    if not ok_wl or wl is None:
        refusals.append(code_wl)
        return ctx
    entry = _find_entry(wl, entry_id)
    if entry is None:
        refusals.append("whitelist_entry_missing")
        return ctx
    ctx["entry"] = entry
    ctx["task_id"] = entry.get("task_id")
    ctx["step"] = entry.get("step")
    ctx["claim_id"] = entry.get("claim_id")
    ctx["session_id"] = entry.get("session_id")
    ctx["seat"] = entry.get("seat")
    if entry.get("state") != "registered":
        refusals.append("whitelist_state_invalid")

    # G3: canonical normalization of the registered root before any protection check.
    raw = str(entry.get("disposable_root_real") or "")
    norm_ok, norm_code, norm = normalize_declared_path(raw)
    if not norm_ok:
        refusals.append(norm_code)
        return ctx
    ctx["source_real"] = norm
    ctx["restore_command"] = _restore_command(entry_id, norm)
    if _has_symlink_component(Path(norm)):
        refusals.append("symlink_in_path")
    if os.path.realpath(norm) != norm:
        refusals.append("realpath_mismatch")

    # G4: protected set.
    if _is_protected(norm, str(ws_real), str(trash_real)):
        refusals.append("protected_path")

    # G5: retention marker.
    if _has_retain_marker(Path(norm)):
        refusals.append("retention_marker_present")

    # G6: official CURRENT.json + authority record.
    cur_path = current_path if current_path is not None else (ws_real / "CURRENT.json")
    ok_cur, code_cur, cur = _read_current(cur_path)
    if not ok_cur or cur is None:
        refusals.append(code_cur)
    else:
        if str(cur.get("task_id") or "") != str(entry.get("task_id") or ""):
            refusals.append("authority_workspace_mismatch")
        if cur.get("cleanup_mode") != "new_task_scoped":
            refusals.append("cleanup_mode_not_enabled")
        if cur.get("task_terminal") is not True:
            refusals.append("task_not_terminal")
        sess = cur.get("session_id")
        if sess is None:
            refusals.append("authority_session_mismatch")
        auth_ok, auth_code, _ = kos_authority.verify_cleanup_authority(
            workspace_root=ws_real,
            disposable_root=Path(norm),
            current_data=cur,
            session_id=sess,
            nonce=None,
            require_target_exists=True,
            allow_test_same_uid=allow_test_same_uid,
            env=env,
        )
        if not auth_ok:
            refusals.append(auth_code)
        if str(cur.get("claimed_by") or "") != str(entry.get("seat") or ""):
            refusals.append("authority_workspace_mismatch")

    # G7: (dev, ino) binding of the registered root.
    p = Path(norm)
    if p.exists() and not p.is_symlink():
        try:
            st = os.lstat(p)
            ctx["dev"] = int(st.st_dev)
            ctx["ino"] = int(st.st_ino)
            if int(st.st_dev) != int(entry.get("dev", -1)) or int(st.st_ino) != int(entry.get("ino", -1)):
                refusals.append("dev_ino_mismatch")
        except OSError:
            refusals.append("dev_ino_mismatch")
    else:
        refusals.append("dev_ino_mismatch")

    # G8: bounded lstat inventory + unknown-item hard stop.
    inv = _bounded_inventory(p)
    unknowns.extend(inv["unknowns"])
    ctx["bytes"] = inv["total_bytes"]
    ctx["entry_count"] = inv["entry_count"]
    ctx["paths"] = inv["paths"]
    ctx["paths_digest"] = _paths_digest(inv)
    if inv["total_bytes"] > int(entry.get("max_bytes", DEFAULT_MAX_BYTES)):
        unknowns.append("max_bytes_exceeded")
    for u in inv["unknowns"]:
        code = _classify_unknown(u)
        if code not in refusals:
            refusals.append(code)

    # G9: destination absence.
    sink = _sink_path(trash_root, entry_id, norm)
    ctx["sink_real"] = str(sink)
    if sink.exists() or sink.is_symlink() or (trash_root / ITEMS_DIRNAME / entry_id).exists():
        refusals.append("sink_exists")

    return ctx


def _first_code(refusals: list[str]) -> str | None:
    return refusals[0] if refusals else None


def _audit_fields(ctx: dict[str, Any]) -> dict[str, Any]:
    return {
        "task_id": ctx.get("task_id") or "",
        "step": ctx.get("step") or "",
        "claim_id": ctx.get("claim_id"),
        "session_id": ctx.get("session_id"),
        "seat": ctx.get("seat"),
        "source_real": ctx.get("source_real"),
        "dev": ctx.get("dev"),
        "ino": ctx.get("ino"),
        "sink_real": ctx.get("sink_real"),
        "restore_command": ctx.get("restore_command"),
    }


def _log_refusal(
    ctx: dict[str, Any],
    code: str,
    *,
    action: str,
    attribution: str,
    reason_suffix: str = "",
    size_bytes: int = 0,
) -> str | None:
    trash_root = ctx["trash_root"]
    if not trash_root.exists():
        return None
    fields = _audit_fields(ctx)
    reason = code if not reason_suffix else "%s:%s" % (code, reason_suffix)
    ok, line, _ = _append_audit(trash_root, {
        **fields,
        "attribution": attribution,
        "action": "refusal",
        "reason": "%s (%s)" % (reason, action),
        "size_bytes": size_bytes,
        "entry_count": 0,
        "sink_real": None,
        "result": "refused:%s" % code,
        "attempted_action": action,
    })
    return line if ok else None


# ------------------------------------------------------------------------ register

def register_entry(
    *,
    workspace_root: Path,
    task_id: str,
    claim_id: str,
    session_id: str | None,
    seat: str,
    step: str,
    disposable_root: Path | str,
    nonce: str | None = None,
    kind: str = "synthetic_cache",
    max_bytes: int = DEFAULT_MAX_BYTES,
    environment: dict[str, str] | None = None,
) -> dict[str, Any]:
    """Two-stage binding: record the freshly created root's realpath + (dev, ino)."""
    env = os.environ if environment is None else environment
    trash_root = _resolve_trash_root(env)
    ws_real = _real(workspace_root)

    def _refuse(code: str, detail: str = "") -> dict[str, Any]:
        return {
            "schema": RECEIPT_SCHEMA,
            "action": "register",
            "ok": False,
            "status": "refused",
            "refusal_code": code,
            "refusal_reasons": [code],
            "detail": detail,
            "moved_count": 0,
            "moved_bytes": 0,
            "exit_code": 2,
        }

    for label, value in (("task_id", task_id), ("claim_id", claim_id), ("seat", seat)):
        if not value or not _SAFE_ID_RE.match(str(value)):
            return _refuse("invalid_identity", "bad %s" % label)

    raw = str(disposable_root)
    norm_ok, norm_code, norm = normalize_declared_path(raw)
    if not norm_ok:
        return _refuse(norm_code, raw)
    p = Path(norm)
    if _has_symlink_component(p):
        return _refuse("symlink_in_path", norm)
    if os.path.realpath(norm) != norm:
        return _refuse("realpath_mismatch", norm)
    if not p.exists() or p.is_symlink() or not p.is_dir():
        return _refuse("dev_ino_mismatch", "registered root must exist as a real directory")
    trash_real = _real(trash_root) if trash_root.exists() else trash_root
    if _is_protected(norm, str(ws_real), str(trash_real)):
        return _refuse("protected_path", norm)

    _ensure_layout(trash_root)
    # `_ensure_layout` may have created the trash root; re-check containment now.
    if _is_within(_real(trash_root), ws_real):
        return _refuse("protected_path", str(trash_root))

    lock_token = uuid.uuid4().hex
    lock_ok, lock_path = _acquire_entry_lock(trash_root, "_whitelist", {"lock_token": lock_token, "pid": os.getpid()})
    if not lock_ok:
        return _refuse("lock_busy", str(lock_path))
    try:
        wl_path = _whitelist_path(trash_root)
        if wl_path.exists():
            ok_wl, code_wl, wl = _read_whitelist(trash_root)
            if not ok_wl or wl is None:
                return _refuse(code_wl, "existing whitelist is unreadable/corrupt")
        else:
            wl = {
                "schema": WHITELIST_SCHEMA,
                "project": "Universe-Keyboard",
                "created_at": _now_iso(),
                "updated_at": _now_iso(),
                "entries": [],
            }
        eff_nonce = nonce or uuid.uuid4().hex
        entry_id = "reg-%s-%s-%s" % (task_id, claim_id, eff_nonce)
        if _find_entry(wl, entry_id) is not None:
            return _refuse("whitelist_state_invalid", "entry_id already registered (single-use)")
        st = os.lstat(p)
        entry = {
            "entry_id": entry_id,
            "task_id": task_id,
            "claim_id": claim_id,
            "session_id": session_id,
            "seat": seat,
            "step": step,
            "workspace_root_real": str(ws_real),
            "disposable_root_real": norm,
            "dev": int(st.st_dev),
            "ino": int(st.st_ino),
            "kind": kind,
            "registered_by": "kos_cleanup_trash.py",
            "registered_at": _now_iso(),
            "max_bytes": int(max_bytes),
            "state": "registered",
        }
        wl["entries"].append(entry)
        wl["updated_at"] = _now_iso()
        try:
            _write_whitelist(trash_root, wl)
        except OSError as exc:
            return _refuse("whitelist_unreadable", str(exc))
        restore_cmd = _restore_command(entry_id, norm)
        ok_audit, audit_line, audit_err = _append_audit(trash_root, {
            "attribution": "auto_close",
            "action": "register",
            "step": step,
            "task_id": task_id,
            "claim_id": claim_id,
            "session_id": session_id,
            "seat": seat,
            "reason": "registered_disposable_root",
            "source_real": norm,
            "dev": int(st.st_dev),
            "ino": int(st.st_ino),
            "size_bytes": 0,
            "entry_count": 0,
            "sink_real": None,
            "restore_command": restore_cmd,
            "result": "ok",
        })
        if not ok_audit:
            return _refuse(audit_err or "audit_append_failed", "audit append failed")
        return {
            "schema": RECEIPT_SCHEMA,
            "action": "register",
            "ok": True,
            "status": "registered",
            "refusal_code": None,
            "refusal_reasons": [],
            "entry_id": entry_id,
            "entry": entry,
            "restore_command": restore_cmd,
            "audit_line": audit_line,
            "moved_count": 0,
            "moved_bytes": 0,
            "exit_code": 0,
        }
    finally:
        _release_entry_lock(lock_path, lock_token)


# ------------------------------------------------------------------------- preview

def _preview_state_path(trash_root: Path, entry_id: str) -> Path:
    return trash_root / PREVIEWS_DIRNAME / (entry_id + ".json")


def _write_preview_state(trash_root: Path, entry_id: str, state: dict[str, Any]) -> None:
    previews = trash_root / PREVIEWS_DIRNAME
    previews.mkdir(exist_ok=True)
    os.chmod(previews, 0o700)
    target = _preview_state_path(trash_root, entry_id)
    tmp = previews / (".%s.tmp.%d.%s" % (entry_id, os.getpid(), uuid.uuid4().hex[:8]))
    payload = json.dumps(state, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n"
    fd = os.open(str(tmp), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        os.write(fd, payload.encode("utf-8"))
        os.fsync(fd)
    finally:
        os.close(fd)
    os.replace(str(tmp), str(target))
    os.chmod(target, 0o600)


def preview_entry(
    *,
    entry_id: str,
    workspace_root: Path,
    current_path: Path | None = None,
    environment: dict[str, str] | None = None,
    allow_test_same_uid: bool = False,
    persist_state: bool = True,
) -> dict[str, Any]:
    """Dry-run preview: zero mutations beyond the audit log line. Refusal exits 2."""
    env = os.environ if environment is None else environment
    ctx = _collect(
        entry_id=entry_id,
        workspace_root=workspace_root,
        current_path=current_path,
        environment=env,
        allow_test_same_uid=allow_test_same_uid,
    )
    refusals = list(ctx["refusals"])
    first = _first_code(refusals)
    would_move = first is None
    preview_sha: str | None = None
    if would_move:
        preview_sha = _sha256_bytes(json.dumps({
            "entry_id": entry_id,
            "dev": ctx["dev"],
            "ino": ctx["ino"],
            "source_real": ctx["source_real"],
            "paths_digest": ctx["paths_digest"],
            "restore_command": ctx["restore_command"],
            "nonce": uuid.uuid4().hex,
        }, sort_keys=True).encode("utf-8"))
    report = {
        "schema": PREVIEW_SCHEMA,
        "action": "preview",
        "entry_id": entry_id,
        "task_id": ctx.get("task_id"),
        "step": ctx.get("step"),
        "seat": ctx.get("seat"),
        "claim_id": ctx.get("claim_id"),
        "session_id": ctx.get("session_id"),
        "would_move": would_move,
        "candidate_paths": ctx["paths"],
        "bytes": ctx["bytes"],
        "entry_count": ctx["entry_count"],
        "dev_ino": {"dev": ctx["dev"], "ino": ctx["ino"]},
        "source_real": ctx["source_real"],
        "sink_real": ctx["sink_real"],
        "restore_command": ctx["restore_command"],
        "refusal_reasons": refusals,
        "unknowns": ctx["unknowns"],
        "preview_sha256": preview_sha,
        "moved_count": 0,
        "moved_bytes": 0,
        "ok": would_move,
        "status": "would_move" if would_move else "refused",
        "refusal_code": first,
        "exit_code": 0 if would_move else 2,
        "audit_line": None,
    }
    if not ctx["trash_root"].exists():
        report["audit_error"] = "audit_log_unavailable"
        return report
    fields = _audit_fields(ctx)
    if would_move:
        ok_audit, line, err = _append_audit(ctx["trash_root"], {
            **fields,
            "attribution": "dry_run",
            "action": "preview",
            "reason": "dry_run_would_move",
            "size_bytes": ctx["bytes"],
            "entry_count": ctx["entry_count"],
            "result": "ok",
        })
    else:
        ok_audit, line, err = _append_audit(ctx["trash_root"], {
            **fields,
            "attribution": "refusal",
            "action": "refusal",
            "attempted_action": "preview",
            "reason": "%s (preview)" % first,
            "size_bytes": 0,
            "entry_count": 0,
            "sink_real": None,
            "result": "refused:%s" % first,
        })
    if not ok_audit:
        report["audit_error"] = err or "audit_append_failed"
        report["ok"] = False
        report["would_move"] = False
        report["status"] = "refused"
        report["refusal_code"] = err or "audit_append_failed"
        report["refusal_reasons"] = [err or "audit_append_failed"] + refusals
        report["exit_code"] = 2
        return report
    report["audit_line"] = line
    if would_move and persist_state and preview_sha is not None:
        try:
            _write_preview_state(ctx["trash_root"], entry_id, {
                "preview_sha256": preview_sha,
                "created_at_epoch": _now().timestamp(),
                "entry_id": entry_id,
                "source_real": ctx["source_real"],
                "dev": ctx["dev"],
                "ino": ctx["ino"],
                "paths_digest": ctx["paths_digest"],
                "unknowns": ctx["unknowns"],
                "refusal_reasons": [],
                "restore_command": ctx["restore_command"],
            })
        except OSError:
            pass
    return report


# ---------------------------------------------------------------------------- move

def _refusal_result(ctx: dict[str, Any], code: str, *, action: str, attribution: str = "refusal") -> dict[str, Any]:
    audit_line = _log_refusal(ctx, code, action=action, attribution=attribution)
    return {
        "schema": RECEIPT_SCHEMA,
        "action": action,
        "ok": False,
        "status": "refused",
        "refusal_code": code,
        "refusal_reasons": list(ctx["refusals"]),
        "entry_id": ctx["entry_id"],
        "task_id": ctx.get("task_id"),
        "step": ctx.get("step"),
        "seat": ctx.get("seat"),
        "claim_id": ctx.get("claim_id"),
        "session_id": ctx.get("session_id"),
        "source_real": ctx.get("source_real"),
        "sink_real": ctx.get("sink_real"),
        "dev_ino": {"dev": ctx.get("dev"), "ino": ctx.get("ino")},
        "restore_command": ctx.get("restore_command"),
        "moved_count": 0,
        "moved_bytes": 0,
        "deleted_count": 0,
        "deleted_bytes": 0,
        "audit_line": audit_line,
        "exit_code": 2,
    }


def move_entry(
    *,
    entry_id: str,
    workspace_root: Path,
    current_path: Path | None = None,
    from_preview: str | None = None,
    environment: dict[str, str] | None = None,
    allow_test_same_uid: bool = False,
    preview_state_override: dict[str, Any] | None = None,
    post_preview_hook: Any = None,
) -> dict[str, Any]:
    """Perform the single same-volume, no-overwrite reversible rename into trash."""
    env = os.environ if environment is None else environment
    ctx = _collect(
        entry_id=entry_id,
        workspace_root=workspace_root,
        current_path=current_path,
        environment=env,
        allow_test_same_uid=allow_test_same_uid,
    )
    trash_root = ctx["trash_root"]
    if ctx["refusals"]:
        return _refusal_result(ctx, ctx["refusals"][0], action="move")

    # G10: fresh dry-run preview is mandatory.
    if not from_preview or not isinstance(from_preview, str) or len(from_preview) != 64:
        return _refusal_result(ctx, "dry_run_required", action="move")
    state = preview_state_override
    if state is None:
        spath = _preview_state_path(trash_root, entry_id)
        if spath.exists() and not spath.is_symlink():
            try:
                state = json.loads(spath.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                state = None
    if not isinstance(state, dict) or state.get("preview_sha256") != from_preview:
        return _refusal_result(ctx, "dry_run_required", action="move")
    age = _now().timestamp() - float(state.get("created_at_epoch", 0))
    if age < 0 or age > PREVIEW_MAX_AGE_SECONDS:
        return _refusal_result(ctx, "dry_run_required", action="move")
    if state.get("unknowns") or state.get("refusal_reasons"):
        return _refusal_result(ctx, "dry_run_unknowns", action="move")
    if state.get("paths_digest") != ctx["paths_digest"]:
        return _refusal_result(ctx, "unknown_item_hard_stop", action="move")
    if state.get("dev") != ctx["dev"] or state.get("ino") != ctx["ino"]:
        return _refusal_result(ctx, "dev_ino_mismatch", action="move")

    # G11: per-entry lock (O_EXCL, stale lock is a hard stop, never stolen).
    lock_token = uuid.uuid4().hex
    lock_ok, lock_path = _acquire_entry_lock(trash_root, entry_id, {
        "lock_token": lock_token,
        "task_id": ctx.get("task_id"),
        "claim_id": ctx.get("claim_id"),
        "session_id": ctx.get("session_id"),
        "pid": os.getpid(),
    })
    if not lock_ok:
        return _refusal_result(ctx, "lock_busy", action="move")
    created_item_dir = False
    try:
        # G12: audit must be appendable BEFORE any move; no disable switch.
        if not _probe_audit_writable(trash_root):
            return _refusal_result(ctx, "audit_append_failed", action="move")

        # Final-sink re-validation immediately before rename.
        sink_dir = trash_root / ITEMS_DIRNAME / entry_id
        sink = sink_dir / Path(str(ctx["source_real"])).name
        if sink_dir.exists() or sink_dir.is_symlink():
            return _refusal_result(ctx, "sink_exists", action="move")
        try:
            os.mkdir(sink_dir, 0o700)
            created_item_dir = True
        except FileExistsError:
            return _refusal_result(ctx, "sink_exists", action="move")
        except OSError:
            return _refusal_result(ctx, "sink_validation_failed", action="move")
        ctx["sink_real"] = str(sink)

        # Re-read whitelist and re-lstat source right before the rename.
        ok_wl, code_wl, wl = _read_whitelist(trash_root)
        entry = _find_entry(wl or {}, entry_id) if ok_wl else None
        if entry is None:
            return _refusal_result(ctx, code_wl if not ok_wl else "whitelist_entry_missing", action="move")
        if entry.get("state") != "registered":
            return _refusal_result(ctx, "whitelist_state_invalid", action="move")
        try:
            st = os.lstat(Path(str(ctx["source_real"])))
            if int(st.st_dev) != int(ctx["dev"]) or int(st.st_ino) != int(ctx["ino"]):
                return _refusal_result(ctx, "dev_ino_mismatch", action="move")
        except OSError:
            return _refusal_result(ctx, "dev_ino_mismatch", action="move")
        if _is_protected(str(ctx["source_real"]), ctx["workspace_root_real"], str(_real(trash_root))):
            return _refusal_result(ctx, "protected_path", action="move")
        ok_cur, _, cur = _read_current(
            current_path if current_path is not None else Path(ctx["workspace_root_real"]) / "CURRENT.json"
        )
        if not ok_cur or cur is None or cur.get("task_terminal") is not True:
            return _refusal_result(ctx, "task_not_terminal", action="move")

        if post_preview_hook is not None:
            hook_code = post_preview_hook(ctx)
            if hook_code:
                return _refusal_result(ctx, hook_code, action="move")

        # One same-volume, no-overwrite rename. Never copy-then-delete.
        try:
            os.rename(str(ctx["source_real"]), str(sink))
        except OSError as exc:
            if exc.errno == errno.EXDEV:
                return _refusal_result(ctx, "cross_volume_refused", action="move")
            if exc.errno in (errno.EEXIST, errno.ENOTEMPTY):
                return _refusal_result(ctx, "sink_exists", action="move")
            return _refusal_result(ctx, "sink_validation_failed", action="move")

        # fsync both parent directories after the rename.
        for parent in (Path(str(ctx["source_real"])).parent, sink_dir.parent):
            try:
                dfd = os.open(str(parent), os.O_RDONLY)
                try:
                    os.fsync(dfd)
                finally:
                    os.close(dfd)
            except OSError:
                pass

        moved_at = _now_iso()
        expires_at = (_now() + dt.timedelta(days=RETENTION_DAYS)).isoformat(timespec="seconds")
        ok_upd, code_upd = _update_entry(
            trash_root,
            entry_id,
            state="moved",
            moved_at=moved_at,
            expires_at=expires_at,
            sink_real=str(sink),
            moved_dev=int(ctx["dev"]),
            moved_ino=int(ctx["ino"]),
            moved_bytes=int(ctx["bytes"]),
            moved_entry_count=int(ctx["entry_count"]),
        )
        restore_script = trash_root / RESTORE_DIRNAME / (entry_id + ".sh")
        try:
            restore_script.write_text(
                "#!/bin/sh\n# exact one-command restore (valid for %d days from %s)\n%s\n"
                % (RETENTION_DAYS, moved_at, ctx["restore_command"]),
                encoding="utf-8",
            )
            os.chmod(restore_script, 0o600)
        except OSError:
            pass

        ok_audit, line, err = _append_audit(trash_root, {
            **_audit_fields(ctx),
            "attribution": "auto_close",
            "action": "move",
            "reason": "task_terminal registered_disposable_cache",
            "size_bytes": int(ctx["bytes"]),
            "entry_count": int(ctx["entry_count"]),
            "result": "ok",
        })
        if not ok_audit:
            # Audit is mandatory: undo the rename and refuse.
            try:
                os.rename(str(sink), str(ctx["source_real"]))
                _update_entry(trash_root, entry_id, state="registered")
            except OSError:
                pass
            ctx["refusals"] = [err or "audit_append_failed"]
            return _refusal_result(ctx, err or "audit_append_failed", action="move")

        if not ok_upd:
            # The move succeeded but whitelist state persistence failed: honest partial.
            return {
                "schema": RECEIPT_SCHEMA,
                "action": "move",
                "ok": False,
                "status": "partial",
                "refusal_code": code_upd,
                "refusal_reasons": [code_upd],
                "entry_id": entry_id,
                "task_id": ctx.get("task_id"),
                "step": ctx.get("step"),
                "seat": ctx.get("seat"),
                "claim_id": ctx.get("claim_id"),
                "session_id": ctx.get("session_id"),
                "source_real": ctx.get("source_real"),
                "sink_real": str(sink),
                "dev_ino": {"dev": ctx["dev"], "ino": ctx["ino"]},
                "restore_command": ctx.get("restore_command"),
                "moved_count": 1,
                "moved_bytes": int(ctx["bytes"]),
                "deleted_count": 0,
                "deleted_bytes": 0,
                "audit_line": line,
                "moved_at": moved_at,
                "expires_at": expires_at,
                "exit_code": 3,
            }

        # Drop the consumed preview state (single-use).
        try:
            os.unlink(str(_preview_state_path(trash_root, entry_id)))
        except OSError:
            pass

        return {
            "schema": RECEIPT_SCHEMA,
            "action": "move",
            "ok": True,
            "status": "moved",
            "refusal_code": None,
            "refusal_reasons": [],
            "entry_id": entry_id,
            "task_id": ctx.get("task_id"),
            "step": ctx.get("step"),
            "seat": ctx.get("seat"),
            "claim_id": ctx.get("claim_id"),
            "session_id": ctx.get("session_id"),
            "source_real": ctx.get("source_real"),
            "sink_real": str(sink),
            "dev_ino": {"dev": ctx["dev"], "ino": ctx["ino"]},
            "restore_command": ctx.get("restore_command"),
            "moved_count": 1,
            "moved_bytes": int(ctx["bytes"]),
            "deleted_count": 0,
            "deleted_bytes": 0,
            "audit_line": line,
            "moved_at": moved_at,
            "expires_at": expires_at,
            "retention_days": RETENTION_DAYS,
            "exit_code": 0,
        }
    finally:
        # Remove an empty sink shell left behind by a pre-rename refusal.
        sink_dir = trash_root / ITEMS_DIRNAME / entry_id
        if created_item_dir and sink_dir.exists():
            try:
                if not any(sink_dir.iterdir()):
                    os.rmdir(str(sink_dir))
            except OSError:
                pass
        _release_entry_lock(lock_path, lock_token)


# ------------------------------------------------------------------------- restore

def _tree_hash(root: Path) -> str:
    h = hashlib.sha256()
    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        dirnames.sort()
        for name in sorted(filenames):
            fp = Path(dirpath) / name
            rel = str(fp.relative_to(root))
            h.update(rel.encode("utf-8"))
            h.update(b"\0")
            try:
                h.update(fp.read_bytes())
            except OSError:
                h.update(b"<unreadable>")
            h.update(b"\0")
    return h.hexdigest()


def restore_entry(
    *,
    entry_id: str,
    to: str,
    environment: dict[str, str] | None = None,
) -> dict[str, Any]:
    """One-command restore of a moved entry. Never overwrites, never creates ancestors."""
    env = os.environ if environment is None else environment
    trash_root = _resolve_trash_root(env)

    def _refuse(code: str, ctx: dict[str, Any] | None = None) -> dict[str, Any]:
        c = ctx or {"trash_root": trash_root, "entry_id": entry_id}
        if trash_root.exists():
            _log_refusal(
                {**c, "trash_root": trash_root},
                code,
                action="restore",
                attribution="restore",
            )
        return {
            "schema": RECEIPT_SCHEMA,
            "action": "restore",
            "ok": False,
            "status": "refused",
            "refusal_code": code,
            "refusal_reasons": [code],
            "entry_id": entry_id,
            "moved_count": 0,
            "moved_bytes": 0,
            "restored_count": 0,
            "restored_bytes": 0,
            "exit_code": 2,
        }

    ok_wl, code_wl, wl = _read_whitelist(trash_root)
    if not ok_wl or wl is None:
        return _refuse(code_wl)
    entry = _find_entry(wl, entry_id)
    if entry is None:
        return _refuse("whitelist_entry_missing")
    ctx = {
        "trash_root": trash_root,
        "task_id": entry.get("task_id"),
        "step": entry.get("step"),
        "claim_id": entry.get("claim_id"),
        "session_id": entry.get("session_id"),
        "seat": entry.get("seat"),
        "source_real": entry.get("disposable_root_real"),
        "dev": entry.get("moved_dev", entry.get("dev")),
        "ino": entry.get("moved_ino", entry.get("ino")),
        "sink_real": entry.get("sink_real"),
        "restore_command": _restore_command(entry_id, str(entry.get("disposable_root_real") or "")),
    }
    if entry.get("state") != "moved":
        return _refuse("whitelist_state_invalid", ctx)

    # Retention window (14 days from moved_at).
    try:
        moved_at = dt.datetime.fromisoformat(str(entry.get("moved_at")))
        now = _now()
        if moved_at.tzinfo is None:
            moved_at = moved_at.replace(tzinfo=now.tzinfo)
        if now > moved_at + dt.timedelta(days=RETENTION_DAYS):
            return _refuse("retention_expired", ctx)
    except ValueError:
        return _refuse("retention_expired", ctx)

    norm_ok, norm_code, norm_to = normalize_declared_path(str(to))
    if not norm_ok:
        return _refuse(norm_code, ctx)
    original = str(entry.get("disposable_root_real") or "")
    if norm_to != original:
        return _refuse("restore_target_invalid", ctx)
    if _has_symlink_component(Path(norm_to)):
        return _refuse("symlink_in_path", ctx)
    ws_real = str(entry.get("workspace_root_real") or "")
    trash_real = _real(trash_root)
    if _is_protected(norm_to, ws_real, str(trash_real)):
        return _refuse("protected_path", ctx)
    dest = Path(norm_to)
    if dest.exists() or dest.is_symlink():
        return _refuse("restore_target_exists", ctx)
    if not dest.parent.exists() or dest.parent.is_symlink() or not dest.parent.is_dir():
        return _refuse("restore_parent_missing", ctx)

    sink_raw = str(entry.get("sink_real") or "")
    if not sink_raw:
        return _refuse("sink_validation_failed", ctx)
    sink = Path(sink_raw)
    if sink.is_symlink() or not sink.exists():
        return _refuse("sink_validation_failed", ctx)
    try:
        st = os.lstat(sink)
    except OSError:
        return _refuse("sink_validation_failed", ctx)
    if int(st.st_dev) != int(entry.get("dev", -1)) or int(st.st_ino) != int(entry.get("ino", -1)):
        return _refuse("dev_ino_mismatch", ctx)

    lock_token = uuid.uuid4().hex
    lock_ok, lock_path = _acquire_entry_lock(trash_root, entry_id, {
        "lock_token": lock_token, "task_id": ctx["task_id"], "pid": os.getpid(),
    })
    if not lock_ok:
        return _refuse("lock_busy", ctx)
    try:
        if not _probe_audit_writable(trash_root):
            return _refuse("audit_append_failed", ctx)
        # Final-sink re-validation: destination still absent, source still the same inode.
        if dest.exists() or dest.is_symlink():
            return _refuse("restore_target_exists", ctx)
        st2 = os.lstat(sink)
        if int(st2.st_dev) != int(entry.get("dev", -1)) or int(st2.st_ino) != int(entry.get("ino", -1)):
            return _refuse("dev_ino_mismatch", ctx)
        try:
            os.rename(str(sink), str(dest))
        except OSError as exc:
            if exc.errno == errno.EEXIST:
                return _refuse("restore_target_exists", ctx)
            if exc.errno == errno.EXDEV:
                return _refuse("cross_volume_refused", ctx)
            return _refuse("restore_target_invalid", ctx)
        for parent in (sink.parent, dest.parent):
            try:
                dfd = os.open(str(parent), os.O_RDONLY)
                try:
                    os.fsync(dfd)
                finally:
                    os.close(dfd)
            except OSError:
                pass
        content_sha = _tree_hash(dest)
        restored_at = _now_iso()
        _update_entry(trash_root, entry_id, state="restored", restored_at=restored_at)
        item_dir = trash_root / ITEMS_DIRNAME / entry_id
        try:
            if item_dir.exists() and not any(item_dir.iterdir()):
                os.rmdir(str(item_dir))
        except OSError:
            pass
        ok_audit, line, err = _append_audit(trash_root, {
            **_audit_fields({**ctx, "source_real": norm_to, "sink_real": str(sink)}),
            "attribution": "restore",
            "action": "restore",
            "reason": "restore_within_retention",
            "size_bytes": int(entry.get("moved_bytes", 0)),
            "entry_count": int(entry.get("moved_entry_count", 0)),
            "result": "ok",
        })
        return {
            "schema": RECEIPT_SCHEMA,
            "action": "restore",
            "ok": bool(ok_audit),
            "status": "restored" if ok_audit else "partial",
            "refusal_code": None if ok_audit else (err or "audit_append_failed"),
            "refusal_reasons": [],
            "entry_id": entry_id,
            "task_id": ctx["task_id"],
            "step": ctx["step"],
            "seat": ctx["seat"],
            "claim_id": ctx["claim_id"],
            "session_id": ctx["session_id"],
            "restored_to": norm_to,
            "content_sha256": content_sha,
            "moved_count": 0,
            "moved_bytes": 0,
            "restored_count": 1,
            "restored_bytes": int(entry.get("moved_bytes", 0)),
            "audit_line": line,
            "restored_at": restored_at,
            "exit_code": 0 if ok_audit else 3,
        }
    finally:
        _release_entry_lock(lock_path, lock_token)


# ---------------------------------------------------------------------- verify-log

def verify_log(*, environment: dict[str, str] | None = None, audit_path: str | None = None) -> dict[str, Any]:
    env = os.environ if environment is None else environment
    path = Path(audit_path) if audit_path else _audit_path(_resolve_trash_root(env))
    errors: list[str] = []
    lines = 0
    chain_ok = True
    if not path.exists():
        return {"ok": False, "lines": 0, "chain_ok": False, "errors": ["audit_log_missing"], "path": str(path)}
    try:
        raw = path.read_bytes()
    except OSError:
        return {"ok": False, "lines": 0, "chain_ok": False, "errors": ["audit_log_unreadable"], "path": str(path)}
    prev_sha: str | None = None
    for idx, line in enumerate(raw.splitlines(), start=1):
        if not line.strip():
            errors.append("blank_line:%d" % idx)
            continue
        try:
            rec = json.loads(line.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            errors.append("corrupt_json:%d" % idx)
            chain_ok = False
            prev_sha = _sha256_bytes(line)
            continue
        if rec.get("schema") != AUDIT_SCHEMA:
            errors.append("bad_schema:%d" % idx)
        if rec.get("prev_sha256") != prev_sha:
            errors.append("chain_mismatch:%d" % idx)
            chain_ok = False
        for required in ("ts", "run_id", "attribution", "action", "result", "reason"):
            if not rec.get(required) and rec.get(required) != 0:
                errors.append("missing_field:%s:%d" % (required, idx))
        lines += 1
        prev_sha = _sha256_bytes(line)
    return {
        "ok": not errors,
        "lines": lines,
        "chain_ok": chain_ok,
        "errors": errors,
        "path": str(path),
        "head_sha256": prev_sha,
    }


# ------------------------------------------------------------------------------ CLI

def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="Reversible move-to-trash with whitelist hard-stop and JSONL audit (523)"
    )
    sub = p.add_subparsers(dest="cmd", required=True)

    p_reg = sub.add_parser("register")
    p_reg.add_argument("--workspace-root", required=True)
    p_reg.add_argument("--task-id", required=True)
    p_reg.add_argument("--claim-id", required=True)
    p_reg.add_argument("--session-id", default=None)
    p_reg.add_argument("--seat", required=True)
    p_reg.add_argument("--step", default="")
    p_reg.add_argument("--disposable-root", required=True)
    p_reg.add_argument("--nonce", default=None)
    p_reg.add_argument("--kind", default="synthetic_cache")
    p_reg.add_argument("--max-bytes", type=int, default=DEFAULT_MAX_BYTES)

    p_prev = sub.add_parser("preview")
    p_prev.add_argument("--entry-id", required=True)
    p_prev.add_argument("--workspace-root", required=True)
    p_prev.add_argument("--current-path", default=None)

    p_move = sub.add_parser("move")
    p_move.add_argument("--entry-id", required=True)
    p_move.add_argument("--workspace-root", required=True)
    p_move.add_argument("--current-path", default=None)
    p_move.add_argument("--from-preview", required=True)

    p_rest = sub.add_parser("restore")
    p_rest.add_argument("--entry-id", required=True)
    p_rest.add_argument("--to", required=True)

    p_ver = sub.add_parser("verify-log")
    p_ver.add_argument("--audit-path", default=None)
    return p


def run_command(args: argparse.Namespace, *, allow_test_same_uid: bool = False) -> tuple[int, dict[str, Any]]:
    if args.cmd == "register":
        res = register_entry(
            workspace_root=Path(args.workspace_root),
            task_id=args.task_id,
            claim_id=args.claim_id,
            session_id=args.session_id,
            seat=args.seat,
            step=args.step,
            disposable_root=args.disposable_root,
            nonce=args.nonce,
            kind=args.kind,
            max_bytes=args.max_bytes,
        )
        return int(res.get("exit_code", 2)), res
    if args.cmd == "preview":
        res = preview_entry(
            entry_id=args.entry_id,
            workspace_root=Path(args.workspace_root),
            current_path=Path(args.current_path) if args.current_path else None,
            allow_test_same_uid=allow_test_same_uid,
        )
        return int(res.get("exit_code", 2)), res
    if args.cmd == "move":
        res = move_entry(
            entry_id=args.entry_id,
            workspace_root=Path(args.workspace_root),
            current_path=Path(args.current_path) if args.current_path else None,
            from_preview=args.from_preview,
            allow_test_same_uid=allow_test_same_uid,
        )
        return int(res.get("exit_code", 2)), res
    if args.cmd == "restore":
        res = restore_entry(entry_id=args.entry_id, to=args.to)
        return int(res.get("exit_code", 2)), res
    if args.cmd == "verify-log":
        res = verify_log(audit_path=args.audit_path)
        return (0 if res.get("ok") else 2), res
    return 2, {"ok": False, "refusal_code": "invalid_command"}


def main(argv: list[str] | None = None, *, allow_test_same_uid: bool = False) -> int:
    """CLI entry. ``allow_test_same_uid`` is keyword-only and test-only; it is never
    accepted from argv or environment."""
    args = build_parser().parse_args(argv)
    rc, res = run_command(args, allow_test_same_uid=allow_test_same_uid)
    sys.stdout.write(json.dumps(res, indent=2, sort_keys=True, ensure_ascii=False) + "\n")
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
