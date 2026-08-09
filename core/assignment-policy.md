# 通用 Assignment 契约

每个改变项目或外部状态、需要实现/证据、跨越 Gate 或需要交接的正式任务都必须有 Assignment。

## 必填字段

- Task ID / 标题
- Assignment Authority 与决定来源、日期、时区
- Scope、Non-goals、Required Inputs
- 一个 Domain Owner 与一个 Executor
- Environment Executor、Human Dependency、Architecture Reviewer、Quality Reviewer（明确命名或有理由地标记 `Not Applicable`）
- Product Approver
- Entry Criteria、Exit Criteria、Stop Conditions
- Handoff Target、Required Handoff Content、Revalidation Trigger
- Lifecycle Status 与 Current Phase

`UNKNOWN` 是诚实的未决状态，但会阻止任务进入 `Ready` 或 `Active`。

## Current Status

所有 `Ready` 或 `Active` Assignment 的开头都应包含一个短小 Current Status：

| Field | Value |
|---|---|
| Lifecycle | |
| Current Phase | |
| Material non-claims | |
| Next handoff / decision | |
| Residuals | None / link |

历史清单与阶段日志必须置于分隔线之后，避免读者把历史限制误读为当前授权。
