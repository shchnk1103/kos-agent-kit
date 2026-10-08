# KOS-WORKSPACE-001 R2 S10（R2 收尾记录 PR）执行草案 Rev 2（供 Human 逐字确认）

**Rev 2 说明：** 本文件取代 `2026-10-08-1418-S10-execution-draft.md`（sha256 `85b57d63c2bb5a9fb4fad4bdc3fc4f15ea6ebeba8dd45bd689f7d3bc9056b972`，未经确认，不落库）。只做 [RBD] 第 5 节列出的 9 处修订，以〔R-1〕..〔R-9〕标注；另把对 1418 版 CL-FIX 草案的引用改为 [CLD2]，并按 [RBD] 第 4 节第 8 项改了 Q-3 的默认（见第 8 节）。其余内容与 1418 版相同。文件名中的 1455 是起草写入开始的时刻（+08:00）。

**基线：** `main` = `303e4399e628e7bef7131211effa220703cf3269`（F-6 / REC-2 PR #31 的 squash，2026-10-08 10:27:50 +08:00 合并；单 parent `fe6cb9a8fcb2cb9233b65d58a0a58a3544e142c4`；tree `c6a2682e…` 与 #31 最终 head `cd57f149666ecc48017fb884b936cd8d06678b5f` 相同；main push run `37717990783` success）。2026-10-08 14:55 +08:00 以 `git ls-remote` 只读核对：远端分支只有 `main`、RES-21（`kos-workspace-001/r2-fix-2-carried-batch` @ `76bac97…`）、RES-22（`kos-workspace-001/r2-rec-2-fix2-t3` @ `cd57f14…`）。

**缩写：** P = `docs/design/kos-workspace-001-phase-R2.md`（sha256 `7e46d441…5b55`，R2 内不改）；AS = `docs/assignments/KOS-WORKSPACE-001.md`（行号以 `303e439` 为准）；EV = `docs/evidence/KOS-WORKSPACE-001-R2-implementation.md`；PD-R2 = `docs/product-decisions/KOS-WORKSPACE-001-phase-R2-approval.md`；R2A = `AUTH-KOS-WORKSPACE-001-R2`；BDA = `AUTH-KOS-WORKSPACE-001-R2-BRANCH-DELETE`；AL = `tests/fixtures/kos_plan_r2_allowlist.json`；DS = `docs/reviews/KOS-WORKSPACE-001-R1-disposition.md`；IDX = `docs/reviews/KOS-WORKSPACE-001-R1-review-index.md`；CL = `CHANGELOG.md`；WR / PL = `ops/workspace-resources.md` / `ops/planning-lifecycle.md`；[S9D] = S9 findings 处置 `2026-10-04-1250-S9-findings-disposition.md`（sha256 `245b170affb2e3a38ca70888091f4b7935eb56242341de08aa3b58d77cb148f5`，Human 2026-10-04 13:30 +08:00 确认；已在 `main`）；[F2D] = FIX-2 findings 处置 `2026-10-04-1705-FIX2-findings-disposition.md`（sha256 `4c1c51116c13d1d63bfae0df307e711430bc2a8b9b44320ea43f37ad84f9a316`，40799 字节，Human 2026-10-08 10:21 +08:00 确认；G-4 末句已按 [RBD] G-2 (2) 修改；目前只在 box）；[RBD] = R-b findings 处置 `2026-10-08-1450-Rb-findings-disposition.md`（sha256 `6b22bfbab27997691adf0ec9ca0806efba4fd6cd74069988d92246596bd25af1`，40288 字节，Human 2026-10-08 14:54 +08:00 确认，G-1..G-7 全部按默认；288 个 ID，open 0）；[CLD2] = 同时呈交的 `2026-10-08-1455-CL-FIX-decision-auth-draft-rev2.md`；[ARD] = 同时呈交的 archive Decision 草案 `2026-10-08-1455-ledger-archive-decision-draft.md`；[T5] = `2026-10-02-2205-T5-S5-reconcile-overdue.md`。[F2D] 中的 AS:10 / AS:529 / AS:531 是 `fe6cb9a` 上的行号，在 `303e439` 上依次为 AS:10 / AS:544 / AS:546。

**确认方式：** 回复中逐字写出“确认 S10 执行草案 Rev 2 `2026-10-08-1455-S10-execution-draft-rev2.md`，sha256 `<本文件完整 sha256>`，Q-3..Q-8 全部按默认”；若某项不按默认，逐项写明。确认时间以聊天时间戳为准，记为 +08:00。**确认之前，本文件不签发、不消费任何 AUTH，也不授权任何操作；确认本身也不签发 AUTH。** 确认后，在 E-4 满足时，即为你指示按第 4 节第 1–4 步开始 S10（开分支、推送、开 PR）；删除分支与 merge 另需你对 R2 收尾的确认（第 5 节）。本文件不改变 [S9D]、[F2D]、[RBD]、PD-R2 的任何条款。

---

## 0. S10 Entry

依据：P:146 S10 行 Entry“S9 已合并；R-b 结论 ≥ Pass with conditions 且条件已处置”；[S9D] 第 5 节（:157）加“CL-FIX Decision + AUTH 已确认”；[F2D] 第 5 节（:269–274）；[RBD] 第 5 节。

