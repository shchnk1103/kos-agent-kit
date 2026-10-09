# KOS-WORKSPACE-001 R5 Rev 4→5 差异核对（Architecture lane，只读）

审阅者为 `KOS Architecture Reviewer`（agent id `fcb4dac4-3537-48b6-9d1b-1659f0fe9f9e`），独立于执行线（iOS开发大师 / Executor），受 DoubleShy0N 指派为 Architecture reviewer。如实披露：与执行线共享同一台主机（box）与同一 gh 账号 `shchnk1103`。本报告不自行认定独立性，是否满足 required-independent 由 Human 最终判定。

Human 已在 [RAD] G-13（2026-10-08 20:29 +08:00）记录两条审阅线独立的认定及共享主机与账号的限制；[RAD4] 第 0 节沿用该认定，本报告不改变它。

- **审阅时间：** 2026-10-08 22:32–22:36 +08:00（box 本地时间）。
- **范围：** 只核对 Rev 4→5 的差异与 [RAD4] K-1..K-7，按请求第 1–6 项。
- **Quality lane：** 未查阅 Quality lane 的任何输出。唯一例外是请求允许的：对草案中内嵌的 Quality 报告 sha256（QR、QR2、QR3、QR4），只对文件复算 sha256，没有读取其内容。[RAD4] 第 0、1 节对 QR4 的转述，作为处置文字的一部分读到。
- **只读声明：** 未 commit / push / PR / 评论；`gh api` 只用 GET（1 次，列远端分支）；未修改 `/workspace/kw001` 下任何文件；本轮未运行 Python；scratch 在 `/workspace/kos-ws-001-review/r5rev5/`（`*.diff`、`abbr.txt`、`audit.txt`、`full.txt`、`idx.txt`、`sections-method.sh`、`report.md`）。

**结论：Pass。** 无 Blocker / Major / Minor。K-1..K-7 全部按处置落实；R5Rb4-345、346、347 全部关闭。Rev 5 除 K 项与版本 / 绑定重填外没有其他内容改动。scope、exclusions 与 `#M-S1` / `#M-REC` 文字和 Rev 4 逐字节相同。sha 链正确无环。Rev 5 四份文件中 50 处 `前缀…后缀` 形式的简写 sha 全部与实际文件一致。不变量未放宽。新增 Note 1 项（R5Rb5-349，不构成条件）。

**缩写：** PH5 / BD5 / CM5 / DA5 = Rev 5 的 phase doc / BDA-R5 / change map / 批准文本；PH4 / BD4 / CM4 / DA4 为 Rev 4 相应文件；[RAD4] = `2026-10-08-2220-R5-Rev4-diffcheck-disposition.md`。KW / KLC / KPC / KC 行号以 `717d06e` 为准（box 只读副本 `/workspace/kos-ws-001-review/r5ra/t-717d06e/`）。文件行号为 Rev 5 行号，另注明者除外。

## 0. 输入与基线核验

| 文件 | 字节 | 行 | sha256 | git blob | 与请求 |
|---|---|---|---|---|---|
| [RAD4] | 13719 | 84 | `b4640fbbf807878fe24691cf8d1ecfd4a8a74b160877562e3ac79fdb144aada7` | `37417d69…3839` | 一致 |
| PH5 `2026-10-08-2230-R5-phase-doc-draft-rev5.md` | 52488 | 314 | `3526e60b9d7196236ef9dd4c458368f4050d7f1f7aa8079193bb083b9a5b2862` | `6bf133934cbaaa59500043d3d4ab54c9bdab3b60` | 一致 |
| BD5 `2026-10-08-2230-R5-branch-delete-auth-draft-rev5.md` | 9355 | 83 | `48b3d36bc0c7e2ba55e1dbb11a9c936bc98fa9a6bec2c2a198ad5242ee57f3ac` | `f74447f3f8db5e0bc15ae3043d75f2b31a677446` | 一致 |
| CM5 `2026-10-08-2230-R5-rev5-change-map.md` | 7078 | 56 | `467ca7781521f04ab6d3672d82a750ee7d4962065df795fc1da3cbc621313100` | `22937e88806442896f7db70454715b4a71f926a2` | 一致 |
| DA5 `2026-10-08-2230-R5-decision-auth-draft-rev5.md` | 20060 | 127 | `6db9a5bb0e0b6e46e33b18cf91770f42d5abd97ea6d9b3d0705160f05ce3e863` | `65307d53…08d2` | 一致 |
| PH4 | 48877 | 312 | `42d280d3ca0f422b978b445c27e124fda4b3dc4e4d46324336599ffc6aad3804` | — | 未变 |
| BD4 | 9355 | 83 | `f3fa336e417c258272f7c1b4c8f61362608e0b361989d3d6c1ea98bfbccae274` | — | 未变 |
| CM4 | 6346 | 57 | `ac7e6a8e50ce184ca5b3fc5db7c347a0fdb1e0249479861435b27b3b1b069e8a` | — | 未变 |
| DA4 | 19139 | 125 | `5a68299a26c86736517b1e4a4c59c09acaaef113e3d9c7836ee9134389ae9830` | — | 未变 |

