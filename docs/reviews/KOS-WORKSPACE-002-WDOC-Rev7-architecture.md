# KOS-WORKSPACE-002 W-DOC Rev 7 差异核对：Architecture lane（只读）

- **Lane：** Architecture（只读差异核对）。范围按 Human 2026-10-16 20:20 +08:00 采纳的收敛标准收窄：只看 Rev 6→7 的改动，以及可能影响 S1 或后续阶段的部分；不通读全文。
- **审阅时刻：** 2026-10-16 20:35 +08:00
- **前一轮：** `W-DOC-Rev6-diffcheck-architecture.md`（27240 B，sha256 `5d129f2f96dcd4d30675ca428e40360d6c7c8ad886eaf7c968732700f8ceb7f8`，本轮复算未变），即 WDOC6-A-01..06 与条件 C6-1、C6-2。
- **依据：** 处置 `2026-10-16-1907-KW002-WDOC-Rev4-disposition.md`（sha256 `796ab395…97ac`，Human 2026-10-16 19:13 +08:00 确认）。
- **披露：** 审阅者为 `KOS Architecture Reviewer`（agent id `fcb4dac4-3537-48b6-9d1b-1659f0fe9f9e`），独立于执行线（iOS开发大师 / Executor），受 DoubleShy0N 指派为 Architecture reviewer。如实披露：与执行线共享同一台主机（box）与同一 gh 账号 `shchnk1103`。本报告不自行认定独立性，是否满足 required-independent 由 Human 最终判定。
- **Quality lane：** 本报告没有打开或查阅 Quality lane 的任何报告或输出。WDOC6-Q-02..05 只依据 WD、WA、变更清单文本与本 lane 自己的核对来评估；文中出现的 Quality 报告 sha 与 Q 编号只作为字符串引用。

## 1. 结论

**Pass。** 没有「必须确认前修」的发现。留下的 1 项 Minor 与 5 项 Note 都标为「可记入 History / 请 Human 接受」，按收敛标准不需要 Rev 8。

- **WDOC6-A-01..06：** 全部落实，C6-1、C6-2 已满足。
- **A-03 简化：** 接受。它是 fail-closed 的，parity 不会在 S1 中卡住；删去 `resource_unregistered` 不损失检测；KOS3114 可以用。终止项与 closeout PR 本身的绑定在合并前成立，残余见 WDOC7-A-05。
- **A-01 标题唯一性：** 接受，关闭 WDOC6-A-01。`uniq -d` 与 `comm` 合用，对重复节（在原节之前或之后）、内容相同的重复节、新增节、尾随空格、CRLF 都能报出；`###` 不算节标题，与工具一致；代码围栏中的假标题会被报出，属于偏严的误报（fail-closed）。WD:212 对"内容不同的重复节"的描述不准确（WDOC7-A-01）；命令没有逐字钉定，也没有钉 `LC_ALL=C`（WDOC7-A-02）。
- **C6-1 的替代：** 足够，理由见第 3 节。

**标签汇总**

| ID | 严重度 | 标签 |
|---|---|---|
| WDOC7-A-01 | Note | 可记入 History / 请 Human 接受 |
| WDOC7-A-02 | Note | 可记入 History / 请 Human 接受 |
| WDOC7-A-03 | Note | 可记入 History / 请 Human 接受 |
| WDOC7-A-04 | Note | 可记入 History / 请 Human 接受 |
| WDOC7-A-05 | Minor | 可记入 History / 请 Human 接受 |
| WDOC7-A-06 | Note | 可记入 History / 请 Human 接受 |
| WDOC6-A-01..06 | — | 已关闭，不需要标签 |
| 「必须确认前修」 | — | 无 |

## 2. 输入与基线

