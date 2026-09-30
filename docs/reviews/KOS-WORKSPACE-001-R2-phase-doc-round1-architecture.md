# KOS-WORKSPACE-001 阶段 R2 phase doc 草案：Architecture 独立审阅（R-a，只读）

- **审阅者与独立性披露：** 审阅者为 `KOS Architecture Reviewer`（agent id `fcb4dac4-3537-48b6-9d1b-1659f0fe9f9e`），是独立于执行线（iOS开发大师 / Grok Bot Executor）的单独 agent，未参与 KOS-WORKSPACE-001 的设计与实现，也没有参与本草案的起草，结论未采纳执行者自评。需如实披露的共享面：各 agent 运行在同一台共享主机上，`gh` 登录的也是同一 GitHub 账号 `shchnk1103`（见 ARCH-18）；审阅全程只读。**是否据此认定本审阅满足 required-independent，由 Human 最终判定。**
- **被审文件：** `/workspace/kw001/drafts/kos-workspace-001-phase-R2.md`。只读复制到 `/workspace/kos-ws-001-review/r2doc/kos-workspace-001-phase-R2.md`，原文件未改动。
  - 53217 bytes，419 行，LF，合法 UTF-8。
  - **sha256 `8dfb66c3134acd19939379e5c8e63f60edd160f8b5532cb95f8552696023ac05`**，与给定值一致。
  - git blob `dd70d53154dbb9496432309db4399f6023e1a7aa`。
- **基线：** kos-agent-kit `main` = `d68d1d6da54c25878b719431c0b487104769337a`，本地副本在 `src-r1c/`。2026-09-30 13:06 Asia/Shanghai 核对时 **main 未前移**；远端只有 `main` 一个分支，没有 open PR。
- **审阅时间：** 2026-09-30 13:06–13:50 Asia/Shanghai。
- **方法：** 逐行阅读草案；对照 `src-r1c` 中的以下文件：设计 Rev 3（D）、plan Rev 3（P）、处置记录（DI）、Assignment（AS）、AUTH-PLAN-2（AU2）、`scripts/kos_validate.py`（V）、`schemas/kos-record-v1.schema.json`、`ops/`、`.github/workflows/tests.yml`，以及本 lane 的 round 2 报告（`R1-round2-architecture.md`）、round 2 核对（`R1-round2-verification-architecture.md`）、R1 收尾核对，和 Quality 收尾核对。
  - 复算了草案 §0 所列全部 digest，全部一致，包括 box 上两份收尾核对记录。
  - 用只读 `gh api` GET 核实了 run `36663508674`（pull_request，`f06f060`，success）与 `36663605257`（push，`d68d1d6`，success）。
  - 测得 AS envelope 为 9242 bytes，深度 6，含 7 行台账。
  - 未 clone，未写任何远端，未 commit 或 push。
- 行号记法：草案行号记作 `R2:<n>`；仓库文件按 `src-r1c` 的实际行号。

---

## 1. 结论：**Pass with conditions**

草案整体结构正确，符合本 lane 此前的立场。已经做好的部分：
- 现行 validator 行为表准确（逐码对照源码，见 §6）；
- A-01 解析器与 fail-closed 范围满足 C-R2-1；
- R2 AUTH 形态满足 C-R2-4（按我 round 2 核对 §3 去掉了 `supersedes_ref`，改为 `null`，并按 D:510 使用 `kind: sha256` 绑定）；
- D-3 (i) 与我 §3 的“消费 + 记录”一致，AUTH 上不放 `kos.*`；
- 每个命名空间都有 schema 与 evaluator；Kit / 项目边界、R3/R4 移出、不改 validator 默认行为这些边界都清楚；
- 草案适合按 path + sha256 + blob 绑定（没有状态头，LF / UTF-8）。

