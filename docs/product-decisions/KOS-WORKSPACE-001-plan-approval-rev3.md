# Decision: PD-KOS-WORKSPACE-001-PLAN-REV3 — KOS-WORKSPACE-001 plan Rev 3 批准

```kos-record
{
  "schema_version": {"major": 1, "minor": 0},
  "record_id": "PD-KOS-WORKSPACE-001-PLAN-REV3",
  "record_type": "decision",
  "title": "KOS-WORKSPACE-001 Plan Approval: plan Rev 3",
  "status": "accepted",
  "updated_at": "2026-09-30T11:12:00+08:00",
  "revalidation_triggers": ["scope_changed", "authority_revoked", "baseline_changed", "plan_revision_substantive", "plan_digest_changed", "independent_review_findings", "architecture_review_findings", "quality_review_findings"],
  "parent_refs": ["KOS-WORKSPACE-001", "PD-KOS-WORKSPACE-001-APPROACH-2", "PD-KOS-WORKSPACE-001-R1-HD", "PD-KOS-WORKSPACE-001-PLAN", "PD-KOS-WORKSPACE-001-R1-CLOSEOUT"],
  "decision": {
    "authority_role": "Product Lead",
    "decision_source": "Human Product Owner DoubleShy0N acting as Product Lead, explicit session confirmation 2026-09-30T11:00:00+08:00, verbatim: 「我逐字确认 R1 收尾方案（sha256 ee3a2954e6df8f49c0b9f222ff7609c07ab8a2b39f5498d9b0dd1e2c3a0bef4a）第 1–7 条：接受 PD-KOS-WORKSPACE-001-APPROACH-2 和 PD-KOS-WORKSPACE-001-PLAN-REV3；确认 HD2-5、HD2-2、HD2-7 三条规则；认定 round 1 和 round 2 四份报告都满足独立审阅；AUTH-KOS-WORKSPACE-001-PLAN 标 superseded，并签发新的 plan_only AUTH，只覆盖 R2 phase doc 起草；授权删除 RES-6 和本 PR 的 head 分支。PR 绿了 squash-merge，然后请两位 reviewer 核对。」; confirmed text docs/product-decisions/human-seen/2026-09-30-1105-r1-closeout-proposal.md (sha256 ee3a2954e6df8f49c0b9f222ff7609c07ab8a2b39f5498d9b0dd1e2c3a0bef4a); recorded in PD-KOS-WORKSPACE-001-R1-CLOSEOUT",
    "scope": "Plan Rev 3 of KOS-WORKSPACE-001: docs/design/kos-workspace-001-plan.md, sha256 b5082eadb93800652cea3937e6b0c7afd4184772bce6656878706a4543829b24, git blob c3fbf1ca8048afe6a8dbe133630bcf2240bb4418; phases R1, R2 and R5 (Kit side); R3/R4 handed off to a future Universe Keyboard adopter Assignment",
    "outcome": "accepted: supersedes PD-KOS-WORKSPACE-001-PLAN with plan Rev 3 as the phase structure; if this Decision is later superseded, HD-5 is re-evaluated; approves no phase doc, no phase AUTH, no R2 implementation, no version, merge, tag or Release",
    "expires_at": null
  }
}
```

## Current Status

| Field | Value |
|---|---|
| Status | accepted |
| Decision state | accepted 2026-09-30 11:00 Asia/Shanghai（Human 明示会话确认的逐字记录，HD-6；见 [`PD-KOS-WORKSPACE-001-R1-CLOSEOUT`](KOS-WORKSPACE-001-R1-closeout-decision.md)）；阶段状态见 Assignment envelope `current_phase` |
| Material non-claims | 只涉及计划结构；不批准任何 phase doc、不签发任何阶段 AUTH；不授权 R2 实施、`VERSION`、merge、tag、Release 或任何 adopter 修改 |
| Next | 见 [Assignment](../assignments/KOS-WORKSPACE-001.md) Current Status |

---

Decision 的 `authority_role` 必须与引用它的 Gate close/risk authority 一致。本记录状态为 `accepted`；
它本身不是 Authorization，也不是任何现行 AUTH 的 `decision_source`（阶段 AUTH 的 `decision_source` 须为批准该阶段
phase doc 的 Decision）。

## Acceptance（2026-09-30 追加；处置记录“§6 追加”A-1..A-5）

