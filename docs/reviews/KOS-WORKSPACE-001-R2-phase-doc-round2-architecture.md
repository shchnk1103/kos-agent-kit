# KOS-WORKSPACE-001 阶段 R2 phase doc Rev 2：Architecture 窄范围复审（R-a round 2，只读）

- **审阅者与独立性披露：** 审阅者为 `KOS Architecture Reviewer`（agent id `fcb4dac4-3537-48b6-9d1b-1659f0fe9f9e`），是独立于执行线（iOS开发大师 / Grok Bot Executor）的单独 agent，未参与 KOS-WORKSPACE-001 的设计与实现，也没有参与本草案的起草或修订，结论未采纳执行者自评（包括 §12 的处置结论和草案中“两条 lane 均同意”一类表述）。需如实披露的共享面：各 agent 运行在同一台共享主机上，`gh` 登录的也是同一 GitHub 账号 `shchnk1103`（见 ARCH-18）；审阅全程只读。**是否据此认定本复审满足 required-independent，由 Human 最终判定。**
- **被审文件（Rev 2）：** `/workspace/kw001/drafts/kos-workspace-001-phase-R2.md`，只读复制为 `r2doc/kos-workspace-001-phase-R2.rev2.md`。
  - 80276 bytes，**607 行**，LF，合法 UTF-8；
  - **sha256 `b32c23b09e0702ecab05a8133b33e8aeb4c29b9ee81741230bf4c1363a1e8581`**，与给定值一致；
  - **`git hash-object` 为 `872933d6d1a49e072a1f8de1e8904c664032ff77`**，与给定值一致。
- **Rev 1 保留件：** `/workspace/kw001/drafts/kos-workspace-001-phase-R2.rev1.md`，sha256 `8dfb66c3134acd19939379e5c8e63f60edd160f8b5532cb95f8552696023ac05`，与我 round 1 的副本 `r2doc/kos-workspace-001-phase-R2.md` `cmp` 逐字节一致。
- **基线：** kos-agent-kit `main` = `d68d1d6da54c25878b719431c0b487104769337a`，本地副本在 `src-r1c/`。2026-09-30 13:31 Asia/Shanghai 核对时 **main 未前移**。
- **审阅时间：** 2026-09-30 13:31–14:05 Asia/Shanghai。
- **范围与方法：**
  - 生成 `r2doc/rev1-rev2.diff`（`diff -u`，799 行）。Rev 2 几乎逐节改写，所以我通读了全部 607 行，结论只针对改动部分及其影响面。
  - 对照 `src-r1c` 中的设计 Rev 3（D）、plan Rev 3（P）、Assignment（AS）、AUTH-PLAN-2（AU2）与 `scripts/kos_validate.py`（V）。
  - 读取（未修改）box 上的 `/workspace/kw001/human-seen/2026-09-30-1320-record-writeback-proposal-rev2.md`（954 bytes，sha256 `48933891bec453d34e48297f4a9e37a5ce5ad21d9d89fc2701fd647ac6ed934b`，与 R2:39 一致）。
  - 在 `/tmp` 的 scratch-root 中复现了 §6.2 第 4 行中“binding sha256 为占位符”一项：得到 `KOS2290`，信息为“binding sha256 必须为 64 位十六进制”，与 R2:357 一致。
  - 未 clone，未写任何远端，未 commit 或 push。
- 行号记法：Rev 2 行号记作 `R2:<n>`；仓库文件按 `src-r1c` 的实际行号。

---

## 1. 结论：**Pass with conditions**。Rev 2 **暂不宜直接绑定**，建议修成 Rev 3 后再交 Human 批准

Rev 2 实质性地处理了 round 1 的 4 个 Major：
- 终端例外已删除（R2:72–73、R2:235–236、R2:504）；
- 白名单已纳入 Assignment 并限定位置（R2:109–115）；
- `delete_task_remote_branch` 已具备较完整的谓词、固定下限、receipt、到期与 V 行（R2:195–222）；
- S0a 的授权已与本文件解耦（R2:125）。

