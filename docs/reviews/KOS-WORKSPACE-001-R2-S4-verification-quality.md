# KOS-WORKSPACE-001 R2 S4 合并后 Quality 核验报告

| 项 | 内容 |
|---|---|
| reviewer_ref | KOS Quality Reviewer（独立、只读 Quality lane；agent `a5c8e452-45a6-436f-bd24-be2a3668c72d`） |
| 性质 | R2 S4（kos-plan-check，PR #22）合并后独立 Quality 核验；含选项 A（`AUTH-KOS-WORKSPACE-001-R2-S4-LEDGER-FIX`）范围核对与 S4-C-1..9 条件核对 |
| 被审对象 | squash `1b8aa1ce7e90777efed789f5c0f0a4aa01474161`（单 parent `a10cad9a3dfc94bbd5363a55a27178c6ffb575a9`）；PR head `5a74d669821ba3941a251d73c4a8ba9721cde0f5`；18 个文件，+3155 / −12 |
| 基线 | `a10cad9`（S3 squash）→ `1b8aa1c`；冻结路径另对 `d68d1d6` 比对 |
| 日期 | 2026-10-01（Asia/Shanghai，+08:00）；本报告取数截至 14:31 +08:00 |
| 取数方式 | `git fetch` + `git archive` 到 scratch；`gh api` GET（pulls/22、check-runs、activity、branches、issues/22/timeline）；托管 job 日志 12 份；本地 3 个解释器跑全套；scratch 副本变异 25 个；validator 与 dogfood 在 scratch 中运行 |
| 证据等级 | 平台 GET 原文 + 本地复现；Executor 证据只作对照，不作依据 |
| 没能核验 | ① Human 13:55 的逐字确认回复本身（Executor 与本审阅者都只见编排方转述，Decision 记录已披露）；② box 上 12:35:20 的一次 pip 用户级安装由谁执行（见 S4-Q-09）；③ Architecture S4 报告（尚不存在） |
| 独立性 | 不接受 Decision、不消费 AUTH、不改仓库与 `/workspace/kw001/*`；Architecture 报告只核 hash |

## §1 结论

**Bounded Pass with conditions.**

- 选项 A 的两处修复正确，且严格落在新 AUTH scope 内。两个新测试覆盖 fail-closed 路径与 URL 编码路径。针对两处修复的 16 个变异全部被杀死。
- 本地 3.10.21 / 3.12.14 / 3.13.5 在 `1b8aa1c` 上均为 `Ran 172 tests` OK。托管 3.10 / 3.12 在最终 head `5a74d66` 与 push `1b8aa1c` 上均为 172 OK。GitGuardian 绿，action pin 不变。
- §7.4 open 计数为 0（140 个不同 ID）。RES-12 已按 §4.2 用 `--delete` 删除，activity `before` = `d4b2b7f`，写回 6 分钟内合并。T3 在期限前合并。
- 有 4 条 Low、7 条 Info 新 finding。没有违反安全规则的项。有 2 项需要 Human 追认（S4-Q-01 和 S4-Q-03），1 项需要 Executor 澄清（S4-Q-09）。
- **S5 开始不被阻断。** S5 合并受 §9 条件约束。S4-Q-02 指向台账工具 `kos_ledger_check.py`，按 D-13 (a)，它在 M-03 处置前使 R2 AUTH 对 S5 merge 为 `UNKNOWN`。

## §2 S4-C-1..9 状态

