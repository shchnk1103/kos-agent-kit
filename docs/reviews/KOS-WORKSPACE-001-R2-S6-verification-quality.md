# KOS-WORKSPACE-001 R2 S6 合并后 Quality 核验报告

| 项 | 内容 |
|---|---|
| reviewer_ref | KOS Quality Reviewer（独立、只读 Quality lane；agent `a5c8e452-45a6-436f-bd24-be2a3668c72d`） |
| 性质 | R2 S6（kos-sim lease helper，PR #25）合并后独立 Quality 核验；同时核对中间的 record-only PR #24（REC-1，T5 处置）和 S6-C-1..10 |
| 被审对象 | ① PR #24：squash `a2b5a18f54ba358b2dcb55ad2083a3b1bda7a258`（单 parent `bc429c4`，2026-10-02 22:26:24 +08:00），head `467f2143d8d86507d5ead8ae76c73474b90adcd4`，2 个文件，+380/−3。② PR #25：squash `c2280de3ba399865e09aacfef35717f8d099ec26`（单 parent `a2b5a18`，2026-10-02 23:06:43 +08:00），head `bc4481d4e892ac0e0aba55e3f2dcfd7d90c0415d`，12 个文件，+2561/−12。两个 PR 的 head 与各自 squash 的树相同 |
| 基线 | `bc429c4`（S5 squash）→ `a2b5a18` → `c2280de`；冻结路径另对 `d68d1d6` 比对 |
| 日期 | 2026-10-02（Asia/Shanghai，+08:00），取数时段 23:09–23:30 +08:00 |
| 取数方式 | `git fetch`（含 `pull/24/head`、`pull/25/head`）+ `git archive` 到 scratch；`gh api` GET（pulls/24、25 及其 commits / files / timeline，6 个提交的 check-runs，actions runs，12 份 job 日志，activity，branches）；本地在 3 个解释器上跑全套；在 scratch 副本中复现执行方的 38 个变异，另做 64 个自有变异和 2 个对照；dogfood（`--assignment-diff`、`--registration`、`--reconcile` 等）在 scratch 中运行 |
| `.pyc` 规则 | 所有 Python 命令在 shell 级 `PYTHONDONTWRITEBYTECODE=1` 下运行并显式带 `-B`（`tests/run.sh` 内的 `python3` 依赖该环境变量；变异脚本对子进程同样设置并带 `-B`）。收尾核对：23:09 之后，scratch 目录之外新写入的 `.pyc` 为 0 |
| 证据等级 | 平台 GET 原文 + 本地复现；执行方证据只作对照 |
| 没能核验 | ① Human 21:54 / 22:02 的回复只见于执行方 History 的逐字引语（编排方转述），我无法看到聊天原文；② 2026-10-02 09:41:07 `npm install --global ws` 的执行者，只能确认是 box 用户、不是 root；③ Architecture S6 报告尚不存在 |
| 独立性 | 不接受任何 Decision，不消费任何 AUTH，不改 `/workspace/kw001/*`；Architecture 报告只核 hash |

## §1 结论

**Bounded Pass with conditions。**

- **合并与 CI**：PR #24 与 PR #25 都在各自最终 head 的全部 check（GitGuardian、3.10、3.12）结束后才合并，分别早 18 秒和 26 秒。push run 为绿；action pin 未变；矩阵仍是 3.10 / 3.12。
- **本地测试**：在 `c2280de` 上，3.10.21 / 3.12.14 / 3.13.5 都是 `Ran 224 tests` OK（`TMPDIR=/dev/shm`）。默认 `/tmp` 下三者都失败 20 个，全部在 `test_kos_cleanup`，pristine `bc429c4` 上也一样。
- **范围与记录**：范围、冻结路径、只追加、原字节落库、180 个 ID open 0、RES-14 / RES-15 删除与写回，全部可复现。
- **最重要的新问题**：执行方声称的“变异 38/38 杀死，存活 0”**不成立**（S6-Q-01，Medium）。
  - 原因：变异副本放在 `TMPDIR=/dev/shm/…`，而 `/dev/shm` 以 `noexec` 挂载。`ToolGuardTests` 中的 `os.access(kos_lease.py, X_OK)`（`tests/test_kos_lease.py:760`）因此对每个变异体都失败，基线本身是红的。执行方没有做“未变异对照”。
  - 我在可执行目录中重跑：**36/38**，M26（lease 文件 `O_NOFOLLOW`）和 M27（NaN）存活。执行方日志中每个变异体的失败数都恰好比我多 1，与上述原因一致。
- **我的 64 个变异**：杀死 41 个，存活 23 个。其中 13 个有实际意义（S6-Q-02），主要是 CLI 路径穿越防护、symlink 防护、`replace` 原子性和移交 receiver 的 lane 没有测试锁住。按我的探针观察，代码当前行为正确。
- **其他 findings**：时钟回拨时 lease 工具未处理异常（S6-Q-03，Low）；`/tmp` 的 overlayfs `st_dev` 问题属于环境，但暴露出 `test_kos_cleanup` 不封闭，以及工具在这类主机上会 fail-closed 误报（S6-Q-04，Low）。
- **S6-C-1..10**：C-4 未满足，但已按 T5 由 Human 处置并 resolved；C-7 只部分满足（变异证据失效）；其余满足。
- **没有违反安全规则的项。S7 开始不被 Quality 阻断。** 不过按 [H7] E-1 (iii)，S7 开始前须先有 E-1 合并修复 Decision + AUTH 的草案。

## §2 S6-C-1..10 状态

