# KOS-WORKSPACE-001 R2 FIX-2（承接修复批次）合并后只读核验 — Architecture

| 项 | 值 |
|---|---|
| 审阅者 / 身份披露 | 审阅者为 `KOS Architecture Reviewer`（agent id `fcb4dac4-3537-48b6-9d1b-1659f0fe9f9e`），独立于执行线（iOS开发大师 / Executor），受 DoubleShy0N 指派为 Architecture reviewer。如实披露：与执行线共享同一台主机（box）与同一 gh 账号 `shchnk1103`。本报告不自行认定独立性，是否满足 required-independent 由 Human 最终判定。 |
| 核验时间 | 2026-10-04 16:16–16:55 Asia/Shanghai（+08:00；API 的 `Z` 时间均已换算） |
| 仓库 / main HEAD | `shchnk1103/kos-agent-kit`。`main` = `fe6cb9a8fcb2cb9233b65d58a0a58a3544e142c4`（tree `6178dad7…`），单 parent `19f61e25429f234c40819da3a939f27419d3afe5`，合并 2026-10-04 16:13:32（activity `45400206150` `pr_merge`） |
| PR #30 | 分支 `kos-workspace-001/r2-fix-2-carried-batch`（RES-21，保留，平台 `76bac97`），最终 head `76bac97dbc64c2a4abd59d2e7a701901a047dfc7`（tree 同为 `6178dad7…`，与 squash 一致）；13 个提交 `6455a22` → … → `76bac97`，逐个推送；创建 12:34:16，合并 16:13:32；没有打开的 PR |
| 授权链 | Human 2026-10-04 12:10 逐字确认 [FX2]（AS:2456）→ `PD-KOS-WORKSPACE-001-R2-FIX-2`（`accepted`）→ `AUTH-KOS-WORKSPACE-001-R2-FIX-2`（`phase_execution`，`active` / `unconsumed`）；Human 13:30 逐字确认 [S9D]（AS:2529）；RES-20 删除依据 `AUTH-KOS-WORKSPACE-001-R2-BRANCH-DELETE` 与 [S9D] 第 6 节；Human 16:12 指示：本次 merge 后停在 S10 之前，两条 lane 复核 FIX-2 |
| 方法 | 只用 `gh api` GET（tarball、contents、compare、commits、check-runs、job logs、activity、timeline、reviews），未 clone，无任何 GitHub 写操作。`/workspace/kw001/**` 只读（读取 `human-seen/` 与 `fix2-work/` 证据），未修改；执行方的自我评估不作为结论依据，各项均独立复核。自有副本 `r2fix2/t-fe6cb9a`（242 个 blob，与 tree 逐一比对 0 个不一致，无多余文件）；基线沿用 S9 轮已核验的 `r2s9/t-19f61e2`。全部 Python 运行带 `-B` 与 `PYTHONDONTWRITEBYTECODE=1`；测试、混合运行、变异与探针都在我自建的 `r2fix2/run-*` / `mut-*` / `hybrid` 可执行临时副本中进行，`TMPDIR` 为自建 `/dev/shm/r2f2-*`；跑完后与 tree `diff -rq` 无差异、无 `__pycache__`，全部临时目录均已删除（只保留日志与探针源文件） |

**已核 sha256：**

| 文件 | sha256 |
|---|---|
| [FX2] `human-seen/2026-10-03-2341-FIX2-decision-auth-draft.md`（box 与落库） | `da5eb824f30a307ffd8c4ff5dec07cf88672f56c588206bb23849c8b577f3442`，42268 字节，box mtime 2026-10-03 23:46:12；box 与落库 `cmp` 一致；与 Human 12:10 原话（AS:2456）中的 sha 一致 |
| [S9D] `human-seen/2026-10-04-1250-S9-findings-disposition.md`（box 与落库） | `245b170affb2e3a38ca70888091f4b7935eb56242341de08aa3b58d77cb148f5`，33985 字节，box mtime 2026-10-04 12:51:17；box 与落库 `cmp` 一致；与 Human 13:30 原话（AS:2529）一致 |
| 我的 S9 报告（落库 `docs/reviews/KOS-WORKSPACE-001-R2-S9-verification-architecture.md`） | `39cb9d7751717367924261648d209ca9517bdc104e5455f2c32449dc49cdf484`，34660 字节，与本地原件 `cmp` 一致（逐字节） |
| Quality S9 报告（落库） | `39937ebe034fd3036fee5a51d439453eeff4c0e4ea125a921b648b88574dd30c`，28720 字节；与 box 原件 `/workspace/kos-ws-001-review/R2-S9-verification-quality.md`（mtime 2026-10-04 12:37:42）`cmp` 一致；四个落库文件的行尾空白行数均为 0 |
| AUTH FIX-2 / PD FIX-2（新增） | `05f134de…e6445c2b` / `22357709…08e6809b`；AUTH JSON 除 `issued_at` / `updated_at`（2026-10-04T12:10:00+08:00）外与 [FX2] 第 5 节逐字一致；29 个 `artifact_bindings` 与 `19f61e2` 上的文件逐一一致 |
| AS（2644 行）/ EV（1382 行）/ DS（1037 行）/ RI（457 行）@fe6cb9a | `4451c083…12d1bf64` / `8f842da4…54f48396` / `af9becfe…3aba7456` / `5129747b…d5780390` |
| AUTH branch-delete / `CHANGELOG.md`（零 diff） | `84d2e632…7921a26d` / `7a356a55…57c63906` |

**缩写：** AS = `docs/assignments/KOS-WORKSPACE-001.md`；EV = `docs/evidence/KOS-WORKSPACE-001-R2-implementation.md`；DS = `docs/reviews/KOS-WORKSPACE-001-R1-disposition.md`；RI = `docs/reviews/KOS-WORKSPACE-001-R1-review-index.md`；CL = `CHANGELOG.md`；WR / PL / CR = `ops/workspace-resources.md` / `ops/planning-lifecycle.md` / `ops/contract-registry.md`；KW / KC / KPC / KLC / KL = `scripts/kos_workspace.py` / `kos_cleanup.py` / `kos_plan_check.py` / `kos_ledger_check.py` / `kos_lease.py`；TR / TP / TV = `tests/test_kos_contract_registry.py` / `test_portable_ops_contracts.py` / `test_kos_vrow_coverage.py`；AT0 / HS = `templates/docs/assignments/_template.md` / `templates/docs/kos/HANDOFF_SNAPSHOT.md`；P = phase doc `docs/design/kos-workspace-001-phase-R2.md`；FQ = Quality FIX-1 报告；[FX2] / [S9D] 见上表。行号除另注外以 `fe6cb9a` 为准。

## 1. 结论

**Pass with conditions。FIX-2 已合并，不构成 Blocker；S10 开始之前须先按 M-03 处置本报告 R2F2-01..07（与 Quality FIX-2 报告的 ID），open 0。** 新增 Minor 4、Note 3。两项禁令（真实路径 `kos_cleanup --apply`；真实 lease / adapter）**继续有效，在 R2 内都不能解除**（第 6 节）；没有任何解除禁令的 AUTH。

