# Phase doc: KOS-WORKSPACE-001 — 阶段 R2（Kit implementation）

> 本文件是拟由一份 phase doc 批准 Decision 以 path + SHA-256 + git blob 绑定的正文，**不含可变状态**。
> 批准状态只由该 Decision 记录；当前阶段状态只由 Assignment envelope `current_phase` 拥有（设计 F-01“状态归属”）。
> 本正文本身不授权任何动作。凡“现状”描述均为“截至 `d68d1d6da54c25878b719431c0b487104769337a`”。

| Field | Value |
|---|---|
| Phase doc ID | `KOS-WORKSPACE-001-PHASE-R2`（文档标识，不是 record ID） |
| Target path | `docs/design/kos-workspace-001-phase-R2.md`（plan Rev 3 “Phase labels and placement”） |
| Assignment | [`KOS-WORKSPACE-001`](../assignments/KOS-WORKSPACE-001.md) |
| Phase | 阶段 R2 — Kit implementation（`R2` 是 plan 局部阶段标签，不是 KOS 2.2 合同 ID `R-02`，也不是 review round） |
| Based on | `main` `d68d1d6da54c25878b719431c0b487104769337a`（PR #16 squash，R1 closeout） |
| Drafting authority | `AUTH-KOS-WORKSPACE-001-PLAN-2`（`plan_only`，只覆盖本文件起草；排除批准、阶段 AUTH 签发、实现、merge、远端分支删除） |
| 拟用记录 ID | 批准 Decision `PD-KOS-WORKSPACE-001-PHASE-R2`；阶段 AUTH `AUTH-KOS-WORKSPACE-001-R2`；分支删除 AUTH `AUTH-KOS-WORKSPACE-001-R2-BRANCH-DELETE`（§8） |

## 0. 绑定输入与参考输入

**被绑定输入**（与 `AUTH-KOS-WORKSPACE-001-PLAN-2` `artifact_bindings` 相同；任一字节变化使本文件需重新评估）：

| Input | Path | Bytes | SHA-256 | Git blob |
|---|---|---|---|---|
| Plan Rev 3（`PD-KOS-WORKSPACE-001-PLAN-REV3`） | `docs/design/kos-workspace-001-plan.md` | 12022 | `b5082eadb93800652cea3937e6b0c7afd4184772bce6656878706a4543829b24` | `c3fbf1ca8048afe6a8dbe133630bcf2240bb4418` |
| 设计 Rev 3（`PD-KOS-WORKSPACE-001-APPROACH-2`） | `docs/design/kos-workspace-001-resource-ledger-lease-planning.md` | 51756 | `921deb99e2020d14c838ab5fe86381d3f7c6acdbc6695c1d0a36004fed37f0b5` | `3e66799b54d8572ac0d2917abfbaf95e97f67065` |

**参考输入**（不绑定）。仓库内文件取自 `d68d1d6`；其余以 SHA-256 识别，截至 `d68d1d6` 尚未落库，按原字节落库的
步骤见 §3（S0a / S0b），落库后的仓库路径以该步骤的 History 条目为准，SHA-256 不变：

| Input | SHA-256 |
|---|---|
| 处置记录 `docs/reviews/KOS-WORKSPACE-001-R1-disposition.md`（§6 第 1–24 项、§6 追加、§6 追加 2） | `76100616fecfbc21a572f3928588a713204ecf028983c7432f9307d07cd583c4` |
| `docs/authorizations/KOS-WORKSPACE-001-plan-only-2.md` | `773f6994cb4c4ef154f6e4403f53d1996219e82ecbd31b8d6470cb58458ce8b4` |
| `docs/product-decisions/KOS-WORKSPACE-001-R1-closeout-decision.md` | `d466d7a30f333b8ba6b52e5504873a13afd8adf7bf671998ac32e825e88fd142` |
| `docs/product-decisions/KOS-WORKSPACE-001-R1-human-decisions-round2.md`（HD2-2 / HD2-5 / HD2-7） | `85c0714ec8ad06f4a830e26e8b4fbc0710eb53d0473d04218f54a1d1a21f2e65` |
| `docs/reviews/KOS-WORKSPACE-001-R1-round2-verification-architecture.md`（§3：跨 action 不用 `supersedes_ref`） | `2f766c4f6b98e3b4e5f4c1416b7b7ae84af6bdef27b66c290ea7ea121219146a` |
| `docs/assignments/KOS-WORKSPACE-001.md` | `26c8401041b5e187f6d59fc61e371bba2c9ff0592c0153d67c2cffc24b0d7899` |
| R1 收尾 Quality 核对（§7 CO-Q-01..05、§8）；S0a 落库 | `2d9f863c8b3a3692cf96880af5a13d1ae45c588462a77a38078304f1329f956f` |
| R1 收尾 Architecture 核对（§3 O-1..O-5）；S0a 落库 | `9e849d7940b9fb14b062322bb30a720ca9667da52dc38d9c1c382472695d1383` |
| 记录写回方案 Rev 2（human-seen 呈现文本，S0a 的授权来源，见 §3） | `48933891bec453d34e48297f4a9e37a5ce5ad21d9d89fc2701fd647ac6ed934b` |
| 本文件 Rev 1 的 R-a Architecture 审阅（R2A-01..14）；S0b 落库 | `322c6a1884032ad7d9b88639af815207e3d324f06170168245bac66e0f0a31da` |
| 本文件 Rev 1 的 R-a Quality 审阅（R2D-Q-01..14）；S0b 落库 | `b561ea38c13bae18b8a12dd9b5deb76b6e63cba8e4245292878ce1e8942653b4` |
| 本文件 Rev 1（R-a round 1 对象） | `8dfb66c3134acd19939379e5c8e63f60edd160f8b5532cb95f8552696023ac05` |
| 本文件 Rev 2（R-a round 2 对象） | `b32c23b09e0702ecab05a8133b33e8aeb4c29b9ee81741230bf4c1363a1e8581` |
| 本文件 Rev 2 的 R-a round 2 Architecture 复审（R2A-15..22）；S0b 落库 | `d020fe1042877c850bbff06aa90c9227243c403ac405736ebfbac143e48c853e` |
| 本文件 Rev 2 的 R-a round 2 Quality 复审（R2D2-Q-01..14）；S0b 落库 | `36bdb3ff182e3cffa8f6ace10b428c696f8e55f24cece054fba1f58459edf310` |
| 本文件 Rev 3（R-a round 3 对象） | `8deb30b83096c57a898bd97bf299f981aa9edf4a69877c6e9a2d88403ff27702` |
| 本文件 Rev 3 的 R-a round 3 Architecture 复核（R2A-23..26）；S0b 落库 | `7f3822007ca97dd00474103c96fa1702a324c6e0cff033f529289dea538c1006` |
| 本文件 Rev 3 的 R-a round 3 Quality 复核（R2D3-Q-01..08）；S0b 落库 | `8487ed7b6e63e1977ad5f7a7edbb3b1221437a57d3cfa73fadbd9a0e8aeadf0e` |

引述审阅立场时使用下列简记，完整 digest 见上表：[A1] = Architecture round 1（`322c6a18…`）、[Q1] = Quality round 1（`b561ea38…`）、
[A2] = Architecture round 2（`d020fe10…`）、[Q2] = Quality round 2（`36bdb3ff…`）、
[A3] = Architecture round 3（`7f382200…`）、[Q3] = Quality round 3（`8487ed7b…`）。简记只用于指代，不作为绑定。
本文件所有 digest 均写完整 64 位（O-2）。代码结构依据 `d68d1d6` 上的 `scripts/kos_validate.py`、
`scripts/validate_release_evidence.py`（`kos.release-evidence` 先例：独立 schema + 标准库 evaluator + fixtures）、
`schemas/`、`templates/` 与 `tests/`（`tests/run.sh` 自动发现 `tests/test_*.py`，现有 72 个 unittest + H-01 shell 测试）。

## 1. Goal、scope 与 non-scope

**Goal**（plan Rev 3 R2）：在 Kit 中实现被接受的 L-01 / L-02 / F-01 合同子集，全部为 opt-in，不改变 validator 默认行为。

**Scope：**

- 两份 ops 合同：`ops/workspace-resources.md`（L-01 / L-02）、`ops/planning-lifecycle.md`（F-01）；
- 合同 ID / extension 命名空间 / action 词汇 / exclusion token / trigger 词汇 / 诊断码登记表（S7）；
- 每个 `kos.*` 命名空间及 host-local lease 文件、报告与 receipt 的 JSON Schema，与标准库参考 evaluator；
- opt-in 工具：`kos-ledger-check`、`kos-plan-check`、`kos-cleanup`、`kos-sim`（lease helper）；dry-run 默认、只读盘点；
- Kit 合同中的窄 action `delete_task_remote_branch` 及其谓词 evaluator（§4.2）；
- Assignment / Authorization / Handoff Snapshot 模板字段，plan / phase 模板；
- fixture tests；CHANGELOG `Unreleased` 条目与 `v0.10.0` minor 候选说明（不改 `VERSION`）；
- 经 D-7 决定后：CI action 以 SHA 固定与 Python 版本固定、`docs/project-adaptation.md` 的最小澄清、`README.md` 一行索引。

**Non-scope：**

- 阶段 R3 / R4（adopter 试点）属于未来 Universe Keyboard 仓库内的 adopter Assignment（HD-5）；Kit 侧不在
  Universe Keyboard 仓库创建或修改任何内容；
- 阶段 R5 只做 Kit 侧收紧（validator advisory、schema minor、extension → 正式字段双读与弃用），不在 R2；
- 不改 `core/`、KOS 2.0 lifecycle / authority、`schemas/kos-record-v1.schema.json`、`scripts/kos_validate.py`、
  `scripts/validate-kos.sh` 的默认行为或 `required`；不实现 Apple / `simctl` 等平台 adapter；
- 不对真实 host 资源执行 `kos-cleanup --apply` 或任何 lease 操作（`env_policy: none`；全部在 fixture 临时目录中）；
- 不交付归档工具，不实现 Ledger archive 机制（§2 大小策略）；
- 不定义 Assignment 终端承载分支（closeout PR 的 head 分支）的规则：它与 L-01 closeout hard gate（D:234–242）的关系须在
  Assignment closeout 前由设计 revision 与新 Approach Decision 解决（R2A-01）；R2 内不出现该情形（R2 之后还有 R5）；
- 不改 `VERSION`，不 tag，不 Release；不迁移任何 Active Assignment 或历史 AUTH / 证据指针。

## 2. 现行 validator 行为（复述并扩充；ARCH-07 / 第 4 项）

来源：`d68d1d6` 源码阅读与 R1 各轮 scratch-root 实测；Architecture 已按源码逐码核对（[A1] §4 “validator 行为表”行）。

| Code / 行为 | 触发 | 对 L-01 / L-02 / F-01 的影响 | R2 对策 |
|---|---|---|---|
| KOS2219 | envelope 任意位置（含 `extensions`）出现归一化后等于 `unknown` / `todo` 的字符串（小写，空白与 `-` 归为 `_`） | 字面占位产生诊断（advisory 模式为 warning，required 模式为 error） | 未解析一律 `null` + `resolution_state: "unresolved"`；schema 禁止这两个字面值（V-SCH-1） |
| KOS2210 / KOS2290 | envelope 顶层或 `authorization` 对象出现未知键 | 不能在 `authorization` 内加 lease / ledger 字段 | 一律放入 `extensions["kos.*"]`，并在 `scope` / `exclusions` 文本镜像 |
| binding kind 枚举 | `artifact_bindings[].kind` 只允许 `commit`/`build`/`archive`/`file`/`sha256` | 无 `environment_lease` kind | 用 `extensions["kos.environment-lease"]`；正式 kind 属 R5 |
| KOS2402 | 顶层 `authorization_refs` 中 ID 不存在 | 悬空 AUTH 引用 | 只引用已签发 AUTH |
| KOS2437 | 被 Assignment 引用的 AUTH 不满足 `status == active`、`action == authorization_action`、`target == record_id`、`issuer_role == product_approver` | 单一 `authorization_action` 使 cleanup / 分支删除 AUTH 不能进顶层引用 | 非阶段 AUTH 只经 `kos.resource-ledger.authorization_refs` 引用；R2 工具对其做等价检查（C-R2-1，V-X-2） |
| KOS2235 | Assignment `authorization_refs` 为空 | 阶段切换时必须同时替换引用 | 批准记录 PR 内原子切换（§7.1 E3） |
| KOS2433 / KOS2436 | `supersedes_ref` 指向不存在的 AUTH，或前后 AUTH action/target 不同、被取代者不是 `superseded`/`revoked` | 跨 action 的阶段切换不能用 `supersedes_ref` | R2 AUTH `supersedes_ref: null`（第 20 项）；`kos-plan-check` 预检（V-F01-4） |
| KOS2293 / KOS2296 | `active` AUTH 已过 `expires_at`；`expires_at <= issued_at` | 过期 AUTH 仍被引用即诊断 | 工具把过期视为不可用（V-X-2） |
| KOS2222 | `updated_at` 晚于 `--as-of` | 验证时刻选择影响结果 | 证据记录写明 `KOS_AS_OF` |
| KOS2243 | Current Status 表 `Status` 与 envelope 不一致 | 取代 / 消费时两处须同步 | 批准记录 PR 的负向对照 |
| KOS2113 / KOS2116 | envelope 超过 Profile `max_envelope_bytes`（模板 65536）；JSON 深度超过 `max_json_depth`（模板 24） | 大台账使整条记录不被解析；行对象嵌套约 6 层 | `--size` 预警；schema 限制嵌套 |
| **缺口：`authorization.decision_source` 不解析** | 只要求非空 string；只有 envelope 顶层 `decision_source` 做路径检查（KOS2403） | A-01 的“解析到 accepted Decision”不被 validator 保证；指向不存在或 `proposed` 的 Decision 均静默（Quality R-a §4 实测） | R2 工具解析并要求 `status: accepted`（V-F01-5）；工具交付前人工核对（§7.4） |
| **缺口：绑定与 exclusions 内容不检查** | `artifact_bindings: []`、删去 `merge`/`tag`/`release` exclusion 均静默（同上实测） | 空绑定或缺 exclusion 的 AUTH 通过 validator | V-F01-2、V-L01-24、V-L01-25；工具交付前人工核对（§7.4） |
| **缺口：extension 内容不解释** | 除 KOS2219、大小、深度外，validator 不读 `extensions` | extension 引用的 AUTH、`kos.planning.plan_ref` 不受检查（ARCH-23） | fail-closed 由 R2 工具承担（V-X-2、V-X-3） |

**台账大小策略（KOS2113；R2A-09）：** `kos-ledger-check --size` 在 Assignment envelope 达到 Profile 上限的 75% 时输出
`envelope_size_budget`（退出 1）。截至 `d68d1d6`，envelope 9242 bytes / 7 行，约 30 行才达 75%；R2 预计约 20 行。
**Ledger archive 机制延后**到确有需要时，届时须满足：归档条目 append-only、不得反归档；envelope 为 canonical（D:127–129），
归档形式为 envelope `archive` 指针（count + 规范化 SHA-256）加外部 `evidence` 记录；`--closeout` 与 `--consistency` 复算归档
digest；Markdown 表说明已归档行的显示方式；存在引用当前快照的未消费 cleanup AUTH 时禁止归档。Kit 参考上限不改。

## 3. 工作分解（子步骤 / PR）

### 3.1 通用规则

- **分支：** 每个子步骤一个 PR、一个分支，命名 `kos-workspace-001/r2-<s-id>-<slug>`；record-only 写回 PR 命名
  `kos-workspace-001/r2-rec-<n>-<slug>`（`<n>` 从 1 递增）（R2A-17、R2D2-Q-11）。S0a 例外：其 ref 以 S0a 第一个推送提交中 RES-8 行
  `locator` 的逐字值为准（建议 `docs/kos-workspace-001-r1-writeback`）。分支行在该分支的**第一个推送提交**中登记（§4.3 T0）。
