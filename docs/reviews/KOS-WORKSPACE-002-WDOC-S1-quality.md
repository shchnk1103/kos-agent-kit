# KOS-WORKSPACE-002 W-DOC S1 实现审阅（Quality lane）

- 审阅对象：PR #52（shchnk1103/kos-agent-kit），head `R` = `c8a6c6a6ea120e3c375ca2679c9b65caf47b7aaf`，base `B` = `014fea1d7f74b9cf7125027f1327b83dd8dc14c8`；单提交，35 个文件（19 A、16 M）；CI run `38904832298`。
- 依据：phase doc Rev 7（`docs/design/kos-workspace-002-phase-W-DOC.md`，56064 B，sha256 `ab15659f5bd5abb5a6c8383e12372550cc26bc8530a25277372e0c247e60d5bc`）7.3 第 1 项；范围按 Human 20:20 收敛标准：只审实现（scripts、schema、tests、fixtures、ops、templates、CHANGELOG、记录变更及其对后续阶段的影响），已审文档只做逐字节比对。
- 审阅时刻：2026-10-16 21:06–21:20 +08:00；核对时 PR #52 仍为 open，head 仍为 `R`，`branches/main` 仍为 `B`（21:14:37 +08:00 GET）。
- 审阅方式：只读。GitHub 只用 GET（`/usr/local/bin/gh api`、`gh run view --log`）与 `git fetch`；没有 commit、push、评论、review、approve 或 merge；没有接受任何 Decision，没有签发或消费任何 AUTH；没有安装，没有改 git 配置；没有删除任何文件或目录。
- Architecture lane 的报告（含 Rev 7 与本轮）本 lane 未阅读，只做了 sha256 / `cmp` 字节比对。
- 共享说明：box 与 gh 账户 `shchnk1103` 由本 Human 的全部 agent 共享（含 Engineer 与 Architecture lane）；本报告的 GET 与 Engineer 使用同一账户。

## 1. 结论

**Pass with conditions。** 没有「必须合并前修」的发现；`R` 不需要改动。条件只有一项且不改代码：请 Human 接受 WDOCS1-Q-01、Q-02、Q-03 并记入 S1 History（或 closeout），Q-04–Q-07 为 Info，可直接记入 History。

- 7.3 第 3 项的全部期望在 `R` 上独立复算成立（第 5 节）；`bash tests/run.sh` 412 OK（完整 clone）与 412 OK（skipped=1，depth-1，与 CI 相同）。
- 9 项负对照中 8 项按期望报错，1 项（重复 `carrier_history` 项，NC-6）暴露 Q-01 的静默折叠。
- WDOC7-Q-04、WDOC7-Q-05 已完整处理；A-06 按变更说明与草案文字判定为已处理（第 4 节）。

## 2. 发现

