# KOS-WORKSPACE-001 R5 Rev 2 增量复核：Quality lane（R5Ra2-Q）

- **身份与权限：** 独立、只读的 KOS Quality Reviewer。GitHub 只做 GET 与 `git fetch`；不写仓库、不评论、不 Accept Decision、不签发或消费 AUTH；不删除、不安装。Python 一律 `-B` 加 `PYTHONDONTWRITEBYTECODE=1`；TMPDIR 在 tmpfs。
- **依据：** Human 2026-10-08 20:29 +08:00 确认 R-a findings 处置 [RAD]（G-1..G-13 全部按默认）。
- **基线：** `main` = `717d06eb40416abd714e2a26f68cf6f0834718c8`。20:36 `git fetch` 后仍为该值；远端分支只有 `main` 与 `r2-s10-closeout`（`117f9f4`）；open PR 0 个。
- **简称：** PH / BD / DA = phase doc / BDA-R5 / Decision + AUTH 草案（Rev 2）；CM = change map；RAD = findings 处置；KW / KLC / KC / KPC = `scripts/kos_workspace.py` / `kos_ledger_check.py` / `kos_cleanup.py` / `kos_plan_check.py`；AS = Assignment。行号：草案按 box 原文，代码与记录按 `717d06e`。

## 0. 哈希核对（全部本 lane 复算）

| 对象 | B | sha256 | 结果 |
|---|---|---|---|
| RAD `2026-10-08-2030-R5-Ra-findings-disposition.md` | 15773 | `95569139fe585b384a13e87c5acea2c8358fa92d340391f58914b7388a1d9258` | 一致，已通读 |
| PH Rev 2 `2026-10-08-2035-R5-phase-doc-draft-rev2.md` | 32170 | `4e798ed6…2a73`（blob `a340a951…bbc0`） | 一致 |
| BD Rev 2 | 7907 | `0a41daf6…ab42`（blob `4568bf15…2567`） | 一致 |
| DA Rev 2 | 15071 | `f90859a7…1bfd1b` | 一致 |
| CM `2026-10-08-2035-R5-rev2-change-map.md` | 5715 | `22c543ed…438b` | 一致 |
| Rev 1 PH / BD / DA | — | `f1fe7700…` / `0f5fb4fb…` / `8a459c54…` | 与 R-a 时相同，未被改动 |
| AR 报告 `R5-Ra-architecture.md`（PH:24 引用） | 31834 | `82685293…5afb` | 只核哈希，未读内容 |

DA:15–18 表中 Rev 2 的大小、sha256 与 blob，以及 BD:7 绑定的 PH Rev 2 值，均与上表一致。

## 1. 结论

**结论：有条件通过（Pass with conditions）。**

**Rev 2 尚未就绪，暂不宜交 Human 逐字确认。** 原因是有 2 项 Medium：R5Ra2-Q-01（RES-23 “唯一被接受形态”与工具实际输出不符），R5Ra2-Q-02（cW 之后的证据无法记入 cW 的 History）。两条路径任选其一：

- 出 Rev 3，修正这两项（建议同时处理 Low 项）；
- Human 在确认句中逐字接受这两项的修正文本。

两项都是写法问题，不涉及方案。修正之后，本 lane 只需核对差异，不必再做全量复核。

13 项 R5Ra-Q 中，关闭 11 项（其中 4 项附 Low 残留），仍开放 2 项（Q-02 Low、Q-09 Medium）。

## 2. 方法（自行 diff，不依赖 CM）

1. 逐文件 diff Rev 1 与 Rev 2（PH、BD、DA），结果与 CM 第 2 节逐项对照，找出 CM 未列出的改动（第 5 节）。
2. 在 tmpfs 上从 `git archive 717d06e` 展开工作树，按 PH Rev 2 第 3.2 节 c1 行与 DA / BD 的 JSON 模拟 c1：
   - 写入 PD-R5、AUTH-R5、BDA-R5、PD-LEDGER-ARCHIVE 及其镜像；R2A 改为 `consumed`；切换顶层与 ledger 的 ref；补齐 RES-23 `pr_ref`；新增 RES-24 行及表格行；`kos.planning` 追加 `phase_docs`（revision 2）与 `authorization_history`。
   - 两种变体：c1fix 含 V-TPL-1 测试修正，c1nofix 不含。另做 basefix：`717d06e` 加修正后的测试。
