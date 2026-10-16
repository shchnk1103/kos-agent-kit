# KOS-WORKSPACE-002 W0 Rev 1 → Rev 2 差异核对（Quality lane）

- **审阅者与方式：** Grok Bot executor（Quality lane），只读，2026-10-16 15:40–15:49 +08:00。只核对 Rev 1→Rev 2 的 diff，以及处置 M-1..M-21 是否按处置文本落实，不做全量复审。WD、WA 只作参考，只记观察，不做正式审阅。
- **指令：** Human 2026-10-16 15:40 +08:00 派发的 Rev 2 差异核对请求。处置文件已于 15:28 +08:00 确认（M-1..M-21 全部按默认）。
- **基线：** `kos-agent-kit` `main` `bedee83cd65dee5148d6475b5f971de183adf097`。在 `/workspace/kos-ws-001-review/repo` 执行 `git fetch` 之后，`origin/main` 与 `ls-remote refs/heads/main` 都等于该值（15:42 +08:00）。用 `git archive bedee83` 导出到 scratch，所有工具都在导出副本中运行。
- **独立性披露：**
  - 本 lane 与执行线以及 agent `工程师` 共用同一台 box 和同一 gh 账号 `shchnk1103`。
  - 没有读 Architecture lane 的任何报告或 scratch：`W0-Ra-architecture.md` 只计算了 sha256，`w0ra/` 没有打开。
  - 没有触碰 `/workspace/kw001/kos-agent-kit`，也没有触碰 `/workspace/kw001/wbrlg-audit/kos-agent-kit`。
  - 本次没有发起任何 GitHub API 调用。
- 上一轮报告：`W0-Ra-quality.md`（28793 B，`f98ff3984c85cb558d61fd8ed98fa3dd974df7ede3569f994623bf46ec4d43fc`）。

## 输入与 sha 复算

两个 tar 都解压到 scratch，没有原地解压。8 + 8 个成员与 `/workspace/kw001/human-seen/` 下的同名文件逐字节相同（`cmp`）。

| 文件 | 字节 | sha256 | 与给定值 / CM §1 对比 |
|---|---|---|---|
| `KW002-W0-Rev2-drafts.tar` | 81920 | `e4a1509854d31b3cf085cea00106c9eb410437478656d8e708e1766f78b1696c` | 与给定值一致 |
| `KW002-W0-WDOC-drafts.tar`（Rev 1） | 61440 | `944d595cd8e9afc1512aa1035db714e6a8a5f4937219c9adff2ef14381819195` | 未给出期望值；成员与上轮 sha 一致 |
| `2026-10-15-2305-KW002-W0-Ra-disposition.md` | — | `e6f3ce1c9b40a40f18a989f19a0749d2649113f2d664efcb86bfdc238e3b9831` | 与给定值一致 |
| `2026-10-16-1530-KW002-PL-rev2.md` | 5822 | `b046622b98e6305147272ca555fa30ff9db272eab3ce3062d924bc80d9bc51ae` | 与 CM §1 一致；`git hash-object` = `fcb3dc59901d1e714e1f4f7dfbf9d342f3959ff7`，一致 |
| `2026-10-16-1535-KW002-AS-rev2.md` | 11506 | `2b4ee922e920837b71ad7a4582deb31429b4c9772efcd11730d3f474f9a156f0` | 一致 |
| `2026-10-16-1536-KW002-AP-rev2.md` | 3992 | `1ccbc79d6634b767c8e94a8e429e64fbb418d08e524e9730cb063b03efc48741` | 一致 |
| `2026-10-16-1537-KW002-PD-rev2.md` | 5895 | `7abb2c51e0e074dfaefc6e02db689c3c215dafc94e2938242eafb5d4d02e633e` | 一致 |
| `2026-10-16-1538-KW002-AU-rev2.md` | 4640 | `f969a47ae794f6c1664d7a8fd0c4432db96c03106e11753a63b02e23a13562a7` | 一致 |
| `2026-10-16-1545-KW002-CM-rev2.md` | 18850 | `f13815761035e6d08a2cf9a1272d8aa181bf56f1e9873996de779bb93cdf701c` | 与给定值一致 |
| `2026-10-16-1550-KW002-WD-rev2.md`（参考） | 15834 | `7c125dfaaaf70f3c26d1c6401a407e102d2c6c0ef41204f81d4e727e930188a1` | 与 CM §1 一致 |
| `2026-10-16-1551-KW002-WA-rev2.md`（参考） | 7102 | `70d67666e5a6bb8847ac0c1586813eee35d845cf0a6e397ff48b5462fdafa7c4` | 与 CM §1 一致 |
| `W0-Ra-architecture.md`（只计算 sha） | 29547 | `496c2819f6f27a4e3aec8214bf93aa39d8bfbb1152cc9055e9f36c7d46e09671` | 与处置 :12 一致 |

