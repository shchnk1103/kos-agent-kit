# KOS-WORKSPACE-001 R2 R-b（Exit）独立复核：Quality lane

- **Lane：** KOS Quality Reviewer（`a5c8e452-45a6-436f-bd24-be2a3668c72d`，P:461–463），只读。
- **指派：** Human 2026-10-08 14:20 +08:00 原话：“按 FIX-2 处置 G-2 指派 Architecture 与 Quality 两条 lane 做 R-b：冻结输入 main 303e4399e628e7bef7131211effa220703cf3269，只读，范围为 R2 相对 d68d1d6 的全量 diff，核对清单按 G-2。”
- **冻结输入：** `main` = `303e4399e628e7bef7131211effa220703cf3269`（PR #31 F-6 的 squash，单 parent `fe6cb9a8fcb2cb9233b65d58a0a58a3544e142c4`，tree `c6a2682e74fb22012065257e1cf743acc84274ed`，与 F-6 最终 head `cd57f14` 的 tree 相同；author DoubleShy0N，committer GitHub，已签名，2026-10-08 10:27:49 +08:00）。范围：`d68d1d6da54c25878b719431c0b487104769337a..303e439`，15 个 first-parent 提交（PR #17–#31），105 个文件，+35513 / −39。14:22 与 14:38 两次 `git fetch` 核对：`main` 未越过 `303e439`；远端分支只有 `main`、RES-21（`76bac97`）、RES-22（`cd57f14`）。
- **依据：** FIX-2 findings 处置原文（下称 [F2D]，`/workspace/kw001/human-seen/2026-10-04-1705-FIX2-findings-disposition.md`，40799 B，sha256 `4c1c51116c13d1d63bfae0df307e711430bc2a8b9b44320ea43f37ad84f9a316`，使用前重算一致）G-2 核对清单（[F2D]:92–102）与 P:469–470。P = `docs/design/kos-workspace-001-phase-R2.md`（`303e439` 上 sha256 `7e46d4411e407a3ef381417129dc21daf7f91cd11fc837152df44c78cc395b55`，与 R2 AUTH 绑定值一致）。
- **缩写：** AS = `docs/assignments/KOS-WORKSPACE-001.md`；EV = `docs/evidence/KOS-WORKSPACE-001-R2-implementation.md`；CL = `CHANGELOG.md`；WR = `ops/workspace-resources.md`；PL = `ops/planning-lifecycle.md`；PA = `docs/project-adaptation.md`；KW / KLC / KPC / KC / KL = `scripts/kos_workspace.py` / `kos_ledger_check.py` / `kos_plan_check.py` / `kos_cleanup.py` / `kos_lease.py`；TP / TL / TC = `tests/test_portable_ops_contracts.py` / `test_kos_lease.py` / `test_kos_cleanup.py`。除另注外，行号均指 `303e439`。时间均为 +08:00。
- **独立性与环境披露：** 本 lane 与执行线共用同一台 box 与同一个 gh 账号 `shchnk1103`。本复核只用自己的只读 clone `/workspace/kos-ws-001-review/repo`，未触碰 `/workspace/kw001/kos-agent-kit`。只读查看了 `/workspace/kw001/` 下的 human-seen 草案与证据文件（`f6-work/`、`fix2-work/`）。没有阅读、引用或依赖 Architecture lane 的报告与工作目录。`2026-10-08-1418-CL-FIX-decision-auth-draft.md` 的依据表引用了 Architecture 报告，本报告不采用该引用，相关事实均自行核对。

## 结论

**Verdict：Pass with conditions**

R2 相对 `d68d1d6` 的全量 diff 中，冻结路径零差异；`ops/`、`scripts/`、`schemas/`、`templates/`、`tests/`、`.github/` 的每个改动都能对应到授权步骤（S1–S9、FIX-1、FIX-2）。`303e439` 上的验证结果：3.10 / 3.12 / 3.13 各 `Ran 362 tests` OK；`bash tests/run.sh` 通过；hosted CI 通过；reconcile、consistency exit 0；registration 只有已知的 RES-2 阻止项。两项禁令在代码、文档和测试中都没有解除。R2F2-01 是唯一的放宽，其余调用点均为收窄。

本复核没有发现需要新的代码或冻结字节修改的缺陷，因此不判 Fail。按设计，以下各项都要等 S10，冻结输入上尚未完成：CL 更正（CL-FIX）、[F2D] 第 2 节与 G-3 / G-5 / G-6 的 History 记录、R5 清单、报告落库。此外，按真实时间线运行 X6 的 `--timeliness` 退出 1（PR #23 的 T3 逾期，即 T5-REC-1），X6 字面上无法满足，需要 Human 裁定。以上都列为条件（第 5 节），按 P:471–473 由本 lane 以 link / diff / hash 核对。

## 1. 逐项核对（G-2 第 1–10 项）

### 1.1 第 1 项：CL:16 / :27 / :28–29 / :33（S9-Q-03 / R2S9-01 / R2S9-02）

