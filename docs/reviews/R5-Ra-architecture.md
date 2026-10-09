# KOS-WORKSPACE-001 R5 R-a 审阅（Architecture）：phase doc、批准文本与 BDA-R5 三份草案

| 项 | 内容 |
|---|---|
| 审阅者与独立性披露 | 审阅者为 `KOS Architecture Reviewer`（agent id `fcb4dac4-3537-48b6-9d1b-1659f0fe9f9e`），独立于执行线（iOS开发大师 / Executor），受 DoubleShy0N 指派为 Architecture reviewer。如实披露：与执行线共享同一台主机（box）与同一 gh 账号 `shchnk1103`。本报告不自行认定独立性，是否满足 required-independent 由 Human 最终判定。 |
| 审阅类型 | R-a 类只读审阅：草案落库之前，在 box 上进行（R5 方案 Q-4） |
| 审阅时间 | 2026-10-08 20:08–20:20 +08:00（box 时钟） |
| 依据 | [APR] `2026-10-08-2000-R5-approach-draft.md`，10671 B，sha256 `d1517fc3c9e82eeb96c76da391e5d0ac2ab4f0abd29b1493fa55db29d2e6f1bb`（Human 19:57 确认，方案 A）；[ARD] `2026-10-08-1455-ledger-archive-decision-draft.md`，9624 B，sha256 `58fcbfca84d1174b44124abe317d717cdc1ca3c306a5d83a9e152db05f5c9fbb`（Human 19:51 确认，A-1..A-5 按默认）。两者完整 sha256 均已复算，结果一致 |
| 基线 | `main` = `717d06eb40416abd714e2a26f68cf6f0834718c8`（PR #32 squash）。用 `gh api` GET tarball 解包到 `/workspace/kos-ws-001-review/r5ra/t-717d06e/` |
| Quality lane | **未参阅 Quality lane 的任何 R-a 输出**，也未阅读或引用其结论 |
| 方法 | 只用 `gh api` GET：tarball、refs、pulls、issues/32 comments 与 reactions、pulls/32 reviews 与 comments。代码运行在 `r5ra/run-*` 临时副本中，`python3 -B`，`PYTHONDONTWRITEBYTECODE=1`，TMPDIR 在 `/dev/shm/r5ra-*`；运行后已删除，副本与解包 `diff -rq` 无差异。未写仓库，未评论，未动分支；对 `/workspace/kw001` 只读 |

缩写与行号：
- 草案：PH = phase doc 草案，DA = 批准文本草案（PD-R5 + AUTH-R5），BD = BDA-R5 草案；APR、ARD 见上表。
- `717d06e` 上的文件：KW = `scripts/kos_workspace.py`，KLC = `scripts/kos_ledger_check.py`，KPC = `scripts/kos_plan_check.py`，KC = `scripts/kos_cleanup.py`，AS = `docs/assignments/KOS-WORKSPACE-001.md`，P = R2 phase doc，WR = `ops/workspace-resources.md`，REG = `ops/contract-registry.md`。

---

## 0. 审阅对象的 sha256 与字节数（复算）

| 对象 | 声明 | 复算 | git blob（复算） | 结果 |
|---|---|---|---|---|
| PH `2026-10-08-2010-R5-phase-doc-draft.md` | 20990 B，`f1fe7700…1f901e` | 20990 B，`f1fe7700423043cf6cb3846668ade5eb32db72481967b284627894cab5901f1e`，150 行 | `a0210fc1f66b9e597a94e737b19e27551bd622bb`（等于 DA:13、BD:7） | 一致 |
| DA `2026-10-08-2010-R5-decision-auth-draft.md` | 13284 B，`8a459c54…b6ff569` | 13284 B，`8a459c54cfb21f291193d2efa1327584428c9f937984da91e34b9bb35b6ff569`，98 行 | — | 一致 |
| BD `2026-10-08-2010-R5-branch-delete-auth-draft.md` | 6952 B，`0f5fb4fb…277a4c` | 6952 B，`0f5fb4fb23e9d260d32a2389b79af758cc2f1da12243ba17fdb9dbaf13277a4c`，69 行 | `bfdf35199c2d0d777f5b2f079b8043702c3d21e6`（等于 DA:14） | 一致 |

**没有发现不一致。** 其他引用值也已复算：
- AUTH-R5 绑定的 PLAN 与 D 两个 sha256（`b5082ead…9b24`、`921deb99…f0b5`），与 `717d06e` 上的文件一致。
- P 的 sha256 为 `7e46d441…5b55`，一致。
- `717d06e` 上 envelope 为 55009 B（`--size` 实测）。
- rows digest 为 `3d04c999e2c7cb8530895ee0d672ee42aa40c0f9a06f2fa76c15be52abd27405`（KW:278–288 的算法：按 `res_id` 字符串排序；与 P:489 的命令同一算法），与 BD:8 一致。
- PR #32：`merged: true`，head `117f9f487934cfecf98c9cab1bfedd4c0b2f37d9`，merge commit `717d06e…`。远端分支只有 `main` 与 `kos-workspace-001/r2-s10-closeout` @ `117f9f4`（PH:105–106 的 E4、E5 现时成立）。

