# KOS-WORKSPACE-001 R2 S8 合并后核验（Quality lane）

- 角色：独立、只读的 KOS Quality Reviewer（与 S7 相同；限制相同）
- 核验对象：PR #28 最终 head `a0a1b3c221dee5e2cd2ee79bbcdb0bc319a35ff3` → squash `e35d9fe371032006799a65fd8648a0bd3ffbf20f`（单 parent `b0b560c8d313fc0be087e64bd5428a75617c7e8f`），合并时刻 2026-10-03 23:10:08 +08:00，merged_by shchnk1103；RES-19 保留
- 基线 SHA：除特别注明外，所有 file:line 都以 `e35d9fe` 为准
- 核验时刻：2026-10-03 23:14–23:40 +08:00（所有时间均为 +08:00；平台 `Z` 值已换算）
- T3 期限（requester）：2026-10-04 23:10:08 +08:00

## 0. 结论

**Bounded Pass with conditions。S9 不阻断，无 Blocker。**

本 lane 独立复现了 13 项声明，全部成立，只有第 12 项的一个子句表述不准确（见 S8-Q-02）。S7 报告 §11 列的 S8 条件 13 项都已满足，其中第 7 项（FIX-2 草案）属于“可以起草”，目前尚未起草，不构成违约。新 finding 共 7 项，全部 Info，没有 Blocker。

## 1. 引用文件（全 hash 核对，全文读过）

| 文件 | 字节 | sha256 | 结果 |
|---|---|---|---|
| `/workspace/kw001/human-seen/2026-10-03-1618-S7-findings-disposition.md` | 21009 | `46c047e0048217cb0d1642a416709fb01053d6a92aff893e153957d21a6b8b19` | 一致；Human 于 22:24 确认（Assignment History 22:24 条目逐字记录原话） |
| `/workspace/kw001/human-seen/2026-10-03-2230-S8-VCOV1-ruling.md` | 2597 | `ecbd25299e7fcec68e343e91eb037b0354229acc77d9cbeca63d62cf83717b7b` | 一致；选项 A |

**1618 §4–§6 的处置核对：**
- S7-Q-01、S7-Q-02、S7-Q-03（可选），以及 S7-Q-06 的 `ops/` 部分，都交给 FIX-2（G-1）。FIX-2 范围加 `ops/workspace-resources.md`、`ops/contract-registry.md`、`tests/test_kos_contract_registry.py`。S8 没有改 `ops/`，也没有改 TR（见 §2.6 零 diff）。
- S7-Q-04：accept，作为流程规则执行（见第 1、2 项：最终 head、`dirty=0`）。
- S7-Q-05：已知限制。RES-18 的写回注明了 T0 更正（`executor_clock` 14:49:50 → `platform_event` 14:57:26，activity `45322993634`）。已用 JSON 解析确认 released 行的 `release_evidence.summary` 包含这条说明。
- S7-Q-06 的记录部分：已做状态同步。
- 这些处置在处置记录“§6 追加 13”中各出现一次（见第 11 项）。

**2230 选项 A 的含义，以及 S8 的实现：**

| 选项 A 的要求 | S8 的实现 | 结果 |
|---|---|---|
| fixture 追加 S8 行，并补登 `"S1": ["V-CI-1"]` | `tests/fixtures/kos_workspace_vrows.json` 3 增 1 删：S8 = [V-TPL-1, V-COV-1]，S1 = [V-CI-1] | ✓ |
| 覆盖测试也统计“含测试的文件”的模块级 docstring | `tests/test_kos_vrow_coverage.py:37-60` | ✓ |
| `test_kos_vrow_coverage.py:116-130` 限定只有 V-CI-1 可以只靠模块 docstring | 已实现 | ✓（比选项 A 更严，属正向） |
| 按 D-13 (a) 记偏差 | Assignment History 22:30 条目 | ✓ |
| 三项变异证明 | 见第 2 项 | ✓ |
| `test_ci_workflow_pins.py` 零 diff | 已核 | ✓ |

没有超出选项 A 的改动。

## 2. 13 项声明的独立核验

