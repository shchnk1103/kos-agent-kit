我作为 Human Product Lead，已阅读并核对
KOS-AUTHREF-CLOSED-001 F1 授权请求包 Rev 1。

我逐字确认该 Rev 1 文件，SHA-256：
2e6cedd6b58084d412d9da0f510971224c9233f7c4fc5eb211b13aae7aa2a86e

正式确认：

1. 采用 F-01 第六节 Fast Path，
   适用理由为“单阶段且根因明确的修复”，
   不是 docs-only。

2. Executor：
   Claude 新的独立执行会话。

3. Quality Reviewer：
   Codex Desktop，Human 选择 GPT-6.1 Sol / Low。

4. Architecture Reviewer：
   Grok Build CLI，
   magpie/grok/grok-4.7，medium，
   必须使用可验证的 read-only sandbox。

5. 接受 Rev 1 第 4–6 节的实施范围、
   真值表、安全边界与验收要求。

据此批准签发本任务的 Assignment、
Product Decision 和 AUTH。

本次仅授权启动 1 次 Executor 实施调用。
Quality、Architecture 和最终记录归档
暂不立即派发，需后续明确指令。

实施时补充两项要求：

A. 修复前后诊断对比应使用固定的输入集合。
   KOS2437 必须在目标 closeout 场景消失。
   其他既有诊断不得被错误消除。
   F1 新增治理记录产生的诊断单独列出，
   不机械要求全局诊断总数恒定为 146。

B. 现有 kos_plan_check --fast-path
   不支持该类修复时，如实记录工具限制。
   不得将未执行或不适用的机器检查标记为 Pass。
   Fast Path 资格以本次 Human 确认和
   Decision 中的逐项证据为准。

开始执行前核对：
- origin/main 必须等于 Rev 1 冻结基线。
- 不得与 KW002 的冻结写入范围冲突。
- 不得触碰 KTW001 暂存的 closeout 修改。

其他要求：
- 保持实际授权解析器的 fail-closed 行为。
- 不修改历史 P1a AUTH、Schema 或 registry。
- 不修改 KW002、PR #53 或采用项目。
- 不启动 Subagent 或额外审阅。
- 不授权 merge、删除分支、tag 或 Release。

完成一次实现提交并打开 PR 后停止。

请报告：
- PR URL 和 Head SHA
- 修改路径与验证结果
- 新增测试的正反例结果
- 授权解析器未被修改的证据
- 后续独立审阅所需的冻结 Packet

完成后等待我的 Reviewer 派发决定。

KTW001 的 M-02 closeout 继续暂停，
现有本地资源与暂存修改全部保留。
