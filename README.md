# KOS Agent Kit

KOS Agent Kit 是一套可移植的、仓库内运行的 AI 协作治理骨架。

**给新 AI 的最小入口：**在目标项目工作区提供本仓库地址后，先阅读 [BOOTSTRAP.md](BOOTSTRAP.md)。它定义了只给一条地址时允许的安全初始化范围与停止条件。

它把成熟的知识治理分为三层：

1. **KOS 2.0 内核**：权威分离、单一事实来源、Assignment、生命周期与停止条件。
2. **KOS 2.1 运行包**：当前状态、状态同步、残余项闭环、证据等级和 Active Work 卫生。
3. **KOS 2.2 可靠性包**：机器可读记录、显式 Gate/Evidence/Authorization、只读一致性校验和渐进采用。
4. **项目 Profile**：项目自己的角色、文档位置、验证命令、发布门和领域 Playbook。

对于会用多 agent 或跨 Codex / Grok Build / 其他 AI 协作的项目，KOS 还提供可选的
[AI 编排合同](ops/agent-orchestration.md)。它定义能力等级、逻辑 review-lane 连续性、
跨 provider handoff 与安全降级，不改冻结内核；项目只有在自己的 Upgrade Review 中采用后才生效。

对于会分发预编译第三方二进制、原生插件或模型运行时的项目，KOS 2.1 提供可选的
[Artifact 供应链 Gate](ops/third-party-artifact-gate.md)。它固定通用准入字段；技术栈与
许可证结论仍必须由采用项目记录和批准。

对于依赖真人、真实设备或昂贵环境步骤的正式证据，KOS 2.1 还提供可选的
[人工参与证据运行 Gate](ops/human-operated-evidence-gate.md)。它要求在消耗人工轮次前冻结
实际运行载荷、标注命令副作用并完成机器预检，避免把决定性失效条件留到人工操作之后。

需要了解可选发布证据合同的项目，请从[合同正文](ops/release-evidence.md)进入；该文件是相关
字段、状态与判定规则的唯一来源。是否采用由项目在自己的 Upgrade Review 中决定。

可选 [Agent 执行与指令卫生](ops/agent-execution.md) 帮助项目保留当前授权、按阶段处理依赖、
选择适用验证并审查整个模型可见文档面。采用时使用 [行为评估](docs/agent-execution-evaluation.md)。

可选 [Task Workspace V0](ops/task-workspace.md) 让不同 lane 通过 Git 中的 BRIEF 与只追加 log 接力同一任务；
它是同步式交接索引，不是 Source of Truth，也不产生授权。是否采用由项目在自己的 Upgrade Review 中决定。

它不是自动授权系统。产品、架构和质量结论仍由项目指定的人或角色作出；校验脚本只报告缺失或矛盾。

## 在新项目中采用

将此仓库作为 Git submodule、subtree，或直接复制 `templates/` 到目标项目。然后：

1. KOS 2.0/2.1 项目使用 `templates/.kos/project.yaml`；准备采用 KOS 2.2 时，另由项目 Upgrade Assignment 审查 `templates/.kos/project.json`，先以 `advisory` 启用。
2. 复制 `templates/AGENTS.md` 和 `templates/docs/`，并把其中的项目路径、角色和门禁改为实际事实。
3. 为该项目编写或链接领域 Playbook、ADR、验证命令与发布证据规则。
4. 运行 `bash scripts/validate-kos.sh <project-root>`。KOS 2.2 需要显式 `KOS_AS_OF=<ISO-8601>`；通过仅表示结构满足配置规则，**不表示任何 Product、Quality、Gate、merge 或 release 已通过**。

对于长期采用，复制 `templates/scripts/check-kos-update.sh` 与 `templates/.github/workflows/kos-upstream-advisory.yml`，并配置私有上游读取 token。上游发布后，工作流会创建可审计的 Upgrade Review Issue；不会自动应用规则。详见 [core/upgrade-governance.md](core/upgrade-governance.md)。

详细采用步骤见 [docs/adoption-guide.md](docs/adoption-guide.md)，分层边界见 [docs/project-adaptation.md](docs/project-adaptation.md)。

## 版本与兼容性

- `core/` 是稳定治理内核；破坏性改变必须提升主版本。
- `ops/` 是内核运行卫生包；不可覆盖 `core/` 的权威规则。
- `templates/` 只生成项目起点。项目内已经记录的决定与事实始终优先于本仓库模板。
- Kit 发布使用 GitHub Release；项目必须在 Profile 中记录采用版本与升级决定。
- 已发布版本以 GitHub Release 的 tag 及其目标 commit 为准；仓库根目录的 `VERSION` 是候选准备元数据，不是最新已发布版本索引，也不能证明 tag 或 Release 已创建。
- 修改 `VERSION`、创建 Git tag、发布 GitHub Release 均须有各自明确的 Product 授权。

## 仓库结构

```text
core/       KOS 2.0 可移植治理内核（含角色与文档权威合同）
ops/        KOS 2.1 运行卫生包与 KOS 2.2 可靠性包
templates/  新项目的最小可用治理文件
schemas/    Project Profile 与独立可选 schema
scripts/    只读结构校验
docs/       采用与项目适配指南
```

例如，[release-evidence-v1.schema.json](schemas/release-evidence-v1.schema.json) 是独立的可选 schema，
不接入既有 KOS record schema 或 validator；使用边界以[发布证据合同](ops/release-evidence.md)为准。

KOS 2.2 的合同见 [`ops/kos-2.2-operational-reliability.md`](ops/kos-2.2-operational-reliability.md)，渐进采用见 [`docs/kos-2.2-adoption.md`](docs/kos-2.2-adoption.md)。可选 AI 编排合同见 [`ops/agent-orchestration.md`](ops/agent-orchestration.md)，其采用项目可复制模板见 `templates/docs/ORCHESTRATION_PLAN.md`。
