# Changelog

本文件记录 Kit 的已发布版本和明确标为 Unreleased 的候选变更。项目内的事实与决定仍以项目自己的
Source of Truth 为准。

## Unreleased — Optional resource ledger, environment leases and planning lifecycle（`v0.10.0` 为候选名）

- KOS 现场迁移 kit 侧缺口 G1（`KOS-HOME-MIGRATION-001`，2026-12-15）：`kos_pm_poll.py` 新增
  `ack <report>` 子命令（`--reack` / `--no-lint-gate`），把终态报告按实测 SHA-256 幂等写入
  `<看板根>/REPORT_ACK.json`；看板根/任务根两根分离（报告须在任务根内、销账键相对任务根），
  复刻键盘仓版的首行终态校验（含 legacy 尾缀与 CJK 前缀）、lint 闸门、HASH-DRIFT 检测与
  `--reack` 重冻结；不做 objectives/工牌守卫与 suggest/records/lessons 副作用（差异见
  [`docs/design/kos-state-home-step2-ack.md`](docs/design/kos-state-home-step2-ack.md)）。

- KOS 现场迁移沙盒演练修正（`KOS-HOME-MIGRATION-001`，2026-12-15）：`kos_board.py lines` 缺省
  线位改为读 `<看板根>/PARALLEL_LIMIT.json` 的 `limit`（缺省/损坏回落 4，`--target` 仍可覆盖）；
  `kos_state_verify.py --home` 走共享的 `resolve_board_root` 归一（传现场根 `~/.kos` 与看板根
  `~/.kos/kanban` 结果一致，与此前文档描述对齐）。

- KOS 现场迁移 Step 2 前置（`KOS-HOME-MIGRATION-001`）：`kos_state_home.task_workspace()` 拆出
  「任务目录根」，`kos-board`/`kos-pm_poll` 的报告扫描改读任务根（看板搬走后报告不再「消失」）；
  `kos_q.py`、`kos_signals.py` 接入 `KOS_STATE_HOME`，`kos_suggest.py` 修正为归一到看板根；
  新增只补缺、不覆盖、不删除的 `scripts/kos_state_seed.py`，把旧现场 6 个运行态文件
  （`REPORT_ACK.json` / `PARALLEL_LIMIT.json` / `SUGGESTIONS.json` / `PRIORITY.md` /
  `QUEUE-LOG.md` / `RECORDS.json`）补齐到新现场并逐字节校验。写入方切换本身未做，
  切换前仍需键盘仓转发入口接入 `KOS_STATE_HOME`（见
  [`docs/design/kos-state-home-step2-prep.md`](docs/design/kos-state-home-step2-prep.md)）。

- 验证 worktree 在稳定目录创建并标记归属；`kos-cleanup verify-worktrees` 默认 dry-run 按任务、归属与过期时间盘点，
  `--apply` 经 Human 命名空间 Decision（2026-12-12，`ops/agent-execution.md`：`~/.kos-verify` 为台账外专属命名空间）
  自动回收匹配条目：删除前对标记仓库的 Profile 记录根（或显式 `--records-root`）做有界台账成员检查，
  命中 `kos.resource-ledger` 行（`ledger_member`）、记录读不出（`records_unreadable`）或无记录根可查的仓库一律转人工；
  无标记、他人标记、未过期的条目只列出原因。删除走 `kos_verify_worktree.py remove` 原语（含 ignored 文件探针、
  删除前的 marker 最终重读复核），不 force、不 prune。

