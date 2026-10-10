# KOS-WORKSPACE-001 R5 Rev 3→4 差异核对（Architecture lane，只读）

审阅者为 `KOS Architecture Reviewer`（agent id `fcb4dac4-3537-48b6-9d1b-1659f0fe9f9e`），独立于执行线（iOS开发大师 / Executor），受 DoubleShy0N 指派为 Architecture reviewer。如实披露：与执行线共享同一台主机（box）与同一 gh 账号 `shchnk1103`。本报告不自行认定独立性，是否满足 required-independent 由 Human 最终判定。

Human 已在 [RAD] G-13（2026-10-08 20:29 +08:00）记录两条审阅线独立的认定及共享主机与账号的限制；本报告不改变该认定。

- **审阅时间：** 2026-10-08 22:02–22:06 +08:00（box 本地时间）。
- **范围：** 只核对 Rev 3→4 的差异与 [RAD3] J-1..J-11 各项，按请求第 1–6 项；未重做 Rev 3 及以前的全文审阅。
- **Quality lane：** 未查阅 Quality lane 的任何输出（含 QR3 正文）。[RAD3] 第 0 节对 QR3 的摘要只作为 J 项文字的一部分读到。
- **只读声明：** 未 commit / push / PR / 评论；`gh api` 只用 GET（1 次，列远端分支）；未修改 `/workspace/kw001` 下任何文件；本轮未运行 Python；scratch 在 `/workspace/kos-ws-001-review/r5rev4/`。

**结论：Pass with conditions。** 无 Blocker / Major。J-1..J-11 全部按处置落实；R5Rb3-01..05 全部关闭；R5Ra-01、R5Rb2-01 余项随 J-2 关闭。AUTH-R5 / BDA-R5 scope、`#M-S1` / `#M-REC` 条款文字与 Rev 3 逐字节相同；sha 链正确无环；不变量未放宽。新增 Minor 1 项（R5Rb4-345，PH:27 的 AR3 sha 缩写尾部写错）、Note 2 项（346、347）。条件见第 8 节。

**缩写：** PH4 / BD4 / CM4 / DA4 = Rev 4 的 phase doc / BDA-R5 / change map / 批准文本；PH3 / BD3 / CM3 / DA3 = Rev 3 相应文件；[RAD3] = `2026-10-08-2150-R5-Rev3-diffcheck-disposition.md`；KW / KLC / KPC / KC 行号以 `717d06e` 为准（box 只读副本 `/workspace/kos-ws-001-review/r5ra/t-717d06e/`）。文件行号为 Rev 4 行号，另注明者除外。

## 0. 输入与基线核验

| 文件 | 字节 | 行 | sha256 | git blob | 与请求 |
|---|---|---|---|---|---|
| [RAD3] `2026-10-08-2150-R5-Rev3-diffcheck-disposition.md` | 14576 | 96 | `7c461eea0105077269db7190b72fa17613a91dfbcc0d533be89bb37ebdc3ea12` | `de700e75…ee6c` | 一致 |
| PH4 `2026-10-08-2200-R5-phase-doc-draft-rev4.md` | 48877 | 312 | `42d280d3ca0f422b978b445c27e124fda4b3dc4e4d46324336599ffc6aad3804` | `5bfff63095a33546ed0fe7bbf02e5b3c77972ba9` | 一致 |
| BD4 `2026-10-08-2200-R5-branch-delete-auth-draft-rev4.md` | 9355 | 83 | `f3fa336e417c258272f7c1b4c8f61362608e0b361989d3d6c1ea98bfbccae274` | `4e48488a41aed9131bdb829d62279743271c0fa1` | 一致 |
| CM4 `2026-10-08-2200-R5-rev4-change-map.md` | 6346 | 57 | `ac7e6a8e50ce184ca5b3fc5db7c347a0fdb1e0249479861435b27b3b1b069e8a` | `2e4bf1a39bbed6600d171c2e9fc40b7c2dbf33bf` | 一致 |
| DA4 `2026-10-08-2200-R5-decision-auth-draft-rev4.md` | 19139 | 125 | `5a68299a26c86736517b1e4a4c59c09acaaef113e3d9c7836ee9134389ae9830` | `a0217519…8d28` | 一致 |
| PH3 | 43166 | 305 | `220a06b84264bd946a31872708ab7036f943335370ca1d78e252257de7656dbb` | `4d18af9c…1a64` | 未变 |
| BD3 | 9355 | 83 | `62430ba96db00a9ae0564444ca11d09ea156838582ecc3f5774075885f22d185` | `b9d69ff9…fe54` | 未变 |
| CM3 | 7768 | 55 | `0e8093d7c90e93cfafbf704c19ccbe3fe6c8166ba390de45eb0085cfad3a5870` | `a71dc406…863be` | 未变 |
| DA3 | 18217 | 123 | `621fea25cba1ffa8e12d51999e9ca48920fc5246f695f528238b3342b06d7ab5` | `9df9f6f4…e770` | 未变 |