- mtime（+08:00）：[RAD4] 22:23:11；PH5 22:28:34；BD5 22:28:53；CM5 22:31:03；DA5 22:31:52。生成顺序与 sha 链方向一致。
- [RAD4] 第 1 节 K-1..K-7 与请求转述的 22:26 确认原话（“全部按默认（K-1..K-7）”）一致。聊天原话本身无法独立核验，按转述文字核对。
- 远端分支（`gh api repos/shchnk1103/kos-agent-kit/git/matching-refs/heads`，GET）：`main` = `717d06eb40416abd714e2a26f68cf6f0834718c8`（未变）；`kos-workspace-001/r2-s10-closeout` = `117f9f487934cfecf98c9cab1bfedd4c0b2f37d9`（RES-23，仍在）。共 2 个。
- 本 lane Rev 4 报告 `R5-Ra-rev4-architecture.md` 复算为 `9aafa362141e10adad640207f52f1907156da3bba1e8b0c475b59581488b0e2a`，25223 B，与 [RAD4]:11 一致。

## 1. K-1..K-7 落实与 R5Rb4 状态（请求第 1 项）

| K | [RAD4] 要求 | Rev 5 证据 | 结果 |
|---|---|---|---|
| K-1 | V-ARC-10 (e) 拆为 (e1) `max_envelope_bytes` 512 / 10 条入口 / envelope ≥ 1024 B、文档 ≤ 8192 B / 无 Profile 对照，(e2) `max_document_bytes` 4096 / 4 个读文件入口 / KOS2108；变异证明；预期列；(b) 与 §3.4 (6) 末句写全键名 | PH5:133 (e1)(e2) 与预期列逐项相符；(b) 写为“`max_envelope_bytes` 65536 / `max_json_depth` 24”；PH5:112 末句写全（另加 `max_document_bytes` 1048576，见第 5 节 (b)）。代码：`extract_kos_record`（KW:1833）只查 `max_envelope_bytes`（KW:1847–1849，KOS2113）；`extract_kos_record_file`（KW:1863–1876）查 `max_document_bytes`（KOS2108）后再调前者；`load_records_checked` 在 KW:2115 经后者读文件；KLC:615–617 自身大小检查返回 `["KOS2108"]`，与 PH5:133“KLC:615 为其自身大小检查的诊断”相符。512、4096 分别不低于 schema 下限 256、1024（`schemas/project-profile-v2.schema.json`:69–70） | 落实 |
| K-2 | V-ARC-10 (a) 改为两种形式之一与 (i)–(iii)；§3.4 (6) 补列 KC:1049、KPC:702、KLC:139；§7.4 第 2 项随之 | PH5:133 (a) 逐字含“接受两种形式之一”及 (i)(ii)(iii)；PH5:107 补列三处并写明各自的传值（`limits=self.limits`、`ctx.limits`、`self.limits()`）；PH5:268 §7.4 第 2 项加“按 V-ARC-10 (a) 的 (i)–(iii) 核对（K-2）”。代码：KC:1049 在 `execute()` 内调 `kw_record_path`；KPC:702 在 `mode_assignment_diff`（KPC:675）内调 `auth_lifecycle_change`；KLC:139 在 `Context.__init__` 内调 `find_record_file`，`load_profile` 在 KLC:131、`Context.limits()` 在 KLC:163–166，`self.limits()` 已在 KLC:135 使用，故 :139 可用 | 落实 |
| K-3 | V-ARC-14 冻结单文件 fixture、临时目录、不读工作树、`--as-of 2026-10-09T12:00:00+08:00`、H 实测不被替代 | PH5:137 逐项相符，命令列改为 `--branch-delete-check RES-23 --observations <json> --as-of 2026-10-09T12:00:00+08:00 --accept-proposed`，预期列未变。fixture 路径落在 c3 行（PH5:75）已有的 `tests/fixtures/kos_ledger_archive_*.json` 内。代码：KW:1465 只按 `as_of >= expires_at` 判过期；KLC:988–989 有 `--as-of`、`--observations`；`mode_branch_delete_check`（KLC:893）在给出 `--observations` 时用 `InjectedObserver`（KLC:906–912），不走 git / 网络 | 落实 |
| K-4 | PH:27 两处写全值；c1 DS 记勘误（Rev 2:24、Rev 3:26、Rev 4:27） | PH5:28 AR3 `400c218d7c3063402d759bb28bb88009aaa19b245a1b50763b0e20017a37ed7e`（= 复算 `R5-Ra-rev3-architecture.md`）、QR `7583ad6af53e39fb04954a744764608c331f708686e06f787da02ace60a2d5a4`（= 复算 `R5-Ra-quality.md`，只算 sha 未读内容）；PH5:73 DS“§6 追加 19”加“K-4 的报告 sha 简写勘误（PH Rev 2:24、Rev 3:26、Rev 4:27）” | 落实 |
| K-5 | CM5 hunk 数由 `diff -U3` 实测，第 4 节注明 CM4 的 30 应为 31；PH 不改字 | CM5:11、:13 给出 `-U3` 与 `-U0` 两种口径；CM5:50 注明 30 应为 31；PH5 无相关改动。实测见第 2 节 | 落实 |
| K-6 | §7.4 第 12 项改 `rg -uu -n`，`.md` 用 `find … -name '*.md'` 判空 | PH5:278 逐字相符 | 落实 |
| K-7 | §7.4 第 10 项写出 `rg -o -n` 与 Assignment envelope 的 `awk` 提取 | PH5:276 逐字相符；`awk` 的开启行 `^```kos-record$` 与 KW:1766 `KOS_RECORD_OPEN = "```kos-record"` 一致 | 落实 |

| ID | 严重度 | K | 状态 | 证据 |
|---|---|---|---|---|
| R5Rb4-345 | Minor | K-4 | **关闭** | PH5:28 写全值且与文件复算一致；PH5:73 DS 勘误 |
| R5Rb4-346 | Note | K-2 | **关闭** | PH5:107 补列 KC:1049、KPC:702、KLC:139；PH5:133 (a) 与 PH5:268 口径一致 |
| R5Rb4-347 | Note | K-5 | **关闭** | CM5:11、:50 |

## 2. 差异块分类（请求第 2 项）

计数（本 lane 实测）：

| 文件 | Rev 3→4 `-U3` | Rev 3→4 `-U0` | Rev 4→5 `-U3` | Rev 4→5 `-U0` |
|---|---|---|---|---|
| PH | 15 | 31 | 11 | 18 |
| BD | 2 | 4 | 2 | 4 |
| DA | 4 | 15 | 4 | 15 |

CM5:11 的 Rev 4→5 计数（`-U3` 11 / 2 / 4，`-U0` 18 / 4 / 15）与实测相同；CM5:13 列的 11 个 `-U3` hunk 的 Rev 5 行范围（h1 :1–13 … h11 :311–314）与 `diff -U3` 输出逐个相同。默认 `diff`（normal 格式）的改动块数与 `-U0` 相同；本 lane Rev 4 报告的“31 块”即此口径。

**PH（`-U0` 18 块，Rev 4 行 → Rev 5 行）：**

| # | 块 | 类别 |
|---|---|---|
| 1 | 1c1 | 版本号 |
| 2 | 3c3 | 版本 / 绑定（加 [RAD4]，指向 DA5） |
| 3 | 10c10 | 重填（Based on 加 22:26） |
| 4 | 25c25,26 | 重填（第 0 节加 [RAD4] 行，前一行句末改分号） |
| 5 | 27c28 | K-4（AR3、QR 写全值）+ 重填（AR4 / QR4 sha，“Rev 5 差异核对报告”） |
| 6 | 72c73 | 重填（c1 落库：[RAD4]、Rev 1–5 共 15 份、Rev 2–5 四份 change map、AR4 / QR4、Rev 5 报告、Rev 4 轮 7 个 ID）+ K-4（DS 勘误） |
| 7 | 106c107 | K-2 |
| 8 | 111c112 | K-1（含第 5 节 (b) 的补充） |
| 9 | 132c133 | K-1、K-2 |
| 10 | 136c137 | K-3 |
| 11 | 219c220 | 重填（[RAD4] → Rev 5 change map 指针，“四份”） |
| 12 | 241,242c242,243 | 重填（E1 改指 Rev 5；E2 加 [RAD4] 22:26，“前四轮 open = 0”） |
| 13 | 267c268 | K-2 |
| 14 | 275c276 | K-7 |
| 15 | 277c278 | K-6 |
| 16 | 286c287 | 版本 / 绑定（第 8 节 Rev 5） |
| 17 | 288c289 | 版本（第 9 节标题“Rev 2–5”） |
| 18 | 312a314 | Revision log |

18 块全部归入 K 项或版本 / 绑定 / 重填，**没有其他内容改动**。第 1–2 节、第 3.1 节、第 3.3 节、第 3.6 节、第 3.7 节、第 4 节、第 9 节 P-1..P-25 没有任何块（第 4 节的段落哈希见第 3 节）。

**BD（4 块）：** 1c1 标题版本；3c3 性质行版本与 DA5 文件名；7c7 第 1 节 PH5 的字节数、sha256、blob；53c53 占位说明改指 Rev 5。全部为重填。

**DA（15 块）：** 1c1 标题；3c3 性质行（“Rev 4→5”）；5c5 确认句三个 sha 与版本；7c7 sha 绑定段；13c13,14 21:54 条“本 Rev 4”改“Rev 4”，并逐字加记 22:26 原话；15c16 加 Rev 4 四份原文 sha 简写，“与 Rev 5 一起在 c1 落库”；21,23c22,24 第 1 节三行；27c28,29 加 [RAD4] 一行、本文件行改路径；31c33 第 2 节第 1 项；39c41 第 4 项“BDA-R5 Rev 5”；41c43 第 6 项 revision 5；55c57 PD title；62c64 `decision_source`；64c66 outcome；77c79 AUTH title。全部为版本 / 绑定 / 确认记录重填，与 [RAD4] 第 3 节第 2 步一致。DA5:14 所记 22:26 原话与请求转述逐字相同。

## 3. 逐字节相同的段落（请求第 3 项）

方法：用 `rg -N <锚点正则> <文件> | sha256sum`，或 `sed -n '/起/,/止/p' <文件> | sha256sum`，从 Rev 4、Rev 5 分别抽取同一段落，比较 sha256（下表列前 16 位）。命令见 `r5rev5/sections-method.sh`。

| 段落 | Rev 5 位置 | Rev 4 | Rev 5 | 结果 |
|---|---|---|---|---|
| AUTH-R5 `scope` | DA5:93 | `bffa7ed14983d879` | `bffa7ed14983d879` | 相同 |
| AUTH-R5 `exclusions` | DA5:94 | `4887ceb5e0e01d85` | `4887ceb5e0e01d85` | 相同 |
| AUTH-R5 整个 envelope（去掉 `title` 一行，27 行） | DA5 第 4 节 | `b88fe2ccb36c6809` | `b88fe2ccb36c6809` | 相同 |
| DA 第 4 节至文末（去掉 AUTH `title` 一行） | DA5 第 4–6 节 | `686cf14fe53f873d` | `686cf14fe53f873d` | 相同 |
| PD-R5 `scope` | DA5:65 | `2ebc28bdaad92e1d` | `2ebc28bdaad92e1d` | 相同 |
| `#M-S1` 条款 | DA5:36 | `0aa51cfc0ad745d8` | `0aa51cfc0ad745d8` | 相同 |
| `#M-REC` 条款 | DA5:37 | `4e5c470bf60701b5` | `4e5c470bf60701b5` | 相同 |
| DA 第 2 节第 3 项其余 3 条 | DA5:38–40 | `0ee8fdda04938a1f` | `0ee8fdda04938a1f` | 相同 |
| BDA-R5 `scope` | BD5:31 | `bb0f24cef5ee9ba9` | `bb0f24cef5ee9ba9` | 相同 |
| BDA-R5 `exclusions` | BD5:32 | `040cf0990d2db3e2` | `040cf0990d2db3e2` | 相同 |
| `res_id_whitelist` 行 | BD5:44 | `563c0b002914ad9e` | `563c0b002914ad9e` | 相同 |
| BDA-R5 `extensions` / 整个 envelope 围栏 | BD5 第 2 节 | `8217bd37…` / `7dbb588b…` | `8217bd37…` / `7dbb588b…` | 相同 |
| BD 第 3 节；第 4 节至文末 | — | `e214f28d…`；`33a9e364…` | `e214f28d…`；`33a9e364…` | 相同 |
| PH 第 4 节（4.1–4.3，含 M-S1 / M-REC 与 RES-23 形态） | PH5:182–214 | `9cace19d53759fe9` | `9cace19d53759fe9` | 相同 |
| PH M-S1 条 / M-REC 条 | PH5 第 4.1 节 | `81474e5c…` / `2f48fc18…` | `81474e5c…` / `2f48fc18…` | 相同 |
| PH 第 1–2 节；第 3.1 节 | PH5:31–43；:44–68 | `10ae8353…`；`b3d65ae4…` | `10ae8353…`；`b3d65ae4…` | 相同 |
| PH 第 3.4 节（去掉 K-1、K-2 改动的两行） | PH5:94–117 | `648410fabc602a65` | `648410fabc602a65` | 相同 |
| PH 第 3.6 节 allowlist JSON | PH5 第 3.6 节 | `a9e16c6c626b6069` | `a9e16c6c626b6069` | 相同 |
| PH 第 9 节 P-1..P-25 | PH5:290–307 | `657f3818aae63d85` | `657f3818aae63d85` | 相同 |

