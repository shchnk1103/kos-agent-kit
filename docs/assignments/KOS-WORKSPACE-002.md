# Assignment: KOS-WORKSPACE-002 — 工作区、分支与资源生命周期治理（WBRLG，Kit 侧）

```kos-record
{
  "schema_version": {"major": 1, "minor": 0},
  "record_id": "KOS-WORKSPACE-002",
  "record_type": "assignment",
  "title": "Workspace, branch and resource lifecycle governance (WBRLG), Kit side",
  "lifecycle": "acknowledged",
  "current_phase": "W0 founding recorded; W-DOC phase doc drafting authorized by AUTH-KOS-WORKSPACE-002-PLAN; no phase execution authorized",
  "authorization_action": "plan_only",
  "updated_at": "2026-10-16T17:25:19+08:00",
  "revalidation_triggers": ["scope_changed", "baseline_changed", "authority_revoked", "plan_revision_substantive", "independent_review_findings"],
  "parent_refs": ["KOS-WORKSPACE-001"],
  "authorization_refs": ["AUTH-KOS-WORKSPACE-002-PLAN"],
  "responsibilities": {
    "domain_owner": "Architecture & Knowledge Steward",
    "executor": "Grok Bot (remote agent box; docs and reference scripts): drafting by the KOS executor line; the W0 founding PR (box clone creation, commit, push, PR, PR description, merge under PW0-M1) by Grok Bot agent '工程师' (agent id 7fa7acdf-f85c-45b8-888a-b9fdf8f375c8)",
    "environment_executor": "Not applicable to this Kit Assignment: host, Xcode, DerivedData and simulator work (W5) is handed off to a Universe Keyboard adopter Assignment executed by Codex on the Human Product Owner's MacBook Pro",
    "human_dependency": "Human Product Owner DoubleShy0N: Decision acceptance, phase doc approval, phase AUTH, ban lifting, branch deletion, version, merge, tag and Release decisions",
    "architecture_reviewer": "Grok Bot agent 'KOS Architecture Reviewer' (agent id fcb4dac4-3537-48b6-9d1b-1659f0fe9f9e)",
    "quality_reviewer": "Grok Bot agent 'KOS Quality Reviewer' (agent id a5c8e452-45a6-436f-bd24-be2a3668c72d)",
    "product_approver": "Human Product Owner DoubleShy0N acting as Product Lead"
  },
  "extensions": {
    "kos.environment-reservation": {"version": "1.0-proposed", "needs": [], "env_policy": "none", "reservations": []},
    "kos.planning": {
      "version": "1.0-proposed",
      "plan_path": "docs/design/kos-workspace-002-plan.md",
      "plan_revision": 1,
      "plan_sha256": "1958fbae281fde9bbf5e888f4456ee6a93a25c2d823aee90a042f6e9c9380ff0",
      "plan_git_blob": "d9d1f6cfbd96c172018633855a2dfad79fdb976d",
      "plan_ref": "PD-KOS-WORKSPACE-002-PLAN",
      "plan_approval_state": "accepted",
      "approach_ref": "PD-KOS-WORKSPACE-002-APPROACH",
      "approach_state": "accepted",
      "superseded_refs": [],
      "phase_docs": [],
      "authorization_history": []
    }
  }
}
```

## Current Status

| Field | Value |
|---|---|
| Lifecycle | acknowledged |
| Current Phase | W0 founding recorded; W-DOC phase doc drafting authorized by AUTH-KOS-WORKSPACE-002-PLAN; no phase execution authorized |
| Material non-claims | 没有阶段 AUTH，没有 `source_change`。两项禁令保持：真实路径 `kos_cleanup --apply`，真实 lease / adapter。除立项分支 `kos-workspace-002/w0-founding` 按 `PW0-M1` 在合并时删除外，不删除任何分支或路径。W0 期间 002 不采用 L-01 台账，`kos_ledger_check` 对 002 预期报 KOS3113 `ledger_missing`，直到 W-DOC 启用台账；这不是违规。KOS-WORKSPACE-001 不变 |
| Next handoff / decision | W-DOC phase doc 草案 → 两条只读 lane → Human 逐字确认 W-DOC Decision 与 AUTH |
| 合并后事实 | 待完成：随 W-DOC S1 写入（查询派生）；W-DOC 被拒、停止或 PLAN 在 S1 合并前到期时，随例外名单第 1 类或第 2 类的记录写入 |

