# KOS 现场迁移 Step 2 前置：状态文件补齐与工具接入（2026-12-13）

背景与总体方案见键盘仓工作副本的 `KOS-HOME-MIGRATION-001/PLAN.md`（Step 1 已落地：
`KOS_STATE_HOME` 解析 + `~/.kos/kanban` 副本 + 双读校验）。本文只处理 **Step 2 的
前置条件**：切写入方之前，新现场必须已经有完整的运行态文件，工具也必须都能按
`KOS_STATE_HOME` 找到它们。

本文所有结论都是 2026-12-13 00:40–01:10（Asia/Shanghai）实测，不是读代码推断；
命令与输出摘录在对应小节里。

## 一、盘点：Step 2 剩余项逐条核实

### 1.1 新现场缺的文件（旧现场 → `~/.kos/kanban`）

| 文件 | 旧现场 | 新现场（改动前） | 缺了会怎样 |
|---|---|---|---|
| `REPORT_ACK.json` | 1 060 729 B，2799 条 ack | 缺 | 已销账报告全部变「未销账」，会重销、会触发 ack 相关门禁 |
| `PARALLEL_LIMIT.json` | 56 B，`{"limit": 8}` | 缺 | 并行上限回落代码默认，8 变 4 |
| `SUGGESTIONS.json` | 629 617 B | 缺 | 意见重复计数从 0 开始，第三次自动立项失效 |
| `PRIORITY.md` | 23 606 B | 缺 | 队列视图断档（`kos_q` 生成物，缺了要重生成） |
| `QUEUE-LOG.md` | 182 580 B | 缺 | 队列历史断档（append-only） |
| `RECORDS.json` | 520 B | 缺 | 战绩/军衔丢失；`kos_state_verify` 的文件层会直接报 `missing_one_side` |

`CURRENT.json`：两侧都没有，且它的位置是**任务目录**（`<TASK>/CURRENT.json`），
不属于看板根，Step 2 不涉及 → **不适用**。

### 1.2 工具对 `KOS_STATE_HOME` 的支持（kit 侧，本仓）

| 工具 | 改动前 | 现在 |
|---|---|---|
| `scripts/kos_board.py` | 支持（`resolve_work_dir`），但**报告扫描用看板根** | 已拆出任务根（见 1.4） |
| `scripts/kos_pm_poll.py` | 经由 `kos_board` 支持，报告扫描同样混用一根 | 同上 |
| `scripts/kos_suggest.py` | 支持但**没归一**：`require_existing_dir("~/.kos")` → `~/.kos`，于是 `SUGGESTIONS.json` 会被写到 `~/.kos/SUGGESTIONS.json`，而工具读的是 `~/.kos/kanban/SUGGESTIONS.json` | 改为 `kos_state_home.resolve()`（归一 + fail-closed） |
| `scripts/kos_q.py` | **不支持**：`KOS_STATE_HOME=~/.kos` 实测仍解析到 `~/.kos-work/default` | 已接入 |
| `scripts/kos_signals.py` | **不支持**：同上 | 已接入 |
| `scripts/kos_state_verify.py` | 支持（Step 1 产物） | 未改 |
| 其余脚本 | 走显式路径参数或非现场文件，不涉及 | 不适用 |

实测证据（改动前）：

```
$ KOS_STATE_HOME=~/.kos python3 -c "import kos_suggest, kos_q, kos_signals, kos_state_home; ..."
kos_suggest.resolve_root -> /Users/doubleshy0n/.kos          # 未归一
kos_state_home.resolve   -> /Users/doubleshy0n/.kos/kanban   # 正确
kos_q.queue_root         -> /Users/doubleshy0n/.kos-work/default
kos_signals.resolve_root -> /Users/doubleshy0n/.kos-work/default
```

### 1.3 键盘仓那批工具（**本 PR 未改，只核实**）

`/Users/doubleshy0n/Dev/Universe Keyboard/scripts/kos/` 下实测：

