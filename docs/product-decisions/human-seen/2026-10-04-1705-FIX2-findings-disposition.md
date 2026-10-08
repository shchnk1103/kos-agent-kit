# KOS-WORKSPACE-001 R2 FIX-2 findings 处置（供 Human 逐字确认）

**基线：** FIX-2 PR #30 已 squash-merge 进 main `fe6cb9a8fcb2cb9233b65d58a0a58a3544e142c4`（单 parent `19f61e25429f234c40819da3a939f27419d3afe5`；tree `6178dad7…` 与最终 head `76bac97dbc64c2a4abd59d2e7a701901a047dfc7` 相同），合并 2026-10-04 16:13:32 +08:00（activity `45400206150`）。merge 依据你 16:12 的原话（第 0 节逐字引用）。main push run `37188228125` success。RES-20 已按 T1 删除（14:08:12，activity `45394312150`，before `386e98e…`），写回随 PR #30 进入 main。RES-21（`kos-workspace-001/r2-fix-2-carried-batch`）在线，位于 `76bac97`。起草时只读 GET（2026-10-04 16:53–16:59 +08:00）：main 仍为 `fe6cb9a`，RES-21 仍为 `76bac97`，没有打开的 PR。

**两份只读复核（本文件绑定其字节；在下一个可落库的 PR 中逐字节落库，见 G-1）：**
- Architecture：Pass with conditions，无 Blocker；Minor 4（R2F2-01..04），Note 3（R2F2-05..07）。`/workspace/kos-ws-001-review/R2-FIX-2-verification-architecture.md`，44861 字节，sha256 `aa7a273462cbcdaac96c408e95572832b267089eadbddc840e2de9245f324f7f`。
- Quality：Bounded Pass with conditions（按 P:473 等同 Pass with conditions），无 Blocker；Low 2（FIX2-Q-01..02），Info 6（FIX2-Q-03..08）。`/workspace/kos-ws-001-review/R2-FIX-2-verification-quality.md`，42771 字节，sha256 `669eb97596c04d01e96f721190474fa3cc285bba1a2897619f1e28e4084c3f90`。
- 起草时（2026-10-04 16:53 与 17:00 +08:00）两次复算，sha256 均一致；两份文件的行尾空白行数均为 0。

**缩写：** [S9D] = S9 findings 处置 `2026-10-04-1250-S9-findings-disposition.md`（sha256 `245b170affb2e3a38ca70888091f4b7935eb56242341de08aa3b58d77cb148f5`，Human 2026-10-04 13:30 +08:00 逐字确认，各项按默认）；[FX2] = FIX-2 Decision + AUTH 原文（sha256 `da5eb824…77f3442`，Human 2026-10-04 12:10 +08:00 确认）；[T5] = T5 破限处置 `2026-10-02-2205-T5-S5-reconcile-overdue.md`（sha256 `aa48030d…7d366`；其中 F-6 是兜底规则）；AR / QR = 上述 Architecture / Quality FIX-2 报告；P = `docs/design/kos-workspace-001-phase-R2.md`（sha256 `7e46d441…5b55`，FIX-2 未改）；AS = `docs/assignments/KOS-WORKSPACE-001.md`；EV = `docs/evidence/KOS-WORKSPACE-001-R2-implementation.md`；DS = `docs/reviews/KOS-WORKSPACE-001-R1-disposition.md`；CL = `CHANGELOG.md`；WR / PL / CR = `ops/workspace-resources.md` / `ops/planning-lifecycle.md` / `ops/contract-registry.md`；KW / KPC / KLC / KC = `scripts/kos_workspace.py` / `kos_plan_check.py` / `kos_ledger_check.py` / `kos_cleanup.py`；BDA = `AUTH-KOS-WORKSPACE-001-R2-BRANCH-DELETE`；R2A = `AUTH-KOS-WORKSPACE-001-R2`；AL = `tests/fixtures/kos_plan_r2_allowlist.json`。行号除另注外以 `fe6cb9a` 为准。

**确认方式：** 回复中逐字写出“确认 FIX-2 findings 处置 `2026-10-04-1705-FIX2-findings-disposition.md`，sha256 `<本文件完整 sha256>`”。确认时间以聊天时间戳为准，记为 +08:00。不另写即按各节默认（第 7 节）。任一项要改，直接写出修改后的原文，另出新版本重算 sha256。第 4 节（下一步条件）、第 5 节（S10 Entry）与第 6 节（分支处理）只在你确认本文件后生效。**本文件不签发、不消费任何 AUTH，不授权任何 merge、分支删除、对外回复或禁令解除，不改变 [FX2] 或 [S9D] 的任何条款。** F-6 的开出、R-b 的指派、CL-FIX 的确认与 S10 的收尾确认，都另需你的指示或确认。

---

## 0. 时限与先后（先读）
- **你 16:12 的原话（逐字）：**“同意按 PD-KOS-WORKSPACE-001-PHASE-R2#M-S1..S9 squash-merge FIX-2 PR #30（--match-head-commit 76bac97dbc64c2a4abd59d2e7a701901a047dfc7，不带 --delete-branch，保留 RES-21 由 S10 删除），合并前做第二次环境检查，合并后停在 S10 之前并请两条 lane 复核 FIX-2。”执行记录（box `fix2-progress.md`）：16:12:54 合并前核对；16:13:06 第二次环境检查；16:13:29–16:13:33 merge，exit 0（`fix2-work/merge.log`）。现在停在 S10 之前，与原话一致。
- **T3：** FIX-2 合并后的 T3 期限是 **2026-10-05 16:13:32 +08:00**，覆盖 RES-1..21 以及新登记的行。
  - **P 的读法：** P:276 与 D-1b (i)（P:610）写的是，24 小时内**执行** reconcile，报告随下一个记录 PR 进入 History。P 明确不采用 (ii)（“报告本身须在 24h 内进入 `main`”），理由是那样每个 record-only PR 都会再触发一次新的期限，无法收敛。
  - **[T5] F-6（你已确认的兜底规则）：** 合并后的 T3 若可能在你确认前超时，Orchestrator 须在期限前至少 4 小时，即 **2026-10-05 12:13:32 +08:00** 前，主动开 record-only PR。
  - **两条 lane 的写法：** AR 第 14 节第 6 项写“reconcile 报告须在 16:13:32 前进入 `main`”，比 D-1b (i) 更严；QR 第 4 节第 8 项写的是“F-6 兜底由 Orchestrator 决定”。这一不一致不计 ID，由 G-1 裁定。
  - **还没有合格的合并后 reconcile。** 执行方的 `t3/final` 是 14:1x 在最终 head 上做的，早于合并，不能算（[T5] 第 1 节先例）。QR 第 2.7 节 16:27 在 `fe6cb9a` 上的复跑是 Quality lane 的复核，不是执行方的 T3 reconcile。
