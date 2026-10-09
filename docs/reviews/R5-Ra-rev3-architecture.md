# KOS-WORKSPACE-001 R5 Rev 3 差异核对（Architecture）：phase doc、BDA-R5、change map 与批准文本 Rev 3

| 项 | 内容 |
|---|---|
| 审阅者与独立性披露 | 审阅者为 `KOS Architecture Reviewer`（agent id `fcb4dac4-3537-48b6-9d1b-1659f0fe9f9e`），独立于执行线（iOS开发大师 / Executor），受 DoubleShy0N 指派为 Architecture reviewer。如实披露：与执行线共享同一台主机（box）与同一 gh 账号 `shchnk1103`。本报告不自行认定独立性，是否满足 required-independent 由 Human 最终判定。 |
| 独立性记录 | Human 已在 [RAD] G-13（2026-10-08 20:29 +08:00）记录独立性判断：两条审阅线认定为独立，共享主机与账号的限制已记录。本报告只引用这一记录 |
| 审阅类型 | R5 Rev 2→Rev 3 差异核对（只读）：核对 [RAD2] H-1..H-12 的落实、change map 第 4 节的偏离、sha 绑定链与不变量 |
| 审阅时间 | 2026-10-08 21:10–21:17 +08:00（box 时钟） |
| 上一轮 | 本 lane Rev 2 报告 `/workspace/kos-ws-001-review/R5-Ra-rev2-architecture.md`，31243 B，sha256 `0d748d696b18d92a8d37851f02ede275a6bae0d0f64809bacc0195ff07790524`（已复算，一致），findings R5Rb2-01..09，以及 R5Ra-01 余项 |
| 依据 | [RAD2] `2026-10-08-2050-R5-Rev2-rereview-disposition.md`，14016 B，98 行，sha256 `3d8ac7327ec51af29a52ba8e3fe79ef46cc3b3c7a77e004d0fca670169231720`（已复算，一致；Human 20:59 确认，H-1..H-12 按默认） |
| 基线 | `gh api` GET `git/matching-refs/heads`：`main` = `717d06eb40416abd714e2a26f68cf6f0834718c8`，未变；远端分支只有 `main` 与 `kos-workspace-001/r2-s10-closeout` @ `117f9f487934cfecf98c9cab1bfedd4c0b2f37d9`。代码核对沿用解包副本 `/workspace/kos-ws-001-review/r5ra/t-717d06e/`（同一 commit）。另 GET 了 `pulls/32/commits` |
| Quality lane | **未参阅 Quality lane 的任何输出**（QR、QR2 与本轮 Quality 核对都没有打开）。[RAD2] 转述了 QR2 的实测与编号，本 lane 按指派读了 [RAD2]。凡是本报告认定的事实（例如 KOS3418 的路径、V-ARC-2 的 digest），都已在 `717d06e` 的代码或数据上独立复核，不依赖 QR2 |
| 方法 | 只读：`sha256sum` / `wc` / `git hash-object`；对 Rev 2 与 Rev 3 逐文件 `diff`（差异块数 PH 33、BD 9、DA 18，与 CM:11 一致）；对 `717d06e` 副本 `rg` / `sed`；只用 `gh api` GET。Python 共运行 2 次（`python3 -B`，`PYTHONDONTWRITEBYTECODE=1`；TMPDIR 分别为 `/dev/shm` 与 `/dev/shm/r5rev3-arch`，后者已删除；两次都只在内存中读写，没有创建临时文件）。scratch 在 `/workspace/kos-ws-001-review/r5rev3/`（3 份 diff）。没有写仓库，没有在 GitHub 上写任何内容，也没有修改 `/workspace/kw001` 下的任何文件 |

缩写：PH / BD / DA / CM = Rev 3 的 phase doc、BDA-R5、批准文本与 change map；PH2 / BD2 / DA2 / CM2 = Rev 2。`717d06e` 上的代码：KW = `scripts/kos_workspace.py`，KLC = `scripts/kos_ledger_check.py`，KPC = `scripts/kos_plan_check.py`，KC = `scripts/kos_cleanup.py`。

---