问题集中在两处，各有 **2 个 Major**：
- **承载分支与删除授权：** R2A-01（终端承载分支例外违反 L-01 hard gate）、R2A-03（D-5 形态不够窄、没有与 merge 授权绑定、本 Assignment 自己也不用它）；
- **步骤的授权边界：** R2A-02（S1–S9 的路径白名单漏掉 Assignment，自相矛盾）、R2A-04（S0a 没有授权来源，且有硬期限）。

它们都可以通过修改文本解决，不需要改设计，因此不构成 Fail。**这些修改会改变授权边界与步骤范围，属于 substantive 修改；按 HD2-5，修订后的字节需要本 lane 做一次窄范围的冻结复审（R-a round 2，可以以 diff 为输入）。**

---

## 2. Findings

| ID | 严重度 | 位置 | 依据 | 建议 |
|---|---|---|---|---|
| **R2A-01** | **Major** | R2:371（D-1 (A) 终端承载分支例外 `--closeout --carrier`）；R2:230（V-L01-22）；R2:302（X6） | D:234–242 规定进入 `closed` 前每一行必须是 `released`、`transferred` 或合规的 `retained`，且 “`live`……均阻止 `closed`”（D:241）。V-L01-2（D:617）的失败条件就是“被放行”。终端例外等于在 Kit 工具与合同里放宽 L-01 hard gate，属于设计 substantive 修改（D:536–538；P:35–38 “放宽任一授权边界表述一律为 substantive”）。草案给的后备方案“`transferred` 给常设 owner”在状态转移表中也走不通：没有 `live → transferred`（D:201–213），只能从 `retained` 或 `release-failed` 转入。另外，**终端情形在 R2 内不会出现**：R2 Exit 不是 Assignment closeout，后面还有 R5 | 从 R2 phase doc、S3 的 `--closeout` 选项和 S7 的合同文本中**删除终端例外**。终端承载分支的规则延后到 Assignment closeout 之前，走设计 revision 加新的 Approach Decision。可以在那时考虑的合规候选：`live → retained`（`keep`，字段完整）→ `transferred` 给常设 owner 记录（D:207、D:210、D:258–260）。V-L01-22 只覆盖非终端规则 |
| **R2A-02** | **Major** | R2:97（“文件列之外的路径出现在 diff 中即停止”）；R2:99–111（S1–S9 的“文件”列）；R2:347（R2 AUTH scope “limited to the files listed per sub-step”）；R2:372（D-2 (b) “diff 限于本文件所列路径”）；对照 R2:322、R2:371、R2:303 | 草案要求每个 PR 分支“在该分支第一个推送提交中预登记”（R2:322），要求把 N 的 `released` 写进 N+1（R2:371），还要求在 History 中记下各 PR 的 squash commit（R2:303）。这些都必须修改 `docs/assignments/KOS-WORKSPACE-001.md`。但 S1–S9 的文件列都不含该文件（S9 也只列了 evidence）。按原文执行，每个 PR 都会触发 Stop，或者台账规则被默默跳过，两种结果都不能接受 | 在 S1–S9 每一步的白名单中加入 `docs/assignments/KOS-WORKSPACE-001.md`，并限定只允许改动这些内容：台账 envelope 行、`## Resource Ledger` 派生表、History 与 Current Status 的 append-only 条目。同步修改 R2 AUTH `scope` 与 D-2 (b) 的路径条件。`kos-plan-check` 或 §6.2 的每 PR 检查要能判定“Assignment 改动仅限上述位置” |
| **R2A-03** | **Major** | R2:375（D-5 (a)）；R2:363；R2:183（第 17 项）；R2:144、R2:224（V-L01-16） | **① 不够窄：** C-R2-2 要求的是“与 merge 授权绑定的窄 action”。D-5 (a) 只写了 `res_id` 白名单、PR 已 merged、head 相等、merge 之后执行、不用 force，缺少以下约束：`target` 与 host / 仓库界限（`github.com/<owner>/<repo>` 取自行 locator，并在 `scope` 文本中重复）；ref 名与行 locator 逐字相等；排除默认分支与受保护分支；只作用于 `live` 且 `release_trigger: pr_merge` 已触发的行；删除前一刻用只读 API 复核远端 head 等于 PR head（比较后删除）；receipt；`expires_at`；固定下限 exclusion（如 `default_or_protected_branch`、`unmerged_or_unarchived_branch`、`other_task`、`row_outside_snapshot_or_bounds`、`force_flags`、`merge`、`tag`、`release`）；失败时进入 `release-failed`，不得“换个方式删”（D:215–216）。它也没有写明**与哪一份 merge 授权绑定**。**② 没有可测性：** 没有任何 V 行检查这些谓词（V-L01-16 只断言 `kos-cleanup` 会跳过）。**③ 本 Assignment 不用它：** D-5 的建议和 R2:363 让 R2 继续由 Decision 授权删除，同时 R2 AUTH 排除 `remote_branch_delete`。这符合 R-05（`ops/kos-2.2-operational-reliability.md:25`，执行时解析有效的人类 Decision），但与 D:337–338 “须另设 action 与独立 AUTH”不一致，而本 Assignment 自称以 L-01 dogfood | ① 补齐上述谓词，并规定 AUTH 的 `scope` 与 `kos.resource-ledger` 必须点名所绑定的 merge 授权（Decision ID 或 PR 号），同时列出 `res_id` 白名单；② 在共享库（S2）中实现谓词 evaluator，并新增 V 行（例如 V-L01-25：每个谓词各有一条反例 → `UNKNOWN` / `release-failed`；receipt 符合 schema）；③ 本 Assignment 二选一，并写入批准 Decision：（i）在 S0b 签发 `delete_task_remote_branch` AUTH，经 `kos.resource-ledger.authorization_refs` 引用，用来 dogfood；或（ii）明示“R2 仍按 HD2-2 由 Decision 授权删除，作为对 D:337–338 的 Human 例外”。本 lane 倾向（i） |
| **R2A-04** | **Major**（时间敏感） | R2:101（S0a 行没有授权来源）；R2:383（开放问题 (2)）；R2:393 | S0a 的内容（台账写回、核对记录落库、索引追加）不在 AU2 的 scope 内（AU2:20 “R2 phase doc … only”），`merge` 也被 AU2 排除（AU2:21）。S0a 又必须在 **2026-10-01 11:15 Asia/Shanghai** 前进入 `main`（D:121–123、D:220），距本审阅约 22 小时。开放问题 (2) 把“单独的 merge 授权”写成有条件才需要，但 S0a 是 S0b 的前置，它的授权**不可能**来自 S0b 的 Decision | 在草案中写明：S0a 不由本 phase doc 授权，需要 Human **现在**单独授权三件事：内容、squash-merge、head 分支处理（HD2-2；建议合并时不删除，由 S0b 按 D-1 处理）。S0a 与 R-a 解耦。S0a 同时应当：在处置记录追加一节（§6 追加 3），对 CO-Q-01..05 与 O-1..O-5 给出 M-03 处置；补记 CO-Q-02 ①（EV3 运行时间窗与提交时间不符） |
| R2A-05 | Minor | R2:371（“main 上每一时刻都如实”）；R2:322（规则 (3)） | 按 D-1 (A)，从删除 N 的分支到 N+1 合并之间，`main` 上 N 的行仍为 `live`，与实际不符，时长取决于 N+1 何时合并。只有 PR head 是如实的。另外，规则 (3) 要求“第一个推送提交即登记”，但 CreateEvent 时刻只有推送后才知道，`created_at` 的取值顺序没有写明 | 改写为“滞后有界”，并规定次序：N+1 的全部 check 绿 → 删除 N → 推送写回提交 → 再次绿 → 合并。若删除后 24 小时内 N+1 未合并，就停止并记录 `observed_absent`。规则 (3)：首个提交用 `created_at_source: executor_clock`，只允许在同一 PR 内更正为 `platform_event` |
| R2A-06 | Minor | R2:372（D-2 (b)）；R2:396 | D-2 (b) 让一份 Decision 同时批准阶段并预先授权 9 次 merge，而实现要到全部合并后才接受独立审阅（R-b）。这与 P:31、P:71（merge 需独立授权）以及 R-05 并不冲突，前提是 Decision 把 merge 授权写成独立的条款，并且每次 merge 前的条件可核验。现文只在最后做 §6.2 第 5 行检查（X3） | 批准 Decision 把 merge 授权写成独立的逐条条款，可撤回；每次 merge 前在 History 记录：全部 check 绿的 run ID、`git diff --name-only` 属于白名单（含 R2A-02 的限定）、冻结路径（§6.2 第 5 行）零差异。任一不满足就停止，改为逐个 PR 请求 Human 授权。revert PR 的 merge 授权需要另外写明 |
| R2A-07 | Minor | R2:143；R2:409（§11 第 8 条） | `git update-ref -d` 绕过了 `git branch -d` 的内建保护，尤其是“不能删除被某个 worktree 检出的分支”；功能上相当于经过比较的强制删除 | 增加谓词：分支没有被任何 worktree 检出（`git worktree list --porcelain`），也不是当前 HEAD；V-L01-15 增加这一反例。§11 第 8 条写明这是对设计“不传 force 类参数”的解释（语义上等价的保护已经重新实现），交由 R-a 确认 |
| R2A-08 | Minor | R2:380（D-10）；R2:232（V-L01-24） | D:339–340 规定示例中的 **18** 个 token 是固定下限，adopter “只能增加”。把 Kit 的下限改成 19，会让 V-L01-24 把完全符合设计的 18-token AUTH 判为 `UNKNOWN`，这是对规范性文本的改动 | evaluator 的下限保持 18；`tag` 加进模板与示例，并写进本 Assignment 的 AUTH（adopter 可以增加）。下限本身的变更留到设计 revision 或 R5。如果 Human 选择 19，就在批准 Decision 中明示这是“只收窄的设计偏离” |
| R2A-09 | Minor | R2:88–92（台账大小策略） | 把终态行移进 History 的 “Ledger archive” 后，canonical 台账就分成了 envelope 与 Markdown 正文两处，与 D:127–129（envelope 为 canonical，Markdown 为派生视图）不一致。按现状估算（9242 bytes / 7 行），约 30 行才会到 75% 上限，R2 预计增至约 18 行 | 保留 `--size` 预警；**归档机制延后**到确有需要时，并写明规则：归档条目 append-only，不得反归档；`--closeout` 与 `--consistency` 复算归档 digest；说明 Markdown 表如何处理已归档行。或者把归档条目定义为 envelope `archive` 指针加上外部 evidence 记录 |
| R2A-10 | Note | R2:374（D-4 理由） | `phase_execution` 本身也是 AU2 的 exclusion token（AU2:21），“`source_change` 是 exclusion token，作 action 易混”这一理由同样适用于它 | 保留 `phase_execution`，但改写理由；在登记表（S7）中区分 action 词汇与 exclusion token |
| R2A-11 | Note | R2:339（R2 AUTH `revalidation_triggers`） | 草案把 plan 与设计列为被绑定输入（R2:19），但 R2 AUTH 的 trigger 中没有 `plan_digest_changed` 与 `design_digest_changed`（R2:276 已定义这两个词） | 加入这两个 trigger，或说明它们已经经由 `phase_doc_digest_changed` 间接覆盖 |
| R2A-12 | Note | R2:36–37；R2:203；R2:103 | ① 待绑定的字节中引用了只存在于 box 上的路径，普通 clone 无法复核；② 映射表漏掉 CO-Q-02 ①（EV3 时间窗）；ARCH-22、ARCH-24、A-5（R1 已关闭）没有“已关闭”行；③ S1 写“`actions/setup-python` 以 SHA 固定”，但现行 `tests.yml` 没有使用 setup-python，这是**新增**的第三方 action | ① S0a 落库后，改引仓库路径（sha256 不变）；② 补行；③ 写明这是新增依赖，并同样用 SHA 固定 |
| R2A-13 | Note | R2:99 表头 | S 表只有“验收”列，没有逐步的 Entry、授权来源、merge / 分支处理 | 增加这三列（例如 “Entry：前一步已合并、本分支行已登记、R2 AUTH `active`”），便于逐 PR 判定 |
| R2A-14 | Note | R2:310（R-a 冻结输入 = S0b PR head 的字节） | 本审阅针对的是 box 上草案 `8dfb66c3…`。E4（R2:290）必须针对同一份字节成立 | 修订后的字节需要 R-a round 2；S0b PR head 的 phase doc 字节必须等于 round 2 审阅过的字节（sha256 与 blob），否则重新审阅 |