| 对象 | 字节 | 行 | sha256 |
|---|---|---|---|
| WD Rev 7 `human-seen/2026-10-16-2006-KW002-WD-rev7.md` | 56064 | 365 | `ab15659f5bd5abb5a6c8383e12372550cc26bc8530a25277372e0c247e60d5bc`（一致；git blob 复算 `2ff86eb9c0837c6237fd89dd6fad7c9d700ae47f`，一致） |
| WA Rev 7 `human-seen/2026-10-16-2007-KW002-WA-rev7.md` | 23283 | 160 | `c1e741b8af1ebf1b1f469d91f111754ef05d5e6a8cb91a8ab93170b9d0b708c8`（一致） |
| Rev 6→7 清单 `human-seen/2026-10-16-2013-KW002-WDWA-rev7-changes.md` | 9887 | 71 | `5f3c2bf48a47bb5b994e69a3d6752e0426ff543644ba6f37628d950ca1e1c541`（一致） |
| Rev 5→7 累积清单 `human-seen/2026-10-16-2014-KW002-WDWA-rev5-to-rev7-changes.md` | 7746 | 56 | `061c9a104d8a710026c487f85a14dfad6a721fe3d2d03fc1e54443e89f17eded`（一致） |
| tar `KW002-WDOC-Rev7-drafts.tar` | 102400 | — | `70d8d22c040152dcc7497ac65d9be1ea29cea126f25422aa6795dc12df07d9c7`（一致）；4 个成员解压到 `/workspace/kos-ws-002-review/wdoc7/tar`，与 human-seen 同名文件 `cmp` 逐字节相同 |
| WD Rev 6 | 49707 | 354 | `60efe53a…5c8f`（重启后仍在，一致） |
| WA Rev 6 | 21408 | 158 | `ac9a3967…0e89`（重启后仍在，一致） |
| WD Rev 5 | 37193 | 241 | `6ca16c09…d702`（一致） |
| WA Rev 5 | 19055 | 156 | `f589d022…1948`（一致） |
| 处置 | 21683 | 233 | `796ab395…97ac`（一致） |

- **基线：** `main` 仍为 `014fea1d7f74b9cf7125027f1327b83dd8dc14c8`。只读 `git fetch origin` 后的 `origin/main` 与 `gh api` GET `branches/main` 都是这个值；GET `pulls?state=open` 为 0 条；分页 GET `branches` 中 `kos-workspace-002/` 前缀的分支为 0 个。

## 3. C6-1：丢失的 Rev 6 清单与 tar 能否被替代

**判定：足够，C6-1 已满足。**

- **差异核对的对象是字节，不是清单。** Rev 6 的 WD 与 WA 原件在重启后仍在，sha 与派单所列、与本 lane Rev 6 报告所记都一致。本 lane 在 Rev 6 报告中就是直接对字节做的 hunk 归类（因为当时清单已经缺失）。
- **累积清单与字节逐项对上。** 本 lane 用 `diff -U3` 复算：Rev 5→7 的 WD 有 11 个 hunk，WA 有 9 个，头部与累积清单:27-37、:43-51 逐字相同。它第 1 节复述的 Rev 5→6 hunk 头（WD 10、WA 9）也与本 lane Rev 6 报告中的复算一致。Rev 6→7 的 WD 有 14 个 hunk、WA 有 8 个，头部与 Rev 6→7 清单:17-30、:38-45 逐字相同。因此 Rev 5→6 与 Rev 6→7 两段都有可复核的映射，而且都是对着现存字节核对的。
- **丢失的文件不在任何绑定链上。** 两者都是 box-only，不在 7.1 中，不落库，也不在确认原话里（WA:160 没有它们的 sha）。WD:356 与 WA C 节记下了它们的原 sha 和丢失经过。tar 的作用是确认 human-seen 副本与交付时一致，现在这一点由 Rev 6 原件的 sha 直接满足。
- **小瑕疵：** 累积清单中几处"hunk → 内容"的对应写错了（WDOC7-A-04），但每处改动都被某一行覆盖到，没有无法解释的改动。

## 4. 关键评估

### 4.1 A-03 简化（WD:97-100、112-113、141；WA:118）

**判定：接受。**