3. 在三个解释器上运行全套测试，并运行 `kos-ledger-check` 的 `--size`、`--consistency`、`--closeout`、`--branch-delete-check`，以及 `kos-plan-check --assignment-diff`（在临时 git 仓库中做 base→c1 提交）。
4. 第 4.2 节的谓词 4 观测值来自真实 GET（`pulls/32`、分支、规则）。
5. 用标准库实现的 schema 子集校验器（先对现有记录自检，通过后再用）校验草案中的全部 JSON。
6. 复算 digest、第 3.7 节文件清单的字节数与 sha、各行号引用。

## 3. R5Ra-Q-01..13 状态

| ID | 状态 | 证据与说明 |
|---|---|---|
| Q-01 | **关闭** | PH:68 c1 行写入了 V-TPL-1 修正与变异证明；DA:82 scope 限定了测试文件；PH:206 要求 c1 三个解释器 362 项（加新增项）全部 OK。模拟结果：c1fix 在 3.10 / 3.12 / 3.13 各 `Ran 362` OK，0 failure；c1nofix 失败 1 项，正是该负向对照；basefix 5 项 OK，说明修正后的对照在 `717d06e` 上仍能检出 KOS2437。附带 Info：§7.4 第 2 项只允许改“对照对象与 as-of”，实际修正需要一个读取顶层 ref 的小 helper（glob 须限于 `KOS-WORKSPACE-001-*.md`，以免命中 `_template.md`），以及 docstring 措辞，建议在第 2 项写明这两处也属允许范围。 |
| Q-02 | **仍开放（Low）** | PH:107–125 的 V-ARC 表只有“V 行 / 用例 / 预期”三列；PH:109 统一给出文件名与 fixture 前缀。V-ARC-1、2、10、11、13 的预期不能机械核对：V-ARC-2 只写“等于固定值”，没有给出值；V-ARC-10 没有逐调用点列出。建议：V-ARC-2 写定值（见 Q-13）；表加“命令 / 测试名”列；V-ARC-10 按 8 行调用点逐一列出，或者改为结构测试（扫描 `record_envelope_text(` 调用均传入 `limits`）。 |
| Q-03 | **关闭，残留 Low** | PH:79–87 第 3.3 节已逐项列出。残留：AS:2793 的 P7 / A1（`active → revoked`）和 AS:2794 的 A4 对拍用例（R2Rb-07）没有出现在 PH:84 中。建议补入，或者写明它们由哪一项覆盖。 |
| Q-04 | **关闭，残留 Low** | PH:143–161 共 10 个文件，本 lane 复算合计恰为 50601 B，各 sha 前缀一致；PH:279 的 P-14 不再引用 AS:2938。残留见 R5Ra2-Q-05：漏列 2 个 0 B 的 `.err` 文件（RAD:41 写的是“post/ 全部文件”）；漏列 AS:2945 承诺补记的 c3 check-run 证据。 |
| Q-05 | **关闭** | PH:55–59 的 Codex 判据、起点、超时与留存都已写明。Info：PH:56 写“PR 打开时的自动 review 即为 c1 / c2 的请求”，但 c2 是在开 PR 之后推送的（PH:69），按同一条规则 c2 应该发 `@codex review`。建议改为“即为 c1 的请求”。 |
| Q-06 | **关闭** | PH:43–52 与 BD:66–74 给出预算表、超限后果（KW:1623–1626 已核对）和停止规则。GET 结果：远端只有 `main` 与 `r2-s10-closeout`；ledger 中 `r5-` 行 0 个，`r2-` 行 15 个（RES-9..22 `released`，RES-23 `live`）；下一个 ID 为 RES-24。与预算表一致。 |
| Q-07 | **关闭（确认对象与 T2 出路）** | PH:167 写明 Human 确认 H，并授权“parent 为 H、只改 W5 的 cW”；PH:193–194 写明 T2 出路；DA:22–30 第 3 项同步修改。但由此暴露出一个新的时序问题，见 R5Ra2-Q-02（Medium）。 |
| Q-08 | **关闭** | PH:208–211 写明 `--timeliness` 的预期（exit 1，只有 3 条 KOS3418 与 KOS3106 `pr_merge 23`）、事件源（含 archive evidence 中的原行，[RBD] G-1）与 T5 判定。 |
| Q-09 | **仍开放（Medium）** | 已写出被接受形态（PH:178–184、BD:60、RAD:37），但其中的诊断子句与实际输出不符，按字面会停止 RES-23。详见 R5Ra2-Q-01。 |
| Q-10 | **关闭** | PH:35–36 改为按提交逐个运行 `--size`。重新模拟：`717d06e` 为 55009 B，c1fix 为 56151 B，与 PH:36 的估算（c1 约 56.2 KB）一致。Rev 2 新增的计划内容不增加 envelope 字节（allowlist 和 V-ARC 在 phase doc 正文中）。 |
| Q-11 | **关闭** | §7.4 第 2 项（PH:244）限定了测试文件的改动；PH:54 的冻结路径明确 KC / KPC 只在 c3 可改。 |
| Q-12 | **关闭，残留 Low** | PH:252 已加 regex，DA:94–102 已加占位说明。残留：[ARD] 原文中的 `<写入时刻 +08:00>`（[ARD]:51）和 `<时刻>`（[ARD]:56）不含 regex 的关键词，PD-LEDGER-ARCHIVE 在 c1 由 [ARD] 第 4 节写入时如果漏填，regex 检不出来。DA / BD 中的占位均能被命中，`<n>`、`<slug>` 是有意保留的模式文本。见 R5Ra2-Q-06。 |
| Q-13 | **关闭** | PH:91 写明字符串字典序。复算结果：P:489 命令（23 行，字符串序）为 `3d04c999…7405`；第 1 批 RES-8..22 字符串序为 `e3f8ba4d5e69403d8155efa33b0cf74c56aaf4dc6ddf9c072bb737934d19868a`，数值序为 `e9c5dc5a…`，两者确实不同，V-ARC-2 有区分力。建议把字符串序的完整值写进 V-ARC-2。 |

