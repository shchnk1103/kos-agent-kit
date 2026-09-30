# KOS-WORKSPACE-001 R1 Quality Review：round 2（复审）

- reviewer_ref：Grok Bot agent 'KOS Quality Reviewer'
- 轮次：阶段 R1 的 round 2 re-review（Quality lane）
- 基线 → 冻结输入：`1d66d9922b6b7046b71bdf3a75556a5c3b43fd5e` → `5dba7c3d43fc19016e1bd39eb861d5404fc68da8`（PR #14 squash，merged 2026-09-30 09:34:59 Asia/Shanghai）。审阅时 `origin/main` 恰为 `5dba7c3`，未前移。PR #14 head `386b4bbec62e4a3d68ac92985f870baf769e0021`，其 tree `fa4eac72…` 与 `5dba7c3` 的 tree 相同。
- 日期：2026-09-30，约 09:37–09:50 Asia/Shanghai
- round 1 依据：`/workspace/kw001/reviews/KOS-WORKSPACE-001-R1-quality-review.md`（sha256 `0de03ac7961f507bbff445a2a3cf21b0082293398e767a3d7ba9d4afb478ab32`，与仓库 `docs/reviews/KOS-WORKSPACE-001-R1-quality-review.md` 逐字节相同，`cmp` 一致）
- 取数方式：box 上 `gh` 已登录（账号 `shchnk1103`，scopes 为 repo / workflow / read:org / gist）。只读操作：`gh repo clone` 到 `/workspace/kos-ws-001-review/repo`，`git fetch refs/pull/*/head`（为取得不在 main 上的 `320cbad`），以及 `gh api` GET。没有 push，没有开 PR，没有评论，没有写 GitHub。
- 证据等级：
  - **Quality 独立复现**：全部 sha256 与 git blob；plan Rev 1 与 `320cbad` 逐字节比对；`bash tests/run.sh`；Kit 根与 scratch-root validator（第 4–7 步）；`git diff --check`；相对链接扫描；GitHub 分支、PR 事件、check-runs、workflow runs、CI job 日志中的测试计数；box `hostname` 与 RES-1 路径。
  - **只读核对**：设计 Rev 3、plan Rev 3、Assignment、5 份 Decision、AUTH、处置记录、验证记录、workflow 文件。
  - **没能核验**：Human 在会话中实际看到的处置草案是哪个版本（见 R2-Q-01）；分支 RES-5 的真实创建时间（GitHub 不提供分支创建时间）；branch protection 或 rulesets（API 返回 403，理由是私有仓库需 GitHub Pro）。
- 独立性：没有引用 Executor 或 Architecture lane 的结论。同目录下另有其他 agent 的文件（`REPORT.md`、`compare-r2.json`、`src*`），本审阅没有读取也没有依赖（只在最初 `ls`/`head` 目录时看到 `REPORT.md` 的前约 600 字节标题）。

## 总体结论：Bounded Pass with conditions

round 1 的两个 High 都已解决。
- Q-01：设计 Rev 3 定义了 reconcile 的时点、方法、确定性报告字段、落点和只读性，还有 `observed_absent` 状态、`release_evidence` 必填、台账外删除 24h 回写，并有 V-L01-7 与执行者 `kos-ledger-check --reconcile`。RES-2 的更正与 GitHub 实况逐项一致。
- Q-02：22 个 V 行都有 R2 交付物中的 opt-in 执行者，R2 Exit 不再需要 validator advisory。

新绑定的 5 个文件，sha256 与 blob 全部复算一致；plan Rev 1 原字节与 `320cbad` 逐字节相同；`tests/run.sh` 为 72 OK；scratch-root 的 diagnostics 只剩 `KOS2006`；新 CI 在 PR head 与 `5dba7c3` 上都已运行且 success（各 72 OK）。

结论仍是有界的，原因如下：
1. 两项已知的记录遗留确实存在（RES-5 仍记 `live`；History 没有记 squash `5dba7c3`）。而且回写它们本身需要一次新的 merge 授权。
2. 新发现 3 项 Medium：HD-6/HD-8/HD-10 与“按你的建议”之间的可追溯性；R1 / R2 Exit 的 verdict 词汇不一致；承载 PR 的分支无法在其自身 PR 中如实记账。
3. QC3 只算部分解决。

没有 Blocker。

本轮条件（建议在 Human 接受 `PD-KOS-WORKSPACE-001-APPROACH-2` / `PD-KOS-WORKSPACE-001-PLAN-REV3` 并作 R1 closeout 之前处置为 fix / accept / tech_debt:<ID>）：
- **RC-1**（R2-Q-04、R2-Q-05）：一次 record-only 更正。回写 RES-5（`live` → `observed_absent` → `released`，附 `release_evidence`），并在 History 补记 squash `5dba7c3…` 与 CI run ID。此事需要 Human 单独授权 merge。
- **RC-2**（R2-Q-01）：Human 逐字补确认 HD-6、HD-8、HD-10 的具体内容，或者把 Human 当时看到的草案原字节连同 sha256 落库并在 HD 记录中引用。
- **RC-3**（R2-Q-02）：写明跨 lane 的 verdict 等价与排序（Quality 的“Bounded Pass with conditions”与 R1 Exit (3)、R2 Exit 的关系）。
- **RC-4**（R2-Q-03）：规定承载分支的记账规则。可以写入 R2 phase doc（carried → R2），但须在处置记录中登记。

