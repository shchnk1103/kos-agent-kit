#!/usr/bin/env python3
"""Read-only KOS 2.2 record validator.

The validator deliberately uses only the Python standard library. JSON Schema
files document the portable contract; this executable enforces the supported
subset and cross-record relationships. It never edits project state or makes a
Product, Architecture, Quality, Gate, merge, or release decision.
"""

from __future__ import annotations

import argparse
import fnmatch
import json
import re
import sys
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Iterable


SUPPORTED_SCHEMA_MAJOR = 1
SUPPORTED_SCHEMA_MINOR = 0
PROFILE_MAX_BYTES = 1024 * 1024
PROFILE_KEYS = {
    "version",
    "project",
    "record_envelopes",
    "claims",
    "environments",
    "base_devices",
    "gate_policies",
    "legacy_exemptions",
    "filesystem",
    "extensions",
}
ENVELOPE_KEYS = {
    "schema_version",
    "record_id",
    "record_type",
    "title",
    "lifecycle",
    "status",
    "current_phase",
    "updated_at",
    "revalidation_triggers",
    "parent_refs",
    "authorization_refs",
    "authorization_action",
    "responsibilities",
    "gate",
    "evidence",
    "authorization",
    "review",
    "decision",
    "decision_source",
    "extensions",
}
RECORD_TYPES = {
    "program",
    "intake",
    "assignment",
    "decision",
    "gate",
    "evidence",
    "review",
    "tech_debt",
    "authorization",
}
ASSIGNMENT_LIFECYCLES = {
    "assignment_required",
    "assignment_pending",
    "assigned",
    "acknowledged",
    "ready",
    "active",
    "completed",
    "reviewed",
    "closed",
    "blocked",
    "reassigned",
}
STATUS_BY_TYPE = {
    "program": {"planned", "active", "blocked", "completed", "closed"},
    "intake": {"open", "triaged", "decomposed", "closed"},
    "decision": {"proposed", "recorded", "accepted", "superseded", "rejected"},
    "gate": {"open", "blocked", "passed", "accepted_risk", "closed"},
    "evidence": {"current", "expired", "superseded", "invalidated"},
    "review": {"draft", "pass", "pass_with_conditions", "fail"},
    "tech_debt": {"open", "mitigated", "resolved", "accepted"},
    "authorization": {"active", "consumed", "expired", "superseded", "revoked"},
}
RESPONSIBILITIES = {
    "domain_owner",
    "executor",
    "environment_executor",
    "human_dependency",
    "architecture_reviewer",
    "quality_reviewer",
    "product_approver",
}
GATE_CLASSES = {
    "code",
    "architecture",
    "quality",
    "environment",
    "human_operated",
    "external_service",
    "product",
    "release",
}
GATE_KEYS = {
    "class", "owner", "evidence_reviewer", "close_authority",
    "risk_acceptance_authority", "required_evidence_refs",
    "required_environment_ids", "required_artifact_bindings",
    "required_claim_ids", "frozen_inputs", "closure_decision_ref",
    "risk_decision_ref", "risk_expires_at", "profile_risk_policy_ref",
    "substitution",
}
EVIDENCE_KEYS = {
    "provenance", "environment_id", "assignment_ref", "operator_ref",
    "reviewer_ref", "coverage", "observed_at", "valid_until",
    "artifact_bindings", "permits_claim_ids", "prohibits_claim_ids",
}
AUTHORIZATION_KEYS = {
    "action", "target", "artifact_bindings", "scope", "exclusions",
    "issuer_role", "decision_source", "issued_at", "expires_at",
    "supersedes_ref", "consumption_state",
}
REVIEW_KEYS = {
    "assignment_ref", "reviewer_ref", "risk_acceptance_authority",
    "frozen_inputs", "conclusion", "findings",
}
FINDING_KEYS = {
    "id", "severity", "owner", "disposition", "evidence_ref",
    "fix_commit", "rereview_ref", "rereview_status", "risk_decision_ref",
}
DECISION_KEYS = {"authority_role", "decision_source", "scope", "outcome", "expires_at"}
PROVENANCE = {"executor_recorded", "quality_reverified", "device_attested"}
COVERAGE = {"focused", "suite", "matrix", "exploratory"}
RECORD_ID = re.compile(r"^[A-Z][A-Z0-9_.-]+$")
TABLE_ROW = re.compile(r"^\|\s*(.*?)\s*\|\s*(.*?)\s*\|\s*$")


@dataclass(frozen=True)
class Diagnostic:
    code: str
    path: str
    message: str
    severity: str = "error"


@dataclass
class Record:
    path: Path
    relative_path: str
    envelope: dict[str, Any]
    mirrors: dict[str, str]

    @property
    def record_id(self) -> str:
        return str(self.envelope.get("record_id", ""))

    @property
    def record_type(self) -> str:
        return str(self.envelope.get("record_type", ""))