- **fail-closed。** 两层判定：键形由 schema 与 evaluator 判定，不合格报 `extension_schema_invalid`；数量、位置、`lifecycle`、PR 绑定由 `--closeout` 判定，任一不符报 `ledger_drift`（KOS3114）并阻止 `closed`。KOS3114 在 `scripts/kos_workspace.py:118` 映射为 `EXIT_BLOCKED`，`ops/contract-registry.md:84` 记为 exit 1。不会出现空洞通过；V-WDOC-19 (b)–(f)（WD:141）覆盖每种违规。
- **parity 不会在 S1 中卡住。** 键形只用 `oneOf`、`const`、`required`、`properties`、`additionalProperties`，都在 `kos_workspace.py:324-328` 的 `_KEYWORDS` 中。完整项（8 个键，`additionalProperties: false`）与终止项（恰好 3 个键，`closeout_carrier` 为 `const: true`）互斥，`oneOf` 恰好匹配一个；`closeout_carrier: false` 或多一个键时两者都不匹配，这是 (g) 的用例。不可表达的规则只放在 `--closeout` 中，parity 用例只覆盖键形（WD:99），所以 WDOC6-A-03 指出的分歧不再存在。
- **删去 `resource_unregistered` 不损失检测。**
  - Rev 6 用它来报"终止项之后又合并的前缀 PR"。在 Rev 7 中，这样的 PR 会被两条规则同时报出：它在 `carrier_history` 中没有项，按 WD:96 的逐 PR 规则报 `ledger_drift`；终止项不再是 `merged_at` 最晚的那个，按 WD:99 也报 `ledger_drift`。退出码相同（KOS3115 在 `kos_workspace.py:119` 同样是 `EXIT_BLOCKED`）。
  - T2 的分支残留路径没有变：`--timeliness` 的 `branch_lingering`（WD:106）与 `--reconcile --discover-prefix` 对未登记的存在 ref 报 `resource_unregistered`（`scripts/kos_ledger_check.py:375-388`），都不依赖被删去的那条规则。
- **KOS3114 可以用。** 在 `014fea1d` 上，`ledger_drift` 只在 `--reconcile` 中出现（`kos_ledger_check.py:369`，含义是"记录为 live/retained，观测为 absent"），即记录与观测不一致。终止项的 PR 绑定与"最晚合并"正是记录与列举的不一致，语义吻合；`--closeout` 用 `ledger_drift` 报定稿值不一致，也是 Rev 5 起 V-WDOC-6 就有的用法。数量、位置与 `lifecycle` 三项属于记录内部的不一致，用 KOS3114 有些勉强，但退出码与阻止效果正确（WDOC7-A-06）。
- **WDOC6-A-02 是否关闭：关闭，但有一条残余（WDOC7-A-05）。** 3.7（WD:75）要求例外 PR 的 head 在 `carrier_prefix` 之下；WD:99 要求终止项在合并前是唯一 open 的前缀 PR，合并后是 `merged_at` 最晚的前缀 PR，并且 `head_ref` 一致。Rev 6 的攻击（closeout PR 不在前缀下，终止项指向最后一个工作 PR）在合并前会被拦住：那时最后一个工作 PR 已合并，不是 open 的，所以报 `ledger_drift`。但如果合并前没有运行 `--closeout`，事后只在 `main` 上运行，这个攻击就检测不到了，因为 3.7 的前缀要求只靠文本核对（WD:75 末句）。

### 4.2 A-01 标题唯一性（WD:207-209；WA:80）

**判定：接受，关闭 WDOC6-A-01。**

- **是否钉定了命令：** 部分钉定。`git show H:docs/assignments/KOS-WORKSPACE-002.md | rg '^## ' | sort | uniq -d` 是逐字给出的；`comm -23`/`comm -13` 只有文字描述（"分别比较 `B`、`H` 两侧排序后的 `rg '^## '` 输出"），两者都没有钉 `LC_ALL=C`（WDOC7-A-02）。
- **集合要求：** WD:208 要求 `comm -23` 为空，并且 `comm -13` 恰好是 Resource Ledger 那一行，也就是"`H` 的集合 = `B` 的集合 + Resource Ledger"，满足要求。
- **本 lane 的定点负对照**（scratch clone `/workspace/kos-ws-002-review/wdoc7/sim`，按 WD 7.1 模拟 S1，WA 为 `.md.txt`；脚本 `wdoc7/sim7.py`、`wdoc7/run7.sh`；在 20:20 收窄范围之前已经跑完，之后没有重跑）：

| 情形 | 工具（`--assignment-diff`） | `uniq -d` | `comm -13` | 核对结果 |
|---|---|---|---|---|
| 基准（按 7.1） | 恰好 1 条 KOS3302（Resource Ledger） | 空 | 只有 Resource Ledger | 通过 |
| 改写的 `## Boundary` 插在原节**之前** | 不变（仍只有 1 条 KOS3302） | 1 行 | 多 `## Boundary` | 不通过（被拦住） |
| 改写的 `## Boundary` 插在原节**之后** | 多 1 条 KOS3302 `## Boundary` | 1 行 | 多 `## Boundary` | 不通过 |
| 与原节字节相同的重复 `## Boundary` | 不变 | 1 行 | 多 `## Boundary` | 不通过 |
| 新增 `## Extra Notes` | 多 1 条 KOS3302 | 空 | 多 `## Extra Notes` | 不通过 |
| `## Boundary `（尾随空格）重复节 | 不变（`rstrip` 后归并） | 空 | 多 `## Boundary ` | 不通过（只靠 `comm`） |
| `## Boundary\r`（CRLF）重复节 | 不变 | 空 | 多 `## Boundary^M` | 不通过（只靠 `comm`） |
| `### Boundary` 插在 Authority 节末尾 | 多 1 条 KOS3302 `## Authority` | 空 | 只有 Resource Ledger | 由工具拦住；`###` 不是节标题，与 `markdown_sections` 一致 |
| History 中代码围栏里的 `## Boundary` | 不变（`kos_workspace.py:2250-2265` 忽略围栏内行） | 1 行 | 多 `## Boundary` | 不通过（偏严的误报） |

