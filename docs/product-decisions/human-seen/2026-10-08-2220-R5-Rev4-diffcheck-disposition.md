# KOS-WORKSPACE-001 R5 Rev 4 差异核对 findings 处置（供 Human 逐字确认）

**确认方式：** 回复中逐字写出“确认 R5 Rev 4 差异核对处置 `2026-10-08-2220-R5-Rev4-diffcheck-disposition.md`，sha256 `<本文件完整 sha256>`，全部按默认（K-1..K-7）”；若不按默认，逐项写明。确认时间以聊天时间戳为准，记为 +08:00。

**本文件不签发、不消费任何 AUTH，不授权开分支、推送、PR、`@codex review` 评论、删除或 merge。** 所有项的默认处置都是在 Rev 5 中修正，不要求你接受任何已知限制。**Rev 5 只改 phase doc 的内容**；BDA-R5、change map 与批准文本只重填 sha、blob、字节数与版本号，另把本文件的确认记入批准文本（第 3 节）。**没有任何一项改动 AUTH-R5 或 BDA-R5 的 scope 字面**。标“**修正 [RAD3] 字面**”的项会改写 21:54 已确认处置中的个别措辞，意图不变；你确认本文件后，[RAD3] 中相应措辞以本文件为准。这些项都要等你按 HD2-7 确认 Rev 5 批准文本之后才生效。**没有任何一项修改 [ARD]、[APR]、S10 R2A 裁定、[RAD]、[RAD2] 或任何已确认的 Decision。**

**缩写：** [RAD3] = R5 Rev 3 差异核对处置（`7c461eea…ea12`，21:54 确认）；PH / BD / DA / CM = Rev 4 的 phase doc（`42d280d3…3804`）、BDA-R5（`f3fa336e…e274`）、批准文本（`5a68299a…9830`）、change map（`ac7e6a8e…9e8a`）；KW / KLC / KPC / KC 行号以 `717d06e` 为准。

## 0. 事实

- **输入（sha256 已复算一致）：** AR4 `/workspace/kos-ws-001-review/R5-Ra-rev4-architecture.md`，25223 B，`9aafa362141e10adad640207f52f1907156da3bba1e8b0c475b59581488b0e2a`；QR4 `/workspace/kos-ws-001-review/R5-Ra-rev4-quality.md`，23594 B，`613226c0f8c5cfa94ced864133a3296d96439c498ba32a520147232724b33fc6`。
- **结论：**
  - AR4：**Pass with conditions**，无 Blocker / Major。J-1..J-11 均已落实；R5Rb3-01..05 关闭，R5Ra-01、R5Rb2-01 余项关闭。scope 与条款文字与 Rev 3 逐字一致，sha 链有效。新增 Minor R5Rb4-345，Note 346、347。
  - QR4：**Pass with conditions**。R5Ra3-Q-01..05 关闭。条件为 Medium R5Ra4-Q-345；Low Q-346..348；Info 3 项（未立 ID）。c1 实测与 PH 的 J-6、J-7 一致；J-5 逐提交检查已演示；RES-23 被接受形态复现。