| # | 条件 | 依据 | 状态 |
|---|---|---|---|
| E-1 | S9 与 FIX-2 已合并 | [F2D]:270 | 满足（S9 `19f61e2`；FIX-2 `fe6cb9a`） |
| E-2 | FIX-2 的 finding 已处置 | [F2D]:271 | 满足（Human 2026-10-08 10:21 确认；270 个 ID，open 0；AS:2679 条目） |
| E-3 | R-b 结论 ≥ Pass with conditions，条件已按 M-03 处置 | P:146、P:451（X4）、[F2D]:272 | **满足**〔R-1〕：R-b 已于 2026-10-08 14:20 指派（冻结 `303e439`，相对 `d68d1d6` 的完整 diff），两份 Pass with conditions（Architecture sha256 `425e036a22e296f52932a81e5d0f6cddfa2d6143011b9f2e57f96902d0db2be8`，Quality sha256 `5d7670d638dc55abc08eb4924aff9b30aaecf3e00b78b35e446434fd5a0ca8a3`）；条件处置 = [RBD]（`2026-10-08-1450-Rb-findings-disposition.md`，sha256 `6b22bfbab27997691adf0ec9ca0806efba4fd6cd74069988d92246596bd25af1`，Human 2026-10-08 14:54 确认），18 个 ID，open 0 |
| E-4 | CL-FIX Decision + AUTH 已确认 | [S9D] G-1（:46）、[F2D]:273、[RBD] 第 5 节 | **未满足**：须 [CLD2] 经你逐字确认 |
| E-5 | 有 F-6 时 F-6 已合并 | [F2D]:274 | 满足（PR #31，`303e439`） |

本文件与 [CLD2] 都确认之前不开 S10 分支。[ARD] 的确认**不是** S10 开始或 merge 的前提（[RBD] G-2 (4)）。

## 1. 分支与台账登记

- **分支名：** `kos-workspace-001/r2-s10-closeout`（P:116；[S9D]:70），起点 `origin/main` `303e439`。
- **登记：** **RES-23**，`kind: branch`、`release_trigger: pr_merge`、`retention: ephemeral`、`owner` / `owner_lane` `KOS-WORKSPACE-001/executor`、`baseline` `303e439…`，在第一个推送提交中登记（P:268 T0，`created_at_source: executor_clock`）。
- **预先披露（[S9D] G-2，:60–61）：** 第一个推送提交中 RES-23 没有 `pr_ref`，`--consistency` 将报 KOS3102（`$.rows[RES-23].pr_ref`），exit 1；PR 创建后的下一个提交一次写入 `pr_ref`（`number` = S10 PR 编号，`head_sha` / `merge_commit` = `null`，`merge_authorization_ref` 见 Q-6），并把 `created_at` 一次更正为平台时刻（activity `branch_creation`，`platform_event`）；此后两者都不再改；任何删除与 merge 之前 `--consistency` 须 exit 0。
- **有界类别预算（BDA `max_rows` 15；[S9D] G-3、[F2D]:293–302）：** 第一个提交的 History 中更新预算表：

  | 名额 | 用途 | 状态 |
  |---|---|---|
  | 1–12 | RES-9..20 | 已用 |
  | 13 | RES-21 FIX-2 | 已用 |
  | 14 | S10 分支（RES-23） | **本 PR 使用** |
  | 15 | F-6（RES-22） | 已用 |

  〔R-2〕RES-23 是该类别第 15 个登记的行，占第 14 个名额（F-6 先登记为 RES-22，占第 15 个名额；[RBD] G-2 事实）。登记后 15 / 15（全部行，不论 state；[S9D]:68）。此后 R2 内不得再在该前缀下开任何分支，不得登记第 16 行（[S9D]:81）。
- **T4：** RES-23 不在 BDA 的删除覆盖内（BDA:61、P:279、P:515），S10 合并时保留为如实的 `live`（[RBD] G-2 (1)；见第 6 节）。

## 2. 文件范围

**允许（全部只追加或新增，另加 W）：**

1. P:146 S10 行文件列：`docs/reviews/`、`docs/authorizations/`、`docs/assignments/KOS-WORKSPACE-001.md`；AL `steps.S10`（AL:299 起）`paths` 为 `docs/reviews/`、`docs/authorizations/`，`envelope_fields` 为 `authorization_action`、`authorization_refs`、`current_phase`，`lifecycle` 为空（S10 不改 lifecycle）。
2. W（P:119–123）：AS 的 envelope `extensions["kos.resource-ledger"]` 与 `updated_at`、`## Resource Ledger` 派生表、`## Current Status` 镜像行、`## History` 追加；EV 只追加 S10 小节。
3. PD-R2 SUPP-1 第 6 项：`docs/reviews/` 下原字节落库的报告、IDX 与 DS 只追加、`docs/product-decisions/human-seen/` 下原字节落库的 Human 已见原文。
4. **只经 [CLD2] 确认后：** CL 的 `## Unreleased` 条目（CL:6–33）；新记录 `docs/product-decisions/KOS-WORKSPACE-001-R2-CL-FIX.md`、`docs/authorizations/KOS-WORKSPACE-001-R2-CL-FIX.md`、`docs/product-decisions/KOS-WORKSPACE-001-R2-RB-ACCEPT.md`（[RBD] G-6）。授权只来自 CL-FIX AUTH。

**不改：** `docs/design/`（含 P）、`docs/project-adaptation.md`、`README.md`、`ops/`、`scripts/`、`schemas/`、`templates/`、`tests/`（含 AL）、`.github/`、`core/`、`VERSION`；AS 的 `lifecycle`、`extensions["kos.planning"]`（Q-4）、`## Stage dependencies`（Q-3）；已落库的报告与 Human 原文的字节；RES-1..20 的任何字段。不 tag、不 Release。出现范围外的路径或位置即停止（P:124）；改动 `scripts/`、`tests/`、`ops/`、`schemas/`、`templates/` 或 P 须重新做冻结 review（[RBD] 第 4 节第 8 项）。

## 3. S10 承载的内容

### 3.1 原字节落库（`cmp` 与 sha256 核对；SUPP-1 第 6 项；[RBD] G-5）〔R-3〕

