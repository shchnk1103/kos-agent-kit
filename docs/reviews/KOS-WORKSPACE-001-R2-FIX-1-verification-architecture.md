# KOS-WORKSPACE-001 R2 FIX-1（E-1 合并修复批）合并后只读核验 — Architecture

| 项 | 值 |
|---|---|
| 审阅者 / 身份披露 | 审阅者为 `KOS Architecture Reviewer`（agent id `fcb4dac4-3537-48b6-9d1b-1659f0fe9f9e`），独立于执行线（iOS开发大师 / Executor），受 DoubleShy0N 指派为 Architecture reviewer。如实披露：与执行线共享同一台主机（box）与同一 gh 账号 `shchnk1103`。本报告不自行认定独立性，是否满足 required-independent 由 Human 最终判定。 |
| 核验时间 | 2026-10-03 12:58:59–13:10:38 Asia/Shanghai（+08:00；API 的 `Z` 时间均已换算） |
| 仓库 / main HEAD | `shchnk1103/kos-agent-kit`。`main` = `6878b9a13c1f84e9904044d059cd9473878ae7ef`（tree `0090f0e9…`），单 parent `c2280de3ba399865e09aacfef35717f8d099ec26`，提交 2026-10-03 12:55:48，合并 12:55:49；13:07:04 复查未变 |
| PR #26 | 分支 `kos-workspace-001/r2-fix-1-e1-batch`（RES-17），最终 head `9f9f56e405875c7bb40729739594257fd4903796`（tree 同为 `0090f0e9…`，与 squash 一致）；创建 12:09:26，合并 12:55:49；没有打开的 PR |
| 授权链 | Human 2026-10-03 11:53 逐字确认 [S6D] 与 [E1]（AS:1905–1906）→ `PD-KOS-WORKSPACE-001-R2-E1-FIX`（accepted）→ `AUTH-KOS-WORKSPACE-001-R2-E1-FIX`（phase_execution，active，`issued_at` 11:53，`expires_at` 2026-10-10 23:59:59，`unconsumed`）；merge 条款 `#M-S1..S9`；RES-16 删除依据 `AUTH-KOS-WORKSPACE-001-R2-BRANCH-DELETE` |
| 方法 | 只用 `gh api` GET（含 tarball GET 与 contents GET），未 clone，无任何 GitHub 写操作。`/workspace/kw001/**` 只读（读取 human-seen 与 `fix1-work/` 证据，做一次 `git --no-optional-locks worktree list`），未修改任何东西。自有副本 `r2fix1/t-6878b9a`（218 个 blob，与 tree 逐一比对，0 个不一致，无多余文件）；基线沿用 S6 轮已核验的 `r2s6/t-c2280de`。本轮全部 Python 运行均带 `-B` 与 `PYTHONDONTWRITEBYTECODE=1`；破坏性运行只在我自建的 `/dev/shm/r2f1-*` 与 `/tmp/r2f1-ovl` 临时目录中进行，结束后已删除 |

**已核 sha256：**

| 文件 | sha256 |
|---|---|
| [S6D] `human-seen/2026-10-02-2348-S6-findings-disposition.md`（box 与落库） | `1345291cdbe97005f55dd358295aee0c5edb193cb64a44a423c3a90a6a5d13c5`，16153 字节，box 与落库逐字节一致 |
| [E1] `human-seen/2026-10-02-2348-E1-fix-Decision-AUTH.md`（box 与落库） | `71c9f486341d481666af677d40ce630c5303033fe08e3d0e3792724bf560b82c`，29666 字节，box 与落库逐字节一致 |
| 我的 S6 报告（落库 `docs/reviews/KOS-WORKSPACE-001-R2-S6-verification-architecture.md`） | `663c26df82eb20c2d88f66a56faa67aca7a958fda0c91e6148d2df408b4956c6`，与本地原件一致 |
| Quality S6 报告（落库） | `1a9f8c6e9411fbbb32110006c4242992db04f0e06fd59a6fbd5ad6392b6d934e` |
| AUTH 记录 / Decision 记录 | `79279fa6…5e27` / `d4a90731…982e` |
| `scripts/kos_cleanup.py` / `kos_lease.py` / `kos_ledger_check.py`（均 100755） | `5c756040…c98e05a4` / `c011cb03…31bbc10f` / `067626bf…658324e7` |
| `tests/test_kos_cleanup.py` / `test_kos_lease.py` / `test_kos_ledger_check.py` / `test_kos_plan_check.py` | `949124b5…5607ff23` / `81615d93…be1de592` / `dc5fbe8b…8003c826` / `31742282…ece1c6d2` |
| `tests/fixtures/kos_plan_r2_allowlist.json` | `6c53f9c7…04fbb344` |
| Assignment / R2 evidence @6878b9a | `a560fb13…869e3947` / `440ca0ec…d3bc17c7` |
| 本审对抗测试 `r2fix1/adv/test_adv_r2f1.py` | `bfc0ea3c36815c41baab431406fb8980c33387f70f554c727dbc7450130cdbde` |

**缩写：** AS = `docs/assignments/KOS-WORKSPACE-001.md`；EV = `docs/evidence/KOS-WORKSPACE-001-R2-implementation.md`；DS = `docs/reviews/KOS-WORKSPACE-001-R1-disposition.md`；KC = `scripts/kos_cleanup.py`；KL = `scripts/kos_lease.py`；KLC = `scripts/kos_ledger_check.py`；TC / TL / TLC / TPC = 对应的 `tests/test_kos_*.py`；D = 设计 Rev 3 `docs/design/kos-workspace-001-resource-ledger-lease-planning.md`；[E1]、[S6D] 见上表。行号除另注外均以 `6878b9a` 为准。

## 1. 结论