---

## 1. 总体结论

**Pass with conditions。**

三份草案总体上符合 [ARD] A-1..A-5、方案 A 与 Q-1..Q-10，sha 绑定链无循环，三项不变量（2 行限制、61440 停止线、两项禁令）没有被放宽。下列两项 Major 须在 Human 确认批准文本之前，由 Rev 2 修正，或由 Human 逐字裁定：

1. **R5Ra-01：** [ARD] A-2 (7) 要求所有 `record_envelope_text` 调用方改读 Profile 上限，而其中两个调用方文件不在 S1 文件清单与 AUTH-R5 scope 之内。按现稿实现会达不到 A-2 (7)，要补又会越出 scope。
2. **R5Ra-02：** “archive 生效”要到 REC-1 才能确认，所以 REC-1 的分支仍在 2 行限制之内。后备名额要同时承担三种用途：S1 重做、T2 回落、REC-1。任何一种偏离都会再次形成 R2Rb-05 式的僵局，而草案没有停止规则。

Minor 7 项（R5Ra-03..09）建议在 Rev 2 中一并修正。Note 5 项（R5Ra-10..14）可以在实现时处理。无 Blocker。

---

## 2. 重点核对

### 2.1 与 [ARD] A-1..A-5 的一致性

| 条款 | 草案落点 | 判定 |
|---|---|---|
| A-1 Entry 条件，实现位于 (a) 行 | PH:104（E3）、PH:36（S1 = (a) 行，RES-24） | 一致 |
| A-2 (1) append-only，不反归档 | PH:62 | 一致；但 append-only 的工具核对落点不可执行，见 R5Ra-07 |
| A-2 (2) 指针（count + 规范化 SHA-256）+ 外部 evidence | PH:62–63 | 一致（另加 `res_ids`，P-2） |
| A-2 (3) `--closeout` / `--consistency` 复算，fail-closed | PH:64 | 一致；但 `--closeout` 在本 Assignment 上不可能 exit 0，“通过”须另作定义，见 R5Ra-06 |
| A-2 (4) Markdown 表的显示方式 | PH:65 | 基本一致；与 `--consistency` 解析器的交互未写明，见 R5Ra-11 |
| A-2 (5) 存在未消费 cleanup AUTH 时禁止归档 | PH:66 | 一致；由哪个命令、在哪个时点检查未写明（R5Ra-13） |
| A-2 (6) 65536 不改 | PH:25、PH:67 | 一致 |
| A-2 (7) `record_envelope_text` 读 Profile | PH:67 只加了可选参数，由调用方传入 | **不完整**，见 R5Ra-01 |
| A-2 (8) schema 走 workspace schema 变更并经独立 review | PH:68、PH:50、DA:74 | 一致 |
| A-3 可归档的行 | PH:70、P-1、P-6 | 一致（逐行核对见 2.3） |
| A-4 生效定义 (i)–(iii) 与 Human 确认 | PH:111（X1–X6）、PH:54 | 内容一致；时点安排引出 R5Ra-02 |
| A-5 记录落点 | PH:48（c1 写入 `KOS-WORKSPACE-001-LEDGER-ARCHIVE.md` 与 [ARD] 原字节）、DA:25 | 一致 |

### 2.2 与方案 A 和 Q-1..Q-10 的一致性

- Q-1 方案 A：一致（PH:10、PH:36）。
- Q-2 一份 phase doc，archive 为第一步，其余步骤延后：一致（PH:24、PH:58）。
- Q-3 c1 承载第 11–13、15 项：一致（PH:48）。
- Q-4 先做 R-a，再由 Human 确认：一致（PH:3、PH:102–103）。
- Q-5 两个类别：实现为“白名单 + 唯一类别”（P-21），效果等价，理由成立（见 2.5）。
- Q-6 首次归档 RES-2..22：P-1 改为 RES-8..22。Q-6 原文是“符合 [ARD] A-3 的全部 `released` 行（现为 RES-2..22，21 行，逐行核对）”，以 A-3 为准；按 A-3 逐行核对后只有 RES-8..22 合格（见 2.3）。P-1 如实披露了这一差异，不构成偏离。
- Q-7 merge 前独立 review 加 Codex：一致（PH:52）。
- Q-8 解禁另立 Decision + AUTH：一致（PH:25、PH:58、DA:29）。
- Q-9 D-7：一致（PH:58）。
- Q-10 Codex 条件与评论 scope：一致（PH:39–40、DA:26、DA:74）；判定口径见 R5Ra-04。

