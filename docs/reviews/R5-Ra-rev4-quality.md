# R5 Rev 3 → Rev 4 差异核对（Quality lane，只读）

- 核对人：KOS Quality Reviewer（独立、只读，与 Architecture lane 互不参阅）
- 写入日期：2026-10-08（+08:00，box 时钟）
- 范围：只核对 Rev 3 → Rev 4 的差异是否逐项落实 [RAD3] J-1..J-11，以及 sha / 版本 / 绑定的重填；不重审 Rev 3 已通过的内容。
- 仓库：`/workspace/kos-ws-001-review/repo`（clone HEAD `d68d1d6`，工作树干净）；`git fetch` 后 `origin/main` = `717d06eb40416abd714e2a26f68cf6f0834718c8`，`ls-remote` 只有 `main` 与 `kos-workspace-001/r2-s10-closeout`（`117f9f4…`）。代码事实以 `717d06e` 的 `git archive` 为准。

## 0. 依据与对象（全部复算）

| 简称 | 文件（`/workspace/kw001/human-seen/`） | 字节 | sha256 | 结果 |
|---|---|---|---|---|
| [RAD3] | `2026-10-08-2150-R5-Rev3-diffcheck-disposition.md` | 14576 | `7c461eea0105077269db7190b72fa17613a91dfbcc0d533be89bb37ebdc3ea12` | 与 Human 21:54 确认原话一致 |
| PH4 | `2026-10-08-2200-R5-phase-doc-draft-rev4.md` | 48877 | `42d280d3ca0f422b978b445c27e124fda4b3dc4e4d46324336599ffc6aad3804` | 一致 |
| BD4 | `2026-10-08-2200-R5-branch-delete-auth-draft-rev4.md` | 9355 | `f3fa336e417c258272f7c1b4c8f61362608e0b361989d3d6c1ea98bfbccae274` | 一致 |
| CM4 | `2026-10-08-2200-R5-rev4-change-map.md` | 6346 | `ac7e6a8e50ce184ca5b3fc5db7c347a0fdb1e0249479861435b27b3b1b069e8a` | 一致 |
| DA4 | `2026-10-08-2200-R5-decision-auth-draft-rev4.md` | 19139 | `5a68299a26c86736517b1e4a4c59c09acaaef113e3d9c7836ee9134389ae9830` | 一致 |

- 与任务所给的大小和 sha256 无任何不符。[RAD3] 已通读全文。
- Rev 3 对照文件未变：PH3 `220a06b8…6dbb`、BD3 `62430ba9…d185`、DA3 `621fea25…7ab5`、CM3 `0e8093d7…5870`。
- 本 lane 上一轮报告 QR3 `R5-Ra-rev3-quality.md`：19241 B，`a5e68c919f72289a3b82b3ca61cd5cf650d67009572282124800661092261410`。
- Architecture lane 的报告只核了哈希，未读内容：AR3 26079 B `400c218d7c3063402d759bb28bb88009aaa19b245a1b50763b0e20017a37ed7e`、AR2、AR。

## 1. 结论

- **结论：Pass with conditions**
- J-1..J-11 全部按 [RAD3] 落实。
- 3 处 diff 共 50 个 hunk（PH 31、BD 4、DA 15），全部能对应到某个 J 项或 sha / 版本 / 绑定重填，没有未映射的 hunk。
- AUTH-R5 / BDA-R5 的 scope 字面以及 `#M-S1` / `#M-REC` 条款文字，与 Rev 3 逐字节相同。
- CM4 §4 的 5 项全部在处置语义之内。
- **条件：**
  - **R5Ra4-Q-345（Medium）：** PH4:132 V-ARC-10 (e) 把行为测试的上限定为 `max_document_bytes` 4096。但走 `record_envelope_text` 的 5 个入口根本不检查 `max_document_bytes`，所以按原文无法让 10 条入口都“按 4096 拒绝”。
  - **R5Ra4-Q-348（Low）：** PH4:27 有两处 sha 简写的尾 4 位与实际文件不符（其中 AR3 一处是 Rev 4 重填时新引入的）。
- **就绪声明：** 按 Rev 4 原文，不宜直接逐字确认。满足以下任一方式后，即可进入 HD2-7 逐字确认：
  - (a) Rev 5 只改 PH 中 R5Ra4-Q-345、Q-348 涉及的行，并顺带处理 Q-346 / Q-347（可选），BD / CM / DA 只随绑定重填；
  - (b) Human 在确认中写明采纳本报告第 5 节给出的更正文本。
