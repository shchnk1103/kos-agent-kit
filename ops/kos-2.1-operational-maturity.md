# KOS 2.1 运行卫生包

本包运行在 KOS 2.0 内核之上；发生冲突时，内核优先。

## M-01 — Current Status

`Ready` / `Active` Assignment 与仍驱动工作的 Product Decision 开头使用短小 Current Status。它只陈述当前生命周期、授权阶段、仍有效的非主张、下一交接和残余项链接。

## M-02 — 状态同步

以下事件后同步一次：Product Gate、ADR 接受、Assignment 关闭、改变生命周期表述的合并。

### 触发身份与非递归收尾

为每个事件记录稳定的 M-02 trigger identity：Work Item、精确事件和权威记录；
合并事件还要包含已合并的 tip PR 与 commit。将身份保留在 Assignment 或收尾记录中，
避免把收尾误识别成新事件。

合并前同步已知事实，并将依赖合并的事实如实标为待完成。合并后通过一份可追踪的 closeout
更新这些事实；它可以是文档 PR。该 closeout 合并后，即使记录了同一触发事件的最终状态或合并
指针，也不会再次为同一 trigger 启动 M-02。

若单独的 Assignment/PR 只负责完成这次 M-02 同步，它的行政性完成与合并也属于同一 closeout
transaction，不为原 Work Item 递归产生新 trigger；不要为该收尾再创建一个只同步它自身的
M-02 PR。若同一变更还关闭了另一个独立 Work Item，该独立关闭仍是新 trigger。

同一 closeout transaction 内的承载分支不形成新的台账义务：只为完成 M-02 同步、写回、定稿或例外名单记录而开的 PR，其 head
分支不登记为台账行，不要求它自己的写回，在合并时删除。它的存在和删除可以从平台查询，并由下一次 reconcile 的
`--discover-prefix` 覆盖：如果合并后仍然存在，就报 `unregistered`。（台账 `carrier_rules: "w-doc-1"`，见
[`workspace-resources.md`](workspace-resources.md) 第五节；KOS-WORKSPACE-002 W-DOC。）

后续独立发生的 Product Gate、ADR 接受、Assignment 关闭或生命周期变更合并，各自形成新
trigger。如果 closeout 同时作出独立的生命周期决定，须单独记录该事件和 trigger。

1. Assignment Current Status；
2. 父 Assignment；
3. 项目状态摘要；
4. 若包含状态文字的 Knowledge Index；
5. 仍 Active 的计划；
6. Active Work 摘要。

不同步是文档缺陷，不是可选润色。

## M-03 — 残余项硬闭环

Architecture 或 Quality 的“有条件通过”必须列出残余 ID、Owner、处置与指针。处置只能是 `fix`、`accept` 或 `tech_debt:<ID>`。缺少处置时任务不得 Closed。

## M-04 — 证据等级

每个验证结果恰有一个等级：

- `Executor-recorded`：执行者记录，未独立复核；
- `Quality-reverified`：质量角色独立复跑或检查；
- `Device-attested`：由 Assignment 指定的真实设备/人工操作证明。

## M-05 — Active Work

Active Work 是链接和 Current Status 的摘要，不是生命周期事实来源。建议默认最多十个 `Ready` / `Active` 正式工作项；项目可以在 Profile 中收紧该上限。

## E-01 — Evidence observation statement（可选）

采用项目可为一项 claim 增加 observation 行：`observation_id`、`claim_ref`、
`observation_outcome`（`pass`、`fail`、`inconclusive` 或 `not-run`）、`observed_at`、
`evidence_ref`、`environment_ref`、`artifact_or_input_ref`、`coverage_ref`、
`comparison_basis` 与 `freshness`。`not-run` 的 `evidence_ref` 可为 `UNKNOWN`；其他结果必须引用可访问 evidence。

`claim_ref` 为 `UNKNOWN` 的 observation 不得支持 Gate。只有 claim、environment、
artifact/input、coverage 与 freshness 可比较时才构成冲突；未由有权 owner 处置的 current
pass/fail 冲突使该 claim 为 `inconclusive`，相关 Gate 不得通过。此合同不改变 schema 或 validator。
它只适用于明确采用后的新 Assignment；既有 Active Assignment 不自动迁移。

## A-01 — Authorization frontier（可选）

`Current Status` 可简短呈现当前已授权片段、下一项决定与外部依赖，但它不是 authority。
展示“已授权”前必须解析完整 Assignment → Authorization → Decision 链：Assignment 的
`authorization_refs` 只界定工作，引用 Authorization 的 `decision_source` 必须解析到状态为
`accepted` 的 Decision；action、target、scope、exclusions、issuer、authority、时间、
supersession 与 consumption state 必须精确覆盖当前动作。

缺少或无法解析的记录、非 `accepted` Decision、过期/撤销/已消费/被替代的 Authorization、
字段冲突或范围扩大一律为 `UNKNOWN`。此时不得执行或推断已授权，只能请求 Human decision。
`decision_source` 必须是可解析的 Decision ID、相对路径或 Markdown 链接；自由文本、缺失、冲突
或无法取得 Decision 状态一律为 `UNKNOWN`。此合同只适用于明确采用后的新 Assignment；既有
Active Assignment 的迁移需要独立 Decision。

## G-01 — 可选第三方 Artifact 供应链 Gate

当项目分发、链接、下载或部署预编译第三方二进制、原生插件或模型运行时时，采用
[第三方二进制 Artifact 供应链 Gate](third-party-artifact-gate.md)。它要求项目固定来源、
许可证/来源处置、构建输入、目标产物、运行时激活、回滚和独立验证，但不把项目特有的
技术栈或法律结论写入 KOS，也不自动授权实现。

## H-01 — 可选人工参与证据运行 Gate

当正式证据依赖真人操作、真实设备、稀缺环境或高成本重复步骤时，Assignment 必须记录`采用 H-01`、
`采用等价且更严格的既有合同`或`不适用及理由`，并在选择 H-01 时采用
[人工参与证据运行 Gate](human-operated-evidence-gate.md)。它要求项目在第一轮人工操作前声明
人工轮次预算、冻结实际运行载荷、登记命令副作用、完成证据就绪复核，并对作废证据 fail closed。

“适用条件成立”不会自动启用 H-01。启用后，H-01 不降低既有 Quality、Architecture 或 Product 标准，
也不自动授权人工操作。项目必须把设备、二进制、命令、隐私和清理规则参数化到自己的 Profile、
Assignment 或领域 Playbook。

## S-02 / S-03

- 堆叠 PR 必须声明 base、tip 与前缀关系，优先合并 tip，随后执行 M-02。
- 新决定推翻仍可见的旧授权叙述时，添加简短 supersession banner，并把旧文本标记为历史。