## 4. CM 第 3 节及表外偏离的裁定

| 偏离 | 裁定 | 理由 |
|---|---|---|
| G-2 / P-25：KW 加 `profile_limits(project_root)`，KC、KPC 各加一处调用 | **同意，附条件** | 属 A-2 (7) 的最小实现，在 DA:82 scope 与 PH:70 c3 范围之内；`limits=None` 时经 KW:1837 `dict(DEFAULT_LIMITS, **(limits or {}))` 回落，现有调用方行为不变。条件：KPC 已经加载 Profile 并支持 `--profile`（KPC:67–68，`self.profile` 在 :166），按 `project_root` 重新读取会忽略 `--profile` 的覆盖。建议签名改为接受已加载的 Profile mapping（如 `profile_limits(profile)`）：KPC 传 `self.profile`，KC 由 `--project-root` 加载后再传入；V-ARC-10 覆盖 KPC `--profile` 的情形。见 R5Ra2-Q-04。 |
| G-2 调用点计数 | **CM 正确，RAD 有误** | `717d06e` 上 `record_envelope_text` 的调用：KC 544、587、1129（3 行 3 次）；KPC 110、422、539（2 次）、637（2 次）（4 行 6 次）；KLC 118。合计 8 行 10 次。RAD:22 写的“6 个调用点”却列了 7 行，与实际不符。PH:101 与 CM:44 的写法与实际一致。另有测试调用 `tests/test_kos_cleanup.py`:248；KLC:543、:618 直接调用 `extract_kos_record`，其中 :618 读 base blob，不传 limits（Info，建议在第 3.4 节 (6) 写明是否纳入）。 |
| G-8：c3 `--assignment-diff` 输出取 `c3/assignment-diff-c3.txt` | **同意** | 已在 PH:143–161 的 10 个文件中，字节数与 sha 已核对；`c3/` 中其他中间产物不落库，合理。 |
| S1 `envelope_fields` 加 `extensions.kos.planning`（PH:138） | **同意（必要）** | c1 须追加 `phase_docs` 与 `authorization_history`。用去掉该项的变异 allowlist 做 base→c1，得到 exit 1，KOS3302 `assignment_change_out_of_bounds`，路径 `$assignment.extensions.kos.planning`；带上该项则 exit 0，只有 3 条 KOS3418。工具只能表达到 `extensions.<name>` 这一级（KPC:512–521），所以这已是最窄的写法，没有放宽 W5。建议 §7.4 第 2 项加一句：“`kos.planning` 只追加 `phase_docs` 与 `authorization_history` 各 1 项”。 |
| M-REC 允许路径加 `docs/evidence/KOS-WORKSPACE-001-R5/`（PH:168；allowlist S-REC，PH:139） | **同意，附条件** | 范围有界，且是落库机器输出所必需的。但 `kw.path_matches` 对以 `dir/` 结尾的模式按前缀匹配（KW:2153–2161），KPC 对其中文件的修改（M）和删除（D）都不报警；`new_file_prefixes` 只能经 supplement 表达（KPC:496–506、:699–706）。S1 的 `docs/product-decisions/human-seen/`、`docs/reviews/`、`...-R2-S10-postmerge/` 同理，PH:54 冻结的“已落库原文”只能靠 §7.4 第 1 项的 `git diff --name-only` 人工核对，而 `--name-only` 区分不出 A 与 M。见 R5Ra2-Q-07。 |

