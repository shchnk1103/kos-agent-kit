# H-01 — 人工参与证据运行 Gate

## 目的

当正式证据依赖真人操作、真实设备、稀缺环境或高成本重复步骤时，把最便宜且最决定性的失效检查
前移到人工开始之前。H-01 减少无效重测，但不减少验证、不降低证据等级，也不扩大任何人的授权。

## 适用条件

满足任一条件时，Assignment 可以采用 H-01：

- 需要 Human Dependency 执行不可自动化的步骤；
- 环境、设备或外部系统难以稳定复现；
- 一轮失败会消耗明显的时间、费用、配额或用户耐心；
- A/B、性能、发布或安全证据只有在运行载荷完全一致时才可归因。

未采用 H-01 不代表人工成本或证据可比性不重要。项目可以采用更严格的既有合同。

## 必填运行合同

首次人工动作前，运行记录必须包含：

| Field | Requirement |
|---|---|
| Run ID / Assignment | 唯一运行标识与授权来源 |
| Human round budget | 最大人工轮数；未另行授权时默认 `1` |
| Actual payload manifest | 实际参与运行的载荷身份、摘要、大小和环境；不能只记录源码或外层包装 |
| Command side-effect ledger | 每条命令标注 `build`、`install`、`mutate`、`read-only` 或 `cleanup` |
| State machine | 合法阶段、允许命令与单向转换 |
| Invalidation conditions | 会使整轮或单臂证据失效的条件 |
| Stop / Hold rule | 前置失败、证据作废或预算耗尽后的默认处置 |
| Cleanup contract | 清理目标、身份校验、失败语义与零残留证明 |
| Receipt schema | 内容无关的结构化输出与原始 artifact 指针 |

项目必须定义“实际载荷”。源码 commit、配置名、外层二进制 UUID 或测试名称都不能单独证明载荷相同。

## 运行顺序

### 1. Machine preflight

先用无人工步骤验证工具、权限、路径语义、载荷读取、清理和 receipt 解析。Dry run 必须证明正式命令的
副作用与账本一致；未知副作用会阻止进入人工阶段。

### 2. Freeze

只构建和安装一次，随后生成 immutable run manifest。冻结后任何 `build` 或 `install` 默认禁止；如确有
必要，必须作废当前 run，重新生成 manifest，并重新取得超出原预算的人工授权。

### 3. Evidence readiness review

由 Assignment 指定的 reviewer 在人工开始前检查一页 readiness：manifest、状态机、命令 allowlist、
失效条件、人工预算、隐私和清理。代码 review、历史绿测或工具自身通过不能替代该复核。

### 4. Human arm

一次只给 Human Dependency 当前状态、一个动作和完成回执。不得把未通过的机器前置条件转嫁给真人
“先试试看”。人工输入、凭据或敏感内容不得进入日志或 receipt。

### 5. Immediate invariant check

每个可能改变环境的动作后、下一次人工动作前，立即重新读取 manifest 中的关键身份。差异出现时立即
停止，不得等到整轮结束后再判断是否可归因。

### 6. Cleanup and handoff

按固定身份清理，并输出零残留或明确失败。交接必须同时包含结构化 receipt、原始 artifact 摘要、
Evidence grade、作废项和仍需人类决定的事项。

## 作废与重新授权

作废记录至少包含：

`arm / reason / discovered-at / excluded-artifacts / cleanup / next-authority`

作废数据可以保留为诊断观察，但不得进入通过率、A/B 归因、Quality-reverified 或 Product Gate 结论。
达到人工轮次预算、证据被作废或关键事实变为 `UNKNOWN` 时，默认 `Hold`。只有 Assignment 指定的人类
授权者可以增加人工轮次；Executor 不得以“接近成功”为理由自动请求或开始重测。

## 结构化输出与上下文成本

节省 token 必须依赖渐进披露，而不是省略证据：

1. 成功路径先输出 exit code、计数、关键 Bool、artifact 路径和摘要；
2. 原始日志、trace、XML 或报告保留在受控位置，不整段复制进对话；
3. 只有异常字段触发定向展开，并记录所用过滤条件；
4. receipt 不包含用户内容、凭据、候选文本或其他敏感数据；
5. reviewer 可按摘要定位原始 artifact，并能独立重算关键结论。

结构化 receipt 是索引，不是原始证据的替代品。

## 非授权声明

H-01 不会：

- 自动授权真实设备、账号、外部写入或新一轮人工操作；
- 把 Executor-recorded 提升为 Quality-reverified；
- 用相同源码、测试通过或相似指标替代实际载荷一致性；
- 允许在失败后降低门槛、忽略清理或把诊断观察包装成通过。
