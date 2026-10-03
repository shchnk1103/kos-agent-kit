# KOS-WORKSPACE-001 R2 E-1 合并修复：新 Decision 与新 AUTH（供 Human 逐字确认）

**摘要：** 1615 S5 findings 处置 E-1 (iii)（Human 2026-10-02 21:54 +08:00 确认，[H7]）要求在 S7 开始前起草一份合并修复的新 Decision + 新 AUTH，范围为 `scripts/kos_cleanup.py`、`scripts/kos_ledger_check.py` 及其测试。S6 两份复核又提出须进入同一批的 lease 项（R2S6-01、R2S6-02、S6-Q-02、S6-Q-03、S6-Q-01 的 M26），以及须裁定去向的 R2S6-06。按 Decision 2（S2 处置，不得再以补充条款扩大范围），本文件是**新 Decision + 新 AUTH**，不是对 `PD-KOS-WORKSPACE-001-PHASE-R2`、`AUTH-KOS-WORKSPACE-001-R2`、`AUTH-KOS-WORKSPACE-001-R2-BRANCH-DELETE`、phase doc 或 1442 / 1615 / 2205 文本的补充条款，这些文本都不改字节。本文件与 S6 findings 处置 `2026-10-02-2348-S6-findings-disposition.md`（下称 [S6D]）配套，但可分开确认。

**确认方式：** 回复中逐字写出“确认 E-1 合并修复 Decision 与 AUTH 原文 `2026-10-02-2348-E1-fix-Decision-AUTH.md`，sha256 `<本文件完整 sha256>`”。确认时间以聊天时间戳为准，记为 +08:00。不另写即按各节默认（放置 (a)；选项 L、P、A 纳入；第 3 节按默认）。任一项要改（包括去掉某个选项），直接写出修改后的原文，另出新版本重算 sha256；去掉选项时，第 2 节对应行、第 5 节 scope 中对应条款与 `artifact_bindings` 中对应文件一并删除。

**缩写：** [H7] = 1615 处置的 Human 确认（`2026-10-01-1615-S5-findings-disposition.md`，sha256 `afbf6b2dc563fc7bfc202fe73e5571cabf71050d6ad870cc62e8dcc50aca4318`）；[H6] = T5 处置的 Human 确认（`2026-10-02-2205-T5-S5-reconcile-overdue.md`，sha256 `aa48030ddab652a32d08c60b26d3c6a00a3af29106c42ffa7db66ce5c397d366`）；[H5] = 1442 处置的 Human 确认（`2026-10-01-1442-S4-findings-disposition.md`，sha256 `885c35dddb2d5a39df2a8e99abd81c8b84b6bb0b9a9f8c43cb5871f4955d92a6`）；A-S6 = `R2-S6-verification-architecture.md`（sha256 `663c26df82eb20c2d88f66a56faa67aca7a958fda0c91e6148d2df408b4956c6`）；Q-S6 = `R2-S6-verification-quality.md`（sha256 `1a9f8c6e9411fbbb32110006c4242992db04f0e06fd59a6fbd5ad6392b6d934e`）。文件 sha256 均取自 main `c2280de3ba399865e09aacfef35717f8d099ec26`。

---

## 0. 时限风险（先读）
- PR #25（S6）合并后的 T3 期限是 **2026-10-03 23:06:43 +08:00**。按 [H6] F-6，下一个 PR 若可能赶不上，须在 **2026-10-03 19:06:43 +08:00** 前开 record-only PR（`kos-workspace-001/r2-rec-2-<slug>`）。
- FIX-1（第 1 节默认）从开始到合并大约需要几个小时（修复、补测、变异重跑、两次推送与 CI）。**如果到 2026-10-03 约 18:30 +08:00 你还没有确认本文件，FIX-1 基本不可能在期限前合并，T3 大概率要由 F-6 的 record-only PR 保住。**
- 任何 merge（包括这个 record-only PR）都要求 §7.4 第 9 项 open 为 0，也就是要先确认 [S6D]。所以建议先确认 [S6D]，本文件可以稍后确认。
- 本 AUTH 的 `expires_at` 建议为 **2026-10-10T23:59:59+08:00**（第 5 节）；过期未用即作废，须重新签发。

