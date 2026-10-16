# KOS-WORKSPACE-002 W1 Rev 2 差异核对（Architecture lane）

审阅者为 `KOS Architecture Reviewer`（agent id `fcb4dac4-3537-48b6-9d1b-1659f0fe9f9e`），独立于执行线（iOS开发大师 / Executor），受 DoubleShy0N 指派为 Architecture reviewer。如实披露：与执行线共享同一台主机（box）与同一 gh 账号 `shchnk1103`。本报告不自行认定独立性，是否满足 required-independent 由 Human 最终判定。

- **审阅对象：**
  - W1 phase doc Rev 2，下文记作 PD2:行号；
  - W1 WA Rev 2，下文记作 WA2:行号；
  - 变更对照表，下文记作 CT:行号；
  - 对照基线 Rev 1（PD1、WA1）。
- **依据：**
  - Human 22:19 确认的处置稿 `2026-10-16-2218-KW002-W1-Rev1-disposition.md`，P-1..P-8 全部按默认；
  - 本 lane 的 Rev 1 报告 `W1-Rev1-review-architecture.md`（`c9dc4b35…295a`）；
  - `main` = `74e5035f`，只读 worktree 位于 `/workspace/kos-ws-002-review/w1r1/m`，下文记作 main:路径:行号。
- **范围：** 按收敛规则，只核对改动部分及会影响后续任务的内容，不通读全文。
- **lane 声明：**
  - 本 lane 没有查阅 Quality lane 的任何产出，也没有参考 Quality lane；
  - 处置稿与变更对照表中出现的 Q 编号，本 lane 只照原文转述，未核实其内容；
  - 起草者的自评与"实测"标为「起草者记录、本 lane 未复现」；
  - 本 lane 不复现测试。
- **时间：** Asia/Shanghai（+08:00）。

## 1. 结论

**Verdict：Pass**

A-01..A-03 都已按处置稿落实，没有残留的必修项。本轮新发现 5 条，均为 Minor 或 Note，标为可记入 History。按收敛规则，不需要出 Rev 3。

| ID | 严重度 | 一句话 | 标注 |
|---|---|---|---|
| W1R2-A-01 | Minor | 盘点"诊断恰好 KOS3418 ×3"的钉定，与"经共享加载器读取 001 与 002 的台账"互相矛盾：001 也是 3 个 `1.0-proposed` 扩展，按代码应为 ×6 | 可记入 History / 请 Human 接受（建议在确认原话中写明澄清，见正文） |
| W1R2-A-02 | Minor | T3 reconcile 的 GET 替代路径没有钉定 `observer`、`method`、`observed_at` 的取值、分页，以及 RES-1 条目的构造 | 可记入 History / 请 Human 接受 |
| W1R2-A-03 | Minor | W1-3 第 4 项的 `git fetch` 与分支 push 同样依赖坏掉的 credential helper；逐命令 `-c` 的做法没有写进文档或 AUTH | 可记入 History / 请 Human 接受 |
| W1R2-A-04 | Note | `kos_cleanup` 子进程的 argv 用相对路径（`scripts/…`、RR），没有写明 cwd 必须是 clone 根目录 | 可记入 History / 请 Human 接受 |
| W1R2-A-05 | Note | phase doc 31108 B，超出 20 KB 的体积目标 | 可记入 History / 请 Human 接受 |
| 「必须确认前修」 | — | 无 | — |

## 2. sha 复算与变更表完整性

| 文件 | 字节 | sha256 | blob | 结果 |
|---|---|---|---|---|
| PD2 | 31108 | `ff2d9f50070c3e1cd089c29db393a8e6785ed5952aec3cd29936aa64743f6ac2` | `3c1d63fcf7227330697a9b6c4d8a397fbd7f6544` | 一致 |
| WA2 | 15268 | `e556f9346bfeb66795d806217249de2e4bbd2963a0a9333a3fa8627f3b50ee12` | — | 一致 |
| 变更表 | 11403 | `0dbb2925e55bc6944685331c896665caf9ec620a23775e0c64f3157c204c9d5d` | — | 一致 |
| 处置稿 | 3443 | `6cc989e9014abda5af1da4b8d51f7335b3f1a87827ddb3f752dd90dc5c53c5f5` | — | 一致 |
| 本 lane Rev 1 报告 | — | `c9dc4b355d5381f6c523151b2a0ac730c85281e42f6dc246407171f3a3ed295a` | — | 一致 |
| Human 原话附件 `2026-10-16-2203-KW002-Human-quotes-2130-2136.md` | 451 | `6b659eb1be26c56113c9ba53516cd977a3c1ab73fdc4fc075ff13513543125bd` | — | 与 PD2:32 一致；以三个反引号开头的行为 0 |

