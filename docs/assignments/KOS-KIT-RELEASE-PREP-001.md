# Assignment: KOS-KIT-RELEASE-PREP-001 — KOS Kit 候选整合与发行准备

Policy version: 1.0.0

## Current Status

| Field | Value |
|---|---|
| Lifecycle | Completed |
| Current Phase | 三项 P2 修复已由独立 Architecture 复审关闭；最终候选完成独立 Architecture / Quality 复审和本地完整与专项测试，并由 successor 发布为 `v0.9.0`；详见 [发行收尾证据](../evidence/KOS-KIT-RELEASE-001-v0.9.0-release-closeout.md) |
| Material non-claims | 本准备 Assignment 不迁移 adopter；版本和发布执行权限由后续 [KOS-KIT-RELEASE-001](KOS-KIT-RELEASE-001.md) 记录，不从本 Assignment 推断 |
| Next handoff / decision | 本准备 Assignment 与 successor 发行流程均已完成；adopter 是否采用仍由各项目自己的 Upgrade Review 决定 |
| Residuals | None within this preparation Assignment; no adopter adoption or migration is implied |

---

## Authority

- Assignment Authority: Human Product Owner acting as KOS Kit Product Lead
- Decision Source / Date: 当前 Codex 会话，`2026-09-24 Asia/Shanghai`；用户明确批准“按照建议的下一步执行”，即准备并复核发行候选
- Product Approver: Human Product Owner acting as KOS Kit Product Lead
- This authorization: 仅限本 Assignment 的本地候选整合、文档状态协调、验证和独立 Architecture / Quality 复审；不消费任何版本或外部发布权限
- Follow-up authorization: 当前 Codex 会话，`2026-09-24 Asia/Shanghai`；Human Product Owner 明确要求处理 Architecture review 的 P2-ARCH-001、P2-ARCH-002、P2-ARCH-003。范围限于相关文档修正和精确候选重新核验，不包含外部发布动作。
- Subsequent authorization: 当前 Codex 会话，`2026-09-24 Asia/Shanghai`；Human Product Owner 授权开 PR、版本决策及后续发布动作。该权限由 successor [KOS-KIT-RELEASE-001](KOS-KIT-RELEASE-001.md) 承接，本准备 Assignment 不扩展自身范围。

## Boundary

- Scope:
  - 以已核验的 `origin/main` commit `cab8f076ca88867f7f73d4bd7a6d7c5f0f5eb7c8` 为候选基线，并整合 `codex/kos-release-evidence-portability-002` commit `f5c88d57f599d7ef352322ea7664f637fb288d60` 的可选 `kos.release-evidence` 能力；保留 PR #7 中已合并但尚未发行的 M-02 与 review-scope 更新。
  - 合并并协调两边的 Unreleased changelog 项；更新 README 的发行版本事实，明确 GitHub Release tag/目标 commit 是已发布版本标识，根目录 `VERSION` 只是候选准备元数据。
  - 将旧实现 Assignment 的当前状态镜像改为反映 Kit-side optional adoption 已由 Product Decision 记录，并将原实现 evidence 标记为历史候选证据。
  - 为合并候选生成可重现的精确内容摘要，运行 Kit 全量与发行证据专项检查，并取得与摘要绑定的独立 Architecture、Quality 复审记录。
  - 按 Human Product Owner 后续决定，仅处理首次 Architecture 复审中的 P2-ARCH-001/002/003；重新冻结摘要并返回独立 review lanes 核验修复。
- Candidate/version boundary: 本准备阶段开始时，远端最新发行是 `v0.8.0`，目标 commit `2c9907565bf6b6fcd00e698cc539d9e2db573bc5`；当时 `VERSION=0.7.0` 仅作候选元数据。此 Assignment 不负责选版或修改 `VERSION`；后续已授权的 `v0.9.0` 与发布执行范围见 successor Assignment 和 Product Decision。
- Non-goals:
  - 不修改冻结 KOS 2.0 core、既有 KOS record schema、既有 validator 或 `required` enforcement。
  - 不迁移任何 adopter 或既有 Active Assignment，不对 Universe Keyboard 作任何更改。
  - 本 Assignment 本身不执行 commit、push、PR、merge、tag 或 GitHub Release；后续用户授权由 successor Release Assignment 承接。
  - 不把本地验证、审查结果或 Kit-side optional adoption 表述为 Release / adopter acceptance。
- Required Inputs: 当前 `main`、PR #7 合并后的 changelog、旧发行证据分支及其 adoption Product Decision、`core/assignment-policy.md`、`core/upgrade-governance.md`、README、现有版本/Release 历史、Kit `tests/run.sh`。

## Responsibilities

