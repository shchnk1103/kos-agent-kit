# KOS-WORKSPACE-001 R2 S3 合并后 Quality 核验（PR #21，`f503b67 → a10cad9`）

| 项 | 值 |
|---|---|
| reviewer_ref | Grok Bot agent “KOS Quality Reviewer”（agent id `a5c8e452-45a6-436f-bd24-be2a3668c72d`），独立只读 Quality lane |
| 性质 | 合并后 Quality 核验（记录类）；不接受任何 Decision，不签发或消费任何 AUTH，不授权 merge 或分支删除 |
| 被审对象 | `main` `a10cad9a3dfc94bbd5363a55a27178c6ffb575a9`（PR #21 squash；PR head `d4b2b7f8c879bdbdc8978bb5f9dc550ed5226d3c`；3 个提交 `5b20359` / `02b64e4` / `d4b2b7f`；14 个文件，+3096 / −20）。主要文件（`a10cad9`，sha256 / git blob / 行数）：`scripts/kos_ledger_check.py` `10b3bc7e…c026b7` / `6be92b66…` / 863；`scripts/kos_workspace.py` `bd875e92…545a63` / `142ff2d3…` / 1977；`tests/test_kos_ledger_check.py` `f8ca7c00…836dca` / `ad525716…` / 787；Assignment `d0171e38…ba404a8` / `b80394d0…` / 1350；R2 证据 `564135c1…3d15b94` / `d261f1e9…` / 401；处置记录 `ce88bb35…870dffa` / `52ba0c90…` / 613；review 索引 `2d7b6d9f…e59ad1a13` / `61c8ea2b…` / 261 |
| 基线 | `f503b67e6bda5fbf733cd01888b38a4c47aa43ce`（S2 squash，PR #21 `base.sha`）；冻结路径基线 `d68d1d6da54c25878b719431c0b487104769337a`；phase doc Rev 4 sha256 `7e46d4411e407a3ef381417129dc21daf7f91cd11fc837152df44c78cc395b55`（`a10cad9` 上复算一致） |
| 日期 | 2026-10-01（Asia/Shanghai，+08:00）；取数 11:51–12:05 +08:00 |
| 取数方式 | 只读：`gh api` GET（pulls / issues timeline / activity / branches / runs / jobs / check-runs / commits）、`git fetch`、`git show` / `git diff` / `git archive`（本人 clone `/workspace/kos-ws-001-review/repo`）；在 `tmp-s3/` scratch 中用已有解释器 3.13.5 / 3.10.21 / 3.12.14 运行测试、dogfood、validator 与变异测试；只读 `/workspace/kw001/s3-work/` 原始证据。未改执行方任何文件 |
| 证据等级 | 平台 GET 与 git 对象为一手证据；本地测试 / dogfood / 变异测试为本人复现；Executor 的 box 会话输出（`s3-work/`）为 `Executor-recorded`，本人只核对其内容与平台一手证据一致 |
| 没能核验 | ① 11:07 Human 确认的聊天原文（只核到 [H3] 文件 sha256 与 History 的逐字转录一致）；② Executor 会话内命令的实际执行环境（只能依据 `s3-work/` 日志与平台 activity 对照）；③ Architecture lane 的 S2 报告内容（按要求只核 hash，未读正文）；④ GitGuardian 扫描内容（只核 check-run 结论） |
| 独立性 | 本人未参与 S3 的实现、提交或合并；S2 Quality 报告为本人所写，已在 S3 中原字节落库（见 §3）。是否满足 required-independent 由 Human 判定 |

## §1 结论

**Bounded Pass with conditions。**

S3 的交付与 PR #21 的合并在只读核验范围内与声称一致：
- diff 只落在 S3 文件列、W 与 SUPP-1 第 5、6 项所列位置；`kos_workspace.py` 只追加（0 删除行）；S2 的 6 个 schema、S2 测试、冻结路径与 `tests.yml` 零差异。
- 本地 3.13.5、3.10.21、3.12.14 与 hosted 3.10.21、3.12.14 各 `Ran 142 tests`，均 OK。
- S2-Q-01..04 的必做修复均有实现和测试：
  - 5 个 S2-Q-02 负例对应的变异全部被杀死；
  - 谓词 3 的 N-1 修复（private + `owner.type: User`）的核心变异全部被杀死；
  - N-2 改为取删除时刻及之后的最早一条，`>=` 与 `min` 的变异均被杀死；
  - 所有代码路径都不发出 KOS3527。
- 决策一 (a) 的规范化只改了 `method`、`summary`、`executor_statement`；9 个原对象在 History 中逐字保留，JSON 与文本都相等。
- RES-11 以 `git push origin --delete` 删除，activity `45103069874` 的 `before` = `ce5b126…`，11:37:20 删除、11:48:05 写回合并，在 24h 内。
- T3 在期限前合并，7 个字段，覆盖 RES-1..11。
- 处置记录 122 个 ID 互不重复，各处置一次，未处置数为 0。
- 无 force-push，无新安装，无 worktree。

“Bounded”的原因：
- 共 8 条新 finding（Low 4、Info 4），无 Major / Medium。其中 S3-Q-01..05 按 D-13 (a) 指向共享库或台账规则。M-03 处置之前，R2 AUTH 对后续 merge（S4 merge）为 `UNKNOWN`。
- 变异测试有 10 个非等价变异存活。涉及 V-L01-26 明文列出的 `created_at_source`、V-L01-19 的 75% 边界、V-L01-22 的 T3 缺失 reconcile、discover 失败的退出 2，以及 receipt 自身的 `exit_code`。
- `--registration` 存在两处实现问题：对本 Assignment 恒为 exit 1；整条历史都读不到时 fail-open。
- History 中“决策二”条目添加了 [H3] 原文里没有的失效条款。

