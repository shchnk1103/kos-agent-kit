# KOS-WORKSPACE-001 R2 FIX-1（E-1 合并修复批）合并后核验：Quality

| 项 | 值 |
|---|---|
| reviewer_ref | Quality Reviewer（独立、只读；Grok Bot agent `a5c8e452-45a6-436f-bd24-be2a3668c72d`，为 DoubleShy0N 工作） |
| 性质 | 合并后独立核验（post-merge verification），不是批准，不接受 Decision，不消费 AUTH |
| 被审对象 | PR #26，最终 head `9f9f56e405875c7bb40729739594257fd4903796`；squash `6878b9a13c1f84e9904044d059cd9473878ae7ef`（main，单 parent `c2280de3ba399865e09aacfef35717f8d099ec26`） |
| 基线 | `c2280de3ba399865e09aacfef35717f8d099ec26`（S6 合并点）；变异复现分别在 `c2280de`、`b31faec4…`（PR 内第 7 个提交）与 `6878b9a` 的 `git archive` 副本上进行 |
| 依据 | [S6D] `2026-10-02-2348-S6-findings-disposition.md`（sha256 `1345291cdbe97005f55dd358295aee0c5edb193cb64a44a423c3a90a6a5d13c5`）；[E1] `2026-10-02-2348-E1-fix-Decision-AUTH.md`（sha256 `71c9f486341d481666af677d40ce630c5303033fe08e3d0e3792724bf560b82c`）；两份均在 box `/workspace/kw001/human-seen/` 找到，完整 sha256 复算一致，已全文通读；本 lane 的 S6 报告（sha256 `1a9f8c6e…6d934e`）的 S7 条件 C-1..C-11 |
| 日期 | 2026-10-03 12:59–13:25 +08:00（取数 12:59 起） |
| 取数方式 | `gh api` 只读 GET（pulls/26、commits、files、issue timeline、check-runs、actions runs / jobs 日志、repo activity、branches）；`git fetch origin --prune`；`git archive` 副本；本机 `tests/run.sh` 与变异运行 |
| `.pyc` 规则 | 所有 Python 均带 `-B`，`PYTHONDONTWRITEBYTECODE=1`；`TMPDIR=/dev/shm/kq-fix1`（tmpfs）；变异与测试代码放在可执行目录 `/workspace/kos-ws-001-review/tmp-f1/`（`findmnt`：`/` overlay `rw,relatime`，无 `noexec`；`/dev/shm` 为 `noexec`，只作 `TMPDIR`） |
| 证据等级 | 平台 GET 原文与本机复现为一手证据；Executor 的 box 日志（`/workspace/kw001/fix1-work/`）只读引用，未修改；Architecture 报告只核 hash |
| 没能核验 | Human 11:53 的聊天原话（只能读 History 中的转录）；Executor 所用的 `gh pr merge` 命令行（只能核平台结果：squash、单 parent、分支保留）；`git push --delete` 是否带 force 只能由 `do.sh` / `do.log` 与平台 `branch_deletion` 事件间接佐证（删除操作本身没有 force 语义） |
| 独立性 | 未参与 FIX-1 的起草、实现与合并；本报告的变异全部由本 lane 在自己的 scratch 中重新运行；另写 69 个独立变异 |

## §1 结论

**Bounded Pass with conditions。不阻断 S7 开始；S7 合并前须先按 M-03 处置本报告的 FIX1-Q-01..08。**

- 执行方的数字全部复现：
  - S6 的 38 个变异在 `c2280de` 上为 36/38（3.12.14、3.13.5 各一次，未变异对照先行并通过）；
  - M26 在 `6878b9a` 上被新测试杀死（4 个 AssertionError）；M27 确属等价；
  - `b31faec` 上的 74 个变异在两个版本上都是 72/74，H4、Q4 等价理由成立。
- B9 的 fail-closed 修复有效，回退（还原旧行）与放宽（任意 `refs/tags/`）都被 `test_fix1_b9_only_archive_tags_count` 杀死。
- S6-Q-04 的处理方式是只封闭测试（注入 `st_dev`），工具判定不放宽：
  - overlay `/tmp` 与 tmpfs 下 3 个版本全套均为 277/OK；`c2280de` 在 overlay 下仍是 20 个失败，说明 overlay 场景确实被覆盖；
  - 跨设备、挂载点、fstype 的放宽变异被杀死，包括“只查目录”这种看起来像“修 overlay”的放宽。没有发现跨挂载 fail-open。
- 范围、冻结路径、`kos_workspace.py`（零 diff）、`tests.yml`（SHA 固定未变）、CI、RES-16 删除、T3、落库与处置计数均核对通过。
- 主要扣分点：
  - 本 lane 的 69 个独立变异只杀死 41 个，其中 20 个有意义的存活（FIX1-Q-01，Low）；
  - B9 代码修复对 AUTH scope 字符串的依赖需 Human 追认（FIX1-Q-02，Low）；
  - 另有 6 条 Info。

## §2 上轮（S6）条件 C-1..C-11 在 FIX-1 中的状态