- **鲁棒性：**
  - `rg '^## '` 找到的标题行是 `markdown_sections` 标题的超集（后者另外排除围栏内的行，并对标题 `rstrip`），所以两者的差异只会导致多报，不会漏报；
  - 尾随空格与 CRLF 只能由 `comm` 报出，`comm` 不可省略；
  - box 的 locale 是 `C.UTF-8`，按字节排序；box 上没有别的 locale，所以无法实测其他排序规则（WDOC7-A-02）；
  - 围栏内的假标题：本 lane 认为应当不通过（偏严）。S1 的 History 没有理由在行首写 `## `，误报的代价是停下来人工确认（WDOC7-A-03）。

## 5. Rev 6→7 hunk 归类与复核

- **hunk 归类：** WD 14 个、WA 8 个 hunk 逐一对照 Rev 6→7 清单:17-30、:38-45，内容与 ID 都对得上，没有无法解释的改动。本 lane 核对过的要点：
  - WD:75 例外 PR 的前缀要求（A-02）；
  - WD:97-100、112-113、141（A-02、A-03）；
  - WD:161-165：落点规则只约束新文件（A-04），行号 :2159、`kos_plan_check.py:108`、`kos_validate.py:386`（A-05），`--include-zero` 计数与 `find`（Q-02）；
  - WD:202 的 `evidence_path` 说明（A-06）；WD:207-209 标题核对（A-01）；
  - WD:133 中 V-WDOC-11 补上 `--derive-merged`（Q-04）；WD:178、331 的 Gates 期限行（Q-05）；
  - WD:212 的参考 dry-run 措辞（Q-03，见 WDOC7-A-01）；
  - WD:355-357、365 的映射、丢失说明与修订记录；
  - WA 的改动都是改绑、轮次更新，以及 WD-3 第 5 项（WA:76-80）与 `scope`（WA:118）的同步。
