# KOS-KIT-RELEASE-PREP-001 — P2 Remediation Architecture Review Receipt

## 审查身份与冻结输入

| Field | Value |
|---|---|
| Reviewer runtime | 全新独立 Architecture reviewer runtime：`/root/kos_release_p2_arch_rereview` |
| Reviewer role | Architecture reviewer；不是候选 Executor、evidence author、首次 Architecture reviewer 或 Quality reviewer |
| Assignment | `KOS-KIT-RELEASE-PREP-001` |
| Candidate baseline | `cab8f076ca88867f7f73d4bd7a6d7c5f0f5eb7c8` |
| Candidate tree | `37bf06efcdab87077a25348c0d4b9b844951a2de` |
| Candidate payload digest | `7412da546eadbd741ff3cc91bde7b85e73668fa98c89a1f3e59ee46148c191f3` |
| Reviewed at | `2026-09-24T22:52:04+08:00` |

本次候选输入是独立的 Git tree 对象，不是当前 `HEAD` 或工作区。当前 tree 类型核验为
`tree`，baseline 类型核验为 `commit`。我按
`docs/evidence/KOS-KIT-RELEASE-PREP-001.md` 与
`docs/evidence/KOS-KIT-RELEASE-PREP-001-p2-remediation.md` 的 ordered payload list，
对以下 13 个路径执行 `git cat-file blob <tree>:<path>` 的原始字节拼接并计算 SHA-256，
结果为上表摘要：

1. `README.md`
2. `CHANGELOG.md`
3. `VERSION`
4. `docs/adoption-guide.md`
5. `docs/assignments/KOS-RELEASE-EVIDENCE-PORTABILITY-001.md`
6. `docs/assignments/KOS-RELEASE-EVIDENCE-PORTABILITY-002.md`
7. `docs/product-decisions/KOS-RELEASE-EVIDENCE-PORTABILITY-002-adoption.md`
8. `ops/release-evidence.md`
9. `schemas/release-evidence-v1.schema.json`
10. `scripts/validate_release_evidence.py`
11. `templates/docs/RELEASE_EVIDENCE_PROFILE.md`
12. `tests/fixtures/release_evidence_cases.json`
13. `tests/test_release_evidence.py`

13 个路径均存在于指定 tree，计算结果与 `7412da…191f3` 完全匹配。候选状态
Assignment `docs/assignments/KOS-KIT-RELEASE-PREP-001.md` 也从该 tree 精确读取；其
Current Status 明确写为“已按 Human Product Owner 指示修复 3 项 P2 并冻结新候选；精确候选
复审待完成”，与本复审阶段一致。原 Architecture receipt 仅作为本次 P2 范围与原始问题的
输入参考；以下判断独立基于候选 tree 内容作出。

## 结论

**Pass：P2-ARCH-001、P2-ARCH-002、P2-ARCH-003 均已关闭；未发现新的 P0、P1 或 P2 Architecture finding。**

该结论只表示本精确 candidate tree 的 Architecture、权威边界和文档治理复核结果，不表示
Quality、Product、Gate、merge、tag、GitHub Release 或 adopter acceptance 已完成。

## P2 逐项复核

### P2-ARCH-001 — parent design Assignment 的生命周期歧义：已关闭

- `docs/assignments/KOS-RELEASE-EVIDENCE-PORTABILITY-001.md` 的 Current Status 已明确标记为
  `Proposed — historical design slice; implementation handed to successor`。
- Current Phase 明确说明该 parent design 自身未独立复审，后续实现与 Kit-side adoption 分别由
  successor Assignment 和链接的 Product Decision 承接；Next handoff 直接指向这两个当前记录。
- 历史范围说明把下文 `Not started` 限定为 parent design 自身的 review records，并明确不表示
  successor 状态、Kit 当前 contract/adoption 状态或任何 adopter adoption。
- `Review Records` 继续保留“parent design 未开始独立复审”的事实，并明确不对 successor
  implementation candidate 作 Architecture / Quality claim。该事实没有被修复工作抹掉，也没有
  被误报为 adopter 已采用。

因此，parent design 的历史生命周期与 successor/Kit-side Product Decision 的当前权威已分开；
没有把 parent design 的未复审状态错误提升为当前实现或 adopter 状态。