- **简写 sha：** 用脚本扫描 8 份 Rev 2 文件与处置文件中的全部 40/64 位十六进制串和 `前缀…后缀` 简写，逐一对照真实文件的 sha256 与 git blob。全部能对上，没有无主或不一致的值。其中包括 `ea9c3458…1730`、`a53bb0cf…5244`、`e6f3ce1c…9831`、`f98ff398…43fc`、`496c2819…e09671`，以及 Rev 1 落库 plan 的 `44094a8e…d070` / `f7ae3f71…a5eb`。
- **格式：** 8 份 Rev 2 文件都没有行尾空格、没有 Tab、没有 CR，结尾恰好一个换行。

## 结论

**Pass with conditions**

- M-1..M-21 全部按处置落实，W0-Q-01..12 与 Info-1..3 全部关闭。
- diff 中的每个 hunk 都能对应到某个 M 项，或属于编辑性随改；没有越出处置范围的实质改动。
- 4 份记录与 plan 的验证器、工具结果和 CM §7 的“期望（= 实测）”逐项相同。
- sha 依赖图无环。
- 新发现只有 Low 4 项、Info 5 项。其中 2 项转为流程性条件，都不需要出 Rev 3。
- 无 Blocker。

## 逐 M 落实情况

| M | 处置要求（摘要） | Rev 2 落点 | 状态 |
|---|---|---|---|
| M-1 | PD 新设 `PW0-M1`；AP/PD 的 outcome、AS non-claims、AS Authority、AU 都引用它；AU 保留 `merge`/`remote_branch_delete` 排除 | PD:17、PD:38-53；AP:17、AP:28；AS:51、AS:64、AS:106；AU:45 | 已落实 |
| M-2 | :222 后半句一次性例外，前半句不变，不构成先例；CM:62 更正 | PD:17、PD:42；CM:50（`KOS-WORKSPACE-001.md:146/:595/:851` 在 `bedee83` 上核实，确实是 `--delete-branch` 或合并时删除）；CM:106 第 (4) 项；AS:116 | 已落实 |
| M-3 | 前置条件 1–8、Codex、本地分支在 clone 外处理 | PD:46-53（处置中第 6 项“:222”移到 PD:42 单列，第 8 项“记录合法”成为 PD 第 6 项，内容齐全）；CM:69 | 已落实（见 W0R2-Q-01） |
| M-4 | 记录写成落库形态；CM §1 sha 表；只允许 4 种占位替换；`diff -U0`；对 `H` 只读核对；报告与处置原字节落库 | CM:16-24、CM:54-65、CM:35-40；PD:50 | 已落实（CF 的问题见 W0R2-Q-03） |
| M-5 | Status 只写最终值 | AP:27、PD:27、AU:36；scratch-root 实测只剩 `[KOS2006]` | 已落实 |
| M-6 | `plan_git_blob` 及各处实值 | AS:31-32、PD:16、AU:17；`kos_plan_check` exit 0 | 已落实 |
| M-7 | PL 全部字节就是落库字节；列出字节数、sha 与 blob；Rev 1 值作废 | PL 第 1 行不再有注释；CM:24（5822 B / sha / blob 均已复算） | 已落实 |
| M-8 | PL 的验证栏与 CM §7 的可运行检查 | PL:16；CM:77-94 | 已落实；3 处偏差判为可接受（见“重点 1”） |
| M-9 | AS non-claims 与 CM §3 写明 KOS3113 | AS:51；CM:49 | 已落实 |
| M-10 | Q3 (d) 恢复审计草案 :263 的 4 类 | AS:84；PD:36；WD §3.7 | 已落实 |
| M-11 | PL 的 W-DOC 行与 Expected resources；WD §3.2、§3.5 T0、§7 S1 同步 | PL:17、PL:35；WD 第 2、3、7 个 hunk | 已落实 |
| M-12 | 22:41 原话进入 AS Authority、AP/PD `decision_source`；CM §6 标明已处置 | AS:62；AP:15；PD:15；CM:9、CM:73 | 已落实（原话逐字一致） |
| M-13 | 合并后事实的载体为 W-DOC S1，兜底为例外名单第 1 或第 2 类 | CM:51；PL:16；AS:53；AU:47 | 已落实 |
| M-14 | 查询加 `--base main`，断言恰好 1 条，列出权威字段；不自行恢复 | CM:48；PD:53 | 已落实 |
| M-15 | 新建 clone、工程师 bot 的 id、不建 worktree、不安装工具、GitHub 写入白名单、起草路径、WD/WA 的性质 | AS:18、AS:73；AU:20、AU:43-44；CM:52；WD:3；WA:3 | 已落实 |
| M-16 | W4、W5、W6 的 Entry 与授权 | PL:21-23（第七节起于 :299，在 `bedee83` 上核实） | 已落实 |
| M-17 | exclusions 加 6 个 token；不加 `resource_ledger_adoption`；scope 文本改写“W0 不建台账” | AU:21 加了 6 个 token，验证器无诊断；“W0 不建台账”写在 AU:45 的 prose，没有写进 envelope 的 `scope` | 已落实（形式偏差见 W0R2-Q-04） |
| M-18 | CM 改为 `:19-20` 并引全文；审计草案 :248 的勘误只记在 CM | CM:51（引文与 `bedee83` 的 :19-20 一致）；CM:42 | 已落实 |
| M-19 | AP 不再引用 spec 章节号 | AP:45、AP:48 | 已落实（处置写“审计草案注明”，但审计草案按原字节落库，不能改；改为由 AP:48 注明，合理） |
| M-20 | WD/WA：同步 M-10 与 M-11；W0Ra-12 谓词替代；W0Ra-13 的 evaluator、parity 与报告后 head 规则 | WD §3.4、§5、V-WDOC-11、§7；WA 的 WD-3。WD 引用的 `kos_workspace.py:618/:660-670/:733-746/:1718-1728`、`tests/test_kos_workspace_schemas.py:136` 都在 `bedee83` 上核实 | 已落实（只作参考） |
| M-21 | CM 增加独立性认定 | CM:74；AS:76 | 已落实 |

