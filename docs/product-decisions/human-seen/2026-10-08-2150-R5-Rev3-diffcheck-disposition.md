# KOS-WORKSPACE-001 R5 Rev 3 差异核对 findings 处置（供 Human 逐字确认）

**确认方式：** 回复中逐字写出“确认 R5 Rev 3 差异核对处置 `2026-10-08-2150-R5-Rev3-diffcheck-disposition.md`，sha256 `<本文件完整 sha256>`，全部按默认（J-1..J-11）”；若不按默认，逐项写明。确认时间以聊天时间戳为准，记为 +08:00。

**本文件不签发、不消费任何 AUTH，不授权开分支、推送、PR、`@codex review` 评论、删除或 merge。** 所有项的默认处置都是在 Rev 4 中修正，不要求你接受任何已知限制。**Rev 4 只改 phase doc 的内容**；BDA-R5、change map 与批准文本只随 sha 绑定重算、改版本号，另把本文件的确认记入批准文本（第 3 节）。**没有任何一项改动 AUTH-R5 或 BDA-R5 的 scope 字面**（理由见各项）。标“**修正 [RAD2] 字面**”的项会改写 20:59 已确认处置中的个别措辞或范围，意图不变；你确认本文件后，[RAD2] 中相应的措辞以本文件为准。这些项都要等你按 HD2-7 确认 Rev 4 批准文本之后才生效。**没有任何一项修改 [ARD]、[APR]、S10 R2A 裁定或 [RAD]。**

**缩写：** [RAD2] = R5 Rev 2 增量复核处置（`3d8ac732…1720`，20:59 确认）；PH / BD / DA / CM = Rev 3 的 phase doc（`220a06b8…6dbb`）、BDA-R5（`62430ba9…d185`）、批准文本（`621fea25…7ab5`）、change map（`0e8093d7…5870`）；KW / KLC / KPC / KC 行号以 `717d06e` 为准。

## 0. 事实

- **输入（sha256 已复算一致）：** AR3 `/workspace/kos-ws-001-review/R5-Ra-rev3-architecture.md`，26079 B，`400c218d7c3063402d759bb28bb88009aaa19b245a1b50763b0e20017a37ed7e`；QR3 `/workspace/kos-ws-001-review/R5-Ra-rev3-quality.md`，19241 B，`a5e68c919f72289a3b82b3ca61cd5cf650d67009572282124800661092261410`。
- **结论：**
  - AR3：**Pass with conditions**，无 Blocker / Major。R5Rb2-02..09 关闭；R5Ra-01 余项与 R5Rb2-01 部分关闭，余项转为 R5Rb3-01。新增 Minor R5Rb3-01..03、Note 04、05。建议出 Rev 4，只改 PH。
  - QR3：**Pass with conditions**，无硬 Blocker。R5Ra2-Q-01..08 关闭（Q-06、Q-07 的残余分别转入 Q-02、Q-03），R5Ra-Q-02、R5Ra-Q-09 的残余关闭。唯一条件为 Medium R5Ra3-Q-01；Low Q-02..05；Info 5 项（未立 ID）。
- **两条 lane 共同确认：** 不变量未放宽（2 行限制、61440 停止线、两项禁令、`res_id_whitelist`、Codex 写操作）；sha 链无环；CM 第 4 节 7 处偏离都在处置语义之内；17 个文件 295118 B、V-ARC-2 两个 digest、RES-23 被接受形态均独立复核一致。
- **Executor 复核（只读，`717d06e`）：**
  - KPC:173 `self.files = record_files(...)` 与 :170 同在 `Context.__init__`；KC `execute()`（KC:1021）开头即有 git 动作（KC:1024–1039），在它之前没有 `fatal` 检查点。
  - KLC：`envelope_from_text`（:609）在 :615 硬编码 `kw.DEFAULT_LIMITS["max_document_bytes"]`；它的调用方为 `mode_digest`（:502，调用在 :511）与 `ledger_rows_at`（:631，调用在 :638）；`ledger_rows_at` 被 `mode_registration`（:670；:688、:729、:730）与 `branch_rewrites`（:747；:753、:760）调用，两者都有 `ctx`。
  - kos-record 围栏的开启行恰为 ```` ```kos-record ````（KW:1766、:1825）。3 个 `tests-c3post-*.log` 中“kos-record”各出现 3 次，但没有一行匹配 `^[[:space:]]*```[[:space:]]*kos-record`；第 3.7 节其余 14 个文件也没有。
  - AS:2942 写有“提交后在本提交（`dirty=0`）上复跑，日志 `tests-c3-<v>.log`”。AS:2943 是 `--size` 一行，AS:2945 是 `--assignment-diff` 一行，两者都没有提到这些日志。