- **落库逐字节一致。** [FX2]、[S9D]、我的 S9 报告（`39cb9d77…`）、Quality S9 报告（`39937ebe…`）均 `cmp` 一致；DS、RI、EV 为严格字节前缀扩展。
- **范围合规。** `19f61e2 → fe6cb9a` 共 31 个文件（+3229 / −204），全部在 AUTH 第 5 节 scope、W 与 SUPP-1 第 5、6 项之内。CL、`README.md`、`docs/project-adaptation.md`、`schemas/`、`.github/`、`docs/design/`（含 P）、`core/`、`kos_validate.py`、`tests/fixtures/kos_workspace_vrows.json` 零 diff（第 3 节）。
- **修复属实，但有停止项。** 已修项在 `19f61e2` 上都有会失败的新测试：混合运行（新测试 + 旧代码）FAILED（failures=45，errors=29）。我自己的 36 个变异杀死 34 个；执行方的 20 个 FIX1-Q-01 变异 19 个被杀死。停止的项按 [FX2] 的规则如实列为已知限制：R2F1-01 / R2S5-02，R2F1-02 的 `ls-remote` 与子模块递归，R2F1-03 的非 read 操作 base 集合与默认分支绑定，R2S4-04 的改名。X-1 否使 R2S5-04 与 R2S6-01 未修（第 5 节）。
- **KW 共享抽取对调用点总体是收窄。** R2F1-08 已解决：工具不再调用 `_validator_module` 或 `_extract_record`。唯一的例外在 KPC:422 的 fast path：更严格的 `record_envelope_text` 使两份、嵌套、过深或过大的 authority 记录在 docs-only 路径上由 `authority_bearing_record`（exit 1）变为 `docs_only`（exit 0）。这在字面上违反 [FX2]:29 “只收窄、不放宽”（R2F2-01）。
- **码表。** KOS3527 改为 exit 2，仍没有任何工具发出；KOS3517 保持 1；没有新码；CR 与 TR 双向一致（第 5.3 节）。
- **记录问题。**
  - `4ac1c49` 的提交身份 `t <t@x>` 已经以 `Co-authored-by: t <t@x>` 进入 `main`，记录中“squash 时不取自分支提交”的说法不实（R2F2-02）。
  - Assignment envelope 首次越过 `envelope_size_budget`：`--size` 在 `fe6cb9a` 上为 exit 1，52225 / 49152 字节（R2F2-03）。
- **测试与 CI。** 本地 3.10.21 / 3.12.14 / 3.13.5 各 `Ran 362 tests` OK；直接以脚本运行的 12 个测试文件计数之和等于 discovery（362 = 362）。托管 CI 在 13 个推送提交与 squash 上全部 success；最终 head 与 `main` 的四个 job 日志各 `Ran 362 tests` / `OK`，没有 skipped。
- **分支与期限。** RES-20 按 T1 删除（activity `45394312150`，14:08:12，before `386e98e`，在 `5061ff5` CI 全绿之后），写回 pr_ref `{29, 386e98e…, 19f61e2…}`；RES-21 在线；RES-1..21 无漂移。S9 的 T3 已满足；FIX-2 的 T3 为 **2026-10-05 16:13:32 +08:00**，F-6 兜底 **12:13:32**。

## 2. 授权与基线

| 依据 | 位置 | 本 PR 的使用 | 核验 |
|---|---|---|---|
| [FX2] Human 12:10 逐字确认 | AS:2455–2481；落库 `human-seen/2026-10-03-2341-…` | FIX-2 全部内容；X-1 / X-2 / X-3 否；放置 (a)；KOS3527 → 2 | 原话中的文件名与 sha256 与 box 文件一致；FIX-2 执行起点为 S9 合并后（12:27:22 建分支；AS:2542），与原话“S9 合并后开始 FIX-2”一致 |
| `PD-` / `AUTH-KOS-WORKSPACE-001-R2-FIX-2` | `docs/product-decisions/KOS-WORKSPACE-001-R2-FIX-2.md`；`docs/authorizations/KOS-WORKSPACE-001-R2-FIX-2.md` | squash-merge #30（`--match-head-commit 76bac97…`，box `fix2-work/merge.log`，16:13:29–16:13:33，exit 0，不带 `--delete-branch`） | Decision `accepted`；AUTH `active` / `unconsumed`，`expires_at` 2026-10-17T23:59:59+08:00；一次性消费，应在下一个记录 PR 中标 `consumed`（承接项） |
| [S9D] Human 13:30 逐字确认 | AS:2528–2560；DS:1001 起“§6 追加 15” | S9 finding 处置；G-1..G-3 默认；第 6 节 RES-20 删除 | 一致；G-1 的 CL-only Decision + AUTH 尚未起草（S10 前，Orchestrator） |
| BRANCH-DELETE AUTH | 零 diff | 删除 RES-20 | `active` / `unconsumed`；有界类别 RES-9..21 共 13 行 ≤ 15；`#M-S1..S9` 覆盖 PR #29 |
| Human 16:12 指示 | 本轮指派说明 | 停在 S10 之前 | `main` 上没有 S10 迹象；refs 只有 `main` 与 RES-21 |

## 3. 文件范围（19f61e2 → fe6cb9a，31 个文件，+3229 / −204）

| 文件 | 变化 | 归属 | 判定 |
|---|---|---|---|
| AS / EV / DS / RI | +200 / −9；+100；+38；+24（后三者为字节前缀扩展） | W / SUPP-1 第 5、6 项 | 合规；AS `updated_at` 14:15:00 不晚于最终 head 提交时刻 14:15:10 |
| AUTH / PD FIX-2；[FX2]、[S9D]；两份 S9 报告 | 新增 | [FX2] 第 5 节 scope (8)、SUPP-1 第 6 项 | 逐字节一致 |
| CR / PL / WR | +13 / −11；+7 / −3；+29 / −16 | [FX2] 2.6 | 合规；部分过时措辞未改（第 7 节 (iii)、R2F2-06） |
| KW / KPC / KC / KL / KLC | +225 / −99；+99 / −1；+28 / −9；+35 / −1；+87 / −29 | [FX2] 2.1–2.5 | 合规；KPC fast path 的副作用见 R2F2-01 |
| AT0 / HS | 各 2 行 / 1 行 | [FX2] 2.7（R2S8-01、R2S8-04(1)） | 与 [FX2]:94 的写法一致 |
| `tests/fixtures/kos_plan_r2_allowlist.json` / `kos_plan_world.json` | +71 / −2（FIX-2 行与 S4 human-seen 路径去重）；+33 / −0 | [FX2] 2.2（R2S4-04 A-01 与去重） | 合规；FIX-2 行与 scope 一致 |
| 9 个测试文件 | 追加为主；TR −10、TV −6、TP −3、`test_kos_ledger_check.py` / `test_kos_plan_check.py` 各 −1 | [FX2]:29（只追加；2.7 移动 main guard、2.1 码表重排为例外） | TP 的 main guard 移动与 TR 计数同步属明示例外；另两处收紧既有断言见第 7 节 (iv) |