- 其余 Low / Info 不阻塞确认。

## 2. J 项逐项状态

| J | 状态 | Rev 4 落点（PH4 行） | 核对要点 |
|---|---|---|---|
| J-1 | 已落实 | :277 | 模式、两个目录、“没有 `.md`”与 [RAD3] 逐字相同；:58 的“不得出现 `kos-record` 围栏”未改。实跑结果见 §3.1 |
| J-2 | 已落实 | :74、:104、:106、:107–110、:267、:305 | KPC / KC / KLC 分工具写法与 [RAD3] 一致；“只在 :170”已删除；Info-5 补写为“Profile 由 KPC:166、KLC:131 加载”，:103 的“与 KLC:163–166 同一取法”保留。引用的行号在 `717d06e` 上全部核对一致（KC:479、:506 `fatal` 属性、:1021、:1024、:1049、:1119；KPC:161–173；KLC:131、:135、:163–166、:502、:511、:615、:618、:638、:670、:688、:729、:730、:747、:753、:760） |
| J-3 | 已落实（措辞），但不可运行 | :132 | (a) 的三项要求齐全，(e) 列出 10 条入口：KC 3 / KPC 4 / KLC 3，每条附变异证明。问题见 R5Ra4-Q-345（不可实现）与 Q-347（与 J-2 的取值方式冲突） |
| J-4 | 已落实 | :77、:136、:179、:185、:202、:230、:302 | H 上复测、merge 确认的前置条件、不一致即停止且 T2 不起算、c1 实测保留、V-ARC-14 均已写入；BD:60、DA 第 2 节第 4 项未改内容。V-ARC-14 的确定性问题见 R5Ra4-Q-346 |
| J-5 | 已落实 | :58、:64、:185、:266 | 逐提交 `git diff --name-status <c>^ <c>`，区间 diff 只作辅助；:185 已由 `--name-only` 改为 `--name-status H..cW` 并逐提交核对。实跑结果见 §3.4 |
| J-6 | 已落实 | :275 | 4 个文件路径与 [RAD3] 逐字相同，另查 Assignment envelope；本文件、human-seen 与 review 原字节不受检；白名单加 `<path>`。实跑结果见 §3.3 |
| J-7 | 已落实 | :72、:73、:227 | c1 不写 `pr_ref` 键，`null` 报 KOS3403 并 exit 2；c2 写整数，其余键在 T2 补齐；c1 `--closeout` 收紧为“没有 KOS3102”。实跑复现见 §3.2 |
| J-8 | 已落实 | PH 未改字；CM4 §4 第 1 条 | PH :77、:185 与 DA:34 引号内的授权文字与 Rev 3 逐字相同（DA 第 2 节第 3 项整段 `cmp` 一致）；CM4 §4 补记了这处偏离 |
| J-9 | 已落实 | :178、:72 | 改为“AS:2942 所称的 `tests-c3-<v>.log`”；DS“§6 追加 19”记录这处更正 |
| J-10 | 已落实 | :119、:223 | 简写约定写全为 `python3 -B scripts/kos_ledger_check.py KOS-WORKSPACE-001 --records-root docs …`，KLC:983–984、KPC:736–737 核对一致；我按全称实跑 `--closeout` / `--consistency` / `--branch-delete-check` / `--size`，均可运行 |
| J-11 | 已落实 | :64、:79 | REC-1 最后一个提交的证据由此后第一次记录事件补记（新 Decision 承载的记录事件或下一阶段 Entry 的记录 PR），且不登记第 3 个 `r5-` 行 |

## 3. 实跑核验（全部在 scratch 中，只读）

### 3.1 J-1 围栏模式

- **真实 c1 样本：** 把第 3.7 节的 17 个文件从 `/workspace/kw001/s10-work/` 复制进 scratch 的 `docs/evidence/KOS-WORKSPACE-001-R2-S10-postmerge/`，逐个复算大小与 sha256，合计 295118 B，全部一致；再把 c1 模拟产生的 4 个 JSON 输出放进 `docs/evidence/KOS-WORKSPACE-001-R5/`。
  - Rev 3 的旧模式 `rg -n 'kos-record'`：命中 `tests-c3post-3.10/3.12/3.13.log` 各 3 处，即误报。
  - J-1 的新模式 `rg -n '^[[:space:]]*```[[:space:]]*kos-record' <两目录>`：0 命中，exit 1；两目录中 `.md` 文件为 0。**无误报。**
