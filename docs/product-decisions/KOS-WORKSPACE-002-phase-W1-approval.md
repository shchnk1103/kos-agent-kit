# Decision: PD-KOS-WORKSPACE-002-PHASE-W1 — KOS-WORKSPACE-002 W1 phase doc Rev 2 批准与 S1 合并授权

```kos-record
{
  "schema_version": {"major": 1, "minor": 0},
  "record_id": "PD-KOS-WORKSPACE-002-PHASE-W1",
  "record_type": "decision",
  "title": "KOS-WORKSPACE-002 phase W1 approval (read-only inventory), with the S1 merge clause W1-3",
  "status": "accepted",
  "updated_at": "2026-10-16T23:11:28+08:00",
  "revalidation_triggers": ["scope_changed", "authority_revoked", "baseline_changed", "phase_doc_digest_changed", "plan_digest_changed", "independent_review_findings"],
  "parent_refs": ["KOS-WORKSPACE-002", "PD-KOS-WORKSPACE-002-PLAN"],
  "decision": {
    "authority_role": "Product Lead",
    "decision_source": "Human Product Owner DoubleShy0N acting as Product Lead, explicit session confirmation 2026-10-16T23:04:00+08:00, verbatim: 「确认 KW002 W1：phase doc Rev 2（`docs/design/kos-workspace-002-phase-W1.md`）sha256 `ff2d9f50070c3e1cd089c29db393a8e6785ed5952aec3cd29936aa64743f6ac2`、git blob `3c1d63fcf7227330697a9b6c4d8a397fbd7f6544`；Decision 与 AUTH 草案 `2026-10-16-2232-KW002-W1-WA-rev2.md` sha256 `e556f9346bfeb66795d806217249de2e4bbd2963a0a9333a3fa8627f3b50ee12`（按其 A、B 两节的落库形态，原字节以 `.md.txt` 落库）；W1 正式审阅报告 Quality sha256 `8607c3393fb886d5e9437be52f0ab23a4aeac6807829a9c7208de268e2b27e45`、Architecture sha256 `c9dc4b355d5381f6c523151b2a0ac730c85281e42f6dc246407171f3a3ed295a`；Rev 2 差异核对报告 Quality sha256 `6bf7acbc68263ea259d2e68d7607754d34c0ee85539aeac1e291ccedffbf8ca2`、Architecture sha256 `391ff4135eb6a2a91c535cbd613c7f1c8f6b6a05de3fa62e68d98597417c491e`；第 10 节开放问题 Q1–Q6 按 2026-10-16 22:19 已确认的 Rev 1 处置落实（Q5 改判，见 phase doc 第 10 节），另澄清：盘点工具的 KOS3418 计数等于其所读各 Assignment 的 proposed 扩展之和，以 R 上实测值为准并记入 History，不因与 ×3 不同而停止。据此：(1) 接受 PD-KOS-WORKSPACE-002-PHASE-W1（W1-1..W1-5）；(2) 签发 AUTH-KOS-WORKSPACE-002-W1，到期 2026-12-31；(3) 由工程师 bot（`7fa7acdf-f85c-45b8-888a-b9fdf8f375c8`）开 S1 PR，第一个提交为 W-DOC closeout，并按 W1-3 squash-merge、在合并时删除远端 head 分支（不含 Codex 核对）。」",
    "scope": "W1 phase doc docs/design/kos-workspace-002-phase-W1.md Rev 2, sha256 ff2d9f50070c3e1cd089c29db393a8e6785ed5952aec3cd29936aa64743f6ac2, git blob 3c1d63fcf7227330697a9b6c4d8a397fbd7f6544; read-only inventory and one ledger row RES-1 as written in its sections 3-7; the W-DOC closeout of its section 2 as the first commit of S1",
    "outcome": "accepted: approves the W1 phase doc; issues AUTH-KOS-WORKSPACE-002-W1; clause W1-3 authorizes the S1 squash-merge with deletion of its remote head branch at merge under every precondition of W1-3; approves no other merge, no other phase, no ban lifting, no deletion of any inventoried resource, no version, tag or Release",
    "expires_at": null
  }
}
```

## Current Status