**零 diff（`diff -rq` 全树）：** CL、`README.md`、`docs/project-adaptation.md`、`schemas/`（含 `project-profile-v2`、`kos-resource-ledger-v1`、`kos-workspace-reports-v1`）、`.github/`（`tests.yml` 仍按 SHA 固定）、`docs/design/`（含 P）、`core/`、`scripts/kos_validate.py`、`scripts/validate-kos.sh`、`VERSION`、`tests/run.sh`、`tests/fixtures/kos_workspace_vrows.json` 与 cleanup / lease / ledger / workspace fixture、BRANCH-DELETE AUTH 与其余全部 AUTH 和 Decision 正文。符合 [FX2]:31 与 §7.4。

## 4. 落库与 [S9D] 逐项落实

| [S9D] 项 | 要求 | 落点 | 判定 |
|---|---|---|---|
| 第 4 节第 1 项 | 两份 S9 报告与 [S9D] 原字节落库；处置记录只追加 | RI:435 起；DS:1001–1037；AS:2530–2533 | 忠实。[S9D]:128 写“§6 追加 12”；DS 按顺序编为“§6 追加 15”，编号正确（“追加 12”已被 FIX-1 使用，DS:866），但与确认原文字面不同，未披露（R2F2-06） |
| R2S9-03 | 落库 12:10 原话与 [FX2]、放置与 RES-20 处理 | AS:2455–2481；AS:531 | 忠实 |
| R2S9-04 | 行号更正、保存失败输出 | `3cbb8eb`；AS History | 忠实 |
| R2S9-05 / S9-Q-01 G-2 | 长期解释；机器人评论不回复 | AS:2528 起；RES-21 首提交 KOS3102 预先披露 | 忠实；PR #30 没有 bot 回复 |
| S9-Q-05 / 第 6 节 | RES-20 pr_ref 补齐；T1 删除；24 小时内写回 | `6455a22`（pr_ref）；AS:2577–2592；`76bac97`（写回） | 忠实（第 9 节） |
| G-3 / S9-Q-06 | 预算：14 为 S10，15 至多一个 F-6 | AS 预算表 | 忠实；当前 13 / 15 |
| 第 3 节 | open 计数 255 | AS:2534；DS:1033–1037 | 忠实（第 11 节） |
| G-1 | CL-only Decision + AUTH 在 S10 PR 中执行 | 尚未起草 | 属 S10 前条件 |

## 5. 逐项修复核验与变异；KW 共享抽取对调用点的影响

### 5.1 承接项（[FX2] 第 2 节）

“旧代码失败”指混合运行（`fe6cb9a` 的测试，`19f61e2` 的脚本、模板与 ops；3.12）中该测试 FAIL 或 ERROR。

| 项 | 落点（fe6cb9a） | 在 19f61e2 上失败的新测试 | 我的变异 | 判定 |
|---|---|---|---|---|
| R2S4-05 KW / R2F1-08 | KW:1804–1862（`kos_record_payloads`、`extract_kos_record`），KW:2165–2169；KLC 改用公开函数 | `test_extraction_equals_kos_validate_on_the_same_input`（16 例）、`test_unclosed_repeated_nested_or_missing_fences_are_unreadable`、`test_public_extraction_signature_and_no_private_validator_calls` | K1–K4、K6 杀死 | 已修复；与 `kos_validate.py:437–499` 的码与消息等价（KOS2108、KOS2110–2116）。副作用见 R2F2-01 |
| [S7R] (a) KOS3527 | KW:113（exit 2）；CR:157、CR:165、CR:287–288 | `test_folded_table_equals_the_pre_fold_table_except_kos3527`、`test_tools_never_use_superseded_s2_functions_or_kos3527`、`test_s3_codes_and_unverifiable_tokens`、TR 计数两项 | K5、R1 杀死 | 已修复（第 5.3 节） |
| R2S4-06 KW / KOS3517 | KW:102（保持 1）；CR:147 | `test_kos3517_stays_exit_1_after_the_call_site_evaluation`（新旧都通过，属锁定测试） | R2 杀死 | 评估，保持 1；理由可信：改为 2 会改变既有测试的总退出码 |
| S3-Q-05 / S5-Q-09 | KW 单一 `CODES` 表，main guard 为最后一个顶层语句 | `test_main_guard_is_the_last_top_level_statement` | — | 已修复 |
| R2S4-04 A-01 与去重 | KPC:584–615；allowlist fixture | `test_fix2_invalid_references_exit_2`（9 例）、`test_fix2_row_level_and_named_supplement_references` | P1 杀死 | 已修复；改名 `supplements` 停止（会改既有读取方） |
| R2S5-08 AUTH 生命周期 | KPC:620–672，钩入 `--assignment-diff` | `test_fix2_allowed_transitions`、`test_fix2_disallowed_changes_stay_outside`（16 例） | P2、P4、P5 杀死；**P3 存活** | 已修复；反向迁移无测试（R2F2-05） |
| R2F1-02 KC 部分 | KC:93–101（`scrubbed_environment`）、KC:115、KC:119（`--ignore-submodules=none`）、KC:166–172（`--exclude=refs/remotes/* --exclude=refs/stash --all`） | `test_fix2_git_subprocesses_run_without_inherited_git_variables`、`test_fix2_status_probes_do_not_ignore_submodules`、`test_fix2_unpushed_probe_counts_tag_and_notes_commits` | C1–C4 杀死 | **部分**：`ls-remote` 核对与逐子模块递归停止（KC:41–49）。停止理由属实：FakeGit 以子串匹配并回落到真实 git（`tests/test_kos_cleanup.py:81–94`、:890–895），任何新探针都会破坏既有 `test_fix1_clone_rows_require_clean_git_state`（:897） |
| R2F1-02 KLC 部分 | KLC:283–295 | `test_git_probes_ignore_inherited_git_environment` | G1 杀死 | 已修复 |
| R2F1-01 / R2S5-02 trigger / closeout 绑定 | KC:42、KC:850（只回显） | — | — | **停止**。理由属实：既有测试默认 argv 带 `assignment_close` 与 `pr_merge`（`tests/test_kos_cleanup.py:160–165`），fixture lifecycle 为 `active`；从记录推出触发条件会使既有 apply 测试改变结果 |
| R2S5-04 | — | — | — | 未修（X-1 否；[FX2]:60），已知限制 |
| R2F1-03 / FIX1-Q-04 | KL:547–565（`bind_records_roots`），KL:578 | `test_fix2_records_root_is_bound_to_the_project`（4 例）、`test_fix2_absolute_records_root_inside_the_project_is_still_refused` | L2、L3、L5 杀死 | **部分**：记录根绑定已做；不带 `--assignment-id` 的非 read 操作的 base 集合解析与默认分支绑定停止（WR:270–271） |
| QL14 / QL15 decide-first | KL:37、KL:842–843 | `test_fix2_decide_before_call` | L1 杀死 | 已修复（adapter 调用次数 0） |
| R2F1-06 / FIX1-Q-03 / S7-Q-02 | KL:98 `FORWARDED_TOKENS`；CR 转发行 | `test_fix2_guard_covers_the_tokens_actually_emitted`、`test_forwarded_record_loading_tokens_are_named` | L4 杀死 | 已修复 |
| R2F1-05 | CR KOS3204 附注 | `test_lease_file_invalid_note_records_the_r2f1_05_evaluation` | — | 评估，按共同限定不新增码；WR:275–278 仍写“专用 token 的评估由 FIX-2 承接”，已过时（R2F2-06） |
| FIX1-Q-07 / G-5 | KLC:743、KLC:747–776（`branch_rewrites`） | `test_branch_rewrites_*` 共 6 项（含不可读的中间提交） | G2–G5、G7 杀死 | 已修复 |
| [S7R] (b) / R2S3-03 原始响应体 SHA | KLC:817–822、KLC:847 | `test_predicate3_raw_body_digests` | G6、G9 杀死 | 已修复。`run` 用 `text=True`（通用换行转换），docstring “no newline normalisation”不精确（R2F2-06） |
| R2S6-01 Profile 部分 | — | — | — | 未修（X-1 否；[FX2]:70），已知限制 |
| R2S7-01 ops 合同文字 | WR:148（第 3.2 节 clone 行守卫），WR:264–271（第 6.3 节 base 集合与失败语义） | 文字项 | — | 已写；与 KC / KL 实现一致 |
| S7-Q-01 / S7-Q-06 / R2S7-03 / S7-Q-03 | WR 第七节、CR 附注、TR | TR 新测试 | R1、R2 杀死 | 已修复；WR:314、WR:324–326 有夸大（R2F2-06） |
| R2S8-01 模板 `pr_ref` | AT0:120（`number` 改为整数占位 `1`）、AT0:131 | `test_assignment_skeletons_pass_the_shared_library_evaluators` | T1 杀死 | 已修复，与 [FX2]:94 一致。照抄的 `1` 是合法但错误的值，删除谓词 4（pulls GET）会以 `pr_not_merged` fail-closed，可接受 |
| R2S8-02 / S8-Q-04 | TP:272 main guard 为最后一个顶层语句；TV 对全部 `tests/test_*.py` 检查 | TV 检查；TP 以脚本运行由 `Ran 8 tests`（S9）变为 15 = discovery | T3 杀死 | 已修复；12 个文件脚本计数之和 362 = discovery 362 |
| R2S8-04(1) / S8-Q-01 / S8-Q-07 / R2S8-03(1) / S8-Q-03 | HS:13；TV | `test_handoff_lease_line_is_a_pointer_and_a_count` 等 | T2、V1、V2 杀死 | 已修复 |
| FIX1-Q-01（20 个） | 各工具新测试 | — | 按执行方规格复跑：`fe6cb9a` 上 19 个杀死，QK14 存活；`19f61e2` 上只有 QQ5、QL17 被杀死 | 已修复。QK14 声称等价，可信但未证明，留给 Quality 复核。执行方 QQ5、QL17 的规格在旧代码上已被杀死，因此不是 FQ:195、FQ:198 存活变异的忠实复现。我按 FQ 位置重做（KC:1103 `missing[:1]`、KL:809）：旧代码存活，新代码分别被 `test_fix2_qq5_receipt_status_names_exactly_what_is_missing`（`tests/test_kos_cleanup.py:1457`）与 `test_fix2_ql17_clone_destruction_resolves_the_base_set`（`tests/test_kos_lease.py:1126`）杀死（R2F2-05） |

