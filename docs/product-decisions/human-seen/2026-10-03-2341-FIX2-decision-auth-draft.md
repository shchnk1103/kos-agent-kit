# KOS-WORKSPACE-001 R2 FIX-2：新 Decision 与新 AUTH（草案，供 Human 逐字确认）

**摘要：** [F1D] G-3 把 FIX-1 后全部 carried 的代码项点名给 FIX-2，[S7R] (a)(b) 与 [S7D] G-1 又把 KOS3527、谓词 3 响应体和 `ops/` 合同 / 登记表的更正交给 FIX-2；[S8D] 按默认再把 S8 的模板与测试精度项交给 FIX-2。按 Decision 2（S2 处置，不得以补充条款扩大范围），本文件是**新 Decision + 新 AUTH**，不是对 `PD-KOS-WORKSPACE-001-PHASE-R2`、`AUTH-KOS-WORKSPACE-001-R2`、`AUTH-KOS-WORKSPACE-001-R2-BRANCH-DELETE`、`PD-KOS-WORKSPACE-001-R2-E1-FIX`、phase doc 或任何 human-seen 文本的补充条款，这些文本都不改字节。需要改 schema 或冻结路径的项、以及 D-7 项，不在本 AUTH 内，单列在第 3 节，各自需要你明示“是 / 否”。**本文件不解除任何禁令**（第 6 节）。文件名按起草写入时刻命名（与 [S8D] 同批）。

**确认方式：** 回复中逐字写出“确认 FIX-2 Decision 与 AUTH 原文 `<本文件名>`，sha256 `<本文件完整 sha256>`”，并对第 3 节 X-1、X-2、X-3 各写“是”或“否”。确认时间以聊天时间戳为准，记为 +08:00。不另写即按各节默认（放置 (a)；第 2 节全部纳入；第 3 节三项按“否”）。第 3 节任一项选“是”、或要改任一项：Orchestrator 出新版本（加入对应 scope 子句与 `artifact_bindings`），重算 sha256 后再请你确认，本版本作废。**前提：** [S8D] 须先按默认确认；[S8D] 若有改动，第 2.7 节按改动后的原文重出新版本。

**缩写：** [F1D] = FIX-1 findings 处置 `2026-10-03-1329-FIX1-findings-disposition.md`（sha256 `a1f7499ffdec53dbb1d8056032e1c697e8c11d584526f0653470161bb4a50697`，Human 确认 2026-10-03 14:43 +08:00）；[S7R] = S7 合并前裁定 `2026-10-03-1528-S7-premerge-rulings.md`（sha256 `d8d948232023ddf8ac213b73fdd0045a1dea15beaf5951de038e19c4c77b7e1c`，Human 确认 15:48 +08:00）；[S7D] = S7 findings 处置 `2026-10-03-1618-S7-findings-disposition.md`（sha256 `46c047e0048217cb0d1642a416709fb01053d6a92aff893e153957d21a6b8b19`，Human 确认 22:24 +08:00）；[S8D] = S8 findings 处置 `2026-10-03-2341-S8-findings-disposition.md`（sha256 `d0f5f914fa20f9c533b0cf75dda6c167dc3a16906ab464e1acf50b4d3922e28c`，**尚未确认**）；[S6D] = S6 findings 处置 `2026-10-02-2348-S6-findings-disposition.md`（sha256 `1345291cdbe97005f55dd358295aee0c5edb193cb64a44a423c3a90a6a5d13c5`）；[E1] = E-1 合并修复 Decision + AUTH `2026-10-02-2348-E1-fix-Decision-AUTH.md`（sha256 `71c9f486341d481666af677d40ce630c5303033fe08e3d0e3792724bf560b82c`）；[T5] = `2026-10-02-2205-T5-S5-reconcile-overdue.md`（sha256 `aa48030ddab652a32d08c60b26d3c6a00a3af29106c42ffa7db66ce5c397d366`）；FQ = `docs/reviews/KOS-WORKSPACE-001-R2-FIX-1-verification-quality.md`；KW / KPC / KC / KL / KLC = `scripts/kos_workspace.py` / `kos_plan_check.py` / `kos_cleanup.py` / `kos_lease.py` / `kos_ledger_check.py`；WR / CR / PL / TR = `ops/workspace-resources.md` / `ops/contract-registry.md` / `ops/planning-lifecycle.md` / `tests/test_kos_contract_registry.py`；AT0 / HS / TP / TS / TV = `templates/docs/assignments/_template.md` / `templates/docs/kos/HANDOFF_SNAPSHOT.md` / `tests/test_portable_ops_contracts.py` / `tests/test_kos_templates_scratch.py` / `tests/test_kos_vrow_coverage.py`。仓库文件的 sha256 均取自 main `e35d9fe371032006799a65fd8648a0bd3ffbf20f`（S9 不改这些文件）；[S8D] 的 sha256 取自 box 原件 `/workspace/kw001/human-seen/`。

---

## 0. 时限与先后（先读）
- FIX-2 在 **S9 合并之后、S10 开始之前**执行（[F1D] G-3、[S7D] G-3 的目标步骤）。S10 Entry 增加“FIX-2 已合并，且 FIX-2 的 finding 已按 M-03 处置（open 0）”。
- S9 合并后的 T3 期限为“S9 合并时刻 + 24h”。FIX-2 的工作量明显大于 FIX-1（五个脚本、八个测试文件、三份 `ops/` 合同，估计一整天以上）。**FIX-2 若可能赶不上该 T3，Orchestrator 须在期限前 4 小时开 F-6 record-only PR（`kos-workspace-001/r2-rec-<n>-<slug>`）保住期限**，不等 Human 的下一次确认。
- 任何 merge 都要求 §7.4 第 9 项 open 为 0（243 + N 个 ID，[S8D] 第 3 节）。
- 本 AUTH 的 `expires_at` 建议为 **2026-10-17T23:59:59+08:00**；过期未用即作废，须重新签发。
- 两项禁令在 FIX-2 前后都**持续有效**（第 6 节）。