| 条件 | 状态 | 证据 |
|---|---|---|
| C-1 S3 最终 head 的 check | **满足** | Assignment History S4 补记条目（L1352 起）：GitGuardian `110209152141`、run `36812085150`（3.10 `110209137244` / 3.12 `110209137520`）、`02b64e4` 的 run `36811712079`、squash `a10cad9`、push run `36812181184`。GET 原文在 `/workspace/kw001/s4-work/get/` |
| C-2 RES-12 `pr_ref` 取自非循环来源 | **满足** | `pr_ref` = 21 / `d4b2b7f…` / `a10cad9…`。三个来源是 pulls/21、activity（`45102952840`、`45103342878`、`45103632867`）和 branches GET。`res12/pre.py` 的 P4a / P4c 在删除前复核均 PASS |
| C-3 RES-12 删除 | **满足** | ① `res12/do.sh` 用 `git push origin --delete refs/heads/kos-workspace-001/r2-s3-ledger-check`，无 force，rc 0（14:10:03–14:10:04）。② 以 §7.4 人工核对为依据（P1–P6 全 PASS）。辅助证据：`--branch-delete-check` 在删除前 14:09:46 exit 0（`executed: false`）；删除后 exit 2，`activity_check: verified`，谓词 3/5 因分支已不存在而为 unknown / fail，符合预期。③ 我自己 GET 复核：分支 404；activity `45112667265` 为 `branch_deletion`，before `d4b2b7f8…`，时刻 06:10:04Z = 14:10:04 +08:00，是删除开始时刻及之后的唯一一条；issues/21 `head_ref_deleted` `32226547530`（14:10:05）。④ 删除发生在 7300f24 全部 check 绿（14:09:20）之后。⑤ T2：写回在 `5a74d66`，14:16:43 合并，距删除 6 分 39 秒 |
| C-4 T3 | **满足** | T3 在 12:33:29，有 7 个字段，覆盖 RES-1..12，记录了 RES-12 平台创建时刻 11:35:21（`45102952840`），原文在 `s4-work/t3/`。合并时刻 14:16:43 早于期限 2026-10-02 11:48:05。RES-13 在 S4 登记，`created_at` 已按 `platform_event` 改为 12:43:05（activity `45107056262`，我已复核） |
| C-5 处置的时序 | **满足** | §6 追加 7（dfcda6f，12:42:56）先处置 S3-Q-01..08 与 R2S3-01..06。§6 追加 8（7300f24，14:08:12）把 3 个受阻项更新为 resolved。两者都早于 RES-12 删除（14:10:03）和合并（14:16:43） |
| C-6 `--registration` 按 token 判读 | **满足** | History 记录了决策一 (a)。我在 `1b8aa1c` 上复跑：exit 1，唯一的非 info token 是 `registration_rewritten` @ `d68d1d6`（RES-2，S3-Q-03 已 accept）。12:57 的推送复核 `registered_in_first_commit: true` |
| C-7 范围 | **满足（按新 AUTH 修订）** | ① `kos_workspace.py` 是 a10cad9 的字节前缀扩展：0 删除行，单个 hunk @1977。② `schemas/`、`.github/`、`docs/design`、`templates`、`tests/run.sh`、S2 测试、`kos_ledger_*.json` fixtures、既有 AUTH / Decision 与 phase-R2 approval，对 a10cad9 零差异。③ §6.2 第 5 行冻结路径对 d68d1d6 零差异。④ S3 交付文件只有 klc（+7/−3）和 test_klc（只追加，字节前缀）有改动，均由新 AUTH 允许。⑤ `tests.yml` 仍固定 checkout@`3d3c42e5…`、setup-python@`5fda3b95…`，矩阵为 3.10 / 3.12。⑥ `git diff --check` 干净 |
| C-8 环境与同步 | **部分满足** | ① Executor clone 只有一个 worktree，`/workspace/kw001/wt-*` 不存在。② 同步了 `current_phase` 与 Stage deps R2 行，Current Status 镜像行也随之同步（属 W）。但 L346 有过时内容，见 S4-Q-05。③ S3-Q-07、S3-Q-08 ① 的更正条目已追加。④ **“不安装”没能完全证实**：box 上 2026-10-01 12:35:20 有一次 pip 用户级安装 `websockets 17.1`，落在 S4 执行时段内，无法归因，见 S4-Q-09。dpkg / apt 无新记录 |
| C-9 证据 | **满足** | `s4-work/tests-3.1{0,2,3}-{,c3,optA,wb}.log`（3.10 另有 `-c2`）首行都是 `python3 --version`，均为 `Ran 172 tests` OK（optA / wb）。GET 原文在 `get/`、`t3/`、`res12/` |

## §3 核对表

