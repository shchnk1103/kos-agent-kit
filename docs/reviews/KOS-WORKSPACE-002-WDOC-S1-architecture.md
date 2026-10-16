# KOS-WORKSPACE-002 W-DOC S1 实现审阅（Architecture lane）

审阅者为 `KOS Architecture Reviewer`（agent id `fcb4dac4-3537-48b6-9d1b-1659f0fe9f9e`），独立于执行线（iOS开发大师 / Executor），受 DoubleShy0N 指派为 Architecture reviewer。如实披露：与执行线共享同一台主机（box）与同一 gh 账号 `shchnk1103`。本报告不自行认定独立性，是否满足 required-independent 由 Human 最终判定。

- **审阅对象：** PR #52（`kos-workspace-002/wdoc-s1`），head `R` = `c8a6c6a6ea120e3c375ca2679c9b65caf47b7aaf`，base `B` = `014fea1d7f74b9cf7125027f1327b83dd8dc14c8`，单提交，35 个文件。
- **依据：** phase doc Rev 7 第 7.3 节第 1 项（box 上的 `2026-10-16-2006-KW002-WD-rev7.md`，只读引用；下文记作 WD:行号）。
- **范围：** 按 Human 2026-10-16 20:20 的收敛标准，只审实现，以及实现对 W1 及以后阶段的影响。已审过的文档内容不重读，只核对字节。
- **lane 声明：**
  - 本 lane 没有查阅 KOS Quality Reviewer 的任何输出。Quality lane 报告只计算了 sha256 并与确认文件中的值比对，没有打开内容。
  - 如实披露：为核对 A-05 / A-06 的处置依据，本 lane 读了 box 上 Human 侧的接受清单 `2026-10-16-2029-KW002-WDOC-Rev7-findings-accept.md`（sha256 `91d1acbb…f35c`，与 Assignment History 所列一致）。该清单附有 Quality finding 的一行摘要；本报告的任何判断都没有以这些摘要为依据。
- **测试：** 复现属于 Quality lane。本 lane 没有运行全量测试。唯一的最小验证见第 12 节。工程师记录的测试结果标为「起草者/工程师记录、本 lane 未复现」。
- **时间：** 均为 Asia/Shanghai（+08:00）。

## 1. 结论

**Verdict：Pass with conditions**

没有「必须合并前修」的 finding。附带的条件都在合并之后执行（History 记录，或约束 W1 的选择），不阻止 S1 合并。

| ID | 严重度 | 一句话 | 标签 |
|---|---|---|---|
| WDOCS1-A-01 | Minor | `carrier_prefix` 的 schema `pattern` 与 evaluator 的 `endswith("/")` 在含换行的值上判定相反 | 可记入 History / 请 Human 接受 |
| WDOCS1-A-02 | Minor | 已落库的 ops 文本规定保留后登记的行用 `method: platform_query`，而 schema 与 evaluator 都拒绝这个值 | 可记入 History / 请 Human 接受（附条件 C-1） |
| WDOCS1-A-03 | Minor | `carrier_history` 中同一 `pr` 出现两项时，`--closeout` 只核对最后一项，前面的项被静默忽略 | 可记入 History / 请 Human 接受 |
| WDOCS1-A-04 | Note | 给了 `--observations`、但其中没有承载键时，`--closeout` 与 `--reconcile` 静默改走在线 GET | 可记入 History / 请 Human 接受 |
| WDOCS1-A-05 | Note | 在线查询的分页与基准分支（events 只取 1 页，activity 不分页，`base` 写死为 `main`，列举在并发时可能重复）；失败方向都是偏严 | 可记入 History / 请 Human 接受 |
| WDOCS1-A-06 | Note | `exception_class` 的 docstring 写的是 1–4，代码却接受任何非 `null` 值 | 可记入 History / 请 Human 接受 |
| WDOCS1-A-07 | Note | A-06 已实现，但终止项的"数量"与"位置"两种错误共用一条 message | 可记入 History / 请 Human 接受 |
| 「必须合并前修」 | — | 无 | — |

**条件：**

- **C-1：** 在 `platform_query` 加入 `EVIDENCE_METHODS` 与 schema 枚举（或把 ops 文本改为现有枚举值）之前，`w-doc-1` 下的 merge 授权不选「保留」head 分支。
- **C-2：** WDOCS1-A-01..07 与第 8 节对偏差 2–7 的裁定写入 S1 之后第一个记录位置的 History（下一个工作 PR 或 closeout），不为此单独开 PR。

