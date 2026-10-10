# KOS-WORKSPACE-001 阶段 R5 phase doc（草案 Rev 6）

**性质：** 草案 Rev 6，按 R-a findings 处置 [RAD]（G-1..G-13 按默认）、Rev 2 增量复核处置 [RAD2]（H-1..H-12 按默认）、Rev 3 差异核对处置 [RAD3]（J-1..J-11 按默认）、Rev 4 差异核对处置 [RAD4]（K-1..K-7 按默认）与 Rev 5 差异核对处置 [RAD5]（L-1..L-8 按默认）修订，待两条 lane 差异核对与 Human 批准。本文件不签发、不消费任何 AUTH，不授权开分支、推送、PR、`@codex review` 评论、删除或 merge。它只经批准文本 Rev 6（`2026-10-09-2038-R5-decision-auth-draft-rev6.md`）按 sha256 绑定并随其确认生效，没有单独的确认路径（G-11）。

| 字段 | 值 |
|---|---|
| Phase doc ID | KOS-WORKSPACE-001 phase R5 |
| Target path | `docs/design/kos-workspace-001-phase-R5.md`（批准后原字节落库，S1 c1） |
| Assignment | KOS-WORKSPACE-001（lifecycle `active`，不改） |
| Based on | `main` = `717d06eb40416abd714e2a26f68cf6f0834718c8`；方案 A（[APR]，Q-1..Q-10 按默认，Human 2026-10-08 19:57 +08:00）；[RAD]（Human 2026-10-08 20:29 +08:00）；[RAD2]（Human 2026-10-08 20:59 +08:00）；[RAD3]（Human 2026-10-08 21:54 +08:00）；[RAD4]（Human 2026-10-08 22:26 +08:00）；[RAD5]（Human 2026-10-09 20:32 +08:00） |
| Drafting authority | Executor 起草；批准权在 Human Product Owner DoubleShy0N（Product Lead） |
| 拟用记录 ID | `PD-KOS-WORKSPACE-001-PHASE-R5`、`AUTH-KOS-WORKSPACE-001-R5`（`phase_execution`）、`AUTH-KOS-WORKSPACE-001-R5-BRANCH-DELETE`（`delete_task_remote_branch`）；落库 `PD-KOS-WORKSPACE-001-LEDGER-ARCHIVE`（[ARD] A-5） |

## 0. 输入

行号简称均以 `717d06e` 为准：AS = `docs/assignments/KOS-WORKSPACE-001.md`，P = `docs/design/kos-workspace-001-phase-R2.md`（`7e46d441…5b55`），WR = `ops/workspace-resources.md`，PL = `ops/planning-lifecycle.md`，KW = `scripts/kos_workspace.py`，KLC = `scripts/kos_ledger_check.py`，KPC = `scripts/kos_plan_check.py`，KC = `scripts/kos_cleanup.py`，PLAN = `docs/design/kos-workspace-001-plan.md`（`b5082ead…9b24`），D = `docs/design/kos-workspace-001-resource-ledger-lease-planning.md`（`921deb99…f0b5`）。

- **绑定输入（box human-seen，S1 c1 按原字节落库）：**
  - [APR] `2026-10-08-2000-R5-approach-draft.md`（10671 B，`d1517fc3c9e82eeb96c76da391e5d0ac2ab4f0abd29b1493fa55db29d2e6f1bb`）；
  - [ARD] `2026-10-08-1455-ledger-archive-decision-draft.md`（9624 B，`58fcbfca84d1174b44124abe317d717cdc1ca3c306a5d83a9e152db05f5c9fbb`，Human 19:51 确认）；
  - [R2AR] `2026-10-08-1600-S10-R2A-ruling-draft.md`（6633 B，`4c81c24c…dc97`，AS:2905–2909）；
  - S10 记录类核对处置（7602 B，`2117f893…c44b`，AS:2874、:2881）；
  - [RAD] `2026-10-08-2030-R5-Ra-findings-disposition.md`（15773 B，`95569139fe585b384a13e87c5acea2c8358fa92d340391f58914b7388a1d9258`，Human 20:29 确认）；
  - [RAD2] `2026-10-08-2050-R5-Rev2-rereview-disposition.md`（14016 B，`3d8ac7327ec51af29a52ba8e3fe79ef46cc3b3c7a77e004d0fca670169231720`，Human 20:59 确认；凡与 [RAD] 措辞不同处以 [RAD2] 为准）；
  - [RAD3] `2026-10-08-2150-R5-Rev3-diffcheck-disposition.md`（14576 B，`7c461eea0105077269db7190b72fa17613a91dfbcc0d533be89bb37ebdc3ea12`，Human 21:54 确认；凡与 [RAD2] 措辞不同处以 [RAD3] 为准）；
  - [RAD4] `2026-10-08-2220-R5-Rev4-diffcheck-disposition.md`（13719 B，`b4640fbbf807878fe24691cf8d1ecfd4a8a74b160877562e3ac79fdb144aada7`，Human 22:26 确认；凡与 [RAD3] 措辞不同处以 [RAD4] 为准）；
  - [RAD5] `2026-10-08-2250-R5-Rev5-diffcheck-disposition.md`（14602 B，`2acc7cd5099b244d082c17b3d5867de40df3729aadfab0358b900900d65f13dd`，Human 2026-10-09 20:32 确认；凡与 [RAD4] 措辞不同处以 [RAD5] 为准）。
- **引用但不重新落库：** [RBD] = R-b findings 处置 `2026-10-08-1450-Rb-findings-disposition.md`（`6b22bfbab27997691adf0ec9ca0806efba4fd6cd74069988d92246596bd25af1`，Human 2026-10-08 14:54 +08:00 确认；已在 `717d06e` 的 `docs/product-decisions/human-seen/`）。
- **审阅报告（box `/workspace/kos-ws-001-review/`，S1 c1 原字节落入 `docs/reviews/`）：** R-a：AR `R5-Ra-architecture.md`（31834 B，`82685293…5afb`）、QR `R5-Ra-quality.md`（38173 B，`7583ad6af53e39fb04954a744764608c331f708686e06f787da02ace60a2d5a4`）；Rev 2 增量复核：AR2 `R5-Ra-rev2-architecture.md`（31243 B，`0d748d69…0524`）、QR2 `R5-Ra-rev2-quality.md`（21245 B，`10404db7…430b`）；Rev 3 差异核对：AR3 `R5-Ra-rev3-architecture.md`（26079 B，`400c218d7c3063402d759bb28bb88009aaa19b245a1b50763b0e20017a37ed7e`）、QR3 `R5-Ra-rev3-quality.md`（19241 B，`a5e68c91…1410`）；Rev 4 差异核对：AR4 `R5-Ra-rev4-architecture.md`（25223 B，`9aafa362…0e2a`）、QR4 `R5-Ra-rev4-quality.md`（23594 B，`613226c0…3fc6`）；Rev 5 差异核对：AR5 `R5-Ra-rev5-architecture.md`（24909 B，`aca53850d54ed4ff6dd53006e3a725e704b9663c8a627c719fb47de4508a2916`）、QR5 `R5-Ra-rev5-quality.md`（28497 B，`67d9562bf91676820620a4590bf71b9db6bd2980030987c4745dc92121580e2c`）；Rev 6 差异核对报告（两份，产生后记 sha256）。AR3 与 QR 写全值（K-4）。
- **参考：** P 第 3.1、4.2、4.3、7.4 节；WR 第四、五节（WR:177–234）；PL 第五、八节。

## 1. 目标、范围、非范围

- **目标：** 按 [ARD] 实现并启用 ledger archive（A-4 生效），解除 2 行限制与 61440 停止线（[ARD]:19、:35）；在同一分支落库 R2 之后的第一次记录事件（[APR] 第 1 节第 11–15 项），删除 RES-23。
- **范围：** S1（archive 实现 + 进入阶段记录 + 首次归档 + RES-23 删除）与 REC（S1 合并后的记录事件）。第 3.3 节的后续步骤**不由本文件授权**（PLAN:97；方案 Q-2、Q-8；P-12）。
- **非范围：** 解除两项禁令（真实路径 `kos_cleanup --apply`、真实 lease / adapter 操作；AS:2788，WR 第七节）；任何 `cleanup_task_resources` 的实际执行；Kit 参考上限 65536 的修改；`core/`、`schemas/kos-record-v1.schema.json`、validator 默认、`VERSION`、tag、Release、adopter；Assignment closeout。S1 改动 KC 只为 A-2 (7)，不改变其禁令。

## 2. 大小策略

- archive 生效前沿用 [ARD]:19 原句（61440 停止线；新写回从简）。每次推送前对 `base..head` 的**每个提交**运行 `kos-ledger-check --size`，并把结果记入 History（G-11）。生效后回到 KOS3103（49152）告警加 KOS2113（65536）硬上限（[ARD] A-4）。
- **估算（QR 模拟；以 `--size` 为准；`current_phase` 写长会相应增加）：** `717d06e` 为 55009 B；c1 约 56.2 KB；**c2 约 56.3 KB（峰值）**；cA 约 15.3 KB；cW 约 16.2 KB（G-11）。机器输出原字节落库（第 3.7 节）都不进 envelope，不影响上述数值。

