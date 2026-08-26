#!/usr/bin/env bash
# 只读检查 KOS 采用的最小结构；不会创建、修改或授权任何项目状态。
set -euo pipefail

project_root=${1:-}
if [[ -z "$project_root" || ! -d "$project_root" ]]; then
  echo "用法: bash scripts/validate-kos.sh <project-root>" >&2
  exit 2
fi

required_paths=(
  "AGENTS.md"
  "docs/KNOWLEDGE_INDEX.md"
  "docs/READING_MAPS.md"
  "docs/ACTIVE_WORK.md"
  "docs/assignments"
  "docs/VIRTUAL_ENGINEERING_TEAM.md"
  "docs/DOCUMENTATION_GOVERNANCE.md"
  "docs/kos/UPGRADE_STATUS.md"
)

status=0
for relative_path in "${required_paths[@]}"; do
  if [[ -e "$project_root/$relative_path" ]]; then
    echo "PASS  $relative_path"
  else
    echo "FAIL  missing: $relative_path" >&2
    status=1
  fi
done

legacy_profile="$project_root/.kos/project.yaml"
v2_profile="$project_root/.kos/project.json"
if [[ ! -f "$legacy_profile" && ! -f "$v2_profile" ]]; then
  echo "FAIL  missing: .kos/project.yaml or .kos/project.json" >&2
  status=1
fi

if [[ -f "$legacy_profile" && ! -f "$v2_profile" ]] \
  && rg -n 'TODO|UNKNOWN' "$legacy_profile" >/dev/null; then
  echo "FAIL  project profile still contains TODO or UNKNOWN" >&2
  status=1
fi

required_profile_keys=(
  "upstream_repository"
  "adopted_version"
  "update_owner"
  "last_checked_at"
  "notification_mode"
)
if [[ -f "$legacy_profile" && ! -f "$v2_profile" ]]; then
  for key in "${required_profile_keys[@]}"; do
    if ! rg -n "^[[:space:]]*$key:" "$legacy_profile" >/dev/null; then
      echo "FAIL  project profile missing required key: $key" >&2
      status=1
    fi
  done
fi

h01_run="$project_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md"
h01_manifest="$project_root/docs/HUMAN_OPERATED_EVIDENCE_MANIFEST.md"
if [[ -f "$h01_run" || -f "$h01_manifest" ]]; then
  if [[ ! -f "$h01_run" ]]; then
    echo "FAIL  H-01 frozen manifest requires a run contract" >&2
    status=1
  fi
  if [[ ! -f "$h01_manifest" ]]; then
    echo "FAIL  H-01 run contract requires a separate frozen manifest" >&2
    status=1
  fi

  required_h01_run_markers=(
    "## Authority And Budget"
    "| Round consumption rule |"
    "| Round extension authorizer |"
    "| Round extension authorization ref |"
    "| Round extension new budget |"
    "| Round extension issued at |"
    "## Immutable Run Manifest Reference"
    "| Manifest pointer |"
    "| Manifest ID |"
    "| Manifest version |"
    "| Canonical digest |"
    "## Command Side-effect And Authorization Ledger"
    "## State Machine"
    "## Raw Artifact Privacy And Retention"
    "## Readiness Review"
    "## Structured Receipt"
    '"frozenManifestPointer"'
    '"expectedManifestDigest"'
    '"observedSnapshotPointer"'
    '"observedManifestDigest"'
    '"comparisonStage"'
    '"rawArtifactPointers"'
    "## Invalidation Ledger"
    "## Handoff"
  )
  if [[ -f "$h01_run" ]]; then
    for marker in "${required_h01_run_markers[@]}"; do
      if ! rg -F "$marker" "$h01_run" >/dev/null; then
        echo "FAIL  H-01 run contract missing required marker: $marker" >&2
        status=1
      fi
    done
  fi

  if [[ -f "$h01_manifest" ]]; then
    required_h01_manifest_markers=(
      "## Frozen Manifest"
      '"manifestId"'
      '"canonicalDigest"'
      '"digestScope"'
      '"canonicalization"'
      '"payloads"'
    )
    for marker in "${required_h01_manifest_markers[@]}"; do
      if ! rg -F "$marker" "$h01_manifest" >/dev/null; then
        echo "FAIL  H-01 manifest missing required marker: $marker" >&2
        status=1
      fi
    done

    if [[ -f "$h01_run" ]] && ! python3 - "$h01_run" "$h01_manifest" <<'PY'