- B04：`kos-cleanup --apply` 在删除前 re-lstat 身份复核匹配时，把检查结果与目标身份（`pre_delete_lstat` / `matched` / `(st_dev, st_ino)`）写入 receipt 行的 optional `identity_check` 字段（schema 与 evaluator 同步）；检查结果无法记录时拒绝该行（`record_unreadable`，退出 2）。最终身份检查到按名 unlink / rmdir 之间的有界残余窗口保持不变，已由测试固定（`B04IdentityWindowTests`）；记录检查时刻不等于删除是原子的，R2S5-09 决定继续接受该有记录的残余。见 [`docs/known-limitations-backlog.md`](docs/known-limitations-backlog.md) B04 与 [`ops/workspace-resources.md`](ops/workspace-resources.md) 第 3.1 / 3.2 / 七节。
- B22：`kos-plan-check --fast-path` 不再把套在别的围栏里的 `kos-record` 当成 docs-only（退出 0）。这类文件在 `docs_only_paths` 上改为 `record_unreadable`（退出 2）。Authorization / Decision / Gate 与 authority 前缀的拒绝不变；没有围栏的普通文档仍可走快路径。

> 候选的 minor 版本，尚未发布：`v0.10.0` 只是候选名，`VERSION` 仍为 `0.9.0`，不 tag、不 Release。条目来自 Assignment
> [`KOS-WORKSPACE-001`](docs/assignments/KOS-WORKSPACE-001.md) 阶段 R2（phase doc
> [`kos-workspace-001-phase-R2.md`](docs/design/kos-workspace-001-phase-R2.md)），全部 opt-in。

- 可选流程级补充 [`ops/ai-budget-governance.md`](ops/ai-budget-governance.md)：在已采用的编排合同上，为新 opt-in 工作提供派发前的风险分档、审阅复用、阶段调用上限和调用记录。默认不生效；不改变已冻结的 Decision、AUTH 或 phase doc，不替代既有 Architecture / Quality 门禁，也不是系统级强制预算控制。
- 可选 ops 合同 [`ops/task-workspace.md`](ops/task-workspace.md)（Task Workspace V0）：`docs/tasks/<TASK-ID>/` 下的 BRIEF（R-07 Handoff Snapshot 实例）与只追加 log，按 `HANDOFF` → `ACCEPT` 转移 writer，并给出六种情形的恢复核对。Git 同步式交接，不是 Source of Truth，不新增角色、生命周期、schema 或 Profile 字段；默认不生效，由项目 Upgrade Review 采用。来自 Assignment [`KOS-TASK-WORKSPACE-001`](docs/assignments/KOS-TASK-WORKSPACE-001.md) P1a。
- validator 语义修复：`closed` Assignment 的顶层 `authorization_refs` 可保留最后一份 `status: consumed`、`consumption_state: consumed` 的阶段 AUTH 作为历史指针，不再报 KOS2437（action、target、issuer 仍须一致）；其他 lifecycle 与 superseded / revoked / expired AUTH 不变。A-01 解析器 `scripts/kos_workspace.py` 不变，仍拒绝已消费的 AUTH；[`ops/planning-lifecycle.md`](ops/planning-lifecycle.md) 第三节加一句对应规则。来自 Assignment [`KOS-AUTHREF-CLOSED-001`](docs/assignments/KOS-AUTHREF-CLOSED-001.md) F1。
- Task Workspace V0 续接澄清（opt-in）：[`ops/task-workspace.md`](ops/task-workspace.md) 第三至八节澄清按 Task ID 定位与恢复、检查点内容与触发、`HANDOFF` 释放写权与 `ACCEPT` 获得写权的时点（Q-01）、以 log 推出的 `W` 为所有权唯一来源（Q-02）、Human 署名 `HANDOFF` 的异常接管，以及 `REVIEW` 的 `independence` 标注；只改规则文字，不改 schema、validator 或默认行为。
- 新增可选 ops 合同（proposed）：[`ops/workspace-resources.md`](ops/workspace-resources.md)（L-01 资源台账、`cleanup_task_resources`
  预授权清理、`delete_task_remote_branch` 已合并 PR head 分支删除、承载分支规则 T0–T5、L-02 环境租约）与
  [`ops/planning-lifecycle.md`](ops/planning-lifecycle.md)（F-01 规划生命周期）；以及合同标识、extension 命名空间、`KOS3xxx` 诊断码、
  action / exclusion / trigger 词汇的登记表 [`ops/contract-registry.md`](ops/contract-registry.md)。