- **S10 实际上赶不上 T3。** S10 Entry 有 4 项：
  - FIX-2 的 finding 已处置（本文件确认）；
  - R-b 结论 ≥ Pass with conditions，且条件已处置（P:146、P:451）；
  - CL-FIX Decision + AUTH 已确认（[S9D] G-1）；
  - S9 与 FIX-2 已合并（已满足）。

  此外，S10 的 merge 不在 D-2 条款内，另需你对 R2 收尾的确认（P:146、P:591）。R-b 是两条 lane 对 R2 全量 diff（相对 `d68d1d6`）的独立复核，处置后才能开始 S10。所以 S10 在 2026-10-05 16:13:32 前合并的可能性很小。G-1 按此安排 T3。
- **任何 merge（包括 F-6）都要求 §7.4 第 9 项 open 为 0。** 本文件的 15 个 ID 在确认前都是未处置。
  - R2F2-01 指向 S2 共享库（KW）与 F-01 规则，R2F2-03 指向台账规则，R2F2-04 指向禁令解除条件。按 D-13 (a)（P:422），处置前 R2 AUTH 对后续**全部** merge 为 `UNKNOWN`。
  - 开出 F-6、在其中执行 reconcile 不需要 open 0；**合并 F-6 需要本文件已确认**。
- **T2：** RES-20 已满足：删除 14:08:12，写回 16:13:32 进入 main，约 2 小时 5 分。RES-21 尚未删除，T2 未起算。BDA 与 R2A 的 `expires_at` 均为 2026-12-31T23:59:59+08:00，不构成本轮的时限。
- **两项禁令持续有效：** 不得对任何真实路径（含 RES-1）运行 `kos_cleanup --apply`；不做任何真实 lease 或真实 adapter 操作。G-6 写明两项在 R2 内都不能解除。
- **批准卡片（S8-ORC-01）：** FIX-2 只用过一次，用在首推与 `gh pr create` 被真实拦截之后（AS:2499–2501；AR 第 7 节）。RES-20 的删除没有被拦截，也没有用卡片。**合规**，不立 ID。
- **报告间不一致（均不计 ID）：**
  - (1) QR FIX2-Q-06 说 `4ac1c49` 的占位身份“main 不受影响”。起草时 GET `fe6cb9a`：提交信息末尾确有 `Co-authored-by: t <t@x>`。AR 的 R2F2-02 正确，见 G-5。
  - (2) QR 第 2.8 节写第二次环境检查“root 7 个、box 340 个”。`fix2-work/env-check-2.log` 的表头是 `root-owned (6)`、`box-user-owned and other non-root (176)`，执行方记录同为 6 / 176。记录以日志表头为准（与 FIX2-Q-01 同一原则）。
  - (3) AR 第 6 节把 `--apply` 条件 1、2 写成“Quality 结论尚无 / 复跑未做”，这是 AR 交付时的情况。QR 第 2.2、2.3 节现已在 3 个解释器上复跑，9 / 9 被杀死（含对照），见 G-6。
  - (4) 第 0 节上文的 T3 读法差异。
- **Quality 自注：** QR 已按 [S9D] G-1 自注其 S9 报告第 2.10 节的错误（QR:21），已落库的字节不改。不计 ID。

## 1. 需要你拍板的项（Human 决定）