---

## Authority

- Assignment Authority: Product Lead（Human Product Owner DoubleShy0N acting as Product Lead）。
- 方向输入（不是 Decision）：
  - Human 2026-10-15 22:28 +08:00 回复「全部按默认，开始起草 W0 和 W-DOC 文档」，针对审计草案（sha256 `ea9c3458a8154e09bfe58e7897d843d62ff694ed97fda9fd4389e5a1c70a1730`）的 Q1–Q8。
  - Human 2026-10-15 22:41 +08:00 回复「全部按默认，先发两位审阅者审 W0」：W0 先过两条只读 lane；沿用 001 的两位 reviewer；立项分支在合并时删除；新规则下已合并的分支不登记、合并时删除、事实查询派生，除非 merge 授权写明保留。
  - Human 2026-10-16 15:28 +08:00 确认 W0 R-a 处置 `2026-10-15-2305-KW002-W0-Ra-disposition.md`（sha256 `e6f3ce1c9b40a40f18a989f19a0749d2649113f2d664efcb86bfdc238e3b9831`），全部按默认（M-1..M-21）。
  - Human 2026-10-16 15:56 +08:00 就 Rev 2 差异核对条件 D-1 回复：「Codex设等待时间这个是否可以取消？因为这个功能目前会消耗我的Codex额度，我已经关闭了，你可以保留一个记录，后续我如果额度充裕的话再开启吧。其他都从默认来吧」。记录：Human 已于 2026-10-16 关闭 Codex 自动审阅，以节省 Codex 额度；立项 PR 不等待 Codex，不发 `@codex review`；PR 描述写明「未经 Codex 审阅（已关闭）」。是否重新开启 Codex 由 Human 决定；恢复 Codex 核对需要后续 revision 或 Decision。D-1 的其余各项按默认出 Rev 3。
- Decision Source / Date（W0 立项）：Human 明示会话确认，`2026-10-16T17:22:00+08:00`，原话逐字：「确认 KW002 W0 立项 Rev 3：变更清单 `2026-10-16-1615-KW002-CM-rev3.md` sha256 `dfbcba14f3c59db9bbb4ff54b00f815ed1d77ce486588416a23e4ebf13180112`（按其 §1 绑定 AS、AP、PL、PD、AU 的落库形态）；W0 审阅报告 `W0-Ra-quality.md` sha256 `f98ff3984c85cb558d61fd8ed98fa3dd974df7ede3569f994623bf46ec4d43fc`、`W0-Ra-architecture.md` sha256 `496c2819f6f27a4e3aec8214bf93aa39d8bfbb1152cc9055e9f36c7d46e09671`；W0 R-a 处置 sha256 `e6f3ce1c9b40a40f18a989f19a0749d2649113f2d664efcb86bfdc238e3b9831`；Rev 2 差异核对报告 `W0-Rev2-diffcheck-quality.md` sha256 `b879f5ffbd44810c7df2cdd48b178f2bd94cd5120699d98f21f0a3b8b9b9a877`、`W0-Rev2-diffcheck-architecture.md` sha256 `4780eedf95658662e851e8a6a0599fff65eb5b2fec3989536aa2dd378a02ebea`；Rev 3 差异核对报告 Quality sha256 `8734e4be98c51fa462782d0870b595bf7bf68032c84be48e154d7154396e81fc`、Architecture sha256 `36190a7ec1fab9a7ebf58da703fbbed77aa10a00979fd56c9e5fdbbcf49ed6c2`。据此：(1) 接受 PD-KOS-WORKSPACE-002-APPROACH 与 PD-KOS-WORKSPACE-002-PLAN（plan Rev 1 sha256 `1958fbae281fde9bbf5e888f4456ee6a93a25c2d823aee90a042f6e9c9380ff0`）；(2) 命名两位 reviewer 为 KOS Architecture Reviewer 与 KOS Quality Reviewer；(3) 签发 AUTH-KOS-WORKSPACE-002-PLAN，到期 2026-12-31；(4) 由工程师 bot（`7fa7acdf-f85c-45b8-888a-b9fdf8f375c8`）按 CM §2、§3 第 5 项新建 clone、开立项 PR，并按 PW0-M1 squash-merge、在合并时删除远端 head 分支（`ops/workspace-resources.md:222` 后半句的一次性例外；不含 Codex 核对，见 Human 2026-10-16 15:56 裁定）。」。确认的文本是 [`human-seen/2026-10-16-1615-KW002-CM-rev3.md`](../product-decisions/human-seen/2026-10-16-1615-KW002-CM-rev3.md)（sha256 `dfbcba14f3c59db9bbb4ff54b00f815ed1d77ce486588416a23e4ebf13180112`），它按 sha256 列出本 Assignment 和其余立项记录的落库形态。这次确认接受 Approach 和 Plan，命名 reviewer，签发 `plan_only` AUTH，并通过 `PD-KOS-WORKSPACE-002-PLAN` 条款 `PW0-M1` 授权立项 PR 的 squash-merge 与合并时删除 head 分支。根 Decision 的确认方式沿用 001 的 HD-6：以 Human 在会话中的明确确认为准，并逐字记录。

