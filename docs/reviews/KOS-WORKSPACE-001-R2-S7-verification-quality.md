# KOS-WORKSPACE-001 R2 S7 合并后核验（Quality lane）

- **角色：** 独立、只读的 KOS Quality Reviewer。
- **核验对象：** PR #27（`kos-workspace-001/r2-s7-ops-registry`，最终 head `7e48532adc3de61fc748aa1f1ddffa7399c7be32`）squash 为 `b0b560c8d313fc0be087e64bd5428a75617c7e8f`（单 parent `6878b9a`），合并于 2026-10-03 15:53:13 +08:00。
- **基线：** 代码与 FIX-1 文件以 `6878b9a` 为准；S7 交付以 `b0b560c` 为准。
- **核验时间：** 2026-10-03 15:56–16:15 +08:00。
- **引用（完整 sha256 已核对，全文已读）：**
  - [F1D] `/workspace/kw001/human-seen/2026-10-03-1329-FIX1-findings-disposition.md`，`a1f7499ffdec53dbb1d8056032e1c697e8c11d584526f0653470161bb4a50697`（21679 B）；
  - [R1528] `/workspace/kw001/human-seen/2026-10-03-1528-S7-premerge-rulings.md`，`d8d948232023ddf8ac213b73fdd0045a1dea15beaf5951de038e19c4c77b7e1c`（1975 B）。
- **执行方证据：** `/workspace/kw001/s7-work/`（只读）。

## §1 结论

**Bounded Pass with conditions。**

- 请求方的 12 项声明全部独立复现或核实，没有发现与声明相反的事实。
  - 292 个测试在 3.10.21 / 3.12.14 / 3.13.5 上，tmpfs 与 overlay `/tmp` 都通过。
  - V-REG-1 / V-REG-2 双向差集为空。
  - 执行方的 6 个变异全部复现为 killed，对照先行且通过。
  - RES-17 按 T1 删除并写回；本 lane 复跑 T3 reconcile，RES-1..18 全部无漂移；open 为 0。
  - CI 全绿且早于合并；两项禁令持续有效。
- 新 finding 6 项：Low 1（S7-Q-01），Info 5（S7-Q-02..06）。都在文档或流程层面，不影响代码行为。代码相对 `6878b9a` 零 diff。
- **S8 开始：不阻断。**
- **S8 合并：** 须先按 M-03 处置 S7 两条 lane 的 finding（216 + N 个 ID 中 open 为 0）。S7-Q-01、S7-Q-05 指向 L-01 合同与台账工具，建议按 D-13 (a) 处理。
- **无 Blocker。**

## §2 FIX-1 处置在 S7 中的落实（[F1D] 与 [R1528]）

| FIX-1 finding | [F1D] 处置 | S7 落实情况 |
|---|---|---|
| FIX1-Q-01（20 个存活变异） | 已知限制 + carried，载体 FIX-2（G-3），优先 QL14、QL15、QB4c、QH6；清理工具相关项为 `--apply` 禁令的解除前置条件 | **按设计未在 S7 处理**：S7 不得改代码或测试。本 lane 复跑四个优先变异，全部仍存活（§4.3），与 carried 一致。合同 `ops/workspace-resources.md:306` 把前置条件只写成 “G-3”，没有写成 `--apply` 禁令的明确前置条件，见 S7-Q-01 |
| FIX1-Q-02（B9 范围） | G-4 追认为 [E1] §2.1 S5-Q-01 行范围内的 fail-closed 收窄，按 D-13 (a) 记偏差；S7 History 追加范围解释 | 已落实：Human 2026-10-03 14:43 +08:00 逐字确认“G-4 追认 B9”；处置记录 §6 追加 12 中 FIX1-Q-02 / R2F1-07 记为 accept（追认，偏差） |
| FIX1-Q-03 | record：登记表注明转发 token；守卫改写归 FIX-2 | 已落实：登记表 L170–173。但 KOS3418 的描述与代码不符，见 S7-Q-02 |
| FIX1-Q-04 | 已知限制 + carried；真实 adapter 禁令的解除前置条件 | 已落实：`ops/workspace-resources.md:300` |
| FIX1-Q-05 | 环境清单不截断，apt / dpkg mtime 单列 | 已落实：`env/envcheck-1.log` root 5 行、box 用户 51 行全部列出；apt / dpkg 日志 mtime 单列（均为 2026-10-01 17:58:16）。窗口截止时间见 S7-Q-04 |
| FIX1-Q-06 | 只追加更正 | 已落实：Next handoff 写明 “13:30 → 12:50” 的更正；AUTH 状态与 “PR #26 待合并” 已同步 |
| FIX1-Q-07 | 已知限制（G-5）+ 工具侧 carried | 已落实：合同 L307。RES-18 在本 PR 中又出现一次同类更正，见 S7-Q-05 |
| FIX1-Q-08 | accept | 已记录流程说明 |

