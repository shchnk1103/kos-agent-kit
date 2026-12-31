#!/bin/bash
# kos-block.sh —— 生成"参数文件 + 3 行派发块"，哈希一律由本脚本实测，不手抄。
# 用法：
#   kos_block.sh <名字（角色）> <步骤说明> <包路径> <参数文件路径> <块文件路径> [--next "<下一步首行>"] [键=值 ...]
# 键名以 _path 结尾的值按文件路径处理：参数文件里写成  键: 路径（SHA-256 实测）；其余键原样写成  键: 值。
# 例：kos_block.sh "Quinn（Quality·原独立质量会话）" "A3 质量复核 M2" /…/task-package-quality.md /…/params-q1.txt /…/next-block-q1.txt \
#       --next "下一步：贴给 Quinn（Quality·原独立质量会话）" executor_report_path=/…/executor-report-impl.md commit=3513… N=1 K=1
# 队列把关（kos-q.py gate）与 CURRENT.json 状态机（kos_current.py）都调用同目录脚本；
# 各脚本按其自身工作根解析规则处理环境变量。
# 资源锁（--resource）依赖同目录 kos-lock.py：缺失时拒绝生成派发文件。
set -eu
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
who="$1"; step="$2"; pkg="$3"; params="$4"; block="$5"; shift 5
next=""; kv=()
task_dir=""; task_id=""; active_step=""; role=""; auth_path=""; expect_rev="0"; claim_id=""; updated_by=""
queue_id=""; queue_why=""; session=""
build_intent=""; cas_path=""; derived_data_path=""; scheme=""; destination=""
preflight=0
resources=()
while [ $# -gt 0 ]; do
  case "$1" in
    --next) next="$2"; shift 2;;
    --queue-id) queue_id="$2"; shift 2;;
    --queue-why) queue_why="$2"; shift 2;;
    --resource) resources+=("$2"); shift 2;;
    --session) session="$2"; shift 2;;
    --task-dir) task_dir="$2"; shift 2;;
    --task-id) task_id="$2"; shift 2;;
    --active-step) active_step="$2"; shift 2;;
    --role) role="$2"; shift 2;;
    --auth-path) auth_path="$2"; shift 2;;
    --expect-rev) expect_rev="$2"; shift 2;;
    --claim-id) claim_id="$2"; shift 2;;
    --updated-by) updated_by="$2"; shift 2;;
    --build-intent) build_intent="$2"; shift 2;;
    --cas-path) cas_path="$2"; shift 2;;
    --derived-data-path) derived_data_path="$2"; shift 2;;
    --scheme) scheme="$2"; shift 2;;
    --destination) destination="$2"; shift 2;;
    --preflight) preflight=1; shift;;
    *) kv+=("$1"); shift;;
  esac
done
validate_role() {
  local role="$1" roster="${KOS_ROSTER:-}" base cand
  [ -n "$role" ] || return 0
  if [ -z "$roster" ]; then
    base="${KOS_WORK_DIR:-${KOS_STATE_HOME:-${KOS_HOME:-}}}"
    if [ -n "$base" ]; then
      for cand in "$base/KOS-ROLES-001/roles/ROSTER.md" "$base/roles/ROSTER.md" "$base/ROSTER.md"; do
        if [ -f "$cand" ]; then roster="$cand"; break; fi
      done
    fi
  fi
  if [ -z "$roster" ] || [ ! -f "$roster" ]; then
    echo "STOPPED: 角色词表不可用，拒绝生成派发块（缺 ROSTER.md）：${role}" >&2
    exit 2
  fi
  python3 -I -B - "$role" "$roster" <<'ROLEPY'
import sys
role, path = sys.argv[1].strip(), sys.argv[2]
allowed = set()
for line in open(path, encoding="utf-8"):
    stripped = line.strip()
    if not stripped.startswith("|"):
        continue
    cells = [c.strip() for c in stripped.strip("|").split("|")]
    if not cells or set(cells[0]) <= set("-:") or cells[0] in ("名字", "部门池"):
        continue
    for cell in cells:
        if cell:
            allowed.add(cell.split("（")[0].strip())
            allowed.add(cell.strip())
if role not in allowed:
    print("STOPPED: 角色 %r 不是花名册中的标准部门/岗位角色；派发块拒绝生成" % role, file=sys.stderr)
    sys.exit(2)
ROLEPY
}
if [ -z "${KOS_BLOCK_FORCE:-}" ]; then
  for f in "$params" "$block"; do [ ! -e "$f" ] || { echo "输出文件已存在，拒绝覆盖（冻结输入可能同名）：${f}；换名，或明知故犯时设 KOS_BLOCK_FORCE=1" >&2; exit 3; }; done
fi
if [ -n "$task_dir" ]; then
  [ -n "$task_id" ] && [ -n "$active_step" ] && [ -n "$role" ] && [ -n "$auth_path" ] && [ -n "$updated_by" ] || {
    echo "O41 CURRENT.json 更新缺少必要参数（--task-id/--active-step/--role/--auth-path/--updated-by）" >&2
    exit 2
  }
  [ -f "$auth_path" ] || {
    echo "授权文件不存在，禁止越权生成下一站入口：$auth_path" >&2
    exit 2
  }
  [ -n "$build_intent" ] || {
    echo "O41 新派发任务必须显式指定 --build-intent (none|xcodebuild|xcode_test)" >&2
    exit 2
  }
fi
if [ -n "$role" ]; then
  validate_role "$role"
