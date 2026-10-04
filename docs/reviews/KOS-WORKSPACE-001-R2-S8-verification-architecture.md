# KOS-WORKSPACE-001 R2 S8（模板）合并后只读核验 — Architecture

| 项 | 值 |
|---|---|
| 审阅者 / 身份披露 | 审阅者为 `KOS Architecture Reviewer`（agent id `fcb4dac4-3537-48b6-9d1b-1659f0fe9f9e`），独立于执行线（iOS开发大师 / Executor），受 DoubleShy0N 指派为 Architecture reviewer。如实披露：与执行线共享同一台主机（box）与同一 gh 账号 `shchnk1103`。本报告不自行认定独立性，是否满足 required-independent 由 Human 最终判定。 |
| 核验时间 | 2026-10-03 23:13–23:32 Asia/Shanghai（+08:00；API 的 `Z` 时间均已换算） |
| 仓库 / main HEAD | `shchnk1103/kos-agent-kit`。`main` = `e35d9fe371032006799a65fd8648a0bd3ffbf20f`（tree `77b30e57…`），单 parent `b0b560c8d313fc0be087e64bd5428a75617c7e8f`，合并 2026-10-03 23:10:08（activity `45348899217` `pr_merge`） |
| PR #28 | 分支 `kos-workspace-001/r2-s8-templates`（RES-19），最终 head `a0a1b3c221dee5e2cd2ee79bbcdb0bc319a35ff3`（tree 同为 `77b30e57…`，与 squash 一致）；6 个提交 `e0a7dd8` → `0337977` → `5716c92` → `4052299` → `24a00d5` → `a0a1b3c`；创建 22:35:49，合并 23:10:08；没有打开的 PR |
| 授权链 | Human 2026-10-03 22:24 逐字确认 [S7D]（AS:2166–2167）→ S8 Entry（[S7D] 第 5 节）；Human 22:30 逐字确认 [VCOV]，选 A（AS:2204–2211）；merge 条款 `PD-KOS-WORKSPACE-001-PHASE-R2#M-S1..S9`；RES-18 删除依据 `AUTH-KOS-WORKSPACE-001-R2-BRANCH-DELETE` 与 [S7D] 第 6 节 |
| 方法 | 只用 `gh api` GET（含 tarball、contents、compare、check-runs、job logs、activity、reviews），未 clone，无任何 GitHub 写操作。`/workspace/kw001/**` 只读（读取 `human-seen/` 与 `s8-work/` 证据），未修改；执行方的自我评估不作为结论依据，各项均独立复核。自有副本 `r2s8/t-e35d9fe`（233 个 blob，与 tree 逐一比对 0 个不一致，无多余文件）；基线沿用 S7 轮已核验的 `r2s7/t-b0b560c`。全部 Python 运行带 `-B` 与 `PYTHONDONTWRITEBYTECODE=1`；变异只在我自建的 `/dev/shm/r2s8-*` 临时目录中进行；全套测试在 `r2s8/` 下的临时副本中运行（`TMPDIR` 为自建 `/dev/shm/r2s8-*`），跑完后与 tree `diff -rq` 无差异、无 `__pycache__`，已删除；`/dev/shm/r2s8-*` 已全部删除 |

**已核 sha256：**

| 文件 | sha256 |
|---|---|
| [S7D] `human-seen/2026-10-03-1618-S7-findings-disposition.md`（box 与落库） | `46c047e0048217cb0d1642a416709fb01053d6a92aff893e153957d21a6b8b19`，21009 字节，box mtime 16:18:30；box 与落库 `cmp` 一致；与 Human 22:24 原话中的 sha 一致 |
| [VCOV] `human-seen/2026-10-03-2230-S8-VCOV1-ruling.md`（box 与落库） | `ecbd25299e7fcec68e343e91eb037b0354229acc77d9cbeca63d62cf83717b7b`，2597 字节，box mtime 22:29:17；box 与落库 `cmp` 一致；与 Human 22:30 原话中的 sha 一致 |
| 我的 S7 报告（落库 `docs/reviews/KOS-WORKSPACE-001-R2-S7-verification-architecture.md`） | `716c48feaf23aae58c83ef215e573e163b18a40160ebe20a8a5a6e3a4e5fd501`，与本地原件 `cmp` 一致（逐字节） |
| Quality S7 报告（落库） | `748325f052836cf05e8c2cd62a884fb2bd1b479cb7ac93221fe50da230079124`，与 box `/workspace/kos-ws-001-review/R2-S7-verification-quality.md` `cmp` 一致 |
| AT0 / AT1 / HS（173 / 107 / 21 行） | `7cff5f52…6ac9e960` / `1c37dfcc…040e982e` / `7c40e44c…65b85544` |
| `_plan_template.md` / `_phase_template.md`（57 / 74 行） | `68f54fea…6b9dbef7` / `3166004d…3d5c3d53` |
| TP / TS / TV / vrows fixture（211 / 114 / 140 / 14 行） | `1fc7645a…84225115` / `0fa43278…249cc8bf` / `ffa7dd06…429fe675` / `69175cc4…156decec` |
| `tests/test_ci_workflow_pins.py`（零 diff） / AUTH branch-delete（零 diff） | `59ab137e…61578da9` / `84d2e632…7921a26d` |
| Assignment（2295 行）/ R2 evidence @e35d9fe | `83714906…b78727c6` / `042bf638…6d9f8354` |

History 中记录的 9 个 S8 文件的行数与 git blob 前缀（AS:2239–2248）与我的副本逐一相等。

