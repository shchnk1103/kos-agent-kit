# KOS-WORKSPACE-001 R5 Rev 4→5 差异核对（Quality lane）

- **审阅者：** Grok Bot executor（Quality lane），只读；2026-10-08 22:33–22:50 +08:00。
- **范围：** 只核对 Rev 4→5 的差异，以及 [RAD4] K-1..K-7 是否落实。不重审 Rev 4 已核对的内容。
- **输入（sha256 已全部复算）：**

| 简称 | 文件（`/workspace/kw001/human-seen/`） | 字节 | sha256 |
|---|---|---|---|
| RAD4 | `2026-10-08-2220-R5-Rev4-diffcheck-disposition.md` | 13719 | `b4640fbbf807878fe24691cf8d1ecfd4a8a74b160877562e3ac79fdb144aada7` |
| PH5 | `2026-10-08-2230-R5-phase-doc-draft-rev5.md` | 52488 | `3526e60b9d7196236ef9dd4c458368f4050d7f1f7aa8079193bb083b9a5b2862` |
| BD5 | `2026-10-08-2230-R5-branch-delete-auth-draft-rev5.md` | 9355 | `48b3d36bc0c7e2ba55e1dbb11a9c936bc98fa9a6bec2c2a198ad5242ee57f3ac` |
| CM5 | `2026-10-08-2230-R5-rev5-change-map.md` | 7078 | `467ca7781521f04ab6d3672d82a750ee7d4962065df795fc1da3cbc621313100` |
| DA5 | `2026-10-08-2230-R5-decision-auth-draft-rev5.md` | 20060 | `6db9a5bb0e0b6e46e33b18cf91770f42d5abd97ea6d9b3d0705160f05ce3e863` |

- **Rev 4 对照：** PH4 `42d280d3…3804`（48877 B）、BD4 `f3fa336e…e274`（9355 B）、DA4 `5a68299a…9830`（19139 B）、CM4 `ac7e6a8e…9e8a`（6346 B）。上一份 Quality 报告为 QR4 `R5-Ra-rev4-quality.md`（`613226c0…3fc6`）。
- **代码基线：** `717d06eb40416abd714e2a26f68cf6f0834718c8`。`git fetch` 后 `origin/main` 等于该提交；用 `git archive` 导出到 scratch。KW / KLC / KPC / KC 行号均以它为准。
- **独立性披露：** 本 lane 与执行线共用同一台 box，也共用同一个 gh 账号 `shchnk1103`。只用自己的克隆 `/workspace/kos-ws-001-review/repo`，未触碰 `/workspace/kw001/kos-agent-kit`。未读 Architecture lane 的任何报告或 scratch，`R5-Ra-rev5-architecture.md` 只算了 sha256（24909 B，`aca53850…2916`），没有打开内容。

## 结论

**Pass with conditions**

- K-1..K-7 都按 [RAD4] 写入了 PH5。BD5 与 DA5 只做了重填。AUTH-R5、BDA-R5 的 scope、exclusions 以及 `#M-S1` / `#M-REC` 条款文字与 Rev 4 逐字节一致。sha 链有效，50 个简写 sha 全部按脚本复算一致，Q-348 已修正。
- K-3、K-6、K-7 的命令都实测可运行。K-3 的 fixture 加固定 `--as-of`，连跑三次输出逐字节相同，与实时 `docs/` 的改动无关。
- 条件为 Medium R5Ra5-Q-350：K-1 (e1)/(e2) 要求逐条入口“断言拒绝 + 变异证明”。按 PH5:133 的 fixture 写法，10 条入口中有 7 条在 CLI 层被同一工具的首次记录读取遮蔽。其中 fast path 在目标路径落在 `docs_only_paths` 内时，按预定实现不会拒绝，而是失败开放为 `docs_only`、exit 0。
- 另有 Low 三项：Q-349 是 K-2 (i) 的取值白名单漏了 KLC:135 的 `self.limits()`；Q-351 是 fast path 失败开放应记为已知限制；Q-352 是 V-ARC-14 命令缺少必需参数，照抄运行 exit 64。
- 无 Blocker。

## 1. K 项逐条状态

