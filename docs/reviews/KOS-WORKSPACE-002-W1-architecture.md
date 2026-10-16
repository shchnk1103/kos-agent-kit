# KOS-WORKSPACE-002 W1 Rev 1 正式审阅（Architecture lane）

审阅者为 `KOS Architecture Reviewer`（agent id `fcb4dac4-3537-48b6-9d1b-1659f0fe9f9e`），独立于执行线（iOS开发大师 / Executor），受 DoubleShy0N 指派为 Architecture reviewer。如实披露：与执行线共享同一台主机（box）与同一 gh 账号 `shchnk1103`。本报告不自行认定独立性，是否满足 required-independent 由 Human 最终判定。

- **审阅对象：**
  - W1 phase doc Rev 1：`/workspace/kw001/human-seen/2026-10-16-2157-KW002-W1-rev1.md`，下文记作 W1:行号；
  - W1 WA Rev 1：`/workspace/kw001/human-seen/2026-10-16-2157-KW002-W1-WA-rev1.md`，下文记作 WA:行号。
- **基线：** `main` = `74e5035fcc8bacc54079d391b81323b869bcf70a`，即 W-DOC S1 的 squash 提交。只读 worktree 位于 `/workspace/kos-ws-002-review/w1r1/m`，下文记作 main:路径:行号。
- **范围：**
  - 这是 W1 唯一的正式审阅，两份新文档都全文阅读。
  - W-DOC 已定的规则（WD Rev 7、S1 实现）只核对引用是否正确，不重审。
- **lane 声明：**
  - 本 lane 没有查阅 KOS Quality Reviewer 的任何产出，也没有参考 Quality lane。
  - 文中出现的 Quality finding ID（例如 WDOCS1-Q-04、WDOCS1H-Q-01）只照起草方的原文转述，本 lane 未核实其内容。
  - 起草方的自评与参考 dry-run 不作为本报告的结论，引用时标为「起草者记录、本 lane 未复现」。
- **时间：** Asia/Shanghai（+08:00）。

## 1. 结论

**Verdict：Pass with conditions**

三条 Major 必须在 Human 确认前修订（出 Rev 2，之后做差异核对）。其余都是 Minor 或 Note，可以记入 History。工具定位（只读、eligibility 由 `kos_cleanup` 给出、W1 零删除）在架构上成立，没有引入平行的权威。

| ID | 严重度 | 一句话 | 标注 |
|---|---|---|---|
| W1R1-A-01 | Major | W1-3 以"同 WD-3 第 1–8 项"引用，只替换了 `<branch>`，但 WD-3 第 4、8 项和"命令变量"段里写的是字面分支名，第 6 项指向 W-DOC 7.3；W1-3 对第 5 项的替换还丢了几项机械核对 | 必须确认前修 |
| W1R1-A-02 | Major | `w-doc-1` 下的 T3 要求本 PR 合并前有一次 reconcile，W1 全文没有安排 | 必须确认前修 |
| W1R1-A-03 | Major | 盘点命令不带 `--accept-proposed`，而 002 与 001 的台账都是 `1.0-proposed`：按共享加载器的规则，要么 exit 2，要么只能绕开契约读取 | 必须确认前修 |
| W1R1-A-04 | Minor | 盘点的分类词汇与现有 token / drift 值并列存在，与 reconcile、W2、W3 的边界没有写明 | 可记入 History / 请 Human 接受 |
| W1R1-A-05 | Minor | 把 eligibility 交给 `kos_cleanup` dry-run 时，按 Assignment 区分的参数没有写明；子进程的 git 规则与盘点自身的只读规则不同 | 可记入 History / 请 Human 接受 |
| W1R1-A-06 | Minor | RES-1 是 `keep` 加 `assignment_close`：closeout 时的终态路径未定，KOS3101 会出现在之后的每个 PR 中；行字段也没有写全 | 可记入 History / 请 Human 接受 |
| W1R1-A-07 | Minor | 6.2 第 4 步先运行盘点、后登记 RES-1，证据中 box clone 会显示为未登记；工具在审阅后被修改时，盘点是否重跑也没有规定 | 可记入 History / 请 Human 接受 |
| W1R1-A-08 | Minor | 在共享 box 上，`report_only` 条目的递归尺寸统计与临时目录逐名列出，会把他人文件名写进仓库；扫描范围之外仍有 KOS 相关目录 | 可记入 History / 请 Human 接受（见 Q5） |
| W1R1-A-09 | Minor | "`kos_workspace_vrows.json` 追加，满足 V-COV-1"重复了 S1 偏差 2 中的那个矛盾，没有钉定 V 行登记用的键 | 可记入 History / 请 Human 接受 |
| W1R1-A-10 | Note | V-W1 没有覆盖 `default` 分类，也没有测试 `report_only` 的不触碰规则 | 可记入 History / 请 Human 接受 |
| W1R1-A-11 | Note | allowlist 含有未选中的条件路径，比 AUTH `scope` 宽；围栏计数说"钉定行数"，但没有给出数字 | 可记入 History / 请 Human 接受 |
| W1R1-A-12 | Note | Q3 只修测试；`kos_cleanup` 自身的 git 调用同样没有 `gc.auto=0` | 可记入 History / 请 Human 接受 |
| W1R1-A-13 | Note | 记录形态：Decision 没有 `## Acceptance` 节；AUTH 的 `host_or_environment_action` 排除项与"box 上运行一次盘点"的关系没有写明 | 可记入 History / 请 Human 接受 |