## 1. 子步骤放置（Human 决定）
- **(a) 单独的修复子步骤 FIX-1，放在 S7 之前（默认，推荐）：**
  - 一个 PR、一个分支 `kos-workspace-001/r2-fix-1-e1-batch`（符合 phase doc §3.1 `r2-<s-id>-<slug>`），在第一个推送提交中登记为下一个 RES 行（T0，PR 内写 `pr_ref.number`）。
  - 合并后照例由两条 lane 做只读复核；S7 Entry 增加“FIX-1 已合并”，S7 合并前 FIX-1 的 finding 须按 M-03 处置完毕。
  - merge 依据：本 Decision 声明 FIX-1 是插在 S6 与 S7 之间的 R2 子步骤，按 `PD-KOS-WORKSPACE-001-PHASE-R2#M-S1..S9` 合并，§3.1 全部条件不变（含 §7.4 第 9 项 open 为 0）。这样 FIX-1 分支仍在 `AUTH-KOS-WORKSPACE-001-R2-BRANCH-DELETE` 的有界类别（前缀 `kos-workspace-001/r2-`）与 `merge_authorizations` 内，可由 S7 按 T1 删除，该 AUTH 不需改动。有界类别现有 8 行（RES-9..16），加 FIX-1、可能的 REC-2 与 S7–S9 后至多 13 行，不超过 15。
  - 分支处理：FIX-1 PR 按 T1 删除 RES-16（取代 phase doc S6 行“由 S7 删除”）；合并时保留 FIX-1 分支，由 S7 按 T1 删除。
  - 理由：S7 保持只改合同与登记表，代码修复单独接受两条 lane 的复核；S7 写入登记表和 ops 合同时，描述的是修复后的行为；`--apply` 禁令的解除路径（第 6 节）最早可以启动。代价是多一个 PR 与一轮复核（约半天），台账多一行。
  - 若改用新的合并条款（例如 `#M-FIX-1`）而不沿用 M-S1..S9：FIX-1 分支将不在分支删除 AUTH 的 `merge_authorizations` 内，删除需要你另行授权。不推荐。
- **(b) 并入 S7：** S7 的文件列加上本 AUTH 的文件，一个 PR 完成。优点是少一个 PR；缺点是代码修复与合同、登记表混在一个大 diff 里，V-REG-1 登记表与代码同时变动，任一代码 finding 都会挡住 S7 的文档部分。
- **(c) 推迟到 S9 之后、S10 之前：** 不耽误 S7–S9；但 `--apply` 禁令与真实 adapter 禁令要延续到 R2 收尾前，S7 的合同会先按带缺陷的现状写、之后再改，carried 项一直累积到 R-b。

## 2. 范围：逐项 finding 清单（默认全部纳入）
共同限定：每项修复只使用**既有**诊断码与 token（不新增、不改码表与退出码映射），一律 fail-closed；不删除、不弱化任何既有测试；测试只追加（或按表中所写移动 main guard）；不改 schema。某项若只能靠新码、schema 变更、改 `scripts/kos_workspace.py` 或改范围外文件才能修，**停止该项并报告**，该项保持 carried，不得变通。

**2.1 `scripts/kos_cleanup.py`、`tests/test_kos_cleanup.py`、`tests/fixtures/kos_cleanup_*.json`（1615 E-1 (iii) 原定范围）**

| ID | 问题 | 修法（限定） | 测试 |
|---|---|---|---|
| R2S5-01 | `clone` 行只过路径守卫即整树删除，不查 git 状态 | 删除 clone 前核对 git 状态（未提交、未跟踪、ignored、未推送提交、stash；设计对 clone 未作规定，这里只收窄、不放宽）；不干净时 `dirty_worktree` / `ignored_files_in_worktree`；git 探针失败为 `tool_unavailable`，绝不当作干净 | fake git runner 用例：脏 / 干净 / 探针失败 |
| R2S5-02 | `--task-root`、`--trigger`、`--closeout`、`--host` 由操作者传入，不绑定 AUTH，receipt 不记录 | 这些值须与经 A-01 解析出的 cleanup AUTH 及记录一致，不一致或无法解析时以既有 `authorization_*` / `record_unreadable` 退出 2；receipt 只用既有字段（如 `triggered_by`）记录。需要扩充 receipt schema 的部分不做，改记已知限制，carried 到后续 Decision | 每个参数的放宽 / 不一致用例 |
| S5-Q-01 | 19 个有意义的存活变异 | 补测试锁住 G3、G14、G16、G17、W3、W5、W6、W9、B3、B4、B6、B9、B10、D1、D4、D13、D14、D16、D19（优先 B6、B4、D16、G3、W5、W6、D1、D4）；测试揭示缺陷时只做使其 fail-closed 的修复 | 每个变异须被杀死，或写明等价理由 |
| S5-Q-02 | 分支删除前不重新核对检出状态 | `update-ref -d` 前再跑一次 `worktree list` 并核对 HEAD；只用 fake git runner（E-3，不建任何 worktree） | fake runner 中第二次 `worktree list` 出现检出的用例 |
| R2S5-04 | `--fstype-deny` 静默忽略 Profile 收窄 | 取 Profile 与命令行的并集，命令行只能收窄；Profile 无法读取时 fail-closed | 用例 |
| R2S5-09 | 身份比对后 `rmtree` 按路径打开，残余竞态 | 删除前紧邻处再次核对身份，在 Python 3.10 标准库可用范围内改为基于 fd 的遍历；残余窗口如实写入证据 | 用例（替换检测） |
| S5-Q-05 | fetch / 快照失败时 receipt 为 null | 在不改 schema 的前提下输出确定性的 exit 2 `tool_result`，明确写出“未产生 receipt”及原因；做不到则改记已知限制 | 用例 |
| S5-Q-06 | 文件 mode 100644 | 改为 100755 | tool guard 断言可执行 |
| S6-Q-04、R2S6-08 及 1615 补注 | overlay 主机上测试不封闭 | 只改测试：fixture 注入 `st_dev`，不依赖宿主文件系统；工具判定不放宽 | 在 overlay `/tmp` 与 tmpfs 下都通过 |