**S4 不被阻断，可以开始。** S4 的合并与 RES-12 的删除受 §9 条件约束（S4-C-5）。

## §2 上一轮条件（S2 报告 S3-C-1..9）状态

| 条件 | 状态 | 证据 |
|---|---|---|
| S3-C-1 S2 head 检查记录；RES-11 `pr_ref` 非循环来源 | **满足** | History L1174–1179 记 GitGuardian `110194941362`、run `36807483310`（3.10 `110194948972` / 3.12 `110194948720`）、squash `f503b67`、push run `36807573512`（`110195233799` / `110195233998`）；本人 GET `runs/36807573512/jobs` 复核两个 job ID 与 head `f503b67`。L1180–1186 `pr_ref` = `ce5b126…` / `f503b67…`，来源为 `pulls/20` `head.sha`、activity push `45100022461`（before `69cbf76…`，after `ce5b126…`，10:47:21 +08:00）、`branches` GET 200；`s3-work/t3/pulls20.raw`、`activity_res11.raw`、`branch_kos-workspace-001_r2-s2-schemas-lib.raw` 原文在 |
| S3-C-2 RES-11 用 `git push origin --delete` 删除，activity before = `ce5b126`，24h 内写回 | **满足** | `s3-work/res11/do.sh` 只含 `git push origin --delete refs/heads/…`（无 force 参数），`do.log` rc=0，`delete.out` 为 ` - [deleted]`；平台 activity `45103069874` `branch_deletion`，timestamp 03:37:20Z = **11:37:20 +08:00**，`before` `ce5b126c9b0271f006b103c76e136ef5c418e188`，actor `shchnk1103`（本人 GET 复核）；发生在第一个 head `5b20359` 全部 check 绿之后（GitGuardian 11:35:51，tests 11:36:21）。写回提交 `02b64e4`（11:41:55），随 squash 在 11:48:05 进入 `main`，相距 10 分 45 秒 |
| S3-C-3 T3（< 2026-10-02 10:48:32 +08:00）、合并、7 字段、RES-1..11、RES-11 平台创建时刻 | **满足** | History L1187–1209：表头 7 列（res_id / recorded_state / observed / drift / observer / observed_at / method），11 行 RES-1..11，observed_at 11:28:09；RES-11 平台创建时刻 10:41:47（activity `45099691632`）。`s3-work/t3/observed.tsv`、`heads.txt`、`wt.txt`、`obs_start.txt` 11:28:09 与表一致；随 `a10cad9` 在 11:48:05 合并，早于期限 |
| S3-C-4 S2-Q-01 由 Human 在合并前选定；S3 起新 `release_evidence` 合 schema | **满足** | [H3]（sha256 `fb773cb1…7918`，3936 B，blob `255c5495…`）决策一 (a)，11:07 确认（History L1168），早于合并 11:48:05；RES-11 新 `release_evidence`（`method: receipt`，`executor_statement`）以及规范化后的 RES-2..10，本人以 `evaluate_ledger_row` 逐行评估均无错误；`interpret_extensions(accept_proposed=True)` 无 `extension_schema_invalid`（dogfood `--closeout` 正常给出 exit 1 而非 2） |
| S3-C-5 未处置 finding 数为 0（含 Architecture S2），合并前 | **满足** | 处置记录“§6 追加 6”自第一个提交 `5b20359` 即在（`5b20359..d4b2b7f` 只改 Assignment 与证据文件）；本人按正则从“§6 追加 3”起重数：**122** 个 ID，122 个互不重复，无重复处置，全部为 `fix`；本节 14 项 = R2S2-01..07（Major 1 / Minor 3 / Note 3）+ S2-Q-01..07（Medium 1 / Low 2 / Info 4），与本人 S2 报告的严重度一致 |
| S3-C-6 `kos_workspace.py` 只追加；S2 6 schema 不变；冻结路径零差异；`tests.yml` SHA 固定 | **满足**（附 Info S3-Q-05） | `git diff f503b67 a10cad9 -- scripts/kos_workspace.py` 只有一个 hunk `@@ -1755,0 +1756,222 @@`，删除行 0；`git diff --quiet f503b67 a10cad9 -- schemas/ …` rc 0；对 `d68d1d6` 的 §6.2 第 5 行路径 rc 0；`git diff --check` 无输出；`tests.yml` L20–21 仍为 `actions/checkout@3d3c42e5…`、`actions/setup-python@5fda3b95…`，8 个 job 日志一致 |
| S3-C-7 `--digest` 复算 `16382c62…` | **满足** | 本人 `--digest --at-commit 2c19376 --accept-proposed` → `16382c62f2f9446d1f35967969f351eeb56d79311d76c731613e6af023f6c40e`（8 行，`non_authoritative: true`）；不带 `--accept-proposed` → exit 2 `extension_version_unsupported`；直接调用 `kw.rows_digest` 结果相同 |
| S3-C-8 无表示无法核实观察的 exit-0 token；ls-remote 失败、ruleset 无法核实两个端到端负例 | **满足（按条件原文）**；残余见 S3-Q-01、S3-Q-02 | 码表 exit-0 token 只有 `proposed_version_non_authoritative`、`orphan_reported`、`remote_head_unverifiable`（KOS3527）；所有字面量与动态 token 路径都不产生 KOS3527（`diag()` 对未知 token 抛 KeyError，receipt token 来自 Diagnostic）；`test_kos_ledger_check.py` L481、L519、L740–752 断言不发出、不引用。端到端：`test_live_reconcile_ls_remote_failure_exits_2`、`test_unverifiable_ruleset_and_failed_ls_remote_exit_2`；变异 `RC-lsremote-fail-absent` 被杀死。KOS3527 表项保持 exit 0，由 S7（V-REG-1）处理（S2-Q-03 carried），本人判定符合条件 8，因为条件针对“表示”无法核实的观察，而该 token 从不被用来表示任何观察 |
| S3-C-9 无安装、无 worktree，只同步 `current_phase` 与 Stage deps R2 行 | **满足** | `~/.local/bin`、`~/.local/share/uv/python` 最新 mtime 为 09:43:34（早于 S3）；`/usr/local`、`/opt`、`~/.pyenv` 无 10:49 之后的文件；全盘无 10:49 之后新增的 `*.dist-info` / `*.egg-info` / `*/bin/*` 可执行文件；dpkg 最后记录 2026-09-16，apt history 2026-09-17；`uv python list --only-installed` 只有 3.13.5 / 3.12.14 / 3.10.21。唯一的新 mtime 是 `~/.cache/uv/interpreter-v4/…` 的 3 个 msgpack（10:51:46），时间对应本人 S2 核验中执行的 `uv python list`（解释器信息缓存，不是安装），本次重跑未再变更。`git -C /workspace/kw001/kos-agent-kit worktree list` 只有主 worktree；`/workspace/kw001/wt-*` 不存在。envelope 只改 `current_phase`、`updated_at` 与 `kos.resource-ledger`；派生节改动为 Current Status 镜像 4 行（W）、Resource Ledger 表与省略列声明（W）、Stage deps R2 行（SUPP-1 第 5 项）、History 追加 |