## 1. 需要你拍板的项（默认均为 Rev 4 修正）

- **J-1（R5Ra3-Q-01 Medium）§7.4 第 12 项在 c1 必然误报：** PH:271 的 `rg -n 'kos-record'` 会命中 `tests-c3post-*.log` 里的测试 docstring。
  - **默认：** 第 12 项改为只查围栏行：`rg -n '^[[:space:]]*```[[:space:]]*kos-record' docs/evidence/KOS-WORKSPACE-001-R2-S10-postmerge/ docs/evidence/KOS-WORKSPACE-001-R5/` 必须无命中，同时目录中没有 `.md` 文件。这个模式比验证器的开启行（KW:1766）更宽，所以不会漏报，在第 3.7 节 17 个文件上的命中为 0。PH:57“不得出现 `kos-record` 围栏”的措辞不变。只改 PH §7.4。
- **J-2（R5Rb3-01 Minor + R5Ra3-Q-02 Low；即 R5Ra-01 余项、R5Rb2-01 余项；含 QR3 Info-5）传上限的函数与调用清单不完整，局部自相矛盾：**
  - **默认：** PH 第 3.4 节 (6) 的清单改为下列写法，仍以“除此之外不改动”收口；§7.4 第 2 项同步：
    - **KPC：** `Context.__init__` 新增一行 `self.limits = kw.profile_limits(self.profile)`，在 :170（`load_records_checked`）与 :173（`record_files`）传入。`mode_fast_path`、`check_assignment` 可以从 `ctx.limits` 取值，`auth_lifecycle_change` 加 `limits=None`。删去“只在 :170”。
    - **KC：** 只在 `Cleanup.__init__`（KC:479）新增一处调用 `kw.read_profile(Path(options.project_root))` 与 `kw.profile_limits(...)`，结果存为 `self.limits`，诊断经 `self.add` 加入。`execute()`（KC:1021）开头、任何 git 或主机动作之前，新增一处检查：`fatal` 为真即停止。所列 4 个函数从 `self.limits` 取值或经参数接收。
    - **KLC：** `Context.limits()`（KLC:163–166）改为返回 `kw.profile_limits(self.profile)`，行为等价。`envelope_from_text`、`ledger_rows_at` 加 `limits=None`；:615 改用所传上限的 `max_document_bytes`（`None` 回落 `DEFAULT_LIMITS`），即 Profile 值。`mode_digest`（:511）、`mode_registration`（:688、:729、:730）、`branch_rewrites`（:753、:760）传入 `ctx.limits()`。KLC:543 的 `--size` 特殊上限不变。
    - **引用更正（Info-5）：** PH:102、:103 的“与 KLC:163–166 同一取法”保留（指取键），并补写“Profile 由 KLC:131、KPC:166 加载”。
  - **范围：** 只改 PH。AUTH-R5 scope（DA:89）已写明“obtained through shared kos_workspace helpers (an unreadable Profile fails closed) … optional limits=None keyword parameter on the functions listed in section 3.4 (6)”，字面覆盖上述改动，不改 DA；KLC 本来就在整文件范围内。**修正 [RAD2] 字面**（H-3 的函数清单与“除此之外不改动”的范围；H-4 中 KPC 只列了 :170）。函数层面的允许范围比 Rev 3 宽，但文件范围不变，也仍在 A-2 (7) 的目的之内，不修改 [ARD]。
- **J-3（R5Rb3-02 Minor + R5Ra3-Q-02 的 V-ARC 部分）V-ARC-10 (a) 发现不了中间层漏传：**
  - **默认：** 两者都做。
    - (a) 结构测试另外要求：调用第 3.4 节 (6) 所列函数时都带 `limits=`；所列函数内部以 `limits=limits` 转传；任何调用都不得写 `limits=None` 字面值。
    - (b) 新增行为测试：用低于默认值的 Profile 上限（如 `max_document_bytes` 4096），逐条入口断言按 Profile 上限拒绝。KC 3 条：工作树、提交快照、按 ID 找文件。KPC 4 条：records / files、fast path、assignment-diff、lifecycle。KLC 3 条：`find_record_file`、`mode_digest --at-commit`、registration / branch rewrites 经 `ledger_rows_at`。每条附变异证明。
  - 只改 PH 第 3.5 节。**修正 [RAD2] 字面**（H-9 的 V-ARC-10 结构测试，属收紧）。