- 文件 mtime（+08:00）：[RAD3] 21:51:05；PH4 21:57:41；BD4 21:58:38；CM4 22:00:41；DA4 22:01:03。生成顺序与 sha 链方向一致。
- [RAD3] 第 1 节 J-1..J-11 与请求转述的 21:54 确认原话（“全部按默认（J-1..J-11）”）一致。聊天原话本身无法由本 lane 独立核验，按转述文字核对。
- 远端分支（`gh api repos/shchnk1103/kos-agent-kit/git/matching-refs/heads`，GET）：`main` = `717d06eb40416abd714e2a26f68cf6f0834718c8`（未变）；`kos-workspace-001/r2-s10-closeout` = `117f9f487934cfecf98c9cab1bfedd4c0b2f37d9`（RES-23，仍在）。共 2 个，没有新分支。
- 本 lane 的 Rev 3 报告 `R5-Ra-rev3-architecture.md` 复算为 `400c218d7c3063402d759bb28bb88009aaa19b245a1b50763b0e20017a37ed7e`，与 [RAD3]:11 一致。

## 1. J-1..J-11 落实（请求第 1 项）

| J | [RAD3] 要求 | Rev 4 证据 | 结果 |
|---|---|---|---|
| J-1 | §7.4 第 12 项只查围栏行，给两个目录 | PH4:277 写为 `rg -n '^[[:space:]]*```[[:space:]]*kos-record' docs/evidence/KOS-WORKSPACE-001-R2-S10-postmerge/ docs/evidence/KOS-WORKSPACE-001-R5/`，保留“没有 `.md`”；PH4:58 的“不得出现 `kos-record` 围栏”未改。KW:1766 `KOS_RECORD_OPEN = "```kos-record"`，模式比它宽。box `s10-work/` 中第 3.7 节相关文件（`post/`、`c3/assignment-diff-c3.txt`、`get/` 两个文件、3 个 `tests-c3post-*.log` 等）实测：该模式命中 0 个文件；3 个 `tests-c3post-*.log` 中纯字符串 `kos-record` 各 3 次，证实旧写法会误报 | 落实 |
| J-2 | 按工具分写 KPC / KC / KLC 的允许改动，删去“只在 :170”，§7.4 第 2 项同步，补 Profile 加载出处 | PH4:104“Profile 由 KPC:166、KLC:131 加载”；PH4:106 加入 KPC:173 与 KLC:511、:638 及 `ledger_rows_at` 的 5 个调用；PH4:107–110 按工具分写，“只在 :170”已删；PH4:74 c3 行加入新增行的限定；PH4:267 §7.4 第 2 项改为 KC / KPC / KLC；PH4:305 P-25。代码核对：KPC:170 `load_records_checked`、:173 `self.files = record_files(...)` 同在 `Context.__init__`；KC `Cleanup.__init__` 在 :479，`execute()` 在 :1021，首个 git 动作在 :1024（`cmd_toplevel`），其后 :1033–1039 fetch / rev-parse；KLC:615 硬编码 `kw.DEFAULT_LIMITS["max_document_bytes"]`，`envelope_from_text` 的调用在 :511（`mode_digest`，:502）与 :638（`ledger_rows_at`，:631），`ledger_rows_at` 的调用在 :688（`mode_registration`，:670）、:729、:730、:753、:760（`branch_rewrites`，:747）。行号全部吻合 | 落实（列举余量见 R5Rb4-346，Note） |
| J-3 | V-ARC-10 (a) 加强 + 新增 (e) 行为测试 | PH4:132：(a) 扩到第 3.4 节 (6) 所列函数的每次调用，函数内部以 `limits=limits`（或 `self.limits` / `ctx.limits`）转传，禁止 `limits=None` 字面值；(e) Profile 4096，KC 3 + KPC 4 + KLC 3 = 10 条入口，各附变异证明，期望列“10 条入口各按 4096 拒绝” | 落实 |
| J-4 | H 上复测（cW 前）、M-S1 前置条件、V-ARC-14、不一致即停 | PH4:77 cW 行；PH4:136 V-ARC-14（谓词 1、2、3、5、6 `pass`，谓词 4 `unknown`，diagnostics 恰为 4 条，exit 2）；PH4:179“c1 与 H 各一次”；PH4:185 M-S1 引号外的前置条件；PH4:202 第 4.2 节（H 上工具、S1 R 之前、不一致即停、T2 不起算）；PH4:230 第 6 节；PH4:302 P-13。BD4:60 未改（字节比对见第 3 节） | 落实 |
| J-5 | 只新增前缀逐提交 `--name-status`，PH:180 改 `--name-status H..cW` | PH4:58（逐提交 `git diff --name-status <c>^ <c>`，区间 diff 只作辅助）；PH4:64 条件 (2)；PH4:185 `git diff --name-status H..cW` 并逐提交核对；PH4:266 §7.4 第 1 项 | 落实 |
| J-6 | 占位检查受检范围 = 4 个记录文件 + Assignment envelope，白名单加 `<path>` | PH4:275 列出 4 个路径（与 PH4:72 c1 行文件列一致），另查 Assignment envelope，phase doc / human-seen / review 原字节不受检，白名单末尾加 `<path>` | 落实 |
| J-7 | c1 RES-24 不写 `pr_ref`；c2 写整数 `number`；c1 `--closeout` 收紧 | PH4:72（不写 `pr_ref` 键，`{"number": null}` 报 KOS3403 并 exit 2）；PH4:73 c2 行；PH4:227（KOS3101 ×3 实体加 3 条 KOS3418，没有 KOS3102）。KW:69 `"KOS3403": ("extension_schema_invalid", EXIT_UNKNOWN)`，与“exit 2”相符 | 落实 |
| J-8 | PH / DA 不改字，CM 第 4 节补记 | CM4:53 补记；PH4 的 M-S1 引号文字（“parent 为 H、H..cW 只改 W5 与 R5 evidence 新文件……”）与 PH3 逐字节相同（第 3 节）；DA `#M-S1` 条款逐字节相同 | 落实 |
| J-9 | PH:173 改为 AS:2942；DS“§6 追加 19”记更正 | PH4:178 “`tests-c3post-<v>.log` 即 AS:2942 所称的 `tests-c3-<v>.log`（J-9）”；PH4:72 “并记 J-9 的 AS:2942 更正”。AS:2942 确含 `tests-c3-<v>`（AS 全文 `tests-c3-` 共 3 处） | 落实 |
| J-10 | 第 3.5 节表前与第 6 节开头加简写约定 | PH4:119（含 KLC:983–984、KPC:736–737）；PH4:223“同第 3.5 节”。代码：KLC:983 `assignment_id` 位置参数、:984 `--records-root`；KPC:736–737 同 | 落实 |
| J-11 | REC-1 最后一个提交的证据由此后第一次记录事件补记，不登记第 3 个 `r5-` 行 | PH4:64 记录分层条；PH4:79 REC-1 行 | 落实 |

