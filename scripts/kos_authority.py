#!/usr/bin/env python3
"""Out-of-workspace authoritative claim ledger for KOS Phase A auto-cleanup.

Implements the `kos.authority_record.v1` contract specified in
KOS-KIT-CLEANUP-AUTH-518:
- Default root: `~/.kos-authority/<project-slug>/` with `KOS_AUTHORITY_DIR`
  override for isolated testing.
- Enforces directory mode `0700` and file mode `0600` (fails closed on
  overly wide permissions or symlinked ancestry).
- Refuses any authority directory located inside `--workspace-root`.
- Optional HMAC-SHA256 signing/verification when `authority.hmac.key` exists.
- Feature flag `KOS_ENABLE_NEW_TASK_AUTO_CLEANUP` defaults to OFF (`0`).
"""
from __future__ import annotations

import hashlib
import hmac
import json
import os
import secrets
import stat
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

AUTHORITY_SCHEMA = "kos.authority_record.v1"
LEDGER_FILENAME = "claims.jsonl"
HMAC_KEY_FILENAME = "authority.hmac.key"
RETAIN_MARKER_FILENAME = ".kos-retain"
ENABLE_FLAG_ENV = "KOS_ENABLE_NEW_TASK_AUTO_CLEANUP"
AUTHORITY_DIR_ENV = "KOS_AUTHORITY_DIR"
DEFAULT_PROJECT_SLUG = "universe-keyboard"

VALID_EVENTS = frozenset({
    "claim",
    "bind_current",
    "bind_target",
    "step_complete",
    "task_close",
    "release",
    "revoke",
})


def now_iso() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def is_auto_cleanup_flag_enabled(env: dict[str, str] | None = None) -> bool:
    source = os.environ if env is None else env
    return source.get(ENABLE_FLAG_ENV, "0") == "1"


def resolve_authority_dir(
    project_slug: str = DEFAULT_PROJECT_SLUG,
    env: dict[str, str] | None = None,
) -> Path:
    source = os.environ if env is None else env
    override = source.get(AUTHORITY_DIR_ENV)
    if override:
        return Path(override).expanduser()
    home = Path(source.get("HOME", str(Path.home())))
    return home / ".kos-authority" / project_slug


def _is_contained(child_real: Path, parent_real: Path) -> bool:
    try:
        child_real.relative_to(parent_real)
        return True
    except ValueError:
        return False


def _has_symlink_component(path: Path) -> bool:
    cur = Path(path.anchor) if path.is_absolute() else Path(".")
    for part in path.parts:
        if part == path.anchor:
            continue
        cur = cur / part
        if cur.exists() or cur.is_symlink():
            st = os.lstat(cur)
            if stat.S_ISLNK(st.st_mode):
                return True
    return False


def validate_authority_dir(
    authority_dir: Path,
    workspace_root: Path | None = None,
    *,
    must_exist: bool = True,
) -> tuple[bool, str]:
    """Validate authority directory location, symlink safety, and permissions."""
    if not authority_dir.is_absolute():
        return False, "authority_path_inside_workspace"

    if _has_symlink_component(authority_dir):
        return False, "authority_path_inside_workspace"

    auth_real = Path(os.path.realpath(authority_dir))
    if workspace_root is not None:
        ws_real = Path(os.path.realpath(workspace_root))
        if _is_contained(auth_real, ws_real):
            return False, "authority_path_inside_workspace"

    if not authority_dir.exists():
        if must_exist:
            return False, "no_independent_authority"
        return True, "ok"

    st = os.lstat(authority_dir)
    if not stat.S_ISDIR(st.st_mode):
        return False, "no_independent_authority"
    if (stat.S_IMODE(st.st_mode) & 0o077) != 0:
        return False, "no_independent_authority"

    ledger_path = authority_dir / LEDGER_FILENAME
    if ledger_path.exists() or ledger_path.is_symlink():
        lst = os.lstat(ledger_path)
        if stat.S_ISLNK(lst.st_mode) or not stat.S_ISREG(lst.st_mode):
            return False, "authority_path_inside_workspace"
        if (stat.S_IMODE(lst.st_mode) & 0o077) != 0:
            return False, "no_independent_authority"

    key_path = authority_dir / HMAC_KEY_FILENAME
    if key_path.exists() or key_path.is_symlink():
        kst = os.lstat(key_path)
        if stat.S_ISLNK(kst.st_mode) or not stat.S_ISREG(kst.st_mode):
            return False, "authority_path_inside_workspace"
        if (stat.S_IMODE(kst.st_mode) & 0o077) != 0:
            return False, "no_independent_authority"

    return True, "ok"


