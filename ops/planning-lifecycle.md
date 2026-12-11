# 可选运行合同：规划生命周期（F-01）

> **Status:** Optional ops contract（proposed）；R2 参考实现，opt-in，不新增 Assignment lifecycle 状态，不改变 `core/`、schema v1
> 或 validator 默认行为。采用由 adopter 自己的 Upgrade Assignment 决定
>
> **Schema:** [`schemas/kos-planning-v1.schema.json`](../schemas/kos-planning-v1.schema.json)（Assignment 与 Profile 的
> `extensions["kos.planning"]`）
>
> **Reference tool:** [`scripts/kos_plan_check.py`](../scripts/kos_plan_check.py)（`--lifecycle`、`--fast-path`、`--assignment-diff`）
>
> **Registry:** 词汇、诊断码与 trigger 见 [`contract-registry.md`](contract-registry.md)

本合同规定 Assignment 如何从讨论走到分阶段执行，以及每个阶段需要什么权威记录。它不授权任何动作；每个动作仍需按 A-01
解析有效的 Authorization。

## 一、词汇

- **`plan_only`**：一个 `authorization_action` / Authorization `action` 值。它只授权规划生命周期内的文档工作（设计、plan、
  phase doc 草案、Decision 与 review 记录的起草和更正），不授权任何 `source_change`、阶段执行、host / 环境动作、清理、merge、
  tag 或 Release。它是普通 A-01 Authorization：`target` = Assignment ID，`issuer_role` 逐字等于 Assignment
  `responsibilities.product_approver`，`decision_source` 解析到 `accepted` Decision；
- **`source_change`**：exclusion token，指对可执行代码、脚本、schema、validator、测试 fixture、`core/`、ops 合同、记录模板或
  CI 配置的任何修改。此类修改须由另行批准的 phase AUTH 或 Decision 明确授权；
- **`phase_execution`**：阶段执行 AUTH 的 action；在 `plan_only` AUTH 中作为 exclusion 使用（兼用 token，见登记表第 3.3 节）；
- Plan Approval 之前，Assignment `authorization_action` 只能是 `plan_only`，且此前签发的任何 AUTH 必须含 exclusion `source_change`
  （`pre_approval_action_not_plan_only`、`source_change_exclusion_missing`）。

## 二、阶段

| 阶段 | 产出 | 授权规则 |
|---|---|---|
| Discuss | intake 记录或 Proposed work package（W-01），以及 Approach Decision（`proposed`） | 仅 `plan_only` |
| Plan | plan：阶段 `P0..Pn`，每阶段含 goal、deliverables、可测 entry / exit、verification、environment reservation（L-02）、expected resources（L-01 预登记）、reviewer 与 verdict 映射（第 4.3 节）；以及 Revision log | 仅 `plan_only` |
| Plan Approval | 一份 `accepted` Decision（Product Lead），`scope` 绑定 plan 的 path + SHA-256 + git blob | 只批准计划，不签发各阶段 AUTH，也不签发 cleanup AUTH |
| Phase Doc | 每阶段开始前写 phase doc；其批准是一份 `accepted` Decision，`scope` 绑定 phase doc 的三元组 | 该阶段 AUTH 的 `decision_source` 指向这份 Decision，并以 `{"kind": "sha256"}` 绑定同一 digest；不一致时 AUTH 为 `UNKNOWN`（`artifact_binding_mismatch`） |
| Execute | 仅在 phase 范围内工作 | 需要超范围时停止，写 Revision log，按性质请求批准 |
| Phase closeout | exit 证据、`phase_exit` 台账行释放、phase AUTH `consumed`、偏差写入 Revision log | 最后一个阶段后走 Assignment closeout（含 L-01 hard gate） |

默认路径 `docs/plans/<TASK-ID>/plan.md` 与 `docs/plans/<TASK-ID>/phase-Pn.md`，adopter 可在 Profile `extensions` 中改写。

