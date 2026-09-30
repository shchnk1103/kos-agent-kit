# Plan: KOS-WORKSPACE-001 — 资源台账、环境租约与规划生命周期

> 本文件是被 Plan Approval Decision 以 path + SHA-256 + git blob 绑定的计划正文，**不含可变状态**
> （HD-7；ARCH-08、ARCH-16）。批准状态见引用本文件的 Decision；当前阶段状态只由 Assignment
> envelope `current_phase` 拥有。
>
> **Assignment:** [`KOS-WORKSPACE-001`](../assignments/KOS-WORKSPACE-001.md)
> **Design:** [`kos-workspace-001-resource-ledger-lease-planning.md`](kos-workspace-001-resource-ledger-lease-planning.md)
> **Revision:** Rev 3（substantive；见 Revision log）。已批准的 Rev 1 原字节逐字保存在
> [`kos-workspace-001-plan-rev1.md`](kos-workspace-001-plan-rev1.md)
> **Format:** 以提案中的 F-01 planning lifecycle 格式自用（dogfood）；F-01 尚未采用，本文件不因此获得任何权威

## Phase labels and placement

- 阶段标签使用 Human 指定的 `R1..R5`（rollout），代替 F-01 默认的 `P0..Pn`；HD-9 决定保留不改名；
- 消歧（HD-9；ARCH-15）：`R1..R5` 是本 plan 的局部阶段标签，**不是** KOS 2.2 合同 ID
  `R-01`–`R-08`，也**不是** review round。本 plan 与相关记录中阶段写作“阶段 R<n>”/“phase R<n>”，
  review 轮次写作“round <n>”（例如“R1 round 2 re-review”指阶段 R1 的第 2 轮 review）；
- F-01 默认路径 `docs/plans/<TASK-ID>/` 尚未采用，Kit 仓库现有结构无 `docs/plans/`，因此本
  plan 暂置于 `docs/design/`；phase doc 在对应阶段开始前以 `docs/design/kos-workspace-001-phase-R<n>.md`
  命名，除非 Plan Approval 另定。

## Authority rule for this plan

- `plan_only` 与 `source_change` 的定义见设计 F-01“词汇”。在新 Plan Approval 被接受且 R2 phase doc
  获批之前，Assignment `authorization_action` 仅为 `plan_only`；plan_only AUTH 含 exclusion
  `source_change`，不授权任何实现；
- 每个阶段开始前需要：一份 `accepted` Decision 批准该阶段 phase doc（`scope` 绑定 path + SHA-256 +
  git blob），以及 `decision_source` 指向该 Decision、绑定同一 digest 的阶段 AUTH；
- 被绑定文件 merge 后，squash commit 记入 Assignment History，不写回被绑定文件；
- 版本、merge、tag、Release、adopter 修改均不由本 plan 授权，各需独立授权。

## Revision rule（Q-04；内联，不依赖 proposed F-01）

- **substantive**：改变 scope、阶段 goal/deliverables/entry/exit、verification、environment、resources、
  reviewer 或授权边界；需要新的 `accepted` Plan Approval Decision（新 record ID，旧 Decision
  `superseded` 并加 S-03 banner）。无法判定时按 substantive；删除或放宽任一授权边界表述一律为
  substantive；
- **editorial**：不改变上述任何项。分类由 Executor 提出但不能自行定案：须附相对已批准 git blob 的
  diff，并由独立 reviewer 或 Human 事后确认；确认前，依赖本文件 digest 的绑定视为 `UNKNOWN`；
  确认后在 Plan Approval Decision 以 append-only 方式追加新的 path + SHA-256 + blob。

## Phases

### R1 — Design

