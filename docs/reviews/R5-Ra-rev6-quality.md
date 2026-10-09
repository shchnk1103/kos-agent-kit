# KOS-WORKSPACE-001 R5 Rev 5→6 差异核对（Quality lane）

审阅者是本机 Grok 子代理（Quality lane）；与执行线共用同一台 Mac 和 gh 账号 shchnk1103。原来的 Quality agent `a5c8e452-45a6-436f-bd24-be2a3668c72d` 在这台机器上不存在。

- **审阅者：** 本机 Grok 子代理（Quality lane），只读；2026-10-09，报告落笔时本机时钟 20:59 +08:00。
- **范围：** 只核对 Rev 5→6 的差异，以及 [RAD5] L-1..L-8 是否落实、所写命令和断言能否运行。不重审 Rev 5 已核对过的内容。
- **输入（sha256 已全部复算）：**

| 简称 | 文件 | 字节 | sha256 |
|---|---|---|---|
| RAD5 | `/Users/doubleshy0n/Dev/kw001/human-seen/2026-10-08-2250-R5-Rev5-diffcheck-disposition.md` | 14602 | `2acc7cd5099b244d082c17b3d5867de40df3729aadfab0358b900900d65f13dd` |
| PH6 | `…/human-seen/2026-10-09-2038-R5-phase-doc-draft-rev6.md` | 57905 | `3b69a71b5c671eaa4062f1c99f65f78251946730702d9147dcc911012ddb9b7a` |
| BD6 | `…/human-seen/2026-10-09-2038-R5-branch-delete-auth-draft-rev6.md` | 9355 | `e605de785aa16f389d290c5c70979a895957a12582d0cd905ff1e056877ab1ae` |
| CM6 | `…/human-seen/2026-10-09-2038-R5-rev6-change-map.md` | 5994 | `6b2d7f6bf0646eb948f9fa02aa368da5d42cd458496a4291784a84f10ea025e0` |
| DA6 | `…/human-seen/2026-10-09-2038-R5-decision-auth-draft-rev6.md` | 20988 | `b6e6212ecd8b32c7d5ccbe63b149e7b47e74578c40cc3e5758eabf7dd7f57bbe` |

- **Rev 5 对照（同目录，sha256 已复算）：** PH5 `2026-10-08-2230-R5-phase-doc-draft-rev5.md`，52488 B，`3526e60b9d7196236ef9dd4c458368f4050d7f1f7aa8079193bb083b9a5b2862`；BD5 `…-branch-delete-auth-draft-rev5.md`，9355 B，`48b3d36bc0c7e2ba55e1dbb11a9c936bc98fa9a6bec2c2a198ad5242ee57f3ac`；DA5 `…-decision-auth-draft-rev5.md`，20060 B，`6db9a5bb0e0b6e46e33b18cf91770f42d5abd97ea6d9b3d0705160f05ce3e863`；CM5 `…-rev5-change-map.md`，7078 B，`467ca7781521f04ab6d3672d82a750ee7d4962065df795fc1da3cbc621313100`。上一份 Quality 报告为 QR5 `R5-Ra-rev5-quality.md`（28497 B，`67d9562bf91676820620a4590bf71b9db6bd2980030987c4745dc92121580e2c`）。
- **代码基线：** `717d06eb40416abd714e2a26f68cf6f0834718c8`。克隆 `/Users/doubleshy0n/Dev/kos-agent-kit` 的 HEAD 仍是 `37e8f11f6870b4592cd68426e5ef391c094502c6`，工作树干净。没有 checkout。用 `git archive 717d06e` 导出到 `/tmp/r5-rev6-qual/tree`。KW / KLC / KPC / KC 行号均以该提交为准。
- **独立性披露：** 本 lane 与执行线共用同一台 Mac，也共用同一个 gh 账号 `shchnk1103`。未调用 `gh`。未读本轮 Architecture 产出，也没有打开 `/tmp/r5-rev6-arch`。`R5-Ra-rev6-architecture.md` 在本报告落笔时不存在，因此没有 sha256。上一份 Architecture 报告 AR5 只算了 sha256（24909 B，`aca53850d54ed4ff6dd53006e3a725e704b9663c8a627c719fb47de4508a2916`），没有打开正文。

## 结论

**Pass**

