# 第 3.3 节 Decision 草案：PD-KOS-WORKSPACE-001-R5-SECTION-33

**性质：** 草案。在 Human 按文末原话确认本文件的 sha256 之前，本文件不是 accepted Decision，不签发、不消费任何 AUTH，不授权开分支、推送、PR、`@codex review`、删除或 merge。本文件的 sha256 不写进本文件，只由确认原话引用。

**不改：** `docs/design/kos-workspace-001-phase-R5.md`（Rev 6，sha256 `3b69a71b5c671eaa4062f1c99f65f78251946730702d9147dcc911012ddb9b7a`）、`CHANGELOG.md`、allowlist、BDA-R5、AUTH-R5。本草案放在 `/Users/doubleshy0n/Dev/kw001/human-seen/`，不进入 git。

**起草依据：** Human 2026-10-10 的「为第 3.3 节起草 Decision。」阶段文档第 3.3 节 Entry 是 archive 已生效且原话已入 History，再加该组自己的 accepted Decision 与 AUTH（P-12）。P-12 的默认是各组另立 Decision，不用 Supplement 扩大 AUTH-R5。PLAN:97 要求每项收紧有独立 accepted Decision，并且已经实施或被明确拒绝。

## 1. 已成立的 Entry 事实

这些事实已经在 `main` `c802b1da931f31e74bd9f554e83884a42b1b7da0` 的 Assignment History 里。本草案只引用，不重开。

- archive 生效时刻 `2026-10-10T14:42:11+08:00`。原话：「授权逐字确认「archive 生效」，当然我希望你可以以一种高质量又节省tokens的方式尽快完成整个任务。」
- S1 squash `1bc67b178c6eb25610a8989aa4da94f0e1d5b077`。Human 已接受该树等于 `7dde879f5ffaf9af1403cdabe8370bb02a490285`，不等于 cW。阶段文档 X3 仍写 squash tree = cW tree。本草案不修改这句。
- REC-1 squash 同上 `c802b1d`，父提交 `1bc67b1`，树等于 `8cbdbb1197a7dc11b41da41f1d5e0cf82a680b89`。RES-24 为 `released`。RES-25 为 `live`，`pr_ref` 只有 `number` 34，`head_sha`、`merge_commit`、`merge_authorization_ref` 仍是 null。
- 第 `r5-` 行预算已用完。不得登记第 3 个 `r5-` 行。

## 2. 本组划分

默认按阶段文档第 3.3 节的子弹划分。确认本文件只接受这个划分和下面的默认，不接受任何一组的实施。

| 组 | 阶段文档条目 | 内容 | 本草案的默认 |
|---|---|---|---|
| G33-A | [APR] 第 2 项 | R2F1-01 / R2S5-02 剩余、R2F1-02、R2F1-03。来源 WR 第七节。修复是解除 `--apply` 或真实 adapter 禁令的前置，修复本身不解除禁令（Q-8） | 以后单独 Decision + AUTH。本文件不授权改代码 |
| G33-B | [APR] 第 7 项 | R2S9-05：`--consistency` 区分「首提交待 PR 编号」 | 以后单独 Decision + AUTH |
| G33-C | [APR] 第 8 项 | evidence-hold 的归档、校验、删除。与 envelope 级 `archive` 不是同一机制（阶段文档第 3.4 节 (10)） | 以后单独 Decision。默认可以决定不做。本文件不授权删除任何 evidence-hold 原件 |
| G33-D | [APR] 第 3、9 项 | Profile 字段、`op` / `environment_lease` binding kind、schema minor、validator advisory、可选 PR/CI 检查 | 以后单独 Decision + AUTH。不改 `schemas/kos-record-v1.schema.json`，不改 `scripts/kos_validate.py` 的默认行为，不把检查设为 `required` |
| G33-E | [APR] 第 4 项 | R2F2-01：fast path 在畸形 JSON 与未闭合 fence 时也报 `record_unreadable` | 以后单独 Decision + AUTH |
| G33-F | [APR] 第 5 项 | 测试清单逐项。W3 / A5（KW:1848）已在 S1 的 V-ARC-11，不再列入 | 以后单独 Decision + AUTH。未列入的子项不得在实施时顺手改掉 |
| G33-G | [APR] 第 6 项 | WR 第七节 11 处过时措辞；S10-Q-01；R2S7-05；CHANGELOG 替换 CL:30–31 并补 archive 条目 | 以后单独 Decision + AUTH。在该组完成前，CHANGELOG 仍不提 archive |
| G33-H | [APR] 第 10 项 | D-7：README 一行索引与 `docs/project-adaptation.md` 的最小澄清。须另有逐字 D-7 确认，并引用 PR2-2 | 以后单独 Decision。确认本文件不等于 D-7 确认 |
| G33-I | RES-2..7 | 这些已释放行没有 `pr_ref`，按 [ARD] A-3 不可归档。阶段文档把「是否另立 Decision 修改 A-3」列为后续项 | **明确拒绝修改 A-3。** RES-2..7 继续不可归档。确认本文件后，这一项算 PLAN:97 的「明确拒绝」，不再另立 Decision |
| G33-J | R5Ra5-Q-351（L-5） | fast path 对有 kos-record 围栏但提取失败的 `.md` 改为 `unreadable` | 保持另立。不并入 G33-E。本文件不授权 |

阶段文档里的 AS: 行号是 R5 之前的 Assignment。实施任何一组之前，先在当时的 `main` 上重新定位原文，不沿用旧行号。

## 3. 问题项（不答即按默认）

- **D33-1（效力）：** 默认本文件只接受第 2 节的划分和本节的默认。不签发 AUTH，不扩展 AUTH-R5。备选：把本文件当成全部组的实施 Decision。不推荐，因为这违反 P-12 和 PLAN:97。
- **D33-2（G33-I）：** 默认明确拒绝修改 A-3。备选：G33-I 另立 Decision，本文件不拒绝也不接受。
- **D33-3（次序）：** 默认不规定次序。以后由 Human 点名打开哪一组。备选：固定先 G33-G，再 G33-F，再 G33-B。
- **D33-4（Close 与 RES-25）：** 默认二者都不在本文件内。Assignment 保持 `active`。RES-25 保持 `live`，不补 `pr_ref` 的三个 null，不删除远端分支。删除仍须一个不在 `r5-` 前缀下的记录分支，以及该前缀自己的 Decision、执行 AUTH 和分支删除 AUTH。备选：把 Close 或删除写进本文件。不推荐，第 3.3 节没有这两项。
- **D33-5（禁令）：** 默认两项禁令保持。真实路径 `kos_cleanup --apply`、真实 lease、真实 adapter 都不授权。G33-A 修好也不解除。
- **D33-6（分支）：** 默认不登记新台账行，不开分支。某一组以后需要分支时，由该组 Decision 写新前缀、`max_rows` 和 merge 条款。不得使用 `kos-workspace-001/r5-`。
- **D33-7（审阅）：** 默认确认本文件不需要新的 lane。任一实施组在签发 AUTH 之前，仍要两条 lane 只读 review，并按 HD2-7 确认该组自己的文本。

## 4. 确认后才会发生的事

Human 确认之后，下一步只是把本文件原字节落库，并在 Assignment History 追加确认原话。那一步本身还没有 AUTH，所以确认不等于可以开 PR。落库方式留到确认之后另写，不在本草案里预签 merge 条款。

## 5. 确认原话

确认第 3.3 节 Decision 草案 `2026-10-10-1518-R5-section-33-decision-draft.md`，sha256 `<本文件完整 sha256>`，D33-1..D33-7 按默认
