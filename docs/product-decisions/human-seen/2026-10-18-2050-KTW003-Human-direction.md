（Coordinator 注：本文件按时间顺序逐字转录 Human 关于 KOS-TASK-WORKSPACE-003 的三条会话消息。转录来自会话原文；文件名时刻 2050 是 Coordinator 观测到的转录落盘时刻（+08:00），不是任何一条消息的发送时间。三条消息都是方向或批准，不是对最终记录的确认；对最终记录的确认见 Human-confirmation 文件。）

========== 消息 1：产品方向 ==========

KOS Task Workspace — Minimal Continuity Upgrade

Human Product Direction

KTW002 P1b 已完成 Partial Close。经过讨论，我决定推进一次最小范围的 KOS Task Workspace 能力改进。

核心目标：让任务独立于 AI Agent，使 Codex、Claude、Grok Build、Grok Bot 等工具能够根据 Task ID 和持久化记录接续同一任务。

这次改进服务于 Universe Keyboard 的实际开发，不是为了追求 KOS 治理体系的完整性。

1. 工作模式

* 唯一 Human Product Lead，多个不同厂商的 AI Agent。
* 任务开始前，Human 与 AI 共同制定分阶段 Plan。
* 阶段可以根据实际结果调整。
* 授权范围内的低风险操作由 AI 自主推进。
* 目标、权限、架构、安全边界及发布相关重要变更需要 Human 批准。
* 阶段与角色不绑定特定厂商或模型。
* 同一阶段允许不同 Agent 接力。
* Human 保留最终验收、合并及发布权。

2. 本次只完善四项能力

A. Task ID 恢复

定义统一且轻量的任务定位与恢复步骤。

Agent 获得 Task ID 后，在可访问的仓库或 Workspace 中定位任务资料，读取最新 BRIEF、log、AUTH、Plan 和必要证据。

不能假设所有 Agent 都能直接访问本地文件。

不新增数据库或独立任务管理服务。

B. 动态阶段计划

复用现有 Plan 和 BRIEF，明确当前阶段、目标、完成条件和下一步。

允许 AI 在原始授权范围内调整阶段实施细节。

超出授权的实质性调整必须交由 Human 批准。

不建立新的复杂 Phase 状态机。

C. 持续 Checkpoint

复用现有 BRIEF、log 和 CHECKPOINT。

在重要进度变化、阶段完成、准备交接时记录：

* 当前阶段和进度。
* 已完成事项及可复核证据。
* 未完成事项。
* 当前 Git HEAD。
* 已知风险、阻塞和下一步。
* 需要 Human 决定的事项。

无需每个命令都记录，也不保存完整聊天历史。

D. 跨 Agent 接力

最小修复 Q-01、Q-02：

* 澄清 HANDOFF 释放写入权限和 ACCEPT 获得权限的准确时点。
* 以远端权威任务记录判定当前 Writer，Assignment/BRIEF 的镜像不能单独授予写入权。
* 正常交接在既有授权范围内按协议执行。
* 额度耗尽、会话丢失等无法正常 HANDOFF 的情况，由 Human 确认旧执行者停止并授权异常接管。
* 无法确认唯一 Writer 时停止写入。

对于 Quality Review，区分协作式接续审阅与独立审阅，不能混淆两者的结论。

3. 实施边界

优先修改现有 KOS 文档和规则。

请尽量控制为一个独立的小 PR，不依赖或修改 PR #59。

不新增：

* Agent 自动路由或额度监控。
* 复杂权限基础设施。
* 新数据库或任务调度服务。
* 多轮专用审阅和大型试点。
* 大范围 schema 改造。

只增加验证上述规则所必需的最小检查。

KTW002 原始结论、Gate 和审计记录保持不变。

4. 在 Universe Keyboard 中实际使用

完成最小 Kit 修改后，选择一项新的真实键盘开发任务试用。

现有 Worktree 和正在执行的任务全部保持原状。

试用应覆盖：

1. Human + AI 制定阶段计划。
2. Agent 根据 Task ID 恢复当前状态。
3. 在开发过程中持续保存 Checkpoint。
4. 需要时跨 AI Agent 接力。
5. 完成测试，由 Human 验收。

不刻意安排 Codex → Claude → Grok 等完整交接链，不进行新的大型治理验证。

真实开发中发现问题，再针对问题修复。

5. 本次交付要求

请基于现有 KOS 实现，确定这四项能力分别需要修改哪些现有文件，区分已经支持的能力和必须补齐的缺口。