## 1. 子步骤放置（Human 决定）
- **(a) S9 之后、S10 之前的单独子步骤 FIX-2（默认，推荐）：**
  - 一个 PR、一个分支 `kos-workspace-001/r2-fix-2-carried-batch`，在第一个推送提交中登记为 **RES-21**（T0，PR 内写 `pr_ref.number`；平台创建时刻至多一次更正，预先披露）。
  - merge 依据：本 Decision 声明 FIX-2 是插在 S9 与 S10 之间的 R2 子步骤，按 `PD-KOS-WORKSPACE-001-PHASE-R2#M-S1..S9` 合并，§3.1 全部条件不变。FIX-2 分支因此仍在 `AUTH-KOS-WORKSPACE-001-R2-BRANCH-DELETE` 的有界类别（前缀 `kos-workspace-001/r2-`）与 `merge_authorizations` 内，该 AUTH 不需改动。有界类别：RES-9..20 共 12 行，加 FIX-2 为 13 行，加可能的 record-only PR 至多 14 行，不超过 15。
  - 分支处理：FIX-2 PR 第一个推送提交全绿、open 为 0 之后，按 T1 删除 **RES-20（S9 分支）**（取代 phase doc §3.2 S9 行“由 S10 删除”）；FIX-2 分支合并时保留，由 S10 按 T1 删除并写回。§8.2 所说“删除最后一个覆盖行的记录 PR 中标 `consumed`”由此指 S10 删除 FIX-2 分支的那次（分支删除 AUTH 在 S10 标 `consumed`）。
  - 理由：S9 保持只做发布说明；FIX-2 的代码改动单独接受两条 lane 复核；R2 收尾（S10）时合同、登记表、模板与代码一致；禁令解除路径（第 6 节）在 R2 内具备代码前提。代价是多一个 PR 与一轮复核，S10 推迟约一天。
- **(b) S9 之前：** S9 等 FIX-2 合并。S8 的 T3（2026-10-04 23:10:08）几乎必然需要 F-6 record-only PR；不推荐。
- **(c) 拆成 FIX-2a（`ops/`、模板与只追加的测试）与 FIX-2b（代码）：** 每个 PR 的 diff 更小，但多一个 PR、一轮复核和一行台账；有界类别至多 15 行，余量为 0。仅在你希望先让文档部分落地时选择。

## 2. 范围：逐项清单（默认全部纳入）
**共同限定：**
- 每项修复一律 fail-closed，只收窄、不放宽；不删除、不弱化任何既有测试；测试只追加（第 2.7 节两处“只移动 main guard”与第 2.1 节码表重排明确例外）。
- 诊断码与 token：只用既有码，**唯一例外**为第 2.1 节的 KOS3527 与 KOS3517 两项退出码映射（不新增码、不复用、不改 token 字面）；任何码表变化在同一 PR 内同步 CR 与 TR，V-REG-1 / V-REG-2 双向差集为空。
- 不改 `schemas/`（含 `kos-resource-ledger-v1`、`kos-workspace-reports-v1`、`project-profile-v2`）、`scripts/kos_validate.py` 与其他冻结路径、`docs/design/`、`docs/project-adaptation.md`、`.github/`、`core/`。
- 测试揭示缺陷时，只做使其 fail-closed 的修复，并在证据中逐项写明（[F1D] G-4 的教训：本句即 scope 依据）。
- 某项若只能靠新码、schema 变更、改冻结路径或改范围外文件才能修，**停止该项并报告**，该项保持已知限制，不得变通。

**2.1 KW 与 `tests/test_kos_workspace_schemas.py`、`tests/fixtures/kos_workspace_cases.json`（[E1] §3 原定范围）**

| ID | 问题 | 修法（限定） | 测试 |
|---|---|---|---|
| R2S4-05 KW 部分、R2F1-08 | KW 的 `KOS_RECORD_FENCE` / `record_envelope_text` 用正则，与 `kos_validate` 对未闭合、多个、嵌套 fence 的处理不一致；KLC 调用冻结模块的私有函数 `_extract_record` | 在 KW 中提供与 `kos_validate` 逐行抽取等价的公开函数（KW 自己实现，`kos_validate.py` 不改），KW、KC、KPC、KLC 改用它；未闭合、多个或缺失时 unreadable | 截断、多个、嵌套用例；与 `kos_validate` 同输入同结果的对照测试；签名 guard 测试 |
| [S7R] (a) KOS3527 | `remote_head_unverifiable` 为死表项（退出 0，任何工具都不发出；`UNVERIFIABLE_EXIT0_EXCEPTIONS`） | **默认：保留码与 token，退出映射改为 2**，去掉 `UNVERIFIABLE_EXIT0_EXCEPTIONS` 例外；CR 第 2 节附注与表行同步。不删除（CR:61 规则“只追加，不复用、不改义”；删除见第 9 节） | 码表 / 登记表双向测试；“不发出”断言保留 |
| R2S4-06 KW 部分 | KOS3517 `tool_unavailable` 退出 1，探针或 git 不可用时是否应为 2 未定 | 先在证据中列出全部调用点（含 KC 的逐行探针）与改映射后的行为；**只有每个调用点仍 fail-closed、测试全部通过时**才改为 2，否则保持 1 并记为已知限制；CR 同步 | 每个调用点在 `tool_unavailable` 下的退出码用例 |
| S3-Q-05、S5-Q-09（及 S6 段同样做法） | 码表在 import 时由 main guard 之后的追加段改写 | 追加段并入码表正文，main guard 移到文件末尾；码与 token 的集合与退出码（除上两行）逐项不变 | V-REG-1 在重排前后同结果；“main guard 为最后一个顶层语句”的 guard 测试 |

**2.2 KPC 与 `tests/test_kos_plan_check.py`、`tests/fixtures/kos_plan_r2_allowlist.json`、`tests/fixtures/kos_plan_world.json`（[E1] §3 原定范围）**

| ID | 问题 | 修法（限定） | 测试 |
|---|---|---|---|
| R2S4-04 / S4-Q-03 | allowlist 以 AUTH ID 为键的 `supplements` 术语有误导（是步骤补充路径，不是补充授权）；`authorization_ref` 只查前缀，不经 A-01 解析；fixture 有重复 human-seen 路径 | 改名（键与字段名按 PL:144 的更正；旧名读取时以用法错误拒绝）、去重；`authorization_ref` 经 A-01 解析（存在、`active`、未过期，否则既有 `authorization_*` token，exit 2） | 改名、重复、无效 / 过期 ref 用例 |
| R2S5-08 工具侧 | `--assignment-diff` 把 AUTH 生命周期迁移（`consumed` / `superseded`）报为 `path_outside_allowlist` | 按 PL 第五节对 AUTH 文件做字段级核对（只允许 `status`、`updated_at`、`consumption_state`、镜像行与追加说明），其余仍报 | 合法迁移通过、越界改动仍报 |
| FIX1-Q-01 kpc 部分 | QP4c：supplement 项没有 `steps` 时变异后对所有步骤生效 | 补测试 | QP4c 被杀死 |
| allowlist FIX-2 行 | — | 只新增一个 `FIX-2` step 行，镜像第 5 节 scope，标注本 AUTH id | `--assignment-diff --step FIX-2 --supplement SUPP-1` 作辅助 |