---

## 3. D-1..D-10 立场

| D | 草案建议 | Architecture 立场 |
|---|---|---|
| **D-1** | (A) 延迟删除 + 终端例外 + 规则 (3) | **非终端承载分支：同意 (A)**，附 R2A-05 的次序与 24h 界限。这样 merge 时从不删分支、不使用 `--delete-branch`，符合 HD2-2 与 AS:336–340 的 Stop Condition，也消除了 ARCH-21 的模式；每次删除都在一份写明删除的授权之下执行（D-2 或 D-5），符合 A-01 / R-05。**终端例外：不同意**。它违反 D:234–242 与 V-L01-2，而且 R2 内不需要（R2A-01）。不选 (B)，理由与草案相同：它放宽 D:121–123。(C) 合规但每次都需要 Human 动作，可作为 (A) 失败时的后备。规则 (3)：同意，附 `created_at_source` 次序 |
| **D-2** | (b) 批准 Decision 一次授权 S1–S9 | **有条件同意**：R2A-02 与 R2A-06 的条件都满足之后。merge 授权必须写成独立条款，逐次核验并记录；任一条件不满足即停止 |
| **D-3** | (i) AUTH-PLAN-2 标 `consumed` | **同意。** 与本 lane round 2 核对 §3 第 2 点的“消费 + 记录”一致；接续关系写入 History、批准 Decision 与 `kos.planning.authorization_history`（Assignment 上），不写在 AUTH 上 |
| **D-4** | `phase_execution`；expires_at 由 Human 逐字写出（建议 2026-12-31） | **同意**。`expires_at` 必须出现在 Human 的逐字确认中（O-1）；同一确认中顺带确认或更改 AU2 的值。理由的措辞见 R2A-10 |
| **D-5** | (a) Kit 合同定义 `delete_task_remote_branch`；本 Assignment 仍按 HD2-2 | **方向同意 (a)，但现文本不够窄**（R2A-03）。须补齐 target、host / 仓库、ref、默认 / 受保护分支、比较后删除、receipt、到期、固定下限、evaluator 与 V 行，并与具体的 merge 授权绑定。本 Assignment 倾向在 S0b 签发该 AUTH 以 dogfood；如果不这样做，批准 Decision 要明示这是对 D:337–338 的 Human 例外。`kos-cleanup` 永不删除远端分支，同意 |
| D-6 | 登记表 `ops/contract-registry.md`；`KOS3xxx` + token；只接受 `"1.0"`，`--accept-proposed` 只用于只读报告；两个新字段；`scripts/kos_lease.py`，`kos-sim` 作别名 | **同意。** 已确认 V 中没有 `KOS3` 码段，`ops/` 下也没有现成的登记表，不构成平行系统。注意：码与 token 在 S2 固定，而 V-REG-1 要到 S7 才能跑，S2–S6 期间要有临时常量表 |
| D-7 | (a) 由批准 Decision 逐项授权 CI 固定与 `project-adaptation.md` 同步 | **同意 (a)，而且不需要 plan revision**：P:64 已把“处置记录中所有标为 carried-forward 的要求”列为 R2 phase doc 的必需输入，第 16 项与第 21 项都在其中。修改 `.github/workflows/tests.yml` 属于 `source_change`（D:499–500），已被 R2 AUTH scope（按每步文件）覆盖。Python 3.10 与 3.12 矩阵、`ubuntu-24.04` 可以接受 |
| D-8 | (a) tar + gzip，zstd 可选 | **同意**；R2 只写合同文本，不交付归档工具，与 P:63 一致 |
| D-9 | (a) 可选回退规则，不作默认 | **同意**；回退规则须要求完整的 64 位 digest（O-2）与被确认规则所在记录的 digest（CO-Q-03），并继续建议长期采用 Human 独立账号或签名提交 |
| D-10 | 下限加 `tag`，变为 19 个 | **倾向不改 evaluator 的下限**（R2A-08）；`tag` 放在模板与本 Assignment 的 AUTH 中 |