**变异汇总：**
- 我的 36 个变异：34 个杀死。存活的两个：
  - P3：KPC:620 加反向迁移 `consumed → active` / `consumed → unconsumed`，是测试缺口。
  - G8：去掉 KLC `mode_size` 的 `fences != 1`，是等价变异：fence 数不为 1 时 payload 已是 None。
- 未变异对照通过；killed 的断言都与变异相关。
- 日志：`r2fix2/mutation.log`、`mutation-q01-new.log` / `-old.log`、`mutation-faithful.log`。

### 5.2 KW 共享抽取对 KC / KPC / KLC / KL 调用点的影响

`load_records` / `load_records_checked` 的行为与 FIX-2 前相同，由 `kos_record_payloads` 逐行抽取，与 `kos_validate._extract_record` 等价。`record_envelope_text`（KW:2165–2169）由“第一个正则匹配”改为“恰好一个可读 envelope，否则 None”。它用 `DEFAULT_LIMITS`（KW:1753，65536 / 24），不读 Profile 限制。

| 调用点 | FIX-2 前 | FIX-2 后 | 退出码 / 错误路径 | 判定 |
|---|---|---|---|---|
| KC:1129 `kw_record_path`；KC:544 blob 读取 | 正则第一个匹配 | 恰好一个 | 不可读即该记录不参与解析 → `authorization_*` / `record_unreadable` exit 2 | 收窄，fail-closed |
| KC:587 快照比对 | 同上 | 同上 | None → snapshot mismatch / `record_unreadable` exit 2 | 收窄 |
| KPC:110 `record_files`；KPC:539 `check_assignment` | 同上 | 同上 | None → `record_unreadable` exit 2 | 收窄 |
| KPC:637 AUTH 生命周期 | — | 新增 | None → 拒绝（`path_outside_allowlist` exit 1） | 收窄 |
| **KPC:422 `mode_fast_path`** | 第一个匹配为 authority 记录即 `authority_bearing_record`（exit 1） | 两份、嵌套、过深、过大 → None → `docs_only`（exit 0） | 探针 `r2fix2/probes/test_zz_probe_fastpath*.py`，日志 `probe-fastpath*-<tree>.log` | **放宽**（R2F2-01）。畸形 JSON 与未闭合 fence 在两个版本中都是 `docs_only`（既有缺口）；单个有效 envelope 两个版本都是 exit 1 |
| KLC:106–118 `find_record_file` | 正则 | 恰好一个 | 不可读即 unresolved → exit 2 | 收窄 |
| KLC:511 `--at-commit`；KLC:543 `--size` | `_extract_record`（私有） | 公开函数 | 不可读即 `record_unreadable` exit 2 | 等价；R2F1-08 解决 |
| KLC:609 `envelope_from_text` | 无文档大小检查 | 加 KOS2108 | 超限 exit 2 | 收窄 |
| KL `load_records` | 同前 | 同前 | 不变 | 等价 |

**R2F1-08：** 已解决。`rg` 结果显示，没有工具调用 `_validator_module` 或 `_extract_record`。`_validator_module`（KW:1756）与 `KOS_RECORD_FENCE`（KW:2137）仍有定义但无人使用，属死代码，只记录。