- **冻结输入上的 CL 未更正（预期）。** CL 在 `d68d1d6..303e439` 中只被 S9（`19f61e2`，PR #29）改过。`303e439` 上 CL 为 10370 B，sha256 `7a356a558d63c1ff93a3c23b486b1aadfa4d42d8cba5e70eef403f4357c63906`，blob `c10a73a1beeef03d8d82eb558cdfcc1eb3ca40f0`。CL-FIX 按 [S9D] G-1 与 [F2D] G-7 在 S10 PR 中执行（[F2D]:93、:185），R-b 之后才落地。“更正已在 S10 落地”这一前提在冻结输入上不成立：S10 尚未开出，GET `branches/kos-workspace-001/r2-s10-closeout` 返回 404。
- **CL:16–17 与 CL:33（R2S9-01）：** CL:16 写“`kos.*` extension 版本均为 `1.0-proposed`”。WR:28–31 写明规范值为 `"1.0"`，`"1.0-proposed"` 只经 `--accept-proposed` 读取，带 `non_authoritative`。`schemas/kos-resource-ledger-v1.schema.json`:46–47 的枚举为 `"1.0"`、`"1.0-proposed"`。所以 CL:16 仍不准确；CL:33 的“`1.0-proposed` 的 extension 只在只读模式……”没有交代规范值，同样不完整。
- **CL:27（S9-Q-03 (2)），`tests.yml` 是新文件还是改动：**
  - 相对上一个发布：`git cat-file -e v0.9.0:.github/workflows/tests.yml` 失败（v0.9.0 = `c98b281`，是 `d68d1d6` 的祖先）。该文件由 `5dba7c3`（R1 PR #14）新增，所以相对 `v0.9.0` 是**新文件**。
  - 相对 R2 基线：在 `d68d1d6..303e439` 中为 `M`（只有 S1 `820ae42` 修改）。
  - CL 以发布为基准，CL:27 写“tests.yml 的 action 以 commit SHA 固定，加 `actions/setup-python`”，读来像是改动既有文件，不准确。
  - S1 的 diff 另把 `runs-on: ubuntu-latest` 改为 `ubuntu-24.04`，把 `actions/checkout@v4` 换成按 SHA 固定的 v7.0.1。CL:27 没有提到 `runs-on` 的固定（Info，见 Rb-Q-01）。
- **`tests.yml` 的 SHA 固定：** `.github/workflows/tests.yml`:20–21 为 `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1` 与 `actions/setup-python@5fda3b95a4ea91299a34e894583c3862153e4b97 # v7.0.0`。GET `repos/actions/checkout/git/ref/tags/v7.0.1` → commit `3d3c42e5…`；`repos/actions/setup-python/git/ref/tags/v7.0.0` → commit `5fda3b95…`；两个 commits GET 都存在。40 位 SHA 与注释中的 tag 一致；矩阵 `["3.10", "3.12"]`（:18）。
- **CL:28–29（R2S9-02、S9-Q-03 (1)）：** 只指向“WR 第七节”。该节导语 WR:294–298 与 WR:314、WR:324–326 的措辞早于 FIX-2 合并后的复核（见 1.6），CL 也没有点名 FIX-2 未修复的项。已知限制的指针**不完整**，需 CL-FIX 处理。
- **CL-FIX 草案（`2026-10-08-1418-CL-FIX-decision-auth-draft.md`，21156 B，sha256 `f8ee2db74f53f41ef5bb4f22de458a5c5a704468040e12812983890a99b09f8e`，无效力，待 Human 确认）的事实核对（只核事实，不代为确认）：**
  - 基线 hash 与本复核一致。
  - 第 2.2 节“相对 `v0.9.0` 为新文件”属实。
  - 第 2.3 节的 6 项与 WR §7 的行对应：R2F1-01 → WR:302，R2S5-04 → :303，R2F1-02 → :304，R2F1-03 → :308，R2S6-01 → :309，R2S4-04 改名 → `tests/test_kos_plan_check.py`:556 直接读取 `ALLOWLIST["supplements"]`，R2F2-01 → KPC:422。
  - 不列 R2S8-01 有依据：AT0（`templates/docs/assignments/_template.md`）:120 为 `"number": 1`。
  - 上述内容覆盖 [F2D] G-7 的点名清单。
- **状态：** 冻结输入上未满足（预期）。转为条件 C-1。

### 1.2 第 2 项：D-7

- `d68d1d6..303e439` 对 `README.md` 与 PA 的 diff 均为 0 行。D-7 的 README 一行索引**未交付**。
- PA:39–41 原文未变（仍以 `kos.release-evidence` 作为 `kos.` 前缀的示例，即 R2S7-04 指出的问题）。
- `PD-KOS-WORKSPACE-001-R2-FIX-2`（`docs/product-decisions/KOS-WORKSPACE-001-R2-FIX-2.md`:1、:8、:15）记 X-2 否；AS:2479 同样记 X-2 否。
- **记录间不一致（未在 `main` 上说明）：**
  - 一方：`docs/product-decisions/KOS-WORKSPACE-001-phase-R2-approval.md`:45 记 Human 逐字“README 一行授权”，:64 PR2-2 写明“D-7 中 `README.md` 一行索引**授权**……落在 S9”。
  - 另一方：S8 处置第 4 节第 6 项（box 原文 `2026-10-03-2341-S8-findings-disposition.md`:106）要求“只有在你另行逐字明示 D-7 确认之后才能改”；AS:2252、AS:2371、AS:2443 也按“须另行确认”执行。S9 因此没有改 README。
  - 后一份是 Human 确认的处置，按较晚、较严的规则执行可以接受，但 `303e439` 上没有说明两者的关系。见 Rb-Q-04。
- **状态：** 零 diff 与 X-2 = 否均已确认；记录间不一致见 Rb-Q-04。

### 1.3 第 3 项：R2F2-01（fast path 放宽）与其余调用点

FIX-2 把 `record_envelope_text` 从“第一个 fence + `json.loads`”的正则实现（`19f61e2` 上 KW:2036–2044）改为 KW:2165–2169 的严格实现：只在 `extract_kos_record` 恰好找到一个可读 envelope 时返回，否则返回 `None`。`mask_kos_record`（KW:2172–2193）只在恰好有一个闭合 fence 时才遮蔽。下表逐个核对 `303e439` 上的调用点：

