# Evidence: KOS-WORKSPACE-001 R2 implementation

本文件按 [phase doc](../design/kos-workspace-001-phase-R2.md) §6.2 的证据落点，逐子步骤追加小节（通用白名单 W：只允许追加本步小节）。
各小节为 `Executor-recorded`；Quality lane 在 R-b 中独立复现，`Quality-reverified` 由该 lane 声明。时间均为 Asia/Shanghai（+08:00）。

## S0b 批准记录 PR（分支 `kos-workspace-001/r2-s0b-approval`）

- **基准：** `main` `2c19376eb903c7b4f918a679eb8054f8293e79fd`（S0a PR #17 的 squash commit）。
- **授权：** Human 2026-09-30 14:24 逐字确认（全文见 Assignment History），批准确认原文 sha256
  `d122f7138e75478ce3300c329a1e29f3aacdbcdaaec43f3415cc3c7780be3777`，phase doc Rev 4 sha256
  `7e46d4411e407a3ef381417129dc21daf7f91cd11fc837152df44c78cc395b55`；记录于 `PD-KOS-WORKSPACE-001-PHASE-R2`。
- **环境：** host `grok-bot-vm-405893368`；Python 3.13.5；工作树 `/workspace/kw001/wt-s0b`（RES-1 clone 的 git worktree）。
- **开始前核对（14:24 后）：** 两个 digest 与 box 上的源文件 `sha256sum` 一致（批准确认原文 `/workspace/kw001/human-seen/2026-09-30-R2-approval-proposal.md`，
  phase doc Rev 4 `/workspace/kw001/drafts/kos-workspace-001-phase-R2.md`）；不一致即停止——未出现。

### 1. 提交前验证（第一个推送提交；`KOS_AS_OF=2026-09-30T14:36:41+08:00`，记录时刻 `2026-09-30T14:36:00+08:00` 之后）

| # | 命令 | 结果 |
|---|---|---|
| §6.2-1 | `bash tests/run.sh` | exit 0；`PASS  H-01 structure, cross-binding, digest, state invariants and optional-absence fixtures`；`Ran 72 tests`，`OK`（S0b 不加测试；N > 72 的期望针对 R2 Exit） |
| §6.2-3 | scratch-root：复制 `templates/`；Assignment → `docs/assignments/`；全部 9 个 `KOS-WORKSPACE-001-*` Decision → `docs/decisions/`；全部 AUTH（`KOS-WORKSPACE-001-plan-only.md`、`-plan-only-2.md`、`-R2.md`、`-R2-branch-delete.md`）→ `docs/authorizations/`；`python3 scripts/kos_validate.py <scratch> --as-of 2026-09-30T14:36:41+08:00 --format json` | exit 0；`structural_result: pass`；diagnostics 恰为 `warning KOS2006 .kos/project.json` |
| — | 同上，`KOS_AS_OF=… bash scripts/validate-kos.sh <scratch>` | exit 1；仅模板固有项 `FAIL  H-01 JSON structure is invalid` 与 `WARNING KOS2006`（与 R1 收尾证据第 4 行相同；基准 `2c19376` 上以旧方法另有 `KOS2402`，因 scratch 未复制 PLAN-2） |
| §6.2-4a | 负向对照：R2 AUTH `issuer_role` 改为 `"Product Lead"` | `KOS2006` + `KOS2437`（Assignment） |
| §6.2-4b | `supersedes_ref` 改为 `AUTH-KOS-WORKSPACE-001-PLAN-2` | `KOS2006` + `KOS2436`（R2 AUTH） |
| §6.2-4c | `--as-of 2027-01-01T00:00:00+08:00`（晚于 `expires_at`） | `KOS2006` + `KOS2293` ×2（R2 AUTH 与分支删除 AUTH） |
| §6.2-4d | 第一个 binding `sha256` 改为占位符 `TODO` | `KOS2006` + `KOS2219` + `KOS2290`（R2 AUTH） |
| §6.2-4e | Assignment `authorization_action` 改回 `plan_only` | `KOS2006` + `KOS2437`（Assignment） |
| §6.2-5 | `git diff --quiet d68d1d6da54c25878b719431c0b487104769337a -- core/ schemas/kos-record-v1.schema.json schemas/project-profile-v2.schema.json scripts/kos_validate.py scripts/validate-kos.sh scripts/validate_release_evidence.py VERSION` | exit 0；另 `git diff --quiet 2c19376 -- core/ schemas/ scripts/ tests/ .github/ VERSION CHANGELOG.md README.md templates/` exit 0 |
| §6.2-6 | `git diff --check d68d1d6da54c25878b719431c0b487104769337a`；相对链接扫描（全部改动的 `.md`） | 无输出；`broken= 0` |

负向对照均在临时 scratch 副本上修改，仓库文件不变。

### 2. 原字节落库核对（`cmp` 与 `sha256sum`；复制源在 box 上）

| 落库路径 | 复制源 | bytes | sha256 | git blob |
|---|---|---|---|---|
| `docs/design/kos-workspace-001-phase-R2.md` | `/workspace/kw001/drafts/kos-workspace-001-phase-R2.md` | 107261 | `7e46d4411e407a3ef381417129dc21daf7f91cd11fc837152df44c78cc395b55` | `622aaf020763313bc68dc533be49d86a54561693` |
| `docs/product-decisions/human-seen/2026-09-30-R2-approval-proposal.md` | `/workspace/kw001/human-seen/2026-09-30-R2-approval-proposal.md` | 11635 | `d122f7138e75478ce3300c329a1e29f3aacdbcdaaec43f3415cc3c7780be3777` | `c4c625a1d52005fd0f7cdb6650e577f608113fd8` |
| `docs/reviews/KOS-WORKSPACE-001-R2-phase-doc-round1-architecture.md` | `/workspace/kos-ws-001-review/R2-phase-doc-review-architecture.md` | 26783 | `322c6a1884032ad7d9b88639af815207e3d324f06170168245bac66e0f0a31da` | — |
| `docs/reviews/KOS-WORKSPACE-001-R2-phase-doc-round1-quality.md` | `/workspace/kos-ws-001-review/R2-phase-doc-review-quality.md` | 29802 | `b561ea38c13bae18b8a12dd9b5deb76b6e63cba8e4245292878ce1e8942653b4` | — |
| `docs/reviews/KOS-WORKSPACE-001-R2-phase-doc-round2-architecture.md` | `/workspace/kos-ws-001-review/R2-phase-doc-rereview-architecture.md` | 27214 | `d020fe1042877c850bbff06aa90c9227243c403ac405736ebfbac143e48c853e` | — |
| `docs/reviews/KOS-WORKSPACE-001-R2-phase-doc-round2-quality.md` | `/workspace/kos-ws-001-review/R2-phase-doc-rereview-quality.md` | 24074 | `36bdb3ff182e3cffa8f6ace10b428c696f8e55f24cece054fba1f58459edf310` | — |
| `docs/reviews/KOS-WORKSPACE-001-R2-phase-doc-round3-architecture.md` | `/workspace/kos-ws-001-review/R2-phase-doc-round3-architecture.md` | 18480 | `7f3822007ca97dd00474103c96fa1702a324c6e0cff033f529289dea538c1006` | — |
| `docs/reviews/KOS-WORKSPACE-001-R2-phase-doc-round3-quality.md` | `/workspace/kos-ws-001-review/R2-phase-doc-round3-quality.md` | 20219 | `8487ed7b6e63e1977ad5f7a7edbb3b1221437a57d3cfa73fadbd9a0e8aeadf0e` | — |
| `docs/reviews/KOS-WORKSPACE-001-R2-phase-doc-round4-architecture.md` | `/workspace/kos-ws-001-review/R2-phase-doc-round4-architecture.md` | 16577 | `01ee052a55a20beddbf07947d28ac9bad85adf3449110583d8de13ca848c229a` | — |
| `docs/reviews/KOS-WORKSPACE-001-R2-phase-doc-round4-quality.md` | `/workspace/kos-ws-001-review/R2-phase-doc-round4-quality.md` | 20250 | `62d81d9cd81ba296da43982633e3cd49174bd602dc7093827dfcba3321d3e966` | — |

全部 `cmp` 无差异。追加型文件以基准 `2c19376` 的字节为前缀（`cmp -n <base_bytes>`）：review 索引（15863 B）、处置记录（40483 B）均一致；
Assignment 的 `## History` 节以基准 History 为前缀（append-only）。

### 3. §7.4 人工核对清单（权威依据；`checked_at 2026-09-30T14:38:11+08:00`）

| 项 | 结果 | 观察值 |
|---|---|---|
| 1 decision_source | PASS | 两份 AUTH 的 `decision_source` 均为 `PD-KOS-WORKSPACE-001-PHASE-R2`；该记录存在，`status: accepted` |
| 2 文件绑定 | PASS | R2 AUTH 三个 `sha256` 等于 `sha256sum`：phase doc `7e46d441…5b55`、plan `b5082ead…9b24`、设计 `921deb99…f0b5`（全值见 AUTH 文件） |
| 3 台账快照绑定 | PASS | §7.4 第 3 项命令在 `2c19376` 上输出 `16382c62f2f9446d1f35967969f351eeb56d79311d76c731613e6af023f6c40e`，等于分支删除 AUTH 的 binding（identity `kos.resource-ledger rows @ KOS-WORKSPACE-001 @ 2c19376…`）；命令自检：在 `d68d1d6` 上输出 `36113dca587c9f9db060d6e0b5477c7dbc65b1ee7ed20a41c2c173c09f839606`，与 phase doc 所列一致 |
| 4 exclusions | PASS | R2 AUTH 含 §8.1 全部 13 个；分支删除 AUTH 含 §4.2 全部 11 个 |
| 5 expires_at | PASS | 两份均为 `2026-12-31T23:59:59+08:00`，与 Human 逐字确认一致，晚于核对时刻 |
| 6 分支删除 AUTH 字段 | PASS | 文件存在；仅被 `extensions["kos.resource-ledger"].authorization_refs` 引用，不在顶层 `authorization_refs`；extension `version` `"1.0-proposed"`（Assignment 与 AUTH 上均是）；`status: active`；`action: delete_task_remote_branch`；`target: KOS-WORKSPACE-001`；`issuer_role` 逐字等于 `responsibilities.product_approver`；`consumption_state: unconsumed`；`artifact_bindings` 非空；`supersedes_ref: null`（R2 AUTH 同为 null，`issuer_role` 同样逐字相等） |
| 7 Assignment 改动限于 W | PASS（附说明） | envelope 改动键：`lifecycle`、`current_phase`、`authorization_action`、`authorization_refs`、`updated_at`、`extensions.kos.resource-ledger.{authorization_refs,rows}`、`extensions.kos.planning.{phase_docs,authorization_history}`（`kos.planning` 由 §3.2 S0b 行明列）；改动的节：`## Current Status`、`## Resource Ledger`、`## History`（仅追加）与 `## Stage dependencies` 的 R2 一行（E6 明文要求该派生视图与 `current_phase` 同步；W 未列该节，此处按 E6 执行并如实记录）。未改 Gates、Authorization frontier、Related records 与文末引注（派生叙述，以 envelope 与 History 为准） |
| 8 每次删除 | 见第 4 小节 | RES-8 按 §4.2 例外 |
| 9 未处置 finding | PASS，计数 0 | 来源 10 份：R2 phase doc R-a round 1–4 × 2 lane 与两份 R1 收尾核对记录；按正则 `R2A-nn`、`R2D-Q-nn`、`R2D2-Q-nn`、`R2D3-Q-nn`、`R2D4-Q-nn`、`CO-Q-nn`、`O-n` 提取 80 个不同 ID，逐个在处置记录“§6 追加 3”中出现；未处置清单为空 |

第 9 项在 merge 前（最终 head 上）重算，结果记入第 5 小节。

### 4. §7.4 第 8 项：RES-8 删除（§4.2 一次性例外）

在 PR #18 第一个推送提交 `2103c6e280a12964859d9cf9b16d6f2cf3d8018d` 的全部 check 为 success（GitGuardian check-run `109771635970`；`tests` run
`36679466096` / check-run `109771538358`）之后，于同一会话 14:42:12–14:42:25 执行；逐项观察值、替代判据原文、403 完整响应体与 activity API 响应原文见
Assignment History “RES-8 删除 receipt”条目。摘要：

| 谓词 / 步骤 | 观察 | 结果 |
|---|---|---|
| 1 行条件 | `main` `2c19376` 上 RES-8：`branch` / `live` / `pr_merge` / owner `KOS-WORKSPACE-001/executor`；白名单条件以例外“范围”核对 | 成立 |
| 2 仓库与 ref | `git remote get-url origin` = `https://github.com/shchnk1103/kos-agent-kit.git`；locator 与批准确认中的 ref 逐字相等 | 成立 |
| 3 默认 / 保护 / ruleset | 仓库 GET 200：`private: true`、`owner.type: User`、`default_branch: main`；分支 GET 200、`protected: false`；`rules/branches/<b>` → 403，`message` 整串相等（N-1） | 成立 |
| 4 PR（替代判据） | `pulls/17`：`merged: true`、`head.sha` `0521571…`、`merge_commit_sha` `2c19376…`；Human 14:10 确认 | 成立（head 为合并后补记值，已披露） |
| 5 删除前 ref | `git ls-remote` = `0521571ef045dd5a9d738a15a1c0edeb3875ea14`（14:42:16） | 成立 |
| 6 授权（替代判据） | Human 14:24 “授权按 §4.2 例外删除 RES-8” | 成立 |
| 删除 | `gh api -X DELETE repos/shchnk1103/kos-agent-kit/git/refs/heads/docs/kos-workspace-001-r1-writeback` → 204（14:42:16，无 force 类参数） | — |
| 删除后 | 分支 GET → 404（14:42:17）；`git ls-remote` 空 | — |
| activity 复核（N-2） | `branch_deletion` id `45004120840`，`timestamp` 06:42:16Z（14:42:16 +08:00），`before` = `0521571…` = `head_sha` | 一致 |

RES-8 写回 `released`（写回提交）。T2 期限：写回须在 2026-10-01 14:42:16 +08:00 前进入 `main`。

### 5. 写回提交上的复核（merge 前）

| 项 | 结果 |
|---|---|
| `bash tests/run.sh` | exit 0；`Ran 72 tests`，`OK` |
| scratch-root validator（`--as-of 2026-09-30T14:48:19+08:00`，不早于 Assignment `updated_at` 14:48:00） | exit 0；`structural_result: pass`；diagnostics 恰为 `KOS2006`（`--as-of 14:45:16` 时另有 `KOS2222`：`updated_at` 晚于 as-of，属预期，故改在 14:48 之后重跑）；`validate-kos.sh` 同第 1 部分 |
| §7.4 第 1–6 项 | 同第 3 部分，全部 PASS（`checked_at 2026-09-30T14:45:16+08:00`） |
| §7.4 第 9 项 | 80 个 ID 全部在“§6 追加 3”中；未处置计数 **0** |
| 冻结路径 / `diff --check` / 链接 / 追加前缀 | 冻结路径 exit 0；`diff --check` 无输出；`broken= 0`；review 索引、处置记录与 Assignment History 前缀一致 |
| `git diff --name-only 2c19376..<head>` | 10 个路径 + 8 份审阅记录，均在 S0b 文件列与 W 内 |

## S1 CI 固定（分支 `kos-workspace-001/r2-s1-ci-pins`）

- **基准：** `main` `0a81df671dd94bedfac5177b7f831484b1a19635`（S0b PR #18 的 squash commit）。
- **授权：** `AUTH-KOS-WORKSPACE-001-R2`（S1 文件列与 W）；Human 2026-09-30 15:23 逐字确认（[H]，sha256 `bfe2b888cd98060bf0622dc16c98f9c7e63a5166632c2eb7cc7c5a5c38b90a60`，
  第 3–7 项）；merge 条款 `PD-KOS-WORKSPACE-001-PHASE-R2#M-S1..S9`。开始前核对 [H] 与两份 S0b 核对报告的 `sha256sum`，均与所引值一致。
- **环境：** host `grok-bot-vm-405893368`；系统 Python 3.13.5；另以 `uv` 管理的 CPython 3.10 与 3.12（`~/.local/share/uv/python/`，Executor 本地验证工具，
  不是任务资源）复现 CI 矩阵。**不使用 worktree**：直接在 RES-1 主 clone 上切换到本分支（[H] 第 3 项）；`git worktree list` 只有主 worktree。

### 1. CI 固定内容与 SHA 解析（§6.2 第 9 行；2026-10-01 09:42 只读 GET）

| action | tag | `git/ref/tags/<tag>` `object.type` | 固定 SHA | commit 日期（`commits/<sha>`） |
|---|---|---|---|---|
| `actions/checkout` | `v7.0.1`（`releases/latest`） | `commit`（轻量 tag，无需解引用） | `3d3c42e5aac5ba805825da76410c181273ba90b1` | 2026-07-17T18:45:11Z |
| `actions/setup-python` | `v7.0.0`（`releases/latest`） | `commit`（轻量 tag，无需解引用） | `5fda3b95a4ea91299a34e894583c3862153e4b97` | 2026-07-20T03:02:03Z |

`.github/workflows/tests.yml`：`runs-on: ubuntu-24.04`；`strategy.matrix.python-version: ["3.10", "3.12"]`（`fail-fast: false`）；两个 `uses:` 以 40 位 SHA 固定，
注释写 tag；`actions/setup-python` 读取 `${{ matrix.python-version }}`；ripgrep 步骤不变；测试步骤先打印 `python3 --version` 再运行 `bash tests/run.sh`。
`tests/test_ci_workflow_pins.py`（V-CI-1）：`uses:` 全部为 40 位十六进制 SHA；`actions/checkout` 与 `actions/setup-python` 都存在；`runs-on` 全为 `ubuntu-24.04`；
恰一个 `python-version` 矩阵且含 `3.10` 与 `3.12`；setup-python 读取矩阵值；固定判定拒绝 tag、短 SHA、分支名、非十六进制与无 `@` 的引用（共 6 个测试）。

### 2. 提交前验证（第一个推送提交）

| # | 命令 | 结果 |
|---|---|---|
| §6.2-1 | `bash tests/run.sh`（Python 3.13.5 / 3.10 / 3.12） | 三者均 exit 0；`PASS  H-01 …`；`Ran 78 tests`，`OK`（72 → 78，新增 V-CI-1 的 6 个） |
| §6.2-2 | `python3 -m unittest -v tests.test_ci_workflow_pins` | exit 0；`Ran 6 tests`，`OK` |
| §6.2-3 | scratch-root（方法同 S0b 小节；全部 9 个 Decision、4 个 AUTH） | 见第 3 部分 |
| §6.2-5 | 冻结路径 `git diff --quiet d68d1d6… -- core/ schemas/kos-record-v1.schema.json schemas/project-profile-v2.schema.json scripts/kos_validate.py scripts/validate-kos.sh scripts/validate_release_evidence.py VERSION` | exit 0；另对 `0a81df6` 的 `core/ schemas/ scripts/ VERSION CHANGELOG.md README.md templates/ tests/run.sh docs/design/ docs/authorizations/` 与全部 Decision 文件 exit 0 |
| §6.2-6 | `git diff --check d68d1d6…`；相对链接扫描 | 无输出；`broken= 0` |
| — | 原字节核对 | 两份 S0b 核对报告与 [H]：`cmp` 一致（sha256 / bytes / blob 见 review 索引与 History） |
| — | 追加前缀 | review 索引（21621 B）、处置记录（52662 B）、本证据文件（12067 B）以 `0a81df6` 字节为前缀；Assignment `## History` 以基准 History 为前缀 |

`git diff --name-status 0a81df6`：`M .github/workflows/tests.yml`、`A tests/test_ci_workflow_pins.py`（S1 文件列）；`M docs/assignments/KOS-WORKSPACE-001.md`、
`M docs/evidence/KOS-WORKSPACE-001-R2-implementation.md`（W）；`A docs/reviews/KOS-WORKSPACE-001-R2-S0b-verification-{architecture,quality}.md`、
`M docs/reviews/KOS-WORKSPACE-001-R1-review-index.md`、`M docs/reviews/KOS-WORKSPACE-001-R1-disposition.md`（[H] 第 6 项：报告原样落库与 finding 处置）；
`A docs/product-decisions/human-seen/2026-09-30-1510-S0b-deviation-disposition-and-S1-start.md`（[H] 原文，记录 Human 确认）。

### 3. scratch-root validator 与 §7.4

- validator：见第 4 部分（`--as-of` 须不早于 Assignment `updated_at`）。
- **§7.4 第 7 项（Assignment 改动）：** envelope 改动键：`lifecycle`（`ready → active`，S1 允许）、`current_phase`（[H] 第 5 项）、`updated_at`、
  `extensions.kos.resource-ledger.rows`（RES-9 `pr_ref.head_sha` / `merge_commit`；新增 RES-10）。改动的节：`## Current Status`、`## Resource Ledger`、`## History`（仅追加）、
  `## Stage dependencies` 的 R2 一行（[H] 第 5 项）、`## Authorization frontier` 的“Current authorization chain”与“Next Human decision”两条（[H] 第 4 项；原 PLAN-2 链改记为
  历史链）。其他节不变。
- **§7.4 第 1–6 项：** 全部 PASS（与 S0b 小节同法复算；第 3 项 `2c19376` digest `16382c62…f6c40e`、自检 `36113dca…9606`；第 4 项 13/13、11/11；第 6 项全部字段为真）。
- **§7.4 第 9 项：** 来源 12 份（R2 phase doc R-a round 1–4 × 2、R2 S0b 核对 × 2、R1 收尾核对 × 2）；按正则 `R2A-nn`、`R2D-Q-nn`、`R2D2-Q-nn`、`R2D3-Q-nn`、`R2D4-Q-nn`、
  `CO-Q-nn`、`O-n`、`R2S0b-nn`、`S0B-Q-nn` 提取 96 个不同 ID（80 + 16），逐个在处置记录“§6 追加 3”及之后出现；未处置清单为空，计数 **0**。
- **§7.4 第 8 项：** RES-9 删除见第 5 部分（全部 check 绿之后执行）。

### 4. scratch-root validator（`KOS_AS_OF=2026-10-01T09:50:21+08:00`，不早于 Assignment `updated_at` 09:50:00）

| 用例 | 结果 |
|---|---|
| 基线 `python3 scripts/kos_validate.py <scratch> --as-of … --format json` | exit 0；`structural_result: pass`；diagnostics 恰为 `KOS2006` |
| `KOS_AS_OF=… bash scripts/validate-kos.sh <scratch>` | exit 1；仅模板固有项 `FAIL  H-01 JSON structure is invalid` 与 `WARNING KOS2006`（同 S0b） |
| R2 AUTH `issuer_role` → `"Product Lead"` | `KOS2006` + `KOS2437` |
| R2 AUTH `supersedes_ref` → `AUTH-KOS-WORKSPACE-001-PLAN-2` | `KOS2006` + `KOS2436` |
| `--as-of 2027-01-01T00:00:00+08:00` | `KOS2006` + `KOS2293` ×2 |
| 第一个 binding `sha256` → `TODO` | `KOS2006` + `KOS2219` + `KOS2290` |
| Assignment `authorization_action` → `plan_only` | `KOS2006` + `KOS2437` |

lifecycle 改为 `active` 后基线仍只有 `KOS2006`。

### 5. §7.4 第 8 项：RES-9 删除（经 `AUTH-KOS-WORKSPACE-001-R2-BRANCH-DELETE`）

在 PR #19 第一个推送提交 `6c5d2d626624b63ec03073e7f6551b135c8f5b46` 的全部 check 为 success（GitGuardian `110181391633`；`tests` run `36803040634`：`tests (3.10)`
`110181382554`、`tests (3.12)` `110181382651`）之后，于同一会话 09:52:55–09:53:06 执行；逐项观察值、403 完整响应体与 activity 响应原文见 Assignment History
“RES-9 删除 receipt”条目。

| 谓词 / 步骤 | 观察 | 结果 |
|---|---|---|
| 1 行条件 | RES-9：`branch` / `live` / `pr_merge` / owner `KOS-WORKSPACE-001/executor`；白名单空，有界类别内（前缀 `kos-workspace-001/r2-`，2 行 ≤ 15） | 成立 |
| 2 仓库与 ref | `git remote get-url origin` = `https://github.com/shchnk1103/kos-agent-kit.git` = AUTH 仓库；locator 逐字相等 | 成立 |
| 3 默认 / 保护 / ruleset | 仓库 200：`private: true`、`owner.type: User`、`default_branch: main`；分支 200、`protected: false`；`rules/branches/<b>` 403，`message` 整串相等（N-1） | 成立 |
| 4 PR 与 merge 授权 | `pulls/18`：`merged: true`、`head.sha` `8bba4ad…`、`merge_commit_sha` `0a81df6…`，与行一致；`#M-S0b` 在 AUTH 列表，Decision `accepted`；另以 `branches` GET 与 activity 独立复核 head | 成立 |
| 5 删除前 ref | `git ls-remote` = `8bba4ad9211872961a29204dec48cc025ca58ef0`（09:52:58） | 成立 |
| 6 AUTH A-01 | §7.4 第 6 项全部为真；snapshot digest 复算 `16382c62…f6c40e`；未过期；11 个固定下限齐全 | 成立 |
| 删除 | `git push origin --delete refs/heads/kos-workspace-001/r2-s0b-approval` → 退出码 0（09:52:59，无 force 类参数） | — |
| 删除后 | 分支 GET 404（09:52:59）；`git ls-remote` 空；PR #18 `head_ref_deleted` 09:52:59 | — |
| activity 复核（N-2） | `branch_deletion` id `45096775991`，01:52:59Z（09:52:59 +08:00），`before` = `8bba4ad…` = `head_sha` | 一致 |