| 条件 | 状态 | 证据 |
|---|---|---|
| C-1 补记 S5 的 check | **满足** | History 22:26:24 条目的表格列出 `d7f106c` / `3db47c2` / `bc429c4` 以及 REC-1 的 `5a8ccc7` / `467f214` / `a2b5a18`：run、job、GitGuardian ID 和时刻，与我 GET 到的逐一相符；PR #23 合并命令为陈述（`--match-head-commit 3db47c2…`，未带 `--delete-branch`）；GET 原文在 `s6-work/get/` |
| C-2 补全 RES-14 `pr_ref` | **满足** | `fbd84e0`（删除之前）中已有 `{23, 3db47c2…, bc429c4…, #M-S1..S9}`；来源是 pulls/23、activity `45118657625` / `45119192327`、分支 GET（原文在 `res14/`）。RES-15 也已在 `fbd84e0` 中写入 `{24, 467f214…, a2b5a18…, #M-REC}` |
| C-3 RES-14 删除 | **满足** | `fbd84e0` 的全部 check 在 22:55:16 结束；RES-14 删除于 22:56:15–16（`git push origin --delete refs/heads/kos-workspace-001/r2-s5-cleanup`，rc 0，无 force，`res14/do.sh`）。我 GET 复核：activity `45263300015` `branch_deletion`，before `3db47c2e320119e6a0402f22244d2fc93f61941b`，14:56:16Z = **22:56:16 +08:00**；分支 404；PR #23 `head_ref_deleted`。写回在 `bc4481d`，23:06:43 合并（T2 期限 2026-10-03 22:56:16）。依据是 §7.4 人工核对（`pre.py` fail=0），`--branch-delete-check` 只作辅助 |
| C-4 T3 在 2026-10-02 15:39:30 前完成 | **未满足；已按 T5 处置** | 见 §3.2。逾期约 6 小时 25 分（补做的 reconcile 在 22:04:45）。处置依据 [H6]：Human 22:02 确认，F-1..F-6 逐项兑现，残余项 `T5-REC-1` 随 PR #24 合并 resolved |
| C-5 S5 finding 先处置 | **满足** | “§6 追加 10”在 `fbd84e0` 中（`fbd84e0→bc4481d` 只改 Assignment 与证据），早于 22:56:16 的删除和合并。我重数：183 行，**180 个不同 ID**（重复的只有 R2S3-05/06 与 S3-Q-02 的更新行），最后状态为 open 的 0 个；S5-Q-01..09 与 R2S5-01..10 各出现 1 次 |
| C-6 范围 | **满足** | 见 §3.3 |
| C-7 lease 测试 | **部分满足** | ① 只用 fake adapter 和临时 `--lease-root`；`~/.kos` 在测试前后都不存在（本 box 上从未存在），我的全部运行之后仍不存在。② V-L02-1..3、5..13 全部在 docstring 中被引用，vrows 的 S6 列表有 12 个 ID。③ 变异只在 scratch 中做，但**执行方的杀死率证据失效**（S6-Q-01）；实际 36/38，另有我的 13 个有意义存活（S6-Q-02） |
| C-8 环境 | **满足（附 Info）** | 执行方没有安装、没有建 worktree，Python 都带 `-B`，环境清单包含包清单与非 `.pyc` 写入。清单的时间窗只从 22:03 起，没有覆盖 10/01 17:56–17:58 的 root 平台写入；那批写入不是执行方所为，见 S6-Q-08 |
| C-9 `--registration` | **满足** | 执行方：exit 1，`registered_in_first_commit: true`，`rows_on_default` 15（`a2b5a18`），唯一非 info token 是 RES-2 @ `d68d1d6`。我在 `c2280de` 上复跑（`--default-branch origin/main --branch origin/… --branch-ref …`）：true，`rows_on_default` 16，first `fbd84e0`，merge_base `a2b5a18`，token 相同。另有可用性问题，见 S6-Q-05 |
| C-10 证据 | **满足** | 执行方测试日志首行都是 `python3 -B --version`；GET 原文齐全；变异在 scratch 中做、带 `-B` |

## §3 核对表

### 3.1 记录与 Human 文本

| 核对项 | 结果 |
|---|---|
| 2205 T5 原文 | box 文件完整 sha256 为 **`aa48030ddab652a32d08c60b26d3c6a00a3af29106c42ffa7db66ce5c397d366`**（3869 B），与声称一致。按 F-3 不新增文件，它以字节完全相同的子串嵌入在 R2 证据 REC-1 节（L621 起），我已逐字节核对 |
| 1615 S5 处置 | 原文在 box `/workspace/kw001/human-seen/2026-10-01-1615-S5-findings-disposition.md`，完整 sha256 为 **`afbf6b2dc563fc7bfc202fe73e5571cabf71050d6ad870cc62e8dcc50aca4318`**（7537 B）。仓库 `docs/product-decisions/human-seen/` 下的落库文件 hash 相同 |
| E-1..E-4 内容 | E-1：S6 照常进行；对真实路径立即禁用 `kos_cleanup --apply`；S7 开始前起草合并修复 Decision + AUTH（范围 `kos_cleanup.py`、`kos_ledger_check.py` 及其测试）。E-2：S5–S9 接受“托管 3.10/3.12 + 本地 3.13”，不再逐步追认。E-3：“不建 worktree”包括 fixture 与临时目录，继续只用 fake git runner。E-4：S4 Architecture 报告中审阅者身份措辞的更正，只在 History 记录。History 21:54 条目（L1760）逐字引用了 Human 原话，E-1..E-4 都已记录 |
| S5 报告落库 | Quality 报告在仓库中与 box 文件字节完全相同（`6a386c9f…16a4`，33823 B）。Architecture 报告只核 hash：`a0078715…f1c` 与 1615 所列、box 文件一致 |
| S5-Q-01 的处置 | **fix（carried，E-1 修复批）**：随 [H7] E-1 (iii) 待起草的合并修复 Decision + AUTH 处理，**不是**已发出的限定 AUTH，也没有交给 S7 文件列。在此之前 `--apply` 禁令有效。这次处置解除了 D-13 (a) 下 S6 merge 的 `UNKNOWN` |
| RES-15 来源 | 就是 PR #24 的 head 分支 `kos-workspace-001/r2-rec-1-t3-s5-overdue`。activity `45260117778` `branch_creation`（22:20:30，after `5a8ccc7`），推送 `45260535255`（→ `467f214`，22:25:12）；台账 `created_at` 由 executor_clock 22:05:32 更正为 platform_event 22:20:30 |
| RES-15 删除 | `git push origin --delete refs/heads/kos-workspace-001/r2-rec-1-t3-s5-overdue`（22:57:00–02，rc 0，无 force，`res15/do.sh`）；activity `45263365945` before `467f2143…`，14:57:01Z = **22:57:01**；分支 404；PR #24 `head_ref_deleted`（22:57:02）。写回在 `bc4481d`，23:06:43 合并（T2 期限 2026-10-03 22:57:01） |
| RES-16 | live，指向 `bc4481d`，`protected: false`。`fbd84e0` 中是 executor_clock 22:31:06，且没有 `pr_ref`；`bc4481d` 中更正为 platform_event 22:54:05（`45263106911`），`pr_ref` `{25, null, null, #M-S1..S9}`。按 phase doc L142，由 S7 删除 |
| ls-remote | 只有 `main` @ `c2280de` 与 RES-16 |
| 我的 reconcile（`c2280de`，23:23 +08:00，只读） | exit 0，RES-1..16 全部 `drift: none`（RES-1 / RES-16 present）。这只是观察，不能替代 PR #25 合并后的 T3 记录 |
| `--consistency` / `--size` / `--digest` | 均为 0。`--closeout` 为 1，只有 RES-1 / RES-16 `row_not_terminal`，符合预期 |

