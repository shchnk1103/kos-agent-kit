# KOS-WORKSPACE-001 R2 R-b（Exit 审阅）findings 处置（供 Human 逐字确认）

**基线：** R-b 的冻结输入为 `main` `303e4399e628e7bef7131211effa220703cf3269`，即 F-6 / REC-2 PR #31 的 squash（单 parent `fe6cb9a8fcb2cb9233b65d58a0a58a3544e142c4`，tree 与 #31 最终 head `cd57f149666ecc48017fb884b936cd8d06678b5f` 相同）。#31 于 2026-10-08 10:27:50 +08:00 合并，依据是你 10:27 的授权（`#M-REC`，保留 RES-21 / RES-22 由 S10 删除）。范围是 R2 相对 `d68d1d6da54c25878b719431c0b487104769337a` 的全量 diff（PR #17–#31，共 15 个 squash）。
- **R-b 指派：** 你在 2026-10-08 14:20 +08:00 逐字指示：“按 FIX-2 处置 G-2 指派 Architecture 与 Quality 两条 lane 做 R-b：冻结输入 main 303e4399e628e7bef7131211effa220703cf3269，只读，范围为 R2 相对 d68d1d6 的全量 diff，核对清单按 G-2。”
- **起草时只读 GET（2026-10-08 14:43 +08:00）：** `main` 仍为 `303e439`；远端分支只有 `main`、RES-21（`kos-workspace-001/r2-fix-2-carried-batch` @ `76bac97`）与 RES-22（`kos-workspace-001/r2-rec-2-fix2-t3` @ `cd57f14`）；没有打开的 PR。

**两份 R-b 报告（本文件绑定其字节；在 S10 PR 中逐字节落库，见 G-5）：**
- Architecture：Pass with conditions，无 Blocker；Minor 5（R2Rb-01..05），Note 5（R2Rb-06..10）；条件 1–7。`/workspace/kos-ws-001-review/R2-Rb-verification-architecture.md`，31051 字节，sha256 `425e036a22e296f52932a81e5d0f6cddfa2d6143011b9f2e57f96902d0db2be8`。
- Quality：Pass with conditions，无 Blocker；Low 3（Rb-Q-01..03），Info 4（Rb-Q-04..07）；条件 C-1..C-6。`/workspace/kos-ws-001-review/R2-Rb-verification-quality.md`，36117 字节，sha256 `5d7670d638dc55abc08eb4924aff9b30aaecf3e00b78b35e446434fd5a0ca8a3`。
- 起草开始时（2026-10-08 14:42 +08:00）复算，两份的 sha256 均与指派中给出的值一致；行尾空白行数均为 0。

**缩写：**
- **处置文本与草案：**
  - [F2D] = FIX-2 findings 处置 `2026-10-04-1705-FIX2-findings-disposition.md`（40799 字节，sha256 `4c1c51116c13d1d63bfae0df307e711430bc2a8b9b44320ea43f37ad84f9a316`，Human 2026-10-08 10:21 +08:00 确认，G-1..G-7 全部按默认）；
  - [S9D] = S9 findings 处置（sha256 `245b170a…b148f5`）；
  - [S8D] = S8 findings 处置 `2026-10-03-2341-S8-findings-disposition.md`；
  - [T5] = T5 破限处置（sha256 `aa48030d…7d366`）；
  - [S10D] = S10 执行草案 `2026-10-08-1418-S10-execution-draft.md`（33547 字节，sha256 `85b57d63c2bb5a9fb4fad4bdc3fc4f15ea6ebeba8dd45bd689f7d3bc9056b972`，未确认）；
  - [CLD] = CL-FIX Decision + AUTH 草案 `2026-10-08-1418-CL-FIX-decision-auth-draft.md`（21156 字节，sha256 `f8ee2db74f53f41ef5bb4f22de458a5c5a704468040e12812983890a99b09f8e`，未确认）。
- **报告：** AR / QR = 上述 Architecture / Quality R-b 报告。
- **仓库文件与记录：**
  - P = `docs/design/kos-workspace-001-phase-R2.md`（sha256 `7e46d441…5b55`，R2 内不改）；
  - AS = `docs/assignments/KOS-WORKSPACE-001.md`；EV = `docs/evidence/KOS-WORKSPACE-001-R2-implementation.md`；
  - PD-R2 = `docs/product-decisions/KOS-WORKSPACE-001-phase-R2-approval.md`；
  - CL = `CHANGELOG.md`；WR / PL = `ops/workspace-resources.md` / `ops/planning-lifecycle.md`；
  - DS / IDX = R1 处置记录 / review 索引；
  - BDA = `AUTH-KOS-WORKSPACE-001-R2-BRANCH-DELETE`；R2A = `AUTH-KOS-WORKSPACE-001-R2`。
- 行号除另注外以 `303e439` 为准。

**确认方式：** 回复中逐字写出“确认 R-b findings 处置 `2026-10-08-1450-Rb-findings-disposition.md`，sha256 `<本文件完整 sha256>`”。确认时间以聊天时间戳为准，记为 +08:00。不另写即按各节默认（第 7 节）。任一项要改，直接写出修改后的原文，另出新版本重算 sha256。第 4 节（下一步条件）、第 5 节（S10 Entry 与草案修订）与第 6 节（分支处理）只在你确认本文件后生效。**本文件不签发、不消费任何 AUTH；不授权开分支、推送、merge、分支删除、对外回复或禁令解除；不确认 [S10D] 或 [CLD]（二者须按第 5 节出新版本后另行逐字确认）；不改变 [S9D]、[F2D] 的条款，G-2 明示修改 [F2D] G-4 的一句除外。**

---

## 0. 时限与先后（先读）
- **当前没有正在计时的 24h 期限。**
  - F-6 合并后的 T3 期限为 2026-10-09 10:27:50 +08:00，已由 run4 满足：10:29:25–10:29:40 在 `303e439` 上执行，reconcile 与 consistency 均 exit 0；`f6-work/sha256-run4.txt` 中三个文件的 sha256 起草时已复核。按 D-1b (i)（P:610），报告随 S10 落库。
  - RES-21 / RES-22 尚未删除，T2 未起算。
