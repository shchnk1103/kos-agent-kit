# Decision: PD-KOS-WORKSPACE-001-PLAN — KOS-WORKSPACE-001 plan Rev 1 批准

> **Superseded（S-03）：** 本 Decision 已于 `2026-09-30 09:10 Asia/Shanghai` 经 Human 决定 HD-1
> （[`PD-KOS-WORKSPACE-001-R1-HD`](KOS-WORKSPACE-001-R1-human-decisions.md)）标为 `superseded`，
> 由 [`PD-KOS-WORKSPACE-001-PLAN-REV3`](KOS-WORKSPACE-001-plan-approval-rev3.md) 取代（该 Decision 为
> `proposed`，接受前本 Assignment 没有 `accepted` 的 Plan Approval）。下文 “Acceptance” 及其后各节为历史
> 文本；仅 “Binding addendum” 为 2026-09-30 追加（HD-7）。Rev 1 的批准对象不变。

```kos-record
{
  "schema_version": {"major": 1, "minor": 0},
  "record_id": "PD-KOS-WORKSPACE-001-PLAN",
  "record_type": "decision",
  "title": "KOS-WORKSPACE-001 Plan Approval: plan Rev 1",
  "status": "superseded",
  "updated_at": "2026-09-30T09:31:00+08:00",
  "revalidation_triggers": ["scope_changed", "authority_revoked", "baseline_changed", "plan_revision_substantive", "independent_review_findings", "architecture_review_findings", "quality_review_findings"],
  "parent_refs": ["KOS-WORKSPACE-001", "PD-KOS-WORKSPACE-001-APPROACH"],
  "decision": {
    "authority_role": "Product Lead",
    "decision_source": "Human Product Owner DoubleShy0N acting as Product Lead, session decision 2026-09-29T22:27:00+08:00",
    "scope": "Plan Rev 1 of KOS-WORKSPACE-001: docs/design/kos-workspace-001-plan.md at commit 320cbadffc2721832e110444ced8b8811a053be1, sha256 4e138a6d0a8f2c7f6e66b382adf1f977aab06e5e900211d979c64ad4608e8118; phases R1-R5",
    "outcome": "accepted: plan Rev 1 approved as the phase structure; approves no phase AUTH, no R2 implementation, no version, tag or Release",
    "expires_at": null
  }
}
```

## Current Status

| Field | Value |
|---|---|
| Status | superseded |
| Current phase | Superseded by PD-KOS-WORKSPACE-001-PLAN-REV3 per HD-1 (2026-09-30 09:10 Asia/Shanghai); historical record of the plan Rev 1 approval |
| Material non-claims | 只批准计划结构；不签发任何阶段 AUTH；不授权 R2 实施、`VERSION`、tag、Release 或任何 adopter 修改；不是 Architecture / Quality 结论 |
| Next | 见 [`PD-KOS-WORKSPACE-001-PLAN-REV3`](KOS-WORKSPACE-001-plan-approval-rev3.md) |

---

Decision 的 `authority_role` 必须与引用它的 Gate close/risk authority 一致。本记录只批准计划；按
plan 的 “Authority rule”，每个阶段仍需各自的 phase doc 批准与 AUTH。

## Context

- Assignment: [`KOS-WORKSPACE-001`](../assignments/KOS-WORKSPACE-001.md)
- Approach Decision: [`PD-KOS-WORKSPACE-001-APPROACH`](KOS-WORKSPACE-001-approach.md)（`accepted`）
- Plan: [`kos-workspace-001-plan.md`](../design/kos-workspace-001-plan.md)
- Design: [`kos-workspace-001-resource-ledger-lease-planning.md`](../design/kos-workspace-001-resource-ledger-lease-planning.md)

## Acceptance

- Decider: Human Product Owner DoubleShy0N acting as Product Lead
- Decided at: `2026-09-29 22:27 Asia/Shanghai`（`2026-09-29T22:27:00+08:00`）
- Source: 会话决定，由 Executor（Grok Bot）按原意记录；Executor 未作出也未替代任何批准

## Approved artifact binding