## 3. 工作分解

### 3.1 通用规则

- **分支：** S1 = `kos-workspace-001/r5-s1-ledger-archive`（RES-24）；record-only = `kos-workspace-001/r5-rec-<n>-<slug>`。T0：分支行在第一个推送提交中登记（WR 第五节；P:268–270）。
- **`r5-` 行预算（G-3；本 AUTH 下含 `r5-rec-*` 至多 2 行）：**

  | 行 | 用途 | 说明 |
  |---|---|---|
  | 第 1 行 | RES-24（S1） | — |
  | 第 2 行 | 依优先级：T2 回落 > S1 重做 > REC-1 | 先发生者占用 |

  - **超限后果：** 登记第 3 个 `r5-` 行会使**所有** `r5-` 行在谓词 1 失败（KW:1623–1626），RES-24 也将无法删除。
  - **停止规则：** 任何情况下不得登记第 3 个 `r5-` 行。第 2 行已被 T2 回落或重做占用时，REC-1 停止并报 Human，由新的 Decision 与新前缀的分支删除 AUTH 承载。archive 是否生效不受影响。
  - **关闭未合并的 RES-24：** 在 BDA-R5 下因 `pr_not_merged` 不可删，保持 `live`，另请 Human 授权。
- **白名单 W5（Assignment）：** envelope `extensions["kos.resource-ledger"]`（`rows`、新增 `archive`、`authorization_refs`）、`updated_at`、`current_phase`；`## Resource Ledger` 派生表（含第 3.4 节 (4) 的说明段落）；`## Current Status` 镜像；`## History` 追加。只在 S1 c1：顶层 `authorization_refs`、`extensions["kos.planning"].phase_docs` 与 `.authorization_history` 追加、`## Stage dependencies` R2 / R5 行。lifecycle 与 `authorization_action` 不改。另：`docs/evidence/KOS-WORKSPACE-001-R5-implementation.md`（新建，此后只追加）。
- **冻结路径（R5 全程零差异）：** `core/`、`schemas/kos-record-v1.schema.json`、`scripts/kos_validate.py`、`scripts/validate-kos.sh`、`VERSION`、`.github/`、`README.md`、`docs/project-adaptation.md`、`CHANGELOG.md`（P-11；已知限制见第 3.3 节）、P、PLAN、D、`templates/`、已落库的 human-seen 原文与 review 报告。KC、KPC 只在 S1 c3 按第 3.2 节的限定可改。
- **只新增（H-7）：** `docs/product-decisions/human-seen/`、`docs/reviews/`（DS、IDX 两个 append-only 文件除外）、`docs/evidence/KOS-WORKSPACE-001-R2-S10-postmerge/`、`docs/evidence/KOS-WORKSPACE-001-R5/` 只允许新增文件：`base..head` **每个提交**的 `git diff --name-status <c>^ <c>` 在这些前缀下只出现 `A`，区间 diff 只作辅助（J-5）。两个 evidence 目录只放非 `.md` 的机器输出原字节（`.json`、`.txt`、`.log`、`.tsv`），其中不得出现 `kos-record` 围栏；摘要写进 History，不放进这两个目录。
- **Codex（G-5）：**
  - PR 打开时的自动 review 只覆盖 PR 打开时的 head；PR 打开前的推送不发评论。此后每次推送（含 c2）各发一条正文恰为 `@codex review` 的评论（H-10）。
  - 判据：摘要评论表格中 Commit = 该 head 短 sha、Status Completed、完成时刻晚于请求；或者请求评论自身上的 👍，但须请求的 `created_at` 晚于该 head 的推送，且从请求到 merge 之间没有新推送（H-10）。PR 上的 👍 只作辅助。
  - 起点为请求评论的 `created_at`（自动 review 为 PR 创建时刻）。60 分钟内没有该 head 的 Completed 行即为无响应：重新请求 1 次；仍无响应则停止并报 Human（Human 可逐字豁免，记入 History）。
  - 建议只在 DS 中按 M-03 处置，不在 GitHub 回复。每次 merge 前用 GET 保存 5 个端点原文：`issues/<n>/comments`、`issues/<n>/reactions`、请求评论的 reactions、`pulls/<n>/reviews`、`pulls/<n>/comments`。文件名互不相同，按第 3.7 节落库。
- **merge 前条件（任一不满足即停止）：** 记录分层（H-2；S10 先例 AS:2939）：merge 前已存在的证据记入该 PR 最后一个提交的 History；只能在最后一个提交之后产生的证据（该提交自身的 check run ID、Codex 结果、两条 lane 对它的核对），merge 前保存在 box 并记 sha256，merge 后由下一次记录事件（S1 为 REC-1）补记，原字节落入 `docs/evidence/KOS-WORKSPACE-001-R5/`。REC-1 最后一个提交的同类证据，由此后第一次记录事件补记（新 Decision 承载的第一次记录事件，或下一阶段 Entry 的记录 PR），补记不得登记第 3 个 `r5-` 行（J-11）。条件：(1) 全部 check success 的 run ID；(2) `git diff --name-status <base>..<head>` 属于该步白名单，只新增前缀下按逐提交 `--name-status` 只有 `A`（J-5），Assignment 改动限于 W5；(3) 冻结路径零差异；(4) 本步 V 行（第 3.5 节）通过；(5) 未处置 finding 计数为零（M-03，含 Codex 建议）；(6) Codex 条件按上文满足；(7) `base..head` 每个提交的 `--size`；(8) 本 PR 的机器输出已按第 3.7 节落库；(9) 分支处理按 T1，不带 `--delete-branch`。
- **权威依据：** 记录为 `"1.0-proposed"`，§7.4 人工核对为权威，工具输出（`--accept-proposed`）为辅助（P:247–250；D-14 (a)）。二者不一致即停止，唯一例外是第 4.2 节写定的 RES-23 谓词 4 形态。
- **revert：** 需另行写明的授权。

### 3.2 子步骤表