- **其他时点：**
  - `AUTH-KOS-WORKSPACE-001-R2-FIX-2` 的 `expires_at` 为 **2026-10-17T23:59:59+08:00**（AR 第 3 节）。S10 合并越晚，`main` 上它以“`active` 但已过期”状态存在的时间越长（[S10D] 第 3.6 节）。建议 S10 在此之前合并。
  - R2A 与 BDA 的 `expires_at` 均为 2026-12-31。
- **S10 Entry 的现状：**
  - E-1、E-2、E-5 已满足（[S10D] 第 0 节）。
  - E-3：两份 R-b 都是 Pass with conditions，确认本文件即完成条件的 M-03 处置。
  - E-4：CL-FIX Decision + AUTH 须在 [CLD] 新版本确认后才满足（第 5 节）。
  - S10 的 merge 另需你对 R2 收尾的确认（P:146；不在 D-2 条款内）。
- **D-13 (a) 适用。** R2Rb-04 / Rb-Q-03 指向 phase doc 的 X6（P:454）；R2Rb-05 / Rb-Q-07 指向台账规则与 BDA 的有界类别。确认本文件之前，R2 AUTH 对后续全部 merge 为 `UNKNOWN`。眼下没有待合并的 PR。
- **两项禁令持续有效：** 不对任何真实路径（含 RES-1）运行 `kos_cleanup --apply`；不做任何真实 lease 或真实 adapter 操作。两份 R-b 都确认它们在代码、文档、测试中都没有解除（AR 第 9 节第 5 项；QR 1.5）。R2 内不解除（[F2D] G-6）。
- **报告间、报告内的出入（均不计 ID）：**
  - (1) **AR 表头的审阅时间写“14:21–15:40”**，但该文件 mtime 为 2026-10-08 14:35:12 +08:00，本文件起草时（14:4x）也还没到 15:40。应为笔误。落库字节不改，S10 History 注明以文件 mtime 为准。
  - (2) **预算的说法：** AR 第 7 节写“第 15 个名额留给 S10（RES-23）”，AS:2662 写“第 14 个名额留给 S10（RES-23）”。前者按登记先后计，后者按 [S9D] G-3 的名额分配计，计数同为 15 / 15，不矛盾（G-2）。
  - (3) **QR 第 6 节的流程自述：** 两个只读辅助脚本放在 noexec 的 tmpfs 上，以 `python3 -B <文件>` 运行。这是 lane 自身的流程事项，知悉即可。
  - (4) **QR 第 3 节的自述：** 一次 `--registration` 误传了本地分支名，得到 exit 2，原文已保留。属用法错误，知悉即可。
- **两份 R-b 的独立结论一致：**
  - `--timeliness`：按真实时间线运行 exit 1，唯一的阻止项是 PR #23 的 T3 逾期（T5-REC-1）。
  - `--size`：53005 字节，exit 1（KOS3103）。
  - 计数：255 + 15 = 270，open 0。
  - `fe6cb9a` 是 R2 中唯一带 `Co-authored-by: t <t@x>` 的提交（第 86 行）。

## 1. 需要你拍板的项（Human 决定）

- **G-1（R2Rb-04 Minor、Rb-Q-03 Low：X6 的读法）：**
  - 事实：
    - **X6 的字面要求**（P:454）是“V-L01-22 对 R2 实际时间线（`--timeliness`）退出 0”。
    - **两条 lane 各自汇编真实事件，结果相同：** 共 28 项检查（15 个 T3、13 个 T2），exit 1。唯一的阻止项是 KOS3106 `reconcile_overdue` `$events[pr_merge 23]`：PR #23 于 2026-10-01 15:39:30 合并，期限 2026-10-02 15:39:30，实际执行 2026-10-02 22:04:45（AR 第 11 节；QR 1.10）。
    - **能得到 exit 0 的办法都不可取：** 只有删去 PR #23 的合并事件，或只用 T5-REC-1 之后的事件，才会 exit 0。两者都会掩盖一次真实逾期。
    - **这次逾期已如实登记、处置并结案：** AS:1858–1868（“24h 规则违反”），AS:1918（T5-REC-1 resolved，随 PR #24 合并），EV:891 / :897，[T5]。
    - **P 的字节在 R2 内不改**，所以 X6 的字面与事实之间的冲突只能由你裁定，不能靠改设计解决。
  - **拟请你决定（默认）：** X6 按下面这段逐字裁定，作为 M-03 `accept`，由你作为 risk acceptor 作出（X4 的绑定方式见 G-6）。
    - 裁定原文：
      > “X6 的 `--timeliness` 以 R2 全部真实事件运行，不删除、不改写、不省略任何事件。若结果为 exit 1，且唯一的阻止项是 KOS3106 `reconcile_overdue`（PR #23 / T5-REC-1：期限 2026-10-02 15:39:30 +08:00，执行 2026-10-02 22:04:45 +08:00；已按 T5 登记、处置并 resolved），则 X6 视为满足。出现任何其他阻止项时，X6 不满足，S10 停止并报你。任何记录不得声称 `--timeliness` exit 0。”
    - **S10 的执行：**
      - 在写回提交 c3 中，以完整真实事件运行 `--timeliness`，`--as-of` 取运行时刻。事件包括 S10 自己对 RES-21 / RES-22 的删除；它们的写回合并时刻须在合并后补入。
      - 原始输入、输出与 sha256 记入 History，并逐字引用上面的裁定原文。
      - S10 合并后，执行方用含 S10 合并与写回的完整事件再跑一次。原文存 box 并记 sha256，随下一次记录事件落库。
  - 备选：见第 7 节（(i) X6 记为“不满足（附原因）”，R2 带一项未满足的 Exit 收尾；不可选：剔除事件）。