import hashlib
import json
import re
import sys
from datetime import datetime
from pathlib import Path


def json_block(path: Path, heading: str) -> dict:
    text = path.read_text(encoding="utf-8")
    pattern = rf"{re.escape(heading)}\s*```json\s*(.*?)\s*```"
    matches = re.findall(pattern, text, flags=re.DOTALL)
    if len(matches) != 1:
        raise ValueError(f"{path}: expected exactly one JSON block after {heading}")
    value = json.loads(matches[0])
    if not isinstance(value, dict):
        raise ValueError(f"{path}: JSON block must be an object")
    return value


UNRESOLVED = re.compile(r"\{\{REQUIRED\}\}|\b(?:TODO|UNKNOWN|TBD)\b")
STANDARD_STATES = {
    "preflight", "frozen", "readiness-reviewed", "human-active", "held",
    "invalidated", "cleanup", "cleanup-failed", "successful-handoff", "failed-handoff",
}
SIDE_EFFECTS = {"read-only", "build", "install", "mutate", "cleanup"}


def require_scalar(value, label: str) -> str:
    if not isinstance(value, str) or not value.strip() or UNRESOLVED.search(value):
        raise ValueError(f"{label} must be resolved non-empty text")
    return value.strip()


def is_missing_authorization(value: str) -> bool:
    normalized = value.strip().lower()
    return re.match(
        r"^(?:none|null|n\s*/?\s*a|pending|not[\s-]+issued|not[\s-]+required)\b",
        normalized,
    ) is not None


def require_reason(value, label: str) -> str:
    reason = require_scalar(value, label)
    if is_missing_authorization(reason):
        raise ValueError(f"{label} must preserve a meaningful failure reason")
    return reason


def require_iso8601(value, label: str) -> str:
    timestamp = require_scalar(value, label)
    try:
        parsed = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
    except ValueError as error:
        raise ValueError(f"{label} must be an ISO-8601 timestamp") from error
    if parsed.utcoffset() is None:
        raise ValueError(f"{label} must include an explicit timezone")
    return timestamp


def parse_iso8601(value, label: str) -> datetime:
    timestamp = require_iso8601(value, label)
    return datetime.fromisoformat(timestamp.replace("Z", "+00:00"))


def require_text(mapping: dict, keys, label: str) -> None:
    for key in keys:
        require_scalar(mapping.get(key), f"{label}.{key}")


def require_table_value(text: str, label: str) -> str:
    pattern = rf"^\|\s*{re.escape(label)}\s*\|\s*(.*?)\s*\|$"
    matches = re.findall(pattern, text, flags=re.MULTILINE)
    if len(matches) != 1:
        raise ValueError(f"run contract requires exactly one table value for {label}")
    return require_scalar(matches[0], f"run table {label}")


def require_labeled_value(text: str, label: str, prefix: str = "- ") -> str:
    pattern = rf"^{re.escape(prefix)}{re.escape(label)}:\s*(.*?)\s*$"
    matches = re.findall(pattern, text, flags=re.MULTILINE)
    if len(matches) != 1:
        raise ValueError(f"run contract requires exactly one value for {label}")
    return require_scalar(matches[0], f"run field {label}")


run_path = Path(sys.argv[1])
run_text = run_path.read_text(encoding="utf-8")
table_values = {}
for field in (
    "Run ID", "Assignment / Product Decision", "Human Dependency",
    "Human round budget", "Current round", "Round consumption rule",
    "Round extension authorizer", "Round extension authorization ref",
    "Round extension new budget", "Round extension issued at", "Stop / Hold owner",
    "Manifest pointer", "Manifest ID", "Manifest version", "Canonical digest", "Frozen at",
    "Supersedes manifest / run", "Minimum collection scope",
    "Redaction before persistence", "Storage location / access roles",
    "Retention deadline", "Deletion owner / deletion proof",
    "Test-environment cleanup boundary",
):
    table_values[field] = require_table_value(run_text, field)