---

## 4. 本 lane 条件与专项核对

| 项 | 判定 | 证据 |
|---|---|---|
| C-R2-1（extension 引用的 AUTH 做等价检查；fail-closed 覆盖 AUTH 与 Assignment 上的 `kos.*`；extension 引用只是指针；Handoff Snapshot 列出） | **满足** | R2:128–133、R2:78、R2:86、V-X-2 / V-X-3 / V-X-4（R2:241–243）、S8（R2:110） |
| C-R2-2 | **部分满足** | 见 R2A-03 |
| C-R2-3（第 1–15 项、ARCH-19 与续列逐条复述） | **基本满足** | 见 §5，缺口在 R2A-12 |
| C-R2-4（不含 `supersedes_ref`：`expires_at`、非空 sha256 绑定本文件） | **满足**（形态） | R2:345、R2:352–353、R2:359–360；实际值待 Human 确定（D-4） |
| C-R2-5 | **满足** | S1（R2:103）；setup-python 属新增依赖，见 R2A-12 |
| `kos.*` fail-closed 扩展范围 | **满足** | R2:132–133 |
| validator 行为表（KOS2219 / 2402 / 2436 / 2437 / 2113 等） | **准确** | 逐项对照 V：KOS2219 在 V:566–567 触发（V:1446–1455 按归一化后的 `unknown` / `todo` 判定）；advisory 模式下非结构性诊断为 warning（V:181–185）；KOS2402 / KOS2437 在 V:914–919、V:1180–1191；KOS2433 / KOS2436 在 V:980–986；KOS2403 只检查 envelope 顶层 `decision_source`（V:920–921），而 `authorization.decision_source` 只检查非空（V:804–806），草案所说的缺口成立；binding kind 枚举在 V:1225 与 schema:106；KOS2113 / KOS2116 在 V:485、V:498 |
| 台账大小策略 | **有，但需收紧** | R2A-09 |
| 每个命名空间的 schema 与 evaluator | **满足** | D:51–56 的 4 个命名空间，加 lease 文件与报告，共 6 份 schema（R2:104）；共享 evaluator `scripts/kos_workspace.py`；parity test 沿用 `release-evidence` 先例 |
| Kit / 项目边界 | **满足** | R2:60–66、R2:109、R2:177；R3/R4 属 adopter（P:73–79） |
| 无平行系统 | **满足**（R2A-09 除外） | lease 文件是 host 运行态（D:454、D:648）；receipt 与 reconcile 写入 History 或 evidence；登记表是新文件，没有与之竞争的既有登记 |
| 适合绑定 | **满足** | 没有状态头（R2:3–5）；LF / UTF-8；自引用 digest 只出现在 `json` 示例的占位符中（R2:345），可以接受；修订后要在 Revision log 追加 Rev 2 |
| 与 plan Rev 3 R2 Entry / Exit（P:65–66）对齐 | **满足** | E1–E3 对应 P:65；X1–X4 对应 P:66，X5–X7 是加严。P:69 的 `~/.kos-work` 条件分支见 §11 第 11 条 |
| 步骤次序与决定 / 执行的捆绑 | **有问题** | S0a 应当独立（R2A-04）；S0b 是纯记录步骤，与 CLOSEOUT 先例一致，可以接受；D-2 (b) 的捆绑见 R2A-06；逐步 Entry 与授权见 R2A-13 |

