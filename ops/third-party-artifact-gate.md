# 可选运行 Gate：第三方二进制 Artifact 供应链

> **Scope:** 仅适用于项目会构建、链接、分发、下载或部署预编译第三方二进制、原生插件或模型运行时的情形。
>
> **Relationship:** 这是 KOS 2.1 的可选运行控制，不改变 KOS 2.0 的冻结权威、Assignment 或 Gate 原则。项目是否启用、谁作出许可证/架构/质量结论，仍由项目 Profile 与 Assignment 决定。

## G-01 — 目的

二进制 artifact 不是一个“文件名”或一次构建成功。可交付能力至少依赖：可追溯的来源、可接受的许可、可重现的构建输入、可验证的目标产物、正确的运行时激活，以及可恢复的失败处理。

本 Gate 要求项目把这些事实写入唯一的 artifact/供应链 Source of Truth，并把项目特有的库名、平台、模块名、性能预算和用户体验留在领域文档中。

它不提供法律意见，不把许可证扫描结果当作许可证结论，也不自动批准任何 Product、Architecture、Quality 或 Release Gate。

## G-02 — 何时启用

满足任一条件时，相关 Assignment 必须显式决定采用本 Gate，或记录为什么不适用：

- 将第三方静态/动态库、插件、framework、SDK、模型运行时或预编译工具放入产品；
- 通过下载、缓存、共享容器或安装流程向运行时提供上述产物；
- 改变既有第三方 artifact 的版本、ABI、链接方式、平台 slice、模块加载或回滚语义。

纯源码依赖、未进入产品的调研、或只读来源审计可记录为本 Gate 的前置证据，但不自动进入实现阶段。

## G-03 — 进入 Ready 前的通用字段

所有字段必须指向可审计证据；`UNKNOWN` 阻止 Assignment 进入 `Ready`：

| 字段 | 最低要求 |
|---|---|
| Artifact identity | 名称、版本、用途、影响的产品边界和唯一 owner Source。 |
| Immutable origin | 每个直接来源的精确 tag/commit/发布物、获取位置与内容校验值；禁止仅引用浮动分支。 |
| License / provenance disposition | 许可证文本、来源链、notice/attribution 要求、不一致或未知项，以及项目指定负责人的书面结论。 |
| Build recipe | 工具链/SDK、依赖版本与补丁、输入校验、可重复命令或受控构建服务。 |
| Target contract | 目标平台、架构/slice、ABI 或兼容性范围、签名/加载约束（若适用）。 |
| Runtime activation | 链接、注册、feature gate、资源搜索和失败回退的可测试合同。 |
| Rollback / coexistence | 新旧 artifact 是否可并存、如何回退、何时删除和失败时如何保护既有用户能力。 |
| Review / quality | Architecture Reviewer、Quality Reviewer、需要的自动化/设备/性能证据和 Product 决策。 |

## G-04 — 实现与证据门

实现完成前，至少需要下列内容；项目可在领域合同中提高门槛：

1. **来源与构建：** 新 artifact 可由固定输入重建或从不可变发布物恢复；构建日志和最终内容校验可关联。
2. **产物结构：** 每个声明的平台/架构/ABI/slice 与实际 payload 一致；未声明的额外 artifact 不被静默接受。
3. **运行时能力：** 自动化测试证明产物已被加载/注册并提供预期能力；仅“链接成功”不充分。
4. **失败与回滚：** 缺失、不兼容、损坏或激活失败不会破坏原有核心能力，并有受控的诊断/回退语义。
5. **风险验证：** 依据项目合同执行性能、内存、设备、隐私/安全或网络可用性验证；不能以模拟器替代要求的真实环境证据。
6. **独立结论：** 结果按 KOS 2.1 M-04 标为 `Executor-recorded`、`Quality-reverified` 或 `Device-attested`，不得混用或越级。

## G-05 — 停止条件

遇到下列任何情况立即停止扩展范围，保留旧 artifact 和可恢复检查点，并交回项目指定 owner：

- 许可证、来源、分发权或 notice 要求无法由负责方明确；
- 不存在可接受的固定输入/构建路径；
- ABI、目标 slice、运行时注册或基础能力回退无法证明；
- 设备资源、隐私、安全或发布门不满足项目预算；
- 新 artifact 与现有 artifact 的替换/回滚语义不清楚。

## 项目适配提示

采用项目应复制或引用模板 [`SUPPLY_CHAIN_ARTIFACT_GATE.md`](../templates/docs/SUPPLY_CHAIN_ARTIFACT_GATE.md)，将项目事实写入其自己的 Source of Truth。不要把具体供应商、二进制名字、设备数字、人员或许可证结论回填到本 Kit。
