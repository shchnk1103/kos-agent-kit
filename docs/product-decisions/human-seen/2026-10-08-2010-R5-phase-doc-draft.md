# KOS-WORKSPACE-001 阶段 R5 phase doc（草案 Rev 1）

**性质：** 草案，待两条 lane 的 R-a 类只读 review 与 Human 批准（方案 Q-4）。本文件不签发、不消费任何 AUTH，不授权开分支、推送、PR、`@codex review` 评论、删除或 merge。它经批准文本（`2026-10-08-2010-R5-decision-auth-draft.md`）按 sha256 绑定，随该文本的 Human 确认生效；单独确认格式：“确认 R5 phase doc 草案 `2026-10-08-2010-R5-phase-doc-draft.md`，sha256 `<本文件完整 sha256>`，P-1..P-15 按默认”。

| 字段 | 值 |
|---|---|
| Phase doc ID | KOS-WORKSPACE-001 phase R5 |
| Target path | `docs/design/kos-workspace-001-phase-R5.md`（批准后原字节落库，S1 c1） |
| Assignment | KOS-WORKSPACE-001（lifecycle `active`，不改） |
| Based on | `main` = `717d06eb40416abd714e2a26f68cf6f0834718c8`；方案 A（[APR]，Q-1..Q-10 按默认，Human 2026-10-08 19:57 +08:00） |
| Drafting authority | Executor 起草；批准权在 Human Product Owner DoubleShy0N（Product Lead） |
| 拟用记录 ID | `PD-KOS-WORKSPACE-001-PHASE-R5`、`AUTH-KOS-WORKSPACE-001-R5`（`phase_execution`）、`AUTH-KOS-WORKSPACE-001-R5-BRANCH-DELETE`（`delete_task_remote_branch`）；落库 `PD-KOS-WORKSPACE-001-LEDGER-ARCHIVE`（[ARD] A-5） |

## 0. 输入

行号简称均以 `717d06e` 为准：AS = `docs/assignments/KOS-WORKSPACE-001.md`，P = `docs/design/kos-workspace-001-phase-R2.md`（sha256 `7e46d441…5b55`），WR = `ops/workspace-resources.md`，PL = `ops/planning-lifecycle.md`，KW = `scripts/kos_workspace.py`，PLAN = `docs/design/kos-workspace-001-plan.md`（`b5082ead…9b24`），D = `docs/design/kos-workspace-001-resource-ledger-lease-planning.md`（`921deb99…f0b5`）。

- **绑定输入（box human-seen，S1 c1 按原字节落库）：** [APR] = `2026-10-08-2000-R5-approach-draft.md`（10671 B，`d1517fc3c9e82eeb96c76da391e5d0ac2ab4f0abd29b1493fa55db29d2e6f1bb`）；[ARD] = `2026-10-08-1455-ledger-archive-decision-draft.md`（9624 B，`58fcbfca84d1174b44124abe317d717cdc1ca3c306a5d83a9e152db05f5c9fbb`，Human 19:51 确认，A-1..A-5 按默认）；[R2AR] = `2026-10-08-1600-S10-R2A-ruling-draft.md`（6633 B，`4c81c24c…dc97`，AS:2905–2909）；S10 记录类核对处置（7602 B，`2117f893…c44b`，AS:2874、:2881）。
- **参考：** P 第 3.1、4.2、4.3、7.4 节（结构与规则沿用，下文写明的改动除外）；WR 第四、五节（WR:177–234，分支删除合同与 T0–T5）；PL 第五、八节（AUTH 迁移、trigger 效果）。

## 1. 目标、范围、非范围

- **目标：** 按 [ARD] 实现并启用 ledger archive（A-4 生效），解除 2 行限制与 61440 停止线（[ARD]:19、:35）；在同一分支落库 R2 之后的第一次记录事件（[APR] 第 1 节第 11–15 项），删除 RES-23。
- **范围：** S1（archive 实现 + 进入阶段记录 + 首次归档 + RES-23 删除）、REC（S1 合并后的记录事件）。[APR] 第 1 节第 2–10 项列为后续步骤（第 3.3 节），**不由本文件授权**，各以 archive 生效加自身的 accepted Decision 与 AUTH 为 Entry（PLAN:97；方案 Q-2、Q-8；P-12）。
- **非范围：** 解除两项禁令（真实路径 `kos_cleanup --apply`、真实 lease / adapter 操作；AS:2788，WR 第七节）；`cleanup_task_resources` 的任何实际执行；Kit 参考上限 65536 的修改（[ARD] A-2 (6)）；`core/`、`schemas/kos-record-v1.schema.json`、validator 默认、`VERSION`、tag、Release、adopter；Assignment closeout。

