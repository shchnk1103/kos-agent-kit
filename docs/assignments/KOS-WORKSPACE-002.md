# Assignment: KOS-WORKSPACE-002 — 工作区、分支与资源生命周期治理（WBRLG，Kit 侧）

```kos-record
{
  "schema_version": {"major": 1, "minor": 0},
  "record_id": "KOS-WORKSPACE-002",
  "record_type": "assignment",
  "title": "Workspace, branch and resource lifecycle governance (WBRLG), Kit side",
  "lifecycle": "ready",
  "current_phase": "W-DOC S1 in progress: phase doc Rev 7 accepted by PD-KOS-WORKSPACE-002-PHASE-WDOC, AUTH-KOS-WORKSPACE-002-WDOC active (S1 only); W1 and later phases not authorized",
  "authorization_action": "phase_execution",
  "updated_at": "2026-10-16T23:08:37+08:00",
  "revalidation_triggers": ["scope_changed", "baseline_changed", "authority_revoked", "plan_revision_substantive", "independent_review_findings"],
  "parent_refs": ["KOS-WORKSPACE-001"],
  "authorization_refs": ["AUTH-KOS-WORKSPACE-002-WDOC"],
  "responsibilities": {
    "domain_owner": "Architecture & Knowledge Steward",
    "executor": "Grok Bot (remote agent box; docs and reference scripts): drafting by the KOS executor line; the W0 founding PR (box clone creation, commit, push, PR, PR description, merge under PW0-M1) and W-DOC S1 (phase_execution under AUTH-KOS-WORKSPACE-002-WDOC in the same box clone: commit, push, PR, PR description; merge under WD-3) by Grok Bot agent '工程师' (agent id 7fa7acdf-f85c-45b8-888a-b9fdf8f375c8)",
    "environment_executor": "Not applicable to this Kit Assignment: host, Xcode, DerivedData and simulator work (W5) is handed off to a Universe Keyboard adopter Assignment executed by Codex on the Human Product Owner's MacBook Pro",
    "human_dependency": "Human Product Owner DoubleShy0N: Decision acceptance, phase doc approval, phase AUTH, ban lifting, branch deletion, version, merge, tag and Release decisions",
    "architecture_reviewer": "Grok Bot agent 'KOS Architecture Reviewer' (agent id fcb4dac4-3537-48b6-9d1b-1659f0fe9f9e)",
    "quality_reviewer": "Grok Bot agent 'KOS Quality Reviewer' (agent id a5c8e452-45a6-436f-bd24-be2a3668c72d)",
    "product_approver": "Human Product Owner DoubleShy0N acting as Product Lead"
  },
  "extensions": {
    "kos.environment-reservation": {"version": "1.0-proposed", "needs": [], "env_policy": "none", "reservations": []},
    "kos.resource-ledger": {
      "version": "1.0-proposed",
      "carrier_rules": "w-doc-1",
      "carrier_prefix": "kos-workspace-002/",
      "rows": [],
      "carrier_history": [
        {"pr": 51, "head_ref": "kos-workspace-002/w0-founding", "head_sha": "fc1fda111889dcd6b83e2de4ebae105882a7fc0d", "merge_commit": "014fea1d7f74b9cf7125027f1327b83dd8dc14c8", "merged_at": "2026-10-16T17:38:31+08:00", "head_ref_deleted_at": "2026-10-16T17:38:34+08:00", "deletion_before": "fc1fda111889dcd6b83e2de4ebae105882a7fc0d", "raw_sha256": {"pull": "84fd9d6bcec2e69b6abc5b52e14c711afced646d248e1f9a09b38b7061c65b60", "events": "3a817f272608b800eeb64a91c4ea81ed503932b1718b48ce574f64b61a9a1e0c", "activity": "2e9de21cd3b25db65349fb37999a6d9b04b4b7b9bb67617982985c577c9a6ed3"}},
        {"pr": 52, "head_ref": "kos-workspace-002/wdoc-s1", "head_sha": "ede982122f9eb279b39701a7a01bbdc1322f2024", "merge_commit": "74e5035fcc8bacc54079d391b81323b869bcf70a", "merged_at": "2026-10-16T21:42:20+08:00", "head_ref_deleted_at": "2026-10-16T21:42:22+08:00", "deletion_before": "ede982122f9eb279b39701a7a01bbdc1322f2024", "raw_sha256": {"pull": "164ae76dcc70996eb8aaa8bca73426a8dc38ca656e3c7fff123b4f53cfc424ed", "events": "0e8b45ae19578c6044084d3d04c10c70ebad2bcd20a9ca5fb7f62121deb0cf80", "activity": "8f28710357f36326fe80a363a2c1294f959727bd2dccf5b0562f5c6c7671e63e"}}
      ]
    },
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
      "phase_docs": [
        {"phase": "W-DOC", "path": "docs/design/kos-workspace-002-phase-W-DOC.md", "revision": 7, "sha256": "ab15659f5bd5abb5a6c8383e12372550cc26bc8530a25277372e0c247e60d5bc", "git_blob": "2ff86eb9c0837c6237fd89dd6fad7c9d700ae47f", "decision_ref": "PD-KOS-WORKSPACE-002-PHASE-WDOC", "approval_state": "accepted"}
      ],
      "authorization_history": [
        {"auth_ref": "AUTH-KOS-WORKSPACE-002-PLAN", "action": "plan_only", "state": "consumed", "replaced_by": "AUTH-KOS-WORKSPACE-002-WDOC", "decision_ref": "PD-KOS-WORKSPACE-002-PHASE-WDOC"}
      ]
    }
  }
}
```