说明：plan R1 Exit (3)（`docs/design/kos-workspace-001-plan.md:52`）要求 round 2 的条件“不指向阶段 R1”。RC-1 与 RC-2 指向的是 R1 的记录。按处置记录 §7（`docs/reviews/KOS-WORKSPACE-001-R1-disposition.md:205-206`），Assignment 的记录类更正“只需 link / diff 核对”。RC-1、RC-2 完成后，是否因此视作满足 Exit (3)，由 Human 决定（与 RC-3 相关）。

## 1. round 1 finding 与条件的 round 2 状态

行号均基于 `5dba7c3`。缩写：D = `docs/design/kos-workspace-001-resource-ledger-lease-planning.md`，P = `docs/design/kos-workspace-001-plan.md`，AS = `docs/assignments/KOS-WORKSPACE-001.md`，AP = `docs/product-decisions/KOS-WORKSPACE-001-approach.md`，PA = `docs/product-decisions/KOS-WORKSPACE-001-plan-approval.md`，AP2 = `…-approach-2.md`，PA3 = `…-plan-approval-rev3.md`，HD = `…-R1-human-decisions.md`，AUTH = `docs/authorizations/KOS-WORKSPACE-001-plan-only.md`，DISP = `docs/reviews/KOS-WORKSPACE-001-R1-disposition.md`，EV = `docs/evidence/KOS-WORKSPACE-001-R1-revision-verification.md`，WF = `.github/workflows/tests.yml`。

