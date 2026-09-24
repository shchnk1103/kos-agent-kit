# Release Evidence Profile（采用项目填写）

> 这是 KOS 可选 contract 的 adopter profile 骨架，不是 KOS 事实来源，也不创建
> Product、Quality、Gate 或 Release 授权。采用前请完成项目自己的 Upgrade Review。

## Authority and adoption

| Field | Value |
|---|---|
| KOS contract | `kos.release-evidence` |
| Pinned contract version | `1.0` |
| Pinned KOS Kit release / commit | `{{REQUIRED}}` |
| Pinned schema digest | `{{REQUIRED}}` |
| Pinned evaluator digest / version | `{{REQUIRED}}` |
| Project Upgrade Review / decision | `{{REQUIRED}}` |
| Adoption disposition | `Adopted` / `Deferred` / `Not applicable` |
| If Deferred or Not applicable: reason, expiry and next reviewer | `{{REQUIRED}}` |
| Effective from | `{{REQUIRED}}` |
| Evidence owner source | `{{REQUIRED}}` |
| Product approver | `{{REQUIRED}}` |

Adoption disposition belongs to the project Upgrade Review；a copied template or green
evaluator output cannot create adoption、Product approval or a Release decision。

## Candidate identity

在这里说明 `candidate.candidate_id`、`artifact_identity`、`context_identity`、refs 和
最终 tree digest 的项目字段 owner。键和值必须来自项目自己的事实来源；不要把用户
输入、凭据、敏感本地路径或 raw 日志放入 Envelope。

| Dimension | Project keys | Canonical owner source | Revalidation trigger |
|---|---|---|---|
| Record ID | `record_id` | `{{REQUIRED}}` | `{{REQUIRED}}` |
| Candidate | `candidate.candidate_id` | `{{REQUIRED}}` | `{{REQUIRED}}` |
| Artifact / input ref and identity | `candidate.artifact_or_input_ref`, `artifact_identity` | `{{REQUIRED}}` | `{{REQUIRED}}` |
| Context / environment | `candidate.context_identity`, `environment_ref` | `{{REQUIRED}}` | `{{REQUIRED}}` |
| Profile / comparison / final tree / candidate head | `profile_ref`, `comparison_basis`, `final_tree_digest`, `candidate_head` | `{{REQUIRED}}` | `{{REQUIRED}}` |
| Required claim / coverage | `policy.required_claim_bindings` | `{{REQUIRED}}` | `{{REQUIRED}}` |
| Observation and freshness | `observations[*]` | `{{REQUIRED}}` | `{{REQUIRED}}` |
| Provenance | `provenance` | `{{REQUIRED}}` | `{{REQUIRED}}` |
| Candidate delivery (P-01) | `delivery` | `{{REQUIRED}}` | `{{REQUIRED}}` |
| Final validation (D-01) | `final_validation` | `{{REQUIRED}}` | `{{REQUIRED}}` |
| Promotion target / history | `promotion` | `{{REQUIRED}}` | `{{REQUIRED}}` |

`current-proof` 的每一项输入只能有一个 canonical owner。项目可以在主 App 诊断日志、
CI 或 handoff 中展示相同 receipt，但展示面不是事实 owner；不要把同一字段分别维护为
“日志事实”和“发布表事实”。

## Required claims and freshness

| Field | Value |
|---|---|
| Required claim bindings (`claim_ref` -> `coverage_ref`) | `{{REQUIRED}}` |
| Maximum age (days) | `{{REQUIRED}}` |
| `require_baseline_for_first_target` | `{{REQUIRED}}` |
| `require_previous_target_for_subsequent` | `{{REQUIRED}}` |
| `previous_receipt_identity_keys` | `{{REQUIRED}}` |

每个 claim 必须有明确的 Evidence Owner Source、coverage 定义、不可比较条件、
失效条件和重新验证动作。evaluator 的 `current-proof` 只表示输入满足本 profile
的机器判定，不替代项目的 Product/Quality/Release Gate。

未来 observation 即使 outcome 为 `pass` 也会阻塞同一 claim；`UNKNOWN`、`TODO`、
`TBD` 或只填写非空但不相等的 ref 不能形成 current proof。

## Stage / promotion mapping

| Project stage | `source_stage` / `target_stage` mapping | Additional human Gate | Missing-history action |
|---|---|---|---|
| `{{REQUIRED}}` | `{{REQUIRED}}` | `{{REQUIRED}}` | `{{REQUIRED}}` |

`promotion.target_sequence` 必须由项目自己的历史 Source of Truth 明确填写为
`first` 或 `subsequent`；不能根据是否找到了 receipt 反向猜测。记录 first
target-stage candidate 的 baseline 来源，以及 subsequent candidate 的 previous
receipt owner。`target_binding` 必须同时绑定 candidate、artifact/context、profile
和 contract version；baseline/历史 receipt 还必须带 stage 和完整 identity。target
candidate、baseline 或历史 receipt 缺失时必须保持 `pending`/`none`，不得自动补齐。

## Delivery and final validation receipts

| Receipt | Required project source | Minimum binding / result |
|---|---|---|
| P-01 `delivery` | `{{REQUIRED}}` | local/published/hosted heads、`candidate_head`、CI result、relation、candidate/artifact/context/profile；只有 same-head + CI pass 可覆盖当前候选 |
| D-01 `final_validation` | `{{REQUIRED}}` | final tree digest、checker/version、scope、baseline、exit code/result/output；只接受 digest 精确匹配、exit 0、pass |

`ahead`、`divergent`、`unknown`、缺少 head、checker 失败或最终内容变化都必须保留
non-claim，并触发项目自己的重新验证动作。

## Evidence and privacy

- `evidence_ref`、`environment_ref`、`artifact_or_input_ref`、receipt ref 的稳定标识格式：`{{REQUIRED}}`
- raw artifact 的最小范围、脱敏、访问角色、保留和删除责任：`{{REQUIRED}}`
- 禁止字段（用户内容、凭据、敏感路径、无界目录等）：`{{REQUIRED}}`
- 主 App / CI / checker 的事实 Owner Source 与展示面：`{{REQUIRED}}`

## Validation and handoff

```text
{{REQUIRED: pin scripts/validate_release_evidence.py and schema digest; record --as-of output}}
```

evaluator 只读一个 Envelope 并输出 derived JSON。采用项目必须保存执行时间、输入
tree/content digest、命令版本、exit code、输出摘要及未覆盖的 non-claims；如果
Envelope、contract version、候选、上下文、策略、delivery、final validation 或最终
内容变化，必须重新验证。记录 `record_id`、observation/provenance owner 和本 Profile
的 Adopted/Deferred/Not applicable 决定，不把 evaluator 退出码写成 Gate 结论。