### 3.2 T3 逾期与 T5 处置（C-4）

- **期限与发现**：T3 期限 2026-10-02 15:39:30。活动记录显示，15:39:30 之后、22:20:30 之前没有任何 merge、删除或推送。逾期于约 21:55 被发现。
- **F-1**：History 22:04:45 条目逐项记录了违反行、应完成时刻、实际时刻、原因和后果；`T5-REC-1` 先登记为 open，PR #24 合并时 resolved，不计入 §7.4。
- **F-2**：22:04:45–55 在 `bc429c4` 上做只读 reconcile，exit 0，RES-1..14 全部 `drift: none`，`--timeliness` 报 `reconcile_overdue`，原文在 `rec1-work/`。我核对过原始 JSON。
- **F-3**：PR #24 只改 Assignment 和证据两个文件。
  - Assignment 的 envelope 只改了 `updated_at` 和 `extensions.kos.resource-ledger`（只有 RES-15 一行），节只改了 Current Status、Resource Ledger 和 History，History 是前缀扩展；证据文件是字节前缀扩展（74112 → 93677）。
  - 没有新文件，也没有代码，属 record-only。
  - 我复跑 `--assignment-diff --step S-REC`（`bc429c4..a2b5a18`，不带 supplement）：exit 0，只有 3 条 info。
- **F-4**：PR #24 在 `467f214` 的 check 全绿（22:26:06）后合并（22:26:24），合并时保留 RES-15。
- **F-5**：M-S1..S9 恢复后，S6 于 22:31 开始；RES-14 和 RES-15 按要求依次删除，before 分别是 `3db47c2` 和 `467f214`。
- **评估**：处置完整、按顺序兑现，与原文一致。PR #24 合并后的 T3 由 23:02:22–33 的 reconcile（RES-1..16 `drift: none`）满足，随 PR #25 合并入库，早于期限 2026-10-03 22:26:24。**PR #25 合并后的 T3 期限是 2026-10-03 23:06:43 +08:00，尚未到期**（S7-C-4）。

### 3.3 范围（C-6）

- **PR #25 diff**：S6 文件列 5 个（`kos_lease.py` 新增，100755；`kos_workspace.py`；`test_kos_lease.py`；`kos_lease_cases.json`；vrows），W 2 个，SUPP-1 第 6 项 5 个（3 个 A、2 个 M）。`git diff --check` 干净。
- **只追加**：`kos_workspace.py` 是 `a2b5a18` 版本的字节前缀，单个 hunk 在 L2105 之后 +31（`S6_CODES` KOS3204–3211 带碰撞检查，另有 L-02 常量）。证据、处置记录、review 索引都是字节前缀扩展。vrows 的 S5 行只在末尾补了一个逗号，并追加 S6 行（与 S5 时的做法相同）。
- **零差异**：
  - S2–S5 交付文件对 `bc429c4` 零差异：`kos_ledger_check`、`kos_plan_check`、`kos_cleanup` 及其测试和全部 fixture、schemas、schema / vrow 测试、`kos_workspace_cases.json`、CHANGELOG、README、templates、ops、`tests/run.sh`、`docs/design`、`docs/authorizations`、`docs/plans`。
  - §6.2 第 5 行冻结路径对 `d68d1d6` 零差异；`.github/` 零差异。`tests.yml` 仍按 SHA 固定（checkout@`3d3c42e5…`，setup-python@`5fda3b95…`）。
- **`--assignment-diff`（我复跑）**：
  - `--step S6 --supplement SUPP-1`（`a2b5a18..c2280de`）exit 0，只有 3 条 info。
  - 不带 supplement 时报 exit 1：`current_phase`、Stage deps，以及 5 个 SUPP-1 第 6 项路径，正好是 SUPP-1 放行的那些。
  - 两个盲点我人工复核过：只用了 SUPP-1（没有 S4 supplement）；`docs/reviews/` 与 `human-seen/` 下状态 A 的只有本 PR 的 3 份新文件，状态 M 的 2 份都是字节前缀扩展。
- **文件 hash** 与证据 S6 §1 一致：

  | 文件 | sha256 前缀 | 大小 |
  |---|---|---|
  | kos_lease.py | `4357a3df…` | 36044 B |
  | kos_workspace.py | `261d33d5…` | 110891 B |
  | test_kos_lease.py | `db261a41…` | 47871 B |
  | kos_lease_cases.json | `3da596dc…` | 2814 B |
  | vrows | `13296bff…` | 899 B |