| # | 源（box） | 目标 | 字节 / sha256 |
|---|---|---|---|
| 1 | `/workspace/kos-ws-001-review/R2-FIX-2-verification-architecture.md` | `docs/reviews/KOS-WORKSPACE-001-R2-FIX-2-verification-architecture.md` | 44861 / `aa7a273462cbcdaac96c408e95572832b267089eadbddc840e2de9245f324f7f` |
| 2 | `/workspace/kos-ws-001-review/R2-FIX-2-verification-quality.md` | `docs/reviews/KOS-WORKSPACE-001-R2-FIX-2-verification-quality.md` | 42771 / `669eb97596c04d01e96f721190474fa3cc285bba1a2897619f1e28e4084c3f90` |
| 3 | `/workspace/kw001/human-seen/2026-10-04-1705-FIX2-findings-disposition.md` | `docs/product-decisions/human-seen/2026-10-04-1705-FIX2-findings-disposition.md` | 40799 / `4c1c51116c13d1d63bfae0df307e711430bc2a8b9b44320ea43f37ad84f9a316` |
| 4 | `/workspace/kos-ws-001-review/R2-Rb-verification-architecture.md` | `docs/reviews/KOS-WORKSPACE-001-R2-Rb-verification-architecture.md` | 31051 / `425e036a22e296f52932a81e5d0f6cddfa2d6143011b9f2e57f96902d0db2be8` |
| 5 | `/workspace/kos-ws-001-review/R2-Rb-verification-quality.md` | `docs/reviews/KOS-WORKSPACE-001-R2-Rb-verification-quality.md` | 36117 / `5d7670d638dc55abc08eb4924aff9b30aaecf3e00b78b35e446434fd5a0ca8a3` |
| 6 | `/workspace/kw001/human-seen/2026-10-08-1450-Rb-findings-disposition.md` | `docs/product-decisions/human-seen/2026-10-08-1450-Rb-findings-disposition.md` | 40288 / `6b22bfbab27997691adf0ec9ca0806efba4fd6cd74069988d92246596bd25af1` |
| 7 | 本文件（确认后） | `docs/product-decisions/human-seen/2026-10-08-1455-S10-execution-draft-rev2.md` | 确认时计算 |
| 8 | [CLD2]（确认后） | `docs/product-decisions/human-seen/2026-10-08-1455-CL-FIX-decision-auth-draft-rev2.md` | 确认时计算 |
| 9 | `/workspace/kw001/human-seen/2026-10-02-2205-T5-S5-reconcile-overdue.md` | `docs/product-decisions/human-seen/2026-10-02-2205-T5-S5-reconcile-overdue.md` | 3869 / `aa48030ddab652a32d08c60b26d3c6a00a3af29106c42ffa7db66ce5c397d366` |
| 10 | [ARD]（仅当在 S10 合并前已确认） | `docs/product-decisions/human-seen/2026-10-08-1455-ledger-archive-decision-draft.md` | 确认时计算 |

2026-10-08 14:55 +08:00 复算：第 1–6、9 项的 sha256 与上表一致。**不落库：** 1418 版两份草案（S10 `85b57d63c2bb5a9fb4fad4bdc3fc4f15ea6ebeba8dd45bd689f7d3bc9056b972`、CL-FIX `f8ee2db74f53f41ef5bb4f22de458a5c5a704468040e12812983890a99b09f8e`），History 只记“由 Rev 2 取代，未经确认”及其 sha256。

### 3.2 DS 与 IDX（只追加）

- DS“**§6 追加 16**”：FIX-2 的 15 个 ID（R2F2-01..07、FIX2-Q-01..08），按 [F2D] 第 3 节（DS 当前最后一节为“§6 追加 15”，DS:1001）。
- DS“**§6 追加 17**”〔R-4〕：R-b 的 18 个 ID（R2Rb-01..10、Rb-Q-01..07、RB-ORC-01），按 [RBD] 第 3 节；计数 270 + 18 = **288**，open 0。
- IDX：第 3.1 节第 1、2、4、5 项各一条。

### 3.3 History（只追加；AS 的 `## History` 在 AS:778–2699，`## Related records` 之前）

1. **F-6 / PR #31 的合并事实（保存 GET 原文，时间换算为 +08:00）：**
   - Human 2026-10-08 10:27 +08:00 原话（逐字）：“同意按 PD-KOS-WORKSPACE-001-PHASE-R2#M-REC squash-merge F-6 PR #31（--match-head-commit cd57f149666ecc48017fb884b936cd8d06678b5f，不带 --delete-branch，保留 RES-21/RES-22 由 S10 删除），合并后停在 S10 之前。”
   - 合并前核对 10:27:41（head = `cd57f14…`，run `37717804563` success，`MERGEABLE` / `CLEAN`，`main` = `fe6cb9a`，无 `GIT_*`）；merge 10:27:47–10:27:51 exit 0（box `/workspace/kw001/f6-work/merge.log`）；squash `303e439…`，单 parent `fe6cb9a`，tree 与 `cd57f14` 相同，`merged_at` 2026-10-08 10:27:50 +08:00（原值 02:27:50Z），merged_by `shchnk1103`；main push run `37717990783`（tests (3.10) `113118833937`、tests (3.12) `113118834093`，success）；合并后 RES-21 / RES-22 branches GET 仍在。
   - #31 最终 head 的 check：GitGuardian `113118228263`、run `37717804563`（3.10 `113118236185`、3.12 `113118236435`），success。