RES-9 写回 `released`（写回提交）。T2 期限：写回须在 2026-10-02 09:52:59 +08:00 前进入 `main`。

### 6. 写回提交上的复核（merge 前）

| 项 | 结果 |
|---|---|
| `bash tests/run.sh` | exit 0；`Ran 78 tests`，`OK` |
| scratch-root validator（`--as-of 2026-10-01T09:55:11+08:00`，不早于 `updated_at` 09:55:00） | exit 0；`structural_result: pass`；diagnostics 恰为 `KOS2006`（09:54:40 先跑时另有 `KOS2222`：`updated_at` 晚于 as-of，属预期，故在 09:55 之后重跑） |
| §7.4 第 1–6、9 项 | 全部 PASS；第 9 项 96 个 ID，未处置 **0** |
| 冻结路径 / `diff --check` / 链接 / 追加前缀 | 冻结路径 exit 0；`diff --check` 无输出；`broken= 0`；追加前缀一致 |

## S2：schemas 与共享库（2026-10-01；分支 `kos-workspace-001/r2-s2-schemas-lib`，基准 `820ae420cacf6281c2af7c6dd51c95aab68fd418`）

`Executor-recorded`。授权：`AUTH-KOS-WORKSPACE-001-R2`（scope：S2 文件列与 W）+ `PD-KOS-WORKSPACE-001-PHASE-R2` SUPP-1；Human 2026-10-01 10:16 +08:00 确认的
S1 findings 处置原文 [H2]（sha256 `2df36eb012f874f066c9c3d12dee6839e1539479bda2dccc98e23d27215733d3`）；merge 条款 `#M-S1..S9`。本地验证只用已存在的运行时
（[H2] 第 2 项；本步未安装任何工具或运行时）。

### 1. 交付文件（S2 文件列）

| 文件 | 字节 | SHA-256 |
|---|---|---|
| `schemas/kos-resource-ledger-v1.schema.json` | 17749 | `96d2598ec9b56d867bc4a25eff519b637f57056bea4728f8243b47ac98e76011` |
| `schemas/kos-environment-reservation-v1.schema.json` | 6587 | `52b30a088942c18dfbde470e98f18f1a7bddb7e12c7c7aff508d8d25588b4dfc` |
| `schemas/kos-environment-lease-v1.schema.json` | 2656 | `d45d311d6abd1e0c9030c084e6eab5d61a39f0361aeaac6612c82850368d0e0c` |
| `schemas/kos-planning-v1.schema.json` | 6427 | `79d23e65caf70cfa8419012e0a0a3415df6fa8550b6a12cb69f6479661b69974` |
| `schemas/kos-lease-file-v1.schema.json` | 5169 | `6bd35c6e75f64a55386944bafb989f003a651536e2a5f191512439f9ffb2aeb3` |
| `schemas/kos-workspace-reports-v1.schema.json` | 16567 | `7836bed67e78f6254a9d37298b7abf0c9cbd8c036824710e663d98bf7e302921` |
| `scripts/kos_workspace.py` | 91698 | `fcbd11011008e6db2c5bea4a1896167af2f5a0a43c0f3948b3bd0796034e9ecc` |
| `tests/test_kos_workspace_schemas.py` | 33715 | `eb5de28aed597398c2d3e98fdec0be7202714d43c157fcec667c1136e07514d1` |
| `tests/test_kos_vrow_coverage.py` | 2711 | `39cd6b8924a659a5273a5d00c63022c795b3291e42ee109e1a7b33a88174447a` |
| `tests/fixtures/kos_workspace_cases.json` | 75950 | `3dc8035c3456679e94ac55752e10150184a7e0f428018d20d72b7e46e9a11b36` |
| `tests/fixtures/kos_workspace_vrows.json` | 339 | `c9520581b81c163feda7f44405f659ab313b7dac9ef71891c5e76fcd2d084608` |

另：W（Assignment、本证据文件）；SUPP-1 第 6 项与 [H2] 所列记录（两份 S1 核验报告原字节、review 索引追加、处置记录“§6 追加 5”、[H2] 原文按 HD2-7 落库）；
`PD-KOS-WORKSPACE-001-PHASE-R2` 末尾追加 SUPP-1（[H2] 第 1 项）。

### 2. 命令与结果（§6.2）

| # | 命令 | 结果 |
|---|---|---|
| §6.2-1 | `bash tests/run.sh`（`python3` 分别为 `/usr/bin/python3.13`（3.13.5）、`~/.local/bin/python3.10`（3.10.21）、`~/.local/bin/python3.12`（3.12.14），经 `PATH` 前置的符号链接选择） | 三者均 exit 0；`PASS  H-01 …`；`Ran 113 tests`，`OK`（S1 为 78；本步新增 35：`test_kos_workspace_schemas` 32、`test_kos_vrow_coverage` 3） |
| §6.2-2 | `python3 -m unittest -v tests.test_kos_workspace_schemas tests.test_kos_vrow_coverage`（三个版本） | exit 0；`Ran 35 tests`，`OK` |
| V 行 | V-L01-24、V-L01-25（evaluator）、V-L01-27、V-X-1、V-X-2、V-X-3、V-F01-5、V-SCH-1、V-SCH-2、V-COV-1 | 各由测试方法 docstring 引用（V-COV-1 以 `ast` 核对 `kos_workspace_vrows.json` 的 10 个 ID，全部有引用） |
| parity | 85 个用例：每例 schema 解释器与独立 evaluator 结论相同，且与期望相同；V-SCH-1 / V-SCH-2 各含接受与拒绝两类 | 通过 |
| digest | `2c19376` 台账 8 行的规范化 digest = `16382c62f2f9446d1f35967969f351eeb56d79311d76c731613e6af023f6c40e`（= 分支删除 AUTH 的 binding；与 §7.4 第 3 项命令同值） | 一致 |
| §6.2-5 | `git diff --quiet d68d1d6da54c25878b719431c0b487104769337a <head> -- core/ schemas/kos-record-v1.schema.json schemas/project-profile-v2.schema.json scripts/kos_validate.py scripts/validate-kos.sh scripts/validate_release_evidence.py VERSION` | exit 0 |
| §6.2-6 | `git diff --check d68d1d6…`；相对链接扫描（改动的 `.md`） | 无输出；`broken= 0` |

### 3. scratch-root validator（§6.2-3、§6.2-4；`KOS_AS_OF=2026-10-01T10:41:30+08:00`，不早于 Assignment `updated_at` 10:40:00）

scratch-root：复制 `templates/`；Assignment → `docs/assignments/`；全部 **8** 个 `KOS-WORKSPACE-001-*` Decision（`KOS-WORKSPACE-001-R1-closeout-decision.md`、
`-R1-human-decisions-round2.md`、`-R1-human-decisions.md`、`-approach-2.md`、`-approach.md`、`-phase-R2-approval.md`、`-plan-approval-rev3.md`、`-plan-approval.md`）→
`docs/decisions/`；全部 4 个 AUTH（`KOS-WORKSPACE-001-plan-only.md`、`-plan-only-2.md`、`-R2.md`、`-R2-branch-delete.md`）→ `docs/authorizations/`。

| 用例 | 结果 |
|---|---|
| 基线 `python3 scripts/kos_validate.py <scratch> --as-of … --format json` | exit 0；`structural_result: pass`；diagnostics 恰为 `KOS2006` |
| `KOS_AS_OF=… bash scripts/validate-kos.sh <scratch>` | exit 1；仅模板固有项 `FAIL  H-01 JSON structure is invalid` 与 `WARNING KOS2006`（同 S0b、S1） |
| R2 AUTH `issuer_role` → `"Product Lead"` | `KOS2006` + `KOS2437` |
| R2 AUTH `supersedes_ref` → `AUTH-KOS-WORKSPACE-001-PLAN-2` | `KOS2006` + `KOS2436` |
| `--as-of 2027-01-01T00:00:00+08:00` | `KOS2006` + `KOS2293` ×2 |
| 第一个 binding `sha256` → `TODO` | `KOS2006` + `KOS2219` + `KOS2290` |
| Assignment `authorization_action` → `plan_only` | `KOS2006` + `KOS2437` |

**更正（S1-Q-06）：** S0b 小节 §6.2-3 行与 S1 小节第 2 部分写的“全部 9 个 `KOS-WORKSPACE-001-*` Decision”有误，实际为上列 8 个（validator 结果不受影响）。原文不改，以本条为准。

### 4. §7.4 人工核对（权威依据，D-14 (a)）

- **第 1–6 项：** 全部 PASS（2026-10-01 10:39:24 复算；第 3 项 `2c19376` digest `16382c62…f6c40e`、自检 `36113dca…9606`；第 4 项 13/13、11/11；第 6 项全部字段为真，
  `issuer_role` 逐字等于 Assignment `responsibilities.product_approver`）。
- **第 7 项（Assignment 改动）：** envelope 改动键：`current_phase`（SUPP-1 第 5 项）、`updated_at`、`extensions.kos.resource-ledger.rows`（RES-10 `pr_ref.head_sha` / `merge_commit`；
  新增 RES-11）。改动的节：`## Current Status`（镜像行）、`## Resource Ledger`（派生表）、`## History`（仅追加）、`## Stage dependencies` 的 R2 一行（SUPP-1 第 5 项）。其他节不变。
- **第 9 项：** 来源 14 份（R2 phase doc R-a round 1–4 × 2、R2 S0b 核对 × 2、R2 S1 核验 × 2、R1 收尾核对 × 2）；按正则 `R2A-nn`、`R2D-Q-nn`、`R2D2-Q-nn`、`R2D3-Q-nn`、
  `R2D4-Q-nn`、`CO-Q-nn`、`O-n`、`R2S0b-nn`、`S0B-Q-nn`、`R2S1-nn`、`S1-Q-nn` 提取 108 个不同 ID（96 + 12），逐个在处置记录“§6 追加 3”及之后出现；未处置清单为空，计数 **0**。
- **第 8 项：** RES-10 删除见第 6 部分（全部 check 绿之后执行，写回提交追加）。

### 5. 共享库对本 Assignment 记录的只读试算（辅助观察，非 Gate）

`load_records` 读取 `docs/assignments`、`docs/authorizations`、`docs/product-decisions` 共 13 个 envelope，无读取错误。以 `accept_proposed` 解释 Assignment 的 `kos.*` extension：
`kos.environment-reservation`、`kos.planning`、`kos.resource-ledger` 均为 `proposed_version_non_authoritative`；`kos.resource-ledger` 另为 `extension_schema_invalid`
（RES-2..RES-9 的 `release_evidence.method` 为自由文本（写回提交中的 RES-10 同），不在 V-SCH-2 枚举内）。因此顶层与扩展槽位的 A-01 解析当前均为退出 2；这与 D-14 (a) 一致（本 Assignment 的删除以
§7.4 为权威依据），留给 S3 决定 dogfood（§6.2 第 7 行）如何处理，本步不改记录。

### 6. §7.4 第 8 项：RES-10 删除（经 `AUTH-KOS-WORKSPACE-001-R2-BRANCH-DELETE`）

在 PR #20 第一个推送提交 `69cbf76ee60353e57fb9e6fec4a6d10c29bc65d6` 的全部 check 为 success（GitGuardian `110193605877`；`tests` run `36807041610`：`tests (3.10)`
`110193597560`、`tests (3.12)` `110193597326`）之后，于同一会话 10:42:56–10:43:07 执行（[H2] 第 4 项：“RES-10 按 T1 用 git push --delete 删除”）；逐项观察值、403 完整响应体与
activity 响应原文见 Assignment History “RES-10 删除 receipt”条目。

| 谓词 / 步骤 | 观察 | 结果 |
|---|---|---|
| 1 行条件 | RES-10：`branch` / `live` / `pr_merge` / owner `KOS-WORKSPACE-001/executor`；白名单空，有界类别内（前缀 `kos-workspace-001/r2-`，3 行 ≤ 15） | 成立 |
| 2 仓库与 ref | `git remote get-url origin` = `https://github.com/shchnk1103/kos-agent-kit.git` = AUTH 仓库；locator 逐字相等 | 成立 |
| 3 默认 / 保护 / ruleset | 仓库 200：`private: true`、`owner.type: User`、`default_branch: main`；分支 200、`protected: false`；`rules/branches/<b>` 403，`message` 整串相等（N-1） | 成立 |
| 4 PR 与 merge 授权 | `pulls/19`：`merged: true`、`head.sha` `99c30a0…`、`merge_commit_sha` `820ae42…`，与行一致；`#M-S1..S9` 在 AUTH 列表，Decision `accepted`；另以 `branches` GET 与 activity（push `45096911444`）独立复核 head | 成立 |
| 5 删除前 ref | `git ls-remote` = `99c30a0000de849a7437b803a8a1b3427e23eb29`（10:42:58） | 成立 |
| 6 AUTH A-01 | §7.4 第 6 项全部为真（`issuer_role` 逐字等于 `responsibilities.product_approver`）；snapshot digest 复算 `16382c62…f6c40e`；未过期；11 个固定下限齐全 | 成立 |
| 删除 | `git push origin --delete refs/heads/kos-workspace-001/r2-s1-ci-pins` → 退出码 0（10:42:58–10:43:00，无 force 类参数） | — |
| 删除后 | 分支 GET 404（10:43:00）；`git ls-remote` 空；PR #19 `head_ref_deleted` 10:43:00 | — |
| activity 复核（N-2） | `branch_deletion` id `45099762674`，02:42:59Z（10:42:59 +08:00），`before` = `99c30a0…` = `head_sha` | 一致 |

RES-10 写回 `released`（写回提交）；RES-11 `pr_ref.number` 补入 20。T2 期限：写回须在 2026-10-02 10:42:59 +08:00 前进入 `main`。本删除不使用共享库输出作为辅助证据（D-14：S4 起）。

### 7. 写回提交上的复核（merge 前）

| 项 | 结果 |
|---|---|
| `bash tests/run.sh`（3.13.5 / 3.10.21 / 3.12.14，同第 2 部分的选择方式） | 三者均 exit 0；`Ran 113 tests`，`OK` |
| scratch-root validator（`--as-of 2026-10-01T10:46:10+08:00`，不早于 `updated_at` 10:46:00） | exit 0；`structural_result: pass`；diagnostics 恰为 `KOS2006`；`validate-kos.sh` 同第 3 部分（模板固有 `H-01` 与 `KOS2006`） |
| §7.4 第 1–6、9 项 | 全部 PASS；第 9 项 14 份来源、108 个 ID，未处置 **0** |
| §7.4 第 7 项 | 写回只改 envelope `updated_at` 与 `extensions.kos.resource-ledger.rows`（RES-10 `state` / `release_evidence`；RES-11 `pr_ref`）、`## Resource Ledger` 派生表 RES-10 一格、`## History` 追加三条 |
| 原字节 / 冻结路径 / `diff --check` / 链接 / 追加前缀 | 两份 S1 核验报告与 [H2] 原文 `cmp` 一致；冻结路径 exit 0；`diff --check` 无输出；`broken= 0`；追加前缀与 History 前缀一致 |

## S3：kos-ledger-check（2026-10-01；分支 `kos-workspace-001/r2-s3-ledger-check`，基准 `f503b67e6bda5fbf733cd01888b38a4c47aa43ce`）

`Executor-recorded`。授权：`AUTH-KOS-WORKSPACE-001-R2`（scope：S3 文件列与 W）+ `PD-KOS-WORKSPACE-001-PHASE-R2` SUPP-1；Human 2026-10-01 11:07 +08:00 确认的
S2 findings 处置原文 [H3]（sha256 `fb773cb1e2d8ede55e875306e15cf8466e749b77a050784f79ad112af30b7918`）；merge 条款 `#M-S1..S9`。本地验证只用已存在的运行时
（[H2] 第 2 项；本步未安装任何工具或运行时）；不建 worktree。

### 1. 交付文件（S3 文件列）

| 文件 | 字节 | SHA-256 |
|---|---|---|
| `scripts/kos_ledger_check.py`（新增） | 45607 | `10b3bc7e14f14bf5ad58133bec308a3efff7329d05f6fef3ceb3f782e7c026b7` |
| `scripts/kos_workspace.py`（只追加，+222 行，0 行删除） | 103166 | `bd875e9225d81593a3714705fc37f78d637dfcd8736143226f2f8a47bf545a63` |
| `tests/test_kos_ledger_check.py`（新增） | 51507 | `f8ca7c00966dfddae5aa16e22b19ac42bac309ce38495491ac66653337836dca` |
| `tests/fixtures/kos_ledger_world.json`（新增） | 6883 | `7b024837b7c918d9f21f69ca4ed5e0a7f1032a68dcef22355a9be853a230ab46` |
| `tests/fixtures/kos_ledger_observations.json`（新增） | 2134 | `eb5290ddb756979cc39163ceb12e204066289f3a5d8cf6476f55a8564b3229af` |
| `tests/fixtures/kos_ledger_events.json`（新增） | 1453 | `eaf216f3d0211b887980d849b2ee74598a3c6dbfaed6801c050c36ae25593fac` |
| `tests/fixtures/kos_workspace_vrows.json`（追加 `S3` 列表） | 499 | `2cadaa90110ec96e580e8fd15564bc9f357693e7f9d91dd93f40078a69bad905` |

另：W（Assignment、本证据文件）；SUPP-1 第 6 项所列记录（两份 S2 核验报告原字节、review 索引追加、处置记录“§6 追加 6”、[H3] 原文落库）。

### 2. 命令与结果（§6.2）

| # | 命令 | 结果 |
|---|---|---|
| §6.2-1 | `bash tests/run.sh`（`python3` 分别为 `/usr/bin/python3.13`、`~/.local/bin/python3.10`、`~/.local/bin/python3.12`，经 `PATH` 前置的符号链接选择；日志首行打印 `python3 --version`：3.13.5 / 3.10.21 / 3.12.14，S2-Q-07） | 三者均 exit 0；`PASS  H-01 …`；`Ran 142 tests`，`OK`（S2 为 113；本步新增 29：`test_kos_ledger_check`） |
| §6.2-2 | `python3 -m unittest tests.test_kos_ledger_check tests.test_kos_vrow_coverage` | exit 0；`OK` |
| V 行 | V-L01-1、V-L01-2、V-L01-7、V-L01-17、V-L01-18、V-L01-19、V-L01-21、V-L01-22、V-L01-23、V-L01-25（CLI）、V-L01-26、V-L02-4、V-MIG-1、V-X-5 | 各由测试方法 docstring 引用；V-COV-1 核对 `kos_workspace_vrows.json` 的 S2 + S3 共 23 个 ID 均有引用；S2-Q-05 的 ast 检查：引用 V-ID 的测试方法都含 `assert*` 调用 |
| 必做修复 | R2S2-01（public / Organization / 字段缺失 ×5 → 退出 2；完整 body 含 `documentation_url`）、R2S2-02 / S2-Q-04（同一 ref 两次删除，取不早于删除时刻的最早一条）、R2S2-05（symlink → `record_unreadable` KOS2107 / KOS2106）、S2-Q-03（ls-remote 失败、ruleset 无法核实端到端退出 2；码表断言；工具不引用 KOS3527）、S2-Q-02（5 类负例） | 均有测试且通过 |
| digest（§7.4 第 3 项；S3-C-7） | `python3 scripts/kos_ledger_check.py --digest --at-commit 2c19376 --accept-proposed --records-root docs/assignments KOS-WORKSPACE-001` | exit 0；`sha256` `16382c62f2f9446d1f35967969f351eeb56d79311d76c731613e6af023f6c40e`（8 行，`source` `git show 2c19376:docs/assignments/KOS-WORKSPACE-001.md`，`non_authoritative: true`）；与分支删除 AUTH binding 相同 |
| §6.2-5 | `git diff --quiet d68d1d6da54c25878b719431c0b487104769337a -- core/ schemas/kos-record-v1.schema.json schemas/project-profile-v2.schema.json scripts/kos_validate.py scripts/validate-kos.sh scripts/validate_release_evidence.py VERSION` | exit 0 |
| S3-C-6 | `git diff f503b67 -- scripts/kos_workspace.py` 中 `-` 行数；S2 的 6 个 schema、`tests/test_kos_workspace_schemas.py`、`tests/test_kos_vrow_coverage.py`、`tests/fixtures/kos_workspace_cases.json`、`.github/workflows/tests.yml` 对 `f503b67` 的 `git diff --quiet` | 0 行；exit 0；`tests.yml` 两个 `uses:` 仍为 40 位 SHA（`actions/checkout@3d3c42e5…`、`actions/setup-python@5fda3b95…`） |
| §6.2-6 | `git diff --check d68d1d6…`；相对链接扫描（改动的 `.md`） | 无输出；`broken= 0` |

### 3. §6.2 第 7 行 dogfood（证据，非 Gate；[H3] 决策一 (a) 规范化之后）

命令均为 `python3 scripts/kos_ledger_check.py <mode> --accept-proposed --records-root docs/assignments --records-root docs/authorizations --records-root docs/product-decisions --as-of 2026-10-01T11:35:00+08:00 KOS-WORKSPACE-001`。

| 模式 | 结果 |
|---|---|
| `--closeout` | **exit 1**；`row_not_terminal`（KOS3101）指向 `live` 的 RES-1、RES-11、RES-12；另 3 条 `proposed_version_non_authoritative`（info）；`non_authoritative: true`。与 §6.2 第 7 行期望一致（规范化前为 exit 2 `extension_schema_invalid`） |
| `--consistency` | **exit 0**；12 行比较，列 11 个，声明省略 `created_at_source`、`pr_ref`、`release_evidence`（Ledger 说明本 PR 补充声明后两者，见 Assignment History） |
| `--ready` | exit 0（`needs: []`） |
| `--size` | exit 0；envelope 22095 字节 < 49152（65536 的 75%） |
| `--registration --branch kos-workspace-001/r2-s3-ledger-check` | exit 1：`registration_rewritten` RES-2 一条——`d68d1d6`（R1 写回）把 RES-2 `created_at` 由 22:15:00 更正为平台时刻 22:22:40（L-01 采用前、经 R1 写回记录的历史更正）；分支在推送前尚无提交，T0 未到期，不报 `registered_late` |
| `interpret_extensions(accept_proposed=True)` | 无 `extension_schema_invalid`；三个 extension 均为 `proposed_version_non_authoritative` |

**冒烟（不作证据）：** `--branch-delete-check RES-11`（live observer，只用 GET）在 11:32:52 运行退出 0、谓词 1–6 均 pass、predicate 3 记有 `n1_item3: passed` 与完整 body。按 [H3] 必做第 1 项与 D-14（S4 起），
RES-11 删除不引用该输出，以 §7.4 人工核对为依据（第 6 部分，写回提交追加）。

### 4. scratch-root validator（§6.2-3、§6.2-4；`--as-of 2026-10-01T11:35:00+08:00`，不早于 Assignment `updated_at` 11:34:00）

scratch-root 构造同 S2 第 3 部分（8 个 Decision、4 个 AUTH）。

| 用例 | 结果 |
|---|---|
| 基线 `python3 scripts/kos_validate.py <scratch> --as-of … --format json` | exit 0；`structural_result: pass`；diagnostics 恰为 `KOS2006` |
| `KOS_AS_OF=… bash scripts/validate-kos.sh <scratch>` | exit 1；仅模板固有项 `FAIL  H-01 JSON structure is invalid` 与 `WARNING KOS2006`（同 S0b–S2） |
| R2 AUTH `issuer_role` → `"Product Lead"` | `KOS2006` + `KOS2437` |
| R2 AUTH `supersedes_ref` → `AUTH-KOS-WORKSPACE-001-PLAN-2` | `KOS2006` + `KOS2436` |
| `--as-of 2027-01-01T00:00:00+08:00` | `KOS2006` + `KOS2293` ×2 |
| 第一个 binding `sha256` → `TODO` | `KOS2006` + `KOS2219` + `KOS2290` |
| Assignment `authorization_action` → `plan_only` | `KOS2006` + `KOS2437` |

### 5. §7.4 人工核对（权威依据，D-14 (a)）

