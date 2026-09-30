# KOS-WORKSPACE-001 R2 phase doc Rev 4：Quality 第四轮复核（窄 diff）

- **reviewer_ref：** Grok Bot agent "KOS Quality Reviewer"（agent id `a5c8e452-45a6-436f-bd24-be2a3668c72d`），独立 Quality lane，只读
- **性质：** R-a round 4，窄范围复核。输入是 Rev 3 → Rev 4 的 diff，范围是 R2D3-Q-01..08 的处置，以及 Rev 4 新增的内容。本文不批准 phase doc，不接受任何 Decision，不签发或消耗 AUTH，也不授权 S0a 或任何分支删除
- **被审对象：** `/workspace/kw001/drafts/kos-workspace-001-phase-R2.md`（Rev 4）
  - sha256 `7e46d4411e407a3ef381417129dc21daf7f91cd11fc837152df44c78cc395b55` ✓
  - git blob `622aaf020763313bc68dc533be49d86a54561693` ✓
  - 777 行 ✓，107261 B，mtime 14:02:26
- **对照：**
  - Rev 3 原字节 `kos-workspace-001-phase-R2.rev3.md`：sha256 `8deb30b83096c57a898bd97bf299f981aa9edf4a69877c6e9a2d88403ff27702` ✓
  - 提供的 diff `phase-R2-rev3-to-rev4.diff`：sha256 `b8a75c5c4a36e0a3ee6504bed27009d75bd21c94ee669064e8dfdfd2b0fa6798` ✓，23 个 hunk ✓（334 行）。我用 `diff -u rev3 rev4` 自行生成了一份，`cmp` 结果为**逐字节相同**
  - 上一轮本 lane 报告 `R2-phase-doc-round3-quality.md`：sha256 `8487ed7b6e63e1977ad5f7a7edbb3b1221437a57d3cfa73fadbd9a0e8aeadf0e` ✓
- **基线：** `main` = `d68d1d6da54c25878b719431c0b487104769337a`，**未移动**。`git fetch` 后 `origin/main` 相同；`matching-refs/heads` 只有 `refs/heads/main`
- **S0a 状态（14:04 查询）：** **尚未合并，也尚未开 PR**
  - 最新 PR 仍是 #16（merged 11:15:45），没有新分支；
  - 最新事件仍是 11:15:47 / 11:15:48 的两条 DeleteEvent；
  - 期限 **2026-10-01 11:15 +08:00**，尚未到期。
- **日期：** 2026-09-30 14:15 左右（Asia/Shanghai）
- **取数方式：**
  - 本地：`sha256sum`、`git hash-object`、`diff`、`cmp`、`grep`，以及 Python 解析 fence 中的 JSON、V 行、哈希（L 表示 Rev 4 行号，D 表示设计 Rev 3 `d68d1d6:docs/design/kos-workspace-001-resource-ledger-lease-planning.md` 的行号）
  - GitHub 只读 GET（`gh api -i`，身份 `shchnk1103`）：`rules/branches/<b>`、`rulesets`、`branches/<b>`、`activity`、`pulls/15`、refs、pulls、events
  - scratch validator：`d68d1d6` 的 `scripts/kos_validate.py`，用完已删除
- **证据等级：**
  - 哈希、diff、JSON 解析、digest 命令输出、GitHub 响应、validator 诊断：Quality 复现
  - Human 是否已确认：不可见。据任务说明，Human 尚未确认写回方案 Rev 2
- **没能核验：**
  - Architecture round 3 报告 `R2-phase-doc-round3-architecture.md`：只核了哈希 `7f3822007ca97dd00474103c96fa1702a324c6e0cff033f529289dea538c1006` ✓，没读内容。因此没有核对 R2A-23..26 的处置，也没有核对 [A3] 各处引述
  - S0a squash commit 上的真实台账快照 digest：该 commit 尚不存在
  - 分支删除 AUTH 上 `extensions["kos.resource-ledger"]` 除 `version` 以外的字段形态：文中没有给出，scratch 用的是我自拟的形态
