# Decision: PD-KOS-WORKSPACE-001-R1-HD2 — R1 round 2 review 后的 Human 决定（HD2-1..HD2-8）

```kos-record
{
  "schema_version": {"major": 1, "minor": 0},
  "record_id": "PD-KOS-WORKSPACE-001-R1-HD2",
  "record_type": "decision",
  "title": "KOS-WORKSPACE-001 R1 round 2 Human decisions: verbatim re-confirmation of HD-6/HD-8/HD-10, ratification of PR #14 head branch deletion, record-correction PR",
  "status": "accepted",
  "updated_at": "2026-09-30T10:20:00+08:00",
  "revalidation_triggers": ["scope_changed", "authority_revoked", "independent_review_findings"],
  "parent_refs": ["KOS-WORKSPACE-001", "PD-KOS-WORKSPACE-001-R1-HD"],
  "decision": {
    "authority_role": "Product Lead",
    "decision_source": "Human Product Owner DoubleShy0N acting as Product Lead, explicit session confirmation 2026-09-30T10:14:00+08:00, verbatim: 「我逐字确认：HD-6 以后根 Decision 以我在对话里的明确确认、逐字记录为准；HD-8 签发 plan_only AUTH；HD-10 引入跑 tests/run.sh 的 CI。追认 PR #14 分支删除。按方案 1–7 开记录更正 PR，绿了 squash-merge，合并后不删分支，然后请两位 reviewer 做核对。」",
    "scope": "KOS-WORKSPACE-001 R1 round 2 follow-up only: verbatim re-confirmation of HD-6, HD-8 and HD-10 content; ratification of the PR #14 head branch deletion (2026-09-30T09:35:01+08:00); one record-correction docs-only PR implementing items 1-7 recorded below and its squash-merge on all-green checks without deleting its head branch; verdict mapping for plan Rev 3 R1 Exit and R2 Exit; carried-forward registration; reviewer verification request",
    "outcome": "accepted: HD2-1..HD2-8 as recorded below; authorizes the record-correction PR and its squash-merge on all-green checks with the head branch kept on the remote; does not accept PD-KOS-WORKSPACE-001-APPROACH-2 or PD-KOS-WORKSPACE-001-PLAN-REV3, does not close R1, issues no AUTH, does not authorize R2, any remote branch deletion, version, tag or Release",
    "expires_at": null
  }
}
```

## Current Status

| Field | Value |
|---|---|
| Status | accepted |
| Decision state | HD2-1..HD2-8 decided 2026-09-30 10:14 Asia/Shanghai（阶段状态不在此复述，见 Assignment envelope `current_phase`） |
| Material non-claims | 不接受 `PD-KOS-WORKSPACE-001-APPROACH-2` / `PD-KOS-WORKSPACE-001-PLAN-REV3`；不标记 R1 完成；不签发、不消费、不修改任何 AUTH；不授权 R2、任何远端分支删除、`VERSION`、CHANGELOG、tag、Release 或 adopter 修改；不是 Architecture / Quality 结论 |
| Next | 见 [Assignment](../assignments/KOS-WORKSPACE-001.md) Current Status |

---

Decision 的 `authority_role` 必须与引用它的 Gate close/risk authority 一致。本记录状态为 `accepted`；
它本身不是 Authorization，也不修改 [`PD-KOS-WORKSPACE-001-R1-HD`](KOS-WORKSPACE-001-R1-human-decisions.md)
的内容（该记录只追加了指向本记录的前向指针）。

## Human confirmation（逐字）

- Decider: Human Product Owner DoubleShy0N acting as Product Lead
- Decided at: `2026-09-30 10:14 Asia/Shanghai`（`2026-09-30T10:14:00+08:00`）
- Channel: 与 Executor（Grok Bot）的会话；Executor 逐字转录，未作出也未替代任何决定（HD-6 机制）
- Verbatim:

> 我逐字确认：HD-6 以后根 Decision 以我在对话里的明确确认、逐字记录为准；HD-8 签发 plan_only AUTH；HD-10 引入跑 tests/run.sh 的 CI。追认 PR #14 分支删除。按方案 1–7 开记录更正 PR，绿了 squash-merge，合并后不删分支，然后请两位 reviewer 做核对。