### 2.3 P-1：首次归档范围（用 `717d06e` 台账逐行核对）

| 行 | `pr_ref` | `release_evidence` | 对照 A-3 |
|---|---|---|---|
| RES-1 | 无 | 无 | `live`（clone），不归档 |
| RES-2..7 | **全部无 `pr_ref`** | 有（`platform_event` / `hosting_api`，`evidence_ref` 指向 AS `#history`） | A-3 要求分支行“`pr_ref` 四键齐全”，**不合格** |
| RES-8 | 四键齐全（#17；`merge_authorization_ref` 为 “Human confirmation 2026-09-30T14:10:00+08:00”，非空） | `method: receipt` | 合格 |
| RES-9..22 | 四键齐全（#18..#31；`#M-S0b` / `#M-S1..S9` / `#M-REC`） | `method: receipt`，均为 `released` | 合格。写回均已在 `main`（RES-21 / 22 由 `717d06e` 带入） |
| RES-23 | `{32, null, null, …}` | 无 | `live`，不归档 |

- **A-3 中“未消费 AUTH 引用”一项：** 目前在 `main` 上唯一 `active` / `unconsumed` 的 AUTH 是 R2A，没有任何 RES 引用，并且它将在 c1 标 `consumed`。R2 BDA（`r2-` 类覆盖 RES-9..22）已 `consumed`。BDA-R5 绑定 `717d06e` 快照的 digest，但它的谓词 1 只作用于 `live` 行（KW:1614），对已释放行没有任何效力。P-6 把这种情况解释为“不算引用”，结论成立。
- **与 A-1..A-5 的关系：** 不归档 RES-2..7 与 A-3 默认一致。A-3 的备选只放宽 `state`（`observed_absent` / `transferred`），并不放宽“缺 `pr_ref`”；要归档它们，须另立 Decision 修改 A-3。
- **RES-2..7 的长期去向：** 它们在 envelope 中合计 **7726 B**（按现排版逐行计算），会永久留在 `rows` 里。KLC:479–486 对 R1 时期缺 `pr_ref` 的已释放行有既有豁免，`--consistency` 不受影响。phase doc 第 3.3 节没有列出这一后续项，见 R5Ra-12。

### 2.4 P-13：RES-23 谓词 4 的替代判据

- **工具行为（实测代码）：**
  - RES-23 的 `merge_authorization_ref` 是一段说明文字（AS:521），不含 `#`。`_merge_auth_resolves`（KW:1555–1559）会先确认它在 BDA-R5 的 `merge_authorizations` 列表中（BD:46 逐字列入，这一步可以通过），然后用整段文字去 index 查 Decision，查不到，于是报 `merge_authorization_unresolved`（KOS3415，**EXIT_UNKNOWN**，KW:81）。
  - 同一谓词中的 `pr_not_merged`（KOS3521，EXIT_BLOCKED，KW:106）照常由 GET `pulls/32` 核对（KW:1694–1702）。
  - `record()` 只把 exit code 最大的诊断写入谓词的 `token`（KW:1579–1580）。因此谓词 4 的 `result` 必为 `unknown`、`token` 必为 `merge_authorization_unresolved`；即使 PR 事实不符，`pr_not_merged` 也会被这个 token 遮盖，receipt 的 `exit_code` 恒为 2。
- **强度：**
  - 授权来源：AS:2874 的 Human 15:40 逐字原话明确写出“squash-merge S10 PR #32（--match-head-commit …，不带 --delete-branch，RES-23 保留为 live）”，PD-R5 又逐字授权“按 §4.2 替代判据删除 RES-23”（DA:5、DA:22）。在权威性上，这不弱于“解析到 accepted Decision 条款”。
  - 可机器复核性：弱于原判据，因为授权解析这一半只能人工核对；PR 事实这一半仍可由工具复核（receipt 的 `observed` 中有 `merged`、`observed_head_sha`、`observed_merge_commit`）。
  - 与 RES-8 先例（P:251–263）相比，草案缺少“失效条件”与“不构成先例”两项。
- **可执行性：** 可执行，前提是写明被接受的工具输出的精确形态，见 R5Ra-03。

### 2.5 BDA-R5：白名单与有界类别（P-21、P-22）