### 2.1 304 tests，3 个解释器，最终 head，`dirty=0`：成立
- **执行方日志：** `s8-work/tests-final-{3.10,3.12,3.13}.log` 首行打印 Python 版本（3.10.21 / 3.12.14 / 3.13.5）与 TMPDIR，第 2 行写明 head `a0a1b3c` 且 `dirty=0`，结果都是 `Ran 304 tests … OK`。`checks-final.log` 同样写明 head 与 `dirty=0`。
- **本 lane 复跑：** 在 `e35d9fe` 的 git archive 上跑 3 个解释器 × {tmpfs `/dev/shm`，overlay `/tmp`}，共 6 次，全部 `Ran 304 … OK`；`test_h01` PASS。
- `a0a1b3c` 与 `e35d9fe` 的树同为 `77b30e57`，所以 head 上的结果对 main 有效。

### 2.2 变异：成立；有 2 个有意义的存活（S8-Q-01）
- **执行方：** `mutation-final.log` 在 `a0a1b3c`、`dirty=0`、git-archive 副本上运行。未变异的对照先跑并通过，然后跑 (a) 删一个 V-ID、(b) 多一个 V-ID、(c) 从 `test_ci_workflow_pins.py` 的模块 docstring 去掉 V-CI-1，以及两个可选项 (d)(e)。5 个全部失败，失败都是与变异直接相关的 `AssertionError`（消息为 “V-IDs missing from the list”、“not in phase doc section 6.1”、“only the S1 CI-pin row …”等），不是 ImportError 或 SyntaxError。
- **本 lane 复现：** 先确认每个变异确实写进了副本（diff 非空），再在 3 个解释器上跑。5/5 被杀死。其中 Ed、V5 两个变异第一次的锚点写错（变异没写进去，对照仍为通过），改正后在 3.12 上重跑，也被杀死。
- **本 lane 新增 31 个变异：**
  - V1–V15：针对全量相等断言、`ALL_VIDS`、`phase_doc_vids`、`test_docstrings` 的计数规则；
  - T1–T12：针对 `test_kos_templates_scratch.py`；
  - P1–P4：针对 `test_portable_ops_contracts.py` 的追加类。
  
  结果：杀死 26 个，存活 5 个，3 个解释器一致。

| 存活 | 内容 | 判断 |
|---|---|---|
| V10 | 去掉 `referenced_ids` 的前后断言 | 近似等价；S2 既有代码 |
| V14、V15 | 删掉冗余的 `len == 60` 等断言 | 等价（集合相等已覆盖） |
| V12 | fixture 步骤键 `S1` 改名为 `S9` | **有意义** → S8-Q-01 |
| V13 | V-REG-1 从 S7 挪到 S8 | **有意义** → S8-Q-01 |

- **杀死率：** 原始 26/31 = 83.9%；除去 3 个等价变异后，有效杀死率 26/28 = 92.9%。加上执行方的 5 个，合计 31/33 = 93.9%。
- **R18 / R19（TR 的 contract / step 列）：** 按 1618 G-1，S7-Q-03 交给 FIX-2（可选），不在 S8 修。TR `tests/test_kos_contract_registry.py` 相对 `b0b560c` 零 diff，R18 / R19 仍然存活，与处置一致，**不是** S8 的缺陷。

### 2.3 V-COV-1 = §6.1 的全部 60 个 V-ID：成立
- **方法：** 我独立从 phase doc `docs/design/kos-workspace-001-phase-R2.md` §6.1 的首列抽取并展开 V-ID（包括范围写法和子编号），没有使用被测代码的正则。
- **结果：** 60 个 = L01 27 + L02 13 + F01 7 + X 5 + {MIG-1, SCH-1, SCH-2, REG-1, REG-2, TPL-1, CI-1, COV-1}。
- **与 fixture 比较：** fixture 有 60 个、无重复。“§6.1 有而 fixture 没有”与“fixture 有而 §6.1 没有”两个方向都是空集。逐步数量为 S1 1 / S2 10 / S3 13 / S4 6 / S5 14 / S6 12 / S7 2 / S8 2。
- **全文检查：** §6.1 以外没有出现表外的 V-ID。
- **子编号与正则：** `V-L01-24` 这类两段编号能正确匹配。`V-X-10` 不会被误判为 `V-X-1`（`test_kos_vrow_coverage.py:132-136`）。唯一的瑕疵见 S8-Q-07。