- **新诊断码 KOS3204–3211**：都在 phase doc §3.3 的 `KOS32xx`（reservation / lease）空间内，按 S3–S6 只追加的规则加入，属于范围内。`lease_file_invalid` 和 `lease_owner_identity_unavailable` 的退出码是 2；没有一个码会在观察无法核实时 exit 0。`status` 在 owner 身份 `unknown` 时仍 exit 0，但它是只读列表，`owner_state` 原样输出，可以接受。

## §4 测试充分性与变异

### 4.1 lease 测试的隔离

- 25 个测试都通过 `LeaseCase.run_tool` 注入 `--lease-root <tempfile>`。不带 `--lease-root` 的只有 `test_default_lease_root`，它只做解析，不执行。
- 两个真实进程的并发测试，以及 `kl.main(["status", ...])`，都指向临时根。
- 模块会在结束时比对 `~/.kos` 的快照。
- 身份探针一律注入；只有 `test_real_proc_probe_is_stable` 和并发测试读真实的 `/proc`，都是只读。
- fake adapter 只记录调用，`performed: false`。

结论：隔离充分。

### 4.2 执行方 38 个变异（复现）

| 运行条件 | 结果 |
|---|---|
| 执行方原条件（`TMPDIR=/dev/shm/…`） | 38/38 “杀死”，与 `mutation.log` 相同 |
| 加入未变异对照 Z0 / Z1（no-op 替换） | 对照也“被杀死”（`failures=1`）。失败的是 `test_kos_lease_tool_guard`，原因是 `os.access(..., X_OK)` 在 `noexec` 的 `/dev/shm` 上返回 False（`/proc/self/mountinfo`：`/dev/shm … noexec`）。**基线是红的，结果无效** |
| 改用可执行目录（tmp-s6 下，overlay） | 对照通过。**36/38 杀死，存活 M26（读取 lease 文件时去掉 `O_NOFOLLOW`）和 M27（去掉 `parse_constant` 的 NaN 拒绝）** |

- 逐项比较：执行方日志中 36 个被杀变异的失败数都恰好比我多 1。只有 M37 相同：M37 改了码表，tool guard 本来就会失败。
- M27 实为等价变异：`ttl_seconds`、`pid` 等数字字段在 evaluator 中按整数检查，NaN 已经被拒（我直接调用 evaluator 验证过）。
- M26 有实际意义：一个指向别处、但内容 lease_id 一致的 symlink 会被跟随。

### 4.3 本审阅的 64 个变异（scratch 副本，3.13.5，`-B`，可执行 TMPDIR，先跑通过的对照）

- **杀死 41 个**：A1、A2、A3、A8、A9、A13、R1、R2、R3、C1–C6、C8、C10、K1–K3、K5–K7、O2–O4、O6–O8、O10–O12、P6、T1–T3、T5、T6、S1、S2、X1。
- **有意义的存活 13 个**：

  | ID | 变异 | 位置 |
  |---|---|---|
  | A4 | 不检查 lease 根本身是否 symlink（我的探针确认当前代码会拒绝，返回 64，但没有测试） | `kos_lease.py:198–201` |
  | A5 | 不检查 `_reclaimed` 是否 symlink | 同上 |
  | A6 | 锁文件去掉 `O_NOFOLLOW` | `:213` |
  | A7 | `replace` 改为原地截断写入，renew / transfer 的原子性没有被测试 | `:282–285` |
  | A10 | 取消 64 KiB 上限 | `:234–236` |
  | A11 | 默认 lease_id 不唯一（固定值） | `:513` |
  | R4 | kind 目录不存在时 `release` 静默 exit 0（当前代码报 `lease_absent`） | `:563–565` |
  | O5 | 移交时只核对 receiver 的 task，不核对 lane（同一 task 的另一 lane 可以接管，违反 V-L02-11 “只有被点名的 receiver 能确认”） | `:621` |
  | O9 | base 设备的读操作不需要 lease（当前代码要求 lease，V-L02-5 “非租约设备操作拒绝”没有被测试锁住） | `:678–694` |
  | P1 | `--lease-id` 允许 `/` | `:71` |
  | P2 | `--lease-id` 允许以 `.` 开头（这样的 lease 会被 `scan` 忽略，可能出现两个 exclusive 并存） | `:71`、`:248` |
  | P4 | `--kind` 不做校验（`root / kind` 可以逃出 lease 根，而且 `acquire` 在 `_checked` 之前就会先建目录） | `:354–357`、`:507–508` |
  | X4 | 没有注册 SIGTERM 处理；`hold` 被终止时不会 release | `:765` |

- **等价或影响很小的存活 10 个**：
  - A12：dot / underscore 开头的 `.json` 会因 lease_id 或位置校验而被判 invalid；
  - C7：`--beats` 为负数；
  - C9：微秒精度，`iso()` 本来就会截掉；
  - K4：boot_id 不可得时在 reclaim 路径不可达，`caller()` 先返回 unknown，只影响 `status` 的显示；
  - O1：owner 的键集合已由 schema 限定；
  - P3：lease_id 长度；
  - P5：`kos.` 命名空间；
  - T4：btime 行格式；
  - X2：pid 0；
  - X3：占位文本。
- **杀死率**：41/64 = 64%；去掉 10 个等价或影响很小的变异后为 41/54 = 76%。两组合计（执行方组按可执行条件计）为 77/102。

### 4.4 时钟边界（探针，不是变异）

- 时钟回拨到早于 `acquired_at` 时，`renew` 会抛出未捕获的 `RuntimeError`（`kos-sim built an invalid lease file: heartbeat_at precedes acquired_at`）。`accept-transfer` 也一样。
- 后果：CLI 以 Python 默认的 exit 1 结束，带 traceback，没有 `tool_result` JSON。`hold` 中出现这种情况时，不会 release，也没有 `stopped` 标记。
- 其他边界都正确：`now == expires_at` 视为过期；跳到 10 年后、owner 仍在时不回收；他 host、身份不可得、boot 变化、PID 复用的判定都正确。
- 见 S6-Q-03。

### 4.5 本地全套与 `TMPDIR`（第 2 项）

