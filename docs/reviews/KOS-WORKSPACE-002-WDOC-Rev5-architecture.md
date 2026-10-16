# KOS-WORKSPACE-002 W-DOC Rev 5 差异核对：Architecture lane（只读）

- **Lane：** Architecture（只读差异核对，范围是 Rev 4→Rev 5 的 diff，以及处置 N-1..N-21 是否落实）
- **审阅时刻：** 2026-10-16 19:31 +08:00
- **前一轮：** `W-DOC-Rev4-review-architecture.md`（30648 B，sha256 `fadacad20fa24982db62295bca20e491ec716578218b0ddbb44769222628fde8`），即 WDOC-A-01..12 与条件 C-1、C-2。
- **依据：** 处置 `2026-10-16-1907-KW002-WDOC-Rev4-disposition.md`（sha256 `796ab395795f9a14cdfb707c0227eed25ae319b6b2b4c562d30699d4bbfe97ac`），Human 2026-10-16 19:13 +08:00 逐字确认「全部按默认（N-1..N-21）」。
- **披露：** 审阅者为 `KOS Architecture Reviewer`（agent id `fcb4dac4-3537-48b6-9d1b-1659f0fe9f9e`），独立于执行线（iOS开发大师 / Executor），受 DoubleShy0N 指派为 Architecture reviewer。如实披露：与执行线共享同一台主机（box）与同一 gh 账号 `shchnk1103`。本报告不自行认定独立性，是否满足 required-independent 由 Human 最终判定。
- **Quality lane：** 本报告未查阅 Quality lane 的任何输出。处置文件、WA 与 WD 中出现的 Quality 报告 sha 与 Q 编号，本报告只作为字符串引用。

## 1. 结论

**Pass with conditions。**

- **N-1（WDOC-A-01）：** 已在设计上关闭。现在有平台列举、`carrier_history` 与 `--closeout` 的逐项核对，T2 以分支名为键，`rows: []` 不再能空洞通过。
- **N-2（WDOC-A-02）：** 时序循环已真正打破。Exit 在 S1 合并时判定；W-DOC closeout 由 W1 第一个工作 PR 的最早提交承载，W1 的 Entry 在同一 PR 内先行满足，与 plan:8 同构，plan:18 不需要修改。
- **A-03..A-12：** 全部落实。
- **两项起草偏离：** (a) 在收紧钉定条件后可以接受，(b) 可以接受。

但本轮复测发现一项新的 Major（WDOC5-A-01）。WD 7.1 与 AUTH `scope` 规定把 WA 原字节落入 `docs/product-decisions/human-seen/`，可是 WA 含两段 `kos-record` 围栏，而这个目录在 records-root `docs/product-decisions` 之下。本 lane 实测，WA 一落入该目录：
- `--lifecycle`、`--consistency`、`--closeout`、`--assignment-diff` 都报 KOS3419（`KOS2112 同一 owner record 只能有一个 canonical envelope`），exit 2；
- `bash tests/run.sh` 中 V-ARC-12 失败。

7.3 钉定的期望因此无法达到。Rev 4 同样有这个问题，本 lane 的 Rev 4 审阅也漏掉了，这是自我更正（见 WDOC5-A-09）。

**条件：**
- **C5-1：** 出 WD/WA Rev 6 修正 WDOC5-A-01，并在 dry-run 中把 WA 原字节放到最终落库路径。
- **C5-2：** 在同一 Rev 6 中收紧偏离 (a) 的钉定条件（WDOC5-A-02），并处理 WDOC5-A-03..05，或由 Human 逐项裁定按现状接受。
- Rev 6 送两条 lane 做差异核对。Note 不构成条件。

## 2. 输入与基线

