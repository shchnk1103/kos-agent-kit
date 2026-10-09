# KOS-WORKSPACE-001 R5 R-a 只读 review（Quality lane）

- **角色：** 独立、只读的 KOS Quality Reviewer。本报告不是 Decision，不签发、不消费任何 AUTH，不构成 merge 或删除授权。
- **时间：** 2026-10-08 20:09–20:22 +08:00。
- **依据：** [APR] `/workspace/kw001/human-seen/2026-10-08-2000-R5-approach-draft.md`，10671 B，sha256 `d1517fc3c9e82eeb96c76da391e5d0ac2ab4f0abd29b1493fa55db29d2e6f1bb`（Human 2026-10-08 19:57 +08:00 确认；方案 A；Q-4 两条 lane 先在 box 上做 R-a）。参考 [ARD] `2026-10-08-1455-ledger-archive-decision-draft.md`，9624 B，`58fcbfca84d1174b44124abe317d717cdc1ca3c306a5d83a9e152db05f5c9fbb`（19:51 确认）。
- **基线：** `main` = `717d06eb40416abd714e2a26f68cf6f0834718c8`（S10 squash，PR #32；20:09 与 20:13 两次 `git fetch` 后 `origin/main` 未移动）。下文行号简称同 phase doc 第 0 节（AS、P、WR、KW、PLAN、D），均以 `717d06e` 为准；PD = phase doc 草案，DA = 批准文本草案，BD = BDA-R5 草案（R2 的分支删除 AUTH 仍记作 BDA）。

## 0. 被审文件（20:09 复算，全部与任务给出值一致）

| 简称 | 文件 | 字节 | sha256 | git blob |
|---|---|---|---|---|
| PD | `2026-10-08-2010-R5-phase-doc-draft.md` | 20990 | `f1fe7700423043cf6cb3846668ade5eb32db72481967b284627894cab5901f1e` | `a0210fc1f66b9e597a94e737b19e27551bd622bb`（= DA:13） |
| DA | `2026-10-08-2010-R5-decision-auth-draft.md` | 13284 | `8a459c54cfb21f291193d2efa1327584428c9f937984da91e34b9bb35b6ff569` | — |
| BD | `2026-10-08-2010-R5-branch-delete-auth-draft.md` | 6952 | `0f5fb4fb23e9d260d32a2389b79af758cc2f1da12243ba17fdb9dbaf13277a4c` | `bfdf35199c2d0d777f5b2f079b8043702c3d21e6`（= DA:14） |

其他绑定输入复算一致：[R2AR] 6633 B `4c81c24c…dc97`；S10 处置 7602 B `2117f893…c44b`；PLAN `b5082ead…9b24`、D `921deb99…f0b5`、P `7e46d441…5b55`（`717d06e` 上）。

## 1. Verdict

**Pass with conditions（有条件通过）。现在还不能交 Human 确认，须先出 Rev 2。**

理由：方案结构、sha 绑定链、JSON 记录、大小算术和 RES-23 的替代判据都成立。但 R5Ra-Q-01（High）是一个确定会发生的 CI 失败：S1 c1 切换顶层 AUTH 后，V-TPL-1 的负向对照必然失败，而这个测试文件不在 S1 的任何文件清单内，也就不在 AUTH-R5 的 scope 内。按现稿执行，从 c1 起每个提交 CI 都是红的，merge 前条件 (1) 永远无法满足；要修只能改 phase doc，这会触发 `phase_doc_digest_changed`。所以应在 Human 确认之前修正。

**条件：**
1. Rev 2 修正 Q-01，以及 Q-02..Q-08（Medium）。
2. Q-09..Q-13 可在 Rev 2 中一并修正，或由 Human 明示接受。
3. Rev 2 按 PD:128 的顺序重算 sha，两条 lane 做增量复核（只看差异与本报告各项）后，再交 Human 确认。

## 2. 重点 1：测试与验证计划

### 2.1 R2A 消费与顶层切换同一提交（PD:48；DA:24；[R2AR]:14、:38）

先按 validator 代码推理（`scripts/kos_validate.py` @ `717d06e`）：
- KOS2437 在 `_validate_relationships`（:919）中只对 Assignment **顶层** `authorization_refs` 的每一项检查 `_valid_assignment_authorization`（:1180–1191）。该函数要求：`status` 为 `active`；action 等于 `authorization_action`（`phase_execution`）；target 等于 Assignment ID；`issuer_role` 逐字等于 `responsibilities.product_approver`。
- **中间提交 A**（R2A 已 `consumed`，顶层仍指向 R2A）：KOS2437，V-TPL-1 的“恰为 [KOS2006]”失败。这与 [R2AR]:14 记录的 S10 先例一致。
- **中间提交 B**（顶层已切到 R5，但 AUTH-R5 文件还不存在）：KOS2402。
- **中间提交 C**（AUTH-R5 已落库并完成切换，R2A 仍 `active`）：合法。
- 结论：“同一提交”是充分条件，逻辑自洽。严格说，所需的次序是“AUTH-R5 文件与切换同时或更早，消费不早于切换”。建议在 PD:48 写明这一次序，并写明 c1 以前不得有任何单独推送的中间提交。

**模拟。** 在 `717d06e` 的 git-archive 副本上构造 c1 状态：
- 顶层改为 `["AUTH-KOS-WORKSPACE-001-R5"]`；ledger `authorization_refs` 改为 BDA-R5。
- R2A 改为 `consumed` 并更新镜像。
- 按草案 JSON 加入 PD-R5、AUTH-R5、BDA-R5、PD-LEDGER-ARCHIVE（填入占位值，补 Current Status 镜像）。