### P2-ARCH-002 — README/adoption guide 重复 contract 实质规则：已关闭

- `README.md` 的发布证据段落现在只提供合同入口，并明确 `ops/release-evidence.md` 是字段、
  状态与判定规则的唯一来源。
- `docs/adoption-guide.md` 只说明在 adopter 自己的 Upgrade Review 中考虑采用，并链接合同正文
  与 profile 模板；同时明确字段、状态、schema/evaluator 使用、验证和重新核对规则以合同正文
  为准。
- 两个导航文档没有重新枚举 `current-proof`、`comparator`、`pending`、`none`、claim
  binding、freshness、P-01/D-01 或 promotion 的可判定语义。README 中与 Bootstrap/授权有关的
  通用边界不是发布证据合同的重复规则。

因此 `ops/release-evidence.md` 保持唯一 contract Source of Truth，README 与 adoption guide
只承担发现路径和采用入口，原 P2 的漂移风险已消除。

### P2-ARCH-003 — README 未发现 standalone optional schema：已关闭

- `README.md` 的仓库结构现在把 `schemas/` 描述为“Project Profile 与独立可选 schema”。
- 该文件显式链接 `schemas/release-evidence-v1.schema.json`，并说明它不接入既有 KOS record
  schema 或 validator；使用边界回指 `ops/release-evidence.md`。
- 候选的 Product Decision、实现 Assignment 与 contract 正文一致地保留 additive optional
  边界，未把该 schema 变成既有 `required` enforcement。

因此零上下文读者可以发现 standalone optional schema，同时不会把它误解为既有 record schema
或 validator 的接入。

## 候选整体 Architecture 边界复核

- **Authority / source of truth：** `core/kos-2.0-spec.md` 的 authority separation 与单一
  Source of Truth 原则仍由候选遵守。`ops/release-evidence.md` 拥有发布证据 contract 的
  字段、状态、绑定与判定规则；schema 是结构 artifact，evaluator 输出是 derived classification，
  不拥有 Product、Quality、Gate 或 Release authority。README/adoption guide 只路由到该来源。
- **Lifecycle：** parent design 明确是历史且未独立复审；successor Assignment 的状态记录为
  `Completed`；Kit release-preparation Assignment 在本 tree 中为 `Active` 且明确处于 P2 修复后
  的精确复审待完成阶段。三者没有被同一个历史状态混写。
- **Optional adoption：** Kit-side Product Decision 明确采用的是 optional contract；adopter
  必须在自己的 Upgrade Review 中 pin Kit/contract/schema/evaluator 并决定是否采用。既有 adopter、
  Active Assignment、历史 evidence 和既有结论不会自动迁移、重算或改写；parent design 的
  non-claim 也明确保留。
- **Version / publication：** `VERSION` tree blob 仍为 `0.7.0`。README 和候选 Assignment
  明确已发布身份来自 GitHub Release tag 及其目标 commit，`VERSION` 只是候选准备元数据；
  changelog 将本内容标为 `Unreleased — Proposed local candidate`。版本选择、`VERSION` 变更、
  commit、push、PR、merge、tag 与 Release 都仍是独立未消费权限。
- **Frozen core boundary：** baseline 到 candidate tree 的 diff 中，`core/`、既有
  `schemas/kos-record-v1.schema.json`、既有 `scripts/kos_validate.py` 和 `VERSION` 均无变化。
  新增 release-evidence schema/evaluator 保持 optional surface，没有改变冻结 KOS 2.0 或既有
  validator 的 enforcement。

未发现除本次三项 P2 之外的 Architecture finding。

## 审查边界与非授权声明

本 receipt 只覆盖指定 baseline、candidate tree 与 payload digest 的 Architecture、authority、
lifecycle、source-of-truth、optional-adoption、version、standalone schema 和 frozen-core
边界。未执行测试、hosted CI、GitHub API、设备/运行时验证、adopter Upgrade Review、Product
Gate、Quality acceptance 或 Release decision；这些状态不由本 receipt 推断。

本审查为只读复核；除写入本 receipt 外未修改候选 payload，不执行 commit、push、PR、merge、tag、
GitHub Release、版本变更、adopter migration 或任何外部状态操作。本 receipt 不改变候选 payload
摘要，也不授权任何后续发布动作。