| 核对项 | 结果 |
|---|---|
| PR #22 | closed / merged，`merged_at` 06:16:43Z = **14:16:43 +08:00**，merged_by `shchnk1103`，head `5a74d66`，`merge_commit_sha` `1b8aa1c`。`1b8aa1c` 的唯一 parent 是 `a10cad9`（squash）。未删分支（RES-13 仍 live @`5a74d66`，`protected: false`） |
| PR 提交 | dfcda6f（12:42:56）→ f1cc1c0（12:58:19）→ 57fa0a5（13:02:13）→ 7300f24（14:08:12）→ 5a74d66（14:15:21）。activity 显示 RES-13 的 4 次 push 全是快进（`push`，before 等于上一 after），没有 force push。issues/22 timeline 只有 5 个 committed、merged、closed，没有 `head_ref_force_pushed` |
| human-seen 1310 | `docs/product-decisions/human-seen/2026-10-01-1310-S4-ledger-fix-AUTH.md`，sha256 **`807d3af87769caae504d5a79a8d4df5ec1a6f5a69025b393e967fab3035ff482`**（与所声称的一致），6246 B，blob `d29ef01c` |
| AUTH 记录 | `scope`、`expires_at`（2026-10-03T23:59:59+08:00）、`issuer_role`、`decision_source`、`action`、`target`、全部 `exclusions`、`revalidation_triggers` 与 3 项 binding 都**逐字**出现在 1310 原文中（逐项脚本核对）。binding 中 klc `10b3bc7e…` 与 test_klc `f8ca7c00…` 等于 a10cad9 上的字节，phase doc `7e46d441…` 不变。`consumption_state: unconsumed`，按原文 §3 应在下一记录 PR 标为 consumed |
| Decision 记录 | `PD-KOS-WORKSPACE-001-R2-S4-LEDGER-FIX`，accepted，5dcc7ddf…（4681 B）。已披露“Human 逐字回复未转给 Executor” |
| 选项 A 代码 | ① `ledger_rows_at`（klc:598–607）：`git show` 失败时运行 `git ls-tree --name-only <rev> -- <path>`。只有 rc 0 且输出为空才返回 `{}`，否则返回 `None`，`mode_registration` 以 `record_unreadable` exit 2 处理（klc:632）。② `branch` / `branch_rules`（klc:733 / 736）使用 `quote(branch, safe='/')`。③ 新增 `from urllib.parse import quote`。除此之外 klc 没有其他改动，在 AUTH scope (1)(2) 内 |
| test_klc | 是 a10cad9 版本的字节前缀，既有测试零删除、零弱化。新增 `LedgerFixS4Tests`（L794）的 2 个测试 |
| 其他 S4 文件中的选项 A 连带改动 | `kos_plan_check.py` 增加 `steps.<S>.authorized_paths`（L456–459、L484–489）及 1 个测试（test_kpc:482）。这两个都是 S4 文件，在 S4 文件列内 |
| validator | scratch-root，as-of 14:20：只有 KOS2006 WARNING（模板 Profile TODO），rc 0。新 AUTH 与 Decision 能通过结构校验 |
| dogfood（`1b8aa1c`，git-dir 为本审阅 clone） | `--closeout` exit 1（只有 RES-1、RES-13 `row_not_terminal`，符合预期）；`--consistency` 0；`--size` 0；`--lifecycle` 0；`--registration` 1（见 C-6）；`--assignment-path docs/assignments/NOPE.md` 时 **exit 0、`rows_on_default` 为空**（残余，见 S4-Q-02）。`--assignment-diff --step S4`：不带 supplement 时 exit 1（10 条）；只带 SUPP-1 时 exit 1（Decision、AUTH 两份 `path_outside_allowlist`）；带 SUPP-1 加新 supplement 时 exit 0。与证据 §9 一致 |
| §7.4 recount | 从 §6 追加 3 起有 143 行，**140 个不同 ID**。R2S3-05、R2S3-06、S3-Q-02 各两行（追加 7 open → 追加 8 resolved，属设计上的更新行），其余 ID 各出现一次。S3-Q-01..08 都已处置（S3-Q-03 accept；S3-Q-04 与 S3-Q-06 部分 carried）。**open = 0** |
| 原始证据位置 | 就在 `/workspace/kw001/s4-work/`（c1/、get/、t3/、res12/、optionA/、各 tests-*.log、mut_*.py/.log 等），与所声称的一致 |
| Review 落库 | S3 Quality 报告与我的 box 文件字节相同。S3 Architecture 报告只核 hash：`adc5888f…`（24949 B），与 box 文件一致 |

## §4 测试充分性：变异测试

方法：从 `1b8aa1c` 的 archive 为每个变异各复制一份 scratch 副本，只改一处，然后运行 `tests.test_kos_ledger_check`、`tests.test_kos_plan_check`、`tests.test_kos_workspace_schemas` 和 `tests.test_kos_vrow_coverage`，共 94 个测试，解释器为 3.13.5。基线全绿。

| # | 变异 | 结果 | 杀死它的测试 |
|---|---|---|---|
| F1 | 回退修复：`git show` 失败一律返回 `{}`（原 fail-open） | KILLED | `test_registration_fails_closed_when_git_show_fails` |
| F2 | 跳过 ls-tree 证明，一律返回 `None` | KILLED | 同上（文件出现前的提交须为 `{}`） |
| F3 | 忽略 ls-tree 的 rc（只看输出是否为空） | KILLED | 同上（未知 rev） |
| F4 | 忽略 ls-tree 的输出（只看 rc） | KILLED | 同上（blob 删除） |
| F5 | ls-tree 不带 `-- path` | KILLED | 同上 |
| F6 | `rows is None` 时静默 `continue`（不发 token，相当于 exit 0） | KILLED | 同上 |
| F7 | token 改为 `tool_unavailable`（exit 1） | KILLED | 同上 |
| F8 | token 改为 info 级（exit 0） | KILLED | 同上 |
| C1 | KOS3419 `record_unreadable` 的退出码 2 改为 1 | KILLED | 7 个测试（含上面那个） |
| U1 | `branch()` 不 quote | KILLED | `test_live_observer_url_encodes_branch_names` |
| U2 | `branch_rules()` 不 quote | KILLED | 同上 |
| U3 | `branch()` 用 `safe=''`（`/` 被编码） | KILLED | 同上 |
| U4 | `branch_rules()` 用 `safe=''` | KILLED | 同上，加 `test_live_observer_parses_gh_include_and_reads_only` |
| U5 | `branch()` 用 `safe='/#'` | KILLED | 同上 |
| U6 | `branch_rules()` 用 `safe='/%'` | KILLED | 同上 |
| U7 | `branch()` 改用 `quote_plus` | KILLED | 同上（空格须为 `%20`） |
| U8 | 改 `pull()` 的路径（不在修复范围内） | **SURVIVED** | — `pull()` 的 URL 没有断言（AUTH 范围外，见 S4-Q-04） |
| P1 | `authorized_paths` 不查 `AUTH-` 前缀 | KILLED | `test_paths_added_by_a_separate_authorization` |
| P2 | `authorized_paths` 忽略 `append_only` | KILLED | 同上 |
| P3 | `authorized_paths` 不加入 paths | KILLED | 同上 |
| P4 | supplement 的 `steps` 过滤失效（对所有 step 生效） | **SURVIVED** | — |
| P5 | `new_file_prefixes` 也放行修改（不限 `status == "A"`） | **SURVIVED** | — |
| P6 | append-only 不检查字节前缀 | KILLED | `test_out_of_bounds_changes_block` 等 |
| P7 | 未知 `--supplement` 不报错 | KILLED | `test_lifecycle_and_supplement_rules` |
| P8 | authorized 的标签不带 AUTH id | KILLED | `test_paths_added_by_a_separate_authorization` |

