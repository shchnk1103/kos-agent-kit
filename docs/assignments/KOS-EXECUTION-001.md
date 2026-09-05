# Assignment: KOS-EXECUTION-001 — 执行规则与 Astra 指令卫生

## Current Status

| Field | Value |
|---|---|
| Lifecycle | Reviewed |
| Current Phase | Human Product approved PR #5 merge and v0.7.0 Release; publication in progress |
| Material non-claims | No core/schema/validator change; no published Release; no automatic adopter migration |
| Next handoff / decision | Execute approved merge/Release and verify tag |
| Residuals | Technical review findings closed; publication verification pending |

## Authority

- Assignment Authority / Product Approver: Human Product Owner acting as Product Lead.
- Decision Source / Date: 当前 Codex 会话，2026-09-05 Asia/Shanghai，用户要求“把刚才你找出来的问题都修复并推进升级KOS”。
- Scope: 已报告的执行/指令问题；可选运行包、模板修正、评估场景、版本候选、隔离提交与 PR 准备；Universe Keyboard 的适配由其本地 Assignment 记录。
- Non-goals: core 权威/生命周期改变、schema/validator 强制、required、第三方采用者自动迁移；无具体最终批准前不 merge/tag/publish。
- Repository Change Types: Contract (optional ops), Documentation, Evidence.
- Governance baseline: v0.6.0, pinned a16c93281718f97cb580935c5043562c39f3a1d1; proposed v0.7.0 does not govern this task's entry.

## Responsibilities

- Domain Owner / Executor: Architecture & Knowledge Steward / 当前 Codex executor。
- Environment Executor: 当前 Codex executor，隔离副本本地检查与获授权 GitHub 分支/PR 操作。
- Human Dependency: Human Product Owner，最终接受与 merge/Release 决定；不阻塞已授权候选准备。
- Architecture Reviewer: KOS-EXECUTION-001/architecture 独立只读 Codex CLI runtime。
- Quality Reviewer: KOS-EXECUTION-001/quality 独立只读 Codex CLI runtime。
- 上述技术执行分工为本次授权的有界实施安排，不转移永久所有权或人类 Gate。

## Inputs and Gates

Required Inputs: core/、ops/agent-orchestration.md、升级治理、已发布 v0.6.0、当前项目审查与官方 Astra 指南。
Entry: 用户实施授权、已确认基线、隔离副本；Reviewer runtime 无法启动时不得声称独立通过。
Exit: 八项发现有修复/证据映射；完整 Kit tests 通过；链接与差异检查；独立 Architecture/Quality 结论；候选 PR 与发布影响说明。
Stop: 需要修改 core 或放宽 UNKNOWN/Gate、越界、无法验证的 provider 能力、缺失 reviewer；阻止相关依赖阶段。

## Handoff

Handoff Target: Human Product Owner。
Required Handoff: 两仓库候选提交/PR、独立 review、验证及未运行项、兼容性、版本和采用状态。
Revalidation: scope、基线、review independence、模板行为或发布意图改变。

## Historical 2026-09-05 execution checkpoint (availability superseded)

Candidate implementation is retained in an isolated feature branch. Reviewer CLI attempts reached account
usage limits before final output; no independent conclusion exists. Draft PR only, not merge-ready.
See [review attempts](../reviews/kos-execution-001-review-status.md).

## Human publication approval

当前会话中，用户对“是否批准合并 KOS #5 并发布 v0.7.0？”明确回复“批准！”。该决定授权本 PR 合并及该版本发布；不授权 Universe Keyboard #99 合并或自动采用。发布完成以 GitHub Release 和 tag 指向的提交核验为准。