## 4. sha 链与简写 sha 审计（请求第 4 项）

**链：**

| 文件 | 内嵌的 sha（实测） | 是否含下游文件的 sha |
|---|---|---|
| PH5 | 只有上游：[RAD4] `b4640fbb…` 全长（PH5:26，一致）、[RAD3] 等 | 否：不含 `48b3d36b`、`467ca778`、`6db9a5bb` |
| BD5 | PH5 全长 sha、blob `6bf13393…`、52488 B（BD5:7，一致） | 否 |
| CM5 | PH5、BD5 全长 sha 与 blob（CM5:7–8，一致）；[RAD4] 全长（一致）；CM5:9 写明不含 DA5 的 sha | 否 |
| DA5 | 确认句（DA5:5）与第 1 节表（DA5:22–24）：PH5、BD5、CM5 的全长 sha、字节数与 blob，全部一致；[RAD4] 13719 B、全长 sha（DA5:28，一致）；自身 sha 为占位 | — |

`rg` 全文核对：`6db9a5bb`（DA5 自身）不出现在任何一份 Rev 5 文件中；`467ca778` 只在 DA5；`48b3d36b` 只在 CM5、DA5；`3526e60b` 在 BD5、CM5、DA5。链为 **PH5 → BD5 → CM5 → DA5**，无环，可定稿。