def verify_external_trust_root(
    authority_dir: Path,
    *,
    allow_test_same_uid: bool = False,
) -> tuple[bool, str]:
    """Fail closed unless authority store is outside caller write/UID control.

    A same-user-writable directory, env override, or same-user HMAC key is NOT
    an independent trust boundary. In production (``allow_test_same_uid=False``,
    never controllable via env or CLI), any store owned by or writable by the
    current UID fails closed with ``no_independent_authority``.
    """
    if allow_test_same_uid:
        return True, "ok"

    cur_uid = os.getuid()
    for target in (
        authority_dir,
        authority_dir / LEDGER_FILENAME,
        authority_dir / HMAC_KEY_FILENAME,
    ):
        if not target.exists() and not target.is_symlink():
            continue
        try:
            st = os.lstat(target)
        except OSError:
            return False, "no_independent_authority"
        if st.st_uid == cur_uid:
            return False, "no_independent_authority"
        if (stat.S_IMODE(st.st_mode) & 0o022) != 0:
            return False, "no_independent_authority"
        if os.access(target, os.W_OK):
            return False, "no_independent_authority"
    return True, "ok"


def _canonical_json_bytes(record: dict[str, Any]) -> bytes:
    payload = {k: v for k, v in record.items() if k != "authority_mac"}
    return json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def _load_hmac_key(authority_dir: Path) -> bytes | None:
    key_path = authority_dir / HMAC_KEY_FILENAME
    if not key_path.exists():
        return None
    return key_path.read_bytes().strip()


def compute_record_mac(record: dict[str, Any], key: bytes) -> str:
    return hmac.new(key, _canonical_json_bytes(record), hashlib.sha256).hexdigest()


def ensure_authority_dir(authority_dir: Path, workspace_root: Path | None = None) -> Path:
    ok, reason = validate_authority_dir(authority_dir, workspace_root, must_exist=False)
    if not ok:
        raise PermissionError(reason)
    authority_dir.mkdir(parents=True, exist_ok=True)
    os.chmod(authority_dir, 0o700)
    ok, reason = validate_authority_dir(authority_dir, workspace_root, must_exist=True)
    if not ok:
        raise PermissionError(reason)
    return authority_dir