| 对象 | 字节 | 行 | sha256 |
|---|---|---|---|
| WD Rev 5 `human-seen/2026-10-16-1916-KW002-WD-rev5.md` | 37193 | 241 | `6ca16c09f67de85beb37427e440e5efba3a5d4d6942705d082b97f8e5174d702`（git blob 复算为 `e384db681bbb9cb2c3f8675b7bbe4d22e1220fce`） |
| WA Rev 5 `human-seen/2026-10-16-1921-KW002-WA-rev5.md` | 19055 | 156 | `f589d022bed9a6f74be646ae1a52d833a0b1ee9c78ce80cf390106dac06a1948` |
| 变更清单 `human-seen/2026-10-16-1924-KW002-WDWA-rev5-changes.md` | 7461 | 73 | `f9aa4b401567b29f908ee5a69044c718672f39d5fdcc8e245057fab538b133a0` |
| tar `KW002-WDOC-Rev5-drafts.tar` | 71680 | — | `8abcabfb884df502688bfe6a8749b888e9e340cf184512e6c836c306e8e37b19` |
| 处置 `human-seen/2026-10-16-1907-KW002-WDOC-Rev4-disposition.md` | 21683 | 233 | `796ab395795f9a14cdfb707c0227eed25ae319b6b2b4c562d30699d4bbfe97ac` |
| 对照 WD Rev 4 | 25698 | 198 | `6a1e338cfe92c68ef07de022bb8022e6be82dc4c283f7656f4126ffbd6d205c2` |
| 对照 WA Rev 4 | 15646 | 154 | `4be03dfbc0fd3034a96ec5584d3c0bf3808849d326aebcb8f97a388b804c572a` |

- **tar：** 3 个成员都解压到 `/dev/shm/wdoc5-arch/tar`，与 human-seen 中的同名文件 `cmp` 逐字节相同。
- **基线：** `main` 仍为 `014fea1d7f74b9cf7125027f1327b83dd8dc14c8`。scratch clone `git fetch` 后的 `origin/main` 与 `gh api` GET `branches/main` 都是这个值；没有 open PR，也没有 `kos-workspace-002/*` 远端分支。
- **hunk：** `diff -U3` 的 hunk 数为 WD 9、WA 7，各 hunk 的头部都与变更清单:20-40 相同。

## 3. 焦点：N-1 与 N-2

### 3.1 N-1（WDOC-A-01）：未登记工作 PR head 的列举与定稿

- **列举来源：** WD:17 加了 `carrier_prefix`；WD:90 写明分页 GET `pulls?state=all&base=main&per_page=100`，按 `head.ref` 前缀过滤，每页记 raw sha256，任一页失败就 exit 2，不以部分结果继续。WD:104 对应扩展了 `kw.Observer`。
- **结构化落点：** WD:18 与 WD:94 加了 `carrier_history`，含 8 个键。7.5 与 7.1 把 PR #51 写为第一项（WD:157、WD:192）。
- **closeout 可机械核对：** WD:96 与 WD:106 规定，列举出的每个已合并承载 PR 都必须在 `carrier_history` 中有一项，且与查询一致，否则报 `ledger_drift` 阻止 `closed`；对应用例为 V-WDOC-14、15（WD:132-133）。`rows: []` 不再空洞通过。
- **T2 可机械核对：** WD:55 与 WD:102 规定 T2 以 head 分支名为键，对象来自列举或离线 events。V-WDOC-2/3 给出了 23h59m 与 24h01m 的边界（WD:120-121），V-WDOC-18 覆盖 `branch_absent` 事件的解析。
- **残余：**
  - `carrier_prefix` 在 `w-doc-1` 下不是必填（WDOC5-A-03）；
  - Assignment closeout 的承载 PR 自身会造成永久漂移（WDOC5-A-04）；
  - 7.3 钉定的 `--closeout` 没有写明列举输入（WDOC5-A-05）。

  它们不影响"有一条机械路径"这个结论。

### 3.2 N-2（WDOC-A-02）：Exit 与 W1 Entry 的时序

