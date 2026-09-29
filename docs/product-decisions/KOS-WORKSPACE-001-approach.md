# Decision: PD-KOS-WORKSPACE-001-APPROACH — 资源台账、环境租约与规划生命周期的实现路线

```kos-record
{
  "schema_version": {"major": 1, "minor": 0},
  "record_id": "PD-KOS-WORKSPACE-001-APPROACH",
  "record_type": "decision",
  "title": "KOS-WORKSPACE-001 approach: resource ledger, environment lease, planning lifecycle",
  "status": "proposed",
  "updated_at": "2026-09-29T22:15:00+08:00",
  "revalidation_triggers": ["scope_changed", "authority_revoked", "baseline_changed"],
  "decision": {
    "authority_role": "Product Lead",
    "decision_source": "pending: Human Product Owner acceptance not recorded",
    "scope": "Approach for three optional ops contracts L-01, L-02 and F-01 as specified in docs/design/kos-workspace-001-resource-ledger-lease-planning.md; compatible minor candidate; no core, schema v1, validator or required change",
    "outcome": "proposed: adopt the chosen approach below for design review; no implementation, version, merge, tag or Release is authorized",
    "expires_at": null
  }
}
```

## Current Status

| Field | Value |
|---|---|
| Status | proposed |
| Current phase | R1 design proposal awaiting independent review and Human Product disposition |
| Material non-claims | 不是 accepted Decision；不授权 R2 实施、`VERSION`、merge、tag、Release 或任何 adopter 修改；不构成 Plan Approval |
| Next | Human Product Owner 接受、修改或拒绝本路线；Plan Approval 为独立 Decision |

---

Decision 的 `authority_role` 必须与引用它的 Gate close/risk authority 一致。本记录状态为
`proposed`，按 A-01 不能作为任何 Authorization 的有效 `decision_source`。

## Context

- Assignment: [`KOS-WORKSPACE-001`](../assignments/KOS-WORKSPACE-001.md)
- Design: [`kos-workspace-001-resource-ledger-lease-planning.md`](../design/kos-workspace-001-resource-ledger-lease-planning.md)
- Plan: [`kos-workspace-001-plan.md`](../design/kos-workspace-001-plan.md)（Rev 1）
- Baseline: Kit `v0.9.0`, `main` `37e8f11f6870b4592cd68426e5ef391c094502c6`
- Trigger evidence: 2026-09-29 Universe Keyboard host 清理的 host-local snapshot（设计文档
  “Trigger evidence”，non-authoritative adopter input）。

## Human inputs already recorded（2026-09-29 Asia/Shanghai）

以下为 Human Product Owner 在 2026-09-29 会话中表达的方向，作为本 Decision 的**输入**记录。
它们不使本 Decision 变为 `accepted`，也不签发任何 Authorization：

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
| C | Assignment 内台账 + envelope `extensions` 机器字段 + closeout hard gate + 固定排除项的预授权清理类 + 参考 dry-run 工具 | **Proposed (chosen)** |

## Capability 2 — L-02 Environment lease

| Option | Summary | Disposition |
|---|---|---|
| A | 多任务共享命名 simulator | Not selected：状态污染，名称匹配不稳定 |
| B | 仅在 Assignment 文字中声明占用 | Not selected：无原子性，无法回收 |
| C | 通用 lease 合同 + host-local 原子 lease 文件 + golden 只读模板与 per-task clone + adopter adapter | **Proposed (chosen)** |

## Capability 3 — F-01 Planning lifecycle

| Option | Summary | Disposition |
|---|---|---|
| A | 保持 agent-execution 的可选阶段表 | Not selected：无 plan 批准点与 revision 语义 |
| B | 新增 Assignment lifecycle 状态 | Not selected：改变冻结 KOS 2.0 lifecycle |
| C | Discuss → Plan → Plan Approval → Phase Doc → Execute → Phase closeout，Revision log，fast path，分阶段 enforcement | **Proposed (chosen)** |

## Chosen approach（proposed）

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

## What acceptance would and would not mean

接受本 Decision 只确认实现路线。R2 实施仍需：Plan Approval（独立 accepted Decision）、R2
phase doc 经 Human 批准、以及绑定该 phase doc digest 的 Authorization。版本、merge、tag 与 Release
各自另行授权。