| Field | Value |
|---|---|
| Status | accepted |
| Material non-claims | 批准 W1 phase doc Rev 2，签发 S1 的阶段 AUTH，并加一条 merge 条款 W1-3。不批准 W2 及以后的阶段；除 W1-3 外不授权任何 merge 或删除；盘点零删除；两项禁令保持 |

## 条款

- **W1-1：** 批准 phase doc（digest 见 envelope `scope`）。
- **W1-2：** 签发 `AUTH-KOS-WORKSPACE-002-W1`。`AUTH-KOS-WORKSPACE-002-WDOC` 按 WD-4 在 S1 第一个提交中标为 `consumed`。
- **W1-3：** S1 合并授权，全文见下节；它自足，不引用 WD-3 的条目。
- **W1-4：** S1 的合并后事实不另开 PR，由 W2 的第一个工作 PR 作为其最早的提交承载（phase doc 第 8 节）；兜底同 WD-4。
- **W1-5：** 两项禁令保持（任何路径上的 `kos_cleanup --apply`；真实 lease 或 adapter）。盘点不删除、不移动任何资源。KOS-WORKSPACE-001 与 Universe Keyboard 的字节不改。

## S1 合并授权（条款 `W1-3`）

`merge_authorization_ref`：`PD-KOS-WORKSPACE-002-PHASE-W1` + `W1-3`。对象：head 为 `kos-workspace-002/w1-s1`、base 为 `main` 的唯一 PR（下称本 PR，编号 `N`）。执行者：agent `工程师`（`7fa7acdf-f85c-45b8-888a-b9fdf8f375c8`），按 phase doc 6.3 的硬规则。

**命令变量与指称。** `<N>`、`H`、`R`、`B`、`<o>`、`<r>` 是命令变量，落库时原样保留；`<o>`、`<r>` 分别是 `shchnk1103`、`kos-agent-kit`。本条款中的分支名都按字面写出。"phase doc"指 W1 phase doc `docs/design/kos-workspace-002-phase-W1.md`；W-DOC phase doc 只以"WD §x"引用。

**依据。** 合并时删除按 WD 3.4 的 `w-doc-1` 规则；head 分支不登记为台账行。

**前置条件。** 任一不满足，就不合并、不删除，交 Human 处理：