- **白名单是否有界：** 有界。白名单按 `res_id` 精确匹配（KW:1619），只有 1 行。谓词 2 还要求 ref 与 locator 逐字相同、仓库与 AUTH 一致（KW:1634–1646）；谓词 5 要求 `ls-remote` 等于 `head_sha`（c1 补齐后为 `117f9f4`）。
- **是否可能匹配非预期分支：** 只有在 RES-23 行的 locator 被改写时才会发生，而这由以下三层挡住：§7.4 第 3 项的快照 digest（`717d06e` 上 `3d04c999…`）、`resource_ledger_changed` trigger（REG:263，“已授权行的 locator 改变”）以及 W5 的人工核对。
- **与 `r2-` 15 行有界类别的交互：** 没有交互。R2 BDA 已 `consumed`；BDA-R5 的唯一类别是 `kos-workspace-001/r5-`，白名单行也不计入类别成员（KW:1623）。前缀判定是 `startswith("kos-workspace-001/r5-")`，不会匹配 `r50-` 一类的分支。
- **类别计数语义：** 类别成员包括任意状态的同前缀行（KW:1623–1626）。一旦登记第 3 个 `r5-` 行，该前缀下**所有**行的谓词 1 都会失败（要求 `len(members) <= max_rows`）。这影响 PH:54 关于 REC-1 分支由谁删除的说法，见 R5Ra-08。

### 2.6 sha 绑定链

| 文本 | 写入谁的 sha256 | 被谁绑定 |
|---|---|---|
| PH | 不含另两份的 sha256（已检索 `0f5fb4fb` / `8a459c54` / `bfdf3519`，0 处）；只按文件名指向 DA（PH:3） | BD:7、BD:29、BD:31；DA:5、DA:13 |
| BD | 写入 PH 的 sha256（BD:7，与复算一致），不含 DA 的 sha256（0 处） | DA:5、DA:14 |
| DA | 写入 PH 与 BD 的 sha256；自身的 sha256 只以占位出现（DA:7、DA:15、DA:45） | Human 确认原话 |

链为 PH → BD → DA → Human 原话，**无循环**，且每份都可以定稿：R-a 修订后按 PH:128 / DA:7 的顺序重算即可。

需要注意：PH:3 与 BD:3 各自另给了“单独确认格式”，可能被误用成另一条确认路径。建议写明“单独确认不签发任何 AUTH，以批准文本确认为准”（并入 R5Ra-13）。

### 2.7 不变量

- 2 行限制：PH:36、DA:74（“at most one more … r5- branch before archive is effective”）、BD:10、BD:45（`max_rows` 2）。
- 61440 停止线：PH:29 逐字沿用 [ARD]:19。
- 两项禁令：PH:25、DA:29、DA:47、DA:74；AUTH-R5 exclusions 含 `cleanup_task_resources`、`real_environment_operation`、`host_or_environment_action`；BD:32 含 `cleanup_task_resources`。

**三项均未被放宽。** 唯一的口径问题是 2 行限制下后备名额的用途与 REC-1 的时点，见 R5Ra-02。

### 2.8 AUTH scope、GitHub 写操作与 Codex

- **AUTH-R5 exclusions：** 与 R2A 的 13 个 token 相同，与 REG:196–232 中阶段 AUTH 的 13 个 token 一致。没有 `workspace_schema_change`，这是因为 S1 本身含 additive schema 变更；DA:74 写明“no other schema change”，边界清楚。
- **GitHub 写操作（DA:26、DA:74）：** 限于推送、开 R5 PR、按 M 条款 squash-merge、每次推送后一条正文恰为 `@codex review` 的评论，以及 BDA-R5 下的删除；回复、review、resolve、label、关闭 PR 均不在内。这些边界清楚，评论数等于推送次数，有界。PR 打开时 Codex 会自动 review，所以第一个 head 不必另发评论；建议写明“PR 打开前的推送不发评论”。
- **merge 条款对 Codex 的要求：** PH:40 第 (5)(6) 项要求 Codex 建议按 M-03 处置，并要求最终 head 已被 review；DA:21 引用了这一条。与共享记忆中的规则（merge 前核对 Codex 的评论、inline 建议、review 与 reaction）相符。但“已完成 review”的判定口径与 bot 的实际行为不符，见 R5Ra-04。
- **漏项：** 两个 `record_envelope_text` 调用方文件（R5Ra-01）与 `kos_plan_check.py`（R5Ra-07）不在 scope 内。

### 2.9 Entry、Exit 与 merge 条款

- E1–E6 可执行，E4 / E5 现时成立。
- 可执行性或明确性不足的地方：
  - M-S1 的 merge 确认 sha 与 cW 的先后关系（R5Ra-05）；
  - X3 中 `--closeout` 的“通过”（R5Ra-06）；
  - REC-1 与 2 行限制（R5Ra-02）；
  - append-only 的工具核对（R5Ra-07）。
- T3 / T2 / T5 沿用 P:266–285，合理。

### 2.10 archive 对读台账的工具与 `--size` 预测的影响

- **`--size`：**
  - `717d06e` 上 envelope 为 55009 B，RES-8..22 在 envelope 中占 **41444 B**，与 PH:30 一致。
  - 移除这些行后为 13565 B；加 1 个指针约 0.4 KB，再加 c1 的约 1.2 KB，归档后约 **15.2 KB**；RES-23 释放后约 16 KB。PH:30 写的“约 14 KB / 约 15 KB”略偏低，不影响结论（R5Ra-13）。
  - 峰值约 56.2 KB，低于 61440。