- 新增 6 个 opt-in JSON Schema：`kos-resource-ledger-v1`、`kos-environment-reservation-v1`、`kos-environment-lease-v1`、
  `kos-lease-file-v1`、`kos-planning-v1`、`kos-workspace-reports-v1`。`kos.*` extension 的规范版本为 `1.0`；`1.0-proposed` 只是合同
  发布前试点记录的值，只能经 `--accept-proposed` 只读读取（info token `KOS3418`，`non_authoritative`），`kos-cleanup --apply` 不接受。
- 新增标准库参考工具：`kos-ledger-check`（[`scripts/kos_ledger_check.py`](scripts/kos_ledger_check.py)，台账只读检查）、
  `kos-plan-check`（[`scripts/kos_plan_check.py`](scripts/kos_plan_check.py)，规划检查与 `--assignment-diff`）、
  `kos-cleanup`（[`scripts/kos_cleanup.py`](scripts/kos_cleanup.py)，默认 dry-run，`--apply` 须有按 A-01 解析有效的 `cleanup_task_resources` AUTH）、
  `kos-sim` lease helper（[`scripts/kos_lease.py`](scripts/kos_lease.py)），共享库 [`scripts/kos_workspace.py`](scripts/kos_workspace.py)；
  均为参考实现，只在 fixture 与临时目录中验证。
- 模板：Assignment 模板加可选的 Environment reservation（L-02）、Resource Ledger（L-01）与 Planning（F-01）节；Authorization 模板加
  非 phase AUTH 形式（清理、分支删除、lease 绑定）；Handoff Snapshot 加台账指针与 lease 行；新增
  [`templates/docs/plans/_plan_template.md`](templates/docs/plans/_plan_template.md) 与
  [`templates/docs/plans/_phase_template.md`](templates/docs/plans/_phase_template.md)。
- CI：新增 `.github/workflows/tests.yml`（相对 `v0.9.0` 为新文件）：action 以 commit SHA 固定，含 `actions/setup-python`，在 Python 3.10 与 3.12 上运行。
- 已知限制与后续：以 FIX-2 合并后的已知限制表（[`ops/workspace-resources.md`](ops/workspace-resources.md) 第七节与
  [`ops/planning-lifecycle.md`](ops/planning-lifecycle.md) 第十一节）为准；逐项跟踪见非规范清单
  [`docs/known-limitations-backlog.md`](docs/known-limitations-backlog.md)。第七节导语已按 FIX-2 合并后的事实改写。
