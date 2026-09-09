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

## Handoff

- Handoff Target: UNKNOWN
- Required Handoff Content:
- Revalidation Trigger:

## History

阶段日志和关闭清单放在这里。

> Envelope 是 lifecycle/current phase 的 canonical owner；上表为 derived
> mirror。进入 `ready` 或 `active` 前必须替换全部 `UNKNOWN`。