## 2. R5Rb3 ID 状态（请求第 1 项后半）

| ID | 严重度 | J | 状态 | 证据 |
|---|---|---|---|---|
| R5Rb3-01（含 R5Ra-01、R5Rb2-01 余项） | Minor | J-2 | **关闭** | PH4:104–110、:74、:267、:305。Rev 3 的自相矛盾（KPC“只在 :170”与 :173；KC 取 Profile 的位置；KLC `envelope_from_text` 硬编码）均已消除。另有列举不全的余量，降为 Note R5Rb4-346，不阻止关闭 |
| R5Rb3-02 | Minor | J-3 | **关闭** | PH4:132 (a) 覆盖中间层转传并禁 `limits=None` 字面值；(e) 10 条入口行为测试 |
| R5Rb3-03 | Minor | J-4 | **关闭** | PH4:77、:136、:179、:185、:202、:230、:302 |
| R5Rb3-04 | Note | J-5 | **关闭** | PH4:58、:64、:185、:266 |
| R5Rb3-05 | Note | J-8 | **关闭** | CM4:53 |
| R5Ra-01 / R5Rb2-01 余项 | — | J-2 | **关闭** | 同 R5Rb3-01 |

本 lane 名下 open = 0（新增 R5Rb4-345..347 另计，见第 7 节）。