- **Exit 不再依赖 W1。** WD:210 规定 Exit 在 S1 合并时判定，条件是：合并后只读核对全部符合（或按 3.4 (iv) 记为"事后 SHA 不可验证"并经 Human 处置）、CI 与 tests 都绿、V-WDOC-1..18 通过、实现审阅已处置。
- **W-DOC closeout 的承载方式。** WD:212 规定它由 W1 第一个工作 PR 的**最早提交**承载，先于任何 W1 实现提交；W1 的 phase Decision 按 plan:8 随同一 PR 落库，所以 plan:18 中 W1 的 Entry（"W-DOC closeout"）在同一 PR 内先行满足。这和 plan:8"Human 先确认 phase doc，然后才写实现提交"是同一种"同一 PR 内先后有序"的结构。依赖链因此是线性的：S1 合并 → Exit → closeout 提交 → W1 实现提交 → W1 首个 PR 合并。
- **区间核对与兜底。** WD:214 把区间核对放在载体 PR 合并之前，作为 plan:17"之后没有新增独立写回 PR"的核对方式，plan 的 Exit、scope 与阶段顺序都不变。本 lane 同意按 plan:10，这不构成 substantive revision。WD:215 给出兜底：W1 被拒或停止时走第 2 类，002 收尾时走第 1 类。
- **WA 已对齐。** WA:56 的 WD-4 与 WA:143 的消费说明都与第 8 节一致。
- **残余（Note）：**
  - W1 既不被拒也不开始时，W-DOC closeout 没有期限（WDOC5-A-07）；
  - 区间核对所用的 `gh pr list` 默认最多返回 30 条（WDOC5-A-05）。

## 4. 两项起草偏离

### 4.1 偏离 (a)：`--assignment-diff` 钉定"恰好 1 条 KOS3302"

**判定：可以接受，但须按 WDOC5-A-02 收紧。**

- **工具行为。** 依据是 `scripts/kos_plan_check.py:584-592`（`check_assignment` 的 section 比较）。`rule = section_rule(...) if a is not None and b is not None else None`，所以任何新增的节，不论 allowlist 怎么写，都一律报 `assignment_change_out_of_bounds`（KOS3302），路径为 `<path>:<heading>`，消息为 "section changed, added or removed outside the allowed sections"。KOS3302 只报这一节，不检查节内的任何内容。现行工具确实无法放行新增的节；改工具又需要 `kos_plan_check.py`，它不在 AUTH `scope` 中。所以"钉定 1 条，其余人工逐行确认"是 `ops/planning-lifecycle.md:89-90` 后半句"人工仍逐行确认"的合理用法。
- **plan-only AUTH 的消费。** 它由工具内建的字段级规则（`kos_plan_check.py:651-696`）判定为 `PL section 5 AUTH lifecycle transition (field-level)`，与 :85-90 的规定一致，本 lane 复现通过。
- **复现。** 场景是 `/workspace/kos-ws-002-review/wdoc5/sim`（`014fea1d` 的 scratch clone，含一个仅本地的 scratch 提交）。
  - **准备：** 按 WD 7.1 写入 Rev 5 的 phase doc、Decision、AUTH 与 Assignment 更新；不落 WA，原因见 WDOC5-A-01；不加 `carrier_*` 键，因为现行 schema 不认识它们。allowlist 由本 lane 按 WD:180 的描述独立编写，没有使用执行线的文件。
  - **结果：** exit 1，诊断恰好是 KOS3418 ×3 加 1 条 KOS3302，路径为 `docs/assignments/KOS-WORKSPACE-002.md:## Resource Ledger`。与 WD:180 及变更清单:70 一致。
- **是否 fail-closed。**
  - 能拦住的：新增另一个无关的节（本 lane 加了 `## Extra Notes`）会另报 1 条 KOS3302，按 WD:180"任何其他 KOS3302 都不合并"会被拦住；envelope 字段越界的 KOS3302 路径以 `$assignment.` 开头，也能区分开。
  - **能藏住的：** 本 lane 实测，重复写一个同名的 `## Resource Ledger` 节并在其中夹带任意文字，结果仍然恰好是 1 条 KOS3302。原因是 `markdown_sections` 的结果在 `dict(...)` 中按标题去重（`kos_plan_check.py:584`）。这一节的任何内容也都藏在这一条诊断之后。现在的钉定只写了"路径是新增的 `## Resource Ledger` 节"，没有写明完整的路径串、消息、标题只出现一次，以及节内容的期望字节。所以钉定还不足以防止另一条内容藏在它后面（WDOC5-A-02）。
- **是否符合权限分离。** 这条钉定写在 Human 按 digest 批准的 phase doc 中（WD:180），WA:79 规定由"核对者"（一条 lane 或 Human，WA:71）逐行确认，不由 Executor 自己认定。这是事先批准、范围限定的例外，不是自我豁免，符合权限分离。但只有把例外限定到确切的字节，"事先批准"才名副其实，所以仍需收紧。

### 4.2 偏离 (b)：7.1 的 human-seen 落库由 2 项增为 3 项（加 Rev 4 处置原字节）