| 运行 | 3.10.21 | 3.12.14 | 3.13.5 |
|---|---|---|---|
| `c2280de`，`TMPDIR=/dev/shm/kq-s6/t<v>` | Ran 224 OK | Ran 224 OK | Ran 224 OK |
| `c2280de`，默认 `/tmp` | 224，failures=20 | 224，failures=20 | 224，failures=20 |
| `bc429c4`，默认 `/tmp`，只跑 `test_kos_cleanup` | — | — | 27，failures=20 |

- **现象**：box 根文件系统是 overlay（`0:39`，lowerdir 位于另一个块设备）。实测在同一个 `/tmp/tmp.X` 下：目录 `st_dev=39`，普通文件 `st_dev=40`。
- **原因**：这是 overlayfs 在各层不属于同一文件系统且未启用 xino 时的已知行为——非目录对象报告底层文件系统的设备号。box 自 2026-10-01 18:18:39 重启起才这样；S5 时（重启前）默认 `/tmp` 下是全部通过的。
- **工具逻辑**：`kos_cleanup.py:629–637` 拿根目录的 `st_dev` 与**每一层**后代的 `lstat().st_dev` 比较（`tree_entries` 用栈遍历全部深度）。不一致就报 `virtual_or_foreign_mount`，也就是**拒绝删除**（fail-closed）。
- **定性**：
  - 原因在环境，不是删除安全方面的缺陷：方向是保守的，不会误删。
  - 它也不是 S5-Q-01 D16 那种问题：D16 是“深层没有测试”，这里是检查确实覆盖了每一层，只是误报。
  - 但它暴露了两件事：
    - `test_kos_cleanup` 的 fixture 用真实 `lstat`，没有注入 `st_dev`（`tests/test_kos_cleanup.py:72–77` 只覆盖 `_devices` 中显式列出的路径），与 V-L01-10 中“不依赖宿主文件系统”的说法不符；
    - 在常见的容器 overlay 主机上，路径行一律无法清理（可用性问题）。
- **托管 CI**：ubuntu runner 的 `/tmp` 是普通文件系统，两份 push run 都是 224 OK。所以托管结果有效。差异只在本 box 的默认 `/tmp`，执行方已如实披露，并用 `/dev/shm` 规避。
- **新的耦合**：`/dev/shm` 是 noexec，这又导致变异证据失效（S6-Q-01）。所以本地全套只能把 tree 放在 overlay 上，同时把 `TMPDIR` 指向 tmpfs。执行方全套运行恰好是这样（tree 在 clone 里），但变异副本也放进了 `TMPDIR`，就踩到了 noexec。

## §5 偏差表

| ID | 偏差 | 严重度 | 违反安全规则 | 需 Human | 阻断 S7 开始 |
|---|---|---|---|---|---|
| D-1 | 变异证据失效：“38/38”实际是 36/38，且没有对照；未披露 | Medium（S6-Q-01） | 否 | 否 | 否；须在 S7 合并前更正 |
| D-2 | lease 测试有 13 个有意义的存活变异 | Low（S6-Q-02） | 否 | 是否纳入 E-1 修复批，由 Human 决定 | 否 |
| D-3 | 时钟回拨时异常未处理 | Low（S6-Q-03） | 否 | 同上 | 否 |
| D-4 | overlay `st_dev`：测试不封闭，工具 fail-closed 误报 | Low（S6-Q-04） | 否 | 否（已列入 E-1 修复批，作为观察） | 否；D-13 (a) 下 S7 merge 在处置前为 UNKNOWN |
| D-5 | `--registration` 依赖本地默认分支 | Info（S6-Q-05） | 否 | 否 | 否 |
| D-6 | owner 身份由调用方自报 | Info（S6-Q-06） | 否 | 否 | 否 |
| D-7 | 记录时序与文件命名 | Info（S6-Q-07） | 否 | 否 | 否 |
| D-8 | 非执行方的环境写入（root 平台预置、他人的 `npm -g ws`） | Info（S6-Q-08） | 否（不是执行方所为） | 否 | 否 |
| 已披露 | 3.13 只在本地验证（E-2）；`TMPDIR=/dev/shm`；重启后 git 身份用 `-c` 传入；mtime 为恢复后的值；M15 标签更正 | — | 否 | 已有依据 | 否 |

除 D-1 与 D-8 中 17:56–17:58 那批 root 写入外，没有发现其他未披露的偏差。

## §6 CI

| 提交 / 角色 | GitGuardian | run（事件） | 3.10 job | 3.12 job | 结束（+08:00） | 检出 |
|---|---|---|---|---|---|---|
| `5a8ccc7` PR #24 第一个提交 | 110877635599 | 37019216172（PR） | 110877647814 | 110877647701 | 22:21:42 | `d39cb83` = Merge 5a8ccc7 into bc429c4 |
| `467f214` PR #24 最终 head | 110879441785（22:25:17） | 37019743935（PR） | 110879458248 | 110879457763 | 22:26:06 | `39a8913` = Merge 467f214 into bc429c4 |
| `a2b5a18` push | — | 37019882949（push） | 110879932347 | 110879932089 | 22:27:16 | `a2b5a18` |
| `fbd84e0` PR #25 第一个提交 | 110891055174 | 37023161856（PR） | 110891063359 | 110891063821 | 22:55:16 | `03f0316` = Merge fbd84e0 into a2b5a18 |
| `bc4481d` PR #25 最终 head | 110895556259（23:05:52） | 37024500057（PR） | 110895562378 | 110895561982 | 23:06:17 | `5fc4079` = Merge bc4481d into a2b5a18 |
| `c2280de` push | — | 37024650731（push） | 110896070413 | 110896070554 | 23:07:30 | `c2280de` |

- 全部 success，`run_attempt` 都是 1。
- 12 份 job 日志的解释器是 CPython 3.10.21 / 3.12.14。REC-1 的 run 为 `Ran 199 tests`，S6 的 run 为 `Ran 224 tests`，都是 OK。
- 合并时刻：PR #24 在 22:26:24，比最后一项 check 晚 18 秒；PR #25 在 23:06:43，晚 26 秒。

