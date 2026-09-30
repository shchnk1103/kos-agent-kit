# KOS-WORKSPACE-001 R2 phase doc Rev 3：Quality 第三轮复核（窄 diff）

- **reviewer_ref：** Grok Bot agent "KOS Quality Reviewer"（agent id `a5c8e452-45a6-436f-bd24-be2a3668c72d`），独立 Quality lane，只读
- **性质：** R-a round 3，窄范围复核。输入是 Rev 2 → Rev 3 的 diff，范围是 R2D2-Q-01..14 的处置，以及 Rev 3 新引入的内容。本文不批准 phase doc，不接受任何 Decision，不签发或消耗 AUTH，也不构成 S0a 的授权或 RES-8 删除的授权
- **被审对象：** `/workspace/kw001/drafts/kos-workspace-001-phase-R2.md`（Rev 3）
  - sha256 `8deb30b83096c57a898bd97bf299f981aa9edf4a69877c6e9a2d88403ff27702` ✓
  - git blob `8bd8df80430582f0dbe3121525a38781fee2177f` ✓（`git hash-object`）
  - 710 行 ✓，97287 B，mtime 13:47:31
- **对照：**
  - Rev 2 原字节 `kos-workspace-001-phase-R2.rev2.md`：sha256 `b32c23b09e0702ecab05a8133b33e8aeb4c29b9ee81741230bf4c1363a1e8581` ✓
  - 提供的 diff `phase-R2-rev2-to-rev3.diff`：sha256 `e1c1250430b56b751fb2dc4f3ddeb7990b4ba203f8fc5ef303e6b5f1bef21a7f` ✓，617 行 ✓。我用 `diff -u rev2 rev3` 自行生成了一份，与提供的 diff **逐字节相同**（`cmp` 无差异，文件头时间戳也一致）
  - 上一轮本 lane 报告 `R2-phase-doc-rereview-quality.md`：sha256 `36bdb3ff182e3cffa8f6ace10b428c696f8e55f24cece054fba1f58459edf310` ✓
- **基线：** `main` = `d68d1d6da54c25878b719431c0b487104769337a`，**未移动**。`git fetch` 后 `origin/main` 相同；`matching-refs/heads` 只有 `refs/heads/main`
- **S0a 状态（13:55 查询）：** **尚未合并，也尚未开 PR**
  - 最新 PR 仍是 #16（closed，merged 11:15:45）；
  - 没有新分支，最新事件仍是 11:15:47 / 11:15:48 的两条 DeleteEvent；
  - 期限 **2026-10-01 11:15 +08:00**，尚未到期。
- **日期：** 2026-09-30 13:55（Asia/Shanghai）
- **取数方式：**
  - 本地：`sha256sum`、`git hash-object`、`diff`、`cmp`、`sed`、`grep`，以及 Python 解析 V 行和 JSON 示例（L 表示 Rev 3 行号，D 表示设计 Rev 3 `d68d1d6:docs/design/kos-workspace-001-resource-ledger-lease-planning.md` 的行号）
  - GitHub 只读 GET（`gh api`，身份 `shchnk1103`）：refs、pulls、events、`rules/branches/<b>`、`rulesets`、`branches/<b>`、`branches/<b>/protection`
  - scratch validator：`git archive d68d1d6` 的 `scripts/kos_validate.py`，用完已删除
- **证据等级：**
  - 哈希、diff、digest 命令输出、GitHub 响应、validator 诊断：Quality 复现
  - Human 是否已确认：不可见。据任务说明，Human 尚未确认写回方案 Rev 2
- **没能核验：**
  - Architecture round 2 报告 `R2-phase-doc-rereview-architecture.md`：只核了哈希 `d020fe1042877c850bbff06aa90c9227243c403ac405736ebfbac143e48c853e` ✓，没读内容。因此没有核对 R2A-15..22 的处置，也没有核对 [A2] 各处引述是否准确
  - S0a squash commit 上的真实台账快照 digest：该 commit 尚不存在
  - 账户套餐：`gh api user` 的 plan 字段为空，只能以 403 响应原文为准