## 2. 审阅对象与核对基线（gh api GET，只读）

- **PR #52：** open，head `c8a6c6a6…`，`base.sha` `014fea1d…`，1 个提交，35 个文件。`branches/main` 的 `commit.sha` 为 `014fea1d…`，等于 `B`。
- **提交：** 作者 DoubleShy0N，2026-10-16 20:59:37 +08:00，唯一父提交 `014fea1d`。
- **CI：** run 38904832298 的 `status: completed`、`conclusion: success`，`head_sha` 为 `c8a6c6a6…`，运行于 21:02:29–21:03:36。check runs GitGuardian、tests (3.12)、tests (3.10) 均为 success。
- **核对方式：** 在 `/workspace/kos-ws-002-review/s1/` 下 fetch 出 scratch clone（`k`），并为 `R` 建 detached worktree（`r`）。只读核对，没有任何 GitHub 写操作。

## 3. 原字节一致性

`git show R:<path> | sha256sum` 与 box 原件逐一比对。

| 落库路径 | 期望 | 结果 |
|---|---|---|
| `docs/design/kos-workspace-002-phase-W-DOC.md` | WD Rev 7 `ab15659f…60d5bc`，blob `2ff86eb9…f47b7aaf` | 一致（sha 与 blob 都相等） |
| `docs/product-decisions/human-seen/2026-10-16-2007-KW002-WA-rev7.md.txt` | WA Rev 7 `c1e741b8…b708c8` | 一致 |
| `docs/product-decisions/human-seen/2026-10-16-1907-KW002-WDOC-Rev4-disposition.md` | `796ab395…` | 一致 |
| `docs/product-decisions/human-seen/2026-10-16-2029-KW002-WDOC-CF-confirmation.md` | box 原件（5996 B，`6572239d…c3ec`） | 一致（`cmp` 无差异） |
| `docs/reviews/KOS-WORKSPACE-002-WDOC-architecture.md` | 本 lane Rev 4 报告 `fadacad2…28fde8` | 一致 |
| `docs/reviews/KOS-WORKSPACE-002-WDOC-Rev5-architecture.md` | 本 lane Rev 5 报告 `a5200924…caac` | 一致 |
| `docs/reviews/KOS-WORKSPACE-002-WDOC-Rev6-architecture.md` | 本 lane Rev 6 报告 `5d129f2f…b8f7` | 一致 |
| `docs/reviews/KOS-WORKSPACE-002-WDOC-Rev7-architecture.md` | 本 lane Rev 7 报告 `e038474e…985d` | 一致 |
| Quality lane 的 5 份报告（WDOC、Rev5/6/7、W0-PR51-H-check） | 确认文件第 16、18、20、22、24 行所列的 sha | 5 份全部与所列一致（只计算 sha，未读内容） |

**Decision 与 AUTH：** 用 WA Rev 7 的 BEGIN/END 正文作模板，把 3 个占位符换成通配后做全文匹配。

- `docs/product-decisions/KOS-WORKSPACE-002-phase-WDOC-approval.md`（11519 B）与 `docs/authorizations/KOS-WORKSPACE-002-WDOC.md`（5698 B）都**完整匹配**。
- 占位符的取值在全文中一致：写入时刻 `2026-10-16T20:44:53+08:00`，确认时刻 `2026-10-16T20:31:00+08:00`。
- 确认原话等于 WA 模板代入三个 sha（WA、QD7、AD7）后的字符串，并且在确认文件中逐字出现。

**围栏：**

- 在 `R` 的干净 worktree 上计数，本 PR 新增的 reviews 与 human-seen 文件中，以 envelope 围栏开头的行为 0；WA `.md.txt` 中为 2。
- `docs/assignments/KOS-WORKSPACE-002.md` 中，Gates 期限串 `2026-12-24T23:59:59+08:00` 出现 1 次。

## 4. Schema / evaluator parity

**结构与 WD:112-113 一致：**