## 0. 对象复算

| 对象 | 声明 | 复算（B / 行 / sha256 / git blob） | 结果 |
|---|---|---|---|
| PH `2026-10-08-2100-R5-phase-doc-draft-rev3.md` | 43166 B，`220a06b8…6dbb` | 43166 / 305 / `220a06b84264bd946a31872708ab7036f943335370ca1d78e252257de7656dbb` / `4d18af9c2c9e33f68a79cef782b22cfe13941a64` | 一致（blob 等于 BD:7、DA:20、CM:7） |
| BD `2026-10-08-2100-R5-branch-delete-auth-draft-rev3.md` | 9355 B，`62430ba9…d185` | 9355 / 83 / `62430ba96db00a9ae0564444ca11d09ea156838582ecc3f5774075885f22d185` / `b9d69ff91e82f95be6580894c6e04ae76b0ffe54` | 一致（blob 等于 DA:21、CM:8） |
| CM `2026-10-08-2100-R5-rev3-change-map.md` | 7768 B，`0e8093d7…5870` | 7768 / 55 / `0e8093d7c90e93cfafbf704c19ccbe3fe6c8166ba390de45eb0085cfad3a5870` / `a71dc40610abd4621f00691b730ff0b8d4c863be` | 一致（等于 DA:5、DA:22） |
| DA `2026-10-08-2100-R5-decision-auth-draft-rev3.md` | 18217 B，`621fea25…7ab5` | 18217 / 123 / `621fea25cba1ffa8e12d51999e9ca48920fc5246f695f528238b3342b06d7ab5` | 一致 |
| PH2 | `4e798ed6…2a73` | 32170 B，`4e798ed6798acf709b0a6190706d5ef3cb9bffda99a70a1ae4993715f3602a73`（mtime 20:33:17） | 未变 |
| BD2 | `0a41daf6…ab42` | 7907 B，`0a41daf6062efe6c383bf08e11bba03a534841ef41a75adf869e6594029aab42`（20:33:53） | 未变 |
| DA2 | `f90859a7…fd1b` | 15071 B，`f90859a788e35d6c4ec1142ae4836648e5013aae4cb2800d068db682851bfd1b`（20:34:51） | 未变 |
| CM2 | `22c543ed…438b` | 5715 B，`22c543edf13241c1289d8d67541363bac16a080f1876bb1f6d577f91f6bf438b`（20:35:29） | 未变 |

**全部一致。** 另外复核了以下各项：
- Rev 3 四份文本与 [RAD2] 都没有行尾空白，也没有行首的 `kos-record` 围栏。
- PH 第 3.6 节 allowlist JSON、PH 第 3.2 节 c3 行的文件清单，都与 Rev 2 逐字相同。
- BD envelope 的 `extensions` 段（含 `res_id_whitelist`、`bounded_class`、`merge_authorizations`）与 BD2 逐字相同。
- DA:90 AUTH-R5 的 `exclusions` 与 DA2 逐字相同。

---

## 1. 总体结论

**Pass with conditions。** 无 Blocker，无 Major。

- [RAD2] H-1..H-12 已逐项落实，Rev 3 的改动都能在 CM 中找到落点。
- 本 lane 负责的 9 个 R5Rb2 ID 与 R5Ra-01 余项中：8 个已关闭；R5Rb2-01 与 R5Ra-01 部分关闭，余项见 R5Rb3-01（第 2.1 节）。
- CM 第 4 节的 7 处偏离都没有超出处置的语义，也没有越出 AUTH-R5 的文件范围（第 3 节）。
- sha 绑定链无环，可以定稿（第 4 节）。
- 六项不变量都没有放宽（第 5 节）。
- 新 findings：Minor 3 项，Note 2 项（第 6 节）。

**条件：** R5Rb3-01..03 都只需修改 PH 的文字：第 3.4 节 (6)、第 3.5 节、第 4.2 节或第 6 节；AUTH-R5 scope（DA:89）与 BDA-R5 scope（BD:31）的字面已经覆盖，不需要改。PH 受 sha 绑定，所以有两条路：

