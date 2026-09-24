#!/usr/bin/env python3
"""Validate and classify a KOS release-evidence Envelope.

This is a standalone, read-only reference evaluator for the optional
``kos.release-evidence`` contract. It deliberately does not read project
state, execute project commands, contact a service, or create authority.
Exit code 0 means only that the input Envelope is structurally valid; the
derived classification is data returned on stdout.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import stat
import sys
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Mapping


CONTRACT_NAME = "kos.release-evidence"
CONTRACT_VERSION = {"major": 1, "minor": 0}
EVALUATOR_VERSION = "1.0.0"
MAX_INPUT_BYTES = 2 * 1024 * 1024
MAX_OBSERVATIONS = 1000
MAX_CLAIMS = 200
MAX_IDENTITY_PROPERTIES = 64
MAX_STRING_LENGTH = 1024
MAX_IDENTITY_KEY_LENGTH = 64
OUTCOMES = {"pass", "fail", "inconclusive", "not-run"}
DELIVERY_RELATIONS = {"same-head", "ahead", "divergent", "unknown"}
DERIVED_STATUSES = {"current-proof", "comparator", "pending", "none"}
CLAIM_STATES = {"pass", "missing", "stale", "blocked", "non-comparable"}
IDENTITY_KEY = re.compile(r"^[A-Za-z][A-Za-z0-9_.-]*$")
RECORD_ID = re.compile(r"^[A-Z][A-Z0-9_.-]+$")
UNKNOWN_VALUES = {"UNKNOWN", "TODO", "TBD"}
ALLOWED_SYSTEM_PARENT_SYMLINKS = {
    Path("/var"): Path("/private/var"),
    Path("/tmp"): Path("/private/tmp"),
}

TOP_LEVEL_REQUIRED = {
    "contract",
    "contract_version",
    "record_id",
    "candidate",
    "policy",
    "observations",
    "provenance",
    "delivery",
    "final_validation",
}
TOP_LEVEL_ALLOWED = TOP_LEVEL_REQUIRED | {"promotion"}
CANDIDATE_REQUIRED = {
    "candidate_id",
    "artifact_identity",
    "context_identity",
    "artifact_or_input_ref",
    "environment_ref",
    "comparison_basis",
    "profile_ref",
    "final_tree_digest",
    "candidate_head",
}
POLICY_REQUIRED = {
    "required_claim_bindings",
    "max_age_days",
    "require_baseline_for_first_target",
    "require_previous_target_for_subsequent",
    "previous_receipt_identity_keys",
}
CLAIM_BINDING_REQUIRED = {"claim_ref", "coverage_ref"}
OBSERVATION_REQUIRED = {
    "observation_id",
    "claim_ref",
    "observation_outcome",
    "observed_at",
    "evidence_ref",
    "environment_ref",
    "artifact_or_input_ref",
    "coverage_ref",
    "comparison_basis",
    "freshness",
    "candidate_id",
    "artifact_identity",
    "context_identity",
}
FRESHNESS_REQUIRED = {"observed_at"}
PROVENANCE_REQUIRED = {"producer_ref", "created_at", "source_ref"}
DELIVERY_REQUIRED = {
    "observed_at",
    "candidate_id",
    "artifact_identity",
    "context_identity",
    "profile_ref",
    "local_head",
    "published_head",
    "hosted_ci_run_ref",
    "hosted_ci_head",
    "hosted_ci_result",
    "pr_state",
    "comparison_basis",
    "relation",
}
FINAL_VALIDATION_REQUIRED = {
    "observed_at",
    "candidate_id",
    "artifact_identity",
    "context_identity",
    "profile_ref",
    "final_tree_digest",
    "checker_ref",
    "checker_version",
    "scope",
    "comparison_baseline",
    "exit_code",
    "result",
    "output_ref",
}
PROMOTION_REQUIRED = {
    "source_stage",
    "target_stage",
    "target_sequence",
    "target_binding",
    "baseline",
    "previous_target_receipt",
}
TARGET_BINDING_REQUIRED = {
    "candidate_id",
    "artifact_identity",
    "context_identity",
    "profile_ref",
    "contract_version",
}
BASELINE_REQUIRED = {
    "verification_ref",
    "reason",
    "candidate_id",
    "artifact_identity",
    "context_identity",
    "source_stage",
    "target_stage",
    "profile_ref",
    "contract_version",
}
PREVIOUS_RECEIPT_REQUIRED = {
    "receipt_ref",
    "candidate_id",
    "artifact_identity",
    "context_identity",
    "source_stage",
    "target_stage",
    "profile_ref",
    "contract_version",
}


class ContractValidationError(ValueError):
    """Raised when an input Envelope violates the standalone contract."""


@dataclass(frozen=True)
class Evaluation:
    """Stable derived output; none of these fields is an authorization."""

    record_id: str
    evaluated_at: datetime
    derived_status: str
    claim_status: Mapping[str, str]
    matched_observation_ids: tuple[str, ...]
    reasons: tuple[str, ...]

    def as_dict(self) -> dict[str, Any]:
        return {
            "contract": CONTRACT_NAME,
            "contract_version": CONTRACT_VERSION,
            "evaluator_version": EVALUATOR_VERSION,
            "record_id": self.record_id,
            "evaluated_at": self.evaluated_at.isoformat(),
            "derived_status": self.derived_status,
            "claim_status": dict(sorted(self.claim_status.items())),
            "matched_observation_ids": list(self.matched_observation_ids),
            "reasons": list(self.reasons),
        }


def _path(path: str, key: str) -> str:
    return f"{path}.{key}" if path else key


def _expect_object(value: Any, path: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ContractValidationError(f"{path} must be an object")
    return value


def _check_keys(value: Mapping[str, Any], required: set[str], allowed: set[str], path: str) -> None:
    missing = sorted(required - set(value))
    unknown = sorted(set(value) - allowed)
    if missing:
        raise ContractValidationError(f"{path} missing required keys: {', '.join(missing)}")
    if unknown:
        raise ContractValidationError(f"{path} has unknown keys: {', '.join(unknown)}")


def _string(value: Any, path: str, *, max_length: int = MAX_STRING_LENGTH) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ContractValidationError(f"{path} must be a non-empty string")
    if len(value) > max_length:
        raise ContractValidationError(f"{path} exceeds the {max_length}-character limit")
    return value


def _string_list(
    value: Any,
    path: str,
    *,
    min_items: int = 0,
    max_items: int | None = None,
    item_max_length: int = MAX_STRING_LENGTH,
) -> list[str]:
    if not isinstance(value, list) or len(value) < min_items:
        raise ContractValidationError(f"{path} must be a string array with at least {min_items} item(s)")
    if max_items is not None and len(value) > max_items:
        raise ContractValidationError(f"{path} exceeds the {max_items}-item limit")
    result = [
        _string(item, f"{path}[{index}]", max_length=item_max_length)
        for index, item in enumerate(value)
    ]
    if len(set(result)) != len(result):
        raise ContractValidationError(f"{path} must not contain duplicate values")
    return result


def _iso_datetime(value: Any, path: str) -> datetime:
    timestamp = _string(value, path, max_length=128)
    normalized = f"{timestamp[:-1]}+00:00" if timestamp.endswith("Z") else timestamp
    try:
        parsed = datetime.fromisoformat(normalized)
    except ValueError as error:
        raise ContractValidationError(f"{path} must be ISO-8601") from error
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ContractValidationError(f"{path} must include an explicit timezone")
    return parsed


def _is_unknown(value: str) -> bool:
    return value.strip().upper() in UNKNOWN_VALUES


def _resolved(value: str) -> bool:
    return bool(value.strip()) and not _is_unknown(value)


def _contains_unknown(identity: Mapping[str, str]) -> bool:
    return any(_is_unknown(value) for value in identity.values())


def _identity_map(value: Any, path: str) -> dict[str, str]:
    identity = _expect_object(value, path)
    if not identity:
        raise ContractValidationError(f"{path} must not be empty")
    if len(identity) > MAX_IDENTITY_PROPERTIES:
        raise ContractValidationError(f"{path} exceeds the {MAX_IDENTITY_PROPERTIES}-property limit")
    result: dict[str, str] = {}
    for key, item in identity.items():
        if not isinstance(key, str) or len(key) > MAX_IDENTITY_KEY_LENGTH or not IDENTITY_KEY.fullmatch(key):
            raise ContractValidationError(f"{path} has invalid identity key: {key!r}")
        result[key] = _string(item, _path(path, key))
    return result


def _validate_version(value: Any, path: str) -> None:
    version = _expect_object(value, path)
    _check_keys(version, {"major", "minor"}, {"major", "minor"}, path)
    if type(version["major"]) is not int or type(version["minor"]) is not int:
        raise ContractValidationError(f"{path}.major and {path}.minor must be integers")
    if version["major"] != CONTRACT_VERSION["major"] or version["minor"] != CONTRACT_VERSION["minor"]:
        raise ContractValidationError(f"{path} must be {CONTRACT_VERSION}")


def _validate_candidate(value: Any) -> None:
    candidate = _expect_object(value, "candidate")
    _check_keys(candidate, CANDIDATE_REQUIRED, CANDIDATE_REQUIRED, "candidate")
    _string(candidate["candidate_id"], "candidate.candidate_id")
    _identity_map(candidate["artifact_identity"], "candidate.artifact_identity")
    _identity_map(candidate["context_identity"], "candidate.context_identity")
    for key in (
        "artifact_or_input_ref",
        "environment_ref",
        "comparison_basis",
        "profile_ref",
        "final_tree_digest",
        "candidate_head",
    ):
        _string(candidate[key], f"candidate.{key}")


def _validate_policy(value: Any) -> None:
    policy = _expect_object(value, "policy")
    _check_keys(policy, POLICY_REQUIRED, POLICY_REQUIRED, "policy")
    bindings = policy["required_claim_bindings"]
    if not isinstance(bindings, list) or not bindings:
        raise ContractValidationError("policy.required_claim_bindings must be a non-empty array")
    if len(bindings) > MAX_CLAIMS:
        raise ContractValidationError(f"policy.required_claim_bindings exceeds the {MAX_CLAIMS}-item limit")
    claim_refs: set[str] = set()
    for index, raw_binding in enumerate(bindings):
        path = f"policy.required_claim_bindings[{index}]"
        binding = _expect_object(raw_binding, path)
        _check_keys(binding, CLAIM_BINDING_REQUIRED, CLAIM_BINDING_REQUIRED, path)
        claim_ref = _string(binding["claim_ref"], _path(path, "claim_ref"))
        coverage_ref = _string(binding["coverage_ref"], _path(path, "coverage_ref"))
        if _is_unknown(claim_ref) or _is_unknown(coverage_ref):
            raise ContractValidationError(f"{path} must not contain UNKNOWN")
        if claim_ref in claim_refs:
            raise ContractValidationError(f"duplicate required claim_ref: {claim_ref}")
        claim_refs.add(claim_ref)
    max_age = policy["max_age_days"]
    if type(max_age) is not int or not 0 <= max_age <= 3650:
        raise ContractValidationError("policy.max_age_days must be an integer from 0 through 3650")
    for key in ("require_baseline_for_first_target", "require_previous_target_for_subsequent"):
        if not isinstance(policy[key], bool):
            raise ContractValidationError(f"policy.{key} must be a boolean")
    _string_list(
        policy["previous_receipt_identity_keys"],
        "policy.previous_receipt_identity_keys",
        max_items=MAX_IDENTITY_PROPERTIES,
        item_max_length=MAX_IDENTITY_KEY_LENGTH,
    )
    for index, key in enumerate(policy["previous_receipt_identity_keys"]):
        if not IDENTITY_KEY.fullmatch(key):
            raise ContractValidationError(f"policy.previous_receipt_identity_keys[{index}] is not an identity key")


def _validate_freshness(value: Any, observed_at: datetime, path: str) -> None:
    freshness = _expect_object(value, path)
    _check_keys(freshness, FRESHNESS_REQUIRED, FRESHNESS_REQUIRED | {"valid_until"}, path)
    freshness_observed_at = _iso_datetime(freshness["observed_at"], _path(path, "observed_at"))
    if freshness_observed_at != observed_at:
        raise ContractValidationError(f"{path}.observed_at must equal observation.observed_at")
    if "valid_until" in freshness:
        valid_until = _iso_datetime(freshness["valid_until"], _path(path, "valid_until"))
        if valid_until < observed_at:
            raise ContractValidationError(f"{path}.valid_until must not precede observed_at")


def _validate_observations(value: Any) -> None:
    if not isinstance(value, list) or not value:
        raise ContractValidationError("observations must be a non-empty array")
    if len(value) > MAX_OBSERVATIONS:
        raise ContractValidationError(f"observations exceeds the {MAX_OBSERVATIONS}-item limit")
    observation_ids: set[str] = set()
    for index, raw_observation in enumerate(value):
        path = f"observations[{index}]"
        observation = _expect_object(raw_observation, path)
        _check_keys(observation, OBSERVATION_REQUIRED, OBSERVATION_REQUIRED, path)
        observation_id = _string(observation["observation_id"], _path(path, "observation_id"))
        if observation_id in observation_ids:
            raise ContractValidationError(f"duplicate observation_id: {observation_id}")
        observation_ids.add(observation_id)
        _string(observation["claim_ref"], _path(path, "claim_ref"))
        outcome = observation["observation_outcome"]
        if not isinstance(outcome, str) or outcome not in OUTCOMES:
            raise ContractValidationError(f"{path}.observation_outcome must be one of {sorted(OUTCOMES)}")
        observed_at = _iso_datetime(observation["observed_at"], _path(path, "observed_at"))
        evidence_ref = _string(observation["evidence_ref"], _path(path, "evidence_ref"))
        if outcome != "not-run" and _is_unknown(evidence_ref):
            raise ContractValidationError(f"{path}.evidence_ref may be UNKNOWN only for not-run")
        for key in (
            "environment_ref",
            "artifact_or_input_ref",
            "coverage_ref",
            "comparison_basis",
            "candidate_id",
        ):
            _string(observation[key], _path(path, key))
        _identity_map(observation["artifact_identity"], _path(path, "artifact_identity"))
        _identity_map(observation["context_identity"], _path(path, "context_identity"))
        _validate_freshness(observation["freshness"], observed_at, _path(path, "freshness"))


def _validate_provenance(value: Any) -> None:
    provenance = _expect_object(value, "provenance")
    _check_keys(provenance, PROVENANCE_REQUIRED, PROVENANCE_REQUIRED | {"content_digest"}, "provenance")
    _string(provenance["producer_ref"], "provenance.producer_ref")
    _iso_datetime(provenance["created_at"], "provenance.created_at")
    _string(provenance["source_ref"], "provenance.source_ref")
    if "content_digest" in provenance:
        digest = _string(provenance["content_digest"], "provenance.content_digest")
        if not re.fullmatch(r"[0-9a-fA-F]{64}", digest):
            raise ContractValidationError("provenance.content_digest must be 64 hexadecimal characters")


def _validate_delivery(value: Any) -> None:
    delivery = _expect_object(value, "delivery")
    _check_keys(delivery, DELIVERY_REQUIRED, DELIVERY_REQUIRED, "delivery")
    _iso_datetime(delivery["observed_at"], "delivery.observed_at")
    _string(delivery["candidate_id"], "delivery.candidate_id")
    _identity_map(delivery["artifact_identity"], "delivery.artifact_identity")
    _identity_map(delivery["context_identity"], "delivery.context_identity")
    for key in (
        "profile_ref",
        "local_head",
        "published_head",
        "hosted_ci_run_ref",
        "hosted_ci_head",
        "pr_state",
        "comparison_basis",
    ):
        _string(delivery[key], f"delivery.{key}")
    if not isinstance(delivery["hosted_ci_result"], str) or delivery["hosted_ci_result"] not in OUTCOMES:
        raise ContractValidationError("delivery.hosted_ci_result must be a supported outcome")
    if not isinstance(delivery["relation"], str) or delivery["relation"] not in DELIVERY_RELATIONS:
        raise ContractValidationError("delivery.relation must be a supported delivery relation")


def _validate_final_validation(value: Any) -> None:
    final_validation = _expect_object(value, "final_validation")
    _check_keys(final_validation, FINAL_VALIDATION_REQUIRED, FINAL_VALIDATION_REQUIRED, "final_validation")
    _iso_datetime(final_validation["observed_at"], "final_validation.observed_at")
    _string(final_validation["candidate_id"], "final_validation.candidate_id")
    _identity_map(final_validation["artifact_identity"], "final_validation.artifact_identity")
    _identity_map(final_validation["context_identity"], "final_validation.context_identity")
    for key in (
        "profile_ref",
        "final_tree_digest",
        "checker_ref",
        "checker_version",
        "scope",
        "comparison_baseline",
        "output_ref",
    ):
        _string(final_validation[key], f"final_validation.{key}")
    exit_code = final_validation["exit_code"]
    if type(exit_code) is not int or not 0 <= exit_code <= 255:
        raise ContractValidationError("final_validation.exit_code must be an integer from 0 through 255")
    if not isinstance(final_validation["result"], str) or final_validation["result"] not in OUTCOMES:
        raise ContractValidationError("final_validation.result must be a supported outcome")
    if final_validation["result"] != "not-run" and _is_unknown(final_validation["output_ref"]):
        raise ContractValidationError("final_validation.output_ref may be UNKNOWN only for not-run")


def _validate_target_binding(value: Any, path: str) -> None:
    target = _expect_object(value, path)
    _check_keys(target, TARGET_BINDING_REQUIRED, TARGET_BINDING_REQUIRED, path)
    _string(target["candidate_id"], _path(path, "candidate_id"))
    _identity_map(target["artifact_identity"], _path(path, "artifact_identity"))
    _identity_map(target["context_identity"], _path(path, "context_identity"))
    _string(target["profile_ref"], _path(path, "profile_ref"))
    _validate_version(target["contract_version"], _path(path, "contract_version"))


def _validate_baseline(value: Any, path: str) -> None:
    baseline = _expect_object(value, path)
    _check_keys(baseline, BASELINE_REQUIRED, BASELINE_REQUIRED, path)
    for key in ("verification_ref", "reason", "candidate_id", "source_stage", "target_stage", "profile_ref"):
        _string(baseline[key], _path(path, key))
    _identity_map(baseline["artifact_identity"], _path(path, "artifact_identity"))
    _identity_map(baseline["context_identity"], _path(path, "context_identity"))
    _validate_version(baseline["contract_version"], _path(path, "contract_version"))


def _validate_previous_receipt(value: Any, path: str) -> None:
    receipt = _expect_object(value, path)
    _check_keys(receipt, PREVIOUS_RECEIPT_REQUIRED, PREVIOUS_RECEIPT_REQUIRED, path)
    for key in ("receipt_ref", "candidate_id", "source_stage", "target_stage", "profile_ref"):
        _string(receipt[key], _path(path, key))
    _identity_map(receipt["artifact_identity"], _path(path, "artifact_identity"))
    _identity_map(receipt["context_identity"], _path(path, "context_identity"))
    _validate_version(receipt["contract_version"], _path(path, "contract_version"))


def _validate_promotion(value: Any) -> None:
    promotion = _expect_object(value, "promotion")
    _check_keys(promotion, PROMOTION_REQUIRED, PROMOTION_REQUIRED, "promotion")
    _string(promotion["source_stage"], "promotion.source_stage")
    _string(promotion["target_stage"], "promotion.target_stage")
    if not isinstance(promotion["target_sequence"], str) or promotion["target_sequence"] not in {"first", "subsequent"}:
        raise ContractValidationError("promotion.target_sequence must be first or subsequent")
    target_binding = promotion["target_binding"]
    if target_binding is not None:
        _validate_target_binding(target_binding, "promotion.target_binding")
    baseline = promotion["baseline"]
    if baseline is not None:
        _validate_baseline(baseline, "promotion.baseline")
    previous_receipt = promotion["previous_target_receipt"]
    if previous_receipt is not None:
        _validate_previous_receipt(previous_receipt, "promotion.previous_target_receipt")


def validate_payload(payload: Any) -> None:
    """Validate the standalone contract without requiring third-party packages."""

    envelope = _expect_object(payload, "Envelope")
    _check_keys(envelope, TOP_LEVEL_REQUIRED, TOP_LEVEL_ALLOWED, "Envelope")
    if envelope["contract"] != CONTRACT_NAME:
        raise ContractValidationError(f"contract must be {CONTRACT_NAME!r}")
    _validate_version(envelope["contract_version"], "contract_version")
    record_id = _string(envelope["record_id"], "record_id")
    if not RECORD_ID.fullmatch(record_id) or _is_unknown(record_id):
        raise ContractValidationError("record_id must be a resolved KOS record identifier")
    _validate_candidate(envelope["candidate"])
    _validate_policy(envelope["policy"])
    _validate_observations(envelope["observations"])
    _validate_provenance(envelope["provenance"])
    _validate_delivery(envelope["delivery"])
    _validate_final_validation(envelope["final_validation"])
    if "promotion" in envelope:
        _validate_promotion(envelope["promotion"])


def _as_of_datetime(value: datetime | str) -> datetime:
    if isinstance(value, datetime):
        parsed = value
        if parsed.tzinfo is None or parsed.utcoffset() is None:
            raise ContractValidationError("as_of must include an explicit timezone")
        return parsed
    return _iso_datetime(value, "as_of")


def _time_result(observed_at: str, as_of: datetime, max_age_days: int, label: str) -> tuple[str, str]:
    observed = _iso_datetime(observed_at, f"{label}.observed_at")
    age = as_of - observed
    if age.total_seconds() < 0:
        return "future", f"{label} is newer than evaluator as-of"
    if age > timedelta(days=max_age_days):
        return "stale", f"{label} exceeds freshness window of {max_age_days} day(s)"
    return "fresh", ""


def _freshness_result(observation: Mapping[str, Any], as_of: datetime, max_age_days: int) -> tuple[str, str]:
    state, reason = _time_result(observation["observed_at"], as_of, max_age_days, "observation")
    if state != "fresh":
        return state, reason
    valid_until = observation["freshness"].get("valid_until")
    if valid_until is not None and as_of > _iso_datetime(valid_until, "observation.freshness.valid_until"):
        return "stale", "observation is past valid_until"
    return "fresh", ""


def _binding_mismatch(
    observation: Mapping[str, Any],
    candidate: Mapping[str, Any],
    expected_coverage: Mapping[str, str],
) -> str | None:
    for label, value in (
        ("candidate.candidate_id", candidate["candidate_id"]),
        ("observation.candidate_id", observation["candidate_id"]),
        ("candidate.environment_ref", candidate["environment_ref"]),
        ("candidate.artifact_or_input_ref", candidate["artifact_or_input_ref"]),
        ("candidate.comparison_basis", candidate["comparison_basis"]),
        ("candidate.profile_ref", candidate["profile_ref"]),
        ("candidate.final_tree_digest", candidate["final_tree_digest"]),
        ("observation.environment_ref", observation["environment_ref"]),
        ("observation.artifact_or_input_ref", observation["artifact_or_input_ref"]),
        ("observation.coverage_ref", observation["coverage_ref"]),
        ("observation.comparison_basis", observation["comparison_basis"]),
    ):
        if not _resolved(value):
            return f"{label} is unresolved"
    if _contains_unknown(candidate["artifact_identity"]) or _contains_unknown(candidate["context_identity"]):
        return "candidate identity/context contains UNKNOWN"
    if _contains_unknown(observation["artifact_identity"]) or _contains_unknown(observation["context_identity"]):
        return "observation identity/context contains UNKNOWN"
    if _is_unknown(observation["claim_ref"]):
        return "observation claim_ref is unresolved"
    if observation["candidate_id"] != candidate["candidate_id"]:
        return "candidate_id mismatch"
    if observation["artifact_identity"] != candidate["artifact_identity"]:
        return "artifact_identity mismatch"
    if observation["context_identity"] != candidate["context_identity"]:
        return "context_identity mismatch"
    if observation["environment_ref"] != candidate["environment_ref"]:
        return "environment_ref mismatch"
    if observation["artifact_or_input_ref"] != candidate["artifact_or_input_ref"]:
        return "artifact_or_input_ref mismatch"
    if observation["comparison_basis"] != candidate["comparison_basis"]:
        return "comparison_basis mismatch"
    if observation["coverage_ref"] != expected_coverage[observation["claim_ref"]]:
        return "coverage_ref mismatch"
    return None


def _candidate_binding_reasons(candidate: Mapping[str, Any]) -> list[str]:
    reasons: list[str] = []
    for key in (
        "candidate_id",
        "artifact_or_input_ref",
        "environment_ref",
        "comparison_basis",
        "profile_ref",
        "final_tree_digest",
        "candidate_head",
    ):
        if not _resolved(candidate[key]):
            reasons.append(f"candidate.{key} is unresolved")
    if _contains_unknown(candidate["artifact_identity"]):
        reasons.append("candidate artifact identity contains UNKNOWN")
    if _contains_unknown(candidate["context_identity"]):
        reasons.append("candidate context identity contains UNKNOWN")
    return reasons


def _receipt_binding_reasons(
    receipt: Mapping[str, Any],
    candidate: Mapping[str, Any],
    promotion: Mapping[str, Any],
    policy: Mapping[str, Any],
) -> list[str]:
    reasons: list[str] = []
    for key in ("receipt_ref", "candidate_id", "source_stage", "target_stage", "profile_ref"):
        if not _resolved(receipt[key]):
            reasons.append(f"previous target receipt {key} is unresolved")
    if _contains_unknown(receipt["artifact_identity"]):
        reasons.append("previous target receipt artifact identity contains UNKNOWN")
    if _contains_unknown(receipt["context_identity"]):
        reasons.append("previous target receipt context identity contains UNKNOWN")
    if receipt["candidate_id"] == candidate["candidate_id"]:
        reasons.append("previous target receipt must reference a different candidate")
    if receipt["source_stage"] != promotion["source_stage"]:
        reasons.append("previous target receipt source_stage mismatch")
    if receipt["target_stage"] != promotion["target_stage"]:
        reasons.append("previous target receipt target_stage mismatch")
    if receipt["profile_ref"] != candidate["profile_ref"]:
        reasons.append("previous target receipt profile_ref mismatch")
    if receipt["context_identity"] != candidate["context_identity"]:
        reasons.append("previous target receipt context_identity mismatch")
    if receipt["contract_version"] != CONTRACT_VERSION:
        reasons.append("previous target receipt contract_version mismatch")
    for key in policy["previous_receipt_identity_keys"]:
        if key not in candidate["artifact_identity"]:
            reasons.append(f"candidate artifact identity lacks required history key: {key}")
        if key not in receipt["artifact_identity"]:
            reasons.append(f"previous target receipt lacks required history key: {key}")
        elif key in candidate["artifact_identity"] and (
            _is_unknown(candidate["artifact_identity"][key])
            or _is_unknown(receipt["artifact_identity"][key])
        ):
            reasons.append(f"history key contains UNKNOWN: {key}")
    return reasons


def _target_binding_reasons(
    target: Mapping[str, Any] | None,
    candidate: Mapping[str, Any],
) -> list[str]:
    if target is None:
        return ["promotion target binding is not bound"]
    reasons: list[str] = []
    if not _resolved(target["candidate_id"]):
        reasons.append("promotion target candidate_id is unresolved")
    if not _resolved(target["profile_ref"]):
        reasons.append("promotion target profile_ref is unresolved")
    if _contains_unknown(target["artifact_identity"]):
        reasons.append("promotion target artifact identity contains UNKNOWN")
    if _contains_unknown(target["context_identity"]):
        reasons.append("promotion target context identity contains UNKNOWN")
    if target["candidate_id"] != candidate["candidate_id"]:
        reasons.append("promotion target candidate_id does not match candidate.candidate_id")
    if target["artifact_identity"] != candidate["artifact_identity"]:
        reasons.append("promotion target artifact_identity does not match candidate")
    if target["context_identity"] != candidate["context_identity"]:
        reasons.append("promotion target context_identity does not match candidate")
    if target["profile_ref"] != candidate["profile_ref"]:
        reasons.append("promotion target profile_ref does not match candidate")
    if target["contract_version"] != CONTRACT_VERSION:
        reasons.append("promotion target contract_version mismatch")
    return reasons


def _baseline_binding_reasons(
    baseline: Mapping[str, Any] | None,
    candidate: Mapping[str, Any],
    promotion: Mapping[str, Any],
) -> list[str]:
    if baseline is None:
        return ["first target-stage candidate requires a verified baseline"]
    reasons: list[str] = []
    for key in ("verification_ref", "reason", "candidate_id", "source_stage", "target_stage", "profile_ref"):
        if not _resolved(baseline[key]):
            reasons.append(f"promotion baseline {key} is unresolved")
    if _contains_unknown(baseline["artifact_identity"]):
        reasons.append("promotion baseline artifact identity contains UNKNOWN")
    if _contains_unknown(baseline["context_identity"]):
        reasons.append("promotion baseline context identity contains UNKNOWN")
    if baseline["candidate_id"] != candidate["candidate_id"]:
        reasons.append("promotion baseline candidate_id mismatch")
    if baseline["artifact_identity"] != candidate["artifact_identity"]:
        reasons.append("promotion baseline artifact_identity mismatch")
    if baseline["context_identity"] != candidate["context_identity"]:
        reasons.append("promotion baseline context_identity mismatch")
    if baseline["source_stage"] != promotion["source_stage"]:
        reasons.append("promotion baseline source_stage mismatch")
    if baseline["target_stage"] != promotion["target_stage"]:
        reasons.append("promotion baseline target_stage mismatch")
    if baseline["profile_ref"] != candidate["profile_ref"]:
        reasons.append("promotion baseline profile_ref mismatch")
    if baseline["contract_version"] != CONTRACT_VERSION:
        reasons.append("promotion baseline contract_version mismatch")
    return reasons


def _promotion_result(
    envelope: Mapping[str, Any],
    candidate: Mapping[str, Any],
) -> tuple[str | None, list[str]]:
    promotion = envelope.get("promotion")
    if promotion is None:
        return None, []

    policy = envelope["policy"]
    target = promotion["target_binding"]
    target_reasons = _target_binding_reasons(target, candidate)
    target_unbound = target is None
    sequence = promotion["target_sequence"]
    reasons = list(target_reasons)
    for key in ("source_stage", "target_stage"):
        if not _resolved(promotion[key]):
            reasons.append(f"promotion.{key} is unresolved")

    if sequence == "first":
        if promotion["previous_target_receipt"] is not None:
            reasons.append("first target-stage candidate must not include a previous receipt")
        if policy["require_baseline_for_first_target"]:
            reasons.extend(_baseline_binding_reasons(promotion["baseline"], candidate, promotion))
        elif promotion["baseline"] is not None:
            reasons.extend(_baseline_binding_reasons(promotion["baseline"], candidate, promotion))
    else:
        if promotion["baseline"] is not None:
            reasons.append("subsequent target-stage candidate must not include a first-target baseline")
        previous = promotion["previous_target_receipt"]
        if previous is None:
            if policy["require_previous_target_for_subsequent"]:
                reasons.append("subsequent target-stage candidate requires a previous receipt")
        else:
            reasons.extend(_receipt_binding_reasons(previous, candidate, promotion, policy))

    if target_unbound:
        return "pending", sorted(set(reasons))
    if reasons:
        return "none", sorted(set(reasons))
    return None, []


def _candidate_bound_record(
    value: Mapping[str, Any],
    candidate: Mapping[str, Any],
    label: str,
) -> list[str]:
    reasons: list[str] = []
    for key in ("candidate_id", "profile_ref"):
        if not _resolved(value[key]):
            reasons.append(f"{label}.{key} is unresolved")
    if _contains_unknown(value["artifact_identity"]):
        reasons.append(f"{label}.artifact_identity contains UNKNOWN")
    if _contains_unknown(value["context_identity"]):
        reasons.append(f"{label}.context_identity contains UNKNOWN")
    if value["candidate_id"] != candidate["candidate_id"]:
        reasons.append(f"{label}.candidate_id mismatch")
    if value["artifact_identity"] != candidate["artifact_identity"]:
        reasons.append(f"{label}.artifact_identity mismatch")
    if value["context_identity"] != candidate["context_identity"]:
        reasons.append(f"{label}.context_identity mismatch")
    if value["profile_ref"] != candidate["profile_ref"]:
        reasons.append(f"{label}.profile_ref mismatch")
    return reasons


def _delivery_current(
    delivery: Mapping[str, Any],
    candidate: Mapping[str, Any],
    as_of: datetime,
    max_age_days: int,
) -> tuple[bool, list[str]]:
    reasons = _candidate_bound_record(delivery, candidate, "delivery")
    freshness, freshness_reason = _time_result(delivery["observed_at"], as_of, max_age_days, "delivery")
    if freshness != "fresh":
        reasons.append(freshness_reason)
    if delivery["comparison_basis"] != candidate["comparison_basis"]:
        reasons.append("delivery.comparison_basis mismatch")
    for key in ("local_head", "published_head", "hosted_ci_run_ref", "hosted_ci_head", "pr_state"):
        if not _resolved(delivery[key]):
            reasons.append(f"delivery.{key} is unresolved")
    if delivery["hosted_ci_result"] != "pass":
        reasons.append(f"delivery.hosted_ci_result is {delivery['hosted_ci_result']}")
    if delivery["relation"] != "same-head":
        reasons.append(f"delivery.relation is {delivery['relation']}")
    heads = (delivery["local_head"], delivery["published_head"], delivery["hosted_ci_head"])
    if len(set(heads)) != 1:
        reasons.append("delivery heads are not identical")
    if any(head != candidate["candidate_head"] for head in heads):
        reasons.append("delivery heads do not match candidate.candidate_head")
    return not reasons, sorted(set(reasons))


def _final_validation_current(
    final_validation: Mapping[str, Any],
    candidate: Mapping[str, Any],
    as_of: datetime,
    max_age_days: int,
) -> tuple[bool, list[str]]:
    reasons = _candidate_bound_record(final_validation, candidate, "final_validation")
    freshness, freshness_reason = _time_result(
        final_validation["observed_at"], as_of, max_age_days, "final_validation"
    )
    if freshness != "fresh":
        reasons.append(freshness_reason)
    if not _resolved(final_validation["final_tree_digest"]):
        reasons.append("final_validation.final_tree_digest is unresolved")
    elif final_validation["final_tree_digest"] != candidate["final_tree_digest"]:
        reasons.append("final_validation.final_tree_digest mismatch")
    for key in ("checker_ref", "checker_version", "scope", "comparison_baseline"):
        if not _resolved(final_validation[key]):
            reasons.append(f"final_validation.{key} is unresolved")
    if final_validation["result"] != "pass":
        reasons.append(f"final_validation.result is {final_validation['result']}")
    if final_validation["exit_code"] != 0:
        reasons.append(f"final_validation.exit_code is {final_validation['exit_code']}")
    if final_validation["result"] == "pass" and not _resolved(final_validation["output_ref"]):
        reasons.append("final_validation.output_ref is unresolved")
    return not reasons, sorted(set(reasons))


def _provenance_current(
    provenance: Mapping[str, Any],
    as_of: datetime,
    max_age_days: int,
) -> tuple[bool, list[str]]:
    reasons: list[str] = []
    for key in ("producer_ref", "source_ref"):
        if not _resolved(provenance[key]):
            reasons.append(f"provenance.{key} is unresolved")
    if "content_digest" in provenance and not _resolved(provenance["content_digest"]):
        reasons.append("provenance.content_digest is unresolved")
    freshness, freshness_reason = _time_result(provenance["created_at"], as_of, max_age_days, "provenance")
    if freshness != "fresh":
        reasons.append(freshness_reason)
    return not reasons, sorted(set(reasons))


def evaluate(payload: Mapping[str, Any], as_of: datetime | str) -> Evaluation:
    """Return a deterministic derived classification for a valid Envelope."""

    validate_payload(payload)
    evaluated_at = _as_of_datetime(as_of)
    candidate = payload["candidate"]
    policy = payload["policy"]
    claim_bindings = {item["claim_ref"]: item["coverage_ref"] for item in policy["required_claim_bindings"]}
    required_claims = list(claim_bindings)
    observations = payload["observations"]
    claim_observations: dict[str, list[Mapping[str, Any]]] = {claim: [] for claim in required_claims}
    fresh_claim_observations: dict[str, list[Mapping[str, Any]]] = {claim: [] for claim in required_claims}
    future_claim_reasons: dict[str, list[str]] = {claim: [] for claim in required_claims}
    stale_reasons: dict[str, list[str]] = {claim: [] for claim in required_claims}
    non_comparable_claims: set[str] = set()
    matched_ids: list[str] = []
    reasons: list[str] = []
    candidate_reasons = _candidate_binding_reasons(candidate)
    reasons.extend(candidate_reasons)

    for observation in observations:
        claim = observation["claim_ref"]
        if claim not in claim_observations:
            continue
        mismatch = _binding_mismatch(observation, candidate, claim_bindings)
        if mismatch is not None:
            non_comparable_claims.add(claim)
            reasons.append(f"{observation['observation_id']}: {mismatch}")
            continue
        matched_ids.append(observation["observation_id"])
        claim_observations[claim].append(observation)
        freshness, freshness_reason = _freshness_result(observation, evaluated_at, policy["max_age_days"])
        if freshness == "fresh":
            fresh_claim_observations[claim].append(observation)
        elif freshness == "future":
            future_claim_reasons[claim].append(f"{observation['observation_id']}: {freshness_reason}")
        else:
            stale_reasons[claim].append(f"{observation['observation_id']}: {freshness_reason}")

    claim_status: dict[str, str] = {}
    for claim in required_claims:
        current = claim_observations[claim]
        fresh = fresh_claim_observations[claim]
        if future_claim_reasons[claim]:
            claim_status[claim] = "blocked"
            reasons.extend(future_claim_reasons[claim])
            continue
        if not current:
            claim_status[claim] = "non-comparable" if claim in non_comparable_claims else "missing"
            continue
        if not fresh:
            claim_status[claim] = "stale" if stale_reasons[claim] else "blocked"
            reasons.extend(stale_reasons[claim])
            continue
        outcomes = {observation["observation_outcome"] for observation in fresh}
        if outcomes == {"pass"}:
            claim_status[claim] = "pass"
        else:
            claim_status[claim] = "blocked"
            reasons.append(f"claim {claim}: comparable fresh observations include non-pass outcome(s): {sorted(outcomes)}")

    evidence_is_current = all(claim_status[claim] == "pass" for claim in required_claims)
    delivery_is_current, delivery_reasons = _delivery_current(
        payload["delivery"], candidate, evaluated_at, policy["max_age_days"]
    )
    final_validation_is_current, final_validation_reasons = _final_validation_current(
        payload["final_validation"], candidate, evaluated_at, policy["max_age_days"]
    )
    provenance_is_current, provenance_reasons = _provenance_current(
        payload["provenance"], evaluated_at, policy["max_age_days"]
    )
    reasons.extend(delivery_reasons)
    reasons.extend(final_validation_reasons)
    reasons.extend(provenance_reasons)
    proof_is_current = (
        evidence_is_current
        and not candidate_reasons
        and delivery_is_current
        and final_validation_is_current
        and provenance_is_current
    )

    promotion_status, promotion_reasons = _promotion_result(payload, candidate)
    reasons.extend(promotion_reasons)

    if promotion_status == "pending":
        derived_status = "pending"
    elif promotion_status == "none":
        derived_status = "none"
    elif proof_is_current:
        derived_status = "current-proof"
    elif candidate_reasons:
        derived_status = "none"
    elif all(state == "non-comparable" for state in claim_status.values()):
        derived_status = "comparator"
    else:
        derived_status = "none"

    if not proof_is_current and derived_status == "none":
        missing_claims = [claim for claim, state in claim_status.items() if state != "pass"]
        if missing_claims:
            reasons.append(f"current proof requires pass for every required claim: {', '.join(missing_claims)}")
    if derived_status == "comparator":
        reasons.append("observations do not bind the current candidate")
    if not reasons and derived_status == "current-proof":
        reasons.append("all required claims and final candidate receipts are fresh, comparable passes")

    return Evaluation(
        record_id=payload["record_id"],
        evaluated_at=evaluated_at,
        derived_status=derived_status,
        claim_status=claim_status,
        matched_observation_ids=tuple(sorted(matched_ids)),
        reasons=tuple(sorted(set(reasons))),
    )


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("envelope", type=Path, help="JSON release-evidence Envelope to read")
    parser.add_argument("--as-of", required=True, help="ISO-8601 evaluation time with timezone")
    return parser


def _reject_json_constant(value: str) -> None:
    raise ValueError(f"JSON constant is not allowed: {value}")


def _reject_duplicate_json_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON object key: {key}")
        result[key] = value
    return result


def _read_bounded_file(path: Path) -> bytes:
    """Read one regular file with a bounded descriptor-based read.

    The final component is opened with O_NOFOLLOW where available and all
    reads are bounded. Parent symlinks are rejected before opening; the
    descriptor check prevents a FIFO/device from being read as JSON.
    """

    absolute = path.absolute()
    try:
        if absolute.is_symlink():
            raise ContractValidationError("Envelope path must not be a symlink")
    except OSError as error:
        raise ContractValidationError(f"unable to inspect Envelope path: {error}") from error
    for parent in absolute.parents:
        try:
            if parent.is_symlink():
                resolved_parent = parent.resolve(strict=False)
                if ALLOWED_SYSTEM_PARENT_SYMLINKS.get(parent) != resolved_parent:
                    raise ContractValidationError("Envelope parent path must not contain a symlink")
        except OSError as error:
            raise ContractValidationError(f"unable to inspect Envelope parent path: {error}") from error

    flags = os.O_RDONLY | getattr(os, "O_CLOEXEC", 0) | getattr(os, "O_NOFOLLOW", 0)
    # O_NONBLOCK keeps a named pipe from blocking before fstat can reject it.
    flags |= getattr(os, "O_NONBLOCK", 0)
    try:
        descriptor = os.open(absolute, flags)
    except OSError as error:
        raise ContractValidationError(f"unable to open Envelope safely: {error}") from error
    try:
        file_stat = os.fstat(descriptor)
        if not stat.S_ISREG(file_stat.st_mode):
            raise ContractValidationError("Envelope path must identify a regular file")
        content = bytearray()
        while len(content) <= MAX_INPUT_BYTES:
            chunk = os.read(descriptor, min(64 * 1024, MAX_INPUT_BYTES + 1 - len(content)))
            if not chunk:
                break
            content.extend(chunk)
            if len(content) > MAX_INPUT_BYTES:
                raise ContractValidationError(f"Envelope exceeds the {MAX_INPUT_BYTES}-byte limit")
        return bytes(content)
    except OSError as error:
        raise ContractValidationError(f"unable to read Envelope safely: {error}") from error
    finally:
        os.close(descriptor)


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        raw_payload = _read_bounded_file(args.envelope)
        payload = json.loads(
            raw_payload.decode("utf-8"),
            parse_constant=_reject_json_constant,
            object_pairs_hook=_reject_duplicate_json_keys,
        )
        result = evaluate(payload, args.as_of)
    except (OSError, UnicodeError, ValueError, RecursionError, MemoryError) as error:
        print(f"invalid release-evidence Envelope: {error}", file=sys.stderr)
        return 2
    print(json.dumps(result.as_dict(), ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