### 2.4 V-TPL-1 恰为 KOS2006：成立
- **方法：** 本 lane 自建 scratch 根：templates，加 Assignment 1 份、Decision 10 份、AUTH 6 份；在 `--as-of` 23:07 与 23:30 两个时刻分别运行 `kos_validate.py`。
- **结果：** 两次都是 `structural_result: pass`，诊断恰为 `[KOS2006]`，`path` 为 `.kos/project.json`。
- **自加负向对照 4 项，都按预期报出：**
  - issuer_role → KOS2437；
  - supersedes → KOS2436；
  - as-of 晚于 expires → KOS2293 ×2；
  - sha 占位符 → KOS2290。
- **S8 测试的覆盖：** 只实现了 issuer_role 一项负向对照（见 S8-Q-03）。

### 2.5 纯追加与零 diff：成立
- `tests/test_portable_ops_contracts.py`：相对 `b0b560c` 115 增 / **0 删**，新内容在旧内容之后（纯追加）。
- `tests/test_ci_workflow_pins.py`：**零 diff**。
- 追加类位于 `__main__` 守卫之后（见 S8-Q-04，已披露）。

### 2.6 范围：成立
- **零 diff：**
  - S7 文件（`ops/workspace-resources.md`、`ops/contract-registry.md`、`ops/planning-lifecycle.md`、`tests/test_kos_contract_registry.py`）相对 `b0b560c`；
  - FIX-1 文件相对 `6878b9a`；
  - `ops/`、`scripts/`、`schemas/`、`core/`、`.github/`、`docs/design/`、`docs/project-adaptation.md`、`README.md`、`CHANGELOG.md`、`VERSION`、`BOOTSTRAP`、`AGENTS`、`tests/run.sh`、`test_h01`、`test_ci_workflow_pins.py`；
  - 冻结路径相对 `d68d1d6`。
- **S8 diff 共 17 个文件，都在允许范围内：**
  - S8 行：templates 3 个修改（纯增）+ 2 个新 plans 模板；tests 4 个文件；
  - W：Assignment、evidence、disposition（42/0）、review-index（25/0）；
  - SUPP-1：2 份 human-seen、2 份 S7 报告。
  
  范围外文件：无。
- `git diff --check` 通过。
- `tests.yml` 仍按 SHA 固定（文件零 diff；最终 head 与 main push 的 run 日志中，checkout 与 setup-python 都按完整 SHA 解析）。

### 2.7 RES-18 删除：成立
- **activity：** `45347106287` `branch_deletion`，22:40:19，`before` = `7e48532adc3de61fc748aa1f1ddffa7399c7be32`。
- **删除方式：** `res18/do.log` 显示：先用 P5 `ls-remote` 确认为 `7e48532`；然后执行 `git push origin --delete refs/heads/kos-workspace-001/r2-s7-ops-registry`，rc=0，**不带 force**；`delete.out` 为 `- [deleted]`；之后 GET 返回 404；BEFORE_MATCH。本 lane GET 复核：404。
- **前置条件：**
  - 首推 `e0a7dd8` 的 CI 在 22:36:46 全绿（run `37130167026`，GitGuardian `111223539044`）；
  - open 0 已于 22:24 由 Human 确认；
  - 删除时刻 22:40:19 晚于这两者。
- **`pr_ref`：**
  - 值为 {27, `7e48532…`, `b0b560c…`, `#M-S1..S9`}，已在 `e0a7dd8`（22:35:31）中填好，早于删除。
  - 来源是 `get/pulls27.json`（22:26:19）、`get/activity-res18.json`、`get/branch-res18.raw`（22:26:20），都是平台 GET 原文，早于该提交，不是循环来源。
  - 在 `e35d9fe` 上用 JSON 解析确认：released 行保留完整 `pr_ref`。
- **写回：** 在 `0337977`（22:41:43），删除后 1 分 24 秒，在 24 小时内。状态 `released`；`release_evidence` 为 observed_at 22:40:20、method receipt、released_by shchnk1103，并注明了 T0 更正。

### 2.8 T3 reconcile：成立
- **本 lane 复跑：** 2026-10-03 23:20:13，在 clone 中临时 detach 到 `e35d9fe`，运行 `kos_ledger_check.py --reconcile --accept-proposed --records-root docs/assignments --git-dir . --default-branch origin/main --discover-remote origin --discover-prefix kos-workspace-001/`。
  - 结果：exit 0；19 行，`drift` 全部为 `none`（RES-1 / RES-19 为 present，RES-2..18 为 absent）；没有 unregistered；诊断只有 `proposed_version_non_authoritative`。
