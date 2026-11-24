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

## 可选回流验证（F01/F04/F05）

采用项目可启用 Kit 的回流验证脚本，在交付前机器检查导航路由、冻结输入和报告断言：

- **F01 导航检查**（`scripts/kos_navigation_check.py`）：验证 `nav_profile.json` 的入口、
  阅读地图和路由在受信根下存在且无环；只读、零写入。
- **F04 输入验证与冻结**（`scripts/kos_verify_inputs.py`、`scripts/kos_packet_freeze.py`）：
  按 manifest 逐项校验受信根文件的 SHA-256 与 git HEAD；冻结以独占临时文件 + 原子硬链接发布，
  不覆盖既有文件。
- **F05 报告与身份检查**（`scripts/kos_report_check.py`、`scripts/kos_identity_check.py`）：
  按断言 profile 检查报告中的字面量、SHA-256、计数和 git HEAD；独立校验提交者/作者身份。
  不可机器验证的事实标记为 `UNKNOWN`，不声称已验证。

路径安全原语（`scripts/kos_path_safety.py`）共享于以上工具：拒绝符号链接、拒绝 `..` 越界、
仅接受常规文件、写端用 `O_CREAT|O_EXCL|O_NOFOLLOW` + `linkat` 原子发布。

## 项目适配

在采用此模板后，将语言、代码可读性、隐私、安全、测试与发布规则替换为本项目的实际规则。