- **应失败样本：**
  - 3 个应命中的文件全部命中（真阳性）：`bad-exact.json`（顶格 ```` ```kos-record ````）、`bad-indent.log`（缩进且反引号后有空格）、`bad-tab.txt`（Tab 缩进且后缀多出字符）。
  - 2 个不应命中的文件没有命中：`ok-docstring.log`（docstring 中提到 kos-record fence）、`ok-inline.txt`（行内出现 ```` ```kos-record ````）。
- **附带发现（Info-2）：** `rg` 默认跳过隐藏文件。我放入一个 `.hidden.json` 围栏文件后，默认参数未命中，加 `-uu` 才命中。

### 3.2 J-7 c1 `--closeout`（复现 QR3 实测）

- **环境：** 从本 lane clone 本地 `git clone` 出一个 scratch 仓库 `sim`，设本地身份 `sim`，把 `refs/remotes/origin/main` 指向 `717d06e`。
- **构造 c1 工作树：** 按 PH4 / DA4 / BD4 构造。
  - 4 个新记录：envelope 来自 DA4 / BD4 / [ARD] 的 JSON 块并填入占位；正文按 PD-R2 / R2 AUTH / R2 BDA 结构，Current Status 镜像同步。
  - R2A 改为 `consumed`；Assignment 顶层 ref 指向 AUTH-R5，账本 ref 指向 BDA-R5。
  - RES-23 补齐 `head_sha` / `merge_commit`；RES-24 登记为 `live`，不写 `pr_ref`，Resource Ledger 表加对应行。
  - `kos.planning` 两处尾部各追加 1 项；phase doc 放 PH4 原字节。
- **运行：** `python3 -B scripts/kos_ledger_check.py KOS-WORKSPACE-001 --records-root docs …`，使用 `717d06e` 上的工具，不用 `--apply`，也不用真实 adapter。

| 模式 | exit | 诊断 |
|---|---|---|
| `--closeout --accept-proposed --default-branch origin/main` | 1 | KOS3101 RES-1、RES-23、RES-24，加 3 条 KOS3418；**没有 KOS3102**，与 PH4:227 一致 |
| `--consistency --accept-proposed --default-branch origin/main` | 1 | KOS3102 `$.rows[RES-24].pr_ref` 加 3 条 KOS3418，与 PH4:227 一致 |
| c1 变体 `pr_ref: {"number": null}`，`--closeout` | 2 | KOS3403 `extension_schema_invalid` 加 3 条 KOS3418，与 PH4:72 一致 |

- 注：`--default-branch` 只在 `--registration` 中使用（KLC:653–676），对 `--closeout` / `--consistency` 没有影响，这里照指示传入。
- 同一 c1 树上，`--branch-delete-check RES-23 --observations <实时只读 GET 观测> --accept-proposed` 的结果与 PH4:196–200 写定形态逐项一致：
  - 谓词 1、2、3、5、6 为 `pass`，谓词 4 为 `unknown` / `merge_authorization_unresolved`；
  - 诊断恰为 KOS3415 加 3 条 KOS3418；exit 2，receipt 2。

### 3.3 J-6 占位白名单

- **真实 c1 样本：** 受检对象为 4 个记录文件全文，加上用 awk 截取的 Assignment envelope。`rg -o -n '<[^<>]+>'` 共 10 处命中，全部在白名单内：`<n>` ×3、`<path>` ×4、`<slug>` ×3，残留 0。基线 `717d06e` 的 Assignment envelope 命中 0。
- **应失败样本：** LEDGER-ARCHIVE 中故意不填 [ARD] 的 `<时刻>`、`<本文件 sha256>`，两者都被判为残留（真阳性）。

### 3.4 J-5 逐提交 `--name-status`

- 在 scratch 仓库中，提交 X 新增 `docs/evidence/KOS-WORKSPACE-001-R5/x.json`，提交 Y 修改该文件。
- 区间 `717d06e..HEAD` 只显示 `A`；逐提交检查时 Y 显示 `M`。按 J-5 的写法能拦下这种情况。