- **白名单：** 各步“文件”列 + 通用白名单 **W**：
  - `docs/assignments/KOS-WORKSPACE-001.md`，**只允许**改动：envelope `extensions["kos.resource-ledger"]` 与 `updated_at`；
    `## Resource Ledger` 派生表；`## Current Status` 镜像行；`## History` 追加条目；以及表中标明的 lifecycle /
    `current_phase` / `authorization_*` 字段（仅 S0b、S1、S10；S1 只允许 lifecycle `ready → active`，与 §8.1 scope 一致）（R2A-02、R2A-26）；
  - `docs/evidence/KOS-WORKSPACE-001-R2-implementation.md`，只允许追加本步小节。
  record-only 写回 PR 只改 W。出现白名单外的路径或位置即停止（scope 越界）。对本 Assignment，§7.4 的人工核对是权威依据；
  S4 交付后另附 `kos-plan-check --assignment-diff --step <S-id> --allowlist <json>` 的输出作辅助证据（V-F01-7）。
- **每次 merge 前的可核验条件（R2A-06）：** 在该 PR 的 History 条目中记录：全部 check 为 success 的 run ID；
  `git diff --name-only <base>..<head>` 属于白名单且 Assignment 改动限于 W；§6.2 第 5 行冻结路径零差异；本步 V 行测试
  通过；未处置 finding 计数为零（§7.4 第 9 项，D-13 的执行点，R2A-24）；分支处理按 §4.3。任一不满足即停止，改为逐个 PR 请求 Human 授权。
- **revert：** revert PR 的 merge 需要另行写明的授权，不在 D-2 条款内。

### 3.2 子步骤表

| S | 内容 | 文件（另加 W） | Entry | 授权来源 | merge / 分支处理 | V 行 |
|---|---|---|---|---|---|---|
| S0a | **R2 Entry 前置记录事件，不属 R2 实施，也不由本文件授权**：按记录写回方案 Rev 2（`48933891bec453d34e48297f4a9e37a5ce5ad21d9d89fc2701fd647ac6ed934b`）第 1–6 项：两份 R1 收尾核对按原字节落库；补记 PR #16（squash `d68d1d6da54c25878b719431c0b487104769337a`、run `36663508674` / `36663605257`、GitGuardian）；RES-6 / RES-7 写回 `released`（附删除时间与 404 证据，并做 reconcile）；确认 AUTH-PLAN-2 `expires_at`；登记本分支为 RES-8 `live`。History 中具体时间与 run ID 标注取值来源（GitHub events / runs API，`Executor-recorded`）（R2D2-Q-13） | 方案 Rev 2 所列（`docs/reviews/`、`docs/assignments/KOS-WORKSPACE-001.md`） | 无 | **Human 对方案 Rev 2 的逐字确认**（引用其完整 SHA-256），不来自 S0b | 全部 check 绿后 squash-merge；**保留** head 分支（RES-8 `live`，如实）；由 S0b 按 §4.3 T1 删除并写回 | —（记录类） |
| S0b | **批准记录 PR**：本文件落库；`PD-KOS-WORKSPACE-001-PHASE-R2`；`AUTH-KOS-WORKSPACE-001-R2`；（D-5）`AUTH-KOS-WORKSPACE-001-R2-BRANCH-DELETE`；AUTH-PLAN-2 按 D-3 处置；Assignment 切换 `authorization_action` / `authorization_refs` / `kos.planning` / `kos.resource-ledger.authorization_refs`；lifecycle `acknowledged → ready`；处置记录追加 §6 追加 3（CO-Q-01..05、O-1..O-5、R2A-01..26、R2D-Q-01..14、R2D2-Q-01..14、R2D3-Q-01..08 的 M-03 处置）；History 注明 CO-Q-02 ① 的实际时刻；R-a 审阅记录（各轮）按原字节落库；RES-8 按 §4.2 例外删除并写回（T1）；登记本分支 | `docs/design/kos-workspace-001-phase-R2.md`、`docs/product-decisions/`、`docs/authorizations/`、`docs/reviews/`（审阅记录、处置追加、索引追加） | S0a 已合并；R-a 最后一轮（round 4 窄 diff 复核）结论 ≥ Pass with conditions 且针对本文件同一字节；Human 批准确认 | 批准 Decision 所引 Human 逐字确认（含 S0b merge 与分支处理条款）；RES-8 删除见 §4.2 例外、D-5 | squash-merge；保留本分支；由 S1 删除并写回 | —（记录类；§7.4 人工核对清单） |
| S1 | CI 固定（D-7）：`actions/checkout` 与新增依赖 `actions/setup-python` 以 40 位 commit SHA 固定（注释写对应 tag）；`runs-on: ubuntu-24.04`；Python 3.10 / 3.12 矩阵；lifecycle `ready → active` | `.github/workflows/tests.yml`；`tests/test_ci_workflow_pins.py` | S0b 已合并；R2 AUTH `active` | R2 AUTH（`source_change`）；merge：D-2 条款 | 保留；由 S2 删除并写回 | V-CI-1 |
| S2 | Schemas 与共享库（规范化 digest、A-01 解析器、`delete_task_remote_branch` 谓词 evaluator、诊断码与 token 的临时常量表） | `schemas/kos-resource-ledger-v1.schema.json`、`schemas/kos-environment-reservation-v1.schema.json`、`schemas/kos-environment-lease-v1.schema.json`、`schemas/kos-planning-v1.schema.json`、`schemas/kos-lease-file-v1.schema.json`、`schemas/kos-workspace-reports-v1.schema.json`；`scripts/kos_workspace.py`；`tests/test_kos_workspace_schemas.py`；`tests/test_kos_vrow_coverage.py`；`tests/fixtures/kos_workspace_cases.json`；`tests/fixtures/kos_workspace_vrows.json` | S1 已合并 | 同上 | 保留；由 S3 删除并写回 | V-L01-24、V-L01-25（evaluator）、V-L01-27、V-X-1、V-X-2、V-X-3、V-F01-5、V-SCH-1、V-SCH-2、V-COV-1 |
| S3 | `kos-ledger-check`：`--closeout`、`--ready`、`--reconcile`、`--consistency`、`--digest`、`--size`、`--timeliness`、`--registration`、`--branch-delete-check` | `scripts/kos_ledger_check.py`；`scripts/kos_workspace.py`（只追加常量与函数，不改既有签名）；`tests/test_kos_ledger_check.py`；`tests/fixtures/kos_ledger_*.json`；`tests/fixtures/kos_workspace_vrows.json` | S2 已合并 | 同上 | 保留；由 S4 删除并写回（删除依据始终为 §7.4；自 S4 起另附 `--branch-delete-check --accept-proposed` 输出作辅助证据） | V-L01-1、2、7、17、18、19、21、22、23、25（CLI）、26；V-L02-4；V-MIG-1；V-X-5 |
| S4 | `kos-plan-check`（含 `--fast-path`、`--assignment-diff`） | `scripts/kos_plan_check.py`；`scripts/kos_workspace.py`（只追加）；`tests/test_kos_plan_check.py`；`tests/fixtures/kos_plan_*.json`（含 `kos_plan_r2_allowlist.json`，机器可读地镜像 §3.2 与 W；W 与 §8.1 scope 不一致处取较窄者，S1 只放行 lifecycle，R2A-26）；`tests/fixtures/kos_workspace_vrows.json` | S3 已合并 | 同上 | 保留；由 S5 删除并写回 | V-F01-1..7；V-X-1；V-X-5；V-MIG-1 |
| S5 | `kos-cleanup`（dry-run 默认；`--apply` 仅在 fixture 临时目录测试） | `scripts/kos_cleanup.py`；`scripts/kos_workspace.py`（只追加）；`tests/test_kos_cleanup.py`；`tests/fixtures/kos_cleanup_*.json`；`tests/fixtures/kos_workspace_vrows.json` | S4 已合并 | 同上 | 保留；由 S6 删除并写回 | V-L01-3..6、8、9、10–16、20；V-X-1 |
| S6 | `kos-sim` lease helper（fake adapter） | `scripts/kos_lease.py`；`scripts/kos_workspace.py`（只追加）；`tests/test_kos_lease.py`；`tests/fixtures/kos_lease_*.json`；`tests/fixtures/kos_workspace_vrows.json` | S5 已合并 | 同上 | 保留；由 S7 删除并写回 | V-L02-1..3、5..13 |
| S7 | ops 合同与登记表；（D-7）`docs/project-adaptation.md` 最小澄清 | `ops/workspace-resources.md`、`ops/planning-lifecycle.md`、`ops/contract-registry.md`、`docs/project-adaptation.md`；`tests/test_kos_contract_registry.py`；`tests/fixtures/kos_workspace_vrows.json` | S6 已合并 | 同上；`project-adaptation.md` 另需 D-7 | 保留；由 S8 删除并写回 | V-REG-1、V-REG-2 |
| S8 | 模板 | `templates/docs/assignments/_template.md`、`templates/docs/authorizations/_template.md`、`templates/docs/kos/HANDOFF_SNAPSHOT.md`、`templates/docs/plans/_plan_template.md`、`templates/docs/plans/_phase_template.md`；`tests/test_portable_ops_contracts.py`（只追加断言）；`tests/test_kos_templates_scratch.py`；`tests/test_kos_vrow_coverage.py`（加入全量相等断言）；`tests/fixtures/kos_workspace_vrows.json` | S7 已合并 | 同上 | 保留；由 S9 删除并写回 | V-X-4、V-TPL-1、V-COV-1（全量） |
| S9 | 发布说明与索引 | `CHANGELOG.md`（`Unreleased`，含 upgrade impact 与“`v0.10.0` 为候选名”）；（D-7）`README.md` 一行索引 | S8 已合并 | 同上；README 另需 D-7 | 保留；由 S10 删除并写回 | V-COV-1（只运行） |
| S10 | **R2 收尾记录 PR**：各 PR squash commit 与 run ID 汇总；phase exit reconcile；R-b 审阅记录落库与处置；R2 AUTH 标 `consumed`；分支删除 AUTH 按 §8.2 处置；`current_phase` 更新 | `docs/reviews/`、`docs/authorizations/`、`docs/assignments/KOS-WORKSPACE-001.md` | S9 已合并；R-b 结论 ≥ Pass with conditions 且条件已处置 | Human 对 R2 收尾的确认 | 保留；本分支留在台账为如实的 `live`，由下一次记录事件按 §4.3 处理 | —（记录类） |

### 3.3 工具约定（S2–S6 共用）

- 逻辑名 → 文件：`kos-ledger-check` → `scripts/kos_ledger_check.py`，`kos-plan-check` → `scripts/kos_plan_check.py`，
  `kos-cleanup` → `scripts/kos_cleanup.py`，`kos-sim` → `scripts/kos_lease.py`（D-6）。标准库；最低 Python 3.10（D-7）。
- 退出码：`0` 通过（可带 info token）；`1` 至少一个阻止 token；`2` 授权或输入无法解析（`UNKNOWN`，fail-closed）；`64` 用法错误。
  “报告”类结果一律写成“退出 1 + token”或“退出 0 + info token”（R2D-Q-04）。输出为确定性 JSON（键排序），每条诊断含
  `code`、`token`、`path`、`res_id`（如有）。
- 诊断码空间 `KOS3xxx`（D-6；现行 validator 只用 `KOS20xx–KOS24xx`）：`KOS31xx` 台账、`KOS32xx` reservation / lease、
  `KOS33xx` planning、`KOS34xx` extension 与 A-01 解析、`KOS35xx` cleanup 与分支删除守卫。每个 code 对应一个稳定 snake_case
  token。S2 在 `scripts/kos_workspace.py` 中以常量表固定初始分配，S3–S6 只追加（该文件列入 S3–S6 白名单，R2D2-Q-05）；S7 的登记表与常量表由 V-REG-1 双向核对。
  除设计的 18 个 exclusion token 外，至少包括：`clock_skew`、`inventory_changed`、`tool_unavailable`、`orphan_reported`、
  `branch_checked_out`、`registered_late`、`carrier_writeback_overdue`、`reconcile_overdue`、`assignment_change_out_of_bounds`、
  `default_or_protected_branch`、`pr_not_merged`、`remote_head_mismatch`、`repo_mismatch`、`merge_authorization_unresolved`、
  `envelope_size_budget`、`row_not_terminal`、`row_unresolved_field`、`reservation_unresolved`、`cross_action_supersedes`、
  `deletion_time_unknown`、`delete_auth_floor_missing`、`branch_rules_present`（R2D-Q-10）。
- 记录读取：复用 `kos_validate.py` 的 `kos-record` fence 抽取（以 import 方式调用，不修改该文件）；记录根由
  `--records-root` 指定，缺省取 Profile `record_roots`（Kit 仓库无 Profile，dogfood 时显式传 `docs/assignments`、
  `docs/authorizations`、`docs/product-decisions`）。
- 规范化快照 digest（第 1 项）：`rows` 按 `res_id` 字符串的 Unicode 码点序（Python 默认 `sorted`，R2D3-Q-06）排序后，以
  `json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)` 序列化为 UTF-8，取 SHA-256；字符串值
  不做任何改写；schema 禁止浮点数，保证序列化确定。
- A-01 解析器（第 16 项）：对任一 AUTH 引用（顶层或 extension 槽位）检查：存在；`status: active`；`consumption_state` 符合
  消费模型；`action` 等于槽位要求（顶层 = `authorization_action`；`kos.resource-ledger` 槽位 = `cleanup_task_resources` 或
  `delete_task_remote_branch`）；`target` = Assignment ID；`issuer_role` 逐字等于 `product_approver`；
  `authorization.decision_source` 解析到 `status: accepted` 的 Decision；`artifact_bindings` 非空；未过期；`supersedes_ref` 链合规；
  AUTH **与 Assignment** 上所有参与授权解析的 `kos.*` extension（命名空间、`version`、schema）均可解释。任一不满足即
  `UNKNOWN`（退出 2）。extension 引用只是指针，不单独产生授权。
- version：工具只支持 `"1.0"`；`"1.0-proposed"` 只在只读报告模式（含 `--branch-delete-check`）下经 `--accept-proposed` 读取，
  输出标 `non_authoritative: true`，不能作为任何破坏性动作的依据；`kos-cleanup --apply` 永不接受（D-6）。本 Assignment 的记录为
  `"1.0-proposed"` 且不迁移，因此其删除与白名单判定以 §7.4 人工核对为权威依据，工具输出只作辅助证据（R2A-15，D-14）。

## 4. 守卫、分支删除与承载分支规则

### 4.1 `kos-cleanup` 与 lease 的可测判定（第 2、6 项；Q-08、Q-12）

