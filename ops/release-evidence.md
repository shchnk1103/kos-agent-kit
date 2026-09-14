# 可选运行合同：发布证据积累与候选复用

> **Status:** Optional ops contract; implementation candidate for a separate
> adopter Upgrade Review
>
> **Schema:** [`schemas/release-evidence-v1.schema.json`](../schemas/release-evidence-v1.schema.json)
>
> **Reference evaluator:** [`scripts/validate_release_evidence.py`](../scripts/validate_release_evidence.py)

本合同把发布候选的事实、证据可比性、交付 provenance、最终内容验证和 derived
classification 固定为一个可移植的 JSON 输入。它不读取项目日志、不连接发布服务、不
修改任何状态，也不创建 Product、Architecture、Quality、Gate、merge 或 Release
authority。

## 一、边界、所有权和规范层

KOS 只拥有字段形状、绑定维度、状态转换、freshness 规则和 fail-closed 条件。采用项目
拥有具体 artifact、设备/系统、测试命令、stage 名称、claim、隐私、存储、Product
Gate 和 Release 决定。`schemas/` 是结构层合同；`scripts/` 是语义层 reference
evaluator。两者必须由 focused tests 保持关键字段和边界一致；schema 本身不表达
跨字段相等、未来时间、重复 claim ID 或 `UNKNOWN` 关系。

| 字段/输出 | KOS canonical owner | 采用项目事实 owner | 机器判定用途 |
|---|---|---|---|
| `record_id` | 本合同格式与 resolved-ID 边界 | 项目 evidence record | receipt 索引，不是授权 |
| `candidate` | identity/context/ref 字段语义 | 项目候选 Source of Truth | 当前目标绑定 |
| `policy` | claim binding、freshness、history 规则 | 项目 Upgrade Review/profile | 可比性策略 |
| `observations` | observation 形状、outcome、freshness | 项目 Evidence Owner Source | claim 状态 |
| `provenance` | 生产者、时间、来源指针形状 | 项目记录/诊断/CI owner | 输入来源与新鲜度 |
| `delivery` | P-01 字段、same-head 覆盖边界 | 项目 handoff/CI owner | local/published/hosted 关系 |
| `final_validation` | D-01 字段、最终 tree 绑定边界 | 项目 checker/handoff owner | 最终内容验证 |
| `promotion` | target binding、baseline、history 约束 | 项目 stage 与历史 receipt owner | pending/none 前置条件 |
| evaluator 输出 | derived schema 与原因词汇 | 不拥有任何 Gate 结论 | 只描述输入，不授权 |

采用项目可以把 evaluator 固定版本地 vendoring、submodule、subtree 或复制到自己的
仓库。发布或诊断路径不应依赖运行时联网读取 KOS 仓库；KOS 仓库不是事实数据库。

## 二、输入 Envelope

顶层 `contract` 必须为 `kos.release-evidence`，`contract_version` 当前为 `1.0`。
Envelope 必须包含 `candidate`、`policy`、`observations`、`provenance`、`delivery` 和
`final_validation`；`promotion` 是需要阶段升级时的可选部分。

### Candidate identity and context

`candidate` 必须同时声明：

- `candidate_id`、`artifact_identity`、`context_identity`；
- `artifact_or_input_ref`、`environment_ref`、`comparison_basis`；
- `profile_ref`、`final_tree_digest` 和 canonical `candidate_head`。

这些字段是当前候选的稳定标识或指针，不是文件路径或 raw artifact 内容。观察、交付
receipt、最终验证 receipt 和 promotion target 都必须精确绑定到这些维度；额外或缺失
的 identity key 也算不相等。不能解析、含 `UNKNOWN`、`TODO` 或 `TBD` 的绑定不得支持
`current-proof`。

### Required claim coverage

`policy.required_claim_bindings` 是唯一的 required-claim 来源，每一项把一个
`claim_ref` 精确绑定到一个 `coverage_ref`。不得同时维护另一份 required claim 数组。
观察中的 `claim_ref`、`coverage_ref`、环境、artifact/input 和 comparison basis 必须
分别与 policy/candidate 的 canonical 值精确相等；仅仅填写非空自由文本不构成绑定。

### Evidence observation

每个 observation 至少包含 observation ID、claim/outcome、时间、证据指针、环境、
artifact/input、coverage、comparison basis、freshness，以及当前候选的 candidate、
artifact 和 context identity。`observation_outcome` 允许 `pass`、`fail`、
`inconclusive` 和 `not-run`；只有 fresh 且 comparable 的 `pass` 可以支持 claim。
`not-run` 可以引用 `UNKNOWN`，其他 outcome 必须有非空的 evidence ref。

在 evaluator 给定的 `as-of` 时间点：

- 观察时间不得在未来；
- 年龄不得超过 `policy.max_age_days`；
- 若存在 `valid_until`，`as-of` 不得晚于它；
- 未来 observation 即使是 `pass`，也会阻塞同一 claim；未来的 `fail`、
  `inconclusive` 或 `not-run` 不能被 fresh pass 掩盖；
- 任何时间或时区无法解析都使输入无效。

可比较当前观察同时出现 `pass` 与 `fail`/`inconclusive`/`not-run` 时，该 claim 为
`blocked`，整体不得为 `current-proof`。不同 artifact、context、候选或不可比较
freshness 的观察只能作为 comparator 或 blocker，不能支持当前证明。

