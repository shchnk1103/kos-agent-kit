# KOS-WORKSPACE-002 W0 Rev 2 → Rev 3 快速差异核对（Quality lane）

- **审阅者与方式：** Grok Bot executor（Quality lane），只读，2026-10-16 16:06–16:12 +08:00。
- **范围：** 只核对 Rev 2→Rev 3 的 diff，以及下列各项是否落实：W0R2-Q-01、-02、-03、-05；W0Rb-01、-02、-03、-06；Human 15:56 的裁定。WD、WA 只作参考。
- **基线：** `kos-agent-kit` `main` `bedee83cd65dee5148d6475b5f971de183adf097`。在 `/workspace/kos-ws-001-review/repo` 执行 `git fetch` 之后，`origin/main` 与 `ls-remote refs/heads/main` 都等于该值（16:08 +08:00）。用 `git archive bedee83` 导出到 scratch。
- **独立性披露：**
  - 本 lane 与执行线、agent `工程师` 共用同一台 box 和同一 gh 账号 `shchnk1103`。
  - 没有读 Architecture lane 的任何报告或 scratch：`W0-Ra-architecture.md` 与 `W0-Rev2-diffcheck-architecture.md` 只计算了 sha256，`w0ra/`、`w0rev2/` 没有打开。
  - **W0Rb-01、-02、-03、-06 是 Architecture 的发现。本报告只依据 CM Rev 3 的 change map、各草案正文，以及 human-seen 下的文件来判断它们是否落实，没有读 Architecture 报告本身。** human-seen 下没有 Rev 2 差异核对的处置文件。
- 上一轮报告：`W0-Rev2-diffcheck-quality.md`（25624 B，`b879f5ffbd44810c7df2cdd48b178f2bd94cd5120699d98f21f0a3b8b9b9a877`）。

## 输入与 sha 复算

- **tar 与 human-seen：** 两个 tar 都只解压到 scratch。成员（Rev 2 共 8 个、Rev 3 共 8 个）与 `/workspace/kw001/human-seen/` 下的同名文件逐字节相同（`cmp`）。

| 文件 | 字节 | sha256 | 对比 |
|---|---|---|---|
| `KW002-W0-Rev3-drafts.tar` | — | `97520f7da0b53a0b38d97c8f15f064fbb3bc7e62caad6da577d976fceb2fa676` | 与给定值一致 |
| `KW002-W0-Rev2-drafts.tar` | — | `e4a1509854d31b3cf085cea00106c9eb410437478656d8e708e1766f78b1696c` | 与给定值一致 |
| `2026-10-16-1600-KW002-PL-rev3.md` | 5893 | `1958fbae281fde9bbf5e888f4456ee6a93a25c2d823aee90a042f6e9c9380ff0` | 与 CM §1 一致；blob `d9d1f6cfbd96c172018633855a2dfad79fdb976d` 一致 |
| `2026-10-16-1605-KW002-AS-rev3.md` | 12201 | `5797dd4ee71c3d9544c5c5f637984d63fadfa1fea071dac3420061b0e4beda15` | 一致 |
| `2026-10-16-1606-KW002-AP-rev3.md` | 3992 | `1c0a9d2b78d9e18b50fa15918fbb8f92c929feeb200fdf2f2f64f8ed406f6bba` | 一致 |
| `2026-10-16-1607-KW002-PD-rev3.md` | 7113 | `9e9686ccb13f08a09fe35629a8e37236d93970405f6d1dfc4330384e7edb98cd` | 一致 |
| `2026-10-16-1608-KW002-AU-rev3.md` | 4724 | `0df3aec794b65642dd617aac46bcd14bb23b38b507e9226edb25517cce640e4c` | 一致 |
| `2026-10-16-1615-KW002-CM-rev3.md` | 20477 | `dfbcba14f3c59db9bbb4ff54b00f815ed1d77ce486588416a23e4ebf13180112` | 与给定值一致 |
| `2026-10-16-1620-KW002-WD-rev3.md`（参考） | 16914 | `170496b8a54a4325950b58fb46e747c8d4f81c4683251b507d91c0612aa43172` | 与 CM §1 一致 |
| `2026-10-16-1621-KW002-WA-rev3.md`（参考） | 7185 | `ced27ca9560ec403df7a8aa70cb379dae85c81ca2e93f447d1702e4da03df372` | 与 CM §1 一致 |
| `W0-Rev2-diffcheck-architecture.md`（只计算 sha） | 30525 | `4780eedf95658662e851e8a6a0599fff65eb5b2fec3989536aa2dd378a02ebea` | 与 CM:11、CM:121 一致 |

