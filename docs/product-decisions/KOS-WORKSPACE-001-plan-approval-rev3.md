# Decision: PD-KOS-WORKSPACE-001-PLAN-REV3 — KOS-WORKSPACE-001 plan Rev 3 批准

```kos-record
{
  "schema_version": {"major": 1, "minor": 0},
  "record_id": "PD-KOS-WORKSPACE-001-PLAN-REV3",
  "record_type": "decision",
  "title": "KOS-WORKSPACE-001 Plan Approval: plan Rev 3",
  "status": "proposed",
  "updated_at": "2026-09-30T09:31:00+08:00",
  "revalidation_triggers": ["scope_changed", "authority_revoked", "baseline_changed", "plan_revision_substantive", "plan_digest_changed", "independent_review_findings", "architecture_review_findings", "quality_review_findings"],
  "parent_refs": ["KOS-WORKSPACE-001", "PD-KOS-WORKSPACE-001-APPROACH-2", "PD-KOS-WORKSPACE-001-R1-HD"],
  "decision": {
    "authority_role": "Product Lead",
    "decision_source": "Proposed by Executor under PD-KOS-WORKSPACE-001-R1-HD (HD-1, HD-5, HD-7); acceptance requires Human Product Owner DoubleShy0N explicit session confirmation recorded verbatim (HD-6) after R1 round 2 re-review",
    "scope": "Plan Rev 3 of KOS-WORKSPACE-001: docs/design/kos-workspace-001-plan.md, sha256 b5082eadb93800652cea3937e6b0c7afd4184772bce6656878706a4543829b24, git blob c3fbf1ca8048afe6a8dbe133630bcf2240bb4418; phases R1, R2 and R5 (Kit side); R3/R4 handed off to a future Universe Keyboard adopter Assignment",
    "outcome": "proposed: supersede PD-KOS-WORKSPACE-001-PLAN with plan Rev 3 as the phase structure; approves no phase doc, no phase AUTH, no R2 implementation, no version, merge, tag or Release",
    "expires_at": null
  }
}
```

## Current Status

| Field | Value |
|---|---|
| Status | proposed |
| Decision state | proposed；接受需 R1 round 2 re-review 后 Human 明示会话确认的逐字记录（HD-6）；阶段状态见 Assignment envelope `current_phase` |
| Material non-claims | 未被接受；只涉及计划结构；不批准任何 phase doc、不签发任何阶段 AUTH；不授权 R2 实施、`VERSION`、merge、tag、Release 或任何 adopter 修改 |
| Next | 见 [Assignment](../assignments/KOS-WORKSPACE-001.md) Current Status |

---

Decision 的 `authority_role` 必须与引用它的 Gate close/risk authority 一致。本记录为 `proposed`，
在被接受前不能作为任何 Authorization 的 `decision_source`。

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
| Default-branch commit | merge 后记入 Assignment History（不写回被绑定文件） |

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

## What this approval would not mean

- 不签发任何阶段 AUTH；R2 AUTH 未创建；
- 不标记 R1 完成；
- 版本、`VERSION`、CHANGELOG、merge、tag、GitHub Release 与任何 adopter 修改各需独立授权。