**条件：** A-01..A-03 在 Rev 2 中修订，并经两条 lane 的差异核对。A-04..A-13 按 Human 的选择，或在 Rev 2 中一并修订，或记入 W1 S1 的 History。

## 2. sha 复算与基线

| 对象 | 期望 | 复算 |
|---|---|---|
| phase doc | 18595 B，`54b20109…94b4`，blob `86c62b2b…` | 18595 B，`54b201096575e7947b4e8d9db756b14205a78df263959749e4685e055e9394b4`，blob `86c62b2befcaeac33a48752840a77ed0c7d38cfe`，一致 |
| WA | 9480 B，`908cda3a…9c2e` | 9480 B，`908cda3a8da33a074939e8fea66368444088fa81fcdce78f19656ede296b9c2e`，一致 |
| WA 中 phase doc 与 plan 的绑定（WA:8-9、:31、:78-79） | — | phase doc 的 sha 与 blob 都与复算一致；plan 的 `1958fbae…0ff0` 等于 main:docs/design/kos-workspace-002-plan.md |
| `main` | `74e5035f` | GET `branches/main` 为 `74e5035fcc8b…`；fetch 后的 `gh/main` 相同 |

## 3. 第 2 节（W-DOC closeout）的事实与承接

**事实。** W1:16-24 的表格与本 lane 的只读 GET 全部一致：

- **PR #52：** `merged: true`，2 个提交（`c8a6c6a6` → `ede98212`），37 个文件，`base.sha` 为 `014fea1d`。
- **合并时刻：** `merged_at` 13:42:20Z，即 21:42:20 +08:00。
- **squash 提交：** `74e5035f` 的 tree `2a39a7a6…` 等于 `ede98212` 的 tree。
- **CI：**
  - run 38908592500 的 attempt 1 中，`tests (3.10)` job 116998376008 为 failure（21:33:11）；
  - attempt 2 中 job 117000563450 为 success，job 117000565881 为 success；
  - `H` 的 check runs 中 GitGuardian 为 success；
  - push run 38909918409 为 success（jobs 117002854860、117002856606）。
- **分支删除：**
  - `branches/kos-workspace-002%2Fwdoc-s1` 返回 404；
  - activity 46721827176 的 `before` 为 `ede98212…`，时刻 21:42:21；
  - `head_ref_deleted` 在 21:42:22。
- **对照 S1 审阅：**
  - `c8a6c6a6..74e5035f` 只多出两份 S1 实现审阅报告；
  - main 上 Architecture 报告的 sha256 为 `51cf16d1…e1e0`，等于 W1:32 所列，也等于本 lane 交付的版本。
- **未核实：**
  - 三个 raw sha256，以及 W1:40 的"实测"，是「起草者记录、本 lane 未复现」；
  - W1:35 的 final-`H` 核对报告属于 Quality 产出，本 lane 未打开。

**引用核对：**

- `scripts/kos_ledger_check.py:1678` 在 main 上确实是 `entries = {item.get("pr"): …}`；
- `ops/planning-lifecycle.md` §五（:81）就是"AUTH 生命周期迁移"；
- WD-4、WD §8 中区间核对与期限的引用正确（main:docs/design/kos-workspace-002-phase-W-DOC.md:322-332）。

**承接：**

