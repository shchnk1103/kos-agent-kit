# KOS-WORKSPACE-001 R2 S3 核验 findings 处置（Human 所见原文）

依据：Architecture S3 核验 sha256 adc5888fcd511427d7af57bd7701462c26d6e1d78d3beade8ceec52c86f50115（Pass with conditions，findings R2S3-01..10）；Quality S3 核验 sha256 6c4113deea7623a3dd23979266b273a68ea9e986a57cfdc8bddf521f8a96886a（Bounded Pass with conditions，findings S3-Q-01..08）。两份均在 S4 原字节落库并入 review index。无 Major，无 Blocker。

## 必做修复（无需选择，S4 处置）
1. R2S3-01：S2 遗留的有缺陷函数仍被导出，防护测试只扫 kos_ledger_check.py、用 from…import 可绕过；在 plan-check 测试中加入对 R2S3-01/02 的检查，覆盖直接 import 路径。
2. S3-Q-02（Low，fail-open）：kos_ledger_check.py:597–600 在 git show 失败时返回 {} 导致 --registration fail-open；改为失败即 exit 2 并发 token，不得静默放行。
3. S3-Q-01（Low）：补齐 10 个存活变异对应的测试缺口（created_at_source、75% 等号边界、合并后始终无 reconcile、仅 unresolved 行、ls-remote 失败应 exit 2、records root 自身为 symlink、receipt exit_code 重算）。
4. R2S3-02/响应体：谓词 3 完整响应体改为逐字节保存（当前以 JSON 字符串存于 observed，内容完整但非逐字节）；若 reports schema 不在 S4 范围，记为 S7 承接项并在 History 写明。
5. 落库测试补三类用例：private 为字符串、owner type 大小写、repo GET 失败叠加逐字 403（R2S3-03）。
6. API 路径中的分支名做 URL 编码，避免含 # 或 % 时查错分支（R2S3-04）。

## 需 Human 选择

### 决策一：--registration 的判读方式（S3-Q-03 / C-6）
现状：因 R1 期间对 RES-2 的 created_at 做过合法历史更正（commit d68d1d6），--registration 会对本 Assignment 永远 exit 1，退出码不能再当信号用。两条路：
- (a) 保留 V-L01-26 规则不放宽，--registration 改为按 token 判读（除 RES-2 的 registration_rewritten 外不得有别的 token），退出码不再单独当信号。记录与规则都不放宽。【推荐】
- (b) 改 V-L01-26 规则，使 RES-2 这类历史 created_at 更正不再触发 registration_rewritten。属实质规则变更。

推荐 (a)。

## 记录更正（整改性，需你知悉）
S3-Q-07（Low）：History L1233–1234 在「决策二」名下写了一条 [H3] 和 SUPP-1 原文都没有的失效条款。它是收紧、未越权，但把 Executor 的解读记在了 Human 名下。S4 更正为：归属改为 Executor 解读，默认不具约束力；除非你明确要它具约束力。
S3-Q-08（Info）：证据 L335 把 d68d1d6 误写为「R1 写回」（实为 R1 closeout）、测试日志只留摘要、合并后 current_phase 仍写「S3 进行中」——S4 一并更正，日志保留完整输出并首行打印 python3 --version。

## 留给 S7 的 Human 决策（现在不定，先记为承接项）
KOS3527 死表项的修正、谓词 3 响应体的最终存储格式、--registration 少报的根因处理，均在 S7 一并处置时再请你裁定。

## 其余 findings
R2S3-05..10、S3-Q-04/05/06 按两份报告建议在 S4 处置；S4 合并前所有 finding open 计数为 0。

## S4 条件（合并前须满足，综合两份报告）
- 补记 S3 最终 head d4b2b7f 的检查（GitGuardian 110209152141；run 36812085150，jobs 110209137244 / 110209137520）、中间提交 02b64e4 的 run 36811712079、squash a10cad9、push run 36812181184。
- RES-12 pr_ref 填 d4b2b7f / a10cad9，来源 pulls/21、activity 45103632867 与 45102952840、branch GET（非循环）。
- 用 `git push origin --delete` 删除 RES-12，以 §7.4 人工核对为依据、--branch-delete-check 输出作辅助证据，二者不一致即停；activity before 必须为 d4b2b7f，24h 内写回。删除须在 C-2/C-3/C-5 满足之后。
- T3：2026-10-02 11:48:05 +08:00 前完成 reconcile 并合并，覆盖 RES-1..12，记录 RES-12 平台创建时刻 11:35:21。
- 改动只在 S4 文件列、W、SUPP-1 内；kos_workspace.py 只追加；schema、S3 交付文件、冻结路径零差异；tests.yml 仍 SHA 固定。
- 不新装、不建 worktree，只同步 current_phase 与 Stage deps R2 行。S4 分支第一个提交即登记为 RES-13，按 M-S4 保留。