| K | 是否按 [RAD4] 落实 | 测试或命令能否运行（实测） | 状态 |
|---|---|---|---|
| K-1 | 是。PH5:112 写全三个键；PH5:133 (b) 写全；(e1)/(e2)、对照、变异证明与预期列都与 RAD4:29–32 一致，并逐个点名了 10 条入口（KC 3 / KPC 4 / KLC 3） | 机制在 10 条入口的函数层都得到验证（见 §2.1）。但按所写 fixture 在 CLI 层逐条断言，7 条入口被遮蔽；fast path 不拒绝 | 有条件（Q-350、Q-351） |
| K-2 | 是。(i)–(iii) 与 RAD4:37–39 一致；PH5:107 补列 KC:1049、KPC:702、KLC:139；PH5:268 的 §7.4 第 2 项已同步 | (ii)、(iii) 与 J-2 的取值路径（PH5:109–111）不冲突；(i) 与已传参的 KLC:135 冲突 | 有条件（Q-349） |
| K-3 | 是（PH5:137） | fixture 加固定 `--as-of` 是确定的，并与实时 `docs/` 无关（§2.3）。照抄命令会 exit 64 | 有条件（Q-352） |
| K-4 | 是。PH5:28 写全 AR3 与 QR；PH5:73 记勘误（Rev 2:24、Rev 3:26、Rev 4:27），这三个行号已核对 | — | 落实 |
| K-5 | 是。CM5:11 用 `-U3` 实测：PH 11、BD 2、DA 4；CM5:50 注明 30 应为 31 | 计数复算一致（§5） | 落实 |
| K-6 | 是（PH5:278） | `rg -uu` 加 `find` 实测有效（§2.4） | 落实 |
| K-7 | 是（PH5:276） | `awk` 加 `rg -o -n` 在真实 Assignment 上实测有效（§2.5） | 落实 |

## 2. 实测

**环境：**
- 全部使用 `python3 -B`，设 `PYTHONDONTWRITEBYTECODE=1`，`TMPDIR=/dev/shm/kq-r5e`（tmpfs）。
- 脚本放在 `/workspace/kos-ws-001-review/tmp-r5e/bin/`，不在 noexec 的 `/dev/shm`，结束后已删除。
- 代码一律取 `717d06e` 的导出副本。

### 2.1 K-1：逐条入口

**方法：** `717d06e` 上这些入口还不接收 `limits`。所有 `extract_*` 在调用时都会合并 `kw.DEFAULT_LIMITS`，KLC:615 也直接读取它。因此在进程内改写 `kw.DEFAULT_LIMITS` 可以模拟“上限已传到该入口”；需要只限某一处时，按调用栈改写 `kw.extract_kos_record`。

**fixture：**
- (e1)：envelope 1235 B、文档 2865 B。
- (e2)：envelope 185 B、文档 9015 B。
- KC 提交快照与 KLC registration 使用刻意创建的临时 git 仓库，用后已删除。

**函数层结果：** 每条入口都调用真实函数（KC 用 `SimpleNamespace` 充当 `self`）。

| # | 入口 | 对照（默认上限） | (e1) `max_envelope_bytes` 512 | (e2) `max_document_bytes` 4096 |
|---|---|---|---|---|
| 1 | KC 工作树 `load_working_tree`（KC:519） | 1 条记录，无诊断 | 0 条，`KOS3419` record_unreadable（消息含 KOS2113） | 0 条，`KOS3419`（消息含 KOS2108） |
| 2 | KC 提交快照 `load_at_commit`（KC:544/:549） | 1 条 | 0 条，`KOS3419`（消息含 KOS2113） | 0 条，`KOS3419`（消息含 KOS2108） |
| 3 | KC 按 ID 找文件 `kw_record_path`（KC:1129） | 找到 | `None` | 找到（不读文件，不适用 e2） |
| 4a | KPC records（KPC:170） | 1 条 | 0 条，`KOS3419`（消息含 KOS2113） | 0 条，`KOS3419`（消息含 KOS2108） |
| 4b | KPC files `record_files`（KPC:173→:110） | 1 个 | 0 个 | 1 个 |
| 5 | KPC fast path（KPC:422） | envelope 可读 | `None`（verdict 见下） | 可读 |
| 6 | KPC assignment-diff `check_assignment`（KPC:539） | 通过 envelope 阶段 | `record_unreadable`“kos-record envelope not readable…” | 通过 |
| 7 | KPC lifecycle `auth_lifecycle_change`（KPC:637） | 通过 envelope 阶段（另有无关原因） | 返回“not an authorization record at base and head”；用 AUTH fixture（2156 B）时，默认为 `None` → 512 时为该字符串 | 不变 |
| 8 | KLC `find_record_file`（KLC:118） | 找到 | `None` | 找到 |
| 9 | KLC `mode_digest --at-commit`（:511→`envelope_from_text` :615/:618） | `(envelope, [])` | `(None, ['KOS2113'])` | `(None, ['KOS2108'])` |
| 10 | KLC registration / branch rewrites（`ledger_rows_at` :638） | `{}` | `None` | `None` |