- **第 1–6 项：** 全部 PASS（2026-10-01 11:32:11 复算；第 3 项 `2c19376` digest `16382c62…f6c40e`、自检 `36113dca…9606`；第 4 项 13/13、11/11；第 6 项全部字段为真）。
- **第 7 项（Assignment 改动）：** envelope 改动键：`current_phase`（SUPP-1 第 5 项）、`updated_at`、`extensions.kos.resource-ledger.rows`（RES-2..RES-10 `release_evidence` 的
  `method` / `summary` / `executor_statement`（[H3] 决策一 (a)）；RES-11 `pr_ref.head_sha` / `merge_commit`；新增 RES-12）。改动的节：`## Current Status`（镜像行）、
  `## Resource Ledger`（派生表与省略列声明）、`## History`（仅追加）、`## Stage dependencies` 的 R2 一行。其他节不变。
- **第 9 项：** 来源 16 份（R2 phase doc R-a round 1–4 × 2、R2 S0b 核对 × 2、R2 S1 核验 × 2、R2 S2 核验 × 2、R1 收尾核对 × 2）；按正则 `R2A-nn`、`R2D-Q-nn`、`R2D2-Q-nn`、
  `R2D3-Q-nn`、`R2D4-Q-nn`、`CO-Q-nn`、`O-n`、`R2S0b-nn`、`S0B-Q-nn`、`R2S1-nn`、`S1-Q-nn`、`R2S2-nn`、`S2-Q-nn` 提取 **122** 个不同 ID（108 + 14），逐个在处置记录“§6 追加 3”
  及之后出现；未处置清单为空，计数 **0**。
- **第 8 项：** RES-11 删除见第 6 部分（S3 PR 第一个推送提交全部 check 绿之后执行，写回提交追加）。

### 6. S2 补记与 T3（S3-C-1、S3-C-3）

见 Assignment History 11:28 各条：S2 最终 head `ce5b126` 的 check（GitGuardian `110194941362`；run `36807483310`：3.10 `110194948972` / 3.12 `110194948720`）、squash `f503b67`、
push run `36807573512`（`110195233799` / `110195233998`）；RES-11 `pr_ref`（head `ce5b126…` / merge `f503b67…`；来源 `pulls/20`、activity `45100022461`、branches GET）；T3 reconcile
（11:28:09，7 字段，RES-1..RES-11，无漂移、无未登记资源；RES-11 平台创建时刻 10:41:47）。原始 GET 保存在 box `/workspace/kw001/s3-work/t3/`。

### 7. §7.4 第 8 项：RES-11 删除（经 `AUTH-KOS-WORKSPACE-001-R2-BRANCH-DELETE`；写回提交追加）

- **时点：** S3 PR #21 第一个推送提交 `5b203593dea3adf03d5a25ffead0306215495e20` 的全部 check 为 success 之后（GitGuardian `110206530109`；`tests` run `36811225721`：
  `tests (3.10)` `110206495422`、`tests (3.12)` `110206495675`），S3 合并之前；会话 11:37:16–11:37:27。
- **谓词 1–6：** 全部成立（逐项观察值见 Assignment History 11:37:20 receipt）。谓词 3 按 N-1：`rules/branches` HTTP 403 的完整响应体逐字记录，且同会话核对 `private: true` 与
  `owner.type: User`（R2S2-01 / S3 必做第 1 项的判据，人工执行）；谓词 4 的 `head_sha` 另以 `branches` GET 与 activity push `45100022461` 独立复核（S0B-Q-03）；谓词 5
  `git ls-remote` = `ce5b126c9b0271f006b103c76e136ef5c418e188`。
- **删除：** 11:37:19–11:37:20 `git push origin --delete refs/heads/kos-workspace-001/r2-s2-schemas-lib`，退出码 0。
- **删除后：** branches API 404（11:37:21）、`git ls-remote` 空、PR #20 `head_ref_deleted`（11:37:21）；activity `branch_deletion` `45103069874`（11:37:20 +08:00），`before`
  `ce5b126…` = PR #20 head——取不早于删除开始时刻的最早一条（N-2，R2S2-02 的判据），一次即查到。
- **写回：** RES-11 `released`（`method: receipt`，命令在 `executor_statement`），RES-12 `pr_ref.number` 21；删除后 reconcile 见 Assignment History 11:38 条目（无漂移）。
  T2 期限 2026-10-02 11:37:20 +08:00（本提交随 S3 合并进入 `main`）。AUTH 保持 `unconsumed`。
- **依据：** §7.4 人工核对（D-14 (a)）。`--branch-delete-check` 未用于本次删除，其输出不作证据（[H3] 必做第 1 项）。

### 8. 写回提交上的复核（merge 前）

- 测试：本地 `python3 -m unittest discover -s tests` 在 Python 3.13.5 / 3.10.21 / 3.12.14 各 `Ran 142 tests`，OK（日志首行为 `python3 --version`）。
- `--digest --at-commit 2c19376 --accept-proposed --records-root docs/assignments` → `16382c62f2f9446d1f35967969f351eeb56d79311d76c731613e6af023f6c40e`（不变）。
- dogfood（证据，非 Gate；`--as-of 2026-10-01T11:46:00+08:00`，不早于 Assignment `updated_at` 11:46:00）：`--closeout` exit 1，`row_not_terminal` 只剩 RES-1、RES-12（RES-11 已 `released`）；
  `--consistency` exit 0；`--ready` exit 0；`--size` exit 0（envelope 24219 字节 < 49152）；`--registration` exit 1，仍只有 RES-2 一条 `registration_rewritten`（同第 3 部分）；
  `--reconcile --discover-remote origin --discover-prefix kos-workspace-001/`（11:46:39）exit 0，RES-1..RES-12 均 `drift: none`（RES-1、RES-12 present，其余 absent），无未登记资源。
  这些输出只作 dogfood 观察，不作为 RES-11 删除的辅助证据。
- scratch-root validator（`--as-of 2026-10-01T11:46:00+08:00`）：`kos_validate` exit 0，仅 `KOS2006`；`validate-kos.sh` exit 1，仅模板固有 H-01 与 `KOS2006`；第 4 部分 5 个负例结果不变。
- §7.4 第 1–6 项 PASS（11:46:40 复算）；第 7 项：envelope 在第 5 部分所列之外另改 RES-11 `state` / `release_evidence` 与 RES-12 `pr_ref`，`updated_at` 11:46:00；派生表 RES-11 状态改为
  `released`；History 只追加；第 8 项见第 7 部分；第 9 项 122 个 ID，未处置 0。
- 记录检查：三份原字节文件 `cmp` 一致；review 索引、处置记录、本证据文件与 phase-R2 Decision 以 `f503b67` 内容为前缀（只追加）；§6.2 第 5 行冻结路径零差异；`git diff --check` 无输出；
  相对链接 0 个失效；`scripts/kos_workspace.py` 删除行 0；S2 schema、S2 测试与 `.github/workflows/tests.yml` 无差异（action 仍按 SHA 固定）。
- **更正（披露）：** 写回的第一个提交 `02b64e4b7bcb7a3c327dd94c7e7f094cc3b9ca39`（11:41:55）把 `updated_at` 写成 11:42:00，晚于其提交时刻，本节 dogfood 与 scratch 的 `--as-of` 当时也写成未来时刻
  11:43:00。随后的提交把 `updated_at` 改为 11:46:00（不晚于该提交时刻），并在 11:46 之后以 `--as-of 2026-10-01T11:46:00+08:00` 重跑上述 dogfood 与 scratch-root validator，结果与上文相同。
  已推送的提交未改写（不 force-push）。

## S4：kos-plan-check（2026-10-01；分支 `kos-workspace-001/r2-s4-plan-check`，基准 `a10cad9a3dfc94bbd5363a55a27178c6ffb575a9`）

`Executor-recorded`。授权：`AUTH-KOS-WORKSPACE-001-R2`（scope：S4 文件列与 W）+ `PD-KOS-WORKSPACE-001-PHASE-R2` SUPP-1；Human 2026-10-01 12:12 +08:00 确认的
S3 findings 处置原文 [H4]（sha256 `d7fe1d2ed51102fef015d0b8c305c2dc8cfafdb0087d47470a6ecb9f6a7b4288`）；merge 条款 `#M-S1..S9`。本地验证只用已存在的运行时
（本步未安装任何工具或运行时）；不建 worktree。**状态：阻塞**——[H4] 必做第 2、6 项的改动点不在 S4 文件列（见 Assignment History S4 阻塞条目与第 6 小节），本 PR 不合并、RES-12 不删除。

### 1. 交付文件（S4 文件列）

| 文件 | 字节 | SHA-256 |
|---|---|---|
| `scripts/kos_plan_check.py`（新增，mode 755） | 35878 | `325aa2ea568bce81ec8d6c5c63f5370d4bdcbb37526c9af5892fae40dfae8740` |
| `scripts/kos_workspace.py`（只追加，+100 行，0 行删除） | 107493 | `1e61a00813be1920bd77053d83af02c80bcdbda9cac48ba929c34fc9b0bed1c3` |
| `tests/test_kos_plan_check.py`（新增） | 50777 | `5882fbad635258a49ad354da8a0dc6c407946a4a959447d0913bcc39b9a30d01` |
| `tests/fixtures/kos_plan_world.json`（新增） | 6382 | `c0d124a130d46991375fedc4a8853b7dc276e9998b1ce8ba18a2e1998ff514af` |
| `tests/fixtures/kos_plan_r2_allowlist.json`（新增） | 7352 | `6f129ba15c3bc5185a361976caa82dacbdaedd8f1f1a11245125529e978cfd14` |
| `tests/fixtures/kos_workspace_vrows.json`（追加 `S4` 列表） | 577 | `5f06f1818fcc26e54162e41c28d435756ba7a427ca77c96df3f38070915c3b18` |

另：W（Assignment、本证据文件）；SUPP-1 第 6 项所列记录（两份 S3 核验报告原字节、review 索引追加、处置记录“§6 追加 7”、[H4] 原文落库）。`kos_workspace_vrows.json` 的追加是 JSON
列表追加（S3 行末补一个逗号，S3 的值不变），与 S3 相同。

### 2. 命令与结果（§6.2）

| # | 命令 | 结果 |
|---|---|---|
| §6.2-1 | `bash tests/run.sh`（`python3` 分别为 `/usr/bin/python3.13`、`~/.local/bin/python3.10`、`~/.local/bin/python3.12`，经 `PATH` 前置的符号链接选择） | 三者均 exit 0；`PASS  H-01 …`；`Ran 169 tests`，`OK`（S3 为 142；本步新增 27：`test_kos_plan_check`）。日志为完整 `-v` 输出（各 267 行），首行 `python3 --version`：3.13.5 / 3.10.21 / 3.12.14（S3-Q-08 ②、Quality S4-C-9；box `/workspace/kw001/s4-work/tests-3.1{0,2,3}.log`） |
| V 行 | V-F01-1、V-F01-2、V-F01-3、V-F01-4、V-F01-5、V-F01-6、V-F01-7、V-X-1、V-X-5、V-MIG-1 | 各由 `test_kos_plan_check` 的测试方法 docstring 引用；V-COV-1 核对 vrows 的 S2 + S3 + S4 共 29 个 ID 均有引用（V-F01-5、V-X-1、V-MIG-1、V-X-5 已在 S2 / S3 列表中，不重复列） |
| 必做修复（[H4]） | 第 1 项 R2S3-01 / 02：`ToolGuardTests`（两个工具、全部 import 形式、扫描器自测、KOS3527 不出现）；第 3 项 S3-Q-01：`LedgerCheckGapTests`（①–⑩）；第 5 项 R2S3-04：`PredicateThreeCaseTests` | 均有测试且通过。第 2、6 项**未做**（阻塞，见第 6 小节）；第 4 项记为 S7 承接项 |
| S3-Q-01 变异复现 | box `/workspace/kw001/s4-work/mut_s3q01.py`：按 Quality 报告 §4 的 10 个存活变异，在工作副本上逐一做单字符串替换（T3 一项替换第二处），跑 `python3 -m unittest tests.test_kos_plan_check`，然后恢复（`cmp` 与 `git diff --quiet a10cad9 -- scripts/kos_ledger_check.py` 确认） | 10 / 10 被杀死（`P3-no-reexit`、`SYM-root-skip`、`CO-unresolved-state`、`RC-discover-fail-silent`、`SZ-gt`、`TL-writeback-before`、`TL-T3-missing-ok`、`RG-source-ignored`、`CLI-activity-alone`、`CO-24h-le`；日志 `mut_s3q01.log`） |
| kos-plan-check 变异抽查 | 8 个检查点（`revision_treated_substantive`、`source_change_exclusion_missing`、`cross_action_supersedes`、authority-bearing record 判定、`fast_path_path_out_of_bounds`、`updated_at_after_commit`、两处 `append_only_violation`）逐一置为 no-op | 8 / 8 被杀死 |
| §6.2-5 | `git diff --quiet d68d1d6da54c25878b719431c0b487104769337a -- core/ schemas/kos-record-v1.schema.json schemas/project-profile-v2.schema.json scripts/kos_validate.py scripts/validate-kos.sh scripts/validate_release_evidence.py VERSION` | exit 0 |
| Quality S4-C-7 | `git diff a10cad9 -- scripts/kos_workspace.py` 中 `-` 行数；S3 交付文件（`scripts/kos_ledger_check.py`、`tests/test_kos_ledger_check.py`、`tests/fixtures/kos_ledger_{world,observations,events}.json`）、`schemas/`（含 S2 的 6 个 schema）、S2 测试、`tests/fixtures/kos_workspace_cases.json`、`.github/`、`docs/design/`、`docs/authorizations/`、phase R2 批准 Decision 对 `a10cad9` 的 `git diff --quiet` | 0 行；均 exit 0；`tests.yml` 两个 `uses:` 仍为 40 位 SHA（`actions/checkout@3d3c42e5…`、`actions/setup-python@5fda3b95…`） |
| §6.2-6 | `git diff --check a10cad9`；相对链接扫描（改动与新增的 `.md`） | 无输出；`broken= 0` |

### 3. §6.2 第 7 行 dogfood（证据，非 Gate）

命令均为 `python3 scripts/kos_ledger_check.py <mode> --accept-proposed --records-root docs/assignments --records-root docs/authorizations --records-root docs/product-decisions KOS-WORKSPACE-001`
（工作副本，12:40；as-of 为运行时刻）。

| 模式 | 结果 |
|---|---|
| `--closeout` | exit 1；`row_not_terminal` 指向 `live` 的 RES-1、RES-12、RES-13；另 3 条 `proposed_version_non_authoritative`（info） |
| `--consistency` | exit 0（13 行） |
| `--ready` | exit 0 |
| `--size` | exit 0；envelope 24899 字节 < 49152（65536 的 75%）。**更正（S3-Q-06）：** 版本门槛只对 `--digest` 成立，`--size` 不检查扩展版本（S3 节披露 ⑥ 的“版本门槛仍在”不适用于 `--size`） |
| `--registration` | exit 1；**按 token 判读（[H4] 决策一 (a)）：** 唯一 token 为 RES-2 @ `d68d1d6` 的 `registration_rewritten`（22:15:00 → 22:22:40）——符合；`rows_on_default` 12。**更正（S3-Q-08 ①）：** `d68d1d6` 是 R1 closeout（PR #16 的 squash commit），不是 S3 节所写的“R1 写回”。**S3-Q-02 的另行核对：** `main` 的 28 个 first-parent 提交中，Assignment 文件自 `1d66d99` 起在全部 12 个提交中都可由 `git show` 读到，此前 16 个提交的树中确无该路径，无一读取失败——本 Assignment 的结果未受 fail-open 影响（box `registration-readability.log`） |
| `kos_plan_check.py --lifecycle` | exit 0；只有 3 条 `proposed_version_non_authoritative`（info，`non_authoritative: true`）；plan Rev 3、phase doc Rev 4、设计 Rev 3 的 binding 均为 `bound` |
| `kos_plan_check.py --assignment-diff --step S4 --supplement SUPP-1` | 提交后对 `a10cad9..<head>` 运行，结果在推送后追加于下文第 5 小节 |

### 4. 核验记录与原文落库（SUPP-1 第 6 项）

| 仓库文件 | 字节 | SHA-256（源 = 仓库文件，`cmp` 一致） | git blob |
|---|---|---|---|
| `docs/product-decisions/human-seen/2026-10-01-1210-S3-findings-disposition.md`（[H4]） | 4302 | `d7fe1d2ed51102fef015d0b8c305c2dc8cfafdb0087d47470a6ecb9f6a7b4288` | `1ead8d28bebc91e3d7631b38f1ef872e7ec6a10c` |
| `docs/reviews/KOS-WORKSPACE-001-R2-S3-verification-architecture.md` | 24949 | `adc5888fcd511427d7af57bd7701462c26d6e1d78d3beade8ceec52c86f50115` | `b889f3b2ccec0793fc79aa290ed7a689afa56ea0` |
| `docs/reviews/KOS-WORKSPACE-001-R2-S3-verification-quality.md` | 35125 | `6c4113deea7623a3dd23979266b273a68ea9e986a57cfdc8bddf521f8a96886a` | `24046ed84b78090db481b5dd09562a6bc0ea8e3c` |

review 索引、处置记录与本证据文件均为只追加（`cmp -n <base 字节数>` 与 `a10cad9` 上的文件一致）。

### 5. 条件状态（Architecture C-1..C-3；Quality S4-C-1..S4-C-9；[H4]“S4 条件”）

| 条件 | 状态 |
|---|---|
| S3 补记（R2S3-10；Arch C-1；S4-C-1） | 满足（Assignment History；原文 box `/workspace/kw001/s4-work/get/`） |
| RES-12 `pr_ref`（S4-C-2） | 满足：`d4b2b7f…` / `a10cad9…`，来源 `pulls/21`、activity `45103632867` 与 `45102952840`、branches GET |
| Arch C-2（R2S3-01 / 02 断言） | 满足（`ToolGuardTests`） |
| T3 reconcile（S4-C-4） | 报告已写（12:33，RES-1..RES-12，RES-12 平台创建时刻 11:35:21，+08:00）；**须在 2026-10-02 11:48:05 +08:00 前合并**——本 PR 阻塞，若届时未合并，以 `S-REC` 记录 PR 单独合并 |
| finding 处置，open = 0（Arch C-3；S4-C-5） | **未满足**：open 3（R2S3-05、R2S3-06、S3-Q-02），140 个 ID 中其余 137 个已处置 |
| RES-12 删除（S4-C-3；[H4] 第 3 条） | **未执行**：须在 C-2 / C-3 / C-5 满足之后；C-5 未满足 |
| `--registration` 按 token 判读、RES-13 第一个提交登记（S4-C-6） | 判读符合；RES-13 登记于本 PR 第一个推送提交（推送后以 `--registration --branch` 复核，结果追加于下文） |
| 范围（S4-C-7） | 满足（第 2 小节；未改 S3 交付文件） |
| 环境与同步（S4-C-8） | 满足：未安装、无 worktree；只同步 `current_phase` 与 Stage deps R2 行；S3-Q-07、S3-Q-08 ① 更正已追加 |
| 证据（S4-C-9） | 满足：完整测试日志、首行版本；引用的 GET 原文保存在 box `/workspace/kw001/s4-work/`（`get/`、`t3/`） |

### 6. 阻塞（Executor 停止）

[H4] 必做第 2 项（S3-Q-02 / R2S3-06，`scripts/kos_ledger_check.py:597–600`）与第 6 项（R2S3-05，`scripts/kos_ledger_check.py:726–735`）都要求修改 S3 交付文件
`scripts/kos_ledger_check.py`；该文件不在 phase doc §3.2 S4 行（及 S5–S9 各行）的文件列，[H4]“S4 条件”第 5 条又要求 S3 交付文件零差异。Executor 未改该文件，等待 Human 裁定
（选项 A / B / C 见 Assignment History S4 阻塞条目；选项 A 的修正草案在 box `/workspace/kw001/s4-work/draft-optionA-kos_ledger_check.patch`，未提交）。在裁定之前本 PR 不合并，RES-12 不删除。

### 7. 推送后（第一个推送提交 `dfcda6fc35327e9efe56e1012a47a6081935b1a1`；PR [#22](https://github.com/shchnk1103/kos-agent-kit/pull/22)）

| 项 | 结果 |
|---|---|
| `kos_plan_check.py --assignment-diff --step S4 --supplement SUPP-1 --allowlist tests/fixtures/kos_plan_r2_allowlist.json --base a10cad9 --head dfcda6f --accept-proposed …` | exit 0；只有 3 条 `proposed_version_non_authoritative`（info）。不带 `--supplement SUPP-1` 时 exit 1（`current_phase`、Stage deps R2 行、`docs/reviews/` 与 `human-seen/` 新文件只由 SUPP-1 放行）——符合预期 |
| `kos_ledger_check.py --registration --branch kos-workspace-001/r2-s4-plan-check` | exit 1；`registered_in_first_commit: true`；唯一 token RES-2 @ `d68d1d6` `registration_rewritten`（按 token 判读：符合） |
| RES-13 平台创建 | 2026-10-01 12:43:05 +08:00，activity `branch_creation` `45107056262`；行 `created_at` 在本 PR 内更正为该时刻（`platform_event`，R2S3-07） |
| check（`dfcda6f`） | GitGuardian `110225072193` success；`tests` run `36817307087`（pull_request）：`tests (3.10)` `110225072855`、`tests (3.12)` `110225073109` success，各 `Ran 169 tests` |
| check（`f1cc1c0`） | GitGuardian `110225925662` success；`tests` run `36817586876`：`tests (3.12)` `110225919187` success，`tests (3.10)` `110225919376` **failure**（`AssignmentDiffTests` 的 `tearDown` 删除临时仓库时 `ENOTEMPTY: .git`，断言本身通过）；由下一提交修正测试清理（见 Assignment History 13:01 条目） |
| `tests/test_kos_plan_check.py`（修正后） | 51665 字节，SHA-256 `4da098a9e5fbf3ecda0b486030fe8d6cad97b230844bb9488397ed4d2d890d00`（取代第 1 小节的值）；本地 `bash tests/run.sh` 3.10 / 3.12 / 3.13 均 `Ran 169 tests`，`OK` |

### 8. 选项 A（Human 2026-10-01 13:55 +08:00；`AUTH-KOS-WORKSPACE-001-R2-S4-LEDGER-FIX`）

- 授权：Human 确认原文 [`human-seen/2026-10-01-1310-S4-ledger-fix-AUTH.md`](../product-decisions/human-seen/2026-10-01-1310-S4-ledger-fix-AUTH.md)（sha256
  `807d3af87769caae504d5a79a8d4df5ec1a6f5a69025b393e967fab3035ff482`；经编排方转述，回复逐字原文未转给 Executor）→ Decision
  [`PD-KOS-WORKSPACE-001-R2-S4-LEDGER-FIX`](../product-decisions/KOS-WORKSPACE-001-R2-S4-ledger-fix.md) 与 AUTH
  [`AUTH-KOS-WORKSPACE-001-R2-S4-LEDGER-FIX`](../authorizations/KOS-WORKSPACE-001-R2-S4-ledger-fix.md)。A-01 链与字段见 Assignment History 13:55 条目；顶层 `authorization_refs` 不改。第 6 小节的阻塞由此解除。
- 修复与测试（详见 Assignment History 14:05 条目）：

| 文件 | 字节 | SHA-256 | 改动 |
|---|---|---|---|
| `scripts/kos_ledger_check.py` | 46025 | `75f891bb099b99581d0edd9aa06ccd5c1cd52e6754c012a070cc2dfb8aacaa01` | +7 / −3：`ledger_rows_at` fail closed（`git ls-tree` 证明缺失才返回空，否则 `None` → `record_unreadable` exit 2）；`branch()` / `branch_rules()` `quote(branch, safe='/')` |
| `tests/test_kos_ledger_check.py` | 55168 | `4d2f2b8b1403e4e91e82a83b732c413f632c50599c521656b3f50cca10c6c4b2` | 只追加 `LedgerFixS4Tests`（2 个测试）；`a10cad9` 版本为字节前缀 |
| `scripts/kos_plan_check.py` | 36750 | `9456c235f3400f3cdbbb72a2d0882d71b16ce020bb222a6aa2d9cbfd90163d68` | +10：allowlist `steps.<S>.authorized_paths`（取代第 1 小节的值） |
| `tests/test_kos_plan_check.py` | 54521 | `6f0535352aa84429e445d620a58097861aa62bdcd6025a8d788ecb010ed402cf` | 镜像断言 + `test_paths_added_by_a_separate_authorization`（取代第 7 小节的值） |
| `tests/fixtures/kos_plan_r2_allowlist.json` | 8675 | `b20596c61daed17ce324bc635307254149310a9afab9c677ffab81a5fb8e323c` | S4 `authorized_paths`（注 AUTH id）；supplement `AUTH-KOS-WORKSPACE-001-R2-S4-LEDGER-FIX`（三份新记录文件） |

