# KOS-WORKSPACE-001 R5 方案讨论稿（Approach / scope；不是 phase doc）

**性质：** 只供讨论。本文件不签发、不消费任何 AUTH，不授权开分支、推送、PR、删除或 merge，也不改变任何已确认条款。你选定方案后，再起草 R5 phase doc 与 Decision / AUTH 草案。若要确认本文件，请写“确认 R5 方案讨论稿 `2026-10-08-2000-R5-approach-draft.md`，sha256 `<本文件完整 sha256>`，方案 <A/B/C>，Q-1..Q-10 按默认”，或逐项作答。

**基线：** `main` = `717d06eb40416abd714e2a26f68cf6f0834718c8`（S10 PR #32 squash，2026-10-08 16:05:38 +08:00；tree `d4055bf5…` = c3 `117f9f4` 的 tree；main push run `37747566667` success，box `s10-work/post/main-runs.tsv`）。行号 AS = `docs/assignments/KOS-WORKSPACE-001.md`、WR = `ops/workspace-resources.md`、P = R2 phase doc、PLAN = `docs/design/kos-workspace-001-plan.md`，均以 `717d06e` 为准。[ARD] = archive Decision `2026-10-08-1455-ledger-archive-decision-draft.md`（sha256 `58fcbfca84d1174b44124abe317d717cdc1ca3c306a5d83a9e152db05f5c9fbb`；Human 2026-10-08 19:51 +08:00 确认，原话：“确认 ledger archive Decision 草案 2026-10-08-1455-ledger-archive-decision-draft.md，sha256 58fcbfca84d1174b44124abe317d717cdc1ca3c306a5d83a9e152db05f5c9fbb，A-1..A-5 全部按默认”）。[R2AR] = R2A 裁定 `2026-10-08-1600-S10-R2A-ruling-draft.md`（`4c81c24c…dc97`，AS:2905–2909）。

## 1. 承接清单

| # | 项 | 来源 | 性质 |
|---|---|---|---|
| 1 | archive 实现：A-2 (1)–(6)（P:108–110 条件）、(7) `record_envelope_text` 读 Profile 上限、(8) `archive` 指针走 workspace schema 变更；A-3 可归档行；A-4 生效定义 | [ARD]:24–36；schema 无 `archive` 字段、`additionalProperties: false`（[ARD] 第 1 节） | 代码 + schema；2 行限制中的 (a) 行 |
| 2 | R2F1-01 / R2S5-02、R2F1-02、R2F1-03（`--apply` 与 lease / adapter 两项禁令的前置条件） | WR:302、:304、:308；[F2D] G-6 明示 AS:2788 | 代码；修复后解除禁令仍须另签 AUTH |
| 3 | R2S5-04、R2S6-01 Profile 字段；`op` / `environment_lease` 正式 binding kind | WR:303、:309、:313、:245；PLAN:95 | schema minor 候选 |
| 4 | R2F2-01 fast path 放宽（修复时畸形 JSON 与未闭合 fence 也报 `record_unreadable`，R2Rb-08）；补偿控制照旧 | AS:2789、:2794；CL:38–39 | 代码 |
| 5 | R5 测试清单：P3、P7 / A1、K5 / A2、K3 / A3、W2 / A4、W3 / A5；QK14 定性；L3 / P2 / P5 冗余；反向迁移负向测试；FIX2-Q-02 | AS:2783、:2793–2794；[F2D]:190 | 测试 |
| 6 | WR 第七节过时措辞 11 处（R2Rb-06 / FIX2-Q-05）；S10-Q-01（并入 WR:314 的 FIX1-Q-01 更正，之后替换 CL:30–31 的笼统说明）；R2S7-05（合同离开 proposed 时把 finding ID 移到附录） | AS:2785–2786、:2878、:2288 | 文档（`ops/`、CL） |
| 7 | R2S9-05 / S9-Q-01 工具侧（`--consistency` 区分“首提交待 PR 编号”） | AS:2582、:2587 | 代码 |
| 8 | evidence-hold 的“归档—校验—删除”流程 | WR:175 | 代码（按需） |
| 9 | PLAN R5 候选：validator advisory、schema minor 与双读弃用路径、可选 PR / CI 检查；Exit：每项收紧有独立 `accepted` Decision | PLAN:95、:97；AS:733–735 | 逐项 Decision |
| 10 | D-7：README 一行索引与 `docs/project-adaptation.md` 最小澄清，延后到 R2 之后另立 Decision，须引用 PR2-2 | AS:2799 | 文档；须逐字 D-7 确认 |
| 11 | R2A 标 `consumed`，同时把 Assignment 顶层 `authorization_refs` 切到新阶段 AUTH（V-TPL-1 要求顶层 AUTH 为 `active`） | [R2AR]:14、:38；AS:2907–2909、:2913 | 进入阶段的记录 PR |
| 12 | `## Stage dependencies` R2 / R5 行（S10 未同步）；`kos.planning` 历史（Q-4 留给下一阶段） | AS:786、:2913 | 记录 |
| 13 | 只在 box 的落库项：T3 `s10-work/post/reconcile-T3-pr32-run1.json`（`f460cef4…4308`，16:07:07–16:07:24，exit 0）；合并后 `--timeliness`（`timeliness-postmerge-run1.json` `105eabaa…7fdee`：exit 1，唯一阻止项 KOS3106 PR #23）；`pr32-merged.json`（`5018b02f…0a`）；merge 前环境清单 `env/env-check-premerge.log`（`a175fb9f…2b40`）；c3 `--assignment-diff` 与 c3 的 check（AS:2945）；两份记录类核对报告（`11072a82…`、`9ccf4b4f…`）与处置原文（`2117f893…c44b`），以及 DS“§6 追加 18”和 IDX（AS:2880–2881）；[R2AR]；[ARD] 及其确认原话 | AS:2880、:2905、:2938、:2945；box sha256 于 19:5x 复算 | 记录（原字节，HD2-7） |
| 14 | RES-23（`kos-workspace-001/r2-s10-closeout`）删除：现 `live`，`pr_ref` 为 `{32, null, null, …}`，删除前须补齐 head `117f9f4…` 与 merge `717d06e…`（KW:1687 要求四个键都非 `null`） | AS envelope RES-23 行；P:279、:515；BDA:61、:67 | T1；需新的分支删除 AUTH |
| 15 | Codex：PR #32 只有对 `ca38a32` 的自动 review（评论 `6054729506`，15:18:05 +08:00；15:24:08 完成，触发“PR opened”，无 finding；👍 15:24:12）；c2 `e5c9545`、`4866bd4`、c3 `117f9f4` 未经 Codex review。先例见 AS:2394、:2588。新规则：每次 merge 前核对 Codex 建议，后续推送后请求 `@codex review` | GitHub GET issues/32/comments、reactions（19:5x）；用户指示 | 记录与流程 |

