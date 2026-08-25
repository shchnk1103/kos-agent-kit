# Human-operated Evidence Run

> 本模板用于采用 KOS 2.1 H-01 的项目。复制后必须用项目事实替换全部占位值；任何关键字段仍未决时，
> 不得开始人工步骤。

## Authority And Budget

| Field | Value |
|---|---|
| Run ID | {{REQUIRED}} |
| Assignment / Product Decision | {{REQUIRED}} |
| Human Dependency | {{REQUIRED}} |
| Human round budget | 1 |
| Current round | 0 |
| Round consumption rule | One bounded human instruction consumes one round when execution starts, regardless of outcome |
| Round extension authorizer | Not issued |
| Round extension authorization ref | Not issued |
| Round extension new budget | Not issued |
| Round extension issued at | Not issued |
| Stop / Hold owner | {{REQUIRED}} |

人工轮次预算只是次数上限，不授权第一次或任何一次人工操作。每次人工动作和每个非只读机器操作仍须
引用覆盖其目标与副作用的有效 Assignment / Decision 授权。多个动作不得合并解释为一轮；人工动作开始
前的机器失败不消耗轮次，动作开始后即使取消、失败或作废也已消耗一轮。没有扩展时四个 extension
字段必须统一填写 `Not issued`；签发扩展时四项必须同时填写，new budget 必须等于当前预算，issued at
必须是带时区的 ISO-8601 时间。

## Immutable Run Manifest Reference

| Field | Value |
|---|---|
| Manifest pointer | {{REQUIRED}} |
| Manifest ID | {{REQUIRED}} |
| Manifest version | {{REQUIRED}} |
| Canonical digest | {{REQUIRED}} algorithm:digest |
| Frozen at | {{REQUIRED}} ISO-8601 |
| Supersedes manifest / run | None |

manifest 是独立冻结对象；本运行记录只引用它。冻结后任何字段变化必须创建新 run，或显式 supersede
旧 manifest，不能在追加 receipt 时原地改写。以上表格是由冻结 manifest 和 receipt 派生的非权威
mirror；任何不一致都必须由校验器 fail closed。

## Command Side-effect And Authorization Ledger

| Order | Atomic command or operation | Side-effect set | Allowed state | Authorization ref | Invalidates manifest? |
|---:|---|---|---|---|---|
| 1 | {{REQUIRED}} | {{REQUIRED}} | {{REQUIRED}} | {{REQUIRED}} | {{REQUIRED}} |

本表只记录**已执行**的原子操作，不是计划 allowlist；operation 同时是本 run 内唯一的稳定标识。
复合命令必须拆分成可单独审计的原子操作。
每行 `Allowed state` 必须存在于 `stateHistory`；冻结后，未列出的命令和任何新的 `build` / `install` 默认
禁止。副作用使用集合格式，例如 `[read-only]` 或 `[build, install]`；`Invalidates manifest?` 只能填
`yes` 或 `no`。纯 `read-only` 操作可填 `Not Required — read-only`，其他副作用必须引用有效授权；
allowlist 和 `cleanup` 分类本身不产生授权，破坏性清理也必须有单独适用的授权。冻结后实际执行
`build` / `install` 时，只能在 `frozen`、`readiness-reviewed` 或 `human-active` 执行；receipt 必须在该
执行状态之后进入 `invalidated`，并在 `invalidatedSteps` 逐字记录对应 operation，且不得成功交接。

## State Machine

成功路径：

`preflight → frozen → readiness-reviewed → human-active → cleanup → successful-handoff`

失败路径：

- `preflight|frozen|readiness-reviewed|human-active → held`
- `frozen|readiness-reviewed|human-active → invalidated`
- `held|invalidated → cleanup`
- `cleanup → cleanup-failed → failed-handoff`
- 曾进入 `held` 或 `invalidated` 的 run 在 cleanup 后只能进入 `failed-handoff`

`held`、`invalidated` 和 `cleanup-failed` 不得直接进入成功交接；cleanup 未通过时 H-01 Gate 未满足。

- Allowed transitions: {{REQUIRED}}
- Invalidation conditions: {{REQUIRED}}
- Cleanup contract: {{REQUIRED}}
- Failure handoff / reauthorization rule: {{REQUIRED}}

## Raw Artifact Privacy And Retention

| Field | Value |
|---|---|
| Minimum collection scope | {{REQUIRED}} |
| Redaction before persistence | {{REQUIRED}} |
| Storage location / access roles | {{REQUIRED}} |
| Retention deadline | {{REQUIRED}} |
| Deletion owner / deletion proof | {{REQUIRED}} |
| Test-environment cleanup boundary | {{REQUIRED}} — distinguish from evidence retention |

raw artifact pointer 必须是不会泄露用户内容、凭据、用户名或敏感本地路径的稳定标识。

## Readiness Review

- [ ] 机器 dry run 已覆盖工具、权限、路径语义和清理。
- [ ] 实际载荷 manifest 已生成，关键身份可在每个 human step 前重新读取。
- [ ] 命令副作用和 allowlist 已复核；冻结后无隐式 build/install。
- [ ] 人工轮次预算、停止条件和重新授权人已明确。
- [ ] receipt 只含内容无关字段，原始 artifacts 有受控保存位置。

Reviewer / date / conclusion: {{REQUIRED}}

## Structured Receipt

```json
{
  "runId": "{{REQUIRED}}",
  "schemaVersion": 1,
  "runState": "{{REQUIRED}}",
  "terminalReason": null,
  "stateHistory": [
    {"state": "preflight", "at": "{{REQUIRED}}", "reason": null}
  ],
  "expectedManifestId": "{{REQUIRED}}",
  "frozenManifestPointer": "{{REQUIRED}}",
  "expectedManifestDigest": "{{REQUIRED}}",
  "observedManifestId": "{{REQUIRED}}",
  "observedSnapshotPointer": "{{REQUIRED}}",
  "observedManifestDigest": "{{REQUIRED}}",
  "comparisonStage": "{{REQUIRED}}",
  "observedAt": "{{REQUIRED}}",
  "manifestMatch": false,
  "preflightPassed": false,
  "humanRoundsUsed": 0,
  "invalidatedSteps": [],
  "cleanupPassed": false,
  "evidenceGrade": "{{REQUIRED}}",
  "rawArtifactPointers": [
    {"role": "{{REQUIRED}}", "pointer": "{{REQUIRED}}", "digest": "{{REQUIRED}}"}
  ]
}
```

`held`、`invalidated`、`cleanup-failed` 或 `failed-handoff` 必须把 `terminalReason` 设为内容无关的稳定原因
码或说明；正常进行中和 `successful-handoff` 使用 `null`。失败原因不得通过伪造 manifest、preflight、
cleanup 或 invalidation 字段表达。

`stateHistory` 必须从 `preflight` 开始、以当前 `runState` 结束，并保留每次标准状态转换。失败状态的
history entry 必须带原因；曾经过 `held`、`invalidated` 或 `cleanup-failed` 的 run 不得进入
`successful-handoff`。每个已消耗的人工轮次必须对应一个 `human-active` history entry；第一次进入
`human-active` 记录第一轮，后续每轮以 `human-active → human-active` 记录，二者数量必须相等。

## Invalidation Ledger

| Step | Reason | Discovered at | Excluded artifacts | Cleanup | Next authority |
|---|---|---|---|---|---|

## Handoff

- Evidence grade: {{REQUIRED}}
- Result / non-claims: {{REQUIRED}}
- Remaining decision: {{REQUIRED}}