**内部绑定：** WA2:109 与 :144 所列 phase doc 的 sha 与 blob 等于复算值；plan 仍为 `1958fbae…`。

**变更表完整性：**

- `diff -U0` 得到 PD 31 个 hunk、WA 16 个 hunk，与 CT:7 一致。
- 每个 hunk 都能在 CT 的某一行找到对应：PD 按 Rev 1 行号依次为 1、3、31 后、33、38、40、46、50、55、59、62、65、71、75、79、81、85、87 后、89、109、111、122、133、135、143、147、150、156、160、163、174；WA 依次为 1、3、5、8、11、16、31、43、49、56 后、69、78、81、101、111、113。
- CT:93 声称以下部分逐字未变，diff 证实属实：PD 第 2 节事实表（16–24）、6.3、第 9 节前五条，以及 WA 的 C 节。
- 结论：变更表完整，没有未列出的改动。

## 3. Rev 1 findings 的落实

| Finding | 处置稿 | Rev 2 位置 | 结论 |
|---|---|---|---|
| A-01（Major） | P-1 | WA2:49、53-80；PD2:204 | **已落实。** W1-3 改为自足的全文第 1–8 项：分支名都按字面写出（:66、:78）；"phase doc"指 W1 phase doc，WD 只以"WD §x"引用（:57）；第 6 项指向 6.4（:76）；第 5 项补回了 R→H 只增实现审阅报告（:72）、冻结清单与 `create mode 100644`（:73）、`find '*KW002-W1-WA-rev*.md'` 与确认原话等于模板（:71）、原字节 sha（:70），并换成 W1 的期望（:74-75）。逐项对照 WD-3（main:docs/product-decisions/KOS-WORKSPACE-002-phase-WDOC-approval.md:51-67），只有 W1 特有的差异，没有遗漏 |
| A-02（Major） | P-1 | PD2:162、177、207；WA2:112 | **已落实。** 第 6 步是 PR 打开后、`R` 之前的 T3 reconcile，报告写进 History，时点符合 `ops/workspace-resources.md:106`、:268。期望钉定：exit 0，KOS3418 ×3 + 1 条 KOS3127，RES-1 为 `present` / `none`，没有 KOS3115。码与 token 已对照 main:scripts/kos_workspace.py:119、:138。GET 替代路径见第 4 节第 7 项与 W1R2-A-02 |
| A-03（Major） | P-1 | PD2:48、190 | **已落实。** 命令带 `--accept-proposed`，`tool_result` 中 `non_authoritative: true`；不带时为 exit 2 KOS3402，与 main:scripts/kos_workspace.py:1460-1466 一致。诊断计数见 W1R2-A-01 |
| A-04 | P-6 | PD2:50、54-63 | 已落实：写明权威边界、以 import 复用 `enumerate_carriers` / `CarrierSource`、给出分类映射表 |
| A-05 | P-6 | PD2:70、75、122 | 已落实：给出完整 argv（含 `-B`）、子进程环境去掉 `GIT_*`、只读规则的约束范围、argv 白名单。cwd 见 W1R2-A-04 |
| A-06 | P-1 | PD2:87-105、175 | **已落实。** 本 lane 用 main 的 evaluator 校验 PD2:88 的行（填入任意 `created_at`），结果为无错误。Resource Ledger 模板替换后为 634 B，本 lane 复算一致。`envelope_display` 把 `retention` 投影为 class（main:scripts/kos_ledger_check.py:522-523），与模板中的 `keep` 一致。终态路径与常设钉定都已写明；钉定的 message 与 main:scripts/kos_ledger_check.py:255-256 的格式一致 |
| A-07 | P-6 | PD2:160-161、189 | 已落实：先登记后盘点；工具再有修改就重跑 |
| A-08 | P-4 / P-7 | PD2:64-67、193-196、223 | 已落实：`report_only` 不递归，tmp 根只给计数，`/workspace` 只列名称；其余部分进入 History 待记清单 |
| A-09 | P-6 | PD2:110 | 已落实：新键 `w1_steps.S1`，并断言与 `steps`、`wdoc_steps` 不相交 |
| A-10 | P-6 | PD2:118、125 | 已落实：V-W1-3 覆盖五类，新增 V-W1-10 |
| A-11 | P-7 | PD2:219 | 已落实：进入 History 待记清单，并给出围栏计数的公式 |
| A-12 | P-7 | PD2:220 | 已落实：进入 History 待记清单 |
| A-13 | P-6 | WA2:82-87、132 | 已落实：Decision 补上 `## Acceptance` 节（仍只有 3 种占位）；AUTH 写明只读盘点与 reconcile 不属于 `host_or_environment_action`，而改 git 配置或 credential 属于该排除项 |