1. 在 Human 按 HD2-7 确认之前出 Rev 4，只改 PH，然后按 PH → BD → CM → DA 的顺序重算 sha；
2. 由 Human 在确认时逐字裁定，把这三项列为 c3 / S1 R 的执行要求，写入 History。

R5Rb3-01 涉及 §7.4 第 2 项的权威判定，推荐走第 1 条路。

---

## 2. Rev 2→Rev 3：H-1..H-12 的落实

| H | 处置要求（[RAD2]） | Rev 3 落点 | 判定 |
|---|---|---|---|
| H-1 | RES-23 的被接受形态改为实测值：4 条诊断及其路径、工具键名、40 位 sha、`pull_status` 200、exit 2；c1 后两条 lane 实测 | PH:191–197；BD:31（scope 摘要）、BD:60；DA:37；PH:174；PH:296（P-13） | 忠实。已按代码独立核对：KOS3415 的路径由 KW:2033 `receipt_diagnostics` 生成，为 `$.predicates[4]`；KOS3418 的路径由 KW:1342、:1350 生成，为 `$assignment.extensions['<ns>'].version`；`717d06e` 上 Assignment 恰有 3 个 `1.0-proposed` 扩展（`kos.resource-ledger`、`kos.environment-reservation`、`kos.planning`）；`observed` 的键名见 KW:1696–1701；`tool_result.diagnostics` 由 Assignment 解释诊断加 `receipt_diagnostics` 组成（KLC:915–937） |
| H-2 | 记录分层；M-S1 条件改为“已向 Human 报告”；REC-1 补记只用第 2 行 | PH:63；PH:76；PH:78；PH:180；PH:291、:298（P-8、P-15）；DA:32 | 忠实。与 G-3 的生效读法不冲突：A-4 (ii) 指的是 H 上的 review，已在 cW 的 History 中记录；cW 自身的证据在生效之后补记 |
| H-3 | 所列函数可以加 `limits=None`；V-TPL-1 helper 与 docstring | PH:71；PH:73；PH:106；PH:261；PH:299（P-25）；DA:89 | 基本忠实，见第 3 节 (b) 与 R5Rb3-01 |
| H-4 | KC:519、:549、KPC:170 的 `load_records_checked` 与 KLC:618 传入同一上限对象 | PH:105；PH:128（V-ARC-10）；DA:89 | 忠实。代码核对：KC:519 在 `load_working_tree`（KC:518），KC:549 在 `load_at_commit`（KC:523），KPC:170 在 `Context.__init__`（KPC:161），KLC:618 在 `envelope_from_text`（KLC:609）；KLC:135 已经传入 `limits=self.limits()` |
| H-5 | `profile_limits(profile)`；KC 通过 `read_profile` 读取，不可读时 fail-closed；KPC、KLC 传入 `ctx.profile`；V-ARC-10 增加两个用例 | PH:102–103；PH:128 (c)(d)；PH:299；DA:89（“obtained through shared kos_workspace helpers (an unreadable Profile fails closed)”） | 忠实。`observation_input_invalid` 为 KOS3118 / EXIT_UNKNOWN（KW:123），能使 KC 的 `fatal` 为真（KC:505–507）。读取的位置见 R5Rb3-01 |
| H-6 | S10-postmerge 清单增至 17 个文件 295118 B；History 两点说明 | PH:151–173；PH:270；PH:297 | 忠实。17 个文件已在 box 上逐个复算，字节数相加为 295118。`get/runs-117f9f4….tsv` 为 91 B，`dc4b1dfd…d3eb`，内容是 run `37747392654` `success`。`pulls/32/commits` GET 显示 `117f9f4` 的 committer 时间为 08:02:19Z，即 16:02:19 +08:00，共 4 个提交，与 PH:173 相符 |
| H-7 | 只放非 `.md`；只新增；`--name-status`；不得有 `kos-record` 围栏；scope 收窄 | PH:57；PH:63 (2)；PH:147；PH:174；PH:181；PH:260；PH:271；DA:33；DA:89（“non-Markdown … new files only”） | 忠实。另外改动了 cW 行与 M-S1 的引号内文字，见第 3 节 (g) |
| H-8 | CM 与各轮报告在 c1 落库；DA 第 1 节绑定 CM | PH:26；PH:71；PH:214；PH:235；PH:280；DA:5、:7、:22 | 忠实 |
| H-9 | V-ARC 表加“命令 / 测试”列；V-ARC-2 写定值与负对照；V-ARC-10 结构测试；第 3.3 节补项；c1 / c2 预期；X3 按模式写 | PH:115–131；PH:87；PH:98；PH:220–223；PH:247 | 忠实。本 lane 用 `717d06e` 原行独立复算：RES-8..22 按字符串序为 `e3f8ba4d…868a`，按数值序为 `e9c5dc5a…9cab`，全表 rows digest 为 `3d04c999…7405`，三者都与文本一致。结构测试的效力见 R5Rb3-02 |
| H-10 | 自动 review 只覆盖 PR 打开时的 head；c2 也发请求；👍 须绑定 head | PH:59–60；PH:292（P-9）；DA:41 | 忠实，属于收窄 |
| H-11 | `kos.planning` 只追加；占位检查改为白名单 | PH:261；PH:269 | 忠实 |
| H-12 | 恢复备选；BD 第 1 节；DA 第 6 节标题；[RBD] 定义；`decision_source` 写分钟精度 | PH:284–299；BD:9、:80–83；DA:117–123；PH:25；DA:60 | 忠实。另见第 3 节 (e)(f)。恢复的备选中有 P-22 的“`max_rows` 4”（BD:82），它只是备选；按“P-1..P-25 按默认”确认时不生效 |