- **`--consistency`（KLC:448–495）：** 按 `## Resource Ledger` 表与 envelope 的 `rows` 逐行比对。被归档的行从两边一起移除，不受影响；派生表中新增的“已归档”一行如果写成表格行，会报 `ledger_table_mismatch`（R5Ra-11）。
- **`--closeout`（KLC:227–262）：** 只看 `rows`。实测 `717d06e` 上 exit 1，原因是 RES-1、RES-23 的 `row_not_terminal`（R5Ra-06）。
- **`--timeliness`（KLC:557–606）：** 读的是事件文件；而 R2 的事件文件由台账 receipt 生成（AS:2919–2920，RES-8..22 的删除时刻取自 `rows`）。归档后，如果生成器不读 evidence，就会“省略事件”，违反 G-1（R5Ra-09）。
- **`--registration`（KLC:670–745）：** 扫描默认分支的全部历史，已归档的 `res_id` 仍在 `introduced` 中，所以 `res_id` 复用会作为 `registration_rewritten` 报出。这对 A-2 (1) 有利。
- **`--reconcile`：** 只比对 `rows` 与观察到的现状。被归档的行都已删除，不会产生 `unregistered`。
- **`kos_validate`：** `kos_validate.py` 中没有任何 `kos.` 相关引用，不受影响。
- **`kos_cleanup`：** 用快照 rows digest 绑定 cleanup AUTH（KC:584–606）。归档会改变 digest，A-2 (5) 已覆盖这种情况。

---

## 3. Findings