| ID | 严重度 | 位置（`R`） | 内容 | 建议 | 标签 |
|---|---|---|---|---|---|
| WDOCS1-Q-01 | Low | `scripts/kos_ledger_check.py:1678` | `carrier_history_check` 用 `{item["pr"]: item}` 建表，同一 `pr` 的多项完整定稿项后者覆盖前者。负对照 NC-6：#51 写两项、第一项 `head_sha` 错误时 `--closeout` exit 0、无诊断；错误项放最后时才报 `ledger_drift`。phase doc 3.4（WD:96）要求“每个已合并承载 PR 都必须在 `carrier_history` 中有一项，且与查询一致”，错误的重复项不应被静默接受。S1 当前只有 1 项，不受影响 | 后续阶段在第二项写入之前加入“同一 `pr` 的完整定稿项多于 1 项 → `ledger_drift`”及其测试；在那之前，写入 `carrier_history` 的 PR 由审阅逐项核对 `pr` 唯一 | 可记入 History / 请 Human 接受 |
| WDOCS1-Q-02 | Low（后续阶段） | `scripts/kos_workspace.py:237`、`schemas/kos-resource-ledger-v1.schema.json:206-210`；对照 `ops/workspace-resources.md:100`、:278，WD:95 | 偏差 6：本 PR 落库的 ops 文字要求保留后登记的行定稿为 `released`（`method: platform_query`），但 schema 枚举与 `EVIDENCE_METHODS` 都没有 `platform_query`；第一次按 ops 定稿这样的行时会被 schema 与 evaluator 拒绝（`extension_schema_invalid`，fail-closed，不是静默放行）。S1 没有行，不影响本 PR | 在第一个可能写 `w-doc-1` 保留行的阶段之前，由后续 revision 二选一：把 `platform_query` 加入枚举与 evaluator（加 parity 用例），或改 ops 文字用现有 `hosting_api` | 可记入 History / 请 Human 接受 |
| WDOCS1-Q-03 | Low（后续阶段） | `scripts/kos_ledger_check.py` `--timeliness` 入口（无 `--events` 时 usage error，exit 64）；对照 WD:106、`ops/workspace-resources.md:267` | 偏差 7：文档写 T2 对象“来自第 4 节列举或离线 events”，实现只有离线 events。没有 events 时为 usage error（exit 64），不会误判为按时；但后续阶段做 T2/T3 核对时必须自行从只读 GET 构造 events | History 记明“`--timeliness` 在 `w-doc-1` 下只接受 `--events`”；在线列举留给后续 revision 或删去“列举或”字样 | 可记入 History / 请 Human 接受 |
| WDOCS1-Q-04 | Info | `ENTRY_COMPARED`（`kos_ledger_check.py:1659`）；Assignment `carrier_history[0].raw_sha256.pull` | 偏差 9 的范围比 PR 描述写的更宽：不只列举页，单个 PR 的 `pulls/51` 响应体也会变（Assignment 记 `84fd9d6b…`，本次 GET 为 `7a949070c969dc25593385162fd123b69d19dcacb6fa57edf9ee4f5c4ed664e7`；events `3a817f27…` 与 activity `2e9de21c…` 不变）。工具不比较 `raw_sha256`，所以不产生 drift | History 写明 `raw_sha256` 是取得时刻的记录，`pull` 与列举页的值事后不可复算；复核以派生字段为准 | 可记入 History |
| WDOCS1-Q-05 | Info（后续阶段） | `kos_ledger_check.py:1321`、:1324 | `issues/<n>/events?per_page=100` 与 activity 查询都只取一页。事件超过 100 条的承载 PR 可能取不到 `head_ref_deleted`，派生值为 `null` 并与定稿值不一致，报 `ledger_drift`（fail-closed 的误报，不会漏报） | 后续阶段遇到长寿 PR 时补分页；现阶段记入 History | 可记入 History |
| WDOCS1-Q-06 | Info | `kos_ledger_check.py:1557-1561` | 在线查询的仓库名取自 `--repository`，缺省回落到 `git remote get-url`。本 lane 的 clone 的 `origin` 是本地路径，所以复算时加了 `--repository shchnk1103/kos-agent-kit`，与 7.3 字面命令不同；Engineer 的 clone `origin` 是 GitHub URL，不受影响 | History 注明只读核对者的 clone 需要 `--repository` | 可记入 History |
| WDOCS1-Q-07 | Info | `kos_ledger_check.py:1251`、:1505-1522 | `--observations` 以 `[status, null, "<raw>"]` 形式提供原文时，工具实际计算了原文的 sha256（本次离线与在线的 `carrier_history[].raw_sha256` 完全相同），但 `carrier_enumeration.raw_sha256_basis` 仍固定写“unavailable: injected observations carry parsed JSON bodies…”，文字与行为不符 | 后续顺手改为按答案形式区分；不影响判定 | 可记入 History |

基线 sha：上表行号与内容全部取自 `R` = `c8a6c6a6ea120e3c375ca2679c9b65caf47b7aaf`。

## 3. 9 项偏差的裁定