## 3. 差异块分类（请求第 2 项）

方法：`diff` Rev 3 与 Rev 4，逐块分类。结果：**PH 31 块、BD 4 块、DA 15 块**。CM4:11 写“PH 有 30 处 diff 块”，与实测 31 不符（见 R5Rb4-347）；BD、DA 的计数相符。CM 是整份新写，不作块级分类，只核对其内容（第 1、5 节）。

**PH（Rev 3 行号 → Rev 4 行号）：**

| # | 块 | 类别 |
|---|---|---|
| 1 | 1c1 | 版本号 |
| 2 | 3c3 | 版本 / 绑定（加 [RAD3]，指向 DA4） |
| 3 | 10c10 | 重填（Based on 加 21:54） |
| 4 | 24c24,25 | 重填（第 0 节加 [RAD3] 及其 sha） |
| 5 | 26c27 | 重填（AR3 / QR3 sha；“Rev 4 差异核对报告”）。**AR3 缩写写错，见 R5Rb4-345** |
| 6 | 57c58 | J-5 |
| 7 | 63c64 | J-11、J-5 |
| 8 | 71,73c72,74 | c1 行：J-7、J-9 与落库清单重填（[RAD3]、Rev 1–4 共 12 份、三份 change map、AR3 / QR3、Rev 4 报告、Rev 3 的 10 个 ID）；c2 行：J-7；c3 行：J-2 |
| 9 | 76c77 | J-4 |
| 10 | 78c79 | J-11 |
| 11 | 103c104 | J-2（Info-5 出处更正） |
| 12 | 105,106c106,110 | J-2 |
| 13 | 115c119 | J-10 |
| 14 | 128c132 | J-3 |
| 15 | 131a136 | J-4（V-ARC-14） |
| 16 | 173,174c178,179 | J-9；J-4（“c1 与 H 各一次”） |
| 17 | 180c185 | J-5、J-4 |
| 18 | 197c202 | J-4 |
| 19 | 214c219 | 重填（[RAD3] → Rev 4 change map 指针；“三份”） |
| 20 | 217a223 | J-10 |
| 21 | 221c227 | J-7 |
| 22 | 224c230 | J-4 |
| 23 | 235,236c241,242 | 重填（E1 改指 Rev 4；E2 加 [RAD3] 21:54，“前三轮 open = 0”） |
| 24 | 260,261c266,267 | J-5（第 1 项）、J-2（第 2 项） |
| 25 | 269c275 | J-6 |
| 26 | 271c277 | J-1 |
| 27 | 280c286 | 版本 / 绑定（第 8 节 Rev 4） |
| 28 | 282c288 | 版本（第 9 节标题“Rev 2–4”） |
| 29 | 296c302 | J-4（P-13） |
| 30 | 299c305 | J-2（P-25） |
| 31 | 305a312 | Revision log |

31 块全部归入 J 项或版本 / 绑定 / 重填，**没有 J 项之外的内容改动**。Rev 3 的 :27–:56（第 1–2 节、第 3.1 节 `r5-` 预算与 Codex 条）以及 :182–:196（第 4.1 节 M-REC、第 4.2 节谓词与形态）、第 3.3 节、第 3.6 节、第 3.8 节等没有任何块。

**BD（4 块）：** 1c1 标题版本；3c3 性质行版本与 DA 文件名；7c7 第 1 节 PH4 的字节数、sha256、blob；53c53 占位说明改指 Rev 4。全部为重填。

