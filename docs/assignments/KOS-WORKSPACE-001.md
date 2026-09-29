# Assignment: KOS-WORKSPACE-001 — 资源台账、环境租约与规划生命周期（可选 ops 提案）

```kos-record
{
  "schema_version": {"major": 1, "minor": 0},
  "record_id": "KOS-WORKSPACE-001",
  "record_type": "assignment",
  "title": "Resource ledger, environment lease and planning lifecycle optional ops proposal",
  "lifecycle": "assignment_pending",
  "current_phase": "Awaiting complete Assignment Decision",
  "authorization_action": "plan_only",
  "updated_at": "2026-09-29T22:15:00+08:00",
  "revalidation_triggers": ["scope_changed", "baseline_changed", "authority_revoked", "resource_ledger_changed"],
  "parent_refs": [],
  "authorization_refs": ["AUTH-KOS-WORKSPACE-001-PLAN"],
  "responsibilities": {
    "domain_owner": "Architecture & Knowledge Steward",
    "executor": "UNKNOWN",
    "environment_executor": "UNKNOWN",
    "human_dependency": "Human Product Owner: Assignment Decision, Approach Decision, Plan Approval, phase doc approval",
    "architecture_reviewer": "UNKNOWN",
    "quality_reviewer": "UNKNOWN",
    "product_approver": "Human Product Owner acting as Product Lead"
  },
  "extensions": {
    "kos.resource-ledger": {
      "version": "1.0-proposed",
      "rows": [
        {
          "res_id": "RES-1",
          "kind": "clone",
          "host": "agent-box",
          "locator": "/workspace/kw001/kos-agent-kit",
          "owner_lane": "KOS-WORKSPACE-001/r1-drafting",
          "created_at": "2026-09-29T22:09:00+08:00",
          "baseline": "37e8f11f6870b4592cd68426e5ef391c094502c6",
          "retention_class": "ephemeral",
          "release_trigger": "handoff",
          "state": "live"
        },
        {
          "res_id": "RES-2",
          "kind": "branch",
          "host": "github.com",
          "locator": "origin:docs/kos-workspace-001-design",
          "owner_lane": "KOS-WORKSPACE-001/r1-drafting",
          "created_at": "2026-09-29T22:15:00+08:00",
          "baseline": "37e8f11f6870b4592cd68426e5ef391c094502c6",
          "retention_class": "ephemeral",
          "release_trigger": "assignment_close",
          "state": "live"
        }
      ]
    },
    "kos.environment-reservation": {
      "version": "1.0-proposed",
      "sim_policy": "none"
    }
  }
}
```

## Current Status

| Field | Value |
|---|---|
| Lifecycle | assignment_pending |
| Current Phase | Awaiting complete Assignment Decision |
| Material non-claims | R1 设计草稿与 docs-only PR 不是 Assignment Decision、Architecture/Quality 结论、Plan Approval 或实施授权；不改 `core/`、schema、validator、`VERSION`、CHANGELOG；不 merge、不 tag、不 Release；不修改任何 adopter |
| Next handoff / decision | Human Product Owner：完成 Assignment Decision（Executor、Environment Executor、Reviewer 绑定），处置 [Approach Decision](../product-decisions/KOS-WORKSPACE-001-approach.md)，并决定是否批准 [plan](../design/kos-workspace-001-plan.md) Rev 1 |
| Residuals | None recorded；Assignment 未进入 Ready |

---

## Authority

- Assignment Authority: Product Lead（Human Product Owner acting as Product Lead）
- Decision Source / Date: pending — 完整 Assignment Decision 未记录。R1 起草、commit、push 与开 PR
  依据 Human Product Owner 在 `2026-09-29 Asia/Shanghai` 会话中的明确指示执行（不 merge），该指示
  不是本 Assignment 的完整 Assignment Decision，也不是 Approach / Plan 的接受。
- Product Approver: Human Product Owner acting as Product Lead

### Authority separation

