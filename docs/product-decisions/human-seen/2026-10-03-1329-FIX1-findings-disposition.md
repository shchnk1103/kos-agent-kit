# KOS-WORKSPACE-001 R2 FIX-1 findings 处置（供 Human 逐字确认）

**基线：** FIX-1 已 squash-merge 进 main `6878b9a13c1f84e9904044d059cd9473878ae7ef`（单 parent `c2280de`），最终 head `9f9f56e405875c7bb40729739594257fd4903796`，合并 2026-10-03 12:55:49 +08:00（PR #26）。RES-16 已按 T1 删除（12:12:06，activity `45315443038`，before `bc4481d…`）并写回；RES-17（FIX-1 分支）在线，留给 S7 按 T1 删除。

**两份只读复核（不绑定文件字节，S7 PR 中逐字节落库）：**
- Architecture：Pass with conditions，不阻塞 S7 开始；Minor 4（R2F1-01..04），Note 5（R2F1-05..09）。`R2-FIX-1-verification-architecture.md`，sha256 `83753cf5c86d678ccd5e0f8170d6dbd813be1a16604e47bcbe6754f82807dde6`。
- Quality：Bounded Pass with conditions，无 Blocker；Low 2（FIX1-Q-01、02），Info 6（FIX1-Q-03..08）。`R2-FIX-1-verification-quality.md`，sha256 `4371f05fec905da275727c9f11d219fa1a4d712cdf15b506c9177dbc8866b61c`。FIX1-Q-01、02、06、07 与 R2F1-01、02、07、08 指向 L-01 清理或台账工具：按 D-13 (a)，处置前 R2 AUTH 对下一次 merge 为 `UNKNOWN`。

**缩写：** [S6D] = S6 findings 处置 `2026-10-02-2348-S6-findings-disposition.md`（sha256 `1345291cdbe97005f55dd358295aee0c5edb193cb64a44a423c3a90a6a5d13c5`）；[E1] = E-1 合并修复 Decision + AUTH 原文 `2026-10-02-2348-E1-fix-Decision-AUTH.md`（sha256 `71c9f486341d481666af677d40ce630c5303033fe08e3d0e3792724bf560b82c`），两者的 Human 确认在 2026-10-03 11:53 +08:00（AS:1905–1906）；[T5] = T5 破限处置 `2026-10-02-2205-T5-S5-reconcile-overdue.md`（sha256 `aa48030ddab652a32d08c60b26d3c6a00a3af29106c42ffa7db66ce5c397d366`）；FIX-2 = [E1] 第 3 节规划的后续 Decision + AUTH（原范围 `scripts/kos_workspace.py` 与 `scripts/kos_plan_check.py`）。

**确认方式：** 回复中逐字写出“确认 FIX-1 findings 处置 `<本文件名>`，sha256 `<本文件完整 sha256>`”。确认时间以聊天时间戳为准，记为 +08:00。任一项要改，直接写出修改后的原文，另出新版本重算 sha256。第 5 节（S7 Entry 与分支处理）只在你确认本文件后生效。

---

## 0. 时限与先后（先读）
- FIX-1 合并后的 T3 期限是 **2026-10-04 12:55:49 +08:00**（RES-1..17 及新行）。按 [T5] F-6，S7 若可能赶不上，Orchestrator 须在 **2026-10-04 08:55:49 +08:00** 前开 record-only PR（`kos-workspace-001/r2-rec-2-<slug>`）保住期限。
- **任何 merge（包括 F-6 的 record-only PR）都要求 §7.4 第 9 项 open 计数为 0。** FIX-1 的 17 个 finding 在本文件确认前都是未处置，且其中 8 个受 D-13 (a) 约束。因此本文件须在那次 merge 之前确认。
- 两项禁令在本文件确认前后都**持续有效**：不得对任何真实路径（含 RES-1）运行 `kos_cleanup --apply`（[E1] §6、E-1 (ii)）；不做任何真实 lease 或真实 adapter 操作（[S6D] G-2、phase doc L79）。

## 1. 需要你拍板的项（Human 决定）