- **G-2（R2Rb-05 Minor、Rb-Q-07 Info：RES-23、archive 与 61440 字节停止线）：**
  - 事实：
    - **预算（实际数字）：**
      - `303e439` 上有界类别的计数为 14 行（RES-9..22，不论 state；AR 第 7 节、QR 1.9）。
      - 按 [S9D] G-3 与 [F2D] 第 6 节的名额分配（AS:2559–2568、AS:2662）：第 13 个名额是 RES-21（FIX-2），第 14 个是 S10，第 15 个是 F-6（RES-22）。
      - F-6 先登记，所以 S10 分支为 **RES-23**，是该类别第 15 个登记的行；登记后 15 / 15。
      - “S10 = 第 14 个名额”与“RES-23 = 第 15 行”说的是同一件事。不得有第 16 行（KW 计数口径包括已释放的行）。
    - **RES-23 在 S10 之后只能保持 `live`：** S10 分支不在 BDA 的删除覆盖内（T4，P:279）。P:515 规定其删除“需下一阶段的授权或 D-1 (C)”。R2 已没有名额，也没有 S10 之后的记录 PR 条款。
    - **[F2D] G-4 末句造成了循环：** 原文为“archive 生效之前，R2 之后的任何 phase 都不得再登记台账行”。而 archive 需要代码（P:106–110：`--closeout` / `--consistency` 须复算 archive digest），只能在后续 phase 的代码步骤中实现；实现它的分支按 T0 又必须登记台账行。按字面执行，archive 永远无法生效，RES-23 也永远无法删除。这正是 R2Rb-05 指出的僵局。
    - **大小：**
      - `303e439` 上 envelope 为 53005 字节（两条 lane 实测）。
      - [S10D] 在 tmpfs 上模拟 S10 最终 envelope 为 **56112** 字节：写回从简、RES-22 `pr_ref` 补齐、RES-23 登记、`current_phase` 改写。距 61440 停止线还有 5328 字节，距 65536 硬上限还有 9424 字节。
      - AR 引用的“释放 S10 行后约 61.2 KB”来自 [F2D] 按旧式长 `summary` 的估算。按从简写回估算（每个已释放行约 +0.9 KB，每个新 live 行约 +0.65 KB）：RES-23 释放后约 57.0 KB；再加一个分支的完整生命周期，约 58.6 KB；再加一个，约 60.1 KB。均为估算，以 `--size` 实测为准。
    - **archive Decision 尚未起草**（QR 1.4；[S10D] Q-10）。[F2D] G-4 要求“R-b 期间或与 S10 同时”起草。
  - **拟请你决定（默认）：**
    - **(1) RES-23 如实 `live`：** S10 合并时保留 RES-23。在 History、`current_phase` 与 Residuals 中写明“RES-23 = S10 分支，按 T4 保留为 `live`，待下一阶段授权删除”。S10 合并后的 T3 报告、S10 的 squash、`merged_at` 与 push run 都先存 box 并记 sha256，随下一次记录事件落库（D-1b (i)）。S10 之后不开任何 R2 分支或 record-only PR。
    - **(2) 修改 [F2D] G-4 末句，打破循环（本文件确认即生效）：** 原句改为：
      > “archive 生效之前，R2 之后的 phase 至多再登记 **2** 个台账行。用途依次为：(a) 实现 archive 的代码步骤分支，它同时充当 S10 之后的第一次记录事件，负责落库 S10 合并后的事实与 T3 报告，并按该阶段的分支删除 AUTH 删除 RES-23；(b) 为同一目的保留的 1 个后备名额。每一行都须事先有该阶段的 Decision + AUTH，以及带新有界类别（新前缀，例如 `kos-workspace-001/r5-`）的分支删除 AUTH；R2 的 BDA 不覆盖。每次推送都运行 `--size`，任何提交的 envelope 若会超过 61440 字节，推送前停止并报你。新写回一律从简。archive 生效后此限制解除。”
    - **(3) 61440 字节停止线：** 对 S10 照常适用（[F2D] G-4）。按本条 (2)，延续到 R2 之后，直至 archive 生效。
    - **(4) archive Decision：** Orchestrator **现在就并行起草** `PD-KOS-WORKSPACE-001-LEDGER-ARCHIVE`（只起草、无效力），在 S10 合并前交你，另行逐字确认。
      - 内容按 P:108–110 的条件：archive 条目 append-only、不得反归档；envelope 的 `archive` 指针（count + 规范化 SHA-256）加外部 `evidence` 记录；`--closeout` 与 `--consistency` 复算 digest；Markdown 表说明已归档行的显示方式；存在引用当前快照的未消费 cleanup AUTH 时禁止归档。
      - 另外两项：`record_envelope_text` 读取 Profile 的上限（R5）；本条 (2) 的 2 行限制。
      - 定位：作为下一阶段的 Entry 条件，实现放在 R5。它的确认**不是** S10 merge 的前提；起草是前提（QR C-5）。
    - **需要你做的：** 确认本文件，即确认 (1)–(3)；之后另行逐字确认 archive Decision 草案；下一阶段的 Decision、AUTH 与新的分支删除 AUTH，都在下一阶段另行确认。
  - 备选：见第 7 节。

- **G-3（R2Rb-02 Minor、Rb-Q-04 Info：D-7 的记录矛盾）：**
  - 事实：
    - **一方：** PD-R2:45 记你逐字“README 一行授权”；PD-R2:64 PR2-2 写明“D-7 中 `README.md` 一行索引**授权**……落在 S9”。
    - **另一方：** [S8D] 第 4 节第 6 项（box 原文 :106，Human 2026-10-04 12:05 确认）要求“`README.md` 一行索引**只有在你另行逐字明示 D-7 确认之后**才能改，否则不得触碰”。AS:2252、AS:2371、AS:2443 也按“须另行确认”执行。S9 因此没有改 README。[S8D] 与早先的记录都没有引用 PR2-2。
    - **现状：** S9 已合并。S10 的文件范围与 [CLD] 的 scope 都不含 `README.md`，R2 内已没有交付路径。`docs/project-adaptation.md`:39–41 的最小澄清按 X-2“否”如实记为待处理。README 与该文件在 R2 中都是零 diff（两条 lane 核对）。
  - **拟请你决定（默认）：** 不改 PD-R2，不改任何已落库的字节。S10 的 History 只追加一条说明：
    > “PR2-2 授权 `README.md` 一行索引在 S9 落地。其后经你确认的 [S8D] 第 4 节第 6 项增加了‘另行逐字明示 D-7 确认’的前提，较晚、较严，执行线按它执行。[S8D] 与先前记录未引用 PR2-2，属起草疏漏。S9 合并时该一行未使用，PR2-2 的这项授权（绑定 S9）随 S9 合并失效。README 一行索引与 `docs/project-adaptation.md` 的最小澄清（X-2 否）均延后，承接 R2 之后另立的 Decision；该 Decision 须引用 PR2-2 与本条。”
    - X5 汇编中，P 第 16 项的“S7（D-7：`docs/project-adaptation.md` 同步）”与 P:70 的 README 一行，都标“延后（附原因）”，原因即上文。
    - 记为 M-03 `accept`（延后交付）。[CLD] 的 C-5 按“不并入”作答。
  - 备选：见第 7 节。

