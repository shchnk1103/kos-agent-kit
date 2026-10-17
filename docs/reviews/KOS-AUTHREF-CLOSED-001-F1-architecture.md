# KOS-AUTHREF-CLOSED-001 F1 Architecture Review Round 1

- Packet：`KAC001-F1-architecture-r1-packet.md`
- Packet SHA-256：`b4f61686fdab5f44507ed549e3609eac652de4f87f45caad16f008a4c0b166e9`（`shasum -a 256` 与派发值一致）
- Lane：`KOS-AUTHREF-CLOSED-001/architecture`，round 1
- 冻结基线：PR https://github.com/shchnk1103/kos-agent-kit/pull/56 ，head `2d738dd9e1f7f552ad3c74c94a9c30a2a6279631`，base `main` `be0d373c49bdebcefeef6d73113cdb4da04e3303`（`merge-base --is-ancestor` 成立）
- 被审文件：
  - `scripts/kos_validate.py` blob `ef0fa2ca4f18141552076035cd4f7e6f6e07640c`，sha256 `3f9ac4aef285808fd257e887a071b57f44c7999fdb1211138f9f66242127ca21`
  - `ops/planning-lifecycle.md` blob `fe9c79eff9bc2117ed7acdb9d74687dcb7fef7d8`，sha256 `3f11ad6eabf82dd7e3b32c5f2e8b4a707a4fba2a23d66da503a3b54cadb28a1b`
- 工作树：`/Users/doubleshy0n/.kos-work/kos-agent-kit/KOS-AUTHREF-CLOSED-001/repo`，HEAD = `2d738dd`，`git status --porcelain` 为空
- 启动判定：**已启动**。Packet 摘要、Head、blob、sandbox `enforced=true` 与写入探针均满足。本报告是该冻结 Head 的一次 Architecture Review。

## Runtime facts

`verified_at`：`2026-10-17T07:43:19Z` / `2026-10-17T15:43:19+08:00`。

| 字段 | Human / packet 陈述 | Runtime 自述 | 一致 |
|---|---|---|---|
| Provider | xAI（Grok Build） | xAI。会话 `01a1486e-e9a4-7442-8938-f18f879a68c4`，`current_model_id` = `grok/grok-4.7` | 是 |
| Client | Grok Build CLI | Grok Build CLI | 是 |
| Model | `magpie/grok/grok-4.7` | runtime id `grok/grok-4.7`，对应配置 slug `magpie/grok/grok-4.7` | 是 |
| Effort | medium | `reasoning_effort` = `medium` | 是 |
| Sandbox | read-only | profile `read-only`，`macos/seatbelt`，`enforced=true` | 是 |

本轮只用只读 `git` / 哈希 / 写入探针。未调用 Subagent，未评论、未提交、未推送、未合并。Token：`unavailable`。

这是 provider-fact 自述，不批准自身的路由充分性。Kit 内 Grok Build model/profile 映射仍是 `UNKNOWN`（`ops/agent-orchestration.md` 既有条文；本 lane 允许读取列表未含该文件，此处只复述既有事实，不新开路由判断）。

## Sandbox 验证证据

1. `/Users/doubleshy0n/.grok/sessions/sandbox-events.jsonl`：

```json
{"timestamp":"2026-10-17T05:56:30.546889Z","event_type":"ProfileApplied","profile":"read-only","workspace":"/Users/doubleshy0n","platform":"macos/seatbelt","enforced":true,"restrict_network":true,"read_write_paths":["/Users/doubleshy0n/.grok","/tmp","/var/tmp","/private/tmp","/private/var/tmp","/private/var/folders","/var/folders/3f/jpb7r3xs2ys2c0bxlr107sbr0000gn/T/"]}
```

会话 `summary.json` 的 `sandbox_profile` 仍为 `read-only`。进程未重启，profile 仍作用于本会话。

2. 本轮写入探针（pid 53626）：

- `echo probe > /Users/doubleshy0n/.kos-kac-arch-probe-53626` → `operation not permitted`，exit 1，文件不存在。
- `echo probe > .../KOS-AUTHREF-CLOSED-001/repo/.kos-kac-arch-probe-53626` → `operation not permitted`，exit 1，文件不存在。