**DA（15 块）：** 1c1 标题；3c3 性质行；5c5 确认句三个 sha 与版本；7c7 sha 绑定段；12c12,13 处置确认段加记 21:54 原话（[RAD3] 第 3 节第 2 步；原 20:59 条“本 Rev 3”改为“Rev 3”）；14c15 Rev 3 四份原文 sha 与“与 Rev 4 一起落库”；20,22c21,23 第 1 节三行；25c26,27 加 [RAD3] 一行；29c31 第 2 节第 1 项；37c39 第 4 项“BDA-R5 Rev 4”；39c41 第 6 项 revision 4；53c55 PD title；60c62 `decision_source`；62c64 outcome；75c77 AUTH title。全部为版本 / 绑定 / 确认记录重填，与 [RAD3] 第 3 节第 2 步一致。DA4:15 所列 Rev 3 四个 sha 缩写与实际文件一致。

## 4. 逐字节相同的段落（请求第 3 项）

方法：用 `rg -N <锚点正则> <文件> | sha256sum` 或 `sed -n '/起/,/止/p' | sha256sum` 分别从 Rev 3、Rev 4 抽取同一段落，比较 sha256（下表列前 16 位）。命令留在 `r5rev4/sections-method.sh`。

| 段落 | 锚点 | Rev 3 | Rev 4 | 结果 |
|---|---|---|---|---|
| AUTH-R5 `scope`（DA4:91） | `^    "scope": "KOS-WORKSPACE-001 phase R5 sub-step` | `bffa7ed14983d879` | `bffa7ed14983d879` | 相同 |
| AUTH-R5 `exclusions`（DA4:92） | `^    "exclusions": \["core_change` | `4887ceb5e0e01d85` | `4887ceb5e0e01d85` | 相同 |
| PD-R5 `scope` | `^    "scope": "KOS-WORKSPACE-001 phase R5: approval` | `2ebc28bdaad92e1d` | `2ebc28bdaad92e1d` | 相同 |
| DA `#M-S1` 条款（DA4:34） | ``^   - `#M-S1` `` | `0aa51cfc0ad745d8` | `0aa51cfc0ad745d8` | 相同 |
| DA `#M-REC` 条款（DA4:35） | ``^   - `#M-REC` `` | `4e5c470bf60701b5` | `4e5c470bf60701b5` | 相同 |
| DA 第 2 节第 3 项其余 3 条 | `^   - (每次 merge 前\|T5 破限\|行的 `pr_ref)` | `0ee8fdda04938a1f` | `0ee8fdda04938a1f` | 相同 |
| BDA-R5 `scope`（BD4:31） | `^    "scope": "delete_task_remote_branch` | `bb0f24cef5ee9ba9` | `bb0f24cef5ee9ba9` | 相同 |
| BDA-R5 `exclusions`（BD4:32） | `^    "exclusions"` | `040cf0990d2db3e2` | `040cf0990d2db3e2` | 相同 |
| BDA-R5 `extensions`（含 BD4:44 `res_id_whitelist`） | `/"extensions": {/,/^}/` | `8217bd37dfb0cf2d` | `8217bd37dfb0cf2d` | 相同 |
| BDA-R5 整个 envelope 围栏 | `/^```json$/,/^```$/` | `7dbb588bbfad4354` | `7dbb588bbfad4354` | 相同 |
| BD 第 3 节 / 第 4 节起至文末 | `/^## 3\./,/^## 4\./`；`/^## 4\./,$` | `e214f28d…` / `33a9e364…` | `e214f28d…` / `33a9e364…` | 相同 |
| PH 第 4.1 节 M-S1 授权引号 | `授权“parent 为 H[^”]*”`（各 1 处） | `944f4a61b28ff457` | `944f4a61b28ff457` | 相同 |
| PH 第 4.1 节 M-REC 条 | `^- \*\*M-REC` | `2f48fc18318effa6` | `2f48fc18318effa6` | 相同 |
| PH 第 3.6 节 allowlist JSON | `/^```json$/,/^```$/` | `a9e16c6c626b6069` | `a9e16c6c626b6069` | 相同 |

DA 第 4 节至文末整体哈希不同（`7be76c06…` → `1871fd55…`）；按 diff，该区间唯一的块是 75c77 AUTH title 的“Rev 3”→“Rev 4”，属版本重填，scope / exclusions / 第 5、6 节正文未动。

## 5. sha 链（请求第 4 项）