**简写 sha 审计：** 用 `rg -n -o '[0-9a-f]{4,}…[0-9a-f]{2,}'` 在 4 份 Rev 5 文件中共找到 **50 处**（PH5 29 处、BD5 2 处、CM5 3 处、DA5 16 处；46 个不同值）。对 `/workspace/kw001` 与 `/workspace/kos-ws-001-review`（深度 4，排除 `.git`，5996 个文件）建 sha256 索引，按“前缀相同且后缀相同”匹配，并逐条核对上下文所指的文件名：**50 / 50 一致，没有不符项**。

| 位置 | 简写 → 实际文件 |
|---|---|
| BD5:3 | `95569139…9258` → [RAD]；`3d8ac732…1720` → [RAD2] |
| CM5:7–9 | `42d280d3…3804` → PH4；`f3fa336e…e274` → BD4；`5a68299a…9830` → DA4 |
| DA5:16 | Rev 1：`f1fe7700…1f1e`、`0f5fb4fb…7a4c`、`8a459c54…f569`；Rev 2：`4e798ed6…2a73`、`0a41daf6…ab42`、`f90859a7…fd1b`、`22c543ed…438b`；Rev 3：`220a06b8…6dbb`、`62430ba9…d185`、`621fea25…7ab5`、`0e8093d7…5870`；Rev 4：`42d280d3…3804`、`f3fa336e…e274`、`5a68299a…9830`、`ac7e6a8e…9e8a`。各自对应 human-seen 中的同名文件 |
| DA5:44 | `58fcbfca…9fbb` → `2026-10-08-1455-ledger-archive-decision-draft.md` |
| PH5:16 | `7e46d441…5b55` → `docs/design/kos-workspace-001-phase-R2.md`；`b5082ead…9b24` → `…-plan.md`；`921deb99…f0b5` → `…-resource-ledger-lease-planning.md`（均在 `717d06e` 副本复算） |
| PH5:21–22 | `4c81c24c…dc97` → `2026-10-08-1600-S10-R2A-ruling-draft.md`；`2117f893…c44b` → `2026-10-08-1535-S10-record-check-findings-disposition.md` |
| PH5:28 | `82685293…5afb` → `R5-Ra-architecture.md`；`0d748d69…0524` → `R5-Ra-rev2-architecture.md`；`10404db7…430b` → `R5-Ra-rev2-quality.md`；`a5e68c91…1410` → `R5-Ra-rev3-quality.md`；`9aafa362…0e2a` → `R5-Ra-rev4-architecture.md`；`613226c0…3fc6` → `R5-Ra-rev4-quality.md`（Quality 报告只复算 sha，未读内容） |
| PH5:161–177 | 第 3.7 节 17 行与 `s10-work/` 同名文件逐一一致（`post/` 8 个、`env/env-check-premerge.log`、`c3/assignment-diff-c3.txt`、`get/` 2 个、3 个 `tests-c3post-*.log`、2 个 0 B `.err` = `e3b0c442…b855`，即空文件的 sha256） |
| PH5:179 | `e57fa757…1e85` → `s10-work/env/env-check-c3.log` |