- **J-4（R5Rb3-03 Minor）被接受形态在 c1 工具上测得，真正的删除检查跑在 c3 之后的 head H 上：**
  - **默认：**
    - PH 第 4.2 节与第 6 节写明：删除前的检查使用 H（cW 之前）上的工具。
    - S1 R 之前，两条 lane 在 H 上用只读 GET 各实测一次，原文落入 R5 evidence；结果与写定形态一致是 Human merge 确认的前置条件（第 3.2 节 cW 行、第 4.1 节 M-S1）。c1 的实测保留。
    - 第 3.5 节新增 V-ARC-14：用 fixture 观测值断言 RES-23 的 `tool_result.diagnostics` 恰为写定的 4 条，谓词 1–6 的结果与 exit 2 不变，锁住“c3 不在成功路径上新增诊断”。
    - H 上实测不一致时停止，交 Human；删除尚未发生，T2 不起算。
  - 只改 PH。BD:60 写的“c1 推送后两条 lane 各实测一次”仍然成立（H 上的实测是另加的），BD scope 已锚定到“PH 第 4.2 节写定的形态”，所以不改 BD；DA 第 2 节第 4 项也不改。**修正 [RAD2] 字面**（H-1 只要求 c1 后实测，属收紧）。
- **J-5（R5Rb3-04 Note + R5Ra3-Q-03 Low）按区间检查“只新增”会漏掉同一 PR 内的后续修改；PH:180 仍写 `--name-only`：**
  - **默认：** PH 第 3.1 节“只新增”条、merge 前条件 (2)、§7.4 第 1 项写明：只新增前缀下，`base..head` **每个提交**的 `git diff --name-status <c>^ <c>` 只出现 `A`，区间 diff 只作辅助。PH:180 改为 `git diff --name-status H..cW`，并逐提交核对（R5 evidence 前缀下只有 `A`）。
  - 只改 PH；DA:32 没有写命令，不改。**修正 [RAD2] 字面**（H-7 的区间 `--name-status`，属收紧）。
- **J-6（R5Ra3-Q-04 Low）占位检查的受检范围不明确：**
  - **默认：** PH §7.4 第 10 项写明受检对象为 c1 新增的 4 个记录文件全文（envelope 与正文）：`docs/product-decisions/KOS-WORKSPACE-001-phase-R5-approval.md`、`…/KOS-WORKSPACE-001-LEDGER-ARCHIVE.md`、`docs/authorizations/KOS-WORKSPACE-001-R5.md`、`…-R5-branch-delete.md`；另查 Assignment envelope。phase doc、human-seen 与 review 原字节不受检，因为它们按原字节落库，本来就含模式文本。白名单加入 PD-R2 结构正文中的 `<path>`。
  - 只改 PH。**修正 [RAD2] 字面**（H-11 没有写受检范围）。
- **J-7（R5Ra3-Q-05 Low + QR3 Info-2）c1 的 RES-24 必须不写 `pr_ref`；c1 `--closeout` 预期偏宽：**
  - **默认：**
    - PH 第 3.2 节 c1 行与第 6 节写明：RES-24 在 c1 **不写** `pr_ref` 键，`{"number": null}` 会报 KOS3403 并 exit 2；c2 写入整数 `number`，其余键在 T2 写回时补齐。
    - 第 6 节把 c1 的 `--closeout` 收紧为 QR3 实测：KOS3101（RES-1、RES-23、RES-24）加 3 条 KOS3418，没有 KOS3102。
  - 只改 PH。
- **J-8（R5Rb3-05 Note）Human merge 确认所授权的 cW 内容变了，change map 没有作为偏离列出：** Rev 3 把 PH:76、:180 与 DA:32 引号内的授权文字由“只改 W5”改为“只改 W5 与 R5 evidence 新文件”（AR3 第 3 节 (g)）。它与 Rev 2 的 cW 文件列和 AUTH-R5 scope 一致，但超出了 [RAD2] H-7 列出的修改位置。
  - **默认：** 保留 Rev 3 的文字，受 H-7 约束（只新增、非 `.md`、原字节），并经本项让你明确知悉。Rev 4 change map 第 4 节补记这处偏离。PH、DA 都不改字。**修正 [RAD2] 字面**（H-7 的修改位置追认为包含 PH 第 3.2、4.1 节与 DA 第 2 节第 3 项）。
