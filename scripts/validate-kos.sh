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

if [[ -f "$legacy_profile" ]] && rg -n 'TODO|UNKNOWN' "$legacy_profile" >/dev/null; then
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