补充：
- 简写的尾部位数不统一（如 PH5:163 `105eabaa…7fdee` 为 5 位，PH5:165 `5018b02f…0a` 为 2 位），但都与实际文件一致。它们来自 Rev 3 / Rev 4，不在本轮 diff 中，不立 finding。
- 只有前缀的提交简写（PH5:166、:195、:204、:246 的 `117f9f4…`、`717d06e…`）都是相应提交的前缀，不属于“前缀…后缀”形式。
- Rev 5 中 64 位全长值共 17 个不同值，其中 14 个与 box 上的文件一致（含 PH5:28 的两处全值）。另 3 个不是文件哈希：BD5:8 / :28 与 PH5:196 的 rows digest `3d04c999…7405`，PH5:125 V-ARC-2 的两个 digest `e3f8ba4d…868a` / `e9c5dc5a…9cab`。三者自 Rev 3 起未变，不在本轮 diff 中，本轮未重算。

**Human 确认的 sha：** 只确认批准文本 DA5 的 sha256 `6db9a5bb0e0b6e46e33b18cf91770f42d5abd97ea6d9b3d0705160f05ce3e863`（`2026-10-08-2230-R5-decision-auth-draft-rev5.md`，20060 B），按 DA5:5 的格式逐字确认；PH5、BD5、CM5 经 DA5 内嵌的全长 sha 一并绑定。