- **G-4（R2Rb-03 Minor、Rb-Q-02 Low，并入 R2Rb-09 / Rb-Q-05：F-6 没有带上的 W 内记录与环境清单缺口）：**
  - 事实：
    - **F-6 没有执行 [F2D] 第 2 节指定的 W 内项。** [F2D] 第 2 节写“有 F-6 时由 F-6 执行 W 内的部分”。F-6 的 c3（`cd57f14`，10:25）只记了你 10:21 的确认、open 计数与 T5 判定，AS:2683 写“不在本提交内”，没有说明这偏离了落点。10:27 合并时，§3.1 条件成立（open 0），merge 本身有效。偏离的只是记录落点。
    - **未上 `main` 的项（AR R2Rb-03、QR Rb-Q-02 / C-2）：**
      - G-3：R2F2-01 已知限制与补偿控制的原文；
      - G-5：更正（AS:2541，即 [F2D] 所称 `fe6cb9a` 上的 AS:2525；`fe6cb9a` 提交信息第 86 行）；
      - G-6：逐字明示（[F2D]:171）；
      - G-4：61440 停止线；
      - FIX2-Q-01 更正；FIX2-Q-03 / R2F2-05 (3) 定性；R2F2-05 流程规则；R2F2-06 (1) 依据与 (6) 编号；
      - FIX2-Q-05 / R2F2-06 指针，覆盖 QR 1.6 表中 11 处；
      - R5 清单。
    - **只在 box、未上 `main` 的项：**
      - 你 10:27 对 #31 merge 的授权原话；
      - run4 及其 sha256；
      - #31 合并前没有做环境清单：[F2D] 第 4 节第 6 项要求“到下一次 merge 时刻为止”，`f6-progress.md` 与 [S10D] Q-9 已披露。
    - **该窗口内有平台层的包变更：** `/var/log/apt/history.log` 记录 2026-10-06 00:22:11–00:25:27。该日志为 UTC，即 **+08:00 08:22:11–08:25:27**；目录 mtime 为 10-06 08:22 / 08:25 +08:00。内容是一次 `apt-get install`（含 python3、git、gh 等基础包，以及 chrome、libreoffice）。AR 的 Non-claims 认定它来自平台，不推断为执行线所为。
  - **拟请你决定（默认）：** 全部在 **S10 第一个推送提交（c1）** 中只追加执行，每项标注来源 ID。
    - **流程偏差：** 记为 D-13 (a) 的流程偏差，写明“本应由 F-6 带而推迟到 S10”的事实与原因。不另立 ID：已由 R2Rb-03 / Rb-Q-02 覆盖，[S10D] Q-9 的备选“S10-ORC-01”不再需要。
    - **逐字写入：** G-6 的明示、G-3 的补偿控制，以及 G-4 的停止线原文。
    - **补记：** 你 10:27 的原话；run4 三个文件的 sha256；`fe6cb9a` 第 86 行与 AS:2541 的更正；Rb-Q-06 / R2Rb-10 的指针。
    - **R5 清单写全：**
      - 存活变异：P3（反向迁移）；P7 / A1（`active → revoked`）；K5 / A2（KLC:933）；K3 / A3（KLC:753）；W2 / A4（KW:1825，与 `kos_validate.py`:470 的对拍分歧）；W3 / A5（KW:1848 边界）。
      - 定性与冗余：QK14 定性为 CLI 不可达的防御检查；L3 / P2 / P5 属冗余代码。
      - R2F2-01：修复时畸形 JSON 与未闭合 fence 也改报 `record_unreadable`（R2Rb-08）。
    - **环境清单：** 自 **2026-10-04 16:13:06** 起，到 S10 merge 为止；单列 16:13:06 → 2026-10-08 10:27:50 子窗口，并单列 10-06 08:22:11–08:25:27 +08:00 的平台 apt 事件，注明来源与 UTC 换算。root 与 box 用户分列，不截断。
  - 备选：见第 7 节。