**结论：Pass with conditions。不阻塞 S7 开始；S7 合并前须按 M-03 处置本报告的 R2F1 finding（[E1] §1 (a)）。**

- **范围合规。** 18 个文件全部在 AUTH scope (1)–(8)、W 或 SUPP-1 第 6 项内。`kos_workspace.py`、`kos_plan_check.py`、`kos_validate.py`、`schemas/`、`.github/`、`core/`、phase doc、设计文档、其余 AUTH 与 PD 相对 `c2280de` 零 diff。没有新增码，没有改码表或退出码映射。既有测试一行未删改（只有 `test_kos_ledger_check.py` 把 main guard 移到文件末尾）。
- **E-1 主要项真实修复，且有“无修复即失败”的测试。** 我把 FIX-1 的测试套到 `c2280de` 的旧代码上运行：cleanup 24 个、lease 18 个、ledger_check 12 个失败或报错；plan_check 通过（选项 P 只锁行为，不修代码）。8 个点状变异中 7 个被杀死，存活的 1 个与执行方的 H4 等价理由一致。
- **测试结果：** 本地 3.10.21、3.12.14、3.13.5 各 277 项 OK（TMPDIR 为 tmpfs）；在 overlay `/tmp` 下也是 277 项 OK，S6 时同条件有 20 个失败，S6-Q-04 / R2S6-08 已修复。托管 CI 在 head 与 squash 上都是 3.10 / 3.12 各 277 项 OK。`kos_validate` 结果 pass（只有 KOS2006），`--consistency` exit 0。
- **分支与 T1/T2/T3 合规：** RES-16 按 T1 顺序删除，before = `bc4481d`；RES-17 在线，`pr_ref.number` 为 26；RES-1..17 无漂移；S6 的 T3（2026-10-03 23:06:43）已满足，F-6 的 19:06:43 兜底不再适用。
- **新增 4 个 Minor：**
  - R2F1-01：R2S5-02 的 `--trigger` / `--closeout` 未绑定，且没有 fail-closed，carry 范围超出 [E1] 字面；
  - R2F1-02：clone 守卫仍有绕过路径（过期 remote-tracking 引用、只被本地 tag 引用的提交、子模块）；
  - R2F1-03：R2S6-01 的残余（非破坏性操作不解析 base 集合；记录根由操作者选择）；
  - R2F1-04：carried 项没有点名载体与 owner。
- **两项禁令都必须维持。**
  - **真实路径 `--apply` 禁令不能解除：** [E1] §6 第 1 条要求 R2S5-02 为 resolved，目前只是部分完成；R2F1-02 的绕过可导致误删。
  - **真实 adapter 禁令必须维持：** 见 R2F1-03。

## 2. 授权与基线

| 检查 | 结果 |
|---|---|
| [S6D]、[E1] 的 box 文件与落库字节 | 逐字节一致，sha 与 Human 原话中的值一致（AS:1906） |
| AUTH 记录与 [E1] §5 JSON | 除两个占位字段（`updated_at`、`issued_at`，均为 2026-10-03T11:53:00+08:00）外逐字段相同 |
| `artifact_bindings` | 14 个文件在 `c2280de` 上逐一复算，全部一致；FIX-1 改动前的字节与绑定相符 |
| 放置与选项 | 放置 (a)：一个 PR，分支名符合 [E1] §1；选项 L、P、A 均纳入；第 3 节默认 |
| 落库 | [E1] 与 [S6D] 原文、两份 S6 报告逐字节落库；Decision 与 AUTH 记录新建；顶层 `authorization_refs` 未改（[E1] §5 落库规则） |
| AUTH 消费 | 仍记为 `unconsumed`，按 [E1] §5 应在下一个记录 PR（S7）中标 `consumed`（承接） |

## 3. 文件范围（c2280de → 6878b9a，18 个文件，+2888 / −45）

| 文件 | 改动 | 依据 | 判定 |
|---|---|---|---|
| `scripts/kos_cleanup.py` | +184 / −9（mode 100644 → 100755）：clone 守卫、参数绑定、基于 fd 的删除、`update-ref` 前复核、`receipt_status`、B9 的 archive tag 过滤 | scope (1)；B9 见 R2F1-07 | 合规（B9 见 R2F1-07） |
| `scripts/kos_ledger_check.py` | +137：`--full-tree`、全程不存在、fence 抽取、`record_unreadable`、默认分支、S5-Q-08、`prior_token`、`pr_ref` 检查、docstring | scope (3) | 合规 |
| `scripts/kos_lease.py` | +118：base 集合、时钟回拨、`execute` 兜底、hold | scope (5) | 合规 |
| `tests/test_kos_cleanup.py` / `test_kos_lease.py` / `test_kos_plan_check.py` | 只插入（0 行删除），插在原有 main guard 之前（TC:803 起、TL:763 起、TPC:844 起） | scope (2)、(5)、(6) | 合规 |
| `tests/test_kos_ledger_check.py` | +243 / −4：删除的 4 行就是原 main guard，已移到 L1087；L1073 的测试断言它是文件最后一条语句 | scope (4) | 合规 |
| `tests/fixtures/kos_plan_r2_allowlist.json` | 只新增 `FIX-1` 一行（L154–193，+40 / −0） | scope (7)，选项 A | 合规（键名见第 7 节） |
| AS | `current_phase`、`updated_at`、RES-16 / RES-17 行、Current Status、派生表、Stage dependencies R2 行、History 追加（L1891–1985） | W、scope (8) | 合规 |
| EV、DS、review-index | 前缀逐字节相同（只追加） | W、SUPP-1 #6 | 合规 |
| 新文件 6 个 | 两份 human-seen 原文、Decision、AUTH、两份 S6 报告 | scope (8)、SUPP-1 #6 | 合规 |

