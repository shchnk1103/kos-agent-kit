# KOS-WORKSPACE-001 R2 phase doc Rev 2：Quality 第二轮复审（窄范围）

- **reviewer_ref：** Grok Bot agent "KOS Quality Reviewer"（agent id `a5c8e452-45a6-436f-bd24-be2a3668c72d`），独立 Quality lane，只读
- **性质：** R-a 第二轮复审，范围窄。只复核 Rev 2 对上一轮 R2D-Q-01..14 与 RC-1..RC-4 的处置，并看 Rev 2 新引入的内容。本文不批准 phase doc，不接受任何 Decision，不签发或消耗 AUTH，也不构成 S0a 的授权
- **被审对象：** `/workspace/kw001/drafts/kos-workspace-001-phase-R2.md`（Rev 2）
  - sha256 `b32c23b09e0702ecab05a8133b33e8aeb4c29b9ee81741230bf4c1363a1e8581` ✓
  - git blob `872933d6d1a49e072a1f8de1e8904c664032ff77` ✓（`git hash-object`）
  - 607 行 ✓，80276 B
- **对照：**
  - Rev 1 `/workspace/kw001/drafts/kos-workspace-001-phase-R2.rev1.md`：sha256 `8dfb66c3134acd19939379e5c8e63f60edd160f8b5532cb95f8552696023ac05` ✓（53217 B）。`diff` 结果为删除 203 行、新增 391 行
  - 上一轮本 lane 报告 `R2-phase-doc-review-quality.md`：sha256 `b561ea38c13bae18b8a12dd9b5deb76b6e63cba8e4245292878ce1e8942653b4` ✓
  - 写回方案 Rev 2 `/workspace/kw001/human-seen/2026-09-30-1320-record-writeback-proposal-rev2.md`：sha256 `48933891bec453d34e48297f4a9e37a5ce5ad21d9d89fc2701fd647ac6ed934b` ✓（954 B，mtime 13:18:16）
  - 被它取代的方案 Rev 1 `2026-09-30-1125-record-writeback-proposal.md`：sha256 `3bcef9f2818b0cdfad2f04b93c498ddebe668ed72d3a887419ecc8a1dc221452` ✓
- **基线：** `main` = `d68d1d6da54c25878b719431c0b487104769337a`，**未移动**。`git fetch` 后 `origin/main` 与 `gh api …/git/matching-refs/heads` 都只显示 `refs/heads/main`
- **日期：** 2026-09-30 13:36（Asia/Shanghai）
- **取数方式：**
  - 本地：`sha256sum`、`git hash-object`、`wc -l`、`diff`、`sed -n` 定位行号（下文 L 表示 Rev 2 的行号，D 表示设计 `d68d1d6:docs/design/kos-workspace-001-resource-ledger-lease-planning.md` 的行号）
  - GitHub 只读 GET（`gh api`，身份 `shchnk1103`）：refs、pulls、events、actions runs、check-runs
  - scratch validator：在 `git archive d68d1d6` 解出的树中运行 `scripts/kos_validate.py`，用完已删除
- **证据等级：**
  - 哈希、行号、GitHub 状态、validator 输出：Quality 复现
  - Human 是否已确认：不可见。据任务说明，Human **尚未**确认方案 Rev 2
- **没能核验：**
  - Architecture 第一轮报告 `R2-phase-doc-review-architecture.md`：只核了哈希 `322c6a1884032ad7d9b88639af815207e3d324f06170168245bac66e0f0a31da` ✓（L40、L607），按规则未读其内容，所以没有核对 R2A-01..14 的处置
  - 方案 Rev 2 实际向 Human 呈现的时间：文件名写 13:20，mtime 是 13:18:16，无法独立核实
  - Human 的任何确认文本：尚不存在
- **独立性：** 与 Executor 或 Architecture lane 没有共享结论。本文只写这一份报告文件，不做 commit、push、PR 或任何 GitHub 写操作

## 结论

**Bounded Pass with conditions（有界通过，附条件）。**

Rev 2 实质性地处理了上一轮的主要问题：
- D:393 已恢复，`merge_evidence` 路径已完全撤除；
- V-TPL-1 已改为真实测试；
- 子步骤文件清单已覆盖各自 V 行所需的测试文件；
- R2 AUTH 已加入 plan 与设计 digest 触发器；
- 新增 §7.4 人工核对清单，并如实把 S0a 写成"不由本文件授权"。