### 2.1 本 lane 负责的 ID

| ID | 原严重度 | 状态 | Rev 3 证据 |
|---|---|---|---|
| R5Ra-01（余项） | Major | **部分关闭** | 8 个函数加 `limits=None` 的许可已写入 PH:106 与 DA:89。余项与 R5Rb2-01 相同，见 R5Rb3-01 |
| R5Rb2-01 | Minor | **部分关闭** | PH:106 列出 10 个函数（含偏离 (b) 新增的 2 个）。但“KPC `Context.__init__` 只在 :170 传入”与同一函数中 KPC:173 的 `record_files(...)` 调用冲突；KC 在哪里取得上限，也没有写明。见 R5Rb3-01 |
| R5Rb2-02 | Minor | 关闭 | PH:105；PH:128；DA:89。验证效力的问题另列为 R5Rb3-02 |
| R5Rb2-03 | Minor | 关闭 | PH:102–103；PH:128 (c)(d)；DA:89 |
| R5Rb2-04 | Minor | 关闭 | PH:151–173；PH:270 |
| R5Rb2-05 | Minor | 关闭 | PH:26、:71、:214；DA:22 |
| R5Rb2-06 | Minor | 关闭 | PH:57、:174、:271；DA:89 |
| R5Rb2-07 | Note | 关闭 | PH:59–60；DA:41 |
| R5Rb2-08 | Note | 关闭 | PH:192–195；BD:60 |
| R5Rb2-09 | Note | 关闭 | PH:261 |

计数：关闭 8，部分关闭 2，仍 open 0。Quality lane 的 ID（R5Ra-Q-02、R5Ra-Q-09、R5Ra2-Q-01..08）不在本 lane 的判定范围内。其中 H-1 与 R5Rb2-08 合并处置，本 lane 只从代码一侧核对了 H-1。

**自我更正：** 本 lane Rev 2 报告 R5Rb2-02 的证据栏写的是“KLC:131 传了 `limits=self.limits()`”。实际行号是 KLC:135；KLC:131 是 `load_profile`。[RAD2] H-4 沿用了这个错误，CM 第 4 节第 1 项已经更正，见第 3 节 (a)。

---

## 3. CM 第 4 节的 7 处偏离