## 5. 抽查与 CM 未列出的改动

**抽查通过（`717d06e`）：**
KW:1623–1626；KLC:163–166；KLC:413–427；KC:1148；WR:66；WR:314；AS:2866；AS:2288；AS:2785–2786；`ops/contract-registry.md`:234；KW:1753 / :1837 / :1848；RES-2..7 共 7726 B（PH:87）；PH:36 的估算值；PH:160 `env-check-c3.log`（12235924 B，`e57fa757…1e85`）。DA:83 新增的 exclusion `tool_or_runtime_install`、`worktree` 与 FIX-2 / CL-FIX AUTH 的先例一致。

**JSON 校验：**
- PD-R5（DA:41）通过。
- AUTH-R5（DA:63）与 BDA-R5（BD:14）在填入 sha 占位后通过；原样的 `<R5 phase doc sha256>` 不符合 pattern，这是设计使然。
- BDA ledger extension 通过 schema 与 `kw`。
- c1 模拟的 planning、ledger、Assignment 通过。
- scratch validate 结果恰为 [KOS2006]。
- PH:129 allowlist 由 KPC 加载成功。

**CM 未列出的改动（逐文件 diff 得出）：**
1. PH 第 9 节 P-1..P-15 删去了全部 7 处“备选”，部分默认项还删去了说明：
   - P-1 不再提示与 [APR] Q-6“RES-2..22，21 行”的差异；
   - P-6 删去“BDA-R5 的快照 digest 绑定不算引用”；
   - P-7 删去“峰值约 56.2 KB；RES-23 不进第 1 批”；
   - P-11 改为“已知限制记入 History”，但没有标 `*`。
   语义上由正文第 3.3 节、第 3.4 节 (9)、PH:257 覆盖，没有改变默认结论。不过 Human 是按“不答即按默认”逐字确认的，删去备选等于减少了可选项。CM 没有说明这一点。（Info）
2. BD P-21、P-24 删去“备选”与依据（[APR] Q-5 的说明）；BD 第 1 节删去“其余 14 个 `r2-` 行已 released”。（Info）
3. DA:110 标题写“Rev 2 无改动”，实际 P-16..P-19 删去了备选与理由，P-20 改为“已按 [RAD] G-13 认定”。标题不准确。（Info）
4. DA 第 5 节“不开 S1 以外的任何步骤”改为“S1 / REC 以外”，属更正（REC 本来就在 AUTH-R5 scope 内）。（Info）
5. PH:208 使用 [RBD]，但 PH 第 0 节的绑定输入与简称都没有定义它。（Info）
6. DA:53–55 `decision_source` 写“2026-10-08T20:29:00+08:00”，秒数是补零得到的，原确认只到分钟。（Info）

## 6. 新 finding（R5Ra2-Q）

### R5Ra2-Q-01（Medium）RES-23 “唯一被接受形态”的诊断子句与工具实际输出不符

- **证据：**
  - PH:180 写“全部诊断恰为 1 条 KOS3415，路径为 RES-23 的 `pr_ref.merge_authorization_ref`”，BD:60 与 RAD:37 写法相同，并规定“其他任何情况都立即停止”（PH:184）。
  - 本 lane 在 c1fix 上用真实 GET 观测值运行 `kos-ledger-check --branch-delete-check RES-23 --accept-proposed`，结果如下：
    - `branch_delete_receipt.exit_code` 为 2；谓词 1、2、3、5、6 为 `pass`；谓词 4 为 `unknown`、token `merge_authorization_unresolved`，`observed` 为 `merged: true`、head `117f9f4`、merge `717d06e`。
    - `tool_result.diagnostics` 共 4 条：KOS3415，`path` `$.predicates[4]`，`res_id` RES-23；另有 3 条 KOS3418 `proposed_version_non_authoritative`（路径为三个扩展的 `.version`）。工具 exit 2。
  - 可见诊断路径不是 `pr_ref.merge_authorization_ref`，“全部诊断恰为 1 条”也不成立。按字面执行，RES-23 必然停止。
