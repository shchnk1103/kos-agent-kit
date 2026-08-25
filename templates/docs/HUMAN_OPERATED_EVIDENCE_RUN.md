# Human-operated Evidence Run

> 本模板用于采用 KOS 2.1 H-01 的项目。复制后必须用项目事实替换所有 `TODO`；任何关键字段为
> `UNKNOWN` 时，不得开始人工步骤。

## Authority And Budget

| Field | Value |
|---|---|
| Run ID | TODO |
| Assignment / Product Decision | TODO |
| Human Dependency | TODO |
| Human round budget | `1` / TODO explicit authorization |
| Current round | `0` |
| Round consumption rule | One bounded human instruction consumes one round when execution starts, regardless of outcome |
| Round extension authority / authorization ref | TODO |
| Stop / Hold owner | TODO |

人工轮次预算只是次数上限，不授权第一次或任何一次人工操作。每次人工动作和每个非只读机器操作仍须
引用覆盖其目标与副作用的有效 Assignment / Decision 授权。多个动作不得合并解释为一轮；人工动作开始
前的机器失败不消耗轮次，动作开始后即使取消、失败或作废也已消耗一轮。

## Immutable Run Manifest Reference

| Field | Value |
|---|---|
| Manifest ID / version | TODO |
| Canonical digest | TODO algorithm:digest |
| Frozen at | TODO ISO-8601 |
| Supersedes manifest / run | None / TODO |

manifest 是独立冻结对象；本运行记录只引用它。冻结后任何字段变化必须创建新 run，或显式 supersede
旧 manifest，不能在追加 receipt 时原地改写。

| Payload / environment | Identity / digest / size |
|---|---|
| Source revision | TODO |
| Actual runtime payloads | TODO — include every payload that can change attribution |
| Configuration / signing | TODO |
| Device / OS / environment | TODO |
| Data / fixture / model | TODO |

## Command Side-effect And Authorization Ledger

| Order | Atomic command or operation | Side-effect set | Allowed state | Authorization ref | Invalidates manifest? |
|---:|---|---|---|---|---|
| 1 | TODO | `build` / `install` / `mutate` / `read-only` / `cleanup` | TODO | `Not Required — read-only` / TODO | yes / no |

复合命令必须拆分成可单独审计的原子操作。冻结后，未列出的命令和任何新的 `build` / `install` 默认
禁止；allowlist 和 `cleanup` 分类本身不产生授权，破坏性清理也必须有单独适用的授权。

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

- Allowed transitions: TODO
- Invalidation conditions: TODO
- Cleanup contract: TODO
- Failure handoff / reauthorization rule: TODO

## Raw Artifact Privacy And Retention

| Field | Value |
|---|---|
| Minimum collection scope | TODO |
| Redaction before persistence | TODO |
| Storage location / access roles | TODO |
| Retention deadline | TODO |
| Deletion owner / deletion proof | TODO |
| Test-environment cleanup boundary | TODO — distinguish from evidence retention |

raw artifact pointer 必须是不会泄露用户内容、凭据、用户名或敏感本地路径的稳定标识。

## Readiness Review

- [ ] 机器 dry run 已覆盖工具、权限、路径语义和清理。
- [ ] 实际载荷 manifest 已生成，关键身份可在每一臂前重新读取。
- [ ] 命令副作用和 allowlist 已复核；冻结后无隐式 build/install。
- [ ] 人工轮次预算、停止条件和重新授权人已明确。
- [ ] receipt 只含内容无关字段，原始 artifacts 有受控保存位置。

Reviewer / date / conclusion: TODO

## Structured Receipt

```json
{
  "runId": "TODO",
  "schemaVersion": 1,
  "runState": "TODO",
  "expectedManifestId": "TODO",
  "frozenManifestPointer": "TODO",
  "expectedManifestDigest": "TODO",
  "observedManifestId": "TODO",
  "observedSnapshotPointer": "TODO",
  "observedManifestDigest": "TODO",
  "comparisonStage": "TODO",
  "observedAt": "TODO ISO-8601",
  "manifestMatch": false,
  "preflightPassed": false,
  "humanRoundsUsed": 0,
  "invalidatedSteps": [],
  "cleanupPassed": false,
  "evidenceGrade": "TODO",
  "rawArtifactPointers": [
    {"role": "TODO", "pointer": "TODO", "digest": "TODO"}
  ]
}
```

## Invalidation Ledger

| Step | Reason | Discovered at | Excluded artifacts | Cleanup | Next authority |
|---|---|---|---|---|---|

## Handoff

- Evidence grade: TODO
- Result / non-claims: TODO
- Remaining decision: TODO
