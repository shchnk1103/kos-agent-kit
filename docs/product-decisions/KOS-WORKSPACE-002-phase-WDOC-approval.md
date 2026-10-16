# Decision: PD-KOS-WORKSPACE-002-PHASE-WDOC — KOS-WORKSPACE-002 W-DOC phase doc Rev 7 批准与 S1 合并授权

```kos-record
{
  "schema_version": {"major": 1, "minor": 0},
  "record_id": "PD-KOS-WORKSPACE-002-PHASE-WDOC",
  "record_type": "decision",
  "title": "KOS-WORKSPACE-002 phase W-DOC approval (docs ride in the work PR), with the S1 merge clause WD-3",
  "status": "accepted",
  "updated_at": "2026-10-16T20:44:53+08:00",
  "revalidation_triggers": ["scope_changed", "authority_revoked", "baseline_changed", "phase_doc_digest_changed", "plan_digest_changed", "independent_review_findings"],
  "parent_refs": ["KOS-WORKSPACE-002", "PD-KOS-WORKSPACE-002-PLAN"],
  "decision": {
    "authority_role": "Product Lead",
    "decision_source": "Human Product Owner DoubleShy0N acting as Product Lead, explicit session confirmation 2026-10-16T20:31:00+08:00, verbatim: 「确认 KW002 W-DOC：phase doc Rev 7（`docs/design/kos-workspace-002-phase-W-DOC.md`）sha256 `ab15659f5bd5abb5a6c8383e12372550cc26bc8530a25277372e0c247e60d5bc`、git blob `2ff86eb9c0837c6237fd89dd6fad7c9d700ae47f`；Decision 与 AUTH 草案 `2026-10-16-2007-KW002-WA-rev7.md` sha256 `c1e741b8af1ebf1b1f469d91f111754ef05d5e6a8cb91a8ab93170b9d0b708c8`（按其 A、B 两节的落库形态，原字节以 `.md.txt` 落库）；W-DOC Rev 4 正式审阅报告 Quality sha256 `1d2dc02d907cd407d8952a3befdfc730f9defe7e95721ead52e60ef75a9a2654`、Architecture sha256 `fadacad20fa24982db62295bca20e491ec716578218b0ddbb44769222628fde8`，其处置 sha256 `796ab395795f9a14cdfb707c0227eed25ae319b6b2b4c562d30699d4bbfe97ac`（2026-10-16 19:13 已确认）；Rev 5 差异核对报告 Quality sha256 `6ea87d0daf586324fcc394d95e0e13fa17f756034bad2cb4c21d122d58b7b552`、Architecture sha256 `a52009249d69efb24c13c9c674bfd0ba2872abf6a4b9bd07ef23b829fcf9caac`；Rev 6 差异核对报告 Quality sha256 `7715259827e104ad61bf5e1f5d0deac5f6c05f038dce4da2298369835158e0e9`、Architecture sha256 `5d129f2f96dcd4d30675ca428e40360d6c7c8ad886eaf7c968732700f8ceb7f8`；Rev 7 差异核对报告 Quality sha256 `fe57853bb0e54c7d6d975214b5bec13346921c23eb31b76577e2ef6d764fa1ca`、Architecture sha256 `e038474e3ba77a2908499c7837ab6bb3260503e6984ed1ab97b1deb1ae51985d`。据此：(1) 接受 PD-KOS-WORKSPACE-002-PHASE-WDOC（WD-1..WD-5）；(2) 签发 AUTH-KOS-WORKSPACE-002-WDOC，到期 2026-12-31，并把 AUTH-KOS-WORKSPACE-002-PLAN 标为 consumed；(3) 由工程师 bot（`7fa7acdf-f85c-45b8-888a-b9fdf8f375c8`）开 S1 PR，并按 WD-3 squash-merge、在合并时删除远端 head 分支（不含 Codex 核对，见 Human 2026-10-16 15:56 裁定）。」",
    "scope": "W-DOC phase doc docs/design/kos-workspace-002-phase-W-DOC.md Rev 7, sha256 ab15659f5bd5abb5a6c8383e12372550cc26bc8530a25277372e0c247e60d5bc, git blob 2ff86eb9c0837c6237fd89dd6fad7c9d700ae47f; rule set carrier_rules w-doc-1 as written in its sections 2-7; KOS-WORKSPACE-001 and every ledger without carrier_rules keep t1-t5",
    "outcome": "accepted: approves the W-DOC phase doc; issues AUTH-KOS-WORKSPACE-002-WDOC and marks AUTH-KOS-WORKSPACE-002-PLAN consumed in the same S1 PR; clause WD-3 authorizes the S1 squash-merge with deletion of its remote head branch at merge under every precondition of WD-3; approves no other merge, no other phase, no ban lifting, no other deletion, no version, tag or Release",
    "expires_at": null
  }
}
```