- **G-1（R2F1-01 Minor，及 R2S5-02 剩余部分、R2S5-04：清理工具未完成的绑定与 Profile 收窄）：**
  - 事实：FIX-1 只把 `--host`、`--task-root` 绑定到 AUTH；`--trigger` / `--closeout` 只回显（`bound_parameters`），不一致时不 fail-closed。Architecture 指出：[E1] §2.1 只允许“需要扩充 receipt schema 的部分”改记已知限制，而绑定本身不一定需要 schema（`pr_merge` 可由分支已合并的证明给出，`assignment_close` / closeout 可由 Assignment `lifecycle` 或 closeout Decision 给出），所以这次 carry 的范围超出了 [E1] 字面，且没有记为偏差。目前只因 `--apply` 禁令而不可达。R2S5-04 因 `project-profile-v2` 没有 fstype 字段而按 [E1] 停止规则 carried（两条 lane 都认为合法）。
  - **拟请你决定（默认 (a)）：**
    - (a) 追认为**已知限制**，并作为**对 [E1] 字面的偏差**记录（D-13 (a)）；R2S5-02 保持“部分完成”，不算 resolved；把“`--trigger` / `--closeout` 由记录推出、无法推出时 exit 2”与 R2S5-04 列为**解除 `kos_cleanup --apply` 禁令的明确前置条件**；代码承接按 G-3（FIX-2）。
  - 备选：(b) 现在另开一个修复步骤（新的 FIX 子步骤，须另立 Decision + AUTH）实现 trigger / closeout 绑定，S7 等它合并后再开始。
- **G-2（R2F1-02 Minor：clone 守卫绕过；R2F1-03 Minor 与 FIX1-Q-04 Info：lease base 集合残余）：**
  - R2F1-02 事实：Architecture 用真实 git 复现三种被判为“干净”并被删除的情形：(1) 上游已删分支、本地仍留过期 remote-tracking 引用，提交被当作已推送；(2) 只被本地 tag（或 notes 等其他 ref）引用的提交不在 `rev-list --branches HEAD --not --remotes` 范围内；(3) 子模块 `ignore = all` 隐藏子模块的修改、未跟踪文件与未推送提交。另外 `kos_cleanup` / `kos_ledger_check` 的 git 调用继承 `GIT_DIR` 等 `GIT_*` 环境变量。
  - R2F1-03 / FIX1-Q-04 事实：(1) 不带 `--assignment-id` 时，持有 lease 的调用方可以对 base 设备执行 boot / install / test / shutdown（与 D:478“不启动用于测试”不符）；(2) base 集合来自操作者选择的记录根，伪造的最简 Assignment 可以让真正的 base 设备被 erase（fake adapter 已被调用）。符合 [E1] §2.3 的字面（只要求破坏性操作在无法解析时 fail-closed），已披露为残余。
  - **拟请你决定（默认，同 G-1 (a)）：** 追认为**已知限制**；R2F1-02 列为**解除 `--apply` 禁令**的前置条件，R2F1-03 / FIX1-Q-04 列为**解除真实 adapter 禁令**的前置条件；两项禁令维持；代码承接按 G-3（FIX-2）。S7 ops 合同写明三种 clone 绕过、`GIT_*` 继承与 base 集合两处残余。
  - 备选：同 G-1 (b)，在新的修复步骤中先修（`fetch --prune` 或 `ls-remote` 核对、`rev-list --all --not --remotes`、`--ignore-submodules=none` 加 `submodule foreach`、清理 `GIT_*`；所有非 read 操作解析 base 集合，记录根绑定到 Profile 或默认分支提交）。