| ID | 严重度 | 证据 | 内容 | 建议 |
|---|---|---|---|---|
| R5Ra-01 | Major | PH:67、PH:50（S1 c3 文件清单）、DA:74；ARD:33 (7)；KW:2165–2169；调用方 KC:544、:587、:1129，KPC:110、:422、:539、:637，KLC:118 | [ARD] A-2 (7) 要求 `record_envelope_text` **改为**读取 Profile 的 `max_envelope_bytes` / `max_json_depth`。PH:67 只给函数加可选的 `limits` 参数，“由调用方传入”。但 7 处调用中有 6 处在 `kos_cleanup.py` 与 `kos_plan_check.py`，这两个文件不在 S1 c3 文件清单内，也不在 AUTH-R5 scope 的“files listed per sub-step”中。结果只有两种：A-2 (7) 实质上没有实现，A-4 (ii) 的 review 无法确认 A-2 满足；或者实现时越出 scope | 二选一并写进 Rev 2：(a) 把 `scripts/kos_cleanup.py`、`scripts/kos_plan_check.py` 及对应的测试与 fixture 加入 S1 c3 文件清单和 AUTH-R5 scope，限定为“只改调用处，传入 Profile 上限”；(b) 由 Human 逐字裁定 A-2 (7) 在 S1 只做到“参数加 `kos_ledger_check` 调用处”，其余调用方列入第 3.3 节，并在 A-4 的生效判断中写明这项限制 |
| R5Ra-02 | Major | PH:36（P-15）、PH:54、PH:111（X3、X6）、PH:124、PH:146；DA:74；ARD:19、ARD:35；P:273–275（T2 回落 record-only） | “archive 生效”要等 REC-1 记录 T3 的 digest 复算并取得 Human 的逐字确认（X6）才成立，所以 REC-1 的分支登记在生效之前，仍受 2 行限制。后备名额却要同时承担三种用途：S1 关闭后的重做（P-15）、REC-1，以及 T2 破限时的 record-only 回落（P:273–275 沿用）。只要发生其中任一偏离（S1 重做；删除 RES-23 后 cW 无法在 24h 内合并），REC-1 就没有可登记的行，archive 永远无法生效，重现 R2Rb-05 式的僵局。草案对此没有停止规则。另外，DA:74 的 “at most one more … r5- branch …, and record-only branches r5-rec-…” 可能被读成 record-only 分支不计入 2 行 | Rev 2 写明以下三点：(1) 生效时点。建议采用“S1 合并 → T3 与 digest 复算在 box 上完成 → Human 在聊天中逐字确认生效”即为生效，事实由 REC-1 落库；这样 REC-1 在生效之后，不受 2 行限制。(2) 若维持现读法，后备名额被占用时立即停止并报 Human，并预先写出可选裁定。(3) DA:74 改为“包括 `r5-rec-*` 在内，archive 生效前本阶段至多 2 行” |
| R5Ra-03 | Minor | PH:83、PH:41、BD:58；KW:81、:106、:1555–1559、:1579–1580、:1694–1704；P:251–263 | 替代判据只写了“工具在此项的失败是预期差异”。由于 KOS3415 为 EXIT_UNKNOWN，会遮盖同一谓词中的 `pr_not_merged`，单看谓词的 `token` 无法确认 PR 事实一致。与 RES-8 先例相比，草案还缺“失效条件”与“不构成先例” | 写明被接受的精确形态：谓词 1、2、3、5、6 均为 `pass`；全部诊断恰为 1 条 KOS3415，路径为 `$.rows[RES-23].pr_ref.merge_authorization_ref`；receipt 中谓词 4 的 `observed` 为 `merged: true`、`observed_head_sha` = `117f9f4…`、`observed_merge_commit` = `717d06e…`；其余任何诊断即停止。另补失效条件（PR #32 事实不符、AS:2874 原话被取代、远端 head 不符、PD-R5 未 accepted 等）与“不构成先例”一句 |
| R5Ra-04 | Minor | PH:40 (6)、PH:146（P-9）；GET `issues/32/comments` 6054729506（Codex Review Summary，原地编辑，列 Commit `ca38a32`、Review trigger “PR opened”）；`issues/32/reactions` 553305040（`chatgpt-codex-connector[bot]` 对 **PR 本身** +1，07:24:12Z）；`pulls/32/reviews` 与 `comments` 均为 0 | PH:40 以“review 评论或对 `@codex review` 请求的 👍”判定 Codex 已完成 review。实测 bot 的行为是：把 👍 打在 PR 上，并原地更新一条摘要评论（只有 7 位 commit、触发方式与完成时间）。旧的 👍 会一直留着，无法对应到具体 head；摘要评论被覆盖后历史也会丢失。按现写法，条件 (6) 可能永远不出现，也可能被旧信号误判为满足 | 改写为可复核的判据：在最终 head 之后请求，然后 GET 摘要评论，状态为 Completed，Commit 等于最终 head 前缀，触发方式对应该次请求；GET reviews 与 review comments，确认没有以最终 head 为 `commit_id` 的未处置建议；PR 上 bot 的 +1 晚于该次请求。每次 GET 的原文存 box，并记入 History |
| R5Ra-05 | Minor | PH:53（“Human 逐字 merge 确认（指名 review 后 head）→ 删除 → 写回 cW … `--match-head-commit` cW”）、PH:77（M-S1“写明 `--match-head-commit` sha”）、DA:21 | Human 确认时只能写出 review 后的 head H，此时 cW 尚不存在；而 merge 用的是 cW。M-S1 要求确认中写明 `--match-head-commit` sha，两者矛盾。删除 RES-23 之后，如果 lane 记录类核对或 Codex 对 cW 提出需要改动的建议，会出现新的提交，T2 也开始计时，但草案没有写明此时如何处理 | 写明以下几点：(a) 确认原话授权“parent 为 H、且 H..cW 只改 W5 的写回提交 cW”，工具以 `git diff --name-only H..cW` 与父提交核对；或者改为在 cW 之后再做一次逐字确认。(b) cW 之后若需要 W5 以外的改动，停止并报 Human，T2 风险按 T5 处理（与 R5Ra-02 联动） |
| R5Ra-06 | Minor | PH:54、PH:111（X3）；ARD:35；KLC:227–262；实测 `--closeout --accept-proposed`（`717d06e`）exit 1：KOS3101 `row_not_terminal` RES-1、RES-23 | closeout 门要求全部行都已终结，而 RES-1（clone）永久 `live`，RES-24 或 REC 行在 REC-1 时也是 `live`。所以“`--closeout` 复算 digest 通过”在本 Assignment 上永远拿不到 exit 0，X3 / A-4 (iii) 无法按字面判定 | 把“通过”定义为：archive 相关诊断（新码）为零，且其余诊断恰为已知 `live` 行的 `row_not_terminal` 与 KOS3418；或者为 archive 复算提供独立的模式或输出字段，记入 History |
| R5Ra-07 | Minor | PH:64（“append-only 由 `--assignment-diff`（base→head：既有批次逐字不变）核对”）、PH:37（W5“只在 S1 c1”的字段）、PH:50；KPC:473–505、:545（envelope 字段粒度为 `extensions.kos.resource-ledger` 整体） | `--assignment-diff` 只能判断 `extensions.kos.resource-ledger` 整体能否修改，判断不了 `archive` 既有批次是否逐字不变，也区分不了“只在 c1”。`kos_plan_check.py` 又不在 S1 文件清单内 | 二选一：把 append-only 检查放进 `kos_ledger_check`（在清单内，例如带 `--base` 的 archive 复算）；或者把 `kos_plan_check.py` 及其测试加入清单与 scope。“只在 c1”明确为 §7.4 人工核对项 |
| R5Ra-08 | Minor | PH:54（“若它是 `r5-` 第 2 行，由 BDA-R5 覆盖（`#M-REC`）”）、BD:59、BD:61（P-23）；KW:1623–1626 | 类别成员包括任意状态的同前缀行。删除 REC-1 分支的那次记录事件，如果它自己的分支也是 `r5-` 前缀（第 3 行），所有 `r5-` 行都会报 KOS3109，BDA-R5 就无法删除 REC-1 行，P-23 的消费时点也永远不会到来 | 写明“REC-1 行只能由自身分支不在 `kos-workspace-001/r5-` 前缀下的事件，按 BDA-R5 删除”；或者把 REC-1 行的删除明确交给下一阶段的 BDA。P-23 相应补一句 |
| R5Ra-09 | Minor | PH:96（合并后 `--timeliness`）；KLC:557–606；AS:2919–2920（R2 的事件由台账 receipt 生成）；[RBD] G-1（AS:2795，“不删除、不改写、不省略任何事件”） | 归档后，RES-8..22 的删除与写回事件已不在 `rows` 中。生成器如果照旧只读 `rows`，就会少掉 15 组 T2 事件，等于省略事件，违反 G-1 的裁定口径 | PH 第 6 节写明：事件源包括 archive evidence 中的原行；`--timeliness` 的唯一阻止项仍应为 KOS3106（PR #23），不得声称 exit 0 |
| R5Ra-10 | Note | PH:69（P-5）、PH:62（指针只有 `res_ids`）；KW:1562–1598（evaluator 只读 `records` 与 `assignment`） | “计数包括已归档的同前缀行”需要已归档行的 locator，而指针里没有，evaluator 也不读 evidence 文件。本阶段没有 `r5-` 行被归档，所以没有实际影响 | 在设计中写明：每批记录各前缀的计数，或由 evaluator 读取并校验 evidence，并补上相应的 V-ARC 行 |
| R5Ra-11 | Note | PH:65；KLC:413–427（`parse_table` 在第一个不以 `|` 开头的行停止）、KLC:466–468 | “在行表后加一行”如果写成表格行，会被当作 `res_id` 不存在的行，报 `ledger_table_mismatch` | 明确写成表格之后、空行隔开的说明段落，或同步修改解析器并补测试 |
| R5Ra-12 | Note | PH:132（P-1）、PH:58、PH:124；ARD:34 | RES-2..7（7726 B）在现行 A-3 下永久不可归档，第 3.3 节没有对应的后续项 | 在第 3.3 节加一项：“R1 时期缺 `pr_ref` 的已释放行，是否另立 Decision 修改 A-3” |
| R5Ra-13 | Note | PH:30、PH:66、PH:70、PH:3、BD:3 | (1) 归档后的估算值偏低：实算约 15.2 KB，不是约 14 KB。(2) A-3 中“未 resolved 的 finding”未定义：指 M-03 open，还是包括 accept 后承接的项。(3) cA 中某行未通过 A-3 时怎么办，没有写（建议整批停止，不得改为部分归档）。(4) A-2 (5) 由哪个命令、在 cA 推送前的哪个时点执行，没有写。(5) PH / BD 的单独确认格式可能被误用成另一条确认路径 | 在 Rev 2 中逐项补一句 |
| R5Ra-14 | Note | DA:75；`docs/authorizations/KOS-WORKSPACE-001-R2-FIX-2.md` 的 exclusions；WR:66（行级字段 `archive_ref`）；PH:142（P-11） | (1) S1 含代码，可以参考 FIX-2 / CL-FIX 的先例，加 `tool_or_runtime_install`、`worktree` 两个 exclusion。(2) 新的 envelope 级 `archive` 与 WR:66 的行级 `archive_ref`（evidence-hold 归档）语义不同，名字相近。(3) P-11 冻结了 CL，`Unreleased` 条目因此不会提到 archive 字段，CL 在第 6 项完成之前知情地不完整 | WR 新增小节中写明两者的区别；History 中把 CL 未提 archive 记为已知限制，直到第 6 项完成（tag / Release 本就在 exclusions 中） |

