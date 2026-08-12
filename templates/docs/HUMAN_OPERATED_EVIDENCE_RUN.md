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
| Stop / Hold owner | TODO |

## Immutable Run Manifest

| Payload / environment | Identity / digest / size |
|---|---|
| Source revision | TODO |
| Actual runtime payloads | TODO — include every payload that can change attribution |
| Configuration / signing | TODO |
| Device / OS / environment | TODO |
| Data / fixture / model | TODO |

## Command Side-effect Ledger

| Order | Command or operation | Class | Allowed state | Invalidates manifest? |
|---:|---|---|---|---|
| 1 | TODO | `build` / `install` / `mutate` / `read-only` / `cleanup` | TODO | yes / no |

冻结后，未列出的命令和任何新的 `build` / `install` 默认禁止。

## State Machine

`preflight → freeze → readiness-reviewed → baseline → treatment → cleanup → handoff`

- Allowed transitions: TODO
- Invalidation conditions: TODO
- Cleanup contract: TODO
- Privacy / sensitive-data exclusions: TODO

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
  "manifestMatch": false,
  "preflightPassed": false,
  "humanRoundsUsed": 0,
  "invalidatedArms": [],
  "cleanupPassed": false,
  "rawArtifactPointers": []
}
```

## Invalidation Ledger

| Arm | Reason | Discovered at | Excluded artifacts | Cleanup | Next authority |
|---|---|---|---|---|---|

## Handoff

- Evidence grade: TODO
- Result / non-claims: TODO
- Remaining decision: TODO