## §3 核对表

| # | 核对 | 结果 | 证据 |
|---|---|---|---|
| 1 | PR #21 事实 | 一致 | `pulls/21`：`merged: true`，`merged_at` 03:48:05Z = **11:48:05 +08:00**，`head.sha` `d4b2b7f…`，`merge_commit_sha` `a10cad9…`，`base.sha` `f503b67…`；`main` = `a10cad9`（parent `f503b67`）；3 个提交 `5b20359`（11:35:20）→ `02b64e4`（11:41:55）→ `d4b2b7f`（11:46:48） |
| 2 | 无 force-push | 确认 | `issues/21/timeline` 只有 committed ×3、merged、closed，无 `head_ref_force_pushed`；activity push `45103342878`（`5b20359 → 02b64e4`，11:41:56）与 `45103632867`（`02b64e4 → d4b2b7f`，11:46:49）均为快进；`branch_creation` `45102952840`（11:35:21 → `5b20359`）；`pr_merge` `45103707680`（`f503b67 → a10cad9`） |
| 3 | 分支现状（12:03 GET） | 一致 | 远端分支只有 `main` `a10cad9` 与 `kos-workspace-001/r2-s3-ledger-check` `d4b2b7f`（`protected: false`，RES-12 按 M-S3 保留）；RES-11 分支 404 |
| 4 | diff 范围 | 在 S3 文件列 + W + SUPP-1 第 5、6 项内 | 14 个文件：S3 文件列 7 个（`kos_ledger_check.py`、`kos_workspace.py`、`test_kos_ledger_check.py`、`kos_ledger_{world,observations,events}.json`、`kos_workspace_vrows.json`）；W 2 个（Assignment、R2 证据只追加 +111/−0）；SUPP-1 第 6 项 5 个（两份 S2 报告新增、索引 +23/−0、处置记录 +42/−0、[H3] 原文 +33）。phase-R2 Decision、AUTH、phase doc、设计、plan 均零差异 |
| 5 | 落库的 S2 报告 | 原字节 | Quality：sha256 `52cd34e1…f86f6`、35619 B、blob `eb62cea2…`，与本人文件一致；Architecture：sha256 `918d57a6b958b5c6a460a1842552c82075fa03102b2d8d4d4640fe6f3cb583c9`、29676 B、blob `71bafe04…`，与 box 源文件 hash 一致（只核 hash，未读正文）；索引表的两条 mtime（11:02:01 / 11:05:01）与源文件一致 |
| 6 | [H3] | 一致 | sha256 `fb773cb1e2d8ede55e875306e15cf8466e749b77a050784f79ad112af30b7918`，3936 B；History L1168–1173 的逐字转录与之对应 |
| 7 | 决策一 (a) 规范化 | 只改许可的内容；原文逐字保留 | envelope diff：RES-2/3/4/5 `platform_event`、RES-6/7 `hosting_api`、RES-8/9/10 `receipt`；`released_by` / `observed_at` / `evidence_ref` 不变；RES-2/3/4/6/7 的 `summary` = 原 `method` 文本；RES-5/8/9/10 只把命令短语替换为指向 `executor_statement`，与 History L1210–1218 描述逐处一致；kind / host / locator / retention / state 不变，不触发 `resource_ledger_changed`（phase doc L426）。History L1219–1231 的 9 个原对象，解析后与 `f503b67` 上的值 JSON 相等，`json.dumps` 文本也相等。[H3] 写的是“RES-2..11”，Executor 规范化 RES-2..10，RES-11 从一开始就按枚举写（L1218），二者一致 |
| 8 | 决策二 | 基本一致；附 S3-Q-07 | SUPP-1 保留，无新补充条款；History L1233–1234 另加了一条 [H3] 中没有的失效条款（S3-Q-07） |
| 9 | RES-12 登记 | 一致；附注 | 第一个推送提交 `5b20359` 中已有 RES-12 行（`registered_in_first_commit: true`，本人 `--registration` 复现）；`pr_ref.number` 21，`head_sha` / `merge_commit` 为 null（由 S4 补齐）；`created_at` 11:15:53（`executor_clock`，本地 reflog），平台创建时刻 11:35:21 记在 History L1313–1319（S2-Q-06 的做法，已披露） |
| 10 | 证据文件 sha256 表 | 7/7 一致 | 本人在 `a10cad9` 上复算的 7 个文件字节数与 sha256 均与证据 §1 一致 |
| 11 | 本地测试 | 142 OK ×3 | `bash tests/run.sh`，PATH 前置符号链接：3.13.5 / 3.10.21 / 3.12.14 各 `Ran 142 tests … OK`，exit 0 |
| 12 | V 行覆盖 | 完整 | `kos_workspace_vrows.json` 的 `S3` 列表 13 个 ID，加上 S2 列表中的 V-L01-25，等于 phase doc L139 的 V 列；每个 ID 至少被一个测试 docstring 引用；`test_vrow_tests_contain_assertions`（S2-Q-05）存在 |
| 13 | scratch-root validator（as-of 11:50） | 与 S2 相同 | 基线只有 `KOS2006`；issuer → `KOS2437`；supersedes PLAN-2 → `KOS2436`；as-of 2027 → `KOS2293` ×2；binding TODO → `KOS2219` + `KOS2290`；`plan_only` → `KOS2437` |
| 14 | dogfood（本人，as-of 11:50） | 与证据一致 | `--closeout` exit 1：`row_not_terminal` RES-1、RES-12，另 3 条 KOS3418，`non_authoritative: true`（§6.2 第 7 行期望）；`--consistency` exit 0（12 行，11 列，声明省略 `created_at_source` / `pr_ref` / `release_evidence`）；`--ready` exit 0；`--size` exit 0（24219 B < 49152）；`--registration --branch …r2-s3-ledger-check` exit 1，只有 `registration_rewritten` RES-2（`d68d1d6`：22:15:00 → 22:22:40），`registered_in_first_commit: true` |
| 15 | 处置计数 | 122 / 0 | 见 §2 S3-C-5；Assignment Residuals 行与“§6 追加 6 / 计数”一致 |
| 16 | 证据文件、索引、处置记录只追加 | 是 | numstat：证据 111/0，索引 23/0，处置 42/0 |