| 条件 | 是否适用 FIX-1 | 状态 | 依据 |
|---|---|---|---|
| C-1 补记 S6 的 check | 是 | **满足** | History 2026-10-02 23:06:43 补记条目含 run `37023161856`（`110891063359` / `110891063821`、GG `110891055174`）、`37024500057`（`110895562378` / `110895561982`、GG `110895556259`）、squash `c2280de`（单 parent `a2b5a18`）、push run `37024650731`（`110896070413` / `110896070554`），逐一 grep 命中 |
| C-2 RES-16 `pr_ref` 补齐，来源非循环 | 是 | **满足** | `9050a99` 中 RES-16 `pr_ref` = {25, `bc4481d…`, `c2280de…`, `#M-S1..S9`}；来源为 pulls/25、activity `45263106911` / `45264126580`、branches GET（`res16/do.log` P4a–P4c） |
| C-3 RES-16 删除 | 是 | **满足** | 第一个推送提交 `9050a99` 的 3 个 check 在 12:10:52 前全部 success；Human 11:53 确认 [S6D]（open 0）；12:12:05–12:12:06 `git push origin --delete refs/heads/kos-workspace-001/r2-s6-lease-helper`（`do.sh` / `do.log`，rc 0）；activity `45315443038` `branch_deletion`，`before` = `bc4481d4e892ac0e0aba55e3f2dcfd7d90c0415d`；本 lane 13:0x GET 仍为 404；`609164c` 写回 `released`（T2 期限 2026-10-04 12:12:06，已在合并中满足） |
| C-4 PR #25 的 T3 | 是 | **满足** | reconcile 12:51:53–12:52:04（`reconcile-fix1.json`），随 PR 于 12:55:49 合并进 main，早于 23:06:43；没有用到 F-6。本 lane 13:15 复跑 reconcile：RES-1..17 全部 `drift: none`，无未登记资源 |
| C-5 S6 findings 全部处置，open 0 | 是 | **满足** | 处置记录“§6 追加 11”：从“§6 追加 3”起重数，`c2280de` 有 180 个唯一 ID（183 行，重复 R2S3-05 / 06、S3-Q-02），`6878b9a` 有 199 个唯一 ID；S6 的 19 个 ID（R2S6-01..11、S6-Q-01..08）各出现一次；无 open 状态 |
| C-6 S6 变异证据只追加更正，对照先行 | 是 | **满足** | 证据 L968 原行未改（L960–975 与 `c2280de` 相同），FIX-1 节 L1055 起追加更正；对照 M0 `Ran 25 tests OK`；本 lane 复现 36/38（§4.1） |
| C-7 裁定 `kos_lease` 是否纳入 | 是 | **满足** | [E1] 选项 L 纳入，`kos_lease.py` / `test_kos_lease.py` / `kos_lease_cases.json` 列入 `artifact_bindings` 与 scope (5) |
| C-8 范围 | 是（FIX-1 按 [E1] scope，不按 S7 文件列） | **基本满足** | 见 §3；B9 代码修复依赖 [E1] §2.1 S5-Q-01 行，scope 字符串 (1) 未列（FIX1-Q-02） |
| C-9 V-REG 双向核对 | 否（只属 S7） | 不适用，carried 到 S7 | — |
| C-10 环境清单与日志首行 | 是 | **基本满足** | 窗口自 2026-10-02 22:28（`envcheck-start.txt`），root 与 box 用户分列，日志首行均为 `Python x.y.z TMPDIR=…`；但 box 用户清单只打印了 251 行中的 80 行（FIX1-Q-05） |
| C-11 `--default-branch origin/main` | 是 | **满足** | `registration-fix1.json` 显式传参；工具已改为缺省用 `origin/main`。本 lane 用落后的本地 `main`（`5dba7c3`）复核：不传参时用 `origin/main`；传 `main` 时 exit 64 `local main differs from origin/main` |

## §3 核对表

| # | 项 | 结果 |
|---|---|---|
| 1 | PR #26 元数据 | `merged: true`，创建 12:09:26，`merged_at` 2026-10-03T04:55:49Z = **12:55:49 +08:00**，`head.sha` `9f9f56e…`，`base.sha` `c2280de…`，`merge_commit_sha` `6878b9a…`，18 个文件，+2888 / −45 |
| 2 | squash | `6878b9a` 单 parent `c2280de`；树与 `9f9f56e` 相同（`git diff --quiet`） |
| 3 | 提交链（+08:00） | `9050a99` 12:09:02 → `c76b9af` 12:18:30 → `28af782` 12:22:36 → `98146ac` 12:31:40 → `fc218ef` 12:32:35 → `fdc6c2c` 12:37:59 → **`b31faec` 12:42:09** → `609164c` 12:52:37 → `9f9f56e` 12:53:21；`b31faec` 是 `9f9f56e` 的祖先（`merge-base --is-ancestor`）；`b31faec..9f9f56e` 只改 3 个 docs 文件，代码与测试和最终 head 相同 |
| 4 | 推送 | activity `45315309959` `branch_creation`（12:09:12，after `9050a99`）；`45315443038` `branch_deletion`（RES-16，12:12:06）；`45317361227` `push` `9050a99 → 9f9f56e`（12:54:36，一次推送 8 个提交）；`45317414843` `pr_merge`（12:55:49） |
| 5 | 远端分支 | 只剩 `main` 与 `kos-workspace-001/r2-fix-1-e1-batch`（= `9f9f56e`，`protected: false`，即 RES-17，合并时保留）；RES-16 branches GET 为 404 |
| 6 | 冻结路径 | 对 `d68d1d6`：`core/`、两份冻结 schema、`kos_validate.py`、`validate-kos.sh`、`validate_release_evidence.py`、`VERSION` 零 diff |
| 7 | 不得改动的文件 | `c2280de..6878b9a`：`scripts/kos_workspace.py`、`scripts/kos_plan_check.py`、`scripts/kos_validate.py`、`schemas/`、`.github/`（含 `tests.yml`）、`core/`、`ops/`、`templates/`、`docs/design/`、`tests/run.sh`、`kos_lease_cases.json`、`kos_cleanup_world.json`、vrows 等全部零 diff；`kos_workspace.py` 零 diff（比只追加更严） |
| 8 | 改动文件 | 代码 3 个（`kos_cleanup.py` +184/−9，mode 100644→100755；`kos_lease.py` +110/−8；`kos_ledger_check.py` +122/−15）；测试 4 个（只追加，`test_kos_ledger_check.py` 删除的只是原 main guard 两行）；fixture 1 个（allowlist 只加 FIX-1 行）；记录 10 个（4 份原字节落库、新 Decision 与 AUTH、Assignment、R2 证据、review 索引、处置记录） |
| 9 | 原字节落库 | [S6D] `1345291c…`、[E1] `71c9f486…`、Quality S6 `1a9f8c6e9411fbbb32110006c4242992db04f0e06fd59a6fbd5ad6392b6d934e`（与本 lane box 原件 sha 相同）、Architecture S6 `663c26df82eb20c2d88f66a56faa67aca7a958fda0c91e6148d2df408b4956c6`（与 box 文件 hash 相同，只核 hash） |
| 10 | AUTH 记录 | `docs/authorizations/KOS-WORKSPACE-001-R2-E1-fix.md` 与 [E1] 第 5 节 JSON 相比，只有 `updated_at` / `issued_at` 两个占位符被填为 `2026-10-03T11:53:00+08:00`；14 个 `artifact_bindings` 在 `c2280de` 上逐一复算一致；Decision `PD-KOS-WORKSPACE-001-R2-E1-FIX` `accepted` |
| 11 | 只追加 | R2 证据、review 索引、处置记录均为 `c2280de` 版本的字节前缀扩展（`cmp`）；Assignment History 追加在原末条之后；其余改动限于 envelope `current_phase` / `updated_at`、台账行写回（RES-16、RES-17）、派生表与 Stage dependencies R2 行（W） |
| 12 | `git diff --check` | 干净 |
| 13 | `--assignment-diff --step FIX-1 --supplement SUPP-1`（`c2280de..9f9f56e`） | exit 0，只有 3 个 `proposed_version_non_authoritative`；人工核对结果与工具一致（第 8 行） |
| 14 | klc 复跑（`6878b9a`，本 lane 13:15） | `--reconcile` exit 0（RES-1、RES-17 present，其余 absent，全部 `drift: none`）；`--consistency` exit 0；`--registration --default-branch origin/main --branch origin/…fix-1… --branch-ref …`：`registered_in_first_commit: true`（`9050a99`），`rows_on_default` 17，exit 1 只因既有 RES-2 `registration_rewritten`（`d68d1d6`，已处置） |
| 15 | T3 | PR #25 的期限 23:06:43 已满足；FIX-1 合并后新的 T3 期限为 **2026-10-04 12:55:49 +08:00**（F-6 record-only 线为 08:55:49） |