---

## 4. P-1..P-24 逐项意见

| P | 来源 | 意见 | 理由 |
|---|---|---|---|
| P-1 | PH:132 | 同意 | 逐行核对：RES-2..7 无 `pr_ref`，RES-8..22 四键齐全、`receipt` 齐全（第 2.3 节）。与 A-3 一致；RES-2..7 的后续处理见 R5Ra-12 |
| P-2 | PH:133 | 同意 | `res_ids` 有利于防止复用，也便于 `--registration` 交叉核对，成本约 150 B |
| P-3 | PH:134 | 同意 | evidence 记录小，只增不改，原行 JSON 不进 envelope，符合 A-2 (2) |
| P-4 | PH:135 | 同意 | 该 extension 只存在于 `Unreleased`（`v0.9.0` 中没有），没有已发布的消费者；只加可选字段，不升版本可以接受。CL 的已知限制见 R5Ra-14 |
| P-5 | PH:136 | 同意 | 方向正确，可以防止名额复用；实现细节见 R5Ra-10 |
| P-6 | PH:137 | 同意 | 快照绑定对已释放行没有效力（KW:1614）；从严解释会导致 S1 无法完成 |
| P-7 | PH:138 | 同意 | 峰值约 56.2 KB，低于 61440；RES-23 在删除前是 `live`，不能进入第 1 批 |
| P-8 | PH:139 | 同意 | 但确认中的 sha 与 cW 的关系须写清楚（R5Ra-05） |
| P-9 | PH:140 | 同意 | 60 分钟上限合理；“已完成”的判定口径须改（R5Ra-04） |
| P-10 | PH:141 | 同意 | allowlist 只能做到路径级，append-only 的工具落点另见 R5Ra-07 |
| P-11 | PH:142 | 同意 | 附 R5Ra-14 (3) 的已知限制记录 |
| P-12 | PH:143 | 同意 | 与 PLAN:97 及方案 Q-2 / Q-8 一致 |
| P-13 | PH:144 | 同意（附条件） | 强度与可执行性分析见第 2.4 节；须补上被接受的精确输出形态、失效条件与“不构成先例”（R5Ra-03） |
| P-14 | PH:145 | 同意 | 记 sha256、关键值与 box 路径，符合 HD2-7“可复核的位置” |
| P-15 | PH:146 | **异议** | 后备名额同时承担 S1 重做、REC-1 与 T2 回落三种用途；而 REC-1 处在生效之前，任何偏离都会形成僵局，又没有停止规则（R5Ra-02）。须先明确生效时点或停止规则 |
| P-16 | DA:94 | 同意 | AUTH-R5 到 2027-03-31，BDA-R5 到 2026-12-31，二者先后关系已由 P-23 覆盖 |
| P-17 | DA:95 | 同意 | [ARD] 原文路径在 c1 落库，KPC:300–322 可以核对文件 binding |
| P-18 | DA:96 | 同意 | `consumed` 加 `replaced_by` 与 [R2AR] 及 PLAN-2 → R2 的先例一致；`authorization_history` 条目格式与现有两条相同 |
| P-19 | DA:97 | 同意 | 写操作的边界清楚、有界；Codex 判定口径见 R5Ra-04，exclusion 的补充建议见 R5Ra-14 |
| P-20 | DA:98 | 同意（仅就程序） | 由 Human 认定；本 lane 不自行认定独立性（见表头与 Non-claims 的披露） |
| P-21 | BD:66 | 同意 | 白名单按 `res_id` 精确匹配，只有 1 行，不计入类别成员，与 `r2-` 15 行类别无交互（第 2.5 节） |
| P-22 | BD:67 | 同意 | 等于 2 行限制；类别计数语义带来的后果见 R5Ra-08 |
| P-23 | BD:68 | 同意（附 R5Ra-08） | “删除最后一个覆盖行”只有在删除事件的分支不属 `r5-` 前缀时才可能发生 |
| P-24 | BD:69 | 同意 | 第二个 binding 让 `phase_doc_digest_changed` 可以人工核验；行快照 binding 的 identity 不含 `/`，被 KPC:318–320 跳过，与 R2 相同 |

