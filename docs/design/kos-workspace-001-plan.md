# Plan: KOS-WORKSPACE-001 — 资源台账、环境租约与规划生命周期

> **Plan status:** Approved — Rev 1 approved by Human Product Owner DoubleShy0N（Product Lead），`2026-09-29 22:27 Asia/Shanghai`；Plan Approval 不签发任何阶段 AUTH
>
> **Assignment:** [`KOS-WORKSPACE-001`](../assignments/KOS-WORKSPACE-001.md)（`acknowledged`）
> **Approach Decision:** [`PD-KOS-WORKSPACE-001-APPROACH`](../product-decisions/KOS-WORKSPACE-001-approach.md)（`accepted`）
> **Plan Approval Decision:** [`PD-KOS-WORKSPACE-001-PLAN`](../product-decisions/KOS-WORKSPACE-001-plan-approval.md)（`accepted`；绑定 Rev 1 sha256 `4e138a6d0a8f2c7f6e66b382adf1f977aab06e5e900211d979c64ad4608e8118` @ `320cbad`）
> **Current revision:** Rev 2（editorial；approved content = Rev 1）
> **Format:** 以提案中的 [F-01 planning lifecycle](kos-workspace-001-resource-ledger-lease-planning.md)（F-01 章节） 格式自用（dogfood）；F-01 尚未采用，本文件不因此获得任何权威

## Phase labels and placement

- 阶段标签使用 Human 指定的 `R1..R5`（rollout），代替 F-01 默认的 `P0..Pn`；它们是本 plan 的
  局部标签，不是 KOS 2.2 合同 ID `R-01`–`R-08`；
- F-01 默认路径 `docs/plans/<TASK-ID>/` 尚未采用，Kit 仓库现有结构无 `docs/plans/`，因此本
  plan 暂置于 `docs/design/`；phase doc 在对应阶段开始前按同一目录约定以
  `kos-workspace-001-phase-R<n>.md` 命名，除非 Plan Approval 另定。

## Authority rule for this plan

- Plan Approval 前，Assignment `authorization_action` 仅为 `plan_only`；任何预先签发的 AUTH 必须
  含 exclusion `source_change`；
- 每个阶段开始前需要：Human 批准的 phase doc，以及绑定该 phase doc 路径与 SHA-256 的 AUTH；
- 版本、merge、tag、Release、adopter 修改均不由本 plan 授权。

## Phases

### R1 — Design（当前）

| Field | Value |
|---|---|
| Goal | 形成可审阅的 L-01 / L-02 / F-01 设计、Approach Decision、本 plan 与 Assignment 记录 |
| Deliverables | 设计文档、Approach Decision（`proposed`）、本 plan（Rev 1）、Assignment（`assignment_pending`）、docs-only PR |
| Entry | Human 于 2026-09-29 要求起草并开 PR（不 merge）；基线 `37e8f11` |
| Exit | 独立 Architecture 与 Quality review 完成；Human 对 Approach Decision 与 Plan Approval 作出处置 |
| Verification | `bash scripts/validate-kos.sh <root>` 只读运行并如实记录输出；`git diff --check`；相对链接人工核对 |
| Environment reservation | `sim_policy: none`；不使用设备、simulator 或端口 |
| Expected resources | box 上的 Kit clone（`kind: clone`）；远端分支 `docs/kos-workspace-001-design`（`kind: branch`）；见 Assignment Resource Ledger |
| Reviewer | Architecture / Quality lane — `UNKNOWN`，待 Human 绑定独立 runtime |

### R2 — Kit implementation

| Field | Value |
|---|---|
| Goal | 在 Kit 中实现被接受的合同子集 |
| Deliverables | `ops/workspace-resources.md`（L-01/L-02）与 `ops/planning-lifecycle.md`（F-01）；Assignment/Authorization/Handoff Snapshot 模板字段；plan / phase 模板；`extensions` 字段约定（`kos.resource-ledger`、`kos.environment-reservation`、`kos.environment-lease`、`kos.planning`）；`kos-cleanup` 与 `kos-sim` lease 参考脚本（标准库、dry-run 默认、只读盘点）及 fixture tests；CHANGELOG `Unreleased` 条目；`v0.10.0` minor 候选说明 |
| Entry | Approach Decision `accepted`；Plan Approval `accepted`；R2 phase doc 经 Human 批准；绑定其 digest 的 AUTH |
| Exit | 设计 validation matrix 的每一行对应 fixture/test 并通过；`tests/run.sh` 通过；独立 Architecture/Quality review Pass；不改 `core/`、schema v1、validator 默认行为 |
| Verification | `bash tests/run.sh`；新增 fixture 套件；盘点“前后文件树不变”测试；`git diff --check`；链接检查 |
| Environment reservation | `sim_policy: none`；`kos-sim` 测试使用 fake adapter，不触碰真实 simulator |
| Expected resources | Kit worktree 与功能分支（`~/.kos-work/kos-agent-kit/KOS-WORKSPACE-001/`，若在 host 执行）；fixture 临时目录（`ephemeral`） |
| Reviewer | 独立 Architecture lane、独立 Quality lane |
| Separate authority | 版本选择、`VERSION`、merge、tag、GitHub Release 需要独立 AUTH |