[R1528] 四项裁定均按默认落实，Human 于 15:48 +08:00 逐字确认，History L2108–2114 记有原话：

- (a) KOS3527 在登记表中按现值登记为死表项（`ops/contract-registry.md:157`），测试断言该行含“死表项”。
- (b) 合同写明谓词 3 响应体存的是规范化 JSON 文本（`ops/workspace-resources.md:197–198、313`）。
- (c) 已关闭。
- (d) `docs/project-adaptation.md` 零 diff，在 History 中记为待处理项。

## §3 核对表

| # | 声明 | 结果 | 依据 |
|---|---|---|---|
| 0 | PR #27 / squash / 合并时刻 / RES-18 保留 | ✓ | pulls/27：merged，head `7e48532`，merge_commit `b0b560c`，merged_at 2026-10-03 15:53:13 +08:00；`b0b560c` 单 parent `6878b9a`，树 `8ae80f8f` 与 `7e48532` 相同；activity 45325709021（pr_merge）；branches GET 返回 `7e48532`（RES-18 在线）；`merge.log`：`--squash --match-head-commit 7e48532…`，不带 `--delete-branch` |
| 1 | 292 测试 OK | ✓ | 本 lane 在 `b0b560c` 上做 3 个解释器 × 2 种 TMPDIR（`/dev/shm` tmpfs 与 `/tmp` overlay），6 次全部 “Ran 292 … OK”；另跑 `test_h01_validation.sh`，PASS |
| 2 | V-REG-1 / V-REG-2 双向 | ✓ | §4.1 独立重算 |
| 3 | 登记表测试变异 6/6 | ✓ | §4.2 复现；本 lane 另加 33 个，杀死 29 个 |
| 4 | 范围 / 冻结 / 零 diff | ✓ | §5 |
| 5 | RES-17 删除 | ✓ | §6 |
| 6 | T3 reconcile | ✓ | §6 |
| 7 | 环境清单 / 安装 | ✓ | §7 |
| 8 | 逐字节落库 | ✓ | §7 |
| 9 | open 计数 | ✓ | §6 |
| 10 | AUTH consumed / 状态同步 / FIX-1 checks 补记 | ✓ | §6 |
| 11 | CI | ✓ | §8 |
| 12 | 禁令 | ✓ | §7 |

## §4 测试、V-REG 与变异

### 4.1 V-REG 独立重算（不复用执行方脚本或仓库测试）

- **静态与运行时对照：** AST 静态解析 `kos_workspace.py` 中全部 `*CODES` 字典字面量，得到 92 项（`CODES` 61、S3 8、S4 10、S5 5、S6 8），无重复键。与 import 后运行时的 `CODES` 逐项比对（退出码常量 `EXIT_PASS=0`、`EXIT_BLOCKED=1`、`EXIT_UNKNOWN=2`），完全一致；运行时没有静态表之外的码。
  - S3-Q-05 类的 import 时改写：只发生在 4 个追加循环中，每个循环在碰撞时 `raise`。全文件对 `CODES[` / `TOKEN_TO_CODE[` 的赋值只在这 4 处（L1778–1779、2000–2001、2095–2096、2128–2129）。
  - `TOKEN_TO_CODE` 与 `CODES` 互为逆映射（92 项）。
- **登记表：** 用独立正则扫全文 `| KOSxxxx | \`token\` | n |`，得到 92 行、92 个唯一码。
  - 登记表减 `CODES`、`CODES` 减登记表都为空，token 与退出码全部相等。
  - 登记表中提到的 KOS 码全部在 `CODES` 内。
  - KOS3204–3211 逐项相等。KOS3528–3532 依次为 `snapshot_digest_mismatch` 2、`snapshot_row_changed` 2、`main_or_locked_worktree` 1、`target_absent` 1、`future_rows_bound_exceeded` 1，相等。
  - 退出码分布为 1：59、2：30、0：3，与登记表计数句一致。
- **工具实际发出的 token（含常量与转发）：** 对 5 个工具做 AST 扫描（`diag` / `add` / `stop` / `fail` 等调用的首参，字面量或模块级常量）。
  - 没有任何未登记的 token 被发出。全部 92 个已登记 token 都在至少一个工具中以字面量出现（KOS3527 只在码表中出现，工具守卫测试断言工具源码不含它）。
  - kos_lease 发出 12 个 token，其中常量 `BASE_SET_UNRESOLVED_TOKEN = "record_unreadable"`（`kos_lease.py:87`）已覆盖。
  - 转发路径 `diags.extend`（`kos_lease.py:561`、`:575`）：`load_records_checked` 的传递闭包只发出 `record_unreadable`；`interpret_extensions` 的闭包发出 `extension_namespace_unknown`、`extension_version_unsupported`、`extension_schema_invalid`、`proposed_version_non_authoritative`。
  - 但 `kos_lease.py:572` 在 `extend(blocking)` 之前已过滤掉 `exit_code == 0` 与 `proposed_version_non_authoritative`，所以 KOS3418 实际**不会**被 kos-sim 转发。登记表的说法偏宽，见 S7-Q-02。