- **建议：** 把被接受形态改为“`tool_result.diagnostics` 恰为 KOS3415（`$.predicates[4]`，`res_id` RES-23）加 3 条 KOS3418（`$assignment.extensions['kos.environment-reservation' / 'kos.planning' / 'kos.resource-ledger'].version`），工具 exit 2；receipt `exit_code` 2”，PH:180、BD:60 同步修改。或者在 c1 之后由两条 lane 先实测一次，再把原文写入 History。RAD G-6 的意图不变。

### R5Ra2-Q-02（Medium）cW 之后才产生的 merge 前证据无法记入 cW 的 History

- **证据：**
  - PH:60 规定 merge 前条件 (1)–(9)“在该 PR 的 History 条目中逐项记录”，其中 (1) 全部 check success 的 run ID、(6) Codex 条件，都在 cW 推送之后才产生。
  - PH:167 M-S1 要求“两条 lane 对 cW 的记录类核对已记入 History”，同时规定 cW 之后不得有其他提交，以 `--match-head-commit` cW 合并。PH:73 的 cW 行次序是：写回 cW → 两条 lane 核对 → 全绿、Codex 完成，然后合并。
  - 这三处互相矛盾：cW 的 CI run ID、Codex 结果和 lane 核对结论，只能在 cW 之后的提交中记录，而这种提交又被禁止。
  - R-a 时本 lane 没有指出这一点。Rev 2 明确写出“parent 为 H、cW 之后无其他提交”后，矛盾才变得明显，这里如实补报。
- **建议：** 按 S10 先例（AS:2939）分层写明：
  - cW 的 History 只记录 cW 之前已有的证据，包括 H 上的 run ID / Codex / lane 结论，以及 cW 上本地运行的 `--size` 与复算；
  - cW 自身的 check run ID、Codex 结果和两条 lane 对 cW 的核对结论，由 REC-1 补记，原文按第 3.7 节方式落入 `docs/evidence/KOS-WORKSPACE-001-R5/`；
  - M-S1 的条件改为“已由两条 lane 向 Human 报告（box 报告的 sha256）”，不要求已记入 History；
  - PH:60、:73、:167 与 DA 第 3 项同步修改。

### R5Ra2-Q-03（Low）c1 的 `--consistency` 预期没有写

- **证据：** c1fix 运行 `--consistency` 得到 exit 1：KOS3102 `row_unresolved_field`，路径 `$.rows[RES-24].pr_ref`（pr_merge 分支行缺 `pr_ref.number`），另有 3 条 KOS3418。这是 R2S9-05 已知限制，c2 补齐 number 后即消失（PH:69）。PH:205–206 只写了 c1 的测试预期。
- **建议：** 在第 6 节写明 c1 / c2 两个提交各自的 `--consistency` 与 `--closeout` 预期，以免执行方把这条已知诊断误判为 T5，或把它当作可以忽略的噪声。

### R5Ra2-Q-04（Low）P-25 `profile_limits(project_root)` 会忽略 KPC 的 `--profile`

- **证据：** PH:99 的签名接受 `project_root`。KPC 已按 `--profile` 加载 Profile（KPC:67–68、:166），KC 只有 `--project-root`（KC:1148）。
- **建议：** 见第 4 节。改为接受已加载的 Profile mapping，或者明确 KPC 使用 `self.profile`。V-ARC-10 增加 KPC `--profile` 覆盖的用例。

### R5Ra2-Q-05（Low）第 3.7 节清单不完整

- **证据：** 本 lane 在 box 上只读列出 `/workspace/kw001/s10-work`，有以下文件不在 PH:143–161 中：
  - `post/reconcile-T3-pr32-run1.err` 与 `post/timeliness-postmerge-run1.err`，各 0 B（RAD:41 写的是“post/ 全部文件”）；
  - AS:2945 承诺“由合并后的下一次记录事件补记”的 c3 check 证据：`get/cr-117f9f487934cfecf98c9cab1bfedd4c0b2f37d9.json`（13528 B）与 `get/runs-117f9f4….tsv`（91 B）；
  - `tests-c3post-<v>.log`（65909 / 82495 / 82494 B），AS:2943 称之为 `tests-c3-<v>.log`，名称不一致，Rev 2 也没有说明是否落库。