函数层结论：(e1) 10 条入口都会因 512 改变行为；(e2) 4 条读文件入口（KC:519、KC:549、KPC:170、KLC:615）都报 KOS2108。KC:519、KC:549、KPC:170 经 `load_records_checked` 报出时，诊断是 `KOS3419`，消息内含 KOS2108 / KOS2113。

**fast path（CLI，按调用栈只限定某一处；fixture 为 1505 B 的 decision 记录）：**

| 情形 | `docs/guides/decision.md`（在 `docs_only_paths` 内） | `notes/decision.md`（在外） |
|---|---|---|
| 不设上限（对照） | exit 1，`authority_bearing_record` | exit 1，`authority_bearing_record` |
| 只有 fast path 用 512 | **exit 0，`docs_only`，无诊断** | exit 1，`outside_docs_only_paths` |
| KPC 全部入口用 512 | exit 2，`record_unreadable` ×5（KPC:170），verdict 为空 | — |
| 变异体：除 fast path 外都用 512 | 与上一行相同，exit 2，`record_unreadable` ×5 | — |

**CLI 层判断：** 按 PH5:133，fixture 中“被读取的 envelope 一律 ≥ 1024 B”。按这一写法：
- **KPC：** KPC:170 先拒绝全部记录，`fatal` 后不再进入任何模式（KPC:760–762）。fast path、assignment-diff、lifecycle、files 这 4 条都被遮蔽，变异体存活（见上表最后两行）。
- **KLC：** KLC:135 先拒绝，`fatal` 后不进入 handler（KLC:1015–1018）。KLC 的 3 条入口全部被遮蔽。
- **KC：** 按 ID 找文件读的是 KC:519 已拒绝的同一批文件，assignment 为 None 后在 KC:1056 返回，因而被遮蔽。KC:519 与 KC:549 分属不同模式分支（KC:1042–1045），各自可以观测。
- **结论：** 在 CLI 层能被观测、也能杀死变异体的只有 KC:519、KC:549、KPC:170 三条。(e2) 的 KLC:615 在 CLI 层同样会被 KLC:135 遮蔽，除非工作树中的文档小、提交中的文档大。
- **fast path 的语义：** 在 `docs_only_paths` 内，按预定实现（J-2 只加上限）不会拒绝，而是失败开放（KPC:422–426）。所以“各断言拒绝”对它不成立，与测试写在哪一层无关。

### 2.2 K-2：(i)–(iii) 与 J-2 取值路径

`717d06e` 上相关调用的全集，用 `rg` 枚举：
- KC:519、:544、:549、:587、:1129；
- KPC:110、:170、:422、:539、:637；
- KLC:118、:135、:543、:618；
- 以及经参数接收上限的函数的调用：KC:1049；KPC:173、:702；KLC:139、:511、:638、:688、:729、:730、:753、:760。

按 PH5:109–111 的路径逐一对照：
- **KPC：** `self.limits` 是属性，`mode_fast_path` 与 `check_assignment` 用 `ctx.limits`，`record_files` 与 `auth_lifecycle_change` 用参数 `limits`。全部满足 (i)/(ii)。
- **KC：** 方法用 `self.limits`（属性）。`kw_record_path` 是模块级函数（KC:1119），只能走参数路径，调用处 KC:1049 传 `limits=self.limits`。满足 (i)/(ii)。
- **KLC：** `Context.limits()` 是方法（KLC:163）。
  - `find_record_file`、`envelope_from_text`、`ledger_rows_at` 走参数路径，内部传 `limits=limits`。
  - 调用处传 `ctx.limits()`（:511、:688、:729、:730、:753、:760；`branch_rewrites` 带 `ctx`，KLC:747）或 `self.limits()`（:139）。这些只受 (ii) 约束，即关键字存在，满足。
  - **但 KLC:135 `kw.load_records_checked(..., limits=self.limits())` 是 (i) 所列函数的调用，其值 `self.limits()` 不在 (i) 的白名单（`limits` / `self.limits` / `ctx.limits` / `ctx.limits()`）中。** KLC:135 在 PH5:107 中标为“已传”，按 J-2 不应改动。按字面写成的 AST 测试会在这一未改动的行上失败（Q-349）。
