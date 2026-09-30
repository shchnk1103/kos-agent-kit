# KOS-WORKSPACE-001 阶段 R1 round 2 独立架构复审（只读）

- **审阅者与独立性披露：** 审阅者为 `KOS Architecture Reviewer`（agent id `fcb4dac4-3537-48b6-9d1b-1659f0fe9f9e`），是独立于执行线（iOS开发大师 / Grok Bot Executor）的单独 agent，未参与 KOS-WORKSPACE-001 的设计与实现，结论未采纳执行者自评。当前 Assignment 把本 lane 登记为 Architecture reviewer，并要求“不得来自 Executor lineage”（`docs/assignments/KOS-WORKSPACE-001.md:21`、`:189`）。需如实披露的共享面：各 agent 运行在同一台共享主机上，`gh` 登录的也是同一 GitHub 账号 `shchnk1103`（见 ARCH-18）；审阅全程只读。**是否据此把本报告认定为满足 required-independent 的 Architecture 结论，由 Human 最终判定。**（HD-6 已就 round 1 报告作出认定，见 `docs/product-decisions/KOS-WORKSPACE-001-R1-human-decisions.md:64`；该认定不自动延及本报告。）
- **Round 2 冻结 SHA：** `5dba7c3d43fc19016e1bd39eb861d5404fc68da8`（PR #14 squash；committer 时间 2026-09-30 09:34:58 Asia/Shanghai；父提交 `27ab55225c1026f79602a1e059219702871e79ee`；PR head `386b4bbec62e4a3d68ac92985f870baf769e0021`）
- **Round 1 基线 SHA：** `1d66d9922b6b7046b71bdf3a75556a5c3b43fd5e`
- **审阅时间：** 2026-09-30 09:37–09:50 Asia/Shanghai
- **main 是否已前移：** **否。** 09:37 和 09:46 Asia/Shanghai 两次核对，`main` HEAD 都是 `5dba7c3…`。本审阅只针对该 SHA。
- **差异范围：** `compare 1d66d99...5dba7c3` 显示 ahead 4 个提交：`0ff2cb2`（#11 命名 reviewer）、`97d566d`（#12 移除 pycache 并加 `.gitignore`）、`27ab552`（#13 R1 review 记录落库）、`5dba7c3`（#14 R1 修订）。
- **审阅文件（均在 5dba7c3；行数为该 SHA 下的行数）：**
  - 新增：`.github/workflows/tests.yml`（20）；`.gitignore`；`docs/authorizations/KOS-WORKSPACE-001-plan-only.md`（52）；`docs/design/kos-workspace-001-plan-rev1.md`（98）；`docs/evidence/KOS-WORKSPACE-001-R1-revision-verification.md`（46）；`docs/product-decisions/KOS-WORKSPACE-001-R1-human-decisions.md`（79）；`…-approach-2.md`（78）；`…-plan-approval-rev3.md`（71）；`docs/reviews/KOS-WORKSPACE-001-R1-{architecture-review,disposition,quality-review,review-index}.md`
  - 修改：`docs/assignments/KOS-WORKSPACE-001.md`（401）；`docs/design/kos-workspace-001-plan.md`（109）；`docs/design/kos-workspace-001-resource-ledger-lease-planning.md`（688）；`docs/product-decisions/KOS-WORKSPACE-001-approach.md`（137）；`…-plan-approval.md`（105）；`docs/project-adaptation.md`（44）
  - 参照：`scripts/kos_validate.py`、`schemas/`、`templates/`、`ops/release-evidence.md`（均未被本 diff 修改）
- **方法：** 用已认证的只读 `gh api` 按 SHA 取文件（`contents?ref=`、`compare`、`git/trees`，以及 PR #14 与 #10 的 issue events、check-runs 和仓库设置）。134 个文本文件的副本存于 `/workspace/kos-ws-001-review/src-r2/`。未 clone，未写任何远端。我在 box 本地独立做了三件事：（1）复算绑定文件的 sha256 与 git blob；（2）按 plan Rev 3 的 scratch-root 方法复跑 validator，并做负向对照；（3）在副本上复跑 `bash tests/run.sh`。

缩写（行号均指 5dba7c3）：
- D = 设计 Rev 3，`docs/design/kos-workspace-001-resource-ledger-lease-planning.md`
- P = plan Rev 3，`docs/design/kos-workspace-001-plan.md`
- AS = `docs/assignments/KOS-WORKSPACE-001.md`
- AU = `docs/authorizations/KOS-WORKSPACE-001-plan-only.md`
- HD = `docs/product-decisions/KOS-WORKSPACE-001-R1-human-decisions.md`
- A2 = `…-approach-2.md`；PR3 = `…-plan-approval-rev3.md`
- PA = `…-approach.md`（已 superseded）；PP = `…-plan-approval.md`（已 superseded）
- DI = `docs/reviews/KOS-WORKSPACE-001-R1-disposition.md`
- EV = `docs/evidence/KOS-WORKSPACE-001-R1-revision-verification.md`
- PAD = `docs/project-adaptation.md`；WF = `.github/workflows/tests.yml`

---

## 1. 总体结论：**Pass with conditions**