- **G-1（T3 与先后；F-6 的内容；预算）：**
  - 事实：
    - **预算：** BDA 的有界类别 `max_rows` 为 15，KW:1622–1626（`19f61e2` 上为 KW:1573–1577）统计全部行，包括已释放的行。现已用 13 行（RES-9..21）。按 [S9D] G-3，第 14 行留给 S10，第 15 行至多留给一个 F-6；第 16 行会使该类别全部行的谓词 1 失败。14 / 15 是名额分配，不是登记先后。若 F-6 先登记，则 F-6 = **RES-22**，S10 = **RES-23**，合计 15 / 15，与 [S9D] G-3 一致。
    - **F-6 能带什么（只限 W）：** 依据 P:120–124 与 P:274，以及 AL 的 `S-REC`（“W only”，`paths: []`）。
      - AS envelope `extensions["kos.resource-ledger"]`：RES-22 行（首提交登记；按 [S9D] G-2 在下一提交写 `pr_ref`，首提交的 KOS3102 预先披露）；RES-21 的 `pr_ref` 补成 `{30, 76bac97dbc64c2a4abd59d2e7a701901a047dfc7, fe6cb9a8fcb2cb9233b65d58a0a58a3544e142c4, PD-KOS-WORKSPACE-001-PHASE-R2#M-S1..S9}`（来源只用平台 GET 原文）；以及 `updated_at`。
      - `## Resource Ledger` 派生表。
      - `## Current Status`：只同步“Next handoff / decision”行（AS:531）。
      - `## History` 只追加以下各项：
        - FIX-2 合并后的 T3 reconcile 报告；
        - FIX-2 的合并后事实（第 4 节第 2 项）；
        - 你 16:12 的原话；
        - 本文件的路径与 sha256，以及你确认本文件的原话（若开 F-6 时已确认）；
        - 第 2 节与 G-5 的更正；
        - `--size` 输出；
        - 预算表；
        - open 清单与计数。
      - EV：只追加 F-6 小节。
    - **F-6 不能带、须等 S10 的：**
      - **原字节落库：** 两份 FIX-2 报告、本文件、DS“§6 追加 16”与 review 索引。这些是新文件或 `docs/reviews/` 下的追加，不在 W 内。SUPP-1 第 6 项虽在 AL 中标为 `all`，但 P:124 写明 record-only PR“只改 W”，[T5] F-3 已确认“本 PR 不新增其他文件”，从先例。
      - **envelope `current_phase`、Current Phase 行（AS:10、AS:529）与 Stage dependencies R2 行：** P:122 只许 S0b、S1、S10 改，SUPP-1 第 5 项只限 S1–S9。
      - **`AUTH-KOS-WORKSPACE-001-R2-FIX-2` 标 `consumed`：** `docs/authorizations/` 不在 W 内。
      - **其他：** RES-21 的删除与写回、CL-FIX、R2A 与 BDA 的处置。
    - **F-6 的连带后果：**
      - (a) F-6 合并本身会再起算一次 T3（[T5] F-5 末句）。没有第 16 行可用，这次 T3 只能按 D-1b (i) 满足：合并后 24 小时内执行 reconcile，报告随 S10 落库。
      - (b) F-6 之后没有可用于 T2 补救的 record-only 行。S10 若删除 RES-21 / RES-22 后不能在 24 小时内合并，就只能按 T5 处理。
      - (c) envelope 约增加 1 KB，S10 还要多写回一行，约 +2.4 KB（G-4）。
  - **拟请你决定（默认）：按 [T5] F-6 开 F-6，并写明 F-6 之后的 T3 按 D-1b (i) 执行：**
    - **开出时点：** Orchestrator 在本文件确认后立即开出 F-6。若本文件到 **2026-10-05 09:00 +08:00** 仍未确认，也在 09:00 前开出，此时只执行 reconcile、不合并。最迟不晚于 **12:13:32**。
    - **分支与登记：** 分支 `kos-workspace-001/r2-rec-2-fix2-t3`，登记为 RES-22（第 15 个名额）。F-6 的 reconcile 覆盖 RES-1..22，显式传 `--default-branch origin/main`。
    - **合并：** 按 `#M-REC` 合并，前提是 CI 全绿、§3.1 条件成立，且 open 为 0（本文件已确认）。合并时保留 RES-22，不删除 RES-21（沿用 REC-1 先例，AS:1840、AS:1878）。RES-21 与 RES-22 都由 S10 按 T1 删除。
    - **F-6 合并后的 T3：** 执行方在 F-6 合并后 24 小时内做一次只读 reconcile，原文存 box 并记 sha256，随 S10 进入 History。不开第二个 record-only PR。
    - **S10 的 T2 保护：** S10 只在收到你对 R2 收尾的确认、且 S10 head 全部 check 为 success 之后，才删除 RES-21 / RES-22；删除后按 T1 推送写回，再次全绿后立即合并。
  - 备选：见第 7 节（(B) 不开 F-6，只执行 reconcile，保留第 15 行作 T2 备用；(C) F-6 同时落库报告字节）。

- **G-2（R-b：谁来做、凭什么做、冻结输入、核对清单）：**
  - 事实：
    - **由谁做：** P:469–473 要求两条 required-independent lane：Architecture = `KOS Architecture Reviewer`（`fcb4dac4-3537-48b6-9d1b-1659f0fe9f9e`），Quality = `KOS Quality Reviewer`（`a5c8e452-45a6-436f-bd24-be2a3668c72d`）。两者只读、互不依赖，是否满足 required-independent 由你判定。两条 lane 都披露了与执行线共用 box 与 gh 账号 `shchnk1103`。
    - **冻结输入：** “R2 最终 `main` commit 及其相对 `d68d1d6da54c25878b719431c0b487104769337a` 的 diff”。P:470 另列：PL 的 substantive 统一定义与优先级（第 23 项）、中性词汇（第 5 项）、无 adopter 数据（第 11 项）。
    - **X4（P:451）：** 结论须为 Pass 或 Pass with conditions，且条件按 M-03 处置；`accept` 须由有权的 risk acceptor 作出决定。
    - **R-b 只读，不需要 AUTH。** 授权来源是你对两条 lane 的指派指示，与 16:12 指派 FIX-2 复核的方式相同。S10 之后 `main` 还会变（记录与 CL-FIX）；记录类条件按 P:473 由提出方 lane 以 link / diff / hash 核对。
  - **拟请你决定（默认）：**
    - **指派时点：** 本文件确认后，由你指示 Orchestrator 指派两条 lane 做 R-b。核对清单依赖本文件的处置，所以不早于确认。
    - **冻结输入（按 G-1 默认）：**
      - 指派时 F-6 已合并：冻结输入为 **F-6 的 squash commit**，在指派中写明完整 sha。
      - 指派时 F-6 未合并：冻结输入为 **`fe6cb9a`**，F-6 的 diff（`fe6cb9a..<F-6 squash>`）由两条 lane 作为记录类补充核对：只限 AS 的 W 与 EV 追加，用 diff / hash 核对，不重审代码。
      - 选备选 (B) 时，冻结输入为 `fe6cb9a`。
    - **交付：** 每条 lane 只写自己的报告到 box（建议 `/workspace/kos-ws-001-review/R2-Rb-verification-<lane>.md`）。不写仓库、不在 GitHub 上评论或回复，不接受 Decision，不签发或消费 AUTH。
    - **核对清单另加（在 P:470 之外）：**
      1. S9-Q-03 / R2S9-01 / R2S9-02：CL:16、CL:27、CL:28–29、CL:33。更正按 [S9D] G-1 在 S10 中落地，由提出方 lane 以 diff 核对。
      2. D-7：`README.md` 一行索引未交付；`docs/project-adaptation.md` 第 39–41 行，X-2 为“否”。
      3. R2F2-01：fast path 放宽的已知限制写法与补偿控制（G-3）；复核其他调用点均为收窄（AR 第 5.2 节）。
      4. R2F2-03：冻结输入上的 `--size` 数值、到 S10 的预测，以及 archive Decision 的起草状态（G-4）。
      5. R2F2-04 / FIX2-Q-07 / 偏差 (iv)：停止项列为已知限制；两项禁令在 R2 内不解除（G-6）。
      6. R2F2-06 (2)–(5)、(7) 与 FIX2-Q-05：过时措辞与死代码清单（WR:200、WR:278、WR:294–298、WR:314、WR:324–326、WR:332–333；PL:89–90；TP:96；KLC `raw_body_sha256` docstring；KW:1756、KW:2137），载体为 R5。
      7. R2F2-05 / FIX2-Q-02 / FIX2-Q-03：存活变异与 R5 测试清单。
      8. R2F2-02：`main` 上的 `Co-authored-by: t <t@x>` 残余（G-5）。
      9. [S9D] G-2 的长期解释与 G-3 的预算表；本文件 G-1 的 T3 记录。
      10. X1–X7 的证据是否完整，包括 X6 的 `--timeliness` 对 R2 实际时间线（含各次 T3 的执行时刻）退出 0。
  - 备选：见第 7 节。