## Current Status

| Field | Value |
|---|---|
| Status | accepted |
| Material non-claims | 批准 W-DOC phase doc Rev 7，签发 S1 的阶段 AUTH，加上一条 merge 条款 `WD-3`。不批准 W1 及以后的任何阶段；除 `WD-3` 外不授权任何 merge 或删除；两项禁令保持；KOS-WORKSPACE-001 的任何字节都不改 |

---

本记录是 `AUTH-KOS-WORKSPACE-002-WDOC` 的 `decision_source`。plan 的阶段表与 Exit 不变（plan Rev 1）。

## 条款

- **WD-1：** 批准 phase doc（digest 见 envelope `scope`）。
- **WD-2：** 签发 `AUTH-KOS-WORKSPACE-002-WDOC`。`AUTH-KOS-WORKSPACE-002-PLAN` 在同一 S1 PR 内标为 `consumed`，只改 `ops/planning-lifecycle.md:83-86` 允许的字段（`status`、`updated_at`、`consumption_state`、镜像行和一条追加说明）。
- **WD-3（S1 合并授权）：** 见下节。
- **WD-4：** S1 的合并后事实不另开 PR，按 phase doc 第 8 节的 W-DOC closeout 定稿：由 W1 的第一个工作 PR 作为其最早的提交承载，写入 `carrier_history`，并在合并前做区间核对。W1 被拒或停止时，随例外名单第 2 类的记录写入；002 整体收尾时随第 1 类。
- **WD-5：** 两项禁令保持：任何真实路径上的 `kos_cleanup --apply`；真实 lease 或 adapter 操作。KOS-WORKSPACE-001 与 Universe Keyboard 的任何字节都不改。

## S1 合并授权（条款 `WD-3`）

`merge_authorization_ref`：`PD-KOS-WORKSPACE-002-PHASE-WDOC` + `WD-3`。对象：head 为 `kos-workspace-002/wdoc-s1`、base 为 `main` 的唯一 PR（下称本 PR，编号 `N`）。执行者：agent `工程师`（`7fa7acdf-f85c-45b8-888a-b9fdf8f375c8`），按 phase doc 7.2 的硬规则。

**命令变量。** 本节中的 `<N>`（本 PR 号）、`H`、`R`、`B`、`<o>`、`<r>`、`<branch>` 是命令变量，不是落库占位；落库时原样保留，从不替换。`<o>`、`<r>` 分别是 `shchnk1103`、`kos-agent-kit`，`<branch>` 是 `kos-workspace-002/wdoc-s1`；`H`、`R`、`B` 的含义见第 1、3、4 项与 phase doc 7.3。

**依据。** 合并时删除按 phase doc 3.4 的 `w-doc-1` 规则（自举，phase doc 第 2 节）；head 分支不登记为台账行。这不是对 `ops/workspace-resources.md:222` 的例外；`t1-t5` 下的 PR 仍按 :222 执行。

**前置条件。** 任一不满足，就不合并、不删除，交 Human 处理：