## 2. 大小策略

- archive 生效前沿用 [ARD]:19 原句：每次推送前运行 `kos-ledger-check --size`；任何提交的 envelope 若会超过 **61440** 字节，推送前停止并报 Human；新写回从简。生效后回到 KOS3103 告警（49152）加硬上限 65536（KOS2113）的常规策略（[ARD] A-4）。
- **估算（以 `--size` 为准）：** `717d06e` envelope 55009 B（复算）。c1（RES-23 `pr_ref` 补齐、RES-24 `live`、顶层与 `kos.planning` 改动）后约 56.2 KB，为峰值；归档 RES-8..22（这 15 行在 envelope 中占 41444 B，按现排版逐行计算）并加指针后约 14 KB；RES-23 释放后约 15 KB。

## 3. 工作分解

### 3.1 通用规则

- **分支：** S1 = `kos-workspace-001/r5-s1-ledger-archive`（2 行限制的 (a) 行，RES-24）；record-only = `kos-workspace-001/r5-rec-<n>-<slug>`。T0：分支行在第一个推送提交中登记（WR 第五节；P:268–270）。**行数上限：** archive 生效前本阶段至多登记 2 行（RES-24 与 1 个后备）；后备只用于“S1 PR 关闭不合并后的重做”或“S1 合并后的第一次记录事件”，以先发生者为准（P-15）。
- **白名单 W5（Assignment）：** envelope `extensions["kos.resource-ledger"]`（`rows`、新增 `archive`、`authorization_refs`）、`updated_at`、`current_phase`；`## Resource Ledger` 派生表；`## Current Status` 镜像；`## History` 追加；只在 S1 c1：顶层 `authorization_refs`（→ `["AUTH-KOS-WORKSPACE-001-R5"]`）、`extensions["kos.planning"].phase_docs` 与 `.authorization_history` 追加、`## Stage dependencies` R2 / R5 行。lifecycle 与 `authorization_action`（`phase_execution`）不改。另：`docs/evidence/KOS-WORKSPACE-001-R5-implementation.md`（新建，此后只追加本步小节）。
- **冻结路径（R5 全程零差异，除非另有 accepted Decision）：** `core/`、`schemas/kos-record-v1.schema.json`、`scripts/kos_validate.py`、`scripts/validate-kos.sh`、`VERSION`、`.github/`、`README.md`、`docs/project-adaptation.md`、`CHANGELOG.md`（P-11）、P、PLAN、D、`templates/`、已落库的 human-seen 原文与 review 报告。
- **每次推送：** `--size`（第 2 节）；之后在该 PR 上发一条正文恰为 `@codex review` 的评论（AUTH-R5 scope 允许的唯一 GitHub 评论；方案 Q-7、Q-10）；评论 ID 记入下一条 History。
- **merge 前条件（在该 PR 的 History 条目中逐项记录；任一不满足即停止）：** (1) 全部 check success 的 run ID；(2) `git diff --name-only <base>..<head>` 属于该步白名单，Assignment 改动限于 W5；(3) 冻结路径零差异；(4) 本步 V 行测试通过；(5) 未处置 finding 计数为零（M-03：fix / accept / tech_debt；含 Codex 建议）；(6) **Codex 对最终 head 已完成 review**（review 评论或对 `@codex review` 请求的 👍），其建议已按 M-03 处置；请求后 60 分钟无响应即停止并报 Human（P-9）；(7) `--size` 实测值；(8) 分支处理按 T1，不带 `--delete-branch`。
- **对本 Assignment 的权威依据：** 记录为 `"1.0-proposed"`，§7.4 人工核对为权威，工具输出（`--accept-proposed`）为辅助（P:247–250；D-14 (a)）；二者不一致即停止，第 4.2 节写明的 RES-23 谓词 4 预期差异除外。
- **revert：** 需另行写明的授权，不在任何 M 条款内。

### 3.2 子步骤表