- 变异（Python 3.12，`/workspace/kw001/s4-work/mut_ledgerfix.log`）：M1（失败一律返回空）、M2（`branch()` 不编码）、M3（`branch_rules()` 不编码）均被杀死。
- 本地 `bash tests/run.sh -v`：3.10.21 / 3.12.14 / 3.13.5 均 `Ran 172 tests`，`OK`。托管 CI 仅 3.10 / 3.12，3.13 为本地覆盖（披露）。
- 第三个推送提交 `57fa0a5` 的 check：GitGuardian `110226908486`；`tests` run `36817892635`（`110226850614` 3.10、`110226850440` 3.12），均 success。
- dogfood `kos-ledger-check --registration`（修复后）：exit 1，唯一非 info token 为 RES-2 @ `d68d1d6` `registration_rewritten`（决策一 (a) 判读：符合），无 `record_unreadable`。
- 残余（披露）：路径在所有被检查提交上都不存在时仍为 0 行、exit 0（S7 承接项“`--registration` 少报的根因处理”）。
- §7.4 第 9 项人工核对：处置记录“§6 追加 7”18 项 + 既有 122 个 ID，处置后 open **0**（R2S3-05、R2S3-06、S3-Q-02 由“§6 追加 8”标 resolved）。第 5 小节表中 Arch C-3 / S4-C-5 自此满足；
  “范围（S4-C-7）”一行改按新 AUTH 判读（S3 交付文件只有上表两项按 AUTH scope 改动，其余 S3 交付文件零差异）。`--assignment-diff` 辅助输出与人工核对的对照、RES-12 删除与合并见下文追加。

### 9. §7.4 第 8 项：RES-12 删除（经 `AUTH-KOS-WORKSPACE-001-R2-BRANCH-DELETE`；写回提交追加）

- **时点：** 本 PR 第四个推送提交 `7300f248c7c2d28417d51c3c35dab6161d30a720` 全部 check success 之后（GitGuardian `110243112872`；`tests` run `36823226008`：`tests (3.10)` `110243123473`、
  `tests (3.12)` `110243123259`，各 `Ran 172 tests`），§7.4 第 9 项 open 0，本 PR 合并之前；会话 14:10:00–14:10:11。
- **`--assignment-diff` 辅助输出与人工核对对照（`a10cad9..7300f24`）：** `--step S4 --supplement SUPP-1 --supplement AUTH-KOS-WORKSPACE-001-R2-S4-LEDGER-FIX` exit 0（只有 3 条 info
  `proposed_version_non_authoritative`）；只带 SUPP-1 时 exit 1，只报新 Decision 与新 AUTH 两个文件 `path_outside_allowlist`（它们只由新 AUTH 原文第 3 节放行）；不带 supplement 时 exit 1（另报
  `current_phase`、Stage deps、`docs/reviews/` 与 `human-seen/`）。人工核对：改动路径 = S4 文件列 + 新 AUTH 的两路径 + W + SUPP-1 第 5、6 项 + 新 AUTH 第 3 节三份新文件，无其他路径——**一致**。
- **谓词 1–6：** 全部成立（逐项观察值见 Assignment History 14:10:04 receipt）；辅助 `--branch-delete-check RES-12`（14:09:46）exit 0，与人工核对一致。
- **删除：** 14:10:03–14:10:04 `git push origin --delete refs/heads/kos-workspace-001/r2-s3-ledger-check`，退出码 0。
- **删除后：** 分支 GET 404（14:10:05）、`git ls-remote` 空、PR #21 `head_ref_deleted`（14:10:05）；activity `branch_deletion` `45112667265`（14:10:04 +08:00），`before`
  `d4b2b7f8c879bdbdc8978bb5f9dc550ed5226d3c` = PR #21 head（N-2：不早于删除开始时刻的最早一条）。
- **写回：** RES-12 `released`（`method: receipt`）；删除后 reconcile（14:11:20）RES-1..RES-13 `drift: none`。T2 期限 2026-10-02 14:10:04 +08:00。AUTH 保持 `unconsumed`。

## S5：kos-cleanup（2026-10-01；分支 `kos-workspace-001/r2-s5-cleanup`，基准 `1b8aa1ce7e90777efed789f5c0f0a4aa01474161`）

`Executor-recorded`。授权：`AUTH-KOS-WORKSPACE-001-R2`（scope：S5 文件列与 W）+ `PD-KOS-WORKSPACE-001-PHASE-R2` SUPP-1 第 5、6 项；Human 2026-10-01 14:54 +08:00 逐字确认的
S4 findings 处置原文 [H5]（`human-seen/2026-10-01-1442-S4-findings-disposition.md`，sha256 `885c35dddb2d5a39df2a8e99abd81c8b84b6bb0b9a9f8c43cb5871f4955d92a6`；回复原话见 Assignment History
14:54 条目）；merge 条款 `#M-S1..S9`；RES-13 删除经 `AUTH-KOS-WORKSPACE-001-R2-BRANCH-DELETE`。本步未安装任何工具或运行时，未建 worktree，未用 `git add -A`（逐个路径暂存）。

### 1. 交付文件（S5 文件列）

| 文件 | 字节 | SHA-256 |
|---|---|---|
| `scripts/kos_cleanup.py`（新增） | 49617 | `ee9a35118f56b575e6385deeed6754e5190b48c3f277b9fa2f310dfd502aec79` |
| `scripts/kos_workspace.py`（只追加，+30 行，0 行删除） | 109361 | `659d919d8ecf13b00abc3ddfd21e9fabe349e04320101221833b27b8afa1f2ec` |
| `tests/test_kos_cleanup.py`（新增） | 49623 | `a20d068ce1b225ac300b69c5147dfb0734fb2139d9b5deb2f181e6a386896d3e` |
| `tests/fixtures/kos_cleanup_world.json`（新增） | 10813 | `45041a0f0986646778bad52ed1f696e8e3e81112b378645b4dfdb9b2f9937faf` |
| `tests/fixtures/kos_workspace_vrows.json`（追加 `S5` 列表） | 751 | `440f62d703837a6959a4a36140af6af1ed7b64f2edd5b8aad79f6006e129e090` |

另：W（Assignment、本证据文件）；SUPP-1 第 6 项所列记录（两份 S4 核验报告原字节、review 索引追加、处置记录“§6 追加 9”、[H5] 原文落库）；`docs/authorizations/KOS-WORKSPACE-001-R2-S4-ledger-fix.md`
标 `consumed`（不在 S5 文件列、W 与 SUPP-1 内；依据 1310 原文第 3 节与 [H5] 第 2、4 节，见第 4 小节）。

### 2. 命令与结果（§6.2）

| # | 命令 | 结果 |
|---|---|---|
| §6.2-1 | `bash tests/run.sh`（`python3` 经 `PATH=/tmp/py3.10|3.12|3.13` 选择；日志首行 `python3 --version`） | Python 3.10.21 / 3.12.14 / 3.13.5 均 exit 0；`Ran 199 tests`，`OK`（S4 为 172；S5 新增 27）；完整日志 box `/workspace/kw001/s5-work/tests-<v>.log` |
| V 行 | V-L01-3、4、5、6、8、9、10、11、12、13、14、15、16、20；V-X-1 | 各由 `tests/test_kos_cleanup.py` 的测试方法 docstring 引用；`kos_workspace_vrows.json` 追加的 `S5` 列表 14 个 ID 均被引用（V-COV-1）；V-X-1 已在 S2 列表，不重复登记 |
| `--apply` 范围（S5-C-9） | 测试中 `--apply` 的全部执行 | 只在 `tempfile` 临时目录中的 fixture 世界里（git 仓库 + 本地 bare `origin`）；fake 探针注入挂载、时钟与打开文件；linked worktree 路径用 fake git runner（不运行 `git worktree add`） |
| 变异（S4-Q-10） | `/workspace/kw001/s5-work/mutate.py`：`git ls-files -co --exclude-standard` 复制到临时目录，逐个替换后跑 `tests.test_kos_cleanup`（3.13.5） | 17 个变异全部被杀死（`mutation.log`）；clone 内文件未改 |
| §6.2-5 | `git diff --quiet d68d1d6da54c25878b719431c0b487104769337a -- core/ schemas/kos-record-v1.schema.json schemas/project-profile-v2.schema.json scripts/kos_validate.py scripts/validate-kos.sh scripts/validate_release_evidence.py VERSION` | exit 0 |
| S5-C-8 / [H5] 第 4 节 | `git diff --quiet 1b8aa1c -- scripts/kos_ledger_check.py tests/test_kos_ledger_check.py tests/fixtures/kos_ledger_*.json`；`… -- scripts/kos_plan_check.py tests/test_kos_plan_check.py tests/fixtures/kos_plan_*.json`；`… -- schemas/ tests/test_kos_workspace_schemas.py tests/test_kos_vrow_coverage.py tests/fixtures/kos_workspace_cases.json`；`kos_workspace.py` 的 `-` 行数 | 均 exit 0（S3 / S4 交付文件、S2 schema 与测试零差异）；`kos_workspace.py` 删除 0 行，`1b8aa1c` 版本是其字节前缀 |
| `tests.yml` | `grep uses: .github/workflows/tests.yml` | 仍按 SHA 固定（`actions/checkout@3d3c42e5…`、`actions/setup-python@5fda3b95…`），文件未改 |
| §6.2-6 | `git diff --check 1b8aa1c`；相对链接扫描（改动与新增的 `.md`） | 无输出；`broken= 0` |
| 只追加 | review 索引、处置记录、本证据文件、`kos_workspace.py` 对 `1b8aa1c` 的字节前缀；Assignment `## History` 为前缀扩展 | 全部 `prefix-ok`；Assignment 改动的节为 `## Current Status`、`## Resource Ledger`、`## Stage dependencies`（R2 行）、`## History`（追加），envelope 为 `current_phase`、`updated_at`、`extensions.kos.resource-ledger` |
| scratch-root validator | `/workspace/kw001/s3-work/scratch.sh`（`--as-of 2026-10-01T15:30:00+08:00`，不早于 `updated_at` 15:30:00） | `kos_validate` exit 0，`structural_result: pass`，仅 `KOS2006`；`validate-kos.sh` exit 1，仅模板固有 H-01 与 `KOS2006`（同 S0b–S4） |

### 3. dogfood（辅助，非证据）

| 命令 | 结果 |
|---|---|
| `kos_cleanup.py KOS-WORKSPACE-001 --task-root /workspace/kw001 --records-root …（3 个）--git-dir . --accept-proposed`（dry-run） | exit 1，`non_authoritative: true`；RES-1 `release-failed` / `virtual_or_foreign_mount`（`/workspace` 为 overlay）；RES-13、RES-14 `skipped` / `remote_branch_delete`；task root 下 13 项未登记内容 `orphan_reported`；`default_branch_commit` `1b8aa1c…`（本地 `refs/remotes/origin/main`，未 fetch）；dry-run 只读：15:25 复跑时，运行前后 `/workspace/kw001`（除 `s5-work` 与 `.git`）的 `(path, size, mtime, mode)` 列表加 `git status --porcelain` 的 sha256 相同（`fd0c4948…`） |
| 同上，不带 `--accept-proposed` | exit 2，`extension_version_unsupported`（本 Assignment 记录为 `"1.0-proposed"`，不迁移） |

### 4. 记录与条件（Architecture S4 C-1..C-5；Quality S5-C-1..S5-C-10；[H5] 第 2、4 节）

| 条件 | 状态 |
|---|---|
| S4 check / run 补记、squash、push run（R2S4-10；S5-C-1） | 满足：Assignment History 15:16 条目（表列 5 个 PR 提交的 run / job / GitGuardian 与 `main` push run `36823928363`） |
| RES-13 `pr_ref`（非循环来源） | 满足：`head_sha` `5a74d66…`、`merge_commit` `1b8aa1c…`；来源 pulls/22、activity `45107056262` / `45113041721`、分支 GET（GET 原文 box `/workspace/kw001/s5-work/res13/`） |
| `AUTH-KOS-WORKSPACE-001-R2-S4-LEDGER-FIX` 标 `consumed`（S5-C-5） | 满足：`status` / `consumption_state` `consumed`，Current Status 表同步，追加消费说明（引用 PR #22 / `1b8aa1c`） |
| `current_phase` 同步 | 满足（SUPP-1 第 5 项；Stage deps R2 行与 Current Status 同步） |
| L346 / L472 更正（S4-Q-05） | 满足：Current Status “Material non-claims”行已按事实改写；本文件 L472 的更正见下文第 5 小节（追加，原行不改） |
| carried 项承接（S5-C-6；D-E、D-F） | 满足：S3-Q-02 剩余盲点、R2S4-01、S3-Q-04、S3-Q-06、S4-Q-04、R2S4-04..09（R2S4-04 为 accept（Human，D-C）+ carried 部分）及 S4-Q-02、S4-Q-07 均标 carried（S7），见处置记录“§6 追加 9” |
| D-A 偏差、D-B 结论、D-D 留痕（S5-C-7；C-2、C-3） | 满足：Assignment History 14:54 条目（Human 回复原话逐字记载；D-A 偏差标明；D-B (i)–(iii)） |
| D-C 知悉（C-4） | 满足：Human 按 [H5] D-C 默认建议接受，写入处置记录 |
| open 计数（C-5；S5-C-6） | 满足：140 + 21 = 161 个 ID，open 0 |
| tool guard 纳入 `kos_cleanup.py` | 满足：`tests/test_kos_cleanup.py::ToolGuardTests.test_kos_cleanup_tool_guard` |
| 环境检查含已安装包清单（D-B (iii)） | 满足：每次检查列出 3 个解释器的 `pip list --user`、`~/.local` site-packages 与 bin 的 mtime、S4 合并后新的 dist-info / 非 `.pyc` 文件（无）、uv / pipx；第一次清单生成了字节码缓存（已披露于 Assignment History S5 条目） |
| `--registration` 判读、`rows_on_default`（S5-C-10） | 推送后追加（下文） |
| `--assignment-diff --step S5 --supplement SUPP-1` 与人工核对（S5-C-8；S4-Q-04 两个盲点） | 推送前在本地提交上运行，结果追加于下文 |
| RES-13 删除、T3（S5-C-3、S5-C-4） | 第一个推送提交全绿后执行，结果追加于下文 |

### 5. 对上文 S4 节的更正（S4-Q-05；追加，原行不改）

- 上文 S4 第 5 小节“范围（S4-C-7）”一行（L472）写“满足（第 2 小节；未改 S3 交付文件）”，自选项 A 起已不成立：S4 依 `AUTH-KOS-WORKSPACE-001-R2-S4-LEDGER-FIX` 改了 S3 交付文件
  `scripts/kos_ledger_check.py`（两处限定修复）与 `tests/test_kos_ledger_check.py`（只追加测试），其余 S3 交付文件未改；范围判读以上文第 8 小节与 L515 为准。

### 6. 推送后（第一个推送提交 `d7f106c3b658fca1508c055e5c241ae87da15894`；PR [#23](https://github.com/shchnk1103/kos-agent-kit/pull/23)）

| 项 | 结果 |
|---|---|
| check | GitGuardian `110266854895` success；`tests` run `36830851445`：`tests (3.10)` `110266859807`、`tests (3.12)` `110266859502`，各 `Ran 199 tests`，`OK` |
| RES-14 T0 | activity `branch_creation` `45118657625`（15:31:20 +08:00）；台账行改为 `platform_event` 15:31:20 |
| `--assignment-diff --step S5 --supplement SUPP-1`（`1b8aa1c..d7f106c`；不带 S4 supplement；S5-C-8） | exit 1；只报 `docs/authorizations/KOS-WORKSPACE-001-R2-S4-ledger-fix.md` `path_outside_allowlist`（另 3 条 info）。人工核对得到同一路径集合（该 AUTH 文件由 1310 原文第 3 节与 [H5] 第 2、4 节放行）；S4-Q-04 两个盲点（supplement 的步范围；`new_file_prefixes` 只放行状态 A）逐项人工核对无例外——**一致**，未停止 |
| `--registration --branch kos-workspace-001/r2-s5-cleanup`（`--git-dir` = clone 顶层；S5-C-10） | exit 1；`registered_in_first_commit: true`；`rows_on_default` 13（非空）；唯一非 info token RES-2 @ `d68d1d6` `registration_rewritten`（按 token 判读：符合） |
| scratch-root validator（`--as-of 2026-10-01T15:30:00+08:00`） | `kos_validate` exit 0，仅 `KOS2006`；`validate-kos.sh` exit 1，仅模板固有 H-01 与 `KOS2006` |

### 7. §7.4 第 8 项：RES-13 删除（经 `AUTH-KOS-WORKSPACE-001-R2-BRANCH-DELETE`；写回提交追加）

- **时点：** `d7f106c` 全部 check success 之后；§7.4 open 0（161 个 ID）；本 PR 合并之前；会话 15:33:31–15:33:42。
- **谓词 1–6：** 全部成立（逐项观察值见 Assignment History 15:33:35 receipt）；辅助 `--branch-delete-check RES-13`（15:33:23）exit 0，与人工核对一致。
- **删除：** 15:33:34–15:33:35 `git push origin --delete refs/heads/kos-workspace-001/r2-s4-plan-check`，退出码 0；未用 REST，无 force 类参数。
- **删除后：** 分支 GET 404（15:33:36）、`git ls-remote` 空、PR #22 `head_ref_deleted` `32231164367`（15:33:36）；activity `branch_deletion` `45118833144`（15:33:35 +08:00），`before`
  `5a74d669821ba3941a251d73c4a8ba9721cde0f5` = PR #22 head = Human 要求的 `5a74d66`（N-2）。辅助 `--activity --deleted-at`：`activity_check` `verified`。
- **写回：** RES-13 `released`（`method: receipt`）；写回后 T3 reconcile（15:35:25）RES-1..RES-14 `drift: none`，无未登记资源。T2 期限 2026-10-02 15:33:35 +08:00；T3 期限 2026-10-02 14:16:43 +08:00，均随本 PR 合并满足。AUTH 保持 `unconsumed`。

## REC-1：PR #23 合并后 T3 逾期的 T5 处置（record-only；2026-10-02；分支 `kos-workspace-001/r2-rec-1-t3-s5-overdue`，基准 `bc429c4e668ccf0caa24157044635e1ab63f7338`）

`Executor-recorded`。授权：`AUTH-KOS-WORKSPACE-001-R2` scope 的 W（record-only 写回 PR 只改 W；phase doc §3.1、§4.3 T2 / T3 / T5）；Human 2026-10-02 22:02 +08:00 逐字确认的 T5 破限处置 [H6]；
merge 由 [H6] F-4 为本 PR 一次性恢复的 M-REC 授权。本 PR 不新增文件，[H6] 全文与 Human 回复原话按 F-3 逐字写入本节。本步未安装任何工具或运行时，未建 worktree，未用 `git add -A`。

### 1. [H6] 处置原文（逐字）

源文件 box `/workspace/kw001/human-seen/2026-10-02-2205-T5-S5-reconcile-overdue.md`，3869 字节，sha256 `aa48030ddab652a32d08c60b26d3c6a00a3af29106c42ffa7db66ce5c397d366`。下方围栏内（不含两条围栏行）的字节与源文件逐字节相同（提取后重算 sha256 一致）。

````text
# KOS-WORKSPACE-001 R2：S5 合并后 T3 reconcile 逾期的 T5 破限处置（供 Human 逐字确认）

**确认方式：** 回复中逐字写出“确认 T5 破限处置 `2026-10-02-2205-T5-S5-reconcile-overdue.md`，sha256 `<本文件完整 sha256>`”。确认时间以聊天时间戳为准，记为 +08:00。任一项要改，直接写出修改后的原文，另出新版本重算 sha256。

---

## 1. 事实
- S5 的 PR #23 于 2026-10-01 15:39:30 +08:00 squash-merge 进 main（`bc429c4e668ccf0caa24157044635e1ab63f7338`）。
- phase doc §4.3 T3：每次任务相关 PR 合并后 24 小时内执行 reconcile。PR #23 的 T3 期限是 **2026-10-02 15:39:30 +08:00**。
- 最近一次 reconcile 在 2026-10-01 15:35:25 +08:00，发生在 PR #23 合并**之前**，随 PR #23 落库，不能算合并后的 reconcile。合并后再没有执行过 reconcile。
- 2026-10-02 约 21:55 +08:00，Orchestrator 在开始 S6 前核对时限时发现逾期，逾期约 6 小时 16 分。
- 当前状态：main 仍为 `bc429c4`；远端 `kos-workspace-001/*` 下只有 RES-14（`kos-workspace-001/r2-s5-cleanup` @ `3db47c2`）；没有打开的 PR。
- T2 没有违反：RES-13 于 2026-10-01 15:33:35 删除，写回随 PR #23 在 15:39:30 合并，未超过 24 小时；RES-14 尚未删除，T2 未起算。
- **原因：** S5 处置在 2026-10-01 16:15 发给 Human，Human 于 2026-10-02 21:54 确认。等待期间，Orchestrator 没有主动开 record-only PR 来保住 T3。这是 Orchestrator 的疏漏，不是 Executor 或 reviewer 的问题。

## 2. 按 T5 已经发生的后果
- D-2 的全部 merge 条款（M-S0b、M-S1..S9、M-REC）自 2026-10-02 15:39:30 +08:00 起暂停，交 Human 处置。
- 在恢复之前，Executor 不合并任何 PR，也不删除任何分支（RES-14 删除绑定在 merge 条款上）。

## 3. 拟请你确认的处置
- **F-1（登记违反）：** Executor 在 Assignment History 追加一条“24h 规则违反”记录，内容是：行（T3 / PR #23 / `bc429c4`）、应完成时刻 2026-10-02 15:39:30 +08:00、实际 reconcile 时刻（以第 F-2 项执行时刻为准）、原因（第 1 节）。按 M-03 把残余项登记为 open，在 F-3 的 record-only PR 合并时处置为 resolved。
- **F-2（补做 reconcile）：** Executor 立即对 main `bc429c4` 做只读 reconcile，覆盖 RES-1..14，结果写入 R2 evidence record。发现漂移或台账外资源就停下报 Human。
- **F-3（record-only 写回 PR）：**
  - 开分支 `kos-workspace-001/r2-rec-1-t3-s5-overdue`，登记为 RES-15。
  - PR 内容只限 R2 AUTH scope 中 W 允许的部分：F-1 的违反记录、F-2 的 reconcile 报告，以及本文件全文和 Human 对本文件的原话。后两项逐字写入 append-only 的 R2 evidence record。本 PR 不新增其他文件，因为新增文件不在 W 内，需要另立 Decision 和 AUTH。
  - S5 处置 1615、Human 2026-10-02 21:54 的原话和两份 S5 报告仍随 S6 PR 落库，不放进本 PR。
- **F-4（一次性恢复 M-REC）：** 仅为 F-3 这一个 PR 恢复 M-REC 条款：CI 全绿且 §7.4 第 9 项 open 计数为 0 后 squash-merge，**合并时保留 RES-15**，由 S6 PR 按 T1 删除。
- **F-5（恢复 S1..S9 条款）：** F-3 合并后，M-S1..S9 条款随即恢复，S6 按 1615 处置与 Human 2026-10-02 21:54 的确认开始。S6 PR 按 T1 先后删除：
  - RES-14：核对 activity `before=3db47c2e320119e6a0402f22244d2fc93f61941b`；
  - RES-15：核对 `before` 等于 F-3 PR 的最终 head。
  - 两项都在 24 小时内写回。
  - F-3 PR 合并后的 T3 期限照常起算（合并后 24 小时）。
- **F-6（防止再次逾期）：** 今后只要合并后的 T3，或删除后的 T2 写回，在 Human 确认前可能超时，Orchestrator 就在期限前至少 4 小时主动开 record-only PR 保住期限，不再等下一步。
````

### 2. Human 回复原话（逐字；2026-10-02 22:02 +08:00，聊天时间戳；经编排方转给 Executor）

````text
确认 T5 破限处置 `2026-10-02-2205-T5-S5-reconcile-overdue.md`，sha256 `aa48030ddab652a32d08c60b26d3c6a00a3af29106c42ffa7db66ce5c397d366`。按 F-1 至 F-6 执行；分支处理：record-only PR 合并时保留 RES-15，S6 PR 按 T1 用 git push origin --delete 依次删除 RES-14（核对 before=3db47c2）和 RES-15（核对 before=F-3 最终 head）。
````

### 3. F-2 reconcile 报告（只读；`main` `bc429c4…`）

- **命令：** `PATH=/tmp/py3.12:$PATH python3 -B scripts/kos_ledger_check.py --reconcile --accept-proposed --records-root docs/assignments --git-dir . --discover-remote origin --discover-prefix kos-workspace-001/ KOS-WORKSPACE-001`
  （clone 在 `main` `bc429c4e668ccf0caa24157044635e1ab63f7338`，工作树干净；日志首行 `Python 3.12.14`）。
- **时刻：** 2026-10-02 22:04:45–22:04:55 +08:00（`as_of` 原值 14:04:45Z，`observed_at` 原值 14:04:55Z）；exit 0。
- **结果：** RES-1..RES-14 均 `drift: none`，无 `unregistered` 行；诊断只有 3 条 info `proposed_version_non_authoritative`。`git ls-remote origin 'refs/heads/*'`：`main` @ `bc429c4…`、
  `kos-workspace-001/r2-s5-cleanup`（RES-14）@ `3db47c2e320119e6a0402f22244d2fc93f61941b`；无打开的 PR。无漂移、无台账外资源。

