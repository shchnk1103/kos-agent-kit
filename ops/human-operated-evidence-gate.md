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

满足任一条件时，Assignment 必须记录以下三种结论之一：`采用 H-01`、`采用等价且更严格的既有合同`
或`不适用及理由`。该记录决定项目是否启用 H-01；适用条件本身不会自动启用 Gate。

## 必填运行合同

首次人工动作前，运行记录必须包含：

| Field | Requirement |
|---|---|
| Run ID / Assignment | 唯一运行标识与授权来源 |
| Human round budget | 最大人工轮数；未另行授权时默认上限为 `1`。预算只限制次数，不授权第一次或任何一次人工操作 |
| Actual payload manifest | 独立冻结对象的 ID、版本、规范化摘要、冻结时间、被替代记录，以及实际载荷身份、摘要、大小和环境；不能只记录源码或外层包装 |
| Command side-effect ledger | 每个原子操作记录副作用集合（`build`、`install`、`mutate`、`read-only`、`cleanup`）和适用授权；复合命令必须拆分 |
| State machine | 合法阶段、允许命令与单向转换 |
| Invalidation conditions | 会使整轮或单臂证据失效的条件 |
| Stop / Hold rule | 前置失败、证据作废或预算耗尽后的默认处置 |
| Cleanup contract | 清理目标、身份校验、失败语义与零残留证明 |
| Raw artifact policy | 采集最小范围、持久化前脱敏、存储位置、访问角色、保留期限、删除责任，以及测试环境清理与证据保留的区别 |
| Receipt schema | 内容无关的结构化输出与原始 artifact 指针 |

项目必须定义“实际载荷”。源码 commit、配置名、外层二进制 UUID 或测试名称都不能单独证明载荷相同。

## 人工轮次计量

一个 human round 是向 Human Dependency 发出的一个有界动作指令及其对应回执。动作一旦开始执行即消耗
一轮，无论成功、失败、取消或随后作废；人工动作开始前的机器失败不消耗轮次。多个独立人工动作不能
合并解释为一轮。预算扩展必须分别记录 Assignment 指定的扩展授权者、Authorization/Decision 引用、
新上限和签发时间，并使新上限等于当前预算；仅修改 `Current round`、预算数字或填写 `None/Pending`
之类哨兵值无效。

## 运行顺序

### 1. Machine preflight

先用无需 Human Dependency 参与的步骤验证工具、权限、路径语义、载荷读取、清理和 receipt 解析。
“无需人工参与”不等于只读或已获授权：每个非 `read-only` 原子操作都必须引用当前 Assignment 或
Decision 中覆盖该目标和副作用的有效授权。Dry run 必须证明正式命令的副作用与账本一致；未知副作用
会阻止进入人工阶段。把 `cleanup` 写进 allowlist 也不会自动授权破坏性删除。

### 2. Freeze

只构建和安装一次，随后把 actual payload manifest 冻结为独立对象。冻结对象必须记录 manifest ID、
版本、规范化摘要及算法、冻结时间和可选的 `supersedes`；运行记录只能引用它，不得一边追加 receipt
一边改写 manifest。冻结后任何 `build` 或 `install` 默认禁止；如确有必要，必须作废当前 run，创建
新 run 或显式 supersede 原 manifest，并重新取得超出原预算的人工授权。

H-01 v1 manifest 使用 `utf8-json-sort-keys-compact-v1`：只选取 `manifestId`、`manifestVersion`、
`frozenAt`、`supersedes` 与 `payloads`，以 UTF-8 JSON、字典序键和无额外空格分隔符序列化，再计算
SHA-256。run 表格和 receipt 的 pointer、ID、version 与 digest 都是该独立对象的派生 mirror；校验器
必须重算摘要并对不一致 fail closed。

### 3. Evidence readiness review

由 Assignment 指定的 reviewer 在人工开始前检查一页 readiness：manifest、状态机、命令 allowlist、
失效条件、人工预算、隐私和清理。代码 review、历史绿测或工具自身通过不能替代该复核。
该复核只是程序性准入，不自动产生 `Quality-reverified`；只有满足 Assignment 独立性要求的 Quality
Reviewer 独立复核相应证据时，才能使用该等级。

### 4. Human step