**判定：可以接受，不需要单独的 Human 裁定。** 理由：
- **证据价值高。** Rev 5 的每一处改动都以处置为依据（WD:3、WD:235、WD:241）。W0 落库了 W0 R-a 处置，这里同样落库，才能在仓库内复核 Rev 5 的每个 hunk。这也延续了本 lane 的 W0Rc-04 与 Rev 4 开放问题 2 的意见。
- **Human 会在确认原话中明示确认。** WA D 节的原话模板（WA:156）直接写入了处置的 sha256；WD 7.1 的路径表（WD:153）与 7.5 的处置行（WD:205）被 WD 的 digest 绑定，而 WD 的 digest 又由原话绑定。Human 逐字确认 Rev 5（或 Rev 6）的原话时，就一并确认了落库它。
- **范围。** 偏离超出 N-4 的字面（"human-seen 2 个"），但它只是新增一份已被 Human 确认的原字节文件，`scope` 已列入（WA:117 "W-DOC Rev 4 disposition, original bytes"），WD-3 第 5 项也把它纳入了原字节 sha 核对（WA:76）。这不扩大任何代码或规则面。
- **工具影响。** 处置文件不含 `kos-record` 围栏（`rg -c` 结果为 0），落库不会触发 WDOC5-A-01 那样的 KOS2112。
- **建议：** 确认文件的"名称 → 落库路径 → 字节 → sha256"表中列出处置一行，PR 描述中写明"处置原字节按 WD 7.1 落库，超出 N-4 字面，Human 经确认原话确认"。

## 5. 各 ID 状态

| ID | 状态 | Rev 5 证据 |
|---|---|---|
| WDOC-A-01（Major） | 关闭（设计层面），残余见 WDOC5-A-03..05 | WD:17-18、90-96、102-106、120-121、132-136；WD:157、WD:192 |
| WDOC-A-02（Major） | 关闭 | WD:210-215；WA:56、WA:143；对照 plan:8、:17、:18 |
| WDOC-A-03 | 关闭 | WD:75（不由工具判定）、WD:128（V-WDOC-10）；WA:117（"no kos-plan-check advisory"） |
| WDOC-A-04 | 关闭，附偏离 (a) 与 WDOC5-A-02 | WD:142-154 精确路径；WD:174 冻结 name-status；WD:180 `--assignment-diff`；WA:78-79 |
| WDOC-A-05 | 关闭 | WD:47 (ii)；WA:72（`B` 取自 `branches/main`，`B` 等于 `base.sha`，`--is-ancestor B H`）；WA:13 与 WA:63 声明了 `B` |
| WDOC-A-06 | 关闭 | WA:70（全部 check runs 为 success、neutral 或 skipped，并要求两个 tests job success） |
| WDOC-A-07 | 关闭 | WD:47 (iv) 与 WA:83 一致（端点、按 :218-220 重试、"事后 SHA 不可验证"、`before≠H` 立即停止），"第四节"的歧义已删除 |
| WDOC-A-08 | 关闭 | WD:20（`version` 为 `"1.0-proposed"`，并写明理由）；WD:157（`responsibilities.executor`、`phase: "W-DOC"`、`revision: 5`） |
| WDOC-A-09（Note） | 关闭 | WD:19（先决条件、KOS3403、`kos_validate` 不报、CHANGELOG） |
| WDOC-A-10（Note） | 关闭 | WD:112（独立解析 envelope、子集守卫、保留 depth-1、参数化入口）；WD:127（V-WDOC-9 两个方向） |
| WDOC-A-11（Note） | 关闭 | WD:103-104；WD:131（V-WDOC-13 的 (a)–(e)，离线与在线都测） |
| WDOC-A-12（Note） | 接受（N-20） | WD:235 |
| C-1 | 已满足（A-01、A-02 已关闭），但出现新的 Major WDOC5-A-01，改为 C5-1 | 见第 6 节 |
| C-2 | 已满足 | A-03..A-08 都已关闭 |