## 4. 起草方自行选择的判定

1. **Human 原话附件按原字节落库**（PD2:32、149；WA2:70、142）：**可接受。**
   - 这补齐了 History 中原话的来源；
   - 字节与 sha 一致，没有围栏行；
   - 落在 `docs/product-decisions/human-seen/` 下，加载器会扫描该目录，但它不含 envelope，所以不会被当作记录读入，与现有的确认文件同类；
   - 确认文件的 sha 表与 W1-3 第 5 项都已列入。
2. **RES-1 终态默认 `transferred` 给 Human**（PD2:104）：**可接受，记入 History。**
   - 它对应 A-06 指出的问题：`keep` 行只能经 `transferred` 收尾（main:scripts/kos_ledger_check.py:215-218）；
   - 对应的门要求 `receiver` 有 `owner`、`record_ref`、`accepted_at`（:250-252），届时需要一份 Human 记录作为 `record_ref`；
   - W1 不选，由 002 closeout 决定，这个分工合理；
   - 移交后 clone 不再受任何台账约束，这一点应写入 closeout 的 phase doc。
3. **`--max-entries` 缺省为 200000**（PD2:48）：**可接受。**
   - 递归尺寸只对 `attribution: task` 的条目计算，规模可控；
   - 超出时记 `size_partial: true`，失败方向偏严。
4. **新键名 `w1_steps`**（PD2:110）：**可接受，记入 History。**
   - 与 S1 偏差 2 的做法一致，也落实了 A-09；
   - 每个阶段一个新键，会让键逐渐增多。建议在 W2 或 W3 把 V-COV 泛化为按阶段的结构，例如 `phase_steps.<phase>.<step>`。
5. **6.1 去掉 W1-S1 的最终 `H` 报告**（PD2:150、208；WA2:65）：**可接受。**
   - 这份报告在 `H` 之后才产生，不可能出现在本 PR 中；
   - 它随 W2 的第一个工作 PR 落库，这与 W1 closeout 及 W1-3 第 3 项一致，也与 S1 的做法一致。
6. **assignment-diff 的 `rule` 改写为字面串**（PD2:176；WA2:74）：**可接受。** 字面串等于 `AUTH_LIFECYCLE_RULE`（main:scripts/kos_plan_check.py:648），语义不变，机械核对也更直接。
7. **T3 reconcile 改用 GET 构造的 `--observations`**（PD2:177）：**可接受，作为首选路径。** 不建议把逐命令 `-c` 作为首选。
   - **最小验证（本 lane，只读）：**
     - `git config --show-origin --get-regexp 'credential.*'` 显示，`/home/box/.gitconfig` 中按 URL 限定的 `credential.https://github.com.helper` 为 `!/usr/bin/gh auth git-credential`（另有一个空值项重置）；
     - 不带 URL 的 `credential.helper` 为空，所以 `git config --global --get-all credential.helper` 没有输出；
     - `/usr/bin/gh` 不存在，`/usr/local/bin/gh` 存在（root，755）。
     - PD2:177 的描述属实。
   - **技术上不可行：**
     - `kos_ledger_check` 的 `git ls-remote` 由工具内部发出（main:scripts/kos_ledger_check.py:338、:352）；
     - 子进程的环境用 `scrubbed_environment()` 去掉了全部 `GIT_*`，`GIT_CONFIG_COUNT` 等也被去掉（:315-324）；
     - 工具没有把 `-c` 透传给 git 的参数。
     - 因此逐命令 `-c` 到不了工具内部的 git 调用。要让在线路径可用，只能改 git 配置（全局或 clone 的 `.git/config`），或改环境（`HOME`、`PATH`、补一个 `/usr/bin/gh`）。按 WA2:132 的定义，这些都属于 `host_or_environment_action`，或者是工具安装，不在授权之内。
   - **权威是否等价：**
     - `ops/workspace-resources.md` 2.4 的方法允许"分支用托管 API 或 `git ls-remote`"，所以以 GET 为依据在规范上与在线路径等价；
     - 两条路径的比较逻辑是同一段代码（`mode_reconcile`），区别只在观测由谁采集。
     - GET 路径的输入可以重放，原文的 sha 写进 History，Quality 可以离线复算。在线路径不保存 `ls-remote` 的原文。所以就审计性而言，GET 路径更好。
   - **与 S1 findings 的关系：**
     - **WDOCS1-A-04（缺键时静默改走在线）：** 观测文件含有 `open_pulls` 键，所以走注入源（main:scripts/kos_ledger_check.py:1572）。即使漏了某个 ref 的应答，结果也是 status 0，进而 `hosting_observation_unavailable`、exit 2，不会静默改走在线。
     - **WDOCS1-A-05（分页）：** `git/matching-refs` 与 `pulls?head=` 这两个 GET 都没有写分页。前缀下只有 1–2 个 ref，风险很低，但应钉定 `per_page` 与条数（见 W1R2-A-02）。
   - **逐命令 `-c` 本身：**
     - 它只作用于当前进程，不写配置文件，凭据仍是 `gh api` 已在使用的同一 gh 登录。按 WA2:132 的字面（"改动 git 配置、credential 或任何环境设置"），它不属于排除项。
     - 但它确实绕开了 host 上的配置项。它适用于工程师在 shell 中直接执行的 `git push` / `git fetch`，不适用于工具内部的调用。这一用法应写明（见 W1R2-A-03）。
     - 如实披露：本 lane 在 S1 审阅时，对自己的 scratch clone 做只读 fetch，也用过同样的逐命令 `-c`。