结果：
- validator 结构检查通过。
- `--consistency --accept-proposed` exit 0，只有 3 条 KOS3418。
- `test_h01_validation.sh` PASS。
- 全套测试在 3.10.21 / 3.12.14 / 3.13.5 上均为 `Ran 362 tests`，**各 1 项失败**：`test_kos_templates_scratch.TemplatesScratchRootTests.test_scratch_root_negative_control_is_detected`（`'KOS2437' not found`）。
- 原因：该对照把 R2 AUTH 文件名写死（测试 :93），改它的 `issuer_role` 来期待 KOS2437。切换后 R2A 已不被顶层引用，validator 不再对它检查 KOS2437。见 Q-01。

FIX-2 的三项参数化对照（:119–149）仍然通过，但其中一项的语义已经漂移。KOS2293 对照的 as-of 取“R2A `expires_at` + 1 年”（2027-12-31）。R2A 消费后它不再触发 KOS2293；对照之所以仍通过，只是因为 AUTH-R5（2027-03-31）和 BDA-R5（2026-12-31）为 `active`，且都早于该时刻。应与 Q-01 一并改为以顶层 AUTH 为对象。

基线对照：`717d06e` 本身在 3 个解释器上各 `Ran 362 tests` OK，`test_h01_validation.sh` PASS。

### 2.2 V-ARC 行、R5 allowlist、变异证明

- **V-ARC 行没有逐行定义（PD:71）。** V-ARC-1..10 只写了“对应 (1)–(9) 与 A-3 负向用例”，没有逐行给出命令、fixture、预期退出码或诊断码。“由现有覆盖测试核对”指 V-COV-1（`tests/test_kos_vrow_coverage.py`），它只要求每个 ID 出现在某个测试方法的 docstring 中（`kos_workspace_vrows.json` 的 description），并不核对断言内容。见 Q-02。
- **没有变异证明要求。** 承接的 R2F2-05 (1)（AS:2783）规定，变异规格须先在修复前的提交上证明存活。PD 对新增断言（archive 复算、fail-closed、append-only、P-5 计数）没有这项要求。见 Q-02。
- **R5 allowlist（PD:50、:96；P-10）。**
  - 它在它所约束的同一个 PR 的 c3 中新建，属于自我授权：被约束的 PR 自己定义约束。
  - 格式按 `kos_plan_r2_allowlist.json` 只到 step 粒度（`steps.<S>.paths` / `envelope_fields` / `lifecycle` / `sections`），无法表达“顶层 `authorization_refs`、`kos.planning` 只在 c1 改”。这一约束只能靠 §7.4 的人工核对。
  - `kos_plan_check` 接受任意 `--allowlist` 路径和新的 step 键（:438–475），工具层面可行。
  - 见 Q-11。

### 2.3 R5 测试清单、过时措辞指针、S10-Q-01

PD 只通过 [APR] 第 5、6 项映射到第 3.3 节（PD:58，`延后`），没有逐项列出：
- FIX2-Q-02 的 5 个存活变异：KPC:620（`AUTH_LIFECYCLE_TRANSITIONS`）、KLC:933、KLC:753、KW:1825、KW:1848（AS:2793 的 P3、P7 / A1、K5 / A2、K3 / A3、W2 / A4、W3 / A5）；
- QK14 定性、L3 / P2 / P5 冗余（AS:2793）；
- S10-Q-01（并入 WR:314 的 FIX1-Q-01 行，AS:2866、:2876）；
- WR 第七节 11 处过时措辞（FIX2-Q-05 / R2Rb-06，AS:2785–2786）。

[APR] 第 15 行对第 5 项的写法同样是概括。作为延后项可以接受，但其中两项与 S1 c3 直接相关：
- A-2 (6)(7)（PD:67）要给 `record_envelope_text` 增加 `limits` 参数并传给 `extract_kos_record`（KW:1833 起）。W3 / A5 的边界存活变异就在这个函数的 KW:1848（`len(payload.encode("utf-8")) > max_bytes`），W2 / A4 在 KW:1825（`kos_record_payloads`）。
- S1 c1 的 R2A 消费会让 `--assignment-diff` 用到 KPC:620 的迁移表，而 P3（反向迁移）是存活变异。

见 Q-03。

## 3. 重点 2：行号、引用、sha、digest 的准确性

**逐项核对一致（以 `717d06e` 为准）：**
- AS:521、:733–735、:786、:2288、:2582、:2587、:2783、:2785–2786、:2788、:2789、:2793–2794、:2799、:2874、:2878、:2880–2881、:2905–2909、:2913、:2945。
- P:79、:108–110、:146、:247–250、:266–270、:266–285（§4.3）、:276、:279、:451、:456–457、:489、:515、:580–581、:610。
- WR:175、:177–234（第四节 :177 至第五节末 :233，:235 起第六节）、:245、:302–304、:308–309、:313、:314。
- KW:756–768（`_ledger_branch_delete` :754–771）、:1555–1559、:1619–1628、:1687、:1753、:2165。
- PLAN:95、:97；CL:30–31；`ops/contract-registry.md`:196–232（exclusions 表的 begin / end 标记正在 :196 / :232）；[ARD]:19、:35；[R2AR]:14、:38。

**sha 与 digest：**
- **rows digest `3d04c999e2c7cb8530895ee0d672ee42aa40c0f9a06f2fa76c15be52abd27405`**（BD:8、BD:28、PD:83）：按 P:489 命令在 `717d06e` 上复算一致；`--digest` 工具给出同值（23 行）；P:489 在 `d68d1d6` 上的自检值 `36113dca…9606` 也一致。
- 4 个 box 原始输出（[APR] 第 13 项）复算一致：
  - `reconcile-T3-pr32-run1.json` `f460cef4…4308`（`reconcile-T3.log`：16:07:07–16:07:24，exit 0）；
  - `timeliness-postmerge-run1.json` `105eabaa…7fdee`（exit 1；`tool_result` 为 3 条 KOS3418 + KOS3106 `$events[pr_merge 23]`）；
  - `pr32-merged.json` `5018b02f…0a`；
  - `env-check-premerge.log` `a175fb9f…2b40`。