- **披露：** AR4 审阅者（agent `fcb4dac4-3537-48b6-9d1b-1659f0fe9f9e`）与 QR4 审阅者都写明与执行线共用同一台 box 与同一 gh 账号 `shchnk1103`；AR4 未读 Quality 产出，QR4 使用自己的克隆 `/workspace/kos-ws-001-review/repo`。两者都沿用 [RAD] G-13 的认定，本文件不改变该认定。
- **Quality lane 自报漏检：** QR 简写 `7583ad6a…a5d4` 的错误自 PH Rev 2 就存在，Quality lane 在 Rev 2、Rev 3 的核对中都没有发现（QR4 第 181 行）。
- **Executor 复核（只读，`717d06e`；模拟用 `python3 -B`，TMPDIR 在 tmpfs）：**
  - `extract_kos_record`（KW:1833）只检查 `max_envelope_bytes`（:1847–1849，KOS2113）与 JSON depth；`max_document_bytes` 只在 `extract_kos_record_file`（KW:1863–1876，KOS2108）中检查，`load_records_checked`（KW:2064）经后者读文件（:2115）。`record_envelope_text` 在 `717d06e` 上尚无 `limits` 参数（J-2 在 c3 新增）。实测：5654 B 文档、629 B envelope，文本路径用 `max_document_bytes` 4096 → 接受；文件路径 → KOS2108；文本路径用 `max_envelope_bytes` 512 → KOS2113。QR4 的 Q-345 成立。
  - `DEFAULT_LIMITS`（KW:1753）= `max_files` 5000、`max_records` 1000、`max_document_bytes` 1048576、`max_envelope_bytes` 65536、`max_json_depth` 24。KPC / KLC 的 `profile_checks` 只检查 `mode == "required"`，对上限值没有下限。
  - `resolve_authorization` 只用 `as_of` 判断过期（KW:1465，`as_of >= expires_at` → `authorization_expired`），不比较 `issued_at`；KLC `mode_branch_delete_check`（:893–915）读取 `ctx.records`。KLC 有 `--as-of`、`--observations`（:988–989）。
  - KC:1049 为 `execute()` 中的 `kw_record_path(...)`；KPC:702 为 `auth_lifecycle_change(...)`；KLC:139 为 `Context.__init__` 中的 `find_record_file(...)`。
  - PH:27 的 26 个简写 sha 逐一对照源文件：只有 AR3 `400c218d…7e37`（应为 `…ed7e`）与 QR `7583ad6a…a5d4`（应为 `…d5a4`）不符；QR 的错误同样出现在 PH Rev 2:24 与 Rev 3:26。
  - `diff -U3` PH Rev 3 → Rev 4 为 31 个 hunk，CM:11 写作 30。

## 1. 需要你拍板的项（默认均为 Rev 5 修正）

- **K-1（R5Ra4-Q-345 Medium）V-ARC-10 (e) 的 4096 是 `max_document_bytes`，10 条入口中有 5 条经 `record_envelope_text` → `extract_kos_record`，不会因它拒绝：** 即 KC:1129、KPC:422、:539、:637、KPC:173→:110 与 KLC:118（QR4 实测）。AR4 未单列此点。
  - **默认：** PH 第 3.5 节 V-ARC-10 (e) 改为两组行为测试：
    - (e1) Profile 只设 `max_envelope_bytes` **512**，10 条入口逐条断言拒绝（文本路径 KOS2113，或该入口对应的诊断/非零退出）；fixture 中被读取的 envelope 一律 **≥ 1024 B**、所在文档 ≤ 8192 B。对照：同一 fixture 无 Profile（65536）→ 接受。
    - (e2) Profile 只设 `max_document_bytes` **4096**，在 4 个读文件的入口（KC:519、KC:549、KPC:170、KLC:615）各用 envelope < 512 B、文档 ≥ 8192 B 的 fixture，断言 KOS2108（KLC:615 为其自身大小检查的诊断）；对照无 Profile → 接受。
    - 每条附变异证明（去掉该入口的上限传递后断言失败）。预期列改为“(e1) 10 条入口各按 512 拒绝、无 Profile 接受；(e2) 4 条入口各按 4096 拒绝”。
    - V-ARC-10 (b) 的“65536 / 24”写全为“`max_envelope_bytes` 65536 / `max_json_depth` 24”，PH 第 3.4 节 (6) 末句同样写全。
  - 只改 PH。**修正 [RAD3] 字面**（J-3 (b) 的例子“`max_document_bytes` 4096”）。