| 来源 | W1 中的处理 | 本 lane 判断 |
|---|---|---|
| WDOCS1-A-03（重复 `pr`） | W1:40 实测不阻塞；Q2 留给 W3 | 同意。第二项的 `pr` 不同，不触发。建议在 6.4 加一项零代码的机械核对：`carrier_history` 各项 `pr` 唯一 |
| C-1（`platform_query` / 保留分支） | W1:33 写入 History；Q4 继续有效；W1 不选保留 | 已承接。RES-1 是 `clone`，不是 branch，C-1 不触发。W1:33 的措辞省略了 C-1 原文的另一种解法"或把 ops 文本改为现有枚举值"，建议补全 |
| WDOC7-A-05（终止项须在合并前跑 `--closeout`） | W1 未提及 | 不适用于 W1：本 PR 不是 Assignment closeout，没有终止项。该残余已在 S1 History 中交给"Assignment closeout 的 phase doc"，W1 不需要重复，但 W1 closeout 也不应把它丢掉 |
| WDOCS1-A-04（离线输入静默改走在线） | 6.4 的 `--closeout` 写明在线 | 已承接。如果 Quality 的 `H` 核对改用离线复算，观测文件必须带上承载键 |

## 4. `kos_inventory.py` 的架构定位（重点 1）

**定位成立的部分：**

- 工具只读，exit 只有 0、2、64，不新增 token（W1:46）。
- eligibility 不自行判断，路径类行交给 `kos_cleanup.py` 的 dry-run，分支标为 `not_assessed` 留给 W3（W1:53-56）。这样做没有建立第二套删除判定，权威仍在 `kos_cleanup`（删除）与 `kos_ledger_check`（台账）。
- `--apply` 永不出现，并由 V-W1-7 拦截子进程来验证。
- 共享 box 上的 `attribution: task / report_only` 区分（W1:64-67）是必要的。

**报告五节：**

| 节 | 内容 | 本 lane 判断 |
|---|---|---|
| `worktrees` | — | 只读 |
| `local_branches` | 用到 WD §4 的列举 | 应复用 `kos_ledger_check` 的实现 |
| `remote_branches` | 五类 | 应映射到现有词汇（A-04） |
| `roots` | 深度 1，尺寸只用 `lstat` | 见 A-08 |
| `eligibility` | 派生，`non-authoritative` | 定位正确，但参数没有写明（A-05） |

**仍有缺口：**

- 整份报告的权威性没有写明：它不是 reconcile 报告，也不作为任何门的输入（A-04）。
- 读取 `1.0-proposed` 台账的契约没有写入命令（A-03）。

**对 W2 / W3 的影响：**

- **W2：** 加入 Profile `workspace_roots` 后，盘点的 `--task-root`、`--provider-root`、`--tmp-root`、`--scan-root` 应改为读取 Profile，并在过渡期双读，否则会有两处根目录定义。
- **W3：** plan 中的"统一编排的 dry-run"（main:docs/design/kos-workspace-002-plan.md:20）与盘点的 eligibility 编排是同一件事。W1 应写明，W3 吸收或替换这一列，避免出现两个编排器。

## 5. RES-1 与 KOS3101（重点 2）

- **登记形态**（W1:71）：`kind: clone`，`retention: keep`，`release_trigger: assignment_close`，`state: live`。
- **KOS3101：** 6.4 预期 `--closeout` exit 1，并恰好有 1 条 KOS3101（W1:135）。这在机制上是对的：`row_not_terminal` 即 KOS3101（main:scripts/kos_workspace.py:51），`live` 不满足 closeout 门。期望钉到了路径与条数，没有放宽成"exit 1 即可"，可以接受。
- **问题在于后续：**
  - `keep` 行在 closeout 门中永远不算 `retained` 终态（main:scripts/kos_ledger_check.py:215-218：「keep rows outlive the Assignment and must be transferred first」）；
  - Assignment Exit 要求台账在 closeout 时全部为终态（main:docs/assignments/KOS-WORKSPACE-002.md:114）；
  - `kos_cleanup` 对 `keep` 行一律报 `keep_row`，不处理（main:scripts/kos_cleanup.py:673-675）；
  - 因此 RES-1 只能经 `transferred` 或带 `release_evidence` 的 `released` 收尾，W1 没有写走哪条路；
  - `keep` 与 `release_trigger: assignment_close` 在语义上互相拉扯；
  - KOS3101 会出现在 W2 及以后每个 PR 的合并前检查中，需要一条常设钉定。