但 Rev 2 自己引入了 **1 个 Major（R2A-15）**：按原文，从 S4 起分支删除检查对本 Assignment 必然返回 `UNKNOWN`，dogfood 路径走不通。另有 **5 个 Minor**（R2A-16..R2A-19、R2A-21），分别涉及 AUTH scope 与白名单不一致、24h 起算点放宽、trigger 语义放宽和 RES-8 例外的措辞。

这些都只需修改文本，不需要改设计，也没有发现需要设计 Rev 4 或取代 APPROACH-2 的内容，前提是 R2A-18 按建议修正。R2A-15、R2A-16 与 R2A-19 会改变授权机制的措辞，属于 substantive 修改；按 HD2-5，Rev 3 仍需本 lane 做一次**更窄的 diff 复核**（round 3，只看这些条目），之后即可绑定。

**Blocker：无。**

---

## 2. R2A-01..14 处置核对（针对 §12，R2:568–583）

| Finding | §12 声称 | 本 lane 判定 | 证据与说明 |
|---|---|---|---|
| R2A-01 | resolved | **resolved** | `--carrier` 已不存在（`rg` 无匹配）；R2:72–73 Non-scope；R2:235–236 T4；R2:504 D-1；R2:405 X6 排除 S10 |
| R2A-02 | resolved | **partially** | W 已写入（R2:109–115），V-F01-7（R2:335），§7.4 第 5 项（R2:433）。但 **§12 称“R2 AUTH scope（§8.1）与 D-2 同步”与文本不完全相符**：R2:471 的 scope 没有写入 `updated_at`、S1 的 lifecycle `ready → active`（R2:127、R2:112），也没有覆盖 record-only 写回 PR（R2:232、R2:506），见 R2A-16 |
| R2A-03 | deviation-for-Human | **partially** | ①② 的谓词、固定下限、receipt、到期、merge 绑定、evaluator 与 V-L01-25 已写入（R2:199–221、R2:324）。但 **§12 称“①② 已补”有两处不成立**：`--branch-delete-check` 拒收 `"1.0-proposed"`，本 Assignment 从 S4 起无法使用（R2A-15）；没有任何 V 行检查分支删除 AUTH 是否含固定下限（R2A-17）。③ 选择 D-5 (i)（R2:509、R2:490–498），方向同意；RES-8 例外的措辞见 R2A-21 |
| R2A-04 | resolved | **resolved（文本层）**，Human 确认待定 | R2:125：授权来源为 Human 对写回方案 Rev 2（`48933891…934b`）的逐字确认，不来自 S0b；R2:530。方案 Rev 2 共 8 行，第 1–6 项与 R2:125 列出的内容一致；§6 追加 3 移入 S0b 的理由（R2:573）成立。**截至本复审，我看不到 Human 对方案 Rev 2 的确认**，期限仍是 2026-10-01 11:15 Asia/Shanghai |
| R2A-05 | resolved | **partially** | T0–T2 已写明（R2:226–232）。T3 的起算点放宽了 D:121–123，破限后的处理也没有写明，见 R2A-18 |
| R2A-06 | resolved | **resolved** | R2:116–119（逐次 merge 条件与记录；revert 另需授权）；R2:452、R2:506（条款逐条、可撤回）；R2:358（第 5 行每次 merge 前执行） |
| R2A-07 | resolved | **resolved** | R2:177（未被 worktree 检出、非当前 HEAD；`branch_checked_out`）；V-L01-15（R2:314）；§11 第 8 条（R2:547–548）写明是解释。本 lane 确认该解释成立：`update-ref -d <expected-sha>` 不是 force 类参数，而 D:393 的 ancestor 或归档 tag 条件已恢复（R2:177、D-11） |
| R2A-08 | resolved | **resolved** | D-10（R2:514）；V-L01-24（R2:323）：恰含 18 个通过，另加 `tag` 通过；§5 第 24c 项（R2:280） |
| R2A-09 | deferred | **可接受的 deferred** | R2:97–101 写明延后条件（envelope 为 canonical、`archive` 指针加 evidence、复算 digest、禁止反归档）；R2:71 |
| R2A-10 | resolved | **resolved**（附 Note） | R2:508 的理由已改写；V-REG-2（R2:345）要求“无交叉误用”，但 `phase_execution` 按设计既是 action 又是 exclusion token，见 R2A-22 |
| R2A-11 | resolved | **resolved** | R2:461（加入 `plan_digest_changed`、`design_digest_changed`、`plan_revision_substantive`）；R2:466–469（同时绑定 plan 与设计的 sha256，与 §0 一致） |
| R2A-12 | resolved | **resolved** | ① R2:26–27、R2:37–42：以 SHA-256 识别，不再引用 box 路径；② R2:284、R2:287–289；③ R2:127 |
| R2A-13 | resolved | **resolved** | R2:123 表头增加 Entry、授权来源、merge / 分支处理三列 |
| R2A-14 | resolved | **resolved** | R2:385–386（E1）；R2:415–417 |