**2.2 `scripts/kos_ledger_check.py`、`tests/test_kos_ledger_check.py`、`tests/fixtures/kos_ledger_*.json`（1615 E-1 (iii) 原定范围）**

| ID | 问题 | 修法（限定） | 测试 |
|---|---|---|---|
| R2S4-01、S4-Q-02、S3-Q-02 剩余盲点（[H5] D-E） | `ls-tree` 相对 cwd；`--git-dir` 指子目录或 `--assignment-path` 全程不存在时 0 行、exit 0；`--branch` 子模式把 `None` 当作无行 | `ls-tree --full-tree`（或核对 `--git-dir` 为顶层，否则用法错误 64）；全程不存在时 `record_unreadable` exit 2；`None` 一律 unreadable | 子目录、全程缺路径、`--branch` 子模式 |
| S3-Q-04 代码部分（[H5] D-F） | 精确 403 时谓词 3 的原 token 被覆盖 | 在 klc 调用点把原 token 保留在 `observed`（如 `prior_token`）；**不改** `kos_workspace.py` 的 `evaluate_branch_delete_checked`；调用点做不到则停止 | protected + public + 403 用例 |
| S3-Q-06（[H5] D-F） | docstring 写 `--size` 有版本门槛 | 更正模块 docstring（L22） | — |
| S5-Q-08 | `--branch origin/<b>` 不带 `--branch-ref` 误报 `registered_late` | 由 remote-tracking 名推出本地 ref，或以用法错误 64 拒绝；不得误报 | 用例 |
| S6-Q-05 | 默认分支取本地 `main` | 默认改用 `<remote>/<default>`；本地默认分支与 remote-tracking 不一致时用法错误 64 | 本地落后用例 |
| R2S5-03 / S5-Q-03 / R2S6-07 的工具部分 | `--consistency` 不检查 `pr_merge` 分支行带 `pr_ref` | 缺 `pr_ref` 时报 `row_unresolved_field` | 用例 |
| R2S4-05（klc 部分） | git blob 的 fence 抽取另用正则，未闭合 / 多个 / 缺失时返回 `{}` | `ledger_rows_at` 的抽取改为 fail-closed：文件存在但 envelope 未闭合、多个或缺失时为 unreadable；优先 import 复用 `kos_validate.py` 的逐行抽取（只 import，不改该冻结文件） | 截断、多个、嵌套用例 |
| R2S4-06（klc 部分） | 无 git 或 `rev-list` 失败时 exit 1 | `--registration` 在此情况下除既有 `tool_unavailable` 外再报 `record_unreadable`（exit 2）；`KOS3517` 的退出码映射不改（见第 3 节） | PATH 无 git 的用例 |
| R2S4-09、S4-Q-07 | 测试在 `if __name__ == "__main__"`（L786）之后 | 只把 main guard 移到文件末尾，测试内容不变 | 直接执行文件时测试数等于 discovery |
| S4-Q-04 U8 | `LiveObserver.pull` 路径无断言 | 只补测试 | 用例 |

**2.3 选项 L（推荐纳入）：`scripts/kos_lease.py`、`tests/test_kos_lease.py`、`tests/fixtures/kos_lease_*.json`**