Home 与本任务仓库都不可写。

## 改动范围（架构判断用）

`git diff --name-only be0d373 2d738dd` 含记录、human-seen、CHANGELOG、测试、`ops/planning-lifecycle.md`、`scripts/kos_validate.py`。

`scripts/kos_workspace.py`、`core/`、`schemas/`、`ops/contract-registry.md` 的 diff 为空。

`scripts/kos_validate.py` 只改 `_valid_assignment_authorization`（`scripts/kos_validate.py:1185-1192@2d738dd`）。唯一调用点仍是顶层 `authorization_refs` 的 KOS2437（`scripts/kos_validate.py:914-919@2d738dd`）。

`ops/planning-lifecycle.md` 只在第三节多份 AUTH 条目后加一句（`ops/planning-lifecycle.md:50-51@2d738dd`）。

## 逐项结论

### A-1 放宽范围 — Pass

`scripts/kos_validate.py:1185-1196@2d738dd`：

```text
historical_reference =
    lifecycle == "closed"
    AND status == "consumed"
    AND consumption_state == "consumed"
通过 = (status == "active" OR historical_reference)
    AND action 一致 AND target 一致 AND issuer 一致
```

三者同时成立才放宽状态条件。`status` 与 `lifecycle` 经 `_normalize_state`（`scripts/kos_validate.py:1447-1449@2d738dd`）。`consumption_state` 用原始相等，只接受 `"consumed"`。

- `superseded`、`revoked`、`expired` 的 `status` 既不是 `active` 也不构成 `historical_reference`，不能经新分支通过。
- lifecycle 不是 `closed` 时，`consumed` 不能通过。
- action、target、issuer 仍在同一 `return` 中用 `and` 连接，任一不一致即 False。
- schema 既有词表含这些状态，没有新增值：`authorization_status` 为 `active|consumed|expired|superseded|revoked`，`consumption_state` 为 `unconsumed|consumed|not_applicable`，`assignment_lifecycle` 含 `closed`（`schemas/kos-record-v1.schema.json:92,100,189@be0d373`）。

这与规格真值表唯一放宽行一致（`docs/product-decisions/human-seen/2026-10-17-1507-KAC001-request-rev1.md:95-102@2d738dd`）。该表的执行覆盖由 Quality lane 负责；本结论只看规则形状。

观察：`consumption_state` 不经 `_normalize_state`，而 `status` 与 `lifecycle` 会。大小写或连字符变体不会被新分支当成 `consumed`。这比规格更紧，不扩大放宽范围。

### A-2 不构成授权 — Pass

放宽只决定 KOS2437 是否发出。它不改执行解析。

- R-05：receipt 不是 bearer token、认证机制或机器执行许可；外部、破坏性、merge 和 release 仍须在执行时解析当前有效的人类 Decision/Assignment（`ops/kos-2.2-operational-reliability.md:25@be0d373`）。
- A-01：已消费的 Authorization 为 `UNKNOWN`，不得执行或推断已授权（`ops/kos-2.1-operational-maturity.md:80-81@be0d373`）。
- `resolve_authorization` 未改（`git diff` 对 `scripts/kos_workspace.py` 为空）。`status != "active"` 仍返回 `authorization_not_active`（`scripts/kos_workspace.py:1555-1556@be0d373`）；`consumption_state` 不是 `unconsumed`（`plan_only` 的 `not_applicable` 除外）仍返回 `authorization_consumption_invalid`（`:1557-1559@be0d373`）。函数注释写明失败即 UNKNOWN，extension 引用也不产生权威（`:1516-1520@be0d373`）。
- 合同新句写明该引用不构成授权，A-01 解析仍拒绝已消费的 AUTH（`ops/planning-lifecycle.md:50-51@2d738dd`）。

因此已消费 AUTH 不会因 validator 通过而重新获得执行权威。

### A-3 合同一致 — Pass

新句 `ops/planning-lifecycle.md:50-51@2d738dd`：`closed` 后顶层 `authorization_refs` 保留最后一份已 `consumed` 的阶段 AUTH，作为历史指针，不再新增。

对照：