§12 计数（R2:599–600：resolved 26 / deviation 1 / deferred 1）是 Executor 的自评，本 lane 不采纳，以上表为准。**不符合文本的处置声明**有三处：R2A-02 的“scope 同步”、R2A-03 的“①② 已补”、R2A-05 的“resolved”。

---

## 3. 新 findings（R2A-15 起）

| ID | 严重度 | 位置 | 依据 | 建议 |
|---|---|---|---|---|
| **R2A-15** | **Major** | R2:164–165；R2:129（“自 S4 起删除前用 `--branch-delete-check`”）；R2:214（谓词 6）；R2:519–520（开放问题 (2)：不迁移） | R2:164–165 规定 `--branch-delete-check` 永不接受 `"1.0-proposed"`，而本 Assignment 的 `kos.resource-ledger`、`kos.planning` 等都是 `"1.0-proposed"`（AS:27、AS:148、AS:154），草案又建议不迁移。因此从 S4 起，每次按 T1 删除前一个承载分支时，谓词 6 都会得到 `UNKNOWN`（退出 2），T1 无法完成。结果是安全的（fail-closed），但文本自相矛盾，D-5 (i) 的 dogfood 也就无法实现 | 二选一并写明：（a）本 Assignment 的 R2 删除以 §7.4 人工核对清单为**权威依据**，贯穿全部 PR；`--branch-delete-check --accept-proposed` 只作辅助证据，输出 `non_authoritative: true`，R2:129 与 R2:221 相应改写；（b）在 S7 之后由 Decision 把本 Assignment 的相关 extension 迁到 `"1.0"`，并撤回开放问题 (2) 的建议。本 lane 倾向（a），它不改记录，也不依赖尚未发布的版本 |
| R2A-16 | Minor | R2:471（R2 AUTH `scope`）对照 R2:110–113（W）、R2:127、R2:232、R2:506 | W 允许改动 envelope `updated_at` 与 S1 的 lifecycle `ready → active`，但 R2 AUTH 的 `scope` 文本只写了“ledger extension, derived ledger table, Current Status mirror and append-only History only”，也只覆盖 S1–S9。record-only 写回 PR 不属于 S1–S9，其**内容**的授权来源没有写明（D-2 只覆盖其 merge）。按 A-01，scope 必须精确覆盖当前动作，否则为 `UNKNOWN`（`ops/kos-2.1-operational-maturity.md:72–76`） | scope 文本逐项镜像 W：`updated_at`；S1 的 lifecycle 字段；record-only 写回 PR 的内容，或者在批准 Decision 中另立“record-only 写回内容”条款 |
| R2A-17 | Minor | R2:195–222；R2:490–498；R2:107 | （a）没有 V 行或 evaluator 检查**分支删除 AUTH** 是否含 §4.2 的固定下限：V-L01-24 只针对 cleanup AUTH，V-L01-25 只针对谓词，目前只有 §7.4 第 3 项人工核对。（b）谓词 3 只看分支的 `protected` 标志，仓库 rulesets 不一定反映在该标志上。（c）谓词 5 复核与 `git push --delete` 之间仍有竞态，没有写明。（d）§8.2 的 merge 授权只列“PD-PHASE-R2 的 merge 条款”，而 S0b 的 merge 另有条款，S10 由 Human 单独确认（R2:136），S10 分支将来无法满足谓词 4。（e）record-only 写回 PR 的分支命名没有规定，可能落在 `kos-workspace-001/r2-` 前缀之外（R2:495） | （a）新增 V 行：分支删除 AUTH 缺少任一下限 token 时退出 2；（b）另外只读 GET `rules/branches/<b>`，结果须为空；（c）写明残余竞态，以删除后 404 与 receipt 兜底；（d）§8.2 的 merge 授权列表加入 S0b 条款，并写明 S10 分支按 D-1 (C) 处理或另行列入；（e）规定 record-only 分支名，例如 `kos-workspace-001/r2-rec-<n>` |
| R2A-18 | Minor | R2:234（T3 “在观察后 24 小时内以 record-only PR 写回（D:121–123）”）；R2:231–232（T2） | D:121–123 的起算点是**台账外删除**发生的时刻（“台账外删除……后 24 小时内”）。T3 改成“观察后”，当删除时刻可以得知（平台事件）且早于观察时刻时，就是对设计的放宽。按 D:542，放宽授权边界表述属于 substantive，需要设计 revision。另外，T2 / T3 的期限被违反之后怎么办（record-only PR 本身也逾期时）没有写明；只有 S0a 在 E5（R2:394）中写了“交 Human 处置” | T3 改为：删除时刻可观察（平台事件）时，以删除时刻起算；不可观察时以观察时刻起算，并在报告中写明“删除时刻未知”。T2 / T3 破限时，在 History 记为 24h 规则违反，停止后续 merge，交 Human 处置。这样修正后，§4.3 不构成设计偏离 |
| R2A-19 | Minor | R2:374（`independent_review_findings` 对已签发 AUTH 的效果）；R2:461 | R2 AUTH 把 `independent_review_findings` 列为 revalidation trigger，而 R2:374 规定它命中时只暂停“被指向的子步骤”，其他子步骤继续。表中其他 trigger（R2:371–373）的效果都是 `UNKNOWN`。这是对 fail-closed 的放宽，设计中没有相应定义（第 15 项只把词汇表交给 R2）。它属于授权边界的语义，不能由 Executor 自行定案 | 二选一：（a）由 Human 在批准 Decision 中逐字采纳这一语义；（b）收紧为：finding 指向本 phase doc、R2 AUTH 或共享库（S2）时，R2 AUTH 对后续全部 merge 为 `UNKNOWN`，直至 M-03 处置；只指向单个子步骤时才只暂停该步。“指向何处”由提出 finding 的 lane 认定 |
| R2A-20 | Note | R2:516；R2:547；R2:271；R2:504、R2:507 | 行号引用有误：D-12 引的 “D:397” 应为 D:396（No-open-files guard）；§11 第 8 条引的 “D:399” 应为 D:398（Force）。R2:271 写“R2A 报告 §5：完整”，而本 lane round 1 §5 的原话是“基本满足”，缺口列在 R2A-12（现已补齐）。“两条 lane 均同意”“两条 lane 同意”引述了 Quality 的立场，本 lane 无法核实，不采纳 | 修正行号；R2:271 改为“Architecture R-a §5：基本满足，R2A-12 缺口已在 Rev 2 补齐”；引述对方 lane 的立场时附上其报告 sha256 与行号 |
| R2A-21 | Minor | R2:509（D-5 的 RES-8 例外）；R2:441；R2:125；方案 Rev 2 第 7 行 | 见 §4.4。例外的**范围**已有界（单行 RES-8；谓词人工核对），但缺少：具体的 ref 与仓库名（R2:107 说 S0a 分支名“以其 History 为准”）；失效条件或期限；“不构成先例”的声明。授权来源写了两处（方案 Rev 2 第 6 项，以及“批准确认中明示”），没有说明哪一处是主来源 | 写明：主来源为 Human 对方案 Rev 2 第 6 项的确认，批准 Decision 把它记录为对 D:337–338 的**一次性 Human 例外**；点名仓库 `github.com/shchnk1103/kos-agent-kit` 与 RES-8 的确切 ref；只在 S0b 全部 check 绿之后、S0b 合并之前执行，删除到合并不超过 24 小时（T2）；S0b 未获批准时 RES-8 保持 `live`，例外随方案被取代而失效；明示不构成先例，此后一切远端删除都须经 §4.2 的 AUTH |
| R2A-22 | Note | R2:345（V-REG-2）；R2:508 | `phase_execution` 按设计既是 action（R2 AUTH）又是 exclusion token（AU2:21），这是有意为之。V-REG-2 的“无交叉误用”如果按字面实现，会把它判为违规 | V-REG-2 写明允许的双重身份对（例如 `phase_execution`、`plan_only`），并规定“只在对应阶段的 AUTH 中作为 action” |

