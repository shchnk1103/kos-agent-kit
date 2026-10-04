# KOS-WORKSPACE-001 R2 S9 findings 处置（供 Human 逐字确认）

**基线：** S9 已 squash-merge 进 main `19f61e25429f234c40819da3a939f27419d3afe5`（单 parent `e35d9fe371032006799a65fd8648a0bd3ffbf20f`；tree `f45dd41a…` 与最终 head 相同），最终 head `386e98e4e05bd48290fcea6ca89bfc5212e5add9`，合并 2026-10-04 12:24:40 +08:00（PR #29，activity `45389751026`）。RES-19 已按 T1 删除（12:16:30，activity `45389397030`，before `a0a1b3c…`）并在 S9 PR 中写回；RES-20（S9 分支 `kos-workspace-001/r2-s9-changelog`）在线（`386e98e`），按 [FX2] 放置 (a) 由 FIX-2 PR 按 T1 删除。

**两份只读复核（本文件绑定其字节；在下一个可落库的 PR 中逐字节落库）：**
- Architecture：Pass with conditions，无 Blocker；Minor 1（R2S9-01），Note 5（R2S9-02..06）。`/workspace/kos-ws-001-review/R2-S9-verification-architecture.md`，34660 字节，sha256 `39cb9d7751717367924261648d209ca9517bdc104e5455f2c32449dc49cdf484`。
- Quality：Bounded Pass with conditions，无 Blocker；Info 6（S9-Q-01..06）。`/workspace/kos-ws-001-review/R2-S9-verification-quality.md`，28720 字节，sha256 `39937ebe034fd3036fee5a51d439453eeff4c0e4ea125a921b648b88574dd30c`。
- 两份 sha256 在起草时（2026-10-04 12:40 +08:00）复算一致；两份文件的行尾空白行数均为 0（落库不会触发 `git diff --check`，参见 S9-Q-04）。

**缩写：** [S8D] = S8 findings 处置 `2026-10-03-2341-S8-findings-disposition.md`（sha256 `d0f5f914fa20f9c533b0cf75dda6c167dc3a16906ab464e1acf50b4d3922e28c`，Human 确认 2026-10-04 12:05 +08:00，各项按默认）；[FX2] = FIX-2 Decision + AUTH 原文 `2026-10-03-2341-FIX2-decision-auth-draft.md`（sha256 `da5eb824f30a307ffd8c4ff5dec07cf88672f56c588206bb23849c8b577f3442`，Human 确认 2026-10-04 12:10 +08:00：X-1 / X-2 / X-3 均“否”，放置 (a)，第 2 节全部纳入，KOS3527 改为 exit 2、保留码号；已在 PR #30 提交 `6455a22` 中原字节落库，git blob `adc15960…`，起草时复算 sha256 一致）；[F1D] = FIX-1 findings 处置（sha256 `a1f7499ffdec53dbb1d8056032e1c697e8c11d584526f0653470161bb4a50697`）；[T5] = T5 破限处置 `2026-10-02-2205-T5-S5-reconcile-overdue.md`（sha256 `aa48030ddab652a32d08c60b26d3c6a00a3af29106c42ffa7db66ce5c397d366`，F-6 兜底规则）；AR / QR = 上述 Architecture / Quality S9 报告；P = `docs/design/kos-workspace-001-phase-R2.md`（sha256 `7e46d441…5b55`）；AS = `docs/assignments/KOS-WORKSPACE-001.md`；CL = `CHANGELOG.md`（sha256 `7a356a55…3906`）；WR = `ops/workspace-resources.md`；KW / KC = `scripts/kos_workspace.py` / `kos_cleanup.py`；BDA = `docs/authorizations/KOS-WORKSPACE-001-R2-branch-delete.md`（`AUTH-KOS-WORKSPACE-001-R2-BRANCH-DELETE`）；R2A = `docs/authorizations/KOS-WORKSPACE-001-R2.md`。行号除另注外以 `19f61e2` 为准。

**确认方式：** 回复中逐字写出“确认 S9 findings 处置 `<本文件名>`，sha256 `<本文件完整 sha256>`”。确认时间以聊天时间戳为准，记为 +08:00。不另写即按各节默认（第 7 节）。任一项要改，直接写出修改后的原文，另出新版本重算 sha256。第 4 节（下一步条件）、第 5 节（FIX-2 的门与 S10 Entry）与第 6 节（分支处理）只在你确认本文件后生效。**本文件不签发、不消费任何 AUTH，不授权任何 merge、分支删除、对外回复或禁令解除；不改变 [FX2] 的任何条款。**

---