- **字段：** W1:71 没有给出 `owner_lane` 与 `owner`，也没有给出 `retention.reason`。后者是 `keep` 的必填键（main:scripts/kos_workspace.py:592-598）。`review_by` 写作日期 `2026-12-31`，而 evaluator 用 `_dt` 校验 date-time。见 A-06。
- **先例：** 001 的同类 clone 行用的是 `ephemeral`（main:docs/assignments/KOS-WORKSPACE-001.md:57-67）。选 `keep` 能防止 W4 解禁后误删正在使用的 clone，这一理由成立，但要把终态路径写出来。

## 6. W-DOC closeout 作为第一个提交（重点 3）

- **结构**符合 WD §8 与 WD-4：
  - closeout 先于任何 W1 提交；
  - W1 Decision 随同一 PR 落库，Entry 在 PR 内先行满足；
  - `carrier_history` 第二项用 8 个键；
  - WDOC AUTH 按 §五 的字段级规则标为 `consumed`（S1 合并之后才发生的消费，写入下一个工作 PR，符合 `ops/planning-lifecycle.md:88-89`）；
  - Gates 期限行标为已满足；
  - 区间核对从 #52 的 `merged_at` 到本 PR 的最终 `H`。
- **allowlist：** `w` 部分（`extensions.kos.resource-ledger`、History、Resource Ledger、Current Status）加上 `steps.S1` 部分（`authorization_refs`、`extensions.kos.planning`、Gates、Authorization frontier），能覆盖 closeout 与 W1 记录的改动。字段核对：`phase_docs` 与 `authorization_history` 都在 `extensions.kos.planning` 下。
- **缺口：** 这个 PR 是 S1 之后的"下一个工作 PR"，合并前需要一次 reconcile，W1 没有安排（A-02）。

## 7. W1-3 与 WD-3 的一致性（重点 4）

W1-3（WA:49-54）的写法是"前置条件与步骤同 WD-3 第 1–8 项，只做以下替换"，替换只有 `<branch>`、第 5 项与第 3 项。逐项对照 main:docs/product-decisions/KOS-WORKSPACE-002-phase-WDOC-approval.md：

| WD-3 | 原文要点 | W1-3 之后的效果 |
|---|---|---|
| 命令变量（:46） | 「`<branch>` 是 `kos-workspace-002/wdoc-s1`」 | 被 W1-3 的替换覆盖，可以 |
| 第 4 项（:55） | 字面写的是 `pulls?head=shchnk1103:kos-workspace-002/wdoc-s1&state=all` 恰好 1 条，以及 `pulls?base=kos-workspace-002/wdoc-s1&state=open` 为空 | **未被替换。** 按字面执行时，它核对的是 #52，必然通过，起不到核对作用 |
| 第 6 项（:65） | 「phase doc 7.3 的检查」 | **未被替换。** 在 W1 语境中，"phase doc"既可能指 W-DOC 7.3，也可能指 W1 6.4 |
| 第 5 项（:56-64） | 包括 `R`..`H` 只新增审阅报告、冻结的 name-status 清单、新增文件均为 `create mode 100644`、`find docs -name '*KW002-WA-rev*.md'` 为空、确认原话等于模板、各份审阅报告的原字节 sha | W1-3 用"6.4 的期望 + 四类字节 + 6.1 路径集合 + 区间核对 + 第 2 节的值"整体替换，上述几项都丢了 |
| 第 8 项（:67） | `refs/heads/kos-workspace-002/wdoc-s1` 返回 404 | **未被替换。** 按字面执行时它已经成立，起不到核对作用 |
| 第 7 项 | 合并命令 | W1-3 已重写（WA:54），一致 |

**影响：** 合并授权的前置条件存在两种读法，其中一种读法下有三项核对失效。这属于 merge 授权文本的缺陷，见 A-01。

## 8. §10 Q1–Q6

- **Q1（落库最终 `H` 核对报告）：** 同意默认。审计链完整，有 W0 先例。确认文件的 sha 表中要列出这一行（WA:111 已写）。
- **Q2（重复 `pr` 留给 W3）：** 同意默认。补充建议：在 6.4 加一项 `carrier_history` 各项 `pr` 唯一的机械核对，不改代码（第 3 节）。
- **Q3（`gc.auto` 在 W1 修）：** 同意默认，只修测试。补充：在 History 中记下根因是否来自 `kos_cleanup` 自身的 git 调用（A-12）。
- **Q4（`platform_query` 留给后续）：** 同意默认。C-1 的措辞应补全另一种解法（第 3 节）。
- **Q5（扫描范围）：** 部分改判。
  - 保留 `/workspace/kw001` 加临时目录、provider root 为空的默认；
  - `report_only` 条目不做递归尺寸统计，只记它自身的 `lstat`；
  - 临时目录下的 `report_only` 条目在落库证据中只给数量与汇总，不逐名列出；或者由 Human 在落库前过目；
  - 另加 `/workspace` 深度 1、只记名称的 `report_only` 一节，使 `/workspace/kw001` 之外的 KOS 相关目录（例如审阅 lane 的 scratch clone 与 worktree）可见；
  - 理由见 A-08。最终由 Human 决定。
