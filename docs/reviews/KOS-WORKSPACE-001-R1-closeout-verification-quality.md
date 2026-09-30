# KOS-WORKSPACE-001 R1 Quality：R1 收尾核对（link / diff / hash）

- reviewer_ref：Grok Bot agent 'KOS Quality Reviewer'
- 性质：按 CO-9 做 R1 收尾 PR 的 Quality lane 核对。只核对 link、diff、hash 与事实，不重审内容。
- 基线 → 冻结输入：`3d8b1b896e6ace152340b395ea8621c542dc140c` → `d68d1d6da54c25878b719431c0b487104769337a`（PR #16 squash，merged 2026-09-30 11:15:45 Asia/Shanghai，唯一父提交 `3d8b1b8`）。核对时 `origin/main` 恰为 `d68d1d6`。PR #16 只有一个提交：head `f06f0606d730aebf34a8b6cd41922b5018285187`（11:13:54）。head 与 squash 的 tree 相同，均为 `728ee9372f690a886ff5d1c7245701c3c2b08432`。
- 日期：2026-09-30，约 11:18–11:30 Asia/Shanghai
- 取数方式：box 上已登录的 `gh`（账号 `shchnk1103`），全部为只读操作：`git fetch`（含 `refs/pull/*/head`）到 `/workspace/kos-ws-001-review/repo`；`gh api` GET（branches、git matching-refs、pulls、pull commits、issue events、issue comments、reviews、check-runs、actions runs、jobs、job logs、repo events、releases）。
- 证据等级：
  - Quality 独立复现：全部 sha256、blob 与字节数；tree 比对；`cmp` 与前缀比对；`git diff --check`；受保护路径的 `git diff --quiet`；链接扫描；`tests/run.sh`；scratch-root validator 与两个负向对照；GitHub 分支、事件与 CI 状态。
  - 只读核对：closeout Decision、HD2 追加节、处置记录“§6 追加 2”、review 索引追加节、两份 AUTH、APPROACH-2 / PLAN-REV3 的 diff、Assignment diff、收尾验证记录。
- 没能核验：
  - RES-7 的 `created_at 2026-09-30T11:04:31+08:00`：repo events API 没有返回该分支的 CreateEvent。
  - RES-6 与 RES-7 的 DeleteEvent：本次查询时 repo events API 尚未返回。删除时刻改由 issue events `head_ref_deleted` 核实（见 §3.3）。
  - 11:09 reconcile 中 RES-6 与 RES-7 的 `observed` ref 值：两条分支现已删除，无法回溯。
  - 两份 human-seen 文件与会话中实际呈现给 Human 的字节是否一致：平台无法证明。现在的依据是 Human 11:00 的逐字确认，它引用了这两个 digest（见 §2.1）。
  - 收尾验证记录自述的运行时间窗（§6）。
- 独立性：没有读取 Architecture lane 的报告正文或其工作文件（含 `R1-closeout-verification-architecture.md`），只对其 round 2 核对记录的接收源文件计算了 sha256。

## 结论摘要

| 项 | 结论 | 要点 |
|---|---|---|
| R1 收尾（CO-1..CO-8） | **satisfied**（合并后写回待完成，未逾期；见 CO-Q-01） | 所有引用的 hash 均已重算并一致；diff 只涉及记录文件；PR #16 在 head 两个 check 均绿后才合并；RES-6 与 RES-7 已按 CO-7 删除，均返回 404。 |
| R1 Exit (1)–(5) | **全部成立** | 逐项见 §1。 |
| R2V-Q-01..05 | resolved 01、02、03、05；partially 04 | 04 的记录更正已完成，“先建后登记”的语义判定按处置记录 carried → R2 第 18 项。 |
| 新发现 | CO-Q-01..CO-Q-05：Low 1、Info 4 | 无 Medium 及以上。 |
| R2 phase doc 起草 | **不阻挡** | `AUTH-KOS-WORKSPACE-001-PLAN-2` 为 `active` / `unconsumed`，有效期至 2026-10-31 23:59:59 +08:00；其绑定的 plan Rev 3 与设计 Rev 3 字节经重算一致。 |

**Blocker：无。**

