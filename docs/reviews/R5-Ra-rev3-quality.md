# R5 Rev 3 差异核对（Quality lane，只读）

- 核对人：KOS Quality Reviewer（独立、只读）
- 写入日期：2026-10-08（+08:00，box 时钟）
- 范围：只核对 Rev 2 → Rev 3 的差异是否落实 [RAD2] H-1..H-12，并给出全部未关闭 ID 的状态；不重审 Rev 2 已通过的部分。
- 仓库：`/workspace/kos-ws-001-review/repo`（clone HEAD `d68d1d6`，工作树干净）；`git fetch` 后 `origin/main` = `717d06e`。代码事实全部以 `717d06e` 的 `git archive` 为准。

## 0. 依据与对象（全部复算）

| 简称 | 文件（`/workspace/kw001/human-seen/`） | 字节 | sha256 |
|---|---|---|---|
| [RAD2] | `2026-10-08-2050-R5-Rev2-rereview-disposition.md` | 14016 | `3d8ac7327ec51af29a52ba8e3fe79ef46cc3b3c7a77e004d0fca670169231720` |
| PH3 | `2026-10-08-2100-R5-phase-doc-draft-rev3.md` | 43166 | `220a06b84264bd946a31872708ab7036f943335370ca1d78e252257de7656dbb` |
| BD3 | `2026-10-08-2100-R5-branch-delete-auth-draft-rev3.md` | 9355 | `62430ba96db00a9ae0564444ca11d09ea156838582ecc3f5774075885f22d185` |
| CM3 | `2026-10-08-2100-R5-rev3-change-map.md` | 7768 | `0e8093d7c90e93cfafbf704c19ccbe3fe6c8166ba390de45eb0085cfad3a5870` |
| DA3 | `2026-10-08-2100-R5-decision-auth-draft-rev3.md` | 18217 | `621fea25cba1ffa8e12d51999e9ca48920fc5246f695f528238b3342b06d7ab5` |

- 以上 5 个 sha256 与任务所给值一致；[RAD2] 已通读全文（H-1..H-12 均为默认处置，计数 318 + 17 = 335，未关闭 20 个）。
- Rev 2 四个文件未变（PH2 `4e798ed6…`、BD2 `0a41daf6…`、DA2 `f90859a7…`、CM2 `22c543edf132…438b`）；Rev 1 三个文件、[RBD]（同时存在于 `717d06e` 的 human-seen）、AR / QR / AR2 / QR2 / R2AR 只做了哈希核对，均与所引值一致。Architecture lane 报告只核哈希，未读内容。
- 远端：`git ls-remote` 只有 `main`（`717d06e`）与 `kos-workspace-001/r2-s10-closeout`（`117f9f4`）；PR #32 GET 为 merged。

## 1. 结论与就绪声明

- **结论：Pass with conditions（有条件通过）。**
- H-1..H-12 在 Rev 3 中均已落实；Rev 2 → Rev 3 的 60 个 diff hunk 全部能对应到 CM3 §1–§3，未发现 change map 未覆盖的实质改动。CM3 §4 的 7 项偏差均可接受（第 2 项附条件，见 R5Ra3-Q-02）。
- 条件只有 1 个 Medium：**R5Ra3-Q-01**，PH3:271（§7.4 第 12 项）`rg -n 'kos-record'` 在 c1 必然命中（第 3.7 节要落库的 3 个 `tests-c3post-*.log` 各含 3 处该字符串），按原文执行会在 REC/落库核对中误报停止。
- **就绪声明：按 Rev 3 原文，尚不宜直接逐字确认。** 以下任一方式满足后即可进入 Human 逐字确认：(a) Rev 4 只把 PH3:271 的 `rg -n 'kos-record'` 改为 `rg -n '^```kos-record'`（只匹配围栏行），并同步 PH3:57 的措辞；或 (b) Human 在逐字确认中写明采纳这一更正文本。R5Ra3-Q-02..05 为 Low，Info 项可在 Rev 4 一并修订，也可由 S1 实施与 review 时处理，不阻塞确认。

## 2. 未关闭 ID 状态表