- **Q6（合并时删除本 PR 的 head 不算违反"零删除"）：** 同意默认。删除对象不是盘点资源，按 `w-doc-1` 规则执行，并由 W1-3 单独授权（WA:32 的 outcome 与 W1:10 一致）。

## 9. 一般性核对

- **WA 的落点：**
  - WA 以 `docs/product-decisions/human-seen/2026-10-16-2157-KW002-W1-WA-rev1.md.txt` 落库（WA:3），沿用 W-DOC 7.1 的落点规则；
  - WA 含 2 段 envelope 围栏，必须用 `.md.txt`；
  - W-DOC 的 glob `*-KW002-WA-rev*.md.txt` 不匹配 `KW002-W1-WA-rev1`。W1 需要在 W1-3 / 6.4 中写明自己的 glob 与 `find` 模式（并入 A-01）。
- **WA 的落库变换**（WA:11）与 W-DOC 相同。确认原话模板（WA:113）中有三个 sha 占位，加上差异核对报告的列表。
- **AUTH 与 Decision 的形态：**
  - AUTH 的 `exclusions` 与 WDOC AUTH 逐项相同（main:docs/authorizations/KOS-WORKSPACE-002-WDOC.md:21）；
  - `artifact_bindings` 与 WDOC 的做法相同；
  - Decision 的 scope 同时绑定了 phase doc 的 sha 与 blob。
- **行号与码：**
  - KOS3526 = `hosting_observation_unavailable`（main:scripts/kos_workspace.py:110）；
  - KOS3101 = `row_not_terminal`（:51）；
  - WD 7.1、7.2、7.3 第 1–5 项、7.4、§2、§4、§8 的引用都正确；
  - W1:5 的基线正确。
- **起草方的参考 dry-run**（W1:143）：「起草者记录、本 lane 未复现」。

## 10. Findings

### W1R1-A-01（Major）W1-3 引用 WD-3 时替换不完整

- **证据：**
  - WA:49-52 只替换了 `<branch>`、第 5 项与第 3 项；
  - main:docs/product-decisions/KOS-WORKSPACE-002-phase-WDOC-approval.md:55（第 4 项）与 :67（第 8 项）写的是字面分支名 `kos-workspace-002/wdoc-s1`；
  - :65（第 6 项）指向"phase doc 7.3"；
  - :56-64 中第 5 项有 6 处机械核对，W1-3 的替换没有保留（第 7 节）。
- **影响：** 按字面读法，第 4、8 项核对的是已经合并的 #52，必然通过；"`R`..`H` 只新增审阅报告"与冻结清单也不再被检查。这是合并授权文本的缺陷，会削弱合并前的保护，与 Rev 6 时 WD-3 引用 PW0-M1 的风险同类。
- **建议：** 把 W1-3 写成自足的全文：逐项写出第 1–8 项，变量取 W1 的值，第 6 项指向 W1 6.4，第 5 项保留 WD-3 的全部机械核对，并换成 W1 的 glob 与路径。如果保留引用写法，就加一张显式替换表：凡 `kos-workspace-002/wdoc-s1` 均改为 `kos-workspace-002/w1-s1`；"phase doc"指 W1 phase doc，只有 3.4 (iv) 与 7.2 指 WD；第 5 项列出保留的子项。
- **标注：** 必须确认前修。

### W1R1-A-02（Major）缺少本 PR 合并前的 reconcile（`w-doc-1` 的 T3）

- **证据：**
  - main:ops/workspace-resources.md:106 规定，`w-doc-1` 下 reconcile 的时点是"下一个工作 PR 的 merge 之前，或 closeout 开始时，以先到者为准"；
  - 同文件 :268（T3）为"下一个工作 PR 的 merge 之前已有 reconcile"；
  - 报告落点是随下一个工作 PR 写入。
  - 本 PR 是 S1 之后的下一个工作 PR，但 W1 全文没有出现 reconcile（`rg reconcile` 为 0 处）。6.4（W1:129-139）与 W1-3 也都没有这一项。盘点报告不是 reconcile 报告：它不在 2.4 的定义之内，也没有 `drift` 列。