## §4 测试与变异

### 4.1 S6-Q-01 重跑（`c2280de`，Executor 的 38 个变异表原样）
- 方法：用本 lane 的驱动在 `tmp-f1/`（可执行）中逐个复制树，解析失败块的异常类型与测试名，只认 `AssertionError` 或与变异直接相关的行为异常。
- 结果：
  - 对照 M0：3.12.14 下 `Ran 25 tests OK`，3.13.5 同样通过；
  - **36/38（两个版本一致）**，存活 M26、M27，与 Executor 日志逐项一致。
- 失败类型：
  - 27 个变异纯由 AssertionError 杀死；
  - 9 个混有 error：M1 / M2 为 kos_lease 自身抛出的 `RuntimeError`（ttl=59 / 3601 子测试），M35 为 `_reclaimed` 目录不存在的 `FileNotFoundError`（回收记录未写），其余为 TypeError、FileNotFoundError 加断言；
  - 都出在与变异对应的测试上，没有 PermissionError、ImportError 或可执行位类的环境失败。
- **M26**：在 `6878b9a` 上被 `test_symlinked_lease_file_is_refused`（`tests/test_kos_lease.py:985`）以 4 个 AssertionError 杀死。同一批 38 个在 `6878b9a` 上为 36/38 + 1 个不适用：M32 的锚点文本已改写；本 lane 改写后的 QM32 被杀死。
- **M27 等价成立（静态核对）**：
  - `kw.evaluate_lease_file`（`kos_workspace.py:937`）对每个叶子都做类型约束：`_text` 要求 `str`，`_int` 拒绝 float 与 bool，`_dt` 要求 `str`，`_enum` / `_kind` 是集合成员判断，version 必须等于 `"1.0"`；`_obj` 不允许多余键；
  - NaN / Infinity 解析为 float，在结构校验处同样得到 `lease_file_invalid`（exit 2），可观察行为只差消息文本。

### 4.2 Executor 的 FIX-1 变异（`b31faec`，74 个）
- 对照：四个模块均通过。cleanup 51、lease 42、ledger_check 41、plan_check 30，3.12.14 与 3.13.5 一致。
- 结果：**72/74（两个版本一致）**，存活 H4、Q4，与 `mut2-3.12.log` / `mut2-3.13.log` 一致。
- 失败类型：
  - 5 个混有 error：H5 RuntimeError、L4 KeyError、L5 OSError（内部错误外溢，正是被测行为）、K7 TypeError、K10 KeyError；
  - 都出在以对应修复命名的测试上，没有环境失败。
- **H4 等价成立**：绑定失败时所有 `would_release` 行先被降为 `skipped`（`kos_cleanup.py` `run()` 中 H5 那段，已被杀死）。`delete()` 只处理 `would_release` 行，在没有 pending 时除测试钩子外没有副作用。
- **Q4 等价成立（不可达）**：
  - `finish()` 中 receipt 为空，当且仅当 `default_commit`、`snapshot_digest`、`chain` 有一个为空；
  - 对应路径（fetch 失败 `record_unreadable`、找不到 Assignment、A-01 解析失败、`extension_schema_invalid`、`snapshot_digest_mismatch`）的 token 在码表中全是 `EXIT_UNKNOWN`；`resolve_authorization` 的全部 `fail(...)` token 也都是 exit 2（核对 `kos_workspace.py:60–85`、`:1350–1420`、`:2086`）；
  - `--apply` 又强制要求 `--auth` 与 `--snapshot-commit`。所以该分支只是防御代码。