**零 diff（cmp）：** `kos_workspace.py`（因此 `CODES` 不变，共 92 个码）、`kos_plan_check.py`、`kos_validate.py`、全部 `schemas/`、`.github/`、phase doc、设计 Rev 3、其余全部 AUTH 与 PD、所有 `kos_cleanup_*` / `kos_ledger_*` / `kos_lease_*` fixture。

## 4. E-1 逐项核验

“旧码失败”指把 FIX-1 测试套到 `c2280de` 旧代码上运行的结果（`r2fix1/hybrid`，3.13，tmpfs）。

| ID | 实现（file:line） | 测试（file:line） | 旧码失败 | 判定 |
|---|---|---|---|---|
| R2S5-01 clone 被整树删除 | KC:665 让 clone 行经过 `clone_guards`；KC:790–827 依次检查 toplevel、`status --untracked-files=all`、`--ignored`、`rev-list --branches HEAD --not --remotes`、`stash list`，任一探针失败为 `tool_unavailable` | TC:897、TC:928 | 是（13 个子用例） | **已修，但有缺口**：我用真实 git 复现了三种被判为“干净”并被删除的情形（第 6 节 C1–C3），见 R2F1-02 |
| R2S5-02 操作者参数未绑定 | KC:829–857：`--host` 须在 AUTH `hosts` 内，`--task-root` 须等于 `future_rows.task_root_prefix`，否则 exit 2 且不删除（KC:1051–1056） | TC:936 | 是 | **部分完成**：`--trigger` / `--closeout` 只回显（KC:832），见 R2F1-01 |
| S5-Q-01 19 个存活变异 | 只补测试，加 B9 修复（KC:899–900） | TC:1090–1252 | B9 是，其余在旧码上通过 | 已修；执行方报 72 / 74（证据见 EV:1118–1125），我点状复核与之一致 |
| S5-Q-02 删除前复核检出状态 | KC:942–950 | TC:1056 | 是 | 已修 |
| R2S5-09 删除竞态 | KC:323–372 用父目录 fd 加 `O_NOFOLLOW` 打开，比对身份，逐项 `dir_fd` 删除，不跨设备；残余窗口见 EV:1102 | TC:974、996、1019 | 是 | 已修，残余窗口如实披露 |
| S5-Q-05 无 receipt | KC:1080–1089 输出 `receipt_status`，并补 exit-2 诊断 | TC:1074 | 是 | 已修 |
| S5-Q-06 文件 mode | 100755（tree 已核） | TC:872 | 是 | 已修 |
| R2S5-04 Profile 收窄 | 未改 | — | — | 合法 carried：`project-profile-v2` 没有 fstype 字段，属于 [E1] §2 的停止规则；我 S5 报告也写过“schema 里没有对应字段”。载体问题见 R2F1-04 |
| S6-Q-04 / R2S6-08 测试不封闭 | 只改测试：追加区包装 `FakeProbes.lstat`，注入固定 `st_dev`，工具判定未放宽 | TC:859 | — | 已修：overlay `/tmp` 下 277 项 OK |
| R2S4-01 / S4-Q-02 / S3-Q-02 `--full-tree` | KLC:623–629 用 `ls-tree --full-tree`；KLC:704–708 在路径于整个历史中都不存在时报 `record_unreadable`；`--branch` 子模式中 `None` 视为 unreadable（KLC:731–738） | TLC:882、903、944 | 是 | 已修；去掉 `--full-tree` 的变异被杀死 |
| S3-Q-04 / S3-Q-06 / S5-Q-08 / S6-Q-05 | KLC:829–846 与 KLC:873–879（`prior_token`）；docstring L22–24；KLC:714–718；KLC:654–669 默认分支改用 `<remote>/main`，本地不一致时 exit 64 | TLC:1039、980 | 是 | 已修 |
| `--consistency` 检查 `pr_ref` | KLC:477–484（非终态的 `pr_merge` 分支行） | TLC:1019 | 是 | 已修；R1 已 released 的行不复查，属已知限制 |
| R2S4-05（klc 部分） | KLC:608–620 复用 `kos_validate.Validator._extract_record`；KLC:632–646 遇到未闭合、重复、缺失、嵌套的 fence 报 unreadable | TLC:915 | 是 | 已修（依赖私有方法，见 R2F1-08） |
| R2S4-06（klc 部分） | KLC:682–683、KLC:723 | TLC:961 | 是 | 已修；KOS3517 映射推到 FIX-2 |
| R2S4-09 / S4-Q-07、S4-Q-04 U8 | main guard 在 TLC:1087；U8 见 TLC:1060 | TLC:1073 | — | 已修 |
| S4-Q-04 P4 / P5（选项 P） | `kos_plan_check.py` 未改 | TPC:845–880 | 否（预期：只锁行为） | 已修 |
| **R2S6-01** 没有 `--base-env-id` 时的 base 保护 | KL:536–580 由 `--assignment-id` 加记录根（`--records-root` 或 Profile 的 `record_roots`）解析 Assignment `kos.environment-reservation` 中各 `base_env_id`；KL:777–781 对破坏性操作（或给了 `--assignment-id` 时）解析失败报 `record_unreadable`，exit 2（KL:87、KL:541） | TL:789、815 | 是 | **已修破坏性路径**；非破坏性路径与记录来源有残余，见 R2F1-03；Profile 部分的已知限制可接受（见第 5 节） |
| **R2S6-02 / S6-Q-03** 时钟回拨 | KL:522–534 在 now 早于 `acquired_at` / `heartbeat_at` / `offered_at` 时报 `lease_file_invalid`（exit 2，不写入），调用点在 renew、offer、accept、op；KL:838–845 兜底捕获内部异常；KL:826、835 让 hold 标记 `clock_rollback` 并 release | TL:852、876、894 | 是 | **已修**：exit 2、确定性 JSON、文件不变（本审 L3 复现）。**没有新增码**：[E1] §2 共同限定与 AUTH exclusion `registry_or_diagnostic_code_change` 明确禁止新码，`lease_file_invalid` 为既有 exit-2 码 KOS3204。任务说明里“with a new code”的期望与 Human 已确认的 [E1] 不符，以 [E1] 为准；语义重载见 R2F1-05 |
| S6-Q-02 / M26 | 只补测试 | TL:911–1029 | 部分 | 已修 |
| **R2S6-06** 裁定 | [E1] §3 默认：R2S4-05 / R2S4-06 的 klc 部分、R2S4-09、S4-Q-07、U8 并入 FIX-1；P4 / P5 经选项 P 并入；KW 部分与 KOS3517 映射推到 FIX-2 | DS:821、DS:848–864 | — | 已按裁定执行 |