---

## 4. 专项评估

### 4.1 §4.2 `delete_task_remote_branch`（R2:195–222；§8.2 R2:490–498）

| 要求 | 判定 | 证据 |
|---|---|---|
| 与点名的 merge 授权绑定 | 满足（附 R2A-17 (d)） | R2:203–204；谓词 4 `merge_authorization_ref` 须属于 AUTH 所列授权并解析为 accepted（R2:210–212） |
| host / 仓库 / ref 逐字界限 | 满足 | 谓词 2：`git remote get-url` 解析结果等于 AUTH 所列仓库，ref 名与 locator 逐字相等（R2:208）；§8.2 点名 `github.com/shchnk1103/kos-agent-kit` 与前缀（R2:494–495） |
| 排除默认分支与受保护分支 | 基本满足 | 谓词 3（R2:209）；rulesets 缺口见 R2A-17 (b) |
| 删除前一刻复核远端 head | 满足（附 R2A-17 (c)） | 谓词 5，`git ls-remote`（R2:213） |
| 未被 worktree 检出（R2A-07） | 适用于本地分支，已满足（R2:177） | 远端删除不涉及 worktree；本地跟踪分支仍受 §4.1 约束 |
| receipt | 满足 | R2:215–216；V-L01-25 正例要求 receipt 符合 schema（R2:324） |
| 到期 | 满足 | R2:200；§8.2 “先到期则剩余行按 D-1 (C)”（R2:497–498） |
| 固定下限 exclusion | 已定义，但**没有自动检查** | R2:217–218；见 R2A-17 (a) |
| evaluator 与 V 行 | 满足 | 共享库（S2）加 `--branch-delete-check`（S3），V-L01-25（R2:219–221、R2:324） |
| 未知即 fail-closed | 满足，但**对本 Assignment 过度** | 谓词 6 加 R2:164–165；见 R2A-15 |
| 与 D:337–338、C-R2-2、ARCH-21 一致 | 一致 | 另设 action 加独立 AUTH（R2:197）；merge 时永不使用 `--delete-branch`（R2:222）；与 merge 授权绑定，满足 C-R2-2 的本意 |
| 与 A-01 / R-05 一致 | 一致 | 经 extension 引用，执行时做 A-01 全链解析（R2:201、R2:214）；R-05 要求执行时解析有效的人类 Decision，谓词 4 与 6 满足 |
| 与 validator 约束一致（KOS2436 / KOS2437 等） | 一致 | `supersedes_ref: null`（R2:496），不触发 KOS2436；不进入顶层 `authorization_refs`（R2:201），不触发 KOS2437；`kind: sha256` 且 identity 为非空字符串，符合 V:1390–1402 的 binding 规则 |