| ID | 状态 | 证据（草稿 file:line） | 说明 |
|---|---|---|---|
| R5Ra2-Q-01（含 R5Ra-Q-09 残余） | 关闭 | PH3:191–197；BD3:31、:60；DA3:37 | RES-23 接受形态与我在 c1 模拟上实测的输出逐项一致（见 §3.1） |
| R5Ra2-Q-02 | 关闭 | PH3:63、:76、:78、:180；DA3:32 | 分层规则写明；PH:60/:73/:167 旧矛盾已消除；REC-1 只用预算第 2 行并有停止规则 |
| R5Ra2-Q-03 | 关闭 | PH3:220–223 | c1/c2 期望与模拟一致；PH3:221 “可另有同一条 KOS3102（未实测）”偏宽但不会误判，实测 c1 `--closeout` 无 KOS3102（Info-2） |
| R5Ra2-Q-04 | 关闭 | PH3:102–103 | `profile_limits(profile)` 求值已加载的 Profile，KPC/KLC 传 `ctx.profile`，`--profile` 覆盖保留 |
| R5Ra2-Q-05（含 R5Ra-Q-04 残余） | 关闭 | PH3:151–173、:270 | 17 个文件 / 295118 B 复算一致，含 0 B `.err`、c3 检查与 `tests-c3post` |
| R5Ra2-Q-06（含 R5Ra-Q-12 残余） | 关闭（有范围残余） | PH3:102–107 | 主体落实；函数清单与调用点不完整，转入 R5Ra3-Q-02 |
| R5Ra2-Q-07 | 关闭（实质） | PH3:57、:63、:260 | `--name-status` 只允许 `A` 已写入；按区间检查的漏洞与 PH3:180 残留 `--name-only` 转入 R5Ra3-Q-03 |
| R5Ra2-Q-08 | 关闭 | PH3:98、:247 | “通过”按 `--closeout` / `--consistency` 分别定义；X3 引用该定义 |
| R5Ra-Q-02 残余 | 关闭 | PH3:115、:117–131 | 命令列、V-ARC-2 定值、V-ARC-10 枚举、变异证明均已写入（见 §3.3）；命令简写问题见 Info-3 |
| R5Ra-Q-03 残余 | 关闭 | PH3:87 | P7/A1 引 AS:2793，A4 引 AS:2794，与 `717d06e` 原文一致 |

另：H-12 的 (1)–(6) 在 CM3 §2 逐项列出，我对照草稿确认均已落实（P-16..P-19 与 Rev 1 对比只有措辞调整，备选与依据照录；P-19 加 `*` 标出 H-10 收窄）。

## 3. 关注点逐项核对

### 3.1 RES-23 接受形态（H-1）

- 在 `717d06e` 上按 c1 状态构造模拟（RES-23 行字段与 receipt 按草稿填写，观测值取实时只读 GET：repo 200、branch 200、rules 403、pulls/32 200 merged，`ls_remote` 为裸 sha `117f9f4…`），运行 `--branch-delete-check RES-KOS-WORKSPACE-001-R2-23 --observations`：
  - 谓词 1、2、3、5、6 为 `pass`；谓词 4 为 `unknown`，token `merge_authorization_unresolved`；observed 含 head_sha、merge_authorization_ref、merge_commit、merged true、number 32、observed_head_sha `117f9f4…`、observed_merge_commit `717d06e…`、pull_status 200。
  - 诊断恰为 1 条 KOS3415（`$.predicates[4]`，RES-23）加 3 条 KOS3418（environment-reservation、planning、resource-ledger）；工具 exit 2，receipt `exit_code` 2。c2 模拟结果相同。
  - 与 PH3:191–197 逐项一致；BD3:31 的摘要与 PH3 一致且声明以 PH 原文为准。
- 对照：在未改动的 `717d06e` 上运行，谓词 4、5 为 KOS3102、谓词 6 为 KOS3405，符合“形态自 c1 起适用”的写法。

### 3.2 cW 证据分层与预算（H-2）