| S | 内容 | 文件（另加 W5） | Entry | 授权 | merge / 分支 |
|---|---|---|---|---|---|
| S1 c1 | **进入阶段记录：** 本文件、PD-R5、AUTH-R5、BDA-R5、`PD-KOS-WORKSPACE-001-LEDGER-ARCHIVE`（[ARD] 第 4 节 envelope，`decision_source` 写 19:51 原话与 `58fcbfca…`）记录落库；R2A 标 `consumed`（只改 PL 第五节允许的字段，追加“消费”段）与顶层切换**同一提交**（[R2AR]:14；V-TPL-1）；`kos.resource-ledger.authorization_refs` → `["AUTH-KOS-WORKSPACE-001-R5-BRANCH-DELETE"]`；RES-23 `pr_ref` 补齐 head `117f9f487934cfecf98c9cab1bfedd4c0b2f37d9`、merge `717d06eb40416abd714e2a26f68cf6f0834718c8`（`merge_authorization_ref` 已写定，不改；KW:1687）；RES-24 登记 `live`（T0）；[APR] 第 12 项（Stage dependencies、`kos.planning`）；第 13 项落库（human-seen 原字节：[APR]、[ARD]、[R2AR]、S10 处置原文、本阶段 3 份批准文本、R-a 记录；AR / QR 记录类核对报告；DS“§6 追加 18”与 IDX；机器输出按 P-14）；第 15 项 Codex 事实 | `docs/design/kos-workspace-001-phase-R5.md`；`docs/product-decisions/KOS-WORKSPACE-001-phase-R5-approval.md`、`…/KOS-WORKSPACE-001-LEDGER-ARCHIVE.md`；`docs/authorizations/KOS-WORKSPACE-001-R5.md`、`…-R5-branch-delete.md`、`…-R2.md`（仅消费字段）；`docs/product-decisions/human-seen/`（新文件）；`docs/reviews/`（新文件；DS `KOS-WORKSPACE-001-R1-disposition.md` 与 IDX `KOS-WORKSPACE-001-R1-review-index.md` 只追加） | E1–E6 | AUTH-R5 | 不单独 merge |
| S1 c2 | RES-24 `pr_ref.number` 写入（开 PR 后） | W5 | c1 已推送 | AUTH-R5 | — |
| S1 c3.. | **archive 实现**（第 3.4 节）：代码、schema、测试、合同 | `scripts/kos_workspace.py`、`scripts/kos_ledger_check.py`、`schemas/kos-resource-ledger-v1.schema.json`（只加 `archive`）、`tests/test_kos_ledger_archive.py`（新）、`tests/fixtures/kos_ledger_archive_*.json`（新）、`tests/fixtures/kos_workspace_vrows.json`（只追加 V-ARC 行）、`tests/fixtures/kos_plan_r5_allowlist.json`（新，P-10）、`ops/workspace-resources.md`（新增 archive 小节，不改第七节）、`ops/contract-registry.md`（只追加新码 / token） | c2 | AUTH-R5 | — |
| S1 cA | **首次归档**：RES-8..22（P-1）移出 `rows`，写 `archive` 第 1 批与 evidence 记录；派生表按第 3.4 节 (4) 显示 | W5；`docs/evidence/KOS-WORKSPACE-001-ledger-archive-001.md`（新，P-3） | 实现提交 check 全绿 | AUTH-R5 | — |
| S1 R | 冻结 head 上两条 lane 独立 review（A-4 (ii)）+ Codex；修复在同一 PR；处置经 Human 按 sha 确认后落 DS | `docs/reviews/`（新文件；DS / IDX 只追加）；修复限于 c3.. 的文件 | cA 推送 | AUTH-R5 | — |
| S1 cW | Human 逐字 merge 确认（指名 review 后 head）→ 第 4.2 节删除 RES-23 → 写回（`released` + receipt + reconcile）→ 两条 lane 记录类核对 → 全绿、Codex 对 cW 完成 | W5 | S1 R 处置已确认 | BDA-R5；merge：`#M-S1` | squash，`--match-head-commit` cW，不带 `--delete-branch`；RES-24 保持 `live` |
| REC-1 | S1 合并后：T3 reconcile 与 `--closeout` / `--consistency` digest 复算（A-4 (iii)）、`--size`、Human 对“archive 生效”的逐字确认、删除 RES-24 并写回 | W5 | S1 合并；T3 完成 | AUTH-R5；BDA-R5；merge：`#M-REC` | 分支留 `live`，由下一次记录事件按 T1 处理：若它是 `r5-` 第 2 行，由 BDA-R5 覆盖（`#M-REC`）；否则需新的分支删除 AUTH |

