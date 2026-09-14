# 采用指南

## 采用前的最小决定

在复制模板前，项目的人类负责人必须明确：产品批准人、架构治理人、质量结论人、领域所有权、证据标准和发布门。Kit 不能代替这些决定。

## 手工初始化

从 `templates/` 复制到目标项目，保留项目现有真实文档优先。不要将模板覆盖到已有的 Assignment、ADR 或领域 Source of Truth。

然后填写 `.kos/project.yaml`，替换所有 `TODO`，为项目增加领域 Playbook，并将项目入口链接到实际文件。

若项目分发或运行第三方预编译二进制、原生插件或模型运行时，额外复制
`templates/docs/SUPPLY_CHAIN_ARTIFACT_GATE.md`，并在 Reading Maps 中启用对应路由。该文件
是按项目填写的来源/许可证/构建/运行时/回滚合同；未采用此类 artifact 的项目不需要创建它。

若正式证据需要真人、真实设备或高成本环境步骤，额外复制
`templates/docs/HUMAN_OPERATED_EVIDENCE_RUN.md` 与
`templates/docs/HUMAN_OPERATED_EVIDENCE_MANIFEST.md`，并在 Assignment 中记录`采用 H-01`、`采用等价
且更严格的既有合同`或`不适用及理由`。模板只提供运行合同骨架；项目仍需填写实际载荷身份、命令
副作用、隐私、清理和人工授权规则。

若项目需要在日常测试、Beta 和 external 候选之间复用发布证据，可在自己的 Upgrade Review
中选择性采用 [`ops/release-evidence.md`](../ops/release-evidence.md)，并复制
`templates/docs/RELEASE_EVIDENCE_PROFILE.md`。项目必须固定 contract 版本、candidate
identity/context/ref、claim coverage、freshness、P-01 delivery、D-01 final validation、
promotion history、Evidence Owner Source 和重验证触发器；Profile 还必须记录 Kit
release/commit、schema/evaluator digest，以及 `Adopted`、`Deferred` 或 `Not applicable`
决定。`current-proof` 只是 KOS evaluator 的 derived classification，不是
Product/Quality/Release 结论。未来 observation、`UNKNOWN`、未绑定的 target、不同
artifact/context/profile、head 不一致、checker 失败或最终 tree 不匹配都必须保持
fail-closed。可以将 `schemas/release-evidence-v1.schema.json` 与
`scripts/validate_release_evidence.py` 固定版本地 vendoring 或复制到项目中；发布路径不
应依赖运行时联网读取上游 KOS 仓库。

若项目会用多 agent，或在 Codex / Grok Build / 其他 AI 之间切换实现与复审，可在自己的 Upgrade
Review 中采用可选 AI 编排合同 `ops/agent-orchestration.md`，并在用到多 agent / 多 provider 的
Assignment 里加入 `templates/docs/ORCHESTRATION_PLAN.md` 的可选 Orchestration Plan。该合同不改变
既有 Product / Architecture / Quality 权威；未采用的项目无需创建这些文件。

## One-Link Bootstrap

如果新 AI 已在目标项目工作区中，用户可以只提供 Kit 地址。AI 必须先读根目录的 [`BOOTSTRAP.md`](../BOOTSTRAP.md)，固定一个正式 Release，再只读盘点目标项目并在受限范围内初始化 KOS。它会把不能从仓库证实的身份、授权、验收和外部 Gate 保留为 `UNKNOWN`，并创建 Bootstrap Report；它不会改代码、CI、既有权威文件或推送提交。

## 上游升级与提醒

填写 Profile 的 `kit_upgrade` 字段，并复制 `docs/kos/`、`scripts/check-kos-update.sh` 与 `.github/workflows/kos-upstream-advisory.yml`。后者每周检查一次上游 GitHub Release；发现版本不同后，在目标项目创建或复用 Upgrade Review Issue，但不会自动修改任何文件。

若 Kit 仓库是私有的，目标项目需设置仅有上游读取权限的 `KOS_UPSTREAM_TOKEN` GitHub Actions secret。每次更新的采用、延期或不适用决定必须记录在 `docs/kos/UPGRADE_STATUS.md` 和升级记录中。详见 [`core/upgrade-governance.md`](../core/upgrade-governance.md)。

## 迁移已有项目

先完成只读盘点：源文件、目标文件、每项事实的 owner、链接改写、验证、回滚与停止条件。规范发布和文档迁移必须有独立 Assignment；不得边复制边把模板宣布为事实来源。

## 验证边界

`validate-kos.sh` 检查目录结构、Profile，以及项目存在 H-01 运行文件时的必填结构和明显占位符。它不
验证字段真实性、授权有效性或运行结果；还需要运行项目 Profile 中声明的实际测试、构建和人工 Gate。