## §7 证据完整性

- 证据 S6 节 §1–§7 与 History 条目（21:54、22:26:24、22:31:06、22:54:05、22:56:16）相互一致，也与平台 GET 一致。
- 原始输出都在 `s6-work/`、`rec1-work/`，包括 `res14/`、`res15/` 的 `do.sh` / `do.log` / `pre.py` / GET 原文和 `get/`。
- **例外**：证据 S6 §2 中“变异 38/38，存活 0”（`docs/evidence/KOS-WORKSPACE-001-R2-implementation.md:968`）与事实不符（S6-Q-01）。
- RES-14 / RES-15 receipt 的 `executor_statement` 与 `do.sh` 中的命令一致。
- RES-15 辅助调用第一次用法错误（多了一个冒号）的情况已如实记录。

## §8 新 findings

> 基线 SHA 都是 `c2280de`（对比 `a2b5a18`；REC-1 对比 `bc429c4`）。每条注明 D-13 (a) 下的“指向何处”。

**S6-Q-01（Medium，未披露）：执行方的 S6 变异证据失效**
- **位置**：
  - `docs/evidence/KOS-WORKSPACE-001-R2-implementation.md:968`（“38 / 38 杀死，存活 0”）和 Assignment History 中对应的 S6 条目；
  - 执行方脚本 box `/workspace/kw001/s6-work/mutate.py`（变异副本放在 `tempfile` 下，而 `TMPDIR=/dev/shm/…`）；
  - 失败的测试是 `tests/test_kos_lease.py:760`。
- **现状**：
  - `/dev/shm` 是 noexec，未变异的副本本身就失败 1 个测试，所以每个变异体都显示“killed”，实际证据力为零。
  - 在可执行目录中重跑结果是 36/38，M26 存活（有意义），M27 存活（等价）。
  - 执行方没有对照运行，也没有披露这一点。
  - 代码本身没有问题。S6-C-7 中“报告杀死率与存活清单”的要求按字面没有满足。
- **建议**：
  - S7 记录 PR 中按只追加方式更正：注明原证据无效、实际为 36/38、列出存活变异。
  - 今后的变异脚本必须先跑一次未变异对照并确认通过；变异副本不得放在 noexec 挂载上（或者让 `TMPDIR` 只给测试用，副本另放）。
  - M26 纳入 S6-Q-02 的补测试。
- **指向**：证据流程。它不指向共享库或台账规则，不触发 D-13 (a)；但须在 S7 merge 前按 M-03 处置。

**S6-Q-02（Low）：lease 守卫有 13 个有意义的存活变异（另加执行方组的 M26）**
- **位置**：`scripts/kos_lease.py:71`、`:198–201`、`:213`、`:228`、`:234–236`、`:282–285`、`:354–357`、`:513`、`:563–565`、`:621`、`:678–694`、`:765`。测试在 `tests/test_kos_lease.py:458`（移交）、`:511`（invalid file）、`:551`（symlink 只覆盖 kind 目录）、`:569`（op 守卫）。
- **现状**：见 §4.3。按我的探针，代码当前行为正确（`--kind ../x`、`--lease-id a/../b` 返回 64；symlink 的根返回 64；symlink 的 lease 文件报 `lease_file_invalid`；base 设备不带 lease 的读操作被拒）。但这些行为都没有测试固定。O5（移交时 lane 不核对）直接落在 V-L02-11 的语义上。
- **建议**：
  - `kos_lease.py` 及其测试从 S7 起冻结（不在 S7 文件列），也不在 [H7] E-1 的修复范围（只含 `kos_cleanup` / `kos_ledger_check`）内。所以需要由 Human 决定：把这两个文件纳入 E-1 合并修复 AUTH，或者作为已知限制写进 S7 的 ops 合同。
  - 在补测之前，lease 工具只能用于 fake adapter 的场景（R2 本来就不做真实 lease 操作，phase doc L79）。
- **指向**：L-02 lease 工具，不是 L-01 台账规则或共享库，所以不触发 D-13 (a)。

**S6-Q-03（Low）：时钟回拨时 `renew` / `accept-transfer` 的异常没有被处理**
- **位置**：`scripts/kos_lease.py:552`、`:630`（`_checked`，`:498–501` 抛出 `RuntimeError`）；`:749–756` 只捕获 `UsageError`；`hold`（`:716–739`）只捕获 `KeyboardInterrupt`。
- **现状**：当 `now < acquired_at` 时抛出 `RuntimeError`，CLI 以 exit 1 结束，带 traceback，没有 JSON，违反 §3.3 “确定性 JSON + `tool_result`”。`hold` 中出现时，lease 不会 release，要等 TTL 过期。没有任何测试覆盖时钟回拨。
- **建议**：时钟回拨时输出一个确定性诊断（例如 `lease_file_invalid`，或新增一个 clock token），exit 2；`hold` 应当 release 或者明确标记 stopped。代码修复的归属同 S6-Q-02。
- **指向**：L-02 lease 工具，不触发 D-13 (a)。

**S6-Q-04（Low）：overlay 主机上 `test_kos_cleanup` 不封闭，`kos_cleanup` 会 fail-closed 误报**
- **位置**：`scripts/kos_cleanup.py:629–637`；`tests/test_kos_cleanup.py:72–77`。
- **现状**：见 §4.5。原因在环境，托管 CI 不受影响。这不是删除安全问题，但测试依赖宿主文件系统，与 V-L01-10 的说法不符；在常见的容器 overlay 上，路径行一律报 `virtual_or_foreign_mount`。执行方只把它作为“观察，非 finding”放进 E-1 修复批，没有作为 finding 编号并按 M-03 处置。
- **建议**：
  - 作为正式 finding 编号，纳入 E-1 修复批：fixture 注入 `st_dev`；在 ops 合同中说明 overlay 与 xino 的情况，以及“设备不一致 → 拒绝”的已知误报。
  - 在 S7 记录中写明：在本 box 上，本地测试必须把 tree 放在可执行的目录、把 `TMPDIR` 指向 tmpfs。