### 3.3 后续步骤（不在本文件授权内）

R2F1-01 / 02 / 03、R2S9-05 工具侧、evidence-hold 流程（[APR] 第 2、7、8 项）；Profile 字段与 binding kind、schema minor、validator advisory（第 3、9 项）；R2F2-01 fast path（第 4 项）；R5 测试清单（第 5 项）；WR 第七节、S10-Q-01、R2S7-05、CHANGELOG（第 6 项）；D-7（第 10 项，须逐字 D-7 确认并引用 PR2-2，AS:2799）。Entry：archive 已生效（Human 确认已入 History）+ 该组的 accepted Decision 与 AUTH（P-12）。解除任一禁令另立 Decision + AUTH（方案 Q-8）。

### 3.4 archive 设计（[ARD] A-2 要求本文件定案）

1. **指针（P-2）：** `extensions["kos.resource-ledger"].archive` 为 append-only 数组，每批 `{"seq", "count", "res_ids", "rows_sha256", "evidence_ref", "archived_at"}`。`rows_sha256` = 该批原行按 `res_id` 排序后 `json.dumps(sort_keys=True, separators=(",",":"), ensure_ascii=False)` 的 UTF-8 SHA-256（与 P:489 的 rows digest 同一算法）。已归档 `res_id` 不得再出现在 `rows`，也不得复用；不得反归档（A-2 (1)）。
2. **evidence 记录（P-3）：** `docs/evidence/KOS-WORKSPACE-001-ledger-archive-<seq 三位>.md`：小 envelope（`record_type: evidence`，绑定 `rows_sha256`），正文一个 `json` 围栏保存原行 JSON（不进 envelope）；只增不改。
3. **复算（A-2 (3)）：** `--closeout` 与 `--consistency` 逐批读取 evidence、核对 `count`、`res_ids`、digest，并核对每行满足 A-3；不一致或文件不可读即 fail-closed（新诊断码登记于 `ops/contract-registry.md`）。append-only 由 `--assignment-diff`（base→head：既有批次逐字不变）与 §7.4 第 6 项核对。
4. **显示（A-2 (4)）：** 派生表在行表后加一行“已归档：第 n 批 RES-…（k 行），见 <evidence_ref>，digest <前 8 位>…<后 4 位>”；WR 新增小节写明规则。
5. **禁止条件（A-2 (5)）：** 存在 `action: cleanup_task_resources`、未消费、绑定当前快照的 AUTH 时，归档检查失败。
6. **上限（A-2 (6)(7)）：** `record_envelope_text` 增加可选 `limits` 参数，由调用方传入 Profile 的 `max_envelope_bytes` / `max_json_depth`；无 Profile 时回落 KW:1753 `DEFAULT_LIMITS`（65536 / 24，不改）。
7. **schema（A-2 (8)；P-4）：** `schemas/kos-resource-ledger-v1.schema.json` 加可选 `archive`（additive，`additionalProperties: false` 保持）；扩展 version 不变，`"1.0-proposed"` 读路径同样接受。
8. **有界类别计数（P-5）：** KW:1619–1628 的谓词 1 计数加入已归档、同前缀的行（防止归档后名额复用）。
9. **可归档行（A-3；P-1、P-6）：** `released`、写回已在 `main`、`pr_ref` 四键齐全、不被未消费 AUTH 以 `res_id` 点名或纳入其 `bounded_class`、不被未 resolved finding 引用（S10 记录类核对后 open 0，AS:2874）。RES-1、RES-23、RES-24 不归档。
10. **V 行（P-10）：** V-ARC-1..10，对应 (1)–(9) 与 A-3 负向用例（`live` 行、缺 `pr_ref`、digest 篡改、反归档、res_id 复用），追加到 `tests/fixtures/kos_workspace_vrows.json`，由现有覆盖测试核对。

## 4. 守卫与分支删除

### 4.1 merge 条款（由 PD-R5 授予，逐条可撤回）