## 2. 约束

- **2 行限制**（修改后的 [F2D] G-4 末句；[ARD]:19）：archive 生效前至多再登记 2 行。(a) archive 实现分支，同时是 S10 之后的第一次记录事件，负责删除 RES-23；(b) 同一目的的后备。每行都要事先有该阶段的 Decision + AUTH，以及新有界类别（如 `kos-workspace-001/r5-`）的分支删除 AUTH；R2 的 BDA（`r2-`、`max_rows` 15，BDA:33）已 `consumed`，不覆盖 RES-23（BDA:61）。
- **61440 停止线：** `717d06e` 上 envelope 55009 B（复算），余 6431 B。估算：一个 live 行约 +0.65 KB，释放约 +0.9 KB（[RBD] G-2）。21 个 `released` 行占 ledger extension 的大部分（紧凑序列化 44334 B），首次归档后 envelope 预计降到约 15 KB 以下（估算，以 `--size` 为准）。
- **两项禁令**仍有效（AS:2788；WR 第七节导语）。R5 修好 R2F1-01 / 02 / 03 也不自动解除，仍须另签 AUTH。
- **T3（D-1b (i)，P:610）：** 每次合并后 24 小时内执行 reconcile，报告随下一个记录事件落库。**T2：** 删除后 24 小时内写回须进入 `main`，所以 RES-23 的删除要安排在 (a) 可以立即 merge 的时候。
- **HD2-7：** 凡“按默认”式确认，记录须引用被确认文本的 sha256，原字节落库或放在可复核的位置。
- **V-TPL-1：** 顶层引用的 AUTH 必须为 `active`（[R2AR]:14），所以 R2A 消费与顶层切换要放在同一提交。
- **A-4 生效定义：** (i) 实现合并；(ii) 两条 lane review ≥ Pass with conditions 且条件已处置；(iii) 首次归档在 `main` 落库，digest 复算通过。

## 3. 候选方案

