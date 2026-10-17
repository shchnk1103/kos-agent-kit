# KOS-TASK-WORKSPACE-001 P1a Architecture Review Round 1

- Packet：`KTW001-P1A-architecture-r1b-packet.md`
- Packet SHA-256：`2311d9fc907e79004d19f45aa2f442723c4cd16b611c363b1891594f1b59081e`（`shasum -a 256` 与派发值一致）
- Lane：`KOS-TASK-WORKSPACE-001/architecture`，round 1
- 冻结基线：PR https://github.com/shchnk1103/kos-agent-kit/pull/55 ，head `3643a73ba9e90ee14efa2f2a8ca121a7baee69cb`，base `main` `72c73790b72d1f6dd5cea2b485e9d96b280142b2`（`merge-base --is-ancestor` 成立）
- 被审文件：`ops/task-workspace.md`，blob `9700828b457ce140b6c1944081b55087dded4307`，sha256 `07941a865a5e6970d73582e4b4500b34fd6c38eec6539d8108a55949dcb37682`（`git rev-parse` 与 `git show | shasum -a 256` 与 packet 一致）
- 工作树：`/Users/doubleshy0n/.kos-work/kos-agent-kit/KOS-TASK-WORKSPACE-001/repo`，分支 `kos-task-workspace-001/p1a`，HEAD 等于冻结 commit，`git status --porcelain` 为空
- 上下文文件相对 base 的 diff：空（`core/`、`ops/` 引用文件、HANDOFF 模板、KW002 plan 均未改）
- 启动判定：**已启动**。Runtime、sandbox `enforced=true`、packet 哈希、Assignment 运行环境前提均满足。本报告是该冻结 Head 的一次 Architecture Review。

## Runtime facts

`verified_at`：`2026-10-17T05:57:18Z` / `2026-10-17T13:57:18+08:00`（探针与会话事实；审阅结束时刻见文末）。

| 字段 | Human 陈述 | Runtime 自述 | 一致 |
|---|---|---|---|
| Provider | xAI | xAI。会话 `events.jsonl` `turn_started.model_id` = `grok/grok-4.7`；`config.toml` 中 `magpie/grok/grok-4.7` 的 `model` = `grok/grok-4.7`，`name` = `Grok 4.7 · Grok (SuperGrok)` | 是 |
| Client | Grok Build CLI | Grok Build CLI。`GROK_AGENT=1`，`prompt_context.system_prompt_label` = `Grok`，`summary.agent_name` = `grok-build-plan` | 是 |
| Model | `magpie/grok/grok-4.7` | 路由 slug `magpie/grok/grok-4.7`；运行时 model id `grok/grok-4.7`。`summary.json` `current_model_id` = `grok/grok-4.7` | 是（slug 与 runtime id 是同一配置项的两层名字） |
| Effort | medium | `summary.json` `reasoning_effort` = `medium`；`config.toml` `default_reasoning_effort` = `medium` | 是 |
| Sandbox | `read-only` | profile `read-only`，平台 `macos/seatbelt`，`enforced=true`（见下节） | 是 |
| Session | （未要求预填） | `01a1486e-e9a4-7442-8938-f18f879a68c4` | — |

可用工具（本会话实际暴露，审阅中仅使用只读类）：`read_file`、`grep`、`run_terminal_command`（只读 git / 哈希 / 写入探针）。未调用 Subagent、未评论 PR、未提交、未推送、未合并。Token 用量：`unavailable`。

这是 provider-fact 自述，不批准自身的路由充分性（`ops/agent-orchestration.md:290@72c7379`）。

Assignment 前提（`docs/assignments/KOS-TASK-WORKSPACE-001.md:105-113@3643a73`，对应 `ops/agent-orchestration.md:320-325@72c7379`）：Grok Build 的 Kit 内 model/profile 映射仍是 `UNKNOWN`，不得由本 runtime 自行把该映射标成已批准。本次启动依据是 Human Product Lead 在本消息中的条件授权：点名 provider、client、model、effort、`read-only` sandbox，并要求以 `sandbox-events.jsonl` 的 `enforced=true` 为门。该授权只覆盖这一冻结 Head 的一轮。`sandbox_profile: off` 未使用。

## Sandbox 验证证据

1. 事件日志（不是配置声明）：

`/Users/doubleshy0n/.grok/sessions/sandbox-events.jsonl` 唯一一行：