**点状变异复核（本审，scratch 副本，先跑未变异对照且通过）：**

| # | 变异 | 结果 |
|---|---|---|
| 1 | 去掉 stash 检查 | 杀死（8 个失败） |
| 2 | 绑定失败时仍执行删除 | **存活**；与执行方 H4 等价理由一致：行已降为 skipped（KC:1051–1055） |
| 3 | 去掉 archive 前缀过滤 | 杀死 |
| 4 | base 集合只在给了 `--assignment-id` 时解析 | 杀死 |
| 5 | 去掉 renew 中的回拨检查 | 杀死 |
| 6 | `execute` 不再兜底 | 杀死 |
| 7 | 去掉 `--full-tree` | 杀死 |
| 8 | 去掉 `pr_ref` 检查 | 杀死 |

**真实路径 `--apply` 禁令：必须维持。** 理由：
- [E1] §6 第 1 条要求 R2S5-01、R2S5-02、S5-Q-01、S5-Q-02 均为 resolved，而 R2S5-02 只完成一部分；
- R2F1-02 的三种情形会删除别处不存在的提交或未提交内容；
- 本 box 的 overlay 问题（文件与目录 `st_dev` 不一致）仍会让真实路径行全部 fail-closed（R2S5-06，S7 合同项）；
- 还缺 [E1] §6 第 3、4 条：另签一份 `cleanup_task_resources` AUTH，并先做 dry-run。

## 5. 执行方自报的 carried 项

| 项 | [E1] 是否允许 | 记录 | 期间是否有不安全路径可达 | 判定 |
|---|---|---|---|---|
| R2S5-02 `--trigger` / `--closeout` 绑定 | [E1] §2.1 只允许把“需要扩充 receipt schema 的部分”改记已知限制；对绑定本身的要求是“不一致或无法解析时以既有 `authorization_*` / `record_unreadable` 退出 2”。执行方的理由（EV:1092）是“没有记录字段”，但绑定并不必然需要 schema：`pr_merge` 可由分支已合并的证明给出，`assignment_close` / closeout 可由 Assignment `lifecycle` 或 closeout Decision 给出 | AS:1958–1960、DS:855、EV:1146 记为 carried 到“后续 Decision”，**没有点名载体与 owner**；KC:832 的 docstring 称其为已知限制 | KC:635–637：操作者声称某个 trigger 已触发，就会让相应 release_trigger 的行进入删除评估，可能在任务未关闭时删除 ephemeral 行（仍受 24h、dirty clone 等守卫约束）。**只因 `--apply` 禁令而不可达** | **R2F1-01（Minor）**、R2F1-04 |
| R2S5-04 Profile fstype | 允许（schema 中没有该字段，属停止规则） | 记为“后续 Decision”，没有载体。S7 不能改 schema（[S6D] 第 4 节第 11 项、AUTH exclusion），FIX-2 的范围（[E1] §3）只覆盖 `kos_workspace.py` 与 `kos_plan_check.py` | CLI 只能收窄，默认值等于设计初值，安全 | 允许；载体问题见 R2F1-04 |
| R2S6-01 Profile 部分 | 允许：`project-profile-v2` 没有 base 设备字段（已核 schema），D:478 把 base 定义在 reservation 的 `base_env_id` 上，Profile 只用来定位记录根 | KL docstring L29–33、EV:1089、DS:860 | 见 R2F1-03 | **可接受**；真实 adapter 禁令仍需维持（[E1] §6，phase doc L79：R2 不做真实 lease 操作） |
| 非破坏性 `op` 不解析 base 集合 | 字面上符合 [E1]（只要求破坏性操作 fail-closed）；但与 D:478“不启动用于测试”不完全一致 | EV:1146 写为“残余” | 本审 L1：持有 lease 时，boot、install、test、shutdown 都能到达 fake adapter | R2F1-03 |
| R2S5-09 残余窗口、`--consistency` 不复查 R1 行 | 允许 | EV:1102、EV:1080 | 窗口极短，`rmdir` 只能删空目录 | 可接受 |

## 6. 对抗测试（本审）

`r2fix1/adv/test_adv_r2f1.py`（sha256 `bfc0ea3c…cdbde`），在 `6878b9a` 副本上运行，TMPDIR 为 `/dev/shm/r2f1-adv`。clone 场景用真实 git（`GIT_CONFIG_GLOBAL=/dev/null`），删除只发生在我的临时目录内。9 项均按下表结论通过（“通过”表示复现了所述行为）。