## §4 V 行测试充分性（变异测试）

方法：在 `tmp-s3/mut/w`（`a10cad9` 归档副本）中对 `scripts/kos_workspace.py` 或 `scripts/kos_ledger_check.py` 各做一次单字符串替换（替换目标须恰好出现一次），然后运行 `python3 -m unittest tests.test_kos_ledger_check tests.test_kos_workspace_schemas tests.test_kos_vrow_coverage`（基线 64 个测试，OK）。

结果：
- 共 70 个变异，1 个无效（`N2-no-mismatch` 的目标文本在 S2 原函数中也出现，共 2 处）；有效 69 个，杀死 54 个，存活 15 个。
- 存活的 15 个中有 5 个判为等价：
  - `CO-released-noevidence`、`CO-transferred-partial`、`CO-retained-keep`：schema 先拒绝，经 CLI 无法到达；本人以 `evaluate_ledger_row` 验证；
  - `CO-skew-ge`：秒粒度下等价；
  - `P3-lenient-403`：只影响 `observed.n1_item3` 注记，不影响结果和 token。
- **非等价变异 64 个，杀死 54 个（84%），存活 10 个。**

| V 行 / 修复项 | 被杀死的变异 | 存活（非等价） |
|---|---|---|
| R2S2-01 谓词 3 N-1（private + User） | `P3-drop-private`、`P3-drop-ownertype`、`P3-owner-any`、`P3-no-override`、`P3-unknown-as-fail`、`P3-no-bodies`、`rdiag-drop-unknown` | `P3-no-reexit`（删掉 `kos_workspace.py:1879` 对 receipt `exit_code` 的重算后，N-1 负例 receipt 的 `exit_code` 仍为 0，工具的退出码仍为 2，测试没有断言 receipt 自身的 `exit_code`） |
| S2-Q-02 五个负例 | `Q02-issuer-casefold`、`Q02-supersedes-status`、`Q02-host`、`Q02-protected-null`、`Q02-merged-flag`（**5/5**） | — |
| R2S2-02 / S2-Q-04 N-2 | `N2-strict-gt`（`>=`→`>`）、`N2-max`、`N2-no-filter`、`BDC-mismatch-silent`、`BDC-activity-unverif-silent` | `CLI-activity-alone`（`--activity` 单独给出时不再报 usage，`kos_ledger_check.py:772–773`） |
| R2S2-05 symlink | `SYM-file-skip`、`SYM-dir-skip`、`SYM-2106-as-2107` | `SYM-root-skip`（records root 本身是 symlink，`kos_workspace.py:1944`） |
| S2-Q-03 码表 | `CODE-rewritten-exit0`、`CODE-obsinvalid-exit1`、`CODE-drift-exit0` | — |
| V-L01-1 / 2 `--closeout` | `CO-retained-until-lt` | `CO-unresolved-state`（只有 `resolution_state: "unresolved"`、无 null 字段时不再报 `row_unresolved_field`，`kos_ledger_check.py:206`；schema 接受这种行） |
| V-L01-23 24h 豁免 | `CO-24h-noexempt`、`CO-exempt-evidence`、`CO-skew-off` | `CO-24h-le`（恰好 24h 的边界） |
| V-L01-7 / 21 `--reconcile` | `RC-unobs-none`、`RC-suggest-released`、`RC-no-deltime`、`RC-no-unreg`、`RC-released-present-ok`、`RC-lsremote-fail-absent`、`RC-obs-validation`、`CODE-drift-exit0` | `RC-discover-fail-silent`（`git ls-remote --heads` 失败时不报 `hosting_observation_unavailable`，`kos_ledger_check.py:326`，结果会以 exit 0 漏报未登记资源） |
| V-L01-18 `--consistency` | `CS-omitted-ignored`、`CS-no-undeclared`、`CS-no-cell`、`CS-no-rowset`、`CS-retention-json`（5/5） | — |
| V-L01-17 `--digest` | `DG-no-version-gate`、`DG-nonauth-off` | — |
| V-L01-19 `--size` | `SZ-off` | `SZ-gt`（V-L01-19 明文为“≥ 75%”，等号边界没有测，`kos_ledger_check.py:537`） |
| V-L01-22 `--timeliness` | `TL-T2-ge`、`TL-T3-ge`、`TL-T2-missing-ok`、`TL-deltime-noflag` | `TL-T3-missing-ok`（合并后一直没有 reconcile、as-of 已过期限，`:586`）；`TL-writeback-before`（早于删除的写回被计入，`:573`） |
| V-L01-26 `--registration` | `RG-no-rewritten`、`RG-no-late`、`RG-head-instead-first` | `RG-source-ignored`（只改 `created_at_source` 不再报，`:633`；V-L01-26 明文包含 `created_at_source`） |
| V-L02-4 `--ready` | `RDY-skip` | — |
| V-MIG-1 | `MIG-skip-off`、`PROF-check-off` | — |
| V-L01-25（CLI）usage | `CLI-usage-exit2` | `CLI-activity-alone`（同上） |

