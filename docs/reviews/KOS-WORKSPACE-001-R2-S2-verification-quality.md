# KOS-WORKSPACE-001 R2 S2 合并后 Quality 核验（只读）

| 项 | 值 |
|---|---|
| reviewer_ref | Grok Bot agent 'KOS Quality Reviewer'（agent id `a5c8e452-45a6-436f-bd24-be2a3668c72d`），Quality lane |
| 性质 | R2 S2 合并后的独立只读 Quality 核验，记录类；不接受 Decision，不签发、不消费 AUTH，不授权 merge 或分支删除 |
| 被审对象 | PR [#20](https://github.com/shchnk1103/kos-agent-kit/pull/20)：head `ce5b126c9b0271f006b103c76e136ef5c418e188`（第 1 个提交 `69cbf76ee60353e57fb9e6fec4a6d10c29bc65d6`）→ squash `f503b67e6bda5fbf733cd01888b38a4c47aa43ce`（tree `d38cfb44…`，与 head tree 相同）。主要 blob：`scripts/kos_workspace.py` `47944adc…`（1755 行）；`tests/test_kos_workspace_schemas.py` `31ffa013…`（538 行）；`schemas/kos-resource-ledger-v1.schema.json` `9fcda6a5…`（766 行）；Assignment `6e1a7f7c…`（sha256 `1652ecde…`） |
| 基线 | `820ae420cacf6281c2af7c6dd51c95aab68fd418` → `f503b67`（19 个文件，+8462/−9）；冻结路径另对 `d68d1d6` 比较 |
| 日期 | 2026-10-01 11:02 Asia/Shanghai（+08:00） |
| 取数方式 | 用自己的 clone `/workspace/kos-ws-001-review/repo` 执行 `git fetch`、`git show/diff/archive`；GitHub 只做 `gh api` GET（pulls、branches、activity、issues events、actions runs/jobs/logs、check-runs）；在 `git archive f503b67` 的 scratch 上本地跑测试、做变异测试、跑 validator；只读查看 box 的文件 mtime 与 apt/dpkg/pip 日志；只读查看 Executor 证据目录 `/workspace/kw001/s2-work/` |
| 证据等级 | 平台 GET 与 git 对象：已核验（verified）。本地测试与变异测试：在本机复现。Executor 陈述（例如 `--match-head-commit`、10:16 聊天时间戳）：只核对是否一致，标为 Executor-recorded |
| 没能核验 | ① Human 10:16 确认用的是聊天时间戳，由 Executor 转录，我无法独立看到；② `gh pr merge --match-head-commit` 这一参数无法从平台观察（平台只显示合并的 head = `ce5b126`，与预期相符）；③ 用户电脑上有没有新装软件，我看不到，只查了 box；④ Architecture S1/S2 报告按要求只核对哈希，没有读内容 |
| 独立性 | 我只读、不写仓库，与 Executor 是不同的 agent；是否满足 required-independent，由 Human 判定 |

---

## 1. 结论

**Bounded Pass with conditions（有界通过，附条件）。**

S2 的交付范围、冻结路径、CI、记录写回和 S1 遗留条件都核对通过：

- 我的 S1 条件 C-1..C-6 全部满足。
- 本地 3.13.5 / 3.10.21 / 3.12.14 三个版本都是 `Ran 113 tests`、`OK`。这些运行时都是 box 上已有的，没有新装。
- hosted CI 三个 run 在正确的 head 上，矩阵两项都是 success，Action 仍然用 SHA 固定。
- 108 个 ID 的处置计数为 0。

有界之处在于：

1. 共享库用在本 Assignment 的真实记录上时退出 2（S2-Q-01，Medium）。这一点 Executor 已披露。但它的后果比披露写得更宽：顶层 phase AUTH 的解析同样是 exit 2；§6.2 第 7 行 dogfood 期望的 exit 1 无法达到；自 S4 起"工具辅助输出与 §7.4 人工核对不一致即停止"会让删除停下。
2. 共 65 个有效变异体，存活 11 个（S2-Q-02、S2-Q-04）。存活点包括谓词 2/3/4 和 A-01 中的几个分支。
3. 一个未披露的语义：`remote_head_unverifiable` 的退出码是 0（S2-Q-03）。

**S3 不受阻**，可以开始。但按 D-13 (a)，S2-Q-01..05 指向共享库（S2）或台账规则。在这些 finding 按 M-03 处置之前，R2 AUTH 对后续全部 merge（含 S3 merge）是 `UNKNOWN`。

---

## 2. 我的 S1 条件（C-1..C-6）逐条状态

| 条件 | 要求 | 状态 | 证据（本次独立复核） |
|---|---|---|---|
| C-1 | 补记 S1 最终 head 的 run 与 check-run、squash `820ae42`、push run；RES-10 `pr_ref` 用非循环来源填写 | **满足** | Assignment L999–1003 记了：run `36803390600`；check-run `110182446761` / `110182446540` / GitGuardian `110182432573`；squash `820ae42`；push run `36803475576`（`110182696065` / `110182696253`），与我 S1 报告中的数值逐字一致。L1004–1011（10:11:44 条目）用三个平台来源填写：pulls/19 `head.sha`、activity push `45096911444`（before `6c5d2d6…` → after `99c30a0…`，01:55:20Z = 09:55:20 +08:00）、branches GET。我本次 GET activity，`45096911444` 的值相同 |
| C-2 | RES-10 用 `git push origin --delete` 删除；谓词 1–6 + A-01；activity `before` = `99c30a0`；24h 内写回（T2） | **满足** | `s2-work/res10/do.sh` 的命令是 `git push origin --delete refs/heads/kos-workspace-001/r2-s1-ci-pins`（不带 force），`delete.out` 中为 ` - [deleted]`。删除前 `pre.py` 逐项检查 P1–P6，rc 0；`ls-remote` = `99c30a0…`。我本次 GET：activity `45099762674` 为 `branch_deletion`，before `99c30a0000de849a7437b803a8a1b3427e23eb29`，after 全零，02:42:59Z = 10:42:59 +08:00，actor `shchnk1103`；`issues/19/events` 中 `head_ref_deleted` 为 10:43:00 +08:00；`branches/kos-workspace-001/r2-s1-ci-pins` 返回 404。写回在 2026-10-01 10:48:32 +08:00 随 `f503b67` 进入 `main`，早于 T2 期限 2026-10-02 10:42:59 +08:00 |
| C-3 | 2026-10-02 09:56:29 +08:00 前完成 T3 reconcile，7 个字段齐全 | **满足** | Assignment L1012–1030：observed_at 2026-10-01T10:11:27+08:00，7 列（res_id / recorded_state / observed / drift / observer / observed_at / method）覆盖 RES-1..RES-10。原始输出在 `s2-work/t3/`（`obs.txt` 记的时刻是 10:11:27，`heads.txt` 列出两个 head）。10:48:32 合并，早于期限 |
| C-4 | S2 合并前由 Human 就 S1-Q-02 作出裁定 | **满足** | [H2]（sha256 `2df36eb0…33d3`，blob `7d11b1d4…`，2180 B）第 2 项：从严认定为偏离并追认；自 S2 起不经 Human 事先同意不得新装。Human 确认时刻 10:16，早于 10:48:32 合并。**"S2 未新装"的独立核查（只读）**见下方说明 |
| C-5 | 处置 S1-Q-01..06 与 Architecture S1 的 finding；第 9 项计数 = 0 | **满足** | 处置记录"§6 追加 5"共 12 项（R2S1-01..06、S1-Q-01..06），全部为 `fix`。S1-Q 的严重度与我 S1 报告一致（Low 2：Q-01、Q-02；Info 4：Q-03..06）。我从"§6 追加 3"起逐行解析：**108 个不同 ID，每个只出现一次，处置全部为 `fix`，未处置数为 0**（80 + 16 + 12；前缀分布：R2A 29、R2D-Q 14、R2D2-Q 14、R2D3-Q 8、R2D4-Q 5、CO-Q 5、O 5、R2S0b 8、S0B-Q 8、R2S1 6、S1-Q 6） |
| C-6 | 不建 worktree；只同步 Stage deps 的 R2 行和 `current_phase` | **满足** | `git -C /workspace/kw001/kos-agent-kit worktree list` 只列出主 worktree（`f503b67 [main]`），`/workspace/kw001/wt-*` 不存在。Assignment 中 Stage dependencies 只有 R2 行变了（diff 段 `@@ -461 +483 @@`）；`current_phase` 已同步。其余改动都属于 W（envelope `kos.resource-ledger`、`updated_at`、Current Status 镜像行、Resource Ledger 派生表、History 追加） |

**"S2 未新装"的独立核查（只读）：**

- `find ~/.local ~/.cache /usr/local /opt ~/.pyenv -newermt '2026-10-01 09:56:00' -maxdepth 4` 没有输出。
- 全盘查找比 09:56 新的 `*.dist-info`、`*.egg-info` 和 `bin/` 下的可执行文件，也没有输出。
- `~/.local/bin/python3.10` 这个符号链接的 mtime 是 2026-10-01 09:43:23（S1，即 S1-Q-02 那次）；`python3.12` 的是 2026-09-30 09:25:04。
- `/var/log/dpkg.log` 最后一条是 2026-09-16 22:42:07，`/var/log/apt/history.log` 的 mtime 是 2026-09-17 06:42；`~/.cache/pip` 最近一次变化是 2026-09-28 10:41。
- `uv python list --only-installed` 只列出 3.13.5、3.12.14、3.10.21。
- `~/.pyenv` 不存在。
- 结论：box 上在 S2 期间没有发现安装痕迹。用户电脑我看不到，未核验。

---

## 3. 核对项

| # | 核对项 | 结果 | 证据 |
|---|---|---|---|
| 1 | squash 与 head | 通过 | `pulls/20`：merged，`merged_at` 02:48:32Z = 10:48:32 +08:00，`merge_commit_sha` `f503b67…`，head `ce5b126…`，base `820ae42…`，2 commits，19 files，+8462/−9。`git diff ce5b126 f503b67` 为空（tree `d38cfb44…` 相同）。activity `45100092673` `pr_merge` 820ae42 → f503b67 |
| 2 | RES-11 | 通过（有一项 Info） | `branches` 列出 `kos-workspace-001/r2-s2-schemas-lib` → `ce5b126…`，`protected: false`。activity：创建 `45099691632`（after `69cbf76…`，02:41:47Z = 10:41:47 +08:00）；push `45100022461`（69cbf76 → ce5b126，10:47:21）。台账行 `created_at` 10:40:00 `executor_clock`（推送前预登记），比平台时刻早 1 分 47 秒（S2-Q-06） |
| 3 | 远端分支 | 通过 | 只剩 `main` `f503b67` 和 RES-11 `ce5b126`；RES-10 返回 404 |
| 4 | Decision 只追加 | 通过 | `PD-…-phase-R2-approval.md` 的 diff 只有一段 `@@ -81,0 +82,23 @@`（原文 81 行，在文末追加），没有 `-` 行，envelope 未变。SUPP-1 正文与 [H2] 第 1 项逐项一致（[H] sha256 `bfe2b888…`；第 4/5/6 项的范围；AUTH 正文不改、不重签） |
| 5 | [H2] 落库 | 通过 | 仓库文件 sha256 `2df36eb012f874f066c9c3d12dee6839e1539479bda2dccc98e23d27215733d3`，与请求方所给值相同；`human-seen/` 新文件，+8 行 |
| 6 | 两份 S1 报告原字节落库 | 通过 | Quality：仓库文件与 `/workspace/kos-ws-001-review/R2-S1-verification-quality.md` `cmp` 一致，sha256 `e859037c…0389a0`，28236 B，blob `6f7b75c8…`。Architecture（只核对哈希）：仓库文件 sha256 `105f00cb…31a9ef`，21773 B，blob `f4fe891f…`，等于 box 源文件的 sha256，也等于 [H2] 所引用的值。index 追加段（`@@ -215,0 +216,23 @@`）列出的字节数、sha256 和 blob 与此一致 |
| 7 | 处置记录与 index 只追加 | 通过 | 处置记录 `@@ -532,0 +533,39 @@`，index `@@ -215,0 +216,23 @@`，证据文件 `@@ -188,0 +189,102 @@`，都没有 `-` 行 |
| 8 | 范围与 S2 文件列 | 通过 | `git diff --name-only 820ae42 f503b67` 的 19 个文件分三类：(a) phase doc L138 列出的 11 个（6 个 schema、`scripts/kos_workspace.py`、2 个测试文件、2 个 fixture）；(b) W 中的 2 个（Assignment、R2 证据文件）；(c) SUPP-1 第 6 项 / [H2] 第 1 项允许的 6 个（Decision 文末 SUPP-1、[H2] 原文、两份 S1 报告、index、处置记录）。白名单外的文件：无 |
| 9 | Assignment 的改动位置 | 通过 | envelope 结构 diff 只有：`current_phase`；`updated_at`（09:55:00 → 10:46:00）；RES-10（`pr_ref.head_sha` / `merge_commit` 填写、`state` 改为 `released`、新增 `release_evidence`）；新增 RES-11。Markdown 部分：Current Status 4 个镜像行、Resource Ledger 表 RES-10/11、Stage deps R2 行、History 追加 L999–1129。envelope 与表格 11 列逐行比较，11 行 0 不一致 |
| 10 | 冻结路径 | 通过 | `git diff --quiet d68d1d6 f503b67 -- core/ schemas/kos-record-v1.schema.json schemas/project-profile-v2.schema.json scripts/kos_validate.py scripts/validate-kos.sh scripts/validate_release_evidence.py VERSION` 返回 rc 0。另对 820ae42..f503b67 扩大比较 `CHANGELOG.md README.md templates tests/run.sh .github docs/design docs/authorizations docs/plans`，没有差异。phase doc sha256 仍为 `7e46d441…`。`git diff --check d68d1d6 f503b67` 没有输出 |
| 11 | validator scratch（as-of 2026-10-01T10:50:00+08:00） | 通过 | 基线只有 `KOS2006`，结果 pass。负向对照：issuer 改为 "Product Lead" → `KOS2437`；supersedes 改为 PLAN-2 → `KOS2436`；as-of 2027 → `KOS2293` ×2；binding 改为 TODO → `KOS2219` + `KOS2290`；Assignment 改为 `plan_only` → `KOS2437`。与 §6.2 第 4 行和 S1 基线一致 |
| 12 | 台账 digest | 通过 | 按 §7.4 第 3 项的命令，在 `2c19376` 上复算得 `16382c62f2f9446d1f35967969f351eeb56d79311d76c731613e6af023f6c40e`，等于分支删除 AUTH 的 binding，也等于 fixture 断言的值。（供参考：`f503b67` 上 11 行台账的 digest 为 `a330602f…`；binding 指向 2c19376 快照，不受影响） |
| 13 | 固定下限与来源 | 通过 | `CLEANUP_FLOOR` 18 个 token，与设计（`921deb99…`）L339 所述示例 `exclusions` 逐项、按序相等。`DELETE_FLOOR` 11 个，与 phase doc L243–245 一致。真实 `AUTH-…-BRANCH-DELETE` 的 `check_exclusion_floor` 结果为空 |
| 14 | 本地测试（f503b67，`git archive` scratch） | 通过 | 通过 PATH 前置符号链接分别选用 `/usr/bin/python3.13`（3.13.5）、`~/.local/bin/python3.10`（3.10.21）、`~/.local/bin/python3.12`（3.12.14），都是已有运行时。`bash tests/run.sh` 三次都 exit 0，`Ran 113 tests`，`OK`。78 → 113：+32（schemas）+3（coverage） |
| 15 | hosted CI | 通过 | 见第 6 节 |
| 16 | S2 披露的偏离 | 见第 5 节 | — |

---

## 4. 各 S2 V 行的测试充分性（变异测试）

**方法：** 在 `git archive f503b67` 的 scratch 副本上，每次只植入一个缺陷，然后运行 `python3 -m unittest tests.test_kos_workspace_schemas tests.test_kos_vrow_coverage`（3.13.5）。任一测试失败，就算"杀死"该变异体。

**规模：** 有效变异体 65 个（共享库 53 个、schema 9 个、fixture/coverage 3 个），杀死 54 个，存活 11 个。另有 1 个变异体（原 M34）因语法错误作废，改成 L34 重做。

| V 行 | 杀死的变异体（例） | 存活 | 判定 |
|---|---|---|---|
| V-L01-24 | 下限只检查前 10 项；删除 `release`（被 `test_cleanup_floor` / `test_code_table_is_well_formed` 杀死） | — | 充分 |
| V-L01-25（evaluator） | 共 18 个被杀死，包括：任意 403 都放行；403 前缀匹配；规则接口 5xx 当作空；忽略 owner；忽略 `max_rows`；忽略 `ref_prefix`；忽略 ref 与 locator 是否一致；忽略默认分支；忽略 branch GET 失败；忽略 merge_commit；不检查 merge 授权是否 accepted 或在列表中；ls-remote 失败当作 1；忽略 ls-remote 失败；谓词 6 不查下限；activity 永远判为 verified；KOS3415 改为 1；ls-remote 失败改发 KOS3527 | **4 个**：谓词 2 不查 `host`（L34）；谓词 3 `protected` 为 `null` 时放行（M37）；谓词 4 忽略 `merged` 标志（M39）；activity 取最早而不是最近一条（M53） | 基本充分，有缺口（S2-Q-02、S2-Q-04） |
| V-L01-27 | 删除 `tag`；只检查前 10 项；谓词 6 不查下限 | — | 充分 |
| V-X-1 | 未知版本放行；忽略未知 `kos.*` 命名空间；丢弃 AUTH 上 extension 的诊断 | — | 充分 |
| V-X-2 | 不查过期；`>=` 改为 `>`；扩展 action 允许 `expires_at` 为 null；不查 issuer；不查 target；空 bindings 放行；`consumed` 当作 active；不查 consumption | **2 个**：issuer 比较改为不区分大小写（M23）；supersedes 前任不要求 `status: superseded`（M30） | 基本充分，有缺口（S2-Q-02） |
| V-X-3 | 丢弃 Assignment 上 extension 的诊断；`load_records` 丢弃 validator 诊断 | — | 充分 |
| V-F01-5 | 不检查 accepted；`decision_source` 缺失时放行 | — | 充分 |
| V-SCH-1 | evaluator 放行 `unknown`/`todo`；只拒 `unknown`；null 字段不带 `resolution_state` 时放行；`released` 没有 `release_evidence` 时放行；schema 删除或收窄占位 `not` | **2 个**：evaluator 和 schema 都不再限制 `resolution_state` 必须为 `"unresolved"`（M49、S09） | 有缺口（S2-Q-04） |
| V-SCH-2 | evaluator/schema 删除 `receipt`；`method` 允许任意字符串；`stated_by` 改为可选；`release_evidence` 的 additionalProperties 为 true；`created_at_source` 允许任意字符串 | **3 个**：枚举中**增加**一个值，例如 `method` 加 `manual`（M10 / S05）、`created_at_source` 加 `guess`（M11） | 有缺口（S2-Q-04） |
| V-COV-1 | 把 V-X-1 的引用改名；vrows 中加入一个未知 ID；vrows 中出现重复 ID | — | 机制有效，但强度只到"docstring 中提到"（S2-Q-05） |
| §3.3 digest | 不排序；不 `sort_keys` | — | 充分 |

另外核对了 parity：fixture 共 85 例，其中 V-SCH-2 接受 8 例、拒绝 5 例。`method` 枚举中的 5 个值各有一个接受例，另有 1 个自由文本拒绝例。

---

## 5. 各偏离的评估

| # | 偏离（来源） | 严重度 | 是否违反安全规则 | 是否需要 Human 处置 | 是否阻塞 S3 | 说明 |
|---|---|---|---|---|---|---|
| D1 | `release_evidence.method` 写成自由文本（RES-2..RES-10，S2 已披露；披露正文写的是 RES-2..RES-9，RES-10 在 receipt 结果段另行说明） | **Medium**（S2-Q-01） | 否：结果是 fail-closed，exit 2 = UNKNOWN，只会挡住，不会放行 | **是**：可选的处理方式涉及改写已 released 行的历史证据字段，或改 schema（S3 文件列不含 schema），或接受 §6.2 第 7 行的偏差 | 不阻塞 S3 开始；S3 merge 前须处置（D-13） | 见 S2-Q-01 |
| D2 | 额外 token（`KOS34xx`、`branch_rules_unverifiable`、`hosting_observation_unavailable`、`remote_head_unverifiable`、`record_unreadable`、`authorization_slot_mismatch`），已披露 | 总体 Info；其中 `remote_head_unverifiable` 退出码为 0，属 **Low**（S2-Q-03，退出码语义**未披露**） | 现在不违反（这个 token 没有任何地方发出）；但它是潜在的 fail-open 入口 | 否（owner 按 M-03 处置；S7 契约登记表双向核对） | 否 | 其余额外 token 都是 exit 2 或 1，方向是收紧，可以接受 |
| D3 | 可空字段用 `null` + `resolution_state: unresolved`，已披露 | Info | 否 | 否 | 否 | 与 phase doc L91（KOS2219 一行："未解析一律 `null` + `resolution_state`"）一致；不算偏离。测试缺口见 S2-Q-04 |
| D4 | `issuer_role` 要求与 product_approver 逐字相等，已披露 | Info | 否 | 否 | 否 | 与 §7.4 第 6 项、KOS2437 一致，不算偏离。"逐字"没有被测试钉住（不区分大小写的变异体存活，S2-Q-02） |
| D5 | 共享库对真实记录退出 2，已披露为"观察"并交给 S3 | 同 D1（S2-Q-01） | 否 | 是 | 同 D1 | 我复现了：在 `f503b67` 上 `load_records(docs)` 得到 14 条记录。不加 `accept_proposed` 时，三个 extension 都是 `extension_version_unsupported`（exit 2，符合 D-14 的预期）。加了 `accept_proposed` 后，Assignment 的 `kos.resource-ledger` 为 `extension_schema_invalid`（RES-2..RES-10 共 9 行 `method: not in enum`），导致：分支删除 AUTH 的解析为 exit 2（`authorization_slot_mismatch`）；**顶层 `AUTH-KOS-WORKSPACE-001-R2` 的解析同样是 exit 2**，这一点比披露写得更宽 |
| D6 | 报告 schema 的各种形态由 S2 自行设计，已披露 | Info | 否 | 否 | 否 | S3 的工具输出须按这些 schema 验证 |
| D7 | Decision 被修改（只在文末追加 SUPP-1） | 不算偏离 | 否 | 已由 [H2] 第 1 项授权 | 否 | envelope 与上文都没变 |
| D8 | RES-10 删除时，谓词 4 用的是 PR 头 `69cbf76` 上的行（`main` 上该行的 `pr_ref.head_sha` / `merge_commit` 为 null）。已披露（L1083） | Info（S2-Q-06） | 否：有三个非循环平台来源，加上删除后 activity `before` 的复核 | 否 | 否 | S1 的 RES-9 用了相同做法（L954）。建议 S3 在 `--branch-delete-check` 和 §7.4 中写明以哪个版本的台账行为准 |
| D9 | **未披露**：`verify_deletion_activity` 取时间戳最大的那条（L1692），不限定在删除时刻之后；而 Executor 人工核对用的是"不早于本次删除时刻的最早一条" | Info（S2-Q-04） | 否 | 否 | 否 | 同一 ref 被重建后再次删除时，两种判据可能不一致 |

---

## 6. CI

| run | event | head_sha | 矩阵 job（check-run） | 结论 | 时刻（+08:00） | 日志核对 |
|---|---|---|---|---|---|---|
| `36807041610` | pull_request | `69cbf76ee60353e57fb9e6fec4a6d10c29bc65d6` | tests (3.12) `110193597326`；tests (3.10) `110193597560` | success / success | 10:41:51–10:42:26 | CPython 3.12.14 / 3.10.21；`Ran 113 tests` OK；checkout 的是 `refs/remotes/pull/20/merge`（`d0da06e` = Merge 69cbf76 into 820ae420） |
| `36807483310` | pull_request | `ce5b126c9b0271f006b103c76e136ef5c418e188` | tests (3.12) `110194948720`；tests (3.10) `110194948972` | success / success | 10:47:25–10:48:07 | 同上；`40fe6b4` = Merge ce5b126 into 820ae420 |
| `36807573512` | push | `f503b67e6bda5fbf733cd01888b38a4c47aa43ce` | tests (3.12) `110195233799`；tests (3.10) `110195233998` | success / success | 10:48:35–10:49:10 | 日志中 `f503b67… -> origin/main`；`Ran 113 tests` OK |

- **GitGuardian：** `69cbf76` 上为 `110193605877`（10:41:54–10:41:55，success）；`ce5b126` 上为 `110194941362`（10:47:24–10:47:25，success）。push 不触发 GitGuardian，与 S1 相同。
- **合并时机：** 最终 head 的全部 check 在 10:48:06 完成，合并在 10:48:32，晚于 check 完成。
- **时间窗内的 run：** 02:30Z 之后只有这三个 run，没有失败后重跑的情况。
- **Action 固定：** `tests.yml` 在 820ae42..f503b67 之间没有 diff。L20 是 `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1`，L21 是 `actions/setup-python@5fda3b95a4ea91299a34e894583c3862153e4b97 # v7.0.0`，`runs-on: ubuntu-24.04`，矩阵为 `["3.10", "3.12"]`。6 份 job 日志的 "Download action repository" 都显示这两个 SHA。

---

## 7. 证据完整性

| 项 | 状态 |
|---|---|
| S2 文件 sha256 表（证据 S2 节） | 11 个文件的字节数和 sha256 与 `f503b67` 上的实际值逐个一致 |
| 本地测试日志 | `s2-work/tests-3.1{0,2,3}.log` 都是 `Ran 113 tests OK`，带 Python 版本行。`tests-wb-*.log`（写回后复跑）同样是 113 OK，但**没有 Python 版本行**（Info，S2-Q-07） |
| T3 原始输出 | `t3/obs.txt`、`heads.txt`、`observed.tsv`、`act10.json`、`br10.json` 都在。但 10:11:44 条目引用的 `pulls/19` GET 没有在当时保存原文；10:42:57 的 `res10/repos_…_pulls_19.raw` 可以作为替代证据（Info，S2-Q-07） |
| RES-10 receipt | `pre.py`、`do.sh`、`do.log`、各个 GET 的原文、`delete.out`、`after.txt`、`act.body.json` 都在，与 History L1076–1118 一致 |
| S2 最终 head 的 run ID | 由于在本 PR 内无法记录自身最终 head 的 run，结构上只能留到 S3 补记（与 R2S1-06 同类）。我已在第 6 节给出取值，供 S3 记录 |
| Human 10:16 确认 | 只有 Executor 转录的聊天时间戳，没有平台证据（没能核验 ①） |
| 请求方所述事实的出入 | "Disposition §6 has 5 entries appended" 与实际不符：实际是追加了**一节**"§6 追加 5"，共 12 项。其余事实（SHA、run、时刻、108、哈希）都核对一致 |

---

## 8. 新 finding

> 依 D-13 (a)，由提出 finding 的 lane 认定它指向何处：
> - S2-Q-01..05 指向**共享库（S2）/台账规则**。处置前，R2 AUTH 对后续全部 merge 为 `UNKNOWN`。
> - S2-Q-06、S2-Q-07 只指向 S2 子步骤的记录，而 S2 已经合并，所以对后续 merge 没有暂停效果。

### S2-Q-01 · Medium · 真实台账在 S2 schema 下无效，共享库对本 Assignment 一律退出 2

- **位置：**
  - `docs/assignments/KOS-WORKSPACE-001.md:58,77,96,115,134,153,172,193,214`（RES-2..RES-10 的 `release_evidence.method`）；
  - `schemas/kos-resource-ledger-v1.schema.json:203-212`（`method` 枚举）；
  - `scripts/kos_workspace.py:1304`、`:1368`（Assignment 上 extension 的诊断会并入每一次 A-01 解析）。
- **现象：**
  - 加了 `accept_proposed` 后，Assignment 的 `kos.resource-ledger` 判为 `extension_schema_invalid`，导致分支删除 AUTH 和顶层 phase AUTH 的解析都是 exit 2。
  - 由此 §6.2 第 7 行 dogfood 期望的 exit 1（token 指向 `live` 的 RES-1）无法达到。
  - phase doc L248–250 规定：自 S4 起，删除要附 `--branch-delete-check --accept-proposed` 的辅助输出，与 §7.4 人工核对"二者不一致即停止"。照现在的状态，S4 起的每一次删除都会停下。
  - RES-5、RES-8、RES-9、RES-10 的 `method` 自由文本里还写有命令（`git push origin --delete …`、`hosting API DELETE …`），与 V-SCH-2 "命令文本只放在 `executor_statement.command`"的规则不一致。
  - S2 自己在引入这个 schema 之后，又用自由文本写了 RES-10 这一行。
- **建议（由 Human 选择，Architecture 给意见）：**
  - (a) 在 W 内把 RES-2..RES-10 规范化：`method` 改为枚举值（如 `platform_event` / `hosting_api` / `receipt`），原来的文本移到 `summary`，命令移到 `executor_statement{command, stated_by}`。这不触发 `resource_ledger_changed`，因为 kind、host、locator、retention 都不变（phase doc L426）。但这是改写已 released 行的历史证据字段，应由 Human 明确认可，并在 History 中保留原文对照。
  - (b) 改 schema 或 V-SCH-2。S3 文件列不包含 schema，所以需要修订 phase doc，或由 Human 另行授权。
  - (c) 接受 §6.2 第 7 行的偏差，同时写明 S4 起"不一致即停止"规则怎样适用。
  - 无论选哪一种，自 S3 起新写的 `release_evidence` 都应符合 S2 schema。
- **基线：** `f503b67`

### S2-Q-02 · Low · 谓词 2/3/4 与 A-01 的若干负例没有被测试钉住（变异体存活）

- **位置：** `tests/test_kos_workspace_schemas.py:261`、`:299`、`:433`、`:440`、`:456`；被测代码在 `scripts/kos_workspace.py:1403`、`:1426`、`:1594`、`:1617`、`:1651`。
- **现象：** 以下 5 个变异体存活：
  - issuer 比较改为不区分大小写（与 §7.4 第 6 项的"逐字"相悖）；
  - supersedes 前任不要求 `status: superseded`（两份 active AUTH 可以组成一条链）；
  - 谓词 2 去掉 `host` 比较；
  - 谓词 3 `protected` 为 `null` 或缺失时放行；
  - 谓词 4 去掉 `merged is True`。现有用例中，未合并的情形总是同时带着 `merge_commit_sha: None`，所以去掉 merged 检查也会被 merge_commit 比较挡住；但 GitHub 对未合并的 PR 也可能返回非空的 test-merge SHA。
- **建议：** 补以下负例：issuer 只差大小写、只差首尾空白；前任为 `active` 或 `revoked`；行的 `host` 为另一个 host；branch body 没有 `protected` 字段；`merged: false` 但 head 和 merge_commit 都相符。S3 的文件列不含 `test_kos_workspace_schemas.py`，可以放进 `test_kos_ledger_check.py`，经由 `--branch-delete-check` 做集成覆盖；也可以由 owner 按 M-03 改为 carried，延到 S8。
- **基线：** `f503b67`

### S2-Q-03 · Low · `remote_head_unverifiable` 的退出码是 0（未披露），而且没有任何地方使用

- **位置：** `scripts/kos_workspace.py:112`
- **现象：**
  - 这个 token 的名字表示"无法核实"，退出码却是 `EXIT_PASS`。
  - 共享库中没有任何代码发出它：谓词 5 在 ls-remote 失败时发的是 `hosting_observation_unavailable`（exit 2）。
  - 如果 S3 或之后的工具用它来表示"ls-remote 无法核实"，删除谓词就会 fail-open。
  - 变异体 M48 被杀死，说明现有路径是安全的；但码表本身留着这个隐患。
  - S2 只披露了这个 token 存在，没有披露它的退出码语义。
- **建议：** 在 S3 的条件中明确：不得用该 token 表示任何无法核实的观察。在 S7 契约登记表双向核对时，把它改为 exit 2 或删除。由于 S3 对 `kos_workspace.py` 只能追加，修改已有常量需要在处置时写明依据。另外加一条码表断言：凡是名字含 `unverifiable` / `unavailable` 的 token，退出码都 ≠ 0。
- **基线：** `f503b67`

### S2-Q-04 · Info · 枚举完备性、`resolution_state` 取值的 parity，以及 activity 判据的测试缺口

- **位置：** `tests/test_kos_workspace_schemas.py:136`、`:510`；`tests/fixtures/kos_workspace_cases.json`；`scripts/kos_workspace.py:172-173`、`:582`、`:1692`；`schemas/kos-resource-ledger-v1.schema.json:203-212`、`:370-377`、`:405-407`
- **现象：**
  - 在 evaluator 或 schema 的 `method` / `created_at_source` 枚举里**增加**一个值，测试发现不了（M10、M11、S05）。
  - `resolution_state` 不等于 `"unresolved"` 的情形没有 parity 用例：evaluator 和 schema 各自放宽这一限制时都没有被发现（M49、S09）。
  - `verify_deletion_activity` 改为取最早一条，测试也发现不了（M53）。它的判据与人工核对时"不早于删除时刻的最早一条"也不一致（未披露）。
- **建议：**
  - 断言 `EVIDENCE_METHODS`、`CREATED_AT_SOURCES` 与 schema 的 `enum` 集合相等，并与设计词表相等；
  - 加入 parity 拒绝例 `resolution_state: "resolved"`；
  - `verify_deletion_activity` 增加 `deleted_at` 参数，取"不早于该时刻的最早一条"，并加入"同一 ref 有两次删除"的用例。由于 S3 只能追加，可以新增函数，不改已有签名。
- **基线：** `f503b67`

### S2-Q-05 · Info · V-COV-1 只检查 V-ID 是否出现在 docstring 中

- **位置：** `tests/test_kos_vrow_coverage.py:23-33`、`:46-53`
- **现象：** 测试方法只要在 docstring 里写了某个 V-ID 就算覆盖，即使方法体是空的；vrows 也只做"列出即可"的单向检查，要到 S8 才做与 60 个 V-ID 的全等比较。这符合 phase doc 的写法，但强度有限。
- **建议：** 在 S8 全等比较的基础上，加一条规则："引用某个 V-ID 的测试方法至少含一个 `assert*` 调用"（用 ast 检查）。另外让每一步的 vrows 与 phase doc §3.2 该步的 V 行列相等，不只是"包含"。
- **基线：** `f503b67`

### S2-Q-06 · Info · 删除依据的台账版本，以及 RES-11 的创建时刻

- **位置：** `docs/assignments/KOS-WORKSPACE-001.md:1083-1084`（RES-10 的行取自 PR 头）、`:954-955`（RES-9 同样）、`:1049-1052`（RES-11 预登记）
- **现象：**
  - RES-10 删除时，谓词 4 比较的是未合并分支上的行，`main` 上该行为 null。Executor 已披露，也有非循环来源作补偿，但 phase doc 没有写明以哪个版本为准。
  - RES-11 的 `created_at` 是 10:40:00（`executor_clock`），平台 `branch_creation` `45099691632` 是 10:41:47 +08:00。
- **建议：**
  - S3 的 `--branch-delete-check` 和 §7.4 的人工核对都写明"以删除所在 PR 的头为准，并与平台 GET 交叉核对"；
  - 下一次 T3 reconcile 记下 RES-11 的平台创建时刻（与 RES-8 的做法相同），原来的行不改。
- **基线：** `f503b67`

### S2-Q-07 · Info · 证据和披露中的小出入

- **位置：** `docs/assignments/KOS-WORKSPACE-001.md:1069`（"RES-2..RES-9"，实际还包括 RES-10）；`/workspace/kw001/s2-work/tests-wb-*.log`（没有 Python 版本行）；`s2-work/t3/`（缺少 10:11 时刻的 `pulls/19` 原文）
- **建议：** 在 S3 的 History 追加一条更正（原条目不改）；以后的测试日志都先打印 `python3 --version`；凡是引用到的 GET，都保存当时的原文。
- **基线：** `f503b67`

---

## 9. S3 条件

| # | 条件 |
|---|---|
| S3-C-1 | 在 S3 History 中补记 S2 最终 head `ce5b126` 的全部 check：GitGuardian `110194941362`；`tests` run `36807483310`（`tests (3.10)` `110194948972`、`tests (3.12)` `110194948720`）。同时补记 squash `f503b67`（10:48:32 +08:00）和 push run `36807573512`（`110195233998` / `110195233799`）。RES-11 的 `pr_ref.head_sha` 填 `ce5b126c9b0271f006b103c76e136ef5c418e188`、`merge_commit` 填 `f503b67e6bda5fbf733cd01888b38a4c47aa43ce`，取值用非循环来源：`pulls/20`、activity push `45100022461`（before `69cbf76…` → after `ce5b126…`，10:47:21）、branches GET |
| S3-C-2 | 在 S3 PR 第一个提交的全部 check 绿之后，按 §4.2 / §7.4 人工核对，用 `git push origin --delete refs/heads/kos-workspace-001/r2-s2-schemas-lib`（不带 force）删除 RES-11。删除后核对 activity `branch_deletion` 的 `before` = `ce5b126…`。写回须在删除后 24h 内进入 `main`（T2） |
| S3-C-3 | T3 reconcile：在 **2026-10-02 10:48:32 +08:00** 前完成，并随 PR 合并进 `main`。7 个字段齐全，覆盖 RES-1..RES-11；RES-11 记下平台创建时刻 10:41:47（S2-Q-06） |
| S3-C-4 | 在 S3 merge 前，Human 就 S2-Q-01 选定处理方式（a / b / c）。S3 的 §6.2 第 7 行 dogfood 结果按选定方式记录。S3 起新写的 `release_evidence` 符合 S2 schema（除非 Human 另有决定） |
| S3-C-5 | 在 S3 merge 前，S2-Q-01..07 和 Architecture S2 的全部 finding 都按 M-03 处置，§7.4 第 9 项计数 = 0（108 + 新增）。按 D-13 (a)，在 S2-Q-01..05 处置完之前，R2 AUTH 对 S3 merge 为 `UNKNOWN` |
| S3-C-6 | S3 的范围：只改 S3 文件列 + W（+ SUPP-1 第 5、6 项）。`scripts/kos_workspace.py` **只追加**：`git diff f503b67 <head> -- scripts/kos_workspace.py` 中不应出现 `-` 行，已有签名不变。S2 的 6 个 schema 不在 S3 文件列中，S3 不得改它们。§6.2 第 5 行冻结路径零差异；`tests.yml` 仍用 SHA 固定 |
| S3-C-7 | `kos-ledger-check --digest` 在 `2c19376` 上复现 `16382c62f2f9446d1f35967969f351eeb56d79311d76c731613e6af023f6c40e`，结果记入 S3 证据（§7.4 第 3 项） |
| S3-C-8 | S3 的工具不得用 `remote_head_unverifiable`（exit 0）或其他 exit 0 的 token 表示任何无法核实的观察（S2-Q-03）；对 ls-remote 失败、ruleset 无法核实的情形，加上端到端负例 |
| S3-C-9 | 未经 Human 事先同意，不在 box 或用户电脑上新装任何工具或运行时（[H2] 第 2 项）；不建 worktree；派生节只同步 `current_phase` 和 Stage deps 的 R2 行（现在两处仍写"S2 进行中"，合并后已过时，是结构性的，由 S3 同步） |

---

## 10. 是否阻塞

- **S3 不受阻**，可以开始实施。
- **S3 merge 有条件：** 须先满足 S3-C-4 与 S3-C-5。依 D-13 (a)，S2-Q-01..05 指向共享库或台账规则，处置前 R2 AUTH 对 S3 merge 为 `UNKNOWN`。
- 没有发现违反安全规则的情形（没有越权删除，没有 fail-open 路径被实际使用，冻结路径零差异，没有新装软件）。

---

## 11. 边界声明

- 本报告只读：没有 commit、push、PR、merge 或任何 GitHub 写操作（只用了 `gh api` GET 和 `git fetch`）。没有接受 Decision，没有签发或消费 AUTH，也不构成任何 merge 或分支删除的授权。
- 没有在 box 上安装任何东西。本地验证只用了已有的 `/usr/bin/python3.13`、`~/.local/bin/python3.10`、`~/.local/bin/python3.12`。
- Architecture lane 的报告只核对了哈希，没有读内容。
- 没有修改 `/workspace/kw001/*`（只读查看了 `s2-work/` 和 `worktree list`）。scratch 放在 `/workspace/kos-ws-001-review/tmp-s2/`，写完报告后删除；`repo/` 保留。
- 所有时刻都按 Asia/Shanghai（+08:00）报告；Z 时刻已经换算。

---

## 收尾

- **已授权（依现有记录，不是由我授权）：**
  - S3 可以在 S3 文件列 + W 内实施（`AUTH-KOS-WORKSPACE-001-R2` + SUPP-1）；
  - S3 merge 可以走 M-S1..S9，但须满足 §3.1 的 merge 前条件，并且 finding 已处置；
  - RES-11 可以经 `AUTH-KOS-WORKSPACE-001-R2-BRANCH-DELETE` 按 §4.2 / §7.4 删除（M-S1..S9，T1）。
- **待授权：**
  - Human 为 S2-Q-01 选定处理方式（a / b / c；如果选 a，须明确认可改写已 released 行的证据字段）；
  - S2-Q-01..07 以及 Architecture S2 finding 的 M-03 处置；
  - 任何新装工具或运行时，都须 Human 事先同意。
- **Blocker：** 对 S3 开始，没有。对 S3 merge，在 S3-C-4 / S3-C-5 完成之前存在阻塞（D-13 (a)）。