- **以前存活的变异**：S5-Q-01 的 19 项（20 个）、S6-Q-02 的 13 个与 M26 现在**全部被杀死**；以 AssertionError 为主，均出在 `test_fix1_*` 或对应的 S6 测试上。

### 4.3 本 lane 的独立变异（`6878b9a`，69 个，3.12.14；四模块对照先行并通过）
- 目标：
  - S5-Q-01 各项的另一种写法（G3、G16、W3、W5、W6、B3、B4、B6、B9、D1、D4、D13、D16、D19）；
  - 设备与挂载检查（防 fail-open）、R2S5-09 的 fd 遍历与删除前复核、R2S5-01 / 02、S5-Q-02 / 05；
  - lease 的 S6-Q-03 回拨、R2S6-01 base 集合与 S6-Q-02 的变体；
  - klc 与 kpc P4 / P5 的变体。
- 结果：**41/69 杀死**（附录 A）。被杀死的全部是与变异对应的测试中的 AssertionError（QL7、QL11 另有对应测试中的 KeyError）。
- 关键的杀死：
  - QB9r（B9 修复回退）、QB9c（任意 `refs/tags/` 计入）：均被 `test_fix1_b9_only_archive_tags_count`（`tests/test_kos_cleanup.py:1170`）杀死。**B9 的测试能抓到回退。**
  - QMNT1（去掉 `st_dev` 比较）、**QMNT3（只对目录比较 `st_dev`，即最可能的“修 overlay”放宽）**、QMNT5（去掉挂载点检查）、QMNT6（忽略 fstype）：均被杀死。**S6-Q-04 的处理没有造成跨挂载 fail-open。**
  - QG3b、QG3c、QB6b、QB6c、QD16b、QD19b、QW5b、QW6b、QB3b：S5-Q-01 目标的另一种写法也被杀死。
  - QL7、QL9–QL13、QL16、QL18、QM32：回拨与 base 集合的主要路径被锁住。
- 存活 28 个：
  - **有意义 20 个**（FIX1-Q-01）：
    - cleanup：QG16b、QB4c、QD1b、QD16c、QMNT2、QDEL1（worktree 行）、QR8、QH6、QQ5；
    - lease：QL8、QL14、QL15、QL17、QP1b、QO5b；
    - klc：QK12、QK14、QK15、QK19；
    - kpc：QP4c。
  - **等价或近似等价 8 个**：
    - QB4b：`worktree list` 只容忍 rc 1，而 git 失败为 128；
    - QB9d：`ls-remote` 容忍 rc 1，不带 `--exit-code` 时不会返回 1；
    - QD13b：空 mountinfo 时 `fstype()` 已返回 None；
    - QMNT4：目录跨设备时必然遇到挂载点，`ismount` 已兜住；
    - QMNT7：子目录设备在上一行已核对为相同；
    - QR7：打开后仍有身份比对；
    - QL19：record_id 唯一；
    - QL20：异常被兜底，仍为 exit 2。

### 4.4 全套测试与 cleanup 封闭性（`6878b9a`）

| 解释器 | tmpfs `TMPDIR` | overlay `TMPDIR`（`/tmp/kq-fix1-ovl`，`stat -f` = overlayfs，目录 `st_dev` 39 / 文件 40） |
|---|---|---|
| 3.10.21 | `Ran 277 tests` OK | `Ran 277 tests` OK |
| 3.12.14 | `Ran 277 tests` OK | `Ran 277 tests` OK |
| 3.13.5 | `Ran 277 tests` OK | `Ran 277 tests` OK |

- 对照：`c2280de` 的 `tests.test_kos_cleanup` 在同一 overlay 下仍是 `FAILED (failures=20)`，在 tmpfs 下 OK。说明 overlay 场景确实被触发，FIX-1 修好了测试的封闭性。
- 做法：
  - 追加区把 `FakeProbes.lstat` 包装为对未显式映射的路径注入固定 `st_dev`，并把 `FakeProbes.identity_dev` 设为同一值（`tests/test_kos_cleanup.py:805–823`）；
  - 工具的 `path_guards` 设备判定（`kos_cleanup.py:711–721`）未改，真实主机上 overlay 的误报仍会 fail-closed，这是已登记的已知限制（S7 ops 合同）；
  - 新加的生产侧钩子 `Probes.identity_dev` / `Probes.fstat`（`kos_cleanup.py:351`）在真实类中返回原值，`kc.Probes().remove_checked` 的真实测试（`tests/test_kos_cleanup.py:1014–1052`）覆盖了 inode 不符与跨设备两种情形。

## §5 偏差表