### Authority separation

| Authority | Holder | Boundary |
|---|---|---|
| Decision / phase doc 批准 / AUTH / 解除禁令 / 删除 | Human Product Owner DoubleShy0N（Product Lead） | 唯一有权的角色 |
| Architecture 结论 | `KOS Architecture Reviewer` | 只读，独立于 Executor lineage |
| Quality 结论 | `KOS Quality Reviewer` | 只读，独立于 Executor 与 Architecture lane |
| 文档与参考脚本 | Executor：Grok Bot（起草由 KOS 执行线完成；立项 PR 由 agent `工程师` `7fa7acdf-f85c-45b8-888a-b9fdf8f375c8` 在新建的 box clone 中执行） | 脚本只在阶段 AUTH 之后写；不自我审阅；不接受 Decision |
| Host 执行 | 不适用 | W5 交给 Universe Keyboard adopter Assignment |

独立性：两条 lane 与执行线共用同一台 box 和同一 gh 账号 `shchnk1103`，已如实披露。按 001 [RAD] G-13 的认定，这不构成不独立（Human 2026-10-16 15:28 确认处置 M-21）。

### 已确定的默认值（Q1–Q8，Human 2026-10-15 22:28「全部按默认」）

| # | 问题 | 采用的默认 |
|---|---|---|
| Q1 | 新开还是 R6 | 新开 KOS-WORKSPACE-002；001 保持 `closed`，只追加更正 |
| Q2 | 自动清理边界 | 只有 `ephemeral` 的 cache/derived/scratch 行，在任务级预授权下自动执行；worktree、本地分支、远端分支逐行 AUTH |
| Q3 | docs PR 规则 | (a) 记录随工作 PR；(b) 合并后事实改为查询派生，或批量带入下一个工作 PR，closeout 定稿；(c) 写回 PR 不引出它自己的写回；(d) 例外名单只有 4 类：Assignment closeout；没有工作 PR 可以携带时的 Human Decision 原字节；期限违约（T5）记录；安全事件。已关闭 Assignment 的更正随该阶段的工作 PR 落库，不单列一类 |
| Q4 | Kit 自用记录从 `1.0-proposed` 转为 `1.0` | 先不转；W-DOC 之后再决定 |
| Q5 | 001 遗留的 16 个 `s33-*` 远端分支和 RES-1 | W1 盘点后，在 W6 用一份新 BDA 一次删完；在那之前不动 |
| Q6 | 已集成 worktree 的保留期 | 24h（沿用现有守卫），可配置 |
| Q7 | Universe Keyboard 的 host/Xcode 部分 | 另开 UK adopter Assignment，由 Codex 执行；Kit 不改 UK |
| Q8 | box 上约 25 个未登记的工作目录 | 只在 W1 报告中列出，不删除；Human 确认后再处理 |

## Boundary

- **Scope：** 按 plan Rev 1 在 Kit 中分阶段建设 WBRLG：W-DOC（文档并入工作 PR）、W1 只读盘点、W2 登记与存储根、W3 判定与 dry-run、W4 门控 apply 与历史资源、W6 远端，以及可选的 W7。W5 只给出 adopter 接口。每个阶段都要有自己的 phase doc、`accepted` Decision 和绑定该 phase doc digest 的 AUTH。
- **Non-goals：** 常驻进程、数据库、事件总线、通用调度器；在 Kit 中实现 Apple/`simctl` adapter；修改 `core/`、`kos-record-v1` schema 或 validator 默认行为；修改 Universe Keyboard；没有单独 Decision 就解除两项禁令；没有 BDA 就删除远端分支；修改 KOS-WORKSPACE-001 的既有字节。
- **与 001 的关系：** 复用 001 的 L-01/L-02/F-01 合同、守卫、BDA、两条 review lane、phase doc 绑定 AUTH 的流程。001 的 R5 明确拒绝（PR #46）只约束 R5。002 要重新提出其中某项（例如 Profile 字段），必须另立 Decision 并引用 PR #46。

