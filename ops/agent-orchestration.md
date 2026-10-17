# AI 编排可选包 — Provider-Neutral Agent Orchestration

本包是可选的、面向采用项目的人工可读编排合同。它运行在冻结的 KOS 2.0 内核与 KOS 2.1/2.2
运行卫生包之上；发生冲突时，KOS 2.0 内核与项目自身权威来源优先。

- 定位：**可选、前瞻（prospective）、human-readable**。本包不修改 `core/`，不新增或强制
  schema/validator，不要求任何项目自动采用。
- 采用：项目只有在自己的 Upgrade Review 中选择采用后，本包才对它生效。新发布或上游 merge
  本身不等于采用，也不会迁移任何已 Active 的 Assignment。需要填写可选 Orchestration Plan 的
  采用项目可复制[填写模板](../templates/docs/ORCHESTRATION_PLAN.md)。
- 设计来源：[Provider-Neutral Agent Orchestration 设计](../docs/design/provider-neutral-agent-orchestration.md)、
  [Assignment KOS-AGENT-ORCH-001](../docs/assignments/KOS-AGENT-ORCH-001.md)、
  [Implementation Authorization 2026-09-02](../docs/product-decisions/KOS-AGENT-ORCH-001-authorization.md)。

本包解决的是：一个编排者应如何

- 为每个 lane 选择能安全完成任务的最小模型能力；
- 让一个逻辑 Architecture/Quality lane 跨多轮复审保持连续，而不是每轮重建 reviewer；
- 区分「reviewer 独立于执行者」与「为省 token 反复新建线程」；
- 在实现切换到 Codex、Grok Build 或其他 AI 时保留 findings 与责任；
- 在供应商缺少 subagent、线程继续、按 agent 选模型或用量核算时安全降级；
- 在不削弱证据、独立性与 Human 权威的前提下减少重复启动/上下文/工具开销。

一个「已完成」的 runtime 线程不等于一个「已完成」的逻辑责任。

## 第一性不变式

1. **权威不来自能力。** 更强的模型不会获得 Product、Architecture、Quality、merge 或
   Release 权威。
2. **Lane 不是线程。** 持久单位是有界的责任；供应商线程只是服务该 lane 的一个运行实例。
3. **独立性相对于执行。** 只要 reviewer 只读且独立于实现 owner，它延续自己的复审不破坏
   独立性。
4. **复审结论绑定基线。** 它是引用 Evidence 的 Review 记录，绝不替代独立的 Evidence 要求；
   即使同一 runtime reviewer 延续，新基线也必须产生新的 review round。
5. **经济性服从充分性。** 用能满足任务的最低充分能力，但当不确定性、范围或后果上升时升级。
6. **不可用的能力必须可预测失败。** 供应商限制导致顺序的非复审工作、显式的独立 runtime
   handoff/replacement 或 Human stop，绝不允许静默省略。
7. **会话不是 handoff 来源。** 跨供应商继续必须能由仓库记录与冻结输入重建。

## 能力等级与推理需求

KOS 记录可移植的需求，不假定所有供应商/模型暴露相同的 effort 名称、默认值、顺序或行为。

能力等级（描述所需结果，不是营销层级；采用项目可加更窄的领域要求，但不得削弱 `H`）：

| 等级 | 工作形态 | 典型用途 | 要求行为 |
|---|---|---|---|
| `C0 bounded` | 明确、可重复、验证便宜 | 检索、清单、读文件、日志过滤、机械检查/编辑 | 停在显式目标集内；返回简洁证据；遇歧义停止 |
| `C1 standard` | 常规多步工程 | 实现、重构、测试、常规诊断/复审 | 规划、执行、验证、报告残余并交接 |
| `C2 critical` | 模糊、跨层或有后果 | 架构、困难调试、安全/合规、高风险终审 | 追踪权威与备选、挑战假设、深度验证并保留 non-claims |
| `H human` | 不可约的人类权威或实物判断 | Product/Release Gate、风险接受、账户/设备动作 | 以精确依赖停止；任何模型不得替代 |

推理需求（可移植；不是供应商 effort 标签，也不是权威等级）：

