# KOS-WORKSPACE-001 阶段 R2 phase doc 批准确认草案（供 Human 逐字采纳）

**摘要：** 本文件是 `PD-KOS-WORKSPACE-001-PHASE-R2` 的批准确认原文，供 Human 通读后逐字确认。确认后：
- 批准 R2 phase doc Rev 4（按下面第 1 项的 path + sha256 + blob 绑定）；
- 按下面各项选定 D-1..D-14；
- 授权 S0b、S1–S9 与 record-only 写回 PR 的 merge 条款，各条可以单独撤回；
- 签发 R2 阶段 AUTH 与分支删除 AUTH，AUTH-PLAN-2 标 `consumed`；
- 一次性授权按 §4.2 例外删除 RES-8（S0a 分支）。

两轮复核中新提出、但不改文件字节的收窄条件，列在第 11 项。本确认不包含对记录写回方案 Rev 2（sha256
`48933891bec453d34e48297f4a9e37a5ce5ad21d9d89fc2701fd647ac6ed934b`）的确认：那一项须另行确认，且 S0a 须在 2026-10-01 11:15 +08:00 前合并；
S0b 只能在 S0a 合并之后开出。

**确认方式：** 回复中逐字写出“确认 R2 批准确认草案 `2026-09-30-R2-approval-proposal.md`，sha256 `<本文件完整 sha256>`”，并写明时间与时区。
第 8 项的两个值须由您逐字写出或改写。任何一项如需修改，请直接写出修改后的原文，Executor 会据此另出新版本，并重新计算 sha256。

复核依据（不绑定）：R-a round 4 Architecture `01ee052a55a20beddbf07947d28ac9bad85adf3449110583d8de13ca848c229a`（Pass with conditions），
Quality `62d81d9cd81ba296da43982633e3cd49174bd602dc7093827dfcba3321d3e966`（Bounded Pass with conditions）。两份均认为 Rev 4 可按原字节绑定。

---

## 1. 绑定
- 批准对象：`docs/design/kos-workspace-001-phase-R2.md`，sha256 `7e46d4411e407a3ef381417129dc21daf7f91cd11fc837152df44c78cc395b55`，
  git blob `622aaf020763313bc68dc533be49d86a54561693`（phase doc Rev 4）。S0b PR head 上该文件的字节须与此逐字节相同，否则本确认不适用。
- 本确认所确认的规则位于上述 phase doc 与本文件，两者均以完整 sha256 识别（CO-Q-03）。下文“§x”均指该 phase doc 的章节。

## 2. D-1..D-14 的选择
- **D-1 (A)：** 承载分支按 §4.3 T0–T5 处理。合并时保留分支，由下一 PR 删除并写回；从删除到写回合并不超过 24h，逾期则以 record-only PR 写回；台账外删除自删除时刻起算；破限时暂停全部 merge 条款并交 Human。无终端例外。
- **D-1b (i)：** D:220 读作“合并后 24h 内执行 reconcile”，报告随下一个记录 PR 落库。
- **D-2 (b)：** 采用第 3 项的三条 merge 条款。
- **D-3 (i)：** AUTH-PLAN-2 标 `consumed`；R2 AUTH `supersedes_ref: null`。
- **D-4：** R2 AUTH 的 `action` 为 `phase_execution`；`expires_at` 见第 8 项。
- **D-5 (i)：** 按第 4 项签发分支删除 AUTH。RES-8 按第 6 项例外处理。
- **D-6：** 命名如下：
  - 登记表 `ops/contract-registry.md`；
  - 诊断码 `KOS3xxx` + snake_case token；
  - 工具只支持 `"1.0"`，`"1.0-proposed"` 只在只读模式下经 `--accept-proposed` 读取；
  - `kos.planning` 新增 `authorization_history`、`phase_docs`；
  - lease 工具为 `scripts/kos_lease.py`（别名 `kos-sim`）。
- **D-7 (a)：** 授权 `.github/workflows/tests.yml`（action 以 SHA 固定，含新增 `actions/setup-python`）与 `docs/project-adaptation.md` 的最小澄清，并列入 R2 AUTH scope。
  `README.md` 一行索引【建议授权；若不授权，从 S9 删除】。
- **D-8 (a)：** 归档用 tar + gzip，zstd 可选。
- **D-9 (a)：** Human 确认回退规则作为 F-01 的可选规则，不设为默认。
- **D-10 (a)：** cleanup 固定下限保持设计的 18 个；`tag` 进模板与本 Assignment 的 AUTH。
- **D-11 (a)：** 本地分支判定恢复 D:393。
- **D-12 (a)：** 打开文件守卫严格：非全局可见即 `tool_unavailable`。
- **D-13 (a)：** 见第 5 项。
- **D-14 (a)：** 见第 7 项。

