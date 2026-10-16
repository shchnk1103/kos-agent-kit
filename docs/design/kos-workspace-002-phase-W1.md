# W1 phase doc：KOS-WORKSPACE-002 — 只读盘点（Rev 2）

**性质：** 本文件按原字节落库为 `docs/design/kos-workspace-002-phase-W1.md`。它由 `PD-KOS-WORKSPACE-002-PHASE-W1`（条款 W1-1）按 sha256 与 git blob 批准，并由 `AUTH-KOS-WORKSPACE-002-W1` 绑定同一 digest 后生效；在此之前只是草案。本文件不写自身的 sha，也不写 WA 的文件名或 sha。起草是在 Human 2026-10-16 21:49 +08:00 的方向输入下进行的，与 W-DOC Rev 1–3 相同，不属于授权起草：plan-only AUTH 已经消费，`AUTH-KOS-WORKSPACE-002-WDOC` 只覆盖 S1。Rev 2 按 Human 2026-10-16 22:19 +08:00 逐字确认的 Rev 1 处置稿（P-1..P-8 全部按默认）修订；该确认只授权起草 Rev 2 与两条 lane 的差异核对（P-8）。

**基线：** `main` `74e5035fcc8bacc54079d391b81323b869bcf70a`（W-DOC S1 PR #52 的 squash 提交）。行号都按此基线复核。下文"同 WD §x"指 `docs/design/kos-workspace-002-phase-W-DOC.md` 的对应节，规则原样沿用，不在此重抄。

## 1. 目标与非目标

- **目标（plan W1 行）：** 新增一个只读盘点工具。在 Kit box 上运行一次，报告落库。报告内容：worktree（含 prunable）、本地与远端分支对照全部台账、task root / provider root / 临时目录扫描、尺寸，以及派生 eligibility 列。另外把 box clone 登记为 002 台账的第一行（plan「Expected resources」）。
- **非目标：** 任何删除、移动、`git worktree prune`、`git gc` 或 `kos_cleanup --apply`；登记 box clone 之外的任何资源（未登记的只报告，Q8）；判定规则本身的修订（W3）；Profile `workspace_roots`（W2）。两项禁令保持。W1 **零删除**，唯一例外是第 8 节合并条款对本 PR head 分支的合并时删除。

## 2. W-DOC closeout（本 PR 的第一个提交）

按 WD-4 与 WD §8：这个提交先于任何 W1 提交，也先于 W1 Decision 落库。Executor 按 WD §4 重新查询，查得值必须等于下表，不符就停止并交 Human。查询命令与响应体 raw sha256 写进 History。

| 项 | 值（2026-10-16 21:50 +08:00 只读 GET） |
|---|---|
| PR | #52，head `kos-workspace-002/wdoc-s1`，base `main` `014fea1d7f74b9cf7125027f1327b83dd8dc14c8`，2 个提交，37 个文件 |
| 最终 head `H` | `ede982122f9eb279b39701a7a01bbdc1322f2024`（父提交为上一 head `R` `c8a6c6a6ea120e3c375ca2679c9b65caf47b7aaf`） |
| squash 提交 | `74e5035fcc8bacc54079d391b81323b869bcf70a`，`merged_at` 2026-10-16T21:42:20+08:00；tree `2a39a7a6228b7b0de7f4058708e44fcbd7cc3a01` 与 `H` 的 tree 相同 |
| CI（`H`） | run `38908592500`：attempt 1 中 `tests (3.10)` job `116998376008` failure（21:33:11 +08:00，WDOCS1H-Q-01）；Human 21:36 授权重跑一次，attempt 2 中 `tests (3.10)` job `117000563450` success；`tests (3.12)` job `117000565881` success；GitGuardian success |
| CI（合并后） | push run `38909918409` success（`tests (3.10)` `117002856606`，`tests (3.12)` `117002854860`） |
| head 分支删除 | `branches/kos-workspace-002%2Fwdoc-s1` 返回 404；activity `46721827176` branch_deletion 21:42:21，`before` 等于 `H`；`head_ref_deleted` 21:42:22 |
| raw sha256 | pull `42f9385b883cbac436fcb1629e91376deaa258a4b5231b6f78d28938d82fd149`、events `0e8b45ae19578c6044084d3d04c10c70ebad2bcd20a9ca5fb7f62121deb0cf80`、activity `8f28710357f36326fe80a363a2c1294f959727bd2dccf5b0562f5c6c7671e63e`（与 `kos_ledger_check --derive-merged` 的结果相同）。pull 响应体会随 PR 元数据变化（WDOCS1-Q-04），所以只记录，不比较 |