**2.3 KC 与 `tests/test_kos_cleanup.py`、`tests/fixtures/kos_cleanup_world.json`（[F1D] G-3；`--apply` 禁令前置条件）**

| ID | 问题 | 修法（限定） | 测试 |
|---|---|---|---|
| R2F1-01 / R2S5-02 剩余部分 | `--trigger` / `--closeout` 只回显到 `bound_parameters` | 从记录推出：`pr_merge` 由分支已合并的证明（默认分支提交包含 / pulls GET 的已记录结果），`assignment_close` 由 Assignment `lifecycle` 或 closeout Decision；无法推出或不一致时以既有 `authorization_*` / `record_unreadable` exit 2。receipt 记录这些值需要 schema，**不做**（第 3 节 X-3） | 每个参数的缺失、不一致、无法推出用例 |
| R2F1-02 | clone 守卫的三种绕过与 `GIT_*` 继承 | 过期 remote-tracking：以 `ls-remote` 核对远端存在；只被 tag / notes 等引用的提交：`rev-list --all --not --remotes`；子模块：`--ignore-submodules=none` 并逐个子模块递归核对；KC 与 KLC 的 git 子进程清除 `GIT_*` 环境变量。只用 fake git runner（不建 worktree、不联网） | 三种绕过各一用例；`GIT_DIR` 注入用例 |
| FIX1-Q-01 cleanup 部分（9 个） | QG16b、QB4c、QD1b、QD16c、QMNT2、QDEL1、QR8、QH6、QQ5 存活（FQ §8） | 补测试锁住；QB4c（dry-run 计划把已检出分支报为 `would_release`）与 QH6（`--task-root` 前缀匹配即通过）若测试揭示缺陷，只做 fail-closed 修复 | 9 个全部被杀死或写明等价理由 |
| R2S5-04 | Profile 没有 fstype 字段 | **不在本 AUTH 内**（需 schema；第 3 节 X-1） | — |

**2.4 KL 与 `tests/test_kos_lease.py`、`tests/fixtures/kos_lease_cases.json`（[F1D] G-3；真实 adapter 禁令前置条件）**

| ID | 问题 | 修法（限定） | 测试 |
|---|---|---|---|
| R2F1-03 / FIX1-Q-04 | 不带 `--assignment-id` 时可对 base 设备做非破坏性操作；base 集合来自操作者选的记录根 | 所有非 read 操作都解析 base 集合，无法解析时 exit 2（既有 token）；记录根绑定到默认分支提交上的记录或 Profile 所在仓库，操作者指定的其他根以用法错误拒绝 | 不带 id、伪造最简 Assignment、根不一致用例 |
| FIX1-Q-01 lease 部分（6 个） | QL8、QL14、QL15、QL17、QP1b、QO5b 存活 | 补测试；**QL14、QL15**（记录加载出错或扩展有阻断诊断时仍调用 adapter）按“先判定、后调用”改为 fail-closed（adapter 不得被调用）；QL17（`erase_clone` / `delete_clone` 不触发 base 解析）同理 | 6 个全部被杀死；fake adapter 调用次数断言为 0 |
| R2F1-05 | `lease_file_invalid` 三种来源共用 token | **只做评估**：证据中写明三种来源的区分方式与新增专用 token 的利弊；默认不新增码（共同限定），保持 `message` 前缀约定 | — |
| R2F1-06 / FIX1-Q-03、S7-Q-02 | token 守卫自称“完整集合”却不覆盖经共享库转发的记录加载类 token；CR 称 kos-sim 转发 KOS3418，而 KL:572 已过滤 | 守卫改为按实际发出的 token 枚举，去掉“完整集合”措辞；CR:129、CR:170–171 改为 4 个转发 token（KOS3419、3401、3402、3403），TR:138–139 同步 | 守卫对转发 token 的覆盖用例 |
| R2S6-01 Profile 部分 | Profile 没有 base 设备字段 | **不在本 AUTH 内**（需 schema；第 3 节 X-1） | — |

**2.5 KLC 与 `tests/test_kos_ledger_check.py`、`tests/fixtures/kos_ledger_{events,observations,world}.json`**

| ID | 问题 | 修法（限定） | 测试 |
|---|---|---|---|
| FIX1-Q-07 / S7-Q-05 / S8-Q-02 工具侧（[F1D] G-5） | `--registration --branch` 只核“首提交已登记”，看不到 PR 内的 `created_at` / `created_at_source` 改写 | `--branch` 同时报告分支内改写，只报不拦：以 `kos-workspace-reports-v1` 已允许的字段与既有 token 输出；区分“PR 内一次 T0 更正（`executor_clock` → `platform_event`）”与其他改写；做不到不改 schema 时停止该项 | 一次更正、两次更正、反方向更正用例 |
| [S7R] (b) | 谓词 3 的响应体只存规范化 JSON 文本 | 在谓词 3 的 `observed` 中另加原始响应体字节的 sha256（`observed_values` 允许字符串键，无需改 schema）；取不到原始字节时写明原因，不伪造 | 有 / 无原始字节两种用例 |
| FIX1-Q-01 klc 部分（4 个） | QK12、QK14、QK15、QK19 存活 | 补测试；QK15（首提交 envelope 不可读时崩溃为 exit 1）若确为缺陷，改为 `record_unreadable` exit 2 | 4 个全部被杀死 |
| R2F1-02 KLC 部分、R2F1-08 | `GIT_*` 继承；私有函数调用 | 同 2.3、2.1 | 同上 |