**“方案 1–7”的来源说明（HD2-7 的适用边界）：** “方案 1–7”是 Executor 在会话中向 Human 呈现的更正方案，
Human 看到的是会话文本，其原字节未落库，因此本记录**无法**引用其 digest。下文 HD2-3..HD2-6 各项是
Executor 按该方案的含义逐项转述的内容，不是 Human 原话；与 Human 所见方案不一致之处，以 Human 的
后续逐字更正为准。本记录中直接承载授权或权威内容的部分（HD-6、HD-8、HD-10 的具体内容，PR #14
分支删除的追认，本 PR 合并后不删分支）均出现在上面的逐字引文中。HD2-7 的 digest 要求自本记录之后生效。

## Decisions

| HD2 | 决定 | 来源（review 条件 / finding） | 落点 |
|---|---|---|---|
| HD2-1 | **逐字再确认 HD-6、HD-8、HD-10 的具体内容**（R2-Q-01 指出 2026-09-30 09:10 的“按你的建议定”无法追溯到这三项的具体选项）：HD-6 = 此后本 Assignment 的根 Decision 以 Human 在对话中的明确确认、逐字记录为准；HD-8 = 签发 `plan_only` AUTH（即已签发的 [`AUTH-KOS-WORKSPACE-001-PLAN`](../authorizations/KOS-WORKSPACE-001-plan-only.md)）；HD-10 = 引入运行 `bash tests/run.sh` 的 CI（即已落库的 `.github/workflows/tests.yml`）。本项不改变 `PD-KOS-WORKSPACE-001-R1-HD` 的内容；HD-6 前半（两份 **round 1** 报告满足 required-independent）不在本次引文内，维持原记录；两份 **round 2** 报告是否满足 required-independent 本次未决定 | Quality RC-2 / R2-Q-01 | 本记录 |
| HD2-2 | **追认 PR #14 head 分支删除。** 事实：PR #14 于 2026-09-30 09:34:59 Asia/Shanghai squash-merge 为 `5dba7c3d43fc19016e1bd39eb861d5404fc68da8`；09:35:01 发生 `head_ref_deleted`（actor `shchnk1103`；仓库 `delete_branch_on_merge: false`，由 `gh pr merge --squash --delete-branch` 显式删除）。该删除不在当时生效的 `AUTH-KOS-WORKSPACE-001-PLAN`（exclusions 含 `remote_branch_delete`）与 HD-11（只授权 squash-merge）覆盖范围内。Human 以本决定追认该删除（Architecture RC-1 给出的“追认”选项；不是 M-03 `accept` 处置）。**同时规定：**今后本 Assignment 的每一份 merge 授权必须写明是否同时删除已合并的 head 分支；未写明者，按 AUTH exclusion `remote_branch_delete` 不得删除（不得使用 `--delete-branch`）；“远端分支删除缺少授权”列入 Assignment Stop Conditions | Architecture RC-1 / ARCH-21 | Assignment Stop Conditions、History、RES-5 行 |
| HD2-3 | **授权一个 record-only 更正 docs PR 及其 squash-merge**（方案 1–7；分支 `docs/kos-workspace-001-r1-record-correction`）：全部 check（GitGuardian 与 `tests` workflow）绿后 squash-merge，**合并时及合并后不删除该 head 分支**（不使用 `--delete-branch`），该分支登记为台账 RES-6，保持 `live` 直至另行授权的步骤。内容：(1) 两份 round 2 报告按接收字节落库并更新 review 索引；(2) Assignment History 补记 PR #14 squash commit 与 CI run ID，RES-5 按 reconcile 规则回写并补做确定性字段的 reconcile；(3) 如实记录 PR #14 分支删除与本追认，补 Stop Condition；(4) 本记录；(5) 设计 Rev 1 原字节落库；(6) verdict 映射（HD2-5）；(7) carried-forward 登记（HD2-6）。不改任何被 path + sha256 绑定或冻结的文件字节 | Quality RC-1 / R2-Q-04、R2-Q-05；Architecture RC-2 | 本 PR |
| HD2-4 | **设计 Rev 1 原字节落库**到 [`docs/design/kos-workspace-001-resource-ledger-lease-planning-rev1.md`](../design/kos-workspace-001-resource-ledger-lease-planning-rev1.md)：取自 commit `320cbadffc2721832e110444ced8b8811a053be1`，git blob `59341ba555ce21573b7d2d8b07da8e375326bbc1`，sha256 `0896614956e1ece1f3cc68df92a2e18b8e141e629897a37bced80af72c0d44c2`，24111 bytes（`cmp` 逐字节一致）。满足设计 F-01“绑定与可达性”（被批准的历史字节须落库到稳定路径） | Architecture RC-3 / ARCH-22；R2-Q-07 | 该文件 |
| HD2-5 | **跨 lane verdict 映射**（不改 plan Rev 3 字节，`PD-KOS-WORKSPACE-001-PLAN-REV3` 的绑定保持有效）：判定 plan Rev 3 R1 Exit (1)(3) 与 R2 Exit 时，Quality lane 的 “Bounded Pass with conditions” 等同于 “Pass with conditions”（次序：Pass 高于二者；Fail 不满足）。指向阶段 R1 的**记录类**条件（只要求在 Assignment、review 索引、处置记录或 Decision 记录中补记、更正或原字节落库，不改设计 / plan 被绑定字节的条件），在**提出该条件的 lane** 以 link / diff / hash 核对并书面确认（落库于 `docs/reviews/`）后视为已处置，不需要新的冻结 review（与[处置记录](../reviews/KOS-WORKSPACE-001-R1-disposition.md) §7 “记录类更正只需 link / diff 核对”一致）；设计 / plan / Decision 的 substantive 修订仍需新的冻结 review。本映射在下一次 substantive plan revision 时写入 plan 正文；此前以本记录为准 | Quality RC-3 / R2-Q-02 | 本记录 |
| HD2-6 | **carried-forward 登记与接受时要求：** 承载分支（carrier branch）台账规则与 24h 回写所需 merge 授权的来源（R2-Q-03）、C-R2-1（ARCH-23）、C-R2-2（ARCH-21）以及 C-R2-3..C-R2-5 和其余 round 2 新 finding，逐条登记于[处置记录](../reviews/KOS-WORKSPACE-001-R1-disposition.md)末尾的 “§6 追加”（严重度按报告原文）。Architecture RC-4（ARCH-24）记为**未来接受步骤**的要求：接受 `PD-KOS-WORKSPACE-001-APPROACH-2` / `PD-KOS-WORKSPACE-001-PLAN-REV3` 时 (a) `decision_source` 改写为 Human 明示确认的逐字记录；(b) APPROACH-2 对已 superseded 的 `PD-KOS-WORKSPACE-001-APPROACH` Capability 表的引用按 blob `684914eb57306e9f23a0ab2fa34cb3eef0522d57` 固定，或声明其仅供参考；(c) 在 `parent_refs` 或 extension 中加入被取代者 ID；(d) 接受决定同时写明该接受记录 PR 的 merge 授权以及是否删除其 head 分支。本决定**不**接受这两份 Decision | Quality RC-4 / R2-Q-03；Architecture RC-4、C-R2-1..C-R2-5 | 处置记录 §6 追加 |
| HD2-7 | 此后凡 Human 以“按建议”“按方案”一类措辞确认某段文本，Decision 记录必须引用被确认文本的 digest（SHA-256；被确认文本须落库或存放于可复核位置）；无 digest 者，所确认的具体内容须由 Human 逐字复述 | R2-Q-01 建议 | 本记录 |
| HD2-8 | 本 PR 合并后，请 Architecture 与 Quality 两条 lane 对本次记录更正做 link / diff / hash 核对（各自核对本 lane 提出的 R1 指向条件），核对结果落库于 `docs/reviews/` | HD2-5；处置记录 §7 | 后续核对记录 |