**缩写：** AS = `docs/assignments/KOS-WORKSPACE-001.md`；EV = `docs/evidence/KOS-WORKSPACE-001-R2-implementation.md`；DS = `docs/reviews/KOS-WORKSPACE-001-R1-disposition.md`；RI = `docs/reviews/KOS-WORKSPACE-001-R1-review-index.md`；AT0 = `templates/docs/assignments/_template.md`；AT1 = `templates/docs/authorizations/_template.md`；HS = `templates/docs/kos/HANDOFF_SNAPSHOT.md`；TP = `tests/test_portable_ops_contracts.py`；TS = `tests/test_kos_templates_scratch.py`；TV = `tests/test_kos_vrow_coverage.py`；TLC = `tests/test_kos_ledger_check.py`；WR = `ops/workspace-resources.md`；KW = `scripts/kos_workspace.py`；LS = `schemas/kos-resource-ledger-v1.schema.json`；P = phase doc `docs/design/kos-workspace-001-phase-R2.md`；D = 设计 `docs/design/kos-workspace-001-resource-ledger-lease-planning-rev1.md`；[E1H] = `human-seen/2026-10-02-2348-E1-fix-Decision-AUTH.md`；[S7D]、[VCOV] 见上表。行号除另注外以 `e35d9fe` 为准。

## 1. 结论

**Pass with conditions。不阻塞 S9 开始；S9 的 merge 须先按 M-03 处置本报告 R2S8-01..06（§7.4 第 9 项 open 0）。** 新增 Minor 2、Note 4，无 Blocker。两项禁令（真实路径 `kos_cleanup --apply`；真实 lease / adapter）继续有效，本 PR 未改变任何解除条件。

- **范围合规。** `b0b560c → e35d9fe` 共 17 个文件（+1516 / −12），全部在 S8 文件列（P:144）、W、SUPP-1 第 5、6 项内。`ops/`、`scripts/`、`schemas/`、`.github/`、`core/`、P、D、`docs/project-adaptation.md`、`docs/authorizations/`、Decision 正文、README、AGENTS、其余测试（含 `test_ci_workflow_pins.py`）全部零 diff。模板只增不删（三个既有模板删除行 0）。
- **落库逐字节一致。** [S7D]、[VCOV]、我的 S7 报告（`716c48fe…`）、Quality S7 报告（`748325f0…`）均 `cmp` 一致；DS、RI、EV 为严格字节前缀扩展。
- **V-COV-1 选项 A 忠实。** fixture 追加 S8 行并补 `"S1": ["V-CI-1"]`；计数规则扩到含测试文件的模块 docstring；全量相等断言 = P §6.1 的 60 个 V-ID；`test_ci_workflow_pins.py` 零 diff；按 D-13 (a) 记偏差（AS:2210、AS:2268）。执行方另加的两条守卫只收紧不放宽，已记为偏差 (2)；我做的 13 个变异杀死 12 个，存活 1 个（R2S8-03）。
- **测试与 CI。** 本地 3.10.21 / 3.12.14 / 3.13.5 各 `Ran 304 tests` OK（292 + 12）；托管 CI 在全部 5 个推送提交与 squash 上 success，最终 head 与 squash 的 3.10 / 3.12 各 `Ran 304 tests` OK，`WorkspaceTemplateTests` 5 项、`TemplatesScratchRootTests` 4 项在四个 job 中都执行了。`kos_validate`（scratch 根）exit 0，只有 KOS2006；`--consistency` exit 0（19 行）。
- **分支与期限。** RES-18 按 T1 删除（activity `45347106287`，before `7e48532`，在首推 CI 全绿之后），pr_ref `{27, 7e48532…, b0b560c…}` 与平台一致；RES-19 在线（`a0a1b3c`），pr_ref `{28, null, null}` 待 S9 补齐；RES-1..19 无漂移。S7 的 T3 已满足；S8 的 T3 为 **2026-10-04 23:10:08 +08:00**，F-6 兜底 **19:10:08**。
- **主要问题。** (1) Assignment 模板的 L-01 骨架把 `pr_ref.number` 写成 `null`，不符合 schema，S8 测试测不出来，而且 R2 之后的步骤都不能再改 `templates/`（R2S8-01）。(2) TP 的新测试类放在 `__main__` 守卫之后，直接以脚本运行该文件时只跑 8 个测试（discover 跑 13 个），且 exit 0。这个缺陷类别曾以 R2S4-09 / S4-Q-07 在 FIX-1 中修复过（R2S8-02）。

## 2. 授权与基线

| 依据 | 位置 | 本 PR 的使用 | 核验 |
|---|---|---|---|
| [S7D] Human 22:24 逐字确认 | AS:2166–2203；DS:911 起“§6 追加 13” | S8 Entry、第 4 节各项、第 6 节分支处理 | 原话中的文件名与 sha256 与 box 文件一致；按默认 G-1..G-4 |
| [VCOV] Human 22:30 逐字确认，选 A | AS:2204–2211 | fixture 补登、计数规则、D-13 (a) 偏差、3 个必做变异 | 首个提交 `e0a7dd8`（22:35:31）在裁定之后；裁定前没有分支、提交或推送（AS:2206；activity 中 `branch_creation` 是 22:35:32） |
| `#M-S1..S9` | P:144（S8 行） | squash-merge #28 | Entry“S7 已合并”满足；open 0（229 个 ID）；最终 head CI 全绿（23:09:39）早于 merge（23:10:08） |
| BRANCH-DELETE AUTH | `docs/authorizations/KOS-WORKSPACE-001-R2-branch-delete.md`（零 diff） | 删除 RES-18 | `active` / `unconsumed`，`expires_at` 2026-12-31T23:59:59+08:00；有界类别 RES-9..19 共 11 行 ≤ 15 |
| FIX-2 | [S7D] 第 5 节“可起草”、AS:485 | 未起草（`/workspace/kw001/human-seen/` 与 `drafts/` 中都没有） | [S7D] 不要求 S8 起草，**不算缺项**；但 FIX-2 现在承接的项很多（见第 14 节），也是两项禁令的解除前置条件 |