## 5. 体积意见（31108 B，目标 ≤ 20 KB）

- 超出部分主要是钉定的期望与核对命令：6.4、RES-1 的行与模板、V-W1-1 的细则。这些都是 Rev 1 审阅要求补上的可核验内容，删掉会重新带来歧义。
- 现在拆分或压缩，会改变 sha，并迫使出 Rev 3 和新一轮差异核对，与收敛规则相悖。
- **建议：** 本轮不处理，记入 History（W1R2-A-05）。从 W2 起，把各阶段反复出现的合并条款骨架与合并前检查骨架做成 `templates/` 或 `ops/` 中的模板，由 phase doc 引用其版本，以控制体积。

## 6. 新 findings

### W1R2-A-01（Minor）盘点的 KOS3418 计数

- **证据：**
  - PD2:48 写的是"经共享加载器读取……（001 与 002）"，同时钉定"诊断恰好 KOS3418 ×3（002 的三个 proposed 扩展，与 `--consistency` 相同）"，以及"不带时 exit 2（KOS3402 ×3）"；
  - main 上 001 的 envelope 有 3 个 `1.0-proposed` 扩展（`kos.resource-ledger`、`kos.environment-reservation`、`kos.planning`），与 002 相同（本 lane 只读解析）；
  - `interpret_extensions` 对每个 proposed 扩展各报一条 KOS3418（main:scripts/kos_workspace.py:1461-1463）。
  - 按代码，KOS3418 应为 ×6，不带 `--accept-proposed` 时 KOS3402 也应为 ×6。除非盘点对 001 只解释台账扩展或另行处理，而 PD2 没有这么写。PD2:48 的"实测"是在工具实现之前测的，只测到了共享加载器读 002 的行为（「起草者记录、本 lane 未复现」）。
- **影响：** 按 PD2:185 / WD 7.3 第 5 项，实现时结果与钉定不符就要停止并出新 revision。
- **建议：** 不出 Rev 3。在确认原话或 History 中写明澄清："KOS3418 / KOS3402 的条数为所读各 Assignment 的 proposed 扩展数之和（001 与 002 各 3，共 6）"。Human 接受这条澄清后，实现按此钉定。Human 不接受时，本条升为必修。
- **标注：** 可记入 History / 请 Human 接受。

### W1R2-A-02（Minor）T3 reconcile 的 GET 替代路径需要补足钉定

- **证据：**
  - PD2:177 只写了由两个 GET 加 RES-1 的 `lstat` 构造观测；
  - `mode_reconcile` 要求观测文件有 `observer`、`observed_at`、`method` 与 `resources`（main:scripts/kos_ledger_check.py:374-378）；
  - 前缀下的 ref 要以 `origin:<ref>` 形式出现在 `resources` 中，并带 `sha`。