| 守卫 / 规则 | 判定（全部 fail-closed） | token | V 行 |
|---|---|---|---|
| 虚拟 / 外部挂载 | 目标及其全部后代（`os.scandir(follow_symlinks=False)` 递归）`st_dev` 等于 task root 的 `st_dev`；目标内任一 `os.path.ismount` 为真即拒绝；文件系统类型 allowlist 初值：Linux `ext4`、`xfs`、`btrfs`，macOS `apfs`、`hfs`；其余（含 `nfs*`、`smbfs`、`cifs`、`fuse*`、`overlay`、`tmpfs`、`devfs`、`autofs`）拒绝；Profile 只能从 allowlist 删除类型，不能增加 | `virtual_or_foreign_mount` | V-L01-10 |
| 24h 无写入 | 递归 `lstat`，取 `max(st_mtime, st_ctime)`；`now − max < 86400 s` 即命中；任一时间戳晚于 `now + 300 s` → `clock_skew` 拒绝；closeout 豁免仅限 `retention.class == ephemeral` 且 `kind ∈ {derived_data, cache}` 且无 `evidence_refs` | `recent_write_24h`、`clock_skew` | V-L01-4、V-L01-23 |
| symlink / TOCTOU | 登记时 realpath 须在 task root 或已登记 provider 根（provider 根本身须是台账行，D “Task root 约定”）内；`--apply` 时目标本身为 symlink 即拒绝；删除前重新 `lstat` 并比对盘点时的 `(st_dev, st_ino)`；递归删除要求 `shutil.rmtree.avoids_symlink_attacks is True` | `symlink_or_root_escape`、`inventory_changed` | V-L01-3、V-L01-13 |
| dirty / ignored worktree | `git status --porcelain --untracked-files=all` 为空，且 `git status --porcelain --ignored` 无 `!!` 行；非主 worktree；未 locked；以不带 `--force` 的 `git worktree remove` 删除 | `dirty_worktree`、`ignored_files_in_worktree` | V-L01-3 |
| 本地分支（**恢复 D:393**，R2D-Q-01） | 先 `git fetch <remote> <default>` 并记下 commit；只在两种情况下可删：分支是 `<remote>/<default>` 的 ancestor，**或**已推送的归档 tag 指向分支 head；squash 合并后的分支两者都不满足时 `release-failed`；此外分支不得被任何 worktree 检出（`git worktree list --porcelain`），也不是当前 HEAD（R2A-07）；删除用 `git update-ref -d refs/heads/<b> <expected-sha>`（比较后删除，见 §11 第 8 条） | `unmerged_or_unarchived_branch`、`branch_checked_out` | V-L01-3、V-L01-15 |
| 远端分支 | `kos-cleanup` 永不删除远端分支，远端 locator 的行输出 skip | `remote_branch_delete` | V-L01-16 |
| 打开文件（R2D-Q-06） | 调用者 cwd 在目标内即拒绝；Linux 扫描 `/proc/*/fd`，macOS 用 `lsof -n -P -F pn +D <target>`，均含调用者自身；只有**全局可见**时才可判定“无占用”：Linux 需每个 `/proc/<pid>/fd` 均可读（任一 `PermissionError` 即非全局），macOS 需 euid 0；非全局可见 → `tool_unavailable`；`lsof` 退出 1 只有在 stdout 与 stderr 均为空时视为“无匹配”，否则拒绝；报告写 `visibility: global | partial` | `open_files`、`tool_unavailable` | V-L01-4、V-L01-14 |
| 探针不可用（统一归 V-L01-14） | mount、`/proc`、`lsof`、`git` 任一探针缺失、权限不足或输出无法解析 → 拒绝 | `tool_unavailable` | V-L01-14 |
| force | 命令构造器的输出经测试断言不含 `--force`、`-f`、`-D`、`-rf` 等 | `force_flags` | V-L01-12 |
| orphan | task root 下未登记内容只进报告（退出 0 + info token），永不删除 | `orphan_reported` | V-L01-11 |
| 盘点只读 | 盘点前后对 `(path, size, mtime_ns, mode)` 的树快照完全相同 | — | V-L01-6、V-X-5 |
| evidence-hold 原件与归档 | R2 的 `kos-cleanup` 对 `evidence-hold` 原件一律拒绝；D:353–373 的归档—校验—删除流程在 R2 没有执行者，实现延后（§5 第 10 项） | `evidence_hold_original` | V-L01-5 |
| lease 文件 | `~/.kos/leases/<kind>/<id>.json`（`--lease-root` 可覆盖）；schema `kos-lease-file-v1`；未知 `version` 或不合 schema → 拒绝 | `lease_file_invalid` | V-L02-9 |
| TTL / 心跳 | `ttl_seconds ∈ [60, 3600]`，缺省 900；心跳间隔 ≤ `ttl_seconds / 3`；`expires_at = heartbeat_at + ttl_seconds`；只由 owner 续约（owner 元组全等） | `lease_not_owner` | V-L02-7、V-L02-10 |
| owner 身份 | `pid_start_time`：Linux `/proc/<pid>/stat` 第 22 字段换算，macOS `ps -o lstart=`；`boot_id`：Linux `/proc/sys/kernel/random/boot_id`，macOS `sysctl -n kern.boottime`；无法取得 → 不回收 | `lease_owner_identity_unavailable` | V-L02-8、V-L02-13 |
| 移交 | 原 owner（或回收路径）写 transfer offer；新 owner 以 receiver 确认原子接管；不等 TTL；不继承其他授权 | — | V-L02-11 |
| 回收与审计 | 仅当过期且 owner 不存在；reclaim 记录写 `~/.kos/leases/<kind>/_reclaimed/<lease_id>.<UTC 时间>.json`；acquire / 最后一次 renew / release / transfer / reclaim 事件以 `kos-workspace-reports-v1` 输出到 stdout，由记录 writer 追加到 Assignment History 或 `evidence` 记录 | — | V-L02-3、V-L02-12 |

**cleanup receipt（第 24 项，ARCH-03）：** 每次 `--apply` 输出一份 receipt（run ID、AUTH ID、已解析 A-01 链的记录 ID 与 blob、
默认分支 commit、触发者、快照 digest、逐行 `res_id / action / result / token`），schema 见 `kos-workspace-reports-v1`；由 writer
追加到 Assignment History（`json` fence）或提交为 `evidence` 记录。AUTH 保持 `unconsumed`，closeout 最后一次执行后标 `consumed`（V-L01-20）。

### 4.2 `delete_task_remote_branch`（C-R2-2；R2A-03、R2A-15、R2A-17、R2A-21、R2A-23；R2D3-Q-01、R2D3-Q-02）

Kit 合同（S7 `ops/workspace-resources.md`）定义该窄 action，满足设计 D:337–338“须另设 action 与独立 AUTH”。按 [A2] §4.5，它对 Kit
合同属 substantive（新增授权类别），但在设计明示委托之内，须由 Human 在批准 Decision 中逐字采纳（D-5）。

- **AUTH 形态：** `action: delete_task_remote_branch`；`target` = Assignment ID；`issuer_role` = `product_approver`；
  `decision_source` = 授权它的 accepted Decision；非空 `artifact_bindings`（台账快照 digest，`kind: sha256`）；`expires_at` 必填；
  `supersedes_ref: null`；经 `extensions["kos.resource-ledger"].authorization_refs` 引用，不进顶层 `authorization_refs`。
- **scope 与 extension 必须逐字写出并相互一致：** 仓库 `github.com/<owner>/<repo>`；`res_id` 白名单（已存在的行，可为空）；可选的有界
  未来类别（`kind: branch`、`release_trigger: pr_merge`、ref 前缀、行数上限）；所绑定的 merge 授权列表（Decision ID + 条款 ID，或
  Decision ID + PR 号）。
- **执行前谓词（全部满足，任一不满足即不删；除 `UNKNOWN` 外进入 `release-failed`，不得“换个方式删”，D:215–216）：**
  1. 行 `kind: branch`、`state: live`、`release_trigger: pr_merge`，在白名单或有界类别内，且 `owner` 属本 Assignment（`other_task`、
     `row_outside_snapshot_or_bounds`、`path_not_in_ledger`；退出 1）；
  2. 行 locator 的 remote 经 `git remote get-url` 解析后等于 AUTH 所列仓库，ref 名与 locator 逐字相等（`repo_mismatch`；退出 1）；
  3. 该 ref 不是默认分支，不受保护，也不受任何仓库 ruleset 约束：只读 GET 仓库 `default_branch`、分支 `protected: false`、
     `repos/<owner>/<repo>/rules/branches/<b>` 返回 HTTP 200 且为空数组（`default_or_protected_branch`、`branch_rules_present`；退出 1）。
     该 GET 返回 HTTP 403 且 `message` 逐字为 “Upgrade to GitHub Pro or make this repository public to enable this feature.” 时，
     视为“该仓库 ruleset 功能不可用、不可能有 ruleset 生效”的平台证据，本项成立，响应码与原文逐字写入 receipt；其他任何非 200 响应
     （含其他 403、404、5xx）→ `UNKNOWN`（退出 2）（R2D3-Q-01；2026-09-30 13:59 +08:00 只读 GET 实测本仓库 `rules/branches/main`、
     `rules/branches/docs/kos-workspace-001-r1-writeback` 与 `rulesets` 均为该 403）；
  4. 行 `pr_ref{number, head_sha, merge_commit, merge_authorization_ref}` 与托管 API 只读 GET 一致：PR `merged: true`、`head.sha ==
     head_sha`、`merge_commit_sha == merge_commit`（`pr_not_merged`；退出 1）；`merge_authorization_ref` 属于 AUTH 所列 merge 授权并解析为
     accepted（否则 `merge_authorization_unresolved`；退出 2）；
  5. 删除前一刻 `git ls-remote <remote> refs/heads/<b>` 等于 `head_sha`（`remote_head_mismatch`；退出 1）；
  6. AUTH 经 A-01 解析有效，且其 `exclusions` 含下述全部固定下限 token（否则 `UNKNOWN` / `delete_auth_floor_missing`；退出 2）。
- **删除与记录：** `git push <remote> --delete refs/heads/<b>`，不带任何 force 类参数；随后以只读 GET 确认 404，并输出 receipt
  （AUTH 或例外来源、谓词逐项结果与观察值、删除时间、404 证据），由 writer 写入承载 PR 的 History 与行 `release_evidence`，行
  `live → released`。
- **残余竞态（R2A-17 (c)）：** git 没有不带 force 类参数的“比较后删除远端 ref”；谓词 5 与删除之间仍有短暂窗口。缓解：谓词 5 紧接删除
  在同一会话执行；删除后以仓库 activity API 只读 GET `repos/<owner>/<repo>/activity?activity_type=branch_deletion&ref=refs/heads/<b>`
  取该删除记录的 `before`，复核其等于 `head_sha`（DeleteEvent payload 不含 SHA，PR `head.sha` 不能证明删除时 ref 的指向，R2A-23）。
  2026-09-30 13:59 +08:00 实测该端点对本仓库可用：`refs/heads/docs/kos-workspace-001-r1-closeout` 的记录 `before` =
  `f06f0606d730aebf34a8b6cd41922b5018285187`（等于 PR #16 `head.sha`），删除时刻 2026-09-30 11:15:47 +08:00。端点不可用或查不到记录时，
  receipt 写明“事后 SHA 不可验证”，以谓词 5 紧接删除为唯一保障。若 `before` 不等于 `head_sha`，行记 `release-failed`
  （`remote_head_mismatch`），停止并交 Human 处置；不自行恢复分支。
- **固定下限 exclusions（该 action）：** `default_or_protected_branch`、`pr_not_merged`、`remote_head_mismatch`、`other_task`、
  `row_outside_snapshot_or_bounds`、`path_not_in_ledger`、`force_flags`、`cleanup_task_resources`、`merge`、`tag`、`release`（11 个；
  adopter 只能增加）。
- **evaluator 与 V 行：** 谓词在 S2 共享库实现，S3 以 `kos-ledger-check --branch-delete-check <res_id>` 提供（只读；观察值可注入，
  测试用 fake observer）；V-L01-25 覆盖谓词 1–6，V-L01-27 覆盖固定下限。
- **本 Assignment 的删除依据（R2A-15；D-14）：** 本 Assignment 的记录为 `"1.0-proposed"`，且建议不迁移（§9 开放问题 (2)）。因此 R2 全部
  删除（RES-8、S0b、S1–S9 及 record-only 分支）以 §7.4 人工核对为**权威依据**；自 S4 起另附 `--branch-delete-check --accept-proposed`
  的输出作辅助证据（`non_authoritative: true`）。二者不一致即停止。
- **RES-8 一次性例外（R2A-21、R2D2-Q-01；D-5）：**
  - **主来源：** Human 对记录写回方案 Rev 2（`48933891bec453d34e48297f4a9e37a5ce5ad21d9d89fc2701fd647ac6ed934b`）第 6 项（“本 PR 的 head
    分支预登记为 RES-8（live）……由下一个记录 PR（S0b）删除并写回 released”）的逐字确认，记录于 S0a History。批准 Decision 把它记录为对
    D:337–338 的**一次性 Human 例外**；Human 在 S0b 批准确认中逐字明示“授权按 §4.2 例外删除 RES-8”。
  - **范围：** 仓库 `github.com/shchnk1103/kos-agent-kit`；ref = S0a 合并后 `main` 上 RES-8 行 `locator` 的逐字值，批准确认中逐字写出。
  - **替代判据：** 谓词 4 以“S0a PR `merged: true`、`head.sha` 等于 RES-8 登记的 head，加上 S0a History 中 Human 对上述方案 Rev 2 的逐字
    确认”代替 `merge_authorization_ref` 的 accepted 解析；谓词 6 以“Human 在 S0b 批准确认中的逐字明示”代替 AUTH 的 A-01 解析。二者原文
    写入 receipt。谓词 1 的“在白名单或有界类别内”与谓词 2 的“AUTH 所列仓库”，改以本例外的“范围”条目核对（仓库，加上批准确认中
    逐字写出的 ref）；谓词 1 的 `kind`、`state`、`release_trigger`、`owner` 条件与谓词 3、5 不变；这一句原文写入 receipt（R2D3-Q-02）。
  - **时点：** 只在 S0b 全部 check 绿之后、S0b 合并之前执行，删除到 S0b 合并不超过 24 小时（T2）。
  - **失效条件：** S0b 未获批准；方案 Rev 2 被取代或撤回；S0a 未合并；RES-8 远端 head 与登记值不符；批准确认未逐字明示。任一成立时
    RES-8 保持 `live`，另请 Human 授权。
  - **不构成先例：** 此后一切远端分支删除都须经 §4.2 的 AUTH。
- `kos-cleanup` 永不删除远端分支；merge 时永不使用 `--delete-branch`（HD2-2）。

### 4.3 承载分支规则（第 18 项；D-1 (A)）

- **T0 登记：** 分支行在该分支第一个推送提交中登记，`created_at_source: executor_clock`；同一 PR 内可更正为 `platform_event`
  （CreateEvent 时刻），此后不得再改。第一个提交未含该行 → `registered_late`（V-L01-26）。存在但从未登记的分支 / 路径在
  reconcile 报告中为 `recorded_state: null`、`drift: unregistered`（V-L01-21，替代 `not-recorded`）。
- **T1 删除次序：** PR N 合并时保留 head 分支（行仍为如实的 `live`）。PR N+1 的次序为：全部 check 绿 → 执行 §4.2 谓词 →
  删除 N 的分支 → 推送写回提交（`released` + receipt + reconcile）→ 再次全绿 → squash-merge。
- **T2 滞后上界：** 从删除 N 到写回进入 `main` 不得超过 24 小时。若 N+1 预计不能在此期限内合并（例如 check 失败且不能即时修复），
  停止 N+1，并在期限内以 record-only PR（`kos-workspace-001/r2-rec-<n>-<slug>`，只改 W；内容由 R2 AUTH scope 授权，merge 由 D-2 条款授权）
  写回（有 receipt → `released`；无 receipt → `observed_absent`）。`main` 上的不一致只存在于“删除 → 写回合并”这段有界窗口。
- **T3 reconcile：** 每次任务相关 PR 合并后 24 小时内执行 reconcile（D:220）；报告随下一个记录 PR 进入 History（D-1b）。发现台账外删除时，
  写回期限按 D:121–123 **自删除时刻起算**：删除时刻可由平台事件（DeleteEvent、`head_ref_deleted`）观察时用该时刻；不可观察时以观察
  时刻起算，报告写 `deleted_at: null` 与 `deletion_time_unknown`（R2A-18）。写回以 record-only PR 进行。
- **T4 适用范围：** 只适用于非终端承载分支。R2 最后一个 PR（S10）的分支留作如实的 `live`，由下一次记录事件按 T1 处理（其删除不在
  §8.2 AUTH 覆盖内）；Assignment closeout PR 的分支规则不在本文件（§1 Non-scope）。
- **T5 破限处理（R2A-18）：** T2 或 T3 的期限被违反（含 record-only PR 本身逾期）时，在 History 追加一条“24h 规则违反”记录（行、
  应写回时刻、实际时刻、原因），暂停 D-2 的全部 merge 条款，交 Human 处置；按 M-03 登记残余项。
- **可测性：** `kos-ledger-check --timeliness --events <json>`（事件 = 合并、删除、reconcile 的时间戳，由托管 API 只读取得或 fixture
  注入）对 T2 输出 `carrier_writeback_overdue`，对 T3 输出 `reconcile_overdue`，删除时刻未知时附 `deletion_time_unknown`（均退出 1）
  （V-L01-22）。

