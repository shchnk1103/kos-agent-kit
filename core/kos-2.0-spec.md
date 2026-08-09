# KOS 2.0 可移植治理内核

## 目的

KOS 让一个没有聊天历史的新会话，仍能从项目仓库恢复当前权威、工作边界和验证路径。

## 冻结原则

1. 每一项持久知识只有一个 Source of Truth。
2. 导航文档只链接权威来源，不复制实质规则。
3. Product、Architecture、Quality、Program Management 与 Execution 的权威必须分离。
4. 一次任务的 Assignment 不创建或转移长期角色。
5. 生命周期状态与当前授权阶段是不同概念。
6. 改动必须在执行前声明类型：`Contract`、`State`、`Documentation`、`Implementation`、`Evidence` 或 `Migration`。
7. 迁移需要独立授权，不能作为发布规范的副作用。
8. 历史对话不是项目事实。
9. 权威未知、输入缺失或冻结规则冲突时停止。
10. 校验只能报告缺口，不能自动创建治理结论。

## 最小权威模型

| 角色 | 拥有 | 不得替代 |
|---|---|---|
| Product Lead | 范围、优先级、Assignment、产品接受 | 架构、质量或实现结论 |
| Architecture Steward | 架构边界、ADR、知识权威 | 产品意图或质量接受 |
| Quality Reviewer | 验证、证据和质量门 | 架构设计或任务指派 |
| Program Coordinator | 状态汇总、完整性和交接 | 授权、接受或所有者选择 |
| Domain Owner | 领域正确性与交接质量 | 范围扩大和绕过 Gate |
| Executor | Assignment 内的工作与证据 | 创建新的权威 |

## Assignment 生命周期

```text
Assignment Pending -> Assigned -> Acknowledged -> Ready -> Active
  -> Completed -> Reviewed -> Closed

Pending / Assigned / Ready / Active -> Blocked -> Reassigned -> Acknowledged
```

`Ready` 与 `Active` 之前，必需责任、输入和停止条件不得为 `UNKNOWN`。

## 项目事实优先级

1. 当前适用的已发布 Assignment 或 Product Decision。
2. 项目中指定的权威文档与 Accepted ADR。
3. 本项目的 KOS Profile 与治理文件。
4. 此 Kit 的版本化内核与模板。
5. 会话对话。

高优先级来源冲突时，停止并交由拥有该决定权的角色重新确认。