**2.6 `ops/` 合同与 TR（[S7D] G-1；可选项单列）**
- WR 第 3.2 节补 clone 行的 git 状态守卫（含 2.3 的新守卫），第 6.3 节补 base 集合解析与失败语义（含 2.4 的改动）（R2S7-01）。
- WR:306 FIX1-Q-01 行：前置条件写明“清理工具相关的 9 个存活变异须已杀死（含 QB4c、QH6）方可解除 `--apply` 禁令；QL14、QL15 等 lease 项为解除真实 adapter 禁令的前置条件”，更正优先项描述（S7-Q-01）；FIX-2 合并后按实际结果更新该行。
- WR:305 `op` 绑定行承接方改为“已知限制（承接：R5）”（S7-Q-06）；WR:301 按第 3 节 X-1 的结果更正（R2S7-03）。
- WR 第七节已知限制表、CR 第 2 节附注与表行、PL 第十一节：按 FIX-2 的实际结果更新（已修的行改为 resolved 或删去并在附注写明，未修的保持并写明原因）。
- TR：补“合同 / 步骤”列断言与退出码严格匹配（S7-Q-03，R18 / R19 / R20 变异须被杀死）；随码表变化同步。
- PL：注明第九节命名规则推广的来源（[S6D] R2S6-10 / S6-Q-07；[S7D] G-4）。
- **可选（默认不纳入）：** R2S7-05，把 WR 第七节与 PL 第十一节改为 non-normative“参考实现状态”附录（默认留给 R5）。

**2.7 S8 项（[S8D] 按默认确认后才纳入）**

| ID | 修法（限定） | 文件 |
|---|---|---|
| R2S8-01 | AT0 的 L-01 骨架 `number` 改为整数占位，AT0:131 改为“`head_sha` / `merge_commit` 合并前为 `null`，`number` 在 PR 创建后填写”；TP 追加断言：三个骨架替换占位后经 `evaluate_environment_reservation` / `evaluate_resource_ledger` / `evaluate_planning` 无诊断 | AT0、TP |
| R2S8-02 / S8-Q-04 | TP 只把 main guard 移到文件末尾，测试内容不变；TV 追加一条对全部 `tests/test_*.py` 的检查：main guard 唯一且为最后一个顶层语句 | TP、TV |
| R2S8-03 (1) | TV 的 `has_tests` 限定为 `unittest.TestCase` 子类中的 `test_*` 方法；TV:122 的自测随之改写（这是对既有自测的修改，限此一处） | TV |
| S8-Q-01 | TV 追加断言：fixture 的步骤 → V-ID 映射与 phase doc 的步骤列逐项相等；不一致时停止并报告，**不改 fixture** | TV |
| S8-Q-07 | `referenced_ids` 的正则要求编号后紧跟边界，`V-CI-X` 不再产生伪 ID | TV |
| R2S8-04 (1) | HS:13 默认改为“lease 指针与持有数（明细见 lease 文件 / reservation）”，TP 追加断言；[S8D] 选择保留明细时改为在 WR:46 注明例外 | HS、TP（或 WR） |
| S8-Q-03 | TS 补参数化负向对照：supersedes（KOS2436）、`--as-of` 晚于 `expires_at`（KOS2293）、sha 占位（KOS2290），保留既有 issuer_role（KOS2437） | TS |

**2.8 记录：** 本文件原字节落库；新 Decision 与 AUTH 记录；W 与 SUPP-1 第 5、6 项允许的 R2 记录；envelope `current_phase` 与 Stage dependencies R2 行。

## 3. 单列项（不在本 AUTH 内；各需你明示“是 / 否”，未答视为“否”）
- **X-1（[S7D] G-2；含 R2S5-04 与 R2S6-01 的 Profile 部分）：给 `project-profile-v2` 加 base 设备字段与文件系统类型字段。**
  - 事实：`schemas/project-profile-v2.schema.json`（sha256 `59376b35e73feac0c3ae94eed99f64cb0209513696129adbd8ef54a7cbce80ee`）属冻结路径（相对 `d68d1d6`，R2 的每个 PR 都核对其零 diff），由冻结的 `kos_validate.py` 使用；任何字段变更都影响全部 adopter 的 Profile 校验，并涉及 `core_change` / `validator_default_change` 类排除项。
  - **选“是”：** Orchestrator 出新版本，scope 加该 schema（只加可选字段，不改既有字段与默认），binding 加该文件，Decision 写明对冻结路径的一次性解冻及其复核要求（两条 lane 都须核对对既有 Profile 零影响）；KC 读取 Profile fstype 收窄（R2S5-04），KL 从 Profile 读取 base 设备（R2S6-01）。
  - **选“否”（推荐）：** 两项保持已知限制，承接 R5。后果：R2S5-04 是 `--apply` 禁令的解除前置条件、R2S6-01 是真实 adapter 禁令的相关项，选“否”意味着这两项禁令在 R2 内**不能以“已修复”解除**，只能由你另行把它们接受为残余。
- **X-2（[S7D] G-3；D-7）：`docs/project-adaptation.md` 的最小澄清。**
  - 事实：该文件（sha256 `b1263ba864c150d38e32338ba85b1158f4605d63163aeddd0f6d9dbd14a8c56b`）第 39–41 行写“`kos.` 前缀保留给 Kit 可选合同（如 `kos.release-evidence`）”，把合同标识 `kos.release-evidence` 当作命名空间示例。
  - 拟改（只改括号内一处）：“`kos.` 前缀保留给 Kit 可选合同的命名空间（例如 `kos.resource-ledger`）；`kos.release-evidence` 是合同标识，不是命名空间示例”。具体措辞以你确认的原文为准。
  - **选“是”须逐字写明“确认 D-7：`docs/project-adaptation.md` 按 FIX-2 草案 X-2 原文修改”**；Orchestrator 出新版本把该文件加入 scope 与 binding。选“否”：保持 Residuals 待处理项，S10 / R-b 再议。S9 的 `README.md` 一行索引另需 D-7，与本项无关。
- **X-3（[F1D] G-3 第 1 条“receipt 记录若需 schema 则同时提请”）：receipt 记录 task_root / triggers / closeout / host。**
  - 事实：`kos-resource-ledger-v1` 的 `release_evidence` 为 `additionalProperties: false`，记录这些值须改 workspace schema（`workspace_schema_change`）。
  - **选“否”（推荐）：** 绑定照做（2.3，fail-closed），只是不进 receipt；保持已知限制。选“是”：出新版本，scope 加该 schema 的可选字段与 KC receipt 输出。