仍有 1 项 Medium 需要在批准前改进 phase doc 字节：R2D2-Q-01，RES-8 的删除谓词在现有授权结构下不可满足，与 E5 冲突。另有 1 项必须由 Human 完成的前置动作：确认写回方案 Rev 2，并在期限前合并 S0a（RC-2）。

条件：
- **C-1**（R2D2-Q-01，Medium）：批准前修订。改动会产生新字节，Rev 3 需要按 §7.3 重新核对。
- **C-2**（RC-2）：Human 逐字确认方案 Rev 2（引用完整 sha256 `48933891…6934b`），S0a 在 **2026-10-01 11:15 +08:00** 前合并。
- **C-3**：Low 项建议在同一次修订里一并处理。它们不单独阻止批准。

## 1. 上一轮 finding 与条件的状态

### 1.1 R2D-Q-01..14

| ID | 原级别 | Rev 2 §12 处置 | Quality 复核状态 | 依据（Rev 2 实文） |
|---|---|---|---|---|
| R2D-Q-01 | Medium | resolved | **resolved** | L177 恢复 D:393：本地分支只有在是 `origin/<default>` 的 ancestor、或有已推送的归档 tag 时才可删。squash 而非 ancestor 且没有 tag 的，进入 `release-failed`（`unmerged_or_unarchived_branch`）。V-L01-15（L314）的正例与反例一致。`merge_evidence` 全文只剩 3 处：L515 D-11 的已否决选项 (b)、L561 §11 的"已撤回"说明、L584 §12。§4.1、所有 V 行、测试文件名、§7.4 和 §8 中都没有它 |
| R2D-Q-02 | Medium | resolved | **partially**（文档侧已就绪，待 Human 确认） | L125 写明 S0a"不由本文件授权"，授权来源是 Human 对方案 Rev 2 的逐字确认（引用完整 SHA-256），不来自 S0b。方案 Rev 2 本身已定义 merge、分支处理和写回内容（见 §4）。但 Human 尚未确认，所以不能记为 resolved（见 R2D2-Q-02） |
| R2D-Q-03 | Low | resolved | **resolved**（另有新缺口 R2D2-Q-05） | L127–136 各步的文件清单已包含所需测试文件：S1 `test_ci_workflow_pins.py`；S2 schemas 测试、vrow 覆盖测试与两个 fixture；S7 `test_kos_contract_registry.py`；S8 `test_kos_templates_scratch.py` 与只追加的 `test_portable_ops_contracts.py`。S7 和 S8 不会再因"清单外文件改动"而停止。新缺口：S3–S6 需要向 `scripts/kos_workspace.py` 追加常量，但该文件不在这几步的清单里 |
| R2D-Q-04 | Low | resolved | **resolved**（残余：个别 V 行判据含糊，见 R2D2-Q-06..10） | V-TPL-1（L346）已是 unittest，文件为 `tests/test_kos_templates_scratch.py`。"报告"类行已按 §3.3 给出退出码。V-L01-10..16 已逐条拆开（L309–315）。V-L01-22 给出 24h 整点边界（L321）。V-L01-24 固定为 18 个 token（L323） |
| R2D-Q-05 | Low | resolved | **resolved** | §5 与 V 行的对应已补齐；§5 计数 43 行 = 39 + 3 + 1（L292），我复算一致 |
| R2D-Q-06 | Low | resolved（§12 L600 自注"部分延后"） | **accepted-deferral**（守卫部分 resolved，归档部分延后） | L173 fstype allowlist（ext4/xfs/btrfs/apfs/hfs，Profile 只能删减）。L179 要求全局可见，`lsof` 退出 1 且 stdout 与 stderr 都为空才算"无占用"。L180 探针不可用时 → V-L01-14。D-12 (a) 严格模式待 Human 选择。归档流程按 L97–101 与 L184 延后到 R2 之外，属明示延后 |
| R2D-Q-07 | Low | resolved | **resolved** | §4.3 T2（L230–232）：删除到写回进 `main` ≤ 24h，否则走 record-only PR。D-1b（L505）把 D:220 的读法交给 Human 选择 |
| R2D-Q-08 | Low | resolved | **resolved** | L461 的 triggers 含 `phase_doc_digest_changed`、`plan_digest_changed`、`design_digest_changed`、`plan_revision_substantive`。L467–469 有 3 个 binding；plan `b5082ead…` 与设计 `921deb99…` 与 `d68d1d6` 上的实际哈希一致 ✓ |
| R2D-Q-09 | Info | resolved | **resolved**（清单有缺口，见 R2D2-Q-03/04） | §2 L93–95 列出 validator 不检查的项。§7.4 第 1–3 项覆盖 decision_source、bindings 非空和 exclusions（含 merge/tag/release） |
| R2D-Q-10 | Info | resolved | **resolved** | S↔V 对应已校正。唯一残余：V-X-1 同时列在 S2、S4、S5 行，但只有一个测试文件（Info，不另立项） |
| R2D-Q-11 | Info | resolved | **resolved** | §11 L536–561 列出新增约定 |
| R2D-Q-12 | Info | resolved | **resolved** | §6.2 第 9 行要求 annotated tag 解引用到 commit 后再比较 |
| R2D-Q-13 | Info | resolved | **resolved** | L5 状态陈述统一为"截至 `d68d1d6`"；README 经 D-7 单列授权（L61、L135） |
| R2D-Q-14 | Info | resolved | **resolved** | S0a 与 §11 #3（L542）的删除时间来自 GitHub 事件，我复核一致（见 §4.3） |

