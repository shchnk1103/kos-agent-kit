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