```json
{"timestamp":"2026-10-17T05:56:30.546889Z","event_type":"ProfileApplied","profile":"read-only","workspace":"/Users/doubleshy0n","platform":"macos/seatbelt","enforced":true,"restrict_network":true,"read_write_paths":["/Users/doubleshy0n/.grok","/tmp","/var/tmp","/private/tmp","/private/var/tmp","/private/var/folders","/var/folders/3f/jpb7r3xs2ys2c0bxlr107sbr0000gn/T/"]}
```

会话 `summary.json` 同时记录 `"sandbox_profile": "read-only"`。`~/.grok/sandbox.toml` 为空，没有用自定义 profile 放宽写入面。

2. 写入探针（本会话内执行）：

- `echo probe > /Users/doubleshy0n/.kos-arch-review-probe-85036` → `(eval):1: operation not permitted`，exit 1，文件不存在。Home 与 KOS 仓库均在 profile 的写入面之外。
- `echo probe > /tmp/kos-arch-probe-$$` → 成功，随后删除。与 read-only profile「只写 `~/.grok/` 与临时目录」一致（`~/.grok/docs/user-guide/18-sandbox.md`）。

macOS 上 `restrict_network: true` 对子进程是 no-op（同一文档）。本轮没有用网络改仓库；规格均从本地冻结 commit 读取。

## 逐项结论

### A-1 定位 — Pass

`ops/task-workspace.md:3-4,13-19@3643a73`：Optional ops、默认不生效、Upgrade Review opt-in、只覆盖此后新开且 Assignment 写明采用的任务；声明不是 Source of Truth、不是实时共享；不新增角色、生命周期、schema、Profile 字段、分支规范或锁；不改 `core/`、schema v1 或 validator 默认行为。

对照：

- 单一 Source of Truth 与事实优先级：`core/kos-2.0-spec.md:9,42-48@72c7379`。冲突时以 Assignment envelope 与 A-01 为准：`ops/task-workspace.md:10-11,18@3643a73`，A-01 定义在 `ops/kos-2.1-operational-maturity.md:72-84@72c7379`。
- 导航不复制实质规则、索引不与 Owner Source 竞争：`core/kos-2.0-spec.md:10@72c7379`，`core/documentation-governance.md:5-7@72c7379`。BRIEF 被写成交接索引，第九节写明 BRIEF 与 log 不是 Assignment History、Review、Evidence 的 owner（`ops/task-workspace.md:136@3643a73`）。
- 一次 Assignment 不创建长期角色：`core/kos-2.0-spec.md:12@72c7379`，`core/permanent-roles.md:3@72c7379`。本合同使用既有角色名，没有新角色。

### A-2 BRIEF 与 R-07 — Pass

`ops/task-workspace.md:25,32-41@3643a73`：BRIEF 是 `templates/docs/kos/HANDOFF_SNAPSHOT.md` 的实例；状态类字段写成 `观测值 @ path@commit`，commit 必须是写入前已存在的提交；只记录决定的指针，不复制 Decision、AUTH 或 Review，不产生授权。

对照：

- R-07：Handoff Snapshot 提供当前合法动作、已完成输出、开放 Gate、证据、环境、未消费授权和下一安全动作，二者本身均不创建授权（`ops/kos-2.2-operational-reliability.md:31-33@72c7379`）。模板末句同样写明不创建 Assignment、授权或 Gate 结论（`templates/docs/kos/HANDOFF_SNAPSHOT.md:22@72c7379`）。附加字段 `based_on`、`snapshot_rev`、`log_cursor`、`read_on_demand` 是快照定位，不是第二套交接合同。
- 状态归属：plan 只拥有阶段定义，Assignment envelope `current_phase` 拥有当前阶段状态（`ops/planning-lifecycle.md:106-109@72c7379`）。恢复前置条件 5 要求 envelope 的 `lifecycle` 与 `current_phase` 和 BRIEF 观测值相同，否则停止并以 Assignment 与 frontier 为准（`ops/task-workspace.md:106,116-117,129@3643a73`）。BRIEF 因此是带出处的观测，不是状态 owner。

### A-3 角色与 writer — Pass

`ops/task-workspace.md:69-82@3643a73`：Program Coordinator 维护 BRIEF、只记录指针、不获得决定权；同一时刻一个 writer；`docs/tasks/<TASK-ID>/` 是 writer lease 的一个可变责任区；writer 只经 `HANDOFF` → `ACCEPT` 转移；冲突、拒推或第二个 writer 时停止，禁止自动或静默合并。Reviewer 不提交、不改 BRIEF。