- **建议：** 在 History 中写明：
  - `method` 写为可区分在线路径的值，例如 `hosting_api GET (read-only) / os.lstat`；在线路径的值是 `git ls-remote / os.lstat (read-only)`（main:scripts/kos_ledger_check.py:365）；这一项对应 ops 2.4；
  - `open_pulls` 以 head ref 为键，值为 `[status, body]`（main:scripts/kos_ledger_check.py:1506-1507、:1549-1550）；
  - `observer` 写明构造者与命令；
  - `observed_at` 取 GET 的时刻；
  - `matching-refs` 带 `per_page=100`，并写明条数；
  - RES-1 条目是 `{"locator": <realpath>, "observed": "present"}`，`lstat` 结果另记；
  - 观测文件及每个 GET 原文的 sha256。
- **标注：** 可记入 History / 请 Human 接受。

### W1R2-A-03（Minor）push 与 fetch 的 credential 做法没有写明

- **证据：**
  - W1-3 第 4 项要求在 clone 中 `git fetch origin refs/pull/<N>/head`（WA2:66），工程师还要 push 分支；这两个操作都会经过第 4 节第 7 项所述那个坏掉的 helper；
  - WA2:132 只说改配置属于排除项，没有说逐命令 `-c` 是否允许；
  - S1 的偏差 1 已经用过这种做法。
- **建议：** 二选一，并写入 History：
  - (a) 明确允许在 shell 中对 `git push` / `git fetch` 逐命令使用 `-c credential.helper= -c 'credential.helper=!/usr/local/bin/gh auth git-credential'`，不写配置，并在 PR 描述中列出用到它的命令；
  - (b) 把第 4 项的祖先核对改为 GET `repos/<o>/<r>/compare/B...H`，要求 `status` 为 `ahead` 且 `behind_by` 为 0，避开 fetch。
  - 修好 host 的 `/usr/bin/gh` 路径属于 `host_or_environment_action`，需要 Human 另行决定。
- **标注：** 可记入 History / 请 Human 接受。

### W1R2-A-04（Note）`kos_cleanup` 子进程的 cwd

- **证据：** PD2:70 的 argv 用 `scripts/kos_cleanup.py` 与相对路径的 RR；`kos_cleanup` 的 `--project-root` 缺省为 `.`（main:scripts/kos_cleanup.py:1155）。
- **建议：** 写明子进程的 cwd 是所盘点 clone 的根目录，或者改用绝对路径并显式给出 `--project-root`。V-W1-7 的 argv 白名单也要包含这一点。
- **标注：** 可记入 History / 请 Human 接受。

### W1R2-A-05（Note）体积

- **证据：** PD2 为 31108 B，体积目标为 ≤ 20 KB。
- **建议：** 见第 5 节：本轮不处理，从 W2 起把骨架模板化。
- **标注：** 可记入 History / 请 Human 接受。

## 7. 本 lane 的核对方式

- 对四份输入、本 lane 的 Rev 1 报告与 Human 原话附件复算了 sha。
- 对 PD 与 WA 做 `diff -U0`，逐个 hunk 对照变更表。
- 在 main worktree 上阅读代码。
- 用 main 的 evaluator 校验 RES-1 的行，并复算 Resource Ledger 模板的字节数。这只调用库函数，不写文件。
- 只读查看 git 配置（`--show-origin --get-regexp`）与两条 gh 路径，没有修改任何配置。
- 没有运行测试、工具或 dry-run，也没有任何 GitHub 请求（本轮不需要）。
- scratch 文件位于 `/workspace/kos-ws-002-review/w1r2/`（`pd.diff`、`wa.diff`）。

## 8. Non-claims

- 审阅者为 `KOS Architecture Reviewer`（agent id `fcb4dac4-3537-48b6-9d1b-1659f0fe9f9e`），独立于执行线（iOS开发大师 / Executor），受 DoubleShy0N 指派为 Architecture reviewer。如实披露：与执行线共享同一台主机（box）与同一 gh 账号 `shchnk1103`。本报告不自行认定独立性，是否满足 required-independent 由 Human 最终判定。
- 本报告没有参考 Quality lane，也不对 Q 编号 findings 的内容表态。
- 本报告不复现起草方的 dry-run 或"实测"。
- 本报告不通读 Rev 2 中未改动的部分。
- 本 lane 没有修改或删除 `/workspace/kw001` 下的任何内容，没有修改 git 全局配置，没有删除任何东西。

已授权：W1 Rev 2 差异核对（Architecture lane，只读）；只读查看 git 配置与 gh 路径。
待授权：W1R2-A-01..A-05 的处置（建议全部记入 History；A-01 的澄清建议写进确认原话）；W1 的确认、Decision 接受、AUTH 签发与 S1 的执行。
Blocker：无。