- **M-S1：** S1 PR squash-merge，须同时满足第 3.1 节 merge 前条件、RES-23 写回已在该 PR、两条 lane 对最终 head 的记录类核对已记入 History、**Human 逐字 merge 确认（写明 `--match-head-commit` sha）**（P-8）。
- **M-REC：** `r5-rec-<n>-<slug>` PR，只改 W5，第 3.1 节条件全部满足后 squash-merge。
- T5 破限时两条同时暂停（第 4.3 节）；revert 与任何 `--delete-branch` 不在条款内。

### 4.2 `delete_task_remote_branch`（沿用 WR 第四节与 P 第 4.2 节谓词 1–6、403 ruleset 规则、11 个固定下限 exclusions、receipt、删除后 activity API `before` 核对）

- **RES-23**（BDA-R5 `res_id_whitelist`）：ref `kos-workspace-001/r2-s10-closeout`，远端 head 须等于 `117f9f4…`。谓词 1 的“在快照内”以 `717d06e` 快照（rows digest `3d04c999e2c7cb8530895ee0d672ee42aa40c0f9a06f2fa76c15be52abd27405`，P:489 命令复算）核对，c1 的 `pr_ref` 补齐不视为越出快照。**谓词 4 替代判据（P-13）：** 其 `merge_authorization_ref` 不是 Decision ID（AS:521），KW:1555–1559 必然判失败；改以“PR #32 `merged: true`、`head.sha` = `117f9f4…`、merge commit = `717d06e…`，加上 AS:2874 Human 15:40 逐字确认（含 squash-merge PR #32、RES-23 保留 `live`）”核对，原文写入 receipt；工具在此项的失败是预期差异，记入 receipt，其余任何不一致即停止。时点：S1 R 处置已确认、Human merge 确认之后；删除到 S1 合并不超过 24 小时（T2）。
- **RES-24 及后备行**（`bounded_class` 前缀 `kos-workspace-001/r5-`，`max_rows` 2）：`merge_authorization_ref` 为 `PD-KOS-WORKSPACE-001-PHASE-R5#M-S1` / `#M-REC`，谓词 4 正常解析。

### 4.3 T0–T5

沿用 P:266–285 / WR 第五节，只改名称：record-only 分支为 `r5-rec-<n>-<slug>`；T5 暂停 M-S1 与 M-REC。T3：每次合并后 24 小时内 reconcile，报告随下一次记录事件落库（D-1b (i)，P:610）。T4：R5 的终端分支留作如实 `live`，由下一次记录事件处理。

## 5. carried-forward 映射

[APR] 第 1 节：第 1、11–15 项 → S1；第 2–10 项 → 第 3.3 节（`延后`，原因：2 行限制与各项须独立 Decision）。[ARD] A-1..A-5 → 第 1、2、3.4 节与 S1 c1。S10 记录类核对 G-4 (3) 落库要求（AS:2880–2881）→ S1 c1。

## 6. 验证

每次推送：`tests/run.sh`（3 个解释器，CI 同）、`kos-ledger-check --size`、`--consistency --accept-proposed`；cA 起加 archive 复算；S1 R 前 `kos-plan-check --assignment-diff --step S1 --allowlist tests/fixtures/kos_plan_r5_allowlist.json --accept-proposed`（辅助）。删除前 `--branch-delete-check RES-23 --accept-proposed`（辅助，见 4.2）。合并后 `--timeliness` 与 T3 reconcile。

## 7. Entry、Exit、review、台账

### 7.1 Entry（S1）

- **E1：** Human 按 HD2-7 引用批准文本 sha256 的逐字确认（绑定本文件与 BDA-R5 的 sha256）。
- **E2：** 两条 lane 对三份批准文本的 R-a 类 review ≥ Pass with conditions，处置经 Human 确认。
- **E3：** [ARD] accepted（19:51，A-1）。
- **E4：** `origin/main` = `717d06e`；远端分支只有 `main` 与 RES-23；envelope 55009 B。任一不符即停止，报 Human。
- **E5：** RES-23 远端 head = `117f9f4…`；PR #32 `merged: true`。
- **E6：** R2A 仍 `active` / `unconsumed`，自 S10 合并起未被使用（[R2AR] R2A 使用限制）。

### 7.2 Exit