- **V-REG-2：** 本 lane 用变异核验（§4.2）actions、exclusions 三列、dual-use、triggers（与 phase doc §6.3 的 12 项一致）、vocab 8 类、namespace / 合同标识分列都被测试双向锁定。

### 4.2 变异

- **环境：**
  - 副本放在 `/workspace/kos-ws-001-review/tmp-s7/`（overlay，`findmnt` 选项无 `noexec`）。
  - `TMPDIR=/dev/shm/kq-s7`（tmpfs）。
  - 所有 Python 带 `-B` 与 `PYTHONDONTWRITEBYTECODE=1`；日志首行打印版本与 `TMPDIR`。
  - 每个变异都从 `b0b560c` 的干净导出重新复制。替换要求恰好命中 1 处，否则记为 NOT_APPLIED。
- **未变异对照：** 3.12 / 3.10 / 3.13 先行，均 OK（15 个测试）。
- **执行方的 6 个（E1–E6）：** 本 lane 照描述重建并复现。3 个解释器上全部 killed，每个都失败在与变异直接相关的断言上，例如：
  - E3：`('lease_file_invalid', 1) != ('lease_file_invalid', 2)` 与计数 `{1: 60, 2: 29, 0: 3}`；
  - E6：`('lease_absent', 1) != ('lease_absent_x', 1)`。

  没有 import、权限或 noexec 类错误。执行方的 M7 未命中、已丢弃，有效变异 6 个，属实。
- **本 lane 加的 33 个（登记表 22 个，`kos_workspace.py` 11 个）：** 杀死 29 个，3 个解释器结果相同。
  - 杀死的包括：token 互换、重复行、码行移到 block 之外、KOS3527 退出码改为 2、`UNVERIFIABLE_EXIT0_EXCEPTIONS` 加入 KOS3418、在追加区之后静默改写 `CODES` / `TOKEN_TO_CODE`（模拟 S3-Q-05 改写，K3、K8）、`TOKEN_TO_CODE` 加别名、action / trigger / ledger kind / lease mode / event 的增删、dual-use 扩大、namespace 混入 `kos.release-evidence`、计数句与转发说明篡改。
  - **存活 4 个：**
    - R15（只去掉 KOS3527 行开头的“**死表项**”）：等价，同一行后文仍有“登记为死表项”；把全部“死表项”去掉的 R15b 被杀死。
    - R20（退出码写成 `02`）：`int()` 宽容，语义等价，记为格式宽容。
    - R18（“步骤”列 S6 改为 S5）、R19（“合同”列 L-02 改为 L-01）：有意义，两列没有任何断言，见 S7-Q-03。
  - 除去等价的 2 个，本 lane 有效杀死率为 29/31。
- **新 S7 代码：** S7 没有新增工具代码，只有 `tests/test_kos_contract_registry.py`（256 行，已全文审读）。

### 4.3 FIX1-Q-01 优先存活的复跑（`b0b560c`，3.12.14，对照 258 个 `test_kos_*` 测试 OK）

| 变异（按 FIX-1 报告描述重建） | 结果 | 说明 |
|---|---|---|
| QL14r：`kos_lease.py:561` 后去掉 `return None`（记录加载出错仍继续） | 存活 | 与 FIX-1 一致；按 [F1D] G-3 carried 到 FIX-2，S7 无权改测试 |
| QL15r：`kos_lease.py:574` 忽略 `blocking` | 存活 | 同上 |
| QB4cr：`kos_cleanup.py:885` 只看 `worktree list` 前 3 行 | 存活 | 同上 |
| QH6r：`kos_cleanup.py:851` 改为前缀匹配 | 存活 | 同上 |

其余 16 个存活所在的代码与测试相对 `6878b9a` 逐字节相同（§5），状态必然不变，没有逐个复跑。

## §5 范围

- `git diff 6878b9a b0b560c` 共 14 个文件，2066 行增、14 行删：
  - **S7 文件列：** `ops/workspace-resources.md`、`ops/planning-lifecycle.md`、`ops/contract-registry.md`、`tests/test_kos_contract_registry.py` 为新增；`tests/fixtures/kos_workspace_vrows.json` 只加 `"S7": ["V-REG-1", "V-REG-2"]`，S6 行仅因 JSON 语法加了逗号。
  - **W / SUPP-1 记录：**
    - Assignment：Current Status、History、台账（RES-17 的 `pr_ref` 与写回、RES-18）、Stage dependencies；
    - E1 AUTH 标 `consumed` 并追加消费说明：[F1D] §4 第 3 项允许；
    - evidence、review-index、disposition 只追加（删除 0 行，旧内容是新内容的前缀）；
    - 2 份 FIX-1 报告与 2 份 human-seen 文件为新增。
  - **范围外的文件：无。**