## 3. 文件范围（b0b560c → e35d9fe，17 个文件，+1516 / −12）

| 文件 | 变化 | 归属 | 判定 |
|---|---|---|---|
| AT0、AT1、HS | 插入（删除行 0）：AT0 加 L-02 / L-01 / F-01 三节 ```json 骨架（AT0:80–160）；AT1 加非阶段 AUTH 形式（AT1:44–107）；HS 加 3 行（HS:12、13、15） | S8 文件列 | 合规；但见 R2S8-01、R2S8-04 |
| `templates/docs/plans/_plan_template.md`、`_phase_template.md` | 新增 57 / 74 行，带 Revision log、不写可变状态头 | S8 文件列 | 合规 |
| TP | 字节前缀追加类 `WorkspaceTemplateTests`（TP:99–211，5 个测试） | S8 文件列（“只追加断言”） | 合规（字节前缀）；位置见 R2S8-02 |
| TS | 新增 114 行，4 个测试（V-TPL-1） | S8 文件列 | 合规 |
| TV | +78 / −2（`test_docstrings()` 签名与 glob 两行改写，用于加 `tests_dir` 参数） | S8 文件列（“加入全量相等断言”）+ [VCOV] A | 计数规则的扩展有 [VCOV] 授权；两条额外守卫见第 5 节 |
| vrows fixture | 追加 S8 行与 S1 行（S7 行只多一个逗号） | S8 文件列 + [VCOV] A | 合规 |
| AS | envelope `current_phase`、`updated_at`、台账（RES-18 写回、RES-19）；Current Status；派生表；Stage dependencies；History AS:2148–2272 | W / SUPP-1 第 5 项 | 合规 |
| EV、DS、RI | 追加（字节前缀扩展） | W / SUPP-1 第 6 项 | 合规 |
| 落库：[S7D]、[VCOV]、两份 S7 报告 | 新增 | SUPP-1 第 6 项 | 逐字节一致 |

**零 diff（`diff -rq` 全树）：** `ops/`（S7 交付不动，符合 [S7D] G-1）、`scripts/`、`schemas/`、`.github/`（`tests.yml` 仍按 SHA 固定）、`core/`、P、D、`docs/project-adaptation.md`（符合 G-3：归 FIX-2）、全部 AUTH 与 PD、`README.md`、`AGENTS.md`、其余全部测试与 fixture（含 allowlist）。

**对照 S8 行逐项审查模板新增内容：** P:144 只列文件；内容依据是 P:68（“Assignment / Authorization / Handoff Snapshot 模板字段，plan / phase 模板”）、P:387（V-X-4：台账指针 / 按 state 计数 / extension 引用的 AUTH 行）、D:22（字段骨架 + “一份 cleanup Authorization 示例”）、D:24（plan / phase 模板）、P:619 D-10 (a)（`tag` 加进模板与示例，以及 cleanup / 分支删除 AUTH）。L-01 / L-02 / F-01 骨架、cleanup 示例、plan / phase 模板、HS:12 与 HS:15 都有依据。超出字面的有 3 处：HS:13 的“Environment leases”行、AT1:80–104 的 delete 示例（D-10 (a) 只说“tag 写进……分支删除 AUTH”，D:22 只要一份 cleanup 示例）、AT1:106–107 的 lease 绑定段。三处都没有作为偏差记录（R2S8-04）。

## 4. 落库与 [S7D] 逐项落实

| [S7D] 项 | 要求 | 落点 | 判定 |
|---|---|---|---|
| G-1 R2S7-01 / S7-Q-01..03 / S7-Q-06 `ops/` 部分 | 载体为 FIX-2，scope 加 WR / CR / TR；S8 不改 `ops/` | AS:2180–2184 | 忠实；`ops/` 零 diff。FIX1-Q-01 的前置条件按 [F1D] 第 3 节表更正：解除 `--apply` 前须杀死 9 个清理存活变异（含 QB4c、QH6）；QL14 / QL15 是解除真实 adapter 的前置条件（AS:2180–2181） |
| G-2 R2S7-03 | 以 History 为准：FIX-2 单列 schema 项 | AS:2185–2186 | 忠实；E1F 未改（append-only） |
| G-3 R2S7-04 | FIX-2 单列 D-7 项，需 Human 逐字确认 D-7；同步 Residuals 与 AS:461 | AS:2187–2188；Residuals AS:486（“待处理项”）；Material non-claims AS:484（旧文本更正） | 忠实 |
| G-4 R2S7-02 | 追认偏差，注明来源 [S6D] R2S6-10 / S6-Q-07 | AS:2189–2191（[S6D] sha `1345291c…`） | 忠实 |
| 第 2 节 R2S7-06 | WR 339 行 / `bed68790…` / blob `5240d7bf…`；CR `28bcd5af…` / blob `e1c6480a…`；TR sha 全长；15:00 口径 | AS:2175–2179 | 逐值与我 S7 轮副本一致；今后 `updated_at` 不晚于提交时刻：本 PR 的 `updated_at` 23:07:00 ≤ 最终 head 提交 23:08:32，满足 |
| 第 2 节 R2S7-05 | record | AS:2192 | 忠实 |
| 第 2 节 S7-Q-04 | 最终 head 上跑测试与变异，`dirty=0`；环境窗口到 merge | AS:2193、AS:2249–2252、AS:2262 | box 证据有：`tests-final-<v>.log` 与 `mutation-final.log` 首行均为 `head a0a1b3c… dirty=0`（23:08:40–23:09:43），`envcheck-2.log` 在 23:10:34（merge 后）。但仓库记录中没有这些结果（R2S8-05） |
| 第 2 节 S7-Q-05 | RES-18 写回注明 T0 更正 | AS:2194、AS:2232；RES-18 `release_evidence.summary` 末句 | 忠实 |
| 第 3 节 | 216 + 13 = 229，open 0 | AS:2200、AS:2267；DS:948 | 忠实（第 11 节独立核对） |
| 第 4 节第 2 项 | 补记 S7 的 check 与 merge 日志 | AS:2148–2165 | 与我 S7 轮核验的 run / job ID 一致；merge 日志路径 `/workspace/kw001/s7-work/merge.log` 已记 |
| 第 4 节第 3 项 | `current_phase` 与 Current Status 同步 | AS:10、AS:483–486、AS:688 | 已同步为“S7 merged；S8 in progress”。合并后 `main` 上仍写“S8 in progress”，按惯例由 S9 同步（承接项） |
| 第 4 节第 6 项 / 第 5 节 | S8 只做 P:144；V-COV-1 变异 | 第 3、5 节 | 忠实；[VCOV] 的偏差如实记录 |
| 第 4 节第 8–11 项 | 执行规则与禁令 | AS:2201–2203、AS:2266 | 声明与我的环境观察一致（第 12 节） |
| 第 6 节 | RES-18 pr_ref；T1 删除；RES-19 T0 | AS:2195–2199、AS:2212–2234 | 忠实（第 9 节） |

## 5. V-COV-1（选项 A）

| 检查 | 方法 | 结果 |
|---|---|---|
| 是否忠于裁定文本 | 对照 [VCOV] 选项 A 与 TV、fixture | fixture `"S8": ["V-X-4", "V-TPL-1"]`、`"S1": ["V-CI-1"]`（fixture 只追加）；TV:48–50 统计模块 docstring 的条件是“含测试”；TV:102–109 全量相等（缺 / 多 / 重复 / 长度 60）；`test_ci_workflow_pins.py` 零 diff；D-13 (a) 偏差写在 AS:2210、AS:2268 (1)。**忠实** |
| 额外守卫 1：常量 = P §6.1 表 | TV:24–30 硬编码 60 个；TV:54–75 解析 P §6.1 首列；TV:111–114 | [VCOV] 没有要求，属收紧：P 的 V 表改了而常量没改，就会失败。不会掩盖失败 |
| 额外守卫 2：只有 V-CI-1 可以只靠模块 docstring | TV:126–130（`module_only == ["V-CI-1"]`）；TV:127 钉死 `test_ci_workflow_pins.py::<module>` | [VCOV] 没有要求，但这条守卫是**必要的反放宽**：选项 A 会让 8 个测试文件的模块 docstring 都计入（执行方 mutation (c) 输出可见 `test_kos_cleanup.py::<module>` 等引用了大多数 V-ID），没有它，其余 59 个 V-ID 只靠模块 docstring 也能通过。它把这 59 个恢复为必须有测试方法 docstring 引用。已记为偏差 (2)（AS:2268） |
| 执行方称的“不自引用”守卫 | AS:2247、AS:2268 | TV 中**没有**对应断言，只是在 `4052299` 中改了 TV 自己的 docstring 文本。实际起防护作用的是 TV:127 的钉死断言（我的 m7 证实）。记录措辞偏强（R2S8-03） |
| 必做变异（[VCOV]） | 执行方 `mutation-final.log`（head `a0a1b3c`，`dirty=0`，对照先行） | (a) 删 V-TPL-1、(b) 加 V-X-6（且在 docstring 中引用）、(c) 临时副本去掉 pins 模块 docstring 中的 V-CI-1，全部失败；另有 (d) V-X-4、(e) V-TPL-1 的变异 |
| 本审独立变异（`/dev/shm` 副本，对照先行 OK；日志 `r2s8/mutation-arch.log`） | 13 个 | 杀死 12 个：m1 删 V-TPL-1；m2 加未被引用的 V-X-6；m3 加 V-X-6 且在 TP docstring 中引用；m4 V-X-4 重复登记；m5 S1 行改为 V-X-6；m6 pins docstring 去掉 V-CI-1；m7 m6 且在 TV 模块 docstring 中加 V-CI-1（自引用）；m8 去掉 `has_tests` 条件；m9 不再统计模块 docstring；m10 常量删 V-CI-1；m11 删 P §6.1 的 V-TPL-1 行；m12 把 V-REG-1 从 TR 方法 docstring 移到模块 docstring。**存活 1 个：** m13 把 pins 文件中的测试方法全部改名为 `check_*`，再加一个模块级 `def test_helper(): pass`，V-COV-1 仍通过（R2S8-03） |
| 存活原因 | TV:42–44 | `has_tests` 用 `ast.walk` 匹配任意名为 `test_*` 的函数，包括 unittest 不会收集的模块级函数；TV:122 的自测把模块级 `def test_a()` 当作“含测试”固化了下来，与 TV:8 的“defines at least one ``test_*`` method”不一致。测试方法 docstring 的计数（S2 起）也是同一语义 |

结论：选项 A 的实现忠于裁定；两条额外守卫没有得到明确授权，但都是收紧不是放宽，不改变设计，不会制造假通过，并已作为偏差记录。只有 `has_tests` 谓词比“含测试的文件”宽（Note）。

## 6. 模板对照 schema 与代码

| 模板内容 | 对照 | 判定 |
|---|---|---|
| AT0 L-02 reservation 骨架 | `evaluate_environment_reservation`（KW:724） | 填入占位后无诊断 |
| AT0 L-01 ledger 骨架（AT0:103–124） | LS:267–276（`pr_ref.number` 为 `integer`、`minimum: 1`）；KW:605 | **原样不合规**：`"number": null`。我把其余占位符都填成合法值后，`evaluate_resource_ledger` 仍报 `$: does not match exactly one kos.resource-ledger form`；只把 `number` 改为 1 就无诊断（`r2s8/template-skeleton-check.log`）。AT0:131 写“`pr_ref` 合并前未知的值为 `null`”，但 PR 编号在 PR 创建后就已知（本 Assignment 的 RES-19 就是 `{28, null, null}`）（R2S8-01） |
| AT0 F-01 planning 骨架 | `evaluate_planning(..., 'assignment_extension')`（KW:831） | 除占位符外合规 |
| TP 对骨架的测试 | TP:170–199 | 只断言 schema 必填键存在、`version` 为 `1.0`、没有 unknown / todo 字面值；不做 schema 校验，因此测不出 R2S8-01。TS（V-TPL-1）只解析 `kos-record` 块，不解析 ```json 块 |
| AT1 cleanup 示例 | `kos_workspace.CLEANUP_FLOOR`（18）+ `tag`；`future_rows` 键对照 KW:630–642 | 一致（TP:155–159） |
| AT1 delete 示例 | `DELETE_FLOOR`（11）；键对照 KW:704–721 | 一致（TP:161–162） |
| HS:12 台账指针与按 state 计数 | WR:46；D:71–72；P:387 | 一致；6 个 state 与 LS 枚举相等（TP:136） |
| HS:13 Environment leases | WR:46“`Environment state:` 只写台账指针与按 `state` 的计数，不复制行”；D:71 | 在 `Environment state:` 下逐项列出持有中的 lease（kind / resource_id / lease_id / expires_at），P:387 与 V-X-4 都没有要求，也没有测试（R2S8-04） |
| HS:15 extension 引用的 AUTH 行 | P:387；WR（extension 引用只是指针） | 一致 |
| plan / phase 模板 | PL（不写可变状态头、Revision log、substantive / editorial） | 一致；TP:201–211 有断言 |

