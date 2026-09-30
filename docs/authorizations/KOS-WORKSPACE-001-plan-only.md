# Authorization: AUTH-KOS-WORKSPACE-001-PLAN — KOS-WORKSPACE-001 plan_only

> **Superseded（S-03）：** 本 AUTH 已于 `2026-09-30 11:00 Asia/Shanghai` 经 Human 决定
> [`PD-KOS-WORKSPACE-001-R1-CLOSEOUT`](../product-decisions/KOS-WORKSPACE-001-R1-closeout-decision.md)（CO-5）标为
> `superseded`，由 [`AUTH-KOS-WORKSPACE-001-PLAN-2`](KOS-WORKSPACE-001-plan-only-2.md)（`plan_only`，仅 R2 phase doc 起草）取代。
> 下文为历史文本；“消费”一段所列两个选项均未采用（改为同 action 的取代，见 Architecture 核对记录 §3 选项 (ii)）。本 AUTH
> 从未被消费（`consumption_state` 保持 `unconsumed`），不再授权任何动作。

```kos-record
{
  "schema_version": {"major": 1, "minor": 0},
  "record_id": "AUTH-KOS-WORKSPACE-001-PLAN",
  "record_type": "authorization",
  "title": "KOS-WORKSPACE-001 plan_only authorization (planning documentation only)",
  "status": "superseded",
  "updated_at": "2026-09-30T11:12:00+08:00",
  "revalidation_triggers": ["scope_changed", "authority_revoked", "plan_revision_substantive", "independent_review_findings"],
  "parent_refs": ["KOS-WORKSPACE-001"],
  "authorization": {
    "action": "plan_only",
    "target": "KOS-WORKSPACE-001",
    "artifact_bindings": [],
    "scope": "plan_only: drafting and correcting KOS-WORKSPACE-001 planning-lifecycle documentation only (design, plan, phase doc drafts, Decision, review-disposition and Assignment records); authorizes no implementation, no phase execution and no source_change",
    "exclusions": ["source_change", "phase_execution", "implementation", "host_or_environment_action", "cleanup_task_resources", "remote_branch_delete", "adopter_change", "version_change", "merge", "tag", "release"],
    "issuer_role": "Human Product Owner DoubleShy0N acting as Product Lead",
    "decision_source": "PD-KOS-WORKSPACE-001-R1-HD",
    "issued_at": "2026-09-30T09:31:00+08:00",
    "expires_at": null,
    "supersedes_ref": null,
    "consumption_state": "unconsumed"
  }
}
```

## Current Status

| Field | Value |
|---|---|
| Status | superseded |
| Superseded by | [`AUTH-KOS-WORKSPACE-001-PLAN-2`](KOS-WORKSPACE-001-plan-only-2.md) |

---

本记录只证明一项权威决定被记录。它不是认证令牌，也不能让工具仅凭 `status: active` 执行外部、
破坏性、merge 或 release 动作。

- **A-01 链：** Assignment [`KOS-WORKSPACE-001`](../assignments/KOS-WORKSPACE-001.md)
  （`authorization_action: plan_only`）→ 本 AUTH → `decision_source`
  [`PD-KOS-WORKSPACE-001-R1-HD`](../product-decisions/KOS-WORKSPACE-001-R1-human-decisions.md)
  （`accepted`，HD-8）。
- **`issuer_role`** 逐字等于 Assignment `responsibilities.product_approver`（现行 validator KOS2437 约定）。
- **范围：** 严格为 `plan_only`（定义见设计 F-01“词汇”）。它不授权任何实现、阶段执行、脚本/代码/
  schema/validator/CI 修改、host 或环境动作、清理、远端分支删除、adopter 修改、版本、merge、tag 或
  Release。本次 R1 修订 PR 中新增的 CI workflow 由 HD-10、PR 的 squash-merge 由 HD-11 在
  `PD-KOS-WORKSPACE-001-R1-HD` 中单独授权，不由本 AUTH 授权。
- **消费：** 保持 `unconsumed`，直到 R2 阶段 AUTH 取代本 AUTH（本 AUTH 标 `superseded`）或 R1
  closeout 时标 `consumed`；替换写入 Assignment History。
- **签发：** 由 Executor 按 HD-8 与 Human 2026-09-30 09:10 Asia/Shanghai 的明示确认记录；Executor 未作出
  任何授权决定。