## Current Status

| Field | Value |
|---|---|
| Lifecycle | ready |
| Current Phase | W-DOC S1 in progress: phase doc Rev 7 accepted by PD-KOS-WORKSPACE-002-PHASE-WDOC, AUTH-KOS-WORKSPACE-002-WDOC active (S1 only); W1 and later phases not authorized |
| Material non-claims | 阶段 AUTH `AUTH-KOS-WORKSPACE-002-WDOC` 只覆盖 W-DOC S1（phase doc 7.1 的路径清单）；W1 及以后的阶段没有授权。两项禁令保持：真实路径 `kos_cleanup --apply`，真实 lease / adapter。S1 的 merge 与合并时删除远端 head 分支只由 `PD-KOS-WORKSPACE-002-PHASE-WDOC` 条款 `WD-3` 授权；除此之外不删除任何分支或路径。自 S1 起 002 采用 L-01 台账（`1.0-proposed`，`carrier_rules: "w-doc-1"`，`rows` 为空）；工作 PR 的 head 分支不登记为台账行。KOS-WORKSPACE-001 不变 |
| Next handoff / decision | S1 实现审阅（两条 lane）→ 对最终 `H` 的只读核对 → 按 `WD-3` 合并；之后 W1 phase doc 与 W-DOC closeout（W1 首个工作 PR 的最早提交） |
| 合并后事实 | W0 PR #51：已由 W-DOC S1 查询派生并写入 History 与 `carrier_history`（7.5）。W-DOC S1 PR #52：已由 W-DOC closeout（W1 S1 的第一个提交）查询派生并写入 History 与 `carrier_history` |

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

- **Entry（`ready`）：** Approach 与 Plan 为 `accepted`（立项时满足）；W-DOC phase doc 由一份 `accepted` Decision 批准，且有绑定其 digest 的 AUTH（W-DOC S1 时满足：`PD-KOS-WORKSPACE-002-PHASE-WDOC`，`AUTH-KOS-WORKSPACE-002-WDOC`，phase doc Rev 7 sha256 `ab15659f5bd5abb5a6c8383e12372550cc26bc8530a25277372e0c247e60d5bc`）。
- **Exit：** plan 中每个 Kit 阶段已 closeout，或由一份 `accepted` Decision 明确拒绝。台账在 closeout 时全部为终态（W-DOC 定稿规则）。W5 不是 Exit 条件。
- **Stop Conditions：** 需要修改 `core/`、`kos-record-v1` 或 validator 默认行为；Decision 或 AUTH 无法解析（`UNKNOWN`）；scope 超出当前阶段；reviewer 无法保持独立；merge 授权没有写明 head 分支怎么处理；`PW0-M1` 的任一前置条件不满足；任何删除缺少逐行授权；需要触碰 Universe Keyboard 仓库或真实设备。
- **W-DOC closeout 期限（phase doc 第 8 节）——已满足（`2026-10-16T23:08:37+08:00`，W-DOC closeout 写入 W1 S1 的第一个提交）：** S1 `merged_at` + 30 天内 W1 首个工作 PR 须已打开；`AUTH-KOS-WORKSPACE-002-WDOC` 的 `expires_at` − 7 天（2026-12-24T23:59:59+08:00）前 W-DOC closeout 须已落库；否则 Executor 向 Human 报告，由 Human 选择按兜底的例外名单第 2 类落库，或另行裁定。