- **G-3（R2F2-01 Minor：`--fast-path` 的放宽；适用 D-13 (a)）：**
  - 事实：
    - **怎么放宽的：** KPC:422–424 改用 KW:2165–2169 的 `record_envelope_text`，判据变为“恰好一个可读 envelope”。结果是 docs-only 路径上的 `.md` 若含两份 authority envelope、嵌在通用 fence 中、深度过大或超过 64 KiB，就由 `19f61e2` 上的 `authority_bearing_record`（exit 1）变为 `docs_only`（exit 0）（AR 探针日志 `probe-fastpath-*.log`）。
    - **违反了什么：** 字面上违反 [FX2]:29 与 AUTH scope 的“只收窄、不放宽”，而且 EV 的调用点评估没有列出 KPC:422，属未披露。
    - **实际影响有限：** 这类记录在任何工具中都不可读，也不在 authority-bearing 路径前缀内（AR）。
    - **R2 内修不了：** 修复需要代码步骤；G-3 预算不允许 FIX-3；[FX2]:227 不许用 AUTH-FIX-2 开第二个 PR；S10 的文件范围不含 `scripts/`。
  - **拟请你决定（默认）：M-03 `accept`，作为已知限制，由 R5 修复。** 由你作为 risk acceptor，在确认本文件时作出。
    - **R5 的修复：** fast path 只要见到 `kos-record` fence 而抽取不成功，就报 `record_unreadable`，exit 2（AR 的建议）。
    - **补偿控制（R5 之前）：** `--fast-path` 的 `docs_only` 只作辅助。§7.4 人工核对对每个 docs-only 路径执行 `rg -n '^```kos-record'`，有任何命中即按 authority-bearing 处理并停止。
    - **记录：** 写入下一个记录 PR 的 History；列入 CL-FIX 的已知限制（G-7）与 R-b 核对清单。
    - **流程：** 今后改共享库时，EV 的调用点评估须列出全部调用点。
  - 备选：见第 7 节。

- **G-4（R2F2-03 Minor：Assignment envelope 的大小预算）：**
  - 事实：
    - **现状：** `fe6cb9a` 上 envelope 为 52225 字节，`--size` exit 1（KOS3103 `envelope_size_budget`，阈值 49152 = 65536 × 75%）；`19f61e2` 上为 48878，exit 0。距 KOS2113 硬上限（65536）还有 13311 字节。超过硬上限时整条 Assignment 记录不可解析，所有工具为 `UNKNOWN`，`kos_validate` 报错。执行方的交付核对没有运行 `--size`（[FX2] 第 7 节第 5 项未列）。
    - **起草时复算的增长：**

      | 提交 | envelope 字节 |
      |---|---|
      | `d68d1d6` | 9242 |
      | `b0b560c`（S7） | 42627 |
      | `e35d9fe`（S8） | 45739 |
      | `19f61e2`（S9） | 48878 |
      | `fe6cb9a`（FIX-2） | 52225 |

      每个子步骤 PR 约 +3.1–3.3 KB。一个已释放行约 2.9–3.1 KB；RES-20 行 2947 字节中，`release_evidence.summary` 就占 1904 字节。
    - **不阻断 merge：** `--size` exit 1 不在 §3.1 的 merge 条件中（P:126–128），`fe6cb9a` 的 CI 也通过。
    - **archive 需要代码，R2 内做不了：** P:106–110 的 archive 机制已延后，启用条件之一是 `--closeout` 与 `--consistency` 复算 archive digest。精简已释放行等于改写已落库的写回证据，现有规则没有授权。
    - **预测（估算，按上述增长率；仍须以 `--size` 实测为准）：**

      | 时点 | 有 F-6（G-1 默认） | 无 F-6（G-1 备选 (B)） |
      |---|---|---|
      | F-6 合并后 | 约 53.1 KB | — |
      | S10 合并后（释放 RES-21，有 F-6 时另释放 RES-22；登记 S10 行；`current_phase`） | 约 58.8 KB，余约 6.7 KB | 约 55.5 KB，余约 10 KB |
      | 下一次记录事件释放 S10 行后 | 约 61.2 KB | 约 57.9 KB |
  - **拟请你决定（默认）：**
    - **R2 内接受告警：** R2 剩余的 PR（F-6、S10）接受 KOS3103。每个 PR 在最终 head 上运行 `kos-ledger-check --size`，在 History 记录前后字节数。**S10 必须运行。**
    - **停止线：** 任何 R2 PR 的最终 head 若会超过 **61440 字节（60 KiB）**，推送前停下请你决定。
    - **新写回行从简：** RES-21 / RES-22 的写回保留 schema 与 BDA receipt 要求的全部字段，只压缩 `summary` 这类自由文本，改为一句话加指向 History receipt 条目的指针。已有的行**不改**。
    - **archive Decision：** Orchestrator 在 R2 收尾期间（R-b 期间或与 S10 同时）按 P:108–110 的条件起草，交你确认后作为下一个 phase 的 Entry 条件。实现放在 R5，同时让 `record_envelope_text` 读取 Profile 的上限（AR）。archive 生效之前，R2 之后的任何 phase 都不得再登记台账行。
  - 备选：见第 7 节。