## 0. 时限与先后（先读）
- S9 合并后的 T3 期限是 **2026-10-05 12:24:40 +08:00**（覆盖 RES-1..21 及新行）。按 [T5] F-6，FIX-2 若可能赶不上，Orchestrator 须在 **2026-10-05 08:24:40 +08:00** 前开 record-only PR（`kos-workspace-001/r2-rec-2-<slug>`，只改 W）保住期限，不再等 Human 的下一次确认。S8 的 T3（2026-10-04 23:10:08）已由 S9 合并满足，S8 的 F-6 兜底不再需要。
- **任何 merge（FIX-2 PR #30，或 F-6 的 record-only PR）都要求 §7.4 第 9 项 open 为 0。** 本文件的 12 个 ID 在确认前都是未处置。其中 R2S9-05、S9-Q-01 指向台账规则（P:514、ledger schema），S9-Q-06 指向分支删除 AUTH 的有界类别；两条 lane 都没有明说这三项“指向何处”，按 P:422 “不能认定时按前者”，适用 D-13 (a)：处置前 R2 AUTH 对后续全部 merge 为 `UNKNOWN`。AR 明确认定 R2S9-01 只涉及发布说明，不触发 D-13 (a)。
- **RES-20 的 T1 删除也要等本文件确认**：[FX2]:219 与你 12:10 原话都要求“首推全绿且 open 为 0”。
- **起草时的 FIX-2 状态（平台 GET，2026-10-04 12:43–12:48 +08:00；只作背景，不作复核）：** PR #30 已开（创建 12:34:16；分支 `branch_creation` activity `45390167336`，12:34:15，after `6455a22`）。第一个推送提交 `6455a22`（12:33:47）run `37177391691` success（3.10 `111362761406`、3.12 `111362761513`），GitGuardian `111362759214` success；当前 head `3cbb8eb`（12:43:30）三项 check 都是 success。RES-20 仍在 `386e98e`。FIX-2 自己的记录已写“255 个 ID，open 12 ≠ 0，RES-20 删除与 merge 暂缓”，与本文件一致。
- 两项禁令在本文件确认前后都**持续有效**：不得对任何真实路径（含 RES-1）运行 `kos_cleanup --apply`；不做任何真实 lease 或真实 adapter 操作。本文件不改变任何解除条件（[FX2] 第 6 节）。
- **批准卡片（S8-ORC-01）：** S9 只用了一张，用在 RES-19 删除动作被真实拦截之后，对同一动作原样重试，理由原文是该次拦截的（AS:2428；AR 第 5 节；QR 第 1 节第 12 项）。**合规**，不立 ID。

## 1. 需要你拍板的项（Human 决定）

- **G-1（R2S9-01 Minor、R2S9-02 Note、S9-Q-03 Info：CHANGELOG 更正的载体，须在任何 tag / Release 之前完成）：**
  - 事实：
    - **版本表述（R2S9-01）：** CL:16 写“`kos.*` extension 版本均为 `1.0-proposed`”。实际上 WR:28–29 规定规范值是 `"1.0"`，`"1.0-proposed"` 只用于合同发布前的试点记录，只能以 `--accept-proposed` 只读读取，并标 `non_authoritative`。另有三处佐证：6 个 schema 的 `description` 都写 “"1.0" is the supported contract version”，`version` 枚举为 `["1.0", "1.0-proposed"]`；KC 的 `--apply` 从不接受 `"1.0-proposed"`（KC:18，AR 引）；S8 模板骨架写的是 `"1.0"`。CL:33 单独看是准确的，但与 CL:16 连读，会让读者以为只有 `1.0-proposed`。这个错误让 adopter 的输出更保守，不构成放宽（AR 第 12 节）。
    - **已知限制的指针（R2S9-02、S9-Q-03 (1)）：** CL:28–29 指向 WR 第七节，但该表自 S7 起没有改动：FIX1-Q-01 行本身不准确（S7-Q-01）；没有 R2S7-01；也没有 R2S8-01（模板骨架 `pr_ref.number: null`）。
    - **CI 措辞（S9-Q-03 (2)）：** CL:27 写“`tests.yml` 的 action 以 commit SHA 固定，加 `actions/setup-python`”，读起来像修改了既有 workflow。实际上 `v0.9.0` 中没有 `.github/workflows/tests.yml`：它由 `5dba7c3`（R1 #14）新增，S1 再按 SHA 固定。
    - **起草时核对：现有 R2 步骤都改不了 CL。**
      - **S10 的允许文件不含 CL：** P:146 S10 行的文件列只有 `docs/reviews/`、`docs/authorizations/`、`docs/assignments/KOS-WORKSPACE-001.md`（另加 W）。
      - **R2 AUTH 不覆盖 S10 改 CL：** R2A:21 的 scope 虽然有一项“CHANGELOG Unreleased entry”，但写明“sub-steps S1-S9 limited to the files listed per sub-step”。S10 不在 S1–S9 条款内，它的授权来源是“Human 对 R2 收尾的确认”（P:146；P:611 D-2）。
      - **record-only PR 只改 W**（P:124、P:274）。
      - **FIX-2 明确排除 CL**（[FX2]:176 scope (8)、[FX2]:209）。
      - **X7 不要求更正：** X7（P:456–457）只要求“CHANGELOG 有 `Unreleased` 条目，无 tag、无 Release”，现已满足。
      - **扩范围只能新立：** 按 Decision 2（S2 处置），任何扩范围只能走新 Decision + AUTH，不得用补充条款。
    - **报告间不一致（不计 ID）：** QR 第 2.10 节把“6 个 schema 的 extension 版本都是 `1.0-proposed`”打了 ✓，与 AR 的 R2S9-01 相反。按上面的 WR:28–29 与 schema 原文，AR 正确。建议 Quality lane 在下一份报告（FIX-2 合并后复核）中自注一句；已落库的字节不改。
  - **拟请你决定（默认）：** 载体为**一份新的小 Decision + AUTH（只改 CHANGELOG），在 S10 PR 中执行，不另开分支**：
    - **起草时机与效力：** Orchestrator 在 FIX-2 合并、FIX-2 的 finding 处置完、S10 开始之前，起草 `PD-KOS-WORKSPACE-001-R2-CL-FIX` 与 `AUTH-KOS-WORKSPACE-001-R2-CL-FIX`，另行交你逐字确认。选在这个时机，是为了让已知限制的指针按 FIX-2 的实际结果写。**本文件不授权它。**
    - **scope（只限 CL 的 `## Unreleased` 条目，CL:6–33）：**
      - (1) CL:16 改为“extension 规范版本为 `1.0`；`1.0-proposed` 只是合同发布前试点记录的值，只能经 `--accept-proposed` 只读读取（KOS3418，non_authoritative），`kos-cleanup --apply` 不接受”；CL:33 作同方向澄清。
      - (2) CL:27 改为“新增 `.github/workflows/tests.yml`（相对 `v0.9.0` 为新文件；action 以 commit SHA 固定，含 `actions/setup-python`，Python 3.10 / 3.12）”。
      - (3) CL:23–29 的已知限制改为“以 FIX-2 合并后的 WR 第七节为准”，并点名 FIX-2 未修复的项（包括 X-1 / X-3 为“否”留下的 R2S5-04、R2S6-01 Profile 部分与 receipt 字段；R2S8-01 若 FIX-2 未修也列入）；两项禁令的写法不变；只写 FIX-2 合并证据支持的修复。
      - 不改 `VERSION`，不 tag、不 Release；不改 `README.md` 或任何其他文件，D-7 另见第 7 节。
    - **S10 Entry 增加**“该 Decision + AUTH 已确认”。S10 PR 中 CL 的 diff 由提出方 lane 核对：AR 核 R2S9-01 / 02，QR 核 S9-Q-03，按 P:471–473 的记录类条件，以 diff / hash 核对。注意：更正后的 CL 不在 R-b 的冻结输入（R2 最终 `main` commit）中，R-b 只在核对清单中列出这三项。你若要求 R-b 直接看到更正后的 CL，请选备选 (i)。
    - **完成之前**，CL 的这几处是已知的发布说明不准确；**任何 tag / Release 都必须先完成这项更正**（tag / Release 本身另需授权）。
    - 不增加台账行（S10 分支本来就要开），G-3 的预算不变。**FIX-2 不得修改 CL。**
  - 备选：见第 7 节（(i) 在 FIX-2 与 R-b 之间单开只改 CL 的子步骤 PR；(ii) R2 内不修，留给发布准备）。