| 项 | round 1 严重度 | round 2 状态 | 证据（5dba7c3） | 剩余建议 |
|---|---|---|---|---|
| Q-01 | High | **resolved** | 机制：D:121-123（台账内资源的删除只能二选一，台账外删除须 24h 内回写）；D:133-135（唯一 writer，其他 host 的观察经 handoff 提交）；D:152-153（`observed_absent`、`release_evidence` 必填，禁止无证据从 `live` 直接变 `released`）；D:204-206（转移规则）；D:218-227（Reconcile：时点为 handoff / phase_exit / PR 合并后 24h / Snapshot 前 / closeout 开始；方法；报告字段 `res_id/recorded_state/observed/drift/observer/observed_at/method`；落点；只读）；D:231（closeout 次序含 reconcile）；D:622（V-L01-7 → `kos-ledger-check --reconcile`）；P:63（R2 交付 `kos-ledger-check`）。谁执行：台账 writer（D:123、D:133）。何时触发：D:220-221。可测：V-L01-7。RES-2：AS:43-61 已为 `released` 并附 `release_evidence`（`released_by: shchnk1103`；方法写明 merged 22:35:32、head_ref_deleted 22:35:36，删除不符合登记的 trigger）。实测一致：PR #10 事件 merged `2026-09-29T14:35:32Z`（22:35:32 +08:00）、head_ref_deleted `14:35:36Z`（22:35:36 +08:00，actor shchnk1103）；`branches/docs%2Fkos-workspace-001-design` 为 404；`git/matching-refs/heads` 只有 `refs/heads/main`；`delete_branch_on_merge: false`。RES-3 / RES-4 的时间与 PR #11 / #13 的 created / merged / deleted 事件逐秒一致。 | 机制已到位。但同类漂移立刻在 RES-5 上重现，round 2 handoff 前也没有按 D:220 做 handoff 时点的 reconcile（R2-Q-04）。另有结构问题见 R2-Q-03。AS:369-380 的 reconcile 记录是散文，不是 D:223-224 规定的确定性报告字段（R2-Q-12）。 |
| Q-02 | High | **resolved** | D:609-637：22 个 V 行（V-L01-1..9、V-L02-1..8、V-F01-1..3、V-X-1、V-MIG-1）都有“Executor（R2）”列，执行者只有 `kos-ledger-check`（`--closeout` / `--ready` / `--reconcile`）、`kos-cleanup`、`kos-sim`（fake adapter）、`kos-plan-check` 四种，全部在 R2 Deliverables（P:63）里；D:599-607 写出 V-MIG-1 的输入组合与期望；P:66 的 R2 Exit 按该列执行，并写明“不需要 validator advisory”；validator advisory 移到 R5（P:95，D:583）；hosted CI 已存在（WF），R2 Exit 中“hosted CI 通过”可执行。 | Info：opt-in 工具只能“报告 / 非零退出”，V 行中的“阻止 ready/closed”宜在 R2 phase doc 中写成“非零退出并输出 token”；D:639-640 要求补充的 V 行也应纳入 R2 Exit 的“每一行”。 |
| Q-03 | Medium | **resolved** | AP:121-137 Design binding addendum：`320cbad`、blob `59341ba555ce21573b7d2d8b07da8e375326bbc1`、sha256 `0896…44c2`，本轮用 `git rev-parse 320cbad:<path>` 与 `sha256sum` 复算一致；D:682-688 为 Revision log，Rev 2 删去 merge 被追认为 substantive；D:673-674 恢复 merge；AP2:16、AP2:45-53 以 path + sha256 + blob 绑定 Rev 3（复算一致）。 | 设计 Rev 1 原字节没有落库到 main（AP:136），与 D:521-522 的规则不一致，见 R2-Q-07。 |
| Q-04 | Medium | **resolved** | P:33-41 内联 Revision rule，不依赖 proposed F-01：Executor 不能自行定案 editorial，须附相对已批准 blob 的 diff，由独立 reviewer 或 Human 事后确认，确认前绑定为 `UNKNOWN`；D:532-542 同义；P:108 记载 Rev 2 editorial 由 Quality R1 独立确认，与 round 1 结论一致。 | plan 与设计两处规则文本不完全一致，见 R2-Q-08。 |
| Q-05 | Medium | **resolved** | D:150、D:163-173：`retention` 改为结构化对象，4 个 JSON 示例，`until.event` 有枚举，未列出的 event 阻止删除与 closeout。 | JSON Schema 按计划 carried → R2（DISP:192）。 |
| Q-06 | Medium | **resolved** | D:138-157 字段 / 类型 / 必填表；D:143 `kind` 含 `lease`，并有 adopter 扩展点；D:156 `receiver`；D:42-44 version 规则（`1.0-proposed` / `1.0`）；D:175-196 合法行 JSON 示例。 | JSON Schema carried → R2。 |
| Q-07 | Medium | **resolved** | D:199-216 完整转移表（含 `retained` 的出边，守卫命中后一律 `release-failed`，只有 dry-run 不改状态）。 | — |
| Q-08 | Medium | **partially**（剩余部分已明确 carried → R2） | D:452-474：owner 身份含 `pid_start_time` / `boot_id`；`expires_at = heartbeat_at + ttl_seconds`；原子获取；非 owner 续约被拒；mode 兼容；reclaim 记录的内容；D:630-632 为 V-L02-6/7/8。 | lease JSON Schema、心跳间隔、reclaim 记录的路径与格式仍未定义（D:474）。已列入 P:64 与 DISP:184，R2 phase doc 必须固定。 |
| Q-09 | Medium | **resolved** | D:417-439：`needs` + `env_policy` + 通用 `reservations[]`，按 policy 给出必填矩阵；AS:115-120、AS:241-247 自用格式同步。 | — |
| Q-10 | Medium | **resolved** | D:290-309 列出 18 个固定下限 token（本轮逐个计数为 18），含 `symlink_or_root_escape`、`virtual_or_foreign_mount`、`recent_write_24h`、`open_files`、`keep_row`、`other_task`；D:339-340 写明“六项”作废，adopter 只能增加。 | Info：cleanup 的固定下限不含 `tag`（plan_only AUTH 含），可考虑补入。 |
| Q-11 | Medium | **resolved** | D:345-350：receipt 消费模型，AUTH 在任务期内保持 `unconsumed`，最后一次执行后才 `consumed`；`resource_ledger_changed` 收窄，新增行不触发。 | — |
| Q-12 | Medium | **partially**（已按 QC4 允许的方式 carried → R2） | D:392（`--ignored`）、D:393（远端删除移出 apply）、D:396（工具不可用时 fail-closed）、D:398（force）、D:399（orphan）已落实；D:403-405 写明其余判定由 R2 phase doc 完成。 | 挂载检测、时间戳种类与递归、symlink / TOCTOU、squash 后的分支判定，以及虚拟挂载、orphan、force 的 V 行仍待 R2（P:64，DISP:178-180）。 |
| Q-13 | Medium | **resolved** | D:544-555：docs-only 以路径 allowlist 定义并排除 authority-bearing 路径；“根因清楚”须写明证据与认定人；资格逐项勾选；出现第二阶段或环境需求即退出 fast path；仍需 L-01 台账。 | Info：“adopter 声明为普通文档的路径”的声明位置尚未指定。 |
| Q-14 | Medium | **resolved** | P:52：R1 Exit 5 项可测条件与记录路径 `docs/reviews/`；P:53：Verification 改为 scratch-root 方法，期望 diagnostics 恰为 `KOS2006`（本轮复现一致）；P:86-87：故意冲突测试与“每个 revision 分类并经 reviewer 确认”随 R3/R4 移交 adopter（non-binding 建议）。 | verdict 词汇不一致，见 R2-Q-02。 |
| Q-15 | Medium | **resolved** | EV 全文（命令、`KOS_AS_OF`、结果、证据等级 `Executor-recorded`）；AS:166-168 更正“CI 绿”；WF 已运行（见 §4）。 | EV 的运行时间与提交时间矛盾；hosted CI 的结果仍未入库（R2-Q-09）。 |
| Q-16 | Low | **resolved** | AS:33 `host: "grok-bot-vm-405893368"`，本轮 `hostname` 实测一致；RES-1 路径 `/workspace/kw001/kos-agent-kit` 存在（HEAD 在 main）；AS:251-261 Markdown 台账为全长 SHA，并声明省略 `release_evidence` 列。 | Info：retention 在 Markdown 中写成 `ephemeral`，envelope 中是对象，超出 D:130 允许的显示差异（R2-Q-11）。 |
| Q-17 | Low | **resolved** | AUTH 已签发（AUTH:3-27）；AS:15 引用它；scratch-root 复现结果中没有 KOS2402 / KOS2437；把 `issuer_role` 改掉的负向对照出现 KOS2437（§4）。 | 消费路径与 KOS2436 冲突，见 R2-Q-06。 |
| Q-18 | Info | **open**（carried → R2，已登记） | 本轮只重定义了 `resource_ledger_changed`（D:349-350）与 `environment_lease_lost_or_expired`（D:449）；新增的 `independent_review_findings`、`design_digest_changed`、`plan_digest_changed` 等 trigger 仍没有词汇定义（AP2:11、PA3:89、AUTH:11）。P:64 与 DISP:193 已登记。 | R2 phase doc 给出 trigger 词汇表，并写明 trigger 命中后由谁、如何 revalidate。 |
| Q-19 | Info | **resolved** | AS:320-322 写明复核访问方式（私有仓库，需要有读权限的已认证账号）。 | — |
| QC1（Q-01 条件） | — | **resolved** | 同 Q-01：机制已定义，RES-2 已按实况更正。 | RES-5 属于新的遗留（R2-Q-04），不算 QC1 回退。 |
| QC2（Q-02 条件） | — | **resolved** | 同 Q-02：所有 V 行都有执行者，没有行被移出 R2 Exit（DISP:142）。 | — |
| QC3（Q-03 / Q-04 条件） | — | **partially** | 设计 digest 绑定（AP 附录、AP2）与 Revision log（D:682-688）已完成。“editorial 规则以哪份文件为准”只写在 DISP:143（“规则以 Plan ‘Revision rule’为准（HD-3）”），被绑定的 plan / 设计正文中没有这句优先级声明；DISP:143 引用的 HD-3 讲的是恢复 merge，不涉及规则优先级，引用有误。 | 在 P:33-41 与 D:532 写明优先级，或让设计直接引用 plan 的规则；修正 DISP:143 的 HD 引用；统一两处文本（R2-Q-08）。 |
| QC4（Q-05..Q-13 条件） | — | **resolved** | DISP:119-127 逐条给出处置；Q-05/06/07/09/10/11/13 的语义已在 D 中落实；Q-08、Q-12 的实现规格列入 P:64 “Required phase-doc inputs” 与 DISP:175-193。 | R2 phase doc 须逐条复述 carried-forward 清单（P:64 已要求）。 |

