# KOS-WORKSPACE-001 R2 S5 findings 处置（供 Human 逐字确认）

**基线：** S5 已 squash-merge 进 main `bc429c4e668ccf0caa24157044635e1ab63f7338`（父 `1b8aa1c`），最终 head `3db47c2`，合并 2026-10-01 15:39:30 +08:00。

**两份只读复核（不绑定文件字节，S6 记录 PR 中逐字节落库）：**
- Architecture：Pass with conditions，无 Major、无 Blocker。`R2-S5-verification-architecture.md`，sha256 `a0078715b8654dd162f98c5a1e53372725625aaa50a17c2c9818bba41a0c4f1c`。
- Quality：Bounded Pass with conditions，无 Blocker（S5-Q-01 Medium 处置前，R2 AUTH 对 S6 merge 判定为 UNKNOWN，D-13 (a)）。`R2-S5-verification-quality.md`，sha256 `6a386c9f56ad039fc89fd2d53851ade841b0fbd94bb2433b8f1678384d5f16a4`。

**确认方式：** 回复中逐字写出“确认 S5 findings 处置 `2026-10-01-1615-S5-findings-disposition.md`，sha256 `<本文件完整 sha256>`”。确认时间以聊天时间戳为准，记为 +08:00。任一项要改，直接写出修改后的原文，另出新版本重算 sha256。

---

## 0. 对 1442 处置的更正（新文本，不改 1442 字节）
phase doc §3.2 的 S7 文件列只有 `ops/*`、`docs/project-adaptation.md`、`tests/test_kos_contract_registry.py` 与 vrows fixture，**不含** `scripts/kos_ledger_check.py`、`scripts/kos_cleanup.py` 及其测试。因此 1442 D-E、D-F 中“归 S7 承接”的**代码修复**项，S7 实际无权修改代码。按 Decision 2，代码修复只能经新 Decision + 新 AUTH。本处置把这些项改记为“carried，待 E-1 的合并修复 AUTH”；S7 仍承接其中的文档、登记表部分。

## 1. 需要你拍板的项（Human 决定）

- **E-1（R2S5-01、R2S5-02、S5-Q-01 Medium、S5-Q-02，以及 1442 D-E / D-F 的代码部分）：**
  - R2S5-01：clone 类的行只做路径检查就整树删除，不检查 git 状态；含未提交文件的 clone 也会被删（已复现，RES-1 就是这类行）。
  - R2S5-02：`--task-root`、`--trigger`、`--closeout`、`--host` 由操作者传入，不绑定 AUTH，receipt 也不记录；放宽 `--task-root` 后，根外的行被删掉了（已复现）。
  - S5-Q-01：删除守卫有 19 个有意义的变异存活（B6 merge-base 出错当已合并、B4、D16、G3、W5、W6 等）。代码当前行为正确，但测试没有锁住。
  - S5-Q-02：worktree 只用模拟 git 测；删除分支前不重新核对检出状态。
  - **拟请你决定（默认）：**
    - (i) S6 照常进行，不受影响。
    - (ii) **立即生效的禁令：** 在下述修复合并、且你另行授权之前，不得对任何真实路径（含 RES-1）运行 `kos_cleanup --apply`；closeout 也不得依赖它。
    - (iii) **S7 开始前**，我起草**一份合并修复的新 Decision + 新 AUTH**，供你逐字确认。范围限于 `scripts/kos_cleanup.py`、`scripts/kos_ledger_check.py` 及两者的测试文件，内容是修复 R2S5-01/02、补齐 S5-Q-01 测试、S5-Q-02 删除前复核，以及 1442 D-E（R2S4-01 / S4-Q-02 的 `--full-tree` 与全程缺路径）、D-F（S3-Q-04 代码部分、S3-Q-06 docstring）与第 2 节列入“修复批”的各项。执行载体和时机写在那份 AUTH 里。
  - 备选：不改代码，全部作为已知限制写入 S7 的 ops 合同，`--apply` 禁令长期有效。