提交内容：
- `carrier_history` 追加第二项（#52，WD §4 的 8 个键，时刻写 `+08:00`）。
- `AUTH-KOS-WORKSPACE-002-WDOC` 标为 `consumed`：只改 `ops/planning-lifecycle.md` §五允许的字段，并追加一条说明。
- Gates 中的 W-DOC 期限行标为"已满足"。
- History 追加一条，含以下内容：
  - S1 合并后事实（上表）；
  - Human 原话的来源：box 上的附件 `2026-10-16-2203-KW002-Human-quotes-2130-2136.md`（451 B，sha256 `6b659eb1be26c56113c9ba53516cd977a3c1ab73fdc4fc075ff13513543125bd`），本提交按原字节落为 `docs/product-decisions/human-seen/2026-10-16-2203-KW002-Human-quotes-2130-2136.md`；History 中的 21:30、21:36 两条原话逐字取自该文件；
  - Human 2026-10-16 21:30 +08:00 接受的 S1 实现审阅 findings，原话逐字：Architecture 报告（sha256 `51cf16d1b1b821445cb37e4f96678f5cf54920b67860dd2cd43c915f80d4e1e0`）的 WDOCS1-A-01..07 与偏差 2–7 的裁定，Quality 报告（`d4599e6eee701717668b5dc384cbf6c740be5647def605b9028ff4c6da9b14fc`）的 WDOCS1-Q-01..07 与偏差 1–9；
  - C-1、C-2 的定义：21:30 原话只写编号"接受 C-1、C-2"；定义不是 Human 原话，是 Human 当时看到的 Architecture 报告文本（`docs/reviews/KOS-WORKSPACE-002-WDOC-S1-architecture.md:33-34`，sha 同上），History 引用该处并抄录如下；
  - 条件 C-1：在 `platform_query` 加入 `EVIDENCE_METHODS` 与 schema 枚举之前（或改用现有方法改写 ops 文本之前），`w-doc-1` 下的 merge 授权不选「保留」head 分支；
  - 条件 C-2：WDOCS1-A-01..07 与该报告第 8 节对偏差 2–7 的裁定写入 S1 之后第一个记录位置的 History（即本条），不为此单独开 PR；
  - 最终 `H` 核对（Quality，Pass，`W-DOC-S1-finalH-check-quality.md`，sha256 `53f5cc024093a6d6fd6bc4bcb4a4120b9d071cbe7b7ea877cd7fec41c36e1d51`）与 WDOCS1H-Q-01（Low）；
  - Human 21:36 的重跑授权，原话逐字；
  - WD §8 的区间核对结果。
- 最终 `H` 核对报告按原字节落为 `docs/reviews/KOS-WORKSPACE-002-WDOC-S1-finalH-check-quality.md`（第 10 节 Q1）。

**A-03 / WDOCS1-Q-01 不阻塞本提交（已核实）。** 缺陷在 `scripts/kos_ledger_check.py:1678`：`entries` 以 `pr` 为键建表，只有**同一 `pr`** 出现两项时才吞掉前一项。#52 与 #51 的 `pr` 不同，不触发。实测：在基线的 scratch clone 中追加 #52 一项后，在线 `--closeout` exit 0，两项都是 `match`；`--consistency` exit 0，诊断只有 KOS3418 ×3。W1 不修复（第 10 节 Q2），由 6.4 的 `pr` 唯一性核对兜住。

**区间核对：** 同 WD §8，区间从 #52 的 `merged_at` 到本 PR 的最终 `H`。

## 3. 盘点工具 `scripts/kos_inventory.py`

**命令：** `kos_inventory.py KOS-WORKSPACE-002 RR --accept-proposed --as-of <t> --git-dir <d>… --task-root <p> [--provider-root <p>…] --tmp-root <p>… --scan-root <p>… --name-only-root <p>… [--repository <o>/<r>] [--observations <f>] [--max-entries N]`。记号 `RR` 同 WD 7.3，用于读取全部 Assignment 的台账（001 与 002），经共享加载器读取。台账为 `1.0-proposed`，所以 `--accept-proposed` 必带：输出带 `tool_result`（同其他工具），其中 `non_authoritative: true`，诊断恰好 KOS3418 ×3（002 的三个 proposed 扩展，与 `--consistency` 相同）；不带时 exit 2（KOS3402 ×3，共享加载器的行为，实测）。输出是确定性 JSON，写到 stdout：键排序；除 `observed_at` 外，两次运行的结果逐字节相同。退出码：0 表示报告完整（单项错误写在条目中）；2 表示托管平台观测失败（`hosting_observation_unavailable`，KOS3526，不输出部分结果），或记录不可读；64 表示用法错误。不新增 token。`--max-entries` 缺省为 200000。