## 5. CM5 第 4 节（请求第 5 项）

| 项 | 判定 | 是否扩大范围 | 依据 |
|---|---|---|---|
| (a) [RAD4]:23 把 31 写成 `diff -U3` 的计数 | 措辞错误属实；K-5 的结论不受影响 | 否 | 本 lane 实测：Rev 3→4 PH `-U3` 15、`-U0` 31（BD 2 / 4，DA 4 / 15），CM5:50 的数字正确。CM4:11 的“30 处 diff 块”与 BD 4、DA 15 同属 `-U0` 口径，所以按 CM4 自身口径，30→31 的更正仍然成立。错误只在 [RAD4] 第 0 节“事实”中的一条复核记录里，不在任何 K 项处置文字中，也不影响 K-5 要做的事。**不需要 CM5:51 之外的强制动作，也不需要出 Rev 6**：[RAD4] 与 CM5 都在 c1 原字节落库，CM5 由 DA5 按 sha 绑定，更正与原文一同保存，可以追溯。可选做法：c1 时在 DS“§6 追加 19”的 K-4 勘误旁加一句“[RAD4]:23 的 `-U3` 应为 `-U0`（`-U3` 为 15）”。PH5:73 的 DS 清单没有排除这类追加，DS 只追加，不改范围；做与不做由 Human 决定，本 lane 不把它列为条件 |
| (b) PH5:112 另写出 `max_document_bytes` 1048576 | 在 K-1 语义之内 | 否 | KW:1753 `DEFAULT_LIMITS = {"max_files": 5000, "max_records": 1000, "max_document_bytes": 1048576, "max_envelope_bytes": 65536, "max_json_depth": 24}`，数值正确。这句只描述无 Profile 时的现有默认值（“不改”），不新增行为，也不改 AUTH-R5 字面。它让 (e2) 的 4096 有了对照，符合 K-1“写全以免混淆”的目的。没写 `max_files` / `max_records`，与上限传递无关，不影响 |
| (c) P-25 不改字 | 在 K-2 语义之内 | 否 | [RAD4] K-2 只要求改 §3.4 (6) 调用清单、V-ARC-10 (a) 与 §7.4 第 2 项；PH5:306 P-25 与 PH4 逐字节相同（第 9 节段落哈希相同）。P-25 概述的是函数层面的允许改动；新补的 3 个调用点在 §3.4 (6)（PH5:107）中，由 DA5:93 “functions listed in section 3.4 (6)”覆盖。P-25 未提这 3 处不构成矛盾 |
| (d) BD 性质行不变 | 在处置语义之内 | 否 | [RAD4] 第 3 节第 2 步：BDA-R5 只重填 sha、blob、字节数与版本号。BD5:3 只改版本与 DA5 文件名，仍写“按 [RAD] 与 [RAD2] 修订”，与事实相符（同 Rev 4 先例，本 lane AR4 第 6 节 (b) 已判定） |
| (e1) CM5:50 K-5 补记 | 在 K-5 语义之内 | 否 | 见 (a) 与第 2 节 |
| (e2) DA `decision_source` 连接词调整（CM5:55） | 在处置语义之内 | 否 | DA5:64 只追加 [RAD4] 路径、全长 sha 与“confirmed 2026-10-08 22:26 +08:00（聊天时间戳，分钟精度）”。“and”从 Rev 3 项前移到 Rev 4 项前，是追加一项的必然结果；其余字面不变 |
| (e3) 计数（CM5:56） | 一致 | 否 | 与 [RAD4]:69–71 相符：352 个；open 7 个；新 ID 从 349 起 |

