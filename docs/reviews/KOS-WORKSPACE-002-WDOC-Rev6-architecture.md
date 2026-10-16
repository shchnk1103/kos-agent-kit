# KOS-WORKSPACE-002 W-DOC Rev 6 差异核对：Architecture lane（只读）

- **Lane：** Architecture（只读差异核对，范围是 Rev 5→Rev 6 的 diff，以及 WDOC5-A-01..09、C5-1/C5-2 是否落实）
- **审阅时刻：** 2026-10-16 20:00 +08:00
- **前一轮：** `W-DOC-Rev5-diffcheck-architecture.md`（24251 B，sha256 `a52009249d69efb24c13c9c674bfd0ba2872abf6a4b9bd07ef23b829fcf9caac`，本轮复算未变），即 WDOC5-A-01..09 与条件 C5-1、C5-2。
- **依据：** Rev 6 仍在处置 `2026-10-16-1907-KW002-WDOC-Rev4-disposition.md`（sha256 `796ab395795f9a14cdfb707c0227eed25ae319b6b2b4c562d30699d4bbfe97ac`，Human 2026-10-16 19:13 +08:00 确认）之下起草。
- **披露：** 审阅者为 `KOS Architecture Reviewer`（agent id `fcb4dac4-3537-48b6-9d1b-1659f0fe9f9e`），独立于执行线（iOS开发大师 / Executor），受 DoubleShy0N 指派为 Architecture reviewer。如实披露：与执行线共享同一台主机（box）与同一 gh 账号 `shchnk1103`。本报告不自行认定独立性，是否满足 required-independent 由 Human 最终判定。
- **Quality lane：** 本报告没有打开或查阅 Quality lane 的任何报告或输出。WDOC5-Q-01..07 只依据 WD、WA、处置文本与本 lane 自己的复核来评估（第 6 节）；WD 与 WA 中出现的 Quality 报告 sha、字节数与 Q 编号，本报告只作为字符串引用，未核对。

## 1. 结论

**Pass with conditions。**

- **WDOC5-A-01（Major）已真正修复。** 本 lane 在 `014fea1d` 的 scratch clone 上把 WA 原字节放在最终路径 `docs/product-decisions/human-seen/2026-10-16-1944-KW002-WA-rev6.md.txt`，并按 WD 7.1 放好全部原字节文件，独立复现：`--lifecycle`、`--consistency`、`--closeout` 都 exit 0 且诊断恰好 KOS3418 ×3；`--assignment-diff` 的输出逐项等于 WD:198-203 的钉定；`bash tests/run.sh` 386 OK。负对照：WA 以 `.md` 放在 `human-seen/` 时 4 项检查都 exit 2（KOS3419/KOS2112）；放在 `docs/reviews/` 时 V-ARC-12 失败（KOS2112）。
- **WDOC5-A-02..09：** 全部在文本上落实，C5-1、C5-2 已满足。
- **E-3：** 接受。**E-4：** 期限规则接受；终止项方向正确，但需按 WDOC6-A-02、A-03 补两处。**E-1：** 对 `## Resource Ledger` 本身已精确，但没有关闭 `kos_plan_check.py:584` 的通用重复标题漏洞（WDOC6-A-01，本 lane 实测）。

**条件：**
- **C6-1（输入缺失）：** 派单列出的变更清单 `human-seen/2026-10-16-1947-KW002-WDWA-rev6-changes.md`（期望 sha256 `5ae9f632…9877`）与 `KW002-WDOC-Rev6-drafts.tar`（期望 sha256 `368423f3…fbfb`）在本轮审阅时不在 `/workspace/kw001/` 下（2026-10-16 19:49 与 19:57 +08:00 两次核对都不存在）。所以这两项的 sha、字节、行数、tar 成员逐字节比对，以及 hunk 与变更清单的对照，本报告都**没有完成**。hunk 归类改为依据 WD:346-354 的映射与本 lane 的独立判断（第 5 节）。须把这两个文件交付后补核，或由 Human 裁定不需要。
- **C6-2：** WDOC6-A-01、A-02、A-03（都是 Minor）在 Rev 7 中处理，或由 Human 逐项裁定按现状接受（例如裁定由实现审阅承担 A-01 的标题唯一性核对）。Note 不构成条件。