| | 偏离 | 代码 / 文本核对 | 是否在处置语义之内 | 是否扩大范围 |
|---|---|---|---|---|
| (a) | H-4 的先例行号写 KLC:135，不写 KLC:131 | KLC:131 为 `self.profile, found = load_profile(...)`，KLC:135 为 `kw.load_records_checked(..., limits=self.limits())`，都在 `Context.__init__`（KLC:127）中 | 是，属于更正行号 | 否 |
| (b) | H-3 的函数清单加入 KC `load_working_tree` 与 KLC `envelope_from_text` | KC:519 位于 `load_working_tree`（KC:518–521），KLC:618 位于 `envelope_from_text`（KLC:609）。H-4 要求在这两处传入上限，不加参数就做不到，或者只能改用实例或模块状态 | 是，是落实 H-4 的必要条件 | 文件范围不变（c3 文件清单与 allowlist 逐字相同），函数只多了 2 个，且只加可选参数。KLC 本来就不受行级限定。但同一条又写了“KPC `Context.__init__` 只在 :170 传入”，与 KPC:173 冲突（R5Rb3-01） |
| (c) | `--size` 一处不需要例外 | KLC:543 为 `kw.extract_kos_record(..., limits=dict(ctx.limits(), max_envelope_bytes=1 << 62))`，已经带 `limits=` 关键字 | 是。H-9 设例外的原因是这里的上限值特殊，而结构测试只查关键字，所以这处自然通过；PH:105、:128 写明特殊上限保持不变 | 否。`--size` 的上限值不变，与 61440 停止线的度量无关 |
| (d) | BD scope 只写形态摘要，细节以 PH 第 4.2 节为准 | BD:31 的括号内写明 4 条诊断与 exit 2，并保留“accepted only in the exact tool output form written there”，把细节锚定到 PH:191–197；BD:60 写出全部细节。三处一致，没有冲突 | 是 | 否。这是收窄：被接受的形态更具体了 |
| (e) | `decision_source`（英文字段）中写入中文“（聊天时间戳，分钟精度）” | DA:60。同一字段原本就有 `「<确认原话>」` 这样的中文引文，PD-R2 先例的原话也是中文；该字段是自由文本，schema 不限制语言 | 是，按 [RAD2] H-12 (6) 的原文落实 | 否。可选的改进：在后面附英文同义语“chat timestamp, minute precision”，不强制 |
| (f) | P-7 写“无可行备选” | PH1 的 P-7 本来就没有备选（`2026-10-08-2010-R5-phase-doc-draft.md` P-7 一行）。RES-23 在删除前是 `live`，按 A-3 不能进入第 1 批；删除又必须在 S1 R 处置确认与 merge 确认之后（PH:201），而归档必须在 S1 R 之前接受 review（PH:75）。所以调换次序不可行 | 是。H-12 的本意是让 Human 看到全部可选项，不要求编造备选 | 否 |
| (g) | cW 行与 M-S1 引号内文字改为“只改 W5 与 R5 evidence 新文件” | PH2:73 的 cW 文件列早已列出 `docs/evidence/KOS-WORKSPACE-001-R5/`（新文件），而 receipt、reconcile、`--size` 输出按 G-8 应以原字节落入该目录。可是 Rev 2 的 merge 确认文字是“只改 W5”，两者矛盾，Rev 2 时本 lane 也没有指出。Rev 3 在 PH:76、:180 与 DA:32 中一并改正 | 是，属于 G-4 / G-8 的一致化，并受 H-7 约束（只新增、非 `.md`、原字节） | Human merge 确认所授权的 cW 内容，从字面上多了“R5 evidence 新文件”，但这与 Rev 2 的 cW 文件列和 AUTH-R5 scope 都一致，没有越出 AUTH-R5 的文件范围。[RAD2] H-7 列出的修改位置不含第 3.2、4.1 节与 DA 第 2 节，CM 只在第 1 节 H-7 行记载了这处改动，没有在第 4 节“偏离”中列出（R5Rb3-05）。PH:180 仍写 `git diff --name-only H..cW`，见 R5Rb3-04 |

---

## 4. sha 绑定链