### 5.3 码表映射

- **KOS3527：** 退出映射 0 → 2（KW:113），码与 token 不变；`UNVERIFIABLE_EXIT0_EXCEPTIONS` 为空集。现在仍不被任何工具发出：`rg` 查无，`test_tools_never_use_superseded_s2_functions_or_kos3527` 断言了这一点。它仍是死表项，但不再是“退出 0 的 unverifiable”例外。
- **KOS3517：** 保持 1（KW:102，CR:147）。
- **登记表 CR 与 TR：** CR:157 行；CR:165 计数“92 个码；1 = 59、2 = 31、0 = 2”与表行一致；CR:287–288 附注。TR 双向一致：变异 R1、R2 都被杀死。
- **新码：** 无。

## 6. 禁令解除条件逐项（[FX2]:193–202）

**`kos_cleanup --apply` 禁令**

| 条件 | 状态 | 证据 |
|---|---|---|
| 1. FIX-2 合并；两条 lane 复核 ≥ Pass with conditions；FIX-2 finding open 0 | **未满足** | 已合并（16:13:32）；本报告为 Pass with conditions；Quality 结论与两份报告的处置尚无 |
| 2. 9 个清理存活变异被杀死或写明等价，并经 Quality 复跑确认 | **部分** | 执行方与我的复跑都是 9 / 9 被杀死（QQ5 以忠实版本计）；Quality 复跑未做 |
| 3. R2F1-01、R2F1-02 resolved；R2S5-04 resolved 或由 Human 接受为残余 | **未满足** | R2F1-01 停止；R2F1-02 部分；R2S5-04 因 X-1 否保持已知限制。本条对 R2F1-01 / 02 只接受 resolved，不接受残余；G-3 预算下 R2 内不再有修复步骤，所以 R2 内不可满足（R2F2-04） |
| 4. WR 写明 clone 行守卫与 base 集合语义（R2S7-01） | **满足** | WR:148；WR:264–271 |
| 5. 另签逐行点名的 `cleanup_task_resources` AUTH | **未满足** | 无此 AUTH |
| 6. 先 dry-run 并附输出 | **未满足** | 无 |

**真实 lease / adapter 禁令**

| 条件 | 状态 | 证据 |
|---|---|---|
| R2 内不得解除（P L79；[S6D] G-2） | **有效** | 规定本身 |
| R2F1-03 / FIX1-Q-04 resolved | **未满足** | 部分修复（第 5.1 节） |
| QL14、QL15、QL17 等 lease 存活变异已杀死 | **满足** | 6 / 6；QL17 以忠实版本计 |
| R2S6-01 Profile 部分 resolved 或由 Human 接受 | **未满足** | X-1 否；尚无接受记录 |
| R2S6-03 / R2S6-05 按 [S6D] G-6；另一份 Decision | **未满足** | 未签 |

**结论：** 两项禁令都**不能解除**。在 R2 内，`--apply` 禁令受条件 3 所限不可解除，adapter 禁令按规定不可解除。解除无论如何都另需 Human AUTH，目前不存在这样的 AUTH。AS:2604–2617 与 WR:324–327 的禁令状态表大体如实；但 WR:314 / WR:324 把条件 2 写成“已满足”，漏了 Quality 复跑（R2F2-06）。AS:2609 的写法“Executor 一侧满足；Quality 复跑未做”是准确的。

## 7. 披露的偏差

| 偏差 | 可接受性 | 记录准确性 |
|---|---|---|
| (i) `4ac1c49` 的 author / committer 为 `t <t@x>`（AS:2523–2525） | API：`commit.author` 与 `committer` 都是 `{t, t@x}`，GitHub `author` / `committer` 为 null（不关联任何账号），`verified: false`（unsigned，与其余提交相同）；推送者为 `shchnk1103`（activity `45392296816`，13:22:59）。这是临时仓库环境变量泄漏造成的**占位身份**：不是冒用他人，没有关联到任何真实账号，也不改变授权或推送责任 | **不准确**：AS:2525 称“squash merge 时 `main` 上的提交身份不取自分支提交”，但 `fe6cb9a` 的提交信息末尾是 `Co-authored-by: t <t@x>`，占位身份已永久进入 `main`。这是归属与记录准确性问题，严重度 Minor（R2F2-02）；不建议改写 `main` |
| (ii) 停止项转为已知限制 | **[FX2] 允许**：[FX2]:33“停止该项并报告，该项保持已知限制，不得变通”；[FX2]:227 不得以本 AUTH 开第二个 PR。不是 Decision 之外的承接 | 如实（EV:1309–1343；AS:2604–2617）。后果是 R2 内禁令条件 3 与 adapter 前置条件不可满足（R2F2-04）。另外标准不一致：KOS3527 允许收紧既有测试（见 (iv)），其他项却因“只追加测试”而停止 |
| (iii) 第 2.6 节以外的过时措辞未改 | 可接受：AUTH scope (6) 把 `ops/` 的改动限于 2.6 所列更正与已知限制表 / 登记表行；披露的 WR:200、WR:275–278、PL:89–90、TP:96 注释不在其内，不改是正确的 | **不完整**：未披露的另有两处。WR:294–298（第七节导语仍写“承接方为 FIX-2”与“FIX-2 未获确认时…”）属 2.6 要求更新的第七节，应改未改；WR:333（第八节“AUTH 生命周期迁移…目前都只能人工核对”）在 R2S5-08 修复后已过时（R2F2-06） |
| (iv) `851456a` 收紧既有断言 | TR 计数同步属 [FX2]:29 的码表例外。`test_kos_ledger_check.py` 与 `test_kos_plan_check.py` 各 −1 行，把 `UNVERIFIABLE_EXIT0_EXCEPTIONS` 断言为空集并跟随 KOS3527 映射：这是授权变更的必然结果，比原断言更严格，没有削弱既有语义，但字面上不是“只追加” | 已披露；建议 Human 追认（D-13 (a)） |
| 批准卡片 | 一次，在真实拦截之后（首推与 `gh pr create`，AS:2499–2501），符合 S8-ORC-01；两次推送等待中断不计为批准（AS:2526）；RES-20 删除没有拦截，也没有卡片（AS:2585） | 无法独立复核拦截本身（Non-claims） |

## 8. 测试、记录校验与托管 CI