- **KLC:543：** 它的值是 `dict(ctx.limits(), …)`，已由 (iii) 豁免，只查关键字。
- **(iii)：** 只约束调用，不影响函数定义中的 `limits=None` 默认值，与 J-2 的“`None` 一律回落”不冲突。

### 2.3 K-3：fixture 与固定 `--as-of`

**fixture 构造：**
- 在 scratch 中按 QR4 的做法重建 c2。
- 以 `717d06e` 的 `docs/` 记录为底，加入从 DA5 / BD5 / [ARD] JSON 块填写的 PD-R5、AUTH-R5、BDA-R5、LEDGER-ARCHIVE。
- Assignment：顶层改指 AUTH-R5，ledger 的 `authorization_refs` 改指 BDA-R5，RES-23 的 `pr_ref` 补齐 head / merge，新增 RES-24 并带 `pr_ref` `{"number": 33}`。R2A 设为 `consumed`。
- 签发与确认时刻刻意填为 2026-10-10T10:00:00+08:00，晚于固定的 as-of，用来检验 PH5:137 所说“不比较 `issued_at`”。
- observations 来自 4 个只读 GET：repo 200、branch 200、rules 403、pulls/32 200，`ls_remote` 为 `117f9f48…`。
- 得到的 fixture 为 `{"records": {29 个文件}, "observations": {…}}`，共 848007 B。

**harness：** 按 PH5:137，先把 fixture 写入新的临时目录，再运行。

**结果：**
- 谓词 1、2、3、5、6 为 `pass`；谓词 4 为 `unknown` / `merge_authorization_unresolved`。
- `tool_result.diagnostics` 恰为 4 条：KOS3415 `$.predicates[4]` RES-23，加 3 条 KOS3418（environment-reservation / planning / resource-ledger 的 version）。exit 2，receipt `exit_code` 2。与 PH5:137 的预期一致。
- run1、run2，以及把实时 `docs/` 中 RES-23 改成 `released` 之后的 run3，输出的 sha256 都是 `e88c9fd545317be4ed8920c7aa37c96fabda8d0ee95a61c9e0bb43fb3db10e57`，逐字节相同。
- 对照：同一命令直接作用于改动后的实时树，结果变为 KOS3403 `extension_schema_invalid`，且没有 receipt。可见 fixture 方案与工作树无关。
- 签发时刻晚于 as-of 也不影响结果。KW:1465 只做 `as_of >= expires_at` 判断，`evaluate_branch_delete` 中没有其他时间比较。

**命令照抄：** 在 fixture 目录下照抄 PH5:137 的命令，exit 64（`the following arguments are required: assignment_id`）。只补上 `KOS-WORKSPACE-001` 仍是 exit 64（`no --records-root given and no Profile record_roots found`）。再补上 `--records-root docs`，并以临时目录为 cwd 或 `--project-root`，才得到上述结果（Q-352）。

### 2.4 K-6

**样本目录：** `docs/evidence/KOS-WORKSPACE-001-R2-S10-postmerge/`，内含 s10-work `post/` 下 10 个文件的副本；`docs/evidence/KOS-WORKSPACE-001-R5/` 为空。