- AUTH-R5 中 PLAN / D / [ARD] 三个 binding 值与文件一致（DA:70–72）；PD-R5 / AUTH-R5 中 phase doc 的 sha 与 blob 一致（DA:5、:13）；BDA-R5 草案 sha 与 blob 一致（DA:5、:14）。

**不一致或不准确（各归入相应 finding）：**

| 草案位置 | 问题 | finding |
|---|---|---|
| PD:145（P-14） | 引用 AS:2938、:2945 作为“不落原 JSON”的先例；但 AS:2938 原文是“原文存 box，随下一次记录事件落库（与 squash、T3 同）”，AS:2939 X2 也写“合并后存 box、随下一次记录事件落库”，[APR]:23 第 13 项的性质栏是“记录（原字节，HD2-7）”。引用方向相反 | Q-04 |
| BD:59 | “不覆盖：……第 3 个起的 `r5-` 行”不准确：登记第 3 行后，**所有** `r5-` 行的谓词 1 都会失败（模拟见 Q-06） | Q-06 |
| PD:83 | “KW:1555–1559 必然判失败”：实测为 `unknown`，token `merge_authorization_unresolved`，receipt exit 2，不是 `fail` / exit 1 | Q-09 |
| PD:30、PD:138 | “c1 约 56.2 KB，为峰值”“归档后约 14 KB”“RES-23 释放后约 15 KB”：实测模拟分别为 c1 56151、c2 56292（真峰值）、cA 15253、cW 16171 | Q-10 |

## 4. 重点 3：大小估算

本 lane 自行运行的数据：
- `kos-ledger-check --size` 在 `717d06e` 上：envelope 55009 B，exit 1，只有 KOS3103。与 PD:30、PD:105 一致。
- 按现排版逐行计算：RES-8..22 共 41294 B，加 15 个分隔符 × 10 B = **41444 B**，与 PD:30 一致。RES-2..7 都没有 `pr_ref`，按 A-3 不可归档，P-1 正确；[APR] Q-6 的“21 行”是错的。

用 `--size` 工具模拟各状态：

| 状态 | envelope 字节 | 说明 |
|---|---|---|
| c1 | 56151 | `current_phase` 未改；S10 的 `current_phase` 为 678 B，R5 若写得更长，相应增加 |
| c2 | 56292 | 加 RES-24 `pr_ref`；**这才是峰值** |
| cA | 15253 | 归档 RES-8..22，含指针 |
| cW | 16171 | RES-23 `released`，`release_evidence` 约 914 B |

- 峰值距 61440 停止线约 5.1 KB，余量充足；距 65536 约 9.2 KB。
- 归档后约 15–16 KB，远低于 49152（KOS3103）。[ARD] A-4 生效后回到常规策略（PD:29），逻辑成立。
- **`--size` 必须每次推送都跑：** 是。PD:29、PD:39、PD:96 都已写明。
- PD:29 的停止规则写的是“任何提交”，但验证只在推送时对 head 运行。一次推送含多个提交时（c1 / c2 有可能），建议对 `base..head` 的每个提交都跑 `--size` 并记入 History。见 Q-10。

## 5. 重点 4：T2 / T3 / T5

**与 R2 规则一致的部分：**
- PD:88 沿用 P:266–285 / WR 第五节。
- T3：合并后 24 小时内 reconcile，报告随下一次记录事件落库（D-1b (i)，P:610）。
- T5：暂停 M-S1 与 M-REC（PD:79、:88），与 P:281 的 T5 破限处理一致。
- `--timeliness` 的代码口径：T2 是“删除 → 同 `res_id` 的第一个 `writeback_merge`”，T3 是“`pr_merge` → 第一个 `reconcile`”，各 +24 h，逾期报 KOS3105 / KOS3106。PD 的 RES-23 时点（删除到 S1 合并 ≤ 24 h）与 T2 口径一致。

**缺口：**
- **没有写 `--timeliness` 的预期结果（PD:96）。** 历史先例 PR #23（T5-REC-1，AS:1900）会让每一次运行都 exit 1，唯一阻止项是 KOS3106 `$events[pr_merge 23]`（S10 合并后的实测，box `105eabaa…`）。PD 没写“预期 = exit 1，只有 KOS3418 ×3 与 KOS3106 PR #23；任何其他 KOS3105 / KOS3106 即为 T5”，也没写事件文件的来源与落库（S10 用的是 box 上手工汇编的 `events-postmerge-run1.json`）。见 Q-08。
- **cW 的 24 小时窗口太紧（PD:53、:77）。** 从删除 RES-23 到 S1 合并的 T2 窗口内，要完成 cW 写回、两条 lane 的记录类核对、CI、Codex（≤ 60 分钟），可能还有第二次 Human 确认（见 Q-07）。PD 没写任一环节出现 finding 时如何不突破 T2（例如改走 record-only 写回或 T5 记录）。见 Q-07。

## 6. 重点 5：Codex 前提（Q-10、P-9）

**GET 核对（20:13）[APR] 第 15 项，全部属实：**
- `issues/32/comments` 只有一条 Codex 评论：`6054729506`，chatgpt-codex-connector[bot]，created 07:18:05Z = 15:18:05 +08:00，updated 07:24:09Z。表格写明 Completed `2026-10-08T07:24:08.959028Z`（15:24:08 +08:00），Commit `ca38a32`，trigger “PR opened”。
- `issues/32/reactions`：bot `+1`，07:24:12Z = 15:24:12 +08:00。
- `pulls/32/reviews` 为空，`pulls/32/comments` 为 0，评论 6054729506 上没有 reaction。
- PR #32 共 4 个提交：`ca38a32`（07:15:34Z）、`e5c9545`（07:19:44Z）、`4866bd4`（07:32:56Z）、`117f9f4`（08:02:19Z）。后三个确实未经 Codex review。