| 项 | 结果 |
|---|---|
| 本地全套（代码树在自建可执行临时目录，`TMPDIR` 为自建 `/dev/shm/r2f2-*`，用后删除） | 3.10.21 / 3.12.14 / 3.13.5 各 `Ran 362 tests` OK，exit 0；跑后与 tree `diff -rq` 为空；输出中的 “skipped” 只出现在 docstring 中 |
| 脚本计数（R2S8-02 推广） | 12 个文件逐一 `python3 tests/<f>.py` 与 `-m unittest` 计数相等，合计 362 = 362 |
| 混合运行（新测试 + 旧代码，3.12） | FAILED（failures=45，errors=29）：schemas 20、plan_check 29、ledger_check 9、lease 7、contract_registry 4、cleanup 3、portable_ops 2（`r2fix2/hyb-fails.txt`） |
| `kos_validate`（scratch 根：`templates/` + AS + 12 份 Decision + 8 份 AUTH，`--as-of` 16:13:00 与 16:40:00） | exit 0，`structural_result: pass`，只有 KOS2006（`.kos/project.json`） |
| `kos_ledger_check --consistency --accept-proposed` | exit 0，21 行，只有 3 条 info 级 KOS3418 |
| `kos_ledger_check --size --accept-proposed` | **exit 1**：KOS3103 `envelope_size_budget`，52225 ≥ 49152（65536 的 75%）。`19f61e2` 上为 48878，exit 0（R2F2-03） |
| 托管 CI（`tests.yml`，3.10 / 3.12） | 13 个推送提交各有独立 run，全部 success，例如 `6455a22` `37177391691`、`4ac1c49` `37179726588`、`5061ff5` `37181752085`。最终 head `76bac97` run `37182265454`（3.10 `111377040085`、3.12 `111377040136`，14:15:22–14:16:19；GitGuardian `111377035824`）；`main` `fe6cb9a` push run `37188228125`（success，16:13:34–16:14:32；3.10 `111394696478`、3.12 `111394696638`）。四个 job 日志各 `Ran 362 tests` / `OK`，`WorkspaceTemplateTests` 5 项都执行了，没有 skipped |
| 逐提交推送 | 每个提交都在上一个提交的 CI 结束后才提交，各有独立 CI |
| 最终 head 复跑（执行方，box） | `fix2-work/tests-final-<v>.log`：head `76bac97`、`dirty=0`，14:15:42 起，3 个解释器各 362 OK；按规则未在仓库中预先声称（承接项） |

## 9. 分支

| 项 | 证据 | 判定 |
|---|---|---|
| RES-20 T1 次序 | [S9D] 确认 13:30 → open 0（255）→ `5061ff5` CI 全绿 14:05:51 → 删除 14:08:12（activity `45394312150`，`branch_deletion`，`before` `386e98e4e05bd48290fcea6ca89bfc5212e5add9`，actor `shchnk1103`；PR #29 `head_ref_deleted` `32430706899` 14:08:13）→ 写回 `76bac97` 14:15:10 → merge 16:13:32 | 次序正确；branches GET 404 |
| RES-20 pr_ref 与写回 | `6455a22` 起为 `{29, 386e98e…, 19f61e2…, #M-S1..S9}`；`fe6cb9a` 上 `released`，receipt `observed_at` 14:08:13 | 一致；T2 期限 2026-10-05 14:08:12，已满足 |
| RES-21 | 平台 `76bac97`（未保护）；行 `live`，`created_at` 12:34:15 `platform_event`（activity `45390167336`），baseline `19f61e2…`；pr_ref `{30, null, null, #M-S1..S9}` | 合规；一次 T0 更正（`3cbb8eb`，`executor_clock` → `platform_event`），被 `branch_rewrites` 正确报告 |
| RES-1..21 漂移 | refs 只有 `main` 与 RES-21；RES-2..20 均为 `released`，RES-1 clone 在 box 且 `live` | 无漂移，无未登记分支 |
| BRANCH-DELETE AUTH | 零 diff；有界类别 13 行 | 使用合规；S10 行为第 14 行，F-6 至多第 15 行 |

## 10. T3

- **S9 的 T3（2026-10-05 12:24:40 +08:00）：已满足。**
  - reconcile 在 14:05:06–14:05:22 运行，`--default-branch origin/main`，在删除之前（AS:2599–2600；box `fix2-work/t3/c12/`）。
  - 报告随 `fe6cb9a` 于 16:13:32 进入 `main`。RES-20 的删除由写回反映。
- **FIX-2 的 T3：2026-10-05 16:13:32 +08:00**（合并时刻 + 24h，覆盖 RES-1..21）。
  - 如果 S10 PR 赶不上，Orchestrator 须在 **2026-10-05 12:13:32 +08:00** 前开 F-6 record-only PR。该 PR 用 RES-22，即预算第 15 行。
  - 该 PR 的 merge 同样要求本轮 findings open 0。

## 11. ID 登记与 open 计数

- **S9 轮：** 我从两份落库的 S9 报告中独立抽取 R2S9-01..06 与 S9-Q-01..06，共 12 个，没有多余。DS“§6 追加 15”（DS:1001–1037）中每个 ID 各有一行处置。
  - 243 + 12 = **255**，open **0**，与 AS:2534、DS:1037 一致。
  - 基数 243 沿用我 S9 报告第 11 节的独立核对。
- **FIX-2 PR 内：** 没有来自 required lane 的新 ID。
- **本报告：** 新增 R2F2-01..07（7 个）。连同 Quality FIX-2 报告的 ID，须在 S10 开始前按 M-03 处置，两份报告在 S10 PR 中逐字节落库。
- **状态同步：** `main` 上 `current_phase`（AS:10）与 Current Status 仍为“FIX-2 … in progress”，同步属下一个记录 PR（承接项）。

## 12. 设计放宽与环境

- **设计 / schema / 冻结路径：** 零 diff，无放宽。
- **代码：** KOS3527 → 2 与各处共享抽取都是收窄。唯一的放宽是 KPC fast path（R2F2-01）。它属于工具对 V-F01-6 之外的附加防线，不涉及 authority-bearing 路径前缀（KPC:414），但违反 [FX2]:29 与 AUTH scope 的 “narrowing and never widening”。
- **环境：** 自 2026-10-04 12:25:22 起：
  - `/var/lib/dpkg/status` 与 `/var/log/dpkg.log` 的 mtime 仍为 2026-10-01 17:58:16；`/var/lib/dpkg`、`/var/lib/apt`、`/var/cache/apt` 无新文件。
  - 全盘无新 dist-info / egg-info / `.pth`，无新的 site-packages 文件，无新的 `bin` / `sbin` 文件；没有 `~/.kos`。
  - 三个解释器版本不变：二进制 mtime 2026-10-02 22:04:12。
  - 执行方 `fix2-work/env-check-1.log`（14:05:54）与 `env-check-2.log`（16:13:06，窗口自 12:25:22 起）的结论与我一致：root 拥有的只有平台日志；box 用户文件为平台与浏览器文件，其中有 12:46 的平台升级 ack `upgrade-03b742d`，不属执行方安装。
  - `env-check-2` 截止 16:13:06，比 merge 早 26 秒；我的检查覆盖到 16:46。`/workspace/kos-ws-001-review/` 下的写入是 review lane 的。
- **禁令：** 本 PR 没有对真实路径运行 `kos_cleanup --apply`，没有做真实 lease 或 adapter 操作。平台与 box 上都没有相反迹象。

## 13. Findings