**权威边界：** 盘点报告是 non-authoritative 的派生视图，不是 reconcile 报告，不满足 reconcile、closeout 或 cleanup 的任何门，也不作为任何门的输入。W2 加入 Profile `workspace_roots` 后，各 `--*-root` 改读 Profile（过渡期双读）；W3 的统一 dry-run 吸收或替换 eligibility 列，不并存两个编排器。

**报告各节：**
1. `worktrees`：对每个 `--git-dir` 运行 `git worktree list --porcelain`，原样保留 `prunable` 与 `locked` 及其原因。
2. `local_branches`：`for-each-ref refs/heads`，给出 sha，以及是否是某个 open 或已合并承载 PR 的 head。承载 PR 的列举以 import 复用 `kos_ledger_check` 的 `enumerate_carriers` 与 `CarrierSource`（WD §4），不重写。
3. `remote_branches`：分页 GET `branches`，raw sha256 同 WD §4；离线时用 `--observations`。逐条对照全部台账的 `kind: branch` 行、002 的 `carrier_history`、open PR 的 head，分类如下。盘点只给分类，不输出右列的 token：

   | 分类 | 现有词汇中的对应 |
   |---|---|
   | `registered`（带 `assignment`/`res_id`/`state`） | reconcile 中已登记行（`drift` 为 `none` 或 `absent`） |
   | `open_pr_head` | reconcile 的 `open_pr_head`（KOS3127） |
   | `carrier_merged_not_deleted` | 与 T2 的 `branch_lingering`（KOS3126）同指，但不带 24 小时窗口 |
   | `default` | 默认分支，不是台账资源，reconcile 不列 |
   | `unregistered` | reconcile 的 `drift: unregistered` / `resource_unregistered`（KOS3115） |
4. `roots`（深度 1）：
   - `--task-root`、`--provider-root`、`--scan-root` 下的条目给出类型、`uid`、`mtime`；`attribution: task` 的条目再给出 `lstat` 递归尺寸；`report_only` 条目只记它自身的 `lstat`，尺寸记 `not_measured`，不递归、不列它的目录项；
   - `--tmp-root` 先按 realpath 去重；其下的 `report_only` 条目只给数量与自身 `lstat` 尺寸的总和，不列名称；
   - `--name-only-root` 只列深度 1 的名称，不取元数据。
5. `eligibility`（派生，non-authoritative）：
   - 未登记：`not_eligible:unregistered`；
   - 002 的已登记路径类行：`kos_cleanup.py` 的 dry-run 结论。只以 `KOS-WORKSPACE-002` 调用一次：`sys.executable -B scripts/kos_cleanup.py KOS-WORKSPACE-002 --task-root <本次 --task-root> RR --accept-proposed --as-of <t> --host <hostname>`，环境去掉全部 `GIT_*` 并设 `PYTHONDONTWRITEBYTECODE=1`；argv 中**永不**含 `--apply`。子进程 exit 0 与 1 都是正常结论（1 表示有项停止），原样记录各项 token；exit 2 时该列记 `error`，盘点自身 exit 不变。实测（scratch）：RES-1 为 `keep`，结论为 `keep_row`（KOS3506），dry-run 在此停止，不对 clone 运行探测；task root 不存在时另有 `tool_unavailable`（KOS3517），exit 1；两种情形 clone 的快照（含 ctime）前后相同；
   - 其他 Assignment 的已登记行：`not_assessed:other_assignment`，不对它们调用 `kos_cleanup`；
   - 分支：`not_assessed`（留给 W3）。

**只读规则（同时是测试对象）：**
- 工具自身的 git 命令一律写成 `git --no-optional-locks -c gc.auto=0 -c core.fsmonitor=false -c trace2.normalTarget=0 -c trace2.perfTarget=0 -c trace2.eventTarget=0 -C <d> <子命令>`（选项在子命令之前；放在子命令之后时 git 报错退出，实测）；子命令只有 `worktree list --porcelain`、`for-each-ref`、`rev-parse`；不跑 `prune`、`gc`、`fetch`、`status`。环境去掉全部 `GIT_*`（同 `kos_ledger_check.scrubbed_environment`），并设 `GIT_CONFIG_NOSYSTEM=1`；GET 经 `gh` 时设 `GH_NO_UPDATE_NOTIFIER=1`；工具启动时 `sys.dont_write_bytecode = True`。这些规则约束工具自身；`kos_cleanup` 子进程受其 dry-run 契约约束，并由 V-W1-1 的快照与审计覆盖。
- 尺寸只用 `lstat` 遍历：不跟随 symlink，不跨 `st_dev`，不打开文件；超过 `--max-entries` 时记 `size_partial: true`。
- 无权限的条目记 `error`，不中断运行。
- 工具不写任何文件，不创建临时文件。"不写"不含内核对目录 atime 的更新。