计数：19 个 finding 中 resolved 16、partially 2（Q-08、Q-12）、open 1（Q-18，已 carried）；4 个条件中 resolved 3（QC1、QC2、QC4）、partially 1（QC3）。合计 23 项：resolved 19、partially 3、open 1。

## 2. 新发现（diff `1d66d99..5dba7c3` 引入或暴露）

| ID | 严重度 | 文件:行 | 问题 | 建议 |
|---|---|---|---|---|
| R2-Q-01 | Medium | HD:45-48、HD:64、HD:66、HD:68；AUTH:20；box 上的草案 `/workspace/kw001/reviews/KOS-WORKSPACE-001-R1-disposition-draft.md`:49、:51、:53（mtime 2026-09-29 23:19:33 Asia/Shanghai，sha256 `5b8f487e04f534d33bec2555dc2110b38ff43884e87d87e32628afd2722f8d09`） | Human 的逐字确认是“12 项全部按你的建议定”，HD:47-48 把它映射到草案 §2 的“Executor 建议”一栏。但 box 上唯一一份草案中，HD-6 写的是“由 Human 判定”，给出的选项是“Human 签名声明或另一账号 review”，并没有“会话确认逐字记录”这一机制；HD-8 只列了选项 (a) 签发 / (b) 维持悬空并 accept，没有表明倾向；HD-10 写的是“Human 决定；若不引入，改写表述即可”。定稿里这三项的具体内容（会话确认机制、签发 plan_only AUTH、引入 CI）无法从落库材料追溯到某条“建议”。其中 HD-8 支撑唯一一份 AUTH（AUTH:20），HD-6 决定今后根 Decision 的确认机制。草案不在仓库里；本审阅无法核实 Human 在会话中看到的是否为更新后的版本。 | Human 以逐字确认补认 HD-6、HD-8、HD-10 的具体选项；或把 Human 当时看到的草案原字节落库，并在 HD 记录中写明其 sha256。此后同类“按建议”式确认，应引用被确认文本的 digest。 |
| R2-Q-02 | Medium | P:52（R1 Exit (1)、(3)）；P:66（R2 Exit）；P:70、P:101 | R1 Exit (1) 接受“Pass、Pass with conditions 或 Bounded Pass with conditions”；(3) 要求 round 2 “不低于 Pass with conditions，且其条件不指向阶段 R1”；R2 Exit 只写“Pass 或 Pass with conditions”。Quality lane 的词汇是 Pass / Bounded Pass with conditions / Fail，两套词汇的排序与等价关系没有定义。按字面，Quality 的 Bounded Pass with conditions 可能永远满足不了 R2 Exit；只要 round 2 有指向 R1 记录的条件（如本轮 RC-1、RC-2），Exit (3) 就不满足，而记录类更正怎样闭环也没有写明。 | 在 plan 中定义跨 lane 的 verdict 映射（例如 Bounded Pass with conditions ≡ Pass with conditions，或列一张有序表），并写明“指向 R1 的记录类条件，经 link / diff 核对后视为已处置”的闭环方式（与 DISP:205-206 对齐）。 |
| R2-Q-03 | Medium | D:121-123、D:220-221、D:234-242、D:263-265；AS:100-112、AS:383-384 | 台账放在仓库内，由 docs PR 更新，而 PR 自己的分支（本次 RES-5）在 merge 时由 `--delete-branch` 删除。因此每个台账更正 PR 都会产生一行“merge 后立即失真”的记录；24h 回写又需要再开一个 PR（产生新的分支行，并且需要新的 merge 授权：HD-11 只覆盖 PR #14，AUTH:18 排除 `merge`），形成无穷递归。Assignment closeout 要求所有行都是终态（D:234-242），但 closeout PR 的承载分支在其合并那一刻必然还是 `live`，所以按字面无法满足；D:263-265 的“关闭后 History 更正”同样要走 PR。 | 规定承载分支（carrier branch）规则，例如：承载本次台账更新的 PR 分支可预登记为 `release_trigger: pr_merge`，merge 后在下一次记录事件或 evidence 记录中补写 `release_evidence`，不受 24h 限制，也不单独构成漂移；或规定 closeout PR 的分支删除在 GitHub 事件中留证即可。同时写明 24h 回写所需的 merge 授权来源（例如在 plan_only 范围内给予 record-only merge 的预授权，这需要 Human 决定）。可 carried → R2 phase doc，但须登记。 |
| R2-Q-04 | Low | AS:100-112、AS:261；D:121-123、D:220 | 已知遗留 1：RES-5（`origin:docs/kos-workspace-001-r1-revision`）在 main 上仍记为 `live`。实测：PR #14 merged `2026-09-30T01:34:59Z`（09:34:59 +08:00），head_ref_deleted `01:35:01Z`（09:35:01 +08:00，actor shchnk1103）；`branches/docs%2Fkos-workspace-001-r1-revision` 为 404；远端只有 `refs/heads/main`。按 D:121-123 这属于台账外删除，回写期限是 2026-10-01 09:35:01 Asia/Shanghai（按 D:220 “PR 合并后 24h” 则为 09:34:59）。另外，D:220 要求“每次 handoff”做 reconcile，而移交 round 2 前没有做。执行方已在 AS:383-384 自行披露。 | 在期限内以 record-only 更正回写：`live` → `observed_absent` → `released`，`release_evidence` 引用 PR #14 的事件。需要 Human 授权该 PR 的 merge（见 R2-Q-03）。 |
| R2-Q-05 | Low | AS:326-384（History 中没有 `5dba7c3`；`rg 5dba7c3 docs/` 与 `rg 386b4bb docs/` 均无结果）；P:30；D:519-520；AP2:53；PA3:130 | 已知遗留 2：HD-7、P:30、D:519-520 要求 merge 后在 Assignment History 补记 squash commit，目前没有记。被绑定的文件以 blob + sha256 内容寻址，本轮已在 main 上复算一致，可达性不受影响，所以只是记录不完整。hosted CI 的 run ID 与结论也不在仓库内（EV:38-41 称“记录在 PR 上”，但 PR #14 没有 comment，结果只存在于 check runs）。 | 与 R2-Q-04 同一次 record-only 更正：补记 `5dba7c3d43fc19016e1bd39eb861d5404fc68da8`、PR head `386b4bb…`，以及 CI run 36655724344（pull_request，success）与 36655805916（push main，success）。宜在 Human 接受 AP2 / PA3 之前完成，因为这两份 Decision 的 “Default-branch commit” 栏指向该 History 条目。 |
| R2-Q-06 | Low | AUTH:49-50；D:527-528；`scripts/kos_validate.py:1168-1178`（KOS2436） | AUTH 写明“直到 R2 阶段 AUTH 取代本 AUTH（本 AUTH 标 `superseded`）”。validator 要求 `supersedes_ref` 的前后两份 AUTH action 相同。R2 AUTH 的 action 不会是 `plan_only`，若 R2 AUTH 以 `supersedes_ref` 指向本 AUTH，就会触发 KOS2436。本轮在 scratch 中构造 action=`phase_execution`、`supersedes_ref: AUTH-KOS-WORKSPACE-001-PLAN` 的 AUTH，复现到 `WARNING KOS2436`。 | 写明阶段切换时 plan_only AUTH 标 `consumed`（或标 `superseded` 但新 AUTH 不设 `supersedes_ref`），替换关系只写入 History。 |
| R2-Q-07 | Low | D:521-522；AP:121-137（尤其 AP:136） | D:521-522 规定：被批准的历史字节若不在默认分支上，“必须逐字落库到稳定路径”。设计 Rev 1 是已接受 Approach 的对象（AP:127-130），但原字节没有落库（AP:136 自述），只能经 `refs/pull/10/head` 取得。本轮 fetch 后复算 blob `59341ba…` 与 sha256 `0896…44c2` 一致，但是否可达依赖 GitHub 保留 PR refs。影响有限，因为该 Decision 已 `superseded`。 | 同法落库 `docs/design/kos-workspace-001-resource-ledger-lease-planning-rev1.md`（原字节），或在 D:521 写明此规则只适用于现行 Decision 的对象。 |
| R2-Q-08 | Low | P:35-36 对比 D:536；DISP:143 | plan 的 substantive 定义含 “reviewer”，设计 F-01 的定义里没有 “reviewer”，两处文本不同。优先级（“以 Plan Revision rule 为准”）只写在未被绑定的处置记录里，且引用 HD-3 有误。 | 统一文本，或让 D:532-542 直接引用 P:33-41；在被绑定正文中写明优先级；修正 DISP:143。 |
| R2-Q-09 | Low | EV:5-6；EV:28、EV:38-41 | EV 称“提交前运行”“运行时间 2026-09-30 09:35 前后”，`KOS_AS_OF=09:35:00+08:00`。但 EV 所在提交 `386b4bb` 的 author 与 committer 时间都是 09:33:10 +08:00，PR 创建于 09:33:56，merge 于 09:34:59，所以“09:35 前后运行”与时间线矛盾。`KOS_AS_OF` 可以是任意固定值（本轮用该值复现结果一致），但 EV 对运行时间的陈述不准确。 | 更正为实际运行时间，并注明 `KOS_AS_OF` 是选定的固定值；CI 结果入库（见 R2-Q-05）。 |
| R2-Q-10 | Info | WF:13、WF:16；HD:68 | HD-10 称 “pinned `actions/checkout@v4`”，但 `@v4` 是可移动的 major tag，不是 commit SHA；`ubuntu-latest` 与系统 Python 也会漂移（本次 runner 为 ubuntu-24.04）。私有仓库在 Free 计划下 branch protection 与 rulesets 都返回 403，“全部 check 绿后才 merge”只是流程约定，无法由平台强制。本次时间线实际符合：tests 09:34:40 success，GitGuardian 09:33:59 success，merge 09:34:59。 | 如需真正 pin，改用 commit SHA；在记录中写明“绿后合并”由 Executor 流程保证而非平台保证。 |
| R2-Q-11 | Info | AS:251-261；D:129-131 | Markdown 台账把 `retention` 对象写成 `ephemeral`，超出 D:130 “唯一允许的显示差异是 Markdown 代码格式”。 | 在表前声明该列是 `retention.class` 的投影，或放宽 D:130。 |
| R2-Q-12 | Info | AS:369-380；D:223-226 | 本次自用的 reconcile 记录是散文，没有使用 D:223-224 的确定性报告字段；RES-2 的 `observed_absent` 中间态只出现在散文里（AS:375），行本身直接是 `released`。按 D:205 这是允许的，但 dogfood 与合同不一致。 | 下次 reconcile 用表格输出 D:223-224 的字段。 |
| R2-Q-13 | Info | AUTH:11、AUTH:16、AUTH:22 | plan_only AUTH 的 `artifact_bindings: []`、`expires_at: null`，没有绑定任何 digest。按 D:493-498 与 P:28-29，plan_only 不是阶段 AUTH，不要求 digest 绑定；其 scope（AUTH:17）与 exclusions（AUTH:18：source_change、phase_execution、implementation、host_or_environment_action、cleanup_task_resources、remote_branch_delete、adopter_change、version_change、merge、tag、release）没有越出 plan 范围。`decision_source` 是 accepted 的 `PD-KOS-WORKSPACE-001-R1-HD`，不是 proposed Decision。CI workflow（HD-10）与 PR #14 的 merge（HD-11）由 HD Decision 直接授权，AUTH:47-48 已写明，符合 D:500-501 “phase AUTH 或 Decision 明确授权”。trigger `independent_review_findings` 没有定义，本轮 round 2 的 findings 是否触发该 AUTH 的 revalidation 不明确（Q-18）。 | 可加 `expires_at`（例如 R1 closeout 时），或把 scope 绑定到 Assignment 的 record_id；trigger 词汇随 Q-18 定义。 |
| R2-Q-14 | Info | HD:63；AS:19、AS:270-273；AS:128；PA3:94 | 双重来源：HD-5（accepted）已直接改写 Assignment 的 Exit 与 `environment_executor`，而表达同一阶段结构的 PA3 仍是 `proposed`。本轮没有发现把 proposed Decision 当作 accepted 使用的地方（AS:127-130 如实写 `proposed`；AS:267-268 写明 Entry 未满足），但若 Human 否决 PA3，Assignment 的 Exit 仍由 HD-5 决定。 | 在 PA3 或 HD 中写明：PA3 被否决时 HD-5 是否随之失效。 |

