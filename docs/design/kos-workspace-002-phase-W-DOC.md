# W-DOC phase doc：KOS-WORKSPACE-002 — 文档并入工作 PR（Rev 7）

**性质：** 本文件按原字节落库为 `docs/design/kos-workspace-002-phase-W-DOC.md`。它由 `PD-KOS-WORKSPACE-002-PHASE-WDOC`（条款 WD-1）按 sha256 与 git blob 批准后生效，并由 `AUTH-KOS-WORKSPACE-002-WDOC` 绑定同一 digest；批准之前它只是草案，不改任何文件。本文件不写自身的 sha256，也不写 Decision 与 AUTH 草案的文件名或 sha（它们引用本文件，反向引用会成环）。Rev 1–3 是在 Human 方向输入下起草的；Rev 4–7 是 `AUTH-KOS-WORKSPACE-002-PLAN`（`plan_only`）下的授权起草。Rev 5 按 W-DOC Rev 4 正式审阅的处置（N-1..N-21，Human 2026-10-16 19:13 +08:00 逐字确认）修订；Rev 6、Rev 7 在同一处置之下，分别按 Rev 5、Rev 6 差异核对的发现（WDOC5-A-01..09、WDOC5-Q-01..07；WDOC6-A-01..06、WDOC6-Q-01..06）修订。修订记录见第 11 节。

**基线：** `main` `014fea1d7f74b9cf7125027f1327b83dd8dc14c8`（W0 立项 PR #51 的 squash 提交）。下文引用的 `ops/`、`scripts/`、`tests/`、`templates/`、`schemas/` 行号都按此基线复核过；这些文件在 `bedee83..014fea1d` 之间没有改动。

## 1. 目标与非目标

**目标：** 合并前就知道的事实，全部随工作 PR 落库；合并后的事实由查询派生，或批量带入下一个工作 PR，并在 closeout 时定稿；写回 PR 不再引出自己的写回。工作 PR 的 head 分支不登记为台账行，在合并时删除（Human 2026-10-15 22:41 按默认）。结果是 `main` 上不再出现独立的写回 PR 和记录 PR，只有例外名单中的 4 类可以单独开 PR。

**非目标：** 改动 T0–T5 以外的删除守卫；改动远端删除谓词 1–6 的安全性质；改动 `core/`、`kos-record-v1` 或 validator 默认行为；改写 KOS-WORKSPACE-001（它保持旧规则，已经 `closed`）。

## 2. 规则集与兼容

- 在 `kos.resource-ledger` 增加 3 个键，都是 `kos-resource-ledger-v1` 的加法修订，旧记录没有这些键，仍按旧规则校验：
  - `carrier_rules`：`"t1-t5"`（缺省，就是现行规则）或 `"w-doc-1"`；
  - `carrier_prefix`：只在 `w-doc-1` 下允许，且在 `w-doc-1` 下**必填**：非空字符串，以 `/` 结尾，是工作 PR head 分支名的前缀（002 为 `"kos-workspace-002/"`），也是第 4 节列举的依据。`w-doc-1` 下缺这个键或值不合格时，schema 与 evaluator 报 `extension_schema_invalid`，`--timeliness`、`--closeout`、`--derive-merged` 都 fail-closed（exit 2），不以空前缀列举；
  - `carrier_history`：只在 `w-doc-1` 下允许，可选，已合并承载 PR 的结构化定稿值数组（第 4 节）；每项要么是完整的定稿项，要么是 closeout 终止项（第 4 节）。它不是台账行，不产生 T0–T5 义务。
- **先决条件：** 只有当 base 或同一 PR 中的 schema、evaluator 与工具已经支持这些键时，记录才能写入它们。旧 Kit 读取带这些键的记录时，`kos_plan_check` 与 `kos_ledger_check` 报 KOS3403（`extension_schema_invalid`，fail-closed），`kos_validate` 本身不报；`CHANGELOG.md` 写明这一点。
- 001 不加这些键，行为完全不变。002 从 S1 开始在 Assignment envelope 中加入 `kos.resource-ledger`：`version` `"1.0-proposed"`（与 002 的其他 extension 相同，Assignment Q4 "先不转"），`carrier_rules` `"w-doc-1"`，`carrier_prefix` `"kos-workspace-002/"`，`rows` 为空数组（schema 允许 `minItems: 0`），`carrier_history` 见 7.5。box clone `/workspace/kw001/kw002-work/kos-agent-kit` 按 plan 在 W1 首个登记。
- **自举：** 落库新规则的那个 PR（S1）本身也按新规则执行。新规则在 PR 打开之前已经由 Decision 接受，所以这样做不援引未批准的规则。

## 3. 规则修订（前 → 后）

### 3.1 `pr_ref` 补号（`ops/workspace-resources.md:64`）

**前：** 「`kind: branch` 且 `release_trigger: pr_merge` 时应填 | `{"number", "head_sha", "merge_commit", "merge_authorization_ref"}`；merge 前未知的值为 `null`，合并后由下一个记录 PR 补齐」

**后：** 「`kind: branch` 且 `release_trigger: pr_merge` 时应填 | 同上四键。`carrier_rules: "w-doc-1"` 时：`merge_authorization_ref` 在合并前写入；`number` 可以省略，由 head 分支名经托管 API 查得；`head_sha` / `merge_commit` 在合并前省略，**不另开 PR 补齐**，由查询派生（第 4 节），只在下一个工作 PR 或 closeout 定稿时写入；工具对省略的键做查询，查询失败一律 `UNKNOWN`」

### 3.2 台账外删除的写回（:96-97）

**前：** 「……或在台账外删除（如托管平台的合并时删除分支选项）后**自删除时刻起 24 小时内**由 writer 经 reconcile 回写。」

**后：** 前一句不变，后面加上：「`carrier_rules: "w-doc-1"` 时，工作 PR 的 head 分支不登记为台账行，合并时删除（merge 授权写明删除）不产生写回义务：删除由平台事件（`head_ref_deleted`、仓库 activity 的 `before`）证明，事实写入下一个工作 PR 或 closeout 的 History（查询命令和响应体 sha256）。只有 merge 授权写明保留、因而登记为 `live` 行的分支，在台账外被删除时才适用：行 `state` 在下一个工作 PR 或 closeout 定稿时改为 `released`（`method: platform_query`）；定稿之前派生视图显示 `released (derived)`，envelope 仍然是 `live`，不得写成 `released`。」

### 3.3 Reconcile 时点与落点（:101、:105）

**前：** 时点含「任务相关 PR 合并后 24 小时内」；「报告以 append-only 条目进入 Assignment History」。

**后：** 时点保留 handoff、`phase_exit`、Handoff Snapshot 生成前、closeout 开始时；把「任务相关 PR 合并后 24 小时内」改为「下一个工作 PR 的 merge 之前，或 closeout 开始时，以先到者为准」。落点加上：「`w-doc-1` 下，报告随下一个工作 PR 或 closeout 写入，不单独开 PR」。

### 3.4 合并时删除分支（:222）

**前：** 「清理工具永不删除远端分支；merge 时不使用合并时删除分支的选项。」

**后：** 「清理工具永不删除远端分支。`t1-t5` 下，merge 时不使用合并时删除分支的选项。`w-doc-1` 下，合并时删除 head 分支是**缺省**做法，但必须由 merge 授权写明。谓词 3–5 由下面这组条件共同替代：(i) 删除由合并命令的 `--delete-branch` 在合并成功后按 head 分支名发出，这是客户端行为，不是平台的原子语义，客户端可能吞掉删除失败；(ii) 合并命令带 `--match-head-commit H`，`H` 是被核对的最终 head，且合并前默认分支当前的 tip 等于 PR 的 `base.sha`，并且是 `H` 的祖先；(iii) 合并前该 head 上恰好只有本 PR、没有以它为 base 的 open PR；(iv) 合并后只读核对：`merged: true`；合并提交的 tree 等于 `H` 的 tree；分支返回 404；issue events 有 `head_ref_deleted`；仓库 activity（`repos/<o>/<r>/activity?activity_type=branch_deletion&ref=refs/heads/<branch>`）中该次 branch-deletion 记录的 `before` 等于 `H`——查不到时按 `ops/workspace-resources.md:218-220` 重试（24 小时内至少间隔 5 分钟重试一次），仍查不到就在 History 与 `carrier_history` 中记为“事后 SHA 不可验证”并交 Human；`before` 不等于 `H` 时立即停止；其余任一不符也停止；停止时不重试删除、不恢复分支；(v) `merge_authorization_ref` 解析为 accepted 的 Decision 条款。本仓库 `main` 未受保护，规则集端点返回 403，所以这里不以分支保护为依据。merge 授权写明保留时，按第四节流程处理。」

