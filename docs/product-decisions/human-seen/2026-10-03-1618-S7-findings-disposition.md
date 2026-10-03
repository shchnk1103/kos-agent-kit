# KOS-WORKSPACE-001 R2 S7 findings 处置（供 Human 逐字确认）

**基线：** S7 已 squash-merge 进 main `b0b560c8d313fc0be087e64bd5428a75617c7e8f`（单 parent `6878b9a`），最终 head `7e48532adc3de61fc748aa1f1ddffa7399c7be32`，合并 2026-10-03 15:53:13 +08:00（PR #27）。RES-17 已按 T1 删除（14:59:58，activity `45323110312`，before `9f9f56e…`）并写回；RES-18（S7 分支）在线，留给 S8 按 T1 删除。

**两份只读复核（不绑定文件字节，S8 PR 中逐字节落库）：**
- Architecture：Pass with conditions，不阻塞 S8 开始；Minor 1（R2S7-01），Note 6（R2S7-02..07）。`R2-S7-verification-architecture.md`，sha256 `716c48feaf23aae58c83ef215e573e163b18a40160ebe20a8a5a6e3a4e5fd501`。
- Quality：Bounded Pass with conditions，无 Blocker；Low 1（S7-Q-01），Info 5（S7-Q-02..06）。`R2-S7-verification-quality.md`，sha256 `748325f052836cf05e8c2cd62a884fb2bd1b479cb7ac93221fe50da230079124`。R2S7-01、S7-Q-01 指向 L-01 / L-02 合同，S7-Q-05 指向台账工具：按 D-13 (a)，处置前 R2 AUTH 对下一次 merge 为 `UNKNOWN`。

**缩写：** [F1D] = FIX-1 findings 处置 `2026-10-03-1329-FIX1-findings-disposition.md`（sha256 `a1f7499ffdec53dbb1d8056032e1c697e8c11d584526f0653470161bb4a50697`，Human 确认 2026-10-03 14:43 +08:00）；[S7R] = S7 合并前裁定 `2026-10-03-1528-S7-premerge-rulings.md`（sha256 `d8d948232023ddf8ac213b73fdd0045a1dea15beaf5951de038e19c4c77b7e1c`，Human 确认 15:48 +08:00）；[S6D] = S6 findings 处置 `2026-10-02-2348-S6-findings-disposition.md`（sha256 `1345291cdbe97005f55dd358295aee0c5edb193cb64a44a423c3a90a6a5d13c5`）；[E1] = E-1 合并修复 Decision + AUTH 原文 `2026-10-02-2348-E1-fix-Decision-AUTH.md`（sha256 `71c9f486341d481666af677d40ce630c5303033fe08e3d0e3792724bf560b82c`）；[T5] = T5 破限处置 `2026-10-02-2205-T5-S5-reconcile-overdue.md`（sha256 `aa48030ddab652a32d08c60b26d3c6a00a3af29106c42ffa7db66ce5c397d366`）；FIX-2 = [F1D] G-3 点名的载体（范围已扩至 `kos_cleanup.py`、`kos_lease.py`、`kos_ledger_check.py` 及测试与 fixture，并含 [S7R] (a)(b)；尚未起草、未签发）；WR / PL / CR / TR = `ops/workspace-resources.md` / `ops/planning-lifecycle.md` / `ops/contract-registry.md` / `tests/test_kos_contract_registry.py`。

**确认方式：** 回复中逐字写出“确认 S7 findings 处置 `<本文件名>`，sha256 `<本文件完整 sha256>`”。确认时间以聊天时间戳为准，记为 +08:00。任一项要改，直接写出修改后的原文，另出新版本重算 sha256。第 5 节（S8 Entry）与第 6 节（分支处理）只在你确认本文件后生效。

---

## 0. 时限与先后（先读）
- S7 合并后的 T3 期限是 **2026-10-04 15:53:13 +08:00**（RES-1..18 及新行）。按 [T5] F-6，S8 若可能赶不上，Orchestrator 须在 **2026-10-04 11:53:13 +08:00** 前开 record-only PR（`kos-workspace-001/r2-rec-2-<slug>`）保住期限。
- **任何 merge（包括 F-6 的 record-only PR）都要求 §7.4 第 9 项 open 计数为 0。** S7 的 13 个 finding 在本文件确认前都是未处置，其中 3 个受 D-13 (a) 约束。因此本文件须在那次 merge 之前确认。
- 两项禁令在本文件确认前后都**持续有效**：不得对任何真实路径（含 RES-1）运行 `kos_cleanup --apply`；不做任何真实 lease 或真实 adapter 操作。本文件不改变任何解除条件。