- **简写 sha：** 用脚本扫描 8 份 Rev 3 文件中的全部完整 sha、blob 与 `前缀…后缀` 简写，逐一对照真实文件（Rev 1、Rev 2、Rev 3 草案，审计草案，处置文件，4 份已有报告，Rev 1 plan 落库值）。全部能对上，没有无主值，也没有文件包含自身的 sha。
- **格式：** 8 份文件都没有行尾空格、没有 Tab，结尾恰好一个换行。

## 结论

**Pass with conditions**

- 15:56 的裁定在 8 份文件中全部落实；原话逐字一致；没有改动其他默认。
- W0R2-Q-01、-02、-03、-05 与 W0Rb-01、-02、-03、-06（只按 CM 与草案文本判断）全部落实。
- 每个 hunk 都能对应到上述某一项，或属于 CM 改名带来的随改，没有无法对应的 hunk。
- 新的 PL 字节与 3 份记录中的绑定完全一致；`kos_validate` 与 `kos_plan_check` 的结果与 CM §7 相同。
- 15 个新增文件的计数可以从 CM §2 推出；核对方法可以运行，14、16 个文件和含 `M` 的情形都能识别为失败。
- sha 依赖图无环。
- 新发现只有 Low 1 项、Info 5 项。唯一的条件是流程性的：交付 CF 时实际执行 §4 第 2–4 项。不需要出 Rev 4。
- 无 Blocker。

## 逐项落实情况

| 项 | 要求 | Rev 3 落点 | 状态 |
|---|---|---|---|
| 15:56 裁定 | 去掉 Codex 前置条件；改为一条“已关闭、以后可再开”的记录；原话逐字；其余默认不变 | PD:48-57（第 3 项改为只读核对 `H`；新增 Codex 段 PD:57）；AS:18、AS:64、AS:117；AU:44；CM:12、CM:57、CM:84、CM:121 第 (4) 项；WD:128；WA:36 | 已落实（详见下文“15:56 裁定”） |
| W0R2-Q-01 | `H` 的解释 | PD:48 写明“`H` 是合并时的最终 head，每有新提交就对新 `H` 重做第 2–6 项”；PD:50 写明核对之后再有提交要重做；PD:52 写明内容由机械核对完全确定；CM:84 | 已关闭（采用了我们建议的方案 (i)） |
| W0R2-Q-02 | `<N>`、`H` 是不替换的变量 | PD:42；CM:70 | 已关闭 |
| W0R2-Q-03 | CF 的机械核对 | CM:72-80（第 1–5 项），CM:116（CF 写明自身文件名，交付时附第 3、4 项的核对结果），CM:40；PD:52 | 已关闭（核对方法已写定，实际执行见条件 1） |
| W0R2-Q-05 | 消除 PL→CM 的连带改动 | PL:3 不再写 CM 的文件名或 sha（脚本确认 PL 只含审计草案与处置文件的简写 sha）；CM:16 | 已关闭 |
| W0Rb-01（只按 CM 文本） | CM 附录把 PD 的 Codex 段与 §5“不含 Codex 条件”归入此项 | PD:57；CM:84 | 已落实 |
| W0Rb-02（只按 CM 文本） | 最终 `H`；只读核对针对最终 `H` | PD:48、PD:50；AS:117；CM:84 | 已落实 |
| W0Rb-03（只按 CM 文本） | 机械核对 1–5；15 个文件的计数；§7 第 6 行 | CM:45、CM:72-80、CM:107；PD:52 | 已落实（实测见“特别关注 2”） |
| W0Rb-06（只按 CM 文本） | 命令变量；AU 消费的兜底含到期 | PD:42；CM:70；AU:47 | 已落实；CM:138 声明“第 3 点（Rev 1 不落库）”本轮未改，是否接受由 Architecture lane 判断 |

## 15:56 裁定