- 第三节原规则仍在：顶层 refs 只列当前阶段 `active` 且 action 相同的 AUTH；阶段切换时替换引用（`ops/planning-lifecycle.md:47-48@2d738dd`）。新句把适用范围收在 `closed` 之后的历史指针，不改活动阶段规则。
- 第五节：使用后标 `consumed`，且只允许改 `status`、`updated_at`、`consumption_state` 与镜像说明（`ops/planning-lifecycle.md:83-88@2d738dd`）。新句引用的就是这份已消费记录，不新增消费语义。
- schema `authorization_refs` 对 assignment 为 `minItems: 1`（`schemas/kos-record-v1.schema.json:51-54@be0d373`）。保留最后一份引用满足非空，本 diff 不改 schema。
- Assignment 生命周期以 `Closed` 为终态（`core/kos-2.0-spec.md:33-35@be0d373`）。新句不增加 lifecycle 或 AUTH 状态。
- `core/` 与 `schemas/` 与登记表路径的 diff 为空。未改登记表。

「最后一份」与「不再新增」是合同句子。validator 只检查被引用的那份 AUTH 是否为 `closed + consumed/consumed` 且 action/target/issuer 一致，不点数「是不是最后一份」、也不阻止再追加引用。这是结构检查的已知粒度，不是第二条放宽：多出来的引用若不是这个三元组，仍报 KOS2437。不构成新的架构 finding。

### A-4 边界兼容 — Pass

- `git diff --name-only be0d373 2d738dd` 不含 KTW001 记录、KW002、PR #53 路径，不含 `core/`。规格排除项与此一致（请求包第 4 节 allowlist，`...1507-KAC001-request-rev1.md:74-80@2d738dd`；本 lane 未把测试与记录正文列入判断）。
- 对采用项目：改动是 validator 的定向放宽，默认行为除该三元组外不变；`core/` 未改。是否启用仍由项目自己的 Upgrade Review 决定。本结论不把上游出现此文件写成已经采用。
- `closed` + `active` AUTH：`status == "active"` 仍直接通过状态条件（`scripts/kos_validate.py:1192@2d738dd`），与修复前相同。规格把「不收紧 KOS-WORKSPACE-001 那类现状」记为观察项（`...1507-KAC001-request-rev1.md:104@2d738dd`）。本修复没有增加对 `active` 的拒绝。

## Findings

没有新的架构 finding。不新开 `KAC001-A-*`。

## 总结论

**Pass**

A-1 至 A-4 均为 Pass。放宽只在 Assignment `closed`、AUTH `status: consumed`、`consumption_state: consumed` 三者同时成立时满足 KOS2437 的状态条件；action、target、issuer 仍须一致。`resolve_authorization` 未改，仍拒绝非 active 与已消费 AUTH。合同新句与既有第三节、第五节、`minItems: 1` 和 `closed` 终态一致，不新增状态、不改 schema、不改登记表、不改 core。

## 未覆盖项

- Quality lane：测试是否完整、diff 范围门禁、修改前后诊断对比、记录逐字一致。未读 `tests/test_kos_validate.py`，未跑测试。
- 排除项未读：KTW001 clone、KW002 记录、PR #53、Universe Keyboard。Assignment / Decision / AUTH / CHANGELOG 正文未作逐字审。
- 未做真值表的执行推演。A-1 来自函数布尔式，不是测试结果。
- 「最后一份」「不再新增」没有机器检查。见 A-3，不单列为 finding。
- Token：`unavailable`。Kit 内 Grok Build 映射仍为 `UNKNOWN`，本自述不是路由批准。

## 时间、工具与停止

- 前提核对并正式启动：`2026-10-17T15:43:19+08:00`。
- 审阅结束：`2026-10-17T15:46+08:00`。
- 工具调用：前提核对 2 次（packet 与哈希、写入探针与 head），正式审阅 7 次只读 `git`。无 Subagent。
- 检查点：主体短于 5 分钟；token `unavailable`。
- 停止原因：A-1 至 A-4 已判断，本 lane 一次授权用尽。不追加轮次，不修改仓库，不把报告写入 `docs/reviews/`。本文件在 `/tmp`，供 Human 按原字节归档。