- **G-5（R2F2-02 Minor、FIX2-Q-06 Info：占位提交身份已进入 `main`）：**
  - 事实：
    - **占位身份的来历：** `4ac1c49` 的 author / committer 是 `t <t@x>`，原因是 13:08 在临时仓库导出了 `GIT_*` 变量。GitHub 上没有关联任何账号，推送者为 `shchnk1103`（AR 第 7 节）。
    - **已进入 `main`：** `fe6cb9a` 的提交信息末尾为 `Co-authored-by: t <t@x>`，起草时 GET 复核。AS:2525“squash merge 时 `main` 上的提交身份不取自分支提交”不实。
    - **分支删除后仍保留：** S10 删除 RES-21 后，`refs/pull/30/head` 仍永久保留该提交。
  - **拟请你决定（默认）：** M-03 `accept`，接受这一残余，**不改写 `main`，也不改写分支**（两者都要 force-push）。
    - **更正：** 下一个记录 PR 只追加一条更正：`fe6cb9a` 带 `Co-authored-by: t <t@x>`，这是占位身份，不对应任何人；AS:2525 的说法不实。
    - **执行方的固定检查（每次提交或推送前）：** `env | grep ^GIT_` 为空；`git log --format='%an <%ae>|%cn <%ce>' <base>..HEAD` 只出现记录规定的身份（AS:2387）。merge 前核对 PR 的提交作者列表。
    - **落点：** 写入 WR 或流程文档要等 R5（S10 没有 `ops/` 的范围）；在此之前记入 History，由执行方照做。
  - 备选：见第 7 节。

- **G-6（R2F2-04 Minor、FIX2-Q-07 Info、偏差 (iv)：停止项、禁令与追认）：**
  - 事实：
    - **`--apply` 禁令的解除条件（[FX2]:193–202），确认后的状态：**
      - 条件 1：FIX-2 已合并，AR 为 PwC，QR 为 BPwC，本文件确认即 open 0，因此满足。
      - 条件 2：QR 第 2.2、2.3 节在 3.10 / 3.12 / 3.13 上复跑，9 / 9 被杀死（含对照），满足。
      - 条件 3：R2F1-01 停止，R2F1-02 部分完成。本条对二者只接受 resolved，不接受残余，R2 内又没有修复步骤，所以 **R2 内不可满足**。
      - 条件 4：满足。
      - 条件 5、6：未满足。
    - **真实 lease / adapter 禁令：** QL 存活变异 6 / 6 已杀死，但 R2F1-03 只部分完成，R2S6-01 未满足（X-1 否），另一份 Decision 也未签；按 P:79 与 [S6D] G-2，R2 内本来就不得解除。
    - **停止原因的依据：** 停止原因“须改既有测试”不在 [FX2]:33 逐字列举的四类之中。执行方以共同限定“测试只追加”加上 [FX2]:190 / :227 为依据，已如实披露（QR 判为允许）。
    - **偏差 (iv)：** `851456a` 把 TLC / TPC 中的既有断言各收紧 1 行，以跟随 KOS3527 的映射。AR 指出这与其他停止项的标准不一致。
  - **拟请你决定（默认）：**
    - **明示（逐字记入 History 与 S10）：**“两项禁令在 R2 内都不解除。`kos_cleanup --apply` 的条件 3 要求 R2F1-01、R2F1-02 resolved，R2 内没有修复步骤；真实 lease / adapter 禁令按 P:79 与 [S6D] G-2 在 R2 内不解除，R2F1-03 也只部分完成，R2S6-01 未满足。R2F1-01 / 02 / 03 承接 R5 或后续 Decision，该 Decision 须逐个点名允许修改的既有测试。本处置不签发任何解除禁令的 AUTH。”
    - **接受停止原因的解释（FIX2-Q-07）：** “须改既有测试”按 [FX2]:33 连同“测试只追加”与 :190 / :227，属于允许的停止原因。
    - **追认偏差 (iv)：** 它是已授权码表变更（[FX2]:29 码表例外）的必然结果，比原断言更严格。不作为其他项“测试只追加”的先例。
  - 备选：见第 7 节。

- **G-7（CL-FIX Decision + AUTH 的起草时点）：**
  - 事实：
    - **[S9D] G-1 的原定时点：** FIX-2 合并、其 finding 处置完、S10 之前起草；S10 Entry 含“CL-FIX 已确认”。
    - **现在已可起草：** FIX-2 已合并，WR 第七节的内容已经确定。但该节导语 WR:294–298 与 WR:314、WR:324 的“已满足”已过时（R2F2-06 (1)(2)）。若 CL 只写“以 FIX-2 合并后的 WR 第七节为准”，就会指向部分过时的文字。
  - **拟请你决定（默认）：** Orchestrator **现在就并行起草** CL-FIX Decision + AUTH，只起草、无效力。本文件确认后作为单独文件交你，另行逐字确认；也可以与本文件同时呈交，但分别确认。
    - **scope：** 按 [S9D] G-1 (1)–(3)，并补充以下几点：
      - (a) 已知限制不只给 WR 第七节的指针，还在 CL 中直接点名 FIX-2 未修复的项：R2F1-01；R2F1-02 的 `ls-remote` 与子模块递归；R2F1-03 的非 read 操作 base 集合与默认分支绑定；R2S4-04 改名；R2S5-04；R2S6-01 的 Profile 部分与 receipt 字段；R2S8-01（若未修），以及本文件的 R2F2-01。
      - (b) 只写两份 FIX-2 报告支持的修复。
      - (c) 两项禁令的写法不变。
    - **执行与核对：** 在 S10 PR 中执行，由提出方 lane 以 diff 核对。
  - 备选：见第 7 节。

