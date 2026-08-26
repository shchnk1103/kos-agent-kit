# Changelog

## Unreleased — target 0.5.0

### KOS 2.2 operational reliability

- Added an additive KOS 2.2 operations contract without changing the frozen KOS 2.0 kernel.
- Added versioned JSON Project Profile and record-envelope schemas.
- Added a deterministic, read-only standard-library validator with advisory/required modes, stable diagnostics, explicit evaluation time and parity fixtures.
- Added Gate, Evidence, Authorization, Review Finding, Human Test Packet and Handoff Snapshot templates.
- Added gradual-adoption guidance; validation does not create Product, Quality, Gate, merge or release authority.

本文件记录 Kit 的已发布版本和明确标为 Unreleased 的候选变更。项目内的事实与决定仍以项目自己的
Source of Truth 为准。

### Human-operated evidence run gate

- KOS 2.1 可选 H-01：为真人、真实设备和高成本环境证据增加人工成本门；
- 不可变运行清单、命令副作用账本、证据就绪复核、单向状态机与作废账本；
- 内容无关的结构化 receipt 与渐进披露输出规则，在不降低验证强度的前提下减少重复操作和上下文成本；
- 分离的 `HUMAN_OPERATED_EVIDENCE_RUN.md` 和冻结 `HUMAN_OPERATED_EVIDENCE_MANIFEST.md` 项目模板，
  以及 Reading Maps 路由。

### 0.5.0 upgrade impact

`v0.5.0` 是兼容的 `minor` 版本。只有把真人或昂贵环境步骤用于正式证据的项目才需要采用 H-01；
采用后必须把项目特有的载荷身份、命令副作用、隐私、清理与授权规则写入项目合同。该 Gate 不改变
既有 Product、Architecture 或 Quality 权威，也不自动批准新的人工轮次。

## 0.4.0 — Optional third-party artifact supply-chain gate

### Added

- KOS 2.1 可选 G-01：预编译第三方二进制、原生插件和模型运行时的供应链 Gate；
- 可复制的 `SUPPLY_CHAIN_ARTIFACT_GATE.md` 模板与 Reading Maps 路由；
- 通用的来源、许可证/来源处置、可复现构建、目标产物、运行时激活、回滚和独立验证字段。

### Upgrade impact

`v0.4.0` 是兼容的 `minor` 版本。只有采用第三方预编译 artifact 的项目才需要复制模板并在其
Assignment 中启用 G-01；该 Gate 不改变既有项目事实，也不构成法律或发布批准。

## 0.3.0 — One-Link Bootstrap

### Added

- 顶层 `BOOTSTRAP.md`，将“在目标项目中只提供 Kit 地址”定义为受限初始化合同；
- Bootstrap Report 模板及启动事实、未知项和冲突的记录结构；
- 明确固定 Release、保护既有 Source of Truth、禁止默认外部写入和不自动接受 Gate 的边界。

### Upgrade impact

`v0.3.0` 是兼容的 `minor` 版本。项目可采用 One-Link Bootstrap；启用前不需要改变现有项目事实。

## 0.2.0 — Upgrade governance

### Added

- Project Profile 中的上游、采用版本、检查时间、升级负责人和通知策略字段；
- KOS 升级政策、项目升级状态页与升级决定记录模板；
- 只读上游 Release 检查脚本；
- 可选 GitHub Actions 周期性检查：发现更新时创建或复用目标项目中的升级复核 Issue；
- 变更分级与人类复核边界。

### Upgrade impact

采用本版本的项目必须填写新的 `kit_upgrade` Profile 字段，并建立 `docs/kos/UPGRADE_STATUS.md`。这是一项治理能力增强；是否接受某个上游版本仍由项目的指定 owner 决定。

## 0.1.0 — Initial portable kit

- KOS 2.0 可移植内核、KOS 2.1 运行卫生包、项目模板和结构校验。