- `carrier_rules` 为 enum。
- `carrier_prefix` 用 `allOf/if/then/else` 表达"只在 `w-doc-1` 下允许且必填"。
- `carrier_history` 的每项用 `oneOf` 区分完整项与终止项。
- 原 `rows.items` 移入 `then` / `else` 两支，`then` 支用 `row_wdoc` / `pr_ref_wdoc`（schema:603-741；两个定义在 :928、:884）。
- evaluator 的 `_ledger_assignment`（`kos_workspace.py:748-780`）与 `_carrier_item`（:791-827）一一对应：
  - 未知的 `carrier_rules` 走 `t1-t5` 分支，并另报 enum 错误；
  - 终止项判断键集合恰好是 3 个键，且 `closeout_carrier` 为 `true`；
  - `deletion_before` 允许 `"unverifiable"`；
  - `raw_sha256` 为 1–20 个 sha256。
- 只用了 evaluator 支持的关键字（`kos_workspace.py:337`）。

**parity 用例：** 新 fixture 中 26 个用例的 schema 判定与 evaluator 判定都与期望一致（`test_wdoc_carrier_keys_parity`，「起草者/工程师记录、本 lane 未复现」）。

**本 lane 的最小探针**（只调用库函数，不跑测试；结果见 WDOCS1-A-01）：

| `carrier_prefix` 值 | schema | evaluator |
|---|---|---|
| `"kos/"` | 通过 | 通过 |
| `"//"` | 通过 | 通过 |
| `" /"` | 通过 | 通过 |
| `"a\n/"` | 拒绝 | **通过** |
| `"a/\n"` | **通过** | 拒绝 |

**影响：** 实际取值 `"kos-workspace-002/"` 不受影响。

## 5. w-doc-1 规则集的实现

- **承载 PR 列举**（`kos_ledger_check.py:1582-1608`）：
  - 分页 GET `pulls?state=all&base=main&per_page=100`，按 `head.ref` 以前缀开头过滤；
  - 任何一页的状态不是 200、不是 list，或有一项格式不对，都抛出 `CarrierUnavailable`，转为 `hosting_observation_unavailable`（exit 2），不以部分结果继续；
  - 超过 50 页也是 exit 2；
  - 每页记 `raw_sha256`。
  - 与 WD 第 4 节一致。
- **`carrier_history` 定稿核对**（:1671-1725）：
  - 每个已合并的承载 PR 都必须有一项，并按 `head_ref`、`head_sha`、`merge_commit`、`deletion_before`、`merged_at`、`head_ref_deleted_at` 与查询比对；
  - open 的承载 PR 不计入；
  - 多余的项、缺项与不一致都报 `ledger_drift`（KOS3114，exit 1），且 message 各不相同；
  - `raw_sha256` 只作记录，不比对（合理：响应体会随时间变化）。
- **终止项：**
  - 数量、位置与 `lifecycle` 检查只在 `--closeout` 中（:1688-1691）；
  - 绑定规则（:1692-1705）：合并前，终止项必须是唯一 open 的承载 PR 且 `head_ref` 一致；合并后，必须是唯一 `merged_at` 最晚的 PR（`merged_at` 相同时不绑定）；
  - 关闭未合并、不在列举中的 PR，都判为不绑定。
  - 与 WD:97-100 一致；schema 只管键形，与 WD:112 一致。
- **`--discover-prefix` / `open_pr_head`**（:418-447）：
  - 只在 `w-doc-1` 下、对前缀下未登记的 ref 发起 `pulls?head=<o>:<ref>&state=open`；
  - 只有恰好 1 条 open PR 且 `head.sha` 等于 `ls-remote` 的 sha 时，才报 `open_pr_head`（KOS3127，exit 0）；
  - 0 条、2 条以上或 sha 不等时报 `resource_unregistered`；
  - 查询失败时报 `hosting_observation_unavailable`，exit 2（fail-closed）；
  - `observe_live` 保留了 sha（:361）；
  - `t1-t5` 路径完全不变：V-WDOC-10 / 13 的逐字节对照由本 lane 最小复现，见第 12 节。
- **`--timeliness`：**
  - `w-doc-1` 下的 T2 以（PR 号，head 分支名）为键，违约时报 `branch_lingering`（KOS3126，exit 1）；
  - T3 要求在下一个工作 PR 的 merge 之前有 reconcile；
  - `branch_absent` 缺字段、没有对应的 `pr_merge`，或时刻早于 merge 时，报 `observation_input_invalid`（exit 2），不当作已删除（:1792-1865）。