- **FIX-1 文件**（`kos_cleanup.py`、`kos_lease.py`、`kos_ledger_check.py` 及其测试与 fixture、`test_kos_plan_check.py`、allowlist）相对 `6878b9a` 零 diff。整个 `scripts/`（含 `kos_workspace.py`：未改，比只追加更严）、`schemas/`、`core/`、`templates/`、`.github/`、`docs/design/`、`BOOTSTRAP.md`、`README.md`、`CHANGELOG.md`、`VERSION`、`tests/run.sh`、`tests/test_h01_validation.sh` 也都零 diff。
- **`docs/project-adaptation.md`：零 diff**，未动用 D-7，符合 [R1528] (d)。
- **`tests.yml`：** 未改。CI 日志显示 `actions/checkout@3d3c42e5…` 与 `actions/setup-python@5fda3b95…`，仍按 SHA 固定。
- 1528 裁定没有扩大文件范围，只影响登记表与合同中几处文字。

## §6 记录

- **RES-17：**
  - activity `45323110312`：`branch_deletion`，2026-10-03 14:59:59 +08:00，before `9f9f56e405875c7bb40729739594257fd4903796`。
  - `res17/do.sh` 用的是 `git push origin --delete refs/heads/kos-workspace-001/r2-fix-1-e1-batch`，无 force、无 REST；`delete.out` 为 `- [deleted]`。
  - 删除前做了 P5 `ls-remote` 核对，各谓词也已检查。
  - 现在 branches GET 返回 404。
  - **先后顺序：**
    - S7 第一个推送提交 `8f76e9b` 于 14:57:26 推送，CI 14:57:50–14:58:49 全绿（run 37104755013；3.10 / 3.12 / GitGuardian 均 success）；
    - Human 14:43 确认 [F1D]，open 为 0；
    - 删除在 14:59:59，晚于上面两者。
  - **`pr_ref`：**
    - `8f76e9b` 中已补为 {26, `9f9f56e…`, `6878b9a…`, `#M-S1..S9`}（`6878b9a` 时 head / merge 为 null）。
    - 来源是 `get/pulls-26.json`（14:50:53）、`get/activity.json`（14:50:54，含 45315309959 与 45317361227）、`get/branch-res17.txt`（14:50:54）与 `get/commit-6878b9a.json`，均早于该提交（14:57:19），不是循环来源。
  - **写回：** `6b07b34`（15:01:25）写回 `released` / `receipt`，随 `b0b560c` 在 15:53:13 进入 main，早于 T2 期限 2026-10-04 14:59:59。
- **T3 reconcile：**
  - 执行方于 15:20:44–15:20:55 跑过，RES-1..18。
  - 本 lane 在 16:04:46 +08:00 于本地 clone（临时 detach 到 `b0b560c`）复跑 `--reconcile --accept-proposed --records-root docs/assignments --git-dir . --discover-remote origin --discover-prefix kos-workspace-001/`：exit 0，18 行。
    - RES-1 live / present；RES-2..17 released / absent；RES-18 live / present；全部 `drift: none`。
  - `--consistency` exit 0（18 行）。
  - `--registration --default-branch origin/main --branch origin/kos-workspace-001/r2-s7-ops-registry` exit 1：`registered_in_first_commit: true`，first_commit `8f76e9b`，merge_base `6878b9a`；唯一阻止项是已知的 RES-2 `registration_rewritten`（`d68d1d6`）。
  - **新的 T3 期限：** S7 合并后为 2026-10-04 15:53:13 +08:00。
- **open 计数：**
  - 处置记录新内容以旧内容为前缀；§6 追加 12 新增 17 个 ID（R2F1-01..09、FIX1-Q-01..08），各出现一次，处置栏全部非空，且这些 ID 都没在旧文中出现过。
  - 199 + 17 = **216**，open 为 0。上轮本 lane 已核实 199。
- **AUTH 与状态：**
  - `AUTH-KOS-WORKSPACE-001-R2-E1-FIX` 为 `status: consumed`、`consumption_state: consumed`，并追加了消费说明。
  - `current_phase`、Next handoff 与 Stage dependencies 的 R2 行已同步为“FIX-1 已合并（PR #26，`6878b9a`）；S7 进行中”。合并后需由 S8 再同步，见 S7-Q-06。
- **FIX-1 checks 补记：** Assignment History 中记有 run 37095599691（3.10 111124757664、3.12 111124757858）、GitGuardian 111124756645、run 37098098301（111132050411 / 111132050343）、GitGuardian 111132056999、push run 37098162479（111132231015 / 111132231146）。GET 原文在 `s7-work/get/`。

## §7 环境、落库与禁令