结论：本步重点（N-1 修复、5 个新负例、N-2、KOS3527 不发出）的测试有效。存活变异集中在边界值和次要路径，归入 S3-Q-01。

## §5 偏差

| 偏差 | 来源 | 严重度 | 违反安全规则 | 需 Human | 阻断 S4 |
|---|---|---|---|---|---|
| D-1 `02b64e4` 的 `updated_at` 11:42:00 晚于提交时刻 11:41:55，dogfood as-of 写成 11:43:00；由 `d4b2b7f` 改为 11:46:00（≤ 提交时刻 11:46:48），并以 as-of 11:46:00 重跑 | 已披露（证据 §8 末条） | Info | 否：只追加新提交更正，已推送的提交未改写（timeline 与 activity 均为快进，见 §3 第 2 行） | 否 | 否 |
| D-2 `--registration` 对 RES-2 报 `registration_rewritten`（`d68d1d6` 中的 R1 历史更正） | 已披露（证据 §3） | Low → **S3-Q-03** | 否 | 只有改规则时才需要（M-03 处置即可接受为已知例外） | 否（S4 证据须按 token 判读，见 S4-C-6） |
| D-3 `--closeout` exit 1（RES-1、RES-12 为 live） | 已披露 | Info（符合 §6.2 第 7 行；RES-12 按 M-S3 保留） | 否 | 否 | 否 |
| D-4 `reconcile_report.observed_at` 为 UTC（`kos_ledger_check.py:328` `datetime.now(timezone.utc)`） | 已披露 | Info（ISO 8601 带偏移，符合 schema；向 Human 展示时须换算为 +08:00） | 否 | 否 | 否 |
| D-5 派生表省略 `created_at_source` 与 `pr_ref` 两列 | 已披露（History L1242–1245） | Info（W 内的说明补充，`--consistency` 依声明比较；本人复现 exit 0） | 否 | 否 | 否 |
| U-1 `--registration` 在整条历史都读不到 Assignment 时 fail-open | 未披露 | Low → **S3-Q-02** | 否（工具只读，不是删除依据）；但与条件 8 的本意相悖 | 否 | 否 |
| U-2 谓词 3 的覆盖会掩盖同谓词的其他 fail token | 未披露 | Info → **S3-Q-04** | 否（仍阻断，exit 1 变成 2） | 否 | 否 |
| U-3 S3 代码位于 main guard 之后，且在 import 时改写 S2 的码表 | 未披露 | Info → **S3-Q-05** | 否 | 否 | 否 |
| U-4 `--size` 没有版本门槛，且 `non_authoritative: false` | 未披露（披露 ⑥ 写“版本门槛仍在”，对 `--size` 不成立） | Info → **S3-Q-06** | 否 | 否 | 否 |
| U-5 History“决策二”条目加了 [H3] 中没有的失效条款 | 未披露 | Low → **S3-Q-07** | 否（是收紧而非扩大）；但属于记录归属不准确 | 若要使该条款有约束力，需要 Human 确认 | 否 |
| U-6 证据中的小误差（`d68d1d6` 标作“R1 写回”；测试日志只有摘要） | 未披露 | Info → **S3-Q-08** | 否 | 否 | 否 |