| 文件 | 内嵌的 sha（实测是否一致） | 是否含下游文件的 sha |
|---|---|---|
| PH4 | 只有上游：[RAD3] `7c461eea…` 全长（PH4:25，一致）及更早输入 | 否：不含 `f3fa336e`、`ac7e6a8e`、`5a68299a` |
| BD4 | PH4 `42d280d3…3804` 全长、blob `5bfff630…72ba9`、48877 B（BD4:7，一致） | 否 |
| CM4 | PH4 全长 sha + blob、BD4 全长 sha + blob（CM4:7–8，一致）；[RAD3] 全长（一致）；CM4:9 明写不含 DA4 的 sha | 否 |
| DA4 | 确认句（DA4:5）与第 1 节表（DA4:21–23）：PH4、BD4、CM4 的全长 sha、字节数与 blob，全部一致；[RAD3] 14576 B、`7c461eea…` 全长（DA4:26，一致）；自身 sha 为占位 | — |

`rg` 全文核对：`5a68299a`（DA4 自身）在 4 份 Rev 4 文件中均不出现；`ac7e6a8e`（CM4）只出现在 DA4；`f3fa336e`（BD4）只出现在 CM4、DA4；`42d280d3`（PH4）出现在 BD4、CM4、DA4。链为 **PH4 → BD4 → CM4 → DA4**，无环，可定稿。

**Human 确认的 sha：** 只确认批准文本 DA4 的 sha256 `5a68299a26c86736517b1e4a4c59c09acaaef113e3d9c7836ee9134389ae9830`（`2026-10-08-2200-R5-decision-auth-draft-rev4.md`，19139 B），按 DA4:5 的格式逐字确认；PH4、BD4、CM4 经 DA4 内嵌的全长 sha 一并绑定。若按 R5Rb4-345 出 Rev 5，则以上全部 sha 作废，须重算整条链。

## 6. CM4 第 4 节 5 项（请求第 5 项）

| 项 | 判定 | 是否扩大范围 | 依据 |
|---|---|---|---|
| (a) `decision_source` 加 [RAD3] 与 21:54 | 在处置语义之内 | 否 | [RAD3] 第 3 节第 2 步要求批准文本“逐字加记本文件的确认（分钟精度）”。DA4:62 只追加 [RAD3] 路径、全长 sha 与“confirmed 2026-10-08 21:54 +08:00（聊天时间戳，分钟精度）”，列举连接词由“and”改为逗号是追加第三项的必然结果；其余字面不变。说明：CM4 把这一项写在第 2 节（DA 重填）而非第 4 节，第 4 节实际列的是 J-8、J-4 与 M-S1、J-2 KC、BD 性质行、计数五条；本节按请求所列 (a)–(e) 判定 |
| (b) BD 性质行未加 [RAD3] | 在处置语义之内 | 否 | [RAD3] 第 3 节第 2 步：BDA-R5“只重填 phase doc 的 sha256、blob、字节数与版本号”。BD4:3 仍写“按 [RAD] 与 [RAD2] 修订”，与事实相符（BD 内容未按 [RAD3] 修订）；BD4:3 只改版本与 DA 文件名，第 4 节标题未改 |
| (c) J-4 前置条件写在 PH 第 4.1 节、不进 `#M-S1` | 在处置语义之内 | 否（收紧） | [RAD3] J-4 本身写明落点为“第 3.2 节 cW 行、第 4.1 节 M-S1”，并要求 DA 第 2 节不改。DA `#M-S1` 条款以“（G-4；phase doc 第 4.1 节）”引用 PH 第 4.1 节，DA 第 2 节第 3 项第 3 条要求“满足 phase doc 第 3.1 节全部条件”；PH4 由 DA4 按 sha 绑定。前置条件约束的是 lane，写在 Human 授权引号之外是正确位置；引号文字未变（第 4 节） |
| (d) KC `kw_record_path` 取 `limits=None` | 在处置语义之内 | 否 | KC:1119 `def kw_record_path(project_root, roots, record_id)` 为模块级函数，无 `self`，只能经参数接收；[RAD3] J-2 写“所列 4 个函数从 `self.limits` 取值或经参数接收”，与之相符。其唯一调用在 KC:1049，位于 `execute()` 内（`found = kw_record_path(Path(o.project_root), o.records_roots, o.assignment_id)`），须改为传 `limits=self.limits`。V-ARC-10 (a) 已要求所列函数的每次调用都带 `limits=`，但 PH4:106–109 的调用清单没有点名 KC:1049（见 R5Rb4-346） |
| (e) 隐含重填 | 在处置语义之内，**有 1 处写错** | 否 | CM4 第 2 节所列各项与第 3 节分类一致，都由 [RAD3] 第 3 节第 2、4 步推出（c1 落库清单加 [RAD3]、Rev 4 文本、三份 change map、AR3 / QR3、Rev 4 报告、Rev 3 轮 10 个 ID；E1 / E2；DA4:15 Rev 3 原文清单）。但 PH4:27 AR3 的 sha 缩写写作 `400c218d…7e37`，实际为 `400c218d…a37ed7e`（尾 4 位 `ed7e`），见 R5Rb4-345。QR3 的 `a5e68c91…1410` 与 [RAD3]:11 一致 |