新发现计数：Medium 3、Low 6、Info 5，共 14 项。本轮没有发现断链（18 个变更文件，0 个断链）、行尾空白（`git diff --check 1d66d99 5dba7c3` exit 0）、CR 或文件末尾缺换行。本轮核对的 SHA 引用全部与实况一致：320cbad、76a93d6、1d66d99、27ab552、97d566d 以及各 blob。

## 3. 哈希 / blob 复算（`5dba7c3`；`git hash-object` 与 `sha256sum`；blob 另用 `git rev-parse 5dba7c3:<path>` 交叉核对）

| 文件 | 记录的 blob | 实测 blob | 记录的 sha256 | 实测 sha256 | 字节 | 结果 |
|---|---|---|---|---|---|---|
| `docs/design/kos-workspace-001-plan-rev1.md` | `514bfad9c95e4efb1c688f2659ea0751de46502b`（HD:65、PA:97、AS:136、P:107、EV:32） | `514bfad9c95e4efb1c688f2659ea0751de46502b` | `4e138a6d0a8f2c7f6e66b382adf1f977aab06e5e900211d979c64ad4608e8118` | `4e138a6d0a8f2c7f6e66b382adf1f977aab06e5e900211d979c64ad4608e8118` | 7075 | 一致 |
| 同上，对照 `320cbad:docs/design/kos-workspace-001-plan.md`（经 `refs/pull/10/head` 取得） | — | `514bfad9…`（同一 blob） | round 1 实测值 `4e138a6d0a8f2c7f6e66b382adf1f977aab06e5e900211d979c64ad4608e8118` | `4e138a6d…8118` | 7075 | `cmp` 逐字节相同；与 round 1 已核验值一致 |
| `docs/design/kos-workspace-001-plan.md`（Rev 3） | `c3fbf1ca8048afe6a8dbe133630bcf2240bb4418`（PA3:94/129、AS:126、EV:33） | `c3fbf1ca8048afe6a8dbe133630bcf2240bb4418` | `b5082eadb93800652cea3937e6b0c7afd4184772bce6656878706a4543829b24` | `b5082eadb93800652cea3937e6b0c7afd4184772bce6656878706a4543829b24` | 12022 | 一致 |
| `docs/design/kos-workspace-001-resource-ledger-lease-planning.md`（Rev 3） | `3e66799b54d8572ac0d2917abfbaf95e97f67065`（AP2:16/52、EV:34） | `3e66799b54d8572ac0d2917abfbaf95e97f67065` | `921deb99e2020d14c838ab5fe86381d3f7c6acdbc6695c1d0a36004fed37f0b5` | `921deb99e2020d14c838ab5fe86381d3f7c6acdbc6695c1d0a36004fed37f0b5` | 51756 | 一致 |
| `docs/reviews/KOS-WORKSPACE-001-R1-architecture-review.md` | 未记录 | `caa9507563a48ab5c918dca72fa36cd08d130afd` | `cbecae1e1967bcd6beb7b60fb9d2e4c18f831ccdd6f044ceca429e25297e7daf`（DISP:18、EV:35） | `cbecae1e…7daf` | 40266 | 一致 |
| `docs/reviews/KOS-WORKSPACE-001-R1-quality-review.md` | 未记录 | `41e1e6f16ae303087424166ff1d9ce1706d09c80` | `0de03ac7961f507bbff445a2a3cf21b0082293398e767a3d7ba9d4afb478ab32`（DISP:19、EV:36） | `0de03ac7…b478ab32` | 21228 | 一致；与本 reviewer 的原稿逐字节相同 |
| 历史：plan Rev 2（`1d66d99` / `76a93d6`） | `a40ae9b99f639f88346bd615b4bbf87d9bd54f2d`（P:108、PA:100） | `a40ae9b9…`（两个 commit 相同） | `20c35766…faa9` | `20c3576695b4bba51de005bd5ae231ae669329ddccab380980755793f284faa9` | — | 一致 |
| 历史：设计 Rev 1（`320cbad`） | `59341ba555ce21573b7d2d8b07da8e375326bbc1`（AP:129、D:686） | `59341ba5…` | `0896…44c2` | `0896614956e1ece1f3cc68df92a2e18b8e141e629897a37bced80af72c0d44c2` | — | 一致 |
| 历史：设计 Rev 2（`1d66d99`） | `4c5b20bc00961992fecd004d36fca368dde541f5`（AP:133、D:687） | `4c5b20bc…` | `58bd…b067`（round 1 值） | round 1 已实测 | — | blob 一致 |
| 参考（未被绑定）：DISP / AUTH / AP2 / PA3 | — | `098e8c50…` / `7a11070e…` / `2216511c…` / `3674eeff…` | — | `ff1aecf1…67d1` / `2b940174…6355` / `f55ba26c…02b2` / `e66e50ba…43dd` | 24837 / 2824 / 4690 / 4084 | 仅供后续比对 |

