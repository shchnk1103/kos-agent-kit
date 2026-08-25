# 项目适配边界

## 可直接复用

- KOS 2.0 的十项原则、权威模型和生命周期；
- Assignment、Current Status、证据等级、残余项处置和标准交接结构；
- 知识索引、Reading Map、Playbook 的“链接而非复制”模式。
- KOS 2.2 record type、Gate/Evidence/Authorization envelope 与只读校验边界。

## 必须参数化

- 角色名称与人类审批人；
- 文档与模块路径；
- Active Work 上限；
- CI、测试、设备、合规和发布门；
- 稳定 claim ID、evidence environment ID、Gate owner/close/risk/substitution policy；
- 实际运行载荷的身份字段、命令副作用分类与人工轮次预算；
- 领域 Source of Truth、ADR 与 Playbook。

## 不得迁移为通用规则

任何特定产品的业务语义、技术栈边界、历史状态、凭据、用户数据策略、设备证据、供应商配置或人员授权。

采用 H-01 时，项目必须自行说明“实际运行载荷”是什么。例如原生应用可能需要同时固定主程序、扩展、
动态调试载荷和嵌入 framework；Web 项目可能固定部署产物与服务端 revision。KOS 不替项目猜测这些字段。

## KOS 2.2 Profile 边界

- `.kos/project.yaml` 是 legacy v1 Profile；`.kos/project.json` 是 v2 strict Profile。
- 两者不得隐式合并。存在 JSON 时，`legacy_yaml_policy` 必须明确 YAML 是 absent 或 ignored。
- `advisory` 只报告；`required` 必须由项目自己的 Upgrade Assignment 启用。
- Claim 和 Environment 由项目注册稳定 ID；通用 Kit 不包含产品语义。
- `extensions` 只能承载项目命名空间，不能覆盖 core 字段或产生授权。