R1 修订在架构上基本到位。round 1 的 9 个 Major 中，ARCH-06/07/08/09/17 这几个重点项都已在设计、plan 和记录层面得到实质修正：
- `kos.*` 命名空间和 fail-closed 规则已成文（D:32–47，PAD:39–44）；
- 现行 validator 行为已如实写出（D:61–71）；
- 多份 AUTH 并存的约定已给出（D:524–530）；
- 已签发一份真实的 `plan_only` AUTH，并通过 KOS2437 规则。我独立复跑确认：无 KOS2219、KOS2402、KOS2437；把 `issuer_role` 改掉后，KOS2437 如期出现；
- 被绑定文件的 path + sha256 + git blob 全部复算一致，plan Rev 1 原字节已逐字落库；
- R3/R4 已移出 Kit Assignment；
- 两份旧 Decision 已按 S-03 标为 superseded，并由两份 proposed Decision 取代。

C1–C11 中，C7 因性质上属于 R2 phase doc 的部分待验证，记为“部分满足”，其余 10 项在 R1 范围内满足。

我**没有**把结论定为 Pass，原因有二：
1. **新 Major ARCH-21。** 冻结 SHA 自己写明合并时要用 `gh pr merge --squash --delete-branch`（AS:383–384），而同一 SHA 中生效的 AUTH 明确排除 `remote_branch_delete`（AU:18、AU:45–48）；HD-11 也只授权 squash-merge（HD:16–17、HD:69、HD:79）。事后核对：PR #14 的 head 分支在 09:35:01 Asia/Shanghai 被账号 `shchnk1103` 删除，仓库 `delete_branch_on_merge=false`，说明是显式删除。设计本身把远端分支删除定为须另行授权的外部可见写入（D:337–338）。实际损害很低（内容已全部 squash 进 `main`），但它恰好重现了 round 1 ARCH-14 的模式，而且发生在 AUTH 已生效之后。
2. 3 个 Minor（ARCH-22–24）要在 Human 接受两份 Decision 时或 R1 closeout 前处理。

**关于 plan Rev 3 R1 Exit (3) 的明确说明：** P:52 第 (3) 条要求 round 2 结论“不低于 Pass with conditions，且其条件不指向阶段 R1”。本报告下列 **RC-1–RC-4 指向阶段 R1**（closeout 与 Decision 接受），所以**在它们满足、并由本 lane 书面确认之前，Architecture lane 的 R1 Exit (3) 尚未满足**。这些条件都是记录类更正或接受时的书写要求，不改动 D 或 P 的字节。按 DI:205–206，满足后只需做 link / diff / hash 核对，不需要 round 3 冻结审阅。C-R2-1–C-R2-5 指向 R2 phase doc，不影响 R1 Exit (3)。

### 放行条件

**指向阶段 R1（R1 closeout / Decision 接受前）：**

| # | 条件 | 来源 |
|---|---|---|
| RC-1 | 在 Assignment History 与 RES-5 行如实记录：PR #14 head 分支于 2026-09-30 09:35:01 Asia/Shanghai 被 `shchnk1103` 显式删除，不在 AU 或 HD-11 覆盖范围内（AU:18 排除 `remote_branch_delete`）；由 Human 作出处置（追认，或按 M-03 `accept` 并绑定 risk owner Decision）。今后每次 merge 授权须写明是否同时删除已合并的 head 分支 | ARCH-21 |
| RC-2 | 兑现 AS:383–384 自认的合并后义务：在 History 补记 squash commit `5dba7c3d43fc19016e1bd39eb861d5404fc68da8`（D:519–520、HD-7）；RES-5 按 reconcile 规则回写（`observed_absent → released`，附 `release_evidence`）。按 D:121–123，期限为 merge 后 24 小时，即 2026-10-01 09:35 Asia/Shanghai 前 | ARCH-08、ARCH-14 |
| RC-3 | 把设计 Rev 1 原字节（`320cbad` 下 blob `59341ba555ce21573b7d2d8b07da8e375326bbc1`，sha256 `0896614956e1ece1f3cc68df92a2e18b8e141e629897a37bced80af72c0d44c2`，24111 bytes）逐字落库到稳定路径；或由 Human 显式记录不落库的例外 | ARCH-22 |
| RC-4 | Human 接受 A2 / PR3 时：`decision_source` 改写为 Human 明示确认的逐字记录（HD-6）；A2:65–66 对已 superseded 的 PA Capability 表的引用改为按 blob 固定，或声明其仅供参考；接受记录所在 PR 的 merge（及是否删分支）须在接受决定中单独授权（HD:79 只覆盖 R1 修订 PR） | ARCH-24、ARCH-21 |

**指向 R2 phase doc（批准 R2 phase doc 或签发 R2 AUTH 前）：**

| # | 条件 | 来源 |
|---|---|---|
| C-R2-1 | 经 extension 引用的非阶段 AUTH 按与 KOS2402/KOS2437 等价的规则校验，并补 V 行；fail-closed 范围扩大到“任何参与授权解析的 `kos.*` extension”（含 Assignment 上的 `kos.resource-ledger`、`kos.planning`） | ARCH-23 |
| C-R2-2 | 决定“已合并 PR 的 head 分支删除”是否设一个与 merge 授权绑定的窄 action（如 `delete_task_remote_branch` 的受限形态），以免每个 docs PR 都要单独签 AUTH，或者继续违规 | ARCH-21 |
| C-R2-3 | DI:175–196 的 carried-forward 1–15 项与 ARCH-19 全部写入 R2 phase doc（P:64 已承诺） | §6 |
| C-R2-4 | R2 AUTH 须设 `supersedes_ref: "AUTH-KOS-WORKSPACE-001-PLAN"`、有 `expires_at`、有非空 `artifact_bindings`（sha256 绑定 phase doc） | ARCH-25 |
| C-R2-5（建议） | CI 以 commit SHA 固定 action，并显式固定 Python 版本 | ARCH-26 |

