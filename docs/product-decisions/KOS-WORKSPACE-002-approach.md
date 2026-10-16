# Decision: PD-KOS-WORKSPACE-002-APPROACH — WBRLG 实现路线（复用 L-01/L-02，增量、只读优先）

```kos-record
{
  "schema_version": {"major": 1, "minor": 0},
  "record_id": "PD-KOS-WORKSPACE-002-APPROACH",
  "record_type": "decision",
  "title": "KOS-WORKSPACE-002 approach: WBRLG on top of the existing L-01 / L-02 contracts, read-only first",
  "status": "accepted",
  "updated_at": "2026-10-16T17:25:19+08:00",
  "revalidation_triggers": ["scope_changed", "authority_revoked", "baseline_changed", "independent_review_findings", "design_digest_changed"],
  "parent_refs": ["KOS-WORKSPACE-002", "KOS-WORKSPACE-001"],
  "decision": {
    "authority_role": "Product Lead",
    "decision_source": "Human Product Owner DoubleShy0N acting as Product Lead, explicit session confirmation 2026-10-16T17:22:00+08:00, verbatim: 「确认 KW002 W0 立项 Rev 3：变更清单 `2026-10-16-1615-KW002-CM-rev3.md` sha256 `dfbcba14f3c59db9bbb4ff54b00f815ed1d77ce486588416a23e4ebf13180112`（按其 §1 绑定 AS、AP、PL、PD、AU 的落库形态）；W0 审阅报告 `W0-Ra-quality.md` sha256 `f98ff3984c85cb558d61fd8ed98fa3dd974df7ede3569f994623bf46ec4d43fc`、`W0-Ra-architecture.md` sha256 `496c2819f6f27a4e3aec8214bf93aa39d8bfbb1152cc9055e9f36c7d46e09671`；W0 R-a 处置 sha256 `e6f3ce1c9b40a40f18a989f19a0749d2649113f2d664efcb86bfdc238e3b9831`；Rev 2 差异核对报告 `W0-Rev2-diffcheck-quality.md` sha256 `b879f5ffbd44810c7df2cdd48b178f2bd94cd5120699d98f21f0a3b8b9b9a877`、`W0-Rev2-diffcheck-architecture.md` sha256 `4780eedf95658662e851e8a6a0599fff65eb5b2fec3989536aa2dd378a02ebea`；Rev 3 差异核对报告 Quality sha256 `8734e4be98c51fa462782d0870b595bf7bf68032c84be48e154d7154396e81fc`、Architecture sha256 `36190a7ec1fab9a7ebf58da703fbbed77aa10a00979fd56c9e5fdbbcf49ed6c2`。据此：(1) 接受 PD-KOS-WORKSPACE-002-APPROACH 与 PD-KOS-WORKSPACE-002-PLAN（plan Rev 1 sha256 `1958fbae281fde9bbf5e888f4456ee6a93a25c2d823aee90a042f6e9c9380ff0`）；(2) 命名两位 reviewer 为 KOS Architecture Reviewer 与 KOS Quality Reviewer；(3) 签发 AUTH-KOS-WORKSPACE-002-PLAN，到期 2026-12-31；(4) 由工程师 bot（`7fa7acdf-f85c-45b8-888a-b9fdf8f375c8`）按 CM §2、§3 第 5 项新建 clone、开立项 PR，并按 PW0-M1 squash-merge、在合并时删除远端 head 分支（`ops/workspace-resources.md:222` 后半句的一次性例外；不含 Codex 核对，见 Human 2026-10-16 15:56 裁定）。」; confirmed text docs/product-decisions/human-seen/2026-10-16-1615-KW002-CM-rev3.md (sha256 dfbcba14f3c59db9bbb4ff54b00f815ed1d77ce486588416a23e4ebf13180112); direction input 2026-10-15T22:28:00+08:00 verbatim: 「全部按默认，开始起草 W0 和 W-DOC 文档」; direction input 2026-10-15T22:41:00+08:00 verbatim: 「全部按默认，先发两位审阅者审 W0」 (CM section 6 items 1-3 and the merged-branch choice at defaults)",
    "scope": "Approach for WBRLG in the Kit as analysed in docs/product-decisions/human-seen/2026-10-15-2230-WBRLG-gap-audit-plan-draft.md, sha256 ea9c3458a8154e09bfe58e7897d843d62ff694ed97fda9fd4389e5a1c70a1730, with defaults Q1-Q8 as recorded in KOS-WORKSPACE-002 Authority; reuse of L-01, L-02, F-01, guards and BDA; no daemon, database or new CLI framework; no core, kos-record-v1 schema, validator default or required change",
    "outcome": "accepted: KOS-WORKSPACE-002 builds WBRLG incrementally (W-DOC first, then read-only inventory, registration, eligibility and dry-run, gated apply, remote last) keeping the KOS authorization model stricter than the requirements text; authorizes no implementation, AUTH, ban lifting, version, tag or Release, and no merge or deletion (PW0-M1 in PD-KOS-WORKSPACE-002-PLAN is the only one)",
    "expires_at": null
  }
}
```

## Current Status

| Field | Value |
|---|---|
| Status | accepted |
| Material non-claims | 不是 Architecture / Quality 结论；不签发 AUTH；不授权实施、解除禁令、`VERSION`、tag、Release 或修改 adopter；merge 与删除只有 `PD-KOS-WORKSPACE-002-PLAN` 条款 `PW0-M1` 一项 |

---

## Chosen approach

1. **复用，不另起框架。** 台账仍然放在 Assignment envelope 的 `kos.resource-ledger`；状态机仍然是 L-01 的六个状态。spec 里的 `INTEGRATED` / `CLEANUP_ELIGIBLE` 只作为 audit 报告的派生列，不新增持久状态。
2. **授权模型保持现状，比 spec 更严。** spec 写的"自动清理"，在这里解读为"自动判定 + 生成待批清单"。只有 `ephemeral` 的 cache/derived/scratch 行，可以在任务级 `cleanup_task_resources` 预授权下自动执行。worktree、本地分支、远端分支必须逐行 AUTH。
3. **阶段顺序（安全优先）：** W-DOC（流程规则，不删除任何东西）→ W1 只读盘点 → W2 登记与存储根 → W3 判定与 dry-run → W4 门控 apply → W5 adopter → W6 远端 → W7 可选。
4. **不做：** daemon、数据库、事件总线、Subagent 资源继承树、引用计数、共享 DerivedData 的并发写协调。
5. **文档流程（Q3）：** 采用 (a)+(b)+(c)，并按 (d) 列出 4 类例外。具体规则由 W-DOC phase doc 定，另需单独的 Decision。

## Options considered

| 选项 | 结论 |
|---|---|
| 001 的 R6 | 不采用。001 已经 `closed`，已关闭的台账只能追加更正 |
| 新建独立的资源治理服务或 CLI | 不采用。与审计草案 §2（与现有 KOS 规则的冲突及调和）和 §4（分阶段计划）的结论相反 |
| 增量建设在 L-01/L-02 上（本选项） | 采用 |

spec 来自 Human 与 ChatGPT 的讨论，不在仓库中，也不落库；本记录只引用已落库的审计草案。
