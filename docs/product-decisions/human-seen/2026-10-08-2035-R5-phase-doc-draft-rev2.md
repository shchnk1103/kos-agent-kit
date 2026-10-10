# KOS-WORKSPACE-001 阶段 R5 phase doc（草案 Rev 2）

**性质：** 草案 Rev 2，按 R-a findings 处置 [RAD]（G-1..G-13 按默认）修订，待两条 lane 增量复核与 Human 批准。本文件不签发、不消费任何 AUTH，不授权开分支、推送、PR、`@codex review` 评论、删除或 merge。它只经批准文本 Rev 2（`2026-10-08-2035-R5-decision-auth-draft-rev2.md`）按 sha256 绑定并随其确认生效，没有单独的确认路径（G-11）。

| 字段 | 值 |
|---|---|
| Phase doc ID | KOS-WORKSPACE-001 phase R5 |
| Target path | `docs/design/kos-workspace-001-phase-R5.md`（批准后原字节落库，S1 c1） |
| Assignment | KOS-WORKSPACE-001（lifecycle `active`，不改） |
| Based on | `main` = `717d06eb40416abd714e2a26f68cf6f0834718c8`；方案 A（[APR]，Q-1..Q-10 按默认，Human 2026-10-08 19:57 +08:00）；[RAD]（Human 2026-10-08 20:29 +08:00） |
| Drafting authority | Executor 起草；批准权在 Human Product Owner DoubleShy0N（Product Lead） |
| 拟用记录 ID | `PD-KOS-WORKSPACE-001-PHASE-R5`、`AUTH-KOS-WORKSPACE-001-R5`（`phase_execution`）、`AUTH-KOS-WORKSPACE-001-R5-BRANCH-DELETE`（`delete_task_remote_branch`）；落库 `PD-KOS-WORKSPACE-001-LEDGER-ARCHIVE`（[ARD] A-5） |

## 0. 输入

行号简称均以 `717d06e` 为准：AS = `docs/assignments/KOS-WORKSPACE-001.md`，P = `docs/design/kos-workspace-001-phase-R2.md`（`7e46d441…5b55`），WR = `ops/workspace-resources.md`，PL = `ops/planning-lifecycle.md`，KW = `scripts/kos_workspace.py`，KLC = `scripts/kos_ledger_check.py`，KPC = `scripts/kos_plan_check.py`，KC = `scripts/kos_cleanup.py`，PLAN = `docs/design/kos-workspace-001-plan.md`（`b5082ead…9b24`），D = `docs/design/kos-workspace-001-resource-ledger-lease-planning.md`（`921deb99…f0b5`）。

- **绑定输入（box human-seen，S1 c1 按原字节落库）：**
  - [APR] `2026-10-08-2000-R5-approach-draft.md`（10671 B，`d1517fc3c9e82eeb96c76da391e5d0ac2ab4f0abd29b1493fa55db29d2e6f1bb`）；
  - [ARD] `2026-10-08-1455-ledger-archive-decision-draft.md`（9624 B，`58fcbfca84d1174b44124abe317d717cdc1ca3c306a5d83a9e152db05f5c9fbb`，Human 19:51 确认）；
  - [R2AR] `2026-10-08-1600-S10-R2A-ruling-draft.md`（6633 B，`4c81c24c…dc97`，AS:2905–2909）；
  - S10 记录类核对处置（7602 B，`2117f893…c44b`，AS:2874、:2881）；
  - [RAD] `2026-10-08-2030-R5-Ra-findings-disposition.md`（15773 B，`95569139fe585b384a13e87c5acea2c8358fa92d340391f58914b7388a1d9258`，Human 20:29 确认）。
- **R-a 报告（box，S1 c1 原字节落入 `docs/reviews/`）：** AR `R5-Ra-architecture.md`（31834 B，`82685293…5afb`）、QR `R5-Ra-quality.md`（38173 B，`7583ad6a…a5d4`）。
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
- **Codex（G-5）：**
  - PR 打开时的自动 review 即为 c1 / c2 的请求；PR 打开前的推送不发评论。PR 打开后每次推送，发一条正文恰为 `@codex review` 的评论。
  - 判据：摘要评论表格中 Commit = 该 head 短 sha、Status Completed、完成时刻晚于请求；或者请求评论自身上的 👍。PR 上的 👍 只作辅助。
  - 起点为请求评论的 `created_at`（自动 review 为 PR 创建时刻）。60 分钟内没有该 head 的 Completed 行即为无响应：重新请求 1 次；仍无响应则停止并报 Human（Human 可逐字豁免，记入 History）。
  - 建议只在 DS 中按 M-03 处置，不在 GitHub 回复。每次 merge 前用 GET 保存 5 个端点原文：`issues/<n>/comments`、`issues/<n>/reactions`、请求评论的 reactions、`pulls/<n>/reviews`、`pulls/<n>/comments`。文件名互不相同，按第 3.7 节落库。
