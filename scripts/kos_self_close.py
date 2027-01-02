#!/usr/bin/env python3
"""KOS-KIT-SELF-CLOSE-480: Opt-in, bounded, fail-closed employee self-close wrapper.

Default mode is strictly read-only (dry-run). Cleanup runs ONLY when:
  1. --execute-cleanup is explicitly passed,
  2. The wrapper itself registered a brand-new, non-existing disposable subroot
     under --scratch-root (inside --workspace-root) for a trusted claim+session,
  3. The wrapped command exited 0 and the sealed SHA-256 evidence manifest verifies,
  4. Ancestry (st_dev, st_ino), ledger integrity, lock ownership, symlink/hardlink
     checks, and external reference checks all pass with zero violations.

Never performs broad workspace scans, never follows symlinks, never touches
unknown roots or other tasks, and emits structured before/after JSON receipts.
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
import uuid
from pathlib import Path
from typing import Any

SAFE_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$")
SCHEMA_VERSION = "kos.self_close.v1"
DEFAULT_MAX_DELETE_ITEMS = 10_000
DEFAULT_MAX_DELETE_BYTES = 100 * 1024 * 1024  # 100 MiB default cap


class SelfCloseError(Exception):
    """Fail-closed refusal error with deterministic reason code."""

    def __init__(self, code: str, message: str, exit_code: int = 2) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.exit_code = exit_code


def utc_now_iso() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()


def validate_identifier(value: str | None, field: str) -> str:
    if not value or not SAFE_ID_RE.match(value):
        raise SelfCloseError("invalid_identity", f"missing or invalid {field}")
    return value


def read_df_kib(path: Path) -> int:
    target = path
    while not target.exists() and target != target.parent:
        target = target.parent
    usage = shutil.disk_usage(target)
    return int(usage.free // 1024)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def check_no_symlink_components(path: Path, stop_at: Path | None = None) -> None:
    cur = path
    while True:
        if cur.is_symlink():
            raise SelfCloseError("symlink_ancestor", f"symlink detected in path ancestry: {cur}")
        if stop_at is not None and cur == stop_at:
            break
        if cur == cur.parent:
            break
        cur = cur.parent


def snapshot_ancestry(path: Path) -> list[dict[str, int | str]]:
    """Capture (path, st_dev, st_ino) for path and each existing parent up to root."""
    chain: list[dict[str, int | str]] = []
    cur = path
    while True:
        st = os.lstat(cur)
        if os.path.islink(cur):
            raise SelfCloseError("symlink_ancestor", f"symlink in ancestry: {cur}")
        chain.append({"path": str(cur), "dev": int(st.st_dev), "ino": int(st.st_ino)})
        if cur == cur.parent:
            break
        cur = cur.parent
    return chain


def verify_ancestry(expected: list[dict[str, int | str]]) -> None:
    for item in expected:
        p = Path(str(item["path"]))
        if not p.exists() and not p.is_symlink():
            raise SelfCloseError("ancestry_missing", f"ancestor disappeared: {p}")
        st = os.lstat(p)
        if os.path.islink(p):
            raise SelfCloseError("symlink_ancestor", f"ancestor became symlink: {p}")
        if int(st.st_dev) != int(item["dev"]) or int(st.st_ino) != int(item["ino"]):
            raise SelfCloseError("ancestry_changed", f"ancestor dev/ino changed: {p}")


def assert_contained(child: Path, parent: Path, label: str) -> None:
    try:
        child.relative_to(parent)
    except ValueError as exc:
        raise SelfCloseError("path_escape", f"{label} escapes allowed root {parent}: {child}") from exc
    if child == parent:
        raise SelfCloseError("path_equals_root", f"{label} must be a fresh subdirectory inside {parent}")


def validate_ledger(ledger_path: Path) -> list[dict[str, Any]]:
    if not ledger_path.exists():
        return []
    if ledger_path.is_symlink():
        raise SelfCloseError("symlink_ledger", f"ledger must not be a symlink: {ledger_path}")
    records: list[dict[str, Any]] = []
    try:
        raw = ledger_path.read_text(encoding="utf-8")
    except OSError as exc:
        raise SelfCloseError("ledger_unreadable", f"cannot read ledger: {exc}") from exc
    for idx, line in enumerate(raw.splitlines(), start=1):
        if not line.strip():
            continue
        try:
            obj = json.loads(line)
        except json.JSONDecodeError as exc:
            raise SelfCloseError("ledger_corrupt", f"corrupt JSONL line {idx} in {ledger_path}") from exc
        if not isinstance(obj, dict) or "schema" not in obj:
            raise SelfCloseError("ledger_corrupt", f"invalid ledger record at line {idx}")
        records.append(obj)
    return records


def append_ledger(ledger_path: Path, record: dict[str, Any]) -> None:
    ledger_path.parent.mkdir(parents=True, exist_ok=True)
    line = json.dumps(record, sort_keys=True) + "\n"
    fd = os.open(str(ledger_path), os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o644)
    try:
        os.write(fd, line.encode("utf-8"))
        os.fsync(fd)
    finally:
        os.close(fd)


def acquire_lock(lock_path: Path, payload: dict[str, Any]) -> None:
    try:
        fd = os.open(str(lock_path), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
    except FileExistsError as exc:
        raise SelfCloseError("concurrent_writer", f"lock already held: {lock_path}") from exc
    try:
        os.write(fd, (json.dumps(payload, sort_keys=True) + "\n").encode("utf-8"))
        os.fsync(fd)
    finally:
        os.close(fd)


def release_lock(lock_path: Path, expected_nonce: str) -> None:
    if not lock_path.exists():
        return
    try:
        data = json.loads(lock_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return
    if data.get("nonce") == expected_nonce:
        lock_path.unlink(missing_ok=True)


ACTIVE_CURRENT_STATES = frozenset({"CLAIMED", "IN_PROGRESS"})
ACTIVE_BOARD_STATES = frozenset({"工作中", "WORKING", "CLAIMED", "ACTIVE", "BUSY"})


def _map_to_real_root(raw_path: Path, ws_abs: Path, ws_real: Path) -> Path:
    try:
        rel = raw_path.relative_to(ws_abs)
        return ws_real / rel
    except ValueError:
        return raw_path


def _match_board_row(
    board_path: Path,
    task_id: str,
    seat: str,
    claim_id: str,
    session_id: str,
) -> tuple[bool, str | None]:
    if not board_path.exists():
        return False, "board_missing"
    if board_path.is_symlink() or not board_path.is_file():
        return False, "board_invalid"
    try:
        raw = board_path.read_text(encoding="utf-8")
    except OSError:
        return False, "board_unreadable"

    stripped = raw.strip()
    if not stripped:
        return False, "board_empty"

    # Optional structured JSON board format (for deterministic tooling/fixtures).
    if stripped.startswith("{") or stripped.startswith("["):
        try:
            payload = json.loads(stripped)
        except json.JSONDecodeError:
            return False, "board_corrupt"
        rows: list[Any] = []
        if isinstance(payload, list):
            rows = payload
        elif isinstance(payload, dict):
            if isinstance(payload.get("rows"), list):
                rows = payload["rows"]
            elif isinstance(payload.get("seats"), dict):
                for s_name, info in payload["seats"].items():
                    if isinstance(info, dict):
                        entry = dict(info)
                        entry.setdefault("seat", s_name)
                        rows.append(entry)
        for row in rows:
            if not isinstance(row, dict):
                continue
            r_seat = str(row.get("seat") or "").strip()
            r_state = str(row.get("state") or row.get("status") or "").strip()
            r_task = str(row.get("task_id") or row.get("task") or "").strip()
            if r_seat != seat or r_state not in ACTIVE_BOARD_STATES or r_task != task_id:
                continue
            if row.get("claim_id") is not None and str(row.get("claim_id")) != claim_id:
                return False, "board_claim_mismatch"
            if row.get("session_id") is not None and str(row.get("session_id")) != session_id:
                return False, "board_session_mismatch"
            return True, None
        return False, "board_identity_mismatch"

    # Markdown table or kos-board.py plain text rows.
    for line in raw.splitlines():
        s = line.strip()
        if not s or s.startswith("#") or s.startswith("---"):
            continue
        if "|" in s:
            cols = [c.strip() for c in s.strip("|").split("|")]
            if len(cols) < 3:
                continue
            r_seat, r_state, r_task = cols[0], cols[1], cols[2].split()[0] if cols[2].split() else ""
            if r_seat == seat and r_state in ACTIVE_BOARD_STATES and r_task == task_id:
                return True, None
        else:
            parts = s.split()
            if len(parts) < 3:
                continue
            r_seat, r_state, r_task = parts[0], parts[1], parts[2]
            if r_seat == seat and r_state in ACTIVE_BOARD_STATES and r_task == task_id:
                return True, None
    return False, "board_identity_mismatch"


def verify_identity_binding(
    current_path: Path,
    board_path: Path,
    task_id: str,
    seat: str,
    claim_id: str,
    session_id: str,
    ws_root: Path | None = None,
    *,
    disposable_root: Path | None = None,
    require_target_exists: bool = True,
    nonce: str | None = None,
    allow_test_same_uid: bool = False,
) -> tuple[bool, str | None]:
    """Cross-check CLI identity against CURRENT.json and board state (fail closed)."""
    if ws_root is not None:
        canonical = (("current", current_path, ws_root / "CURRENT.json"), ("board", board_path, ws_root / "BOARD.md"))
        for label, target, expected_canonical in canonical:
            try:
                target.relative_to(ws_root)
            except ValueError:
                return False, f"{label}_outside_workspace"
            try:
                check_no_symlink_components(target, stop_at=ws_root)
            except SelfCloseError:
                return False, f"{label}_symlink_ancestor"
            target_real = Path(os.path.realpath(target))
            try:
                target_real.relative_to(ws_root)
            except ValueError:
                return False, f"{label}_outside_workspace"
            if target != expected_canonical or target_real != expected_canonical:
                return False, f"{label}_alternate_path_refused"

    if not current_path.exists():
        return False, "current_missing"
    if current_path.is_symlink() or not current_path.is_file():
        return False, "current_invalid"
    try:
        cur = json.loads(current_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return False, "current_corrupt"
    if not isinstance(cur, dict):
        return False, "current_corrupt"

    if str(cur.get("task_id") or "") != task_id:
        return False, "current_task_mismatch"
    if str(cur.get("state") or "") not in ACTIVE_CURRENT_STATES:
        return False, "current_state_invalid"
    cur_claim = cur.get("claim_id")
    if not cur_claim or str(cur_claim) != claim_id:
        return False, "current_claim_mismatch"
    cur_claimed_by = cur.get("claimed_by")
    if not cur_claimed_by or str(cur_claimed_by) not in {seat, session_id}:
        return False, "current_seat_mismatch"
    cur_session = cur.get("session_id")
    if not cur_session:
        return False, "current_session_missing"
    if str(cur_session) != session_id:
        return False, "current_session_mismatch"
    cur_badge = cur.get("badge_claimed_by")
    if cur_badge is not None and str(cur_badge) not in {seat, session_id}:
        return False, "current_badge_mismatch"

    board_ok, board_err = _match_board_row(board_path, task_id, seat, claim_id, session_id)
    if not board_ok:
        return False, board_err
    # Phase A kill switch / default-OFF guard: restores no_independent_authority
    # whenever KOS_ENABLE_NEW_TASK_AUTO_CLEANUP != "1".
    _sdir = str(Path(__file__).resolve().parent)
    if _sdir not in sys.path:
        sys.path.insert(0, _sdir)
    import kos_authority
    if not kos_authority.is_auto_cleanup_flag_enabled():
        return False, "no_independent_authority"
    if ws_root is None:
        return False, "no_independent_authority"
    target_root = disposable_root if disposable_root is not None else Path(str(cur.get("disposable_root") or ws_root / "scratch"))
    auth_ok, auth_err, _ = kos_authority.verify_cleanup_authority(
        workspace_root=ws_root,
        disposable_root=target_root,
        current_data=cur,
        session_id=session_id,
        nonce=nonce,
        require_target_exists=require_target_exists,
        allow_test_same_uid=allow_test_same_uid,
    )
    if not auth_ok:
        return False, auth_err
    return True, None


def verify_evidence_manifest(
    manifest_path: Path | None,
    ws_root: Path | None = None,
) -> tuple[bool, str | None, str | None]:
    if manifest_path is None:
        return False, None, "evidence_manifest_missing"
    if manifest_path.is_symlink() or not manifest_path.is_file():
        return False, None, "evidence_manifest_invalid"
    if ws_root is not None:
        try:
            manifest_path.relative_to(ws_root)
        except ValueError:
            return False, None, "evidence_manifest_outside_workspace"
        try:
            check_no_symlink_components(manifest_path, stop_at=ws_root)
        except SelfCloseError:
            return False, None, "evidence_manifest_symlink"
        manifest_real = Path(os.path.realpath(manifest_path))
        try:
            manifest_real.relative_to(ws_root)
        except ValueError:
            return False, None, "evidence_manifest_outside_workspace"
    try:
        manifest_sha = sha256_file(manifest_path)
        lines = manifest_path.read_text(encoding="utf-8").splitlines()
    except OSError:
        return False, None, "evidence_manifest_unreadable"

    base_dir = manifest_path.parent
    checked = 0
    for line in lines:
        stripped = line.strip()
        if not stripped:
            continue
        parts = stripped.split(None, 1)
        if len(parts) != 2:
            return False, manifest_sha, "evidence_manifest_malformed"
        expected_sha, rel = parts[0].strip(), parts[1].strip().lstrip("*")
        if len(expected_sha) != 64 or "\x00" in rel:
            return False, manifest_sha, "evidence_manifest_malformed"
        rel_path = Path(rel)
        if not rel_path.is_absolute() and ".." in rel_path.parts:
            return False, manifest_sha, "evidence_path_outside_workspace"
        target = Path(os.path.abspath(rel_path if rel_path.is_absolute() else (base_dir / rel_path)))
        if ws_root is not None:
            ws_target = target
            try:
                ws_target.relative_to(ws_root)
            except ValueError:
                return False, manifest_sha, "evidence_path_outside_workspace"
            if target.is_symlink():
                return False, manifest_sha, "evidence_file_symlink"
            target_real = Path(os.path.realpath(target))
            try:
                target_real.relative_to(ws_root)
            except ValueError:
                return False, manifest_sha, "evidence_path_outside_workspace"
        if target.is_symlink() or not target.is_file():
            return False, manifest_sha, "evidence_file_missing"
        if sha256_file(target) != expected_sha:
            return False, manifest_sha, "evidence_hash_mismatch"
        checked += 1
    if checked == 0:
        return False, manifest_sha, "evidence_manifest_empty"
    return True, manifest_sha, None


def has_external_reference(disposable_root: Path, ref_files: list[Path]) -> str | None:
    needle = str(disposable_root)
    name = disposable_root.name
    parent_rel = f"{disposable_root.parent.name}/{name}" if disposable_root.parent.name else name
    short_re = (
        re.compile(rf"(?<![A-Za-z0-9_.-]){re.escape(name)}(?![A-Za-z0-9_.-])")
        if name
        else None
    )
    for rf in ref_files:
        if not rf.exists() or rf.is_symlink() or not rf.is_file():
            continue
        try:
            text = rf.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        if needle in text or parent_rel in text:
            return f"external_reference:{rf.name}"
        if len(name) >= 8 and name in text:
            return f"external_reference:{rf.name}"
        if short_re is not None and short_re.search(text):
            return f"external_reference:{rf.name}"
    return None


def inspect_disposable_tree(
    root: Path,
    root_dev: int,
    max_items: int,
    max_bytes: int,
) -> tuple[list[Path], list[Path], int, list[str]]:
    """Inspect disposable root without following symlinks.

    Returns (files_to_delete, dirs_to_delete_bottom_up, total_bytes, violations).
    """
    files: list[Path] = []
    dirs: list[Path] = []
    total_bytes = 0
    violations: list[str] = []

    if not root.exists() and not root.is_symlink():
        return [], [], 0, []
    st_root = os.lstat(root)
    if os.path.islink(root):
        return [], [], 0, ["symlink_disposable_root"]
    if int(st_root.st_dev) != root_dev:
        return [], [], 0, ["cross_device_root"]

    for dirpath, dirnames, filenames in os.walk(root, topdown=False, followlinks=False):
        dp = Path(dirpath)
        for fn in filenames:
            fp = dp / fn
            st = os.lstat(fp)
            if os.path.islink(fp):
                violations.append(f"symlink_in_root:{fp.name}")
                continue
            if int(st.st_dev) != root_dev:
                violations.append(f"cross_device_file:{fp.name}")
                continue
            if not os.path.isfile(fp):
                violations.append(f"non_regular_file:{fp.name}")
                continue
            if int(st.st_nlink) > 1:
                violations.append(f"hardlink_in_root:{fp.name}")
                continue
            total_bytes += int(st.st_size)
            files.append(fp)
        for dn in dirnames:
            child_d = dp / dn
            if child_d.is_symlink():
                violations.append(f"symlink_dir_in_root:{child_d.name}")
            else:
                dirs.append(child_d)
        if dp != root:
            dirs.append(dp)

    if len(files) > max_items:
        violations.append(f"exceeds_item_cap:{len(files)}>{max_items}")
    if total_bytes > max_bytes:
        violations.append(f"exceeds_byte_cap:{total_bytes}>{max_bytes}")

    # Deduplicate dirs while preserving bottom-up order
    seen: set[Path] = set()
    ordered_dirs: list[Path] = []
    for d in dirs:
        if d not in seen:
            seen.add(d)
            ordered_dirs.append(d)
    ordered_dirs.sort(key=lambda p: len(p.parts), reverse=True)
    return files, ordered_dirs, total_bytes, violations


def tree_size_bytes(root: Path) -> int:
    if not root.exists() or root.is_symlink():
        return 0
    total = 0
    for dirpath, _, filenames in os.walk(root, followlinks=False):
        dp = Path(dirpath)
        for fn in filenames:
            fp = dp / fn
            try:
                st = os.lstat(fp)
                if not os.path.islink(fp) and os.path.isfile(fp):
                    total += int(st.st_size)
            except OSError:
                continue
    return total


def write_receipt(path: Path | None, receipt: dict[str, Any]) -> None:
    text = json.dumps(receipt, indent=2, sort_keys=True) + "\n"
    if path is not None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    sys.stdout.write(text)


def run_wrapper(args: argparse.Namespace, *, allow_test_same_uid: bool = False) -> int:
    task_id = validate_identifier(args.task_id, "task_id")
    seat = validate_identifier(args.seat, "seat")
    claim_id = validate_identifier(args.claim_id, "claim_id")
    session_id = validate_identifier(args.session_id, "session_id")
    nonce = validate_identifier(args.nonce or uuid.uuid4().hex, "nonce")

    if args.budget_kib <= 0:
        raise SelfCloseError("invalid_budget", "--budget-kib must be > 0")

    ws_root = Path(os.path.realpath(args.workspace_root))
    scratch_root_raw = Path(os.path.abspath(args.scratch_root))
    # Map macOS /var -> /private/var only for the workspace root prefix itself.
    ws_abs = Path(os.path.abspath(args.workspace_root))
    try:
        scratch_rel = scratch_root_raw.relative_to(ws_abs)
        scratch_root = ws_root / scratch_rel
    except ValueError:
        scratch_root = scratch_root_raw
    disp_raw = Path(os.path.abspath(args.disposable_root))
    try:
        disp_rel = disp_raw.relative_to(ws_abs)
        disposable_root = ws_root / disp_rel
    except ValueError:
        disposable_root = disp_raw
    ledger_path = Path(os.path.abspath(args.ledger_path)) if args.ledger_path else (scratch_root / ".kos-self-close-ledger.jsonl")
    receipt_path = Path(os.path.abspath(args.receipt_path)) if args.receipt_path else None
    manifest_raw = Path(os.path.abspath(args.evidence_manifest)) if args.evidence_manifest else None
    manifest_path = _map_to_real_root(manifest_raw, ws_abs, ws_root) if manifest_raw is not None else None
    current_raw = Path(os.path.abspath(args.current_path)) if args.current_path else (ws_root / "CURRENT.json")
    current_path = _map_to_real_root(current_raw, ws_abs, ws_root)
    board_raw = Path(os.path.abspath(args.board_path)) if args.board_path else (ws_root / "BOARD.md")
    board_path = _map_to_real_root(board_raw, ws_abs, ws_root)
    ref_files = [Path(os.path.abspath(p)) for p in (args.ref_file or [])]

    assert_contained(scratch_root, ws_root, "scratch_root")
    assert_contained(disposable_root, scratch_root, "disposable_root")
    check_no_symlink_components(scratch_root, stop_at=ws_root)
    check_no_symlink_components(disposable_root.parent, stop_at=ws_root)

    if not ws_root.is_dir():
        raise SelfCloseError("workspace_missing", f"workspace root missing: {ws_root}")
    if not scratch_root.is_dir():
        raise SelfCloseError("scratch_missing", f"scratch root missing: {scratch_root}")
    if disposable_root.exists() or disposable_root.is_symlink():
        raise SelfCloseError("existing_state", f"disposable root already exists: {disposable_root}")

    # Reject alternate identity sources unconditionally, even in dry_run and even inside ws_root.
    # Symlink ancestry is checked first so a swapped ancestor reports its own reason code
    # instead of being masked by the canonical-name refusal.
    for label, target, expected_canonical in (
        ("current", current_path, ws_root / "CURRENT.json"),
        ("board", board_path, ws_root / "BOARD.md"),
    ):
        try:
            target.relative_to(ws_root)
        except ValueError:
            raise SelfCloseError(f"{label}_outside_workspace", f"{label} path outside workspace: {target}")
        try:
            check_no_symlink_components(target, stop_at=ws_root)
        except SelfCloseError as exc:
            raise SelfCloseError(f"{label}_symlink_ancestor", exc.message) from exc
        if target != expected_canonical:
            raise SelfCloseError(f"{label}_alternate_path_refused", f"alternate {label} path refused: {target}")

    if args.execute_cleanup:
        id_ok, id_err = verify_identity_binding(
            current_path,
            board_path,
            task_id,
            seat,
            claim_id,
            session_id,
            ws_root=ws_root,
            disposable_root=disposable_root,
            require_target_exists=False,
            nonce=nonce,
            allow_test_same_uid=allow_test_same_uid,
        )
        if not id_ok:
            raise SelfCloseError(id_err or "identity_binding_failed", f"identity binding failed before execute-cleanup: {id_err}")

    # Validate existing ledger BEFORE creating anything
    _ = validate_ledger(ledger_path)

    ancestry = snapshot_ancestry(disposable_root.parent)
    before_df_kib = read_df_kib(ws_root)
    lock_path = disposable_root.parent / f".{disposable_root.name}.selfclose.lock"
    acquire_lock(lock_path, {"task_id": task_id, "seat": seat, "claim_id": claim_id, "session_id": session_id, "nonce": nonce})

    cmd_rc = 0
    trash_entry_id: str | None = None
    trash_preview_sha: str | None = None
    skip_reasons_pre: list[str] = []
    try:
        os.mkdir(disposable_root, 0o700)
        root_dev = int(os.lstat(disposable_root).st_dev)
        cur_data: dict[str, Any] | None = None
        if args.execute_cleanup:
            _sdir = str(Path(__file__).resolve().parent)
            if _sdir not in sys.path:
                sys.path.insert(0, _sdir)
            import kos_authority
            if kos_authority.is_auto_cleanup_flag_enabled():
                cur_data = json.loads(current_path.read_text(encoding="utf-8"))
                kos_authority.bind_disposable_target(
                    kos_authority.resolve_authority_dir(),
                    task_id=task_id,
                    revision=int(cur_data.get("revision", 0)),
                    active_step=str(cur_data.get("active_step") or ""),
                    seat=seat,
                    claim_id=claim_id,
                    session_id=session_id,
                    workspace_root=ws_root,
                    disposable_root=disposable_root,
                    task_terminal=bool(cur_data.get("task_terminal", False)),
                    authority_nonce=nonce,
                )
                # 523: register the freshly created disposable root (realpath + dev/ino)
                # in the mandatory whitelist BEFORE any cleanup decision can be made.
                import kos_cleanup_trash
                reg = kos_cleanup_trash.register_entry(
                    workspace_root=ws_root,
                    task_id=task_id,
                    claim_id=claim_id,
                    session_id=session_id,
                    seat=seat,
                    step=str(cur_data.get("active_step") or ""),
                    disposable_root=disposable_root,
                    nonce=nonce,
                )
                if reg.get("ok"):
                    trash_entry_id = reg.get("entry_id")
                else:
                    skip_reasons_pre.append(str(reg.get("refusal_code") or "whitelist_unreadable"))
        append_ledger(
            ledger_path,
            {
                "schema": SCHEMA_VERSION,
                "event": "register",
                "task_id": task_id,
                "seat": seat,
                "claim_id": claim_id,
                "session_id": session_id,
                "nonce": nonce,
                "disposable_root": str(disposable_root),
                "budget_kib": args.budget_kib,
                "before_df_kib": before_df_kib,
                "ancestry": ancestry,
                "ts": utc_now_iso(),
            },
        )

        # Execute wrapped command (if supplied)
        cmd = list(args.command or [])
        if cmd and cmd[0] == "--":
            cmd = cmd[1:]
        if cmd:
            env = dict(os.environ)
            env["KOS_SELF_CLOSE_ROOT"] = str(disposable_root)
            env["KOS_SELF_CLOSE_NONCE"] = nonce
            proc = subprocess.run(cmd, env=env)
            cmd_rc = int(proc.returncode)

        skip_reasons: list[str] = list(skip_reasons_pre)
        if cmd_rc != 0:
            skip_reasons.append(f"command_failed_rc_{cmd_rc}")

        # Re-verify ancestry & ledger before inspecting/cleaning
        try:
            verify_ancestry(ancestry)
        except SelfCloseError as exc:
            skip_reasons.append(exc.code)

        try:
            _ = validate_ledger(ledger_path)
        except SelfCloseError as exc:
            skip_reasons.append(exc.code)

        manifest_ok, manifest_sha, manifest_err = verify_evidence_manifest(manifest_path, ws_root=ws_root)
        if not manifest_ok and manifest_err:
            skip_reasons.append(manifest_err)

        ref_err = has_external_reference(disposable_root, ref_files)
        if ref_err:
            skip_reasons.append(ref_err)

        # Re-verify identity binding immediately before deletion
        if args.execute_cleanup:
            id_ok_post, id_err_post = verify_identity_binding(
                current_path,
                board_path,
                task_id,
                seat,
                claim_id,
                session_id,
                ws_root=ws_root,
                disposable_root=disposable_root,
                require_target_exists=True,
                nonce=nonce,
                allow_test_same_uid=allow_test_same_uid,
            )
            if not id_ok_post:
                skip_reasons.append(f"post_run_{id_err_post or 'identity_binding_failed'}")

        files, dirs, total_bytes, violations = inspect_disposable_tree(
            disposable_root, root_dev, args.max_delete_items, args.max_delete_bytes
        )
        skip_reasons.extend(violations)

        mode = "execute" if args.execute_cleanup else "dry_run"
        deleted_count = 0
        deleted_bytes = 0
        moved_count = 0
        moved_bytes = 0
        trash_sink: str | None = None
        trash_restore_command: str | None = None
        trash_audit_line: str | None = None
        status = "dry_run_ready"

        if skip_reasons:
            status = "preserved_refused" if cmd_rc == 0 else "preserved_failure"
        elif args.execute_cleanup:
            # 523: the legacy unlink/rmdir sink is replaced by ONE reversible
            # same-volume move into the project-private trash. No Path.unlink,
            # Path.rmdir, shutil.rmtree or permanent-delete route remains here.
            try:
                os.nice(15)
            except OSError:
                pass
            _sdir = str(Path(__file__).resolve().parent)
            if _sdir not in sys.path:
                sys.path.insert(0, _sdir)
            import kos_cleanup_trash
            if not trash_entry_id:
                skip_reasons.append("whitelist_entry_missing")
            else:
                prev = kos_cleanup_trash.preview_entry(
                    entry_id=trash_entry_id,
                    workspace_root=ws_root,
                    current_path=current_path,
                    allow_test_same_uid=allow_test_same_uid,
                )
                if prev.get("would_move") and prev.get("preview_sha256"):
                    trash_preview_sha = str(prev["preview_sha256"])
                    trash_restore_command = prev.get("restore_command")
                    mv = kos_cleanup_trash.move_entry(
                        entry_id=trash_entry_id,
                        workspace_root=ws_root,
                        current_path=current_path,
                        from_preview=trash_preview_sha,
                        allow_test_same_uid=allow_test_same_uid,
                    )
                    moved_count = int(mv.get("moved_count", 0))
                    moved_bytes = int(mv.get("moved_bytes", 0))
                    trash_sink = mv.get("sink_real")
                    trash_restore_command = mv.get("restore_command") or trash_restore_command
                    trash_audit_line = mv.get("audit_line")
                    if not mv.get("ok"):
                        skip_reasons.append(str(mv.get("refusal_code") or "move_refused"))
                else:
                    skip_reasons.append(str(prev.get("refusal_code") or "move_refused"))
            status = "cleaned" if (not skip_reasons and moved_count == 1) else "cleaned_partial"
        else:
            status = "dry_run_ready"

        retained_bytes = tree_size_bytes(disposable_root)
        after_df_kib = read_df_kib(ws_root)

        receipt: dict[str, Any] = {
            "schema": SCHEMA_VERSION,
            "task_id": task_id,
            "seat": seat,
            "claim_id": claim_id,
            "session_id": session_id,
            "nonce": nonce,
            "mode": mode,
            "status": status,
            "command_rc": cmd_rc,
            "disposable_root": str(disposable_root),
            "before_df_kib": before_df_kib,
            "after_df_kib": after_df_kib,
            "budget_kib": args.budget_kib,
            "candidate_bytes": total_bytes,
            "deleted_count": deleted_count,
            "deleted_bytes": deleted_bytes,
            "moved_count": moved_count,
            "moved_bytes": moved_bytes,
            "trash_entry_id": trash_entry_id,
            "trash_sink_real": trash_sink,
            "trash_restore_command": trash_restore_command,
            "trash_audit_line": trash_audit_line,
            "retained_bytes": retained_bytes,
            "skip_reasons": skip_reasons,
            "manifest_sha256": manifest_sha,
            "ledger_path": str(ledger_path),
            "ts": utc_now_iso(),
        }
        append_ledger(
            ledger_path,
            {
                "schema": SCHEMA_VERSION,
                "event": "closeout",
                "task_id": task_id,
                "seat": seat,
                "claim_id": claim_id,
                "session_id": session_id,
                "nonce": nonce,
                "status": status,
                "deleted_count": deleted_count,
                "deleted_bytes": deleted_bytes,
                "retained_bytes": retained_bytes,
                "skip_reasons": skip_reasons,
                "manifest_sha256": manifest_sha,
                "ts": utc_now_iso(),
            },
        )
        write_receipt(receipt_path, receipt)
        if cmd_rc != 0:
            return cmd_rc
        if skip_reasons and args.execute_cleanup:
            # preserved_refused keeps the 520 baseline exit code 3 (nothing moved).
            return 3
        return 0
    finally:
        release_lock(lock_path, nonce)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Opt-in fail-closed employee self-close wrapper")
    p.add_argument("--task-id", required=True)
    p.add_argument("--seat", required=True)
    p.add_argument("--claim-id", required=True)
    p.add_argument("--session-id", required=True)
    p.add_argument("--nonce", default=None)
    p.add_argument("--workspace-root", required=True)
    p.add_argument("--scratch-root", required=True)
    p.add_argument("--disposable-root", required=True)
    p.add_argument("--budget-kib", type=int, default=102400)
    p.add_argument("--ledger-path", default=None)
    p.add_argument("--receipt-path", default=None)
    p.add_argument("--evidence-manifest", default=None)
    p.add_argument("--ref-file", action="append", default=[])
    p.add_argument("--max-delete-items", type=int, default=DEFAULT_MAX_DELETE_ITEMS)
    p.add_argument("--max-delete-bytes", type=int, default=DEFAULT_MAX_DELETE_BYTES)
    p.add_argument("--current-path", default=None)
    p.add_argument("--board-path", default=None)
    p.add_argument("--execute-cleanup", action="store_true", default=False)
    p.add_argument("command", nargs=argparse.REMAINDER)
    return p


def main(argv: list[str] | None = None, *, allow_test_same_uid: bool = False) -> int:
    """CLI entry. ``allow_test_same_uid`` is keyword-only and test-only."""
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return run_wrapper(args, allow_test_same_uid=allow_test_same_uid)
    except SelfCloseError as exc:
        err = {
            "schema": SCHEMA_VERSION,
            "status": "refused",
            "error_code": exc.code,
            "error": exc.message,
            "deleted_count": 0,
            "deleted_bytes": 0,
            "moved_count": 0,
            "moved_bytes": 0,
            "ts": utc_now_iso(),
        }
        sys.stdout.write(json.dumps(err, indent=2, sort_keys=True) + "\n")
        return exc.exit_code


if __name__ == "__main__":
    raise SystemExit(main())