- **期限值：** WA:123 的 `expires_at` 是 `2026-12-31T23:59:59+08:00`，减 7 天为 `2026-12-24T23:59:59+08:00`，与 WD:178 一致。
- **WA→WD 单向绑定：** WA:10、:33、:160 的 sha256 与 blob，以及 WA:115 的 sha256，都等于复算值 `ab15659f…60d5bc` / `2ff86eb9…ae47f`。WD 中没有 WA Rev 6、Rev 7 的文件名或 sha（`rg -c '2007-KW002|c1e741b8|ac9a3967|1944-KW002'` 为 0）。WA:150-151 写入的本 lane Rev 5、Rev 6 报告 sha 与复算一致。
- **原话模板（WA:160）：** 1572 B，ASCII `"` 为 0 个，`\` 为 0 个；代入后嵌入 Decision envelope，JSON 解析通过。
- **Codex：** 只出现在 WD:301-303（7.4）、WD:361-362（修订记录）、WA:86、WA:141、WA:160，都是"不等待、不发 `@codex review`、不构成前置条件"，符合 15:56 的裁定。
- **WDOC6-Q-02..05（只依据文本与本 lane 自己的核对）：** Q-02 的计数命令已写入（WD:165、WA:77），本 lane 的定点运行为 rc 0、14 个路径各 1 行、WA `.md.txt` 为 2，WA 以 `.md` 放入时 `find` 非空；Q-03 的负对照措辞已改，但重复节一句不准确（WDOC7-A-01）；Q-04 已写入 WD:133；Q-05 已写入 WD:178、331，模拟中 Gates 加一行没有引出额外诊断。这些改动是否完整落实 Quality 发现的原意，本 lane 不作判断。

## 6. Dry-run 的来源标注

- **本 lane 复现**（在 20:20 收窄范围之前已经完成，之后没有重跑）：
  - 按 7.1 模拟时，`--lifecycle` 为 exit 0、KOS3418 ×3、3 处 `bound`，不加 `--accept-proposed` 时 exit 2；`--consistency` 与 `--closeout` 都 exit 0、KOS3418 ×3；
  - `--assignment-diff` 为 exit 1、KOS3418 ×3 加 1 条 KOS3302，path 与 message 与 WD:204 逐字相同；
  - Resource Ledger 1 行，节 293 B，sha `2c0b6ca8…02a2`；`uniq -d` 与 `comm -23` 都为空，`comm -13` 只有 Resource Ledger；围栏计数 rc 0，14 个路径各 1 行；`find` 为空；
  - `bash tests/run.sh` 386 OK；
  - 负对照：WA 以 `.md` 放在 human-seen 时 4 项都 exit 2（KOS3419）；放在 `docs/reviews/` 时 `--assignment-diff` 多一条 KOS3308，V-ARC-12 FAIL；
  - 今天的工具预期失败的情形（属于 S1 的工作，不是缺陷）：加入 `carrier_rules`/`carrier_prefix` 后 4 项都 exit 2，报 KOS3403。
- **起草者记录、本 lane 未复现：** scratch-root `kos_validate` 为 exit 0、`[KOS2006]`；phase doc 多 1 字节报 KOS3306；绑定 `kind: file` 报 KOS3305；篡改 plan-only `expires_at` 报 KOS3308（变更清单:65、:71，WD:212）。

## 7. 各 ID 状态

| ID | 状态 | Rev 7 证据 |
|---|---|---|
| WDOC6-A-01（Minor） | 关闭 | WD:207-209；WA:80；第 4.2 节 |
| WDOC6-A-02（Minor） | 关闭；残余 WDOC7-A-05 | WD:75、97-100、141 (e)(f)；WA:118 |
| WDOC6-A-03（Minor） | 关闭 | WD:98-99、112-113、141 (g) |
| WDOC6-A-04（Note） | 关闭 | WD:161 |
| WDOC6-A-05（Note） | 关闭 | WD:164 |
| WDOC6-A-06（Note） | 关闭 | WD:202 |
| C6-1 | 已满足（替代足够） | 第 3 节 |
| C6-2 | 已满足 | A-01..A-03 都已处理 |

## 8. 新发现

### WDOC7-A-01（Note）WD:212 与变更清单:49 对内容不同的重复节的描述不准确

- **证据：** WD:212 写"内容不同的重复节，工具会报 KOS3302"。本 lane 实测，只有改写的副本在原节**之后**时，工具才多报一条；在原节**之前**时，工具输出不变，因为 `dict(...)` 以最后一次出现为准（`scripts/kos_plan_check.py:584`）。这正是 WDOC6-A-01 当时的复现方式。机械核对在两种情况下都能报出，所以不影响结论。
- **建议：** 更正这一句，或在 History 中注明。
- **标签：** 可记入 History / 请 Human 接受。

### WDOC7-A-02（Note）标题与围栏核对的命令没有完全钉定

- **证据：** WD:208 中 `comm` 只有文字描述；`sort`、`uniq`、`comm` 都没有钉 `LC_ALL=C`。WD:165 的 `rg` 读的是工作树，没有写明必须是 `H` 的干净检出。
- **建议：** 实现审阅时按 `LC_ALL=C`、`git show B:`/`git show H:` 的形式逐字写出命令，并在干净检出的 `H` 上运行，命令原文写进 PR 描述。
- **标签：** 可记入 History / 请 Human 接受。

### WDOC7-A-03（Note）代码围栏中的假标题会让核对不通过

- **证据：** 第 4.2 节最后一行。`rg '^## '` 不区分围栏，`markdown_sections`（`kos_workspace.py:2250-2265`）会区分。
- **建议：** 接受这种偏严的行为；S1 的 History 不在行首写 `## `。万一误报，由核对者人工确认后写明原因。
- **标签：** 可记入 History / 请 Human 接受。

### WDOC7-A-04（Note）累积清单中几处 hunk 与内容的对应写错

