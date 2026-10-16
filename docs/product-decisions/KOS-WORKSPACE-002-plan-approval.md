# Decision: PD-KOS-WORKSPACE-002-PLAN — KOS-WORKSPACE-002 plan Rev 1 批准与 W0 立项合并授权

```kos-record
{
  "schema_version": {"major": 1, "minor": 0},
  "record_id": "PD-KOS-WORKSPACE-002-PLAN",
  "record_type": "decision",
  "title": "KOS-WORKSPACE-002 Plan Approval: plan Rev 1, with the W0 founding merge clause PW0-M1",
  "status": "accepted",
  "updated_at": "2026-10-16T17:25:19+08:00",
  "revalidation_triggers": ["scope_changed", "authority_revoked", "baseline_changed", "plan_revision_substantive", "plan_digest_changed", "independent_review_findings"],
  "parent_refs": ["KOS-WORKSPACE-002", "PD-KOS-WORKSPACE-002-APPROACH"],
  "decision": {
    "authority_role": "Product Lead",
    "decision_source": "Human Product Owner DoubleShy0N acting as Product Lead, explicit session confirmation 2026-10-16T17:22:00+08:00, verbatim: 「确认 KW002 W0 立项 Rev 3：变更清单 `2026-10-16-1615-KW002-CM-rev3.md` sha256 `dfbcba14f3c59db9bbb4ff54b00f815ed1d77ce486588416a23e4ebf13180112`（按其 §1 绑定 AS、AP、PL、PD、AU 的落库形态）；W0 审阅报告 `W0-Ra-quality.md` sha256 `f98ff3984c85cb558d61fd8ed98fa3dd974df7ede3569f994623bf46ec4d43fc`、`W0-Ra-architecture.md` sha256 `496c2819f6f27a4e3aec8214bf93aa39d8bfbb1152cc9055e9f36c7d46e09671`；W0 R-a 处置 sha256 `e6f3ce1c9b40a40f18a989f19a0749d2649113f2d664efcb86bfdc238e3b9831`；Rev 2 差异核对报告 `W0-Rev2-diffcheck-quality.md` sha256 `b879f5ffbd44810c7df2cdd48b178f2bd94cd5120699d98f21f0a3b8b9b9a877`、`W0-Rev2-diffcheck-architecture.md` sha256 `4780eedf95658662e851e8a6a0599fff65eb5b2fec3989536aa2dd378a02ebea`；Rev 3 差异核对报告 Quality sha256 `8734e4be98c51fa462782d0870b595bf7bf68032c84be48e154d7154396e81fc`、Architecture sha256 `36190a7ec1fab9a7ebf58da703fbbed77aa10a00979fd56c9e5fdbbcf49ed6c2`。据此：(1) 接受 PD-KOS-WORKSPACE-002-APPROACH 与 PD-KOS-WORKSPACE-002-PLAN（plan Rev 1 sha256 `1958fbae281fde9bbf5e888f4456ee6a93a25c2d823aee90a042f6e9c9380ff0`）；(2) 命名两位 reviewer 为 KOS Architecture Reviewer 与 KOS Quality Reviewer；(3) 签发 AUTH-KOS-WORKSPACE-002-PLAN，到期 2026-12-31；(4) 由工程师 bot（`7fa7acdf-f85c-45b8-888a-b9fdf8f375c8`）按 CM §2、§3 第 5 项新建 clone、开立项 PR，并按 PW0-M1 squash-merge、在合并时删除远端 head 分支（`ops/workspace-resources.md:222` 后半句的一次性例外；不含 Codex 核对，见 Human 2026-10-16 15:56 裁定）。」; confirmed text docs/product-decisions/human-seen/2026-10-16-1615-KW002-CM-rev3.md (sha256 dfbcba14f3c59db9bbb4ff54b00f815ed1d77ce486588416a23e4ebf13180112); defaults Q1-Q8 from the 2026-10-15T22:28:00+08:00 reply 「全部按默认，开始起草 W0 和 W-DOC 文档」; direction input 2026-10-15T22:41:00+08:00 verbatim: 「全部按默认，先发两位审阅者审 W0」 (CM section 6 items 1-3 and the merged-branch choice at defaults); direction input 2026-10-16T15:56:00+08:00 verbatim: 「Codex设等待时间这个是否可以取消？因为这个功能目前会消耗我的Codex额度，我已经关闭了，你可以保留一个记录，后续我如果额度充裕的话再开启吧。其他都从默认来吧」 (Codex automatic review turned off by the Human to save quota; PW0-M1 carries no Codex precondition and no @codex review; other D-1 items at defaults)",
    "scope": "Plan Rev 1 of KOS-WORKSPACE-002: docs/design/kos-workspace-002-plan.md, sha256 1958fbae281fde9bbf5e888f4456ee6a93a25c2d823aee90a042f6e9c9380ff0, git blob d9d1f6cfbd96c172018633855a2dfad79fdb976d; phases W0, W-DOC, W1, W2, W3, W4, W5 (adopter interface only), W6, W7 (optional); clause PW0-M1 for the W0 founding PR (head kos-workspace-002/w0-founding)",
    "outcome": "accepted: plan Rev 1 is the phase structure of KOS-WORKSPACE-002; PW0-M1 authorizes the squash-merge of the W0 founding PR with deletion of its remote head branch at merge, under every precondition of PW0-M1, as a one-time exception to the second half of ops/workspace-resources.md:222; approves no merge or deletion other than PW0-M1, no phase doc, no phase AUTH, no implementation, no ban lifting, no version, tag or Release",
    "expires_at": null
  }
}
```

