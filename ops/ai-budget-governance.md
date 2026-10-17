# AI 调用预算治理（可选、流程级）

本页是 [`ops/agent-orchestration.md`](agent-orchestration.md) 的派发补充，不是新的角色体系，
也不是系统级强制预算控制器。它不修改 `core/`，不新增 schema 或 validator，不读取供应商额度接口。

冲突时优先级为：KOS 2.0 内核、项目已接受的 Decision / AUTH / phase doc、
[`ops/agent-orchestration.md`](agent-orchestration.md) 的 reviewer packet 与结论规则，然后才是本页。
本页不能取消、减弱或推迟任何已经写明的 Architecture、Quality、合并或 Release 门禁。

## 启用

- 默认不生效。项目在自己的 Upgrade Review 中写明采用本页之后，只对**此后新开的、并在
  Assignment 里写了 `ai_budget: opted_in`** 的工作生效。
- 上游合并或本文件出现在 Kit 里，不等于任何项目已经采用。
- 已 Active、已冻结 phase doc、或已签发 AUTH 的任务保持原规则。恢复这类任务时先核实执行环境，
  再按原 Decision / AUTH 处理；不要用本页追溯改写它们。
- 未 opt-in 时，协调者不得引用本页跳过审阅。

## 派发前规则

协调者（PM）是唯一派发者。Engineer、Architecture、Quality 不互相调用，也不再开 Subagent。

1. **先做确定性检查。** `git diff`、哈希、测试、静态检查和 check-runs 能判定的事项，不调用角色。
2. **按风险决定审阅。**
   - 纯记录或措辞，且不改行为、授权、删除、密钥或合并条款：0 次 Architecture，0 次 Quality。
   - 有行为变化：各 1 次增量审阅，只看变化路径、依赖和开放 finding。
   - 授权、删除、密钥、合并或 Release 条款：保持该任务已有的强制审阅，本页不缩减。
3. **复用未失效的审阅。** 报告 sha256、基线 commit、路径集合和 claim 都未变时，引用旧报告，
   不重新加载历史包，不新开一轮。基线或 claim 变了，才增加一轮，并延续同一逻辑 lane。
4. **阶段上限。** 一个 opt-in 阶段默认最多 1 次 Engineer、各 1 次增量 Architecture 与 Quality，
   外加该任务条款已经要求的 1 次 final-H。角色调用合计超过 4 次即暂停并报告。
   Minor / Note / Info 不再为了出新修订而追加调用。
5. **耗尽。** 到达 Assignment 写明的上限时停止。未完成的审阅记为 Partial / incomplete，
   不关闭 Gate，不降低证据，不把耗尽当成风险接受。追加次数只能由 Human 书面提高，不得自动续上。
6. **记录。** 每次角色调用记下时间、角色、目的、基线、停止原因和工具调用次数。
   拿不到 token 或订阅额度时写 `unavailable`。不得估算后写成实际用量。

这些规则是协调者在派发前执行的人工检查，没有机器拦截。

## 试算：纯文档任务（0 次角色调用）

输入：一个已 opt-in 的任务只改一处说明文字，diff 只有 `docs/example-note.md`，
无行为、无授权、无密钥、无删除、无合并条款。

确定性检查：`git diff --name-only` 只列出该文件；链接或拼写检查由脚本完成。
没有新的行为 claim。

结果：Engineer 0，Architecture 0，Quality 0。引用既有文档审阅（若 sha、基线、路径、claim 未变）。
token 记 `unavailable`。不派发 Subagent。

该试算不证明实现代码、测试失败或授权文本也可以 0 次审阅。