## 1. 需要你拍板的项（Human 决定）

- **G-1（R2S7-01 Minor、S7-Q-01 Low、S7-Q-02 / S7-Q-03 Info，及 R2S7-03、S7-Q-06 的 `ops/` 部分：ops 合同与登记表的更正）：**
  - 事实：
    - R2S7-01：WR 的规范正文没有写出 FIX-1 新增的两项 fail-closed 守卫：(1) clone 行的 git 状态守卫（非 toplevel、未提交 / 未跟踪 / 被忽略、未推送提交、stash → `dirty_worktree`，探针失败 `tool_unavailable`）；(2) lease 的 base 集合解析（破坏性操作须从 Assignment reservation 解析 base 集合，失败 `record_unreadable` exit 2）。已知限制表 WR:296、WR:300 描述这两项守卫的绕过，却引用正文中没有定义的守卫。合同比实现弱。
    - S7-Q-01：WR:306 把 FIX1-Q-01 的前置条件只写成“G-3”，没有按 [F1D] 第 3 节表写成“`--apply` 禁令解除前置条件（清理工具相关项）”；承接说明写“优先 lease 回收……”，但 QL14 / QL15 实际是“记录加载出错或扩展有阻断诊断时仍继续计算 base 集合、adapter 已被调用”，不是 reclaim。Quality 复跑四个优先变异，全部仍存活。
    - S7-Q-02：CR:129、CR:170–171 称 kos-sim 转发 KOS3418，但 `kos_lease.py:572` 在转发前已过滤该 token；实际转发的只有 KOS3419、3401、3402、3403。TR:138–139 把这一说法锁进了测试。
    - S7-Q-03：TR 的 `CODE_ROW` 只捕获前三列，登记表“合同”“步骤”列没有断言（R18、R19 存活；R20 退出码 `02` 因 `int()` 宽容存活）。
    - R2S7-03 / S7-Q-06 的 `ops/` 部分：WR:301 R2S6-01 Profile 行的承接方（见 G-2）；WR:305 `op` 绑定行承接方写为“R5”，不在 [F1D] 第 4 节第 7 项的“FIX-2 或已知限制”两类之内。
    - R2 后续步骤（S8–S10）的文件列都不含 `ops/` 与 TR，R2 内没有可修改它们的步骤。
  - **拟请你决定（默认）：**
    - 载体点名为 **FIX-2**：FIX-2 的 Decision + AUTH 在 [F1D] G-3 已点名的范围之外，再加入 `ops/workspace-resources.md`、`ops/contract-registry.md`、`tests/test_kos_contract_registry.py`，内容为：WR 第 3.2 节补 clone 行守卫、第 6.3 节补 base 集合解析与失败语义（R2S7-01）；WR:306 改为明确前置条件并更正优先项描述（S7-Q-01）；CR 的转发说明改为 4 个 token 并调整 TR（S7-Q-02，与 R2F1-06 守卫改写同批）；TR 补“合同 / 步骤”列断言与退出码严格匹配（S7-Q-03，可选）；WR:305 改为“已知限制（承接：R5）”；WR:301 按 G-2 更正。**本文件只点名载体，不授权任何改动。**
    - **S8 不得改 `ops/` 与 TR。** FIX-2 合并前，以实现为准：代码比合同严格，两项禁令兜底。R2S7-01 与 S7-Q-01 按 D-13 (a) 记录（指向 L-01 / L-02 合同）；S8 History 写明 FIX1-Q-01 的前置条件以 [F1D] 第 3 节表为准，即**解除 `--apply` 禁令前，FIX1-Q-01 中清理工具相关的 9 个存活变异（含 QB4c、QH6）须已杀死**；lease 相关项（含 QL14、QL15）为解除真实 adapter 禁令的前置条件。FIX-2 草案把这两条列为明确条件。
  - 备选：在 S8 merge 前另开一个只改 `ops/` 与 TR 的 docs-only 更正子步骤（须另立 Decision + AUTH）。