**判断：**
1. **只看 PR 上的 👍 不能证明“对最终 head 已完成 review”（PD:40 (6)）。** 同一用户对同一对象的同类 reaction 只能有一个；PR #32 上的 👍 是 15:24:12 对 `ca38a32` 的。之后即使 Codex 再次无 finding，PR 上也不会出现一个时间更晚的新 👍。可审计的证据应是摘要评论（`<!-- codex-pull-request-review-summary -->`，原地编辑）表格中 Commit = 最终 head 短 sha、Status Completed、完成时刻晚于请求评论；或者是请求评论自身上的 👍。
2. **60 分钟的起点、“无响应”与超时后果都没定义。** 起点应为请求评论的 `created_at`；PR 打开时的自动 review 以 PR 创建时刻为起点。“无响应”要区分：没有 👀、有 👀 但未完成、摘要未更新。超时后“停止并报 Human”之后，可选的出路（重新请求一次 / Human 逐字豁免并记入 History）需要写明。
3. **c1 推送时 PR 还不存在（PD:49 写明 c2 才在开 PR 后），** “每次推送后发 `@codex review`”（PD:39）对 c1 无法执行。应写明：PR 打开时的自动 review 算作 c1 / c2 的请求。
4. **可审计性：** 每次 merge 前用 GET 保存 `issues/<n>/comments`、`issues/<n>/reactions`、请求评论的 reactions、`pulls/<n>/reviews`、`pulls/<n>/comments` 的原始 JSON，文件名互不相同（S9-Q-02），sha256 记入 History。PD 没有这项要求。

见 Q-05。

## 7. 重点 6：P-14 机器输出落库

P-14（PD:145）默认“History 记 sha256、关键值与 box 路径，不落原 JSON”。问题：
- 这与已经记录在案的承诺相反：AS:2938、AS:2939 X2，以及 Human 已确认的 [APR] 第 13 项（性质栏“记录（原字节，HD2-7）”）。
- box 路径不持久，也不在仓库中，第三方无法复核。S9-Q-02 的教训正是原文缺失后 History 的说法没有支撑。
- 这些文件都很小（7630 B、10430 B、322 B，加上事件文件 5703 B 与环境清单），按原字节落库成本很低。

建议默认改为：原字节落库到 `docs/evidence/`（或 `docs/reviews/`），History 记路径与 sha256；可以与 4 个已复算的 sha 对照。见 Q-04。

## 8. 重点 7：JSON 块校验

**方法：**
- 从三份草案与 [ARD] 中提取全部 `json` 围栏（DA:33、DA:55、BD:14、[ARD]:44），另加 DA:24 的内联 `authorization_history` 项与 `phase_docs` 项。
- 用只依赖标准库的 JSON Schema 子集校验器，覆盖 `schemas/` 中实际用到的关键字：`type`、`enum`、`const`、`required`、`properties`、`additionalProperties`、`items`、`min/maxItems`、`uniqueItems`、`pattern`、`min/maxLength`、`minimum`、`$ref`、`allOf`、`anyOf`、`oneOf`、`not`、`if/then/else`；`format` 不校验。
- 该校验器先对 `717d06e` 上 23 个现有 KOS-WORKSPACE-001 记录自测，全部通过。

**结果：**

| 块 | `kos-record-v1` | 其他 |
|---|---|---|
| PD-KOS-WORKSPACE-001-PHASE-R5（DA:33） | 通过（未填占位也通过；时间占位只受 `format` 约束） | — |
| AUTH-KOS-WORKSPACE-001-R5（DA:55） | 照原样失败 1 处：`artifact_bindings[0].sha256` 是 `<R5 phase doc sha256>`，不匹配 `^[0-9a-fA-F]{64}$`（KOS2290 类）；填入 `f1fe7700…` 后通过 | exclusions 13 项与 R2A 完全相同，均在登记表“阶段 AUTH”列 |
| AUTH-KOS-WORKSPACE-001-R5-BRANCH-DELETE（BD:14） | 同上，`artifact_bindings[1].sha256` 占位；填入后通过 | extension 通过 `kos-resource-ledger-v1` 与 `kw.evaluate_resource_ledger`；`_ledger_branch_delete`（KW:754–771）接受 `bounded_class`（单个对象）与 `snapshot_commit`；exclusions 11 项正好是登记表 `delete_task_remote_branch` 的固定下限，与 R2 BDA 相同 |
| PD-KOS-WORKSPACE-001-LEDGER-ARCHIVE（[ARD]:44） | 通过 | — |
| `kos.planning` 追加 R5 `phase_docs` 项与 `authorization_history` 项 | — | `kos-planning-v1` 与 `kw.evaluate_planning` 均通过 |
| ledger 加 `archive` 指针（按 PD:62 形状） | — | 用 `717d06e` 的 schema 校验失败（`oneOf matched 0`），这是预期的：c3 改 schema 之后 cA 才写指针，PD:50–51 的次序正确 |

**其他：**
- 冻结的 `scripts/kos_validate.py` 不深入检查 `extensions` 内容，所以 `archive` 字段不会让冻结路径成为阻碍。
- c1 模拟中 4 个新记录都通过 validator（KOS2401 / KOS2402 / KOS2437 / KOS2290 均未出现）。
- AUTH-R5 scope 中的 `r5-rec-<n>-<slug>` 是模式文本，不是未填的值。
- BD:53、DA:86 已说明 sha 占位在 c1 写入时填写。建议 §7.4 加一项：落库后 `rg -n '<[A-Z0-9 ]+(sha256|git blob)>'` 必须无命中（Q-12）。

## 9. 承接条件与 BDA-R5 的 GET 核对