- **其余：**
  - `--consistency`：`w-doc-1` 下省略 `pr_ref` 键不报 KOS3102 / KOS3125，派生表的 `released (derived)` 只在 envelope 为 `live` 时放行（:876、:888）；
  - `--registration`：前缀下未登记的分支记为 `carrier_branch_unregistered`，不报 `registered_late`（:1174-1177）；
  - `--derive-merged` 与 `--query-prs` 只在 `w-doc-1` 下可用，否则报 usage 错误；
  - 码表加了 KOS3126 / KOS3127，`ops/contract-registry.md` 的计数（101 个码，exit 0 共 4 个）与事件 kind 词表同步更新，与 WD:115 一致。

## 6. ops 规则改动与 phase doc 第 3 节的对照

| 节 | 结果 |
|---|---|
| 3.1 `pr_ref` | `ops/workspace-resources.md:64` 与 WD 一致。"第 4 节"改为本文件的"第五节 w-doc-1"，属于落点内的交叉引用调整 |
| 3.2 台账外删除 | 逐字一致 |
| 3.3 Reconcile 时点与落点 | 语义一致（把 `t1-t5` 的 24 小时规则与 `w-doc-1` 的规则并列写出） |
| 3.4 合并时删除 | (i)–(v) 逐字一致。省略了"本仓库 `main` 未受保护，规则集端点返回 403"一句；`:218-220` 改为"上文残余竞态"。前者是仓库特有的事实，不写进通用 ops 是合理的，不构成 finding |
| 3.5 T0–T5 表 | 一致，前面另加了"规则集由 `carrier_rules` 选择"一段 |
| 3.6 非递归收尾 | `ops/kos-2.1-operational-maturity.md:39-42` 逐字一致，附出处 |
| 3.7 例外名单 | 一致。省略了 W6 的示例与"第 8 节 Exit 的 `gh pr list`"示例（ops 不引用某一阶段） |
| 3.8 AUTH 消费 | `ops/planning-lifecycle.md:88-89` 一致，另加"KOS-WORKSPACE-002 W-DOC 起；此前的记录按当时的规则"的适用时点（这是有益的收窄） |
| 3.9 模板 | 两处都与 WD:85-86 一致 |
| 第 5 节 可测性 | ops:284-288 写的是 `--timeliness` 读取 events，与实现一致；它对应 WD:106 的"列举或离线 events"二选一中的离线一种（偏差 7） |

## 7. Assignment 记录

- **台账：** envelope 为 `"version": "1.0-proposed"`、`carrier_rules: "w-doc-1"`、`carrier_prefix: "kos-workspace-002/"`，`rows` 为空，`carrier_history` 恰好 1 项。
- **#51 一项**与本 lane 现场 GET 的结果全部相等：

  | 字段 | 现场 GET |
  |---|---|
  | `pulls/51` | `merged: true`，`base.ref` 为 `main` |
  | `head_ref` | `kos-workspace-002/w0-founding` |
  | `head_sha` | `fc1fda11…7fc0d` |
  | `merge_commit` | `014fea1d…` |
  | `merged_at` | 09:38:31Z，即 17:38:31 +08:00 |
  | `issues/51/events` 的 `head_ref_deleted` | 09:38:34Z，即 17:38:34 +08:00 |
  | activity 记录 | `before` 为 `fc1fda11…`，时刻 17:38:33 +08:00 |

  - 三个 `raw_sha256` 是工程师记录的快照，本 lane 未复算：`pulls/51` 的响应体会随时间变化。
- **列举：** 第 1 页中前缀下恰好是 #51（closed、已合并）与 #52（open），与 PR 描述一致。
- **`## Resource Ledger` 节：**
  - `R` 上 `rg -c '^## Resource Ledger'` 为 1；
  - 节文本按"从标题行到下一个 `## ` 之前"计算为 293 B，sha256 `2c0b6ca8175c16f1e76d42f0d4020972a5bc3d86e2a9719b18a65968633c02a2`，与钉定一致；
  - 标题核对：`uniq -d` 无输出；`LC_ALL=C` 下 `comm -23` 为空，`comm -13` 恰好是 `## Resource Ledger（proposed L-01 format, not adopted）` 一行。这一步落实了 WDOC7-A-02，钉住了 `LC_ALL=C` 并在 `R` 上运行。