给出最小文件变更清单和执行顺序，优先复用既有合同，避免重复实现。

本次先提交变更范围供 Human 确认；不修改 Universe Keyboard、不合并 PR、不启动新的试点。

核心原则：Minimum Viable Governance。

任务能够恢复、进度能够接续、写入权不会冲突、Human 能控制关键决策，就已经满足第一版实际使用目标。

不要为尚未在真实开发中出现的问题提前建设复杂解决方案。

========== 消息 2：范围批准 ==========

KOS Task Workspace — Minimal Continuity Upgrade：Human Scope Approval

我确认批准当前最小优化范围，采用以下三个决定：

1. Kit PR 记录流程

选择方案 (a)：精简完整流程。

使用一份 Assignment、一份合并 Approach/Plan Decision 和一份单阶段 AUTH。

不建立治理例外，不增加其他审批层级。

2. 异常接管

有条件接受 Human 签署 HANDOFF、新 Agent ACCEPT 的方案。

必须满足：

* Human 确认旧 Agent 已停止执行。
* 新 Agent 核对最新远端 HEAD 和 Writer 状态。
* Human HANDOFF 成功推送后，旧执行者不得继续写入。
* 新 Agent 在 ACCEPT 成功推送前不得修改任务代码。
* 无法确认唯一有效 Writer 时停止。

这是一项协议约束，不宣称已经实现操作系统或 Git 服务端的强制排他锁。

3. Review 标签

接受 independence: independent | collaborative。

跨厂商不自动等于独立。

继承其他 Agent 已形成的审阅结论或 Findings，属于 collaborative review。

请优先使用现有合同允许的表达方式。如果新增字段需要修改 schema 或 validator，请先报告，不要自动扩大修改范围。

4. Task ID 恢复

以当前仓库作为默认上下文。

Agent 获得 Task ID 后，应自行定位授权、计划、BRIEF、log 和最新权威状态。

无法访问本地仓库时，可以通过其他已授权的只读来源恢复。

不建立全局任务数据库。

找不到唯一权威任务记录时停止。

5. 修改范围

同意 Kit 只进行一个独立的小 PR。

目标仍然是：

* Task ID 恢复
* 动态阶段计划
* 持续 Checkpoint
* 跨 Agent 接力与异常接管
* Q-01、Q-02 澄清

不新增系统基础设施，不开展新的大型试点。

PR #59、KTW002 Partial Close、Open Gate 和所有已有 Findings 保持不变。

6. 下一步

现在请准备必要的三份最简治理记录及实际合同修改草案。

优先复用现有规则，避免新增文件类型。

先展示修改摘要、预计 diff 范围及可能的合同冲突。

此次只授权准备草案，不授权直接修改仓库、创建 PR、合并或修改 Universe Keyboard。

完成后等待我确认，随后尽快进入实际实施。

========== 消息 3：KTW003 Human Decision（两项最终调整）==========

KOS Task Workspace — KTW003 Human Decision
我确认接受本次 Minimal Continuity Upgrade 的技术修改范围。
目标仍然是以最小成本完善 Task ID 恢复、动态阶段计划、持续 Checkpoint 和跨 AI Agent 接力，让这些能力尽快用于 Universe Keyboard。
对当前草案提出两项最终调整：
1. 记录流程
不使用存在适用性争议的 Fast Path。
采用你提出的精简标准流程，补充必要的 Plan Approval Decision 和 Phase Decision。
两份记录保持最简，不引入新的审阅流程或额外实施阶段。同步更新 AUTH allowlist、Request Package 和预计文件变更清单。
2. 异常接管
修正关于旧 Executor 后续 Push 必然被阻止的描述。
明确 Git non-fast-forward 保护和第八节检查不能构成强制排他锁。
Human 必须确认旧执行者已经停止，才能授权新 Agent 接管。无法确认时停止写入。
不为此新增锁服务或其他基础设施。
其余合同修改方向全部认可。
请据此完成最终草案和必要治理记录。
不需要重新设计架构，不增加新的测试矩阵或多轮 AI Review。
完成后提供：

* 最终文件变更清单。
* 合同修改摘要。
* 测试结果。
* Executor 执行指令。

实施仍使用一个独立的小 PR，不修改或合并 PR #59，不触碰 Universe Keyboard。
本次批准技术方向及最终草案准备；实际仓库写入、提交和 Push 仍需我的单独授权。
完成后停止，等待执行授权。