### 3.5 承载分支规则（:224-240）

| 规则 | 前（摘要） | 后（`w-doc-1`） |
|---|---|---|
| T0 | 分支行在该分支第一个推送提交中登记 | 工作 PR 与例外名单 PR（3.7）的 head 分支**不登记**；只有 merge 授权写明保留的分支才登记为 `live` 行（终止规则） |
| T1 | PR N 合并时保留 head；由 PR N+1 删除并写回 | **删除。** 改为：合并时删除 head（3.4）；定稿随下一个工作 PR 或 closeout |
| T2 | 删除到写回不超过 24h，否则开 record-only PR | 改为：合并后 24h 内 head 分支必须已不存在。检查对象来自第 4 节的承载 PR 列举（或离线 events），以（PR 号，head 分支名）为键（分支名可能被后来的 PR 重用），不依赖台账行；否则发出 `branch_lingering`，交 Human 处置（T5）。事实写入期限是下一个工作 PR 或 closeout |
| T3 | 合并后 24h 内 reconcile，报告随下一个记录 PR | 改为 3.3 |
| T4 | 最后一个 PR 的分支留作 `live`，由下一次记录事件处理 | **删除**（这是循环的根源）。最后一个 PR 的分支同样不登记、在合并时删除，事实由 closeout 写入 |
| T5 | T2/T3 违约时追加记录、暂停 merge 条款 | 保留。违约记录属于例外名单第 3 类 |

### 3.6 非递归收尾扩展到分支行（`ops/kos-2.1-operational-maturity.md:23-25` 之后追加）

「同一 closeout transaction 内的承载分支不形成新的台账义务：只为完成 M-02 同步、写回、定稿或例外名单记录而开的 PR，其 head 分支不登记为台账行，不要求它自己的写回，在合并时删除。它的存在和删除可以从平台查询，并由下一次 reconcile 的 `--discover-prefix` 覆盖：如果合并后仍然存在，就报 `unregistered`。」

### 3.7 允许单独开 docs PR 的例外名单（新增，`ops/workspace-resources.md` 第五节末尾）

只有以下 4 类可以开不含工作改动的 PR：

1. Assignment closeout（定稿：把派生事实写入，行改为终态，`lifecycle` 改为 `closed`）。
2. Human Decision 原字节落库，而且当时没有对应的工作 PR 可以携带（例如明确拒绝或延后某阶段）。
3. 期限违约（T5）记录。
4. 安全事件记录。

已关闭 Assignment 的追加更正（例如 W6 删除 001 遗留分支后对 001 History 的追加）随该阶段的工作 PR 落库，不单列一类。

每个例外 PR 都适用 3.6：分支不登记，在合并时删除，不引出新的记录义务。`w-doc-1` 下，例外 PR 的 head 分支也必须在 `carrier_prefix` 之下，这样它们都在第 4 节的列举中（第 1 类的终止项依赖这一点）。除这 4 类以外，记录 PR 一律视为违规；这由合并前的只读核对与阶段 closeout 的区间核对（文本审阅，例如第 8 节 Exit 的 `gh pr list` 核对）发现，交 Human，不由工具判定。

### 3.8 AUTH 消费记录（`ops/planning-lifecycle.md:88`）

**前：** 「**所在 PR：** 消费事件之后的第一个记录 PR（通常是下一个子步骤的 PR，或 record-only PR），并在该 PR 的 History 中记录；」

**后：** 「**所在 PR：** 合并前可知的消费（例如签发后续 AUTH 时消费前一份）写在发生消费的同一 PR。合并后才发生的消费，写在下一个工作 PR 或 closeout；不为它单独开 record-only PR。」

### 3.9 模板

- `templates/docs/plans/_phase_template.md:27`：「分支处理」改为「按 `carrier_rules`：`w-doc-1` 下合并时删除 head（merge 授权写明），定稿随下一个工作 PR 或 closeout」。:33 的示例行改为「合并时删除」。
- `templates/docs/assignments/_template.md:131`：「（合并后由下一个记录 PR 补齐）」改为「（`t1-t5`：下一个记录 PR 补齐；`w-doc-1`：省略，查询派生，定稿时写入）」。

## 4. 合并后事实的列举、查询与定稿

- **列举（只读）：** `w-doc-1` 下，承载 PR 的集合由平台列举得到：分页 GET `repos/<o>/<r>/pulls?state=all&base=main&per_page=100`，按 `head.ref` 以 `carrier_prefix` 开头过滤（GitHub 不支持按前缀查询 head）。每页响应体原字节记 raw sha256。任何一页失败都报 `hosting_observation_unavailable`，退出 2，不得以部分结果继续。离线时以 `--observations` 中的 PR 字段为输入（第 5 节）。
- **查询（只读）：** 对每个承载 PR：`pulls/<n>` 取 `number`、`merged`、`merge_commit_sha`、`head.sha`、`merged_at`；`issues/<n>/events` 取 `head_ref_deleted`；activity（3.4 (iv) 的端点）取 `before`。复用并扩展 `kos_ledger_check.py` 的 `LiveObserver`（:1173-1205），它记录原始响应体的 sha256。
- **工具：** 新增 `kos_ledger_check --derive-merged`（只读）。它对列举出的承载 PR，以及 `w-doc-1` 下省略了键的行，输出派生值、raw sha256 和 `derived: true`。平台不可用时报 `hosting_observation_unavailable`（退出 2）。
- **定稿：** 下一个工作 PR 可以选择定稿；closeout **必须**定稿。
  - 未登记的承载 PR：把派生值写进 `carrier_history` 的一项（`pr`、`head_ref`、`head_sha`、`merge_commit`、`merged_at`、`head_ref_deleted_at`、`deletion_before`、`raw_sha256`），History 正文另写一份叙述。
  - 保留后登记的行：把派生值写进行，行改为 `released`（`method: platform_query`）。
- **`--closeout`（`w-doc-1`）：** 缺省用在线列举；`--observations` 提供同样字段时为离线输入，两者对同一批响应体的结论必须相同。列举出的每个已合并承载 PR 都必须在 `carrier_history` 中有一项，且与查询一致；open 的承载 PR 不计入；保留后登记的行按现行规则核对。缺项或不一致报 `ledger_drift`，阻止 `closed`；列举失败按上条退出 2。
- **截止：closeout 承载 PR 自身。** Assignment closeout PR（3.7 第 1 类，head 在 `carrier_prefix` 之下）无法把自己的合并后事实写进自己（3.6）。所以它在合并前于 `carrier_history` 末尾写入一项终止项，只含 `pr`、`head_ref` 与 `closeout_carrier: true`。判定分两层：
  - **键形（schema 与 evaluator，二者一致）：** `carrier_history` 的每一项 `oneOf` 两种形状之一——完整定稿项（第 4 节 8 个键，`additionalProperties: false`），或终止项（恰好 `pr`、`head_ref`、`closeout_carrier`，`closeout_carrier` 为 `const: true`，`additionalProperties: false`）。这只用现行 evaluator 已支持的关键字（`kos_workspace.py:324-328`）。
  - **数量、位置、生命周期与 PR 绑定（只由 `--closeout` 判定，它能看到 Assignment 与列举）：** 终止项至多 1 项且是最后一项；有终止项时 Assignment `lifecycle` 必须为 `closed`；终止项的 `pr` 必须就是 closeout PR 本身——合并前，它必须是列举中前缀下**唯一**的 open 承载 PR，且 `head_ref` 一致；合并后，它必须是列举中 `merged_at` **最晚**的已合并承载 PR，且 `head_ref` 一致。任一不符报 `ledger_drift`（KOS3114，exit 1），阻止 `closed`。这些规则 schema 不能表达，parity 用例只覆盖键形，不把它们列为 schema 与 evaluator 的差异。
  - 终止项豁免的只是该 PR 自身的定稿值。W-DOC closeout 的载体（W1 首个工作 PR）不是终止项：它的事实由下一个工作 PR 或 Assignment closeout 定稿，在那之前 `--closeout` 对它报 `ledger_drift` 是预期结果。