- PH3:63 写明分层：merge 前已存在的证据记入最后一个提交的 History；该提交自身的 run ID、Codex 结果、lane 核对由下一次记录事件（S1 为 REC-1）补记，原字节入 R5 evidence。PH3:76（cW 行）与 :180（M-S1，“这三项证据由 REC-1 补记，不要求已记入 History”）、DA3:32 与之一致。Rev 2 的 PH:60/:73/:167 矛盾已不存在。
- REC-1（PH3:78）只用 `r5-` 预算第 2 行，第 2 行已被占用时按 §3.1 停止规则报 Human，不登记第 3 行，符合 G-3。预算表（PH3:45–54）与 Rev 2 相同，算术无变化（行数与 335 / 20 的计数一致）。
- 残余：REC-1 自身最后一个提交的证据由谁补记，原文未写（Info-4）。

### 3.3 V-ARC（H-9 / R5Ra-Q-02 残余）

- 命令列：PH3:117–131 每行都有命令或检查方式。
- V-ARC-2 定值：按批次内字符串序复算得 `e3f8ba4d…868a`，与 PH3 一致；按数字序得 `e9c5dc5ad37e41bfc4c43ddb7b4feb25719505313bffc63d147c8864e2f59cab`，与 PH3 写的负对照一致；全部 23 行字符串序为 `3d04c999…7405`。
- V-ARC-10：`record_envelope_text` 的调用为 8 行 10 次（KC:544、:587、:1129；KPC:110、:422、:539 ×2、:637 ×2；KLC:118），重数一致。(a) 用 AST 检查关键字参数是否存在，只能证明“传了 `limits=`”，不能证明传入的是同一个对象（转入 R5Ra3-Q-02）。
- 可运行性：`--timeliness --events …` 在基线上可运行（exit 1，3 条 KOS3418 加 KOS3106）；`--archive-base` 是 S1 新增参数，基线上为用法错误，属预期。命令列省略了 Assignment ID 与 `--records-root docs`，原样执行会 exit 64（Info-3）。
- 变异证明：PH3:115 要求每个新增断言附变异证明（实现前存活、S1 head 上被杀死），原文入 R5 evidence。

### 3.4 c1/c2 期望与“通过”定义（H-9）

| 模拟 | `--consistency` | `--closeout` |
|---|---|---|
| 基线 `717d06e` | 3 条 KOS3418 | KOS3101（RES-1、RES-23）加 3 条 KOS3418 |
| c1（RES-24 无 `pr_ref`） | exit 1：KOS3102 `$.rows[RES-24].pr_ref` 加 3 条 KOS3418 | exit 1：KOS3101（RES-1、RES-23、RES-24）加 3 条 KOS3418，无 KOS3102 |
| c2（`pr_ref.number` 33） | exit 0：3 条 KOS3418 | KOS3101 ×3 加 3 条 KOS3418 |

- 与 PH3:221–222 一致。PH3:98 按模式定义“通过”，PH3:247 X3 引用该定义。
- `--size`：基线 55009 B，c1 56151 B，c2 56292 B（与 P-7“峰值约 56.3 KB”一致）。
- c1 若写 `pr_ref: {"number": null}`，所有模式都报 KOS3403 并 exit 2（R5Ra3-Q-05）。

### 3.5 占位白名单（H-11）

- 正则 `<[^<>]+>`（PH3:269）能捕获 [ARD] 的 `<写入时刻 +08:00>`、`<时刻>`、`<本文件完整 sha256>`、`<本文件 sha256>`，也能捕获 DA3 / BD3 中的全部占位。
- 按 DA3 / BD3 填写后的 c1 记录：残留 0，只有白名单内的 `<n>`、`<slug>`。
- 误报风险：PH3 自身含 `<base>`、`<head>`、`<前 8 位>`、`<后 4 位>`、`<project_root>`、`<路径>`、`<v>`、`<…>` 以及 :269 的示例本身；PD-R2 正文第 57 行有 `<path>`。若受检对象包含 phase doc 正文或沿用 PD-R2 结构的正文，白名单会误报（R5Ra3-Q-04）。

### 3.6 只新增规则（H-7）