- **G-2（R2S9-05 Note、S9-Q-01 Info：“首提交登记”与 `pr_ref.number ≥ 1` 的结构性冲突；以及 PR #29 上的机器人评论）：**
  - 事实：
    - **两条规则的字面：** P:514 写“T0 登记，含 `pr_ref`”。P:268–270 的 T0 只要求分支行出现在第一个推送提交中，同一 PR 内可把 `created_at` 一次更正为平台时刻。schema `kos-resource-ledger-v1`:267–276 要求 `pr_ref` 的四个键都在，且 `number` 为 ≥ 1 的整数。
    - **为什么首提交做不到：** PR 编号要在首推之后才有：PR #29 创建于 12:14:51，晚于首推 12:14:38；PR #30 创建于 12:34:16，晚于分支创建 12:34:15。所以首提交不可能合法地带编号，`--consistency` 在每一步的首提交上都必然报 KOS3102 `row_unresolved_field`，exit 1。
    - **已再现 4 次：** S7、S8、S9（`0220d44`），以及 FIX-2（`6455a22` 的 RES-21；已预先披露，`3cbb8eb` 已补 `pr_ref` `{30, null, null}`，并更正为 `platform_event` 12:34:15）。
    - **真正的首提交不变量**是 `registered_in_first_commit`（V-L01-26；QR 第 2.6 节复跑为 true）。
    - **工具侧：** [FX2] scope (5) 把 KLC 限定为“`--registration --branch` 只报不拦”分支内的 `created_at` 改写，`--consistency` 不在其内，而且 FIX-2 只许收窄、不许放宽。把首提交的 KOS3102 降级等于放宽阻断诊断，**不在 FIX-2 已确认的 scope 内**。
    - **机器人评论：** `chatgpt-codex-connector[bot]` 的 review `5404317799` / 评论 `4176129474`（2026-10-04 12:21:08 +08:00，`0220d44` 上 AS 原行 443），大意为“[S8D]:125 要求 RES-20 在首提交中带 `pr_ref.number`”。[S8D]:125 的原文是“在 S9 PR 第一个推送提交中登记为 RES-20（T0，**PR 内**写 `pr_ref.number`……）”，机器人读错了。起草时 GET PR #29：只有这 1 条 review 评论、1 个 review、0 条 issue 评论，所以“`0220d44` 上的 P1”就是这一条。更早的 S8 P1（PR #28，review `5401274224`，评论 `4173580345`，对 `e0a7dd8`）已由 [S8D] 第 2 节处置。
  - **拟请你决定（默认）：**
    - **长期解释**（在 FIX-2 PR 的 History 中只追加，不改 P / WR / schema 的字节，也不放宽）：“P:514 的‘T0 登记，含 `pr_ref`’在同一 PR 内即满足。具体是：分支行在该分支第一个推送提交中登记，判据为 `registered_in_first_commit`（V-L01-26）；PR 创建后的下一个提交写入 `pr_ref`（`number` 为该 PR 编号，`head_sha` / `merge_commit` 为 `null`，`merge_authorization_ref` 写定），并与 T0 平台时刻更正放在同一提交中；此后两者都不再改。首提交上的 KOS3102（`$.rows[<该行>].pr_ref`）是预期，须在首提交的 History 中预先披露，并须在该 PR 的任何分支删除与 merge 之前消除（`--consistency` exit 0）。超出这一形态的（第二个提交仍缺，或改写超过一次）仍是偏差。”
    - **适用范围：** RES-21（FIX-2，已按此做）、S10 分支，以及可能的 F-6 分支。
    - **机器人评论 `4176129474`：** 记为**实质无效**（误读 [S8D]:125）。机器人不是 required lane，**默认不在 GitHub 上回复**，只在 FIX-2 PR 的 History 中记一句处置，不立 ID。
    - **工具侧：** 不交给 FIX-2；在 `--consistency` 中区分“首提交待 PR 编号”与真正的缺失，留到 **R5** 再议，不得以放宽 schema 来解决。在此之前，继续沿用“预先披露、下一提交消除”。
  - 备选：见第 7 节（只记为已知限制、不作解释；或你要求在 GitHub 上回复，附草稿）。