- **独立性：** 与 Executor 或 Architecture lane 没有共享结论。本文只写这一份报告文件，不做 commit、push、PR 或任何 GitHub 写操作

## 结论

**Bounded Pass with conditions（有界通过，附条件）。**

Rev 3 逐项处理了 R2D2-Q-02..14，处理是实在的：
- §12 不再过早标 resolved；
- §7.4 列出了分支删除 AUTH 的逐字段检查，台账快照 digest 也有了手工计算命令，我复算两次得到同一值；
- 5 个含糊 V 行都已给出确定判据；
- `scripts/kos_workspace.py` 已加进 S3–S6 清单；record-only 分支有了命名；行号更正正确；
- 没有删除任何 V 行，没有改编号。V 行从 59 个增加到 **60** 个，因为新增了 V-L01-27；
- 引用的 17 个文件哈希、2 个 blob 和 digest 自检值全部复算一致。

但有 2 项 Medium 会让"RES-8 按原文可删"仍然不成立，E5 因此仍无法满足：

- **R2D3-Q-01：** Rev 3 新加的谓词 3 要求 ruleset 接口返回空数组。可这个私有仓库对 `rules/branches/<b>` 实测返回 **HTTP 403**，原文是"Upgrade to GitHub Pro or make this repository public…"。所以谓词 3 对**所有**分支都永远不满足。
- **R2D3-Q-02：** RES-8 例外写明"谓词 1、2、3、5 不变"。但谓词 1 要求行"在白名单或有界类别内"，谓词 2 要求 remote 等于"AUTH 所列仓库"，这两处都引用一份并不存在的 AUTH。§8.2 的白名单为空；RES-8 的 ref（建议 `docs/kos-workspace-001-r1-writeback`）也不带 `kos-workspace-001/r2-` 前缀。

两项都是 fail-closed：结果是删不掉，不会误删，所以没有削弱安全规则。修法都只是改一句话，但要改被审字节，改完需要一次窄复核。

## 1. R2D2-Q-01..14 状态