- PH3:57、:63 (2)、:260 写明 `git diff --name-status` 在只新增前缀下只出现 `A`，M / D / R 不允许，并限定非 `.md` 机器输出。表述清楚。
- 但按区间（`base..head`）比较时，同一 PR 内先 `A` 后 `M` 的文件只显示 `A`。我在 scratch 仓库里演示过：`base..Y` 中 `x.json` 为 `A`，提交 Y 自身为 `M`；KPC `--assignment-diff` 对 X..Y 也是 exit 0，因为 `path_matches` 对 `dir/` 按前缀放行（KW:2153–2161）。§7.4 第 2 项已经要求逐提交 diff，只差把“只新增前缀下每个提交只出现 `A`”写进去。PH3:180 的 M-S1 仍写 `git diff --name-only H..cW`（R5Ra3-Q-03）。
- base→c1 按 Rev 3 白名单运行 `--assignment-diff`：exit 0，只有 3 条 KOS3418；路径为 M Assignment、M R2 AUTH、A ×5、M 测试文件。

### 3.7 17 个文件 / 295118 B（H-6）

- 逐个复算大小与 sha256，全部一致，合计 295118 B；包含 0 B 的 `.err`、c3 检查与 `tests-c3post-3.10/3.12/3.13.log`；post/ 下 10 个文件全部列入。`env-check-c3.log`（12235924 B，`e57fa757…1e85`）按 PH3:173 / P-14 作为大小例外不落库，复算一致。

### 3.8 P-25 / Profile 取法（H-3/H-4/H-5）

- `profile_limits(profile)` 对已加载的 Profile 求值；KPC `load_profile` 用 `--profile` 或 `.kos/project.json`（KPC:67–74），KLC 在 :131 加载。所以 `--profile` 的覆盖得到保留。KC 没有 `--profile`，用 `read_profile(project_root)`，不可读时 fail-closed。符合 H-5。
- 引用笔误：PH3:102/:103 的“KLC:163–166”是 `limits()` 方法；Profile 加载在 KLC:131（Info-5）。

### 3.9 R5Ra-Q-03 残余

- PH3:87：P7/A1 引 AS:2793，A4 引 AS:2794，与 `717d06e` 原文一致。关闭。

### 3.10 其余 Low/Info 与上次未标出的改动

- 上次（QR2）指出的未标出改动，CM3 §3 已逐项承认。
- 需更正的是我自己在 QR2 里的错引：`tests-c3-<v>.log` 在 AS:2942，不在 AS:2943 / :2945；该错引已被带入 [RAD2] H-6。PH3 的实质内容不受影响（Info-1）。

## 4. CM3 §4 偏差裁定

| # | 偏差 | 裁定 |
|---|---|---|
| 1 | H-4 引 KLC:135，而非 [RAD2] 的 KLC:131 | 同意。KLC:131 是 `load_profile`，:135 才是 `load_records_checked(limits=self.limits())`，在 H-4 原意之内 |
| 2 | H-3 函数清单增加 KC `load_working_tree`、KLC `envelope_from_text`；KPC `Context.__init__` 只在 :170 传 | 有条件同意。两项增加是落实 H-3/H-4 所必需（分别包含 KC:519、KLC:618），但清单仍不完整：KPC:173 在 `Context.__init__` 内调用 `record_files`，与“只在 :170”矛盾；另漏 KLC `ledger_rows_at` 与 KLC:615（见 R5Ra3-Q-02） |
| 3 | H-9 的 `--size` 例外不需要 | 同意。KLC:543 已带 `limits=` 关键字，AST 检查不会误报 |
| 4 | H-1 在 BD scope 中写形态摘要 | 同意。BD3:31 与 PH3:191–197 一致，并写明以 PH 原文为准 |
| 5 | H-12(6) 的中文“（聊天时间戳，分钟精度）”写入英文 `decision_source` | 同意。[RAD2] H-12(6) 原文如此，逐字照录；schema 只要求字符串 |
| 6 | P-7 无可行备选 | 同意。Rev 1 的 P-7 本无备选；若对调顺序，归档就要在 S1 R 之后才能执行（未经审查），或者 RES-23 要在审查前删除（违反第 4.2 节的时序） |
| 7 | 不新增 ID，计数 335 / 20 | 同意。算术正确 |

