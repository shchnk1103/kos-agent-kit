# KOS-WORKSPACE-002 W-DOC Rev 6 差异核对（Quality lane）

- 审阅者：KOS Quality Reviewer（Grok Bot agent），Quality lane
- 时间：2026-10-16 19:58 +08:00
- 基线：`shchnk1103/kos-agent-kit` `main` = `014fea1d7f74b9cf7125027f1327b83dd8dc14c8`（`gh api repos/shchnk1103/kos-agent-kit/git/ref/heads/main`，只读 GET；`matching-refs/heads/kos-workspace-002/` 为 0 条）
- 性质：只读差异核对。没有 commit、push、PR、评论或任何 GitHub 写操作；没有 Accept Decision，也没有签发或消费 AUTH。
- 环境披露：box 是共享机器；gh 账户为 `shchnk1103`。`/usr/bin/gh` 已不存在（现为 `/usr/local/bin/gh`），因此 git credential helper 在 `fetch`/`ls-remote` 时失败；本轮没有修改 git 配置，基线只用 `gh api` 的 GET 确认。

## 1. 输入

| 输入 | 路径 | 字节 | sha256 | 状态 |
|---|---|---|---|---|
| WD Rev 6 | `/workspace/kw001/human-seen/2026-10-16-1943-KW002-WD-rev6.md` | 49707 | `60efe53a4a8963028d110d8c277e10e85df113da324f10235b9f9217d6558c5f`（blob `07a2896a9d4b93e1f794b45f64c8282138c078fa`） | 已核对 |
| WA Rev 6 | `/workspace/kw001/human-seen/2026-10-16-1944-KW002-WA-rev6.md` | 21408 | `ac9a3967b13f019bc56481cb450cc4f8e83acd5340d75c1253243ac7598f0e89` | 已核对 |
| 变更清单 Rev 6 | `/workspace/kw001/human-seen/2026-10-16-1947-KW002-WDWA-rev6-changes.md` | — | 期望 `5ae9f632…` | **缺失**（19:50、19:52、19:58 三次检查都不存在） |
| 草案 tar Rev 6 | `/workspace/kw001/KW002-WDOC-Rev6-drafts.tar` | — | 期望 `368423f3…` | **缺失**（同上） |
| WD Rev 5 / WA Rev 5 | `…/2026-10-16-1916-KW002-WD-rev5.md` / `…/2026-10-16-1921-KW002-WA-rev5.md` | 37193 / 19055 | `6ca16c09…` / `f589d022…` | 已核对，作为 diff 基准 |
| W-DOC Rev 4 处置 | `…/2026-10-16-1907-KW002-WDOC-Rev4-disposition.md` | 21683 | `796ab395795f9a14cdfb707c0227eed25ae319b6b2b4c562d30699d4bbfe97ac` | 已核对 |
| 本 lane Rev 5 报告 | `/workspace/kos-ws-002-review/W-DOC-Rev5-diffcheck-quality.md` | 24049 | `6ea87d0daf586324fcc394d95e0e13fa17f756034bad2cb4c21d122d58b7b552` | 与 WA D 节写入值一致 |
| Architecture Rev 5 报告 | `/workspace/kos-ws-002-review/W-DOC-Rev5-diffcheck-architecture.md` | 24251 | `a52009249d69efb24c13c9c674bfd0ba2872abf6a4b9bd07ef23b829fcf9caac` | **只算 hash，未读内容**；与 WA:151、WA:158 写入值一致 |
| Architecture Rev 4 报告 | `/workspace/kos-ws-002-review/W-DOC-Rev4-review-architecture.md` | — | `fadacad20fa24982db62295bca20e491ec716578218b0ddbb44769222628fde8` | 只算 hash，与确认原话一致 |

变更清单与 tar 缺失，所以“每个 hunk 对应哪一条发现”只能按 WD §10 的映射、WD §11 的 Rev 6 记录和原始 `diff -U0` 判断（WD 10 个 hunk、WA 9 个 hunk）。没有发现 §10/§11 之外的改动。