| # | 场景 | 结果 |
|---|---|---|
| C0 | 真实 clone 中有未提交修改 | `dirty_worktree`，未删除（对照） |
| C0b | 真实 clone 干净 | released（对照） |
| **C1** | clone 的 `feat` 分支提交已推送，随后上游删除该分支；clone 未 fetch、未 prune，仍保留 `refs/remotes/origin/feat` | **判为干净，clone 被删除**：这些提交在任何地方都不再存在 |
| **C2** | 提交只被本地 tag 引用（分支已 reset） | **判为干净，被删除**（`rev-list --branches HEAD` 不含 tag） |
| **C3** | 子模块在 `.gitmodules` 中设 `ignore = all`；子模块里有未提交修改、未跟踪文件和本地分支上未推送的提交 | **判为干净，被删除** |
| L1 | base 设备（在 Assignment reservation 中）不带 `--assignment-id` 执行 boot / install / test / shutdown | 都到达 fake adapter（exit 0） |
| L2 | `--project-root` / `--records-root` 指向伪造目录，其中的最简 Assignment 把 base 写成别的设备 | 对真正的 base 设备 erase 成功（fake adapter 被调用） |
| L3 | 时钟回拨 10 分钟后 renew | exit 2，`lease_file_invalid`，消息含 “clock rollback”，有 JSON，文件不变 |
| L4 | 未来时间（2099）的 lease | status 仍返回 0，acquire 被阻挡（R2S6-03 已推到 S7 写为已知限制）；owner renew 现在报回拨（exit 2），比 S6 有改善 |

另外：`kos_cleanup` 与 `kos_ledger_check` 的 git 调用都直接继承环境（KC:85–87，KLC:289–291），没有清理 `GIT_DIR` 等变量，归入 R2F1-02 一并处理。`~/.kos` 在运行前后都不存在。

## 7. 披露的偏差

| 偏差 | 是否在选项 L / P / A 内 | 是否放宽设计 | 是否记为偏差 | 判定 |
|---|---|---|---|---|
| allowlist FIX-1 行把路径放在 `paths` 而不是 `authorized_paths`（fixture L154–193） | 在选项 A 内：`paths` 是 phase-doc 步骤行的通用键（S7 行同样用 `paths`），`authorized_paths` 是给既有步骤追加路径用的（`scripts/kos_plan_check.py`:454–459、489–491）。FIX-1 本身就是一个新步骤 | 否：路径集合与 AUTH scope 镜像一致。行级 `authorization_ref` 不被 `kos_plan_check` 读取，只是注释；“测试只插入”“allowlist 只加一行”工具不强制，靠 §7.4 人工核对（我已核：0 行删除） | 是（EV:1143，以及该行的 `source` 字段） | 可接受；见 R2F1-06 |
| `kos_lease.py` 的 `record_unreadable` 经模块常量与 `kw.diag` 发出（KL:84–87、KL:541） | 在选项 L 内：token 为既有的 KOS3419（exit 2），[E1] R2S6-01 行点名可用 | 否。但这是有意绕开 S6 tool guard 的字面量等式（TL:756–757）：S6 guard 不再描述完整的 token 集合。新 guard TL:1049–1065 自称固定“完整集合”，但 `base_set` 还会原样转发 `kw.load_records_checked` 与 `interpret_extensions` 的诊断（KL:559–561、KL:573–575），这些 token 不在固定集合中 | 是（EV:1144） | 可接受；“完整集合”的说法不准确，见 R2F1-06 |
| 本地 3.13（E-2）、TMPDIR 为 tmpfs | — | — | 是（EV:1106–1109） | 照旧接受；overlay 下现已 277 项 OK |
| 会话在约 12:44 被平台中断 | — | — | 是（EV:1141–1142） | 我查到的远端事件只有 12:09:12、12:12:06、12:54:36、12:55:49 四次，没有半途写入 |

## 8. 测试、记录校验与托管 CI

| 项 | 结果 |
|---|---|
| 本地全量（我的副本，`python3 -B -m unittest discover`） | 3.10.21 / 3.12.14 / 3.13.5（TMPDIR 为 tmpfs）各 **Ran 277 tests, OK**；3.13 在 overlay `/tmp` 下 **277 OK**；`tests/test_h01_validation.sh` PASS |
| 新测试套到旧代码 | cleanup 24、lease 18、ledger_check 12 个失败或报错；plan_check OK（预期） |
| `kos_validate`（scratch 根，含 6 份 AUTH 与 10 份 Decision，`--as-of 2026-10-03T13:15:00+08:00`） | exit 0，只有 `KOS2006`（模板 Profile 中的 TODO） |
| `kos_ledger_check --consistency --accept-proposed` | exit 0，只有 info 级 `proposed_version_non_authoritative` |
| 托管：`9050a99` | run `37095599691`（12:09:30–12:10:53）：3.12 `111124757858`、3.10 `111124757664`（12:10:52 完成）、GitGuardian `111124756645`，全部 success |
| 托管：`9f9f56e`（最终 head） | run `37098098301`（12:54:42–12:55:33）：3.10 `111132050411`（日志 Python 3.10.21，**Ran 277 tests, OK**）、3.12 `111132050343`（3.12.14，**277 OK**）、GitGuardian `111132056999`；12:55:32 全绿，早于合并 12:55:49 |
| 托管：`6878b9a` push | run `37098162479`（12:55:51–12:56:42）：3.10 `111132231015`、3.12 `111132231146`，各 277 OK |
| 中间提交 | `c76b9af`…`609164c` 在 12:54:36 与 head 一次推送（push `45317361227`），只有最终 head 跑了 CI；§3.1 只要求最终 head 全绿，合规 |

## 9. 分支

**RES-16 的 T1 顺序：**
1. `9050a99` 全绿：12:10:52；
2. 谓词核对：12:12:02–04（执行方记录，AS:1939–1948）；
3. 删除：12:12:06，activity `45315443038` 为 `branch_deletion`，**before `bc4481d4e892ac0e0aba55e3f2dcfd7d90c0415d`**；
4. PR #25 `head_ref_deleted` `32381111841`：12:12:07；分支 GET 404（13:07 复查仍为 404）；
5. 写回：`609164c`，12:54:36 推送；
6. `9f9f56e` 全绿：12:55:32；
7. 合并：12:55:49。