### 3.5 J-3 的可实现性探测

- 构造一个 5092 B 的文档，用 `717d06e` 的 KW 函数直接调用：
  - `extract_kos_record(text, limits={"max_document_bytes": 4096})`：ok=True，**不拒绝**；
  - `extract_kos_record_file(path, 同上)`：KOS2108，拒绝；
  - `extract_kos_record(text, limits={"max_envelope_bytes": 32})`：KOS2113，拒绝。
- 原因：KW:1833–1860 的 `extract_kos_record` 只检查 `max_envelope_bytes` 与 `max_json_depth`；只有 KW:1863–1876 的 `extract_kos_record_file` 检查 `max_document_bytes`（KOS2108）。

## 4. 逐 hunk 映射（第 2 项）

**PH（31 个 hunk）：**

| Rev 3 → Rev 4 行 | 归属 |
|---|---|
| :1、:3、:10 | 重填（标题、性质、Based on） |
| :24 → :24–25 | 重填（[RAD3]） |
| :26 → :27 | 重填（AR3 / QR3 / Rev 4 报告；见 Q-348） |
| :57 → :58 | J-5 |
| :63 → :64 | J-11、J-5 |
| :71–73 → :72–74 | c1 行：J-7、J-9、重填（落库清单）；c2 行：J-7；c3 行：J-2 |
| :76 → :77 | J-4 |
| :78 → :79 | J-11 |
| :103 → :104 | J-2（Info-5） |
| :105–106 → :106–110 | J-2 |
| :115 → :119 | J-10 |
| :128 → :132 | J-3 |
| +:136 | J-4（V-ARC-14） |
| :173–174 → :178–179 | J-9、J-4 |
| :180 → :185 | J-5、J-4 |
| :197 → :202 | J-4 |
| :214 → :219 | 重填（第 5 节指针） |
| +:223 | J-10 |
| :221 → :227 | J-7 |
| :224 → :230 | J-4 |
| :235–236 → :241–242 | 重填（E1 / E2） |
| :260–261 → :266–267 | J-5、J-2 |
| :269 → :275 | J-6 |
| :271 → :277 | J-1 |
| :280 → :286 | 重填（第 8 节） |
| :282 → :288 | 重填（第 9 节标题） |
| :296 → :302 | J-4（P-13） |
| :299 → :305 | J-2（P-25） |
| +:312 | 重填（Revision log） |

**BD（4 个 hunk）：** 标题、性质行（只改版本与批准文本指针）、第 1 节绑定 PH4（48877 B、sha256、blob）、:53 占位说明，全部是重填。

**DA（15 个 hunk）：**
- 标题、性质、确认句（3 个 Rev 4 sha）、sha 绑定段；
- 处置确认段：20:59 一条把句外的“本 Rev 3”改为“Rev 3”，并逐字加记 21:54 确认；G-13 段加记 Rev 3 四份原文；
- 第 1 节表三行与 [RAD3] 一行，“本文件”行改名；
- 第 2 节第 1、4、6 项改版本号（revision 4）；
- PD title、`decision_source`、outcome，AUTH title。
- 以上全部是重填或 [RAD3] 第 3 节第 2 步要求的记录。

**未映射的 hunk：0。**
- Info-1：CM4:11 写 PH 有“30 处 diff 块”，实际 `diff` 与 `diff -U0` 都是 31 个。

## 5. 新 finding

**编号规则：** 按指示从 345 起编，格式 `R5Ra4-Q-<n>`，本轮 345–348。计数 345 → 349。

