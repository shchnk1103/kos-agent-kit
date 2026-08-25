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

negative_root="$fixture_root/negative"
prepare_project "$negative_root"
cp "$repository_root/templates/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  "$negative_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md"
if bash "$repository_root/scripts/validate-kos.sh" "$negative_root" >/dev/null 2>&1; then
  echo "FAIL  unfilled H-01 contract produced a false-green" >&2
  exit 1
fi

positive_root="$fixture_root/positive"
prepare_project "$positive_root"
sed -e 's/TODO/FILLED/g' -e 's/UNKNOWN/FILLED/g' \
  "$repository_root/templates/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  > "$positive_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md"
bash "$repository_root/scripts/validate-kos.sh" "$positive_root" >/dev/null

malformed_root="$fixture_root/malformed"
prepare_project "$malformed_root"
sed -e 's/TODO/FILLED/g' -e 's/UNKNOWN/FILLED/g' \
  -e '/"observedSnapshotPointer"/d' \
  "$repository_root/templates/docs/HUMAN_OPERATED_EVIDENCE_RUN.md" \
  > "$malformed_root/docs/HUMAN_OPERATED_EVIDENCE_RUN.md"
if bash "$repository_root/scripts/validate-kos.sh" "$malformed_root" >/dev/null 2>&1; then
  echo "FAIL  incomplete H-01 contract produced a false-green" >&2
  exit 1
fi

legacy_root="$fixture_root/legacy"
prepare_project "$legacy_root"
bash "$repository_root/scripts/validate-kos.sh" "$legacy_root" >/dev/null

echo "PASS  H-01 negative, positive, malformed and optional-absence fixtures"