## 4. 复现结果

| # | 命令（在 `git archive 5dba7c3` 解出的副本中运行，Python 3.13.5） | 结果 | 与 EV 对照 |
|---|---|---|---|
| 1 | `bash tests/run.sh` | exit 0；`PASS  H-01 structure, cross-binding, digest, state invariants and optional-absence fixtures`；`Ran 72 tests in 3.353s`；`OK` | 与 EV:14 一致；与 round 1（72 OK）一致 |
| 2 | `bash scripts/validate-kos.sh .`（Kit 根） | exit 1；8 行 FAIL（缺 AGENTS.md、docs/KNOWLEDGE_INDEX.md、docs/READING_MAPS.md、docs/ACTIVE_WORK.md、docs/VIRTUAL_ENGINEERING_TEAM.md、docs/DOCUMENTATION_GOVERNANCE.md、docs/kos/UPGRADE_STATUS.md、.kos/project.yaml or .kos/project.json），1 行 PASS（docs/assignments） | 符合 P:53 “按设计 exit 1，不作为判据” |
| 3 | scratch 基线：`cp -r templates`，`KOS_AS_OF=2026-09-30T09:35:00+08:00 bash scripts/validate-kos.sh <scratch>` | exit 1；`ValueError: run table Run ID must be resolved non-empty text`，`FAIL  H-01 JSON structure is invalid`，`WARNING KOS2006 .kos/project.json` | 与 EV:17 一致 |
| 4 | 加入 Assignment、5 份 Decision（放 `docs/decisions/`）与 AUTH；`python3 scripts/kos_validate.py <scratch> --as-of 2026-09-30T09:35:00+08:00 --format json` | `structural_result: pass`；diagnostics 恰为 1 条 `KOS2006`（warning）；没有 KOS2219 / KOS2402 / KOS2437。改用 `--as-of 2026-09-30T09:50:00+08:00` 结果相同 | 与 EV:18 一致 |
| 5 | 同 4，`bash scripts/validate-kos.sh <scratch>` | exit 1；输出与第 3 步相同 | 与 EV:19 一致 |
| 6 | 负向对照：AUTH 的 `issuer_role` 改为 `"Product Lead"` | 出现 `warning KOS2437 docs/assignments/KOS-WORKSPACE-001.md` | 与 EV:20 一致 |
| 7 | 额外（R2-Q-06）：构造 action=`phase_execution`、`supersedes_ref` 指向 plan_only AUTH 的 AUTH | 出现 `warning KOS2436 … supersedes_ref 必须绑定同 action/target 且已 superseded/revoked 的 Authorization` | EV 未涉及 |
| 8 | `git diff --check 1d66d99 5dba7c3` | 无输出，exit 0 | 与 EV:16 一致（EV 是在工作树上运行） |
| 9 | 相对链接扫描（18 个变更文件中的 Markdown） | 0 个断链 | 与 EV 第 9 行一致 |