- **R5Ra4-Q-345（Medium）：J-3 (e) 以 `max_document_bytes` 4096 做行为测试，有 5 条入口无法实现。**
  - **位置：** PH4:132（V-ARC-10 (e) 及期望列“10 条入口各按 4096 拒绝”），并结合 PH4:105（`record_envelope_text` 只透传给 `extract_kos_record`）。
  - **原因：** 见 §3.5，`extract_kos_record` 不检查 `max_document_bytes`。因此下列走 `record_envelope_text` 的入口不会按 4096 拒绝：
    - KC 按 ID 找文件（KC:1129）；
    - KPC fast path（KPC:422）、assignment-diff（KPC:539）、lifecycle（KPC:637），以及 KPC files（KPC:173 → :110）；
    - KLC `find_record_file`（KLC:118）。
  - **能拒绝的入口：** KC 工作树（KC:519）、KC 提交快照（KC:549）、KPC records（KPC:170）、KLC `mode_digest --at-commit` 与 registration（KLC:615，经 J-2 改为 Profile 值）。
  - **后果：** 要让测试通过，只能在 `record_envelope_text` / `extract_kos_record` 中新增文档大小检查。这会改变它与 kos_validate 等价的语义，也不在 §3.4 (6) 的改动清单内；否则 S1 会停在 V-ARC-10。
  - **建议：** 把 (e) 改为“Profile `max_envelope_bytes` 设为低于 fixture envelope 的值（如 256），10 条入口各断言按 Profile 上限拒绝（KOS2113 或该入口的等价诊断）；另以 `max_document_bytes` 4096 测 KC:519 / :549、KPC:170、KLC:615 四个按文件大小判定的入口”，期望列同步修改。
  - **基线：** PH4 `42d280d3…3804`；KW 以 `717d06e` 为准。此问题源自 [RAD3] J-3 (b) 的示例“如 `max_document_bytes` 4096”，PH4 把示例写成了定值。
- **R5Ra4-Q-346（Low）：V-ARC-14 没有固定 `--as-of` 与记录来源，会随时间和 cW 写回而失效。**
  - **位置：** PH4:136。命令为 `--branch-delete-check <res_id> --observations <json> --accept-proposed`，只固定了观测值。
  - **实测：** 同一 c1 树加 `--as-of 2027-01-01T00:00:00+08:00` 后，多出 KOS3412 `authorization_expired`（谓词 6 `unknown`），因为 BDA-R5 在 2026-12-31T23:59:59+08:00 到期，诊断不再是 4 条。
  - **另一风险：** 该模式读 `--records-root` 下的实时记录（KLC:893–915 用 `ctx.records`）。cW 写回 RES-23 后，若测试读仓库 `docs/`，形态会改变，导致 cW CI 不绿。
  - **建议：** 写明 V-ARC-14 使用冻结的记录 fixture（c1 / H 状态的副本，写入临时目录）并固定 `--as-of`（早于 2026-12-31T23:59:59+08:00，如 2026-10-09T12:00:00+08:00）。
  - **基线：** PH4 `42d280d3…3804`。
- **R5Ra4-Q-347（Low）：J-3 (a) 的调用点要求与 J-2 的“从 `ctx.limits` / `self.limits` 取值”相互冲突。**
  - **位置：** PH4:132 (a) 要求“第 3.4 节 (6) 所列函数的每次调用都带 `limits=` 关键字”；但 PH4:108–109 允许 KPC `mode_fast_path`、`check_assignment` 与 KC 四个方法“从 `ctx.limits` / `self.limits` 取值”。选择取值路线时，例如 `self.load_working_tree()`、`mode_fast_path(ctx, as_of)`，调用处没有 `limits=`，AST 测试必然失败，取值路线实际上无法使用。
  - **建议：** 把 (a) 改为“经参数接收的函数，其调用带 `limits=`；从 `self.limits` / `ctx.limits` 取值的函数，其内部对 `record_envelope_text` / `load_records_checked` / `extract_kos_record` 的调用以 `self.limits` / `ctx.limits` 传入”。或者删去 J-2 中的取值选项，只保留参数路线。
  - **基线：** PH4 `42d280d3…3804`。此冲突同样源自 [RAD3] J-2 与 J-3 (a) 的原文。
- **R5Ra4-Q-348（Low）：PH4 中两处 sha 简写的尾 4 位与实际文件不符。**
  - **位置：** PH4:27。
    - AR3 写作 `400c218d…7e37`，实际为 `400c218d…ed7e`（全值见 [RAD3]:11）。这是 Rev 4 重填时新引入的错误。
    - QR 写作 `7583ad6a…a5d4`，实际为 `7583ad6a…d5a4`（全值 `7583ad6af53e39fb04954a744764608c331f708686e06f787da02ace60a2d5a4`）。此错误自 PH Rev 2 起就存在；本 lane 在 Rev 2、Rev 3 核对中漏查，在此更正。
  - **其余引用：** 我逐个解析了 PH4 / BD4 / DA4 / CM4 中引用的 sha，其余全部一致，详见 §6。
  - **建议：** Rev 5 更正这两处；或在 Human 确认中注明以 [RAD] / [RAD3] 中的全值为准，并在 DS“§6 追加 19”中记录勘误。
  - **基线：** PH4 `42d280d3…3804`。