- **环境清单：** `env/envcheck-1.log` 窗口为 12:57:19–15:21:33，root 与 box 用户分列，输出不截断，apt / dpkg mtime 单列；`newer-pyc.txt` 为空。
- **本 lane 自查安装（自 2026-10-03 12:55:49 起，16:08 +08:00）：**
  - `/var/log/apt/history.log`、`term.log`、`dpkg.log` 的 mtime 都是 2026-10-01 17:58:16，之后没有变化。
  - `/usr/local`、`/opt`、`/usr/lib/python3*`、`/usr/bin`、`/usr/sbin`、`~/.local`、`~/.cache/pip`、`/var/lib/dpkg`、`/etc/apt` 下都没有新文件。
  - 没有新的 dist-info / egg-info / pyvenv.cfg。
  - pip `--user`：3.10、3.12 为空；3.13 只有 `mss`、`websockets`（10/02 起即存在）。
  - root 新写入只有 `/tmp/sand-*.log` 与 `/tmp/exec-daemon.log`（平台）；box 用户的新写入除平台与浏览器文件外只有 `/tmp/chrome:2.log`。
  - **未发现任何安装。**
- **逐字节落库：**
  - Quality FIX-1 报告：`b0b560c` 中为 `4371f05f…b61c`，37525 B，与 box 原件相同。
  - Architecture FIX-1 报告：只核 hash，`83753cf5c86d678ccd5e0f8170d6dbd813be1a16604e47bcbe6754f82807dde6`，37257 B，与 box 原件及 [F1D] 所列相同。
  - [F1D] 与 [R1528] 落库件的 sha256 分别等于上文完整 hash。
- **S7 ops 合同的已知限制表**（`ops/workspace-resources.md` 第七节 L284–314）：
  - 已列：overlay 误报（S6-Q-04，L299）、FIX1-Q-04（L300）、R2S5-02 剩余部分 / R2F1-01（L294）、R2S5-04（L295）、R2S5-09 残余窗口（L297）、lease 威胁模型（R2S6-04 / S6-Q-06，L304）。
  - 也列了 [F1D] §4 第 7 项的其余各项：R2F1-02 三种绕过与 `GIT_*`、R2F1-05、R2F1-06、FIX1-Q-07、R2S6-01 Profile 部分、`--consistency` 早期行、R2S5-06 / 08、R2S6-03 / 05、`op` 绑定。
  - 每项都写了承接方与前置条件。偏差见 S7-Q-01，`op` 行承接方写的是“R5”，见 S7-Q-06。
- **禁令：** 执行方证据中，`kos_cleanup` / `kos_lease` 只出现在单元测试里，没有对真实路径的 `--apply`，也没有真实 lease 或 adapter 调用；`~/.kos` 不存在。History 与合同第七节都重申两项禁令持续有效。

## §8 CI（时间均为 +08:00）

| 提交 | run（pull_request / push） | 3.10 | 3.12 | GitGuardian | 完成 |
|---|---|---|---|---|---|
| `8f76e9b` | 37104755013 | 111150988071 ✓ | 111150988198 ✓ | 111150985082 ✓ | 14:58:49 |
| `6b07b34` | 37104967844 | 111151570330 ✓ | 111151570190 ✓ | 111151584287 ✓ | 15:02:31 |
| `4cac176` | 37106290838 | 111155361790 ✓ | 111155361872 ✓ | 111155370960 ✓ | 15:26:10 |
| `7e48532`（最终 head） | 37107771524 | 111159563220 ✓ | 111159563387 ✓ | 111159557795 ✓ | 15:52:46，早于合并 15:53:13 |
| `b0b560c`（main push） | 37107838578 | 111159744008 ✓ | 111159744093 ✓ | — | 15:54:47 |

最终 head 与 main push 的 job 日志都是 “Ran 292 tests … OK”，Python 3.10.21 / 3.12.14，含 V-REG-1 用例。

## §9 先前条件的状态

FIX-1 报告 §9 共 13 项。请求方说 1–11，这里全部列出。

| # | 条件 | 适用 | 状态 |
|---|---|---|---|
| 1 | S7 合并前 FIX-1 findings 处置完毕，open 为 0 | 是 | 满足（14:43 确认；216 个 ID 中 open 为 0） |
| 2 | 补记 FIX-1 checks，保存 GET 原文 | 是 | 满足 |
| 3 | E1 AUTH consumed；状态同步；FIX1-Q-06 更正 | 是 | 满足 |
| 4 | RES-17 `pr_ref` 非循环补记；T1 删除；before 核对；24h 写回 | 是 | 满足 |
| 5 | T3 期限 2026-10-04 12:55:49（F-6 08:55:49） | 是 | 满足（15:20 reconcile，15:53 合并） |
| 6 | ops 合同写入已知限制与 carried 项 | 是 | 满足（措辞偏差见 S7-Q-01） |
| 7 | 范围、FIX-1 零 diff、冻结路径、`tests.yml` | 是 | 满足 |
| 8 | V-REG 双向（原 C-9） | 是 | 满足（KOS3418 说明偏宽，见 S7-Q-02） |
| 9 | 环境清单不截断等（原 C-10 + FIX1-Q-05） | 是 | 基本满足（窗口只到 15:21:33，见 S7-Q-04；本 lane 补查到 16:08，无安装） |
| 10 | 变异：对照先行、非 noexec、断言相关 | 是 | 满足（执行方变异跑在 `4cac176` 版本的登记表上，见 S7-Q-04；本 lane 在 `b0b560c` 上复现） |
| 11 | `--registration --default-branch origin/main` | 是 | 满足（执行方 `history3.md` L23 显式传参；本 lane 复跑同样传参） |
| 12 | 禁令持续有效；解除 `--apply` 前先处置 FIX1-Q-01 清理相关存活 | 是 | 禁令满足；合同未把后半句写成明确前置条件，见 S7-Q-01 |
| 13 | 两份 FIX-1 报告逐字节落库，索引与处置只追加 | 是 | 满足 |