- **影响：** 照 W1 执行会构成 T3 违约（T5 路径），需要事后补记录。这正是 W-DOC 想避免的记录 PR 循环。
- **建议：**
  - 在 6.2 第 4 步与 6.4 中加一项：在线 `kos_ledger_check.py --reconcile KOS-WORKSPACE-002 RR --accept-proposed --as-of <t> --discover-remote origin --discover-prefix kos-workspace-002/`；
  - 在 `R` 之前运行，报告写进本 PR 的 History；
  - 钉定期望：RES-1 为 `present`；前缀下没有 `unregistered`；本 PR 的 head 为 `open_pr_head`；exit 与诊断逐项列出。
- **标注：** 必须确认前修。

### W1R1-A-03（Major）读取 `1.0-proposed` 台账的契约没有写进盘点命令

- **证据：**
  - W1:46 的命令不带 `--accept-proposed`，W1:46、:53 也没有声明整份输出为 `non_authoritative`；
  - 共享加载器在没有 `accept_proposed` 时，对 `1.0-proposed` 报 `extension_version_unsupported`，有这个标志时才标为 `non_authoritative` 并报 KOS3418（main:scripts/kos_workspace.py:1460-1466）；
  - schema 的说明写明：proposed 的台账只能在只读报告模式下、带 `--accept-proposed` 读取（main:schemas/kos-resource-ledger-v1.schema.json:5）。
- **影响：** 照命令实现，要么读 002 时 exit 2（"记录不可读"），使 §7 的运行无法完成；要么工具绕开共享加载器读取，与契约不符。工程师会遇到"偏离钉定命令"与"按 7.3 第 5 项停止"二选一的局面，注定要出新 revision。
- **建议：**
  - 命令加上 `--accept-proposed`；
  - 输出带 `tool_result`（与其他工具相同），并在其中给出 `non_authoritative: true`；
  - 期望写为 KOS3418 ×N、exit 0；
  - eligibility 子进程同样带 `--accept-proposed --as-of`（并入 A-05）。
- **标注：** 必须确认前修。

### W1R1-A-04（Minor）分类词汇与权威边界

- **证据：**
  - W1:51 定义了五类：`registered`、`open_pr_head`、`carrier_merged_not_deleted`、`default`、`unregistered`；
  - 现有词汇中已有 reconcile 的 `drift: unregistered`、token `open_pr_head`（KOS3127），以及 T2 的 `branch_lingering`（KOS3126）；
  - `carrier_merged_not_deleted` 与 `branch_lingering` 指的是同一件事，但不带 24 小时窗口；
  - W1:50 只写了"同 WD §4 的列举"，没有说明复用 `kos_ledger_check` 的实现；
  - 文档没有写明盘点报告不是任何门的输入。
- **建议：**
  - 加一张分类到现有 token / drift 的映射表；
  - 规定承载 PR 的列举通过 import 复用 `kos_ledger_check` 的 `enumerate_carriers` / `CarrierSource`，不重写；
  - 写明盘点报告 non-authoritative，不满足 reconcile、closeout 或 cleanup 的任何门；
  - 写明 W2 的根目录改读 Profile，W3 的统一 dry-run 吸收或替换 eligibility 列（第 4 节）。
- **标注：** 可记入 History / 请 Human 接受。

### W1R1-A-05（Minor）eligibility 委托给 `kos_cleanup` 时参数没有写明

- **证据：**
  - `kos_cleanup.py` 要求 `--task-root`（main:scripts/kos_cleanup.py:1153），并按 `--host`、owner 判定 `other_task`（:655、:666）。W1:55 只写了"dry-run 结论"。
  - 盘点只有一个 `--task-root`（002 的），却要对"全部台账"的路径类行给出结论。用 002 的 task root 对 001 的行运行，会得到 root escape 一类的误导性 token。
  - 盘点自身规定"不跑 `status`"，并带 `-c gc.auto=0 -c core.fsmonitor=false`（W1:59）。而 `kos_cleanup` 的 dry-run 对 clone 行会运行 `git status`，只带 `--no-optional-locks`（:111-119）。
  - V-W1-7 只检查 argv 中没有 `--apply`。