## 7. 披露的偏差

| 偏差（AS:2268–2270） | 判定 |
|---|---|
| (1) V-COV-1 选项 A | 有 [VCOV] 授权；实现忠实（第 5 节） |
| (2) TV 两条额外守卫 | 没有明确授权；属收紧，并作为偏差记录。“不自引用”这一条没有对应的断言（R2S8-03） |
| (3) TP 新类在 `__main__` 守卫之后 | 属实，文件内注释写明（TP:99–100）。但没有提到这个缺陷类别曾以 R2S4-09 / S4-Q-07 在 FIX-1 中修复，也没有像 V-COV-1 那样在动手前请 Human 裁定（R2S8-02） |
| (4) 第一个提交的 KOS3102 | 属实，`0337977` 已消除 |
| (5) 状态同步 | 属实 |
| (6) 裁定前停止一次 | 属实；RES-18 删除命令被执行环境的自动审查拦截后，经 Human 批准卡片原样执行（AS:2270），删除命令与 activity 相符 |
| 未披露 | HS:13 与 AT1 delete 示例 / lease 段超出 S8 行字面（R2S8-04）；`4052299` 没有独立 CI，AS:2238 写明了“一并推送”；AS:2252 在 `24a00d5`（23:07:09）中就引用了最终 head 的复跑日志，这些日志实际在 23:08:40–23:09:43 才生成；PR #28 的自动 review 评论（P1）没有记录（R2S8-05） |