| 情形 | `rg -uu -n '^[[:space:]]*```[[:space:]]*kos-record' <两目录>` | 默认 `rg`（对照） | `find <两目录> -name '*.md'` |
|---|---|---|---|
| A：干净样本 | 无命中（exit 1） | 无命中 | 空 |
| B：加入隐藏的 `.hidden.json`（`  ```  kos-record`）、被 `.gitignore` 忽略的 `ignored.log`、隐藏的 `.note.md` | 命中 2 条（隐藏文件与忽略文件） | **无命中（漏查）** | 输出 `.note.md` |

结论：K-6 的命令按所述工作，可以覆盖隐藏文件与忽略文件。

### 2.5 K-7

- **真实 `717d06e` Assignment：** 照抄 `awk '/^```kos-record$/{f=1;next} /^```$/{f=0} f'`，得到 564 行，是合法 JSON，并与 `extract_kos_record(...).payload` 加换行逐字节相同。开启行与 KW:1766（`line == "```kos-record"`）一致。`rg -o -n '<[^<>]+>'` 无命中。对比：整个文件有 117 处命中（来自正文），说明先提取 envelope 是必要的。
- **模拟 c1/c2 Assignment：** 808 行，同样与 payload 相同，无命中。
- **4 个模拟记录文件（全文）：** 只有 AUTH-R5 正文 :53 命中 `<n>`、`<slug>`，在白名单内；其余三份无命中。真实模板正文也只有白名单内容：R2 AUTH 为 `<n>` / `<slug>`，PD-R2 为 `<path>` ×2 / `<n>` / `<slug>`，R2 BDA 为 0 处。
- **负对照：** 未填写的 [ARD] envelope 命中 `<写入时刻 +08:00>`、`<时刻>`、`<本文件 sha256>`。

## 3. hunk 映射（Rev 4→5，`diff -U0`）

**PH，18 个改动块，全部有落点：**

| Rev 5 行 | 改动 | 映射 |
|---|---|---|
| :1、:3、:10 | 标题、性质行与 Based on 改为 Rev 5，加入 [RAD4] 与 22:26 | 重填 |
| :25–26 | 加入 [RAD4] 行（sha 全值；“凡与 [RAD3] 措辞不同处以 [RAD4] 为准”，对应 RAD4:5） | 重填 |
| :28 | AR3、QR 写全值；加入 AR4 / QR4；“Rev 5 差异核对报告” | K-4 加重填 |
| :73 | c1 落库清单（15 份文本、4 份 CM、AR4 / QR4、7 个 ID、K-4 勘误） | K-4 加重填 |
| :107 | 调用清单补列 KC:1049 / KPC:702 / KLC:139 | K-2 |
| :112 | `DEFAULT_LIMITS` 写全键名，并加 1048576 | K-1 |
| :133 | V-ARC-10 (a)(i)–(iii)、(b)、(e1)、(e2) | K-1、K-2 |
| :137 | V-ARC-14 fixture 与固定 `--as-of` | K-3 |
| :220 | 第 5 节 [RAD4] 指针，“三份”改为“四份” | 重填 |
| :242–243 | E1、E2 改指 Rev 5 与 22:26 | 重填 |
| :268 | §7.4 第 2 项按 (i)–(iii) 核对 | K-2 |
| :276 | §7.4 第 10 项的命令 | K-7 |
| :278 | §7.4 第 12 项的 `find` 与 `rg -uu` | K-6 |
| :287、:289 | 第 8 节与第 9 节标题改为 Rev 5 | 重填 |
| :314 | Revision log | 重填 |

**BD，4 个改动块：** 标题、性质行、§1 改绑 PH5、:53 占位说明。全部是重填。

**DA，15 个改动块：**
- 标题、性质行。
- :5 确认句中的 3 个 Rev 5 sha，:7 sha 绑定。
- :13 “本 Rev 4”改为“Rev 4”，:14 逐字加记 22:26 的确认（与用户转述的确认原话一致）。
- :16 加入 Rev 4 四份原文的简写。
- :22–24 表格三行，:28 RAD4 行，:29 本文件行。
- :33、:41、:43 第 1、4、6 项改为 Rev 5 / revision 5。
- :57、:64、:66、:79 PD title、`decision_source`、outcome、AUTH title。
- 全部是重填或 RAD4 第 3 节第 2 步要求的记录。

**CM5：** 新文件，其中 §1 的落点行号（:28、:73、:107、:112、:133、:137、:268、:276、:278）与 `-U3` 行范围（h1 :1–13 … h11 :311–314）都已复算一致。

**结论：** 没有未映射的 hunk。

## 4. scope / exclusions / 条款逐字节比对（Rev 4 对 Rev 5，`cmp`）

| 提取对象 | 字节 | 结果 |
|---|---|---|
| BDA-R5 整个 envelope JSON 块 | 3377 / 3377 | 相同 |
| BDA-R5 `scope`（原行 / JSON 值） | 1219 / 1204 | 相同 |
| BDA-R5 `exclusions`（原行 / JSON 值） | 230 / 210 | 相同 |
| AUTH-R5 `scope`（原行 / JSON 值） | 2834 / 2819 | 相同 |
| AUTH-R5 `exclusions`（原行 / JSON 值） | 326 / 306 | 相同 |
| PD-R5 `scope`（原行） | 527 | 相同 |
| DA 第 2 节第 3 项 merge 条款（`#M-S1` / `#M-REC`；Rev 4 :33–38 对 Rev 5 :35–40） | 1316 | 相同 |

AUTH-R5 JSON 块的唯一差异是 `title`（“phase doc Rev 4”改为“Rev 5”）。PD 块的差异只在 title、`decision_source` 与 outcome，与 §3 的映射一致。

## 5. sha 链与简写 sha

