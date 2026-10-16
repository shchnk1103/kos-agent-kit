# Assignment: <TASK-ID — Title>

```kos-record
{
  "schema_version": {"major": 1, "minor": 0},
  "record_id": "TASK-ID",
  "record_type": "assignment",
  "title": "Title",
  "lifecycle": "assignment_pending",
  "current_phase": "Awaiting complete Assignment Decision",
  "authorization_action": "TODO: bounded action",
  "updated_at": "TODO: ISO-8601 with timezone",
  "revalidation_triggers": ["scope_changed"],
  "authorization_refs": ["AUTH-TASK-ID"],
  "responsibilities": {
    "domain_owner": "UNKNOWN",
    "executor": "UNKNOWN",
    "environment_executor": "UNKNOWN",
    "human_dependency": "UNKNOWN",
    "architecture_reviewer": "UNKNOWN",
    "quality_reviewer": "UNKNOWN",
    "product_approver": "UNKNOWN"
  }
}
```

## Current Status

| Field | Value |
|---|---|
| Lifecycle | assignment_pending |
| Current Phase | Awaiting complete Assignment Decision |
| Material non-claims | |
| Next handoff / decision | |
| Residuals | None / link |

---

## Authority

- Assignment Authority: Product Lead
- Decision Source / Date:
- Product Approver:

## Boundary

- Scope:
- Non-goals:
- Required Inputs:

## Assignment

- Domain Owner: UNKNOWN
- Executor: UNKNOWN
- Environment Executor: UNKNOWN
- Human Dependency: UNKNOWN
- Architecture Reviewer: UNKNOWN
- Quality Reviewer: UNKNOWN

## Gates

- Entry Criteria:
- Exit Criteria:
- Stop Conditions:

## Authorization frontier（可选 A-01 / B-01）

- Current authorization chain: Assignment → Authorization → accepted Decision
- Current authorized action / target / scope / exclusions:
- Next Human decision (only if needed): action, scope, immediate effect, governing record, exclusions

`Current Status` 和本节均为 derived presentation。任何链路缺失、冲突、过期、被替代、已消费或范围扩大时，写 `UNKNOWN` 并请求决定；不得推断授权。

## Stage dependencies (optional)

仅当任务含不同阶段依赖时填写：当前已授权动作、该阶段 Entry、依赖 owner 与解除证据、停止边界。
未来 Gate 不等于当前 Entry；不得用此表绕过全局 Entry 或必填 UNKNOWN。采用执行包的项目参考
Kit `ops/agent-execution.md`，由 Assignment Authority 确认阶段划分。

## Environment reservation（可选 L-02）

仅当项目采用 Kit `ops/workspace-resources.md` 第六节时填写。reservation 只是声明，不是授权，也不创建 lease。
写入 envelope `extensions["kos.environment-reservation"]`（schema `kos-environment-reservation-v1`）：

```json
{
  "version": "1.0",
  "needs": [],
  "env_policy": "none",
  "reservations": []
}
```

- `needs` 非空时 `env_policy` 不得为 `null` 或 `none`（`reservation_unresolved`）；每个 reservation 写 `kind`、`allowed_ops`、`release_trigger`，可选 `base_env_id`、`resource_id`、`lease_ref`。
- `base_env_id` 指向的环境是只读模板：不 boot 用于测试、不 erase、不 delete。
- 未解析的值写 `null` 并加 `"resolution_state": "unresolved"`；不得写 `unknown` / `todo` 字面值（KOS2219）。

## Resource Ledger（可选 L-01）

仅当项目采用 Kit `ops/workspace-resources.md` 第二节时填写。canonical 形式是 envelope `extensions["kos.resource-ledger"]`（schema `kos-resource-ledger-v1`）；
本节表格是 envelope 的派生视图，逐字重复 envelope 的值（commit 写全长 SHA），省略的列须在表前声明；冲突时以 envelope 为准。