**A 项判断方式：** WDOC5-A-01..09 只按 WD §10 的映射文字和 WD/WA 草案正文判断。本 lane 没有读 Architecture lane 的任何输出（只算了上表中的 hash）。按要求本应同时参考变更清单，但该文件缺失。

## 2. 结论

**Pass with conditions。**

我在 `014fea1d` 的全新导出上独立构建了 S1 记录更新，记录内容只依据 WD Rev 6 §7.1，WA 放在最终路径 `.md.txt`。在这个树上，7.3 第 3 项的全部钉定期望都复现：

- `--assignment-diff` 用完整命令运行：exit 1；KOS3418×3；恰好 1 条 KOS3302，`path` 与 `message` 逐字相同；没有其他诊断；
- plan-only AUTH 行为 `M` / `PL section 5 AUTH lifecycle transition (field-level)`；
- Resource Ledger 标题行 1 行；节文本 293 B，sha256 `2c0b6ca8175c16f1e76d42f0d4020972a5bc3d86e2a9719b18a65968633c02a2`；
- `bash tests/run.sh` 386 OK。

Rev 5 的 Q-01..Q-07 在草案文本中都已处理。

本 lane 在 Rev 5 中提出的“移到 `docs/reviews/` 后全绿”是**错误**的。本轮已复现起草方的判断，记为 WDOC6-Q-01（自报）。

条件：

- C-1：补交变更清单与 tar，或在确认文件中说明它们不存在，并列出其 sha；
- C-2：把 WDOC6-Q-02 的围栏计数改成可机械判定的命令。

其余为 Low/Info。

## 3. 发现

基线 sha 都指 `014fea1d7f74b9cf7125027f1327b83dd8dc14c8`。