| S | 内容 | 文件（另加 W5） | Entry | 授权 | merge / 分支 |
|---|---|---|---|---|---|
| S1 c1 | **进入阶段记录：** 本文件、PD-R5、AUTH-R5、BDA-R5、`PD-KOS-WORKSPACE-001-LEDGER-ARCHIVE` 落库。**次序（G-1）：** AUTH-R5 文件与顶层切换同时或更早，R2A 的 `consumed` 不早于切换；三者在同一提交，c1 之前不推送中间提交。`kos.resource-ledger.authorization_refs` → BDA-R5；RES-23 `pr_ref` 补齐 head `117f9f487934cfecf98c9cab1bfedd4c0b2f37d9`、merge `717d06eb40416abd714e2a26f68cf6f0834718c8`；RES-24 登记 `live`，**不写** `pr_ref` 键（`{"number": null}` 会报 KOS3403 并 exit 2；J-7）；Stage dependencies 与 `kos.planning`；原字节落库：human-seen（[APR]、[ARD]、[R2AR]、S10 处置、[RAD]、[RAD2]、[RAD3]、[RAD4]、[RAD5]、R5 Rev 1–6 共 18 份文本、Rev 2–6 五份 change map）；`docs/reviews/`（S10 记录类核对 AR / QR、R5 R-a AR / QR、Rev 2 增量复核 AR2 / QR2、Rev 3 差异核对 AR3 / QR3、Rev 4 差异核对 AR4 / QR4、Rev 5 差异核对 AR5 / QR5、Rev 6 差异核对两份）；第 3.7 节 S10 机器输出；DS“§6 追加 18”（S10 记录类核对）与“§6 追加 19”（R5 各轮：R-a 27 个 ID、Rev 2 增量复核 17 个 ID、Rev 3 差异核对 10 个 ID、Rev 4 差异核对 7 个 ID、Rev 5 差异核对 5 个 ID，关闭记录引用上述报告的 sha256，H-8；并记 J-9 的 AS:2942 更正与 K-4 的报告 sha 简写勘误（PH Rev 2:24、Rev 3:26、Rev 4:27）；并记 L-6：[RAD4]:23 的“`diff -U3` … 31 个 hunk”应为 `diff -U0` 31 个改动块（`-U3` 为 15）；并记 L-5 已知限制：KPC fast path（KPC:422–428）对存在 kos-record 围栏但提取失败的 `.md` 失败开放，R5 S1 不改该判定（R5Ra5-Q-351））、IDX；Codex 事实（[APR] 第 15 项）。**V-TPL-1 修正（G-1）：** 负向对照与 KOS2293 对照的对象改为从 Assignment envelope 读出的顶层 `authorization_refs` 所指 AUTH；KOS2293 的 as-of 改为该 AUTH 的 `expires_at` + 1 年；允许一个读取顶层 ref 的小 helper（glob 限于 `KOS-WORKSPACE-001-*.md`）与相应 docstring（H-3）；附变异证明 | `docs/design/kos-workspace-001-phase-R5.md`；`docs/product-decisions/KOS-WORKSPACE-001-phase-R5-approval.md`、`…/KOS-WORKSPACE-001-LEDGER-ARCHIVE.md`；`docs/authorizations/KOS-WORKSPACE-001-R5.md`、`…-R5-branch-delete.md`、`…-R2.md`（仅 PL 第五节消费字段）；`docs/product-decisions/human-seen/`（新文件）；`docs/reviews/`（新文件；DS `KOS-WORKSPACE-001-R1-disposition.md` 与 IDX `KOS-WORKSPACE-001-R1-review-index.md` 只追加）；`docs/evidence/KOS-WORKSPACE-001-R2-S10-postmerge/`（新文件）；`tests/test_kos_templates_scratch.py`（只限上述对照对象、as-of、helper 与 docstring） | E1–E6 | AUTH-R5 | 不单独 merge |
| S1 c2 | RES-24 `pr_ref` 写入整数 `number`（开 PR 后；其余键在 T2 写回时补齐；J-7） | W5 | c1 已推送 | AUTH-R5 | — |
| S1 c3.. | **archive 实现**（第 3.4 节） | `scripts/kos_workspace.py`；`scripts/kos_ledger_check.py`；`scripts/kos_cleanup.py`、`scripts/kos_plan_check.py`（**只限**第 3.4 节 (6) 所列：经 KW 共享函数取得 Profile 上限，传给 `record_envelope_text` 与 `load_records_checked` 的调用，为此给所列函数加可选关键字参数 `limits=None`，以及该节所列的新增行：KPC `self.limits`、KC `Cleanup.__init__` 中取得上限的一处调用与 `execute()` 开头的 `fatal` 检查；P-25；H-3、H-4、H-5；J-2）；`schemas/kos-resource-ledger-v1.schema.json`（只加 `archive`）；`tests/test_kos_ledger_archive.py`（新）；`tests/fixtures/kos_ledger_archive_*.json`（新）；`tests/test_kos_cleanup.py`、`tests/test_kos_plan_check.py`、`tests/fixtures/kos_workspace_vrows.json`（只追加）；`tests/fixtures/kos_plan_r5_allowlist.json`（新，内容等于第 3.6 节）；`ops/workspace-resources.md`（新增 archive 小节）；`ops/contract-registry.md`（只追加） | c2 | AUTH-R5 | — |
| S1 cA | **首次归档：** RES-8..22 移出 `rows`，写 `archive` 第 1 批与 evidence 记录。推送前先做 A-2 (5) 检查与 A-3 逐行核对；任何一行不合格即整批停止，不做部分归档（G-11） | W5；`docs/evidence/KOS-WORKSPACE-001-ledger-archive-001.md`（新） | 实现提交 check 全绿 | AUTH-R5 | — |
| S1 R | 冻结 head H 上两条 lane 独立 review（A-4 (ii)）与 Codex；修复在同一 PR；处置经 Human 按 sha 确认后落 DS | `docs/reviews/`；修复限于 c3.. 的文件 | cA 推送 | AUTH-R5 | — |
| S1 cW | 两条 lane 先给出记录类核对的时间预算，并已在 H 上实测 RES-23 删除检查且与第 4.2 节形态一致（J-4）→ Human 逐字 merge 确认（G-4，见 4.1）→ 删除 RES-23（4.2）→ 写回 cW（parent = H，只改 W5 与 R5 evidence 新文件：RES-23 行字段、receipt、reconcile 与 `--size` / 复算输出、History 追加；cW 的 History 只记 cW 之前已有的证据：H 上的 run ID、Codex、lane 结论，以及对 cW 内容本地运行的 `--size` 与 `--closeout` / `--consistency` archive 复算）→ 两条 lane 对 cW 的记录类核对（向 Human 报告，box 报告记 sha256）→ cW 全绿、Codex 对 cW 满足（证据存 box，H-2） | W5；`docs/evidence/KOS-WORKSPACE-001-R5/`（新文件） | S1 R 处置已确认 | BDA-R5；merge：`#M-S1` | squash，`--match-head-commit` cW，不带 `--delete-branch`；RES-24 保持 `live` |
| 生效 | S1 合并后在 box 上：T3 reconcile；核对 squash tree = cW tree；`main` 上 archive 复算（X3 定义）与 `--size`；Human 在聊天中逐字确认“archive 生效”，生效以该确认时刻为准（G-3） | 无仓库写入 | S1 合并 | — | — |
| REC-1 | 落库：T3 报告、生效确认原话（D-9 (a)）、`main` 上的复算与 `--size`、机器输出；补记 cW 自身的 check run ID、Codex 结果与两条 lane 对 cW 的核对（原字节入 R5 evidence，H-2）；删除 RES-24 并写回。只用 `r5-` 预算第 2 行；第 2 行已被占用时按第 3.1 节停止规则报 Human，补记随新 Decision 承载的第一次记录事件落库，不登记第 3 个 `r5-` 行。REC-1 自身最后一个提交的证据按第 3.1 节记录分层补记（J-11） | W5；`docs/evidence/KOS-WORKSPACE-001-R5/` | 生效已确认；`r5-` 第 2 行未被占用 | AUTH-R5；BDA-R5；merge：`#M-REC` | 分支留 `live`。它作为第 2 个 `r5-` 行，只能由自身分支不在 `r5-` 前缀下的记录事件按 BDA-R5 删除（G-3） |

### 3.3 后续步骤（不在本文件授权内）

Entry：archive 已生效（Human 确认已入 History）+ 该组的 accepted Decision 与 AUTH（P-12）。解除任一禁令另立 Decision + AUTH（方案 Q-8）。

- [APR] 第 2、7、8 项：R2F1-01 / 02 / 03、R2S9-05 工具侧、evidence-hold 流程。
- [APR] 第 3、9 项：Profile 字段与 binding kind、schema minor、validator advisory。
- [APR] 第 4 项：R2F2-01 fast path。
- [APR] 第 5 项，逐项（G-9）：FIX2-Q-02 存活变异 KPC:620（P3 反向迁移）、KLC:933、KLC:753、KW:1825（W2 / A4）；QK14 定性；L3 / P2 / P5 冗余；反向迁移负向测试（AS:2783）；P7 / A1（`active → revoked`，AS:2793）；A4 对拍用例（R2Rb-07，AS:2794）（H-9）。W3 / A5（KW:1848）已并入 S1 的 V-ARC-11。
- [APR] 第 6 项：WR 第七节 11 处过时措辞（AS:2785–2786）；S10-Q-01（并入 WR:314，AS:2866）；R2S7-05（AS:2288）；CHANGELOG（CL:30–31 替换，并补 archive 条目）。**已知限制：** 在此项完成前 CL 不提 archive（G-12，记入 History）。
- [APR] 第 10 项：D-7（逐字 D-7 确认并引用 PR2-2，AS:2799）。
- RES-2..7（R1 时期缺 `pr_ref` 的已释放行，7726 B）是否另立 Decision 修改 [ARD] A-3（G-12）。
- R5Ra5-Q-351（L-5）：fast path 对存在 kos-record 围栏但提取失败的 `.md` 改为 `unreadable`（失败关闭），另立 Decision + AUTH。不由本文件授权。

### 3.4 archive 设计（[ARD] A-2 要求本文件定案）

1. **指针（P-2）：** `extensions["kos.resource-ledger"].archive` 为 append-only 数组，每批 `{"seq", "count", "res_ids", "rows_sha256", "evidence_ref", "archived_at"}`。`rows_sha256` 的算法：该批原行按 `res_id` **字符串字典序**排序（`"RES-10"` 在 `"RES-8"` 之前），再 `json.dumps(sort_keys=True, separators=(",",":"), ensure_ascii=False)`，取 UTF-8 的 SHA-256；与 P:489 同一算法（G-10 (f)）。已归档的 `res_id` 不得再出现在 `rows`，也不得复用；不得反归档。
2. **evidence 记录（P-3）：** `docs/evidence/KOS-WORKSPACE-001-ledger-archive-<seq 三位>.md`。内容为小 envelope（`record_type: evidence`，绑定 `rows_sha256`），正文一个 `json` 围栏原字节保存原行 JSON；只增不改。
3. **复算与通过（A-2 (3)；G-10 (a)(b)）：**
   - KLC 新增 archive 复算：`--consistency` 与 `--closeout` 逐批读 evidence，核对 `count`、`res_ids`、digest、A-3 条件与 A-2 (5)，不一致或文件不可读即 fail-closed。另加 `--archive-base <ref>`：核对既有批次逐字不变、`res_id` 不复用（append-only 的工具落点）。
   - **“通过”的定义（按模式，H-9）：** archive 新诊断码为零，且 `--closeout` 其余诊断恰为已知 `live` 行的 KOS3101 `row_not_terminal`（cW 与 S1 合并后为 RES-1、RES-24；REC-1 合并后为 RES-1 与 REC 行）加 3 条 KOS3418；`--consistency` 其余诊断恰为 3 条 KOS3418。