- **merge 前条件（在该 PR 的 History 条目中逐项记录；任一不满足即停止）：** (1) 全部 check success 的 run ID；(2) `git diff --name-only <base>..<head>` 属于该步白名单，Assignment 改动限于 W5；(3) 冻结路径零差异；(4) 本步 V 行（第 3.5 节）通过；(5) 未处置 finding 计数为零（M-03，含 Codex 建议）；(6) Codex 条件按上文满足；(7) `base..head` 每个提交的 `--size`；(8) 本 PR 的机器输出已按第 3.7 节落库；(9) 分支处理按 T1，不带 `--delete-branch`。
- **权威依据：** 记录为 `"1.0-proposed"`，§7.4 人工核对为权威，工具输出（`--accept-proposed`）为辅助（P:247–250；D-14 (a)）。二者不一致即停止，唯一例外是第 4.2 节写定的 RES-23 谓词 4 形态。
- **revert：** 需另行写明的授权。

### 3.2 子步骤表

| S | 内容 | 文件（另加 W5） | Entry | 授权 | merge / 分支 |
|---|---|---|---|---|---|
| S1 c1 | **进入阶段记录：** 本文件、PD-R5、AUTH-R5、BDA-R5、`PD-KOS-WORKSPACE-001-LEDGER-ARCHIVE` 落库。**次序（G-1）：** AUTH-R5 文件与顶层切换同时或更早，R2A 的 `consumed` 不早于切换；三者在同一提交，c1 之前不推送中间提交。`kos.resource-ledger.authorization_refs` → BDA-R5；RES-23 `pr_ref` 补齐 head `117f9f487934cfecf98c9cab1bfedd4c0b2f37d9`、merge `717d06eb40416abd714e2a26f68cf6f0834718c8`；RES-24 登记 `live`；Stage dependencies 与 `kos.planning`；原字节落库：human-seen（[APR]、[ARD]、[R2AR]、S10 处置、[RAD]、R5 Rev 1 与 Rev 2 共 6 份文本）、AR / QR（S10 记录类核对与 R5 R-a 各 2 份）、第 3.7 节 S10 机器输出；DS“§6 追加 18”（S10 记录类核对）与“§6 追加 19”（R5 R-a，27 个 ID）、IDX；Codex 事实（[APR] 第 15 项）。**V-TPL-1 修正（G-1）：** 负向对照与 KOS2293 对照的对象改为从 Assignment envelope 读出的顶层 `authorization_refs` 所指 AUTH；KOS2293 的 as-of 改为该 AUTH 的 `expires_at` + 1 年；附变异证明 | `docs/design/kos-workspace-001-phase-R5.md`；`docs/product-decisions/KOS-WORKSPACE-001-phase-R5-approval.md`、`…/KOS-WORKSPACE-001-LEDGER-ARCHIVE.md`；`docs/authorizations/KOS-WORKSPACE-001-R5.md`、`…-R5-branch-delete.md`、`…-R2.md`（仅 PL 第五节消费字段）；`docs/product-decisions/human-seen/`（新文件）；`docs/reviews/`（新文件；DS `KOS-WORKSPACE-001-R1-disposition.md` 与 IDX `KOS-WORKSPACE-001-R1-review-index.md` 只追加）；`docs/evidence/KOS-WORKSPACE-001-R2-S10-postmerge/`（新文件）；`tests/test_kos_templates_scratch.py`（只限上述对照对象与 as-of） | E1–E6 | AUTH-R5 | 不单独 merge |
| S1 c2 | RES-24 `pr_ref.number` 写入（开 PR 后） | W5 | c1 已推送 | AUTH-R5 | — |
| S1 c3.. | **archive 实现**（第 3.4 节） | `scripts/kos_workspace.py`；`scripts/kos_ledger_check.py`；`scripts/kos_cleanup.py`、`scripts/kos_plan_check.py`（**只限** `record_envelope_text` 调用处传入 Profile 上限，以及每个工具一处经 KW 共享函数取得上限的调用；KC:544、:587、:1129，KPC:110、:422、:539、:637；P-25）；`schemas/kos-resource-ledger-v1.schema.json`（只加 `archive`）；`tests/test_kos_ledger_archive.py`（新）；`tests/fixtures/kos_ledger_archive_*.json`（新）；`tests/test_kos_cleanup.py`、`tests/test_kos_plan_check.py`、`tests/fixtures/kos_workspace_vrows.json`（只追加）；`tests/fixtures/kos_plan_r5_allowlist.json`（新，内容等于第 3.6 节）；`ops/workspace-resources.md`（新增 archive 小节）；`ops/contract-registry.md`（只追加） | c2 | AUTH-R5 | — |
| S1 cA | **首次归档：** RES-8..22 移出 `rows`，写 `archive` 第 1 批与 evidence 记录。推送前先做 A-2 (5) 检查与 A-3 逐行核对；任何一行不合格即整批停止，不做部分归档（G-11） | W5；`docs/evidence/KOS-WORKSPACE-001-ledger-archive-001.md`（新） | 实现提交 check 全绿 | AUTH-R5 | — |
| S1 R | 冻结 head H 上两条 lane 独立 review（A-4 (ii)）与 Codex；修复在同一 PR；处置经 Human 按 sha 确认后落 DS | `docs/reviews/`；修复限于 c3.. 的文件 | cA 推送 | AUTH-R5 | — |
| S1 cW | 两条 lane 先给出记录类核对的时间预算 → Human 逐字 merge 确认（G-4，见 4.1）→ 删除 RES-23（4.2）→ 写回 cW（parent = H，只改 W5：RES-23 行字段、receipt、reconcile 与 `--size` / 复算输出、History 追加；cW 的 History 记录 cW 上的 `--size` 与 `--closeout` / `--consistency` archive 复算结果）→ 两条 lane 记录类核对 → 全绿、Codex 对 cW 完成 | W5；`docs/evidence/KOS-WORKSPACE-001-R5/`（新文件） | S1 R 处置已确认 | BDA-R5；merge：`#M-S1` | squash，`--match-head-commit` cW，不带 `--delete-branch`；RES-24 保持 `live` |
| 生效 | S1 合并后在 box 上：T3 reconcile；核对 squash tree = cW tree；`main` 上 archive 复算（X3 定义）与 `--size`；Human 在聊天中逐字确认“archive 生效”，生效以该确认时刻为准（G-3） | 无仓库写入 | S1 合并 | — | — |
| REC-1 | 落库：T3 报告、生效确认原话（D-9 (a)）、`main` 上的复算与 `--size`、机器输出；删除 RES-24 并写回 | W5；`docs/evidence/KOS-WORKSPACE-001-R5/` | 生效已确认；`r5-` 第 2 行未被占用 | AUTH-R5；BDA-R5；merge：`#M-REC` | 分支留 `live`。它作为第 2 个 `r5-` 行，只能由自身分支不在 `r5-` 前缀下的记录事件按 BDA-R5 删除（G-3） |

