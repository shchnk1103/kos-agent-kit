# 可选 Orchestration Plan 与跨 Provider Handoff 模板

本模板是 `ops/agent-orchestration.md`（AI 编排可选包）的采用项目可复制内容。只有项目经自身
Upgrade Review 采用该可选包后，才在本文件填入自身字段；不采用则忽略本文件。它不创建
Assignment、授权、Gate 结论或 schema 强制。采用时把该可选包纳入你项目的 Source of Truth
导航，并按你的 Reading Map 习惯命名其指针。

## 可选 Orchestration Plan（粘贴进 Assignment）

多 agent 或多 provider 工作应在其 Assignment 中加入一份精简 plan。单 agent 任务可写
`Not Applicable — one lane, no delegation`，不必填整张表。

| 字段 | 值 |
|---|---|
| Work Item | <稳定 Assignment/Program 身份> |
| Lane ID | <executor / architecture / quality / 其他稳定逻辑责任> |
| Role and authority | <Executor / Reviewer / Owner 边界；无 runtime 派生权威> |
| Capability / reasoning demand | <可移植最小 `C* + E*`，例如 `C1 + E1`> |
| Provider fact sheet | <带日期与来源的当前 model/effort/runtime 功能描述> |
| Routing policy | <已批准映射与 owner；`UNKNOWN` 阻止 lane 启动> |
| Runtime selection | <精确观测到的 provider/model/effort/runtime provenance> |
| Governance baseline | <采用的 Kit release/policy 基线与迁移模式，见下方 YAML> |
| Review round | <该稳定 lane 的正整数轮次；绑定精确基线与 packet digest> |
| Frozen baseline | <commit、artifact、evidence 或输入集> |
| Review question / claims | <本 lane 判断的精确 claims；不是 reviewer 自选议题> |
| Review target set | <允许读取的文件/artifact 与必要 context-only 输入> |
| Exclusions / read-write boundary | <精确排除项、可写入位置和只读区域> |
| Allowed tools / operations | <允许的文件、搜索、命令或应用操作；明确禁止操作> |
| Access / data limits | <允许的仓库/主机/账户/数据类别及禁止接触的 secret/user data> |
| Acceptance / output | <每项正向通过条件、完整覆盖要求、partial/conditional 处理、findings 格式与位置> |
| Review budget / checkpoint record | <时限/turn/tool-call 上限、检查点频率、消耗/覆盖记录位置与耗尽动作> |
| Scope/budget-change authority / stop | <谁可批准精确扩围；超出时如何报告并停止> |
| Writer lease | <精确可变边界、基线、writer、释放点与 receiver 确认> |
| Parallelizable | <Yes/no 加依赖理由> |
| Continuity policy | <默认继续，或经复审的例外> |
| Replacement triggers | <需要 handoff 到新 runtime 实例的条件> |
| Replacement decision authority | <可批准 replacement 或 lane split 的角色> |
| Data/provider policy | <数据类、已批准 provider/环境、redaction 与 secret/tool 策略> |
| Open findings / residuals | <稳定 ID 与处置> |
| Fallback / stop | <顺序、更强 provider/model、replacement 或 Human dependency> |

### Governance baseline（可选记录）

```yaml
governance_baseline:
  kit_release: <采用的 Kit release，例如 v0.6.0；或 UNKNOWN>
  adoption_mode: pinned | current_project_default | opt_in_migration
  effective_from:
    commit: <exact commit 或 UNKNOWN>
    review_round: <exact round 或 not-applicable>
  previous_baseline: <release/policy 指针 或 not-applicable>
  upgrade_decision: <canonical decision 指针 或 not-applicable>
```

- `current_project_default` 只在创建时解析一次为具体 `kit_release` + `effective_from`，绝不跟随
  后续采用；Assignment 仍 Active 时项目采用新 Release，必须先重记为 `pinned`（或经
  checkpointed `opt_in_migration`）再执行下一合法动作。
- 既有 Active Assignment 的初始基线 = 其创建时项目最后记录的已采用 Kit baseline 或最近冻结
  review round（从 `UPGRADE_STATUS` 与 review records 推导），绝不是新采用默认。
- 缺失/未决的必要值保持 `UNKNOWN` 并停止；不能用项目默认或分支 merge 推断。

## 跨 Provider / Runtime Handoff

lane 更换 provider 或 runtime 实例时，用下列字段构建仓库 handoff。接收 AI 按冻结基线重验证易变
事实，不把前一 provider 的摘要、模型强度或声称的 pass 当作权威。

```text
work_item_id:
lane_id:
review_round (if applicable):
role_and_authority:
capability_and_reasoning_demand:
provider_fact_sheet_and_routing_policy:
governance_baseline_and_effective_boundary:
previous_provider_model_runtime (provenance only):
replacement_reason:
replacement_decision_authority:
frozen_baseline:
scope_and_non_goals:
read_write_boundary:
completed_outputs:
open_findings_and_residuals:
review_conclusion:
evidence_references_and_exact_validation:
data_classification_and_redaction:
approved_provider_and_environment:
permission_and_sandbox_delta:
secret_and_tool_policy:
pending_external_side_effects:
unknowns_and_stop_conditions:
next_legal_action_and_handoff_target:
packet_version_generated_at_digest:
canonical_record_pointer:
```

## 采用前检查

- [ ] 项目已在 Upgrade Review 中记录采用 `ops/agent-orchestration.md`（AI 编排可选包）。
- [ ] 每个填此模板的字段都有 owner 与来源；`UNKNOWN` 是诚实状态但会阻止 lane 启动。
- [ ] Review lane 与 findings 在 provider/runtime 更换后保持连续；replacement 不新建 lane。
- [ ] 多写者冲突已被 writer lease 串行化或停止；没有第二个并发 writer。
- [ ] 本文件未把项目特有结论写成 KOS 通用规则。
