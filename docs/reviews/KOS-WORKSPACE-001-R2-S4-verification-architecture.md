# KOS-WORKSPACE-001 R2 S4 合并后核验（Architecture，只读）

- **核验对象：** PR [#22](https://github.com/shchnk1103/kos-agent-kit/pull/22)，分支 `kos-workspace-001/r2-s4-plan-check`（RES-13），squash 提交 `1b8aa1ce7e90777efed789f5c0f0a4aa01474161`。
- **`main` HEAD：** 两次 GET（14:19:32、14:28:41）都是 `1b8aa1ce7e90777efed789f5c0f0a4aa01474161`，唯一 parent 为 `a10cad9a3dfc94bbd5363a55a27178c6ffb575a9`（S3 squash）。committer 时刻 2026-10-01 14:16:43 +08:00；tree `c5827e1a6959f6caaaa202c2fdf9106ba5196ecd`。
- **核验时间：** 2026-10-01 14:19–14:45（Asia/Shanghai）。下文时刻均为 +08:00，API 返回的 `Z` 值已换算。
- **审阅者与独立性：** Grok Bot（Architecture lane），受 DoubleShy0N 委托的执行子代理。本 Assignment 的 Executor 也是 Grok Bot，两者共用同一台 box。我不自行认定独立性，是否满足 required-independent 由 Human 判定。Executor 的证据（`/workspace/kw001/s4-work/`）我只作对照读，不直接采信。
- **方法与边界：** 只用 `gh api` 做 GET。没有 clone，没有任何 GitHub 写操作，没有 commit/push/merge/删分支，没有修改 `/workspace/kw001/**`，没有 Accept 或 AUTH 动作。
  - **副本：** `/workspace/kos-ws-001-review/r2s4/t-1b8aa1c/` 与 `t-a10cad9/`，均由 tarball GET 得到。`t-1b8aa1c` 的 200 个 blob 已逐个 `git hash-object` 与 `git/trees/1b8aa1c?recursive=1` 比对，全部一致。
  - **合成仓库：** `r2s4/synth/` 是由两份 tarball 在本地建的两提交仓库，不是 clone。两个提交的 tree SHA 与真实提交完全相同（`f1446976…` / `c5827e1a…`），只用来跑 `--assignment-diff` 与 `--registration`。
  - **对抗测试：** `r2s4/adv/test_adv_r2s4.py`，我自己写的。
- **关键文件 sha256（`1b8aa1c`）：**

| 文件 | sha256 |
|---|---|
| `scripts/kos_ledger_check.py` | `75f891bb099b99581d0edd9aa06ccd5c1cd52e6754c012a070cc2dfb8aacaa01` |
| `tests/test_kos_ledger_check.py` | `4d2f2b8b1403e4e91e82a83b732c413f632c50599c521656b3f50cca10c6c4b2` |
| `scripts/kos_plan_check.py` | `9456c235f3400f3cdbbb72a2d0882d71b16ce020bb222a6aa2d9cbfd90163d68` |
| `scripts/kos_workspace.py` | `1e61a00813be1920bd77053d83af02c80bcdbda9cac48ba929c34fc9b0bed1c3` |
| `tests/test_kos_plan_check.py` | `6f0535352aa84429e445d620a58097861aa62bdcd6025a8d788ecb010ed402cf` |
| `tests/fixtures/kos_plan_r2_allowlist.json` | `b20596c61daed17ce324bc635307254149310a9afab9c677ffab81a5fb8e323c` |
| Assignment | `9a9959e56f84bbc385c7527b041d0f26207d1b1f8cb617c95447dde63f69a982` |
| 新 AUTH 记录 | `21b80b8aeee3cea53f5e42223a880b78a97dac42440d52c40e3ee5b90e6c1530` |
| 新 PD 记录 | `5dcc7ddf80fa3f1c3901d9180496146bd518dc1dba3a71f45d227458696a27a5` |
| human-seen `1310` | `807d3af87769caae504d5a79a8d4df5ec1a6f5a69025b393e967fab3035ff482` |
| human-seen `1210` | `d7fe1d2ed51102fef015d0b8c305c2dc8cfafdb0087d47470a6ecb9f6a7b4288` |

  - 前两项与 Executor 所记（AS:1474、AS:1478）一致。
  - phase doc（`7e46d441…5b55`）与设计 Rev 3（`921deb99…f0b5`）均未变。
- **行号约定：** `LC:` = `kos_ledger_check.py`，`PC:` = `kos_plan_check.py`，`KW:` = `kos_workspace.py`，`TL:` / `TP:` = 两个测试文件，`AS:` = Assignment，`P:` = phase doc，均以 `1b8aa1c` 为准。

## 1. 结论

**Pass with conditions，不阻塞 S5 开始。** 没有 Major，也没有 Blocker。

- **新 Decision 与新 AUTH：** 记录形态正确，scope / exclusions / bindings 与 Human 所见原文逐字一致。既有 AUTH 与 phase doc 都没有改字节，符合 [H3] 决策二。
- **两项修复：** 恰好两处，范围内，`safe='/'` 已对 GitHub 实测验证。我的 16 个对抗用例全部按预期，其中暴露了一个残余 fail-open 边界（R2S4-01）。
- **其余核对：**
  - RES-12 按 T1 删除，经平台核实。
  - T3 已在期限前进入 `main`。
  - RES-1..13 与平台对照无漂移。
  - 140 个 ID 我独立重算，open 为 0。
  - 两份 S3 报告按原字节落库。
- **需在 S5 合并前处理：** R2S4-02（box 上有一次未披露的 pip 安装）与 R2S4-03（Human 逐字回复未入记录），见 §10 条件。

## 2. 核验表

| # | 项 | 独立观察 | 结果 |
|---|---|---|---|
| 1 | PR / 合并 | `pulls/22`：created 12:54:43；merged 14:16:43；`merge_commit_sha` `1b8aa1c…`；`head.sha` `5a74d669821ba3941a251d73c4a8ba9721cde0f5`；`base.sha` `a10cad9…` | 成立 |
| 2 | 提交 | `dfcda6f`（12:42:56）→ `f1cc1c0`（12:58:19）→ `57fa0a5`（13:02:13）→ `7300f24`（14:08:12，选项 A）→ `5a74d66`（14:15:21，RES-12 写回）| 成立 |
| 3 | 无 force-push | ref activity 依次为：creation `45107056262`（12:43:05，after `dfcda6f`）；push `45107989740`（12:58:20）、`45108251588`（13:02:14）、`45112564224`（14:08:34）、`45113041721`（14:15:29）。每次 push 的 `before` 都等于上一次的 `after`。PR timeline 只有 committed ×5、merged、closed，**没有 `head_ref_force_pushed`** | 成立 |
| 4 | CI run | `36817307087`：dfcda6f，success<br>`36817586876`：f1cc1c0，**failure**（tests 3.10 `110225919376`，`.git` ENOTEMPTY 清理竞态，AS:1456–1460 已披露）<br>`36817892635`：57fa0a5，success<br>`36823226008`：7300f24，success，14:08:39–14:09:20<br>`36823823698`：5a74d66，success，14:15:34–14:16:17<br>push run `36823928363`：1b8aa1c，success，14:16:46–14:17:25，job `110245277766` / `110245277501` | 成立 |
| 5 | 最终 head 合并前全绿 | `5a74d66` 的三项检查都早于 14:16:43：GitGuardian `110244944694`（14:15:43）、tests 3.12 `110244954183`（14:16:15）、tests 3.10 `110244954478`（14:16:17）。job 日志显示 Python 3.10.21 / 3.12.14，均 `Ran 172 tests`，OK | 成立 |
| 6 | 本地测试 | 我的副本上 `bash tests/run.sh`（Python 3.13.5）exit 0，`Ran 172 tests`，OK | 成立 |
| 7 | 只追加 | 以 `a10cad9` 字节为前缀的文件：`kos_workspace.py`（103166 → 107493 字节）、`test_kos_ledger_check.py`、R2 evidence、disposition、review index | 成立 |
| 8 | 冻结路径 / S3 交付 | 相对 `a10cad9` 无差异：schemas、`tests.yml`（仍按 SHA 固定）、`kos_validate.py`、`kos_ledger_*.json`。S3 交付文件中只有 `kos_ledger_check.py` 与 `test_kos_ledger_check.py` 有改动 | 成立 |
| 9 | 记录校验 | scratch root（templates + Assignment + 9 份 KOS-WORKSPACE-001 Decision + 5 份 AUTH），`kos_validate --as-of 2026-10-01T14:30:00+08:00`：exit 0，`pass`，只有模板固有的 `KOS2006`。`validate-kos.sh` exit 1，只有模板固有的 H-01 与 `KOS2006`，与 `a10cad9` 上同法结果完全相同，不是回归 | 成立 |
| 10 | `--lifecycle` 自用（合成仓库） | 不带 `--accept-proposed`：exit 2（`extension_version_unsupported`，fail-closed）。带 `--accept-proposed`：exit 0，只有 3 条 info，`non_authoritative: true`。运行前后工作树不变（V-X-5） | 成立 |

## 3. 新 Decision / AUTH 核对

- **原文：** `docs/product-decisions/human-seen/2026-10-01-1310-S4-ledger-fix-AUTH.md`，sha256 `807d3af8…f482`（我自己复算），与 box 源文件 `/workspace/kw001/human-seen/` 下同名文件 `cmp` 一致。
- **逐字比对（脚本比对，不是目测）：**
  - AUTH 记录的 `scope` 与原文第 2 节的引号内文本完全相等；
  - `exclusions` 17 项与原文同序、同值；
  - `revalidation_triggers` 5 项相等；
  - 三个 `artifact_bindings` 的 sha256 都出现在原文中，且等于 `a10cad9` 上对应文件的实际字节（phase doc `7e46d441…`、`kos_ledger_check.py` `10b3bc7e…`、`test_kos_ledger_check.py` `f8ca7c00…`，后两项与我 S3 报告所记相同）。`dfcda6f`、`f1cc1c0`、`57fa0a5` 三个提交中这两个文件的 blob 都等于 `a10cad9` 上的值，即改动只从 `7300f24` 开始，AUTH 的适用前提成立；
  - `issuer_role` 与 `expires_at` 都与原文相等。
- **形态：**
  - AUTH 记录：`schema_version 1.0`；`status: active`；`action: phase_execution`；`target: KOS-WORKSPACE-001`；`decision_source` 为新 PD；`issued_at` 2026-10-01T13:55:00+08:00；`expires_at` 2026-10-03T23:59:59+08:00；`supersedes_ref: null`；`consumption_state: unconsumed`；没有 `kos.*` extension。
  - PD 记录：`status: accepted`；`parent_refs` 为 KOS-WORKSPACE-001 与 PD-…-PHASE-R2。
- **exclusions 下限：** 18 个（cleanup）与 11 个（分支删除）这两个固定下限只适用于各自的 action（P:232、P:243、设计:339），不适用于 `phase_execution`。新 AUTH 完整包含 R2 AUTH 的 13 项，另加 `tool_or_runtime_install`、`worktree`、`registry_or_diagnostic_code_change`、`other_s3_deliverable_change` 四项，只收窄不放宽。
- **A-01 链：** Assignment History（AS:1461–1472）→ AUTH → `decision_source` → accepted PD，可以解析。
  - Assignment 顶层 `authorization_refs` 仍只有 `AUTH-KOS-WORKSPACE-001-R2`；ledger extension 的 `authorization_refs` 仍只有 BRANCH-DELETE。这符合 W 与原文第 3 节。
  - 由此带来的结构性后果：新 AUTH 不能从 envelope 机器可达（R2S4-08）。
- **不改字节：** `AUTH-KOS-WORKSPACE-001-R2`、`-BRANCH-DELETE`、phase doc、设计 Rev 3、`PD-…-phase-R2-approval`、S1–S3 的 human-seen 文本，与 `a10cad9` 逐字节相同。
- **[H3] 决策二：** 这次没有对任何既有 Decision、AUTH 或处置文本附加补充条款，而是新建 Decision + AUTH，并在 PD scope 中明写“this is a new Decision, not a supplement clause”。符合。
- **来源披露：** PD:15、PD:42、AS:1463–1464 写明，确认是编排方转述给 Executor 的，Human 的逐字回复没有转给 Executor。之前各次 Human 确认都在 History 中逐字引用了回复（例如 AS:1352），这次没有。13:55 的确认我无法独立证实，记为 R2S4-03。

## 4. 修复 diff 核对与对抗测试

### 4.1 diff（`a10cad9..1b8aa1c`，`kos_ledger_check.py` +7 / −3）

- **L40：** 新增 `from urllib.parse import quote`。
- **LC:598–606，`ledger_rows_at`：** `git show` 失败时运行 `git -C <dir> ls-tree --name-only <rev> -- <path>`。只有退出 0 且输出为空时返回 `{}`，其余情况返回 `None`。`None` 走既有路径，报 `record_unreadable`（KOS2107，既有 token），退出 2。
- **LC:732–736：** `branch()` 与 `branch_rules()` 改为 `quote(branch, safe='/')`。

除此之外没有其他改动：签名、退出码、诊断码与 token 表、其他函数均不变；`pull`、`repository`、`ls-remote` 也不变。符合 AUTH scope (1)。

### 4.2 `safe='/'` 的正确性（只读 GET 实测，14:2x）

| 请求 | 结果 |
|---|---|
| `branches/kos-workspace-001/r2-s4-plan-check`（`/` 原样） | 200，`5a74d66` |
| `branches/kos-workspace-001%2Fr2-s4-plan-check` | 200，同上 |
| `git/refs/heads/…`（原样 / `%2F`） | 均 200 |
| `git/ref/heads/…` | 200 |
| `rules/branches/…`（原样 / `%2F`） | 均 403，逐字的 plan-unavailable 响应体，两种写法行为一致 |
| **`branches/main#foo`（未编码）** | **200，返回 `main`**，即查到了另一个分支，证实 R2S3-05 的缺陷真实存在 |
| `branches/main%23foo` | 404 |
| `branches/main%20x` | 404 |
| `branches/main%25` | 404 |

结论：

- `safe='/'` 对这两个端点正确：保留 `/` 能被 GitHub 识别为 ref 名的一部分；`#`、`%`、空格、`?` 被编码后，按字面 ref 名查询。
- `safe=''`（把 `/` 编成 `%2F`）在这几个端点上实测同样可用，但没有必要。`safe='/'` 与 AUTH scope 逐字一致。
- ref 名中不允许 `..`（`git check-ref-format`），所以不存在 `/` 导致路径穿越的风险。

### 4.3 对抗测试（`r2s4/adv/test_adv_r2s4.py`，16 个，在我的副本上全部按预期）

| 用例 | 观察 |
|---|---|
| 基线（真实 git） | `--registration` exit 0 |
| `git show` 非 0，`ls-tree` 返回 127（git 缺失） | `None`；CLI exit 2，`record_unreadable` |
| `show` 与 `ls-tree` 都超时（`run` 把 `TimeoutExpired` 映射为 127） | exit 2，只有 `record_unreadable` |
| `show` 失败，`ls-tree` 显示路径存在 | `None` |
| `show` 失败，`ls-tree` 非 0 且输出为空 | `None`（不会误判为路径不存在） |
| `show` 失败，`ls-tree` 退出 0 且只输出空白 | `{}`（判为该提交中路径确不存在） |
| 真实删除 blob 对象 | exit 2，只有 `record_unreadable` |
| 真实删除 tree 对象 | exit 2 |
| 未知 revision | `None` |
| 文件出现前的提交 | `{}` |
| **PATH 中没有 git（CLI）** | **exit 1，`tool_unavailable`（KOS3517）**：`rev-list` 先失败，走既有的 exit 1 路径。AUTH 规定“不改退出码”，所以这在 scope 内；已列入 S7 承接（AS:1411–1413 ③），见 R2S4-06 |
| 部分输出：`show` 退出 0，但 fence 被截断 | **`{}`**，不是 unreadable。这是既有行为，见 R2S4-05 |
| fence 内 JSON 不完整 | `None` |
| **`--git-dir` 指向工作树子目录，且 blob 缺失** | **`{}`，CLI exit 0，静默通过**，见 R2S4-01 |
| 分支名 `/`、`#`、`%`、`%2F`、空格、`分支/x`（unicode）、`+`、`?`、`&=`、`;` | `branch` 与 `branch_rules` 的路径都正确编码，`/` 保留，结果中不含 `#` 或 `?` |
| 其他端点 | `repos/o/r` 与 `pulls/22` 不变；都是不带 `-X` / `-f` 的 `gh api --include` GET |

### 4.4 测试文件 diff

- `test_kos_ledger_check.py` 只在文件末尾追加 62 行（`a10cad9` 的字节是其前缀），新增 `LedgerFixS4Tests` 的 2 个测试（TL:794–849），没有删除或削弱任何既有测试，符合 AUTH scope (2)。
- 追加位置在 TL:786 的 `if __name__ == "__main__"` 之后。用脚本方式直接运行该文件时，这两个测试不会执行；`tests/run.sh` 用的是 discovery，不受影响。已披露（AS:1480–1481），见 R2S4-09。
- Executor 的变异核对（M1–M3 都被杀死）属 Executor-recorded。我的对抗测试从反向覆盖了同样的分支。

## 5. 分支（RES-12 / RES-13）与 T3

- **RES-12 删除：** activity `45112667265`，`branch_deletion`，ref `refs/heads/kos-workspace-001/r2-s3-ledger-check`，**`before` `d4b2b7f8c879bdbdc8978bb5f9dc550ed5226d3c`**，after 全零，14:10:04，actor `shchnk1103`。这是删除时刻之后该 ref 唯一、也是最早的一条记录（N-2）。
  - 现在 `branches/<b>` 返回 404。
  - PR #21 的 `head_ref_deleted` 事件 `32226547530` 在 14:10:05。
- **次序（T1）：**
  1. `7300f24` 全绿（14:09:20），§7.4 open 为 0（`7300f24` 上的 disposition 已含“§6 追加 8”，且与 `1b8aa1c` 上逐字节相同）；
  2. 谓词核对 14:10:00–14:10:03；
  3. 删除 14:10:04；
  4. 写回提交 `5a74d66` push 于 14:15:29；
  5. 全绿 14:16:17；
  6. merge 14:16:43。

  次序成立。写回提交只改了 Assignment 与 evidence（`compare 7300f24...5a74d66`），在 W 内。
- **T2：** 从删除到写回进入 `main` 约 6 分 39 秒，远在 24h 期限（2026-10-02 14:10:04）之内。
- **receipt（AS:1498–1519）：** 含 N-1（仓库 `private: true`、`owner.type: User`；`rules/branches` 的 403 完整响应体逐字，AS:1505）、N-5（分支 200，`protected: false`）、N-2（activity）、谓词 4（PR #21 head / merge）、谓词 5（ls-remote）、谓词 6（AUTH A-01 与 snapshot digest `16382c62…`）。其中 private / User / 403 的内容与我 14:2x 的 GET 一致。删除命令形式与会话时刻属 Executor-recorded。
- **RES-12 行：** `pr_ref {21, d4b2b7f…, a10cad9…, M-S1..S9}`，第一个提交 `dfcda6f` 中就已填好，与 `pulls/21` 一致；`state: released`；`method: receipt`。
- **S3 补记（AS:1357–1364）：** 所列的 run、job、check-run ID 与我 S3 核验中的 GET 结果逐项一致。
- **RES-13：** 在第一个提交 `dfcda6f` 中已登记（`live`，`created_at` 12:19:07 `executor_clock`）。`f1cc1c0` 在同一 PR 内把 `created_at` 更正为平台时刻 12:43:05（`platform_event`，等于 activity `45107056262`），并补了 `pr_ref.number: 22`，落实了 R2S3-07 的建议。按 M-S4 合并后保留，现在为 200 `5a74d66`。
- **T3：** AS:1372–1396，观察时刻 12:33:29–12:33:43，7 个字段，覆盖 RES-1..12，无漂移。随 S4 于 14:16:43 进入 `main`，早于期限 2026-10-02 11:48:05。观察内容属 Executor-recorded。
- **RES-1..13 与平台对照（我 14:2x 的 GET）：**
  - RES-2..RES-12 的 11 个 locator，`branches/<b>` 全部 404，与台账 `released` 一致；
  - RES-13 为 200，与 `live` 一致；
  - RES-1（`/workspace/kw001/kos-agent-kit`）存在，与 `live` 一致；
  - `git/matching-refs/heads/` 只有 `main` 与 RES-13，没有未登记的远端分支；
  - `git worktree list` 只有主 worktree，`/workspace/kw001/wt-*` 不存在。

  结论：无漂移。

## 6. 处置计数（§7.4 第 9 项）

- **来源：** `docs/reviews/` 下 18 份落库报告：phase doc round 1–4 × 2、S0b × 2、S1 × 2、S2 × 2、S3 × 2、R1 closeout × 2。
- **方法：** 按 17 类 ID 正则独立提取，包括 R2A、R2D-Q、R2D2-Q、R2D3-Q、R2D4-Q、CO-Q、O、S0B-Q、R2S0b、R2S1、S1-Q、R2S2、S2-Q、R2S3、S3-Q 等，得到 **140 个不同 ID**。
- **比对：** 与 disposition 第 363 行（§6 追加 3）起各表首列的 140 个 ID **完全相等**，两边都没有多出或缺少。
- **open 项：** 带 open 标记的只有“§6 追加 7”中的 R2S3-05、R2S3-06、S3-Q-02（第 639、640、651 行）。它们已被“§6 追加 8”（第 666 行起，第 677–679 行）明示取代，改为 `resolved`。S3-Q-04 的代码部分与 S3-Q-06 的 docstring 为 `carried`，是有效的 M-03 处置。**open 计数为 0**，与 Executor 所记的 140 / 0 相符。
- **S3 报告：** 落库的 Architecture 版 sha256 为 `adc5888fcd511427d7af57bd7701462c26d6e1d78d3beade8ceec52c86f50115`，Quality 版为 `6c4113deea7623a3dd23979266b273a68ea9e986a57cfdc8bddf521f8a96886a`，都与 `/workspace/kos-ws-001-review/` 下的本地文件逐字节相同。
- **我的 R2S3 条件：**
  - **R2S3-01 / 02：** 已在 `test_kos_plan_check.py` 落实。`superseded_uses`（TP:620–636）能识别 `kw.<name>`、模块别名、`from … import`（含别名与 `*`）、`getattr` 字符串这几种形式；`ToolGuardTests`（TP:639–675）对 `kos_plan_check.py` 与 `kos_ledger_check.py` 断言不用被取代的 S2 函数，也不出现 KOS3527 / `remote_head_unverifiable`，并断言 S4 码段内无冲突、退出码只为 1 或 2。满足我的 C-2。S5 / S6 需要把各自的工具加进 `TOOLS`。
  - **R2S3-04：** 缺失的三类用例已补在 TP:791 起的 `PredicateThreeCaseTests`（TP:793–845）。
- **S3-Q-04 的代码部分与 S3-Q-06 的 docstring：** 新 Decision 明写“不覆盖”，状态仍为 carried。这里只作记录，不在本次核验范围内。

## 7. 待裁定：allowlist 中的 AUTH 键补充条目

- **事实：** `7300f24` 对 `tests/fixtures/kos_plan_r2_allowlist.json` 做了两处改动：
  - (i) 在 S4 行加入 `authorized_paths`，列出两个路径，各自注明 `authorization_ref`。这正是 AUTH scope (3) 所写的内容。
  - (ii) 在 `supplements` 下新增键 `AUTH-KOS-WORKSPACE-001-R2-S4-LEDGER-FIX`，含 item 3，`steps: ["S4"]`，`new_file_prefixes` 列出三份新文件：human-seen `1310`、新 PD、新 AUTH。
- **是否超出 scope (3) 的字面：** 超出。scope (3) 只说“S4 行可以列出这两个路径”，第 (ii) 处不在 S4 行，列的也不是这两个路径。但需要看到：
  - 这个 fixture 本身就是 S4 交付物（P:140：`kos_plan_*.json`，含 `kos_plan_r2_allowlist.json`），它的内容属于 S4 文件列，依 R2 AUTH 就可以修改。scope (3) 是对“在 S4 行中列出非 S4 路径”这一点的专门许可，并不禁止 fixture 其他部分的内容；
  - 三份文件的落库本身由 Human 所见原文第 3 节明确要求（“Executor 在 PR #22 中……新建……”）。第 (ii) 处只是把这一要求编码进 fixture，没有在原文之外新增任何权限；
  - 三份文件中，human-seen 那份本来就被 SUPP-1 item 6 的 `docs/product-decisions/human-seen/` 前缀覆盖，条目里重复列出了它。我在合成仓库上验证过：只带 SUPP-1 时，`path_outside_allowlist` 只剩 PD 与 AUTH 两份记录。
- **是否与 [H3] 决策二冲突：** 实质上不冲突。决策二禁止的是用补充条款扩大授权范围，而这个条目不改变任何 Decision 或 AUTH 文本，也不扩大任何授权，内容是 Human 已确认原文第 3 节的机器镜像。但在术语上有风险：它位于 `supplements` 下，又以一个 AUTH ID 为键，以后可能被误读为“该 AUTH 的补充条款”，而这正是决策二想避免的形态。
- **是否权威：** 不权威。按 fixture 的 description，`supplements` 只在显式传 `--supplement` 时才生效；`--assignment-diff` 是辅助证据（P:125、P:§7.4 第 7 项），以 `git diff` 人工核对为准。我在合成仓库上复现了 Executor 的三种结果：两项补充都带时 exit 0（3 条 info）；只带 SUPP-1 时 exit 1（PD 与 AUTH 两份记录越界）；不带补充时 exit 1。
  - 另有一点：PC:456–459、PC:489–497 对 `authorized_paths` 与 `supplements` 中的 `authorization_ref` 只检查是不是以 `AUTH-` 开头，不按 A-01 解析是否存在、是否 active、是否过期。工具完全信任 fixture 文本（R2S4-04）。
- **裁定建议：** **作为记录载体可以接受，不必回退**；建议在下一份处置记录中请 Human 轻量知悉。S7 契约中建议：
  - 把这类条目改名为 `record_placements` 或类似名称，避免与 SUPP-1 一类的补充条款同名；
  - 去掉与 SUPP-1 item 6 重复的 human-seen 路径；
  - 让工具对 `authorization_ref` 做 A-01 解析，至少检查存在、active、未过期，否则报 UNKNOWN。

## 8. 文件范围（`a10cad9` → `1b8aa1c`，18 个文件）

| 文件 | 变更 | 归类 |
|---|---|---|
| `scripts/kos_plan_check.py` | A，+676 | S4 行（P:140） |
| `scripts/kos_workspace.py` | M，+100 / −0，只追加 | S4 行（只追加）。追加内容：`S4_CODES` KOS3303–3312，带冲突检查（KW:1985–2002），以及几个辅助函数 |
| `tests/test_kos_plan_check.py` | A，+845 | S4 行 |
| `tests/fixtures/kos_plan_r2_allowlist.json`、`kos_plan_world.json` | A | S4 行（`kos_plan_*.json`）。allowlist 中的两处改动见 §7 |
| `tests/fixtures/kos_workspace_vrows.json` | M，+2 / −1 | S4 行。追加 `S4` 列表（V-F01-1/2/3/4/6/7）；V-F01-5 与 V-X-1 已在 S2 列表，V-X-5 与 V-MIG-1 已在 S3 列表，TP 的 docstring 中均有引用 |
| `scripts/kos_ledger_check.py` | M，+7 / −3 | 新 AUTH scope (1) |
| `tests/test_kos_ledger_check.py` | M，+62，只追加 | 新 AUTH scope (2) |
| `docs/authorizations/KOS-WORKSPACE-001-R2-S4-ledger-fix.md`、`docs/product-decisions/KOS-WORKSPACE-001-R2-S4-ledger-fix.md` | A | 新 AUTH / Human 所见原文第 3 节（记录落库） |
| `docs/product-decisions/human-seen/2026-10-01-1210-…`、`…-1310-…` | A，原字节 | SUPP-1 item 6 |
| `docs/reviews/…R2-S3-verification-{architecture,quality}.md` | A，原字节 | SUPP-1 item 6 |
| `docs/reviews/…R1-disposition.md`、`…R1-review-index.md` | M，只追加 | SUPP-1 item 6 |
| `docs/assignments/KOS-WORKSPACE-001.md` | M，+201 / −8 | W 加 SUPP-1 item 5：envelope 的 `current_phase`、`updated_at`（14:15:00 ≤ 提交时刻 14:15:21）、ledger rows（RES-12 release_evidence 与 pr_ref、RES-13）；Current Status 3 行；派生表（RES-12、RES-13）；Stage deps R2 行；History 追加 AS:1352–1520 |
| `docs/evidence/KOS-WORKSPACE-001-R2-implementation.md` | M，+127，只追加 | W |

没有越界路径。S4 行要求的 V 行（V-F01-1..7、V-X-1、V-X-5、V-MIG-1）都有测试，§3.3 列出的 S4 相关 token 也都在码表中。

## 9. Findings

| ID | 严重度 | 位置 | 内容 | 建议 |
|---|---|---|---|---|
| R2S4-01 | Minor | LC:603 | `git -C <git_dir> ls-tree --name-only <rev> -- <path>` 的 pathspec 是**相对当前目录**解析的，而 `git show <rev>:<path>` 的路径相对仓库根。`--git-dir` 指向工作树的子目录时，blob 缺失会让 `ls-tree` 去查另一个路径，输出为空，结果被判为“不存在”而返回 `{}`，`--registration` exit 0 静默通过（我的对抗测试 `test_git_dir_subdirectory_missing_blob` 已复现）。这时并没有满足 AUTH 字面“git ls-tree proves the path is absent”。缺省 `--git-dir` 等于 project root 时不受影响 | 改用 `git ls-tree --full-tree --name-only <rev> -- <path>`（已在子目录实测，`--full-tree` 能列出根相对路径），或用 `git cat-file -e <rev>:<path>` 区分；或者在 `--git-dir` 不是仓库顶层（`rev-parse --show-toplevel`）时报 UNKNOWN。`kos_ledger_check.py` 已不在后续任何文件列，需要随 S7 的“`--registration` 少报根因”承接项另行授权处理 |
| R2S4-02 | Minor | box `~/.local/lib/python3.13/site-packages/websockets-17.1.dist-info/`（INSTALLER = `pip`，有 `REQUESTED`）；`~/.local/bin/websockets` | 2026-10-01 12:35:20 有一次 `pip --user` 显式安装了 `websockets 17.1`，落在 S4 工作窗口内（12:19–14:16），与 Executor 写 `klc.keep` / `kw.keep` 的时刻（12:35:24）只差几秒。但证据 L407、L473 写的是“本步未安装任何工具或运行时”，而 Executor 的检查脚本（`s4-work/checks.sh:37`，“worktrees / installs”一节）只列 worktree，不查安装。安装者无法认定，因为 box 由多个 agent 共用；本 reviewer 会话没有执行过任何安装。仓库中没有任何文件引用 websockets，CI 与测试不依赖它 | S5 合并前由 Executor 或 Human 在 History 中说明安装者。若是 Executor 所为，就记为 [H4] S4 条件“不新装”的偏离，并说明影响（我判断对仓库内容无影响）。之后每步的环境检查加上 `pip list --user` 与 uv 的清单及其 mtime |
| R2S4-03 | Minor | PD:15、PD:42；AS:1463–1464 | 新 Decision 的 Human 确认经编排方转述，Human 的逐字回复没有入记录（之前各次 Human 确认都逐字引用了回复，例如 AS:1352）。A-01 链本身可以解析，但“Human 于 13:55 逐字确认”这一事实在仓库中只能凭转述，我无法独立证实 | 在下一个记录 PR（S5）的 History 中追加 Human 的逐字回复，由 Human 或编排方提供原文；或者由 Human 在处置确认中明示认可本记录方式 |
| R2S4-04 | Note | allowlist `supplements` 键；PC:456–459、PC:489–497 | 见 §7。以 AUTH ID 为键的“补充”条目有术语风险；`authorization_ref` 不经 A-01 解析 | 本次接受；S7 改名，去掉重复路径，并对 `authorization_ref` 做 A-01 解析 |
| R2S4-05 | Note | LC:605–607（正则抽取 fence）；KW:2008、KW:2036–2040 | §3.3 要求复用 `kos_validate.py` 的 fence 抽取。磁盘记录走 `load_records_checked`，确实复用了；但 git blob 文本走的是另一套正则：fence 未闭合或缺失时返回 `{}` / `None`（对应 kos_validate 的 KOS2111 或 KOS2103），多个 envelope 时取第一个（对应 KOS2112），也不跳过嵌套在通用 fence 里的 `kos-record`。我的对抗测试中，截断的 fence 返回 `{}` 而不是 unreadable | S7 提供一个基于文本的共用抽取函数（例如重用 kos_validate 的逐行状态机）；fence 未闭合、出现多个、或文件存在但没有 envelope 时，一律按 unreadable 处理 |
| R2S4-06 | Note | KW:102（KOS3517 exit 1）；LC:623–626 | 系统中没有 git、或 `rev-list` 失败时退出 1，不是 2（UNKNOWN）。这在 AUTH“不改退出码”的范围内，已列入 S7 承接（AS:1411–1413 ③） | S7 一并裁定，我的建议是改为 2 |
| R2S4-07 | Note | human-seen `1210`:9–11；disposition:639 | [H4] 原文中第 4–6 项标注的 ID 与我报告中的编号错一位：第 4 项写“R2S3-02/响应体”，实为 R2S3-03；第 5 项写“(R2S3-03)”，实为 R2S3-04；第 6 项写“(R2S3-04)”，实为 R2S3-05。disposition 按内容正确对应（例如第 639 行“R2S3-05 … R2S3-04（必做第 6 项）”） | Human 原文按原字节保存，不改；以后起草原文时按报告编号核对 |
| R2S4-08 | Note | Assignment envelope `authorization_refs`、`kos.planning.authorization_history` | 受 W 限制，新的分步 AUTH 只能经 History 文字链到达，`--lifecycle` 与 validator 都不会解析或检查它（是否过期、是否消费）。与原文第 3 节一致，不算放宽 | S7 契约规定分步 AUTH 的机器可达引用位置（例如 `kos.planning.authorization_history`） |
| R2S4-09 | Note | TL:786 / 794 | 追加的测试位于 main guard 之后，用脚本方式运行时不执行（已披露，与 S3-Q-05 同类） | S7 一并处理 |
| R2S4-10 | Note | — | S5 承接项，见下方列表 | S5 照做（C-1） |

**R2S4-10 的 S5 承接项：**

- 补记 S4 最终 head `5a74d66` 的检查：GitGuardian `110244944694`；run `36823823698`，job `110244954478` / `110244954183`。
- 补记中间提交：`7300f24` 的 run `36823226008`；`57fa0a5` 的 run `36817892635`；`f1cc1c0` 的失败 run `36817586876`。
- 补记 squash `1b8aa1c` 与 push run `36823928363`。
- RES-13 的 `pr_ref` 用非循环来源填为 head `5a74d66…` / merge `1b8aa1c…`。
- 2026-10-02 14:16:43 前完成 T3 reconcile 并进入 `main`。
- RES-13 按 T1 用 `git push origin --delete` 删除，activity 的 `before` 必须等于 `5a74d66…`。
- 把 `AUTH-KOS-WORKSPACE-001-R2-S4-LEDGER-FIX` 标为 `consumed`（原文第 3 节）。
- 同步 `current_phase`（现在仍写“S4 进行中”）。
- 把 `kos_cleanup.py` 加进 `ToolGuardTests.TOOLS`，或在 S5 测试中做同等断言。

## 10. 条件（S5 合并前）

- **C-1：** 完成 R2S4-10 列出的全部承接项。
- **C-2：** 说明 R2S4-02 中那次安装的安装者，并作相应记录；之后每步的环境检查加入安装清单。
- **C-3：** 按 R2S4-03 追加 Human 的逐字回复，或取得 Human 对现有记录方式的明示认可。
- **C-4：** §7 的裁定（作为记录载体接受）写入处置记录，并请 Human 知悉。
- **C-5：** R2S4-01..10 与 Quality 的 S4 findings 按 M-03 处置，§7.4 第 9 项 open 计数为 0。不建 worktree，不新装。

## 11. 非声明

- 我只在本机跑了 Python 3.13，3.10 / 3.12 以 CI job 日志为准。
- 13:55 Human 确认的事实与内容，只能凭原文 sha256 与 Executor 记录的转述，我无法证实。
- RES-12 的删除命令形式、会话时刻、谓词核对的会话输出、T3 与删除后的 reconcile 观察内容、变异核对，都属 Executor-recorded。我核对了平台现状、activity、事件与时序。
- 我没有逐行审阅 `kos_plan_check.py` 的全部 676 行与 `test_kos_plan_check.py` 的全部 845 行。抽查范围是：模式、码表、guard 测试、allowlist 加载与规则合并，以及 `--assignment-diff` 与 `--lifecycle` 在合成仓库上的实际运行。
- R2S4-02 那次安装的安装者我无法认定。worktree 与安装只核对了 box，其他机器不作声明。
- 合成仓库只有两个提交，所以在它上面跑的 `--registration` 结果（exit 0）不能代表真实历史。真实历史的 dogfood 结果只有 Executor 记录（AS:1487–1488）。
- 本报告不接受、不修改、不取代任何 Decision，不签发或消费 AUTH，不授权 merge 或删除，也不认定独立性。

## 12. 已授权 / 待授权 / Blocker

- **已授权（经核对）：**
  - S4 的内容与 merge：`AUTH-KOS-WORKSPACE-001-R2` 的 S4 行加 SUPP-1，以及 `#M-S1..S9`；
  - 两项 ledger 修复与追加的测试：`AUTH-KOS-WORKSPACE-001-R2-S4-LEDGER-FIX`，来源 `PD-…-R2-S4-LEDGER-FIX`（Human 13:55，经转述）；
  - RES-12 删除：`AUTH-KOS-WORKSPACE-001-R2-BRANCH-DELETE` 加 [H4] T1；
  - RES-13 保留为 `live`；
  - S5 在 M-S1..S9 下开始。
- **待授权 / 待 Human：**
  - required-independent 的认定；
  - R2S4-02 安装者的说明；
  - R2S4-03 逐字回复的补录或认可；
  - §7 补充条目的知悉；
  - R2S4-01 的修复授权（`kos_ledger_check.py` 不在后续文件列，S7 或新 Decision 时需要）；
  - S7 承接项（KOS3527、谓词 3 响应体格式、`--registration` 根因与 KOS3517）。
- **Blocker：** 无。