- **G-3（S9-Q-06 Info：分支删除 AUTH 有界类别的行数预算）：**
  - 事实：
    - **计数口径：** BDA:33 的有界类别为 `kind: branch`、`release_trigger: pr_merge`、owner `KOS-WORKSPACE-001/executor`、前缀 `kos-workspace-001/r2-`（含 `r2-rec-`），`max_rows` 15。KW:1573–1577 统计的是台账中**全部**符合该前缀、owner 与 trigger 的分支行，**不论 state**（已 `released` 的行也计入）。
    - **超限的后果：** `in_class` 要求计数 ≤ 15。一旦登记第 16 行，**该类别所有行的谓词 1 都会失败**，之后的每一次删除都会 fail-closed，包括 S10 删除 RES-21。
    - **S10 分支也计入：** 它按 P:116 必须命名为 `kos-workspace-001/r2-s10-<slug>`，虽然不在 BDA 的删除覆盖内（BDA:19、BDA:61；T4），仍计入行数。
    - **当前计数：** `19f61e2` 上为 12 行（RES-9..20，起草时复算）；加上 FIX-2 分支第一个推送提交中登记的 RES-21，为 13 行。
  - **拟请你决定（默认）：** 明确预算如下，在 FIX-2 PR 的 History 与 S10 第一个提交中各写一次：

    | 行 | 用途 | 状态 |
    |---|---|---|
    | 1–12 | RES-9..20 | 已用 |
    | 13 | RES-21 FIX-2 | 已用 |
    | 14 | S10 分支 | 预留 |
    | 15 | 至多一个 F-6 record-only 分支（`kos-workspace-001/r2-rec-2-<slug>`） | 预留，只在 T3 有风险时使用 |

    - **用满即停：** 预算用满后（15 / 15），R2 内不得再在该前缀下开任何分支：没有 FIX-3，没有单独的 CL PR（G-1 备选 (i) 因此与 F-6 互斥），也没有第二个 record-only PR。确有需要时先停下来请你决定：另立 Decision + 带新有界类别的分支删除 AUTH，或让该行保持如实的 `live`，交下一阶段的授权处理（D-1 (C)）。**任何情况下都不得登记第 16 行。**
    - **若需要 F-6（15 / 15）：**
      - F-6 分支登记为 **RES-22**，跳过 RES-21，因为它已在 FIX-2 分支上使用；F-6 只改 W，按 `#M-REC` 合并，其 merge 同样要求本文件已确认。
      - F-6 的 reconcile 若在 `main` 上看到 FIX-2 分支，报 `unregistered`，并注明它已在 FIX-2 分支第一个推送提交 `6455a22` 中登记为 RES-21；F-6 不重复登记。
      - F-6 合并时保留 RES-22，不删除 RES-20（沿用 REC-1 先例，AS:1816）。
      - FIX-2 先把 `origin/main` 并入 FIX-2 分支（普通推送，不 rebase、不 force），再按 T1 **依次删除 RES-20（before = `386e98e…`）与 RES-22（before = F-6 最终 head）**。
      - 若 RES-20 在 F-6 开出之前已被删除，RES-20 的写回（T2）随 F-6 进入 `main`。
      - 之后 S10 为第 15 行，S10 删除 RES-21 时谓词 1 仍满足（15 ≤ 15）。BDA 在 S10 删除 RES-21 时标 `consumed`（[FX2]:22）。
  - 备选：见第 7 节（现在就另立带新有界类别的分支删除 AUTH，恢复余量）。