## 5. carried-forward 映射（无静默丢弃）

“落点”取值：`S<n>` = 在该子步骤实现并由所列 V 行验证；`本文件` = 由本 phase doc 正文定案（批准后生效）；`D-<n>` = Human
决定点；`延后` = 明确推迟并写明原因；`已关闭` = R1 已处置，无 R2 残余。编号 1–24 同处置记录 §6、§6 追加、§6 追加 2。
Rev 1 的 R-a 审阅 finding 另见 §12。

| # | 要求（来源） | 落点 | 验证 / 说明 |
|---|---|---|---|
| 1 | 台账 `rows` 规范化与快照 digest 算法（ARCH-01） | S2、S3 | §3.3；V-L01-8、V-L01-17 |
| 2 | `kos-cleanup` 实现与守卫可测判定、补充 V 行（ARCH-03、Q-12；D:639–640） | S5；§4.1 | V-L01-3..6、10..16 |
| 3 | 每个 `kos.*` 命名空间 JSON Schema 与参考 evaluator（ARCH-06） | S2 | 6 份 schema；parity test；V-SCH-1 |
| 4 | 复述并扩充现行 validator 行为表；台账大小策略（ARCH-07、C7） | 本文件 §2；S3 `--size` | V-L01-19；Ledger archive 机制**延后**（R2A-09，理由见 §2） |
| 5 | ops 合同全文中性词汇（ARCH-10） | S7 | 评审核对项：通用段落不出现 `simulator` 专有参数、UDID、`xcodebuild`、供应商路径；平台示例只在 non-normative 附录 |
| 6 | lease JSON Schema、心跳间隔、reclaim 记录格式与路径（ARCH-11、Q-08） | S2、S6；§4.1 | V-L02-9..13 |
| 7 | Markdown 台账与 envelope 一致性 evaluator（ARCH-13；D:132） | S3 `--consistency` | V-L01-18 |
| 8 | 全 Kit 合同 ID / 命名空间登记表，“合同标识”与“extension 命名空间”分两列（ARCH-15、ARCH-27） | S7；D-6 | V-REG-1、V-REG-2 |
| 9 | 根 Decision Human 确认机制是否推广；长期方案（ARCH-18；D:568–569） | D-9；S7 | 长期方案（Human 独立账号或签名提交）**延后**：属于仓库 / 账号结构，Kit 合同只能建议 |
| 10 | 归档依赖与版本下限（ARCH-19） | D-8；S7 | 格式写入合同；归档—校验—删除流程的**实现延后**到 R5（Kit 参考实现）或 adopter 试点按需（R2D-Q-06），R2 以拒绝方式兜底（V-L01-5） |
| 11 | ops 合同不携带 adopter 数据（ARCH-20） | S7 | 评审核对项；`rg` 检查 `Universe Keyboard`、主机名、GB 数值不出现在 `ops/` |
| 12 | reconcile 工具与 fixture（Q-01） | S3 `--reconcile` | V-L01-7、V-L01-21 |
| 13 | V 行 → 执行者映射固化（Q-02） | 本文件 §6.1 | 全部 V 行有 sub-step、工具与测试文件；V-COV-1 |
| 14 | retention、台账行与 reservation 的 JSON Schema（Q-05、Q-06、Q-09） | S2 | V-SCH-1、V-L02-4 |
| 15 | trigger 词汇表（Q-18、R2-Q-13） | 本文件 §6.3；S7 | V-REG-2 |
| 16 | extension 引用 AUTH 的 KOS2402 / KOS2437 等价检查；fail-closed 扩大到参与授权解析的任何 `kos.*`；extension 引用只是指针；Handoff Snapshot 列出（C-R2-1、ARCH-23） | S2、S3、S4、S8；S7（D-7：`docs/project-adaptation.md` 同步） | V-X-2、V-X-3、V-X-4 |
| 17 | 已合并 PR head 分支删除的 action 形态（C-R2-2、ARCH-21） | §4.2；S2、S3、S7；D-5 | V-L01-25、V-L01-27；V-L01-16 |
| 18 | 承载分支台账规则；写回所需 merge 授权来源（R2-Q-03、Quality RC-4） | §4.3 T0–T5；D-1、D-2 | V-L01-22 |
| 18a | “先建后登记”是否构成漂移（R2V-Q-04） | §4.3 T0 | V-L01-26 |
| 18b | `created_at` 含义与逐行统一（R2V-Q-05(a)；O-5） | S2 schema：`created_at_source ∈ {platform_event, pr_created, executor_clock}` | V-SCH-2 |
| 18c | 命令形式（Executor 陈述）与平台观察分开（R2V-Q-05(b)） | S2 schema：`release_evidence.method`（平台可观察）与可选 `executor_statement` 分列 | V-SCH-2 |
| 18d | RES-6 / RES-7 写回及其记录 PR 授权（CO-Q-01、O-4） | S0a（授权 = Human 对写回方案 Rev 2 的确认） | 截止 2026-10-01 11:15 +08:00 |
| 18e | 未登记行在 reconcile 报告中的取值，替代 `not-recorded`（CO-Q-04） | §4.3 T0；S2 报告 schema | V-L01-21 |
| 19 | 逐条复述 §6 第 1–15 项、ARCH-19 与续列（C-R2-3） | 本表 | [A1] §5：基本满足，缺口列于 R2A-12，已在 Rev 2 补齐 |
| 20 | R2 AUTH：`supersedes_ref: null`、`expires_at`、非空 `artifact_bindings`、AUTH-PLAN-2 处置（C-R2-4 去除 `supersedes_ref` 部分、ARCH-25、R2-Q-06、R2-Q-13） | 本文件 §8；D-3、D-4 | §6.2 第 4 行；Quality R-a §4 已 scratch 复现 |
| 20a | `expires_at` 的决定权（CO-Q-05①、O-1） | D-4；S0a（AUTH-PLAN-2 的值由 Human 在写回方案 Rev 2 第 4 项确认） | R2 AUTH 与分支删除 AUTH 的值由 Human 逐字写出 |
| 20b | HD2-5 核对记录是否需要独立性认定（CO-Q-05②） | §9 开放问题 | 建议不需要；由 Human 决定 |
| 21 | CI 以 SHA 固定 action、固定 Python 版本（C-R2-5、ARCH-26、R2-Q-10） | D-7；S1 | V-CI-1；hosted run |
| 22 | HD2-5 verdict 映射与记录类条件闭环写入 plan 正文（R2-Q-02） | 本文件 §7.3 复述（对 R2 生效）；S7 要求 plan 声明跨 lane 映射 | 写入 **plan Rev 3 正文延后**：plan 字节被 `PD-KOS-WORKSPACE-001-PLAN-REV3` 绑定，只能在下一次 substantive plan revision 进行 |
| 23 | 统一 plan 与设计的 substantive 定义并写明优先级（R2-Q-08） | S7 `ops/planning-lifecycle.md`：统一定义（含 “reviewer”）与“不一致时按较严格解读” | R-b 核对清单项（§7.3）；改写 **被绑定正文延后**（同第 22 项） |
| 24a | “阻止 ready / closed”写成“非零退出并输出 token”（Q-02 Info） | §3.3 退出码约定 | 全部 V 行按此断言 |
| 24b | D:639–640 要求补充的 V 行纳入 R2 Exit | §6.1；§7.2 X1 | V-COV-1 |
| 24c | cleanup 固定下限是否补 `tag`（Q-10） | D-10；S2、S8 | 下限保持 18（V-L01-24）；`tag` 进模板与本 Assignment 的 AUTH |
| 24d | “adopter 声明为普通文档的路径”的声明位置（Q-13） | S7：Profile `extensions["kos.planning"].docs_only_paths`；S4 `--fast-path` | V-F01-6 |
| 24e | receipt schema（ARCH-03） | S2、S5 | V-L01-20 |
| 24f | ARCH-18 长期方案 | 并入第 9 项 | 同第 9 项 |
| CO-Q-02 | ① EV3 运行时间窗与提交时间不符；② ③ human-seen 文件命名时刻；CO-Q-03 呈现文本须带被确认规则所在记录的 digest | ①：S0b History 注明实际时刻；② ③ 与 CO-Q-03：D-9、S7 回退规则；E2 要求被确认规则所在记录的 digest（§7.1） | 文件名用呈现时刻，保存 mtime 另记；呈现文本写完整 64 位 digest |
| O-2 | digest 写完整 64 位 | 本文件（全文遵守）；S7 规则 | — |
| O-3 / O-5 | A-5 措辞；`created_at` 语义 | O-3 无动作（note）；O-5 由 18b 承接 | — |
| ARCH-22 / R2-Q-07 | 设计 Rev 1 原字节落库 | 已关闭（RC-3，HD2-4） | 无 R2 残余 |
| ARCH-24 | proposed Decision 接受机制 | 已关闭（RC-4，A-1..A-4，CO-2） | 无 R2 残余 |
| A-5 / R2-Q-14 | HD-5 与 PA3 的双重来源 | 已关闭（PA3 A-5；[Q1] §1 R2-Q-14 行：R2 无残余） | 无 R2 残余 |
| R5 | extension → 正式字段（含 `environment_lease` binding kind）双读与弃用；validator advisory；可选 PR/CI 检查 | **延后到阶段 R5** | plan Rev 3 R5 Deliverables；R2 不改 validator 默认行为 |

计数：本表共 43 行，覆盖编号项 1–24（C-R2-1..5 = 第 16、17、19、20、21 项，ARCH-19 = 第 10 项，Q-18 = 第 15 项，
ARCH-27 并入第 8 项）、R1 收尾两份核对的追加项、3 个已关闭项与 R5 承接。39 行在 R2 内落地（子步骤、本文件或 D 决定点；
20b 为 Human 决定），其中 5 行含部分延后（第 4 项 Ledger archive 机制、第 9 项长期方案、第 10 项归档流程实现、第 22 与第 23 项的
被绑定正文改写）；3 行已关闭；1 行整体延后（R5）。延后均写明原因，无静默丢弃。

## 6. 验证计划

### 6.1 V 行 → 执行者 → 测试（Q-02）

执行者均为 R2 交付的 opt-in 工具、共享库或 `tests/` 中的断言；不需要 validator advisory。设计 Rev 3 的 22 行保留原 ID 与期望。
依赖 D 选择的行按本文件建议写出期望；批准 Decision 若选择其他选项，须写出对应期望值（R2D-Q-04）。

| V 行 | 输入 → 期望（摘要） | 执行者 | S | 测试文件 |
|---|---|---|---|---|
| V-L01-1 / 2 | 终态行 → 退出 0；`live` / `observed_absent` / `release-failed` / 未解析 → 退出 1 + `row_not_terminal` / `row_unresolved_field` | `kos-ledger-check --closeout` | S3 | `test_kos_ledger_check.py` |
| V-L01-3 / 4 / 5 / 6 / 8 / 9 | 设计原行（dirty、ignored、未合并、台账外、symlink；24h、打开文件；evidence-hold；盘点只读；快照外 / digest 不符；无 A-01 链） | `kos-cleanup` | S5 | `test_kos_cleanup.py` |
| V-L01-7 | 台账外删除后 reconcile → 退出 1 + 漂移，建议 `observed_absent`，不直接 `released` | `--reconcile` | S3 | `test_kos_ledger_check.py` |
| V-L01-10 | 目标含挂载点 / `st_dev` 不同 / fstype 不在 allowlist → `release-failed` + `virtual_or_foreign_mount`；测试注入 fake mount 探针，不依赖宿主文件系统（如 tmpfs 上的临时目录）（R2D2-Q-14） | `kos-cleanup` | S5 | `test_kos_cleanup.py` |
| V-L01-11 | 未登记内容 → 退出 0 + `orphan_reported`，文件仍在 | `kos-cleanup` | S5 | 同上 |
| V-L01-12 | 全部构造的命令不含 force 类参数 | `kos-cleanup` | S5 | 同上 |
| V-L01-13 | 盘点与删除之间替换为 symlink 或 `(st_dev, st_ino)` 改变 → `release-failed` + `inventory_changed` | `kos-cleanup` | S5 | 同上 |
| V-L01-14 | 任一探针缺失、权限不足、可见范围非全局、`lsof` 退出 1 且有输出 → `release-failed` + `tool_unavailable` | `kos-cleanup` | S5 | 同上 |
| V-L01-15 | ancestor → 可删；squash 合并（非 ancestor）且无归档 tag → `unmerged_or_unarchived_branch`；有已推送归档 tag → 可删；被 worktree 检出或为当前 HEAD → `branch_checked_out` | `kos-cleanup` | S5 | 同上 |
| V-L01-16 | 远端 locator 行 → skip + `remote_branch_delete`，无网络写 | `kos-cleanup` | S5 | 同上 |
| V-L01-17 | 键序 / 空白不同的等价 `rows` digest 相同；任一值变化 digest 不同 | `--digest` | S3 | `test_kos_ledger_check.py` |
| V-L01-18 | Markdown 表与 envelope 不一致（值、缺列未声明）→ 退出 1 | `--consistency` | S3 | 同上 |
| V-L01-19 | envelope ≥ 75% 上限 → 退出 1 + `envelope_size_budget` | `--size` | S3 | 同上 |
| V-L01-20 | 每次 `--apply` 产生合 schema 的 receipt；AUTH 在中间执行后仍 `unconsumed` | `kos-cleanup` | S5 | `test_kos_cleanup.py` |
| V-L01-21 | 存在但未登记的分支 / 路径 → 退出 1，`recorded_state: null`、`drift: unregistered` | `--reconcile` | S3 | `test_kos_ledger_check.py` |
| V-L01-22 | T2：删除 → 写回合并 > 24h → `carrier_writeback_overdue`；T3：reconcile 晚于合并 + 24h → `reconcile_overdue`；台账外删除的写回晚于**删除时刻** + 24h → `carrier_writeback_overdue`，删除时刻未知时以观察时刻计并附 `deletion_time_unknown`；边界 = 24h 整通过 | `--timeliness` | S3 | 同上 |
| V-L01-23 | closeout 时 24h 豁免只对合格行生效 | `--closeout` | S3 | 同上 |
| V-L01-24 | cleanup AUTH 缺少 18 个固定下限中任一 → 退出 2；恰含 18 个 → 通过；另加 `tag` → 通过 | 共享库 | S2 | `test_kos_workspace_schemas.py` |
| V-L01-25 | §4.2 谓词 1–6 各一条反例（含 ruleset 非空、`pr_not_merged` 退出 1、`merge_authorization_unresolved` 退出 2）→ 各自 token 与退出码；正例 → 退出 0 且 receipt 合 schema；谓词 3：fake observer 返回 §4.2 所列 403 原文 → 本项成立且原文进 receipt，返回其他 403 或 5xx → 退出 2（R2D3-Q-01） | 共享库；`--branch-delete-check` | S2、S3 | `test_kos_workspace_schemas.py`、`test_kos_ledger_check.py` |
| V-L01-26 | 分支第一个提交（相对与默认分支的 merge-base）不含其行 → 退出 1 + `registered_late`；在默认分支 first-parent 历史中，首次引入该行的提交之后，任何提交改动该行 `created_at` 或 `created_at_source` → 退出 1（R2D2-Q-09） | `--registration` | S3 | `test_kos_ledger_check.py`（本地 git fixture） |
| V-L01-27 | 分支删除 AUTH 的 `exclusions` 缺少 §4.2 固定下限 11 个中任一 → 退出 2 + `delete_auth_floor_missing`；恰含 11 个 → 通过；另加 token → 通过（R2A-17 (a)） | 共享库 | S2 | `test_kos_workspace_schemas.py` |
| V-L02-1..3、5..8 | 设计原行（并发 acquire；两种不回收；回收并记录；base 设备 / 非租约拒绝；mode 兼容；非 owner 续约；PID 复用） | `kos-sim` | S6 | `test_kos_lease.py` |
| V-L02-4 | `needs` 非空而 `env_policy` 为 `null` / `none` → 退出 1 + `reservation_unresolved` | `--ready` | S3 | `test_kos_ledger_check.py` |
| V-L02-9 | lease 文件不合 schema 或 `version` 未知 → 拒绝 + `lease_file_invalid` | `kos-sim`（schema 来自 S2） | S6 | `test_kos_lease.py` |
| V-L02-10..13 | TTL / 心跳边界；移交需 receiver 确认；审计事件齐全；身份不可得不回收 | `kos-sim` | S6 | 同上 |
| V-F01-1 | 批准前非 `plan_only` 或缺 `source_change` exclusion → 退出 1 + token | `kos-plan-check` | S4 | `test_kos_plan_check.py` |
| V-F01-2 / 3 | 设计原行（phase doc 绑定为空或不一致 → 退出 2；未确认 editorial → 按 substantive） | `kos-plan-check` | S4 | 同上 |
| V-F01-4 | 跨 action `supersedes_ref` → 退出 1 + `cross_action_supersedes` | `kos-plan-check` | S4 | 同上 |
| V-F01-5 | `authorization.decision_source` 不存在或不是 `accepted` Decision → 退出 2 | 共享库 / `kos-plan-check` | S2、S4 | `test_kos_workspace_schemas.py`、`test_kos_plan_check.py` |
| V-F01-6 | fast path：diff 路径超出 fixture Profile 的 `docs_only_paths` 或触及 authority-bearing 路径 → 退出 1 | `--fast-path` | S4 | `test_kos_plan_check.py` |
| V-F01-7 | 输入 `--step <S-id> --allowlist <json>`（机器可读的每步路径白名单与 W 的字段 / 小节限定）加 base / head：Assignment 改动超出该步允许的位置（含 lifecycle 字段只在 S0b、S1、S10 可改）→ 退出 1 + `assignment_change_out_of_bounds`；白名单外路径 → 退出 1；未知 `--step` → 退出 64（R2D2-Q-10） | `--assignment-diff` | S4 | 同上 |
| V-X-1 | Authorization 带未知 `kos.*` 命名空间或版本 → 退出 2 | 共享库（cleanup / plan-check 调用） | S2 | `test_kos_workspace_schemas.py` |
| V-X-2 | extension 引用的 AUTH：缺失 / 非 active / action 与槽位不符 / target / issuer 不符 / decision_source 非 accepted / 绑定为空 / 过期 → 各自退出 2 | 共享库 | S2 | 同上 |
| V-X-3 | Assignment 上参与授权解析的 `kos.*` 无法解释 → 退出 2 | 共享库 | S2 | 同上 |
| V-X-4 | Handoff Snapshot 模板含台账指针 / 按 state 计数与 extension 引用的 AUTH 行 | 模板断言 | S8 | `test_portable_ops_contracts.py`（追加） |
| V-X-5 | `kos-ledger-check`、`kos-plan-check` 运行前后记录树不变 | 两个工具 | S3、S4 | 两个测试文件 |
| V-MIG-1 | 设计 V-MIG-1 表的五种组合 | `kos-ledger-check` / `kos-plan-check` | S3、S4 | 两个测试文件 |
| V-SCH-1 | `keep` 缺 owner / `review_by`；按 kind 与 state 的必填缺失；reservation 按 policy 的必填缺失；出现 `unknown` / `todo` 字面值 → 各自 schema 与 evaluator 均拒绝（parity） | 共享库 | S2 | `test_kos_workspace_schemas.py` |
| V-SCH-2 | `created_at_source` 不在 `{platform_event, pr_created, executor_clock}` → 拒绝；`release_evidence.method` 不在枚举 `{platform_event, hosting_api, git_ls_remote, filesystem_stat, receipt}` → 拒绝；命令文本只能出现在 `executor_statement.command`，`executor_statement` 缺 `command` 或 `stated_by` → 拒绝（R2D2-Q-07） | 共享库 | S2 | 同上 |
| V-REG-1 | 工具常量表中每个 code / token 都在 `ops/contract-registry.md`，反之亦然 | 登记表断言 | S7 | `test_kos_contract_registry.py` |
| V-REG-2 | 登记表列出本文件 §6.3 全部 trigger、两类 action 的固定下限 exclusion token；action 词汇与 exclusion token 分列；允许兼用的集合显式为 `{phase_execution, plan_only, cleanup_task_resources}`，此外两列不相交；兼用 token 只在对应种类的 AUTH 中作为 action（R2A-22、R2D2-Q-06） | 登记表断言 | S7 | 同上 |
| V-TPL-1 | 在临时目录搭 scratch-root（`templates/` + 本 Assignment 记录），调用 `kos_validate.py` → 诊断恰为 `KOS2006` | unittest | S8 | `test_kos_templates_scratch.py` |
| V-CI-1 | `tests.yml` 中每个 `uses:` 以 40 位十六进制 SHA 固定；`runs-on: ubuntu-24.04`；存在 Python 版本矩阵且含 `3.10` | 文本断言 | S1 | `test_ci_workflow_pins.py` |
| V-COV-1 | `tests/fixtures/kos_workspace_vrows.json` 列出的每个 V-ID 至少被一个测试用例引用（S2 起各步追加）；S8 加入全量相等断言：清单等于本表全部 60 个 V-ID；S9 只运行（R2D2-Q-08） | 覆盖测试 | S2、S8 | `test_kos_vrow_coverage.py` |