**WA → WD 绑定。** WA:10、WA:33、WA:114、WA:156 中 WD 的 sha256 都是 `6ca16c09…d702`，与复算一致；WA:10、WA:33、WA:156 中的 blob 是 `e384db68…0fce`，也与复算一致。WD 中没有 WA 的文件名或 sha；WD:153 只用到"WA"这个缩写。链条是单向的：WD ← WA ← Rev 5 差异核对报告 ← 确认文件/原话 ← 落库记录。Rev 4 的两份正式审阅报告与处置都早于 WA，所以 WA:156 直接写入它们的 sha 不构成循环。

**原话模板。** WA:156 共 1142 B，ASCII 双引号与反斜杠都是 0 个。代入 sha 后嵌入 Decision envelope，JSON 解析通过。

**Codex。** WD 与 WA 中出现 "Codex" 的只有 WD:186-188（7.4）、WD:239-240（修订记录）、WA:85（Codex 段）、WA:140（不发 `@codex review`）与 WA:156（"不含 Codex 核对"）。没有任何等待 Codex 或核对 Codex 的前置条件，符合 15:56 的裁定。WD:188 与 WA:85 补了 N-19 的那一句。

**hunk 归类。** 9 个 WD hunk 与 7 个 WA hunk 都能归到变更清单:20-40 所列的 N 项或 OQ4。另有几处变更清单标注了来源、处置原文没有逐字写到的改动：
- WD:113 的 vrows 行，变更清单标为"N-17 V-COV 配套"；
- WD:150 的两项"可 M"测试文件；
- WD:209 的 Entry 加上"与差异核对"；
- V-WDOC-5 的"fixture 目录快照相同"；
- V-WDOC-11 的回归说明。

本 lane 认为这些都是落实对应 N 项所必需的编辑性配套，没有扩大范围。没有找到无法解释的改动。

## 6. 新发现

### WDOC5-A-01（Major）WA 原字节落入 records-root 会让全部合并前检查 exit 2

- **证据：**
  - WD:153 与 WA:3、WA:117 规定 WA 原字节落入 `docs/product-decisions/human-seen/`。
  - WA 含两段 `kos-record` 围栏（WA:20、WA:100），`rg -c` 结果为 2。
  - `load_records_checked`（`scripts/kos_workspace.py:2116-2170`）用 `os.walk` 递归读取 records-root `docs/product-decisions` 下的全部 `*.md`，两段 envelope 触发 KOS2112（`kos_workspace.py:1895`），转为 KOS3419 `record_unreadable`（exit 2）。
- **本 lane 实测：** 在上述 sim 中加入 WA 原字节后：
  - `--lifecycle`、`--consistency`、`--closeout`、`--assignment-diff` 都 exit 2，诊断为 `KOS3419 docs/product-decisions/human-seen/2026-10-16-1921-KW002-WA-rev5.md: KOS2112 …`；
  - `bash tests/run.sh` 在 `/workspace` 上运行，386 项中 `test_v_arc_12_known_remainder` FAIL（同一 KOS2112），去掉 WA 后 386 OK；
  - 去掉 WA 后，lifecycle 为 exit 0，KOS3418 ×3，两项都是 `bound`，`--consistency` 与 `--closeout` 都 exit 0。
- **影响：** WD 7.3 钉定的期望（WD:177-181）与 WD-3 第 6 项按现在的 7.1 无法同时满足。执行线的 dry-run（变更清单:70-72）没有把 WA 放在最终路径。这仍是 fail-closed 的：合并会被挡住，但会触发 7.3 第 5 项的"停止并出新 revision"。
- **建议：** Rev 6 中二选一：
  - (i) 把 WA 原字节落到不在任何 records-root 之下的路径，或者落成工具不扫描的扩展名，例如 `docs/reviews/` 下或 `.md.txt`，具体由执行线在 dry-run 中验证，不能是 `docs/assignments`、`docs/product-decisions`、`docs/authorizations` 之下的 `*.md`；
  - (ii) 保留路径，但 7.1 写明：含 2 段以上 `kos-record` 的原字节文件不得放在 records-root 之下。

  同时 WD 7.3 的参考 dry-run 必须让全部原字节文件（WA、确认文件、处置、报告）都在最终路径上。WD 7.1、WA:3、WA:76 与 AUTH `scope` 要同步。

### WDOC5-A-02（Minor）偏离 (a) 的钉定还不够具体