## 三、绑定、可达性与多份 AUTH

- 被 Decision 绑定的文件（plan、phase doc、设计）**不含可变状态头**；状态只写在 Assignment；
- 绑定三元组：repo 相对 path、文件原始字节的 SHA-256（UTF-8、LF，不做其他规范化）、git blob SHA。digest 一律写完整 64 位；
- 被绑定文件 merge 后，在 Assignment History（不在被绑定文件内）补记默认分支上可达的 squash commit；被批准的历史字节若不在
  默认分支上，必须逐字落库到稳定路径；
- **多份 AUTH 并存：** `authorization_action` 表示当前阶段的动作；顶层 `authorization_refs` 只列当前阶段状态为 `active` 且 action
  与之相同的 AUTH。阶段切换时以新 AUTH 替换引用（旧 AUTH 标 `consumed` 或 `superseded`，替换写入 History）。cleanup AUTH、远端
  分支删除 AUTH 等非阶段 AUTH 由 `extensions["kos.resource-ledger"].authorization_refs` 引用；
  Assignment `closed` 后，顶层 `authorization_refs` 保留最后一份已 `consumed` 的阶段 AUTH 作为历史指针，不再新增；该引用不构成
  授权，A-01 解析仍拒绝已消费的 AUTH；
- **分步 AUTH 的机器可达位置（R2S4-08）：** 一个阶段内为子步骤另行签发的 AUTH（如修复批次的 Decision + AUTH），以及已被替换的
  阶段 AUTH，必须登记在 Assignment `extensions["kos.planning"].authorization_history`（每项 `auth_ref`、`action`、`state`，可选
  `replaced_by`、`decision_ref`），使工具可以从 envelope 到达并检查其状态，而不只靠 History 文字。**现状：** 本 Kit 自用的试点
  Assignment 受其 phase doc 的可改字段限制，分步 AUTH 目前只经 History 文字链到达，`--lifecycle` 与 validator 都不会检查它；
  这是试点记录的已知限制，不是本规则的例外。

## 四、Revision 规则与 review verdict

### 4.1 统一的 substantive 定义（第 23 项）

- **substantive**：改变 scope、阶段 goal / deliverables / entry / exit、verification、environment、resources、**reviewer** 或授权
  边界。需要新的 `accepted` Decision（新 record ID，旧 Decision `superseded`，S-03 banner）；
- 删除或放宽任一授权边界表述（如从“各需独立授权”清单中删去一项）一律为 substantive；无法判定时按 substantive；
- **editorial**：不改变上述任何项。分类由 Executor 提出，不能自行定案：须附相对已批准 git blob 的 diff，并由独立 reviewer 或
  Human 事后确认；确认前，依赖该文件 digest 的绑定视为 `UNKNOWN`（`revision_treated_substantive`）；确认后在原 Decision 以
  append-only 方式追加新的三元组；
- **优先级：** 本节合并了 plan 与设计中两处措辞略有不同的定义（plan 的列表含 “reviewer”，设计的列表不含）。两处表述或任一
  被绑定文件与本节不一致时，**按较严格的解读**（即视为 substantive 的范围取并集）。被绑定正文的改写延后到各自下一次
  substantive revision。

### 4.2 Revision log

每次修订写一条：`Rev | Date | Trigger | Change | Affected phases | Approval ref | Supersedes`。

### 4.3 跨 lane 的 verdict 映射（第 22 项）

plan 必须声明各 review lane 的 verdict 如何相互映射并映射为 Gate 结果，以及记录类条件如何闭环。示例（本 Kit 自用试点 Assignment
采用的映射）：Quality lane 的 “Bounded Pass with conditions” ≡ “Pass with conditions”；Pass 高于二者；Fail 不满足。记录类条件
（只要求补记、更正或原字节落库，不改被绑定字节）由提出方 lane 以 link / diff / hash 核对并落库到 review 目录后视为已处置；对被绑定
文件或实现的 substantive 修改需要新的冻结 review。