行号基于 `d68d1d6`。缩写如下：
- AS = `docs/assignments/KOS-WORKSPACE-001.md`
- CD = `docs/product-decisions/KOS-WORKSPACE-001-R1-closeout-decision.md`
- HD2 = `docs/product-decisions/KOS-WORKSPACE-001-R1-human-decisions-round2.md`
- DISP = `docs/reviews/KOS-WORKSPACE-001-R1-disposition.md`
- IDX = `docs/reviews/KOS-WORKSPACE-001-R1-review-index.md`
- EV3 = `docs/evidence/KOS-WORKSPACE-001-R1-closeout-verification.md`
- AUTH2 = `docs/authorizations/KOS-WORKSPACE-001-plan-only-2.md`
- P = `docs/design/kos-workspace-001-plan.md`（plan Rev 3）
- D = `docs/design/kos-workspace-001-resource-ledger-lease-planning.md`（设计 Rev 3）

## 1. R1 Exit (1)–(5)（P:52；AS:561-589 “R1 closeout” 条目）

下表每个 hash 都在 `d68d1d6` 上用 `sha256sum` 与 `git hash-object` 重新计算，没有照抄记录值。

| 引用对象 | 记录值（AS / CD / EV3） | 重算 sha256 | 重算 blob | 字节 | 一致 |
|---|---|---|---|---|---|
| round 1 Architecture 报告 | `cbecae1e…7daf` | `cbecae1e1967bcd6beb7b60fb9d2e4c18f831ccdd6f044ceca429e25297e7daf` | `caa9507563a48ab5c918dca72fa36cd08d130afd` | 40266 | ✓ |
| round 1 Quality 报告 | `0de03ac7…ab32` | `0de03ac7961f507bbff445a2a3cf21b0082293398e767a3d7ba9d4afb478ab32` | `41e1e6f16ae303087424166ff1d9ce1706d09c80` | 21228 | ✓ |
| round 2 Architecture 报告 | `c94b67c1…31a5` | `c94b67c1f6b8b813fadcb63f006fcc2bdfd51deedf3c376ffbb235a2e7e431a5` | `684673d33be897611787d6d7bd8e655ccbe93172` | 35774 | ✓ |
| round 2 Quality 报告 | `292eddf3…0fdb` | `292eddf302e04519e76124cfe1f83fd9dc2a42b841b1d1bf93db00400fe30fdb` | `24644e55dddae37f50798adbd487d18f26b4e94f` | 36240 | ✓ |
| round 2 Architecture 核对记录 | `2f766c4f…146a` | `2f766c4f6b98e3b4e5f4c1416b7b7ae84af6bdef27b66c290ea7ea121219146a`（与 box 接收源文件相同） | `826374533e229a7b15e9dc8dbb266e53d86e675d` | 22305 | ✓ |
| round 2 Quality 核对记录 | `1beb9583…594c` | `1beb9583a51e3a8fe60ec6c43f900e874a979fb0279c2a0dd04c6ecebb77594c`（与本 lane 源文件 `cmp` 逐字节一致） | `bba62119f2d1cdadc9ad506660c8a8fd26b38261` | 23488 | ✓ |
| 设计 Rev 3（D） | `921deb99…f0b5` / `3e66799b…` | `921deb99e2020d14c838ab5fe86381d3f7c6acdbc6695c1d0a36004fed37f0b5` | `3e66799b54d8572ac0d2917abfbaf95e97f67065` | 51756 | ✓ |
| plan Rev 3（P） | `b5082ead…9b24` / `c3fbf1ca…` | `b5082eadb93800652cea3937e6b0c7afd4184772bce6656878706a4543829b24` | `c3fbf1ca8048afe6a8dbe133630bcf2240bb4418` | 12022 | ✓ |
| plan Rev 1 | `4e138a6d…8118` / `514bfad9…` | `4e138a6d0a8f2c7f6e66b382adf1f977aab06e5e900211d979c64ad4608e8118` | `514bfad9c95e4efb1c688f2659ea0751de46502b` | 7075 | ✓ |
| 设计 Rev 1 | `0896…44c2` / `59341ba5…` | `0896614956e1ece1f3cc68df92a2e18b8e141e629897a37bced80af72c0d44c2` | `59341ba555ce21573b7d2d8b07da8e375326bbc1` | 24111 | ✓ |
| `PD-KOS-WORKSPACE-001-APPROACH`（A-2） | blob `684914eb…` | `25826ff8b6cd342d9d2ac9127b058ff96653a578ab283776f44859f98019edd1` | `684914eb57306e9f23a0ab2fa34cb3eef0522d57` | 8413 | ✓ |
| HD2（`3d8b1b8` 版本，CO-3） | `e08e982f…78e0` / `cc1a9ad…` | `e08e982fb61f63df42935f91134ae1283c4d527923bbfd79a2467293b17078e0` | `cc1a9ad`（diff index 行） | 11546 | ✓ |
| 收尾方案（human-seen） | `ee3a2954…ef4a` | `ee3a2954e6df8f49c0b9f222ff7609c07ab8a2b39f5498d9b0dd1e2c3a0bef4a` | `9095db543735c85c16d0824087ab8ecd5677cd1a` | 1539 | ✓ |
| “方案 1–7”（human-seen） | `166966b0…a416` | `166966b0b87ea3c052a7a8ae13b4483e22c69476e46e7ae6671f38250569a416` | `3b2a44cd7ca1a54bbcf8089f7e941c940b2510c4` | 1478 | ✓ |

