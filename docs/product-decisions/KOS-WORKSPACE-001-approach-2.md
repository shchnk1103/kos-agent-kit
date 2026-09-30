# Decision: PD-KOS-WORKSPACE-001-APPROACH-2 — 资源台账、环境租约与规划生命周期的实现路线（R1 修订后）

```kos-record
{
  "schema_version": {"major": 1, "minor": 0},
  "record_id": "PD-KOS-WORKSPACE-001-APPROACH-2",
  "record_type": "decision",
  "title": "KOS-WORKSPACE-001 approach after R1 revision: resource ledger, environment lease, planning lifecycle",
  "status": "accepted",
  "updated_at": "2026-09-30T11:12:00+08:00",
  "revalidation_triggers": ["scope_changed", "authority_revoked", "baseline_changed", "independent_review_findings", "architecture_review_findings", "quality_review_findings", "design_digest_changed"],
  "parent_refs": ["KOS-WORKSPACE-001", "PD-KOS-WORKSPACE-001-R1-HD", "PD-KOS-WORKSPACE-001-APPROACH", "PD-KOS-WORKSPACE-001-R1-CLOSEOUT"],
  "decision": {
    "authority_role": "Product Lead",
    "decision_source": "Human Product Owner DoubleShy0N acting as Product Lead, explicit session confirmation 2026-09-30T11:00:00+08:00, verbatim: 「我逐字确认 R1 收尾方案（sha256 ee3a2954e6df8f49c0b9f222ff7609c07ab8a2b39f5498d9b0dd1e2c3a0bef4a）第 1–7 条：接受 PD-KOS-WORKSPACE-001-APPROACH-2 和 PD-KOS-WORKSPACE-001-PLAN-REV3；确认 HD2-5、HD2-2、HD2-7 三条规则；认定 round 1 和 round 2 四份报告都满足独立审阅；AUTH-KOS-WORKSPACE-001-PLAN 标 superseded，并签发新的 plan_only AUTH，只覆盖 R2 phase doc 起草；授权删除 RES-6 和本 PR 的 head 分支。PR 绿了 squash-merge，然后请两位 reviewer 核对。」; confirmed text docs/product-decisions/human-seen/2026-09-30-1105-r1-closeout-proposal.md (sha256 ee3a2954e6df8f49c0b9f222ff7609c07ab8a2b39f5498d9b0dd1e2c3a0bef4a); recorded in PD-KOS-WORKSPACE-001-R1-CLOSEOUT",
    "scope": "Approach for optional ops contracts L-01, L-02 and F-01 as specified in docs/design/kos-workspace-001-resource-ledger-lease-planning.md Rev 3, sha256 921deb99e2020d14c838ab5fe86381d3f7c6acdbc6695c1d0a36004fed37f0b5, git blob 3e66799b54d8572ac0d2917abfbaf95e97f67065; compatible minor candidate; no core, schema v1, validator default or required change",
    "outcome": "accepted: supersedes PD-KOS-WORKSPACE-001-APPROACH with the R1-revised approach (option C for L-01, L-02 and F-01); Capability 1-3 option tables referenced at PD-KOS-WORKSPACE-001-APPROACH git blob 684914eb57306e9f23a0ab2fa34cb3eef0522d57; authorizes no implementation, AUTH, version, merge, tag or Release",
    "expires_at": null
  }
}
```

## Current Status

| Field | Value |
|---|---|
| Status | accepted |
| Decision state | accepted 2026-09-30 11:00 Asia/Shanghai（Human 明示会话确认的逐字记录，HD-6；见 [`PD-KOS-WORKSPACE-001-R1-CLOSEOUT`](KOS-WORKSPACE-001-R1-closeout-decision.md)）；阶段状态见 Assignment envelope `current_phase` |
| Material non-claims | 不是 Architecture / Quality 结论；不签发 AUTH；不授权 R2 实施、`VERSION`、merge、tag、Release 或任何 adopter 修改 |
| Next | 见 [Assignment](../assignments/KOS-WORKSPACE-001.md) Current Status |

---

Decision 的 `authority_role` 必须与引用它的 Gate close/risk authority 一致。本记录状态为 `accepted`；
它本身不是 Authorization，也不是任何现行 AUTH 的 `decision_source`。

## Acceptance（2026-09-30 追加；处置记录“§6 追加”A-1..A-5）

- Decider: Human Product Owner DoubleShy0N acting as Product Lead
- Decided at: `2026-09-30 11:00 Asia/Shanghai`（`2026-09-30T11:00:00+08:00`）
- Source（A-1）: Human 明示会话确认，逐字记录于 [`PD-KOS-WORKSPACE-001-R1-CLOSEOUT`](KOS-WORKSPACE-001-R1-closeout-decision.md)
  并写入 envelope `decision_source`；所确认的收尾方案原字节见
  [`human-seen/2026-09-30-1105-r1-closeout-proposal.md`](human-seen/2026-09-30-1105-r1-closeout-proposal.md)
  （sha256 `ee3a2954e6df8f49c0b9f222ff7609c07ab8a2b39f5498d9b0dd1e2c3a0bef4a`）。