- L-1..L-8 都按 [RAD5] 的默认写进了 PH6。BD6 与 DA6 只做了重填和确认记录。AUTH-R5、BDA-R5 的 scope、exclusions，以及 `#M-S1` / `#M-REC` 条款文字与 Rev 5 逐字节相同。sha 链无环。本机能够复算的简写 sha 全部对得上；对不上文件的 18 处都在 Rev 5→6 的 diff hunk 之外，且源字节不在这台 Mac 上（见 §5）。
- 实测：`rg -uuu` 的退出码与 L-7 所写约定一致（无命中 1、有命中 0、目录不存在 2；`-uuu` 能搜到含 NUL 的文件，`-uu` 不能）。V-ARC-14 的完整命令不再是“照抄就 exit 64”。e1 / e2 Profile 经 `717d06e` 的 `kw.schema_errors` 均为 `[]`。
- 无 Blocker、Major、Minor、Low。有 Info，不立 ID（见 §6）。
- 无条件。

## 1. L 项逐条状态

| L | 是否按 [RAD5] 落实 | 测试或命令能否运行（实测） | 状态 |
|---|---|---|---|
| L-1 | 是。PH6:135 改为函数层。(e1)/(e2) 入口表 PH6:144–156 与 RAD5:32–43 逐行相同（13 行，含表头与分隔；11 个数据行）。PH6:142 写明第 4、5 行合为 [RAD3] 的“KPC records / files”一条，入口总数仍为 10；`docs_only_paths` 内的 fast path 不作拒绝断言 | 11 个函数入口不在本轮重放（QR5 §2.1 已测机制；[RAD5] 采用该表）。表内行号在 `717d06e` 上仍指向所述调用：KC:519、:544、:549、:1129；KPC:170、:110、:422、:539、:637；KLC:118、:615、:618、:511、:638 | 落实 |
| L-2 | 是。e1 JSON（PH6:160，696 字符）与 RAD5:47 的对象逐字相同。e2（PH6:164）只把 `max_document_bytes` 改为 4096、`max_envelope_bytes` 改为 65536。断言写成 `kw.schema_errors(<schema>, profile) == []` | 与 `schemas/project-profile-v2.schema.json` 校验，e1 与 e2 都是 `[]`。对照：删掉 `max_files` 得到 `$.record_envelopes.limits: missing max_files`。相对 KW:1753 `DEFAULT_LIMITS`，e1 只偏离 `max_envelope_bytes` 512，e2 只偏离 `max_document_bytes` 4096 | 落实 |
| L-3 | 是。PH6:135 (i) 的取值白名单为参数名 `limits`、`self.limits`、`ctx.limits`、`ctx.limits()`，以及 KLC `Context` 方法内的 `self.limits()`（KLC:135、:139）。(iii) 与 PH5 相同：不得写 `limits=None` 字面值；KLC:543 只查关键字 | `717d06e` 上 KLC:135 已是 `limits=self.limits()`。KLC:139 仍是 `find_record_file(...)` 的调用点（尚未传参）；白名单点名的是 J-2 允许改的这一处，与 PH6:109 的既有句子一致 | 落实 |
| L-4 | 是。PH6:139 的命令与 RAD5:51 逐字相同，并写明 fixture 不含 `.kos/project.json`，日后加入 Profile 时同步更新 fixture | 缺 `assignment_id` 的旧命令 exit 64。完整命令（临时目录代入）exit 2，不是 64。见 §2.2 | 落实 |
| L-5 | 是。PH6:74 的 DS“§6 追加 19”记了已知限制（KPC:422–428，失败开放，R5 S1 不改，R5Ra5-Q-351）。PH6:94 把后续项写成另立 Decision + AUTH，并写“不由本文件授权” | 不改代码，与 [RAD5] 默认一致。KPC:422–428 在 `717d06e` 上仍是：envelope 不是可读记录时，路径不在 `docs_only_paths` 内则 `outside_docs_only_paths`，否则 `docs_only` | 落实 |
| L-6 | 是。PH6:74 在 K-4 勘误旁写入：[RAD4]:23 的“`diff -U3` … 31 个 hunk”应为 `diff -U0` 31 个改动块（`-U3` 为 15）。[RAD4] 原字节未改 | 本轮自己的 `-U3` / `-U0` 计数见 §3，与 CM6:11 一致 | 落实 |
| L-7 | 是。PH6:305 为 `rg -uuu -n`，并写明 exit 1 通过，exit 0（有命中）或 exit 2（如目录不存在）失败，含二进制 | 见 §2.1。约定与 ripgrep 15.2.0 的实测一致 | 落实 |
| L-8 | 是。PH6:112 写明 `kw_record_path`（模块级，KC:1119）只经 `limits=None` 参数接收，KC:1049 传 `limits=self.limits`。句子与 RAD5:59 要求补写的文字一致 | `717d06e` 的 KC:1119 是模块级 `def kw_record_path(...)`，当前签名没有 `limits`。KC:1049 是 `execute` 里的调用点，当前尚未传 `limits`。该句描述的是 c3 要写成的调用，行号指对了现调用 | 落实 |