### 3.3 后续步骤（不在本文件授权内）

Entry：archive 已生效（Human 确认已入 History）+ 该组的 accepted Decision 与 AUTH（P-12）。解除任一禁令另立 Decision + AUTH（方案 Q-8）。

- [APR] 第 2、7、8 项：R2F1-01 / 02 / 03、R2S9-05 工具侧、evidence-hold 流程。
- [APR] 第 3、9 项：Profile 字段与 binding kind、schema minor、validator advisory。
- [APR] 第 4 项：R2F2-01 fast path。
- [APR] 第 5 项，逐项（G-9）：FIX2-Q-02 存活变异 KPC:620（P3 反向迁移）、KLC:933、KLC:753、KW:1825（W2 / A4）；QK14 定性；L3 / P2 / P5 冗余；反向迁移负向测试（AS:2783）。W3 / A5（KW:1848）已并入 S1 的 V-ARC-11。
- [APR] 第 6 项：WR 第七节 11 处过时措辞（AS:2785–2786）；S10-Q-01（并入 WR:314，AS:2866）；R2S7-05（AS:2288）；CHANGELOG（CL:30–31 替换，并补 archive 条目）。**已知限制：** 在此项完成前 CL 不提 archive（G-12，记入 History）。
- [APR] 第 10 项：D-7（逐字 D-7 确认并引用 PR2-2，AS:2799）。
- RES-2..7（R1 时期缺 `pr_ref` 的已释放行，7726 B）是否另立 Decision 修改 [ARD] A-3（G-12）。