- **G-5（S10 原字节落库清单；QR C-4、AR 条件 1）：**
  - **拟请你决定（默认）：** S10 用 `cmp` 与 sha256 核对，按原字节落库下表各项（SUPP-1 第 6 项）：

    | # | 源（box） | 目标 | 字节 / sha256 |
    |---|---|---|---|
    | 1 | `/workspace/kos-ws-001-review/R2-FIX-2-verification-architecture.md` | `docs/reviews/KOS-WORKSPACE-001-R2-FIX-2-verification-architecture.md` | 44861 / `aa7a273462cbcdaac96c408e95572832b267089eadbddc840e2de9245f324f7f` |
    | 2 | `/workspace/kos-ws-001-review/R2-FIX-2-verification-quality.md` | `docs/reviews/KOS-WORKSPACE-001-R2-FIX-2-verification-quality.md` | 42771 / `669eb97596c04d01e96f721190474fa3cc285bba1a2897619f1e28e4084c3f90` |
    | 3 | `/workspace/kw001/human-seen/2026-10-04-1705-FIX2-findings-disposition.md` | `docs/product-decisions/human-seen/2026-10-04-1705-FIX2-findings-disposition.md` | 40799 / `4c1c51116c13d1d63bfae0df307e711430bc2a8b9b44320ea43f37ad84f9a316` |
    | 4 | `/workspace/kos-ws-001-review/R2-Rb-verification-architecture.md` | `docs/reviews/KOS-WORKSPACE-001-R2-Rb-verification-architecture.md` | 31051 / `425e036a22e296f52932a81e5d0f6cddfa2d6143011b9f2e57f96902d0db2be8` |
    | 5 | `/workspace/kos-ws-001-review/R2-Rb-verification-quality.md` | `docs/reviews/KOS-WORKSPACE-001-R2-Rb-verification-quality.md` | 36117 / `5d7670d638dc55abc08eb4924aff9b30aaecf3e00b78b35e446434fd5a0ca8a3` |
    | 6 | 本文件（确认后） | `docs/product-decisions/human-seen/2026-10-08-1450-Rb-findings-disposition.md` | 确认时的字节与 sha256 |
    | 7 | [S10D] 经你确认的新版本 | `docs/product-decisions/human-seen/<新版本文件名>` | 确认时计算 |
    | 8 | [CLD] 经你确认的新版本 | `docs/product-decisions/human-seen/<新版本文件名>` | 确认时计算 |
    | 9 | `/workspace/kw001/human-seen/2026-10-02-2205-T5-S5-reconcile-overdue.md`（[S10D] Q-12） | `docs/product-decisions/human-seen/2026-10-02-2205-T5-S5-reconcile-overdue.md` | 3869 / `aa48030ddab652a32d08c60b26d3c6a00a3af29106c42ffa7db66ce5c397d366` |
    | 10 | G-2 (4) 的 archive Decision 草案（仅当在 S10 合并前已确认） | `docs/product-decisions/human-seen/<文件名>` | 确认时计算 |

    - **只追加：**
      - DS“§6 追加 16”：FIX-2 的 15 个 ID，按 [F2D] 第 3 节；
      - DS“§6 追加 17”：本轮 18 个 ID，按本文件第 3 节；
      - IDX：第 1、2、4、5 项各一条。
    - **未确认的旧版草案不落库：** [S10D] 与 [CLD] 的 1418 版（各自 sha256 见缩写）一旦被新版本取代，只在 History 记“由新版本取代，未经确认”及其 sha256。沿用 `2026-09-30-1125-record-writeback-proposal.md` 只在 box 的先例。
    - 第 1–5、9 项的 sha256 起草时已复算一致。
  - 备选：见第 7 节。

- **G-6（X4 的“`accept` 须绑定有权 risk owner 的 Decision”；P:451–452）：**
  - 事实：
    - **X4 要求的是 Decision。** X4 要求 R-b 条件中的 `accept` 绑定有权 risk owner 的 Decision。AS:939 的先例也写明“无 `accept`（因此不需 risk owner Decision）”。
    - **本轮的 `accept`：**
      - G-1（X6 裁定）；G-2 (1)（RES-23 保持 `live`）；G-3（D-7 延后）；
      - R2Rb-06、R2Rb-07、R2Rb-08（承接 R5）。
    - **S10 的文件范围不含新的 Decision 记录。** 它只有 `docs/reviews/`、`docs/authorizations/`、AS，以及 SUPP-1 的 human-seen。CL-FIX 的 AUTH 能新增 Decision 记录，是因为它自己的 scope 写明了。
  - **拟请你决定（默认）：** 新增一份小 Decision 记录 `docs/product-decisions/KOS-WORKSPACE-001-R2-RB-ACCEPT.md`（`PD-KOS-WORKSPACE-001-R2-RB-ACCEPT`，`accepted`）。
    - **内容：** 按 D-9 (a)（PL 第九节）逐字引用你确认本文件的原话、时刻与本文件 sha256，并列出上述各项 `accept` 的 ID 与原文。
    - **写入授权：** 由 [CLD] 新版本 AUTH scope 第 (2) 项增加这一条记录路径，在 S10 中写入。只写这一个新路径，不扩大其他范围。
    - **决定者：** risk owner 为 Assignment `responsibilities.product_approver`，即 Human Product Owner DoubleShy0N acting as Product Lead。
  - 备选：见第 7 节。

- **G-7（R2Rb-01 Minor、Rb-Q-01 Low：CL-FIX 的内容与核对）：**
  - 事实：
    - **冻结输入上的 CL 未更正：** 与 S9 逐字节相同，sha256 `7a356a55…3906`。这是 [S9D] G-1 预期的状态。
    - **[CLD] 已经覆盖的部分（QR 1.1 逐项核对属实）：** 版本表述；CL:27 改为“相对 `v0.9.0` 为新文件”；点名 6 个未修项；R2F2-01。
    - **AR 指出还缺的部分：**
      - 已知限制的指针缺 **PL 第十一节**。PL:144 起列有 R2S4-04、R2F1-06、R2S4-08、第 22 / 23 项。
      - “模板项”：起草时未找到 FIX-2 之后仍未修复的模板项。R2S8-01 已修，AT0:120 为 `"number": 1`，QR 1.1 已核对。
      - CL:28–29 应点名 G-6 的禁令表述。这与 [F2D] G-7 (c)“两项禁令的写法不变”（你已确认）相冲突。
    - **QR 的补充：** CL:27 没有提 `runs-on: ubuntu-24.04` 的固定（Info），由你决定是否写入。
  - **拟请你决定（默认）：** [CLD] 出 Rev 2（第 5 节）：
    - 第 2.3 节拟改原文的首句改为“以 FIX-2 合并后的已知限制表（WR 第七节与 PL 第十一节）为准”。AUTH 的 `artifact_bindings` 增加 `ops/planning-lifecycle.md` 在 `303e439` 上的 sha256 `6bb9485436f42579ce2eff57dbf1554f648857bc0d395984af0ea61cedefb772`。
    - 禁令句保持 [F2D] G-7 (c) 不变；G-6 的明示只逐字写入 History（G-4）。
    - 不写 `runs-on`。
    - **核对分工：** AR 核 CL:16、:27、:28–29、:33 全部四处（R2Rb-01，覆盖 R2S9-01 / 02）；QR 核 S9-Q-03 部分（CL:27、:28–29；Rb-Q-01 / C-1）。均以 `git diff 303e439..<S10 head> -- CHANGELOG.md` 核对。
  - 备选：见第 7 节。

## 2. 直接处置（已定；在 S10 中只追加执行，或承接 R5）
- **R2Rb-06（Note）：** 过时措辞与死代码清单仍在冻结输入中，`current_phase` 仍为 “FIX-2 … in progress”。
  - 处置：`accept`，承接 R5（修 WR 第七节时并入 G-6 的表述）。
  - S10 中做两件事：追加 History 指针（G-4）；同步 `current_phase`（AL S10 允许）。
