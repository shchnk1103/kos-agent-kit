# KOS-WORKSPACE-001 R2 S4 findings 处置（供 Human 逐字确认）

**基线：** S4 已 squash-merge 进 main `1b8aa1ce7e90777efed789f5c0f0a4aa01474161`（父 `a10cad9`），最终 head `5a74d66`，合并 2026-10-01 14:16:43 +08:00。

**两份只读复核（均不绑定文件字节）：**
- Architecture：Pass with conditions，无 Major、无 Blocker。报告 `R2-S4-verification-architecture.md`，sha256 `710ce285d22005e5b867943edb378aeb2431d67dddba85f03e4f5e1c8bd6c99c`。
- Quality：Bounded Pass with conditions，无 Blocker。报告 `R2-S4-verification-quality.md`，sha256 `1ebe05190a830439aa5d809e4b96988c6c845e11d1f56bfaa42afda47021b870`。
- 两份报告在 S5 记录 PR 中逐字节落库。

**确认方式：** 回复中逐字写出“确认 S4 findings 处置 `2026-10-01-1442-S4-findings-disposition.md`，sha256 `<本文件完整 sha256>`”。确认时间以聊天时间戳为准，记为 +08:00。任一项要改，直接写出修改后的原文，另出新版本重算 sha256。

---

## 1. 需要你拍板的项（Human 决定）

- **D-A（S4-Q-01，3.13 的 CI）：** human-seen 1310 第 37 行要求 CI 在 3.10 / 3.12 / 3.13 全绿；托管 CI 实际只有 3.10 / 3.12（各 172 测试全过），3.13 只在本地 3.13.5 验证（托管 runner 无 3.13，`tests.yml` 不可改）。**拟请你追认**：接受「3.13 本地验证 + 3.10/3.12 托管 CI」为满足该条，并在记录中标明此偏差。
- **D-B（R2S4-02 / S4-Q-09，websockets 安装）：** box `~/.local` 在 12:35:20 被用户级 `pip` 装了 `websockets 17.1`。执行方声明**不是它所为**（S4 全程无 `pip/pipx/uv`，只读未改仓库），时间线与另一 agent 的「有价值邮件快报」定时任务（每小时第 32 分触发、用 box 浏览器读 QQ 邮箱，websockets 常用于 DevTools 驱动浏览器）吻合，推断为该任务所装。仓库无任何代码 import 它，托管 CI 为干净环境、不含此包，**对 S4 已落库产物与 CI 结果零影响**。**拟请你决定**：(i) 认定非执行方所为、不升级为违规；(ii) **不卸载**（该包很可能正被邮件任务使用，卸载可能影响其 QQ 扫描）；(iii) 今后在环境检查里加入「已安装包清单」而不仅查 worktree（Quality C-2 / Arch C-2）。
- **D-C（S4-Q-03 / R2S4-04，allowlist supplement）：** 执行方在 `kos_plan_r2_allowlist.json` 除「S4 行」外，按 SUPP-1 式加了一条 supplement 覆盖三份新记录文件，使 `--assignment-diff` 与人工核对对上。两位 reviewer 一致认为字面超出 AUTH scope 第 (3) 项「S4 行」，但其权威依据来自 1310 §3、且只在显式 `--supplement` 时生效、不作权威范围（以 §7.4 人工核对为准），**实质不违反 Decision 2**，建议**按记录载体接受、不回退，你轻量知悉即可**；S7 改名、去掉重复 human-seen 路径、让工具经 A-01 解析 `authorization_ref`。**拟请你知悉并接受此裁定。**
- **D-D（R2S4-03，确认留痕）：** 你 13:55 的逐字确认经我（orchestrator）转述，记录只用 human-seen 原文 sha256 绑定，reviewer 无法独立核验你的原话。**拟请你明确接受「以 sha256 绑定的转述确认」这一现有记录形态**（本次你在聊天里逐字确认即构成留痕）。
- **D-E（R2S4-01 + S4-Q-02，`--registration` 仍有盲点）：** `kos_ledger_check.py` 的 `ls-tree` 按 cwd 解析路径，`--git-dir` 指子目录或 `--assignment-path` 全程不存在时仍返回 0 行、退出 0（两位均复现）。修法是加 `--full-tree` 等，但 `kos_ledger_check.py` 不在 S5–S9 任何文件列，**要改又得另发新 AUTH**。**拟请你选**：**(默认) 归入 S7 承接项「registration 少报根因」作 carried，本轮不再扩范围**；或你要我现在再起草一份新 AUTH 在后续步骤修。
- **D-F（S4-Q-06，carried 项承接步骤）：** S3-Q-04 代码部分、S3-Q-06 docstring 仍 carried。**拟指定由 S7 承接**（与 D-E、registration 根因同批）。

## 2. 直接处置（已定，S5 执行，无需你逐条拍板）

- R2S3-05、R2S3-06 / S3-Q-02 的两处修复维持 resolved（已合并、已测、16 变异全杀）。S3-Q-02 的**剩余盲点**按 D-E 补标 carried（Quality 指 disposition:679）。
- S4-Q-04 / R2S4-04..09 的存活变异与 Note 项（record-block 解析器与 `kos_validate` 不一致、缺 git 返回 exit 1、`[H4]` 编号偏一位、工具无法从 Assignment 找到新 AUTH、测试在 main guard 之后）→ 归 S7，S5 记录中标 carried 并指定承接。
- S4-Q-05：Assignment L346 与 evidence L472 仍写「S4 未改 S3 交付文件」，S5 同步更正为事实。
- S4-Q-08 / PR #22 标题仍「BLOCKED…do not merge」：仅显示问题，合并说明已用 `--subject` 指定正确内容，S5 记录中注明，不改已合并 PR 标题。
- S4-Q-10 / S4-Q-11：Info，无需动作（变异在执行方自有 clone 原地做已还原；补丁在授权前起草但只在 box、未提交；S3-Q-01 补测在 `test_kos_plan_check.py` 符合 [H4]）。
- **新 AUTH 标 consumed**：`AUTH-KOS-WORKSPACE-001-R2-S4-LEDGER-FIX` 在本次 squash 后用尽，S5（或 r2-rec）记录 PR 中标 `consumed`。

## 3. 处置后的 open 计数
- 本处置新增 findings（R2S4-01..10、S4-Q-01..11）全部给出 disposition（resolved / carried-to-S7 / accepted / Human-ratified）。计数为 140 + N 且 **open = 0**，满足 S5-C-6 / C-5。

## 4. S5 合并前须满足（两份报告合并，S5 记录 PR 兑现）
- 补记 S4 最终 head `5a74d66` 各 check、中间 run、squash `1b8aa1c`、push run 36823928363。
- RES-13 的 `pr_ref` 填 `5a74d66` / `1b8aa1c`，来源非循环（pulls/22、activity 45107056262 / 45113041721、branches GET）。
- 按 T1 用 `git push origin --delete` 删除 RES-13（`kos-workspace-001/r2-s4-plan-check`），核对 activity `before=5a74d66`，24h 内写回；T3 在 2026-10-02 14:16:43 +08:00 前覆盖 RES-1..13。
- `AUTH-...-S4-LEDGER-FIX` 标 consumed；同步 `current_phase`；tool guard 纳入 `kos_cleanup.py`。
- S5 的 `--assignment-diff` 不带 S4 的 supplement；人工核对覆盖 S4-Q-04 两个盲点；同步 L346 / L472。
- S5 不得再动 `kos_ledger_check.py` 及其测试文件。