## §6 CI

| Run | 事件 | head | tests (3.10) | tests (3.12) | GitGuardian | 时间（+08:00） |
|---|---|---|---|---|---|---|
| 36811225721 | pull_request | `5b20359` | 110206495422 ✓ | 110206495675 ✓ | 110206530109 ✓ | 11:35:40–11:36:22 |
| 36811712079 | pull_request | `02b64e4` | 110207989635 ✓ | 110207989781 ✓ | 110207985139 ✓ | 11:42:01–11:42:40 |
| 36812085150 | pull_request | `d4b2b7f`（最终 head） | 110209137244 ✓（完成 11:47:34） | 110209137520 ✓（11:47:30） | 110209152141 ✓（11:47:00） | 11:46:55–11:47:34 |
| 36812181184 | push | `a10cad9` | 110209431426 ✓ | 110209431214 ✓ | — | 11:48:10–11:49:28 |

- 所有 run 的 `run_attempt` 都是 1，结论都是 success。
- 最终 head 的全部 check 在合并（11:48:05）之前完成。
- 8 个 job 日志都打印 CPython 3.10.21 / 3.12.14，`Ran 142 tests` OK。
- push 日志中可见 `a10cad9a3dfc94bbd5363a55a27178c6ffb575a9`（每个日志 4 处）。
- 所有 job 都使用 `actions/checkout@3d3c42e5…` 与 `actions/setup-python@5fda3b95…`，`.github/` 零差异。

## §7 证据完整性

- **齐全的部分：**
  - `s3-work/t3/`：26 个原文件，含 7 字段 T3 的所有输入、两个 S2 run 及其 jobs、`ce5b126` 的 check-runs；
  - `s3-work/res11/`：`pre.py`、`do.sh`、`do.log`、删除前 4 个 GET 原文、`delete.out`、删除后 404、`issue20_events.raw`、`act.raw`；
  - `s3-work/postdel/`：删除后 reconcile 与 RES-12 GET；
  - dogfood 的 5 个 JSON（11:46:32）、`check74.log`、`scratch.log`、`negatives.log`。
  - 以上与平台一手证据（activity、timeline、runs）逐项一致。
- **缺口：**
  - 最终 head `d4b2b7f` 的 check、squash `a10cad9` 与 push run 没有写进 S3 的记录（History L1320 写明“由 S4 补记”）→ S4-C-1；
  - `tests-3.1x.log` 只有 3 行摘要（版本、`Ran`、`OK`），不是完整输出。首行打印版本这一 S2-Q-07 要求已满足 → S3-Q-08；
  - `--branch-delete-check RES-11` 冒烟（`smoke-bdc-res11.json`，11:32:52）按 [H3] 只作冒烟，不作证据，处理正确。

## §8 新 finding

