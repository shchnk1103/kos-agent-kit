# KOS-WORKSPACE-002 W1 Rev 2 差异核对（Quality lane）

- 审阅者：KOS Quality Reviewer（Grok Bot，Quality lane），只读。
- 时间：2026-10-16 22:38–22:51 +08:00。
- 基线 main：`74e5035fcc8bacc54079d391b81323b869bcf70a`（22:38:28 与 22:50:35 两次 GET，未变；22:50:35 时 open PR 为 `[]`）。
- 范围：只核对 Rev 1 → Rev 2 的改动及受其影响的部分（phase doc 第 9 节"差异核对只看改动"）。

## 1. 结论

- **判定：Pass。** 没有必须在确认前修的项（must-fix：无）。
- **不需要 Rev 3。** 本轮 6 条 finding 全部是 Low / Info，按第 9 节收敛标准以"默认 + 理由"交 Human 接受并记入 History。
- W1R1-Q-01..Q-15 全部关闭（第 3 节）；变更对照表准确、完整（第 2 节）。
- 6.4 中受改动影响的期望已在本 lane 自己的 scratch 中独立复现，结果与期望一致（第 5 节）。唯一的偏差出在我自己第一次构造时漏同步 Current Status mirror，修正后即符合，见 W1R2-Q-01。

## 2. 输入与变更对照表核对

| 文件 | 字节 | sha256 |
|---|---|---|
| `2026-10-16-2232-KW002-W1-rev2.md`（PD2，git blob `3c1d63fcf7227330697a9b6c4d8a397fbd7f6544`） | 31108 | `ff2d9f50070c3e1cd089c29db393a8e6785ed5952aec3cd29936aa64743f6ac2` |
| `2026-10-16-2232-KW002-W1-WA-rev2.md`（WA2） | 15268 | `e556f9346bfeb66795d806217249de2e4bbd2963a0a9333a3fa8627f3b50ee12` |
| `2026-10-16-2235-KW002-W1-Rev1-Rev2-changes.md` | 11403 | `0dbb2925e55bc694…9d5d` |
| `2026-10-16-2218-KW002-W1-Rev1-disposition.md`（22:19 确认） | — | `6cc989e9014abda5af1da4b8d51f7335b3f1a87827ddb3f752dd90dc5c53c5f5` |

- `diff -U0` PD1→PD2 为 31 个 hunk，WA1→WA2 为 16 个 hunk，与对照表所述相同。
- 47 个 hunk 逐一对到表中的行，没有表外改动。行号（左 Rev 1、右 Rev 2）与 hunk 头一致，例如：
  - PD `-71,2 +87,19` 对应 Q-06 / A-06 的 87–105；
  - PD `-135,2 +175,4` 对应 175–178 的 closeout / assignment-diff / T3 / `pr` 唯一性；
  - WA `-49,6 +49` 与 `-56,0 +52,36` 对应 W1-3 节与 `## Acceptance`（82–87）。
- "未改动"声明成立：PD 第 2 节事实表（16–24）、6.3（165–167）、第 9 节前五条，以及 WA 的 C 节，都没有落在任何 hunk 中。

## 3. W1R1-Q 关闭表

| Q-ID | 处置项 | 落点（Rev 2 file:line） | 状态 |
|---|---|---|---|
| Q-01 lifecycle 只有 2 项 bound | P-1 | PD:173、PD:185 | closed（复现：2 项 bound，`plan_approval` bound） |
| Q-02 W1-3 字面量 | P-1 | WA:49、WA:53–80（分支字面量 66、78；R→H 72；冻结 73） | closed |
| Q-03 快照加强 | P-1 | PD:116 | closed（实现注意见 W1R2-Q-04） |
| Q-04 worktree fixture | P-2 | PD:112 | closed（复现：git 2.47.3 下手工管理目录列出 linked、`locked held by test`、`prunable gitdir file points to non-existent location`，管理目录 mtime / ctime 前后不变） |
| Q-05 只归属 002 / kos_cleanup | P-1 | PD:70–71、PD:81 | closed（复现：KOS3506，无 KOS3110） |
| Q-06 RES-1 行与 RL 表 | P-1 | PD:87–105、PD:175 | closed（复现：634 B，KOS3101 ×1） |
| Q-07 kos_cleanup 子进程处理 | P-6 | PD:70、PD:122 | closed（复现：keep 为 exit 1、KOS3506；task root 缺失时加 KOS3517） |
| Q-08 git / env 加固 | P-6 | PD:75、PD:78 | closed |
| Q-09 report_only 尺寸、max-entries、去重 | P-6 / P-4 | PD:48、PD:64–67、PD:194 | closed |
| Q-10 Quality 用自己的 clone | P-3 | PD:200 | closed |
| Q-11 原话来源，C-1 / C-2 | P-6 | PD:32、34–36、149；WA:70、112、142 | closed（C-1 是否逐字未由本 lane 核对，见 W1R2-Q-06） |
| Q-12 五类、keep 用例、w1_steps | P-6 | PD:110、118、122 | closed |
| Q-13 围栏计数公式 | P-7 | PD:219 | closed（记入 History；复现值：`.md.txt` 为 2，其余为 0） |
| Q-14 responsibilities / decision_ref | P-7 | PD:221 | closed（记入 History） |
| Q-15 Q5 之外的目录 | P-7 | PD:222 | closed（记入 History） |

