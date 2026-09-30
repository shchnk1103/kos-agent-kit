# Authorization: AUTH-KOS-WORKSPACE-001-PLAN-2 — KOS-WORKSPACE-001 plan_only（仅 R2 phase doc 起草）

```kos-record
{
  "schema_version": {"major": 1, "minor": 0},
  "record_id": "AUTH-KOS-WORKSPACE-001-PLAN-2",
  "record_type": "authorization",
  "title": "KOS-WORKSPACE-001 plan_only authorization 2 (R2 phase doc drafting only)",
  "status": "consumed",
  "updated_at": "2026-09-30T14:36:00+08:00",
  "revalidation_triggers": ["scope_changed", "authority_revoked", "plan_revision_substantive", "independent_review_findings"],
  "parent_refs": ["KOS-WORKSPACE-001", "PD-KOS-WORKSPACE-001-R1-CLOSEOUT"],
  "authorization": {
    "action": "plan_only",
    "target": "KOS-WORKSPACE-001",
    "artifact_bindings": [
      {"kind": "file", "identity": "docs/design/kos-workspace-001-plan.md", "sha256": "b5082eadb93800652cea3937e6b0c7afd4184772bce6656878706a4543829b24"},
      {"kind": "file", "identity": "docs/design/kos-workspace-001-resource-ledger-lease-planning.md", "sha256": "921deb99e2020d14c838ab5fe86381d3f7c6acdbc6695c1d0a36004fed37f0b5"}
    ],
    "scope": "plan_only: drafting the KOS-WORKSPACE-001 R2 phase doc (docs/design/kos-workspace-001-phase-R2.md) only, against plan Rev 3 and design Rev 3 as bound in artifact_bindings; authorizes no phase doc approval, no R2 or other phase AUTH, no implementation, no phase execution and no source_change",
    "exclusions": ["source_change", "phase_execution", "implementation", "phase_doc_approval", "phase_authorization_issuance", "host_or_environment_action", "cleanup_task_resources", "remote_branch_delete", "adopter_change", "version_change", "merge", "tag", "release"],
    "issuer_role": "Human Product Owner DoubleShy0N acting as Product Lead",
    "decision_source": "PD-KOS-WORKSPACE-001-R1-CLOSEOUT",
    "issued_at": "2026-09-30T11:12:00+08:00",
    "expires_at": "2026-10-31T23:59:59+08:00",
    "supersedes_ref": "AUTH-KOS-WORKSPACE-001-PLAN",
    "consumption_state": "consumed"
  }
}
```

## Current Status

| Field | Value |
|---|---|
| Status | consumed |

---

本记录只证明一项权威决定被记录。它不是认证令牌，也不能让工具仅凭 `status: active` 执行外部、
破坏性、merge 或 release 动作。

- **A-01 链：** Assignment [`KOS-WORKSPACE-001`](../assignments/KOS-WORKSPACE-001.md)
  （`authorization_action: plan_only`）→ 本 AUTH → `decision_source`
  [`PD-KOS-WORKSPACE-001-R1-CLOSEOUT`](../product-decisions/KOS-WORKSPACE-001-R1-closeout-decision.md)
  （`accepted`，CO-5；Human 2026-09-30 11:00 Asia/Shanghai 逐字确认）。
- **取代：** `supersedes_ref` = [`AUTH-KOS-WORKSPACE-001-PLAN`](KOS-WORKSPACE-001-plan-only.md)（已标 `superseded`）。
  前后 AUTH 的 `action`（`plan_only`）与 `target`（`KOS-WORKSPACE-001`）相同，被取代者为 `superseded`，满足现行 validator
  `_valid_authorization_supersession`，不触发 KOS2436（Architecture 核对记录 §3 选项 (ii)）。
- **`issuer_role`** 逐字等于 Assignment `responsibilities.product_approver`（现行 validator KOS2437 约定）。
- **范围：** 仅 R2 phase doc（`docs/design/kos-workspace-001-phase-R2.md`）的起草，依据 `artifact_bindings` 绑定的 plan Rev 3 与
  设计 Rev 3。它不授权：phase doc 的批准（需一份 `accepted` Decision）、R2 或任何阶段 AUTH 的签发、任何实现、阶段执行、
  脚本/代码/schema/validator/CI 修改、host 或环境动作、清理、远端分支删除、adopter 修改、版本、merge、tag 或 Release。
  起草结果的 PR 及其 merge、分支处理需另行由 Human 授权（HD2-2：merge 授权须写明是否删除 head 分支）。
- **`artifact_bindings`：** 绑定起草所依据的两份被批准正文（`PD-KOS-WORKSPACE-001-PLAN-REV3`、`PD-KOS-WORKSPACE-001-APPROACH-2`
  所绑定的字节）；任一字节变化使本 AUTH 需按 revalidation trigger 重新评估。phase doc 尚不存在，无法绑定。
- **`expires_at`：** `2026-10-31T23:59:59+08:00`。Human 的确认未指定到期时间；此值由 Executor 设定，只收窄授权（fail-closed；
  回应 ARCH-25 / R2-Q-13），Human 可另行更改。
- **消费：** 保持 `unconsumed`，直至 R2 phase doc 获批且 R2 AUTH 签发时，由该批准 Decision 写明本 AUTH 的处置（`consumed`，
  或其他路径；Architecture 核对 §3：跨 action 的阶段切换不使用 `supersedes_ref`）；处置写入 Assignment History。
- **签发：** 由 Executor 按 CO-5 与 Human 2026-09-30 11:00 Asia/Shanghai 的逐字确认记录；Executor 未作出任何授权决定。
- **消费（2026-09-30 追加）：** 按 [`PD-KOS-WORKSPACE-001-PHASE-R2`](../product-decisions/KOS-WORKSPACE-001-phase-R2-approval.md) PR2-9（D-3 (i)；
  Human 2026-09-30 14:24 Asia/Shanghai 逐字确认批准确认原文 sha256 `d122f7138e75478ce3300c329a1e29f3aacdbcdaaec43f3415cc3c7780be3777`），本 AUTH 于
  [`AUTH-KOS-WORKSPACE-001-R2`](KOS-WORKSPACE-001-R2.md) 签发时标 `consumed`：其唯一用途（R2 phase doc 起草）已完成，phase doc Rev 4（sha256
  `7e46d4411e407a3ef381417129dc21daf7f91cd11fc837152df44c78cc395b55`）已获批准。R2 AUTH 的 `supersedes_ref` 为 `null`（跨 action 不使用
  `supersedes_ref`），替换关系写入 Assignment History 与 `extensions["kos.planning"].authorization_history`。上文各条描述签发时的状态，按 append-only 不改。