- **链：**
  - PH5 → BD5 §1（:7，52488 B，sha256 与 blob `6bf13393…` 一致）。
  - → CM5（:7–8，PH5 / BD5 的字节数、sha256、blob 一致；:7–9 中 Rev 4 三份的简写与字节数一致）。
  - → DA5（:5 确认句中的三个 sha；:22–24 表格中三者的字节数、blob、sha256；CM5 blob `22937e88…` 一致）。
  - RAD4 的全值出现在 PH5:26、CM5:3、DA5:14、:28、:64，均一致。
  - blob 用 `git hash-object --no-filters` 复算。
- **简写枚举：** 脚本匹配 `[0-9a-f]{4,}…[0-9a-f]{2,}`，包括不规则形式 `105eabaa…7fdee`、`5018b02f…0a`。共 50 处：PH5 29、BD5 2、DA5 16、CM5 3。
  - 复算范围：human-seen 文件、review 报告（只算 sha256）、`717d06e` 树中的文件、s10-work 文件。
  - **50 处全部复算一致**，且每处标注的文件名与实际所指文件相符（例如 PH5:28 的 AR / AR2 / QR2 / QR3 / AR4 / QR4，DA5:16 的 Rev 1–4 共 15 个文件）。
- **全值：** 4 份文件中的 40 / 64 位十六进制值都能对上文件或提交。rows digest `3d04c999…7405` 用 `kos_ledger_check.py --digest`（`717d06e`）复算一致。PH5:125 的 V-ARC-2 两个 digest 不在差异范围内，未复算。
- **Q-348：** 已修正。PH5:28 写的是 AR3 `400c218d7c3063402d759bb28bb88009aaa19b245a1b50763b0e20017a37ed7e` 与 QR `7583ad6af53e39fb04954a744764608c331f708686e06f787da02ace60a2d5a4` 两个全值，与文件复算一致。PH5 中已不再出现 `…a5d4` / `…7e37`；Rev 2:24、Rev 3:26、Rev 4:27 的旧错误位置已核实。
- **hunk 计数复算：** Rev 3→4 为 `-U3` PH 15 / BD 2 / DA 4，`-U0` 31 / 4 / 15。Rev 4→5 为 `-U3` 11 / 2 / 4，`-U0` 18 / 4 / 15。CM5:11、:13、:50 全部一致。

## 6. findings

### R5Ra5-Q-349（Low）K-2 (i) 的取值白名单漏了 KLC:135 的 `self.limits()`

- **位置：** PH5:133 (a)(i)；对照 PH5:107（“KLC:135 已传”）与 KLC:135（`717d06e`）。RAD4:37 中的原文相同。
- **问题：** KLC:135 是 (i) 所列 `load_records_checked(` 的调用，值为 `self.limits()`，不在白名单中。KLC 的 `Context.limits` 是方法，`Context.__init__` 内部只能写成 `self.limits()`。按字面写成的 AST 测试会在这一按 J-2 不应改动的行上失败。实施者只能违反 (i) 或违反 J-2。
- **建议：** 在 (i) 的白名单中加入 `self.limits()`，限 KLC `Context` 内使用。因为这改动的是 [RAD4] K-2 的字面，需要写入下一份处置。
- **基线：** PH5 `3526e60b…2862`；RAD4 `b4640fbb…aada7`；`717d06e`。

### R5Ra5-Q-350（Medium）K-1 (e1)/(e2) 的逐条“断言拒绝 + 变异证明”在所写 fixture 下大多不可实现

- **位置：** PH5:133 (e1)、(e2) 与预期列。
- **问题：**
  - (1) “fixture 中被读取的 envelope 一律 ≥ 1024 B”使每个工具的首次记录读取（KPC:170、KLC:135、KC:519）先拒绝全部记录，`fatal` 后不再进入模式。KPC files / fast path / assignment-diff / lifecycle、KLC 3 条、KC 按 ID 找文件，共 7 条入口在 CLI 层被遮蔽，去掉该入口上限的变异体会存活（§2.1 实测）。其中 KPC:173、KLC:118、KC:1129 读的就是首次读取的同一批文件，在 CLI 层原理上就无法单独观测。
  - (2) fast path 在目标路径落在 `docs_only_paths` 内时，上限生效后的结果是 `docs_only`、exit 0。“断言拒绝”对它不成立。
  - (3) (e2) 的 KLC:615 在 CLI 层也会被 KLC:135 遮蔽。