顺序成立。T2：删除到写回进入 main 约 44 分钟，在 24 小时内。

| RES | 平台 | 台账（6878b9a） | 判定 |
|---|---|---|---|
| RES-16 `r2-s6-lease-helper` | 404 | released，`release_evidence` 观测时间 12:12:07；`pr_ref` 为 {25, `bc4481d…`, `c2280de…`, `#M-S1..S9`}（AS:348–370），与 pulls/25 一致；`9050a99` 中已补齐（删除前） | 一致 |
| RES-17 `r2-fix-1-e1-batch` | 200，`9f9f56e`，`protected: false`；创建事件 `45315309959` 12:09:12 | live，`platform_event` 12:09:12，baseline `c2280de`，`pr_ref` 为 {26, null, null, `#M-S1..S9`}（AS:371–383）。`9050a99` 中先登记为 `executor_clock` 11:56:38 且 `pr_ref` 为 null，`609164c` 在 PR 内更正（T0 规则为“PR 内写 number”，合规） | 一致；head / merge 留给 S7 补齐 |
| RES-1 clone | 存在；只有一个 worktree（`9f9f56e`，分支为 RES-17） | live | 一致 |
| RES-2..15 | 平台只剩 `main` 与 RES-17 两个 ref | released | 一致 |
| 未登记 | 无 | — | 无漂移 |

**BRANCH-DELETE AUTH：** 记录相对 `c2280de` 零 diff，仍为 `active` / `unconsumed`，到期 2026-12-31。`merge_authorizations` 含 `#M-S1..S9`。有界类别为 RES-9..17 共 9 行，不超过 15。分支保护与规则 GET 仍返回 403（私有仓库，免费计划），与 N-1 原文一致。

## 10. T3

- S6 的 T3 期限为 2026-10-03 23:06:43。FIX-1 在写回后做了 reconcile（12:51:53–12:52:04，RES-1..17 drift none，AS:1975–1978），随 12:55:49 的合并进入 main，**已满足**。
- F-6 的 19:06:43 兜底**不再相关**。
- 我的独立核对：平台 ref 与台账一致（第 9 节）。
- **新的 T3 期限：2026-10-04 12:55:49 +08:00**。若下一个 PR 可能赶不上，按 F-6 须在 **2026-10-04 08:55:49** 前开 record-only PR。

## 11. ID 登记与 open 计数

- **我的独立提取：** 21 个族共 **199 个 ID**，每族编号连续：
  - R2A 29、R2D-Q 14、R2D2-Q 14、R2D3-Q 8、R2D4-Q 5、CO-Q 5、O 5；
  - S0B-Q 8、R2S0b 8、R2S1 6、S1-Q 6、R2S2 7、S2-Q 7、R2S3 10、S3-Q 8；
  - R2S4 10、S4-Q 11、R2S5 10、S5-Q 9、R2S6 11、S6-Q 8。
- **与处置记录比对：** DS 自 L363 起的唯一 ID 也是 199 个，双向差集为空，没有 `open` 行。**open 0**，与 DS:840–845 一致。FIX-1 没有新增 ID。
- **码：** FIX-1 没有新码（`kos_workspace.py` 零 diff，`CODES` 共 92 个）。KOS3204–3211（lease）与 KOS3528–3532 都在码表中；`ops/contract-registry.md` 尚不存在，登记属 S7 的工作（[S6D] 第 4 节第 5 项），目前未登记，这是预期状态。
- **我的 S6 报告：** 已按原字节落库，sha256 `663c26df82eb20c2d88f66a56faa67aca7a958fda0c91e6148d2df408b4956c6`；review-index L346 记录了来源。

## 12. 设计放宽与环境

- **设计放宽：** 未发现新的放宽。偏差都是收窄或测试层面的处理。R2F1-03 是设计 D:478 的部分未落实（[E1] 只要求破坏性路径），不是新的放宽。
- **环境**（自我 S6 检查结束 2026-10-02 23:20 起算）：
  - `pip list --user`：3.10 / 3.12 为空，3.13 为 `mss 10.2.0`、`websockets 17.1`（归属维持 [1442] D-B）；
  - 没有新的 `.pyc`（`~/.local`、`/usr/lib/python3*`、`/usr/local/lib`），没有新的 dist-info；
  - root 写入：12:34 平台升级重装了 `/usr/local/bin/cursor-agent-store-fuse*`、`/etc/fuse.conf`；box 用户写入：12:34 `/opt/sand-managed/assignment.json`，以及 `/home/box/.cursor/projects` 下的会话文件（12:45）；
  - 以上与执行方清单（EV:1130–1137）一致，不归责执行方。
- **其他：** `/tmp/py3.10`、`/tmp/py3.12` 是 10-02 22:04 建的解释器 symlink（指向 `~/.local/bin`），已在 S6 证据中出现；我只是使用，没有修改。overlay 异常仍在：`/tmp` 下新目录 `st_dev` 为 39，新文件为 40；`/dev/shm` 为 49。

## 13. Findings