| # | 偏差 | 披露 | 影响 |
|---|---|---|---|
| D-1 | R2S5-02 只做了 `--host`、`--task-root` 绑定；`--trigger` / `--closeout` 与 receipt 记录 carried | 已披露（证据 FIX-1 §4、处置补注） | 按 [E1] §2.1 允许的“改记已知限制” |
| D-2 | R2S5-04 停止，carried（Profile schema 没有 fstype 字段） | 已披露 | 符合 [E1] 停止规则 |
| D-3 | R2S6-01 的 Profile 部分为已知限制；不带 `--assignment-id` 的非破坏性 `op` 不解析 base 集合 | 已披露 | 见 FIX1-Q-04 |
| D-4 | B9 代码修复（`kos_cleanup.py:899–900`） | 已披露为“S5-Q-01 测试揭示缺陷后的 fail-closed 修复” | scope 字符串的依据需追认（FIX1-Q-02） |
| D-5 | lease 新 token 经模块常量与 `kw.diag` 发出，以免触动既有 S6 tool guard | 已披露（证据 §8） | FIX1-Q-03 |
| D-6 | 12:44 Executor 会话被平台中断 | 已披露 | 本 lane 核对：执行方 clone 干净，单一 worktree，HEAD = `9f9f56e`，无半途操作痕迹 |
| D-7 | 中间 7 个代码提交没有单独跑 CI（12:54:36 一次推送） | 未作为偏差列出（事实已写在 History） | 规则只要求第一个推送提交全绿；最终 head 全绿（FIX1-Q-08） |
| D-8 | RES-17 的 `created_at` 在 PR 内被改写（11:56:38 `executor_clock` → 12:09:12 `platform_event`） | 已披露 | squash 后 `--registration` 看不到；FIX1-Q-07 |
| D-9 | 环境清单 box 用户部分只打印前 80 行 | 未披露 | FIX1-Q-05 |
| 安装 | 自 2026-10-02 22:28 起，本 lane 核对没有发现任何安装：<br>• 无新 `dist-info`、无 `node_modules`，`~/.local`、`/usr/lib/python3*`、`/usr/local/lib` 下无新 `.pyc`；<br>• `/var/log/apt/history.log` 与 `dpkg.log` 的 mtime 仍为 2026-10-01 17:58:16；<br>• `~/.cache/pip`、`/tmp/cdpvenv` 无变化。<br>root 写入只有平台：12:34:27–12:34:41 重装 `cursor-agent-store-fuse`、`fusermount3`、`libfuse3.so.3`、`/etc/fuse.conf`（覆盖了 10/02 22:34:16 的同名文件），以及 `/tmp/sand-*`、`exec-daemon` 日志。<br>box 用户写入均为平台：`/usr/local/bin/box-chrome` 10/02 23:09:48 端口表重写、桌面锁文件、`~/.cursor/skills-cursor`、`/var/lib/sand/telemetry`、`/tmp/gh-cli-cache` 的 run-log zip | Executor 已披露 root 部分 | 无未披露的安装 |

## §6 CI

| 提交 | 角色 | GitGuardian | workflow `tests` run | tests (3.10) | tests (3.12) | `Ran` | checkout |
|---|---|---|---|---|---|---|---|
| `9050a99` | 第一个推送提交（只有记录） | `111124756645` 12:09:30–31 success | `37095599691` | `111124757664` 12:10:08–12:10:52，3.10.21 | `111124757858` 12:09:33–12:10:16，3.12.14 | 224 | `d7cb868`（Merge `9050a99` into `c2280de3`） |
| `9f9f56e` | 最终 head | `111132056999` 12:54:45–46 success | `37098098301` | `111132050411` 12:54:44–12:55:31，3.10.21 | `111132050343` 12:54:44–12:55:32，3.12.14 | 277 | `fc83f25`（Merge `9f9f56e` into `c2280de3`） |
| `6878b9a` | main push（合并后） | — | `37098162479` | `111132231015` 12:55:53–12:56:41 | `111132231146` 12:55:53–12:56:41 | 277 | main |

- 两个矩阵 job 均为 success；日志中 action pin 为 `actions/checkout@3d3c42e5…`、`actions/setup-python@5fda3b95…`，矩阵 `["3.10","3.12"]`，`tests.yml` 零 diff。
- 最终 head 的全部 check 于 12:55:32 完成，**早于合并 12:55:49**。
- 中间提交 `c76b9af`…`609164c` 的 check-runs 为 0（未单独推送）。

## §7 证据完整性
- Executor 证据目录 `/workspace/kw001/fix1-work/` 只读引用，未修改。
- 执行方的 scratch 已清理（`mut/`、`mut2/` 为空，`/tmp/kw-fix1-ovl` 不存在）。`/dev/shm/kw-fix1/` 剩下空的 `t3.13` 与 `tq/gh-cli-cache`，后者是 gh 缓存，证据未写明，影响很小。
- 证据中的数字（36/38、72/74、277、51 / 42 / 41 / 30、对照 Ran 25 / 51 / 42 / 41 / 30）与本 lane 复现一致。
- 悬空引用：Next handoff 写“见 History 2026-10-03 13:30 条目”，实际条目为 12:50（FIX1-Q-06）。
- 合并后的状态尚待下一个记录 PR 更新：
  - 记录中仍写“FIX-1 PR #26 待合并”、AUTH `active` / `unconsumed`、RES-17 `pr_ref.head_sha` / `merge_commit` 为 null；
  - FIX-1 自己最终 head 的 check 与合并事实尚未补记，S6 时也是这样处理的。
  - 这些列为下一步条件，不算缺陷。

## §8 新 findings

> D-13 (a)：指向 L-01 台账、清理工具或共享库的 finding，在 M-03 处置前使 R2 AUTH 对下一次 merge 为 UNKNOWN。下表“指向”列据此标注。