---

## 5. carried-forward 映射覆盖核对（草案 §5，R2:165–211）

| 来源 | 草案落点 | 判定 |
|---|---|---|
| DI §6 第 1–15 项（DI:177–193） | R2:167–181，逐项对应 | **完整**。第 2 项的守卫细节见 §4（R2:139–148）；第 4 项见 §2 与 R2:88–92 |
| ARCH-19（DI:188，第 10 项） | R2:176，D-8 | 完整 |
| 第 16 项 C-R2-1 | R2:182 | 完整 |
| 第 17 项 C-R2-2 | R2:183，D-5 | 已映射；内容不足见 R2A-03 |
| 第 18 项及 18a–18e（R2-Q-03、R2V-Q-04/05、CO-Q-01、CO-Q-04、O-4） | R2:184–189 | 已映射；D-1 终端例外见 R2A-01，写回授权见 R2A-04 |
| 第 19 项 C-R2-3 | R2:190 | 完整 |
| 第 20 项（我的核对 §3：`supersedes_ref` 为 null、消费 + 记录、AUTH 上不放 `kos.*`） | R2:191，§8，D-3 | **完整且表述准确**（R2:359–362） |
| 20a（O-1、CO-Q-05 ①）；20b（CO-Q-05 ②） | R2:192–193 | 完整 |
| 第 21 项 C-R2-5 | R2:194 | 完整 |
| 第 22、23 项（R2-Q-02、R2-Q-08） | R2:195–196，被绑定正文的改写延后 | 延后的理由成立：plan 与设计的字节已被绑定 |
| 第 24 项 a–f | R2:197–202 | 完整 |
| ARCH-21 / 23 / 25 / 26 / 27 | 第 17 / 16 / 20 / 21 / 8 项 | 完整 |
| ARCH-22、ARCH-24、A-5 / R2-Q-14 | 未列 | R1 已关闭（RC-3；CO-2），**建议补“已关闭”行**（R2A-12） |
| 收尾 O-1..O-5 | 20a、O-2 行、O-3 / O-5 行、18d | 完整 |
| Quality CO-Q-01..05 | 18d、Q-2 行、18e、20a / 20b | **CO-Q-02 ①（EV3 时间窗）缺失**（R2A-12） |
| R5 承接 | R2:206 | 完整 |
| 计数（R2:208–211，共 40 行） | 我逐行计数为 40 | 一致 |