4. **显示（A-2 (4)；G-10 (d)）：** `## Resource Ledger` 表之后空一行，写一段说明（不是表格行，避开 KLC:413–427 的解析）：“已归档：第 n 批 RES-…（k 行），见 <evidence_ref>，digest <前 8 位>…<后 4 位>”。
5. **A-2 (5)（G-11）：** archive 复算检查是否存在 `action: cleanup_task_resources`、未消费、绑定当前快照的 AUTH，存在即失败。cA 推送前运行；§7.4 第 7 项逐一列出核对过的未消费 AUTH。
6. **上限（A-2 (6)(7)；G-2；P-25）：**
   - KW 加共享函数 `profile_limits(profile: Mapping | None)`：对已加载的 Profile 求值，取 `record_envelopes.limits` 中属于 `DEFAULT_LIMITS` 的整数键（与 KLC:163–166 同一取法）；`None` → `{}`（H-5）。
   - KW 加共享函数 `read_profile(project_root)`，供 KC 使用（KC 没有 `--profile`，参数见 KC:1145–1163）：读 `<project_root>/.kos/project.json`；不存在 → `None`；存在但不可读或不是 JSON 对象 → `observation_input_invalid` 并 fail-closed，不静默回落（H-5）。KPC、KLC 传入各自已加载的 `ctx.profile`（Profile 由 KPC:166、KLC:131 加载），保留 `--profile` 的覆盖。
   - `record_envelope_text(text, limits=None)` 透传给 `extract_kos_record`（KW:1837 合并默认值）。
   - 传入同一个上限对象的调用（H-3、H-4）：`record_envelope_text` 的全部调用（KC:544、:587、:1129；KPC:110、:422、:539 ×2、:637 ×2；KLC:118，共 8 行 10 次）；`load_records_checked`（KC:519、:549；KPC:170；KLC:135 已传）；KPC:173 `record_files`；KLC:618 `extract_kos_record` 及其上游 `envelope_from_text` 的调用 KLC:511、:638（后者经 `ledger_rows_at` 的调用 :688、:729、:730、:753、:760）；以及 KC:1049（`execute` → `kw_record_path`，传 `limits=self.limits`）、KPC:702（`mode_assignment_diff` → `auth_lifecycle_change`，传 `ctx.limits`）、KLC:139（`Context.__init__` → `find_record_file`，传 `self.limits()`；Profile 已于 :131 加载）（K-2）。KLC:543 `--size` 保留其特殊上限（J-2）。
   - 允许的改动，除此之外不改动（J-2；`None` 一律回落 `DEFAULT_LIMITS`）：
     - **KPC：** `Context.__init__`（KPC:161–173）新增一行 `self.limits = kw.profile_limits(self.profile)`，在 :170（`load_records_checked`）与 :173（`record_files`）传入；`mode_fast_path`、`check_assignment` 从 `ctx.limits` 取值或加 `limits=None`；`record_files`、`auth_lifecycle_change` 加 `limits=None`。
     - **KC：** 只在 `Cleanup.__init__`（KC:479）新增一处 `kw.read_profile(Path(options.project_root))` 与 `kw.profile_limits(...)` 调用，结果存为 `self.limits`，诊断经 `self.add` 加入；`execute()`（KC:1021）开头、任何 git 或主机动作之前（KC:1024 起），新增一处检查：`fatal` 为真即停止；`load_working_tree`、`load_at_commit`、`check_snapshot` 从 `self.limits` 取值或加 `limits=None` 经参数接收；`kw_record_path`（模块级，KC:1119）只经 `limits=None` 参数接收，KC:1049 传 `limits=self.limits`（L-8）。
     - **KLC：** `Context.limits()`（KLC:163–166）改为返回 `kw.profile_limits(self.profile)`（行为等价）；`find_record_file`、`envelope_from_text`、`ledger_rows_at` 加 `limits=None`；`envelope_from_text` 的大小检查（:615）改用所传上限的 `max_document_bytes`，即 Profile 值；`mode_digest`（:511）、`mode_registration`（:688、:729、:730）、`branch_rewrites`（:753、:760）传入 `ctx.limits()`。
   - 无 Profile 时回落 KW:1753 的 `DEFAULT_LIMITS`（`max_envelope_bytes` 65536 / `max_json_depth` 24，`max_document_bytes` 1048576；不改；K-1）。
7. **schema（A-2 (8)；P-4）：** `schemas/kos-resource-ledger-v1.schema.json` 加可选 `archive`（additive，`additionalProperties: false` 保持）；扩展 version 不变，`"1.0-proposed"` 读路径同样接受。
8. **有界类别计数（P-5；G-10 (e)）：** KLC 校验 evidence digest 后，把已归档行作为额外成员传给 `evaluate_branch_delete`，谓词 1 的类别计数包含它们（KW:1619–1628）。
9. **可归档行（A-3；P-1、P-6；G-11）：** 须同时满足：`released`；写回已在 `main`；`pr_ref` 四键齐全；不被未消费 AUTH 以 `res_id` 点名或纳入其 `bounded_class`；不被**M-03 下仍为 open** 的 finding 引用。RES-1、RES-23、RES-24 不归档。
10. **命名区分（G-12）：** WR 新小节写明 envelope 级 `archive`（本机制）与行级 `archive_ref`（WR:66，evidence-hold 归档）语义不同。

### 3.5 V-ARC 行（G-9；token 暂定，码号在 c3 登记于 `ops/contract-registry.md`）

所有用例在 `tests/test_kos_ledger_archive.py` 中（测试名为 `test_v_arc_NN_*`，docstring 以 V 行 ID 开头，供 V-COV-1 核对），fixture 为 `tests/fixtures/kos_ledger_archive_*.json`，使用临时目录。**命令简写（J-10）：** 本节与第 6 节的 `kos-ledger-check …` / `kos-plan-check …`，以及只写选项的行，一律指 `python3 -B scripts/kos_ledger_check.py KOS-WORKSPACE-001 --records-root docs …` / `python3 -B scripts/kos_plan_check.py KOS-WORKSPACE-001 --records-root docs …`（KLC:983–984、KPC:736–737），执行与留存时写全。每个新增断言附变异证明：变异在实现前的提交上存活、在 S1 head 上被杀死，原文落入 `docs/evidence/KOS-WORKSPACE-001-R5/`。

