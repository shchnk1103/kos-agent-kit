# Assignment: KOS-KIT-RELEASE-001 — KOS Agent Kit v0.9.0 发行执行

Policy version: 1.0.0

## Current Status

| Field | Value |
|---|---|
| Lifecycle | Completed |
| Current Phase | `v0.9.0` 候选完成独立 Architecture / Quality 复审和本地门禁；PR [#8](https://github.com/shchnk1103/kos-agent-kit/pull/8) 已合并为 `c98b2813240e22b2ac7fec44b2445321b03f73e0`，annotated tag 与 GitHub Release 已核实，详见 [发行收尾证据](../evidence/KOS-KIT-RELEASE-001-v0.9.0-release-closeout.md) |
| Material non-claims | 不迁移任何 adopter 或 Active Assignment；不改 KOS 2.0 core、既有 record schema、validator 或 `required` |
| Next handoff / decision | 本发行 Assignment 无待执行 handoff；各 adopter 是否采用 `v0.9.0` 由其自己的 Upgrade Review 决定 |
| Residuals | None within this Release Assignment; adopter adoption and migration remain outside this scope |

---

## Authority

- Assignment Authority: Human Product Owner acting as KOS Kit Product Lead
- Decision Source / Date: 当前 Codex 会话，`2026-09-24 Asia/Shanghai`；用户明确授权“开 PR，以及版本和后续发布动作”，并要求完成整项工作
- Product Approver: Human Product Owner acting as KOS Kit Product Lead
- Product Decision: [PD-KOS-KIT-RELEASE-001-v0.9.0](../product-decisions/KOS-KIT-RELEASE-001-v0.9.0.md)
- Authorized Actions: 为 `v0.9.0` 更新 `VERSION` / `CHANGELOG.md`；在本 Assignment 范围创建 commit、push 功能分支、开 PR、满足本地与远端质量门后 merge、在 merge commit 创建 `v0.9.0` tag、发布并核实 GitHub Release。
- Authorization Boundary: 仅适用于本 Assignment 定义的 KOS Kit 候选与 `main`；不授权 adopter repository 修改、自动采用、Active Assignment migration 或与候选无关的更改。

## Boundary

- Scope:
  - 以已核验的 `origin/main` commit `cab8f076ca88867f7f73d4bd7a6d7c5f0f5eb7c8` 和 P2 remediation candidate 为基础，发布包含 PR #7 变更及可选 `kos.release-evidence` 能力的 Kit 版本。
  - 已发布最新版本经 GitHub 核验为 `v0.8.0`。在用户授权 executor 完成版本决策的范围内，将本次兼容可选能力指定为下一 minor `v0.9.0`，更新根 `VERSION` 与 `CHANGELOG.md`。
  - 重新冻结完整候选，重算 13-file payload digest，对最终 tree 取得独立 Architecture / Quality 复审，并通过 Kit 全量与发行证据专项本地质量门。
  - 将候选提交到 `codex/kos-release-candidate-001` 功能分支，推送并开向 `main` 的 PR；通过所需 PR checks 后按已授权范围合并。
  - 核实 PR merged state 与 merge commit；只在该 merge commit 创建 `v0.9.0` tag；发布 GitHub Release 并核对 tag、目标 commit、版本与发布页面。
- Version Rationale: 从已核验的最新 Release `v0.8.0` 增至 `v0.9.0`。本候选只增加兼容的 optional ops 能力与操作卫生，不修改冻结 KOS 2.0、既有 record schema、validator 或 `required`；既有版本先例将此类能力作为 compatible minor。不得将 Kit Release 解释为 adopter adoption。
- Non-goals:
  - 不改变 `core/`、既有 `schemas/kos-record-v1.schema.json`、`scripts/kos_validate.py` enforcement 或 `required`。
  - 不修改 Universe Keyboard 或其他 adopter；不自动迁移 adopter / Active Assignment / 历史 evidence。
  - 不绕过失败的本地门禁、review finding、PR required checks、分支保护或远端身份核验。
  - 不创建 v0.9.0 tag 或 Release，除非实际 PR merge commit 已核实且候选全部门禁通过。
- Required Inputs: 当前 `origin/main`、最新 GitHub Release/tag、KOS-KIT-RELEASE-PREP-001 证据和独立复审、KOS Kit compatibility/versioning conventions、`tests/run.sh` 与发行证据专项测试。

## Responsibilities

- Domain Owner / Product Approver: Human Product Owner acting as KOS Kit Product Lead
- Executor: 当前 Codex executor；单写者，负责版本文档、验证、commit、PR、merge、tag 与 Release 执行
- Environment Executor: 当前 Codex executor；仅在隔离 KOS Kit checkout 运行本地检查与获授权 GitHub 操作
- Human Dependency: 若基线发生未预期变动、必需门禁失败、review 出现阻塞 finding、版本/tag 冲突或需要范围外决定，停止并交回 Human Product Owner
- Architecture Reviewer: 精确候选冻结后全新独立只读 reviewer；不得是 Executor、Quality reviewer 或 evidence author
- Quality Reviewer: 精确候选冻结后全新独立只读 reviewer；须独立运行本 Assignment 所列检查

复审 runtime、baseline、tree、payload digest、结论、findings 和命令结果写入各自 receipt。候选内容变化后必须重新冻结摘要并重跑受影响检查和复审。

## Gates

- Entry Criteria:
  - `origin/main`、最新 GitHub Release/tag、PR 状态及 `v0.9.0` tag 冲突状态已核验。
  - 本 Assignment 和 Product Decision 记录了用户授权、精确版本、范围和非目标。
  - P2 remediation 的 Architecture / Quality receipts 已关闭对应问题；adopter boundaries 保持明确。
- Exit Criteria:
  - `VERSION` 为 `0.9.0`，CHANGELOG 使用 `0.9.0` 标题并记录兼容 minor 影响；不残留未发布候选占位。
  - 最终 13-file payload digest 从被冻结 tree blobs 独立复算；最终 Architecture 与 Quality 对同一候选分别给出无未解决阻塞项的独立结论。
  - `PYTHONDONTWRITEBYTECODE=1 bash tests/run.sh`、发行证据专项测试、schema/fixture JSON、Python 编译、Markdown 本地链接和 diff whitespace 检查通过。
  - 本地质量门在 push/merge 前通过；PR 所需 hosted checks 全绿，无需绕过分支保护。
  - PR merged state 与 merge commit 核验通过；`v0.9.0` tag 和正式 GitHub Release 均指向同一 merge commit，页面显示非 draft / 非 prerelease。
  - 记录精确 tag、merge commit、Release URL、最终摘要和未执行的 adopter 迁移边界。
- Stop Conditions:
  - 远端 `main`、tag、PR 或 latest Release 已与入场基线漂移且无法在授权候选范围内安全整合。
  - v0.9.0 已存在或指向不同 commit；Release 已存在；候选与目标 tag 关系不唯一。
  - 任一 required test/review/PR check 失败，出现未关闭阻塞 finding，或需要改动本 Assignment 非目标。
  - GitHub 身份、merge commit、tag target 或正式 Release 无法独立核验。

## Handoff

- Handoff Target: Human Product Owner acting as KOS Kit Product Lead
- Required Handoff Content: PR URL/state、merge commit、tag target、GitHub Release URL/state、最终 payload digest、独立 review receipts、测试/hosted check 结果及 adopter non-claims。
- Revalidation Trigger: baseline、payload、version、review input、PR checks、tag target 或 Release metadata 变化。

## History

- `2026-09-24 Asia/Shanghai`: Human Product Owner authorized opening the PR, version selection and subsequent release actions. Verified latest Release was `v0.8.0`, remote `main` was `cab8f076ca88867f7f73d4bd7a6d7c5f0f5eb7c8`, and no PR was open. Executor selected compatible minor `v0.9.0` under the delegated version decision and recorded the scope in the linked Product Decision. No adopter migration is authorized.
- Candidate content digest: `2c7663ed1b150863206e0617f90ea493a68a092ac3c8e69669681bf3c023088c` (ordered 13-file payload; candidate tree identity is recorded in the independent review receipts).
- `2026-09-25 Asia/Shanghai`: PR #8 merged at `c98b2813240e22b2ac7fec44b2445321b03f73e0`; its tree is the reviewed candidate tree `b84cfd76d7ca7cd0064da1de528c01135fe57566`. Annotated tag `v0.9.0` resolves to the same commit, and the GitHub Release was published as a non-draft, non-prerelease. Final review receipts and observed local/hosted check boundaries are recorded in the [release closeout evidence](../evidence/KOS-KIT-RELEASE-001-v0.9.0-release-closeout.md). No adopter migration occurred.