**计数：** resolved 12、partially 1（R2D-Q-02）、open 0、accepted-deferral 1（R2D-Q-06）。

### 1.2 RC-1..RC-4

| 条件 | 内容 | 判定 |
|---|---|---|
| RC-1 | 修复 R2D-Q-01：恢复 D:393，撤除 `merge_evidence` | **满足** |
| RC-2 | S0a 须在期限前获得授权 | **未满足（文档侧就绪，待 Human）**。文档没有预设授权已经存在，期限也已写明。但 Human 的逐字确认尚未发生，S0a 尚未合并 |
| RC-3 | 文件清单、V-TPL-1、退出码（R2D-Q-03/04） | **满足**。残余的 Low 项 R2D2-Q-05..10 不影响此判定 |
| RC-4 | plan 与设计 digest 触发器（R2D-Q-08） | **满足** |

## 2. §7.4 人工核对清单（L424–434）

**完整性：** R2D-Q-09 要求的三项都在：
- decision_source 解析为 accepted：第 1 项；
- bindings 非空：第 2 项；
- merge/tag/release 等 exclusion：第 3 项。

但分支删除 AUTH 只经 `extensions["kos.resource-ledger"].authorization_refs` 引用。KOS2437 与 KOS2402 只作用于顶层 `authorization_refs`，所以这份 AUTH 的状态、action、target、issuer、存在性，validator **全部不检查**。§4 的 scratch 负例证实了这一点。清单只用第 6 项里一句"谓词 6：A-01 解析有效"间接覆盖，没有逐项列出（R2D2-Q-03）。

| # | 项目 | 能否人工判是或否 | 说明 |
|---|---|---|---|
| 1 | 两份 AUTH 的 decision_source 解析为 accepted 的 `PD-KOS-WORKSPACE-001-PHASE-R2` | 能 | 读记录即可 |
| 2 | bindings 非空，且每个 sha 等于 `sha256sum` | **部分能** | 对 phase doc、plan、设计能。分支删除 AUTH 绑定的是"台账快照规范化 digest"（L493），它不是文件。计算它的工具 `--digest` 要到 S3 才交付，而 §7.4 又没有给出手工计算步骤（R2D2-Q-04） |
| 3 | exclusions 包含 §8.1 与 §4.2 的全部 token | 能 | 用 `rg` 逐个检查。§8.1 共 13 个，§4.2 共 11 个（L217–218），两者都含 merge/tag/release |
| 4 | `expires_at` 与 Human 逐字值相等 | 能 | |
| 5 | Assignment 改动限于 W | 能，但要靠阅读 | 需要逐段阅读 `git diff`；S4 之后由 V-F01-7 机检 |
| 6 | 分支删除谓词 1–6 加删除后 404 | 谓词 1–5 能；谓词 6 **未展开** | 另外对 RES-8 而言，谓词 4 和 6 在结构上不可满足（R2D2-Q-01） |