| ID | 问题 | 修法（限定） | 测试 |
|---|---|---|---|
| R2S6-01 | base 设备保护只看 `--base-env-id` | base 集合从记录解析（Assignment `kos.environment-reservation` 的 `base_env_id` 与 Profile，按 D:478–481），`--base-env-id` 只能增加；破坏性操作在 base 集合无法解析时以既有 exit-2 token（如 `record_unreadable`）fail-closed | 不传参数、记录缺失的用例 |
| R2S6-02、S6-Q-03 | 时钟回拨时未捕获 `RuntimeError`，exit 1、无 JSON；`hold` 不 release | now 早于 `acquired_at` / `heartbeat_at` 时输出确定性的 `lease_file_invalid`（exit 2，消息注明时钟回拨）；`execute` 兜底捕获内部错误，以既有 exit-2 token 输出 `tool_result`；`hold` 中出现时 release 或明确标记 stopped。专用的 lease 时钟码须改码表，不做 | 回拨用例（renew、accept-transfer、hold） |
| S6-Q-02 | 13 个有意义的存活变异 | 补测试锁住 A4、A5、A6、A7、A10、A11、R4、O5、O9、P1、P2、P4、X4；测试揭示缺陷时只做 fail-closed 修复 | 每个变异须被杀死或写明等价理由 |
| S6-Q-01 M26 | 读取 lease 文件时去掉 `O_NOFOLLOW` 的变异存活 | 补测试（指向别处、lease_id 一致的 symlink 须报 `lease_file_invalid`） | 用例 |

不纳入 L 时：这 5 项按 [S6D] G-2 备选写入 S7 的 ops 合同，作为已知限制；真实 adapter 禁令长期有效。R2S6-03、R2S6-05 的代码加固按 [S6D] G-6 默认不在本 AUTH 内。

**2.4 选项 P（推荐纳入）：`tests/test_kos_plan_check.py`，只追加测试**
- S4-Q-04 P4（supplement 的 step 过滤）与 P5（`new_file_prefixes` 只放行新增文件）：补测试；`scripts/kos_plan_check.py` **不改**。测试揭示缺陷时停止并报告（代码修复不在本 AUTH 内）。P5 关系到 human-seen 原文不被改动，值得锁住。

**2.5 选项 A（选 (a) 时推荐纳入）：`tests/fixtures/kos_plan_r2_allowlist.json`**
- 只新增一个 `FIX-1` step 行，镜像第 5 节 scope（路径、`current_phase` 与 Stage dependencies R2 行、新记录文件），标注本 AUTH id；其他行不改。这样 `--assignment-diff --step FIX-1 --supplement SUPP-1` 可以作为辅助证据；权威依据仍是 §7.4 人工核对（D-14 (a)）。不纳入 A 时，FIX-1 只做人工核对，并在记录中注明工具输出不可用。

## 3. R2S6-06 的裁定（5 个“归 S7”却涉及代码的项）

| ID | 内容 | 涉及文件 | 是否在本 AUTH 文件内 | 裁定（默认） | 备选 |
|---|---|---|---|---|---|
| R2S4-05 | `kos-record` fence 抽取与 `kos_validate` 不一致 | `scripts/kos_ledger_check.py`（`ledger_rows_at`）；`scripts/kos_workspace.py`（`KOS_RECORD_FENCE`、`record_envelope_text`，被 `kos_cleanup.py` 与 `kos_plan_check.py` 调用） | klc 部分是；KW 部分否 | klc 部分并入本 AUTH（2.2）；KW 共享函数改为 carried 到后续 Decision（FIX-2）；S7 合同如实写出现状 | 现在把 `scripts/kos_workspace.py` 限定加入本 AUTH（共享库变更，D-13 敏感，需更严复核） |
| R2S4-06 | 无 git / `rev-list` 失败时 KOS3517 退出 1 | `scripts/kos_workspace.py`（码表 `KOS3517` → `EXIT_BLOCKED`）；`scripts/kos_ledger_check.py`（`--registration`） | klc 部分是；码表否 | klc 部分并入本 AUTH（加报 `record_unreadable`）；`tool_unavailable` 退出码映射 carried 到 FIX-2，S7 登记表按现值登记并注明待裁定（改映射会影响 `kos_cleanup` 全部逐行探针） | 改码表映射，须先在 FIX-2 中评估全部调用点 |
| R2S4-09 | S4 追加的测试在 main guard 之后 | `tests/test_kos_ledger_check.py` | 是 | 并入本 AUTH（只移动 guard） | — |
| S4-Q-04 | 存活变异 P4、P5、U8 | P4 / P5：`scripts/kos_plan_check.py`、`tests/test_kos_plan_check.py`；U8：`scripts/kos_ledger_check.py`、`tests/test_kos_ledger_check.py` | U8 是；P4 / P5 否 | U8 并入（2.2）；P4 / P5 经选项 P 只追加测试（`tests/test_kos_plan_check.py` 明确加入） | 不加选项 P：P4 / P5 carried 到 FIX-2，S7 期间 §7.4 人工核对继续覆盖两个盲点 |
| S4-Q-07 | 新测试在 main guard 之后 | `tests/test_kos_ledger_check.py` | 是 | 并入本 AUTH（同 R2S4-09） | — |

