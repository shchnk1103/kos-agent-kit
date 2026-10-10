# KOS-WORKSPACE-001 R5 R-a findings 处置（供 Human 逐字确认）

**确认方式：** 回复中逐字写出“确认 R5 R-a findings 处置 `2026-10-08-2030-R5-Ra-findings-disposition.md`，sha256 `<本文件完整 sha256>`，全部按默认（G-1..G-13）”；若不按默认，逐项写明。G-13（审阅独立性）须你本人作答，默认见该项。确认时间以聊天时间戳为准，记为 +08:00。

**本文件不签发、不消费任何 AUTH，不授权开分支、推送、PR、`@codex review` 评论、删除或 merge，也不修改任何已确认的 Decision。** 下文凡标“**AUTH-R5 scope 变更**”的项，只改变 Rev 2 批准文本中的 AUTH-R5 **草案**；它们要等你按 HD2-7 引用 Rev 2 批准文本的 sha256 逐字确认后才生效，确认本文件不足以使其生效。

**缩写：** PH / DA / BD = R5 phase doc、批准文本、BDA-R5 草案 Rev 1（`f1fe7700…1f1e`、`8a459c54…f569`、`0f5fb4fb…7a4c`）；[ARD] = archive Decision（`58fcbfca…9fbb`，19:51 确认）；[APR] = R5 方案（`d1517fc3…f1bb`，19:57 确认）；AS / KW / KLC / KPC / KC 行号以 `717d06e` 为准。

## 0. 事实

- **输入（sha256 已复算一致）：** AR `/workspace/kos-ws-001-review/R5-Ra-architecture.md`，31834 B，`82685293c09d96feabefbc0cd662eb13918859af9783167a718c078458945afb`；QR `/workspace/kos-ws-001-review/R5-Ra-quality.md`，38173 B，`7583ad6af53e39fb04954a744764608c331f708686e06f787da02ace60a2d5a4`。
- **结论：** AR **Pass with conditions**，无 Blocker；Major R5Ra-01、02，Minor 03–09，Note 10–14。QR **Pass with conditions**，Rev 2 之前不交确认；High Q-01（交确认前的 blocker），Medium Q-02..08，Low Q-09..11，Info Q-12、13。
- **两条 lane 均复核一致的事项：** 三份草案的 sha 与 blob；rows digest `3d04c999…7405`；sha 绑定链无循环；P-1（RES-2..7 无 `pr_ref`，不可归档）；三项不变量（2 行限制、61440 停止线、两项禁令）未被放宽；PR #32 与 RES-23 的 GET 事实。
- **QR 的 c1 模拟：** validator 通过，`--consistency` exit 0；3 个解释器各 `Ran 362 tests`，各有 1 项失败（`test_scratch_root_negative_control_is_detected`，见 G-1）。**大小模拟：** c1 56151、c2 56292（峰值）、cA 15253、cW 16171 B。
- **异议：** AR 对 P-15 有异议（并入 G-3），QR 对 P-14 有异议（G-8）。P-20 两条 lane 都不自行认定独立性（G-13）。

## 1. 需要你拍板的项

- **G-1（Q-01，High）：** 顶层 AUTH 切换后，V-TPL-1 负向对照必然失败；该对照把 R2 AUTH 文件名写死在测试 :91–102。
  - **默认：** fix（Rev 2）。`tests/test_kos_templates_scratch.py` 加入 S1 c1 文件清单。改动只允许：对照对象改为从 Assignment envelope 读出的顶层 `authorization_refs` 所指 AUTH；KOS2293 对照的 as-of 改为该 AUTH 的 `expires_at` + 1 年。附变异证明：撤回改动后对照失败；改后的对照在 `717d06e` 记录上仍检出 KOS2437。PH 第 6 节写明 c1 预期结果（362 + 新增项，全部 OK）；PH 写明次序为 AUTH-R5 文件与顶层切换同时或更早，消费不早于切换，c1 之前不推送中间提交。**AUTH-R5 scope 变更。**
  - 备选：无。不修复则从 c1 起 CI 必红。
- **G-2（R5Ra-01，Major）：** [ARD] A-2 (7) 要求 `record_envelope_text` 改读 Profile 上限，但它的 6 个调用点在 KC（:544、:587、:1129）与 KPC（:110、:422、:539、:637）中，这两个文件不在 S1 文件清单内。
  - **默认：** fix（Rev 2）。`scripts/kos_cleanup.py`、`scripts/kos_plan_check.py` 加入 S1 c3 文件清单，改动只限这些调用点传入 Profile 上限（无 Profile 时回落 `DEFAULT_LIMITS`）。对应测试只追加用例（`tests/test_kos_cleanup.py`、`tests/test_kos_plan_check.py`）。**AUTH-R5 scope 变更。**
  - 备选：A-2 (7) 在 S1 只实现到 KLC。**这会修改已确认的 [ARD] A-2，须另立 Decision，不推荐。**
