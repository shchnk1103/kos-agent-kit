# KOS-WORKSPACE-001 R2 S4：kos_ledger_check.py 修复范围的新 Decision 与新 AUTH（供 Human 逐字确认）

**摘要：** S4（PR #22）必做第 2 项（S3-Q-02 = R2S3-06，`--registration` fail-open）与第 6 项（R2S3-05，分支名 URL 编码）要改 S3 交付文件 `scripts/kos_ledger_check.py`，它不在 S4 文件列，也不在 S5–S9 任何一行。按 Decision 2（S2 处置，不得再以补充条款扩大范围），本文件以**新 Decision + 新 AUTH** 把这两个文件加入 S4，不是对任何既有 Decision、AUTH 或处置文本的补充条款。

**确认方式：** 回复中逐字写出“确认 S4 ledger 修复 AUTH 原文 `2026-10-01-1310-S4-ledger-fix-AUTH.md`，sha256 `<本文件完整 sha256>`”。确认时间以聊天时间戳为准，记为 +08:00。任何一项如需修改，请直接写出修改后的原文，另出新版本并重新计算 sha256。

---

## 1. 新 Decision
- **record_id：** `PD-KOS-WORKSPACE-001-R2-S4-LEDGER-FIX`，`status: accepted`，`parent_refs` 为 `KOS-WORKSPACE-001` 与 `PD-KOS-WORKSPACE-001-PHASE-R2`。
- **决定：** 选项 A。只为修掉 S3-Q-02 / R2S3-06 与 R2S3-05，把 `scripts/kos_ledger_check.py` 与 `tests/test_kos_ledger_check.py` 加入 S4（PR #22，分支 `kos-workspace-001/r2-s4-plan-check`，RES-13）的允许文件。
- **对 S3 处置文本（sha256 `d7fe1d2ed51102fef015d0b8c305c2dc8cfafdb0087d47470a6ecb9f6a7b4288`）的效果：** 其 S4 条件中“S3 交付文件零 diff”只对第 2 节列出的改动例外，其余条件不变。该文本本身不改字节。
- **不覆盖：** S3-Q-04 的代码部分（`prior_token` 保留）与 S3-Q-06 的脚本 docstring 更正，仍保持 carried，另行裁定；S3-Q-05 与 S7 承接项不变。

## 2. 新 AUTH：`AUTH-KOS-WORKSPACE-001-R2-S4-LEDGER-FIX`
- **action：** `phase_execution`；**target：** `KOS-WORKSPACE-001`；**decision_source：** `PD-KOS-WORKSPACE-001-R2-S4-LEDGER-FIX`；**supersedes_ref：** `null`；**consumption_state：** `unconsumed`。
- **issuer_role：** `Human Product Owner DoubleShy0N acting as Product Lead`（逐字等于 Assignment `responsibilities.product_approver`）。
- **issued_at：** Human 确认本文件的聊天时间（+08:00）；**expires_at：** `2026-10-03T23:59:59+08:00`。
- **artifact_bindings（`kind: sha256`）：**
  - `docs/design/kos-workspace-001-phase-R2.md`：`7e46d4411e407a3ef381417129dc21daf7f91cd11fc837152df44c78cc395b55`
  - `scripts/kos_ledger_check.py` @ main `a10cad9a3dfc94bbd5363a55a27178c6ffb575a9`：`10b3bc7e14f14bf5ad58133bec308a3efff7329d05f6fef3ceb3f782e7c026b7`
  - `tests/test_kos_ledger_check.py` @ main `a10cad9a3dfc94bbd5363a55a27178c6ffb575a9`：`f8ca7c00966dfddae5aa16e22b19ac42bac309ce38495491ac66653337836dca`
  - 若 PR #22 改动前这两个文件的字节与上述不同，本 AUTH 不适用，Executor 停止。
- **scope（逐字写入记录）：** "KOS-WORKSPACE-001 phase R2 sub-step S4 only (PR #22, branch kos-workspace-001/r2-s4-plan-check): in addition to the S4 file list of docs/design/kos-workspace-001-phase-R2.md section 3.2, (1) scripts/kos_ledger_check.py limited to making ledger_rows_at fail closed when git show fails (an empty result only when git ls-tree proves the path is absent at that commit; every other failure is unreadable and --registration exits 2 with an existing token, never silently passing) and to URL-encoding the branch name in the GitHub API paths of branch() and branch_rules() (urllib.parse.quote with safe='/'), with no other behavior, signature, exit code, diagnostic code or token change; (2) tests/test_kos_ledger_check.py limited to appending tests for those two fixes, with no existing test removed or weakened; (3) the S4 row of tests/fixtures/kos_plan_r2_allowlist.json may list those two paths, annotated with this authorization id; plus the R2 records of this change under the W allowance; merge only under PD-KOS-WORKSPACE-001-PHASE-R2#M-S1..S9 after the section 7.4 open-finding count is 0"
- **exclusions（逐字写入记录）：** `core_change`、`record_schema_v1_change`、`validator_default_change`、`required_mode_enable`、`adopter_change`、`host_or_environment_action`、`real_environment_operation`、`cleanup_task_resources`、`remote_branch_delete`、`version_change`、`merge`、`tag`、`release`、`tool_or_runtime_install`、`worktree`、`registry_or_diagnostic_code_change`、`other_s3_deliverable_change`。
- **revalidation_triggers：** `scope_changed`、`authority_revoked`、`baseline_changed`、`phase_doc_digest_changed`、`independent_review_findings`。

## 3. 落库方式
- Human 逐字确认后，Executor 在 PR #22 中：
  - 把本文件逐字落到 `docs/product-decisions/human-seen/2026-10-01-1310-S4-ledger-fix-AUTH.md`；
  - 新建 Decision 记录 `docs/product-decisions/KOS-WORKSPACE-001-R2-S4-ledger-fix.md` 与 AUTH 记录 `docs/authorizations/KOS-WORKSPACE-001-R2-S4-ledger-fix.md`，字段与第 1、2 节一致；
  - 在 Assignment History 与 R2 evidence record 中追加指针。按 W 限制，**不**改 Assignment 顶层 `authorization_refs`；A-01 链为 Assignment History → 本 AUTH → `decision_source`。
- 既有的 `AUTH-KOS-WORKSPACE-001-R2`、`AUTH-KOS-WORKSPACE-001-R2-BRANCH-DELETE`、phase doc 与 S1–S3 处置文本均不改字节。
- **消费：** PR #22 squash-merge 后本 AUTH 即用尽；在下一个记录 PR（S5 PR 或 `kos-workspace-001/r2-rec-<n>-<slug>`）中标 `consumed`。

## 4. S4 继续执行的条件
- 修复与测试只按第 2 节 scope；`swift-format` 不适用（无 Swift）。CI 在 3.10 / 3.12 / 3.13 全绿。
- R2S3-05、R2S3-06、S3-Q-02 标 resolved，§7.4 第 9 项 open 计数为 0；`--assignment-diff` 辅助输出与 §7.4 人工核对一致，不一致即停止。
- **分支处理：** 合并时保留 S4 分支（RES-13，由 S5 删除并写回）；RES-12（`kos-workspace-001/r2-s3-ledger-check`）按 T1 用 `git push origin --delete` 删除，删除后以 activity API 核对 `before` 等于 `d4b2b7f8c879bdbdc8978bb5f9dc550ed5226d3c`。
- T3 reconcile 须在 2026-10-02 11:48:05 +08:00 前到 main；S4 赶不上则开 record-only PR 落 T3。
- 合并后停在 S5 之前，请两位 reviewer 做 S4 只读复核。