## Current Status

| Field | Value |
|---|---|
| Status | accepted |
| Material non-claims | 计划结构，加上一条 merge 条款 `PW0-M1`。不批准任何 phase doc，不签发任何阶段 AUTH。不授权实施、`VERSION`、tag、Release，也不授权修改任何 adopter；除 `PW0-M1` 外不授权任何 merge 或删除 |

---

本记录不是 Authorization，也不是任何阶段 AUTH 的 `decision_source`。阶段 AUTH 的 `decision_source` 必须是批准该阶段 phase doc 的 Decision。本记录是 `AUTH-KOS-WORKSPACE-002-PLAN`（`plan_only`）的 `decision_source`，这与 001 由 `PD-KOS-WORKSPACE-001-R1-CLOSEOUT` 签发 `plan_only` 的做法同类：plan_only AUTH 本身就是计划授权。

## 记录的默认值

Q1–Q8 按 Assignment Authority 节的表（Q3 (d) 为审计草案 :263 的 4 类）。以后若有一项改变，属于 `plan_revision_substantive`，需要新的 Plan Decision 取代本记录。

## W0 立项合并授权（条款 `PW0-M1`）

`merge_authorization_ref`：`PD-KOS-WORKSPACE-002-PLAN` + `PW0-M1`。对象：head 为 `kos-workspace-002/w0-founding`、base 为 `main` 的唯一 PR（下称本 PR，编号 `N`）。执行者：agent `工程师`（`7fa7acdf-f85c-45b8-888a-b9fdf8f375c8`）。

**命令变量。** 本节中的 `<N>`（PR 号）和 `H`（head sha）是命令变量，不是 CM §4 的落库占位；落库时原样保留，从不替换。

**:222 例外。** 本条款是对 `ops/workspace-resources.md:222` 后半句（"merge 时不使用合并时删除分支的选项"）的一次性例外，只适用于未登记的分支 `kos-workspace-002/w0-founding`。:222 前半句（清理工具永不删除远端分支）不变。本条款不构成先例；W-DOC 规则落库之前，其他 PR 一律按 :222 执行。

**前置条件。** 任一不满足，就不合并、不删除，交 Human 处理：

1. **head 绑定。** `H` 是合并时的最终 head。PR 打开时记下初始 head；之后每有新提交，`H` 取新值，第 2–6 项对新的 `H` 重做。最终 `H` 写进 PR 描述。
2. **CI 绿。** 对 `H` 运行 `gh pr checks <N> --repo shchnk1103/kos-agent-kit`（或 GET `commits/H/check-runs`），`tests` 的 3.10 与 3.12 两个 job 都为 success。run id 写进 PR 描述。
3. **只读核对 `H`。** PR 打开之后、合并之前，由一条 lane 或 Human 对最终 `H` 做一次只读核对，内容是第 5 项；结果写进 PR 描述（编辑描述，不提交），之后随 W-DOC S1 的 History 落库。核对之后若再有提交，`H` 变化，这次核对要重做。
4. **分支上没有别的 PR。** GET `pulls?head=shchnk1103:kos-workspace-002/w0-founding&state=all` 恰好 1 条（本 PR）；GET `pulls?base=kos-workspace-002/w0-founding&state=open` 为空集合。
5. **没有未审内容（机械核对）。** 按 CM §4 对 `H` 核对：§1 的 5 个文件代入后 sha 一致；审计草案、CM、处置文件、确认文件和 6 份报告按原字节落库，sha 与确认原话或 CM 所列一致；确认文件中的原话等于 CM §8 模板、只替换了 sha 占位；`git diff --name-status origin/main...H` 恰好是 CM §2 的 15 个新增文件，没有修改或删除。`H` 的内容由这项核对完全确定，所以打开之后的提交只要通过本项即视为已核对。
6. **记录合法。** CM §7 的检查对 `H` 全部达到期望，结果原文写在 PR 描述中。
7. **合并命令。** 在 box clone **之外**运行：`gh pr merge <N> --repo shchnk1103/kos-agent-kit --squash --delete-branch --match-head-commit H`。这样只删除远端分支；clone 内同名本地分支保留，列入 W1 盘点。
8. **合并后只读核对。** PR `merged: true`，记下 `merge_commit_sha`；`refs/heads/kos-workspace-002/w0-founding` 返回 404；issue events 中有 `head_ref_deleted`。任一不符就停止，不重试删除，不恢复分支；`H` 仍可经 `refs/pull/<N>/head` 读取。恢复分支需要 Human 单独授权。

**Codex（Human 2026-10-16 15:56 +08:00 裁定）。** Human 已于 2026-10-16 关闭 Codex 自动审阅，以节省额度。本条款不含 Codex 前置条件：合并不等待 Codex，不发 `@codex review`；PR 描述写明「未经 Codex 审阅（已关闭）」。是否重新开启 Codex 由 Human 决定；恢复 Codex 核对需要后续 revision 或 Decision。

## Acceptance

- Decider：Human Product Owner DoubleShy0N acting as Product Lead
- Decided at：`2026-10-16T17:22:00+08:00`
- Source：明示会话确认，逐字记录在 envelope `decision_source`
- 被绑定的 plan 字节：见 envelope `scope`