| ID | 严重度 | 位置 | 问题 | 建议 |
|---|---|---|---|---|
| R2F2-01 | Minor | KPC:422–424；KW:2165–2169；对照 `19f61e2` KW:2036–2044；[FX2]:29；AUTH scope “narrowing and never widening”；P:382（V-F01-6） | `record_envelope_text` 改为“恰好一个可读 envelope”之后，`--fast-path` 不再把以下 docs-only 路径上的 `.md` 判为 `authority_bearing_record`：含两份 Decision envelope、嵌套在通用 fence 中、深度 80 层，或超过 64 KiB。这些文件现在是 `docs_only`、exit 0，而在 `19f61e2` 上是 exit 1（探针日志 `probe-fastpath-*.log`）。实际 authority 影响有限：这些记录在任何工具中都不可读，也不在 authority-bearing 路径前缀内。但这是本 AUTH 明令禁止的“放宽”，而且是共享库变更对调用点的未披露副作用（EV 的调用点评估没有列出 KPC:422）。畸形 JSON 与未闭合 fence 在两个版本中都是 `docs_only`，是既有缺口 | Human 按 D-13 (a) 处置。FIX-2 AUTH 已用尽，G-3 预算内没有代码步骤，R2 内无法修复。建议：(1) 在 S10 记录中列为已知限制（WR 第七节 / PL 第十一节的更正需另行授权，可放在 R5）；(2) R5 修复：fast path 对存在任何 `kos-record` fence 但抽取结果不是 ok 的情况报 `record_unreadable`（exit 2），并补探针中的 6 种情形与畸形 JSON 用例；(3) 修复之前，fast path 的 `docs_only` 只作辅助，人工核对变更的文档中没有 `kos-record` fence |
| R2F2-02 | Minor | `4ac1c49`（API `commit.author` / `committer` = `t <t@x>`，GitHub author null）；`fe6cb9a` 提交信息末行 `Co-authored-by: t <t@x>`；AS:2523–2525 | 占位身份不是冒用，也不关联任何账号，推送者与授权链不受影响。但 (1) 它违反了记录中规定的提交身份（AS:2387）；(2) GitHub 的 squash 把分支上的其他作者写成 `Co-authored-by`，所以占位身份已永久出现在 `main` 的归属中；(3) AS:2525 “squash merge 时 `main` 上的提交身份不取自分支提交”与事实不符 | 下一个记录 PR 只追加一条更正：写明 `fe6cb9a` 带 `Co-authored-by: t <t@x>`，该身份为占位、不对应任何人。Human 接受这一残余，**不改写 `main`**（改写需要 force-push）。今后每次推送前除了检查 `env | grep ^GIT_` 外，还核对 `git log --format='%an <%ae>|%cn <%ce>'` |
| R2F2-03 | Minor | AS envelope（`--size`：52225 / 49152 / 65536）；P:106–110（R2A-09，archive 延后）；CR:73 KOS3103；[FX2]:210（第 7 节第 5 项未列 `--size`） | FIX-2 使 Assignment envelope 首次达到 `envelope_size_budget`：`kos-ledger-check --size` 在 `fe6cb9a` 上为 exit 1，在 `19f61e2` 上为 48878、exit 0。P:107 的预测（约 30 行才达到 75%）偏差很大，因为每个已释放行约 3 KB，21 行已到 52 KB。距 KOS2113 硬上限（整条记录不可解析，所有工具 `UNKNOWN`，`kos_validate` 报错）只剩 13311 字节，约 4 个分支生命周期。执行方的交付核对没有运行 `--size` | S10 开始前由 Human 决定：(1) S10（含 RES-21 写回、S10 行与 `current_phase` 更新，约 +3–4 KB，约 56 KB）与可能的 F-6 行在 R2 内接受预算告警，每个后续 PR 必须运行 `--size` 并记录字节数；(2) R2 收尾前（R-b）起草 P:108 所述的 archive Decision，或另定精简规则，在下一阶段新增行之前生效；(3) R5 中让 `record_envelope_text` 读取 Profile 限制 |
| R2F2-04 | Minor | [FX2]:29、[FX2]:33、[FX2]:197、[FX2]:201、[FX2]:227；KC:41–49、KC:850；WR:270–271；`tests/test_kos_cleanup.py:81–94`、:160–165、:897 | 停止项符合 [FX2] 规则，但造成两个后果。(1) `--apply` 禁令条件 3 只接受 R2F1-01 / R2F1-02 resolved，G-3 预算不允许 FIX-3，所以该禁令在 R2 内**不可解除**；adapter 的 R2F1-03 前置条件同理。(2) 停止的根因是 Decision 规定“测试只追加”，而这些修复必须改既有测试（FakeGit 子串匹配、默认 argv）。执行方对 KOS3527 收紧了既有断言（偏差 (iv)），对其他项却停止，标准不一致 | Human 在 S10 记录中明确：两项禁令在 R2 内不解除；R2F1-01 / 02 / 03 承接 R5 或后续 Decision。后续 Decision 应点名允许修改的既有测试（`test_fix1_clone_rows_require_clean_git_state`、Env 默认 argv、相关 boot / install 测试、allowlist `supplements` 读取方），并要求同时证明修改不削弱原语义。追认偏差 (iv) |
| R2F2-05 | Note | KPC:620–623；`tests/test_kos_plan_check.py:1070`；`tests/test_kos_cleanup.py:1457`；`tests/test_kos_lease.py:1126`；FQ:195、FQ:198 | (1) 变异 P3（在 `AUTH_LIFECYCLE_TRANSITIONS` 中加入 `consumed → active` / `consumed → unconsumed`）存活：没有测试锁定反向迁移被拒绝。(2) 执行方的 QQ5 / QL17 变异规格在 `19f61e2` 上已被既有测试杀死，不能证明这两个存活变异已被处理；修复本身由我的忠实版本证实。(3) QK14 的等价性只是可信，没有证明 | (1) 下一次代码步骤（R5）追加反向迁移的负向测试；(2) 今后 FIX 证据中的变异规格须先在修复前提交上证明存活；(3) QK14 由 Quality 复跑时确认 |
| R2F2-06 | Note | WR:294–298、WR:314、WR:324–326、WR:333、WR:200、WR:275–278；PL:89–90；TP:96；KLC:817–822；[S9D]:128 与 DS:1001；KW:1756、KW:2137 | 记录与合同措辞：(1) WR:314 与 WR:324 写清理工具 9 项“已满足”，漏了 [FX2]:196 要求的 Quality 复跑（AS:2609 写对了）。(2) 第七节导语 WR:294–298 仍写“承接方为 FIX-2”与“FIX-2 未获确认时…”，属 2.6 应更新而未更新、也未披露。(3) WR:333 “AUTH 生命周期迁移…只能人工核对”在 R2S5-08 修复后已过时，未披露。(4) 已披露的过时措辞：WR:200、WR:278、PL:89–90、TP:96。(5) KLC `raw_body_sha256` 的 docstring “no newline normalisation”与 `text=True` 不符。(6) [S9D]:128 写“§6 追加 12”，DS 正确编为 15，但没有披露与确认原文的差异。(7) KW 的死代码 `_validator_module` 与 `KOS_RECORD_FENCE` | 都不影响行为。(1)、(6) 在下一个记录 PR 中只追加更正；(2)–(5)、(7) 列入 R-b 核对清单，在下一次获授权修改 `ops/` 与 `scripts/` 时更正（R5）。CL 的 G-1 CL-only 更正引用 WR 第七节时，应注意 (1)、(2) 两处 |
| R2F2-07 | Note | — | 下一步承接清单 | 见第 14 节 |