1. **head 绑定。** `H` 是合并时的最终 head。PR 打开时记下初始 head；之后每有新提交，`H` 取新值，第 2–6 项对新的 `H` 重做。最终 `H` 写进 PR 描述。
2. **CI 绿。** 对 `H` GET `commits/H/check-runs`（分页）：全部 check runs 都为 `completed`，`conclusion` 都是 `success`、`neutral` 或 `skipped`，并且 `tests (3.10)` 与 `tests (3.12)` 都为 `success`；run id 写进 PR 描述。以 check runs 为准，不用 combined status。
3. **只读核对 `H`。** PR 打开之后、合并之前，由一条 lane 或 Human 对最终 `H` 做一次只读核对，内容是第 5、6 项；结果写进 PR 描述（编辑描述，不提交），之后随 W1 的第一个工作 PR 或 closeout 的 History 落库。核对之后若再有提交，这次核对要重做。
4. **分支与 base。** GET `pulls?head=shchnk1103:kos-workspace-002/wdoc-s1&state=all` 恰好 1 条（本 PR）；GET `pulls?base=kos-workspace-002/wdoc-s1&state=open` 为空集合。合并前 GET `branches/main`，其 `commit.sha` 记为 `B`；`B` 必须等于 PR 的 `base.sha`；在 clone 中 `git fetch origin refs/pull/<N>/head` 之后，`git merge-base --is-ancestor B H` 必须成立。
5. **没有未审内容（机械核对）。**
   - phase doc 落库字节的 sha256 与 git blob 等于 envelope `scope` 所列；
   - Decision 与 AUTH 的落库文件等于 WA 中对应 BEGIN/END 之间的字节，只替换了 3 种占位；
   - WA（以 `.md.txt` 落库）、确认文件、W-DOC Rev 4 处置、两份 W-DOC 正式审阅报告、Rev 5、Rev 6 与 Rev 7 各两份差异核对报告与 W0 PR #51 的 H 核对报告按原字节落库，原字节 sha256 与确认原话、确认文件或 phase doc 7.5 所列一致；
   - 把 phase doc 7.1 的 human-seen 与 reviews 路径（glob 先在 `H` 的树上展开为显式路径）交给 `rg -c --include-zero '^```kos-record' <paths> | sort`：rc 为 0，每个路径恰好 1 行，WA 的 `.md.txt` 为 2，其余都为 0；`find docs -name '*KW002-WA-rev*.md'` 输出为空；确认文件中的原话等于 WA D 节模板，只替换了其中的 sha 占位；
   - `git diff --name-status R H` 只有 `docs/reviews/` 下两份实现审阅报告的 `A`；
   - `git diff --name-status origin/main...H` 的路径集合是 phase doc 7.1 清单（即 AUTH `scope` 所列路径）的子集；`git diff --summary origin/main...H` 中新增文件都是 `create mode 100644`；PR 打开时冻结进描述的 `git diff --name-status origin/main...R` 全文，加上两份实现审阅报告的 `A`，等于 `H` 的 name-status（按 phase doc 7.3 第 4 项更新过的冻结清单为准）；
   - `kos_plan_check --assignment-diff` 按 phase doc 7.3 第 3 项的完整命令对 `B` 与 `H` 运行，输出逐项等于其钉定期望：exit 1；KOS3418 恰好 3 条；恰好 1 条 KOS3302，其 `path` 与 `message` 与 7.3 所列逐字相同；没有其他诊断；plan-only AUTH 的 `rule` 为 `PL section 5 AUTH lifecycle transition (field-level)`（plan-only AUTH 不在 allowlist 中）。另外机械核对（与工具输出合用）：Assignment 中以 `## Resource Ledger` 开头的行恰好 1 行，节文本 sha256 等于 phase doc 7.1 所列；`H` 上 Assignment 的全部 `^## ` 标题没有重复（`uniq -d` 无输出），标题集合恰好等于 `B` 上的集合加上 Resource Ledger 标题一行（phase doc 7.3 的 `comm` 核对）。`tests/fixtures/kos_plan_wdoc_allowlist.json` 的 JSON 语义等于 phase doc 7.3 所列，其 sha256 在 `R` 时写进 PR 描述；
   - Assignment History 与 `carrier_history` 第一项中的事实与 phase doc 7.5 一致。
6. **记录与测试。** phase doc 7.3 的检查对 `H` 全部达到期望，结果原文写在 PR 描述中。
7. **合并命令。** 在 box clone **之外**运行：`gh pr merge <N> --repo shchnk1103/kos-agent-kit --squash --delete-branch --match-head-commit H`。这样只删除远端分支；clone 内同名本地分支保留，列入 W1 盘点。
8. **合并后只读核对（phase doc 3.4 (iv)）。** PR `merged: true`，记下 `merge_commit_sha`；合并提交的 tree 等于 `H` 的 tree；`refs/heads/kos-workspace-002/wdoc-s1` 返回 404；issue events 中有 `head_ref_deleted`；仓库 activity（`repos/<o>/<r>/activity?activity_type=branch_deletion&ref=refs/heads/<branch>`）中该次 branch-deletion 的 `before` 等于 `H`。activity 查不到时按 `ops/workspace-resources.md:218-220` 重试（24 小时内至少间隔 5 分钟重试一次），仍查不到就在 History 与 `carrier_history` 中记为“事后 SHA 不可验证”并交 Human；`before` 不等于 `H` 时立即停止。其余任一不符也停止。停止时不重试删除，不恢复分支；`H` 仍可经 `refs/pull/<N>/head` 读取。恢复分支需要 Human 单独授权。

**Codex（Human 2026-10-16 15:56 +08:00 裁定）。** Human 已关闭 Codex 自动审阅，以节省额度。本条款不含 Codex 前置条件：合并不等待 Codex，不发 `@codex review`；PR 描述写明「未经 Codex 审阅（已关闭）」。Human 在自己账户中重新开启 Codex 不受本条款约束；重新开启之后，PR 上若自动出现 Codex 评论，就记入 PR 描述，但不构成前置条件。把 Codex 核对加回本条款需要后续 revision 或 Decision，届时以 `docs/product-decisions/human-seen/2026-10-15-2305-KW002-W0-Ra-disposition.md:62-67`（M-3 第 3 项）为模板，并补上"PR 打开后没有出现自动审阅"时的处理路径。

## Acceptance

- Decider：Human Product Owner DoubleShy0N acting as Product Lead
- Decided at：`2026-10-16T20:31:00+08:00`
- Source：明示会话确认，逐字记录在 envelope `decision_source`
- 被绑定的 phase doc 字节：见 envelope `scope`