- **证据：** 见第 4.1 节。重复写一个 `## Resource Ledger` 节并夹带文字，仍然只报 1 条 KOS3302，本 lane 已实测（`kos_plan_check.py:584` 按标题去重）。另外 WD:180 的命令没有写 `--records-root`、`--accept-proposed` 与 `--as-of`，`--base` 写的是 `<origin/main>` 而不是 WA 已声明的 `B`。
- **建议：** WD 7.3 写明完整命令（3 个 `--records-root`、`--accept-proposed`、`--as-of`、`--git-dir`、`--base B`），并把期望写死为以下全部：
  - exit 1；
  - KOS3418 恰好 3 条；
  - KOS3302 恰好 1 条，路径恰好是 `docs/assignments/KOS-WORKSPACE-002.md:## Resource Ledger`，消息恰好是 "section changed, added or removed outside the allowed sections"；
  - 机械核对 `^## Resource Ledger` 在 Assignment 中恰好出现 1 次；
  - 该节正文等于 7.1 中写出的确定字节（说明句加表头两行），或等于其 sha256。

  核对者确认的是这些确定的字节，而不是"逐行看过"。

### WDOC5-A-03（Minor）`carrier_prefix` 在 `w-doc-1` 下不是必填

- **证据：** WD:17 只写"只在 `w-doc-1` 下使用"；WD:108 只写"加可选键"；V-WDOC-11（WD:129）只测非字符串的情形。如果写了 `w-doc-1` 却漏写 `carrier_prefix`，第 4 节就没有列举依据，`--closeout` 可能再次空洞通过。
- **建议：** schema 与 evaluator 规定 `carrier_rules == "w-doc-1"` 时 `carrier_prefix` 必填、非空、以 `/` 结尾；`--closeout` 与 `--timeliness` 在缺这个键时 fail-closed。V-WDOC-11 加"`w-doc-1` 缺 `carrier_prefix`"的用例。

### WDOC5-A-04（Minor）Assignment closeout 的承载 PR 会让以后的 `--closeout` 永久漂移

- **证据：** 第 1 类例外 PR（WD:68）本身就是前缀下的承载 PR。它合并之后，事实无法写入它自己的 `carrier_history`（3.6 的非递归收尾，WD:62）。可是 WD:96 要求"列举出的每个已合并承载 PR"都有一项，所以 002 关闭之后，在 `main` 上再运行 `--closeout` 会永久报 `ledger_drift`。W-DOC closeout 的载体（W1 首个 PR）也属于同一类问题：它在被下一个 PR 定稿之前同样缺项，这一点合理；只有最后一个、也就是 Assignment closeout PR 永远无法定稿。
- **建议：** 第 4 节明确以下两种做法之一，并加 V-WDOC 用例：
  - (i) `--closeout` 只计入 `merged_at` 早于把 `lifecycle` 改为 `closed` 的那次合并的承载 PR；
  - (ii) closeout PR 在合并前写入一项只含 `pr` 与 `head_ref`、标为 `closeout_carrier: true` 的终止项，工具对它只核对合并后存在，不要求定稿值。

### WDOC5-A-05（Minor）钉定的 `--closeout` 没有写明列举输入；区间核对有截断风险

- **证据：**
  - WD:179 钉定 `--consistency` 与 `--closeout` 为 exit 0、KOS3418 ×3，但 `w-doc-1` 下的 `--closeout` 需要在线列举（需要 `gh` 认证，并记录 raw sha256）或离线 `--observations`，WD:179 没有写明用哪一种。
  - WD:214 的 `gh pr list … --search` 没有写 `-L`，gh 默认最多 30 条，超过会静默截断。
- **建议：**
  - 7.3 写明 `H` 上 `--closeout` 用在线列举，期望中包括"列举到 #51（已在 `carrier_history`）与本 PR（open，不计入）"，并把每页的 raw sha256 写进 PR 描述；
  - 区间核对改用第 4 节的分页列举，或者给 `gh pr list` 显式加上 `-L 1000`，并核对返回条数小于上限。

### WDOC5-A-06（Note）T2 的键宜为（PR 号，分支名）

- **证据：** WD:55 与 WD:102 只以 head 分支名为键。分支名可以在某个 PR 合并删除之后被重新使用。
- **建议：** 键改为（`pr`，`head_ref`），离线 events 也一样（WD:102 已带 PR 号）。