- **G-3（R2F1-04 Minor：carried 项没有载体与 owner）：**
  - 事实：R2S5-02 的 trigger / closeout / receipt、R2S5-04、R2F1-01/02/03 都写“后续 Decision”，没有点名载体。按 [E1] §3，FIX-2 只覆盖 `kos_workspace.py` 与 `kos_plan_check.py`；S7 不能改代码或 schema。因此这些项目前没有可执行的承接方，只有两项禁令兜底。
  - **拟请你决定（默认）：** 点名载体为 **FIX-2**，并把以下全部 carried 代码项并入 FIX-2 的 Decision + AUTH：
    - R2S5-02 剩余部分（trigger / closeout 绑定；receipt 记录若需 schema 则同时提请）、R2S5-04（需 Profile schema 字段）；
    - R2F1-01、R2F1-02、R2F1-03（含 FIX1-Q-04）；
    - FIX1-Q-01 的存活变异，优先 QL14、QL15（adapter 已被调用后才报 exit 2）、QB4c（dry-run 计划失真）、QH6（`--task-root` 前缀匹配即通过）；
    - FIX1-Q-03 的 token 守卫缺口，以及 R2F1-05（专用 token 评估）、R2F1-06（guard 按实际发出的 token 枚举）、R2F1-08、FIX1-Q-07（见第 2 节）。
    - **范围：** FIX-2 在原定的 `scripts/kos_workspace.py`、`scripts/kos_plan_check.py` 之外，增加 `scripts/kos_cleanup.py`、`scripts/kos_lease.py`、`scripts/kos_ledger_check.py` 及对应测试与 fixture（需要 schema 变更的项在 FIX-2 草案中单列，由你决定）。这是对 FIX-2 范围的扩大，按 Decision 2 须由 FIX-2 自己的新 Decision + 新 AUTH 授权；**本文件只点名载体，不授权任何代码改动**。
    - **owner：** Orchestrator（Grok Bot）起草，Human 确认。
    - **目标步骤：** 按原计划，S7 登记表（V-REG-1）完成之后、S10 之前起草并交你确认；你不确认 FIX-2 时，这些项保持已知限制，两项禁令长期有效，直至另立载体。
    - **守卫：** FIX-2 合并、两条 lane 对 FIX-2 的只读复核完成之前，`kos_cleanup --apply` 禁令与真实 adapter 禁令都**不得解除**；即使满足，解除仍须你另签授权（[E1] §6 第 3、4 条：逐行点名的 `cleanup_task_resources` AUTH、先做 dry-run；真实 adapter 另立 Decision）。
  - 备选：另立一个专门承接这些项的载体（E-2 Decision + AUTH，“禁令解除”批），FIX-2 保持 [E1] §3 的原范围。
- **G-4（FIX1-Q-02 Low 与 R2F1-07 Note：B9 代码修复不在 AUTH scope (1) 的枚举中）：**
  - 事实：`kos_cleanup.py:899–900` 的 B9 修复（archive tag 只认 `refs/tags/archive/`）依据 [E1] §2.1 S5-Q-01 行“测试揭示缺陷时只做使其 fail-closed 的修复”；AUTH scope 字符串 (1) 在 `kos_cleanup.py` 下逐项列出的项不含 S5-Q-01 / B9，allowlist `path_notes` 也没有列。修复只收窄，回退与放宽变异都被测试杀死，已在证据中披露，但没有作为范围解释写入 History。
  - **拟请你决定（默认）：** 追认 B9 修复为 [E1] §2.1 S5-Q-01 行授权范围内的 fail-closed 收窄（scope 前言“limited to the items of section 2”），按 D-13 (a) 记为偏差；S7 History 追加一条范围解释；今后的 AUTH 草案在 scope 字符串中显式写入“测试揭示缺陷时的 fail-closed 修复”。
  - 备选：在 S7 中回退该修复（不推荐：会重新放宽 archive tag 判定，且 S7 无权改 `kos_cleanup.py`，回退本身也需另行授权）。
- **G-5（FIX1-Q-07 Info：RES-17 的 `created_at` 在 PR 内改写，squash 后 `--registration` 看不到）：**
  - 事实：`9050a99` 中 RES-17 登记为 11:56:38 `executor_clock`、`pr_ref` null；`609164c` 在 PR 内更正为 12:09:12 `platform_event` 并写入 `pr_ref.number` 26。方向正确且已披露；但 squash 后默认分支只见最终值，`--registration --branch` 只核“首提交已登记”，不报告分支内的改写。
  - **拟请你决定（默认）：** 按 D-13 (a) 记录为 `--registration` 的已知限制（S7 ops 合同写明 T0 时允许的 `created_at` 更正方式，以及工具不报告分支内改写）；工具侧“`--branch` 同时报告分支内改写（只报不拦）”carried 到 FIX-2（G-3）。
  - 备选：规则改为 T0 登记后不得在 PR 内改写 `created_at`，只能追加更正说明。