2. **T3 reconcile：**
   - run3（2026-10-08 10:22）已随 #31 记入 `main`（AS:2679 条目）。S10 只引用。
   - **run4**（F-6 合并后的 T3）：`main` `303e439`，`dirty=0`，2026-10-08 10:29:25–10:29:40，`--reconcile` exit 0，RES-1..22 共 22 行 `drift: none`（RES-1、RES-21、RES-22 `present` / `live`；RES-2..20 `absent` / `released`），无 `unregistered`；`--consistency` exit 0。原文 box `/workspace/kw001/f6-work/`：`reconcile-run4-main.json` `66a37c5548c80681ffa3368e7e1051663e39a5e7687e3216586163f6f2868c5e`、`consistency-run4-main.json` `720b988f73d0c3f6e3ce6ea687555630166ad9cc9465e37cb29822f336fc5be7`、`t3-run4.log` `3892b715569442a6d04c7304bb3f3f96c6aa1a4a7479a36c09d8ac0a6ec78b47`（列表 `sha256-run4.txt`）。T3 期限 2026-10-09 10:27:50，按 D-1b (i)（P:610）满足，报告随 S10 落库。
3. **F-6 未带上的 W 内项（[RBD] G-4；每项标注来源 ID）**〔R-5〕：
   - **偏差说明（D-13 (a) 流程偏差，R2Rb-03 / Rb-Q-02，不另立 ID）：** [F2D] 第 2 节写“有 F-6 时由 F-6 执行 W 内的部分”；F-6 的 c3（`cd57f14`，10:25）只记了 10:21 的确认、open 计数与 T5 判定，AS:2683 写“不在本提交内”，未说明这偏离了落点。10:27 合并时 §3.1 条件成立（open 0），merge 有效；偏离的只是记录落点，本应由 F-6 带，推迟到 S10 c1。
   - **[F2D] 第 2 节直接处置：** FIX2-Q-01 更正；FIX2-Q-03 / R2F2-05 (3) 定性；R2F2-05 流程规则；R2F2-06 (1) 依据与 (6) 编号；FIX2-Q-05 / R2F2-06 指针（覆盖 QR 1.6 表中 11 处）。
   - **逐字写入：** [F2D] G-6 明示（:171）：“两项禁令在 R2 内都不解除。`kos_cleanup --apply` 的条件 3 要求 R2F1-01、R2F1-02 resolved，R2 内没有修复步骤；真实 lease / adapter 禁令按 P:79 与 [S6D] G-2 在 R2 内不解除，R2F1-03 也只部分完成，R2S6-01 未满足。R2F1-01 / 02 / 03 承接 R5 或后续 Decision，该 Decision 须逐个点名允许修改的既有测试。本处置不签发任何解除禁令的 AUTH。” [F2D] G-3 补偿控制（:113）：“`--fast-path` 的 `docs_only` 只作辅助。§7.4 人工核对对每个 docs-only 路径执行 `rg -n '^```kos-record'`，有任何命中即按 authority-bearing 处理并停止。” [F2D] G-4 停止线（:143）：“任何 R2 PR 的最终 head 若会超过 **61440 字节（60 KiB）**，推送前停下请你决定。”
   - **R2F2-02 更正（G-5）：** `fe6cb9a` 提交信息第 86 行带 `Co-authored-by: t <t@x>`；[F2D] 所称 AS:2525（`fe6cb9a` 行号，`303e439` 上为 AS:2541）的说法不实；不改写 `main`。
   - **R5 清单（写全）：** 存活变异 P3（反向迁移）；P7 / A1（`active → revoked`）；K5 / A2（KLC:933）；K3 / A3（KLC:753）；W2 / A4（KW:1825，与 `kos_validate.py`:470 的对拍分歧）；W3 / A5（KW:1848 边界）。QK14 定性为 CLI 不可达的防御检查；L3 / P2 / P5 属冗余代码。R2F2-01 修复时畸形 JSON 与未闭合 fence 也改报 `record_unreadable`（R2Rb-08）。