labeled_values = {}
for field in (
    "Allowed transitions", "Invalidation conditions", "Cleanup contract",
    "Failure handoff / reauthorization rule", "Evidence grade",
    "Result / non-claims", "Remaining decision",
):
    labeled_values[field] = require_labeled_value(run_text, field)
labeled_values["Reviewer / date / conclusion"] = require_labeled_value(
    run_text, "Reviewer / date / conclusion", prefix=""
)

ledger_section = re.search(
    r"## Command Side-effect And Authorization Ledger\s*(.*?)(?=\n## )",
    run_text,
    flags=re.DOTALL,
)
if ledger_section is None:
    raise ValueError("run contract command ledger section is missing")
ledger_rows = re.findall(r"^\|\s*\d+\s*\|(.*?)\|$", ledger_section.group(1), flags=re.MULTILINE)
if not ledger_rows:
    raise ValueError("run contract requires at least one atomic command ledger row")
executed_commands = []
executed_operation_ids = set()
for row in ledger_rows:
    cells = [cell.strip() for cell in row.split("|")]
    if len(cells) != 5:
        raise ValueError("each command ledger row requires operation, side effects, state, authorization and invalidation")
    for index, cell in enumerate(cells):
        require_scalar(cell, f"command ledger cell {index + 1}")
    operation, side_effect_text, allowed_state, authorization_ref, invalidates = cells
    if operation in executed_operation_ids:
        raise ValueError(f"command ledger operation identifier must be unique: {operation}")
    executed_operation_ids.add(operation)
    match = re.fullmatch(r"\[\s*([a-z-]+(?:\s*,\s*[a-z-]+)*)\s*\]", side_effect_text)
    if match is None:
        raise ValueError(f"command {operation} has an invalid side-effect set")
    side_effects = {item.strip() for item in match.group(1).split(",")}
    if not side_effects <= SIDE_EFFECTS or ("read-only" in side_effects and len(side_effects) != 1):
        raise ValueError(f"command {operation} has contradictory or unknown side effects")
    if allowed_state not in STANDARD_STATES:
        raise ValueError(f"command {operation} uses a non-standard allowed state")
    if side_effects != {"read-only"} and is_missing_authorization(authorization_ref):
        raise ValueError(f"command {operation} requires an authorization reference")
    if invalidates not in {"yes", "no"}:
        raise ValueError(f"command {operation} must declare invalidation as yes or no")
    post_freeze_states = STANDARD_STATES - {"preflight"}
    if side_effects & {"build", "install"} and allowed_state in post_freeze_states and invalidates != "yes":
        raise ValueError(f"post-freeze build/install command {operation} must invalidate the manifest")
    executed_commands.append((operation, side_effects, allowed_state, invalidates))

run = json_block(run_path, "## Structured Receipt")
required_run = {
    "runId", "schemaVersion", "runState", "terminalReason", "stateHistory", "expectedManifestId",
    "frozenManifestPointer", "expectedManifestDigest", "observedManifestId",
    "observedSnapshotPointer", "observedManifestDigest", "comparisonStage",
    "observedAt", "manifestMatch", "preflightPassed", "humanRoundsUsed",
    "invalidatedSteps", "cleanupPassed", "evidenceGrade", "rawArtifactPointers",
}
if missing := required_run - run.keys():
    raise ValueError(f"run receipt missing keys: {sorted(missing)}")
require_text(run, {
    "runId", "runState", "expectedManifestId", "frozenManifestPointer",
    "expectedManifestDigest", "observedManifestId", "observedSnapshotPointer",
    "observedManifestDigest", "comparisonStage", "observedAt", "evidenceGrade",
}, "run")
if run["schemaVersion"] != 1 or isinstance(run["schemaVersion"], bool):
    raise ValueError("run receipt schemaVersion must be integer 1")
for key in ("manifestMatch", "preflightPassed", "cleanupPassed"):
    if not isinstance(run[key], bool):
        raise ValueError(f"run receipt {key} must be boolean")
if isinstance(run["humanRoundsUsed"], bool) or not isinstance(run["humanRoundsUsed"], int) or run["humanRoundsUsed"] < 0:
    raise ValueError("run receipt humanRoundsUsed must be a non-negative integer")
if not isinstance(run["invalidatedSteps"], list):
    raise ValueError("run receipt invalidatedSteps must be a list")