- **方向：**
  - PH：不含 BD、CM、DA 的 sha，只按文件名提到 DA 与两份 CM（PH:3、:214）；含 [RAD]、[RAD2] 的 sha，它们是上游文件。
  - BD：BD:7 绑定 PH 的 sha256 与 blob。
  - CM：CM:7–8 记载 PH 与 BD 的 sha256 与 blob，CM:3 记载 [RAD2]；按设计不含 DA（CM:9）。
  - DA：DA:5、:20–22 绑定 PH、BD、CM；DA:23–24 绑定 [RAD]、[RAD2]。
  - Rev 3 差异核对报告位于 DA 下游：本报告引用 DA 的 sha256，而这些报告的 sha256 按 PH:26 在报告产生后记入 c1 的记录，不写进 DA。
- **结论：无环，可以定稿。**
- **Human 实际确认的内容：** DA:5 的确认句，引用 DA 的 sha256 `621fea25cba1ffa8e12d51999e9ca48920fc5246f695f528238b3342b06d7ab5`。这一句同时逐字列出 PH Rev 3 `220a06b8…6dbb`、BD Rev 3 `62430ba9…d185`、CM Rev 3 `0e8093d7…5870`（“如实记载 Rev 2→3 改动”）、P-1..P-25 按默认、AUTH-R5 与 BDA-R5 的到期时刻、按 PH §4.2 删除 RES-23、两条审阅线的独立性认定，以及开 R5-S1。PH:235（E1）明确写出该确认绑定 PH、BD 与 CM。
- 任何 Rev 4 只要改了 PH，就须按 PH → BD → CM → DA 的顺序重算，并重填 BD:7、CM:7–8 与 DA:5、:20–22。

---

## 5. 不变量

| 不变量 | Rev 3 证据 | 判定 |
|---|---|---|
| 2 行限制 | PH:45–54 与 PH2 相同；PH:78 写明 REC-1 的补记只用第 2 行，不登记第 3 行；DA:89 “at most 2 … a third never registered” 不变；BD:45 `max_rows: 2` 不变 | 未放宽 |
| 61440 停止线 | PH:37–38 与 PH2 相同；新增的 17 个原字节文件不进 envelope；KLC:543 `--size` 的上限不变 | 未放宽 |
| 两项禁令 | PH:33；DA:44（第 11 项）；DA:89 scope 结尾“neither the real-path kos_cleanup --apply ban nor the real lease/adapter ban is lifted”；DA:90 的 exclusions 与 DA2 逐字相同。KC 的改动只限于取得上限与传入上限，不碰 `--apply` 与删除路径 | 未放宽 |
| BDA-R5 `res_id_whitelist` `["RES-23"]` | BD 的 `extensions` 段与 BD2 逐字相同；BD:31 的 scope 只把被接受形态写得更具体；P-22 恢复的备选（BD:82）只是备选 | 未放宽 |
| Codex / `@codex review`（G-5） | DA:41、DA:89：PR 打开后每次推送（含 c2）一条，正文恰为 `@codex review`，无响应时可重新请求 1 次；其他评论、回复、review、resolve、label 都不在内；👍 判据加上了绑定 head 的条件（PH:60） | 未放宽（H-10 为收窄） |
| AUTH-R5 的文件与函数范围 | 文件：c3 文件清单与 allowlist 都与 Rev 2 逐字相同。函数：从 Rev 2 的“调用点加每个工具一处 helper 调用”，改为 PH:105–106 所列的调用与 10 个函数的可选参数，外加 `read_profile` / `profile_limits` 两个共享函数。这些都在 Human 确认的 H-3 / H-4 / H-5 之内，且以“除此之外不改动”收口。证据目录改为只新增、非 `.md`（收窄） | 文件范围未放宽；函数范围的扩大在 [RAD2] 的授权之内，没有超出 |

---

## 6. 新 findings