### 6.2 命令、期望与证据

| # | 命令 | 期望 |
|---|---|---|
| 1 | `bash tests/run.sh` | exit 0；`PASS  H-01 …`；`Ran <N> tests`，`OK`，N > 72 |
| 2 | `python3 -m unittest -v tests.test_kos_ledger_check`（逐个测试模块） | exit 0 |
| 3 | scratch-root：复制 `templates/`，Assignment → `docs/assignments/`，全部 `KOS-WORKSPACE-001-*` Decision → `docs/decisions/`，全部 AUTH → `docs/authorizations/`；`python3 scripts/kos_validate.py <scratch> --as-of <KOS_AS_OF> --format json` | `structural_result: pass`；diagnostics 恰为 `KOS2006` |
| 4 | 负向对照：R2 AUTH `issuer_role` 改为 `"Product Lead"`；`supersedes_ref` 改为 `AUTH-KOS-WORKSPACE-001-PLAN-2`；`--as-of` 晚于 `expires_at`；binding sha256 为占位符；Assignment action 仍为 `plan_only` | 分别出现 `KOS2437`、`KOS2436`、`KOS2293`、`KOS2290`、`KOS2437` |
| 5 | `git diff --quiet d68d1d6da54c25878b719431c0b487104769337a <head> -- core/ schemas/kos-record-v1.schema.json schemas/project-profile-v2.schema.json scripts/kos_validate.py scripts/validate-kos.sh scripts/validate_release_evidence.py VERSION` | exit 0（每次 merge 前与 R2 最终均执行） |
| 6 | `git diff --check d68d1d6da54c25878b719431c0b487104769337a <head>`；相对链接扫描 | 无输出；无断链 |
| 7 | dogfood（证据，不是 Gate）：`python3 scripts/kos_ledger_check.py --closeout --accept-proposed --records-root docs/assignments --records-root docs/authorizations --records-root docs/product-decisions KOS-WORKSPACE-001` | 退出 1，token 指向 `live` 的 RES-1 等行，输出 `non_authoritative: true`；`--consistency` 退出 0 |
| 8 | hosted CI | 每个 PR head 与 push `main` 的 `tests` run 均 success（矩阵每项），run ID 记入 History |
| 9 | S1 的 SHA 解析：`gh api repos/actions/<action>/git/ref/tags/<tag>`（只读）；若 `object.type == "tag"`，再 `gh api repos/actions/<action>/git/tags/<sha>` 解引用到 commit（R2D-Q-12） | 记录 tag、`object.type` 与最终 commit SHA |

证据落点：`docs/evidence/KOS-WORKSPACE-001-R2-implementation.md`（`Executor-recorded`：逐步小节，含命令、`KOS_AS_OF`、Python 版本、
输出摘要、run ID）；Quality lane 在 R-b 中独立复现（`Quality-reverified` 由该 lane 声明）。

### 6.3 trigger 词汇表（第 15 项；S7 写入登记表）

| Trigger | 命中条件 | 由谁 revalidate | 效果 |
|---|---|---|---|
| `scope_changed` | 记录 scope 所覆盖的对象或范围改变 | writer 提出，签发者决定 | 依赖该记录的授权为 `UNKNOWN` 直至重新确认 |
| `authority_revoked` | 签发者或其 Decision 被撤销 / 取代 | 签发者 | 同上 |
| `baseline_changed` | 记录声明的基线 commit / 版本变化 | writer | 重算绑定；不一致即 `UNKNOWN` |
| `independent_review_findings` | 任一 required-independent lane 提出指向该记录对象的 finding | 该记录 owner 按 M-03 处置 | 处置前不得据以签发新授权。对**已签发**的 R2 AUTH：finding 指向本 phase doc、R2 AUTH、分支删除 AUTH、共享库（S2）或台账规则时，R2 AUTH 对后续全部 merge 为 `UNKNOWN`，直至 M-03 处置；只指向单个子步骤时，只暂停该步。“指向何处”由提出 finding 的 lane 认定；不能认定时按前者处理（R2A-19；须 Human 采纳，D-13） |
| `architecture_review_findings` / `quality_review_findings` | 同上，限对应 lane | 同上 | 同上 |
| `design_digest_changed` / `plan_digest_changed` / `phase_doc_digest_changed` | 被绑定文件字节变化 | writer 提出分类；reviewer 或 Human 确认 | editorial 确认前绑定 `UNKNOWN`；substantive 需新 Decision |
| `plan_revision_substantive` | plan 出现 substantive revision | Product Lead | 依赖旧 plan 的 Decision / AUTH 需重新批准 |
| `resource_ledger_changed` | 已授权行的 kind / host / locator / retention 改变，或快照与有界类别之外的行将被纳入；新增行本身不触发 | cleanup / 分支删除 AUTH 签发者 | 该 AUTH 对受影响行为 `UNKNOWN` |
| `environment_lease_lost_or_expired` | 依赖的 lease 丢失、过期或被回收 | 持有 lease 的 lane | 依赖该 lease 的授权动作立即停止 |

## 7. Entry、Exit、review 与台账

### 7.1 Entry（全部可测）

- **E1** 本文件在 `main` 上的字节与批准 Decision 所绑定的 SHA-256 与 git blob 相同（`sha256sum`、`git hash-object`），且等于
  R-a 最后一轮（round 4 窄 diff 复核）审阅过的字节（R2A-14、[A2] §4.6）。
- **E2** `PD-KOS-WORKSPACE-001-PHASE-R2` 为 `accepted`，`scope` 含本文件 path、完整 SHA-256 与 blob；`decision_source` 逐字引用 Human
  明示确认，该确认引用本文件完整 64 位 digest，并引用其所确认规则所在记录的完整 digest（HD-6、HD2-7、O-2、CO-Q-03）；Decision
  逐项写明 D-1..D-14 的选择、R2 AUTH 与分支删除 AUTH 的 `expires_at`、merge 条款（D-2）与 S0b 的分支处理；并由 Human 逐字采纳
  `delete_task_remote_branch` 合同（D-5）、trigger 对已签发 AUTH 的效果（D-13）与 RES-8 一次性例外（§4.2）；完整清单见 §8.3。
- **E3** `AUTH-KOS-WORKSPACE-001-R2`（及 D-5 所选的分支删除 AUTH）按 §8 签发；Assignment 引用切换；AUTH-PLAN-2 按 D-3 处置；
  scratch-root 只有 `KOS2006`，§6.2 第 4 行负向对照如期出现；§7.4 人工核对清单逐项记录。
- **E4** 两条 lane 对本文件的审阅（R-a round 1–4）结论不低于 Pass with conditions，指向 R2 Entry 的条件已处置。
- **E5** 台账：S0a 已于 2026-10-01 11:15 +08:00 前合并（RES-6 / RES-7 为 `released`）；RES-8 已按 §4.2 例外与 T1 删除并写回（receipt 含替代判据原文）；S0b 分支已登记；
  Entry 时点的 reconcile 报告已记入 History。S0a 逾期则 E5 不成立，按 24h 规则违反交 Human 处置。
- **E6** lifecycle `acknowledged → ready` 记入 History；`current_phase` 与 Stage dependencies 派生视图同步。

### 7.2 Exit（全部可测）

- **X1** §6.1 每一 V 行有测试且通过；V-COV-1 通过。
- **X2** `bash tests/run.sh` 在本地与 hosted CI（R2 最终 `main` commit）均通过，run ID 记入证据。
- **X3** §6.2 第 3、5、6 行成立（validator 默认行为、schema v1、`core/`、`VERSION` 未改）。
- **X4** 两条 lane 对 R2 最终冻结 SHA 的独立 review（R-b）结论为 Pass 或 Pass with conditions，条件已按 M-03 处置
  （`accept` 须绑定有权 risk owner 的 Decision）。
- **X5** §5 与 §12 每行为“完成（附证据指针）”、“已关闭”或“延后（附原因）”。
- **X6** 台账：S1–S9 的分支行均按 §4.3 T1 释放（S10 分支除外，T4）；V-L01-22 对 R2 实际时间线（`--timeliness`）退出 0；
  若有 `phase_exit` 触发的行，已释放；phase exit 时点 reconcile 已记入 History。
- **X7** R2 AUTH 在 S10 标 `consumed`；分支删除 AUTH 按 §8.2 处置；各 PR squash commit 记入 History；CHANGELOG 有 `Unreleased`
  条目，无 tag、无 Release。

### 7.3 Review 要求

- 两条 lane 均为 required-independent：Architecture = Grok Bot agent `KOS Architecture Reviewer`
  （`fcb4dac4-3537-48b6-9d1b-1659f0fe9f9e`），Quality = Grok Bot agent `KOS Quality Reviewer`
  （`a5c8e452-45a6-436f-bd24-be2a3668c72d`）；互不依赖对方结论；只读。各份审阅是否满足 required-independent 由 Human 判定。
- **R-a（批准前）：** round 1 已针对 Rev 1（`8dfb66c3134acd19939379e5c8e63f60edd160f8b5532cb95f8552696023ac05`）完成。
  round 2 已针对 Rev 2（`b32c23b09e0702ecab05a8133b33e8aeb4c29b9ee81741230bf4c1363a1e8581`）完成。round 3 已针对 Rev 3
  （`8deb30b83096c57a898bd97bf299f981aa9edf4a69877c6e9a2d88403ff27702`）完成。**round 4** 针对本 Rev 的字节，以 Rev 3 → Rev 4 diff 为输入，
  范围为 §12.3 中 R2A-23..26、R2D3-Q-01..08 与 R2A-17 (c) 的更正；S0b PR head 上本文件的字节须等于 round 4 复核过的字节，否则重新
  审阅（R2A-14）。
- **R-b（Exit）：** 冻结输入 = R2 最终 `main` commit 及其相对 `d68d1d6da54c25878b719431c0b487104769337a` 的 diff。核对清单另含：
  `ops/planning-lifecycle.md` 的 substantive 统一定义与优先级（第 23 项）、中性词汇（第 5 项）、无 adopter 数据（第 11 项）。
- **Verdict 映射（HD2-5，CO-3 确认）：** Quality 的 “Bounded Pass with conditions” ≡ “Pass with conditions”；Pass 高于二者；
  Fail 不满足。记录类条件（只要求补记、更正或原字节落库，不改被绑定字节）由提出方 lane 以 link / diff / hash 核对并落库于
  `docs/reviews/` 后视为已处置；对本文件或实现的 substantive 修改需要新的冻结 review。

### 7.4 人工核对清单（R2D-Q-09、R2D2-Q-03、R2D2-Q-04、R2A-24；对本 Assignment 为权威依据，R2A-15）