for index, step in enumerate(run["invalidatedSteps"]):
    require_scalar(step, f"run.invalidatedSteps[{index}]")
if not isinstance(run["rawArtifactPointers"], list) or not run["rawArtifactPointers"]:
    raise ValueError("run receipt rawArtifactPointers must be a non-empty list")
for pointer in run["rawArtifactPointers"]:
    if not isinstance(pointer, dict) or not {"role", "pointer", "digest"} <= pointer.keys():
        raise ValueError("each raw artifact pointer requires role, pointer and digest")
    require_text(pointer, {"role", "pointer", "digest"}, "rawArtifactPointer")

if run["runState"] not in STANDARD_STATES:
    raise ValueError("run receipt runState is not a standard H-01 state")
failure_states = {"held", "invalidated", "cleanup-failed", "failed-handoff"}
if run["runState"] in failure_states:
    require_reason(run["terminalReason"], "run.terminalReason")
elif run["runState"] == "cleanup":
    if run["terminalReason"] is not None:
        require_reason(run["terminalReason"], "run.terminalReason")
elif run["terminalReason"] is not None:
    raise ValueError("non-failure state must not carry terminalReason")

history = run["stateHistory"]
if not isinstance(history, list) or not history:
    raise ValueError("run receipt stateHistory must be a non-empty list")
history_states = []
history_times = []
for index, entry in enumerate(history):
    if not isinstance(entry, dict) or not {"state", "at", "reason"} <= entry.keys():
        raise ValueError("each stateHistory entry requires state, at and reason")
    state = require_scalar(entry["state"], f"run.stateHistory[{index}].state")
    history_times.append(parse_iso8601(entry["at"], f"run.stateHistory[{index}].at"))
    if state not in STANDARD_STATES:
        raise ValueError("stateHistory contains a non-standard state")
    if state in failure_states:
        require_reason(entry["reason"], f"run.stateHistory[{index}].reason")
    elif entry["reason"] is not None:
        raise ValueError("non-failure stateHistory entry must not carry a reason")
    history_states.append(state)
if any(current < previous for previous, current in zip(history_times, history_times[1:])):
    raise ValueError("stateHistory timestamps must be non-decreasing")
if history_states[0] != "preflight" or history_states[-1] != run["runState"]:
    raise ValueError("stateHistory must start at preflight and end at runState")
allowed_transitions = {
    "preflight": {"frozen", "held"},
    "frozen": {"readiness-reviewed", "held", "invalidated"},
    "readiness-reviewed": {"human-active", "held", "invalidated"},
    "human-active": {"human-active", "cleanup", "held", "invalidated"},
    "held": {"cleanup"},
    "invalidated": {"cleanup"},
    "cleanup": {"successful-handoff", "cleanup-failed", "failed-handoff"},
    "cleanup-failed": {"failed-handoff"},
    "successful-handoff": set(),
    "failed-handoff": set(),
}
for previous, current in zip(history_states, history_states[1:]):
    if current not in allowed_transitions[previous]:
        raise ValueError(f"illegal H-01 state transition: {previous} -> {current}")
history_has_failure = any(state in {"held", "invalidated", "cleanup-failed"} for state in history_states)
if run["runState"] == "successful-handoff" and history_has_failure:
    raise ValueError("a failure-path run cannot enter successful-handoff")
if run["runState"] == "cleanup" and history_has_failure and run["terminalReason"] is None:
    raise ValueError("failure-path cleanup must retain terminalReason")
for operation, side_effects, allowed_state, invalidates in executed_commands:
    if allowed_state not in history_states:
        raise ValueError(f"executed command {operation} references a state absent from stateHistory")
    if side_effects & {"build", "install"} and allowed_state != "preflight":
        active_post_freeze_states = {"frozen", "readiness-reviewed", "human-active"}
        if allowed_state not in active_post_freeze_states:
            raise ValueError(f"post-freeze build/install command {operation} executes in a closed state")
        operation_state_index = max(
            index for index, state in enumerate(history_states) if state == allowed_state
        )
        later_invalidation = any(
            state == "invalidated" and index > operation_state_index
            for index, state in enumerate(history_states)
        )
        if (
            invalidates != "yes"
            or not later_invalidation
            or operation not in run["invalidatedSteps"]
        ):
            raise ValueError(f"executed post-freeze build/install command {operation} must invalidate this run")