我对 Q1–Q6 的裁定（同意 Q1、Q2、Q4、Q6；加强 Q3；改判 Q5）都体现在 PD:227–232。Q3 写为"降低风险"，Q5 采用改判后的内容。

## 4. Findings

### W1R2-Q-01（Low）6.2 第 2 步没有写 Current Status mirror 同步

- 位置：PD:157（基线 PD2 `ff2d9f50…6ac2`）。
- 问题：第 2 步只列 `current_phase`，没有列 `## Current Status` 的 `Current Phase` mirror。
  - 实测：只改 envelope、不改 mirror 时，scratch-root `kos_validate` 为 `[KOS2006, KOS2238]`（`Current Phase mirror 与 canonical envelope 不一致`），偏离 PD:172 的"恰好 `[KOS2006]`"。按 PD:185 应停止并出新 revision。
  - 同步 mirror 后为 `[KOS2006]`。起草者的 fin2 也同步了 mirror（只读查看）。
- 建议：执行时把 mirror 设为与 envelope `current_phase` 逐字相同。可在 PR 描述或 History 注明，不必改正文。
- 「可记入 History / 请 Human 接受」

### W1R2-Q-02（Low）`--observations` 中 `open_pulls` 的键没有写明

- 位置：PD:177（基线 `ff2d9f50…6ac2`）。
- 问题：工具以裸分支名查表（`kos_ledger_check.py:430`、:1549-1550）。
  - 键为 `kos-workspace-002/w1-s1` 时：exit 0，KOS3127。
  - 键为 `shchnk1103:kos-workspace-002/w1-s1`（与 GET 的 `head=` 参数同形）时：exit 2，KOS3526。这是 fail-closed，不会误放行，但会白跑一轮。
- 建议：执行时写明键为裸分支名；观测文件中的 ref 带 matching-refs 的 `object.sha`；原始 GET 响应体一并落盘并在 History 记 sha。
- 「可记入 History / 请 Human 接受」

### W1R2-Q-03（Low）本 box 上在线 T3 必然失败，fallback 实际是主路径

- 位置：PD:177、WA:132（基线 PD2 `ff2d9f50…6ac2` / WA2 `e556f934…ee12`）。
- 问题：判断 1 表明，命令行 `-c` 无法传给工具内部的 `git ls-remote`，环境变量注入也会被清掉。所以在本 box 上只有 `--observations` 一条可用路径。
- 建议：
  - 在 History 中如实写"在线尝试 KOS3526 → 改用 GET 观测"；
  - 在 PR 描述或 History 注明：逐命令 `-c` 不是 git 配置改动，工程师自己的 fetch / push 可以使用。
  - 不需要改正文。
- 「可记入 History / 请 Human 接受」

### W1R2-Q-04（Low）V-W1-1 第 (4) 项审计 hook 的实现注意

- 位置：PD:116、PD:75（基线 `ff2d9f50…6ac2`）。
- 问题：
  - `sys.addaudithook` 装上后在进程内无法移除（PEP 578）。`tests/run.sh` 在同一进程里跑 412 个测试，hook 若无条件拒绝写入，会破坏后续测试。
  - 父进程的 hook 看不到 `kos_cleanup` 子进程内部的系统调用。子进程只由快照覆盖；"审计"只覆盖 argv，PD:75 的"快照与审计覆盖"应这样理解。
  - 事件清单还应含 `os.rmdir`、`os.truncate`、`os.link`、`os.symlink`、`os.chown`、`shutil.rmtree` 等。