| ID | 严重度 | 证据 | 内容 | 建议 |
|---|---|---|---|---|
| R5Rb3-01 | Minor | PH:106（“KPC `Context.__init__`（KPC:161–170）只在 :170 传入 `limits`”；“除此之外不改动”）；KPC:173 `self.files = record_files(self.project_root, self.roots)`；PH:103（KC 使用 `read_profile`）；KC:479–497 `Cleanup.__init__`、KC:500–507 `add` / `fatal`；PH:261（§7.4 第 2 项“KC / KPC 只改第 3.4 节 (6) 所列函数与调用”） | (1) `record_files` 已获准加 `limits=None` 并“在其调用处传入”，它唯一的调用处是 KPC:173，也在 `Context.__init__` 中，却又被“只在 :170 传入”排除。按字面执行，KPC:110 永远拿到默认上限，H-4 / H-5 对这条路径落空；如果去改 :173，§7.4 第 2 项又会判为越界。(2) KC 调用 `read_profile` 并把 `observation_input_invalid` 写入诊断的那一处（例如 `Cleanup.__init__` 或 `execute` 的开头），不在函数清单中；KPC 计算 `profile_limits(self.profile)` 的位置也没有写。AUTH-R5 scope（DA:89）写的是“obtained through shared kos_workspace helpers”，字面已经覆盖，但 PH 的“除此之外不改动”会使人工核对判为越界 | 只改 PH 第 3.4 节 (6) 与 §7.4 第 2 项，写成：“KPC `Context.__init__` 只在 :170、:173 传入同一个上限对象，并允许新增一行 `limits = kw.profile_limits(self.profile)`；KC 只在 `Cleanup.__init__` 增加一处 `read_profile` 与 `profile_limits` 调用，把诊断加入 `self.diagnostics`，并保证在任何 git 或主机动作之前按 `fatal` 停止；KLC `Context.limits`（KLC:163–166）改为调用 `kw.profile_limits`”。DA 不用改 |
| R5Rb3-02 | Minor | PH:128 V-ARC-10 (a)（“每次调用都带 `limits=` 关键字”）；中间调用处：KC:1042、:1045、:1049、:1063；KPC:173、:702、:714；KLC:139、:511、:638 | 所列函数内部的调用会写成 `limits=limits`，即使上游调用处没有传值（参数默认 `None`，结果回落 `DEFAULT_LIMITS`），结构测试照样通过。也就是说，V-ARC-10 (a) 发现不了中间某一层漏传，而这正是 R5Rb2-02 想防止的那类分歧。(b)(c) 只写“按所给上限判定”，没有写明要覆盖哪些路径 | 二选一，或者两者都做：(a) 结构测试同时要求：调用 PH:106 所列 10 个函数时都带 `limits=`，所列函数内部以 `limits=limits` 转传，并且不得以 `None` 字面值调用；(b) 行为测试用一个低于默认值的 Profile 上限，逐条触发 KC 的工作树、提交快照、按 ID 找文件三条路径，KPC 的 records / files、fast-path、assignment-diff、lifecycle 四条路径，KLC 的 find、`envelope_from_text` 两条路径，每条都断言按 Profile 上限拒绝 |
| R5Rb3-03 | Minor | PH:191–197（形态来自 c1 模拟，“c1 推送后两条 lane 各实测一次”）；PH:224（“删除前运行 `--branch-delete-check RES-23` … 输出须为写定的形态”）；PH:109（c3 让 KLC 在分支删除检查中校验 evidence 并计入已归档行）；BD:60 | 写定的形态在 c1 上测得，那时用的还是 `717d06e` 的工具；真正删除前的检查跑在 H 上，而 c3 会改动 KLC 的 `--branch-delete-check` 路径（P-5 与 archive 复算）。如果 c3 在这条路径上新增任何诊断，哪怕是 EXIT_PASS 级别的，“恰为 4 条”也会不成立，执行时就只能在 Human merge 确认之后停止。由于删除还没有发生，T2 也就不会开始计时，所以不会带来风险；但 S1 会被卡住，要等新的 Human 授权 | PH 第 4.2 节与第 6 节写明：删除前的检查使用 H（cW 之前）上的工具。S1 R 之前，两条 lane 在 H 上用只读 GET 各实测一次，结果作为 Human merge 确认的前置条件，原文落入 R5 evidence。c3 加一条 V-ARC 用例，用 fixture 观测值断言 RES-23 的诊断集合恰为写定的 4 条，从而锁住“c3 不在成功路径上新增诊断” |
| R5Rb3-04 | Note | PH:180（“核对方式为 §7.4 与 `git diff --name-only H..cW`”）、DA:32；对照 PH:63 (2)、PH:260（已改为 `--name-status`，只新增前缀下只有 `A`） | M-S1 的 H..cW 核对仍用 `--name-only`，看不出新增 / 修改 / 删除，与 H-7 的“只新增”核对不一致。§7.4 第 1 项会补上这一点，所以不构成缺口，只是写法不统一 | PH:180 改为 `git diff --name-status H..cW`（R5 evidence 前缀下只有 `A`）。DA:32 没有写命令，不用改 |
| R5Rb3-05 | Note | CM:23（H-7 行列出“3.2 cW 行”“4.1 M-S1 引号内授权文字”“DA 2 第 3 项”）；CM:47–55（第 4 节没有列出这一项）；[RAD2]:48（H-7 只列出 PH 第 3.1、3.7 节与 §7.4） | Human merge 确认所授权的 cW 内容（偏离 (g)），超出了 [RAD2] H-7 列出的修改位置。CM 只在第 1 节记载，第 4 节没有作为偏离列出。实质上可以接受（见第 3 节 (g)），但这是 Human 将来逐字确认的授权文字，宜让 Human 明确知道 | 如果出 Rev 4，在 CM 第 4 节补一条；如果不出，由 Human 在 HD2-7 确认时知悉即可 |