class Validator:
    def __init__(self, project_root: Path, as_of: datetime):
        self.root = project_root.resolve()
        self.as_of = as_of
        self.profile: dict[str, Any] = {}
        self.mode = "required"
        self.diagnostics: list[Diagnostic] = []
        self.records: list[Record] = []
        self.by_id: dict[str, Record] = {}
        self.claim_ids: set[str] = set()
        self.environment_ids: set[str] = set()
        self.gate_policies: dict[str, dict[str, Any]] = {}

    def add(self, code: str, path: str, message: str, *, structural: bool = False) -> None:
        severity = "error"
        if self.mode == "advisory" and not structural:
            severity = "warning"
        self.diagnostics.append(Diagnostic(code, path, message, severity))

    def validate(self) -> list[Diagnostic]:
        self._load_profile()
        if any(item.severity == "error" for item in self.diagnostics):
            return self._sorted()
        if self.mode == "off":
            return self._sorted()
        self._scan_records()
        self._index_records()
        self._validate_records()
        self._validate_relationships()
        return self._sorted()

    def _sorted(self) -> list[Diagnostic]:
        return sorted(self.diagnostics, key=lambda item: (item.path, item.code, item.message))

    def _load_profile(self) -> None:
        profile_path = self.root / ".kos" / "project.json"
        if not profile_path.is_file():
            self.add("KOS2001", ".kos/project.json", "v2 Profile 不存在", structural=True)
            return
        if profile_path.is_symlink():
            self.add("KOS2002", ".kos/project.json", "v2 Profile 不得是 symlink", structural=True)
            return
        try:
            profile_path.resolve().relative_to(self.root)
        except ValueError:
            self.add("KOS2002", ".kos/project.json", "v2 Profile resolve 越出 project root", structural=True)
            return
        try:
            if profile_path.stat().st_size > PROFILE_MAX_BYTES:
                self.add("KOS2002", ".kos/project.json", f"v2 Profile 超过 {PROFILE_MAX_BYTES} bytes", structural=True)
                return
            with profile_path.open("r", encoding="utf-8") as handle:
                content = handle.read(PROFILE_MAX_BYTES + 1)
            if len(content.encode("utf-8")) > PROFILE_MAX_BYTES:
                self.add("KOS2002", ".kos/project.json", f"v2 Profile 超过 {PROFILE_MAX_BYTES} bytes", structural=True)
                return
            self.profile = json.loads(content)
        except (OSError, UnicodeError, json.JSONDecodeError, RecursionError, MemoryError) as error:
            self.add("KOS2002", ".kos/project.json", f"v2 Profile 无法解析: {error}", structural=True)
            return
        if not isinstance(self.profile, dict):
            self.add("KOS2003", ".kos/project.json", "Profile 根节点必须是 object", structural=True)
            return
        raw_config = self.profile.get("record_envelopes")
        self.mode = str(raw_config.get("mode", "required")) if isinstance(raw_config, dict) else "required"
        self._reject_unknown_keys(self.profile, PROFILE_KEYS, ".kos/project.json", "KOS2004", structural=True)
        if self.profile.get("version") != 2:
            self.add("KOS2005", ".kos/project.json", "version 必须为 2", structural=True)
        self._validate_project_profile()
        if self._contains_unknown(self.profile):
            self.add("KOS2006", ".kos/project.json", "Profile 配置不得含 TODO 或 UNKNOWN")

    def _validate_project_profile(self) -> None:
        path = ".kos/project.json"
        project = self.profile.get("project")
        project_keys = {"name", "repository"}
        if not self._required_object(project, project_keys, path, "KOS2010"):
            return
        self._reject_unknown_keys(project, project_keys, path, "KOS2010")
        for key in project_keys:
            if not isinstance(project.get(key), str) or not project[key].strip():
                self.add("KOS2010", path, f"project.{key} 必须为非空 string")
        config = self.profile.get("record_envelopes")
        required_config = {
            "mode",
            "supported_schema",
            "record_roots",
            "include",
            "exclude",
            "legacy_yaml_policy",
            "intra_record_mirrors",
            "cross_document_mirrors",
            "limits",
        }
        if not self._required_object(config, required_config, path, "KOS2011"):
            return
        self._reject_unknown_keys(config, required_config, path, "KOS2012", structural=True)
        if self.mode not in {"off", "advisory", "required"}:
            self.add("KOS2013", path, f"未知 record_envelopes.mode: {self.mode}", structural=True)
        if config.get("legacy_yaml_policy") not in {"absent", "ignored"}:
            self.add("KOS2014", path, "legacy_yaml_policy 必须为 absent 或 ignored", structural=True)
        legacy_exists = (self.root / ".kos" / "project.yaml").exists()
        policy = config.get("legacy_yaml_policy")
        if policy == "absent" and legacy_exists:
            self.add("KOS2015", path, "policy=absent 时不得同时存在 project.yaml", structural=True)
        if config.get("intra_record_mirrors") != "required":
            self.add("KOS2016", path, "同记录 mirror 必须为 required", structural=True)
        if config.get("cross_document_mirrors") not in {"off", "advisory"}:
            self.add("KOS2017", path, "跨文档 mirror 只能为 off 或 advisory", structural=True)
        schema = config.get("supported_schema")
        if not self._required_object(schema, {"major", "minor"}, path, "KOS2018"):
            return
        self._reject_unknown_keys(schema, {"major", "minor"}, path, "KOS2018", structural=True)
        major = schema.get("major")
        minor = schema.get("minor")
        if (
            isinstance(major, bool)
            or major != SUPPORTED_SCHEMA_MAJOR
            or isinstance(minor, bool)
            or not isinstance(minor, int)
            or minor > SUPPORTED_SCHEMA_MINOR
        ):
            self.add(
                "KOS2019",
                path,
                f"不支持 schema {major}.{minor}; validator 支持 {SUPPORTED_SCHEMA_MAJOR}.{SUPPORTED_SCHEMA_MINOR}",
                structural=True,
            )
        for key in ("record_roots", "include", "exclude"):
            if not isinstance(config.get(key), list) or not all(isinstance(value, str) for value in config[key]):
                self.add("KOS2020", path, f"{key} 必须为 string array", structural=True)
        if not config.get("record_roots"):
            self.add("KOS2021", path, "record_roots 不得为空", structural=True)
        limits = config.get("limits")
        limit_keys = {"max_files", "max_records", "max_document_bytes", "max_envelope_bytes", "max_json_depth"}
        if not self._required_object(limits, limit_keys, path, "KOS2022"):
            return
        self._reject_unknown_keys(limits, limit_keys, path, "KOS2022", structural=True)
        limit_ranges = {
            "max_files": (1, 100000),
            "max_records": (1, 10000),
            "max_document_bytes": (1024, 10485760),
            "max_envelope_bytes": (256, 1048576),
            "max_json_depth": (2, 64),
        }
        for key, (minimum, maximum) in limit_ranges.items():
            value = limits.get(key)
            if isinstance(value, bool) or not isinstance(value, int) or not minimum <= value <= maximum:
                self.add("KOS2023", path, f"{key} 必须位于 {minimum}...{maximum}", structural=True)
        max_profile_depth = limits.get("max_json_depth")
        if isinstance(max_profile_depth, int) and not isinstance(max_profile_depth, bool):
            profile_depth = self._json_depth(self.profile)
            if profile_depth > max_profile_depth:
                self.add("KOS2024", path, f"Profile JSON depth {profile_depth} 超过上限 {max_profile_depth}", structural=True)
        self.claim_ids = self._validate_registry("claims", {"id", "description", "owner"}, "KOS2030")
        self.environment_ids = self._validate_registry("environments", {"id", "class", "description"}, "KOS2040")
        for environment in self.profile.get("environments", []):
            if isinstance(environment, dict) and environment.get("class") not in {
                "local", "ci", "simulator", "physical_device", "human_operated", "external_service"
            }:
                self.add("KOS2041", path, f"未知 environment class: {environment.get('class')}")
        policy_ids = self._validate_registry(
            "gate_policies",
            {"id", "class", "owner", "risk_acceptance", "substitution"},
            "KOS2042",
        )
        for policy in self.profile.get("gate_policies", []):
            if not isinstance(policy, dict) or policy.get("id") not in policy_ids:
                continue
            if policy.get("class") not in GATE_CLASSES:
                self.add("KOS2043", path, f"未知 Gate policy class: {policy.get('class')}")
            if policy.get("risk_acceptance") not in {"forbidden", "explicit"}:
                self.add("KOS2044", path, f"无效 risk_acceptance: {policy.get('risk_acceptance')}")
            if policy.get("substitution") not in {"none", "explicit"}:
                self.add("KOS2045", path, f"无效 substitution: {policy.get('substitution')}")
            self.gate_policies[str(policy["id"])] = policy
        exemptions = self.profile.get("legacy_exemptions")
        if not isinstance(exemptions, list):
            self.add("KOS2050", path, "legacy_exemptions 必须为 array", structural=True)
        else:
            for index, exemption in enumerate(exemptions):
                item_path = f"{path}#legacy_exemptions[{index}]"
                if not self._required_object(exemption, {"path", "owner", "reason", "expires_at"}, item_path, "KOS2051"):
                    continue
                self._reject_unknown_keys(exemption, {"path", "owner", "reason", "expires_at"}, item_path, "KOS2051")
                for field in ("path", "owner", "reason"):
                    if not self._is_nonempty_string(exemption.get(field)):
                        self.add("KOS2051", item_path, f"{field} 必须为非空 string")
                expires = self._parse_time(exemption.get("expires_at"), item_path, "KOS2052")
                if expires and expires <= self.as_of:
                    self.add("KOS2053", item_path, "legacy exemption 已过期")

    def _validate_registry(self, key: str, required: set[str], code: str) -> set[str]:
        values = self.profile.get(key)
        result: set[str] = set()
        if not isinstance(values, list):
            self.add(code, ".kos/project.json", f"{key} 必须为 array", structural=True)
            return result
        for index, value in enumerate(values):
            item_path = f".kos/project.json#{key}[{index}]"
            if not self._required_object(value, required, item_path, code):
                continue
            self._reject_unknown_keys(value, required, item_path, code)
            for field in required:
                if not isinstance(value.get(field), str) or not value[field].strip():
                    self.add(code, item_path, f"{field} 必须为非空 string")
            identity = value.get("id")
            if not isinstance(identity, str) or not RECORD_ID.fullmatch(identity):
                self.add(code, item_path, "id 格式无效")
            elif identity in result:
                self.add(code, item_path, f"重复 ID: {identity}")
            else:
                result.add(identity)
        return result

    def _scan_records(self) -> None:
        config = self.profile["record_envelopes"]
        roots = config["record_roots"]
        include = config["include"] or ["**/*.md"]
        exclude = config["exclude"]
        exemptions = [item.get("path", "") for item in self.profile.get("legacy_exemptions", []) if isinstance(item, dict)]
        max_records = config["limits"]["max_records"]
        max_files = config["limits"]["max_files"]
        candidates: set[Path] = set()
        scanned_files = 0
        limit_reached = False
        for root_value in roots:
            if limit_reached:
                break
            root = self._safe_project_path(root_value, ".kos/project.json", "KOS2101")
            if root is None or not root.exists():
                self.add("KOS2102", str(root_value), "record root 不存在")
                continue
            for path in root.rglob("*"):
                scanned_files += 1
                if scanned_files > max_files:
                    self.add("KOS2105", root_value, f"扫描条目数超过上限 {max_files}", structural=True)
                    limit_reached = True
                    break
                if not path.is_file() or path.suffix != ".md":
                    continue
                relative = path.relative_to(self.root).as_posix()
                if not any(fnmatch.fnmatch(relative, pattern) for pattern in include):
                    continue
                if any(fnmatch.fnmatch(relative, pattern) for pattern in exclude):
                    continue
                candidates.add(path)
        for path in sorted(candidates):
            relative = path.relative_to(self.root).as_posix()
            resolved = path.resolve()
            try:
                resolved.relative_to(self.root)
            except ValueError:
                self.add("KOS2106", relative, "record symlink/path resolve 越出 project root")
                continue
            if path.is_symlink():
                self.add("KOS2107", relative, "record 文件不得是 symlink")
                continue
            envelope, mirrors = self._extract_record(path, relative)
            if envelope is None:
                exempt = any(fnmatch.fnmatch(relative, pattern) for pattern in exemptions)
                if not exempt:
                    self.add("KOS2103", relative, "缺少 canonical kos-record envelope")
                continue
            self.records.append(Record(path, relative, envelope, mirrors))
            if len(self.records) > max_records:
                self.add("KOS2104", relative, f"记录数超过上限 {max_records}", structural=True)
                break

    def _extract_record(self, path: Path, relative: str) -> tuple[dict[str, Any] | None, dict[str, str]]:
        max_document_bytes = self.profile["record_envelopes"]["limits"]["max_document_bytes"]
        try:
            size = path.stat().st_size
            if size > max_document_bytes:
                self.add("KOS2108", relative, f"Markdown 超过 {max_document_bytes} bytes")
                return None, {}
            with path.open("r", encoding="utf-8") as handle:
                content = handle.read(max_document_bytes + 1)
            if len(content.encode("utf-8")) > max_document_bytes:
                self.add("KOS2108", relative, f"Markdown 超过 {max_document_bytes} bytes")
                return None, {}
            lines = content.splitlines()
        except (OSError, UnicodeError) as error:
            self.add("KOS2110", relative, f"Markdown 无法读取: {error}")
            return None, {}
        payloads: list[str] = []
        generic_fence = False
        collecting = False
        buffer: list[str] = []
        for line in lines:
            if collecting:
                if line == "```":
                    payloads.append("\n".join(buffer))
                    buffer = []
                    collecting = False
                else:
                    buffer.append(line)
                continue
            if generic_fence:
                if line == "```":
                    generic_fence = False
                continue
            if line == "```kos-record":
                collecting = True
                continue
            if line.startswith("```"):
                generic_fence = True
        if collecting:
            self.add("KOS2111", relative, "kos-record fence 未闭合")
            return None, self._current_status_mirrors(lines)
        if len(payloads) > 1:
            self.add("KOS2112", relative, "同一 owner record 只能有一个 canonical envelope")
            return None, self._current_status_mirrors(lines)
        if not payloads:
            return None, self._current_status_mirrors(lines)
        max_bytes = self.profile["record_envelopes"]["limits"]["max_envelope_bytes"]
        if len(payloads[0].encode("utf-8")) > max_bytes:
            self.add("KOS2113", relative, f"envelope 超过 {max_bytes} bytes")
            return None, self._current_status_mirrors(lines)
        try:
            envelope = json.loads(payloads[0])
        except (json.JSONDecodeError, RecursionError, MemoryError) as error:
            self.add("KOS2114", relative, f"envelope JSON 无法解析: {error}")
            return None, self._current_status_mirrors(lines)
        if not isinstance(envelope, dict):
            self.add("KOS2115", relative, "envelope 根节点必须是 object")
            return None, self._current_status_mirrors(lines)
        depth = self._json_depth(envelope)
        max_depth = self.profile["record_envelopes"]["limits"]["max_json_depth"]
        if depth > max_depth:
            self.add("KOS2116", relative, f"envelope JSON depth {depth} 超过上限 {max_depth}")
        return envelope, self._current_status_mirrors(lines)

    @staticmethod
    def _current_status_mirrors(lines: list[str]) -> dict[str, str]:
        mirrors: dict[str, str] = {}
        in_status = False
        for line in lines:
            if line.strip() == "## Current Status":
                in_status = True
                continue
            if in_status and line.startswith("## "):
                break
            if not in_status:
                continue
            match = TABLE_ROW.match(line)
            if not match:
                continue
            key = re.sub(r"[*`]", "", match.group(1)).strip()
            value = re.sub(r"[*`]", "", match.group(2)).strip()
            if key in {"Lifecycle", "Status", "Current Phase"}:
                mirrors[key] = value
        return mirrors

    def _index_records(self) -> None:
        for record in self.records:
            record_id = record.record_id
            if record_id in self.by_id:
                self.add("KOS2201", record.relative_path, f"重复 record_id: {record_id}")
            elif record_id:
                self.by_id[record_id] = record

    def _validate_records(self) -> None:
        for record in self.records:
            envelope = record.envelope
            path = record.relative_path
            self._reject_unknown_keys(envelope, ENVELOPE_KEYS, path, "KOS2210")
            required = {"schema_version", "record_id", "record_type", "title", "updated_at", "revalidation_triggers"}
            missing = sorted(required - envelope.keys())
            if missing:
                self.add("KOS2211", path, f"缺少 envelope 字段: {', '.join(missing)}")
            schema = envelope.get("schema_version")
            if not isinstance(schema, dict):
                self.add("KOS2212", path, "schema_version 必须为 object")
            else:
                self._reject_unknown_keys(schema, {"major", "minor"}, path, "KOS2212")
                major, minor = schema.get("major"), schema.get("minor")
                if (
                    isinstance(major, bool)
                    or major != SUPPORTED_SCHEMA_MAJOR
                    or isinstance(minor, bool)
                    or not isinstance(minor, int)
                    or minor > SUPPORTED_SCHEMA_MINOR
                ):
                    self.add("KOS2213", path, f"不支持 record schema {major}.{minor}")
            if not RECORD_ID.fullmatch(str(envelope.get("record_id", ""))):
                self.add("KOS2214", path, "record_id 格式无效")
            if record.record_type not in RECORD_TYPES:
                self.add("KOS2215", path, f"未知 record_type: {record.record_type}")
                continue
            if not isinstance(envelope.get("title"), str) or not envelope.get("title", "").strip():
                self.add("KOS2216", path, "title 不得为空")
            updated_at = self._parse_time(envelope.get("updated_at"), path, "KOS2217")
            if updated_at and updated_at > self.as_of:
                self.add("KOS2222", path, "record updated_at 晚于 validator --as-of")
            triggers = envelope.get("revalidation_triggers")
            if not isinstance(triggers, list) or not all(isinstance(value, str) and value for value in triggers):
                self.add("KOS2218", path, "revalidation_triggers 必须为非空字符串 array")
            if self._contains_unknown(envelope):
                self.add("KOS2219", path, "machine-readable 必填状态不得含 UNKNOWN")
            for refs_key in ("parent_refs", "authorization_refs"):
                if refs_key in envelope and (
                    not isinstance(envelope[refs_key], list)
                    or not all(isinstance(value, str) and value for value in envelope[refs_key])
                ):
                    self.add("KOS2221", path, f"{refs_key} 必须为非空 string array")
            if record.record_type == "assignment":
                self._validate_assignment(record)
            else:
                self._validate_typed_status(record)
            if record.record_type in {"program", "intake", "evidence", "review"} and (
                "authorization" in envelope or "authorization_refs" in envelope
            ):
                self.add("KOS2220", path, f"{record.record_type} 不得携带执行授权")
            if record.record_type == "gate":
                self._validate_gate(record)
            elif record.record_type == "evidence":
                self._validate_evidence(record)
            elif record.record_type == "authorization":
                self._validate_authorization(record)
            elif record.record_type == "review":
                self._validate_review(record)
            elif record.record_type == "decision":
                self._validate_decision(record)

    def _validate_assignment(self, record: Record) -> None:
        envelope, path = record.envelope, record.relative_path
        lifecycle = self._normalize_state(envelope.get("lifecycle"))
        if lifecycle not in ASSIGNMENT_LIFECYCLES:
            self.add("KOS2230", path, f"未知 Assignment lifecycle: {envelope.get('lifecycle')}")
        if "status" in envelope:
            self.add("KOS2231", path, "Assignment 使用 lifecycle，不得使用 status")
        if not isinstance(envelope.get("current_phase"), str) or not envelope["current_phase"].strip():
            self.add("KOS2232", path, "Assignment current_phase 不得为空")
        if not self._is_nonempty_string(envelope.get("authorization_action")):
            self.add("KOS2239", path, "Assignment authorization_action 不得为空")
        responsibilities = envelope.get("responsibilities")
        if not self._required_object(responsibilities, RESPONSIBILITIES, path, "KOS2233"):
            return
        self._reject_unknown_keys(responsibilities, RESPONSIBILITIES, path, "KOS2233")
        for role in RESPONSIBILITIES:
            if not self._is_nonempty_string(responsibilities.get(role)):
                self.add("KOS2233", path, f"responsibilities.{role} 必须为非空 string")
        if lifecycle in {"ready", "active"} and self._contains_unknown(responsibilities):
            self.add("KOS2234", path, f"{lifecycle} Assignment 的职责不得为 UNKNOWN")
        auth_refs = envelope.get("authorization_refs")
        if not isinstance(auth_refs, list) or not auth_refs:
            self.add("KOS2235", path, "Assignment 必须通过 authorization_refs 引用授权记录")
        expected_lifecycle = record.mirrors.get("Lifecycle")
        expected_phase = record.mirrors.get("Current Phase")
        if expected_lifecycle is None or expected_phase is None:
            self.add("KOS2236", path, "Current Status 必须包含 Lifecycle 与 Current Phase mirror")
        else:
            if self._normalize_state(expected_lifecycle) != lifecycle:
                self.add("KOS2237", path, "Lifecycle mirror 与 canonical envelope 不一致")
            if self._normalize_text(expected_phase) != self._normalize_text(envelope.get("current_phase")):
                self.add("KOS2238", path, "Current Phase mirror 与 canonical envelope 不一致")

    def _validate_typed_status(self, record: Record) -> None:
        envelope, path = record.envelope, record.relative_path
        if "lifecycle" in envelope:
            self.add("KOS2240", path, f"只有 Assignment 可使用 lifecycle")
        status = self._normalize_state(envelope.get("status"))
        allowed = STATUS_BY_TYPE.get(record.record_type, set())
        if status not in allowed:
            self.add("KOS2241", path, f"{record.record_type} status 无效: {envelope.get('status')}")
        mirror = record.mirrors.get("Status")
        if mirror is None:
            self.add("KOS2242", path, "Current Status 必须包含 Status mirror")
        elif self._normalize_state(mirror) != status:
            self.add("KOS2243", path, "Status mirror 与 canonical envelope 不一致")

    def _validate_gate(self, record: Record) -> None:
        payload, path = record.envelope.get("gate"), record.relative_path
        required = {
            "class", "owner", "evidence_reviewer", "close_authority",
            "risk_acceptance_authority", "required_evidence_refs",
            "required_environment_ids", "required_artifact_bindings",
            "required_claim_ids", "frozen_inputs", "substitution"
        }
        if not self._required_object(payload, required, path, "KOS2250"):
            return
        self._reject_unknown_keys(payload, GATE_KEYS, path, "KOS2250")
        for field in ("owner", "evidence_reviewer", "close_authority", "risk_acceptance_authority"):
            if not self._is_nonempty_string(payload.get(field)):
                self.add("KOS2250", path, f"gate.{field} 必须为非空 string")
        if payload.get("class") not in GATE_CLASSES:
            self.add("KOS2251", path, f"未知 Gate class: {payload.get('class')}")
        substitution = payload.get("substitution")
        if not isinstance(substitution, dict) or substitution.get("mode") not in {"none", "authorized"}:
            self.add("KOS2252", path, "substitution.mode 必须为 none 或 authorized")
        else:
            self._reject_unknown_keys(
                substitution,
                {"mode", "authorization_ref", "profile_policy_ref"},
                path,
                "KOS2252",
            )
            if substitution.get("mode") == "authorized" and not self._is_nonempty_string(substitution.get("authorization_ref")):
                self.add("KOS2253", path, "authorized substitution 必须引用 authorization_ref")
            elif substitution.get("mode") == "authorized":
                policy = self.gate_policies.get(str(substitution.get("profile_policy_ref", "")))
                if (
                    not policy
                    or policy.get("class") != payload.get("class")
                    or policy.get("substitution") != "explicit"
                    or policy.get("owner") != payload.get("owner")
                ):
                    self.add("KOS2253", path, "authorized substitution 必须引用同类 explicit Profile policy")
        status = self._normalize_state(record.envelope.get("status"))
        evidence_refs = payload.get("required_evidence_refs")
        if not self._is_string_array(evidence_refs):
            self.add("KOS2254", path, "required_evidence_refs 必须为 array")
            evidence_refs = []
        for key in ("required_environment_ids", "required_claim_ids"):
            if not self._is_string_array(payload.get(key)):
                self.add("KOS2254", path, f"{key} 必须为非空 string array")
        for key in ("required_artifact_bindings", "frozen_inputs"):
            if not isinstance(payload.get(key), list):
                self.add("KOS2254", path, f"{key} 必须为 array")
        environment_ids = payload.get("required_environment_ids", [])
        if not isinstance(environment_ids, list):
            environment_ids = []
        for environment_id in environment_ids:
            if environment_id not in self.environment_ids:
                self.add("KOS2254", path, f"Gate 引用未注册 environment: {environment_id}")
        claim_ids = payload.get("required_claim_ids", [])
        if not isinstance(claim_ids, list):
            claim_ids = []
        for claim_id in claim_ids:
            if claim_id not in self.claim_ids:
                self.add("KOS2254", path, f"Gate 引用未注册 claim: {claim_id}")
        required_bindings = payload.get("required_artifact_bindings", [])
        if not isinstance(required_bindings, list):
            required_bindings = []
        for binding in required_bindings:
            self._validate_binding(binding, path, "KOS2254")
        frozen_inputs = payload.get("frozen_inputs", [])
        if not isinstance(frozen_inputs, list):
            frozen_inputs = []
        for frozen_input in frozen_inputs:
            self._validate_binding(frozen_input, path, "KOS2254")
        if status in {"passed", "closed"} and not evidence_refs:
            self.add("KOS2255", path, f"{status} Gate 必须引用 Evidence/Review")
        if status in {"passed", "closed"}:
            terminal_requirements = {
                "required_environment_ids": environment_ids,
                "required_artifact_bindings": required_bindings,
                "required_claim_ids": claim_ids,
                "frozen_inputs": frozen_inputs,
            }
            for key, values in terminal_requirements.items():
                if not values:
                    self.add("KOS2261", path, f"{status} Gate 的 {key} 不得为空")
        if status == "closed" and not payload.get("closure_decision_ref"):
            self.add("KOS2256", path, "closed Gate 必须引用独立 closure Decision")
        if status == "accepted_risk":
            if not payload.get("risk_decision_ref") or not payload.get("risk_expires_at"):
                self.add("KOS2257", path, "accepted_risk 必须引用 Risk Decision 和 expiry")
            expires = self._parse_time(payload.get("risk_expires_at"), path, "KOS2258")
            if expires and expires <= self.as_of:
                self.add("KOS2259", path, "accepted risk 已过期")
            policy = self.gate_policies.get(str(payload.get("profile_risk_policy_ref", "")))
            if (
                not policy
                or policy.get("class") != payload.get("class")
                or policy.get("risk_acceptance") != "explicit"
                or policy.get("owner") != payload.get("risk_acceptance_authority")
            ):
                self.add("KOS2260", path, "风险接受必须引用同类 explicit Profile policy")

    def _validate_evidence(self, record: Record) -> None:
        payload, path = record.envelope.get("evidence"), record.relative_path
        required = {
            "provenance", "environment_id", "assignment_ref", "coverage",
            "observed_at", "artifact_bindings", "permits_claim_ids", "prohibits_claim_ids"
        }
        if not self._required_object(payload, required, path, "KOS2270"):
            return
        self._reject_unknown_keys(payload, EVIDENCE_KEYS, path, "KOS2270")
        for field in ("environment_id", "assignment_ref"):
            if not self._is_nonempty_string(payload.get(field)):
                self.add("KOS2270", path, f"evidence.{field} 必须为非空 string")
        for field in ("operator_ref", "reviewer_ref"):
            if payload.get(field) is not None and not self._is_nonempty_string(payload.get(field)):
                self.add("KOS2270", path, f"evidence.{field} 必须为 null 或非空 string")
        if payload.get("provenance") not in PROVENANCE:
            self.add("KOS2271", path, f"未知 evidence provenance: {payload.get('provenance')}")
        if payload.get("coverage") not in COVERAGE:
            self.add("KOS2272", path, f"未知 evidence coverage: {payload.get('coverage')}")
        if payload.get("environment_id") not in self.environment_ids:
            self.add("KOS2273", path, f"未注册 environment_id: {payload.get('environment_id')}")
        observed_at = self._parse_time(payload.get("observed_at"), path, "KOS2274")
        if observed_at and observed_at > self.as_of:
            self.add("KOS2283", path, "Evidence observed_at 晚于 validator --as-of")
        if payload.get("valid_until"):
            valid_until = self._parse_time(payload.get("valid_until"), path, "KOS2275")
            if valid_until and valid_until <= self.as_of:
                self.add("KOS2276", path, "Evidence 已过期")
            if valid_until and observed_at and valid_until <= observed_at:
                self.add("KOS2284", path, "Evidence valid_until 必须晚于 observed_at")
        bindings = payload.get("artifact_bindings")
        if not isinstance(bindings, list) or not bindings:
            self.add("KOS2277", path, "Evidence 必须绑定至少一个 artifact")
        else:
            for binding in bindings:
                self._validate_binding(binding, path, "KOS2277")
        for claim_key in ("permits_claim_ids", "prohibits_claim_ids"):
            values = payload.get(claim_key)
            if not self._is_string_array(values):
                self.add("KOS2278", path, f"{claim_key} 必须为非空 string array")
                continue
            for claim in values:
                if claim not in self.claim_ids:
                    self.add("KOS2279", path, f"未注册 claim ID: {claim}")
        permits = payload.get("permits_claim_ids", [])
        prohibits = payload.get("prohibits_claim_ids", [])
        if self._is_string_array(permits) and self._is_string_array(prohibits):
            conflict = sorted(set(permits) & set(prohibits))
            if conflict:
                self.add("KOS2282", path, f"Evidence 同时允许并禁止 claim: {', '.join(conflict)}")
        provenance = payload.get("provenance")
        if provenance == "quality_reverified" and not payload.get("reviewer_ref"):
            self.add("KOS2280", path, "Quality-reverified Evidence 必须引用 reviewer_ref")
        if provenance == "device_attested" and not payload.get("operator_ref"):
            self.add("KOS2281", path, "Device-attested Evidence 必须引用 operator_ref")

    def _validate_authorization(self, record: Record) -> None:
        payload, path = record.envelope.get("authorization"), record.relative_path
        required = {
            "action", "target", "scope", "exclusions", "issuer_role",
            "decision_source", "issued_at", "consumption_state"
        }
        if not self._required_object(payload, required, path, "KOS2290"):
            return
        self._reject_unknown_keys(payload, AUTHORIZATION_KEYS, path, "KOS2290")
        for field in ("action", "target", "scope", "issuer_role", "decision_source"):
            if not self._is_nonempty_string(payload.get(field)):
                self.add("KOS2290", path, f"authorization.{field} 必须为非空 string")
        if not self._is_string_array(payload.get("exclusions")):
            self.add("KOS2290", path, "authorization.exclusions 必须为非空 string array")
        bindings = payload.get("artifact_bindings", [])
        if not isinstance(bindings, list):
            self.add("KOS2290", path, "authorization.artifact_bindings 必须为 array")
        else:
            for binding in bindings:
                self._validate_binding(binding, path, "KOS2290")
        issued_at = self._parse_time(payload.get("issued_at"), path, "KOS2291")
        if issued_at and issued_at > self.as_of:
            self.add("KOS2295", path, "Authorization issued_at 晚于 validator --as-of")
        if payload.get("expires_at"):
            expires = self._parse_time(payload.get("expires_at"), path, "KOS2292")
            if expires and expires <= self.as_of and self._normalize_state(record.envelope.get("status")) == "active":
                self.add("KOS2293", path, "active Authorization 已过期")
            if expires and issued_at and expires <= issued_at:
                self.add("KOS2296", path, "Authorization expires_at 必须晚于 issued_at")
        if payload.get("consumption_state") not in {"unconsumed", "consumed", "not_applicable"}:
            self.add("KOS2294", path, "consumption_state 无效")
        if "supersedes_ref" in payload and payload.get("supersedes_ref") is not None and not self._is_nonempty_string(payload.get("supersedes_ref")):
            self.add("KOS2297", path, "supersedes_ref 必须为 null 或非空 string")

    def _validate_review(self, record: Record) -> None:
        payload, path = record.envelope.get("review"), record.relative_path
        required = {"assignment_ref", "reviewer_ref", "risk_acceptance_authority", "frozen_inputs", "conclusion", "findings"}
        if not self._required_object(payload, required, path, "KOS2300"):
            return
        self._reject_unknown_keys(payload, REVIEW_KEYS, path, "KOS2300")
        for field in ("assignment_ref", "reviewer_ref", "risk_acceptance_authority"):
            if not self._is_nonempty_string(payload.get(field)):
                self.add("KOS2300", path, f"review.{field} 必须为非空 string")
        if not isinstance(payload.get("frozen_inputs"), list) or not payload["frozen_inputs"]:
            self.add("KOS2301", path, "Review 必须绑定 frozen_inputs")
        else:
            for frozen_input in payload["frozen_inputs"]:
                self._validate_binding(frozen_input, path, "KOS2301")
        expected_conclusion = self._normalize_state(record.envelope.get("status"))
        if self._normalize_state(payload.get("conclusion")) != expected_conclusion:
            self.add("KOS2309", path, "review.conclusion 必须与 record status 一致")
        findings = payload.get("findings")
        if not isinstance(findings, list):
            self.add("KOS2302", path, "findings 必须为 array")
            return
        finding_ids: set[str] = set()
        for index, finding in enumerate(findings):
            finding_path = f"{path}#finding[{index}]"
            required_finding = {"id", "severity", "owner", "disposition", "evidence_ref"}
            if not self._required_object(finding, required_finding, finding_path, "KOS2303"):
                continue
            self._reject_unknown_keys(finding, FINDING_KEYS, finding_path, "KOS2303")
            for field in ("owner", "evidence_ref"):
                if not self._is_nonempty_string(finding.get(field)):
                    self.add("KOS2303", finding_path, f"finding.{field} 必须为非空 string")
            if not isinstance(finding.get("id"), str) or not RECORD_ID.fullmatch(finding["id"]):
                self.add("KOS2303", finding_path, "finding id 格式无效")
            elif finding["id"] in finding_ids:
                self.add("KOS2313", finding_path, f"同一 Review 内 finding id 重复: {finding['id']}")
            else:
                finding_ids.add(finding["id"])
            severity = finding.get("severity")
            disposition = str(finding.get("disposition", ""))
            if severity not in {"P0", "P1", "P2", "P3"}:
                self.add("KOS2304", finding_path, f"未知 severity: {severity}")
            if disposition == "fix":
                if (
                    not isinstance(finding.get("fix_commit"), str)
                    or not finding["fix_commit"].strip()
                    or not self._is_nonempty_string(finding.get("rereview_ref"))
                    or finding.get("rereview_status") != "closed"
                ):
                    self.add("KOS2305", finding_path, "fix 必须绑定 fix_commit、独立 rereview_ref 且 re-review closed")
                elif not self._review_freezes_commit(payload, finding["fix_commit"]):
                    self.add("KOS2314", finding_path, "fix_commit 必须是 Review frozen_inputs 中的 commit")
            elif disposition == "accept":
                if not finding.get("risk_decision_ref"):
                    self.add("KOS2306", finding_path, "accept 必须引用风险接受 Decision")
            elif disposition.startswith("tech_debt:"):
                if not disposition.removeprefix("tech_debt:"):
                    self.add("KOS2307", finding_path, "tech_debt disposition 缺少 ID")
            else:
                self.add("KOS2308", finding_path, "disposition 必须为 fix/accept/tech_debt:<ID>")

    def _validate_decision(self, record: Record) -> None:
        payload, path = record.envelope.get("decision"), record.relative_path
        required = {"authority_role", "decision_source", "scope", "outcome", "expires_at"}
        if not self._required_object(payload, required, path, "KOS2310"):
            return
        self._reject_unknown_keys(payload, DECISION_KEYS, path, "KOS2310")
        for key in ("authority_role", "decision_source", "scope", "outcome"):
            if not isinstance(payload.get(key), str) or not payload[key].strip():
                self.add("KOS2310", path, f"decision.{key} 必须为非空 string")
        if payload.get("expires_at"):
            expires = self._parse_time(payload.get("expires_at"), path, "KOS2311")
            if expires and expires <= self.as_of and self._normalize_state(record.envelope.get("status")) in {"recorded", "accepted"}:
                self.add("KOS2312", path, "当前 Decision 已过期")

    def _validate_relationships(self) -> None:
        for record in self.records:
            envelope, path = record.envelope, record.relative_path
            parent_refs = envelope.get("parent_refs", [])
            if not isinstance(parent_refs, list):
                parent_refs = []
            for parent in parent_refs:
                self._require_ref(parent, path, None, "KOS2401")
            auth_refs = envelope.get("authorization_refs", [])
            if not isinstance(auth_refs, list):
                auth_refs = []
            for auth_ref in auth_refs:
                self._require_ref(auth_ref, path, "authorization", "KOS2402")
                if record.record_type == "assignment":
                    authorization = self.by_id.get(str(auth_ref))
                    if authorization and not self._valid_assignment_authorization(record, authorization):
                        self.add("KOS2437", path, "Assignment Authorization 状态/action/target/issuer 无效")
            if envelope.get("decision_source"):
                self._safe_project_path(str(envelope["decision_source"]), path, "KOS2403", require_file=True)
            if record.record_type == "gate" and isinstance(envelope.get("gate"), dict):
                gate = envelope["gate"]
                evidence_refs = gate.get("required_evidence_refs", [])
                if not isinstance(evidence_refs, list):
                    evidence_refs = []
                for evidence_ref in evidence_refs:
                    self._require_ref(evidence_ref, path, {"evidence", "review"}, "KOS2404")
                    support = self.by_id.get(str(evidence_ref))
                    if support:
                        self._validate_gate_support(record, support)
                if self._normalize_state(envelope.get("status")) in {"passed", "closed"}:
                    evidence_supports = [
                        self.by_id[str(reference)]
                        for reference in evidence_refs
                        if str(reference) in self.by_id and self.by_id[str(reference)].record_type == "evidence"
                    ]
                    if not any(self._evidence_satisfies_gate(gate, support) for support in evidence_supports):
                        self.add("KOS2431", path, "passed/closed Gate 缺少满足全部环境、制品、claim 与 frozen input 的 current Evidence")
                if gate.get("closure_decision_ref"):
                    self._require_ref(gate["closure_decision_ref"], path, "decision", "KOS2405")
                if gate.get("risk_decision_ref"):
                    self._require_ref(gate["risk_decision_ref"], path, {"decision", "authorization"}, "KOS2405")
                closure = self.by_id.get(str(gate.get("closure_decision_ref", "")))
                if closure:
                    if self._authority_role(closure) != gate.get("close_authority"):
                        self.add("KOS2411", path, "closure Decision authority 与 Gate close_authority 不一致")
                    if not self._valid_decision_for(closure, "close", record.record_id):
                        self.add("KOS2418", path, "closure Decision 状态/outcome/scope 无效")
                risk = self.by_id.get(str(gate.get("risk_decision_ref", "")))
                if risk:
                    if self._authority_role(risk) != gate.get("risk_acceptance_authority"):
                        self.add("KOS2412", path, "risk Decision authority 与 Gate risk_acceptance_authority 不一致")
                    if not self._valid_risk_record_for(risk, record.record_id):
                        self.add("KOS2419", path, "risk Decision/Authorization 状态/outcome/target/scope 无效")
                substitution = gate.get("substitution", {})
                if not isinstance(substitution, dict):
                    substitution = {}
                if substitution.get("authorization_ref"):
                    self._require_ref(substitution["authorization_ref"], path, "authorization", "KOS2406")
                    authorization = self.by_id.get(str(substitution["authorization_ref"]))
                    policy = self.gate_policies.get(str(substitution.get("profile_policy_ref", "")))
                    if authorization and not self._valid_substitution_authorization(record, authorization, policy):
                        self.add("KOS2432", path, "substitution Authorization 状态/action/target/authority/frozen input 无效")
            if record.record_type == "evidence" and isinstance(envelope.get("evidence"), dict):
                assignment_ref = envelope["evidence"].get("assignment_ref")
                self._require_ref(assignment_ref, path, "assignment", "KOS2407")
                assignment = self.by_id.get(str(assignment_ref))
                if assignment:
                    responsibilities = assignment.envelope.get("responsibilities", {})
                    if not isinstance(responsibilities, dict):
                        responsibilities = {}
                    provenance = envelope["evidence"].get("provenance")
                    if provenance == "quality_reverified" and envelope["evidence"].get("reviewer_ref") != responsibilities.get("quality_reviewer"):
                        self.add("KOS2413", path, "Evidence reviewer_ref 与 Assignment quality_reviewer 不一致")
                    if provenance == "device_attested" and envelope["evidence"].get("operator_ref") not in {
                        responsibilities.get("environment_executor"), responsibilities.get("human_dependency")
                    }:
                        self.add("KOS2414", path, "Evidence operator_ref 未绑定 Assignment operator/human dependency")
            if record.record_type == "authorization" and isinstance(envelope.get("authorization"), dict):
                supersedes_ref = envelope["authorization"].get("supersedes_ref")
                if supersedes_ref:
                    self._require_ref(supersedes_ref, path, "authorization", "KOS2433")
                    superseded = self.by_id.get(str(supersedes_ref))
                    if superseded and not self._valid_authorization_supersession(record, superseded):
                        self.add("KOS2436", path, "supersedes_ref 必须绑定同 action/target 且已 superseded/revoked 的 Authorization")
            if record.record_type == "review" and isinstance(envelope.get("review"), dict):
                assignment_ref = envelope["review"].get("assignment_ref")
                self._require_ref(assignment_ref, path, "assignment", "KOS2415")
                assignment = self.by_id.get(str(assignment_ref))
                if assignment:
                    responsibilities = assignment.envelope.get("responsibilities", {})
                    if not isinstance(responsibilities, dict):
                        responsibilities = {}
                    reviewer = envelope["review"].get("reviewer_ref")
                    if reviewer not in {responsibilities.get("architecture_reviewer"), responsibilities.get("quality_reviewer")}:
                        self.add("KOS2416", path, "Review reviewer_ref 未绑定 Assignment reviewer")
                    if reviewer == responsibilities.get("executor"):
                        self.add("KOS2417", path, "Review reviewer 与 Executor 不独立")
                findings = envelope["review"].get("findings", [])
                if not isinstance(findings, list):
                    findings = []
                for finding in findings:
                    if not isinstance(finding, dict):
                        continue
                    disposition = str(finding.get("disposition", ""))
                    evidence_ref = finding.get("evidence_ref")
                    self._require_ref(evidence_ref, path, {"evidence", "review"}, "KOS2420")
                    evidence_record = self.by_id.get(str(evidence_ref))
                    if evidence_record and (
                        evidence_record.record_id == record.record_id
                        or not self._support_is_current(evidence_record)
                    ):
                        self.add("KOS2421", path, f"finding Evidence/Review 非独立或非 current/pass: {evidence_ref}")
                    elif evidence_record and not self._finding_support_matches_review(envelope["review"], evidence_record):
                        self.add("KOS2434", path, f"finding Evidence/Review 未绑定同 Assignment/frozen input: {evidence_ref}")
                    if disposition.startswith("tech_debt:"):
                        debt_ref = disposition.removeprefix("tech_debt:")
                        self._require_ref(debt_ref, path, "tech_debt", "KOS2408")
                        debt = self.by_id.get(debt_ref)
                        if debt and self._normalize_state(debt.envelope.get("status")) != "open":
                            self.add("KOS2435", path, f"tech_debt disposition 必须引用 open debt: {debt_ref}")
                    if disposition == "fix" and finding.get("rereview_ref"):
                        rereview_ref = finding["rereview_ref"]
                        self._require_ref(rereview_ref, path, "review", "KOS2439")
                        rereview = self.by_id.get(str(rereview_ref))
                        if rereview and not self._valid_fix_rereview(record, finding, rereview):
                            self.add("KOS2440", path, f"finding {finding.get('id')} rereview 未独立绑定 fix commit")
                    if finding.get("risk_decision_ref"):
                        self._require_ref(finding["risk_decision_ref"], path, {"decision", "authorization"}, "KOS2409")
                    if disposition == "accept":
                        risk = self.by_id.get(str(finding.get("risk_decision_ref", "")))
                        expected_scope = str(finding.get("id", ""))
                        risk_authority = envelope["review"].get("risk_acceptance_authority")
                        if not risk or not self._valid_risk_record_for(risk, expected_scope):
                            self.add("KOS2422", path, f"finding {expected_scope} 缺少有效 risk Decision")
                        elif self._authority_role(risk) != risk_authority:
                            self.add("KOS2423", path, f"finding {expected_scope} risk authority 不匹配")
                        if finding.get("severity") in {"P0", "P1"} and finding.get("owner") == risk_authority:
                            self.add("KOS2424", path, f"finding {expected_scope} owner 不得自行接受 P0/P1 风险")
        self._detect_parent_cycles()
        self._detect_supersession_cycles()
        self._detect_rereview_cycles()

    def _validate_gate_support(self, gate_record: Record, support: Record) -> None:
        gate = gate_record.envelope["gate"]
        path = gate_record.relative_path
        if not self._support_is_current(support):
            self.add("KOS2425", path, f"Gate support 非 current/pass: {support.record_id}")
            return
        required_inputs = gate.get("frozen_inputs", [])
        if not isinstance(required_inputs, list):
            required_inputs = []
        if support.record_type == "evidence":
            evidence = support.envelope.get("evidence", {})
            if not isinstance(evidence, dict):
                evidence = {}
            required_environments = gate.get("required_environment_ids", [])
            if not isinstance(required_environments, list):
                required_environments = []
            if evidence.get("environment_id") not in required_environments:
                self.add("KOS2426", path, f"Evidence environment 不满足 Gate: {support.record_id}")
            if gate.get("evidence_reviewer") not in {evidence.get("reviewer_ref"), evidence.get("operator_ref")}:
                self.add("KOS2427", path, f"Evidence reviewer/operator 不满足 Gate: {support.record_id}")
            if not self._bindings_cover(evidence.get("artifact_bindings", []), gate.get("required_artifact_bindings", [])):
                self.add("KOS2428", path, f"Evidence artifact 不满足 Gate: {support.record_id}")
            if not self._bindings_cover(evidence.get("artifact_bindings", []), required_inputs):
                self.add("KOS2429", path, f"Evidence 未绑定 Gate frozen input: {support.record_id}")
            permits_values = evidence.get("permits_claim_ids", [])
            permits = set(permits_values) if isinstance(permits_values, list) and all(isinstance(item, str) for item in permits_values) else set()
            prohibits_values = evidence.get("prohibits_claim_ids", [])
            prohibits = set(prohibits_values) if isinstance(prohibits_values, list) and all(isinstance(item, str) for item in prohibits_values) else set()
            required_claims = gate.get("required_claim_ids", [])
            required_claim_set = set(required_claims) if isinstance(required_claims, list) and all(isinstance(item, str) for item in required_claims) else set()
            if not required_claim_set.issubset(permits) or required_claim_set & prohibits:
                self.add("KOS2430", path, f"Evidence claim 不满足 Gate: {support.record_id}")
        elif support.record_type == "review":
            review = support.envelope.get("review", {})
            if not isinstance(review, dict):
                review = {}
            if review.get("reviewer_ref") != gate.get("evidence_reviewer"):
                self.add("KOS2427", path, f"Review reviewer 不满足 Gate: {support.record_id}")
            if not self._bindings_cover(review.get("frozen_inputs", []), required_inputs):
                self.add("KOS2429", path, f"Review 未绑定 Gate frozen input: {support.record_id}")

    def _support_is_current(self, record: Record) -> bool:
        status = self._normalize_state(record.envelope.get("status"))
        if record.record_type == "evidence":
            if status != "current":
                return False
            evidence = record.envelope.get("evidence", {})
            if not isinstance(evidence, dict):
                return False
            valid_until = evidence.get("valid_until")
            observed_at = evidence.get("observed_at")
            try:
                if datetime.fromisoformat(str(observed_at).replace("Z", "+00:00")) > self.as_of:
                    return False
            except (TypeError, ValueError):
                return False
            if valid_until:
                try:
                    return datetime.fromisoformat(str(valid_until).replace("Z", "+00:00")) > self.as_of
                except ValueError:
                    return False
            return True
        if record.record_type == "review":
            return status in {"pass", "pass_with_conditions"}
        return False

    def _evidence_satisfies_gate(self, gate: dict[str, Any], record: Record) -> bool:
        if record.record_type != "evidence" or not self._support_is_current(record):
            return False
        evidence = record.envelope.get("evidence")
        if not isinstance(evidence, dict):
            return False
        required_environments = gate.get("required_environment_ids")
        required_claims = gate.get("required_claim_ids")
        permits = evidence.get("permits_claim_ids")
        prohibits = evidence.get("prohibits_claim_ids")
        if not all(self._is_string_array(value) for value in (required_environments, required_claims, permits, prohibits)):
            return False
        required_claim_set = set(required_claims)
        return (
            evidence.get("environment_id") in required_environments
            and gate.get("evidence_reviewer") in {evidence.get("reviewer_ref"), evidence.get("operator_ref")}
            and self._bindings_cover(evidence.get("artifact_bindings"), gate.get("required_artifact_bindings"))
            and self._bindings_cover(evidence.get("artifact_bindings"), gate.get("frozen_inputs"))
            and required_claim_set.issubset(set(permits))
            and not required_claim_set.intersection(set(prohibits))
        )

    def _finding_support_matches_review(self, review: dict[str, Any], support: Record) -> bool:
        if support.record_type == "evidence":
            payload = support.envelope.get("evidence")
            return (
                isinstance(payload, dict)
                and payload.get("assignment_ref") == review.get("assignment_ref")
                and self._bindings_cover(payload.get("artifact_bindings"), review.get("frozen_inputs"))
            )
        if support.record_type == "review":
            payload = support.envelope.get("review")
            return (
                isinstance(payload, dict)
                and payload.get("assignment_ref") == review.get("assignment_ref")
                and self._bindings_cover(payload.get("frozen_inputs"), review.get("frozen_inputs"))
            )
        return False

    def _valid_substitution_authorization(
        self,
        gate_record: Record,
        authorization_record: Record,
        policy: dict[str, Any] | None,
    ) -> bool:
        payload = authorization_record.envelope.get("authorization")
        gate = gate_record.envelope.get("gate")
        if not isinstance(payload, dict) or not isinstance(gate, dict) or not isinstance(policy, dict):
            return False
        return (
            self._normalize_state(authorization_record.envelope.get("status")) == "active"
            and self._normalize_state(payload.get("action")) == "substitute"
            and payload.get("target") == gate_record.record_id
            and payload.get("issuer_role") == policy.get("owner")
            and self._bindings_cover(payload.get("artifact_bindings"), gate.get("frozen_inputs"))
        )

    def _valid_authorization_supersession(self, current: Record, previous: Record) -> bool:
        current_payload = current.envelope.get("authorization")
        previous_payload = previous.envelope.get("authorization")
        if not isinstance(current_payload, dict) or not isinstance(previous_payload, dict):
            return False
        return (
            current.record_id != previous.record_id
            and current_payload.get("action") == previous_payload.get("action")
            and current_payload.get("target") == previous_payload.get("target")
            and self._normalize_state(previous.envelope.get("status")) in {"superseded", "revoked"}
        )

    def _valid_assignment_authorization(self, assignment: Record, authorization: Record) -> bool:
        payload = authorization.envelope.get("authorization")
        responsibilities = assignment.envelope.get("responsibilities")
        if not isinstance(payload, dict) or not isinstance(responsibilities, dict):
            return False
        status = self._normalize_state(authorization.envelope.get("status"))
        historical_reference = (
            self._normalize_state(assignment.envelope.get("lifecycle")) == "closed"
            and status == "consumed"
            and payload.get("consumption_state") == "consumed"
        )
        return (
            (status == "active" or historical_reference)
            and self._normalize_state(payload.get("action"))
            == self._normalize_state(assignment.envelope.get("authorization_action"))
            and payload.get("target") == assignment.record_id
            and payload.get("issuer_role") == responsibilities.get("product_approver")
        )

    def _valid_fix_rereview(self, owning_review: Record, finding: dict[str, Any], rereview: Record) -> bool:
        if rereview.record_id == owning_review.record_id or not self._support_is_current(rereview):
            return False
        owning_payload = owning_review.envelope.get("review")
        rereview_payload = rereview.envelope.get("review")
        if not isinstance(owning_payload, dict) or not isinstance(rereview_payload, dict):
            return False
        fix_binding = [{"kind": "commit", "identity": finding.get("fix_commit")}]
        return (
            rereview_payload.get("assignment_ref") == owning_payload.get("assignment_ref")
            and self._bindings_cover(rereview_payload.get("frozen_inputs"), fix_binding)
        )

    @staticmethod
    def _review_freezes_commit(review: dict[str, Any], commit: str) -> bool:
        frozen_inputs = review.get("frozen_inputs")
        if not isinstance(frozen_inputs, list):
            return False
        return any(
            isinstance(binding, dict)
            and binding.get("kind") == "commit"
            and binding.get("identity") == commit
            for binding in frozen_inputs
        )

    @staticmethod
    def _bindings_cover(actual: Any, required: Any) -> bool:
        if not isinstance(actual, list) or not isinstance(required, list):
            return False
        def identity(binding: Any) -> tuple[Any, Any, Any] | None:
            if not isinstance(binding, dict):
                return None
            if binding.get("kind") not in {"commit", "build", "archive", "file", "sha256"}:
                return None
            if not isinstance(binding.get("identity"), str) or not binding["identity"].strip():
                return None
            return binding.get("kind"), binding.get("identity"), binding.get("sha256")
        actual_ids = {value for item in actual if (value := identity(item)) is not None}
        return all(identity(item) in actual_ids for item in required)

    def _valid_decision_for(self, record: Record, outcome: str, scope: str) -> bool:
        if record.record_type != "decision":
            return False
        if self._normalize_state(record.envelope.get("status")) not in {"recorded", "accepted"}:
            return False
        payload = record.envelope.get("decision", {})
        if not isinstance(payload, dict):
            return False
        return self._normalize_state(payload.get("outcome")) == outcome and payload.get("scope") == scope

    def _valid_risk_record_for(self, record: Record, scope: str) -> bool:
        if record.record_type == "decision":
            return self._valid_decision_for(record, "accept_risk", scope)
        if record.record_type == "authorization":
            payload = record.envelope.get("authorization", {})
            if not isinstance(payload, dict):
                return False
            return (
                self._normalize_state(record.envelope.get("status")) == "active"
                and self._normalize_state(payload.get("action")) == "accept_risk"
                and payload.get("target") == scope
            )
        return False

    def _detect_parent_cycles(self) -> None:
        links: dict[str, set[str]] = {}
        for record_id, record in self.by_id.items():
            parents = record.envelope.get("parent_refs", [])
            if isinstance(parents, list):
                links[record_id] = {parent for parent in parents if isinstance(parent, str)}
        self._detect_graph_cycles(links, "KOS2410", "parent")

    def _detect_supersession_cycles(self) -> None:
        links: dict[str, str] = {}
        for record in self.records:
            if record.record_type != "authorization":
                continue
            if not record.record_id or record.record_id not in self.by_id:
                continue
            payload = record.envelope.get("authorization")
            if isinstance(payload, dict) and self._is_nonempty_string(payload.get("supersedes_ref")):
                links[record.record_id] = payload["supersedes_ref"]
        for start in sorted(links):
            seen: set[str] = set()
            current = start
            while current in links:
                if current in seen:
                    self.add("KOS2438", self.by_id[start].relative_path, f"Authorization supersession cycle from {start}")
                    break
                seen.add(current)
                current = links[current]

    def _detect_rereview_cycles(self) -> None:
        links: dict[str, set[str]] = {}
        for record in self.records:
            if record.record_type != "review":
                continue
            payload = record.envelope.get("review")
            if not isinstance(payload, dict) or not isinstance(payload.get("findings"), list):
                continue
            references = {
                finding["rereview_ref"]
                for finding in payload["findings"]
                if isinstance(finding, dict)
                and finding.get("disposition") == "fix"
                and isinstance(finding.get("rereview_ref"), str)
            }
            if references:
                links[record.record_id] = references

        self._detect_graph_cycles(links, "KOS2441", "Review rereview")

    def _detect_graph_cycles(self, links: dict[str, set[str]], code: str, label: str) -> None:
        """以显式栈检测有向图环，避免长治理链耗尽 Python 递归栈。"""

        state: dict[str, int] = {}
        reported: set[frozenset[str]] = set()
        for root in sorted(links):
            if state.get(root) == 2:
                continue
            stack: list[tuple[str, list[str], int]] = [(root, sorted(links.get(root, set())), 0)]
            ancestry: list[str] = []
            positions: dict[str, int] = {}
            while stack:
                node, neighbors, index = stack[-1]
                if state.get(node, 0) == 0:
                    state[node] = 1
                    positions[node] = len(ancestry)
                    ancestry.append(node)
                if index >= len(neighbors):
                    stack.pop()
                    state[node] = 2
                    positions.pop(node, None)
                    if ancestry and ancestry[-1] == node:
                        ancestry.pop()
                    continue
                target = neighbors[index]
                stack[-1] = (node, neighbors, index + 1)
                if target not in links:
                    continue
                target_state = state.get(target, 0)
                if target_state == 0:
                    stack.append((target, sorted(links.get(target, set())), 0))
                elif target_state == 1:
                    cycle = ancestry[positions[target]:] + [target]
                    identity = frozenset(cycle)
                    if identity not in reported:
                        reported.add(identity)
                        owner = self.by_id.get(target) or self.by_id.get(root)
                        if owner:
                            self.add(code, owner.relative_path, f"{label} cycle: {' -> '.join(cycle)}")

    @staticmethod
    def _authority_role(record: Record) -> Any:
        if record.record_type == "decision" and isinstance(record.envelope.get("decision"), dict):
            return record.envelope["decision"].get("authority_role")
        if record.record_type == "authorization" and isinstance(record.envelope.get("authorization"), dict):
            return record.envelope["authorization"].get("issuer_role")
        return None

    def _require_ref(self, value: Any, path: str, expected: str | set[str] | None, code: str) -> None:
        if not isinstance(value, str) or value not in self.by_id:
            self.add(code, path, f"引用不存在: {value}")
            return
        if expected is None:
            return
        allowed = {expected} if isinstance(expected, str) else expected
        actual = self.by_id[value].record_type
        if actual not in allowed:
            self.add(code, path, f"引用 {value} 类型为 {actual}，期望 {sorted(allowed)}")

    def _safe_project_path(self, value: str, owner_path: str, code: str, *, require_file: bool = False) -> Path | None:
        candidate = (self.root / value).resolve()
        try:
            candidate.relative_to(self.root)
        except ValueError:
            self.add(code, owner_path, f"路径越出 project root: {value}")
            return None
        if require_file and not candidate.is_file():
            self.add(code, owner_path, f"引用文件不存在: {value}")
            return None
        return candidate

    def _required_object(self, value: Any, required: set[str], path: str, code: str) -> bool:
        if not isinstance(value, dict):
            self.add(code, path, "必须为 object")
            return False
        missing = sorted(required - value.keys())
        if missing:
            self.add(code, path, f"缺少字段: {', '.join(missing)}")
            return False
        return True

    def _validate_binding(self, value: Any, path: str, code: str) -> bool:
        if not isinstance(value, dict):
            self.add(code, path, "artifact/frozen binding 必须为 object")
            return False
        required = {"kind", "identity"}
        if not required.issubset(value):
            self.add(code, path, "artifact/frozen binding 缺少 kind/identity")
            return False
        if set(value) - {"kind", "identity", "sha256"}:
            self.add(code, path, "artifact/frozen binding 含未知字段")
            return False
        if value.get("kind") not in {"commit", "build", "archive", "file", "sha256"}:
            self.add(code, path, f"未知 binding kind: {value.get('kind')}")
            return False
        if not isinstance(value.get("identity"), str) or not value["identity"].strip():
            self.add(code, path, "binding identity 必须为非空 string")
            return False
        sha = value.get("sha256")
        if sha is not None and (not isinstance(sha, str) or re.fullmatch(r"[0-9a-fA-F]{64}", sha) is None):
            self.add(code, path, "binding sha256 必须为 64 位十六进制")
            return False
        return True

    @staticmethod
    def _is_nonempty_string(value: Any) -> bool:
        return isinstance(value, str) and bool(value.strip())

    @classmethod
    def _is_string_array(cls, value: Any) -> bool:
        return isinstance(value, list) and all(cls._is_nonempty_string(item) for item in value)

    def _reject_unknown_keys(self, value: dict[str, Any], allowed: set[str], path: str, code: str, *, structural: bool = False) -> None:
        unknown = sorted(value.keys() - allowed)
        if unknown:
            self.add(code, path, f"未知核心字段: {', '.join(unknown)}", structural=structural)

    def _parse_time(self, value: Any, path: str, code: str) -> datetime | None:
        if not isinstance(value, str):
            self.add(code, path, "时间必须为 ISO-8601 string")
            return None
        try:
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            self.add(code, path, f"无效 ISO-8601 时间: {value}")
            return None
        if parsed.tzinfo is None:
            self.add(code, path, "时间必须包含 timezone offset")
            return None
        return parsed

    @staticmethod
    def _normalize_text(value: Any) -> str:
        return " ".join(str(value or "").strip().split())

    @classmethod
    def _normalize_state(cls, value: Any) -> str:
        normalized = cls._normalize_text(value).lower()
        return re.sub(r"[\s-]+", "_", normalized)

    @classmethod
    def _contains_unknown(cls, value: Any) -> bool:
        stack = [value]
        while stack:
            item = stack.pop()
            if isinstance(item, str) and cls._normalize_state(item) in {"unknown", "todo"}:
                return True
            if isinstance(item, list):
                stack.extend(item)
            elif isinstance(item, dict):
                stack.extend(item.values())
        return False

    @staticmethod
    def _json_depth(value: Any) -> int:
        """计算 JSON 深度但不依赖 Python 递归栈。"""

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


