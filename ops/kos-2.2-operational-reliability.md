# KOS 2.2 运行可靠性包

本包以兼容方式运行在 KOS 2.0 内核和 KOS 2.1 运行卫生包之上。它把已经存在的权威、Gate、证据和交接规则转化为可检查记录；发生冲突时，KOS 2.0 与项目自身权威来源优先。

## R-01 — Machine-readable Record Envelope

启用项目在 Owner Markdown 顶部使用唯一 `kos-record` JSON fence。Envelope 只拥有 ID、类型、版本、生命周期/状态、权威引用、更新时间和 revalidation trigger 等机器字段；理由与详细证据仍由 Markdown 持有。

同一记录的 Current Status 是 derived mirror，必须与 Envelope 一致。跨文档 Dashboard/Active Work mirror 仍为非权威摘要。

## R-02 — Work Item types

`program`、`intake`、`assignment`、`decision`、`gate`、`evidence`、`review`、`tech_debt` 与 `authorization` 使用各自状态词表。只有 `assignment` 使用 KOS 2.0 完整 Assignment lifecycle。

## R-03 — Gate records

Gate 明确 owner、evidence reviewer、close authority、risk acceptor、所需环境/制品/证据、substitution、expiry 和 revalidation。`passed`/`closed` 的环境、制品、claim 与 frozen input 需求不得为空，且至少一条 current Evidence 必须同时满足这些维度；Review 不能单独绕过 Evidence 维度。`closed` 还必须引用独立 closure Decision。Validator 不执行状态迁移。

## R-04 — Evidence envelopes

Evidence 分别记录 provenance、environment、artifact binding、coverage、freshness，以及项目 Profile 注册的 permits/prohibits claim IDs。某个维度缺失时保持 unknown，不得由整体绿测推断。

## R-05 — Authorization receipts

Receipt 记录一项权威决定的 action、target、scope、exclusions、issuer、decision source、时间、supersession 和 audit consumption state。它不是 bearer token、认证机制或机器执行许可。外部、破坏性、merge 和 release 动作仍须在执行时解析当前有效的人类 Decision/Assignment。

## R-06 — Review findings

Finding 在 Review 内使用唯一稳定 ID，并沿用 KOS 2.1 M-03 的 `fix`、`accept`、`tech_debt:<ID>`。`fix` commit 必须属于冻结输入，并引用绑定该 commit 的独立 pass re-review；`accept` 绑定有权风险决定；tech debt 引用现存开放记录。

## R-07 — Human Test Packet 与 Handoff Snapshot

Human Test Packet 冻结 build/artifact、环境、前置状态、单动作步骤、预期、隐私边界、人工轮次和失效条件。Handoff Snapshot 提供当前合法动作、已完成输出、开放 Gate、证据、环境、未消费授权和下一安全动作。二者本身均不创建授权。

## R-08 — 渐进采用与只读校验

- 无 `.kos/project.json`：保持 KOS 2.0/2.1 v1 结构检查；
- `off`：解析 v2 Profile，不扫描 Envelope；
- `advisory`：报告 record 缺陷但不改变退出状态或任何 Gate；
- `required`：配置的结构缺陷 fail-closed。

`required` 只能由采用项目自己的 Upgrade Assignment 启用。Validator 只读、确定性运行，时间判断必须提供 `--as-of`。成功输出只说明“结构满足配置规则”。

## Schema 与 executable subset

JSON Schema 是可移植合同。当前标准库 validator 执行：核心 object/array/string/integer/boolean 类型、required、enum/const、bounds、record type/status、引用、parent cycle、Gate closure/risk、Evidence claim/environment/freshness、Finding disposition 和同记录 mirror。一切未实现的 Schema 关键字不能被宣传为已执行验证。