**小结：** 形态已经够窄，符合设计。剩余问题是 R2A-15（本 Assignment 无法使用）与 R2A-17（下限检查与若干边界）。

### 4.2 §4.3 T0–T4 次序与 24h 上界

- **次序是连贯的：** N 合并时保留分支，行如实为 `live` → N+1 全部 check 绿 → 谓词 → 删除 → 推送写回提交 → 再次绿 → 合并（R2:229–230）。第一步也遵循同一次序（S0b 删除 RES-8，见 R2:125–126）。
- **有没有超出上界的失真窗口：** `main` 上的失真只存在于“删除 → N+1 合并”这一段，T2 把它限定在 24 小时以内（R2:231–232）。“N 合并 → 删除”期间分支确实存在，行为 `live` 是如实的。**我没有发现超出上界的窗口**，前提是 T2 被遵守。T2 被违反时如何处理没有写明（R2A-18）。
- **与 D:121–123 的关系：** 按 §4.2 在授权下删除，走的是 L-01 的 (a) 路径（writer 记录的授权释放），严格来说不受 (b) 的 24h 约束。T2 仍按 24h 设界，比设计更严，这是好的。T3 处理台账外删除，是 (b) 路径，其起算点放宽了设计（R2A-18）。
- **是否闭合 R2A-05：** 次序与上界已闭合；破限处理与 T3 的起算点未闭合，所以判为 **partially**。