| 方案 | 内容 | 行数 | envelope 峰值（估） | 主要风险 |
|---|---|---|---|---|
| **A（推荐）** | (a) 一个分支：c1 进入阶段记录（R5 phase doc / Decision / AUTH / BDA-R5 与 [ARD] 记录、第 1 节第 11–13、15 项、RES-23 `pr_ref` 补齐）→ archive 代码、schema、测试 → 首次归档 → 删除 RES-23 并写回 → 冻结 head 上两条 lane review 与 Codex → merge。(b) 保留 | 1（+1 后备） | 约 56.5 KB（首次归档之前） | PR 大；记录被代码进度拖住（T3 报告、R2A 切换会延后）；phase doc 须在 (a) 开出前于 box 上 review 并确认 |
| B | (a) 只做进入阶段记录与 RES-23 删除；(b) 做 archive 实现 | 2（无后备） | 约 59 KB | 违反修改后 G-4 对 (a) 用途的规定（须你先改该句）；没有后备行，archive 实现若需修复会卡死 |
| C | (a) 进入阶段记录 + archive 代码（不做首次归档）；(b) 首次归档 + 合并后 review 的修复 + (a) 合并后的事实 | 2（无后备） | 约 58 KB | 首次归档用掉后备；(b) 出问题时 archive 无法生效 |

R2F1-01 / 02 / 03、R2F2-01、测试清单、WR 第七节、D-7、schema minor 等其余项，三种方案都放在 archive 生效、2 行限制解除之后，作为 R5 后续步骤，每项有独立 Decision（PLAN:97）。

## 4. 推荐（方案 A）

- 只用 (a) 一行，(b) 留作后备。A-4 (ii) 在 merge 前对冻结 head 完成，review 的修复在同一 PR 内做，不消耗 (b)。
- c1 先落记录，这样即使代码延后，记录也已在分支上可复核；但它们进入 `main` 的时刻取决于 (a) 何时 merge（见 Q-3）。
- RES-23 的删除放在 merge 前一刻，以满足 T2。删除依据为 BDA-R5，其中对 RES-23 逐行点名。
- 每次推送后请求 `@codex review`，merge 前核对 Codex 建议。这是 GitHub 写操作，须写进 R5 AUTH scope。

## 5. 问题项（不答即按默认）

- **Q-1（方案）：** 默认 A。
- **Q-2（phase doc 范围）：** 默认一份 R5 phase doc 覆盖第 1 节全部项，archive 为第一步，其余步骤以“archive 生效”为 Entry。备选：先出只含 archive 的窄 phase doc。
- **Q-3（记录先行的程度）：** 默认 A 的 c1 承载第 1 节第 11–13、15 项。备选：若 (a) 预计超过约 3 天，改选 B，并先修改 G-4 的 (a) 用途。
- **Q-4（phase doc 的 review 与批准）：** 默认 R5 phase doc、Decision、AUTH 草案先在 box 上由两条 lane 只读 review（R-a 类），你按 HD2-7 引用 sha256 确认后才开 (a)，记录在 c1 落库（D-9 (a)；[ARD] A-5）。
- **Q-5（BDA-R5 的类别）：** 默认两个类别：`r2-` 类只点名 RES-23（该前缀已有 15 行，`max_rows` 15）；`r5-` 类 `max_rows` 由 phase doc 定，archive 生效前受 2 行限制。
- **Q-6（首次归档的范围）：** 默认符合 [ARD] A-3 的全部 `released` 行（现为 RES-2..22，21 行，逐行核对）；`live` 的 RES-1、以及删除前的 RES-23 不归档。
- **Q-7（review 时点）：** 默认在 merge 前对冻结 head 做独立 review，每次推送都请求 Codex。备选：沿用 R2 的合并后核验（修复会占用 (b)）。
- **Q-8（禁令前置项）：** 默认 R2F1-01 / 02 / 03 的修复列为 R5 后续步骤；解除禁令另立 Decision + AUTH，不在 R5 AUTH 内。
- **Q-9（D-7）：** 默认作为 R5 后续的小文档步骤，须你逐字明示 D-7 确认并引用 PR2-2（AS:2799）。
- **Q-10（Codex 记录与流程）：** 默认 c1 记第 1 节第 15 项的事实；R5 phase doc 的 merge 前条件加入“Codex 对最终 head 已 review 且建议已处置”，AUTH scope 允许在 R5 PR 上发 `@codex review` 评论。