- **S1 / archive 生效（A-4）：** X1 S1 按 M-S1 合并；X2 两条 lane review ≥ Pass with conditions 且条件已按 M-03 处置；X3 首次归档在 `main`，`--closeout` / `--consistency` 复算通过，`--size` 实测记入 History；X4 RES-23 `released` 写回在 `main`；X5 T3 在 24 小时内；X6 Human 对“archive 生效”的逐字确认记入 History（REC-1）；X7 每次 merge 的 Codex 条件满足。
- **R5 整体：** 第 3.3 节各组或完成、或由 Human 明示延后；PLAN:97（每项收紧有独立 accepted Decision）；R-b 类 exit review。

### 7.3 Review

R-a（批准前，box 只读）与 S1 R（merge 前，冻结 head）均由两条 lane 独立完成，verdict 按 HD2-5；Codex 为补充，不替代 lane review。

### 7.4 人工核对清单（权威）

1. 白名单与冻结路径（`git diff --name-only`）；2. Assignment 改动限于 W5；3. rows digest（P:489 命令）；4. RES-23 / RES-24 字段与 T0；5. 指针与 evidence 的 count / res_ids / digest 手工复算；6. 既有 `archive` 批次逐字不变、无 res_id 复用；7. A-3 逐行核对；8. 删除谓词 1–6（含 4.2 替代判据）与 receipt；9. 未处置 finding 计数为零（含 Codex）。

### 7.5 台账预期

S1 合并时：RES-1 `live`；RES-2..7 保留在 `rows`；RES-8..22 归档（第 1 批）；RES-23 `released`；RES-24 `live`。REC-1 合并时：RES-24 `released`，REC-1 行 `live`。

## 8. 授权形态

见批准文本（PD-R5 + AUTH-R5）与 BDA-R5 草案。**sha 绑定顺序（无循环）：** 本文件 sha256 → 写入 BDA-R5 scope；本文件与 BDA-R5 的 sha256 → 写入批准文本；Human 只需确认批准文本的 sha256。R-a 修订任何一份后按同一顺序重算并重填。本文件不含另两份的 sha256。

## 9. 问题项（不答即按默认）

- **P-1：** 首次归档 = RES-8..22（15 行）。RES-2..7 无 `pr_ref`，按 [ARD] A-3 不可归档；这与 [APR] Q-6 “RES-2..22，21 行”的写法不同（Q-6 本身以 A-3 为准并要求逐行核对）。备选：另行修改 A-3，把 R1 时期无 `pr_ref` 的行纳入。
- **P-2：** 指针含 `res_ids`（约 +150 B，便于防复用）。备选：只存 count + digest。
- **P-3：** evidence 路径与形态如第 3.4 节 (2)。备选：放在 `docs/evidence/archives/`。
- **P-4：** schema 只加可选字段，version 不变。备选：扩展 version 改为 `"1.1"`。
- **P-5：** 有界类别计数包含已归档行。备选：不计（本阶段无实际影响）。
- **P-6：** A-3 中“被未消费 AUTH 引用”指以 `res_id` 点名或纳入 `bounded_class`；BDA-R5 的快照 digest 绑定不算引用。备选：从严解释（则须等 BDA-R5 消费后才能归档，S1 无法完成）。
- **P-7：** 首次归档在 RES-23 删除之前（峰值约 56.2 KB）；RES-23 不进第 1 批。
- **P-8：** M-S1 另需 Human 逐字 merge 确认。备选：条件满足即合并。
- **P-9：** Codex 无响应的等待上限为 60 分钟，超时停止并报 Human。
- **P-10：** 新增 R5 allowlist fixture 与 V-ARC 行。备选：只做人工核对。
- **P-11：** S1 不改 `CHANGELOG.md`（CL-FIX G-2 要求下次触及 CL 时一并替换 CL:30–31，该项属第 6 项）。
- **P-12：** AUTH-R5 只覆盖 S1 与 REC；后续各组另立 Decision + AUTH。
- **P-13：** RES-23 谓词 4 采用第 4.2 节替代判据。
- **P-14：** T3、`--timeliness`、`pr32-merged.json`、环境清单等机器输出：History 记 sha256、关键值与 box 路径，不落原 JSON（沿用 AS:2938、:2945）。
- **P-15：** 后备行用途如第 3.1 节。

## Revision log

- Rev 1（2026-10-08，Executor）：初稿，依据 [APR] 方案 A 与 Q-1..Q-10 默认、[ARD] A-1..A-5。