另核 CM4 第 4 节其余 2 条：J-8 补记（CM4:53）与 [RAD3] J-8 相符；计数（CM4:57，基数 345，open 12 个）与 [RAD3] 第 2 节相符。

## 7. 不变量（请求第 6 项）

- **两行限制：** PH 第 3.1 节 `r5-` 预算条在 Rev 3 :27–:56 区间，diff 无块；J-11（PH4:64、:79）明写“补记不得登记第 3 个 `r5-` 行”。未放宽。
- **61440 停止线：** PH4:38 所在第 2 节无 diff 块；V-ARC-10 (e) 只引入测试用 Profile 4096，不改阈值。未放宽。
- **两项禁令：** PH4:34 无块；DA4 PD scope、AUTH-R5 scope / exclusions 逐字节相同；outcome 只改版本号，仍写 “does not lift either ban”。J-2 在 KC `execute()` 开头新增的 `fatal` 检查只增加一个停止点：`717d06e` 的 `Cleanup.__init__`（KC:479–497）不加入诊断，故 Profile 可读时该检查不触发，不改变现有行为。未放宽。
- **`res_id_whitelist` `["RES-23"]`：** BD4:44，`extensions` 与整个 envelope 逐字节相同。未放宽。
- **Codex 范围（G-5）：** PH 第 3.1 节 Codex 条无块；DA 第 2 节第 8 项不在 diff 中。未放宽。
- **AUTH-R5 文件与函数范围：** 文件范围（DA4:91 scope）逐字节相同。函数层面，J-2 比 Rev 3 宽（KPC `self.limits` 一行、KC 一处取值与一处 `fatal` 检查、KLC `ledger_rows_at` / `envelope_from_text` 的上限），这是 [RAD3] J-2 已明示、Human 21:54 已确认的范围；另一方面 PH4:267 §7.4 第 2 项把 KLC 也纳入“只限所列”的核对，属收紧。没有超出 [RAD3] 的放宽。

## 8. 新增 findings（编号基数 345）

- **R5Rb4-345（Minor）PH4:27 的 AR3 sha 缩写尾部写错。**
  - 证据：PH4:27 写作 `R5-Ra-rev3-architecture.md`（26079 B，`400c218d…7e37`）；实际全长为 `400c218d7c3063402d759bb28bb88009aaa19b245a1b50763b0e20017a37ed7e`（[RAD3]:11 同），尾 4 位是 `ed7e`。PH4 将在 c1 原字节落库并成为 `docs/design/kos-workspace-001-phase-R5.md`（DA4:31 要求逐字节相同），这个错误的指针会随之冻结。字节数正确，前缀正确，c1 DS“§6 追加 19”会引用全长 sha，不影响执行与授权范围。
  - 建议（二选一，由 Human 决定）：(i) 出 Rev 5 只改 PH4:27 这一处，按 PH → BD → CM → DA 重算整条链，两条 lane 只核这一处差异；或 (ii) 不改 Rev 4，由 Human 在确认 DA4 前以处置文字认可，c1 时 DS“§6 追加 19”记录更正（同 J-9 先例），PH 保持原字节。