**起草时另外核对出的同类项（不在 R2S6-06 的 5 项之内，但同样不能由 S7 执行）：**
- S3-Q-05、S5-Q-09（以及 S6 段同样的做法）：码表在 import 时改写、追加区在 `kos_workspace.py` main guard 之后。要改的是 `scripts/kos_workspace.py`。默认：S7 只做登记表与 V-REG-1 测试（测试在 import 后读码表，结果不受影响），代码部分 carried 到 FIX-2。
- R2S4-04 / S4-Q-03 的 carried 部分：supplement 改名、去掉重复的 human-seen 路径（`tests/fixtures/kos_plan_r2_allowlist.json`）、`authorization_ref` 的 A-01 解析（`scripts/kos_plan_check.py`）。默认：S7 合同写明术语与现状，fixture 与代码部分 carried 到 FIX-2（选项 A 只新增 FIX-1 行，不顺带改名）。
- **FIX-2：** 涉及 `scripts/kos_workspace.py`（共享库与码表）与 `scripts/kos_plan_check.py` 的修复，在 S7 登记表与 V-REG-1 完成后起草为另一份新 Decision + 新 AUTH，于 S10 之前交你确认；你不同意时改为 R-b 前写明的已知限制。

## 4. 新 Decision
- **record_id：** `PD-KOS-WORKSPACE-001-R2-E1-FIX`，`status: accepted`，`parent_refs` 为 `KOS-WORKSPACE-001` 与 `PD-KOS-WORKSPACE-001-PHASE-R2`。
- **决定：**
  1. 按 [H7] E-1 (iii)，为 E-1 修复批签发 `AUTH-KOS-WORKSPACE-001-R2-E1-FIX`，范围按本文件第 2 节（含选项 L、P、A）与第 5 节 scope。
  2. 放置按第 1 节 (a)：新增 R2 子步骤 **FIX-1**，位于 S6 与 S7 之间，一个 PR，分支 `kos-workspace-001/r2-fix-1-e1-batch`；按 `PD-KOS-WORKSPACE-001-PHASE-R2#M-S1..S9` 合并，§3.1 全部条件不变；行 `pr_ref.merge_authorization_ref` 写 `PD-KOS-WORKSPACE-001-PHASE-R2#M-S1..S9`。FIX-1 PR 按 T1 删除 RES-16；FIX-1 分支合并时保留，由 S7 按 T1 删除。S7 Entry 为“S6 与 FIX-1 已合并”。
  3. R2S6-06 与起草时核对出的同类项按第 3 节裁定；FIX-2 按第 3 节另行起草。
- **对既有文本的效果（各文本都不改字节）：**
  - 1615 E-1 (iii) 所说“执行载体和时机写在那份 AUTH 里”，即本文件；
  - [H5] D-E、D-F 的代码部分，以及 1615 第 2 节列入修复批的各项，由本 AUTH 承接；
  - phase doc §3.2 S6 行“由 S7 删除并写回”改由 FIX-1 执行；S7 行的 Entry 增加 FIX-1；
  - [S6D] 中“carried，待 [E1]”各项按第 2、3 节落定。
- **不覆盖：** `scripts/kos_workspace.py`、`scripts/kos_plan_check.py` 的代码、全部 `schemas/`、`kos_validate.py` 与其他冻结路径；E-1 (ii) 的 `--apply` 禁令与真实 adapter 禁令照旧（第 6 节）；不授权任何 revert、tag、Release、VERSION 或 adopter 变更。

## 5. 新 AUTH：`AUTH-KOS-WORKSPACE-001-R2-E1-FIX`
- **action：** `phase_execution`；**target：** `KOS-WORKSPACE-001`；**decision_source：** `PD-KOS-WORKSPACE-001-R2-E1-FIX`；**supersedes_ref：** `null`；**consumption_state：** `unconsumed`。
- **issuer_role：** `Human Product Owner DoubleShy0N acting as Product Lead`（逐字等于 Assignment `responsibilities.product_approver`）。
- **issued_at：** Human 确认本文件的聊天时间（+08:00）；**expires_at：** `2026-10-10T23:59:59+08:00`。
- **artifact_bindings（`kind: sha256`，取自 main `c2280de3ba399865e09aacfef35717f8d099ec26`；FIX-1 改动前字节须与之相同，否则本 AUTH 不适用，Executor 停止）：** 见下方 JSON。
- **记录形态**（字段与既有 R2 AUTH 相同；`issued_at` 在落库时填入确认时刻）：

