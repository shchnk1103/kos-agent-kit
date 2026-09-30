# Decision: PD-KOS-WORKSPACE-001-APPROACH — 资源台账、环境租约与规划生命周期的实现路线

> **Superseded（S-03）：** 本 Decision 已于 `2026-09-30 09:10 Asia/Shanghai` 经 Human 决定 HD-1
> （[`PD-KOS-WORKSPACE-001-R1-HD`](KOS-WORKSPACE-001-R1-human-decisions.md)）标为 `superseded`，
> 由 [`PD-KOS-WORKSPACE-001-APPROACH-2`](KOS-WORKSPACE-001-approach-2.md) 取代（该 Decision 为
> `proposed`，接受前本 Assignment 没有 `accepted` 的 Approach Decision）。下文 “Acceptance” 及其后各节
> 为历史文本，不再是现行授权叙述；仅 “Design binding addendum” 为 2026-09-30 追加。

```kos-record
{
  "schema_version": {"major": 1, "minor": 0},
  "record_id": "PD-KOS-WORKSPACE-001-APPROACH",
  "record_type": "decision",
  "title": "KOS-WORKSPACE-001 approach: resource ledger, environment lease, planning lifecycle",
  "status": "superseded",
  "updated_at": "2026-09-30T09:31:00+08:00",
  "revalidation_triggers": ["scope_changed", "authority_revoked", "baseline_changed", "independent_review_findings", "architecture_review_findings", "quality_review_findings"],
  "decision": {
    "authority_role": "Product Lead",
    "decision_source": "Human Product Owner DoubleShy0N acting as Product Lead, session decision 2026-09-29T22:27:00+08:00",
    "scope": "Approach for three optional ops contracts L-01, L-02 and F-01 as specified in docs/design/kos-workspace-001-resource-ledger-lease-planning.md; compatible minor candidate; no core, schema v1, validator or required change",
    "outcome": "accepted: adopt the chosen approach below (option C for L-01, L-02 and F-01); no implementation, AUTH, version, tag or Release is authorized by this Decision",
    "expires_at": null
  }
}
```

## Current Status

| Field | Value |
|---|---|
| Status | superseded |
| Current phase | Superseded by PD-KOS-WORKSPACE-001-APPROACH-2 per HD-1 (2026-09-30 09:10 Asia/Shanghai); historical record of the 2026-09-29 22:27 acceptance |
| Material non-claims | 只确认实现路线；不是 Architecture / Quality 结论；不签发 AUTH；不授权 R2 实施、`VERSION`、tag、Release 或任何 adopter 修改；Plan Approval 是独立 Decision（[`PD-KOS-WORKSPACE-001-PLAN`](KOS-WORKSPACE-001-plan-approval.md)） |
| Next | 见 [`PD-KOS-WORKSPACE-001-APPROACH-2`](KOS-WORKSPACE-001-approach-2.md) |

---

Decision 的 `authority_role` 必须与引用它的 Gate close/risk authority 一致。本记录状态为
`superseded`，不得再作为任何 Authorization 的 `decision_source`；它本身不是 Authorization。

## Acceptance

- Decider: Human Product Owner DoubleShy0N acting as Product Lead
- Decided at: `2026-09-29 22:27 Asia/Shanghai`（`2026-09-29T22:27:00+08:00`）
- Source: 会话决定，由 Executor（Grok Bot）按原意记录；Executor 未作出也未替代任何接受
- Accepted: 下文三项能力各自的选项 C（“Chosen approach”），按设计文档实施边界；同时接受 L-01 /
  L-02 / F-01 ID 选择与 `simulator_lease` 正式 binding kind 延至 R5（schema minor 另行决定）
- Not covered: Plan Approval（见 [`PD-KOS-WORKSPACE-001-PLAN`](KOS-WORKSPACE-001-plan-approval.md)）、
  任何阶段 AUTH、Architecture / Quality 结论、版本、tag、Release、adopter 修改

## Context

- Assignment: [`KOS-WORKSPACE-001`](../assignments/KOS-WORKSPACE-001.md)
- Design: [`kos-workspace-001-resource-ledger-lease-planning.md`](../design/kos-workspace-001-resource-ledger-lease-planning.md)
- Plan: [`kos-workspace-001-plan.md`](../design/kos-workspace-001-plan.md)（Rev 1）
- Baseline: Kit `v0.9.0`, `main` `37e8f11f6870b4592cd68426e5ef391c094502c6`
- Trigger evidence: 2026-09-29 Universe Keyboard host 清理的 host-local snapshot（设计文档
  “Trigger evidence”，non-authoritative adopter input）。

## Human inputs already recorded（2026-09-29 Asia/Shanghai）

以下为 Human Product Owner 在 2026-09-29 会话中表达的方向，作为本 Decision 的**输入**记录。
它们本身不使本 Decision 变为 `accepted`（接受见上文 “Acceptance”），也不签发任何 Authorization：