| V 行 | 用例 | 命令 / 测试 | 预期 |
|---|---|---|---|
| V-ARC-1 | schema 接受 `archive`、拒绝未知键 | `test_v_arc_01_schema`：`kw` 的 schema 校验 | 通过 / 失败 |
| V-ARC-2 | digest 算法：第 1 批 RES-8..22（`717d06e` 原行） | `test_v_arc_02_digest` | 字符串序 = `e3f8ba4d5e69403d8155efa33b0cf74c56aaf4dc6ddf9c072bb737934d19868a`；负对照：数值序 `e9c5dc5ad37e41bfc4c43ddb7b4feb25719505313bffc63d147c8864e2f59cab` 不得被接受 |
| V-ARC-3 | 篡改 count / res_ids / digest | `kos-ledger-check --consistency --accept-proposed` | exit 1，`archive_digest_mismatch` |
| V-ARC-4 | evidence 缺失或不可读 | 同上 | exit 1，`archive_evidence_unreadable` |
| V-ARC-5 | 已归档 `res_id` 重现于 `rows` 或被复用 | 同上 | exit 1，`archive_res_id_reused` |
| V-ARC-6 | 反归档或既有批次被改 | `--consistency --archive-base <ref>` | exit 1，`archive_not_append_only` |
| V-ARC-7 | A-3 负向：`live` 行、缺 `pr_ref` 键、被未消费 AUTH 点名或纳入类别、被 open finding 引用 | `--consistency` | exit 1，`archive_row_ineligible` |
| V-ARC-8 | 存在绑定当前快照的未消费 cleanup AUTH | `--consistency` | exit 1，`archive_blocked_by_cleanup_auth` |
| V-ARC-9 | 类别计数包含已归档行 | `--branch-delete-check <res_id> --accept-proposed` | 谓词 1 `row_outside_snapshot_or_bounds` |
| V-ARC-10 | 上限传递（H-5、H-9、J-3、K-1、K-2、L-1、L-2、L-3）：(a) 结构测试——AST 扫描 KC / KPC / KLC，接受两种形式之一：调用处显式传 `limits=`，或被调函数内部从 `ctx.limits()` / `ctx.limits` / `self.limits` 取值（按 J-2）：(i) `record_envelope_text(`、`load_records_checked(`、`extract_kos_record(` 的每次调用都带 `limits=`，其值为参数名 `limits`、`self.limits`、`ctx.limits`、`ctx.limits()`，以及 KLC `Context` 方法内的 `self.limits()`（KLC:135、:139；L-3）；(ii) 第 3.4 节 (6) 所列经参数接收上限的函数，每次调用都带 `limits=`；从 `ctx` / `self` 取值的函数（KPC `mode_fast_path`、`check_assignment`；KC 4 个函数中采用该路径者），调用处不要求 `limits=`，但其内部对 (i) 中函数的调用须满足 (i)；(iii) 任何调用都不得写 `limits=None` 字面值；KLC:543 `--size` 的上限值特殊，只查关键字存在；(b) Profile 上限生效、无 Profile 为 `max_envelope_bytes` 65536 / `max_json_depth` 24；(c) KPC / KLC `--profile <路径>` 覆盖默认路径；(d) Profile 存在但不可读；(e1)(e2) 行为测试改为函数层逐条断言（直接调用该入口的函数，上限按 J-2 路径传入；L-1）。fixture Profile 为完整 project-profile-v2，测试写入 `<临时目录>/.kos/project.json`，并断言 `kw.schema_errors(<schema>, profile) == []`（L-2）。文件为 `tests/fixtures/kos_ledger_archive_profile_e1.json` 与 `tests/fixtures/kos_ledger_archive_profile_e2.json`（在既有 glob 内，白名单不改）。e1 / e2 的对象见本节入口表之后的原文；e2 只把 `max_document_bytes` 改为 4096、`max_envelope_bytes` 改为 65536，其余键等于 `DEFAULT_LIMITS`（KW:1753）。“只有该键偏离默认值”。只有目标记录 envelope ≥ 1024 B、文档 ≥ 8192 B（(e2)），其余 fixture 记录 envelope < 512 B、文档 < 4096 B。调用处的关键字由 (a) 覆盖。(e2) 的“无 Profile 接受”对照保留。每行附变异证明（去掉该入口内部的上限传递后断言失败）。第 4、5 行合为 [RAD3] 所列“KPC records / files”一条，入口总数仍为 10。`docs_only_paths` 内的 fast path 不作“拒绝”断言（L-5）。预期见本节 V-ARC-10 入口表 | `test_v_arc_10_*` | (a) 无遗漏；(b)(c) 按所给上限判定；(d) `observation_input_invalid`，非零退出；(e1)(e2) 按入口表逐条断言，无 Profile 对照按该表“对照”列接受 |
| V-ARC-11 | W3 / A5 边界（KW:1848）：恰为上限通过，上限 + 1 失败；默认上限与 Profile 上限各测一次 | `test_v_arc_11_boundary` | 通过 / `None` |
| V-ARC-12 | 第 3.4 节 (3) 的“通过”定义（按模式） | `--closeout` / `--consistency` | archive 码为零，其余恰为所列已知项 |
| V-ARC-13 | `--timeliness` 事件含 archive evidence 中原行的删除与写回 | `kos-ledger-check --timeliness --events <json>` | 不省略事件 |
| V-ARC-14 | RES-23 被接受形态锁定（J-4、K-3）：fixture 为单个文件 `tests/fixtures/kos_ledger_archive_res23_c2.json`（在白名单 glob `tests/fixtures/kos_ledger_archive_*.json` 内），内容为 `{"records": {"<相对路径>": "<原文>", …}, "observations": {…}}`：`records` 为 c3 父提交（c2）上 `--records-root docs` 读到的全部记录文件原文，`observations` 为第 4.2 节所列 GET 观测；测试把它写入临时目录后运行，不读工作树。`--as-of` 固定为 2026-10-09T12:00:00+08:00，早于 BDA-R5（2026-12-31T23:59:59+08:00）与 AUTH-R5（2027-03-31T23:59:59+08:00）的过期时刻（KW:1465 只按过期判断，不比较 `issued_at`）。锁住“c3 不在成功路径上新增诊断”；H 上的实测（J-4）仍是 merge 前置条件，不由本测试替代。fixture 不含 `.kos/project.json`；日后加入 Profile 时同步更新 fixture（L-4） | `test_v_arc_14_res23_form`：`python3 -B scripts/kos_ledger_check.py KOS-WORKSPACE-001 --branch-delete-check RES-23 --records-root docs --project-root <临时目录> --observations <临时目录>/observations.json --as-of 2026-10-09T12:00:00+08:00 --accept-proposed`（`<临时目录>` 为测试新建的绝对路径，`observations.json` 由 fixture 的 `observations` 写出；L-4） | 谓词 1、2、3、5、6 `pass`，谓词 4 `unknown` / `merge_authorization_unresolved`；`tool_result.diagnostics` 恰为第 4.2 节的 4 条；exit 2 |


**V-ARC-10 入口表（L-1；函数层）。** 第 4、5 行合为 [RAD3] 所列“KPC records / files”一条，入口总数仍为 10。`docs_only_paths` 内的 fast path 不作“拒绝”断言（L-5）。

| # | 入口（函数层调用） | 对照（无 Profile） | (e1) `max_envelope_bytes` 512 | (e2) `max_document_bytes` 4096 |
|---|---|---|---|---|
| 1 | KC `Cleanup.load_working_tree()`（KC:519） | 含目标记录，无诊断 | 不含；`record_unreadable`，消息含 KOS2113 | 不含；`record_unreadable`，消息含 KOS2108 |
| 2 | KC `Cleanup.load_at_commit(<c>)`（KC:544、:549；临时 git 仓库） | 含目标，`blobs` 含其 ID | 不含，`blobs` 不含；`record_unreadable` 含 KOS2113 | 不含；`record_unreadable` 含 KOS2108 |
| 3 | KC `kw_record_path(root, roots, id, limits=…)`（KC:1129） | 返回路径 | `None` | 不适用 |
| 4 | KPC `Context(args)` 的 `ctx.records`（KPC:170） | 含目标 | 不含；`record_unreadable` 含 KOS2113 | 不含；`record_unreadable` 含 KOS2108 |
| 5 | KPC `record_files(root, roots, limits=…)`（KPC:173→:110） | 含目标 ID | 不含 | 不适用 |
| 6 | KPC `mode_fast_path(ctx, as_of)`（KPC:422），目标 decision 记录在 `notes/decision.md`（`docs_only_paths` 之外） | verdict `authority_bearing_record` | verdict `outside_docs_only_paths` | 不适用 |
| 7 | KPC `check_assignment(…)`（KPC:539） | 无 `record_unreadable` | `record_unreadable`“kos-record envelope not readable at base or head” | 不适用 |
| 8 | KPC `auth_lifecycle_change(before, after, limits=…)`（KPC:637），只改 consumption 的合法 AUTH 对 | `None` | “not an authorization record at base and head” | 不适用 |
| 9 | KLC `find_record_file(root, roots, id, limits=…)`（KLC:118） | 返回路径 | `None` | 不适用 |
| 10 | KLC `envelope_from_text(text, label, limits=…)`（:615、:618；`mode_digest --at-commit` 经 :511） | `(envelope, [])` | `(None, ["KOS2113"])` | `(None, ["KOS2108"])` |
| 11 | KLC `ledger_rows_at(git_dir, rev, path, limits=…)`（:638） | rows 字典 | `None` | `None` |

**e1 Profile 原文（L-2）**，文件 `tests/fixtures/kos_ledger_archive_profile_e1.json`，测试写入 `<临时目录>/.kos/project.json`：

```json
{"version": 2, "project": {"name": "kos-ledger-archive-fixture", "repository": "github.com/shchnk1103/kos-agent-kit"}, "record_envelopes": {"mode": "advisory", "supported_schema": {"major": 1, "minor": 0}, "record_roots": ["docs"], "include": [], "exclude": [], "legacy_yaml_policy": "absent", "intra_record_mirrors": "required", "cross_document_mirrors": "off", "limits": {"max_files": 5000, "max_records": 1000, "max_document_bytes": 1048576, "max_envelope_bytes": 512, "max_json_depth": 24}}, "claims": [], "environments": [], "gate_policies": [], "legacy_exemptions": [], "extensions": {"kos.planning": {"version": "1.0", "docs_only_paths": ["docs/guides/", "README.md", "docs/notes/*.md"]}}}
```

e2 文件 `tests/fixtures/kos_ledger_archive_profile_e2.json` 只把 `max_document_bytes` 改为 4096、`max_envelope_bytes` 改为 65536。两者都断言 `kw.schema_errors(<schema>, profile) == []`。

### 3.6 R5 allowlist 内容（G-10 (c)；Human 确认本文件即锁定；c3 的 fixture 须与之语义相同）