validator 不检查以下各项（§2 缺口；[Q2] §5 实测：分支删除 AUTH 的 issuer、status、decision_source 错误或文件缺失均无诊断）。本
Assignment 的记录为 `"1.0-proposed"`，R2 工具对其只能给出 non_authoritative 输出，因此以下核对在 S0b 与**全部** R2 删除中都是权威
依据；工具输出（S3 / S4 起）只作辅助证据，二者不一致即停止。Executor 逐项执行，把命令与输出写入 History（`Executor-recorded`），
Quality 可复现。

1. **decision_source：** R2 AUTH 与分支删除 AUTH 的 `authorization.decision_source` 均为 `PD-KOS-WORKSPACE-001-PHASE-R2`，该记录存在且
   `status: accepted`；
2. **文件绑定：** R2 AUTH 的三个 `sha256` 分别等于本文件、plan、设计的 `sha256sum`；
3. **台账快照绑定：** 分支删除 AUTH 的 binding 等于 S0b 基准提交（S0a 的 squash commit）上 Assignment envelope `rows` 的规范化
   digest，按下列命令手工计算（S3 起 `kos-ledger-check --digest` 须复现同值，结果记入 S3 证据；命令用 `~~~` 围栏，R2D3-Q-05）：

   ~~~sh
   git show <S0a-squash>:docs/assignments/KOS-WORKSPACE-001.md | python3 -c 'import sys,json,re,hashlib; t=sys.stdin.read(); m=re.search(r"`{3}kos-record\n(.*?)\n`{3}",t,re.S); rows=sorted(json.loads(m.group(1))["extensions"]["kos.resource-ledger"]["rows"],key=lambda r:r["res_id"]); print(hashlib.sha256(json.dumps(rows,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode("utf-8")).hexdigest())'
   ~~~

   （该命令在 `d68d1d6` 上输出 `36113dca587c9f9db060d6e0b5477c7dbc65b1ee7ed20a41c2c173c09f839606`，仅作命令自检，不是绑定值）；
4. **exclusions：** 逐项包含 §8.1（13 个）与 §4.2（11 个）所列全部 token（`rg` 逐个检查）；
5. **expires_at：** 两份 AUTH 的值与 Human 逐字确认中的值逐字相等，且晚于核对时刻；
6. **分支删除 AUTH 字段（S0b 起每次经 §8.2 AUTH 的删除前；RES-8 不经该 AUTH，见第 8 项替代判据，R2D3-Q-08）：** 文件存在于
   `docs/authorizations/`；被 `extensions["kos.resource-ledger"].authorization_refs` 引用，且不在顶层 `authorization_refs`；该 extension
   `version` 为 `"1.0-proposed"`（R2A-25）；`status: active`；`action: delete_task_remote_branch`；`target: KOS-WORKSPACE-001`；`issuer_role`
   逐字等于 Assignment `responsibilities.product_approver`（`d68d1d6` 上为 `Human Product Owner DoubleShy0N acting as Product Lead`，R2D3-Q-07）；`consumption_state: unconsumed`；`artifact_bindings` 非空；`supersedes_ref: null`（R2 AUTH 同样为 null；
   错指的 `supersedes_ref` 另由 validator 的 KOS2436 机检）；
7. **Assignment 改动限于 W：** `git diff` 逐段阅读（S4 起附 `--assignment-diff` 辅助输出）；
8. **每次删除：** §4.2 谓词 1–6 的只读观察（`git remote get-url`；`gh api` 仓库、分支、`rules/branches/<b>`（按谓词 3 的 403 规则判定）、
   PR 的 GET；`git ls-remote`）、删除后 404、activity API `before` 复核（或“事后 SHA 不可验证”）与 receipt；RES-8 按 §4.2 的替代判据与
   “范围”条目核对谓词 1、2，并把这些原文写入 receipt；
9. **未处置 finding（每次 merge 前；D-13 的执行点，R2A-24）：** 列出所有 required-independent lane 已落库或已交付、指向本文件、R2 AUTH、
   分支删除 AUTH、S2 共享库或台账规则、且尚未按 M-03 处置的 finding，数目须为 0；指向本步的未处置 finding 也须为 0；清单与计数记入该
   PR 的 History。任一不为 0 即不 merge。

### 7.5 资源台账预期（HD2-2）

| 资源 | kind | release_trigger | 说明 |
|---|---|---|---|
| RES-1 Kit clone `/workspace/kw001/kos-agent-kit` | `clone` | `assignment_close` | 继续使用；host `grok-bot-vm-405893368` |
| RES-8（S0a 分支） | `branch` | `pr_merge` | S0a 登记；S0b 按 §4.2 例外与 T1 删除并写回（D-5） |
| S0b、S1–S9 各 PR 分支 | `branch` | `pr_merge` | T0 登记，含 `pr_ref`（合并后于下一 PR 补齐 `merge_commit` 与 `merge_authorization_ref`）；按 T1 由下一 PR 删除 |
| S10 分支 | `branch` | `pr_merge` | T0 登记；不在 §8.2 AUTH 覆盖内（其 merge 由 Human 单独确认），删除需下一阶段的授权或 D-1 (C)（T4） |
| record-only 写回 PR 分支（如有，`kos-workspace-001/r2-rec-<n>-<slug>`） | `branch` | `pr_merge` | 同 S1–S9 |
| fixture 临时目录 | 不登记 | — | 仅测试进程内的 `tempfile` 目录，测试结束即删；不被 docs 作为证据引用（设计 Task root 约定） |

每一份 merge 授权必须写明是否删除已合并的 head 分支；未写明者不得删除，不得使用 `--delete-branch`（HD2-2，Stop Condition）。
R2 不在 host 创建 worktree、DerivedData、lease 或环境 clone（`env_policy: none`）。

## 8. 拟请求的授权形态

批准 Decision（`PD-KOS-WORKSPACE-001-PHASE-R2`，`accepted`）：`scope` 绑定本文件 path + SHA-256 + git blob；`outcome` 写明
D-1..D-14 的选择、AUTH-PLAN-2 的处置、merge 条款（D-2，逐条、可撤回；含 S0b 条款）、S0b 的 merge 与分支处理、D-7 逐项授权的文件，
以及 Human 逐字采纳的三项：`delete_task_remote_branch` 合同（D-5）、trigger 效果（D-13）、RES-8 一次性例外（§4.2）；逐字采纳的完整清单见 §8.3。

### 8.1 R2 阶段 AUTH（`json` 示例，不是本仓库记录）

```json
{
  "record_id": "AUTH-KOS-WORKSPACE-001-R2",
  "record_type": "authorization",
  "status": "active",
  "revalidation_triggers": ["scope_changed", "authority_revoked", "baseline_changed", "phase_doc_digest_changed", "plan_digest_changed", "design_digest_changed", "plan_revision_substantive", "independent_review_findings"],
  "parent_refs": ["KOS-WORKSPACE-001", "PD-KOS-WORKSPACE-001-PHASE-R2"],
  "authorization": {
    "action": "phase_execution",
    "target": "KOS-WORKSPACE-001",
    "artifact_bindings": [
      {"kind": "sha256", "identity": "docs/design/kos-workspace-001-phase-R2.md", "sha256": "<本文件完整 SHA-256>"},
      {"kind": "sha256", "identity": "docs/design/kos-workspace-001-plan.md", "sha256": "b5082eadb93800652cea3937e6b0c7afd4184772bce6656878706a4543829b24"},
      {"kind": "sha256", "identity": "docs/design/kos-workspace-001-resource-ledger-lease-planning.md", "sha256": "921deb99e2020d14c838ab5fe86381d3f7c6acdbc6695c1d0a36004fed37f0b5"}
    ],
    "scope": "KOS-WORKSPACE-001 phase R2 only, as specified in docs/design/kos-workspace-001-phase-R2.md (sha256 <…>, git blob <…>): sub-steps S1-S9 limited to the files listed per sub-step, plus, for each of them and for record-only write-back PRs under section 4.3 T2/T3 (branch kos-workspace-001/r2-rec-<n>-<slug>), docs/assignments/KOS-WORKSPACE-001.md limited to the envelope extensions[\"kos.resource-ledger\"] and updated_at, the derived Resource Ledger table, the Current Status mirror, append-only History entries, and in S1 only the lifecycle change ready -> active, plus the append-only R2 evidence record; merge of each PR only under the separate merge clauses of the approval Decision; opt-in schemas, reference evaluators and tools; fixture tests in temporary directories only; templates; ops contracts and registry; CHANGELOG Unreleased entry; no host resource is touched",
    "exclusions": ["core_change", "record_schema_v1_change", "validator_default_change", "required_mode_enable", "adopter_change", "host_or_environment_action", "real_environment_operation", "cleanup_task_resources", "remote_branch_delete", "version_change", "merge", "tag", "release"],
    "issuer_role": "Human Product Owner DoubleShy0N acting as Product Lead",
    "decision_source": "PD-KOS-WORKSPACE-001-PHASE-R2",
    "issued_at": "<ISO-8601 +08:00>",
    "expires_at": "<Human 指定，D-4>",
    "supersedes_ref": null,
    "consumption_state": "unconsumed"
  }
}
```

- 示例须能被 `json.loads` 解析（R2D3-Q-03）。
- `supersedes_ref: null`：跨 action 的阶段切换不使用 `supersedes_ref`（Architecture round 2 核对 §3；否则 KOS2436）。
- `artifact_bindings` 用 `kind: sha256`（D:510），同时绑定 plan 与设计（与 AUTH-PLAN-2 一致，R2D-Q-08）；git blob 写在 Decision `scope`
  与 `kos.planning.phase_docs`。
- AUTH 上不放任何 `kos.*` extension；接续关系写在 History、批准 Decision 正文与 Assignment `extensions["kos.planning"].authorization_history`。
- `merge` 与 `remote_branch_delete` 留在 exclusions：merge 由 Decision 条款授权（D-2），分支删除由独立 AUTH（D-5）。
- `issuer_role` 逐字等于 `product_approver`（KOS2437）。与 AUTH-PLAN-2 的关系见 D-3。

### 8.2 分支删除 AUTH（D-5 (i)；形态要点）

`AUTH-KOS-WORKSPACE-001-R2-BRANCH-DELETE`：`action: delete_task_remote_branch`；`decision_source: PD-KOS-WORKSPACE-001-PHASE-R2`；
`artifact_bindings` = S0b 基准提交（S0a squash commit）上台账 `rows` 的规范化 digest（`kind: sha256`，`identity` 写
`kos.resource-ledger rows @ KOS-WORKSPACE-001 @ <S0a-squash>`；计算法见 §7.4 第 3 项）。`scope` 与 `kos.resource-ledger` 中逐字写：

- 仓库 `github.com/shchnk1103/kos-agent-kit`；
- 白名单：空（RES-8 不在本 AUTH 内，按 §4.2 例外处理）；
- 有界未来类别：`kind: branch`、`release_trigger: pr_merge`、`owner` 属本 Assignment、ref 前缀 `kos-workspace-001/r2-`（含
  `kos-workspace-001/r2-rec-`）、至多 15 行；
- merge 授权列表（R2A-17 (d)）：`PD-KOS-WORKSPACE-001-PHASE-R2` 的 S0b 条款（S0b 分支）与 D-2 条款（S1–S9 与 record-only 分支）。S10 分支
  的 merge 由 Human 单独确认，不在列表内，故不被本 AUTH 覆盖（T4）；
- `exclusions` = §4.2 固定下限 11 个；`expires_at` 由 Human 写明；`supersedes_ref: null`；
- 该 AUTH 上 `extensions["kos.resource-ledger"]` 的 `version` 写 `"1.0-proposed"`（D:42–44，与 D-14 (a) 一致；§7.4 第 6 项逐字核对，R2A-25）。

它经 `extensions["kos.resource-ledger"].authorization_refs` 引用；每次删除一份 receipt；在删除最后一个覆盖行（S9 分支，于 S10 删除）的
记录 PR 中标 `consumed`；先到期则剩余行按 D-1 (C) 另请 Human 授权。

### 8.3 批准 Decision 须逐字采纳的内容（[A3] §5）

`PD-KOS-WORKSPACE-001-PHASE-R2` 的 `decision_source` 逐字引用 Human 的明示确认，该确认写出以下各项（E2）：

1. **绑定：** `docs/design/kos-workspace-001-phase-R2.md` 的 path、完整 SHA-256 与 git blob（R-a 最后一轮复核的字节），以及被确认规则所在记录的
   完整 digest（CO-Q-03）；
2. **D-1..D-14 的逐项选择**，含 D-7 逐项授权的文件（`.github/workflows/tests.yml`、`docs/project-adaptation.md`；`README.md` 一行授权或从 S9 删除）；
3. **merge 条款（D-2 (b)），逐条、可撤回：** S0b 条款、S1–S9 条款、record-only 写回 PR 条款；每条写明分支处理“合并时保留，由下一个 PR 按
   §4.3 T1 删除”；每次 merge 前按 §3.1 条件（含 §7.4 第 9 项）；T5 破限时暂停全部条款；revert 与 S10 不在条款之内；
4. **`delete_task_remote_branch` 合同（D-5 (i)）：** §4.2 的 AUTH 形态、谓词 1–6（含谓词 3 的 403 规则）、11 个固定下限、receipt、残余竞态与
   activity API 事后复核；签发 `AUTH-KOS-WORKSPACE-001-R2-BRANCH-DELETE`，形态按 §8.2（extension `version` `"1.0-proposed"`）；
5. **trigger 效果（D-13 (a)）：** §6.3 中 finding 类 trigger 对已签发 AUTH 的效果，原文照录；
6. **RES-8 一次性例外（§4.2）：** 仓库名；RES-8 的确切 ref（S0a 合并后 `main` 上 `locator` 的逐字值）；替代判据（谓词 4、6）与谓词 1、2 的
   “范围”核对；时点；失效条件；“不构成先例”；以及“授权按 §4.2 例外删除 RES-8”这句明示；
7. **D-14 (a)：** 本 Assignment 的删除与白名单判定以 §7.4 人工核对为权威依据，工具输出只作辅助证据；
8. **`expires_at`：** R2 AUTH 与分支删除 AUTH 的值（建议同为 `2026-12-31T23:59:59+08:00`），由 Human 逐字写出；
9. **AUTH-PLAN-2** 按 D-3 (i) 标 `consumed`；
10. **R2A-23 与 R2A-24：** 事后复核方法（§4.2 残余竞态）与每次 merge 前的未处置 finding 条件（§3.1、§7.4 第 9 项）。二者已写入本文件字节，
    随绑定生效；确认中逐字列出以免歧义。

## 9. Human 决定点

引述审阅立场时注明来源（[A1] / [Q1] / [A2] / [Q2]，见 §0）；未注明者为 Executor 建议。