## hunk 与 M 项的对应（`diff -U3` 实测）

- **hunk 数与 CM 附录完全一致：** PL 1、AS 7、AP 4、PD 3、AU 3、CM 1、WD 8、WA 4。
- 逐 hunk 核对之后，所有改动都对应到 M 项或编辑性随改。附录没有写明 M 项、需要说明的改动如下：
  - **PL:3 头部引用 CM 文件名：** 编辑性改动，为 PL:16 的“CM §7”“CM §3.4”提供指向（另见 W0R2-Q-05）。
  - **PL:9 “每份 merge 授权……以‘Decision ID + 条款 ID’的形式可解析”：** 附录归入 M-1。处置文本只对 PW0-M1 提出要求，这里扩展成了 plan 级规则。它与 M-20 的 (iv)“`merge_authorization_ref` 解析为 accepted 条款”一致，判为在处置意图之内（Info，W0R2-Q-06）。
  - **PL:39 Revision log 的说明（“第 1 轮草案未获批准，不计入 revision”）：** 支撑 `plan_revision: 1`，编辑性改动（见“重点 5”）。
  - **AS:63 新增 15:28 方向输入，AS:121-122 的 Related records：** 编辑性改动，是 M-12 与 M-4 的自然延伸。
  - **PD 标题改动：** 对应 M-1。
  - **WD 标题由 Rev 0 改为 Rev 1、§4“定稿”：** 对应 M-11。