---

## 5. Non-claims

- 审阅者为 `KOS Architecture Reviewer`（agent id `fcb4dac4-3537-48b6-9d1b-1659f0fe9f9e`），独立于执行线（iOS开发大师 / Executor），受 DoubleShy0N 指派为 Architecture reviewer。如实披露：与执行线共享同一台主机（box）与同一 gh 账号 `shchnk1103`。本报告不自行认定独立性，是否满足 required-independent 由 Human 最终判定。
- 未参阅、未引用、也未依赖 Quality lane 的 R-a 输出。
- 本报告不接受、不修改、不取代任何 Decision，不签发或消费任何 AUTH，不授权开分支、推送、PR、`@codex review` 评论、删除或 merge，也不解除任何禁令。
- Human 的聊天原话（19:51、19:57、15:40 等）本 lane 无法读取，只核对了它们在已落库记录与 human-seen 原文中的一致性。字节估算以 `717d06e` 上的现排版为准，最终以 `--size` 实测为准。
- 未在 GitHub 上写任何内容；`/workspace/kw001` 下没有任何文件被修改。

---

## 6. 授权状态

- **已授权：** 本报告范围内的只读审阅（DoubleShy0N 2026-10-08 20:08 +08:00 指派；只用 `gh api` GET、tarball 副本与本地运行）。
- **待授权：**
  - Human 对本轮 R-a findings（R5Ra-01..14）的 M-03 处置；
  - Rev 2 的修订（重点是 R5Ra-01、R5Ra-02，以及 P-15 的改写）；
  - 之后按 HD2-7 引用 sha256 逐字确认批准文本，确认后才可以开 R5-S1。其中的 AUTH-R5 与 BDA-R5 签发、RES-23 按替代判据删除、`@codex review` 评论与各次 merge，都只能在该确认之后进行。
- **Blocker：** 无。