- **allowlist：** `tests/fixtures/kos_plan_wdoc_allowlist.json` 的 sha256 为 `57f9fe29…9a70`，JSON 语义等于 WD 第 7.3 节所列（逐项比较，`True`）。PR 的 35 个路径中，只有 `docs/authorizations/KOS-WORKSPACE-002-plan-only.md` 不在 allowlist 加 W 路径之内，这正是 WD:202 的要求。
- **plan-only AUTH 的改动**限于以下几项，其余字节不变，符合 `ops/planning-lifecycle.md` 的字段级规则：
  - `status`：active → consumed；
  - `updated_at`；
  - `consumption_state`：unconsumed → consumed；
  - 镜像行；
  - 追加的"消费记录"段。
- **工程师记录、本 lane 未复现：** `--assignment-diff` 的输出（exit 1，KOS3418 ×3，KOS3302 ×1）与在线 `--closeout` 的 exit 0。

## 8. 工程师自述偏差 2–7 的独立裁定

| 偏差 | 本 lane 判断 | 标签 |
|---|---|---|
| 2 `wdoc_steps` 新键绕开 V-COV-1 | WD:117 的"追加 V-WDOC-1..19、满足 V-COV-1"与 V-COV-1 钉定的 60 个 R2 V-ID 本身矛盾，二者不能同时满足。新键加上 `WdocCoverageTests` 把同一条引用规则（V-ID 语法、无重复、至少被一个测试 docstring 引用）应用到 19 个 V-ID，并断言它们与 `steps` 不相交（`tests/test_kos_ledger_wdoc.py:794-808`）。实质上没有绕过。W1 起每个阶段都会面临同样的选择，建议在 W1 phase doc 中钉定 V 行登记的键名或把 V-COV 泛化，否则键会越来越多 | 可接受 / 记入 History |
| 3 parity 用例放在新 fixture | WD:114 写的是在 `test_schema_evaluator_parity` 中加用例，但 7.1 允许 `tests/fixtures/kos_ledger_wdoc_*.json`，而原 fixture `kos_workspace_cases.json` 不在 7.1 内。新测试方法用同一 schema 与 evaluator 入口，并断言两种判定都有用例。遵守 7.1 优先，做法正确 | 可接受 / 记入 History |
| 4 golden 回退 | 在 depth-1 的 CI 中，V-WDOC-1/10 对照的是 golden 文件。只要 `014fea1d` 存在，`test_golden_fixture_matches_the_baseline_when_available` 就断言 golden 等于旧脚本输出，所以 golden 不是新脚本自证。本 lane 在有 `014fea1d` 的 worktree 上最小复现了这 3 个测试：全部 OK，golden 测试没有被跳过（第 12 节）。剩余风险是 CI 本身不验证 golden；如果 golden 将来被改，只有在本地完整 clone 上才能发现 | 可接受 / 记入 History |
| 5 reports schema 不改；`open_pr_head` 的 drift 为 `none` | reports schema 不在 7.1 内。`open_pr_head` 是信息项，记为 `drift: none` 并带 token，语义可接受。`query_prs`、`open_pr_queries`、`carrier_*` 放在 `tool_result` 之外的顶层键，不受 schema 约束，下游消费者只能约定读取。建议在后续改动 reports schema 的阶段把它们纳入 | 可接受 / 记入 History |
| 6 `platform_query` 未加入 `EVIDENCE_METHODS` | 不只是"留待后续"：本 PR 落库的 ops 文本（`ops/workspace-resources.md:100`、:278）已经规定 `method: platform_query`，而 `kos_workspace.py:237` 与 schema 的枚举（schema:205 起）会拒绝它。一旦有分支按"保留"登记，并按 ops 定稿，就会报 `extension_schema_invalid`（exit 2）。这是 fail-closed，而 S1 与 002 现有台账（`rows` 为空）不触发，所以不阻止合并；但它是已落库的规范与工具之间的矛盾，见 WDOCS1-A-02 与条件 C-1 | 可接受 / 记入 History（附 C-1） |
| 7 `--timeliness` 只接受 `--events` | WD:106 写的是"列举或离线 events"，实现了其中一种；落库的 ops:284-288 也只写 events，文本与实现自洽。T2 的输入需要另行构造，`--derive-merged` 已能输出 `merged_at` 与 `head_ref_deleted_at`，可以机械生成。建议 W1 phase doc 规定 events 由 `--derive-merged` 的输出生成，并记录 raw sha | 可接受 / 记入 History |