| 调用点 | 返回 `None` 时的行为 | 相对 FIX-2 之前 |
|---|---|---|
| **KPC:422**（`--fast-path`） | 不再判为 `authority_bearing_record`；路径命中 `docs_only_paths` 时判 `docs_only`（KPC:425–426），不报 `fast_path_path_out_of_bounds` | **放宽**（R2F2-01）：两份、嵌套、过深或过大的 authority 记录，由“第一个 fence 是 authority → 越界、退出 1”变为退出 0 |
| KPC:110（`record_files`）→ KPC:267 | 记录不入索引；`record_text` 返回 `""`，`confirmed` 为假，判 `substantive` 并报 `revision_treated_substantive` | 收窄 |
| KPC:539（`--assignment-diff`） | `record_unreadable`，exit 2 | 收窄（原先取第一个 fence 继续比较）；KPC:561 `markdown_sections` 因此在多 fence 时不会被执行到 |
| KPC:637、KPC:662（FIX-2 新增的 AUTH 生命周期字段核对） | 返回“not an authorization record”，路径仍报越界；`mask_kos_record` 不遮蔽时 envelope 行也参与 diff | 收窄（新功能，无更宽的旧行为） |
| KLC:118（`find_record_file`，`19f61e2` 上为 KLC:107–120 的正则） | `ctx.path is None` → `record_unreadable`（KLC:449、:506、:539、:672） | 收窄 |
| KC:587（`check_snapshot`） | `TypeError` → `snapshot_digest_mismatch`（KC:591–593） | 收窄 |
| KC:1129（`kw_record_path`）→ KC:1049–1063 | `assignment_path` 为 `None` → `check_snapshot` 报 `snapshot_digest_mismatch`（KC:583–585） | 收窄 |
| KC:544（`load_at_commit` 的 blob 表） | 记录不入 `blobs`：receipt 链中为 `"(not found)"`、`git_blob: null`（KC:572–578）；记录本身由严格的 `load_records_checked` 另行加载（KC:549）。`assignment_path` 为 `None` 时同上 → `snapshot_digest_mismatch` | 不放宽（只影响展示；授权判定走严格路径） |

`kos_lease.py` 不使用这些函数。KLC:543、KLC:618 直接调用 `extract_kos_record`，不可读时 fail-closed。结论：**KPC:422 是唯一的放宽**，其余调用点都是收窄或中性。

- **已知限制的记录（G-3）：** `303e439` 的 AS / EV / WR / CL 中都没有 R2F2-01 的已知限制记录与补偿控制（全树 `rg 'R2F2-0'` 只命中 AS:546、:2657、:2682–2683 的计数句）。CL-FIX 草案第 2.3 节已列入该项；S10 草案第 3.3 节第 3 项把 G-3 列为待追加。
- **状态：** 代码事实已确认；记录待 S10。转为条件 C-2。

### 1.4 第 4 项：R2F2-03（`--size`）与 archive Decision

- **本 lane 自行运行**（clone 临时 detach 到 `303e439`，14:25:04–14:25:20）：`kos_ledger_check.py --size --accept-proposed --records-root docs/assignments --git-dir . --default-branch origin/main KOS-WORKSPACE-001` → exit 1，KOS3103 `envelope_size_budget`，`envelope_bytes` **53005**，`budget_bytes` 49152，`max_envelope_bytes` 65536。
- **与记录比较：** AS:2676 记“本提交后 53005 字节”，一致。AS:2665 记 `fe6cb9a` 为 52225，与 [F2D] G-4 一致。
- **与预测比较：** [F2D]:138 预测 F-6 合并后“约 53.1 KB”，实测 53.0 KB，在预测内。距 60 KiB 停止线（61440）8435 B，距硬上限 12531 B。
- S10 草案（box，未确认）记录的模拟值为 56112 B，在停止线内，余 5328 B。本 lane 只核对了算术，未复算模拟。
- **archive Decision：** 截至 14:38 未起草（`/workspace/kw001/human-seen/` 中没有该草案）。S10 草案第 174 行、Q-10 把它列为“R2 收尾期间起草”的待办。[F2D] G-4（:145）规定“R-b 期间或与 S10 同时”起草，并规定“archive 生效之前，R2 之后的任何 phase 都不得再登记台账行”。见 Rb-Q-07。
- **状态：** 数值一致；archive Decision 未起草。转为条件 C-5。

### 1.5 第 5 项：R2F2-04 / FIX2-Q-07 / 偏差 (iv)，两项禁令

- **停止项列为已知限制：** WR:302（R2F1-01 / R2S5-02，停止原因写明“须改既有测试”）、WR:304（R2F1-02 未修部分）、WR:308（R2F1-03 未修部分），“前置条件”列均为“**未满足**”。
- **禁令未解除：**
  - **代码：**
    - KL:456 `--adapter` 的 `choices=["fake"]`；唯一的 adapter 是 `FakeAdapter`（KL:199–208），返回 `"performed": False`。
    - KL:843–844：有 UNKNOWN 诊断时不调用 adapter。
    - KC:1179 `--apply` 不接受 `--accept-proposed` / `--as-of`；KC:1182 要求 `--auth`、`--git-dir`、`--snapshot-commit`、`--triggered-by`、`--trigger` 齐全。
  - **文档：** WR:294–298、WR:324–327（“两项禁令均**持续有效**”）；CL:28–29。
  - **测试：** TL:607（`--adapter simctl` 被拒）；TC:686–706（`--apply` 带 `--accept-proposed` 时 exit 64）。