---

## 2. ARCH-01..ARCH-20 round 2 状态

状态含义：
- **已解决**：round 1 的要求在 R1 范围内已落实；剩余部分按原条件本就属于 R2 或 R5。
- **部分解决**：R1 范围内仍有缺口。
- **未解决**：本轮无改动。

| ID | R1 严重度 | Round 2 状态 | 证据（5dba7c3 file:line） | 剩余要求 |
|---|---|---|---|---|
| ARCH-01 | Major | 已解决 | D:282（trigger）、D:285（`target` = Assignment ID）、D:286–288（sha256 快照绑定）、D:289（有界 scope 文本）、D:317–324（hosts / snapshot / res_ids / future_rows）、D:331–338（签发时有界、target/host、远端分支拆出）、D:349–350（`resource_ledger_changed` 收窄）；V-L01-8 D:623 | R2：`rows` 规范化与快照 digest 算法（DI:177）；远端分支删除类的具体设计见 ARCH-21 / C-R2-2 |
| ARCH-02 | Major | 已解决 | D:269–271（只含 ephemeral，HD-4）、D:297（`evidence_hold_original`）、D:355–360（独立 AUTH，Gate passed/closed，retention policy 已解析）、D:209、D:620（V-L01-5）；HD:62 | 无 |
| ARCH-03 | Major | 已解决（设计层） | D:390（`--apply` 前取最新默认分支 HEAD、完整解析 A-01 链、记录触发者）、D:345–348（receipt 消费模型与落点）、D:400（apply 报告即 receipt）、D:624（V-L01-9） | R2：实现与守卫判定（DI:178–180）。receipt 在 AUTH `unconsumed` 期间是唯一的逐次消费证据，R2 须为它给出 schema |
| ARCH-04 | Major | 已解决 | D:159–161（`assignment_close` = closeout 开始）、D:231–232（次序）、D:234–242（gate）、D:244–247（24h 豁免）、D:248–251（合规 retained 不是残余；完整 M-03 词表）、D:252–253（M-02） | 无 |
| ARCH-05 | Major | 已解决 | D:147（`owner`）、D:156（`receiver`）、D:256–265（常设 owner，项目级归档移交，已关闭 Assignment 只追加 History，M-02 trigger identity） | 无 |
| **ARCH-06** | Major | **已解决（R1 范围）** | D:32–47（`kos.` 保留、只收窄、镜像到 scope/exclusions、未知即 `UNKNOWN`、version 规则、以 `null` + 状态字段代替字面 UNKNOWN）；D:49–56（命名空间登记）；D:58–59（schema/evaluator 在 R2，迁移在 R5）；PAD:39–44（规则同时覆盖 Profile 与 record envelope，HD-2）；AS:27、116、122 统一为 `"1.0-proposed"` | R2：每个命名空间的 JSON Schema 与 evaluator（DI:181）；R5：双读与弃用（DI:195、P:95）；另见新的 ARCH-23（fail-closed 只写了“Authorization 上”，引用链有一部分放在 extension 里）和 ARCH-27（先例措辞）。**Architecture 立场：同意 HD-2 的规则内容。** |
| **ARCH-07** | Major | **已解决（设计层）；phase doc 部分待 R2** | D:19–21（更正“不解释”）；D:61–71（KOS2219/2402/2437/2113 行为表）；D:524–530（多 AUTH 并存）；D:595–597（兼容性表述更正）；AU:14–24 + AS:11、15、23（action/target/issuer 一致）。**我独立复跑 scratch-root**（`KOS_AS_OF=2026-09-30T09:35:00+08:00`，文件布局按 P:53）：`structural_result: pass`，只有模板自带的 `KOS2006`；把 AU 的 `issuer_role` 改为 `"Product Lead"` 后出现 `KOS2437 docs/assignments/KOS-WORKSPACE-001.md`。与 EV:18、EV:20 一致 | R2：phase doc 复述并扩充行为表，给出台账大小策略（KOS2113）（DI:182）；extension 引用 AUTH 的校验（ARCH-23） |
| **ARCH-08** | Major | **部分解决** | 词汇 D:491–503；删去“或随 Plan Approval” D:341–342；phase doc 批准 = accepted Decision，绑定 path + sha256 + blob D:509–510、P:28–29；被绑定文件无状态头 D:3–4、P:3–5；UTF-8 / LF / 原始字节 D:517–518；可达性 D:519–522；plan Rev 1 已落库。**我独立复算**：P = 12022 bytes，sha256 `b5082ead…9b24`，blob `c3fbf1ca…4418`；D = 51756 bytes，sha256 `921deb99…f0b5`，blob `3e66799b…7065`；`plan-rev1.md` = 7075 bytes，sha256 `4e138a6d…8118`，blob `514bfad9…502b`，与 `320cbad` 取出的字节 `cmp` 一致；三者均为 LF、合法 UTF-8，与 A2:51–52、PR3:50–51、AS:125–126、AS:134–136、EV:32–34 及树中 blob SHA 一致。设计 Rev 1（`320cbad`：sha256 `0896614956e1…44c2`，blob `59341ba5…26bbc1`）与 Rev 2（sha256 `58bdb866…b067`，blob `4c5b20bc…41f5`）也与 PA:121–137、D:686–687 所记一致 | ① 设计 Rev 1 原字节**未**落库，与 D:521–522 自己的规则不一致（PA:136 自认）→ ARCH-22 / RC-3；② squash commit 尚未记入 History（AS:383–384）→ RC-2 |
| **ARCH-09** | Major | **已解决** | P:73–88（R3/R4 移出，给 adopter 的建议标为 non-binding，证据以 non-authoritative 形式回流）；P:90–101（R5 Kit 侧）；AS:19（`environment_executor` 不适用及理由）；AS:192；AS:270–273（Exit = R2 + R5 Kit 侧）；HD:63 | 无。HD-5 明确不在 Universe Keyboard 仓库创建任何内容（HD:63），边界干净 |
| ARCH-10 | Minor | 已解决（R1 范围） | D:143（adopter 命名空间 kind）、D:381–382（provider 根通用化）、D:426、D:435（`env_policy`、`resource_id`）、D:481–484、D:676–680（Apple 移入附录 A） | R2：ops 合同全文使用中性词汇（DI:183） |
| ARCH-11 | Major | 已解决（设计层） | D:133–135、D:413–415（唯一 writer）；D:457–460（`pid_start_time`、`boot_id`、helper 进程）；D:465–467（transfer）；D:468–471（reclaim 与审计镜像）；D:84、D:143（`kind: lease`）；V-L02-8 D:632 | R2：lease JSON Schema、心跳间隔、reclaim 格式（DI:184、D:474） |
| ARCH-12 | Minor | 已解决 | D:290–309（18 个 token）、D:339–340（固定下限，“六项”作废）、D:447–448 | 无 |
| ARCH-13 | Minor | 已解决（设计层） | D:129–132（派生视图，逐字、全长 SHA、声明省略列）、D:147、D:156；AS:249–261（声明省略 `release_evidence`，全长 SHA） | R2：一致性 evaluator（DI:185） |
| ARCH-14 | Note | 已解决（记录层），但模式复现 | AS:44–60（RES-2 → released，附 release_evidence）、AS:369–380（reconcile 条目，RES-3/RES-4 补登记）；AS:100–111（RES-5 在冻结时为 `live`） | RES-5 回写（RC-2）；同类删除在 AU 生效后又发生一次 → ARCH-21 |
| ARCH-15 | Minor | 已解决（R1 范围） | D:75–79、D:87–95（阶段 / round 消歧，`release-failed` 改名）、D:49–56（命名空间映射）；P:13–18 | R2：全 Kit 的 ID / 命名空间登记表（DI:186） |
| ARCH-16 | Minor | 已解决 | D:557–562（状态归属）；D:3–4、P:3–5（无状态头）；AS:299–302（Stage dependencies 标为派生视图）；A2:28、PR3:28、HD:28（Decision 不复述阶段状态） | 无 |
| **ARCH-17** | Major | **已解决（程序层）；最终闭合取决于 Human 接受** | PA:3–7、15、32、39–40 与 PP:3–7、15、33（S-03 banner，`superseded`，前向链接）；A2:9、PR3:9（`proposed`）；A2:11、PR3:11（含 `architecture_review_findings` 等 trigger）；A2:34–35、PR3:34–35（proposed 期间不能作 `decision_source`）；A2:68–71（Domain Owner 立场留待 round 2 与 Human 接受）；DI:69–90（逐条处置） | 按 RC-4 接受；机器可读的取代链接见 ARCH-24 |
| ARCH-18 | Note | 部分解决（受账号结构限制） | HD:38–53（逐字引用、时间与时区，确认机制）；D:564–569；AS:169–175 | 逐字记录仍由 Executor 转录，Git 来源仍无法区分 Human 与 Executor（HD:50–51 自认）。Human 已按 HD-6 接受该机制。R2 决定是否推广（DI:187）；长期可考虑给 Human 一个能 approve 的独立账号或签名提交 |
| ARCH-19 | Note | 未解决（按计划延至 R2） | D:361（压缩格式与依赖下限由 R2 固定）；DI:171、DI:188 | R2：依赖与版本下限 |
| ARCH-20 | Note | 已解决 | D:29–30、D:97–101 | R2 phase doc 复述（DI:189） |