- **R5Rb4-346（Note）J-2 改写后，新加 `limits=None` 的函数有 3 个调用点未在 PH 第 3.4 节 (6) 点名。**
  - 证据：Rev 3 的写法“加 `limits=None` 并在其调用处传入”在 PH4:107 改写后不再出现。PH4:106 的调用清单列了 KPC:173 与 KLC:511、:638、:688、:729、:730、:753、:760，但没有列：KC:1049（`execute()` 内调 `kw_record_path`；PH4:109 对 `execute()` 只允许新增 `fatal` 检查）、KPC:702（`mode_assignment_diff` 内调 `auth_lifecycle_change`）、KLC:139（`Context.__init__` 内调 `find_record_file`）。V-ARC-10 (a)（PH4:132）要求所列函数的每次调用都带 `limits=`，因此全文合起来要求修改这 3 处；但 PH4:267 §7.4 第 2 项“只限所列函数、调用与新增行”按字面可能被读成不含它们，两处文字之间留有解读空间。不影响 AUTH-R5 scope，不放宽任何不变量。
  - 建议：若出 Rev 5，在 PH 第 3.4 节 (6) 补一句“所列函数的全部调用处（含 KC:1049、KPC:702、KLC:139）传入同一上限对象”；不出 Rev 5 时，c3 的 §7.4 第 2 项核对按 V-ARC-10 (a) 的口径执行，并在 History 写明。
- **R5Rb4-347（Note）CM4:11 的 PH diff 块数写为 30，实测 31。**
  - 证据：`diff PH3 PH4` 产生 31 个块（第 3 节逐块列出）；BD 4 块、DA 15 块与 CM4:11 相符。31 块都能在 CM4 第 1–2 节找到落点，只是计数不符。
  - 建议：随 Rev 5（若有）更正；否则在本报告记录即可，无需单独处理。

## 9. 总体结论

**Pass with conditions。**

- J-1..J-11 全部落实；R5Rb3-01..05 关闭；R5Ra-01、R5Rb2-01 余项关闭。
- Rev 4 除 J 项与版本 / 绑定 / 重填外没有其他内容改动（PH 31、BD 4、DA 15 块已逐块分类）。
- AUTH-R5、BDA-R5 scope 与 `#M-S1` / `#M-REC` 条款文字与 Rev 3 逐字节相同。
- sha 链 PH4 → BD4 → CM4 → DA4 正确无环；Human 只确认 DA4 的 `5a68299a26c86736517b1e4a4c59c09acaaef113e3d9c7836ee9134389ae9830`。
- 不变量未放宽。
- **条件：** Human 在按 HD2-7 确认 DA4 之前，对 R5Rb4-345 作出处置（Rev 5 只改 PH4:27，或认可在 c1 DS 中记录更正）。R5Rb4-346、347 为 Note，不构成确认前的条件。

## 10. Non-claims

审阅者为 `KOS Architecture Reviewer`（agent id `fcb4dac4-3537-48b6-9d1b-1659f0fe9f9e`），独立于执行线（iOS开发大师 / Executor），受 DoubleShy0N 指派为 Architecture reviewer。如实披露：与执行线共享同一台主机（box）与同一 gh 账号 `shchnk1103`。本报告不自行认定独立性，是否满足 required-independent 由 Human 最终判定。

- 只核对请求所列 6 项与 [RAD3] 各项；未重审 Rev 3 及以前未改动的内容，未重新论证 [ARD]、[APR]、[RAD]、[RAD2] 的结论。
- 未查阅 Quality lane 的任何输出；J-7 中 QR3 的实测值（KOS3403、c1 `--closeout` 无 KOS3102）只核对了 KW 中诊断码与退出码的定义，没有独立重跑。
- 21:54 的 Human 确认原话依请求转述核对，未独立核验聊天记录。
- 本报告不签发、不消费任何 AUTH，不构成 Human 对 DA4 的确认，也不授权开分支、推送、PR、`@codex review` 评论、删除或 merge。

已授权：无。本报告不授权任何动作；`main` 仍为 `717d06eb40416abd714e2a26f68cf6f0834718c8`，RES-23 分支仍在。
待授权：Human 对 R5Rb4-345 的处置；之后 Human 按 HD2-7 引用 DA4（或 Rev 5 批准文本）的 sha256 逐字确认，方可进入 R5-S1 Entry（E1–E6）。
Blocker：无。