| Field | Value |
|---|---|
| Path | `docs/design/kos-workspace-001-plan.md` |
| Revision | Rev 1 |
| Commit | `320cbadffc2721832e110444ced8b8811a053be1`（PR #10 当时的 head） |
| SHA-256 | `4e138a6d0a8f2c7f6e66b382adf1f977aab06e5e900211d979c64ad4608e8118` |

复核：`git show 320cbad:docs/design/kos-workspace-001-plan.md | sha256sum`（历史写法；`320cbad` 不在
`main` 上，只含 `main` 的 clone 中该命令会失败——可达的复核方式见文末 “Binding addendum”）。

记录本 Decision 的同一 commit 对 plan 作了 Rev 2 **editorial** 修订（仅文首 status / Decision 链接与
Revision log 的 Approval ref；见 plan Revision log）。Rev 2 文件 SHA-256 为
`20c3576695b4bba51de005bd5ae231ae669329ddccab380980755793f284faa9`。按 plan 的 revision 规则，
editorial 修订只需记录；本 Decision 的批准内容仍为上表 Rev 1。任何 substantive 修订需新的 accepted
Decision；无法判定时按 substantive 处理。

## Governance choices accepted with this plan

1. 合同 ID：L-01（Resource Ledger）、L-02（Environment Lease）、F-01（Planning Flow），理由见设计文档 “ID selection”；
2. plan 位置：`docs/design/`（F-01 默认 `docs/plans/<TASK-ID>/` 尚未采用）；phase doc 命名
   `docs/design/kos-workspace-001-phase-R<n>.md`；
3. 阶段标签：`R1..R5`（plan 局部标签，不是 KOS 2.2 合同 ID `R-01`–`R-08`）；
4. `simulator_lease` 正式 binding kind（schema minor）延至 R5 另行决定；R2 之前与期间只用 envelope
   `extensions["kos.environment-lease"]`。

## What this approval does not mean

- 不签发 `AUTH-KOS-WORKSPACE-001-PLAN` 或任何阶段 AUTH；R2 AUTH 未创建；
- 不标记 R1 完成：R1 exit 要求的独立 Architecture 与 Quality review 尚未执行；
- 不指派 reviewer 身份：两名 reviewer 为 required-independent，身份在阶段进入时指派；
- 版本、`VERSION`、CHANGELOG、tag、GitHub Release 与任何 adopter 修改各需独立授权。

## Binding addendum（2026-09-30 追加；HD-7、ARCH-08）

批准对象仍为 plan Rev 1，不改变。为使普通 `main` clone 可复核，Rev 1 原字节已逐字落库：

| Field | Value |
|---|---|
| Stable path on `main` | [`docs/design/kos-workspace-001-plan-rev1.md`](../design/kos-workspace-001-plan-rev1.md) |
| Git blob | `514bfad9c95e4efb1c688f2659ea0751de46502b`（与 `320cbad:docs/design/kos-workspace-001-plan.md` 相同） |
| SHA-256 | `4e138a6d0a8f2c7f6e66b382adf1f977aab06e5e900211d979c64ad4608e8118`（7075 bytes） |
| Historical commit | `320cbadffc2721832e110444ced8b8811a053be1`（PR #10 head；不是 `main` 的祖先，经 `refs/pull/10/head` 可达） |
| Rev 2（editorial） | PR head `76a93d6e1b68bccf7bfd9bd996aee5a7ca5e1c2f`，squash 为 `main` `1d66d9922b6b7046b71bdf3a75556a5c3b43fd5e`；git blob `a40ae9b99f639f88346bd615b4bbf87d9bd54f2d`，sha256 `20c3576695b4bba51de005bd5ae231ae669329ddccab380980755793f284faa9` |

复核：`git hash-object docs/design/kos-workspace-001-plan-rev1.md` 与
`sha256sum docs/design/kos-workspace-001-plan-rev1.md`。该落库文件是历史字节，其文首状态为 Rev 1
起草时的原文，不代表当前状态。Rev 3 起以 path + sha256 + git blob 绑定，merge 后在 Assignment
History 补记 squash commit（HD-7）。