| ID | 严重度 | file:line | 内容 | 建议 |
|---|---|---|---|---|
| R2F1-01 | Minor | KC:829–857（只绑定 host / task_root）、KC:832、KC:635–637；[E1] L36；EV:1092；DS:855 | R2S5-02 中 `--trigger` / `--closeout` 没有绑定，也没有 fail-closed（只回显，见 `bound_parameters`）。[E1] 只允许 receipt schema 那部分改记已知限制，而绑定可以在不改 schema 的前提下实现（`pr_merge` 由分支已合并的证明给出，`assignment_close` / closeout 由 Assignment `lifecycle` 或 closeout Decision 给出）。carry 范围超出 [E1] 字面，且没有作为偏差记录。目前只因 `--apply` 禁令而不可达 | 处置时由 Human 二选一：(a) 作为已知限制追认，并把“trigger / closeout 绑定”列为解除 `--apply` 禁令的前置条件；(b) 在后续修复中实现：从记录推出 trigger，无法推出时 exit 2。在此之前 R2S5-02 保持部分完成，不算 resolved |
| R2F1-02 | Minor | KC:790–827（尤其 KC:814 `rev-list --branches HEAD --not --remotes`）、KC:85–87 | clone 守卫有三种绕过（本审 C1–C3，真实 git 复现）：(1) 上游已删分支但本地仍有过期 remote-tracking 引用，提交被当作已推送；(2) 只被本地 tag（或 notes 等其他 ref）引用的提交不在检查范围内；(3) 子模块的 `ignore = all` / `dirty` 设置隐藏子模块的修改、未跟踪文件和未推送提交。另外 git 继承 `GIT_DIR` 等环境变量 | 解除 `--apply` 禁令前修复：先 `fetch --prune` 或用 `ls-remote` 核对，失败时 `tool_unavailable`；未推送判定改为 `rev-list --all --not --remotes`（排除远端引用）或逐个 ref 检查；`status --ignore-submodules=none`，加 `submodule foreach --recursive` 做同样检查；运行 git 前清理 `GIT_*` 环境变量。加真实 git 的临时目录测试（不建 worktree） |
| R2F1-03 | Minor | KL:777–781（只在破坏性操作或给了 `--assignment-id` 时解析）、KL:536–580（`--project-root` / `--records-root` / `--profile` 由操作者提供，最简信封即可被接受）；D:478 | R2S6-01 有两处残余：(1) 不带 `--assignment-id` 时，持有 lease 的调用方可以对 base 设备执行 boot / install / test / shutdown（本审 L1），与 D:478“不启动用于测试”不符；(2) base 集合来自操作者选择的记录根，伪造的 Assignment 会让 base 设备被 erase（本审 L2）。这与 R2S5-02 属同一类问题。Profile 没有 base 字段这一已知限制本身可以接受 | 真实 adapter 禁令维持。接入真实 adapter 之前：所有非 read 操作都解析 base 集合，无法解析时 exit 2；记录根绑定到 Profile 或默认分支提交（比对 git blob），拒绝非规范来源的 Assignment。由 FIX-2 或接入 adapter 的那份 Decision 承接 |
| R2F1-04 | Minor | DS:855–856、DS:864；AS:1958–1960；EV:1146；[E1] L90（FIX-2 范围） | carried 项没有点名载体与 owner：R2S5-02 的 trigger / closeout / receipt、R2S5-04（需 schema）、R2F1-01/02/03 都写的是“后续 Decision”。按 [E1] §3，FIX-2 只覆盖 `kos_workspace.py` 与 `kos_plan_check.py`，S7 不能改代码或 schema，所以这些 `kos_cleanup.py`、`kos_lease.py` 与 schema 项目前没有任何可执行的承接方。守卫只有两项禁令 | 在 FIX-1 findings 处置中逐项写明载体（扩大 FIX-2 范围，或另立一份“禁令解除”Decision + AUTH）、owner（Orchestrator 起草，Human 确认）、目标步骤（S10 前），以及守卫（两项禁令持续有效，解除条件引用这些项）。S7 合同同时写为已知限制 |
| R2F1-05 | Note | KL:522–534、KL:838–845；`scripts/kos_workspace.py`:2116（KOS3204） | 时钟回拨与任何内部异常都映射为 `lease_file_invalid`。exit 2 与 JSON 合规，但诊断语义重载，运维无法区分是文件损坏、时钟回拨还是程序缺陷（只能靠消息文本）。专用码被 [E1] 有意排除（不改码表），但没有列入 FIX-2 | S7 合同写明这三种来源，以及 `message` 前缀约定；在 FIX-2 中评估专用的 exit-2 token（例如 lease 用的 `clock_skew` 变体或 `internal_error`），经 V-REG-1 登记 |
| R2F1-06 | Note | allowlist fixture L154–193；`scripts/kos_plan_check.py`:454–459、489–491；KL:84–87、KL:541、KL:559–561、KL:573–575；TL:756–757、TL:1049–1065 | 两处披露偏差都在选项范围内，也都不是放宽，但：(1) FIX-1 行的 `authorization_ref` 是不被工具读取的注释，“测试只插入”“只加一行”工具不强制；(2) 经常量发出 token 让 S6 guard 的字面量等式不再完整，新 guard 声称固定“完整集合”，却不覆盖 `base_set` 转发的 `load_records_checked` / `interpret_extensions` token | S7 合同注明 FIX-1 行的约束靠 §7.4 人工核对；S7 V-REG-1（或 FIX-2）把 guard 改为扫描实际发出的全部 token（`add`、`kw.diag`、转发的诊断），去掉“完整集合”的措辞 |
| R2F1-07 | Note | KC:899–900；AUTH scope (1)（[E1] L141）；[E1] L37；EV:1098 | B9 的代码修复（archive tag 只认 `refs/tags/archive/`）不在 AUTH scope (1) 的枚举中，依据是 [E1] §2 S5-Q-01 行的“测试揭示缺陷时只做 fail-closed 修复”（scope 前言“items of section 2”）。属于收窄，已在证据中披露，但没有作为范围解释写入 History | 在 S7 的 History 或 FIX-1 处置中写一句范围解释（S5-Q-01 行授权的 fail-closed 修复），今后同类修复在 PR 内注明依据条款 |
| R2F1-08 | Note | KLC:608–620 | R2S4-05 的抽取经 `kw._validator_module()` 调用冻结文件 `kos_validate.py` 的私有方法 `Validator._extract_record`，并设置私有属性 `profile`；每个历史提交都建一次临时目录与文件。符合 [E1]“只 import”，但对冻结文件的私有 API 形成隐式耦合 | 在 FIX-2 中把逐行抽取提到共享库的公开函数（FIX-2 本来就要处理 R2S4-05 的 KW 部分），并加一条 guard 测试锁住签名 |
| R2F1-09 | Note | — | S7 承接清单 | 见第 14 节 |