- 建议：hook 只在被测调用期间由标志打开（或在子解释器中运行被测工具）。S1 实现审阅时按此核对。
- 「可记入 History / 请 Human 接受」

### W1R2-Q-05（Info）未填的 `<created_at>` 由 6.4 拦住，但 `kos_validate` 不拦

- 位置：PD:88–90（基线 `ff2d9f50…6ac2`）。
- 实测：
  - scratch-root `kos_validate` 仍为 `[KOS2006]`；
  - `--lifecycle`、`--consistency`、`--closeout`、`--assignment-diff` 都是 exit 2，KOS3403（`$.rows[0].created_at: matches no anyOf branch`）。
- 建议：
  - R 时加一条 `rg -c '<created_at>' docs/assignments/KOS-WORKSPACE-002.md` 为 0；
  - 工程师在 PR 描述中原样贴出 clone `logs/HEAD` 第一行。其他 lane 不能读工程师的 clone，这是唯一可复核的来源。
- 「可记入 History / 请 Human 接受」

### W1R2-Q-06（Info）C-1 / C-2 的"抄录"未由本 lane 逐字核对

- 位置：PD:34–36（基线 `ff2d9f50…6ac2`）。
- 说明：
  - 来源是 Architecture 报告 `docs/reviews/KOS-WORKSPACE-002-WDOC-S1-architecture.md:33-34`。按本 lane 规则不读 Architecture 产出，所以没有核对 PD:35 的括号文字（P-5 Q4 "补上"）是否在原文中。
  - 若原文没有，应标为 P-5 的补充，而不是"抄录"。
- 建议：由 Architecture lane 或 Human 核对。
- 「可记入 History / 请 Human 接受」

## 5. 复现（本 lane 自己的 scratch，均为 +08:00）

### 5.1 构造

- clone：`/workspace/kos-ws-002-review/tmp-w1r2q/dryb`，从 tmp-w1r1q/m 本地克隆，checkout `74e5035f`。
- 3 个本地 scratch 提交，从未推送：
  1. W-DOC closeout 替身：#52 carrier_history 项、WDOC AUTH consumed（字符串级改写）、finalH 报告原字节、Human 原话附件原字节；
  2. W1 记录：PD2 原字节（与 human-seen 文件 `cmp` 相等）、WA2 的 `.md.txt`、按 WA2 BEGIN/END 落库的 Decision 与 AUTH（只替换三种占位）、确认文件与审阅替身、phase_docs W1 rev 2、authorization_history、Gates、mirror；
  3. RES-1：从 PD:88 原样取 JSON，只替换 `created_at`，替身值为 `2026-10-16T16:30:00+08:00`；Resource Ledger 节由 PD:92–101 的模板去掉两格缩进得到。
- allowlist 按 6.1 Rev 2：去掉 `scripts/kos_ledger_check.py`、`tests/test_kos_ledger_wdoc.py`、`W1-S1-finalH`，加入原话附件，共 23 条路径。
- 第一次构造 `dry` 的 mirror 未同步，结果见 W1R2-Q-01。

### 5.2 6.4 期望（22:42:39，`dryb`，HEAD `95a3dd9`）

| 检查 | 结果 | 期望 |
|---|---|---|
| scratch-root `kos_validate` | `[KOS2006]` | 符合 |
| `--lifecycle --accept-proposed` | exit 0，KOS3418 ×3；bindings 为 W1 phase doc 与 plan，都 bound；`plan_approval` bound | 符合（不带 accept：exit 2，KOS3402 ×3） |
| `--consistency` | exit 0，KOS3418 ×3 | 符合 |
| `--closeout --repository shchnk1103/kos-agent-kit`（在线） | exit 1；KOS3418 ×3 + KOS3101 ×1（`$.rows[RES-1]`，`state 'live' does not satisfy the closeout gate`）；#51、#52 match；open `[]` | 符合（open PR 存在时的情形未复现，R 时核对） |
| `--assignment-diff`（B..HEAD） | exit 0，KOS3418 ×3；WDOC AUTH `M`，rule `PL section 5 AUTH lifecycle transition (field-level)` | 符合 |
| Resource Ledger 节 | 634 B；sha256 `1ea6b9bf20a1205d414bd0ab20bad9673f16387276a3bc8096a398aebc2a0a16`（随 created_at 变化；起草者用 17:30 时为 `c3e94f87…540a`）；`^## Resource Ledger` 恰好 1 行 | 符合 |
| `pr` 唯一性（PD:178 原命令） | `[51, 52]`，rc 0 | 符合 |
| 标题（`LC_ALL=C`） | 9 个，无重复，与 B 的集合差 0 | 符合 |
| 围栏（`pipefail`、`nullglob`） | WA `.md.txt` 为 2，其余 7 个文件为 0，rc 0 | 符合 |
| `git diff --check` | rc 0 | 符合 |
| `bash tests/run.sh`（22:44:30 起，`/workspace` 下） | `Ran 412 tests`，`OK`，rc 0 | 符合 |