**Info（不立 ID）：**
- Info-1：CM4:11 的 hunk 数 30 应为 31。
- Info-2：PH4:277 的 `rg` 默认跳过隐藏文件，建议加 `-uu`（或 `--hidden --no-ignore`）。仓库 `.gitignore` 只忽略 `__pycache__/` 与 `*.pyc`，对 `.json` / `.log` / `.txt` / `.tsv` 没有影响。
- Info-3：PH4:275 建议改用 `rg -o -n`，逐个输出命中再与白名单比对；同时给出截取 Assignment envelope 的具体命令（例如按 ```` ```kos-record ```` 围栏截取）。

## 6. sha 链（第 4 项）

- **git blob（`git hash-object --no-filters`，不写入）：** PH4 `5bfff630…2ba9`、BD4 `4e48488a…0fa1`、CM4 `2e4bf1a3…33bf`，与 BD4:7、CM4:7–8、DA4 第 1 节表一致；DA4 自身 blob 为 `a0217519…8d28`（按设计不在任何文件中引用）。
- **绑定链：**
  - PH4 → BD4:7（48877 B、sha256、blob）；
  - PH4 + BD4 → CM4:7–8；
  - PH4、BD4、CM4 → DA4:5 确认句与 DA4 第 1 节表（CM4 6346 B）；
  - [RAD3]（14576 B、`7c461eea…ea12`）→ PH4:25、DA4 第 1 节表、DA4:13 确认段、DA4 `decision_source`、CM4:3。
  - 全部复算一致，无循环（CM4 不含 DA4 的 sha；DA4 自身 sha 只以占位出现）。
- **其余引用：**
  - PH4:16 的 `7e46d441…5b55`、`b5082ead…9b24`、`921deb99…f0b5`，DA4:87–88 的全值，按 `717d06e` 的 `git show` 复算一致；
  - 17 个文件逐个一致；V-ARC-2 两个 digest 与 RES-23 rows digest `3d04c999…7405` 未改动（Rev 3 已复算）；
  - DA4 中 Rev 1–3 的简写与 human-seen 文件一致。
  - 唯一不符的是 Q-348 的两处。

## 7. scope 与条款逐字节核对（第 3 项）

我用脚本提取 Rev 3 / Rev 4 的对应文本后比对，结果全部相同：

| 对象 | 结果 |
|---|---|
| BD envelope（整块 3393 B），含 `scope` 与 `exclusions` | 相同 |
| DA AUTH-R5 `scope`（2819 B）与 `exclusions` | 相同 |
| DA PD `scope` | 相同 |
| DA 第 2 节第 3 项整段（`#M-S1` / `#M-REC` 等 5 条，1316 B） | `cmp` 一致，sha256 前缀 `6b265581…` |

- AUTH-R5 与 PD 的 `title`、PD 的 `decision_source` / `outcome` 有改动，但都属于版本与记录重填，不是 scope。

## 8. CM4 §4 等 5 项的裁定（第 5 项）

