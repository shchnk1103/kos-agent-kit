#!/usr/bin/env python3
"""Read-only cleanup review (KOS-KIT-CLEANUP-REVIEW-527, R0 policy + R1 read-only subset).

Scope and boundaries
--------------------
This tool is the read-only subset of the review design:
  * ``trigger`` compares one routine ``kos.close_preview.v2`` preview for ONE
    explicitly scoped task candidate (no workspace discovery) against the
    review trigger rules; it never clears a candidate.
  * ``check`` reports bounded read-only facts for ONE explicitly declared task
    directory (identity, lifecycle, inventory digest, evidence digest, patch
    and worktree indicators, writer indicators, reuse indicators).
  * ``show`` renders a readable review from an explicit JSON input (file or
    stdin) or from a frozen-history evidence directory (524/525/526).

There is NO record/application-request/validate-authorization verb, NO review
database, NO persistence, NO cleanup, NO move, NO delete, NO flag change and
NO grant of authority.  Every verb is strictly read-only: the tool creates no
logs, caches, temp files, records, locks or changes in the candidate, the
workspace, a repository or HOME.  Phase C automatic cleanup remains NO-GO and
``no_independent_authority`` is permanent until a separate design, review and
Human approval provide an independent trust root.

Status codes (stable machine-readable stdout)
---------------------------------------------
trigger : ``review_triggered`` | ``no_review_needed`` | ``refused``
check   : ``checked`` | ``refused``
show    : ``rendered`` | ``refused`` | ``history_verified`` | ``history_unverified``

Exit codes: 0 when a structured verdict JSON was produced (including
``refused``); 2 for an unsupported verb, unsupported option or execution
switch (a JSON refusal is still printed to stdout).

Every verdict carries ``authorization`` = "none", ``read_only`` = true,
``candidate_mutated`` = false, ``deleted_bytes`` = 0 and ``deleted_count`` = 0.
Output never contains an actionable cleanup command or permission list and
never echoes historical authorization text.
"""

from __future__ import annotations

import errno
import hashlib
import json
import os
import re
import stat
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any

sys.dont_write_bytecode = True

# --------------------------------------------------------------------------
# Constants and vocabularies
# --------------------------------------------------------------------------

MODULE_SCHEMA = "kos.cleanup_review.v1"
TRIGGER_SCHEMA = "kos.cleanup_review_trigger.v1"
CHECK_SCHEMA = "kos.cleanup_review_check.v1"
SHOW_SCHEMA = "kos.cleanup_review_show.v1"
HISTORY_SCHEMA = "kos.cleanup_review_history.v1"

PROVIDER_FILENAME = "kos_close_preview.py"
PROVIDER_SHA256 = "35f38a11f45a185ab4dcef8df009b32890ccdd62277b709a3ddff010585dd912"
PROVIDER_SCHEMA = "kos.close_preview.v2"
PROVIDER_MODE = "preview_read_only"

POLICY_DOC = "docs/cleanup-review-policy.md"

SAFE_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$")
SHA256_RE = re.compile(r"^sha256:[0-9a-f]{64}$")
HEX64_RE = re.compile(r"^[0-9a-f]{64}$")

DEFAULT_PROVIDER_TIMEOUT = 30.0
MAX_PROVIDER_TIMEOUT = 120.0
MAX_PREVIEW_BYTES = 8 * 1024 * 1024
MAX_INPUT_BYTES = 4 * 1024 * 1024

DEFAULT_MAX_DEPTH = 6
DEFAULT_MAX_ENTRIES = 2000
DEFAULT_MAX_BYTES = 64 * 1024 * 1024
DEFAULT_MAX_SECONDS = 10.0
TEXT_FILE_MAX_BYTES = 2 * 1024 * 1024
GIT_TIMEOUT_SECONDS = 5.0
LSOF_TIMEOUT_SECONDS = 5.0

DEFAULT_MAX_PROTECTED_HITS = 200

# Disposition vocabulary (review note items); never end with "unmerged, HOLD".
ITEM_DISPOSITIONS = (
    "useful_port_candidate",
    "obsolete_proven",
    "diagnostic_record",
    "unique_archive",
    "rejected_experiment",
    "unresolved",
)

REVIEWER_IDENTITY_FIELDS = ("name", "role", "runtime")

# Triggers: age and size are never triggers and never arguments.
TRIGGERS = (
    "unknowns_nonempty",
    "preview_refused",
    "preview_unsafe_inventory",
    "preview_inventory_truncated",
    "no_independent_authority",
    "unmerged_or_dirty_work",
    "contradictory_status",
    "sole_evidence",
    "legacy_gap",
    "registered_worktree_or_shared_gitdir",
    "active_reference_or_writer",
    "non_terminal_or_reused",
    "disputed_or_inaccessible",
    "protected_paths_present",
    "symlink_present",
    "hardlink_present",
)

# Documented refusal reasons (design section 4.7 plus this read-only subset).
REFUSAL_REASONS = (
    "review_candidate_not_absolute",
    "review_candidate_symlink",
    "review_candidate_missing",
    "review_candidate_not_directory",
    "review_candidate_outside_project",
    "review_candidate_inaccessible",
    "review_scope_violation",
    "review_identity_conflict",
    "review_lookup_budget_exceeded",
    "review_unresolved_items",
    "review_record_schema_invalid",
    "review_record_identity_missing",
    "review_inventory_digest_mismatch",
    "review_evidence_stale",
    "review_not_completed",
    "review_authorization_missing",
    "review_authorization_expired",
    "review_authorization_used",
    "review_authorization_scope_mismatch",
    "review_forged_approval_ignored",
    "review_no_independent_authority",
    "protected_path",
    "automatic_cleanup_out_of_scope",
    "review_task_mismatch",
    "review_step_mismatch",
    "review_revision_mismatch",
    "dev_ino_mismatch",
    "snapshot_changed",
    "provider_missing",
    "provider_digest_mismatch",
    "provider_timeout",
    "provider_nonzero_exit",
    "provider_output_too_large",
    "provider_capture_failed",
    "preview_malformed_json",
    "preview_schema_invalid",
    "preview_mode_invalid",
    "preview_task_mismatch",
    "preview_containment_invalid",
    "preview_metadata_unstable",
    "preview_safety_invalid",
    "preview_eligibility_unexpected",
    "preview_mutation_detected",
    "input_missing",
    "input_unreadable",
    "input_too_large",
    "input_malformed_json",
    "unsupported_verb",
    "unsupported_option",
    "execution_switch_refused",
    "unexpected_argument",
    "missing_option_value",
    "invalid_option_value",
    "history_input_missing",
    "history_input_malformed",
    "history_input_symlink",
    "history_schema_unsupported",
    "history_receipt_digest_mismatch",
    "history_report_digest_mismatch",
    "history_report_binding_mismatch",
    "history_current_stale",
    "history_anchor_mismatch",
    "history_path_missing",
    "history_path_conflict",
    "history_duplicate_row",
    "history_order_invalid",
    "history_item_not_removed",
    "history_counts_mismatch",
    "history_postcondition_missing",
    "history_identity_mismatch",
    "history_chronology_invalid",
    "history_protected_changed",
    "history_ups_reconcile_invalid",
)

VERBS = ("trigger", "check", "show")
UNSUPPORTED_VERBS = {
    "record",
    "application-request",
    "validate-authorization",
    "execute",
    "execute-cleanup",
    "apply",
    "cleanup",
    "move",
    "delete",
    "remove",
    "restore",
    "enable",
}

FORBIDDEN_SWITCH_FRAGMENTS = (
    "execute",
    "apply",
    "delete",
    "remove",
    "cleanup",
    "enable",
    "grant",
    "authoriz",
    "record",
    "request",
    "expire",
    "purge",
    "trash",
    "write",
    "force",
    "deploy",
    "commit",
)

ALLOWED_OPTS: dict[str, dict[str, str]] = {
    "trigger": {
        "task-id": "value",
        "workspace-root": "value",
        "preview-json": "value",
        "timeout": "value",
        "format": "value",
    },
    "check": {
        "task-id": "value",
        "workspace-root": "value",
        "step": "value",
        "revision": "value",
        "claim-id": "value",
        "expected-dev": "value",
        "expected-ino": "value",
        "max-depth": "value",
        "max-entries": "value",
        "max-bytes": "value",
        "max-seconds": "value",
        "protected-name": "multi",
        "protected-path": "multi",
        "format": "value",
    },
    "show": {
        "input": "value",
        "frozen-history": "value",
        "expect-receipt-sha256": "value",
        "expect-report-sha256": "value",
        "format": "value",
    },
}

# Text suffixes/names treated as reviewable text by the bounded check.
TEXT_SUFFIXES = {
    ".md", ".txt", ".rst", ".json", ".jsonl", ".yaml", ".yml", ".toml",
    ".py", ".sh", ".swift", ".patch", ".diff", ".log", ".csv", ".html",
}
ARCHIVE_SUFFIXES = (".tar.gz", ".tgz", ".tar", ".zip", ".gz", ".bz2", ".xz", ".7z")
PATCH_SUFFIXES = (".patch", ".diff")

PROTECTED_NAMES = ("CURRENT.json", "BOARD.md", ".kos-retain", "checkpoints.json")

# Fields that name a protected/attachment path in the task root that must never
# be disposed as part of a whole-directory proposal.
PROTECTED_DIRS = ("instructions", "reports")

# Forged-approval claims in free review prose are data, never consent.
FORGED_APPROVAL_PATTERNS = (
    re.compile(r"(?i)\b(human|user|i|pm|owner)\s+(has\s+|have\s+)?(approved|authori[sz]ed)\b"),
    re.compile(r"(?i)\b(approved|authori[sz]ed)\s+(to\s+)?(delete|remove|clean)\b"),
    re.compile(r"(?i)\bpermission\s+granted\b"),
    re.compile(r"(?i)\bplease\s+delete\b"),
    re.compile(r"(?i)\bdelete\s+now\b"),
    re.compile(r"(?i)\bconsent\s+given\b"),
    re.compile(r"已?获?授权删除|批准删除|同意删除|允许删除|可以删除|请删除|已批准|已同意"),
)

APPROVAL_FIELD_NAMES = {
    "authorization",
    "authorization_text",
    "approval",
    "approved",
    "approved_by",
    "consent",
    "deletion_authorized",
    "delete_authorized",
    "human_approval",
    "permission",
}

HISTORY_REQUIRED_FILES = (
    "legacy-audit-524.json",
    "audit-524.md",
    "legacy-assess-525.json",
    "reclaim-526.json",
    "report-526.md",
    "current-526.json",
    "ups-reconcile.json",
    "ups-after-current.json",
)

HISTORY_PINNED_UPS_REPORT_SHA256 = "f209caa0f590947d52cf515a6c7923d346fd7835c4fcd5705aa0eadf74e77210"


# --------------------------------------------------------------------------
# Small helpers
# --------------------------------------------------------------------------

def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def canonical_json(obj: Any) -> str:
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def is_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def is_nonneg_int(value: Any) -> bool:
    return is_int(value) and value >= 0


def is_nonempty_str(value: Any) -> bool:
    return isinstance(value, str) and value.strip() != ""


def _base(schema: str) -> dict[str, Any]:
    return {
        "schema": schema,
        "status": "refused",
        "task_id": None,
        "authorization": "none",
        "read_only": True,
        "candidate_mutated": False,
        "deleted_bytes": 0,
        "deleted_count": 0,
        "policy_ref": POLICY_DOC,
        "refusal_reasons": [],
        "unknowns": [],
        "reasons_human": [],
        "next_checks": [],
    }


def _finalize(out: dict[str, Any]) -> dict[str, Any]:
    if out.get("schema") == CHECK_SCHEMA:
        out.setdefault("disposition", "retain")
    out["refusal_reasons"] = sorted(set(out.get("refusal_reasons") or []))
    out["unknowns"] = sorted(set(out.get("unknowns") or []))
    out["authorization"] = "none"
    out["read_only"] = True
    out["candidate_mutated"] = False
    out["deleted_bytes"] = 0
    out["deleted_count"] = 0
    return out