- **独立性：** 与 Executor 或 Architecture lane 没有共享结论。本文只写这一份报告文件，不做 commit、push、PR 或任何 GitHub 写操作

## 结论

**Bounded Pass with conditions（有界通过，附条件）。**

Rev 4 如实、窄幅地处置了 R2D3-Q-01..08：
- 谓词 3 的 403 规则只放行"HTTP 403 且 `message` 逐字等于那句升级提示"这一种情况，其他任何非 200 都是 `UNKNOWN`。我实测三个端点，message 与文中原文逐字节相同；
- RES-8 的谓词 1、2 改按例外自身的"范围"条目核对，仍只限 RES-8，普通分支的谓词没有改动；
- 全文唯一的 JSON 块能被 `json.loads` 解析；
- §10 stop condition 已改为我上一轮的建议；
- 4 个 Info 项都已落实；
- V 行仍是 60 个；
- 引用的 21 个 64 位值、4 个 40 位值与 digest 自检值全部复算一致。

没有发现放宽删除或 merge 路径、删减 exclusions、扩大 AUTH scope、移除 stop condition 的改动。新增的"未处置 finding 计数为零"是一道新的 merge 门槛，属于收紧。

新发现只有 Low 2、Info 3，没有 Medium 或以上，都不阻止批准。

"附条件"的原因不在文档本身，而在批准前还须完成的外部动作，见 §5。

**E5 按原文现在是否可满足：是。** 文档内部已没有让 RES-8 或普通分支"按原文删不掉"的矛盾。但 E5 实际能否成立，取决于 §5 所列的 Human 动作与期限。

## 1. R2D3-Q-01..08 状态