### 4.3 D-1b 对 D:220 的读法（R2:505）

D:220 规定的是**执行** reconcile 的时点（“每次 handoff、`phase_exit`、任务相关 PR 合并后 24 小时内……”）。报告的落点由 D:225 规定（“报告以 append-only 条目进入 Assignment History（或作为 `evidence` 记录提交）”），**没有期限**。漂移行按 D:226 更新，而写回期限来自 D:121–123。

因此，D-1b (i) 的读法是**忠实的，没有拉伸 D:220**：24 小时内执行，报告随下一个记录 PR 落库，只有发现漂移才触发写回期限。它也**没有重新引入 R2A-01 的问题**，因为它不涉及任何行进入 `closed` 时的状态，closeout hard gate（D:234–242）不受影响。唯一的偏差在 T3 写回期限的起算点（R2A-18）；修正后，D-1b 属于 editorial 层面的解释，不需要设计 revision。

### 4.4 RES-8 一次性例外（R2:509；方案 Rev 2 第 7 行）

| 维度 | 判定 |
|---|---|
| 单行 | 是：只有 RES-8（R2:441、R2:509） |
| 点名 ref | **否**：分支名“以其 History 为准”（R2:107），R2A-21 |
| 期限 / 失效 | **否**：只有删除后受 T2 约束，没有写明例外本身何时失效，R2A-21 |
| 谁授权 | Human。但写了两处来源，没有指明主来源，R2A-21 |
| 记为 Human 例外 | 是：“须由 Human 在批准确认中明示”，R2:509 |
| 不构成先例 | **没有写明**，R2A-21 |
| 与 closeout hard gate 一致 | 一致：RES-8 在 S0b 中写回为 `released` 并附 receipt，属于终态（D:236） |

**结论：** 范围可以接受，措辞需要按 R2A-21 补全。因为方案 Rev 2 第 7 行已明示“由下一个记录 PR（S0b）删除并写回 released”，Human 对方案 Rev 2 的确认可以作为主来源。

### 4.5 §11 新增字段与约定的 editorial / substantive 分类（R2:556–561；依据 D:536–542）

判定原则：D:536–542 的 substantive 标准针对被绑定正文本身的修订，即改变 scope、阶段 goal/deliverables/entry/exit、验证、环境、资源或授权边界，以及放宽任何授权边界表述。phase doc 没有修改设计的字节。因此要问的是：新约定**是否超出设计交给 R2 的范围，或者与设计相抵触**。
- 在授权范围内、只做细化或收窄的，属于 phase doc 层面，经批准 Decision 采纳即可；
- 与设计相抵触或放宽设计的，需要设计 Rev 4 并取代 APPROACH-2。