| # | 偏差（PR 描述） | 裁定 | 依据 |
|---|---|---|---|
| 1 | credential helper 以命令行 `-c` 覆盖 | 可接受 / 记入 History | 只在命令行生效，没有改配置文件；本 lane 的 fetch 用同样方式，`git config` 未变 |
| 2 | V-WDOC-1..19 放在新键 `wdoc_steps.S1` | 可接受 / 记入 History | V-COV-1 把 `steps` 钉为 60 个 R2 V-ID，放进去会使既有测试失败；`WdocCoverageTests.test_wdoc_vrows_are_listed_and_referenced` 对新键施加同一引用规则。负对照 NC-9：删去 V-WDOC-19 后该测试失败 |
| 3 | parity 用例放在新 fixture | 可接受 / 记入 History | `tests/fixtures/kos_workspace_cases.json` 不在 7.1 内，新文件名符合 7.1 的 `kos_ledger_wdoc_*.json`；26 例，含 `"unverifiable"`。NC-8：翻转第 1 例 `valid` 后 `test_wdoc_carrier_keys_parity` 失败 |
| 4 | golden + CI depth-1 下跳过对象比较 | 可接受 / 记入 History | 完整 clone 412 OK（与旧脚本逐字节比较且 golden 等于旧脚本输出）；depth-1 本地 412 OK（skipped=1），与 CI 两个 job 相同。NC-7：改 golden 1 处后 `test_golden_fixture_matches_the_baseline_when_available` 失败 |
| 5 | reports schema 不在 7.1 内（新输出键为顶层） | 可接受 / 记入 History | 没有修改清单外路径；新增键不影响既有报告字段；后续若纳入 reports schema 需单独 revision |
| 6 | `platform_query` 不在 `EVIDENCE_METHODS` | 可接受（S1）/ 记入 History；后续阶段在首次使用前必须解决 | 见 WDOCS1-Q-02；S1 无行，fail-closed |
| 7 | `--timeliness` 只按 `--events` | 可接受 / 记入 History | 见 WDOCS1-Q-03；无 events 为 usage error，不放行 |
| 8 | PM 工作单 sha 截断后缀笔误 | 可接受 / 记入 History | 完整值 `ab15659f5bd5abb5a6c8383e12372550cc26bc8530a25277372e0c247e60d5bc` 与 box 原件、落库 phase doc、Assignment `phase_docs`（3 处）、AUTH（1 处）、Decision（2 处）、CF 确认文件（2 处）一致；git_blob `2ff86eb9c0837c6237fd89dd6fad7c9d700ae47f` 与 `R` 树一致。笔误后缀 `05d5e6` 出现在 WA 的 sha `c1e741b8af1ebf1b1f469d91f111754ef05d5e6a…` 中，推断是工作单把 WD 与 WA 的值混写；所有记录中都没有 `05d5e6` 形式的 phase doc sha |
| 9 | 列举页 raw sha 随 PR 编辑而变 | 可接受 / 记入 History | 本次列举页为 `de19793a22f34a3c4c2e792ee28ec7cc181e398c1946cfe133e60debde62ed1a`（Engineer 为 `aad53f1e…`）；工具不比较 raw sha；同一批响应体离线复算结论与在线相同（第 5.3 节）。范围更宽的情况见 WDOCS1-Q-04 |

## 4. WDOC7-Q-04、WDOC7-Q-05、A-06