## 6. 不变量（请求第 6 项）

- **两行限制：** PH5 第 3.1 节（:44–68）与 PH4 逐字节相同，含 `r5-` 预算、超限后果（:54）与停止规则（:55）；REC-1 行（PH5:80）不在 diff 中。未放宽。
- **61440：** 第 1–2 节（PH5:31–43，含 :39）逐字节相同；K-1 的 512 / 4096 只用于测试 fixture 的 Profile，不改任何阈值。未放宽。
- **两项禁令：** PH5:35 逐字节相同；AUTH-R5 scope / exclusions、PD scope 逐字节相同；DA5:66 outcome 只改版本号，仍写“does not lift either ban”。未放宽。
- **`res_id_whitelist ["RES-23"]`：** BD5:44 行哈希相同，`extensions` 与整个 envelope 逐字节相同。未放宽。
- **Codex G-5：** PH5:60 位于第 3.1 节，逐字节相同；DA5:45 第 2 节第 8 项不在 diff 中。未放宽。
- **AUTH-R5 文件范围：** DA5:93 scope 逐字节相同；PH5:75 c3 行文件列不在 diff 中。K-2 补列的 3 个调用点都在既有文件（KC、KPC、KLC）内；K-3 的 fixture 落在既有 glob 内。未放宽。