## 4. 新 Decision
- **record_id：** `PD-KOS-WORKSPACE-001-R2-FIX-2`，`status: accepted`，`parent_refs` 为 `KOS-WORKSPACE-001` 与 `PD-KOS-WORKSPACE-001-PHASE-R2`。
- **决定：**
  1. 按 [F1D] G-3、[S7R] (a)(b)、[S7D] G-1 与 [S8D] 第 1 节 G-1..G-4，为 FIX-2 签发 `AUTH-KOS-WORKSPACE-001-R2-FIX-2`，范围按本文件第 2 节与第 5 节 scope；第 3 节各项按你的“是 / 否”。
  2. 放置按第 1 节 (a)：新增 R2 子步骤 **FIX-2**，位于 S9 与 S10 之间，一个 PR，分支 `kos-workspace-001/r2-fix-2-carried-batch`；按 `PD-KOS-WORKSPACE-001-PHASE-R2#M-S1..S9` 合并，§3.1 全部条件不变；行 `pr_ref.merge_authorization_ref` 写 `PD-KOS-WORKSPACE-001-PHASE-R2#M-S1..S9`。FIX-2 PR 按 T1 删除 RES-20；FIX-2 分支合并时保留，由 S10 按 T1 删除。S10 Entry 为“S9 与 FIX-2 已合并，且 FIX-2 的 finding 已处置”。
- **对既有文本的效果（各文本都不改字节）：** [F1D] G-3 所说“FIX-2 的 Decision + AUTH”即本文件；[S7R] (a)(b)、[S7D] G-1、[S8D] G-1..G-4 中“FIX-2 承接”的各项由本 AUTH 承接；phase doc §3.2 S9 行“由 S10 删除并写回”改由 FIX-2 执行；S10 行的 Entry 增加 FIX-2；未纳入或停止的项保持已知限制，并在 FIX-2 证据与 WR 第七节中如实列出。
- **不覆盖：** 全部 `schemas/`、`kos_validate.py` 与其他冻结路径、`docs/design/`、`docs/project-adaptation.md`（除非 X-2 为“是”并出新版本）；两项禁令照旧（第 6 节）；不授权任何 revert、tag、Release、VERSION、adopter 变更或真实环境操作。

## 5. 新 AUTH：`AUTH-KOS-WORKSPACE-001-R2-FIX-2`
- **action：** `phase_execution`；**target：** `KOS-WORKSPACE-001`；**decision_source：** `PD-KOS-WORKSPACE-001-R2-FIX-2`；**supersedes_ref：** `null`；**consumption_state：** `unconsumed`。
- **issuer_role：** `Human Product Owner DoubleShy0N acting as Product Lead`（逐字等于 Assignment `responsibilities.product_approver`）。
- **issued_at：** Human 确认本文件的聊天时间（+08:00）；**expires_at：** `2026-10-17T23:59:59+08:00`。
- **artifact_bindings（`kind: sha256`，取自 main `e35d9fe371032006799a65fd8648a0bd3ffbf20f`，[S8D] 一项取自 box 原件、按落库路径写；FIX-2 改动前字节须与之相同，否则本 AUTH 不适用，Executor 停止）：** 见下方 JSON。
- **记录形态**（字段与既有 R2 AUTH 相同；`issued_at` / `updated_at` 在落库时填入确认时刻）：