- **`--consistency`：** exit 0，19 行。
- **`--registration --default-branch origin/main --branch origin/kos-workspace-001/r2-s8-templates`：**
  - first_commit = `e0a7dd8`，merge_base = `b0b560c`，`registered_in_first_commit: true`；
  - 唯一 rewrite 是 RES-2 的已知历史改写（`d68d1d6`，22:15:00 → 22:22:40），exit 1 来源于此，属已知。
- **执行方 `t3/`（23:02）：** 结论相同。
- **期限：** T3 期限 2026-10-04 15:53:13 由本 PR 合并（23:10:08）满足。

### 2.9 环境清单：成立
- **执行方 `env/envcheck-2.log`（621 行，未截断）：**
  - 窗口从 2026-10-03 15:21:33 到 23:10:34（晚于合并 23:10:08）；
  - root 写入 6 条（均为 `/tmp/sand-*.log` 等平台日志）与 box 用户写入 150 条分开列出；
  - apt / dpkg 日志 mtime 单列：2026-10-01 17:58:16；
  - 另列了 pip `--user`、dist-info、`.pyc`、worktree 与 `~/.kos`。
- **本 lane 自查（自 15:53:13 起）：**
  - `/var/log/apt/history.log`、`/var/log/dpkg.log`、`/var/lib/dpkg/status` 的 mtime 仍为 2026-10-01 17:58:16；`/var/lib/dpkg/info` 最新为 10-01 17:58:15；
  - 没有更新的 dist-info / egg-info；
  - `/usr/local` 与 `~/.local` 无新文件；
  - `/opt/sand*` 有 4 项（box 用户所有，22:46–22:47），属平台沙箱自更新，已列入执行方清单 L51/170/173/227；
  - root 新文件只有上述 6 个 `/tmp` 平台日志；
  - pip `--user`：3.10 / 3.12 为空；3.13 为 `mss`、`websockets`，早于窗口，没有新 dist-info。
  
  **结论：无安装。**

### 2.10 逐字节落库：成立

| 文件 | 字节 | sha256 | 结果 |
|---|---|---|---|
| S7 Quality | 31863 | `748325f052836cf05e8c2cd62a884fb2bd1b479cb7ac93221fe50da230079124` | 仓内与 box 原件一致 |
| S7 Architecture（只核 hash） | 29462 | `716c48feaf23aae58c83ef215e573e163b18a40160ebe20a8a5a6e3a4e5fd501` | 与 box 原件及 1618 所列一致 |
| 1618 human-seen | 21009 | `46c047e0…8b19` | 一致 |
| 2230 human-seen | 2597 | `ecbd2529…7b7b` | 一致 |

### 2.11 open 0 / 229：成立
- disposition、review-index、evidence 三份文件在 `e35d9fe` 上都以 `b0b560c` 的旧内容为字节前缀（纯追加）。
- “§6 追加 13”新增 13 个 ID：R2S7-01..07、S7-Q-01..06。各出现一次，与旧 ID 不重复，处置列非空。
- 216 + 13 = **229**，open 0。

### 2.12 记录：成立（一个子句表述不准确）
- **S7 checks 补记：** History 15:53:13 补记条目列出了 `8f76e9b` / `6b07b34` / `4cac176` / `7e48532` / `b0b560c` 的 run、job 和 GitGuardian ID，并换算为 +08:00。GET 原文保存在 `s8-work/get/`。✓
- **状态同步：**
  - `current_phase`（Assignment:10）、Current Phase（:483）、Next handoff（:485）、Stage deps（:688）都写为“S7 已合并；S8 进行中”；
  - AS:461 的 D-7 文本、Material non-claims 已同步；
  - Residuals（:486）已记 D-7 待处理项。✓
  - 合并后这些字段已过时，按惯例留给 S9 同步（见 S8-Q-06）。