```kos-record
{
  "schema_version": {"major": 1, "minor": 0},
  "record_id": "AUTH-KOS-WORKSPACE-001-R2-E1-FIX",
  "record_type": "authorization",
  "title": "KOS-WORKSPACE-001 R2 consolidated E-1 fix batch: sub-step FIX-1 scoped fixes of kos_cleanup, kos_ledger_check and kos_lease with appended tests (phase_execution)",
  "status": "active",
  "updated_at": "<Human confirmation time, +08:00>",
  "revalidation_triggers": ["scope_changed", "authority_revoked", "baseline_changed", "phase_doc_digest_changed", "independent_review_findings"],
  "parent_refs": ["KOS-WORKSPACE-001", "PD-KOS-WORKSPACE-001-R2-E1-FIX"],
  "authorization": {
    "action": "phase_execution",
    "target": "KOS-WORKSPACE-001",
    "artifact_bindings": [
      {"kind": "sha256", "identity": "docs/design/kos-workspace-001-phase-R2.md", "sha256": "7e46d4411e407a3ef381417129dc21daf7f91cd11fc837152df44c78cc395b55"},
      {"kind": "sha256", "identity": "scripts/kos_cleanup.py", "sha256": "ee9a35118f56b575e6385deeed6754e5190b48c3f277b9fa2f310dfd502aec79"},
      {"kind": "sha256", "identity": "tests/test_kos_cleanup.py", "sha256": "a20d068ce1b225ac300b69c5147dfb0734fb2139d9b5deb2f181e6a386896d3e"},
      {"kind": "sha256", "identity": "tests/fixtures/kos_cleanup_world.json", "sha256": "45041a0f0986646778bad52ed1f696e8e3e81112b378645b4dfdb9b2f9937faf"},
      {"kind": "sha256", "identity": "scripts/kos_ledger_check.py", "sha256": "75f891bb099b99581d0edd9aa06ccd5c1cd52e6754c012a070cc2dfb8aacaa01"},
      {"kind": "sha256", "identity": "tests/test_kos_ledger_check.py", "sha256": "4d2f2b8b1403e4e91e82a83b732c413f632c50599c521656b3f50cca10c6c4b2"},
      {"kind": "sha256", "identity": "tests/fixtures/kos_ledger_events.json", "sha256": "eaf216f3d0211b887980d849b2ee74598a3c6dbfaed6801c050c36ae25593fac"},
      {"kind": "sha256", "identity": "tests/fixtures/kos_ledger_observations.json", "sha256": "eb5290ddb756979cc39163ceb12e204066289f3a5d8cf6476f55a8564b3229af"},
      {"kind": "sha256", "identity": "tests/fixtures/kos_ledger_world.json", "sha256": "7b024837b7c918d9f21f69ca4ed5e0a7f1032a68dcef22355a9be853a230ab46"},
      {"kind": "sha256", "identity": "scripts/kos_lease.py", "sha256": "4357a3dfe5b58226f8680551eeebda3c84ed5e72ab06fdf148b1e6b7f5448e63"},
      {"kind": "sha256", "identity": "tests/test_kos_lease.py", "sha256": "db261a4135dfa2937b71600d1e9f1825ef8fcecb994d11bd67a82441e26b0eff"},
      {"kind": "sha256", "identity": "tests/fixtures/kos_lease_cases.json", "sha256": "3da596dc44cd809b2decdab27e909b7f3982958d74c7e8ea5df522777223b1b1"},
      {"kind": "sha256", "identity": "tests/test_kos_plan_check.py", "sha256": "6f0535352aa84429e445d620a58097861aa62bdcd6025a8d788ecb010ed402cf"},
      {"kind": "sha256", "identity": "tests/fixtures/kos_plan_r2_allowlist.json", "sha256": "b20596c61daed17ce324bc635307254149310a9afab9c677ffab81a5fb8e323c"}
    ],
    "scope": "KOS-WORKSPACE-001 phase R2 sub-step FIX-1 only (one PR, branch kos-workspace-001/r2-fix-1-e1-batch, inserted between S6 and S7 by PD-KOS-WORKSPACE-001-R2-E1-FIX), limited to the items of section 2 of the confirmed text, each failing closed with existing diagnostic codes and tokens only and with no schema, code-table or exit-code-mapping change: (1) scripts/kos_cleanup.py limited to R2S5-01, R2S5-02 (no receipt schema change), R2S5-04, R2S5-09, S5-Q-02, S5-Q-05 (no schema change) and file mode 100755 (S5-Q-06); (2) tests/test_kos_cleanup.py and tests/fixtures/kos_cleanup_*.json limited to appended tests and fixture entries for the S5-Q-01 surviving mutants G3 G14 G16 G17 W3 W5 W6 W9 B3 B4 B6 B9 B10 D1 D4 D13 D14 D16 D19, for (1) using the fake git runner only, and st_dev injection for host-filesystem independence (S6-Q-04, R2S6-08); (3) scripts/kos_ledger_check.py limited to R2S4-01 / S4-Q-02 / the remaining S3-Q-02 blind spot, the S3-Q-04 token preservation at the kos_ledger_check.py call site only, the S3-Q-06 docstring, S5-Q-08, S6-Q-05, the --consistency pr_ref check for pr_merge branch rows, fail-closed envelope extraction in ledger_rows_at (R2S4-05, this file only) and an added record_unreadable for --registration git failures (R2S4-06, this file only); (4) tests/test_kos_ledger_check.py and tests/fixtures/kos_ledger_*.json limited to appended tests for (3) and the LiveObserver.pull path (S4-Q-04 U8), and moving the existing main guard to the end of the test file (R2S4-09, S4-Q-07); (5) scripts/kos_lease.py limited to R2S6-01 and R2S6-02 / S6-Q-03, and tests/test_kos_lease.py and tests/fixtures/kos_lease_*.json limited to appended tests for those fixes, the S6-Q-02 surviving mutants A4 A5 A6 A7 A10 A11 R4 O5 O9 P1 P2 P4 X4 and M26 (S6-Q-01); (6) tests/test_kos_plan_check.py limited to appended tests for S4-Q-04 P4 and P5, scripts/kos_plan_check.py unchanged; (7) tests/fixtures/kos_plan_r2_allowlist.json limited to adding one FIX-1 step row that mirrors this scope, annotated with this authorization id; (8) the confirmed text verbatim, the new Decision and AUTH records of this change, the R2 records under the W allowance and SUPP-1 item 6, and for FIX-1 the envelope current_phase and the Stage dependencies R2 row; no existing test removed or weakened; no change to scripts/kos_workspace.py, scripts/kos_plan_check.py, scripts/kos_validate.py, schemas/, .github/, core/ or any other file; an item that needs anything beyond this is stopped and reported, not worked around; merge only under PD-KOS-WORKSPACE-001-PHASE-R2#M-S1..S9 as declared by PD-KOS-WORKSPACE-001-R2-E1-FIX after the section 7.4 open-finding count is 0",
    "exclusions": ["core_change", "record_schema_v1_change", "validator_default_change", "required_mode_enable", "adopter_change", "host_or_environment_action", "real_environment_operation", "cleanup_task_resources", "remote_branch_delete", "version_change", "merge", "tag", "release", "tool_or_runtime_install", "worktree", "registry_or_diagnostic_code_change", "shared_library_change", "workspace_schema_change", "other_deliverable_change"],
    "issuer_role": "Human Product Owner DoubleShy0N acting as Product Lead",
    "decision_source": "PD-KOS-WORKSPACE-001-R2-E1-FIX",
    "issued_at": "<Human confirmation time, +08:00>",
    "expires_at": "2026-10-10T23:59:59+08:00",
    "supersedes_ref": null,
    "consumption_state": "unconsumed"
  }
}
```