---

## 3. 放行条件 C1..C11

| 条件 | Round 2 判定 | 证据 | 说明 |
|---|---|---|---|
| C1 | **满足**（设计层） | D:282–289、D:317–324、D:331–338、D:349–350 | 规范化 digest 算法属 R2（D:331）。远端分支删除在设计上已拆出，但实际操作中出现越界，见 ARCH-21 |
| C2 | **满足** | D:269–271、D:297、D:355–360；HD:62 | — |
| C3 | **满足**（规格层） | D:390、D:345–348、D:400 | 实现属 R2 |
| C4 | **满足** | D:159–161、D:229–253 | — |
| C5 | **满足** | D:147、D:156、D:256–265 | — |
| C6 | **满足** | D:32–59；PAD:39–44；HD:60 | 原条件要求“由 Architecture 决定”：本 lane 在此表示同意 HD-2 的规则内容；补强见 ARCH-23、ARCH-27 |
| C7 | **部分满足** | D:61–71、D:524–530；AU 全文；AS:15；我独立复跑的结果（第 2 节 ARCH-07） | 行为表、多 AUTH 约定与 `plan_only` AUTH 都已完成；原条件中“R2 phase doc 如实写出”的部分，性质上只能在 R2 phase doc 审阅时验证（P:64）；extension 引用的校验缺口见 ARCH-23 |
| C8 | **满足**（附 RC-2、RC-3） | D:491–522；D:509–510；P:28–30；复算结果见 ARCH-08 | 设计 Rev 1 未落库、squash commit 未记，均属记录类补足 |
| C9 | **满足** | P:73–101；AS:19、192、270–273 | — |
| C10 | **满足**（设计层） | D:133–135、D:411–415、D:457–474、D:84 | schema 属 R2 |
| C11 | **满足** | A2:11、PR3:11；PA:17、PP:17（旧 Decision 也加了 trigger）；DI:69–109（ARCH 与 C 逐条 `fix`）；HD:57–70（由 Human 定案） | 所有 finding 均为 `fix`，没有 `accept`，因此不涉及 risk owner（HD-12） |