**FIX1-Q-01（Low）FIX-1 守卫的测试仍有 20 个有意义的存活变异**
- 基线：`6878b9a13c1f84e9904044d059cd9473878ae7ef`。
- 指向：清理工具、L-01 台账工具（klc）、kos-sim、kpc 测试。**适用 D-13 (a)。**
- 位置与含义：
  - `kos_cleanup.py:683`：QG16b，`max_bytes` 只测远超上限的情形。
  - `kos_cleanup.py:885`：QB4c，只查 `worktree list` 首行时，dry-run 计划把已在其他 worktree 检出的分支报为 `would_release`；`--apply` 时被 S5-Q-02 的删除前复核遮蔽。
  - `kos_cleanup.py:732`：QD1b，ctime 的未来时间不检查。
  - `kos_cleanup.py:390`：QD16c，只遍历到深度 3。
  - `kos_cleanup.py:711`：QMNT2，以目标而不是根作为设备基准，对目标本身是 bind 挂载文件的情形失效。
  - `kos_cleanup.py:961–966`：QDEL1，worktree 行在 `git worktree remove` 前唯一的身份复核没有测试；路径行有 `remove_checked` 兜底。
  - `kos_cleanup.py:365`：QR8，子目录打开后的身份比对。
  - `kos_cleanup.py:851`：QH6，`--task-root` 前缀匹配即可通过。
  - `kos_cleanup.py:1083`：QQ5，`receipt_status.missing` 内容。
  - `kos_lease.py:525`：QL8，只回拨到 `heartbeat_at` 之前（仍晚于 `acquired_at`）不被检测。
  - `kos_lease.py:560`、`:574`：QL14、QL15，记录加载出错或扩展有阻断诊断时仍继续算 base 集合，adapter 会被调用（输出 exit 2，但动作已执行）。
  - `kos_lease.py:777`：QL17，`erase_clone` / `delete_clone` 不触发 base 集合解析。
  - `kos_lease.py:79`：QP1b，`lease_id` 以 `-` 开头。
  - `kos_lease.py:704`：QO5b，移交时只核 lane、不核 task。
  - `kos_ledger_check.py:644`：QK12，`rows` 不是列表时当作无行。
  - `kos_ledger_check.py:482`：QK14，`pr_ref` 存在即可，不查 `number`。
  - `kos_ledger_check.py:732`：QK15，首提交 envelope 不可读时未单独测试，变异后崩溃为 exit 1。
  - `kos_ledger_check.py:842`：QK19，`protected` 为 None 的情形。
  - `kos_plan_check.py:499`：QP4c，supplement 项没有 `steps` 时变异后会对所有步骤生效；P4 测试未覆盖。
- 代码当前行为正确，这些都是测试没有锁住。
- 建议：
  - 按 M-03 处置，可选 tech_debt 或 carried 到 FIX-2 / 后续 AUTH，因为 S7 无权改这些测试；
  - 至少为 QL14、QL15（动作已执行）、QB4c（dry-run 计划失真）、QH6（绑定放宽）补测试；
  - 在 `--apply` 禁令的解除条件（[E1] §6 第 2 项）中，把“本 lane 独立变异的存活清单已处置”列为前提。

**FIX1-Q-02（Low）B9 的代码修复与 AUTH scope 字符串不完全对应**
- 位置：`scripts/kos_cleanup.py:899–900`。
- 基线：`6878b9a`。
- 指向：清理工具（**D-13 (a)**）。
- 依据对照：
  - [E1] §2.1 的 S5-Q-01 行允许“测试揭示缺陷时只做使其 fail-closed 的修复”；
  - 但 AUTH scope 的 (1) 在 `kos_cleanup.py` 下逐项列出的是 R2S5-01、02、04、09、S5-Q-02、05、06，没有 S5-Q-01 / B9；
  - allowlist 的 `path_notes`（`tests/fixtures/kos_plan_r2_allowlist.json` FIX-1 行）同样没有列。
- 修复方向保守（只收窄），测试锁住了回退。按 scope 开头“limited to the items of section 2 of the confirmed text”，可以解释为在范围内。
- 建议：FIX-1 findings 处置时由 Human 明确追认“B9 修复按 §2.1 S5-Q-01 行在 FIX-1 范围内”；今后的 AUTH 草案在 scope 字符串中显式写入这类“测试揭示缺陷时的 fail-closed 修复”。

**FIX1-Q-03（Info）lease 的 token 守卫被绕开，新守卫覆盖不全**
- 位置：`scripts/kos_lease.py:87`、`:561`、`:575`；`tests/test_kos_lease.py:754–758`、`:1049–1065`。
- 基线：`6878b9a`。
- 指向：kos-sim（R2 交付工具；不属于 L-01 清理或台账工具，D-13 (a) 不适用）。
- 现状：
  - 为了不改既有 S6 tool-guard 测试（它固定了 `Lease.add` 的字面量集合），`record_unreadable` 经常量 `BASE_SET_UNRESOLVED_TOKEN` 与 `kw.diag` 发出；
  - 旧守卫仍然通过，但它的断言已不代表工具实际发出的全部 token；
  - 新守卫 `ToolGuardFix1Tests` 只收 `.add` / `.diag` 的字面量与这一个常量；经 `self.diags.extend(found)` / `extend(blocking)` 从 `kos_workspace` 转发的 token 不在固定集合内。
- 建议：在 FIX-2 中把守卫改为按行为（或 AST 加转发来源）枚举实际可能发出的 token；S7 登记表注明 kos-sim 会转发记录加载类 token。

**FIX1-Q-04（Info）R2S6-01 的残余：base 设备上的非破坏性非读操作**
- 位置：`scripts/kos_lease.py:776–787`。
- 基线：`6878b9a`。
- 指向：kos-sim。
- 现状：不传 `--base-env-id` 且不传 `--assignment-id` 时，`boot`、`shutdown`、`install`、`test` 不解析 base 集合；只要调用方持有该设备的 exclusive lease 就会被执行。
- S6 的语义是“base 设备拒绝一切非读操作”，前提是 base 集合已知。[E1] §2.3 只要求破坏性操作 fail-closed，所以这符合 AUTH，并已披露为残余。
- 建议：S7 的 ops 合同写明这一点；真实 adapter 禁令保持到它被修复，或者被 Decision 接受为已知限制。

**FIX1-Q-05（Info）环境清单被截断**
- 位置：`/workspace/kw001/fix1-work/envcheck.sh`（`head -60` / `head -80`）；`envcheck-start.txt` 的 box 用户部分共 251 行，只打印了 81 行。
- 基线：`6878b9a`（证据 FIX-1 §7）。
- 指向：流程（C-10）。
- 影响：
  - 未打印的行包括 `/usr/local/bin/box-chrome`（box 用户，10/02 23:09:48）与 23:09 的桌面锁文件等；
  - 证据 §7 写“列出的均为平台基础设施”，覆盖了没有展示的部分；
  - 另外脚本排除了 `/var/log`、`/var/lib/apt`。本 lane 核对 apt / dpkg 日志自 10/01 17:58:16 未变，结论不受影响。