- **J-9（QR3 Info-1）文件名引用错误：** QR2 把 `tests-c3-<v>.log` 错引为 AS:2943 / :2945。这个错误先进入 [RAD2] H-6，又进入 PH:173 将写入 History 的文字。
  - **默认：** PH:173 改为“`tests-c3post-<v>.log` 即 AS:2942 所称的 `tests-c3-<v>.log`”。DS“§6 追加 19”记录这处更正。QR2 按原字节落库，不改。**修正 [RAD2] 字面**（H-6 中的 AS:2943 / :2945 应为 AS:2942）。只改 PH。
- **J-10（QR3 Info-3）命令简写会导致 exit 64：** V-ARC 表与第 6 节的命令省略了位置参数与 `--records-root`。
  - **默认：** PH 第 3.5 节表前与第 6 节开头加一句简写约定：`kos-ledger-check …` / `kos-plan-check …` 一律指 `python3 -B scripts/<tool>.py KOS-WORKSPACE-001 --records-root docs …`（KLC:983–984、KPC:736–737），执行与留存时写全。只改 PH。
- **J-11（QR3 Info-4）REC-1 自身最后一个提交的证据由谁补记没有写：**
  - **默认：** PH 第 3.1 节记录分层条与 REC-1 行写明：REC-1 最后一个提交的 check run ID、Codex 结果与 lane 核对，merge 前存 box 并记 sha256，由此后第一次记录事件补记。那次事件可以是新 Decision 承载的第一次记录事件，也可以是下一阶段 Entry 的记录 PR。补记不得登记第 3 个 `r5-` 行。只改 PH。

## 2. 计数

| ID | 严重度 | 处置 | J |
|---|---|---|---|
| R5Ra3-Q-01 | Medium | fix | J-1 |
| R5Rb3-01 / R5Ra3-Q-02（R5Ra-01、R5Rb2-01 余项；Info-5） | Minor / Low | fix（修正 [RAD2] 字面；scope 字面不变） | J-2 |
| R5Rb3-02（R5Ra3-Q-02 的 V-ARC 部分） | Minor | fix | J-3 |
| R5Rb3-03 | Minor | fix | J-4 |
| R5Rb3-04 / R5Ra3-Q-03 | Note / Low | fix | J-5 |
| R5Ra3-Q-04 | Low | fix | J-6 |
| R5Ra3-Q-05（Info-2） | Low | fix | J-7 |
| R5Rb3-05 | Note | fix（CM 补记；PH / DA 不改字） | J-8 |
| QR3 Info-1（未立 ID） | Info | fix | J-9 |
| QR3 Info-3（未立 ID） | Info | fix | J-10 |
| QR3 Info-4（未立 ID） | Info | fix | J-11 |

- 新增 10 个 ID（AR3 R5Rb3-01..05 共 5 个，QR3 R5Ra3-Q-01..05 共 5 个）：基数 335 + 10 = **345**。新增 ID 全部按 fix 处置，无 `accept`。QR3 的 5 个 Info 不立 ID（同 [RAD2] H-12 先例）。
- 本轮关闭的前轮 ID（18 个）：R5Rb2-02..09、R5Ra2-Q-01..08、R5Ra-Q-02、R5Ra-Q-09。
- 仍 open：R5Ra-01、R5Rb2-01（余项并入 J-2），加上 10 个新 ID，共 12 个，在两条 lane 对 Rev 4 的差异核对确认后关闭，届时 open = 0。

## 3. 下一步

1. 你确认本文件。
2. Executor 出 Rev 4，按 phase doc → BDA-R5 → Rev 4 change map → 批准文本的顺序重算 sha，只读，不写仓库。
   - **phase doc** 是唯一改内容的文本（J-1..J-11）。
   - **BDA-R5** 只重填 phase doc 的 sha256、blob、字节数与版本号。
   - **Rev 4 change map** 逐条列出 Rev 3→4 改动与 J 项的对应，第 4 节补记 J-8。
   - **批准文本**重填三者的 sha 与版本号，处置确认段在 20:29、20:59 两条之后逐字加记本文件的确认（分钟精度），第 1 节表加本文件一行，G-13 独立性句保留。
   - AUTH-R5、BDA-R5 的 scope 字面与 `#M-S1` / `#M-REC` 条款文字不变。
3. 两条 lane 只核对 Rev 3→4 的差异与本文件各项。
4. 你按 HD2-7 引用 Rev 4 批准文本的 sha256 逐字确认，之后才进入 R5-S1 Entry（E1–E6）。下列文件在 c1 原字节落库，DS“§6 追加 19”记入本轮：本文件、AR3 / QR3、Rev 4 差异核对报告、Rev 3 与 Rev 4 文本。
5. 两项禁令持续有效；RES-23 保持 `live`；R2A 保持 `active`，在 S1 c1 之前不使用。