**缺项（建议补入）：**
- 分支删除 AUTH 的 `status: active`、`action == delete_task_remote_branch`、`target`、`issuer_role`、`consumption_state: unconsumed`、`expires_at` 晚于核对时刻；
- 该 AUTH 确实存在，并被 ledger 扩展的 `authorization_refs` 引用；
- 两份 AUTH 的 `supersedes_ref` 都为 null。validator 对错指的 supersedes 会报 KOS2436，这一项可以留给机检，但宜在清单里注明。

## 3. V 行（59 个）

计数复核：
- V-L01-1..26：26
- V-L02-1..13：13
- V-F01-1..7：7
- V-X-1..5：5
- V-MIG-1：1
- V-SCH-1..2：2
- V-REG-1..2：2
- V-TPL-1：1
- V-CI-1：1
- V-COV-1：1

合计 **59** ✓。相对 Rev 1 新增 8 个 V-ID：V-L01-25、V-L01-26、V-F01-7、V-SCH-1、V-SCH-2、V-REG-2、V-CI-1、V-COV-1。

| V-ID | 行 | 执行者 | 判据是否确定 | 计划测试文件 | 判定 |
|---|---|---|---|---|---|
| V-L01-25 | L324 | 共享库；`--branch-delete-check`（S2、S3） | 基本确定。但谓词 4 的 `merge_authorization_unresolved` 应退出 1 还是 2 没有说明：解析失败通常属于 UNKNOWN | `test_kos_workspace_schemas.py`、`test_kos_ledger_check.py`（fake observer） | 可测，含糊点见 R2D2-Q-10 |
| V-L01-26 | L325 | `--registration`（S3） | `registered_late` 确定。"`created_at_source` 在**后续 PR** 中被改"含糊：本地 git fixture 里没有 PR 边界 | `test_kos_ledger_check.py`（本地 git fixture） | **含糊**（R2D2-Q-09） |
| V-F01-7 | L335 | `--assignment-diff`（S4） | W 的输入形式没有定义，也没说工具如何知道当前是第几步（生命周期字段只在 S0b、S1、S10 允许改） | `test_kos_plan_check.py` | **含糊**（R2D2-Q-10） |
| V-SCH-1 | L342 | 共享库（S2） | 确定 | `test_kos_workspace_schemas.py` | 可测 |
| V-SCH-2 | L343 | 共享库（S2） | 枚举检查确定。"method 含命令形式"没有可判定的定义 | 同上 | **含糊**（R2D2-Q-07） |
| V-REG-2 | L345 | 登记表断言（S7） | "无交叉误用"没有定义。按设计，`cleanup_task_resources` 与 `phase_execution` 本来就既是 action 又是 exclusion token，如果按字面要求两列不相交，测试会失败 | `test_kos_contract_registry.py` | **含糊**（R2D2-Q-06） |
| V-CI-1 | L347 | 测试（S1） | 确定：`uses:` 用 40 位 SHA 固定，矩阵含 3.10 | `test_ci_workflow_pins.py` | 可测 |
| V-COV-1 | L348 | 覆盖测试（S2 起各步追加） | 条件"S9 时清单等于全表"随阶段变化，但没给实现方式。S9 的文件清单（L135）又不含 vrows fixture 和覆盖测试 | `test_kos_vrow_coverage.py` | **含糊**（R2D2-Q-08） |

没有完全不可测的新 V 行。上表 4 行判据含糊，均为 Low。

## 4. S0a 与写回方案 Rev 2

### 4.1 哈希

`48933891bec453d34e48297f4a9e37a5ce5ad21d9d89fc2701fd647ac6ed934b` ✓，与 L39、L125 一致。方案声明取代 `3bcef9f2…` 的第 6 项。我复算了 `3bcef9f2…`，确认它对应 11:25 那份方案。

### 4.2 方案是否定义了所需内容