def parse_as_of(value: str) -> datetime:
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as error:
        raise argparse.ArgumentTypeError(f"无效 --as-of: {value}") from error
    if parsed.tzinfo is None:
        raise argparse.ArgumentTypeError("--as-of 必须包含 timezone offset")
    return parsed


def emit(diagnostics: Iterable[Diagnostic], output_format: str, as_of: datetime) -> int:
    items = list(diagnostics)
    if output_format == "json":
        print(json.dumps({
            "as_of": as_of.isoformat(),
            "diagnostics": [item.__dict__ for item in items],
            "structural_result": "fail" if any(item.severity == "error" for item in items) else "pass",
            "authority_note": "结构校验不表示 Product、Architecture、Quality、Gate、合并或发布已获批准。",
        }, ensure_ascii=False, indent=2, sort_keys=True))
    else:
        for item in items:
            print(f"{item.severity.upper()} {item.code} {item.path}: {item.message}")
        if not items:
            print("PASS KOS2000 结构满足已配置规则")
        print("NOTE 结构校验不表示 Product、Architecture、Quality、Gate、合并或发布已获批准。")
    return 1 if any(item.severity == "error" for item in items) else 0


def main() -> int:
    parser = argparse.ArgumentParser(description="只读校验 KOS 2.2 records")
    parser.add_argument("project_root", type=Path)
    parser.add_argument("--as-of", required=True, type=parse_as_of)
    parser.add_argument("--format", choices=("text", "json"), default="text")
    arguments = parser.parse_args()
    root = arguments.project_root.resolve()
    if not root.is_dir():
        parser.error(f"project_root 不存在: {root}")
    validator = Validator(root, arguments.as_of)
    return emit(validator.validate(), arguments.format, arguments.as_of)


if __name__ == "__main__":
    sys.exit(main())