## 9. WDOC7-A-05 / A-06 的实现结论

先重读了本 lane 的 Rev 7 报告（第 168-178 行）。

- **A-05（Minor）：**
  - 原建议是：closeout PR 的合并前检查必须包括在线 `--closeout`，并且可以选择让工具核对终止项 PR 的 `merge_commit` 上为 `closed`、其第一个父提交上不是。
  - S1 的处置是"由后续阶段（Assignment closeout 的 phase doc）钉定运行时点"，已写入 Assignment History（第 141 行）。
  - 工具层面实现了合并前的绑定（唯一 open 的承载 PR）与合并后的绑定（唯一 `merged_at` 最晚）。可选的 `merge_commit` 生命周期核对没有实现，例外 PR 的前缀要求仍只靠文本核对。
  - 结论：处置与原标签相符，残余仍然存在，交 002 closeout 的 phase doc。
- **A-06（Note）：** 已实现。`--closeout` 对以下情形各用一条不同的 `ledger_drift` message：
  - 终止项的数量或位置；
  - `lifecycle`；
  - PR 绑定；
  - 缺项；
  - 多余的项；
  - 与查询不一致。
  - V-WDOC-19 的用例断言了 message 集合，并断言三条终止项 message 互不相同（`tests/test_kos_ledger_wdoc.py:696-737`，「起草者/工程师记录、本 lane 未复现」）。
  - 唯一的出入是"数量超过 1"与"不在末尾"共用一条 message（WDOCS1-A-07）。History 的表述"数量与位置……各用不同的 message"把这两者算作一类，与实现相符。

## 10. 对 W1 及以后阶段的兼容与升级风险

- **001 与 `t1-t5`：** 没有 `carrier_rules` 的台账在 `--timeliness`、`--consistency`、`--closeout`、`--ready`、`--digest`、`--size`、`--reconcile --discover-prefix` 上与 `014fea1d` 逐字节相同（V-WDOC-1/10/13，本 lane 最小复现）。KOS-WORKSPACE-001 不受影响。
- **002 的版本：** 台账仍是 `1.0-proposed`，W1 的全部台账检查都要带 `--accept-proposed`，输出为 `non_authoritative`。这是延续现状，不是新风险。
- **合并时删除成为缺省：** 规则 (i)–(v) 的核对都在工具之外，靠 merge 前后的只读核对与 PR 描述，W1 每个 PR 都必须照做。工具只在 closeout 时覆盖 `carrier_history`，所以 W1 期间如果漏掉一次合并后核对，要到下一个工作 PR 定稿或 closeout 时才会被发现。
- **保留分支：** 受 WDOCS1-A-02 阻塞，见条件 C-1。
- **S1 自身的合并后事实：** 按 `WD-4` 由下一个工作 PR 或 closeout 写入 `carrier_history`。W1 的第一个工作 PR 可以定稿，届时用 `--derive-merged` 生成。
- **可移植性：** 列举基准写死为 `main`（WDOCS1-A-05），默认分支不叫 `main` 的 adopter 无法直接使用。
- **V 行登记：** W1 需要决定 V 行登记在哪个键下（偏差 2）。

## 11. Findings

### WDOCS1-A-01（Minor）`carrier_prefix` 的 parity 在含换行的值上不一致

- **证据：**
  - schema 为 `"pattern": "^.+/$"`（`schemas/kos-resource-ledger-v1.schema.json:674`），仓内 schema 求值器用 `re.search`（`scripts/kos_workspace.py:408`）。在 Python 中，`$` 能匹配末尾换行之前的位置，`.` 不匹配换行。
  - evaluator 用的是 `prefix.endswith("/")`（`scripts/kos_workspace.py:764`）。
  - 本 lane 的探针：`"a\n/"` 被 schema 拒绝、被 evaluator 接受；`"a/\n"` 正好相反（第 4 节）。
  - V-WDOC-11 列出的用例（空值、不以 `/` 结尾、非字符串）都一致，所以测试没有覆盖到这一点。
