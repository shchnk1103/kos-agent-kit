# Plan: KOS-WORKSPACE-002 — WBRLG（Kit 侧）Rev 1

> 基线 `main` `bedee83cd65dee5148d6475b5f971de183adf097`。设计输入：审计草案 sha256 `ea9c3458…1730`。阶段标签 W0、W-DOC、W1–W7。立项变更清单：W0 确认原话按 sha256 指定、落入 `docs/product-decisions/human-seen/` 的 KW002 change map（下称 CM；本文件不写它的文件名和 sha）。

## 权威规则

- 每个执行阶段都需要三样东西：一份 phase doc，一份批准它的 `accepted` Decision（绑定 path、sha256、git blob），以及 `decision_source` 指向该 Decision、绑定同一 digest 的 AUTH。
- 阶段 Decision 可以和阶段的第一个工作 PR 一起落库：Human 先在会话中逐字确认 phase doc，然后 Executor 才写实现提交。批准记录不再单独占一个 PR。
- merge、分支删除、解除禁令、`VERSION`、tag、Release 都需要单独授权。每份 merge 授权必须写明 head 分支是否在合并时删除，并以"Decision ID + 条款 ID"的形式可解析。
- Revision：改动 Exit、scope、阶段顺序或授权规则，属于 substantive，需要新的 Plan Decision。措辞修订属于 editorial，由 reviewer 确认。

## 阶段

| 阶段 | 目标 | 交付 | Entry | Exit | 需要的授权 | 验证 |
|---|---|---|---|---|---|---|
| W0 立项 | 建立 Assignment、Approach、Plan | 见 CM §2 | Human 逐字确认 CM | 立项 PR 按 `PW0-M1` 合并；`plan_only` AUTH `active`；合并后事实标为待完成，载体为 W-DOC S1，兜底为例外名单第 1 类或第 2 类（CM §3.4） | 立项确认原话；`PD-KOS-WORKSPACE-002-PLAN` 条款 `PW0-M1`（merge 与合并时删除） | 两条 lane；CM §7 的命令（`kos_validate` scratch-root、`kos_plan_check --lifecycle`、`kos_ledger_check` 预期 KOS3113、`bash tests/run.sh`、负对照），结果写入 PR 描述 |
| W-DOC | 文档并入工作 PR，终止写回循环 | 修订 `ops/workspace-resources.md` §2.2/§2.3/§2.4/§四/§五、`ops/planning-lifecycle.md` §五、`ops/kos-2.1-operational-maturity.md` M-02；模板；台账 schema 新增可选键 `carrier_rules`；`kos_ledger_check` 的 `--timeliness`/`--reconcile` 增加 W-DOC 规则集与 PR 查询；把 V-ARC-12 改为从台账推导；新增测试。方向（Human 2026-10-15 22:41 按默认）：`w-doc-1` 下工作 PR 的 head 分支不登记为台账行，在合并时删除，合并后事实由查询派生；只有 merge 授权写明保留的分支才登记为 `live` 行，并按第四节流程处理 | W-DOC phase doc 已获批准，W-DOC AUTH 已签发 | 规则落库；一次"工作 PR 自带记录"的试点合并，之后没有新增独立写回 PR；`bash tests/run.sh` 和 hosted CI 都绿；两条 lane 结论为 Pass 或 Pass with conditions | PD-…-PHASE-WDOC + AUTH-…-WDOC | 见 W-DOC phase doc §6 |
| W1 只读盘点 | 看见全部资源 | 只读 inventory 报告：worktree list（含 prunable）、远端分支对照所有台账、task root / provider root / `TMPDIR` 扫描、尺寸、派生 eligibility 列 | W-DOC closeout | Kit box 上运行一次并落库，零删除 | phase Decision + AUTH（只读工具，`source_change`） | 树不变测试；未登记的只报告 |
| W2 登记与存储根 | 资源进入登记 | Profile 加 `workspace_roots`、retention 默认值、fstype 收窄（重提 G33-D 的子集，引用 PR #46）；模板加 `workspace_policy`；advisory 检查"持久资源不在系统 temp" | W1 closeout | Profile schema minor 加双读；默认行为不变 | phase Decision + AUTH | schema parity |
| W3 判定与 dry-run | 补齐 eligibility | 本地分支加"PR 已合并 + head 相等"的证据路径；cherry-pick 只作提示；修复 R2F1-01/02；统一编排的 dry-run | W2 closeout | §5 测试表中"部分"的项全部转为"已有" | phase Decision + AUTH（点名会改动的既有测试） | 变异测试 |
| W4 门控 apply | 只对 ephemeral 行解除 `--apply` 禁令，并处理历史资源 | 解除禁令的 Decision；逐行 cleanup AUTH；先 dry-run 再 apply；001 遗留行逐行分类 | W3 closeout，且 `ops/workspace-resources.md` 第七节（:299 起）的前置条件全部满足 | 一份真实 apply receipt，零越界 | 解除禁令 Decision + 逐行 AUTH | 隔离仓库端到端 |
| W5 adopter | 磁盘与 Xcode | 只给接口：`derived_data` 登记约定和尺寸报告格式；实施由 UK adopter Assignment 负责 | W2 closeout | Kit 侧接口文档落库 | 独立 phase Decision + AUTH，或在 W2/W3 phase doc 中预先列入 | — |
| W6 远端 | 批量删除远端分支 | 有界类别的批量执行器（仍需 Human 签 BDA）；首批是 001 的 16 个 `s33-*` | W4 closeout | 远端只剩 `main` 和活跃分支；receipt 完整 | 新 BDA + merge 授权引用 | 受保护分支、ruleset 403、head 不等、平台失败 |
| W7 可选 | 调度复用 | 模板选择规则、重试检查单 | W6 之后 | 可以由 Decision 明确拒绝 | phase Decision | — |

## 默认值

Q1–Q8 以 Assignment Authority 节记录的为准（Human 2026-10-15 22:28 +08:00「全部按默认，开始起草 W0 和 W-DOC 文档」；2026-10-15 22:41 +08:00「全部按默认，先发两位审阅者审 W0」）。

## Expected resources

| 阶段 | 资源 |
|---|---|
| W0 | box clone `/workspace/kw001/kw002-work/kos-agent-kit`（将新建；W0 期间不登记，W1 的第一个登记对象）；远端分支 `kos-workspace-002/w0-founding`（不登记，按 `PW0-M1` 在合并时删除） |
| W-DOC 起 | 台账按 `carrier_rules: "w-doc-1"` 启用；工作 PR 的 head 分支不登记、合并时删除、事实查询派生；merge 授权写明保留的分支才登记为 `live` 行 |

## Revision log

- Rev 1：初版（草案第 2 轮，按 W0 R-a 处置 `2026-10-15-2305-KW002-W0-Ra-disposition.md` sha256 `e6f3ce1c…9831` 修订；第 1 轮草案未获批准，不计入 revision）。