## 2. 直接处置（已定，由 FIX-2 PR 的记录只追加执行；FIX-2 PR 之前若有 F-6，则由 F-6 执行）
W 与 SUPP-1 第 5、6 项都允许这些记录，FIX-2 的 scope (8) 也包含它们。下列各项中，PR #30 已有部分提前追加，并注明“处置待 Human”。本文件确认后，这些追加就算该项的落实，准确性由 FIX-2 合并后的两条 lane 核对；本文件只观察到这些提交，未作复核。
- **R2S9-03（Note）：S9 记录写“FIX-2 尚未经 Human 确认”（AS:2359、AS:508）：** fix（只追加）。要求是：落库你 12:10 的原话与 [FX2] 原字节；写明放置 (a)、RES-20 改由 FIX-2 删除；同步 Next handoff、`current_phase` 与 Stage dependencies。PR #30 的 `6455a22` 已追加 12:10 条目并同步了 Current Status。规则：在确认之后才提交的记录，提交前先核对确认状态。
- **R2S9-04（Note）与 S9-Q-02（Info），记录准确性：** fix（只追加）：
  - AS:2338 引用的 L2247 / L2268 是 `e35d9fe` 上的行号，在 `19f61e2` 上对应 **AS:2271 / AS:2292**（起草时复核：AS:2247 现为 RES-18 谓词，AS:2268 现为 TS 说明）。PR #30 的 `3cbb8eb` 已追加更正，并注明本分支上还会继续下移。规则：跨提交引用行号时一律注明提交。
  - 删除前第一次辅助 `--branch-delete-check`（12:16:08，KOS3414，exit 2）的原始输出被 12:16:14–17 的第二次运行覆盖（`res19/bdc-pre.json` / `.err`），覆盖这件事也没有披露。补一句披露：QR 已复现（第 2.11 节第 2 项），结论成立；权威依据 `pre.py` 的 P1–P6 全部 PASS，不受影响。规则：每次辅助运行用不同的文件名（`-run1` / `-run2`），失败的运行也保留原文。
- **S9-Q-05（Info）与 R2S9-06（Note），合并后的固有滞后与承接清单：** fix，并入第 4、6 节。S9 的 check 补记、RES-20 的 `pr_ref` 与状态同步已在 `6455a22` 中追加。
- **S9-Q-04（Info，Quality lane 自查）：** 落库的 Quality S8 报告有 4 行只含空白的空行，落库字节**不改**。236 → 243 与 fixture 笔误已在 [S8D] 中注明，不计 ID。fix 在 Quality 一侧：交付前自查 `grep -n '[[:space:]]$'` 为 0。两份 S9 报告已是 0。
- **QR 下一步条件 1（“FIX-2 须等 Human 逐字确认”）：** **已满足**。你在 2026-10-04 12:10 +08:00 逐字确认了 [FX2]（sha256 `da5eb824…77f3442`），原话与原字节已在 `6455a22` 中落库。QR 写“本 lane 尚未看到这项确认”，在它的核验时刻是如实的。
- **QR 对自己 S8 计数的更正（236 → 243）：** 与 [S8D] 第 3 节一致，不计 ID。

## 3. 处置后的 open 计数
- 本处置新增 12 个 ID：Architecture 6 个（R2S9-01..06：Minor 1、Note 5），Quality 6 个（S9-Q-01..06：Info 6）。本轮**没有** Orchestrator 披露的 ID：唯一一张批准卡片合规（第 0 节）。
- **计数核对：** 基数 243 来自 [S8D] 第 3 节（229 + 14），AR 第 11 节与 QR 第 2.9 节都独立复核过（QR 并把自己原写的 236 更正为 243）。两份 S9 报告各 6 个 ID，起草时逐个核对，没有重复，也不与旧 ID 重名。PR #29 的机器人 P1、PR #30 的机器人 P2（第 7 节）不是 required lane，不计；QR 第 2.10 节与 R2S9-01 的不一致已含在 R2S9-01 中，不计。因此为 **243 + 12 = 255**，与 PR #30 `3cbb8eb` 自记的“255 个 ID，open 12”一致。
- 去向（按默认）：
  - 载体裁定（新的小 Decision + AUTH，在 S10 PR 中执行；须先于任何 tag / Release）3 项：R2S9-01、R2S9-02、S9-Q-03；
  - 长期解释 + 已知限制（工具侧 R5；D-13 (a)）2 项：R2S9-05、S9-Q-01；
  - 预算裁定（D-13 (a)）1 项：S9-Q-06；
  - fix（FIX-2 PR 的记录只追加，或 Quality 的流程）6 项：R2S9-03、R2S9-04、R2S9-06、S9-Q-02、S9-Q-04、S9-Q-05。