## 5. JSON 与数字核验

- 我从 DA3、BD3、PH3 提取全部 JSON 块，填入占位后用 `717d06e` 的仓库 schema 校验（stdlib 校验器，已先用真实记录做正向与变异自检）：
  - DA#1（PD-R5）、DA#2（AUTH-R5）、BD#1（BDA-R5）：原样只因占位不合 date-time / sha 格式而失败；填入后 0 错误；BD 扩展只有 KOS3418。
  - PH#1 是白名单 JSON，通过 KPC `--assignment-diff` 实际使用核验。
  - c1/c2 的 Assignment 与 `PD-KOS-WORKSPACE-001-LEDGER-ARCHIVE`：0 错误，扩展 3 条 KOS3418。
- 抽查的新行号、sha 与摘要（KC/KPC/KLC 调用点、AS:2793/2794/2939/2874、KW:1753/1837、17 个文件、V-ARC-2 两个摘要、三个草稿互相绑定的 sha）全部一致，不一致的只有 Info-1、Info-5 两处引用。
- c1 模拟上的测试（含 V-TPL-1 的 helper 修正）：
  - `tests.test_kos_templates_scratch` 在 3.10 / 3.12 / 3.13 上 OK；不修正时 3 个解释器都 FAIL（只有 `test_scratch_root_negative_control_is_detected`）；基线 OK。
  - 全量 `unittest discover`：3.10 / 3.12 / 3.13 均 `Ran 362 tests` OK。
  - `tests/test_h01_validation.sh`：exit 0（`PASS  H-01 structure, cross-binding, digest, state invariants and optional-absence fixtures`）。

## 6. 未被 change map 覆盖的 diff

- 我对三对文件（PH、BD、DA）自行做了 Rev 2 → Rev 3 diff，共 60 个 hunk，全部能对应到 CM3 §1 的 H 项、§2 的 H-12 项或 §3 的版本 / 绑定改动。未发现 change map 未覆盖的实质改动。

## 7. 新 finding