另外，`5dba7c3`（PR #14 squash，即 APPROACH-2 与 PLAN-REV3 “Default-branch commit” 行填入的值）上 P 与 D 的 sha256 同样为 `b5082ead…9b24` 与 `921deb99…f0b5`。`3d8b1b8..d68d1d6` 之间 `docs/design/` 无差异（§5）。

| Exit | 判定 | 依据 |
|---|---|---|
| (1) 两条 lane 各有 R1 review 落库，结论不低于门槛 | **成立** | AS:563-566。两份 round 1 报告的 hash 一致；结论为 Pass with conditions 与 Bounded Pass with conditions，P:52 (1) 直接列出后者为可接受结论。四份报告的独立性由 Human 认定（CO-4，§2.3）。 |
| (2) 每个 finding 与条件都有处置 | **成立** | AS:567-568。DISP “§6 追加 2”（DISP:325-361）覆盖 R2V-Q-01..05 与 Architecture N-1..N-4 / §3，全部为 `fix`。无 `accept`，因此不需要 risk owner Decision；无 `tech_debt`。 |
| (3) R1 修订中的 fix 经同一 lane round 2 确认，条件不指向 R1 | **成立** | AS:569-576。两份 round 2 报告 hash 一致。R1 指向的记录类条件由两份核对记录闭环：两份均已落库于 `docs/reviews/`，字节与接收源一致。本 lane 此前为 Exit (3) 设了两个前提：①核对记录落库；②HD2-5 由 Human 逐字确认。①已满足；②由 CD:46 的 Human 逐字引文（“确认 HD2-5、HD2-2、HD2-7 三条规则”）满足，见 §2.1。C-R2-1..5 与 RC-4 指向 R2 phase doc，不阻挡本项。 |
| (4) 取代后的 Approach 与 Plan Approval 为 `accepted`，以 Human 逐字确认为根 | **成立** | 两份 Decision 的 envelope 均为 `status: accepted`，`updated_at 11:12`，`decision_source` 逐字引用 Human 11:00 原话（含 `ee3a2954…` 全长 digest）。A-1..A-5 均已写入：A-2 blob `684914eb…` 经重算一致；A-3 `parent_refs` 含被取代的 ID。被绑定字节未改（上表与 §5）。Architecture lane 负责 A-1..A-5 的细节，本 lane 只核对了 hash 与状态。 |
| (5) R1 closeout 记入 History | **成立** | AS:561 起的 “R1 closeout” 条目，随 `d68d1d6` 进入 main。 |

## 2. R2V-Q-01..05

| ID | 状态 | 证据 |
|---|---|---|
| R2V-Q-01（Medium） | **resolved** | 见 §2.1。残余问题记为 CO-Q-03（Info）。 |
| R2V-Q-02（Low） | **resolved** | 见 §2.2。 |
| R2V-Q-03（Info） | **resolved** | AS:520-530，逐项与 GitHub 一致（§2.3）。 |
| R2V-Q-04（Info） | **partially** | RES-6 的 `release_trigger` 已改为 `pr_merge`（AS:129 与台账表 AS:322，与 P:55 一致）。“先建后登记”是否构成漂移没有在本 PR 判定，DISP:353 起的第 18 项补充把它 carried → R2。这与处置一致，但语义仍 open。 |
| R2V-Q-05（Info） | **resolved**（残余 carried） | (a) RES-2 `created_at` 已改为 `2026-09-29T22:22:40+08:00`（AS:50 与表 AS:318），与 CreateEvent `2026-09-29T14:22:40Z` 相符。(b) RES-5 的 `release_evidence.method`（AS:115）已写明命令形式是 “an Executor statement, not observable on the platform”。其余行 `created_at` 的统一规则 carried → 第 18 项。 |