**结论：** 两处修复的 16 个变异（F1–F8、C1、U1–U7）全部被杀死。两个新测试分别覆盖了 fail-closed 路径（三种失败形态、token 唯一、path 为 `<commit>:<path>`、CLI exit 2）和 URL 编码路径（`#`、`%`、空格、`/`）。既有测试没有被删除或弱化（test_klc 是 a10cad9 版本的字节前缀；test_kpc 是 S4 新文件）。Executor 自报的 M1–M3 与 S3-Q-01 的 10 个变异，和我的结果不矛盾。有 3 个存活变异（U8、P4、P5），都在两处修复之外，记为 S4-Q-04。

**本地全套（`bash tests/run.sh`，PATH 前置 `python3` 链接）：** 3.13.5、3.10.21、3.12.14 都是 `Ran 172 tests` OK，rc 0。

## §5 偏差表

| ID | 偏差 | 严重度 | 违反安全规则 | 需 Human | 阻断下一步 |
|---|---|---|---|---|---|
| D-1 | Human 确认原文 §4 写“CI 在 3.10 / 3.12 / 3.13 全绿”，但托管 CI 只有 3.10 / 3.12，3.13 只在本地跑过，记录也没有标为未满足字面条件 | Low（S4-Q-01） | 否 | 是（追认） | 不阻断 S5 开始；S5 合并前须追认 |
| D-2 | S3-Q-02 标 resolved，但它描述的症状（路径写错 exit 0）仍可复现；`--branch` 子模式把 `None` 当成无行（exit 1，而非 exit 2） | Low（S4-Q-02） | 否 | 否（Human 1210 已把根因留给 S7） | 否；D-13 (a)：S5 merge 在处置前为 UNKNOWN |
| D-3 | allowlist 新增的 supplement `AUTH-…-S4-LEDGER-FIX` 超出 AUTH scope (3) 的字面 | Low（S4-Q-03） | 否 | 是（知悉 / 追认） | 否 |
| D-4 | `kos_plan_check` 有 2 个存活变异（supplement 的 step 过滤、新文件前缀放行修改），`pull()` 路径没有断言 | Low（S4-Q-04） | 否 | 否 | 否 |
| D-5 | Assignment L346 Material non-claims 仍写“S4 未改 S3 交付文件”；证据 L472 同 | Low（S4-Q-05） | 否 | 否 | 否 |
| D-6 | S3-Q-04 代码部分与 S3-Q-06 docstring 为 carried，但“承接步骤另行裁定” | Info（S4-Q-06） | 否 | 是（指定步骤） | 否 |
| D-7 | 新测试追加在 main guard 之后 | Info（S4-Q-07） | 否 | 否 | 否 |
| D-8 | 已合并的 PR #22 标题仍是“(BLOCKED: scope conflict, do not merge)” | Info（S4-Q-08） | 否 | 否 | 否 |
| D-9 | box 上 12:35:20 有一次 pip 用户级安装 websockets 17.1，无法归因 | Info（S4-Q-09，待澄清） | 待定 | 若是 Executor 所为则需要 | 否；S5 合并前须澄清 |
| D-10 | Executor 在执行方 clone（RES-1）中原地变异后还原；授权前（12:31:56）已在 box 起草补丁 | Info（S4-Q-10） | 否 | 否 | 否 |
| D-11 | f1cc1c0 的 3.10 CI 失败（`ENOTEMPTY`），已披露并在 57fa0a5 修复 | 已披露，非 finding | 否 | 否 | 否 |

没有发现其他未披露的偏差。

## §6 CI

| Run | 事件 | head | 结果 | 3.10 job | 3.12 job | GitGuardian |
|---|---|---|---|---|---|---|
| 36817307087 | PR | dfcda6f | success，169 | 110225072855 | 110225073109 | 110225072193 |
| 36817586876 | PR | f1cc1c0 | **failure**（3.10 errors=1，`OSError: [Errno 39]`），已披露 | 110225919376 ✗ | 110225919187 ✓ | 110225925662 |
| 36817892635 | PR | 57fa0a5 | success，169 | 110226850614 | 110226850440 | 110226908486 |
| 36823226008 | PR | 7300f24 | success，172（14:08:39–14:09:20） | 110243123473 | 110243123259 | 110243112872 |
| 36823823698 | PR | **5a74d66（最终 head）** | success，172 | 110244954478（14:16:17） | 110244954183（14:16:15） | 110244944694（14:15:43） |
| 36823928363 | push | 1b8aa1c | success，172（14:16:46–14:17:25） | 110245277766 | 110245277501 | — |