- **G-2（R2S7-03 Note：R2S6-01 的 Profile 部分去向不一致）：**
  - 事实：`AUTH-KOS-WORKSPACE-001-R2-E1-FIX` 的追加段写它“保持 carried，载体按 G-3 为 FIX-2”；WR:301 写“已知限制，前置条件无”；[F1D] G-3 清单与 History 都不含它。给 Profile 加 base 设备字段需要改 schema。
  - **拟请你决定（默认）：** 以 **FIX-2** 为载体，在 FIX-2 草案中**单列为 schema 变更项，由你决定**是否给 Profile 加 base 设备字段；你不加时，它保持已知限制。S8 History 只追加一条更正，写明以本条为准；WR:301 的更正在 FIX-2 中做（G-1）；AUTH 文件按 append-only 不改。
  - 备选：按 [F1D] 第 4 节第 7 项定为已知限制，不进 FIX-2；S8 History 追加更正，WR:301 维持现状。
- **G-3（R2S7-04 Note：`docs/project-adaptation.md` 的 D-7 最小澄清没有载体）：**
  - 事实：[S7R] (d) 把该项移出 S7、“另行处理”，但没有 owner、载体与目标步骤；S8–S10 的文件列都不含该文件。需要的更正是 L40 把合同标识 `kos.release-evidence` 当作 namespace 示例。Current Status（AS:461）仍写“D-7 覆盖待 Human 确认”，已过时。
  - **拟请你决定（默认）：** FIX-2 草案把 D-7 最小澄清作为**单列项**纳入，须你**逐字明示 D-7 确认**后才生效；owner：Orchestrator 起草，Human 确认；目标步骤同 FIX-2（S10 之前）。S8 同步 AS:461 的过时文本（只追加更正），并在 Residuals 记为待处理项、列入 R-b 核对清单。S9 的 `README.md` 一行索引另需 D-7，在 S9 时单独确认，不受本条影响。
  - 备选：在 S10 收尾时处理（届时另请 D-7 确认）；或延后到 R5。
- **G-4（R2S7-02 Note：D-9 (a) 命名规则被放宽为“呈现或起草写入时刻”，未注明来源）：**
  - 事实：PL 第九节把 D-9 (a)“human-seen 文件按呈现时刻命名”改为“带一个时刻，并声明口径（呈现时刻或起草写入时刻）”。依据是 [S6D] 对本 Assignment 的命名处置（R2S6-10 / S6-Q-07：以起草写入时刻命名），但合同与 History 都没有注明来源，也没有记为对 D-9 (a) 措辞的偏差。追溯性靠“声明口径”保住。
  - **拟请你决定（默认）：** 追认为按 [S6D] 的推广，按 D-13 (a) 记为偏差；S8 History 追加来源引用（[S6D] R2S6-10 / S6-Q-07）；PL 中的来源注明随 FIX-2 的 `ops/` 更正一并做（若 FIX-2 范围不含 PL，则只记在 History）；今后此类推广先列入 Decision。
  - 备选：恢复 D-9 (a) 原文“按呈现时刻命名”（需改 PL，载体同 G-1）。

## 2. 直接处置（已定，S8 PR 执行）
- **R2S7-05（Note，任务内 finding ID 写进规范正文）：** record：现在只记录。合同离开 proposed（R5）之前，把 WR 第七节与 PL 第十一节改为 non-normative 的“参考实现状态”附录，禁令改写为“参考实现的使用限制”，任务内的追踪留在 Assignment；由 FIX-2（若顺带）或 R5 承接。
- **R2S7-06（Note，记录准确性）：** fix（S8 PR，只追加更正）：
  - 记录 `b0b560c` 上 S7 交付文件的最终值：WR 339 行，sha256 `bed68790f947ccb99e75f3ce6a45c82e4bf6b1646a34540a64fa320606ee8559`，blob `5240d7bf390fe857ff86d95e6f5d63e75a8e7db8`；CR 287 行，sha256 `28bcd5afffc8e8a2380a3b9cb7baacfd3cca0f0ab004fffc80f252c0015cd0f1`，blob `e1c6480aa2e552b3541d6a36144367911a6b7d92`（History 与证据中的 `a5e95b98…` / `0760eda9…` 是 `4cac176` 的值）；PL、TR、vrows fixture 与已记录值一致；
  - TR sha 缩写更正为 `1bfcb6f55412943a3fc8ea4b86dead63209df51e5c920e0d2d5701d4162abc4a`（原写 `1bfcb6f5…a4a`）；
  - `8f76e9b`（14:57:19 提交）中 envelope 与 AUTH E1-fix 的 `updated_at` 写为 15:00:00，比提交时刻晚约 3 分钟：如实说明为执行方预填的时刻，没有校验；今后 `updated_at` 不晚于提交时刻。