## 2. 输入与基线

| 对象 | 字节 | 行 | sha256 |
|---|---|---|---|
| WD Rev 6 `human-seen/2026-10-16-1943-KW002-WD-rev6.md` | 49707 | 354 | `60efe53a4a8963028d110d8c277e10e85df113da324f10235b9f9217d6558c5f`（与期望一致；git blob 复算为 `07a2896a9d4b93e1f794b45f64c8282138c078fa`，与期望一致） |
| WA Rev 6 `human-seen/2026-10-16-1944-KW002-WA-rev6.md` | 21408 | 158 | `ac9a3967b13f019bc56481cb450cc4f8e83acd5340d75c1253243ac7598f0e89`（与期望一致） |
| 变更清单 `human-seen/2026-10-16-1947-KW002-WDWA-rev6-changes.md` | — | — | **文件不存在，未能复算**（期望 `5ae9f632bb8733905a26972d6b651d6341032aec39c2290652919ded71769877`） |
| tar `KW002-WDOC-Rev6-drafts.tar` | — | — | **文件不存在，未能复算，成员未比对**（期望 `368423f37883610fba3b4d6c3d06d0102fa8eb1ac578bc79660933a6d214fbfb`） |
| 对照 WD Rev 5 | 37193 | 241 | `6ca16c09f67de85beb37427e440e5efba3a5d4d6942705d082b97f8e5174d702` |
| 对照 WA Rev 5 | 19055 | 156 | `f589d022bed9a6f74be646ae1a52d833a0b1ee9c78ce80cf390106dac06a1948` |
| 处置 | 21683 | 233 | `796ab395795f9a14cdfb707c0227eed25ae319b6b2b4c562d30699d4bbfe97ac` |

- **基线：** `main` 仍为 `014fea1d7f74b9cf7125027f1327b83dd8dc14c8`。只读 `git fetch origin`（scratch clone `wdoc4/k`）后的 `origin/main`、`git ls-remote origin refs/heads/main` 与 `gh api` GET `repos/shchnk1103/kos-agent-kit/branches/main` 的 `commit.sha` 都是这个值；GET `pulls?state=open` 为 0 条；GET `branches` 中没有 `kos-workspace-002/*` 分支。
- **hunk 数：** `diff -U3` 为 WD 10、WA 9。

## 3. 三项起草扩展

### 3.1 E-3：WA 以 `.md.txt` 落库，加围栏计数核对

**判定：接受。**