| 工具 | `KOS_STATE_HOME` | 实际根来源 | 切现场后的后果 |
|---|---|---|---|
| `kos-board.py` | ✅（`kos_state_home.py` + 任务根拆分，KOS-STATE-HOME-BOARD-001） | `--work-dir` > `KOS_STATE_HOME` > `KOS_WORK_DIR` > 旧默认 | 正常 |
| `kos-pm-poll.py` | ❌ | `KOS_PM_POLL_WORK_DIR`，否则**硬编码** `/Users/doubleshy0n/.kos-work/Universe-Keyboard`（L158-164） | `ack` 仍写旧现场 `REPORT_ACK.json` → 看板在新、台账在旧，直接分裂 |
| `kos-q.py` | ❌ | `KOS_QUEUE_ROOT` > `KOS_HOME`（旧语义）/`~/.kos-work` + `KOS_PROJECT`（L26-32） | 队列还在旧现场 |
| `kos-seat-preflight.py` | ❌ | `KOS_HOME`，否则硬编码旧默认（L71） | 派发前查空位会读旧看板 |
| `kos-reconcile.py` / `kos-records.py` / `kos-retire-safe.py` / `kos-signals.py` / `kos-state.py` / `kos_current.py` | ❌ | 各自硬编码旧默认或 `KOS_HOME` | 同类风险 |

结论：**工具面还没准备好**，而且这批文件在键盘产品仓里——按「KOS 系统改动只在
kos-agent-kit 做」的规矩，本 PR 一律没碰。要切 Step 2，必须先有一张单独授权，
把这些转发入口（`scripts/kos/*`）逐个接到 `kos_state_home`，至少包含：
`kos-pm-poll.py`（ack 与 scan）、`kos-q.py`、`kos-seat-preflight.py`、`kos-reconcile.py`。
优先级就是上表顺序。

### 1.4 一个必须在切换前解决的语义问题：两个根

Step 2 只迁**运行态**，任务目录（`<TASK>/reports/...`，8.1 G / 450 个）留在旧现场
（PLAN Step 3 才迁）。如果「看板根」与「任务根」合成一个，`KOS_STATE_HOME=~/.kos`
之后报告扫描会去看 `~/.kos/kanban/<TASK>/reports`——一条都看不见，看板永远显示
「工作中」，报告永不销账。

键盘仓的 `kos-board.py` 早就按这个语义拆了两根（`_task_workspace_home()`），KOSBar
也早就有 `envTaskRoot`。kit 侧之前没有，本 PR 补上：`kos_state_home.task_workspace()`。
解析顺序与键盘仓/KOSBar 逐条一致：`KOS_HOME` > （迁移中）旧默认 > 看板根。

### 1.5 KOSBar（GUI 侧，本 PR 未改，只写清怎么改）

代码侧**已经支持**：`SettingsStore.swift` 有 `envKeyStateHome`、`resolveKanbanDir`、
`envTaskRoot`，与 Python 侧规则一一对应，`StateHomeResolutionTests` 覆盖。

没做的是「让 GUI 拿到 env」这一步，因为 Finder/Dock 启动不继承 shell 环境：

```bash
# 1) 写进 launchd 环境（对之后启动的 GUI 进程生效，需要重新登录或重启 App）
launchctl setenv KOS_STATE_HOME "$HOME/.kos"
# 2) 或者直接在 App 设置里把 workDir 指到 /Users/<you>/.kos/kanban（UserDefaults kosbar.workDir）
defaults write <bundle-id> kosbar.workDir "$HOME/.kos/kanban"
# 3) 验证：重启 KOSBar 后看板/队列非空，设置界面显示的路径是 .../.kos/kanban
```

注意：`kosbar.workDir` 一旦手工写入，`envTaskRoot` 就失效（任务根跟随看板根），
所以 Step 2 期间**推荐用 launchctl setenv**，不要写死 `kosbar.workDir`——否则任务根
会指到 `~/.kos/kanban`，报告一栏变空。这条要在切换时写进操作单。

## 二、本 PR 做了什么

分支 `feat/kos-state-home-step2-prep`，改动全部在 `kos-agent-kit`：

1. `scripts/kos_state_home.py`：新增 `task_workspace()`（任务根解析），模块 docstring
   补「两个根」的说明。纯函数，不碰文件系统。
2. `scripts/kos_board.py`：新增 `resolve_task_root()`；`stale_report_warning` /
   `member_records` / `cmd_show` / `show_json` / `cmd_lines_output` / `lines_json` /
   `cmd_lines` 全部改走任务根读报告。看板、名册、`QUEUE.json` 仍读看板根。
   `--work-dir` 显式给时任务根跟随它（保持测试与单次排查的既有行为）。
3. `scripts/kos_pm_poll.py`：`find_recent_reports` / `poll_json` / 磁盘水位改走任务根。
4. `scripts/kos_suggest.py`：`KOS_STATE_HOME` 分支从 `require_existing_dir` 改为
   `resolve(verify_env_dir=True)`，修掉「数据写到现场根、工具却读看板根」的落点错误。