**承接条件：**
- 两项禁令：不解除（PD:25；DA:29、:47、:74；P-19 用 3 个 exclusion 覆盖）。符合 AS:2788。
- D-7：放在第 3.3 节，须逐字 D-7 确认并引用 PR2-2（PD:58，AS:2799）。符合。
- [ARD] A-1..A-5：映射完整（PD:92、第 3.4 节）。A-3、A-4 在 PD:70、:111 中逐项对应。
- S10-Q-01：列入第 3.3 节（PD:58）。S10-Q-02 已在 S10 c3 修正。S10 记录类核对报告与处置原文在 S1 c1 落库（PD:48，G-4 (3)）。符合。
- **G-3 预算写法（S9 处置 G-3，`docs/product-decisions/human-seen/2026-10-04-1250-S9-findings-disposition.md`:66–84）：** 该写法要求写明逐行预算表、超限后果（所有行谓词 1 失败）、“用满即停”与“任何情况下不得登记第 N+1 行”。BDA-R5 只写了 `max_rows` 2（BD:10），没有预算表、超限后果和停止规则；BD:59 对超限后果的描述也不对。见 Q-06。

**GET 核对（20:13）：**
- `branches/kos-workspace-001%2Fr2-s10-closeout`：`commit.sha` = `117f9f487934cfecf98c9cab1bfedd4c0b2f37d9`，`protected: false`。
- `pulls/32`：`state: closed`、`merged: true`、`head.sha` `117f9f4…`、`head.ref` 一致、`merge_commit_sha` `717d06e…`、`merged_at` 2026-10-08T08:05:38Z（= 16:05:38 +08:00）、`base.sha` `303e439…`。
- `ls-remote`：远端分支只有 `main` 与 RES-23，与 PD:105 E4 一致。没有 open PR。
- `rulesets` 返回 403（私有仓库 / 免费计划），符合 WR 第四节的 403 规则。
- before-SHA（DA:22、BD:31）、RES-23 的 head 与 merge（PD:48）均与实际一致。

**谓词模拟（c1 状态，RES-23 `pr_ref` 已补齐，观测值按上述 GET 构造）：**
- `evaluate_branch_delete_checked` 对 RES-23 + BDA-R5：谓词 1 通过（`whitelisted: true`，P-21 可行），谓词 2 / 3 / 5 / 6 通过，谓词 4 为 `unknown` / `merge_authorization_unresolved`，exit 2。
- 加入 RES-24（`#M-S1`）后谓词全部通过（`in_bounded_class: true`）。
- 再加 1 行 `r5-rec-` 后两行都通过。
- 加到第 3 行 `r5-` 时，RES-24、第 2 行和第 3 行**全部**在谓词 1 失败（`row_outside_snapshot_or_bounds`）。

## 10. P-1..P-24

| P | 意见 | 一句话理由 |
|---|---|---|
| P-1 | 同意 | RES-2..7 无 `pr_ref`，按 A-3 不可归档，已逐行复核；RES-8..22 = 41444 B 属实 |
| P-2 | 同意 | `res_ids` 是防复用核对所必需，约 150 B，对 15 KB 量级影响可忽略 |
| P-3 | 同意但附条件 | evidence 须原字节保存原行 JSON，`rows_sha256` 可按 P:489 算法复算，并写明 `res_id` 按字符串字典序排序（Q-13） |
| P-4 | 同意 | additive 可选字段；冻结的 validator 不检查扩展内容；须同步 kw 与 schema 的对拍测试 |
| P-5 | 同意 | 防止归档后名额复用；须同时写明超限后全类失败的语义（Q-06） |
| P-6 | 同意但附条件 | 解释合理，否则 S1 无法完成；§7.4 第 7 项须逐一列出核对过的未消费 AUTH 及其 `res_id_whitelist` / `bounded_class` |
| P-7 | 同意 | 先归档再删除 RES-23，峰值余量约 5.1 KB；但峰值实为 c2（Q-10） |
| P-8 | 同意但附条件 | 须写明确认中的 `--match-head-commit` 是 cW sha，还是 review 后的 head 加 cW 受限差异（Q-07） |
| P-9 | 同意但附条件 | 须定义起点、证据（摘要表 Commit 列，不是 PR 上的 👍）、无响应的判定与超时后的出路（Q-05） |
| P-10 | 同意但附条件 | 须有逐行 V-ARC 表、变异证明与 allowlist 内容锁定（Q-02、Q-11） |
| P-11 | 同意 | CL 列在冻结路径；CL:30–31 的替换按 CL-FIX G-2 并入第 6 项 |
| P-12 | 同意 | 与 PLAN:97 一致，每组独立 Decision + AUTH |
| P-13 | 同意但附条件 | 替代判据的事实已经 GET 核对；须写明谓词 4 的精确预期（`unknown` / `merge_authorization_unresolved` / exit 2），并保存 PR #32 GET 原文（Q-09） |
| P-14 | 异议 | 与 AS:2938、AS:2939 X2 与 [APR] 第 13 项“原字节”相反；box 路径不持久；应按原字节落库（Q-04） |
| P-15 | 同意但附条件 | 须补充“后备被重做占用后 REC-1 无行可用”的出路，并写明第 3 行导致全类失败（Q-06） |
| P-16 | 同意 | 晚于 BDA-R5，给 S1 留了余量；V-TPL-1 的 KOS2293 对照须改以顶层 AUTH 为对象（Q-01） |
| P-17 | 同意 | 绑定 [ARD] 原文便于触发 `design_digest_changed` 类核验；该文件在 c1 才落库，次序无碍 |
| P-18 | 同意 | c1 模拟中 `consumed` + `replaced_by` 合法；`supersedes_ref` 会使 R2A 变为 `superseded`，与 [R2AR] 不符 |
| P-19 | 同意但附条件 | 须写明 c1（PR 未开）无需评论、以 PR 打开时的自动 review 代替，以及 Codex 建议只在 DS 中处置、不在 GitHub 回复 |
| P-20 | 同意 | 沿用 PR2-12 先例；共享主机与账号的限制如实披露（见第 13 节） |
| P-21 | 同意 | 单个 `bounded_class` 限制属实（KW:756–768）；模拟中白名单使谓词 1 通过 |
| P-22 | 同意但附条件 | 2 与 [ARD]:19 一致；须按 G-3 写法补预算表、超限后果与停止规则，并更正 BD:59（Q-06） |
| P-23 | 同意 | 消费时点明确；BD:61 已写明“该行不存在或先到期”时的处理 |
| P-24 | 同意 | 第二个 binding 使 `phase_doc_digest_changed` 可以人工核验（工具不检查 binding，§7.4 为权威） |

