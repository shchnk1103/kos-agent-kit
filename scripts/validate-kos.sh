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

  for h01_path in "$h01_run" "$h01_manifest"; do
    if [[ -f "$h01_path" ]] && rg -n '\{\{REQUIRED\}\}|(^|[^[:alpha:]])(TODO|UNKNOWN|TBD)([^[:alpha:]]|$)' "$h01_path" >/dev/null; then
      echo "FAIL  H-01 contract still contains an unresolved placeholder: $h01_path" >&2
      status=1
    fi
  done

  required_h01_run_markers=(
    "## Authority And Budget"
    "| Round consumption rule |"
    "| Round extension authority / authorization ref |"
    "## Immutable Run Manifest Reference"
    "| Manifest pointer |"
    "| Manifest ID / version |"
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
      '"payloads"'
    )
    for marker in "${required_h01_manifest_markers[@]}"; do
      if ! rg -F "$marker" "$h01_manifest" >/dev/null; then
        echo "FAIL  H-01 manifest missing required marker: $marker" >&2
        status=1
      fi
    done

    if [[ -f "$h01_run" ]] && ! python3 - "$h01_run" "$h01_manifest" <<'PY'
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


def require_text(mapping: dict, keys, label: str) -> None:
    for key in keys:
        value = mapping.get(key)
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{label}.{key} must be non-empty text")


def require_table_value(text: str, label: str) -> None:
    pattern = rf"^\|\s*{re.escape(label)}\s*\|\s*(.*?)\s*\|$"
    matches = re.findall(pattern, text, flags=re.MULTILINE)
    if len(matches) != 1 or not matches[0].strip():
        raise ValueError(f"run contract requires one non-empty table value for {label}")


def require_labeled_value(text: str, label: str, prefix: str = "- ") -> None:
    pattern = rf"^{re.escape(prefix)}{re.escape(label)}:\s*(.*?)\s*$"
    matches = re.findall(pattern, text, flags=re.MULTILINE)
    if len(matches) != 1 or not matches[0].strip():
        raise ValueError(f"run contract requires one non-empty value for {label}")


run_path = Path(sys.argv[1])
run_text = run_path.read_text(encoding="utf-8")
for field in (
    "Run ID", "Assignment / Product Decision", "Human Dependency",
    "Human round budget", "Current round", "Round consumption rule",
    "Round extension authority / authorization ref", "Stop / Hold owner",
    "Manifest pointer", "Manifest ID / version", "Canonical digest", "Frozen at",
    "Supersedes manifest / run", "Minimum collection scope",
    "Redaction before persistence", "Storage location / access roles",
    "Retention deadline", "Deletion owner / deletion proof",
    "Test-environment cleanup boundary",
):
    require_table_value(run_text, field)
for field in (
    "Allowed transitions", "Invalidation conditions", "Cleanup contract",
    "Failure handoff / reauthorization rule", "Evidence grade",
    "Result / non-claims", "Remaining decision",
):
    require_labeled_value(run_text, field)
require_labeled_value(run_text, "Reviewer / date / conclusion", prefix="")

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
    if len(cells) != 5 or any(not cell for cell in cells):
        raise ValueError("each command ledger row requires operation, side effects, state, authorization and invalidation")

run = json_block(run_path, "## Structured Receipt")
required_run = {
    "runId", "schemaVersion", "runState", "expectedManifestId",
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
if not isinstance(run["rawArtifactPointers"], list) or not run["rawArtifactPointers"]:
    raise ValueError("run receipt rawArtifactPointers must be a non-empty list")
for pointer in run["rawArtifactPointers"]:
    if not isinstance(pointer, dict) or not {"role", "pointer", "digest"} <= pointer.keys():
        raise ValueError("each raw artifact pointer requires role, pointer and digest")
    require_text(pointer, {"role", "pointer", "digest"}, "rawArtifactPointer")

manifest = json_block(Path(sys.argv[2]), "## Frozen Manifest")
required_manifest = {
    "schemaVersion", "manifestId", "manifestVersion", "canonicalDigest",
    "digestScope", "frozenAt", "supersedes", "payloads",
}
if missing := required_manifest - manifest.keys():
    raise ValueError(f"manifest missing keys: {sorted(missing)}")
require_text(manifest, {"manifestId", "manifestVersion", "digestScope", "frozenAt"}, "manifest")
if manifest["schemaVersion"] != 1 or isinstance(manifest["schemaVersion"], bool):
    raise ValueError("manifest schemaVersion must be integer 1")
if manifest["supersedes"] is not None and (
    not isinstance(manifest["supersedes"], str) or not manifest["supersedes"].strip()
):
    raise ValueError("manifest supersedes must be null or non-empty text")
digest = manifest["canonicalDigest"]
if not isinstance(digest, dict) or not {"algorithm", "value"} <= digest.keys():
    raise ValueError("manifest canonicalDigest requires algorithm and value")
require_text(digest, {"algorithm", "value"}, "manifest.canonicalDigest")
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
