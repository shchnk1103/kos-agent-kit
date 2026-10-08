# Authorization: AUTH-KOS-WORKSPACE-001-R2-BRANCH-DELETE — KOS-WORKSPACE-001 R2 远端分支删除（delete_task_remote_branch）

```kos-record
{
  "schema_version": {"major": 1, "minor": 0},
  "record_id": "AUTH-KOS-WORKSPACE-001-R2-BRANCH-DELETE",
  "record_type": "authorization",
  "title": "KOS-WORKSPACE-001 R2 remote branch deletion authorization (delete_task_remote_branch, bounded R2 carrier branches)",
  "status": "consumed",
  "updated_at": "2026-10-08T15:50:00+08:00",
  "revalidation_triggers": ["scope_changed", "authority_revoked", "resource_ledger_changed", "phase_doc_digest_changed", "independent_review_findings"],
  "parent_refs": ["KOS-WORKSPACE-001", "PD-KOS-WORKSPACE-001-PHASE-R2"],
  "authorization": {
    "action": "delete_task_remote_branch",
    "target": "KOS-WORKSPACE-001",
    "artifact_bindings": [
      {"kind": "sha256", "identity": "kos.resource-ledger rows @ KOS-WORKSPACE-001 @ 2c19376eb903c7b4f918a679eb8054f8293e79fd", "sha256": "16382c62f2f9446d1f35967969f351eeb56d79311d76c731613e6af023f6c40e"}
    ],
    "scope": "delete_task_remote_branch for KOS-WORKSPACE-001 under docs/design/kos-workspace-001-phase-R2.md (sha256 7e46d4411e407a3ef381417129dc21daf7f91cd11fc837152df44c78cc395b55) sections 4.2 and 8.2 and narrowing conditions N-1..N-6 of the approval text (sha256 d122f7138e75478ce3300c329a1e29f3aacdbcdaaec43f3415cc3c7780be3777): repository github.com/shchnk1103/kos-agent-kit; res_id whitelist empty (RES-8 is handled only by the one-time exception of section 4.2, not by this AUTH); bounded future class: kind branch, release_trigger pr_merge, owner KOS-WORKSPACE-001/executor, ref prefix kos-workspace-001/r2- (including kos-workspace-001/r2-rec-), at most 15 rows; bound merge authorizations: PD-KOS-WORKSPACE-001-PHASE-R2#M-S0b, PD-KOS-WORKSPACE-001-PHASE-R2#M-S1..S9, PD-KOS-WORKSPACE-001-PHASE-R2#M-REC (the S10 branch is not covered); every deletion only after all section 4.2 predicates pass, without any force-type argument, with a receipt",
    "exclusions": ["default_or_protected_branch", "pr_not_merged", "remote_head_mismatch", "other_task", "row_outside_snapshot_or_bounds", "path_not_in_ledger", "force_flags", "cleanup_task_resources", "merge", "tag", "release"],
    "issuer_role": "Human Product Owner DoubleShy0N acting as Product Lead",
    "decision_source": "PD-KOS-WORKSPACE-001-PHASE-R2",
    "issued_at": "2026-09-30T14:36:00+08:00",
    "expires_at": "2026-12-31T23:59:59+08:00",
    "supersedes_ref": null,
    "consumption_state": "consumed"
  },
  "extensions": {
    "kos.resource-ledger": {
      "version": "1.0-proposed",
      "repository": "github.com/shchnk1103/kos-agent-kit",
      "res_id_whitelist": [],
      "bounded_class": {"kind": "branch", "release_trigger": "pr_merge", "owner": "KOS-WORKSPACE-001/executor", "ref_prefix": "kos-workspace-001/r2-", "max_rows": 15},
      "merge_authorizations": ["PD-KOS-WORKSPACE-001-PHASE-R2#M-S0b", "PD-KOS-WORKSPACE-001-PHASE-R2#M-S1..S9", "PD-KOS-WORKSPACE-001-PHASE-R2#M-REC"],
      "snapshot_commit": "2c19376eb903c7b4f918a679eb8054f8293e79fd"
    }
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

- **A-01 链：** Assignment [`KOS-WORKSPACE-001`](../assignments/KOS-WORKSPACE-001.md) `extensions["kos.resource-ledger"].authorization_refs` →
  本 AUTH → `decision_source` [`PD-KOS-WORKSPACE-001-PHASE-R2`](../product-decisions/KOS-WORKSPACE-001-phase-R2-approval.md)（`accepted`）。
  本 AUTH 不进 Assignment 顶层 `authorization_refs`。
- **形态：** 按 phase doc §8.2 与 §4.2（D-5 (i)）。`scope` 与 `extensions["kos.resource-ledger"]` 逐字互相镜像；extension `version` 为
  `"1.0-proposed"`（D:42–44，D-14 (a)，R2A-25）。
- **`artifact_bindings`：** S0b 基准提交（S0a squash commit `2c19376eb903c7b4f918a679eb8054f8293e79fd`）上 Assignment envelope `rows` 的规范化
  digest，按 phase doc §7.4 第 3 项命令计算（`16382c62f2f9446d1f35967969f351eeb56d79311d76c731613e6af023f6c40e`）。
- **执行前谓词与固定下限：** phase doc §4.2 谓词 1–6；`exclusions` 为 §4.2 固定下限 11 个（adopter 只能增加）；谓词 3 的 403 规则受
  批准确认原文 N-1、N-5 约束，删除后复核受 N-2 约束。本 Assignment 的判定以 §7.4 人工核对为权威依据（D-14 (a)）。
- **不覆盖：** RES-8（按 §4.2 一次性例外处理）；S10 分支（其 merge 由 Human 单独确认，T4）。
- **`expires_at`：** `2026-12-31T23:59:59+08:00`，由 Human 逐字写出。先到期则剩余行按 D-1 (C) 另请 Human 授权。
- **消费：** 保持 `unconsumed`；在删除最后一个覆盖行（S9 分支，于 S10 删除）的记录 PR 中标 `consumed`。
- **签发：** 由 Executor 按批准 Decision 记录；Executor 未作出任何授权决定。
- **消费（2026-10-08 追加；S10 PR [#32](https://github.com/shchnk1103/kos-agent-kit/pull/32) 写回提交）：** 最后两个覆盖行 RES-21（`kos-workspace-001/r2-fix-2-carried-batch`，`#M-S1..S9`，before `76bac97…`）与 RES-22（`kos-workspace-001/r2-rec-2-fix2-t3`，`#M-REC`，before `cd57f14…`）
  已于 2026-10-08 15:42:34–15:43:04 +08:00 按本 AUTH 删除并在本提交写回（receipt 见 Assignment History 2026-10-08 15:43 条目）。上文“S9 分支”写于 FIX-2 / REC-2 两行登记之前；最后一个覆盖行为 RES-22（Human 2026-10-08 15:40 +08:00 的 R2 收尾确认（逐字见 Assignment History 2026-10-08 15:43 条目）；S10 执行草案 Rev 2 [`human-seen/2026-10-08-1455-S10-execution-draft-rev2.md`](../product-decisions/human-seen/2026-10-08-1455-S10-execution-draft-rev2.md) 第 3.6 节）。
  故标 `status: consumed`、`consumption_state: consumed`（随 S10 合并进入 `main`）。有界类别共 15 行（RES-9..23，上限 15）；RES-23（S10 分支）不在覆盖范围内（上文“不覆盖”），按 T4 保持 `live`。上文各条描述签发时的状态，按 append-only 不改。