| RES | recorded_state | observed | drift | locator |
|---|---|---|---|---|
| RES-1 | live | present | none | `/workspace/kw001/kos-agent-kit` |
| RES-2 | released | absent | none | `origin:docs/kos-workspace-001-design` |
| RES-3 | released | absent | none | `origin:docs/kos-workspace-001-reviewers` |
| RES-4 | released | absent | none | `origin:docs/kos-workspace-001-r1-reviews` |
| RES-5 | released | absent | none | `origin:docs/kos-workspace-001-r1-revision` |
| RES-6 | released | absent | none | `origin:docs/kos-workspace-001-r1-record-correction` |
| RES-7 | released | absent | none | `origin:docs/kos-workspace-001-r1-closeout` |
| RES-8 | released | absent | none | `origin:docs/kos-workspace-001-r1-writeback` |
| RES-9 | released | absent | none | `origin:kos-workspace-001/r2-s0b-approval` |
| RES-10 | released | absent | none | `origin:kos-workspace-001/r2-s1-ci-pins` |
| RES-11 | released | absent | none | `origin:kos-workspace-001/r2-s2-schemas-lib` |
| RES-12 | released | absent | none | `origin:kos-workspace-001/r2-s3-ledger-check` |
| RES-13 | released | absent | none | `origin:kos-workspace-001/r2-s4-plan-check` |
| RES-14 | live | present | none | `origin:kos-workspace-001/r2-s5-cleanup` |

工具原始输出（stdout，6780 字节，sha256 `acdce75a9828c89b7232213aaf3be05987e89f2ab63ea8c7360eb87d29cfea05`；box `/workspace/kw001/rec1-work/reconcile.json`），逐字：

````json
{
  "as_of": "2026-10-02T14:04:45.941405+00:00",
  "assignment_id": "KOS-WORKSPACE-001",
  "reconcile_report": {
    "assignment_id": "KOS-WORKSPACE-001",
    "non_authoritative": true,
    "observed_at": "2026-10-02T14:04:55.028292+00:00",
    "report_type": "reconcile_report",
    "rows": [
      {
        "drift": "none",
        "locator": "/workspace/kw001/kos-agent-kit",
        "method": "git ls-remote / os.lstat (read-only)",
        "observed": "present",
        "observed_at": "2026-10-02T14:04:55.028292+00:00",
        "observer": "kos-ledger-check @ grok-bot-vm-405893368",
        "recorded_state": "live",
        "res_id": "RES-1",
        "tokens": []
      },
      {
        "drift": "none",
        "locator": "origin:docs/kos-workspace-001-design",
        "method": "git ls-remote / os.lstat (read-only)",
        "observed": "absent",
        "observed_at": "2026-10-02T14:04:55.028292+00:00",
        "observer": "kos-ledger-check @ grok-bot-vm-405893368",
        "recorded_state": "released",
        "res_id": "RES-2",
        "tokens": []
      },
      {
        "drift": "none",
        "locator": "origin:docs/kos-workspace-001-reviewers",
        "method": "git ls-remote / os.lstat (read-only)",
        "observed": "absent",
        "observed_at": "2026-10-02T14:04:55.028292+00:00",
        "observer": "kos-ledger-check @ grok-bot-vm-405893368",
        "recorded_state": "released",
        "res_id": "RES-3",
        "tokens": []
      },
      {
        "drift": "none",
        "locator": "origin:docs/kos-workspace-001-r1-reviews",
        "method": "git ls-remote / os.lstat (read-only)",
        "observed": "absent",
        "observed_at": "2026-10-02T14:04:55.028292+00:00",
        "observer": "kos-ledger-check @ grok-bot-vm-405893368",
        "recorded_state": "released",
        "res_id": "RES-4",
        "tokens": []
      },
      {
        "drift": "none",
        "locator": "origin:docs/kos-workspace-001-r1-revision",
        "method": "git ls-remote / os.lstat (read-only)",
        "observed": "absent",
        "observed_at": "2026-10-02T14:04:55.028292+00:00",
        "observer": "kos-ledger-check @ grok-bot-vm-405893368",
        "recorded_state": "released",
        "res_id": "RES-5",
        "tokens": []
      },
      {
        "drift": "none",
        "locator": "origin:docs/kos-workspace-001-r1-record-correction",
        "method": "git ls-remote / os.lstat (read-only)",
        "observed": "absent",
        "observed_at": "2026-10-02T14:04:55.028292+00:00",
        "observer": "kos-ledger-check @ grok-bot-vm-405893368",
        "recorded_state": "released",
        "res_id": "RES-6",
        "tokens": []
      },
      {
        "drift": "none",
        "locator": "origin:docs/kos-workspace-001-r1-closeout",
        "method": "git ls-remote / os.lstat (read-only)",
        "observed": "absent",
        "observed_at": "2026-10-02T14:04:55.028292+00:00",
        "observer": "kos-ledger-check @ grok-bot-vm-405893368",
        "recorded_state": "released",
        "res_id": "RES-7",
        "tokens": []
      },
      {
        "drift": "none",
        "locator": "origin:docs/kos-workspace-001-r1-writeback",
        "method": "git ls-remote / os.lstat (read-only)",
        "observed": "absent",
        "observed_at": "2026-10-02T14:04:55.028292+00:00",
        "observer": "kos-ledger-check @ grok-bot-vm-405893368",
        "recorded_state": "released",
        "res_id": "RES-8",
        "tokens": []
      },
      {
        "drift": "none",
        "locator": "origin:kos-workspace-001/r2-s0b-approval",
        "method": "git ls-remote / os.lstat (read-only)",
        "observed": "absent",
        "observed_at": "2026-10-02T14:04:55.028292+00:00",
        "observer": "kos-ledger-check @ grok-bot-vm-405893368",
        "recorded_state": "released",
        "res_id": "RES-9",
        "tokens": []
      },
      {
        "drift": "none",
        "locator": "origin:kos-workspace-001/r2-s1-ci-pins",
        "method": "git ls-remote / os.lstat (read-only)",
        "observed": "absent",
        "observed_at": "2026-10-02T14:04:55.028292+00:00",
        "observer": "kos-ledger-check @ grok-bot-vm-405893368",
        "recorded_state": "released",
        "res_id": "RES-10",
        "tokens": []
      },
      {
        "drift": "none",
        "locator": "origin:kos-workspace-001/r2-s2-schemas-lib",
        "method": "git ls-remote / os.lstat (read-only)",
        "observed": "absent",
        "observed_at": "2026-10-02T14:04:55.028292+00:00",
        "observer": "kos-ledger-check @ grok-bot-vm-405893368",
        "recorded_state": "released",
        "res_id": "RES-11",
        "tokens": []
      },
      {
        "drift": "none",
        "locator": "origin:kos-workspace-001/r2-s3-ledger-check",
        "method": "git ls-remote / os.lstat (read-only)",
        "observed": "absent",
        "observed_at": "2026-10-02T14:04:55.028292+00:00",
        "observer": "kos-ledger-check @ grok-bot-vm-405893368",
        "recorded_state": "released",
        "res_id": "RES-12",
        "tokens": []
      },
      {
        "drift": "none",
        "locator": "origin:kos-workspace-001/r2-s4-plan-check",
        "method": "git ls-remote / os.lstat (read-only)",
        "observed": "absent",
        "observed_at": "2026-10-02T14:04:55.028292+00:00",
        "observer": "kos-ledger-check @ grok-bot-vm-405893368",
        "recorded_state": "released",
        "res_id": "RES-13",
        "tokens": []
      },
      {
        "drift": "none",
        "locator": "origin:kos-workspace-001/r2-s5-cleanup",
        "method": "git ls-remote / os.lstat (read-only)",
        "observed": "present",
        "observed_at": "2026-10-02T14:04:55.028292+00:00",
        "observer": "kos-ledger-check @ grok-bot-vm-405893368",
        "recorded_state": "live",
        "res_id": "RES-14",
        "tokens": []
      }
    ]
  },
  "tool_result": {
    "diagnostics": [
      {
        "code": "KOS3418",
        "message": "",
        "path": "$assignment.extensions['kos.environment-reservation'].version",
        "res_id": null,
        "token": "proposed_version_non_authoritative"
      },
      {
        "code": "KOS3418",
        "message": "",
        "path": "$assignment.extensions['kos.planning'].version",
        "res_id": null,
        "token": "proposed_version_non_authoritative"
      },
      {
        "code": "KOS3418",
        "message": "",
        "path": "$assignment.extensions['kos.resource-ledger'].version",
        "res_id": null,
        "token": "proposed_version_non_authoritative"
      }
    ],
    "exit_code": 0,
    "mode": "reconcile",
    "non_authoritative": true,
    "report_type": "tool_result",
    "tool": "kos-ledger-check"
  }
}
````

- **辅助（非证据）：** `kos-ledger-check --timeliness --events <PR #23 合并 15:39:30、RES-13 删除 15:33:35、RES-13 写回合并 15:39:30、本次 reconcile 22:04:45>`（22:06:46）exit 1：T3（PR 23）
  `reconcile_overdue`（`deadline` 2026-10-02T15:39:30+08:00，`done` 2026-10-02T22:04:45+08:00）；T2（RES-13）未逾期（`deadline` 2026-10-02T15:33:35+08:00，`done` 2026-10-01T15:39:30+08:00）。与 [H6] 第 1 节一致。

### 4. F-1 违反记录与残余项

- Assignment History 22:04:45 条目：行 T3 / PR #23 / `bc429c4…`；应完成 2026-10-02 15:39:30 +08:00；实际 2026-10-02 22:04:45 +08:00（逾期约 6 小时 25 分）；原因见 [H6] 第 1 节（Orchestrator 疏漏）。
- 残余项 `T5-REC-1` 按 M-03 登记为 open，本 PR 合并时 resolved（非 finding，不计入 §7.4 第 9 项）。

### 5. 环境检查（D-B (iii)；1615 处置第 4 节）

- 单一 worktree（clone 本身），无 `/workspace/kw001/wt-*`。
- `pip list --user`：3.10、3.12 为空；3.13 为 `mss==10.2.0`、`websockets==17.1`（与 S5 相同）。`/usr/local/lib` 无 dist-info；`uv` / `uvx` 在 `/usr/local/bin`；无 pipx。
- 其他包管理器：`~/.local/lib/node_modules/ws`（8.22.0）由 `npm install --global ws` 于 2026-10-02 09:41:07 +08:00 写入，不是 Executor 所为（Executor 在 2026-10-01 15:40 至 2026-10-02 22:03 之间没有会话）。
- box 于 2026-10-01 18:18:39 重启并恢复文件（mtime 变为 18:18–18:19），`/tmp/py*` 解释器选择链接丢失，本次重建为指向既有解释器的符号链接。
- 本次副作用：`npm config get prefix`（22:04:32）写的 debug 日志已删除（副本在 box `/workspace/kw001/rec1-work/`），`~/.npm/_update-notifier-last-checked` 的 mtime 变为 22:04:32（无法还原）；Python 一律 `-B`。

### 6. 推送前本地检查（§3.1 / §6.2；box `/workspace/kw001/rec1-work/`）

| 项 | 结果 |
|---|---|
| 改动路径（`git diff --name-status bc429c4`） | 只有 `docs/assignments/KOS-WORKSPACE-001.md`、`docs/evidence/KOS-WORKSPACE-001-R2-implementation.md`（均 M）；无新增或未跟踪文件；W 以外路径零差异（exit 0） |
| Assignment 限于 W | 改动的节：`## Current Status`（只有 Next handoff、Residuals 两行）、`## Resource Ledger`（RES-15 行）、`## History`（前缀扩展，只追加）；envelope 只改 `extensions.kos.resource-ledger` 与 `updated_at`（`current_phase` 不变） |
| 证据只追加 | `bc429c4` 版本是本文件的字节前缀（74112 B） |
| §6.2-5 冻结路径（对 `d68d1d6`） | exit 0 |
| `git diff --check bc429c4`；相对链接 | 无输出；`broken= 0` |
| 辅助 `kos-ledger-check --consistency` / `--digest` / `--size` | 均 exit 0，只有 info `proposed_version_non_authoritative` |
| scratch-root validator（`--as-of 2026-10-02T22:20:00+08:00`） | `kos_validate` exit 0，仅 `KOS2006`；`validate-kos.sh` exit 1，仅模板固有 H-01 与 `KOS2006`（同 S0b–S5） |
| `bash tests/run.sh`（默认 `TMPDIR`，即 box 的 overlayfs `/tmp`） | 3.10.21 / 3.12.14 / 3.13.5：`Ran 199 tests`，`FAILED (failures=20)`，全部在 `test_kos_cleanup`（11 个测试方法及其子测试），原因均为 `virtual_or_foreign_mount`（“… is on another device”）。**与本 PR 无关：** 在 `git archive bc429c4` 的 scratch 副本上（3.12.14）结果相同（20 个失败）。box 于 2026-10-01 18:18:39 重启后，overlayfs 对普通文件与目录报告不同的 `st_dev`（实测目录 39、文件 40），`kos-cleanup` 的 st_dev 守卫按设计 fail-closed，而这些测试依赖真实 `lstat`。S5 合并前（2026-10-01 15:37）同样的测试在旧环境中通过 |
| `TMPDIR=/dev/shm/…`（tmpfs）下 `bash tests/run.sh`（日志首行 `python3 --version`） | 3.10.21 / 3.12.14 / 3.13.5 均 `Ran 199 tests`，`OK`，exit 0 |

### 7. 推送后（第一个推送提交 `5a8ccc752f3b555818e9814c3a53adf7be80681e`；PR [#24](https://github.com/shchnk1103/kos-agent-kit/pull/24)）

| 项 | 结果 |
|---|---|
| check | GitGuardian `110877635599` success；`tests` run `37019216172`：`tests (3.10)` `110877647814`、`tests (3.12)` `110877647701`，各 `Ran 199 tests`，`OK`（托管 runner 上 st_dev 守卫不受 box overlayfs 影响） |
| RES-15 T0 | activity `branch_creation` `45260117778`（22:20:30 +08:00）；台账行改为 `platform_event` 22:20:30 |
| `--assignment-diff --step S-REC`（`bc429c4..5a8ccc7`；无 supplement） | exit 0，只有 3 条 info；路径为 `W.assignment`、`W.evidence`；envelope `extensions.kos.resource-ledger`、`updated_at`；节 Current Status、History、Resource Ledger——与人工核对一致 |
| `--registration --branch kos-workspace-001/r2-rec-1-t3-s5-overdue` | exit 1；`registered_in_first_commit: true`；`rows_on_default` 14（非空）；唯一非 info token RES-2 @ `d68d1d6` `registration_rewritten`（按 token 判读：符合） |
| §7.4 第 9 项 | open 0（已落库 161 个 ID + S5 处置 1615 的 19 个 ID，共 180 个） |
| 分支处理 | 合并时保留 RES-15；RES-14 不动；均由 S6 PR 按 T1 删除 |

## S6：kos-sim lease helper（2026-10-02；分支 `kos-workspace-001/r2-s6-lease-helper`，基准 `a2b5a18f54ba358b2dcb55ad2083a3b1bda7a258`）

`Executor-recorded`。授权：`AUTH-KOS-WORKSPACE-001-R2`（scope：S6 文件列与 W）+ `PD-KOS-WORKSPACE-001-PHASE-R2` SUPP-1 第 5、6 项；Human 2026-10-02 21:54 +08:00 逐字确认的
S5 findings 处置原文 [H7]（`human-seen/2026-10-01-1615-S5-findings-disposition.md`，sha256 `afbf6b2dc563fc7bfc202fe73e5571cabf71050d6ad870cc62e8dcc50aca4318`；回复原话见 Assignment History
21:54 条目）；merge 条款 `#M-S1..S9`（[H6] F-5 于 PR #24 合并后恢复）；RES-14 / RES-15 删除经 `AUTH-KOS-WORKSPACE-001-R2-BRANCH-DELETE`。本步未安装任何工具或运行时，未建 worktree，未用 `git add -A`
（逐个路径暂存），所有 Python 命令带 `-B` / `PYTHONDONTWRITEBYTECODE=1`；按 [H7] E-1 (ii) 未以任何模式对真实路径运行 `kos_cleanup`。

### 1. 交付文件（S6 文件列）

| 文件 | 字节 | SHA-256 |
|---|---|---|
| `scripts/kos_lease.py`（新增，100755） | 36044 | `4357a3dfe5b58226f8680551eeebda3c84ed5e72ab06fdf148b1e6b7f5448e63` |
| `scripts/kos_workspace.py`（只追加，+31 行，0 行删除） | 110891 | `261d33d5a64a2b2a9c5e510db63da964e7def5f358982d7f059595a09091cfa7` |
| `tests/test_kos_lease.py`（新增） | 47871 | `db261a4135dfa2937b71600d1e9f1825ef8fcecb994d11bd67a82441e26b0eff` |
| `tests/fixtures/kos_lease_cases.json`（新增） | 2814 | `3da596dc44cd809b2decdab27e909b7f3982958d74c7e8ea5df522777223b1b1` |
| `tests/fixtures/kos_workspace_vrows.json`（追加 `S6` 列表） | 899 | `13296bffe70f41ad96728ee207b5f5d5ea051fdbfa333c8bba6151a2975bd930` |

另：W（Assignment、本证据文件）；SUPP-1 第 6 项所列记录（两份 S5 核验报告原字节、review 索引追加、处置记录“§6 追加 10”、[H7] 原文落库）；SUPP-1 第 5 项（`current_phase` 与 Stage
dependencies R2 行）。

**实现要点（phase doc §4.1 lease 各行）：** 子命令 `acquire` / `renew` / `release` / `offer-transfer` / `accept-transfer` / `reclaim` / `status` / `op` / `hold`；lease 文件
`<lease-root>/<kind>/<lease_id>.json`（缺省 `~/.kos/leases`）；获取 = 每个 kind 一把 `flock` + 临时文件 `link` 排他创建（已存在即失败、从不覆盖）；`exclusive` 与任何 lease 互斥、多个 `shared-read`
可共存；续约 / 释放只由 owner（7 元组全等）；`expires_at = heartbeat_at + ttl_seconds`，`now >= expires_at` 视为过期，过期后不续约；回收仅当过期且 owner 不存在（pid 不存活，或存活但
`pid_start_time` / `boot_id` 不同），先写 `<kind>/_reclaimed/<lease_id>.<UTC>.json` 再删 lease；owner 身份不可观察（他 host、探针缺失）→ 不回收；移交须 receiver `{task, lane}` 确认、原子接管、
不等 TTL、只换 owner；`op` 只经 fake adapter（只记录、不执行），base 设备 erase / delete → `erase_or_delete_base_device`，base 设备其他非读操作与非本人租约 / `shared-read` 上的变更操作 →
`operate_non_leased_resource`。新码（`kos_workspace.py` S6 段，KOS32xx）：KOS3204 `lease_file_invalid`（2）、KOS3205 `lease_not_owner`（1）、KOS3206 `lease_owner_identity_unavailable`（2）、
KOS3207 `lease_conflict`（1）、KOS3208 `lease_not_reclaimable`（1）、KOS3209 `lease_transfer_unconfirmed`（1）、KOS3210 `lease_expired`（1）、KOS3211 `lease_absent`（1）；TTL 不在 [60, 3600]
或心跳间隔大于 ttl / 3 → 用法错误 64。登记表收录归 S7（V-REG-1）。

### 2. 命令与结果（§6.2）

| # | 命令 | 结果 |
|---|---|---|
| §6.2-1 | `TMPDIR=/dev/shm/kw-s6/t<v> bash tests/run.sh`（`python3` 经 `PATH=/tmp/py3.10|3.12|3.13` 选择；日志首行 `python3 -B --version`；22:40:53–22:43:00） | Python 3.10.21 / 3.12.14 / 3.13.5 均 exit 0；`Ran 224 tests`，`OK`（S5 为 199；S6 新增 25）；完整日志 box `/workspace/kw001/s6-work/tests-<v>.log` |
| V 行 | V-L02-1、2、3、5、6、7、8、9、10、11、12、13 | 各由 `tests/test_kos_lease.py` 的测试方法 docstring 逐项引用；`kos_workspace_vrows.json` 追加的 `S6` 列表 12 个 ID 均被引用（V-COV-1） |
| lease 范围（S6-C-7） | 测试中的全部 lease 操作 | 只在 `tempfile` 临时目录中、显式 `--lease-root`；fake adapter；身份探针注入（只读 smoke 测试读真实 `/proc/self`，并发测试起两个真实进程，均对临时根）；模块结束时核对 `~/.kos` 未变（本 box 上不存在，测试后仍不存在） |
| 变异（S6-C-7） | `/workspace/kw001/s6-work/mutate.py`：`git ls-files -co --exclude-standard` 复制到临时目录，逐个替换后跑 `python3 -B -m unittest tests.test_kos_lease`（3.13.5，`TMPDIR=/dev/shm/…`） | **38 / 38 杀死，存活 0**（`mutation.log`）：TTL 下限 / 上限、心跳间隔上限与缺省、owner 元组（只比 task/lane；不比 `pid_start_time` / `boot_id`）、PID 复用、boot 变化、身份未知 / 他 host、过期边界、未过期回收、owner 存活回收、mode 兼容两向、覆盖创建、无锁创建、过期续约、续约不推 `expires_at`、移交 receiver / 过期 offer / offer 残留 / 非 owner offer、未知 `version` 与 schema 不校验、位置不校验、跟随 symlink、NaN、base 设备 erase / boot、他人租约、`shared-read` 变更、过期租约操作、`/proc` 第 22 字段错位、release 事件缺失、reclaim 记录不写、hold 重复 renew 事件、KOS3204 / KOS3206 退出码。clone 内文件未改 |
| §6.2-5 | `git diff --quiet d68d1d6da54c25878b719431c0b487104769337a -- core/ schemas/kos-record-v1.schema.json schemas/project-profile-v2.schema.json scripts/kos_validate.py scripts/validate-kos.sh scripts/validate_release_evidence.py VERSION` | exit 0 |
| S6-C-6 | `git diff --quiet a2b5a18 -- <S3 交付文件>`、`<S4 交付文件>`、`scripts/kos_cleanup.py tests/test_kos_cleanup.py tests/fixtures/kos_cleanup_*.json`、`schemas/ tests/test_kos_workspace_schemas.py tests/test_kos_vrow_coverage.py tests/fixtures/kos_workspace_cases.json`；`kos_workspace.py` 的 `-` 行数 | 均 exit 0（S3 / S4 / S5 交付文件、S2 schema 与测试零差异）；`kos_workspace.py` 删除 0 行，`a2b5a18` 版本是其字节前缀 |
| `tests.yml` | `grep uses: .github/workflows/tests.yml` | 仍按 SHA 固定（`actions/checkout@3d3c42e5…`、`actions/setup-python@5fda3b95…`），文件未改 |
| §6.2-6 | `git diff --check a2b5a18`；相对链接扫描（改动与新增的 `.md`） | 无输出；`broken= 0` |
| 只追加 | review 索引、处置记录、本证据文件、`kos_workspace.py` 对 `a2b5a18` 的字节前缀；Assignment `## History` 为前缀扩展 | 全部 `prefix-ok`；Assignment 改动的节为 `## Current Status`、`## Resource Ledger`、`## Stage dependencies`（R2 行）、`## History`（追加），envelope 为 `current_phase`、`updated_at`、`extensions.kos.resource-ledger` |
| 原字节落库 | `cmp` 两份 S5 核验报告与 [H7] 原文 | 一致（sha256 `a0078715…`、`6a386c9f…`、`afbf6b2d…`） |

### 3. 记录与条件（Architecture R2S5-10 第 11 节 1–8；Quality S6-C-1..S6-C-10；[H7] 第 4 节）

| 条件 | 状态 |
|---|---|
| S5 check / run 补记、squash、push run（S6-C-1）；REC-1 同 | 满足：Assignment History 22:26:24 条目（6 个提交的 run / job / GitGuardian；GET 原文 box `/workspace/kw001/s6-work/get/`） |
| RES-14 `pr_ref`（S6-C-2；非循环来源） | 满足：`{23, 3db47c2…, bc429c4…, #M-S1..S9}`；来源 pulls/23、activity `45118657625` / `45119192327`、分支 GET |
| RES-15 `pr_ref` | 满足：`{24, 467f214…, a2b5a18…, #M-REC}`；来源 pulls/24、activity `45260117778` / `45260535255`、分支 GET |
| S5 finding 处置（S6-C-5） | 满足：处置记录“§6 追加 10”，161 + 19 = 180 个 ID，open 0 |
| `current_phase` 同步 | 满足（SUPP-1 第 5 项；Stage deps R2 行与 Current Status 同步） |
| tool guard 纳入 `kos_lease.py` | 满足：`tests/test_kos_lease.py::ToolGuardTests.test_kos_lease_tool_guard` |
| 环境清单（S6-C-8；R2S5-07） | 满足：见第 4 小节 |
| [H7] E-1 (ii) / E-2 / E-3 / E-4 | 满足：未运行 `kos_cleanup`；偏差见第 5 小节；无 worktree；E-4 更正记入 Assignment History 21:54 条目 |
| `--registration` 判读（S6-C-9）、`--assignment-diff --step S6 --supplement SUPP-1` 与人工核对（S6-C-6） | 推送后追加（下文） |
| RES-14、RES-15 删除与写回，T3（S6-C-3、S6-C-4） | 第一个推送提交全绿后执行，结果追加于下文 |
| 证据（S6-C-10） | 测试日志首行为版本；GET 原文已保存；变异在 scratch 副本中并带 `-B` |