## 8. 测试、记录校验与托管 CI

| 项 | 结果 |
|---|---|
| 本地全套（自有副本，`TMPDIR` 为自建 tmpfs 目录，用后删除） | 3.10.21 / 3.12.14 / 3.13.5 各 `Ran 304 tests` OK（292 + 12：WorkspaceTemplateTests 5、TemplatesScratchRootTests 4、TV 新增 3），`test_h01_validation.sh` 通过 |
| 运行方式对计数的影响（3.12） | `python3 -B tests/test_portable_ops_contracts.py`：`Ran 8 tests` OK（新类 5 项**全部未运行**，exit 0）；`python3 -m unittest tests.test_portable_ops_contracts`：13；`unittest discover -s tests -p test_portable_ops_contracts.py`：13；`tests/run.sh`（discover）：304 |
| `kos_validate`（scratch 根：`templates/` + AS + 10 份 Decision + 6 份 AUTH（另有模板自带的两个 `_template.md`），`--as-of` 23:08:00 与 23:30:00） | exit 0，`structural_result: pass`，只有 KOS2006（`.kos/project.json`）；只放 `templates/` 的根同样只有 KOS2006 |
| `kos_ledger_check --consistency --accept-proposed --records-root docs/assignments KOS-WORKSPACE-001` | exit 0，19 行，11 列，声明省略 3 列（`created_at_source`、`pr_ref`、`release_evidence`），只有 3 条 info 级 KOS3418 |
| 托管 CI（workflow `.github/workflows/tests.yml:18–27`：3.10 / 3.12 矩阵，`bash tests/run.sh`） | `e0a7dd8` run `37130167026`（22:35:52–22:36:46；GitGuardian `111223539044`）；`0337977` `37130531374`；`5716c92` `37131680359`；`24a00d5` `37132112309`；`a0a1b3c` `37132193828`（3.10 `111229343669`、3.12 `111229343658`，23:08:38–23:09:39；GitGuardian `111229337916`）；squash push `37132284660`（3.10 `111229611177`、3.12 `111229611426`，23:10:11–23:11:04）。全部 success。`4052299` 的 check-runs `total_count` 为 0 |
| CI 是否执行了新类 | 四个 job 日志 | 均 `Ran 304 tests` / `OK`；`WorkspaceTemplateTests` 5 项、`TemplatesScratchRootTests` 4 项逐项出现；没有 `... skipped` 的测试（日志中的 “skipped” 只出现在测试描述文本里）。**托管 CI 没有静默跳过** |