**未披露的偏差：** 没有发现。

执行方已在 History L2119–2120 披露四点：AUTH 消费修改不在 allowlist 路径内（R2S5-08 已知）、`project-adaptation.md` 未改、vrows 显示 1 行“删除”、FIX-1 merge 输出当时未保存。另外，[R1528] 写 RES-17 删除于“14:59:58”（命令开始时刻），activity 记为 14:59:59。写回用的是平台时刻 14:59:59，不算偏差。

## §10 新 findings

### S7-Q-01（Low）FIX1-Q-01 在合同中的前置条件被弱化为 “G-3”，优先项描述不准

- **位置：** `ops/workspace-resources.md:306`（基线 `b0b560c`）。
- **事实：**
  - [F1D] §3 表与处置记录 §6 追加 12 把 FIX1-Q-01 的落点写为“G-3：FIX-2……；`--apply` 禁令解除前置条件（清理工具相关项）”。FIX-1 报告 §9 第 12 项也要求“考虑解除 `--apply` 禁令前，FIX1-Q-01 中清理工具相关的存活变异须先处置”。
  - 但合同表“前置条件”列只写了“G-3”。按第七节表头，“G-3” 只表示 FIX-2 合并并经复核之前不得解除，不是明确的前置条件。
  - 承接说明写“优先 lease 回收、dry-run 计划与 task root 前缀匹配三处”，而 QL14 / QL15 实际是“记录加载出错或扩展有阻断诊断时仍继续计算 base 集合、adapter 已被调用”，不是 lease 回收（reclaim）。
  - 本 lane 复跑的四个优先变异全部存活（§4.3）。
- **影响：** 只要两项禁令有效就不可达。但如果日后只按合同判断禁令能否解除，FIX-2 可能只修了其他项，清理工具的 9 个存活变异就会被漏掉。
- **建议：** 按 D-13 (a) 处置（指向 L-01 合同）。S8 无权改 `ops/`，因此：
  - 在 S8 History 写明 FIX1-Q-01 的前置条件以 [F1D] 第 3 节表为准；
  - 在 FIX-2 的 Decision / AUTH 草案中，把“QB4c、QH6 等清理工具相关的 9 个存活变异已杀死”列为解除 `--apply` 禁令的明确条件，并顺带修正合同 L306 的措辞（需 FIX-2 范围包含 `ops/workspace-resources.md`，或由 Human 另定载体）。

### S7-Q-02（Info）登记表称 kos-sim 转发 KOS3418，代码实际已过滤

- **位置：** `ops/contract-registry.md:129`、`:170–171`；`tests/test_kos_contract_registry.py:138–139` 把这一说法锁进测试；代码在 `scripts/kos_lease.py:572`（基线 `b0b560c`）。
- **事实：** `interpret_extensions` 的诊断在 `extend(blocking)` 之前被 `exit_code != EXIT_PASS and token != "proposed_version_non_authoritative"` 过滤；`load_records_checked` 只发出 `record_unreadable`。所以 kos-sim 的输出里不会出现 KOS3418，实际转发的只有 4 个 token（KOS3419、3401、3402、3403）。
- **建议：** FIX-2 按“实际发出的 token 枚举”改写守卫时（R2F1-06），一并把登记表的说明更正为 4 个，并调整测试。现在只需记录。

### S7-Q-03（Info）登记表“合同”与“步骤”列没有断言

- **位置：** `tests/test_kos_contract_registry.py:25`、`:75`（`CODE_ROW` 只捕获前三列；基线 `b0b560c`）。
- **事实：** 变异 R18（S6 改为 S5）与 R19（L-02 改为 L-01）在 3 个解释器上都存活。R20（退出码写成 `02`）因 `int()` 宽容而存活。
- **建议：** 接受，或在 FIX-2 / 以后修改登记表时补两项断言：按码段前缀断言“合同”列（KOS32xx → L-02，KOS35xx → L-01 等），“步骤”列与各追加表来源一致；退出码列用 `[012]` 严格匹配。

### S7-Q-04（Info）执行方的变异与本地测试不是在最终 head 上跑的；环境窗口早于合并