4. **Human 原话与 sha256：** 你 2026-10-08 14:54 +08:00 对 [RBD] 的确认（逐字）：“确认 R-b findings 处置 2026-10-08-1450-Rb-findings-disposition.md，sha256 6b22bfbab27997691adf0ec9ca0806efba4fd6cd74069988d92246596bd25af1，全部按默认（G-1..G-7），本步不删除任何分支，RES-21/RES-22 保留由 S10 删除”；本文件、[CLD2]（及 [ARD]，若已确认）的确认原话与 sha256；1418 版两份草案“由 Rev 2 取代，未经确认”。
5. **open 计数（P:504–506，§7.4 第 9 项）：** 288 个 ID，open 0，清单写入 History。
6. **环境清单（[F2D] 第 4 节第 6 项；[RBD] G-4）**〔R-5〕：自 **2026-10-04 16:13:06** 起，到 S10 merge 为止，不截断；root 与 box 用户分列；apt / dpkg 日志 mtime 单列。单列 16:13:06 → 2026-10-08 10:27:50 子窗口（#31 合并前未做清单；该偏差已由 R2Rb-03 / Rb-Q-02 覆盖，不另立 ID）。单列平台 apt 事件：`/var/log/apt/history.log` 记 2026-10-06 00:22:11–00:25:27（UTC），即 **+08:00 08:22:11–08:25:27**，一次 `apt-get install`（含 python3、git、gh 等基础包及 chrome、libreoffice）；目录 mtime 10-06 08:22 / 08:25 +08:00；来源为平台，不推断为执行线所为。
7. **各 PR squash commit 与 run ID 汇总**（P:146；X7）：S0a..S9、REC-1、FIX-1、FIX-2、REC-2 逐行，取自已落库的 History，缺漏处以平台 GET 补。
8. **X1–X7 逐项证据指针**（P:446–457），见第 3.9 节。
9. **G-1 裁定原文（逐字）**〔R-5〕：“X6 的 `--timeliness` 以 R2 全部真实事件运行，不删除、不改写、不省略任何事件。若结果为 exit 1，且唯一的阻止项是 KOS3106 `reconcile_overdue`（PR #23 / T5-REC-1：期限 2026-10-02 15:39:30 +08:00，执行 2026-10-02 22:04:45 +08:00；已按 T5 登记、处置并 resolved），则 X6 视为满足。出现任何其他阻止项时，X6 不满足，S10 停止并报你。任何记录不得声称 `--timeliness` exit 0。”
10. **G-2 (1)–(3)：** RES-23 = S10 分支，按 T4 保留为 `live`，待下一阶段授权删除；61440 停止线延续至 archive 生效；修改后的 [F2D] G-4 末句（逐字）：“archive 生效之前，R2 之后的 phase 至多再登记 **2** 个台账行。用途依次为：(a) 实现 archive 的代码步骤分支，它同时充当 S10 之后的第一次记录事件，负责落库 S10 合并后的事实与 T3 报告，并按该阶段的分支删除 AUTH 删除 RES-23；(b) 为同一目的保留的 1 个后备名额。每一行都须事先有该阶段的 Decision + AUTH，以及带新有界类别（新前缀，例如 `kos-workspace-001/r5-`）的分支删除 AUTH；R2 的 BDA 不覆盖。每次推送都运行 `--size`，任何提交的 envelope 若会超过 61440 字节，推送前停止并报你。新写回一律从简。archive 生效后此限制解除。” [ARD] 已起草并呈交（G-2 (4)）。
11. **G-3 说明（逐字）：** “PR2-2 授权 `README.md` 一行索引在 S9 落地。其后经你确认的 [S8D] 第 4 节第 6 项增加了‘另行逐字明示 D-7 确认’的前提，较晚、较严，执行线按它执行。[S8D] 与先前记录未引用 PR2-2，属起草疏漏。S9 合并时该一行未使用，PR2-2 的这项授权（绑定 S9）随 S9 合并失效。README 一行索引与 `docs/project-adaptation.md` 的最小澄清（X-2 否）均延后，承接 R2 之后另立的 Decision；该 Decision 须引用 PR2-2 与本条。”
12. **RB-ORC-01：** R-b 指派消息把 [F2D] G-2 第 1 项转述为 CL 更正“在 S10 落地（提出方 lane 以 diff 核对）”，容易读成已落地；[F2D]:93 原文也未标明将来时；两份报告均未据此得出错误结论。今后指派消息逐字引用已确认文本中的核对清单，并标明各项“已执行 / 尚未执行”。
13. **指针：** R2Rb-10（AR 撤回其 FIX-2 报告 §14 条件 6 中比 D-1b (i) 更严的措辞；今后以 P:610 为准）；Rb-Q-06（QR 对“main 不受影响”与“root 7 / box 340”的更正，随 R-b 报告落库）；R2Rb-06（过时措辞与死代码清单承接 R5）。

### 3.4 台账与新记录（W；写回从简）

- **RES-22 `pr_ref` 补齐：** `{number: 31, head_sha: cd57f149666ecc48017fb884b936cd8d06678b5f, merge_commit: 303e4399e628e7bef7131211effa220703cf3269, merge_authorization_ref: PD-KOS-WORKSPACE-001-PHASE-R2#M-REC}`，来源只用平台 GET 原文。必须在删除 RES-22 之前完成（KW:1687 要求四个键都非 `null`）。
- **RES-23 登记**（第 1 节）；**RES-21 / RES-22 写回**（第 3.8 节）；派生表同步。
- **RB-ACCEPT 记录**〔R-8〕（[RBD] G-6）：`docs/product-decisions/KOS-WORKSPACE-001-R2-RB-ACCEPT.md`（`PD-KOS-WORKSPACE-001-R2-RB-ACCEPT`，`accepted`），经 [CLD2] scope 第 2 项写入，envelope 草案见 [CLD2] 第 4.1 节。

### 3.5 `current_phase` 与派生视图