## 7. 新增 findings（编号从 349 起，与 Quality lane 共用序列）

- **R5Rb5-349（Note）V-ARC-10 (e1)/(e2) 中“Profile 只设某一键”的 fixture 若字面照做，不符合 Profile schema。**
  - 证据：`schemas/project-profile-v2.schema.json`:65 规定 `limits` 对象必须含 `max_files`、`max_records`、`max_document_bytes`、`max_envelope_bytes`、`max_json_depth` 五键。PH5:133 写“Profile 只设 `max_envelope_bytes` 512”“只设 `max_document_bytes` 4096”。工具本身不按 schema 校验 Profile：KLC `load_profile`（:72–81）只要求 JSON 对象，`Context.limits()`（:163–166）逐键取值；KPC 同理。所以只含一个键的 Profile 也能让测试通过，但 fixture 代表的是一个合法 adopter 不可能写出的配置。512 与 4096 本身满足 schema 下限（:69–70）。不影响 AUTH 范围、不变量与测试的判别力。
  - 建议：不出 Rev 6。c3 实现时，fixture Profile 写全五键，其余四键取 `DEFAULT_LIMITS`（KW:1753）的值，这与“只设”的意图（只有该键偏离默认值）一致；在 c3 History 写一句说明。Human 也可裁定不处理。

## 8. 总体结论

**Pass。**

- K-1..K-7 全部落实；R5Rb4-345、346、347 关闭。
- Rev 5 除 K 项与版本 / 绑定 / 重填外没有其他内容改动（PH `-U0` 18、BD 4、DA 15 块已逐块分类；`-U3` 11 / 2 / 4，与 CM5 相同）。
- AUTH-R5 与 BDA-R5 的 scope、exclusions，以及 `#M-S1` / `#M-REC` 文字，与 Rev 4 逐字节相同。
- sha 链 PH5 → BD5 → CM5 → DA5 正确无环；50 处简写 sha 全部与实际文件一致。Human 只确认 DA5 的 `6db9a5bb0e0b6e46e33b18cf91770f42d5abd97ea6d9b3d0705160f05ce3e863`。
- 不变量未放宽。
- R5Rb5-349 为 Note，可在 c3 吸收，不构成确认前的条件。[RAD4]:23 的措辞错误由 CM5:51 记录即可；c1 DS 加一句为可选项。

## 9. Non-claims

审阅者为 `KOS Architecture Reviewer`（agent id `fcb4dac4-3537-48b6-9d1b-1659f0fe9f9e`），独立于执行线（iOS开发大师 / Executor），受 DoubleShy0N 指派为 Architecture reviewer。如实披露：与执行线共享同一台主机（box）与同一 gh 账号 `shchnk1103`。本报告不自行认定独立性，是否满足 required-independent 由 Human 最终判定。

- 只核对请求所列 6 项与 [RAD4] 各项；未重审 Rev 4 及以前未改动的内容，未重新论证 [ARD]、[APR]、[RAD]..[RAD3] 的结论。
- 未查阅 Quality lane 的任何输出；对 Quality 报告只复算了 sha256。[RAD4] 对 QR4 实测（如 K-1 的 5 条入口、K-3 的 KOS3412）的转述，只做了代码层面的一致性核对，没有重跑。
- V-ARC-2 的两个 digest 与 rows digest `3d04c999…7405` 不在本轮 diff 中，本轮未重算。
- 22:26 的 Human 确认原话依请求转述核对，未独立核验聊天记录。
- 本报告不签发、不消费任何 AUTH，不构成 Human 对 DA5 的确认，也不授权开分支、推送、PR、`@codex review` 评论、删除或 merge。

已授权：无。本报告不授权任何动作；`main` 仍为 `717d06eb40416abd714e2a26f68cf6f0834718c8`，RES-23 分支仍在。
待授权：Human 按 HD2-7 引用 DA5 的 sha256 `6db9a5bb0e0b6e46e33b18cf91770f42d5abd97ea6d9b3d0705160f05ce3e863` 逐字确认，之后方可进入 R5-S1 Entry（E1–E6）；R5Rb5-349 按建议在 c3 处理，或由 Human 另行裁定。
Blocker：无。