### 4. 环境检查（S6-C-8；[H7] 第 4 节）

- 单一 worktree（clone 本身），无 `/workspace/kw001/wt-*`；未运行任何 `git worktree` 命令。
- `pip list --user`（各解释器 `-B`）：3.10、3.12 为空；3.13 为 `mss==10.2.0`、`websockets==17.1`（与 S5、REC-1 相同）。2026-10-02 22:03（REC-1 会话开始）与 22:28（S6 开始）之后：`~/.local`、
  `/usr/local/lib`、`/usr/lib/python3*` 无新 dist-info；`~/.local` 下无新的非 `.pyc` 文件；`~/.local` 与 `/usr/lib/python3*` 下新 `.pyc` 0 个；`~/.cache` 无新写入。
- `/usr/local` 下 22:28 之后的非 `.pyc` 写入只有 `/usr/local/bin/cursor-agent-store-fuse` 与 `cursor_agent_store_fuse_version`（root 所有，2026-10-02 22:34:16），属 box 平台的 agent 工具，
  **不是 Executor 所为**（Executor 未使用 sudo，未安装任何东西）。
- 其他包管理器：`~/.npm` 自 REC-1 以来只有 `_update-notifier-last-checked`（22:04:32）与 `_logs` 目录 mtime（22:06:22，删除 REC-1 debug 日志所致），均已在 REC-1 节披露；S6 未运行任何 npm 命令。
  `~/.local/lib/node_modules/ws` 的归属同 REC-1 节。`uv` / `uvx` 在 `/usr/local/bin`，无 pipx。
- `.pyc` 完整清单（R2S5-07 更正口径见处置记录“§6 追加 10”）：S6 期间新写入 0 个。
- `~/.kos`：不存在（测试前后相同）。

### 5. 偏差

- **D-A / [H7] E-2：** 托管 CI 只有 3.10 / 3.12，3.13 只在本地 3.13.5 验证；phase doc 不要求托管 3.13，由本地 3.13 覆盖（S5-Q-07 措辞更正）。
- **`TMPDIR=/dev/shm/…`：** box `/tmp` 为 overlayfs，自 2026-10-01 18:18:39 重启后对文件与目录报告不同的 `st_dev`（实测 40 / 39），`tests/test_kos_cleanup.py` 在默认 `TMPDIR` 下 20 个失败
  （全部 `virtual_or_foreign_mount`，pristine `main` 同样）；本地全量测试以 tmpfs 临时目录运行。不改 S5 测试；测试封闭性列入 E-1 修复批（处置记录“§6 追加 10”补注）。托管 runner 不受影响。
- **git 身份：** 重启后 box 的 git 身份配置丢失，提交以 `git -c user.name=… -c user.email=…` 使用与此前提交相同的作者身份。
- **mtime：** 两份 S5 核验报告与 [H7] 源文件的 mtime 为重启恢复后的值（2026-10-01 18:19:23），review 索引如实记载。
- **S5 证据的变异标签更正（[H7] 第 2 节 Info；追加，原行不改）：** 上文 S5 第 2 小节所述 17 个变异中，变异脚本与日志（box `/workspace/kw001/s5-work/mutate.py`、`mutation.log`）里 M15 的标签“S5 code collides”不准确——该变异实际把 KOS3532 的退出码由 `EXIT_BLOCKED` 改为
  `EXIT_PASS`（没有制造码冲突）。

### 6. 推送后（第一个推送提交 `fbd84e0533e6b6cbe60f9c0a9011ce4b8f04ca33`；PR [#25](https://github.com/shchnk1103/kos-agent-kit/pull/25)）

| 项 | 结果 |
|---|---|
| check | GitGuardian `110891055174` success；`tests` run `37023161856`：`tests (3.10)` `110891063359`、`tests (3.12)` `110891063821`，各 `Ran 224 tests`，`OK` |
| RES-16 T0 与 `pr_ref` | activity `branch_creation` `45263106911`（22:54:05 +08:00）；台账行改为 `platform_event` 22:54:05；`pr_ref` `{25, null, null, #M-S1..S9}`（S5-Q-03） |
| `--assignment-diff --step S6 --supplement SUPP-1`（`a2b5a18..fbd84e0`；不带 S4 supplement；S6-C-6） | exit 0；只有 3 条 info `KOS3418`。人工核对得到同一路径集合（S6 文件列 5 + W 2 + SUPP-1 第 6 项 5）；S4-Q-04 两个盲点逐项人工核对无例外——**一致** |
| `--registration --branch kos-workspace-001/r2-s6-lease-helper`（本地分支名；`--git-dir` = clone 顶层；S6-C-9） | exit 1；`registered_in_first_commit: true`；`rows_on_default` 15（非空）；唯一非 info token RES-2 @ `d68d1d6` `registration_rewritten`（按 token 判读：符合） |
| scratch-root validator（`--as-of 2026-10-02T22:54:00+08:00`） | `kos_validate` exit 0，仅 `KOS2006`；`validate-kos.sh` exit 1，仅模板固有 H-01 与 `KOS2006` |

### 7. §7.4 第 8 项：RES-14、RES-15 删除（经 `AUTH-KOS-WORKSPACE-001-R2-BRANCH-DELETE`；写回提交追加；S6-C-3、S6-C-4）

- **时点：** `fbd84e0` 全部 check success 之后；§7.4 open 0（180 个 ID）；本 PR 合并之前；先 RES-14（会话 22:56:12–22:56:23）、后 RES-15（会话 22:56:56–22:57:09）。
- **谓词 1–6：** 两行全部成立（逐项观察值见 Assignment History 22:56:16 receipt）；辅助 `--branch-delete-check`（22:56:01 / 22:56:04）各 exit 0，与人工核对一致。
- **删除：** 只用 `git push origin --delete refs/heads/<分支>`，各退出码 0；未用 REST，无 force 类参数。

| 行 | 分支 | 删除命令时段 | activity `branch_deletion` | `before`（核对值） | 删除后 |
|---|---|---|---|---|---|
| RES-14 | `kos-workspace-001/r2-s5-cleanup` | 22:56:15–22:56:16 | `45263300015`（22:56:16 +08:00） | `3db47c2e320119e6a0402f22244d2fc93f61941b` = PR #23 head = [H7] 要求的 `3db47c2` | 分支 GET 404（22:56:16）、`ls-remote` 空、PR #23 `head_ref_deleted` `32343153859`（22:56:16） |
| RES-15 | `kos-workspace-001/r2-rec-1-t3-s5-overdue` | 22:57:00–22:57:02 | `45263365945`（22:57:01 +08:00） | `467f2143d8d86507d5ead8ae76c73474b90adcd4` = PR #24 head = [H6] F-3 最终 head | 分支 GET 404（22:57:02）、`ls-remote` 空、PR #24 `head_ref_deleted` `32343206574`（22:57:02） |

- **写回：** RES-14、RES-15 `released`（`method: receipt`）；写回后 T3 reconcile（23:02:22–23:02:33 +08:00）RES-1..RES-16 `drift: none`，无未登记资源。T2 期限 2026-10-03 22:56:16 / 22:57:01 +08:00、
  T3 期限 2026-10-03 22:26:24 +08:00，均随本 PR 合并满足。AUTH 保持 `unconsumed`。

## FIX-1：E-1 合并修复批（2026-10-03；分支 `kos-workspace-001/r2-fix-1-e1-batch`，基准 `c2280de3ba399865e09aacfef35717f8d099ec26`）

`Executor-recorded`。授权：[`AUTH-KOS-WORKSPACE-001-R2-E1-FIX`](../authorizations/KOS-WORKSPACE-001-R2-E1-fix.md)（`phase_execution`，scope：Human 2026-10-03 11:53 +08:00 逐字确认的原文
[E1] [`human-seen/2026-10-02-2348-E1-fix-Decision-AUTH.md`](../product-decisions/human-seen/2026-10-02-2348-E1-fix-Decision-AUTH.md)（sha256 `71c9f486341d481666af677d40ce630c5303033fe08e3d0e3792724bf560b82c`）
第 2、5 节，放置 (a)，选项 L、P、A 纳入，第 3 节默认）→ Decision [`PD-KOS-WORKSPACE-001-R2-E1-FIX`](../product-decisions/KOS-WORKSPACE-001-R2-E1-fix.md)；W 与 SUPP-1 第 6 项；S6 findings 处置原文
[S6D] [`human-seen/2026-10-02-2348-S6-findings-disposition.md`](../product-decisions/human-seen/2026-10-02-2348-S6-findings-disposition.md)（sha256 `1345291cdbe97005f55dd358295aee0c5edb193cb64a44a423c3a90a6a5d13c5`；
G-1..G-6 默认，第 4 节）；merge 条款 `#M-S1..S9`（经该 Decision 声明）；RES-16 删除经 `AUTH-KOS-WORKSPACE-001-R2-BRANCH-DELETE`。Human 回复原话见 Assignment History 2026-10-03 11:53 条目。

### 1. 开始时的核对（11:54–11:57）

- [S6D]、[E1] 与两份 S6 核验报告的 sha256 复算一致（`1345291c…`、`71c9f486…`、`663c26df…`、`1a9f8c6e…`）；四份文件按原字节落库，`cmp` 一致。
- AUTH `artifact_bindings` 的 14 个文件在 `c2280de…` 上逐项复算：全部一致（phase doc、`kos_cleanup.py`、`test_kos_cleanup.py`、`kos_cleanup_world.json`、`kos_ledger_check.py`、`test_kos_ledger_check.py`、
  `kos_ledger_events.json`、`kos_ledger_observations.json`、`kos_ledger_world.json`、`kos_lease.py`、`test_kos_lease.py`、`kos_lease_cases.json`、`test_kos_plan_check.py`、`kos_plan_r2_allowlist.json`）。
- 分支 `kos-workspace-001/r2-fix-1-e1-batch` 自 `origin/main` `c2280de…` 创建（11:56:38），登记为 RES-17。

### 2. S6-Q-01 更正：38 个 S6 变异的重跑（[S6D] G-1 (ii)；只追加，S6 节 L968 原行不改）

S6 节第 2 小节“变异（S6-C-7）”行的“38 / 38 杀死，存活 0”**无效**（原因：变异副本在 `noexec` 的 `/dev/shm` 下，`tests/test_kos_lease.py:760` 的可执行检查对每个副本都失败；Executor 当时未跑未变异对照，也未披露。
认定见 Assignment History 2026-10-03 11:53 条目）。重跑方法：脚本 box `/workspace/kw001/fix1-work/mutate_s6_rerun.py`（变异表逐字取自 `/workspace/kw001/s6-work/mutate.py`，未改），每个变异一个 `git archive c2280de…`
副本，副本放在可执行目录 `/workspace/kw001/fix1-work/mut/`，`TMPDIR=/dev/shm/kw-fix1/mut-tmp` 只给测试用；**第一项为未变异对照（M0），不通过即中止**；`python3 -B -m unittest tests.test_kos_lease`，`PYTHONDONTWRITEBYTECODE=1`。

| 解释器 | 对照 M0 | 结果 | 存活 | 日志（box） |
|---|---|---|---|---|
| Python 3.12.14（11:59–12:00） | `Ran 25 tests`，`OK` | **36 / 38 杀死** | M26、M27 | `/workspace/kw001/fix1-work/s6-rerun-mutation.log` |
| Python 3.13.5（12:00–12:01；与原 S6 运行同一解释器） | `Ran 25 tests`，`OK` | **36 / 38 杀死** | M26、M27 | `/workspace/kw001/fix1-work/s6-rerun-mutation-3.13.log` |

- **M26**（读取 lease 文件时去掉 `O_NOFOLLOW`）：有意义的存活；补测试在本 PR（[E1] 第 2.3 节），结果见后文。
- **M27**（去掉 `parse_constant` 的 NaN / Infinity 拒绝）：**等价**。lease 文件的每个字段在 `kw.evaluate_lease_file` 中都有类型约束（字符串字段要求 `str`，`ttl_seconds` 与 owner 的数值字段要求 `int` 且不是 `bool`，
  对象 `additionalProperties` 为 false），NaN / Infinity 解析成 `float` 后在结构校验处同样被拒绝，结果同为 `lease_file_invalid`（exit 2），可观察行为不变。
- 今后所有变异运行先跑未变异对照，副本不放在 `noexec` 挂载上（[S6D] G-1 (iv)）。

### 3. RES-16 删除（T1，2026-10-03 12:12:05–12:12:07）

前提、谓词、命令与之后的观测见 Assignment History 2026-10-03 12:12 条目（receipt）；GET 原文与日志在 box `/workspace/kw001/fix1-work/res16/`（`pre.py`、`do.sh`、`do.log`、`pre-dry.log`、`bdc-pre.json`、`bdc-post.json`、
`act.body.json`、`issue25_events.raw`、`after.txt`）。要点：第一个推送提交 `9050a99…` 全绿（run `37095599691`）且 open 0 之后执行；P5 `ls-remote` = `bc4481d…`；`git push origin --delete refs/heads/kos-workspace-001/r2-s6-lease-helper`
exit 0；activity `branch_deletion` `45315443038` 的 `before` = `bc4481d4e892ac0e0aba55e3f2dcfd7d90c0415d`；branches GET 404；PR #25 `head_ref_deleted` `32381111841`。RES-16 写回为 `released`（`method: receipt`）。

### 4. 代码修复（[E1] 第 2 节；只用既有码与 token，fail-closed）

| 项 | 文件 | 改动 | 状态 |
|---|---|---|---|
| S3-Q-06 | `kos_ledger_check.py` | 模块 docstring：`--size` 无版本门槛；`--digest` 不带 `--accept-proposed` 时拒绝 proposed | done |
| R2S5-03 / S5-Q-03 / R2S6-07（工具部分） | `kos_ledger_check.py` | `--consistency`：非终态（非 released / transferred）的 `pr_merge` 分支行缺 `pr_ref.number` 报 `row_unresolved_field`；R1 的 RES-3..7 在规则之前 released、无 `pr_ref`，不复查（已知限制） | done |
| R2S4-05（klc 部分） | `kos_ledger_check.py` | `envelope_from_text()` 经 `kw._validator_module()` 复用 `kos_validate.Validator._extract_record`（只 import，冻结文件不改）；文件存在而 fence 未闭合、重复、缺失或嵌套时 `ledger_rows_at` 为 unreadable | done |
| R2S4-01 / S4-Q-02 / S3-Q-02 | `kos_ledger_check.py` | `path_in_tree()` 用 `ls-tree --full-tree`；路径在整个默认分支历史中都不存在时 `record_unreadable`（exit 2）；`--branch` 子模式中 `None` 一律 `record_unreadable` | done |
| R2S4-06（klc 部分） | `kos_ledger_check.py` | `rev-list` / `merge-base` 失败时在既有 `tool_unavailable` 之外再报 `record_unreadable`（exit 2）；KOS3517 映射未改（FIX-2） | done |
| S6-Q-05 | `kos_ledger_check.py` | `--default-branch` 缺省为 `<remote>/main`（无 remote-tracking ref 时才用本地 `main`）；本地默认分支与其 remote-tracking 不一致时用法错误 64 | done |
| S5-Q-08 | `kos_ledger_check.py` | `--branch <remote>/<b>` 不带 `--branch-ref` 时推出 locator ref `<b>`；remote-tracking ref 不存在时用法错误 64 | done |
| S3-Q-04（代码部分） | `kos_ledger_check.py` | 调用点 `predicate3_prior_token()` 由谓词 3 自身的观测值重算覆盖前的 token，`n1_item3` 失败时写入 `observed.prior_token` 并加诊断；`kos_workspace.py` 不改（tool guard 禁止 klc 调用已被取代的 `evaluate_branch_delete`） | done |
| R2S4-09 / S4-Q-07 | `tests/test_kos_ledger_check.py` | 只把 main guard 移到文件末尾；新测试断言直接执行文件的测试数等于 discovery | done |
| S4-Q-04 U8 | `tests/test_kos_ledger_check.py` | `LiveObserver.pull` 路径补测试 | done |
| R2S6-01 | `kos_lease.py` | `op` 新增 `--assignment-id`、`--project-root`、`--records-root`、`--profile`、`--accept-proposed`；base 集合 = `--base-env-id` ∪ Assignment `kos.environment-reservation` 各 `base_env_id`（`kw.load_records_checked` + `interpret_extensions`）；资源不在 CLI 集合内且为破坏性操作（或给了 `--assignment-id`）时解析，无法解析为 `record_unreadable` exit 2。Profile 无 base 设备字段，只用于定位记录根（已知限制）；不带 `--assignment-id` 的非破坏性操作行为不变（残余） | done（Profile 部分为已知限制） |
| R2S6-02 / S6-Q-03 | `kos_lease.py` | `clock_rolled_back()`：now 早于 `acquired_at` / `heartbeat_at` / `transfer_offer.offered_at` 时 `lease_file_invalid` exit 2（消息注明 clock rollback），renew、offer-transfer、accept-transfer、op 均不写；`execute` 兜底捕获内部异常（`UsageError` 除外）为 `lease_file_invalid`；`hold` 中回拨时 `stopped: clock_rollback` 并 release | done |
| R2S5-01 | `kos_cleanup.py` | `clone` 行：路径守卫之后 `clone_guards`：`rev-parse --show-toplevel` 须等于 realpath；未提交 / 未跟踪 → `dirty_worktree`；ignored → `ignored_files_in_worktree`；`rev-list --branches HEAD --not --remotes` 非空 → `dirty_worktree`；`stash list` 非空 → `dirty_worktree`；任一探针失败 → `tool_unavailable` | done |
| R2S5-02 | `kos_cleanup.py` | 有 AUTH 时 `--host` 须在 AUTH `hosts` 内、`--task-root` 的 realpath 须等于 `future_rows.task_root_prefix`；不一致 `authorization_target_mismatch`，AUTH 无 task root `record_unreadable`，均 exit 2，would_release 行降为 skipped，不执行删除；输出 `bound_parameters` 回显参数 | 部分 done；`--trigger` / `--closeout` 绑定与 receipt 记录 carried（无记录字段 / 需 schema） |
| R2S5-04 | — | Profile（`project-profile-v2`）没有 fstype 字段，“Profile 与命令行取并集”需 schema 变更 | **carried**（[E1] 第 2 节停止规则） |
| R2S5-09 | `kos_cleanup.py` | `Probes.remove_checked()`：以父目录 fd 为基准 `O_NOFOLLOW` 打开目标，`fstat` 身份须等于 inventory 身份；目录经 `os.scandir(fd)` / `dir_fd` 逐项删除，子目录 `O_NOFOLLOW` 打开且须与根同 `st_dev`、打开后身份须与 `lstat` 一致；文件先 `lstat(dir_fd)` 核对身份再 `unlink(dir_fd)`；`rmtree_safe` 检查保留 | done |
| S5-Q-02 | `kos_cleanup.py` | `update-ref -d` 之前再跑 `symbolic-ref -q HEAD` 与 `worktree list`；已检出 → `branch_checked_out`；探针失败 → `tool_unavailable` | done |
| S5-Q-05 | `kos_cleanup.py` | `--apply` 未产生 receipt 时输出 `receipt_status`（`produced: false`、缺失项、原因），并保证有 exit-2 诊断（必要时加 `record_unreadable`）；有 receipt 时 `produced: true` | done |
| S5-Q-06 | `kos_cleanup.py` | mode 100644 → 100755 | done |
| B9（S5-Q-01 测试揭示） | `kos_cleanup.py` | 归档 tag 判定只认 `refs/tags/archive/` 下的 ref（此前任意同 SHA 的 tag 行都会被接受） | done（fail-closed 修复） |
| S6-Q-04 / R2S6-08 | `tests/test_kos_cleanup.py` | 只改测试：追加区把 `FakeProbes.lstat` 包装为对未显式映射的路径注入固定 `st_dev`，删除时比较同一注入值；工具判定未放宽 | done |
| S4-Q-04 P4 / P5 | `tests/test_kos_plan_check.py` | 追加 `SupplementFix1Tests`（复用 `AssignmentDiffTests` 的 fixture 方法，不重跑其测试）：只限 S4 的 supplement 项在 S5 不生效；SUPP-1 第 6 项的 `new_file_prefixes` 只放行新增文件；`kos_plan_check.py` 未改，未揭示缺陷 | done |

**R2S5-09 残余窗口：** 顶层目标的最后一步按名字相对父目录 fd 执行（目录 `rmdir`，文件 `unlink`）。若在核对之后、这一步之前被替换：目录情形 `rmdir` 只能删除空目录；文件情形 `lstat(dir_fd)` 与 `unlink(dir_fd)` 之间仍有极短窗口（Python 3.10 标准库没有按 fd 删除文件的原语）。目录树内部的遍历全部基于 fd。

### 5. 测试

- 本地 `tests/run.sh`（代码树为可执行目录下的 clone，`TMPDIR=/dev/shm/kw-fix1/t<v>`，日志首行为 Python 版本与 `TMPDIR`）：`b31faec` 上 Python 3.10.21 / 3.12.14 / 3.13.5 各 `Ran 277 tests`、`OK`（12:45 起；日志 box `/workspace/kw001/fix1-work/tests-c2-<v>.log`）。
- `tests.test_kos_cleanup` 在 overlay `TMPDIR=/tmp/kw-fix1-ovl/t<v>`（`stat -f` = overlayfs）下三个版本均 `Ran 51 tests`、`OK`（`overlay-cleanup-c2.log`）；S6 时同条件 20 个失败。
- 测试数：`test_kos_cleanup` 27 → 51、`test_kos_ledger_check` 31 → 41、`test_kos_lease` 25 → 42、`test_kos_plan_check` 28 → 30。修复类新测试在 `c2280de` 代码（`git archive` 副本）上按预期失败（ledger_check 10 个、lease 18 个、cleanup 修复类全部）；S5-Q-01 / S6-Q-02 的锁定测试在原代码上通过（原行为正确，只是未被锁住），B9 除外（揭示缺陷）。
- 托管 CI 为 3.10 / 3.12，本地另跑 3.13（E-2 偏差，如实标明）。

### 6. 变异（[E1] 第 7 节；[S6D] G-1 (iv)）

脚本 box `/workspace/kw001/fix1-work/mutate_fix1.py`：每个变异一个 `git archive b31faec…` 副本，副本在可执行目录 `/workspace/kw001/fix1-work/mut2/`，`TMPDIR=/dev/shm/kw-fix1/mut2-tmp`，`python3 -B`、`PYTHONDONTWRITEBYTECODE=1`；
**每个测试模块先跑未变异对照（M0），任一不通过即中止**。

| 解释器 | 对照 M0（cleanup / lease / ledger_check / plan_check） | 结果 | 存活 | 日志（box） |
|---|---|---|---|---|
| Python 3.12.14（12:42:09–12:43:48） | `Ran 51` / `42` / `41` / `30`，均 `OK` | **72 / 74 杀死** | H4、Q4 | `mut2-3.12.log` |
| Python 3.13.5（12:43:48–12:45:19） | 同上，均 `OK` | **72 / 74 杀死** | H4、Q4 | `mut2-3.13.log` |

- **S5-Q-01 的 19 项（20 个变异）**（G3、G14、G16、G17、W3、W5、W6、W9、B3、B4、B6、B9（a：任意 tag 计入；b：`ls-remote` 不限 `archive/*`）、B10、D1、D4、D13、D14、D16、D19）：全部被杀死。
- **S6-Q-02 的 13 个与 M26**（A4、A5、A6、A7、A10、A11、R4、O5、O9、P1、P2、P4、X4、M26）：全部被杀死。
- **修复类 40 个**（cleanup C1–C7、H1–H5、R1–R5、Q1–Q4、X1；lease L1–L6；ledger_check K1–K10；plan_check P4、P5）：除 H4、Q4 外全部被杀死。
- **H4（绑定失败时仍调用 delete）：等价。** 绑定失败时所有 `would_release` 行先被降为 `skipped`（H5，已被杀死），`delete()` 只处理 `would_release` 行，可观察行为不变；H4 是纵深防御。
- **Q4（无 receipt 时不补 exit-2 诊断）：等价（不可达）。** `--apply` 中 receipt 为空只发生在 fetch 失败（`record_unreadable`）、快照读取或 digest 不符（`snapshot_digest_mismatch`）、A-01 解析失败（`authorization_*` / `extension_schema_invalid`）之后，这些诊断都已是 exit 2；该分支为防御代码。
- 中间运行（如实披露）：在 `fc218ef` 上的第一次运行存活 B3、B4、H4、R4、Q4、K6（68 / 74）：B3 / B4 被新增的提交前复核（S5-Q-02）遮蔽，故在 `fdc6c2c` 中给本 PR 新增的测试加了 dry-run 断言；K6 补了分支历史失败用例；`fdc6c2c` 上 71 / 74（R4 存活）后在 `b31faec`
  补了模拟跨设备的测试（patch `os.open` / `os.lstat` / `os.fstat`）。修改的都是本 PR 新增的测试，既有测试未动。