| ID | 严重度 | 位置（`a10cad9`） | 说明 | 建议 | 基线 | D-13 (a) 指向 |
|---|---|---|---|---|---|---|
| **S3-Q-01** | Low | `tests/test_kos_ledger_check.py`（整体）；涉及 `scripts/kos_workspace.py:1879`、`:1944`；`scripts/kos_ledger_check.py:206`、`:326`、`:537`、`:573`、`:586`、`:633`、`:772–773` | 有 10 个非等价变异存活（§4）。其中 4 处是 phase doc V 行明文写出的条件：V-L01-26 的 `created_at_source`；V-L01-19 的“≥ 75%”等号边界；V-L01-22 中 T3 缺失 reconcile 时视为逾期；V-L01-2 的“未解析”（只有 `resolution_state: "unresolved"`）。另有 2 处与条件 8 和 R2S2-05 相关：discover 失败须 exit 2；records root 本身是 symlink。还有 receipt 自身 `exit_code` 的重算 | 补测试：①只改 `created_at_source` → `registration_rewritten`；②envelope 恰为 75% → `envelope_size_budget`；③合并后无 reconcile、as-of > 期限 → `reconcile_overdue`；④只有 `resolution_state: "unresolved"` → `row_unresolved_field`；⑤`ls-remote --heads` 失败 → exit 2；⑥records root 为 symlink → `record_unreadable`；⑦N-1 负例断言 `receipt["exit_code"] == 2`；⑧恰好 24h 的 closeout 边界、早于删除的写回、`--activity` 单独给出 → 64。落在哪一步由 M-03 处置决定（S4 文件列不含本测试文件时 carried 到含它的步骤） | `f503b67 → a10cad9` | 部分指向共享库（`kos_workspace.py:1879`、`:1944`）→ 是 |
| **S3-Q-02** | Low | `scripts/kos_ledger_check.py:597–600`（`ledger_rows_at` 在 `git show` 失败时返回 `{}`）、`:611–641` | `--registration` 不区分“该提交尚无此文件”和“路径错误或文件读不到”。本人实测 `--assignment-path docs/assignments/NOPE.md` → exit 0，`rows_on_default: 0`，没有任何 token。这是用 exit 0 表示了一个无法核实的观察，与 S3-C-8 的本意相悖（条件原文针对 token，因此 §2 仍判满足） | 默认分支历史中没有任何提交能读到该路径时，报 `record_unreadable`（exit 2）；或在首次出现之后读不到时报错。另补负例 | `f503b67 → a10cad9` | 台账规则（T0 / V-L01-26 的实现）→ 是 |
| **S3-Q-03** | Low | `scripts/kos_ledger_check.py:633–637`；Assignment RES-2（`d68d1d6` 中 22:15:00 → 22:22:40） | 按 V-L01-26 的字面，`--registration` 对 KOS-WORKSPACE-001 **永远** exit 1（L-01 采用前的 R1 历史更正）。S4–S10 的任何 `--registration` 结果都无法再用退出码判断，`registered_late` 只能靠读 token 发现 | M-03 二选一：(a) 接受为已知例外，在处置记录中写明“本 Assignment 的 `--registration` 按 token 判读，RES-2 @ `d68d1d6` 为唯一允许的 `registration_rewritten`”；(b) 在 S7（契约登记）引入采用基线，例如只检查采用 commit 之后的改写。若选 (b)，因为改变了 V-L01-26 的语义，需要 Human 确认 | `f503b67 → a10cad9` | 台账规则 → 是 |
| **S3-Q-04** | Info | `scripts/kos_workspace.py:1869–1876` | `evaluate_branch_delete_checked` 遇到精确的 403 且非 private + User 时，整体覆盖谓词 3 的 `result` / `token`。如果同一谓词还有 `default_or_protected_branch`（exit 1），会被改写为 `branch_rules_unverifiable`（exit 2），原因被掩盖（仍然阻断） | 在 `observed` 中保留原 token（例如 `prior_token`），或只在原结果为 pass 时覆盖；补一个“protected + public + 403”的用例 | `f503b67 → a10cad9` | 共享库 → 是 |
| **S3-Q-05** | Info | `scripts/kos_workspace.py:1754–1755`（`if __name__ == "__main__": sys.exit(main())`）之后的 `:1758–1977`；`:1775–1779` | S3 代码追加在 main guard 之后。把该文件作为脚本运行时，S3 的常量和函数不会加载。`:1775–1779` 在 import 时改写 S2 已有的 `CODES` / `TOKEN_TO_CODE`（有冲突保护）。这符合“0 删除行、签名不变”的字面，但已超出“只追加常量与函数”的直观含义 | S7（V-REG-1）把 S3 码并入码表正文，并把追加区移到 main guard 之前；在此之前，任何脚本入口都不得依赖 S3 码 | `f503b67 → a10cad9` | 共享库 → 是 |
| **S3-Q-06** | Info | `scripts/kos_ledger_check.py:530–539`、`:22`、`:795–797`；证据 §8 / History L1246 起的披露 ⑥ | `--size` 不检查扩展版本：对 `"1.0-proposed"` 的 ledger，不带 `--accept-proposed` 也给出 exit 0，且 `non_authoritative: false`（本人实测）。这与模块 docstring L22 以及披露 ⑥ 的“版本门槛仍在”不符（门槛只对 `--digest` 成立） | 让 `--size` 在 proposed 版本下置 `non_authoritative: true`，或在 docstring 和证据中更正“只有 digest 有版本门槛” | `f503b67 → a10cad9` | 否（S3 工具输出标记） |
| **S3-Q-07** | Low | `docs/assignments/KOS-WORKSPACE-001.md` L1233–1234 | “决策二（[H3] 决策二）”条目写入“SUPP-1 第 5、6 项随 `AUTH-KOS-WORKSPACE-001-R2` 到期或消费一同失效”。[H3] L22–23 与 SUPP-1 原文（phase-R2 approval L93–101）都没有这一条，属于把 Executor 的解读记在了 Human 决定名下。该条款是收紧而非扩大，不构成越权 | 在 S4 的 History 中追加更正（原条目不改）：标明这是 Executor 的解读，没有约束力；如果希望它成为规则，交 Human 确认 | `f503b67 → a10cad9` | 否 |
| **S3-Q-08** | Info | 证据文件 L335；`/workspace/kw001/s3-work/tests-3.1{0,2,3}.log`；Assignment `current_phase` / Stage deps R2 行 | ①L335 把 `d68d1d6` 写作“R1 写回”，实际是 R1 closeout（PR #16，其中含 RES-2 的更正）；②三个测试日志只保留摘要；③合并后 `main` 上的 `current_phase` 与 Stage deps 仍写“S3 进行中，S4 not started”（结构使然，由 S4 同步） | S4 History 更正①；S4 起保存完整测试输出（首行仍打印版本）；S4 按 SUPP-1 第 5 项同步③ | `f503b67 → a10cad9` | 否 |

严重度分布：Major 0、Medium 0、Low 4（S3-Q-01、02、03、07）、Info 4（S3-Q-04、05、06、08）。S3-Q-01..05 指向共享库或台账规则。按 D-13 (a)，在 M-03 处置之前，R2 AUTH 对后续 merge 为 `UNKNOWN`。

## §9 S4 条件

1. **S4-C-1：补记 S3 的 check。** 在 S4 History 中补记以下内容：
   - S3 最终 head `d4b2b7f8c879bdbdc8978bb5f9dc550ed5226d3c` 的全部 check：GitGuardian `110209152141`（11:47:00）；run `36812085150`，3.10 `110209137244`、3.12 `110209137520`；均早于合并时刻；
   - 中间 head `02b64e4` 的 run `36811712079`；
   - squash `a10cad9a3dfc94bbd5363a55a27178c6ffb575a9`（11:48:05，`--match-head-commit`，不带 `--delete-branch`）；
   - push run `36812181184`（3.10 `110209431426`、3.12 `110209431214`）。