| 需求 | 工作形态 | 典型路由意图 |
|---|---|---|
| `E0 routine` | 直接、有界、易廉价验证 | 能完成任务的最低支持 effort |
| `E1 standard` | 常规规划或多步执行 | 所选模型的平衡/默认 effort |
| `E2 intensive` | 多来源、复杂边界或实质权衡 | 显式升级触发后的更高 effort |
| `E3 exceptional` | 最难歧义、不可逆后果或未解的证据冲突 | 最高合理 effort，否则 Human stop |

供应商 fact sheet 按模型记录 `supported_efforts`、`default_effort`、顺序，以及 effort 是否可在
既有运行实例内变更。Routing policy 才选择一个精确的 `model + effort` 组合。两个模型/供应商上
同名 effort **不假定等价**。

路由规则：

1. Routing policy 从 fact sheet 证明所选模型支持的 effort 里，选择其批准为足够满足推理需求
   的最低 effort。Fact sheet 永不确定路由充分性。
2. 有界任务变模糊、跨 owner、改合同、暴露不安全副作用或无法廉价验证时升级。
3. 不得因为实现用了更便宜的模型就降低复审 lane；按 claim 后果选复审能力。
4. 换模型/供应商不重置 lane 或 findings。
5. 模型目录或供应商功能变化只使 adapter 映射失效，不影响可移植 KOS 合同。
6. 请求的 effort 不受支持时，选记录在案的支持的更强 effort 或另一个已验证的
   model/provider；绝不静默降 effort。
7. fact sheet 或 routing policy 缺失、过期或未批准时保持 `UNKNOWN`，在指定 owner 解决或
   交给已验证 provider/Human 依赖前，阻止启动 `C0/C1/C2` lane。
8. 同时改变编排行为的供应商模式（如自动 delegation）是独立能力，不单作 effort 处理。

## Review-Lane 连续性

一个 Architecture/Quality 责任在一个 Work Item 内有稳定的 `lane_id`。每个基线产生单调递增的
review round。

默认规则：供应商支持继续且独立性完好时，**延续既有 runtime reviewer** 处理针对它自身
findings 的后续复审。这保留原始 claim、失败原因与残余账本。

仅当 Assignment 的 `replacement_decision_authority` 记录至少一个触发时才有理由 replacement：

- 前一个 reviewer 编辑了实现，或以其他方式失去独立性；
- scope、Product 合同、ADR、权威或拥有 domain 发生实质变化；
- runtime 实例不可用、损坏或上下文污染到无法可靠继续；
- 所需能力等级不再被满足；
- 供应商迁移要求新的 runtime 实例。

Replacement **不创建新 lane**：记录 `replacement_reason`，继承所有开放 findings、处置、基线
指针、non-claims 与下一合法动作。新 runtime 可以不同意，但不得抹掉前一轮。

盲审（blind second opinion）**不是 replacement**：使用 sibling review lane，其 reviewer 在
两份结论都冻结前看不到第一条 lane 的 findings；Assignment 命名可创建 sibling lane 的权威与
后续 reconciliation owner。Reconciliation 保留两份结论并记录分歧，不得改写任一历史 review。

若 material scope、拥有 domain 或权威变化，命名的 lane owner 决定 continue / split / retire。
Lane 生命周期转换记录为 `created` / `split` / `retired` / `reconciled`；runtime agent 不得自行
决定。

## 编排经济性与并发

- 工作短小、顺序化或共享可变状态时优先**单 agent**。
- 只委派独立、有界、其独立上下文能实质改善速度/覆盖/上下文卫生的 lane。
- runtime 的 `done` 状态不是再建一个 agent 的理由；逻辑 lane 仍 Active 时用 continuation。
- 并行只读调查优先于并行写重工作。
- 一个可变责任区同时只有一个 writer。Writer lease 记录精确路径/记录、冻结基线、writer、
  获取时间、释放点与 receiver 确认。重叠请求被串行化或停止，绝不产生第二个并发 writer。
- 采用项目按自身工具与预算设定并发上限；上限允许并发，不要求填满每个 slot。
- Token/价格/延迟观测是供应商特定证据。拿不到精确用量时用透明代理（新 runtime 实例、
  重复启动读、重复 handoff 体积、工具调用、耗时、重开 findings）。