- S6-Q-01 的 38 个原变异重跑见第 2 小节。

### 7. 环境清单（[S6D] 第 2 节口径；自上次检查结束 2026-10-03 11:57:23 起算，检查于 12:49:00；脚本 box `/workspace/kw001/fix1-work/envcheck.sh`）

- **root（平台）写入：** 12:34:27–12:34:41 平台升级重装 `cursor-agent-store-fuse`、`fusermount3`、`libfuse3.so.3`、`/etc/fuse.conf` 及 `/tmp/agent-store-fuse.log`、`/tmp/exec-daemon.log`；`/tmp/sand-*.log` 持续写入。共 11 个文件。
- **box 用户写入（`/workspace` 之外）：** 列出的均为平台 agent 基础设施（`/home/box/sand-data/…`（含 managed-skills / plugin-skills / agents store）、`/home/box/chrome-profile/…`、`/home/box/reference/…`、`/opt/sand-managed/assignment.json`、`/tmp/sand-*`；
  12:34:33 `upgrade-c7a061b` 应答）。Executor 的写入只在 `/workspace/kw001/`（clone、`fix1-work/`）、`/dev/shm/kw-fix1/`（测试 `TMPDIR`）与 `/tmp/kw-fix1-ovl/`（overlay 对照用的空 `TMPDIR`）。
- `/tmp/cdpvenv`（10-02 13:34）、`~/.cache/pip`（10-02 13:34:08）在窗口内无变化（0 个新条目）；窗口内无新的 `dist-info`、无新的 `.pyc`（`~/.local`、`/usr/lib/python3*`、`/usr/local/lib`）；`pip --user`：3.10 / 3.12 无，3.13 为既有的 `mss`、`websockets`；
  `uv` / `uvx` 已存在（未使用）；无 npm 写入；`git worktree list` 只有主 clone；无 `~/.kos`。未安装任何工具或运行时，未建 worktree。
- 归属由 Orchestrator 或 Human 认定，清单本身不归责。

### 8. 偏差、中断与已知限制

- **会话中断：** 2026-10-03 约 12:44，Executor 会话被平台中断（在等待后台变异运行时；非 Executor 主动停止，与 12:34 的平台升级是否相关未知）。恢复后核对：工作树干净，本地 6 个提交完整（远端 head 仍为 `9050a99`），后台 3.13 变异运行照常完成，
  RES-16 已于 12:12 删除（12:44:46 复核 branches GET 404），无半途操作。
- **allowlist FIX-1 行：** 路径列在 `paths` 而不是 `authorized_paths`（后者保留给向 phase doc 步骤追加路径的情形），整行以 `authorization_ref` 标注本 AUTH（`9050a99`）。
- **`kos_lease.py` 的 `record_unreadable`：** 既有 S6 tool-guard 测试固定了 `Lease.add` 的字面量集合，故该 token 经模块常量 `BASE_SET_UNRESOLVED_TOKEN` 与 `kw.diag` 发出；追加的 `ToolGuardFix1Tests` 固定完整 token 集合。
- **测试辅助：** S6-Q-04 的 `st_dev` 注入以追加区中包装 `FakeProbes.lstat` 的方式实现（不改既有类的行）。
- **已知限制 / carried：** R2S5-02 的 `--trigger` / `--closeout` 绑定与 receipt 记录；R2S5-04；R2S6-01 的 Profile 部分；`--consistency` 不复查 R1 已 released 的行；R2S5-09 的残余窗口（第 4 小节）；不带 `--assignment-id` 的非破坏性 `op` 不解析 base 集合。
- **scratch：** `/workspace/kw001/fix1-work/oldcheck/`（`git archive c2280de` 副本，用于“新测试在原代码上失败”的核对）与 `/tmp/kw-fix1-ovl/` 在 PR 合并前删除（见第 9 小节）。

### 9. 写回后的 reconcile 与合并前核对（2026-10-03 12:51–12:53）

- T3 reconcile 12:51:53–12:52:04 +08:00，exit 0，RES-1..RES-17 `drift: none`，无未登记资源（输出 box `/workspace/kw001/fix1-work/reconcile-fix1.json`）；新的 T3 期限为本 PR 合并时刻 + 24 h。
- `--consistency` exit 0；`--registration --default-branch origin/main --branch kos-workspace-001/r2-fix-1-e1-batch`：`registered_in_first_commit: true`、`rows_on_default` 16，仅既有 RES-2 `registration_rewritten`（exit 1）。
- `--assignment-diff --step FIX-1 --supplement SUPP-1`（`c2280de..609164c`）exit 0，与 §7.4 人工核对一致；核对脚本输出 box `/workspace/kw001/fix1-work/checks-609164c.out`。
- `scripts/validate-kos.sh` 对 scratch 记录根的 H-01 失败（`run table Run ID must be resolved non-empty text`，来自 templates）在基准 `c2280de` 上同样出现，非本 PR 引入；`kos_validate.py` 结构结果 `pass`。
- scratch 已删除：`fix1-work/oldcheck/`、`/tmp/kw-fix1-ovl/`。

## S7：ops 合同与契约登记表（2026-10-03；分支 `kos-workspace-001/r2-s7-ops-registry`，基准 `6878b9a13c1f84e9904044d059cd9473878ae7ef`）

`Executor-recorded`。授权：[`AUTH-KOS-WORKSPACE-001-R2`](../authorizations/KOS-WORKSPACE-001-R2.md)（`phase_execution`；phase doc §3.2 S7 行）、W 与 SUPP-1 第 5、6 项；FIX-1 findings 处置原文
[F1D] [`human-seen/2026-10-03-1329-FIX1-findings-disposition.md`](../product-decisions/human-seen/2026-10-03-1329-FIX1-findings-disposition.md)（sha256 `a1f7499ffdec53dbb1d8056032e1c697e8c11d584526f0653470161bb4a50697`；
G-1..G-5 默认，第 4–6 节）；merge 条款 `#M-S1..S9`；RES-17 删除经 `AUTH-KOS-WORKSPACE-001-R2-BRANCH-DELETE`；`AUTH-KOS-WORKSPACE-001-R2-E1-FIX` 的消费标记依据 [E1] 第 5 节与 [F1D] 第 4 节第 3 项。
Human 回复原话见 Assignment History 2026-10-03 14:43 条目。

### 1. 开始时的核对（14:44–14:51）

- [F1D] 与两份 FIX-1 核验报告的 sha256 复算一致（`a1f7499f…`、`83753cf5…`、`4371f05f…`）；三份文件按原字节落库，`cmp` 一致（21679 / 37257 / 37525 字节）。
- 本地 clone 快进到 `origin/main` `6878b9a…`，工作树干净，只有一个 worktree；远端 `kos-workspace-001/*` 只有 RES-17 @ `9f9f56e…`。
- 分支 `kos-workspace-001/r2-s7-ops-registry` 自 `origin/main` `6878b9a…` 创建（14:49:50），登记为 RES-18。
- FIX-1 check 补记的 GET 原文（runs、jobs、check-runs、pulls/26、commits/6878b9a、activity、RES-17 branches GET）在 box `/workspace/kw001/s7-work/get/`，摘要见 Assignment History 2026-10-03 12:55:49 补记条目。

### 2. 第一个推送提交的 check 与 RES-17 删除（14:57–15:02）

- `8f76e9b…`：GitGuardian `111150985082`；run `37104755013`（3.10 `111150988071`、3.12 `111150988198`），全绿。RES-17 删除的谓词、命令、404、`head_ref_deleted` `32385714606` 与 activity `45323110312`（`before` `9f9f56e…`）
  见 Assignment History 2026-10-03 14:59 条目（receipt）。
- `6b07b34…`：GitGuardian `111151584287`；run `37104967844`（3.10 `111151570330`、3.12 `111151570190`），全绿。

### 3. 合同与登记表（15:05–15:20）

| 文件 | 行 | sha256 | blob |
|---|---|---|---|
| `ops/workspace-resources.md` | 337 | `a5e95b98f68659bf6e2e9303e249c755852336e16265dea17e73f2e5fa89dc50` | `fe3e1b78b6ca109fc84a4a83dfc1290bae7fee17` |
| `ops/planning-lifecycle.md` | 148 | `18c2a8317c2f3b2417033109046fb7db7abfa4a77b419327bc17abe98365a029` | `ad00d683747857c0928245a3564c7ddfbc31d97f` |
| `ops/contract-registry.md` | 287 | `0760eda9d87e58116b795effd9b633a6dec14e77346ae59a6c881bac634cf1e5` | `a14469da2fc92132b3d165586cb64c179e69fbc1` |
| `tests/test_kos_contract_registry.py` | 256 | `1bfcb6f55412943a3fc8ea4b86dead63209df51e5c920e0d2d5701d4162abc4a` | `1cd7755c18ff28e5f7e3ecadb2911d197e6d4632` |
| `tests/fixtures/kos_workspace_vrows.json` | 12 | `293c713f80c512ba9f5c9622aa2aeeb5d9a8c8bec888e448e3f2c4252e1bdd4e` | `e6b1e7d0d1d4a1353e08036887dae9ac993ff923` |

- V-REG-1：登记表 92 个码与 `kos_workspace.py` 的 `CODES` / `TOKEN_TO_CODE` 双向相等（码、token、退出码），任一方向差集非空即失败。V-REG-2：action、exclusion（两类固定下限 18 / 11 与阶段 AUTH 13 个）、兼用集合、trigger（phase doc §6.3 全部）与台账 / reservation 词汇与共享库常量双向相等。
- 中性词汇与 adopter 数据：`rg -n -i 'universe|keyboard|[0-9] ?GB\b|GiB|udid|xcodebuild|simctl|deriveddata|xcode|github|/private/tmp|lsof|/proc|simulator' ops/workspace-resources.md ops/planning-lifecycle.md ops/contract-registry.md` 只命中
  `workspace-resources.md` 附录 A（第 320 行起）的 6 行。

### 4. 测试

- `bash tests/run.sh`，代码树为 clone（`/workspace`，可执行），`TMPDIR=/dev/shm/kw-s7/t<v>`（tmpfs），`PYTHONDONTWRITEBYTECODE=1`：3.10.21 `Ran 292 tests` OK；3.12.14 `Ran 292 tests` OK；3.13.5 `Ran 292 tests` OK（box `/workspace/kw001/s7-work/tests-c3pre-<v>.log`）。
- registry 测试变异：未变异对照先行 OK，6 个有效变异全部 killed，1 个未生效已剔除（box `/workspace/kw001/s7-work/mutation.log`；副本在 `/workspace/kw001/s7-work/mut`，不在 `noexec` 挂载）。

### 5. 范围、T3 reconcile 与环境清单

- 范围核对：box `/workspace/kw001/s7-work/checks.sh`（输出 `checks-pre3.log`），结果见 Assignment History 2026-10-03 15:23 条目。
- T3 reconcile（15:20:44–15:20:55）：RES-1..18 `drift: none`，exit 0；`--consistency` exit 0；`--registration` `registered_in_first_commit: true`，exit 1 只来自已知的 RES-2 `registration_rewritten`（box `/workspace/kw001/s7-work/t3/`）。
- 环境清单（窗口 12:57:19 起，检查于 15:21:33，不截断）：root 5 个、box 用户 51 个，全部为平台基础设施；apt / dpkg 日志 mtime 2026-10-01 17:58:16；无安装、无 venv、无 `.pyc`、无 worktree、无 `~/.kos`（box `/workspace/kw001/s7-work/env/`）。

### 6. 偏差与未完成项

- `AUTH-KOS-WORKSPACE-001-R2-E1-FIX` 的消费修改不在 allowlist 的 S7 路径内，`--assignment-diff` 预期报 `path_outside_allowlist`（R2S5-08，已知）；以 §7.4 人工核对为准。
- `docs/project-adaptation.md` 未改（D-7 待确认）。KOS3527、谓词 3 响应体格式、`--registration` 根因三项与 D-7 一并待 Human 裁定，裁定前不 merge。
- 合同中的规则以 phase doc 与设计为来源；被绑定的 plan / 设计正文未改（第 22、23 项的正文改写延后）。

### 7. 合并前 Human 裁定与最终核对（15:48 起）

- 裁定原文 `human-seen/2026-10-03-1528-S7-premerge-rulings.md`（sha256 `d8d948232023ddf8ac213b73fdd0045a1dea15beaf5951de038e19c4c77b7e1c`）按原字节落库；四项均按默认，执行与 `--assignment-diff` 人工核对见 Assignment History 2026-10-03 15:48 条目。
- 最终 head 的测试、范围核对与 CI run 记录在 box `/workspace/kw001/s7-work/`（`tests-final-<v>.log`、`checks-final.log`），merge 命令输出在 `merge.log`；合并后的记录由 S8 补记。

## S8：模板（2026-10-03；分支 `kos-workspace-001/r2-s8-templates`，基准 `b0b560c8d313fc0be087e64bd5428a75617c7e8f`）

`Executor-recorded`。授权：[`AUTH-KOS-WORKSPACE-001-R2`](../authorizations/KOS-WORKSPACE-001-R2.md)（`phase_execution`；phase doc §3.2 S8 行）、W 与 SUPP-1 第 5、6 项；S7 findings 处置原文
[S7D] [`human-seen/2026-10-03-1618-S7-findings-disposition.md`](../product-decisions/human-seen/2026-10-03-1618-S7-findings-disposition.md)（sha256 `46c047e0048217cb0d1642a416709fb01053d6a92aff893e153957d21a6b8b19`；
G-1..G-4 默认，第 2、4–6 节）；V-COV-1 裁定 [`human-seen/2026-10-03-2230-S8-VCOV1-ruling.md`](../product-decisions/human-seen/2026-10-03-2230-S8-VCOV1-ruling.md)（sha256 `ecbd25299e7fcec68e343e91eb037b0354229acc77d9cbeca63d62cf83717b7b`，选 A）；
merge 条款 `#M-S1..S9`；RES-18 删除经 `AUTH-KOS-WORKSPACE-001-R2-BRANCH-DELETE`。Human 回复原话见 Assignment History 2026-10-03 22:24 与 22:30 条目。

### 1. 开始时的核对（22:25–22:31）

- [S7D] 与两份 S7 核验报告的 sha256 复算一致（`46c047e0…`、`716c48fe…`、`748325f0…`），22:30 裁定文件复算一致（`ecbd2529…`）；四份文件按原字节落库，`cmp` 一致（21009 / 29462 / 31863 / 2597 字节）。
- 本地 clone 在 `origin/main` `b0b560c…`，工作树干净，只有一个 worktree；远端 `kos-workspace-001/*` 只有 RES-18 @ `7e48532…`；打开的 PR 为 0。
- 22:26–22:28 首次核对时发现 V-COV-1 全量相等与“只加全量相等断言”冲突（缺 S1 的 V-CI-1），停止并报告；22:30 Human 裁定选 A 后继续。
- 分支 `kos-workspace-001/r2-s8-templates` 自 `origin/main` `b0b560c…` 创建（22:31:05），登记为 RES-19。
- S7 check 补记与 RES-18 `pr_ref` 来源的 GET 原文（pulls/27、commits/b0b560c、activity、RES-18 branches GET、5 个提交的 check-runs 与 runs、5 个 run 的 jobs、open PR 列表、issue timeline）在 box `/workspace/kw001/s8-work/get/`
  （22:26:18–22:26:31），摘要见 Assignment History 2026-10-03 15:53:13 补记条目。

### 2. 第一个推送提交的 check 与 RES-18 删除（22:35–22:41）

- `e0a7dd8…`：GitGuardian `111223539044`；run `37130167026`（3.10 `111223530408`、3.12 `111223530291`），全绿。RES-19 平台创建时刻 22:35:32（activity `45346818854`），PR #28 创建 22:35:49。
- RES-18 删除的谓词、命令、404、`head_ref_deleted` `32401015823` 与 activity `45347106287`（`before` `7e48532…`）见 Assignment History 2026-10-03 22:40 条目（receipt）；T2 期限 2026-10-04 22:40:19 +08:00。

### 3. 模板、测试与变异（22:43–23:06）

- 交付文件、blob 与行数，测试、变异、V-COV-1 选项 A 的实现与偏差见 Assignment History 2026-10-03 23:06 条目。本地测试 3.10.21 / 3.12.14 / 3.13.5 各 `Ran 304 tests`、`OK`；变异 (a)–(c) 与可选 (d)、(e) 全部按预期失败（box `/workspace/kw001/s8-work/mutation-c4.log`）。
- CI：`0337977…` run `37130531374`、`5716c92…` run `37131680359`，全绿。

### 4. 范围、T3 reconcile 与环境清单

- 范围核对：box `/workspace/kw001/s8-work/checks.sh`（输出 `checks-c4.log`）；`--assignment-diff --step S8 --supplement SUPP-1` exit 0。
- T3 reconcile（23:02:30–23:02:43）：RES-1..19 `drift: none`，exit 0；`--consistency` exit 0；`--registration` `registered_in_first_commit: true`，exit 1 只来自已知的 RES-2 `registration_rewritten`（box `/workspace/kw001/s8-work/t3/`）。
- 环境清单（窗口 15:21:33 起，第一次检查于 23:03:03，不截断）：root 6 个、box 用户 149 个，全部为平台基础设施；apt / dpkg 日志 mtime 2026-10-01 17:58:16；无安装、无 venv、无 `.pyc`、无 worktree、无 `~/.kos`（box `/workspace/kw001/s8-work/env/`）。

### 5. 偏差与未完成项

- 偏差列表见 Assignment History 2026-10-03 23:06 条目（D-13 (a)）。最终 head 的测试、变异与 merge 输出记录在 box `/workspace/kw001/s8-work/`（`tests-final-<v>.log`、`mutation-final.log`、`merge.log`）；合并后的记录由 S9 补记。

## S9：发布说明（2026-10-04；分支 `kos-workspace-001/r2-s9-changelog`，基准 `e35d9fe371032006799a65fd8648a0bd3ffbf20f`）

`Executor-recorded`。授权：[`AUTH-KOS-WORKSPACE-001-R2`](../authorizations/KOS-WORKSPACE-001-R2.md)（`phase_execution`；phase doc §3.2 S9 行）、W 与 SUPP-1 第 5、6 项；S8 findings 处置原文
[S8D] [`human-seen/2026-10-03-2341-S8-findings-disposition.md`](../product-decisions/human-seen/2026-10-03-2341-S8-findings-disposition.md)（sha256 `d0f5f914fa20f9c533b0cf75dda6c167dc3a16906ab464e1acf50b4d3922e28c`；
G-1..G-5 默认，第 2、4–6 节）；merge 条款 `#M-S1..S9`；RES-19 删除经 `AUTH-KOS-WORKSPACE-001-R2-BRANCH-DELETE`。Human 回复原话见 Assignment History 2026-10-04 12:05 条目。`README.md` 的 D-7 一行索引未获确认，本 PR 不改 `README.md`。

### 1. 开始时的核对（12:05–12:09）

- [S8D] 与两份 S8 核验报告的 sha256 复算一致（`d0f5f914…`、`574f38c0…`、`5de9e3b2…`）；三份文件按原字节落库，`cmp` 一致（23894 / 36695 / 24562 字节）。
- 本地 clone 快进到 `origin/main` `e35d9fe…`，工作树干净，只有一个 worktree；远端 `kos-workspace-001/*` 只有 RES-19 @ `a0a1b3c…`；打开的 PR 为 0。
- 分支 `kos-workspace-001/r2-s9-changelog` 自 `origin/main` `e35d9fe…` 创建（12:09:16），登记为 RES-20。
- S8 check 补记与 RES-19 `pr_ref` 来源的 GET 原文（pulls/28 及其 reviews / comments、commits/e35d9fe、RES-19 activity、RES-19 branches GET、7 个提交的 check-runs 与 runs、open PR 列表、issue timeline）在 box `/workspace/kw001/s9-work/get/`
  （12:07:36–12:07:47），摘要见 Assignment History 2026-10-03 23:10:08 补记条目。

### 2. 第一个推送提交的 check 与 RES-19 删除（12:14–12:17）

- `0220d448…`：GitGuardian `111359926027`；run `37176443479`（3.10 `111359923750`、3.12 `111359923837`），全绿。RES-20 平台创建时刻 12:14:38（activity `45389312463`），PR #29 创建 12:14:51。
- RES-19 删除的谓词、命令、404、`head_ref_deleted` `32427847660` 与 activity `45389397030`（`before` `a0a1b3c…`）见 Assignment History 2026-10-04 12:16 条目（receipt）；T2 期限 2026-10-05 12:16:30 +08:00。
  删除动作被自动审查拦截一次，按 S8-ORC-01 原样重试并经 Human 批准卡片后执行。

### 3. `CHANGELOG.md`、测试与范围（12:19–12:22）

- 交付文件、测试、范围核对与偏差见 Assignment History 2026-10-04 12:22 条目。本地测试（`f406470…`，`dirty=0`）3.10.21 / 3.12.14 / 3.13.5 各 `Ran 304 tests`、`OK`；V-COV-1 单独运行 6 个 OK（box `/workspace/kw001/s9-work/`）。
- CI：`56ed6b0…` run `37176608767`、`f406470…` run `37176686569`，全绿。`README.md` 未改（D-7 未确认）。

### 4. 范围、T3 reconcile 与环境清单

- 范围核对：box `/workspace/kw001/s9-work/checks.sh`（输出 `checks-c3.log`）；`--assignment-diff --step S9 --supplement SUPP-1` exit 0。
- T3 reconcile（12:19:46–12:20:00）：RES-1..20 `drift: none`，exit 0；`--consistency` exit 0；`--registration --default-branch origin/main` `registered_in_first_commit: true`，exit 1 只来自已知的 RES-2 `registration_rewritten`（box `/workspace/kw001/s9-work/t3/`）。
- 环境清单（窗口 2026-10-03 23:10:34 起，第一次检查于 12:21:17，不截断）：root 5 个、box 用户 59 个，全部为平台基础设施与执行方终端输出；apt / dpkg 日志 mtime 2026-10-01 17:58:16；无安装、无新 venv、无 `.pyc`、无 worktree、无 `~/.kos`（box `/workspace/kw001/s9-work/env/`）。

### 5. 偏差与未完成项

- 偏差列表见 Assignment History 2026-10-04 12:22 条目（D-13 (a)）。最终 head 的复跑、merge 输出与合并后的记录由下一个 PR 补记；`README.md` 的 D-7 一行索引仍待处理。

## FIX-2：carried 修复批（2026-10-04；分支 `kos-workspace-001/r2-fix-2-carried-batch`，基准 `19f61e25429f234c40819da3a939f27419d3afe5`）

依据：Human 2026-10-04 12:10 +08:00 确认的 [FX2] [`human-seen/2026-10-03-2341-FIX2-decision-auth-draft.md`](../product-decisions/human-seen/2026-10-03-2341-FIX2-decision-auth-draft.md)（sha256 `da5eb824…8b577f3442`；X-1 / X-2 / X-3 否，
放置 (a)，第 2 节全部纳入，KOS3527 改为 exit 2 并保留码号）；Decision [`PD-KOS-WORKSPACE-001-R2-FIX-2`](../product-decisions/KOS-WORKSPACE-001-R2-FIX-2.md)；AUTH [`AUTH-KOS-WORKSPACE-001-R2-FIX-2`](../authorizations/KOS-WORKSPACE-001-R2-FIX-2.md)。
merge 依据 `PD-KOS-WORKSPACE-001-PHASE-R2#M-S1..S9`；Assignment History 2026-10-04 12:10 与 12:24:40 条目为本节的记录来源。

### 1. 开始时的核对（12:27–12:28）

- 本地 `main` fast-forward 到 `origin/main` `19f61e2…`（12:27），工作树干净；分支 `kos-workspace-001/r2-fix-2-carried-batch` 自 `19f61e2` 创建（reflog 12:27:22），登记为 RES-21（`executor_clock`，T0 更正至多一次，预先披露）。
- [FX2] 原文 `cmp` 一致，sha256 与 Human 回复一致；AUTH 29 项 `artifact_bindings` 在 `19f61e2` 上逐项复算，29 / 29 一致（任何改动之前）。
- S9 合并后的事实（squash `19f61e2…` 12:24:40、`main` push run `37176920285`、最终 head 复跑 3 × `Ran 304 tests` OK、12:25:22 环境清单第二次检查、RES-20 `pr_ref`）取自平台 GET（box `/workspace/kw001/fix2-work/get/`，12:27:57–12:28:03）与 S9 工作目录，记入 Assignment History 12:24:40 条目。
- open 计数门：S9 只读复核已请求，S9 处置未确认，open ≠ 0；RES-20 删除与 FIX-2 merge 暂缓（History 12:10 条目）。

