# 项目 AI 协作规则

> 从 `project.yaml` 和项目权威文档恢复具体配置；不要把此模板视为项目事实。

## 开始前

1. 阅读本文件。
2. 阅读 `docs/KNOWLEDGE_INDEX.md` 与 `docs/ACTIVE_WORK.md`。
3. 按 `docs/READING_MAPS.md` 选择最接近的任务路径。
4. 正式工作前核对 Assignment；必填项为 `UNKNOWN` 时停止并交给 Product Lead。

## 不可绕过的边界

- 先确认输入、拥有状态、副作用、输出和验证方式，再提出改动。
- 已记录项目事实以权威来源为准；当前用户目标、纠正与已明确授权持续有效，模板不能扩大授权。
- 有权用户改变既有决定时，记录来源并完成适用的合同更新；不把指令当成旧 Gate 已通过的证据。
- 不得伪造测试、设备、性能、发布或人工批准证据。
- 不得让 Agent 自动作出 Product、Architecture 或 Quality 接受结论。
- 改动长期事实时更新唯一的 Source of Truth，并只在路由变化时更新索引。

## 可选执行卫生

采用项目可在 Upgrade Review 后应用 Kit 的 `ops/agent-execution.md`，明确阶段依赖、
验证证据复用与指令审查。未采用前不改变现有 Assignment；所有必填 UNKNOWN 仍阻止 Ready。

## 项目适配

在采用此模板后，将语言、代码可读性、隐私、安全、测试与发布规则替换为本项目的实际规则。