- 计数为 243 + 12 = **255**，确认后 **open = 0**。

| ID | 严重度 | 摘要 | 处置 | 落点 |
|---|---|---|---|---|
| R2S9-01 | Minor | CL:16 称 `kos.*` extension 版本“均为 `1.0-proposed`”，规范值实为 `"1.0"`（WR:28–29）；R2 内没有能改 CL 的步骤 | 载体裁定 | G-1：新的 CL-only Decision + AUTH，在 S10 PR 中执行；之前为已知不准确；须先于任何 tag / Release；FIX-2 不改 CL |
| R2S9-02 | Note | CL 已知限制的指针不完整（WR 第七节已过时；R2S7-01、R2S8-01 未列） | 载体裁定 | 同 R2S9-01（按 FIX-2 合并后的 WR 第七节刷新） |
| R2S9-03 | Note | S9 记录仍写 FIX-2 未确认；Next handoff 未反映放置与 RES-20 的处理 | fix | 第 2 节；PR #30 `6455a22` 已追加 |
| R2S9-04 | Note | AS:2338 的行号失效（应为 AS:2271 / AS:2292）；KOS3414 那次运行的输出未保存 | fix | 第 2 节；行号更正已在 `3cbb8eb` 中追加 |
| R2S9-05 | Note | P:514“T0 登记含 `pr_ref`”与首提交做法冲突；机器人 P1 待处置 | 长期解释 + 已知限制（D-13 (a)） | G-2：同 PR 内满足的解释；机器人 P1 实质无效、不回复；工具侧 R5 |
| R2S9-06 | Note | 下一步承接清单 | fix | 第 4、6 节 |
| S9-Q-01 | Info | 首提交 KOS3102 的结构性冲突（已 3 次再现，FIX-2 为第 4 次） | 长期解释 + 已知限制（D-13 (a)） | 同 R2S9-05 |
| S9-Q-02 | Info | 第一次辅助 `--branch-delete-check` 的原文被覆盖，未披露 | fix | 第 2 节；今后用不同文件名 |
| S9-Q-03 | Info | CL 已知限制的指针不含模板项；CI 一行的措辞像是修改既有 workflow | 载体裁定 | 同 R2S9-01；列入 R-b 核对清单 |
| S9-Q-04 | Info（Quality 自查） | 落库的 Quality S8 报告有 4 行空白空行 | fix（流程） | Quality 交付前自查；落库字节不改 |
| S9-Q-05 | Info | 合并后状态与 RES-20 `pr_ref` 滞后 | fix | 第 4、6 节；`6455a22` 已追加 |
| S9-Q-06 | Info | 有界类别已用 12 / 15，FIX-2 加 S10 后为 14 / 15 | 预算裁定（D-13 (a)） | G-3：14 为 S10，15 至多留给一个 F-6，不得有第 16 行 |

## 4. 下一步须满足（两份报告合并；FIX-2 PR #30，以及可能的 F-6）
1. **落库：** 两份 S9 报告与本文件按原字节落库（SUPP-1 第 6 项；[FX2] scope (8)），用 `cmp` 核对；review 索引与处置记录只追加（“§6 追加 12”）；History 记下你对本文件的原话。若 F-6 先合并：F-6 只改 W，只在 History 中记原话；原字节落库仍由 FIX-2 PR 做。
2. **补记 S9 的 check 与 merge，保存 GET 原文：**
   - `0220d44`：run `37176443479`（3.10 `111359923750`、3.12 `111359923837`），GitGuardian `111359926027`；
   - `56ed6b0`：run `37176608767`（3.10 `111360416298`、3.12 `111360416158`），GitGuardian `111360424438`；
   - `f406470`：run `37176686569`（3.10 `111360650259`、3.12 `111360650101`），GitGuardian `111360640657`；
   - `386e98e`（最终 head）：run **`37176858726`**（3.10 `111361167810`、3.12 `111361167732`，12:23:20–12:24:13），GitGuardian `111361161378`；
   - squash `19f61e2`（12:24:40，单 parent `e35d9fe`），`--match-head-commit 386e98e…`，未带 `--delete-branch`；merge 命令输出 box `/workspace/kw001/s9-work/merge.log`（12:24:38–12:24:41，exit 0）；
   - main push run **`37176920285`**（3.10 `111361358421`、3.12 `111361358271`，12:24:43–12:25:35）；
   - 最终 head 本地复跑：box `tests-final-<v>.log`，head `386e98e`、`dirty=0`，12:23:20 开始，3.10.21 / 3.12.14 / 3.13.5 各 `Ran 304 tests` OK；
   - 第二次环境检查 `env/envcheck-2.log`（12:25:22；root 5、box 用户 59；apt / dpkg mtime 2026-10-01 17:58:16）。
   - 时间均换算为 +08:00。`6455a22` 中已追加的项不重复写，只核对。