| ID | 原级别 | Rev 3 §12.2 处置 | Quality 状态 | 依据（Rev 3 实文） |
|---|---|---|---|---|
| R2D2-Q-01 | Medium | deviation-for-Human | **partially** | **已做到的：** L239–250 与 D-5（L569）给出谓词 4 和 6 的替代判据。谓词 4 用"S0a PR `merged: true`、`head.sha` 等于登记的 head，加上 S0a History 中 Human 对方案 Rev 2 的逐字确认"。谓词 6 用"Human 在 S0b 批准确认中的逐字明示"。二者原文写入 receipt。范围只限 RES-8：仓库固定、ref 逐字写进批准确认、"不构成先例"。§8.2 白名单为空（L548），没有放宽其他分支。可核验性：方案 Rev 2 以完整 sha256 `48933891…` 标识，另两处要求逐字引文。E5（L429）、T1、§7.4 第 8 项（L482）彼此一致；时点"S0b 全绿后、合并前，≤ 24h"与 T1、T2 一致。**没做到的：** 谓词 1、2 的字面前提对 RES-8 不成立（R2D3-Q-02）；谓词 3 在本仓库不可满足（R2D3-Q-01）。所以"按原文可删"仍不成立 |
| R2D2-Q-02 | Low | resolved | **resolved** | §12.1 L647 与 L659：R2A-04 和 R2D-Q-02 标为 `pending-Human`，并写明期限。新增处置取值 `pending-Human`（L636–637）。计数（L673）28 项 = 23 / 1 / 2 / 2，我复算一致 |
| R2D2-Q-03 | Low | resolved | **resolved** | §7.4 第 6 项（L477–480）列出：文件存在；被 extension 引用且不在顶层；`status`、`action`、`target`、`issuer_role`、`consumption_state`、非空绑定、`supersedes_ref: null`。第 5 项加了"晚于核对时刻"。每项都能人工判是或否。issuer 的字面值见 R2D3-Q-07（Info） |
| R2D2-Q-04 | Low | resolved | **resolved** | §7.4 第 3 项（L471–474）给出命令，基准是 S0a squash commit。我在 `d68d1d6` 上原样运行（只替换 `<S0a-squash>`）**两次**，都得到 `36113dca587c9f9db060d6e0b5477c7dbc65b1ee7ed20a41c2c173c09f839606`，与文中自检值一致；用完整 40 位 SHA 运行结果相同。算法与 §3.3（L162–164）一致：按 `res_id` 排序，`sort_keys`，紧凑分隔符，UTF-8；该快照 7 行，无浮点数。S0a 之后的真实绑定值目前无法核验 |
| R2D2-Q-05 | Low | resolved | **resolved** | S3–S6 行（L135–138）加入 `scripts/kos_workspace.py`（只追加）；L153 注明 |
| R2D2-Q-06 | Low | resolved | **resolved** | V-REG-2（L380）显式给出兼用集合 `{phase_execution, plan_only, cleanup_task_resources}`，此外两列不相交。判据确定 |
| R2D2-Q-07 | Low | resolved | **resolved** | V-SCH-2（L378）：`created_at_source` 与 `release_evidence.method` 都是枚举；命令只能出现在 `executor_statement.command`，缺 `command` 或 `stated_by` 即拒绝。判据是结构性的，确定 |
| R2D2-Q-08 | Low | resolved | **resolved** | V-COV-1（L383）：S8 加入全量相等断言（60 个）。S8 清单（L140）含覆盖测试与 fixture；S9 只运行（L141） |
| R2D2-Q-09 | Low | resolved | **resolved** | V-L01-26（L359）以默认分支 first-parent 历史定义"后续改动"，在本地 git fixture 中可构造 |
| R2D2-Q-10 | Low | resolved | **resolved** | V-F01-7（L370）：输入 `--step` 与 `--allowlist`；未知 step 退出 64，与 §3.3 L148 一致；allowlist fixture 在 S4 清单（L136）。V-L01-25（L358）与谓词 4（L220–222）写明 `pr_not_merged` 退出 1、`merge_authorization_unresolved` 退出 2 |
| R2D2-Q-11 | Low | resolved | **resolved** | `kos-workspace-001/r2-rec-<n>-<slug>`：见 §3.1、§4.3 T2、§7.5、§8.1 scope、§8.2 有界类别（L549–550） |
| R2D2-Q-12 | Info | resolved | **resolved** | D-12（L576）改为 D:396，§11 第 8 条（L609）改为 D:398。对照设计 Rev 3（`921deb99…`）：D:396 = "No-open-files guard"，D:398 = "Force" ✓。全文已没有 D:397 或 D:399 的误引 |
| R2D2-Q-13 | Info | resolved | **resolved** | S0a 行（L131）要求 History 标注取值来源 |
| R2D2-Q-14 | Info | resolved | **resolved** | V-L01-10（L343）注明注入 fake mount 探针 |

**计数：** resolved 13、partially 1（R2D2-Q-01）、open 0、accepted-deferral 0。

## 2. 其他核对

### 2.1 §12 是否还有过早的 resolved

- R2A-04、R2D-Q-02 为 `pending-Human` ✓。
- 依赖 Human 采纳的几项都标为 `deviation-for-Human` ✓：R2A-03、R2A-19（D-13）、R2A-21 与 R2D2-Q-01（RES-8 例外）。
- R2A-15 标为 resolved（L679），但它的做法依赖 D-14 (a) 的 Human 选择。这和其他"随批准 Decision 生效"的 resolved 性质相同，我不单独算作过早。不过建议标注"须 D-14 采纳"（R2D3-Q-08，Info）。
- §12.2 计数（L702）：22 项 = 19 / 3，我复算一致。

### 2.2 放宽与回退检查