1. 接受带固定排除项的 ephemeral 任务资源预授权清理；
2. 原始证据经 tar + digest 归档并完成校验后可删除；
3. golden simulator 转为只读模板，按任务 clone；历史 AUTH 绑定不改写；
4. 统一使用 `~/.kos-work`，禁止 `/private/tmp` worktree；Codex worktree 只需登记；
5. 单阶段且根因清楚的修复或 docs-only 可走 fast path；phase doc 由 Human 批准；
6. Apple adapter 留在各项目，Kit 只保留通用合同。

## Capability 1 — L-01 Resource Ledger / closeout gate / cleanup class

| Option | Summary | Disposition |
|---|---|---|
| A | 继续按需人工清理，无登记 | Not selected：无法区分证据与可再生产物 |
| B | 全局 host 数据库/文件作为资源真相 | Not selected：与 Assignment Source of Truth 竞争 |
| C | Assignment 内台账 + envelope `extensions` 机器字段 + closeout hard gate + 固定排除项的预授权清理类 + 参考 dry-run 工具 | **Accepted (chosen)** |

## Capability 2 — L-02 Environment lease

| Option | Summary | Disposition |
|---|---|---|
| A | 多任务共享命名 simulator | Not selected：状态污染，名称匹配不稳定 |
| B | 仅在 Assignment 文字中声明占用 | Not selected：无原子性，无法回收 |
| C | 通用 lease 合同 + host-local 原子 lease 文件 + golden 只读模板与 per-task clone + adopter adapter | **Accepted (chosen)** |

## Capability 3 — F-01 Planning lifecycle

| Option | Summary | Disposition |
|---|---|---|
| A | 保持 agent-execution 的可选阶段表 | Not selected：无 plan 批准点与 revision 语义 |
| B | 新增 Assignment lifecycle 状态 | Not selected：改变冻结 KOS 2.0 lifecycle |
| C | Discuss → Plan → Plan Approval → Phase Doc → Execute → Phase closeout，Revision log，fast path，分阶段 enforcement | **Accepted (chosen)** |

## Chosen approach（accepted）

三份合同作为**可选** ops 追加（L-01、L-02、F-01），机器字段只用既有 envelope `extensions`；
Kit 提供模板、字段约定、参考工具（`kos-cleanup`、`kos-sim` lease）与 fixtures；adopter 通过
Upgrade Review 对新 Assignment 显式采用。目标为 compatible minor（候选名 `v0.10.0`）。

## Non-goals

- 修改 `core/`、KOS 2.0 authority/lifecycle、schema v1、validator 默认行为或 `required`；
- 在 Kit 中实现 Apple/`simctl` 或其他技术栈 adapter；
- 自动迁移 adopter、Active Assignment 或改写历史 AUTH / 证据指针；
- 自动授权任何清理、删除、merge、tag 或 Release。

## Risks

见设计文档 “Risks”；主要为台账漂移、预授权被误读为通用删除权限、lease 残留、规划仪式成本、
adapter 泄漏进 Kit、host-local 归档可达性。

## What acceptance means and does not mean

接受本 Decision 只确认实现路线。R2 实施仍需：Plan Approval（独立 accepted Decision，已记录为
`PD-KOS-WORKSPACE-001-PLAN`）、R2 phase doc 经 Human 批准、以及绑定该 phase doc digest 的 Authorization。版本、merge、tag 与 Release
各自另行授权。

## Design binding addendum（2026-09-30 追加；Q-03、HD-3）

本 Decision 的 `scope` 原先只按路径引用设计文件。按 R1 review（Q-03）补记接受时的对象：

| Field | Value |
|---|---|
| 接受对象 | `docs/design/kos-workspace-001-resource-ledger-lease-planning.md` 设计 Rev 1 |
| Commit | `320cbadffc2721832e110444ced8b8811a053be1`（PR #10 当时的 head；**不是** `main` 的祖先，只能经 PR #10 refs 取得） |
| Git blob | `59341ba555ce21573b7d2d8b07da8e375326bbc1` |
| SHA-256 | `0896614956e1ece1f3cc68df92a2e18b8e141e629897a37bced80af72c0d44c2` |

- 接受后，设计文件在 PR head `76a93d6e1b68bccf7bfd9bd996aee5a7ca5e1c2f`（squash 为 `main`
  `1d66d9922b6b7046b71bdf3a75556a5c3b43fd5e`）被改为 Rev 2（git blob `4c5b20bc00961992fecd004d36fca368dde541f5`，
  sha256 `58bdb866ff1d7185348cbcfdfe2866001a9b275492028371e65ffa473286b067`），其中删去了 “merge”
  独立授权项。HD-3 将该修改追认为 substantive，并在设计 Rev 3 恢复 merge。
- 设计 Rev 1 原字节未单独落库；其内容可由 PR #10 refs 取得。取代后的 Decision 以 path + sha256 +
  git blob 绑定设计 Rev 3。