- **K-2（R5Ra4-Q-347 Low + R5Rb4-346 Note）结构测试与 J-2 取值路径冲突；§3.4 (6) 未点名的调用点：** QR4：V-ARC-10 (a) 要求“每次调用都带 `limits=`”，但 J-2 允许 `mode_fast_path`、`check_assignment` 和 KC 4 个函数从 `ctx.limits` / `self.limits` 取值，冲突源自 [RAD3] J-2 / J-3 (a)。AR4：KC:1049、KPC:702、KLC:139 三处调用未在 §3.4 (6) 点名，V-ARC-10 (a) 与 §7.4 第 2 项会不一致。
  - **本文件取代 [RAD3] 21:50 版本中与此冲突的措辞（J-3 (a)“调用第 3.4 节 (6) 所列函数时都带 `limits=`”）：结构测试接受两种形式之一——调用处显式传 `limits=` 参数，或被调函数内部从 `ctx.limits()` / `ctx.limits` / `self.limits` 取值（按 J-2）。这不修改任何已确认的 Decision。**
  - **默认：** PH 第 3.5 节 V-ARC-10 (a) 改为：
    - (i) `record_envelope_text(`、`load_records_checked(`、`extract_kos_record(` 的每次调用都带 `limits=`，其值为参数名 `limits`，或 `self.limits` / `ctx.limits` / `ctx.limits()`；
    - (ii) 第 3.4 节 (6) 所列经参数接收的函数，每次调用都带 `limits=`；从 `ctx` / `self` 取值的函数（KPC `mode_fast_path`、`check_assignment`；KC 4 个函数中采用该路径者），调用处不要求 `limits=`，但其内部对 (i) 中函数的调用必须满足 (i)；
    - (iii) 任何调用都不得写 `limits=None` 字面值；KLC:543 `--size` 只查关键字存在。
  - PH 第 3.4 节 (6) 的调用清单补列三处：KC:1049（`execute` → `kw_record_path`，传 `limits=self.limits`）、KPC:702（`mode_assignment_diff` → `auth_lifecycle_change`，传 `ctx.limits`）、KLC:139（`Context.__init__` → `find_record_file`，传 `self.limits()`；Profile 已于 :131 加载）。§7.4 第 2 项随 V-ARC-10 (a)。
  - 只改 PH。AUTH-R5 scope（DA:91）已写明“optional limits=None keyword parameter on the functions listed in section 3.4 (6)”，不改 DA。**修正 [RAD3] 字面**（J-2 调用清单、J-3 (a)）。
- **K-3（R5Ra4-Q-346 Low）V-ARC-14 没有冻结记录 fixture 与固定 `--as-of`：** QR4 实测 `--as-of 2027-01-01` 会多出 KOS3412 `authorization_expired`（BDA-R5 于 2026-12-31T23:59:59+08:00 过期）；该模式读实时 `ctx.records`，cW 写回会改变结果。
  - **默认：** PH 第 3.5 节 V-ARC-14 写明：
    - fixture 为单个文件 `tests/fixtures/kos_ledger_archive_res23_c2.json`（落在现有白名单 glob `tests/fixtures/kos_ledger_archive_*.json` 内，白名单不改），内容为 `{"records": {"<相对路径>": "<原文>", …}, "observations": {…}}`：`records` 是 c3 父提交（c2）上 `--records-root docs` 读到的全部记录文件原文，`observations` 是第 4.2 节所列 GET 观测。测试把它写入临时目录后运行，不读工作树。
    - 命令固定为 `--branch-delete-check RES-23 --observations <json> --as-of 2026-10-09T12:00:00+08:00 --accept-proposed`。该时刻早于 BDA-R5（2026-12-31T23:59:59+08:00）与 AUTH-R5（2027-03-31T23:59:59+08:00）的过期时刻；KW:1465 只按过期判断，不比较 `issued_at`，所以不受签发时刻影响。
    - 预期不变（谓词 1、2、3、5、6 `pass`，谓词 4 `unknown`，诊断恰为第 4.2 节 4 条，exit 2）。H 上的实测（J-4）仍是 merge 前置条件，不由本测试替代。
  - 只改 PH。
- **K-4（R5Rb4-345 Minor + R5Ra4-Q-348 Low）PH:27 两处简写错误：** AR3 `400c218d…7e37`（Rev 4 新引入）；QR `7583ad6a…a5d4`（自 Rev 2 起）。AR4 给出 Rev 5 修正或只记入 DS 两种选择；QR4 主张修正，并自报漏检（第 0 节）。
  - **默认：** PH Rev 5:27 的这两处写全值：AR3 `400c218d7c3063402d759bb28bb88009aaa19b245a1b50763b0e20017a37ed7e`；QR `7583ad6af53e39fb04954a744764608c331f708686e06f787da02ace60a2d5a4`。Rev 2、Rev 3、Rev 4 的 PH 按原字节落库、不改，DS“§6 追加 19”记录这处勘误（Rev 2:24、Rev 3:26、Rev 4:27）。只改 PH。
- **K-5（R5Rb4-347 Note + QR4 Info-1）CM:11 的 hunk 数写错：** 写作 30，实际 31。
  - **默认：** Rev 5 change map 的 hunk 数由 `diff -U3` 实测填写，并在其第 4 节注明 Rev 4 change map 的 30 应为 31。Rev 4 change map 按原字节落库、不改。PH 不改字。