```kos-record
{
  "schema_version": {"major": 1, "minor": 0},
  "record_id": "AUTH-KOS-WORKSPACE-001-R2-FIX-2",
  "record_type": "authorization",
  "title": "KOS-WORKSPACE-001 R2 sub-step FIX-2: carried fixes of the shared library, plan, cleanup, lease and ledger tools, ops contract and registry corrections, and S8 template / coverage-test precision items (phase_execution)",
  "status": "active",
  "updated_at": "<Human confirmation time, +08:00>",
  "revalidation_triggers": ["scope_changed", "authority_revoked", "baseline_changed", "phase_doc_digest_changed", "independent_review_findings"],
  "parent_refs": ["KOS-WORKSPACE-001", "PD-KOS-WORKSPACE-001-R2-FIX-2"],
  "authorization": {
    "action": "phase_execution",
    "target": "KOS-WORKSPACE-001",
    "artifact_bindings": [
      {"kind": "sha256", "identity": "docs/design/kos-workspace-001-phase-R2.md", "sha256": "7e46d4411e407a3ef381417129dc21daf7f91cd11fc837152df44c78cc395b55"},
      {"kind": "sha256", "identity": "scripts/kos_workspace.py", "sha256": "261d33d5a64a2b2a9c5e510db63da964e7def5f358982d7f059595a09091cfa7"},
      {"kind": "sha256", "identity": "tests/test_kos_workspace_schemas.py", "sha256": "eb5de28aed597398c2d3e98fdec0be7202714d43c157fcec667c1136e07514d1"},
      {"kind": "sha256", "identity": "tests/fixtures/kos_workspace_cases.json", "sha256": "3dc8035c3456679e94ac55752e10150184a7e0f428018d20d72b7e46e9a11b36"},
      {"kind": "sha256", "identity": "scripts/kos_plan_check.py", "sha256": "9456c235f3400f3cdbbb72a2d0882d71b16ce020bb222a6aa2d9cbfd90163d68"},
      {"kind": "sha256", "identity": "tests/test_kos_plan_check.py", "sha256": "31742282fd4bd82d01025ad6fd8ed1385d09169c40358a71a40b7a91ece1c6d2"},
      {"kind": "sha256", "identity": "tests/fixtures/kos_plan_r2_allowlist.json", "sha256": "6c53f9c7a2580d7f3483c4f9bba6f95a5be001fff7af138e4bb9402104fbb344"},
      {"kind": "sha256", "identity": "tests/fixtures/kos_plan_world.json", "sha256": "c0d124a130d46991375fedc4a8853b7dc276e9998b1ce8ba18a2e1998ff514af"},
      {"kind": "sha256", "identity": "scripts/kos_cleanup.py", "sha256": "5c756040a675f26127c0828f38c494ce913ff8e7ae7471deb34fde37c98e05a4"},
      {"kind": "sha256", "identity": "tests/test_kos_cleanup.py", "sha256": "949124b5d4da2bddd95907d16ac56c47b1c705163fe7d3af106d2b9c5607ff23"},
      {"kind": "sha256", "identity": "tests/fixtures/kos_cleanup_world.json", "sha256": "45041a0f0986646778bad52ed1f696e8e3e81112b378645b4dfdb9b2f9937faf"},
      {"kind": "sha256", "identity": "scripts/kos_lease.py", "sha256": "c011cb03b7acc7029b9ef4a0c2bf2e8e30660872331f875c6282077631bbc10f"},
      {"kind": "sha256", "identity": "tests/test_kos_lease.py", "sha256": "81615d9394ea8b30ffca1ca4e923031896340f909d995946cf3aa353be1de592"},
      {"kind": "sha256", "identity": "tests/fixtures/kos_lease_cases.json", "sha256": "3da596dc44cd809b2decdab27e909b7f3982958d74c7e8ea5df522777223b1b1"},
      {"kind": "sha256", "identity": "scripts/kos_ledger_check.py", "sha256": "067626bfe0493d3c4caebc02853dd84d39ec8f33d8a6427a62ca3c3e658324e7"},
      {"kind": "sha256", "identity": "tests/test_kos_ledger_check.py", "sha256": "dc5fbe8b66eea46b073764cafc7b6bec624ea0dcde77ddd96ffb745d8003c826"},
      {"kind": "sha256", "identity": "tests/fixtures/kos_ledger_events.json", "sha256": "eaf216f3d0211b887980d849b2ee74598a3c6dbfaed6801c050c36ae25593fac"},
      {"kind": "sha256", "identity": "tests/fixtures/kos_ledger_observations.json", "sha256": "eb5290ddb756979cc39163ceb12e204066289f3a5d8cf6476f55a8564b3229af"},
      {"kind": "sha256", "identity": "tests/fixtures/kos_ledger_world.json", "sha256": "7b024837b7c918d9f21f69ca4ed5e0a7f1032a68dcef22355a9be853a230ab46"},
      {"kind": "sha256", "identity": "ops/workspace-resources.md", "sha256": "bed68790f947ccb99e75f3ce6a45c82e4bf6b1646a34540a64fa320606ee8559"},
      {"kind": "sha256", "identity": "ops/contract-registry.md", "sha256": "28bcd5afffc8e8a2380a3b9cb7baacfd3cca0f0ab004fffc80f252c0015cd0f1"},
      {"kind": "sha256", "identity": "ops/planning-lifecycle.md", "sha256": "18c2a8317c2f3b2417033109046fb7db7abfa4a77b419327bc17abe98365a029"},
      {"kind": "sha256", "identity": "tests/test_kos_contract_registry.py", "sha256": "1bfcb6f55412943a3fc8ea4b86dead63209df51e5c920e0d2d5701d4162abc4a"},
      {"kind": "sha256", "identity": "templates/docs/assignments/_template.md", "sha256": "7cff5f52d9a6ff36382780dc5eb078d495798a6235ed8ff91e4183846ac9e960"},
      {"kind": "sha256", "identity": "templates/docs/kos/HANDOFF_SNAPSHOT.md", "sha256": "7c40e44cca6ec7bc407d7cc934d0ea95f36d9305ffd84c8ad9348d9265b85544"},
      {"kind": "sha256", "identity": "tests/test_portable_ops_contracts.py", "sha256": "1fc7645a71d2dc19d9dc104a9ac60069ddc80162cae92c8b514751cd84225115"},
      {"kind": "sha256", "identity": "tests/test_kos_vrow_coverage.py", "sha256": "ffa7dd06ea31bbf62e21af8b114c6bc60e25dc4a9fa4eda72f88c60c429fe675"},
      {"kind": "sha256", "identity": "tests/test_kos_templates_scratch.py", "sha256": "0fa43278174ad2e2096a00d5c98cd188abac18630067b470bee188c4249cc8bf"},
      {"kind": "sha256", "identity": "docs/product-decisions/human-seen/2026-10-03-2341-S8-findings-disposition.md", "sha256": "d0f5f914fa20f9c533b0cf75dda6c167dc3a16906ab464e1acf50b4d3922e28c"}
    ],
    "scope": "KOS-WORKSPACE-001 phase R2 sub-step FIX-2 only (one PR, branch kos-workspace-001/r2-fix-2-carried-batch, inserted between S9 and S10 by PD-KOS-WORKSPACE-001-R2-FIX-2), limited to the items of section 2 of the confirmed text, each failing closed, narrowing and never widening, with existing diagnostic codes and tokens only except the exit-code mappings of KOS3527 (to 2, code and token kept) and, only if every call site stays fail-closed, KOS3517, with no new code, no reused code, no token change and no schema change: (1) scripts/kos_workspace.py limited to a public line-by-line kos-record extraction function equivalent to kos_validate (R2S4-05 shared-library part, R2F1-08), the KOS3527 and KOS3517 mapping items, and folding the import-time code-table append sections into the table body with the main guard last (S3-Q-05, S5-Q-09), with tests/test_kos_workspace_schemas.py and tests/fixtures/kos_workspace_cases.json limited to appended tests; (2) scripts/kos_plan_check.py limited to R2S4-04 / S4-Q-03 (supplement renaming, de-duplication, A-01 resolution of authorization_ref) and the R2S5-08 field-level check of authorization lifecycle transitions, with tests/test_kos_plan_check.py limited to appended tests for these and the surviving mutant QP4c, tests/fixtures/kos_plan_world.json limited to appended cases, and tests/fixtures/kos_plan_r2_allowlist.json limited to the R2S4-04 renaming and de-duplication plus one added FIX-2 step row that mirrors this scope, annotated with this authorization id; (3) scripts/kos_cleanup.py limited to R2F1-01 / the remaining R2S5-02 trigger and closeout binding derived from records (no receipt schema change), the three R2F1-02 clone-guard bypasses and GIT_* environment scrubbing, and fail-closed fixes revealed by the tests for the FIX1-Q-01 surviving mutants QG16b QB4c QD1b QD16c QMNT2 QDEL1 QR8 QH6 QQ5, with tests/test_kos_cleanup.py and tests/fixtures/kos_cleanup_world.json limited to appended tests and fixture entries using the fake git runner only; (4) scripts/kos_lease.py limited to R2F1-03 / FIX1-Q-04 base-set resolution for every non-read operation with the record root bound to the default-branch records, deciding before any adapter call for QL14 QL15 QL17, the R2F1-05 evaluation without a new code, and the R2F1-06 / FIX1-Q-03 token guard, with tests/test_kos_lease.py and tests/fixtures/kos_lease_cases.json limited to appended tests for these and the surviving mutants QL8 QL14 QL15 QL17 QP1b QO5b; (5) scripts/kos_ledger_check.py limited to reporting in-branch created_at rewrites under --registration --branch without blocking (FIX1-Q-07, S7-Q-05, S8-Q-02) within the existing report schema, the raw response sha256 of predicate 3 in observed (S7 pre-merge ruling (b)), GIT_* scrubbing, the shared extraction function, and fail-closed fixes revealed by the tests for QK12 QK14 QK15 QK19, with tests/test_kos_ledger_check.py and tests/fixtures/kos_ledger_*.json limited to appended tests; (6) ops/workspace-resources.md, ops/contract-registry.md and ops/planning-lifecycle.md limited to the corrections of section 2.6 (R2S7-01, S7-Q-01, S7-Q-02, S7-Q-06, R2S7-03 per the X-1 answer, the R2S7-02 source note, and updating the known-limitation tables and registry rows to the merged behaviour), and tests/test_kos_contract_registry.py limited to the S7-Q-03 column and strict exit-code assertions and the registry changes of this scope; (7) only if the S8 findings disposition bound above is confirmed as written: templates/docs/assignments/_template.md limited to the R2S8-01 pr_ref.number placeholder and note, templates/docs/kos/HANDOFF_SNAPSHOT.md limited to the R2S8-04 (1) lease line, tests/test_portable_ops_contracts.py limited to moving the existing main guard to the end and appended assertions for R2S8-01 and R2S8-04, tests/test_kos_vrow_coverage.py limited to the R2S8-03 has_tests restriction with its one self-test, the S8-Q-01 step-mapping assertion, the S8-Q-07 regex boundary and an appended main-guard check over all tests/test_*.py (R2S8-02), and tests/test_kos_templates_scratch.py limited to appended parametrized negative controls (S8-Q-03); tests/fixtures/kos_workspace_vrows.json unchanged; (8) the confirmed text verbatim, the new Decision and AUTH records of this change, the R2 records under the W allowance and SUPP-1 items 5 and 6, and for FIX-2 the envelope current_phase and the Stage dependencies R2 row; no existing test removed or weakened; no change to schemas/, scripts/kos_validate.py or any frozen path, docs/design/, docs/project-adaptation.md, .github/, core/, CHANGELOG.md, README.md or any other file; an item that needs anything beyond this is stopped and reported, not worked around; merge only under PD-KOS-WORKSPACE-001-PHASE-R2#M-S1..S9 as declared by PD-KOS-WORKSPACE-001-R2-FIX-2 after the section 7.4 open-finding count is 0",
    "exclusions": ["core_change", "record_schema_v1_change", "validator_default_change", "required_mode_enable", "adopter_change", "host_or_environment_action", "real_environment_operation", "cleanup_task_resources", "remote_branch_delete", "version_change", "merge", "tag", "release", "tool_or_runtime_install", "worktree", "workspace_schema_change", "other_deliverable_change"],
    "issuer_role": "Human Product Owner DoubleShy0N acting as Product Lead",
    "decision_source": "PD-KOS-WORKSPACE-001-R2-FIX-2",
    "issued_at": "<Human confirmation time, +08:00>",
    "expires_at": "2026-10-17T23:59:59+08:00",
    "supersedes_ref": null,
    "consumption_state": "unconsumed"
  }
}
```