- 建议：清单输出完整列表或按类别给出全部计数并附完整文件；apt / dpkg 日志的 mtime 单列。

**FIX1-Q-06（Info）记录中的悬空引用与合并后待更新的状态**
- 位置：`docs/assignments/KOS-WORKSPACE-001.md:439`（Next handoff）。
- 基线：`6878b9a`。
- 指向：L-01 台账的派生表文本（只是记录文本，不涉及工具；建议仍按 D-13 (a) 一并处置）。
- 现状：
  - Next handoff 写“逐项 done / carried 见 History 2026-10-03 13:30 条目”，实际条目为 12:50；
  - 合并后仍写“FIX-1 PR #26 待合并”，AUTH `active` / `unconsumed`。
- 建议：下一个记录 PR 只追加更正；补记 FIX-1 自身的 check 与合并；AUTH 标 `consumed`。

**FIX1-Q-07（Info）RES-17 的登记时刻在 PR 内被改写，`--registration` 看不到**
- 位置：`docs/assignments/KOS-WORKSPACE-001.md` RES-17 行（`9050a99`：`created_at` 2026-10-03T11:56:38+08:00 `executor_clock`，`pr_ref` null → `609164c`：12:09:12 `platform_event`，`pr_ref.number` 26）；`scripts/kos_ledger_check.py` `mode_registration` 的 `--branch` 部分。
- 基线：`6878b9a`。
- 指向：L-01 台账工具（**D-13 (a)**）。
- 现状：
  - 改写是正确方向（换成平台事件时刻），并已在 History 披露；
  - 但 squash 后默认分支只看到最终值；`--registration --branch` 只核“首提交已登记”，不报告分支内的 `created_at` / `created_at_source` 改写；
  - 首提交中 `pr_ref` 为 null，在 PR 内补上 `number` 符合“PR 内写入”。
- 建议：FIX-2 让 `--registration --branch` 同时报告分支内的改写（只报不拦，或按规则决定）；规则文本写明 T0 时允许的 `created_at` 更正方式。

**FIX1-Q-08（Info）只有记录的第一个推送提交就满足了 RES-16 删除的前提，代码提交没有单独 CI**
- 位置：activity `45315309959`（12:09:12）与 `45317361227`（12:54:36，`9050a99 → 9f9f56e`）。
- 基线：`6878b9a`。
- 指向：流程（RES-16 / T1）。
- 现状：
  - T1 要求“第一个推送提交全绿”，`9050a99` 只有记录，它的绿不包含任何代码；
  - 7 个代码提交在一次推送中进入，只有最终 head 有 CI（全绿）；
  - 符合字面规则，没有安全影响，因为删除的是已合并的 RES-16。
- 建议：处置时说明这是可接受的做法，或者规则改为“含代码的首个推送提交全绿”。

## §9 下一步（S7）条件
1. FIX-1 合并后两条 lane 的 finding（本报告 FIX1-Q-01..08 与 Architecture 的对应项）在 S7 合并前按 M-03 处置完毕，open 计数为 199 + N 中 0。FIX1-Q-01、02、06、07 受 D-13 (a) 约束：处置前 R2 AUTH 对下一次 merge 为 UNKNOWN。
2. 补记 FIX-1 的 check，保存 GET 原文：
   - `9050a99`：run `37095599691`（3.10 `111124757664`、3.12 `111124757858`），GG `111124756645`；
   - `9f9f56e`：run `37098098301`（3.10 `111132050411`、3.12 `111132050343`），GG `111132056999`（12:54:45–46）；
   - squash `6878b9a`（12:55:49，单 parent `c2280de`）；
   - push run `37098162479`（3.10 `111132231015`、3.12 `111132231146`）。
3. `AUTH-KOS-WORKSPACE-001-R2-E1-FIX` 在下一个记录 PR 中标 `consumed`；`current_phase`、Next handoff 与 Stage dependencies 同步为“FIX-1 已合并（PR #26，`6878b9a`）”，并只追加更正 FIX1-Q-06 的悬空引用。
4. RES-17：
   - S7 删除前，从非循环来源把 `pr_ref` 补成 {26, `9f9f56e405875c7bb40729739594257fd4903796`, `6878b9a13c1f84e9904044d059cd9473878ae7ef`, `#M-S1..S9`}；来源为 pulls/26、activity `45315309959`（creation，after `9050a99`）与 `45317361227`（push `9050a99 → 9f9f56e`）、branches GET；
   - 在 S7 第一个推送提交全绿且 open 为 0 之后，按 T1 用 `git push origin --delete refs/heads/kos-workspace-001/r2-fix-1-e1-batch` 删除，不带 force；核对 activity `before` = `9f9f56e405875c7bb40729739594257fd4903796`；24 小时内写回。
5. T3：FIX-1 合并后的期限为 **2026-10-04 12:55:49 +08:00**，覆盖 RES-1..17 与新行；可能赶不上时，按 F-6 至迟在 **2026-10-04 08:55:49 +08:00** 开 record-only PR。
6. S7 的 ops 合同（S7 文件列内）写入以下已知限制与 carried 项：
   - S6-Q-04 工具侧的 overlay / xino 误报（工具判定仍是“设备不一致即拒绝”）；
   - R2S5-02 的 trigger / closeout 绑定与 receipt；R2S5-04；
   - R2S6-01 的 Profile 部分与 FIX1-Q-04；R2S5-09 的残余窗口；
   - [S6D] G-6 的 lease 威胁模型、R2S6-03 / 05；
   - `op` 不检查 AUTH 的 `kos.environment-lease` 绑定。