- **RES-19：** `e0a7dd8` 首提交中已登记（`registered_in_first_commit: true`）。但当时写的是 `executor_clock` 22:31:05，到 `0337977` 才更正为 `platform_event` 22:35:32（与 activity `45346818854` 一致）。所以“首提交即以平台时刻正确登记”**不准确**（S8-Q-02）。这次更正已在 Assignment:2198 与 :2214 披露，属于 G-5 允许的一次 T0 更正。
- **`updated_at`：** 6 个提交中都不晚于各自的提交时刻（22:35:00 / 22:41:00 / 22:41:00 / 22:41:00 / 23:07:00 / 23:07:00），R2S7-06 新规则得到执行。✓
- **R2S7-06 更正：** WR 和 CR 的完整 sha、TR 的完整 sha `1bfcb6f5…abc4a`、`updated_at` 说明都已写入。✓
- **FIX1-Q-01 前置条件：** 已写入 S8 History：须杀死清理工具相关的 9 个存活变异（含 QB4c、QH6），才能解除 `--apply` 禁令；QL14、QL15 是解除真实 adapter 禁令的前置条件。✓
- **两项禁令：** `kos_cleanup --apply` 与真实 lease / adapter 禁令在 History 中明示持续有效。环境清单与 `res18/` 中都没有 `--apply` 或 adapter 调用的痕迹。✓

### 2.13 CI：成立
- **最终 head `a0a1b3c`：** run `37132193828`，`tests (3.10)` `111229343669`、`tests (3.12)` `111229343658`、GitGuardian `111229337916`，全部 success，23:09:39 完成，早于合并 23:10:08。head_sha 与最终 head 一致。
- **其余推送提交：**

| 提交 | run | 3.10 / 3.12 job | GitGuardian | 结果 |
|---|---|---|---|---|
| `e0a7dd8` | 37130167026 | 111223530408 / 111223530291 | 111223539044 | 全绿 |
| `0337977` | 37130531374 | 111224570737 / 111224570836 | 111224568577 | 全绿 |
| `5716c92` | 37131680359 | 111227873700 / 111227873878 | 111227870042 | 全绿 |
| `24a00d5` | 37132112309 | 111229107021 / 111229107153 | 111229101176 | 全绿 |

- **`4052299`：** 没有单独推送，也没有 CI（见 S8-Q-05，已披露）。
- **合并后 main push `e35d9fe`：** run `37132284660`（`111229611177` / `111229611426`）success，304 OK。

## 3. S7 报告 §11 列的 S8 条件，逐项核对

| # | 条件 | 状态 |
|---|---|---|
| 1 | S7 findings 处置完毕，open 0 | **满足**（229 / 0，第 11 项） |
| 2 | RES-18 补 `pr_ref`，按 T1 删除，before = `7e48532`，24 小时内写回 | **满足**（第 7 项） |
| 3 | T3 期限 10-04 15:53:13，F-6 兜底 11:53:13 | **满足**（S8 于 10-03 23:10:08 合并，不需要兜底 PR） |
| 4 | 补记 S7 checks | **满足**（第 12 项） |
| 5 | 状态同步 | **满足**（截至合并前；合并后的同步交给 S9） |
| 6 | 范围：S7 文件零 diff，`ops/` 修正不在 S8 做 | **满足**（第 6 项） |
| 7 | FIX-2 草案可以起草 | **尚未起草**：`/workspace/kw001/drafts`、`human-seen`、仓内都没有 FIX-2 文件。这只是“允许起草”，不违约。按 1618 G-3，FIX-2 目标在 S10 之前（见 S9 条件 12） |
| 8 | 环境清单从 15:21:33 到 merge | **满足**（第 9 项） |
| 9 | 测试 / 变异在最终 head 上跑，`dirty=0`；V-COV-1 用变异证明能拦住 | **满足**（第 1、2 项） |
| 10 | `--registration --default-branch origin/main` | **满足**（执行方与本 lane 都显式传了该参数） |
| 11 | 两项禁令持续有效 | **满足** |
| 12 | D-7 待处理项继续跟踪 | **满足**（Residuals 已记；S9 的 README 另需 D-7） |
| 13 | 逐字节落库 | **满足**（第 10 项） |

**未披露偏差：** 我比对了执行方 `s8-work/history1-3.md`、`pr-body.md` 与 Assignment History，没有发现未披露偏差。已披露的偏差有：
- 选项 A 的计数规则（D-13 (a)）；
- `4052299` 没有单独 CI；
- 追加类位于守卫之后；
- `5716c92` 中曾为插入，后在 `4052299` 改为纯追加；
- 第一个提交出现 KOS3102（RES-19 `pr_ref`）；
- RES-19 的 T0 更正。

## 4. 新 finding（全部 Info，基线 `e35d9fe`）