- **与 [E1] AUTH 的 exclusions 差异：** 去掉 `shared_library_change`（KW 在 scope 内）与 `registry_or_diagnostic_code_change`（只限 KOS3527 / KOS3517 两项退出码映射与 CR / TR 同步，由 scope 字符串约束）；其余 17 项相同。
- **范围边界：** `merge` 与 `remote_branch_delete` 在 exclusions 中：FIX-2 PR 的 merge 由 `#M-S1..S9`（经本 Decision 声明）授权，RES-20 的删除由 `AUTH-KOS-WORKSPACE-001-R2-BRANCH-DELETE` 授权。`cleanup_task_resources` 与 `real_environment_operation` 在 exclusions 中：本 AUTH 不授权对任何真实路径运行 `kos_cleanup --apply`，也不授权任何真实 lease 或 adapter 操作。
- **一次性消费：** 只用于一个 PR。FIX-2 squash-merge 后即用尽，在下一个记录 PR（S10 PR 或 `kos-workspace-001/r2-rec-<n>-<slug>`）中标 `consumed`。PR 中未完成或停止的项如实列出，保持已知限制，**不得以本 AUTH 再开第二个 PR**。到 `expires_at` 仍未合并即作废。
- **落库：** FIX-2 PR 的第一个提交中，把本文件逐字落到 `docs/product-decisions/human-seen/2026-10-03-2341-FIX2-decision-auth-draft.md`，新建 Decision 记录 `docs/product-decisions/KOS-WORKSPACE-001-R2-FIX-2.md` 与 AUTH 记录 `docs/authorizations/KOS-WORKSPACE-001-R2-FIX-2.md`（字段与第 4、5 节一致；`scripts/kos_validate.py` 对新记录通过），在 Assignment History 与 R2 evidence 中追加指针。按 W 限制**不**改 Assignment 顶层 `authorization_refs`；A-01 链为 Assignment History → 本 AUTH → `decision_source`。[S8D] 已在 S9 PR 中落库时，binding 中的路径指向该落库文件；S9 尚未落库时 FIX-2 第一个提交一并落库。

## 6. 禁令与解除条件（本 AUTH 不解除任何禁令）
- **`kos_cleanup --apply` 禁令（E-1 (ii)）：** FIX-2 合并后**仍然有效**。在你另行书面授权之前，不得对任何真实路径（含 RES-1）运行 `kos_cleanup --apply`，closeout 也不得依赖它；`--apply` 只在测试 fixture 临时目录中运行。你考虑解除时，须至少满足：
  1. FIX-2 已合并，两条 lane 对 FIX-2 的只读复核结论 ≥ Pass with conditions，FIX-2 的 finding open 为 0；
  2. FIX1-Q-01 清理工具相关的 9 个存活变异（QG16b、QB4c、QD1b、QD16c、QMNT2、QDEL1、QR8、QH6、QQ5）全部被杀死或写明等价理由，并由 Quality lane 复跑确认（带通过的未变异对照）；
  3. R2F1-01（trigger / closeout 绑定）与 R2F1-02（三种 clone 绕过、`GIT_*`）为 resolved；R2S5-04 为 resolved（需 X-1“是”）或由你明确接受为残余；
  4. WR 已写明 clone 行守卫与 base 集合语义（R2S7-01）；
  5. 另签一份 `cleanup_task_resources` AUTH，逐行点名要删的资源（RES-1 等）并绑定台账快照 digest；closeout 的执行方式（R2S5-06：非 root / overlay 主机上路径行会 fail-closed）先由你决定；
  6. 先对目标做 dry-run，输出附在记录中，再执行。