| # | 事项 | 裁定 | 理由 |
|---|---|---|---|
| 1 | PD `decision_source` 加入 [RAD3] 与 21:54 确认（CM4 记在 §2） | 在语义之内 | [RAD3] 第 3 节第 2 步要求在处置确认段逐字加记本处置的确认。Rev 3 的 `decision_source` 已经按同一格式列出 [RAD] / [RAD2]，补上 [RAD3] 才能与确认段一致；连接词由 and 改为逗号只是语法调整。不涉及 scope，schema 对该字段只有 `minLength`。建议今后把这类隐含重填也列进 §4 |
| 2 | BD 性质行未加 [RAD3] | 在语义之内 | [RAD3] 第 3 节第 2 步规定 BDA-R5 只重填 phase doc 的 sha256、blob、字节数与版本号。BD 的内容确实没有按 [RAD3] 修订，“按 [RAD] 与 [RAD2] 修订”仍然属实；加入 [RAD3] 反而会超出“只重填” |
| 3 | J-4 的前置条件写在 PH §4.1 M-S1 引号外，不进 DA `#M-S1` | 在语义之内 | [RAD3] J-4 指定的位置正是 PH 第 3.2 节 cW 行与第 4.1 节 M-S1；第 3 节第 2 步要求 `#M-S1` 条款文字不变。DA:34 的 `#M-S1` 写有“（G-4；phase doc 第 4.1 节）”，DA:36 写有“满足 phase doc 第 3.1 节全部条件”，因此前置条件经引用并入。写在引号外也没有改变 Human 授权的 cW 内容 |
| 4 | KC `kw_record_path` 经 `limits=None` 接收上限 | 在语义之内 | 它是模块级函数（KC:1119），没有 `self`；[RAD3] J-2 KC 条写的是“所列 4 个函数从 `self.limits` 取值**或经参数接收**”。唯一调用处 KC:1049 在 `execute()` 内，可以传 `self.limits` |
| 5 | 隐含重填（PH 落库清单、E1 / E2、第 5 节指针、§9 标题“Rev 2–4”；DA 20:59 一条句外的“本 Rev 3”改为“Rev 3”、G-13 段加记 Rev 3 四份原文、第 2 节第 1 / 4 / 6 项版本号、PD / AUTH title、outcome） | 在语义之内 | 都由 [RAD3] 第 3 节第 2 步（版本号与绑定）和第 4 步（Rev 3 与 Rev 4 文本、AR3 / QR3、Rev 4 报告在 c1 落库）推出。句外“本”字的改动是为避免指代错误；所有改动都不触及确认原话、scope 或条款文字 |

## 9. 独立性披露

- 与执行线共用同一台 box 与同一 gh 账号 `shchnk1103`。
- 我只使用自己的 clone `/workspace/kos-ws-001-review/repo`，未触碰 `/workspace/kw001/kos-agent-kit`。
- 未读 Architecture lane 的报告内容或 scratch（AR3 / AR2 / AR 只核哈希）。

## 10. 副作用

- **git：** 在自己的 clone 上 `git fetch`（22:00–22:10 +08:00 之间）与 `git ls-remote` 各 1 次；`git remote get-url`；对 4 个 Rev 4 文件做 `git hash-object --no-filters`（不写对象）。
- **GitHub 只读 GET（`gh api -i`）：** `repos/shchnk1103/kos-agent-kit`、`…/branches/kos-workspace-001/r2-s10-closeout`、`…/rules/branches/…`（403）、`…/pulls/32`。
- **只读读取：** `/workspace/kw001/human-seen/`、`/workspace/kw001/s10-work/`（17 个文件复制进 scratch）、`/workspace/kos-ws-001-review/` 下的报告（Architecture lane 报告只计算哈希）。
- **scratch：**
  - 目录 `/workspace/kos-ws-001-review/tmp-r5d/`（可执行目录，存放辅助脚本）与 TMPDIR `/dev/shm/kq-r5d`。
  - 刻意创建的 scratch 仓库 `tmp-r5d/sim`：`git clone` 自本 lane clone，本地身份 `sim <sim@example.invalid>`，`update-ref` 将 `origin/main` 指向 `717d06e`；在其中的分支 `scratch-j5` 上做了 2 个演示提交。
  - Python 一律以 `-B` 与 `PYTHONDONTWRITEBYTECODE=1` 运行。
  - 报告写完后，上述 scratch 已全部删除。
- **未做的事：** 无仓库写、无推送、无 PR、无评论、无 merge、无删除他人文件、无 Decision / AUTH 动作、无安装，未使用 `--apply` 或真实 adapter。clone 仍为 `d68d1d6`，工作树干净。
- **唯一交付文件：** 本报告。

## 11. 收尾

- **已授权：** 只读核对、`git fetch` / `ls-remote` 与 GitHub GET、scratch 模拟及清理、写入本报告。
- **待授权：**
  - Human 对 R5 Rev 4 批准文本的 HD2-7 逐字确认。前提是先处理 R5Ra4-Q-345 与 Q-348，方式为 Rev 5（只改 PH 相关行，其余随绑定重填），或在确认中写明采纳第 5 节的更正文本。
  - 是否一并处理 Q-346 / Q-347 与 Info，由 Human 决定。
- **Blocker：** 无硬 Blocker。按 Rev 4 原文直接确认的障碍是 R5Ra4-Q-345：S1 将无法通过 V-ARC-10 (e)。