## 2. 直接处置（已定；由下一个记录 PR 只追加执行：有 F-6 时由 F-6 执行 W 内的部分，其余由 S10 执行）
- **FIX2-Q-01（Low）：** fix。AS:2595 的 14:10 条目更正为：“代码与测试树 = `5061ff5`；工作区有 2 个记录文件未提交（`tests-c13-*.log` 表头 `dirty=2`）。`dirty=0` 的运行是最终 head `76bac97` 上的 `tests-final-*.log`（14:15:42–14:16:40，3 × 362 OK）。”今后“`dirty=0`”只照抄日志表头。
- **FIX2-Q-02（Low）：** `accept`，承接 R5。为 P7（`active → revoked` 放行）、K5（KLC:933）、K3（KLC:753）、W2（KW:1825）、W3（KW:1848）补测试。S10 不需要做什么。
- **FIX2-Q-03（Info）与 R2F2-05 (3)：** fix（记录）。QK14 定性为“经 CLI 不可达的防御检查”，不是等价变异；G16 为真等价；L3、P2、P5 属冗余代码，承接 R5。
- **R2F2-05（Note）(1)(2)：** `accept`，承接 R5，补反向迁移（`consumed → active`）的负向测试。流程规则记入 History：今后 FIX 证据中的变异规格，须先证明在修复前的提交上存活。
- **FIX2-Q-04（Info）：**
  - 有 F-6 时：F-6 只同步 Next handoff 行（AS:531）。
  - AS:10、AS:529 与 Stage dependencies 由 S10 同步（第 1 节 G-1）。
  - 内容：FIX-2 已合并（PR #30，`fe6cb9a`）、两条 lane 的复核与本处置、T3 的执行情况、停在 S10 之前。
- **FIX2-Q-05（Info）与 R2F2-06 (2)(3)(4)(5)(7)：** `accept`，承接 R5（S10 没有 `ops/`、`scripts/`、`tests/` 的范围）。History 追加一行指针，列入 R-b 核对清单（G-2 第 6 项）。
- **R2F2-06 (1)：** fix（只追加）。History 写明：WR:314 / WR:324 的“已满足”在 QR 第 2.2 节复跑之前写成，依据补为 QR。WR 本身不改。
- **R2F2-06 (6)：** fix（只追加）。[S9D]:128 写“§6 追加 12”，DS 编为“§6 追加 15”。DS 的编号正确，以 DS 为准。本轮在 DS 中记为“§6 追加 16”。
- **FIX2-Q-08（Info）：** fix。补记 `env-check-2.log`：16:13:06，窗口自 12:25:22 起，root 6、box 176，以表头为准。写明窗口终点是 16:13:06，比合并早 26 秒。S10 的环境清单自 **16:13:06** 起算。
- **R2F2-07（Note）：** fix，并入第 4、6 节。
- **范围外、知悉即可（不计 ID）：** PR #30 上机器人 P2（review `5404353027`，评论 `4176164453`）[S9D] 第 7 节已注明，起草时 GET 没有新增评论。默认不在 GitHub 上回复。

## 3. 处置后的 open 计数
- **新增 15 个 ID：**
  - Architecture 7 个：R2F2-01..07，Minor 4、Note 3；
  - Quality 8 个：FIX2-Q-01..08，Low 2、Info 6。
  - 本轮没有 Orchestrator 披露的 ID：批准卡片合规，报告间不一致不计 ID（第 0 节）。
- **计数核对：** 基数 255 来自 [S9D] 第 3 节（243 + 12）。AR 第 11 节与 QR 第 2.10 节都独立复核过，与 AS:2534、DS:1037 一致。起草时逐个核对了两份 FIX-2 报告的 ID：没有重复，也不与旧 ID 重号。FIX-2 PR 内没有来自 required lane 的新 ID（AR 第 11 节）。
- **去向（按默认）：**
  - `accept`（已知限制，R5 修复，附补偿控制；D-13 (a)）1 项：R2F2-01；
  - 预算裁定（D-13 (a)）1 项：R2F2-03；
  - `accept` 残余 + 流程检查 1 项：R2F2-02；FIX2-Q-06 并入；
  - 明示 + 追认（D-13 (a)）1 项：R2F2-04；FIX2-Q-07 并入；
  - `accept`（承接 R5）2 项：FIX2-Q-02、FIX2-Q-05；
  - fix（记录只追加或流程；其中部分子项承接 R5）7 项：R2F2-05、R2F2-06、R2F2-07、FIX2-Q-01、FIX2-Q-03、FIX2-Q-04、FIX2-Q-08。
  - 并入项另计：FIX2-Q-06、FIX2-Q-07，合计 15。
- 计数为 255 + 15 = **270**，确认后 **open = 0**。

| ID | 严重度 | 摘要 | 处置 | 落点 |
|---|---|---|---|---|
| R2F2-01 | Minor | `--fast-path` 改用共享抽取后，两份、嵌套、过深或过大的 authority 记录在 docs-only 路径上由 exit 1 变为 `docs_only` exit 0；违反只收窄，且未披露 | `accept`（已知限制，D-13 (a)） | G-3：R5 修复为 `record_unreadable` exit 2；R5 之前 `docs_only` 只作辅助，人工 `rg` 核对 |
| R2F2-02 | Minor | `4ac1c49` 的占位身份以 `Co-authored-by: t <t@x>` 进入 `main`；AS:2525 说法不实 | `accept` 残余 + fix（更正） | G-5：不改写 `main`；只追加更正；提交或推送前做身份检查 |
| R2F2-03 | Minor | envelope 52225 / 49152，`--size` exit 1；距硬上限 13311 字节；执行方未运行 `--size` | 预算裁定（D-13 (a)） | G-4：R2 内接受告警，每个 PR 运行 `--size`；60 KiB 停止线；新写回从简；archive Decision 起草，R5 实现 |
| R2F2-04 | Minor | 停止项使 `--apply` 条件 3 与 adapter 前置条件在 R2 内不可满足；偏差 (iv) 待追认 | 明示 + 追认（D-13 (a)） | G-6：两项禁令在 R2 内不解除；R2F1-01..03 承接 R5 或后续 Decision |
| R2F2-05 | Note | 变异 P3 存活；QQ5 / QL17 规格不忠实；QK14 未证明 | fix（流程）+ `accept`（R5） | 第 2 节：R5 补负向测试；变异规格先在修复前提交上证明存活；QK14 按 FIX2-Q-03 定性 |
| R2F2-06 | Note | WR:314 / :324 夸大；WR:294–298、:333 过时且未披露；已披露的过时措辞；KLC docstring；[S9D]:128 编号；KW 死代码 | fix（(1)(6)）+ `accept`（其余，R5） | 第 2 节；G-7 的 CL-FIX 须避开 (1)(2)；R-b 核对清单 |
| R2F2-07 | Note | 下一步承接清单 | fix | 第 4、6 节 |
| FIX2-Q-01 | Low | AS:2595 称 `dirty=0` 的 `5061ff5`，日志为 `dirty=2` | fix | 第 2 节：只追加更正；`dirty` 只照抄表头 |
| FIX2-Q-02 | Low | 5 个有意义的存活变异（P7、K5、K3、W2、W3） | `accept`（R5） | 第 2 节：R5 补测试；S10 不需要做什么 |
| FIX2-Q-03 | Info | QK14 应定性为 CLI 不可达的防御检查；G16 真等价；L3、P2、P5 冗余 | fix（记录）+ `accept`（R5） | 第 2 节 |
| FIX2-Q-04 | Info | 合并后的状态字段滞后（AS:10、:529、:531） | fix | 第 2 节：F-6 只同步 :531；:10、:529 由 S10 同步 |
| FIX2-Q-05 | Info | WR / PL / TP 的过时措辞没有载体 | `accept`（R5） | 第 2 节：History 加指针；R-b 核对清单 |
| FIX2-Q-06 | Info | 占位身份提交；`refs/pull/30/head` 永久保留 | 并入 R2F2-02 | G-5；“main 不受影响”的说法不准确（第 0 节） |
| FIX2-Q-07 | Info | 停止原因“须改既有测试”不在逐字四类之中；WR:314 早于复跑写“已满足” | 并入 R2F2-04 / R2F2-06 (1) | G-6：明示接受该解释；第 2 节：补依据 |
| FIX2-Q-08 | Info | env-check-2 比合并早 26 秒结束，且未落库 | fix | 第 2 节：补记；S10 环境窗口自 16:13:06 起 |