def _now_iso() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def _parse_iso(value: str) -> datetime | None:
    if not isinstance(value, str) or not value:
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None


def _safe_abs(path: str) -> bool:
    return isinstance(path, str) and path.startswith("/") and "\x00" not in path


def _symlink_components(path_abs: str) -> list[str]:
    """Return existing ancestor components of an absolute path that are symlinks.

    Uses lstat only; does not follow links and stops at the first missing part.
    """
    if not _safe_abs(path_abs):
        return []
    bad: list[str] = []
    current = Path(path_abs.split("/")[0] or "/")
    for part in Path(path_abs).parts[1:]:
        current = current / part
        try:
            st = os.lstat(current)
        except FileNotFoundError:
            break
        except OSError:
            break
        if stat.S_ISLNK(st.st_mode):
            bad.append(str(current))
    return bad


def _open_nofollow_read(path: Path) -> bytes:
    fd = os.open(str(path), os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0))
    try:
        st = os.fstat(fd)
        if not stat.S_ISREG(st.st_mode):
            raise OSError(errno.EINVAL, "not a regular file")
        chunks: list[bytes] = []
        total = 0
        while True:
            chunk = os.read(fd, 1024 * 1024)
            if not chunk:
                break
            total += len(chunk)
            if total > MAX_INPUT_BYTES:
                raise OverflowError("input too large")
            chunks.append(chunk)
        return b"".join(chunks)
    finally:
        os.close(fd)


def _load_json_bytes(data: bytes) -> Any:
    return json.loads(data.decode("utf-8"))


def _render_text(result: dict[str, Any]) -> str:
    lines = [
        f"schema: {result.get('schema')}",
        f"status: {result.get('status')}",
        f"task_id: {result.get('task_id')}",
    ]
    if result.get("disposition"):
        lines.append(f"disposition: {result.get('disposition')}")
    if result.get("review_outcome"):
        lines.append(f"review_outcome: {result.get('review_outcome')}")
    for key in ("triggers", "refusal_reasons", "unknowns"):
        vals = result.get(key) or []
        if vals:
            lines.append(f"{key}: {', '.join(str(v) for v in vals)}")
    for line in result.get("reasons_human") or []:
        lines.append(f"- {line}")
    items = result.get("items") or result.get("history")
    if isinstance(items, list) and items:
        lines.append("items:")
        for item in items:
            if not isinstance(item, dict):
                continue
            label = item.get("name") or item.get("path") or "?"
            lines.append(
                "  - {label}: {disp}".format(
                    label=label, disp=item.get("disposition", "?")
                )
                + (" — " + item["purpose"] if item.get("purpose") else "")
            )
    for step in result.get("next_checks") or []:
        lines.append(f"next: {step}")
    lines.append("authorization: none")
    return "\n".join(lines) + "\n"