5. `scripts/kos_q.py` / `scripts/kos_signals.py`：接入 `KOS_STATE_HOME`（归一成看板根、
   目录不存在 fail-closed），排在 `KOS_WORK_DIR` 之前，无条件时行为逐字不变。
6. `scripts/kos_state_seed.py`（新增）：把旧现场的 6 个运行态文件补到新现场。
   只补缺、不覆盖、不删除；复制后回读 SHA-256；默认 dry-run，`--apply` 才动手；
   有同名不同内容 → 报 `differ`、退出码 1、一份都不动。
7. `tests/test_kos_state_home_step2.py`（新增，29 例）：任务根语义、三个工具的解析
   顺序/fail-closed/回归、补齐工具的复杂度（dry-run 不写、幂等、冲突不覆盖、
   源不存在拒绝、现场根当归一），以及一条端到端：**设了 `KOS_STATE_HOME` 之后，
   看板仍能看见旧现场任务目录里的终态报告**（含反证：看板根下并没有那份报告）。

## 三、验证

```
$ python3 -m unittest discover -s tests -p 'test_*.py'
Ran 896 tests in 192.9s
OK (skipped=5)
```

（第一次跑出过 1 failure + 4 errors，全是同一原因：端到端用例改了全局 `HOME`，
污染了后续用例的 `~` 展开。改成注入 `KOS_HOME` 后复跑全绿，没有放宽任何断言。）

真实现场补齐（只读旧现场，只写新现场）：

```
$ python3 scripts/kos_state_seed.py --home ~/.kos --from ~/.kos-work/Universe-Keyboard --apply
REPORT_ACK.json      copied
PARALLEL_LIMIT.json  copied
SUGGESTIONS.json     copied
PRIORITY.md          copied
QUEUE-LOG.md         copied
RECORDS.json         copied
summary: copied=6
```

复核：6 个文件新旧两侧 SHA-256 全一致（`shasum -a 256` 逐条比对）。

新现场可用性（只读命令，真实数据）：

```
$ KOS_STATE_HOME=~/.kos python3 scripts/kos_q.py digest      # 队首 3 条 + Human 7 项，正常
$ KOS_STATE_HOME=~/.kos python3 scripts/kos_suggest.py digest # 52 条重复意见，正常
$ KOS_STATE_HOME=~/.kos python3 scripts/kos_board.py show     # 12 名成员 + 1 条「疑似忘了交卸」
```

最后一条同时证明 1.4 的拆分是对的：报告在旧现场任务目录、看板在新现场，
`show` 仍标出了 `Cole KOS-STATE-HOME-SCRIPTS-SWEEP-001 ⚠ 该任务已有终态报告`。

## 四、切换前还差什么（按顺序）

1. **键盘仓转发入口接入 `KOS_STATE_HOME`**（1.3 的表），尤其 `kos-pm-poll.py` 的
   `ack`——它硬编码旧根，是分裂的头号来源。需要单独授权（本 PR 按边界没碰）。
2. **切换瞬间重新同步**：`KOS-ROLES-001/BOARD.md` 每天在写，Step 1 的副本已经和
   旧现场不一样了（实测 SHA-256 不同）。`kos_state_seed.py` 只补缺、不覆盖，
   所以切之前要按「停写 → `cp -p` 旧 → 新 → 再切 env」的顺序做一次快照，
   这条是人工步骤，不放进工具（覆盖行为不该被一条命令悄悄做掉）。
3. **验收清单**（PLAN Step 2 原文）：领牌、写报告、销账各跑一遍；旧路径不再被写；
   shim 输出一致。
4. **GUI**：见 1.5，推荐 `launchctl setenv`，不要写 `kosbar.workDir`。
5. **回滚**：`unset KOS_STATE_HOME` 即回旧现场，旧现场在本 PR 中零写入。

## 五、已知分叉（不属本次改动范围，记下来）

- kit `scripts/kos_board.py` 的 `lines` **不读** `PARALLEL_LIMIT.json`（`--target`
  默认 3），键盘仓那份读（默认 4，文件里是 8）。同一个看板两个工具给出不同线位数，
  切现场后会更明显。谁迁谁需要单独决策，本 PR 不动。
- kit `scripts/kos_pm_poll.py` **没有 `ack` 子命令**（只有轮询）；销账能力目前只在
  键盘仓 `kos-pm-poll.py`。也就是说 kit 这套还不是键盘仓那套的完整替代。
  1.3 的授权和这件事可以合并成一个「工具合并」任务，但要先定谁是对齐基准。