- 禁令的“真实路径”部分是政策约束，不是代码硬限制：`--apply` 在持有有效 `cleanup_task_resources` AUTH 时可以执行。这与 P:79、WR §7 的写法一致，不是缺陷。
- **G-6 逐字明示：** `303e439` 的 History 中没有 [F2D]:171 的逐字句子。AS:2666、AS:2697 有“两项禁令持续有效”，但不是 G-6 原文。待 S10。
- **状态：** 代码、文档、测试三方面都确认禁令未解除；G-6 的记录待 S10。转为条件 C-2。

### 1.6 第 6 项：R2F2-06 (2)–(5)、(7) 与 FIX2-Q-05（过时措辞与死代码，载体 R5）

逐行确认，`303e439` 上各处仍如 [F2D]:98 所述：

| 位置 | `303e439` 上的现状 |
|---|---|
| WR:200 | “原始响应体的 SHA-256 由 FIX-2 在 schema 允许时另加”，FIX-2 已实现（WR:321），措辞过时 |
| WR:278 | “专用 token 的评估由 FIX-2 承接”，FIX-2 已评估（WR:310），过时 |
| WR:294–298 | 导语仍以“FIX-2 承接 / FIX-2 未获确认时”为框架 |
| WR:314 | “**已满足**”早于 FIX-2 合并后的复核（R2F2-06 (1)） |
| WR:324–326 | “FIX-2 合并后两条 review lane 的只读复核尚未进行”，现已进行 |
| WR:332–333 | “AUTH 生命周期迁移……目前都只能人工核对”；R2S5-08 已有字段级核对（WR:317），T0 有 `branch_rewrites`（WR:315），过时 |
| PL:89–90 | “`--assignment-diff` 目前把该 AUTH 文件报为 `path_outside_allowlist`（……由 FIX-2 承接）”，过时 |
| TP:96 | 注释称“defined after the `__main__` guard”，但 guard 现在在 TP:272（文件末尾） |
| KLC:817–819 | `raw_body_sha256` 的 docstring 称“exactly as `gh api --include` returned it”，而输入是已解码的文本 |
| KW:1756 | `_validator_module` 在 `scripts/` 与 `tests/` 中没有调用者（只有 `tests/test_kos_workspace_schemas.py`:654 断言它不被使用），是死代码 |
| KW:2137 | `KOS_RECORD_FENCE` 只为外部导入保留，没有工具使用 |

- L3 / P2 / P5 的冗余见 1.7。
- **History 指针：** `303e439` 上不存在（[F2D]:197 要求的“History 追加一行指针”）。S10 草案第 3.3 节第 3 项列为待追加。
- **状态：** 清单本身完整，所列位置全部属实；指针待 S10。转为条件 C-2。

### 1.7 第 7 项：R2F2-05 / FIX2-Q-02 / FIX2-Q-03（存活变异与 R5 清单）

在 `303e439` 的 `git archive` 副本上复跑（可执行目录 `/workspace/kos-ws-001-review/tmp-rb/mut/`，每个变异体一份新副本；patch 计数 = 1；diff 非空；确认 import 来自副本；Python 3.12.14 `-B`，`PYTHONDONTWRITEBYTECODE=1`，TMPDIR 在 tmpfs）：

- **对照组：** 目标模块 lease 52 / ledger 52 / plan 37 / workspace 40 个测试全部 OK；全量 `Ran 362 tests` OK。
- **变异体：** P7（KPC:620–623 生命周期表加 `active → revoked`）、K5（KLC:933 `== 2` → `>= 2`）、K3（KLC:753 `or {}`）、W2（KW:1825 `startswith`）、W3（KW:1848 `+ 1`）、QK14、L3、P2、P5。无论只跑目标模块还是全量 362 个测试，**全部存活**。
- `fe6cb9a..303e439` 对 `scripts/` 与 `tests/` 零 diff，与 FIX-2 时的结论一致。
- **R5 清单：** `303e439` 上没有 5 个存活变异（KPC:620 的 P7、KLC:933、KLC:753、KW:1825、KW:1848）、“QK14 为 CLI 不可达的防御检查”的定性，以及 L3 / P2 / P5 的冗余说明。WR:314 仍写“QK14 为等价变异”，即 FIX2-Q-03 指出的旧定性。
- **状态：** 变异结论已复现；R5 清单与定性更正待 S10。转为条件 C-2。

### 1.8 第 8 项：R2F2-02（`Co-authored-by: t <t@x>`）

- `git log --format='%H%n%B' d68d1d6..303e439` 中只有一处：**`fe6cb9a8fcb2cb9233b65d58a0a58a3544e142c4`（PR #30 squash）提交信息第 86 行（最后一行）`Co-authored-by: t <t@x>`**。
- `%(trailers:key=Co-authored-by)` 复核在 R2 范围内只得到 `fe6cb9a t <t@x>`。`303e439` 与 F-6 分支的 3 个提交（`0e29dfb`、`87da879`、`cd57f14`）的 author / committer 均为 `DoubleShy0N <761962425@qq.com>`，没有该尾注。
- `d68d1d6` 之前有 10 个提交带其他 `Co-authored-by` 尾注，不在 R2 范围，不计。
- AS:2541（[F2D] 所称 AS:2525 是 `fe6cb9a` 上的行号）“squash merge 时 `main` 上的提交身份不取自分支提交”在 `303e439` 上仍未更正；G-5 的更正记录不在 `main` 上，S10 草案第 3.3 节第 3 项列为待追加。
- **状态：** 位置已确认；记录待 S10。转为条件 C-2。