- **原话逐字：** 用脚本做精确子串匹配。「Codex设等待时间这个是否可以取消？因为这个功能目前会消耗我的Codex额度，我已经关闭了，你可以保留一个记录，后续我如果额度充裕的话再开启吧。其他都从默认来吧」在 AS:64、PD:15（envelope `decision_source`）、CM:12 各出现 1 次，逐字相同。AP 没有收录这句原话；Approach 与 Codex 无关，而确认原话第 (4) 项会经 `<确认原话>` 进入 AP，所以可以接受。
- **全文检索：** 在 8 份文件中检索 `Codex`、`codex`、`@codex`、`等待`、`30 分钟`、`wait`。剩下的命中只有三类：
  1. 关闭记录与否定式说明（AS:64、AS:117，PD:15、PD:57，AU:44，CM:12、CM:57、CM:84、CM:121，CM 附录，WD:3、WD:128，WA:3、WA:36）；
  2. AS:19 `environment_executor` 与 AS:89 的 Q7“UK adopter 由 Codex 执行”。这是 W5 的 adopter 执行者，不是 PR 审阅，属于“其他都从默认”，**正确地保持未改**；
  3. 没有任何“等待 Codex”“发 `@codex review`”“30 分钟”的正向要求残留。
- **已经删除的正向要求：** PD 第 3 项“Codex 已核对”；AS:18 executor 中的 `@codex review`；AU:44 的 GitHub 写入白名单项；CM §3 第 4 项的“Codex 结果”与第 5 项的 `@codex review`；AS:117 合并后事实中的“Codex 结果”；WD §7 的“每个新 head 发一次”；WA WD-3 第 3 项的“等待（上限 30 分钟）”。
- **记录：** PD:57 与 AS:64 写明 Human 已于 2026-10-16 关闭 Codex 自动审阅以节省额度；不等待、不发 `@codex review`；PR 描述写明「未经 Codex 审阅（已关闭）」；是否重新开启由 Human 决定。这与原话“保留一个记录，后续……再开启”相符。另外加了一句“恢复 Codex 核对需要后续 revision 或 Decision”，原话中没有这句，见 W0R3-Q-04。
- **其他默认没有改动：** 逐 hunk 核对的结果是，除 Codex 相关文字、CM 改名、plan 新值与上述各项外，没有其他改动。PD 第 3 项新写的“只读核对 `H`”来自处置 M-4 原有的“开 PR 之后，由一条 lane 或你对 `H` 只读核对一次”，不是新的默认。

## 特别关注

### 1. PL 的 sha 与 blob、绑定一致性、W0R2-Q-05

