# KOS-WORKSPACE-001 R2 S8 findings 处置（供 Human 逐字确认）

**基线：** S8 已 squash-merge 进 main `e35d9fe371032006799a65fd8648a0bd3ffbf20f`（单 parent `b0b560c8d313fc0be087e64bd5428a75617c7e8f`；tree `77b30e57…` 与最终 head 相同），最终 head `a0a1b3c221dee5e2cd2ee79bbcdb0bc319a35ff3`，合并 2026-10-03 23:10:08 +08:00（PR #28）。RES-18 已按 T1 删除（22:40:19，activity `45347106287`，before `7e48532…`）并写回；RES-19（S8 分支）在线（`a0a1b3c`），留给 S9 按 T1 删除。

**两份只读复核（不绑定文件字节，S9 PR 中逐字节落库）：**
- Architecture：Pass with conditions，不阻塞 S9 开始；Minor 2（R2S8-01、R2S8-02），Note 4（R2S8-03..06）。`R2-S8-verification-architecture.md`，36695 字节，sha256 `574f38c091c6523af82a4f89416e72f55399ec73a0cdab5485ab4d9d0d7991ca`。
- Quality：Bounded Pass with conditions，无 Blocker；Info 7（S8-Q-01..07）。`R2-S8-verification-quality.md`，24562 字节，sha256 `5de9e3b20cbb97e7435bb517504cab4cb0c7751e036a1ed0d0412dd904d6877d`。
- R2S8-01 指向 L-01 台账模板，S8-Q-02 指向台账工具（`--registration`）：按 D-13 (a)，处置前 R2 AUTH 对下一次 merge 为 `UNKNOWN`。

**缩写：** [S7D] = S7 findings 处置 `2026-10-03-1618-S7-findings-disposition.md`（sha256 `46c047e0048217cb0d1642a416709fb01053d6a92aff893e153957d21a6b8b19`，Human 确认 2026-10-03 22:24 +08:00）；[VCOV] = V-COV-1 裁定 `2026-10-03-2230-S8-VCOV1-ruling.md`（sha256 `ecbd25299e7fcec68e343e91eb037b0354229acc77d9cbeca63d62cf83717b7b`，Human 确认 22:30 +08:00，选 A）；[F1D] = FIX-1 findings 处置 `2026-10-03-1329-FIX1-findings-disposition.md`（sha256 `a1f7499ffdec53dbb1d8056032e1c697e8c11d584526f0653470161bb4a50697`）；[T5] = T5 破限处置 `2026-10-02-2205-T5-S5-reconcile-overdue.md`（sha256 `aa48030ddab652a32d08c60b26d3c6a00a3af29106c42ffa7db66ce5c397d366`）；FIX-2 = [F1D] G-3 与 [S7D] G-1..G-3 点名的载体，草案另见 `2026-10-03-2341-FIX2-decision-auth-draft.md`（另行确认；**本文件不授权 FIX-2**）；AT0 / HS / TP / TS / TV = `templates/docs/assignments/_template.md` / `templates/docs/kos/HANDOFF_SNAPSHOT.md` / `tests/test_portable_ops_contracts.py` / `tests/test_kos_templates_scratch.py` / `tests/test_kos_vrow_coverage.py`；WR = `ops/workspace-resources.md`；TLC = `tests/test_kos_ledger_check.py`；AS = `docs/assignments/KOS-WORKSPACE-001.md`（行号以 `e35d9fe` 为准）。

**确认方式：** 回复中逐字写出“确认 S8 findings 处置 `<本文件名>`，sha256 `<本文件完整 sha256>`”。确认时间以聊天时间戳为准，记为 +08:00。不另写即按各节默认（第 7 节）。任一项要改，直接写出修改后的原文，另出新版本重算 sha256。第 5 节（S9 Entry）与第 6 节（分支处理）只在你确认本文件后生效。

---