---

## 6. §11 输入不一致逐条评估（R2:399–413）

| # | 是否正确识别 | 处理是否得当 |
|---|---|---|
| 1 | 正确：AU2 使用 `kind: file`，D:510 要求阶段 AUTH 使用 `sha256`；schema 允许 `file` 带 `sha256` 属性（schema:101–109） | 得当 |
| 2 | 正确（V:804–806、V:920–921） | 得当（由 V-F01-5 承担） |
| 3 | 正确 | 处理不完整：应写明 S0a 需要 Human 单独授权（R2A-04） |
| 4 | 正确 | 得当；依据可以补上 P:64（见 D-7 立场），这样就不必归为 plan substantive |
| 5 | 正确 | 倾向不改 evaluator 的下限（R2A-08） |
| 6 | 正确 | 得当 |
| 7 | 正确 | 得当（只读模式加 non-authoritative 标注） |
| 8 | 正确 | 须补“未被 worktree 检出”的谓词，并写明这是对设计的解释（R2A-07） |
| 9 | 正确 | 得当 |
| 10 | 正确 | 得当（取两个起算点中较早者，更严格） |
| 11 | 正确（P:69） | 得当 |
| **遗漏** | ① S1–S9 白名单与台账登记矛盾（R2A-02）；② 终端例外与 D:234–242 冲突（R2A-01，草案自己在 R2:371 请求 Architecture 确认，本 lane 的答复是：冲突）；③ D-5 与 D:337–338 的关系（R2A-03）；④ Ledger archive 与 D:127–129（R2A-09） | 建议并入 §11 |