- **范围边界：** `merge` 与 `remote_branch_delete` 在 exclusions 中：FIX-1 PR 的 merge 由 `#M-S1..S9`（经本 Decision 声明）授权，RES-16 的删除由 `AUTH-KOS-WORKSPACE-001-R2-BRANCH-DELETE` 授权。`cleanup_task_resources` 与 `real_environment_operation` 在 exclusions 中：本 AUTH 不授权对任何真实路径运行 `kos_cleanup --apply`，也不授权任何真实 lease 操作。
- **消费：** 只用于一个 PR。FIX-1 squash-merge 后即用尽，在下一个记录 PR（S7 PR 或 `kos-workspace-001/r2-rec-<n>-<slug>`）中标 `consumed`。PR 中未完成的项如实列出，保持 carried，不得以本 AUTH 再开第二个 PR。到 `expires_at` 仍未合并即作废。
- **落库：** FIX-1 PR 的第一个提交中，把本文件逐字落到 `docs/product-decisions/human-seen/2026-10-02-2348-E1-fix-Decision-AUTH.md`，新建 Decision 记录 `docs/product-decisions/KOS-WORKSPACE-001-R2-E1-fix.md` 与 AUTH 记录 `docs/authorizations/KOS-WORKSPACE-001-R2-E1-fix.md`（字段与第 4、5 节一致），在 Assignment History 与 R2 evidence 中追加指针。按 W 限制**不**改 Assignment 顶层 `authorization_refs`；A-01 链为 Assignment History → 本 AUTH → `decision_source`。