```json
{
  "version": "1.0",
  "rows": [
    {
      "res_id": "RES-1",
      "kind": "branch",
      "host": "<hosting-domain>",
      "locator": "<remote>:<branch>",
      "owner_lane": "<TASK-ID>/executor",
      "owner": "<TASK-ID>/executor",
      "created_at": "<ISO-8601 with timezone>",
      "created_at_source": "executor_clock",
      "baseline": "<40-hex commit>",
      "retention": {"class": "ephemeral"},
      "release_trigger": "pr_merge",
      "state": "live",
      "pr_ref": {"number": 1, "head_sha": null, "merge_commit": null, "merge_authorization_ref": "<Decision ID>#<clause>"}
    }
  ],
  "authorization_refs": []
}
```

| res_id | kind | host | locator | owner_lane | owner | created_at | baseline | retention | release_trigger | state |
|---|---|---|---|---|---|---|---|---|---|---|

- `state` 取 `live` / `retained` / `released` / `observed_absent` / `release-failed` / `transferred`；`released` 与 `observed_absent` 须有 `release_evidence`（`method` 为平台可观察方式，命令陈述只写 `executor_statement`）。
- 分支行在该分支第一个推送提交中登记（`created_at_source: executor_clock`），同一 PR 内至多一次更正为 `platform_event`；`pr_merge` 分支行的 `pr_ref`：`head_sha` / `merge_commit` 合并前为 `null`（`t1-t5`：下一个记录 PR 补齐；`w-doc-1`：省略，查询派生，定稿时写入），`number` 在 PR 创建后填写（骨架中的 `1` 只是整数占位，schema 要求 ≥ 1 的整数）。
- `authorization_refs` 只列 cleanup（`cleanup_task_resources`）与远端分支删除（`delete_task_remote_branch`）等非阶段 AUTH；它们不进顶层 `authorization_refs`。extension 引用只是指针，被引用的 AUTH 须满足与顶层引用相同的
  A-01 检查；参与授权解析的 `kos.*` 命名空间或版本无法解释时一律 `UNKNOWN`。
- reconcile 报告与删除 receipt 以 append-only 条目写入 History；closeout 前每行须为终态（`kos-ledger-check --closeout`）。

## Planning（可选 F-01）

仅当项目采用 Kit `ops/planning-lifecycle.md` 时填写。写入 envelope `extensions["kos.planning"]`（schema `kos-planning-v1`）；
plan 与 phase doc 模板见 `docs/plans/_plan_template.md`、`docs/plans/_phase_template.md`。

```json
{
  "version": "1.0",
  "plan_path": "docs/plans/<TASK-ID>/plan.md",
  "plan_revision": 1,
  "plan_sha256": "<64-hex>",
  "plan_git_blob": "<40-hex>",
  "plan_ref": "<Plan Approval Decision ID>",
  "plan_approval_state": "accepted",
  "phase_docs": [
    {"phase": "P1", "path": "docs/plans/<TASK-ID>/phase-P1.md", "revision": 1, "sha256": "<64-hex>", "git_blob": "<40-hex>", "decision_ref": "<Phase Decision ID>", "approval_state": "accepted"}
  ],
  "authorization_history": [
    {"auth_ref": "<AUTH ID>", "action": "plan_only", "state": "consumed", "replaced_by": "<AUTH ID>", "decision_ref": "<Decision ID>"}
  ]
}
```

- Plan Approval 之前 `authorization_action` 只能是 `plan_only`，且所有 AUTH 含 exclusion `source_change`；被绑定的 plan / phase doc 不含可变状态头，状态只写在本 Assignment。
- 子步骤另行签发的 AUTH 与已被替换的阶段 AUTH 登记在 `authorization_history`，使工具能从 envelope 到达。

## Handoff

- Handoff Target: UNKNOWN
- Required Handoff Content:
- Revalidation Trigger:

## History

阶段日志和关闭清单放在这里。

> Envelope 是 lifecycle/current phase 的 canonical owner；上表为 derived
> mirror。进入 `ready` 或 `active` 前必须替换全部 `UNKNOWN`。