## 9. 分支

| 项 | 证据 | 判定 |
|---|---|---|
| RES-18 T1 次序 | [S7D] 确认 22:24 → 首推 `e0a7dd8` 22:35:32（activity `45346818854`）→ CI 全绿 22:36:46 → open 0（229）→ 删除 22:40:19（activity `45347106287`，`branch_deletion`，`before` `7e48532adc3de61fc748aa1f1ddffa7399c7be32`，`after` 0，actor `shchnk1103`；PR #27 `head_ref_deleted` `32401015823` 22:40:20）→ 写回 `0337977` 22:41:44 → … → 最终 head 全绿 23:09:39 → merge 23:10:08 | 次序正确；before 与 [S7D] 第 6 节要求的 `7e48532` 一致 |
| RES-18 pr_ref 与写回 | `e0a7dd8` 起为 `{27, 7e48532…, b0b560c…, #M-S1..S9}`；`e35d9fe` 上 `released` / `method: receipt`；pulls/27 `merged: true`、`merge_commit_sha` `b0b560c…` | 一致；summary 注明了 T0 更正 |
| T2 | 删除 22:40:19 → 写回进入 `main` 23:10:08（期限 2026-10-04 22:40:19） | 满足 |
| RES-19 | 平台 `a0a1b3c`，`protected: false`；行 `live`，`created_at` 22:35:32 `platform_event`（`e0a7dd8` 中为 22:31:05 `executor_clock`，`0337977` 中更正一次），baseline `b0b560c…`；pr_ref `{28, null, null, #M-S1..S9}` | 合规；S9 补 `{28, a0a1b3c…, e35d9fe…}` 后按 T1 删除 |
| RES-1..19 漂移 | `git/matching-refs/heads` 只有 `main`（`e35d9fe`）与 RES-19；activity 中 RES-2..18 的 `branch_deletion` 齐全；RES-1 clone 在 box `/workspace/kw001/kos-agent-kit`；台账 live 只有 RES-1、RES-19 | 无漂移，无未登记分支 |
| BRANCH-DELETE AUTH | 零 diff；`active` / `unconsumed`；有界类别 11 行（RES-9..19） | 使用合规 |

## 10. T3

- S7 的 T3（2026-10-04 15:53:13 +08:00）：reconcile 在 23:02:30–23:02:43 运行（head `5716c92`，记录未变；AS:2258–2261），RES-1..19 共 19 行 `drift: none`，无 `unregistered`。报告随 `24a00d5` 进入 History，于 23:10:08 随 S8 进入 `main`，**已满足**；F-6 兜底（11:53:13）不再需要。我对平台的独立观察（第 9 节）与其结论一致。
- S8 的 T3：**2026-10-04 23:10:08 +08:00**（合并时刻 + 24h，覆盖 RES-1..19 及新行）；按 [T5] F-6，S9 可能赶不上时 Orchestrator 须在 **2026-10-04 19:10:08 +08:00** 前开 record-only PR。该 PR 的 merge 同样要求本轮 findings 已处置（open 0）。

## 11. ID 登记与 open 计数

- 我从两份落库的 S7 报告中独立抽取：R2S7-01..07（7 个）、S7-Q-01..06（6 个），没有多余；13 个 ID 在 DS“§6 追加 13”（DS:911 起）中各有一行处置（fix / record / accept / 载体裁定）；216 + 13 = **229**，open **0**（与 [S7D] 第 3 节、AS:2200、DS:948 一致）。
- 本 PR 不含新 finding；[VCOV] 是裁定，不是 finding。本报告新增 R2S8-01..06（6 个），连同 Quality S8 报告的 ID，S9 merge 前须按 M-03 处置。
- `current_phase`（AS:10）与 Current Status（AS:483–485）、Stage dependencies（AS:688）在 `main` 上为“S8 … in progress”：merge 后的状态同步属 S9（与前几轮做法一致），列为承接项。S8 Exit：V-X-4、V-TPL-1、V-COV-1（全量）满足。

## 12. 设计放宽与环境

- **代码层：** 无（`scripts/`、`schemas/` 零 diff）。
- **测试层：** V-COV-1 的计数规则按 [VCOV] 扩大（已授权）；额外守卫 2 把扩大的部分限制在 V-CI-1，整体比 S7 时更严。没有发现放宽。`has_tests` 谓词偏宽（R2S8-03），但影响仅限 V-CI-1 一行。
- **模板层：** 没有放宽任何 fail-closed 规则；AT1 保留固定下限“只能增加”（AT1:49）与 extension 不产生授权的说明。HS:13 的复制粒度与 WR:46 不一致（R2S8-04），不涉及授权。
- **环境：** 自 2026-10-03 15:21:33 起，apt / dpkg 日志与 `/var/lib/dpkg/status` 的 mtime 仍为 2026-10-01 17:58:16，`/var/lib/dpkg`、`/var/lib/apt`、`/var/cache/apt`、`/var/log/apt` 无新文件；`~/.local` 无新条目；全盘无新 dist-info / egg-info、无新 `.pyc`；三个解释器 `pip --user` 计数 0 / 0 / 2，与上轮相同；没有 `~/.kos`。websockets 17.1 的归属与前几轮相同，本轮没有新证据。执行方 `envcheck-2.log`（23:10:34）把 `/workspace/kos-ws-001-review/repo/`（一个 HEAD 在 `d68d1d6` 的旧 clone，文件 mtime 16:08:59）列为 review lane 的写入：本轮我没有创建或修改它，只记录在此。执行方的环境结论（AS:2262–2265）与我的观察一致。
- **禁令：** 本 PR 没有对真实路径运行 `kos_cleanup --apply`，没有做真实 lease 或 adapter 操作（AS:2266；平台与 box 上都没有相反迹象）。解除条件没有变化：FIX1-Q-01 的 9 个清理存活变异未杀死，R2S7-01 的合同补写未做。