- **`docs/reviews/` 不可行，属实。** V-ARC-12 把整个 `docs/` 复制进临时目录（`tests/test_kos_ledger_archive.py:821`），再以 `--records-root docs` 运行（同文件:150）。本 lane 把 WA 以 `.md` 放进 `docs/reviews/` 后实测：WD 7.3 用的 `RR`（3 个 records-root，不含 `docs/reviews`）下前 4 项检查都通过，但 `bash tests/run.sh` 中 `test_v_arc_12_known_remainder` FAIL，诊断为 `KOS2112 同一 owner record 只能有一个 canonical envelope`，路径在 `docs/reviews/` 下。起草方的说法成立。
- **加载器只读 `*.md`，有代码依据（`014fea1d`）：**
  - `scripts/kos_workspace.py:1948`：`load_records` 用 `base.rglob("*.md")`；
  - `scripts/kos_workspace.py:2159`：`load_records_checked` 用 `name.endswith(".md")`（WD:161 写作 :2162，见 WDOC6-A-05）；
  - `scripts/kos_ledger_check.py:115`、`scripts/kos_plan_check.py:108`：`find_record_file` 跳过非 `.md`；
  - `scripts/kos_validate.py:386`：Profile `include` 缺省为 `**/*.md`；
  - `scripts/kos_cleanup.py:539`、:1135 同样只看 `.md`；
  - 围栏识别（`kos_workspace.py:1818`、:1857-1882）要求整行等于 `` ```kos-record ``。`rg -c '^```kos-record'` 匹配的是它的超集（还会数到通用围栏内部的行），所以作为机械核对是偏保守的，不会漏报。
- **`.md.txt` 仍能让 WD-3 第 5 项复算 WA sha。** 本 lane 在 sim 中复算落库文件，sha256 为 `ac9a3967…0e89`，与 WA 原件相同；`git diff --summary` 为 `create mode 100644`。仓库没有 `.gitattributes`，不会做换行转换。allowlist 的 glob `docs/product-decisions/human-seen/*-KW002-WA-rev*.md.txt` 按 `path_matches`（`kos_workspace.py:2205-2214`，glob 不跨 `/`）命中该文件，`assignment_diff.paths` 中它为 `S1.paths`。
- **围栏计数：** 在 sim 的 7.1 路径上，只有 WA 的 `.md.txt` 为 2，处置、确认文件替身、9 份报告都为 0（其中本 lane 的 Rev 4、Rev 5 两份 Architecture 报告用原件；Quality 报告与尚未产生的报告用无围栏替身，未读取 Quality 原件）。
- **是否形成平行或含糊的约定。** `main` 上 `human-seen/` 下现有 68 个文件都是 `.md`，`.md.txt` 是第一个例外。本 lane 认为可以接受：规则写在被 digest 绑定的 WD 7.1（WD:158-162），触发条件（含围栏行）是机械的，WD-3 第 5 项（WA:77）也机械核对"`docs/` 下没有以 `.md` 结尾的 WA 副本"。剩下的含糊之处见 WDOC6-A-04：`main` 上已有 2 个含 1 段围栏的 `.md` 原字节文件，规则的措辞是全局的，需要写明只约束 S1 新落的文件；这条约定以后宜写进 `ops/`，由后续阶段处理。

### 3.2 E-4：`carrier_history` 终止项与期限规则

**判定：期限规则接受；终止项方向正确，但须补 WDOC6-A-02、A-03。**

- **终止项是否 fail-closed（WD:97、V-WDOC-19 WD:138）。** 大体是：最多 1 项、必须在末尾、`lifecycle` 必须为 `closed`、`head.ref` 必须与列举一致，终止项之后再合并的前缀 PR 报 `resource_unregistered`，在它之前未定稿的 PR 仍报 `ledger_drift`。终止项只豁免恰好 1 个 PR 的定稿值。
- **漏洞：** 规则没有要求终止项的 PR 就是把 `lifecycle` 改为 `closed` 的那个 closeout PR。如果 closeout PR 的 head 不在 `carrier_prefix` 之下（3.6、3.7，WD:62-75 没有要求例外名单 PR 用该前缀），终止项可以指向最后一个工作 PR。这样最后一个工作 PR 的合并后事实就永远不被核对，而 closeout PR 不在列举中，也不会触发 `resource_unregistered`。这是一个空洞通过（WDOC6-A-02）。
- **是否阻止永久 `ledger_drift`。** 是的。只要终止项绑定的是 closeout PR 本身，002 关闭后在 `main` 上重复运行 `--closeout` 不会再永久漂移；W-DOC closeout 的载体（W1 首个 PR）被明确排除在终止项之外，在定稿前报 `ledger_drift` 是预期结果，这一点与 Rev 5 的分析一致。
- **工具可实现性。** "终止项必须在末尾"无法用现行 schema 子集表达。手写 evaluator 支持的关键字只有 `kos_workspace.py:324-328` 所列，没有 `contains`、`maxContains`、`prefixItems`；JSON Schema 本身也没有"最后一项"的写法。WD:110 却要求 evaluator 的位置规则"与 schema 一致"，V-WDOC-19 (b) 期望 `extension_schema_invalid`。另外 `_ledger_assignment(value, path)`（`kos_workspace.py:733`）只能看到 extension 本身，看不到 Assignment 的 `lifecycle`，所以 V-WDOC-19 (d) 也只能由工具判定。不写清楚的话，S1 的 parity 用例（`tests/test_kos_workspace_schemas.py:136`）会在实现中出现分歧，触发 7.3 第 5 项的停止（WDOC6-A-03）。
- **期限规则（WD:324）。** 触发条件是机械的（S1 `merged_at` 加 30 天；`AUTH-KOS-WORKSPACE-002-WDOC` 的 `expires_at` 减 7 天）。Executor 只负责报告，选择由 Human 作出（按兜底第 2 类落库或另行裁定），不改变 lifecycle，不消费或延长 AUTH，也没有自我接受的路径，与生命周期和权限分离一致。附带说明：这条规则没有机械执行者，靠 Executor 自觉，作为 Note 接受。

### 3.3 E-1：KOS3302 钉定（N-4 的扩展）

**判定：对 `## Resource Ledger` 一节已精确；通用重复标题漏洞未关闭（WDOC6-A-01）。**

- **已经精确的部分（WD:193-204、WA:80）：**
  - 命令完整：3 个 `--records-root`、`--project-root .`、`--git-dir .git`、`--accept-proposed`、`--as-of`、`--step S1`、`--allowlist`、`--base B`、`--head H`。`B` 与 `origin/main` 的关系在 WD:193 有定义。
  - exit 1；KOS3418 恰好 3 条；KOS3302 恰好 1 条，`path` 与 `message` 逐字钉定；"没有其他诊断"。
  - plan-only AUTH 留在 allowlist 之外，`rule` 钉定为 `PL section 5 AUTH lifecycle transition (field-level)`。起草方"列入 allowlist 会跳过这项判定"的说法属实（`kos_plan_check.py:720-726`：只有 `rule is None` 时才调用 `auth_lifecycle_change`）。
  - `rg -c '^## Resource Ledger'` 为 1；节文本 293 B，sha256 `2c0b6ca8…02a2`。本 lane 按 WD:166-175 的字面复算，6 行加一个空行恰好 293 B，sha 一致。只有 6 行而不加空行时为 292 B，sha 是另一个值，所以"加一个空行"的写法是必要的。
  - allowlist 的 JSON 语义写在 WD:208-290。`section_rule` 是前缀匹配（`kos_plan_check.py:547-551`），所以 W 中的 `## Resource Ledger` 能匹配带括注的完整标题，W1 以后修改这一节不会误报。
- **本 lane 的复现：** 结果逐项等于钉定（第 4 节）。
- **没有关闭的部分：** 标题唯一性只针对 `## Resource Ledger`。`kos_plan_check.py:584` 把两边的 `markdown_sections` 都放进 `dict(...)`，同名标题以最后一次出现为准。本 lane 实测（sim 模式 `dupboundary`）：在原有的 `## Boundary` 之前插入一个同名的 `## Boundary` 节，写入改过的文字。`--assignment-diff` 的输出仍然**逐项等于钉定**（exit 1、KOS3418 ×3、1 条 KOS3302，`path` 与 `message` 相同），`rg -c '^## Resource Ledger'` 仍为 1，节 sha 仍相同。也就是说，S1 不允许修改的 `## Boundary`（以及 `## Authority`、`## Handoff`、`## Related records`）可以被这样改写，而全部机械核对都通过。所以 E-1 关闭了 Rev 5 报告指出的那个具体实例，但没有关闭 :584 这个漏洞本身。

## 4. Dry-run（本 lane 独立复现）

- **环境：** `/workspace/kos-ws-002-review/wdoc6/sim`，克隆自 `wdoc4/k` 并检出 `014fea1d`。模拟脚本 `wdoc6/sim6.py` 与运行脚本 `wdoc6/run6.sh` 由本 lane 独立编写；allowlist 由脚本从 WD:208-290 原文抽取，去掉 4 个前导空格后解析。每种模式各做一个只在本地的 scratch 提交（提交时刻 2026-10-16T19:55:00+08:00），`--as-of 2026-10-16T20:00:00+08:00`，`B = 014fea1d…`，`H` 为该提交。
- **模拟内容（按 WD 7.1）：** phase doc 原字节；从 WA 的 BEGIN/END 段生成 Decision 与 AUTH，只替换 3 种占位（原话中的 `<WA sha256>` 用 WA 实际 sha，`<QD6 sha256>`、`<AD6 sha256>` 用占位值）；Assignment 的 envelope、正文与 History 更新（`revision: 6`、`git_blob` `07a2896a…`；不加 `carrier_*` 键）；Resource Ledger 节按 WD:166-175 的确切字节放在 `## Authorization frontier` 之前；plan-only AUTH 标为 consumed；WA 以 `.md.txt`；处置用原件；确认文件与报告如 3.1 所述。

| 检查（WD 7.3 的命令） | 期望（WD:194-206） | 本 lane 结果 |
|---|---|---|
| `--lifecycle … RR --accept-proposed --as-of` | exit 0，KOS3418 ×3，两项 `bound` | exit 0，KOS3418 ×3，`classification: bound` 3 处；符合 |
| 同上，不加 `--accept-proposed` | exit 2 | exit 2（KOS3402 ×3）；符合 |
| `--consistency` | exit 0，KOS3418 ×3 | 符合 |
| `--closeout`（现行工具，没有列举） | exit 0，KOS3418 ×3 | 符合；在线列举是 S1 的新行为，现行工具不执行 |
| `--assignment-diff`（完整命令） | 5 项钉定 | exit 1；KOS3418 ×3；KOS3302 ×1，`path` 为 `docs/assignments/KOS-WORKSPACE-002.md:## Resource Ledger（proposed L-01 format, not adopted）`，`message` 逐字相同；没有其他诊断；plan-only AUTH 为 `status: M`、`rule: PL section 5 AUTH lifecycle transition (field-level)`；`rg -c` 为 1，节 293 B、sha 一致。全部符合 |
| `bash tests/run.sh` | 全部 OK（今天为 386） | `Ran 386 tests … OK` |
| 围栏计数 | 只有 WA `.md.txt` 为 2 | 符合 |
| `git diff --check` / `--summary` | 无输出 / `create mode 100644` | 符合 |
| 负对照：WA 以 `.md` 放在 `human-seen/` | — | 4 项检查都 exit 2，`KOS3419 …WA-rev6.md: KOS2112` |
| 负对照：WA 以 `.md` 放在 `docs/reviews/` | — | 4 项检查通过，tests 1 FAIL（V-ARC-12，KOS2112） |
| 负对照：重复 `## Boundary` | — | 输出逐项等于钉定（WDOC6-A-01） |

- **WDOC5-A-01 已真正修复：** 是。
- **S1 实现需要的工具行为变化（今天的工具上预期失败，与上表的"符合"分开）：**
  - 在 envelope 中加入 `carrier_rules`、`carrier_prefix`（sim 模式 `carrier`）：今天 4 项检查都 exit 2，KOS3403 `$.carrier_rules: not allowed; $.carrier_prefix: not allowed`。这正是 WD:21 写的先决条件，S1 必须在同一 PR 中改 schema 与 `_ledger_assignment`（`kos_workspace.py:733-746`）；`carrier_history` 同理。
  - `--closeout` 的在线分页列举、`--observations` 的 PR 字段、终止项与截止规则、T2 以（PR 号，head）为键、`branch_lingering`/`open_pr_head`、`--query-prs`、`--derive-merged`、V-ARC-12 改为推导：今天都不存在，只能在 S1 的 `H` 上验证。WD:207 的参考 dry-run 也写明"不含现行工具不认识的 `carrier_*` 键"。
  - 因此 7.3 钉定的期望是针对 S1 修订后工具的；本表的"符合"只说明：记录形态与原字节落点在现行工具上不会引入额外诊断。
- **未运行：** scratch-root `kos_validate`（不在本次派单的 dry-run 清单中）。

## 5. hunk 归类与复核项

因为缺少变更清单（C6-1），以下归类依据 WD:346-354 的映射与本 lane 自己的判断：

| 位置（Rev 6） | 内容 | 归类 |
|---|---|---|
| WD:1-6 | 标题、性质中写明 Rev 6 的依据 | 编辑 |
| WD:12-21 | `carrier_prefix` 必填；`carrier_history` 终止项 | A-03、A-04（E-4） |
| WD:52-58 | T2 以（PR 号，head）为键 | A-06 |
| WD:93-117 | `--closeout` 在线或离线；截止规则；§5 表的 T2、closeout、schema、evaluator、registry（`observation_input_invalid`）、vrows 1..19 | A-04、A-05、A-06、A-03、A-08 |
| WD:119-125、127-141 | V-WDOC-3、11、18、19 | A-06、A-03、A-08、A-04 |
| WD:152-178 | 7.1：WA `.md.txt`、落点规则、处置行标注、reviews 9 项、`revision: 6`、Resource Ledger 确切字节 | A-01（E-3）、A-02（E-1）；处置行标注按 WD:346 为 Q-04；reviews 9 项是 Rev 6 报告的必然配套 |
| WD:190-293 | 7.3：记号、4 条完整命令、`--closeout` 在线、`--assignment-diff` 钉定、plan-only AUTH 不进 allowlist、参考 dry-run、allowlist 内容 | A-02（E-1）、A-05、A-01/C5-1；按 WD:346 另含 Q-02、Q-03、Q-06 |
| WD:310-327 | 7.5 处置行；Exit 1..19；区间核对 `-L 1000`；期限 | Q-04、A-04、A-05、A-07（E-4） |
| WD:334-354 | 风险行；W0PR51-Q-04 补句；Rev 5 映射；自我更正；修订记录 | A-01、A-08、A-09、编辑 |
| WA:1-5、17-18、45、106 | Rev 6 标题与性质 | 编辑 |
| WA:3、76-77、118 | `.md.txt` 落点、围栏计数、`scope` | A-01（E-3） |
| WA:10、33、115、158 | WD 新 sha 与 blob | 绑定更新 |
| WA:63 | 命令变量补 `<o>`、`<r>`、`<branch>` | 按 WD:346 为 Q-07；编辑，含义与 WA:72、:83 一致 |
| WA:80 | `--assignment-diff` 逐项钉定 | A-02（E-1） |
| WA:118 | `scope` 补必填前缀、终止项、T2 键、V-WDOC-19、Rev 6 报告 | A-03、A-04、A-06 |
| WA:150-152、156、158 | Rev 5 报告 sha、Rev 6 轮次、确认文件表与原话模板 | 链条延续 |

- **无法解释的改动：** 没有找到。唯一没有说明的是 allowlist 的 `w.evidence_path` 指向 7.1 之外的 `docs/evidence/KOS-WORKSPACE-002-WDOC.md`（WDOC6-A-06）。它是工具强制的字段（`kos_plan_check.py:471-472`），不是范围扩张。
- **WA → WD 单向绑定：** WA:10、:33、:158 的 sha256 与 blob，以及 WA:115 的 sha256，都等于复算值 `60efe53a…5c8f` / `07a2896a…078fa`。WD 中没有 WA 的文件名或 sha（`rg -c '1944|ac9a3967|f589d022|1921-KW002'` 为 0）；WD:155 与 allowlist 只用 `rev<k>`、`rev*` 这样的模式。WA:150 写入的本 lane Rev 5 报告 24251 B、sha `a5200924…caac` 与复算一致。链条仍是单向的。
- **原话模板（WA:158）：** 1374 B，ASCII `"` 为 0 个，`\` 为 0 个；代入后嵌入 Decision envelope，JSON 解析通过。
- **Codex：** 只出现在 WD:294-296（7.4）、WD:351-352（修订记录）、WA:86、WA:141、WA:158，都是"不等待、不发 `@codex review`、不构成前置条件"。没有任何等待 Codex 或核对 Codex 的条件。

## 6. 各 ID 状态

| ID | 状态 | Rev 6 证据 |
|---|---|---|
| WDOC5-A-01（Major） | 关闭（实测） | WD:155、158-162、207、337；WA:3、76-77、118；第 4 节 |
| WDOC5-A-02（Minor） | 关闭；残余 WDOC6-A-01 | WD:166-175、193-206；WA:80 |
| WDOC5-A-03（Minor） | 关闭（设计层面） | WD:17、109-110、130（V-WDOC-11） |
| WDOC5-A-04（Minor） | 关闭（设计层面）；残余 WDOC6-A-02、A-03 | WD:18、97、107、138（V-WDOC-19） |
| WDOC5-A-05（Minor） | 关闭 | WD:96、197（在线列举、#51 与本 PR、每页 raw sha）；WD:322（`-L 1000`，条数小于上限，否则分页） |
| WDOC5-A-06（Note） | 关闭 | WD:55、103、122 |
| WDOC5-A-07（Note） | 关闭 | WD:324 |
| WDOC5-A-08（Note） | 关闭 | WD:112、137（`observation_input_invalid`，KOS3118，与 `ops/contract-registry.md:88` 一致）；WD:343 |
| WDOC5-A-09（Note） | 关闭 | WD:347；本 lane Rev 5 报告 sha 未变 |
| C5-1 | 已满足 | A-01 关闭，dry-run 用了最终路径 |
| C5-2 | 已满足 | A-02..A-05 都已处理；残余转为 C6-2 |

**WDOC5-Q-01..07（只依据文本，未查阅 Quality 输出）：** WD:346 把 Q-01 映射到 7.1 落点规则（与 A-01 相同，本 lane 已实测）；Q-02、Q-03、Q-06 映射到 7.3 第 3 项；Q-04 映射到 7.1 human-seen 行；Q-05 映射到 V-WDOC-18 与 registry 行；Q-07 映射到 WA。本 lane 只能确认这些位置确有对应改动，且这些改动本身没有架构问题。这些改动是否完整落实了 Quality 发现的原意，本 lane 不作判断。

## 7. 新发现

### WDOC6-A-01（Minor）E-1 没有关闭通用重复标题漏洞

- **证据：** `scripts/kos_plan_check.py:584` 把节列表转为 `dict(...)`，同名标题以最后一次为准；WD:203 与 WA:80 只核对 `^## Resource Ledger` 的出现次数。本 lane 实测 `dupboundary`：重复插入并改写 `## Boundary`，全部钉定与机械核对仍然通过（第 3.3 节、第 4 节）。
- **影响：** S1 不允许修改的节（Boundary、Authority、Handoff、Related records）可以被改写而不被工具发现，只能靠人工阅读 diff 发现；而 WD:204 写的是"核对者确认的是这些确定的字节"。
- **建议：** 在 WD 7.3 第 3 项与 WA:80 加一条机械核对：`H` 上 Assignment 的全部 `^## ` 标题行没有重复（例如 `rg '^## ' docs/assignments/KOS-WORKSPACE-002.md | sort | uniq -d` 无输出），并且标题集合恰好等于 `B` 上的集合加上 Resource Ledger 那一个。也可以用同样的方法核对 `--lifecycle` 涉及的其他记录。修工具（`kos_plan_check.py` 不在 S1 scope 中）留给以后的阶段。

### WDOC6-A-02（Minor）终止项没有绑定到 closeout PR 本身

- **证据：** WD:97 只核对位置、`lifecycle: closed` 与 `head.ref` 一致；3.6、3.7（WD:62-75）没有要求例外名单 PR 的 head 在 `carrier_prefix` 之下。
- **影响：** closeout PR 的 head 不在前缀下时，终止项可以指向最后一个工作 PR，使它的合并后事实永远不被核对，`--closeout` 却通过。
- **建议：** 二选一，并在 V-WDOC-19 加用例：(i) 3.7 规定例外名单 PR（至少第 1 类）的 head 必须在 `carrier_prefix` 之下，并且终止项的 PR 必须是列举中 `merged_at` 最晚的那个（合并前则必须是 open 且 `head.sha` 等于当前 `H` 的那个）；(ii) 工具核对终止项 PR 的 `merge_commit` 上 Assignment 为 `closed`，而它的第一个父提交上不是。

### WDOC6-A-03（Minor）终止项位置规则与 `lifecycle` 条件无法由 schema 表达，parity 会分歧

- **证据：** WD:110 要求 evaluator 的位置规则"与 schema 一致"；V-WDOC-19 (b)(d)（WD:138）期望 `extension_schema_invalid`。可是 evaluator 支持的关键字（`kos_workspace.py:324-328`）没有 `contains`、`maxContains`、`prefixItems`，JSON Schema 也不能表达"位于末尾"；`_ledger_assignment`（`kos_workspace.py:733`）看不到 `lifecycle`。
- **影响：** S1 实现时 parity 用例（`tests/test_kos_workspace_schemas.py:136`）无法同时满足，按 7.3 第 5 项会停止并出新 revision。
- **建议：** WD 写明：schema 只表达终止项的键形（`oneOf`：完整 8 键，或只有 `pr`、`head_ref`、`closeout_carrier: true`）；"至多 1 项、位于末尾"由 evaluator 判定，parity fixture 把它标为 schema 不可表达的已知差异；"`lifecycle` 必须为 `closed`"由 `--closeout` 判定，并写明 token。

### WDOC6-A-04（Note）落点规则的措辞是全局的，但 `main` 上已有含围栏的 `.md` 原字节文件

- **证据：** WD:158 写"不得以 `.md` 结尾落在 `docs/` 之下的任何位置"。本 lane 的计数显示，`main` 上的 `docs/product-decisions/human-seen/2026-10-02-2348-E1-fix-Decision-AUTH.md` 与 `2026-10-03-2341-FIX2-decision-auth-draft.md` 各含 1 段围栏（按 WD:160 会被当作记录读入）。
- **建议：** 写明这条规则约束 S1 及以后新落库的文件，已有文件不变；把这条约定写进 `ops/` 留给后续阶段。

### WDOC6-A-05（Note）行号引用

- WD:161 的 `kos_workspace.py:2162` 应为 :2159（`name.endswith(".md")`）。另外可以补上 `kos_plan_check.py:108` 与 `kos_validate.py:386`。

### WDOC6-A-06（Note）allowlist 的 `w.evidence_path`

- WD:214 的 `docs/evidence/KOS-WORKSPACE-002-WDOC.md` 不在 7.1 中，但 `--assignment-diff` 会放行它（`kos_plan_check.py:501`）。这是 `load_allowlist` 强制的字段（:471-472），WA:79 的子集核对能兜住。建议 WD 加一句"S1 不写该路径，它只是工具必需字段；7.1 子集核对优先"。

## 8. Non-claims

- 审阅者为 `KOS Architecture Reviewer`（agent id `fcb4dac4-3537-48b6-9d1b-1659f0fe9f9e`），独立于执行线（iOS开发大师 / Executor），受 DoubleShy0N 指派为 Architecture reviewer。如实披露：与执行线共享同一台主机（box）与同一 gh 账号 `shchnk1103`。本报告不自行认定独立性，是否满足 required-independent 由 Human 最终判定。
- 本报告没有打开或查阅 Quality lane 的任何报告或输出；Q 编号只依据 WD、WA 与处置文本评估。
- **未完成：** 变更清单与 Rev 6 tar 不存在，所以它们的复算、tar 成员比对，以及 hunk 与变更清单的对照都没有做（C6-1）。
- **性质：** 本报告不是 Decision，也不是 AUTH。它不授权 S1、push、PR、merge 或任何删除。
- **范围：** 本报告只核对 Rev 5→Rev 6 的差异与各 ID 的落实，不是实现审阅；sim 只模拟记录与落库，没有实现任何工具改动。
- **只读：**
  - `gh api` 只用 GET；`git fetch` 与 `ls-remote` 只读；
  - 没有修改 `/workspace/kw001/` 下的任何文件，也没有接触 `/workspace/kw001/kos-agent-kit`；
  - scratch clone 是 `/workspace/kos-ws-002-review/wdoc6/sim`，其中的 scratch 提交只存在于本地，没有 push；脚本与输出在 `wdoc6/` 下；
  - 临时目录 `/dev/shm/wdoc6-arch/` 按指示保留，没有删除；
  - Python 以 `-B`、`PYTHONDONTWRITEBYTECODE=1` 运行。

## 已授权 / 待授权 / Blocker

- **已授权：**
  - 本 lane 对 W-DOC Rev 6 做只读差异核对（PM agent 派单）；
  - 按处置 N-1..N-21（Human 2026-10-16 19:13 +08:00 确认）及 Rev 5 差异核对的发现起草 Rev 6；
  - Codex 前置条件按 Human 2026-10-16 15:56 +08:00 的裁定改为记录。
  - S1、`PD-KOS-WORKSPACE-002-PHASE-WDOC`、`AUTH-KOS-WORKSPACE-002-WDOC`、push、PR、merge 与分支删除都还没有被授权。
- **待授权：** 依次进行：
  1. 交付变更清单与 Rev 6 tar 并补核（C6-1），或由 Human 裁定不需要；
  2. WDOC6-A-01..03 出 Rev 7 处理并做差异核对，或由 Human 逐项裁定按现状接受（C6-2）；
  3. Executor 做确认文件，Human 逐字确认原话。
- **Blocker：** 设计层面没有 Blocker，WDOC5-A-01 已修复。进入 Human 确认之前，C6-1 的两个输入缺失须先解决（交付补核或 Human 裁定）。