- **R2Rb-07（Note）：** 6 个有意义的变异存活。处置：`accept`，承接 R5，按 G-4 写全的 R5 清单补测试，包括 A4 的对拍用例。
- **R2Rb-08（Note）：** R2F2-01 复现，畸形 JSON 与未闭合 fence 也落入 `docs_only`（既有缺口）。处置：`accept`，承接 R5，修复范围扩大到这两种情形。补偿控制的原文由 S10 写入（G-4），CL 由 [CLD] 点名。
- **R2Rb-09（Note）、Rb-Q-05（Info）：** 并入 G-4 的 G-5 更正。S10 照做 [F2D] G-5 的固定身份检查，并记录结果。
- **R2Rb-10（Note，AR 自我撤回）：** fix（记录）。AR 撤回其 FIX-2 报告 §14 条件 6 中比 D-1b (i) 更严的措辞。S10 History 加指针。今后条件措辞以 P:610 为准。
- **Rb-Q-06（Info，QR 自我更正）：** fix（记录）。QR 的 FIX-2 报告原字节落库，不改字节；“main 不受影响”与“root 7 / box 340”的更正随 R-b 报告落库，S10 History 加指针。这与 [F2D] 第 0 节已记的两处报告间不一致对应。
- **RB-ORC-01（Info，Orchestrator 自我披露）：** fix（流程）。
  - **事实：** R-b 指派消息把 [F2D] G-2 第 1 项转述为 CL 更正“在 S10 落地（提出方 lane 以 diff 核对）”。这容易读成已经落地，而 S10 尚未开始。[F2D]:93 的原文“更正按 [S9D] G-1 在 S10 中落地”本身也没有标明这是将来时。
  - **影响：** QR 1.1 明确核出该前提在冻结输入上不成立（S10 分支 GET 404）；AR 第 9 节第 1 项写“未在冻结输入中更正（[S9D]:46 预期如此）”。两份报告都没有据此得出错误结论。
  - **今后的做法：** 指派消息逐字引用已确认文本中的核对清单，并标明各项的状态（“已执行 / 尚未执行”）。S10 History 记一条。

## 3. 处置后的 open 计数
- **新增 18 个 ID：**
  - Architecture 10 个：R2Rb-01..10，Minor 5、Note 5；
  - Quality 7 个：Rb-Q-01..07，Low 3、Info 4；
  - Orchestrator 自我披露 1 个：RB-ORC-01，Info。
- **计数核对：**
  - 基数 270 来自 [F2D] 第 3 节（255 + 15），已记入 `main` AS:2682。AR 第 8 节对 DS 各节独立抽取得到 255，加 15 为 270；QR 第 3 节核对 [F2D] 第 3 节表格恰好 15 行。
  - 起草时逐个核对两份 R-b 报告的 ID：没有重复，也不与旧 ID 重号。R2Rb-09 与 Rb-Q-05 内容重合，各计 1 个，处置合并。
- **去向（按默认）：**
  - `accept`（你作为 risk acceptor；X4 绑定按 G-6）9 个 ID：
    - R2Rb-04、Rb-Q-03（G-1，X6 裁定）；
    - R2Rb-05、Rb-Q-07（G-2，同时修改 [F2D] G-4 一句）；
    - R2Rb-02、Rb-Q-04（G-3，D-7 延后）；
    - R2Rb-06、R2Rb-07、R2Rb-08（承接 R5）。
  - fix（S10 中只追加执行，由提出方 lane 以 diff 核对）9 个 ID：
    - R2Rb-01、Rb-Q-01（G-7，经 [CLD] Rev 2）；
    - R2Rb-03、Rb-Q-02、R2Rb-09、Rb-Q-05（G-4）；
    - R2Rb-10、Rb-Q-06、RB-ORC-01（第 2 节）。
  - 合计 9 + 9 = 18 个 ID。
- 计数为 270 + 18 = **288**，确认后 **open = 0**。

| ID | 严重度 | 摘要 | 处置 | 落点 |
|---|---|---|---|---|
| R2Rb-01 | Minor | 冻结输入上 CL 未更正；指针缺 PL 第十一节与 R2F2-01；CL-FIX 只有草案 | fix | G-7：[CLD] Rev 2 加 PL 第十一节；S10 执行；AR 以 diff 核对四处 |
| R2Rb-02 | Minor | D-7 记录矛盾：PD-R2:64 授权 README 一行在 S9，后续记录称“未获 D-7 确认” | `accept`（延后） | G-3：History 说明以 [S8D] 为准、PR2-2 随 S9 合并失效；X5 标“延后（附原因）” |
| R2Rb-03 | Minor | F-6 未带 [F2D] 指定的 W 内项；10:27 授权、run4、环境清单缺口与 10-06 平台变更只在 box | fix | G-4：S10 c1 逐项只追加；记为流程偏差；环境清单单列子窗口与 apt 事件 |
| R2Rb-04 | Minor | X6 字面要求 `--timeliness` exit 0，对真实时间线不可满足（T5-REC-1） | `accept`（X6 裁定） | G-1：全部真实事件，唯一阻止项为 T5-REC-1 时视为满足；不得剔除事件 |
| R2Rb-05 | Minor | RES-23 之后 15 / 15，且 [F2D] G-4 禁止 archive 前登记新行，形成僵局；archive Decision 未起草 | `accept` + 修改 [F2D] G-4 | G-2：RES-23 如实 `live`；archive 前至多 2 行的有界例外；停止线延续；现在起草 archive Decision |
| R2Rb-06 | Note | 过时措辞与死代码仍在；`current_phase` 未同步 | `accept`（R5）+ S10 指针与同步 | 第 2 节 |
| R2Rb-07 | Note | 6 个有意义的变异存活（含 A4 对拍分歧） | `accept`（R5） | 第 2 节；G-4 的 R5 清单 |
| R2Rb-08 | Note | R2F2-01 复现；畸形 JSON 与未闭合 fence 也落入 `docs_only` | `accept`（R5，扩大修复范围） | 第 2 节；补偿控制原文由 S10 写入 |
| R2Rb-09 | Note | 残余只在 `fe6cb9a`；AS:2541 不实表述仍在 | fix | 并入 G-4（G-5 更正与身份检查） |
| R2Rb-10 | Note | AR 撤回 FIX-2 报告 §14 条件 6 的更严措辞 | fix（记录） | 第 2 节；History 指针 |
| Rb-Q-01 | Low | CL:16 / :27 / :28–29 / :33 未更正；`runs-on` 未提（Info） | fix | G-7：[CLD] Rev 2；QR 核 S9-Q-03 部分；不写 `runs-on` |
| Rb-Q-02 | Low | [F2D] 第 2 节的 W 内项未随 F-6 落库；#31 合并前没有环境清单 | fix | 同 R2Rb-03（G-4） |
| Rb-Q-03 | Low | X6 字面要求与 T5-REC-1 冲突，`main` 上没有裁定 | `accept`（X6 裁定） | 同 R2Rb-04（G-1） |
| Rb-Q-04 | Info | PD-R2 的 README 一行授权与 [S8D] 的“另行确认”关系未说明 | `accept`（延后） | 同 R2Rb-02（G-3） |
| Rb-Q-05 | Info | `fe6cb9a` 第 86 行；AS:2541 未更正 | fix | 同 R2Rb-09（G-4） |
| Rb-Q-06 | Info | QR 对其 FIX-2 报告两处说法的自我更正 | fix（记录） | 第 2 节；随报告落库，History 指针 |
| Rb-Q-07 | Info | archive Decision 未起草；S10 之后的记录事件暂无载体 | `accept` + 修改 [F2D] G-4 | 同 R2Rb-05（G-2） |
| RB-ORC-01 | Info | R-b 指派消息把 G-2 第 1 项转述为“在 S10 落地”，容易读成已落地 | fix（流程） | 第 2 节；今后逐字引用并标状态 |