对照：

- 权威分离：Program Coordinator 拥有状态汇总、完整性和交接，不得替代授权、接受或所有者选择（`core/kos-2.0-spec.md:11,26@72c7379`）。
- Writer lease：一个可变责任区同时只有一个 writer；lease 记录精确路径、冻结基线、writer、获取时间、释放点与 receiver 确认（`ops/agent-orchestration.md:113-114,177@72c7379`）。`ACCEPT` 是 receiver 确认。`W` 与 `P` 由读取方从 `H` 的 `log.md` 推出，不另建角色（`ops/task-workspace.md:55-57@3643a73`）。
- 非 `W` 不提交：Reviewer 与 Executor 不向 `docs/tasks/` 提交，`P` 的接收方提交 `ACCEPT` 除外；`REVIEW` / `PROGRESS` / `BLOCKER` 由 `W` 代为追加并写 `by: <lane>`（`ops/task-workspace.md:59-61,73-75@3643a73`）。这满足 Human 第 1 轮处置第 5 点：合法 Reviewer 记录不迫使 Reviewer 成为第二个 writer。
- 独立性：Reviewer 保持只读，与「独立性相对于执行」一致（`ops/agent-orchestration.md:31-32@72c7379`）。

### A-4 恢复判定的权威边界 — Pass with conditions

顺序表 `ops/task-workspace.md:96-129@3643a73`：

- 动手前授权只来自核对过的 frontier，不以 BRIEF 为准（`:129`），并指向 A-01（`:10-11,18`）。前置条件 6 要求被引用 AUTH 仍为 `active`、未消费、未过期且 scope 覆盖下一步（`:107`）。A-01 对无法解析、过期、已消费、被替代或范围扩大一律 `UNKNOWN` 并禁止执行（`ops/kos-2.1-operational-maturity.md:80-81@72c7379`）。
- 第 1 行分叉或不线性则停止；第 2 行 envelope 不一致、AUTH 失效、log 不可解析、`W`/`P` 不唯一或违反写入规则则停止。前置条件 1、2 不成立同样停止（`:125`）。
- 第 3–8 行按有无 `P`、`P` 是否指向本 lane、`W` 是否本 lane 划分。有 `P` 且 `H != S` 停止；`P` 指向其他 lane 或 `W` 不是本 lane 时只能读。第 6 行（writer 本人恢复）允许继续且不需要再次 `ACCEPT`，但「继续」仍落在 `:129` 之下：frontier 才是动手授权。BRIEF 与 log 不因此获得 Assignment/AUTH 之上的权威。
- Q-1：无 `P` 且 `W` 是本 lane 时，`CHECKPOINT` 之后的 writer 可以经第 6 行恢复；`docs/tasks/` 上的变化限于 `W` 对 `log.md` 的追加或 Human 署名，否则第 7 行按第二个 writer 停止。
- Q-2：第 4 行（有 `P`、指向本 lane、`H != S`）与第 5 行（`P` 指向其他 lane）以及第 7/8 行互斥；`:125-126` 声明恰好命中一行。

条件（非失败）：

- **KTW001-P1A-A-1（Low）** `ops/task-workspace.md:78-79,118-121@3643a73`。lease 正文要求记录获取时间、释放点与 receiver 确认（`ops/agent-orchestration.md:113-114@72c7379`）。本合同把 `ACCEPT` 当作确认，把 log 的 ID 与时间当作记录，但没有把「获取时间 / 释放点」写成 `HANDOFF`/`ACCEPT` 的必填字段。架构上没有第二个 writer，也没有把 log 提升为授权；字段完整度留给 Quality 或后续文字修订。不阻塞本 claim。
- **KTW001-P1A-A-2（Low，non-claim）** `ops/task-workspace.md:81-82,137@3643a73`。lane 身份自报，并明确这不是认证、可以冒用，威胁模型与 L-02 相同（`ops/workspace-resources.md:347-350@72c7379`）。对「自报是否足够」这一 non-claim：足够。它没有被写成安全边界。

### A-5 边界兼容 — Pass