- **WDOC7-Q-04（终止项绑定）：已处理。** `carrier_history_check` 对终止项：至多 1 项且在末尾；lifecycle 必须为 `closed`；绑定到 open 时须是唯一 open 承载 PR 且 `head_ref` 相同，绑定到 merged 时须是 `merged_at` 唯一最晚者且 `head_ref` 相同；closed 未合并、不在列举中、`merged_at` 并列、`head_ref` 不同都报 `ledger_drift`。`CloseoutTests.test_terminal_item_rules`（`tests/test_kos_ledger_wdoc.py:696-747`）覆盖 (a)–(f) 与这四种情形。负对照 NC-3（lifecycle `ready` 时加 #52 终止项）只报 `closeout terminal item: the Assignment lifecycle must be closed`；NC-4（`closeout_carrier: false`）报 `extension_schema_invalid`（oneOf）。
- **WDOC7-Q-05（`deletion_before` 不可验证）：已处理。** schema `carrier_history_entry.deletion_before` 为 `sha40` 或 `const "unverifiable"`（schema:1258-1266），evaluator 与 parity 用例一致；`_deletion_record` 找不到合并后的 branch_deletion 时派生 `"unverifiable"`。负对照 NC-5：activity 可用时把 #51 的值改为 `"unverifiable"`，报 `carrier_history entry differs from the query: ['deletion_before']`。
- **A-06：已处理（判定范围受限）。** 本 lane 未阅读任何 Architecture 报告，只依据 phase doc、PR 描述的变更说明与 WA 草案文字判定：PR 描述把 WDOC7-A-06 写为“终止项与 carrier_history 各类错误使用可区分的 `ledger_drift` message”。实现中绑定、数量/位置、lifecycle、缺项、不一致、孤立项各有不同 message（例如 NC-1 与 NC-3 的 message 不同），测试断言绑定/数量/lifecycle 三类 message 互不相同。若 Architecture 对 A-06 的原意超出上述文字，请以 Architecture lane 的实现审阅为准。

## 5. 复现

所有命令在 `/workspace/kos-ws-002-review/tmp-wdocs1q/r`（本 lane 自有 clone，`git -C` 指向，checkout 到 `R`）运行，前缀 `python3 -B`，`PYTHONDONTWRITEBYTECODE=1`，`TMPDIR=/dev/shm` 只放临时文件；`RR` 为 phase doc 7.3 的三个 records-root。`<as-of>` 为运行时刻（2026-10-16T21:10–21:16 +08:00），均晚于 `R` 的提交时刻 20:59:37 +08:00。

### 5.1 7.3 第 3 项

| 检查 | 期望 | 结果 |
|---|---|---|
| scratch-root `kos_validate`（`templates/` 加 001、002 全部记录，002 共 6 份） | exit 0，`pass`，`[KOS2006]` | exit 0，`structural_result: pass`，诊断 `[KOS2006]` |
| `--lifecycle … --accept-proposed` | exit 0，KOS3418 ×3，phase doc 与 plan `bound`，AUTH 链 exit 0 | 相同；不加 `--accept-proposed` 时 exit 2（KOS3402 ×3） |
| `--consistency … --accept-proposed` | exit 0，KOS3418 ×3 | 相同 |
| `--closeout … --accept-proposed`，在线（加 `--repository shchnk1103/kos-agent-kit`，见 Q-06） | exit 0，KOS3418 ×3；前缀下恰好 #51（match）与 #52（open） | 相同；`complete: true`，page 1 status 200；carriers `[(51, closed), (52, open)]`；`carrier_history` `[(51, match)]`；open `[52]` |
| `--assignment-diff … --base B --head R` | exit 1；KOS3418 ×3；KOS3302 恰好 1 条，`path` 与 `message` 为钉定值；plan-only 为 `M` 与字段级规则 | 相同：`['KOS3418','KOS3418','KOS3418','KOS3302']`，`path` = `docs/assignments/KOS-WORKSPACE-002.md:## Resource Ledger（proposed L-01 format, not adopted）`，`message` = `section changed, added or removed outside the allowed sections`；plan-only `status: M`，`rule: PL section 5 AUTH lifecycle transition (field-level)` |
| `rg -c '^## Resource Ledger'` / 节文本 | 1 / 293 B，`2c0b6ca8…` | 1 / 293 B，`2c0b6ca8175c16f1e76d42f0d4020972a5bc3d86e2a9719b18a65968633c02a2` |
| 标题唯一性与集合 | `uniq -d` 空；`comm -23` 空；`comm -13` 恰好 RL 一行 | 相同 |
| allowlist | JSON 语义等于 7.3 所列 | 相等；sha256 `57f9fe29523e7c2d8fe50fe67dba5a1da87749de3ebc26e16dfafb63f9029a70`，与 PR 描述一致 |
| `git diff --name-status B...R` ⊆ 7.1 | 子集 | 35 项全部落在 7.1（`tests/test_kos_ledger_check.py` 等允许路径未改）；`git diff --summary` 全部 `create mode 100644` |
| 围栏计数（12 个路径，7.1 规定的 `rg -c --include-zero` 命令，统计 kos-record 围栏起始行） | rc 0；WA `.md.txt` 为 2，其余 0 | 相同；`find docs -name '*KW002-WA-rev*.md'` 无输出 |
| Gates `rg -c '2026-12-24T23:59:59\+08:00'` | 1 | 1 |
| `git diff --check B...R` | 无输出 | 无输出 |
| `bash tests/run.sh`（`/workspace` 下） | 386 + 26 = 412 OK | 完整 clone：H-01 PASS，`Ran 412 tests`，`OK`；depth-1 clone：`OK (skipped=1)` |
| CI run `38904832298` | 两个 job success | `tests (3.10)`、`tests (3.12)` 均 success（2026-10-16 21:03 +08:00 完成），日志 `Ran 412 tests`、`OK (skipped=1)`；GitGuardian success |