---

## 4. 新 findings（ARCH-21 起）

### ARCH-21 — Major — 远端 head 分支删除超出生效授权；同一模式在 AUTH 生效后再次出现
- **位置：** AS:383–384（“预期由 `gh pr merge --squash --delete-branch` 删除”）；AU:18（exclusions 含 `remote_branch_delete`）；AU:45–48（“不授权……远端分支删除……PR 的 squash-merge 由 HD-11……单独授权”）；HD:16–17、HD:69、HD:79（只授权 squash-merge）；D:337–338（远端分支删除须另设 action 与独立 AUTH）；AS:276（Stop Conditions 没有列出分支删除）。
- **事实（只读 API 核对）：**
  - PR #14 于 2026-09-30 09:34:59 Asia/Shanghai merged；09:35:01 发生 `head_ref_deleted`，actor 为 `shchnk1103`。
  - 仓库 `delete_branch_on_merge=false`，所以这是显式删除。
  - `branches` 接口只返回 `main`。
  - PR #10、#11、#13 的分支也都在合并后数秒内被删除（AS:58、AS:96、AS:374–378）。这三次发生在 AU 签发之前，当时 L-01 未采用，不构成违规。PR #14 这一次发生在 AU（09:31 签发，AU:21）生效之后。
- **影响：** 实际损害很低：内容已全部 squash 进 `5dba7c3`，head `386b4bb` 仍可经 PR refs 取得，分支也可以恢复。但本 Assignment 设计的正是“外部可见的删除必须有授权”这一类规则，而自用记录在 AU 与 HD 的边界之外执行了它，并且事先写进了冻结文本。这是权威一致性问题，不是技术问题。
- **依据：** A-01（action/scope/exclusions 必须精确覆盖当前动作，范围扩大即 `UNKNOWN`）；R-05（外部、破坏性动作须解析当前有效授权）；D:337–338。
- **建议：** RC-1（记录并交 Human 处置）；C-R2-2（设计一个与 merge 授权绑定的窄删除类，或者明确禁止 `--delete-branch`）；把“远端分支删除缺少授权”加入 AS 的 Stop Conditions。

### ARCH-22 — Minor — 设计 Rev 1 的已批准字节没有落库，与 F-01 自己的可达性规则不一致
- **位置：** D:521–522（“被批准的历史字节若不在默认分支上……必须逐字落库到稳定路径”）；PA:121–137，尤其 PA:136（“设计 Rev 1 原字节未单独落库；其内容可由 PR #10 refs 取得”）；DI:154。
- **事实：** 我从 `320cbad` 取出设计文件复算：24111 bytes，sha256 `0896614956e1ece1f3cc68df92a2e18b8e141e629897a37bced80af72c0d44c2`，blob `59341ba555ce21573b7d2d8b07da8e375326bbc1`，与 PA 追加的绑定一致。但 `320cbad` 不是 `main` 的祖先，只含 `main` 的 clone 取不到这份字节。plan Rev 1 已按同一规则落库（HD-7），设计 Rev 1 没有。
- **影响：** 被取代的 PA 所接受的对象，只能靠 PR refs 复核。PA 已 superseded，所以影响有限；但 D:521–522 说的是“必须”，自用记录应当遵守。
- **建议：** RC-3。