### 2.1 human-seen 两份原文与 HD2 追加节

- 两个文件的 sha256 均与文件名描述、CD:52-53 表、HD2 追加节（HD2:88-89）以及 EV3:36-37 一致（见 §1 表）。它们与 box 源文件（`/workspace/kw001/human-seen/`）`cmp` 逐字节一致。
- HD2 为纯追加：旧字节 11546 B 是新文件（13721 B）的精确前缀，`numstat` 为 +19/−0，追加节从 HD2:83 开始。追加节的逐项对照如实写出了“方案 1–7”原文**没有**的内容：HD2-2 的“同时规定”、HD2-7，以及 HD2-5 的细节。我对原文做了核对：第 6 条只含结论用词对应与记录类条件闭环方式，与该说明一致。
- 权威依据：收尾方案第 3 条（human-seen `1105`，第 4 行）用简述点名三条规则；Human 11:00 的逐字引文（CD:46，AS 11:00 条目）按 digest `ee3a2954…` 确认了“第 1–7 条”，并明言“确认 HD2-5、HD2-2、HD2-7 三条规则”。这符合 HD2-7 本身的要求（建议式确认须引用 digest）。收尾方案第 1 条又引用了 `166966b0…a416`，并称其为“你 09:52 看到的”原文，因此 0952 文件的字节同一性现在以 Human 的确认为依据，而不是以 Executor 的保存时刻为依据。
- CO-3（CD:69）把规则文本锚定到 HD2 的 `3d8b1b8` 版本（`e08e982f…`）。这一锚定不在 Human 所见文本内，见 CO-Q-03。

### 2.2 CO-3、CO-4

- CO-3：三条规则分别为 HD2-5（结论用词对应与记录类条件闭环）、HD2-2 的规则（merge 授权须写明是否删除分支，没写就不删，含 Stop Condition），以及 HD2-7（建议式确认须引用 digest）。三条都有 Human 逐字引文支撑（CD:15、CD:46）。因此 R2V-Q-01 所指的“规则只出自 Executor 转述”已不成立。
- CO-4（CD:70）：四份报告的 sha256（`cbecae1e…`、`0de03ac7…`、`c94b67c1…`、`292eddf3…`）与 §1 的重算值一致。Human 原话为“认定 round 1 和 round 2 四份报告都满足独立审阅”，覆盖 R2V-Q-02 的两半（round 1 的 HD-6 前半，以及 round 2）。
- 两份**核对记录**不在该认定之列（CD:84、IDX 追加节），见 CO-Q-05。

### 2.3 PR #15 补记（AS:520-530）与 GitHub 逐项比对

| 记录值 | GitHub 实况（Asia/Shanghai） | 一致 |
|---|---|---|
| squash `3d8b1b8…`，10:48:42，唯一父提交 `5dba7c3` | issue events `merged` 02:48:42Z = 10:48:42；commit 父提交为 `5dba7c3d…` | ✓ |
| 提交 `33bafc6`（10:26:20）与 `1d30173`（10:47:26，空提交） | commit 时间一致；`1d30173` 的 message 为 “chore: retrigger GitGuardian check (no content change)”；`git diff --stat 33bafc6 1d30173` 无输出 | ✓ |
| 三者 tree 均为 `adb75e43…` | `33bafc6`、`1d30173`、`3d8b1b8` 的 tree 均为 `adb75e43b78636d42bf5e0e88c539ab3a4594dac` | ✓ |
| run `36659897783`（pull_request，`33bafc6`，tests 10:27:06–10:27:42，success） | run 的 event、head_sha 与 conclusion 一致；check-run `tests` 02:27:06Z–02:27:42Z；该提交上只有 `tests`，无 GitGuardian | ✓ |
| GitGuardian 10:47:31–10:47:32 success；run `36661461799`（tests 10:47:38–10:48:13，success） | `1d30173` 上 GitGuardian 02:47:31Z–02:47:32Z success；tests 02:47:38Z–02:48:13Z success；run 36661461799 为 pull_request / `1d30173` / success | ✓ |
| run `36661546612`（push main，`3d8b1b8`，tests 10:48:47–10:49:20） | run 为 push / main / `3d8b1b8` / success；check-run 02:48:47Z–02:49:20Z | ✓ |
| “merge 发生在 head 两个 check 都成功之后” | 10:48:13 < 10:48:42 | ✓ |
| “无 `head_ref_deleted`；head 分支保留” | 在 11:09 这个时点成立。现在 PR #15 issue events 多出 `head_ref_deleted 03:15:48Z`，即 RES-6 按 CO-7 删除（§3.3），与记录并不矛盾 | ✓ |
| 空提交原因：GitGuardian 未运行的原因无法从平台核实 | 本 lane 同样无法核实（沿用上一轮的“没能核验”） | — |