3. **RES-20 `pr_ref`：** `{number: 29, head_sha: 386e98e4e05bd48290fcea6ca89bfc5212e5add9, merge_commit: 19f61e25429f234c40819da3a939f27419d3afe5, merge_authorization_ref: PD-KOS-WORKSPACE-001-PHASE-R2#M-S1..S9}`。来源只用平台 GET 原文：pulls/29、activity `45389312463`（creation，after `0220d44`）与 `45389690157`（push `f406470 → 386e98e`）、branches GET，且 GET 时刻早于写入它的提交。`6455a22` 已写入，GET 时刻 12:27:57–12:28:03，早于提交 12:33:47。
4. **RES-20 的 T1 删除：** 见第 6 节。
5. **RES-21：** 已在第一个推送提交 `6455a22` 中登记（`executor_clock` 12:27:22，无 `pr_ref`，KOS3102 预先披露）；`3cbb8eb` 已一次性更正为 `platform_event` 12:34:15（activity `45390167336`），并写入 `pr_ref` `{30, null, null}`。此后两者都不再改（G-2）；任何删除或 merge 之前，`--consistency` 须 exit 0。
6. **环境清单：** 从 **2026-10-04 12:25:22** 起算，到下一次 merge 时刻为止；root 与 box 用户分列，输出不截断，apt / dpkg 日志 mtime 单列。不安装、不建 worktree；所有 Python 带 `-B` 与 `PYTHONDONTWRITEBYTECODE=1`；本地测试代码树放在可执行目录，`TMPDIR` 指向 tmpfs，日志首行打印 Python 版本与 `TMPDIR`。
7. **测试：** 在最终 head 上跑 3 个解释器，日志写明 head 与 `dirty=0`；每个提交单独推送并有 CI，或在 History 中预先声明合并推送；辅助运行的原文全部保留，用不同文件名（S9-Q-02）；变异证明按 [FX2] 第 7 节。
8. **T3 与 F-6：** T3 期限 **2026-10-05 12:24:40 +08:00**，覆盖 RES-1..21 与新行；赶不上时，至迟 **2026-10-05 08:24:40 +08:00** 开 F-6 record-only PR（按 G-3），不再等你的下一次确认；该 PR 的 merge 同样要求本文件已确认。
9. **`--registration` 与 `--reconcile`：** 显式传 `--default-branch origin/main`；分支内的 T0 更正按 [F1D] G-5 人工报告。
10. **禁令持续有效：** 不对任何真实路径（含 RES-1）运行 `kos_cleanup --apply`；不做任何真实 lease 或 adapter 操作。解除条件按 [FX2] 第 6 节，FIX-2 PR 在 History 与 WR 第七节逐项写明满足与否。
11. **批准卡片：** 只在对确切动作发生真实拦截之后，以该次拦截的理由原文重试（S8-ORC-01）。
12. **R-b：** 冻结输入为 R2 最终 `main` commit（含 FIX-2）及其相对 `d68d1d6da54c25878b719431c0b487104769337a` 的 diff（P:469）。核对清单另加：
    - S9-Q-03 / R2S9-01 / R2S9-02：CL:16、CL:27、CL:28–29、CL:33；按 G-1 默认，更正在 S10 PR 中落地，由提出方 lane 以 diff 核对；
    - D-7：`README.md` 一行索引未交付；`docs/project-adaptation.md` 第 39–41 行，X-2 为“否”，仍待处理；
    - G-2 的解释与 G-3 的预算记录。
13. **FIX-2 范围不变：** 不改 `CHANGELOG.md`、`README.md`、`docs/project-adaptation.md`（[FX2] scope (8)）；本文件不给 FIX-2 增加任何 scope。
14. **open 计数：** 每次 merge 前，255 + N 个 ID 中 open 为 0（§7.4 第 9 项），清单记入该 PR 的 History；G-2 的机器人评论处置与长期解释记入 FIX-2 PR 的 History。

## 5. FIX-2 的门与 S10 Entry（本文件确认后生效）
- 本文件确认后，255 个 ID 的 open 为 0，[FX2] 的“open 为 0”这一门对 RES-20 的 T1 删除即告满足。FIX-2 的 merge 还须满足 [FX2] 第 7 节、§3.1 的全部条件，以及届时新出现的、来自 required lane 的 ID 全部处置。
- S10 Entry 按 [FX2]:121 为“S9 与 FIX-2 已合并，且 FIX-2 的 finding 已处置”，P:146 另要求“R-b 结论 ≥ Pass with conditions 且条件已处置”；按 G-1 默认再加“CL-FIX Decision + AUTH 已确认”。phase doc 字节不改。