### ARCH-23 — Minor — 经 extension 引用的非阶段 AUTH 不受 validator 检查；fail-closed 规则只覆盖“Authorization 上的” `kos.*`
- **位置：** D:343–344、D:529–530（cleanup / 远端分支 AUTH 通过 `extensions["kos.resource-ledger"].authorization_refs` 引用，“仍须满足 A-01 全链解析”）；D:36（“不能单独产生授权”）；D:39–41 与 PAD:42–44（fail-closed 只针对 Authorization 上的 `kos.*`）；D:624（V-L01-9 只列了缺 AUTH、Decision 非 accepted、issuer 不符、未知版本）；AS:28。
- **问题：**
  - 顶层 `authorization_refs` 有 KOS2402/KOS2437 保护（D:66–67），extension 中的引用却完全不在 validator 视野内。V-L01-9 没有覆盖 `target` 不符、`status` 为 revoked / superseded / consumed、`action` 不符的情况，也没有覆盖 extension 中引用了顶层 action 的 AUTH 的情况。
  - `kos.resource-ledger`（台账行、authorization_refs）与 `kos.planning.plan_ref`（D:580–582）都挂在 **Assignment** 上，同样参与授权判断。按现在的文字，消费者无法解释它们时并不必然按 `UNKNOWN` 处理。
  - R-07 Handoff Snapshot 要求列出“未消费授权”，D:136 只写了台账指针，没有说 extension 引用的 AUTH 如何进入 Snapshot。
- **判定：** 对不认识 extension 的读者，这仍然是 fail-closed：看不到 cleanup AUTH，就不会去清理。所以不是 Major。但 R2 工具是唯一的防线，必须写成可测规则。
- **建议：** C-R2-1：（1）在 R2 phase doc 中写明：extension 中的 AUTH 引用必须满足与 KOS2402/KOS2437 等价的检查（存在；`status: active`；`action` 与引用槽位一致；`target` = Assignment ID；`issuer_role` = `product_approver`；`decision_source` 为 accepted Decision），并补 V 行；（2）fail-closed 范围扩大为“任何参与授权解析的 `kos.*` extension，无论挂在哪类记录上”；（3）说明 extension 引用只是指针，不构成 D:36 所说的“单独产生授权”；（4）Handoff Snapshot 列出这类 AUTH。

### ARCH-24 — Minor — 两份 proposed Decision 的接受机制有几处要在接受时补齐
- **位置：** A2:15、PR3:15（`decision_source` 为“Proposed by Executor …”）；A2:65–66（“选项比较沿用 PA 的 Capability 1–3 表”，即 PA:73–96，没有固定 blob）；A2:12、PR3:12（`parent_refs` 没有包含被取代者 `PD-KOS-WORKSPACE-001-APPROACH` / `PD-KOS-WORKSPACE-001-PLAN`）；PA / PP envelope 也没有指向继任者的字段（schema 的 decision 对象没有 `supersedes_ref`），取代关系只存在于 Markdown banner（PA:3–7、PP:3–7）、A2:37–43、PR3:37–42 与 AS:131（`superseded_refs`）。
- **问题：**
  - 接受后，A2 的“Chosen approach”会引用一份已 superseded 且仍可追加内容（PA:121–137 就是事后追加的）的文件，而且没有按字节固定。
  - 取代链在机器层只由 AS 的 extension 表达。
  - 接受记录本身需要一个 docs PR 与 merge，而 HD:79 明确把 merge 授权限定在 R1 修订 PR。
- **建议：** RC-4：接受时（1）`decision_source` 改为 Human 逐字确认；（2）A2 对 PA 表格的引用按 PA 在接受 commit 上的 git blob 固定（5dba7c3 上 PA 的 blob 为 `684914eb57306e9f23a0ab2fa34cb3eef0522d57`），或声明只有设计 Rev 3 是规范性内容；（3）建议在 `parent_refs` 或 extension 中加入被取代者 ID；（4）接受决定同时写明该记录 PR 的 merge 与分支处理授权。

### ARCH-25 — Note — `plan_only` AUTH：事后签发、无到期、无绑定、范围按“文档类”而非路径界定
- **位置：** AU:16（`artifact_bindings: []`）、AU:17（scope）、AU:21（`issued_at` 09:31）、AU:22（`expires_at: null`）、AU:49–50（消费规则）。
- **观察：**
  - 按我在 round 1 记下的 validator 规则（V:1180–1191），这份 AU 是合格的：`status` active；`action` = AS:11 的 `plan_only`；`target` = AS:6 的 `KOS-WORKSPACE-001`；`issuer_role` 与 AS:23 逐字相同；`decision_source` 解析到 accepted 的 HD（HD:9、HD:35–36）；`supersedes_ref` null（首份，AU:23）；`unconsumed`（AU:24）。
  - 它签发于 R1 修订起草之后（DI 与 D 的修订先于 09:31），实际上是对已完成的文档工作补发授权。由于 HD 在 09:10 已授权该 PR（HD:16–17），这不构成越权。
  - `docs/project-adaptation.md` 属于 Kit 规范性文档，它的修改由 HD-2 以 Decision 直接授权（HD:60；AS:215–217），符合 D:500–501“由另行批准的 phase AUTH 或 Decision 明确授权”。
  - 新的 Decision 本身没有引入权威或生命周期问题：HD 只授权一个 PR、它的 merge 和一份 AUTH（HD:16–17、HD:72–79）；A2 与 PR3 在接受前明确不能作 `decision_source`（A2:34–35、PR3:34–35），outcome 也明确不授权任何实施（A2:17、PR3:17）。取代发生在继任者被接受之前，所以现在没有 accepted 的 Approach / Plan。这一点已如实写出（PA:5–6、PP:5–6、AS:267–268），且 Assignment 仍停在 `acknowledged` / `plan_only`，属于 fail-closed，可以接受。
