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

if [[ $status -eq 0 ]]; then
  echo "PASS  structural KOS checks completed"
  echo "NOTE  this does not approve Product, Architecture, Quality, or Release gates"
fi

exit "$status"