## 4. 下一步须满足（两份报告合并；F-6，以及 S10）
1. **落库：**
   - 两份 FIX-2 报告与本文件按原字节落库（SUPP-1 第 6 项），用 `cmp` 核对；DS 只追加“§6 追加 16”，review 索引只追加。History 记下你对本文件的原话。这些都在 **S10** 中做。
   - 若先有 F-6：F-6 只在 History 中记本文件的路径与 sha256，以及你的原话（若已确认），不新增文件。
2. **补记 FIX-2 的 check 与 merge（保存 GET 原文；时间均换算为 +08:00）：**
   - 最终 head `76bac97`：run `37182265454`（3.10 `111377040085`、3.12 `111377040136`），GitGuardian `111377035824`；
   - squash `fe6cb9a`：合并 16:13:32，单 parent `19f61e2`，`--match-head-commit 76bac97…`，未带 `--delete-branch`；merge 命令输出 box `fix2-work/merge.log`（16:13:29–16:13:33，exit 0）；合并前核对 16:12:54；
   - main push run **`37188228125`**（3.10 `111394696478`、3.12 `111394696638`，16:13:34–16:14:32）；
   - 最终 head 本地复跑：`tests-final-<v>.log`，head `76bac97`，`dirty=0`，14:15:42–14:16:40，3.10.21 / 3.12.14 / 3.13.5 各 `Ran 362 tests` OK；
   - `t3/final` 标明是合并前的辅助运行；`env-check-2.log` 按第 2 节记录。
3. **RES-21 `pr_ref`：** `{number: 30, head_sha: 76bac97dbc64c2a4abd59d2e7a701901a047dfc7, merge_commit: fe6cb9a8fcb2cb9233b65d58a0a58a3544e142c4, merge_authorization_ref: PD-KOS-WORKSPACE-001-PHASE-R2#M-S1..S9}`。来源只用平台 GET 原文：pulls/30、activity `45400206150`、branches。F-6 写，没有 F-6 时由 S10 写。
4. **T3：** 按 G-1。
   - FIX-2 合并后的 reconcile 在 **2026-10-05 12:13:32 +08:00** 前执行，F-6 时最好更早。覆盖 RES-1..21 与新行，显式传 `--default-branch origin/main`。原文存 box 并记 sha256，随下一个记录 PR 进入 History。
   - 若有 F-6：F-6 合并后 24 小时内再执行一次，随 S10 落库。
   - 发现漂移或台账外资源，就停下报你。
5. **`--size`：** F-6 与 S10 的最终 head 各运行一次，History 记前后字节数，并执行 60 KiB 停止线（G-4）。
6. **环境清单：** 自 **2026-10-04 16:13:06** 起算，到下一次 merge 时刻为止。
   - 输出格式：root 与 box 用户分列，输出不截断，apt / dpkg 日志 mtime 单列。
   - 执行约束：不安装、不建 worktree；所有 Python 带 `-B` 与 `PYTHONDONTWRITEBYTECODE=1`。
7. **测试：**
   - 在最终 head 上跑 3 个解释器，日志写明 head 与 `dirty=0`（照抄表头）。
   - 辅助运行的原文全部保留，用不同文件名。
   - 提交与推送前做 G-5 的身份检查。
8. **记录更正与同步：** 第 2 节各项。G-3、G-5、G-6 的明示与接受记入 History。`AUTH-KOS-WORKSPACE-001-R2-FIX-2` 在 S10 中标 `consumed`，不得再用它开 PR。
9. **R-b：** 按 G-2 指派；冻结输入与核对清单按 G-2。
10. **CL-FIX：** 按 G-7 起草，由你另行逐字确认。
11. **禁令持续有效：** 按 G-6 的明示；不对任何真实路径运行 `kos_cleanup --apply`；不做任何真实 lease 或 adapter 操作。
12. **批准卡片：** 只在对确切动作发生真实拦截之后，以该次拦截的理由原文重试（S8-ORC-01）。
13. **open 计数：** 每次 merge 前，270 + N 个 ID 中 open 为 0（§7.4 第 9 项），清单记入该 PR 的 History。R-b 的新 ID 另行处置。

## 5. S10 Entry（本文件确认后生效）
- **S10 Entry：**
  - S9 与 FIX-2 已合并（已满足）；
  - FIX-2 的 finding 已处置（本文件确认即满足）；
  - R-b 结论 ≥ Pass with conditions，且条件已按 M-03 处置（P:146、X4）；
  - CL-FIX Decision + AUTH 已确认（[S9D] G-1）；
  - 有 F-6 时，F-6 已合并（避免 S10 与 F-6 同时修改 W）。