## Resource Ledger（proposed L-01 format, not adopted）

本表是 envelope 台账扩展的派生视图；当前没有行。

| res_id | kind | host | locator | owner_lane | owner | created_at | baseline | retention | release_trigger | state |
|---|---|---|---|---|---|---|---|---|---|---|

## Authorization frontier

- 当前链：Assignment（`phase_execution`）→ [`AUTH-KOS-WORKSPACE-002-WDOC`](../authorizations/KOS-WORKSPACE-002-WDOC.md)（`active`，`unconsumed`，到期 2026-12-31T23:59:59+08:00，只含 W-DOC S1）→ `decision_source` [`PD-KOS-WORKSPACE-002-PHASE-WDOC`](../product-decisions/KOS-WORKSPACE-002-phase-WDOC-approval.md)（`accepted`）；被批准的 phase doc 列在 `kos.planning.phase_docs`。
- [`AUTH-KOS-WORKSPACE-002-PLAN`](../authorizations/KOS-WORKSPACE-002-plan-only.md)：`consumed`（`WD-2`，在 S1 内标记），由 `AUTH-KOS-WORKSPACE-002-WDOC` 接替，记在 `kos.planning.authorization_history`。
- 立项 PR 的 merge 与合并时删除：`PD-KOS-WORKSPACE-002-PLAN` 条款 `PW0-M1`（已执行）。S1 的 merge 与合并时删除：`PD-KOS-WORKSPACE-002-PHASE-WDOC` 条款 `WD-3`。
- 下一个 Human 决定：W1 phase doc 的 Decision 与 AUTH。

## Handoff

- 复核方式：仓库是 private，第三方复核需要有读权限的已认证账号。
- Revalidation Trigger：Kit 基线变化；plan 或 phase doc 有实质修订；合同语义变化。

## History