- **S7-Q-06（Info）的记录部分：** fix（S8 PR，只追加更正）：`current_phase`、Current Status（含 AS:461）、Next handoff 与 Stage dependencies R2 行同步为“S7 已合并（PR #27，`b0b560c…`）；S8 进行中”；RES-18 `pr_ref` 补齐（第 6 节）。`ops/` 部分见 G-1。
- **S7-Q-04（Info，本地测试与变异不在最终 head 上；环境窗口早于合并）：** accept：Quality 已在 `b0b560c` 上复现 6/6 与 292 OK，并补查安装到 16:08，结论不受影响。流程（S8 起）：测试与变异在最终 head 上跑，日志写明 head 与 `dirty=0`；被测文件在测试或变异之后有改动的，在最终 head 上重跑，否则在披露中写明；环境清单窗口覆盖到 merge 时刻。
- **S7-Q-05（Info，RES-18 `created_at` 在 PR 内更正，`--registration` 看不到）：** 已知限制再现（[F1D] G-5），按 D-13 (a) 记录；方向正确（`executor_clock` 14:49:50 → `platform_event` 14:57:26，activity `45322993634`），符合 T0 的一次更正。S8 删除 RES-18 时在写回中注明该 T0 更正；工具侧由 FIX-2 承接。
- **R2S7-07（Note，S8 承接清单）：** fix：并入第 4、5、6 节。

## 3. 处置后的 open 计数
- 本处置新增的 finding 共 13 个：Architecture 7 个（R2S7-01..07：Minor 1、Note 6），Quality 6 个（S7-Q-01..06：Low 1、Info 5）。
- 去向（按默认）：
  - 载体裁定（FIX-2，`ops/` 与 TR 更正；D-13 (a) 记录）5 项：R2S7-01、S7-Q-01、S7-Q-02、S7-Q-03、R2S7-03；
  - 载体裁定（D-7 单列项，FIX-2 草案）1 项：R2S7-04；
  - 追认为偏差（D-13 (a)）1 项：R2S7-02；
  - 已知限制（G-5 再现，D-13 (a)）1 项：S7-Q-05；
  - record（R5 或 FIX-2 承接）1 项：R2S7-05；
  - fix（S8 的记录与流程）3 项：R2S7-06、S7-Q-06、R2S7-07；
  - accept（流程说明）1 项：S7-Q-04。
- 计数为 216 + 13 = **229**，确认后 **open = 0**。

| ID | 严重度 | 摘要 | 处置 | 落点 |
|---|---|---|---|---|
| R2S7-01 | Minor | WR 规范正文缺 FIX-1 的 clone 行守卫与 base 集合解析 | 载体裁定（D-13 (a)） | G-1：FIX-2（scope 加 WR）；S8 不改 `ops/`；禁令兜底 |
| R2S7-02 | Note | D-9 (a) 命名规则放宽，未注明来源 | 追认（偏差） | G-4；S8 History 补来源 |
| R2S7-03 | Note | R2S6-01 Profile 部分去向不一致 | 载体裁定 | G-2：FIX-2 单列 schema 项；S8 History 更正 |
| R2S7-04 | Note | D-7 `project-adaptation.md` 无载体；AS:461 过时 | 载体裁定 | G-3：FIX-2 草案单列，须 D-7 确认；S8 同步 AS:461、Residuals |
| R2S7-05 | Note | 任务内 finding ID 写进规范正文 | record | R5 前移入 non-normative 附录（FIX-2 或 R5） |
| R2S7-06 | Note | WR / CR 最终 sha 未记录；TR 缩写错；`updated_at` 晚于提交 | fix | S8 History 只追加更正 |
| R2S7-07 | Note | S8 承接清单 | fix | 第 4、5、6 节 |
| S7-Q-01 | Low | FIX1-Q-01 前置条件弱化为“G-3”，优先项描述不准 | 载体裁定（D-13 (a)） | G-1：FIX-2；S8 History 写明以 [F1D] 第 3 节为准 |
| S7-Q-02 | Info | 登记表称转发 KOS3418，代码已过滤 | 载体裁定 | G-1：FIX-2（CR + TR，与 R2F1-06 同批） |
| S7-Q-03 | Info | 登记表“合同 / 步骤”列无断言 | 载体裁定 | G-1：FIX-2（TR，可选） |
| S7-Q-04 | Info | 本地测试 / 变异不在最终 head；环境窗口早于合并 | accept | 第 2 节流程说明（S8 起） |
| S7-Q-05 | Info | RES-18 `created_at` PR 内更正，`--registration` 看不到 | 已知限制（D-13 (a)） | [F1D] G-5；S8 写回注明；工具侧 FIX-2 |
| S7-Q-06 | Info | 合并后状态文本过时；`op` 行承接方写“R5” | fix + 载体裁定 | 记录部分 S8；`ops/` 部分 G-1 |