### 5.2 记录变更

- Decision 与 AUTH-WDOC 等于 WA Rev 7 对应节，只填了 `<确认原话>`、`<确认时刻>`（2026-10-16T20:31:00+08:00）、`<确认后写入时刻>`（2026-10-16T20:44:53+08:00）三类占位；其余占位（`<N>`、`<branch>` 等）按草案原样保留。Decision 中的确认原话（1485 字符）与 CF 确认文件第 7 行逐字相同。
- plan-only AUTH 只改 `status`、`updated_at`、`consumption_state`、镜像行并追加一条说明，符合 `ops/planning-lifecycle.md:83-86`；`--assignment-diff` 按字段级规则判定通过。
- Assignment `carrier_history[0]`（#51）各值与 7.5 表一致，并与本次在线派生值一致。

### 5.3 离线复算

- 21:15 +08:00 GET 4 个响应体（列举页 `de19793a…`、`pulls/51` `7a949070…`、`issues/51/events` `3a817f27…`、activity `2e9de21c…`），以原文形式写成 `--observations`，与同一时刻的在线 `--closeout` 对比：诊断都为 KOS3418 ×3、exit 0；除 `raw_sha256_basis` 文字（Q-07）外输出完全相同，`carrier_history[].raw_sha256` 也相同。

### 5.4 负对照（scratch 副本 `r-nc`，每项改后 `git checkout --` 复原，结束时 `git status` 干净）

| # | 改动 | 期望 | 结果 |
|---|---|---|---|
| NC-1 | #51 `head_sha` 改为全 0 | `--closeout` `ledger_drift`，exit 1 | KOS3114 `carrier_history entry differs from the query: ['head_sha']`，exit 1 |
| NC-2 | 删去 `carrier_prefix` | `extension_schema_invalid`，exit 2 | `--consistency` 与 `--closeout` 都报 KOS3403 `$: missing carrier_prefix`，exit 2 |
| NC-3 | 加 #52 终止项，lifecycle `ready` | `ledger_drift`（lifecycle） | KOS3114 `closeout terminal item: the Assignment lifecycle must be closed`，exit 1 |
| NC-4 | 终止项 `closeout_carrier: false` | 键形错误 | KOS3403 `$.carrier_history[1]: does not match exactly one oneOf branch`，exit 2 |
| NC-5 | #51 `deletion_before` 改为 `"unverifiable"` | `ledger_drift` | KOS3114 `… ['deletion_before']`，exit 1 |
| NC-6 | #51 两项，第一项错 | 应报 `ledger_drift` | exit 0，无诊断（WDOCS1-Q-01）；错误项放最后时 exit 1 |
| NC-7 | golden 改 1 处 | 测试失败 | `ByteIdentityTests.test_golden_fixture_matches_the_baseline_when_available` FAIL |
| NC-8 | parity 第 1 例 `valid` 翻转 | 测试失败 | `test_wdoc_carrier_keys_parity (case='t1t5_without_keys')` FAIL |
| NC-9 | `wdoc_steps.S1` 删去 V-WDOC-19 | 测试失败 | `WdocCoverageTests.test_wdoc_vrows_are_listed_and_referenced` FAIL |