一次只给 Human Dependency 当前状态、一个动作和完成回执；该动作开始时原子地递增已用轮次。不得把
未通过的机器前置条件转嫁给真人“先试试看”。人工输入、凭据或敏感内容不得进入日志或 receipt。

### 5. Immediate invariant check

每个可能改变环境的动作后、下一次人工动作前，立即重新读取 manifest 中的关键身份。invariant receipt
必须同时记录预期 manifest ID/digest 与实际 ID/digest。差异出现时立即停止，不得等到整轮结束后再
判断是否可归因。

### 6. Cleanup and handoff

按固定身份和单独授权清理，并输出零残留或明确失败。成功交接只允许发生在 preflight 通过、预期与
观测 manifest 一致、清理通过且本轮没有作废步骤时；作废、Hold 或 cleanup failure 必须进入失败交接，
且 H-01 Gate 保持未满足。交接必须同时包含结构化 receipt、原始 artifact 摘要、Evidence grade、
作废项和仍需人类决定的事项。

## 标准状态机

成功路径为：

`preflight → frozen → readiness-reviewed → human-active → cleanup → successful-handoff`

失败路径必须显式进入以下状态：

- `preflight`、`frozen`、`readiness-reviewed` 或 `human-active` 可进入 `held`；
- `frozen`、`readiness-reviewed` 或 `human-active` 在载荷或证据失效时进入 `invalidated`；
- `held` 或 `invalidated` 只能进入 `cleanup`，不能直接进入 `successful-handoff`；
- `cleanup` 失败进入 `cleanup-failed`，随后只能进入 `failed-handoff`；
- 曾进入 `held` 或 `invalidated` 的 run 即使清理成功也只能进入 `failed-handoff`；重新执行必须创建新 run；
- `cleanup-failed`、`failed-handoff`、预算耗尽或关键事实为 `UNKNOWN` 时，H-01 Gate 保持未满足。

`human-active` 与 `successful-handoff` 至少消耗一轮；`preflight`、`frozen`、`readiness-reviewed` 尚未进入
人工阶段，已用轮次必须为零。失败状态必须记录独立的 `terminalReason`，不得为了表达 Hold、授权停止或
人工未完成而伪造 manifest mismatch、preflight failure、cleanup failure 或 invalidated step。
receipt 还必须保存从 `preflight` 到当前状态的合法 `stateHistory`；一旦历史进入 `held`、`invalidated`
或 `cleanup-failed`，就只能沿 cleanup/failure handoff 路径前进，不能通过清空当前原因恢复成功路径。

采用项目可以增加领域状态，但不能删除这些失败语义或把失败终态映射成成功交接。

## 作废与重新授权

作废记录至少包含：

`step / reason / discovered-at / excluded-artifacts / cleanup / next-authority`

作废数据可以保留为诊断观察，但不得进入通过率、A/B 归因、Quality-reverified 或 Product Gate 结论。
达到人工轮次预算、证据被作废或关键事实变为 `UNKNOWN` 时，默认 `Hold`。只有 Assignment 指定的人类
授权者可以通过记录新的 Authorization/Decision 增加人工轮次；Executor 不得以“接近成功”为理由自动
请求或开始重测。

## 结构化输出与上下文成本

节省 token 必须依赖渐进披露，而不是省略证据：

1. 成功路径先输出 exit code、计数、关键 Bool、artifact 路径和摘要；
2. 原始日志、trace、XML 或报告只采集完成声明验证所需的最小内容，并在持久化前脱敏；
3. 只有异常字段触发定向展开，并记录所用过滤条件；
4. receipt 不包含用户内容、凭据、候选文本或其他敏感数据；
5. raw artifact pointer 必须使用不泄露用户名、用户内容、凭据或敏感本地路径的稳定标识；
6. 项目必须声明存储位置、可访问角色、保留期限、删除责任与删除证明；测试环境 cleanup 和审核证据
   retention 是两个独立动作，删除审核证据前必须满足项目的 Gate 与保留政策；
7. reviewer 可按摘要定位原始 artifact，并能独立重算关键结论。

结构化 receipt 是索引，不是原始证据的替代品。

## 非授权声明

H-01 不会：

- 自动授权真实设备、账号、外部写入或新一轮人工操作；
- 把 Executor-recorded 提升为 Quality-reverified；
- 用相同源码、测试通过或相似指标替代实际载荷一致性；
- 允许在失败后降低门槛、忽略清理或把诊断观察包装成通过。