| ID | 原级别 | Rev 4 §12.3 处置 | Quality 状态 | 依据（Rev 4 实文与复现） |
|---|---|---|---|---|
| R2D3-Q-01 | Medium | deviation-for-Human | **resolved**（这条解释性规则仍须 Architecture 确认，并由 Human 随 §4.2 合同逐字采纳，见 §8.3 第 4 项） | 见 §2.1 |
| R2D3-Q-02 | Medium | resolved | **resolved** | 见 §2.2 |
| R2D3-Q-03 | Low | resolved | **resolved** | 全文 fence 共 2 个：L488 `~~~sh` 与 L530 ```` ```json ````。后者用 `json.loads` 解析成功。行内反引号中带引号的 `{…}` 片段没有不能解析的。L557 注明"示例须能被 `json.loads` 解析" |
| R2D3-Q-04 | Low | resolved | **resolved** | L639 改为"判为设计放宽，或判为 substantive 且没经 Human 在批准 Decision 中逐字采纳，即停止"，与我上一轮的建议逐字一致。它比 Rev 3 严格。相对 Rev 2 的"判为 substantive 即停止"，只为"Human 已在批准 Decision 中逐字采纳"的项留了口子，而逐字采纳正是这些项的授权来源（§8.3），所以我认为不是放宽 |
| R2D3-Q-05 | Info | resolved | **resolved** | 命令改放在 L488–490 的 `~~~sh` 围栏中。我从围栏原样取出命令，只替换 `<S0a-squash>` 为 `d68d1d6`，运行两次都输出 `36113dca587c9f9db060d6e0b5477c7dbc65b1ee7ed20a41c2c173c09f839606`，与文中自检值一致 |
| R2D3-Q-06 | Info | resolved | **resolved** | L166 写明按 `res_id` 字符串的 Unicode 码点序（Python 默认 `sorted`），与命令实现一致 |
| R2D3-Q-07 | Info | resolved | **resolved** | L495–499 写出 `responsibilities.product_approver` 的字段路径和字面值 `Human Product Owner DoubleShy0N acting as Product Lead`。我对 `d68d1d6` 上的 Assignment 核对过，一致 |
| R2D3-Q-08 | Info | resolved | **resolved** | 第 6 项限定为"经 §8.2 AUTH 的删除；RES-8 见第 8 项"；§12.2 的 R2A-15 行注明"须 Human 采纳 D-14 (a)" |

**计数：** resolved 8、partially 0、open 0、accepted-deferral 0。

## 2. 重点核对

### 2.1 谓词 3 的 403 规则（L222–227）

- **判定结构：**
  - HTTP 200 且为空数组 → 本项成立；
  - HTTP 200 且非空 → `branch_rules_present`，退出 1；
  - HTTP 403 **且** `message` 逐字等于那句升级提示 → 本项成立，响应码与原文逐字写进 receipt；
  - **其他任何非 200**（明文包括其他 403、404、5xx）→ `UNKNOWN`，退出 2。

  不是"凡 403 即视为没有 ruleset" ✓。
- **逐字节比对（14:0x 只读 GET）：** `rules/branches/main`、`rules/branches/docs/kos-workspace-001-r1-writeback`、`rulesets` 三个端点都返回 `HTTP/2.0 403 Forbidden`。body 里的 `message` 为 `'Upgrade to GitHub Pro or make this repository public to enable this feature.'`，与 L224 引号内的文字 Python `==` 为真，UTF-8 字节也相等，句末的句点一致。body 的 `status` 字段为 `"403"`。
- **补充观察：** 对一个不存在的分支（`rules/branches/nonexistent-zzz`），这个接口返回的也是同一个 403。可见它与分支无关，不能证明分支存在或未受保护。分支存在与否以及 `protected: false`，要靠 `branches/<b>` GET 另行判断：`branches/main` → `protected: false`；不存在的分支返回 404 "Branch not found"。这个 GET 在非 200 时怎么处理，文中没有单独写（R2D4-Q-03）。
- **V-L01-25（L371）的正反例覆盖：**

  | 情形 | 是否覆盖 |
  |---|---|
  | 逐字 403 → 本项成立，原文进 receipt | ✓ |
  | 其他 body 的 403 → 退出 2 | ✓ |
  | 5xx → 退出 2 | ✓ |
  | 200 且非空 → `branch_rules_present` | ✓（"含 ruleset 非空"） |
  | 200 且空数组 → 正例 | 由"正例 → 退出 0"隐含 |
  | **404 → 退出 2** | **没有列出**（R2D4-Q-01） |

- **按 message 字符串匹配是否脆弱：**
  - 它确实依赖 GitHub 的措辞。但措辞一变，匹配就失败，结果落到 `UNKNOWN`（退出 2），删不掉，不会误删，所以这种脆弱是 fail-safe 的；
  - 代价是可用性：措辞一变，R2 的全部删除都会停下，需要修订文档才能恢复，而且不能临时改个解释了事（R2D4-Q-05，Info）；
  - 如果仓库改为 public 或升级套餐，接口会返回 200，自动转入"200 且为空"的判定，不会继续沿用 403 的解释；
  - 仓库 owner 类型为 `User`，不存在 org 级 ruleset 的问题。

### 2.2 RES-8 例外（L251–262）

- **谓词 1、2 的新核对方式（L258–259）：** 谓词 1 的"在白名单或有界类别内"与谓词 2 的"AUTH 所列仓库"，改用本例外的"范围"条目核对：仓库 `github.com/shchnk1103/kos-agent-kit`，加上批准确认中逐字写出的 ref。谓词 1 的 `kind`、`state`、`release_trigger`、`owner` 条件和谓词 3、5 不变；这句话的原文写进 receipt ✓。
- **仍只限 RES-8：**
  - 小节标题与"范围"条目都只点名 RES-8；
  - "不构成先例：此后一切远端分支删除都须经 §4.2 的 AUTH" 保留；
  - §8.2 白名单仍为空；
  - 失效条件保留：S0b 未获批准、方案 Rev 2 被取代或撤回、S0a 未合并、head 不符、批准确认没有逐字明示。
- **不能挪用到其他分支：** 替代判据全都绑在"RES-8 行 `locator` 的逐字值"和"方案 Rev 2（`48933891…`）第 6 项"上，§8.3 第 6 项要求批准确认把 ref 逐字写出来。其他分支拿不出同样的来源。
- **"范围"条目可核验：**
  - 仓库是固定字面值；
  - ref 要同时等于 S0a 合并后 `main` 上 RES-8 行的 `locator`，以及批准确认中的逐字写法。二者不一致时，会落入"批准确认没有逐字明示"这条失效条件。建议把"不一致即失效"写成明文，见 R2D4-Q-04（Info）；
  - 批准确认本身按 E2 与 D-9，引用完整 digest 并逐字引述。
- **普通分支的检查没有被削弱：** diff 中 §4.2 谓词 1、2、4、5、6 的正文都没变。谓词 3 由 Rev 3 的"返回空数组"改成了"200 且空数组，或逐字 403"：相对 Rev 3 这是放开了一种情况，但 Rev 3 那种写法在本仓库根本无法满足；相对 Rev 2 没有 ruleset 检查的状态，仍然更严。放开的范围有界，并作为 §4.2 合同的一部分交 Human 采纳（§8.3 第 4 项），我不算作静默放宽。
- **E5 可满足性：**
  - 谓词 1、2 按"范围"条目核对；
  - 谓词 3 按 403 规则（本仓库实测成立），加上 `branches/<b>` 的 `protected: false`；
  - 谓词 4、6 用替代判据；
  - 谓词 5 用 `ls-remote`；
  - 删除后 404 加上 activity API 复核（见 §2.3）。

  整条路径按原文可以走通 → **E5 按原文可满足**。

### 2.3 activity API 事后复核（L237–241，R2A-23）

我只读 GET 复现了两条记录，都与 PR head 一致 ✓：

| 查询 | `before` | 删除时间 | 对照 |
|---|---|---|---|
| `activity?activity_type=branch_deletion&ref=refs/heads/docs/kos-workspace-001-r1-closeout` | `f06f0606d730aebf34a8b6cd41922b5018285187`（`after` 为 40 个 0） | 03:15:47Z，即 **11:15:47 +08:00** | 等于 PR #16 `head.sha` ✓，actor `shchnk1103` |
| `…&ref=refs/heads/docs/kos-workspace-001-r1-record-correction` | `1d3017352da6a66ea3e5866c1c37c04efa3d46c3` | 11:15:48 +08:00 | 等于 PR #15 `head.sha` ✓ |

文中"端点可用、`before` 等于 PR #16 head、删除时刻 11:15:47 +08:00"的陈述已复现。"查不到记录时写'事后 SHA 不可验证'"这个兜底，没有规定重试或等待的时间窗口（R2D4-Q-04，Info）。

### 2.4 放宽与回退检查

| 检查 | 结果 |
|---|---|
| 删除路径 | 没有放宽，谓词 3 的有界变化见 §2.2。事后复核由"DeleteEvent 加 PR head"改为 activity API `before`：更可靠，而且 `before` 不等时停止并交 Human |
| merge 路径 | **收紧**。§3.1（L128）加入"未处置 finding 计数为零"（§7.4 第 9 项，L504–506），作为 D-13 的执行点。§8.3 第 3 项把它写进每条 merge 条款 |
| exclusions | 没有变化。§8.1 仍是 13 个（diff 中 exclusions 行未改），§4.2 仍是 11 个 |
| AUTH scope | §8.1 scope 只把 `extensions["kos.resource-ledger"]` 的引号转义了，语义不变。W（L122）与 S4 fixture 把 S1 限定为只能改 lifecycle `ready → active`，**收窄**。§8.2 加了 AUTH 上 extension `version` `"1.0-proposed"`，与 D:42–44（"合同采用前的自用记录写 `-proposed`"）一致，我核对过设计原文 |
| stop conditions | 没有移除。§10 已恢复（R2D3-Q-04）；新增 merge 前的 finding 门槛 |
| V 行 | 仍为 **60** 个 V-ID（44 个表格行），与 Rev 3 相同。Rev 4 没有新增、删除或改编号；只有 V-L01-25 的判据增加了 403 与 5xx 的例子 |
| 新增 §8.3 | 列出批准 Decision 须逐字采纳的 10 项，与 E2（L435–437）、§8 引言互相指向，没有矛盾 |
| 引用 | [A3] / [Q3] 简记已定义，指向 `7f382200…` 与 `8487ed7b…`，两者都与文件哈希一致。§9 引言（L605）的简记列表没加 [A3] / [Q3]，但 §9 表中并未使用它们，没有影响。S0b Entry、E1、E4、§7.3 都已改为指向 round 4 |
| 哈希 | 文中 21 个 64 位值：20 个与文件逐一匹配（含新增的 Rev 3 `8deb30b8…`、[A3] `7f382200…`、[Q3] `8487ed7b…`），剩下 1 个是 digest 自检值，已复现。40 位值：`d68d1d6…`（commit）、`f06f0606…`（commit，即 PR #16 head）、plan blob `c3fbf1ca…`、设计 blob `3e66799b…`，都在本地仓库中存在，且类型正确。**没有错值** |

## 3. scratch validator 复跑（Rev 4 AUTH 字段）

**方法：**
1. R2 AUTH **直接用 Rev 4 §8.1 的 JSON 原文解析**，不需要任何修补。只替换占位值：phase doc 的 sha 用 Rev 4 的值，`issued_at` 为 14:10，`expires_at` 为 2026-12-31T23:59:59+08:00（scratch 值，真实值须由 Human 写出）；
2. 分支删除 AUTH 按 §8.2 构造，含 AUTH 上 `extensions["kos.resource-ledger"].version = "1.0-proposed"`。该 extension 的其余字段是我自拟的；binding 用 `d68d1d6` 上的 digest `36113dca…` 代替；
3. 其余做法同前几轮：PLAN-2 置为 consumed，合成 accepted 的批准 Decision，Assignment 设为 `phase_execution` / `ready`，分支删除 AUTH 只经 ledger extension 引用；
4. 运行 `--as-of 2026-09-30T14:15:00+08:00`。profile 为 advisory，诊断均为 warning。

| 变体 | 诊断（KOS2006 之外） | 判定 |
|---|---|---|
| 基准（Rev 4 字段） | 无 | 通过 |
| 分支删除 AUTH 不带 extension | 无 | validator 对 AUTH 上的 extension 不作要求 |
| R2 AUTH issuer 改为 `Product Lead` | KOS2437 | 负例有效 |
| R2 AUTH `supersedes_ref` 指向 PLAN-2 | KOS2436 | 负例有效 |
| phase doc binding 用占位 sha | KOS2290 | 负例有效 |
| Assignment action 改为 plan_only | KOS2437 | 负例有效 |
| as-of 2027-01-01 | 两份 AUTH 都报 KOS2293 | 负例有效 |
| 分支删除 AUTH 的 issuer、status revoked、decision_source 不存在、少 `force_flags`、action 错、consumed、空绑定、extension version 为 `9.9`、文件缺失（共 9 种） | **全部无诊断** | 再次证实 §7.4 第 1、3、4、6 项只能靠人工核对（D-14 (a)） |

scratch 目录已删除。

## 4. 新发现

| ID | 级别 | 行 | 问题 | 建议 |
|---|---|---|---|---|
| R2D4-Q-01 | Low | L371（V-L01-25） | 谓词 3 的正文明确把 404 列为 `UNKNOWN`，但 V-L01-25 只列了"其他 403 或 5xx → 退出 2"，没有 404 反例；"200 且空数组"也只由"正例"隐含 | V-L01-25 改为逐项列出：逐字 403 → 成立；其他 body 的 403 → 退出 2；404 → 退出 2；5xx → 退出 2；200 空 → 成立；200 非空 → `branch_rules_present` 退出 1 |
| R2D4-Q-02 | Low | L504–506（§7.4 第 9 项） | 计数的范围写的是"所有 required-independent lane"的 finding，但按 §7.3，一份审阅是否满足 required-independent 由 Human 判定。在 Human 判定之前，统计范围不确定，这道 merge 门槛可能被读窄 | 改为"Architecture 与 Quality 两条 lane 的全部 finding，不论独立性认定是否已作出"。这样更严，也能直接按是或否核对 |
| R2D4-Q-03 | Info | L222–223 | ruleset 接口返回的 403 与分支无关，不存在的分支也返回同一个 403。分支存在与否以及 `protected: false`，全靠 `branches/<b>` GET，而这个 GET 在非 200（如 404 "Branch not found"）时怎么处理没有写 | 补一句："`branches/<b>` 非 200 → `UNKNOWN`（退出 2）" |
| R2D4-Q-04 | Info | L241、L255、L261 | (a) "查不到 activity 记录 → 写'事后 SHA 不可验证'"，没有规定重试或等待的时间窗口；(b) RES-8 的 ref 要同时等于 `main` 上的 `locator` 和批准确认中的写法，二者不等时应当失效，但这一点只是隐含在失效条件里 | (a) 规定例如"删除后 N 分钟内重试 K 次仍查不到才写"；(b) 在失效条件中明写"两处 ref 不逐字相等" |
| R2D4-Q-05 | Info | L224 | 按 message 精确匹配是 fail-safe 的：措辞一变就是 `UNKNOWN`。但这会让 R2 的全部删除都停下来 | 注明"措辞变化只能通过文档修订、并经 Human 采纳后更新，不得临时换一种解释"；receipt 同时记下 `documentation_url` |

新发现计数：Medium 0、Low 2、Info 3。

## 5. 批准仍受什么约束

1. **Human 确认写回方案 Rev 2：** 要逐字确认（引用 sha256 `48933891bec453d34e48297f4a9e37a5ce5ad21d9d89fc2701fd647ac6ed934b`），并在 **2026-10-01 11:15 +08:00** 前合并 S0a。截至 14:04，二者都未发生。这是 E5 的前提，也是 S0b Entry 的前提。
2. **Architecture lane round 4 的结论（E4）：** 本文不能代替。403 规则在 §11 与 §12.3 中写明"待 Architecture round 4 确认"。
3. **Human 批准确认按 §8.3 逐字采纳 10 项，** 包括：
   - D-1..D-14；
   - merge 条款；
   - `delete_task_remote_branch` 合同（含 403 规则）；
   - D-13；
   - RES-8 例外（含逐字写出的 ref 和"授权按 §4.2 例外删除 RES-8"）；
   - D-14 (a)；
   - 两份 AUTH 的 `expires_at`；
   - AUTH-PLAN-2 的处置。
4. **字节一致：** S0b PR head 上本文件的字节，须等于本轮复核的 Rev 4 字节（`7e46d441…5b55`，E1、§7.3）。如果为了 R2D4-Q-01..05 再修订，就需要再做一次窄复核。这些都是 Low 或 Info，不改也不阻止批准，可以作为已知残余按 M-03 登记。
5. **§7.4 第 9 项的自指：** 本报告的 R2D4-Q-01..05 本身就是"指向本文件的未处置 finding"。它们须在 S0b 的处置记录（§6 追加 3）中按 M-03 处置后，计数才为 0，merge 才能进行。

## 边界声明

- 本文只评审 Rev 4 字节（sha256 `7e46d441…5b55`）。字节变了，本文结论不能自动沿用。
- 本文不是 Human 确认，不授权 S0a、S0b、RES-8 或其他任何分支的删除，不批准 phase doc。
- 没有读 Architecture lane 报告的内容。
- 所有 GitHub 操作都是 GET；scratch 目录已删除；`repo/` 保留。

## 收尾

- **已授权：** 无新增授权。`main` 仍为 `d68d1d6`；AUTH-PLAN-2 仍为 active / unconsumed，只限起草 phase doc；S0a 尚未开 PR。
- **待授权：**
  1. Human 逐字确认写回方案 Rev 2，S0a 在 2026-10-01 11:15 +08:00 前合并；
  2. Architecture round 4 结论；
  3. 批准确认按 §8.3 逐字采纳 10 项；
  4. S0b 中按 M-03 处置 R2D4-Q-01..05。
- **Blocker：** 文档层面**没有** blocker，E5 按原文可满足。时间上的 blocker 是：S0a 若在 2026-10-01 11:15 +08:00 前未合并，E5 不成立，按 §4.3 T5 交 Human 处置。