## 4. 下一步须满足
1. **[S10D] 与 [CLD] 出新版本**（第 5 节），分别交你逐字确认。G-2 (4) 的 archive Decision 草案在 S10 合并前交你。
2. **S10 c1：**
   - 内容：G-4 全部只追加项；G-1 裁定原文；G-2 (1)–(3) 与修改后的 [F2D] G-4 原句；G-3 说明；RB-ORC-01；R2Rb-10 / Rb-Q-06 指针；你对本文件的原话与 sha256。
   - 台账与计数：预算表（第 14 个名额 = RES-23 S10，15 / 15）；open 清单（288，open 0）。
3. **落库：** 按 G-5，用 `cmp` 核对。DS“§6 追加 16 / 17”与 IDX 只追加。
4. **CL-FIX 与 RB-ACCEPT 记录：** [CLD] Rev 2 确认后在 S10 执行。AR 与 QR 按 G-7 分工以 diff 核对。
5. **提出方 lane 的记录类核对（P:471–473）：** 确认本文件即视为你指示两条 lane，在 S10 head 就绪、Orchestrator 通知后，只读核对各自的条件（AR 条件 1–7；QR C-1..C-6）。只读，不写仓库，不评论。核对结果在你做 R2 收尾确认之前记入 S10 History。
6. **S10 的检查：**
   - 每个推送提交与最终 head 都运行 `--size`；任何提交若会超过 61440 字节即停止。
   - `--consistency`、phase exit reconcile 与按 G-1 的 `--timeliness`。
   - 测试 ×3，`dirty=0` 照抄表头。
   - 身份检查（[F2D] G-5）。
7. **删除与 merge：** 只在你对 R2 收尾的确认、且 S10 head 全部 check 为 success 之后，才按 T1 删除 RES-21（before `76bac97dbc64c2a4abd59d2e7a701901a047dfc7`）与 RES-22（before `cd57f149666ecc48017fb884b936cd8d06678b5f`）。24 小时内写回（T2）；再次全绿后立即 merge。合并后补记 X2 的 run ID 与 squash。
8. **S10 范围：** 只限 AL S10 行、W、SUPP-1 第 6 项与 [CLD] Rev 2 scope 内的路径。改动 `scripts/`、`tests/`、`ops/`、`schemas/`、`templates/` 或 P，须重新做冻结 review（AR 条件 6；QR 第 5 节末）。
9. **禁令持续有效。**

## 5. S10 Entry 与两份草案的修订
- **S10 Entry：**
  - E-3：确认本文件即满足（两份 R-b ≥ Pass with conditions，18 个 ID open 0）。
  - E-4：须 [CLD] Rev 2 确认后满足。
  - E-1、E-2、E-5 已满足。
- **本文件解决的问题项：**
  - [S10D] 的 Q 项：
    - Q-1（R-b 指派）：已于 14:20 指派，失效；
    - Q-2（X6）：由 G-1 解决，默认 (a) 并给出裁定原文；
    - Q-9（环境清单缺口）：由 G-4 解决，不立 ORC ID，加平台 apt 事件；
    - Q-10（S10 之后的记录事件）：由 G-2 解决；
    - Q-11（D-7）：由 G-3 解决；
    - Q-12（[T5] 落库）：由 G-5 解决，落库。
  - [CLD] 的 C 项：
    - C-2（点名范围）：由 G-7 解决，6 项不变，另加 PL 第十一节指针；
    - C-5（D-7）：由 G-3 解决，不并入。
