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
  ".kos/project.yaml"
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

profile="$project_root/.kos/project.yaml"
if [[ -f "$profile" ]] && rg -n 'TODO|UNKNOWN' "$profile" >/dev/null; then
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
if [[ -f "$profile" ]]; then
  for key in "${required_profile_keys[@]}"; do
    if ! rg -n "^[[:space:]]*$key:" "$profile" >/dev/null; then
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
    "| Round extension authority / authorization ref |"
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
    "Round extension authority / authorization ref", "Stop / Hold owner",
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
for row in ledger_rows:
    cells = [cell.strip() for cell in row.split("|")]
    if len(cells) != 5:
        raise ValueError("each command ledger row requires operation, side effects, state, authorization and invalidation")
    for index, cell in enumerate(cells):
        require_scalar(cell, f"command ledger cell {index + 1}")
    operation, side_effect_text, allowed_state, authorization_ref, invalidates = cells
    match = re.fullmatch(r"\[\s*([a-z-]+(?:\s*,\s*[a-z-]+)*)\s*\]", side_effect_text)
    if match is None:
        raise ValueError(f"command {operation} has an invalid side-effect set")
    side_effects = {item.strip() for item in match.group(1).split(",")}
    if not side_effects <= SIDE_EFFECTS or ("read-only" in side_effects and len(side_effects) != 1):
        raise ValueError(f"command {operation} has contradictory or unknown side effects")
    if allowed_state not in STANDARD_STATES:
        raise ValueError(f"command {operation} uses a non-standard allowed state")
    if side_effects != {"read-only"} and authorization_ref.startswith("Not Required"):
        raise ValueError(f"command {operation} requires an authorization reference")
    if invalidates not in {"yes", "no"}:
        raise ValueError(f"command {operation} must declare invalidation as yes or no")

run = json_block(run_path, "## Structured Receipt")
required_run = {
    "runId", "schemaVersion", "runState", "terminalReason", "expectedManifestId",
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
    require_scalar(run["terminalReason"], "run.terminalReason")
elif run["terminalReason"] is not None:
    raise ValueError("non-failure state must not carry terminalReason")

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
if round_budget > 1 and table_values["Round extension authority / authorization ref"] == "Not issued":
    raise ValueError("a human round budget above one requires an authorization reference")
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
if run["runState"] == "invalidated" and not run["invalidatedSteps"]:
    raise ValueError("invalidated state requires at least one invalidated step")
if run["runState"] == "cleanup-failed" and run["cleanupPassed"]:
    raise ValueError("cleanup-failed contradicts cleanupPassed")
PY
    then
      echo "FAIL  H-01 JSON structure is invalid" >&2
      status=1
    fi
  fi
fi

if [[ $status -eq 0 ]]; then
  echo "PASS  structural KOS checks completed"
  echo "NOTE  this does not approve Product, Architecture, Quality, or Release gates"
fi

exit "$status"