## 4. 下一步须满足（两份报告合并；S8 PR）
1. **落库：** 两份 S7 报告与本文件按原字节落库，review 索引与处置记录只追加（“§6 追加 13”）；History 记下 Human 对本文件的原话。
2. **补记 S7 的 check 与 merge，保存 GET 原文：**
   - `8f76e9b`：run `37104755013`（3.10 `111150988071`、3.12 `111150988198`），GitGuardian `111150985082`；
   - `6b07b34`：run `37104967844`（3.10 `111151570330`、3.12 `111151570190`），GitGuardian `111151584287`；
   - `4cac176`：run `37106290838`（3.10 `111155361790`、3.12 `111155361872`），GitGuardian `111155370960`；
   - `7e48532`（最终 head）：run `37107771524`（3.10 `111159563220`、3.12 `111159563387`），GitGuardian `111159557795`；
   - squash `b0b560c`（15:53:13，单 parent `6878b9a`），`--match-head-commit 7e48532…`，未带 `--delete-branch`（S7 分支保留）；merge 命令输出 box `/workspace/kw001/s7-work/merge.log`（`gh` 无输出，exit 0，15:53:11–15:53:14）；
   - push run `37107838578`（3.10 `111159744008`、3.12 `111159744093`）。
3. **状态：** `current_phase`、Current Status（含 AS:461 的 D-7 文本）、Next handoff 与 Stage dependencies R2 行同步为“S7 已合并（PR #27，`b0b560c…`）；S8 进行中”，只追加更正；R2S7-02、R2S7-03、R2S7-06、S7-Q-01 的 History 更正按第 1、2 节。
4. **RES-18：** 见第 6 节。
5. **T3：** 期限 2026-10-04 15:53:13 +08:00，覆盖 RES-1..18 与新行；赶不上时按 F-6 至迟 **2026-10-04 11:53:13 +08:00** 开 record-only PR，不再等 Human 的下一次确认；该 PR 的 merge 同样要求本文件已确认。
6. **S8 的内容：** 只做 phase doc §3.2 S8 行：模板（`templates/docs/assignments/_template.md`、`templates/docs/authorizations/_template.md`、`templates/docs/kos/HANDOFF_SNAPSHOT.md`、新增 `templates/docs/plans/_plan_template.md`、`templates/docs/plans/_phase_template.md`）；`tests/test_portable_ops_contracts.py`（只追加断言，V-X-4）；新增 `tests/test_kos_templates_scratch.py`（V-TPL-1：scratch-root 诊断恰为 `KOS2006`）；`tests/test_kos_vrow_coverage.py`（加入 V-COV-1 全量相等断言）；`tests/fixtures/kos_workspace_vrows.json`（追加 S8 行）。V-COV-1 全量相等断言须用变异（删一个 V-ID、多一个 V-ID）证明能拦住。该文件列与 allowlist 的 S8 行一致。
7. **范围：** S8 PR 只限 S8 文件列 + W + SUPP-1；S7 交付文件（WR、PL、CR、TR）以 `b0b560c` 为基准**零 diff**（vrows fixture 同属 S8 文件列，只追加）；FIX-1 改过的文件以 `6878b9a` 为基准零 diff；`scripts/`、`schemas/`、`core/`、`.github/`、`docs/design/`、`docs/project-adaptation.md`、`README.md` 与冻结路径零 diff；`tests.yml` 仍按 SHA 固定；**不改 `ops/`**；`--assignment-diff --step S8 --supplement SUPP-1` 作辅助，以 §7.4 人工核对为准。
8. **环境清单：** 自上一次检查结束（2026-10-03 15:21:33）起算，**到 S8 merge 时刻为止**；root 与 box 用户分列，输出不截断，apt / dpkg 日志 mtime 单列；不安装、不建 worktree，所有 Python 带 `-B` 与 `PYTHONDONTWRITEBYTECODE=1`；本地测试代码树在可执行目录，`TMPDIR` 指向 tmpfs，日志首行打印 Python 版本与 `TMPDIR`。
9. **测试与变异：** 在最终 head 上跑，日志写明 head 与 `dirty=0`；未变异对照先行且必须通过；副本不放在 `noexec` 挂载上；killed 须核对为与变异相关的断言。
10. **`--registration`：** 继续显式传 `--default-branch origin/main`；分支内的 T0 更正按 G-5 人工报告。
11. **禁令持续有效：** 不对任何真实路径（含 RES-1）运行 `kos_cleanup --apply`；不做任何真实 lease 或 adapter 操作。解除条件按 [F1D] G-1、G-2、G-3 与本文件 G-1 的前置条件，外加 [E1] §6 原有各条。
12. **open 计数：** 每次 merge 前 229 + N 个 ID 中 open 为 0（§7.4 第 9 项），清单记入该 PR 的 History。

