#!/usr/bin/env python3
"""Shared library for the opt-in KOS workspace tools (L-01 / L-02 / F-01).

Read-only reference code used by kos-ledger-check, kos-plan-check, kos-cleanup
and kos-sim (phase doc KOS-WORKSPACE-001-PHASE-R2 section 3.3). It provides:

* the initial KOS3xxx diagnostic code / token table and exclusion vocabularies;
* the canonical resource-ledger rows digest;
* a small JSON Schema (draft 2020-12 subset) interpreter used to check the
  ``schemas/kos-*-v1.schema.json`` files, plus independent reference evaluators
  for every ``kos.*`` namespace (schema / evaluator parity is tested);
* the A-01 Authorization resolver for top-level and extension slots;
* fixed-floor exclusion checks for cleanup and branch-deletion AUTHs;
* the ``delete_task_remote_branch`` predicate evaluator (predicates 1-6) with an
  injectable observer.

Nothing here deletes, writes, contacts a service or creates authority. Results
are data. Exit-code convention: 0 pass (info tokens allowed), 1 at least one
blocking token, 2 authorization or input cannot be resolved (UNKNOWN), 64 usage.
S3-S6 only append constants and functions; existing signatures do not change.
"""

from __future__ import annotations

import hashlib
import os
import json
import re
import sys
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Callable, Iterable, Mapping

LIBRARY_VERSION = "1.0.0"
SUPPORTED_VERSION = "1.0"
PROPOSED_VERSION = "1.0-proposed"
ROOT = Path(__file__).resolve().parents[1]
SCHEMA_DIR = ROOT / "schemas"

EXIT_PASS = 0
EXIT_BLOCKED = 1
EXIT_UNKNOWN = 2
EXIT_USAGE = 64

# 文档化的输出标记（B16）：tool_unavailable（KOS3517）的诊断 message 一律以此前缀开头，
# 调用方据此即可在不解析散文的前提下识别「探针不可用」。退出码仍是 1（不改 fail-closed 语义）；
# 机制与 B09 的 lease 前缀一致：登记表中该行即约定接口。
PREFIX_TOOL_UNAVAILABLE = "probe unavailable: "

# --------------------------------------------------------------------------
# Diagnostic codes (initial allocation, S2). code -> (token, exit code).
# KOS31xx ledger, KOS32xx reservation / lease, KOS33xx planning,
# KOS34xx extension and A-01 resolution, KOS35xx cleanup and branch-delete guards.
# --------------------------------------------------------------------------
CODES: dict[str, tuple[str, int]] = {
    "KOS3101": ("row_not_terminal", EXIT_BLOCKED),
    "KOS3102": ("row_unresolved_field", EXIT_BLOCKED),
    "KOS3103": ("envelope_size_budget", EXIT_BLOCKED),
    "KOS3104": ("registered_late", EXIT_BLOCKED),
    "KOS3105": ("carrier_writeback_overdue", EXIT_BLOCKED),
    "KOS3106": ("reconcile_overdue", EXIT_BLOCKED),
    "KOS3107": ("deletion_time_unknown", EXIT_BLOCKED),
    "KOS3108": ("path_not_in_ledger", EXIT_BLOCKED),
    "KOS3109": ("row_outside_snapshot_or_bounds", EXIT_BLOCKED),
    "KOS3110": ("other_task", EXIT_BLOCKED),
    "KOS3201": ("reservation_unresolved", EXIT_BLOCKED),
    "KOS3202": ("operate_non_leased_resource", EXIT_BLOCKED),
    "KOS3203": ("erase_or_delete_base_device", EXIT_BLOCKED),
    "KOS3301": ("cross_action_supersedes", EXIT_BLOCKED),
    "KOS3302": ("assignment_change_out_of_bounds", EXIT_BLOCKED),
    "KOS3401": ("extension_namespace_unknown", EXIT_UNKNOWN),
    "KOS3402": ("extension_version_unsupported", EXIT_UNKNOWN),
    "KOS3403": ("extension_schema_invalid", EXIT_UNKNOWN),
    "KOS3404": ("authorization_missing", EXIT_UNKNOWN),
    "KOS3405": ("authorization_not_active", EXIT_UNKNOWN),
    "KOS3406": ("authorization_consumption_invalid", EXIT_UNKNOWN),
    "KOS3407": ("authorization_action_mismatch", EXIT_UNKNOWN),
    "KOS3408": ("authorization_target_mismatch", EXIT_UNKNOWN),
    "KOS3409": ("authorization_issuer_mismatch", EXIT_UNKNOWN),
    "KOS3410": ("decision_source_unresolved", EXIT_UNKNOWN),
    "KOS3411": ("authorization_bindings_empty", EXIT_UNKNOWN),
    "KOS3412": ("authorization_expired", EXIT_UNKNOWN),
    "KOS3413": ("supersedes_chain_invalid", EXIT_UNKNOWN),
    "KOS3414": ("authorization_slot_mismatch", EXIT_UNKNOWN),
    "KOS3415": ("merge_authorization_unresolved", EXIT_UNKNOWN),
    "KOS3416": ("delete_auth_floor_missing", EXIT_UNKNOWN),
    "KOS3417": ("cleanup_auth_floor_missing", EXIT_UNKNOWN),
    "KOS3418": ("proposed_version_non_authoritative", EXIT_PASS),
    "KOS3419": ("record_unreadable", EXIT_UNKNOWN),
    "KOS3501": ("dirty_worktree", EXIT_BLOCKED),
    "KOS3502": ("ignored_files_in_worktree", EXIT_BLOCKED),
    "KOS3503": ("unmerged_or_unarchived_branch", EXIT_BLOCKED),
    "KOS3504": ("remote_branch_delete", EXIT_BLOCKED),
    "KOS3505": ("evidence_hold_original", EXIT_BLOCKED),
    "KOS3506": ("keep_row", EXIT_BLOCKED),
    "KOS3507": ("symlink_or_root_escape", EXIT_BLOCKED),
    "KOS3508": ("virtual_or_foreign_mount", EXIT_BLOCKED),
    "KOS3509": ("recent_write_24h", EXIT_BLOCKED),
    "KOS3510": ("open_files", EXIT_BLOCKED),
    "KOS3511": ("force_flags", EXIT_BLOCKED),
    "KOS3512": ("merge", EXIT_BLOCKED),
    "KOS3513": ("release", EXIT_BLOCKED),
    "KOS3514": ("tag", EXIT_BLOCKED),
    "KOS3515": ("clock_skew", EXIT_BLOCKED),
    "KOS3516": ("inventory_changed", EXIT_BLOCKED),
    "KOS3517": ("tool_unavailable", EXIT_BLOCKED),
    "KOS3518": ("orphan_reported", EXIT_PASS),
    "KOS3519": ("branch_checked_out", EXIT_BLOCKED),
    "KOS3520": ("default_or_protected_branch", EXIT_BLOCKED),
    "KOS3521": ("pr_not_merged", EXIT_BLOCKED),
    "KOS3522": ("remote_head_mismatch", EXIT_BLOCKED),
    "KOS3523": ("repo_mismatch", EXIT_BLOCKED),
    "KOS3524": ("branch_rules_present", EXIT_BLOCKED),
    "KOS3525": ("branch_rules_unverifiable", EXIT_UNKNOWN),
    "KOS3526": ("hosting_observation_unavailable", EXIT_UNKNOWN),
    # FIX-2 [S7R] (a): KOS3527 keeps its code and token; its exit mapping is 2 (was 0, the dead UNVERIFIABLE_EXIT0 exception).
    "KOS3527": ("remote_head_unverifiable", EXIT_UNKNOWN),
    # S3 (kos-ledger-check). FIX-2 S3-Q-05 / S5-Q-09: the S3-S6 tables are part of this table body; they are no longer
    # merged in at import time by append sections after the main guard. Codes, tokens and exit codes are unchanged.
    "KOS3111": ("ledger_table_mismatch", EXIT_BLOCKED),
    "KOS3112": ("ledger_column_undeclared", EXIT_BLOCKED),
    "KOS3113": ("ledger_missing", EXIT_BLOCKED),
    "KOS3114": ("ledger_drift", EXIT_BLOCKED),
    "KOS3115": ("resource_unregistered", EXIT_BLOCKED),
    "KOS3116": ("registration_rewritten", EXIT_BLOCKED),
    "KOS3117": ("profile_mode_unsupported", EXIT_UNKNOWN),
    "KOS3118": ("observation_input_invalid", EXIT_UNKNOWN),
    # R5 S1 c3 ledger archive. Not part of S3_CODES: the registry source column for codes outside
    # S3_CODES–S6_CODES stays S2 (tests/test_kos_contract_registry.py).
    "KOS3119": ("archive_digest_mismatch", EXIT_BLOCKED),
    "KOS3120": ("archive_evidence_unreadable", EXIT_BLOCKED),
    "KOS3121": ("archive_res_id_reused", EXIT_BLOCKED),
    "KOS3122": ("archive_not_append_only", EXIT_BLOCKED),
    "KOS3123": ("archive_row_ineligible", EXIT_BLOCKED),
    "KOS3124": ("archive_blocked_by_cleanup_auth", EXIT_BLOCKED),
    # G33-B: info only. A live pr_merge branch row whose pr_ref key is absent on the checked-out branch.
    # Source stays S2 (outside S3_CODES–S6_CODES). Exit 0 so it does not turn a clean consistency run into exit 1.
    "KOS3125": ("pr_ref_awaiting_number", EXIT_PASS),
    # KOS-WORKSPACE-002 W-DOC S1 (w-doc-1 carrier rules). Source column W-DOC in the registry.
    # branch_lingering: a merged carrier PR head still exists 24h after the merge (T2 under w-doc-1).
    # open_pr_head: info only; an unregistered ref under the prefix is the head of exactly one open PR with the same sha.
    "KOS3126": ("branch_lingering", EXIT_BLOCKED),
    "KOS3127": ("open_pr_head", EXIT_PASS),
    # S4 (kos-plan-check)
    "KOS3303": ("pre_approval_action_not_plan_only", EXIT_BLOCKED),
    "KOS3304": ("source_change_exclusion_missing", EXIT_BLOCKED),
    "KOS3305": ("artifact_binding_mismatch", EXIT_UNKNOWN),
    "KOS3306": ("revision_treated_substantive", EXIT_UNKNOWN),
    "KOS3307": ("fast_path_path_out_of_bounds", EXIT_BLOCKED),
    "KOS3308": ("path_outside_allowlist", EXIT_BLOCKED),
    "KOS3309": ("docs_only_paths_unresolved", EXIT_UNKNOWN),
    "KOS3310": ("append_only_violation", EXIT_BLOCKED),
    "KOS3311": ("updated_at_after_commit", EXIT_BLOCKED),
    "KOS3312": ("allowlist_invalid", EXIT_UNKNOWN),
    # B18: authorization_history reachability (S4 addition).
    # KOS3313: a declared history entry cannot be machine-verified (AUTH record missing, or the actual
    # action/status/consumption_state disagrees with the values declared in authorization_history) — exit 2.
    # Fail-closed: an unverifiable entry is never reported as verified, nor as absent-and-fine.
    "KOS3313": ("authorization_history_unverifiable", EXIT_UNKNOWN),
    # S5 (kos-cleanup)
    "KOS3528": ("snapshot_digest_mismatch", EXIT_UNKNOWN),
    "KOS3529": ("snapshot_row_changed", EXIT_UNKNOWN),
    "KOS3530": ("main_or_locked_worktree", EXIT_BLOCKED),
    "KOS3531": ("target_absent", EXIT_BLOCKED),
    "KOS3532": ("future_rows_bound_exceeded", EXIT_BLOCKED),
    "KOS3533": ("authorization_scope_mismatch", EXIT_UNKNOWN),
    # S6 (kos-sim, scripts/kos_lease.py)
    "KOS3204": ("lease_file_invalid", EXIT_UNKNOWN),
    "KOS3205": ("lease_not_owner", EXIT_BLOCKED),
    "KOS3206": ("lease_owner_identity_unavailable", EXIT_UNKNOWN),
    "KOS3207": ("lease_conflict", EXIT_BLOCKED),
    "KOS3208": ("lease_not_reclaimable", EXIT_BLOCKED),
    "KOS3209": ("lease_transfer_unconfirmed", EXIT_BLOCKED),
    "KOS3210": ("lease_expired", EXIT_BLOCKED),
    "KOS3211": ("lease_absent", EXIT_BLOCKED),
    "KOS3212": ("lease_time_abnormal", EXIT_UNKNOWN),
    # B08: the Profile base_devices block is present but unparseable — fail closed, never fall back.
    "KOS3213": ("profile_base_devices_invalid", EXIT_UNKNOWN),
}
TOKEN_TO_CODE: dict[str, str] = {token: code for code, (token, _exit) in CODES.items()}
if len(TOKEN_TO_CODE) != len(CODES):
    raise RuntimeError("a diagnostic token is registered under two codes")


def _step_codes(*codes: str) -> dict[str, tuple[str, int]]:
    return {code: CODES[code] for code in codes}


# The per-step views keep their S3-S6 names (read-only views of CODES; FIX-2 code-table fold).
S3_CODES: dict[str, tuple[str, int]] = _step_codes("KOS3111", "KOS3112", "KOS3113", "KOS3114", "KOS3115", "KOS3116", "KOS3117", "KOS3118")
S4_CODES: dict[str, tuple[str, int]] = _step_codes("KOS3303", "KOS3304", "KOS3305", "KOS3306", "KOS3307", "KOS3308", "KOS3309", "KOS3310", "KOS3311", "KOS3312", "KOS3313")
S5_CODES: dict[str, tuple[str, int]] = _step_codes("KOS3528", "KOS3529", "KOS3530", "KOS3531", "KOS3532", "KOS3533")
S6_CODES: dict[str, tuple[str, int]] = _step_codes("KOS3204", "KOS3205", "KOS3206", "KOS3207", "KOS3208", "KOS3209", "KOS3210", "KOS3211", "KOS3212", "KOS3213")

# Design Rev 3 fixed floor for cleanup_task_resources (18 tokens; D-10 (a)).
CLEANUP_FLOOR: tuple[str, ...] = (
    "dirty_worktree", "ignored_files_in_worktree", "unmerged_or_unarchived_branch", "remote_branch_delete",
    "path_not_in_ledger", "row_outside_snapshot_or_bounds", "evidence_hold_original", "keep_row", "other_task",
    "symlink_or_root_escape", "virtual_or_foreign_mount", "recent_write_24h", "open_files",
    "erase_or_delete_base_device", "operate_non_leased_resource", "force_flags", "merge", "release",
)
# Phase doc section 4.2 fixed floor for delete_task_remote_branch (11 tokens).
DELETE_FLOOR: tuple[str, ...] = (
    "default_or_protected_branch", "pr_not_merged", "remote_head_mismatch", "other_task",
    "row_outside_snapshot_or_bounds", "path_not_in_ledger", "force_flags", "cleanup_task_resources",
    "merge", "tag", "release",
)
# Phase doc section 8.1 R2 phase AUTH exclusions (13 tokens).
PHASE_EXCLUSIONS: tuple[str, ...] = (
    "core_change", "record_schema_v1_change", "validator_default_change", "required_mode_enable", "adopter_change",
    "host_or_environment_action", "real_environment_operation", "cleanup_task_resources", "remote_branch_delete",
    "version_change", "merge", "tag", "release",
)
ACTIONS: tuple[str, ...] = (
    "plan_only", "phase_execution", "cleanup_task_resources", "delete_task_remote_branch",
    "environment_lease_op",
)
EXTENSION_SLOT_ACTIONS: frozenset[str] = frozenset({"cleanup_task_resources", "delete_task_remote_branch"})
# Phase doc section 6.3 trigger vocabulary.
TRIGGERS: tuple[str, ...] = (
    "scope_changed", "authority_revoked", "baseline_changed", "independent_review_findings",
    "architecture_review_findings", "quality_review_findings", "design_digest_changed", "plan_digest_changed",
    "phase_doc_digest_changed", "plan_revision_substantive", "resource_ledger_changed", "environment_lease_lost_or_expired",
)
RULESET_UNAVAILABLE_MESSAGE = "Upgrade to GitHub Pro or make this repository public to enable this feature."