### 3.4 archive 设计（[ARD] A-2 要求本文件定案）

1. **指针（P-2）：** `extensions["kos.resource-ledger"].archive` 为 append-only 数组，每批 `{"seq", "count", "res_ids", "rows_sha256", "evidence_ref", "archived_at"}`。`rows_sha256` 的算法：该批原行按 `res_id` **字符串字典序**排序（`"RES-10"` 在 `"RES-8"` 之前），再 `json.dumps(sort_keys=True, separators=(",",":"), ensure_ascii=False)`，取 UTF-8 的 SHA-256；与 P:489 同一算法（G-10 (f)）。已归档的 `res_id` 不得再出现在 `rows`，也不得复用；不得反归档。
2. **evidence 记录（P-3）：** `docs/evidence/KOS-WORKSPACE-001-ledger-archive-<seq 三位>.md`。内容为小 envelope（`record_type: evidence`，绑定 `rows_sha256`），正文一个 `json` 围栏原字节保存原行 JSON；只增不改。
3. **复算与通过（A-2 (3)；G-10 (a)(b)）：**
   - KLC 新增 archive 复算：`--consistency` 与 `--closeout` 逐批读 evidence，核对 `count`、`res_ids`、digest、A-3 条件与 A-2 (5)，不一致或文件不可读即 fail-closed。另加 `--archive-base <ref>`：核对既有批次逐字不变、`res_id` 不复用（append-only 的工具落点）。
   - **“通过”的定义：** archive 新诊断码为零；其余诊断恰为已知 `live` 行（RES-1、RES-24 / REC 行）的 `row_not_terminal`（KOS3101）与 KOS3418。
4. **显示（A-2 (4)；G-10 (d)）：** `## Resource Ledger` 表之后空一行，写一段说明（不是表格行，避开 KLC:413–427 的解析）：“已归档：第 n 批 RES-…（k 行），见 <evidence_ref>，digest <前 8 位>…<后 4 位>”。
5. **A-2 (5)（G-11）：** archive 复算检查是否存在 `action: cleanup_task_resources`、未消费、绑定当前快照的 AUTH，存在即失败。cA 推送前运行；§7.4 第 7 项逐一列出核对过的未消费 AUTH。
6. **上限（A-2 (6)(7)；G-2；P-25）：**
   - KW 加共享函数 `profile_limits(project_root)`，取 Profile `record_envelopes.limits` 中属于 `DEFAULT_LIMITS` 的整数键（与 KLC:163–166 同一取法）。
   - `record_envelope_text(text, limits=None)` 透传给 `extract_kos_record`。
   - KC、KPC、KLC 的全部调用处（KC 3 行，KPC 4 行 6 次调用，KLC:118）传入该上限。无 Profile 时回落 KW:1753 的 `DEFAULT_LIMITS`（65536 / 24，不改）。
7. **schema（A-2 (8)；P-4）：** `schemas/kos-resource-ledger-v1.schema.json` 加可选 `archive`（additive，`additionalProperties: false` 保持）；扩展 version 不变，`"1.0-proposed"` 读路径同样接受。
8. **有界类别计数（P-5；G-10 (e)）：** KLC 校验 evidence digest 后，把已归档行作为额外成员传给 `evaluate_branch_delete`，谓词 1 的类别计数包含它们（KW:1619–1628）。
9. **可归档行（A-3；P-1、P-6；G-11）：** 须同时满足：`released`；写回已在 `main`；`pr_ref` 四键齐全；不被未消费 AUTH 以 `res_id` 点名或纳入其 `bounded_class`；不被**M-03 下仍为 open** 的 finding 引用。RES-1、RES-23、RES-24 不归档。
10. **命名区分（G-12）：** WR 新小节写明 envelope 级 `archive`（本机制）与行级 `archive_ref`（WR:66，evidence-hold 归档）语义不同。

