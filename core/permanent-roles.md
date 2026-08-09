# 长期角色与任务 Assignment 的分离

长期角色定义“谁长期拥有一种能力”；Assignment 定义“谁在一个有边界的任务中被授权做什么”。两者不得互相替代。

## 推荐的最小角色集合

| 长期角色 | 稳定所有权 |
|---|---|
| Product Lead | 产品合同、范围、优先级、接受与 Assignment 决定 |
| Architecture & Knowledge Steward | 架构边界、ADR、知识权威和治理 |
| Program Coordinator | 状态、依赖、Blocker 与交接汇总 |
| Domain Maintainer | 一个稳定领域的正确性、测试和交接质量 |
| Quality / Release Maintainer | 独立验证、性能、发布证据和 Gate 结论 |

项目可改名、拆分或合并角色，但每个状态、文件范围和副作用在任一时刻只能有一个主要 owner。

## 角色转移

角色转移要求：旧边界不再合理、新 owner 能独立拥有状态/副作用/测试/文档、完成架构影响分析、必要 ADR 与路由更新、以及旧 owner 的风险和证据交接。不得用“共享所有权”回避转移决定。