- **R5Ra3-Q-01（Medium）：§7.4 第 12 项的检查在 c1 必然误报。**
  - PH3:271 写“两个 evidence 目录中……`rg -n 'kos-record'` 无命中”。但第 3.7 节要落库的 `tests-c3post-3.10.log`、`-3.12.log`、`-3.13.log` 各含 3 处 `kos-record`（测试 docstring，如 “V-F01-5 … kos-record fence”）。
  - 按围栏模式 `^```kos-record` 检查，命中为 0。
  - 建议：把 PH3:271 改为 `rg -n '^```kos-record'`（或检查围栏行），PH3:57 的“不得出现 `kos-record` 围栏”保持不变。
- **R5Ra3-Q-02（Low）：limits 透传的函数与调用清单不完整、局部自相矛盾。**
  - KPC:173 在 `Context.__init__` 内调用 `record_files`（它在 KPC:110 调用 `record_envelope_text`），与 PH3:106 “只在 :170 传入 `limits`”矛盾；“KPC:161–170”也没有覆盖 :173。
  - KLC `envelope_from_text`（:618）的调用方 `ledger_rows_at`（:631，被 :688、:729、:730、:753、:760 调用）以及 `mode_digest`（:511）不在清单内；KLC:615 硬编码 `kw.DEFAULT_LIMITS["max_document_bytes"]`，PH3 没有说明保留还是改用 Profile 值。
  - KC 在哪一处调用 `read_profile` 并取得上限（`execute()` :1021，还是 `Cleanup.__init__` :479），原文未写。
  - V-ARC-10 (a) 只检查关键字是否存在，不能证明传入的是同一对象。
  - 建议：补全清单（KPC:173、KLC `ledger_rows_at` / `mode_digest`、KLC:615 的处置、KC 的取值点），并在 V-ARC-10 增加“Profile 上限变小时每个入口都触发”的行为测试。
- **R5Ra3-Q-03（Low）：按区间检查“只新增”会漏掉同一 PR 内后续的修改。**
  - 证据见 §3.6 的 scratch 演示。
  - 建议：PH3:260 第 1 项或第 2 项写明“只新增前缀下，`base..head` 每个提交的 `--name-status` 只出现 `A`”；PH3:180 的 `--name-only H..cW` 改为 `--name-status`，并同样只允许 `A`（R5 evidence 新文件）。
- **R5Ra3-Q-04（Low）：占位检查的受检范围不明确，可能误报。**
  - PH3:269 的“新记录”没有列出具体文件。若包含 phase doc 正文，或沿用 PD-R2 结构的正文（PD-R2 第 57 行 `<path>`），白名单之外的模式文本会被算作残留。
  - 建议：列出受检文件（c1 新增的记录文件加 LEDGER-ARCHIVE），并把正文中合法的模式文本加入白名单，或改为只检查 kos-record 围栏内的 JSON。
- **R5Ra3-Q-05（Low）：c1 的 RES-24 必须不写 `pr_ref`。**
  - 实测 `pr_ref: {"number": null}` 在所有模式下报 KOS3403 `extension_schema_invalid` 并 exit 2；PH3:221 的期望建立在 `pr_ref` 缺省之上。
  - 建议：在 PH3:221 或 c1 行写明“RES-24 在 c1 不写 `pr_ref`，c2 再写入整数”。
- **Info：**
  - Info-1：[RAD2] H-6 与 QR2 所写“AS:2943 / :2945 所称的 `tests-c3-<v>.log`”应为 AS:2942（这是我在 QR2 中的错引）。PH3:173 要写入 History 的文本照录了这一错引，建议落库前改为 AS:2942。
  - Info-2：PH3:221 “可另有同一条 KOS3102（未实测）”已实测为无，可收紧。
  - Info-3：V-ARC 与第 6 节命令省略了 `KOS-WORKSPACE-001 --records-root docs`，原样执行 exit 64；建议注明简写约定。
  - Info-4：REC-1 自身最后一个提交的 run ID 与 lane 核对由哪次记录事件补记，建议写明。
  - Info-5：PH3:102/:103 的“KLC:163–166”指 `limits()`；Profile 加载在 KLC:131。

## 8. 独立性披露

- 与其他 lane 共用同一台 box 和同一 gh 账号 `shchnk1103`。我只使用自己的 clone `/workspace/kos-ws-001-review/repo`，未触碰 `/workspace/kw001/kos-agent-kit`，未读 Architecture lane 的报告内容或 scratch（AR、AR2、R2AR 只核哈希）。

## 9. 副作用

- `git fetch`（自己的 clone，约 21:12 +08:00）；`git ls-remote` ×2；`git remote get-url`；对草稿做 `git hash-object`（无 `-w`）。
- GitHub 只读 GET（`gh api`）：repo ×2、`branches/kos-workspace-001/r2-s10-closeout`、`rules/branches/…`（403）、`pulls/32`。
- 只读读取 `/workspace/kw001/human-seen/` 与 `/workspace/kw001/s10-work/`。
- scratch：`/workspace/kos-ws-001-review/tmp-r5c/`（含刻意创建的 scratch git 仓库 `g/`，本地身份 `sim <sim@example.invalid>`）与 TMPDIR `/dev/shm/kq-r5c`；报告写完后已全部删除。Python 均以 `-B` 和 `PYTHONDONTWRITEBYTECODE=1` 运行。
- 无仓库写、无 GitHub 写、无评论、无 Decision / AUTH 动作、无安装。clone 仍为 `d68d1d6`，工作树干净，无 `.pyc`。
- 唯一写入的交付文件：本报告。

## 10. 收尾

- **已授权：** 只读核对；`git fetch` 与 GitHub GET；scratch 模拟及清理；写入本报告。
- **待授权：** Human 对 R5 Rev 3 的逐字确认。需先满足 R5Ra3-Q-01 的更正，方式为 Rev 4 一行修订，或在确认中写明采纳更正文本。是否在 Rev 4 一并处理 R5Ra3-Q-02..05 与 Info，由 Human 决定。
- **Blocker：** 无硬 Blocker。按 Rev 3 原文直接确认的唯一障碍是 R5Ra3-Q-01。