## 五、AUTH 生命周期迁移（R2S5-08）

一份已签发的 AUTH 在使用后被标为 `consumed`（或被替换时标 `superseded`）。这次修改只允许：

- **字段：** `status`、`updated_at`、`authorization.consumption_state`、正文中重复这些值的镜像行，以及一条追加的说明（例如
  “消费”段落，写明消费时刻、所在 PR 与依据）；其余字节（scope、exclusions、bindings、`expires_at` 等）不得改动；
- **writer：** 所在 Assignment 的记录 writer；
- **所在 PR：** 合并前可知的消费（例如签发后续 AUTH 时消费前一份）写在发生消费的同一 PR。合并后才发生的消费，写在下一个工作 PR
  或 closeout；不为它单独开 record-only PR。在该 PR 的 History 中记录（KOS-WORKSPACE-002 W-DOC 起；此前的记录按当时的规则）；
- **核对：** `kos-plan-check --assignment-diff` 对该 AUTH 文件做字段级核对：允许的字段迁移通过，其余仍报
  `path_outside_allowlist`。人工仍逐行确认只有上述字段与追加段落变化。允许字段仍是上面列出的那些。

## 六、Fast path

- **适用：** 单阶段且根因清楚的修复，或 docs-only 工作；可在 Assignment 中使用 inline plan 段，并用一份合并的 Approach + Plan
  Decision；inline plan 即 phase doc，仍需 Human Product Lead 批准；
- **docs-only 的声明位置：** Project Profile 的 `extensions["kos.planning"].docs_only_paths`（路径或 glob 列表）。Profile 缺失、
  未声明或无法解析时 `docs_only_paths_unresolved`（退出 2）；改动路径不在列表内时 `fast_path_path_out_of_bounds`；
- 以下 authority-bearing 路径**不属于** docs-only：`core/`、`ops/` 合同、`schemas/`、`scripts/`、`tests/`、`templates/` 下的记录模板、CI 配置、任何 Authorization / Decision / Gate 记录；即使出现在 `docs_only_paths` 中也不生效。参考实现按前缀整体判定（`core/`、`ops/`、`schemas/`、`scripts/`、`tests/`、
  `templates/`、CI 配置目录——完整前缀见 `scripts/kos_workspace.py` 的 `AUTHORITY_BEARING_PREFIXES`——以及 record type 为 authorization / decision / gate 的记录），比上述列表更严格；
- **根因清楚：** Decision 中写明根因、证据指针与认定人；资格在 Decision 中逐项勾选（单阶段 / 根因证据 / 路径 allowlist /
  无环境需求）；
- 执行中出现第二阶段、环境或设备需求、或 allowlist 外路径时，停止 fast path，写一条 substantive revision 并转完整路径；
- 采用 L-01 的项目中，fast path 任务仍需台账。

## 七、状态归属

plan 只拥有阶段**定义**；Assignment envelope `current_phase` 拥有当前阶段**状态**。Stage dependencies 表只保留链接，不重复状态；
plan 文首、Decision 的 Current Status 与 Active Work 都不复制阶段状态（与 M-05 一致）。

## 八、trigger 对已签发 AUTH 的效果（D-13 (a)）

trigger 词汇见登记表第 4 节。finding 类 trigger（`independent_review_findings`、`architecture_review_findings`、
`quality_review_findings`）在记录 owner 按 M-03 处置之前，不得据以签发新授权。对**已签发**的阶段 AUTH：finding 指向阶段 phase
doc、阶段 AUTH、分支删除 AUTH、共享库或台账规则时，该阶段 AUTH 对后续全部 merge 为 `UNKNOWN`，直至 M-03 处置；只指向单个子步骤
时，只暂停该步。“指向何处”由提出 finding 的 lane 认定；不能认定时按前者处理。执行点：每次 merge 前列出所有未处置 finding，
数目须为 0。