### R3 — Universe Keyboard pilot adoption

| Field | Value |
|---|---|
| Goal | 在 Universe Keyboard 以 advisory 方式试点 L-01 / L-02，仅用于新 Assignment |
| Deliverables | Universe Keyboard 自己的 Upgrade Review 记录；项目 simulator adapter（Playbook）；首个试点 Assignment 的台账、Environment reservation 与 closeout 证据 |
| Entry | R2 发布的 Kit 版本已被 Universe Keyboard Upgrade Review 选择 `Adopted`（仅新工作）；试点 Assignment 独立授权 |
| Exit | 至少一个试点 Assignment 经 L-01 hard gate 关闭；cleanup 报告无越界删除；lease 无冲突或冲突被正确拒绝 |
| Verification | cleanup dry-run/apply 报告；lease 文件与 reclaim 记录；Human/Quality 复核 |
| Environment reservation | 试点任务：`clone-per-task`，`base_env_id` 由 Universe Keyboard 注册；Environment Executor 为 host 上执行的 agent |
| Expected resources | per-task `sim_clone`、DerivedData、result bundle、worktree（均登记） |
| Reviewer | Universe Keyboard Architecture & Knowledge Steward；Quality lane |

### R4 — Planning-flow pilot and Active Work slimming

| Field | Value |
|---|---|
| Goal | 在 Universe Keyboard 试点 F-01，并把 Active Work 精简为 plan/Assignment 链接 |
| Deliverables | 一个多阶段试点（plan、phase docs、Revision log）与一个 fast-path 试点；Active Work 精简方案（由 Universe Keyboard 自行决定） |
| Entry | Universe Keyboard Upgrade Review 采用 F-01（仅新工作）；试点 Assignment 授权 |
| Exit | 试点完成，phase AUTH 与 digest 绑定一致；revision 分类无争议或争议已处置 |
| Verification | 记录审阅；可选 advisory 检查草案 |
| Environment reservation | 按试点任务 |
| Expected resources | 按试点任务 |
| Reviewer | Universe Keyboard Architecture & Knowledge Steward；Human Product Lead 批准 phase docs |

### R5 — Evidence-driven tightening

| Field | Value |
|---|---|
| Goal | 依据 R3/R4 证据决定是否收紧 |
| Deliverables | 候选：validator advisory 检查（`plan_ref` 指向 accepted Decision、台账 closeout）；schema minor 候选（`simulator_lease` binding kind 等）；可选 PR/CI 检查 |
| Entry | R3/R4 证据与复盘；独立 Decision |
| Exit | 每项收紧都有独立 Decision；`required` 只能由 adopter 自己的 Upgrade Assignment 启用 |
| Verification | 对应 fixture 与 parity 测试 |
| Environment reservation | 按实施任务 |
| Expected resources | 按实施任务 |
| Reviewer | 独立 Architecture / Quality lane |

## Revision log

| Rev | Date | Trigger | Change | Affected phases | Approval ref | Supersedes |
|---|---|---|---|---|---|---|
| 1 | 2026-09-29 Asia/Shanghai | Human 要求为 2026-09-29 清理暴露的资源、环境与规划问题形成设计 | 初版计划 | R1–R5 | substantive — `PD-KOS-WORKSPACE-001-PLAN` accepted 2026-09-29 22:27 Asia/Shanghai（sha256 `4e138a6d…8118` @ `320cbad`） | none |
| 2 | 2026-09-29 Asia/Shanghai | Approach 与 Plan Decision 已被接受 | 仅更新文首 status / Decision 链接与本表 Rev 1 的 Approval ref；scope、阶段 goal/deliverables/entry/exit、verification、environment、resources、reviewer 与授权边界均未改变。R1 **未**标记完成：其 exit 要求的独立 Architecture / Quality review 尚未执行 | none | editorial — 记录即可 | none |