## 5. 对工具和测试的影响

| 对象 | 变更 |
|---|---|
| `--timeliness`（`kos_ledger_check.py:881-936`） | 读取 `carrier_rules`。`t1-t5` 时行为不变。`w-doc-1` 时：T2 以（PR 号，head 分支名）为键，对象来自第 4 节列举或离线 events（每个已合并承载 PR 的 `merged` 与 `branch_absent` 事件，带 PR 号、head 名与时刻），合并后 24h 内 head 不存在，否则报新 token `branch_lingering`；T3 改为检查下一个工作 PR 的 merge 之前已有 reconcile（或 closeout 时有） |
| `--reconcile`（:297-396） | 加 `--query-prs`：对省略的 `pr_ref` 键查询，并在报告中带上派生值与 raw sha256。`--discover-prefix`（:318-388）：`t1-t5` 下不变；`w-doc-1` 下，对前缀内存在而未登记的 ref 查 `pulls?head=<o>:<ref>&state=open`：只有**恰好 1 条** open PR 且其 `head.sha` 等于该 ref 的 sha 时，列为 `open_pr_head`（信息项）；有 2 条以上 open PR、sha 不等或没有 open PR 时报 `resource_unregistered`；查询失败报 `hosting_observation_unavailable`，退出 2。PR 查询响应体记 raw sha256 |
| 实现要求（`--discover-prefix`、列举） | `observe_live`（:318-327）保留 `ls-remote` 返回的 sha；离线 `--observations` 增加 PR 字段（open PR 与已合并承载 PR）；扩展 `kw.Observer` 接口，加入 `pulls?head=`、`pulls?state=all&base=` 分页、issue events 与 activity 的方法，全部保持 raw sha256 记录 |
| `--consistency` | `w-doc-1` 下，省略 `number`、`head_sha`、`merge_commit` 不报 KOS3102 / KOS3125；派生表显示 `released (derived)` |
| `--closeout` | `w-doc-1` 下按第 4 节核对 `carrier_history`，含终止项与截止规则；在线列举为缺省，`--observations` 为离线输入 |
| `--branch-delete-check` | 不变（只用于 merge 时保留的分支） |
| `schemas/kos-resource-ledger-v1.schema.json` | 加键 `carrier_rules`（可选，enum）、`carrier_prefix`（只在 `w-doc-1` 下允许且必填，`pattern` `^.+/$`，用 `if/then` 表达）、`carrier_history`（可选，对象数组，每项 `oneOf` 完整定稿项或终止项，见第 4 节）；`pr_ref` 在 `w-doc-1` 下允许省略键（可用 `allOf/if/then` 引用另一套行定义） |
| `scripts/kos_workspace.py` 手写 evaluator | `_ledger_assignment`（:733-746）的允许键 `["version", "rows", "authorization_refs", "archive"]` 加上述 3 键并校验（含 `w-doc-1` 下 `carrier_prefix` 必填与 `carrier_history` 两种项的键形，与 schema 一致；终止项的数量、位置、生命周期与 PR 绑定不在 evaluator 中，由 `--closeout` 判定）；`evaluate_ledger_row`（:618 起，`pr_ref` 在 :660-670）需要拿到台账级的 `carrier_rules`，按 `w-doc-1` 允许省略 `number`、`head_sha`、`merge_commit`；BDA 谓词 4（:1718-1728）对保留后登记的行不变 |
| `tests/test_kos_workspace_schemas.py:136`（`test_schema_evaluator_parity`） | 加 3 个新键与 `pr_ref` 省略的 fixture，schema 与 evaluator 判定一致 |
| `ops/contract-registry.md` | 登记新 token `branch_lingering`、`open_pr_head`，以及事件 kind `branch_absent`；不合格的 events 与观测输入沿用已登记的 `observation_input_invalid`（KOS3118，exit 2） |
| `tests/test_kos_ledger_archive.py:809-835`（V-ARC-12） | 不再硬编码 RES 清单：测试自己解析被测台账的 envelope（不调用被测工具的解析代码），`state == live` 的行就是 KOS3101 的期望集合；另加子集守卫：该集合非空，且 ⊆ 原来的 17 个 RES id。保留 depth-1 分支对 KOS3123 集合的断言与 KOS3418 计数的断言。加参数化入口，供 V-WDOC-9 指向变异后的 docs。强度：对新增或复活的 live 行不弱于原断言；对减少，由 001 History 的追加更正审阅 |
| `tests/fixtures/kos_workspace_vrows.json` | 追加 V-WDOC-1..19，满足 V-COV-1 |

## 6. 新增测试（V-WDOC-*）

| ID | 场景 | 期望 |
|---|---|---|
| V-WDOC-1 | 没有 `carrier_rules` 键的台账（001 fixture）；旧脚本取 `git show 014fea1d:scripts/kos_ledger_check.py` 放进 scratch，新旧脚本使用相同的 `--git-dir`、`--default-branch`、`--as-of` 与 `--events` | `--timeliness`、`--consistency`、`--closeout` 的 stdout 与修订前逐字节相同 |
| V-WDOC-2 | `w-doc-1`，离线 events 中一个已合并承载 PR 的 head 在合并后 23h59m 已不存在 | 没有 `branch_lingering` |
| V-WDOC-3 | `w-doc-1`，同上，但 24h01m 时仍存在；另一用例中同一 head 名先后被两个 PR 使用，前一个已删除、后一个仍在 24h 内 | 前者 `branch_lingering`；后者按（PR 号，head 分支名）分别判定，不报 |
| V-WDOC-4 | `w-doc-1`，省略 `pr_ref` 三个键 | `--consistency` 没有 KOS3102/KOS3125；`--derive-merged` 输出派生值、`derived: true`，以及响应体原字节的 raw sha256 |
| V-WDOC-5 | 查询失败（注入 5xx 或 403） | `hosting_observation_unavailable`，退出 2；运行前后 fixture 目录快照相同 |
| V-WDOC-6 | closeout 定稿值与查询不一致（保留后登记的行，或 `carrier_history` 的一项） | `ledger_drift`，阻止 `closed` |
| V-WDOC-7 | 例外名单 PR 的分支没有登记 | 不报 `registered_late`；如果合并后仍存在，reconcile 报 token `resource_unregistered`（drift 值 `unregistered`） |
| V-WDOC-8 | 例外名单 PR（3.7 第 1–4 类）合并 | `--timeliness` 对它没有 T2/T3 到期条目；合并后仍存在时由 `--discover-prefix` 报 `resource_unregistered`（与 V-WDOC-7 对齐）。工作 PR 不在此列，照常受 T2 约束 |
| V-WDOC-9 | V-ARC-12 改为推导后，经参数化入口删除 fixture 中一个 live 行；另一用例新增一个不在原 17 个 id 中的 live 行 | 前者仍然通过，不需要改测试文件；后者失败（子集守卫） |
| V-WDOC-10 | `t1-t5` 台账（001 fixture）在修订后的工具上运行 | 输出与修订前逐字节相同；"`t1-t5` 下请求合并时删除"的违规由文本核对发现，不由工具判定 |
| V-WDOC-11 | schema 与 evaluator：`carrier_rules` 为未知值；`t1-t5` 下省略 `pr_ref` 键；`carrier_prefix` 非字符串；`w-doc-1` 下缺 `carrier_prefix`，或其值为空、不以 `/` 结尾；`t1-t5` 下出现 `carrier_prefix` | schema 与 `kos_workspace.py` evaluator 都报 `extension_schema_invalid`（parity 用例一致；第二项在现行代码中已无效，属回归保护）；缺 `carrier_prefix` 的 `w-doc-1` 台账上，`--timeliness`、`--closeout` 与 `--derive-merged` 都 exit 2 |
| V-WDOC-12（回归项） | 工作 PR head 未登记、合并时删除 | `--consistency` 不要求该分支行；合并后已不存在时，`--reconcile --discover-prefix` 不报。在 `014fea1d` 上同样通过；有区分力的是 V-WDOC-13 (a) |
| V-WDOC-13 | `w-doc-1`，`--discover-prefix` 遇到未登记的 ref，离线与在线输入各测一遍：(a) 唯一 open PR 的 head 且 sha 相等；(b) 没有 open PR；(c) PR 查询失败；(d) 2 条 open PR；(e) 1 条 open PR 但 sha 不等 | (a) `open_pr_head`，不报 `resource_unregistered`；(b)(d)(e) `resource_unregistered`；(c) `hosting_observation_unavailable`，退出 2；`t1-t5` 下各情形的输出与修订前相同 |
| V-WDOC-14 | `--closeout`，`w-doc-1`：列举出一个已合并承载 PR，`carrier_history` 中没有它 | `ledger_drift`，阻止 `closed` |
| V-WDOC-15 | 承载 PR 列举的某一页失败（离线注入，或在线 5xx） | `hosting_observation_unavailable`，退出 2，不以部分结果继续 |
| V-WDOC-16 | T3：下一个工作 PR 已合并，其 merge 之前没有 reconcile 条目 | T3 违约（T5 路径）；有 reconcile 条目时不报 |
| V-WDOC-17 | `--reconcile --query-prs`，省略 `pr_ref` 键的行 | 报告带派生值与 raw sha256；查询失败退出 2 |
| V-WDOC-18 | events 文件含 `branch_absent` 事件（合法、缺字段、时刻早于 `merged`） | 合法时被 T2 使用；后两者报 `observation_input_invalid`（KOS3118），exit 2，不当作已删除 |
| V-WDOC-19 | `--closeout`，`w-doc-1`，离线 `--observations`：(a) `lifecycle: closed`，末尾 1 项终止项，其 PR 是 `merged_at` 最晚的前缀 PR，没有定稿值；(b) 2 项终止项，或终止项不在末尾；(c) 终止项之后又合并了一个前缀下的 PR；(d) `lifecycle` 不是 `closed` 却有终止项；(e) 终止项指向最后一个工作 PR，而 closeout PR 是更晚合并的前缀 PR；(f) 合并前：终止项的 `pr` 不是唯一 open 的前缀 PR；(g) 键形：终止项多一个键，或 `closeout_carrier` 为 `false` | (a) 不报 `ledger_drift`；(b)–(f) `ledger_drift`，阻止 `closed`；(g) schema 与 evaluator 都报 `extension_schema_invalid`（parity 一致） |