## 2. 实测

**环境：**

- `python3 -B`，`PYTHONDONTWRITEBYTECODE=1`。Python 3.12.4。ripgrep 15.2.0。
- 代码只来自 `git archive 717d06eb40416abd714e2a26f68cf6f0834718c8`，目录 `/tmp/r5-rev6-qual/tree`。没有改 `/Users/doubleshy0n/Dev/kos-agent-kit` 的工作树，没有生成 `.pyc`。
- 临时目录都在 `/tmp/r5-rev6-qual/`。没有网络调用，没有 `gh`，没有 `--apply`。

### 2.1 L-7：`rg -uuu` 的退出码

模式与 PH6:305 相同：`^[[:space:]]*```[[:space:]]*kos-record`。

| 样本 | 命令 | 退出码 |
|---|---|---|
| 目录存在、无命中 | `rg -uuu -n` | 1 |
| 文本命中 | `rg -uuu -n` | 0 |
| 目录不存在 | `rg -uuu -n` | 2（stderr：`No such file or directory`） |
| 含 NUL 的文件里有围栏行 | `rg -uu -n` | 1（不搜二进制） |
| 同上 | `rg -uuu -n` | 0 |
| 隐藏文件 `.secret.md` 有围栏行 | `rg -n` 与 `rg -u -n` | 1 |
| 同上 | `rg -uu -n` | 0 |

`find <两个空目录> -name '*.md'` 输出为空、退出码 0；放入一个 `.md` 后列出该文件。与 PH6:305 前半句的“输出为空”用法一致。evidence 目录本身还不存在，本轮没有对仓库里的 `docs/evidence/` 下结论。

### 2.2 L-4：V-ARC-14 命令不再是照抄 exit 64

脚本：`/tmp/r5-rev6-qual/tree/scripts/kos_ledger_check.py`。用法错误的退出码在 KLC:1022–1024 回到 `kw.EXIT_USAGE`（KW:44，值为 64）。

- **旧命令**（PH5 的简写：没有位置参数，也没有 `--records-root` / `--project-root`）：exit **64**，stderr `usage error: the following arguments are required: assignment_id`。
- **PH6:139 的完整命令**，把 `<临时目录>` 换成新建绝对路径，写入 `observations.json`（`{}`），`docs/` 为空：exit **2**。stdout 里 `tool_result.exit_code` 为 2，诊断 `KOS3419`（assignment not found under the records roots）。不是 64。
- 同一完整参数，但 observations 路径不存在：仍是 exit **2** / `KOS3419`。`Context` 在找不到 Assignment 时不会进入 `mode_branch_delete_check`，因此这次没有落到 observations 的诊断，也没有走到 `LiveObserver`（没有 `gh` / `git ls-remote`）。
- 路径就写成字面量 `<临时目录>`：同样 exit **2**，不是 64。

这只说明参数表面已经能过 argparse。空夹具到不了 PH6:139 预期列的“谓词 1、2、3、5、6 `pass`，谓词 4 `unknown`，诊断恰为 4 条”。那一形态要有 c2 记录原文，属于 Rev 5 已测过的 K-3，本轮不重造 fixture。

### 2.3 L-2：Profile 与 `schema_errors`

`kw.schema_errors` 在 KW:335，签名是 `(schema, value, definition=None)`。PH6 写的参数顺序与之相同。

对 PH6:160 的 e1 对象，以及按 PH6:164 改过两个上限键的 e2 对象：

- `schema_errors(schema, e1) == []`
- `schema_errors(schema, e2) == []`
- 删去 `max_files`：`['$.record_envelopes.limits: missing max_files']`

`DEFAULT_LIMITS`（KW:1753）为 `max_files` 5000、`max_records` 1000、`max_document_bytes` 1048576、`max_envelope_bytes` 65536、`max_json_depth` 24。e1 / e2 的偏离键与“只有该键偏离默认值”一致。512 与 4096 都在 schema 下限之上（`max_envelope_bytes` ≥ 256，`max_document_bytes` ≥ 1024；schema:69–70）。

## 3. hunk 映射（Rev 5→6）

`diff -U3`：PH 11、BD 2、DA 4。`diff -U0`：PH 17、BD 4、DA 15。与 CM6:11 一致。

PH 的 11 个 `-U3` hunk 在 Rev 6 上的行范围与 CM6:13 一致：h1 :1–13；h2 :23–32；h3 :71–77；h4 :91–97；h5 :109–115；h6 :132–168；h7 :244–250；h8 :266–273；h9 :302–308；h10 :311–319；h11 :339–342。

`-U0` 的 17 处：

| # | Rev 6 行 | 落点 |
|---|---|---|
| 1–3 | :1 标题、:3 性质行、:10 Based on | CM6 §2 |
| 4–5 | :26–27 [RAD5]；:29 AR5 / QR5 字节数与 sha256 | CM6 §2 |
| 6 | :74 c1 的落库清单与 DS“§6 追加 19” | L-5、L-6，以及 CM6 §2 的 18 份文本 / 五份 change map / 5 个 ID |
| 7 | :94 | L-5 的第 3.3 节后续项 |
| 8 | :112 | L-8 |
| 9–11 | :135；:139–156 入口表；:158–164 Profile | L-1、L-2、L-3；:139 起的 V-ARC-14 在同一张表的下一行，属 L-4（`-U0` 把 :139 与表后插入分成两块，再加 Profile 一块） |
| 12 | :247 | CM6 §2 第 5 节指针，“四份”改为“五份” |
| 13 | :269–270 | CM6 §2 的 E1、E2 |
| 14 | :305 | L-7 |
| 15–17 | :314 第 8 节；:316 第 9 节标题；:342 Revision log | CM6 §2 |

BD 的 4 处 `-U0`（:1 标题、:3 性质行、:7 绑定 PH6、:53 占位说明）都是 CM6 §2 的重填。性质行没有加入 [RAD5]。

DA 的 15 处 `-U0` 都在 CM6 §2：标题、性质行、确认句三个 sha、sha 绑定段的版本号、22:26 一条把“本 Rev 5”改为“Rev 5”并追加 20:32 一条、G-13 段补上 Rev 5 四份简写、第 1 节三行改为 Rev 6、加 [RAD5] 行、第 2 节第 1 与第 4 项、第 6 项 `revision 6`、PD title、`decision_source`、outcome、AUTH title。

**结论：** 没有未映射的 hunk。CM6 §3 所称未改处已抽查：PH 第 3.6 节 allowlist（4057 B）、第 4 节（3031 B）、第 9 节 P-1..P-25 正文（2174 B，不含第 9 节标题和 Revision log）与 PH5 逐字节相同。BD 自 `## 3.` 起 2306 B 与 BD5 相同，问题项 P-21..P-24 在其中。