- `2026-10-16T17:22:00+08:00`（**W0 立项**）：Human 原话见 Authority 节。本 PR 新增 Assignment、两份 Decision、plan Rev 1、`plan_only` AUTH，以及 CM 列出的 human-seen 原字节（审计草案、CM、确认文件、W0 R-a 处置）和 `docs/reviews/` 下的 6 份 review 报告（W0 两份，Rev 2、Rev 3 差异核对各两份）。002 在 W0 期间不采用 L-01 台账，所以 T0–T5 不适用。本 PR 的 head 分支 `kos-workspace-002/w0-founding` 按 `PW0-M1` 在合并时删除；这是对 `ops/workspace-resources.md:222` 后半句的一次性例外，不构成先例。PR 由 agent `工程师`（`7fa7acdf-f85c-45b8-888a-b9fdf8f375c8`）执行；合并时的最终 head `H`、CI run id、对 `H` 的只读核对结果、CM §7 的检查结果，以及「未经 Codex 审阅（已关闭）」写在 PR 描述中。**合并后事实**（PR 号、squash sha、合并时刻、CI run id、`head_ref_deleted`）不另开 PR 写回，由 W-DOC S1 查询后写入本节；兜底见 Current Status。两项禁令保持。KOS-WORKSPACE-001 不变。
- `2026-10-16T20:31:00+08:00`（**W-DOC 确认与 S1 合并前事实**）：Human 逐字确认确认文件 `docs/product-decisions/human-seen/2026-10-16-2029-KW002-WDOC-CF-confirmation.md`（5996 B，sha256 `6572239dea49658c0b9e50e59426935aa78c3eb9bca7738e373aeadf208cc3ec`）中的原话（全文见 `PD-KOS-WORKSPACE-002-PHASE-WDOC` 的 `decision_source`）。据此 S1（head `kos-workspace-002/wdoc-s1`，base `main` `014fea1d7f74b9cf7125027f1327b83dd8dc14c8`，agent `工程师` 执行）落库：phase doc Rev 7（56064 B，sha256 `ab15659f5bd5abb5a6c8383e12372550cc26bc8530a25277372e0c247e60d5bc`，git blob `2ff86eb9c0837c6237fd89dd6fad7c9d700ae47f`）；按 WA Rev 7 A、B 两节落库的 Decision 与 AUTH（只替换 3 种占位，`<确认后写入时刻>` 为 `2026-10-16T20:44:53+08:00`，`<确认时刻>` 为 `2026-10-16T20:31:00+08:00`）；WA 原字节以 `.md.txt` 落库（23283 B，sha256 `c1e741b8af1ebf1b1f469d91f111754ef05d5e6a8cb91a8ab93170b9d0b708c8`）；确认文件、W-DOC Rev 4 处置（21683 B，sha256 `796ab395795f9a14cdfb707c0227eed25ae319b6b2b4c562d30699d4bbfe97ac`，Human 2026-10-16 19:13 +08:00 确认）与确认文件 sha 表所列的 9 份审阅报告按原字节落库，字节与 sha256 逐行等于该表。`AUTH-KOS-WORKSPACE-002-PLAN` 按 `WD-2` 标为 `consumed`（合并前可知的消费，按 phase doc 3.8 写在同一 PR）。Assignment 切到 `ready` / `phase_execution`，`kos.resource-ledger` 以 `1.0-proposed`、`carrier_rules: "w-doc-1"`、`carrier_prefix: "kos-workspace-002/"`、空 `rows` 启用；本 PR 按新规则自举：head 分支不登记为台账行，按 `WD-3` 在合并时删除；S1 的合并后事实按 `WD-4` 随 W-DOC closeout 写入。规则、模板、schema、工具与测试的改动见 phase doc 第 3–6 节与 `CHANGELOG.md`。合并前检查的钉定期望与结果原文写在 PR 描述中；PR 描述写明「未经 Codex 审阅（已关闭）」。两项禁令保持。KOS-WORKSPACE-001 与 Universe Keyboard 不变。
- `2026-10-16T20:31:00+08:00`（**Rev 7 差异核对 findings 的处置**，按默认「记入 S1 History / S1 实现审阅处理」，box-only 接受清单 `2026-10-16-2029-KW002-WDOC-Rev7-findings-accept.md` sha256 `91d1acbbefdb3fcb80c8829a5998714eed274bb16428cf004bc2bfc31feef35c`）：WDOC7-A-01 与原节字节相同的重复节只由标题唯一性核对发现，S1 的 PR 描述照此运行该核对；WDOC7-A-02 / WDOC7-Q-02 `comm` 与 `sort` 以 `LC_ALL=C` 运行，围栏计数以 `set -o pipefail`、`shopt -s nullglob` 在 `H` 的干净 checkout 上运行，期望 14 行；WDOC7-A-03 本节新写的行都不以井号标题开头；WDOC7-A-04 / WDOC7-Q-01 Rev 5 → Rev 7 累积变更清单是 box-only 辅助文件，不落库，其标签与描述错误不影响被绑定字节，记录在此；WDOC7-A-05 终止项绑定依赖在合并前运行 `--closeout`，由后续阶段（Assignment closeout 的 phase doc）钉定运行时点；WDOC7-A-06 `--closeout` 对终止项的数量与位置、`lifecycle`、PR 绑定、缺项、多余项与不一致各用不同的 `ledger_drift` message；WDOC7-Q-03 `git show` 失败时由 `comm -13` 的非空期望兜底，核对脚本另以 `set -e` 运行；WDOC7-Q-04 终止项绑定对 PR 关闭未合并、PR 不在列举中、`merged_at` 相同与 `head_ref` 不符都报 `ledger_drift`，`tests/test_kos_ledger_wdoc.py` 有对应用例；WDOC7-Q-05 activity 查不到删除记录时 `deletion_before` 写 `"unverifiable"`（schema 与 evaluator 都接受这一个常量），并交 Human；WDOC7-Q-06 Gates 期限行以 `rg -c '2026-12-24T23:59:59\+08:00'` 核对。起草方补充项 E-1..E-4 保留（Human 未否决）。
- `2026-10-16T20:44:53+08:00`（**W0 合并后事实，W-DOC S1 查询派生**，phase doc 7.5）：S1 Executor（agent `工程师`）按 phase doc 第 4 节重新查询，查得值全部等于 7.5 所列。命令都是 `gh api --include -H 'Accept: application/vnd.github+json' <path>`（只读 GET），raw sha256 按 `kos_ledger_check.py` 的 `raw_body_sha256`（头部之后的响应体文本）计算：`repos/shchnk1103/kos-agent-kit/pulls/51` → 200，raw `84fd9d6bcec2e69b6abc5b52e14c711afced646d248e1f9a09b38b7061c65b60`：#51，head `kos-workspace-002/w0-founding`，`head.sha` `fc1fda111889dcd6b83e2de4ebae105882a7fc0d`（最终 head `H`），base `main` `bedee83cd65dee5148d6475b5f971de183adf097`，`merged: true`，`merged_at` 2026-10-16T17:38:31+08:00，`merge_commit_sha` `014fea1d7f74b9cf7125027f1327b83dd8dc14c8`；`repos/shchnk1103/kos-agent-kit/pulls/51/files?per_page=100` → 200，raw `423837d5ab9d9cdf0856753b362ca63fdbd60ab398ed0de5277fe0c281cd8d83`：15 个文件，全部 `added`；`repos/shchnk1103/kos-agent-kit/commits/014fea1d7f74b9cf7125027f1327b83dd8dc14c8` → 200，raw `8468a7c63211e28ddb5ab5fca1a6ea3bfffb7fdd8044f34fe94b6067e0b03070`，与 `repos/shchnk1103/kos-agent-kit/commits/fc1fda111889dcd6b83e2de4ebae105882a7fc0d` → 200，raw `0b547241406b47c1bd3f7b6a501c9977a6436fb7a1d37518117d8c853db5d297`：两者 tree 都是 `4cff770d300470e598e5e82078820fc2e7460e94`；plan 与 W0 记录自此在 `main` 上可达；`repos/shchnk1103/kos-agent-kit/commits/fc1fda111889dcd6b83e2de4ebae105882a7fc0d/check-runs?per_page=100` → 200，raw `2c613dbc95000290b3d8454b6773f4f2c489991c1b69d1c06cd388a52f4769ce`：run `38880710541` 的 `tests (3.10)`（job `116906494344`）与 `tests (3.12)`（job `116906494650`）都为 `completed` / `success`，另有 GitGuardian Security Checks `success`；`repos/shchnk1103/kos-agent-kit/branches/kos-workspace-002%2Fw0-founding` → 404，raw `35a8e0403a6493e9dfa44e29a817364187590ba2fc33c970e82b038b568d4256`；`repos/shchnk1103/kos-agent-kit/issues/51/events?per_page=100` → 200，raw `3a817f272608b800eeb64a91c4ea81ed503932b1718b48ce574f64b61a9a1e0c`：`merged` 17:38:31、`closed` 17:38:32、`head_ref_deleted` 2026-10-16T17:38:34+08:00（actor `shchnk1103`）；`repos/shchnk1103/kos-agent-kit/activity?activity_type=branch_deletion&ref=refs%2Fheads%2Fkos-workspace-002%2Fw0-founding` → 200，raw `2e9de21cd3b25db65349fb37999a6d9b04b4b7b9bb67617982985c577c9a6ed3`：一条 branch-deletion，2026-10-16T17:38:33+08:00，`before` 等于 `H`。Human 确认：2026-10-16 17:22 +08:00；确认文件 `docs/product-decisions/human-seen/2026-10-16-1615-KW002-CF-confirmation.md` 8278 B，sha256 `5b88c712b45e2151657c8bed57ed3693cdc7eb364a0683102a3968f43bb016e1`；原话文件（box-only）`2026-10-16-1615-KW002-CF-sentence.txt` 1588 B，sha256 `c91f21b18843ebf55c513586658c720be06c29fca1e6d0c741771c25ef8a8709`。`H` 只读核对（`PW0-M1` 第 3 项）：Quality lane 报告，结论 Pass，16712 B，sha256 `166e3df483da649cb93f160697d2ba7a9fc772c3ba358a90d514f82c399c37fa`，按原字节落为 `docs/reviews/KOS-WORKSPACE-002-W0-PR51-H-check-quality.md`。草案 tar（box-only，已复核字节与 sha256）：Rev 1 `KW002-W0-WDOC-drafts.tar` 61440 B `944d595cd8e9afc1512aa1035db714e6a8a5f4937219c9adff2ef14381819195`；Rev 2 `KW002-W0-Rev2-drafts.tar` 81920 B `e4a1509854d31b3cf085cea00106c9eb410437478656d8e708e1766f78b1696c`；Rev 3 `KW002-W0-Rev3-drafts.tar` 92160 B `97520f7da0b53a0b38d97c8f15f064fbb3bc7e62caad6da577d976fceb2fa676`。同一组值写成 envelope `kos.resource-ledger.carrier_history` 的第一项（`raw_sha256` 取 pull、events、activity 三个响应体）。
- `2026-10-16T23:08:37+08:00`（**W-DOC closeout**，W1 phase doc 第 2 节，按 WD-4 与 WD §8 作为 W1 S1 PR 的第一个提交，先于任何 W1 提交与 W1 Decision 落库）：Executor（agent `工程师`）按 WD §4 重新查询，查得值全部等于 W1 phase doc 第 2 节的表。命令都是 `gh api --include -H 'Accept: application/vnd.github+json' <path>`（只读 GET），raw sha256 按 `kos_ledger_check.py` 的 `raw_body_sha256` 计算：`repos/shchnk1103/kos-agent-kit/pulls/52` → 200，raw `164ae76dcc70996eb8aaa8bca73426a8dc38ca656e3c7fff123b4f53cfc424ed`：#52，head `kos-workspace-002/wdoc-s1`，`head.sha` `ede982122f9eb279b39701a7a01bbdc1322f2024`（最终 head `H`），base `main` `014fea1d7f74b9cf7125027f1327b83dd8dc14c8`，`merged: true`，`merged_at` 2026-10-16T21:42:20+08:00，`merge_commit_sha` `74e5035fcc8bacc54079d391b81323b869bcf70a`，2 个提交，37 个文件（pull 响应体随 PR 元数据变化，WDOCS1-Q-04；W1 phase doc 第 2 节 21:50 记为 `42f9385b883cbac436fcb1629e91376deaa258a4b5231b6f78d28938d82fd149`，只记录，不比较）；`repos/shchnk1103/kos-agent-kit/pulls/52/commits?per_page=100` → 200，raw `4b858d8e41482b14a953098dcb1fa178beb577189ec74f09c3d5d38930512e80`：`c8a6c6a6ea120e3c375ca2679c9b65caf47b7aaf`（上一 head `R`，父提交 `014fea1d`）与 `ede982122f9eb279b39701a7a01bbdc1322f2024`（父提交 `R`）；`repos/shchnk1103/kos-agent-kit/pulls/52/files?per_page=100` → 200，raw `9adda34bc0ca7e94ff80175a2362e179cbf195172d4194086984664a6f35f34f`：37 个文件（21 个 `added`，16 个 `modified`）；`repos/shchnk1103/kos-agent-kit/commits/74e5035fcc8bacc54079d391b81323b869bcf70a` → 200，raw `6ac228f84f945bfffcb2239806eb0a3c0aec839e5a2ef1f4fdebd7db677d09f2`，与 `repos/shchnk1103/kos-agent-kit/commits/ede982122f9eb279b39701a7a01bbdc1322f2024` → 200，raw `50613d9bbbfc996960594a35a65f9dac172824aaa693a24c5100bec03a6485e0`：两者 tree 都是 `2a39a7a6228b7b0de7f4058708e44fcbd7cc3a01`，squash 提交的唯一父提交为 `014fea1d`；`repos/shchnk1103/kos-agent-kit/commits/ede982122f9eb279b39701a7a01bbdc1322f2024/check-runs?per_page=100` → 200，raw `cb8482e966e21f8e25d7bd2f3ca0c9c9a175c5a8b0355f3d9ee845f6b6137d6f`：run `38908592500` 的 `tests (3.10)`（job `117000563450`）与 `tests (3.12)`（job `117000565881`）都为 `completed` / `success`，GitGuardian Security Checks `success`；`repos/shchnk1103/kos-agent-kit/actions/runs/38908592500/attempts/1/jobs?per_page=100` → 200，raw `d2ab7c74ced0f344981a258e2905a624c21bb58c1367931fdda502befa63ce93`：attempt 1 中 `tests (3.10)` job `116998376008` `failure`（completed 2026-10-16T21:33:11+08:00，WDOCS1H-Q-01），`tests (3.12)` job `116998375614` `success`；`repos/shchnk1103/kos-agent-kit/actions/runs/38908592500/attempts/2/jobs?per_page=100` → 200，raw `a9486c17935844a269be125e51383ffd1c914b9c4173cfbdff1c483780fcfecc`：attempt 2 中 `tests (3.10)` job `117000563450` `success`（21:37:10–21:38:08 +08:00），`tests (3.12)` job `117000565881` `success`；`repos/shchnk1103/kos-agent-kit/commits/74e5035fcc8bacc54079d391b81323b869bcf70a/check-runs?per_page=100` → 200，raw `b852c76de08c9746a1ba2d758c397d27b3f893a1983c215888e46565e2032544`：合并后 push run `38909918409` 的 `tests (3.10)`（`117002856606`）与 `tests (3.12)`（`117002854860`）都为 `success`；`repos/shchnk1103/kos-agent-kit/branches/kos-workspace-002%2Fwdoc-s1` → 404，raw `35a8e0403a6493e9dfa44e29a817364187590ba2fc33c970e82b038b568d4256`；`repos/shchnk1103/kos-agent-kit/issues/52/events?per_page=100` → 200，raw `0e8b45ae19578c6044084d3d04c10c70ebad2bcd20a9ca5fb7f62121deb0cf80`：`merged` 21:42:20、`closed` 21:42:20、`head_ref_deleted` 2026-10-16T21:42:22+08:00（actor `shchnk1103`）；`repos/shchnk1103/kos-agent-kit/activity?activity_type=branch_deletion&ref=refs%2Fheads%2Fkos-workspace-002%2Fwdoc-s1` → 200，raw `8f28710357f36326fe80a363a2c1294f959727bd2dccf5b0562f5c6c7671e63e`：activity `46721827176`，branch_deletion，2026-10-16T21:42:21+08:00，`before` 等于 `H`。`kos_ledger_check.py --derive-merged KOS-WORKSPACE-002 RR --accept-proposed`（在线，exit 0，诊断 KOS3418 ×3）对 #52 给出相同的派生值与 raw sha256（pull、events、activity），列举页 1 页、status 200。同一组值写成 envelope `kos.resource-ledger.carrier_history` 的第二项（时刻写 `+08:00`，`raw_sha256` 取本次的 pull、events、activity）。**AUTH 消费：** `AUTH-KOS-WORKSPACE-002-WDOC` 按 W1-2 / WD-4 标为 `consumed`（合并后才发生的消费，写在下一个工作 PR，`ops/planning-lifecycle.md` 第五节）；Gates 中的 W-DOC closeout 期限行标为已满足。**Exit 证据（WD §8）：** S1 已合并；合并后只读核对全部符合（上列）；`H` 上 hosted CI 绿（attempt 2）与 `bash tests/run.sh` 412 OK；V-WDOC-1..19 通过；两条实现审阅 lane 为 Pass with conditions，条件已由 Human 处置（下文）。**区间核对（WD §8，本提交时）：** `gh pr list --repo shchnk1103/kos-agent-kit --base main --state merged --search "merged:>=2026-10-16T21:42:20+08:00" -L 1000 --json number,headRefName,mergedAt` 只返回 #52 自身（1 条，小于 1000）；分页列举 `pulls?state=all&base=main&per_page=100` 第 1 页 52 条、第 2 页 0 条，`merged_at` 不早于 #52 的只有 #52。#52 合并之后 `main` 上没有新增独立写回或记录 PR；到本 PR 最终 `H` 的核对在合并前重做，结果写进 T3 reconcile 一条与 PR 描述。**Human 原话的来源：** box 附件 `2026-10-16-2203-KW002-Human-quotes-2130-2136.md`（451 B，sha256 `6b659eb1be26c56113c9ba53516cd977a3c1ab73fdc4fc075ff13513543125bd`），本提交按原字节落为 `docs/product-decisions/human-seen/2026-10-16-2203-KW002-Human-quotes-2130-2136.md`；下列两条原话逐字取自该文件。Human 2026-10-16 21:30 +08:00，原话逐字：「接受 S1 实现审阅 findings（Architecture 51cf16d1…e1e0、Quality d4599e6e…14fc）全部按默认记入 History，接受 C-1、C-2；报告落库后，最终 H 只读核对通过且 CI 绿即按 WD-3 squash-merge 并删除远端分支」。据此接受的 S1 实现审阅 findings：Architecture 报告 `docs/reviews/KOS-WORKSPACE-002-WDOC-S1-architecture.md`（sha256 `51cf16d1b1b821445cb37e4f96678f5cf54920b67860dd2cd43c915f80d4e1e0`）的 WDOCS1-A-01（`carrier_prefix` 的 schema `pattern` 与 evaluator 在含换行的值上判定相反）、A-02（ops 文本规定 `method: platform_query`，schema 与 evaluator 拒绝，附 C-1）、A-03（同一 `pr` 两项时 `--closeout` 只核对最后一项）、A-04（给了 `--observations` 但无承载键时静默改走在线 GET）、A-05（在线查询的分页与基准分支写死为 `main`，失败方向偏严）、A-06（`exception_class` 未校验取值）、A-07（终止项"数量"与"位置"共用一条 message），以及该报告第 8 节对工程师偏差 2–7 的裁定（全部"可接受 / 记入 History"，偏差 6 附 C-1）；Quality 报告 `docs/reviews/KOS-WORKSPACE-002-WDOC-S1-quality.md`（sha256 `d4599e6eee701717668b5dc384cbf6c740be5647def605b9028ff4c6da9b14fc`）的 WDOCS1-Q-01（重复 `pr` 被覆盖，同 A-03）、Q-02（`platform_query`，后续阶段在首次使用前解决）、Q-03（`--timeliness` 只有离线 events）、Q-04（pull 响应体也随元数据变化）、Q-05（events 与 activity 只取一页）、Q-06（在线仓库名缺省取自 `git remote`）、Q-07（`raw_sha256_basis` 文本未区分离线原文），以及该报告第 3 节对偏差 1–9 的裁定（全部"可接受 / 记入 History"；偏差 6 后续阶段首次使用前必须解决）。全部按默认记入本条。**C-1、C-2 的定义：** 21:30 原话只写编号"接受 C-1、C-2"；定义不是 Human 原话，是 Human 当时看到的 Architecture 报告文本（`docs/reviews/KOS-WORKSPACE-002-WDOC-S1-architecture.md:33-34`，sha256 同上），逐字抄录如下。条件 C-1：在 `platform_query` 加入 `EVIDENCE_METHODS` 与 schema 枚举（或把 ops 文本改为现有枚举值）之前，`w-doc-1` 下的 merge 授权不选「保留」head 分支。条件 C-2：WDOCS1-A-01..07 与第 8 节对偏差 2–7 的裁定写入 S1 之后第一个记录位置的 History（下一个工作 PR 或 closeout），不为此单独开 PR。（W1 phase doc 第 2 节转述 C-1 时写作"或改用现有方法改写 ops 文本之前"，与报告原文"或把 ops 文本改为现有枚举值"措辞不同；以报告原文为准。）C-2 由本条满足：A-01..07 与偏差 2–7 的裁定写在 S1 之后第一个记录位置（本条），没有为此单独开 PR。C-1 继续有效（W1 phase doc 第 10 节 Q4）；002 没有保留分支行，W1 S1 的合并授权 W1-3 不选保留。**最终 `H` 核对：** Quality lane 报告 `W-DOC-S1-finalH-check-quality.md`（6886 B，sha256 `53f5cc024093a6d6fd6bc4bcb4a4120b9d071cbe7b7ea877cd7fec41c36e1d51`），结论 Pass；按原字节落为 `docs/reviews/KOS-WORKSPACE-002-WDOC-S1-finalH-check-quality.md`（W1 phase doc 第 10 节 Q1）。其 WDOCS1H-Q-01（Low）：attempt 1 中 `tests (3.10)` job `116998376008` 在 `tests/test_kos_cleanup.py:211` 的 `TemporaryDirectory` 清理时报 `OSError: [Errno 39] Directory not empty: 'objects'`，测试正文已通过，判定为与 S1 改动无关的偶发失败；W1 S1 按 W1 phase doc 第 10 节 Q3 只改测试以降低风险。Human 2026-10-16 21:36 +08:00 的重跑授权，原话逐字：「授权工程师只重跑 run 38908592500 的失败 job（gh run rerun 38908592500 --failed），仅此一次」；Executor 执行了一次 `gh run rerun 38908592500 --failed`，attempt 2 通过（上列）。**A-03 / WDOCS1-Q-01 不阻塞本提交：** #52 与 #51 的 `pr` 不同；`carrier_history` 各项 `pr` 唯一由 W1 phase doc 6.4 的核对兜住，W1 不修复（第 10 节 Q2）。两项禁令保持。KOS-WORKSPACE-001 与 Universe Keyboard 不变。

## Related records

- 审计：[`human-seen/2026-10-15-2230-WBRLG-gap-audit-plan-draft.md`](../product-decisions/human-seen/2026-10-15-2230-WBRLG-gap-audit-plan-draft.md)
- 立项变更清单：[`human-seen/2026-10-16-1615-KW002-CM-rev3.md`](../product-decisions/human-seen/2026-10-16-1615-KW002-CM-rev3.md)
- W0 R-a 处置：[`human-seen/2026-10-15-2305-KW002-W0-Ra-disposition.md`](../product-decisions/human-seen/2026-10-15-2305-KW002-W0-Ra-disposition.md)
- 前置任务：[`KOS-WORKSPACE-001`](KOS-WORKSPACE-001.md)（`closed`）