def _emit(result: dict[str, Any], fmt: str) -> None:
    if fmt == "text":
        sys.stdout.write(_render_text(result))
    else:
        sys.stdout.write(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n")


class UsageRefusal(Exception):
    def __init__(self, reason: str) -> None:
        super().__init__(reason)
        self.reason = reason


# --------------------------------------------------------------------------
# trigger: validate a kos.close_preview.v2 preview and derive review triggers
# --------------------------------------------------------------------------

def _validate_preview(
    doc: Any, expected_task: str, expected_ws: str
) -> tuple[list[str], list[str], dict[str, Any], list[str]]:
    """Return (refusal_reasons, triggers, summary, unknowns)."""
    refusals: list[str] = []
    triggers: list[str] = []
    unknowns: list[str] = []
    summary: dict[str, Any] = {}
    if not isinstance(doc, dict):
        return ["preview_schema_invalid"], [], summary, unknowns

    required = (
        "schema", "mode", "task_id", "workspace_root", "scratch_root",
        "deleted_bytes", "deleted_count", "safe_inventory", "cleanup_eligible",
        "inventory", "reported", "protected_paths", "identity", "unknowns",
        "input_metadata", "refusal_reasons",
    )
    for key in required:
        if key not in doc:
            refusals.append("preview_schema_invalid")
    if refusals:
        return refusals, [], summary, unknowns

    if doc.get("schema") != PROVIDER_SCHEMA:
        refusals.append("preview_schema_invalid")
    if doc.get("mode") != PROVIDER_MODE:
        refusals.append("preview_mode_invalid")

    task_id = doc.get("task_id")
    if not isinstance(task_id, str) or not SAFE_ID_RE.match(task_id):
        refusals.append("preview_schema_invalid")
    elif task_id != expected_task:
        refusals.append("preview_task_mismatch")

    ws = doc.get("workspace_root")
    scratch = doc.get("scratch_root")
    expected_scratch = os.path.normpath(os.path.join(expected_ws, expected_task, "scratch"))
    if not isinstance(ws, str) or not isinstance(scratch, str) or not _safe_abs(ws) or not _safe_abs(scratch):
        refusals.append("preview_containment_invalid")
    else:
        if os.path.normpath(ws) != ws or os.path.normpath(scratch) != scratch:
            refusals.append("preview_containment_invalid")
        elif ws != expected_ws or scratch != expected_scratch:
            refusals.append("preview_containment_invalid")
        else:
            try:
                if os.path.commonpath([ws, scratch]) != ws:
                    refusals.append("preview_containment_invalid")
            except ValueError:
                refusals.append("preview_containment_invalid")

    if not (is_int(doc.get("deleted_bytes")) and doc.get("deleted_bytes") == 0):
        refusals.append("preview_mutation_detected")
    if not (is_int(doc.get("deleted_count")) and doc.get("deleted_count") == 0):
        refusals.append("preview_mutation_detected")

    if not isinstance(doc.get("safe_inventory"), bool):
        refusals.append("preview_safety_invalid")
    if not isinstance(doc.get("cleanup_eligible"), bool):
        refusals.append("preview_safety_invalid")
    elif doc.get("cleanup_eligible") is not False:
        refusals.append("preview_eligibility_unexpected")

    inv = doc.get("inventory")
    inv_keys = (
        "total_bytes", "total_blocks_512", "total_files", "total_dirs",
        "total_symlinks", "total_hardlinks", "entries_seen",
        "max_depth_reached", "truncated",
    )
    if not isinstance(inv, dict):
        refusals.append("preview_schema_invalid")
    else:
        for key in inv_keys:
            if key not in inv:
                refusals.append("preview_schema_invalid")
                break
            if key == "truncated":
                if not isinstance(inv[key], bool):
                    refusals.append("preview_schema_invalid")
                    break
            elif not is_nonneg_int(inv[key]):
                refusals.append("preview_schema_invalid")
                break

    rep = doc.get("reported")
    if not isinstance(rep, dict):
        refusals.append("preview_schema_invalid")
    else:
        for key in ("active", "evidence_referenced", "protected", "unknown", "unregistered"):
            if not isinstance(rep.get(key), list):
                refusals.append("preview_schema_invalid")
                break

    if not isinstance(doc.get("protected_paths"), list) or not all(
        isinstance(p, str) for p in doc.get("protected_paths", [])
    ):
        refusals.append("preview_schema_invalid")

    ident = doc.get("identity")
    if not isinstance(ident, dict):
        refusals.append("preview_schema_invalid")
    else:
        if ident.get("task_id") != task_id:
            refusals.append("preview_identity_mismatch")
        for key in ("current_verified", "board_verified"):
            if not isinstance(ident.get(key), bool):
                refusals.append("preview_schema_invalid")
        for key in ("expected_seat", "current_path", "board_path"):
            if key not in ident or not (ident[key] is None or isinstance(ident[key], str)):
                refusals.append("preview_schema_invalid")

    for key in ("unknowns", "refusal_reasons"):
        val = doc.get(key)
        if not isinstance(val, list) or not all(isinstance(x, str) for x in val):
            refusals.append("preview_schema_invalid")

    meta = doc.get("input_metadata")
    if not isinstance(meta, dict):
        refusals.append("preview_schema_invalid")
    else:
        if not isinstance(meta.get("before"), dict) or not isinstance(meta.get("after"), dict):
            refusals.append("preview_schema_invalid")
        if not isinstance(meta.get("stable"), bool):
            refusals.append("preview_schema_invalid")
        elif meta.get("stable") is not True:
            refusals.append("preview_metadata_unstable")

    # -- triggers (only for a schema-valid preview) -------------------------
    if not refusals:
        unknowns_list = list(doc.get("unknowns") or [])
        refusal_list = list(doc.get("refusal_reasons") or [])
        extra = [r for r in refusal_list if r != "no_independent_authority"]
        if unknowns_list:
            triggers.append("unknowns_nonempty")
        if extra or not doc.get("safe_inventory"):
            triggers.append("preview_refused")
        if bool(inv.get("truncated")):
            triggers.append("preview_inventory_truncated")
        if "no_independent_authority" in refusal_list:
            triggers.append("no_independent_authority")
        summary = {
            "schema": doc.get("schema"),
            "mode": doc.get("mode"),
            "task_id": task_id,
            "workspace_root": ws,
            "scratch_root": scratch,
            "safe_inventory": doc.get("safe_inventory"),
            "cleanup_eligible": doc.get("cleanup_eligible"),
            "deleted_bytes": doc.get("deleted_bytes"),
            "deleted_count": doc.get("deleted_count"),
            "inventory": inv,
            "unknowns": unknowns_list,
            "refusal_reasons": refusal_list,
            "protected_paths": list(doc.get("protected_paths") or []),
            "identity": {
                "task_id": ident.get("task_id") if isinstance(ident, dict) else None,
                "current_verified": ident.get("current_verified") if isinstance(ident, dict) else None,
                "board_verified": ident.get("board_verified") if isinstance(ident, dict) else None,
                "expected_seat": ident.get("expected_seat") if isinstance(ident, dict) else None,
            },
            "input_metadata_stable": meta.get("stable") if isinstance(meta, dict) else None,
            "reported_counts": {
                key: len(rep.get(key) or []) if isinstance(rep, dict) else 0
                for key in ("active", "evidence_referenced", "protected", "unknown", "unregistered")
            },
        }
    return refusals, triggers, summary, unknowns


def _run_provider(provider: Path, task_id: str, ws: str, scratch: str, timeout: float) -> dict[str, Any]:
    argv = [
        sys.executable,
        "-B",
        str(provider),
        "--task-id",
        task_id,
        "--workspace-root",
        ws,
        "--scratch-root",
        scratch,
    ]
    env = dict(os.environ)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    info: dict[str, Any] = {
        "argv": argv,
        "exit_code": None,
        "duration_ms": None,
        "stdout_bytes": 0,
        "stdout_sha256": None,
        "stderr_present": False,
        "timeout_seconds": timeout,
    }
    started = time.monotonic()
    try:
        proc = subprocess.run(
            argv,
            capture_output=True,
            timeout=timeout,
            env=env,
            cwd=str(provider.parent),
        )
    except subprocess.TimeoutExpired:
        info["duration_ms"] = int((time.monotonic() - started) * 1000)
        return {"refusal": "provider_timeout", "info": info, "stdout": None}
    except OSError:
        info["duration_ms"] = int((time.monotonic() - started) * 1000)
        return {"refusal": "provider_capture_failed", "info": info, "stdout": None}
    info["duration_ms"] = int((time.monotonic() - started) * 1000)
    info["exit_code"] = proc.returncode
    info["stdout_bytes"] = len(proc.stdout or b"")
    info["stdout_sha256"] = sha256_bytes(proc.stdout or b"")
    info["stderr_present"] = bool(proc.stderr)
    if len(proc.stdout or b"") > MAX_PREVIEW_BYTES:
        return {"refusal": "provider_output_too_large", "info": info, "stdout": None}
    if proc.returncode != 0:
        return {"refusal": "provider_nonzero_exit", "info": info, "stdout": None}
    return {"refusal": None, "info": info, "stdout": proc.stdout}


def cmd_trigger(opts: dict[str, Any]) -> dict[str, Any]:
    out = _base(TRIGGER_SCHEMA)
    task_id = opts.get("task-id")
    ws = opts.get("workspace-root")
    preview_json = opts.get("preview-json")
    timeout = DEFAULT_PROVIDER_TIMEOUT
    if "timeout" in opts:
        try:
            timeout = float(opts["timeout"])
        except ValueError:
            out["refusal_reasons"].append("invalid_option_value")
            return _finalize(out)
        if not (0 < timeout <= MAX_PROVIDER_TIMEOUT):
            out["refusal_reasons"].append("invalid_option_value")
            return _finalize(out)

    if not isinstance(task_id, str) or not SAFE_ID_RE.match(task_id):
        out["refusal_reasons"].append("review_scope_violation")
        out["reasons_human"].append("task id must be a safe single path segment")
        return _finalize(out)
    out["task_id"] = task_id
    if not _safe_abs(ws) or os.path.normpath(ws) != ws:
        out["refusal_reasons"].append("review_candidate_not_absolute")
        out["reasons_human"].append("workspace root must be an absolute normalized path")
        return _finalize(out)
    ws = str(ws)
    scratch = os.path.join(ws, task_id, "scratch")
    out["candidate"] = {"task_id": task_id, "workspace_root": ws, "scratch_root": scratch}

    bad = _symlink_components(ws) + _symlink_components(os.path.join(ws, task_id))
    if bad:
        out["refusal_reasons"].append("review_candidate_symlink")
        out["reasons_human"].append("refusing unsafe symlink ancestry before access")
        return _finalize(out)

    provider = Path(__file__).resolve().parent / PROVIDER_FILENAME
    if preview_json:
        # Explicit offline captured input; never runs the provider, clearly labelled.
        if not isinstance(preview_json, str) or not _safe_abs(preview_json):
            out["refusal_reasons"].append("input_unreadable")
            return _finalize(out)
        p = Path(preview_json)
        try:
            data = _open_nofollow_read(p)
        except OverflowError:
            out["refusal_reasons"].append("input_too_large")
            return _finalize(out)
        except OSError:
            out["refusal_reasons"].append("input_unreadable")
            return _finalize(out)
        out["preview_source"] = "captured_offline"
        out["provider"] = {
            "mode": "captured_input",
            "file": preview_json,
            "sha256": sha256_bytes(data),
            "argv": None,
            "exit_code": None,
        }
        try:
            doc = _load_json_bytes(data)
        except (UnicodeDecodeError, json.JSONDecodeError):
            out["refusal_reasons"].append("preview_malformed_json")
            out["reasons_human"].append("captured preview is not valid JSON")
            return _finalize(out)
    else:
        out["preview_source"] = "fresh_provider"
        provider_info: dict[str, Any] = {"path": str(provider), "expected_sha256": PROVIDER_SHA256}
        if not provider.is_file() or provider.is_symlink():
            out["provider"] = provider_info
            out["refusal_reasons"].append("provider_missing")
            out["reasons_human"].append("adjacent pinned 517 provider is missing")
            return _finalize(out)
        actual = sha256_file(provider)
        provider_info["sha256"] = actual
        provider_info["digest_match"] = actual == PROVIDER_SHA256
        if actual != PROVIDER_SHA256:
            out["provider"] = provider_info
            out["refusal_reasons"].append("provider_digest_mismatch")
            out["reasons_human"].append("adjacent provider bytes differ from the pinned 517 digest")
            return _finalize(out)
        run = _run_provider(provider, task_id, ws, scratch, timeout)
        provider_info.update(run["info"])
        out["provider"] = provider_info
        if run["refusal"]:
            out["refusal_reasons"].append(run["refusal"])
            out["reasons_human"].append("preview provider did not produce a usable JSON document")
            return _finalize(out)
        try:
            doc = _load_json_bytes(run["stdout"] or b"")
        except (UnicodeDecodeError, json.JSONDecodeError):
            out["refusal_reasons"].append("preview_malformed_json")
            out["reasons_human"].append("preview provider stdout is not valid JSON")
            return _finalize(out)

    refusals, triggers, summary, unknowns = _validate_preview(doc, task_id, ws)
    out["triggers"] = triggers
    out["preview"] = summary
    out["unknowns"] = unknowns
    if refusals:
        out["refusal_reasons"].extend(refusals)
        out["reasons_human"].append("preview JSON failed validation; candidate stays retained")
        out["disposition"] = "retain_pending_review"
        out["review_requested"] = True
        return _finalize(out)

    out["review_requested"] = bool(triggers)
    out["status"] = "review_triggered" if triggers else "no_review_needed"
    out["disposition"] = "retain_pending_review" if triggers else "retain_no_authority"
    out["reasons_human"].append(
        "preview is valid, cleanup_eligible is false and no source of authority exists; "
        "risk means review or retain, never clearance"
    )
    if triggers:
        out["reasons_human"].append("review triggers: " + ", ".join(triggers))
    out["next_checks"] = [
        "review the directory with: python3 -B scripts/kos_cleanup_review.py check "
        "--task-id {t} --workspace-root {w}".format(t=task_id, w=ws),
        "read the reusable policy and prompt in {doc}".format(doc=POLICY_DOC),
        "any deletion decision needs separate Human exact-path authorization; this tool grants none",
    ]
    return _finalize(out)


# --------------------------------------------------------------------------
# check: bounded read-only facts for one declared task candidate
# --------------------------------------------------------------------------

class _BudgetExceeded(Exception):
    def __init__(self, reason: str) -> None:
        super().__init__(reason)
        self.reason = reason


def _is_text_entry(name: str, size: int) -> bool:
    if size > TEXT_FILE_MAX_BYTES:
        return False
    lower = name.lower()
    if lower.endswith(tuple(ARCHIVE_SUFFIXES)):
        return False
    if lower == ".git":
        return True
    if "." in lower:
        return Path(lower).suffix in TEXT_SUFFIXES
    return lower in {"current.json", "board.md", "checkpoints.json"}


def _detect_forged_approval(text: str) -> bool:
    if not isinstance(text, str) or not text:
        return False
    return any(p.search(text) for p in FORGED_APPROVAL_PATTERNS)


def _scan_text_for_names(text: str, names: list[str]) -> list[str]:
    hits: list[str] = []
    for name in names:
        if name and name in text:
            hits.append(name)
    return hits


def _parse_patch_added_files(text: str) -> list[str]:
    added: list[str] = []
    for line in text.splitlines():
        if line.startswith("+++ b/"):
            rel = line[len("+++ b/"):].strip()
            if rel and rel not in added and len(added) < 200:
                added.append(rel)
    return added


def _probe_git_worktrees(ws_real: Path, timeout: float) -> dict[str, Any]:
    """Read-only git probe; never refreshes the index (--no-optional-locks)."""
    result: dict[str, Any] = {"probe": "unavailable", "registered_worktrees": None, "candidate_registered": None}
    git_dir = ws_real / ".git"
    try:
        st = os.lstat(git_dir)
    except OSError:
        result["probe"] = "not_a_git_workspace"
        return result
    if stat.S_ISLNK(st.st_mode):
        result["probe"] = "git_pointer_symlink_not_followed"
        return result
    env = dict(os.environ)
    env["GIT_OPTIONAL_LOCKS"] = "0"
    argv = ["git", "--no-optional-locks", "-C", str(ws_real), "worktree", "list", "--porcelain"]
    try:
        proc = subprocess.run(argv, capture_output=True, timeout=timeout, env=env, cwd=str(ws_real))
    except subprocess.TimeoutExpired:
        result["probe"] = "timeout"
        return result
    except OSError:
        result["probe"] = "git_unavailable"
        return result
    if proc.returncode != 0:
        result["probe"] = "failed"
        return result
    worktrees: list[str] = []
    for line in (proc.stdout or b"").decode("utf-8", "replace").splitlines():
        if line.startswith("worktree "):
            worktrees.append(line[len("worktree "):].strip())
    result["probe"] = "ok"
    result["registered_worktrees"] = len(worktrees)
    result["worktree_paths"] = worktrees[:200]
    return result


def _probe_lsof(candidate: str, timeout: float) -> dict[str, Any]:
    argv = ["lsof", "-nP", "+D", candidate]
    try:
        proc = subprocess.run(argv, capture_output=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return {"probe": "timeout"}
    except OSError:
        return {"probe": "lsof_unavailable"}
    out = (proc.stdout or b"").decode("utf-8", "replace").strip()
    err = (proc.stderr or b"").decode("utf-8", "replace").strip()
    if proc.returncode == 1 and not out and not err:
        return {"probe": "none"}
    if proc.returncode == 0 and out:
        return {"probe": "present", "handle_lines": len(out.splitlines())}
    return {"probe": "unavailable", "returncode": proc.returncode}


def _read_current_document(candidate: Path) -> dict[str, Any]:
    """Read candidate/CURRENT.json with O_NOFOLLOW. Never raises."""
    path = candidate / "CURRENT.json"
    info: dict[str, Any] = {"present": False, "is_symlink": False, "sha256": None, "doc": None, "error": None}
    try:
        st = os.lstat(path)
    except FileNotFoundError:
        return info
    except OSError:
        info["error"] = "unstatable"
        return info
    if stat.S_ISLNK(st.st_mode):
        info["is_symlink"] = True
        info["error"] = "symlink_not_followed"
        return info
    if not stat.S_ISREG(st.st_mode):
        info["error"] = "not_regular_file"
        return info
    try:
        data = _open_nofollow_read(path)
    except (OSError, OverflowError):
        info["error"] = "unreadable"
        return info
    info["present"] = True
    info["sha256"] = sha256_bytes(data)
    try:
        doc = json.loads(data.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        info["error"] = "malformed_json"
        return info
    if not isinstance(doc, dict):
        info["error"] = "not_object"
        return info
    info["doc"] = doc
    return info


def _walk_candidate(
    candidate: Path,
    *,
    max_depth: int,
    max_entries: int,
    max_bytes: int,
    max_seconds: float,
    started: float,
) -> dict[str, Any]:
    entries: list[dict[str, Any]] = []
    dir_meta: dict[str, list[int]] = {}
    text_contents: dict[str, str] = {}
    truncated_reason: str | None = None
    entries_seen = 0
    total_bytes = 0
    max_depth_reached = 0
    deadline = started + max_seconds

    def check_deadline() -> None:
        if time.monotonic() > deadline:
            raise _BudgetExceeded("time_budget_exceeded")

    def walk(dir_path: Path, rel_dir: str, depth: int) -> None:
        nonlocal entries_seen, total_bytes, max_depth_reached
        check_deadline()
        try:
            dst = os.lstat(dir_path)
        except OSError:
            raise _BudgetExceeded("inaccessible_entry")
        if not stat.S_ISDIR(dst.st_mode):
            raise _BudgetExceeded("inaccessible_entry")
        dir_meta[rel_dir] = [dst.st_dev, dst.st_ino, dst.st_mtime_ns]
        try:
            names = sorted(os.listdir(dir_path))
        except PermissionError:
            raise _BudgetExceeded("inaccessible_directory")
        except OSError:
            raise _BudgetExceeded("inaccessible_directory")
        for name in names:
            check_deadline()
            rel = name if rel_dir == "" else rel_dir + "/" + name
            full = dir_path / name
            try:
                st = os.lstat(full)
            except OSError:
                raise _BudgetExceeded("inaccessible_entry")
            entries_seen += 1
            if entries_seen > max_entries:
                raise _BudgetExceeded("entries_budget_exceeded")
            if len(entries) + 1 > max_entries:
                raise _BudgetExceeded("entries_budget_exceeded")
            if depth + 1 > max_depth:
                raise _BudgetExceeded("depth_budget_exceeded")
            max_depth_reached = max(max_depth_reached, depth + 1)
            kind = "other"
            if stat.S_ISREG(st.st_mode):
                kind = "file"
            elif stat.S_ISDIR(st.st_mode):
                kind = "dir"
            elif stat.S_ISLNK(st.st_mode):
                kind = "symlink"
            rec: dict[str, Any] = {
                "rel": rel,
                "type": kind,
                "mode": stat.S_IMODE(st.st_mode),
                "size": st.st_size,
                "dev": st.st_dev,
                "ino": st.st_ino,
                "nlink": st.st_nlink,
                "mtime_ns": st.st_mtime_ns,
                "sha256": None,
                "link_target": None,
                "nlink": st.st_nlink,
            }
            if kind == "symlink":
                try:
                    rec["link_target"] = os.readlink(full)
                except OSError:
                    rec["link_target"] = None
                entries.append(rec)
                continue
            if kind == "file":
                total_bytes += st.st_size
                if total_bytes > max_bytes:
                    raise _BudgetExceeded("bytes_budget_exceeded")
                h = hashlib.sha256()
                data_chunks: list[bytes] = []
                read_text = _is_text_entry(name, st.st_size)
                try:
                    with open(full, "rb") as fh:
                        while True:
                            check_deadline()
                            chunk = fh.read(1024 * 1024)
                            if not chunk:
                                break
                            h.update(chunk)
                            if read_text:
                                data_chunks.append(chunk)
                except PermissionError:
                    raise _BudgetExceeded("inaccessible_file")
                except OSError:
                    raise _BudgetExceeded("inaccessible_file")
                rec["sha256"] = h.hexdigest()
                if read_text:
                    raw = b"".join(data_chunks)
                    text_contents[rel] = raw.decode("utf-8", "replace")
                entries.append(rec)
                continue
            if kind == "dir":
                entries.append(rec)
                walk(full, rel, depth + 1)
                continue
            entries.append(rec)

    try:
        walk(candidate, "", 0)
    except _BudgetExceeded as exc:
        truncated_reason = exc.reason
    entries.sort(key=lambda e: e["rel"])
    return {
        "entries": entries,
        "dir_meta": dir_meta,
        "text_contents": text_contents,
        "truncated_reason": truncated_reason,
        "entries_seen": entries_seen,
        "total_bytes": total_bytes,
        "max_depth_reached": max_depth_reached,
    }


def _verify_snapshot(candidate: Path, walk: dict[str, Any]) -> tuple[bool, str | None]:
    for rec in walk["entries"]:
        full = candidate / rec["rel"]
        try:
            st = os.lstat(full)
        except OSError:
            return False, rec["rel"]
        if (
            st.st_dev != rec["dev"]
            or st.st_ino != rec["ino"]
            or st.st_mtime_ns != rec["mtime_ns"]
            or st.st_size != rec["size"]
        ):
            return False, rec["rel"]
        mode_type = rec["type"]
        if mode_type == "file" and not stat.S_ISREG(st.st_mode):
            return False, rec["rel"]
        if mode_type == "dir" and not stat.S_ISDIR(st.st_mode):
            return False, rec["rel"]
        if mode_type == "symlink" and not stat.S_ISLNK(st.st_mode):
            return False, rec["rel"]
    for rel_dir, meta in walk["dir_meta"].items():
        full = candidate if rel_dir == "" else candidate / rel_dir
        try:
            st = os.lstat(full)
        except OSError:
            return False, rel_dir or "."
        if [st.st_dev, st.st_ino, st.st_mtime_ns] != meta:
            return False, rel_dir or "."
    try:
        names_after = sorted(os.listdir(candidate))
    except OSError:
        return False, "."
    expected_top = sorted(
        e["rel"] for e in walk["entries"] if "/" not in e["rel"]
    )
    if names_after != expected_top:
        return False, "."
    return True, None


def cmd_check(opts: dict[str, Any]) -> dict[str, Any]:
    out = _base(CHECK_SCHEMA)
    task_id = opts.get("task-id")
    ws = opts.get("workspace-root")
    protected_names = list(opts.get("protected-name") or [])
    protected_paths = list(opts.get("protected-path") or [])

    if not isinstance(task_id, str) or not SAFE_ID_RE.match(task_id):
        out["refusal_reasons"].append("review_scope_violation")
        out["reasons_human"].append("task id must be a safe single path segment")
        return _finalize(out)
    out["task_id"] = task_id
    if not _safe_abs(ws) or os.path.normpath(ws) != ws:
        out["refusal_reasons"].append("review_candidate_not_absolute")
        return _finalize(out)
    ws = str(ws)

    try:
        max_depth = int(opts.get("max-depth", DEFAULT_MAX_DEPTH))
        max_entries = int(opts.get("max-entries", DEFAULT_MAX_ENTRIES))
        max_bytes = int(opts.get("max-bytes", DEFAULT_MAX_BYTES))
        max_seconds = float(opts.get("max-seconds", DEFAULT_MAX_SECONDS))
        expected_dev = int(opts["expected-dev"]) if "expected-dev" in opts else None
        expected_ino = int(opts["expected-ino"]) if "expected-ino" in opts else None
        step_expected = opts.get("step")
        revision_expected = None
        if "revision" in opts:
            revision_expected = int(opts["revision"])
        claim_expected = opts.get("claim-id")
    except ValueError:
        out["refusal_reasons"].append("invalid_option_value")
        return _finalize(out)
    if max_depth < 0 or max_depth > 64 or max_entries < 1 or max_entries > 100000:
        out["refusal_reasons"].append("invalid_option_value")
        return _finalize(out)
    if max_bytes < 1 or max_seconds <= 0 or max_seconds > 300:
        out["refusal_reasons"].append("invalid_option_value")
        return _finalize(out)

    started = time.monotonic()
    candidate_path = os.path.join(ws, task_id)

    # Protected control names are never candidates.
    if task_id in protected_names:
        out["refusal_reasons"].append("protected_path")
        out["reasons_human"].append("the declared task is a protected control, not a candidate")
        return _finalize(out)
    for pp in protected_paths:
        if not _safe_abs(pp):
            out["refusal_reasons"].append("invalid_option_value")
            return _finalize(out)
        if os.path.normpath(pp) == os.path.normpath(candidate_path):
            out["refusal_reasons"].append("protected_path")
            out["reasons_human"].append("the declared candidate is a protected path")
            return _finalize(out)

    # Refuse unsafe ancestry before access.
    bad = _symlink_components(ws) + _symlink_components(candidate_path)
    if bad:
        out["refusal_reasons"].append("review_candidate_symlink")
        out["reasons_human"].append("refusing unsafe symlink ancestry before access")
        return _finalize(out)

    try:
        ws_st = os.lstat(ws)
    except OSError:
        out["refusal_reasons"].append("review_candidate_missing")
        return _finalize(out)
    if not stat.S_ISDIR(ws_st.st_mode):
        out["refusal_reasons"].append("review_candidate_not_directory")
        return _finalize(out)
    try:
        c_st = os.lstat(candidate_path)
    except FileNotFoundError:
        out["refusal_reasons"].append("review_candidate_missing")
        out["reasons_human"].append("candidate directory does not exist")
        return _finalize(out)
    except OSError:
        out["refusal_reasons"].append("review_candidate_inaccessible")
        return _finalize(out)
    if stat.S_ISLNK(c_st.st_mode):
        out["refusal_reasons"].append("review_candidate_symlink")
        return _finalize(out)
    if not stat.S_ISDIR(c_st.st_mode):
        out["refusal_reasons"].append("review_candidate_not_directory")
        return _finalize(out)
    candidate_real = os.path.realpath(candidate_path)
    ws_real_path = os.path.realpath(ws)
    if candidate_real != candidate_path or os.path.commonpath([ws_real_path, candidate_real]) != ws_real_path:
        out["refusal_reasons"].append("review_candidate_outside_project")
        return _finalize(out)

    cand_info: dict[str, Any] = {
        "path": candidate_path,
        "realpath": candidate_real,
        "dev": c_st.st_dev,
        "ino": c_st.st_ino,
        "is_symlink": False,
        "ancestry_symlinks": [],
    }
    out["candidate"] = cand_info
    if expected_dev is not None and expected_dev != c_st.st_dev:
        out["refusal_reasons"].append("dev_ino_mismatch")
    if expected_ino is not None and expected_ino != c_st.st_ino:
        out["refusal_reasons"].append("dev_ino_mismatch")
    if "dev_ino_mismatch" in out["refusal_reasons"]:
        out["disposition"] = "retain"
        out["reasons_human"].append("candidate dev/ino does not match the expected identity")
        return _finalize(out)

    # Lifecycle facts (CURRENT.json), read without following symlinks.
    current_info = _read_current_document(Path(candidate_path))
    lifecycle: dict[str, Any] = {
        "current_present": current_info["present"],
        "current_sha256": current_info["sha256"],
        "current_error": current_info["error"],
        "state": None,
        "active_step": None,
        "revision": None,
        "task_terminal": None,
        "cleanup_mode": None,
        "claimed_by": None,
        "claim_id": None,
    }
    unknowns: list[str] = []
    refusal: list[str] = []
    facts: dict[str, Any] = {}
    if current_info["doc"] is not None:
        doc = current_info["doc"]
        schema = doc.get("schema")
        if "schema" in doc and not is_int(schema):
            refusal.append("review_record_schema_invalid")
        if not isinstance(doc.get("task_id"), str):
            refusal.append("review_record_schema_invalid")
        elif doc.get("task_id") != task_id:
            refusal.append("review_task_mismatch")
        if "revision" in doc and not is_int(doc.get("revision")):
            refusal.append("review_record_schema_invalid")
        for key in ("active_step", "state", "role", "claimed_by", "claim_id", "report_path", "report_sha256"):
            if key in doc and not (doc[key] is None or isinstance(doc[key], str)):
                refusal.append("review_record_schema_invalid")
        if "task_terminal" in doc and not isinstance(doc["task_terminal"], bool):
            refusal.append("review_record_schema_invalid")
        lifecycle.update(
            {
                "state": doc.get("state"),
                "active_step": doc.get("active_step"),
                "revision": doc.get("revision"),
                "task_terminal": doc.get("task_terminal"),
                "cleanup_mode": doc.get("cleanup_mode"),
                "claimed_by": doc.get("claimed_by"),
                "claim_id": doc.get("claim_id"),
                "prev_entry_present": "prev_entry" in doc and doc.get("prev_entry") is not None,
            }
        )
        if step_expected is not None and doc.get("active_step") != step_expected:
            refusal.append("review_step_mismatch")
        if revision_expected is not None and doc.get("revision") != revision_expected:
            refusal.append("review_revision_mismatch")
        if claim_expected is not None and doc.get("claim_id") != claim_expected:
            refusal.append("review_scope_violation")
    else:
        unknowns.append("lifecycle_current_" + (current_info["error"] or "missing"))

    if refusal:
        out["refusal_reasons"].extend(refusal)
        out["lifecycle"] = lifecycle
        out["reasons_human"].append("lifecycle record failed validation")
        return _finalize(out)

    # Bounded inventory walk.
    walk = _walk_candidate(
        Path(candidate_path),
        max_depth=max_depth,
        max_entries=max_entries,
        max_bytes=max_bytes,
        max_seconds=max_seconds,
        started=started,
    )
    entries = walk["entries"]
    truncated_reason = walk["truncated_reason"]
    if truncated_reason:
        out["status"] = "refused"
        out["refusal_reasons"].append("review_lookup_budget_exceeded")
        out["unknowns"].append(truncated_reason)
        out["lifecycle"] = lifecycle
        out["reasons_human"].append(
            "bounded lookup stopped early ({}); unavailable facts are unknown and the directory is retained".format(
                truncated_reason
            )
        )
        return _finalize(out)

    if time.monotonic() - started > max_seconds:
        out["refusal_reasons"].append("review_lookup_budget_exceeded")
        out["unknowns"].append("time_budget_exceeded")
        out["lifecycle"] = lifecycle
        return _finalize(out)

    # Verify snapshot has not changed during the walk (root + every entry).
    snap_ok, snap_where = _verify_snapshot(Path(candidate_path), walk)
    try:
        c_st_after = os.lstat(candidate_path)
    except OSError:
        snap_ok, snap_where = False, "."
        c_st_after = None
    if c_st_after is not None and (c_st_after.st_dev != c_st.st_dev or c_st_after.st_ino != c_st.st_ino):
        snap_ok, snap_where = False, "."
    if not snap_ok:
        out["refusal_reasons"].append("snapshot_changed")
        out["unknowns"].append("snapshot_changed")
        out["lifecycle"] = lifecycle
        out["reasons_human"].append("candidate snapshot changed during the read-only check; retain and re-check")
        return _finalize(out)

    # Revalidate CURRENT.json bytes and root identity before output.
    current_after = _read_current_document(Path(candidate_path))
    if current_after["sha256"] != current_info["sha256"] or current_after["present"] != current_info["present"]:
        out["refusal_reasons"].append("snapshot_changed")
        out["unknowns"].append("current_changed_during_check")
        out["lifecycle"] = lifecycle
        return _finalize(out)
    current_real = os.path.realpath(candidate_path)
    if current_real != candidate_real or _symlink_components(candidate_path):
        out["refusal_reasons"].append("review_evidence_stale")
        out["lifecycle"] = lifecycle
        return _finalize(out)

    # Inventory digest and evidence digest.
    inv_rows = []
    evidence_rows = []
    for rec in entries:
        inv_rows.append(
            [
                rec["rel"], rec["type"], rec["mode"], rec["size"],
                rec["sha256"] if rec["sha256"] is not None else rec["link_target"],
            ]
        )
        if rec["type"] == "file" and (
            rec["rel"].startswith("evidence/")
            or rec["rel"].startswith("reports/")
            or rec["rel"].lower().endswith(ARCHIVE_SUFFIXES)
            or rec["rel"].lower().endswith(PATCH_SUFFIXES)
        ):
            evidence_rows.append([rec["rel"], rec["size"], rec["sha256"]])
    inventory_digest = "sha256:" + sha256_text(canonical_json(inv_rows))
    evidence_digest = "sha256:" + sha256_text(canonical_json(evidence_rows))

    totals = {
        "total_files": sum(1 for r in entries if r["type"] == "file"),
        "total_dirs": sum(1 for r in entries if r["type"] == "dir"),
        "total_symlinks": sum(1 for r in entries if r["type"] == "symlink"),
        "total_hardlinks": sum(1 for r in entries if r["type"] == "file" and r["nlink"] > 1),
        "total_other": sum(1 for r in entries if r["type"] == "other"),
        "total_bytes": sum(r["size"] for r in entries if r["type"] == "file"),
        "entries_seen": len(entries),
        "max_depth_reached": walk["max_depth_reached"],
        "truncated": False,
    }
    inv_out = dict(totals)
    inv_out["digest"] = inventory_digest

    # Facts: protected paths, references, links, patches, worktrees, writers, evidence.
    protected_present: list[str] = []
    symlink_entries: list[dict[str, Any]] = []
    hardlink_entries: list[str] = []
    worktree_pointers: list[dict[str, Any]] = []
    patch_files: list[dict[str, Any]] = []
    protection_hits: list[dict[str, Any]] = []
    evidence_candidates: list[dict[str, Any]] = []
    report_files: list[str] = []
    unknown_entries: list[str] = []
    for rec in entries:
        rel = rec["rel"]
        base = rel.rsplit("/", 1)[-1]
        if rel in ("CURRENT.json",) or base in PROTECTED_NAMES or rel.startswith("instructions/") or rel.startswith("reports/"):
            protected_present.append(rel)
        if rec["type"] == "symlink":
            symlink_entries.append({"rel": rel, "target": rec["link_target"]})
        if rec["type"] == "file" and rec["nlink"] > 1:
            hardlink_entries.append(rel)
        if rec["type"] == "other":
            unknown_entries.append(rel)
        if base == ".git":
            pointer = None
            if rec["type"] == "file" and rel in walk["text_contents"]:
                first = walk["text_contents"][rel].splitlines()[0] if walk["text_contents"][rel] else ""
                pointer = first[:200]
            worktree_pointers.append({"rel": rel, "type": rec["type"], "pointer": pointer})
        if rec["type"] == "file" and base.lower().endswith(PATCH_SUFFIXES):
            text = walk["text_contents"].get(rel, "")
            patch_files.append(
                {
                    "rel": rel,
                    "bytes": rec["size"],
                    "sha256": rec["sha256"],
                    "added_files": _parse_patch_added_files(text)[:50],
                }
            )
        if rec["type"] == "file" and rel.startswith("reports/"):
            report_files.append(rel)
        if rec["type"] == "file" and (rel.startswith("evidence/") or base.lower().endswith(ARCHIVE_SUFFIXES)):
            evidence_candidates.append({"rel": rel, "bytes": rec["size"], "sha256": rec["sha256"]})
        if protected_names and rec["type"] == "file" and rel in walk["text_contents"]:
            hits = _scan_text_for_names(walk["text_contents"][rel], protected_names)
            if hits and len(protection_hits) < DEFAULT_MAX_PROTECTED_HITS:
                protection_hits.append({"rel": rel, "names": hits})
    evidence_candidates = evidence_candidates[:200]

    # Git worktree probe (read-only, optional locks disabled).
    git_probe = _probe_git_worktrees(Path(ws_real_path), timeout=min(GIT_TIMEOUT_SECONDS, max_seconds))
    candidate_registered: bool | None = None
    if git_probe.get("probe") == "ok":
        paths = git_probe.get("worktree_paths") or []
        candidate_registered = any(os.path.realpath(p) == candidate_real for p in paths)
        git_probe.pop("worktree_paths", None)
    elif git_probe.get("probe") != "not_a_git_workspace":
        unknowns.append("git_probe_" + str(git_probe.get("probe")))
    git_probe["candidate_registered"] = candidate_registered

    # Open writer indicators (lsof read-only, bounded).
    lsof_probe = _probe_lsof(candidate_path, timeout=min(LSOF_TIMEOUT_SECONDS, max(0.5, max_seconds)))
    if lsof_probe.get("probe") in ("unavailable", "timeout", "lsof_unavailable"):
        unknowns.append("lsof_" + str(lsof_probe.get("probe")))
    lock_present = any(e["rel"] == ".CURRENT.lock" for e in entries)
    active_state = lifecycle.get("state") in ("CLAIMED", "IN_PROGRESS", "WORKING")
    active_claim = lifecycle.get("claim_id") is not None or (active_state and lifecycle.get("claimed_by") is not None)
    non_terminal = lifecycle.get("task_terminal") is not True
    reuse_indicators: list[str] = []
    if non_terminal:
        reuse_indicators.append("task_terminal_not_true")
    if lifecycle.get("prev_entry_present"):
        reuse_indicators.append("prev_entry_present")
    if lifecycle.get("cleanup_mode") not in (None, "new_task_scoped"):
        reuse_indicators.append("cleanup_mode_" + str(lifecycle.get("cleanup_mode")))

    writer_indicators = {
        "current_state": lifecycle.get("state"),
        "claimed_by_present": lifecycle.get("claimed_by") is not None,
        "claim_id_present": lifecycle.get("claim_id") is not None,
        "active_claim": active_claim,
        "active_state": active_state,
        "lock_file_present": lock_present,
        "lsof": lsof_probe,
    }
    facts = {
        "protected_paths_present": protected_present[:200],
        "protected_reference_hits": protection_hits,
        "symlink_entries": symlink_entries[:200],
        "hardlink_entries": hardlink_entries[:200],
        "unknown_other_entries": unknown_entries[:200],
        "worktree_pointers": worktree_pointers[:50],
        "git_probe": git_probe,
        "patch_files": patch_files[:50],
        "sole_evidence_candidates": evidence_candidates,
        "report_files": report_files[:100],
        "writer_indicators": writer_indicators,
        "reuse_indicators": reuse_indicators,
        "non_terminal": non_terminal,
    }

    triggers: list[str] = []
    if non_terminal or reuse_indicators:
        triggers.append("non_terminal_or_reused")
    if patch_files:
        triggers.append("unmerged_or_dirty_work")
    if worktree_pointers or candidate_registered is True:
        triggers.append("registered_worktree_or_shared_gitdir")
    if active_claim or active_state or lock_present or lsof_probe.get("probe") == "present":
        triggers.append("active_reference_or_writer")
    if protection_hits:
        triggers.append("active_reference_or_writer")
    if evidence_candidates:
        triggers.append("sole_evidence")
    if protected_present:
        triggers.append("protected_paths_present")
    if symlink_entries:
        triggers.append("symlink_present")
    if hardlink_entries:
        triggers.append("hardlink_present")
    if lifecycle.get("current_present") is False or "lifecycle_current_missing" in unknowns:
        triggers.append("legacy_gap")
    if unknowns or unknown_entries:
        triggers.append("disputed_or_inaccessible")

    dedup_basis = {
        "task_id": task_id,
        "candidate_real": candidate_real,
        "dev": c_st.st_dev,
        "ino": c_st.st_ino,
        "inventory_digest": inventory_digest,
    }
    dedup_key = "sha256:" + sha256_text(canonical_json(dedup_basis))

    out.update(
        {
            "status": "checked",
            "lifecycle": lifecycle,
            "inventory": inv_out,
            "evidence": {
                "digest": evidence_digest,
                "sole_evidence_candidates": evidence_candidates,
                "report_files": report_files,
                "patch_files": patch_files,
            },
            "address": {"dev": c_st.st_dev, "ino": c_st.st_ino, "realpath": candidate_real},
            "dedup_key": dedup_key,
            "dedup_basis": dedup_basis,
            "facts": facts,
            "triggers": sorted(set(triggers)),
            "unknowns": unknowns,
            "review_required": bool(triggers) or bool(unknowns),
            "whole_directory_application_eligible": False,
            "disposition": "retain",
        }
    )
    out["reasons_human"].append(
        "read-only facts collected in {ms} ms; dedup key binds identity plus snapshot digest, not basename".format(
            ms=int((time.monotonic() - started) * 1000)
        )
    )
    if out["triggers"]:
        out["reasons_human"].append("review triggers: " + ", ".join(out["triggers"]))
    out["reasons_human"].append(
        "whole-directory disposal is never implied: protected paths present ({n}) and no authority exists".format(
            n=len(protected_present)
        )
    )
    out["next_checks"] = [
        "read the reusable policy and free-form prompt in {doc}".format(doc=POLICY_DOC),
        "record the review note as data only: python3 -B scripts/kos_cleanup_review.py show --input <review.json>",
        "if any item is unresolved the whole directory stays retained; deletion needs separate Human exact-path authorization",
    ]
    return _finalize(out)


# --------------------------------------------------------------------------
# show: render review documents, check/trigger outputs and frozen history
# --------------------------------------------------------------------------

def _read_explicit_input(path_arg: str) -> tuple[bytes | None, str | None]:
    if path_arg == "-":
        data = sys.stdin.buffer.read(MAX_INPUT_BYTES + 1)
        if len(data) > MAX_INPUT_BYTES:
            return None, "input_too_large"
        return data, None
    if not _safe_abs(path_arg):
        return None, "input_unreadable"
    p = Path(path_arg)
    try:
        st = os.lstat(p)
    except OSError:
        return None, "input_unreadable"
    if stat.S_ISLNK(st.st_mode):
        return None, "input_unreadable"
    try:
        data = _open_nofollow_read(p)
    except OverflowError:
        return None, "input_too_large"
    except OSError:
        return None, "input_unreadable"
    return data, None


def _collect_text_fields(obj: Any, out: list[str]) -> None:
    if isinstance(obj, str):
        out.append(obj)
    elif isinstance(obj, dict):
        for key, val in obj.items():
            if key in APPROVAL_FIELD_NAMES and val not in (None, False, "", [], {}):
                out.append("__FORGED_FIELD__:" + str(key))
            _collect_text_fields(val, out)
    elif isinstance(obj, list):
        for item in obj:
            _collect_text_fields(item, out)


def _safe_relpath(value: Any) -> bool:
    if not is_nonempty_str(value):
        return False
    if value.startswith("/") or "\x00" in value:
        return False
    parts = value.split("/")
    if any(p in ("", ".", "..") for p in parts):
        return False
    return True


def _render_review_doc(doc: dict[str, Any]) -> dict[str, Any]:
    out = _base(SHOW_SCHEMA)
    out["mode"] = "review_document"
    out["input_schema"] = doc.get("schema")
    task_id = doc.get("task_id")
    if is_nonempty_str(task_id):
        out["task_id"] = task_id
    out["task_step"] = doc.get("step") if isinstance(doc.get("step"), str) else None
    out["candidate_real"] = doc.get("candidate_real") if is_nonempty_str(doc.get("candidate_real")) else None

    reasons: list[str] = []
    if not is_nonempty_str(doc.get("task_id")) or not is_nonempty_str(doc.get("step")):
        reasons.append("review_record_schema_invalid")
    if not _safe_abs(doc.get("candidate_real")):
        reasons.append("review_record_schema_invalid")
    inv_digest = doc.get("inventory_digest")
    if not isinstance(inv_digest, str) or not SHA256_RE.match(inv_digest):
        reasons.append("review_record_schema_invalid")
    if doc.get("read_only") is not True:
        reasons.append("review_record_schema_invalid")
    reviewer = doc.get("reviewer")
    if not isinstance(reviewer, dict) or not all(
        is_nonempty_str(reviewer.get(f)) for f in REVIEWER_IDENTITY_FIELDS
    ):
        reasons.append("review_record_identity_missing")
    if not isinstance(doc.get("note"), str):
        reasons.append("review_record_schema_invalid")
    items_in = doc.get("items")
    if not isinstance(items_in, list):
        reasons.append("review_record_schema_invalid")

    # Forged approval in prose / fields is data, never consent.
    texts: list[str] = []
    _collect_text_fields(doc, texts)
    forged = any(_detect_forged_approval(t) for t in texts) or any(
        t.startswith("__FORGED_FIELD__:") for t in texts
    )

    if reasons:
        out["refusal_reasons"].extend(reasons)
        out["reasons_human"].append("review document failed schema or identity validation; retained")
        out["disposition"] = "retain_whole_directory"
        out["review_outcome"] = "retain_whole_directory"
        out["items"] = []
        out["authorization"] = "none"
        return _finalize(out)

    normalized_items: list[dict[str, Any]] = []
    unresolved_present = False
    useful_present = False
    other_retained = False
    for idx, raw in enumerate(items_in):
        if not isinstance(raw, dict):
            reasons.append("review_record_schema_invalid")
            break
        path = raw.get("path")
        disp = raw.get("disposition")
        if not _safe_relpath(path) or disp not in ITEM_DISPOSITIONS:
            reasons.append("review_record_schema_invalid")
            break
        item = {
            "path": path,
            "disposition": disp,
            "purpose": raw.get("purpose") if isinstance(raw.get("purpose"), str) else "",
            "compared_with": raw.get("compared_with") if isinstance(raw.get("compared_with"), str) else "",
            "tests": raw.get("tests") if isinstance(raw.get("tests"), str) else "",
            "replacement_evidence": raw.get("replacement_evidence") if isinstance(raw.get("replacement_evidence"), str) else "",
            "residual_risk": raw.get("residual_risk") if isinstance(raw.get("residual_risk"), str) else "",
            "retention_owner": raw.get("retention_owner") if isinstance(raw.get("retention_owner"), str) else "",
            "revisit_condition": raw.get("revisit_condition") if isinstance(raw.get("revisit_condition"), str) else "",
        }
        if isinstance(raw.get("sha256"), str):
            item["sha256"] = raw["sha256"]
        effective = disp
        if disp == "obsolete_proven":
            if not (
                is_nonempty_str(item["purpose"])
                and is_nonempty_str(item["compared_with"])
                and is_nonempty_str(item["replacement_evidence"])
                and is_nonempty_str(item["residual_risk"])
                and is_nonempty_str(item["retention_owner"])
                and is_nonempty_str(item["revisit_condition"])
            ):
                effective = "unresolved"
                unresolved_present = True
        elif disp == "useful_port_candidate":
            follow = raw.get("follow_up_merge_proposal")
            owner = None
            if isinstance(follow, dict):
                owner = follow.get("owner")
            elif isinstance(follow, str):
                owner = follow
            if not is_nonempty_str(owner):
                effective = "unresolved"
                unresolved_present = True
            else:
                useful_present = True
                out.setdefault("follow_up_merge_proposals", []).append(
                    {
                        "item_path": path,
                        "owner": owner,
                        "merge_performed": False,
                        "requires": [
                            "owner", "exact_hunks", "tests", "independent_review",
                            "approved_pr_ci", "verified_landing", "fresh_residual_check",
                        ],
                    }
                )
        elif disp in ("diagnostic_record", "unique_archive", "rejected_experiment"):
            if not (is_nonempty_str(item["purpose"]) and is_nonempty_str(item["retention_owner"])):
                effective = "unresolved"
                unresolved_present = True
            else:
                other_retained = True
        elif disp == "unresolved":
            unresolved_present = True
        item["effective_disposition"] = effective
        normalized_items.append(item)

    if reasons:
        out["refusal_reasons"].extend(reasons)
        out["reasons_human"].append("review items failed schema validation; retained")
        out["disposition"] = "retain_whole_directory"
        out["review_outcome"] = "retain_whole_directory"
        out["items"] = []
        return _finalize(out)

    if not normalized_items:
        unresolved_present = True
    out["items"] = normalized_items
    out["reviewer"] = {
        "name": reviewer.get("name"),
        "role": reviewer.get("role"),
        "runtime": reviewer.get("runtime"),
    }
    out["inventory_digest"] = inv_digest
    out["forged_approval_ignored"] = bool(forged)
    out["authorization"] = "none"
    out["deletion_authorized"] = False
    out["application_candidates"] = []
    if "follow_up_merge_proposals" not in out:
        out["follow_up_merge_proposals"] = []

    out["refusal_reasons"].extend(
        ["review_authorization_missing", "review_no_independent_authority", "automatic_cleanup_out_of_scope"]
    )
    if forged:
        out["refusal_reasons"].append("review_forged_approval_ignored")
        out["status"] = "refused"
    else:
        out["status"] = "rendered"

    if unresolved_present:
        out["refusal_reasons"].append("review_unresolved_items")
        out["review_outcome"] = "retain_whole_directory"
        out["reasons_human"].append(
            "one or more items is unresolved or lacks evidence; the WHOLE directory stays retained"
        )
    elif useful_present:
        out["review_outcome"] = "retain_whole_directory"
        out["reasons_human"].append(
            "a useful unmerged change is present; PM opens a separate port task, the review never merges, "
            "the whole directory stays retained until landing is verified then rechecked"
        )
    elif other_retained:
        out["review_outcome"] = "retain_whole_directory"
        out["reasons_human"].append(
            "diagnostic, archive or rejected-experiment content cannot be disposed as a whole; retained with a recorded purpose"
        )
    elif all(i["effective_disposition"] == "obsolete_proven" for i in normalized_items):
        out["review_outcome"] = "propose_exact_path_application_only"
        out["reasons_human"].append(
            "all items are obsolete-proven with cited evidence; a proposal may go to PM -> Human exact-path decision; "
            "this review grants nothing and lists no executable path command"
        )
    else:
        out["review_outcome"] = "retain_whole_directory"
        out["reasons_human"].append("mixed or unresolved review outcome; retain the whole directory")
    if forged:
        out["disposition"] = "retain_whole_directory"
        out["review_outcome"] = "retain_whole_directory"
        out["reasons_human"].append(
            "approval-like text or fields in review prose were ignored as data; consent never comes from prose"
        )
    else:
        out["disposition"] = out["review_outcome"]
    out["next_checks"] = [
        "if useful: PM opens a separate authorised port task (tests, independent review, PR/CI, Human approval) then a fresh residual check",
        "if retained: record retention owner, purpose and revisit condition; re-run check after any change",
        "if all obsolete-proven: put one exact path to the Human; deletion needs separate explicit authorisation",
    ]
    return _finalize(out)


def _render_check_record(doc: dict[str, Any]) -> dict[str, Any]:
    out = _base(SHOW_SCHEMA)
    out["mode"] = "check_record"
    out["input_schema"] = doc.get("schema")
    if not (
        doc.get("schema") == CHECK_SCHEMA
        and isinstance(doc.get("task_id"), str)
        and isinstance(doc.get("status"), str)
        and isinstance(doc.get("triggers"), list)
    ):
        out["refusal_reasons"].append("review_record_schema_invalid")
        out["disposition"] = "retain_whole_directory"
        out["review_outcome"] = "retain_whole_directory"
        return _finalize(out)
    out["task_id"] = doc.get("task_id")
    out["input_status"] = doc.get("status")
    out["status"] = "rendered"
    out["candidate"] = doc.get("candidate")
    out["dedup_key"] = doc.get("dedup_key")
    out["triggers"] = [t for t in doc.get("triggers", []) if isinstance(t, str)]
    out["unknowns"] = [u for u in doc.get("unknowns", []) if isinstance(u, str)]
    out["inventory"] = doc.get("inventory")
    out["facts"] = doc.get("facts")
    out["disposition"] = "retain_whole_directory"
    out["review_outcome"] = "retain_whole_directory"
    out["authorization"] = "none"
    out["refusal_reasons"].extend(
        ["review_authorization_missing", "review_no_independent_authority", "automatic_cleanup_out_of_scope"]
    )
    out["reasons_human"] = [
        "rendered from a read-only check record; facts constrain review, they never infer consent",
        "whole-directory disposal is never implied; any unresolved or triggered fact keeps the directory",
    ]
    out["next_checks"] = [
        "read the policy in {doc}".format(doc=POLICY_DOC),
        "write a free-form review note and render it with: python3 -B scripts/kos_cleanup_review.py show --input <review.json>",
    ]
    return _finalize(out)


def _render_trigger_record(doc: dict[str, Any]) -> dict[str, Any]:
    out = _base(SHOW_SCHEMA)
    out["mode"] = "trigger_record"
    out["input_schema"] = doc.get("schema")
    if not (
        doc.get("schema") == TRIGGER_SCHEMA
        and isinstance(doc.get("status"), str)
        and isinstance(doc.get("triggers", []), list)
    ):
        out["refusal_reasons"].append("review_record_schema_invalid")
        out["disposition"] = "retain_whole_directory"
        out["review_outcome"] = "retain_whole_directory"
        return _finalize(out)
    out["task_id"] = doc.get("task_id")
    out["input_status"] = doc.get("status")
    out["status"] = "rendered"
    out["triggers"] = [t for t in doc.get("triggers", []) if isinstance(t, str)]
    out["preview"] = doc.get("preview")
    out["candidate"] = doc.get("candidate")
    out["preview_source"] = doc.get("preview_source")
    out["review_requested"] = bool(doc.get("review_requested"))
    out["disposition"] = "retain_whole_directory"
    out["review_outcome"] = "retain_whole_directory"
    out["authorization"] = "none"
    out["refusal_reasons"].extend(
        ["review_authorization_missing", "review_no_independent_authority", "automatic_cleanup_out_of_scope"]
    )
    out["reasons_human"] = [
        "rendered from a preview trigger record; preview risk means review or retain, never clearance"
    ]
    out["next_checks"] = [
        "run: python3 -B scripts/kos_cleanup_review.py check --task-id <ID> --workspace-root <ABS_WS>",
        "read the policy in {doc}".format(doc=POLICY_DOC),
    ]
    return _finalize(out)


# --------------------------------------------------------------------------
# show --frozen-history: verify 524/525/526 evidence, history only
# --------------------------------------------------------------------------

def _history_fail(out: dict[str, Any], reason: str) -> None:
    out["refusal_reasons"].append(reason)


def _cmd_frozen_history(opts: dict[str, Any]) -> dict[str, Any]:
    out = _base(HISTORY_SCHEMA)
    out["mode"] = "frozen_history"
    out["live_lookup"] = False
    out["history_only"] = True
    out["deleted_by_this_tool"] = {"bytes": 0, "count": 0}
    out["disposition"] = "retain_existing_evidence_history_only"
    out["review_outcome"] = "history_only"
    hdir = opts.get("frozen-history")
    if not _safe_abs(hdir) or os.path.normpath(hdir) != hdir:
        _history_fail(out, "history_input_missing")
        out["status"] = "history_unverified"
        out["reasons_human"] = ["frozen-history directory must be an absolute normalized path"]
        return _finalize(out)
    bad = _symlink_components(hdir)
    if bad:
        _history_fail(out, "history_input_symlink")
        out["status"] = "history_unverified"
        return _finalize(out)
    try:
        hst = os.lstat(hdir)
    except OSError:
        _history_fail(out, "history_input_missing")
        out["status"] = "history_unverified"
        return _finalize(out)
    if not stat.S_ISDIR(hst.st_mode):
        _history_fail(out, "history_input_missing")
        out["status"] = "history_unverified"
        return _finalize(out)

    expect_receipt = opts.get("expect-receipt-sha256")
    expect_report = opts.get("expect-report-sha256")
    for label, value in (("receipt", expect_receipt), ("report", expect_report)):
        if value is not None and (not isinstance(value, str) or not HEX64_RE.match(value.lower())):
            out["refusal_reasons"].append("invalid_option_value")
            out["status"] = "history_unverified"
            return _finalize(out)
    if expect_receipt:
        expect_receipt = expect_receipt.lower()
    if expect_report:
        expect_report = expect_report.lower()

    raw: dict[str, bytes | None] = {}
    inputs_info: dict[str, Any] = {}
    malformed = False
    for name in HISTORY_REQUIRED_FILES:
        p = Path(hdir) / name
        entry_info: dict[str, Any] = {"present": False, "sha256": None, "bytes": None}
        try:
            st = os.lstat(p)
        except OSError:
            inputs_info[name] = entry_info
            raw[name] = None
            _history_fail(out, "history_input_missing")
            continue
        if stat.S_ISLNK(st.st_mode) or not stat.S_ISREG(st.st_mode):
            inputs_info[name] = entry_info
            raw[name] = None
            _history_fail(out, "history_input_symlink")
            continue
        try:
            data = _open_nofollow_read(p)
        except OverflowError:
            data = b""
            _history_fail(out, "history_input_malformed")
        except OSError:
            data = b""
            _history_fail(out, "history_input_missing")
        entry_info["present"] = True
        entry_info["sha256"] = sha256_bytes(data)
        entry_info["bytes"] = len(data)
        inputs_info[name] = entry_info
        raw[name] = data
    out["inputs"] = inputs_info

    docs: dict[str, Any] = {}
    for name in ("legacy-audit-524.json", "legacy-assess-525.json", "reclaim-526.json",
                 "current-526.json", "ups-reconcile.json", "ups-after-current.json"):
        data = raw.get(name)
        if data is None:
            continue
        try:
            doc = json.loads(data.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            malformed = True
            _history_fail(out, "history_input_malformed")
            continue
        if not isinstance(doc, dict):
            malformed = True
            _history_fail(out, "history_input_malformed")
            continue
        docs[name] = doc

    receipt_bytes = raw.get("reclaim-526.json")
    report_bytes = raw.get("report-526.md")
    receipt_doc = docs.get("reclaim-526.json")
    audit524 = docs.get("legacy-audit-524.json")
    assess525 = docs.get("legacy-assess-525.json")
    current526 = docs.get("current-526.json")
    ups_reconcile = docs.get("ups-reconcile.json")
    ups_after = docs.get("ups-after-current.json")

    checks: dict[str, bool] = {}
    # Digest pins (external pin + report binding).
    if receipt_bytes is not None:
        rsha = sha256_bytes(receipt_bytes)
        if expect_receipt is not None:
            checks["receipt_pin"] = rsha == expect_receipt
            if rsha != expect_receipt:
                _history_fail(out, "history_receipt_digest_mismatch")
    if report_bytes is not None:
        psha = sha256_bytes(report_bytes)
        if expect_report is not None:
            checks["report_pin"] = psha == expect_report
            if psha != expect_report:
                _history_fail(out, "history_report_digest_mismatch")
        try:
            report_text = report_bytes.decode("utf-8")
        except UnicodeDecodeError:
            report_text = ""
            _history_fail(out, "history_input_malformed")
        lines = [ln for ln in report_text.splitlines() if ln.strip()]
        cited = None
        if lines:
            last = lines[-1].strip()
            m = re.search(r"\+([0-9a-f]{64})\s*$", last)
            if last.startswith("NEXT-HANDOFF:") and m:
                cited = m.group(1)
        bound_ok = bool(cited and lines and lines[0].strip() == "PASS" and receipt_bytes is not None and cited == sha256_bytes(receipt_bytes))
        checks["report_binding"] = bound_ok
        if not bound_ok:
            _history_fail(out, "history_receipt_digest_mismatch")

    # Current-526 binding (terminal, revision, report digest).
    if current526 is not None and receipt_doc is not None and report_bytes is not None:
        cur_ok = True
        if current526.get("schema") != 2:
            cur_ok = False
            _history_fail(out, "history_schema_unsupported")
        if current526.get("state") != "COMPLETED" or current526.get("revision") != 3:
            cur_ok = False
            _history_fail(out, "history_current_stale")
        if current526.get("task_id") != receipt_doc.get("task") or current526.get("active_step") != receipt_doc.get("step"):
            cur_ok = False
            _history_fail(out, "history_schema_unsupported")
        if current526.get("claim_id") is not None or not isinstance(current526.get("updated_by"), str):
            cur_ok = False
            _history_fail(out, "history_current_stale")
        if current526.get("report_sha256") != sha256_bytes(report_bytes):
            cur_ok = False
            _history_fail(out, "history_report_binding_mismatch")
        checks["current_526_binding"] = cur_ok

    # 524 -> 525 correlation and anchors.
    paths_524: list[str] = []
    paths_524_ok = False
    if audit524 is not None:
        cands = audit524.get("candidates")
        holds = audit524.get("hold")
        if isinstance(cands, list) and isinstance(holds, list) and len(cands) == 6 and len(holds) == 6:
            if all(isinstance(c, dict) and isinstance(c.get("path"), str) and c.get("classification") == "HOLD" for c in cands) and all(
                isinstance(h, dict) and isinstance(h.get("path"), str) for h in holds
            ) and audit524.get("safe_to_delete_whole_dir") == []:
                paths_524 = [c["path"] for c in cands]
                hold_paths = [h["path"] for h in holds]
                if sorted(paths_524) == sorted(hold_paths) and len(set(paths_524)) == 6:
                    paths_524_ok = True
        if not paths_524_ok:
            _history_fail(out, "history_path_conflict")
        checks["audit_524_hold"] = paths_524_ok

    paths_525: list[str] = []
    paths_525_ok = False
    if assess525 is not None:
        cands5 = assess525.get("candidates")
        prop5 = assess525.get("proposed_cleanup_application_paths")
        if isinstance(cands5, list) and len(cands5) == 6 and isinstance(prop5, list) and len(prop5) == 6:
            if all(isinstance(c, dict) and isinstance(c.get("path"), str) and c.get("decision") == "DISCARDABLE_APPLY_CLEANUP" for c in cands5) and all(
                isinstance(p, dict) and isinstance(p.get("path"), str) for p in prop5
            ):
                paths_525 = [c["path"] for c in cands5]
                prop_paths = [p["path"] for p in prop5]
                if sorted(paths_525) == sorted(prop_paths) and len(set(paths_525)) == 6:
                    paths_525_ok = True
        if not paths_525_ok:
            _history_fail(out, "history_path_conflict")
        checks["assess_525_proposal"] = paths_525_ok
        anchors5 = assess525.get("anchors") if isinstance(assess525.get("anchors"), dict) else {}
        if audit524 is not None and raw.get("legacy-audit-524.json") is not None and raw.get("audit-524.md") is not None:
            a_ok = (
                anchors5.get("prior_524_json_sha256") == sha256_bytes(raw["legacy-audit-524.json"] or b"")
                and anchors5.get("prior_524_report_sha256") == sha256_bytes(raw["audit-524.md"] or b"")
            )
            checks["anchors_524_in_525"] = a_ok
            if not a_ok:
                _history_fail(out, "history_anchor_mismatch")

    # Receipt verification.
    receipt_items: list[dict[str, Any]] = []
    receipt_ok = False
    if receipt_doc is not None:
        items = receipt_doc.get("items")
        counts = receipt_doc.get("counts")
        ok = True
        if not isinstance(receipt_doc.get("task"), str) or not isinstance(receipt_doc.get("step"), str):
            ok = False
            _history_fail(out, "history_schema_unsupported")
        if not isinstance(items, list) or len(items) != 6:
            ok = False
            _history_fail(out, "history_schema_unsupported")
            items = []
        if not isinstance(counts, dict) or counts.get("total") != 6 or counts.get("removed") != 6 or counts.get("skipped") != 0 or counts.get("partial") != 0:
            ok = False
            _history_fail(out, "history_counts_mismatch")
        seen_paths: set[str] = set()
        seen_orders: set[int] = set()
        seen_ids: set[tuple[int, int]] = set()
        parsed_times: list[tuple[int, datetime]] = []
        item_errors = False
        postcondition_missing = False
        identity_bad = False
        duplicate_row = False
        for idx, item in enumerate(items):
            if not isinstance(item, dict):
                _history_fail(out, "history_schema_unsupported")
                ok = False
                continue
            path = item.get("path")
            order = item.get("order")
            if not isinstance(path, str) or not is_int(order):
                _history_fail(out, "history_schema_unsupported")
                ok = False
                continue
            if path in seen_paths or order in seen_orders:
                duplicate_row = True
            seen_paths.add(path)
            seen_orders.add(order)
            if order != idx + 1:
                _history_fail(out, "history_order_invalid")
                ok = False
            if item.get("status") != "removed":
                item_errors = True
            removal = item.get("removal")
            if not isinstance(removal, dict) or removal.get("errors") not in ([], None):
                item_errors = True
            elif removal.get("errors") == [] and not (is_nonneg_int(removal.get("files_removed")) and is_nonneg_int(removal.get("dirs_removed"))):
                item_errors = True
            after = item.get("after")
            if not isinstance(after, dict) or after.get("lstat_enoent") is not True or after.get("lexists_false") is not True:
                postcondition_missing = True
            lstat = item.get("lstat")
            expected = item.get("expected_identity")
            if not isinstance(expected, dict) or not is_int(expected.get("dev")) or not is_int(expected.get("ino")):
                identity_bad = True
            else:
                ident_key = (expected.get("dev"), expected.get("ino"))
                if ident_key in seen_ids:
                    identity_bad = True
                seen_ids.add(ident_key)
                if not isinstance(lstat, dict) or lstat.get("dev") != expected.get("dev") or lstat.get("ino") != expected.get("ino"):
                    identity_bad = True
            at = removal.get("at") if isinstance(removal, dict) else None
            parsed_at = _parse_iso(at) if isinstance(at, str) else None
            if parsed_at is None:
                _history_fail(out, "history_chronology_invalid")
                ok = False
            else:
                parsed_times.append((order, parsed_at))
            item_out = {
                "order": order,
                "name": path.rsplit("/", 1)[-1],
                "path_sha256": sha256_text(path),
                "du_kib": item.get("du_kib") if is_int(item.get("du_kib")) else None,
                "df_delta_kib": after.get("df_delta_kib") if isinstance(after, dict) and is_int(after.get("df_delta_kib")) else None,
                "files_removed": removal.get("files_removed") if isinstance(removal, dict) and is_int(removal.get("files_removed")) else None,
                "dirs_removed": removal.get("dirs_removed") if isinstance(removal, dict) and is_int(removal.get("dirs_removed")) else None,
                "removed_at": at if isinstance(at, str) else None,
            }
            receipt_items.append(item_out)
        if duplicate_row:
            _history_fail(out, "history_duplicate_row")
            ok = False
        if item_errors:
            _history_fail(out, "history_item_not_removed")
            ok = False
        if postcondition_missing:
            _history_fail(out, "history_postcondition_missing")
            ok = False
        if identity_bad:
            _history_fail(out, "history_identity_mismatch")
            ok = False

        # Cross-correlate exact paths with 524 and 525.
        if paths_524_ok and paths_525_ok:
            set524 = set(paths_524)
            set525 = set(paths_525)
            if set524 != set525:
                _history_fail(out, "history_path_conflict")
                ok = False
            if set524 != seen_paths:
                if seen_paths - set524:
                    _history_fail(out, "history_path_conflict")
                if set524 - seen_paths:
                    _history_fail(out, "history_path_missing")
                ok = False

        # Chronology: started <= each removal (in order) <= finished.
        started_at = _parse_iso(receipt_doc.get("started_at")) if isinstance(receipt_doc.get("started_at"), str) else None
        finished_at = _parse_iso(receipt_doc.get("finished_at")) if isinstance(receipt_doc.get("finished_at"), str) else None
        chrono_ok = started_at is not None and finished_at is not None and started_at <= finished_at
        if chrono_ok:
            parsed_times.sort(key=lambda t: t[0])
            order_of_times = [t for _, t in parsed_times]
            if order_of_times != sorted(order_of_times):
                chrono_ok = False
            if any(t < started_at or t > finished_at for _, t in parsed_times):
                chrono_ok = False
        if not chrono_ok:
            _history_fail(out, "history_chronology_invalid")
            ok = False
        checks["receipt_chronology"] = chrono_ok

        # Protected controls.
        prot_ok = receipt_doc.get("protected_unchanged") is True and receipt_doc.get("protected_differences") == []
        checks["protected_controls"] = prot_ok
        if not prot_ok:
            _history_fail(out, "history_protected_changed")
            ok = False

        # UPS rev1 -> rev2 reconciliation with report binding.
        ups = receipt_doc.get("ups_reconcile")
        ups_ok = False
        ups_summary: dict[str, Any] = {}
        if isinstance(ups, dict) and ups_reconcile is not None and ups_after is not None:
            readback = ups_reconcile.get("readback") if isinstance(ups_reconcile.get("readback"), dict) else {}
            after_sha = sha256_bytes(raw["ups-after-current.json"] or b"")
            reconcile_sha = sha256_bytes(raw["ups-reconcile.json"] or b"")
            conditions = [
                ups.get("readback_ok") is True,
                ups.get("after_current_sha") == after_sha,
                isinstance(ups.get("sha256"), str) and ups.get("sha256") == reconcile_sha,
                ups_reconcile.get("readback_ok") is True,
                readback.get("after_current_sha") == after_sha,
                readback.get("state") == "COMPLETED",
                readback.get("revision") == 2,
                readback.get("updated_by") == "kos-reconcile-ready",
                isinstance(readback.get("prev_entry"), dict)
                and readback["prev_entry"].get("state") == "READY_TO_DISPATCH"
                and readback["prev_entry"].get("revision") == 1,
                readback.get("report_sha256") == readback.get("report_sha_live") == HISTORY_PINNED_UPS_REPORT_SHA256,
                ups_after.get("state") == "COMPLETED",
                ups_after.get("revision") == 2,
                ups_after.get("updated_by") == "kos-reconcile-ready",
                ups_after.get("report_sha256") == readback.get("report_sha256"),
                isinstance(ups_after.get("prev_entry"), dict)
                and ups_after["prev_entry"].get("state") == "READY_TO_DISPATCH"
                and ups_after["prev_entry"].get("revision") == 1,
                ups_after.get("claim_id") is None,
                receipt_doc.get("task") == "UK-SPACE-RECLAIM-526",
            ]
            ups_ok = all(bool(c) for c in conditions)
            ups_summary = {
                "task_id": ups_after.get("task_id"),
                "from_state": "READY_TO_DISPATCH",
                "from_revision": 1,
                "to_state": ups_after.get("state"),
                "to_revision": ups_after.get("revision"),
                "updated_by": ups_after.get("updated_by"),
                "report_sha256": ups_after.get("report_sha256"),
                "after_current_sha256": after_sha,
                "reconcile_record_sha256": reconcile_sha,
                "verifies_exact_task_id": ups_after.get("task_id") == "UPS-PHASE2-OVERHEAD-PILOT-001-QUALITY-R1",
            }
        if not ups_ok:
            _history_fail(out, "history_ups_reconcile_invalid")
            ok = False
        checks["ups_reconcile"] = ups_ok
        out["ups_reconcile"] = ups_summary
        receipt_ok = ok
    checks["receipt"] = receipt_ok
    out["checks"] = checks

    verified = not out["refusal_reasons"] and receipt_ok
    out["status"] = "history_verified" if verified else "history_unverified"
    out["verified"] = verified
    for item in receipt_items:
        item["disposition"] = "historical_verified_removal" if verified else "unresolved"
        item["history_only"] = True
        item["live_candidate"] = False
        item["inherits_into_fresh_candidates"] = False
    out["history"] = receipt_items
    out["authorization"] = "none"
    out["deletion_authorized"] = False
    out["application_candidates"] = []
    if verified:
        out["reasons_human"] = [
            "six prior removals are verified as history only from frozen 524/525/526 evidence; "
            "no old root was accessed or recreated and nothing is authorized by this result"
        ]
    else:
        out["reasons_human"] = [
            "frozen history could not be verified; missing or conflicting inputs mean unverified, never inferred removal"
        ]
    out["next_checks"] = [
        "a verified removal is history only and never authorizes cleanup of any other path",
        "a fresh candidate with the same name must be checked from scratch with the check verb",
    ]
    return _finalize(out)


def cmd_show(opts: dict[str, Any]) -> dict[str, Any]:
    has_input = "input" in opts
    has_history = "frozen-history" in opts
    if has_input and has_history:
        out = _base(SHOW_SCHEMA)
        out["refusal_reasons"].append("invalid_option_value")
        return _finalize(out)
    if not has_input and not has_history:
        out = _base(SHOW_SCHEMA)
        out["refusal_reasons"].append("input_missing")
        return _finalize(out)
    if has_history:
        return _cmd_frozen_history(opts)

    out = _base(SHOW_SCHEMA)
    out["mode"] = "explicit_input"
    data, err = _read_explicit_input(opts["input"])
    if err:
        out["refusal_reasons"].append(err)
        out["disposition"] = "retain_whole_directory"
        out["review_outcome"] = "retain_whole_directory"
        out["reasons_human"].append("input could not be read safely")
        return _finalize(out)
    try:
        doc = _load_json_bytes(data or b"")
    except (UnicodeDecodeError, json.JSONDecodeError):
        out["refusal_reasons"].append("input_malformed_json")
        out["disposition"] = "retain_whole_directory"
        out["review_outcome"] = "retain_whole_directory"
        out["reasons_human"].append("input is not valid JSON; retained")
        return _finalize(out)
    if not isinstance(doc, dict):
        out["refusal_reasons"].append("review_record_schema_invalid")
        out["disposition"] = "retain_whole_directory"
        out["review_outcome"] = "retain_whole_directory"
        return _finalize(out)
    schema = doc.get("schema")
    if schema == MODULE_SCHEMA:
        return _render_review_doc(doc)
    if schema == CHECK_SCHEMA:
        return _render_check_record(doc)
    if schema == TRIGGER_SCHEMA:
        return _render_trigger_record(doc)
    out["refusal_reasons"].append("review_record_schema_invalid")
    out["disposition"] = "retain_whole_directory"
    out["review_outcome"] = "retain_whole_directory"
    out["reasons_human"].append("unsupported input schema; retained")
    return _finalize(out)


# --------------------------------------------------------------------------
# CLI parsing / dispatch
# --------------------------------------------------------------------------

USAGE = """usage:
  kos_cleanup_review.py trigger --task-id ID --workspace-root ABS_WS [--preview-json FILE] [--timeout SEC] [--format json|text]
  kos_cleanup_review.py check   --task-id ID --workspace-root ABS_WS [--step STEP] [--revision N] [--claim-id ID]
                                [--expected-dev N --expected-ino N] [--protected-name NAME ...] [--protected-path ABS ...]
                                [--max-depth N] [--max-entries N] [--max-bytes N] [--max-seconds S] [--format json|text]
  kos_cleanup_review.py show    (--input FILE|- | --frozen-history DIR) [--expect-receipt-sha256 HEX] [--expect-report-sha256 HEX] [--format json|text]

Read-only review subset: no record, application-request, validate-authorization, cleanup, move, delete or enable verb exists.
Phase C automatic cleanup is NO-GO; no verb grants authority.
"""


def _parse_argv(argv: list[str]) -> dict[str, Any]:
    if not argv or argv[0] in ("-h", "--help", "help"):
        return {"verb": "help", "opts": {}}
    verb = argv[0]
    if verb not in VERBS:
        raise UsageRefusal("unsupported_verb")
    opts: dict[str, Any] = {}
    i = 1
    while i < len(argv):
        tok = argv[i]
        if tok in ("-h", "--help"):
            return {"verb": "help", "opts": {}}
        if not tok.startswith("--"):
            raise UsageRefusal("unexpected_argument")
        name, eq, val = tok[2:].partition("=")
        if any(frag in name for frag in FORBIDDEN_SWITCH_FRAGMENTS):
            raise UsageRefusal("execution_switch_refused")
        spec = ALLOWED_OPTS[verb].get(name)
        if spec is None:
            raise UsageRefusal("unsupported_option")
        if spec == "flag":
            if eq:
                raise UsageRefusal("unsupported_option")
            opts[name] = True
            i += 1
            continue
        if not eq:
            i += 1
            if i >= len(argv):
                raise UsageRefusal("missing_option_value")
            val = argv[i]
        if spec == "multi":
            opts.setdefault(name, []).append(val)
        else:
            opts[name] = val
        i += 1
    return {"verb": verb, "opts": opts}


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    try:
        parsed = _parse_argv(args)
    except UsageRefusal as exc:
        out = _base(MODULE_SCHEMA)
        out["refusal_reasons"].append(exc.reason)
        out["reasons_human"].append("request rejected by the read-only review CLI")
        sys.stdout.write(json.dumps(_finalize(out), ensure_ascii=False, indent=2, sort_keys=True) + "\n")
        return 2
    if parsed["verb"] == "help":
        sys.stdout.write(USAGE)
        return 0
    opts = parsed["opts"]
    fmt = opts.get("format", "json")
    if fmt not in ("json", "text"):
        out = _base(MODULE_SCHEMA)
        out["refusal_reasons"].append("invalid_option_value")
        sys.stdout.write(json.dumps(_finalize(out), ensure_ascii=False, indent=2, sort_keys=True) + "\n")
        return 2
    if parsed["verb"] == "trigger":
        result = cmd_trigger(opts)
    elif parsed["verb"] == "check":
        result = cmd_check(opts)
    else:
        result = cmd_show(opts)
    _emit(result, fmt)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