Hosted CI（`gh api actions/runs`，`total_count = 2`，均为 workflow `tests`）：

| run id | event | head_sha | 结论 | 时间（Asia/Shanghai） | job 日志 |
|---|---|---|---|---|---|
| 36655724344 | pull_request（PR #14） | `386b4bbec62e4a3d68ac92985f870baf769e0021` | success | 09:33:59 创建，check 09:34:03–09:34:40 | `PASS  H-01 …`；`Ran 72 tests in 5.481s`；`OK` |
| 36655805916 | push（main） | `5dba7c3d43fc19016e1bd39eb861d5404fc68da8` | success | 09:35:01 创建，check 09:35:04–09:35:38 | `PASS  H-01 …`；`Ran 72 tests in 4.632s`；`OK`；runner image ubuntu-24.04 |

- `5dba7c3` 的 check-runs：1 个（`tests`，success）；combined status 为 `pending`、0 个 status（该仓库没有使用 commit status API，属正常）。
- PR head `386b4bb` 的 check-runs：2 个（`tests` success；`GitGuardian Security Checks` success，09:33:59）。
- merge 09:34:59 在两个 check 都成功之后，符合 HD-11 的“全部 check 绿后 squash-merge”。

## 5. 两项已知遗留的核实与评估

| 遗留 | 核实 | 严重度 | 是否阻塞 |
|---|---|---|---|
| Assignment History 没有记录 squash SHA `5dba7c3…` | 属实：`rg 5dba7c3 docs/` 与 `rg 386b4bb docs/` 均无结果；AS:381-384 自述为“待完成（合并后）”；P:30、D:519-520、HD:65 要求补记。 | Low（R2-Q-05）。被绑定文件以 blob + sha256 内容寻址，在 main 上可达且复算一致，不影响复核。 | 不阻塞 round 2 结论。建议在 Human 接受 AP2 / PA3 之前完成（两份 Decision 的 “Default-branch commit” 栏依赖该条目），最迟在 R1 closeout 之前完成。 |
| RES-5 分支已删除，台账仍记 `live` | 属实：AS:100-112、AS:261 为 `live`；GitHub 显示 merged 09:34:59、head_ref_deleted 09:35:01（shchnk1103），分支 404。按 D:121-123 属台账外删除，回写期限为 2026-10-01 09:35:01 Asia/Shanghai。移交 round 2 前没有按 D:220 做 handoff reconcile。 | Low（R2-Q-04）。L-01 尚未采用，AS:251 声明该表不触发 hard gate，不涉及清理授权；但这正是 Q-01 描述的失效模式，属于 dogfood 自身不一致。 | 不阻塞 round 2 结论。须在期限内、并在 R1 closeout 前回写。**注意：** 回写需要一个新的 docs PR 及其 merge 授权。HD-11 只授权 PR #14，plan_only AUTH 排除 `merge`，所以需要 Human 单独授权；该 PR 的分支本身又会成为新的台账行（R2-Q-03）。 |