## 6. 已审文档的逐字节比对

| 路径（`R`） | 字节 | sha256 | 比对 |
|---|---|---|---|
| `docs/design/kos-workspace-002-phase-W-DOC.md` | 56064 | `ab15659f5bd5abb5a6c8383e12372550cc26bc8530a25277372e0c247e60d5bc` | 与 box 原件 `2026-10-16-2006-KW002-WD-rev7.md` 相同 |
| `docs/product-decisions/human-seen/2026-10-16-2007-KW002-WA-rev7.md.txt` | 23283 | `c1e741b8af1ebf1b1f469d91f111754ef05d5e6a8cb91a8ab93170b9d0b708c8` | 与原件 `…-WA-rev7.md` 相同；按 7.1 改名加 `.txt`，字节不变 |
| `docs/product-decisions/human-seen/2026-10-16-1907-KW002-WDOC-Rev4-disposition.md` | 21683 | `796ab395795f9a14cdfb707c0227eed25ae319b6b2b4c562d30699d4bbfe97ac` | 相同 |
| `docs/product-decisions/human-seen/2026-10-16-2029-KW002-WDOC-CF-confirmation.md` | 5996 | `6572239dea49658c0b9e50e59426935aa78c3eb9bca7738e373aeadf208cc3ec` | 相同 |
| `docs/reviews/KOS-WORKSPACE-002-WDOC-quality.md` | 26393 | `1d2dc02d907cd407d8952a3befdfc730f9defe7e95721ead52e60ef75a9a2654` | 与本 lane Rev 4 报告相同 |
| `docs/reviews/KOS-WORKSPACE-002-WDOC-architecture.md` | 30648 | `fadacad20fa24982db62295bca20e491ec716578218b0ddbb44769222628fde8` | `cmp` 相同（未阅读内容） |
| `docs/reviews/KOS-WORKSPACE-002-WDOC-Rev5-quality.md` | 24049 | `6ea87d0daf586324fcc394d95e0e13fa17f756034bad2cb4c21d122d58b7b552` | 相同 |
| `docs/reviews/KOS-WORKSPACE-002-WDOC-Rev5-architecture.md` | 24251 | `a52009249d69efb24c13c9c674bfd0ba2872abf6a4b9bd07ef23b829fcf9caac` | `cmp` 相同（未阅读） |
| `docs/reviews/KOS-WORKSPACE-002-WDOC-Rev6-quality.md` | 22161 | `7715259827e104ad61bf5e1f5d0deac5f6c05f038dce4da2298369835158e0e9` | 相同 |
| `docs/reviews/KOS-WORKSPACE-002-WDOC-Rev6-architecture.md` | 27240 | `5d129f2f96dcd4d30675ca428e40360d6c7c8ad886eaf7c968732700f8ceb7f8` | `cmp` 相同（未阅读） |
| `docs/reviews/KOS-WORKSPACE-002-WDOC-Rev7-quality.md` | 24109 | `fe57853bb0e54c7d6d975214b5bec13346921c23eb31b76577e2ef6d764fa1ca` | 相同 |
| `docs/reviews/KOS-WORKSPACE-002-WDOC-Rev7-architecture.md` | 21385 | `e038474e3ba77a2908499c7837ab6bb3260503e6984ed1ab97b1deb1ae51985d` | `cmp` 相同（未阅读） |
| `docs/reviews/KOS-WORKSPACE-002-W0-PR51-H-check-quality.md` | 16712 | `166e3df483da649cb93f160697d2ba7a9fc772c3ba358a90d514f82c399c37fa` | 相同 |