### 5.3 T3 reconcile（22:42:46 GET，22:43 运行）

- 只读 GET：
  - `git/matching-refs/heads/kos-workspace-002/` 返回 HTTP 200，`[]`（sha256 `4f53cda1…b945`）；
  - `pulls?head=shchnk1103:kos-workspace-002/w1-s1&state=open` 返回 `[]`。
- RES-1 的 present 是替身，没有 lstat 工程师的 clone。

| 变体 | 结果 |
|---|---|
| v1 真实（当前无 ref） | exit 0，KOS3418 ×3；RES-1 present / none |
| v2 模拟本 PR 已打开（同 sha） | exit 0，KOS3418 ×3 + KOS3127 ×1（`origin:kos-workspace-002/w1-s1`）；无 KOS3115。符合 PD:177 |
| v3 ref 在、无 open PR | exit 1，KOS3115。与 PD:185 起草者所述一致 |
| v4 `open_pulls` 键带 owner | exit 2，KOS3526（W1R2-Q-02） |
| v5 sha 不同 | exit 1，KOS3115 |
| v6 RES-1 absent | exit 1，KOS3107 + KOS3114 + KOS3127 |

### 5.4 kos_cleanup dry-run

- 在 `dryc` 中进行：RES-1 locator 改指 scratch 空目录 `kc-res1`，未提交。
- 按 PD:70 的 argv 运行，22:45:00：
  - `--task-root kc-task`：exit 1，KOS3506（`$.rows.RES-1`）；
  - task root 缺失：exit 1，KOS3506 + KOS3517；
  - 两种情形都没有 KOS3110；kc-res1 与 kc-task 的 mode / size / mtime / ctime / ino 快照前后相同。

### 5.5 与起草者 fin2 对照

只读解析 `/workspace/kw001/w1rev2-scratch/out-fin2/*.json`，未运行其中任何脚本。

- 各项诊断集合与本 lane 的结果相同：validate `[KOS2006]`；lifecycle、consistency、adiff 为 KOS3418 ×3；closeout 为 +KOS3101；rec-obs-ok 为 +KOS3127；rec-obs-noopen 为 +KOS3115。
- rl.txt 为 634 B。
- tests.log 为 412 OK。

## 6. 判断

### 判断 1：逐命令 `-c credential.helper=` 加 gh helper 能否作为首选路径？

结论：**不能作为 T3 reconcile 的首选。** 它只适合工程师自己直接运行的 git 命令。T3 的首选仍是 PD:177 的 `--observations`。

在本 lane 自己的 clone（`/workspace/kos-ws-001-review/repo`，origin 为 GitHub HTTPS）中，只读 `ls-remote` 实测：

| 变体 | 结果 |
|---|---|
| 不覆盖 | rc 128，调用 `/usr/bin/gh` 报 not found，提示 `could not read Username` |
| 先 `-c credential.helper=` 再加 helper | rc 0，只调用 `/usr/local/bin/gh` |
| URL 作用域写法 | rc 0，只调用 `/usr/local/bin/gh` |
| 不先置空 | rc 0，但两个 helper 都被调用，`/usr/bin/gh` 报 not found 两次 |

据此逐项判断：

- **需要什么凭据：** reconcile 两种都要。
  - `git ls-remote` 需要 git 凭据（私有仓库 HTTPS）；
  - open PR 查询走 gh API（`LiveCarrierSource`），本 box 的 gh 可用。