### 3.5 V-ARC 行（G-9；token 暂定，码号在 c3 登记于 `ops/contract-registry.md`）

所有用例在 `tests/test_kos_ledger_archive.py` 中，fixture 为 `tests/fixtures/kos_ledger_archive_*.json`，使用临时目录。每个新增断言附变异证明：变异在实现前的提交上存活、在 S1 head 上被杀死，原文落入 `docs/evidence/KOS-WORKSPACE-001-R5/`。

| V 行 | 用例 | 预期 |
|---|---|---|
| V-ARC-1 | schema 接受 `archive`、拒绝未知键 | 校验通过 / 失败 |
| V-ARC-2 | digest 算法：RES-8 与 RES-10 混排 | 等于固定值（字符串序） |
| V-ARC-3 | 篡改 count / res_ids / digest | `--consistency` exit 1，`archive_digest_mismatch` |
| V-ARC-4 | evidence 缺失或不可读 | exit 1，`archive_evidence_unreadable` |
| V-ARC-5 | 已归档 `res_id` 重现于 `rows` 或被复用 | exit 1，`archive_res_id_reused` |
| V-ARC-6 | 反归档或既有批次被改（`--archive-base`） | exit 1，`archive_not_append_only` |
| V-ARC-7 | A-3 负向：`live` 行、缺 `pr_ref` 键、被未消费 AUTH 点名或纳入类别、被 open finding 引用 | exit 1，`archive_row_ineligible` |
| V-ARC-8 | 存在绑定当前快照的未消费 cleanup AUTH | exit 1，`archive_blocked_by_cleanup_auth` |
| V-ARC-9 | 类别计数包含已归档行 | 谓词 1 `row_outside_snapshot_or_bounds` |
| V-ARC-10 | Profile 上限生效；无 Profile 时为 65536 / 24（KW 与 KC / KPC / KLC 调用处） | 按上限判定 |
| V-ARC-11 | W3 / A5 边界（KW:1848）：恰为上限通过，上限 + 1 失败；默认上限与 Profile 上限各测一次 | 通过 / `None` |
| V-ARC-12 | 第 3.4 节 (3) 的“通过”定义 | archive 码为零，其余恰为已知项 |
| V-ARC-13 | `--timeliness` 事件含 archive evidence 中原行的删除与写回 | 不省略事件 |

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

allowlist 只到 step 粒度。“只在 c1”的字段（顶层 `authorization_refs`、`kos.planning`、Stage dependencies）与 KC / KPC / 测试文件的改动限定，由 §7.4 第 2 项逐提交核对。

### 3.7 机器输出原字节落库（G-8）

- **S10 合并后（S1 c1 → `docs/evidence/KOS-WORKSPACE-001-R2-S10-postmerge/`，`cmp` 与 sha256 核对；源为 box `/workspace/kw001/s10-work/`）：** 共 10 个文件，50601 B。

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

  `env/env-check-c3.log`（12235924 B，`e57fa757…1e85`）不落库，History 只记 sha256、字节数与摘要（大小例外）。
- **R5 自身（`docs/evidence/KOS-WORKSPACE-001-R5/`，文件名互不相同）：** `--size`、复算、`--timeliness` 与事件文件、reconcile、receipt、PR / 分支 GET（第 4.2 节）、Codex 5 端点 GET、变异证明、测试日志摘要。History 记路径与 sha256。

## 4. 守卫与分支删除

### 4.1 merge 条款（由 PD-R5 授予，逐条可撤回）

- **M-S1（G-4）：** S1 PR squash-merge。须同时满足：第 3.1 节 merge 前条件；RES-23 写回在该 PR；两条 lane 对 cW 的记录类核对已记入 History；Human 的逐字 merge 确认。该确认写明 review 后的 head H，并授权“parent 为 H、H..cW 只改 W5 的写回提交 cW，CI 全绿且其后无其他提交时，以 `--match-head-commit` cW 合并”（S10 先例，AS:2874）。核对方式为 §7.4 与 `git diff --name-only H..cW`。
- **M-REC：** `r5-rec-<n>-<slug>` PR，只改 W5 与 `docs/evidence/KOS-WORKSPACE-001-R5/`，第 3.1 节条件全部满足后 squash-merge。
- T5 破限时两条同时暂停；revert 与任何 `--delete-branch` 不在条款内。