def append_record(
    authority_dir: Path,
    event: str,
    *,
    task_id: str,
    revision: int,
    active_step: str,
    seat: str,
    claim_id: str,
    session_id: str | None,
    workspace_root: Path,
    disposable_root: Path | None = None,
    task_terminal: bool = False,
    authority_nonce: str | None = None,
) -> dict[str, Any]:
    if event not in VALID_EVENTS:
        raise ValueError(f"invalid authority event: {event}")
    ensure_authority_dir(authority_dir, workspace_root)
    ledger_path = authority_dir / LEDGER_FILENAME

    prev_sha: str | None = None
    if ledger_path.exists():
        lines = [ln for ln in ledger_path.read_text(encoding="utf-8").splitlines() if ln.strip()]
        if lines:
            prev_sha = hashlib.sha256(lines[-1].encode("utf-8")).hexdigest()

    ws_real = os.path.realpath(workspace_root)
    disp_real: str | None = None
    dev_ino: dict[str, int] | None = None
    if disposable_root is not None:
        disp_real = os.path.realpath(disposable_root)
        if disposable_root.exists():
            dst = os.lstat(disposable_root)
            dev_ino = {"dev": int(dst.st_dev), "ino": int(dst.st_ino)}

    record: dict[str, Any] = {
        "schema": AUTHORITY_SCHEMA,
        "event": event,
        "issued_at": now_iso(),
        "task_id": task_id,
        "revision": int(revision),
        "active_step": active_step,
        "seat": seat,
        "claim_id": claim_id,
        "session_id": session_id,
        "workspace_root_real": ws_real,
        "disposable_root_real": disp_real,
        "dev_ino": dev_ino,
        "task_terminal": bool(task_terminal),
        "authority_nonce": authority_nonce or secrets.token_hex(16),
        "prev_record_sha256": prev_sha,
    }

    key = _load_hmac_key(authority_dir)
    if key is not None:
        record["authority_mac"] = compute_record_mac(record, key)

    fd = os.open(str(ledger_path), os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
    try:
        os.write(fd, (json.dumps(record, ensure_ascii=False) + "\n").encode("utf-8"))
    finally:
        os.close(fd)
    os.chmod(ledger_path, 0o600)
    return record


def read_records(
    authority_dir: Path,
    workspace_root: Path | None = None,
) -> tuple[bool, str, list[dict[str, Any]]]:
    ok, reason = validate_authority_dir(authority_dir, workspace_root, must_exist=True)
    if not ok:
        return False, reason, []

    ledger_path = authority_dir / LEDGER_FILENAME
    if not ledger_path.exists():
        return False, "no_independent_authority", []

    key = _load_hmac_key(authority_dir)
    records: list[dict[str, Any]] = []
    for line in ledger_path.read_text(encoding="utf-8").splitlines():
        raw = line.strip()
        if not raw:
            continue
        try:
            rec = json.loads(raw)
        except json.JSONDecodeError:
            return False, "authority_record_missing", []
        if rec.get("schema") != AUTHORITY_SCHEMA:
            return False, "authority_record_missing", []
        mac = rec.get("authority_mac")
        if key is not None:
            if not isinstance(mac, str) or not hmac.compare_digest(mac, compute_record_mac(rec, key)):
                return False, "authority_mac_invalid", []
        elif mac is not None:
            return False, "authority_mac_invalid", []
        records.append(rec)
    return True, "ok", records


def _has_symlink_in_tree(root: Path) -> bool:
    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        base = Path(dirpath)
        for name in dirnames + filenames:
            st = os.lstat(base / name)
            if stat.S_ISLNK(st.st_mode):
                return True
    return False


def _has_retain_marker(disposable_root: Path, workspace_root: Path) -> bool:
    if (disposable_root / RETAIN_MARKER_FILENAME).exists() or (
        disposable_root / RETAIN_MARKER_FILENAME
    ).is_symlink():
        return True
    for dirpath, dirnames, filenames in os.walk(disposable_root, followlinks=False):
        if RETAIN_MARKER_FILENAME in dirnames or RETAIN_MARKER_FILENAME in filenames:
            return True
    checkpoints = workspace_root / "scratch" / "checkpoints.json"
    if checkpoints.exists() and not checkpoints.is_symlink():
        try:
            data = json.loads(checkpoints.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return True
        disp_real = os.path.realpath(disposable_root)
        text = json.dumps(data)
        if disp_real in text or disposable_root.name in text:
            return True
    return False


def bind_disposable_target(
    authority_dir: Path,
    *,
    task_id: str,
    revision: int,
    active_step: str,
    seat: str,
    claim_id: str,
    session_id: str | None,
    workspace_root: Path,
    disposable_root: Path,
    task_terminal: bool = True,
    authority_nonce: str | None = None,
) -> dict[str, Any]:
    """Bind a newly created disposable directory's realpath and (dev, ino) in the ledger."""
    if not disposable_root.exists() or disposable_root.is_symlink():
        raise ValueError("disposable_root must exist and not be a symlink")
    return append_record(
        authority_dir,
        "bind_target",
        task_id=task_id,
        revision=revision,
        active_step=active_step,
        seat=seat,
        claim_id=claim_id,
        session_id=session_id,
        workspace_root=workspace_root,
        disposable_root=disposable_root,
        task_terminal=task_terminal,
        authority_nonce=authority_nonce,
    )


def verify_cleanup_authority(
    workspace_root: Path,
    disposable_root: Path,
    current_data: dict[str, Any],
    *,
    session_id: str | None = None,
    nonce: str | None = None,
    require_target_exists: bool = True,
    allow_test_same_uid: bool = False,
    env: dict[str, str] | None = None,
    project_slug: str = DEFAULT_PROJECT_SLUG,
) -> tuple[bool, str, dict[str, Any]]:
    """Verify full Phase A out-of-workspace cleanup authority.

    Returns ``(ok, reason_code, details)``. Always fails closed on missing,
    forged, revoked, non-terminal, symlinked, same-user-writable, or flag-off
    state. When ``require_target_exists`` is False (pre-creation gate), the
    disposable root does not need to exist yet and ``(dev, ino)`` is verified
    later after creation via ``bind_disposable_target`` and a second call with
    ``require_target_exists=True``.
    """
    if not is_auto_cleanup_flag_enabled(env):
        return False, "cleanup_mode_not_enabled", {"flag": ENABLE_FLAG_ENV, "enabled": False}

    if current_data.get("cleanup_mode") != "new_task_scoped":
        return False, "cleanup_mode_not_enabled", {
            "cleanup_mode": current_data.get("cleanup_mode", "manual_only")
        }

    authority_dir = resolve_authority_dir(project_slug=project_slug, env=env)
    ok, reason, records = read_records(authority_dir, workspace_root=workspace_root)
    if not ok:
        return False, reason, {"authority_dir": str(authority_dir)}

    trust_ok, trust_err = verify_external_trust_root(
        authority_dir, allow_test_same_uid=allow_test_same_uid
    )
    if not trust_ok:
        return False, trust_err, {"authority_dir": str(authority_dir)}

    task_id = current_data.get("task_id")
    claim_id = current_data.get("claim_id")
    seat = current_data.get("claimed_by")
    if not claim_id:
        # After the final-step complete, CURRENT.json has claim_id=None but keeps
        # authority_ref="<task_id>:<claim_id>:<nonce>" from the task_close record.
        ref_parts = str(current_data.get("authority_ref") or "").split(":")
        if len(ref_parts) == 3 and ref_parts[0] == str(task_id) and ref_parts[1]:
            claim_id = ref_parts[1]
    if not task_id or not claim_id or not seat:
        return False, "authority_record_missing", {"missing_fields": True}

    matching = [
        r for r in records
        if r.get("task_id") == task_id and r.get("claim_id") == claim_id and r.get("seat") == seat
    ]
    if not matching:
        return False, "authority_record_missing", {"task_id": task_id, "claim_id": claim_id}

    if any(r.get("event") in {"release", "revoke"} for r in matching):
        return False, "authority_claim_revoked", {"claim_id": claim_id}

    expected_session = session_id if session_id is not None else current_data.get("session_id")
    recorded_sessions = {r.get("session_id") for r in matching if r.get("session_id")}
    if not expected_session or expected_session not in recorded_sessions:
        return False, "authority_session_mismatch", {"expected_session": expected_session}

    ws_real = os.path.realpath(workspace_root)
    if not any(r.get("workspace_root_real") == ws_real for r in matching):
        return False, "authority_workspace_mismatch", {"workspace_root_real": ws_real}

    cur_rev = current_data.get("revision")
    cur_step = current_data.get("active_step")
    close_records = [
        r for r in matching
        if r.get("event") == "task_close" and r.get("task_terminal") is True
    ]
    if current_data.get("task_terminal") is not True:
        return False, "task_not_terminal", {"task_terminal": current_data.get("task_terminal", False)}
    if not close_records:
        return False, "task_close_missing", {"claim_id": claim_id}

    if cur_rev is not None and not any(int(r.get("revision", -1)) == int(cur_rev) for r in close_records):
        return False, "authority_revision_mismatch", {"revision": cur_rev}
    if cur_step is not None and not any(r.get("active_step") == cur_step for r in close_records):
        return False, "authority_step_mismatch", {"active_step": cur_step}

    cur_nonce = current_data.get("authority_nonce")
    close_nonces = {r.get("authority_nonce") for r in close_records if r.get("authority_nonce")}
    if cur_nonce:
        if cur_nonce not in close_nonces:
            return False, "authority_nonce_mismatch", {"authority_nonce": cur_nonce}
        if nonce is not None and nonce != cur_nonce:
            return False, "authority_nonce_mismatch", {"nonce": nonce}
    cur_ref = current_data.get("authority_ref")
    if cur_ref:
        valid_refs = {f"{task_id}:{claim_id}:{n}" for n in close_nonces}
        if cur_ref not in valid_refs:
            return False, "authority_nonce_mismatch", {"authority_ref": cur_ref}

    disp_real = os.path.realpath(disposable_root)
    if not require_target_exists:
        if any(r.get("disposable_root_real") and r.get("disposable_root_real") != disp_real for r in close_records):
            return False, "authority_workspace_mismatch", {"disposable_root_real": disp_real}
        return True, "ok", {
            "authority_dir": str(authority_dir),
            "task_id": task_id,
            "claim_id": claim_id,
            "session_id": expected_session,
            "disposable_root_real": disp_real,
            "phase": "pre_create",
        }

    if not disposable_root.exists() or disposable_root.is_symlink():
        return False, "symlink_in_scratch", {"disposable_root": str(disposable_root)}

    dst = os.lstat(disposable_root)
    actual_dev_ino = {"dev": int(dst.st_dev), "ino": int(dst.st_ino)}
    disp_matches = [
        r for r in matching
        if r.get("disposable_root_real") == disp_real
        and r.get("dev_ino") == actual_dev_ino
        and (nonce is None or r.get("authority_nonce") == nonce)
    ]
    if not disp_matches:
        return False, "authority_workspace_mismatch", {
            "disposable_root_real": disp_real,
            "dev_ino": actual_dev_ino,
        }

    if _has_retain_marker(disposable_root, workspace_root):
        return False, "retention_marker_present", {"disposable_root": str(disposable_root)}

    if _has_symlink_in_tree(disposable_root):
        return False, "symlink_in_scratch", {"disposable_root": str(disposable_root)}

    return True, "ok", {
        "authority_dir": str(authority_dir),
        "task_id": task_id,
        "claim_id": claim_id,
        "session_id": expected_session,
        "disposable_root_real": disp_real,
        "dev_ino": actual_dev_ino,
    }