- **建议：** 在 V-ARC-10 中写明：
  - (a) (e1)/(e2) 在函数层逐条断言，并列出每条入口的可观测结果，可直接采用 §2.1 的表：KC:519 / :549 / KPC:170 为 `record_unreadable`，消息含 KOS2113 / KOS2108；KC:1129、KLC:118 返回 `None`；KPC:173 跳过该文件；KPC:539 为 `record_unreadable`；KPC:637 返回原因字符串；KLC:511 / :615 为 KOS2113 / KOS2108；`ledger_rows_at` 返回 `None`。
  - (b) 若保留 CLI 层测试，“≥ 1024 B”只用于目标记录，其余 fixture 记录 < 512 B；(e2) 的 KLC:615 用提交中的大文档、工作树中的小文档。
  - (c) fast path 的预期改为：fixture 路径不在 `docs_only_paths` 内时，verdict 从 `authority_bearing_record` 变为 `outside_docs_only_paths`（两者都拒绝，变异体靠 verdict 字符串杀死）；`docs_only_paths` 内的行为见 Q-351。
  - 由于改动的是 [RAD4] K-1 的字面，需要写入下一份处置。
- **基线：** PH5 `3526e60b…2862`；RAD4 `b4640fbb…aada7`；`717d06e`（KPC:414–431、:760–762；KLC:1015–1018；KC:1042–1056）。

### R5Ra5-Q-351（Low）fast path 对不可读 envelope 失败开放；K-1 让 Profile 上限可以触发这一行为

- **位置：** KPC:422–426（`717d06e`）；PH5:109（J-2 让 `mode_fast_path` 从 `ctx.limits` 取值）。
- **问题：** envelope 不可读时 `record_envelope_text` 返回 `None`。若路径匹配 `docs_only_paths`，verdict 就是 `docs_only`，没有诊断（§2.1：1505 B 的 decision 记录在 512 下 exit 0）。超深、重复、未闭合的 envelope 在 `717d06e` 上已经如此。R5 c3 之后，Profile 中较小的 `max_envelope_bytes` 也会触发，而 Profile 上限没有下限（RAD4:19）。CI 中的验证器仍会对该文件报 KOS2113，所以对 R5 的实际风险低。
- **建议：** 不扩大 R5 的代码范围。在 DS 中记为已知限制，并列入后续项（例如：`.md` 中存在 kos-record 围栏但提取失败时，判为 `unreadable`，失败关闭）。若 Human 希望在 R5 内修正，需另行处置，因为这超出 J-2 的允许改动。
- **基线：** PH5 `3526e60b…2862`；`717d06e`。

### R5Ra5-Q-352（Low）V-ARC-14 的命令缺少必需参数，照抄运行 exit 64

- **位置：** PH5:137 测试列（RAD4:45 中的原文相同）。
- **问题：** 命令 `--branch-delete-check RES-23 --observations <json> --as-of 2026-10-09T12:00:00+08:00 --accept-proposed` 缺少位置参数 `KOS-WORKSPACE-001`（KLC:983），也缺少 `--records-root docs`（仓库没有 `.kos/project.json`，KLC:103 会报 UsageError）。实测分别是 exit 64 两次；补齐之后才得到预期结果（§2.3）。
- **建议：** 写全为 `kos_ledger_check.py --branch-delete-check RES-23 KOS-WORKSPACE-001 --records-root docs --project-root <临时目录> --observations <json> --as-of 2026-10-09T12:00:00+08:00 --accept-proposed`。这属于实施时的明确化，不改变 K-3 的意图，可以随 Q-350 一并处置。
- **基线：** PH5 `3526e60b…2862`；`717d06e`。

### Info（不立 ID，沿用 [RAD2] H-12 的先例）

- **Info-1：** RAD4:23 把 `-U0` 的 31 写成“`diff -U3` … 31 个 hunk”。CM5:51 已经记录。可选：在 DS“§6 追加 19”中附带一句，免得落库后的 RAD4 误导读者。
- **Info-2：** PH5:133 的 (e2) 预期列比 RAD4:31 多了“无 Profile 接受”。这与 RAD4:30 中 (e2) 的对照要求一致，属于处置本义之内。
- **Info-3：** K-6 的“无命中”对应 `rg` exit 1，检查脚本须把 exit 1 视为通过，把 exit 2（例如目录不存在）视为失败。`-uu` 不搜二进制文件（需要 `-uuu`）。evidence 都是文本，目前无影响。
- **Info-4：** K-3 的 fixture 在本模拟中为 848007 B（29 个记录文件）。它默认没有 `.kos/project.json`（`717d06e` 上不存在）；若日后加入 Profile，需要同步更新 fixture。
- **Info-5：** PH5:110 说 KC 的 4 个函数“从 `self.limits` 取值或加 `limits=None`”，但 `kw_record_path` 是模块级函数，只能走参数路径。PH5:107 的写法正确，没有冲突。