## 2. 直接处置（已定，S7 PR 执行）
- **R2F1-05（Note，时钟回拨与内部异常都映射为 `lease_file_invalid`）：** record：S7 ops 合同写明该 token 的三种来源（文件无效、时钟回拨、内部异常）与 `message` 前缀约定；专用 exit-2 token 的评估归入 FIX-2（G-3），经 V-REG-1 登记。
- **R2F1-06（Note）与 FIX1-Q-03（Info），allowlist 行与 token 守卫：** record：S7 合同注明 FIX-1 行的 `authorization_ref` 只是注释，“测试只插入”“allowlist 只加一行”靠 §7.4 人工核对；S7 登记表注明 kos-sim 会转发记录加载类 token（`load_records_checked`、`interpret_extensions`）；守卫改为按实际发出的 token 枚举、去掉“完整集合”措辞，归入 FIX-2（G-3）。
- **R2F1-08（Note，klc 调用冻结文件 `kos_validate.py` 的私有方法 `_extract_record`）：** record，carried 到 FIX-2：把逐行抽取提为共享库公开函数（与 R2S4-05 的 KW 部分同批），加 guard 测试锁住签名。
- **R2F1-09（Note，S7 承接清单）：** fix：并入第 4、5 节。
- **FIX1-Q-05（Info，环境清单被截断）：** fix（流程，S7 起）：环境清单**不截断**输出完整列表（或按类别给出全部计数并附完整文件）；apt / dpkg 日志（`/var/log/apt/history.log`、`/var/log/dpkg.log`）的 mtime 单列。FIX-1 证据 §7“列出的均为平台基础设施”的结论经 Quality 核对不受影响。
- **FIX1-Q-06（Info，悬空引用与合并后待更新的状态）：** fix（S7 PR，只追加更正）：Next handoff 中“History 2026-10-03 13:30 条目”更正为 12:50 条目；更新“FIX-1 PR #26 待合并”与 AUTH `active` / `unconsumed` 等过时文本。
- **FIX1-Q-08（Info，代码提交没有单独 CI）：** accept（只记录）：符合 T1 字面（第一个推送提交 `9050a99` 全绿），删除的是已合并的 RES-16，无安全影响；最终 head 全绿。流程说明：今后每个代码提交都应落在跑过 CI 的推送 head 上，否则在披露中写明未单独跑 CI。

## 3. 处置后的 open 计数
- 本处置新增的 finding 共 17 个：Architecture 9 个（R2F1-01..09：Minor 4、Note 5），Quality 8 个（FIX1-Q-01..08：Low 2、Info 6）。
- 去向（按默认）：
  - 已知限制 + carried（FIX-2，禁令解除前置条件）5 项：R2F1-01、R2F1-02、R2F1-03、FIX1-Q-01、FIX1-Q-04；
  - 载体裁定 1 项：R2F1-04（FIX-2）；
  - 追认为偏差（D-13 (a)）2 项：FIX1-Q-02、R2F1-07；
  - 已知限制 + 工具侧 carried（FIX-2）1 项：FIX1-Q-07；
  - record（S7 落地，部分 carried FIX-2）4 项：R2F1-05、R2F1-06、R2F1-08、FIX1-Q-03；
  - fix（S7 的记录与流程）3 项：R2F1-09、FIX1-Q-05、FIX1-Q-06；
  - accept（只记录）1 项：FIX1-Q-08。
- 计数为 199 + 17 = **216**，确认后 **open = 0**。

| ID | 严重度 | 摘要 | 处置 | 落点 |
|---|---|---|---|---|
| R2F1-01 | Minor | R2S5-02 的 `--trigger` / `--closeout` 只回显，不 fail-closed；carry 超出 [E1] 字面 | 已知限制（偏差）+ carried | G-1 (a)；FIX-2（G-3）；`--apply` 禁令解除前置条件；S7 合同 |
| R2F1-02 | Minor | clone 守卫三种绕过；`GIT_*` 环境继承 | 已知限制 + carried | G-2；FIX-2；`--apply` 禁令解除前置条件；S7 合同 |
| R2F1-03 | Minor | lease base 集合残余：无 `--assignment-id` 的非破坏性操作；伪造 Assignment 可 erase base | 已知限制 + carried | G-2；FIX-2；真实 adapter 禁令解除前置条件；S7 合同 |
| R2F1-04 | Minor | carried 项没有载体与 owner | 载体裁定 | G-3：FIX-2（Orchestrator 起草，Human 确认，S7 登记表后、S10 前）；备选 E-2 |
| R2F1-05 | Note | 回拨与内部异常都映射为 `lease_file_invalid` | record + carried | S7 合同；专用 token 评估归 FIX-2 |
| R2F1-06 | Note | allowlist 行约束靠人工；新 guard “完整集合”不准确 | record + carried | S7 合同 / 登记表；guard 改写归 FIX-2 |
| R2F1-07 | Note | B9 修复的范围解释未写入 History | 追认（偏差） | G-4；S7 History 范围解释 |
| R2F1-08 | Note | klc 依赖冻结文件私有方法 `_extract_record` | record + carried | FIX-2（与 R2S4-05 KW 部分同批） |
| R2F1-09 | Note | S7 承接清单 | fix | 第 4、5 节 |
| FIX1-Q-01 | Low | 本 lane 独立变异 20 个有意义存活 | 已知限制 + carried | G-3：FIX-2（优先 QL14、QL15、QB4c、QH6）；`--apply` 禁令解除前置条件（清理工具相关项） |
| FIX1-Q-02 | Low | B9 代码修复不在 AUTH scope (1) 枚举中 | 追认（偏差） | G-4 |
| FIX1-Q-03 | Info | lease token 守卫被绕开，新守卫覆盖不全 | record + carried | S7 登记表注明转发 token；FIX-2 |
| FIX1-Q-04 | Info | base 设备上的非破坏性非读操作 | 已知限制 + carried | 同 R2F1-03 |
| FIX1-Q-05 | Info | 环境清单被截断 | fix（流程） | S7 起不截断，apt / dpkg mtime 单列 |
| FIX1-Q-06 | Info | Next handoff 悬空引用；合并后过时文本 | fix | S7 PR 只追加更正 |
| FIX1-Q-07 | Info | RES-17 `created_at` PR 内改写，`--registration` 看不到 | 已知限制 + carried | G-5；S7 合同；工具侧 FIX-2 |
| FIX1-Q-08 | Info | 代码提交没有单独 CI | accept | 第 2 节流程说明 |

