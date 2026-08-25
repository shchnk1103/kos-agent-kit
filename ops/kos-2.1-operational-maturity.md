# KOS 2.1 运行卫生包

本包运行在 KOS 2.0 内核之上；发生冲突时，内核优先。

## M-01 — Current Status

`Ready` / `Active` Assignment 与仍驱动工作的 Product Decision 开头使用短小 Current Status。它只陈述当前生命周期、授权阶段、仍有效的非主张、下一交接和残余项链接。

## M-02 — 状态同步

以下事件后同步：Product Gate、ADR 接受、Assignment 关闭、改变生命周期表述的合并。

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