### 1.9 第 9 项：预算、[S9D] G-2 长期解释、T3 与删除

- **预算表：**
  - AS:2559–2566（FIX-2 PR）：1–12 为 RES-9..20，13 为 RES-21，14 留给 S10，15 留给至多一个 F-6。
  - AS:2662（F-6）：RES-22 为第 15 个名额，S10 = RES-23，合计 15 / 15，不得有第 16 行。
  - BDA `bounded_class.max_rows` 15（`docs/authorizations/KOS-WORKSPACE-001-R2-branch-delete.md`:33）。`303e439` 上前缀 `origin:kos-workspace-001/r2-` 的行共 14 行（RES-9..22），不超限。
- **[S9D] G-2 长期解释：** F-6 首提交预先披露 KOS3102（AS:2660–2661）；下一提交一次写入 `pr_ref`，并完成一次 T0 更正（AS:2670）。本 lane 的 `--registration` 输出 `branch_rewrites` 只有 1 条 `t0_correction`（RES-22，`87da879`，`executor_clock` 11:03:57 → `platform_event` 11:07:01）。
- **T3（[F2D] G-1）：**
  - FIX-2 合并后的 T3 于 2026-10-05 11:03:32 执行，早于期限（AS:2652–2653）。
  - F-6 合并（`merged_at` 2026-10-08 10:27:50）后的 T3 run4 于 10:29:25–10:29:40 在 `main` `303e439` 上执行。本 lane 只读重算 box 文件的 sha256：`reconcile-run4-main.json` `66a37c55…c5e`（exit 0，22 行 `drift: none`）、`consistency-run4-main.json` `720b988f…be7`、`t3-run4.log` `3892b715…b47`，与 S10 草案一致。早于 2026-10-09 10:27:50 的期限，按 D-1b (i) 满足；落库待 S10。
- **删除的 GET 核对（14:28:19）：**
  - RES-8（`docs/kos-workspace-001-r1-writeback`）与 RES-9..20 的 13 个分支，GET `branches/<b>` 均为 404。
  - RES-21（200，`76bac97`）与 RES-22（200，`cd57f14`）按 [F2D] G-1 保留给 S10 删除。
  - `r2-s10-closeout` 为 404（尚未开出）。
  - `git ls-remote` 只有 `main` 与上述两条分支。
  - T2：13 次删除的写回均在 24 h 内进入 `main`（见 1.10 的 `--timeliness`）。
- **状态：** 满足（表的最终更新在 S10 的首提交中）。

### 1.10 第 10 项：X1–X7 证据完整性

- **X1：** `tests/test_kos_vrow_coverage.py` 在全量中通过（362 OK）。
- **X2：**
  - 本地：3.10.21 / 3.12.14 / 3.13.5 各 `Ran 362 tests` OK；`bash tests/run.sh` OK。
  - hosted：`303e439` 的 push run `37717990783` success（tests (3.10) `113118833937`、tests (3.12) `113118834093`）。
  - “R2 最终 `main` commit”是将来的 S10 squash，只能在合并后补记。
- **X3：** `core/`、`schemas/kos-record-v1.schema.json`、`schemas/project-profile-v2.schema.json`、`schemas/project-profile.schema.yaml`、`scripts/kos_validate.py`、`scripts/validate-kos.sh`、`VERSION`（`0.9.0`）的 diff 均为 0 行。
- **X4：** 即本次 R-b。
- **X5：** §5 / §12 的逐行状态由 S10 提供证据指针，冻结输入上无法核对。
- **X6：**
  - S1–S9 与 S0b 的分支行（RES-9..20）均已 `released`，GET 404。RES-21 / RES-22 待 S10。phase exit reconcile 待 S10。
  - **`--timeliness`（本 lane 运行，14:24:49）：** 事件按真实时间线构造：PR #17–#31 的 `merged_at`（GET `pulls/<n>`）、History 中 14 次合并后的 reconcile 时刻、RES-8..20 的删除时刻（receipt）、写回合并时刻（`main` 上首次 `released` 的提交）。共 28 项检查（15 个 T3、13 个 T2），exit **1**，唯一阻止项为 KOS3106 `reconcile_overdue`，`$events[pr_merge 23]`（`from` 2026-10-01 15:39:30，`deadline` 2026-10-02 15:39:30，`done` 2026-10-02 22:04:45）。PR #31 的 T3 尚未到期（未计入 run4 时也未逾期）。
  - 只用 T5-REC-1 之后的事件（PR #24–#31 与 RES-14..20）运行，exit 0。
  - **结论：** exit 0 只能通过省略 PR #23 的事件得到，那样会掩盖一次真实的逾期（约 6 小时 25 分）。这次逾期在 `main` 上已如实披露：AS:1858–1868 有“24h 规则违反”记录，AS:1918 记 T5-REC-1 resolved，EV:891、EV:897 也有记录。X6 字面要求 exit 0 与这一事实冲突，`main` 上没有裁定；只有 S10 草案 Q-2（box）提出了选项。见 Rb-Q-03。
  - 本 lane 在 `303e439` 上加 `--default-branch origin/main` 的其他运行：`--reconcile`（`--discover-remote origin --discover-prefix kos-workspace-001/`）exit 0，22 行 `drift: none`，无 `unregistered`；`--consistency` exit 0，22 行比较。
- **X7：** CL 有 `Unreleased` 条目（CL:6）；没有 `v0.10.0` tag（`ls-remote`）；releases 最新为 v0.9.0。R2A `consumed`、BDA 按 §8.2 处置、squash 汇总都待 S10。