## 6. 禁令与解除条件
- **E-1 (ii) `kos_cleanup --apply` 禁令：** FIX-1 合并后**仍然有效**。在你另行书面授权之前，不得对任何真实路径（含 RES-1）运行 `kos_cleanup --apply`，closeout 也不得依赖它；`--apply` 只在测试 fixture 临时目录中运行。你考虑解除时，建议至少满足：
  1. FIX-1 已合并，两条 lane 对 FIX-1 的只读复核结论 ≥ Pass with conditions，R2S5-01、R2S5-02、S5-Q-01、S5-Q-02 为 resolved，FIX-1 的 finding open 为 0；
  2. 变异证据带通过的未变异对照，S5-Q-01 的 19 个存活变异全部被杀死或写明等价理由；
  3. 另签一份 `cleanup_task_resources` AUTH，逐行点名要删的资源（RES-1 等）并绑定快照 digest；closeout 的执行方式（R2S5-06：非 root / overlay 主机上路径行会 fail-closed）先由你决定；
  4. 先对目标做 dry-run，输出附在记录中，再执行。
- **真实 adapter 禁令（[S6D] G-2）：** kos-sim 只用于 fake adapter 与临时 `--lease-root`，不写 `~/.kos/leases`。R2 不做任何真实 lease 操作（phase doc L79）；R2 之后若要接入真实 adapter，须 R2S6-01、R2S6-02 的修复已合并并经复核，并由另一份 Decision 授权。

## 7. FIX-1 的执行规则
- 不安装任何工具或运行时；不建 worktree（含 fixture 与临时目录，E-3，worktree 场景只用 fake git runner）；所有 Python 用 `python3 -B` 且设 `PYTHONDONTWRITEBYTECODE=1`；只用标准库，最低 Python 3.10；`swift-format` 不适用（无 Swift 代码）。不用 `git add -A`，只暂存点名路径。
- 本地测试：代码树放在可执行目录，`TMPDIR` 指向 tmpfs，日志首行打印 Python 版本与 `TMPDIR`；托管 3.10 / 3.12 + 本地 3.13 按 E-2 标明偏差。
- 变异测试：在 scratch 副本中进行，副本放在可执行目录；第一项先跑未变异对照，且必须通过；报告杀死率与存活清单；两份复核点名的每个存活变异须被杀死或写明等价理由。
- 环境清单按 [S6D] 第 2 节口径（自上一次检查结束起算，区分 root 与 box 用户写入，含 `/tmp` 下的 venv、`~/.cache/pip`、非 `.pyc` 写入与其他包管理器）。
- 分支与台账：FIX-1 分支在第一个推送提交中登记（T0），PR 内写 `pr_ref.number`；RES-16 按 [S6D] 第 4 节第 2 项补齐 `pr_ref` 后，于第一个推送提交全绿且 open 为 0 之后，按 T1 用 `git push origin --delete refs/heads/kos-workspace-001/r2-s6-lease-helper` 删除，核对 activity `before` = `bc4481d4e892ac0e0aba55e3f2dcfd7d90c0415d`，24 小时内写回；FIX-1 PR 覆盖 PR #25 合并后的 T3（期限 2026-10-03 23:06:43 +08:00），赶不上则按 F-6 开 record-only PR（第 0 节）。
- 合并：每次 merge 前满足 §3.1 全部条件；diff 只限第 5 节 scope；S2–S6 其余交付文件与冻结路径零 diff；`--assignment-diff --step FIX-1 --supplement SUPP-1`（选项 A）作辅助，以 §7.4 人工核对为准，两者不一致即停止；§7.4 第 9 项 open 为 0（199 + N 个 ID）。全部 check 绿后 squash-merge（`--match-head-commit <最终 head>`，不带 `--delete-branch`），**保留 FIX-1 分支**，由 S7 按 T1 删除。
- 合并后停在 S7 之前，请两位 reviewer 对 FIX-1 做只读复核；FIX-2 草案在 S7 登记表完成后起草。