manifest = json_block(Path(sys.argv[2]), "## Frozen Manifest")
required_manifest = {
    "schemaVersion", "manifestId", "manifestVersion", "canonicalDigest",
    "digestScope", "canonicalization", "frozenAt", "supersedes", "payloads",
}
if missing := required_manifest - manifest.keys():
    raise ValueError(f"manifest missing keys: {sorted(missing)}")
require_text(manifest, {"manifestId", "manifestVersion", "canonicalization", "frozenAt"}, "manifest")
if manifest["schemaVersion"] != 1 or isinstance(manifest["schemaVersion"], bool):
    raise ValueError("manifest schemaVersion must be integer 1")
if manifest["supersedes"] is not None and (
    not isinstance(manifest["supersedes"], str) or not manifest["supersedes"].strip()
):
    raise ValueError("manifest supersedes must be null or non-empty text")
if manifest["supersedes"] is not None:
    require_scalar(manifest["supersedes"], "manifest.supersedes")
digest = manifest["canonicalDigest"]
if not isinstance(digest, dict) or not {"algorithm", "value"} <= digest.keys():
    raise ValueError("manifest canonicalDigest requires algorithm and value")
require_text(digest, {"algorithm", "value"}, "manifest.canonicalDigest")
expected_scope = ["manifestId", "manifestVersion", "frozenAt", "supersedes", "payloads"]
if manifest["digestScope"] != expected_scope:
    raise ValueError("manifest digestScope must use the canonical H-01 v1 field order")
if manifest["canonicalization"] != "utf8-json-sort-keys-compact-v1":
    raise ValueError("manifest canonicalization must be utf8-json-sort-keys-compact-v1")
if digest["algorithm"] != "sha256":
    raise ValueError("manifest canonicalDigest algorithm must be sha256")
payloads = manifest["payloads"]
if not isinstance(payloads, list) or not payloads:
    raise ValueError("manifest payloads must be a non-empty list")
for payload in payloads:
    required_payload = {"role", "identity", "digest", "sizeBytes", "environment"}
    if not isinstance(payload, dict) or not required_payload <= payload.keys():
        raise ValueError("each manifest payload requires role, identity, digest, sizeBytes and environment")
    require_text(payload, {"role", "identity", "digest", "environment"}, "manifest.payload")
    size = payload["sizeBytes"]
    if isinstance(size, bool) or not isinstance(size, int) or size < 0:
        raise ValueError("manifest payload sizeBytes must be a non-negative integer")

canonical_object = {key: manifest[key] for key in expected_scope}
canonical_bytes = json.dumps(
    canonical_object, ensure_ascii=False, sort_keys=True, separators=(",", ":")
).encode("utf-8")
computed_digest = hashlib.sha256(canonical_bytes).hexdigest()
if digest["value"] != computed_digest:
    raise ValueError("manifest canonicalDigest does not match the canonical payload")

manifest_pointer = "docs/HUMAN_OPERATED_EVIDENCE_MANIFEST.md"
manifest_digest = f"sha256:{computed_digest}"
expected_bindings = {
    "Run ID": run["runId"],
    "Manifest pointer": manifest_pointer,
    "Manifest ID": manifest["manifestId"],
    "Manifest version": manifest["manifestVersion"],
    "Canonical digest": manifest_digest,
    "Frozen at": manifest["frozenAt"],
    "Supersedes manifest / run": "None" if manifest["supersedes"] is None else manifest["supersedes"],
}
for field, expected in expected_bindings.items():
    if table_values[field] != expected:
        raise ValueError(f"run table {field} does not match its canonical source")
if run["frozenManifestPointer"] != manifest_pointer:
    raise ValueError("run receipt frozenManifestPointer does not identify the colocated manifest")
if run["expectedManifestId"] != manifest["manifestId"]:
    raise ValueError("run receipt expectedManifestId does not match the frozen manifest")
if run["expectedManifestDigest"] != manifest_digest:
    raise ValueError("run receipt expectedManifestDigest does not match the frozen manifest")
if labeled_values["Evidence grade"] != run["evidenceGrade"]:
    raise ValueError("handoff Evidence grade does not match the receipt")

try:
    round_budget = int(table_values["Human round budget"])
    current_round = int(table_values["Current round"])