## 3. 台账

### 3.1 envelope 与 Markdown 表

我解析了 AS 的 `kos-record` envelope（fence 内 9242 bytes，与 EV3 第 8 行一致）中的 `rows`，与 AS:317-323 的表逐格比较，覆盖 7 行 × 11 列（res_id、kind、host、locator、owner_lane、owner、created_at、baseline、retention.class、release_trigger、state）：**0 处不一致**。RES-6 与 RES-7 为 `pr_merge` / `live`，RES-2 为 `22:22:40` / `released`。

### 3.2 11:09 reconcile 表（AS:542-560）

- 表头为 7 个字段 `res_id / recorded_state / observed / drift / observer / observed_at / method`，与 D:223 的确定性报告字段逐一相同，覆盖 RES-1..RES-7 共 7 行（AS:546-552），`observed_at` 均为 `2026-09-30T11:08:59+08:00`。
- 时点符合 D:220 “任务相关 PR 合并后 24 小时内”：PR #15 于 10:48:42 合并。
- 能核验的部分：RES-2..RES-5 为 absent，现在仍是 404 / 不在 refs 中；RES-6 当时的 `present（1d30173…）` 与 PR #15 head 相符。RES-6 与 RES-7 的 observed ref 值已无法回溯（见“没能核验”）。
- RES-7 的 `recorded_state` 写为 `not-recorded（本次新增行）`，这不是 D 状态表中的状态。见 CO-Q-04。

### 3.3 RES-6、RES-7 删除（CO-7）

| 行 | 分支 | branches API | 删除事件（issue events，actor `shchnk1103`） | 与预期相比 |
|---|---|---|---|---|
| RES-7 | `docs/kos-workspace-001-r1-closeout` | 404 “Branch not found” | PR #16 `head_ref_deleted` 03:15:47Z = **11:15:47** | ✓ |
| RES-6 | `docs/kos-workspace-001-r1-record-correction` | 404 “Branch not found” | PR #15 `head_ref_deleted` 03:15:48Z = **11:15:48** | ✓ |

- 两次删除都在 PR #16 merge（11:15:45）之后，与 CO-7 “只在 merge 成功之后执行”一致，也与 Human 原话“授权删除 RES-6 和本 PR 的 head 分支”一致。PR #16 没有 comment，也没有 review。
- **待完成（pending，不是失败）：** 两行在 main 上仍如实记为 `live`（AS:322-323；CO-7 允许）。写回为 `released`、补记 PR #16 squash 与 CI，属于下一次记录事件。按 D:121-123（台账外删除 24 小时内由 reconcile 回写）与 D:220，截止时间为 **2026-10-01 11:15 +08:00**。本次核对时（2026-09-30 11:2x）尚未到期。写回所需记录 PR 的授权来源见 CO-Q-01。

### 3.4 其他分支

`git/matching-refs/heads` 与 `branches` 都只返回 `main`（`d68d1d6…`），没有其他分支。tag 仍为 `v0.7.0`、`v0.8.0`、`v0.9.0`，`VERSION` 仍为 `0.9.0`。

## 4. 原样落库与只追加

- `docs/reviews/KOS-WORKSPACE-001-R1-round2-verification-quality.md` 与 `/workspace/kos-ws-001-review/R1-round2-verification-quality.md` 经 `cmp` 逐字节一致。两者 sha256 均为 `1beb9583a51e3a8fe60ec6c43f900e874a979fb0279c2a0dd04c6ecebb77594c`，23488 B。
- 按文件执行了 `git diff 3d8b1b8..d68d1d6`，并用 `cmp -n <旧字节数>` 做前缀比对：