- **G-3（R5Ra-02 + Q-06 + R5Ra-08；Major / Medium；含 AR 对 P-15 的异议）：** 草案把 archive 生效的确认放在 REC-1，所以 REC-1 的分支仍在 2 行限制内。后备行同时承担三种用途：S1 重做、T2 回落、REC-1。BDA-R5 的类别计数不分 state，一旦登记第 3 个 `r5-` 行，**所有** `r5-` 行的谓词 1 都会失败（KW:1623–1626，QR 已模拟）。BD:59 对这一后果的描述有误。
  - **默认（Rev 2，三部分）：**
    1. **生效时点：** cW 的 History 记录 cW 上的 `--size`、`--closeout` / `--consistency` 复算结果（A-4 (iii) 的“记入 History”随 cW 进入 `main`）。合并后在 box 上做 T3，并核对 squash tree 与 cW tree 相同，以及 `main` 上的复算。之后你在聊天中逐字确认“archive 生效”，生效以该确认时刻为准。REC-1 落库确认原话（D-9 (a)），因此 REC-1 在生效之后登记，不占 2 行限制。这是对 A-4 原文的读法，**不修改 A-4**：(i)(ii)(iii) 都在你确认之前满足，并已在 `main` 的 History 中记录；只有“生效的事实”本身在事后记入。
    2. **G-3 式预算与停止规则（BD 正文与 PH）：** 第 1 行 RES-24（S1）；第 2 行按优先级依次给 T2 回落、S1 重做、REC-1，先发生者占用。任何情况下不得登记第 3 个 `r5-` 行。DA 的 AUTH-R5 scope 改为“含 `r5-rec-*` 在内，本 AUTH 下至多 2 个 `r5-` 行”。第 2 行若已被 T2 回落或重做占用，REC-1 停止并报你，由新的 Decision 与 BDA（不同前缀）承载。此时 archive 是否生效不受影响，只是承载 REC-1 的授权要另立。
    3. **其他：** 关闭而未合并的 RES-24 在 BDA-R5 下因 `pr_not_merged` 不可删，保持 `live`，另请你授权。BD:59 更正为“登记第 3 行将使所有 `r5-` 行谓词 1 失败”。P-15、P-23 随之改写。
  - 备选 (2')：维持“REC-1 才生效”，只加上述预算与停止规则。代价是后备一旦被占用，archive 无法生效，须另立 Decision。备选 (3')：把生效确认并入 S1 的写回（合并前）。**这与 A-4 (i)“已合并”及 (iii)“在 `main` 落库”冲突，须修改 [ARD] A-4，不推荐。**
- **G-4（R5Ra-05 + Q-07，Minor / Medium）：** Human 确认时只能写出 review 后的 head H，此时 cW 尚不存在，而实际 merge 用的是 cW。
  - **默认：** fix。沿用 S10 先例（AS:2874）：你的 merge 确认写明 H，并授权“parent 为 H、H..cW 只改 W5 的写回提交 cW，CI 全绿且其后无其他提交时以 `--match-head-commit` cW 合并”。cW 的差异限于 RES-23 行字段、receipt、reconcile 与 `--size` 输出、History 追加，由 §7.4 与 `git diff --name-only H..cW` 核对。删除前，两条 lane 的记录类核对须先给出时间预算。删除后若需要 W5 以外的改动，或 lane / Codex / CI 出现须修正的问题：停止；在 T2 期限内按 G-3 的第 2 行走 record-only 写回，第 2 行不可用时按 T5 记录，交你处置。
  - 备选：cW 推送后再做一次逐字确认（更稳，但会压缩 T2 窗口）。
- **G-5（R5Ra-04 + Q-05，Minor / Medium）：** PR 上的 👍 无法对应到具体 head；Codex 的摘要评论原地编辑。
  - **默认：** fix。判据为摘要评论表格中 Commit = 最终 head 短 sha、Status Completed、完成时刻晚于请求；或请求评论自身上的 👍。PR 上的 👍 只作辅助。起点为请求评论的 `created_at`；PR 打开时的自动 review 以 PR 创建时刻为起点，并替代 c1 / c2 的请求（PR 打开前不发评论）。60 分钟内摘要中没有该 head 的 Completed 行即为无响应：可重新请求 1 次，仍无响应则停止并报你（你可逐字豁免，记入 History）。Codex 的建议只在 DS 中按 M-03 处置，不在 GitHub 上回复。每次 merge 前用 GET 保存 5 个端点的原文（comments、PR reactions、请求评论 reactions、reviews、pull comments），文件名互不相同，按 G-8 落库。