## 7. S1：唯一的工作 PR

### 7.1 内容

分支 `kos-workspace-002/wdoc-s1`，base `main`，一个分支一个 PR。S1 的**全部路径**如下；`git diff --name-status origin/main...H` 的路径集合必须是它的子集，新增文件都是 `create mode 100644`。"测试暴露的 fail-closed 修复"只能落在这些路径内；需要清单外的路径就停止，按 7.3 第 5 项处理。

| 类别 | 路径（A = 新增，M = 修改） |
|---|---|
| ops（4） | M `ops/workspace-resources.md`、`ops/planning-lifecycle.md`、`ops/kos-2.1-operational-maturity.md`、`ops/contract-registry.md` |
| templates（2） | M `templates/docs/plans/_phase_template.md`、`templates/docs/assignments/_template.md` |
| schema（1） | M `schemas/kos-resource-ledger-v1.schema.json` |
| scripts（2） | M `scripts/kos_ledger_check.py`、`scripts/kos_workspace.py` |
| tests | M `tests/test_kos_ledger_check.py`、`tests/test_kos_ledger_archive.py`、`tests/test_kos_workspace_schemas.py`、`tests/fixtures/kos_workspace_vrows.json`；可 M `tests/test_kos_contract_registry.py`、`tests/test_kos_templates_scratch.py`（只在登记或模板改动要求时）；A `tests/test_kos_ledger_wdoc.py`、`tests/fixtures/kos_plan_wdoc_allowlist.json`，以及前缀为 `tests/fixtures/kos_ledger_wdoc_` 的 JSON fixture |
| 其他 | M `CHANGELOG.md`（Unreleased） |
| 记录（5） | A 本文件 → `docs/design/kos-workspace-002-phase-W-DOC.md`、`docs/product-decisions/KOS-WORKSPACE-002-phase-WDOC-approval.md`、`docs/authorizations/KOS-WORKSPACE-002-WDOC.md`；M `docs/assignments/KOS-WORKSPACE-002.md`、`docs/authorizations/KOS-WORKSPACE-002-plan-only.md` |
| human-seen（3，原字节） | A `docs/product-decisions/human-seen/` 下：Decision 与 AUTH 草案（WA）原字节，文件名为 WA 自身文件名加后缀 `.txt`（即 `…-KW002-WA-rev<k>.md.txt`，原因见表后）；W-DOC 确认文件（文件名形如 `YYYY-MM-DD-HHMM-KW002-WDOC-CF-confirmation.md`）；W-DOC Rev 4 处置 `2026-10-16-1907-KW002-WDOC-Rev4-disposition.md`（起草方补充，不在 N-4、N-16 字面之内，见 7.5） |
| reviews（11，原字节） | A `docs/reviews/` 下：`KOS-WORKSPACE-002-WDOC-quality.md`、`KOS-WORKSPACE-002-WDOC-architecture.md`（Rev 4 正式审阅）；`KOS-WORKSPACE-002-WDOC-Rev5-quality.md`、`KOS-WORKSPACE-002-WDOC-Rev5-architecture.md`（Rev 5 差异核对）；`KOS-WORKSPACE-002-WDOC-Rev6-quality.md`、`KOS-WORKSPACE-002-WDOC-Rev6-architecture.md`（Rev 6 差异核对）；`KOS-WORKSPACE-002-WDOC-Rev7-quality.md`、`KOS-WORKSPACE-002-WDOC-Rev7-architecture.md`（Rev 7 差异核对）；`KOS-WORKSPACE-002-WDOC-S1-quality.md`、`KOS-WORKSPACE-002-WDOC-S1-architecture.md`（实现审阅）；`KOS-WORKSPACE-002-W0-PR51-H-check-quality.md`（7.5）。7.3 第 4 项的 diff-only 复审报告按 `KOS-WORKSPACE-002-WDOC-S1-rereview-<k>-{quality,architecture}.md` 命名，清单相应增加 |