- **预算耗尽不能关 Gate、降低必需证据或授予风险接受。**
阶段级派发预算、审阅复用和调用记录见可选补充
[`ops/ai-budget-governance.md`](ai-budget-governance.md)。它只对项目 Upgrade Review 采用后、
且 Assignment 写明 `ai_budget: opted_in` 的新工作生效；不替代本文件的 packet、独立性与耗尽规则，
也不是系统级强制控制。

## Reviewer 范围、预算与停止边界

派发每个独立 review lane 前，Coordinator 必须冻结一份 review packet，至少列明：

- Work Item、lane ID、正整数 review round、精确基线、packet digest 和待判断的
  claim/question。每个 lane 从 round 1 开始；同一 lane 的每个新冻结基线递增一轮。
  不得从线程数量、历史文档或 reviewer 轮次倒推编号；若旧记录无编号，保留 `UNKNOWN`，
  并在新 packet 明确声明当前 round 与该历史记录的关系；
- 允许读取的文件/artifact（包括必要的只读上下文）及明确排除项；
- 读写边界、允许工具/操作、访问权限和数据限制；
- 所需输出、每项正向验收条件、完整覆盖条件和 finding 记录位置；
- 本 Assignment 为该 lane 选择的预算、检查点频率、消耗记录位置及耗尽处理；以及
- 停止条件和有权批准精确扩围的角色。

Reviewer 必须留在冻结目标集内。若发现需要读取未列出的文件、判断额外 claim、访问另一个环境或开展相邻调查，只能提交一个简短定位和相关理由，将该 claim 标为未审并停止依赖该范围的调查；不得在等待期间继续扩展。只有指定 Assignment Authority 批准精确新增项和修订预算后才能扩围；Coordinator 或 reviewer 不能靠发送更宽或更窄的提示自行批准范围变更。

Packet 必须定义一项明确的检查点方案，例如在开始时记录时间与调用计数，此后每 5 分钟或
5 次工具调用（先到为准）记录一次预算消耗、已覆盖验收项、未覆盖项和下一步。Reviewer 在
第一个预算上限到达时停止，并在输出中记录开始/结束时间、实际调用数、停止原因与剩余覆盖项。
预算不得自动续期；追加预算由 packet 指定的 Assignment Authority 批准并记录。

Reviewer 结论遵循以下边界：

- `Pass`：完整检查 packet 的所有目标输入与 claims；每项验收条件均有证据支持并满足；没有尚未
  处置且会推翻验收结论的 finding。
- `Pass with conditions`（如项目的 KOS record 使用 `pass_with_conditions`）：覆盖仍须完整；
  每个残余均须有稳定 ID、owner 和 M-03 允许的 disposition。该 review 结论本身不关闭 Gate，
  也不替代有权者的独立风险接受。
- `Fail`：覆盖完整，但至少一项正向验收条件未满足。
- `Partial / incomplete`：任何必需输入或 claim 未覆盖、预算耗尽、权限/工具缺失，或范围外依赖
  阻止结论。它不是 Pass 或 Pass with conditions，也不能关闭 Gate。若当前 KOS record 没有
  partial 状态，保持正式 Review/Gate 未关闭，并在 Assignment/Handoff 中说明覆盖缺口；不要新增
  schema 状态。

Follow-up 延续同一逻辑 lane 和开放 finding；若冻结基线改变，创建新的、明确编号的 review round。

Coordinator 必须在启动前检查并冻结 packet。若 packet 有缺陷，应先暂停派发并修正；不得依赖 review 已开始后再反复发送范围收窄指令来控制 reviewer。

## Assignment 内可选 Orchestration Plan

多 agent 或多 provider 工作应在其 Assignment 里加入一份精简 plan：

