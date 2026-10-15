# Authorization: AUTH-KOS-WORKSPACE-001-R5-BRANCH-DELETE — KOS-WORKSPACE-001 R5 远端分支删除（delete_task_remote_branch）

```kos-record
{
  "schema_version": {
    "major": 1,
    "minor": 0
  },
  "record_id": "AUTH-KOS-WORKSPACE-001-R5-BRANCH-DELETE",
  "record_type": "authorization",
  "title": "KOS-WORKSPACE-001 R5 remote branch deletion authorization (delete_task_remote_branch: RES-23 by name, at most two R5 carrier branches)",
  "status": "consumed",
  "updated_at": "2026-10-15T21:37:50+08:00",
  "revalidation_triggers": [
    "scope_changed",
    "authority_revoked",
    "resource_ledger_changed",
    "phase_doc_digest_changed",
    "independent_review_findings"
  ],
  "parent_refs": [
    "KOS-WORKSPACE-001",
    "PD-KOS-WORKSPACE-001-PHASE-R5"
  ],
  "authorization": {
    "action": "delete_task_remote_branch",
    "target": "KOS-WORKSPACE-001",
    "artifact_bindings": [
      {
        "kind": "sha256",
        "identity": "kos.resource-ledger rows @ KOS-WORKSPACE-001 @ 717d06eb40416abd714e2a26f68cf6f0834718c8",
        "sha256": "3d04c999e2c7cb8530895ee0d672ee42aa40c0f9a06f2fa76c15be52abd27405"
      },
      {
        "kind": "sha256",
        "identity": "docs/design/kos-workspace-001-phase-R5.md",
        "sha256": "3b69a71b5c671eaa4062f1c99f65f78251946730702d9147dcc911012ddb9b7a"
      }
    ],
    "scope": "delete_task_remote_branch for KOS-WORKSPACE-001 under docs/design/kos-workspace-001-phase-R5.md (sha256 3b69a71b5c671eaa4062f1c99f65f78251946730702d9147dcc911012ddb9b7a) sections 3.1, 4.2 and 4.3: repository github.com/shchnk1103/kos-agent-kit; res_id whitelist RES-23 only (ref kos-workspace-001/r2-s10-closeout, remote head 117f9f487934cfecf98c9cab1bfedd4c0b2f37d9; predicate 4 by the substitute criterion of phase doc section 4.2, accepted only in the exact tool output form written there (predicates 1, 2, 3, 5, 6 pass; predicate 4 unknown with merge_authorization_unresolved; diagnostics exactly one KOS3415 at $.predicates[4] plus three KOS3418 proposed-version diagnostics; tool exit 2 and receipt exit_code 2), with its invalidation conditions, not a precedent); bounded future class: kind branch, release_trigger pr_merge, owner KOS-WORKSPACE-001/executor, ref prefix kos-workspace-001/r5- (including kos-workspace-001/r5-rec-), at most 2 rows, archived rows counted, a third row never registered; bound merge authorizations: the RES-23 row value verbatim, PD-KOS-WORKSPACE-001-PHASE-R5#M-S1, PD-KOS-WORKSPACE-001-PHASE-R5#M-REC; every deletion only after all section 4.2 predicates pass, without any force-type argument, with a receipt",
    "exclusions": [
      "default_or_protected_branch",
      "pr_not_merged",
      "remote_head_mismatch",
      "other_task",
      "row_outside_snapshot_or_bounds",
      "path_not_in_ledger",
      "force_flags",
      "cleanup_task_resources",
      "merge",
      "tag",
      "release"
    ],
    "issuer_role": "Human Product Owner DoubleShy0N acting as Product Lead",
    "decision_source": "PD-KOS-WORKSPACE-001-PHASE-R5",
    "issued_at": "2026-10-09T21:02:00+08:00",
    "expires_at": "2026-12-31T23:59:59+08:00",
    "supersedes_ref": null,
    "consumption_state": "consumed"
  },
  "extensions": {
    "kos.resource-ledger": {
      "version": "1.0-proposed",
      "repository": "github.com/shchnk1103/kos-agent-kit",
      "res_id_whitelist": [
        "RES-23"
      ],
      "bounded_class": {
        "kind": "branch",
        "release_trigger": "pr_merge",
        "owner": "KOS-WORKSPACE-001/executor",
        "ref_prefix": "kos-workspace-001/r5-",
        "max_rows": 2
      },
      "merge_authorizations": [
        "Human R2 closeout confirmation (phase doc section 3.2 S10 row; not a D-2 clause)",
        "PD-KOS-WORKSPACE-001-PHASE-R5#M-S1",
        "PD-KOS-WORKSPACE-001-PHASE-R5#M-REC"
      ],
      "snapshot_commit": "717d06eb40416abd714e2a26f68cf6f0834718c8"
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

- **A-01 链：** Assignment `extensions["kos.resource-ledger"].authorization_refs` → 本 AUTH →
  [`PD-KOS-WORKSPACE-001-PHASE-R5`](../product-decisions/KOS-WORKSPACE-001-phase-R5-approval.md)（`accepted`）。本 AUTH 不进 Assignment 顶层 `authorization_refs`。
- **谓词与权威：** phase doc 第 4.2 节谓词 1–6。本 Assignment 的判定以 phase doc §7.4 人工核对为权威。
- **RES-23：** 只接受 phase doc 第 4.2 节写定的工具输出形态（谓词 4 为 `unknown`，诊断恰为一条 KOS3415 加 3 条 KOS3418，工具 exit 2）。替代判据是 PR #32 的 GET 事实加上 Assignment History 2026-10-08 15:43 条目所记 Human 15:40 确认。失效条件与“不构成先例”见 phase doc 第 4.2 节。删除时点在 S1 R 处置确认并且 Human 作出 merge 确认之后。本 c1 不删除 RES-23。
- **`r5-` 预算：** 第 1 行 RES-24（`#M-S1`）。第 2 行依优先级给 T2 回落、S1 重做、REC-1。不得登记第 3 个 `r5-` 行。
- **覆盖：** RES-23，以及 `kos-workspace-001/r5-` 前缀至多 2 行。不覆盖 RES-1、其他 `r2-` 行、`main`，以及关闭而未合并的 `r5-` 分支。
- **消费：** 2026-10-15 删除最后一个覆盖行 RES-25 后，本写回提交标 `consumed`。
- **签发：** 由 Executor 按批准 Decision 记录；Executor 未作出任何授权决定。`issued_at` 与 `updated_at` 为 Human 确认时刻 `2026-10-09T21:02:00+08:00`。