- **E-2（S5-Q-07，D-A 的适用范围）：** D-A 只追认了 S4。**拟请你追认**：S5 到 S9 每一步都接受“托管 3.10/3.12 + 本地 3.13 验证”，每步在记录中标明偏差，不再逐步追认。
- **E-3（“不建 worktree”的适用范围，Quality 提出）：** **拟请你确认**：“不建 worktree”包括 fixture 和临时目录，worktree 场景继续只用模拟的 git runner；S5-Q-02 的测试缺口按此接受（真实检出状态复核放进 E-1 的修复批）。
- **E-4（Reviewer 身份措辞更正）：** Architecture 报告 S4（`710ce285…`）第 6 行把审阅者写成“Grok Bot…执行子代理”，不准确。正确表述是：审阅者为 KOS Architecture Reviewer（agent id `fcb4dac4-3537-48b6-9d1b-1659f0fe9f9e`），独立于执行线；与执行线共享主机和同一 gh 账号 `shchnk1103`；独立性由 Human 最终判定。**拟请你知悉**：S4 已落库的字节不动，在 Assignment History 记一笔更正。

## 2. 直接处置（已定，S6 执行）

- **R2S5-03 / S5-Q-03：** RES-14 缺 `pr_ref`。S6 在删除 RES-14 前补齐 `{23, 3db47c2, bc429c4}`，来源非循环（pulls/23、activity、branch GET）。`--consistency` 没报出这一项，列入修复批。
- **列入 E-1 修复批：**
  - R2S5-04：`--fstype-deny` 静默忽略 Profile 收窄。
  - R2S5-09：删除前的小竞态窗口。
  - S5-Q-05：fetch / 快照失败时 receipt 为 null。现在是 exit 2 且不删除，属于 fail-closed，但不符合设计字面。
  - S5-Q-06：`kos_cleanup.py` 权限 644，改为 755。
  - S5-Q-08：klc 用 `--branch origin/…` 而不带 `--branch-ref` 时误报 `registered_late`。
- **归 S7（文档与登记表，在 S7 文件列内）：**
  - KOS3528–3532 入 `ops/contract-registry.md`（R2S5-05）。
  - AUTH 生命周期的可机器核对规则写入 ops 合同（R2S5-08）。
  - overlay 非 root 环境下 `--apply` 会 fail-closed，closeout 的执行方式写入 ops 合同（R2S5-06）；具体方式由 Human 在 closeout 前另定。
  - S5-Q-09：import 时改写码表，与 S3-Q-05 同类，归 S7 V-REG-1。
- **Info，无需动作，记录即可：**
  - S5-Q-04 与 R2S5-07：15:06 生成 4 个、15:18 `pip list` 生成约 409 个 `.pyc` 字节码，没有安装包。
  - 执行方变异 M15 的标签写错（实际改的是 KOS3532 的退出码），S6 记录中更正。
  - Quality reviewer 自身的副作用：`npm root -g` 留下的两份日志已删除；`~/.npm/_update-notifier-last-checked` 的 mtime 变成 15:58:31，无法还原。今后 reviewer 也照 S6-C-8 执行：Python 一律带 `-B`，避免会写入状态的命令。

## 3. 处置后的 open 计数
本处置新增的 findings（R2S5-01..10、S5-Q-01..09）都已给出处置（resolved / carried-to-fix-batch / carried-to-S7 / Human-ratified / Info）。计数为 161 + N，**open = 0**。

## 4. S6 合并前须满足（两份报告合并，S6 记录 PR 兑现）
- 补记 S5 的各项 check：`3db47c2` 上的 run / job、GitGuardian、`bc429c4` 的合并参数、push run 36831598091，并保存 GET 原文。
- 补齐 RES-14 的 `pr_ref`；S6 第一个推送提交全绿且 open 为 0 之后，按 T1 用 `git push origin --delete` 删除 RES-14（`kos-workspace-001/r2-s5-cleanup`），核对 activity `before=3db47c2`，24 小时内写回。
- T3 在 2026-10-02 15:39:30 +08:00 前合并，覆盖 RES-1..14 和 S6 新行；`AUTH-KOS-WORKSPACE-001-R2-BRANCH-DELETE` 保持 unconsumed；同步 `current_phase`；`kos_lease.py` 纳入 tool guard。
- diff 只限 S6 文件列、W 和 SUPP-1；S3、S4、S5 的交付文件和冻结路径零 diff；人工核对覆盖两个盲点。
- lease 测试只用 fake adapter 和临时 `--lease-root`，不写真实的 `~/.kos/leases`；逐项引用 V-L02；变异在 scratch 副本里做。
- 不安装、不建 worktree；所有 Python（含环境检查）都带 `-B`；环境清单要列出非 `.pyc` 写入和其他包管理器的写入。
- `--registration` 按 token 判读；`--branch` 用本地分支名，或同时给出 `--branch-ref`。测试日志首行打印版本。
- 在 History 中记下 E-4 的更正，以及 Human 对本处置的原话。