| 检查 | 结果 |
|---|---|
| 删除路径 | **没有放宽**。谓词 3 新增 ruleset，谓词 6 新增固定下限（V-L01-27），都是收紧。§8.2 白名单由"S0b 分支"改为空；有界类别加了 `owner` 条件；merge 授权改为逐条列表，S10 明示不覆盖。写明了残余竞态，并规定"不一致即停止、不自行恢复"。RES-8 例外限于一行，"不构成先例" |
| merge 路径 | **没有放宽**。D-2 新增 S0b 条款与 record-only 条款，但 R2 AUTH exclusions 仍含 `merge`，每次 merge 仍须满足 §3.1 条件；T5 破限时暂停全部条款 |
| exclusions | **没有删减**。§8.1 仍是 13 个，§4.2 仍是 11 个（"adopter 只能增加"），我逐项比对过 |
| AUTH scope | **有扩展，但显式、有界**。§8.1 scope 新增 record-only 写回 PR 的内容（限 W、限分支名）、`updated_at`、S1 的 `ready → active`（R2A-16），与 W 以及 §3.2 的"表中标明"一致。没有新的动作类别 |
| stop conditions | **有一处收窄**（R2D3-Q-04）：§10 L594 由"判为 substantive 即停止"改为"判为设计放宽即停止"。§3.1 的"任一不满足即停止，改为逐个 PR 请求 Human 授权"仍在。D-2 行删去了同义重复，但 §3.1 仍有该规则 |
| 机检权威性 | **有变化**（D-14 (a)）。本 Assignment 的删除与白名单判定改以 §7.4 人工核对为权威，工具输出（`--accept-proposed`，`non_authoritative`）只作辅助证据，"不一致即停止"。§3.3 L171–173 允许 `--branch-delete-check` 读 `1.0-proposed`，但只限只读、不作破坏性依据；`kos-cleanup --apply` 仍然永不接受。机检被降级，而机检本就是 dogfood 的一部分，这已列为 Human 决定点 D-14，我不算作静默放宽 |
| V 行 | 59 → **60**。V-ID 集合前后比对：只新增 V-L01-27（R2A-17 (a)），没有删除，没有改编号。表格行 43 → 44。V-COV-1（L383）与修订记录（L710）都写"60 个"，全文没有残留的"59" |
| 引用 | [A1]/[Q1]/[A2]/[Q2] 简记在 L47–48 定义，均指向完整 digest。Architecture 报告内容按规则没读，所以 [A2] 各处引述没有核验 |
| 哈希 | 文中 18 个 64 位值：17 个与文件逐一匹配（human-seen、drafts、review 目录、`d68d1d6` 树），剩下 1 个是 digest 自检值，已由命令复现。40 位值：`d68d1d6…`、plan blob `c3fbf1ca…`、设计 blob `3e66799b…`，均与 `d68d1d6` 树一致。**没有错值** |
| JSON 示例 | **回退**（R2D3-Q-03）：§8.1 JSON 示例在 Rev 2 能解析，在 Rev 3 不能 |

## 3. scratch validator 复跑（Rev 3 AUTH 字段）

**方法：**
1. 从 Rev 3 L508–531 **直接解析** §8.1 的 JSON 示例。它原样无法解析（R2D3-Q-03），所以只把 L522 scope 中的 `"kos.resource-ledger"` 两个引号转义，其余字节不动；
2. 占位值替换：phase doc binding 用 Rev 3 的 sha，`issued_at` / `expires_at` 用 13:55 与 2026-12-31T23:59:59+08:00。后者只是 scratch 值，真实值须由 Human 写出；
3. 分支删除 AUTH 按 §8.2：binding identity 为 `kos.resource-ledger rows @ KOS-WORKSPACE-001 @ d68d1d6…`，sha 用 `36113dca…` 代替 S0a squash 上的值，因为后者尚不存在；exclusions 11 个；
4. 其余做法同上一轮：PLAN-2 置为 consumed，合成 accepted 的批准 Decision，Assignment 设为 `phase_execution` / `ready`，分支删除 AUTH 只挂在 `kos.resource-ledger.authorization_refs`；
5. 运行 `--as-of 2026-09-30T14:00:00+08:00`。templates profile 为 advisory，诊断均为 warning。