- **位置：** `/workspace/kw001/s7-work/mutation.log`（约 15:19）、`tests-final-*.log` 第 2 行（`head 4cac176… dirty=5`）、`env/envcheck-1.log` 第 1 行（窗口截止 15:21:33）。基线 `7e48532` / `b0b560c`。
- **事实：**
  - `7e48532` 之后，`ops/contract-registry.md`（KOS3527 行备注）与 `ops/workspace-resources.md`（L197–198、313–314）又改过；变异副本的登记表 hash（`0760eda9…`）不等于最终版（`28bcd5af…`）。测试文件未变。
  - 本地测试在未提交的工作树上跑，`dirty=5`。
  - 环境清单在合并前 32 分钟截止。
  - 本 lane 已在 `b0b560c` 上复现 6/6 与 292 OK，并补查安装到 16:08。**结论不受影响。**
- **建议：** 流程上，被测文件在测试或变异之后有改动的，要在最终 head 上重跑，或在披露中写明没有重跑；日志写明 head 与 `dirty=0`；环境清单窗口覆盖到 merge 时刻。

### S7-Q-05（Info）RES-18 的 `created_at` 在 PR 内更正，`--registration` 又一次看不到

- **位置：** `docs/assignments/KOS-WORKSPACE-001.md:394` 起的 RES-18 行（基线 `b0b560c`）。
- **事实：** `8f76e9b` 登记为 2026-10-03 14:49:50，`executor_clock`；`6b07b34` 更正为 14:57:26，`platform_event`（与 activity 45322993634 一致），并写入 `pr_ref.number` 27。方向正确，符合 G-5 的“一次更正”，History L2058 已披露。本 lane 跑 `--registration` 只报出 RES-2，复现了 FIX1-Q-07 / G-5 的已知限制。
- **建议：** 按 D-13 (a) 记为已知限制再现（台账工具）。S8 删除 RES-18 时在写回中注明 T0 更正；工具侧仍由 FIX-2 承接。S8 分支（RES-19）建议在第一个推送提交前先取平台的 `branch_creation` 时刻，避免再次更正。

### S7-Q-06（Info）合并后的状态文本与 `op` 行承接方

- **位置：** `docs/assignments/KOS-WORKSPACE-001.md:10`、`:462`、`:664`（“S7 进行中”）；RES-18 行的 `pr_ref.head_sha` / `merge_commit` 为 null；`ops/workspace-resources.md:305`（`op` 绑定行承接方为 “R5”）。基线 `b0b560c`。
- **事实：** 前三处在合并后已过时，属于预期中由下一个记录 PR 同步的状态。[F1D] §4 第 7 项要求每个已知限制的承接方写为 “FIX-2 或已知限制”，`op` 行写的是 “R5（正式 binding kind）”。语义清楚（R5 阶段），但不在两类之内。
- **建议：**
  - S8 PR 只追加更正：状态同步为“S7 已合并（PR #27，`b0b560c`）；S8 进行中”；RES-18 补齐 `pr_ref` 后再按 T1 删除。
  - `op` 行在 FIX-2 或下次修改合同时改为“已知限制（承接：R5）”，或由 Human 确认 “R5” 作为第三类承接方。

## §11 S8 的条件

S8 按 phase doc §3.2：模板，加上 `tests/test_portable_ops_contracts.py`（只追加断言）、`tests/test_kos_templates_scratch.py`、`tests/test_kos_vrow_coverage.py`（全量相等断言）、vrows fixture；V-X-4、V-TPL-1、V-COV-1（全量）；RES-18 由 S8 删除并写回。

1. **处置：** S8 合并前，S7 两条 lane 的 finding（本报告 S7-Q-01..06 与 Architecture 的对应项）按 M-03 处置完毕，216 + N 个 ID 中 open 为 0。S7-Q-01、S7-Q-05 建议按 D-13 (a) 处理：处置前 R2 AUTH 对下一次 merge 为 `UNKNOWN`。
2. **RES-18：**
   - S8 第一个提交中从非循环来源补齐 `pr_ref` {27, `7e48532adc3de61fc748aa1f1ddffa7399c7be32`, `b0b560c8d313fc0be087e64bd5428a75617c7e8f`, `PD-KOS-WORKSPACE-001-PHASE-R2#M-S1..S9`}。来源为 pulls/27、activity 45322993634（creation）与 45325650638（push `4cac176 → 7e48532`）、branches GET，GET 时间须早于该提交。
   - S8 第一个推送提交全绿且 open 为 0 之后，按 T1 用 `git push origin --delete refs/heads/kos-workspace-001/r2-s7-ops-registry` 删除，不带 force；核对 activity `before` = `7e48532…`；24 小时内写回。