| 字段 | 合同 |
|---|---|
| Work Item | 稳定 Assignment/Program 身份 |
| Lane ID | 稳定逻辑责任 |
| Role and authority | Executor/reviewer/owner 边界；无 runtime 派生权威 |
| Capability / reasoning demand | 可移植最小 `C* + E*` 要求 |
| Provider fact sheet | 当前模型/effort/runtime 功能的带日期来源 |
| Routing policy | 已批准映射与 owner；`UNKNOWN` 阻止 lane 启动 |
| Runtime selection | 精确观测到的 provider/model/effort/runtime provenance |
| Governance baseline | 采用的 Kit release/policy 基线与迁移模式 |
| Frozen baseline | commit、artifact、evidence 或输入集 |
| Writer lease | 精确可变边界、基线、writer、释放与 receiver 确认 |
| Parallelizable | Yes/no 加依赖理由 |
| Continuity policy | 默认继续，或经复审的例外 |
| Replacement triggers | 需要 handoff 到新 runtime 实例的条件 |
| Replacement decision authority | 可批准 replacement 或 lane split 的角色 |
| Data/provider policy | 数据类、已批准 provider/环境、redaction 与 secret/tool 策略 |
| Open findings/residuals | 稳定 ID 与处置 |
| Fallback / stop | 顺序、更强 provider/model、replacement 或 Human dependency |

单 agent 任务可写 `Not Applicable — one lane, no delegation`，不必背整张表。既有历史
Assignment 不做批量迁移；采用项目在自身 Upgrade Decision 下前瞻应用，或在其 workflow 被实质
触及时才应用。

### Governance baseline 与 Active Assignment 迁移

上游 merge/Release 是**可用性，不是采用**。项目采用是治理决定，且项目采用本身不改变一个已
Active 的 Assignment。每个治理 Assignment 因此钉住其下一合法动作被解释时所用的 policy baseline。

可移植的 `governance_baseline` 概念记录（在 schema 强制之前先人工可读）：

```yaml
governance_baseline:
  kit_release: vX.Y.Z
  adoption_mode: pinned | current_project_default | opt_in_migration
  effective_from:
    commit: <exact commit or UNKNOWN>
    review_round: <exact round or not-applicable>
  previous_baseline: <release/policy pointer or not-applicable>
  upgrade_decision: <canonical decision pointer or not-applicable>
```

- `current_project_default` 是创建时简写：一次解析为创建该 Assignment 时生效的具体
  `kit_release` + `effective_from`，**绝不跟随**后续采用。项目在 Assignment 仍 Active 期间采用
  更新 Release 时，必须先把它重记为 `pinned`（或仅经 checkpointed `opt_in_migration` 移动），
  然后才是其下一合法动作。
- `pinned` 让既有 Assignment 停留在其记录的基线。
- `opt_in_migration` 是把 Active Assignment 移过显式边界的唯一模式。

Active-Assignment 迁移遵守全部下列规则：

1. 更新或 merge 上游 Kit 不编辑采用者、不改变 runtime 线程、不移动 Active Assignment。采用者先
   完成既有 Upgrade Review 并记录其项目级决定。
2. 没有自动、批量或追溯迁移。已完成的 review round、findings 与 Evidence 仍在各自记录基线
   下被解释，绝不改写为看似在新 policy 下产生。
3. opt-in 前，executor 冻结检查点：精确 commit/artifact、dirty paths、Assignment/lane ID、
   当前 review round、开放 findings/residuals、Evidence、provider/runtime provenance 与下一
   合法动作。
4. 显式的 assignment-migration 决定（由 `upgrade_decision` 指向）命名新旧基线、owner、
   scope/exclusions、需重验证的字段与 `effective_from` 的 commit/review round。项目级
   `Adopted` disposition 只授权新 Assignment 用采用默认，**本身绝不迁移** Active Assignment。
   必要值留 `UNKNOWN` 则迁移停止。
5. 新规则自该边界起前瞻生效。较早 Evidence 仅在显式重验证其新鲜度与兼容后才可复用；新冻结
   基线仍要求新 review round。
6. 支持时延续同一逻辑 lane 与 runtime 实例。若 continuation 不可用或不再充分，经授权的
   replacement 继承 lane、findings 与 handoff packet，而非复制一个重复责任。