- W-DOC 承载分支规则集（Assignment [`KOS-WORKSPACE-002`](docs/assignments/KOS-WORKSPACE-002.md) 阶段 W-DOC S1，phase doc
  [`kos-workspace-002-phase-W-DOC.md`](docs/design/kos-workspace-002-phase-W-DOC.md)）：`kos-resource-ledger-v1` 加法修订，
  台账级新键 `carrier_rules`（`"t1-t5"` 缺省，即现行规则；或 `"w-doc-1"`）、`carrier_prefix`（只在 `w-doc-1` 下允许且必填）与
  `carrier_history`（只在 `w-doc-1` 下允许；每项是完整定稿项或 closeout 终止项）；`w-doc-1` 下 `pr_ref` 可以省略
  `number` / `head_sha` / `merge_commit`。没有这些键的台账（例如 KOS-WORKSPACE-001）行为不变。`kos-ledger-check` 新增
  `--derive-merged`、`--reconcile --query-prs`、`--repository`，`w-doc-1` 下的承载 PR 分页列举、`carrier_history` closeout 核对、
  T2（`branch_lingering`，KOS3126）/ T3、`--discover-prefix` 的 open PR 判定（`open_pr_head`，KOS3127，信息项）与 `--timeliness`
  事件 kind `branch_absent`；托管查询都是只读 GET，失败时 `hosting_observation_unavailable`（退出 2）。
  [`ops/workspace-resources.md`](ops/workspace-resources.md) 加 `w-doc-1` 规则（合并时删除 head、定稿随下一个工作 PR 或
  closeout、4 类例外名单），[`ops/kos-2.1-operational-maturity.md`](ops/kos-2.1-operational-maturity.md) 的非递归收尾扩展到分支行，
  [`ops/planning-lifecycle.md`](ops/planning-lifecycle.md) 的 AUTH 消费改为写在发生消费的同一 PR。**兼容：** 记录只有在 base 或同一
  PR 中的 schema、evaluator 与工具已经支持这些键时才能写入它们；旧 Kit 读取带这些键的记录时，`kos-plan-check` 与
  `kos-ledger-check` 报 KOS3403（`extension_schema_invalid`，fail-closed），`kos_validate` 本身不报。
  FIX1-Q-01 行的“已满足”指向 Assignment History 2026-10-08 的 R2F2-06 (1)，以及
  [`docs/reviews/KOS-WORKSPACE-001-R2-FIX-2-verification-quality.md`](docs/reviews/KOS-WORKSPACE-001-R2-FIX-2-verification-quality.md)
  第 2.2 节的 Quality 复跑。该来源仍受 `kos-cleanup --apply` 禁令约束。参考实现中 FIX-2 未修复、或只部分修复的项：
  - `kos-cleanup` 的 `--trigger` / `--closeout` 只回显，不从记录推出，也不 fail-closed；receipt 不记录 task root、trigger、closeout 与
    host（R2F1-01 / R2S5-02 剩余部分）；
  - clone 守卫不以 `ls-remote` 核对过期的 remote-tracking 引用，也不逐个子模块递归核对未推送提交（R2F1-02 未修部分）；
  - `kos-sim` 不带 `--assignment-id` 的 boot / shutdown / install / test 不解析 base 集合，记录根未绑定到默认分支提交（R2F1-03 未修部分）；
  - Project Profile 没有文件系统类型字段与 base 设备字段，只能用 CLI 参数收窄（R2S5-04；R2S6-01 的 Profile 部分）；
  - `tests/fixtures/kos_plan_r2_allowlist.json` 中 supplement 条目的改名未做（R2S4-04 改名）；
  - `kos-plan-check --fast-path` 遇到两份、嵌套、过深或过大的 authority 记录时，在 docs-only 路径上由退出 1 变为 `docs_only` 退出 0
    （R2F2-01，已知放宽）。
  对真实路径执行 `kos-cleanup --apply` 与任何真实 lease / adapter 操作，在这些前置条件满足并另行授权之前不应使用。
- 新增只读参考工具 `kos-inventory`（[`scripts/kos_inventory.py`](scripts/kos_inventory.py)）：对工作区给出 non-authoritative 的派生视图，包括 worktree（保留 `prunable` / `locked` 与原因）、本地分支与承载 PR、远端分支分类（`registered` / `open_pr_head` / `carrier_merged_not_deleted` / `default` / `unregistered`）、登记 locator 的深度 1 条目，以及一次 `kos-cleanup` dry-run 的 eligibility（永不 `--apply`）。git 只跑只读命令，托管查询只读 GET，失败时退出 2 且不输出部分报告。它不写文件，也不作为 reconcile、closeout 或清理门禁的输入。从 PR #53 抽出的工具与测试，不含当时未合入主线的阶段文档与授权收尾记录。
- Ledger archive：第一批已归档 RES-8..22。生效时刻 `2026-10-10T14:42:11+08:00`。生效后的 envelope 预算仍是 49152 字节，硬上限仍是 65536 字节。
- Upgrade impact：兼容的 minor 候选。新合同、schema 与工具只在 adopter 自己的 Upgrade Review / Upgrade Assignment 明确采用后生效；
  不自动迁移既有 adopter 或 Active Assignment；不改冻结 KOS 2.0 `core/`、`schemas/kos-record-v1.schema.json`、Project Profile schema、
  `scripts/kos_validate.py` / `scripts/validate-kos.sh` 的默认行为或 `required`；不新增 Assignment lifecycle 状态，不产生 Product、
  Quality、Gate、merge 或 Release 权威。extension 的规范版本为 `1.0`；`1.0-proposed`（合同发布前的试点记录）只在只读模式经 `--accept-proposed` 读取，工具报 info token `KOS3418`（退出 0）并标 `non_authoritative`，不能作为授权依据。