### P-01 candidate-delivery receipt

`delivery` 是当前候选的交付事实 receipt，必须绑定 candidate/artifact/context/profile
并记录 `local_head`、`published_head`、`hosted_ci_run_ref`、`hosted_ci_head`、
`hosted_ci_result`、`pr_state`、`comparison_basis` 和 `relation`。只有以下条件全部
满足时，delivery 才能覆盖当前候选：

1. receipt 新鲜且所有绑定字段 resolved；
2. `relation=same-head`、`hosted_ci_result=pass`；
3. `local_head == published_head == hosted_ci_head == candidate.candidate_head`；
4. receipt 的 comparison basis 与 candidate 相等。

`ahead`、`divergent`、`unknown`、head 缺失或 CI 非 pass 都保留 non-claim；evaluator
不会自行执行 git ancestry 或访问 hosted CI。

### D-01 final documentation validation receipt

`final_validation` 是最终内容验证 receipt，必须绑定 candidate/artifact/context/profile
并记录 `final_tree_digest`、checker ref/version、scope、comparison baseline、时间、
exit code、result 和 output ref。只有 `result=pass`、`exit_code=0`、所有指针 resolved、
receipt 新鲜且 `final_tree_digest == candidate.final_tree_digest` 时，才可覆盖当前
候选。最终内容或 tree digest 变化后必须生成新的 receipt；checker 缺失或失败不得
形成 passing receipt。

## 三、Derived classification

reference evaluator 对有效 Envelope 输出以下互斥状态：

| 状态 | 含义 | 不能推断 |
|---|---|---|
| `current-proof` | 所有 required claims 都有当前候选绑定、fresh、无冲突的 `pass` observation，且 provenance、P-01 delivery、D-01 final validation 与 promotion 前置条件均满足 | Product/Quality/Release 已通过 |
| `comparator` | 有 observation，但 required claims 的观察都不绑定当前候选，可用于比较或历史参考 | 当前候选已验证 |
| `pending` | promotion 已声明 target stage，但 target binding 尚未绑定；原因同时列出可见的 baseline/history 缺口 | 可以开始上传、发布或授权 |
| `none` | 当前绑定证据缺失、过期、冲突、非 pass、交付/最终验证失败或 promotion 历史条件失败 | 失败原因可以被忽略 |

每个 required claim 同时输出 `pass`、`missing`、`stale`、`blocked` 或
`non-comparable` 的 derived 状态和人可读原因。状态和原因只描述输入，不是 Gate
结论。输入结构无效时 evaluator 失败退出，不输出成功分类。

## 四、Promotion profile

`promotion` 只是采用项目声明的事实集合，不是 KOS Gate。若提供 promotion：

- `target_sequence` 必须明确为 `first` 或 `subsequent`；不根据文件名、上传时间或
  receipt 是否存在猜测；
- `target_binding` 必须同时绑定 candidate ID、artifact/context identity、profile
  和 contract version，并与当前 `candidate` 精确相等；缺失时整体为 `pending`；
- `first` 时，`previous_target_receipt` 必须为 `null`；若 policy 要求 baseline，
  baseline 必须绑定当前 candidate、source/target stage、profile、contract version
  和完整 identity/context；
- `subsequent` 时，若 policy 要求 history，必须提供不同旧 candidate 的 receipt，
  并绑定相同 source/target stage、context、profile、contract version；policy 声明的
  history identity keys 也必须存在且 resolved；
- baseline、previous receipt、target candidate、stage、profile 或 contract version
  的缺失/不一致都不得形成 `current-proof`；target 未绑定时仍保留完整 blocker 列表。

## 五、采用、重验证和运行边界

这是 optional ops contract。采用项目必须在自己的 Upgrade Review 中决定版本和
effective boundary，并在 Profile/Assignment 中记录 pin。采用不会自动改变既有
Assignment，也不会把历史 evidence 重新解释为当前 evidence。

以下变化要求生成新的 Envelope 或重新运行 evaluator：候选 identity、context、ref、
required claim/coverage、freshness policy、delivery head/CI relation、final tree/checker、
promotion target/history、contract version、证据内容或最终 tree/content digest 变化。
KOS kit 更新只触发 adopter review，不自动修改 adopter 文件。

reference evaluator 使用 Python 标准库，只读取一个 JSON 文件并向 stdout 输出确定性
JSON；它不写文件、不联网、不读取目录、不执行测试/构建、不上传 artifact，退出码 `0`
仅表示 Envelope 结构有效，退出码 `2` 表示输入无效。它拒绝重复 JSON object key，
只读取 bounded regular file，拒绝最终路径/非系统别名的父路径 symlink、FIFO、设备和
超限输入；在支持的平台使用 `O_NOFOLLOW`，并以 descriptor 的 `fstat` 和 bounded read
为最终文件边界。`/var`、`/tmp` 到 macOS 私有等价路径这类系统别名允许通过，以保持
临时目录和系统路径可用。`current-proof` 不是进程成功码，也不是授权。

固定资源上限：输入 JSON 2 MiB、observation 1000 条、required claim 200 条、单个
identity map 64 个属性、identity key 64 个字符、普通字符串 1024 个字符。超过上限
必须在读取或结构校验阶段失败；采用项目可以更严格，不能放宽后仍宣称使用同一
reference contract。