| 字段 / 约定 | 设计中的委托依据 | 分类 | 后果 |
|---|---|---|---|
| 行字段 `pr_ref{number, head_sha, merge_commit, merge_authorization_ref}` | 台账行 schema 交由 R2（第 14 项）；支撑 D:337–338 | phase doc 层面，**收窄**（要求更多证据） | 批准即可 |
| `created_at_source` | 第 18b 项 | phase doc 层面 | 批准即可 |
| `release_evidence.executor_statement` | 第 18c 项 | phase doc 层面 | 批准即可 |
| `recorded_state: null`、`drift: unregistered`、`registered_late` | reconcile 报告字段（D:223–224）；第 12、18a、18e 项 | phase doc 层面；`registered_late` 是新增的阻止条件，属收窄 | 批准即可 |
| `kos.planning.authorization_history` / `phase_docs` | 命名空间 schema 交由 R2（第 3 项）；我 round 2 核对 §3 第 2 点 (c) | phase doc 层面，可选字段 | 批准即可 |
| Profile `extensions["kos.planning"].docs_only_paths` | D:548 “adopter 声明为普通文档的路径”，声明位置交由 R2（第 24d 项） | phase doc 层面，只规定位置；D:548–550 的 authority-bearing 排除仍然适用 | 批准即可；S7 须逐字保留 D:549–550 的排除清单 |
| `KOS3xxx` 码段与新 token | 登记表（第 8 项） | phase doc 层面 | 批准即可 |
| `delete_task_remote_branch` 的谓词与固定下限 | D:337–338 点名“须另设 action”；第 17 项 | **对 Kit 合同而言属 substantive（新增授权类别，含有界未来类别的预授权）**，但在设计的明示委托之内 | **不需要设计 Rev 4**；必须由 Human 在批准 Decision 中逐字采纳（D-5），并经 R-b 核对 S7 合同文本与 §4.2 一致 |
| `--timeliness` / `--registration` / `--branch-delete-check` / `--assignment-diff` 模式 | P:63 “opt-in 检查脚本” | editorial / 实现层面 | 无 |
| fstype allowlist 初值 | 第 2 项（挂载 allowlist）；D:394 | phase doc 层面，收窄（Profile 只能删减） | 批准即可 |
| `visibility: global \| partial` | D:396 “无权限时 fail-closed” | phase doc 层面，收窄 | 批准即可 |
| trigger 对已签发 AUTH 的效果（R2:374） | 第 15 项只委托了词汇表 | **授权语义，而且是放宽**（部分子步骤继续） | 不需要设计 Rev 4（设计中没有相抵触的文本），但**必须由 Human 明示采纳或收紧**（R2A-19） |
| T3 “观察后 24h” | 与 D:121–123 相抵触 | **放宽设计**，按 D:542 属 substantive | 按 R2A-18 修正即可消除；不修正则需要设计 Rev 4 |

**总评：** 按建议修正 R2A-18 后，§11 所列新约定都不需要设计 Rev 4，也不需要取代 APPROACH-2。其中 `delete_task_remote_branch` 与 trigger 效果两项涉及授权边界，必须写进批准 Decision，由 Human 逐字采纳，不能只靠 phase doc 被批准而默认生效。

### 4.6 其他受影响部分的抽查

- §6.2 第 4 行（R2:357）：五个负向对照中，“binding sha256 为占位符 → `KOS2290`”一项我已在 scratch-root 实测，成立；其余四项与 round 1 以来的实测一致（KOS2437、KOS2436、KOS2293）。
- S0b 的 Entry（R2:126）要求“R-a round 2 结论 ≥ Pass with conditions，且针对本文件同一字节”。按本复审的结论，Rev 3 的字节还需要 round 3 的窄范围复核，E1 与 E4 应当指向最终被复核的那一版字节。
- R2 AUTH 的 exclusions（R2:472）仍然包含 `remote_branch_delete` 与 `merge`，而 R2:487 写明它们分别由 D-5 的 AUTH 和 D-2 的条款授权。这符合 D:529–530 的多 AUTH 并存约定。

---

## 5. 交 Human 批准前的条件（Rev 3）