```json
{"version": 1, "source": {"phase_doc": "docs/design/kos-workspace-001-phase-R5.md", "sections": ["3.1", "3.2", "3.6"]},
 "w": {"assignment_path": "docs/assignments/KOS-WORKSPACE-001.md", "evidence_path": "docs/evidence/KOS-WORKSPACE-001-R5-implementation.md",
       "envelope_fields": ["extensions.kos.resource-ledger", "updated_at", "current_phase"],
       "sections": ["## Resource Ledger", "## Current Status", "## History"], "append_only_sections": ["## History"],
       "append_only_paths": ["docs/evidence/KOS-WORKSPACE-001-R5-implementation.md", "docs/reviews/KOS-WORKSPACE-001-R1-review-index.md", "docs/reviews/KOS-WORKSPACE-001-R1-disposition.md"]},
 "steps": {
  "S1": {"paths": ["docs/design/kos-workspace-001-phase-R5.md", "docs/product-decisions/KOS-WORKSPACE-001-phase-R5-approval.md", "docs/product-decisions/KOS-WORKSPACE-001-LEDGER-ARCHIVE.md", "docs/authorizations/KOS-WORKSPACE-001-R5.md", "docs/authorizations/KOS-WORKSPACE-001-R5-branch-delete.md", "docs/authorizations/KOS-WORKSPACE-001-R2.md", "docs/product-decisions/human-seen/", "docs/reviews/", "docs/evidence/KOS-WORKSPACE-001-R2-S10-postmerge/", "docs/evidence/KOS-WORKSPACE-001-R5/", "docs/evidence/KOS-WORKSPACE-001-ledger-archive-001.md", "scripts/kos_workspace.py", "scripts/kos_ledger_check.py", "scripts/kos_cleanup.py", "scripts/kos_plan_check.py", "schemas/kos-resource-ledger-v1.schema.json", "tests/test_kos_ledger_archive.py", "tests/fixtures/kos_ledger_archive_*.json", "tests/test_kos_cleanup.py", "tests/test_kos_plan_check.py", "tests/test_kos_templates_scratch.py", "tests/fixtures/kos_workspace_vrows.json", "tests/fixtures/kos_plan_r5_allowlist.json", "ops/workspace-resources.md", "ops/contract-registry.md"],
         "envelope_fields": ["authorization_refs", "extensions.kos.planning"], "sections": ["## Stage dependencies"], "lifecycle": []},
  "S-REC": {"paths": ["docs/evidence/KOS-WORKSPACE-001-R5/"], "envelope_fields": [], "lifecycle": []}}}
```

allowlist 只到 step 粒度，前缀模式放行修改与删除（KW:2153–2161）。“只在 c1”的字段（顶层 `authorization_refs`、`kos.planning`、Stage dependencies）、KC / KPC / 测试文件的改动限定，以及第 3.1 节“只新增”规则，由 §7.4 第 1、2、12 项逐提交核对。

### 3.7 机器输出原字节落库（G-8）

- **S10 合并后（S1 c1 → `docs/evidence/KOS-WORKSPACE-001-R2-S10-postmerge/`，`cmp` 与 sha256 核对；源为 box `/workspace/kw001/s10-work/`）：** 共 17 个文件，295118 B（H-6）。

  | 文件 | B | sha256 |
  |---|---|---|
  | `post/reconcile-T3-pr32-run1.json` | 10430 | `f460cef4…4308` |
  | `post/reconcile-T3.log` | 226 | `0aa5b24e…6d95` |
  | `post/timeliness-postmerge-run1.json` | 7630 | `105eabaa…7fdee` |
  | `post/events-postmerge-run1.json` | 5703 | `fb18087b…25a8` |
  | `post/pr32-merged.json` | 322 | `5018b02f…0a` |
  | `post/cr-main-717d06e….json` | 6190 | `0e2e250b…8bab` |
  | `post/main-runs.tsv` | 88 | `e21383da…d7bf` |
  | `post/ls-remote-post.txt` | 3017 | `0508f443…836f` |
  | `env/env-check-premerge.log` | 11800 | `a175fb9f…2b40` |
  | `c3/assignment-diff-c3.txt` | 5195 | `ea0d5e54…6743` |
  | `get/cr-117f9f487934cfecf98c9cab1bfedd4c0b2f37d9.json` | 13528 | `93a791e1…a8d8` |
  | `get/runs-117f9f487934cfecf98c9cab1bfedd4c0b2f37d9.tsv` | 91 | `dc4b1dfd…d3eb` |
  | `tests-c3post-3.10.log` | 65909 | `b8ca3907…fa72` |
  | `tests-c3post-3.12.log` | 82495 | `3530f2c9…f5be` |
  | `tests-c3post-3.13.log` | 82494 | `c82cdf10…c48d` |
  | `post/reconcile-T3-pr32-run1.err` | 0 | `e3b0c442…b855` |
  | `post/timeliness-postmerge-run1.err` | 0 | `e3b0c442…b855` |

  `env/env-check-c3.log`（12235924 B，`e57fa757…1e85`）不落库，History 只记 sha256、字节数与摘要（大小例外）。History 另写明（H-6）：`tests-c3post-<v>.log` 即 AS:2942 所称的 `tests-c3-<v>.log`（J-9）；`assignment-diff-c3.txt` 中的 `"head": "HEAD"` 在运行时（16:02:23）为 `117f9f4`，依据是该提交时刻 16:02:19（`pulls/32/commits`），PR #32 共 4 个提交、其后无提交；两个 `.err` 为空，表示 stderr 为空。
- **R5 自身（`docs/evidence/KOS-WORKSPACE-001-R5/`，文件名互不相同）：** `--size`、复算、`--timeliness` 与事件文件、reconcile、receipt、PR / 分支 GET（第 4.2 节）、Codex 5 端点 GET、变异证明、测试日志（原字节，不放摘要）、RES-23 删除检查的两条 lane 实测输出（c1 与 H 各一次，第 4.2 节）。History 记路径与 sha256（H-7）。

## 4. 守卫与分支删除

### 4.1 merge 条款（由 PD-R5 授予，逐条可撤回）

- **M-S1（G-4；H-2）：** S1 PR squash-merge。须同时满足：第 3.1 节 merge 前条件（按其记录分层）；RES-23 写回在该 PR；两条 lane 已向 Human 报告对 cW 的记录类核对（box 报告 sha256），cW CI 全绿，Codex 条件对 cW 满足（这三项证据由 REC-1 补记，不要求已记入 History）；Human 的逐字 merge 确认。该确认写明 review 后的 head H，并授权“parent 为 H、H..cW 只改 W5 与 R5 evidence 新文件的写回提交 cW，CI 全绿且其后无其他提交时，以 `--match-head-commit` cW 合并”（S10 先例，AS:2874）。核对方式为 §7.4 与 `git diff --name-status H..cW`，并逐提交核对（R5 evidence 前缀下只有 `A`；J-5）。Human 作出该确认之前，两条 lane 须已在 H 上实测 RES-23 删除检查，且与第 4.2 节形态一致（J-4）。
- **M-REC：** `r5-rec-<n>-<slug>` PR，只改 W5 与 `docs/evidence/KOS-WORKSPACE-001-R5/`（只新增、非 `.md`），第 3.1 节条件全部满足后 squash-merge。
- T5 破限时两条同时暂停；revert 与任何 `--delete-branch` 不在条款内。

### 4.2 `delete_task_remote_branch`

沿用 WR 第四节与 P 第 4.2 节：谓词 1–6、403 ruleset 规则、11 个固定下限 exclusions、receipt、删除后 activity API `before` 核对。

- **RES-23（BDA-R5 `res_id_whitelist`；P-13；G-6）：**
  - **对象：** ref `kos-workspace-001/r2-s10-closeout`，远端 head 须为 `117f9f4…`。
  - **谓词 1：** “在快照内”以 `717d06e` 快照核对（rows digest `3d04c999e2c7cb8530895ee0d672ee42aa40c0f9a06f2fa76c15be52abd27405`，P:489）；c1 的 `pr_ref` 补齐不视为越出快照。
  - **工具输出的唯一被接受形态：**
    - 谓词 1、2、3、5、6 的 `result` 均为 `pass`；谓词 4 的 `result` 为 `unknown`，token `merge_authorization_unresolved`；
    - 谓词 4 的 `observed`：`merged: true`、`observed_head_sha` `117f9f487934cfecf98c9cab1bfedd4c0b2f37d9`、`observed_merge_commit` `717d06eb40416abd714e2a26f68cf6f0834718c8`、`pull_status` 200（`number`、`head_sha`、`merge_commit`、`merge_authorization_ref` 等于行值）；
    - `tool_result.diagnostics` 恰为 4 条（顺序不计）：KOS3415 `merge_authorization_unresolved`，`path` `$.predicates[4]`，`res_id` RES-23；3 条 KOS3418 `proposed_version_non_authoritative`，路径 `$assignment.extensions['kos.resource-ledger'].version`、`$assignment.extensions['kos.environment-reservation'].version`、`$assignment.extensions['kos.planning'].version`（KW:1342、:1350、:2033；QR2 实测）；
    - 工具 exit 2；receipt `exit_code` 2。

    其他任何情况都立即停止。c1 推送后，两条 lane 各以只读 GET 观测值实测一次，原文落入 R5 evidence；与上述形态不符即停止（H-1）。删除前的检查使用 H（cW 之前）上的工具：S1 R 之前，两条 lane 在 H 上用只读 GET 各再实测一次，原文落入 R5 evidence，结果一致是 Human merge 确认的前置条件；不一致即停止，交 Human，此时删除尚未发生，T2 不起算。V-ARC-14 在 c3 锁定该形态（J-4）。
  - **替代判据：** PR #32 `merged: true`、`head.sha` = `117f9f4…`、merge commit = `717d06e…`，加上 AS:2874 Human 15:40 的逐字确认。原文写入 receipt；PR #32 与分支的 GET 原文按第 3.7 节落库。
  - **失效条件：** PR #32 事实不符；AS:2874 原话被取代；远端 head 不符；PD-R5 未 `accepted`。任一成立，RES-23 保持 `live`，另请 Human 授权。
  - **不构成先例：** 此后的删除一律按谓词 4 的原判据。
  - **时点：** S1 R 处置已确认、Human merge 确认之后执行；从删除到 S1 合并不超过 24 小时（T2）。