- **仍待你在草案新版本中作答的问题项：** [S10D] Q-3..Q-8；[CLD] C-1、C-3、C-4（同 Q-8）、C-6。本文件不处理这些项。
- **[S10D] 须出 Rev 2**（只列应改之处，本文件不改草案）：
  1. 第 0 节 E-3：改为“R-b 已于 14:20 指派，两份 Pass with conditions；条件处置 = 本文件（确认后满足）”，并引用本文件的文件名与 sha256。
  2. 第 1 节预算表：注明“RES-23 是该类别第 15 个登记行，占第 14 个名额”。第 6 节与 Q-10 改为引用 G-2：RES-23 如实 `live`；修改后的 [F2D] G-4 原句；archive Decision。
  3. 第 3.1 节落库表：按 G-5 填入 R-b 两份报告的路径、字节与 sha256，本文件与 [T5]，以及新版本草案；写明旧版 1418 草案不落库。
  4. 第 3.2 节：DS“§6 追加 17”写明 18 个 ID 与 288 的计数。
  5. 第 3.3 节：
     - 第 3 项增加 G-4 的停止线原文、R5 清单的完整内容与“F-6 推迟”的偏差说明；
     - 新增 G-1 裁定、G-2、G-3、RB-ORC-01、R2Rb-10 / Rb-Q-06 指针；
     - 第 6 项（环境清单）加 10-06 08:22:11–08:25:27 +08:00 的平台 apt 事件，删去“不立 finding ID”中对 Q-9 的引述，改为引用 G-4。
  6. 第 3.5 节 `current_phase` 文字：加入“RES-23 live (T4), pending next-phase authorization and the ledger archive Decision”与“X6 per Human ruling (T5-REC-1)”。
  7. 第 3.9 节：
     - `--timeliness` 一条改为按 G-1 执行；
     - 提出方 lane 一条改为 G-7 的分工，加上第 4 节第 5 项的只读核对；
     - X5 一条加入 D-7“延后（附原因）”。
  8. 第 3.4 节 / 第 4 节 c1：加入 RB-ACCEPT 记录（G-6）。
  9. 第 8 节：删去或标注 Q-1、Q-2、Q-9、Q-10、Q-11、Q-12 已由本文件决定，保留 Q-3..Q-8。
- **[CLD] 须出 Rev 2：**
  1. 第 2.3 节拟改原文的首句加“与 PL 第十一节”。依据表增加 PL:144 起的一行。`artifact_bindings` 增加 PL 的 sha256 `6bb94854…efb772`（`303e439`）。
  2. 第 3 节 scope 第 2 项与 AUTH `scope` 增加新记录 `docs/product-decisions/KOS-WORKSPACE-001-R2-RB-ACCEPT.md`（G-6），并相应调整 Decision / AUTH 的 `title` 与 `outcome`（例如“…; and the R-b acceptance record”）。
  3. 第 1 节“处置的 finding”加 R2Rb-01、Rb-Q-01。第 6 节第 3 项改为 G-7 的核对分工。
  4. 第 5 节 `expires_at` 说明中“R-b 尚未指派”已过时，改为当前事实。
  5. 第 9 节：C-2 与 C-5 标注已由本文件决定。若你选 G-7 的 `runs-on` 备选，第 2.2 节拟改原文相应增加。

## 6. 分支处理
- **RES-21 / RES-22：** 由 S10 按 T1 删除。时点与核对按第 4 节第 7 项与 [S10D] 第 3.8 节。授权依据是 BDA 与你的 R2 收尾确认。删除 RES-22（最后一个覆盖行）的写回提交中，BDA 标 `consumed`。
- **RES-23（S10 分支）：** 第一个推送提交中登记（T0；KOS3102 预先披露，下一提交写 `pr_ref`）。合并时保留，按 G-2 如实保持 `live`，直到下一阶段按修改后的 [F2D] G-4 处理。
- **预算：** 15 / 15。R2 内不得再在 `kos-workspace-001/r2-` 前缀下开任何分支，不得有第 16 行。
- **禁令不受本节影响：** 两项禁令持续有效。

## 7. 你的选择
- **默认：** 全部按推荐（G-1..G-7 的默认；第 2 节直接处置；第 5 节的草案修订）。
- **G-1 的备选：**
  - (i) **X6 记为“不满足（附原因）”**：R2 带一项未满足的 Exit 收尾，原因与 T5-REC-1 的处置一并记入。实质与默认相同，但 X6 的状态写为“未满足”，此后引用 R2 收尾时都须带上这一项。
  - **不可选：** 只用 T5-REC-1 之后的事件，或删除 PR #23 的事件求 exit 0（会掩盖逾期）；R2 内修改 P 的 X6 字节。
- **G-2 的备选：**
  - (i) **[F2D] G-4 末句不改**：archive 无法实现、RES-23 无法删除，是死结。只有你另立 Decision 豁免 T0，才能开出 archive 实现分支，不推荐。
  - (ii) **例外放宽为 3 行或不设上限**：按估算，第 3 个完整生命周期会越过 61440，不推荐。
  - (iii) **按 D-1 (C) 在 S10 合并时删除 RES-23**：PR2-3 把任何 `--delete-branch` 排除在条款之外，D-1 (C) 也要求另开 record-only 写回 PR（需要第 16 行），不可行。
  - (iv) **archive Decision 等 S10 合并后再起草**：须你明示接受“S10 之后的记录事件暂无载体”（QR C-5）。
- **G-3 的备选：** 在 R2 内交付 README 一行。你须按 [S9D]:183 / [F2D]:330 逐字明示 D-7 确认（附 README 一行原文），[CLD] 再加 `README.md` 的路径与原文，由两条 lane 以 diff 核对。`docs/project-adaptation.md` 仍按 X-2“否”不改。
- **G-4 的备选：** 不可选：S10 之前另开 record-only PR 补记。它会占用第 14 个名额，S10 就没有名额了。
- **G-5 的备选：** 同时落库 1418 版旧草案（标“未经确认、已被取代”）。不落库 [T5]（[S10D] Q-12 备选）。
- **G-6 的备选：** 不新增 RB-ACCEPT 记录，由你逐字裁定“本文件经确认并原字节落库、History 逐字记录，即为 X4 所称的 risk owner Decision”。这样省一个记录文件，但 X4 的“Decision”须靠这条读法成立。
- **G-7 的备选：**
  - (i) CL:28–29 增加“R2 内不解除”半句。这须你同时明示修改 [F2D] G-7 (c)，[CLD] Rev 2 相应改写。
  - (ii) CL:27 写入“runner 固定为 `ubuntu-24.04`”（Rb-Q-01 的 Info 部分）。
- **计数的备选：** 若你要把第 0 节第 (1) 项（AR 表头时间笔误）单列为一个 ID，例如 RB-ORC-02（报告准确性），总数为 **289**，处置为“落库字节不改，History 注明以 mtime 为准”。
- 其他任一项要改：直接写出修改后的原文，另出新版本重算 sha256。