| 文件 | 旧字节 → 新字节 | numstat | 旧字节为精确前缀 | 追加起点 |
|---|---|---|---|---|
| DISP（“§6 追加 2”） | 36145 → 40483 | +38 / −0 | ✓ | DISP:325 |
| IDX（“Round 2 核对记录”） | 8172 → 11809 | +35 / −0 | ✓ | IDX:92 |
| HD2（digest 补记） | 11546 → 13721 | +19 / −0 | ✓ | HD2:83 |

- 三者都没有修改任何旧行。IDX 追加节中两份核对记录的字节、sha256 与 blob 与 §1 重算值一致。
- AS、两份 Decision（APPROACH-2、PLAN-REV3）与旧 AUTH 有 `−` 行：AS +149/−33，AP2 +33/−14，PA3 +30/−12，旧 AUTH +10/−3。逐一阅读后，这些都是接受、取代或台账更正的预期字段变更：status 与 `updated_at`、`decision_source` / outcome、Current Status 表、Default-branch commit 行、`current_phase`、`authorization_refs`、RES-2 `created_at`、RES-5 method、RES-6 trigger、`last_approved_plan`、Gates 与 Authorization frontier 的派生文本。它们都不是被绑定或冻结的字节。AS History 本身为追加（10:48:42 起的新条目）。

## 5. diff 范围与 CI

- 共 14 个文件，全部位于 `docs/` 下（7 个 M，7 个 A），没有 `docs/` 以外的路径。
- `git diff --quiet 3d8b1b8 d68d1d6 --` 对以下路径返回无差异：`scripts`、`tests`、`.github`、`schemas`、`core`、`ops`、`templates`、`docs/design`（含 plan / 设计 Rev 1 与 Rev 3）、`VERSION`、`CHANGELOG.md`、`README.md`、四份 R1 报告、`PD-KOS-WORKSPACE-001-APPROACH`、`PD-KOS-WORKSPACE-001-PLAN`、`PD-KOS-WORKSPACE-001-R1-HD`。
- `git diff --check`：无输出。
- 我对 14 个改动文件做了相对链接扫描：无断链。
- PR #16 的 check：
  - head `f06f060`：GitGuardian Security Checks 11:14:32–11:14:33 success；`tests` 11:14:34–11:15:07 success（run `36663508674`，pull_request）。job log 为 `Ran 72 tests`、`OK`。merge 在 11:15:45，晚于两个 check 完成的时刻。
  - main `d68d1d6`：`tests` 11:15:50–11:16:24 success（run `36663605257`，push main）。job log 为 `Ran 72 tests`、`OK`。

## 6. 复现 EV3

我在 box 上把 `d68d1d6` 用 `git archive` 解包到临时目录（已删除），环境为 Python 3.13.5，`--as-of 2026-09-30T11:22:48+08:00`。

| # | 命令 | 本 lane 结果 | 与 EV3 |
|---|---|---|---|
| 1 | `bash tests/run.sh` | exit 0；`PASS  H-01 …`；`Ran 72 tests`，`OK` | 一致 |
| 2 | scratch-root：`templates/` → 根；AS → `docs/assignments/`；7 份 `KOS-WORKSPACE-001-*.md` Decision → `docs/decisions/`（`human-seen/` 未复制）；两份 AUTH → `docs/authorizations/`；`kos_validate.py --format json` | exit 0；`structural_result: pass`；diagnostics 只有 `KOS2006`（warning，`.kos/project.json`） | 一致 |
| 3 | 同 2，`bash scripts/validate-kos.sh` | exit 1；H-01 的模板占位 `ValueError: run table Run ID must be resolved non-empty text` / `FAIL  H-01 JSON structure is invalid` 与 `WARNING KOS2006` | 一致 |
| 4 | 负向对照 A：AUTH2 `issuer_role` 改为 `"Product Lead"` | 新增 `KOS2437`（warning，`docs/assignments/KOS-WORKSPACE-001.md`） | 一致 |
| 5 | 负向对照 B：旧 AUTH envelope `status` 改回 `active`（Current Status 表同步修改） | 新增 `KOS2436`（warning，`docs/authorizations/KOS-WORKSPACE-001-plan-only-2.md`） | 一致 |