## 0.9.0 — Optional release evidence and review-scope hygiene

- 为 KOS 2.1 M-02 增加每个触发事件的一次性身份和非递归收尾规则，避免状态同步 PR 合并后为同一事件再次启动同步。
- 为可选 agent orchestration 增加编号 review round、正向验收/结论规则、精确工具与数据边界、预算检查点和显式扩围授权；预算耗尽或覆盖不全不能得出 Pass。
- 采用可选 `kos.release-evidence` v1.0：固定 candidate identity/context、claim coverage、freshness、delivery 与 final-validation 绑定，并提供独立 schema、标准库 evaluator、fixtures 和 adopter profile template。
- `kos.release-evidence` 仅在 adopter 自己的 Upgrade Review 选择 `Adopted` 后，对采用后的新工作生效；不自动迁移既有 Active Assignment，也不改变既有 record validator 或 Product/Quality/Release authority。Kit-side adoption decision 见 [`KOS-RELEASE-EVIDENCE-PORTABILITY-002 adoption`](docs/product-decisions/KOS-RELEASE-EVIDENCE-PORTABILITY-002-adoption.md)。
- Upgrade impact：兼容的 minor 版本。可选合同仅在 adopter 自己的 Upgrade Review 明确采用后生效；不自动迁移既有 adopter 或 Active Assignment，不改冻结 KOS 2.0 core、既有 record schema、现有 validator 或 `required`。

## 0.7.0 — Optional execution hygiene

- 新增可选 Agent 执行包与采用行为评估：指令/事实分离、阶段依赖、明确发布动作、渐进读取、验证复用。
- 修正 AGENTS/Assignment/Reading Map 模板；不改 core、schema 或 validator。
- Upgrade impact: compatible minor；项目显式采用后用于新任务，既有 Active Assignment 不自动迁移。
- Astra 提供审查动机，合同保持供应商中立。详见 `docs/assignments/KOS-EXECUTION-001.md`。


## 0.6.0 — Optional provider-neutral agent orchestration

### Added

- 可选 AI 编排合同 `ops/agent-orchestration.md`：能力等级 `C0/C1/C2/H` 与推理需求
  `E0–E3`、逻辑 review-lane 连续性、replacement/盲审权威分离、单写者 lease、可选
  Orchestration Plan 与 `governance_baseline`、跨 provider handoff packet、安全降级矩阵，
  以及 provider facts 与 routing policy 分离的指引（Codex 映射带日期来源，Grok Build
  保持 `UNKNOWN`）。不改冻结 `core/`，不加 schema/validator 强制。
- 采用项目可复制模板 `templates/docs/ORCHESTRATION_PLAN.md`。
- 设计、复审与实现记录：`docs/design/provider-neutral-agent-orchestration.md`、
  Assignment `KOS-AGENT-ORCH-001`、Architecture/Quality review 与 executor evidence。

### Upgrade impact

`v0.6.0` 是兼容的 `minor` 版本。发现此 Release 不等于已经采用新规则。

- 编排合同仅在项目自身 Upgrade Review 选择采用后生效；新 Assignment 可用采用默认，既有
  Active Assignment 保持 pinned，除非其自身 checkpointed opt-in migration 被授权。
- 本 Release 不改冻结 KOS 2.0 内核，不新增/不强 schema-minor，KOS 2.2 validator 行为不变。
- Grok Build 映射仍 `UNKNOWN`；采用项目在 provider evidence 到位并经授权 routing owner
  批准前，不得从 Grok adapter 启动 `C0/C1/C2` lane。