## 4. 下一步须满足（两份报告合并；S7 PR）
1. **落库：** 两份 FIX-1 报告与本文件按原字节落库（SUPP-1 第 6 项），review 索引与处置记录只追加（“§6 追加 12”）；History 记下 Human 对本文件的原话。
2. **补记 FIX-1 的 check，保存 GET 原文：**
   - `9050a99`：run `37095599691`（3.10 `111124757664`、3.12 `111124757858`），GitGuardian `111124756645`；
   - `9f9f56e`：run `37098098301`（3.10 `111132050411`、3.12 `111132050343`），GitGuardian `111132056999`（12:54:45–46）；
   - squash `6878b9a`（12:55:49，单 parent `c2280de`），`--match-head-commit 9f9f56e…`，未带 `--delete-branch`（FIX-1 分支保留）；
   - push run `37098162479`（3.10 `111132231015`、3.12 `111132231146`）。
3. **AUTH 与状态：** `AUTH-KOS-WORKSPACE-001-R2-E1-FIX` 标 `consumed`（[E1] §5）；`current_phase`、Next handoff 与 Stage dependencies R2 行同步为“FIX-1 已合并（PR #26，`6878b9a…`）；S7 进行中”；按 FIX1-Q-06 只追加更正。
4. **RES-17：** 见第 6 节。
5. **T3：** 期限 2026-10-04 12:55:49 +08:00，覆盖 RES-1..17 与新行；赶不上时按 F-6 至迟 **2026-10-04 08:55:49 +08:00** 开 record-only PR，不再等 Human 的下一次确认；该 PR 的 merge 同样要求本文件已确认。
6. **登记表（只属 S7）：** `ops/contract-registry.md` 收录 KOS3204–3211 与 KOS3528–3532，以及 FIX-1 用到的既有码（`record_unreadable` KOS3419、`lease_file_invalid` KOS3204 等），逐项写出 token 与退出码；注明 kos-sim 转发的记录加载类 token（FIX1-Q-03）。**V-REG 双向核对**（V-REG-1、V-REG-2）：登记表与 `kos_workspace.py` 的 `CODES` / `TOKEN_TO_CODE` 双向一致，两个方向的差集都为空。
7. **ops 合同（只属 S7）写入已知限制：** R2S5-02 剩余部分（R2F1-01）、R2S5-04、R2F1-02（三种 clone 绕过、`GIT_*` 继承）、R2F1-03 / FIX1-Q-04、R2F1-05、R2F1-06、FIX1-Q-07、R2S6-01 的 Profile 部分、R2S5-09 残余窗口、`--consistency` 不复查 R1 行；以及 [S6D] 第 4 节第 6 项原有各项（lease 威胁模型、overlay 误报、R2S5-06 / 08、R2S6-03 / 05、`op` 不检查 `kos.environment-lease` 绑定）。每项注明承接方（FIX-2 或已知限制）与它是哪项禁令的解除前置条件。
8. **范围：** S7 PR 只限 S7 文件列（`ops/workspace-resources.md`、`ops/planning-lifecycle.md`、`ops/contract-registry.md`、`tests/test_kos_contract_registry.py`、`tests/fixtures/kos_workspace_vrows.json`；`docs/project-adaptation.md` 另需 D-7 确认）+ W + SUPP-1；FIX-1 改过的文件（`kos_cleanup.py`、`kos_lease.py`、`kos_ledger_check.py` 及其测试与 fixture、`test_kos_plan_check.py`、allowlist）以 `6878b9a` 的字节为基准**零 diff**；S2–S6 其余交付文件与冻结路径零 diff；`tests.yml` 仍按 SHA 固定；`--assignment-diff --step S7 --supplement SUPP-1` 作辅助，以 §7.4 人工核对为准。
9. **环境清单：** 自上一次检查结束（2026-10-03 12:57:19）起算，root 与 box 用户分列，**输出不截断**，apt / dpkg 日志 mtime 单列；不安装、不建 worktree，所有 Python 带 `-B` 与 `PYTHONDONTWRITEBYTECODE=1`；本地测试代码树在可执行目录，`TMPDIR` 指向 tmpfs，日志首行打印 Python 版本与 `TMPDIR`。
10. **变异（若 S7 跑）：** 未变异对照先行且必须通过；副本不放在 `noexec` 挂载上；killed 须核对为与变异相关的断言。
11. **`--registration`：** 继续显式传 `--default-branch origin/main`。
12. **禁令持续有效：** 不对任何真实路径（含 RES-1）运行 `kos_cleanup --apply`；不做任何真实 lease 或 adapter 操作。解除条件按 G-1、G-2、G-3 的前置条件，外加 [E1] §6 原有各条。
13. **open 计数：** 每次 merge 前 216 + N 个 ID 中 open 为 0（§7.4 第 9 项），清单记入该 PR 的 History。

