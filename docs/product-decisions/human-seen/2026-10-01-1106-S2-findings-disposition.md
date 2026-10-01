# KOS-WORKSPACE-001 R2 S2 核验 findings 处置（Human 所见原文）

依据：Architecture S2 核验 sha256 918d57a6b958b5c6a460a1842552c82075fa03102b2d8d4d4640fe6f3cb583c9（Pass with conditions，findings R2S2-01..07）；Quality S2 核验 sha256 52cd34e13f03a729ac5b9f6c9c067f6a1044b9c6e01d9509bd5ef1769efb86f6（Bounded Pass with conditions，findings S2-Q-01..07）。两份均在 S3 原字节落库并入 review index。

## 必做修复（无需选择）
1. R2S2-01（Major）：共享库谓词 3 现在只要匹配到逐字 403 就放行，未按 N-1 校验 `private: true` 且 `owner.type: User`，公开 Organization 仓库会被误放行；receipt 也未保留完整响应体。S3 修复：按 N-1 增加 private + owner.type 校验，receipt 保留完整响应体；在修复落地并补测试之前，该工具输出不得作为任何辅助证据引用。
2. R2S2-02 / S2-Q-04（N-2）：删除核对改为取「不早于删除时刻的最早一条」activity，而非最近一条。
3. R2S2-05：共享库遇 symlink 不再静默跳过，改为与既有 validator 一致报 KOS2107。
4. S2-Q-03：`KOS3527 remote_head_unverifiable` 退出码为 0 的问题——任何无法核实的观察不得用退出码 0 的 token 表示（Quality S3 条件 8）；S3 处置并补披露。
5. S2-Q-02：补齐 5 个负例测试（issuer 大小写、supersedes 前任状态、谓词 2 的 host、谓词 3 protected 为 null、谓词 4 merged 标志）。

## 需 Human 选择

### 决策一：release_evidence.method 的记录问题（R2S2-03 / S2-Q-01）
现状：台账现有行（RES-2..11）的 `method` 是自由文本且内含命令，违反 phase doc §18c 与 V-SCH-2（method 必须是枚举 `{platform_event, hosting_api, git_ls_remote, filesystem_stat, receipt}`，命令只能放 `executor_statement.command`）。因此共享库对真实记录全部 exit 2，顶层 phase AUTH 解析也 exit 2，S3 dogfood 行（期望 exit 1）过不了，从 S4 起删除会停。三选一：
- (a) 在 W 内规范化历史行：把 RES-2..11 的 method 迁移为枚举值，命令文本移入可选 `executor_statement.command`。记录与新 schema 一致，不放宽完整性检查。【推荐】
- (b) 改 schema 放宽 method 为自由文本。（违背你「不放宽完整性检查」的一贯要求，不推荐）
- (c) 接受该偏差，库在真实记录上持续 exit 2。（会卡住 S4 起的删除，不推荐）

推荐 (a)。

### 决策二：补充条款机制（R2S2-04）
SUPP-1 在 envelope 之外、工具解析不到，设计里本无「补充 Decision」这种机制，且 SUPP-1 第 6 项实际来自 [H2]，范围比 [H] 第 6 项更宽。SUPP-1 本身保留（是你已选定的方案），但建议此后不再用这种方式扩大 AUTH 范围，将来要扩范围一律走新 Decision 或新 AUTH。R2S2-04 记为 note，不把该机制正式化。

## 其余 findings
R2S2-06（新 token 于 S7 进 registry）、R2S2-07（S3 补记 S2 run、RES-11 pr_ref、reconcile、删除）、S2-Q-05/06/07（覆盖与证据小出入）按两份报告建议在 S3 处置；S3 合并前所有 finding open 计数为 0。

## S3 条件（合并前须满足，综合两份报告）
- 补记 S2 最终 head 的 check：GitGuardian 110194941362、run 36807483310（3.10 110194948972 / 3.12 110194948720）、squash f503b67、push run 36807573512；RES-11 pr_ref 填 head ce5b126 / merge f503b67，来源用 pulls/20、activity 45100022461、分支 GET（非循环）。
- 用 `git push origin --delete` 删除 RES-11，核对 activity before = ce5b126，24h 内写回。
- T3：2026-10-02 10:48:32 +08:00 前完成 reconcile 并合并，7 字段，覆盖 RES-1..11。
- `--digest` 复现 16382c62…；kos_workspace.py 只追加（diff 无删除行）；S2 的 6 份 schema 不改；冻结路径零差异；tests.yml 仍 SHA 固定。
- 不新装、不建 worktree，只同步 current_phase 与 Stage deps R2 行。