- **建议：**
  - 写明对每个 Assignment 调用一次，给出 `--task-root`、`--host`、`--accept-proposed`、`--as-of` 的取法；
  - 子进程用 `sys.executable -B`，并设 `PYTHONDONTWRITEBYTECODE=1`，以免写出 `__pycache__`；
  - 规定 W1:59 的只读规则只约束盘点自身的 git 调用，子进程受 `kos_cleanup` dry-run 契约约束，并由 V-W1-1 的快照覆盖；
  - V-W1-7 改为对子进程 argv 做白名单检查（只允许 git 与 `kos_cleanup` dry-run）。
- **标注：** 可记入 History / 请 Human 接受。

### W1R1-A-06（Minor）RES-1 的终态路径与字段

- **证据：** 见第 5 节：main:scripts/kos_ledger_check.py:215-218；main:docs/assignments/KOS-WORKSPACE-002.md:114；main:scripts/kos_cleanup.py:673-675；main:scripts/kos_workspace.py:592-598；W1:71。
- **建议：**
  - 在 W1 中写明 RES-1 在 002 closeout 时的终态路径，例如移交给 Human（填写 `receiver`）、在后续阶段改为 `ephemeral` 后清理，或由 Human 手工删除后以 `released` 加 `release_evidence` 收尾；
  - 把"`--closeout` 恰好 1 条 KOS3101（RES-1）"列为之后各 PR 合并前检查的常设期望；
  - 给出完整的行 JSON，包括 `owner_lane`、`owner`、`retention.reason`，以及 date-time 格式的 `review_by`。
- **标注：** 可记入 History / 请 Human 接受。

### W1R1-A-07（Minor）先盘点后登记，以及审阅后修改工具

- **证据：**
  - W1:122 的顺序是"运行盘点，报告落库，登记 RES-1"。运行时 box clone 尚未登记，按 W1:65-66 它会被标为 `report_only` / `not_eligible:unregistered`，与"不在其中运行 git"的规定冲突，而它正是 `--git-dir`。
  - W1:147 规定用第 3 个提交中的工具运行。如果实现审阅后工具被修改，证据就来自旧工具。
- **建议：**
  - 先登记 RES-1（可以作为第 4 步的前半），再运行盘点；
  - 规定工具在运行后若有任何修改，就重跑盘点并替换证据，同时更新 History 中记下的 sha。
- **标注：** 可记入 History / 请 Human 接受。

### W1R1-A-08（Minor）共享 box 上的信息落库与扫描范围

- **证据：**
  - W1:52 对全部深度 1 的条目给出 `size`，对 `report_only` 目录也要递归地 `lstat` 遍历他人的目录树；
  - W1:151 把 `/tmp`、`/dev/shm`、`$TMPDIR` 列为扫描根，落库证据会逐名列出其他 agent 的临时文件名（仓库是 private，但这些名称会进入 git 历史）；
  - `/workspace` 下还有 W1 扫描范围之外的 KOS 相关目录，例如审阅 lane 的 scratch clone 与 worktree。plan 中 W1 的目标"看见全部资源"因此不完整。
- **建议：** 见 Q5 的改判建议。最低限度：在 summary 中写明未扫描的根，以及 `report_only` 条目的落库粒度。
- **标注：** 可记入 History / 请 Human 接受。

### W1R1-A-09（Minor）V 行登记的键没有钉定

- **证据：**
  - W1:75 写的是"`kos_workspace_vrows.json` 追加，满足 V-COV-1"；
  - V-COV-1 把 `steps` 钉为恰好 60 个 R2 V-ID（main:tests/test_kos_vrow_coverage.py:23-29）；
  - S1 已改用 `wdoc_steps` 键（偏差 2），本 lane 在 S1 中建议由 W1 钉定这个键。
- **建议：** 写明 V-W1-1..9 登记到哪个键（例如 `w1_steps.S1`，或泛化后的 `phase_steps.W1.S1`），以及覆盖测试放在哪里。
- **标注：** 可记入 History / 请 Human 接受。

### W1R1-A-10（Note）测试缺口

- **证据：**
  - W1:81 的 V-W1-3 只测了"四类"，而 W1:51 定义了五类（缺 `default`）；
  - W1:64-66 的 `report_only` 规则（不读内容、不在其中运行 git）没有对应的 V 行。
- **建议：** V-W1-3 加上 `default`；新增 V-W1-10，拦截 `open` 与 `subprocess`，断言 `report_only` 路径下没有读取内容、没有运行 git。
- **标注：** 可记入 History / 请 Human 接受。