---

## 7. phase doc 批准前须满足的条件

1. **R2A-01**：删除终端承载分支例外；V-L01-22 与 X6 只针对非终端规则。
2. **R2A-02**：S1–S9 白名单、R2 AUTH `scope` 与 D-2 (b) 纳入 Assignment，并限定可改动的位置。
3. **R2A-03**：D-5 补齐窄谓词，与 merge 授权绑定，补 V 行；本 Assignment 选择 (i) dogfood，或 (ii) 明示例外。
4. **R2A-05、R2A-06**：写明 D-1 (A) 的删除次序与 24h 界限，以及 D-2 (b) 逐次 merge 的可核验条件。
5. **R2A-07、R2A-08、R2A-09**：采纳建议，或在 §11 中写明理由。
6. 修订后的字节交本 lane 做 R-a round 2（窄范围冻结复审）；S0b PR head 的字节须与复审过的字节一致（R2A-14）。
7. 批准 Decision 逐项写明 D-1..D-10 的选择、R2 AUTH 的 `expires_at`、S0b 的 merge 与分支处理，以及 Human 的逐字确认（须引用本文件完整 64 位 digest）。

**独立于 phase doc、立即需要处理：** R2A-04，即 S0a 在 **2026-10-01 11:15 Asia/Shanghai** 前的授权与合并。