## 6. 边界声明

全程只读。在 `/workspace/kos-ws-001-review/` 下执行了 clone（`repo/`）、`git archive` 副本与 scratch-root 临时目录（仅用于复现，结束后删除，`repo/` 保留）。没有 push、没有开 PR、没有评论、没有创建或修改任何 GitHub 内容；没有接受任何 Decision，没有消费任何 AUTH；对 RES-1 目录 `/workspace/kw001/kos-agent-kit` 只执行了 `ls` 与 `git rev-parse`。除本报告外没有写任何交付文件。

## 收尾

### 已授权

- 本次只读的 Quality round 2 re-review，已完成：读取文件与元数据，在 scratch 目录复现 validator 与 `tests/run.sh`，复算哈希，查询 GitHub 分支、PR 事件、check runs 与 workflow runs。
- 被审对象中已经 Human 授权并已执行的事项（仅核对，不是本 reviewer 授权）：HD-1..HD-12（HD:57-70）；PR #14 的 squash-merge（HD-11，已在全部 check 绿后执行）；`AUTH-KOS-WORKSPACE-001-PLAN`（`plan_only`，`unconsumed`，排除 merge、source_change 等）。

### 待授权（需 Human Product Lead 决定）

1. **RC-1**：一个 record-only 的 docs 更正 PR（回写 RES-5、补记 squash `5dba7c3…` 与 CI run ID，并登记该 PR 自己的分支行）及其 merge。现有授权不覆盖（HD-11 只覆盖 PR #14；plan_only AUTH 排除 merge）。RES-5 的回写期限是 2026-10-01 09:35:01 Asia/Shanghai。
2. **RC-2**：逐字补认 HD-6、HD-8、HD-10 的具体选项，或把当时看到的草案原字节与 sha256 落库（R2-Q-01）。
3. **RC-3**：写明 verdict 映射，以及 R1 Exit (3) 对指向 R1 的记录类条件如何闭环（R2-Q-02）。
4. **RC-4**：承载分支的记账规则与 24h 回写的 merge 授权来源（R2-Q-03），可 carried → R2 phase doc。
5. 其余 Low / Info（R2-Q-05..R2-Q-14）逐项处置为 fix / accept / tech_debt:<ID>。
6. 在 RC-1..RC-3 处置之后：是否接受 `PD-KOS-WORKSPACE-001-APPROACH-2`、`PD-KOS-WORKSPACE-001-PLAN-REV3`，是否作 R1 closeout。此后才能写并批准 R2 phase doc、签发 R2 AUTH。

### Blocker

- 对 round 2 结论本身：无 Blocker。Q-01 与 Q-02 两个必要条件已解决。
- 对 R1 closeout：没有硬 Blocker。RC-1（RES-5 回写与 squash SHA）应在 R1 closeout 之前完成；按 plan R1 Exit (3) 的字面，指向 R1 的条件未闭环前 Exit (3) 不满足，闭环方式待 RC-3 明确。
- 对 R2：R2-Q-02 若不处理，R2 Exit 中“Pass 或 Pass with conditions”与 Quality lane 的词汇无法对齐，将成为 R2 Exit 的判定障碍。