- 所有 run 都是 `run_attempt` 1。日志中的解释器是 CPython 3.10.21 / 3.12.14，action 为 checkout@`3d3c42e5…`、setup-python@`5fda3b95…`。`.github/` 对 a10cad9 零差异。
- 最终 head 的 3 个 check 全部早于合并时刻 14:16:43（我在 14:31 重新 GET 过 check-runs）。
- **3.13 的评估：** 两个工具只用标准库（另有 `socket`），本审阅独立在 3.13.5 上复现 172 OK，并在 3.13 上跑了变异测试。S3 也是同一做法（Assignment L1349 写“本地 3.10/3.12/3.13，hosted 3.10/3.12”），phase doc 本身没有 3.13 托管要求，`tests.yml` 也不在任何文件列。所以**技术上覆盖可以接受**。但 1310 原文 §4 是 Human 确认的条件，按字面没有满足，需要 Human 追认（S4-Q-01）。

## §7 证据完整性

- 证据 S4 节（`docs/evidence/KOS-WORKSPACE-001-R2-implementation.md` L403 起）§1–§9。§1 的表格 hash 已被取代，§8 的最终 hash 与我在 `1b8aa1c` 上复算的一致：klc `75f891bb…`（46025 B）、test_klc `4d2f2b8b…`（55168 B）、kpc `9456c235…`（36750 B）、test_kpc `6f053535…`（54521 B）、allowlist `b20596c6…`（8675 B）、world `c0d124a1…`、kw `1e61a008…`（107493 B）、vrows `5f06f181…`（577 B）。
- L472“范围（S4-C-7）满足（…未改 S3 交付文件）”已经过时，L515 改按新 AUTH 判读。属于追加式更正，可以接受，但镜像行没有同步（S4-Q-05）。
- Disposition §6 追加 8（L666–681）：R2S3-05、R2S3-06、S3-Q-02 的更新都有原文与 AUTH 指针。
- History 14:05 条目披露了残余与 supplement 设计。14:10:04 receipt 条目包含删除前后 GET、activity、reconcile（14:11:20，RES-1..13 无漂移）。
- 已披露、可接受：`res12/pre.py` 读的是 PR 分支 `7300f24` 上的行（main 上 `pr_ref` 仍为 null）。删除依据是 PR 内已提交、已全绿的写回，与 C-2 / C-3 的要求一致。

## §8 新 findings

> 每条都给出基线 SHA（`1b8aa1c`，对比 `a10cad9`），以及 D-13 (a) 下“指向何处”。

**S4-Q-01（Low）：Human 确认的“CI 3.10/3.12/3.13 全绿”按字面没有满足，记录也没有标注**
- 位置：`docs/product-decisions/human-seen/2026-10-01-1310-S4-ledger-fix-AUTH.md:37`；`docs/assignments/KOS-WORKSPACE-001.md:1491–1492`；证据 §8。
- 现状：托管 CI 只有 3.10 / 3.12，3.13 只在本地（Executor 与本审阅都跑过，172 OK）。记录写的是“3.13 由本地运行覆盖”，没有说明这是对 Human 条件的偏离。
- 建议：在 S5 History 追加偏差说明，并请 Human 追认“托管 3.10/3.12 加本地 3.13”的做法。以后的 Human 确认原文直接写清这一做法，或另开一个记录步骤调整 CI 矩阵（需要单独授权）。
- 指向：流程与记录，不指向共享库或台账规则。基线 `1b8aa1c`。

**S4-Q-02（Low）：S3-Q-02 标 resolved，但 fail-open 残余仍在**
- 位置：`docs/reviews/KOS-WORKSPACE-001-R1-disposition.md:679`；`scripts/kos_ledger_check.py:598–607`、`:657`、`:659`。
- 复现：在 `1b8aa1c` 上运行 `--registration --assignment-path docs/assignments/NOPE.md`，得到 exit 0、`rows_on_default` 为空。这就是 S3-Q-02 原文描述的症状（“`--assignment-path` 写错也 exit 0”）。原因是每个被检查提交上 ls-tree 都“证明”路径不存在。另外，`--branch` 子模式 `ledger_rows_at(...) or {}` 把 `None` 当作无行，报 `registered_late` exit 1，而不是 AUTH 写的 `record_unreadable` exit 2。这一处是 fail-safe（仍阻断），但 token 不对。
- 评估：
  - 修复本身符合 AUTH scope (1) 的字面（“只有 ls-tree 证明不存在时才返回空”），两项残余都已在 History L1490 披露。
  - Human 在 1210 已把“registration 少报根因”留给 S7，所以**推迟到 S7 可以接受**。
  - 但从 S3-Q-02 / C-8 的本意看，“路径在所有提交都不存在 → exit 0”仍是 fail-open。R2S3-06 标的是“resolved + carried”，S3-Q-02 却只标“resolved”，两者不一致。