## 11. Findings

### R5Ra-Q-01（High）：S1 c1 的顶层切换使 V-TPL-1 负向对照必然失败，修复所需的文件不在 S1 范围内

- **证据：**
  - PD:48（c1 切换）与 PD:50（c3 文件清单）都不含 `tests/test_kos_templates_scratch.py`。
  - DA:74 的 AUTH-R5 scope 限于“the files listed per sub-step in section 3.2”。
  - DA:24 写同一提交消费。
  - 测试 :91–102 写死 `KOS-WORKSPACE-001-R2.md`，期待 KOS2437；:119–149 的 FIX-2 对照也以 R2 AUTH 为对象。
  - 模拟 c1 在 3 个解释器上各 362 项中 1 项失败（第 2.1 节）。CI（`.github/workflows/tests.yml` 只跑 `tests/run.sh`）从 c1 起每个提交都会红，PD:40 的 merge 前条件 (1) 无法满足。
- **建议：**
  - 把 `tests/test_kos_templates_scratch.py` 加入 S1 c1 文件清单（以及据此展开的 AUTH-R5 scope），只允许把对照对象改为“Assignment 顶层 `authorization_refs` 所指的 AUTH”。最好从 Assignment envelope 读出，而不是再写死 R5，以免下一阶段再坏。
  - KOS2293 对照的 as-of 也改为基于该 AUTH 的 `expires_at`。
  - 给出变异证明：在 c1 记录上撤回改动则对照失败，改动后通过；并确认改动后的对照在 `717d06e` 记录上同样能检出 KOS2437。
  - 在 PD 第 6 节写明 c1 的预期测试结果（362 + 新增项，全部 OK）。

### R5Ra-Q-02（Medium）：V-ARC 行没有可执行的定义，也没有变异证明要求

- **证据：** PD:71；PD:96 只写“cA 起加 archive 复算”；V-COV-1 只核对 docstring 中的 ID（`tests/fixtures/kos_workspace_vrows.json` 的 description）；承接规则 AS:2783 R2F2-05 (1)。
- **建议：** 在 PD 第 3.4 节或第 6 节加一张 V-ARC-1..10 表，每行写明 fixture、命令（例如 `kos-ledger-check --closeout|--consistency --accept-proposed` / 单元测试名）、预期 exit code 与诊断码或 token，至少覆盖：
  - 指针 count / res_ids / digest 篡改 → fail-closed；
  - evidence 文件缺失或不可读 → fail-closed；
  - 已归档 `res_id` 重新出现在 `rows` 或被复用 → 失败；
  - 反归档 → 失败（`--assignment-diff`）；
  - `live` 行、缺 `pr_ref` 键、被未消费 AUTH 点名的行不可归档；
  - A-2 (5) 存在 `cleanup_task_resources` AUTH 时失败；
  - P-5 计数包含已归档行；
  - Profile `limits` 生效、无 Profile 时回落 65536 / 24；
  - schema 接受 `archive`、拒绝未知键。

  对每个新增断言要求变异证明：变异在实现前的提交上存活，在 S1 head 上被杀死；原文保存在 box，文件名互不相同。

### R5Ra-Q-03（Medium）：R5 测试清单只是概括性延后，而 S1 c3 正好改动其中两个存活变异所在的代码

- **证据：**
  - PD:58、:92 只写“R5 测试清单（第 5 项）”“S10-Q-01”“WR 第七节（第 6 项）”。
  - PD:67 要改 `record_envelope_text` / `extract_kos_record` 的上限路径。W3 / A5 = KW:1848，W2 / A4 = KW:1825（AS:2793）。
  - c1 的 R2A 消费会用到 KPC:620 的迁移表（P3 反向迁移存活）。
- **建议：**
  - 在第 3.3 节逐项列出指针：KPC:620、KLC:933、KLC:753、KW:1825、KW:1848；QK14；L3 / P2 / P5；反向迁移负向测试（AS:2783）；S10-Q-01（WR:314、AS:2866）；11 处过时措辞（AS:2785–2786）；R2S7-05（AS:2288）。
  - 把 W3 / A5 的边界用例（恰为上限通过、上限 + 1 失败，分别在默认上限与 Profile 上限下）并入 S1 c3 的 V-ARC，因为该改动直接经过 KW:1848。
  - 其余仍按第 3.3 节延后。

### R5Ra-Q-04（Medium）：P-14 与已记录的承诺相反，机器输出没有按原字节落库

- **证据：** PD:145（P-14）、PD:48（“机器输出按 P-14”）；AS:2938（“原文存 box，随下一次记录事件落库”）；AS:2939 X2；[APR]:23 第 13 项“记录（原字节，HD2-7）”；S9-Q-02（DS:1026）。
- **建议：**
  - 把 P-14 默认改为原字节落库：T3 reconcile JSON / log、`--timeliness` JSON 与事件文件、`pr32-merged.json`、merge 前环境清单、`main` push run 清单、c3 的 `--assignment-diff` 输出。路径例如 `docs/evidence/KOS-WORKSPACE-001-R2-S10-postmerge/`，History 记路径与 sha256。
  - 4 个已在 [APR] 列出 sha 的文件经本 lane 复算一致，可直接对照。
  - R5 自己的机器输出也按同一规则，文件名互不相同。