- 除 WA 按 7.1 加 `.txt` 后缀外没有改名或字节差异。W0 确认文件 `2026-10-16-1615-KW002-CF-confirmation.md`（8278 B，`5b88c712…`）在 `B` 上已有，本 PR 未改。
- box-only 文件未落库，符合 7.1：原话文件 `2026-10-16-1615-KW002-CF-sentence.txt`（`c91f21b1…`）；Rev 7 findings 接受文件 `2026-10-16-2029-KW002-WDOC-Rev7-findings-accept.md`（`91d1acbb…f35c`，与 PR 描述一致）。

## 7. 对后续阶段的影响

- 新行为只在 `carrier_rules: "w-doc-1"` 下生效；001 的台账没有这些键，V-WDOC-1/10 证明输出与 `014fea1d` 的旧脚本逐字节相同。
- 后续阶段写第二项 `carrier_history`、定稿保留行或做 T2/T3 时，分别受 Q-01、Q-02、Q-03 影响；三项都是 fail-closed 或可由审阅补足，但应在对应阶段开始前由 revision 处理。
- `--closeout` 每次运行都重新查询平台并与定稿值比较；平台数据日后若变化或不可得，会报 `ledger_drift` 或 `hosting_observation_unavailable`，这已在 phase doc 风险表与 Revalidation Trigger 中覆盖。

## 8. 临时目录与文件（全部保留，未删除）

- `/workspace/kos-ws-002-review/tmp-wdocs1q/out/`：PR 元数据与描述、diff、CI 日志、复算与负对照输出（`R-*.json`、`NC-*`、`nc.txt`、`s73-R.txt`、`runsh-*.txt`）。
- `/workspace/kos-ws-002-review/tmp-wdocs1q/bin/`：`s73.py`（7.3 第 3 项）、`nc.py`（负对照）。
- `/workspace/kos-ws-002-review/tmp-wdocs1q/r/`：本 lane 的一次性 clone，含只在本地的分支 `scratch-r`（指向 `R`），从未 push。
- `/workspace/kos-ws-002-review/tmp-wdocs1q/r-depth1/`：depth-1 clone（复现 CI 条件）。
- `/workspace/kos-ws-002-review/tmp-wdocs1q/scratch-root-R/`：scratch-root 校验目录。
- `/workspace/kos-ws-002-review/tmp-wdocs1q/r-nc/`：负对照副本（已复原，`git status` 干净）。
- `/workspace/kos-ws-002-review/tmp-wdocs1q/obs-offline/`：离线复算的 4 个响应体与 `observations.json`。
- `/workspace/kos-ws-002-review/tmp-wdocs1q/r-land/`：本报告的落库演练副本（在 `R` 的副本上放到 `docs/reviews/KOS-WORKSPACE-002-WDOC-S1-quality.md` 后复跑校验，只在本地，不提交）。
- 本 lane 自有仓库 `/workspace/kos-ws-001-review/repo` 只做了 `git fetch`（更新 FETCH_HEAD）。`/workspace/kw001/kos-agent-kit` 与 `/workspace/kw001/kw002-work` 未触碰。

已授权：只读 GET（`gh api`、`gh run view --log`）、`git fetch` / `ls-remote`、本地一次性 clone 与 scratch 副本、本报告的撰写；均已完成，未做任何 GitHub 写入。
待授权：Human 接受 WDOCS1-Q-01、Q-02、Q-03（及 Info 项 Q-04–Q-07）记入 History；本报告按原字节落为 `docs/reviews/KOS-WORKSPACE-002-WDOC-S1-quality.md`；7.3 第 2 项最终 `H` 只读核对与 WD-3 合并。
Blocker：无。