- 建议：
  - 在 S5 的 disposition 追加一节，把 S3-Q-02 改为“resolved（git show 失败部分）+ carried（S7：路径全程不存在、`--branch` 的 `or {}`）”。
  - S7 规定：head 上 Assignment 路径不存在时报单独的 token 并 exit 2，`--branch` 子模式也按 `record_unreadable` 处理。
  - 在此之前，`--registration` 的 exit 0 不能单独作为“已登记”的证据，须同时看到 `rows_on_default` 非空。
- 指向：**台账工具 / 台账规则**（`kos_ledger_check.py`，L-01）。按 D-13 (a)，M-03 处置前 R2 AUTH 对 S5 merge 为 `UNKNOWN`。基线 `1b8aa1c`。

**S4-Q-03（Low）：allowlist 中新增 supplement 超出 AUTH scope (3) 字面，属于检查方编辑检查自身白名单**
- 位置：`tests/fixtures/kos_plan_r2_allowlist.json:249–` 的 `supplements["AUTH-KOS-WORKSPACE-001-R2-S4-LEDGER-FIX"]`（item 3，steps `["S4"]`，`new_file_prefixes` 为 human-seen 1310、Decision、AUTH 三份）。
- 评估：
  - AUTH scope (3) 只说 S4 行可以列入那两条路径；那部分做法（`authorized_paths`，L117 / L122）合规。
  - 这三份新记录的放置由 1310 原文 §3 明确交给 Executor，因此**有 Human 确认文本作为权威来源，不属于 Executor 自授权扩大可改范围**。实际可改的文件集合没有超出 Human 确认的范围。
  - 其中 human-seen 文件本来就被 SUPP-1 第 6 项覆盖，真正依赖新条目的只有 Decision 与 AUTH 两份。
  - 但这条 supplement 的形式（在 fixture 中以 AUTH id 为 key、标“section 3 (record placement)”）是 Executor 自己设计的，目的是让 `--assignment-diff` 与 §7.4 人工核对一致。它没有经过 Human 确认，已在 History 14:05 披露为“设计选择”。加上 P4 存活（step 过滤没有测试），如果过滤失效，这条只限 S4 的条目会泄漏到 S5 以后。
  - 不违反 S2 决策二的实质（这是镜像，不是扩权）。
- 建议：
  - 请 Human 知悉并追认，或者裁定以后 supplement 只能来自 Human 确认原文中带 sha 的明文条款。
  - S5 起，`--assignment-diff` 不加这个 supplement（它的 steps 只有 S4），并在证据中写明。
  - S7 把这种机制登记为规则。
- 指向：S4 工具的 fixture 与流程规则，不指向共享库。基线 `1b8aa1c`。

**S4-Q-04（Low）：存活变异：supplement 的 step 过滤、新文件前缀只限新增文件、`pull()` 路径**
- 位置：`scripts/kos_plan_check.py:487–489`（P4）、`:601–602`（P5）；`scripts/kos_ledger_check.py` `LiveObserver.pull`（U8）；对应测试 `tests/test_kos_plan_check.py:449`、`:482`。
- 现状：
  - P4：`steps` 过滤失效时，所有测试都通过。
  - P5：`new_file_prefixes` 也放行对既有文件的修改时，所有测试都通过。这意味着如果出现这种回归，SUPP-1 第 6 项的 `human-seen/` 前缀就会放行对既有 Human 原文的修改，而工具不会发现。按惯例，这些原文应逐字不改。
  - U8：`pull()` 的路径没有断言。
- 建议：kpc 与 klc 在 S5 中都已冻结（不在 S5 文件列中，新 AUTH 合并后已用尽）。补测试留给 S7，或另行授权。在此之前，S5 的 §7.4 人工核对须逐个确认：supplement 只按其 steps 使用；`new_file_prefixes` 只覆盖状态为 `A` 的文件。
- 指向：S4 工具（F-01 检查）与 L-01 观察器（`pull`），不指向共享库 `kos_workspace.py`。基线 `1b8aa1c`。

**S4-Q-05（Low）：Current Status “Material non-claims”镜像行已过时**
- 位置：`docs/assignments/KOS-WORKSPACE-001.md:346`（“S4 未改 S3 交付文件”）；`docs/evidence/KOS-WORKSPACE-001-R2-implementation.md:472`。
- 现状：选项 A 之后 klc 与 test_klc 已改。History 13:55 写了“自本条起不再成立”，证据 L515 也改按新 AUTH 判读，但镜像行没有同步，读 Current Status 的人会被误导。
- 建议：S5 按 W 同步这一行（“S3 交付文件只有 klc / test_klc 按 AUTH-…-S4-LEDGER-FIX 改动”）。证据保持追加式更正即可。
- 指向：记录。基线 `1b8aa1c`。