| Authority | Holder | Boundary |
|---|---|---|
| Assignment / Approach / Plan Approval / phase doc 批准 | Human Product Owner（Product Lead） | 唯一可接受 Decision、签发 AUTH 的角色 |
| Domain correctness | Architecture & Knowledge Steward | 负责合同边界与 Source-of-Truth 归属；不代替 Product 决定 |
| Architecture / Quality 结论 | 独立 lane（`UNKNOWN`，待绑定） | 只读；不得是起草 executor |
| R1 起草 | 本会话 executor（box 上的独立 clone） | 只写本 Assignment、设计、plan、Approach Decision；不自我审阅、不接受任何 Decision |
| Validator 输出 | 无权威 | 只说明结构满足配置规则 |

### Human inputs recorded（2026-09-29 Asia/Shanghai）

以下 Human 决定作为本工作的输入（不是本 Assignment 或 Approach Decision 的接受）：

1. 接受带固定排除项的 ephemeral 任务资源预授权清理；
2. 原始证据在 tar + digest 归档并校验后删除；
3. golden simulator 成为只读模板，按任务 clone；历史 AUTH 绑定不改写；
4. 统一 `~/.kos-work`，禁止 `/private/tmp` worktree；Codex worktree 只需登记；
5. 单阶段且根因清楚的修复或 docs-only 可走 fast path；phase doc 由 Human 批准；
6. Apple adapter 保留在各项目，Kit 只保留通用合同。

## Boundary

- Scope: 设计三份新的可选 ops 合同——L-01 Resource Ledger / closeout hard gate / 预授权任务资源
  清理类、L-02 Environment lease、F-01 Planning lifecycle——及其 Approach Decision、分阶段 plan
  和兼容性、迁移、验证矩阵；compatible minor，候选 `v0.10.0`。
- Non-goals: 修改 `core/`、KOS 2.0 lifecycle/authority、schema v1、`scripts/kos_validate.py` 或
  `required`；在 Kit 中实现 Apple/`simctl` adapter；编写或提交脚本/代码（R2 前）；修改 `VERSION`
  或 CHANGELOG；merge、tag、Release；修改或迁移任何 adopter 仓库、Active Assignment、历史 AUTH
  或证据指针；接受任何 Decision。
- Required Inputs: Kit `v0.9.0` `main` `37e8f11f6870b4592cd68426e5ef391c094502c6`；
  `core/assignment-policy.md`；`core/documentation-governance.md`；`core/upgrade-governance.md`；
  `ops/kos-2.1-operational-maturity.md`（M-02、M-03、M-05、A-01）；
  `ops/kos-2.2-operational-reliability.md`（R-05、R-07、R-08）；`ops/agent-orchestration.md`
  （writer lease、lane）；`ops/agent-execution.md`；`ops/human-operated-evidence-gate.md`；
  `schemas/kos-record-v1.schema.json`；`templates/docs/`；2026-09-29 Universe Keyboard 清理的
  host-local 观察（non-authoritative）。

## Assignment

- Domain Owner: Architecture & Knowledge Steward
- Executor: UNKNOWN — R1 草稿由本会话 executor 按 Human 指示完成；R2 及以后需 Assignment Decision 命名
- Environment Executor: UNKNOWN — R1 为 `Not Applicable`（docs only，无设备/simulator/端口）；R3 起需 host 上执行的 agent
- Human Dependency: Human Product Owner — Assignment Decision、Approach Decision、Plan Approval、每个 phase doc 批准、版本/merge/tag/Release
- Architecture Reviewer: UNKNOWN — 需独立只读 lane
- Quality Reviewer: UNKNOWN — 需独立只读 lane

## Environment reservation（proposed L-02 format, not adopted）

| Field | Value |
|---|---|
| sim_policy | `none` |
| base_env_id / device_type / runtime / resolved_udid | Not applicable（`sim_policy: none`） |
| allowed_ops | none |
| lease_ref | none |
| release_trigger | Not applicable |

## Resource Ledger（proposed L-01 format, not adopted）

L-01 尚未采用；下表仅为自用示例，不触发 closeout hard gate，也不授权任何清理。