**共享 box：** box 由多个 agent 共用。
- 只有 002 已登记行的 locator 与 002 的 task root 下的路径标为 `attribution: task`；其他 Assignment 的已登记行分类为 `registered`（带 `assignment`），但按 `report_only` 处理；其余一律标为 `attribution: report_only`。
- `report_only` 条目只给路径名与元数据：不读内容，不在其中运行 git，报告不对它们提出任何动作建议。
- 报告的 summary 注明："非本任务的路径只报告；处理需由 Human 另行决定。"

## 4. 登记

- 只登记一行 `RES-1`。envelope 中的行（`created_at` 以外逐字照写）：
  `{"res_id": "RES-1", "kind": "clone", "host": "grok-bot-vm-405893368", "locator": "/workspace/kw001/kw002-work/kos-agent-kit", "owner_lane": "KOS-WORKSPACE-002/executor", "owner": "KOS-WORKSPACE-002/executor", "created_at": "<created_at>", "created_at_source": "executor_clock", "baseline": "74e5035fcc8bacc54079d391b81323b869bcf70a", "retention": {"class": "keep", "owner": "KOS-WORKSPACE-002/executor", "reason": "KOS-WORKSPACE-002 box clone used by the executor for every work PR; terminal path at the KOS-WORKSPACE-002 closeout per W1 phase doc section 4", "review_by": "2026-12-31T23:59:59+08:00"}, "release_trigger": "assignment_close", "state": "live"}`
- 取值规则：`host` 必须等于 `hostname` 的实际输出，`locator` 必须等于该 clone 的 realpath，不等就停止交 Human；`<created_at>` 取该 clone `logs/HEAD` 第一条的时刻，换算为 `+08:00`，格式 `YYYY-MM-DDTHH:MM:SS+08:00`；`baseline` 是 S1 开分支时的 `B`，不等于上列全长 sha 就停止交 Human。`owner_lane` 与 `owner` 以 `KOS-WORKSPACE-002/` 开头，否则 `kos_cleanup` 报 `other_task`（KOS3110）。
- Resource Ledger 节（从标题行到下一个 `## ` 行之前）的新文本固定如下，只替换 `<created_at>`；替换后为 634 B（实测），节 sha256 在 `R` 时写进 PR 描述：

  ```text
  ## Resource Ledger（proposed L-01 format, not adopted）

  本表是 envelope 台账扩展的派生视图；省略的列：`created_at_source`（值见 envelope）。`retention` 列是 `retention.class` 的投影。

  | res_id | kind | host | locator | owner_lane | owner | created_at | baseline | retention | release_trigger | state |
  |---|---|---|---|---|---|---|---|---|---|---|
  | RES-1 | clone | grok-bot-vm-405893368 | `/workspace/kw001/kw002-work/kos-agent-kit` | KOS-WORKSPACE-002/executor | KOS-WORKSPACE-002/executor | <created_at> | `74e5035fcc8bacc54079d391b81323b869bcf70a` | keep | assignment_close | live |

  ```

  （上框各行去掉两个空格的缩进即为节文本，最后一行是空行。）
- **终态路径：** `keep` 行在 closeout 门中不算终态（`scripts/kos_ledger_check.py:215-218`），`kos_cleanup` 也不处理它（`keep_row`）。`release_trigger: assignment_close` 表示在 002 closeout 时处理：届时 Human 选择移交（`transferred`，`receiver` 为 Human Product Owner DoubleShy0N，默认），或由 Human 手工删除后以 `released` 加 `release_evidence` 收尾；W1 不选。
- **常设钉定：** 自本 PR 起，到 002 closeout 写入终态为止，每个工作 PR 合并前的 `--closeout` 都是 exit 1，除 KOS3418 ×3 外恰好 1 条 KOS3101（`$.rows[RES-1]`，`state 'live' does not satisfy the closeout gate`，实测）；多出或缺少任何诊断都停止。
- 本 PR 及以后工作 PR 的 head 分支不登记（同 WD §2、3.4）。clone 内的本地分支（`kos-workspace-002/wdoc-s1` 等）只报告。

## 5. 测试（V-W1-*，`tests/test_kos_inventory.py`）

V-ID 登记在 `tests/fixtures/kos_workspace_vrows.json` 的新键 `w1_steps.S1`（V-W1-1..10），与 `steps`（V-COV-1 钉为 60 个 R2 V-ID）和 `wdoc_steps` 分开；`tests/test_kos_inventory.py` 对它应用 V-COV-1 的引用规则（V-ID 语法、无重复、至少被一个测试 docstring 引用），并断言它与 `steps`、`wdoc_steps` 不相交。