## 6. 分支处理
- **RES-20（`kos-workspace-001/r2-s9-changelog`）：**
  - **时点：** 在 FIX-2 PR #30 中按 T1 删除，前提是：首推 `6455a22` 全绿（已满足：run `37177391691`、GitGuardian `111362759214`）；本文件已确认（open 0）；删除时 PR #30 当前 head 的全部 check 为 success（T1“全部 check 绿”）。
  - **核对与执行：** 按 §4.2 谓词 1–6 做 §7.4 人工核对，这是权威依据；`--branch-delete-check` 只作辅助，原文分文件保存。用 `git push origin --delete refs/heads/kos-workspace-001/r2-s9-changelog` 删除，不带 force；核对 activity `before` = `386e98e4e05bd48290fcea6ca89bfc5212e5add9`，删除后 branches GET 为 404。
  - **写回：** 24 小时内写回（`released`，`method: receipt`），并注明 RES-20 的 T0 更正（`executor_clock` 12:09:16 → `platform_event` 12:14:38，activity `45389312463`）。
  - **授权：** `AUTH-KOS-WORKSPACE-001-R2-BRANCH-DELETE`（有界类别，`merge_authorizations` 含 `#M-S1..S9`）与你 12:10 的原话；本文件不增加授权。
  - **建议：** T2 自删除时刻起算 24 小时。FIX-2 自己的计划（`6455a22` History）是在门满足后、合并前核对时才删除。删除时点宜放在 FIX-2 预计 24 小时内能合并的时候；若删除后 FIX-2 赶不上 T2，写回改由 F-6 record-only PR 进入 `main`。
- **RES-21（FIX-2 分支）：** 合并时保留，由 S10 按 T1 删除并写回；BDA 在那次删除时标 `consumed`。
- **F-6 分支（如需要）：** 按 G-3：登记为 RES-22，只改 W，合并时保留，由 FIX-2 PR 在 RES-20 之后按 T1 删除。
- **S10 分支：** 在第一个推送提交中登记（T0，按 G-2 的解释写 `pr_ref`），为有界类别的第 14 行（若有 F-6，则为第 15 行）；不在 BDA 的删除覆盖内（T4）。
- **禁令不受本节影响：** 两项禁令持续有效。

## 7. 你的选择
- **默认：** 全部按推荐（G-1..G-3 的默认；第 2 节直接处置）。
- **G-1 的备选：**
  - (i) **单独的 CL-only 子步骤 PR**：分支如 `kos-workspace-001/r2-fix-3-changelog`，插在 FIX-2 合并与 R-b 之间，另立 Decision + AUTH；merge 按该 Decision 声明的 `#M-S1..S9`，与 FIX-2 相同。好处是 R-b 的冻结输入里就有更正后的 CL；代价是多一个 PR、一轮复核和一行台账：12 + FIX-2 + CL + S10 = 15 / 15，**F-6 就没有余量了**。所以只有确定不需要 F-6 时才可选；已经开过 F-6 时不可选。
  - (ii) **R2 内不修**：记为已知限制，R2 带着现有 CL 收尾；将来任何发布 Decision 都须先更正 CL，作为硬性前提。代价是不准确的文字会在 `main` 上留更久。
  - 不可选：并入 FIX-2（[FX2] 排除 CL，已确认的文本不改）；只靠 S10 的收尾确认，不立新 Decision + AUTH（违反 Decision 2）。
- **G-2 的备选：**
  - (i) 不作长期解释，每一步的首提交 KOS3102 都记为已知限制或偏差；
  - (ii) **你要求在 GitHub 上回复机器人评论 `4176129474`**：这是对外动作，须你另外明示“在 PR #29 评论 4176129474 下以我的名义回复以下原文”，Orchestrator 才会发。草稿（英文）：“Not applicable. The confirmed rule (2341 disposition:125) requires RES-20 to be registered in the first pushed commit and `pr_ref.number` to be written within the PR. The PR number did not exist before the first push (branch 12:14:38, PR #29 12:14:51 +08:00). KOS3102 was pre-disclosed and cleared in 56ed6b0 (`--consistency` exit 0); `registered_in_first_commit` is true. No change needed.”
  - (iii) 工具侧交给 FIX-2：要出 [FX2] 的新版本，而且属于放宽，不推荐。
- **G-3 的备选：** 现在就另立 Decision 和带新有界类别的分支删除 AUTH，恢复余量。代价是多一份 Decision + AUTH 与复核；只有预计 F-6 之外还要再开分支时才值得。
- **计数的备选：** 若你要把 QR 第 2.10 节与 R2S9-01 的不一致单列为一个 ID（例如 S9-ORC-01，流程 / 报告准确性），总数为 **256**，处置为“Quality 在下一份报告中自注，落库字节不改”。
- **D-7：** 继续在 Residuals 与 R-b 核对清单中跟踪。你若要在 R2 内交付，可以逐字写明“确认 D-7：`README.md` 一行索引（原文……）与 / 或 `docs/project-adaptation.md` 按 [FX2] X-2 原文修改”，Orchestrator 就把它并入 G-1 的同一份新 Decision + AUTH（S10 PR），不另开分支。默认不并入。
- **范围外、知悉即可（不计 ID）：** PR #30 上已有机器人 P2（review `5404353027`，评论 `4176164453`，12:38:20，对 `6455a22` 的 AS 原行 2446）。它指出 History 标题把“FIX-2 开始”写在 12:10，而 S9 合并于 12:24:40、FIX-2 分支创建于 12:27:22。这属于 FIX-2 的记录，建议 FIX-2 只追加一句澄清（12:10 是确认时刻，执行在 S9 合并之后的 12:27:22 开始），并由 FIX-2 合并后的复核判断；默认同样不在 GitHub 上回复。
- 其他任一项要改：直接写出修改后的原文，另出新版本重算 sha256。
