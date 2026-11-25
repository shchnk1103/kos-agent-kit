#!/usr/bin/env bash
# new_task_dir.sh —— 为任务 ID 创建标准目录结构（instructions/reports/scratch/packets）。
# 用法：new_task_dir.sh [--project NAME] TASK-ID
# 项目名解析优先级：--project CLI > KOS_PROJECT 环境变量 > 当前目录名（合法时）> default。
# 工作区根：KOS_HOME 环境变量，缺省 ~/.kos-work。
set -euo pipefail
usage() { echo "usage: new_task_dir.sh [--project NAME] TASK-ID" >&2; exit 2; }
project=""
id=""
while [ $# -gt 0 ]; do
  case "$1" in
    --project) [ $# -ge 2 ] || usage; project="$2"; shift 2;;
    -h|--help) usage;;
    -*) echo "unknown option: $1" >&2; usage;;
    *) if [ -n "$id" ]; then echo "unexpected argument: $1" >&2; usage; fi; id="$1"; shift;;
  esac
done
[ -n "$id" ] || usage
[[ "$id" =~ ^[A-Z0-9][A-Z0-9-]*$ ]] || { echo "invalid task id: $id" >&2; exit 2; }
if [ -z "$project" ]; then project="${KOS_PROJECT:-}"; fi
if [ -z "$project" ]; then
  base="$(basename "$PWD")"
  if [[ "$base" =~ ^[A-Za-z0-9][A-Za-z0-9_-]*$ ]]; then project="$base"; else project="default"; fi
fi
[[ "$project" =~ ^[A-Za-z0-9][A-Za-z0-9_-]*$ ]] || { echo "invalid project name: $project" >&2; exit 2; }
home="${KOS_HOME:-$HOME/.kos-work}"
d="$home/$project/$id"
if [ -e "$d" ]; then echo "EXISTS: $d — use a new id or a revision package; never overwrite" >&2; exit 1; fi
mkdir -p "$d/instructions" "$d/reports" "$d/scratch" "$d/packets"
echo "$d"