- AI 预算：第九节写明互不修改对方的规则（`ops/task-workspace.md:138@3643a73`）。预算页不能取消 Architecture/Quality/合并/Release 门禁，冲突时内核、Decision/AUTH、orchestration 优先于预算页（`ops/ai-budget-governance.md:6-8@72c7379`）。同步点「预算将尽」只是检查点触发，不改预算规则，也不把耗尽当成授权。
- 资源种类与台账：`carrier_prefix` 只出现在分支发现的第一查找项，且限于启用 L-01 时（`ops/task-workspace.md:88@3643a73`）。台账侧 `carrier_prefix` 是 head 分支名前缀与承载 PR 列举依据（`ops/workspace-resources.md:238-243@72c7379`）。本合同不新增资源种类，也不新增台账行或 reconcile 义务。`:136` 不把 BRIEF/log 写成那些记录的 owner。
- KW002 W2：`docs/design/kos-workspace-002-plan.md:19@72c7379` 计划在 Profile 增加 `workspace_roots`。本合同 V0 写明不新增 Profile 字段（`ops/task-workspace.md:3-4,19@3643a73`），没有提前加入该字段。
- 不变式 7：会话不是 handoff 来源；跨供应商继续必须能由仓库记录与冻结输入重建（`ops/agent-orchestration.md:38@72c7379`）。V0 规定只有提交并推送的内容才算交接，未推送的工作对接收方不存在（`ops/task-workspace.md:17,134@3643a73`）。恢复读取的是分支上的 BRIEF、log 与 Assignment/AUTH，不是聊天会话。

## Findings

| ID | 严重度 | 位置 | 结论 |
|---|---|---|---|
| KTW001-P1A-A-1 | Low | `ops/task-workspace.md:78-79,118-121@3643a73` | lease 的获取时间与释放点没有写成条目必填字段。不改变单 writer，不提升 log 的权威。 |
| KTW001-P1A-A-2 | Low | `ops/task-workspace.md:81-82,137@3643a73` | lane 自报冒用已作为 non-claim 写明，与 L-02 6.5 一致。记录在案，不要求本轮改合同。 |

没有 Medium 或 High 的架构 finding。

## 总结论

**Pass with conditions**

A-1、A-2、A-3、A-5 为 Pass。A-4 的授权边界成立：失效、不一致、分叉、未知都先停止；第 6 行恢复不让 BRIEF 或 log 超越 Assignment/AUTH。条件是 A-1 与 A-2 两条 Low：字段完整度与已声明的自报 non-claim。二者都不构成架构失败，也不授权 Executor 在没有新的 Human 处置时改合同。

本结论只覆盖上述架构 claim。它不覆盖文字、链接、命令能否执行、测试、diff 范围或 Q-4。

## 未覆盖项

- Quality lane 范围：文字、链接、命令语法、测试、diff 范围、记录逐字一致、Q-4 环境证据。未重跑测试，未读测试 diff。
- 排除项未读：KW002 除 W2 行以外的记录、PR #53、其他 Assignment 历史、Universe Keyboard 仓库。
- `contract-registry.md` 未列入允许读取列表。A-01 只对照 `ops/kos-2.1-operational-maturity.md:72-84@72c7379`。未审「本文件是否已登记为新合同条目」。
- 未用表格推演去覆盖恢复表的每一行组合；结论来自条文与互斥声明，不是执行测试。
- 未访问 GitHub，未评论、未 approve、未 merge。
- Kit 内 Grok Build adapter 映射仍是 `UNKNOWN`（`ops/agent-orchestration.md:320-325@72c7379`）。本轮不把 runtime 自述写成路由批准。
- Token：`unavailable`。

## 时间、工具与停止

- 前提核对完成并正式启动：`2026-10-17T13:58+08:00` 前后（sandbox 事件 `2026-10-17T05:56:30Z`，哈希核对 `2026-10-17T05:57:18Z`）。
- 审阅结束：`2026-10-17T14:05+08:00`。
- 工具调用：前提核对阶段约 8 次；正式审阅阶段的只读 `git show` / `git grep` 约 14 次。无 Subagent。
- 检查点：审阅主体短于 5 分钟一档的重复记录；token `unavailable`。
- 停止原因：A-1 至 A-5 已判断，授权范围用尽。不追加轮次，不修改仓库，不落库到 `docs/reviews/`。本文件在 `/tmp`，供 Human 按原字节归档。
- 需要扩围才会打开的项：合同登记表、恢复表的可执行推演。未自行扩围。