7. 仅当每个 Active Assignment 都显式钉住自身基线时，混合基线才成立。既有 Active Assignment 的
   初始基线 = 其创建时项目最后记录的已采用 Kit baseline，或其最近冻结 review round —— 从
   `UPGRADE_STATUS` 与 review records 推导，**绝不**是新采用的默认。没有可追溯历史基线的
   Assignment 是 `UNKNOWN` 并停止。不能用项目默认猜测哪个规则约束更早的 Assignment。
8. 若另一 Active writer 持有同一 checkout，adoption/迁移用隔离 worktree。若 writer 的 lease
   覆盖 worktree 无法分离的可变治理记录（如 Assignment 或 `UPGRADE_STATUS` 文件），或没有隔离
   worktree 可用，则停止，直到 writer checkpoint 冻结、lease 释放、receiver 确认转移。

这使新创建的 Assignment 可以用项目采用默认，而更早、仍在运行的 Assignment 可安全地在它钉住的
基线上完成。移动更早的 Assignment 是独立、显式的 Product/Upgrade 决定，不是 merge 的副作用。

## Cross-Provider Handoff Packet

lane 更换 provider 或 runtime 实例时，仓库 handoff 必须包含：

```text
work_item_id
lane_id
review_round (if applicable)
role_and_authority
capability_and_reasoning_demand
provider_fact_sheet_and_routing_policy
governance_baseline_and_effective_boundary
previous_provider_model_runtime (provenance only)
replacement_reason
replacement_decision_authority
frozen_baseline
scope_and_non_goals
read_write_boundary
completed_outputs
open_findings_and_residuals
review_conclusion
evidence_references_and_exact_validation
data_classification_and_redaction
approved_provider_and_environment
permission_and_sandbox_delta
secret_and_tool_policy
pending_external_side_effects
unknowns_and_stop_conditions
next_legal_action_and_handoff_target
packet_version_generated_at_digest
canonical_record_pointer
```

接收 AI 按冻结基线重验证易变事实。它不把前一 provider 的摘要、模型强度或声称的 pass 当作权威。

## Provider Facts 与 Routing Policy

供应商事实与路由充分性是不同的记录。

Fact sheet 记录：provider、工具/client、账户/环境 scope、来源与 `verified_at`；当前可用模型与
执行 profile；每个模型的 effort 支持/默认/顺序/runtime 内可变性；subagent、并发、continuation、
steering 与按 agent 选模型；权限/sandbox 继承、数据/工具边界与用量可观测性；重验证触发。

Routing policy 记录：拥有 Architecture/Domain 权威与独立复审引用；它消费的 fact-sheet 版本与
有效期；从 `C0/C1/C2 + E0/E1/E2/E3` 到精确受支持 model/effort 对的映射；升级、fallback 与
`UNKNOWN` 停止行为。

runtime 自述可以是 provider-fact 输入，但**不能批准自身的路由充分性**。

### Codex Adapter 指引（示例，带日期来源）