- **按什么字节计算：** 从 Rev 2 起，落库约定是 M-7 规定的“全部字节就是落库字节”（CM:26）。PL Rev 3 的第 1 行是标题，不是注释，所以不剥离第 1 行。
- **按全文件复算：** sha256 `1958fbae…0ff0`，blob `d9d1f6cf…976d`，与给定值一致。
- **对照（错误的口径）：** 剥离第 1 行之后得到 `6da5d7df…bf94` / `a75dd64f…52e0`，与任何记录都不符。这说明“剥离第 1 行”不是本轮的口径。
- **记录中的绑定：** AS:31-32、PD:16、AU:17 写的都是这组新值，Rev 2 的旧值已经全部消失（CM:26 声明作废）。
- **工具实测：** 按 CM §4 代入占位（`<确认原话>` 用 CM:121 的模板，填入 CM 的 sha，QD3、AD3 用测试值；原话不含 `"`、`\`、`<`），放进 `bedee83` 导出副本，`--as-of 2026-10-16T17:00:00+08:00`。

| 检查 | 实测 |
|---|---|
| `kos_validate` scratch-root（templates 加 001 加 002） | exit 0，`pass`，诊断恰好 `[KOS2006]` |
| 占位不填（参考） | `[KOS2006, KOS2217 ×4, KOS2291]` |
| 负对照 5a / 5b / 5e | `[KOS2006, KOS2437]` / `[KOS2006, KOS2293, KOS2296]` / `[KOS2006, KOS2243]` |
| `kos_plan_check --lifecycle --accept-proposed` | exit 0，KOS3418 ×2，`approved: true`，`bound`，`actual_sha256` `1958fbae…`，`actual_git_blob` `d9d1f6cf…`，AUTH 链 exit 0 |
| 不加 `--accept-proposed` | exit 2，KOS3402 ×2 |
| 负对照 5c（PL 改 1 字节） | exit 2，KOS3306，`substantive` |
| 负对照 5d（删去 `plan_git_blob`） | exit 2，KOS3403 |
| 额外负对照：PD 的 scope 保留 Rev 2 的旧 sha | exit 2，KOS3305 |
| 额外负对照：落库的是 Rev 2 的 PL 字节 | exit 2，KOS3306，`substantive` |
| `kos_ledger_check --consistency` / `--closeout` | 两者都 exit 1，KOS3418 ×2 加 KOS3113 |
| `bash tests/run.sh`（在 `/workspace` 下的落库副本中运行） | 386 OK；`.pyc` 0 个 |
| 落库变换 | 只有含占位的行改变（AS 第 12、65、117 行；AP 第 10、15 行；PD 第 10、15、62 行；AU 第 10、24 行），行数不变 |

- **W0R2-Q-05 的判定：已消除。** PL 不再含有 CM 的文件名或 sha，以后 CM 改版不会再连带改动 PL 的字节。PL 仍按节号引用“CM §2 / §3.4 / §7”（PL:16），这只是文字指向，不影响任何 sha（见 W0R3-Q-06）。

### 2. 15 个新增文件的计数与核对（CM §2、§4 第 5 项）

- **从 CM §2 推导：** 用脚本解析 CM §2 的“新增”各行：第 1 行展开为 CM §1 表中的 5 个落库位置；`<CF 文件名>` 用测试名代入；其余逐个取出路径。结果是 **15 个路径，互不重复**，与 CM:45 声明的 15 一致：§1 的 5 个，human-seen 4 个，`docs/reviews/` 6 个。这 15 个路径在 `bedee83` 中都不存在，因此都是新增。
- **可以运行，负对照有效：** 在 scratch 中以 `bedee83` 导出为 base，构造不同的 head 目录，用 `git diff --no-index --name-status base head` 模拟 `origin/main...H`（没有建 git 仓库，也没有提交）。判定规则：恰好 15 行、全部为 `A`、路径集合与推导结果相同。

| 情形 | 结果 |
|---|---|
| 15 个文件 | PASS |
| 14 个文件（少一份报告） | FAIL |
| 14 个文件（少 CF） | FAIL |
| 16 个文件（多一个 `docs/reviews/extra.md`） | FAIL |
| 15 个 `A` 再加 1 个 `M`（README） | FAIL |
| 15 个 `A`，但其中一个路径不对 | FAIL |

- **判定：** 计数正确，可以推导，核对方法可以运行，负对照有效。

### 3. CM §8 的确认原话模板与 sha 依赖图

**模板绑定的值（CM:121）：**
- CM 的 sha：占位 `<CM sha256>`；
- W0 两份报告：完整 sha，与实际一致；
- 处置文件：完整 sha，一致；
- Rev 2 两份差异核对报告：完整 sha `b879f5ff…a877`、`4780eedf…ebea`，一致；
- Rev 3 两份报告：占位 `<QD3 sha256>`、`<AD3 sha256>`；
- plan 的 sha：Rev 3 新值，一致。

AS、AP、PD、AU 的 sha 经 CM §1 间接绑定，CF 不能被原话绑定（否则成环）。以上都正确。

**依赖图（X 内含 Y 的 sha）：**

| 文件 X | 内含哪些文件的 sha（Y） |
|---|---|
| 审计草案、Rev 1 各文件 | — |
| W0 两份报告 | Rev 1 各文件 |
| 处置文件 | W0 两份报告、Rev 1 plan 的落库值 |
| Rev 2 各文件 | 审计草案、处置文件 |
| Rev 2 两份报告 | CM Rev 2、Rev 2 各文件 |
| PL Rev 3 | 审计草案、处置文件（都是简写） |
| AS / AP / PD / AU Rev 3 | 审计草案、处置文件、PL Rev 3 |
| CM Rev 3 | 审计草案、CM Rev 1 与 CM Rev 2（简写）、处置文件、PL Rev 2（作废值）与 PL Rev 3、AS / AP / PD / AU、WD / WA、4 份已有报告、Rev 1 plan（作废值） |
| Rev 3 两份报告（含本报告） | CM Rev 3 及其上游 |
| CF | CM Rev 3、6 份报告、处置文件 |
| 落库的 AS / AP / PD | 经 `<确认原话>` 带入 CF 原话中的 sha，经 `<…>` 带入 CM Rev 3 的 sha |

- **判定：** 每条边都指向更早的文件，没有环，也没有文件包含自身的 sha。
- **我们上一轮的条件 1：** CM §4 第 3、4 项与 §8 第 2 项已经把“CF 写明自身文件名、原话只替换 3 个 sha 占位、sha 表逐项可以复算、交付时附核对结果、PR 描述列出 CF 的 sha”写成要求。**文本上已满足**，实际执行留到交付 CF 时（本轮条件 1）。

### 4. WD §10（只作参考，只记观察）

- WD:144-148 新增第 10 节，记录 W0Rb-04 与 W0Rb-05，标明“本轮不改正文、留待 W-DOC 正式审阅”。没有改动 WD 的规则正文，所以不影响 W0。
- 其中引用的事实在 box 上可以核实：
  - `scripts/kos_ledger_check.py:318` 起是 `--discover-prefix` 的分支，:374 与 :386 报 `resource_unregistered`；
  - `ops/workspace-resources.md:218-220` 是“activity `before` 等于 `head_sha`”的规则；
  - box 上的 `gh` 是 2.46.0。
- 我没有判断这两项发现本身是否正确；那是 Architecture 的发现，也是 W-DOC 正式审阅的范围。
- 另见 W0R3-Q-02（WD:3 的文件名过时）与 W0R3-Q-03（WA 的写法）。

## hunk 与各项的对应（`diff -U3` 实测）

hunk 数：PL 1、AS 4、AP 1、PD 2、AU 2、CM 5、WD 3、WA 2，与 CM 附录（CM:129-136）完全一致。

| 文件 | hunk 与来源 |
|---|---|
| PL | ① :3 → W0R2-Q-05 |
| AS | ① :18 → 15:56；② :31-32 plan 新值 → 随 W0R2-Q-05 的随改；③ :64-65 CM 改名与 15:56 原话；④ :117 最终 `H`、只读核对、6 份报告、Codex 已关闭（W0Rb-02、W0R2-Q-01、W0Rb-03、15:56），:122 CM 改名 |
| AP | ① :15 CM 改名 |
| PD | ① :15-16 CM 改名、15:56 原话、plan 新值；② :42-57 命令变量（W0Rb-06、W0R2-Q-02），第 1、3、5 项（W0Rb-02、W0R2-Q-01、W0Rb-03、W0R2-Q-03），Codex 段（15:56、W0Rb-01） |
| AU | ① :17 plan 新值、:20 CM 改名；② :44 去掉 `@codex review`（15:56），:47 消费兜底含到期（W0Rb-06） |
| CM | 5 个 hunk 都与附录 CM:134 一致 |
| WD | ① :1、:3（15:56）；② :125、:128（15:56）；③ §10（W0Rb-04、W0Rb-05，参考） |
| WA | ① :3；② :36（15:56） |

**没有无法对应的 hunk。** AS:117 与 CM §3 第 4 项删去“Codex 结果”属于 15:56 裁定，CM 附录已经列出。

## 上一轮 W0R2-Q-01..09 的处理情况

| ID | 状态 |
|---|---|
| W0R2-Q-01 Low | 已关闭（PD:48、:50、:52） |
| W0R2-Q-02 Low | 已关闭（PD:42、CM:70） |
| W0R2-Q-03 Low | 已关闭（CM:72-80、:116） |
| W0R2-Q-04 Low | 延续：AU 的 `scope` 未改（CM:138 已声明）；不作为条件 |
| W0R2-Q-05 Info | 已关闭（PL:3） |
| W0R2-Q-06 Info | 延续：PL:9 未改（CM:138） |
| W0R2-Q-07 Info | 不再适用：M-8 的偏差已在 CM §7 写为期望值，本轮复现一致 |
| W0R2-Q-08 Info | 延续：工具仍不核对 `plan_revision` 的编号 |
| W0R2-Q-09 Info | 延续：15:28 与 15:56 原话是否与会话逐字一致、`gh pr merge -d` 的本地分支行为，本 lane 都无法独立复核 |

**我们上一轮的条件：**
- **条件 1（CF 机械核对）：** 文本已满足（CM §4 第 3、4 项，§8 第 2 项），实际执行转为本轮条件 1。
- **条件 2（`<N>`/`H` 是变量；`H` 的解释）：** 已满足（PD:42、CM:70；PD:48 采用方案 (i)），随 Human 确认 CM Rev 3 一并生效。

## findings

### W0R3-Q-01（Low）6 份报告的“确认原话所列文件名”与“落库路径”之间缺少明示的对应

- **证据：** CM:75 与 PD:52 要求“6 份报告的 sha 等于确认原话所列的完整值”。但 CM:121 的原话中，W0 与 Rev 2 报告用的是 box 上的文件名（`W0-Ra-quality.md`、`W0-Rev2-diffcheck-quality.md` 等），Rev 3 报告只写“Quality / Architecture”。落库路径则是 `docs/reviews/KOS-WORKSPACE-002-W0-*.md`（CM:41-43）。两者的对应只能从 CM §2 各行的描述中推断出来。
- **建议：** 不需要出 Rev 4。在 CF 的 sha 表中逐行写出“原话中的名称 → 落库路径 → sha256”，§4 第 2 项按这张表机械核对。
- **基线：** CM `dfbcba14…0112`、PD `9e9686cc…98cd`。

### Info

- **W0R3-Q-02：** WD:3 仍写“见 WA 草案 `2026-10-16-1551-KW002-WA-rev2.md`”，而当前的 WA 是 `1621-…-WA-rev3`。WD 只作参考，下次修订时更新即可。基线 WD `170496b8…3172`。
- **W0R3-Q-03：** WA:36 把“Codex：不等待……”仍然作为 WD-3 的第 3 项前置条件列出，内容是否定式。PD 的做法是把 Codex 移出前置条件、单独成段（PD:57），WA 可以照此统一。只作参考。基线 WA `ced27ca9…f372`。
- **W0R3-Q-04：** PD:57 与 AS:64 的记录比原话多了一句“恢复 Codex 核对需要后续 revision 或 Decision”。这与 PL:10 的规则一致（改动授权规则属于 substantive），在裁定意图之内。重新开启 Codex 本身（Human 的账户设置）不受这一句约束。
- **W0R3-Q-05：** PD:52 规定打开之后的提交只要通过机械核对就视为已核对。机械核对确定的是 15 个文件的内容，不约束提交信息；由于采用 squash，最终的提交信息在合并时生成，不影响落库内容。这一点可以接受，记录在此。
- **W0R3-Q-06：** PL:16 仍按节号引用“CM §2 / §3.4 / §7”。如果以后 CM 改版调整了节号，这里的文字指向可能失准，但不影响任何 sha。另外，4 份已有报告审阅的输入（Rev 1、Rev 2 草案与 CM Rev 2）不落库，只保存在 box 的 human-seen 中（CM:138 声明为 W0Rb-06 第 3 点，本轮未改），可核查性依赖 box。

## 条件

1. 交付 CF 时，实际执行 CM §4 第 2–4 项的机械核对，并附上 W0R3-Q-01 建议的“名称 → 落库路径 → sha”表，由 Human 或一条 lane 复算一致之后，Human 再逐字确认。
2. 本轮没有其他条件。W0R2-Q-04、-06、-08、-09 与 W0R3-Q-02..06 可以留到以后的修订或 W-DOC 时处理。

## 副作用

- 在 `/workspace/kos-ws-001-review/repo` 执行了 `git fetch -q origin`、`git rev-parse`、`git ls-remote origin refs/heads/main`（约 16:08 +08:00），以及 `git archive bedee83`（输出到 scratch）。该 clone 的工作树没有改动。
- 只读运行了一次 `gh --version`，没有调用 GitHub API。没有提交、推送、PR、评论、merge 或删除；没有接受任何 Decision，没有签发或消费任何 AUTH。
- 读取了两个 tar（只解压到 scratch）、Rev 2 与 Rev 3 共 16 份草案、处置文件、上一轮的 Quality 报告。两份 Architecture 报告只计算了 sha256，没有读取内容。
- 写入：
  - 新建本报告 `/workspace/kos-ws-002-review/W0-Rev3-diffcheck-quality.md`；
  - scratch：`/workspace/kos-ws-002-review/tmp-r3q/`（解压内容、`bedee83` 导出、scratch roots、落库模拟、15 个文件计数的模拟目录、脚本）与 `/dev/shm/kq-r3q/`（`TMPDIR`）。两者在交付前都已删除。
  - 没有创建任何 git 仓库，计数模拟用的是 `git diff --no-index`。
- Python 都以 `python3 -B` 加 `PYTHONDONTWRITEBYTECODE=1` 运行；`tests/run.sh` 在 `/workspace` 下的 scratch 副本中运行，结束后 `.pyc` 为 0。没有安装任何东西，没有设置全局 `GIT_DIR`，没有触碰 `/workspace/kw001/kos-agent-kit` 或 wbrlg-audit clone。

## 收尾

- **已授权：** 本次只读差异核对已完成。
- **待授权：**
  - Architecture lane 的 Rev 3 差异核对；
  - Executor 按 CM §8 制作 CF，并附条件 1 的核对结果；
  - Human 逐字确认 CF 原话；
  - 之后工程师 bot 才按 M-15 新建 clone、执行立项 PR，并按 `PW0-M1` 合并（不含 Codex 条件）。
- **Blocker：** 无。