- **为什么用不上：** 工具自行构造 `git ls-remote --heads <remote>`，并用 `scrubbed_environment()` 去掉全部 `GIT_*`（`kos_ledger_check.py:315-324`、:352）。
  - 命令行 `-c` 无法传入；
  - 实测用 `GIT_CONFIG_COUNT` 等环境变量注入时，直接运行 git 为 rc 0，工具仍为 exit 2、KOS3526。
  - 要让在线路径成功，只能改全局配置或 HOME / XDG。这属于 WA:132 的 `host_or_environment_action`，而且共享 box、共享 gh 账号 shchnk1103，会影响其他 agent。
- **置空顺序：** 空值必须在新 helper 之前。不带 URL 作用域的空值也会清掉全局中 URL 作用域的 helper 列表（实测只调用一个 helper）。
- **是否留下状态：** 不留。
  - `gh auth git-credential store` 不写文件：`~/.config/gh/` 的 mtime 前后不变；
  - 全局 git 配置未变：仍是 4 条 credential 项。
  - 建议同时设 `GIT_TERMINAL_PROMPT=0`，失败时不会挂起。
- **fail-closed：** 两条路径都满足。
  - 在线失败时为 KOS3526、exit 2，不输出部分结果；
  - 观测文件缺键或键错时，同样为 KOS3526、exit 2。
- **其他 lane 能否复现：** GET 观测文件只需要 gh 的 GET 权限，raw body 与 sha 记入 History 后，任何 lane 都能复现。`ls-remote` 的输出不进入工具报告，反而不可复核。

### 判断 2：RES-1 `created_at` 留作模板变量是否可以接受？

结论：**可以接受。**

- **何时、由谁填：** 由工程师在 6.2 第 4 步填写，取 clone `logs/HEAD` 第一条的时刻，换算为 `+08:00` 的秒级格式。
- **校验器是否拦：**
  - `kos_validate` 不拦（W1R2-Q-05）；
  - 4 个 6.4 检查都以 KOS3403 exit 2 拦下，fail-closed。
- **与 created_at_source、review_by 的关系：**
  - `created_at_source: executor_clock` 与"读 clone 自己的 reflog"相符；
  - `review_by` 是 date-time（`2026-12-31T23:59:59+08:00`），两者格式一致。
- **其他观察：**
  - 没有检查要求 created_at 晚于 baseline 提交时刻：替身 16:30 早于 74e5035f 的 21:42，仍然通过。baseline 的语义是登记时的 B，不是 clone 的初始 HEAD。
  - 节 sha 只能在填值之后确定，所以 PD:90 规定在 R 时写入 PR 描述，这是合理的。

## 7. 临时目录与披露

- 本 lane 新建的目录，都在 `/workspace/kos-ws-002-review/tmp-w1r2q/` 下，均未删除：
  - `bin/`、`out/`、`obs/`、`wt/`、`kc-res1/`、`kc-task/`；
  - scratch clone `dry/`、`dryb/`、`dryc/`、`dryd/`；
  - `scratch-root-R/`、`scratch-root-RB/`、`scratch-root-RD/`。
- `/dev/shm` 下的临时文件：`rl-main.txt`、`q2h0`、`q2h1`、`q2wt0`、`q2wt1`。
- 只读引用：`/workspace/kos-ws-002-review/tmp-w1r1q/m`（仅作为克隆源）、`/workspace/kw001/w1rev2-scratch`、`/workspace/kw001/human-seen`。
- 未触碰：`/workspace/kw001/kos-agent-kit`、`/workspace/kw001/kw002-work`（包括不 lstat RES-1）。
- 本 lane 自己的 clone `/workspace/kos-ws-001-review/repo` 只运行过 `ls-remote`。
- 没有修改 git 配置（只用命令行 `-c`）；没有安装任何东西。
- 本 box 由多个 agent 共用；GitHub 操作使用共享的 gh 账号 shchnk1103，只做 GET 与 ls-remote。没有 commit 推送、PR、评论、review、merge 或 rerun；没有接受任何 Decision，也没有签发或消费任何 AUTH。
- 没有读取任何 Architecture Reviewer 的产出：只引用了对照表中给出的 sha；W1R2-Q-06 涉及的文件也未打开。

已授权：只读差异核对、在本 lane scratch 中复现、只读 GET / ls-remote。
待授权：Human 确认 W1 Rev 2 并接受 W1R2-Q-01..06（默认：记入 History）；签发 Decision 与 AUTH 由 Human 决定。
Blocker：无。