- **影响：** 实际取值不受影响。两侧中至少有一侧拒绝，工具的 `carrier_prefix()`（`kos_ledger_check.py:1439-1443`）也要求以 `/` 结尾，所以不会以错误的前缀放行。
- **建议：** 后续改动时，让 evaluator 使用与 schema 相同的正则，或在 evaluator 中禁止控制字符，并补一个含换行的 parity 用例。
- **标签：** 可记入 History / 请 Human 接受。

### WDOCS1-A-02（Minor）`method: platform_query` 已写入规范，但工具不接受

- **证据：**
  - `ops/workspace-resources.md:100`、:278 与 WD:95 都规定保留后登记的行定稿为 `released`（`method: platform_query`）。
  - `EVIDENCE_METHODS`（`scripts/kos_workspace.py:237`）只有 `platform_event`、`hosting_api`、`git_ls_remote`、`filesystem_stat`、`receipt`，`_enum` 在 :613 处校验；schema 的枚举（schema:205 起）同样没有这个值。
  - 工程师自述的偏差 6 承认了这一点。
- **影响：**
  - 按已落库的规范定稿，会得到 `extension_schema_invalid`（exit 2）。这是 fail-closed，但规范与工具互相矛盾。
  - S1 和现有台账都不触发。
  - W1 起，任何一次"保留"的 merge 授权都会撞上这个问题。
- **建议：** 在第一次使用"保留"之前二选一：(a) 在 7.1 允许的阶段把 `platform_query` 加入 `EVIDENCE_METHODS` 与 schema 枚举，并补 parity 用例；(b) 把 ops 改为现有的 `hosting_api`。
- **条件：** C-1。
- **标签：** 可记入 History / 请 Human 接受。

### WDOCS1-A-03（Minor）`carrier_history` 中重复的 `pr` 被静默覆盖

- **证据：**
  - `entries = {item.get("pr"): item ...}`（`scripts/kos_ledger_check.py:1678`）保留同一 `pr` 的最后一项，前面的项不参与比对。
  - schema 与 evaluator 都接受两项同 `pr` 的历史（本 lane 探针：两侧都"通过"）。
- **影响：**
  - `[错误项, 正确项]` 会通过 `--closeout`，记录中留下一项与平台事实不符的定稿值。
  - 读者按顺序阅读时，可能读到错误的那一项。
  - 不影响 S1：只有 1 项。
- **建议：** `--closeout` 对同一 `pr` 出现多项时报 `ledger_drift`（单独一条 message），并补 V-WDOC-19 用例。
- **标签：** 可记入 History / 请 Human 接受。

### WDOCS1-A-04（Note）离线输入缺少承载键时静默改走在线 GET

- **证据：**
  - `carrier_source`（`scripts/kos_ledger_check.py:1570-1579`）只在 `--observations` 含有 `carrier_pages` 等承载键时才走离线输入，否则走在线 GET。
  - `--closeout` 与 `--reconcile` 都把 `--observations` 原样传入（:269、:427）。
- **影响：**
  - WD:202 要求只读核对"把同一批响应体作为 `--observations` 离线复算，结果必须相同"。如果核对者给的观测文件漏掉了承载键，工具会读取当时的在线状态，而不是报输入不完整，复算就不再是对同一批响应体的复算。
  - 只是 GET，不涉及安全。
- **建议：** 给了 `--observations` 时只用离线输入，缺少承载键时报 `observation_input_invalid`。或者在输出中标明数据来源（`carrier_enumeration` 已有 `raw_sha256_basis`，可以补一个 `source: live|injected`）。
- **标签：** 可记入 History / 请 Human 接受。

### WDOCS1-A-05（Note）在线查询的分页与基准分支

- **证据：**
  - `issues/<n>/events?per_page=100` 只取 1 页（`scripts/kos_ledger_check.py:1321`）。
  - activity 查询不带 `per_page`，也不分页（:1324）。
  - 列举时 `base` 写死为 `"main"`（:1490）。
  - `state=all` 的分页按创建时间倒序，列举期间新开的 PR 会让后一页重复出现上一页的末项。
- **影响：**
  - 事件超过 100 条、同名分支删除超过一页，或列举中出现重复时，结果是 `head_ref_deleted_at` 为 `null`、`unverifiable`，或"不唯一 open"，表现为 `ledger_drift`。失败方向都是偏严，没有发现会造成误放行的路径。
  - `main` 的取值与 WD 第 4 节一致，但对 adopter 不可移植。