1. **head 绑定。** `H` 是合并时的最终 head。PR 打开时记下初始 head；之后每有新提交，`H` 取新值，第 2–6 项对新的 `H` 重做。最终 `H` 写进 PR 描述。
2. **CI 绿。** 对 `H` GET `commits/H/check-runs`（分页）：全部 check runs 都为 `completed`，`conclusion` 都是 `success`、`neutral` 或 `skipped`，并且 `tests (3.10)` 与 `tests (3.12)` 都为 `success`；run id 写进 PR 描述。以 check runs 为准，不用 combined status。
3. **只读核对 `H`。** PR 打开之后、合并之前，由 Quality lane 对最终 `H` 做一次只读核对，内容是第 5、6 项；结果写进 PR 描述（编辑描述，不提交），报告随 W2 的第一个工作 PR 落库。核对之后若再有提交，这次核对要重做。
4. **分支与 base。** GET `pulls?head=shchnk1103:kos-workspace-002/w1-s1&state=all` 恰好 1 条（本 PR）；GET `pulls?base=kos-workspace-002/w1-s1&state=open` 为空集合。合并前 GET `branches/main`，其 `commit.sha` 记为 `B`；`B` 必须等于 PR 的 `base.sha`；在 clone 中 `git fetch origin refs/pull/<N>/head` 之后，`git merge-base --is-ancestor B H` 必须成立。
5. **没有未审内容（机械核对）。**
   - phase doc 落库字节的 sha256 与 git blob 等于 envelope `scope` 所列；
   - Decision 与 AUTH 的落库文件等于 WA 中对应 BEGIN/END 之间的字节，只替换了 3 种占位；
   - WA（以 `.md.txt` 落库）、确认文件、Human 原话附件、W-DOC S1 最终 `H` 核对报告、W1 正式审阅报告与各轮差异核对报告按原字节落库，原字节 sha256 与确认原话、确认文件或 phase doc 第 2 节所列一致；
   - 把 phase doc 6.1 的 human-seen 与 reviews 路径（glob 先在 `H` 的树上展开为显式路径）交给 `rg -c --include-zero '^```kos-record' <paths> | sort`：rc 为 0，每个路径恰好 1 行，WA 的 `.md.txt` 为 2，其余都为 0；`find docs -name '*KW002-W1-WA-rev*.md'` 输出为空；确认文件中的原话等于 WA D 节模板，只替换了其中的占位；
   - `git diff --name-status R H` 只有 `docs/reviews/` 下两份 W1 S1 实现审阅报告的 `A`；
   - `git diff --name-status origin/main...H` 的路径集合是 phase doc 6.1 清单（即 AUTH `scope` 所列路径）的子集；`git diff --summary origin/main...H` 中新增文件都是 `create mode 100644`；PR 打开时冻结进描述的 `git diff --name-status origin/main...R` 全文，加上两份实现审阅报告的 `A`，等于 `H` 的 name-status；
   - `kos_plan_check --assignment-diff` 按 phase doc 6.4 的完整命令对 `B` 与 `H` 运行：exit 0；诊断恰好 KOS3418 ×3，没有其他诊断；`docs/authorizations/KOS-WORKSPACE-002-WDOC.md` 的 `rule` 为 `PL section 5 AUTH lifecycle transition (field-level)`。另外机械核对：Assignment 中以 `## Resource Ledger` 开头的行恰好 1 行，节文本等于 phase doc 第 4 节的模板（只替换 `<created_at>`，634 B），其 sha256 在 `R` 时写进 PR 描述；`H` 上 Assignment 的全部 `^## ` 标题没有重复，标题集合等于 `B` 上的集合；`tests/fixtures/kos_plan_w1_allowlist.json` 的 JSON 语义等于 phase doc 6.4 所列，其 sha256 在 `R` 时写进 PR 描述；
   - Assignment History 与 `carrier_history` 第二项（#52）中的事实与 phase doc 第 2 节的表一致；WD §8 的区间核对结果已写入 History；`carrier_history` 各项 `pr` 唯一（phase doc 6.4）；T3 reconcile 报告已写入 History，且符合 phase doc 6.4 的期望。
6. **记录与测试。** phase doc 6.4 的检查对 `H` 全部达到期望，结果原文写在 PR 描述中。
7. **合并命令。** 在 box clone **之外**运行：`gh pr merge <N> --repo shchnk1103/kos-agent-kit --squash --delete-branch --match-head-commit H`。这样只删除远端分支；clone 内同名本地分支保留，由下一次盘点或 reconcile 报告。
8. **合并后只读核对（WD 3.4 (iv)）。** PR `merged: true`，记下 `merge_commit_sha`；合并提交的 tree 等于 `H` 的 tree；GET `branches/kos-workspace-002%2Fw1-s1` 返回 404；issue events 中有 `head_ref_deleted`；仓库 activity（`repos/<o>/<r>/activity?activity_type=branch_deletion&ref=refs/heads/kos-workspace-002/w1-s1`）中该次 branch-deletion 的 `before` 等于 `H`。activity 查不到时按 `ops/workspace-resources.md:218-220` 重试（24 小时内至少间隔 5 分钟重试一次），仍查不到就在 History 与 `carrier_history` 中记为"事后 SHA 不可验证"并交 Human；`before` 不等于 `H` 时立即停止。其余任一不符也停止。停止时不重试删除，不恢复分支；`H` 仍可经 `refs/pull/<N>/head` 读取。恢复分支需要 Human 单独授权。

**Codex（Human 2026-10-16 15:56 +08:00 裁定）。** 本条款不含 Codex 前置条件：合并不等待 Codex，不发 `@codex review`；PR 描述写明「未经 Codex 审阅（已关闭）」。

## Acceptance

- Decider：Human Product Owner DoubleShy0N acting as Product Lead
- Decided at：`2026-10-16T23:04:00+08:00`
- Source：明示会话确认，逐字记录在 envelope `decision_source`
- 被绑定的 phase doc 字节：见 envelope `scope`