## 3. merge 条款（D-2 (b)）
每条都可以由 Human 书面撤回，自撤回写出时起生效，不影响已完成的 merge。每次 merge 前，须满足 §3.1 的全部条件（含 §7.4 第 9 项的未处置 finding 计数为 0），
并记入该 PR 的 History，任一不满足即停止。T5 破限时，三条同时暂停。revert、S10 与任何 `--delete-branch` 都不在条款内。
- **M-S0b：** 授权 S0b 批准记录 PR squash-merge。分支处理：合并时保留，由下一个 PR（S1）按 §4.3 T1 删除。
- **M-S1..S9：** 授权 S1–S9 各 PR 依次 squash-merge，每个 PR 的内容限于 §3.2 该步文件列与 W。分支处理：合并时保留，由下一个 PR 按 §4.3 T1 删除。
- **M-REC：** 授权 §4.3 T2 / T3 所需的 record-only 写回 PR squash-merge。分支名 `kos-workspace-001/r2-rec-<n>-<slug>`，只改 W。分支处理：合并时保留，由下一个 PR 按 §4.3 T1 删除。

## 4. `delete_task_remote_branch` 合同与分支删除 AUTH（D-5 (i)）
- **采纳 §4.2 原文，** 包括：
  - AUTH 形态；
  - 执行前谓词 1–6，含谓词 3 的 403 规则；
  - 固定下限 exclusions 11 个：`default_or_protected_branch`、`pr_not_merged`、`remote_head_mismatch`、`other_task`、
    `row_outside_snapshot_or_bounds`、`path_not_in_ledger`、`force_flags`、`cleanup_task_resources`、`merge`、`tag`、`release`；
  - 不带 force 类参数的删除；
  - receipt；
  - 残余竞态，以及删除后按 activity API `before` 复核。
- **签发 `AUTH-KOS-WORKSPACE-001-R2-BRANCH-DELETE`，形态按 §8.2：**
  - 仓库 `github.com/shchnk1103/kos-agent-kit`；
  - 白名单为空；
  - 有界类别：`kind: branch`、`release_trigger: pr_merge`、`owner` 属本 Assignment、ref 前缀 `kos-workspace-001/r2-`，至多 15 行；
  - merge 授权列表 = M-S0b、M-S1..S9、M-REC，S10 不在内；
  - binding = S0a squash commit 上台账 `rows` 的规范化 digest（§7.4 第 3 项）；
  - extension `version` 为 `"1.0-proposed"`；
  - `supersedes_ref: null`；`expires_at` 见第 8 项。

## 5. trigger 效果（D-13 (a)，照录 §6.3）
> 处置前不得据以签发新授权。对**已签发**的 R2 AUTH：finding 指向本 phase doc、R2 AUTH、分支删除 AUTH、共享库（S2）或台账规则时，R2 AUTH 对后续全部 merge 为 `UNKNOWN`，直至 M-03 处置；只指向单个子步骤时，只暂停该步。“指向何处”由提出 finding 的 lane 认定；不能认定时按前者处理。

`architecture_review_findings`、`quality_review_findings` 的效果同上，只限对应的 lane。

## 6. RES-8 一次性例外（对 D:337–338）
- **范围：** 仓库 `github.com/shchnk1103/kos-agent-kit`。ref 为 **`refs/heads/docs/kos-workspace-001-r1-writeback`**，RES-8 行 `locator` 应为
  `origin:docs/kos-workspace-001-r1-writeback`。S0a 须以此分支名推送。
- **主来源：** Human 对记录写回方案 Rev 2（`48933891bec453d34e48297f4a9e37a5ce5ad21d9d89fc2701fd647ac6ed934b`）第 6 项的逐字确认，记于 S0a History。
- **替代判据：**
  - 谓词 4：S0a PR `merged: true`，且 `head.sha` 等于 RES-8 登记的 head，加上上述 Human 确认；
  - 谓词 6：本确认中的明示授权句；
  - 谓词 1 的“白名单 / 有界类别”与谓词 2 的“AUTH 所列仓库”：按本项“范围”核对；
  - 谓词 1 的其余条件与谓词 3、5 不变；
  - 以上原文写入 receipt。
- **时点：** 只在 S0b 全部 check 绿之后、S0b 合并之前执行；从删除到 S0b 合并不超过 24h。
- **失效条件（任一成立时，RES-8 保持 `live`，另请 Human 授权）：**
  - S0b 未获批准；
  - 方案 Rev 2 被取代或撤回；
  - S0a 未合并；
  - RES-8 远端 head 与登记值不符；
  - `main` 上 RES-8 的 `locator` 与上面的 ref 不逐字相等。