except ValueError as error:
    raise ValueError("human round budget and current round must be integers") from error
if round_budget < 0 or current_round < 0 or current_round > round_budget:
    raise ValueError("human round accounting is outside the declared budget")
if current_round != run["humanRoundsUsed"]:
    raise ValueError("Current round does not match receipt humanRoundsUsed")
if history_states.count("human-active") != run["humanRoundsUsed"]:
    raise ValueError("each consumed human round requires exactly one human-active history entry")
extension_fields = {
    "authorizer": table_values["Round extension authorizer"],
    "authorization ref": table_values["Round extension authorization ref"],
    "new budget": table_values["Round extension new budget"],
    "issued at": table_values["Round extension issued at"],
}
extension_missing = {
    label: is_missing_authorization(value) for label, value in extension_fields.items()
}
if any(extension_missing.values()) and not all(extension_missing.values()):
    raise ValueError("human budget extension fields must be issued together or all remain Not issued")
if all(extension_missing.values()):
    if any(value.strip() != "Not issued" for value in extension_fields.values()):
        raise ValueError("unissued human budget extension fields must all equal Not issued")
    if round_budget != 1:
        raise ValueError("a human round budget above 1 requires an issued extension")
else:
    if round_budget <= 1:
        raise ValueError("an issued extension must increase the human round budget")
    require_scalar(extension_fields["authorizer"], "human budget extension authorizer")
    require_scalar(extension_fields["authorization ref"], "human budget extension authorization ref")
    require_iso8601(extension_fields["issued at"], "human budget extension issued at")
    try:
        extension_budget = int(extension_fields["new budget"])
    except ValueError as error:
        raise ValueError("human budget extension new budget must be an integer") from error
    if extension_budget != round_budget:
        raise ValueError("human budget extension new budget must equal Human round budget")
if run["runState"] in {"preflight", "frozen", "readiness-reviewed"} and run["humanRoundsUsed"] != 0:
    raise ValueError("a pre-human state cannot consume a human round")
if run["runState"] in {"human-active", "successful-handoff"} and run["humanRoundsUsed"] < 1:
    raise ValueError("human-active and successful-handoff require a consumed human round")
if run["runState"] in {"frozen", "readiness-reviewed", "human-active", "invalidated"} and not run["preflightPassed"]:
    raise ValueError("state requires a passed machine preflight")
if run["runState"] in {"frozen", "readiness-reviewed", "human-active"} and not run["manifestMatch"]:
    raise ValueError("state requires the observed frozen manifest to match")

observed_matches = (
    run["observedManifestId"] == run["expectedManifestId"]
    and run["observedManifestDigest"] == run["expectedManifestDigest"]
)
if run["manifestMatch"] != observed_matches:
    raise ValueError("manifestMatch contradicts the expected and observed manifest identity")

success_invariants = (
    run["manifestMatch"]
    and run["preflightPassed"]
    and run["cleanupPassed"]
    and not run["invalidatedSteps"]
)
if run["runState"] == "successful-handoff" and not success_invariants:
    raise ValueError("successful-handoff requires all success invariants")
if "invalidated" in history_states and not run["invalidatedSteps"]:
    raise ValueError("invalidated history requires at least one invalidated step")
if run["runState"] == "cleanup-failed" and run["cleanupPassed"]:
    raise ValueError("cleanup-failed contradicts cleanupPassed")
PY
    then
      echo "FAIL  H-01 JSON structure is invalid" >&2
      status=1
    fi
  fi
fi

if [[ -f "$v2_profile" ]]; then
  if [[ -z "${KOS_AS_OF:-}" ]]; then
    echo "FAIL  KOS_AS_OF is required for deterministic KOS 2.2 validation" >&2
    status=1
  elif ! command -v python3 >/dev/null 2>&1; then
    echo "FAIL  python3 is required for KOS 2.2 validation" >&2
    status=1
  else
    script_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
    if ! python3 "$script_dir/kos_validate.py" "$project_root" --as-of "$KOS_AS_OF"; then
      status=1
    fi
  fi
fi

if [[ $status -eq 0 ]]; then
  echo "PASS  structural KOS checks completed"
  echo "NOTE  this does not approve Product, Architecture, Quality, or Release gates"
fi

exit "$status"