## Hosted CI 与“绿后合并”的性质（R2-Q-10 说明）

仓库为私有仓库，Free 计划下 branch protection 与 rulesets 不可用（API 返回 403）；“全部 check 绿后才
merge”由 Executor 流程保证，而不是平台强制。`actions/checkout@v4` 是可移动的 major tag，不是 commit
SHA pin（HD-10 原文的 “pinned” 措辞不准确）；按 commit SHA 固定 action 与固定 Python 版本登记为
C-R2-5（carried → R2）。

## What this decision does not mean

- 不接受 `PD-KOS-WORKSPACE-001-APPROACH-2` 或 `PD-KOS-WORKSPACE-001-PLAN-REV3`；不标记 R1 完成；
  Assignment lifecycle 保持 `acknowledged`，`authorization_action` 保持 `plan_only`；
- 不签发、不消费、不修改任何 AUTH（`AUTH-KOS-WORKSPACE-001-PLAN` 保持 `active` / `unconsumed`）；
  不批准 R2 phase doc；不授权 R2；
- 不授权任何远端分支删除（含本 PR 的 head 分支）；授权的 merge 仅限本记录更正 PR，且以全部 check 通过为条件；
- 不授权 `VERSION`、CHANGELOG、tag、Release、任何 adopter（含 Universe Keyboard）修改；
- 不决定两份 round 2 报告是否满足 required-independent（Architecture 报告文首披露）。

