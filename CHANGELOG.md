# Changelog

本文件记录 Kit 的已发布版本。项目内的事实与决定仍以项目自己的 Source of Truth 为准。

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