> 以下 2026-09-01 映射是历史示例，不是最新模型目录或对新模型的路由批准。
> 2026-09-05 已核对 [Astra 官方指南](https://developers.openai.com/api/docs/guides/latest-model)：
> 它提示审查 AGENTS/skills 的指令、明确推进/委派与验证范围。执行适配见可选
> [执行卫生包](agent-execution.md)。Astra 的具体可用 effort、client 和工具能力仍须按上述
> fact-sheet/routing-policy 合同在目标 runtime 核对；本注不自动采用或批准映射。


Provider facts 核验于 `2026-09-01 Asia/Shanghai`，对照官方 Codex models/subagents 文档
（[Models](https://learn.chatgpt.com/docs/models)、[Subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents)）。
来源确立了当前 Sol/Terra/Luna 的定位、可配置的 subagent model/effort，以及「用最低足够 effort」
的规则；它们**不**确立每个模型/client/account 的单一通用 effort 集合。精确按模型支持仍是目标
runtime 里发现的 fact-sheet 字段。catalog、client、account、effort 或 subagent-contract 变化时
重验证。

当前 intended 映射（Codex routing-policy intent）：

| 可移植需求 | Codex 路由意图 |
|---|---|
| `C0 + E0/E1` | Luna 做明确、可重复工作；仅在目标 runtime fact sheet 支持时用 low/medium |
| `C1 + E1` | Terra medium/default 做常规实现、测试或有界 re-review（当受支持） |
| `C1/C2 + E2` | 按后果与当前支持选 Terra high 或 Sol medium/high |
| `C2 + E3` | Sol 用得到事实支持的、被论证的最低 exceptional effort；否则换已验证 provider 或 Human stop |
| `H human` | 无 model/effort 映射；为拥有的人类 Gate 停止 |

Adapter 可以在低映射不能满足 lane 时选更强模型；不因便宜模型存在而造 subagent。

### Grok Build Adapter 边界

当前 model/profile 映射：`UNKNOWN`，待对照当前官方 provider evidence 验证。可移植设计不猜
Grok Build 模型名或功能对等。Adapter 必须发现并标注可用 profile 与 per-model effort，然后经
授权 routing owner 映射到可移植需求。映射仍 `UNKNOWN` 时，本 adapter 不得启动任何
`C0/C1/C2` lane。

### Generic Adapter

任何有能力的 AI 都能通过读仓库入口并使用可审计、带日期的 provider fact sheet 加 owner 批准的
routing policy 来运行 KOS。多 agent 对执行 lane 可选。独立复审仍需要一个没有编辑实现的独立
runtime；单个 runtime 不能靠改记录里的角色标签获得独立性。

## Safe Degradation Matrix

| 缺失的供应商能力 | 要求行为 |
|---|---|
| 无 subagent | 非复审 lane 顺序执行；独立复审必须 handoff 到独立 runtime/provider 或 Human stop |
| 无 continuation | 同一 lane 内以显式 handoff 替换 runtime 实例 |
| 无按 agent 选模型 | 用满足最高 Active 要求的模型，或分开跑 lane；不得降低 reviewer 能力或独立性 |
| runtime 内不可改 effort | 以既有足够 effort 继续，或用经授权 replacement；不得仅为省钱替换（连续性更重要） |
| 无用例 telemetry | 记录透明操作代理；不虚构 token 节省 |
| 无只读 reviewer 模式 | 用 Assignment 约束的独立 runtime；无法证明 no-edit 独立性时 handoff 或 Human stop |
| 映射缺失/过期/未批准 | 保持 `UNKNOWN`；owner 刷新并批准后才可启动 lane |
| provider/环境未获批处理该数据 | 在 policy 内 redact 或 Human stop；绝不用普通 fallback |
| 必需能力不可用 | 停止或 handoff 到已批准验证的 provider/Human dependency |
| Active-Assignment 迁移不受支持或未决 | 保持记录基线 pinned 或停止；绝不静默套用新项目默认 |

## 渐进采用

1. **设计**（已完成）：本包契约已在 KOS-AGENT-ORCH-001 下独立复审。
2. **可选 ops 合同**（本文件）：把编排 policy 作为可选 ops Source of Truth；不改 schema。
3. **Provider adapter**：通用 + 当前验证的 Codex 映射已记录；Grok Build 仅在当前 provider
   evidence 出现后加入。
4. **Fixtures/tabletop**：在实现阶段通过 fixture/tabletop 重放 repeated-review 与跨 provider
   场景，证明 findings 在 continuation/replacement 下存活、不支持功能安全降级（后续 slice）。
5. **Kit 集成**：对精确实现 commit 独立复审。core 未改、功能可选且非 strict 时，是兼容
   `minor` 候选；core/lifecycle/existing-duty 变化是 `major` 且需新授权。
6. **Release**：仅在有授权后发布可审计 Kit Release。
7. **Adoption**：每个项目用既有 Upgrade Review 选 `Adopted` / `Deferred` / `Not applicable`。
   新 Assignment 可用采用默认；每个既有 Active Assignment 保持 pinned，除非其自身 checkpointed
   opt-in migration 被授权。并发可变工作用隔离 worktree。无自动批量迁移。
8. **可选强制**：仅在 pilot 证据证明词表稳定且失败检测有用后，才考虑 schema-minor 验证。

采用本包的项目应把设备、权限、预算、隐私与清理规则参数化到自身 Profile / Assignment /
Playbook，不在本文件写入项目特有结论。
