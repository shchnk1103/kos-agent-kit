# One-Link Bootstrap Contract

当用户在**已打开的目标项目工作区**中只提供本仓库地址时，AI 必须把本文件视为 KOS 初始化请求，并按以下合同工作。

```text
https://github.com/shchnk1103/kos-agent-kit
```

这条地址不意味着该 Kit 获得目标项目的无限权限；它只触发下述受限初始化流程。

## 先决条件

1. 当前工作区必须是目标项目，而不是 KOS Agent Kit 本身。
2. AI 必须能够读取本 Kit 的已发布 GitHub Release。无法读取私有仓库或无法确定 Release 时，停止并报告访问缺口。
3. AI 必须先解析最新稳定 Release，记录实际采用的 tag；不得把浮动 `main` 当作可审计采用版本。

## 默认授权范围

用户只提供本地址时，AI 被授权在**当前目标项目**内：

- 只读盘点代码、现有文档、测试/CI 配置、ADR、任务与发布路径；
- 新建 `.kos/` 及 KOS 模板尚不存在的文档；
- 为可从仓库确认的事实填写 Profile、Knowledge Index、Reading Maps 和 Playbook 路由；
- 生成 `docs/kos/BOOTSTRAP_REPORT.md`，列出已确认事实、保留的 `UNKNOWN`、风险与待人类决定项；
- 运行 Kit 的只读结构校验，并如实报告未运行的项目验证。

## 默认禁止事项

除非用户再作出明确授权，AI 不得：

- 修改业务代码、测试、CI/CD、依赖、构建设置、密钥或外部服务；
- 覆盖、移动或删除既有 `AGENTS.md`、ADR、Assignment、产品决定或领域 Source of Truth；
- 猜测 Product Approver、Architecture Steward、Quality Reviewer、验收标准或发布决定；
- 将仪表盘、搜索结果、历史对话或模板文本误写为项目事实；
- 创建外部仓库、Issue、PR、Release，或推送任何提交。

已有治理文件与模板冲突时，现有项目的权威文件优先。AI 必须在 Bootstrap Report 中列出冲突，停止该冲突部分，而不是覆盖它。

## 必须执行的流程

1. 读取本文件、采用版本的 `core/`、`ops/` 与 `templates/`。
2. 阅读目标项目的现有 Agent 指令与顶层导航；先进行只读盘点。
3. 建立“项目事实 / 模板默认值 / 未知项”三栏清单。
4. 仅在默认授权范围内创建或补充 KOS 文件；未知的权威、人员、外部 Gate 和验证命令保留 `UNKNOWN`。
5. 写入 Bootstrap Report，包含所用 Kit tag、路径、来源、未决事项与建议的下一授权。
6. 运行结构校验。若需要迁移文档、修改既有治理事实或启用上游提醒工作流，先要求用户的单独授权。

## 完成定义

“初始化完成”只表示 KOS 路由、Profile 骨架和未知项已被可审计地建立。它不表示 Assignment 已 Ready、产品已接受、质量已通过，或项目已采用任何未来 Kit Release。

后续由项目的人类 owner 填写 `UNKNOWN`，确认治理文件的 Source of Truth，并决定是否启用升级提醒、文档迁移或提交发布。