- **建议：** C-R2-4。

### ARCH-26 — Note — CI：action 按可变 tag 固定，Python 版本未固定；CI 结果不在仓库证据内
- **位置：** WF:16（`actions/checkout@v4`）；HD:68（写的是“pinned”）；WF:8–9（`contents: read`，好）；WF:13（`ubuntu-latest`）；EV:38–41。
- **观察：** `@v4` 是可变 tag，不是 commit SHA；也没有 `setup-python`。我核对了 check-runs：PR head `386b4bb` 上，GitGuardian 于 09:33:59 success，`tests` 于 09:34:40 success；merge 时间是 09:34:59，所以 HD-11 的“全部 check 绿后合并”条件**成立**。`5dba7c3` 上的 `tests` 于 09:35:38 success。我在本地副本上复跑 `bash tests/run.sh`：exit 0，H-01 PASS，72 tests OK。另外 EV:5–6 说“提交前运行”“09:35 前后”，而 PR 唯一提交的时间是 09:33:10。这是时间表述的精度问题，归 Quality lane 判断。
- **建议：** C-R2-5（可选）。

### ARCH-27 — Note — `kos.release-evidence` 被当作 extensions 命名空间的先例，但它其实是独立 manifest 的合同标识
- **位置：** D:34（“先例：`kos.release-evidence`”）；PAD:40（“如 `kos.release-evidence`”）；对照 `ops/release-evidence.md:40`（“顶层 `contract` 必须为 `kos.release-evidence`”）。
- **观察：** 它是一个独立 manifest 的 `contract` 字段值，不是 record envelope 的 extension key。作为“`kos.` 前缀归 Kit 所有”的命名先例是成立的，作为“extensions 用法”的先例并不准确。新的 fail-closed 规则不会影响既有 release-evidence 的使用（它不在 Authorization extensions 中）。
- **建议：** R2 的 ID / 命名空间登记表把“合同标识”和“extension 命名空间”分成两列（DI:186）。

---

## 5. 对两份 proposed Decision 与 `project-adaptation.md` 修改的评估

**`PD-KOS-WORKSPACE-001-APPROACH-2`（A2）：**
- 绑定正确：A2:16、A2:49–52 以 path + sha256 + blob 绑定设计 Rev 3，我复算一致。
- 权威边界清楚：A2:17、A2:29、A2:34–35 写明 proposed 期间不授权任何事项，也不能作 `decision_source`。
- trigger 完整：A2:11 包含 `architecture_review_findings`、`quality_review_findings`、`design_digest_changed`。
- 取代理由成立：A2:40–42 按 D:536–542 属 substantive，理由站得住。
- Domain Owner 立场没有预先主张（A2:68–71）。
- 路线本身（三份可选 ops 合同、只用 extensions、compatible minor，A2:59–63）在架构上成立，与 round 1 的判断一致。
- 需补：ARCH-24。

**`PD-KOS-WORKSPACE-001-PLAN-REV3`（PR3）：**
- 绑定正确：PR3:16、PR3:48–51 绑定 plan Rev 3，我复算一致；PR3:55 写明任何字节变化都使绑定失效。
- PR3:57–65 的治理选择与 D 和 P 一致：phase doc 批准 = accepted Decision；`environment_lease` 延至 R5。
- PR3:69–71 不签发任何阶段 AUTH，也不标记 R1 完成。
- P 的阶段结构（R1 → R2 → R5，R3/R4 移出）解决了 ARCH-09。R1 Exit 可测（P:52），R2 Entry 与 Exit 明确（P:65–66）。
- 需补：ARCH-24。

**`docs/project-adaptation.md`（PAD:39–44）：**
- 我同意这项修改。它澄清了 round 1 指出的适用范围歧义：规则同时覆盖 Profile 与 record envelope；`kos.` 前缀保留给 Kit；只收窄；镜像到 scope/exclusions；无法解释即 `UNKNOWN`。
- 它由 HD-2 授权（HD:60）。
- 措辞建议（不阻挡）：fail-closed 的适用范围在 R2 扩大到参与授权解析的所有 `kos.*` extension（ARCH-23）；先例的措辞见 ARCH-27。
- 这是 Kit 规范性文字，在 R2 与版本决定之前就已进入 `main`。发版时应进入 CHANGELOG，本次未改 CHANGELOG（HD:78）。

**Architecture 立场：同意两份 Decision 进入 Human 接受环节——yes with conditions。** 条件是 RC-1–RC-4 在接受前或接受时满足。Quality lane 的 round 2 结论是独立的另一项前提（DI:205、P:52）。本 lane 对 HD-2（`kos.*` 保留与 fail-closed）、HD-5（Exit 边界）、HD-7（绑定方式）三项的架构内容表示同意。这是本 lane 的立场记录，按 A2:70–71 由 Human 在接受时一并记录；本报告不构成接受。

---

## 6. Minor / Note 处理与 §6 延后项是否可接受