## 4. scope / exclusions / 条款逐字节比对（Rev 5 对 Rev 6）

| 提取对象 | 字节 | 结果 |
|---|---|---|
| BDA-R5 整个 `json` 围栏内对象 | 3393 / 3393 | 相同（含 `scope` 与 `extensions`） |
| BDA-R5 `scope` 所在行 | 1218 / 1218 | 相同。JSON 值为 1202 字符 |
| BDA-R5 `exclusions` 所在行 | 229 / 229 | 相同 |
| PD-R5 `scope` 所在行 | 526 / 526 | 相同。JSON 值为 510 字符 |
| AUTH-R5 `scope` 所在行 | 2833 / 2833 | 相同。JSON 值为 2813 字符 |
| AUTH-R5 `exclusions` 所在行 | 325 / 325 | 相同。JSON 值 306 字符，数组本身相同 |
| DA 第 2 节第 3 项 merge 条款（从 `3. **merge` 到第 4 项之前；`#M-S1` / `#M-REC`） | 1315 / 1315 | 相同 |
| DA `## 5` 至文末 | 1072 / 1072 | 相同。第 6 节在其中 |

AUTH-R5 JSON 的唯一叶子差异是 `title`（“phase doc Rev 5”改为“Rev 6”）。PD JSON 的差异只在 `title`、`decision_source`、`outcome`，与 §3 的映射一致。`scope` 没有改。

## 5. sha 链与简写 sha