7. 范围：S7 PR 只限 S7 文件列 + W + SUPP-1（`docs/project-adaptation.md` 需 D-7）。FIX-1 改过的文件（`kos_cleanup.py`、`kos_lease.py`、`kos_ledger_check.py` 及其测试与 fixture、`test_kos_plan_check.py`、allowlist）以 `6878b9a` 的字节为基准零 diff；冻结路径零 diff；`tests.yml` 仍 SHA 固定；`--assignment-diff --step S7 --supplement SUPP-1` 作辅助，人工核对两个盲点为准。
8. V-REG 双向核对（原 C-9，只属 S7）：登记表收录 KOS3204–3211、KOS3528–3532 与 FIX-1 用到的既有码（`record_unreadable` KOS3419 等），与 `CODES` / `TOKEN_TO_CODE` 双向一致；注明 kos-sim 的转发 token（FIX1-Q-03）。
9. 环境清单（原 C-10 加 FIX1-Q-05）：从上一次检查结束（2026-10-03 12:57:19）起算，root 与 box 用户分列，**输出不截断**，apt / dpkg 日志 mtime 单列；日志首行打印 Python 版本与 `TMPDIR`；本地测试代码树放在可执行目录，`TMPDIR` 指向 tmpfs。
10. 变异（若 S7 跑变异）：未变异对照先行，副本不放在 `noexec` 挂载上；失败须核对为与变异相关的断言。
11. `--registration`：继续显式传 `--default-branch origin/main`。工具现在缺省用 `origin/main`，本地落后时 exit 64，但显式传参仍是判读口径。
12. 禁令持续有效：不对任何真实路径（含 RES-1）运行 `kos_cleanup --apply`；不做任何真实 lease 或 adapter 操作。考虑解除 `--apply` 禁令前，FIX1-Q-01 中清理工具相关的存活变异须先处置。
13. 落库：本报告与 Architecture 的 FIX-1 报告按原字节落库，review 索引与处置记录只追加。

## §10 是否阻断
- **S7 开始：不阻断。**
- **S7 合并**：以 §9 第 1 项（FIX-1 findings 处置、open 0）为前提。
- **本报告没有 Blocker。**

## §11 边界声明
- 只读：GitHub 只用 GET 与 `git fetch`。没有 commit、push、PR、merge、评论、删分支；没有接受任何 Decision，没有消费 AUTH；没有安装任何东西。
- Architecture 报告只核 hash（box 原件与落库件均为 `663c26df…c6`），未读正文。
- 执行方的 clone 与证据目录（`/workspace/kw001/*`）只读。
- 无法避免的副作用：
  1. 本地 clone `/workspace/kos-ws-001-review/repo`：
     - `git fetch origin --prune` 更新了 remote-tracking refs，并删除了 3 个已不存在的远端跟踪 ref（`r2-s4-plan-check`、`r2-s5-cleanup`、`r2-s6-lease-helper`）；
     - 上轮自建的 `refs/review/pr26` 在结束时用 `git update-ref -d` 删除；
     - 我在 shell 中一度保留 `GIT_DIR` 指向本地 clone 时，执行了 `git -C /workspace/kw001/kos-agent-kit worktree list` 与 `status --porcelain`。实际作用对象是本 lane 的 clone，可能刷新了它的 index 统计信息，没有改动任何内容；执行方 clone 未受影响（之后核对：干净、单一 worktree、HEAD `9f9f56e`）。
  2. 临时目录：`/workspace/kos-ws-001-review/tmp-f1/`（scratch，结束时删除）、`/dev/shm/kq-fix1/`（`TMPDIR`，结束时删除）、`/tmp/kq-fix1-ovl/`（overlay 对照用，结束时删除）。
  3. 测试与变异在 `TMPDIR` 下创建并删除临时文件；`envelope_from_text` 等测试路径会写入 `TMPDIR` 下的临时文件。
  4. gh CLI 可能写入自己的缓存（`~/.cache/gh` 或 `/tmp/gh-cli-cache`）。
- 环境观察（不归责）：同一 box 上另一会话在 `/workspace/kos-ws-001-review/r2fix1/`（12:59–13:06 有写入）进行自己的核验，我没有读写这些文件。

## 附录 A：本 lane 独立变异（`6878b9a`，3.12.14）
- **杀死 41 个**：QG3b、QG3c、QW3b、QW5b、QW6b、QB3b、QB6b、QB6c、QB9r、QB9c、QD4b、QD16b、QD19b、QMNT1、QMNT3、QMNT5、QMNT6、QR9、QR10、QC9、QC10、QC11、QQ1b、QQ1c、QL7、QL9、QL10、QL11、QL12a、QL12b、QL13、QM32、QL16、QL18、QA10b、QP4b、QK11、QK16、QK17、QK20、QP5b。
- **存活 28 个**：
  - 有意义 20 个：QG16b、QB4c、QD1b、QD16c、QMNT2、QDEL1、QR8、QH6、QQ5、QL8、QL14、QL15、QL17、QP1b、QO5b、QK12、QK14、QK15、QK19、QP4c；
  - 等价或近似等价 8 个：QB4b、QB9d、QD13b、QMNT4、QMNT7、QR7、QL19、QL20。
- 判定口径：未变异对照四模块全部通过；killed 必须是与变异对应的测试失败，没有环境类失败。

---

**已授权：**
- 只读 GET、`git fetch`、本地 scratch 测试与变异；
- 写本报告；
- 清理本 lane 的 scratch 与自建 ref。

**待授权（由 Human / Orchestrator 决定，本 lane 不执行）：**
- 按 M-03 处置 FIX1-Q-01..08，包括 FIX1-Q-02 的 B9 范围追认；
- 下一个记录 PR 的补记与 AUTH `consumed`；
- RES-17 的 T1 删除；
- S7 开始与合并；
- `--apply` 禁令与真实 adapter 禁令的任何解除。

**Blocker：** 无。