fi
if [ "$preflight" = "1" ]; then
  # CLEANUP-STAGE-4: 派发前校验——目标部门空闲席位 / 任务未被领取 / 无终态报告，
  # 缺一条就拒绝出块（kos_dispatch_preflight.py 打印具体原因，exit 1）。
  [ -n "$task_id" ] && [ -n "$role" ] || { echo "--preflight 需要 --task-id 与 --role" >&2; exit 2; }
  if [ -n "$task_dir" ]; then
    python3 -I -B "${SCRIPT_DIR}/kos_dispatch_preflight.py" --task-id "$task_id" --role "$role" --task-dir "$task_dir" \
      || { echo "PREFLIGHT REFUSED：拒绝出块（${task_id}）" >&2; exit 4; }
  else
    python3 -I -B "${SCRIPT_DIR}/kos_dispatch_preflight.py" --task-id "$task_id" --role "$role" \
      || { echo "PREFLIGHT REFUSED：拒绝出块（${task_id}）" >&2; exit 4; }
  fi
fi
if [ -z "$queue_id" ] && [ "${KOS_Q_GATE:-}" = "1" ] && [ -n "$task_id" ]; then
  queue_id="$task_id"
fi
if [ -n "$queue_id" ]; then
  gate_args=(gate "$queue_id")
  [ -n "$queue_why" ] && gate_args+=(--why "$queue_why")
  python3 -I -B "${SCRIPT_DIR}/kos_q.py" "${gate_args[@]}"
fi
if [ "${#resources[@]}" -gt 0 ]; then
  [ -f "$pkg" ] || { echo "包文件不存在：$pkg" >&2; exit 2; }
  for p in "${kv[@]+"${kv[@]}"}"; do
    k="${p%%=*}"; v="${p#*=}"
    case "$k" in
      *_path) [ -z "$v" ] || [ -f "$v" ] || { echo "文件不存在：$k=$v" >&2; exit 2; };;
    esac
  done
  if [ -z "$task_id" ]; then
    echo "传入 --resource 时必须提供 --task-id" >&2
    exit 2
  fi
  if [ -n "$session" ]; then
    session_val="$session"
  elif [ -n "$role" ]; then
    session_val="$role"
  else
    session_val="block"
  fi
  if [ -f "${SCRIPT_DIR}/kos-lock.py" ]; then
    python3 -I -B "${SCRIPT_DIR}/kos-lock.py" acquire --task "$task_id" --session "$session_val" "${resources[@]+"${resources[@]}"}"
  else
    echo "错误：同目录缺少 kos-lock.py，无法获取资源锁：$task_id / $session_val" >&2
    exit 2
  fi
fi
h() { shasum -a 256 "$1" | cut -d' ' -f1; }
[ -f "$pkg" ] || { echo "包文件不存在：$pkg" >&2; exit 2; }
{
  echo "参数文件（由 kos_block.sh 生成；SHA-256 均为生成时对文件实测）"
  echo "- package_path: ${pkg}（SHA-256 $(h "$pkg")）"
  for p in "${kv[@]+"${kv[@]}"}"; do
    k="${p%%=*}"; v="${p#*=}"
    case "$k" in
      *_path) [ -f "$v" ] || { echo "文件不存在：$k=$v" >&2; exit 2; }; echo "- $k: ${v}（SHA-256 $(h "$v")）";;
      *) echo "- $k: $v";;
    esac
  done
} > "$params"
if [ -n "$task_id" ]; then
  # Product contract convergence: task-dispatch blocks use the 7-line product
  # format (task, role, package, measured SHA-256, authorization, claim and
  # release footers). Legacy callers without --task-id keep the 3-line block.
  {
    echo "任务：${task_id}"
    echo "角色：${role:-$who}"
    echo "包路径：${pkg}"
    echo "SHA-256：$(h "$pkg")"
    echo "授权，直接执行"
    echo "领取：本人原子领岗——python3 tools/kos-board.py claim --role <角色行的成员表角色> --task ${task_id}；实名领取，禁止代领。"
    echo "终态报告落盘后立即本人交牌：python3 tools/kos-board.py set <领到的实名> idle ${task_id}；即使报告要转 Quality 复核或下一步另有安排，也必须先交牌——Quality/后续步骤另行领牌，PM 不代收。"
  } > "$block"
else
  {
    if [ -n "$next" ]; then echo "${next} · ${step}"; else echo "派给：${who} · ${step}"; fi
    echo "参数文件：${params}（SHA-256 $(h "$params")）；内含任务包路径与 SHA-256 及全部参数"
    echo "授权，直接执行"
  } > "$block"
fi
if [ -n "$task_dir" ]; then
  claim_args=()
  [ -n "$claim_id" ] && claim_args+=(--claim-id "$claim_id")
  build_args=(--require-explicit-intent --build-intent "$build_intent")
  [ -n "$cas_path" ] && build_args+=(--cas-path "$cas_path")
  [ -n "$derived_data_path" ] && build_args+=(--derived-data-path "$derived_data_path")
  [ -n "$scheme" ] && build_args+=(--scheme "$scheme")
  [ -n "$destination" ] && build_args+=(--destination "$destination")
  python3 -I -B "${SCRIPT_DIR}/kos_current.py" dispatch \
    --task-dir "$task_dir" \
    --task-id "$task_id" \
    --active-step "$active_step" \
    --role "$role" \
    --package-path "$pkg" \
    --params-path "$params" \
    --authorization-path "$auth_path" \
    --updated-by "$updated_by" \
    --expect-rev "$expect_rev" \
    "${build_args[@]}" \
    "${claim_args[@]+"${claim_args[@]}"}" >/dev/null
fi
echo "已写 $params 和 $block"