- **建议：** 补列上述文件，或者逐项写明不落库的理由。50601 B 与 §7.4 第 11 项相应更新。这样也能结清 AS:2945 的补记承诺。

### R5Ra2-Q-06（Low）占位 regex 漏掉 [ARD] 的两处时间占位

- **证据：** PH:252 的 regex 为 `'<[^>]*(sha256|git blob|确认|签发)[^>]*>'`，命不中 [ARD]:51 `<写入时刻 +08:00>` 与 [ARD]:56 `<时刻>`。DA / BD 的占位全部能命中。
- **建议：** 关键词加入 `时刻`，或者改为列出全部占位的白名单清单（只允许 `<n>`、`<slug>` 等模式文本）。

### R5Ra2-Q-07（Low）证据目录与 human-seen / reviews 目录缺少“只新增”的硬性要求

- **证据：** 见第 4 节 M-REC 一行。前缀模式放行 M 与 D（KW:2153–2161）；§7.4 第 1 项用的是 `--name-only`（PH:243）。
- **建议：** PH 写明 `docs/evidence/KOS-WORKSPACE-001-R5/`、`docs/evidence/KOS-WORKSPACE-001-R2-S10-postmerge/`、`docs/product-decisions/human-seen/`、`docs/reviews/`（W 的两个 append-only 文件除外）只允许新增文件。§7.4 第 1 项改用 `git diff --name-status`，要求这些前缀下只出现 `A`。

### R5Ra2-Q-08（Info）X3 “通过”定义没有区分模式

- **证据：** PH:95 写“其余诊断恰为已知 `live` 行的 KOS3101 与 KOS3418”。在 `717d06e` 上：`--closeout` 得到 KOS3101（RES-1、RES-23）加 3 条 KOS3418；`--consistency` 只有 3 条 KOS3418，没有 KOS3101。用同一个“恰为”集合同时套两种模式，字面上不成立。
- **建议：** 按模式分别写：`--closeout` 恰为 KOS3101（RES-1、RES-24）加 3 条 KOS3418；`--consistency` 恰为 3 条 KOS3418。REC 行存在时相应调整。

## 7. 独立性与副作用

- **独立性：** 本 lane 与执行线共用同一台 box 和同一个 gh 账号 `shchnk1103`。没有阅读 Architecture-lane 的报告内容（AR 报告只核哈希）及其 scratch。没有参与草案撰写。
- **副作用：**
  - 对 `/workspace/kos-ws-001-review/repo` 执行 20:36 `git fetch`；`git ls-remote`。
  - GitHub GET：repo、`branches/r2-s10-closeout`、`rules/branches/...`（403）、`pulls/32`、`branches?per_page=100`、`pulls?state=open`。
  - 只读查看 `/workspace/kw001/human-seen` 与 `/workspace/kw001/s10-work`（`post`、`env`、`c3`、`get` 的清单与大小）。
  - scratch 位于 `/workspace/kos-ws-001-review/tmp-r5b/` 与 `/dev/shm/kq-r5b`，其中有一个临时 git 仓库 `g/`，只用局部 `-c user.name=sim`，没有改动全局配置。曾在 `tmp-r5b` 误执行一次 `git init`，随即移除。scratch 在提交本报告后清理。
  - 新写入的文件只有本报告。没有写仓库，没有评论，没有安装任何东西，没有接触 `/workspace/kw001/kos-agent-kit`。

## 8. 收尾

- **已授权：** 本 lane 依据本次指派做只读的增量复核，并写入本报告。仓库、GitHub 与任何记录均无写操作。
- **待授权：** 由 Human 决定 Rev 3 的修订方式，或在确认句中逐字接受 R5Ra2-Q-01 与 Q-02 的修正文本；Low / Info 项是否一并修订。在此之前，PD-R5、AUTH-R5、BDA-R5 都不应签发。
- **Blocker：** R5Ra2-Q-01（RES-23 形态子句不能按字面满足）与 R5Ra2-Q-02（cW 之后的证据无法记录）。在这两项修正或被 Human 明确接受之前，Rev 2 不能进入 Human 的逐字确认。