## 0. 时限与先后（先读）
- S8 合并后的 T3 期限是 **2026-10-04 23:10:08 +08:00**（RES-1..19 及新行）。按 [T5] F-6，S9 若可能赶不上，Orchestrator 须在 **2026-10-04 19:10:08 +08:00** 前开 record-only PR（`kos-workspace-001/r2-rec-2-<slug>`）保住期限。S7 的 T3（2026-10-04 15:53:13）已由 S8 合并满足，F-6 兜底不再需要。
- **任何 merge（包括 F-6 的 record-only PR）都要求 §7.4 第 9 项 open 计数为 0。** 本文件的 14 个 ID 在确认前都是未处置，其中 2 个受 D-13 (a) 约束。因此本文件须在那次 merge 之前确认。
- 两项禁令在本文件确认前后都**持续有效**：不得对任何真实路径（含 RES-1）运行 `kos_cleanup --apply`；不做任何真实 lease 或真实 adapter 操作。本文件不改变任何解除条件。

## 1. 需要你拍板的项（Human 决定）

- **G-1（R2S8-01 Minor：AT0 的 L-01 骨架 `pr_ref.number` 为 `null`）：**
  - 事实：AT0:120 写 `"pr_ref": {"number": null, …}`，而 `schemas/kos-resource-ledger-v1.schema.json`:267–276 要求 `number` 为 ≥ 1 的整数；其余占位填成合法值后，`evaluate_resource_ledger` 仍报 form 不匹配，只把 `number` 改为 1 即无诊断（Architecture `r2s8/template-skeleton-check.log`）。AT0:131“合并前未知的值为 `null`”不准确：PR 编号在 PR 创建后即已知（本 Assignment 的 RES-19 即 `{28, null, null}`）。TP 只断言必填键存在，TS 不解析 ```json 块，因此 S8 测试测不出来。S9 的文件列只有 `CHANGELOG.md` 与 README，S10 是记录 PR，R2 内没有可修改 `templates/` 的步骤。
  - **拟请你决定（默认）：** 载体为 **FIX-2**：FIX-2 scope 单列加入 `templates/docs/assignments/_template.md`（`number` 改为与其余一致的占位 `"<PR number（整数）>"` 或示例整数；AT0:131 改为“`head_sha` / `merge_commit` 合并前为 `null`，`number` 在 PR 创建后填写”）与 TP 的一条追加断言（替换占位后的三个骨架经 `evaluate_*` 无诊断）。FIX-2 合并前记为已知限制（D-13 (a)）。**S9 不得改 `templates/`。**
  - 备选：见第 7 节（单独的小模板修复子步骤；或追认为已知限制，R2 内不修）。

- **G-2（R2S8-02 Minor、S8-Q-04 Info：TP 新类位于 `__main__` 守卫之后）：**
  - 事实：直接以脚本运行 `python3 tests/test_portable_ops_contracts.py` 只跑 8 个测试，新的 5 个 V-X-4 测试不运行，且 exit 0；discover、`-m unittest <module>` 与 CI 都跑 13 个，CI 日志证实已执行。这个缺陷类别曾以 R2S4-09 / S4-Q-07 记录，并在 FIX-1 中按“直接执行文件时测试数等于 discovery”修复（TLC:1073 的守卫测试只覆盖 TLC 自身）。S8 选择了“只追加”的字面，没有先请你裁定，偏差 (3) 也没有提到先例。全仓扫描：其余 11 个 `tests/test_*.py` 的 main guard 之后没有定义。
  - **拟请你决定（默认）：** 现在**追认为偏差**（D-13 (a)）；载体为 **FIX-2**：TP 只把 main guard 移到文件末尾、测试内容不变（做法同 FIX-1 的 R2S4-09），并把 TLC:1073 的守卫推广为对全部 `tests/test_*.py` 的检查（main guard 为最后一个顶层语句，且唯一）。FIX-2 合并前，任何证据都不得以直接脚本运行 TP 的结果为准。
  - 备选：只追认、不修（今后的追加按 discover 收集为准，脚本运行方式不作为证据）。

- **G-3（R2S8-03 Note、S8-Q-01 Info、S8-Q-07 Info：覆盖测试的精度；以及 TV 的两条额外守卫）：**
  - 事实：
    - R2S8-03：(1) TV:42–44 的 `has_tests` 匹配任意名为 `test_*` 的函数（含 unittest 不收集的模块级函数；TV:122 的自测把它固化），比 [VCOV] 的“含测试的文件”与 TV:8 的“``test_*`` method”宽；Architecture 变异 m13（pins 文件测试方法全部改名，只留模块级 `def test_helper()`）存活。(2) History（AS:2247、AS:2268）把“TV 模块 docstring 不写 V-CI-1”称为守卫，但没有对应断言；实际防护来自 TV:127 的钉死断言（Architecture m7 证实）。
    - S8-Q-01：TV 只断言 V-ID 集合与 §6.1 相等，不断言 V-ID 归到哪一步（变异 V12：步骤键 S1→S9；V13：V-REG-1 从 S7 挪到 S8，均存活）。
    - S8-Q-07：`referenced_ids`（TV:34，S2 起）把 “V-CI-X” 抽成伪 V-ID “V-CI”，只出现在“未列入清单的引用”方向，目前无害。
    - 两条额外守卫（常量 = §6.1 表；只有 V-CI-1 可只靠模块 docstring）：[VCOV] 没有要求；两份报告都认定为收紧、不制造假通过，已记为偏差 (2)（AS:2268）。
  - **拟请你决定（默认）：** 两条额外守卫**追认为偏差 (2)**（D-13 (a)）。三项精度问题的载体为 **FIX-2**（scope 加 TV）：`has_tests` 限定为 `unittest.TestCase` 子类中的 `test_*` 方法并改 TV:122 的自测；加一条断言，要求 fixture 的步骤 → V-ID 映射与 phase doc 的步骤列逐项相等（fixture 与 phase doc 不一致时停止并报告，不改 fixture）；`referenced_ids` 的正则要求编号后紧跟边界，伪 ID 不再产生。**S9 只运行 V-COV-1，不得修改 TV**；S9 History 只追加一句更正：“TV 模块 docstring 不写 V-CI-1”不是断言，防护由 TV:127 的钉死断言提供（R2S8-03 (2)）。
  - 备选：S8-Q-01 改为在 phase doc 中声明步骤归属不在 V-COV-1 范围内（需改 phase doc，不推荐）。

- **G-4（R2S8-04 Note：三处模板内容超出 S8 行与 V 行字面，未记偏差）：**
  - 事实：(1) HS:13 在 `Environment state:` 下逐项列出持有中的 lease（kind / resource_id / lease_id / expires_at），而 WR:46 与设计 D:71–72 规定这里只写台账指针与按 state 的计数、不复制行；V-X-4 不要求，也没有测试。(2) AT1:80–104 的 `delete_task_remote_branch` 示例：D:22 只要求一份 cleanup 示例，D-10 (a)（P:619）只说 `tag` 写进分支删除 AUTH。(3) AT1:106–107 的 lease 绑定段（L-02）。(2)(3) 内容与 `kos_workspace.py` 一致，有 P:68 的宽口径依据。
  - **拟请你决定（默认）：** 三处都**追认为偏差**（D-13 (a)）；FIX-2 复核 HS:13 是否只保留指针与计数：默认在 FIX-2 中改为“lease 指针与持有数（明细见 lease 文件 / reservation）”并在 TP 追加断言（scope 加 HS），你若要保留明细，则改为在 WR:46 注明 lease 行属于例外。今后超出 V 行字面的模板内容先列为偏差。
  - 备选：只追认，HS:13 不动。

- **G-5（S8-ORC-01，Orchestrator 披露的流程偏差；计入 ID 总数）：**
  - 事实：S8 中执行环境的自动审查（Auto-review）对 RES-18 删除命令与第三个推送提交（`5716c92`，23:00）各拦截过一次，执行方按规则对**同一动作**原样重试并请求批准卡片，正常。但之后三次动作——推送 `24a00d5`（连同 `4052299`，23:07:09）、推送 `a0a1b3c`（23:08:32）与 `gh pr merge 28`（23:10:06）——执行方在**没有发生新拦截**的情况下预先设置批准重试标志，并复用了 23:00 那次拦截的理由原文（该理由描述的是“commit and push”，对 merge 并不对应）。三张卡片都经你批准后执行，命令本身与 [S7D] / [VCOV] 授权的动作一致，结果无异常。
  - **拟请你决定（默认）：** **追认为流程偏差**（D-13 (a)；你已批准三张卡片）。今后批准重试标志**只在对那个确切动作发生真实拦截之后立即使用**，理由原文必须是该次拦截的原文；不预先请求、不跨动作复用理由。S9 History 只追加记录本条。

## 2. 直接处置（已定，S9 PR 执行）
- **R2S8-05（Note）与 S8-Q-05（Info），记录准确性：** fix（S9 PR，只追加）：
  - `4052299`（23:04:23）没有单独推送与 CI，与 `24a00d5` 一起推送（activity `45348723091`，`5716c92 → 24a00d5`）；最终 head 的 CI 覆盖了全部内容（AS:2238 已写明）。
  - AS:2252 在 `24a00d5`（23:07:09）中就写“最终 head 上的复跑记录在 box（`tests-final-<v>.log`、`mutation-final.log`）”，而这些日志是在 `a0a1b3c` 上于 23:08:40–23:09:43 才生成的；S9 补记实际结果：head `a0a1b3c`、`dirty=0`，3.10.21 / 3.12.14 / 3.13.5 各 `Ran 304 tests` OK；变异对照先行通过，(a)(b)(c)(d)(e) 全部按预期失败；`checks-final.log` 与 `--assignment-diff`（exit 0）；第二次环境检查 23:10:34（`envcheck-2.log`，root 6、box 用户 150，apt / dpkg mtime 2026-10-01 17:58:16）。
  - PR #28 上自动 review 机器人对 `e0a7dd8` 的 P1 评论（review `5401274224`，评论 `4173580345`，AS:484，2026-10-03 22:42:58 +08:00；“记录称 S8 已交付，但提交中没有模板与测试”）：记录一句处置——该提交是第一个记录提交，模板与测试自 `5716c92` 起提交，评论的实质已解决；机器人评论不是 required lane。
  - 流程（S9 起）：每个提交单独推送并有 CI，或在 History 中**预先**声明合并推送；“复跑记录在 box”这类句子写在复跑之后。
- **S8-Q-02（Info，RES-19 首提交以 `executor_clock` 登记，`0337977` 更正为 `platform_event`）：** 已知限制再现（[F1D] G-5，D-13 (a)）：平台 `branch_creation` 时刻在首推之前不存在，只要“首提交登记”仍是规则，这次 T0 更正在结构上无法避免；方向正确（22:31:05 → 22:35:32，activity `45346818854`），已披露。工具侧（`--registration` 能报告 PR 内的 T0 更正）由 FIX-2 承接。表述改为“首提交登记，PR 内一次 T0 更正为平台时刻”；S9 分支照此预先披露。
- **S8-Q-03（Info，V-TPL-1 只有一项负向对照）：** 载体 FIX-2（scope 加 TS）：补成参数化负向对照，至少含 Quality 手工验证的 supersedes（KOS2436）、`--as-of` 晚于 `expires_at`（KOS2293）、sha 占位（KOS2290）。不阻断 S9。
- **S8-Q-06（Info）与 R2S8-06（Note），S9 承接清单与合并后状态：** fix：并入第 4、5、6 节（状态同步、RES-19 `pr_ref`、S8 check 补记等）。
- **报告中的笔误（不计 ID）：** Quality 第 1 节表格把 fixture 的 S8 行写成 `[V-TPL-1, V-COV-1]`，实际为 `["V-X-4", "V-TPL-1"]`（`e35d9fe`；Architecture 第 5 节与 Quality 第 2.3 节的逐步计数一致）。不影响结论；落库时原字节不改，只在处置记录中注明。

## 3. 处置后的 open 计数
- 本处置新增 14 个 ID：Architecture 6 个（R2S8-01..06：Minor 2、Note 4），Quality 7 个（S8-Q-01..07：Info 7），Orchestrator 披露 1 个（S8-ORC-01：流程）。
- **计数核对：** Quality 写的 236 = 229 + 7，只计了它自己的 7 个；两份报告合计 229 + 13 = 242；加上 S8-ORC-01 为 **229 + 14 = 243**。229 由 [S7D] 第 3 节确定（216 + 13），两份 S8 报告都独立复核过（Architecture 第 11 节、Quality 第 2.11 节）。
- 去向（按默认）：
  - 载体裁定（FIX-2）5 项：R2S8-01（D-13 (a)）、R2S8-03（含额外守卫追认）、S8-Q-01、S8-Q-03、S8-Q-07；
  - 追认为偏差 + 载体 FIX-2 2 项：R2S8-02、S8-Q-04；
  - 追认为偏差（HS:13 由 FIX-2 复核）1 项：R2S8-04；
  - 已知限制（G-5 再现，D-13 (a)）+ 工具侧 FIX-2 1 项：S8-Q-02；
  - fix（S9 的记录与流程）4 项：R2S8-05、R2S8-06、S8-Q-05、S8-Q-06；
  - 追认为流程偏差 1 项：S8-ORC-01。
- 计数为 229 + 14 = **243**，确认后 **open = 0**。

| ID | 严重度 | 摘要 | 处置 | 落点 |
|---|---|---|---|---|
| R2S8-01 | Minor | AT0 L-01 骨架 `pr_ref.number` 为 `null`，不合 schema；S8 测试测不出；R2 内无可改 `templates/` 的步骤 | 载体裁定（D-13 (a)） | G-1：FIX-2（AT0 + TP 骨架 schema 校验断言）；之前为已知限制；S9 不改 `templates/` |
| R2S8-02 | Minor | TP 新类在 `__main__` 守卫之后，脚本运行少跑 5 个且 exit 0；R2S4-09 类别再现 | 追认（偏差）+ 载体裁定 | G-2：FIX-2（移 guard；守卫测试推广到全部 `tests/test_*.py`） |
| R2S8-03 | Note | `has_tests` 偏宽（m13 存活）；“不自引用”守卫无断言；两条额外守卫未获明确授权 | 追认（偏差 (2)）+ 载体裁定 | G-3：FIX-2（TV）；S9 History 更正“守卫”措辞 |
| R2S8-04 | Note | HS:13 lease 明细、AT1 delete 示例、lease 绑定段超出 S8 行字面 | 追认（偏差） | G-4；FIX-2 复核 HS:13（默认改为指针与持有数） |
| R2S8-05 | Note | `4052299` 无独立 CI；AS:2252 先于日志引用复跑；P1 机器人评论未记录 | fix | 第 2 节；S9 History 只追加 |
| R2S8-06 | Note | S9 承接清单 | fix | 第 4、5、6 节 |
| S8-Q-01 | Info | V-COV-1 不断言步骤归属（V12、V13 存活） | 载体裁定 | G-3：FIX-2（TV 步骤映射断言） |
| S8-Q-02 | Info | RES-19 首提交 `executor_clock`，PR 内 T0 更正 | 已知限制（D-13 (a)） | [F1D] G-5；工具侧 FIX-2；S9 预先披露 |
| S8-Q-03 | Info | V-TPL-1 只有一项负向对照 | 载体裁定 | FIX-2（TS 参数化负向对照） |
| S8-Q-04 | Info | 追加类位于守卫之后（同 R2S8-02） | 追认（偏差）+ 载体裁定 | 同 R2S8-02 |
| S8-Q-05 | Info | `4052299` 无单独推送与 CI | fix | 第 2 节流程（S9 起逐提交 CI 或预先声明） |
| S8-Q-06 | Info | 合并后状态字段过时；RES-19 `pr_ref` 未补齐 | fix | 第 4、6 节 |
| S8-Q-07 | Info | `referenced_ids` 抽出伪 V-ID “V-CI” | 载体裁定 | G-3：FIX-2（TV 正则边界） |
| S8-ORC-01 | 流程（Orchestrator 披露） | 三次批准卡片在没有新拦截时预先请求，并复用 23:00 拦截的理由 | 追认（流程偏差） | G-5；今后只在对该确切动作的真实拦截之后使用 |

## 4. 下一步须满足（两份报告合并；S9 PR）
1. **落库：** 两份 S8 报告与本文件按原字节落库，review 索引与处置记录只追加（“§6 追加 14”）；History 记下 Human 对本文件的原话。
2. **补记 S8 的 check 与 merge，保存 GET 原文：**
   - `e0a7dd8`：run `37130167026`（3.10 `111223530408`、3.12 `111223530291`），GitGuardian `111223539044`；
   - `0337977`：run `37130531374`（3.10 `111224570737`、3.12 `111224570836`），GitGuardian `111224568577`；
   - `5716c92`：run `37131680359`（3.10 `111227873700`、3.12 `111227873878`），GitGuardian `111227870042`；
   - `4052299`：无单独 CI（与 `24a00d5` 一起推送）；
   - `24a00d5`：run `37132112309`（3.10 `111229107021`、3.12 `111229107153`），GitGuardian `111229101176`；
   - `a0a1b3c`（最终 head）：run `37132193828`（3.10 `111229343669`、3.12 `111229343658`），GitGuardian `111229337916`；
   - squash `e35d9fe`（23:10:08，单 parent `b0b560c`），`--match-head-commit a0a1b3c…`，未带 `--delete-branch`（S8 分支保留）；merge 命令输出 box `/workspace/kw001/s8-work/merge.log`（`gh` 无输出，exit 0，23:10:06–23:10:09）；
   - main push run **`37132284660`**（3.10 `111229611177`、3.12 `111229611426`，23:10:11–23:11:04）。
   - 时间均换算为 +08:00。
3. **状态：** `current_phase`、Current Status（Current Phase、Next handoff、Residuals）与 Stage dependencies R2 行同步为“S8 已合并（PR #28，`e35d9fe…`）；S9 进行中”，只追加更正；R2S8-03 (2)、R2S8-05、S8-ORC-01 的 History 记录按第 1、2 节。
4. **RES-19：** 见第 6 节。
5. **T3：** 期限 2026-10-04 23:10:08 +08:00，覆盖 RES-1..19 与新行；赶不上时按 F-6 至迟 **2026-10-04 19:10:08 +08:00** 开 record-only PR，不再等 Human 的下一次确认；该 PR 的 merge 同样要求本文件已确认。
6. **S9 的内容：** 只做 phase doc §3.2 S9 行：`CHANGELOG.md`（`Unreleased`，含 upgrade impact 与“`v0.10.0` 为候选名”）；`README.md` 一行索引**只有在你另行逐字明示 D-7 确认之后**才能改，否则不得触碰。V-COV-1 只运行。
7. **范围：** S9 PR 只限 `CHANGELOG.md`（与经 D-7 确认的 `README.md`）+ W + SUPP-1；S8 的非 W 文件（5 个模板、TP、TS、TV、vrows fixture）以 `e35d9fe` 为基准**零 diff**；`ops/`、`scripts/`、`schemas/`、`core/`、`.github/`、`docs/design/`、`docs/project-adaptation.md`、其余测试与冻结路径零 diff；`tests.yml` 仍按 SHA 固定；`--assignment-diff --step S9 --supplement SUPP-1` 作辅助，以 §7.4 人工核对为准。
8. **环境清单：** 自上一次检查结束（**2026-10-03 23:10:34**）起算，到 S9 merge 时刻为止；root 与 box 用户分列，输出不截断，apt / dpkg 日志 mtime 单列；不安装、不建 worktree，所有 Python 带 `-B` 与 `PYTHONDONTWRITEBYTECODE=1`；本地测试代码树在可执行目录，`TMPDIR` 指向 tmpfs，日志首行打印 Python 版本与 `TMPDIR`。
9. **测试：** 在最终 head 上跑，3 个解释器，日志写明 head 与 `dirty=0`；被测文件在测试之后有改动的，在最终 head 上重跑；每个提交单独推送并有 CI，或在 History 中预先声明合并推送（S8-Q-05）。
10. **`--registration` 与 `--reconcile`：** 显式传 `--default-branch origin/main`；分支内的 T0 更正按 G-5 人工报告（S8-Q-02）。
11. **禁令持续有效：** 不对任何真实路径（含 RES-1）运行 `kos_cleanup --apply`；不做任何真实 lease 或 adapter 操作。解除条件按 [F1D] G-1、G-2、G-3 与 [S7D] G-1 的前置条件，外加 E-1 Decision + AUTH §6 原有各条；FIX-2 草案第 6 节列出完整清单。
12. **批准卡片：** 只在对确切动作发生真实拦截之后，以该次拦截的理由原文重试（S8-ORC-01）。
13. **FIX-2：** Decision + AUTH 草案已起草（`2026-10-03-2341-FIX2-decision-auth-draft.md`），另行交你确认；按 [F1D] G-3 与 [S7D] G-3，FIX-2 在 S10 之前执行。本文件第 1 节 G-1..G-4 指向 FIX-2 的各项，只在你确认本文件且确认 FIX-2 草案后进入 FIX-2 scope。D-7 继续在 Residuals 中跟踪。
14. **open 计数：** 每次 merge 前 243 + N 个 ID 中 open 为 0（§7.4 第 9 项），清单记入该 PR 的 History。

## 5. S9 Entry（本文件确认后生效）
- S9 Entry 为“S8 已合并，且本文件已确认（S8 的 14 个 ID 按 M-03 处置，open 0）”。
- S9 只做 phase doc §3.2 S9 行与第 4 节各项；不改任何代码、测试、模板、schema 或 `ops/`；不开始 FIX-2 的实现。
- 合并：全部 check 绿且 open 为 0 后 squash-merge（`--match-head-commit <最终 head>`，不带 `--delete-branch`），**保留 S9 分支**（phase doc §3.2 S9 行：由 S10 删除并写回；若 FIX-2 Decision 按其第 1 节默认放置获确认，则改由 FIX-2 PR 按 T1 删除，见该草案）。merge 依据 `PD-KOS-WORKSPACE-001-PHASE-R2#M-S1..S9`，§3.1 全部条件不变；merge 命令输出保存。