EV3 与实况有一处不一致：EV3:6 自述运行时间为“约 11:11–11:16（提交前）”，但该文件所在提交 `f06f060` 的时间是 11:13:54。“提交前”的运行不可能延续到 11:16。见 CO-Q-02。

## 7. 新发现（CO-Q-xx）

| ID | 严重度 | 文件:行 | 问题 | 建议 |
|---|---|---|---|---|
| CO-Q-01 | Low | AS:587-589；AUTH2:20-21；CD:73；D:121-123 | 合并后写回（RES-6 / RES-7 → `released`，补记 PR #16 squash `d68d1d6` 与 run 36663508674 / 36663605257）有期限：**2026-10-01 11:15 +08:00**。目前它**没有已记录的授权来源**。AUTH2 的 scope 只覆盖 R2 phase doc 起草，并排除 `merge`。CO-7 授权的是删除，不是后续记录 PR 的 merge。AS:589 已如实写明“需要另行授权”。目前状态为 pending，不是失败。 | 在期限前由 Human 授权该记录 PR 及其 merge 与分支处理（HD2-2）。或者明确把写回并入 R2 phase doc 起草 PR，并同时授权该 PR 的 merge。逾期即违反 D:123 的 24h 规则。 |
| CO-Q-02 | Info | EV3:6；CD:52-56；AS 11:00 条目 | 时间标注不一致：① EV3 运行时间窗与提交时间不符（§6）；② human-seen 文件名 “1105” 晚于其 mtime（10:59:48）与 Human 确认时刻（11:00）；③ “0952” 文件的 mtime 为 10:51:23，比呈现时刻晚约一小时（CD:56 已如实披露）。这些不影响 hash 的一致性，Human 已按 digest 确认。 | 下一次记录事件时在 History 注明实际时刻。R2 phase doc 规定 human-seen 文件以“呈现时刻”还是“保存时刻”命名。 |
| CO-Q-03 | Info | CD:54、CD:69；human-seen `1105` 第 4 行 | CO-3 把规则文本锚定到 HD2 的 `3d8b1b8` 版本（`e08e982f…`），但 Human 所见的收尾方案只按 ID 和简述点名三条规则，没有引用 HD2 的 digest。锚定没有歧义：11:00 时 main 上的 HD2 只有 `3d8b1b8` 一个版本，下一次改动在 `d68d1d6`（11:15:44），且为纯追加。 | 不需要动作。R2 起按 HD2-7 做确认时，把被确认规则所在记录的 digest 写进呈现文本。 |
| CO-Q-04 | Info | AS:552；AS:539-541；D:204 | 11:09 reconcile 中 RES-7 的 `recorded_state: not-recorded` 不是 D 状态表的取值。RES-7 的 `created_at` 取自 Executor 本地时钟，events API 未返回 CreateEvent，无法核验。RES-7 也重复了 RES-6 的“先建后登记”模式（11:04:31 推送，11:09 登记）。 | 并入第 18 项：规定未登记行在 reconcile 报告中的取值（例如 orphan 报告，D:119、D:399）。CreateEvent 不可得时，`created_at` 的来源标注方式已由 AS:555 起的规则部分覆盖。 |
| CO-Q-05 | Info | AUTH2:25；AS:582；IDX 追加节；CD:84 | ① AUTH2 的 `expires_at 2026-10-31T23:59:59+08:00` 由 Executor 设定，不在 Human 的逐字引文内。它只收窄授权，且已披露（AUTH2 正文、AS:582）。② 两份 round 2 核对记录的 required-independent 资格未决定。按 HD2-5，它们只是记录类闭环的“书面确认”，不影响 R1 Exit。 | R2 phase doc（第 20 项）写明 AUTH `expires_at` 的决定权，以及 HD2-5 核对记录是否需要独立性认定。 |

新发现计数：Low 1、Info 4。

## 8. R2 phase doc 须吸收的 carry-forward（来自本 lane 各轮报告，对应处置记录第 1–24 项）