---

## 8. 明确非声明

- 本审阅**不是** Accept：不批准本 phase doc，不接受、修改或取代任何 Decision，不认定 R2 Entry 成立。
- **不签发、不消费、不修改**任何 AUTH；不授权 S0a、S0b 或 S1–S9 的任何内容、merge 或分支删除；不授权 tag、Release、`VERSION`，也不授权修改 adopter。
- 没有修改 `/workspace/kw001` 下的任何文件；没有 clone；没有在 GitHub 上做任何写入；没有 commit 或 push。仓库访问全部是只读 GET。
- 对实现可行性的判断（守卫探针、lease、parity）只是设计层审阅，**不是**测试结果，也不是 Gate 证据。
- 草案中写成 Executor 陈述的内容（R1 各轮实测、box 上的 Python 版本等）都没有作为依据；validator 行为已按源码独立核对。
- 我对 Quality 的 V 行可测性不作结论，那属于 Quality lane。
- 本审阅的独立性资格由 Human 判定。

## 9. 收尾状态

- **已授权**（现有记录，本审阅未授予任何授权）：
  - `AUTH-KOS-WORKSPACE-001-PLAN-2`（`plan_only`，只覆盖 R2 phase doc 起草，2026-10-31 23:59:59 Asia/Shanghai 到期），因此本草案的起草与修订已获授权；
  - Assignment 处于 `acknowledged` / `plan_only`。
- **待授权**（需 Human 决定）：
  1. **S0a**：内容、squash-merge 与 head 分支处理，**期限 2026-10-01 11:15 Asia/Shanghai**（R2A-04）；
  2. 按本审阅修订后的 phase doc 交 R-a round 2；
  3. `PD-KOS-WORKSPACE-001-PHASE-R2`：D-1..D-10 的选择、R2 AUTH 的 `expires_at`、S0b 的 merge 与分支处理，以及 D-5 用 (i) 还是 (ii)；
  4. `AUTH-KOS-WORKSPACE-001-R2` 的签发，以及 AUTH-PLAN-2 按 D-3 标 `consumed`；
  5. 本审阅与各份核对记录是否满足 required-independent；
  6. 版本、tag、Release 各需独立授权。
- **Blocker：本审阅没有 Blocker 级 finding。** phase doc 批准前须满足 §7 的条件。另有一个外部时间风险：S0a 若在 2026-10-01 11:15 Asia/Shanghai 前未进入 `main`，台账将违反 D:121–123，这一点应作为 R2 Entry（E5）的 Blocker 重新评估。