1. **R2A-15**：写明本 Assignment 的删除以哪种依据为准，本 lane 倾向“§7.4 人工核对为权威依据，`--accept-proposed` 输出只作辅助证据”；R2:129、R2:164–165、R2:221 同步修改。
2. **R2A-16**：R2 AUTH `scope` 逐项镜像 W，并写明 record-only 写回 PR 内容的授权来源。
3. **R2A-18**：T3 的起算点改为删除时刻（可观察时）；写明 T2 / T3 破限后的处理。
4. **R2A-19**：由 Human 采纳或收紧 `independent_review_findings` 的效果。
5. **R2A-21**：补全 RES-8 例外的措辞。
6. **R2A-17**：建议在 Rev 3 中一并处理。R2A-20 与 R2A-22 为 Note。
7. Rev 3 交本 lane 做 round 3 的窄范围 diff 复核，只看以上条目；S0b PR head 的字节须等于 round 3 复核过的字节。

---

## 6. 明确非声明

- 本复审**不是** Accept：不批准 Rev 2 或将来的 Rev 3，不接受、修改或取代任何 Decision，不认定 R2 Entry 成立，也不认定 §12 的任何处置已经 M-03 定案（按 R2:566，定案属于 S0b 的处置记录）。
- **不签发、不消费、不修改**任何 AUTH；不授权 S0a、S0b、S1–S10 的任何内容、merge 或分支删除，也不授权 RES-8 例外；不授权 tag、Release、`VERSION` 或修改 adopter。
- 没有修改 `/workspace/kw001` 下的任何文件，只读取了草案、Rev 1 保留件与 human-seen 方案 Rev 2；没有 clone；没有在 GitHub 上做任何写入；没有 commit 或 push。仓库访问全部是只读 GET。scratch-root 实测只在 `/tmp` 中进行。
- 不认定 Human 已确认写回方案 Rev 2：我没有看到任何确认的记录。
- 草案中引述的 Quality 立场与“两条 lane 均同意”等表述，本 lane 没有采纳；Quality R-a 报告（sha256 `b561ea38…53b4`）不属于本 lane，未作评价。
- 对工具可行性的判断只是设计层审阅，不是测试结果，也不是 Gate 证据。
- 本复审的独立性资格由 Human 判定。

## 7. 收尾状态

- **已授权**（现有记录，本复审未授予任何授权）：
  - `AUTH-KOS-WORKSPACE-001-PLAN-2`（`plan_only`，只覆盖 R2 phase doc 起草，2026-10-31 23:59:59 Asia/Shanghai 到期），因此 Rev 3 的起草已获授权；
  - Assignment 处于 `acknowledged` / `plan_only`。
- **待授权**（需 Human 决定）：
  1. **写回方案 Rev 2**（sha256 `48933891bec453d34e48297f4a9e37a5ce5ad21d9d89fc2701fd647ac6ed934b`）的逐字确认，以及据此执行 S0a；**期限 2026-10-01 11:15 Asia/Shanghai**；
  2. Rev 3 按 §5 修订后，交 R-a round 3 的窄范围复核；
  3. `PD-KOS-WORKSPACE-001-PHASE-R2`：D-1..D-12 的选择；逐字采纳 `delete_task_remote_branch`（D-5 (i)）与 trigger 效果（R2A-19）；RES-8 一次性例外；两份 AUTH 的 `expires_at`；D-2 条款；S0b 的 merge 与分支处理；
  4. 签发 `AUTH-KOS-WORKSPACE-001-R2` 与 `AUTH-KOS-WORKSPACE-001-R2-BRANCH-DELETE`，AUTH-PLAN-2 按 D-3 标 `consumed`；
  5. 各份审阅是否满足 required-independent；
  6. 版本、tag、Release 各需独立授权。
- **Blocker：本复审没有 Blocker 级 finding。** 批准前须满足 §5 的条件。外部时间风险仍然存在：S0a 若在 2026-10-01 11:15 Asia/Shanghai 前未进入 `main`，E5 不成立（R2:393–394）。