| D | 问题 | 选项 | 建议与理由 |
|---|---|---|---|
| D-1 | 承载分支规则（第 18 项、CO-Q-01、O-4；R2A-01、R2A-05、R2A-18、R2D-Q-07） | (A) §4.3 T0–T5：合并时保留；下一 PR 按次序删除并写回；删除 → 写回合并 ≤ 24h，否则 record-only 写回；台账外删除自删除时刻起算；破限暂停 merge 条款并交 Human；**无终端例外**。(B) 合并即删，承载行豁免 24h。(C) 每次合并即删，另行授权 record-only 写回 PR | **(A)**。[A1] §3 同意非终端规则、不同意终端例外（已删除）；[A2] §4.2 判定次序连贯、无超出上界的窗口，T3 起算点已按 R2A-18 修正。Assignment 终端承载分支的规则延后到 closeout 前的设计 revision（可考虑 `live → retained(keep) → transferred`）。(B) 放宽 D:121–123；(C) 保留为 (A) 失败时的后备 |
| D-1b | D:220 “PR 合并后 24h 内 reconcile”的读法 | (i) 24h 内**执行** reconcile，报告随下一个记录 PR 落库；发现台账外删除时按 D:121–123 自删除时刻起算写回期限。(ii) 报告本身须在 24h 内进入 `main`，每次都另开 record-only PR | **(i)**。[A2] §4.3 判定 (i) 忠实于 D:220 / D:225，属 editorial 解释，不需要设计 revision。(ii) 让每个 record-only PR 又触发新的 24h 期限，无法收敛 |
| D-2 | R2 子步骤 PR 的 merge 授权 | (a) 每个 PR 由 Human 逐一授权；(b) 批准 Decision 写入逐条、可撤回的 merge 条款：S0b 条款、S1–S9 条款、record-only 写回 PR 条款，每次 merge 前满足并记录 §3.1 条件；(c) 集成分支，一次合并 | **(b)**。[A1] §3 为“有条件同意”（R2A-02、R2A-06），[A2] §2 判 R2A-06 resolved、R2A-02 在 Rev 2 为 partially，Rev 3 按 R2A-16 补全。record-only PR 的**内容**由 R2 AUTH scope 授权，merge 由本条款授权；T5 破限时暂停全部条款；revert 不在条款内；S10 由 Human 单独确认 |
| D-3 | AUTH-PLAN-2 在 R2 AUTH 签发时的处置（第 20 项） | (i) 标 `consumed`，替换写入 History 与 `kos.planning.authorization_history`；(ii) 标 `superseded` 但无后继指针；(iii) 保持 active | **(i)**。[A1] §3 同意；[Q1] §4 scratch 实测 consumed + `supersedes_ref: null` 只有 KOS2006。其唯一用途随批准完成 |
| D-4 | R2 AUTH 的 `action` 与 `expires_at`（CO-Q-05①、O-1、R2A-10） | action：`phase_execution` 或 `source_change`；expires_at：Human 指定 | action 用 **`phase_execution`**：它在 AUTH-PLAN-2 中是“批准前排除”的 token，签发后作为 action 一一对应；`source_change` 是更窄的动作类别，已由 scope 的文件白名单表达；兼用规则见 V-REG-2。expires_at 建议 **`2026-12-31T23:59:59+08:00`**，R2 AUTH 与分支删除 AUTH 同值，须由 Human 逐字写出；AUTH-PLAN-2 的值由写回方案 Rev 2 第 4 项确认 |
| D-5 | 远端分支删除的授权方式（C-R2-2；R2A-03、R2A-17、R2A-21、R2D2-Q-01） | (i) S0b 签发 `AUTH-KOS-WORKSPACE-001-R2-BRANCH-DELETE`（§8.2），Human 逐字采纳 §4.2 合同；(ii) R2 继续按 HD2-2 由 Decision 授权删除，作为对 D:337–338 的 Human 例外 | **(i)**（[A1] §3 倾向 (i)；[A2] §4.1 判定形态够窄）。**RES-8 另作一次性例外**（§4.2）：主来源为 Human 对写回方案 Rev 2（`48933891bec453d34e48297f4a9e37a5ce5ad21d9d89fc2701fd647ac6ed934b`）第 6 项的确认；谓词 4 / 6 用替代判据，谓词 1、2 按例外“范围”核对（R2D3-Q-02）；批准确认须逐字写出 RES-8 的 ref 并明示授权；不构成先例 |
| D-6 | 命名与登记 | 登记表位置；诊断码；version 接受；`kos.planning` 新字段；lease 工具文件名 | **`ops/contract-registry.md`**；**`KOS3xxx` + token**（S2 起用临时常量表，S7 双向核对）；工具只支持 `"1.0"`，`"1.0-proposed"` 只在只读模式经 `--accept-proposed` 读取；新增 `authorization_history`、`phase_docs`；`scripts/kos_lease.py`，`kos-sim` 为别名。[A1] §3 同意 |
| D-7 | plan R2 Deliverables 未逐字列出的改动：CI 固定（含新增 `actions/setup-python`）、`docs/project-adaptation.md` 同步、`README.md` 一行索引 | (a) 批准 Decision 逐项授权并列入 R2 AUTH scope；(b) 先做 plan revision；(c) 延后到 R5 | **(a)**。[A1] §3 认为不需要 plan revision：P:64 已把 carried-forward 要求列为 phase doc 必需输入，第 16、21 项在其中。README 一行不属 carried-forward，若 Human 不授权则从 S9 删除 |
| D-8 | 归档格式与依赖下限（ARCH-19） | (a) `tar` + gzip（标准库），zstd 可选（外部 `zstd` ≥ 1.4 或 Python ≥ 3.14 `compression.zstd`，manifest 中声明）；(b) 强制 zstd | **(a)**（[A1] §3 同意）；流程实现延后（§5 第 10 项） |
| D-9 | 根 Decision Human 确认规则是否推广（第 9 项；CO-Q-02、CO-Q-03、O-2） | (a) F-01 的**可选回退规则**：逐字引用 + 时间时区 + 被确认文本完整 64 位 digest + 被确认规则所在记录的 digest + human-seen 文件按呈现时刻命名、保存 mtime 另记；(b) 保持本 Assignment 局部做法 | **(a)**，不设为默认；继续建议长期采用 Human 独立账号或签名提交 |
| D-10 | cleanup 固定下限 exclusion 与 `tag`（Q-10；R2A-08） | (a) evaluator 下限保持设计的 18 个；`tag` 加进模板与示例，并写进本 Assignment 的 cleanup / 分支删除 AUTH；(b) 下限改为 19，作为“只收窄的设计偏离”在批准 Decision 中明示 | **(a)**（采纳 [A1] R2A-08）。(b) 会使完全符合设计的 18-token AUTH 被判 `UNKNOWN` |
| D-11 | `kos-cleanup` 本地分支判定（R2D-Q-01） | (a) 恢复 D:393：ancestor 或已推送归档 tag，squash 分支否则 `release-failed`；(b) 保留 `merge_evidence` 路径，作为设计 substantive 偏离，改用托管 API 的 merged / head SHA 并验证 patch 等价 | **(a)**，Rev 2 已恢复（[Q2] §1.1 判 resolved）；(b) 若日后需要，走设计 revision |
| D-12 | 打开文件守卫在非全局可见时的处理（R2D-Q-06） | (a) 严格：非全局可见即 `tool_unavailable`（非 root 的 macOS 上 `--apply` 不可用）；(b) 放宽为“本用户可见范围内无占用”并加目标树属主 / 权限条件 | **(a)**，符合 D:396 “无权限时 fail-closed”；是否放宽留待 adopter 试点（R3/R4）的实际数据，届时走设计 revision |
| D-13 | `independent_review_findings` 等 finding 类 trigger 对**已签发** AUTH 的效果（R2A-19） | (a) 收紧（§6.3）：指向 phase doc、R2 AUTH、分支删除 AUTH、共享库或台账规则时，R2 AUTH 对后续全部 merge 为 `UNKNOWN`；只指向单个子步骤时只暂停该步；由提出 lane 认定，不能认定时按前者；(b) Rev 2 原文：只暂停被指向的子步骤；(c) 任一 finding 都使 R2 AUTH 全部 `UNKNOWN` | **(a)**，须由 Human 在批准 Decision 中逐字采纳（[A2] §4.5：授权语义，不能由 Executor 定案）；执行点为 §3.1 与 §7.4 第 9 项（R2A-24）。(b) 放宽 fail-closed；(c) 最严，但一个局部 finding 就会停止全部子步骤 |
| D-14 | 本 Assignment 分支删除与白名单判定的依据（R2A-15） | (a) §7.4 人工核对为权威依据，工具输出（`--accept-proposed`，non_authoritative）只作辅助证据；(b) S7 之后由 Decision 把本 Assignment 的 `kos.*` extension 迁到 `"1.0"`，此后以工具为依据 | **(a)**（[A2] R2A-15 倾向 (a)）：不改记录，也不依赖尚未发布的版本；二者不一致即停止 |

**开放问题（不阻挡批准）：** (1) HD2-5 核对记录与各份 R-a 审阅是否满足 required-independent（CO-Q-05②；[A1]、[A2] 均披露共享主机与
GitHub 账号）——建议：记录类闭环不要求独立性认定，R-a / R-b 的独立性由 Human 逐份判定；(2) 自用记录的 `"1.0-proposed"` 是否在 R2 收尾
迁到 `"1.0"`（建议不迁移，记录保持历史原样；与 D-14 (a) 一致）。

## 10. 风险与回滚

| 风险 | 缓解 | 回滚 |
|---|---|---|
| 实现中发现需要改 validator 默认行为、schema v1 或 `core/` | Stop Condition；§6.2 第 5 行每次 merge 前检查 | 停止并交回 Human；按 R5 单独决策 |
| 参考工具在真实 host 上误删 | R2 不做真实 `--apply`；dry-run 默认；A-01 全链解析；fixture 只用临时目录 | 不适用于 host（无 host 动作） |
| 远端分支误删 | §4.2 谓词（含 ruleset）；删除前 `ls-remote` 复核；只删台账内已合并分支；无 force；残余竞态以删除后复核兜底 | 分支 head 仍在 PR 中可恢复（`git push <remote> <head_sha>:refs/heads/<b>`，需授权） |
| 承载分支规则引入记账漂移 | §4.3 T0–T5；V-L01-21 / 22 / 26 | 按设计状态转移表更正，append-only |
| S0a 逾期（2026-10-01 11:15 +08:00） | S0a 独立于本文件，授权来自写回方案 Rev 2 的 Human 确认 | 逾期即记为 24h 规则违反，交 Human 处置后才进入 R2 |
| 平台差异（`/proc` 与 macOS、`lsof` 可见范围） | 探针抽象 + fake 探针测试；非全局可见即 fail-closed（D-12） | 修正探针；不放宽判定 |
| 设计与实现不一致（§11 所列新约定） | [A2] §4.5、[A3] §4 已分类；R-a round 4 复核；判为设计放宽，或判为 substantive 且未经 Human 在批准 Decision 中逐字采纳，即停止（R2D3-Q-04） | 设计 revision + 新 Approach Decision |
| R-b 结论为 Fail | 子步骤小而独立 | 按逆序 `git revert` 各 squash commit（需另行授权）；改动均为新增或文本修改，无数据迁移，未发布，不影响 adopter |
| Python 版本漂移 | D-7 矩阵与 action SHA 固定 | 调整矩阵，记入证据 |

## 11. 输入中的不一致与本文件引入的新约定（供 R-a 核对）

**输入不一致：**

1. AUTH-PLAN-2 以 `kind: file` 加 sha256 绑定输入，D:510 规定阶段 AUTH 以 `kind: sha256` 绑定；前者不是阶段 AUTH，不违规；R2 AUTH 按 D:510。
2. validator 不解析 `authorization.decision_source`，也不检查空绑定与 exclusions 内容（§2 缺口）。
3. 截至 `d68d1d6`，RES-6 / RES-7 仍为 `live`，两分支已于 2026-09-30 11:15:48 / 11:15:47 +08:00 删除；写回由 S0a 承担（授权见 §3.2）。
4. plan Rev 3 R2 Deliverables 未逐字列 CI 与 `docs/project-adaptation.md`；依 P:64 属 carried-forward 必需输入（D-7）。`README.md` 一行不在其中。
5. 设计固定下限为 18 个 token，Q-10 建议加 `tag`；本 Rev 保持 18（D-10）。
6. 设计工具名 `kos-sim` 带平台色彩，与 ARCH-10 不完全一致（D-6）。
7. 自用记录的 `version` 为 `"1.0-proposed"`；只接受 `"1.0"` 的工具会把本 Assignment 判为 `UNKNOWN`（D-6）。
8. 设计要求“永不传递 force 类参数”（D:398），而非 ancestor 分支（归档 tag 情形）无法用 `git branch -d` 删除。本文件改用比较后删除的
   `git update-ref -d`，并重新实现 `git branch -d` 的保护（未被 worktree 检出、非当前 HEAD）。这是对设计的**解释**；[A2] §2 R2A-07 行确认该解释成立。
9. 11:09 reconcile 使用了设计词汇外的 `not-recorded`（CO-Q-04）；本文件以 `recorded_state: null` + `drift: unregistered` 代替。
10. D:121–123（台账外删除后 24h）与 D:220（PR 合并后 24h）的起算点不同；本文件的解释见 D-1b。
11. plan Rev 3 R2 “Expected resources” 写 `~/.kos-work/kos-agent-kit/KOS-WORKSPACE-001/`（“若在 host 执行”）；实际使用 box clone RES-1，属该条件分支之外。
12. D:337–338 要求远端分支删除另设 action 与独立 AUTH，而 R1 与 RES-8 的删除按 HD2-2 由 Human 确认授权（D-5；RES-8 例外见 §4.2）。
13. D:127–129 规定 envelope 为 canonical；Rev 1 的 History 内 Ledger archive 会分裂 canonical 形式，本 Rev 已撤回（R2A-09）。
14. Rev 1 的终端承载分支例外与 D:234–242 冲突，本 Rev 已删除（R2A-01）。
15. 本 Assignment 的 `kos.*` extension 为 `"1.0-proposed"`，而 R2 工具只对 `"1.0"` 给出权威结果；删除依据因此以人工核对为准（D-14）。
16. 远端 ref 的“比较后删除”在 git 中只能借助 force 类参数（`--force-with-lease`），与“永不传递 force 类参数”冲突；§4.2 以删除前后复核
    代替，残余竞态已写明。

**本文件引入、设计 Rev 3 未出现的字段或约定（R2D-Q-11；逐项请 R-a 判定 editorial / substantive）：**
`pr_ref{number, head_sha, merge_commit, merge_authorization_ref}`（行字段，§4.2）；`created_at_source`；`release_evidence.executor_statement`；
`recorded_state: null` / `drift: unregistered` / `registered_late`；`kos.planning.authorization_history` / `phase_docs`；Profile
`extensions["kos.planning"].docs_only_paths`；`KOS3xxx` 码段与 §3.3 所列新 token；`delete_task_remote_branch` 的谓词与固定下限；
`--timeliness` / `--registration` / `--branch-delete-check` / `--assignment-diff` 模式；fstype allowlist 初值；`visibility: global | partial`；
trigger 对已签发 AUTH 的效果（§6.3）；`deleted_at: null` / `deletion_time_unknown`；`branch_rules_present`、`delete_auth_floor_missing`；
record-only 分支命名；`release_evidence.method` 枚举。Rev 1 的 `merge_evidence` 与 envelope `archive[]` 已撤回。

**[A2] §4.5 的分类（针对 Rev 2 所列各项）：** 除 `delete_task_remote_branch` 的谓词与固定下限（对 Kit 合同属 substantive，但在设计委托之内，
须 Human 逐字采纳，D-5）与 trigger 对已签发 AUTH 的效果（授权语义，须 Human 采纳，D-13）外，其余均为 phase doc 层面的细化或收窄，
经批准即可；T3 起算点已按 R2A-18 修正，不再构成设计放宽。S7 为 `docs_only_paths` 编写合同时须逐字保留 D:549–550 的 authority-bearing
排除清单。Rev 3 新增的约定（上段分号后各项）经 [A3] §4 判为 phase doc 层面，批准即可。Rev 4 新增：谓词 3 的 403 解释规则（R2D3-Q-01，
待 Architecture round 4 确认，随 §4.2 合同由 Human 逐字采纳）；activity API 事后复核（R2A-23）；未处置 finding 计数（R2A-24）。

## 12. R-a 审阅 finding 处置（round 1–3）

处置取值：**resolved**（已改，列出位置）；**deviation-for-Human**（需 Human 决定或逐字采纳的偏离、例外或授权语义）；**deferred**（明确推迟
并写明原因）；**pending-Human**（文本已就绪，所依赖的 Human 动作尚未发生）。本表是 Executor 的处置建议，不是 lane 的判定；lane 判定见
[A2] §2、[Q2] §1、[A3] §2–3、[Q3] §1、§4。M-03 正式处置由 S0b 的处置记录追加 §6 追加 3 记录。

### 12.1 Round 1（针对 Rev 1）