## 2. P:470 的 PL 第 23、5、11 项

- **第 23 项（substantive 统一定义与优先级）：** PL:58–68 合并了 plan 与设计的定义，并规定“按较严格的解读……取并集”。PL:152 把被绑定正文的改写记为已知限制，延后处理。满足。
- **第 5 项（中性词汇）：** PL 第一节（PL:16–27）的 `plan_only`、`source_change`、`phase_execution` 等都是 Kit 的通用词汇，没有产品语义。满足。
- **第 11 项（无 adopter 数据）：**
  - 对 3 份 ops 合同与 5 份模板运行 `rg -i 'shchnk1103|DoubleShy0N|kw001|grok-bot-vm|761962425|/workspace/|tuqu|Xcode|ios-sim'`，PL 与模板 0 命中。
  - WR:350 的 `simulator` 是附录 A 中 non-normative 的通用示例。
  - `ops/contract-registry.md`:288 与脚本 docstring 中的 `PD-/AUTH-KOS-WORKSPACE-001-*` 是 Kit 自身工作记录的出处，不是 adopter 数据；schema `$id` 沿用 `kos-record-v1` 的既有写法。
  - 满足。

## 3. 其他核对

- **全量测试（`303e439`，tmpfs TMPDIR，14:22:28–14:23:13）：** 3.10.21 `Ran 362 tests` OK（43.4 s），3.12.14 OK（42.1 s），3.13.5 OK（34.9 s），无 skip。`bash tests/run.sh`（含 `test_h01_validation.sh`，python3 = 3.13.5）OK，362 个测试。副本中 `.pyc` 为 0。
- **`--registration`：** `--default-branch origin/main --branch origin/kos-workspace-001/r2-rec-2-fix2-t3` → exit 1。唯一阻止项为已知的 KOS3116 `registration_rewritten`（RES-2，`d68d1d6` 上 22:15:00 → 22:22:40，R1 遗留）。`registered_in_first_commit: true`（首提交 `0e29dfb`，merge base `fe6cb9a`）。
  - 披露：第一次调用时我误传了本地分支名 `kos-workspace-001/r2-rec-2-fix2-t3`，本 clone 中没有该本地分支，得到 exit 2（KOS3517 `tool_unavailable` + KOS3419）。这是本 lane 的用法错误，不是工具缺陷，原始输出已保留在本地日志。
- **冻结路径与授权映射：**
  - **零 diff：** `core/`、`schemas/kos-record-v1.schema.json`、两个 Profile schema、`release-evidence-v1`、`scripts/kos_validate.py`、`scripts/validate-kos.sh`、`VERSION`、`README.md`、PA、`AGENTS.md`、`BOOTSTRAP.md`。
  - **有删除行的文件只有 3 个：** `tests.yml`（S1）、AS（W）、`docs/authorizations/KOS-WORKSPACE-001-plan-only-2.md`（S0b，D-3 处置）。
  - **各类改动与授权步骤：**
    - `schemas/` 的 6 个新文件只由 S2 添加。
    - `ops/` 的 3 个新文件由 S7 添加、FIX-2 修改；FIX-2 的 AUTH scope 含 `ops/`。
    - `scripts/` 5 个文件的改动来自 S2–S6（各步文件列）、FIX-1（AUTH-E1-FIX scope 第 (1)–(4) 项等）与 FIX-2。
    - `templates/` 由 S8 改动，FIX-2 修改了其中 2 个（R2S8-01）。
    - `tests/` 与 fixtures 均对应各步文件列或 FIX-1 / FIX-2 的 AUTH；`kos_workspace_vrows.json` 只由 S2–S8 修改，与各步文件列一致。
    - `.github/` 只由 S1 修改。
    - `docs/design/` 只由 S0b 新增 phase doc，此后未变（sha256 与 R2 AUTH 绑定一致）。
    - AUTH 文件的后续改动：S5 改 S4-LEDGER-FIX、S7 改 E1-FIX，都属消费标记。
    - F-6（`fe6cb9a..303e439`）只改 AS 与 EV，AS 的改动均在 W 内：`updated_at`、RES-21 `pr_ref`、RES-22 行、派生表、Next handoff（AS:546）、History 追加；EV 只追加。
  - 逐行 scope 由各步自己的复核负责，本 lane 做了文件级映射与抽查。
- **open 计数：** AS:2682 记 255 + 15 = **270** 个 ID，**open 0**（Human 2026-10-08 10:21 确认 [F2D] 之后）。[F2D] 第 3 节表格恰好 15 行（R2F2-01..07、FIX2-Q-01..08），与计数一致。
- **本 lane 的 FIX-2 报告落库：** `/workspace/kos-ws-001-review/R2-FIX-2-verification-quality.md` 现为 42771 B，sha256 `669eb97596c04d01e96f721190474fa3cc285bba1a2897619f1e28e4084c3f90`，与交付时一致。`303e439` 的树中**没有**任何文件的 sha256 等于该值。按 [F2D] 第 4 节第 1 项，落库在 S10 中进行；S10 草案第 3.1 节列出的源路径、大小与 hash 正确。尚未落库，符合预期。转为条件 C-4。
- **未披露的偏差：** 见 Rb-Q-02、Rb-Q-04。

## 4. Findings