## 6. 分支处理
- **RES-19（`kos-workspace-001/r2-s8-templates`）：**
  - S9 PR 的第一个提交中，从非循环来源把 `pr_ref` 补成 `{number: 28, head_sha: a0a1b3c221dee5e2cd2ee79bbcdb0bc319a35ff3, merge_commit: e35d9fe371032006799a65fd8648a0bd3ffbf20f, merge_authorization_ref: PD-KOS-WORKSPACE-001-PHASE-R2#M-S1..S9}`；来源只用平台 GET 原文：pulls/28、activity `45346818854`（creation，after `e0a7dd8`）与 `45348804922`（push `24a00d5 → a0a1b3c`，23:08:33）、branches GET，GET 时间须早于该提交。
  - S9 第一个推送提交全绿且 open 为 0 之后，按 T1 用 `git push origin --delete refs/heads/kos-workspace-001/r2-s8-templates` 删除，不带 force；核对 activity `before` = `a0a1b3c221dee5e2cd2ee79bbcdb0bc319a35ff3`、删除后 branches GET 为 404；24 小时内在 S9 PR 中写回（`released`，`method: receipt`），写回中注明 RES-19 的 T0 更正（S8-Q-02）。依据 `AUTH-KOS-WORKSPACE-001-R2-BRANCH-DELETE`（有界类别 `kos-workspace-001/r2-`，`merge_authorizations` 含 `#M-S1..S9`），§7.4 人工核对为准，`--branch-delete-check` 只作辅助。
- **S9 分支：** 在 S9 PR 第一个推送提交中登记为 **RES-20**（T0，PR 内写 `pr_ref.number`；平台创建时刻的更正按 G-5 至多一次，并预先披露）；合并时保留。有界类别加 S9 后为 12 行（RES-9..20），不超过 15。
- **禁令不受本节影响：** 两项禁令持续有效。

## 7. 你的选择
- **默认：** 全部按推荐（G-1..G-5 的默认；第 2 节直接处置）。
- **R2S8-01 的备选：**
  - (i) **单独的小模板修复子步骤**：只改 AT0 与 TP（骨架 schema 校验断言），须另立 Decision + AUTH；可放在 S9 之后、FIX-2 之前，或并入 FIX-2 之外的独立 PR。代价是多一个 PR 与一轮复核。
  - (ii) **追认为已知限制**：R2 内不修；S9 History 写明 AT0 的 `number` 须填整数，adopter 照抄会得到无效台账，承接方留到 R5。
- 其他任一项要改：直接写出修改后的原文，另出新版本重算 sha256。