## 九、根 Decision 的 Human 确认：可选回退规则（D-9 (a)）

当 Human 与 Executor 共用同一 Git 托管账号、平台不允许作者 approve 自己的 PR 时，adopter **可以**（不是默认）采用明示会话确认
作为根 Decision 的确认机制。采用时以下全部必需：

1. Decision 记录**逐字引用** Human 原话，写明确认时间与时区；
2. 呈现给 Human 的文本写出被确认文本的**完整 64 位 SHA-256**，以及被确认规则所在记录的完整 digest；
3. 呈现文本按原字节保存为 human-seen 文件；文件名带一个时刻，并在记录中声明该时刻的口径（呈现时刻或起草写入时刻）；文件
   mtime 与 Human 确认时刻另行记录。

来源注（R2S7-02；S7 findings 处置 G-4）：第 3 项“带一个时刻并声明口径（呈现时刻或起草写入时刻）”是对 D-9 (a)“按呈现时刻命名”的推广，
来源为 S6 findings 处置对 R2S6-10 / S6-Q-07 的处置（本 Kit 试点 Assignment 的 human-seen 文件以起草写入时刻命名），经 S7 findings 处置
G-4 追认为偏差（D-13 (a)）；今后此类推广先列入 Decision。

建议：落库时核对保存文件的 digest 与 Human 确认中引用的 digest 相等，不等即停止。

长期建议：Human 使用独立账号，或使用签名提交，使确认不依赖会话记录。该建议属仓库与账号结构，Kit 合同只能建议。

## 十、分阶段 enforcement

1. 模板与 AGENTS 规则；
2. opt-in 检查脚本（`kos-plan-check`）：`authorization_action` 不是 `plan_only` 的 F-01 Assignment 必须有
   `extensions["kos.planning"].plan_ref` 且解析到 `accepted` Decision；它不改变 validator 默认行为；
3. validator advisory 检查与可选 PR / CI 检查（R5 单独决定）；
4. `required` 最后，并且只能由 adopter 自己的 Upgrade Assignment 启用。

## 十一、已知限制

行首编号用来对照既有复核记录。规范要求是内容列与承接方列。本表仍是规范正文。两项禁令不在本表改写。

非规范跟踪清单见 [Workspace 与 planning 已知限制待办](../docs/known-limitations-backlog.md)；处理限制时同步核对本表与清单。

| ID | 内容 | 承接方 |
|---|---|---|
| R2S4-04 / S4-Q-03 | `--assignment-diff` 的 allowlist 以 AUTH ID 为键的 `supplements` 条目有术语风险（它是步骤的补充路径，不是补充授权）。FIX-2 已做：`authorization_ref`（步骤行与补充条目）经 A-01 解析（存在、`active`、未过期，否则既有 `authorization_*` token，exit 2），fixture 中重复的 human-seen 路径已去重；未做：键与字段改名（既有测试按现名读取 fixture，FIX-2 不得改既有测试，停止）。allowlist 只是辅助，不是权威范围，以人工核对为准 | 改名：已知限制（承接：R5） |
| R2F1-06 | allowlist 中修复批次步骤行的 `authorization_ref` 自 FIX-2 起经 A-01 解析；“测试只插入”“allowlist 只加一行”工具不强制，靠人工核对 | 已知限制（工具侧强制承接：R5） |
| R2S5-08 | 见第五节：AUTH 生命周期迁移的字段级核对 | 已修复（FIX-2：允许的字段迁移通过，其余仍报 `path_outside_allowlist`） |
| R2S4-08 | 见第三节：试点 Assignment 的分步 AUTH 只经 History 文字链到达 | 已知限制（试点记录） |
| 第 22、23 项 | 被绑定的 plan 与设计正文中的 verdict 映射与 substantive 定义未改写；以本合同第 4.1、4.3 节为准，较严格者优先 | 延后到下一次 substantive revision |