### 4.2 `delete_task_remote_branch`

沿用 WR 第四节与 P 第 4.2 节：谓词 1–6、403 ruleset 规则、11 个固定下限 exclusions、receipt、删除后 activity API `before` 核对。

- **RES-23（BDA-R5 `res_id_whitelist`；P-13；G-6）：**
  - **对象：** ref `kos-workspace-001/r2-s10-closeout`，远端 head 须为 `117f9f4…`。
  - **谓词 1：** “在快照内”以 `717d06e` 快照核对（rows digest `3d04c999e2c7cb8530895ee0d672ee42aa40c0f9a06f2fa76c15be52abd27405`，P:489）；c1 的 `pr_ref` 补齐不视为越出快照。
  - **工具输出的唯一被接受形态：**
    - 谓词 1、2、3、5、6 均为 `pass`；
    - 谓词 4 为 `unknown`，token `merge_authorization_unresolved`；全部诊断恰为 1 条 KOS3415，路径为 RES-23 的 `pr_ref.merge_authorization_ref`；
    - receipt `exit_code` 为 2；
    - 谓词 4 的 `observed` 为 `merged: true`、head `117f9f4…`、merge `717d06e…`。

    其他任何情况都立即停止。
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
- [RAD] G-1..G-13 → 见 change map（`2026-10-08-2035-R5-rev2-change-map.md`）。

## 6. 验证

- **每次推送：** `tests/run.sh`（3 个解释器，同 CI）；`base..head` 每个提交的 `kos-ledger-check --size`；`--consistency --accept-proposed`。
- **c1 预期（G-1）：** 3 个解释器各 `Ran 362 + 新增` 项，全部 OK。修正后的 V-TPL-1 对照在 `717d06e` 记录上仍检出 KOS2437。
- **cA 起：** 加 archive 复算与 `--archive-base origin/main`。S1 R 前，运行 `kos-plan-check --assignment-diff --step S1 --allowlist tests/fixtures/kos_plan_r5_allowlist.json --accept-proposed`（辅助）。删除前运行 `--branch-delete-check RES-23 --accept-proposed`，输出须为第 4.2 节写定的形态。
- **`--timeliness`（G-7）：** 每次合并后、每次删除写回后各运行一次。事件源为托管 API 的 GET 加 archive evidence 中的原行，不得省略事件（[RBD] G-1）。
  - 预期为 exit 1，只有 3 条 KOS3418 与 KOS3106 `pr_merge 23`（T5-REC-1 先例）。
  - 其他任何 KOS3105、KOS3106 或 `deletion_time_unknown` 即为 T5，暂停 M-S1 / M-REC。
  - 事件文件原字节落库；任何记录不得声称 exit 0。
- **合并后：** T3 reconcile。

## 7. Entry、Exit、review、台账

### 7.1 Entry（S1）

- **E1：** Human 按 HD2-7 引用批准文本 Rev 2 的 sha256 逐字确认（该确认绑定本文件与 BDA-R5 Rev 2）。
- **E2：** R-a 两条 lane 已完成（Pass with conditions），[RAD] 已确认（20:29），两条 lane 对 Rev 2 的增量复核已确认 25 个 fix 落实。
- **E3：** [ARD] accepted。
- **E4：** `origin/main` = `717d06e`，远端分支只有 `main` 与 RES-23，envelope 55009 B；不符即停止。
- **E5：** RES-23 远端 head = `117f9f4…`，PR #32 `merged: true`。
- **E6：** R2A 仍为 `active` / `unconsumed`，且未被使用。

### 7.2 Exit

- **archive 生效（A-4）：**
  - X1：S1 按 M-S1 合并。
  - X2：两条 lane review ≥ Pass with conditions，条件已按 M-03 处置。
  - X3：首次归档在 `main`。cW 与 `main` 上的复算都按第 3.4 节 (3) 的定义通过；squash tree = cW tree；`--size` 已在 cW 记入 History。
  - X4：RES-23 的 `released` 写回在 `main`。
  - X5：T3 在 24 小时内完成。
  - X6：Human 在聊天中逐字确认生效（以确认时刻为准）；REC-1 把原话记入 History。
  - X7：每次 merge 的 Codex 条件都已满足。
- **R5 整体：** 第 3.3 节各组或完成、或由 Human 明示延后；PLAN:97；R-b 类 exit review。