| ID | Severity | 位置（基线 `303e439`，另注者除外） | 事实 | 建议 |
|---|---|---|---|---|
| Rb-Q-01 | Low | CL:16–17、CL:27、CL:28–29、CL:33 | 冻结输入上 S9-Q-03 / R2S9-01 / R2S9-02 仍未更正：版本表述与 WR:28–31 不符；CL:27 读来像是改动既有文件，而 `tests.yml` 相对 `v0.9.0` 是新文件（`v0.9.0` 中不存在，`5dba7c3` 新增）；CL:28–29 只指向导语已过时的 WR §7，没有点名未修项。另：CL:27 没有提 `runs-on: ubuntu-24.04` 的固定（Info）。 | 按 Human 确认后的 CL-FIX 草案在 S10 中执行；本 lane 用 `git diff 303e439..<S10 head> -- CHANGELOG.md` 核对 S9-Q-03 部分（CL:27、CL:28–29）。`runs-on` 是否写入由 Human 决定，不写也不影响本 lane 的核对。 |
| Rb-Q-02 | Low | AS:2683；[F2D] 第 2 节标题（box 原文 :188）与第 4 节第 6 项（:254）；AS:2638–2697 | [F2D] 第 2 节写“有 F-6 时由 F-6 执行 W 内的部分，其余由 S10 执行”。处置于 10:21 确认，F-6 于 10:25 提交 `cd57f14`、10:27 合并。F-6 带了合并事实、env-check-2（6 / 176）、RES-21 `pr_ref` 与 Next handoff；但 G-3 / G-5 / G-6 的明示与接受、R2F2-06 / FIX2-Q-05 指针、R5 清单、FIX2-Q-01 更正、FIX2-Q-03 定性都不在 `main` 上。AS:2683 只写“不在本提交内”，没有说明这偏离了第 2 节的落点。另外，第 4 节第 6 项要求环境清单“到下一次 merge 时刻为止”，但 #31 合并前没有做；这一点只在 S10 草案（box）中披露，`main` 上没有。 | S10 首提交中逐项追加，并写明这些项本应由 F-6 带而推迟的事实与原因；环境清单把 16:13:06 → 10:27:50 作为单独子窗口列出。本 lane 按第 5 节 C-2 以 diff 核对。 |
| Rb-Q-03 | Low | P:454（X6）；AS:1858–1868、AS:1918；EV:891 | 按真实时间线运行 `--timeliness` 得 exit 1（PR #23 T3 逾期，T5-REC-1）。exit 0 只能通过省略 T5-REC-1 之前的事件得到。逾期在 `main` 上已披露，但 X6 字面要求 exit 0，与事实冲突，`main` 上没有裁定。 | S10 merge 前由 Human 裁定 X6 的读法（例如“唯一的阻止项是已登记且已 resolved 的 T5-REC-1，视为满足”），裁定原话记入 History；S10 用完整真实事件运行并记录 exit 1 及原因，不删改事件求 exit 0。 |
| Rb-Q-04 | Info | `docs/product-decisions/KOS-WORKSPACE-001-phase-R2-approval.md`:45、:64；AS:2252、AS:2371、AS:2443；S8 处置（box）:106 | PD-R2 记 Human“README 一行授权”，落在 S9；后来经 Human 确认的 S8 处置又要求另行逐字确认 D-7，S9 因此没有交付。两者关系在 `main` 上没有说明。D-7 零 diff 已确认。 | S10 History 加一句说明：以 S8 处置为准，PR2-2 的授权未在 R2 内使用，README 仍待 D-7。是否在 R2 内交付由 Human 按 [F2D]:330 决定。 |
| Rb-Q-05 | Info | `fe6cb9a` 提交信息第 86 行；AS:2541 | R2 范围内唯一的 `Co-authored-by: t <t@x>` 在 `fe6cb9a` 的最后一行，`303e439` 与 F-6 分支提交没有。AS:2541 的说法不实，G-5 更正尚未落库。[F2D] 引用的 AS:2525 是 `fe6cb9a` 上的行号。 | S10 追加 G-5 更正时同时写明 `303e439` 上的行号（AS:2541）与 `fe6cb9a` 第 86 行；不改写历史。 |
| Rb-Q-06 | Info | 本 lane 的 FIX-2 报告（sha256 `669eb975…3f90`）第 202、241、287 行 | 自我更正：(1) 第 241、287 行写“main 不受影响”不准确，`main` 上的 `fe6cb9a` 提交信息带有该尾注（见 Rb-Q-05）；(2) 第 202 行写“root 7 个文件、box 340 个文件”有误，`env-check-2.log`（sha256 `fdc77c87…a43`）表头为 `root-owned (6)` 与 `box-user-owned and other non-root (176)`，AS:2643 写的 6 / 176 是对的。 | 该报告按原字节落库（不改字节）；本更正随本报告落库，S10 History 加指针。 |
| Rb-Q-07 | Info | [F2D] G-4（:145）；S10 草案 Q-10（box） | archive Decision 截至 14:38 未起草。名额已满（15 / 15），且 archive 生效之前不得再登记台账行，所以 S10 之后的记录事件（S10 自身的 T3 报告、S10 squash 补记、RES-23 删除）暂时没有载体。冻结输入的 `--size` 为 53005 B，距停止线 8435 B。 | 按 G-4，在 S10 merge 前起草 archive Decision（与下一阶段的分支删除 AUTH）交 Human；在此之前 S10 的 T3 报告只存 box 并记 sha256，RES-23 保持如实的 `live`。 |

R2F2-01 的调用点分析（1.3）、两项禁令（1.5）与过时措辞清单（1.6）都与处置结论一致，不另立 finding。

## 5. 条件（M-03；记录类，由本 lane 以 link / diff / hash 核对，P:471–473）