## 14. 下一步前的条件与承接项

**条件（S10 开始之前）：**
1. Human 按 M-03 处置 R2F2-01..07 与 Quality FIX-2 报告的 ID（open 0）；两份 FIX-2 报告在 S10 PR 中按原字节落库。
2. R2F2-01 涉及 F-01 规则，按 D-13 (a) 由 Human 明确处置：接受为已知限制并指定 R5 修复，或另立 Decision。在此之前，fast path 的 `docs_only` 只作辅助。
3. R2F2-03：Human 决定 R2 剩余 PR 对 `envelope_size_budget` 的处理，以及 archive / 精简 Decision 的时点；S10 PR 必须运行 `--size` 并记录。
4. 追认偏差 (i)（R2F2-02 的残余，不改写 `main`）与 (iv)；确认停止项为已知限制，以及两项禁令在 R2 内不解除（R2F2-04）。
5. G-1：Orchestrator 起草 CL-only Decision + AUTH（`PD-` / `AUTH-KOS-WORKSPACE-001-R2-CL-FIX`），交 Human 逐字确认，在 S10 PR 中执行。
6. T3：FIX-2 的 reconcile 报告须在 **2026-10-05 16:13:32 +08:00** 前进入 `main`；赶不上时至迟 **12:13:32** 开 F-6 record-only PR（RES-22，预算第 15 行）。
7. 两项禁令持续有效：不对任何真实路径（含 RES-1）运行 `kos_cleanup --apply`；不做任何真实 lease 或 adapter 操作。

**承接项（下一个记录 PR，即 S10 PR 或 F-6）：**
- **补记 FIX-2 的 check 与 merge：**
  - 最终 head `76bac97`：run `37182265454`，jobs `111377040085` / `111377040136`，GitGuardian `111377035824`。
  - `main` `fe6cb9a`：push run `37188228125`，jobs `111394696478` / `111394696638`。
  - merge 命令输出：box `fix2-work/merge.log`，16:13:29–16:13:33，exit 0；activity `45400206150`。
  - 最终 head 复跑：`tests-final-<v>.log`，3 × 362 OK。
  - 第二次环境检查：`env-check-2.log`，16:13:06。
- `AUTH-KOS-WORKSPACE-001-R2-FIX-2` 标 `consumed`；`current_phase`、Current Status、Next handoff、Stage dependencies 同步为“FIX-2 merged”。
- RES-21 pr_ref 补成 `{30, 76bac97dbc64c2a4abd59d2e7a701901a047dfc7, fe6cb9a8fcb2cb9233b65d58a0a58a3544e142c4, #M-S1..S9}`；S10 按 T1 删除（核对 before = `76bac97`），24 小时内写回；登记 S10 分支（第 14 行）；按 [S9D] G-3 在 S10 第一个提交中更新预算表。
- R2F2-02 与 R2F2-06 (1)、(6) 的只追加更正；运行并记录 `--size`。
- D-7（`README.md` 一行索引、`docs/project-adaptation.md` 最小澄清）继续在 Residuals 与 R-b 核对清单中跟踪。

## 15. Non-claims

- 审阅者为 `KOS Architecture Reviewer`（agent id `fcb4dac4-3537-48b6-9d1b-1659f0fe9f9e`），独立于执行线（iOS开发大师 / Executor），受 DoubleShy0N 指派为 Architecture reviewer。如实披露：与执行线共享同一台主机（box）与同一 gh 账号 `shchnk1103`。本报告不自行认定独立性，是否满足 required-independent 由 Human 最终判定。
- 本报告不接受、不修改、不取代任何 Decision，不签发或消费任何 AUTH，不授权任何 merge、分支删除或禁令解除。
- Human 12:10、13:30 与 16:12 的原话来自记录（AS:2456、AS:2529）与本轮指派说明；聊天原文本身无法从仓库独立核对。
- 执行环境自动审查的拦截与批准卡片无法从仓库或 `fix2-work/` 独立复核；第 7 节的判断依据是记录与平台 activity。
- **未运行的命令与未核验的依据：**
  - 未运行执行方的 `--reconcile` 与 `--registration`（需要 git 仓库）；漂移结论来自平台 GET 与台账的独立比对。
  - 未核验 merge 与删除的命令行本身，只核验平台结果。
  - QK14 等价性与 R2F1-01 停止理由的判断基于代码阅读与推理，未用改写既有测试的方式实测。
- **范围外：**
  - 自动 review 机器人的评论只作为平台事实记录，不是本报告的依据，也不是 required lane。
  - Quality lane 的 FIX-2 结论不在本报告范围内。

## 16. 已授权 / 待授权 / Blocker

- **已授权：**
  - Human 2026-10-04 12:10 确认 [FX2]：`PD-` / `AUTH-KOS-WORKSPACE-001-R2-FIX-2`，X-1 / X-2 / X-3 否，放置 (a)，KOS3527 → 2。
  - Human 13:30 确认 [S9D]：G-1..G-3 默认，RES-20 按 T1 删除。
  - FIX-2 依 `#M-S1..S9` 与 FIX-2 Decision squash-merge（`fe6cb9a`）。
  - RES-20 依 BRANCH-DELETE AUTH 按 T1 删除并写回；RES-21 保留。
  - Human 16:12 指示：停在 S10 之前，两条 lane 复核 FIX-2。
- **持续有效的禁令：**
  - 真实路径 `kos_cleanup --apply`：不得解除。条件 1、2（Quality 复跑）、3、5、6 未满足；条件 3 在 R2 内不可满足。
  - 真实 lease / adapter 操作：R2 内不得解除；R2F1-03、R2S6-01 未满足，另一份 Decision 未签。
  - 没有任何解除禁令的 AUTH。
- **待授权：**
  - Human 对 R2F2-01..07 与 Quality FIX-2 ID 的 M-03 处置：R2F2-01 的 D-13 (a) 处置；R2F2-03 的预算处理与 archive Decision；R2F2-02 残余与偏差 (iv) 的追认；R2F2-04 的禁令声明。
  - CL-only Decision + AUTH（G-1）的逐字确认；S10 Entry；S10 中按 T1 删除 RES-21；必要时的 F-6 record-only PR。
  - D-7。
  - 将来解除禁令所需的 `cleanup_task_resources` AUTH 与真实 adapter Decision。
  - 任何修改 `ops/`、`scripts/` 的后续修复（R5 或新 Decision）。
- **Blocker：** 无。