- **Minor / Note 的处理：可以接受，而且比 round 1 的要求更严格。** round 1 只建议 Minor/Note 在 R2 一并处理或按 M-03 登记。实际上 20 项全部以 `fix` 处置（DI:158–163），其中 ARCH-12、14、16、20 已在 R1 完全落实，ARCH-10、13、15、18 落实了 R1 部分并把剩余转入 R2。这里没有用 `accept` 回避任何问题（HD-12），也就不涉及 R-06 的 risk owner。唯一的例外是 ARCH-18：它受账号结构限制，只能部分解决；Human 已用 HD-6 明示接受这个机制，本 lane 不再要求更多。
- **§6 延后到 R2 / R5 的项：可以接受。** DI:175–196 列出的 1–15 项和 R5 项，都是“规格已定、具体 schema / 算法 / 实现待写”的内容：digest 规范化算法、各命名空间 JSON Schema、lease schema、守卫判定、登记表、依赖下限等。它们本来就是 round 1 条件中“在 R2 phase doc 前满足”的部分，没有一项是被推迟的 R1 权威或边界问题。P:64 已把它们列为 R2 phase doc 的必需输入，P:65 规定 R2 Entry 需要 accepted 的 phase doc Decision，因此它们不会被跳过。补充两点：
  1. 设计中另有几处写了 carried-forward，但 DI:175–193 没有逐项编号，例如 D:132（一致性 evaluator，对应第 7 项）、D:404–405（Q-12，对应第 2 项）、D:568–569（对应第 9 项）。经核对都有对应项，没有遗漏。
  2. ARCH-21 和 ARCH-23 引出的 C-R2-1、C-R2-2 应**追加**到该清单中。
- **DI 计数：** DI:167–171 的 20 / 17 / 2 分类与我逐项判定的结果基本一致。差别在 ARCH-08：DI:169 记为“完全落实”，我判为“部分解决”（设计 Rev 1 未落库、squash commit 未记）。

---

## 7. 明确非声明（non-claims）

- 本复审**不构成** Accept：不接受、不修改、不取代任何 Decision（含 A2、PR3、HD、PA、PP），不标记阶段 R1 完成，也不满足 P:52 第 (4)、(5) 条。
- **不签发、不消费、不修改**任何 AUTH（含 `AUTH-KOS-WORKSPACE-001-PLAN`），不批准任何 phase doc，不授权 R2。
- **不授权** merge、分支删除、tag、Release、`VERSION`/CHANGELOG，也不授权修改任何 adopter。
- 未 clone；未在 GitHub 上开启、评论、approve 或合并任何 PR/Issue；未创建或删除分支；没有在任何地方发布内容。所有 GitHub 访问都是只读 GET。validator 的复跑与负向对照只在 box 本地的临时目录（`/tmp/kos-r2-scratch`、`/tmp/kos-r2-tests`）中进行。
- 我复跑的 validator / tests 结果属于 Architecture 的核对，**不是** `Quality-reverified` 证据，也不是 Gate 证据；Quality 结论由 Quality lane 独立给出。
- 未采信执行者自评：DI §3 的“R1-rev 已落实”列、DI:94–95 的 C1–C11 落实声明、EV 的结果，都已按上文逐项独立核对；与自评不一致之处见 ARCH-08、ARCH-21、ARCH-22。
- ARCH-21 中 09:35:01 的删除事件发生在冻结 SHA 之后，属于只读观察；这条 finding 的依据是冻结 SHA 内的文本（AS:383–384 与 AU:18、HD:69 的冲突）。
- 本报告的独立性资格由 Human 最终判定（见文首披露）。

## 8. 收尾状态

- **已授权（记录在 5dba7c3 中，非本复审授予）：**
  - HD（`PD-KOS-WORKSPACE-001-R1-HD`，accepted）授权 R1 修订 PR、它在全部 check 绿后的 squash-merge（已发生，check 先绿后合并，已核实），以及 `AUTH-KOS-WORKSPACE-001-PLAN`；
  - `AUTH-KOS-WORKSPACE-001-PLAN`：active、`plan_only`、unconsumed，A-01 链可解析，无 KOS2402/KOS2437；
  - Assignment 为 `acknowledged`，`authorization_action: plan_only`。
  - 本复审**没有**授权任何事项。
- **待授权 / 待决：**
  1. RC-1：PR #14 head 分支删除的 Human 处置；
  2. RC-2：squash commit 入 History 与 RES-5 回写（期限 2026-10-01 09:35 Asia/Shanghai）；
  3. RC-3：设计 Rev 1 字节落库，或 Human 记录例外；
  4. RC-4：Human 按 HD-6 接受 A2、PR3（含 `decision_source` 改写、引用固定，以及记录 PR 的 merge / 分支处理授权）；
  5. Quality lane 的 round 2 结论；
  6. R1 closeout（`plan_only` AUTH 标 `consumed`，或由 R2 AUTH 取代）；
  7. R2 phase doc 与 R2 AUTH（须先满足 C-R2-1–C-R2-5）；
  8. 版本、tag、Release 各需独立授权；
  9. 是否认定本报告满足 required-independent（Human）。
- **Blocker：** 本复审**没有 Blocker 级 finding**。R1 closeout 目前受以下事项阻挡：RC-1–RC-4 未满足；Quality lane round 2 未交回；A2 / PR3 仍为 `proposed`。R2 入口另受 C-R2-1–C-R2-5 与 P:65 Entry 的阻挡。