- **RES-24 与第 2 行**（`bounded_class` 前缀 `kos-workspace-001/r5-`，`max_rows` 2，预算见第 3.1 节）：`merge_authorization_ref` 为 `PD-KOS-WORKSPACE-001-PHASE-R5#M-S1` / `#M-REC`，谓词 4 正常解析。

### 4.3 T0–T5

- **沿用：** P:266–285 / WR 第五节。record-only 分支为 `r5-rec-<n>-<slug>`；T5 暂停 M-S1 与 M-REC。T3：每次合并后 24 小时内 reconcile，报告随下一次记录事件落库（D-1b (i)，P:610）。T4：终端分支留作如实 `live`。
- **T2 窗口内的出路（G-4）：** 删除 RES-23 之后，若出现以下任一情况就停止：需要 W5 以外的改动；lane、Codex 或 CI 提出须修正的问题。然后在 T2 期限内用第 2 行走 record-only 写回；第 2 行不可用时按 T5 记录，交 Human 处置。

## 5. carried-forward 映射

- [APR] 第 1 节：第 1、11–15 项 → S1；第 2–10 项 → 第 3.3 节（`延后`，原因：2 行限制，且各项须有独立 Decision）。
- [ARD] A-1..A-5 → 第 1、2、3.4 节与 S1 c1。
- S10 记录类核对 G-4 (3)（AS:2880–2881）→ S1 c1。
- [RAD] G-1..G-13 → 见 Rev 2 change map（`2026-10-08-2035-R5-rev2-change-map.md`）；[RAD2] H-1..H-12 → 见 Rev 3 change map（`2026-10-08-2100-R5-rev3-change-map.md`）。[RAD3] J-1..J-11 → 见 Rev 4 change map（`2026-10-08-2200-R5-rev4-change-map.md`）；[RAD4] K-1..K-7 → 见 Rev 5 change map（`2026-10-08-2230-R5-rev5-change-map.md`）；[RAD5] L-1..L-8 → 见 Rev 6 change map（`2026-10-09-2038-R5-rev6-change-map.md`）。五份都在 S1 c1 原字节落库（H-8）。

## 6. 验证

- **命令简写：** 同第 3.5 节（J-10）。
- **每次推送：** `tests/run.sh`（3 个解释器，同 CI）；`base..head` 每个提交的 `kos-ledger-check --size`；`--consistency --accept-proposed`。
- **c1 预期（G-1）：** 3 个解释器各 `Ran 362 + 新增` 项，全部 OK。修正后的 V-TPL-1 对照在 `717d06e` 记录上仍检出 KOS2437。
- **`--consistency` / `--closeout` 预期（H-9；首次实测记入 History，出现所列以外的诊断即停止）：**
  - c1：`--consistency` exit 1，KOS3102 `row_unresolved_field` `$.rows[RES-24].pr_ref`（R2S9-05 已知限制，c2 后消失）加 3 条 KOS3418（QR2 实测）；`--closeout` 为 KOS3101（RES-1、RES-23、RES-24）加 3 条 KOS3418，没有 KOS3102（QR3 实测；J-7）。c1 的前提是 RES-24 不写 `pr_ref` 键（第 3.2 节）。
  - c2 至 cA 之前：`--consistency` 恰为 3 条 KOS3418；`--closeout` 为 KOS3101（RES-1、RES-23、RES-24）加 3 条 KOS3418。
  - cA 起：同上，另须 archive 新诊断码为零。cW 与 S1 合并后：按第 3.4 节 (3)。
- **cA 起：** 加 archive 复算与 `--archive-base origin/main`。S1 R 前，运行 `kos-plan-check --assignment-diff --step S1 --allowlist tests/fixtures/kos_plan_r5_allowlist.json --accept-proposed`（辅助）。删除前在 H（cW 之前）上的工具运行 `--branch-delete-check RES-23 --accept-proposed`，输出须为第 4.2 节写定的形态；S1 R 之前两条 lane 已在 H 上各实测一次（J-4）。
- **`--timeliness`（G-7）：** 每次合并后、每次删除写回后各运行一次。事件源为托管 API 的 GET 加 archive evidence 中的原行，不得省略事件（[RBD] G-1）。
  - 预期为 exit 1，只有 3 条 KOS3418 与 KOS3106 `pr_merge 23`（T5-REC-1 先例）。
  - 其他任何 KOS3105、KOS3106 或 `deletion_time_unknown` 即为 T5，暂停 M-S1 / M-REC。
  - 事件文件原字节落库；任何记录不得声称 exit 0。
- **合并后：** T3 reconcile。

## 7. Entry、Exit、review、台账

### 7.1 Entry（S1）

- **E1：** Human 按 HD2-7 引用批准文本 Rev 6 的 sha256 逐字确认（该确认绑定本文件、BDA-R5 Rev 6 与 Rev 6 change map）。
- **E2：** R-a 两条 lane 已完成（Pass with conditions），[RAD] 已确认（20:29）；Rev 2 增量复核已完成，[RAD2] 已确认（20:59）；Rev 3 差异核对已完成，[RAD3] 已确认（21:54）；Rev 4 差异核对已完成，[RAD4] 已确认（22:26）；Rev 5 差异核对已完成，[RAD5] 已确认（2026-10-09 20:32）；两条 lane 对 Rev 6 的差异核对已确认 [RAD5] 各项落实，前五轮 open = 0。
- **E3：** [ARD] accepted。
- **E4：** `origin/main` = `717d06e`，远端分支只有 `main` 与 RES-23，envelope 55009 B；不符即停止。
- **E5：** RES-23 远端 head = `117f9f4…`，PR #32 `merged: true`。
- **E6：** R2A 仍为 `active` / `unconsumed`，且未被使用。

### 7.2 Exit

- **archive 生效（A-4）：**
  - X1：S1 按 M-S1 合并。
  - X2：两条 lane review ≥ Pass with conditions，条件已按 M-03 处置。
  - X3：首次归档在 `main`。cW 与 `main` 上的复算都按第 3.4 节 (3) 的按模式定义通过；squash tree = cW tree；`--size` 已在 cW 记入 History。
  - X4：RES-23 的 `released` 写回在 `main`。
  - X5：T3 在 24 小时内完成。
  - X6：Human 在聊天中逐字确认生效（以确认时刻为准）；REC-1 把原话记入 History。
  - X7：每次 merge 的 Codex 条件都已满足。
- **R5 整体：** 第 3.3 节各组或完成、或由 Human 明示延后；PLAN:97；R-b 类 exit review。

### 7.3 Review

R-a（批准前，box 只读）与 S1 R（merge 前，冻结 head）均由两条 lane 独立完成，verdict 按 HD2-5；独立性按 [RAD] G-13 认定（共享主机与账号限制已记录）。Codex 为补充，不替代 lane review。

### 7.4 人工核对清单（权威）