- envelope `current_phase`（AS:10）〔R-6〕，建议形态：“R2 closed out: FIX-2 merged (PR #30, fe6cb9a; AUTH-KOS-WORKSPACE-001-R2-FIX-2 consumed); REC-2 record-only merged (PR #31, 303e439); R-b Pass with conditions, 288 IDs, open 0; X6 per Human ruling (T5-REC-1); PD-KOS-WORKSPACE-001-R2-CL-FIX and PD-KOS-WORKSPACE-001-R2-RB-ACCEPT accepted; S10 closeout record PR merged on the Human closeout confirmation; AUTH-KOS-WORKSPACE-001-R2, AUTH-KOS-WORKSPACE-001-R2-BRANCH-DELETE and AUTH-KOS-WORKSPACE-001-R2-CL-FIX consumed; RES-23 live (T4), pending next-phase authorization and the ledger archive Decision; R5 not started”。S10 PR 编号与 squash 只能由下一次记录事件补写。
- `## Current Status`：Current Phase（AS:544）、Material non-claims（AS:545）、Next handoff（AS:546）、Residuals（AS:547）同步；Residuals 写明 RES-23 `live` 与 D-7 延后。
- `## Stage dependencies` R2 行（AS:752）：见 **Q-3**（默认不改）。
- `authorization_action` / `authorization_refs`：见 **Q-5**。

### 3.6 AUTH 生命周期（只改 PL 第五节允许的字段；PL:83–90）

| AUTH | 标 `consumed` 的时点 | 依据 |
|---|---|---|
| `AUTH-KOS-WORKSPACE-001-R2-FIX-2` | S10 第一个提交 | AUTH-FIX-2“消费”段；[F2D]:65、:261、:280。其 `expires_at` 为 2026-10-17T23:59:59+08:00 |
| R2A | S10 写回提交 | P:456 X7；[F2D]:280 |
| BDA | 删除最后一个覆盖行（RES-22）的写回提交 | BDA:63；P:580–581；[S9D]:88 |
| `AUTH-KOS-WORKSPACE-001-R2-CL-FIX` | 见 **Q-8**（默认：S10 写回提交） | [CLD2] 第 8 节 |

`--assignment-diff` 对 AUTH 文件做字段级核对（WR:317）；人工 diff 仍为权威。

### 3.7 CL-FIX 与 RB-ACCEPT（只在 [CLD2] 确认后执行）

内容以 [CLD2] 为准：CL 的 4 处修改（第 2.3 节已知限制指针含 WR 第七节与 PL 第十一节，[RBD] G-7）、两份 CL-FIX 记录与 RB-ACCEPT 记录。依据：[S9D] G-1（:39–48）、[F2D] G-7（:181–185）、[RBD] G-6 / G-7。CL-FIX 在 S10 的 PR 范围之内（同一分支、同一 PR、不占新名额），但不在 P:146 / R2A 授予 S10 的文件范围之内；修改权只来自 CL-FIX AUTH。不确认 [CLD2] 时，S10 不得触碰 CL，S10 Entry 不成立。

### 3.8 RES-21 / RES-22 的删除与写回（T1 / T2；[F2D] 第 6 节、G-1）

- **时点：** 只在 (a) 你对 R2 收尾的确认（第 5 节）之后、(b) S10 当前 head 全部 check success、(c) `--consistency` exit 0、(d) open 0、(e) 两条 lane 的记录类核对已记入 History 之后。
- **授权：** BDA（`merge_authorizations` 含 `#M-S1..S9`（RES-21）与 `#M-REC`（RES-22））与你的 S10 收尾确认；本文件不增加授权。
- **次序与命令（不带 force；不用 REST 删除；不带 `--delete-branch`）：**
  1. RES-21：§7.4 第 8 项人工核对谓词 1–6（`git remote get-url`；`gh api` repo、branches、`rules/branches/<b>`、pulls/30；`git ls-remote`），类别计数 15 ≤ 15；`--branch-delete-check --accept-proposed` 只作辅助；`git push origin --delete refs/heads/kos-workspace-001/r2-fix-2-carried-batch`；删除后 branches GET **404**；activity `branch_deletion` 的 `before` = **`76bac97dbc64c2a4abd59d2e7a701901a047dfc7`**。
  2. RES-22：同上，pulls/31；`git push origin --delete refs/heads/kos-workspace-001/r2-rec-2-fix2-t3`；404；`before` = **`cd57f149666ecc48017fb884b936cd8d06678b5f`**。
  3. 写回提交：两行 `released`（`method: receipt`，`summary` 一句话 + 指向 History receipt 条目）；BDA、R2A、（Q-8）CL-FIX `consumed`；phase exit reconcile；`--timeliness`；`--size`；环境清单；receipt。
  4. 再次全绿后立即 merge（第 5 节）。
- **T2：** 删除后 24 小时内写回须进入 `main`；R2 已无 record-only 名额，S10 若不能及时合并只能按 T5 处理（P:281）。因此删除放在 merge 可以立即进行的时候。

### 3.9 检查与证据（每个推送提交与最终 head）

- **测试 ×3：** 最终 head 上 Python 3.10 / 3.12 / 3.13 各 `bash tests/run.sh`（期望各 `Ran 362 tests` OK），日志照抄 head 与 `dirty=0` 表头；`-B`、`PYTHONDONTWRITEBYTECODE=1`、TMPDIR 在 tmpfs；辅助运行全部保留。
- **`--consistency`：** 第一个提交 exit 1（仅 KOS3102 RES-23，预先披露）；之后每个提交 exit 0。
- **`--registration --default-branch origin/main --branch kos-workspace-001/r2-s10-closeout`：** `registered_in_first_commit: true`，`branch_rewrites` 只有一次 `t0_correction`；已知 RES-2 KOS3116 照旧。
- **`--assignment-diff --step S10 --supplement SUPP-1`（辅助；人工核对为权威，D-14 (a)）：** 预计 exit 1，原因只会是 `CHANGELOG.md`、`docs/product-decisions/KOS-WORKSPACE-001-R2-CL-FIX.md`、`docs/product-decisions/KOS-WORKSPACE-001-R2-RB-ACCEPT.md` 不在 AL 的 S10 行（来自 CL-FIX AUTH）。任何其他诊断即停止。见 **Q-7**。
- **`--size`（[F2D] G-4；[RBD] G-2 (3)）：** `303e439` 上 envelope 53005 字节（预算 49152，KOS3103 已知）。1418 版在 tmpfs 上模拟 S10 最终 envelope 为 56112 字节；Rev 2 的 `current_phase` 建议文字较 1418 版长 221 字节，估计约 56.3 KB，以实测为准。每个推送提交与最终 head 都运行，History 记前后字节数；任何提交若会超过 61440 字节，推送前停下报你。
- **phase exit reconcile（P:146；X6）：** 删除与写回之后、merge 之前，于 S10 head 上运行，覆盖 RES-1..23，显式 `--default-branch origin/main`；预期 RES-21、RES-22 `absent` / `released`，RES-1、RES-23 `present` / `live`，无漂移；`main` 上 RES-23 为 `unregistered` 属预期。
- **`--timeliness`（X6；[RBD] G-1）**〔R-7〕：在写回提交 c3 中，以 R2 全部真实事件运行（含 S10 自己对 RES-21 / RES-22 的删除），`--as-of` 取运行时刻；不删除、不改写、不省略任何事件。结果按第 3.3 节第 9 项的裁定原文判定，原始输入、输出与 sha256 记入 History 并逐字引用裁定；出现 KOS3106（PR #23）以外的阻止项即停止报你。S10 合并后，用含 S10 合并与写回的完整事件再跑一次，原文存 box 记 sha256，随下一次记录事件落库。
- **X1–X7（P:448–457）逐项：** X1 V 行与 V-COV-1；X2 本地与 hosted CI（S10 squash 的 push run 只能在合并后补记）；X3 §6.2 第 3、5、6 行（`d68d1d6..303e439` 对 `core/`、`schemas/kos-record-v1.schema.json`、`scripts/kos_validate.py`、`scripts/validate-kos.sh`、`VERSION` 的 diff 为 0 行）；X4 R-b 与 RB-ACCEPT；X5 §5 / §12 每行状态，其中〔R-7〕P 第 16 项“S7（D-7：`docs/project-adaptation.md` 同步）”与 P:70 的 README 一行都标“**延后（附原因）**”，原因见第 3.3 节第 11 项；X6 台账与 `--timeliness`（G-1）；X7 R2A `consumed`、BDA 处置、squash 汇总、CL 有 `Unreleased` 条目、无 tag、无 Release。
- **身份检查（[F2D] G-5）：** 每次提交与推送前 `env | grep ^GIT_` 为空；`git log --format='%an <%ae>|%cn <%ce>' 303e439..HEAD` 只出现 `DoubleShy0N <761962425@qq.com>`，且无 `Co-authored-by`；merge 前核对 PR 提交作者列表。
- **提出方 lane 的记录类核对（P:471–473；[RBD] G-7、第 4 节第 5 项）**〔R-7〕：S10 head 就绪、Orchestrator 通知后，两条 lane 只读核对（不写仓库、不评论）：AR 核 CL:16、:27、:28–29、:33 四处（R2Rb-01，覆盖 R2S9-01 / 02）及 AR 条件 1–7；QR 核 S9-Q-03 部分（CL:27、:28–29；Rb-Q-01 / C-1）及 QR C-1..C-6。CL 均以 `git diff 303e439..<S10 head> -- CHANGELOG.md` 核对。结果在你做 R2 收尾确认之前记入 History。

## 4. 提交与推送次序（每个提交等前一个提交的 CI 结束后再推）

1. **c1（第一个推送提交）**〔R-8〕：RES-23 登记（KOS3102 预先披露）与预算表；RES-22 `pr_ref` 补齐；第 3.1 节落库；DS / IDX 追加；第 3.3 节 History（第 1–13 项中合并前可写的部分）；AUTH-FIX-2 `consumed`；CL-FIX Decision + AUTH 记录、RB-ACCEPT 记录与 CL 修改；EV 追加 S10 小节；`current_phase` 与派生视图；`--size`。
2. 开 PR（标题如“KOS-WORKSPACE-001 R2 S10: closeout records”，正文列本文件 sha256 与第 0 节）。
3. **c2：** RES-23 `pr_ref` 与 T0 平台时刻更正（一次）；c1 的 check 补记。`--consistency` exit 0。
4. 通知两条 lane 做只读记录类核对（第 3.9 节）并记入 History；open 计数 0；**请你做 R2 收尾确认**（第 5 节）。
5. 删除 RES-21、RES-22（第 3.8 节）。
6. **c3（写回提交）：** 两行写回、BDA / R2A /（Q-8）CL-FIX `consumed`、phase exit reconcile、`--timeliness`（G-1）、`--size`、环境清单、receipt。
7. 全绿后立即 merge（第 5 节）。

不 force-push；不 rebase；不 `git add -A`，只暂存点名路径；`updated_at` 不晚于提交时刻。

## 5. merge 请求与 R2 收尾确认

- **条款：** S10 没有 D-2 merge 条款，也不叫 M-S10（PD-R2:65 PR2-3；P:591、P:611；PD-R2:29、:75；BDA:61、P:575–576）。授权来源只有“Human 对 R2 收尾的确认”（P:146）。
- **建议的 R2 收尾确认原文（在第 3.8 节删除之前给出）：**“确认 R2 收尾：同意在 S10 PR #<n> 全部 check 为 success、两条 lane 的记录类核对已记入 History 后，按 AUTH-KOS-WORKSPACE-001-R2-BRANCH-DELETE 依次删除 RES-21（before 76bac97dbc64c2a4abd59d2e7a701901a047dfc7）与 RES-22（before cd57f149666ecc48017fb884b936cd8d06678b5f）并写回；写回提交 CI 全绿且其后无其他提交时，squash-merge S10 PR #<n>（--match-head-commit 为该写回提交的 sha，不带 --delete-branch，RES-23 保留为 live）；X6 按 R-b 处置 G-1 的裁定判定。”
  - 写回提交的 sha 在确认时尚不存在：(a) 按上句一次确认；(b) 两次确认（先删除，后 merge 指定 sha）。默认 (a)，因为两次确认之间的等待会消耗 T2 的 24 小时。
- **merge 前条件（P:126–128 §3.1）：** 全部 check success 的 run ID；`git diff --name-only 303e439..<head>` 属于第 2 节范围；§6.2 第 5 行冻结路径零差异；open 0；分支处理按 §4.3；两条 lane 的核对；身份检查；`--size` ≤ 61440。

## 6. 合并后的 T3 与 R2 收尾状态〔R-2〕

- **T3：** S10 合并时刻 + 24 小时内执行只读 reconcile（RES-1..23，`--default-branch origin/main`），原文存 box 并记 sha256；按 D-1b (i)（P:610）报告随下一次记录事件落库。S10 的 squash、`merged_at`、push run 与 G-1 的合并后 `--timeliness` 同样先存 box（[RBD] G-2 (1)）。
- **下一次记录事件：** 按修改后的 [F2D] G-4 末句（第 3.3 节第 10 项），是下一阶段 (a) 行的 archive 实现分支；它须事先有该阶段的 Decision + AUTH 与新有界类别的分支删除 AUTH，并负责删除 RES-23。S10 之后不开任何 R2 分支或 record-only PR。
- **RES-23：** 如实 `live`（T4），待下一阶段授权删除。**RES-1：** `live`（`release_trigger: assignment_close`）。
- **合并后 R2 状态：** R2 closed out（X1–X7 满足或经你裁定：X6 按 G-1；X5 中 D-7 两项为“延后（附原因）”）；R2A、BDA、AUTH-FIX-2、（Q-8）CL-FIX 为 `consumed`；Assignment lifecycle 仍为 `active`（P:280）；R5 依赖 R2 closeout 与独立 Decision（AS:754）。
- **仍有效的禁令：** 对任何真实路径运行 `kos_cleanup --apply`；任何真实 lease / adapter 操作（[F2D] G-6）。
- **承接 R5 / 后续 Decision：** [F2D] 中 `accept`（R5）的各项；R2Rb-06 / 07 / 08（[RBD] 第 2 节）；第 3.3 节第 3 项的 R5 清单；[ARD]（下一阶段 Entry 条件，实现放在 R5；起草已完成，其确认不是 S10 merge 的前提）；D-7 延后（G-3）；R2S9-05 / S9-Q-01 工具侧。

## 7. CL-FIX 是否在 S10 范围内

- **按文件：不在。** P:146 S10 行只给 `docs/reviews/`、`docs/authorizations/`、AS（另加 W）；R2A scope 只覆盖 S1–S9。
- **按 PR：在。** [S9D] G-1 默认（已确认）定为“新的小 Decision + AUTH（只改 CHANGELOG），在 S10 PR 中执行，不另开分支”，不增加台账行；[F2D] G-7 再次确认；[RBD] G-6 把 RB-ACCEPT 记录路径并入同一 AUTH。修改权只来自 CL-FIX AUTH，S10 的收尾确认不能替代。
- **不能单开 PR：** 单开 CL 分支需要第 16 行（[S9D]:81、:174）。

## 8. 问题项〔R-9〕

**已由 [RBD]（Human 2026-10-08 14:54 确认）决定，不再作答：**

- Q-1（R-b 指派）：已于 14:20 指派，失效。
- Q-2（X6）：[RBD] G-1，默认 (a)，裁定原文见第 3.3 节第 9 项。
- Q-9（环境清单缺口）：[RBD] G-4，不立 ORC ID，加平台 apt 事件（第 3.3 节第 6 项）。
- Q-10（S10 之后的记录事件）：[RBD] G-2（第 6 节）。
- Q-11（D-7）：[RBD] G-3（第 3.3 节第 11 项）。
- Q-12（[T5]）：[RBD] G-5，落库（第 3.1 节第 9 项）。

**仍待你作答（不答即按默认）：**

- **Q-3（Stage dependencies R2 行，AS:752）：** [F2D]:64、:195、:279 写由 S10 同步；但 P:122 W 不含该节，AL `steps.S10` 未列 `sections`，SUPP-1 第 5 项只限 S1–S9，而 [RBD] 第 4 节第 8 项（已确认）把 S10 范围限于 AL S10 行、W、SUPP-1 第 6 项与 [CLD2] scope。**默认：不改**，History 与 Current Status（W 内）写明该行未在 S10 同步，留给下一次记录事件。（1418 版默认“同步”，因与 [RBD] 第 4 节第 8 项冲突而改。）备选：同步，须先在 [CLD2] scope 中增加该节并重新确认。
- **Q-4（`kos.planning.authorization_history`）：** **默认：S10 不改 `kos.planning`**（AL `envelope_fields` 不含），R2A 的消费只记在 R2A 文件与 History，由下一阶段的 Decision 处理。
- **Q-5（R2A 消费后顶层 `authorization_refs` / `authorization_action`）：** 现为 `["AUTH-KOS-WORKSPACE-001-R2"]` / `phase_execution`；`scripts/kos_validate.py`:1180–1191 要求顶层引用的 AUTH 为 `active`（否则 KOS2437）。**默认 (a)：** 保持引用已 `consumed` 的 R2A，如实表示“当前无有效执行授权”，History 写明 KOS2437 语义（Kit 仓库无 Profile，validator 不对本仓库运行）。备选：(b) R2A 保持 `active`（与 X7 冲突）；(c) 你另立后继 AUTH（不在 S10 范围）。
- **Q-6（RES-23 `pr_ref.merge_authorization_ref`）：** **默认：** `"Human R2 closeout confirmation (phase doc section 3.2 S10 row; not a D-2 clause)"`；备选 `null`。
- **Q-7（`--assignment-diff` 辅助结果）：** **默认：** 接受辅助 exit 1（三个 CL-FIX AUTH 路径不在 AL S10 行）并预先披露（D-14 (a)、P:124–125）。备选：在 [CLD2] scope 中加入 AL supplement 条目（会改 `tests/fixtures/`，须重新冻结 review，不推荐）。
- **Q-8（CL-FIX AUTH 何时标 `consumed`）：** **默认：** 与 R2A 相同，在 S10 写回提交中标 `consumed`，写明“随 S10 合并生效；若 S10 不合并，此标记不进入 `main`”。备选：留给下一次记录事件。与 [CLD2] C-4 同一问题，两处答案须一致。

## 9. 本文件不做

不开分支、不推送、不开 PR、不删除任何分支、不 merge、不在 GitHub 上回复；不改 `CHANGELOG.md`、`README.md`、`docs/project-adaptation.md`；不签发、不消费任何 AUTH；两项禁令持续有效。