| ID | 严重度 | 位置 | 内容 | 建议 |
|---|---|---|---|---|
| S8-Q-01 | Info | `tests/test_kos_vrow_coverage.py:93-109`；`tests/fixtures/kos_workspace_vrows.json` | 测试只断言 V-ID **集合**与 §6.1 相等，没有断言 V-ID 归到哪一步，也没有核对 phase doc §3.2 / §6.1 的步骤列。变异 V12（步骤键 S1→S9）与 V13（V-REG-1 从 S7 挪到 S8）都存活 | 交给 FIX-2 或 R-b：加一条断言，要求 fixture 的步骤到 V-ID 映射与 phase doc 的步骤列逐项相等；或者在 phase doc 中声明步骤归属不在 V-COV-1 范围内。S9 只运行 V-COV-1，不得修改 |
| S8-Q-02 | Info | `docs/assignments/KOS-WORKSPACE-001.md:417`（RES-19 行）、`:628`、`:2198`、`:2214` | RES-19 在首提交中以 `executor_clock` 22:31:05 登记，`0337977` 才更正为 `platform_event` 22:35:32。“首提交即以平台时刻正确登记”的说法不准确。这次更正已披露，属于 G-5 允许的一次 T0 更正，是 S7-Q-05 / FIX1-Q-07 的再现。平台 `branch_creation` 时刻在首推之前并不存在，所以只要“首提交登记”仍是规则，这种更正在结构上无法避免 | 记为已知限制（D-13 (a)），由 FIX-2 工具侧（`--registration` 能看到 PR 内的 T0 更正）承接。S9 分支照同样做法披露，requester 的表述改为“首提交登记，PR 内一次 T0 更正为平台时刻” |
| S8-Q-03 | Info | `tests/test_kos_templates_scratch.py:91-101` | V-TPL-1 只有 issuer_role（KOS2437）一项负向对照。本 lane 手工验证的 supersedes（KOS2436）、过期（KOS2293）、sha 占位符（KOS2290）三项没有成为回归测试 | 由 FIX-2 或 R-b 补成参数化的负向对照。不阻断 S9 |
| S8-Q-04 | Info | `tests/test_portable_ops_contracts.py:95-101` | 追加类位于 `if __name__ == "__main__"` 之后：直接以脚本运行只跑 8 个测试，`-m unittest` / discover 跑 13 个。CI 与 `tests/run.sh` 都用 discover，所以不受影响。已在执行方 history3 L9 披露 | 记录即可；以后如允许非追加修改，把守卫移到文件末尾 |
| S8-Q-05 | Info | 提交 `4052299`（23:04:23） | 中间提交没有单独推送，也没有 CI，与 `24a00d5` 一起推送（activity `45348723091`，`5716c92→24a00d5`）。最终 head 的 CI 覆盖了全部内容。已在 history3 L4 披露 | 记录即可；S9 起每个提交单独推送，或在 History 中预先声明合并推送 |
| S8-Q-06 | Info | `docs/assignments/KOS-WORKSPACE-001.md:10`、`:483`、`:485`、`:688` | 合并后 main 上的 `current_phase`、Current Phase、Next handoff、Stage deps 仍写“S8 进行中”；RES-19 的 `pr_ref.head_sha` / `merge_commit` 为 null。这是 PR 内无法自填的固有滞后 | S9 第一个提交同步为“S8 已合并（PR #28，`e35d9fe…`）；S9 进行中”，并补 RES-19 的 `pr_ref`（S9 条件 2、5） |
| S8-Q-07 | Info | `tests/test_kos_vrow_coverage.py:34`（S2 起的 `referenced_ids` 正则） | 文本 “V-CI-X” 会被抽成伪 V-ID “V-CI”。只会出现在“未列入清单的引用”方向，目前无害 | 交给 FIX-2 或 R-b（可选）：正则末尾要求 `-[0-9]+` 后紧跟边界，或者忽略不在 `ALL_VIDS` 中的前缀式匹配 |

本轮 finding 共 7 个，累计 229 + 7 = 236 个 ID。

## 5. S9 条件（phase doc §3.2 S9 行：`CHANGELOG.md`（`Unreleased`，含 upgrade impact 与“`v0.10.0` 为候选名”）；（D-7）`README.md` 一行索引；依赖 S8 已合并；V-COV-1 只运行；S9 分支保留到 S10）