## Gates

- **Entry（`ready`）：** Approach 与 Plan 为 `accepted`（立项时满足）；W-DOC phase doc 由一份 `accepted` Decision 批准，且有绑定其 digest 的 AUTH（未满足）。
- **Exit：** plan 中每个 Kit 阶段已 closeout，或由一份 `accepted` Decision 明确拒绝。台账在 closeout 时全部为终态（W-DOC 定稿规则）。W5 不是 Exit 条件。
- **Stop Conditions：** 需要修改 `core/`、`kos-record-v1` 或 validator 默认行为；Decision 或 AUTH 无法解析（`UNKNOWN`）；scope 超出当前阶段；reviewer 无法保持独立；merge 授权没有写明 head 分支怎么处理；`PW0-M1` 的任一前置条件不满足；任何删除缺少逐行授权；需要触碰 Universe Keyboard 仓库或真实设备。

## Authorization frontier

- 当前链：Assignment（`plan_only`）→ [`AUTH-KOS-WORKSPACE-002-PLAN`](../authorizations/KOS-WORKSPACE-002-plan-only.md)（`active`，`unconsumed`，到期 2026-12-31T23:59:59+08:00）→ `decision_source` `PD-KOS-WORKSPACE-002-PLAN`。
- 立项 PR 的 merge 与合并时删除：`PD-KOS-WORKSPACE-002-PLAN` 条款 `PW0-M1`。
- 下一个 Human 决定：W-DOC Decision（批准 phase doc）和 W-DOC AUTH。见 W-DOC 草案。

## Handoff

- 复核方式：仓库是 private，第三方复核需要有读权限的已认证账号。
- Revalidation Trigger：Kit 基线变化；plan 或 phase doc 有实质修订；合同语义变化。

## History

- `2026-10-16T17:22:00+08:00`（**W0 立项**）：Human 原话见 Authority 节。本 PR 新增 Assignment、两份 Decision、plan Rev 1、`plan_only` AUTH，以及 CM 列出的 human-seen 原字节（审计草案、CM、确认文件、W0 R-a 处置）和 `docs/reviews/` 下的 6 份 review 报告（W0 两份，Rev 2、Rev 3 差异核对各两份）。002 在 W0 期间不采用 L-01 台账，所以 T0–T5 不适用。本 PR 的 head 分支 `kos-workspace-002/w0-founding` 按 `PW0-M1` 在合并时删除；这是对 `ops/workspace-resources.md:222` 后半句的一次性例外，不构成先例。PR 由 agent `工程师`（`7fa7acdf-f85c-45b8-888a-b9fdf8f375c8`）执行；合并时的最终 head `H`、CI run id、对 `H` 的只读核对结果、CM §7 的检查结果，以及「未经 Codex 审阅（已关闭）」写在 PR 描述中。**合并后事实**（PR 号、squash sha、合并时刻、CI run id、`head_ref_deleted`）不另开 PR 写回，由 W-DOC S1 查询后写入本节；兜底见 Current Status。两项禁令保持。KOS-WORKSPACE-001 不变。

## Related records

- 审计：[`human-seen/2026-10-15-2230-WBRLG-gap-audit-plan-draft.md`](../product-decisions/human-seen/2026-10-15-2230-WBRLG-gap-audit-plan-draft.md)
- 立项变更清单：[`human-seen/2026-10-16-1615-KW002-CM-rev3.md`](../product-decisions/human-seen/2026-10-16-1615-KW002-CM-rev3.md)
- W0 R-a 处置：[`human-seen/2026-10-15-2305-KW002-W0-Ra-disposition.md`](../product-decisions/human-seen/2026-10-15-2305-KW002-W0-Ra-disposition.md)
- 前置任务：[`KOS-WORKSPACE-001`](KOS-WORKSPACE-001.md)（`closed`）