- **链（无环）：**
  - PH6 不含 BD6、CM6、DA6 的 sha256，也不含这三份的 git blob，不含自身 sha256。
  - BD6:7 含 PH6 的 57905 B、sha256 `3b69a71b…9b7a`、blob `d031beda37b3ccec80598e5e338dfb6099c44a89`。不含 CM6 / DA6。
  - CM6:7–8 含 PH6 与 BD6 的字节数、sha256、blob。不含 DA6 的 sha256，不含自身 sha256，也不含 CM6 的 blob。
  - DA6:5 的确认句，以及 DA6:23–25，含这三份的字节数、blob、sha256。DA6 自身的 sha256 只以 `<本文件完整 sha256>` 占位，全文搜索不到 `b6e6212e…`。DA6 也不含自身 blob `50ae950457167514fdb6a356ec1ce221ca9075c1`。
  - blob 用 `git hash-object --no-filters` 复算，与上表及 DA6:23–25 一致。CM6 的 blob 为 `f21b0597d0001c5a835e566e2c2248e0167e06c9`，只出现在 DA6:25。
- **简写枚举：** 脚本匹配 `[0-9a-fA-F]{4,}…[0-9a-fA-F]{2,}`。共 54 处：PH6 29、BD6 2、CM6 3、DA6 20。没有一处落到两个不同的全值上。
  - 本机语料：human-seen 与 `kos-ws-001-review` 的文件 sha256、这些文件的 git blob、`717d06e` 导出树里 254 个文件的 sha256、文档中出现并用 `git cat-file -t` 证实的 40 位对象，以及空文件 sha256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`。
  - 其中 36 处对上唯一全值。两处 `e3b0c442…b855`（PH6 里 0 B 的 `.err`）等于空文件 sha256。
  - 其余 18 处对不上本机任何文件：PH6:21–22 的 [R2AR] `4c81c24c…dc97` 与 S10 处置 `2117f893…c44b`，以及 PH6:188–206 附近第 3.7 节 evidence 表（含 `f460cef4…4308`、`e57fa757…1e85` 等）。这些行都不在 §3 的 hunk 里。本机没有 `s10-work/`，也没有这两份 human-seen 草案。不把 Rev 5 已核对过、且本轮未改的简写重开为 finding。
- **全值：** 四份 Rev 6 文本里 40/64 位十六进制共 65 处。除下面三类，都能对上文件、blob 或 `git cat-file` 成功的对象：
  - PH6 的 V-ARC-2 两个 digest（`e3f8ba4d…`、`e9c5dc5a…`）在 :127 一带，不在 hunk 内。与 QR5 一样，本轮未复算。
  - rows digest `3d04c999e2c7cb8530895ee0d672ee42aa40c0f9a06f2fa76c15be52abd27405` 出现在 PH6 未改行和 BD6 未改行（BD6:8 的绑定句、envelope 内）。QR5 已用 `--digest` 复算。本轮未重跑。
- **本轮新写的全值**（RAD5、AR5、QR5、PH6、BD6、CM6，以及 Rev 5 三份在 DA6 确认句和表里的全值）已按文件字节复算，全部一致。AR5 / QR5 的字节数 24909 / 28497 也一致。

## 6. findings

本报告没有新的 ID。按本轮约定，Quality 的下一个 ID 才是 R5Ra6-Q-354；偶数序列 354、356、358… 都未使用。Info 不立 ID。

### Info（不立 ID）

- **Info-1：** PH6:135 把 [RAD5] 的“其余键都等于 `DEFAULT_LIMITS`”写成“其余键等于 `DEFAULT_LIMITS`”，并把 e2 那句的句号改成了逗号。“只有该键偏离默认值”仍在。e1 JSON 逐字相同，§2.3 的偏离键也对。不影响 fixture。
- **Info-2：** PH6:135 (a)(ii) 仍写“KC 4 个函数中采用该路径者”。L-8 已经把 `kw_record_path` 排除在 `self.limits` 之外。限定语是“中采用该路径者”，没有把模块级函数放进“调用处可以不写 `limits=`”的集合。L-8 的指定落点是 PH6:112，不是 (ii)。
- **Info-3：** L-6 的句子用了 “” ，[RAD5]:55 用的是 ‘’。引号内的 `diff -U3` / `diff -U0` 文字相同。
- **Info-4：** DA6:15 的 20:32 确认句没有保留 [RAD5]:3 模板里的反引号，文件名、sha256 与“全部按默认（L-1..L-8）”在同一行，逗号前没有空格。CM6:42 已说明这是把聊天里的三行接成一行。体例与 DA6 里更早的四条确认句相同。本 lane 没有独立的聊天时间戳，不对 20:32 这个分钟另作主张。
- **Info-5：** §2.2 的完整命令在空临时目录上是 exit 2 / `KOS3419`，不是第 4.2 节的四条诊断。这不是 L-4 要修的 exit 64。
- **Info-6：** §5 的 18 处简写和两个 V-ARC-2 digest、rows digest，源不在本机或本轮未重跑，且都不在 Rev 5→6 的改动行上。

## 7. CM6 §4 各项裁定

| 项 | 核实 | 裁定 |
|---|---|---|
| 确认原话的换行 | DA6:15 的句子与 [RAD5] 所要求的文件名、全值 sha256、“全部按默认（L-1..L-8）”一致；反引号未保留 | 属于处置本义之内（Info-4）。CM6 已披露 |
| L-2 在本 Rev 6 写全 Profile，而不是留到 c3 | PH6:158–164 与 PH6:135 已写入完整 e1，并要求 `schema_errors == []`。§2.3 通过 | 属于处置本义之内。[RAD5] 的默认就是本 Rev 6 写入 |
| L-7 用 `rg -uuu` | PH6:305。§2.1：`-uu` 对含 NUL 的文件为 exit 1，`-uuu` 为 exit 0 | 属于处置本义之内 |
| 计数 357，此后从 353 起；本轮不新增 ID | PH6:74 把 Rev 5 差异核对记为 5 个 ID。本报告没有新 ID | 属于处置本义之内。Quality 侧按本轮约定从偶数 R5Ra6-Q-354 起编，本轮空号 |
| BD 性质行不加 [RAD3] / [RAD4] / [RAD5] | BD6:3 只改了 Rev 6 与批准文本文件名，没有 [RAD5] | 属于处置本义之内。与 CM6:46 和 Rev 4、Rev 5 的先例一致 |
| DA `decision_source` | DA6:66 把原来的 “and the Rev 4 …” 改成 “, the Rev 4 …”，并把 “and” 放在 Rev 5 一项之前；20:32 的 [RAD5] 全值与 14602 B 在最后。scope 未改 | 属于处置本义之内 |

## 8. 计数

- 本报告新增 ID：0。
- [RAD5] §2 的 357，以及“此后从 353 起、两条 lane 共用”，本报告不改写。Quality 本轮没有占用任何号码。
- 按 [RAD5] §2：R5Ra5-Q-351 已写入 PH6 的 DS（PH6:74）和后续项（PH6:94）。其余 4 个 ID（R5Rb5-349、R5Ra5-Q-349、Q-350、Q-352）本 lane 认为已按默认落入 PH6。它们是否关闭，仍要等两条 lane 的 Rev 6 差异核对都确认，本报告不单方面写成 open = 0。

## 9. 副作用

- 只读 git：`rev-parse`、`status`、`cat-file`、`hash-object --no-filters`、`archive 717d06e`。没有 fetch，没有 checkout，没有 commit、push、PR、评论、删分支。
- 没有 `gh`。没有 `kos_cleanup --apply`，没有真实 lease 或 adapter。没有改 `/Users/doubleshy0n/Dev/kw001/human-seen/` 里的任何草案。
- 读取的内容：RAD5、Rev 5 / Rev 6 四对文本、QR5（只为对照报告结构）、`717d06e` 导出树里的脚本与 `project-profile-v2.schema.json`。review 目录里的报告只算 sha256，除 QR5 外没有打开正文。`R5-Ra-rev6-architecture.md` 不存在。没有打开 `/tmp/r5-rev6-arch`。
- scratch：`/tmp/r5-rev6-qual/`（导出树、`diff -U3` / `-U0`、rg 样本、V-ARC-14 临时目录）。命令为 `python3 -B`，环境变量 `PYTHONDONTWRITEBYTECODE=1`。
- 克隆 `/Users/doubleshy0n/Dev/kos-agent-kit` 在核对前后都是干净工作树，HEAD 仍为 `37e8f11f6870b4592cd68426e5ef391c094502c6`。

## 10. 收尾

- **已授权：** 本次只读核对（读取、`git archive` / `hash-object`、scratch 里的 `rg` 与 `kos_ledger_check.py`）已完成。
- **待授权：** Human 按 HD2-7 引用 Rev 6 批准文本的 sha256 逐字确认之后，才能进入 R5-S1 Entry。本报告不确认该批准文本。
- **Blocker：** 无。
- **条件：** 无。