- **merge：** 方案写"纯记录 docs PR，绿了 squash-merge" ✓。
- **分支处理：** 第 6 项写明，head 分支预登记为 RES-8 `live`，合并时保留，由下一个记录 PR（S0b）删除并写回 `released` ✓。这满足 HD2-2 的要求（必须写明删不删）。
- **RES-6 / RES-7 写回：** 第 3 项写明 `released`，附删除时间与 404 证据，并做 reconcile；"必须在 2026-10-01 11:15（UTC+8）前完成" ✓。
- **其他项：** 第 1 项，两份报告按原字节落库；第 2 项，补记 PR #16 的 squash、CI 与 GitGuardian；第 4 项，确认 PLAN-2 `expires_at` = `2026-10-31T23:59:59+08:00`，与 `d68d1d6` 上的记录一致 ✓；第 5 项，引用完整 sha256。
- **注意：** 方案本身**不含**具体时间和 run ID。L125 与 L542 中的这些具体值由 Executor 填入，属于 Executor-recorded。见 §4.3 的复核。

### 4.3 与 GitHub 对照（本轮复核，Asia/Shanghai）

| 项 | GitHub 观察 | 与文档是否一致 |
|---|---|---|
| main | `d68d1d6da54c25878b719431c0b487104769337a`，只有 `refs/heads/main` | ✓ |
| PR #16 / #15 | 都是 closed；head 分别为 `docs/kos-workspace-001-r1-closeout` 与 `docs/kos-workspace-001-r1-record-correction` | ✓ |
| run 36663508674 | `pull_request`，head `f06f060…`，success | ✓ |
| run 36663605257 | `push`，head `d68d1d6…`，success | ✓ |
| check-runs @ `f06f060` | tests success；GitGuardian Security Checks success | ✓ |
| RES-7 分支 | CreateEvent 11:04:31；DeleteEvent 11:15:47 | ✓（L542） |
| RES-6 分支 | DeleteEvent 11:15:48 | ✓（L542） |
| 两个分支的现状 | 都已不存在（matching-refs 只剩 main） | ✓，与 404 证据一致 |

### 4.4 是否预设了授权

- L125 明写 S0a"不由本文件授权"，授权须来自 Human 对方案 Rev 2 的逐字确认 ✓。L393 E5 与 L530 的写法同样是条件式 ✓。
- 但 §12 把 R2A-04（L573）和 R2D-Q-02（L585）都记为 **resolved**。L585 还写"需要的 Human 动作（确认写回方案 Rev 2）在期限前完成"，读起来像这个动作已经完成。状态标注过早，见 R2D2-Q-02（Low）。正文没有据此预设授权。

### 4.5 期限

**2026-10-01 11:15 +08:00** 在 L125、L269、L393、L530 和方案第 3 项中都写明了 ✓。

### 4.6 CO-Q-01 / R2D-Q-02

两项都**仍待 Human 确认**。内容已就绪，但在 Human 逐字确认方案 Rev 2、且 S0a 在期限前合并之前，都不算 resolved。

## 5. scratch validator 复跑（Rev 2 AUTH 字段）

**方法：**
1. `git archive d68d1d6` 解出树，拷贝 templates；
2. 放入 7 份 `KOS-WORKSPACE-001-*` Decision 和 plan-only AUTH；
3. PLAN-2 置为 consumed；
4. 合成一份 accepted 的 `PD-KOS-WORKSPACE-001-PHASE-R2`；
5. 按 L456–488 合成 R2 AUTH：8 个 triggers；3 个 binding（phase doc 用 Rev 2 的 sha，plan 与设计用 L468–469 的值）；13 个 exclusions；issuer、decision_source 按原文；`expires_at` 取占位值 2026-12-31T23:59:59+08:00，因为真实值须由 Human 给出；
6. 按 L490–498 合成分支删除 AUTH：action `delete_task_remote_branch`；binding 为 kind sha256，identity 为 `kos.resource-ledger rows @ KOS-WORKSPACE-001`，digest 用占位值；11 个 exclusions；`supersedes_ref: null`；
7. Assignment 设为 `phase_execution` / `ready`，只把后者挂进 `extensions["kos.resource-ledger"].authorization_refs`，并同步 mirror；
8. 运行 `kos_validate.py --as-of 2026-09-30T13:40:00+08:00 --format json`。

templates 的 profile 是 advisory，诊断以 warning 形式出现，`structural_result` 恒为 pass，所以下面比较的是诊断码。