- **G-6（R5Ra-03 + Q-09，Minor / Low）：** RES-23 谓词 4 的“预期差异”不能机械核对；KOS3415 是 EXIT_UNKNOWN，会遮盖 `pr_not_merged`。
  - **默认：** fix。被接受的精确形态为：谓词 1、2、3、5、6 均 `pass`；谓词 4 为 `unknown`、token `merge_authorization_unresolved`，全部诊断恰为 1 条 KOS3415（路径 `pr_ref.merge_authorization_ref`）；receipt `exit_code` 2；谓词 4 的 `observed` 为 `merged: true`、head `117f9f4…`、merge `717d06e…`。任何其他情况都停止。补“失效条件”（PR #32 事实不符、AS:2874 原话被取代、远端 head 不符、PD-R5 未 accepted）与“不构成先例”。PR #32 与分支的 GET 原文按 G-8 落库。
- **G-7（R5Ra-09 + Q-08，Minor / Medium）：** `--timeliness` 没有写预期结果和事件来源；归档后，生成器若只读 `rows` 会漏掉 RES-8..22 的事件。
  - **默认：** fix。PH 第 6 节写明：事件源包括 archive evidence 中的原行（不得省略事件，[RBD] G-1）。预期为 exit 1，只有 3 条 KOS3418 与 KOS3106 `pr_merge 23`（T5-REC-1 先例）；其他任何 KOS3105 / KOS3106 / `deletion_time_unknown` 即为 T5，暂停 M-S1 / M-REC。每次合并后、每次删除写回后各运行一次；事件文件原字节落库。不得声称 exit 0。
- **G-8（Q-04；QR 对 P-14 的异议）：** P-14 与 AS:2938（“原文存 box，随下一次记录事件落库”）、AS:2939 X2 及 [APR] 第 13 项“原字节”相反，草案引用的方向错了。
  - **大小核对：** 这些文件不进 envelope，不影响 61440 停止线。`s10-work/post/` 全部文件加 `env-check-premerge.log` 共 45406 B，可以落库。例外是 `env/env-check-c3.log`，12235924 B（sha256 `e57fa757…1e85`），不适合入库。
  - **默认：** fix，按 QR 意见改为原字节落库：S10 合并后的机器输出放 `docs/evidence/KOS-WORKSPACE-001-R2-S10-postmerge/`，R5 自身的机器输出放 `docs/evidence/KOS-WORKSPACE-001-R5/`（文件名互不相同）。History 记路径与 sha256，`cmp` 核对。`env-check-c3.log` 不落库，只记 sha256、字节数与摘要（大小例外）。P-14 改写。**AUTH-R5 scope 变更**（新增两个 evidence 路径）。
  - 备选：维持 P-14 原默认（不推荐）。
- **G-9（Q-02 + Q-03，Medium）：** V-ARC 行没有可执行定义，也没有变异证明；R5 测试清单只有概括性延后。
  - **默认：** fix。PH 加一张 V-ARC 表，每行写明 fixture、命令或测试名、预期 exit 与诊断码，至少覆盖 QR Q-02 所列 9 类用例。每个新增断言附变异证明：变异在实现前的提交上存活、在 S1 head 上被杀死，原文落库。W3 / A5 的边界用例（KW:1848；默认上限与 Profile 上限下“恰为上限通过、上限 + 1 失败”）并入 S1 的 V-ARC。第 3.3 节逐项列出指针：KPC:620、KLC:933、KLC:753、KW:1825、KW:1848；QK14；L3 / P2 / P5；反向迁移（AS:2783）；S10-Q-01（WR:314）；11 处过时措辞（AS:2785–2786）；R2S7-05（AS:2288）。这些仍按第 3.3 节延后。
- **G-10（R5Ra-06、R5Ra-07、R5Ra-10、R5Ra-11，R5Ra-Q-11、R5Ra-Q-13；Minor / Note / Low / Info）：** archive 设计与核对口径。
  - **默认：** 全部 fix（Rev 2）：
    - (a) X3 的“通过”定义为：archive 新诊断码为零，其余恰为已知 `live` 行（RES-1、RES-24 / REC 行）的 `row_not_terminal` 与 KOS3418。
    - (b) append-only 检查放进 KLC（archive 复算带 `--base`，比对既有批次逐字不变）；“只在 c1”的字段改由 §7.4 逐提交 diff 人工核对。
    - (c) R5 allowlist 的内容在 PH 中逐项写出，由你对 PH 的确认锁定。
    - (d) 派生表的“已归档”说明写成表格之后、空行隔开的段落。
    - (e) P-5 的实现：KLC 校验 evidence digest 后，把已归档行传给 evaluator 计数，并补 V-ARC 行。
    - (f) `rows_sha256` 明确按 `res_id` 字符串字典序排序，加 RES-8 / RES-10 混排用例。