**原字节文件的落点规则。** 本规则约束 S1 及以后**新落库**的原字节文件；`main` 上已有的文件不变（例如 `docs/product-decisions/human-seen/2026-10-02-2348-E1-fix-Decision-AUTH.md` 与 `2026-10-03-2341-FIX2-decision-auth-draft.md` 各含 1 段围栏），把这条约定写进 `ops/` 留给后续阶段。含以 `` ```kos-record `` 开头的行的新原字节文件，不得以 `.md` 结尾落在 `docs/` 之下的任何位置：
- `kos_workspace.load_records_checked`（`scripts/kos_workspace.py:2116-2170`）读取 records-root 下全部以 `.md` 结尾的文件，一个文件有 2 段 envelope 时报 KOS2112，工具转为 KOS3419（exit 2）；只有 1 段时它会被当作一份记录读入。
- V-ARC-12 把整个 `docs/` 复制后以 `--records-root docs` 运行（`tests/test_kos_ledger_archive.py:821`、:150），所以 `docs/reviews/` 同样不行（Rev 6 实测：WA 放在 `docs/reviews/` 时 `--records-root docs` 报 KOS3419）。
- WA 含 2 段，所以以 `.md.txt` 落库，字节不变；各加载器只读以 `.md` 结尾的文件（`kos_workspace.py:1948`、:2159，`kos_ledger_check.py:115`，`kos_plan_check.py:108`），validator 的 Profile `include` 缺省为 `**/*.md`（`kos_validate.py:386`）。
- 其余原字节文件（确认文件、处置、全部审阅报告）不得含这样的行。WD-3 第 5 项机械核对：把 7.1 的 human-seen 与 reviews 路径（glob 先在 `H` 的树上展开为显式路径）交给 `rg -c --include-zero '^```kos-record' <paths> | sort`，要求 rc 为 0、每个路径恰好 1 行、WA 的 `.md.txt` 为 2、其余都为 0（不加 `--include-zero` 时计数为 0 的文件不输出，文件缺失时 rc 为 2）；另外 `find docs -name '*KW002-WA-rev*.md'` 输出为空。

**记录更新**，做法与 001 进入 R2 时相同（`docs/assignments/KOS-WORKSPACE-001.md:1098-1100`）：
- Assignment envelope：`lifecycle` `acknowledged → ready`；`authorization_action` `plan_only → phase_execution`；`authorization_refs` 改为 `AUTH-KOS-WORKSPACE-002-WDOC`；`responsibilities.executor` 改为包含 W-DOC S1（agent `工程师`）；`kos.planning.phase_docs` 追加一项（`phase: "W-DOC"`、`path`、`revision: 7`、`sha256`、`git_blob`、`decision_ref` `PD-KOS-WORKSPACE-002-PHASE-WDOC`、`approval_state: accepted`）；`authorization_history` 追加 `AUTH-KOS-WORKSPACE-002-PLAN`（`plan_only`、`consumed`、`replaced_by` `AUTH-KOS-WORKSPACE-002-WDOC`、`decision_ref` `PD-KOS-WORKSPACE-002-PHASE-WDOC`）；`kos.resource-ledger` 按第 2 节，`carrier_history` 第一项是 W0 PR #51（值取 7.5）；`current_phase` 与 `updated_at` 同步。
- Assignment 正文：Current Status（含 Lifecycle 与 Current Phase 镜像行）、Gates、Authorization frontier 同步；新增 Resource Ledger 节（`kos_ledger_check` 要求该节存在），位于 `## Authorization frontier` 之前，标题与 001 相同（`docs/assignments/KOS-WORKSPACE-001.md:671`）；节文本（从标题行开头到下一个以 `## ` 开头的行之前的全部字节）恰好是下面 6 行加一个空行，每行去掉 4 个前导空格，UTF-8、LF，共 293 B，sha256 `2c0b6ca8175c16f1e76d42f0d4020972a5bc3d86e2a9719b18a65968633c02a2`：

    ## Resource Ledger（proposed L-01 format, not adopted）

    本表是 envelope 台账扩展的派生视图；当前没有行。

    | res_id | kind | host | locator | owner_lane | owner | created_at | baseline | retention | release_trigger | state |
    |---|---|---|---|---|---|---|---|---|---|---|

- Assignment Gates：追加一行 W-DOC closeout 期限（第 8 节）：S1 `merged_at` + 30 天内 W1 首个工作 PR 须已打开；`AUTH-KOS-WORKSPACE-002-WDOC` 的 `expires_at` − 7 天（2026-12-24T23:59:59+08:00）前 W-DOC closeout 须已落库；否则 Executor 向 Human 报告。
- Assignment History：追加 7.5 的 W0 事实与 S1 的合并前事实。
- plan-only AUTH：按 WD-2 标为 `consumed`，只改 `ops/planning-lifecycle.md:83-86` 允许的字段，并追加一条说明。

S1 的合并后事实与 W-DOC closeout 见第 8 节。

### 7.2 执行者与硬规则

- 执行者：Grok Bot agent `工程师`（agent id `7fa7acdf-f85c-45b8-888a-b9fdf8f375c8`），在 box clone `/workspace/kw001/kw002-work/kos-agent-kit` 中工作。
- 提交身份 `DoubleShy0N <761962425@qq.com>`；不加 Co-authored-by 或其他 trailer。
- 只按路径逐个 `git add`，不用 `git add -A` 或 `git add .`；不建 worktree；不安装任何工具，只用 box 上已有的 `git`、`gh`、`python3`；不 force push；不改写已推送的提交。
- Python 一律 `python3 -B`，设 `PYTHONDONTWRITEBYTECODE=1`，`TMPDIR` 放在 `/dev/shm`；`bash tests/run.sh` 在 `/workspace` 下运行（`/dev/shm` 为 `noexec`）。
- 禁令保持：任何真实路径上的 `kos_cleanup --apply`；真实 lease 或 adapter 操作。
- GitHub 写入只限：push 本分支、开本 PR、编辑 PR 描述，以及 WD-3 规定的 squash-merge 与合并时删除远端 head 分支。

### 7.3 审阅、核对与合并

1. **实现审阅。** 两条 lane 在 S1 的 head `R` 上审阅。`R` 必须是含全部实现与记录的 head；报告写明 `R`，提交到同一 PR。打开 PR 时把 `git diff --name-status origin/main...R` 的全文冻结进 PR 描述，由两份实现审阅报告逐条确认。最终 `H` 等于冻结清单加上两份实现审阅报告：`git diff --name-status R H` 只有这两份报告的 `A`，`git diff --summary R H` 都是 `create mode 100644`。
2. **合并。** 按 `PD-KOS-WORKSPACE-002-PHASE-WDOC` 条款 `WD-3`，结构与 `PW0-M1` 相同：`H` 是合并时的最终 head；PR 打开后、合并前由一条 lane 或 Human 对最终 `H` 做一次只读核对，结果写进 PR 描述；合并命令在 clone 外以 `--repo` 运行，带 `--squash --delete-branch --match-head-commit H`；合并后按 3.4 (iv) 只读核对。
3. **合并前检查（期望事先钉定，结果原文写进 PR 描述，只读核对独立复算）。** 记号：`B` 是 WD-3 第 4 项 GET `branches/main` 得到的 `commit.sha`；`origin/main` 指 `git fetch origin` 之后的远端跟踪引用，运行时必须等于 `B`；`<as-of>` 是运行时刻（`+08:00`），不早于 `H` 的提交时刻；`RR` 是 `--records-root docs/assignments --records-root docs/product-decisions --records-root docs/authorizations`。命令都在 box clone 根目录运行，前缀 `python3 -B`。
   - scratch-root `kos_validate`（`templates/` 加 001、002 全部记录，Decision 放 `docs/decisions/`）：exit 0，`pass`，诊断恰好 `[KOS2006]`；
   - `scripts/kos_plan_check.py --lifecycle KOS-WORKSPACE-002 RR --accept-proposed --as-of <as-of>`：exit 0，诊断恰好 KOS3418 ×3，phase doc 与 plan 都为 `bound`，AUTH 链 exit 0；不加 `--accept-proposed` 时 exit 2；
   - `scripts/kos_ledger_check.py --consistency KOS-WORKSPACE-002 RR --accept-proposed --as-of <as-of>`：exit 0，诊断恰好 KOS3418 ×3；
   - `scripts/kos_ledger_check.py --closeout KOS-WORKSPACE-002 RR --accept-proposed --as-of <as-of>`，**在线**列举（box 上已认证的 `gh`，只读 GET）：exit 0，诊断恰好 KOS3418 ×3；列举结果中前缀下恰好是 #51（已在 `carrier_history`，与查询一致）与本 PR（open，不计入）；每页 raw sha256 写进 PR 描述。只读核对可以把同一批响应体作为 `--observations` 离线复算，结果必须相同；
   - `scripts/kos_plan_check.py --assignment-diff KOS-WORKSPACE-002 RR --project-root . --git-dir .git --accept-proposed --as-of <as-of> --step S1 --allowlist tests/fixtures/kos_plan_wdoc_allowlist.json --base B --head H`。allowlist 的 JSON 语义必须等于本项末尾所列；它的 S1 路径是 7.1 清单**减去** Assignment（由 W 覆盖）与 plan-only AUTH——plan-only AUTH 必须留在 allowlist 之外，由工具内建的 AUTH 生命周期字段级规则判定（列入 allowlist 会跳过这项判定）。allowlist 文件在 S1 内新建，它的 sha256 在 `R` 时写进 PR 描述，由实现审阅对照本项逐项核对。allowlist 的 `w.evidence_path` 是工具必需的字段（`kos_plan_check.py:471-472`），S1 不写这个路径；7.1 的子集核对优先于 allowlist 的放行。期望全部成立：
     - exit 1；KOS3418 恰好 3 条；
     - KOS3302 `assignment_change_out_of_bounds` 恰好 1 条，`path` 恰好是 `docs/assignments/KOS-WORKSPACE-002.md:## Resource Ledger（proposed L-01 format, not adopted）`，`message` 恰好是 `section changed, added or removed outside the allowed sections`；
     - 没有其他诊断，尤其没有 KOS3308、KOS3310 或其他 KOS3302；
     - 报告 `assignment_diff.paths` 中 `docs/authorizations/KOS-WORKSPACE-002-plan-only.md` 一项为 `status: M`、`rule: PL section 5 AUTH lifecycle transition (field-level)`；
     - `H` 上 Assignment 中以 `## Resource Ledger` 开头的行恰好 1 行（`rg -c '^## Resource Ledger'` 为 1），节文本 sha256 等于 7.1 所列；
     - `H` 上 Assignment 的全部 `^## ` 标题行没有重复，标题集合恰好等于 `B` 上的集合加上 `## Resource Ledger（proposed L-01 format, not adopted）` 一行：`git show H:docs/assignments/KOS-WORKSPACE-002.md | rg '^## ' | sort | uniq -d` 无输出；`comm -23` 与 `comm -13` 分别比较 `B`、`H` 两侧排序后的 `rg '^## '` 输出，前者为空，后者恰好是这一行。
     这一条 KOS3302 的钉定是对 N-4 的扩展：现行工具对新增节一律报 KOS3302、不看节内容，并按标题归并重复节（`scripts/kos_plan_check.py:584-592`），所以由上面三项机械核对补足（工具输出、Resource Ledger 的行数与节 sha、全部标题的唯一性与集合，三者合用）；核对者确认的是这些确定的字节；
   - `bash tests/run.sh`：全部 OK，总数等于 386 加上 PR 描述在 `R` 时写明的新增用例数；`git diff --check origin/main...H` 无输出；
   - 若 `H` 上的确切诊断列表与以上期望不同，就在实现审阅中作为条件处理，不在合并前临时改期望。
   - **参考 dry-run（Rev 7）：** 在 `014fea1d` 的导出副本与本地 scratch clone 上，按 7.1 放好全部原字节文件（WA 为 `.md.txt`；确认文件与尚未产生的报告用不含围栏的替身；处置与已有报告用原件），再模拟 S1 的记录更新（不含现行工具不认识的 `carrier_*` 键）。结果：scratch-root 校验、`--lifecycle`、`--consistency` 与 `--closeout`（现行工具，无列举）都与上述期望相同；`--assignment-diff` 的输出与全部机械核对逐项等于上述期望；`bash tests/run.sh` 386 OK，V-ARC-12 不报 KOS3419。负对照：WA 以 `.md` 放在 `docs/product-decisions/human-seen/` 时，scratch-root `kos_validate` 仍为 exit 0（scratch root 不含 human-seen），`--lifecycle`、`--consistency`、`--closeout` 与 `--assignment-diff` 都 exit 2（KOS3419）；放在 `docs/reviews/` 时三个 records-root 的检查通过，但 V-ARC-12 失败（KOS3419）；重复插入一个与原节字节相同的已有节（例如 `## Boundary`）时，工具输出与 Resource Ledger 两项都不变，只由标题唯一性核对发现（内容不同的重复节，工具会报 KOS3302）；phase doc 多 1 字节时 `--lifecycle` 报 KOS3306；AUTH 的 phase doc 绑定 `kind` 改为 `file` 时报 KOS3305；篡改 plan-only AUTH 的 `expires_at` 时 `--assignment-diff` 报 KOS3308（字段级规则）。
   - allowlist 的规定内容（JSON 语义，每行去掉 4 个前导空格）：

    {
      "version": 1,
      "w": {
        "assignment_path": "docs/assignments/KOS-WORKSPACE-002.md",
        "evidence_path": "docs/evidence/KOS-WORKSPACE-002-WDOC.md",
        "envelope_fields": [
          "updated_at",
          "current_phase",
          "extensions.kos.resource-ledger"
        ],
        "sections": [
          "## Current Status",
          "## Resource Ledger",
          "## History"
        ],
        "append_only_sections": [
          "## History"
        ],
        "append_only_paths": []
      },
      "steps": {
        "S1": {
          "authorization_ref": "AUTH-KOS-WORKSPACE-002-WDOC",
          "envelope_fields": [
            "lifecycle",
            "authorization_action",
            "authorization_refs",
            "responsibilities",
            "extensions.kos.planning"
          ],
          "sections": [
            "## Gates",
            "## Authorization frontier"
          ],
          "lifecycle": [
            [
              "acknowledged",
              "ready"
            ]
          ],
          "paths": [
            "ops/workspace-resources.md",
            "ops/planning-lifecycle.md",
            "ops/kos-2.1-operational-maturity.md",
            "ops/contract-registry.md",
            "templates/docs/plans/_phase_template.md",
            "templates/docs/assignments/_template.md",
            "schemas/kos-resource-ledger-v1.schema.json",
            "scripts/kos_ledger_check.py",
            "scripts/kos_workspace.py",
            "tests/test_kos_ledger_check.py",
            "tests/test_kos_ledger_archive.py",
            "tests/test_kos_workspace_schemas.py",
            "tests/fixtures/kos_workspace_vrows.json",
            "tests/test_kos_contract_registry.py",
            "tests/test_kos_templates_scratch.py",
            "tests/test_kos_ledger_wdoc.py",
            "tests/fixtures/kos_plan_wdoc_allowlist.json",
            "tests/fixtures/kos_ledger_wdoc_*.json",
            "CHANGELOG.md",
            "docs/design/kos-workspace-002-phase-W-DOC.md",
            "docs/product-decisions/KOS-WORKSPACE-002-phase-WDOC-approval.md",
            "docs/authorizations/KOS-WORKSPACE-002-WDOC.md",
            "docs/product-decisions/human-seen/*-KW002-WA-rev*.md.txt",
            "docs/product-decisions/human-seen/*-KW002-WDOC-CF-confirmation.md",
            "docs/product-decisions/human-seen/2026-10-16-1907-KW002-WDOC-Rev4-disposition.md",
            "docs/reviews/KOS-WORKSPACE-002-WDOC-quality.md",
            "docs/reviews/KOS-WORKSPACE-002-WDOC-architecture.md",
            "docs/reviews/KOS-WORKSPACE-002-WDOC-Rev5-quality.md",
            "docs/reviews/KOS-WORKSPACE-002-WDOC-Rev5-architecture.md",
            "docs/reviews/KOS-WORKSPACE-002-WDOC-Rev6-quality.md",
            "docs/reviews/KOS-WORKSPACE-002-WDOC-Rev6-architecture.md",
            "docs/reviews/KOS-WORKSPACE-002-WDOC-Rev7-quality.md",
            "docs/reviews/KOS-WORKSPACE-002-WDOC-Rev7-architecture.md",
            "docs/reviews/KOS-WORKSPACE-002-WDOC-S1-quality.md",
            "docs/reviews/KOS-WORKSPACE-002-WDOC-S1-architecture.md",
            "docs/reviews/KOS-WORKSPACE-002-WDOC-S1-rereview-*.md",
            "docs/reviews/KOS-WORKSPACE-002-W0-PR51-H-check-quality.md"
          ]
        }
      }
    }

4. **审阅后再改代码。** 实现审阅提出需要改代码的条件时，`R` 会变：修复后由两条 lane 对旧 `R`..新 `R` 做 diff-only 复审，报告同样落入 `docs/reviews/`，7.1 的清单相应增加，冻结清单在 PR 描述中追加更新。
5. **phase doc 本身需要改时。** 实现中如果发现本文件需要修改（例如第 4 节的列举方式不可行，或需要 7.1 之外的路径），就**停止**：这属于 `phase_doc_digest_changed`，出新 revision，重新审阅、重新确认，不在 S1 内以"fail-closed fix"消化。

### 7.4 Codex

Human 2026-10-16 15:56 +08:00 裁定：Codex 自动审阅已关闭，以节省额度。S1 与 W0 相同：合并不等待 Codex，不发 `@codex review`，PR 描述写明「未经 Codex 审阅（已关闭）」。Human 在自己账户中重新开启 Codex 不受本文件约束；重新开启之后，PR 上若自动出现 Codex 评论，就记入 PR 描述，但不构成前置条件。要把 Codex 核对重新加回 merge 条款，需要后续 revision 或 Decision，届时以已落库的 W0 R-a 处置 `docs/product-decisions/human-seen/2026-10-15-2305-KW002-W0-Ra-disposition.md:62-67`（M-3 第 3 项）为模板，并补上"PR 打开后没有出现自动审阅"时的处理路径。

### 7.5 S1 History 必须写入的事实

S1 的 Executor 按第 4 节重新查询，记下查询命令与响应体 sha256；查得的值必须等于下表，不符就停止并交 Human。W0 PR #51 的值同时写成 `carrier_history` 的第一项。

| 项 | 值 |
|---|---|
| W0 立项 PR | #51，head `kos-workspace-002/w0-founding`，base `main` `bedee83cd65dee5148d6475b5f971de183adf097`，15 个新增文件，没有修改或删除 |
| 最终 head `H` | `fc1fda111889dcd6b83e2de4ebae105882a7fc0d` |
| squash 提交 | `014fea1d7f74b9cf7125027f1327b83dd8dc14c8`，`merged_at` 2026-10-16T17:38:31+08:00；其 tree 等于 `H` 的 tree（`4cff770d300470e598e5e82078820fc2e7460e94`）；plan 与 W0 记录自此在 `main` 上可达（`ops/planning-lifecycle.md:45-46`） |
| CI | run `38880710541`，`tests (3.10)` 与 `tests (3.12)` 都为 success（check runs） |
| head 分支删除 | `refs/heads/kos-workspace-002/w0-founding` 返回 404；`head_ref_deleted` 2026-10-16T17:38:34+08:00；仓库 activity branch-deletion 2026-10-16T17:38:33+08:00，`before` 等于 `H` |
| Human 确认 | 2026-10-16 17:22 +08:00；确认文件 `docs/product-decisions/human-seen/2026-10-16-1615-KW002-CF-confirmation.md`，8278 B，sha256 `5b88c712b45e2151657c8bed57ed3693cdc7eb364a0683102a3968f43bb016e1`；原话文件（box-only）`2026-10-16-1615-KW002-CF-sentence.txt`，1588 B，sha256 `c91f21b18843ebf55c513586658c720be06c29fca1e6d0c741771c25ef8a8709` |
| `H` 只读核对（`PW0-M1` 第 3 项） | Quality lane 报告，结论 Pass，16712 B，sha256 `166e3df483da649cb93f160697d2ba7a9fc772c3ba358a90d514f82c399c37fa`；按原字节落为 `docs/reviews/KOS-WORKSPACE-002-W0-PR51-H-check-quality.md` |
| 草案 tar（box-only，供对照 W0 各轮行号） | Rev 1 `KW002-W0-WDOC-drafts.tar` 61440 B `944d595cd8e9afc1512aa1035db714e6a8a5f4937219c9adff2ef14381819195`；Rev 2 `KW002-W0-Rev2-drafts.tar` 81920 B `e4a1509854d31b3cf085cea00106c9eb410437478656d8e708e1766f78b1696c`；Rev 3 `KW002-W0-Rev3-drafts.tar` 92160 B `97520f7da0b53a0b38d97c8f15f064fbb3bc7e62caad6da577d976fceb2fa676` |
| AUTH 消费 | `AUTH-KOS-WORKSPACE-002-PLAN` 在 S1 内标为 `consumed`（WD-2） |
| W-DOC Rev 4 处置 | `2026-10-16-1907-KW002-WDOC-Rev4-disposition.md`，21683 B，sha256 `796ab395795f9a14cdfb707c0227eed25ae319b6b2b4c562d30699d4bbfe97ac`；Human 2026-10-16 19:13 +08:00 逐字确认「全部按默认（N-1..N-21）」；按原字节落入 `docs/product-decisions/human-seen/`。这是起草方补充（W0 R-a 处置的先例），不在 N-4、N-16 字面之内；确认文件的 sha 表列出这一行 |

## 8. Entry / Exit / closeout

- **Entry：** W0 已合并（满足）；本 phase doc 经两条只读 lane 正式审阅与差异核对；`PD-KOS-WORKSPACE-002-PHASE-WDOC` 为 `accepted`；`AUTH-KOS-WORKSPACE-002-WDOC` 已签发并绑定本文件的 digest。
- **Exit：** 在 S1 合并时判定：S1 已合并，WD-3 第 8 项的合并后只读核对全部符合（或按 3.4 (iv) 记为"事后 SHA 不可验证"并经 Human 处置）；`H` 上 hosted CI 与 `bash tests/run.sh` 都绿；V-WDOC-1..19 通过；两条实现审阅 lane 为 Pass 或 Pass with conditions 且条件已处置。
- **W-DOC closeout：**
  - 由 W1 的第一个工作 PR 承载，并且**作为该 PR 最早的提交，先于任何 W1 实现提交**。W1 的 phase Decision 按 plan:8 也随这个 PR 落库，所以 W1 的 Entry（"W-DOC closeout"）在同一 PR 内先行满足；W1 的 phase doc 要写明这一顺序。
  - 内容：S1 的合并后事实（写成 `carrier_history` 的一项并在 History 叙述，附查询命令与 raw sha256）；`AUTH-KOS-WORKSPACE-002-WDOC` 的消费；Exit 证据；区间核对结果。
  - **区间核对：** 在载体 PR 合并前，只读核对从 S1 的 `merged_at` 到载体 PR 的最终 `H` 之间，`main` 上没有新增独立写回或记录 PR，以第 4 节的分页列举为准；也可用 `gh pr list --repo shchnk1103/kos-agent-kit --base main --state merged --search "merged:>=<S1 merged_at>" -L 1000 --json number,headRefName,mergedAt`，并核对返回条数小于 1000（否则改用分页列举）。这是 plan:17 Exit"之后没有新增独立写回 PR"在本阶段的核对方式，不改 plan 的 Exit、scope 或阶段顺序。
  - **兜底：** W1 被拒或停止时，W-DOC closeout 随例外名单第 2 类（拒绝或停止 W1 的 Decision 原字节）落库；002 整体收尾时随第 1 类落库。
  - **期限：** S1 合并后 30 天内 W1 首个工作 PR 仍未打开，或距 `AUTH-KOS-WORKSPACE-002-WDOC` 的 `expires_at` 不足 7 天而 W-DOC closeout 仍未落库时，Executor 向 Human 报告，由 Human 选择按兜底的第 2 类落库，或另行裁定。S1 把这两个期限写进 Assignment Gates（7.1），以免更换 Executor 会话后遗失。

## 9. 风险

| 风险 | 缓解 |
|---|---|
| 审计轨迹从仓库移到平台，平台不可用时查不到 | 列举与查询失败一律退出 2（fail-closed）；closeout 必须定稿到 `carrier_history` 并记录 raw sha256；仓库转移或平台失效属于 Revalidation Trigger |
| 未登记的承载 PR 被 closeout 漏掉 | 第 4 节按前缀列举，`--closeout` 要求每个已合并承载 PR 在 `carrier_history` 中有一项（V-WDOC-14、15） |
| 合并时删除跳过了谓词 3–5 | 由 3.4 的 (i)–(v) 共同替代：客户端按名删除并在合并后由 activity `before` 复核、`--match-head-commit`、合并前确认默认分支 tip 是 `H` 的祖先、合并前后只读核对（含 tree 相等）、`merge_authorization_ref` 解析为 accepted 条款；不以分支保护为依据（本仓库未受保护）；`t1-t5` 不受影响 |
| 两套规则并存，容易混淆 | `carrier_rules` 写在 envelope 里，按记录生效；V-WDOC-1、10 做逐字节回归 |
| 未登记的例外分支泄漏 | 合并时删除，加上 `--discover-prefix` 发现；`branch_lingering` |
| open PR 的 head 被误报为未登记，或未核对的 ref 被当成良性 | `w-doc-1` 下 `--discover-prefix` 结合 PR 查询，只认"恰好 1 条且 sha 相等"（第 5 节，V-WDOC-13） |
| 改了既有测试 V-ARC-12 | 在 AUTH scope 中点名；独立解析 envelope；子集守卫；保留 depth-1 断言（第 5 节，V-WDOC-9） |
| 含 envelope 的原字节文件被当作记录读取 | 7.1 的落点规则（WA 以 `.md.txt` 落库）；WD-3 第 5 项的围栏计数；参考 dry-run 把全部原字节文件放在最终路径（7.3） |

## 10. W0 阶段观察的处理

- **W0Rb-04（已处理）：** V-WDOC-12 与"`--discover-prefix` 的行为不变"的矛盾：现行 `scripts/kos_ledger_check.py:318-388` 会把前缀下任何存在而未登记的 ref 报为 `resource_unregistered`，包括 open PR 的 head。Rev 4 选择让 `w-doc-1` 下的 `--discover-prefix` 结合 PR 查询（第 5 节），改写 V-WDOC-12，新增 V-WDOC-13。另一选项（保持工具不变、改写 V-WDOC-12 的期望）留给正式审阅比较。
- **W0Rb-05（已处理）：** 3.4 (i) 不再称为平台的原子语义：gh 2.46.0 在合并成功之后按分支名另发 DELETE，并吞掉 422。合并后由 activity 中该次删除的 `before` 等于 `H` 复核，方式参照 `ops/workspace-resources.md:218-220`，见 3.4 (iv)。
- **W0PR51-Q-01、-02、-04：** 写入 WD-3：CI 只看 check runs，不看 combined status；`H` 一律指最终 head；合并前再 GET 一次 base sha 并确认 `H` 以它为祖先。具体做法以 WD-3 第 2 项（全部 check runs）与第 4 项（`B` 取自 `branches/main`）为准。
- **W0R3-Q-05：** 机械核对约束的是文件内容，不约束提交信息；squash 的提交信息在合并时生成，不影响落库内容。
- **W-DOC Rev 4 正式审阅（Quality WDOC-Q-01..11、Info-1..5；Architecture WDOC-A-01..12）：** 按处置 N-1..N-21 处理（处置文件见 7.5）。主要落点：N-1 → 第 2、4、5 节，V-WDOC-2/3/14/15；N-2 → 第 8 节；N-3 → 3.7、V-WDOC-10；N-4 → 7.1、7.3；N-5 → 第 5 节、V-WDOC-13；N-6、N-8 → 3.4；N-9 → 第 2 节、7.1；N-10 → 第 5 节、V-WDOC-9；N-11、N-15 → 7.3；N-12、N-13、N-17 → 第 6 节；N-14 → 第 2 节；N-16 → 7.1；N-18 → 第 4 节；N-19 → 7.4。N-20、N-21 按处置接受。
- **Rev 5 差异核对（Architecture WDOC5-A-01..09；Quality WDOC5-Q-01..07）：** A-01/Q-01 → 7.1 落点规则、7.3 参考 dry-run、第 9 节；A-02、Q-02、Q-03、Q-06 → 7.3 第 3 项；A-03 → 第 2、5 节、V-WDOC-11；A-04 → 第 4 节截止规则、V-WDOC-19；A-05 → 7.3 `--closeout`、第 8 节；A-06 → 3.5、第 5 节、V-WDOC-3；A-07 → 第 8 节期限；A-08、Q-05 → V-WDOC-18、第 5 节 registry 行、本节上条；Q-04 → 7.1 human-seen 行；Q-07 → WA。
- **自我更正（A-09 与 Quality §8）：** 两条 lane 都说明，Rev 4 正式审阅的 dry-run 没有把 WA 原字节放在落库路径，因此漏掉了 A-01/Q-01；起草方 Rev 4、Rev 5 的 dry-run 也是这样。Rev 4 报告（QW、AW）的 sha 已写进确认原话，保持不变，更正以 Rev 5 差异核对报告为准。另记一处：Quality 报告称把 WA 移到 `docs/reviews/` 后全部通过，Rev 6 实测 V-ARC-12 的 `--records-root docs` 仍会读到它（KOS3419），所以 Rev 6 改用 `.md.txt`。
- **Rev 6 差异核对（Architecture WDOC6-A-01..06；Quality WDOC6-Q-01..06）：** A-01 → 7.3 标题唯一性与集合核对；A-02 → 3.7 例外 PR 的前缀要求、第 4 节终止项绑定到 closeout PR 本身、V-WDOC-19 (e)(f)；A-03 → 第 4 节判定分层（schema 只管键形，其余由 `--closeout` 判定，token `ledger_drift`）、第 5 节 schema 与 evaluator 行、V-WDOC-19；A-04 → 7.1 落点规则只约束新落库的文件；A-05 → 7.1 行号；A-06 → 7.3 `evidence_path` 说明；Q-02 → 7.1 围栏计数命令；Q-03 → 7.3 参考 dry-run 负对照措辞；Q-04 → V-WDOC-11；Q-05 → 7.1 Gates 行、第 8 节。Q-06 与 Architecture 的 C6-1（Rev 6 变更清单与 tar 缺失）不改本文件，见下条。
- **Rev 6 变更清单与 tar 丢失：** box 约在 2026-10-16 19:47 +08:00 重启，Rev 5 → Rev 6 变更清单（`2026-10-16-1947-KW002-WDWA-rev6-changes.md`，10607 B，sha256 `5ae9f632bb8733905a26972d6b651d6341032aec39c2290652919ded71769877`）与 `KW002-WDOC-Rev6-drafts.tar`（92160 B，sha256 `368423f37883610fba3b4d6c3d06d0102fa8eb1ac578bc79660933a6d214fbfb`）因此丢失，没有按原名重建；Rev 7 另出 Rev 6 → Rev 7 与 Rev 5 → Rev 7 两份变更清单。两者都是 box-only 文件，不在 7.1 中。
- **Quality 自我更正（WDOC6-Q-01）：** Quality Rev 5 报告中"WA 移到 `docs/reviews/` 后全部通过"的说法作废（当时在删除了 WA 的树上测得）。该报告按原字节落库，其 sha 已写进确认原话，保持不变，更正以 Quality Rev 6 报告为准。

## 11. 修订记录

- Rev 1–3：方向输入下的草案（文件内标题当时写作 Rev 0、Rev 1、Rev 2）。Rev 2 按 W0 R-a 处置 M-10、M-11、M-20 修订；Rev 3 按 Human 2026-10-16 15:56 的 Codex 裁定修订，并记下 W0Rb-04/05。原字节在 7.5 所列的 tar 中。
- Rev 4：`AUTH-KOS-WORKSPACE-002-PLAN` 下的第一份授权起草，送 W-DOC 正式审阅。基线改为 `014fea1d`；处理 W0Rb-04/05、W0R3-Q-02、W0Rc-01/04/05；第 7 节改写为 S1 的内容、执行规则、合并、Codex 与 W0 事实。
- Rev 5：按 W-DOC Rev 4 处置 N-1..N-21（sha256 `796ab395795f9a14cdfb707c0227eed25ae319b6b2b4c562d30699d4bbfe97ac`，Human 2026-10-16 19:13 +08:00 逐字确认）修订：承载 PR 的列举与 `carrier_history` 定稿；Exit 与 W-DOC closeout 的时序；精确路径清单与 `--assignment-diff`；`--discover-prefix` 的 fail-closed 情形；合并条款的 CI、祖先与 activity 处理；V-WDOC 扩到 18 项。
- Rev 6：同一处置之下，按 Rev 5 差异核对修订：WA 原字节以 `.md.txt` 落库并规定原字节落点；`--assignment-diff` 的完整命令、allowlist 与逐项钉定（把 plan-only AUTH 留在 allowlist 之外）；`carrier_prefix` 在 `w-doc-1` 下必填；closeout 终止项与截止；`--closeout` 在线或离线输入；区间核对 `-L 1000`；T2 以（PR 号，分支名）为键；W1 停滞期限；V-WDOC 扩到 19 项。
- Rev 7：同一处置之下，按 Rev 6 差异核对修订：`--assignment-diff` 增加全部标题的唯一性与集合核对；终止项简化为两层判定（schema 只管键形，数量、位置、生命周期与绑定到 closeout PR 本身由 `--closeout` 判定），例外 PR 的 head 在 `carrier_prefix` 之下；围栏计数改为 `--include-zero` 加显式路径，并加 `find` 核对；落点规则只约束新落库的文件；期限写进 Assignment Gates；V-WDOC-11、19 的用例补齐；reviews 增至 11 项。
