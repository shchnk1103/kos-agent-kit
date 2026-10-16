# Phase doc: <TASK-ID> <Pn — name>

> 可选 F-01 模板（Kit `ops/planning-lifecycle.md`）。复制到 `docs/plans/<TASK-ID>/phase-<Pn>.md`（Profile `extensions` 可改写路径）。
> 本文件被该阶段的批准 Decision 以三元组（repo 相对 path、原始字节 SHA-256、git blob）绑定，**不写可变状态头**；状态只写在 Assignment。
> 删除本段说明后再提交 review 与批准。

## 0. 来源与绑定

| 来源 | SHA-256（完整 64 位） |
|---|---|
| Plan（Rev n，Plan Approval Decision ID） | |
| 设计 / Approach Decision | |

## 1. Goal、scope 与 non-scope

- Goal（与 plan 中本阶段一致）:
- Scope:
- Non-scope:

## 2. 工作分解（子步骤 / PR）

### 2.1 通用规则

- **分支：** 每个子步骤一个 PR、一个分支，命名 `<task-branch-prefix>/<pn>-<s-id>-<slug>`；分支行在该分支第一个推送提交中登记为台账行（L-01 T0）；
- **白名单：** 各步“文件”列 + 通用白名单（Assignment 中允许改动的位置、证据文件只追加本步小节）；出现白名单外的路径或位置即停止；
- **每次 merge 前的可核验条件：** 全部 check 为 success 的 run ID；diff 路径属于白名单；冻结路径零差异；本步 V 行测试通过；未处置 finding 计数为零；分支处理按 L-01 T1–T3；
- **分支处理：** 按 `carrier_rules`：`w-doc-1` 下合并时删除 head（merge 授权写明），定稿随下一个工作 PR 或 closeout；`t1-t5` 下 PR N 合并时保留 head 分支，由 PR N+1 在全部 check 绿后按远端分支删除 AUTH 删除并写回（T1），合并后 24 小时内 reconcile（T3）。

### 2.2 子步骤表

| S | 内容 | 文件（另加通用白名单） | Entry | 授权来源 | merge / 分支处理 | V 行 |
|---|---|---|---|---|---|---|
| S1 | | | | | 合并时删除 | |

## 3. 验证计划

### 3.1 V 行 → 执行者 → 测试

| V 行 | 输入 → 期望（摘要） | 执行者 | S | 测试文件 |
|---|---|---|---|---|
| V-<area>-1 | | | S1 | |

每个 V 行至少有一个测试引用；V 行清单与测试的覆盖关系在阶段 exit 时以全量相等核对。

### 3.2 命令、期望与证据

| # | 命令 | 期望 |
|---|---|---|
| 1 | | |

## 4. Entry、Exit、review 与台账

- **Entry（全部可测）:**
- **Exit（全部可测）:** 每一 V 行有测试且通过；hosted CI 通过；本阶段分支行按 T1 释放；phase exit reconcile 记入 History；本阶段 AUTH 标 `consumed`；偏差写入 Revision log。
- **Review:** lane、独立性要求与 verdict 映射（引用 plan 第 3 节）。
- **台账:** 预计新增的行（kind、命名、release_trigger）与有界类别上限。
- **Environment reservation（L-02）:** `needs` / `env_policy`；不做真实环境操作时写 `none`。

## 5. 决定点（Human）

| ID | 问题 | 选项 | 建议 |
|---|---|---|---|
| D-1 | | | |

## 6. 授权

- 本阶段 AUTH：`action`、`target`、`scope`（逐字写出文件范围与通用白名单）、`exclusions`、`expires_at`、`artifact_bindings`（本文件 SHA-256，`kind: sha256`）、`supersedes_ref`；
- 非阶段 AUTH（cleanup、远端分支删除）的形态与固定下限见 Kit `ops/workspace-resources.md`，经 Assignment `extensions["kos.resource-ledger"].authorization_refs` 引用。

## Revision log

| Rev | Date | Trigger | Change | Affected phases | Approval ref | Supersedes |
|---|---|---|---|---|---|---|
| 1 | | | 初版 | | | — |