- **证据：**
  - 累积清单:32-33：WD hunk 6（`-118,7 +122,7`）实际是 V-WDOC-3，清单写成了"vrows：V-WDOC-1..19"；vrows 行其实在 hunk 5 中；hunk 7 的描述多列了 V-WDOC-3。
  - 累积清单:43：WA hunk 1 列了"命令变量声明"，它其实只在 hunk 5（WA:63）中。
  - 累积清单:47：WA hunk 5 列了 `<origin/main>`，但 WA:63 中没有这个变量。
- 每处改动都被某一行覆盖到，没有无法解释的改动，hunk 数与头部都正确。
- **标签：** 可记入 History / 请 Human 接受。

### WDOC7-A-05（Minor）终止项与 closeout PR 的绑定要求合并前运行 `--closeout`

- **证据：** WD:99 的"唯一 open 前缀 PR"一项能拦住 Rev 6 的攻击，但只在 closeout PR 合并前运行时才起作用。WD:75 的前缀要求只靠文本核对，合并后的"最晚合并"一项看不到不在前缀下的 closeout PR。
- **建议：** Assignment closeout PR 的合并前检查必须包括在线 `--closeout`，结果写进 PR 描述（可以在 002 closeout 的 phase doc 中写明）。工具层面可以加一项可选核对：终止项 PR 的 `merge_commit` 上 Assignment 为 `closed`，而它的第一个父提交上不是。这些都留给后续阶段，不影响 S1。
- **标签：** 可记入 History / 请 Human 接受。

### WDOC7-A-06（Note）终止项的记录内部错误也用 KOS3114

- **证据：** 在 `014fea1d` 上，KOS3114 只表示记录与观测不一致（`kos_ledger_check.py:369`）。终止项的数量、位置与 `lifecycle` 错误是记录内部的不一致，现在也报 KOS3114。退出码（`kos_workspace.py:118`）与阻止效果正确。
- **建议：** S1 实现时，在诊断的 `message` 中区分这些子情形，例如 `terminal item not last`、`terminal item with lifecycle != closed`。
- **标签：** 可记入 History / 请 Human 接受。

## 9. Non-claims

- 审阅者为 `KOS Architecture Reviewer`（agent id `fcb4dac4-3537-48b6-9d1b-1659f0fe9f9e`），独立于执行线（iOS开发大师 / Executor），受 DoubleShy0N 指派为 Architecture reviewer。如实披露：与执行线共享同一台主机（box）与同一 gh 账号 `shchnk1103`。本报告不自行认定独立性，是否满足 required-independent 由 Human 最终判定。
- 本报告没有打开或查阅 Quality lane 的任何报告或输出。
- **范围：** 按 20:20 的收敛标准，本报告只核对 Rev 6→7 的改动与可能影响 S1 或后续阶段的部分，没有通读全文，也不是实现审阅。第 6 节标为"起草者记录、本 lane 未复现"的结果，本 lane 没有采纳为自己的结论。
- **性质：** 本报告不是 Decision，也不是 AUTH。它不授权 S1、push、PR、merge 或任何删除。
- **只读：**
  - `gh api` 只用 GET；`git fetch` 只读；
  - 没有修改 `/workspace/kw001/` 下的任何文件，也没有接触 `/workspace/kw001/kos-agent-kit`；
  - scratch clone 是 `/workspace/kos-ws-002-review/wdoc7/sim`，其中的 scratch 提交只存在于本地，没有 push；脚本、输出与 tar 解压目录都在 `wdoc7/` 下，按指示保留，没有删除；
  - Python 以 `-B`、`PYTHONDONTWRITEBYTECODE=1` 运行。

## 已授权 / 待授权 / Blocker

- **已授权：**
  - 本 lane 对 W-DOC Rev 7 做只读差异核对（PM agent 派单，20:20 收敛标准）；
  - 按处置 N-1..N-21（Human 2026-10-16 19:13 +08:00 确认）及 Rev 5、Rev 6 差异核对的发现起草 Rev 7；
  - Codex 前置条件按 Human 2026-10-16 15:56 +08:00 的裁定改为记录。
  - S1、`PD-KOS-WORKSPACE-002-PHASE-WDOC`、`AUTH-KOS-WORKSPACE-002-WDOC`、push、PR、merge 与分支删除都还没有被授权。
- **待授权：**
  1. Human 接受 WDOC7-A-01..06（1 项 Minor、5 项 Note），把它们记入 History，不出 Rev 8；
  2. Executor 做确认文件，Human 逐字确认原话（绑定 WD Rev 7 的 sha 与 blob、WA Rev 7 的 sha，以及各轮报告的 sha）。
- **Blocker：** 无。