worktree fixture 不运行 `git worktree add`（AUTH exclusions 的 `worktree` 保持）：在测试临时目录中手工构造 `.git/worktrees/<name>/`（`gitdir`、`HEAD`、`commondir`）与 linked 工作树中的 `.git` 文件；prunable 用 `gitdir` 指向不存在路径的管理目录；locked 加 `locked` 文件。由真实的 `git worktree list --porcelain` 读取（实测 git 2.47.3：linked、`locked <原因>`、`prunable gitdir file points to non-existent location` 都按原样列出）。

| ID | 场景 | 期望 |
|---|---|---|
| V-W1-1 | **树不变**：fixture 含 git 仓库、bare origin、linked worktree、prunable worktree、本地分支、task / provider / tmp / scan root、指向外部的 symlink、无权限目录；运行前后对全部路径（含 `.git` 内的 index、refs、logs、packed-refs、`worktrees/*`）记录 `(relpath, mode, size, mtime_ns, ctime_ns, ino, link target, 文件 sha256)`。做法：(1) 取"前"快照之前，把 fixture 全部路径的时间戳 `os.utime` 到固定的过去时刻，并等待超过时间戳粒度（box 实测 4 ms，取 ≥ 50 ms）；(2) symlink 的外部目标放在另一个也取快照的目录；(3) 断言测试以非 root 运行（euid 为 0 时无权限目录用例跳过并标明）；(4) 进程内用 `sys.addaudithook` 拦截以写方式的 `open`、`os.mkdir`、`os.remove`、`os.rename`、`os.chmod`、`os.utime`、`tempfile` 等事件，并记录全部子进程 argv | 前后快照完全相等；没有写事件；子进程 argv 只有第 3 节所列的 git 子命令与不含 `--apply` 的 `kos_cleanup` dry-run；prunable worktree 仍在 `git worktree list` 中 |
| V-W1-2 | prunable 与 locked worktree | 原样报告并给出原因 |
| V-W1-3 | 远端分支五类（001 的已登记行、合并后未删的承载 head、open PR head、默认分支、未登记），离线 `--observations` | 分类正确 |
| V-W1-4 | 分页 GET 的任一页失败 | exit 2，`hosting_observation_unavailable`，不输出部分报告 |
| V-W1-5 | symlink、跨设备、超过 `--max-entries` | 不跟随、不跨越；`size_partial: true` |
| V-W1-6 | 无权限目录 | 条目带 `error`，exit 0 |
| V-W1-7 | eligibility | 未登记为 `not_eligible:unregistered`；002 的 ephemeral 行为 dry-run 结论；002 的 keep 行为 `keep_row`；task root 缺失时记下 `tool_unavailable`；其他 Assignment 的行为 `not_assessed:other_assignment` 且不调用 `kos_cleanup`；拦截 `subprocess`，argv 按白名单核对（只有第 3 节的 git 子命令与 `kos_cleanup` dry-run，永不含 `--apply`） |
| V-W1-8 | 确定性 | 同一输入运行两次，除 `observed_at` 外逐字节相同 |
| V-W1-9 | 不写文件 | 运行前后 `TMPDIR` 与 cwd 的内容都不变（包含在 V-W1-1 的快照中） |
| V-W1-10 | `report_only` 不触碰 | 审计 hook 与 `subprocess` 拦截下：`report_only` 路径没有读取内容的 `open`、没有在其中运行 git、没有递归列目录；tmp root 下的 `report_only` 名称不出现在输出中；`--name-only-root` 只列名称 |

`bash tests/run.sh` 全绿；既有测试只改第 10 节 Q3 的 `tests/test_kos_cleanup.py`。

## 6. S1：唯一的工作 PR

### 6.1 路径清单（AUTH `scope` 以此为准）

- **新增：**
  - `docs/design/kos-workspace-002-phase-W1.md`
  - `docs/product-decisions/KOS-WORKSPACE-002-phase-W1-approval.md`
  - `docs/authorizations/KOS-WORKSPACE-002-W1.md`
  - `scripts/kos_inventory.py`
  - `tests/test_kos_inventory.py`
  - `tests/fixtures/kos_plan_w1_allowlist.json`
  - `docs/evidence/KOS-WORKSPACE-002-W1-inventory.md`
- **修改：**
  - `docs/assignments/KOS-WORKSPACE-002.md`
  - `docs/authorizations/KOS-WORKSPACE-002-WDOC.md`（只按第 2 节标为 consumed）
  - `tests/fixtures/kos_workspace_vrows.json`
  - `CHANGELOG.md`（Unreleased）
  - `tests/test_kos_contract_registry.py`、`ops/contract-registry.md`（仅在注册新 CLI 必须时）
  - 第 10 节 Q3 的修复：`tests/test_kos_cleanup.py`