- **真实 lease / adapter 禁令（[S6D] G-2、phase doc L79）：** R2 内**不得解除**（phase doc 规定 R2 不做任何真实 lease 操作）。R2 之后若要接入真实 adapter，须：R2F1-03 / FIX1-Q-04 为 resolved；QL14、QL15、QL17 等 lease 存活变异已杀死（adapter 调用前判定）；R2S6-01 的 Profile 部分为 resolved（需 X-1“是”）或由你接受为残余；R2S6-03 / R2S6-05 按 [S6D] G-6 处置；并由另一份 Decision 授权。
- 两项禁令的状态与上述条件，FIX-2 PR 在 History 与 WR 第七节逐项写明（满足 / 未满足）。

## 7. 验证标准与 reviewer 步骤
- **合并前（Executor，最终 head，`dirty=0`）：**
  1. 全套测试：托管 3.10 / 3.12，本地 3.10 / 3.12 / 3.13（E-2 标明偏差），日志首行打印版本与 `TMPDIR`，第二行写 head 与 `dirty=0`；直接以脚本运行每个 `tests/test_*.py` 的测试数等于 discovery（R2S8-02 推广后的守卫）。
  2. 变异：scratch 副本在可执行目录，未变异对照先行且通过；第 2 节点名的 20 个 FIX1-Q-01 存活变异、S7-Q-03 的 R18–R20、R2S8-03 的 m13、S8-Q-01 的 V12 / V13 全部被杀死或写明等价理由；每个新守卫至少一个“放宽”变异被杀死；killed 须核对为与变异相关的断言。
  3. 码表：V-REG-1 / V-REG-2 双向差集为空；KOS3527 / KOS3517 的变化（若有）在 CR、TR 与证据中一致；`kos_validate` 对仓库 exit 0。
  4. 范围：diff 只限第 5 节 scope；其余文件（含 `CHANGELOG.md`、`README.md`、S1–S9 其余交付文件、`tests/fixtures/kos_workspace_vrows.json`）与冻结路径零 diff；`tests.yml` 仍按 SHA 固定；`--assignment-diff --step FIX-2 --supplement SUPP-1` 作辅助，以 §7.4 人工核对为准，两者不一致即停止。
  5. 台账：T3 reconcile（`--default-branch origin/main`）、`--consistency`、`--registration`；RES-20 删除与写回；RES-21 登记。
  6. 环境清单：自上一次检查结束起算到 FIX-2 merge 时刻，不截断，root 与 box 用户分列，apt / dpkg mtime 单列。
  7. 证据逐项列出：已修、停止（原因）、评估结论（R2F1-05、KOS3517）。
- **合并后（reviewer 步骤）：** 停在 S10 之前，请 Architecture 与 Quality 两条 lane 对 FIX-2 做只读复核（只用 GET 与自建 scratch 副本；独立复跑测试与变异；核对第 6 节各条件的满足情况、KW 共享库变更对 KC / KPC / KLC / KL 全部调用点的影响、码表映射变化）。两份报告的 finding 按 M-03 处置（open 0）后 S10 才能开始；两份报告在 S10 PR 中逐字节落库。

## 8. FIX-2 的执行规则
- 不安装任何工具或运行时；不建 worktree（worktree 场景只用 fake git runner）；所有 Python 用 `python3 -B` 且设 `PYTHONDONTWRITEBYTECODE=1`；只用标准库，最低 Python 3.10。不用 `git add -A`，只暂存点名路径；`updated_at` 不晚于提交时刻。
- 每个提交单独推送并有 CI，或在 History 中**预先**声明合并推送；“复跑记录在 box”这类句子写在复跑之后（[S8D] 第 2 节）。
- 批准卡片：只在对确切动作发生真实拦截之后，以该次拦截的理由原文重试（S8-ORC-01）。
- 分支与台账：FIX-2 分支在第一个推送提交中登记为 RES-21；RES-20 在 FIX-2 第一个推送提交全绿、open 为 0 之后按 T1 用 `git push origin --delete refs/heads/<S9 分支>` 删除（不带 force），核对 activity `before` = S9 PR 最终 head、删除后 404，24 小时内写回；`pr_ref` 来源只用早于该提交的平台 GET 原文。
- 合并：全部 check 绿且 open 为 0 后 squash-merge（`--match-head-commit <最终 head>`，不带 `--delete-branch`），**保留 FIX-2 分支**，merge 命令输出保存；合并后停在 S10 之前。

## 9. 起草时未能定论、需你知悉的点
- **KOS3527 的“删除”与 CR 规则冲突：** [S7R] (a) 允许“改为 exit 2 或删除”，但 CR:61 规定“码与 token 一一对应，只追加，不复用、不改义”。默认取“改为 exit 2、保留码号”；它仍改变了退出码，是否算“改义”由你判断。若你要求删除，须同时声明对 CR 该条规则的一次性例外。
- **KOS3517 的映射**是否改动取决于 FIX-2 中的调用点评估；本文件只授权“评估，并在全部调用点仍 fail-closed 时改为 2”。
- **R2S4-04 的具体新名称**以 PL:144 与 S4 审阅原文为准；本文件不预先写死字段名。
- **X-1 是冻结路径**：选“是”会在 R2 内第一次改动冻结 schema，复核负担与对 adopter 的影响都显著；推荐“否”，代价是 `--apply` 禁令在 R2 内无法以“全部已修”为由解除。
- **工作量与 T3：** 若 FIX-2 一个 PR 内无法完成全部项，停止的项如实列出并保持已知限制，不得以本 AUTH 开第二个 PR；需要时另立 FIX-3（新 Decision + AUTH）。