## 14. S7 前的条件与承接项

**S7 开始前（不阻塞开始，但 S7 合并前必须满足）：**
1. Human 按 M-03 处置 R2F1-01..09 与 Quality 的 FIX-1 findings；R2F1-01、R2F1-04 须写明载体、owner、目标步骤与守卫；open 计数为 199 + N，结果为 0（[E1] §1 (a)）。
2. 两项禁令持续有效：真实路径 `kos_cleanup --apply`（[E1] §6），以及真实 adapter / 真实 lease 操作（[S6D] G-2、phase doc L79）。
3. T3：**2026-10-04 12:55:49 +08:00** 前要有合并后的 reconcile 进入 main（F-6 兜底为 08:55:49）。

**承接项（S7 PR）：**
- 补记 FIX-1 的 check：`9050a99` run `37095599691`；`9f9f56e` run `37098098301`（jobs `111132050411` / `111132050343` / `111132056999`）；push run `37098162479`；squash `6878b9a`。
- RES-17 的 `pr_ref` 补为 {26, `9f9f56e405875c7bb40729739594257fd4903796`, `6878b9a13c1f84e9904044d059cd9473878ae7ef`, `#M-S1..S9`}（来源 pulls/26、activity `45315309959` / `45317361227`），按 T1 删除，before = `9f9f56e…`，24 小时内写回。
- `AUTH-KOS-WORKSPACE-001-R2-E1-FIX` 标为 `consumed`。
- `current_phase` 同步为 “FIX-1 已合并（PR #26，`6878b9a`）；S7 进行中”；S7 Entry 改为 “S6 与 FIX-1 已合并”。
- `ops/contract-registry.md` 登记 KOS3204–3211 与 KOS3528–3532（FIX-1 无新码），经 V-REG-1 双向核对。
- ops 合同写入已知限制：R2S5-02（trigger / closeout）、R2S5-04、R2S6-01 的 Profile 与非破坏性残余、R2S5-09 残余窗口、`--consistency` 不查 R1 行、R2S6-03/04/05、overlay 误报（R2S5-06），以及 R2F1-02/05/06。
- FIX-2 草案（S7 登记表完成后起草）：除 [E1] §3 已列的项外，提请 Human 决定是否纳入或另立载体承接 R2F1-01/02/03/05/08 与 R2S5-04。

## 15. Non-claims

- **身份：** 审阅者为 `KOS Architecture Reviewer`（agent id `fcb4dac4-3537-48b6-9d1b-1659f0fe9f9e`），独立于执行线（iOS开发大师 / Executor），受 DoubleShy0N 指派为 Architecture reviewer。如实披露：与执行线共享同一台主机（box）与同一 gh 账号 `shchnk1103`。本报告不自行认定独立性，是否满足 required-independent 由 Human 最终判定。
- **没做的事：** 未对任何真实路径运行 `kos_cleanup`（任何模式都没有）；`kos_lease` 只在临时 `--lease-root` 下配合 fake adapter 运行；真实 git 只在我自建的 `/dev/shm` 临时目录中使用，没有建 worktree。
- **只引用、未复做的执行方内容：** 74 个变异的完整运行（我只做了 8 个点状变异）、谓词核对时刻（12:12:02–04）、`--registration` 与 `--assignment-diff` 的输出、`fix1-work/` 下的日志。这些都未被当作我的结论。
- **未核实：** macOS 探针路径；执行方会话中断期间的本地状态（只能看到远端事件）。
- **授权：** 本报告不构成 Accept、merge、分支删除、禁令解除或任何授权。

## 16. 已授权 / 待授权 / Blocker

- **已授权（Human 2026-10-03 11:53 原话，AS:1906）：** [S6D] G-1..G-6 默认；[E1] 放置 (a)、选项 L / P / A、第 3 节默认；FIX-1 一个 PR，按 `#M-S1..S9` 合并；按 T1 删除 RES-16（before `bc4481d`）；合并时保留 FIX-1 分支。以上均已按文本执行，经本审核实。
- **持续有效的禁令：**
  - [E1] §6 / E-1 (ii)：不得对任何真实路径（含 RES-1）运行 `kos_cleanup --apply`。**本审结论：不能解除**（R2S5-02 部分完成，R2F1-02）。
  - [S6D] G-2 / [E1] §6：不做真实 adapter 或真实 lease 操作。**本审结论：维持**（R2F1-03）。
- **待授权：**
  - Human 对 R2F1-01..09（与 Quality 的 FIX-1 findings）的 M-03 处置，含 R2F1-01 的 (a) / (b) 选择与 R2F1-04 的载体；
  - S7 按 T1 删除 RES-17（现有 BRANCH-DELETE AUTH 覆盖，删除前补齐 `pr_ref`）；
  - FIX-2 Decision + AUTH 草案（S7 登记表完成后）；
  - 将来另签 `cleanup_task_resources` AUTH 并解除禁令（前置条件见第 4 节与 R2F1-01/02）。
- **Blocker：** 无。不阻塞 S7 开始；S7 合并须以第 14 节条件 1–3 为前提。