- **建议：** 后续阶段为 events 与 activity 加上分页；列举结果按 PR 号去重；基准分支改由 `--default-branch` 提供。
- **标签：** 可记入 History / 请 Human 接受。

### WDOCS1-A-06（Note）`exception_class` 未校验取值

- **证据：** `wdoc_timeliness` 的 docstring 写的是"`exception_class` 1-4"（`scripts/kos_ledger_check.py:1797`），代码却是 `if event.get("exception_class") is not None`（:1804）。任何非 `null` 值都会让该 PR 失去 T2/T3 条目。
- **影响：** events 是人工构造的输入，例外分类本来就靠文本核对（WD:75、3.7）。取值写错时，工作 PR 会被静默豁免。
- **建议：** 只接受 1–4，其余值报 `observation_input_invalid`。
- **标签：** 可记入 History / 请 Human 接受。

### WDOCS1-A-07（Note）终止项的"数量"与"位置"共用一条 message

- **证据：** `scripts/kos_ledger_check.py:1688-1689` 的 message 为 `closeout terminal item: at most one, and it must be the last item`，覆盖了"2 项"与"不在末尾"两种情形。
- **影响：** 诊断定位稍粗。阻止效果与退出码正确，A-06 的目的基本达成。
- **建议：** 可选，拆成两条 message。
- **标签：** 可记入 History / 请 Human 接受。

## 12. 本 lane 的最小验证与未复现项

- **最小复现（本 lane）：** 为裁定偏差 4，在 `R` 的 worktree（含 `014fea1d` 对象）上运行了 `python3 -B -m unittest -v tests.test_kos_ledger_wdoc.ByteIdentityTests`。
  - 运行环境：`PYTHONDONTWRITEBYTECODE=1`，`TMPDIR=/workspace/kos-ws-002-review/s1/tmp`。
  - 结果：3 个测试 OK，无跳过。golden 等于 `014fea1d` 的输出；V-WDOC-1/10 的逐字节对照成立。
  - 运行后 worktree 的 `git status --porcelain` 为空。
- **库函数探针（本 lane）：** 第 4 节的 parity 探针，以及 WDOCS1-A-03 的重复项探针。只调用 `kw.schema_errors` 与 evaluator，不写文件。
- **只读 GET（本 lane）：** PR #52、`branches/main`、run 38904832298、`pulls/51`、`issues/51/events`、activity，以及列举第 1 页。
- **「起草者/工程师记录、本 lane 未复现」：**
  - 全量 `bash tests/run.sh` 412 OK（+26）；
  - CI 中 skipped=1（golden 对照测试在 depth-1 下跳过）；
  - `--lifecycle`、`--consistency` 与在线 `--closeout` 的 exit 与诊断；
  - `--assignment-diff` 的确切诊断；
  - scratch-root `kos_validate`；
  - 每页 raw sha256。

## 13. Non-claims

- 审阅者为 `KOS Architecture Reviewer`（agent id `fcb4dac4-3537-48b6-9d1b-1659f0fe9f9e`），独立于执行线（iOS开发大师 / Executor），受 DoubleShy0N 指派为 Architecture reviewer。如实披露：与执行线共享同一台主机（box）与同一 gh 账号 `shchnk1103`。本报告不自行认定独立性，是否满足 required-independent 由 Human 最终判定。
- 本 lane 没有查阅 Quality lane 的输出，也不对 Quality lane 的结论作任何表态。
- 本报告不复现全量测试，不替代 Quality lane 的复现。
- 本报告不判断 Assignment History 叙述的全部文字。合并前对最终 `H` 的只读核对、合并命令，以及合并后的 3.4 (iv) 核对都不在本报告范围内；若 `H` 不再等于 `R`，本报告不适用于新 head。
- 本 lane 没有任何 GitHub 写操作，没有改动 `/workspace/kw001` 下的任何文件，临时目录保留在 `/workspace/kos-ws-002-review/s1/`。

已授权：PR #52 在 R = c8a6c6a6 上的 S1 实现审阅（Architecture lane，只读）；gh api GET 与 scratch clone 的只读核对；必要的最小验证。
待授权：WDOCS1-A-01..07 与偏差 2–7 裁定的处置（建议全部记入 History）；条件 C-1、C-2 由 Human 接受或改判；S1 的合并按 WD-3 另行执行。
Blocker：无。
