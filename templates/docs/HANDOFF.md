# 标准交接结构

每次跨角色或跨线程交接应包含：

1. **Scope**：目标与非目标；
2. **Ownership**：当前/下一负责人，以及文件、状态和副作用边界；
3. **Confirmed Facts**：仓库、配置、测试或实验已证实的事实；
4. **Applicable Contracts**：Assignment、ADR、Reading Map、Source of Truth、Playbook；
5. **Evidence**：文件、命令、日志、设备或复现步骤；
6. **Decision**：已决定和待决定事项；
7. **Required Verification**：接收者必须提供的证据；验证用 detached worktree 按 Kit `ops/agent-execution.md` 的归属约定创建和清理；
8. **Risks**：未验证条件、技术债和回滚点；
9. **Documentation Impact**：要更新的唯一权威来源，或无需更新的理由。

## Candidate-delivery facts（可选 P-01）

记录 `observed_at`、`local_head`、`published_head`、`hosted_ci_run_id/url`、
`hosted_ci_head/result`、`pr_state` 与 `comparison_basis`。只有
`local_head == published_head == hosted_ci_head` 的 `same-head` CI 结果才覆盖 local candidate。
缺少或不可解析信息为 `unknown`；local 是 published 的严格后继且 CI 绑定 published 为 `ahead`；
其余可解析组合为 `divergent`。后三种都必须写明“不覆盖 local candidate”。

## Final documentation validation（可选 D-01）

最终 Markdown/KOS 编辑后记录 final commit/tree digest、checker command/version、scope、
comparison baseline、time、exit code、result 与 output artifact pointer/summary。最终内容变化后必须重跑；
checker 缺失或失败不得形成 passing receipt。

## Backflow verification（可选 F01/F04/F05）

交付前可运行回流验证脚本并记录结果：使用的脚本与参数、受信根配置、manifest/profile 路径、
git HEAD、退出码、输出 JSON 摘要（status 与各项 item status）、运行时间与运行者。
不可机器验证的 `non_claims`（runtime_identity、independence、human_auth）保持 `UNKNOWN`，
不声称已验证。脚本只读、零写入；冻结工具的输出路径和原子发布结果应记录。