- A-2: 下文 “Chosen approach” 对 `PD-KOS-WORKSPACE-001-APPROACH` Capability 1–3 表的引用固定为该文件 git blob
  `684914eb57306e9f23a0ab2fa34cb3eef0522d57`（`5dba7c3` 与 `3d8b1b8` 上相同）。
- A-3: envelope `parent_refs` 加入被取代者 `PD-KOS-WORKSPACE-001-APPROACH`（及决定记录 `PD-KOS-WORKSPACE-001-R1-CLOSEOUT`）。
- A-4: 本接受记录所在 PR（R1 收尾 PR，分支 `docs/kos-workspace-001-r1-closeout`）在全部 check 绿后 squash-merge，
  **并删除其 head 分支**（CO-7）。
- A-5: 见 [`PD-KOS-WORKSPACE-001-PLAN-REV3`](KOS-WORKSPACE-001-plan-approval-rev3.md)（HD-5 与 plan Rev 3 的关系）。
- 被绑定设计字节未改（见下表）。

## Supersession

- 取代：[`PD-KOS-WORKSPACE-001-APPROACH`](KOS-WORKSPACE-001-approach.md)（已标 `superseded`，HD-1）。
- 理由：R1 独立 review 改变了路线要素（ARCH-06 extensions 规则、ARCH-07 validator 行为与多 AUTH、
  ARCH-09 阶段结构），并指出原 Decision 只按路径绑定设计（Q-03）、在独立审阅前接受了架构性选择
  （ARCH-17）。按设计 F-01 revision 规则属 substantive。
- 决定来源：[`PD-KOS-WORKSPACE-001-R1-HD`](KOS-WORKSPACE-001-R1-human-decisions.md)（HD-1）。

## Approved-artifact binding（接受时生效）

| Field | Value |
|---|---|
| Path | `docs/design/kos-workspace-001-resource-ledger-lease-planning.md` |
| Revision | Rev 3 |
| SHA-256 | `921deb99e2020d14c838ab5fe86381d3f7c6acdbc6695c1d0a36004fed37f0b5` |
| Git blob | `3e66799b54d8572ac0d2917abfbaf95e97f67065` |
| Default-branch commit | `5dba7c3d43fc19016e1bd39eb861d5404fc68da8`（PR #14 squash；Assignment History 2026-09-30 09:34:59 条目；不写回被绑定文件） |

复核：`git hash-object <path>` 与 `sha256sum <path>`。

## Chosen approach

三份合同作为**可选** ops 追加（L-01、L-02、F-01），机器字段只用既有 envelope `extensions`，并遵守
`kos.*` 命名空间的 fail-closed 规则（HD-2）；Kit 提供模板、字段约定、每命名空间 JSON Schema 与
evaluator、参考工具（`kos-cleanup`、`kos-sim` lease）、opt-in 检查脚本与 fixtures；adopter 通过
Upgrade Review 对新 Assignment 显式采用。Kit Assignment 的 Exit 为阶段 R2 加阶段 R5 的 Kit 侧；
adopter 试点移交 adopter Assignment（HD-5）。目标为 compatible minor（候选名 `v0.10.0`）。

各能力的选项比较沿用 [`PD-KOS-WORKSPACE-001-APPROACH`](KOS-WORKSPACE-001-approach.md) 的
Capability 1–3 表（选项 C），其内容由设计 Rev 3 修订后的规则约束。所引用的表固定为该文件 git blob
`684914eb57306e9f23a0ab2fa34cb3eef0522d57`（A-2；复核：`git hash-object docs/product-decisions/KOS-WORKSPACE-001-approach.md`，
或 `git cat-file -p 684914eb57306e9f23a0ab2fa34cb3eef0522d57`）；两者不一致时以设计 Rev 3 为准。

## Domain Owner 立场（ARCH-17）

Domain Owner（Architecture & Knowledge Steward）的立场以两条 review lane 的 round 2 结论与 Human 的
接受决定共同记录；本 Decision 在此之前不主张任何 Architecture 背书。Architecture round 2 结论为 Pass with conditions，
其 R1 指向条件的核对见 [Architecture 核对记录](../reviews/KOS-WORKSPACE-001-R1-round2-verification-architecture.md)。

## Non-goals

- 修改 `core/`、KOS 2.0 authority/lifecycle、schema v1、validator 默认行为或 `required`；
- 在 Kit 中实现 Apple/`simctl` 或其他技术栈 adapter；
- 自动迁移 adopter、Active Assignment 或改写历史 AUTH / 证据指针；
- 自动授权任何清理、删除、merge、tag 或 Release。