| 变体 | 诊断（除 KOS2006 的 profile TODO 外） | 结论 |
|---|---|---|
| 基准（Rev 2 字段） | 无 | Rev 2 的 AUTH 形态能通过结构校验；`identity` 带空格和 @ 也被接受 |
| R2 AUTH issuer 改为 `Product Lead` | KOS2437 | 负例有效 |
| R2 AUTH `supersedes_ref` 指向 PLAN-2 | KOS2436 | 负例有效 |
| phase doc binding 用占位 sha | KOS2290 | 负例有效 |
| Assignment action 改为 plan_only | KOS2437 | 负例有效 |
| as-of 2027-01-01 | 两份 AUTH 都报 KOS2293 | 负例有效 |
| 分支删除 AUTH 的 issuer 错误 | **无** | validator 不检查 |
| 分支删除 AUTH 的 status 为 revoked | **无** | validator 不检查 |
| 分支删除 AUTH 的 decision_source 为 `PD-NOPE` | **无** | validator 不检查 |
| 分支删除 AUTH 文件缺失（仍被扩展引用） | **无** | validator 不检查 |

最后四行支持 R2D2-Q-03：在 S3 交付前，分支删除 AUTH 的有效性完全依赖人工核对。

## 6. 新发现

| ID | 级别 | 行 | 问题 | 建议 |
|---|---|---|---|---|
| R2D2-Q-01 | **Medium** | L509（D-5）、L211–214、L221、L393（E5）、L441 | D-5 要求 RES-8 的删除"谓词仍按 §4.2 人工核对"，但 RES-8 没法满足两个谓词。谓词 4 要求 `merge_authorization_ref` 属于 AUTH 所列 merge 授权并解析为 **accepted**，可 S0a 的授权是 History 中记录的 Human 确认，S0a 并不产生 Decision 记录。谓词 6 要求 AUTH 经 A-01 解析有效，可 RES-8 按例外本就没有 AUTH。按 fail-closed，RES-8 不能删，E5"RES-8 已按 T1 删除并写回"也就无法达成，Entry 被文档自身卡住 | 在 D-5 例外里写明替代判据：谓词 4 以 S0a History 中 Human 对 `48933891…` 的逐字确认为 merge 授权；谓词 6 以 Human 在 S0b 批准确认中对 RES-8 删除的逐字明示为授权；两者都写进 receipt。谓词 1、2、3、5 保持不变。或者让 S0a 写入一份 accepted 的 Decision 记录，但这超出方案 Rev 2 的范围，需要 Human 另行同意 |
| R2D2-Q-02 | Low | L573、L585、L599 | R2A-04 与 R2D-Q-02 记为 resolved，但它们依赖的 Human 确认尚未发生。"在期限前完成"容易被读成已完成 | 改为"pending Human confirmation（期限 2026-10-01 11:15 +08:00）"，并更新 L599 的计数 |
| R2D2-Q-03 | Low | L426–434 | §7.4 没有逐项列出分支删除 AUTH 的 A-01 检查：status、action、target、issuer_role、consumption_state、未过期、存在并被扩展引用。scratch 证实这些 validator 全不报 | 在 §7.4 增加一项，逐字段写明，并注明适用范围是 S0b 至 S3 合并前 |
| R2D2-Q-04 | Low | L430、L493 | 第 2 项"sha 等于所绑定文件的 `sha256sum`"不适用于台账快照 digest。它不是文件，而规范化 digest 工具要到 S3 才有 | 给出手工计算法：S0b 基准提交上 envelope `rows` 的规范化 JSON（排序键、UTF-8、无空白）的 sha256，附命令；或者改为绑定该提交上 Assignment 文件的 sha256 |
| R2D2-Q-05 | Low | L147、L129–132 | "S3–S6 只向 `scripts/kos_workspace.py` 常量表追加"，但 S3–S6 的文件清单没有这个文件，§3.1 的停止规则会在这几步触发 | 把 `scripts/kos_workspace.py`（只追加常量表）加进 S3–S6 的清单，或把常量放到各工具自己的模块 |
| R2D2-Q-06 | Low | L345 | V-REG-2 的"无交叉误用"没有定义。`cleanup_task_resources`、`phase_execution` 按设计本来就兼作 action 和 exclusion | 定义为"允许兼用的 token 集合显式列出，此外两列不相交" |
| R2D2-Q-07 | Low | L343 | V-SCH-2 的"method 含命令形式"不可判定 | 改成结构性规则，例如命令只能出现在专用字段，`method` 限定为枚举 |
| R2D2-Q-08 | Low | L348、L135 | V-COV-1 的"S9 时等于全表"没有实现方式。S9 清单没有 vrows fixture 和覆盖测试，如果在 S9 补断言就会触发停止规则 | 规定全量相等断言在 S8 加入（S8 已含 fixture），S9 只运行；或把这两个文件加进 S9 清单 |
| R2D2-Q-09 | Low | L325 | V-L01-26 的"后续 PR"在本地 git 里没有定义 | 定义为：在首次引入该行的 main first-parent 提交之后，main 上任何提交改动了该字段 |
| R2D2-Q-10 | Low | L335、L324 | V-F01-7 没有定义 W 的输入和当前步的来源。V-L01-25 中谓词 4 的退出码有歧义 | 加 `--step <S-id>`，并把 W 做成机器可读；写明 `merge_authorization_unresolved` 的退出码（建议 2，UNKNOWN） |
| R2D2-Q-11 | Low | L105、L443、L495 | record-only 写回 PR 的分支命名没有规定。如果不以 `kos-workspace-001/r2-` 开头，就落在 §8.2 的有界类别之外，不能按分支删除 AUTH 删除 | 规定命名，例如 `kos-workspace-001/r2-rec-<n>-<slug>` |
| R2D2-Q-12 | Info | L516、L547 | 设计行号引用错了一行：No-open-files guard 在 D:396（文中写 D:397，而 D:397 是 Environment clone）；Force 在 D:398（文中写 D:399，而 D:399 是 Orphan） | 更正 |
| R2D2-Q-13 | Info | L125、L542 | 方案 Rev 2 不含具体时间和 run ID，文档中的具体值属于 Executor-recorded。本轮与 GitHub 对照一致 | S0a 的 History 标注值的来源（GitHub events / runs API） |
| R2D2-Q-14 | Info | L173、L131 | fstype allowlist 不含 tmpfs。如果 CI 或开发机的临时目录在 tmpfs 上，cleanup 正例测试会依赖宿主环境 | S5 测试注入 fake mount 探针，并在 V-L01-10 注明 |

