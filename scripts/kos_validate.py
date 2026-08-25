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
PROFILE_KEYS = {
    "version",
    "project",
    "record_envelopes",
    "claims",
    "environments",
    "gate_policies",
    "legacy_exemptions",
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
        try:
            self.profile = json.loads(profile_path.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, json.JSONDecodeError) as error:
            self.add("KOS2002", ".kos/project.json", f"v2 Profile 无法解析: {error}", structural=True)
            return
        if not isinstance(self.profile, dict):
            self.add("KOS2003", ".kos/project.json", "Profile 根节点必须是 object", structural=True)
            return
        self.mode = str(self.profile.get("record_envelopes", {}).get("mode", "required"))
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
        if major != SUPPORTED_SCHEMA_MAJOR or not isinstance(minor, int) or minor > SUPPORTED_SCHEMA_MINOR:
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
        if not self._required_object(limits, {"max_records", "max_envelope_bytes", "max_json_depth"}, path, "KOS2022"):
            return
        self._reject_unknown_keys(limits, {"max_records", "max_envelope_bytes", "max_json_depth"}, path, "KOS2022", structural=True)
        limit_ranges = {
            "max_records": (1, 10000),
            "max_envelope_bytes": (256, 1048576),
            "max_json_depth": (2, 64),
        }
        for key, (minimum, maximum) in limit_ranges.items():
            value = limits.get(key)
            if not isinstance(value, int) or not minimum <= value <= maximum:
                self.add("KOS2023", path, f"{key} 必须位于 {minimum}...{maximum}", structural=True)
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
        candidates: set[Path] = set()
        for root_value in roots:
            root = self._safe_project_path(root_value, ".kos/project.json", "KOS2101")
            if root is None or not root.exists():
                self.add("KOS2102", str(root_value), "record root 不存在")
                continue
            for path in root.rglob("*.md"):
                relative = path.relative_to(self.root).as_posix()
                if not any(fnmatch.fnmatch(relative, pattern) for pattern in include):
                    continue
                if any(fnmatch.fnmatch(relative, pattern) for pattern in exclude):
                    continue
                candidates.add(path)
        for path in sorted(candidates):
            relative = path.relative_to(self.root).as_posix()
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
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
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
        except json.JSONDecodeError as error:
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
            if key in {"Lifecycle", "Current Phase"}:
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
                major, minor = schema.get("major"), schema.get("minor")
                if major != SUPPORTED_SCHEMA_MAJOR or not isinstance(minor, int) or minor > SUPPORTED_SCHEMA_MINOR:
                    self.add("KOS2213", path, f"不支持 record schema {major}.{minor}")
            if not RECORD_ID.fullmatch(str(envelope.get("record_id", ""))):
                self.add("KOS2214", path, "record_id 格式无效")
            if record.record_type not in RECORD_TYPES:
                self.add("KOS2215", path, f"未知 record_type: {record.record_type}")
                continue
            if not isinstance(envelope.get("title"), str) or not envelope.get("title", "").strip():
                self.add("KOS2216", path, "title 不得为空")
            self._parse_time(envelope.get("updated_at"), path, "KOS2217")
            triggers = envelope.get("revalidation_triggers")
            if not isinstance(triggers, list) or not all(isinstance(value, str) and value for value in triggers):
                self.add("KOS2218", path, "revalidation_triggers 必须为非空字符串 array")
            if self._contains_unknown(envelope):
                self.add("KOS2219", path, "machine-readable 必填状态不得含 UNKNOWN")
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
        responsibilities = envelope.get("responsibilities")
        if not self._required_object(responsibilities, RESPONSIBILITIES, path, "KOS2233"):
            return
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

    def _validate_gate(self, record: Record) -> None:
        payload, path = record.envelope.get("gate"), record.relative_path
        required = {
            "class", "owner", "evidence_reviewer", "close_authority",
            "risk_acceptance_authority", "required_evidence_refs", "substitution"
        }
        if not self._required_object(payload, required, path, "KOS2250"):
            return
        if payload.get("class") not in GATE_CLASSES:
            self.add("KOS2251", path, f"未知 Gate class: {payload.get('class')}")
        substitution = payload.get("substitution")
        if not isinstance(substitution, dict) or substitution.get("mode") not in {"none", "authorized"}:
            self.add("KOS2252", path, "substitution.mode 必须为 none 或 authorized")
        elif substitution.get("mode") == "authorized" and not substitution.get("authorization_ref"):
            self.add("KOS2253", path, "authorized substitution 必须引用 authorization_ref")
        elif substitution.get("mode") == "authorized":
            policy = self.gate_policies.get(str(substitution.get("profile_policy_ref", "")))
            if not policy or policy.get("class") != payload.get("class") or policy.get("substitution") != "explicit":
                self.add("KOS2253", path, "authorized substitution 必须引用同类 explicit Profile policy")
        status = self._normalize_state(record.envelope.get("status"))
        evidence_refs = payload.get("required_evidence_refs")
        if not isinstance(evidence_refs, list):
            self.add("KOS2254", path, "required_evidence_refs 必须为 array")
            evidence_refs = []
        if status in {"passed", "closed"} and not evidence_refs:
            self.add("KOS2255", path, f"{status} Gate 必须引用 Evidence/Review")
        if status == "closed" and not payload.get("closure_decision_ref"):
            self.add("KOS2256", path, "closed Gate 必须引用独立 closure Decision")
        if status == "accepted_risk":
            if not payload.get("risk_decision_ref") or not payload.get("risk_expires_at"):
                self.add("KOS2257", path, "accepted_risk 必须引用 Risk Decision 和 expiry")
            expires = self._parse_time(payload.get("risk_expires_at"), path, "KOS2258")
            if expires and expires <= self.as_of:
                self.add("KOS2259", path, "accepted risk 已过期")
            policy = self.gate_policies.get(str(payload.get("profile_risk_policy_ref", "")))
            if not policy or policy.get("class") != payload.get("class") or policy.get("risk_acceptance") != "explicit":
                self.add("KOS2260", path, "风险接受必须引用同类 explicit Profile policy")

    def _validate_evidence(self, record: Record) -> None:
        payload, path = record.envelope.get("evidence"), record.relative_path
        required = {
            "provenance", "environment_id", "assignment_ref", "coverage",
            "observed_at", "artifact_bindings", "permits_claim_ids", "prohibits_claim_ids"
        }
        if not self._required_object(payload, required, path, "KOS2270"):
            return
        if payload.get("provenance") not in PROVENANCE:
            self.add("KOS2271", path, f"未知 evidence provenance: {payload.get('provenance')}")
        if payload.get("coverage") not in COVERAGE:
            self.add("KOS2272", path, f"未知 evidence coverage: {payload.get('coverage')}")
        if payload.get("environment_id") not in self.environment_ids:
            self.add("KOS2273", path, f"未注册 environment_id: {payload.get('environment_id')}")
        self._parse_time(payload.get("observed_at"), path, "KOS2274")
        if payload.get("valid_until"):
            valid_until = self._parse_time(payload.get("valid_until"), path, "KOS2275")
            if valid_until and valid_until <= self.as_of:
                self.add("KOS2276", path, "Evidence 已过期")
        bindings = payload.get("artifact_bindings")
        if not isinstance(bindings, list) or not bindings:
            self.add("KOS2277", path, "Evidence 必须绑定至少一个 artifact")
        for claim_key in ("permits_claim_ids", "prohibits_claim_ids"):
            values = payload.get(claim_key)
            if not isinstance(values, list):
                self.add("KOS2278", path, f"{claim_key} 必须为 array")
                continue
            for claim in values:
                if claim not in self.claim_ids:
                    self.add("KOS2279", path, f"未注册 claim ID: {claim}")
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
        self._parse_time(payload.get("issued_at"), path, "KOS2291")
        if payload.get("expires_at"):
            expires = self._parse_time(payload.get("expires_at"), path, "KOS2292")
            if expires and expires <= self.as_of and self._normalize_state(record.envelope.get("status")) == "active":
                self.add("KOS2293", path, "active Authorization 已过期")
        if payload.get("consumption_state") not in {"unconsumed", "consumed", "not_applicable"}:
            self.add("KOS2294", path, "consumption_state 无效")

    def _validate_review(self, record: Record) -> None:
        payload, path = record.envelope.get("review"), record.relative_path
        required = {"assignment_ref", "reviewer_ref", "frozen_inputs", "conclusion", "findings"}
        if not self._required_object(payload, required, path, "KOS2300"):
            return
        if not isinstance(payload.get("frozen_inputs"), list) or not payload["frozen_inputs"]:
            self.add("KOS2301", path, "Review 必须绑定 frozen_inputs")
        findings = payload.get("findings")
        if not isinstance(findings, list):
            self.add("KOS2302", path, "findings 必须为 array")
            return
        for index, finding in enumerate(findings):
            finding_path = f"{path}#finding[{index}]"
            required_finding = {"id", "severity", "owner", "disposition", "evidence_ref"}
            if not self._required_object(finding, required_finding, finding_path, "KOS2303"):
                continue
            severity = finding.get("severity")
            disposition = str(finding.get("disposition", ""))
            if severity not in {"P0", "P1", "P2", "P3"}:
                self.add("KOS2304", finding_path, f"未知 severity: {severity}")
            if disposition == "fix":
                if not finding.get("fix_commit") or finding.get("rereview_status") != "closed":
                    self.add("KOS2305", finding_path, "fix 必须绑定 fix_commit 且 re-review closed")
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
        if payload.get("expires_at"):
            expires = self._parse_time(payload.get("expires_at"), path, "KOS2311")
            if expires and expires <= self.as_of and self._normalize_state(record.envelope.get("status")) in {"recorded", "accepted"}:
                self.add("KOS2312", path, "当前 Decision 已过期")

    def _validate_relationships(self) -> None:
        for record in self.records:
            envelope, path = record.envelope, record.relative_path
            for parent in envelope.get("parent_refs", []):
                self._require_ref(parent, path, None, "KOS2401")
            for auth_ref in envelope.get("authorization_refs", []):
                self._require_ref(auth_ref, path, "authorization", "KOS2402")
            if envelope.get("decision_source"):
                self._safe_project_path(str(envelope["decision_source"]), path, "KOS2403", require_file=True)
            if record.record_type == "gate" and isinstance(envelope.get("gate"), dict):
                gate = envelope["gate"]
                for evidence_ref in gate.get("required_evidence_refs", []):
                    self._require_ref(evidence_ref, path, {"evidence", "review"}, "KOS2404")
                for key in ("closure_decision_ref", "risk_decision_ref"):
                    if gate.get(key):
                        self._require_ref(gate[key], path, {"decision", "authorization"}, "KOS2405")
                closure = self.by_id.get(str(gate.get("closure_decision_ref", "")))
                if closure and self._authority_role(closure) != gate.get("close_authority"):
                    self.add("KOS2411", path, "closure Decision authority 与 Gate close_authority 不一致")
                risk = self.by_id.get(str(gate.get("risk_decision_ref", "")))
                if risk and self._authority_role(risk) != gate.get("risk_acceptance_authority"):
                    self.add("KOS2412", path, "risk Decision authority 与 Gate risk_acceptance_authority 不一致")
                substitution = gate.get("substitution", {})
                if substitution.get("authorization_ref"):
                    self._require_ref(substitution["authorization_ref"], path, "authorization", "KOS2406")
            if record.record_type == "evidence" and isinstance(envelope.get("evidence"), dict):
                assignment_ref = envelope["evidence"].get("assignment_ref")
                self._require_ref(assignment_ref, path, "assignment", "KOS2407")
                assignment = self.by_id.get(str(assignment_ref))
                if assignment:
                    responsibilities = assignment.envelope.get("responsibilities", {})
                    provenance = envelope["evidence"].get("provenance")
                    if provenance == "quality_reverified" and envelope["evidence"].get("reviewer_ref") != responsibilities.get("quality_reviewer"):
                        self.add("KOS2413", path, "Evidence reviewer_ref 与 Assignment quality_reviewer 不一致")
                    if provenance == "device_attested" and envelope["evidence"].get("operator_ref") not in {
                        responsibilities.get("environment_executor"), responsibilities.get("human_dependency")
                    }:
                        self.add("KOS2414", path, "Evidence operator_ref 未绑定 Assignment operator/human dependency")
            if record.record_type == "review" and isinstance(envelope.get("review"), dict):
                assignment_ref = envelope["review"].get("assignment_ref")
                self._require_ref(assignment_ref, path, "assignment", "KOS2415")
                assignment = self.by_id.get(str(assignment_ref))
                if assignment:
                    responsibilities = assignment.envelope.get("responsibilities", {})
                    reviewer = envelope["review"].get("reviewer_ref")
                    if reviewer not in {responsibilities.get("architecture_reviewer"), responsibilities.get("quality_reviewer")}:
                        self.add("KOS2416", path, "Review reviewer_ref 未绑定 Assignment reviewer")
                    if reviewer == responsibilities.get("executor"):
                        self.add("KOS2417", path, "Review reviewer 与 Executor 不独立")
                for finding in envelope["review"].get("findings", []):
                    if not isinstance(finding, dict):
                        continue
                    disposition = str(finding.get("disposition", ""))
                    if disposition.startswith("tech_debt:"):
                        self._require_ref(disposition.removeprefix("tech_debt:"), path, "tech_debt", "KOS2408")
                    if finding.get("risk_decision_ref"):
                        self._require_ref(finding["risk_decision_ref"], path, {"decision", "authorization"}, "KOS2409")
        self._detect_parent_cycles()

    def _detect_parent_cycles(self) -> None:
        visiting: set[str] = set()
        visited: set[str] = set()

        def visit(record_id: str, trail: list[str]) -> None:
            if record_id in visiting:
                self.add("KOS2410", self.by_id[record_id].relative_path, f"parent cycle: {' -> '.join(trail + [record_id])}")
                return
            if record_id in visited or record_id not in self.by_id:
                return
            visiting.add(record_id)
            record = self.by_id[record_id]
            for parent in record.envelope.get("parent_refs", []):
                visit(parent, trail + [record_id])
            visiting.remove(record_id)
            visited.add(record_id)

        for record_id in sorted(self.by_id):
            visit(record_id, [])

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
        if isinstance(value, str):
            return cls._normalize_state(value) in {"unknown", "todo"}
        if isinstance(value, list):
            return any(cls._contains_unknown(item) for item in value)
        if isinstance(value, dict):
            return any(cls._contains_unknown(item) for item in value.values())
        return False

    @classmethod
    def _json_depth(cls, value: Any) -> int:
        if isinstance(value, dict):
            return 1 + max((cls._json_depth(item) for item in value.values()), default=0)
        if isinstance(value, list):
            return 1 + max((cls._json_depth(item) for item in value), default=0)
        return 1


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