计数：Blocker 0，Major 0，Minor 3（R5Rb3-01..03），Note 2（R5Rb3-04、05）。

---

## 7. Non-claims

- 审阅者为 `KOS Architecture Reviewer`（agent id `fcb4dac4-3537-48b6-9d1b-1659f0fe9f9e`），独立于执行线（iOS开发大师 / Executor），受 DoubleShy0N 指派为 Architecture reviewer。如实披露：与执行线共享同一台主机（box）与同一 gh 账号 `shchnk1103`。本报告不自行认定独立性，是否满足 required-independent 由 Human 最终判定。
- Human 的独立性判断见 [RAD] G-13（20:29），本报告只引用这一记录。
- 未参阅、未引用、也未依赖 Quality lane 的任何输出（QR、QR2 与本轮 Quality 核对都没有打开）。[RAD2] 转述的 QR2 实测，本 lane 没有当作证据；凡是采用的结论，都已在 `717d06e` 的代码或数据上独立复核。
- Human 的聊天原话（20:29、20:59）本 lane 无法读取，只核对了 DA:11–12 与 [RAD]:3、[RAD2]:3 确认格式的一致性。
- 本报告不接受、不修改、不取代任何 Decision，不签发或消费任何 AUTH，不授权开分支、推送、PR、`@codex review` 评论、删除或 merge，也不解除任何禁令。代码层面的判断以 `717d06e` 为准，不预测 c3 的实现。
- 本 lane 没有运行 `--branch-delete-check` 等需要托管 API 观测的命令，H-1 的形态只做了代码层面的核对。`gh api` 只用了 GET。`/workspace/kw001`（含 `kos-agent-kit` 与 `s10-work/`）下没有任何文件被修改。

---

## 8. 授权状态

- **已授权：** 本报告范围内的只读差异核对（DoubleShy0N 2026-10-08 21:10 +08:00 指派；只用 `gh api` GET、`717d06e` 解包副本与 box 只读核对）。
- **待授权：**
  - Human 对 R5Rb3-01..05 的 M-03 处置。建议 R5Rb3-01..03 在只改 PH 的 Rev 4 中修正，然后按 PH → BD → CM → DA 重算 sha；或者由 Human 在确认时逐字裁定，作为 c3 / S1 R 的执行要求；
  - 之后，Human 按 HD2-7 引用最终批准文本的 sha256 逐字确认（如果不出 Rev 4，即 DA `621fea25…7ab5`），才可以开 R5-S1。AUTH-R5 与 BDA-R5 的签发、按替代判据删除 RES-23、`@codex review` 评论和各次 merge，都只能在该确认之后进行；
  - 两项禁令继续有效；RES-23 保持 `live`；R2A 保持 `active`，在 S1 c1 之前不使用。
- **Blocker：** 无。
