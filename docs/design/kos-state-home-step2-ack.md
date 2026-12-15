# KOS 现场迁移 kit 侧缺口 G1：`kos_pm_poll.py ack`（2026-12-15）

背景：沙盒演练（`KOS-HOME-MIGRATION-001/reports/rehearsal-r1.md`）发现 G1——kit 的
`scripts/kos_pm_poll.py` 没有 `ack` 子命令，Step 2 切换现场后销账只能借键盘仓的
`kos-pm-poll.py`（它硬编码旧根，要 `KOS_PM_POLL_WORK_DIR` 重定向且只能单根）。
本改动给 kit 自己补上销账能力，切断对键盘仓脚本的依赖。改动只在
`kos-agent-kit`，不碰键盘产品仓、不碰 `~/.kos` 与 `~/.kos-work` 的活状态文件。

## 一、方案摘要（实现前设计）

**放在哪里**：`scripts/kos_pm_poll.py` 里新增 `ack` 子命令（不新建独立
`kos_ack.py`）。理由：同名的 `python3 scripts/kos_pm_poll.py ack <report>` 直接
对齐键盘仓 `kos-pm-poll.py ack` 的调用形状，转发器/操作单不用记第二个入口；
poll 本来就走 `kos_board.resolve_work_dir` / `resolve_task_root` 这两个根解析器。

**两个根怎么分**（这就是 Step 2 的关键）：

| 用途 | 解析器 | 落点 |
|---|---|---|
| 看板根（运行态） | `kos_board.resolve_work_dir(args)`（KOS_STATE_HOME 归一到看板根） | `REPORT_ACK.json` / `REPORT_ACK.lock` 写这里（=「写入落新现场」） |
| 任务根（报告） | `kos_board.resolve_task_root(work_dir, args)`（`KOS_HOME` 优先，否则迁移中回落旧现场） | 报告必须在这里；销账键 `rel` 相对任务根（`<TASK-ID>/reports/<file>.md`，与既有台账同形） |

显式 `--work-dir` 时 `resolve_task_root` 也返回该目录（旧单根行为不变，测试与单次
排查仍走这条）。`--work-dir` 放子命令前后都能解析（子解析器用
`default=argparse.SUPPRESS`，防止子解析器默认值覆盖顶层已解析到的值）。

**复刻键盘仓版的行为**：

1. **首行终态词校验**：裸状态词（8 词：CHANGES_REQUESTED / WAITING_CI / DONE /
   PASS / FAIL / STOPPED / BLOCKED / PARTIAL）；历史尾缀容忍（DONE / STOPPED /
   PASS / FAIL / CHANGES_REQUESTED + 分隔符 + 说明 → `legacy: true`）；受限 CJK
   协议前缀白名单（终态 / 终態 / 状态 / 狀態 + 分隔符 + 终态词 → `legacy: true`）。
   非终态拒绝（exit 1）并给可操作 `HINT:`（只推荐分类器真正接受的写法）。
2. **lint 闸门**：冻结前调用同目录 `scripts/kos_report_lint.py <report>`（不依赖
   `--repo`）；工具缺失 fail-closed；失败把 lint 输出以 `LINT-GATE:` 打到 stderr
   并退出 1。`--no-lint-gate` 豁免并记 `lint_gate=skipped:no-lint-gate`；
   `--reack` 豁免并记 `lint_gate=skipped:reack`；通过记 `lint_gate=passed`。
3. **HASH-DRIFT 检测与 `--reack`**：`fcntl.flock` 独占锁内读台账；同 `rel` 同
   `sha256` → `ACK-NOOP`（幂等，文件一个字节都不动）；同 `rel` 不同 sha → 报
   `ERROR: HASH-DRIFT ...` 退出 1、不改台账；显式 `--reack` 才用新哈希覆写并输出
   `REACKED ... (was <旧 sha>)`。
4. **`REPORT_ACK.json` 写入与幂等键**：`{"acked": {rel: {sha256, acked_at,
   legacy?, lint_gate?}}}`，与键盘仓记录同形；键 = `(rel, sha256)` 双匹配；
   临时文件 + `os.replace` 原子写；只动目标条目、保留其它条目。

**相对键盘仓版可简化的部分**（kit 没有对应兄弟工具 / 不属本次缺口）：

- 无 objectives 门禁（kit 无 `kos-objectives.py`）；
- 无「工作中工牌」守卫与 `--force-while-working`；
- 无 ack 后副作用：suggest 自动登记、`RECORDS.json`、`LESSONS.json`、
  ack 后 reconcile 提示（kit 侧这些不是同一套模块）；
- 无 `--all` 批量销账、无 `--no-suggest`。

**与键盘仓版的差异**：