### 7.3 Review

R-a（批准前，box 只读）与 S1 R（merge 前，冻结 head）均由两条 lane 独立完成，verdict 按 HD2-5；独立性按 [RAD] G-13 认定（共享主机与账号限制已记录）。Codex 为补充，不替代 lane review。

### 7.4 人工核对清单（权威）

1. 白名单与冻结路径（`git diff --name-only`）。
2. 逐提交 diff：Assignment 限于 W5；“只在 c1”的字段只出现在 c1；KC / KPC 只改第 3.2 节所限位置；`tests/test_kos_templates_scratch.py` 只改对照对象与 as-of（Q-11）。
3. rows digest（P:489 命令）。
4. RES-23、RES-24 的字段与 T0；`r5-` 行数 ≤ 2。
5. 指针与 evidence 的 count、res_ids、digest 手工复算（字符串序）。
6. 既有 `archive` 批次逐字不变，无 `res_id` 复用。
7. A-3 逐行核对，并逐一列出核对过的未消费 AUTH 及其 `res_id_whitelist` / `bounded_class`；A-2 (5) 的结果。
8. 删除谓词 1–6（RES-23 按第 4.2 节写定的形态）与 receipt。
9. 未处置 finding 计数为零（含 Codex）。
10. 落库后新记录中运行 `rg -n '<[^>]*(sha256|git blob|确认|签发)[^>]*>'`，必须无命中（Q-12）。
11. 第 3.7 节文件与 box 源 `cmp` 一致。

### 7.5 台账预期

- **S1 合并时：** RES-1 `live`；RES-2..7 留在 `rows`；RES-8..22 已归档（第 1 批）；RES-23 `released`；RES-24 `live`。
- **REC-1 合并时：** RES-24 `released`；REC-1 行 `live`。

## 8. 授权形态

见批准文本 Rev 2 与 BDA-R5 Rev 2。**sha 绑定顺序：** 本文件 sha256 → BDA-R5 scope；本文件与 BDA-R5 的 sha256 → 批准文本。Human 只确认批准文本的 sha256。本文件不含另两份的 sha256。

## 9. 问题项（不答即按默认；Rev 2 改动处标 *）

- **P-1：** 首次归档 = RES-8..22（15 行）；RES-2..7 无 `pr_ref`，按 [ARD] A-3 不可归档。
- **P-2：** 指针含 `res_ids`。
- **P-3：** evidence 路径与形态如第 3.4 节 (2)。
- **P-4：** schema 只加可选字段，version 不变。
- **P-5*：** 类别计数包含已归档行，实现方式见第 3.4 节 (8)。
- **P-6：** A-3 的“引用”指以 `res_id` 点名或纳入 `bounded_class`。
- **P-7：** 首次归档在 RES-23 删除之前。
- **P-8*：** M-S1 的 Human 确认按第 4.1 节授权 cW。
- **P-9*：** Codex 判据、起点、超时与留存按第 3.1 节。
- **P-10*：** R5 allowlist 内容按第 3.6 节锁定；V-ARC 按第 3.5 节。
- **P-11：** S1 不改 `CHANGELOG.md`，已知限制记入 History。
- **P-12：** AUTH-R5 只覆盖 S1 与 REC。
- **P-13*：** RES-23 按第 4.2 节写定的形态、替代判据、失效条件处理，且不构成先例。
- **P-14*：** 机器输出原字节落库（第 3.7 节）；`env-check-c3.log` 是大小例外。
- **P-15*：** `r5-` 行的预算、停止规则与生效时点按第 3.1 节与第 3.2 节“生效”行。
- **P-25（新）：** KC 原本不读 Profile（只有 `--project-root`，KC:1148）。为满足 A-2 (7)，KC 与 KPC 各增加一处调用 KW 共享函数 `profile_limits` 来取得上限；这超出 [RAD] G-2“只改调用点”的字面，但仍属 A-2 (7) 的最小实现。备选：KC 不读 Profile，只回落 `DEFAULT_LIMITS`（这会使 A-2 (7) 在 KC 上不完整）。

## Revision log

- Rev 1（2026-10-08 20:10，Executor）：初稿。
- Rev 2（2026-10-08 20:35，Executor）：按 [RAD] G-1..G-13 修订，逐项对照见 change map。