| res_id | kind | host | locator | owner_lane | created_at | baseline | retention_class | release_trigger | state |
|---|---|---|---|---|---|---|---|---|---|
| RES-1 | clone | agent-box | `/workspace/kw001/kos-agent-kit` | KOS-WORKSPACE-001/r1-drafting | 2026-09-29T22:09:00+08:00 | `37e8f11` | ephemeral | handoff | live |
| RES-2 | branch | github.com | `origin:docs/kos-workspace-001-design` | KOS-WORKSPACE-001/r1-drafting | 2026-09-29T22:15:00+08:00 | `37e8f11` | ephemeral | assignment_close | live |

## Gates

- Entry Criteria: 完整 Assignment Decision（所有 `UNKNOWN` 已命名或有理由 `Not Applicable`）；
  Approach Decision `accepted`；Plan Approval `accepted`；当前阶段 phase doc 已批准且有绑定其 digest 的 AUTH。
- Exit Criteria: 被接受的合同子集在 Kit 中实现并通过独立 review（R2）；试点证据（R3/R4）；
  收紧决定（R5）；台账全部行满足 closeout 条件。
- Stop Conditions: 需要修改 `core/`、KOS 2.0 lifecycle、schema v1 或 validator 默认行为；
  项目特有 adapter 进入 Kit；Decision 或 AUTH 无法解析（A-01 `UNKNOWN`）；scope 超出当前 phase；
  reviewer 独立性无法建立；任何 merge/tag/Release/adopter 动作缺少独立授权。

## Authorization frontier（可选 A-01 / B-01）

- Current authorization chain: Assignment → `AUTH-KOS-WORKSPACE-001-PLAN`（**not issued**）→ Decision（none accepted）。
  按 A-01 解析结果为 `UNKNOWN`；本 Assignment 不宣称任何已授权片段。
- Current authorized action / target / scope / exclusions: `UNKNOWN`。`authorization_action: plan_only`
  是 F-01 提案下 Plan Approval 前唯一允许的值；未来签发的 plan-only AUTH 必须含 exclusion `source_change`。
- Next Human decision (only if needed): 完成 Assignment Decision 并处置 Approach Decision 与 Plan Rev 1；
  即时影响仅为记录更新，不触发实施、merge 或 Release。

`Current Status` 和本节均为 derived presentation。任何链路缺失、冲突、过期、被替代、已消费或范围扩大时，写 `UNKNOWN` 并请求决定；不得推断授权。

## Stage dependencies (optional)

阶段划分见 [plan](../design/kos-workspace-001-plan.md)：R1 design（当前）、R2 Kit 实施、R3
Universe Keyboard 试点采用、R4 规划流程试点与 Active Work 精简、R5 基于证据的收紧。未来阶段的
Entry 不是当前阶段的输入；阶段划分须由 Assignment Authority 确认。

## Handoff

- Handoff Target: 独立 Architecture lane → 独立 Quality lane → Human Product Owner（均待绑定）
- Required Handoff Content: 冻结基线 `37e8f11`；PR head；设计、Decision、plan、本 Assignment 路径；
  ID 选择理由；兼容/迁移表；validation matrix；validator 输出；未决 Human 决定清单。
- Revalidation Trigger: Kit 基线变化；合同改动 authority/lifecycle/schema/validator 语义；adopter
  证据改变通用/项目边界；目标版本或发布范围变化。

## History

- `2026-09-29 Asia/Shanghai`: 按 Human Product Owner 指示，在 box 上独立 clone 的分支
  `docs/kos-workspace-001-design` 起草 R1 设计、Approach Decision（`proposed`）、plan Rev 1 与本
  Assignment（`assignment_pending`），并开 docs-only PR（不 merge）。未接受任何 Decision，未签发 AUTH，
  未修改 `core/`、schema、validator、`VERSION` 或 CHANGELOG。

## Related records

- Design: [`kos-workspace-001-resource-ledger-lease-planning.md`](../design/kos-workspace-001-resource-ledger-lease-planning.md)
- Approach Decision: [`KOS-WORKSPACE-001-approach.md`](../product-decisions/KOS-WORKSPACE-001-approach.md)
- Plan: [`kos-workspace-001-plan.md`](../design/kos-workspace-001-plan.md)

> Envelope 是 lifecycle/current phase 的 canonical owner；上表为 derived
> mirror。进入 `ready` 或 `active` 前必须替换全部 `UNKNOWN`。