| 维度 | 键盘仓 `kos-pm-poll.py` | kit `kos_pm_poll.py ack` |
|---|---|---|
| 现场根 | `KOS_PM_POLL_WORK_DIR` 否则硬编码 `~/.kos-work/Universe-Keyboard`（单根） | 看板根/任务根两根分离（`KOS_STATE_HOME` 归一 + `task_workspace`），支持 `--work-dir` 单根 |
| 报告路径要求 | 报告须在单根 `KOS_WORK_DIR` 内 | 报告须在任务根内；台账落看板根（旧任务根的报告也能销账，账本进新现场） |
| 词表来源 | `scripts/kos/kos_terminal_status.py`（权威源） | kit 内联同值词表（kit 尚无该模块；`kos_board.TERMINAL_STATUSES` 只有 7 词、缺 `WAITING_CI`） |
| lint 工具 | 键盘仓 `kos-report-lint.py`（带 `--no-release` 旗标、有完整 R6/R5 规则） | kit `kos_report_lint.py`（无 release 钩子，不传 `--no-release`；其合法首行表未含 `WAITING_CI` / CJK 前缀） |

## 二、实现

文件：`scripts/kos_pm_poll.py`（新增 ack 段 + 子命令接线）、
`tests/test_kos_pm_poll_ack.py`（新增 15 例）、`CHANGELOG.md`。

新增函数：`classify_terminal_first_line` / `non_terminal_hint` /
`report_status_with_legacy` / `sha256_of` / `load_ack_book` / `save_ack_book` /
`_ack_record` / `_lint_gate_report` / `cmd_ack`。
`main()` 加 `sub = parser.add_subparsers(dest="cmd")` 与 `ack` 子解析器，无子命令时
行为与改动前逐字相同。

## 三、验证

- 单测：`python3 -m unittest tests.test_kos_pm_poll_ack -v` → 15 例全过。
  用例覆盖两根分离落点、保留已有条目、幂等 NOOP、HASH-DRIFT 拒绝与 `--reack`、
  lint 闸门拦截与 `--no-lint-gate` 留痕、legacy 尾缀与 CJK 前缀、非终态与
  `DONEISH` 拒绝、越出任务根拒绝、缺参/缺文件退出码、`--work-dir` 前后两种位置、
  既有 `--json` 轮询不回归。
- 沙盒真跑：`~/.kos-verify/KOS-HOME-MIGRATION-ack-db2f3d/`（有 `.kos-verify-owner`）。
  `cp -Rp ~/.kos/kanban <沙盒>/kanban`，假报告放 `<沙盒>/tasks/KOS-ACK-SMOKE-001/reports/code-r1.md`，
  `KOS_STATE_HOME=<沙盒> KOS_HOME=<沙盒>/tasks`。
  证据见 `<沙盒>/logs/ack-transcript.txt`（SHA-256 `42b50416…`）：
  - `ACKED KOS-ACK-SMOKE-001/reports/code-r1.md status=DONE sha256=7ee27174…`；
  - 再跑 → `ACK-NOOP ...（already acked, unchanged）`；
  - 改报告后再跑 → `ERROR: HASH-DRIFT ...`，rc=1；
  - `--reack` → `REACKED ... (was 7ee27174…)`，记录 `lint_gate: skipped:reack`；
  - 沙盒台账从 2799 条变 2800 条；沙盒 `REPORT_ACK.json` SHA-256 从
    `49dab2a1…` 变为 `01bb5261…`（ack 后）；
  - 活现场两个 `REPORT_ACK.json`（`~/.kos/kanban` 与 `~/.kos-work/Universe-Keyboard`）
    SHA-256 前后同为 `49dab2a1…`，零写入。
- 全量测试见 PR/提交记录（`python3 -m unittest discover -s tests -p 'test_*.py'`）。

## 四、遗留

1. kit `scripts/kos_report_lint.py` 的合法首行表还没有接 `WAITING_CI` 与 CJK 前缀
   （`tests` 里也没覆盖）——所以 `WAITING_CI` 报告或 `终态 PASS — …` 这类首行会被
   lint 闸门拦下（要么 `--no-lint-gate`，要么先把 kit lint 的词表补齐）。
2. kit `kos_terminal_status` 词表还没有单一权威模块：本次 ack 内联了 8 词表，
   `kos_board.TERMINAL_STATUSES` 仍是 7 词（缺 `WAITING_CI`），存在漂移风险。
3. `ack --all` 批量销账、`drift` 只读列表、objectives/工牌守卫、suggest/records/
   lessons/reconcile 副作用均未移植（见上「简化」）。
4. 是否影响 P1 转发器改造清单：**不改变原清单**（P1 仍要做键盘仓
   `kos-pm-poll.py` / `kos-q.py` / `kos-seat-preflight.py` / `kos-reconcile.py`
   接入 `kos_state_home` 与两根拆分）；但这次 kit 侧有了 `ack` 之后，键盘仓的
   `kos-pm-poll.py ack` 转发目标可以改为 kit 的 `kos_pm_poll.py ack`（或让键盘仓
   保留自己的 ack 但补上两根）——这一点需要在 P1 包定稿时明确。