1. 白名单与冻结路径（`git diff --name-status`；第 3.1 节“只新增”前缀下逐提交只出现 `A`，区间 diff 只作辅助）（H-7；J-5）。
2. 逐提交 diff：Assignment 限于 W5；“只在 c1”的字段只出现在 c1；`kos.planning` 在 base 与 c1 之间只有 `phase_docs`、`authorization_history` 各尾部追加 1 项，其他键逐字不变，c1..head 零差异（JSON diff 原文入 R5 evidence，H-11）；KC / KPC / KLC 中与上限有关的改动只限第 3.4 节 (6) 所列函数、调用与新增行（J-2），并按 V-ARC-10 (a) 的 (i)–(iii) 核对（K-2）；`tests/test_kos_templates_scratch.py` 只改对照对象、as-of、helper 与 docstring（Q-11；H-3）。
3. rows digest（P:489 命令）。
4. RES-23、RES-24 的字段与 T0；`r5-` 行数 ≤ 2。
5. 指针与 evidence 的 count、res_ids、digest 手工复算（字符串序）。
6. 既有 `archive` 批次逐字不变，无 `res_id` 复用。
7. A-3 逐行核对，并逐一列出核对过的未消费 AUTH 及其 `res_id_whitelist` / `bounded_class`；A-2 (5) 的结果。
8. 删除谓词 1–6（RES-23 按第 4.2 节写定的形态）与 receipt。
9. 未处置 finding 计数为零（含 Codex）。
10. 占位检查（白名单，H-11；受检范围 J-6）：受检对象为 c1 新增的 4 个记录文件全文（envelope 与正文）——`docs/product-decisions/KOS-WORKSPACE-001-phase-R5-approval.md`、`docs/product-decisions/KOS-WORKSPACE-001-LEDGER-ARCHIVE.md`、`docs/authorizations/KOS-WORKSPACE-001-R5.md`、`docs/authorizations/KOS-WORKSPACE-001-R5-branch-delete.md`——以及 Assignment envelope；本文件、human-seen 与 review 原字节不受检。命令（K-7）：4 个记录文件各运行 `rg -o -n '<[^<>]+>' <文件>`；Assignment envelope 先用 `awk '/^```kos-record$/{f=1;next} /^```$/{f=0} f' docs/assignments/KOS-WORKSPACE-001.md > <tmp>` 提取（开启行与 KW:1766 一致），再对 `<tmp>` 运行同一 `rg -o -n`；命中逐条与白名单比对。命中只允许模式文本 `<n>`、`<slug>`、`<seq 三位>`、`<ref>`、`<res_id>`、`<json>`、`<evidence_ref>`、`<path>`；其他任何 `<…>`（如 [ARD]:51、:56 的 `<写入时刻 +08:00>`、`<时刻>`）都算残留。
11. 第 3.7 节文件与 box 源 `cmp` 一致（17 个文件，295118 B）。
12. 两个 evidence 目录中没有 `.md` 文件（`find docs/evidence/KOS-WORKSPACE-001-R2-S10-postmerge/ docs/evidence/KOS-WORKSPACE-001-R5/ -name '*.md'` 输出为空），且 `rg -uuu -n '^[[:space:]]*```[[:space:]]*kos-record' docs/evidence/KOS-WORKSPACE-001-R2-S10-postmerge/ docs/evidence/KOS-WORKSPACE-001-R5/` 退出码为 1（含二进制；exit 1 为通过，exit 0 有命中或 exit 2 如目录不存在为失败；只查围栏行，含隐藏与忽略文件；该模式比验证器的开启行 KW:1766 更宽；H-7；J-1；K-6；L-7）。

### 7.5 台账预期

- **S1 合并时：** RES-1 `live`；RES-2..7 留在 `rows`；RES-8..22 已归档（第 1 批）；RES-23 `released`；RES-24 `live`。
- **REC-1 合并时：** RES-24 `released`；REC-1 行 `live`。

## 8. 授权形态

见批准文本 Rev 6 与 BDA-R5 Rev 6。**sha 绑定顺序：** 本文件 sha256 → BDA-R5；本文件与 BDA-R5 的 sha256 → Rev 6 change map；三者的 sha256 → 批准文本。Human 只确认批准文本的 sha256。本文件不含另两份的 sha256。

## 9. 问题项（不答即按默认；Rev 2–6 改动处标 *；备选按 [RAD2] H-12 恢复）

- **P-1：** 首次归档 = RES-8..22（15 行）；RES-2..7 无 `pr_ref`，按 [ARD] A-3 不可归档。这与 [APR] Q-6 “RES-2..22，21 行”的写法不同（Q-6 本身以 A-3 为准并要求逐行核对）。备选：另行修改 A-3，把 R1 时期无 `pr_ref` 的行纳入（第 3.3 节已列为后续项）。
- **P-2：** 指针含 `res_ids`（约 +150 B，便于防复用）。备选：只存 count + digest。
- **P-3：** evidence 路径与形态如第 3.4 节 (2)。备选：放在 `docs/evidence/archives/`。
- **P-4：** schema 只加可选字段，version 不变。备选：扩展 version 改为 `"1.1"`。
- **P-5*：** 类别计数包含已归档行，实现方式见第 3.4 节 (8)。备选：不计（本阶段无实际影响）。
- **P-6：** A-3 的“引用”指以 `res_id` 点名或纳入 `bounded_class`；BDA-R5 的快照 digest 绑定不算引用。备选：从严解释（则须等 BDA-R5 消费后才能归档，S1 无法完成）。
- **P-7*：** 首次归档在 RES-23 删除之前（峰值在 c2，约 56.3 KB）；RES-23 不进第 1 批。备选：无可行备选——RES-23 的删除须在 S1 R 处置确认与 Human merge 确认之后（第 4.2 节时点），而归档须在 S1 R 之前接受 review。
- **P-8*：** M-S1 的 Human 确认按第 4.1 节授权 cW；cW 自身的证据按 H-2 分层。备选：cW 推送后再做一次逐字确认（更稳，但会压缩 T2 窗口）。
- **P-9*：** Codex 判据、起点、超时与留存按第 3.1 节（含 H-10 对 c2 与 👍 的收窄）。备选：只以摘要评论表格为判据，不接受请求评论上的 👍。
- **P-10*：** R5 allowlist 内容按第 3.6 节锁定；V-ARC 按第 3.5 节。备选：不建 allowlist fixture，只做人工核对。
- **P-11*：** S1 不改 `CHANGELOG.md`（CL-FIX G-2 要求下次触及 CL 时一并替换 CL:30–31，该项属第 3.3 节 [APR] 第 6 项）；“CL 在此之前不提 archive”作为已知限制记入 History。备选：S1 在 `Unreleased` 加一条 archive 条目，同时完成 CL:30–31 的替换（会把第 6 项的一部分提前到 S1，须扩大 scope）。
- **P-12：** AUTH-R5 只覆盖 S1 与 REC；后续各组另立 Decision + AUTH。备选：由 PD-R5 的 Supplement 扩展 AUTH-R5 scope（不推荐：AUTH-R5 将随 R5 一直扩大）。
- **P-13*：** RES-23 按第 4.2 节写定的形态（H-1 实测值；J-4 在 H 上复测、V-ARC-14 锁定）、替代判据、失效条件处理，且不构成先例。备选：S1 不删除 RES-23，保持 `live`，另立授权处理（须同时删去 X4 与 cW 中的 RES-23 写回）。
- **P-14*：** 机器输出原字节落库（第 3.7 节，17 个文件）；`env-check-c3.log` 是大小例外。备选：维持 Rev 1（只记 sha256、关键值与 box 路径，不落原字节；[RAD] G-8 不推荐）。
- **P-15*：** `r5-` 行的预算、停止规则与生效时点按第 3.1 节与第 3.2 节“生效”行；REC-1 的补记只用第 2 行（H-2）。备选：维持“REC-1 才生效”，只保留预算与停止规则（后备一旦被占用，archive 无法生效，须另立 Decision）。
- **P-25*：** KC 原本不读 Profile（只有 `--project-root`，KC:1148）。按第 3.4 节 (6)：KW 加 `read_profile(project_root)`（KC 使用，不可读即 fail-closed）与 `profile_limits(profile)`（KC、KPC、KLC 使用，KPC / KLC 传入已加载的 `ctx.profile`）；所列函数可加 `limits=None`；KPC `self.limits`、KC `Cleanup.__init__` 中的一处取值与 `execute()` 开头的 `fatal` 检查、KLC `Context.limits()` 改调共享函数（[RAD2] H-3、H-5 已取代 [RAD] G-2“只改调用点”的字面；[RAD3] J-2 补全清单）。备选：KC 不读 Profile，只回落 `DEFAULT_LIMITS`（这会使 A-2 (7) 在 KC 上不完整）。

## Revision log

- Rev 1（2026-10-08 20:10，Executor）：初稿。
- Rev 2（2026-10-08 20:35，Executor）：按 [RAD] G-1..G-13 修订，逐项对照见 Rev 2 change map。
- Rev 3（2026-10-08 21:00，Executor）：按 [RAD2] H-1..H-12 修订，逐项对照见 Rev 3 change map。
- Rev 4（2026-10-08 22:00，Executor）：按 [RAD3] J-1..J-11 修订，逐项对照见 Rev 4 change map。
- Rev 5（2026-10-08 22:30，Executor）：按 [RAD4] K-1..K-7 修订，逐项对照见 Rev 5 change map。
- Rev 6（2026-10-09 20:38，Executor）：按 [RAD5] L-1..L-8 修订，逐项对照见 Rev 6 change map。