## 13. Findings

| ID | 严重度 | 位置 | 问题 | 建议 |
|---|---|---|---|---|
| R2S8-01 | Minor | AT0:120（`"pr_ref": {"number": null, …}`）、AT0:131；LS:267–276；KW:605；TP:190–199；P:145–146 | Assignment 模板的 L-01 骨架给 `pr_ref.number` 写了 `null`，而 schema 要求它是 ≥ 1 的整数。其余占位符填好后，这一行仍不合规（`evaluate_resource_ledger` 报 form 不匹配），adopter 照抄会得到无效台账。AT0:131 写“合并前未知的值为 `null`”，但 PR 编号在 PR 创建后就已知，本 Assignment 的 RES-19 用的就是 `{28, null, null}`。TP 只查必填键是否存在，TS 不解析 ```json 块，所以测不出来。S9 / S10 的文件列不含 `templates/`，R2 内没有可修改它的步骤 | 把 `number` 改为占位 `"<PR number（整数）>"`（与其余占位一致）或示例整数，AT0:131 改为“`head_sha` / `merge_commit` 合并前为 `null`，`number` 在 PR 创建后填写”；在 TP 中加一条断言：替换占位后的骨架经 `evaluate_*` 无诊断。载体请 Human 指定（FIX-2 scope 加 `templates/docs/assignments/_template.md` 与 TP，或单独记录补充）；在此之前记为已知限制 |
| R2S8-02 | Minor | TP:95–101（`if __name__ == "__main__"` 在 TP:95，新类在 TP:101）；AS:2242–2243、AS:2269；TLC:1073–1084；[E1H]:57、[E1H]:83、[E1H]:85；DS:709、DS:722 | 新类放在 `__main__` 守卫之后：`python3 tests/test_portable_ops_contracts.py` 只跑 8 个测试，新的 5 个 V-X-4 测试全部不运行，且 exit 0，这是对脚本运行方式的假通过；discover、`-m unittest <module>`、CI 都跑 13 个，不受影响（CI 已证实执行）。这个缺陷类别曾以 R2S4-09 / S4-Q-07 记录，在 FIX-1 中按“直接执行文件时测试数等于 discovery”修复，并有 TLC:1073 的守卫测试（只覆盖 TLC 自身）。S8 的“只追加”与这一不变式冲突，执行方自行选择了只追加，没有像 V-COV-1 那样先请 Human 裁定，偏差 (3) 也没有提到先例 | Human 追认为偏差，或指定载体（FIX-2 scope 加 TP：只把守卫移到文件末尾，测试内容不变，做法同 FIX-1）；同时把 TLC:1073 的守卫测试推广到全部 `tests/test_*.py`，防止再次出现。在此之前，任何证据都不得以直接脚本运行 TP 的结果为准 |
| R2S8-03 | Note | TV:42–44、TV:48–50、TV:8、TV:122–125、TV:126–130；AS:2247、AS:2268 | V-COV-1 的两条额外守卫没有得到 [VCOV] 的明确授权，但都是收紧，且已记为偏差 (2)，不构成放宽或假通过。剩下两个问题：(1) `has_tests` 匹配任意名为 `test_*` 的函数（含模块级函数，TV:122 的自测把它固化了），比裁定的“含测试的文件”和 TV:8 的“``test_*`` method”宽；我的 m13（pins 文件测试方法全部改名，只留模块级 `def test_helper()`）存活。(2) History 把“TV 模块 docstring 不写 V-CI-1”称为守卫，但没有对应断言；实际防护来自 TV:127 | 记录即可。下一次有权限修改 TV 的载体中，把 `has_tests` 限定为 `unittest.TestCase` 子类中的 `test_*` 方法，并改 TV:122 的自测；History 追加一句更正措辞（防护由 TV:127 的钉死断言提供） |
| R2S8-04 | Note | HS:13；WR:46；D:71–72；P:387；AT1:80–104、AT1:106–107；D:22；P:619 | 模板中有 3 处超出 S8 行与 V 行字面，没有作为偏差记录：(1) HS:13 在 `Environment state:` 下列出持有中的 lease 明细（kind / resource_id / lease_id / expires_at），WR:46 与 D:71 规定这里只写台账指针与计数、不复制行；V-X-4 不要求，也没有测试。(2) AT1 的 `delete_task_remote_branch` 示例：D:22 只要求一份 cleanup 示例，D-10 (a)（P:619）只说 `tag` 写进分支删除 AUTH。(3) AT1 的 lease 绑定段（L-02）。(2)(3) 内容与 KW 一致，有 P:68 的宽口径依据，风险低 | Human 追认 (2)(3)；(1) 在 R2S8-01 的模板载体中改为“lease 指针与持有数（明细见 lease 文件 / reservation）”，或追认并在 WR 中注明 lease 行属于例外。今后超出 V 行字面的模板内容先列为偏差 |
| R2S8-05 | Note | AS:2236–2238；AS:2249–2252；AS:2271–2272；PR #28 review `5401274224` / 评论 `4173580345`（AS:484，`e0a7dd8`，22:42:58） | 记录准确性：(1) `4052299` 与 `24a00d5` 一起推送，没有独立 CI（AS:2238 已写明，与 FIX1-Q-08 相同的模式）；被测内容在最终 head 上已由 CI 覆盖。(2) AS:2252 在 `24a00d5`（23:07:09）中就写“最终 head 上的复跑记录在 box（`tests-final-<v>.log`、`mutation-final.log`）”，而这些日志在 23:08:40–23:09:43 才生成，且是在 `a0a1b3c` 上跑的，结果（304 OK、变异全部按预期）没有进入仓库记录。(3) 自动 review 机器人对 `e0a7dd8` 留了一条 P1 评论（记录称 S8 已交付，但提交中没有模板与测试），History 与证据中都没有记录或回应；实质上已被 `5716c92` 起的提交解决 | S9 History 只追加：最终 head 的测试与变异结果（head `a0a1b3c`、`dirty=0`、时刻、计数）、第二次环境检查（23:10:34）、对该 P1 评论的处置一句；今后“复跑记录在 box”这类句子写在复跑之后 |
| R2S8-06 | Note | — | S9 承接清单 | 见第 14 节 |

## 14. S9 前的条件与承接项

**条件（S9 merge 之前）：**
1. Human 按 M-03 处置 R2S8-01..06 与 Quality S8 报告的 ID（D-13 (a)：R2S8-01 指向 L-01 台账模板，处置前 R2 AUTH 对下一次 merge 为 `UNKNOWN`）；两份 S8 报告按原字节落库。
2. R2S8-01、R2S8-02：确认载体（FIX-2 scope 加 `templates/docs/assignments/_template.md`、`templates/docs/kos/HANDOFF_SNAPSHOT.md`（R2S8-04 (1)）、TP，或单独记录补充），或追认为已知限制。S9 文件列（P:145）只有 `CHANGELOG.md` 与 README，S9 不得修改这些文件。
3. 两项禁令持续有效：不对任何真实路径（含 RES-1）运行 `kos_cleanup --apply`；不做任何真实 lease 或 adapter 操作。
4. T3：S8 的 reconcile 报告在 **2026-10-04 23:10:08 +08:00** 前进入 `main`；赶不上时至迟 **19:10:08** 开 F-6 record-only PR。

**承接项（S9 PR）：**
- 补记 S8 的 check（`a0a1b3c`：run `37132193828`、jobs `111229343669` / `111229343658`、GitGuardian `111229337916`；squash `e35d9fe` push run `37132284660`、jobs `111229611177` / `111229611426`；另外 4 个推送提交的 run 见第 8 节）与 merge 命令输出（`/workspace/kw001/s8-work/merge.log`，23:10:06–23:10:09，exit 0）。
- RES-19 pr_ref 补成 `{28, a0a1b3c221dee5e2cd2ee79bbcdb0bc319a35ff3, e35d9fe371032006799a65fd8648a0bd3ffbf20f, #M-S1..S9}`；S9 首推全绿、open 0 后按 T1 删除（核对 before = `a0a1b3c`），24 小时内写回；登记 S9 分支（RES-20），有界类别变为 12 行（RES-9..20）≤ 15。
- 同步 `current_phase`、Current Status、Next handoff、Stage dependencies：S8 已合并、S9 进行中。
- R2S8-05 的只追加补记；R2S8-03 (2) 的措辞更正。
- S9 的 README 一行索引另需 D-7，在 S9 单独确认（AS:2188）。
- FIX-2 Decision + AUTH 尚未起草：它已承接 [F1D] G-3、[S7R] (a)(b)、[S7D] G-1..G-3 的各项，并可能承接 R2S8-01 / 02 / 04，是两项禁令的解除前置条件，目标在 S10 之前。建议 Orchestrator 在 S9 期间起草，另交 Human 确认。

## 15. Non-claims

- 审阅者为 `KOS Architecture Reviewer`（agent id `fcb4dac4-3537-48b6-9d1b-1659f0fe9f9e`），独立于执行线（iOS开发大师 / Executor），受 DoubleShy0N 指派为 Architecture reviewer。如实披露：与执行线共享同一台主机（box）与同一 gh 账号 `shchnk1103`。本报告不自行认定独立性，是否满足 required-independent 由 Human 最终判定。
- 本报告不接受、不修改、不取代任何 Decision，不签发或消费任何 AUTH，不授权任何 merge、分支删除或禁令解除。
- 未运行执行方的 reconcile 与 `--registration` 命令（需要 git 仓库）；漂移结论来自平台 GET 与台账的独立比对。未核验 merge 命令行与删除命令行本身，只核验平台结果。没有复查 `scripts/` 与 `ops/`（零 diff，沿用 FIX-1 与 S7 轮结论）。
- 自动 review 机器人的评论只作为平台事实记录，不是本报告的依据，也不是 required lane。
- Quality lane 的 S8 结论不在本报告范围内。

## 16. 已授权 / 待授权 / Blocker

- **已授权：** Human 2026-10-03 22:24 确认 [S7D]（S8 Entry、G-1..G-4 默认、RES-18 删除、保留 RES-19）；22:30 确认 [VCOV] 选项 A；S8 依 `#M-S1..S9` 合并（`e35d9fe`）；RES-18 依 BRANCH-DELETE AUTH 按 T1 删除并写回；RES-19 保留。
- **持续有效的禁令：** 真实路径 `kos_cleanup --apply`（不得解除：FIX1-Q-01 的 9 个清理存活变异未杀死，R2S7-01 合同补写未做）；真实 lease / adapter 操作（不得解除：QL14 / QL15 与 R2F1-03 / FIX1-Q-04 前置条件未满足）。
- **待授权：** Human 对 R2S8-01..06 的 M-03 处置（R2S8-01、R2S8-02 的载体或追认需拍板；R2S8-04 需追认）；S9 中按 T1 删除 RES-19；FIX-2 Decision + AUTH（含 [S7D] 各单列项及本轮可能并入的模板 / TP 项）；D-7（`docs/project-adaptation.md` 归 FIX-2，S9 的 README 另需）；将来解除禁令所需的 `cleanup_task_resources` AUTH 与真实 adapter Decision。
- **Blocker：** 无。