| Field | Value |
|---|---|
| Goal | 形成可审阅、经独立 review 并按 finding 修订的 L-01 / L-02 / F-01 设计、Approach Decision、本 plan 与 Assignment 记录 |
| Deliverables | 设计文档；本 plan；Approach 与 Plan Approval Decision；Assignment 记录；两份 R1 独立 review 记录（`docs/reviews/`）；finding 处置记录（`docs/reviews/KOS-WORKSPACE-001-R1-disposition.md`）；R1 修订 docs PR；R1 round 2 re-review 记录 |
| Entry | Human 于 2026-09-29 要求起草并开 PR；基线 `37e8f11f6870b4592cd68426e5ef391c094502c6` |
| Exit（Q-14） | 全部满足：(1) Architecture 与 Quality 各有一份 R1 review 记录落库于 `docs/reviews/`，结论为 Pass、Pass with conditions 或 Bounded Pass with conditions；(2) 两份报告的每个 finding 与条件在处置记录中有 `fix` / `accept` / `tech_debt:<ID>` 处置，`accept` 绑定有权 risk owner 的 Decision；(3) 每个在 R1 修订中落实的 `fix` 经同一 lane 的 round 2 re-review 确认（记录落库于 `docs/reviews/`，结论不低于 Pass with conditions，且其条件不指向阶段 R1）；(4) 取代后的 Approach 与 Plan Approval Decision 为 `accepted`，并以 Human 明示会话确认的逐字记录为根（HD-6）；(5) R1 closeout 记入 Assignment History |
| Verification（Q-14） | Kit 根不是 adopter 根，`bash scripts/validate-kos.sh .` 按设计 exit 1，不作为判据。改用 scratch-root：复制 `templates/` 到临时目录；Assignment 放入 `docs/assignments/`，全部 `KOS-WORKSPACE-001-*` Decision 放入 `docs/decisions/`，AUTH 放入 `docs/authorizations/`；以固定 `KOS_AS_OF` 运行 `python3 scripts/kos_validate.py <scratch> --as-of <KOS_AS_OF> --format json`。期望：`structural_result: pass`，diagnostics 恰为模板自带的 `KOS2006`（无 KOS2219 / KOS2402 / KOS2437）；`bash scripts/validate-kos.sh <scratch>` 另含模板 H-01 占位导致的 `ValueError`（模板固有）。另需 `bash tests/run.sh` exit 0、`git diff --check` 通过、相对链接核对；结果与证据等级记入 evidence 或 Assignment History |
| Environment reservation | `env_policy: none`；`needs: []`；不使用设备、simulator 或端口 |
| Expected resources | box 上的 Kit clone（`kind: clone`）；各 docs PR 的远端分支（`kind: branch`，`release_trigger: pr_merge`）；见 Assignment Resource Ledger |
| Reviewer | Architecture lane：Grok Bot agent `KOS Architecture Reviewer`；Quality lane：Grok Bot agent `KOS Quality Reviewer`（Human 2026-09-29 22:41 Asia/Shanghai 指派） |

### R2 — Kit implementation

| Field | Value |
|---|---|
| Goal | 在 Kit 中实现被接受的合同子集 |
| Deliverables | `ops/workspace-resources.md`（L-01/L-02）与 `ops/planning-lifecycle.md`（F-01）；Assignment/Authorization/Handoff Snapshot 模板字段；plan / phase 模板；每个 `kos.*` 命名空间的 JSON Schema 与参考 evaluator；现行 validator 行为表；ID/命名空间与 trigger 词汇登记表；`kos-cleanup`、`kos-sim` lease 参考脚本（dry-run 默认、只读盘点；依赖与版本下限写明）；opt-in 检查脚本 `kos-ledger-check` 与 `kos-plan-check`（不改 validator 默认行为）；fixture tests；CHANGELOG `Unreleased` 条目；`v0.10.0` minor 候选说明 |
| Required phase-doc inputs | 处置记录中所有标为 carried-forward 的要求（R2-spec），包括 ARCH-06 schema/evaluator 计划、ARCH-07 validator 行为表与台账大小策略、ARCH-10 中性词汇、ARCH-13 一致性 evaluator、ARCH-15 登记表、ARCH-18 根确认规则的推广与否、ARCH-19 依赖下限、ARCH-20 ops 合同不带 adopter 数据、Q-02 V 行映射固化、Q-08 lease schema、Q-12 守卫判定与 V 行、Q-18 trigger 词汇表 |
| Entry | 取代后的 Approach 与 Plan Approval Decision 为 `accepted`；阶段 R1 已 closeout；R2 phase doc 由一份 `accepted` Decision 批准（绑定 path + SHA-256 + git blob）；`decision_source` 指向该 Decision 并绑定同一 digest 的 R2 AUTH |
| Exit（Q-02） | 设计 validation matrix 的每一行按其“Executor（R2）”列有对应 fixture/test 并通过（执行者均为 R2 交付的 opt-in 工具，不需要 validator advisory）；`bash tests/run.sh` 在本地与 hosted CI（`.github/workflows/tests.yml`）均通过；独立 Architecture 与 Quality review 结论为 Pass 或 Pass with conditions 且条件已处置；不改 `core/`、schema v1、validator 默认行为 |
| Verification | `bash tests/run.sh`；新增 fixture 套件；盘点“前后文件树不变”测试；`git diff --check`；链接检查；hosted CI 结果 |
| Environment reservation | `env_policy: none`；`kos-sim` 测试使用 fake adapter，不触碰真实 simulator |
| Expected resources | Kit worktree 与功能分支（`~/.kos-work/kos-agent-kit/KOS-WORKSPACE-001/`，若在 host 执行）；fixture 临时目录（`ephemeral`） |
| Reviewer | 独立 Architecture lane、独立 Quality lane |
| Separate authority | 版本选择、`VERSION`、merge、tag、GitHub Release 需要独立授权 |

