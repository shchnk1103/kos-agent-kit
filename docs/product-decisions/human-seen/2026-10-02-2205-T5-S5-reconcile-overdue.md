# KOS-WORKSPACE-001 R2：S5 合并后 T3 reconcile 逾期的 T5 破限处置（供 Human 逐字确认）

**确认方式：** 回复中逐字写出“确认 T5 破限处置 `2026-10-02-2205-T5-S5-reconcile-overdue.md`，sha256 `<本文件完整 sha256>`”。确认时间以聊天时间戳为准，记为 +08:00。任一项要改，直接写出修改后的原文，另出新版本重算 sha256。

---

## 1. 事实
- S5 的 PR #23 于 2026-10-01 15:39:30 +08:00 squash-merge 进 main（`bc429c4e668ccf0caa24157044635e1ab63f7338`）。
- phase doc §4.3 T3：每次任务相关 PR 合并后 24 小时内执行 reconcile。PR #23 的 T3 期限是 **2026-10-02 15:39:30 +08:00**。
- 最近一次 reconcile 在 2026-10-01 15:35:25 +08:00，发生在 PR #23 合并**之前**，随 PR #23 落库，不能算合并后的 reconcile。合并后再没有执行过 reconcile。
- 2026-10-02 约 21:55 +08:00，Orchestrator 在开始 S6 前核对时限时发现逾期，逾期约 6 小时 16 分。
- 当前状态：main 仍为 `bc429c4`；远端 `kos-workspace-001/*` 下只有 RES-14（`kos-workspace-001/r2-s5-cleanup` @ `3db47c2`）；没有打开的 PR。
- T2 没有违反：RES-13 于 2026-10-01 15:33:35 删除，写回随 PR #23 在 15:39:30 合并，未超过 24 小时；RES-14 尚未删除，T2 未起算。
- **原因：** S5 处置在 2026-10-01 16:15 发给 Human，Human 于 2026-10-02 21:54 确认。等待期间，Orchestrator 没有主动开 record-only PR 来保住 T3。这是 Orchestrator 的疏漏，不是 Executor 或 reviewer 的问题。

## 2. 按 T5 已经发生的后果
- D-2 的全部 merge 条款（M-S0b、M-S1..S9、M-REC）自 2026-10-02 15:39:30 +08:00 起暂停，交 Human 处置。
- 在恢复之前，Executor 不合并任何 PR，也不删除任何分支（RES-14 删除绑定在 merge 条款上）。

## 3. 拟请你确认的处置
- **F-1（登记违反）：** Executor 在 Assignment History 追加一条“24h 规则违反”记录，内容是：行（T3 / PR #23 / `bc429c4`）、应完成时刻 2026-10-02 15:39:30 +08:00、实际 reconcile 时刻（以第 F-2 项执行时刻为准）、原因（第 1 节）。按 M-03 把残余项登记为 open，在 F-3 的 record-only PR 合并时处置为 resolved。
- **F-2（补做 reconcile）：** Executor 立即对 main `bc429c4` 做只读 reconcile，覆盖 RES-1..14，结果写入 R2 evidence record。发现漂移或台账外资源就停下报 Human。
- **F-3（record-only 写回 PR）：**
  - 开分支 `kos-workspace-001/r2-rec-1-t3-s5-overdue`，登记为 RES-15。
  - PR 内容只限 R2 AUTH scope 中 W 允许的部分：F-1 的违反记录、F-2 的 reconcile 报告，以及本文件全文和 Human 对本文件的原话。后两项逐字写入 append-only 的 R2 evidence record。本 PR 不新增其他文件，因为新增文件不在 W 内，需要另立 Decision 和 AUTH。
  - S5 处置 1615、Human 2026-10-02 21:54 的原话和两份 S5 报告仍随 S6 PR 落库，不放进本 PR。
- **F-4（一次性恢复 M-REC）：** 仅为 F-3 这一个 PR 恢复 M-REC 条款：CI 全绿且 §7.4 第 9 项 open 计数为 0 后 squash-merge，**合并时保留 RES-15**，由 S6 PR 按 T1 删除。
- **F-5（恢复 S1..S9 条款）：** F-3 合并后，M-S1..S9 条款随即恢复，S6 按 1615 处置与 Human 2026-10-02 21:54 的确认开始。S6 PR 按 T1 先后删除：
  - RES-14：核对 activity `before=3db47c2e320119e6a0402f22244d2fc93f61941b`；
  - RES-15：核对 `before` 等于 F-3 PR 的最终 head。
  - 两项都在 24 小时内写回。
  - F-3 PR 合并后的 T3 期限照常起算（合并后 24 小时）。
- **F-6（防止再次逾期）：** 今后只要合并后的 T3，或删除后的 T2 写回，在 Human 确认前可能超时，Orchestrator 就在期限前至少 4 小时主动开 record-only PR 保住期限，不再等下一步。