- **不构成先例：** 此后一切远端分支删除都须经 §4.2 的 AUTH。
- **明示：** 授权按 §4.2 例外删除 RES-8。

## 7. 删除依据（D-14 (a)）
本 Assignment 的删除与白名单判定，以 §7.4 人工核对为权威依据；工具输出（`--accept-proposed`，`non_authoritative`）只作辅助证据。二者不一致即停止。

## 8. `expires_at`【建议值，请 Human 逐字确认或改写】
- `AUTH-KOS-WORKSPACE-001-R2`：`2026-12-31T23:59:59+08:00`
- `AUTH-KOS-WORKSPACE-001-R2-BRANCH-DELETE`：`2026-12-31T23:59:59+08:00`

## 9. AUTH-PLAN-2
`AUTH-KOS-WORKSPACE-001-PLAN-2` 在 R2 AUTH 签发时标 `consumed`；这次替换写入 History 与 `kos.planning.authorization_history`。

## 10. 已写入 phase doc 的收窄条件（重申）
- **R2A-23：** 删除后按 activity API 的 `before` 复核。
- **R2A-24：** 每次 merge 前，未处置 finding 计数须为 0（§3.1、§7.4 第 9 项）。

## 11. 追加收窄条件（round 4；不改被绑定字节，与 phase doc 同等约束）
- **N-1（R2A-27，谓词 3 的 403 规则）：**
  1. 只适用于端点 `GET repos/<owner>/<repo>/rules/branches/<b>`；
  2. 状态码须恰为 403，`message` 与 “Upgrade to GitHub Pro or make this repository public to enable this feature.” 整串相等，不接受子串或前缀匹配；
  3. 同一会话中另行只读 GET 仓库，须 `private: true` 且 `owner.type: User`，否则 `UNKNOWN`（退出 2）；
  4. 分支 `protected: false` 另行核对；
  5. 状态码与完整响应体（含 `documentation_url`）写入 receipt；
  6. 仓库转为公开、转入组织，或该端点返回 200 时，本规则失效，只按常规路径判定。
  平台措辞若有变化，只能通过 phase doc 修订并经 Human 采纳后更新，不得临时另作解释（R2D4-Q-05）。
- **N-2（R2A-28，activity API 复核）：** 取 `timestamp` 不早于本次删除时刻的最早一条记录。查不到时，在 T2 的 24h 窗口内至少间隔 5 分钟重试一次，仍查不到，才写“事后 SHA 不可验证”。
  查询 URL 与响应原文写入 receipt；`ref` 不符按查不到处理，`before` 不等于 `head_sha` 按 `release-failed` 处理（R2D4-Q-04 (a)）。
- **N-3（R2A-29）：** S7 的通用合同只写“托管平台明确表示 ruleset 功能不可用时的判定方法”，不硬编码 GitHub 的 403 原文。具体字符串放在 S2 的平台常量表中，由 R-b 核对。
- **N-4（R2D4-Q-02）：** §7.4 第 9 项的计数范围为 Architecture 与 Quality 两条 lane 的全部 finding，不论独立性认定是否已作出。
- **N-5（R2D4-Q-03）：** 谓词 3 中 `branches/<b>` 的 GET 若返回非 200，一律 `UNKNOWN`（退出 2）。
- **N-6（R2D4-Q-01）：** V-L01-25 的测试须逐项覆盖以下情形：
  - 逐字 403 → 成立；
  - 其他 403 → 退出 2；
  - 404 → 退出 2；
  - 5xx → 退出 2；
  - 200 且为空 → 成立；
  - 200 且非空 → `branch_rules_present`，退出 1。
- **S0b 处置义务：** S0b 须在处置记录追加 §6 追加 3 中，按 M-03 处置 R2D4-Q-01..05，以及 R2A-27..29。处置方式为“由本确认 N-1..N-6 采纳”，不改 phase doc 字节。
  未处置前，§7.4 第 9 项计数不为 0，S0b 不得 merge。

## 12. 审阅独立性（CO-Q-05②）
【建议】将 R-a round 1–4 的 Architecture 与 Quality 审阅认定为两条 required-independent lane，并记录所披露的限制：各 agent 运行在同一共享主机上，使用同一 GitHub 账号
`shchnk1103`。记录类闭环核对不要求独立性认定；R-b 审阅届时另行认定。

## 13. 不包含的内容
本确认不确认记录写回方案 Rev 2，不授权 S0a、S10 的 merge，不授权任何 revert，也不授权 tag、Release、`VERSION` 或修改 adopter；这些事项各需另行授权。