### R5Ra-Q-05（Medium）：Codex 条件的证据、时间窗与无响应路径没有定义，PR 上的 👍 不能证明最终 head 已 review

- **证据：** PD:39、PD:40 (6)、PD:140（P-9）、PD:49（c2 才开 PR）。GET：PR #32 上唯一的 👍 是 15:24:12 +08:00 对 `ca38a32` 的；摘要评论原地编辑，表格有 Commit 列；reviews 与 pull comments 都为空。
- **建议：**
  - **证据：** 以摘要评论表格中 Commit = 最终 head 短 sha、Completed、完成时刻晚于请求为准；或以请求评论上的 👍 为准。PR 上的 👍 只作辅助。
  - **起点：** 请求评论的 `created_at`；PR 打开时的自动 review 以 PR 创建时刻为起点。
  - **无响应：** 60 分钟内摘要表没有对应该 head 的 Completed 行。
  - **超时出路：** 允许重新请求一次，或由 Human 逐字豁免并记入 History；否则停止。
  - **c1：** PR 未开时无需评论。
  - **留存：** 每次 merge 前保存 5 个端点的 GET 原文（comments、PR reactions、请求评论的 reactions、reviews、pull comments），sha256 记入 History。

### R5Ra-Q-06（Medium）：有界类别超限后整类失效，后备行可能导致 REC-1 死锁，BDA-R5 没有 G-3 式预算

- **证据：**
  - BD:10、BD:59、BD:45；PD:36（P-15）、PD:54、PD:111 X6；[ARD]:19。
  - KW:1619–1628 的计数不论 state，`in_class` 要求计数 ≤ `max_rows`。
  - 模拟：第 3 行 `r5-` 登记后 RES-24 等三行全部在谓词 1 失败。
  - G-3 先例：S9 处置 :66–84。
- **建议：**
  - 在 BDA-R5 正文按 G-3 写法补上：
    - 预算表：第 1 行 RES-24（S1）；第 2 行 REC-1 或 S1 重做，二者择一；
    - 超限后果：所有 `r5-` 行谓词 1 失败，RES-24 也不能删；
    - 停止规则：任何情况下不得登记第 3 行 `r5-`；
  - 更正 BD:59。
  - 在 PD 写明：若后备被 S1 重做占用，REC-1（X6 生效确认所必需）没有可用的分支行。此时须停止并请 Human 决定，例如另立 Decision 与新的有界类别，或改用其他承载方式。同时写明关闭未合并的 RES-24 分支如何处理（它在 BDA-R5 下因 `pr_not_merged` 不可删）。

### R5Ra-Q-07（Medium）：M-S1 的 Human 确认指向的 head 与实际 merge 的 head 不一致，且 T2 窗口内没有出现 finding 时的出路

- **证据：** PD:53（Human 确认“指名 review 后 head”，之后删除、写回 cW，再以 `--match-head-commit` cW 合并）；PD:77 与 DA:21（确认须“写明 `--match-head-commit` sha”）；PD:83（删除到 S1 合并 ≤ 24 h）。
- **建议：**
  - 二选一并写明：(a) cW 推送后再请 Human 逐字确认一次，写明 cW sha；或 (b) 第一次确认即授权 cW，但 cW 相对 review 后 head 的差异限定为 RES-23 行字段、receipt、reconcile 输出与 History 追加，并由 §7.4 逐项核对。
  - 写明 T2 窗口内（lane 记录类核对或 Codex 出现须修正的 finding、CI 失败）的出路：按 D-1 改走 record-only 写回，或按 T5 记录并暂停。
  - 建议先确认两条 lane 记录类核对的时间预算，再删除。

### R5Ra-Q-08（Medium）：`--timeliness` 没有预期结果和事件来源，KOS3106 PR #23 先例没有写入

- **证据：** PD:88、PD:96；box `timeliness-postmerge-run1.json`（`105eabaa…`）：exit 1，唯一阻止项 KOS3106 `$events[pr_merge 23]`；AS:1900 T5-REC-1。
- **建议：** 在 PD 第 6 节写明：
  - 预期为 exit 1，只有 3 条 KOS3418 与 KOS3106 PR #23（T5-REC-1 先例，已 resolved）；
  - 任何其他 KOS3105 / KOS3106 / `deletion_time_unknown` 即为 T5，暂停 M-S1 / M-REC；
  - 事件文件的来源（GitHub GET / activity API）与汇编方法，事件文件原字节落库（Q-04）；
  - 每次合并后、每次删除写回后各运行一次。

### R5Ra-Q-09（Low）：RES-23 谓词 4 的“预期差异”没有写成可以机械核对的值

- **证据：** PD:83、PD:41、BD:58。模拟结果：谓词 4 = `unknown`，token `merge_authorization_unresolved`，receipt `exit_code` 2；谓词 1 / 2 / 3 / 5 / 6 通过。
- **建议：** 把“工具失败”改为上述精确值，并写明 receipt 中任何其他非 pass 谓词、或谓词 4 的其他 token，都立即停止。替代判据所用的 PR #32 GET 与分支 GET 原文按原字节保存。

### R5Ra-Q-10（Low）：大小估算的峰值与归档后数值不准，`--size` 只对推送 head 运行

- **证据：** PD:30、PD:138；模拟 c1 56151、c2 56292、cA 15253、cW 16171；PD:29 写的是“任何提交”。
- **建议：** 把峰值改为 c2，约 56.3 KB；归档后改为约 15.3 KB，RES-23 释放后约 16.2 KB（注明 `current_phase` 长度会影响结果）。每次推送对 `base..head` 的每个提交都运行 `--size`。余量（约 5.1 KB）充足，结论不变。