### R3 / R4 — Adopter pilots（移出本 Assignment；HD-5；ARCH-09）

阶段 R3（Universe Keyboard L-01 / L-02 试点）与 R4（F-01 规划流程试点与 Active Work 精简）**不属于**
本 Kit Assignment 的阶段，也不是本 Assignment Exit 的条件。它们交由未来一份 Universe Keyboard
仓库内的 adopter Assignment，由其自己的 Authority、Upgrade Review、Environment Executor 与
reviewer 承担；Kit 侧不在 Universe Keyboard 仓库创建或修改任何内容。`R3` / `R4` 标签仅保留作交接
引用。

给该 adopter Assignment 的建议（non-binding；Q-14）：

| 项 | 建议 |
|---|---|
| Entry | R2 发布的 Kit 版本已被 Universe Keyboard Upgrade Review 选择 `Adopted`（仅新工作）；试点 Assignment 独立授权 |
| L-01 / L-02 Exit | 至少一个试点 Assignment 经 L-01 hard gate 关闭；cleanup 报告无越界删除；包含一次**故意**的 lease 冲突测试且冲突被正确拒绝 |
| F-01 Exit | 一个多阶段试点与一个 fast-path 试点完成；phase AUTH 与 digest 绑定一致；**每个** revision 都有 substantive/editorial 分类并经 reviewer 确认 |
| 证据回流 | 以 non-authoritative input 形式提供给本 Assignment 的阶段 R5 Decision，不作为本 Assignment 的 Gate 证据 |

### R5 — Evidence-driven tightening（Kit 侧）

| Field | Value |
|---|---|
| Goal | 依据 R2 结果与可获得的 adopter 回流证据，决定 Kit 侧是否收紧 |
| Deliverables | 候选：validator advisory 检查（`plan_ref` 指向 accepted Decision、台账 closeout）；schema minor 候选（`environment_lease` binding kind 等）及从 extension 迁到正式字段的双读与弃用路径；可选 PR/CI 检查 |
| Entry | 阶段 R2 已 closeout；独立 Decision；adopter 证据（若有）仅作 non-authoritative input |
| Exit | 每项收紧都有独立 `accepted` Decision 且已实施或明确拒绝；`required` 只能由 adopter 自己的 Upgrade Assignment 启用 |
| Verification | 对应 fixture 与 parity 测试 |
| Environment reservation | 按实施任务 |
| Expected resources | 按实施任务 |
| Reviewer | 独立 Architecture / Quality lane |

## Revision log

| Rev | Date | Trigger | Change | Affected phases | Approval ref | Supersedes |
|---|---|---|---|---|---|---|
| 1 | 2026-09-29 Asia/Shanghai | Human 要求为 2026-09-29 清理暴露的资源、环境与规划问题形成设计 | 初版计划。原字节见 [`kos-workspace-001-plan-rev1.md`](kos-workspace-001-plan-rev1.md)（git blob `514bfad9c95e4efb1c688f2659ea0751de46502b`，sha256 `4e138a6d0a8f2c7f6e66b382adf1f977aab06e5e900211d979c64ad4608e8118`；历史 commit `320cbadffc2721832e110444ced8b8811a053be1`，PR #10 head，不在 `main` 上） | R1–R5 | substantive — `PD-KOS-WORKSPACE-001-PLAN` | none |
| 2 | 2026-09-29 Asia/Shanghai | Approach 与 Plan Decision 已被接受 | 仅更新文首 status / Decision 链接与本表 Rev 1 的 Approval ref（git blob `a40ae9b99f639f88346bd615b4bbf87d9bd54f2d`，sha256 `20c3576695b4bba51de005bd5ae231ae669329ddccab380980755793f284faa9`；PR head `76a93d6e1b68bccf7bfd9bd996aee5a7ca5e1c2f`，squash 为 `main` `1d66d9922b6b7046b71bdf3a75556a5c3b43fd5e`）。由 Executor 分类，Quality R1 review 独立核对确认属 editorial | none | editorial | none |
| 3 | 2026-09-30 Asia/Shanghai | R1 独立 review 与 Human 决定 HD-1..HD-12（2026-09-30 09:10 Asia/Shanghai） | 去除状态头；内联 revision 规则；R1 Exit / Verification 可测化；R2 Entry / Exit 与 V 行执行者；R2 phase-doc 输入清单；R3/R4 移出本 Assignment 交 adopter；R5 限 Kit 侧；`R<n>` 消歧；phase doc 批准记录与绑定方式 | R1–R5 | substantive — `PD-KOS-WORKSPACE-001-PLAN-REV3`（批准状态见该 Decision） | Rev 1 / Rev 2 |