# Namespace -> record types it may appear on, and the schema file.
NAMESPACES: dict[str, dict[str, Any]] = {
    "kos.resource-ledger": {"schema": "kos-resource-ledger-v1.schema.json", "record_types": {"assignment", "authorization"}},
    "kos.environment-reservation": {"schema": "kos-environment-reservation-v1.schema.json", "record_types": {"assignment"}},
    "kos.environment-lease": {"schema": "kos-environment-lease-v1.schema.json", "record_types": {"authorization"}},
    "kos.planning": {"schema": "kos-planning-v1.schema.json", "record_types": {"assignment", "profile"}},
}
SCHEMA_FILES: tuple[str, ...] = (
    "kos-resource-ledger-v1.schema.json", "kos-environment-reservation-v1.schema.json",
    "kos-environment-lease-v1.schema.json", "kos-planning-v1.schema.json",
    "kos-lease-file-v1.schema.json", "kos-workspace-reports-v1.schema.json",
)

SHA40 = re.compile(r"^[0-9a-f]{40}$")
SHA256 = re.compile(r"^[0-9a-f]{64}$")
RECORD_ID = re.compile(r"^[A-Z][A-Z0-9_.-]+$")
DATETIME = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(\.[0-9]+)?(Z|[+-][0-9]{2}:[0-9]{2})$")
RES_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.:-]*$")
# B08: base_devices elements are device/resource ids as the lease side already uses them (--resource-id,
# reservation base_env_id: mixed case, digits, dot/underscore/colon/dash), NOT the environments[].id rule
# (uppercase-only) — an id like "iPhone-15-base" or "golden-17" must stay admittable so the union stays
# "only stricter" (a per-call id is never made invalid by also being named in the Profile).
ADOPTER_KIND = re.compile(r"^[a-z][a-z0-9_-]*\.[a-z][a-z0-9_-]*$")
TOKEN_PATTERN = re.compile(r"^[a-z][a-z0-9_]*$")
REPOSITORY = re.compile(r"^[A-Za-z0-9.-]+/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
PLACEHOLDER = re.compile(r"^\s*(unknown|todo)\s*$", re.IGNORECASE)
MAX_TEXT = 4096

LEDGER_KINDS = frozenset({"worktree", "branch", "derived_data", "env_clone", "capture", "export", "clone", "result_bundle", "cache", "lease"})
LEDGER_STATES = frozenset({"live", "observed_absent", "released", "retained", "transferred", "release-failed"})
TERMINAL_TRIGGERS = frozenset({"assignment_close", "handoff", "phase_exit", "pr_merge"})
EVIDENCE_METHODS = frozenset({"platform_event", "hosting_api", "git_ls_remote", "filesystem_stat", "receipt"})
CREATED_AT_SOURCES = frozenset({"platform_event", "pr_created", "executor_clock"})
ENV_KINDS = frozenset({"simulator", "device", "port"})
ENV_POLICIES = frozenset({"none", "clone-per-task", "designated-exclusive"})
DECISION_STATES = frozenset({"proposed", "recorded", "accepted", "superseded", "rejected"})
AUTH_STATES = frozenset({"active", "consumed", "expired", "superseded", "revoked"})
# KOS-WORKSPACE-002 W-DOC phase doc section 2: ledger-level carrier rule sets ("t1-t5" is the default, the rules before W-DOC).
CARRIER_T1T5 = "t1-t5"
CARRIER_WDOC = "w-doc-1"
CARRIER_RULES = frozenset({CARRIER_T1T5, CARRIER_WDOC})
# --timeliness event kinds (branch_absent: W-DOC phase doc section 5, w-doc-1 T2 input).
TIMELINESS_EVENT_KINDS = frozenset({"deletion", "writeback_merge", "pr_merge", "reconcile", "branch_absent"})


@dataclass(frozen=True)
class Diagnostic:
    code: str
    path: str
    res_id: str | None = None
    message: str = ""

    @property
    def token(self) -> str:
        return CODES[self.code][0]

    @property
    def exit_code(self) -> int:
        return CODES[self.code][1]

    def as_dict(self) -> dict[str, Any]:
        return {"code": self.code, "token": self.token, "path": self.path, "res_id": self.res_id, "message": self.message}


def diag(token: str, path: str, res_id: str | None = None, message: str = "") -> Diagnostic:
    return Diagnostic(TOKEN_TO_CODE[token], path, res_id, message)


def exit_code_for(diagnostics: Iterable[Diagnostic]) -> int:
    codes = [item.exit_code for item in diagnostics]
    if EXIT_UNKNOWN in codes:
        return EXIT_UNKNOWN
    if EXIT_BLOCKED in codes:
        return EXIT_BLOCKED
    return EXIT_PASS


def tool_result(tool: str, mode: str, diagnostics: Iterable[Diagnostic], *, non_authoritative: bool) -> dict[str, Any]:
    items = sorted(diagnostics, key=lambda d: (d.path, d.code, d.res_id or "", d.message))
    return {
        "report_type": "tool_result", "tool": tool, "mode": mode, "exit_code": exit_code_for(items),
        "non_authoritative": non_authoritative, "diagnostics": [item.as_dict() for item in items],
    }


def dumps(value: Any) -> str:
    """Deterministic JSON output (sorted keys)."""
    return json.dumps(value, sort_keys=True, ensure_ascii=False, indent=2)


# --------------------------------------------------------------------------
# Canonical rows digest (phase doc section 3.3, item 1).
# --------------------------------------------------------------------------
def canonical_rows_bytes(rows: list[Mapping[str, Any]]) -> bytes:
    if not isinstance(rows, list) or any(not isinstance(row, Mapping) or not isinstance(row.get("res_id"), str) for row in rows):
        raise ValueError("rows must be a list of objects with string res_id")
    if _contains_float(rows):
        raise ValueError("rows must not contain floating point numbers")
    ordered = sorted(rows, key=lambda row: row["res_id"])
    return json.dumps(ordered, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def rows_digest(rows: list[Mapping[str, Any]]) -> str:
    return hashlib.sha256(canonical_rows_bytes(rows)).hexdigest()


def _contains_float(value: Any) -> bool:
    stack = [value]
    while stack:
        item = stack.pop()
        if isinstance(item, float):
            return True
        if isinstance(item, Mapping):
            stack.extend(item.values())
        elif isinstance(item, list):
            stack.extend(item)
    return False


# --------------------------------------------------------------------------
# JSON Schema subset interpreter (draft 2020-12 keywords used by the kos-* schemas).
# Unknown keywords raise SchemaError so that a schema cannot silently rely on an
# unchecked keyword. "integer" excludes floats and booleans on purpose.
# --------------------------------------------------------------------------
class SchemaError(ValueError):
    pass


_ANNOTATIONS = {"$schema", "$id", "title", "description", "$comment", "$defs"}
_KEYWORDS = _ANNOTATIONS | {
    "$ref", "type", "const", "enum", "required", "properties", "additionalProperties", "items", "minItems", "maxItems",
    "uniqueItems", "minLength", "maxLength", "pattern", "minimum", "maximum", "oneOf", "anyOf", "allOf", "not",
    "if", "then", "else", "maxProperties", "minProperties",
}
_TYPES = {
    "string": lambda v: isinstance(v, str),
    "integer": lambda v: isinstance(v, int) and not isinstance(v, bool),
    "boolean": lambda v: isinstance(v, bool),
    "null": lambda v: v is None,
    "object": lambda v: isinstance(v, dict),
    "array": lambda v: isinstance(v, list),
}


def load_schema(name: str) -> dict[str, Any]:
    if name not in SCHEMA_FILES:
        raise SchemaError(f"unknown schema {name}")
    return json.loads((SCHEMA_DIR / name).read_text(encoding="utf-8"))


def schema_errors(schema: Mapping[str, Any], value: Any, definition: str | None = None) -> list[str]:
    """Return schema violations of ``value`` (empty list = valid)."""
    node: Any = schema if definition is None else _resolve(schema, "#/$defs/" + definition)
    errors: list[str] = []
    _check(schema, node, value, "$", errors)
    return errors


def _resolve(root: Mapping[str, Any], ref: str) -> Any:
    if not ref.startswith("#/"):
        raise SchemaError(f"only local $ref is supported: {ref}")
    node: Any = root
    for part in ref[2:].split("/"):
        if not isinstance(node, Mapping) or part not in node:
            raise SchemaError(f"unresolvable $ref {ref}")
        node = node[part]
    return node


def _equal(a: Any, b: Any) -> bool:
    if isinstance(a, bool) or isinstance(b, bool):
        return type(a) is type(b) and a == b
    return a == b


def _check(root: Mapping[str, Any], node: Any, value: Any, path: str, errors: list[str]) -> None:
    if node is True:
        return
    if node is False:
        errors.append(f"{path}: not allowed")
        return
    if not isinstance(node, Mapping):
        raise SchemaError(f"schema node at {path} is not an object")
    unknown = set(node) - _KEYWORDS
    if unknown:
        raise SchemaError(f"unsupported schema keywords {sorted(unknown)}")
    if "$ref" in node:
        _check(root, _resolve(root, node["$ref"]), value, path, errors)
    if "type" in node:
        types = node["type"] if isinstance(node["type"], list) else [node["type"]]
        if not any(_TYPES[name](value) for name in types):
            errors.append(f"{path}: expected type {types}")
            return
    if "const" in node and not _equal(value, node["const"]):
        errors.append(f"{path}: expected const {node['const']!r}")
    if "enum" in node and not any(_equal(value, item) for item in node["enum"]):
        errors.append(f"{path}: not in enum")
    if isinstance(value, str):
        if "minLength" in node and len(value) < node["minLength"]:
            errors.append(f"{path}: shorter than {node['minLength']}")
        if "maxLength" in node and len(value) > node["maxLength"]:
            errors.append(f"{path}: longer than {node['maxLength']}")
        if "pattern" in node and re.search(node["pattern"], value) is None:
            errors.append(f"{path}: does not match pattern")
    if isinstance(value, int) and not isinstance(value, bool):
        if "minimum" in node and value < node["minimum"]:
            errors.append(f"{path}: below minimum")
        if "maximum" in node and value > node["maximum"]:
            errors.append(f"{path}: above maximum")
    if isinstance(value, dict):
        for key in node.get("required", []):
            if key not in value:
                errors.append(f"{path}: missing {key}")
        if "maxProperties" in node and len(value) > node["maxProperties"]:
            errors.append(f"{path}: too many properties")
        if "minProperties" in node and len(value) < node["minProperties"]:
            errors.append(f"{path}: too few properties")
        properties = node.get("properties", {})
        for key, item in value.items():
            if key in properties:
                _check(root, properties[key], item, f"{path}.{key}", errors)
            elif "additionalProperties" in node:
                _check(root, node["additionalProperties"], item, f"{path}.{key}", errors)
    if isinstance(value, list):
        if "minItems" in node and len(value) < node["minItems"]:
            errors.append(f"{path}: fewer than {node['minItems']} items")
        if "maxItems" in node and len(value) > node["maxItems"]:
            errors.append(f"{path}: more than {node['maxItems']} items")
        if node.get("uniqueItems"):
            keys = [json.dumps(item, sort_keys=True) for item in value]
            if len(set(keys)) != len(keys):
                errors.append(f"{path}: duplicate items")
        if "items" in node:
            for index, item in enumerate(value):
                _check(root, node["items"], item, f"{path}[{index}]", errors)
    for sub in node.get("allOf", []):
        _check(root, sub, value, path, errors)
    if "anyOf" in node and not any(_valid(root, sub, value) for sub in node["anyOf"]):
        errors.append(f"{path}: matches no anyOf branch")
    if "oneOf" in node and sum(1 for sub in node["oneOf"] if _valid(root, sub, value)) != 1:
        errors.append(f"{path}: does not match exactly one oneOf branch")
    if "not" in node and _valid(root, node["not"], value):
        errors.append(f"{path}: matches a forbidden form")
    if "if" in node:
        branch = node.get("then") if _valid(root, node["if"], value) else node.get("else")
        if branch is not None:
            _check(root, branch, value, path, errors)


def _valid(root: Mapping[str, Any], node: Any, value: Any) -> bool:
    errors: list[str] = []
    _check(root, node, value, "$", errors)
    return not errors


def schema_keywords_supported(schema: Mapping[str, Any]) -> None:
    """Raise SchemaError if any schema node uses a keyword the interpreter does not implement."""
    stack: list[Any] = [schema]
    while stack:
        node = stack.pop()
        if isinstance(node, Mapping):
            unknown = set(node) - _KEYWORDS
            if unknown:
                raise SchemaError(f"unsupported schema keywords {sorted(unknown)}")
            for key, child in node.items():
                if key in {"properties", "$defs"} and isinstance(child, Mapping):
                    stack.extend(child.values())
                elif key in {"allOf", "anyOf", "oneOf"} and isinstance(child, list):
                    stack.extend(child)
                elif key in {"items", "additionalProperties", "not", "if", "then", "else"}:
                    stack.append(child)


# --------------------------------------------------------------------------
# Reference evaluators (independent of the schema files; parity is tested).
# Each returns a list of violation strings; empty means valid.
# --------------------------------------------------------------------------
class _Errors(list):
    def add(self, path: str, message: str) -> None:
        self.append(f"{path}: {message}")


def _obj(errors: _Errors, value: Any, path: str, required: Iterable[str], allowed: Iterable[str]) -> bool:
    if not isinstance(value, dict):
        errors.add(path, "must be an object")
        return False
    for key in required:
        if key not in value:
            errors.add(path, f"missing {key}")
    for key in sorted(set(value) - set(allowed)):
        errors.add(path, f"unknown key {key}")
    return True


def _text(errors: _Errors, value: Any, path: str, *, nullable: bool = False) -> None:
    if value is None and nullable:
        return
    if not isinstance(value, str) or not value or len(value) > MAX_TEXT:
        errors.add(path, "must be a non-empty string")
    elif PLACEHOLDER.match(value):
        errors.add(path, "placeholder literal is not allowed; use null with resolution_state")


def _dt(errors: _Errors, value: Any, path: str, *, nullable: bool = False) -> None:
    if value is None and nullable:
        return
    if not isinstance(value, str) or not DATETIME.match(value):
        errors.add(path, "must be an ISO-8601 date-time with offset")


def _pat(errors: _Errors, value: Any, path: str, pattern: re.Pattern[str], *, nullable: bool = False, max_length: int | None = None) -> None:
    if value is None and nullable:
        return
    if not isinstance(value, str) or not pattern.search(value) or (max_length is not None and len(value) > max_length):
        errors.add(path, "invalid format")


def _int(errors: _Errors, value: Any, path: str, minimum: int | None = None, maximum: int | None = None) -> None:
    if not isinstance(value, int) or isinstance(value, bool):
        errors.add(path, "must be an integer")
        return
    if minimum is not None and value < minimum:
        errors.add(path, "below minimum")
    if maximum is not None and value > maximum:
        errors.add(path, "above maximum")


def _array(errors: _Errors, value: Any, path: str, check: Callable[[Any, str], None], *, min_items: int = 0, max_items: int = 1000, unique: bool = False) -> None:
    if not isinstance(value, list):
        errors.add(path, "must be an array")
        return
    if len(value) < min_items:
        errors.add(path, "too few items")
    if len(value) > max_items:
        errors.add(path, "too many items")
    if unique and len({json.dumps(item, sort_keys=True) for item in value}) != len(value):
        errors.add(path, "duplicate items")
    for index, item in enumerate(value):
        check(item, f"{path}[{index}]")


def _enum(errors: _Errors, value: Any, path: str, allowed: Iterable[Any]) -> None:
    if not isinstance(value, str) or value not in allowed:
        errors.add(path, "not an allowed value")


def _version(errors: _Errors, value: Any, path: str) -> None:
    _enum(errors, value, path, {SUPPORTED_VERSION, PROPOSED_VERSION})


def _kind(errors: _Errors, value: Any, path: str, builtin: frozenset[str]) -> None:
    if isinstance(value, str) and value in builtin:
        return
    if isinstance(value, str) and len(value) <= 128 and ADOPTER_KIND.match(value) and not value.startswith("kos."):
        return
    errors.add(path, "unknown kind")


def _release_trigger(errors: _Errors, value: Any, path: str) -> None:
    if isinstance(value, str) and value in TERMINAL_TRIGGERS:
        return
    if isinstance(value, dict) and set(value) == {"date"}:
        _dt(errors, value["date"], path + ".date")
        return
    errors.add(path, "invalid release_trigger")


def _retention(errors: _Errors, value: Any, path: str) -> None:
    if not isinstance(value, dict):
        errors.add(path, "must be an object")
        return
    klass = value.get("class")
    if klass == "ephemeral":
        _obj(errors, value, path, ["class"], ["class"])
    elif klass == "evidence-hold":
        if _obj(errors, value, path, ["class", "owner", "until"], ["class", "owner", "until"]):
            if "owner" in value:
                _text(errors, value["owner"], path + ".owner")
            until = value.get("until")
            if "until" in value and not isinstance(until, dict):
                _dt(errors, until, path + ".until")
            elif isinstance(until, dict) and _obj(errors, until, path + ".until", ["event", "ref"], ["event", "ref"]):
                if "event" in until:
                    _enum(errors, until["event"], path + ".until.event", {"gate_closed", "review_closed", "assignment_closed"})
                if "ref" in until:
                    _text(errors, until["ref"], path + ".until.ref")
    elif klass == "keep":
        if _obj(errors, value, path, ["class", "owner", "reason", "review_by"], ["class", "owner", "reason", "review_by"]):
            for key in ("owner", "reason"):
                if key in value:
                    _text(errors, value[key], f"{path}.{key}")
            if "review_by" in value:
                _dt(errors, value["review_by"], path + ".review_by")
    else:
        errors.add(path, "unknown retention class")


def _release_evidence(errors: _Errors, value: Any, path: str) -> None:
    keys = ["released_by", "observed_at", "method", "evidence_ref"]
    if not _obj(errors, value, path, keys, keys + ["summary", "executor_statement"]):
        return
    for key in ("released_by", "evidence_ref", "summary"):
        if key in value:
            _text(errors, value[key], f"{path}.{key}")
    if "observed_at" in value:
        _dt(errors, value["observed_at"], path + ".observed_at")
    if "method" in value:
        _enum(errors, value["method"], path + ".method", EVIDENCE_METHODS)
    if "executor_statement" in value:
        statement = value["executor_statement"]
        if _obj(errors, statement, path + ".executor_statement", ["command", "stated_by"], ["command", "stated_by", "stated_at"]):
            for key in ("command", "stated_by"):
                if key in statement:
                    _text(errors, statement[key], f"{path}.executor_statement.{key}")
            if "stated_at" in statement:
                _dt(errors, statement["stated_at"], path + ".executor_statement.stated_at")


ROW_REQUIRED = ["res_id", "kind", "host", "locator", "owner_lane", "owner", "created_at", "baseline", "retention", "release_trigger", "state"]
ROW_OPTIONAL = ["created_at_source", "resolution_state", "release_evidence", "evidence_refs", "archive_ref", "receiver", "failure_reason", "pr_ref"]
ROW_NULLABLE = ("host", "owner", "created_at", "baseline")


def evaluate_ledger_row(row: Any, path: str = "$", carrier_rules: str = "t1-t5") -> list[str]:
    """One ledger row. ``carrier_rules`` is the ledger-level rule set: under ``"w-doc-1"`` (KOS-WORKSPACE-002 W-DOC
    phase doc section 3.1) ``pr_ref`` needs only ``merge_authorization_ref``; ``number``, ``head_sha`` and ``merge_commit``
    may be omitted (schema ``row_wdoc`` / ``pr_ref_wdoc``)."""
    errors = _Errors()
    if not _obj(errors, row, path, ROW_REQUIRED, ROW_REQUIRED + ROW_OPTIONAL):
        return errors
    if "res_id" in row:
        _pat(errors, row["res_id"], path + ".res_id", RES_ID, max_length=64)
    if "kind" in row:
        _kind(errors, row["kind"], path + ".kind", LEDGER_KINDS)
    for key in ("host", "owner", "baseline"):
        if key in row:
            _text(errors, row[key], f"{path}.{key}", nullable=True)
    for key in ("locator", "owner_lane"):
        if key in row:
            _text(errors, row[key], f"{path}.{key}")
    if "created_at" in row:
        _dt(errors, row["created_at"], path + ".created_at", nullable=True)
    if "created_at_source" in row:
        _enum(errors, row["created_at_source"], path + ".created_at_source", CREATED_AT_SOURCES)
    if "retention" in row:
        _retention(errors, row["retention"], path + ".retention")
    if "release_trigger" in row:
        _release_trigger(errors, row["release_trigger"], path + ".release_trigger")
    if "state" in row:
        _enum(errors, row["state"], path + ".state", LEDGER_STATES)
    if "resolution_state" in row and row["resolution_state"] != "unresolved":
        errors.add(path + ".resolution_state", "must be unresolved")
    if "release_evidence" in row:
        _release_evidence(errors, row["release_evidence"], path + ".release_evidence")
    if "evidence_refs" in row:
        _array(errors, row["evidence_refs"], path + ".evidence_refs", lambda v, p: _text(errors, v, p), min_items=1, max_items=100)
    for key in ("archive_ref", "failure_reason"):
        if key in row:
            _text(errors, row[key], f"{path}.{key}")
    if "receiver" in row:
        receiver = row["receiver"]
        keys = ["owner", "record_ref", "accepted_at"]
        if _obj(errors, receiver, path + ".receiver", keys, keys):
            for key in ("owner", "record_ref"):
                if key in receiver:
                    _text(errors, receiver[key], f"{path}.receiver.{key}")
            if "accepted_at" in receiver:
                _dt(errors, receiver["accepted_at"], path + ".receiver.accepted_at")
    if "pr_ref" in row:
        pr_ref = row["pr_ref"]
        keys = ["number", "head_sha", "merge_commit", "merge_authorization_ref"]
        required = ["merge_authorization_ref"] if carrier_rules == CARRIER_WDOC else keys
        if _obj(errors, pr_ref, path + ".pr_ref", required, keys):
            if "number" in pr_ref:
                _int(errors, pr_ref["number"], path + ".pr_ref.number", 1)
            for key in ("head_sha", "merge_commit"):
                if key in pr_ref:
                    _pat(errors, pr_ref[key], f"{path}.pr_ref.{key}", SHA40, nullable=True)
            if "merge_authorization_ref" in pr_ref:
                _text(errors, pr_ref["merge_authorization_ref"], path + ".pr_ref.merge_authorization_ref", nullable=True)
    # Conditional requirements by unresolved field, state, retention and kind.
    if any(key in row and row[key] is None for key in ROW_NULLABLE) and "resolution_state" not in row:
        errors.add(path, "null field requires resolution_state unresolved")
    state = row.get("state")
    if state in {"released", "observed_absent"} and "release_evidence" not in row:
        errors.add(path, f"state {state} requires release_evidence")
    if state == "transferred" and "receiver" not in row:
        errors.add(path, "state transferred requires receiver")
    if state == "release-failed" and "failure_reason" not in row:
        errors.add(path, "state release-failed requires failure_reason")
    retention = row.get("retention")
    if isinstance(retention, dict) and retention.get("class") == "evidence-hold" and "evidence_refs" not in row:
        errors.add(path, "evidence-hold requires evidence_refs")
    baseline = row.get("baseline")
    if row.get("kind") in {"worktree", "branch"} and baseline is not None and not (isinstance(baseline, str) and SHA40.match(baseline)):
        errors.add(path + ".baseline", "worktree and branch rows need a full commit SHA")
    return errors


def _future_rows(errors: _Errors, value: Any, path: str) -> None:
    keys = ["kinds", "retention", "task_root_prefix", "max_rows", "max_bytes"]
    if not _obj(errors, value, path, keys, keys):
        return
    if "kinds" in value:
        _array(errors, value["kinds"], path + ".kinds", lambda v, p: _kind(errors, v, p, LEDGER_KINDS), min_items=1, max_items=20, unique=True)
    if "retention" in value and value["retention"] != "ephemeral":
        errors.add(path + ".retention", "must be ephemeral")
    if "task_root_prefix" in value:
        _text(errors, value["task_root_prefix"], path + ".task_root_prefix")
    for key in ("max_rows", "max_bytes"):
        if key in value:
            _int(errors, value[key], f"{path}.{key}", 1)


def _bounded_class(errors: _Errors, value: Any, path: str) -> None:
    keys = ["kind", "release_trigger", "owner", "ref_prefix", "max_rows"]
    if not _obj(errors, value, path, keys, keys):
        return
    if "kind" in value and value["kind"] != "branch":
        errors.add(path + ".kind", "must be branch")
    if "release_trigger" in value and value["release_trigger"] != "pr_merge":
        errors.add(path + ".release_trigger", "must be pr_merge")
    for key in ("owner", "ref_prefix"):
        if key in value:
            _text(errors, value[key], f"{path}.{key}")
    if "max_rows" in value:
        _int(errors, value["max_rows"], path + ".max_rows", 1)


def evaluate_resource_ledger(value: Any, form: str | None = None, path: str = "$") -> list[str]:
    """form: assignment_extension | cleanup_authorization_extension | branch_delete_authorization_extension | None (exactly one)."""
    forms = {
        "assignment_extension": _ledger_assignment,
        "cleanup_authorization_extension": _ledger_cleanup,
        "branch_delete_authorization_extension": _ledger_branch_delete,
    }
    if form is not None:
        return forms[form](value, path)
    matches = [name for name, check in forms.items() if not check(value, path)]
    return [] if len(matches) == 1 else [f"{path}: does not match exactly one kos.resource-ledger form"]


def _ledger_assignment(value: Any, path: str) -> list[str]:
    errors = _Errors()
    allowed = ["version", "rows", "authorization_refs", "archive", "carrier_rules", "carrier_prefix", "carrier_history"]
    if not _obj(errors, value, path, ["version", "rows"], allowed):
        return errors
    if "version" in value:
        _version(errors, value["version"], path + ".version")
    rules = value.get("carrier_rules", CARRIER_T1T5)
    if "carrier_rules" in value:
        _enum(errors, value["carrier_rules"], path + ".carrier_rules", CARRIER_RULES)
    if rules == CARRIER_WDOC:
        # W-DOC phase doc section 2: carrier_prefix is required under w-doc-1, a non-empty string ending in "/"
        if "carrier_prefix" not in value:
            errors.add(path, "missing carrier_prefix (required under carrier_rules w-doc-1)")
        else:
            prefix = value["carrier_prefix"]
            if not isinstance(prefix, str) or len(prefix) < 2 or len(prefix) > 256 or not prefix.endswith("/"):
                errors.add(path + ".carrier_prefix", "must be a non-empty string ending in /")
        if "carrier_history" in value:
            _array(errors, value["carrier_history"], path + ".carrier_history", lambda v, p: _carrier_item(errors, v, p), max_items=1000)
    else:
        for key in ("carrier_prefix", "carrier_history"):
            if key in value:
                errors.add(path + "." + key, "allowed only under carrier_rules w-doc-1")
    row_rules = rules if rules in CARRIER_RULES else CARRIER_T1T5
    if "rows" in value:
        _array(errors, value["rows"], path + ".rows", lambda v, p: errors.extend(evaluate_ledger_row(v, p, row_rules)), max_items=1000)
    if "authorization_refs" in value:
        _array(errors, value["authorization_refs"], path + ".authorization_refs", lambda v, p: _pat(errors, v, p, RECORD_ID, max_length=1024), max_items=100, unique=True)
    if "archive" in value:
        _array(errors, value["archive"], path + ".archive", lambda v, p: _archive_batch(errors, v, p), max_items=1000)
    return errors


CARRIER_ENTRY_KEYS = ["pr", "head_ref", "head_sha", "merge_commit", "merged_at", "head_ref_deleted_at", "deletion_before", "raw_sha256"]
CARRIER_TERMINAL_KEYS = ["pr", "head_ref", "closeout_carrier"]


def carrier_item_is_terminal(value: Any) -> bool:
    """A carrier_history item of the terminal shape (keys exactly pr, head_ref, closeout_carrier)."""
    return isinstance(value, dict) and set(value) == set(CARRIER_TERMINAL_KEYS)


def _carrier_item(errors: _Errors, value: Any, path: str) -> None:
    """One carrier_history item: a full entry (8 keys) or the closeout terminal item (3 keys, closeout_carrier true).
    Shape only (W-DOC phase doc section 4); count, position, lifecycle and PR binding are judged by --closeout."""
    if not isinstance(value, dict):
        errors.add(path, "must be an object")
        return
    if "closeout_carrier" in value:
        if not _obj(errors, value, path, CARRIER_TERMINAL_KEYS, CARRIER_TERMINAL_KEYS):
            return
        if value.get("closeout_carrier") is not True:
            errors.add(path + ".closeout_carrier", "must be true")
        if "pr" in value:
            _int(errors, value["pr"], path + ".pr", 1)
        if "head_ref" in value:
            _text(errors, value["head_ref"], path + ".head_ref")
        return
    if not _obj(errors, value, path, CARRIER_ENTRY_KEYS, CARRIER_ENTRY_KEYS):
        return
    if "pr" in value:
        _int(errors, value["pr"], path + ".pr", 1)
    if "head_ref" in value:
        _text(errors, value["head_ref"], path + ".head_ref")
    for key in ("head_sha", "merge_commit"):
        if key in value:
            _pat(errors, value[key], f"{path}.{key}", SHA40)
    if "merged_at" in value:
        _dt(errors, value["merged_at"], path + ".merged_at")
    if "head_ref_deleted_at" in value:
        _dt(errors, value["head_ref_deleted_at"], path + ".head_ref_deleted_at", nullable=True)
    if "deletion_before" in value and value["deletion_before"] != "unverifiable":
        _pat(errors, value["deletion_before"], path + ".deletion_before", SHA40)
    raw = value.get("raw_sha256", {})
    if "raw_sha256" in value and (not isinstance(raw, dict) or not 1 <= len(raw) <= 20):
        errors.add(path + ".raw_sha256", "must be an object with 1-20 sha256 values")
    elif isinstance(raw, dict):
        for key, digest in raw.items():
            _pat(errors, digest, f"{path}.raw_sha256.{key}", SHA256)


def _archive_batch(errors: _Errors, value: Any, path: str) -> None:
    """One append-only ledger archive pointer. count is not required to equal len(res_ids) here; the recompute reports that."""
    keys = ["seq", "count", "res_ids", "rows_sha256", "evidence_ref", "archived_at"]
    if not _obj(errors, value, path, keys, keys):
        return
    if "seq" in value:
        _int(errors, value["seq"], path + ".seq", 1)
    if "count" in value:
        _int(errors, value["count"], path + ".count", 1)
    if "res_ids" in value:
        _array(errors, value["res_ids"], path + ".res_ids", lambda v, p: _text(errors, v, p), min_items=1, unique=True)
    if "rows_sha256" in value:
        _pat(errors, value["rows_sha256"], path + ".rows_sha256", SHA256)
    if "evidence_ref" in value:
        _text(errors, value["evidence_ref"], path + ".evidence_ref")
    if "archived_at" in value:
        _dt(errors, value["archived_at"], path + ".archived_at")


def _ledger_cleanup(value: Any, path: str) -> list[str]:
    errors = _Errors()
    keys = ["version", "hosts", "snapshot_sha256", "res_ids"]
    if not _obj(errors, value, path, keys, keys + ["future_rows"]):
        return errors
    if "version" in value:
        _version(errors, value["version"], path + ".version")
    if "hosts" in value:
        _array(errors, value["hosts"], path + ".hosts", lambda v, p: _text(errors, v, p), min_items=1, max_items=100, unique=True)
    if "snapshot_sha256" in value:
        _pat(errors, value["snapshot_sha256"], path + ".snapshot_sha256", SHA256)
    if "res_ids" in value:
        _array(errors, value["res_ids"], path + ".res_ids", lambda v, p: _text(errors, v, p), unique=True)
    if "future_rows" in value:
        _future_rows(errors, value["future_rows"], path + ".future_rows")
    return errors


def _ledger_branch_delete(value: Any, path: str) -> list[str]:
    errors = _Errors()
    keys = ["version", "repository", "res_id_whitelist", "merge_authorizations"]
    if not _obj(errors, value, path, keys, keys + ["bounded_class", "snapshot_commit"]):
        return errors
    if "version" in value:
        _version(errors, value["version"], path + ".version")
    if "repository" in value:
        _pat(errors, value["repository"], path + ".repository", REPOSITORY, max_length=512)
    if "res_id_whitelist" in value:
        _array(errors, value["res_id_whitelist"], path + ".res_id_whitelist", lambda v, p: _text(errors, v, p), unique=True)
    if "bounded_class" in value:
        _bounded_class(errors, value["bounded_class"], path + ".bounded_class")
    if "merge_authorizations" in value:
        _array(errors, value["merge_authorizations"], path + ".merge_authorizations", lambda v, p: _text(errors, v, p), min_items=1, max_items=100, unique=True)
    if "snapshot_commit" in value:
        _pat(errors, value["snapshot_commit"], path + ".snapshot_commit", SHA40)
    return errors


def evaluate_environment_reservation(value: Any, path: str = "$") -> list[str]:
    errors = _Errors()
    keys = ["version", "needs", "env_policy", "reservations"]
    if not _obj(errors, value, path, keys, keys + ["resolution_state"]):
        return errors
    if "version" in value:
        _version(errors, value["version"], path + ".version")
    if "needs" in value:
        _array(errors, value["needs"], path + ".needs", lambda v, p: _kind(errors, v, p, ENV_KINDS), max_items=20, unique=True)
    policy = value.get("env_policy")
    if "env_policy" in value and policy is not None:
        _enum(errors, policy, path + ".env_policy", ENV_POLICIES)
    if "resolution_state" in value and value["resolution_state"] != "unresolved":
        errors.add(path + ".resolution_state", "must be unresolved")
    if "env_policy" in value and policy is None and "resolution_state" not in value:
        errors.add(path, "env_policy null requires resolution_state unresolved")

    def reservation(item: Any, item_path: str) -> None:
        keys = ["kind", "allowed_ops", "release_trigger"]
        allowed = keys + ["base_env_id", "resource_id", "resolution_state", "device_type", "runtime", "lease_ref"]
        if not _obj(errors, item, item_path, keys, allowed):
            return
        if "kind" in item:
            _kind(errors, item["kind"], item_path + ".kind", ENV_KINDS)
        for key in ("base_env_id", "device_type", "runtime"):
            if key in item:
                _text(errors, item[key], f"{item_path}.{key}")
        for key in ("resource_id", "lease_ref"):
            if key in item:
                _text(errors, item[key], f"{item_path}.{key}", nullable=True)
        if "resolution_state" in item and item["resolution_state"] != "unresolved":
            errors.add(item_path + ".resolution_state", "must be unresolved")
        if any(key in item and item[key] is None for key in ("resource_id", "lease_ref")) and "resolution_state" not in item:
            errors.add(item_path, "null field requires resolution_state unresolved")
        if "allowed_ops" in item:
            _array(errors, item["allowed_ops"], item_path + ".allowed_ops", lambda v, p: _pat(errors, v, p, TOKEN_PATTERN, max_length=128), min_items=1, max_items=50, unique=True)
        if "release_trigger" in item:
            _release_trigger(errors, item["release_trigger"], item_path + ".release_trigger")
        if policy == "clone-per-task" and "base_env_id" not in item:
            errors.add(item_path, "clone-per-task requires base_env_id")
        if policy == "designated-exclusive" and "resource_id" not in item:
            errors.add(item_path, "designated-exclusive requires resource_id")

    if "reservations" in value:
        _array(errors, value["reservations"], path + ".reservations", reservation, max_items=100)
    return errors


def reservation_readiness(value: Mapping[str, Any], path: str = "$") -> list[Diagnostic]:
    """Cross-field readiness rule (for --ready): non-empty ``needs`` requires a resolved policy other than
    ``none`` and at least one reservation per needed kind."""
    needs = value.get("needs") or []
    if not needs:
        return []
    policy = value.get("env_policy")
    if policy in (None, "none"):
        return [diag("reservation_unresolved", path + ".env_policy", message="needs is non-empty but env_policy is null or none")]
    kinds = {item.get("kind") for item in value.get("reservations") or [] if isinstance(item, Mapping)}
    missing = [kind for kind in needs if kind not in kinds]
    if missing:
        return [diag("reservation_unresolved", path + ".reservations", message=f"no reservation for {missing}")]
    return []


def evaluate_environment_lease(value: Any, path: str = "$") -> list[str]:
    errors = _Errors()
    if not _obj(errors, value, path, ["version", "leases"], ["version", "leases"]):
        return errors
    if "version" in value:
        _version(errors, value["version"], path + ".version")

    def binding(item: Any, item_path: str) -> None:
        keys = ["kind", "resource_id", "lease_id"]
        if _obj(errors, item, item_path, keys, keys):
            if "kind" in item:
                _kind(errors, item["kind"], item_path + ".kind", ENV_KINDS)
            for key in ("resource_id", "lease_id"):
                if key in item:
                    _text(errors, item[key], f"{item_path}.{key}")

    if "leases" in value:
        _array(errors, value["leases"], path + ".leases", binding, min_items=1, max_items=100)
    return errors


def _approved_plan(errors: _Errors, value: Any, path: str) -> None:
    keys = ["revision", "path", "sha256", "git_blob", "decision_ref"]
    if not _obj(errors, value, path, keys, keys + ["historical_commit"]):
        return
    if "revision" in value:
        _int(errors, value["revision"], path + ".revision", 1)
    if "path" in value:
        _text(errors, value["path"], path + ".path")
    if "sha256" in value:
        _pat(errors, value["sha256"], path + ".sha256", SHA256)
    for key in ("git_blob", "historical_commit"):
        if key in value:
            _pat(errors, value[key], f"{path}.{key}", SHA40)
    if "decision_ref" in value:
        _pat(errors, value["decision_ref"], path + ".decision_ref", RECORD_ID, max_length=1024)


PLANNING_KEYS = ["version", "plan_path", "plan_sha256", "plan_git_blob", "plan_ref"]
PLANNING_OPTIONAL = ["plan_revision", "plan_approval_state", "approach_ref", "approach_state", "superseded_refs",
                     "last_approved_plan", "previous_approved_plan", "phase_docs", "authorization_history"]


def evaluate_planning(value: Any, form: str | None = None, path: str = "$") -> list[str]:
    """form: assignment_extension | profile_extension | None (exactly one)."""
    forms = {"assignment_extension": _planning_assignment, "profile_extension": _planning_profile}
    if form is not None:
        return forms[form](value, path)
    matches = [name for name, check in forms.items() if not check(value, path)]
    return [] if len(matches) == 1 else [f"{path}: does not match exactly one kos.planning form"]


def _planning_assignment(value: Any, path: str) -> list[str]:
    errors = _Errors()
    if not _obj(errors, value, path, PLANNING_KEYS, PLANNING_KEYS + PLANNING_OPTIONAL):
        return errors
    if "version" in value:
        _version(errors, value["version"], path + ".version")
    if "plan_path" in value:
        _text(errors, value["plan_path"], path + ".plan_path")
    if "plan_revision" in value:
        _int(errors, value["plan_revision"], path + ".plan_revision", 1)
    if "plan_sha256" in value:
        _pat(errors, value["plan_sha256"], path + ".plan_sha256", SHA256)
    if "plan_git_blob" in value:
        _pat(errors, value["plan_git_blob"], path + ".plan_git_blob", SHA40)
    for key in ("plan_ref", "approach_ref"):
        if key in value:
            _pat(errors, value[key], f"{path}.{key}", RECORD_ID, max_length=1024)
    for key in ("plan_approval_state", "approach_state"):
        if key in value:
            _enum(errors, value[key], f"{path}.{key}", DECISION_STATES)
    if "superseded_refs" in value:
        _array(errors, value["superseded_refs"], path + ".superseded_refs", lambda v, p: _pat(errors, v, p, RECORD_ID, max_length=1024), max_items=100, unique=True)
    for key in ("last_approved_plan", "previous_approved_plan"):
        if key in value:
            _approved_plan(errors, value[key], f"{path}.{key}")

    def phase_doc(item: Any, item_path: str) -> None:
        keys = ["phase", "path", "sha256", "git_blob", "decision_ref"]
        if not _obj(errors, item, item_path, keys, keys + ["revision", "approval_state"]):
            return
        for key in ("phase", "path"):
            if key in item:
                _text(errors, item[key], f"{item_path}.{key}")
        if "revision" in item:
            _int(errors, item["revision"], item_path + ".revision", 1)
        if "sha256" in item:
            _pat(errors, item["sha256"], item_path + ".sha256", SHA256)
        if "git_blob" in item:
            _pat(errors, item["git_blob"], item_path + ".git_blob", SHA40)
        if "decision_ref" in item:
            _pat(errors, item["decision_ref"], item_path + ".decision_ref", RECORD_ID, max_length=1024)
        if "approval_state" in item:
            _enum(errors, item["approval_state"], item_path + ".approval_state", DECISION_STATES)

    def history(item: Any, item_path: str) -> None:
        keys = ["auth_ref", "action", "state"]
        if not _obj(errors, item, item_path, keys, keys + ["replaced_by", "decision_ref"]):
            return
        for key in ("auth_ref", "decision_ref"):
            if key in item:
                _pat(errors, item[key], f"{item_path}.{key}", RECORD_ID, max_length=1024)
        if "replaced_by" in item:
            _pat(errors, item["replaced_by"], item_path + ".replaced_by", RECORD_ID, nullable=True, max_length=1024)
        if "action" in item:
            _pat(errors, item["action"], item_path + ".action", TOKEN_PATTERN, max_length=128)
        if "state" in item:
            _enum(errors, item["state"], item_path + ".state", AUTH_STATES)

    if "phase_docs" in value:
        _array(errors, value["phase_docs"], path + ".phase_docs", phase_doc, max_items=100)
    if "authorization_history" in value:
        _array(errors, value["authorization_history"], path + ".authorization_history", history, max_items=100)
    return errors


def _planning_profile(value: Any, path: str) -> list[str]:
    errors = _Errors()
    if not _obj(errors, value, path, ["version", "docs_only_paths"], ["version", "docs_only_paths"]):
        return errors
    if "version" in value:
        _version(errors, value["version"], path + ".version")

    def doc_path(item: Any, item_path: str) -> None:
        if not isinstance(item, str) or not item or len(item) > 1024:
            errors.add(item_path, "must be a non-empty string")

    if "docs_only_paths" in value:
        _array(errors, value["docs_only_paths"], path + ".docs_only_paths", doc_path, max_items=200, unique=True)
    return errors


def _owner(errors: _Errors, value: Any, path: str) -> None:
    keys = ["task", "lane", "host", "runtime_instance", "pid", "pid_start_time", "boot_id"]
    if not _obj(errors, value, path, keys, keys):
        return
    for key in keys:
        if key not in value:
            continue
        if key == "pid":
            _int(errors, value[key], path + ".pid", 1)
        else:
            _text(errors, value[key], f"{path}.{key}")


LEASE_KEYS = ["version", "lease_id", "kind", "resource_id", "owner", "mode", "acquired_at", "heartbeat_at", "ttl_seconds", "expires_at", "purpose"]


def evaluate_lease_file(value: Any, path: str = "$", *, semantic: bool = True) -> list[str]:
    """Structural checks (parity with kos-lease-file-v1) plus, when ``semantic``, the cross-field rules
    heartbeat_at >= acquired_at and expires_at == heartbeat_at + ttl_seconds."""
    errors = _Errors()
    if not _obj(errors, value, path, LEASE_KEYS, LEASE_KEYS + ["transfer_offer"]):
        return errors
    if "version" in value and value["version"] != SUPPORTED_VERSION:
        errors.add(path + ".version", "lease files carry only version 1.0")
    for key in ("lease_id", "resource_id", "purpose"):
        if key in value:
            _text(errors, value[key], f"{path}.{key}")
    if "kind" in value:
        _kind(errors, value["kind"], path + ".kind", ENV_KINDS)
    if "owner" in value:
        _owner(errors, value["owner"], path + ".owner")
    if "mode" in value:
        _enum(errors, value["mode"], path + ".mode", {"exclusive", "shared-read"})
    for key in ("acquired_at", "heartbeat_at", "expires_at"):
        if key in value:
            _dt(errors, value[key], f"{path}.{key}")
    if "ttl_seconds" in value:
        _int(errors, value["ttl_seconds"], path + ".ttl_seconds", 60, 3600)
    if "transfer_offer" in value:
        offer = value["transfer_offer"]
        keys = ["offered_by", "offered_at", "receiver"]
        if _obj(errors, offer, path + ".transfer_offer", keys, keys):
            if "offered_by" in offer:
                _owner(errors, offer["offered_by"], path + ".transfer_offer.offered_by")
            if "offered_at" in offer:
                _dt(errors, offer["offered_at"], path + ".transfer_offer.offered_at")
            receiver = offer.get("receiver")
            if "receiver" in offer and _obj(errors, receiver, path + ".transfer_offer.receiver", ["task", "lane"], ["task", "lane"]):
                for key in ("task", "lane"):
                    if key in receiver:
                        _text(errors, receiver[key], f"{path}.transfer_offer.receiver.{key}")
    if semantic and not errors:
        acquired, heartbeat, expires = (parse_datetime(value[key]) for key in ("acquired_at", "heartbeat_at", "expires_at"))
        if heartbeat < acquired:
            errors.add(path + ".heartbeat_at", "heartbeat_at precedes acquired_at")
        if expires != heartbeat + timedelta(seconds=value["ttl_seconds"]):
            errors.add(path + ".expires_at", "expires_at must equal heartbeat_at + ttl_seconds")
    return errors


def evaluate_reclaim_record(value: Any, path: str = "$") -> list[str]:
    errors = _Errors()
    keys = ["version", "lease_id", "kind", "resource_id", "original_owner", "reason", "reclaimed_by", "reclaimed_at"]
    if not _obj(errors, value, path, keys, keys):
        return errors
    if "version" in value and value["version"] != SUPPORTED_VERSION:
        errors.add(path + ".version", "must be 1.0")
    for key in ("lease_id", "resource_id", "reason"):
        if key in value:
            _text(errors, value[key], f"{path}.{key}")
    if "kind" in value:
        _kind(errors, value["kind"], path + ".kind", ENV_KINDS)
    for key in ("original_owner", "reclaimed_by"):
        if key in value:
            _owner(errors, value[key], f"{path}.{key}")
    if "reclaimed_at" in value:
        _dt(errors, value["reclaimed_at"], path + ".reclaimed_at")
    return errors


def _scalar_map(errors: _Errors, value: Any, path: str) -> None:
    if not isinstance(value, dict):
        errors.add(path, "must be an object")
        return
    if len(value) > 64:
        errors.add(path, "too many properties")
    for key, item in value.items():
        if not (item is None or isinstance(item, (str, bool, int))) or isinstance(item, float):
            errors.add(f"{path}.{key}", "observed values must be string, integer, boolean or null")


def _token(errors: _Errors, value: Any, path: str, *, nullable: bool = False) -> None:
    _pat(errors, value, path, TOKEN_PATTERN, nullable=nullable, max_length=128)


def _exit(errors: _Errors, value: Any, path: str, allowed: tuple[int, ...]) -> None:
    if not isinstance(value, int) or isinstance(value, bool) or value not in allowed:
        errors.add(path, "invalid exit code")


def evaluate_report(value: Any, path: str = "$") -> list[str]:
    errors = _Errors()
    if not isinstance(value, dict):
        errors.add(path, "must be an object")
        return errors
    checks = {
        "tool_result": _report_tool_result, "reconcile_report": _report_reconcile, "cleanup_receipt": _report_cleanup,
        "branch_delete_receipt": _report_branch_delete, "lease_event": _report_lease_event,
    }
    check = checks.get(value.get("report_type"))
    if check is None:
        errors.add(path + ".report_type", "unknown report_type")
        return errors
    check(errors, value, path)
    return errors


def _report_tool_result(errors: _Errors, value: dict[str, Any], path: str) -> None:
    keys = ["report_type", "tool", "exit_code", "non_authoritative", "diagnostics"]
    if not _obj(errors, value, path, keys, keys + ["mode"]):
        return
    for key in ("tool", "mode"):
        if key in value:
            _text(errors, value[key], f"{path}.{key}")
    if "exit_code" in value:
        _exit(errors, value["exit_code"], path + ".exit_code", (0, 1, 2, 64))
    if "non_authoritative" in value and not isinstance(value["non_authoritative"], bool):
        errors.add(path + ".non_authoritative", "must be boolean")

    def diagnostic(item: Any, item_path: str) -> None:
        keys = ["code", "token", "path"]
        if not _obj(errors, item, item_path, keys, keys + ["res_id", "message"]):
            return
        if "code" in item:
            _pat(errors, item["code"], item_path + ".code", re.compile(r"^KOS3[1-5][0-9]{2}$"))
        if "token" in item:
            _token(errors, item["token"], item_path + ".token")
        if "path" in item and (not isinstance(item["path"], str) or len(item["path"]) > 1024):
            errors.add(item_path + ".path", "must be a string")
        if "res_id" in item:
            _text(errors, item["res_id"], item_path + ".res_id", nullable=True)
        if "message" in item and (not isinstance(item["message"], str) or len(item["message"]) > MAX_TEXT):
            errors.add(item_path + ".message", "must be a string")

    if "diagnostics" in value:
        _array(errors, value["diagnostics"], path + ".diagnostics", diagnostic, max_items=10000)


def _report_reconcile(errors: _Errors, value: dict[str, Any], path: str) -> None:
    keys = ["report_type", "assignment_id", "observed_at", "rows"]
    if not _obj(errors, value, path, keys, keys + ["non_authoritative"]):
        return
    if "assignment_id" in value:
        _pat(errors, value["assignment_id"], path + ".assignment_id", RECORD_ID, max_length=1024)
    if "observed_at" in value:
        _dt(errors, value["observed_at"], path + ".observed_at")
    if "non_authoritative" in value and not isinstance(value["non_authoritative"], bool):
        errors.add(path + ".non_authoritative", "must be boolean")

    def row(item: Any, item_path: str) -> None:
        keys = ["res_id", "recorded_state", "observed", "drift", "observer", "observed_at", "method"]
        if not _obj(errors, item, item_path, keys, keys + ["locator", "suggested_state", "deleted_at", "tokens"]):
            return
        if "res_id" in item:
            _text(errors, item["res_id"], item_path + ".res_id", nullable=True)
        if "locator" in item:
            _text(errors, item["locator"], item_path + ".locator")
        if "recorded_state" in item and item["recorded_state"] is not None:
            _enum(errors, item["recorded_state"], item_path + ".recorded_state", LEDGER_STATES)
        if "observed" in item:
            _enum(errors, item["observed"], item_path + ".observed", {"present", "absent", "unobservable"})
        if "drift" in item:
            _enum(errors, item["drift"], item_path + ".drift", {"none", "absent", "unregistered", "unobservable"})
        if "suggested_state" in item:
            _enum(errors, item["suggested_state"], item_path + ".suggested_state", LEDGER_STATES)
        for key in ("observer", "method"):
            if key in item:
                _text(errors, item[key], f"{item_path}.{key}")
        if "observed_at" in item:
            _dt(errors, item["observed_at"], item_path + ".observed_at")
        if "deleted_at" in item:
            _dt(errors, item["deleted_at"], item_path + ".deleted_at", nullable=True)
        if "tokens" in item:
            _array(errors, item["tokens"], item_path + ".tokens", lambda v, p: _token(errors, v, p), max_items=50, unique=True)
        if item.get("drift") == "unregistered":
            if "locator" not in item:
                errors.add(item_path, "unregistered rows require locator")
            if "recorded_state" in item and item["recorded_state"] is not None:
                errors.add(item_path + ".recorded_state", "unregistered rows have recorded_state null")

    if "rows" in value:
        _array(errors, value["rows"], path + ".rows", row)


def _report_cleanup(errors: _Errors, value: dict[str, Any], path: str) -> None:
    keys = ["report_type", "run_id", "auth_id", "a01_chain", "default_branch_commit", "triggered_by", "snapshot_sha256", "executed_at", "rows", "trigger", "evidence", "scope_hash"]
    if not _obj(errors, value, path, keys, keys):
        return
    for key in ("run_id", "triggered_by"):
        if key in value:
            _text(errors, value[key], f"{path}.{key}")
    if "auth_id" in value:
        _pat(errors, value["auth_id"], path + ".auth_id", RECORD_ID, max_length=1024)
    if "default_branch_commit" in value:
        _pat(errors, value["default_branch_commit"], path + ".default_branch_commit", SHA40)
    if "snapshot_sha256" in value:
        _pat(errors, value["snapshot_sha256"], path + ".snapshot_sha256", SHA256)
    if "executed_at" in value:
        _dt(errors, value["executed_at"], path + ".executed_at")
    if "trigger" in value:
        _enum(errors, value["trigger"], path + ".trigger", TERMINAL_TRIGGERS)
    if "scope_hash" in value:
        _pat(errors, value["scope_hash"], path + ".scope_hash", SHA256)
    if "evidence" in value:
        evidence = value["evidence"]
        evidence_keys = ["path", "sha256"]
        if _obj(errors, evidence, path + ".evidence", evidence_keys, evidence_keys):
            if "path" in evidence:
                _text(errors, evidence["path"], path + ".evidence.path")
            if "sha256" in evidence:
                _pat(errors, evidence["sha256"], path + ".evidence.sha256", SHA256)

    def chain(item: Any, item_path: str) -> None:
        keys = ["record_id", "path", "git_blob"]
        if _obj(errors, item, item_path, keys, keys):
            if "record_id" in item:
                _pat(errors, item["record_id"], item_path + ".record_id", RECORD_ID, max_length=1024)
            if "path" in item:
                _text(errors, item["path"], item_path + ".path")
            if "git_blob" in item:
                _pat(errors, item["git_blob"], item_path + ".git_blob", SHA40, nullable=True)

    def row(item: Any, item_path: str) -> None:
        keys = ["res_id", "action", "result", "token"]
        if _obj(errors, item, item_path, keys, keys + ["identity_check"]):
            if "res_id" in item:
                _text(errors, item["res_id"], item_path + ".res_id")
            if "action" in item:
                _enum(errors, item["action"], item_path + ".action", {"delete", "skip", "report"})
            if "result" in item:
                _enum(errors, item["result"], item_path + ".result", {"released", "release-failed", "skipped", "reported"})
            if "token" in item:
                _token(errors, item["token"], item_path + ".token", nullable=True)
            if "identity_check" in item:
                observed = item["identity_check"]
                observed_path = item_path + ".identity_check"
                if _obj(errors, observed, observed_path, ["check", "result", "identity"], ["check", "result", "identity"]):
                    _enum(errors, observed["check"], observed_path + ".check", {"pre_delete_lstat"})
                    _enum(errors, observed["result"], observed_path + ".result", {"matched"})
                    identity_path = observed_path + ".identity"
                    if _obj(errors, observed["identity"], identity_path, ["st_dev", "st_ino"], ["st_dev", "st_ino"]):
                        _int(errors, observed["identity"]["st_dev"], identity_path + ".st_dev", minimum=0)
                        _int(errors, observed["identity"]["st_ino"], identity_path + ".st_ino", minimum=0)

    if "a01_chain" in value:
        _array(errors, value["a01_chain"], path + ".a01_chain", chain, min_items=1, max_items=20)
    if "rows" in value:
        _array(errors, value["rows"], path + ".rows", row)


def _report_branch_delete(errors: _Errors, value: dict[str, Any], path: str) -> None:
    keys = ["report_type", "res_id", "ref", "repository", "authorization_source", "predicates", "exit_code", "non_authoritative", "executed"]
    optional = ["evaluated_at", "deleted_at", "post_delete", "activity_check"]
    if not _obj(errors, value, path, keys, keys + optional):
        return
    for key in ("res_id", "ref", "repository"):
        if key in value:
            _text(errors, value[key], f"{path}.{key}")
    source = value.get("authorization_source")
    if "authorization_source" in value and _obj(errors, source, path + ".authorization_source", ["kind", "ref"], ["kind", "ref"]):
        if "kind" in source:
            _enum(errors, source["kind"], path + ".authorization_source.kind", {"authorization", "exception"})
        if "ref" in source:
            _text(errors, source["ref"], path + ".authorization_source.ref")
    if "evaluated_at" in value:
        _dt(errors, value["evaluated_at"], path + ".evaluated_at")

    def predicate(item: Any, item_path: str) -> None:
        keys = ["predicate", "result", "token", "observed"]
        if not _obj(errors, item, item_path, keys, keys):
            return
        if "predicate" in item:
            _int(errors, item["predicate"], item_path + ".predicate", 1, 6)
        if "result" in item:
            _enum(errors, item["result"], item_path + ".result", {"pass", "fail", "unknown"})
        if "token" in item:
            _token(errors, item["token"], item_path + ".token", nullable=True)
        if "observed" in item:
            _scalar_map(errors, item["observed"], item_path + ".observed")

    if "predicates" in value:
        _array(errors, value["predicates"], path + ".predicates", predicate, min_items=6, max_items=6)
    if "exit_code" in value:
        _exit(errors, value["exit_code"], path + ".exit_code", (0, 1, 2))
    for key in ("non_authoritative", "executed"):
        if key in value and not isinstance(value[key], bool):
            errors.add(f"{path}.{key}", "must be boolean")
    if "deleted_at" in value:
        _dt(errors, value["deleted_at"], path + ".deleted_at", nullable=True)
    if "post_delete" in value:
        _scalar_map(errors, value["post_delete"], path + ".post_delete")
    check = value.get("activity_check")
    if "activity_check" in value and _obj(errors, check, path + ".activity_check", ["status"], ["status", "activity_id", "before", "timestamp"]):
        if "status" in check:
            _enum(errors, check["status"], path + ".activity_check.status", {"verified", "mismatch", "unverifiable"})
        if "activity_id" in check and check["activity_id"] is not None:
            _int(errors, check["activity_id"], path + ".activity_check.activity_id", 1)
        if "before" in check:
            _pat(errors, check["before"], path + ".activity_check.before", SHA40, nullable=True)
        if "timestamp" in check:
            _dt(errors, check["timestamp"], path + ".activity_check.timestamp", nullable=True)
    if value.get("executed") is True:
        for key in ("deleted_at", "post_delete", "activity_check"):
            if key not in value:
                errors.add(path, f"executed receipt requires {key}")


def _report_lease_event(errors: _Errors, value: dict[str, Any], path: str) -> None:
    keys = ["report_type", "event", "lease_id", "kind", "resource_id", "owner", "at"]
    if not _obj(errors, value, path, keys, keys + ["expires_at", "detail"]):
        return
    if "event" in value:
        _enum(errors, value["event"], path + ".event", {"acquire", "renew", "release", "transfer", "reclaim"})
    for key in ("lease_id", "kind", "resource_id"):
        if key in value:
            _text(errors, value[key], f"{path}.{key}")
    if "owner" in value:
        _owner(errors, value["owner"], path + ".owner")
    for key in ("at", "expires_at"):
        if key in value:
            _dt(errors, value[key], f"{path}.{key}")
    if "detail" in value:
        _scalar_map(errors, value["detail"], path + ".detail")


# Evaluator registry used by the parity tests: (schema file, $defs name or None) -> evaluator.
EVALUATORS: dict[tuple[str, str | None], Callable[[Any], list[str]]] = {
    ("kos-resource-ledger-v1.schema.json", None): lambda v: evaluate_resource_ledger(v),
    ("kos-resource-ledger-v1.schema.json", "assignment_extension"): lambda v: evaluate_resource_ledger(v, "assignment_extension"),
    ("kos-resource-ledger-v1.schema.json", "cleanup_authorization_extension"): lambda v: evaluate_resource_ledger(v, "cleanup_authorization_extension"),
    ("kos-resource-ledger-v1.schema.json", "branch_delete_authorization_extension"): lambda v: evaluate_resource_ledger(v, "branch_delete_authorization_extension"),
    ("kos-resource-ledger-v1.schema.json", "row"): evaluate_ledger_row,
    ("kos-environment-reservation-v1.schema.json", None): evaluate_environment_reservation,
    ("kos-environment-lease-v1.schema.json", None): evaluate_environment_lease,
    ("kos-planning-v1.schema.json", None): lambda v: evaluate_planning(v),
    ("kos-planning-v1.schema.json", "assignment_extension"): lambda v: evaluate_planning(v, "assignment_extension"),
    ("kos-planning-v1.schema.json", "profile_extension"): lambda v: evaluate_planning(v, "profile_extension"),
    ("kos-lease-file-v1.schema.json", None): lambda v: evaluate_lease_file(v, semantic=False),
    ("kos-lease-file-v1.schema.json", "reclaim_record"): evaluate_reclaim_record,
    ("kos-workspace-reports-v1.schema.json", None): evaluate_report,
}


# --------------------------------------------------------------------------
# Extension interpretation (phase doc section 3.3 "version").
# --------------------------------------------------------------------------
# (namespace, record_type) -> form name (None = the schema root, i.e. exactly one form).
_FORMS: dict[tuple[str, str], str | None] = {
    ("kos.resource-ledger", "assignment"): "assignment_extension",
    ("kos.resource-ledger", "authorization"): None,
    ("kos.environment-reservation", "assignment"): None,
    ("kos.environment-lease", "authorization"): None,
    ("kos.planning", "assignment"): "assignment_extension",
    ("kos.planning", "profile"): "profile_extension",
}


@dataclass
class Interpretation:
    diagnostics: list[Diagnostic] = field(default_factory=list)
    non_authoritative: bool = False
    values: dict[str, Any] = field(default_factory=dict)

    @property
    def ok(self) -> bool:
        return exit_code_for(self.diagnostics) == EXIT_PASS


def interpret_extensions(envelope: Mapping[str, Any], path: str = "$", *, accept_proposed: bool = False,
                         record_type: str | None = None) -> Interpretation:
    """Interpret every ``kos.*`` extension on one envelope. Non-``kos.`` namespaces belong to adopters and are ignored."""
    result = Interpretation()
    record_type = record_type or str(envelope.get("record_type", ""))
    extensions = envelope.get("extensions", {})
    if extensions is None:
        extensions = {}
    if not isinstance(extensions, Mapping):
        result.diagnostics.append(diag("extension_schema_invalid", path + ".extensions", message="extensions must be an object"))
        return result
    for namespace in sorted(extensions):
        if not namespace.startswith("kos."):
            continue
        value = extensions[namespace]
        ext_path = f"{path}.extensions[{namespace!r}]"
        spec = NAMESPACES.get(namespace)
        if spec is None or record_type not in spec["record_types"]:
            result.diagnostics.append(diag("extension_namespace_unknown", ext_path, message=f"{namespace} on {record_type or 'unknown'} record"))
            continue
        version = value.get("version") if isinstance(value, Mapping) else None
        if version == PROPOSED_VERSION and accept_proposed:
            result.non_authoritative = True
            result.diagnostics.append(diag("proposed_version_non_authoritative", ext_path + ".version"))
        elif version != SUPPORTED_VERSION:
            result.diagnostics.append(diag("extension_version_unsupported", ext_path + ".version", message=f"version {version!r}"))
            continue
        errors = schema_errors(load_schema(spec["schema"]), value, _FORMS.get((namespace, record_type)))
        if errors:
            result.diagnostics.append(diag("extension_schema_invalid", ext_path, message="; ".join(errors[:5])))
            continue
        result.values[namespace] = value
    return result


# --------------------------------------------------------------------------
# A-01 Authorization resolver (phase doc section 3.3 item 16).
# --------------------------------------------------------------------------
def parse_datetime(value: Any) -> datetime:
    if not isinstance(value, str) or not DATETIME.match(value):
        raise ValueError(f"invalid date-time {value!r}")
    text = value[:-1] + "+00:00" if value.endswith("Z") else value
    parsed = datetime.fromisoformat(text)
    if parsed.tzinfo is None:
        raise ValueError("date-time must carry an offset")
    return parsed


@dataclass
class Resolution:
    auth_id: str
    diagnostics: list[Diagnostic] = field(default_factory=list)
    chain: list[str] = field(default_factory=list)
    non_authoritative: bool = False
    authorization: Mapping[str, Any] | None = None

    @property
    def ok(self) -> bool:
        return exit_code_for(self.diagnostics) == EXIT_PASS

    @property
    def exit_code(self) -> int:
        return exit_code_for(self.diagnostics)


def _index(records: Iterable[Mapping[str, Any]]) -> dict[str, Mapping[str, Any]]:
    index: dict[str, Mapping[str, Any]] = {}
    for record in records:
        if isinstance(record, Mapping) and isinstance(record.get("record_id"), str):
            index.setdefault(record["record_id"], record)
    return index


def resolve_authorization(records: Iterable[Mapping[str, Any]], assignment: Mapping[str, Any], auth_id: str, *,
                          slot: str = "top", as_of: datetime, required_action: str | None = None,
                          accept_proposed: bool = False) -> Resolution:
    """Resolve one AUTH reference held by ``assignment`` in ``slot`` ("top" or "kos.resource-ledger").

    ``issuer_role`` must equal the Assignment's ``responsibilities.product_approver`` verbatim (the rule KOS2437 checks
    for the top slot; phase doc section 7.4 item 6). Every failure is UNKNOWN (exit 2). An extension reference is a
    pointer only; it never creates authority."""
    result = Resolution(auth_id)
    path = f"$.{auth_id}"
    index = _index(records)
    assignment_id = assignment.get("record_id")

    def fail(token: str, message: str = "") -> Resolution:
        result.diagnostics.append(diag(token, path, message=message))
        return result

    assignment_view = interpret_extensions(assignment, "$assignment", accept_proposed=accept_proposed, record_type="assignment")
    result.diagnostics.extend(assignment_view.diagnostics)
    result.non_authoritative |= assignment_view.non_authoritative
    if slot == "top":
        listed = assignment.get("authorization_refs") or []
        expected_action = assignment.get("authorization_action")
    elif slot == "kos.resource-ledger":
        ledger = assignment_view.values.get("kos.resource-ledger")
        if ledger is None:
            return fail("authorization_slot_mismatch", "kos.resource-ledger slot is not interpretable")
        listed = ledger.get("authorization_refs") or []
        expected_action = required_action
        if expected_action not in EXTENSION_SLOT_ACTIONS:
            return fail("authorization_action_mismatch", "extension slot requires cleanup_task_resources or delete_task_remote_branch")
    else:
        raise ValueError(f"unknown slot {slot}")
    if required_action is not None and expected_action != required_action:
        return fail("authorization_action_mismatch", f"slot action {expected_action!r} != required {required_action!r}")
    if auth_id not in listed:
        return fail("authorization_slot_mismatch", f"{auth_id} is not listed in slot {slot}")
    auth = index.get(auth_id)
    if auth is None or auth.get("record_type") != "authorization" or not isinstance(auth.get("authorization"), Mapping):
        return fail("authorization_missing")
    result.authorization = auth
    body = auth["authorization"]
    if auth.get("status") != "active":
        return fail("authorization_not_active", f"status {auth.get('status')!r}")
    consumption = body.get("consumption_state")
    if consumption != "unconsumed" and not (consumption == "not_applicable" and body.get("action") == "plan_only"):
        return fail("authorization_consumption_invalid", f"consumption_state {consumption!r}")
    if body.get("action") != expected_action:
        return fail("authorization_action_mismatch", f"action {body.get('action')!r} != {expected_action!r}")
    if body.get("target") != assignment_id:
        return fail("authorization_target_mismatch", f"target {body.get('target')!r}")
    responsibilities = assignment.get("responsibilities") if isinstance(assignment.get("responsibilities"), Mapping) else {}
    approver = responsibilities.get("product_approver")
    if not isinstance(approver, str) or not approver or body.get("issuer_role") != approver:
        return fail("authorization_issuer_mismatch", f"issuer_role {body.get('issuer_role')!r} != responsibilities.product_approver")
    decision = index.get(body.get("decision_source")) if isinstance(body.get("decision_source"), str) else None
    if decision is None or decision.get("record_type") != "decision" or decision.get("status") != "accepted":
        return fail("decision_source_unresolved", f"decision_source {body.get('decision_source')!r}")
    if not body.get("artifact_bindings"):
        return fail("authorization_bindings_empty")
    expires = body.get("expires_at")
    if expires is None and expected_action in EXTENSION_SLOT_ACTIONS:
        return fail("authorization_expired", "expires_at is required for this action")
    if expires is not None:
        try:
            if as_of >= parse_datetime(expires):
                return fail("authorization_expired", f"expired at {expires}")
        except ValueError:
            return fail("authorization_expired", "expires_at is not a valid date-time")
    seen = {auth_id}
    previous_ref = body.get("supersedes_ref")
    while previous_ref is not None:
        previous = index.get(previous_ref) if isinstance(previous_ref, str) else None
        if previous is None or previous_ref in seen or previous.get("record_type") != "authorization":
            return fail("supersedes_chain_invalid", f"supersedes_ref {previous_ref!r} is missing or cyclic")
        prev_body = previous.get("authorization") or {}
        if prev_body.get("action") != body.get("action") or prev_body.get("target") != body.get("target") or previous.get("status") != "superseded":
            return fail("supersedes_chain_invalid", f"{previous_ref} must be a superseded AUTH with the same action and target")
        seen.add(previous_ref)
        result.chain.append(previous_ref)
        previous_ref = prev_body.get("supersedes_ref")
    auth_view = interpret_extensions(auth, path, accept_proposed=accept_proposed, record_type="authorization")
    result.diagnostics.extend(auth_view.diagnostics)
    result.non_authoritative |= auth_view.non_authoritative
    return result


def check_exclusion_floor(auth: Mapping[str, Any], action: str) -> list[Diagnostic]:
    """Fixed-floor exclusion check; adopters may add tokens, never remove them."""
    floors = {"cleanup_task_resources": (CLEANUP_FLOOR, "cleanup_auth_floor_missing"),
              "delete_task_remote_branch": (DELETE_FLOOR, "delete_auth_floor_missing")}
    if action not in floors:
        raise ValueError(f"no fixed floor for {action}")
    floor, token = floors[action]
    body = auth.get("authorization") if isinstance(auth.get("authorization"), Mapping) else {}
    present = set(body.get("exclusions") or [])
    missing = [item for item in floor if item not in present]
    if missing:
        return [diag(token, f"$.{auth.get('record_id')}.authorization.exclusions", message=f"missing {missing}")]
    return []


# --------------------------------------------------------------------------
# delete_task_remote_branch predicates 1-6 (phase doc section 4.2).
# --------------------------------------------------------------------------
class Observer:
    """Read-only observation interface. Hosting calls return ``(http_status, parsed_json_body)``;
    ``ls_remote`` returns the 40-hex SHA, ``""`` when the ref is absent, or ``None`` when git failed.
    Tests inject a fake; S3 supplies the real gh / git implementation."""

    def remote_url(self, remote: str) -> str | None:
        raise NotImplementedError

    def repository(self, owner: str, repo: str) -> tuple[int, Any]:
        raise NotImplementedError

    def branch(self, owner: str, repo: str, branch: str) -> tuple[int, Any]:
        raise NotImplementedError

    def branch_rules(self, owner: str, repo: str, branch: str) -> tuple[int, Any]:
        raise NotImplementedError

    def pull(self, owner: str, repo: str, number: int) -> tuple[int, Any]:
        raise NotImplementedError

    def ls_remote(self, remote: str, ref: str) -> str | None:
        raise NotImplementedError

    # KOS-WORKSPACE-002 W-DOC section 5: the w-doc-1 carrier queries (read-only GETs, same return shape).
    def pulls_page(self, owner: str, repo: str, base: str, page: int) -> tuple[int, Any]:
        """``pulls?state=all&base=<base>&per_page=100&page=<page>``."""
        raise NotImplementedError

    def pulls_by_head(self, owner: str, repo: str, ref: str) -> tuple[int, Any]:
        """``pulls?head=<owner>:<ref>&state=open``."""
        raise NotImplementedError

    def issue_events(self, owner: str, repo: str, number: int) -> tuple[int, Any]:
        """``issues/<number>/events``."""
        raise NotImplementedError

    def branch_deletions(self, owner: str, repo: str, ref: str) -> tuple[int, Any]:
        """``activity?activity_type=branch_deletion&ref=refs/heads/<ref>``."""
        raise NotImplementedError


def normalize_remote_url(url: str | None) -> str | None:
    """``https://github.com/o/r(.git)``, ``git@github.com:o/r(.git)``, ``ssh://git@github.com/o/r`` -> ``github.com/o/r``."""
    if not isinstance(url, str) or not url.strip():
        return None
    text = url.strip()
    match = re.match(r"^(?:https?|ssh|git)://(?:[^@/]+@)?([^/:]+)(?::[0-9]+)?/(.+)$", text) or re.match(r"^(?:[^@/]+@)?([^/:]+):(.+)$", text)
    if not match:
        return None
    host, rest = match.group(1).lower(), match.group(2).rstrip("/")
    if rest.endswith(".git"):
        rest = rest[:-4]
    parts = rest.split("/")
    if len(parts) != 2 or not all(parts):
        return None
    return f"{host}/{parts[0]}/{parts[1]}"


def _split_locator(locator: Any) -> tuple[str, str] | None:
    if not isinstance(locator, str) or ":" not in locator:
        return None
    remote, ref = locator.split(":", 1)
    if not remote or not ref or ref.startswith("refs/") or "/" in remote:
        return None
    return remote, ref


def _merge_auth_resolves(index: Mapping[str, Mapping[str, Any]], ref: Any, listed: Iterable[str]) -> bool:
    if not isinstance(ref, str) or ref not in set(listed):
        return False
    decision = index.get(ref.split("#", 1)[0])
    return decision is not None and decision.get("record_type") == "decision" and decision.get("status") == "accepted"


def evaluate_branch_delete(records: Iterable[Mapping[str, Any]], assignment: Mapping[str, Any], auth_id: str, res_id: str,
                           observer: Observer, *, as_of: datetime, accept_proposed: bool = False,
                           ref: str | None = None, archived_rows: Iterable[Mapping[str, Any]] | None = None) -> dict[str, Any]:
    """Evaluate predicates 1-6 for one ledger row and return a ``branch_delete_receipt`` (executed: false).

    The evaluator never deletes. Exit code in the receipt: 0 all predicates pass, 1 a blocking token, 2 UNKNOWN."""
    records = list(records)
    index = _index(records)
    diagnostics: list[Diagnostic] = []
    predicates: list[dict[str, Any]] = []

    def record(number: int, found: list[Diagnostic], observed: dict[str, Any]) -> None:
        diagnostics.extend(found)
        blocking = [item for item in found if item.exit_code != EXIT_PASS]
        if not blocking:
            result, token = "pass", None
        else:
            worst = max(blocking, key=lambda item: item.exit_code)
            result, token = ("unknown" if worst.exit_code == EXIT_UNKNOWN else "fail"), worst.token
        predicates.append({"predicate": number, "result": result, "token": token, "observed": observed})

    resolution = resolve_authorization(records, assignment, auth_id, slot="kos.resource-ledger", as_of=as_of,
                                       required_action="delete_task_remote_branch", accept_proposed=accept_proposed)
    auth = index.get(auth_id) or {}
    auth_ext = (auth.get("extensions") or {}).get("kos.resource-ledger") if isinstance(auth.get("extensions"), Mapping) else None
    auth_ext_ok = isinstance(auth_ext, Mapping) and not evaluate_resource_ledger(auth_ext, "branch_delete_authorization_extension") and (
        auth_ext.get("version") == SUPPORTED_VERSION or (accept_proposed and auth_ext.get("version") == PROPOSED_VERSION))
    repository = auth_ext.get("repository") if auth_ext_ok else None
    rows = []
    ledger = ((assignment.get("extensions") or {}).get("kos.resource-ledger") or {}) if isinstance(assignment.get("extensions"), Mapping) else {}
    if isinstance(ledger, Mapping) and isinstance(ledger.get("rows"), list):
        rows = [row for row in ledger["rows"] if isinstance(row, Mapping)]
    row = next((item for item in rows if item.get("res_id") == res_id), None)
    row_path = f"$.rows[{res_id}]"
    split = _split_locator(row.get("locator")) if row else None
    branch = split[1] if split else (ref or "")
    owner_repo = repository.split("/", 1)[1].split("/") if isinstance(repository, str) else None
    unknown_auth = diag("extension_schema_invalid", f"$.{auth_id}.extensions['kos.resource-ledger']", message="AUTH branch-delete extension is not interpretable")

    # Predicate 1: row kind / state / trigger / whitelist or bounded class / owner.
    found: list[Diagnostic] = []
    observed1: dict[str, Any] = {"res_id": res_id}
    if row is None:
        found.append(diag("path_not_in_ledger", row_path, res_id))
    else:
        observed1.update({"kind": row.get("kind"), "state": row.get("state"),
                          "release_trigger": row.get("release_trigger") if isinstance(row.get("release_trigger"), str) else None,
                          "owner": row.get("owner")})
        owner = row.get("owner")
        prefix = f"{assignment.get('record_id')}/"
        if not (isinstance(owner, str) and owner.startswith(prefix)) or not str(row.get("owner_lane", "")).startswith(prefix):
            found.append(diag("other_task", row_path + ".owner", res_id))
        if row.get("kind") != "branch" or row.get("state") != "live" or row.get("release_trigger") != "pr_merge" or split is None:
            found.append(diag("row_outside_snapshot_or_bounds", row_path, res_id, "row must be kind branch, state live, release_trigger pr_merge with a remote:ref locator"))
        elif not auth_ext_ok:
            found.append(unknown_auth)
        else:
            whitelisted = res_id in auth_ext.get("res_id_whitelist", [])
            bounded = auth_ext.get("bounded_class")
            in_class = False
            if isinstance(bounded, Mapping) and not whitelisted:
                # R5 archive: rows already moved out of the ledger still count toward the bounded class (phase doc 3.4 (8)).
                counted = list(rows)
                counted.extend(item for item in (archived_rows or []) if isinstance(item, Mapping))
                members = [item for item in counted if item.get("kind") == "branch" and item.get("res_id") not in auth_ext.get("res_id_whitelist", [])
                           and (_split_locator(item.get("locator")) or ("", ""))[1].startswith(bounded["ref_prefix"])
                           and item.get("owner") == bounded["owner"] and item.get("release_trigger") == "pr_merge"]
                in_class = (branch.startswith(bounded["ref_prefix"]) and owner == bounded["owner"] and len(members) <= bounded["max_rows"])
                observed1["bounded_class_rows"] = len(members)
            observed1["whitelisted"] = whitelisted
            observed1["in_bounded_class"] = in_class
            if not (whitelisted or in_class):
                found.append(diag("row_outside_snapshot_or_bounds", row_path, res_id, "row is neither whitelisted nor inside the bounded class"))
    record(1, found, observed1)

    # Predicate 2: remote URL equals the AUTH repository; ref equals the locator.
    found, observed2 = [], {"locator": row.get("locator") if row else None, "auth_repository": repository}
    if split is None:
        found.append(diag("path_not_in_ledger", row_path + ".locator", res_id, "locator is not remote:ref"))
    elif not auth_ext_ok:
        found.append(unknown_auth)
    else:
        url = observer.remote_url(split[0])
        normalized = normalize_remote_url(url)
        observed2.update({"remote_url": url, "normalized": normalized, "ref": ref if ref is not None else branch})
        if normalized != repository or (ref is not None and ref != branch) or (row.get("host") not in (None, repository.split("/", 1)[0])):
            found.append(diag("repo_mismatch", row_path + ".locator", res_id))
    record(2, found, observed2)

    # Predicate 3: not default, not protected, no ruleset (or the exact plan-unavailable 403).
    found, observed3 = [], {"branch": branch}
    if not owner_repo or not branch:
        found.append(unknown_auth if not owner_repo else diag("path_not_in_ledger", row_path, res_id))
    else:
        status, body = observer.repository(owner_repo[0], owner_repo[1])
        observed3["repository_status"] = status
        if status != 200 or not isinstance(body, Mapping):
            found.append(diag("hosting_observation_unavailable", row_path, res_id, f"repository GET {status}"))
        else:
            observed3["default_branch"] = body.get("default_branch")
            if body.get("default_branch") == branch:
                found.append(diag("default_or_protected_branch", row_path, res_id, "default branch"))
        status, body = observer.branch(owner_repo[0], owner_repo[1], branch)
        observed3["branch_status"] = status
        if status != 200 or not isinstance(body, Mapping):
            found.append(diag("hosting_observation_unavailable", row_path, res_id, f"branch GET {status}"))
        else:
            observed3["protected"] = body.get("protected")
            if body.get("protected") is not False:
                found.append(diag("default_or_protected_branch", row_path, res_id, "protected branch"))
        status, body = observer.branch_rules(owner_repo[0], owner_repo[1], branch)
        observed3["rules_status"] = status
        if status == 200 and body == []:
            observed3["rules"] = "empty"
        elif status == 200 and isinstance(body, list):
            observed3["rules"] = f"{len(body)} rule(s)"
            found.append(diag("branch_rules_present", row_path, res_id))
        elif status == 403 and isinstance(body, Mapping) and body.get("message") == RULESET_UNAVAILABLE_MESSAGE:
            observed3["rules_message"] = body["message"]
        else:
            message = body.get("message") if isinstance(body, Mapping) and isinstance(body.get("message"), str) else None
            observed3["rules_message"] = message
            found.append(diag("branch_rules_unverifiable", row_path, res_id, f"rules GET {status}"))
    record(3, found, observed3)

    # Predicate 4: pr_ref agrees with the hosting API; merge authorization resolves.
    found, observed4 = [], {}
    pr_ref = row.get("pr_ref") if row else None
    if not isinstance(pr_ref, Mapping) or any(pr_ref.get(key) is None for key in ("number", "head_sha", "merge_commit", "merge_authorization_ref")):
        found.append(diag("row_unresolved_field", row_path + ".pr_ref", res_id))
    elif not owner_repo:
        found.append(unknown_auth)
    else:
        observed4.update({"number": pr_ref["number"], "head_sha": pr_ref["head_sha"], "merge_commit": pr_ref["merge_commit"],
                          "merge_authorization_ref": pr_ref["merge_authorization_ref"]})
        status, body = observer.pull(owner_repo[0], owner_repo[1], pr_ref["number"])
        observed4["pull_status"] = status
        if status != 200 or not isinstance(body, Mapping):
            found.append(diag("hosting_observation_unavailable", row_path + ".pr_ref", res_id, f"pull GET {status}"))
        else:
            head = body.get("head") if isinstance(body.get("head"), Mapping) else {}
            observed4.update({"merged": body.get("merged"), "observed_head_sha": head.get("sha"), "observed_merge_commit": body.get("merge_commit_sha")})
            if body.get("merged") is not True or head.get("sha") != pr_ref["head_sha"] or body.get("merge_commit_sha") != pr_ref["merge_commit"]:
                found.append(diag("pr_not_merged", row_path + ".pr_ref", res_id))
        if not _merge_auth_resolves(index, pr_ref["merge_authorization_ref"], auth_ext.get("merge_authorizations", []) if auth_ext_ok else []):
            found.append(diag("merge_authorization_unresolved", row_path + ".pr_ref.merge_authorization_ref", res_id))
    record(4, found, observed4)

    # Predicate 5: ls-remote immediately before deletion equals head_sha.
    found, observed5 = [], {}
    if split is None or not isinstance(pr_ref, Mapping) or pr_ref.get("head_sha") is None:
        found.append(diag("row_unresolved_field", row_path, res_id, "no remote:ref locator or head_sha"))
    else:
        head = observer.ls_remote(split[0], f"refs/heads/{branch}")
        observed5.update({"ref": f"refs/heads/{branch}", "ls_remote": head, "expected": pr_ref["head_sha"]})
        if head is None:
            found.append(diag("hosting_observation_unavailable", row_path, res_id, "git ls-remote failed"))
        elif head != pr_ref["head_sha"]:
            found.append(diag("remote_head_mismatch", row_path, res_id))
    record(5, found, observed5)

    # Predicate 6: A-01 resolution plus the fixed exclusion floor.
    found = list(resolution.diagnostics)
    if resolution.authorization is not None and resolution.ok:
        found.extend(check_exclusion_floor(resolution.authorization, "delete_task_remote_branch"))
    record(6, found, {"auth_id": auth_id, "chain_length": len(resolution.chain)})

    non_authoritative = resolution.non_authoritative or (auth_ext_ok and auth_ext.get("version") == PROPOSED_VERSION)
    return {
        "report_type": "branch_delete_receipt", "res_id": res_id, "ref": f"refs/heads/{branch}" if branch else (ref or res_id),
        "repository": repository or "unresolved", "authorization_source": {"kind": "authorization", "ref": auth_id},
        "evaluated_at": as_of.isoformat(), "predicates": predicates, "exit_code": exit_code_for(diagnostics),
        "non_authoritative": bool(non_authoritative), "executed": False,
    }


def verify_deletion_activity(activities: Any, ref: str, head_sha: str) -> dict[str, Any]:
    """Check the repository activity record of a branch deletion: its ``before`` must equal ``head_sha``."""
    if not isinstance(activities, list):
        return {"status": "unverifiable", "activity_id": None, "before": None, "timestamp": None}
    matches = [item for item in activities if isinstance(item, Mapping) and item.get("activity_type") == "branch_deletion" and item.get("ref") == ref]
    if not matches:
        return {"status": "unverifiable", "activity_id": None, "before": None, "timestamp": None}
    latest = max(matches, key=lambda item: str(item.get("timestamp", "")))
    before = latest.get("before") if isinstance(latest.get("before"), str) and SHA40.match(latest.get("before")) else None
    return {"status": "verified" if before == head_sha else "mismatch", "activity_id": latest.get("id") if isinstance(latest.get("id"), int) else None,
            "before": before, "timestamp": latest.get("timestamp") if isinstance(latest.get("timestamp"), str) and DATETIME.match(latest["timestamp"]) else None}


# --------------------------------------------------------------------------
# Record loading. FIX-2 R2S4-05 / R2F1-08: the kos-record fence is extracted by extract_kos_record below, a public
# line-by-line implementation equivalent to kos_validate.py's extraction (kos_validate.py itself is not changed and
# its private helpers are no longer called by any tool).
# --------------------------------------------------------------------------
DEFAULT_LIMITS = {"max_files": 5000, "max_records": 1000, "max_document_bytes": 1048576, "max_envelope_bytes": 65536, "max_json_depth": 24}


def profile_limits(profile: Mapping[str, Any] | None) -> dict[str, int]:
    """Integer ``record_envelopes.limits`` keys that exist on ``DEFAULT_LIMITS``. ``None`` yields ``{}`` so callers fall back per key.

    A missing Profile is ``{}``, not a copy of the defaults: ``extract_kos_record`` still merges ``DEFAULT_LIMITS``.
    Booleans are rejected (``bool`` is an ``int`` subclass)."""
    if not isinstance(profile, Mapping):
        return {}
    envelopes = profile.get("record_envelopes") if isinstance(profile.get("record_envelopes"), Mapping) else {}
    limits = envelopes.get("limits") if isinstance(envelopes, Mapping) and isinstance(envelopes.get("limits"), Mapping) else {}
    return {key: value for key, value in limits.items() if key in DEFAULT_LIMITS and isinstance(value, int) and not isinstance(value, bool)}


def profile_filesystem(profile: Mapping[str, Any] | None) -> tuple[list[str], list[str]] | None:
    """``filesystem`` block of a Profile as ``(allowed_roots, deny)``.

    ``None`` means the block is absent (no Profile, or no ``filesystem`` key) and callers keep today's behaviour.
    ``()`` means the block is present but unparseable — not an object, a list that is not non-empty absolute paths —
    and callers deny every file-system-touching clean-up. A present block never means allow by default."""
    if not isinstance(profile, Mapping) or "filesystem" not in profile:
        return None
    block = profile.get("filesystem")
    if not isinstance(block, Mapping):
        return ()
    parsed: list[list[str]] = []
    for key in ("allowed_roots", "deny"):
        paths = block.get(key)
        if (not isinstance(paths, list)
                or not all(isinstance(item, str) and item.startswith(os.sep) and os.sep + ".." + os.sep not in item + os.sep
                           and not item.endswith(os.sep + "..") for item in paths)):
            return ()
        parsed.append([os.path.normpath(item) for item in paths])
    return parsed[0], parsed[1]


def profile_base_devices(profile: Mapping[str, Any] | None) -> list[str] | tuple[()] | None:
    """``base_devices`` block of a Profile as a list of device/resource ids (B08).

    ``None`` means the block is absent (no Profile, or no ``base_devices`` key) and callers keep today's
    per-call behaviour — the Profile contributed nothing. ``()`` means the block is present but unparseable —
    not a list, or an entry that is not a string matching the RES_ID resource-id pattern — and callers deny
    base-set resolution (fail closed), never fall back to per-call values. An empty list is valid and means
    the project declares no base devices explicitly; it is a statement, not an absence. Membership is the
    explicit list only: a device not named here is not a base, and a parsed block never means "all devices"."""
    if not isinstance(profile, Mapping) or "base_devices" not in profile:
        return None
    devices = profile.get("base_devices")
    if not isinstance(devices, list) or not all(isinstance(item, str) and RES_ID.match(item) for item in devices):
        return ()
    return devices


def read_profile(project_root: Path) -> tuple[dict[str, Any] | None, list[Diagnostic]]:
    """``<project_root>/.kos/project.json`` for tools that have no ``--profile`` (kos-cleanup).

    Missing file → ``(None, [])``. Unreadable or not a JSON object → ``observation_input_invalid`` and no silent fallback."""
    path = Path(project_root) / ".kos" / "project.json"
    if not path.exists():
        return None, []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, ValueError) as error:
        return None, [diag("observation_input_invalid", str(path), message=f"cannot read JSON input: {error}")]
    if not isinstance(data, dict):
        return None, [diag("observation_input_invalid", str(path), message="profile must be a JSON object")]
    return data, []


KOS_RECORD_OPEN = "```kos-record"
KOS_RECORD_CLOSE = "```"


@dataclass(frozen=True)
class RecordExtraction:
    """Result of ``extract_kos_record``. ``code`` is the kos_validate.py diagnostic code the same input produces
    (KOS2108 / KOS2110 file read, KOS2111 unclosed fence, KOS2112 more than one envelope, KOS2113 envelope too large,
    KOS2114 not JSON, KOS2115 not an object, KOS2116 too deep) or ``None``. ``fences`` counts the closed kos-record
    fences found outside other fences. As in kos_validate.py, KOS2116 keeps the parsed ``envelope``."""

    envelope: dict[str, Any] | None
    code: str | None = None
    message: str = ""
    fences: int = 0
    payload: str | None = None

    @property
    def ok(self) -> bool:
        """Exactly one readable envelope and no diagnostic (fail closed: absent, unclosed, repeated, oversized,
        malformed and too-deep envelopes are all not ``ok``)."""
        return self.code is None and self.envelope is not None


def json_depth(value: Any) -> int:
    """JSON nesting depth without recursion (same definition as kos_validate.py)."""
    maximum = 0
    stack: list[tuple[Any, int]] = [(value, 1)]
    while stack:
        item, depth = stack.pop()
        maximum = max(maximum, depth)
        if isinstance(item, dict):
            stack.extend((child, depth + 1) for child in item.values())
        elif isinstance(item, list):
            stack.extend((child, depth + 1) for child in item)
    return maximum


def kos_record_payloads(lines: list[str]) -> tuple[list[str], bool]:
    """Line-by-line fence scan of kos_validate.py: ``(payloads, unclosed)``. A ```` ```kos-record ```` line opens an
    envelope only outside another fence; a bare ```` ``` ```` line closes it; any other ```` ``` ```` line opens a
    generic fence whose content (including a nested kos-record fence) is ignored."""
    payloads: list[str] = []
    generic_fence = False
    collecting = False
    buffer: list[str] = []
    for line in lines:
        if collecting:
            if line == KOS_RECORD_CLOSE:
                payloads.append("\n".join(buffer))
                buffer = []
                collecting = False
            else:
                buffer.append(line)
            continue
        if generic_fence:
            if line == KOS_RECORD_CLOSE:
                generic_fence = False
            continue
        if line == KOS_RECORD_OPEN:
            collecting = True
            continue
        if line.startswith("```"):
            generic_fence = True
    return payloads, collecting


def extract_kos_record(text: str, *, limits: Mapping[str, int] | None = None) -> RecordExtraction:
    """The kos-record envelope of a Markdown document, with kos_validate.py's codes and messages (see
    ``RecordExtraction``). No fence at all gives ``RecordExtraction(None)`` (``ok`` is False; callers that know the
    document must be a record report it as unreadable)."""
    limits = dict(DEFAULT_LIMITS, **(limits or {}))
    payloads, unclosed = kos_record_payloads(text.splitlines())
    count = len(payloads)
    if unclosed:
        return RecordExtraction(None, "KOS2111", "kos-record fence 未闭合", count)
    if count > 1:
        return RecordExtraction(None, "KOS2112", "同一 owner record 只能有一个 canonical envelope", count)
    if not payloads:
        return RecordExtraction(None)
    payload = payloads[0]
    max_bytes = limits["max_envelope_bytes"]
    if len(payload.encode("utf-8")) > max_bytes:
        return RecordExtraction(None, "KOS2113", f"envelope 超过 {max_bytes} bytes", 1, payload)
    try:
        envelope = json.loads(payload)
    except (json.JSONDecodeError, RecursionError, MemoryError) as error:
        return RecordExtraction(None, "KOS2114", f"envelope JSON 无法解析: {error}", 1, payload)
    if not isinstance(envelope, dict):
        return RecordExtraction(None, "KOS2115", "envelope 根节点必须是 object", 1, payload)
    depth = json_depth(envelope)
    max_depth = limits["max_json_depth"]
    if depth > max_depth:
        return RecordExtraction(envelope, "KOS2116", f"envelope JSON depth {depth} 超过上限 {max_depth}", 1, payload)
    return RecordExtraction(envelope, None, "", 1, payload)


def extract_kos_record_file(path: Path, *, limits: Mapping[str, int] | None = None) -> RecordExtraction:
    """``extract_kos_record`` for a file, with kos_validate.py's size (KOS2108) and read (KOS2110) checks."""
    limits = dict(DEFAULT_LIMITS, **(limits or {}))
    max_document_bytes = limits["max_document_bytes"]
    try:
        if Path(path).stat().st_size > max_document_bytes:
            return RecordExtraction(None, "KOS2108", f"Markdown 超过 {max_document_bytes} bytes")
        with Path(path).open("r", encoding="utf-8") as handle:
            content = handle.read(max_document_bytes + 1)
        if len(content.encode("utf-8")) > max_document_bytes:
            return RecordExtraction(None, "KOS2108", f"Markdown 超过 {max_document_bytes} bytes")
    except (OSError, UnicodeError) as error:
        return RecordExtraction(None, "KOS2110", f"Markdown 无法读取: {error}")
    return extract_kos_record(content, limits=limits)


def load_records(project_root: Path, roots: Iterable[str], *, limits: Mapping[str, int] | None = None) -> tuple[list[dict[str, Any]], list[Diagnostic]]:
    """Return ``(envelopes, diagnostics)`` for every ``*.md`` file under ``roots`` (relative to ``project_root``)."""
    limits = dict(DEFAULT_LIMITS, **(limits or {}))
    project_root = Path(project_root).resolve()
    extracted: list[Diagnostic] = []
    envelopes: list[dict[str, Any]] = []
    diagnostics: list[Diagnostic] = []
    for root in roots:
        base = (project_root / root).resolve()
        try:
            base.relative_to(project_root)
        except ValueError:
            diagnostics.append(diag("record_unreadable", root, message="records root escapes the project root"))
            continue
        if not base.is_dir():
            diagnostics.append(diag("record_unreadable", root, message="records root is not a directory"))
            continue
        for path in sorted(base.rglob("*.md")):
            if path.is_symlink():
                continue
            relative = path.relative_to(project_root).as_posix()
            result = extract_kos_record_file(path, limits=limits)
            if result.code is not None:
                extracted.append(diag("record_unreadable", relative, message=f"{result.code} {result.message}"))
            if result.envelope is not None:
                envelopes.append(result.envelope)
    diagnostics.extend(extracted)
    return envelopes, diagnostics


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if args == ["--version"]:
        print(LIBRARY_VERSION)
        return EXIT_PASS
    print("kos_workspace.py is a library; use kos_ledger_check.py, kos_plan_check.py, kos_cleanup.py or kos_lease.py", file=sys.stderr)
    return EXIT_USAGE


# ==========================================================================
# S3 additions (phase doc section 3.2 S3 row: append constants and functions only;
# every name and signature above is unchanged). Dispositions of the S2 post-merge
# verification findings (R2S2-01, R2S2-02, R2S2-05, S2-Q-03) are implemented here
# as new functions; the S2 functions keep their documented S2 behaviour and are not
# used by the S3 tools (see SUPERSEDED_FOR_TOOLS).
# ==========================================================================
# S3 codes: folded into the CODES table body at the top of this file (FIX-2 S3-Q-05 / S5-Q-09).

# S2-Q-03 / FIX-2 [S7R] (a): no code whose token reports an unverifiable or unavailable observation maps to exit 0.
# KOS3527 remote_head_unverifiable now maps to exit 2 (code and token kept; still emitted by no tool), so the former
# exit-0 exception set is empty. The name is kept for existing importers.
UNVERIFIABLE_EXIT0_EXCEPTIONS: frozenset[str] = frozenset()

# S2 functions that the S3 tools must not call (their S3 replacements are listed).
SUPERSEDED_FOR_TOOLS: dict[str, str] = {
    "evaluate_branch_delete": "evaluate_branch_delete_checked",
    "verify_deletion_activity": "verify_deletion_activity_since",
    "load_records": "load_records_checked",
}


def compact_json(value: Any) -> str:
    """Deterministic one-line JSON used to keep full response bodies inside flat receipt fields."""
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


class RecordingObserver(Observer):
    """Wraps an observer and keeps every hosting response ``(status, body)`` by call name."""

    def __init__(self, inner: Observer) -> None:
        self.inner = inner
        self.calls: dict[str, tuple[int, Any]] = {}

    def remote_url(self, remote: str) -> str | None:
        return self.inner.remote_url(remote)

    def repository(self, owner: str, repo: str) -> tuple[int, Any]:
        self.calls["repository"] = self.inner.repository(owner, repo)
        return self.calls["repository"]

    def branch(self, owner: str, repo: str, branch: str) -> tuple[int, Any]:
        self.calls["branch"] = self.inner.branch(owner, repo, branch)
        return self.calls["branch"]

    def branch_rules(self, owner: str, repo: str, branch: str) -> tuple[int, Any]:
        self.calls["branch_rules"] = self.inner.branch_rules(owner, repo, branch)
        return self.calls["branch_rules"]

    def pull(self, owner: str, repo: str, number: int) -> tuple[int, Any]:
        self.calls["pull"] = self.inner.pull(owner, repo, number)
        return self.calls["pull"]

    def ls_remote(self, remote: str, ref: str) -> str | None:
        return self.inner.ls_remote(remote, ref)


def repository_visibility(body: Any) -> dict[str, Any]:
    """N-1 item 3: the exact plan-unavailable 403 only counts for a private repository owned by a User."""
    if not isinstance(body, Mapping):
        return {"private": None, "owner_type": None, "ok": False}
    owner = body.get("owner") if isinstance(body.get("owner"), Mapping) else {}
    private = body.get("private") if isinstance(body.get("private"), bool) else None
    owner_type = owner.get("type") if isinstance(owner.get("type"), str) else None
    return {"private": private, "owner_type": owner_type, "ok": private is True and owner_type == "User"}


def _receipt_exit(predicates: list[Mapping[str, Any]]) -> int:
    results = {item.get("result") for item in predicates}
    if "unknown" in results:
        return EXIT_UNKNOWN
    if "fail" in results:
        return EXIT_BLOCKED
    return EXIT_PASS


def evaluate_branch_delete_checked(records: Iterable[Mapping[str, Any]], assignment: Mapping[str, Any], auth_id: str, res_id: str,
                                   observer: Observer, *, as_of: datetime, accept_proposed: bool = False,
                                   ref: str | None = None, archived_rows: Iterable[Mapping[str, Any]] | None = None) -> dict[str, Any]:
    """Predicates 1-6 as ``evaluate_branch_delete`` plus N-1 item 3 and N-1 item 5 (R2S2-01).

    * Predicate 3 accepts the exact plan-unavailable 403 only when the same evaluation observed the repository
      as ``private: true`` with ``owner.type: "User"``; otherwise ``branch_rules_unverifiable`` (exit 2).
    * Predicate 3 keeps the status codes and the complete response bodies (``repository_body``, ``branch_body``,
      ``rules_body``; deterministic JSON text) so the receipt carries the full 403 body incl. ``documentation_url``.
    The receipt still validates against ``kos-workspace-reports-v1`` and is never ``executed``."""
    recorder = RecordingObserver(observer)
    receipt = evaluate_branch_delete(records, assignment, auth_id, res_id, recorder, as_of=as_of,
                                     accept_proposed=accept_proposed, ref=ref, archived_rows=archived_rows)
    predicate = receipt["predicates"][2]
    observed = predicate["observed"]
    for name, key in (("repository", "repository_body"), ("branch", "branch_body"), ("branch_rules", "rules_body")):
        if name in recorder.calls:
            observed[key] = compact_json(recorder.calls[name][1])
    if "repository" in recorder.calls:
        visibility = repository_visibility(recorder.calls["repository"][1])
        observed["repository_private"] = visibility["private"]
        observed["repository_owner_type"] = visibility["owner_type"]
        rules_status, rules_body = recorder.calls.get("branch_rules", (None, None))
        exact_403 = rules_status == 403 and isinstance(rules_body, Mapping) and rules_body.get("message") == RULESET_UNAVAILABLE_MESSAGE
        if exact_403 and not visibility["ok"]:
            predicate["result"] = "unknown"
            predicate["token"] = "branch_rules_unverifiable"
            observed["n1_item3"] = "failed: the plan-unavailable 403 counts only for a private repository owned by a User"
        elif exact_403:
            observed["n1_item3"] = "passed"
    receipt["exit_code"] = _receipt_exit(receipt["predicates"])
    return receipt


def receipt_diagnostics(receipt: Mapping[str, Any]) -> list[Diagnostic]:
    """One diagnostic per failing / unknown predicate of a branch_delete_receipt."""
    found = []
    for item in receipt.get("predicates", []):
        if item.get("result") in ("fail", "unknown") and item.get("token") in TOKEN_TO_CODE:
            found.append(diag(item["token"], f"$.predicates[{item['predicate']}]", receipt.get("res_id")))
    return found


def verify_deletion_activity_since(activities: Any, ref: str, head_sha: str, deleted_at: datetime) -> dict[str, Any]:
    """N-2 (R2S2-02 / S2-Q-04): among ``branch_deletion`` records of ``ref`` whose timestamp is not earlier than
    ``deleted_at`` (the moment the delete command started), take the earliest; its ``before`` must equal
    ``head_sha``. No such record -> ``unverifiable`` (the caller retries after at least 5 minutes and reports
    "post-hoc SHA unverifiable"; tools report that with an exit-2 token)."""
    empty = {"status": "unverifiable", "activity_id": None, "before": None, "timestamp": None}
    if not isinstance(activities, list) or deleted_at.tzinfo is None:
        return empty
    matches = []
    for item in activities:
        if not isinstance(item, Mapping) or item.get("activity_type") != "branch_deletion" or item.get("ref") != ref:
            continue
        try:
            moment = parse_datetime(item.get("timestamp"))
        except ValueError:
            continue
        if moment >= deleted_at:
            matches.append((moment, item))
    if not matches:
        return empty
    _moment, earliest = min(matches, key=lambda pair: pair[0])
    before = earliest.get("before") if isinstance(earliest.get("before"), str) and SHA40.match(earliest.get("before")) else None
    return {"status": "verified" if before == head_sha else "mismatch",
            "activity_id": earliest.get("id") if isinstance(earliest.get("id"), int) else None,
            "before": before, "timestamp": earliest.get("timestamp")}


def load_records_checked(project_root: Path, roots: Iterable[str], *, limits: Mapping[str, int] | None = None) -> tuple[list[dict[str, Any]], list[Diagnostic]]:
    """``load_records`` without silent skips (R2S2-05): a symlinked record file or directory is reported as
    ``record_unreadable`` with the validator's code in the message (KOS2107, or KOS2106 when it resolves outside the
    project root), consistent with ``kos_validate.py``. Directories are walked without following symlinks."""
    import os

    limits = dict(DEFAULT_LIMITS, **(limits or {}))
    project_root = Path(project_root).resolve()
    extracted: list[Diagnostic] = []
    envelopes: list[dict[str, Any]] = []
    diagnostics: list[Diagnostic] = []

    def symlink(path: Path) -> None:
        relative = path.relative_to(project_root).as_posix()
        try:
            path.resolve().relative_to(project_root)
            code, text = "KOS2107", "record 文件不得是 symlink"
        except ValueError:
            code, text = "KOS2106", "record symlink/path resolve 越出 project root"
        diagnostics.append(diag("record_unreadable", relative, message=f"{code} {text}"))

    for root in roots:
        given = project_root / root
        if given.is_symlink():
            symlink(given)
            continue
        base = given.resolve()
        try:
            base.relative_to(project_root)
        except ValueError:
            diagnostics.append(diag("record_unreadable", root, message="records root escapes the project root"))
            continue
        if not base.is_dir():
            diagnostics.append(diag("record_unreadable", root, message="records root is not a directory"))
            continue
        files: list[Path] = []
        for current, dirnames, filenames in os.walk(base, followlinks=False):
            here = Path(current)
            for name in sorted(dirnames):
                if (here / name).is_symlink():
                    symlink(here / name)
            dirnames[:] = sorted(name for name in dirnames if not (here / name).is_symlink())
            for name in filenames:
                if name.endswith(".md"):
                    files.append(here / name)
        for path in sorted(files):
            if path.is_symlink():
                symlink(path)
                continue
            if not path.is_file():
                continue
            result = extract_kos_record_file(path, limits=limits)
            if result.code is not None:
                extracted.append(diag("record_unreadable", path.relative_to(project_root).as_posix(),
                                      message=f"{result.code} {result.message}"))
            if result.envelope is not None:
                envelopes.append(result.envelope)
    diagnostics.extend(extracted)
    return envelopes, diagnostics


# ==========================================================================
# S4 additions (phase doc section 3.2 S4 row: kos_workspace.py append-only; every
# name and signature above is unchanged and no S2 / S3 function is modified).
# Codes for kos-plan-check (KOS33xx planning) and small read-only helpers.
# ==========================================================================
# S4 codes: folded into the CODES table body at the top of this file (FIX-2 S3-Q-05 / S5-Q-09).

# Design Rev 3 F-01 "Fast path": authority-bearing paths are never docs-only. Record files are classified by their
# kos-record envelope (Authorization / Decision / Gate records), wherever they live.
AUTHORITY_BEARING_PREFIXES: tuple[str, ...] = ("core/", "ops/", "schemas/", "scripts/", "tests/", "templates/", ".github/")
AUTHORITY_RECORD_TYPES: frozenset[str] = frozenset({"authorization", "decision", "gate"})
# Kept for existing importers only; no tool uses it (FIX-2 R2S4-05: extraction goes through extract_kos_record).
KOS_RECORD_FENCE = re.compile(r"^```kos-record\n(.*?)\n```", re.S | re.M)


def git_blob_sha(data: bytes) -> str:
    """The git blob id of ``data`` (``git hash-object``), computed without running git."""
    import hashlib

    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()


def sha256_hex(data: bytes) -> str:
    import hashlib

    return hashlib.sha256(data).hexdigest()


def path_matches(path: str, pattern: str) -> bool:
    """Allowlist matching: ``dir/`` is a directory prefix; a pattern with ``*``, ``?`` or ``[`` is a glob that never
    crosses ``/``; anything else is an exact repository-relative path."""
    import fnmatch

    if pattern.endswith("/"):
        return path.startswith(pattern)
    if any(char in pattern for char in "*?["):
        return path.count("/") == pattern.count("/") and fnmatch.fnmatchcase(path, pattern)
    return path == pattern


def record_envelope_text(text: str, limits: Mapping[str, int] | None = None) -> Any:
    """The ``kos-record`` envelope of a Markdown document, or ``None`` unless ``extract_kos_record`` finds exactly one
    readable envelope (FIX-2 R2S4-05: an unclosed, repeated, nested-only, malformed or too-deep envelope is ``None``).

    ``limits`` is forwarded. ``None`` keeps ``DEFAULT_LIMITS`` inside ``extract_kos_record``."""
    result = extract_kos_record(text, limits=limits)
    return result.envelope if result.ok else None


def mask_kos_record(text: str) -> str:
    """``text`` with the body of its kos-record fence replaced by ``<envelope>``, found by the same line-by-line scan as
    ``extract_kos_record`` (FIX-2 R2S4-05); unchanged unless exactly one closed kos-record fence exists."""
    lines = text.split("\n")
    if len(kos_record_payloads(lines)[0]) != 1 or kos_record_payloads(lines)[1]:
        return text
    out: list[str] = []
    generic_fence = collecting = False
    for line in lines:
        if collecting:
            if line == KOS_RECORD_CLOSE:
                out.extend(["<envelope>", line])
                collecting = False
            continue
        if generic_fence:
            generic_fence = line != KOS_RECORD_CLOSE
        elif line == KOS_RECORD_OPEN:
            collecting = True
        elif line.startswith("```"):
            generic_fence = True
        out.append(line)
    return "\n".join(out)


def markdown_sections(text: str) -> list[tuple[str, str]]:
    """Split a record document into ``(heading, body)`` pairs at ``## `` headings. The ``kos-record`` fence body is
    replaced by a fixed marker (the envelope is compared field by field elsewhere); the text before the first
    heading is returned under the heading ``""``."""
    stripped = mask_kos_record(text)
    sections: list[tuple[str, str]] = []
    heading, lines = "", []
    in_fence = False
    for line in stripped.split("\n"):
        if line.startswith("```") or line.startswith("~~~"):
            in_fence = not in_fence
        if not in_fence and line.startswith("## "):
            sections.append((heading, "\n".join(lines)))
            heading, lines = line.rstrip(), []
            continue
        lines.append(line)
    sections.append((heading, "\n".join(lines)))
    return sections


def changed_lines(before: str, after: str) -> list[str]:
    """Lines removed from ``before`` or added in ``after`` (line-level diff)."""
    import difflib

    a, b = before.split("\n"), after.split("\n")
    changed: list[str] = []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(a=a, b=b, autojunk=False).get_opcodes():
        if tag != "equal":
            changed.extend(a[i1:i2])
            changed.extend(b[j1:j2])
    return changed


# ==========================================================================
# S5 additions (phase doc section 3.2 S5 row: kos_workspace.py append-only; every
# name and signature above is unchanged and no S2 / S3 / S4 function is modified).
# Codes for kos-cleanup (KOS35xx cleanup guards) and the fixed guard constants.
# ==========================================================================
# S5 codes: folded into the CODES table body at the top of this file (FIX-2 S3-Q-05 / S5-Q-09).

# Phase doc section 4.1: file-system type allowlist (initial values; a Profile may only remove types) and the
# force-type arguments no kos-cleanup command builder may emit (V-L01-12).
CLEANUP_FSTYPE_ALLOWLIST: frozenset[str] = frozenset({"ext4", "xfs", "btrfs", "apfs", "hfs"})
FORCE_ARGUMENTS: frozenset[str] = frozenset({"--force", "-f", "-D", "-rf", "-fr", "-Rf", "-fR", "--force-with-lease",
                                             "--force-if-includes", "-ff"})
# Row kinds kos-cleanup removes as a directory tree (or a single file) after the path guards (section 4.1).
CLEANUP_PATH_KINDS: frozenset[str] = frozenset({"derived_data", "cache", "capture", "export", "result_bundle", "clone"})
# Closeout exemption from the 24h guard (section 4.1): ephemeral, kind in this set, and no evidence_refs.
CLOSEOUT_EXEMPT_KINDS: frozenset[str] = frozenset({"derived_data", "cache"})


# ==========================================================================
# S6 additions (phase doc section 3.2 S6 row: kos_workspace.py append-only; every
# name and signature above is unchanged and no S2 / S3 / S4 / S5 function is modified).
# Codes for kos-sim (scripts/kos_lease.py; KOS32xx reservation / lease) and the L-02 constants.
# ==========================================================================
# S6 codes: folded into the CODES table body at the top of this file (FIX-2 S3-Q-05 / S5-Q-09).

# Phase doc section 4.1 "TTL / heartbeat": ttl_seconds in [60, 3600], default 900; heartbeat interval <= ttl_seconds / 3.
LEASE_TTL_MIN = 60
LEASE_TTL_MAX = 3600
LEASE_TTL_DEFAULT = 900
LEASE_HEARTBEAT_DIVISOR = 3
LEASE_MODES: frozenset[str] = frozenset({"exclusive", "shared-read"})
LEASE_EVENTS: tuple[str, ...] = ("acquire", "renew", "release", "transfer", "reclaim")


if __name__ == "__main__":
    sys.exit(main())
