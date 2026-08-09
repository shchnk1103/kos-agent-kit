#!/usr/bin/env bash
# 只读比较项目采用版本与上游 GitHub latest release；绝不修改项目或作出升级决定。
set -euo pipefail

project_root=${1:-.}
profile="$project_root/.kos/project.yaml"

if [[ ! -f "$profile" ]]; then
  echo "missing KOS project profile: $profile" >&2
  exit 2
fi

profile_value() {
  local key=$1
  awk -F: -v key="$key" '
    $0 ~ "^[[:space:]]*" key "[[:space:]]*:" {
      value = $2
      sub(/^[[:space:]]+/, "", value)
      sub(/[[:space:]]+#.*$/, "", value)
      gsub(/^['\"']|['\"']$/, "", value)
      print value
      exit
    }
  ' "$profile"
}

upstream_repository=$(profile_value upstream_repository)
adopted_version=$(profile_value adopted_version)

if [[ -z "$upstream_repository" || -z "$adopted_version" || "$upstream_repository" == "TODO" || "$adopted_version" == "TODO" ]]; then
  echo "profile must define upstream_repository and adopted_version" >&2
  exit 2
fi

if ! command -v gh >/dev/null 2>&1; then
  echo "gh CLI is required to query the upstream GitHub release" >&2
  exit 2
fi

latest_tag=$(gh api "repos/$upstream_repository/releases/latest" --jq .tag_name)
latest_version=${latest_tag#v}
normalized_adopted=${adopted_version#v}

if [[ "$latest_version" == "$normalized_adopted" ]]; then
  echo "KOS_UPSTREAM_STATUS=current"
  echo "KOS_ADOPTED_VERSION=$normalized_adopted"
  echo "KOS_LATEST_VERSION=$latest_version"
  if [[ -n "${GITHUB_OUTPUT:-}" ]]; then
    {
      echo "update_available=false"
      echo "latest_version=$latest_version"
    } >> "$GITHUB_OUTPUT"
  fi
  exit 0
fi

echo "KOS_UPSTREAM_STATUS=review-required"
echo "KOS_ADOPTED_VERSION=$normalized_adopted"
echo "KOS_LATEST_VERSION=$latest_version"
echo "Upgrade review is required; this script made no project changes."
if [[ -n "${GITHUB_OUTPUT:-}" ]]; then
  {
    echo "update_available=true"
    echo "latest_version=$latest_version"
  } >> "$GITHUB_OUTPUT"
fi