- **K-6（QR4 Info-2）`rg` 默认跳过隐藏文件与忽略文件：** §7.4 第 12 项可能漏查以 `.` 开头的文件。
  - **默认：** PH §7.4 第 12 项命令改为 `rg -uu -n '^[[:space:]]*```[[:space:]]*kos-record' docs/evidence/KOS-WORKSPACE-001-R2-S10-postmerge/ docs/evidence/KOS-WORKSPACE-001-R5/`；“没有 `.md` 文件”用 `find <两个目录> -name '*.md'` 判空。只改 PH。**修正 [RAD3] 字面**（J-1 命令）。
- **K-7（QR4 Info-3）§7.4 第 10 项没有写出 envelope 的提取命令，`rg -n` 也不输出命中的确切文本：** QR4 建议用 `rg -o -n` 并给出具体命令；QR4 本身只说用了 awk，没有给出命令文本。
  - **默认：** PH §7.4 第 10 项写明：4 个记录文件用 `rg -o -n '<[^<>]+>' <文件>`；Assignment envelope 先用 `awk '/^```kos-record$/{f=1;next} /^```$/{f=0} f' docs/assignments/KOS-WORKSPACE-001.md > <tmp>`（开启行与 KW:1766 一致）提取，再对 `<tmp>` 运行同一 `rg -o -n`。命中逐条与白名单比对。只改 PH。**修正 [RAD3] 字面**（J-6 未写命令）。

## 2. 计数

| ID | 严重度 | 处置 | K |
|---|---|---|---|
| R5Ra4-Q-345 | Medium | fix（修正 [RAD3] 字面） | K-1 |
| R5Ra4-Q-347 / R5Rb4-346 | Low / Note | fix（取代 [RAD3] J-3 (a) 冲突措辞；scope 字面不变） | K-2 |
| R5Ra4-Q-346 | Low | fix | K-3 |
| R5Rb4-345 / R5Ra4-Q-348 | Minor / Low | fix（写全值；DS 勘误） | K-4 |
| R5Rb4-347（Info-1） | Note | fix（Rev 5 CM 实测；PH 不改字） | K-5 |
| QR4 Info-2（未立 ID） | Info | fix | K-6 |
| QR4 Info-3（未立 ID） | Info | fix | K-7 |

- 新增 7 个 ID（AR4 R5Rb4-345..347 共 3 个，QR4 R5Ra4-Q-345..348 共 4 个）：基数 345 + 7 = **352**。两条 lane 都从 345 起编，后缀 345–347 重复，但前缀不同，ID 仍唯一。此后新 ID 从报告中的最高号 348 之后接续，即从 **349** 起，两条 lane 共用一个递增序列。新增 ID 全部按 fix 处置，无 `accept`。Info 不立 ID（同 [RAD2] H-12 先例）。
- 本轮关闭的前轮 ID（12 个）：R5Rb3-01..05、R5Ra3-Q-01..05、R5Ra-01、R5Rb2-01。
- 仍 open：7 个新 ID，在两条 lane 对 Rev 5 的差异核对确认后关闭，届时 open = 0。

## 3. 下一步

1. 你确认本文件。
2. Executor 出 Rev 5，按 phase doc → BDA-R5 → Rev 5 change map → 批准文本的顺序重算 sha，只读，不写仓库。
   - **phase doc** 是唯一改内容的文本（K-1..K-4、K-6、K-7）。
   - **BDA-R5** 只重填 phase doc 的 sha256、blob、字节数与版本号。
   - **Rev 5 change map** 只重填 sha、blob、字节数与版本号，逐条列出 Rev 4→5 改动与 K 项的对应，hunk 数实测（K-5）。
   - **批准文本**只重填三者的 sha、blob、字节数与版本号；处置确认段在 20:29、20:59、21:54 三条之后逐字加记本文件的确认（分钟精度），第 1 节表加本文件一行，G-13 独立性句保留。
   - AUTH-R5、BDA-R5 的 scope 字面与 `#M-S1` / `#M-REC` 条款文字不变。
3. 两条 lane 只核对 Rev 4→5 的差异与本文件各项。
4. 你按 HD2-7 引用 Rev 5 批准文本的 sha256 逐字确认，之后才进入 R5-S1 Entry（E1–E6）。下列文件在 c1 原字节落库，DS“§6 追加 19”记入本轮：本文件、AR4 / QR4、Rev 5 差异核对报告、Rev 4 与 Rev 5 文本。
5. 两项禁令持续有效；RES-23 保持 `live`；R2A 保持 `active`，在 S1 c1 之前不使用。