3. **T3：** S7 合并后的期限是 **2026-10-04 15:53:13 +08:00**，覆盖 RES-1..18 与新行（S8 分支）。可能赶不上时，按 F-6 至迟在 **2026-10-04 11:53:13 +08:00** 开 record-only PR。
4. **补记 S7 checks，保存 GET 原文：** §8 表中 5 个提交的 run、job 与 GitGuardian id；squash `b0b560c`（15:53:13，单 parent `6878b9a`，`--match-head-commit 7e48532…`，不带 `--delete-branch`）。
5. **状态同步（只追加更正）：** `current_phase`、Next handoff、Stage dependencies 改为“S7 已合并（PR #27，`b0b560c`）；S8 进行中”。
6. **范围：**
   - S8 PR 只限 S8 文件列 + W + SUPP-1；`test_portable_ops_contracts.py` 只追加；`test_kos_vrow_coverage.py` 只加全量相等断言。
   - S7 文件（`ops/*.md` 三份、`tests/test_kos_contract_registry.py`）以 `b0b560c` 为基准零 diff；FIX-1 文件以 `6878b9a` 为基准零 diff。
   - `scripts/`、`schemas/`、`core/`、`.github/`、`docs/design/` 与冻结路径零 diff；`tests.yml` 仍 SHA 固定。
   - S7-Q-01 / 02 / 06 中对 `ops/` 的修正**不得**在 S8 内做，须由 FIX-2 或 Human 另定载体。
7. **FIX-2：** 按 [F1D] G-3，S7 登记表已完成，FIX-2 草案现在可以起草（S10 之前）。建议并入：[R1528] (a)(b)、S7-Q-01 的明确条件、S7-Q-02 的说明更正、S7-Q-03 的断言（可选），以及 FIX1-Q-01 全部 20 个存活变异的补测试。
8. **环境清单：** 从 15:21:33（执行方上次截止）起算，到 merge 时刻为止；root 与 box 用户分列，不截断，apt / dpkg mtime 单列；日志首行打印 Python 版本与 `TMPDIR`；测试代码树放在可执行目录，`TMPDIR` 指向 tmpfs。
9. **测试与变异：** 在最终 head 上跑（或者披露没有重跑的原因），日志写明 head 与 `dirty=0`。如有变异，对照先行，副本不放在 `noexec` 挂载上，killed 须核对为与变异相关的断言。V-COV-1 全量相等断言须用变异（删除一个 V-ID 或多出一个 V-ID）证明能拦住。
10. **`--registration`：** 继续显式传 `--default-branch origin/main`。分支内的 T0 更正按 G-5 人工报告。
11. **禁令持续有效：** 不对任何真实路径（含 RES-1）运行 `kos_cleanup --apply`；不做任何真实 lease 或 adapter 操作。
12. **D-7：** `docs/project-adaptation.md` 的待处理项继续跟踪。S9 的 README 一行索引同样需要 D-7。
13. **落库：** 本报告与 Architecture 的 S7 报告按原字节落库，review 索引与处置记录只追加。

## §12 是否阻断

- **S8 开始：不阻断。**
- **S8 合并：** 以 §11 第 1 项（S7 findings 处置，open 为 0）为前提。
- **本报告无 Blocker。**

## §13 边界声明与副作用

- **只读：**
  - GitHub 只用 GET（`gh api`）和 `git fetch`。没有 commit、push、PR、merge、评论或删分支。
  - 没有接受 Decision，没有消费 AUTH，没有安装任何东西。
  - Python 一律带 `-B` 与 `PYTHONDONTWRITEBYTECODE=1`。
  - 没有在 shell 中全局设置 `GIT_DIR`，只用 `git -C <本 lane clone>` 或 `--git-dir` 参数。
- **其他会话与执行方文件：**
  - Architecture 报告只核 hash，没有读正文。
  - 执行方 clone 与 `/workspace/kw001/*` 只读。
  - 没有读写 `/workspace/kos-ws-001-review/r2fix1/`、`r2s7/`（15:56 出现，属于另一会话）或其他会话的文件。
- **无法避免的副作用：**
  1. **本地 clone `/workspace/kos-ws-001-review/repo`：**
     - `git fetch origin` 更新了 `origin/main`（`6878b9a → b0b560c`），并新建 remote-tracking ref `origin/kos-workspace-001/r2-s7-ops-registry`；
     - 为了运行 reconcile / registration，HEAD 临时 detach 到 `b0b560c`，结束时恢复为原来的 `d68d1d6`；工作区干净，没有 `__pycache__`，没有自建 ref。
  2. **临时目录（结束时删除）：**
     - `/workspace/kos-ws-001-review/tmp-s7/`：导出树、变异副本与日志；
     - `/dev/shm/kq-s7/`：`TMPDIR` 与 GET 缓存；
     - `/tmp/kq-s7-ovl/`：overlay 对照用 `TMPDIR`。
  3. 测试与变异在 `TMPDIR` 下创建并删除临时文件；klc reconcile 对 `origin` 做了 `git ls-remote`，对 RES-1 做了 `os.lstat`，均为只读。
  4. gh CLI 可能写入自己的缓存。