## “方案 1–7”原文 digest 补记与后续确认（2026-09-30 追加；R2V-Q-01）

> 本节在定稿记录末尾**追加**（上文与 envelope 未改；`3d8b1b8` 上的旧字节是本文件的精确前缀）。

- **原文落库：** Executor 于 2026-09-30 09:52 Asia/Shanghai 前后在会话中呈现给 Human 的“方案 1–7”，按原字节落库于
  [`human-seen/2026-09-30-0952-plan-1-7-as-shown.md`](human-seen/2026-09-30-0952-plan-1-7-as-shown.md)（1478 bytes，git blob
  `3b2a44cd7ca1a54bbcf8089f7e941c940b2510c4`，sha256 `166966b0b87ea3c052a7a8ae13b4483e22c69476e46e7ae6671f38250569a416`）。该 digest
  由 Human 于 2026-09-30 11:00 逐字确认的 R1 收尾方案第 1 条引用（见
  [`PD-KOS-WORKSPACE-001-R1-CLOSEOUT`](KOS-WORKSPACE-001-R1-closeout-decision.md)）。上文“其原字节未落库，因此本记录无法引用其
  digest”描述的是本记录写成时的状态。
- **逐项对照（Executor 对照，供核对）：** 方案第 1 条 → HD2-3(1)；第 2 条 → HD2-3(2)；第 3 条 → HD2-2 的追认部分与 HD2-3(3)；
  第 4 条 → HD2-1；第 5 条 → HD2-4；第 6 条 → HD2-5（结论用词对应关系；记录类条件经链接、diff、哈希核对即视为已处置）；第 7 条 →
  HD2-6（RC-4 登记、C-R2-1、C-R2-2）；末段 → HD2-3（绿后 squash-merge、合并后不删分支）与 HD2-8。**方案原文中没有**：HD2-2
  “同时规定”的 merge 授权须写明分支处理规则与新 Stop Condition；HD2-7；HD2-5 的细节（Pass 高于二者的次序、适用于 R2 Exit、核对记录
  须落库于 `docs/reviews/`）；HD2-6 中的 A-1..A-4 与 C-R2-3..C-R2-5 登记。上文“直接承载授权或权威内容的部分……均出现在上面的逐字
  引文中”一句因此不完全成立（Quality R2V-Q-01）。
- **后续确认：** HD2-5、HD2-2、HD2-7 三条规则已由 Human 于 2026-09-30 11:00 Asia/Shanghai 按 digest 逐字确认（`PD-KOS-WORKSPACE-001-R1-CLOSEOUT`
  CO-3）；A-1..A-5 已在同一决定中履行（CO-2）。自该决定起，上述规则的权威依据为该决定，不再依赖本记录对“方案 1–7”的转述。