**S4-Q-06（Info）：S3-Q-04 代码部分与 S3-Q-06 docstring 为 carried，但没有承接步骤**
- 位置：`docs/reviews/KOS-WORKSPACE-001-R1-disposition.md:681`；`docs/assignments/KOS-WORKSPACE-001.md:1496`。
- 建议：在 S5 处置中请 Human 指定承接步骤（建议 S7，与 KOS3527 等 S7 承接项一并处理），避免成为无主的 carried 项。
- 指向：台账工具（`--size`、谓词 3），属于 S3 遗留。基线 `1b8aa1c`。

**S4-Q-07（Info）：新测试追加在 `if __name__ == "__main__"` 之后**
- 位置：`tests/test_kos_ledger_check.py:786`（guard）、`:794`（`LedgerFixS4Tests`）。
- 评估：与 S3-Q-05 同类。unittest discovery 仍会运行这些测试（172 = 169 + 3，F1 被它们杀死），直接执行该文件时则不会运行。由于只允许追加，推迟到 S7 整理可以接受。
- 指向：测试结构。基线 `1b8aa1c`。

**S4-Q-08（Info）：已合并的 PR #22 标题仍写着“(BLOCKED: scope conflict, do not merge)”**
- 位置：GitHub PR #22 标题（14:31 GET）。
- 建议：在 S5 History 记一句“标题未更新，以 Decision / AUTH 为准”。修改 PR 标题是外部可见操作，需要用户另行同意，本审阅不建议为此动作。
- 指向：平台元数据。基线 `1b8aa1c`。

**S4-Q-09（Info，待澄清）：S4 执行时段内 box 上有一次无法归因的 pip 用户级安装**
- 位置：box `~/.local/lib/python3.13/site-packages/websockets-17.1.dist-info`（`INSTALLER` = pip，2026-10-01 12:35:20 +08:00）与 `~/.local/bin/websockets`。
- 现状：box 是多个 agent 共享的，Executor 证据中没有相关记录，仓库代码与测试也不导入 websockets，测试结果不受影响。
- 建议：Executor 在 S5 History 声明这次安装是否由其执行。如果是，则违反 C-8 的“不安装”，升为 Medium 并需 Human 裁定；如果不是，就记为环境噪声。
- 指向：环境。基线 `1b8aa1c`。

**S4-Q-10（Info）：变异测试在执行方 clone 中原地进行；授权前已起草补丁**
- 位置：`/workspace/kw001/s4-work/mut_ledgerfix.py`、`draft-optionA-kos_ledger_check.patch`（12:31:56，早于 13:55 AUTH）。
- 评估：
  - 变异后已还原，提交字节与 §8 hash 一致。
  - 草稿只在 box 上、没有提交，不构成越权。
  - 建议以后在 scratch 副本中做变异，避免 RES-1 中途处于被改动的状态。
- 指向：流程。基线 `1b8aa1c`。

**S4-Q-11（Info）：S3-Q-01 的补充测试放在 `test_kos_plan_check.py` 中**
- 位置：`tests/test_kos_plan_check.py` 的 `LedgerCheckGapTests`。
- 评估：这是 [H4] 必做第 1 项的指示（防护测试放在 plan-check 测试中），符合要求。只是以后定位 klc 的测试需要跨文件查找，S7 可以考虑在 vrows 或注释中交叉引用。
- 指向：测试组织。基线 `1b8aa1c`。

## §9 S5 条件

1. **S5-C-1：补记 S4 的 check。** 在 S5 History 中补记以下内容：
   - 最终 head `5a74d669821ba3941a251d73c4a8ba9721cde0f5` 的 GitGuardian `110244944694`（14:15:43）与 run `36823823698`（3.10 `110244954478`、3.12 `110244954183`），均早于合并；
   - 中间 run `36817307087`、`36817586876`（失败，已披露）、`36817892635`、`36823226008`；
   - squash `1b8aa1c`（14:16:43，单 parent `a10cad9`，未删分支）；
   - push run `36823928363`（3.10 `110245277766`、3.12 `110245277501`）。
   - 原文保存。
2. **S5-C-2：补齐 RES-13 `pr_ref`。** 删除前，`head_sha` 填 `5a74d66…`，`merge_commit` 填 `1b8aa1c…`，取自非循环来源：
   - pulls/22；
   - activity：creation `45107056262`，以及最后一次 push `45113041721`（before `7300f248…`，after `5a74d66…`，14:15:29）；
   - branches GET。
3. **S5-C-3：删除 RES-13。** 在 S5 PR 第一个推送提交的全部 check 绿之后，按 §4.2 用 `git push origin --delete refs/heads/kos-workspace-001/r2-s4-plan-check` 删除，不得用 force。
   - 依据是 §7.4 人工核对；
   - 辅助证据是 `--branch-delete-check RES-13 --accept-proposed` 的输出（删除前一次；删除后一次，带 `--activity` / `--deleted-at`）；
   - 人工核对与工具输出不一致就停止；
   - 删除开始时刻及之后的最早一条 activity，`before` 须等于 `5a74d66…`；
   - T2：写回须在删除后 24h 内合并进 main。