- Domain Owner: Human Product Owner acting as KOS Kit Product Lead
- Executor: 当前 Codex executor；候选文件的唯一编辑者
- Environment Executor: 当前 Codex executor，在 `/private/tmp/kos-agent-kit-kos-ops-publish-001` 的隔离本地 checkout 运行只读/本地验证
- Human Dependency: Human Product Owner — 正式版本决定、`VERSION` 变更、commit、push、PR、merge、tag 与 Release
- Architecture Reviewer: 在精确候选冻结后启动的全新独立只读 Architecture reviewer runtime；不得是 Executor 或候选作者
- Quality Reviewer: 在精确候选冻结后启动的全新独立只读 Quality reviewer runtime；须与 Architecture reviewer、Executor 和 evidence author 不同
- Product Approver: Human Product Owner acting as KOS Kit Product Lead

复审 runtime 身份、输入摘要、结论和 findings 必须写入各自 review receipt。任何候选内容变更都会使其精确摘要和相应 review 失效；仅 review/evidence/status receipt 的后续记录不改变候选内容摘要。

## Gates

- Entry Criteria:
  - 当前 `main`、latest Release/tag、旧候选分支和本地 checkout 状态已核验。
  - Kit-side optional adoption decision 已存在；adopter adoption 仍明确独立。
  - 本 Assignment 写明了当前授权、角色、候选输入和发布非目标。
- Exit Criteria:
  - 所有候选内容来自上述两个基线；CHANGELOG 同时保留两组变更与兼容边界，且无冲突标记。
  - README 解释 Release tag 与 `VERSION` 候选元数据的关系；本 Assignment 不改 `VERSION` 或指定正式版本。
  - `PYTHONDONTWRITEBYTECODE=1 bash tests/run.sh`、发行证据专项测试、schema/fixture JSON、Python 编译、Markdown 本地链接和 diff whitespace 检查通过。
  - Architecture 与 Quality 分别由独立 runtime 对同一精确候选摘要给出 review receipt；不存在未解决的 P0/P1 或范围阻塞项；Human Product Owner 指定的三项 P2 已由复审记录确认关闭，或按新的 Product 决定处理。
  - 记录 candidate digest、测试命令与结果、审查摘要、残余事项及未消费的版本/发布权限。
- Stop Conditions:
  - 必须改动冻结 core、既有 schema/validator/required 或 adopter 事实才能继续。
  - 为了整合必须选择正式版本、改 `VERSION`、合并、发布或越过其他独立 Human Product Gate。
  - 基线身份或 review runtime 独立性不能证明；任一候选内容变更后未重算摘要或重做受影响验证/审查。
  - 必需检查失败且原因无法在本 Assignment 范围内修复，或 reviewer 提出范围外要求。

## Handoff

- Handoff Target: Human Product Owner acting as KOS Kit Product Lead; successor [KOS-KIT-RELEASE-001](KOS-KIT-RELEASE-001.md) has completed its authorized publication work
- Required Handoff Content: final candidate identity and digest, P2 remediation and exact-candidate reviews, local checks, PR/merge/tag/Release facts, and adopter non-claims are recorded in the linked assignments and evidence.
- Revalidation Trigger: 任一候选内容、基线、候选范围、版本政策或 reviewer 输入发生变化。

## History

- `2026-09-24 Asia/Shanghai`: Human Product Owner authorized the bounded release-preparation step. 当前工作仅准备和复核本地候选；所有正式发行动作保持未授权。
- `2026-09-24 Asia/Shanghai`: Initial local candidate tree `566cc39685838c89011fb9ac68a8f3db3a6f15cf` passed Kit tests 72/72 and focused release-evidence tests 20/20. Architecture identified three P2 documentation-governance findings; Quality returned Pass. That candidate was superseded by the P2 remediation recorded in [follow-up evidence](../evidence/KOS-KIT-RELEASE-PREP-001-p2-remediation.md), which binds the replacement tree and its exact review receipts. This history entry records the initial review event only.
- `2026-09-24 Asia/Shanghai`: Human Product Owner authorized remediation of P2-ARCH-001/002/003. README, adoption guide and the historical parent design Assignment were updated; payload digest is `7412da546eadbd741ff3cc91bde7b85e73668fa98c89a1f3e59ee46148c191f3`. Local relative-link and diff checks passed; exact-candidate Architecture re-review closed all three P2 with no new finding, and independent Quality returned Pass with P0/P1/P2=0. Quality reran full tests 72/72 and focused tests 20/20; see [P2 remediation evidence](../evidence/KOS-KIT-RELEASE-PREP-001-p2-remediation.md) and linked receipts for frozen tree identity. No publication action was taken.
- `2026-09-24 Asia/Shanghai`: Human Product Owner authorized opening a PR and the version/release follow-up. The separate `KOS-KIT-RELEASE-001` Assignment and Product Decision select compatible minor `v0.9.0`; this handoff does not change the exact-candidate review receipts above.
- `2026-09-25 Asia/Shanghai`: The successor Release Assignment completed PR #8, merge, `v0.9.0` tag and GitHub Release. The exact release identity and final Architecture/Quality receipts are linked from [release closeout evidence](../evidence/KOS-KIT-RELEASE-001-v0.9.0-release-closeout.md). This preparation Assignment has no remaining findings or adopter migration scope.
