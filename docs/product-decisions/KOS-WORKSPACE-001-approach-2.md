# Decision: PD-KOS-WORKSPACE-001-APPROACH-2 — 资源台账、环境租约与规划生命周期的实现路线（R1 修订后）

```kos-record
{
  "schema_version": {"major": 1, "minor": 0},
  "record_id": "PD-KOS-WORKSPACE-001-APPROACH-2",
  "record_type": "decision",
  "title": "KOS-WORKSPACE-001 approach after R1 revision: resource ledger, environment lease, planning lifecycle",
  "status": "proposed",
  "updated_at": "2026-09-30T09:31:00+08:00",
  "revalidation_triggers": ["scope_changed", "authority_revoked", "baseline_changed", "independent_review_findings", "architecture_review_findings", "quality_review_findings", "design_digest_changed"],
  "parent_refs": ["KOS-WORKSPACE-001", "PD-KOS-WORKSPACE-001-R1-HD"],
  "decision": {
    "authority_role": "Product Lead",
    "decision_source": "Proposed by Executor under PD-KOS-WORKSPACE-001-R1-HD (HD-1); acceptance requires Human Product Owner DoubleShy0N explicit session confirmation recorded verbatim (HD-6) after R1 round 2 re-review",
    "scope": "Approach for optional ops contracts L-01, L-02 and F-01 as specified in docs/design/kos-workspace-001-resource-ledger-lease-planning.md Rev 3, sha256 921deb99e2020d14c838ab5fe86381d3f7c6acdbc6695c1d0a36004fed37f0b5, git blob 3e66799b54d8572ac0d2917abfbaf95e97f67065; compatible minor candidate; no core, schema v1, validator default or required change",
    "outcome": "proposed: supersede PD-KOS-WORKSPACE-001-APPROACH with the R1-revised approach (option C for L-01, L-02 and F-01); authorizes no implementation, AUTH, version, merge, tag or Release",
    "expires_at": null
  }
}
```

## Current Status

| Field | Value |
|---|---|
| Status | proposed |
| Decision state | proposed；接受需 R1 round 2 re-review 后 Human 明示会话确认的逐字记录（HD-6）；阶段状态见 Assignment envelope `current_phase` |
| Material non-claims | 未被接受；不是 Architecture / Quality 结论；不签发 AUTH；不授权 R2 实施、`VERSION`、merge、tag、Release 或任何 adopter 修改 |
| Next | 见 [Assignment](../assignments/KOS-WORKSPACE-001.md) Current Status |

---

Decision 的 `authority_role` 必须与引用它的 Gate close/risk authority 一致。本记录为 `proposed`，
在被接受前不能作为任何 Authorization 的 `decision_source`。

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
| Default-branch commit | merge 后记入 Assignment History（不写回被绑定文件） |

复核：`git hash-object <path>` 与 `sha256sum <path>`。

## Chosen approach（proposed）

三份合同作为**可选** ops 追加（L-01、L-02、F-01），机器字段只用既有 envelope `extensions`，并遵守
`kos.*` 命名空间的 fail-closed 规则（HD-2）；Kit 提供模板、字段约定、每命名空间 JSON Schema 与
evaluator、参考工具（`kos-cleanup`、`kos-sim` lease）、opt-in 检查脚本与 fixtures；adopter 通过
Upgrade Review 对新 Assignment 显式采用。Kit Assignment 的 Exit 为阶段 R2 加阶段 R5 的 Kit 侧；
adopter 试点移交 adopter Assignment（HD-5）。目标为 compatible minor（候选名 `v0.10.0`）。

各能力的选项比较沿用 [`PD-KOS-WORKSPACE-001-APPROACH`](KOS-WORKSPACE-001-approach.md) 的
Capability 1–3 表（选项 C），其内容由设计 Rev 3 修订后的规则约束。

## Domain Owner 立场（ARCH-17）

Domain Owner（Architecture & Knowledge Steward）的立场以两条 review lane 的 round 2 结论与 Human 的
接受决定共同记录；本 Decision 在此之前不主张任何 Architecture 背书。

## Non-goals

- 修改 `core/`、KOS 2.0 authority/lifecycle、schema v1、validator 默认行为或 `required`；
- 在 Kit 中实现 Apple/`simctl` 或其他技术栈 adapter；
- 自动迁移 adopter、Active Assignment 或改写历史 AUTH / 证据指针；
- 自动授权任何清理、删除、merge、tag 或 Release。