- **没有发现无法对应的实质改动。**

## 重点 1：M-8 的三处偏差（已在 scratch 中复现）

**方法：**
- 把 4 份 §1 记录按 CM §4 代入占位：`<确认后写入时刻>` = `2026-10-16T16:00:00+08:00`，`<确认时刻>` = `2026-10-16T15:59:00+08:00`，`<…>` = CM sha，`<确认原话>` = CM:106 的模板（填入 CM sha，QD、AD 用测试值）。
- 再把这些文件与 PL、审计草案、CM、处置文件放进 `bedee83` 导出副本的落库路径。
- `--as-of 2026-10-16T16:30:00+08:00`；`python3 -B`、`PYTHONDONTWRITEBYTECODE=1`、`TMPDIR=/dev/shm/kq-r2q`。
- 模板原话不含 `"` 和 `\`，可以安全放进 JSON 字符串。

| 检查 | 处置期望 | 实测 | 判定 |
|---|---|---|---|
| (a) `kos_ledger_check --consistency` / `--closeout` | exit 1，KOS3113 | 两者都 exit 1，诊断为 KOS3418 ×2 加 KOS3113 | **可接受。** KOS3418 `proposed_version_non_authoritative` 是 info token（`ops/contract-registry.md:136`，退出 0），由两个 `1.0-proposed` 扩展在 `--accept-proposed` 下产生，不改变退出码。CM:85 的写法比处置更精确，并补上了 `--closeout` |
| (b) PL 改 1 字节（第一个 `Rev 1` 改为 `Rev 2`） | binding 不再是 `bound`，exit ≠ 0 | exit 2；诊断 KOS3418、KOS3306 `revision_treated_substantive`（registry :112，退出 2）、KOS3418；`classification: substantive` | **可接受，且属于处置期望的具体化。** `substantive` 不是 `bound`，exit 2 ≠ 0。实际 sha `f983fa0f…91a8` 与绑定值不同 |
| (c) `tests/run.sh` 必须在 `/workspace` 运行 | 386 OK | `/workspace` 下的落库副本：386 个测试，OK，exit 0，0 个 `.pyc`。`/dev/shm` 挂载选项含 `noexec`：在其中 `chmod +x` 一个文件后，`os.access(X_OK)` 返回 `False`。CM 点名的 3 个测试正是断言 `X_OK` 的用例（`tests/test_kos_cleanup.py:872-874`，`tests/test_kos_lease.py:729`、:760、:1050、:1065） | **可接受。** 按本轮 HARD LIMITS，测试不在 `/dev/shm` 运行，所以“在 `/dev/shm` 失败 3 个”这一点是用挂载选项与断言位置间接复现的。结论是这 3 个失败只取决于运行位置，与 002 的文件无关；在 `/workspace` 运行时全部通过 |

**CM §7 其余各行（全部与“期望（= 实测）”一致）：**

| # | 实测 |
|---|---|
| 1 scratch-root（templates 加 001 全部记录加 002 的 4 份） | exit 0，`structural_result: pass`，诊断恰好 `[KOS2006]` |
| 1′ 去掉 001 的记录（参考） | `[KOS2006, KOS2401, KOS2401]`（引用的 001 不在 root 中，预期） |
| 1″ 占位不填（参考） | `[KOS2006, KOS2217 ×4, KOS2291]` |
| 2 `kos_plan_check --lifecycle … --accept-proposed` | exit 0，KOS3418 ×2，`plan_approval.approved: true`，binding `classification: bound`（`actual_sha256` `b046622b…51ae`，`actual_git_blob` `fcb3dc59…f3959ff7`），AUTH 链 `exit_code: 0` |
| 2 不加 `--accept-proposed` | exit 2，KOS3402 ×2 |
| 5a `issuer_role` 改为 `Product Lead` | `[KOS2006, KOS2437]`，exit 0 |
| 5b `expires_at` 改为 `2026-10-16T00:00:00+08:00` | `[KOS2006, KOS2293, KOS2296]`，exit 0 |
| 5d 删去 `plan_git_blob` | exit 2，KOS3403 |
| 5e AP 的 Status 改为 `proposed` | `[KOS2006, KOS2243]` |
| 6 落库变换 | 代入之后，只有含占位的行改变（AS 第 12、64、116 行；AP 第 10、15 行；PD 第 10、15、58 行；AU 第 10、24 行），行数不变 |

## 重点 2：CF 方案与 sha 依赖图（CM §8）

**扫描结果：** 用脚本扫描每份文件中出现的完整 sha、简写 sha 与 blob，得到“X 内含 Y 的 sha”边（落库记录一行按 CM §4、§8 推出）：

| 文件 X | 内含哪些文件的 sha（Y） |
|---|---|
| 审计草案、Rev 1 各文件 | — |
| QR、AR（W0 报告） | Rev 1 各文件、审计草案 |
| 处置文件 | QR、AR，以及 Rev 1 plan 的落库值 |
| PL | 审计草案（简写）、处置文件（简写）。对 CM **只引用文件名，没有 sha** |
| AS（§1 形态） | 审计草案、处置文件、PL（sha 与 blob） |
| AP（§1 形态） | 审计草案 |
| PD（§1 形态） | PL（sha 与 blob） |
| AU（§1 形态） | 审计草案、PL |
| WD、WA | 无 |
| CM | 审计草案、Rev 1 CM（简写）、处置文件、PL、AS、AP、PD、AU、WD、WA、QR、AR、Rev 1 plan（作废值） |
| QD、AD（本报告与 Architecture 报告） | CM 及其上游 |
| CF | CM、QR、AR、处置文件、QD、AD |
| 落库的 AS、AP、PD | 经 `<确认原话>` 带入 CF 原话中的全部 sha，经 `<…>` 带入 CM sha |
| 落库的 AU | 只有 PL 与审计草案（没有原话占位） |

**拓扑序：** 审计草案 → Rev 1 → QR/AR → 处置文件 → PL → AS/AP/PD/AU（§1 形态）与 WD/WA → CM → QD/AD → CF → 落库记录。

- 每条边都从后到前指向，**没有环**。任何文件都不含自身的 sha（脚本检查结果 `SELF` = 0）。
- 落库记录不被任何文件按 sha 引用。CM §1 绑定的是代入占位之前的字节，两者之间靠 §4 的机械变换连接，因此也不会形成回边。
- **判定：** CF 方案避免了 sha 循环，CM:103 的单向链描述准确。
- **需要注意（不构成环）：** PL:3 按文件名引用 CM（W0R2-Q-05）。

## 重点 3：两处超出处置文字的增补

- **CF 及其落库项（CM:38、CM:98-104）：**
  - 处置 §3 第 2 项要求确认原话“直接列出……两份 Rev 2 差异核对报告的 sha”，但这两份报告审阅的正是 CM 的字节。如果把原话定稿在 CM 中，就必然形成循环。
  - CF 是满足这一要求、又不产生循环的最小机制，所以**在处置意图之内**，是必要的实现形式。CF 原字节落库，也是“Human 看过的原字节落库”这一既有做法的延续。
  - 遗留问题：CF“不另行审阅”，文件名未定（`HHMM`），也没有任何记录按路径引用它。建议用一项机械核对代替审阅（W0R2-Q-03，转为条件 1）。
- **WD 的 V-WDOC-12：**
  - 它断言“未登记的工作 PR head 合并时删除，`--consistency` 不要求该行；`--reconcile --discover-prefix` 只在合并后仍存在时报 `unregistered`”。这一断言直接来自 M-11 对 WD §3.5 T0 的修改，以及 M-20 / W0Ra-13“V-WDOC 断言 schema 与 evaluator”的方向。
  - `unregistered` 是现有的 drift 值（`scripts/kos_ledger_check.py:374`、:386）。
  - 判定：**在处置意图之内**，不扩大任何授权。WD 只作参考，正式审阅留到 W-DOC。

## 重点 4：占位种类（脚本枚举 `<…>` 形式的标记）

| 文件 | 占位：出现次数（行号） |
|---|---|
| PL | 无 |
| AS | `<确认后写入时刻>`：1（12）；`<确认时刻>`：2（64、116）；`<确认原话>`：1（64）；`<…>`：1（64） |
| AP | `<确认后写入时刻>`：1（10）；`<确认时刻>`：1（15）；`<确认原话>`：1（15）；`<…>`：1（15） |
| PD | `<确认后写入时刻>`：1（10）；`<确认时刻>`：2（15、58）；`<确认原话>`：1（15）；`<…>`：1（15）；**另有 `<N>`：3（47、52、53）** |
| AU | `<确认后写入时刻>`：1（10）；`<确认时刻>`：1（24） |

- **判定：** 需要在确认时填写的占位确实只有 4 种，分布与 CM §4 的“出现在”一列完全一致。
- PD 中的 `<N>` 是命令文本里的变量（PR 号在合并之前未知，而记录按规定不写 PR 号）。它不在 CM §4 的替换清单中，必须原样落库，否则 §4 的机械核对会失败。CM §4 没有明说这一点（W0R2-Q-02，转为条件 2）。`H` 同样是变量，但它不是 `<…>` 形式。
- 参考文件（CM、WD、WA）中的 `<root>`、`<o>`、`<phase doc sha256>` 等不在 §1 绑定范围内，不计入。

## 重点 5：`plan_revision` 保持 1

- **文本一致：** PL:1 写 “Rev 1”，PL:39 说明“第 1 轮草案未获批准，不计入 revision”；AS:30 写 `"plan_revision": 1`；PD:16 写 “Plan Rev 1”；AU:20 写 “plan Rev 1”；CM:106 第 (1) 项写 “plan Rev 1 sha256 `b046622b…51ae`”。plan 字节的 sha 与 blob 在 AS、PD、AU、CM 四处完全相同。Rev 1 草案从未被接受，所以不存在需要取代的已批准 revision，保持 1 是正确的。
- **工具接受：** `kos_plan_check --lifecycle` 实测 exit 0，binding `bound`。
- **补充观察（Info，W0R2-Q-08）：** 把 AS 的 `plan_revision` 改成 2 之后，工具仍然 exit 0、`bound`。可见工具只核对 digest，不核对 revision 编号，`plan_revision` 的一致性只能靠文本核对来保证。

## 上一轮 W0-Q-01..12 与 Info-1..3 的关闭情况

| 上轮 ID | 对应 M | 状态 |
|---|---|---|
| W0-Q-01 High | M-1 | 已关闭（PD:17、PD:38-53；AP:17；AS:51） |
| W0-Q-02 Medium | M-2 | 已关闭（PD:42；CM:50；CM:106 第 (4) 项） |
| W0-Q-03 High | M-4、M-7 | 已关闭（CM §1 sha 表、§4、§8；plan 的两个 sha 已统一为同一份落库字节） |
| W0-Q-04 High | M-6 | 已关闭（`kos_plan_check` exit 0） |
| W0-Q-05 Medium | M-5 | 已关闭（诊断恰好 `[KOS2006]`） |
| W0-Q-06 Medium | M-10 | 已关闭 |
| W0-Q-07 Medium | M-11 | 已关闭 |
| W0-Q-08 Low | M-12 | 已关闭 |
| W0-Q-09 Medium | M-8 | 已关闭（CM §7 可运行，逐项复现） |
| W0-Q-10 Low | M-9 | 已关闭 |
| W0-Q-11 Low | M-18 | 已关闭 |
| W0-Q-12 Low | M-17 | 已关闭（token 齐全；“W0 不建台账”的位置见 W0R2-Q-04） |
| Info-1 | M-19 | 已关闭 |
| Info-2 | M-14 | 已关闭 |
| Info-3 | M-15 | 已关闭 |

## findings

### W0R2-Q-01（Low）`PW0-M1` 中 `H` 的定义没有处理“打开之后又有提交”的情形

- **证据：** PD:46 写“本 PR 打开时记下 head sha `H`……合并时 head 必须仍为 `H`”；PD:48 写“打开之后若有任何提交，执行者对每个新 head……发一次 `@codex review`”；PD:50 写“`H` 之后没有新提交”。处置 M-3 第 1、3、5 项的结构相同。
- **问题：** 照字面执行，打开之后的任何提交都会让第 1 项无法满足，结果是停止（fail-closed，不会产生危险）。这样第 3 项为新 head 设计的流程实际上不会被用到，两处的意图不一致。
- **建议：** 在 PR 描述中写明一种解释，并由 Human 认可：要么 (i) `H` 指“最终被核对的 head”，每个新提交都使 `H` 重新取值，并重做第 2、3、5、6 项和一次 lane / Human 核对；要么 (ii) 打开之后的任何提交都直接停止、交 Human。不需要出 Rev 3。如果出 Rev 3，就把这一解释写进 PD。
- **基线：** PD `7abb2c51…e633e`；`main` `bedee83`。

### W0R2-Q-02（Low）PD 中的变量 `<N>` 不在 CM §4 的清单里，容易被误填

- **证据：** PD:47、PD:52、PD:53 的 `<N>`；CM:56-63 只列了 4 种占位，CM:65 写“PL 没有占位……只出现含占位的行”。
- **问题：** 执行者可能在落库时把 `<N>` 填成真实的 PR 号，这样会违反“记录不写 PR 号”（CM:48），也会让 §4 的 sha 机械核对失败。
- **建议：** 在 CF 或 PR 描述中写明：“`<N>` 与 `H` 是命令文本中的变量，落库时原样保留，不替换”。§4 的核对脚本把 `<N>` 当作普通字节处理。不需要出 Rev 3。
- **基线：** PD `7abb2c51…e633e`、CM `f1381576…701c`。

### W0R2-Q-03（Low）CF 没有审阅，文件名未定，也没有记录按路径引用它

- **证据：** CM:101 写“CF 不另行审阅，它的每个值都可以对文件机械复算”；CM:38 的 `<CF 文件名>`；AS:116 只泛称“确认文件”；AS:120-122 的 Related records 与 AP、PD 的 `decision_source` 写的是“confirmed text … CM-rev2.md”。
- **问题：** Human 实际逐字确认的是 CF 中的原话。原话通过 CM 的 sha 和全部报告的 sha 把整条链绑住，这一点没有问题。但 CF 的其余内容和文件名都没有约束，也没有一条可复算的检查。
- **建议：** CF 交付时附一条机械核对，作为条件 1：
  - CF 的原话等于 CM:106 的模板，并且只替换了 `<CM sha256>`、`<QD sha256>`、`<AD sha256>` 3 处；
  - 这 3 个值分别等于 CM 以及两份差异核对报告的实际 sha256；
  - CF 的 sha 表逐项可以复算；
  - CF 的文件名在 CF 内部写明，PR 描述列出它的 sha。
  - 记录中“confirmed text”的写法可以保持不变：原话中已经带有 CM 的 sha。
- **基线：** CM `f1381576…701c`、AS `2b4ee922…56f0`。

### W0R2-Q-04（Low）M-17 的“W0 不建台账”写在 AU 的 prose，没有写进 envelope 的 `scope`

- **证据：** AU:20 的 `scope` 字段中没有这一句；AU:45 的 prose 末尾写“W0 不建台账（`kos.resource-ledger` 不加入 Assignment）”。处置 M-17 的原文是“scope 文本改写‘W0 不建台账’”。
- **判定：** 处置的意图（不加未登记的 token，改用文字表达）已经达到。prose 与 AS:51、CM:49 互相一致，Assignment 本身也确实没有台账扩展。差别只在位置，可以接受，不作为条件。
- **建议：** 如果出 Rev 3，就把这一句移进 `scope`。
- **基线：** AU `f969a47a…62a7`。

### Info

- **W0R2-Q-05：** PL:3 按文件名引用 CM。不构成环，但只要 CM 出 Rev 3、文件名改变，PL 的字节、sha 与 blob 就会连带改变，AS、PD、AU 的实值也要随之改。
- **W0R2-Q-06：** PL:9 的“Decision ID + 条款 ID 可解析”是处置文字之外的 plan 级规则，判为在 M-1、M-20 的意图之内。它会约束 W-DOC 及以后的每一份 merge 授权，确认时请知悉。
- **W0R2-Q-07：** M-8 的三处偏差判为可接受，理由见“重点 1”。
- **W0R2-Q-08：** 工具不核对 `plan_revision` 的编号（改为 2 之后仍然 exit 0），一致性只能依靠文本核对。
- **W0R2-Q-09：** 以下几项本 lane 没有独立复核：
  - CM:10 所记 15:28 原话的逐字性：本 lane 看不到会话；
  - “`gh pr merge -d` 会强制删除本地分支”（PD:52、CM:69）：来自 AR / Executor，不在本 lane 的只读权限内；
  - CM:39-40 对 4 份报告“审阅的输入”只作文字描述；各报告自身都带有输入 sha 表，可以接受。

## 条件

1. CF 交付时附上 W0R2-Q-03 的机械核对结果，由 Human 或一条 lane 复算一致之后，Human 再逐字确认。
2. PR 描述中写明 `<N>` 与 `H` 是不替换的变量（W0R2-Q-02），并写明 `H` 的解释（W0R2-Q-01，二选一，由 Human 认可）。
3. 以上两项都不改动 CM §1 中的任何文件，因此不需要出 Rev 3。W0R2-Q-04..09 可以留到 Rev 3（如果有）或 W-DOC 时处理。

## 副作用

- 在 `/workspace/kos-ws-001-review/repo` 执行了 `git fetch -q origin`、`git rev-parse` 与 `git ls-remote origin refs/heads/main`（约 15:42 +08:00），并执行 `git archive bedee83`（输出到 scratch）。该 clone 的 HEAD 与工作树没有改动。
- 本轮没有调用 GitHub API，也没有运行 `gh`。没有提交、推送、PR、评论、merge 或删除；没有接受任何 Decision，没有签发或消费任何 AUTH。
- **读取：** 两个 tar（只用 `tar -t` 与解压到 scratch）、`/workspace/kw001/human-seen/` 下的处置文件与 16 份草案、上一轮 `W0-Ra-quality.md`。`W0-Ra-architecture.md` 只计算了 sha256。
- **写入：**
  - 新建本报告 `/workspace/kos-ws-002-review/W0-Rev2-diffcheck-quality.md`。
  - scratch：`/workspace/kos-ws-002-review/tmp-r2q/`（解压内容、`bedee83` 导出、scratch roots、落库模拟副本、脚本、输出）与 `/dev/shm/kq-r2q/`（`TMPDIR`，含一个用于 `X_OK` 探测的空文件）。两者在交付前都已删除。
- 所有 Python 都以 `python3 -B` 加 `PYTHONDONTWRITEBYTECODE=1` 运行。`tests/run.sh` 在 `/workspace` 下的 scratch 副本中运行，结束后 `.pyc` 数为 0。没有安装任何东西，没有设置全局 `GIT_DIR`，没有建 scratch git 仓库，没有删除他人的文件。

## 收尾

- **已授权：** 本次只读差异核对已完成。
- **待授权：**
  - Architecture lane 的差异核对；
  - Executor 按 CM §8 制作 CF，并附条件 1 的核对结果；
  - Human 逐字确认 CF 原话；
  - 之后工程师 bot 才按 M-15 新建 clone、执行立项 PR，并按 `PW0-M1` 合并。
- **Blocker：** 无。