## 5. S7 Entry（本文件确认后生效）
- S7 Entry 为“S6 与 FIX-1 已合并，且本文件已确认（FIX-1 的 17 个 finding 按 M-03 处置，open 0）”。
- S7 只做 phase doc §3.2 S7 行的合同与登记表工作，外加第 4 节各项；不改任何代码、测试（`tests/test_kos_contract_registry.py` 与 vrows fixture 除外）或 schema；不开始 FIX-2 的实现（FIX-2 草案在 S7 登记表完成后起草，另行交你确认）。
- 合并：全部 check 绿且 open 为 0 后 squash-merge（`--match-head-commit <最终 head>`，不带 `--delete-branch`），**保留 S7 分支**，由 S8 按 T1 删除并写回（phase doc §3.2 S7 行）。merge 依据 `PD-KOS-WORKSPACE-001-PHASE-R2#M-S1..S9`，§3.1 全部条件不变。

## 6. 分支处理
- **RES-17（`kos-workspace-001/r2-fix-1-e1-batch`）：**
  - S7 PR 的第一个提交中，从非循环来源把 `pr_ref` 补成 `{number: 26, head_sha: 9f9f56e405875c7bb40729739594257fd4903796, merge_commit: 6878b9a13c1f84e9904044d059cd9473878ae7ef, merge_authorization_ref: PD-KOS-WORKSPACE-001-PHASE-R2#M-S1..S9}`；来源为 pulls/26、activity `45315309959`（creation，after `9050a99`）与 `45317361227`（push `9050a99 → 9f9f56e`）、branches GET。
  - S7 第一个推送提交全绿且 open 为 0 之后，按 T1 用 `git push origin --delete refs/heads/kos-workspace-001/r2-fix-1-e1-batch` 删除，不带 force；核对 activity `before` = `9f9f56e405875c7bb40729739594257fd4903796`；24 小时内在 S7 PR 中写回（`released`，`method: receipt`）。依据 `AUTH-KOS-WORKSPACE-001-R2-BRANCH-DELETE`（有界类别 `kos-workspace-001/r2-`，`merge_authorizations` 含 `#M-S1..S9`），§7.4 人工核对为准，`--branch-delete-check` 只作辅助。
- **S7 分支：** 在 S7 PR 第一个推送提交中登记（T0，PR 内写 `pr_ref.number`）；合并时保留，由 S8 按 T1 删除并写回。有界类别加 S7 后为 10 行（RES-9..18），不超过 15。
- **禁令不受本节影响：** 两项禁令持续有效。
