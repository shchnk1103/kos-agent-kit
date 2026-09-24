# Product Decision: KOS-KIT-RELEASE-001 — 授权 KOS Agent Kit v0.9.0 发行

## Current Status

| Field | Value |
|---|---|
| Lifecycle | Accepted — `v0.9.0` 版本与发行执行已获明确授权 |
| Current Phase | 执行状态由 [KOS-KIT-RELEASE-001](../assignments/KOS-KIT-RELEASE-001.md)、PR 与 GitHub Release 记录 |
| Material non-claims | 不迁移 adopter 或 Active Assignment；不将 Kit Release 解释为项目采用 |
| Next | 依据 Release Assignment 核对实际 PR、merge commit、tag 与 Release 结果 |

---

## Decision

在用户明确授权开 PR、版本与后续发布动作的范围内，选择 KOS Agent Kit `v0.9.0` 作为当前候选版本，并授权完成该精确候选的版本更新、commit、push、PR、质量门通过后的 merge、在已核实 merge commit 上创建 `v0.9.0` tag，以及发布和核对 GitHub Release。

## Authority and scope

- Product Approver: Human Product Owner acting as KOS Kit Product Lead
- Decision source / date: 当前 Codex 会话，`2026-09-24 Asia/Shanghai`；用户明确表示“授权你开PR，以及版本和后续发布动作也一并授权，请你完成这项工作吧”
- Execution Assignment: [KOS-KIT-RELEASE-001](../assignments/KOS-KIT-RELEASE-001.md)
- Target base: KOS Kit `main`
- Authorized version: `v0.9.0` (`VERSION` content `0.9.0`)
- Latest published version at decision time: `v0.8.0`, verified through GitHub Release metadata
- Candidate content digest: `2c7663ed1b150863206e0617f90ea493a68a092ac3c8e69669681bf3c023088c`

## Version resolution

用户授权了版本决策但未指定具体 semver。执行者根据已核验的 `v0.8.0` 最新 Release 和本候选的兼容范围，选择下一 compatible minor `v0.9.0`：新增能力保持 optional，不改变 KOS 2.0 core、既有 record schema、validator 或 `required` enforcement。该选择不表示任何 adopter 自动采用。

## Compatibility and migration boundary

- 本次 Release 提供 `kos.release-evidence` optional contract 及相关模板、schema、reference evaluator 与验证材料，并包含已合并 PR #7 的 KOS 2.1 orchestration/review-scope 更新。
- 可选规则仅在 adopter 自己的 Upgrade Review 明确采用后，对采用后的新工作生效。
- 不自动修改 adopter 仓库、不迁移 Active Assignment、不重算历史 evidence，也不改变既有 Product / Quality / Gate 结论。
- 不修改冻结 KOS 2.0 core、既有 `schemas/kos-record-v1.schema.json`、`scripts/kos_validate.py` enforcement 或 `required`。

## Execution and verification boundary

Release tag `v0.9.0` 必须指向此 PR 经核验的 merge commit；正式 GitHub Release 必须绑定同一 tag 与 commit。用户已授权执行上述发布动作；Executor 仍须在发布前满足 KOS-KIT-RELEASE-001 的本地质量门、精确候选 Architecture / Quality review 和 PR 所需 checks。失败的门禁不可绕过，也不能把 Kit Release 写作 adopter adoption。

Decision authority 不替代发布结果证据。PR merged state、merge commit、tag target 与正式 Release 状态只有在完成 GitHub 核验后才可记为已完成。