- **C-1（Rb-Q-01）：** CL-FIX 经 Human 逐字确认后在 S10 执行。`git diff 303e439..<S10 head> -- CHANGELOG.md` 只能出现确认文本第 2 节的 4 处修改。本 lane 核对 S9-Q-03 部分。
- **C-2（Rb-Q-02、Rb-Q-05；G-2 第 3、5、6、7、8 项）：** S10 的 History 追加以下内容，本 lane 逐项以 diff 核对：
  - G-3：R2F2-01 的已知限制，补偿控制写明对每个 docs-only 路径运行 `rg -n '^```kos-record'`，有命中即停止。
  - G-6：[F2D]:171 的逐字明示。
  - G-5：更正 AS:2541，并写明 `fe6cb9a` 第 86 行。
  - R2F2-06 / FIX2-Q-05 指针，覆盖 1.6 表中全部 11 处。
  - R5 清单：P7、K5、K3、W2、W3；QK14 定性为 CLI 不可达；L3 / P2 / P5 冗余。
  - FIX2-Q-01 更正与 R2F2-06 (1) 的依据补记。
  - 推迟的事实与原因（Rb-Q-02）。
- **C-3（Rb-Q-03）：** S10 merge 前记录 Human 对 X6 的裁定原话；用真实事件运行 `--timeliness`，记录 exit 与阻止项，不删改事件。
- **C-4：** S10 用 `cmp` 核对报告落库：本 lane 的 FIX-2 报告（42771 B，`669eb97596c04d01e96f721190474fa3cc285bba1a2897619f1e28e4084c3f90`）与本 R-b 报告按原字节落库。
- **C-5（Rb-Q-07）：** archive Decision 在 S10 merge 前起草并交 Human；若 Human 选择不起草，须明示接受“S10 之后的记录事件暂无载体”。S10 每个推送提交与最终 head 都运行 `--size`，记录前后字节数，任何提交若会超过 61440 即停止。
- **C-6：** S10 History 记录 F-6 合并后的 T3 run4（三个文件的 sha256 见 1.9），并记录 Rb-Q-04、Rb-Q-06 的说明或指针。

以上条件都只要求补记、更正或原字节落库，不改冻结的代码字节，不需要新的冻结复核。如果 S10 出现对 `scripts/`、`schemas/`、`ops/`、`tests/`、`templates/` 或 phase doc 的 substantive 修改，则本结论不覆盖，须新的冻结复核（P:473）。

## 6. 本 lane 的副作用与流程披露

- **GitHub（只读）：**
  - `git fetch origin` 两次（14:22、14:38）。本 clone 的 `origin/main` 跟踪引用 `fe6cb9a` → `303e439`，新增跟踪引用 `origin/kos-workspace-001/r2-rec-2-fix2-t3`。
  - `git ls-remote` 两次。
  - GET：`pulls/17`..`31`、16 个 `branches/<b>`、`commits/303e439/check-runs`、`actions/runs?head_sha=303e439`、`releases`、`pulls?state=open`；`actions/checkout`、`actions/setup-python` 的 tag ref 与 commit。
  - 没有任何写入、评论或删除；没有签发或消费 AUTH；没有安装任何东西。
- **本 clone：** 14:25:04–14:25:20 临时 detach 到 `303e439` 运行 reconcile / consistency / registration / size，随后恢复到 `d68d1d6da54c25878b719431c0b487104769337a`。恢复后 `git status --porcelain` 为 0 行，`.pyc` / `__pycache__` 为 0。
- **Python：** 本 lane 直接调用的 Python 全部带 `-B` 与 `PYTHONDONTWRITEBYTECODE=1`。`bash tests/run.sh` 内部调用的 `python3` 不带 `-B`，由环境变量 `PYTHONDONTWRITEBYTECODE=1` 保证不写字节码，事后核对 `.pyc` 为 0。
- **流程偏差（自我披露）：** 两个只读辅助脚本 `walk.py`（逐提交读取台账状态）与 `mkev.py`（构造 `--timeliness` 事件）写在 `/dev/shm/kq-rb/`（noexec tmpfs）上，经 `python3 -B <文件>` 解释执行。这没有执行权限的需要，但不符合“代码只放可执行目录”的字面要求。变异测试与测试副本都在可执行目录 `/workspace/kos-ws-001-review/tmp-rb/` 中。
- **只读查看（未修改）的执行线文件：** `/workspace/kw001/human-seen/`（[F2D]、S8 处置、CL-FIX 草案、S10 草案）；`/workspace/kw001/f6-work/`（run4 三个文件）；`/workspace/kw001/fix2-work/env-check-2.log`。
- **清理：** 本报告交付后删除 `/workspace/kos-ws-001-review/tmp-rb/` 与 `/dev/shm/kq-rb/`，保留 `repo/` 与本报告。

## 7. 收尾

- **已授权：** Human 2026-10-08 14:20 +08:00 的 R-b 指派（只读，冻结输入 `303e439`，范围相对 `d68d1d6`，清单按 G-2）。本 lane 只做了只读核对，并写入本报告这一个文件。
- **待授权：**
  - CL-FIX Decision + AUTH 草案与 S10 执行草案的确认（各自需 Human 逐字确认）。
  - X6 读法的裁定（C-3）。
  - archive Decision 的起草与确认（C-5）。
  - R-b findings 的 M-03 处置。
  - S10 的开分支、merge，以及 RES-21 / RES-22 的删除（需 Human 对 R2 收尾的确认）。
  - D-7 是否在 R2 内交付（默认不交付）。
- **Blocker：** 本 lane 无。S10 Entry 的 E-3 在两条 lane 的 R-b 都 ≥ Pass with conditions 且条件按 M-03 处置后才满足；本报告的条件属于 S10 内的记录类事项，不阻止开出 S10。