| Finding | 严重度 | 处置（Rev 3） | 改动 / 理由 |
|---|---|---|---|
| R2A-01 | Major | resolved | 删除终端承载分支例外（§1、§4.3 T4、D-1、X6）；终端规则延后到 closeout 前的设计 revision；[A2] §2 判 resolved |
| R2A-02 | Major | resolved（Rev 3 补全） | W 纳入 Assignment（§3.1）；[A2] 判 Rev 2 为 partially（scope 未镜像 W）；Rev 3 按 R2A-16 让 R2 AUTH scope 逐项镜像 W（§8.1），并写明 record-only PR 内容的授权来源 |
| R2A-03 | Major | deviation-for-Human | ① ② 在 Rev 3 补全：删除依据改为 §7.4（R2A-15）、V-L01-27 检查固定下限、ruleset、残余竞态、merge 授权列表（R2A-17）；③ D-5 (i)。RES-8 一次性例外须 Human 明示（§4.2） |
| R2A-04 | Major | pending-Human | 文本已就绪（§3.2 S0a）；依赖 Human 对写回方案 Rev 2（`48933891bec453d34e48297f4a9e37a5ce5ad21d9d89fc2701fd647ac6ed934b`）的逐字确认，期限 2026-10-01 11:15 +08:00（R2D2-Q-02） |
| R2A-05 | Minor | resolved（Rev 3 补全） | T0–T2（Rev 2）；Rev 3 按 R2A-18 修正 T3 起算点并新增 T5 破限处理（§4.3） |
| R2A-06 | Minor | resolved | §3.1 每次 merge 前的可核验条件；条款逐条可撤回；revert 另需授权 |
| R2A-07 | Minor | resolved | §4.1 本地分支增加“未被 worktree 检出、非当前 HEAD”；§11 第 8 条 |
| R2A-08 | Minor | resolved | D-10 (a)：下限保持 18；V-L01-24 |
| R2A-09 | Minor | deferred | Ledger archive 机制延后到确有需要（§2）；[A2] §2 判“可接受的 deferred” |
| R2A-10 | Note | resolved | D-4 理由改写；兼用规则见 V-REG-2（R2A-22） |
| R2A-11 | Note | resolved | R2 AUTH trigger 与 plan / 设计绑定（§8.1） |
| R2A-12 | Note | resolved | §0 以 SHA-256 识别未落库输入；§5 补行；S1 写明 setup-python 为新增依赖 |
| R2A-13 | Note | resolved | §3.2 增加 Entry、授权来源、merge / 分支处理三列 |
| R2A-14 | Note | resolved | §7.1 E1、§7.3：S0b PR head 字节须等于最后一轮复核的字节 |
| R2D-Q-01 | Medium | resolved | 恢复 D:393（§4.1、V-L01-15、D-11）；[Q2] §1.1 判 resolved |
| R2D-Q-02 | Medium | pending-Human | 同 R2A-04；[Q2] §1.1 判 partially（待 Human 确认） |
| R2D-Q-03 | Low | resolved | 各步文件清单补齐测试与 fixture；Rev 3 另把 `scripts/kos_workspace.py` 加入 S3–S6（R2D2-Q-05） |
| R2D-Q-04 | Low | resolved | V-TPL-1 为 unittest；退出码统一；探针不可用归 V-L01-14；Rev 3 收紧 5 个含糊 V 行（R2D2-Q-06..10） |
| R2D-Q-05 | Low | resolved | V-SCH-1 / 2、V-REG-2、V-L01-26、V-CI-1；第 23 项进 R-b 核对清单 |
| R2D-Q-06 | Low | deferred（部分） | 守卫部分已改（§4.1、D-12）；归档—校验—删除流程的实现延后（§5 第 10 项）；[Q2] §1.1 判 accepted-deferral |
| R2D-Q-07 | Low | resolved | §4.3 T2 / T3 / T5；V-L01-22 |
| R2D-Q-08 | Low | resolved | 同 R2A-11；Rev 3 按 R2A-19 收紧 §6.3 的效果（D-13） |
| R2D-Q-09 | Info | resolved | §7.4；Rev 3 补分支删除 AUTH 字段与快照 digest 计算法（R2D2-Q-03 / 04） |
| R2D-Q-10 | Info | resolved | S ↔ V 对应校正；新 token 列入 §3.3 |
| R2D-Q-11 | Info | resolved | §11 列出新约定；[A2] §4.5 已分类 |
| R2D-Q-12 | Info | resolved | §6.2 第 9 行 |
| R2D-Q-13 | Info | resolved | 现状描述“截至 `d68d1d6`”；README 归 D-7 |
| R2D-Q-14 | Info | resolved | S0a 平台证据建议；Rev 3 另要求标注取值来源（R2D2-Q-13） |

计数（28）：resolved 23、deviation-for-Human 1（R2A-03）、deferred 2（R2A-09、R2D-Q-06 部分）、pending-Human 2（R2A-04、R2D-Q-02）。

### 12.2 Round 2（针对 Rev 2）

| Finding | 严重度 | 处置（Rev 3） | 改动 / 理由 |
|---|---|---|---|
| R2A-15 | Major | resolved | 本 Assignment 的删除与白名单判定以 §7.4 为权威依据，`--branch-delete-check --accept-proposed` 输出只作辅助证据（§3.3、§3.2 S3 行、§4.2、§7.4）；须 Human 采纳 D-14 (a)（R2D3-Q-08） |
| R2A-16 | Minor | resolved | R2 AUTH scope 逐项镜像 W：`updated_at`、S1 的 `ready → active`、record-only 写回 PR 的内容与分支名；merge 另由条款授权（§8.1、§3.1、§4.3 T2、D-2） |
| R2A-17 | Minor | resolved（(c) 于 Rev 4 补全） | (a) V-L01-27 与谓词 6 检查固定下限；(b) 谓词 3 加 `rules/branches/<b>` 为空（403 规则见 R2D3-Q-01）；(c) 写明残余竞态；[A3] 判 Rev 3 的事后复核方法无法执行（partially），Rev 4 按 R2A-23 改为 activity API `before` 复核；(d) §8.2 merge 授权列表含 S0b 条款，S10 分支明示不覆盖；(e) record-only 分支命名 `kos-workspace-001/r2-rec-<n>-<slug>` |
| R2A-18 | Minor | resolved | T3 自删除时刻起算，不可观察时以观察时刻并标 `deletion_time_unknown`；T5 破限记入 History、暂停 merge 条款、交 Human（§4.3；V-L01-22） |
| R2A-19 | Minor | deviation-for-Human | §6.3 收紧为 [A2] 建议 (b) 的语义；仍属授权语义，须 Human 在批准 Decision 中逐字采纳（D-13） |
| R2A-20 | Note | resolved | D:397 → D:396（D-12）、D:399 → D:398（§11 第 8 条）；§5 第 19 项改为“[A1] §5：基本满足”；删除“两条 lane 均同意”等无法核实的表述，引述一律注明 [A1] / [Q1] / [A2] / [Q2]（§0 简记，§9） |
| R2A-21 | Minor | deviation-for-Human | RES-8 例外补全：主来源、仓库与确切 ref、时点、失效条件、“不构成先例”（§4.2）；例外本身须 Human 明示 |
| R2A-22 | Note | resolved | V-REG-2 显式列出兼用集合 `{phase_execution, plan_only, cleanup_task_resources}` |
| R2D2-Q-01 | Medium | deviation-for-Human | D-5 与 §4.2 写明 RES-8 的替代判据：谓词 4 以 S0a 已合并 + Human 对方案 Rev 2 的逐字确认代替；谓词 6 以 Human 在 S0b 批准确认中的逐字明示代替；二者写入 receipt；谓词 1、2、3、5 不变。依赖 Human 明示 |
| R2D2-Q-02 | Low | resolved | R2A-04 与 R2D-Q-02 改为 pending-Human，并更新计数（§12.1） |
| R2D2-Q-03 | Low | resolved | §7.4 第 6 项逐字段列出分支删除 AUTH 的检查，适用 S0b 起全部删除 |
| R2D2-Q-04 | Low | resolved | §7.4 第 3 项给出快照 digest 的手工计算命令与基准提交（S0a squash commit）；S3 起 `--digest` 复现 |
| R2D2-Q-05 | Low | resolved | `scripts/kos_workspace.py`（只追加）加入 S3–S6 文件清单 |
| R2D2-Q-06 | Low | resolved | 同 R2A-22 |
| R2D2-Q-07 | Low | resolved | V-SCH-2 改为结构性规则：`method` 枚举；命令只在 `executor_statement.command` |
| R2D2-Q-08 | Low | resolved | V-COV-1 全量相等断言在 S8 加入（S8 清单含覆盖测试与 fixture），S9 只运行 |
| R2D2-Q-09 | Low | resolved | V-L01-26 以默认分支 first-parent 历史定义“后续改动” |
| R2D2-Q-10 | Low | resolved | V-F01-7 输入 `--step` 与机器可读 allowlist（S4 fixture）；`merge_authorization_unresolved` 退出 2（§4.2、V-L01-25） |
| R2D2-Q-11 | Low | resolved | 同 R2A-17 (e) |
| R2D2-Q-12 | Info | resolved | 同 R2A-20 的行号更正 |
| R2D2-Q-13 | Info | resolved | S0a History 标注具体值的取值来源（§3.2 S0a 行） |
| R2D2-Q-14 | Info | resolved | V-L01-10 注明注入 fake mount 探针 |

计数（22）：resolved 19、deviation-for-Human 3（R2A-19、R2A-21、R2D2-Q-01）。


### 12.3 Round 3（针对 Rev 3）

| Finding | 严重度 | 处置（Rev 4） | 改动 / 理由 |
|---|---|---|---|
| R2A-23 | Minor | resolved | §4.2 残余竞态：删除后以 activity API（`activity_type=branch_deletion&ref=refs/heads/<b>`）的 `before` 复核 `head_sha`；2026-09-30 13:59 +08:00 只读 GET 实测可用，`before` 与 PR #16 `head.sha` 一致；不可用时 receipt 写“事后 SHA 不可验证”；§7.4 第 8 项、§8.3 第 10 项 |
| R2A-24 | Minor | resolved | §3.1 每次 merge 前条件与 §7.4 第 9 项加入“未处置 finding 计数为零”，作为 D-13 的执行点；D-13 本身仍须 Human 逐字采纳（R2A-19） |
| R2A-25 | Note | resolved | §8.2 写明分支删除 AUTH 的 extension `version` 为 `"1.0-proposed"`；§7.4 第 6 项逐字核对 |
| R2A-26 | Note | resolved | W 写明 S1 只允许 lifecycle `ready → active`；S4 allowlist fixture 取 W 与 R2 AUTH scope 中较窄者 |
| R2D3-Q-01 | Medium | deviation-for-Human | 谓词 3：逐字 403 “Upgrade to GitHub Pro or make this repository public to enable this feature.” 视为无适用 ruleset，原文进 receipt；其他非 200 → `UNKNOWN`（退出 2）；V-L01-25 加正反例。2026-09-30 13:59 +08:00 只读 GET 复现该 403。属解释性规则，待 Architecture round 4 确认，随 §4.2 合同由 Human 逐字采纳 |
| R2D3-Q-02 | Medium | resolved | §4.2 RES-8 例外：谓词 1 的白名单 / 有界类别与谓词 2 的仓库改以例外“范围”条目（仓库 + 批准确认中逐字写出的 ref）核对，其余条件不变，原文进 receipt；例外本身仍见 R2A-21 |
| R2D3-Q-03 | Low | resolved | §8.1 示例中引号已转义，并注明须能被 `json.loads` 解析；本文件全部 `json` 围栏已用 Python `json.loads` 校验 |
| R2D3-Q-04 | Low | resolved | §10 恢复为：判为设计放宽，或 substantive 且未经 Human 逐字采纳，即停止 |
| R2D3-Q-05 | Info | resolved | §7.4 第 3 项命令改用 `~~~` 围栏 |
| R2D3-Q-06 | Info | resolved | §3.3 写明按 `res_id` 字符串 Unicode 码点序排序 |
| R2D3-Q-07 | Info | resolved | §7.4 第 6 项写出 `responsibilities.product_approver` 字段路径与当前字面值 |
| R2D3-Q-08 | Info | resolved | §7.4 第 6 项注明只适用于经 §8.2 AUTH 的删除；R2A-15 注明须 D-14 采纳 |

计数（12）：resolved 11、deviation-for-Human 1（R2D3-Q-01）。

## Revision log

| Rev | Date | Trigger | Change | Affected sections | Approval ref | Supersedes |
|---|---|---|---|---|---|---|
| 1 | 2026-09-30 Asia/Shanghai | `AUTH-KOS-WORKSPACE-001-PLAN-2`（R2 phase doc 起草） | 初稿（sha256 `8dfb66c3134acd19939379e5c8e63f60edd160f8b5532cb95f8552696023ac05`） | 全部 | 由引用本文件 digest 的 Decision 记录（本正文不记录批准状态） | none |
| 2 | 2026-09-30 Asia/Shanghai | `independent_review_findings`：R-a round 1（Architecture `322c6a1884032ad7d9b88639af815207e3d324f06170168245bac66e0f0a31da`，Quality `b561ea38c13bae18b8a12dd9b5deb76b6e63cba8e4245292878ce1e8942653b4`）；记录写回方案 Rev 2 | substantive：删除终端例外；S0a 授权来源改为写回方案 Rev 2；白名单纳入 Assignment；新增 §4.2 分支删除 action 与 §4.3 承载规则；恢复 D:393；merge 条款条件；新增 V 行；R2 AUTH 绑定与 trigger；D-10 改向；新增 D-1b、D-11、D-12；新增 §11 新约定清单与 §12 处置表；一级节号与 Rev 1 对齐，新增 §4.2、§4.3、§7.4、§8.2、§12 | §0、§1、§2、§3、§4、§5、§6、§7、§8、§9、§10、§11、§12 | 同上；须经 R-a round 2 | Rev 1 |
| 3 | 2026-09-30 Asia/Shanghai | `independent_review_findings`：R-a round 2（Architecture `d020fe1042877c850bbff06aa90c9227243c403ac405736ebfbac143e48c853e`，Quality `36bdb3ff182e3cffa8f6ace10b428c696f8e55f24cece054fba1f58459edf310`），针对 Rev 2 `b32c23b09e0702ecab05a8133b33e8aeb4c29b9ee81741230bf4c1363a1e8581` | substantive：本 Assignment 删除依据改为人工核对（D-14）；R2 AUTH scope 镜像 W 并覆盖 record-only PR 内容；§4.2 加 ruleset、竞态、下限 V 行、merge 授权列表、RES-8 例外全文与替代判据；§4.3 T3 起算点与 T5 破限处理；§6.3 trigger 效果收紧（D-13）；§7.4 扩充；5 个 V 行收紧，新增 V-L01-27（共 60 个）；新增 D-13、D-14；审阅引述改为带来源；§12 分 round 1 / round 2 | §0、§2、§3、§4.2、§4.3、§5、§6.1、§6.3、§7.1、§7.3、§7.4、§7.5、§8、§9、§10、§11、§12 | 同上；须经 R-a round 3 窄 diff 复核 | Rev 2 |
| 4 | 2026-09-30 Asia/Shanghai | `independent_review_findings`：R-a round 3（Architecture `7f3822007ca97dd00474103c96fa1702a324c6e0cff033f529289dea538c1006`，Quality `8487ed7b6e63e1977ad5f7a7edbb3b1221437a57d3cfa73fadbd9a0e8aeadf0e`），针对 Rev 3 `8deb30b83096c57a898bd97bf299f981aa9edf4a69877c6e9a2d88403ff27702` | substantive（窄）：谓词 3 的 403 规则；RES-8 例外的谓词 1、2 改按例外范围核对；事后复核改用 activity API `before`；每次 merge 前加未处置 finding 计数；§8.2 写明 extension version；W / S4 fixture 的 S1 限制；§8.1 JSON 修复；§10 stop condition 恢复；新增 §8.3 逐字采纳清单；Info 项；V 行仍 60 个 | §0、§3.1、§3.2、§3.3、§4.2、§6.1、§7.1、§7.3、§7.4、§8、§8.1、§8.2、§8.3、§10、§11、§12 | 同上；须经 R-a round 4 窄 diff 复核 | Rev 3 |
