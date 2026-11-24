#!/usr/bin/env python3
"""KOS relay routing decision tool (F07).

Read-only: computes a routing suggestion (the next executor/role) and a
handoff text from a versioned relay-profile plus a finished report. It never
writes files, never mutates state, and never launches agents. Machine
matching is strictly string/alias normalization; the tool does NOT certify
that different names are different humans (independence is a human/process
claim, surfaced via non_claims).

Usage:
    kos_relay_check.py --profile ABS --report ABS --tier NAME --roots ABS
                       [--attestation ABS]

relay-profile format (version 1, no free-form keys):
    {
        "version": 1,
        "tiers": {"<tier>": {"allowed_next": ["<role>", ...],
                             "require_roles": ["<role>", ...]}},
        "status_map": {"<WORD>": "pass" | "fail" | "blocked" | "unknown"},
        "identity_source": "declared-only" | "attested",
        "exclusion_policy": {"aliases": {"<canonical>": ["<alias>", ...]}},
        "selection": "deterministic-order" | "forbid",
        "unknown_exit": 1 | 2,
        "participants": ["<name>", ...]          (optional)
    }

Report contract:
    First non-empty line: status word; looked up in status_map, never guessed.
    Second non-empty line: identity line; the actor name is the leading text
    before the first "(" / "（" / ";" / "；" / "," separator.

Identity attestation (required when identity_source is "attested"):
    {"version": 1, "kind": "identity-attestation",
     "report_sha256": "<64 hex>", "actor": "<name>",
     "attested_by": "<name>", "method": "<non-empty string>"}
    The tool validates structure and binding only; a well-formed attestation
    never upgrades a self-declaration into a verified remote fact.

Selection semantics:
    * Candidates follow the profile's allowed_next order for the current tier.
    * Every participant (profile participants plus the report actor) is
      excluded together with its whole alias group; cross-group name
      conflicts are ambiguous_identity and never PASS.
    * require_roles of the tier must be present in the participant set.
    * Zero candidates -> no_candidate (exit 1); more than one candidate with
      selection=forbid -> multi_candidate_forbid (exit 1).
    * Unknown tier -> profile_incomplete (exit 64). fail/blocked/unknown
      report statuses never auto-select a next executor.

All input paths must be absolute and under a trusted root from --roots;
reading goes through kos_path_safety fd-based primitives (symlink and
traversal rejected, regular files only). No OS-specific constants here.

Output: single versioned JSON to stdout, diagnostics to stderr.
Exit codes: 0 = PASS (suggestion produced); 1 = FAIL (no selection);
        profile's unknown_exit for UNKNOWN outcomes; 2 = input integrity
        errors; 64 = profile schema/usage errors (profile_incomplete).
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from typing import Any

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import kos_path_safety as kps  # noqa: E402

TOOL = "kos_relay_check"
PROFILE_VERSION = 1
STATUS_VALUES = ("pass", "fail", "blocked", "unknown")
IDENTITY_SOURCES = ("declared-only", "attested")
SELECTION_MODES = ("deterministic-order", "forbid")
ALLOWED_PROFILE_KEYS = (
    "version",
    "tiers",
    "status_map",
    "identity_source",
    "exclusion_policy",
    "selection",
    "unknown_exit",
    "participants",
)
ACTOR_SPLIT_RE = re.compile(r"[（(;；,，]")


class ProfileError(kps.PathSafetyError):
    """Profile schema violation or missing mapping (usage error, exit 64)."""


# ---------------------------------------------------------------------------
# Output helpers
# ---------------------------------------------------------------------------

NON_CLAIMS: dict[str, str] = {
    "runtime_identity": "UNKNOWN",
    "independence": "UNKNOWN",
    "human_auth": "UNKNOWN",
    "identity_independence": "UNKNOWN (names are matched as strings only; "
    "different names are never certified to be different people)",
    "identity_source": "self-declared unless attested; attestation is "
    "structure+binding validation, never a remote-fact proof",
}


def emit(result: dict[str, Any], items: list[kps.CheckItem], status: str) -> str:
    output = {
        "version": 1,
        "tool": TOOL,
        "status": status,
        "result": result,
        "items": [item.to_dict() for item in items],
        "non_claims": dict(NON_CLAIMS),
    }
    return json.dumps(output, ensure_ascii=False, sort_keys=True)


def emit_error(result: dict[str, Any], message: str) -> str:
    return emit(result, [kps.CheckItem(id="input:integrity", status="ERROR", reason=message)], "ERROR")


# ---------------------------------------------------------------------------
# Profile parsing (strict schema, no free-form JSON)
# ---------------------------------------------------------------------------

def parse_profile(data: Any) -> dict[str, Any]:
    """Validate relay-profile structure; raise ProfileError on any violation."""
    if not isinstance(data, dict):
        raise ProfileError("relay-profile must be a JSON object")
    if data.get("version") != PROFILE_VERSION:
        raise ProfileError(f"unsupported relay-profile version: {data.get('version')!r}")
    unknown = sorted(set(data) - set(ALLOWED_PROFILE_KEYS))
    if unknown:
        raise ProfileError(f"unknown relay-profile keys: {unknown}")

    tiers = data.get("tiers")
    if not isinstance(tiers, dict) or not tiers:
        raise ProfileError("tiers must be a non-empty object")
    for tier, spec in tiers.items():
        if not isinstance(tier, str) or not tier:
            raise ProfileError("tier names must be non-empty strings")
        if not isinstance(spec, dict):
            raise ProfileError(f"tier {tier!r} must be an object")
        if set(spec) != {"allowed_next", "require_roles"}:
            raise ProfileError(
                f"tier {tier!r} must contain exactly allowed_next and require_roles"
            )
        for key in ("allowed_next", "require_roles"):
            roles = spec[key]
            if not isinstance(roles, list):
                raise ProfileError(f"tier {tier!r} {key} must be a list")
            for role in roles:
                if not isinstance(role, str) or not role:
                    raise ProfileError(f"tier {tier!r} {key} roles must be non-empty strings")
            if len(set(roles)) != len(roles):
                raise ProfileError(f"tier {tier!r} {key} contains duplicates")

    status_map = data.get("status_map")
    if not isinstance(status_map, dict) or not status_map:
        raise ProfileError("status_map must be a non-empty object")
    for word, mapped in status_map.items():
        if not isinstance(word, str) or not word:
            raise ProfileError("status_map keys must be non-empty strings")
        if mapped not in STATUS_VALUES:
            raise ProfileError(f"status_map {word!r} maps to {mapped!r}, not one of {STATUS_VALUES}")

    if data.get("identity_source") not in IDENTITY_SOURCES:
        raise ProfileError(
            f"identity_source must be one of {IDENTITY_SOURCES}: {data.get('identity_source')!r}"
        )

    exclusion_policy = data.get("exclusion_policy")
    if not isinstance(exclusion_policy, dict) or set(exclusion_policy) != {"aliases"}:
        raise ProfileError("exclusion_policy must be an object with exactly key 'aliases'")
    aliases = exclusion_policy["aliases"]
    if not isinstance(aliases, dict):
        raise ProfileError("exclusion_policy.aliases must be an object")
    for canonical, group in aliases.items():
        if not isinstance(canonical, str) or not canonical:
            raise ProfileError("exclusion_policy.aliases keys must be non-empty strings")
        if not isinstance(group, list):
            raise ProfileError(f"alias group {canonical!r} must be a list")
        for alias in group:
            if not isinstance(alias, str) or not alias:
                raise ProfileError(f"alias group {canonical!r} entries must be non-empty strings")
        if len(set(group)) != len(group):
            raise ProfileError(f"alias group {canonical!r} contains duplicates")

    if data.get("selection") not in SELECTION_MODES:
        raise ProfileError(
            f"selection must be one of {SELECTION_MODES}: {data.get('selection')!r}"
        )

    unknown_exit = data.get("unknown_exit")
    if unknown_exit not in (1, 2) or isinstance(unknown_exit, bool):
        raise ProfileError(f"unknown_exit must be 1 or 2: {unknown_exit!r}")

    participants = data.get("participants", [])
    if not isinstance(participants, list):
        raise ProfileError("participants must be a list")
    for name in participants:
        if not isinstance(name, str) or not name:
            raise ProfileError("participants entries must be non-empty strings")
    if len(set(participants)) != len(participants):
        raise ProfileError("participants contains duplicates")

    return data


# ---------------------------------------------------------------------------
# Report parsing
# ---------------------------------------------------------------------------

def extract_status_word(text: str) -> str:
    """First whitespace-delimited token of the first non-empty line."""
    for line in text.splitlines():
        stripped = line.strip()
        if stripped:
            return stripped.split()[0]
    return ""


def extract_actor(text: str) -> str:
    """Actor name: leading text of the second non-empty line before the
    first parenthesis/semicolon/comma separator. Empty when absent."""
    non_empty = [line.strip() for line in text.splitlines() if line.strip()]
    if len(non_empty) < 2:
        return ""
    identity_line = non_empty[1]
    head = ACTOR_SPLIT_RE.split(identity_line, maxsplit=1)[0].strip()
    return head


# ---------------------------------------------------------------------------
# Machine matching layer (string/alias normalization only)
# ---------------------------------------------------------------------------

def normalize(name: str) -> str:
    return name.strip().casefold()


def alias_groups(profile: dict[str, Any]) -> dict[str, tuple[str, ...]]:
    """canonical -> tuple of all member strings (canonical + aliases)."""
    groups: dict[str, tuple[str, ...]] = {}
    for canonical, group in profile["exclusion_policy"]["aliases"].items():
        groups[canonical] = tuple([canonical, *group])
    return groups


def resolve_groups(name: str, groups: dict[str, tuple[str, ...]]) -> list[str]:
    """Groups whose member strings normalize-match the given name."""
    needle = normalize(name)
    matched = []
    for canonical, members in groups.items():
        if any(normalize(m) == needle for m in members):
            matched.append(canonical)
    return matched


def excluded_names(
    participant_names: list[str],
    groups: dict[str, tuple[str, ...]],
) -> set[str]:
    """Normalized name set excluded from candidates: every participant plus
    the full member set of each alias group a participant belongs to."""
    excluded: set[str] = set()
    for name in participant_names:
        excluded.add(normalize(name))
        for canonical in resolve_groups(name, groups):
            for member in groups[canonical]:
                excluded.add(normalize(member))
    return excluded


# ---------------------------------------------------------------------------
# Trusted-root file reading (all path safety delegated to kos_path_safety)
# ---------------------------------------------------------------------------

def read_under_roots(abs_path: str, roots: kps.RootsConfig) -> bytes:
    """Read a regular file via fd-based primitives; the path must fall
    strictly under one trusted root. Raises PathSafetyError otherwise."""
    if not os.path.isabs(abs_path):
        raise kps.PathSafetyError(f"path must be absolute: {abs_path}")
    target_abs = os.path.normpath(abs_path)
    for _name, root_path in roots.roots.items():
        if kps.is_path_under_root(root_path, target_abs):
            rel = os.path.relpath(target_abs, root_path)
            components = kps.validate_relative_path(rel)
            root_fd = kps.open_root_fd(root_path)
            try:
                return kps.read_file_bytes(root_fd, components)
            finally:
                try:
                    os.close(root_fd)
                except OSError:
                    pass
    raise kps.PathSafetyError(f"path not under any trusted root: {abs_path}")


def load_json_bytes(raw: bytes, label: str) -> Any:
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise kps.StrictJSONError(f"{label}: not valid UTF-8") from exc
    try:
        return json.loads(text, object_pairs_hook=kps._check_duplicate_keys)
    except json.JSONDecodeError as exc:
        raise kps.StrictJSONError(f"{label}: invalid JSON: {exc}") from exc


def parse_attestation(data: Any) -> dict[str, Any]:
    if not isinstance(data, dict):
        raise ProfileError("attestation must be a JSON object")
    if data.get("version") != PROFILE_VERSION:
        raise ProfileError(f"unsupported attestation version: {data.get('version')!r}")
    if set(data) != {
        "version",
        "kind",
        "report_sha256",
        "actor",
        "attested_by",
        "method",
    }:
        raise ProfileError(
            "attestation keys must be exactly version/kind/report_sha256/"
            "actor/attested_by/method"
        )
    if data["kind"] != "identity-attestation":
        raise ProfileError(f"unexpected attestation kind: {data['kind']!r}")
    if not kps.sha256_hex_is_valid(data["report_sha256"]):
        raise ProfileError("attestation report_sha256 must be a 64-hex SHA-256")
    for key in ("actor", "attested_by", "method"):
        if not isinstance(data[key], str) or not data[key]:
            raise ProfileError(f"attestation {key} must be a non-empty string")
    return data


# ---------------------------------------------------------------------------
# Core decision
# ---------------------------------------------------------------------------

def decide(
    profile: dict[str, Any],
    report_text: str,
    tier: str,
    attestation: dict[str, Any] | None,
    report_sha256: str,
) -> tuple[str, list[kps.CheckItem], dict[str, Any]]:
    """Return (overall_status, items, result). overall_status is one of
    PASS / FAIL / UNKNOWN; ERROR is reserved for integrity failures handled
    by the caller."""
    items: list[kps.CheckItem] = []
    result: dict[str, Any] = {
        "tier": tier,
        "report_status": None,
        "identity": {
            "declared": None,
            "resolved_groups": [],
            "source": None,
            "attested": False,
        },
        "participants": list(profile.get("participants", [])),
        "excluded": [],
        "candidates": [],
        "suggestion": None,
        "handoff": None,
        "reasons": [],
    }
    unknown_exit = profile["unknown_exit"]

    # -- status machine ----------------------------------------------------
    status_word = extract_status_word(report_text)
    if not status_word:
        result["reasons"].append("missing_status_word")
        items.append(kps.CheckItem(id="status_line:present", status="UNKNOWN",
                                   reason="first non-empty line has no status word"))
        return "UNKNOWN", items, result

    mapped = profile["status_map"].get(status_word)
    if mapped is None:
        result["reasons"].append("unmapped_status")
        result["report_status"] = "unmapped"
        items.append(kps.CheckItem(id="status_line:mapped", status="UNKNOWN",
                                   reason=f"status word {status_word!r} not in status_map"))
        return "UNKNOWN", items, result

    result["report_status"] = mapped
    result["report_status_word"] = status_word
    items.append(kps.CheckItem(id="status_line:mapped", status="MATCH",
                               reason=f"{status_word!r} -> {mapped}"))

    if mapped != "pass":
        result["reasons"].append(f"report_status_{mapped}_no_selection")
        items.append(kps.CheckItem(id="routing:not_pass", status="MISMATCH",
                                   reason=f"report status {mapped}: no automatic "
                                          "next-executor selection"))
        return "FAIL", items, result

    # -- identity: machine matching layer ----------------------------------
    actor = extract_actor(report_text)
    result["identity"]["declared"] = actor or None
    if not actor:
        result["reasons"].append("identity_missing")
        items.append(kps.CheckItem(id="identity:present", status="UNKNOWN",
                                   reason="second non-empty line carries no actor name"))
        return "UNKNOWN", items, result

    groups = alias_groups(profile)
    actor_groups = resolve_groups(actor, groups)
    result["identity"]["resolved_groups"] = actor_groups

    participant_names = list(profile.get("participants", [])) + [actor]
    for name in participant_names:
        if len(resolve_groups(name, groups)) > 1:
            result["reasons"].append("ambiguous_identity")
            items.append(kps.CheckItem(id="identity:unambiguous", status="MISMATCH",
                                       reason=f"name {name!r} matches multiple "
                                              "alias groups"))
            return "FAIL", items, result

    result["identity"]["source"] = "attested" if attestation is not None else "self-declared"
    items.append(kps.CheckItem(id="identity:unambiguous", status="MATCH",
                               reason="actor resolves to at most one alias group"))

    if profile["identity_source"] == "attested":
        if attestation is None:
            result["reasons"].append("attested_missing")
            items.append(kps.CheckItem(id="identity:attested_binding", status="UNKNOWN",
                                       reason="identity_source is attested but no "
                                              "attestation was provided"))
            return "UNKNOWN", items, result
        # structural + binding validation (never a remote-fact proof)
        if attestation["report_sha256"] != report_sha256 or attestation["actor"] != actor:
            result["reasons"].append("attestation_mismatch")
            items.append(kps.CheckItem(id="identity:attested_binding", status="MISMATCH",
                                       reason="attestation binding mismatch "
                                              "(report bytes or actor)"))
            return "FAIL", items, result
        result["identity"]["attested"] = True
        result["identity"]["attested_by"] = attestation["attested_by"]
        result["identity"]["attestation_method"] = attestation["method"]
        items.append(kps.CheckItem(id="identity:attested_binding", status="MATCH",
                                   reason="attestation binding consistent "
                                          "(structure only, not a remote-fact proof)"))

    # -- tier completeness (usage error, exit 64 in the caller) -------------
    tiers = profile["tiers"]
    if tier not in tiers:
        result["reasons"].append("profile_incomplete")
        result["error"] = "profile_incomplete"
        items.append(kps.CheckItem(id="tier:defined", status="ERROR",
                                   reason=f"tier {tier!r} missing from profile tiers"))
        return "ERROR", items, result
    items.append(kps.CheckItem(id="tier:defined", status="MATCH", reason=f"tier {tier!r} present"))

    # -- required roles must have participated ------------------------------
    excluded = excluded_names(participant_names, groups)
    result["excluded"] = sorted(excluded)
    for required in tiers[tier]["require_roles"]:
        if normalize(required) not in excluded:
            result["reasons"].append("missing_required_role")
            items.append(kps.CheckItem(id="roles:required_present", status="MISMATCH",
                                       reason=f"required role {required!r} not in "
                                              "participant set"))
            return "FAIL", items, result
    items.append(kps.CheckItem(id="roles:required_present", status="MATCH",
                               reason="all required roles present in participant set"))

    # -- candidate selection -------------------------------------------------
    candidates = [
        role for role in tiers[tier]["allowed_next"]
        if normalize(role) not in excluded
    ]
    result["candidates"] = candidates

    if not candidates:
        result["reasons"].append("no_candidate")
        items.append(kps.CheckItem(id="candidates:selectable", status="MISMATCH",
                                   reason="zero candidates after exclusion"))
        return "FAIL", items, result

    if len(candidates) > 1 and profile["selection"] == "forbid":
        result["reasons"].append("multi_candidate_forbid")
        items.append(kps.CheckItem(id="candidates:selectable", status="MISMATCH",
                                   reason=f"{len(candidates)} candidates with "
                                          "selection=forbid"))
        return "FAIL", items, result

    suggestion = candidates[0]
    result["suggestion"] = suggestion
    result["handoff"] = (
        f"交回：{suggestion}\n"
        f"事项：报告状态 {mapped}，档位 {tier}，按 relay-profile "
        f"(selection={profile['selection']}) 选出下一执行者 {suggestion}"
    )
    items.append(kps.CheckItem(id="candidates:selectable", status="MATCH",
                               reason=f"suggestion {suggestion!r} from "
                                      f"{len(candidates)} candidate(s)"))
    return "PASS", items, result


# ---------------------------------------------------------------------------

def main() -> int:
    parser = argparse.ArgumentParser(
        description="Compute relay routing suggestion (read-only)"
    )
    parser.add_argument("--profile", required=True, type=str)
    parser.add_argument("--report", required=True, type=str)
    parser.add_argument("--tier", required=True, type=str)
    parser.add_argument("--roots", required=True, type=str)
    parser.add_argument("--attestation", required=False, default=None, type=str)
    args = parser.parse_args()

    empty_result: dict[str, Any] = {
        "tier": args.tier,
        "report_status": None,
        "identity": {"declared": None, "resolved_groups": [],
                     "source": None, "attested": False},
        "participants": [],
        "excluded": [],
        "candidates": [],
        "suggestion": None,
        "handoff": None,
        "reasons": [],
    }

    for arg_name in ("profile", "report", "roots"):
        if not os.path.isabs(getattr(args, arg_name)):
            message = f"--{arg_name} must be absolute"
            print(message, file=sys.stderr)
            print(emit_error(empty_result, message), file=sys.stdout)
            return 2
    if args.attestation is not None and not os.path.isabs(args.attestation):
        message = "--attestation must be absolute"
        print(message, file=sys.stderr)
        print(emit_error(empty_result, message), file=sys.stdout)
        return 2

    try:
        kps._check_platform()
    except kps.PathSafetyError as exc:
        print(f"platform check failed: {exc}", file=sys.stderr)
        print(emit_error(empty_result, str(exc)), file=sys.stdout)
        return 2

    try:
        roots = kps.RootsConfig.load(args.roots)
    except (kps.PathSafetyError, kps.StrictJSONError) as exc:
        print(f"roots config error: {exc}", file=sys.stderr)
        print(emit_error(empty_result, str(exc)), file=sys.stdout)
        return 2

    # -- profile -------------------------------------------------------------
    try:
        profile_raw = read_under_roots(args.profile, roots)
        profile = parse_profile(load_json_bytes(profile_raw, "relay-profile"))
    except (kps.PathSafetyError, kps.StrictJSONError, ProfileError) as exc:
        if isinstance(exc, ProfileError):
            print(f"relay-profile error: {exc}", file=sys.stderr)
            result = dict(empty_result)
            result["reasons"] = ["profile_incomplete"]
            result["error"] = "profile_incomplete"
            print(emit(result, [kps.CheckItem(id="profile:schema", status="ERROR",
                                              reason=str(exc))], "ERROR"),
                  file=sys.stdout)
            return 64
        print(f"relay-profile read error: {exc}", file=sys.stderr)
        print(emit_error(empty_result, str(exc)), file=sys.stdout)
        return 2

    # -- report --------------------------------------------------------------
    try:
        report_raw = read_under_roots(args.report, roots)
        report_text = report_raw.decode("utf-8")
    except (kps.PathSafetyError, UnicodeDecodeError) as exc:
        print(f"report read error: {exc}", file=sys.stderr)
        print(emit_error(empty_result, str(exc)), file=sys.stdout)
        return 2
    report_sha256 = kps.sha256_bytes(report_raw)

    # -- attestation ----------------------------------------------------------
    attestation: dict[str, Any] | None = None
    if args.attestation is not None:
        try:
            att_raw = read_under_roots(args.attestation, roots)
            attestation = parse_attestation(load_json_bytes(att_raw, "attestation"))
        except (kps.PathSafetyError, kps.StrictJSONError, ProfileError) as exc:
            print(f"attestation error: {exc}", file=sys.stderr)
            print(emit_error(empty_result, str(exc)), file=sys.stdout)
            return 2

    status, items, result = decide(profile, report_text, args.tier,
                                   attestation, report_sha256)

    if status == "ERROR":
        # profile_incomplete and similar usage errors
        print(emit(result, items, "ERROR"), file=sys.stdout)
        return 64

    print(emit(result, items, status), file=sys.stdout)
    if status == "PASS":
        return 0
    if status == "UNKNOWN":
        return profile["unknown_exit"]
    return 1


if __name__ == "__main__":
    sys.exit(main())