- **原字节文件：**
  - `docs/product-decisions/human-seen/`：WA（`.md.txt`，同 WD 7.1 的落点规则）、W1 确认文件、`2026-10-16-2203-KW002-Human-quotes-2130-2136.md`（第 2 节）；
  - `docs/reviews/`：`KOS-WORKSPACE-002-WDOC-S1-finalH-check-quality.md`、`KOS-WORKSPACE-002-W1-{quality,architecture}.md`（正式审阅）、`KOS-WORKSPACE-002-W1-Rev<k>-{quality,architecture}.md`（差异核对）、`KOS-WORKSPACE-002-W1-S1-{quality,architecture}.md`（实现审阅）、`KOS-WORKSPACE-002-W1-S1-rereview-*.md`。本 PR 最终 `H` 的核对报告在 `H` 之后才产生，不在本 PR 中，随 W2 的第一个工作 PR 落库（W1-3 第 3 项）。

### 6.2 提交顺序

1. W-DOC closeout（第 2 节）。
2. W1 记录：
   - phase doc、Decision、AUTH、WA、确认文件；
   - Assignment：`current_phase`、`authorization_refs` 改为 `AUTH-KOS-WORKSPACE-002-W1`；`phase_docs` 追加 W1；`authorization_history` 追加 WDOC（`consumed`，`replaced_by` W1）；Gates 加 W1 closeout 期限行（同 WD §8，起点为本 PR 的 `merged_at`）；
   - `lifecycle` 保持 `ready`。
3. 工具、测试、`CHANGELOG.md`。
4. 登记 `RES-1`（第 4 节），History 追加一条。
5. 在 box 上运行一次盘点（第 7 节），报告落库，History 追加报告 sha256。第 3 步之后工具若再有任何修改，就重跑盘点、替换证据，并更新 History 中的 sha。
6. PR 打开之后、`R` 之前：T3 reconcile（6.4），报告写进 History（`ops/workspace-resources.md:106`、:268：`w-doc-1` 下 reconcile 须在下一个工作 PR 合并前完成，本 PR 就是 S1 之后的下一个工作 PR）。
7. 审阅报告。

### 6.3 执行者与硬规则

同 WD 7.2。执行者为 agent `工程师`（`7fa7acdf-f85c-45b8-888a-b9fdf8f375c8`），在 box clone 中工作；分支为 `kos-workspace-002/w1-s1`。

### 6.4 合并前检查

同 WD 7.3 第 1–4 项，`RR` 与记号相同，结果原文写进 PR 描述。期望：
- scratch-root `kos_validate` 恰好 `[KOS2006]`；
- `--lifecycle --accept-proposed`：exit 0，KOS3418 ×3；`lifecycle.bindings` 恰好 2 项且都为 `bound`：W1 phase doc（`phase_docs[W1]`）与 plan（AUTH `artifact_bindings`）；`plan_approval` 也为 `bound`。W-DOC phase doc 仍列在 `phase_docs` 中，但它的 `decision_ref` 不是当前 AUTH 的 `decision_source`，不在当前绑定中；
- `--consistency`：exit 0，KOS3418 ×3；
- `--closeout`（在线）：exit 1，除 KOS3418 ×3 外恰好 1 条 KOS3101（第 4 节的常设钉定）；#51、#52 都是 `match`，本 PR 为 open、不计入；
- `--assignment-diff --step S1 --allowlist tests/fixtures/kos_plan_w1_allowlist.json --base B --head H`：exit 0，诊断恰好 KOS3418 ×3；`docs/authorizations/KOS-WORKSPACE-002-WDOC.md` 为 `M`，rule 为 `PL section 5 AUTH lifecycle transition (field-level)`（它不在 allowlist 中）；
- **T3 reconcile（6.2 第 6 步）：** `kos_ledger_check.py --reconcile KOS-WORKSPACE-002 RR --accept-proposed --as-of <t> --discover-remote origin --discover-prefix kos-workspace-002/ --repository shchnk1103/kos-agent-kit`（在线）。期望：exit 0；诊断为 KOS3418 ×3 加恰好 1 条 KOS3127（`origin:kos-workspace-002/w1-s1`，本 PR 的 head，sha 相同）；RES-1 `observed: present`、`drift: none`；没有 KOS3115。box 上的 `git ls-remote` 若失败（本 box 实测：全局 credential helper 指向不存在的 `/usr/bin/gh`，结果为 KOS3526、exit 2），不改任何 git 配置，改用 `--observations`：由只读 GET `repos/<o>/<r>/git/matching-refs/heads/kos-workspace-002/` 与 `pulls?head=<o>:kos-workspace-002/w1-s1&state=open`（原文作为 `[status, null, "<raw>"]` 写入 `open_pulls`）加 RES-1 的 `lstat` 构造（前缀下的 ref 带 matching-refs 中的 `object.sha`），文件 sha256 写进 History，期望同上；
- `carrier_history` 各项 `pr` 唯一（不改代码）：`python3 -B -c 'import json,re,sys;t=open("docs/assignments/KOS-WORKSPACE-002.md",encoding="utf-8").read();e=json.loads(re.search(r"```kos-record\n(.*?)\n```",t,re.S).group(1));p=[i["pr"] for i in e["extensions"]["kos.resource-ledger"]["carrier_history"]];print(p);sys.exit(len(p)!=len(set(p)))'` 输出 `[51, 52]`，rc 0；
- 标题核对同 WD 7.3（`LC_ALL=C`，在 `H` 的干净 checkout 上运行）：标题集合与 `B` 相同；
- 围栏计数同 WD 7.1，命令加 `set -o pipefail`、`shopt -s nullglob`，并钉定行数；
- `bash tests/run.sh` 全绿；`git diff --check` rc 0。