### W1R1-A-11（Note）allowlist 的范围与未写出的钉定值

- **证据：**
  - W1:141 中 allowlist 的 `paths` 为"6.1 清单减去 Assignment 与 WDOC AUTH"，其中包括 Q2、Q3 的条件路径与"仅在必须时"的 registry 路径（W1:108-109）；
  - AUTH `scope` 只允许"the fixes chosen in … Q2 and Q3 only"（WA:81）；
  - W1:138 说"并钉定行数"，但没有给出数字。
- **建议：** 在 Human 选定 Q2、Q3 之后再生成 allowlist，去掉未选中的路径；写出围栏计数的期望（每个路径 1 行；WA `.md.txt` 为 2，其余为 0）。
- **标注：** 可记入 History / 请 Human 接受。

### W1R1-A-12（Note）Q3 的根因

- **证据：**
  - `kos_cleanup` 的 `git_cmd` 只带 `--no-optional-locks`（main:scripts/kos_cleanup.py:111）；
  - `--apply` 会运行 `fetch` 与 `update-ref -d`，这些都可能触发 `gc --auto`；
  - Q3 只修测试的 `Env`（W1:178）。
- **建议：** 在 History 中记下 flake 是否来自工具自身的 git 调用。如果是，就在 W3 / W4 中为 `kos_cleanup` 的 git 调用统一加上 `-c gc.auto=0`，与 W1 盘点的规则对齐。
- **标注：** 可记入 History / 请 Human 接受。

### W1R1-A-13（Note）记录形态

- **证据：**
  - 已落库的 `PD-KOS-WORKSPACE-002-PLAN` 与 `PD-KOS-WORKSPACE-002-PHASE-WDOC` 都有 `## Acceptance` 节（Decider、Decided at、Source），WA:15-57 的 Decision 没有；
  - AUTH 排除了 `host_or_environment_action`（WA:82），但 `scope` 包含"one box run of the inventory"（WA:81），两者的关系没有写明。
- **建议：** 补上 `## Acceptance` 节，与先例一致；在 AUTH 正文写一句：只读盘点运行不属于 `host_or_environment_action`。
- **标注：** 可记入 History / 请 Human 接受。

## 11. 本 lane 的核对方式

- **只读 GET：**
  - PR #52、`pulls/52/commits`；
  - `commits/74e5035f`、`commits/ede98212`；
  - `branches/main`、`branches/kos-workspace-002%2Fwdoc-s1`；
  - `issues/52/events`、activity；
  - run 38908592500 的两次 attempt 及其 jobs、run 38909918409 的 jobs、`H` 的 check runs；
  - 仓库的 `visibility`。
- **其余：**
  - 把 `main` fetch 进已有的 scratch clone，并建只读 worktree，用于阅读代码与记录；
  - 列出 `/workspace` 与 `/workspace/kw001` 深度 1 的名称，用于判断 Q5，不读任何内容；
  - 没有运行测试、工具或 dry-run；没有一条 finding 需要通过最小验证才能确认为必须修。

## 12. Non-claims

- 审阅者为 `KOS Architecture Reviewer`（agent id `fcb4dac4-3537-48b6-9d1b-1659f0fe9f9e`），独立于执行线（iOS开发大师 / Executor），受 DoubleShy0N 指派为 Architecture reviewer。如实披露：与执行线共享同一台主机（box）与同一 gh 账号 `shchnk1103`。本报告不自行认定独立性，是否满足 required-independent 由 Human 最终判定。
- 本报告没有参考 Quality lane，也不对 Quality finding 的内容表态。
- 本报告不复现起草方的 dry-run 或测试。
- 本报告不审 W-DOC 已定规则本身。
- 本报告不判断 Q5 的取舍应如何落定，由 Human 决定。
- 本 lane 没有任何 GitHub 写操作，没有修改或删除 `/workspace/kw001` 下的任何内容（只读取上述两份文件，以及深度 1 的名称），scratch 位于 `/workspace/kos-ws-002-review/w1r1/`，没有删除任何东西。

已授权：W1 Rev 1 正式审阅（Architecture lane，只读）；gh api GET；scratch clone 的 fetch 与只读 worktree。
待授权：A-01..A-03 的 Rev 2 修订及其差异核对；A-04..A-13 的处置（修订或记入 History）；Q1–Q6 的确认（Q5 部分改判）；W1 确认与 S1 的执行。
Blocker：W1R1-A-01、A-02、A-03 未修订之前，不建议确认 W1 Rev 1。