- Decider: Human Product Owner DoubleShy0N acting as Product Lead
- Decided at: `2026-09-30 11:00 Asia/Shanghai`（`2026-09-30T11:00:00+08:00`）
- Source（A-1）: Human 明示会话确认，逐字记录于 [`PD-KOS-WORKSPACE-001-R1-CLOSEOUT`](KOS-WORKSPACE-001-R1-closeout-decision.md)
  并写入 envelope `decision_source`；所确认的收尾方案原字节见
  [`human-seen/2026-09-30-1105-r1-closeout-proposal.md`](human-seen/2026-09-30-1105-r1-closeout-proposal.md)
  （sha256 `ee3a2954e6df8f49c0b9f222ff7609c07ab8a2b39f5498d9b0dd1e2c3a0bef4a`）。
- A-2: 不适用于本记录（见 [`PD-KOS-WORKSPACE-001-APPROACH-2`](KOS-WORKSPACE-001-approach-2.md)）。
- A-3: envelope `parent_refs` 加入被取代者 `PD-KOS-WORKSPACE-001-PLAN`（及决定记录 `PD-KOS-WORKSPACE-001-R1-CLOSEOUT`）。
- A-4: 本接受记录所在 PR（R1 收尾 PR，分支 `docs/kos-workspace-001-r1-closeout`）在全部 check 绿后 squash-merge，
  **并删除其 head 分支**（CO-7）。
- A-5（R2-Q-14）: HD-5（Exit 改为阶段 R2 + R5 Kit 侧；R3/R4 移交 adopter Assignment）由 `PD-KOS-WORKSPACE-001-R1-HD` 决定，并由本
  Decision 所批准的 plan Rev 3 承载。若本 Decision 以后被取代，HD-5 随之重新评估（不自动延续到新 plan，也不自动失效；由取代它的
  Plan Approval Decision 写明结论）。
- 被绑定 plan 字节未改（见下表）。

## Supersession

- 取代：[`PD-KOS-WORKSPACE-001-PLAN`](KOS-WORKSPACE-001-plan-approval.md)（Rev 1 批准，已标 `superseded`，HD-1）。
- 理由：Rev 3 改变阶段结构（R3/R4 移出本 Assignment，HD-5；ARCH-09）、R1/R2 Exit（Q-14、Q-02）与
  授权规则（ARCH-08），属 substantive。
- 决定来源：[`PD-KOS-WORKSPACE-001-R1-HD`](KOS-WORKSPACE-001-R1-human-decisions.md)。

## Approved-artifact binding（接受时生效；HD-7 绑定方式）

| Field | Value |
|---|---|
| Path | `docs/design/kos-workspace-001-plan.md` |
| Revision | Rev 3 |
| SHA-256 | `b5082eadb93800652cea3937e6b0c7afd4184772bce6656878706a4543829b24` |
| Git blob | `c3fbf1ca8048afe6a8dbe133630bcf2240bb4418` |
| Default-branch commit | `5dba7c3d43fc19016e1bd39eb861d5404fc68da8`（PR #14 squash；Assignment History 2026-09-30 09:34:59 条目；不写回被绑定文件） |

复核：`git hash-object docs/design/kos-workspace-001-plan.md` 与 `sha256sum docs/design/kos-workspace-001-plan.md`。
被绑定文件不含可变状态头；任何字节变化使本绑定失效，按 plan 的 revision 规则处理。

## Governance choices carried into Rev 3

1. 合同 ID：L-01、L-02、F-01（不变）；
2. plan 位置：`docs/design/`；phase doc 命名 `docs/design/kos-workspace-001-phase-R<n>.md`；
3. 阶段标签：保留 `R1..R5`，并加消歧说明（HD-9）；
4. 正式 binding kind（`environment_lease`，Rev 1 称 `simulator_lease`）延至阶段 R5 另行决定；此前只用
   envelope `extensions["kos.environment-lease"]`；
5. phase doc 批准 = 一份 `accepted` Decision，绑定 path + SHA-256 + git blob；阶段 AUTH 的
   `decision_source` 指向该 Decision。

## What this approval does not mean

- 不签发任何阶段 AUTH；R2 AUTH 未创建；
- 不标记 R1 完成；
- 版本、`VERSION`、CHANGELOG、merge、tag、GitHub Release 与任何 adopter 修改各需独立授权。
