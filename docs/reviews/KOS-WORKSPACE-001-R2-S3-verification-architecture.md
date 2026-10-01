# KOS-WORKSPACE-001 R2 S3 合并后核验（Architecture，只读）

- **核验对象：** PR [#21](https://github.com/shchnk1103/kos-agent-kit/pull/21)（分支 `kos-workspace-001/r2-s3-ledger-check`，RES-12），squash `a10cad9a3dfc94bbd5363a55a27178c6ffb575a9`
- **`main` HEAD（11:51:37 与 11:57:23 两次 GET）：** `a10cad9a3dfc94bbd5363a55a27178c6ffb575a9`，唯一 parent `f503b67e6bda5fbf733cd01888b38a4c47aa43ce`（S2 squash）
- **基准：** `f503b67`；phase doc `docs/design/kos-workspace-001-phase-R2.md` sha256 `7e46d4411e407a3ef381417129dc21daf7f91cd11fc837152df44c78cc395b55`（在 `a10cad9` 上复算，未变）；设计 Rev 3 `docs/design/kos-workspace-001-resource-ledger-lease-planning.md` sha256 `921deb99e2020d14c838ab5fe86381d3f7c6acdbc6695c1d0a36004fed37f0b5`（与 f503b67 cmp 一致）
- **核验时间：** 2026-10-01 11:51–12:00 Asia/Shanghai。下文时间均为 +08:00，API 的 `Z` 时间已换算
- **审阅者与独立性：** Grok Bot（Architecture lane，受 DoubleShy0N 委托的执行子代理）。本 Assignment 的 Executor 也是 Grok Bot，两者在同一台共享 box 上运行。我不自行认定独立性，由 Human 判定。本报告不采信 Executor 的自述（`/workspace/kw001/s3-work/` 只作对照读）
- **方法与边界：** 只用 `gh api` GET；没有 clone，没有 GitHub 写操作，没有 commit/push，没有修改 `/workspace/kw001/**`。我的副本：`/workspace/kos-ws-001-review/r2s3/t-a10cad9/` 与 `t-f503b67/`（tarball GET）。`t-a10cad9` 的 190 个 blob 都与 `git/trees/a10cad9?recursive=1` 逐个 `git hash-object` 比对，全部一致。我自己写的对抗测试：`r2s3/adv/test_adv_r2s3.py`
- **关键文件 sha256（`a10cad9`）：** `scripts/kos_ledger_check.py` `10b3bc7e14f14bf5ad58133bec308a3efff7329d05f6fef3ceb3f782e7c026b7`（863 行）；`scripts/kos_workspace.py` `bd875e9225d81593a3714705fc37f78d637dfcd8736143226f2f8a47bf545a63`（1977 行）；`tests/test_kos_ledger_check.py` `f8ca7c00…7836dca`；Assignment `d0171e385ae1233b5a50cc4257490b4c026407bef231a76384acda5ddba404a8`（1350 行）。前三个与 Executor 证据 S3 节第 1 部分所列相同
- **行号约定：** `P:` = phase doc，`AS:` = `a10cad9` 上的 Assignment，`KW:` = `kos_workspace.py`，`LC:` = `kos_ledger_check.py`，`TL:` = `tests/test_kos_ledger_check.py`

## 1. 结论

**Pass with conditions。不阻塞 S4 开始。** 本次没有 Major finding。我的 S2 条件 C-1..C-4 都已满足；R2S2-01 已修复，我的 31 个对抗用例全部 fail-closed。下列 C-1..C-3 是 S4 合并前的常规条件。

- 我的 S2 条件：
  - R2S2-01 修复：谓词 3 只有在同一次评估中观察到 `private: true` 且 `owner.type == "User"` 时，才接受逐字 403；否则退出 2。receipt 保留完整响应体。
  - R2S2-02：取不早于删除时刻的最早一条 activity 记录。
  - R2S2-05：symlink 报 KOS2107 / KOS2106。
  - 以上三项我都用自己的对抗测试复核过。
- [H3] 决策一 (a)（release_evidence 规范化）的执行逐行核对无误：只改了 `release_evidence`，原对象逐字保留在 History 里，P:408 的 dogfood 现在按期望退出 1 / 0。决策二只是记录，没有动作。
- RES-11 删除经独立核对成立。§7.4 第 9 项：我独立提取到 122 个 ID，未处置 0。两份 S2 报告原字节落库。
- 新 finding 全部是 Minor / Note（R2S3-01..10），没有对设计 Rev 3 的 fail-closed、kos.\*、固定下限、A-01 或 Kit 边界的放宽。

## 2. 核验表

| # | 项 | 独立观察 | 结果 |
|---|---|---|---|
| 1 | 合并 | `pulls/21`：`merged: true`，`merged_at` 11:48:05，`merge_commit_sha` `a10cad9…`，`head.sha` `d4b2b7f8c879bdbdc8978bb5f9dc550ed5226d3c`，`base.sha` `f503b67…` | 成立 |
| 2 | 提交与无 force-push | `5b203593…`（11:35:20）→ `02b64e4b…`（11:41:55）→ `d4b2b7f8…`（11:46:48）。ref activity：creation `45102952840`（after `5b20359`）、push `45103342878`（`5b20359`→`02b64e4`）、push `45103632867`（`02b64e4`→`d4b2b7f`），每次 `before` 都等于前一个 head，没有 `force_push`。PR timeline 只有 committed ×3、merged、closed，**没有 `head_ref_force_pushed`** | 成立 |
| 3 | CI run | `36811225721`：PR，head `5b20359`，success（11:35:43–11:36:21）。`36811712079`：PR，head `02b64e4`，success（11:42:03–11:42:39）。`36812085150`：PR，head `d4b2b7f`，success（3.10 `110209137244` 11:47:34；3.12 `110209137520` 11:47:30）。`36812181184`：push，head `a10cad9`，success（11:48:13–11:49:27） | 成立 |
| 4 | 最终 head 合并前全绿 | `d4b2b7f` 的 check：GitGuardian `110209152141`（11:47:00）、tests 3.12（11:47:30）、tests 3.10（11:47:34），全部 success，都早于 11:48:05 | 成立 |
| 5 | 测试 | 我的副本 `bash tests/run.sh`（Python 3.13.5）退出 0，`Ran 142 tests OK`；3.10 / 3.12 的结论以 CI 为准 | 成立 |
| 6 | `--digest` | 我用 `2c19376` 的 Assignment（S2 时 GET 的副本）搭了一个临时 project-root，运行 `kos_ledger_check.py --digest --accept-proposed`，退出 0，8 行，`16382c62f2f9446d1f35967969f351eeb56d79311d76c731613e6af023f6c40e`。不带 `--accept-proposed` 时退出 2（`extension_version_unsupported`）。在没有 git 的副本上 `--at-commit` 退出 2（`record_unreadable`），即 fail-closed。当前台账 12 行的 digest 是 `dd49bd8b…f89f`（与 binding 无关，binding 固定在 2c19376 快照上） | 成立 |
| 7 | `kos_workspace.py` 只追加 | `a10cad9` 版本以 `f503b67` 版本的全部字节为前缀（`startswith`，91698 → 103152 字符），新增内容从 KW:1756 开始 | 成立 |
| 8 | S2 产物与冻结路径 | 6 个 schema、`test_kos_workspace_schemas.py`、`test_kos_vrow_coverage.py`、`kos_workspace_cases.json`、`.github/workflows/tests.yml`、`kos_validate.py` 对 `f503b67` 全部 `cmp` 一致。`tests.yml` 没有改，仍按 SHA 固定（S1 核验过）。`core/`、VERSION 等不在 diff 中 | 成立 |
| 9 | 仓库与 ref 现状 | 仓库 `private: true`，`owner.type: User`。heads 只剩 `main`（`a10cad9`）和 `kos-workspace-001/r2-s3-ledger-check`（`d4b2b7f`，RES-12 保留） | 成立 |

## 3. S2 条件的状态

| 条件 | 证据 | 状态 |
|---|---|---|
| C-1 R2S2-01 / 02 / 05 修复并补测试 | 新增函数都放在追加段：`evaluate_branch_delete_checked`（KW:1849–1880；N-1 第 3 项在 KW:1868–1878，完整 body 在 KW:1863–1866）、`verify_deletion_activity_since`（KW:1892–1916）、`load_records_checked`（KW:1919–1977）。CLI 只调用新函数（LC:138、767、779）；TL:752–757 用 ast 断言 `kos_ledger_check.py` 不调用被替代的 S2 函数。落库测试见 TL:487–527、574–593 | **满足**（对抗测试见 §4） |
| C-2 Human 对 R2S2-03 的决定 | [H3] 原文落库为 `docs/product-decisions/human-seen/2026-10-01-1106-S2-findings-disposition.md`，sha256 `fb773cb1e2d8ede55e875306e15cf8466e749b77a050784f79ad112af30b7918`（我复算），与 box 源文件相同。Human 11:07 的确认逐字见 AS:1168–1169（“决策一选 (a)……决策二采纳建议……”） | **满足**，执行情况见 §5 |
| C-3 S2 补记、RES-11、T3、按 T1 删除 | 见 §6 | **满足** |
| C-4 处置计数为 0；不建 worktree；不新装 | 122 个 ID，未处置 0（§6）。主 clone 的 `git worktree list` 只有 `/workspace/kw001/kos-agent-kit a10cad9 [main]`，`wt-*` 不存在。11:07 之后 `~/.local`、`~/.cache/uv`、`/usr/local/{bin,lib}` 下没有新文件；uv 仍只有 3.10.21 / 3.12.14 | **满足**（只限 box） |

## 4. 对抗测试（我自己写的 31 个用例，跑在我的副本上，全部通过）

谓词 3 用落库测试里的 `FakeObserver` 和 `world()`，函数是 `evaluate_branch_delete_checked`。下表“期望”栏同时就是实际结果。

| 用例 | 期望 / 实际 receipt 退出码 |
|---|---|
| 私有 + User + 逐字 403 | 0；`rules_body` 解析后等于原 body，含 `documentation_url`；`rules_status` 403 |
| 公开仓库 + 逐字 403 | 2 |
| Organization owner + 逐字 403 | 2 |
| 缺 `private` / `private: "true"`（字符串）/ 缺 `owner` / `owner.type: "user"`（小写） | 均为 2 |
| 仓库 GET 404 + 逐字 403 | 2 |
| message 是子串 / 加了后缀 / 改了大小写 | 均为 2 |
| 逐字 message 但状态码 404 / 状态码 200 且 body 是对象 | 均为 2 |
| 其他 403 / 403 无 body / 404 / 500 / 502 无 body / 状态码 0 | 均为 2 |
| 200 且空数组（公开 Organization 仓库，即 N-1 失效后走常规路径） | 0 |
| 200 且有规则 | 1（`branch_rules_present`） |
| `branches/<b>` 返回 500 + 逐字 403 | 2（N-5） |
| 分支缺 `protected` 字段 / ref 是默认分支 | 1（`default_or_protected_branch`） |
| N-2：两条删除记录，取不早于删除时刻的最早一条 | verified |
| N-2：只有早于删除时刻的记录 / ref 不符 / `deleted_at` 没有时区 | unverifiable |
| N-2：最早一条的 before 不等于 head | mismatch |
| N-2：时间戳恰好等于删除时刻 | verified |
| symlink：文件指向 root 内 / 指向 root 外 / 目录是 symlink | 分别报 KOS2107 / KOS2106 / KOS2107，都是 `record_unreadable`，退出 2 |

**端点：** `LiveObserver` 只请求 `repos/<o>/<r>/rules/branches/<b>`（LC:731–732），不查 `rulesets`，命令是不带 `-X` / `-f` 的 `gh api --include`，即只读 GET（LC:717–719）。

**真实观察：** 我自己 GET 了仓库、RES-12 分支、`rules/branches`（403，逐字串）、`pulls/21` 和 ref，作为 `--observations` 注入 `--branch-delete-check RES-12 --accept-proposed`。结果：谓词 3 为 `pass`（`n1_item3: passed`，`repository_private: true`，`owner_type: User`）；谓词 4 / 5 为 `row_unresolved_field`，因为 RES-12 的 `pr_ref` 要到 S4 才补齐，这是预期结果；整体退出 1，`non_authoritative: true`。仓库 body 有 6112 字节，receipt 照样能生成。

**落库测试的覆盖：** TL:500–515 覆盖 public / Organization / 缺 private / 缺 owner / 缺 owner.type；TL:518–525 覆盖其他 403 / 404 / 502 / ls-remote 失败；S2 的 T:441–453 覆盖子串加后缀、200 空、200 非空、500。**我这边多出、落库测试没有覆盖的：** `private` 为字符串、`owner.type` 大小写、仓库 GET 非 200 加逐字 403、通过 checked 路径的子串 / 大小写变体。这些在我的测试里全部通过，记为 R2S3-04。

## 5. Human 决定的执行核对（[H3]）

- **决策一 (a)：** 我对比了 `f503b67` 与 `a10cad9` 的 envelope。
  - 顶层只改了 `current_phase`、`updated_at`、`extensions`；extension 只改了 `kos.resource-ledger.rows`。
  - RES-1 不变。RES-2..RES-10 **只改了 `release_evidence`**，其中只动 `method`、`summary`，以及 RES-5 / 8 / 9 / 10 新增的 `executor_statement{command, stated_by}`。`released_by`、`observed_at`、`evidence_ref` 和行的其他字段全部不变。
  - 新 `method`：RES-2..5 为 `platform_event`，RES-6..7 为 `hosting_api`，RES-8..10 为 `receipt`。RES-2 / 3 / 4 / 6 / 7 的 `summary` 等于原 `method` 原文；RES-5 / 8 / 9 / 10 的 summary 去掉了命令短语（命令移到 `executor_statement.command`），改动内容在 AS:1210–1218 逐条写明。
  - **原值保留：** 9 行的原 `release_evidence` 对象，以默认 `json.dumps` 形式逐字出现在 AS:1219 起的 History 代码块中，我逐行做了字符串匹配，全部命中。
  - RES-11 写回时直接用了新形式（`method: receipt`），符合 [H3] 中“RES-2..11”的写法。
  - 这些都在 W 范围内（P:§3.1，envelope `extensions["kos.resource-ledger"]`）。
  - P:426 的 `resource_ledger_changed` 只在 kind / host / locator / retention 变化，或纳入快照与有界类别之外的行时触发，所以本次规范化不触发；分支删除 AUTH 的 binding 固定在 2c19376 快照上，不受影响（§2 第 6 项）。
- **dogfood（P:408）：** 在我的副本上，用 `--as-of 2026-10-01T11:55:00+08:00` 运行 `--closeout --accept-proposed` 加三个 records-root，**退出 1**，`row_not_terminal`（live 的 RES-1、RES-12），`non_authoritative: true`；`--consistency` **退出 0**（12 行）。与 P:408 的期望一致。
- **决策二：** SUPP-1 保留，以后不再用补充条款扩大范围，也不正式化。本 PR 没有新的补充条款，PD 文件不在 diff 中；R2S2-04 在 §6 追加 6 中处置为 `fix（无需动作）`。执行一致。

## 6. 记录项

- **S2 补记（AS:1174–1179）：** 最终 head `ce5b126` 的 check（GitGuardian `110194941362`、run `36807483310` 及其 3.10 / 3.12 job ID）、squash `f503b67`、push run `36807573512`（job `110195233799` / `110195233998`）。都与我在 S2 核验时的 GET 结果一致。
- **RES-11 `pr_ref`：** `{20, ce5b126c…, f503b67e…, PD…#M-S1..S9}`，与 `pulls/20` 一致；来源是三个非循环平台来源（AS:1180–1186）。
- **T3：** reconcile 观察时刻 11:28:09–11:28:23（AS:1187–1200，7 个字段，覆盖 RES-1..11）；`s3-work/t3/` 原始文件的 mtime 是 11:28:09–11:28:23；报告随 S3 于 11:48:05 进入 `main`，早于期限 2026-10-02 10:48:32。内容属 Executor-recorded。
- **RES-11 删除（独立核对）：**
  - activity `45103069874`，`branch_deletion`，ref `refs/heads/kos-workspace-001/r2-s2-schemas-lib`，`before` `ce5b126…`，时刻 11:37:20，actor `shchnk1103`。这是该 ref 唯一一条删除记录，满足 N-2。
  - `branches/<b>` 现为 404；PR #20 的 `head_ref_deleted` 在 11:37:21；删除前最后一次 push `45100022461` 的 after 是 `ce5b126`。
  - **T1：** `5b20359` 全绿（11:36:21）→ 删除（11:37:20）→ 写回 push（11:41:56）→ 全绿（11:42:39）→ `updated_at` 更正 push（11:46:49）→ 全绿（11:47:34）→ squash（11:48:05），次序成立；多出的那个更正提交也重新全绿。
  - **T2：** 删除到写回进入 `main` 约 10 分 45 秒。
  - **receipt：** AS:1269 起，包含 N-1 的 403 完整响应体（按原字段顺序逐字，AS:1286）、private / User、N-5 分支 200 与 `protected: false`、N-2 activity，以及 `executor_statement` 中的 `git push origin --delete`。删除命令的形式仍只能凭 Executor 侧证据和平台的全零 `after` 来证明。
- **处置 §6 追加 6（disposition 第 573 行起，+42 / −0）：** 14 项（R2S2-01..07、S2-Q-01..07）都有严重度和处置，全部是 `fix`。**独立计数：** 我从 `docs/reviews/` 的 16 份来源（phase doc round 1–4 × 2、S0b、S1、S2、R1 closeout 各 × 2）按 13 类正则提取，得到 122 个不同 ID，全部出现在“§6 追加 3”及之后，未处置 0。与 Executor 的 122 / 0 相符。
- **S2 核验报告：** Architecture 版落库 sha256 为 `918d57a6b958b5c6a460a1842552c82075fa03102b2d8d4d4640fe6f3cb583c9`，与我的本地文件相同；Quality 版为 `52cd34e1…86f6`，与 `/workspace/kos-ws-001-review/R2-S2-verification-quality.md` 相同。review index 只追加（+23 / −0）。

## 7. 文件范围（`f503b67` → `a10cad9`，14 个文件）

| 文件 | 变更 | 归类 |
|---|---|---|
| `scripts/kos_ledger_check.py` | A +863 | M-S3（P:139 S3 行） |
| `scripts/kos_workspace.py` | M +222 / −0（只追加） | M-S3（“只追加常量与函数，不改既有签名”） |
| `tests/test_kos_ledger_check.py` | A +787 | M-S3 |
| `tests/fixtures/kos_ledger_world.json`、`kos_ledger_observations.json`、`kos_ledger_events.json` | A | M-S3（`kos_ledger_*.json`） |
| `tests/fixtures/kos_workspace_vrows.json` | M +2 / −1（追加 `S3` 列表，S2 行末加逗号） | M-S3（S3 行列出了该文件） |
| `docs/assignments/KOS-WORKSPACE-001.md` | M +217 / −19 | W 加 SUPP-1 第 5 项加 [H3] 决策一 (a)。−19 行分别是：current_phase、updated_at、9 行原 `method`、RES-11 pr_ref、Current Status 4 行、Resource Ledger 说明 1 句（补充声明省略列，R2S3-09）、RES-11 派生表行、Stage deps R2 行 |
| `docs/evidence/KOS-WORKSPACE-001-R2-implementation.md` | M +111 / −0 | W（只追加；PR 内的中间提交改过本步小节，合并后的净效果仍是只追加） |
| `docs/product-decisions/human-seen/2026-10-01-1106-S2-findings-disposition.md` | A | SUPP-1 第 6 项（[H3] 原字节） |
| `docs/reviews/KOS-WORKSPACE-001-R1-disposition.md`、`-R1-review-index.md` | M，只加行 | SUPP-1 第 6 项 |
| `docs/reviews/KOS-WORKSPACE-001-R2-S2-verification-{architecture,quality}.md` | A | SUPP-1 第 6 项 / [H3]（原字节） |

没有越界路径。V 行：S3 行要求 V-L01-25（CLI）；vrows 的 S3 列表没有重复列出它（该 ID 已在 S2 列表中），TL:152、488、500、518、574、594、729 的 docstring 引用了它。可以接受。

## 8. Executor 披露的裁定

| 披露 | 裁定 |
|---|---|
| `updated_at` 写成了未来时刻，由 `d4b2b7f` 更正 | `02b64e4` 把 `updated_at` 写成 11:42:00，比它的提交时刻 11:41:55 晚 5 秒；当时 dogfood 与 scratch 用的 `--as-of` 也写成了未来时刻 11:43:00。`d4b2b7f` 改为 11:46:00（提交时刻 11:46:48），并重跑了 dogfood 与 scratch。**没有任何 Gate 依赖那个错误的值：** RES-11 删除（11:37）早于 `02b64e4`，merge 基于 `d4b2b7f` 及其重新全绿，CI 本身不读 `updated_at`。已推送的提交没有改写。记为 Note（R2S3-07） |
| KOS3111–3118 延后到 S7 登记 | S3 行与 §3.3 都不要求这些码；§3.3 写的是“至少包括”，S3–S6 允许追加。登记表属于 S7（V-REG-1）。允许，不是放宽。追加时有碰撞检查（KW:1774–1779） |
| KOS3527 在码表中退出码为 0，但从不发出 | 码表的 S2 部分按只追加规则不能改；TL:746–753 断言除 KOS3527 外，没有任何 unverifiable / unavailable token 退出 0，且 `kos_ledger_check.py` 源码里不出现该 token。实际行为满足 [H3] 第 4 项。表项本身是误导性的残留，S7 必须处理（改为 2 或删除）；在那之前，S4–S6 的工具也须作同样断言（R2S3-02） |
| 谓词 3 的响应体以 JSON 字符串存进 `observed` | `compact_json`（KW:1795–1797）按 `sort_keys` 与紧凑分隔符重新序列化，**内容完整**（字段齐全，含 `documentation_url`），**但不是原字节**（原始顺序是 message、documentation_url、status，这里会重排键）。N-1 第 5 项写的是“完整响应体（含 `documentation_url`）”，语义上满足；手工 receipt 保留了原字节顺序（AS:1286）。不算放宽；建议 S7 合同写明这是“规范化 JSON”，或附上原始 body 的 sha256（R2S3-03） |
| `reconcile_report.observed_at` 用 UTC | LC:327 用 `datetime.now(timezone.utc).isoformat()`，产出带 `+00:00` 的 ISO-8601。设计（`kos-workspace-001-resource-ledger-lease-planning.md`:224）与 schema 只要求 date-time 带偏移，没有规定时区，所以不算偏离。只是与 History 中统一使用的 +08:00 混用，建议报告进 History 时换算并注明（R2S3-08） |

## 9. Findings

| ID | 严重度 | 位置 | 内容 | 建议 |
|---|---|---|---|---|
| R2S3-01 | Minor | KW:1788–1792；TL:754–757 | 有已知缺陷的 S2 函数（`evaluate_branch_delete`、`verify_deletion_activity`、`load_records`）仍然作为公开 API 存在，S2 测试也钉住了它们的旧行为。“工具不得调用”的约束只靠 TL:754–757 对 `kos_ledger_check.py` 一个文件做 ast 扫描，而且只能识别 `kw.<name>` 形式，`from kos_workspace import …` 能绕过 | S4（`kos_plan_check.py`）、S5（`kos_cleanup.py`）、S6（`kos_lease.py`）各自在本步测试中加同等断言，覆盖 `import` 与 `from … import` 两种形式；S7 合同把这三个函数标为 deprecated，不让它们进入 adopter 合同 |
| R2S3-02 | Note | KW:112、1782–1785 | KOS3527 `remote_head_unverifiable` 的退出码仍是 0。只要有人发出它，就违反 [H3] 第 4 项 | S7 改为 2 或删除；同时 S4–S6 在测试中断言不发出它（同 R2S3-01） |
| R2S3-03 | Note | KW:1795–1797、1863–1866 | 谓词 3 的响应体是规范化 JSON，不是原字节（见 §8） | S7 合同写明这种表示方式，或在 `observed` 中追加原始 body 文本的 sha256 |
| R2S3-04 | Note | TL:500–525 | 落库测试没有覆盖：`private` 为字符串、`owner.type` 大小写、仓库 GET 非 200 加逐字 403、经 checked 路径的子串 / 大小写变体。我的对抗测试中这些都 fail-closed | 下一次 `test_kos_ledger_check.py` 进入白名单时补上，或在 phase doc 修订时纳入 V-L01-25；R-b 复跑 `r2s3/adv/test_adv_r2s3.py` |
| R2S3-05 | Note | LC:726–735 | `LiveObserver` 把分支名直接拼进 API 路径，没有 URL 编码。`#`、`%` 都是合法 ref 字符（我用 `git check-ref-format` 验证了 `a#b`、`a%2Fb`），`a#b` 会让 `branches/a#b` 实际请求 `branches/a`，即观察到另一个分支。本 Assignment 的有界类别前缀不含这类字符，所以只是潜在问题 | 用 `urllib.parse.quote(branch, safe="/")` 编码；或在谓词 1 / 2 对含 `#`、`%` 的 ref 直接返回 `UNKNOWN`；补测试 |
| R2S3-06 | Note | LC:597–600、619–622；KW:102 | `--registration` 中 `git show` 失败时 `ledger_rows_at` 返回 `{}`，被当成“该提交没有行”，可能少报 `registration_rewritten`；`tool_unavailable`（KOS3517）退出 1 而不是 2 | 只有当路径在该提交上确实不存在时才返回空（例如用 `git cat-file -e` 区分），其他失败报 `record_unreadable`（退出 2）；KOS3517 的退出码在 S7 复核 |
| R2S3-07 | Note | `02b64e4` 的 AS:12；evidence S3 §8 | `updated_at` 曾晚于提交时刻（已更正，已披露，没有 Gate 依赖它）。另外，RES-12 的 `created_at` 是 11:15:53（`executor_clock`，本地分支建立时刻），平台创建时刻是 11:35:21，相差约 19 分钟；T0 只允许在同一 PR 内更正，现在已不能改 | 在 §7.4 第 7 项加一条：`updated_at` 不得晚于该提交时刻；之后的分支行在第一个 PR 内把 `created_at` 更正为 `platform_event` |
| R2S3-08 | Note | LC:327 | reconcile 的 `observed_at` 用 UTC，与 History 的 +08:00 混用（见 §8） | 报告进 History 时换算并注明 |
| R2S3-09 | Note | AS 的 `## Resource Ledger` 说明句 | 为了让 `--consistency` 成立，改了说明句（补充声明 `created_at_source`、`pr_ref` 为省略列），已披露。我把它视为“派生表”说明的一部分，归在 W 内 | 无需动作；以后对说明句的改动同样逐条披露 |
| R2S3-10 | Note | — | S4 须补记：S3 最终 head `d4b2b7f` 的 check（GitGuardian `110209152141`、run `36812085150` 及 job `110209137244` / `110209137520`）、squash `a10cad9`、push run `36812181184`（job `110209431214` / `110209431426`）；RES-12 `pr_ref`（head `d4b2b7f8…`，merge `a10cad9a…`，用非循环来源）；T3 在 2026-10-02 11:48:05 之前完成；RES-12 按 T1 用 `git push origin --delete` 删除，24h 内写回 | S4 照做（C-1） |

## 10. 条件（S4 合并前）

- **C-1：** 完成 R2S3-10 的补记、T3 与 RES-12 删除。从 S4 起可以按 D-14 附上 `--branch-delete-check --accept-proposed` 的输出作辅助证据（R2S2-01 已修复）；删除的权威依据仍是 §7.4 人工核对。
- **C-2：** `test_kos_plan_check.py` 加入 R2S3-01 / 02 的断言（不调用被替代的 S2 函数，不发出 KOS3527）。
- **C-3：** R2S3-01..10 与 Quality 的 S3 findings 按 M-03 处置，§7.4 第 9 项计数为 0；继续不建 worktree，不新装工具或运行时。

## 11. 非声明

- 我没有在本机的 3.10 / 3.12 上运行测试，3.10 / 3.12 以 CI job 为准。
- 我没有逐行审阅 `kos_ledger_check.py` 全部 863 行。抽查范围是：Context / fail-closed 路径、closeout / ready、reconcile、digest、timeliness、registration、branch-delete-check 与 LiveObserver。parity 与 fixture 的正确性以测试通过为准。
- 删除命令的形式、Executor 会话中观察的时刻，以及 T3 的观察内容，都属 Executor-recorded；我只核对了平台现状、activity 记录与时序。
- worktree 与新装软件只核对了 box，其他机器不作声明。
- 本报告不接受、不修改、不取代任何 Decision，不签发或消费任何 AUTH，不授权任何 merge 或删除，不认定独立性。

## 12. 已授权 / 待授权 / Blocker

- **已授权（经核对）：** S3 的内容与 merge（`AUTH-KOS-WORKSPACE-001-R2` scope 加 SUPP-1；`#M-S1..S9`）；[H3] 决策一 (a) 的规范化、决策二、必做修复；RES-11 删除（分支删除 AUTH 的有界类别，加 [H3]）；RES-12 保留为 `live`；S4 在 M-S1..S9 下开始。
- **待授权 / 待 Human：** required-independent 的认定；R2S3-02 / 03 / 06 在 S7 的处理方式（属于 S7 的设计选择，不需要现在决定）。
- **Blocker：** 无。