### R5Ra-Q-11（Low）：R5 allowlist 自我授权，粒度不足以表达“只在 c1”

- **证据：** PD:50（c3 新建 `kos_plan_r5_allowlist.json`）、PD:96、PD:37（“只在 S1 c1”的字段）；allowlist 结构只到 step 级别。
- **建议：**
  - 在 PD 中逐项写出 allowlist 内容（paths、`envelope_fields`、`sections`、`authorization_ref`），使 Human 确认 PD 即锁定 allowlist 内容；或在 S1 R 处置中由 Human 按 sha 确认该 fixture。
  - §7.4 第 2 项增加“逐提交 diff：顶层 `authorization_refs`、`kos.planning`、Stage dependencies 只在 c1 改动”。

### R5Ra-Q-12（Info）：AUTH-R5 与 BDA-R5 的 JSON 照原样不符合 schema（sha 占位）

- **证据：** DA:69、BD:29（`<R5 phase doc sha256>`）；DA:86、BD:53 说明 c1 写入时填。
- **建议：** 可以接受（值已确定为 `f1fe7700…`）。§7.4 增加一项：落库后 `rg -n '<[^>]*(sha256|git blob|确认|签发)[^>]*>'` 在新记录中必须无命中。V-TPL-1 的 KOS2290 也会兜底。

### R5Ra-Q-13（Info）：`rows_sha256` 的排序口径应写明为字符串字典序

- **证据：** PD:62 写“按 `res_id` 排序……与 P:489 同一算法”；P:489 的 `key=lambda r: r["res_id"]` 是字符串排序（"RES-10" 排在 "RES-8" 之前）。
- **建议：** 写明“按 `res_id` 字符串字典序”，避免实现按数字排序而产生不同的 digest。V-ARC 加一例 RES-8 与 RES-10 混排的 digest 用例。

**finding 汇总：** High 1（Q-01），Medium 7（Q-02..Q-08），Low 3（Q-09..Q-11），Info 2（Q-12、Q-13），共 13 项。

## 12. 副作用

- **git：** 在本 lane 的 clone `/workspace/kos-ws-001-review/repo` 上 `git fetch`（20:09、20:13），只更新 remote-tracking refs。HEAD 仍为 `d68d1d6da54c25878b719431c0b487104769337a`，工作树干净，无 `.pyc` / `__pycache__`。没有提交、推送或 PR，没有 GitHub 评论。没有 Accept 任何 Decision，没有签发或消费任何 AUTH。
- **GitHub GET（账号 `shchnk1103`，只读）：**
  - `branches/kos-workspace-001%2Fr2-s10-closeout`；
  - `pulls/32`、`pulls/32/commits`、`pulls/32/reviews`、`pulls/32/comments`；
  - `issues/32/comments`、`issues/32/reactions`、`issues/comments/6054729506`、`issues/comments/6054729506/reactions`；
  - `pulls?state=open`、`rulesets`（403）、仓库元数据；
  - `git ls-remote`。
- **只读访问：**
  - `/workspace/kw001/human-seen/` 下的 [APR]、[ARD]、[R2AR]、S10 处置与三份草案；
  - `/workspace/kw001/s10-work/post/`、`/workspace/kw001/s10-work/env/env-check-premerge.log`（只读、只计算 sha 与读内容）；
  - 未触碰 `/workspace/kw001/kos-agent-kit`。
- **未读取的 Architecture lane 文件：** `R5-Ra-architecture.md`、`r5ra/`、`r2s10/`、`r2rb/` 均存在，本 lane 未读取。
- **临时文件：**
  - `/workspace/kos-ws-001-review/tmp-r5/`：`717d06e` 的 git-archive 副本 `tree/`、c1 模拟 `c1tree/`、大小模拟 `sim/`、辅助脚本、测试日志；
  - TMPDIR `/dev/shm/kq-r5`；
  - 两处均在写完本报告后删除（见回报）。
  - Python 一律使用 `-B` 与 `PYTHONDONTWRITEBYTECODE=1`；辅助脚本放在可执行目录 `tmp-r5/`；没有设置全局 `GIT_DIR`；没有安装任何东西，没有删除 `tmp-r5`、`/dev/shm/kq-r5` 以外的任何东西。
- **写入：** 只写了本文件 `/workspace/kos-ws-001-review/R5-Ra-quality.md`。

## 13. 独立性披露

本 lane 与执行线共用同一台 box（文件系统与机器状态共享）和同一个 GitHub 账号 `shchnk1103`。本 lane 只使用自己的 clone，只做 GET 与 `git fetch`，读执行线的 box 文件时只读。上述限制与 PR2-12 先例相同，P-20 对独立性的认定以此为前提。

## 14. 收尾

- **已授权：** 无新的授权。本 review 只依据 [APR]（Human 19:57 确认，方案 A，Q-4）进行只读 R-a 审阅。三份草案都还是草案：AUTH-R5、BDA-R5 未签发，R2A 未消费，没有授权任何分支、推送、PR、`@codex review` 评论、删除或 merge。
- **待授权：**
  1. Executor 按本报告出 Rev 2（至少修正 Q-01..Q-08），按 PD:128 的顺序重算三份 sha；
  2. 两条 lane 做 Rev 2 增量复核；
  3. Human 处置本报告 13 项 finding，并对 Rev 2 批准文本做逐字确认（HD2-7），P-14 须按本报告的异议另行答复；
  4. 之后才是 R5 S1 Entry（E1–E6）。
- **Blocker：** R5Ra-Q-01（High）。按现稿确认并执行，S1 从 c1 起 CI 必然失败，且修复所需的测试文件不在 AUTH-R5 scope 内，所以它是“交 Human 确认之前”的 blocker，不是 R5 整体的 blocker；修正方式明确、范围小。没有其他 blocker。
