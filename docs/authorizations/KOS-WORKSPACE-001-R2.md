# Authorization: AUTH-KOS-WORKSPACE-001-R2 — KOS-WORKSPACE-001 阶段 R2（phase_execution）

```kos-record
{
  "schema_version": {"major": 1, "minor": 0},
  "record_id": "AUTH-KOS-WORKSPACE-001-R2",
  "record_type": "authorization",
  "title": "KOS-WORKSPACE-001 phase R2 authorization (phase_execution, phase doc Rev 4)",
  "status": "consumed",
  "updated_at": "2026-10-09T21:02:00+08:00",
  "revalidation_triggers": ["scope_changed", "authority_revoked", "baseline_changed", "phase_doc_digest_changed", "plan_digest_changed", "design_digest_changed", "plan_revision_substantive", "independent_review_findings"],
  "parent_refs": ["KOS-WORKSPACE-001", "PD-KOS-WORKSPACE-001-PHASE-R2"],
  "authorization": {
    "action": "phase_execution",
    "target": "KOS-WORKSPACE-001",
    "artifact_bindings": [
      {"kind": "sha256", "identity": "docs/design/kos-workspace-001-phase-R2.md", "sha256": "7e46d4411e407a3ef381417129dc21daf7f91cd11fc837152df44c78cc395b55"},
      {"kind": "sha256", "identity": "docs/design/kos-workspace-001-plan.md", "sha256": "b5082eadb93800652cea3937e6b0c7afd4184772bce6656878706a4543829b24"},
      {"kind": "sha256", "identity": "docs/design/kos-workspace-001-resource-ledger-lease-planning.md", "sha256": "921deb99e2020d14c838ab5fe86381d3f7c6acdbc6695c1d0a36004fed37f0b5"}
    ],
    "scope": "KOS-WORKSPACE-001 phase R2 only, as specified in docs/design/kos-workspace-001-phase-R2.md (sha256 7e46d4411e407a3ef381417129dc21daf7f91cd11fc837152df44c78cc395b55, git blob 622aaf020763313bc68dc533be49d86a54561693): sub-steps S1-S9 limited to the files listed per sub-step, plus, for each of them and for record-only write-back PRs under section 4.3 T2/T3 (branch kos-workspace-001/r2-rec-<n>-<slug>), docs/assignments/KOS-WORKSPACE-001.md limited to the envelope extensions[\"kos.resource-ledger\"] and updated_at, the derived Resource Ledger table, the Current Status mirror, append-only History entries, and in S1 only the lifecycle change ready -> active, plus the append-only R2 evidence record; merge of each PR only under the separate merge clauses of the approval Decision; opt-in schemas, reference evaluators and tools; fixture tests in temporary directories only; templates; ops contracts and registry; CHANGELOG Unreleased entry; no host resource is touched",
    "exclusions": ["core_change", "record_schema_v1_change", "validator_default_change", "required_mode_enable", "adopter_change", "host_or_environment_action", "real_environment_operation", "cleanup_task_resources", "remote_branch_delete", "version_change", "merge", "tag", "release"],
    "issuer_role": "Human Product Owner DoubleShy0N acting as Product Lead",
    "decision_source": "PD-KOS-WORKSPACE-001-PHASE-R2",
    "issued_at": "2026-09-30T14:36:00+08:00",
    "expires_at": "2026-12-31T23:59:59+08:00",
    "supersedes_ref": null,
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

- **A-01 链：** Assignment [`KOS-WORKSPACE-001`](../assignments/KOS-WORKSPACE-001.md)（`authorization_action: phase_execution`）→ 本 AUTH →
  `decision_source` [`PD-KOS-WORKSPACE-001-PHASE-R2`](../product-decisions/KOS-WORKSPACE-001-phase-R2-approval.md)（`accepted`；Human
  2026-09-30 14:24 Asia/Shanghai 逐字确认批准确认原文 sha256 `d122f7138e75478ce3300c329a1e29f3aacdbcdaaec43f3415cc3c7780be3777`）。
- **形态：** 按 phase doc §8.1（D-4：`action: phase_execution`）；`artifact_bindings` 以 `kind: sha256` 绑定 phase doc Rev 4、plan Rev 3 与设计 Rev 3（D:510）。
- **`supersedes_ref: null`：** 跨 action 的阶段切换不使用 `supersedes_ref`（Architecture round 2 核对 §3）；前一 AUTH
  [`AUTH-KOS-WORKSPACE-001-PLAN-2`](KOS-WORKSPACE-001-plan-only-2.md) 按 D-3 (i) 标 `consumed`，接续关系写在 Assignment History 与
  `extensions["kos.planning"].authorization_history`。本 AUTH 上不放任何 `kos.*` extension。
- **`issuer_role`** 逐字等于 Assignment `responsibilities.product_approver`（KOS2437）。
- **`expires_at`：** `2026-12-31T23:59:59+08:00`，由 Human 逐字写出（批准确认原文第 8 项）。
- **范围边界：** `merge` 与 `remote_branch_delete` 留在 exclusions：merge 由批准 Decision 的 M-S0b / M-S1..S9 / M-REC 条款授权（D-2），
  分支删除由 [`AUTH-KOS-WORKSPACE-001-R2-BRANCH-DELETE`](KOS-WORKSPACE-001-R2-branch-delete.md)（D-5）与 RES-8 一次性例外授权。
  finding 类 trigger 对本 AUTH 的效果按 phase doc §6.3（D-13）。
- **消费：** 保持 `unconsumed`，在 S10 标 `consumed`（phase doc X7）。
- **签发：** 由 Executor 按批准 Decision 记录；Executor 未作出任何授权决定。

- **消费（2026-10-09 追加；R5 S1 c1，尚未推送）：** Human 2026-10-08 15:58 的 R2A 裁定把消费推迟到下一阶段 Entry。本提交同时写入 [`AUTH-KOS-WORKSPACE-001-R5`](KOS-WORKSPACE-001-R5.md)、把 Assignment 顶层 `authorization_refs` 改为该 AUTH，并把本记录标为 `consumed`。消费不早于这次切换。依据：`PD-KOS-WORKSPACE-001-PHASE-R5` 与 [`human-seen/2026-10-08-1600-S10-R2A-ruling-draft.md`](../product-decisions/human-seen/2026-10-08-1600-S10-R2A-ruling-draft.md)。上文各条描述签发时的状态，按 append-only 不改。