1. **Q-08（partially）**：lease schema、heartbeat 与 reclaim 路径。
2. **Q-12（partially）**：守卫谓词与 V 行，包括挂载、时间戳、symlink / TOCTOU、squash 分支，以及虚拟挂载 / orphan 只报告 / force 参数等 V 行（D:639）。
3. **Q-18（open）**：trigger 词汇表。
4. **Q-02**：更正 V 行与执行器的映射；“阻止”定义为非零退出码加 token；D:639 的其余 V 行纳入 R2 Exit。
5. **Q-05 / Q-06 / Q-09**：每个命名空间的 JSON Schema。
6. **Q-10**：cleanup 固定排除项加入 `tag`。**Q-13**：写明 docs-only 声明的落点。
7. **R2-Q-03 / 第 18 项**：承载分支规则，包括 24h 写回所需记录 PR 的 merge 授权来源。第 18 项的补充还包括：“先建后登记”是否构成漂移（R2V-Q-04）；`created_at` 的含义与逐行统一（R2V-Q-05）；RES-6 / RES-7 的写回（CO-Q-01）；未登记行在 reconcile 报告中的取值（CO-Q-04）。
8. **R2-Q-06 / R2-Q-13 / 第 20 项**：R2 AUTH 的 `supersedes_ref: null`（跨 action）、`expires_at`、非空 `artifact_bindings`（sha256 绑定 phase doc），以及 AUTH-PLAN-2 在 R2 AUTH 签发时的处置。另加 CO-Q-05：`expires_at` 的决定权，以及核对记录的独立性。
9. **R2-Q-08 / 第 23 项**：统一各处 revision 规则的文本并写明优先顺序。
10. **R2-Q-02 / 第 22 项**：在 plan 下一次实质性修订时把 HD2-5 映射写入 plan 正文。
11. **R2-Q-10 / 第 21 项**：actions 用 SHA 固定，并固定 Python 版本。
12. **R2V-Q-05(b)**：区分 Executor 陈述的命令形式与平台观察结果（RES-5 已标注；规则待写入）。
13. **CO-Q-02 / CO-Q-03**：human-seen 文件的命名时刻；建议式确认的呈现文本须带被确认规则所在记录的 digest。
14. Architecture 相关的第 16、17、19 项（C-R2-1..C-R2-3）：只登记，本 lane 不评估。

## 边界声明

全程只读：`git fetch`、`gh api` GET，以及在 `/workspace/kos-ws-001-review/` 下的临时解包与 scratch-root 目录（已删除，保留 `repo/`）。没有 push、没有开 PR、没有评论、没有修改任何 GitHub 内容。没有接受 Decision，没有签发或消费 AUTH。本 lane 只写了本文件。

## 收尾

### 已授权

- 本次只读核对（CO-9 请求的 Quality lane link / diff / hash 核对），已完成。
- 被审对象中已由 Human 授权并执行的事项（只核对）：
  - `PD-KOS-WORKSPACE-001-R1-CLOSEOUT` CO-1..CO-8（Human 2026-09-30 11:00 逐字确认，digest `ee3a2954…ef4a`）；
  - PR #16 在 head 两个 check 均绿后的 squash-merge（11:15:45）；
  - RES-7 删除（11:15:47）与 RES-6 删除（11:15:48）；
  - `AUTH-KOS-WORKSPACE-001-PLAN` 标 superseded，`AUTH-KOS-WORKSPACE-001-PLAN-2` 签发（`active`，仅 R2 phase doc 起草）。
- R2 phase doc 起草：已由 AUTH-PLAN-2 授权（本 lane 不因此授权任何事）。

### 待授权（需 Human Product Lead 决定）

1. **期限 2026-10-01 11:15 +08:00（pending）**：合并后写回的记录 PR（RES-6 / RES-7 → `released`、PR #16 squash 与 CI 补记、24h reconcile），以及该 PR 的 merge 与 head 分支处理（CO-Q-01、HD2-2）。
2. 本核对记录是否落库，以及落库方式（可与第 1 项合并）。
3. CO-Q-01..CO-Q-05 逐项处置为 fix / accept / tech_debt:<ID>。
4. 是否认定两份 round 2 核对记录（及本记录）满足 required-independent（CO-Q-05；不阻挡 R1 与 R2 起草）。
5. R2 phase doc 起草完成后的批准 Decision、R2 AUTH，以及起草 PR 的 merge 与分支处理（AUTH2 排除这些事项）。

### Blocker

- 对 R1 收尾：无。CO-1..CO-8 已满足，R1 Exit (1)–(5) 全部成立。合并后写回处于 pending，未逾期。
- 对 R2 phase doc 起草：无。若 CO-Q-01 的写回在 2026-10-01 11:15 +08:00 前未完成，届时台账将违反 D:123 的 24h 规则，应作为 R2 进入前的 Blocker 重新评估。