## 7. CM5 §4 各项裁定

| 项 | 核实 | 裁定 |
|---|---|---|
| “31 hunks under `diff -U3`”（RAD4 §0:23） | Rev 3→4 实测：`-U3` 为 PH 15 / BD 2 / DA 4；`-U0` 为 31 / 4 / 15。CM4 的“30”所用口径是 `-U0`，按此应为 31。RAD4:23 的“`-U3`”标错了口径 | 属于处置本义之内。K-5 要求 CM5 用 `-U3` 实测并注明 30 应为 31，CM5:11、:13、:50 都已做到；:51 如实记录了 RAD4 的措辞错误。除 CM 的说明外不需要其他动作（可选 Info-1） |
| `max_document_bytes` 1048576（PH5:112） | KW:1753 实值为 1048576，正确 | 属于处置本义之内。这是 K-1 写全键名时的澄清性补充，不改变值，也避免与 (e2) 的 4096 混淆 |
| P-25 不改字 | P-25（PH5:306）描述 `read_profile`、`profile_limits` 与允许改动，不含调用清单，也不含 V-ARC-10 (a) 的措辞，与 K-2 不冲突；RAD4 K-2 也没有列到它 | 属于处置本义之内 |
| BD 性质行不加 [RAD3] / [RAD4] | RAD4:78 规定 BDA-R5 只重填 sha、blob、字节数与版本号；Rev 4 的 BD 性质行也没有加 [RAD3]，属同一先例 | 属于处置本义之内 |
| DA `decision_source` 的格式 | 只把 “and” 移到最后一项之前并追加 RAD4 一项（与 Rev 4 相同的模式）；BD5 scope 未受影响 | 属于处置本义之内 |
| 计数 352 / open 7 | 与 RAD4 §2 一致 | 属于处置本义之内。本报告新增 Q-349..352 共 4 个 ID |

## 8. 计数

- 本报告新增 4 个 ID：R5Ra5-Q-349..352（Medium 1、Low 3）。
- 两条 lane 共用编号序列。我未读 Architecture 的 Rev 5 报告，若号码与之冲突，由下一份处置统一重编。
- 前一轮 open 的 7 个 ID 中，Quality 的 R5Ra4-Q-345..348 在本 lane 看来均已落实。Q-345 与 Q-347 的落实带有本报告 Q-350 与 Q-349 的余项。

## 9. 副作用

- `git -C /workspace/kos-ws-001-review/repo fetch` 与 `ls-remote`（refs/heads），约 22:33 +08:00。另有一次 `git ls-remote origin refs/heads/kos-workspace-001/r2-s10-closeout`。
- 约 22:37 +08:00 发出 4 个只读 `gh api --method GET`：repo、branches、rules/branches（403）、pulls/32。没有任何 GitHub 写操作，没有评论，没有提交、推送、PR、merge 或删除；没有接受任何 Decision，也没有签发或消费任何 AUTH。
- 读取的内容：human-seen 中的 RAD4、Rev 4 / Rev 5 文本与 [ARD] 草案，以及 s10-work 下的文件。review 目录中的报告只算 sha256，包括未打开的 `R5-Ra-rev5-architecture.md`。
- scratch：`/workspace/kos-ws-001-review/tmp-r5e/`（脚本、`717d06e` 导出、模拟 fixture、K-6 / K-7 样本）与 `/dev/shm/kq-r5e/`（TMPDIR）。刻意创建过临时 git 仓库（KC 快照 / KLC registration 探针、K-6 样本），只用本地身份 `sim`。以上全部在交付前删除。
- 克隆 `repo/` 保留：HEAD 为 `d68d1d6`，工作树干净，`origin/main` 为 `717d06e`，没有生成 `.pyc`。
- 没有安装任何东西，没有删除他人的文件，没有设置全局 `GIT_DIR`。

## 10. 收尾

- **已授权：** 本次只读核对（读取、只读 GET、fetch / ls-remote、scratch 模拟），均已完成。
- **待授权：**
  - Human 处置 R5Ra5-Q-349..352。其中 Q-349、Q-350 改动的是 [RAD4] K-1 / K-2 的字面，需要写入新的处置；Q-351 记为已知限制或另行决定；Q-352 可以随 Q-350 一并处理。
  - 此后按 HD2-7 确认批准文本（Rev 5 或后续版本），才能进入 R5-S1 Entry。
- **Blocker：** 无。
