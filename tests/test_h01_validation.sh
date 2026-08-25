#!/usr/bin/env bash
set -euo pipefail

repository_root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
fixture_root=$(mktemp -d "${TMPDIR:-/tmp}/kos-h01-test.XXXXXX")
trap 'rm -rf "$fixture_root"' EXIT

prepare_project() {
  local root=$1
  mkdir -p "$root/.kos" "$root/docs/assignments" "$root/docs/kos"
  touch "$root/AGENTS.md" "$root/docs/KNOWLEDGE_INDEX.md" "$root/docs/READING_MAPS.md"
  touch "$root/docs/ACTIVE_WORK.md" "$root/docs/VIRTUAL_ENGINEERING_TEAM.md"
  touch "$root/docs/DOCUMENTATION_GOVERNANCE.md" "$root/docs/kos/UPGRADE_STATUS.md"
  printf '%s\n' \
    'upstream_repository: example/kos-agent-kit' \
    'adopted_version: v0.5.0' \
    'update_owner: Product Lead' \
    'last_checked_at: 2026-08-25' \
    'notification_mode: manual' > "$root/.kos/project.yaml"
}

prepare_valid_h01() {
  local root=$1
  local run_path="$root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md"
  local manifest_path="$root/docs/HUMAN_OPERATED_EVIDENCE_MANIFEST.md"
  sed -e 's/{{REQUIRED}}/FILLED/g' \
    "$repository_root/templates/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" > "$run_path"
  sed -e 's/{{REQUIRED}}/FILLED/g' \
    "$repository_root/templates/docs/HUMAN_OPERATED_EVIDENCE_MANIFEST.md" > "$manifest_path"

  python3 - "$run_path" "$manifest_path" <<'PY'
import hashlib
import json
import re
import sys
from pathlib import Path


def read_block(path: Path, heading: str):
    text = path.read_text(encoding="utf-8")
    pattern = rf"({re.escape(heading)}\s*```json\s*)(.*?)(\s*```)"
    match = re.search(pattern, text, flags=re.DOTALL)
    if match is None:
        raise RuntimeError(f"missing JSON block after {heading}")
    return text, json.loads(match.group(2))


def write_block(path: Path, text: str, heading: str, value: dict) -> None:
    pattern = rf"({re.escape(heading)}\s*```json\s*)(.*?)(\s*```)"
    replacement = rf"\g<1>{json.dumps(value, ensure_ascii=False, indent=2)}\g<3>"
    path.write_text(re.sub(pattern, replacement, text, count=1, flags=re.DOTALL), encoding="utf-8")


def replace_table(text: str, label: str, value: str) -> str:
    pattern = rf"^\|\s*{re.escape(label)}\s*\|.*?\|$"
    replacement = f"| {label} | {value} |"
    updated, count = re.subn(pattern, replacement, text, count=1, flags=re.MULTILINE)
    if count != 1:
        raise RuntimeError(f"missing table row {label}")
    return updated


run_path = Path(sys.argv[1])
manifest_path = Path(sys.argv[2])
manifest_text, manifest = read_block(manifest_path, "## Frozen Manifest")
manifest.update({
    "manifestId": "MANIFEST-1",
    "manifestVersion": "1",
    "frozenAt": "2026-08-25T12:00:00+08:00",
})
manifest["payloads"] = [{
    "role": "runtime",
    "identity": "PAYLOAD-1",
    "digest": "sha256:payload",
    "sizeBytes": 1,
    "environment": "ENV-1",
}]
scope = manifest["digestScope"]
canonical = {key: manifest[key] for key in scope}
encoded = json.dumps(canonical, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
digest_value = hashlib.sha256(encoded).hexdigest()
manifest["canonicalDigest"] = {"algorithm": "sha256", "value": digest_value}
write_block(manifest_path, manifest_text, "## Frozen Manifest", manifest)

manifest_pointer = "docs/HUMAN_OPERATED_EVIDENCE_MANIFEST.md"
manifest_digest = f"sha256:{digest_value}"
run_text, run = read_block(run_path, "## Structured Receipt")
run.update({
    "runId": "RUN-1",
    "runState": "preflight",
    "terminalReason": None,
    "stateHistory": [{"state": "preflight", "at": "2026-08-25T12:00:00+08:00", "reason": None}],
    "expectedManifestId": manifest["manifestId"],
    "frozenManifestPointer": manifest_pointer,
    "expectedManifestDigest": manifest_digest,
    "observedManifestId": manifest["manifestId"],
    "observedSnapshotPointer": "artifacts/observed-manifest.json",
    "observedManifestDigest": manifest_digest,
    "observedAt": "2026-08-25T12:01:00+08:00",
    "manifestMatch": True,
    "evidenceGrade": "Executor-recorded",
})
write_block(run_path, run_text, "## Structured Receipt", run)
run_text = run_path.read_text(encoding="utf-8")
for label, value in {
    "Run ID": run["runId"],
    "Manifest pointer": manifest_pointer,
    "Manifest ID": manifest["manifestId"],
    "Manifest version": manifest["manifestVersion"],
    "Canonical digest": manifest_digest,
    "Frozen at": manifest["frozenAt"],
    "Supersedes manifest / run": "None",
}.items():
    run_text = replace_table(run_text, label, value)
run_text, ledger_count = re.subn(
    r"^\|\s*1\s*\|.*$",
    "| 1 | inspect manifest | [read-only] | preflight | Not Required — read-only | no |",
    run_text,
    count=1,
    flags=re.MULTILINE,
)
if ledger_count != 1:
    raise RuntimeError("missing command ledger fixture row")
run_text = re.sub(r"^- Evidence grade:.*$", "- Evidence grade: Executor-recorded", run_text, count=1, flags=re.MULTILINE)
run_path.write_text(run_text, encoding="utf-8")
PY
}

replace_literal() {
  local path=$1
  local old=$2
  local new=$3
  python3 - "$path" "$old" "$new" <<'PY'
import sys
from pathlib import Path

path = Path(sys.argv[1])
text = path.read_text(encoding="utf-8")
if sys.argv[2] not in text:
    raise SystemExit(f"missing attack target: {sys.argv[2]}")
path.write_text(text.replace(sys.argv[2], sys.argv[3], 1), encoding="utf-8")
PY
}

set_run_state() {
  local path=$1
  local state=$2
  local history_csv=$3
  local terminal_reason=$4
  python3 - "$path" "$state" "$history_csv" "$terminal_reason" <<'PY'
import json
import re
import sys
from pathlib import Path

path = Path(sys.argv[1])
text = path.read_text(encoding="utf-8")
pattern = r"(## Structured Receipt\s*```json\s*)(.*?)(\s*```)"
match = re.search(pattern, text, flags=re.DOTALL)
if match is None:
    raise SystemExit("missing Structured Receipt")
receipt = json.loads(match.group(2))
reason = None if sys.argv[4] == "NONE" else sys.argv[4]
failure_states = {"held", "invalidated", "cleanup-failed", "failed-handoff"}
states = sys.argv[3].split(",")
receipt["runState"] = sys.argv[2]
receipt["terminalReason"] = reason
receipt["stateHistory"] = [
    {
        "state": state,
        "at": f"2026-08-25T12:00:{index:02d}+08:00",
        "reason": reason if state in failure_states else None,
    }
    for index, state in enumerate(states)
]
replacement = rf"\g<1>{json.dumps(receipt, ensure_ascii=False, indent=2)}\g<3>"
path.write_text(re.sub(pattern, replacement, text, count=1, flags=re.DOTALL), encoding="utf-8")
PY
}

negative_root="$fixture_root/negative"
prepare_project "$negative_root"
cp "$repository_root/templates/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  "$negative_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md"
cp "$repository_root/templates/docs/HUMAN_OPERATED_EVIDENCE_MANIFEST.md" \
  "$negative_root/docs/HUMAN_OPERATED_EVIDENCE_MANIFEST.md"
if bash "$repository_root/scripts/validate-kos.sh" "$negative_root" >/dev/null 2>&1; then
  echo "FAIL  unfilled H-01 contract produced a false-green" >&2
  exit 1
fi

positive_root="$fixture_root/positive"
prepare_project "$positive_root"
prepare_valid_h01 "$positive_root"
bash "$repository_root/scripts/validate-kos.sh" "$positive_root" >/dev/null

malformed_root="$fixture_root/malformed"
prepare_project "$malformed_root"
prepare_valid_h01 "$malformed_root"
replace_literal "$malformed_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '"schemaVersion": 1,' '"schemaVersion": 1,,'
if bash "$repository_root/scripts/validate-kos.sh" "$malformed_root" >/dev/null 2>&1; then
  echo "FAIL  malformed H-01 receipt JSON produced a false-green" >&2
  exit 1
fi

tbd_root="$fixture_root/tbd"
prepare_project "$tbd_root"
sed -e 's/{{REQUIRED}}/TBD/g' \
  "$repository_root/templates/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  > "$tbd_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md"
sed -e 's/{{REQUIRED}}/TBD/g' \
  "$repository_root/templates/docs/HUMAN_OPERATED_EVIDENCE_MANIFEST.md" \
  > "$tbd_root/docs/HUMAN_OPERATED_EVIDENCE_MANIFEST.md"
if bash "$repository_root/scripts/validate-kos.sh" "$tbd_root" >/dev/null 2>&1; then
  echo "FAIL  TBD H-01 values produced a false-green" >&2
  exit 1
fi

empty_root="$fixture_root/empty"
prepare_project "$empty_root"
prepare_valid_h01 "$empty_root"
replace_literal "$empty_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '"runId": "RUN-1"' '"runId": ""'
if bash "$repository_root/scripts/validate-kos.sh" "$empty_root" >/dev/null 2>&1; then
  echo "FAIL  empty required H-01 value produced a false-green" >&2
  exit 1
fi

mismatched_id_root="$fixture_root/mismatched-id"
prepare_project "$mismatched_id_root"
prepare_valid_h01 "$mismatched_id_root"
replace_literal "$mismatched_id_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '"expectedManifestId": "MANIFEST-1"' '"expectedManifestId": "OTHER-MANIFEST"'
if bash "$repository_root/scripts/validate-kos.sh" "$mismatched_id_root" >/dev/null 2>&1; then
  echo "FAIL  mismatched manifest ID produced a false-green" >&2
  exit 1
fi

mismatched_digest_root="$fixture_root/mismatched-digest"
prepare_project "$mismatched_digest_root"
prepare_valid_h01 "$mismatched_digest_root"
replace_literal "$mismatched_digest_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '"expectedManifestDigest": "sha256:' '"expectedManifestDigest": "sha256:deadbeef'
if bash "$repository_root/scripts/validate-kos.sh" "$mismatched_digest_root" >/dev/null 2>&1; then
  echo "FAIL  mismatched manifest digest produced a false-green" >&2
  exit 1
fi

mismatched_pointer_root="$fixture_root/mismatched-pointer"
prepare_project "$mismatched_pointer_root"
prepare_valid_h01 "$mismatched_pointer_root"
replace_literal "$mismatched_pointer_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '"frozenManifestPointer": "docs/HUMAN_OPERATED_EVIDENCE_MANIFEST.md"' \
  '"frozenManifestPointer": "docs/OTHER_MANIFEST.md"'
if bash "$repository_root/scripts/validate-kos.sh" "$mismatched_pointer_root" >/dev/null 2>&1; then
  echo "FAIL  mismatched manifest pointer produced a false-green" >&2
  exit 1
fi

mismatched_table_manifest_root="$fixture_root/mismatched-table-manifest"
prepare_project "$mismatched_table_manifest_root"
prepare_valid_h01 "$mismatched_table_manifest_root"
replace_literal "$mismatched_table_manifest_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '| Manifest ID | MANIFEST-1 |' '| Manifest ID | OTHER-MANIFEST |'
if bash "$repository_root/scripts/validate-kos.sh" "$mismatched_table_manifest_root" >/dev/null 2>&1; then
  echo "FAIL  mismatched table manifest ID produced a false-green" >&2
  exit 1
fi

mismatched_run_root="$fixture_root/mismatched-run"
prepare_project "$mismatched_run_root"
prepare_valid_h01 "$mismatched_run_root"
replace_literal "$mismatched_run_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '| Run ID | RUN-1 |' '| Run ID | RUN-TABLE |'
if bash "$repository_root/scripts/validate-kos.sh" "$mismatched_run_root" >/dev/null 2>&1; then
  echo "FAIL  mismatched run ID produced a false-green" >&2
  exit 1
fi

tampered_payload_root="$fixture_root/tampered-payload"
prepare_project "$tampered_payload_root"
prepare_valid_h01 "$tampered_payload_root"
replace_literal "$tampered_payload_root/docs/HUMAN_OPERATED_EVIDENCE_MANIFEST.md" \
  '"identity": "PAYLOAD-1"' '"identity": "TAMPERED-PAYLOAD"'
if bash "$repository_root/scripts/validate-kos.sh" "$tampered_payload_root" >/dev/null 2>&1; then
  echo "FAIL  payload tampering without a new digest produced a false-green" >&2
  exit 1
fi

contradictory_success_root="$fixture_root/contradictory-success"
prepare_project "$contradictory_success_root"
prepare_valid_h01 "$contradictory_success_root"
set_run_state "$contradictory_success_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  successful-handoff 'preflight,frozen,readiness-reviewed,human-active,cleanup,successful-handoff' NONE
if bash "$repository_root/scripts/validate-kos.sh" "$contradictory_success_root" >/dev/null 2>&1; then
  echo "FAIL  contradictory successful-handoff produced a false-green" >&2
  exit 1
fi

contradictory_match_root="$fixture_root/contradictory-match"
prepare_project "$contradictory_match_root"
prepare_valid_h01 "$contradictory_match_root"
replace_literal "$contradictory_match_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '"manifestMatch": true' '"manifestMatch": false'
if bash "$repository_root/scripts/validate-kos.sh" "$contradictory_match_root" >/dev/null 2>&1; then
  echo "FAIL  contradictory manifestMatch produced a false-green" >&2
  exit 1
fi

zero_round_success_root="$fixture_root/zero-round-success"
prepare_project "$zero_round_success_root"
prepare_valid_h01 "$zero_round_success_root"
set_run_state "$zero_round_success_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  successful-handoff 'preflight,frozen,readiness-reviewed,human-active,cleanup,successful-handoff' NONE
replace_literal "$zero_round_success_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '"preflightPassed": false' '"preflightPassed": true'
replace_literal "$zero_round_success_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '"cleanupPassed": false' '"cleanupPassed": true'
if bash "$repository_root/scripts/validate-kos.sh" "$zero_round_success_root" >/dev/null 2>&1; then
  echo "FAIL  zero-round successful-handoff produced a false-green" >&2
  exit 1
fi

valid_success_root="$fixture_root/valid-success"
prepare_project "$valid_success_root"
prepare_valid_h01 "$valid_success_root"
replace_literal "$valid_success_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '| Current round | 0 |' '| Current round | 1 |'
replace_literal "$valid_success_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '"humanRoundsUsed": 0' '"humanRoundsUsed": 1'
set_run_state "$valid_success_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  successful-handoff 'preflight,frozen,readiness-reviewed,human-active,cleanup,successful-handoff' NONE
replace_literal "$valid_success_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '"preflightPassed": false' '"preflightPassed": true'
replace_literal "$valid_success_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '"cleanupPassed": false' '"cleanupPassed": true'
bash "$repository_root/scripts/validate-kos.sh" "$valid_success_root" >/dev/null

valid_held_failure_root="$fixture_root/valid-held-failure"
prepare_project "$valid_held_failure_root"
prepare_valid_h01 "$valid_held_failure_root"
replace_literal "$valid_held_failure_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '| Current round | 0 |' '| Current round | 1 |'
replace_literal "$valid_held_failure_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '"humanRoundsUsed": 0' '"humanRoundsUsed": 1'
set_run_state "$valid_held_failure_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  failed-handoff 'preflight,frozen,readiness-reviewed,human-active,held,cleanup,failed-handoff' budget-exhausted
replace_literal "$valid_held_failure_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '"preflightPassed": false' '"preflightPassed": true'
replace_literal "$valid_held_failure_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '"cleanupPassed": false' '"cleanupPassed": true'
bash "$repository_root/scripts/validate-kos.sh" "$valid_held_failure_root" >/dev/null

human_active_zero_root="$fixture_root/human-active-zero"
prepare_project "$human_active_zero_root"
prepare_valid_h01 "$human_active_zero_root"
set_run_state "$human_active_zero_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  human-active 'preflight,frozen,readiness-reviewed,human-active' NONE
replace_literal "$human_active_zero_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '"preflightPassed": false' '"preflightPassed": true'
if bash "$repository_root/scripts/validate-kos.sh" "$human_active_zero_root" >/dev/null 2>&1; then
  echo "FAIL  zero-round human-active state produced a false-green" >&2
  exit 1
fi

valid_human_active_root="$fixture_root/valid-human-active"
prepare_project "$valid_human_active_root"
prepare_valid_h01 "$valid_human_active_root"
replace_literal "$valid_human_active_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '| Current round | 0 |' '| Current round | 1 |'
replace_literal "$valid_human_active_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '"humanRoundsUsed": 0' '"humanRoundsUsed": 1'
set_run_state "$valid_human_active_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  human-active 'preflight,frozen,readiness-reviewed,human-active' NONE
replace_literal "$valid_human_active_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '"preflightPassed": false' '"preflightPassed": true'
bash "$repository_root/scripts/validate-kos.sh" "$valid_human_active_root" >/dev/null

failure_without_reason_root="$fixture_root/failure-without-reason"
prepare_project "$failure_without_reason_root"
prepare_valid_h01 "$failure_without_reason_root"
set_run_state "$failure_without_reason_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  failed-handoff 'preflight,held,cleanup,failed-handoff' NONE
if bash "$repository_root/scripts/validate-kos.sh" "$failure_without_reason_root" >/dev/null 2>&1; then
  echo "FAIL  failed-handoff without terminalReason produced a false-green" >&2
  exit 1
fi

cleanup_without_auth_root="$fixture_root/cleanup-without-auth"
prepare_project "$cleanup_without_auth_root"
prepare_valid_h01 "$cleanup_without_auth_root"
replace_literal "$cleanup_without_auth_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '| 1 | inspect manifest | [read-only] | preflight | Not Required — read-only | no |' \
  '| 1 | destructive cleanup | [cleanup] | cleanup | Not Required — read-only | no |'
if bash "$repository_root/scripts/validate-kos.sh" "$cleanup_without_auth_root" >/dev/null 2>&1; then
  echo "FAIL  cleanup without authorization produced a false-green" >&2
  exit 1
fi

unresolved_ledger_root="$fixture_root/unresolved-ledger"
prepare_project "$unresolved_ledger_root"
prepare_valid_h01 "$unresolved_ledger_root"
replace_literal "$unresolved_ledger_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '[read-only]' '[read-only] / [cleanup]'
if bash "$repository_root/scripts/validate-kos.sh" "$unresolved_ledger_root" >/dev/null 2>&1; then
  echo "FAIL  unresolved ledger choice produced a false-green" >&2
  exit 1
fi

extended_budget_root="$fixture_root/extended-budget"
prepare_project "$extended_budget_root"
prepare_valid_h01 "$extended_budget_root"
replace_literal "$extended_budget_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '| Human round budget | 1 |' '| Human round budget | 2 |'
if bash "$repository_root/scripts/validate-kos.sh" "$extended_budget_root" >/dev/null 2>&1; then
  echo "FAIL  extended human budget without authorization produced a false-green" >&2
  exit 1
fi

valid_extended_budget_root="$fixture_root/valid-extended-budget"
prepare_project "$valid_extended_budget_root"
prepare_valid_h01 "$valid_extended_budget_root"
replace_literal "$valid_extended_budget_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '| Human round budget | 1 |' '| Human round budget | 2 |'
replace_literal "$valid_extended_budget_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '| Round extension authorizer | Not issued |' '| Round extension authorizer | Product Lead |'
replace_literal "$valid_extended_budget_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '| Round extension authorization ref | Not issued |' '| Round extension authorization ref | AUTH-ROUND-2 |'
replace_literal "$valid_extended_budget_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '| Round extension new budget | Not issued |' '| Round extension new budget | 2 |'
replace_literal "$valid_extended_budget_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '| Round extension issued at | Not issued |' '| Round extension issued at | 2026-08-25T12:30:00+08:00 |'
bash "$repository_root/scripts/validate-kos.sh" "$valid_extended_budget_root" >/dev/null

partial_extended_budget_root="$fixture_root/partial-extended-budget"
prepare_project "$partial_extended_budget_root"
prepare_valid_h01 "$partial_extended_budget_root"
replace_literal "$partial_extended_budget_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '| Round extension authorizer | Not issued |' '| Round extension authorizer | Product Lead |'
if bash "$repository_root/scripts/validate-kos.sh" "$partial_extended_budget_root" >/dev/null 2>&1; then
  echo "FAIL  partial human budget extension produced a false-green" >&2
  exit 1
fi

pending_extended_budget_root="$fixture_root/pending-extended-budget"
prepare_project "$pending_extended_budget_root"
prepare_valid_h01 "$pending_extended_budget_root"
replace_literal "$pending_extended_budget_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '| Human round budget | 1 |' '| Human round budget | 2 |'
replace_literal "$pending_extended_budget_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '| Round extension authorizer | Not issued |' '| Round extension authorizer | Product Lead |'
replace_literal "$pending_extended_budget_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '| Round extension authorization ref | Not issued |' '| Round extension authorization ref | Pending approval |'
replace_literal "$pending_extended_budget_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '| Round extension new budget | Not issued |' '| Round extension new budget | 2 |'
replace_literal "$pending_extended_budget_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '| Round extension issued at | Not issued |' '| Round extension issued at | 2026-08-25T12:30:00+08:00 |'
if bash "$repository_root/scripts/validate-kos.sh" "$pending_extended_budget_root" >/dev/null 2>&1; then
  echo "FAIL  pending budget authorization produced a false-green" >&2
  exit 1
fi

relative_extension_time_root="$fixture_root/relative-extension-time"
prepare_project "$relative_extension_time_root"
prepare_valid_h01 "$relative_extension_time_root"
replace_literal "$relative_extension_time_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '| Human round budget | 1 |' '| Human round budget | 2 |'
replace_literal "$relative_extension_time_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '| Round extension authorizer | Not issued |' '| Round extension authorizer | Product Lead |'
replace_literal "$relative_extension_time_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '| Round extension authorization ref | Not issued |' '| Round extension authorization ref | AUTH-ROUND-2 |'
replace_literal "$relative_extension_time_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '| Round extension new budget | Not issued |' '| Round extension new budget | 2 |'
replace_literal "$relative_extension_time_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '| Round extension issued at | Not issued |' '| Round extension issued at | yesterday |'
if bash "$repository_root/scripts/validate-kos.sh" "$relative_extension_time_root" >/dev/null 2>&1; then
  echo "FAIL  relative budget-extension time produced a false-green" >&2
  exit 1
fi

stale_extension_root="$fixture_root/stale-extension"
prepare_project "$stale_extension_root"
prepare_valid_h01 "$stale_extension_root"
replace_literal "$stale_extension_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '| Round extension authorizer | Not issued |' '| Round extension authorizer | Product Lead |'
replace_literal "$stale_extension_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '| Round extension authorization ref | Not issued |' '| Round extension authorization ref | AUTH-ROUND-2 |'
replace_literal "$stale_extension_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '| Round extension new budget | Not issued |' '| Round extension new budget | 2 |'
replace_literal "$stale_extension_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '| Round extension issued at | Not issued |' '| Round extension issued at | 2026-08-25T12:30:00+08:00 |'
if bash "$repository_root/scripts/validate-kos.sh" "$stale_extension_root" >/dev/null 2>&1; then
  echo "FAIL  extension inconsistent with the current budget produced a false-green" >&2
  exit 1
fi

sentinel_variant_extension_root="$fixture_root/sentinel-variant-extension"
prepare_project "$sentinel_variant_extension_root"
prepare_valid_h01 "$sentinel_variant_extension_root"
replace_literal "$sentinel_variant_extension_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '| Human round budget | 1 |' '| Human round budget | 2 |'
replace_literal "$sentinel_variant_extension_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '| Round extension authorizer | Not issued |' '| Round extension authorizer | None yet |'
replace_literal "$sentinel_variant_extension_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '| Round extension authorization ref | Not issued |' '| Round extension authorization ref | AUTH-ROUND-2 |'
replace_literal "$sentinel_variant_extension_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '| Round extension new budget | Not issued |' '| Round extension new budget | 2 |'
replace_literal "$sentinel_variant_extension_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '| Round extension issued at | Not issued |' '| Round extension issued at | 2026-08-25T12:30:00+08:00 |'
if bash "$repository_root/scripts/validate-kos.sh" "$sentinel_variant_extension_root" >/dev/null 2>&1; then
  echo "FAIL  sentinel budget-extension variant produced a false-green" >&2
  exit 1
fi

build_without_invalidation_root="$fixture_root/build-without-invalidation"
prepare_project "$build_without_invalidation_root"
prepare_valid_h01 "$build_without_invalidation_root"
replace_literal "$build_without_invalidation_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '| 1 | inspect manifest | [read-only] | preflight | Not Required — read-only | no |' \
  '| 1 | rebuild payload | [build] | frozen | AUTH-BUILD-1 | no |'
if bash "$repository_root/scripts/validate-kos.sh" "$build_without_invalidation_root" >/dev/null 2>&1; then
  echo "FAIL  post-freeze build without invalidation produced a false-green" >&2
  exit 1
fi

post_freeze_build_success_root="$fixture_root/post-freeze-build-success"
prepare_project "$post_freeze_build_success_root"
prepare_valid_h01 "$post_freeze_build_success_root"
replace_literal "$post_freeze_build_success_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '| Current round | 0 |' '| Current round | 1 |'
replace_literal "$post_freeze_build_success_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '"humanRoundsUsed": 0' '"humanRoundsUsed": 1'
set_run_state "$post_freeze_build_success_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  successful-handoff 'preflight,frozen,readiness-reviewed,human-active,cleanup,successful-handoff' NONE
replace_literal "$post_freeze_build_success_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '"preflightPassed": false' '"preflightPassed": true'
replace_literal "$post_freeze_build_success_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '"cleanupPassed": false' '"cleanupPassed": true'
replace_literal "$post_freeze_build_success_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '| 1 | inspect manifest | [read-only] | preflight | Not Required — read-only | no |' \
  '| 1 | rebuild payload | [build] | frozen | AUTH-BUILD-1 | yes |'
if bash "$repository_root/scripts/validate-kos.sh" "$post_freeze_build_success_root" >/dev/null 2>&1; then
  echo "FAIL  executed post-freeze build retained a successful handoff" >&2
  exit 1
fi

valid_post_freeze_invalidation_root="$fixture_root/valid-post-freeze-invalidation"
prepare_project "$valid_post_freeze_invalidation_root"
prepare_valid_h01 "$valid_post_freeze_invalidation_root"
set_run_state "$valid_post_freeze_invalidation_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  failed-handoff 'preflight,frozen,invalidated,cleanup,failed-handoff' payload-rebuilt
replace_literal "$valid_post_freeze_invalidation_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '"preflightPassed": false' '"preflightPassed": true'
replace_literal "$valid_post_freeze_invalidation_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '"invalidatedSteps": []' '"invalidatedSteps": ["rebuild payload"]'
replace_literal "$valid_post_freeze_invalidation_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '"cleanupPassed": false' '"cleanupPassed": true'
replace_literal "$valid_post_freeze_invalidation_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '| 1 | inspect manifest | [read-only] | preflight | Not Required — read-only | no |' \
  '| 1 | rebuild payload | [build] | frozen | AUTH-BUILD-1 | yes |'
bash "$repository_root/scripts/validate-kos.sh" "$valid_post_freeze_invalidation_root" >/dev/null

mutate_none_root="$fixture_root/mutate-none"
prepare_project "$mutate_none_root"
prepare_valid_h01 "$mutate_none_root"
replace_literal "$mutate_none_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '| 1 | inspect manifest | [read-only] | preflight | Not Required — read-only | no |' \
  '| 1 | mutate config | [mutate] | preflight | None | no |'
if bash "$repository_root/scripts/validate-kos.sh" "$mutate_none_root" >/dev/null 2>&1; then
  echo "FAIL  mutate with a None authorization produced a false-green" >&2
  exit 1
fi

sentinel_failure_reason_root="$fixture_root/sentinel-failure-reason"
prepare_project "$sentinel_failure_reason_root"
prepare_valid_h01 "$sentinel_failure_reason_root"
set_run_state "$sentinel_failure_reason_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  failed-handoff 'preflight,held,cleanup,failed-handoff' None
if bash "$repository_root/scripts/validate-kos.sh" "$sentinel_failure_reason_root" >/dev/null 2>&1; then
  echo "FAIL  sentinel failure reason produced a false-green" >&2
  exit 1
fi

sentinel_variant_authorization_root="$fixture_root/sentinel-variant-authorization"
prepare_project "$sentinel_variant_authorization_root"
prepare_valid_h01 "$sentinel_variant_authorization_root"
replace_literal "$sentinel_variant_authorization_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '| 1 | inspect manifest | [read-only] | preflight | Not Required — read-only | no |' \
  '| 1 | mutate config | [mutate] | preflight | None yet | no |'
if bash "$repository_root/scripts/validate-kos.sh" "$sentinel_variant_authorization_root" >/dev/null 2>&1; then
  echo "FAIL  sentinel authorization variant produced a false-green" >&2
  exit 1
fi

sentinel_variant_failure_root="$fixture_root/sentinel-variant-failure"
prepare_project "$sentinel_variant_failure_root"
prepare_valid_h01 "$sentinel_variant_failure_root"
set_run_state "$sentinel_variant_failure_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  failed-handoff 'preflight,held,cleanup,failed-handoff' 'N/A pending'
if bash "$repository_root/scripts/validate-kos.sh" "$sentinel_variant_failure_root" >/dev/null 2>&1; then
  echo "FAIL  sentinel failure-reason variant produced a false-green" >&2
  exit 1
fi

reversed_history_time_root="$fixture_root/reversed-history-time"
prepare_project "$reversed_history_time_root"
prepare_valid_h01 "$reversed_history_time_root"
set_run_state "$reversed_history_time_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  frozen 'preflight,frozen' NONE
replace_literal "$reversed_history_time_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '"at": "2026-08-25T12:00:00+08:00"' '"at": "2026-08-25T12:01:00+08:00"'
if bash "$repository_root/scripts/validate-kos.sh" "$reversed_history_time_root" >/dev/null 2>&1; then
  echo "FAIL  reversed stateHistory timestamps produced a false-green" >&2
  exit 1
fi

late_build_root="$fixture_root/late-build"
prepare_project "$late_build_root"
prepare_valid_h01 "$late_build_root"
set_run_state "$late_build_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  failed-handoff 'preflight,frozen,invalidated,cleanup,failed-handoff' payload-rebuilt
replace_literal "$late_build_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '"preflightPassed": false' '"preflightPassed": true'
replace_literal "$late_build_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '"invalidatedSteps": []' '"invalidatedSteps": ["rebuild payload"]'
replace_literal "$late_build_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '| 1 | inspect manifest | [read-only] | preflight | Not Required — read-only | no |' \
  '| 1 | rebuild payload | [build] | cleanup | AUTH-BUILD-1 | yes |'
if bash "$repository_root/scripts/validate-kos.sh" "$late_build_root" >/dev/null 2>&1; then
  echo "FAIL  build executed after invalidation produced a false-green" >&2
  exit 1
fi

unbound_invalidation_step_root="$fixture_root/unbound-invalidation-step"
prepare_project "$unbound_invalidation_step_root"
prepare_valid_h01 "$unbound_invalidation_step_root"
set_run_state "$unbound_invalidation_step_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  failed-handoff 'preflight,frozen,invalidated,cleanup,failed-handoff' payload-rebuilt
replace_literal "$unbound_invalidation_step_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '"preflightPassed": false' '"preflightPassed": true'
replace_literal "$unbound_invalidation_step_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '"invalidatedSteps": []' '"invalidatedSteps": ["unrelated earlier step"]'
replace_literal "$unbound_invalidation_step_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '| 1 | inspect manifest | [read-only] | preflight | Not Required — read-only | no |' \
  '| 1 | rebuild payload | [build] | frozen | AUTH-BUILD-1 | yes |'
if bash "$repository_root/scripts/validate-kos.sh" "$unbound_invalidation_step_root" >/dev/null 2>&1; then
  echo "FAIL  unrelated invalidation step produced a false-green" >&2
  exit 1
fi

round_history_underreported_root="$fixture_root/round-history-underreported"
prepare_project "$round_history_underreported_root"
prepare_valid_h01 "$round_history_underreported_root"
replace_literal "$round_history_underreported_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '| Human round budget | 1 |' '| Human round budget | 2 |'
replace_literal "$round_history_underreported_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '| Current round | 0 |' '| Current round | 2 |'
replace_literal "$round_history_underreported_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '| Round extension authorizer | Not issued |' '| Round extension authorizer | Product Lead |'
replace_literal "$round_history_underreported_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '| Round extension authorization ref | Not issued |' '| Round extension authorization ref | AUTH-ROUND-2 |'
replace_literal "$round_history_underreported_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '| Round extension new budget | Not issued |' '| Round extension new budget | 2 |'
replace_literal "$round_history_underreported_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '| Round extension issued at | Not issued |' '| Round extension issued at | 2026-08-25T12:30:00+08:00 |'
replace_literal "$round_history_underreported_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '"humanRoundsUsed": 0' '"humanRoundsUsed": 2'
set_run_state "$round_history_underreported_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  human-active 'preflight,frozen,readiness-reviewed,human-active' NONE
replace_literal "$round_history_underreported_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '"preflightPassed": false' '"preflightPassed": true'
if bash "$repository_root/scripts/validate-kos.sh" "$round_history_underreported_root" >/dev/null 2>&1; then
  echo "FAIL  two consumed rounds with one history entry produced a false-green" >&2
  exit 1
fi

round_history_overreported_root="$fixture_root/round-history-overreported"
prepare_project "$round_history_overreported_root"
prepare_valid_h01 "$round_history_overreported_root"
replace_literal "$round_history_overreported_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '| Current round | 0 |' '| Current round | 1 |'
replace_literal "$round_history_overreported_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '"humanRoundsUsed": 0' '"humanRoundsUsed": 1'
set_run_state "$round_history_overreported_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  human-active 'preflight,frozen,readiness-reviewed,human-active,human-active' NONE
replace_literal "$round_history_overreported_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '"preflightPassed": false' '"preflightPassed": true'
if bash "$repository_root/scripts/validate-kos.sh" "$round_history_overreported_root" >/dev/null 2>&1; then
  echo "FAIL  one consumed round with two history entries produced a false-green" >&2
  exit 1
fi

valid_failure_cleanup_root="$fixture_root/valid-failure-cleanup"
prepare_project "$valid_failure_cleanup_root"
prepare_valid_h01 "$valid_failure_cleanup_root"
set_run_state "$valid_failure_cleanup_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  cleanup 'preflight,held,cleanup' budget-exhausted
bash "$repository_root/scripts/validate-kos.sh" "$valid_failure_cleanup_root" >/dev/null

failure_history_success_root="$fixture_root/failure-history-success"
prepare_project "$failure_history_success_root"
prepare_valid_h01 "$failure_history_success_root"
replace_literal "$failure_history_success_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '| Current round | 0 |' '| Current round | 1 |'
replace_literal "$failure_history_success_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '"humanRoundsUsed": 0' '"humanRoundsUsed": 1'
replace_literal "$failure_history_success_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '"preflightPassed": false' '"preflightPassed": true'
replace_literal "$failure_history_success_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '"cleanupPassed": false' '"cleanupPassed": true'
set_run_state "$failure_history_success_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  successful-handoff 'preflight,frozen,readiness-reviewed,human-active,held,cleanup,successful-handoff' budget-exhausted
replace_literal "$failure_history_success_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  '"terminalReason": "budget-exhausted"' '"terminalReason": null'
if bash "$repository_root/scripts/validate-kos.sh" "$failure_history_success_root" >/dev/null 2>&1; then
  echo "FAIL  failure history was cleared into successful-handoff" >&2
  exit 1
fi

missing_manifest_root="$fixture_root/missing-manifest"
prepare_project "$missing_manifest_root"
sed -e 's/{{REQUIRED}}/FILLED/g' \
  "$repository_root/templates/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  > "$missing_manifest_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md"
if bash "$repository_root/scripts/validate-kos.sh" "$missing_manifest_root" >/dev/null 2>&1; then
  echo "FAIL  H-01 run without a frozen manifest produced a false-green" >&2
  exit 1
fi

missing_run_root="$fixture_root/missing-run"
prepare_project "$missing_run_root"
sed -e 's/{{REQUIRED}}/FILLED/g' \
  "$repository_root/templates/docs/HUMAN_OPERATED_EVIDENCE_MANIFEST.md" \
  > "$missing_run_root/docs/HUMAN_OPERATED_EVIDENCE_MANIFEST.md"
if bash "$repository_root/scripts/validate-kos.sh" "$missing_run_root" >/dev/null 2>&1; then
  echo "FAIL  H-01 frozen manifest without a run contract produced a false-green" >&2
  exit 1
fi

legacy_root="$fixture_root/legacy"
prepare_project "$legacy_root"
bash "$repository_root/scripts/validate-kos.sh" "$legacy_root" >/dev/null

echo "PASS  H-01 structure, cross-binding, digest, state invariants and optional-absence fixtures"