- **S10 的 merge** 另需你对 R2 收尾的确认（不在 D-2 条款内）。S10 删除 RES-21 / RES-22 的时点按 G-1 默认，放在这项确认之后。
- **S10 PR 的内容：**
  - 两份 FIX-2 报告与 R-b 报告的落库；
  - CL-FIX；
  - `current_phase` 与 Current Phase、Stage dependencies 的同步；
  - R2A 标 `consumed`，AUTH-FIX-2 标 `consumed`，BDA 按 §8.2 在最后一次删除时标 `consumed`；
  - phase exit reconcile；`--size`；`--timeliness`（X6）；
  - 第 4 节中尚未落库的各项。
- phase doc 字节不改。

## 6. 分支处理
- **RES-21（`kos-workspace-001/r2-fix-2-carried-batch`）：** 由 S10 按 T1 删除。
  - **核对与执行：** 先按 §4.2 谓词 1–6 做 §7.4 人工核对，核对 activity 的 `before` = `76bac97dbc64c2a4abd59d2e7a701901a047dfc7`。`--branch-delete-check` 只作辅助，原文分文件保存。用 `git push origin --delete refs/heads/kos-workspace-001/r2-fix-2-carried-batch` 删除，不带 force。
  - **删除后核对：** GET 返回 404；activity `branch_deletion` 的 `before` 一致。
  - **写回：** 24 小时内写回（`released`，`method: receipt`，写回从简见 G-4）。
  - **授权：** BDA（有界类别，`merge_authorizations` 含 `#M-S1..S9`）与你对 S10 的确认。本文件不增加授权。
- **RES-22（F-6 分支，如有）：** 合并时保留，由 S10 在 RES-21 之后按 T1 删除。核对 `before` = F-6 最终 head，24 小时内写回。
- **S10 分支：** 在第一个推送提交中登记（T0；按 [S9D] G-2 写 `pr_ref`，首提交的 KOS3102 预先披露）。有 F-6 时为 RES-23，否则为 RES-22。S10 分支不在 BDA 的删除覆盖内（T4），留作如实的 `live`，由下一次记录事件处理。
- **预算：** S10 第一个提交中更新预算表：

  | 行 | 用途 | 状态 |
  |---|---|---|
  | 1–12 | RES-9..20 | 已用 |
  | 13 | RES-21 FIX-2 | 已用 |
  | 14 | S10 分支 | 预留 |
  | 15 | F-6（RES-22），按 G-1 默认 | 预留 |

  用满后（15 / 15）R2 内不得再在该前缀下开任何分支。
- **禁令不受本节影响：** 两项禁令持续有效。

## 7. 你的选择
- **默认：** 全部按推荐（G-1..G-7 的默认；第 2 节直接处置）。
- **G-1 的备选：**
  - **(B) 不开 F-6**，只按 D-1b (i) 执行 reconcile。
    - 做法：执行方在 **2026-10-05 12:13:32 +08:00** 前（越早越好）对 main `fe6cb9a` 做只读 reconcile，原文存 box 并记 sha256，随 S10 进入 History。你需要同时明示：[T5] F-6 用于 T3 时，以“期限前至少 4 小时执行 reconcile”满足。
    - 好处：第 15 行留作 S10 的 T2 备用；envelope 少约 3 KB；少一个 PR、一条分支和一次删除；R-b 冻结输入固定为 `fe6cb9a`，没有先后竞争。
    - 代价：合并后事实与 16:12 原话在 S10 之前只存在于 box（附 sha256）；与 [T5] F-6 的字面写法不同。
  - **(C) F-6 同时落库两份报告与本文件的字节**（按 SUPP-1 第 6 项字面的“全部步骤”）。与 P:124 及 [T5] F-3 的先例不符，不推荐。
  - **不可选：** 第二个 record-only PR（第 16 行会使有界类别全部失效）。
- **G-2 的备选：**
  - (i) 不等 F-6，现在（本文件确认后）就以 `fe6cb9a` 为冻结输入开始 R-b，F-6 的 diff 作记录类补充核对。
  - **不可选：** 等 S10 合并后再做 R-b。S10 Entry 本身要求 R-b，二者循环依赖。
- **G-3 的备选：**
  - (i) 另立 Decision + AUTH，把 KPC 的窄修复并入 S10。S10 的范围不含 `scripts/`；代码改动需要新的冻结复核（P:473），R-b 也看不到。不推荐。
  - (ii) 只记为 Note、不作为已知限制。这是对已确认 AUTH 的字面违反，不推荐。
- **G-4 的备选：**
  - (i) 另立 Decision，在 S10 中精简已释放行的 `summary`。这会改写已落库的写回证据，需要复核，不推荐。
  - (ii) R2 内实施 archive。需要代码，在 R2 内做不到。
  - (iii) 不设 60 KiB 停止线，只记录 `--size`。
- **G-5 的备选：** 在 S10 删除 RES-21 之前 force 改写分支上的 `4ac1c49`。改不了 `main` 与 `refs/pull/30/head`，还要 force-push，不推荐。
- **G-6 的备选：**
  - (i) 不追认偏差 (iv)。那就需要在代码步骤中回退，R2 内做不到。
  - (ii) 把条件 3 改为接受残余。这会改变 [FX2] 第 6 节，需要新 Decision，不推荐。
- **G-7 的备选：** 按 [S9D] G-1 的字面，等本文件确认后再起草。代价是 S10 Entry 推后。
- **计数的备选：** 若你要把第 0 节的报告间不一致单列为一个 ID（例如 FIX2-ORC-01，报告准确性），总数为 **271**，处置为“各 lane 在 R-b 报告中自注，落库字节不改”。
- **D-7：** 继续在 Residuals 与 R-b 核对清单中跟踪。你若要在 R2 内交付，可以逐字写明“确认 D-7：……”，Orchestrator 就把它并入 G-7 的同一份 Decision + AUTH（在 S10 PR 中执行），不另开分支。默认不并入。
- 其他任一项要改：直接写出修改后的原文，另出新版本重算 sha256。