新发现计数：Medium 1、Low 10、Info 3。没有发现错误的 SHA 或哈希。L23–24、L31–42、L468–469 中我复算过的哈希全部一致；L40 的 Architecture 报告只核了哈希。安全规则没有被削弱：D:393 已恢复；`--delete-branch` 与 force 仍然禁止（L215、L222）；新的分支删除 action 带有 fixed exclusions 和 fail-closed 谓词。

## 边界声明

- 本文只评审 Rev 2 字节（sha256 `b32c23b0…8581`）。Rev 3 一旦产生，本文结论不能自动沿用。
- 本文不构成 Human 对方案 Rev 2 的确认，不授权 S0a、S0b 或任何分支删除，不批准 phase doc。
- 没有读取 Architecture lane 报告的内容。
- scratch 目录已删除；`repo/` 保留。

## 收尾

- **已授权：** 无新增授权。`main` 仍为 `d68d1d6`；AUTH-PLAN-2 仍为 active / unconsumed，其范围仅限起草 phase doc。
- **待授权：**
  1. Human 逐字确认写回方案 Rev 2（sha256 `48933891bec453d34e48297f4a9e37a5ce5ad21d9d89fc2701fd647ac6ed934b`），并在 **2026-10-01 11:15 +08:00** 前合并 S0a（RC-2、CO-Q-01、R2D-Q-02）；
  2. D-1..D-12 的选择与两份 AUTH 的 `expires_at`；
  3. RES-8 删除例外须在批准确认中明示（D-5）；
  4. Rev 3 修复 R2D2-Q-01 后的 R-a 核对与批准。
- **Blocker：** 目前没有阻止 R-a 继续的硬 blocker。但有两项先决条件：
  - 若 2026-10-01 11:15 +08:00 前 S0a 未合并，E5 不成立，R2 Entry 被阻断；
  - R2D2-Q-01 不修，E5 的"RES-8 已按 T1 删除"在文档内部不可满足，批准前必须修订。