- **指向**：**L-01 清理工具**。按 D-13 (a)，在 M-03 处置前，R2 AUTH 对下一次 merge（S7）为 `UNKNOWN`。

**S6-Q-05（Info）：`--registration` 依赖本地 `main`**
- **位置**：`scripts/kos_ledger_check.py`（`--registration`，默认分支取本地 `main`；`--default-branch`）。
- **现状**：我在本地 `main` 落后 11 个提交的 clone 上运行，不带 `--default-branch`，得到 `rows_on_default` 5、first `3d8b1b8`、`registered_late`，全是误报。加上 `--default-branch origin/main` 后结果正确。
- **建议**：与 S5-Q-08 同类，并入 E-1 修复批（默认分支改用 `<remote>/<default>`，或者在本地分支落后时报用法错误）。在此之前，判读时一律显式传 `--default-branch origin/main`。
- **指向**：台账工具（klc，L-01）。属于可用性问题，不影响 S6 的结论；由于指向 L-01，处置前同样受 D-13 (a) 约束。

**S6-Q-06（Info）：lease 的 owner 身份由调用方自报**
- **位置**：`scripts/kos_lease.py:466–473`（`caller()` 用 `--owner-pid` 加 `--task` / `--lane` / `--runtime-instance`）。
- **评估**：本机上任何同用户进程，只要提供相同的字符串和 owner 的 pid，就会被当作 owner，可以续约、释放或移交。“非 owner 续约被拒绝”只能防误操作，不是认证。这与设计中“同一 host、协作式”的前提一致。
- **建议**：S7 在 `ops/workspace-resources.md` 的 lease 章节写明这一威胁模型。
- **指向**：ops 合同（S7 文件列内）。

**S6-Q-07（Info）：记录时序与文件命名**
- **位置**：Assignment History：[H6] 22:02 条目在 L1716，[H7] 21:54 条目在 L1760（追加的顺序与时间顺序相反）；box `human-seen/2026-10-02-2205-T5-…md` 的 mtime 是 21:56，Human 确认在 22:02，文件名中的“2205”与这两个时间都对不上。
- **评估**：History 是只追加的，这种顺序可以理解：[H7] 按 F-3 不能进 PR #24，随 S6 落库。不影响完整性。
- **建议**：今后 human-seen 文件名用起草时刻，或者在记录中注明命名规则；倒序追加的条目在开头加一句“补记”。
- **指向**：记录。

**S6-Q-08（Info）：2026-10-01 15:39 之后 box 上的非执行方写入**
- **root 平台预置（重启前）**：
  - 10/01 17:56–17:58：`/usr/local/bin` 下的 `box-*`、`sand-*`、`bun`、`playwright-*`、`printing-press-library` 等，`/usr/local/lib/pnpm`，以及 apt `libreoffice-*` / `fontconfig`（apt 日志 09:58 UTC = 17:58 +08:00）；
  - 10/01 19:38：`sand-playwright-mcp`。
- **root 平台写入（S6 期间）**：10/02 22:34:16 `cursor-agent-store-fuse`。
- **box 用户写入**：
  - 10/02 09:41:07 `npm install --global ws`（8.22.0，`~/.local/lib/node_modules/ws`，执行方已披露）以及 4 次 `npm root --global`；
  - 10/02 08:43 / 12:36 有人 import `websockets`，写了 22 个 `.pyc`（只有字节码，不是安装）。
- **系统解释器**：uv 3.10 / 3.12 目录和 `/usr/lib/python3*` 在 10/01 18:20 之后，没有新的非 `.pyc` 文件，也没有新的 `.pyc`。18:18–18:21 有 9971 个文件的 mtime 是重启恢复造成的。没有新的 dist-info，`mss` / `websockets` 的 dist-info mtime 也是恢复值。
- **评估**：没有证据表明执行方安装过任何东西。执行方的清单时间窗从 22:03 开始，所以没有覆盖 17:56–17:58 那批 root 写入（未披露，但不归责于执行方）。
- **建议**：S7 的环境清单时间窗从上一次检查的结束时刻起算，并区分 root（平台）写入与 box 用户写入。
- **指向**：环境。

## §9 S7 条件

1. **S7-C-1 补记 S6 的 check**：在 S7 History 中补记：
   - `fbd84e0`：run 37023161856（3.10 110891063359 / 3.12 110891063821），GitGuardian 110891055174；
   - `bc4481d`：run 37024500057（3.10 110895562378 / 3.12 110895561982），GitGuardian 110895556259（23:05:52）；
   - squash `c2280de`：23:06:43，单 parent `a2b5a18`，合并命令与 `--match-head-commit bc4481d…` 的陈述；
   - push run 37024650731（3.10 110896070413 / 3.12 110896070554）。
   - GET 原文要保存。
2. **S7-C-2 补全 RES-16 `pr_ref`**：删除前补成 `{25, bc4481d…, c2280de…, #M-S1..S9}`，来源须非循环：pulls/25、activity `45263106911`（creation 22:54:05）与 `45264126580`（push `fbd84e0→bc4481d` 23:05:24）、分支 GET。
3. **S7-C-3 删除 RES-16**：S7 PR 第一个推送提交的 check 全绿、且两条 lane 的 S6 finding open 为 0 之后，用 `git push origin --delete refs/heads/kos-workspace-001/r2-s6-lease-helper` 删除，不用 force。
   - 依据是 §7.4 人工核对，`--branch-delete-check` 作辅助；
   - before 必须是 `bc4481d4e892ac0e0aba55e3f2dcfd7d90c0415d`；
   - T2：24 小时内写回。
