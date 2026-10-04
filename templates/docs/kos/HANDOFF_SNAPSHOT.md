# KOS Handoff Snapshot

- Work Item / Assignment:
- Canonical lifecycle/status:
- Current legal actions:
- Explicitly prohibited actions:
- Frozen branch / commit / artifact:
- Completed outputs:
- Open Gates and owners:
- Evidence and freshness:
- Environment state:
  - Resource ledger（可选 L-01）: 台账指针（Assignment 路径 + `extensions["kos.resource-ledger"]`）与按 `state` 的计数（`live` / `retained` / `released` / `observed_absent` / `release-failed` / `transferred`）；只写指针与计数，不复制行；生成前先 reconcile
  - Environment leases（可选 L-02）: lease 指针与持有数（lease root 与 `extensions["kos.environment-reservation"]` 指针、持有中的 lease 个数；明细见 lease 文件 / reservation，不复制）或 none
- Recorded authorization receipts and audit consumption state:
- Extension-referenced authorizations（可选 L-01）: 每个经 `extensions["kos.resource-ledger"].authorization_refs` 引用的 AUTH 一行：AUTH ID / action / status / consumption_state / expires_at；extension 引用只是指针，不产生授权，任一无法按 A-01 解析即写 `UNKNOWN`
- Human Dependencies:
- Residual findings / debt:
- Next safest action:
- Revalidation triggers:

本 Snapshot 是可恢复交接索引，不创建 Assignment、授权或 Gate 结论。