## 5. S8 Entry（本文件确认后生效）
- S8 Entry 为“S7 已合并，且本文件已确认（S7 的 13 个 finding 按 M-03 处置，open 0）”。
- S8 只做 phase doc §3.2 S8 行的模板与测试工作，外加第 4 节各项；不改任何代码、schema 或 `ops/`；测试只按 S8 行（`test_portable_ops_contracts.py` 只追加、`test_kos_vrow_coverage.py` 只加全量相等断言、新增 `test_kos_templates_scratch.py`）；不开始 FIX-2 的实现。
- **FIX-2 草案：** S7 登记表已完成，按 [F1D] G-3 的目标步骤，Orchestrator 可起草 FIX-2 Decision + AUTH（范围含 [F1D] G-3 所列、[S7R] (a)(b)、本文件 G-1、G-2 与 G-3 的单列项），另作一份文件交你确认；**本文件不授权 FIX-2**。
- 合并：全部 check 绿且 open 为 0 后 squash-merge（`--match-head-commit <最终 head>`，不带 `--delete-branch`），**保留 S8 分支**，由 S9 按 T1 删除并写回（phase doc §3.2 S8 行）。merge 依据 `PD-KOS-WORKSPACE-001-PHASE-R2#M-S1..S9`，§3.1 全部条件不变；merge 命令输出保存。

## 6. 分支处理
- **RES-18（`kos-workspace-001/r2-s7-ops-registry`）：**
  - S8 PR 的第一个提交中，从非循环来源把 `pr_ref` 补成 `{number: 27, head_sha: 7e48532adc3de61fc748aa1f1ddffa7399c7be32, merge_commit: b0b560c8d313fc0be087e64bd5428a75617c7e8f, merge_authorization_ref: PD-KOS-WORKSPACE-001-PHASE-R2#M-S1..S9}`；来源为 pulls/27、activity `45322993634`（creation，after `8f76e9b`）与 `45325650638`（push `4cac176 → 7e48532`）、branches GET，GET 时间须早于该提交。
  - S8 第一个推送提交全绿且 open 为 0 之后，按 T1 用 `git push origin --delete refs/heads/kos-workspace-001/r2-s7-ops-registry` 删除，不带 force；核对 activity `before` = `7e48532adc3de61fc748aa1f1ddffa7399c7be32`；24 小时内在 S8 PR 中写回（`released`，`method: receipt`），写回中注明 RES-18 的 T0 更正（S7-Q-05）。依据 `AUTH-KOS-WORKSPACE-001-R2-BRANCH-DELETE`（有界类别 `kos-workspace-001/r2-`，`merge_authorizations` 含 `#M-S1..S9`），§7.4 人工核对为准，`--branch-delete-check` 只作辅助。
- **S8 分支：** 在 S8 PR 第一个推送提交中登记为 **RES-19**（T0，PR 内写 `pr_ref.number`；平台创建时刻的更正按 G-5 至多一次）；合并时保留，由 S9 按 T1 删除并写回。有界类别加 S8 后为 11 行（RES-9..19），不超过 15。
- **禁令不受本节影响：** 两项禁令持续有效。