4. **S7-C-4 PR #25 合并后的 T3**：期限 **2026-10-03 23:06:43 +08:00**，覆盖 RES-1..16 与 S7 的新行。若 S7 PR 无法在期限前合并，按 [H6] F-6，至迟在 **2026-10-03 19:06:43 +08:00** 开 record-only PR 保住期限。不要再等 Human 的下一次确认。
5. **S7-C-5 处置 S6 finding**：两条 lane 的 S6 finding（S6-Q-01..08 与 Architecture S6 报告中的 finding）须在 S7 合并前、RES-16 删除前按 M-03 处置完毕，计数为 180 + N，open 0。S6-Q-04 与 S6-Q-05 指向 L-01 工具，处置前 R2 AUTH 对 S7 merge 为 `UNKNOWN`（D-13 (a)）。
6. **S7-C-6 更正 S6 变异证据（S6-Q-01）**：
   - 按只追加方式更正证据 L968 及对应的 History 条目；
   - 重跑执行方的 38 个变异：副本放在可执行目录，第一项先跑未变异对照且必须通过；报告 36/38 与存活清单；
   - S7 若有任何变异测试，同样执行。
7. **S7-C-7 E-1 合并修复 AUTH 草案**：按 [H7] E-1 (iii)，S7 开始前须有 Decision + AUTH 草案，供 Human 逐字确认。草案中须明确以下各项是否纳入（`kos_lease.py` 不在 E-1 原定范围内，须另作裁定）：S5-Q-01、S5-Q-02、S6-Q-02、S6-Q-03、S6-Q-04、S6-Q-05。`kos_cleanup --apply` 对真实路径的禁令继续有效；不做任何真实 lease 操作。
8. **S7-C-8 范围**：
   - diff 只限 S7 文件列：`ops/workspace-resources.md`、`ops/planning-lifecycle.md`、`ops/contract-registry.md`、`tests/test_kos_contract_registry.py`、vrows；`docs/project-adaptation.md` 另需 D-7 的 Human 确认。另加 W 与 SUPP-1。
   - S2–S6 交付文件（含 `kos_lease.py`、`test_kos_lease.py`、`kos_lease_cases.json`）、冻结路径零差异；`tests.yml` 仍按 SHA 固定。
   - 运行 `--assignment-diff --step S7 --supplement SUPP-1`，并人工核对两个盲点。
9. **S7-C-9 V-REG-1 / V-REG-2**：`ops/contract-registry.md` 与 `kos_workspace.py` 的 `CODES` / `TOKEN_TO_CODE` 做双向核对，至少包括 S3–S6 追加的全部码（含 KOS3528–3532 与 KOS3204–3211），逐项写出 token 与退出码。lease 章节写明 S6-Q-06 的威胁模型，以及 S6-Q-04 中 overlay 的已知误报。
10. **S7-C-10 环境与证据**：
    - 不安装、不建 worktree；所有 Python 带 `-B`；
    - 环境清单从 2026-10-02 22:28 起算，区分 root（平台）写入与 box 用户写入，并列出非 `.pyc` 写入和其他包管理器的写入；
    - 本地全套把 tree 放在可执行目录、`TMPDIR` 指向 tmpfs，日志首行打印 Python 版本和 `TMPDIR`；GET 原文都保存。
11. **S7-C-11 `--registration`**：按 token 判读，显式传 `--default-branch origin/main`（S6-Q-05），`--branch` 用本地分支名或同时给 `--branch-ref`；`registered_in_first_commit: true`，`rows_on_default` 非空（在 `c2280de` 上为 16）。

## §10 是否阻断

- **S7 开始：不被 Quality 阻断。** 但须满足 [H7] E-1 (iii) 的前置条件：先有合并修复 Decision + AUTH 草案（S7-C-7）。
- **S7 合并与 RES-16 删除**：受 S7-C-2、C-3、C-5、C-6 约束。S6-Q-04 / S6-Q-05 处置前，R2 AUTH 对 S7 merge 为 `UNKNOWN`。
- 没有违反安全规则的项，没有 Fail 级问题。

## §11 边界声明（含无法避免的改动）

- 本审阅只做了 `gh api` GET 和 `git fetch`。没有 commit、push、PR、merge、删分支或评论，没有接受任何 Decision，没有消费任何 AUTH，没有安装任何东西。Architecture 报告只核了 hash。没有修改 `/workspace/kw001/*`：执行方的 `mutate.py` 只是复制到我的 scratch 后改了路径。
- **我造成的改动**：
  - `repo/` 中 `git fetch` 更新了 `origin/*` 远端跟踪 ref，并新建了本地 ref `refs/review/pr24`、`refs/review/pr25`（指向 `467f214`、`bc4481d`）。收尾时已用本地 `git update-ref -d` 删除这两个 ref；`origin/*` 的更新保留，属于只读同步。
  - 在默认 `/tmp` 下跑全套时，测试的 `TemporaryDirectory` 在 `/tmp` 中创建并删除了临时目录，`/tmp` 本身的 mtime 因此改变；我的 `/tmp` 设备号探针用 `mktemp -d` 建的目录也已删除。
  - `/dev/shm/kq-s6/` 与 `/workspace/kos-ws-001-review/tmp-s6/` 已在写完报告后删除。
  - `~/.kos` 始终不存在。我没有运行任何 npm 命令。scratch 之外新写入的 `.pyc` 为 0。
- 本报告不等于 Product、Architecture、Gate、合并或发布批准。

## 收尾

- **已授权**：
  - S7 按 `AUTH-KOS-WORKSPACE-001-R2`（含 SUPP-1）执行，以 E-1 草案先行为前提；
  - RES-16 的删除依 `AUTH-KOS-WORKSPACE-001-R2-BRANCH-DELETE`，须满足 S7-C-2、C-3、C-5；
  - [H6] F-6 允许的 record-only PR，用于保住 S7-C-4 的期限。
- **待授权**：
  - 两条 lane 对 S6 finding 的 M-03 处置；
  - Human 对 E-1 合并修复 Decision + AUTH 的逐字确认，包括是否把 `kos_lease.py` 及其测试（S6-Q-02 / S6-Q-03）纳入；
  - `docs/project-adaptation.md` 的 D-7 确认（如果 S7 要改它）。
- **Blocker**：无。S7 开始不被 Quality 阻断；S7 合并以 S7-C-5、S7-C-6 为前提。