2. **S4-C-2：补齐 RES-12 `pr_ref`。** 删除 RES-12 之前，`pr_ref.head_sha` 填 `d4b2b7f…`，`merge_commit` 填 `a10cad9…`，取自非循环来源：
   - `pulls/21`；
   - 该 ref 的 activity（push `45103632867`：before `02b64e4…`，after `d4b2b7f…`；creation `45102952840`）；
   - `branches` GET。
3. **S4-C-3：删除 RES-12。** 在 S4 PR 第一个推送提交的全部 check 绿之后，按 §4.2 以 `git push origin --delete refs/heads/kos-workspace-001/r2-s3-ledger-check` 删除。
   - 依据仍是 §7.4 人工核对；
   - 按 phase doc L248–250，另附 `--branch-delete-check RES-12 --accept-proposed` 输出作辅助证据，并带 `--activity` / `--deleted-at`；
   - 人工核对与工具输出不一致即停止；
   - 删除后 activity 取删除开始时刻及之后的最早一条，`before` 须等于 `d4b2b7f…`；
   - T2：写回须在删除后 24h 内合并进 `main`。
4. **S4-C-4：T3 reconcile。** 在 **2026-10-02 11:48:05 +08:00** 之前合并：
   - 7 个字段，覆盖 RES-1..12（以及 S4 登记的新行）；
   - 记下 RES-12 的平台创建时刻 11:35:21（activity `45102952840`）；
   - 时间统一按 +08:00 展示（UTC 值须换算）。
5. **S4-C-5：处置 S3 finding。** 两条 lane 的 S3 finding（本报告 S3-Q-01..08 与 Architecture S3 报告中的 finding）须在 S4 合并之前、且在 RES-12 删除前（finding 类 trigger）按 M-03 处置完毕。
   - 重新计数：122 加上 S3 的条数，未处置数为 0；
   - D-13 (a)：S3-Q-01..05 处置前，R2 AUTH 对 S4 merge 为 `UNKNOWN`；
   - S3-Q-03 若选择改规则，需要 Human 确认。
6. **S4-C-6：`--registration` 按 token 判读。** 在 S3-Q-03 处置之前，S4 证据中的 `--registration` 结果按 token 判读：除 RES-2 @ `d68d1d6` 的 `registration_rewritten` 外不得有其他 token；S4 分支须 `registered_in_first_commit: true`。
7. **S4-C-7：范围。**
   - diff 限于 S4 文件列、W 与 SUPP-1 第 5、6 项；
   - `kos_workspace.py` 只追加（0 删除行，既有名字与签名不变，S2/S3 函数不改）；
   - S2 的 6 个 schema、S3 交付文件（S4 文件列明确允许的除外）、§6.2 第 5 行冻结路径零差异；
   - `tests.yml` 仍按 SHA 固定。
8. **S4-C-8：环境与同步。**
   - 不安装任何工具或运行时，不建 worktree；
   - 只同步 `current_phase` 与 Stage deps R2 行（改为“S3 已合并（PR #21，`a10cad9`）；S4 进行中”）；
   - 补 S3-Q-07 与 S3-Q-08 ① 的更正条目（只追加）。
9. **S4-C-9：证据。** S4 测试日志保存完整输出，首行为 `python3 --version`；S4 引用的 GET 都保存原文。

## §10 是否阻断

- **S4 开始：不阻断。**
- **S4 合并与 RES-12 删除：** 受 S4-C-5 约束。S3 finding 的 M-03 处置完成之前，R2 AUTH 对 S4 merge 为 `UNKNOWN`。
- 没有任何 finding 违反安全规则：没有越权写入、force-push、未授权删除或安装。

## §11 边界声明

- 本报告只读核验，不接受、不修改、不取代任何 Decision，不签发或消费任何 AUTH，不授权 merge 或分支删除，不对 required-independent 作认定。
- 本人在 GitHub 上未做任何写操作（无 commit、push、PR、merge、评论），只用 `gh api` GET 与 `git fetch`。没有修改 `/workspace/kw001/` 下的任何文件。
- 没有安装任何东西。scratch（`/workspace/kos-ws-001-review/tmp-s3/`，以及变异测试中途在 `/tmp` 建立后立即删除的一个空 git 目录）已全部清理，只保留 `repo/` 与本报告。
- Architecture 的报告只核了 hash。
- 变异测试与 dogfood 只在归档副本上运行。

## 收尾

- **已授权：** 无新授权。本报告只是记录；S4 可按 M-S1..S9 与 `AUTH-KOS-WORKSPACE-001-R2` 的既有范围开始。
- **待授权：**
  - S3-Q-01..08 的 M-03 处置，由两条 lane 的处置流程完成；
  - 若 S3-Q-03 选择改 V-L01-26 的规则，或希望 S3-Q-07 的失效条款具有约束力，需 Human 确认；
  - RES-12 的删除须在 S4 中满足 S4-C-2、S4-C-3、S4-C-5 之后，依 `AUTH-KOS-WORKSPACE-001-R2-BRANCH-DELETE` 执行。
- **Blocker：** 无（S4 开始不被阻断）。S4 合并的前置条件是 S4-C-5，在完成 S3 finding 处置之前 R2 AUTH 为 `UNKNOWN`。