1. **处置：** S8-Q-01..07 按 M-03 处置完毕，open 0（236 个 ID），并经 Human 确认后 S9 才开始。
2. **RES-19：**
   - 补 `pr_ref` {28, `a0a1b3c221dee5e2cd2ee79bbcdb0bc319a35ff3`, `e35d9fe371032006799a65fd8648a0bd3ffbf20f`, `#M-S1..S9`}；
   - 来源只用平台 GET 原文：pulls/28、activity `45346818854` 与 `45348804922`、branches GET，并且必须早于填写它的提交；
   - 在 S9 首推 CI 全绿、open 0 之后，按 T1 用 `git push origin --delete`（不带 force）删除，核对 `before` = `a0a1b3c`、删除后 404；
   - 24 小时内写回。
3. **T3 期限：** 2026-10-04 23:10:08 +08:00。按 F-6，如果 S9 可能赶不上，至迟 19:10:08 开 record-only PR。
4. **补记 S8 checks：** 包括本报告 §2.13 中各 run、job、GitGuardian ID，以及 main push `37132284660`，GET 原文要保存。
5. **状态同步：** 见 S8-Q-06。
6. **范围：**
   - 只改 `CHANGELOG.md`；`README.md` 只有在 Human 逐字明示 D-7 确认之后才能改，否则不得触碰；
   - 另加 W 与 SUPP-1；
   - S8 的 17 个文件中，非 W 文件（templates、tests、fixture）相对 `e35d9fe` 零 diff；
   - `ops/`、`scripts/`、`schemas/`、`docs/project-adaptation.md`、`.github/` 与冻结路径零 diff；
   - V-COV-1 只运行。
7. **S9 分支：** 在第一个推送提交中登记为 RES-20。如果 T0 需要更正，PR 内只做一次，并预先披露（S8-Q-02）。S9 分支保留到 S10。
8. **环境清单：** 从 23:10:34 起到 S9 merge 时刻为止，不截断，root 与 box 用户分列，apt / dpkg mtime 单列。
9. **测试：** 在最终 head 上跑，3 个解释器 × 304+ 个测试，日志写明 head 与 `dirty=0`。每个提交单独推送并有 CI，或者预先声明合并推送（S8-Q-05）。
10. **ledger 检查：** `--registration` 与 `--reconcile` 都显式传 `--default-branch origin/main`。
11. **禁令：** `--apply` 与真实 adapter 两项禁令持续有效。
12. **FIX-2 与 D-7：** FIX-2 草案在 S10 之前起草，单列以下内容：
    - G-1 的 `ops/` 与 TR 项（含 R18/R19）；
    - G-2 的 schema 项；
    - G-3 的 D-7 项；
    - S7-Q-05 / S8-Q-02 的工具侧。
    
    D-7 继续在 Residuals 中跟踪。
13. **落库：** 本报告与 Architecture S8 报告逐字节落库。

## 6. 副作用（本 lane）

- **`git fetch`：** 更新了本地 clone `/workspace/kos-ws-001-review/repo` 的 `origin/main`（`b0b560c` → `e35d9fe`），并新建远端跟踪 ref `origin/kos-workspace-001/r2-s8-templates`。
- **clone 的 HEAD：** 为跑 klc，临时 `checkout --detach e35d9fe`，之后已恢复为 `d68d1d6`。工作区干净，没有 `refs/review`。
- **GitHub：** 只做 GET（`gh api`），没有写操作；gh 本地 HTTP 缓存可能有增加。
- **klc：** 对 origin 做了只读的 `ls-remote` 与 `lstat`。
- **临时文件：** scratch 目录 `/workspace/kos-ws-001-review/tmp-s8/`、`/dev/shm/kq-s8/`、`/tmp/kq-s8-ovl`、`/dev/shm/pd.md`、`/dev/shm/vrows.json` 都已删除。
- **新增文件：** 只有本报告。
- **未触碰：**
  - `/workspace/kw001/*`（只读）；
  - 其他会话目录 `r2fix1/`、`r2s7/`、`r2s8/`（看到 `r2s8/` 存在，但未进入、未修改）。
- 没有安装任何东西，没有 commit / push / PR / merge / 删分支，没有接受 Decision，没有消费 AUTH。

## 7. 收尾

- **已授权：** 本次只读核验（GET 与 `git fetch`），以及写本报告。
- **待授权：**
  - Human 处置 S8-Q-01..07；
  - S9 开始（依赖第 1 项）；
  - RES-19 的 T1 删除（由 S9 执行）；
  - D-7 确认（只有确认后，README 一行索引才能动）；
  - FIX-2 草案起草与范围确认。
- **Blocker：** 无。