4. **S5-C-4：T3 reconcile。** 在 **2026-10-02 14:16:43 +08:00** 之前合并：
   - 7 个字段，覆盖 RES-1..13（以及 S5 的新行）；
   - 记下 RES-13 平台创建时刻 12:43:05（`45107056262`）；
   - UTC 值换算为 +08:00。
5. **S5-C-5：标记 AUTH 已消费。** 在 S5 PR（或更早的记录 PR）中，把 `AUTH-KOS-WORKSPACE-001-R2-S4-LEDGER-FIX` 标为 `consumed`，并引用 PR #22 / `1b8aa1c`。该 AUTH 合并后已用尽，S5 不得据它改动 klc / test_klc。
6. **S5-C-6：处置 S4 finding。** 两条 lane 的 S4 finding（本报告 S4-Q-01..11 与 Architecture S4 报告中的 finding）须在 S5 合并之前、RES-13 删除之前按 M-03 处置完毕。
   - 重新计数：140 加上 S4 的条数，open = 0；
   - S4-Q-02 处置前，R2 AUTH 对 S5 merge 为 `UNKNOWN`；
   - S3-Q-02 补标 carried（S4-Q-02）；
   - S3-Q-04 / S3-Q-06 由 Human 指定承接步骤（S4-Q-06）。
7. **S5-C-7：Human 追认。** S5 合并前需要：
   - Human 追认 S4-Q-01（3.13 覆盖方式）；
   - Human 知悉或追认 S4-Q-03（supplement 机制），或作出不同裁定；
   - Executor 就 S4-Q-09 作出声明。
8. **S5-C-8：范围。**
   - diff 限于 S5 文件列（`scripts/kos_cleanup.py`、`kos_workspace.py` 只追加、`tests/test_kos_cleanup.py`、`tests/fixtures/kos_cleanup_*.json`、vrows 追加）、W 与 SUPP-1；
   - S3 / S4 交付文件（含 klc、test_klc、kpc、test_kpc、`kos_plan_*.json`）、S2 schema、冻结路径零差异；
   - `tests.yml` 仍按 SHA 固定；
   - `--assignment-diff --step S5` 不加 S4 的 supplement；
   - 人工核对须覆盖 S4-Q-04 列出的两个盲点；
   - 同步 Material non-claims（S4-Q-05）。
9. **S5-C-9：清理安全。** `kos_cleanup.py` 的 `--apply`（或同等的执行路径）只在测试 fixture 的临时目录中运行。真实的分支或资源删除只能按 §4.2 并依 AUTH 执行。不安装、不建 worktree。
10. **S5-C-10：判读与证据。**
    - `--registration` 按 token 判读：除 RES-2 @ `d68d1d6` 外不得有其他 token，且 `rows_on_default` 须非空（S4-Q-02）；
    - 完整测试日志首行打印 `python3 --version`（3.10 / 3.12 / 3.13）；
    - GET 原文都保存；
    - 变异测试在 scratch 副本中进行（S4-Q-10）。

## §10 是否阻断

- **S5 开始：不阻断。**
- **S5 合并与 RES-13 删除：** 受 S5-C-6、S5-C-7 约束。S4-Q-02（台账工具）处置前，R2 AUTH 对 S5 merge 为 `UNKNOWN`。
- 没有违反安全规则的项，没有 Fail 级问题。

## §11 边界声明

- 本审阅只做了 `gh api` GET 与 `git fetch`。没有 commit、push、PR、merge、删分支或评论，没有接受任何 Decision，也没有消费任何 AUTH，没有安装任何东西（websockets 不是本审阅安装的）。
- Architecture 报告只核了 hash，没有读正文。
- 没有修改 `/workspace/kw001/*`。
- scratch 目录 `/workspace/kos-ws-001-review/tmp-s4/` 已在写完本报告后删除，`repo/` 保留。
- 本报告不等于 Product、Architecture、Gate、合并或发布批准。

## 收尾

- **已授权：** S5 按 `AUTH-KOS-WORKSPACE-001-R2`（含 SUPP-1）开始执行。RES-13 的删除依 `AUTH-KOS-WORKSPACE-001-R2-BRANCH-DELETE`，须满足 S5-C-2、S5-C-3、S5-C-6。
- **待授权：**
  - Human 追认 S4-Q-01（3.13 只在本地覆盖）与 S4-Q-03（supplement 机制）；
  - Human 为 S3-Q-04 / S3-Q-06 指定承接步骤；
  - Executor 就 S4-Q-09 作出声明（如属 Executor 所为，则需 Human 裁定）；
  - 两条 lane 对 S4 finding 的 M-03 处置。
- **Blocker：** 无（S5 开始不被阻断）。S5 合并的前置条件是 S5-C-6、S5-C-7。S4-Q-02 处置前，R2 AUTH 对 S5 merge 为 `UNKNOWN`。