allowlist 的语义：结构同 WD 7.3。`w` 部分与 WD 相同；`steps.S1` 如下：`authorization_ref` 为 `AUTH-KOS-WORKSPACE-002-W1`；`envelope_fields` 为 `authorization_refs`、`extensions.kos.planning`；`sections` 为 `Gates`、`Authorization frontier`；`lifecycle` 为 `[]`；`paths` 为 6.1 清单减去 Assignment 与 WDOC AUTH。

**参考 dry-run（Rev 2，2026-10-16 22:32 +08:00，起草者记录）：** 在 `74e5035f` 的 scratch clone 上，按 6.1 放好本文件、WA（`.md.txt`）、按 WA 落库的 Decision 与 AUTH、最终 `H` 核对报告、Human 原话附件与替身，模拟第 2 节、第 4 节与 6.2 的记录更新。上列期望中的 scratch-root 校验、`--lifecycle`（2 项 `bound`）、`--consistency`、`--closeout`、`--assignment-diff`、`pr` 唯一性、标题核对都已实测；T3 reconcile 的期望用模拟的 `--observations`（本 PR 尚不存在）实测，没有 open PR 时为 exit 1、KOS3115。工具与 V-W1 测试尚未实现，不在其中。`R` 上的结果与期望不符时停止，出新 revision（同 WD 7.3 第 5 项）。

## 7. 盘点运行（Exit 证据）

- **运行：** 只在 box 上，用本 PR 最后一次修改工具的提交中的工具运行（6.2 第 5 步）。参数：
  - `--accept-proposed`；
  - `--git-dir`：box clone 的 `.git`；
  - `--task-root ~/.kos-work/kos-agent-kit/KOS-WORKSPACE-002/`：不存在时报告 `absent`；
  - `--provider-root`：无；
  - `--tmp-root`：`/tmp`、`/dev/shm`、`$TMPDIR`（按 realpath 去重；本 box `TMPDIR=/dev/shm`）；
  - `--scan-root`：`/workspace/kw001`；`/workspace/kos-ws-001-review` 与 `/workspace/kos-ws-002-review`（审阅 lane 的 clone 与 scratch，深度 1，只取元数据，`report_only`）；
  - `--name-only-root /workspace`（深度 1，只列名称）；
  - 在线 GET。