| ID | 严重度 | 位置 | 问题 | 建议 |
|---|---|---|---|---|
| WDOC6-Q-01（自报） | Medium | 本 lane Rev 5 报告 WDOC5-Q-01 的建议（“实测移到 `docs/reviews/` 后 #6–#10 全绿”），及其 §5 表第 6 行（“删除，或移到 docs/reviews/”）；工具 `tests/test_kos_ledger_archive.py:150`（`run_ledger` 固定 `--records-root docs`）、`:821`（复制整个 `docs/`） | 这个说法是**错的**，不只是不精确。Rev 5 的 #9、#10 是在**删除了 WA** 的树上跑的（`ad5.py`/`run5.py` 用 `unlink`），从未对“WA 在 `docs/reviews/`”的树跑过 `tests/run.sh` 或 records-root 为 `docs` 的检查。本轮复现：WA 以 `.md` 放在 `docs/reviews/` 时，`tests/run.sh` 失败 1 项，即 `test_v_arc_12_known_remainder`（`AssertionError: 2 != 1`），诊断为 KOS3419 `record_unreadable`（`KOS2112 同一 owner record 只能有一个 canonical envelope`，path `docs/reviews/2026-10-16-1944-KW002-WA-rev6.md`）。起草方在 WD:348 的更正准确 | 草案无需再改，WD:348 的更正保留即可。该 Rev 5 报告按原字节落库（sha 已写入确认原话），更正以本报告为准。Human 确认时应知道：Rev 5 报告中这一条建议作废 |
| WDOC6-Q-02 | Low | WA:80；WD:158-162（7.1 落点规则） | `rg -c '^```kos-record'` 只打印计数非 0 的文件（ripgrep 14.1.1 实测）。“其他文件都为 0”无法从输出读出，而文件不存在时同样没有输出（rg 只在 stderr 报错，rc=2）。规则对“reviews”路径中的 glob（`…-S1-rereview-*.md`）也没有说明要展开 | 改为：对 7.1 human-seen 与 reviews 的**显式路径**（glob 先展开）运行 `rg -c --include-zero '^```kos-record' <paths> \| sort`。要求每个路径恰好 1 行、rc 为 0，WA `.md.txt` 为 2，其余为 0。另加 `find docs -name '*KW002-WA-rev*.md'` 输出为空，把“`docs/` 之下没有以 `.md` 结尾的 WA 副本”变成机械项。模式比工具的开栏条件（整行等于 `` ```kos-record ``，`kos_workspace.py:1857-1883`）宽，属于保守方向，可保留 |
| WDOC6-Q-03 | Info | WD:207（参考 dry-run 负对照） | “WA 以 `.md` 放在 human-seen 时前 4 项都 exit 2（KOS3419）”与我的复现不完全一致：scratch-root `kos_validate` 为 exit 0 `[KOS2006]`，因为 scratch root 只含 001/002 的记录，不含 human-seen。`--lifecycle`（加或不加 `--accept-proposed`）、`--consistency`、`--closeout` 与 `--assignment-diff` 都 exit 2（KOS3419） | 改为“除 scratch-root `kos_validate` 外，`--lifecycle`、`--consistency`、`--closeout`、`--assignment-diff` 都 exit 2（KOS3419）” |
| WDOC6-Q-04 | Info | WD:17 与 WD:130（V-WDOC-11） | §2 规定 `w-doc-1` 下缺 `carrier_prefix` 时 `--timeliness`、`--closeout`、`--derive-merged` 都 fail-closed，V-WDOC-11 只对前两者断言 exit 2 | V-WDOC-11 加一条 `--derive-merged` exit 2 用例 |
| WDOC6-Q-05 | Info | WD:324（期限） | 30 天与 7 天的期限只是 Executor 的报告义务，没有落到记录或工具里。S1 之后若换了 Executor 会话，可能没人记得 | S1 写 Assignment 时，在 Gates 或 Authorization frontier 的叙述中写一行“W-DOC closeout 期限：S1 merged_at + 30 天；AUTH expires_at − 7 天”。这两节都在 S1 allowlist 内，不需改 allowlist |
| WDOC6-Q-06 | Info | 输入 | Rev 6 变更清单与草案 tar 缺失（见 §1），WA D 节与 WD 7.5 也没有列出它们的 sha | 即条件 C-1 |

## 4. Rev 5 发现的关闭情况

### 4.1 Quality（WDOC5-Q-01..07）

| ID | Rev 6 落点 | 判定 | 依据 |
|---|---|---|---|
| Q-01 High | WD:158-162 落点规则；WA:3；WA:76-77；AUTH scope（WA:118） | **关闭** | WA 以 `.md.txt` 落 human-seen，复现见 §5 #1-#6。工具只读 `.md`：`kos_workspace.py:1948`（`rglob("*.md")`）、`:2162`（`endswith(".md")`）；`kos_ledger_check.py:115`（`endswith(".md")`）；`kos_validate.py:386/410` 的 include `**/*.md` 不匹配 `x.md.txt`。我 Rev 5 提出的替代建议是错的，见 WDOC6-Q-01 |
| Q-02 Medium | WD:198（plan-only AUTH 留在 allowlist 之外）；allowlist 不含该路径；WA:80 | **关闭** | 复现：`rule` 为 field-level 规则（#13）。篡改 `scope` 时报 KOS3308（#14）。对照组把它放进 allowlist 后篡改不被发现（#15） |
| Q-03 Low | WD:203 与 WA:80（标题行 1 行 + 节 sha） | **关闭** | 重复节、改 1 字节时工具输出与主用例完全相同，只有这两项机械核对能区分（#16、#17） |
| Q-04 Low | WD 7.5 处置行标“起草方补充”；WA:156 的确认文件表 | **在草案中关闭**；变更清单部分无法核对（文件缺失） | — |
| Q-05 Low | WD:112、WD:137 | **关闭** | `observation_input_invalid` 在 `ops/contract-registry.md:88` 登记为 KOS3118，exit 2；`kos_ledger_check.py` 已用 |
| Q-06 Info | WD:198-204 | **关闭** | 句子已理顺；`--base B`，`B` 在 WD:193 声明 |
| Q-07 Info | WA:63 | **关闭** | `<o>`、`<r>`、`<branch>` 已在落库节声明并给值 |

### 4.2 Architecture（WDOC5-A-01..09）

只按 WD §10 映射（WD:346-348）与草案正文判断，未读 Architecture 输出。

| ID | §10 落点 | 草案正文 | 判定 |
|---|---|---|---|
| A-01 | 7.1 落点规则、7.3 参考 dry-run、§9 | WD:158-162、WD:207、WD:337 | 落点存在；与 Q-01 同一问题，复现通过 |
| A-02 | 7.3 第 3 项 | 完整命令与逐项钉定（WD:198-203） | 落点存在；复现通过（#12） |
| A-03 | §2、§5、V-WDOC-11 | WD:17 `carrier_prefix` 必填，WD:109-110，WD:130 | 落点存在；见 WDOC6-Q-04（Info） |
| A-04 | §4 截止规则、V-WDOC-19 | WD:97、WD:138 | 落点存在；意见见 §6 E-4 |
| A-05 | 7.3 `--closeout`、§8 | WD:96、WD:197、WD:322（`-L 1000` 与条数 < 1000） | 落点存在；在线列举只能在 S1 实现后验证，参考 dry-run 已如实写“现行工具，无列举” |
| A-06 | 3.5、§5、V-WDOC-3 | WD:55、WD:103 以（PR 号，head 分支名）为键；WD:122 加重用名用例 | 落点存在 |
| A-07 | §8 期限 | WD:324 | 落点存在；见 WDOC6-Q-05（Info） |
| A-08 | V-WDOC-18、§5 registry 行 | WD:112、WD:137 | 落点存在，KOS3118 已登记 |
| A-09 | §10 自我更正 | WD:348 | 落点存在；其中关于本 lane 的更正经本轮复现属实（WDOC6-Q-01） |

A 项的最终关闭以 Architecture lane 自己的判断为准。

## 5. Dry-run

方法：

- 用 `git archive 014fea1d` 导出到 `/dev/shm/kq-wdoc6q/<case>`。
- 记录更新由 `tmp-wdoc6q/bin/s1sim6.py` 依据 WD Rev 6 §7.1 独立写出：
  - phase doc 用 Rev 6 原字节，`revision: 6`；
  - Assignment 改为 `ready`、`phase_execution`、`updated_at` `2026-10-20T10:03:00+08:00`；
  - Resource Ledger 节按 7.1 原文插在 `## Authorization frontier` 之前，脚本先断言 293 B 与 sha；
  - plan-only AUTH 改为 consumed；
  - Decision 与 AUTH 取 WA BEGIN/END 节，按 D 节模板填入占位；
  - WA 原字节放在 `docs/product-decisions/human-seen/2026-10-16-1944-KW002-WA-rev6.md.txt`；
  - 处置用原件；
  - 本 lane 的 Rev 4、Rev 5、H 核对报告用原件；
  - 确认文件、Architecture 报告、Rev 6 报告与 S1 报告用不含围栏的替身。
- 不加现行工具不认识的 `carrier_*` 键。
- `RR` = 三个 records-root；`--as-of 2026-10-20T10:15:00+08:00`。

`--assignment-diff` 在 `/dev/shm/kq-wdoc6q/ad-*` 的一次性本地 clone 中运行：

- 只做本地 scratch 提交（作者为 scratch，`GIT_CONFIG_NOSYSTEM=1`，`HOME` 指向 `/dev/shm`，提交时刻 10:10），从未 push；
- allowlist 由脚本从 WD:208-290 的 JSON 原文解析，没有手工重写；
- 命令为 7.3 第 3 项完整命令：`python3 -B scripts/kos_plan_check.py --assignment-diff KOS-WORKSPACE-002 RR --project-root . --git-dir .git --accept-proposed --as-of <as-of> --step S1 --allowlist tests/fixtures/kos_plan_wdoc_allowlist.json --base 014fea1d… --head <scratch H>`。

`tests/run.sh` 在 `/workspace/kos-ws-002-review/tmp-wdoc6q/rs-*` 下运行。

| # | 用例 | 结果 | 与 Rev 6 钉定 |
|---|---|---|---|
| 1 | S1：phase doc sha / blob | `60efe53a…c5f` / `07a2896a…78fa` | 一致 |
| 2 | S1：scratch-root `kos_validate` | exit 0，`[KOS2006]` | 一致 |
| 3 | S1：`--lifecycle --accept-proposed` | exit 0，KOS3418×3；phase doc 与 plan 为 `bound`；AUTH-WDOC exit 0 | 一致 |
| 4 | S1：`--lifecycle`（不加 accept） | exit 2（KOS3402×3） | 一致 |
| 5 | S1：`--consistency` | exit 0，KOS3418×3 | 一致 |
| 6 | S1：`--closeout`（现行工具，无在线列举） | exit 0，KOS3418×3 | 与参考 dry-run 一致；在线列举部分要等 S1 实现后才能验证 |
| 7 | S1：`bash tests/run.sh`（`rs-s1`） | 386 OK，exit 0 | 一致 |
| 8 | 负：WA 以 `.md` 放在 human-seen | validate exit 0；lifecycle（±accept）、consistency、closeout 都 exit 2（KOS3419） | 见 WDOC6-Q-03 |
| 9 | 自查：WA 以 `.md` 放在 `docs/reviews/`，三个 RR 的检查 | validate、lifecycle、consistency、closeout 与 #2-#6 相同（RR 不含 reviews） | 这正是 Rev 5 误判的来源 |
| 10 | 自查：同上树，`bash tests/run.sh`（`rs-wa-reviews`） | **FAILED (failures=1)**：`test_v_arc_12_known_remainder`，KOS3419/KOS2112，exit 1 | 起草方判断成立 |
| 11 | 对照：WA 以 `.md.txt` 放在 `docs/reviews/`（`rs-wa-reviews-txt`） | 386 OK | 说明决定性的是 `.md` 后缀 |
| 12 | `--assignment-diff` 主用例（`ad-main`） | exit 1；KOS3418×3；KOS3302×1，path `docs/assignments/KOS-WORKSPACE-002.md:## Resource Ledger（proposed L-01 format, not adopted）`，message `section changed, added or removed outside the allowed sections`；无其他诊断 | 一致 |
| 13 | 同上：plan-only AUTH 行 | `status: M`，`rule: PL section 5 AUTH lifecycle transition (field-level)`；标题行计数 1；节 sha `2c0b6ca8175c16f1e76d42f0d4020972a5bc3d86e2a9719b18a65968633c02a2`（293 B） | 一致 |
| 14 | 负：篡改 plan-only AUTH `scope`（allowlist 按 WD） | 另加 KOS3308 `not in the S1 allowlist or W; AUTH lifecycle check: authorization fields ['scope'] changed`，`rule: null` | fail-closed |
| 15 | 对照：plan-only AUTH 放进 allowlist 后篡改 | 输出与 #12 相同，`rule: S1.paths`，篡改漏过 | 证明必须把它排除在 allowlist 之外 |
| 16 | 负：重复的 Resource Ledger 节 | 工具输出与 #12 相同；标题行计数为 2 | 只有机械项能抓到 |
| 17 | 负：节内改 1 处（删“。”） | 工具输出与 #12 相同；节 sha 变为 `161ddef3…` | 只有机械项能抓到 |
| 18 | 负：不加 Resource Ledger 节 | exit 0，无 KOS3302 | 与钉定 exit 1 不符，因此被抓到 |
| 19 | 负：WA 以 `.md` 放在 human-seen 时的 `--assignment-diff` | exit 2，KOS3419 | fail-closed |
| 20 | 负：`scripts/kos_plan_check.py` 越界改动 | 另加 KOS3308 | fail-closed |
| 21 | 负：allowlist `authorization_ref` 改为 PLAN | exit 2，KOS3405（`status 'consumed'`） | fail-closed；按 WD 写入的 `AUTH-KOS-WORKSPACE-002-WDOC` 在 S1 状态下可解析（#12） |
| 22 | 负：phase doc 多 1 字节 | lifecycle exit 2，KOS3306，phase doc 变为 `substantive` | fail-closed |
| 23 | 负：AUTH binding `kind: file` | lifecycle exit 2，KOS3305 | fail-closed |
| 24 | 负：加 `carrier_rules`/`carrier_prefix`（现行工具） | lifecycle 与 consistency exit 2，KOS3403 | 符合 S1 必须同时改 schema 与 evaluator 的前提 |
| 25 | 围栏计数（S1 树，见 WDOC6-Q-02） | `rg -c --include-zero '^```kos-record'`：WA `.md.txt` 为 2；处置、本 lane 的三份原件、确认文件替身、phase doc 都为 0；`find docs -name '*KW002-WA*'` 只有 `.md.txt` | 规则成立；Architecture 报告未读，没有计数，由确认文件的机械核对覆盖 |

围栏计数补充：

- 不加 `--include-zero` 时，`rg -c` 只输出 WA 一行。
- 加了 `--include-zero` 且路径列表中有不存在的文件时，rc=2。

工具的路径匹配（`014fea1d`）：

- `load_records` 用 `rglob("*.md")`；
- `kos_ledger_check` 的遍历要求 `name.endswith(".md")`；
- `kos_validate` 的 include 为 `**/*.md`（fnmatch）。

三者都不扫描 `.md.txt`。

## 6. 对 E-1、E-3、E-4 的意见

E-1、E-3、E-4 的编号原本应在变更清单中，该文件缺失。下面按 WD 正文对应：E-1 是 WD:204 “这一条 KOS3302 的钉定是对 N-4 的扩展”；E-3 是 WD:158-162 的 `.md.txt` 落点；E-4 是 WD:97 的终止项与 WD:324 的期限。

| 项 | 是否合理 | 能否机械核对 | 是否 fail-closed | 与处置及 AUTH 的范围关系 | 对确认文件表的影响 |
|---|---|---|---|---|---|
| E-1（KOS3302 钉定，扩展 N-4） | 合理。现行工具对新增节一律报 KOS3302，并按标题归并重复节（`kos_plan_check.py:584-592`），不允许“零 KOS3302”的期望 | 能：完整命令、诊断列表、标题行计数与节 sha 都是确定字节，均已复现（#12-#18） | 是，但要三者合用：只看工具输出会漏掉 #16、#17；只看机械项会漏掉越界路径（#14、#20）。WA:80 已把三者都列为必要条件 | 超出 N-4 的字面（N-4 没有预见新增节），WD:204 已明写“扩展”；Human 通过绑定 WD Rev 6 sha 的原话接受，范围不越出 AUTH scope 的路径清单 | 无新行；allowlist 的 sha 在 `R` 时写进 PR 描述，不进确认文件表，可以接受 |
| E-3（WA 以 `.md.txt` 落库） | 合理。保留原字节与 sha，不再被任何加载器当作记录。在本 lane 复现的范围内是唯一可行的落点：`docs/` 下任何 `.md` 都会被 V-ARC-12 读到（#10） | 能：sha 不变；后缀可按路径核对；有 WDOC6-Q-02 中的 `find` 与 `rg --include-zero` | 是：一旦误落为 `.md`，所有检查都 exit 2（#8、#10、#19） | 处置 N-4/N-16 要求原字节落库，没有规定后缀；改后缀不改字节，属于落点细化。AUTH scope 已写明“with its file name plus a .txt suffix”（WA:118） | WA 一行的“落库路径”必须写 `.md.txt`，WA:156 已规定；名称列仍为 `2026-10-16-1944-KW002-WA-rev6.md`，sha 为原字节 sha |
| E-4（closeout 终止项与 30 天期限） | 终止项合理，解决了 closeout PR 无法写入自身合并后事实的循环（3.6）。规则只有 4 条，范围紧，W1 载体不是终止项的说明清楚。期限合理，作为人工触发 | 终止项能：数量与位置、`lifecycle`、`head_ref` 比对、之后合并的承载 PR 都可从列举结果判定，V-WDOC-19 (a)-(d) 覆盖。期限能从 S1 `merged_at`、前缀下 PR 列表与 AUTH `expires_at` 复算，但目前没有工具或记录承载（WDOC6-Q-05） | 终止项是：违规报 `extension_schema_invalid` 或 `resource_unregistered`，阻止 `closed`。期限不是：它只触发报告，不阻断任何操作，这对一条报告义务来说可以接受 | 处置 N-1..N-21 中没有终止项与期限，是 Rev 6 新增规则（WD:354 已记录）。新键 `closeout_carrier` 已进入 AUTH scope（WA:118 “carrier_history with the closeout terminal item”）与 V-WDOC-19。没有扩大 W1 或之后的授权 | 无新行；确认原话通过 WD Rev 6 sha 绑定这两条规则。建议 Human 确认时知道这是处置之外的新增（随 A-04、A-07 而来） |

## 7. 关于 `docs/reviews/` 的结论与自查

- **Rev 5 中 WA 实际放在哪里：** Rev 5 的 S1 模拟（`tmp-wdoc5q/bin/s1sim5.py`）把 WA 以 `.md` 放在 human-seen，得到 Q-01 的失败。随后的“修正后”用例 #9、#10 是在 `ad5.py`/`run5.py` 中把 WA `unlink` 之后跑的，**从来没有**把 WA 放进 `docs/reviews/` 运行过。Rev 5 的 `/dev/shm/kq-wdoc5q` 与 `tmp-wdoc5q/out` 在 box 重启后已经丢失，这一判断依据的是幸存的脚本源码。
- **本轮显式复现：** WA 以 `.md` 放在 `docs/reviews/` 时，三个 RR 的检查全部通过（#9），但 `tests/run.sh` 的 V-ARC-12 失败（#10），因为该测试复制整个 `docs/`（`:821`）并以 `--records-root docs` 运行（`:150`）。
- **诚实判定：** 本 lane 在 Rev 5 中的说法是错误的。我把“删除 WA”的结果当成了“移到 `docs/reviews/`”的结果。起草方的不可行判断正确。WD:348 的更正准确，自报为 WDOC6-Q-01。
- **结论：** 不应把含 envelope 的 WA 以 `.md` 放在 `docs/` 下任何位置。`.md.txt` 落 human-seen（Rev 6 方案）可行（#1-#7）。

## 8. 临时目录与副作用

临时目录都保留，没有清理：

- `/workspace/kos-ws-002-review/tmp-wdoc6q/` 下：
  - `main`：`014fea1d` 导出；
  - `bin`：`s1sim6.py`、`run6.py`、`ad6.py`；
  - `out`：各用例 JSON 与 `runsh-s1.txt`、`runsh-wa-reviews.txt`、`runsh-wa-reviews-txt.txt`；
  - `rs-s1`、`rs-wa-reviews`、`rs-wa-reviews-txt`；
  - `tar`：空。
- `/dev/shm/kq-wdoc6q/` 下：
  - `s1`、`neg-*`、`root-*`、`home`、`tmp`；
  - `ad-*`：9 个一次性 clone，各含 1 个本地 scratch 提交，未 push。

副作用：

- 本轮在 `tmp-wdoc6q/` 下删除了一个我自己当轮建错的副本 `rs-neg-wa-reviews`。它是脚本二次重建导致的 S1 树重复，不含 WA 于 reviews。删除违反了“不删临时目录”的要求，在此披露；其结果已由 `rs-wa-reviews` 重做。
- 没有触碰 `/workspace/kw001/kos-agent-kit` 与 `/workspace/kw001/kw002-work`；`/workspace/kos-ws-001-review/repo` 只用作 `git archive` 与本地 clone 的来源。
- 没有安装任何东西，没有修改 git 配置，没有 GitHub 写操作。

已授权：只读审阅、本地 scratch 构建与测试、GitHub 只读 GET。
待授权：Accept PD-KOS-WORKSPACE-002-PHASE-WDOC 与签发 AUTH-KOS-WORKSPACE-002-WDOC（Human 按确认文件逐字确认）；条件 C-1、C-2 的处理。
Blocker：无阻断性问题；变更清单与草案 tar 缺失（C-1），需在确认文件前补齐或说明。