| 变体 | 诊断（KOS2006 之外） | 判定 |
|---|---|---|
| 基准（Rev 3 字段：8 个 triggers、3 个 binding、13 个 exclusions） | 无 | 通过 |
| R2 AUTH issuer 改为 `Product Lead` | KOS2437 | 负例有效 |
| R2 AUTH `supersedes_ref` 指向 PLAN-2 | KOS2436 | 负例有效 |
| phase doc binding 用占位 sha | KOS2290 | 负例有效 |
| Assignment action 改为 plan_only | KOS2437 | 负例有效 |
| as-of 2027-01-01 | 两份 AUTH 都报 KOS2293 | 负例有效 |
| 分支删除 AUTH 的 issuer、status revoked、decision_source 不存在、少 `force_flags`、action 错、consumed、空绑定、文件缺失（共 8 种） | **全部无诊断** | 证实 §7.4 第 3、4、6 项必须人工核对 |
| 另测：§8.1 示例原样作为 R2 AUTH 记录 | KOS2114（JSON 无法解析）、KOS2103、KOS2402 | 会大声失败，不会静默；但原样复制就不能用 |

scratch 目录已删除。

## 4. 新发现

| ID | 级别 | 行 | 问题 | 建议 |
|---|---|---|---|---|
| R2D3-Q-01 | **Medium** | L218–219（谓词 3）、L482（§7.4 第 8 项）、L358（V-L01-25） | Rev 3 新增谓词 3："`repos/<owner>/<repo>/rules/branches/<b>` 返回空数组"。本轮只读 GET 实测，这个私有仓库的 `rules/branches/main`、`rules/branches/docs/kos-workspace-001-r1-writeback`、`rulesets`、`branches/main/protection` 全部返回 **HTTP 403**："Upgrade to GitHub Pro or make this repository public to enable this feature."（`branches/main` 的 `.protected` 可取到，值为 `false`）。所以谓词 3 对所有分支都不可满足：RES-8、S0b 和 S1–S9 的删除都会停住，E5 不成立。结果是 fail-closed，不是放宽 | 在 §4.2 写明：这个 403 连同上述原文，是"该仓库 ruleset 功能不可用、因此不可能有 ruleset 生效"的平台证据，要逐字记进 receipt；其他任何非 200 的响应一律 `UNKNOWN`（退出 2）。V-L01-25 加一条正例（fake observer 返回该 403）和一条反例（其他 403 或 5xx → 退出 2）。这是解释性规则，建议交 Architecture 确认 |
| R2D3-Q-02 | **Medium** | L246（"谓词 1、2、3、5 不变"）、L215–217、L548 | RES-8 例外只替换了谓词 4 和 6。谓词 1 的"在白名单或有界类别内"与谓词 2 的"AUTH 所列仓库"，对 RES-8 都指向一份不存在的 AUTH：§8.2 白名单为空，RES-8 的 ref 不带 `kos-workspace-001/r2-` 前缀。按原文，谓词 1 会得到 `row_outside_snapshot_or_bounds`，E5 仍然无法满足 | 在 L246 改为：对 RES-8，谓词 1 的"白名单或有界类别"与谓词 2 的"AUTH 所列仓库"，改用本例外"范围"条目（L243）核对，即仓库，加上批准确认中逐字写出的 ref。谓词 1 的 kind、state、release_trigger、owner，以及谓词 3、5 不变。把这一句写进 receipt |
| R2D3-Q-03 | Low | L522 | §8.1 JSON 示例在 Rev 3 无法解析：scope 中 `extensions["kos.resource-ledger"]` 的引号没有转义。Rev 2 能解析，这是回退。原样复制进记录，validator 会报 KOS2114、KOS2103，Assignment 报 KOS2402 | 改为 `extensions[\"kos.resource-ledger\"]`，或去掉引号；加一句"示例须能被 `json.loads` 解析" |
| R2D3-Q-04 | Low | L594（§10） | Stop condition 由"判为 substantive 即停止"收窄为"判为设计放宽即停止"。substantive 但不属放宽、又没经 Human 采纳的改动，不再自动停止 | 改为"判为设计放宽，或 substantive 且没经 Human 在批准 Decision 中逐字采纳 → 停止" |
| R2D3-Q-05 | Info | L473 | 命令写在 Markdown 行内代码里，命令中的反引号（`` `{3} ``）会提前结束代码 span，渲染后的页面上命令会断开。从原始字节复制可以正常运行，我已验证 | 改用 `~~~` 围栏代码块 |
| R2D3-Q-06 | Info | L162、L473 | "按 `res_id` 排序"没说是字符串序还是数值序。当前 8 行以内没有影响；满 10 行后，`RES-10` 会排在 `RES-2` 前面，S3 的 `--digest` 实现可能与手工命令不一致 | 写明"按 `res_id` 字符串的 Unicode 码点序（Python 默认 `sorted`）" |
| R2D3-Q-07 | Info | L479 | 第 6 项"`issuer_role` 逐字等于 `product_approver`"：人工核对需要字面值。按 KOS2437 的语义（`kos_validate.py` L1190），它指 Assignment 的 `responsibilities.product_approver`，在 `d68d1d6` 上的值是 `Human Product Owner DoubleShy0N acting as Product Lead` | 写明字段路径和当前字面值 |
| R2D3-Q-08 | Info | L477、L679 | 第 6 项写"S0b 起每次删除前"，但没说是否适用于 RES-8（RES-8 走例外，不经该 AUTH）。R2A-15 标 resolved，却依赖 D-14 (a) 的 Human 选择 | 第 6 项注明"适用于经 §8.2 AUTH 的删除；RES-8 见第 8 项的替代判据"；R2A-15 注明"须 D-14 采纳" |

新发现计数：Medium 2、Low 2、Info 4。

## 5. 批准仍受什么约束

1. **文档修订（Quality 条件）：** R2D3-Q-01 与 R2D3-Q-02 必须在批准前改进被审字节，形成 Rev 4。按 §7.3 与 E1，S0b 上的字节必须等于最后一轮复核过的字节，所以 Rev 4 需要一次窄 diff 复核。R2D3-Q-03 与 R2D3-Q-04 建议一并改；Info 项可选。
2. **Human 确认（与本文无关，但硬性）：** Human 要逐字确认写回方案 Rev 2（sha256 `48933891bec453d34e48297f4a9e37a5ce5ad21d9d89fc2701fd647ac6ed934b`），S0a 要在 **2026-10-01 11:15 +08:00** 前合并。截至 13:55 两者都未发生。
3. **Human 在批准 Decision 中逐字采纳：**
   - D-1..D-14 的选择；
   - 两份 AUTH 的 `expires_at`；
   - `delete_task_remote_branch` 合同（D-5）；
   - trigger 对已签发 AUTH 的效果（D-13）；
   - 删除依据以人工核对为准（D-14）；
   - RES-8 一次性例外，含逐字写出 ref 和"授权按 §4.2 例外删除 RES-8"。
4. **Architecture lane：** 本文没有核对 R2A-15..22 与 [A2] 引述，E4 需要该 lane 自己的 round 3 结论。

## 边界声明

- 本文只评审 Rev 3 字节（sha256 `8deb30b8…7702`）。修订后的字节不能自动沿用本文结论。
- 本文不是 Human 确认，不授权 S0a、S0b 或任何分支删除，不批准 phase doc。
- 没有读 Architecture lane 报告的内容。
- 本文所有 GitHub 操作都是 GET；scratch 目录已删除；`repo/` 保留。

## 收尾

- **已授权：** 无新增授权。`main` 仍为 `d68d1d6`；AUTH-PLAN-2 仍为 active / unconsumed，范围只限起草 phase doc；S0a 尚未开 PR。
- **待授权：**
  1. Human 逐字确认写回方案 Rev 2，S0a 在 2026-10-01 11:15 +08:00 前合并；
  2. Rev 4 修复 R2D3-Q-01 与 R2D3-Q-02 后的窄 diff 复核；
  3. 批准 Decision 中 Human 逐字采纳 D-1..D-14、`expires_at`、D-5、D-13、D-14 与 RES-8 例外。
- **Blocker：** 目前不阻止 R-a 继续，但在两件事解决前，E5 **按原文不可满足**：
  - R2D3-Q-01：ruleset 接口 403，谓词 3 对所有分支都不可满足；
  - R2D3-Q-02：RES-8 的谓词 1、2 引用不存在的 AUTH。

  另外，S0a 若在期限前未合并，E5 同样不成立，按 §4.3 T5 交 Human 处置。