- **G-11（R5Ra-13 + Q-10，Note / Low）：** 估算与口径补漏。
  - **默认：** fix。
    - 大小改为：峰值在 c2，约 56.3 KB；归档后约 15.3 KB；RES-23 释放后约 16.2 KB（注明 `current_phase` 长度的影响）。
    - 每次推送对 `base..head` 的每个提交都运行 `--size`。
    - A-3 的“未 resolved finding”定义为 M-03 下仍为 open 的 ID。
    - cA 中任何一行不合 A-3，整批停止，不改为部分归档。
    - A-2 (5) 在 cA 推送前由 archive 复算检查，§7.4 第 7 项逐一列出核对过的未消费 AUTH。
    - 删除 PH 与 BD 中的“单独确认格式”，改为“只经批准文本确认”。
- **G-12（R5Ra-12、R5Ra-14、Q-12；Note / Info）：**
  - **默认：**
    - R5Ra-12 `accept`（延后）：第 3.3 节加一项“R1 时期缺 `pr_ref` 的已释放行 RES-2..7（7726 B）是否另立 Decision 修改 A-3”。**归档它们须修改 [ARD] A-3，本阶段不做。**
    - R5Ra-14 fix：AUTH-R5 exclusions 增加 `tool_or_runtime_install`、`worktree`（FIX-2 / CL-FIX 先例；只收窄范围）；WR 新增小节说明 envelope 级 `archive` 与行级 `archive_ref`（WR:66）的区别；History 记录“CL 在第 6 项完成前不提 archive”为已知限制。
    - Q-12 `accept`：占位符是设计所需；§7.4 增加一项，落库后新记录中 `rg -n '<[^>]*(sha256|git blob|确认|签发)[^>]*>'` 必须无命中。
- **G-13（P-20，审阅独立性；须你作答）：** 两条 lane 都披露与执行线共用同一台 box 和同一个 gh 账号 `shchnk1103`，各自只用 GET 和自己的副本或 clone，且未互相参阅；两份报告都不自行认定独立性。
  - **默认：** 沿用 PR2-12 先例，认定两条审阅线为独立，并知悉共享主机与账号的限制。Rev 2 批准文本确认句中保留“两条审阅线认定为独立（共享主机与账号限制已记录）”。
  - 备选：不认定，须另找审阅者。

## 2. 处置后的计数

| ID | 严重度 | 处置 | G |
|---|---|---|---|
| R5Ra-Q-01 | High | fix（scope 变更） | G-1 |
| R5Ra-01 | Major | fix（scope 变更） | G-2 |
| R5Ra-02 / R5Ra-Q-06 / R5Ra-08 | Major / Medium / Minor | fix | G-3 |
| R5Ra-05 / R5Ra-Q-07 | Minor / Medium | fix | G-4 |
| R5Ra-04 / R5Ra-Q-05 | Minor / Medium | fix | G-5 |
| R5Ra-03 / R5Ra-Q-09 | Minor / Low | fix | G-6 |
| R5Ra-09 / R5Ra-Q-08 | Minor / Medium | fix | G-7 |
| R5Ra-Q-04 | Medium | fix（scope 变更） | G-8 |
| R5Ra-Q-02、R5Ra-Q-03 | Medium | fix | G-9 |
| R5Ra-06、R5Ra-07、R5Ra-10、R5Ra-11，R5Ra-Q-11、R5Ra-Q-13 | Minor / Note / Low / Info | fix | G-10 |
| R5Ra-13 / R5Ra-Q-10 | Note / Low | fix | G-11 |
| R5Ra-12；R5Ra-14；R5Ra-Q-12 | Note；Note；Info | `accept`（延后）；fix；`accept` | G-12 |

- 新增 27 个 ID（AR 14 + QR 13），基数 291（S10 处置第 2 节）+ 27 = **318**。fix 25 个，`accept` 2 个。
- 确认本文件后，2 个 `accept` 关闭；25 个 fix 在两条 lane 对 Rev 2 增量复核确认后关闭，届时 open = 0。

## 3. 下一步

1. 你确认本文件，并作答 G-13。
2. Executor 出 Rev 2（phase doc → BDA-R5 → 批准文本，按顺序重算 sha），只读，不写仓库。G-1、G-2、G-8 与 G-12 的 exclusions 进入 AUTH-R5 草案 scope。
3. 两条 lane 做增量复核，只看 Rev 1→2 的差异与本文件各项。
4. 你按 HD2-7 引用 Rev 2 批准文本的 sha256 逐字确认。之后才进入 R5-S1 Entry（E1–E6）。本文件、两份报告与 Rev 1 / Rev 2 原字节在 S1 c1 落库，DS 追加“§6 追加 19”，IDX 同步。
5. 两项禁令持续有效；RES-23 保持 `live`；R2A 保持 `active`，在 S1 c1 之前不使用。