- **落库：** `docs/evidence/KOS-WORKSPACE-002-W1-inventory.md`，内容包括：命令全文、`observed_at`、host、工具提交 sha、报告 JSON（```json 块，不是 `kos-record`）及其 sha256、summary 表。History 记下报告 sha256。
- **零删除证据：** 运行前后各对 scan root 深度 1 的条目做一次 `lstat` 清单，并 GET 一次远端分支列表，两者 sha 写进 History（尺寸会变，不比较）；工具没有删除代码路径（V-W1-1、V-W1-7）。
- **只读复现：** 由 Quality lane 用自己的 clone 作 `--git-dir`，其余参数相同，不碰工程师的 clone；只比较 `roots` 与 `remote_branches` 的分类与条目集合，`report_only` 条目的尺寸差异不计。

## 8. 合并、Codex 与 W1 closeout

- **合并：** `PD-KOS-WORKSPACE-002-PHASE-W1` 条款 W1-3：逐项写出的自足条款（squash、`--match-head-commit H`、合并时删除远端 head、合并后只读核对），不引用 WD-3。
- **Codex：** 同 WD 7.4。PR 描述写「未经 Codex 审阅（已关闭）」，不发 `@codex review`。
- **Entry：** W-DOC closeout 已在本 PR 第 1 个提交中写入（WD §8 的同 PR 先行满足）；本文件经第 9 节审阅；Decision 为 `accepted`；AUTH 已签发并绑定 digest。
- **Exit：** 本 PR 已合并；W1-3 的合并后核对全部符合；`H` 上 CI 与 `tests/run.sh` 都绿；V-W1-1..10 通过；盘点报告已落库且零删除；T3 reconcile 已落库；实现审阅为 Pass 或 Pass with conditions 且条件已处置。
- **W1 closeout：** 同 WD §8 的做法：由 W2 的第一个工作 PR 作为其最早的提交承载，写入 `carrier_history`（本 PR）、AUTH 消费、本 PR 最终 `H` 的核对报告与 History。兜底同 WD-4（例外名单第 2 类 / 第 1 类）。期限：本 PR 合并后 30 天；`AUTH-KOS-WORKSPACE-002-W1` 的 `expires_at` − 7 天。

## 9. 审阅设计

- 本文件与 WA 只做**一轮正式审阅**（两条 lane）。之后的差异核对只看改动及受其影响的部分。
- 实现审阅由两条 lane 在 `R` 上进行。测试与盘点复现**只由 Quality 一条 lane** 完成，Architecture 不重跑。
- 最终 `H` 核对由 Quality 完成。
- **收敛标准（Human 2026-10-16 20:20、21:48）：** 只剩 Minor、Note、Info 时不再修订：phase doc 不出新 revision，实现不再追加提交；findings 以"默认 + 理由"的接受清单交 Human，并记入下一个记录位置的 History。
- 确认方式同 W-DOC：WA §D 给出原话模板，审阅后再出确认文件。

**History 待记清单（处置稿 P-7：不改正文，由 6.2 第 2 步的 History 逐项记入）：**
- W1R1-A-11 / W1R1-Q-13：allowlist 含未选中的条件路径，比 AUTH `scope` 宽；围栏计数"钉定行数"没有给出数字（公式：6.1 human-seen 与 reviews 路径在 `H` 上展开后的条数；WA `.md.txt` 为 2，其余为 0）。
- W1R1-A-12：Q3 只修测试；`kos_cleanup` 自身的 git 调用（`scripts/kos_cleanup.py:111`）同样没有 `gc.auto=0`，flake 是否来自工具自身留待 W3 / W4。
- W1R1-Q-14：`responsibilities.executor` 不在 `steps.S1.envelope_fields` 中，W1 S1 不更新它；`authorization_history` 的 WDOC 项 `decision_ref` 取 `PD-KOS-WORKSPACE-002-PHASE-W1`。
- W1R1-Q-15：`/workspace/worktrees/` 与 Universe Keyboard 相关目录不属于 Kit，W1 不扫。
- W1R1-A-08 中第 7 节未覆盖的部分：summary 写明未扫描的根，以及 `report_only` 条目的落库粒度。

## 10. 开放问题（Human 2026-10-16 22:19 +08:00 按处置稿 P-4、P-5 确认）

- **Q1 最终 `H` 核对报告是否落库：** 落为 `docs/reviews/KOS-WORKSPACE-002-WDOC-S1-finalH-check-quality.md`（按默认）。理由：W0 的 `H` 核对报告已有落库先例，审计链才完整。
- **Q2 A-03 / WDOCS1-Q-01（重复 `pr`）：** W1 不修，记入 History，留给 W3（按默认）；6.4 加一条不改代码的 `pr` 唯一性核对。
- **Q3 WDOCS1H-Q-01（`gc.auto`）：** 在 W1 修，只改测试：`tests/test_kos_cleanup.py` 的 `Env` 对工作仓库设 `git config gc.auto 0` 与 `maintenance.auto false`，对 bare origin 设 `gc.auto 0` 与 `receive.autogc false`（先例 `tests/test_kos_plan_check.py:124-125`）。根因没有被证实，History 记为"降低风险"，不写"已修复"。
- **Q4 `platform_query`：** 留给后续阶段，条件 C-1 继续有效（文本见第 2 节，含"或改用现有方法改写 ops 文本"）。002 没有保留分支行，W1 也不选保留。
- **Q5 扫描范围（改判）：** 以 `/workspace/kw001` 与 tmp 根为主；`report_only` 不递归计尺寸；tmp 根下的 `report_only` 只记数量与总量，不记文件名；加 `/workspace` 的深度 1 仅名称列表；加 `/workspace/kos-ws-001-review`、`/workspace/kos-ws-002-review` 为深度 1、仅元数据的 `report_only` 扫描根（第 3、7 节）。
- **Q6 合并时删除本 PR head 是否算违反"零删除"：** 不算（按默认）。理由：这是 W-DOC 已批准的 `w-doc-1` 合并规则，删除对象不是盘点资源，且由 W1-3 单独授权。