### WDOC5-A-07（Note）W1 停滞时，W-DOC closeout 没有期限

- **证据：** WD:215 的兜底只覆盖"W1 被拒或停止"。W1 如果既没有 Decision，也一直不开始，W-DOC closeout 与 `AUTH-KOS-WORKSPACE-002-WDOC` 的消费记录会无限期悬置。
- **建议：** 加一个触发条件，例如 S1 合并后 N 天内 W1 首个 PR 还没有打开，就由 Human 选择走第 2 类，或者把它列为 Revalidation Trigger。

### WDOC5-A-08（Note）编辑项

- WD:136 的 V-WDOC-18 写"`ledger_event_invalid` 一类"，token 没有钉定。现行 `mode_timeliness` 用的是 `observation_input_invalid`（`kos_ledger_check.py:888-899`），宜明确写出。
- WD:233 中 W0PR51-Q-04 的原文"合并前再 GET 一次 base sha 并确认 `H` 以它为祖先"已被 N-6（`B` 取自 `branches/main`）细化，可以加一句"以 WD-3 第 4 项为准"，与变更清单:52 对 N-7 的处理方式一致。

### WDOC5-A-09（Note）自我更正

本 lane 在 Rev 4 正式审阅的 dry-run 中，没有把 WA 原字节放进 `human-seen/`，所以漏掉了 WDOC5-A-01。Rev 4 的 WD 7.1 同样要求落库 WA，问题当时就已存在。

## 7. Non-claims

- 审阅者为 `KOS Architecture Reviewer`（agent id `fcb4dac4-3537-48b6-9d1b-1659f0fe9f9e`），独立于执行线（iOS开发大师 / Executor），受 DoubleShy0N 指派为 Architecture reviewer。如实披露：与执行线共享同一台主机（box）与同一 gh 账号 `shchnk1103`。本报告不自行认定独立性，是否满足 required-independent 由 Human 最终判定。
- 本报告未查阅 Quality lane 的任何输出。
- **性质：** 本报告不是 Decision，也不是 AUTH。它不授权 S1、push、PR、merge 或任何删除。
- **范围：** 本报告只核对 Rev 4→Rev 5 的差异与各 N 项的落实，不是实现审阅。sim 只模拟记录与落库，没有实现任何工具改动。
- **只读：**
  - `gh api` 只用 GET；
  - 没有修改 `/workspace/kw001/` 下的任何文件，也没有接触 `/workspace/kw001/kos-agent-kit`；
  - scratch clone 是 `/workspace/kos-ws-002-review/wdoc5/sim`，克隆自 `wdoc4/k`。sim 中的提交只存在于本地，用于运行 `--assignment-diff`。`tests/run.sh` 在 sim 上运行，因为 `/dev/shm` 为 noexec。
  - allowlist（`wdoc5/allow5.json`）与模拟脚本由本 lane 独立编写；
  - 临时目录 `/dev/shm/wdoc5-arch/` 按指示保留，没有删除；
  - Python 以 `-B`、`PYTHONDONTWRITEBYTECODE=1` 运行。

## 已授权 / 待授权 / Blocker

- **已授权：**
  - 本 lane 对 W-DOC Rev 5 做只读差异核对（PM agent 派单）；
  - 按处置 N-1..N-21（Human 2026-10-16 19:13 +08:00 确认）起草 Rev 5；
  - Codex 前置条件按 Human 2026-10-16 15:56 +08:00 的裁定改为记录。
  - S1、`PD-KOS-WORKSPACE-002-PHASE-WDOC`、`AUTH-KOS-WORKSPACE-002-WDOC`、push、PR、merge 与分支删除都还没有被授权。
- **待授权：** 两步，依次进行：
  1. 出 WD/WA Rev 6 处理 C5-1（WDOC5-A-01）与 C5-2（WDOC5-A-02..05，或由 Human 逐项裁定），并由两条 lane 做差异核对。
  2. Executor 做确认文件，Human 逐字确认原话。原话绑定 phase doc 的最终 sha 与 blob、WA 的最终 sha、Rev 4 的两份正式报告与处置，以及各轮差异核对报告的 sha。
- **Blocker：** WDOC5-A-01 未处理之前，不宜进入 Human 确认：按 7.1 现在的写法，S1 无法达到 7.3 钉定的期望。