- 本 Release 不自动迁移任何采用项目，不改变既有 Product / Architecture / Quality 结论。

## 0.5.0 — KOS 2.2 operational reliability and H-01

### Added

- 可叠加的 KOS 2.2 运行可靠性包：不改冻结 KOS 2.0 内核。
- 版本化 JSON Project Profile 与 `kos-record` Envelope schema。
- 只读、确定性 validator：`advisory` / `required`、稳定诊断、显式 `KOS_AS_OF` 与 parity fixtures。
- Gate、Evidence、Authorization、Review Finding、Human Test Packet 与 Handoff Snapshot 模板。
- 渐进采用指南；校验通过只表示结构满足配置规则，不产生 Product、Quality、Gate、merge 或 Release 权威。
- KOS 2.1 可选 H-01：真人 / 真机 / 高成本环境证据的人工成本门。
- 不可变运行清单、命令副作用账本、证据就绪复核、单向状态机与作废账本。
- 内容无关 receipt、`HUMAN_OPERATED_EVIDENCE_RUN.md` / `HUMAN_OPERATED_EVIDENCE_MANIFEST.md` 模板与 Reading Maps 路由。

### Upgrade impact

`v0.5.0` 是兼容的 `minor` 版本。发现此 Release 不等于已经采用新规则。

- H-01 仅当项目把真人或昂贵环境步骤用于正式证据时才需要采用；采用后必须写入项目特有的载荷身份、命令副作用、隐私、清理与授权规则。它不自动批准新的人工轮次。
- KOS 2.2 Envelope / validator 默认 `advisory`。切到 `required` 必须由采用项目自己的 Upgrade Assignment 决定，即使本 Kit 版本仍是 minor。
- 本 Release 不自动迁移任何采用项目，不改变既有 Product / Architecture / Quality 结论。

## 0.4.0 — Optional third-party artifact supply-chain gate

### Added

- KOS 2.1 可选 G-01：预编译第三方二进制、原生插件和模型运行时的供应链 Gate；
- 可复制的 `SUPPLY_CHAIN_ARTIFACT_GATE.md` 模板与 Reading Maps 路由；
- 通用的来源、许可证/来源处置、可复现构建、目标产物、运行时激活、回滚和独立验证字段。

### Upgrade impact

`v0.4.0` 是兼容的 `minor` 版本。只有采用第三方预编译 artifact 的项目才需要复制模板并在其
Assignment 中启用 G-01；该 Gate 不改变既有项目事实，也不构成法律或发布批准。

## 0.3.0 — One-Link Bootstrap

### Added

- 顶层 `BOOTSTRAP.md`，将“在目标项目中只提供 Kit 地址”定义为受限初始化合同；
- Bootstrap Report 模板及启动事实、未知项和冲突的记录结构；
- 明确固定 Release、保护既有 Source of Truth、禁止默认外部写入和不自动接受 Gate 的边界。

### Upgrade impact

`v0.3.0` 是兼容的 `minor` 版本。项目可采用 One-Link Bootstrap；启用前不需要改变现有项目事实。

## 0.2.0 — Upgrade governance

### Added

- Project Profile 中的上游、采用版本、检查时间、升级负责人和通知策略字段；
- KOS 升级政策、项目升级状态页与升级决定记录模板；
- 只读上游 Release 检查脚本；
- 可选 GitHub Actions 周期性检查：发现更新时创建或复用目标项目中的升级复核 Issue；
- 变更分级与人类复核边界。

### Upgrade impact

采用本版本的项目必须填写新的 `kit_upgrade` Profile 字段，并建立 `docs/kos/UPGRADE_STATUS.md`。这是一项治理能力增强；是否接受某个上游版本仍由项目的指定 owner 决定。

## 0.1.0 — Initial portable kit

- KOS 2.0 可移植内核、KOS 2.1 运行卫生包、项目模板和结构校验。