### 2. 第一个推送提交的 check 与 RES-21 T0 更正（12:34–12:43）

- `6455a22…` 推送 12:34:14–12:34:15（Auto-review 拦截一次后经批准卡片执行），PR #30 创建 12:34:16；activity `45390167336`（`branch_creation`，12:34:15）。
- check 全部 success：GitGuardian `111362759214`；run `37177391691`（12:34:19–12:35:22）：3.10 `111362761406`、3.12 `111362761513`。
- RES-21 T0 更正（`executor_clock` 12:27:22 → `platform_event` 12:34:15，一次）与 `pr_ref.number` 30；KOS3102 由此消除。
- open 计数：S9 两份复核到达（12 个 ID），open 12；RES-20 删除与 merge 继续暂缓。R2S9-04 的行号更正记在 Assignment History 12:34 条目。

### 3. 逐项结果（[FX2] 第 2 节；第 7 节第 7 项：已修、停止（原因）、评估结论）

提交：`851456a`（2.1）、`8e48fc8`（2.2）、`4ac1c49`（2.3）、`9344c70`（2.4）、`dfbe3bd`（2.5）、`151f38e`（2.6）、`0ea49f4`（2.7）、`dc65855` / `5061ff5`（2.4 / 2.5 放宽守卫测试，只追加）；记录 `6455a22`、`3cbb8eb`、`b007569` 与本提交。
check 与 CI 见 Assignment History 12:34、12:44–13:34、13:38–14:05 条目。

| 节 | ID | 结果 | 说明 |
|---|---|---|---|
| 2.1 | R2S4-05 KW 部分、R2F1-08 | 已修 | KW 公开 `extract_kos_record` / `extract_kos_record_file`（逐行抽取，与 `kos_validate` 同码同义：KOS2108 / 2110 / 2111 / 2112 / 2113 / 2114 / 2115 / 2116），`record_envelope_text` 与 `mask_kos_record` 改为经它取得，KC、KPC、KLC 的全部调用点随之改用；KLC 不再调用冻结模块的私有函数；`kos_validate.py` 未改。对照测试：截断、多个、嵌套、只在其他 fence 内等用例与 `kos_validate` 同输入同结果 |
| 2.1 | [S7R] (a) KOS3527 | 已修 | 码与 token 保留，退出映射 0 → 2，`UNVERIFIABLE_EXIT0_EXCEPTIONS` 为空；CR 表行与附注、TR 同步；“任何工具都不发出”的断言保留 |
| 2.1 | R2S4-06 KW 部分（KOS3517） | 评估，保持 1 | 见第 4 节 |
| 2.1 | S3-Q-05、S5-Q-09 | 已修 | S3–S6 追加段并入 `CODES` 码表正文（`S3_CODES`–`S6_CODES` 为其视图），main guard 为最后一个顶层语句；码、token、顺序与退出码除 KOS3527 外逐项不变（重排前后对照测试） |
| 2.2 | R2S4-04 / S4-Q-03 A-01 | 已修 | `--assignment-diff` 依赖的每个 `authorization_ref`（步骤行、`authorized_paths[]`、以 AUTH id 命名的 supplement）经 `kw.resolve_authorization` 解析；失败保留既有 `authorization_*` / `decision_source_unresolved` token，exit 2 |
| 2.2 | R2S4-04 去重 | 已修 | S4 逐字确认原文不再列在 `AUTH-…-S4-LEDGER-FIX` supplement 中（SUPP-1 第 6 项已覆盖 `human-seen/`） |
| 2.2 | R2S4-04 改名 | 停止 | 既有测试直接读取 `ALLOWLIST["supplements"]`，改名须改既有测试；保持已知限制（PL 第十一节） |
| 2.2 | R2S5-08 工具侧 | 已修 | 未匹配的已改 AUTH 记录只在 PL 第五节的字段级生命周期迁移下放行（`status`、`updated_at`、`consumption_state`、镜像行与追加说明），其余仍报 `path_outside_allowlist` 并写明原因 |
| 2.2 | FIX1-Q-01 QP4c；allowlist FIX-2 行 | 已修 | QP4c 被杀死；allowlist 只新增一个 `FIX-2` step 行，镜像 AUTH 第 5 节 scope，标注本 AUTH id |
| 2.3 | R2F1-01 / R2S5-02 剩余部分 | 停止 | 从记录 fail-closed 推出 trigger / closeout 会使既有 `--apply` 测试失败（fixture Assignment 为 `active`，行不必记录已合并的 PR）；改既有测试不在范围内；保持已知限制 |
| 2.3 | R2F1-02 | 部分修复 | 已修：只被 tag / notes 等非远端 ref 引用的提交计入未推送（`rev-list --branches HEAD --not --remotes --not --exclude=refs/remotes/* --exclude=refs/stash --all`）；两个 `git status` 探针带 `--ignore-submodules=none`；KC 与 KLC 的 git 子进程不继承 `GIT_*`（`GIT_DIR` 注入用例）。停止：`ls-remote` 核对过期 remote-tracking、逐个子模块递归（任一新探针都使既有测试 `test_fix1_clone_rows_require_clean_git_state` 的 fake git 序列失败） |
| 2.3 | FIX1-Q-01 cleanup 9 个 | 已修（测试） | QG16b、QB4c、QD1b、QD16c、QMNT2、QDEL1、QR8、QH6、QQ5 全部被杀死；测试未揭示代码缺陷，不需要 fail-closed 修复 |
| 2.4 | R2F1-03 / FIX1-Q-04 | 部分修复 | 已修：`--records-root` 须为相对路径、在 `--project-root` 之内，Profile 列出 `record_roots` 时须为其一，否则用法错误 64（伪造最简 Assignment、根逃逸、绝对路径用例）。停止：不带 `--assignment-id` 的非 read 操作解析 base 集合（既有测试以不带 id 的 boot / install 为通过用例），记录根绑定到默认分支提交 |
| 2.4 | FIX1-Q-01 lease 6 个；QL14 / QL15 / QL17 | 已修 | 先判定、后调用：记录加载有 `UNKNOWN` 诊断即不调用 adapter；QL8、QL14、QL15、QL17、QP1b、QO5b 全部被杀死，每个拒绝用例的 fake adapter 调用次数为 0 |
| 2.4 | R2F1-05 | 评估，不新增码 | 见第 4 节 |
| 2.4 | R2F1-06 / FIX1-Q-03、S7-Q-02 | 已修 | `FORWARDED_TOKENS` 列出实际转发的 4 个记录加载 token（KOS3419、3401、3402、3403；KOS3418 被过滤），守卫按实际发出的 token 枚举；CR KOS3418 行与转发附注、TR 同步 |
| 2.5 | FIX1-Q-07 / S7-Q-05 / S8-Q-02 工具侧 | 已修（只报不拦） | `--registration --branch` 输出 `branch_rewrites`：merge-base 起每个 first-parent 提交的 `created_at` / `created_at_source` 改动；分支内登记的行只有一次 `executor_clock → platform_event` 时为 `t0_correction`，其余为 `rewrite`；中间提交不可读为 `record_unreadable` exit 2；未改 schema，退出码不变。真实分支上的报告：RES-21 在 `3cbb8eb` 的一次 `t0_correction` |
| 2.5 | [S7R] (b) | 已修 | 谓词 3 的 `observed` 另记 `repository_body_raw_sha256` / `branch_body_raw_sha256` / `rules_body_raw_sha256` 与 `raw_body_sha256_basis`；注入观测写 `raw_body_sha256: "unavailable: …"`，不伪造。RES-20 删除前的辅助运行已带这三个值 |
| 2.5 | FIX1-Q-01 klc 4 个 | 已修 / 等价 | QK12、QK15、QK19 被杀死（QK15：分支首提交不可读、head 可读时既有代码已报 `record_unreadable` exit 2，不崩溃，测试锁住，不需要修复）；QK14 为等价变异（schema 要求 `pr_ref.number` 为 ≥ 1 的整数，非整数先报 `extension_schema_invalid`，调用点的整数检查不可达；有用例锁住） |
| 2.5 | R2F1-02 KLC 部分、R2F1-08 | 已修 | 同 2.3、2.1；KLC `mode_size` 改用共享抽取后，只在恰好一个 envelope 时计量（收窄，见第 7 节） |
| 2.6 | R2S7-01、S7-Q-01、S7-Q-06、R2S7-03 | 已修 | WR 第 3.2 节 clone 行 git 状态守卫行、第 6.3 节 base 集合解析与失败语义、第七节各行按实际结果更新并写明两项禁令状态；R2S7-03 按 X-1 否 |
| 2.6 | R2S7-02 来源注明；PL 第十一节；CR KOS3204 | 已修 | PL 第九节注明来源（[S6D] R2S6-10 / S6-Q-07、[S7D] G-4）；PL 第十一节 R2S4-04（改名停止）、R2F1-06、R2S5-08 行；CR KOS3204 行记录 R2F1-05 评估 |
| 2.6 | S7-Q-03 | 已修 | TR 断言“区段”列按码段、“来源”列等于 S3–S6 码表、退出码格严格为 `^[012]$`；R18 / R19 / R20 被杀死 |
| 2.6 | R2S7-05（可选） | 未纳入 | 默认不纳入，留给 R5 |
| 2.7 | R2S8-01 | 已修 | AT0 骨架 `"number": 1`（整数占位），AT0:131 改为“`head_sha` / `merge_commit` 合并前为 `null`，`number` 在 PR 创建后填写”；TP 断言三个骨架经三个 `evaluate_*` 无诊断 |
| 2.7 | R2S8-02 / S8-Q-04 | 已修 | TP 只把 main guard 移到末尾；TV 检查全部 `tests/test_*.py` 的 main guard 唯一且为最后一个顶层语句 |
| 2.7 | R2S8-03 (1) | 已修 | `has_tests` 限定为 `unittest.TestCase` 子类中的 `test_*` 方法；原 TV:122 的自测随之改写（[FX2] 允许的唯一一处） |
| 2.7 | S8-Q-01 | 已修 | TV 断言 fixture 每个 V-ID 的步骤等于 phase doc 该行 S 列的第一个步骤；fixture 未改，断言在现状下通过 |
| 2.7 | S8-Q-07 | 已修 | `referenced_ids` 的正则要求编号后为边界（`(?![A-Za-z0-9-])`），`V-CI-X` 不再产生伪 ID |
| 2.7 | R2S8-04 (1) | 已修 | HS:13 改为“lease 指针与持有数（…明细见 lease 文件 / reservation，不复制）或 none”，TP 断言 |
| 2.7 | S8-Q-03 | 已修 | TS 参数化负向对照 KOS2436（supersedes）、KOS2293（`--as-of` 晚于 `expires_at`）、KOS2290（sha 占位），每个在新的 scratch root 上；KOS2437 对照保留 |
| 2.8 | 记录 | 已做 | [FX2] 原字节、Decision 与 AUTH 记录、S9 处置与两份 S9 报告原字节、W 与 SUPP-1 第 5、6 项的记录 |
| — | X-1 / X-2 / X-3 | 否 | 不在本 AUTH 内：R2S5-04、R2S6-01 的 Profile 部分、`docs/project-adaptation.md` D-7、receipt 字段保持已知限制或待处理项 |

### 4. 评估结论

- **KOS3517 `tool_unavailable`（R2S4-06 KW 部分）：保持 exit 1。** 调用点：KC 的逐行探针与执行步骤（`lstat` / 清单 / 文件系统类型 / 打开文件探针、clone 与 worktree 的各 git 探针、分支行的 symbolic-ref / worktree list / ls-remote --tags / merge-base、task root 扫描、删除前复核与删除失败），KLC `--registration` 的 git `rev-list` / `merge-base` 失败。改为 2 时每个调用点仍 fail-closed（2 比 1 更严），
  但 `kos-cleanup` apply / dry-run 与 `kos-ledger-check --registration` 的既有测试断言的总退出码随之改变，不满足 [FX2] 第 2.1 节“测试全部通过”的前提；按该节保持 1，记为已知限制（CR KOS3517 行）。
- **R2F1-05 `lease_file_invalid`（KOS3204）三种来源共用一个 token：不新增码。** 三种来源：lease 文件不合 `kos-lease-file-v1`（`message` 为 schema 错误列表）、时钟回拨（`message` 以 `clock rollback:` 开头）、内部异常（`message` 以 `internal error <类型>:` 开头），
  调用方可按 `message` 前缀区分。专用 token 的利：机器可读、不依赖文本前缀；弊：须新增码（违反共同限定）、改 CR 与 TR 的计数与码段、对已有消费者是新的退出语义。结论：保持 `message` 前缀约定，CR KOS3204 行写明；没有改代码。
- **QK14、G16 等价：** QK14 见第 3 节；G16 去掉 KLC `mode_size` 的 `fences != 1` 条件不改变行为，因为共享抽取在 `fences` 不为 1 时不返回 `payload`（`payload is None` 已覆盖），属冗余的防御条件。

### 5. 测试

- 本地每次推送前 3.10.21 / 3.12.14 / 3.13.5 全套通过：304（基准）→ 312（`851456a`）→ 319（`8e48fc8`）→ 331 → 340 → 349 → 353 → 359 → 360 → **362**（`5061ff5`）；托管 3.10 / 3.12 每个提交 success（Assignment History）。直接以脚本运行每个 `tests/test_*.py` 的测试数等于 discovery。
- 测试只追加，例外如实列出（第 8 节）：TP main guard 的移动、TV:122 自测的改写、2.1 的码表重排，以及 KOS3527 映射改变后三个既有断言的同步（第 8 节第 1 项）。

### 6. 变异（[FX2] 第 7 节第 2 项）

- 方法：`git archive <提交>` 的副本放在可执行目录，未变异对照先行且通过，每个变异单独一份新副本；脚本 box `/workspace/kw001/fix2-work/mutate.sh`，变异清单 `mut-fixq01.spec`、`mut-final.spec`。最终树 `5061ff5`（之后的提交只改记录）。
- FIX1-Q-01 的 20 个：19 个被杀死，QK14 等价（日志 `mutation-fixq01-final2.log`，14:06–14:08；`b007569` 与 `dc65855` 上的两次结果相同）。
- 其余 32 个（`mutation-final2.log`，14:04–14:06）：R18 / R19 / R20、m13、V12 / V13、S8-Q-07 边界、TP guard、AT0 / HS / TS 放宽，以及每个新守卫的放宽变异（KW 未闭合 / 多个 / 嵌套、KOS3527 映射、KPC A-01 / 字段级 / 迁移、KC `GIT_*` / 子模块 / tag、KL 绝对路径 / Profile 列表 / 先判定 / 转发 token、
  KLC `GIT_*` / T0 分类三种 / 中间提交不可读 / 注入原因）：31 个被杀死，G16 等价。每个 killed 都核对过失败断言与变异相关。
- 中途存活后补测试的放宽变异：G11（`0ea49f4`）、t0dir、rwunread（`dc65855`），补测试后在最终树上被杀死；只追加测试，未改代码。

### 7. 范围、台账与环境

- 范围、码表、scratch-root 校验、T3 reconcile / `--consistency` / `--registration`、环境清单第一次检查：见 Assignment History 2026-10-04 14:10 条目。`--assignment-diff --step FIX-2 --supplement SUPP-1` 只作辅助（输出 box `/workspace/kw001/fix2-work/assignment-diff-<head>.json`），以人工核对为准。
- RES-20 已按 T1 删除并写回（History 14:08 条目）；RES-21 在第一个推送提交中登记，`3cbb8eb` 一次 T0 更正与 `pr_ref.number` 30。

### 8. 偏差、停止项与已知限制

1. **既有断言的同步（D-13 (a)）：** `851456a` 改了 `tests/test_kos_ledger_check.py` 与 `tests/test_kos_plan_check.py` 中各一处对 `UNVERIFIABLE_EXIT0_EXCEPTIONS == {"KOS3527"}` 的断言，以及 TR 中退出码计数（`2` 30 → 31，`0` 3 → 2）与 exit-0 集合的断言。
   这些断言在 [FX2] 要求的 KOS3527 映射改变后必然为假；改为更严的等价断言（集合为空，并断言 KOS3527 映射为 2），没有删除或放宽。[FX2] 共同限定要求“码表变化同步 TR”，未点名另两个文件，按偏差列出。
2. **KLC `mode_size` 的收窄：** 改用共享抽取后，多个或未闭合 envelope 不再被计量（`record_unreadable`），比原正则更严。
3. **第一个提交的 KOS3102：** `6455a22` 中 RES-21 尚无 `pr_ref`，`--consistency` 报 KOS3102，已预先披露，`3cbb8eb` 消除（[S9D] G-2 解释的形态）。
4. **History 补记顺序：** 12:10 与 12:24:40 条目在 FIX-2 PR 中追加，排在 S9 各条目之后，标注为补记；12:10 条目标题“FIX-2 开始”的澄清见 13:30 条目（P2 4176164453）。
5. **`4ac1c49` 的提交身份：** author / committer 为 `t <t@x>`（见 History 12:44–13:34 条目），未改写（须 force-push 与 Human 确认）。
6. **停止项（保持已知限制）：** R2S4-04 改名；R2F1-01 / R2S5-02 trigger 与 closeout 绑定；R2F1-02 的 `ls-remote` 与子模块递归；R2F1-03 不带 `--assignment-id` 的 base 集合解析与默认分支绑定。原因均为“须改既有测试”，不在范围内。
7. **未改的过时文字（不在 [FX2] 第 2.6 节清单内，如实列出）：** WR 第五节“raw sha 待 FIX-2 在 schema 允许时补”（约 WR:200）、WR 第 6.4 节“评估由 FIX-2 做”（约 WR:277–278）、PL 第五节“工具侧 FIX-2”（约 PL:89–90）、WR 第五节 T0“只能人工”；
   TP 中“defined after the __main__ guard”的注释（main guard 已移到末尾，[FX2] 只允许移动 guard 与追加断言）。由后续步骤更正。
8. **最终 head 上的复跑与环境清单第二次检查**在 merge 前做，结果在 box，由下一个记录 PR 补记（与 S9 相同的做法）。

### 9. 合并后 T3 与 F-6 record-only PR（REC-2；2026-10-05；分支 `kos-workspace-001/r2-rec-2-fix2-t3`，基准 `fe6cb9a8fcb2cb9233b65d58a0a58a3544e142c4`）

- FIX-2 合并（squash `fe6cb9a…`，2026-10-04 16:13:32 +08:00）起算的 T3 期限 2026-10-05 16:13:32 +08:00。只读 reconcile 于 2026-10-05 11:03:32–11:03:47 在 `main` `fe6cb9a` 上执行：exit 0，RES-1..21 无漂移，无 `unregistered`
  （box `/workspace/kw001/f6-work/reconcile-run1.json`，sha256 `8d663345b5f3ea813205998dc8e3ac155a61c60e7a36eb1c50f1c5954e141589`）。按 [T5] F-6 开出本 record-only PR（RES-22，`#M-REC`，只改 W）。
- FIX-2 findings（270 个 ID，open 15）的处置原文待 Human 确认；确认前本 PR 不合并。合并后事实、Human 16:12 原话、RES-21 `pr_ref` 与 RES-22 登记见 Assignment History 2026-10-04 16:12–16:14 与 2026-10-05 11:03 条目。
- `--size`：改动前 52225 字节；改动后 52863 字节（预算 49152，上限 65536；停止阈值 61440）。

## S10：R2 收尾记录 PR（2026-10-08；分支 `kos-workspace-001/r2-s10-closeout`，基准 `303e4399e628e7bef7131211effa220703cf3269`）

依据：Human 2026-10-08 15:08 +08:00 逐字确认的 S10 执行草案 Rev 2（[`human-seen/2026-10-08-1455-S10-execution-draft-rev2.md`](../product-decisions/human-seen/2026-10-08-1455-S10-execution-draft-rev2.md)，sha256 `632f2d513df8524c08cc32258de5d5d4c626ea160d0ff1e9860e8a27b6d054b2`）
与 CL-FIX Decision + AUTH Rev 2（[`human-seen/2026-10-08-1455-CL-FIX-decision-auth-draft-rev2.md`](../product-decisions/human-seen/2026-10-08-1455-CL-FIX-decision-auth-draft-rev2.md)，sha256 `0d2fcdd239f92174bd6e280a8e3f833b8f595b858f5a3fd6c9b636f4a965eac9`）；
R-b findings 处置（sha256 `6b22bfbab27997691adf0ec9ca0806efba4fd6cd74069988d92246596bd25af1`，Human 2026-10-08 14:54 确认）。原话、Q / C 作答与逐项内容见 Assignment History 2026-10-08 10:27–10:29 与 15:08 条目。

### 1. 开始时的核对与第一个提交（c1）

- `origin/main` = `303e439…`；远端分支只有 `main`、RES-21 @ `76bac97…`、RES-22 @ `cd57f14…`；无打开的 PR；`env | grep ^GIT_` 为空。CL-FIX AUTH 的 7 项 `artifact_bindings` 在分支起点复算一致（15:10）。
- 分支自 `303e439` 创建（reflog 15:10:30），c1 登记为 RES-23（`executor_clock`；KOS3102 `$.rows[RES-23].pr_ref` 预先披露，下一提交写 `pr_ref` 并一次更正 `created_at`）；有界类别 15 / 15。
- c1 内容：9 份原字节落库（`cmp` 一致）；DS“§6 追加 16 / 17”与 review 索引追加；RES-22 `pr_ref` 补齐（GET `pulls/31`）；`AUTH-KOS-WORKSPACE-001-R2-FIX-2` 标 `consumed`；CL-FIX Decision / AUTH 与 RB-ACCEPT 三份新记录；`CHANGELOG.md` `Unreleased` 4 处更正；
  F-6 未带上的 W 内项、G-1 裁定、G-2、G-3 说明、RB-ORC-01、open 计数（288，open 0）与 squash 汇总的 History 追加；`current_phase` 与 Current Status 同步（Stage dependencies 按 Q-3 不改）。
- `--size`：改动前 53005 字节；c1 后 52874 字节（预算 49152，上限 65536；停止线 61440）。
- c1 的本地测试、`--consistency`、`--registration`、`--assignment-diff` 与 hosted check 的结果在下一提交补记。

### 2. c1 的 check 与 RES-23 T0 更正（c2）

- c1 `ca38a32…` 推送 15:17:41–15:17:42；PR [#32](https://github.com/shchnk1103/kos-agent-kit/pull/32) 15:17:50；activity `branch_creation` 15:17:42。c1 的 check：GitGuardian `113196443014`、run `37742564290`（3.10 `113196439758`、3.12 `113196439546`），全部 success。
- c1 本地：3 个解释器各 `Ran 362 tests` OK（`dirty=0`）；`--consistency` exit 1（仅 KOS3102 RES-23，预先披露）；`--assignment-diff`（辅助）exit 1，仅 3 条 KOS3308（Q-7）；`--registration` `registered_in_first_commit: true`，仅已知 RES-2 KOS3116。
- c2：RES-23 `pr_ref` `{32, null, null, Q-6}` 与 `created_at` 一次更正为 2026-10-08T15:17:42+08:00（`platform_event`）。`--size`：c2 后 53061 字节。详见 Assignment History 2026-10-08 15:17 条目。

### 3. 记录类核对、收尾确认、删除与写回（c3）

- 两条 lane 的只读记录类核对（AR 通过；QR 按 merge 目的满足）由 `4866bd4` 记入 History（run `37744278789` success）；新增 3 个 ID 按 Human 2026-10-08 15:40 +08:00 确认的处置（sha256 `2117f893…c44b`）结案，291 个 ID 中 open 0。AR、QR 与处置原文不在 S10 落库（G-4 (3)）。
- 同一确认中的 R2 收尾确认之后：RES-21（before `76bac97…`）15:42:34–15:42:35、RES-22（before `cd57f14…`）15:43:03–15:43:04 按 BDA 删除；谓词 1–6 人工核对通过，branches GET 404，activity `branch_deletion` 的 `before` 与原话一致。
- 写回提交：两行 `released`（receipt）；BDA、CL-FIX AUTH 标 `consumed`；R2A 按 Human 2026-10-08 15:58 的 R2A 裁定（R-1 (b)）保持 `active` 至下一阶段 Entry（X7 偏离；validator 的 V-TPL-1 scratch 测试要求顶层引用的 AUTH 为 `active`）；phase exit reconcile RES-1..23 无漂移；`--timeliness` exit 1，唯一阻止项 KOS3106（PR #23 / T5-REC-1），按 R-b 处置 G-1 X6 视为满足；环境清单自 2026-10-04 16:13:06 起（含 10-06 平台 apt 事件与 10-07 `/home/box` 更新，单列）。
- `--size`：写回提交 55009 字节（停止线 61440）。详见 Assignment History 2026-10-08 15:43 与 15:55 条目。
