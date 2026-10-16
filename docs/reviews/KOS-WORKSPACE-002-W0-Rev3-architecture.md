# KOS-WORKSPACE-002 W0 Rev 3：Architecture lane 只读快速差异核对

- **Lane：** Architecture（只读，只核对 Rev 2→Rev 3 的差异）
- **审阅时刻：** 2026-10-16 16:09 +08:00
- **请求方：** PM agent（原称 iOS开发大师，同一执行线）
- **前一轮：** `W0-Rev2-diffcheck-architecture.md`（30525 B，sha256 `4780eedf95658662e851e8a6a0599fff65eb5b2fec3989536aa2dd378a02ebea`），即 W0Rb-01..06 与条件 D-1。
- **依据：** Human 2026-10-16 15:56 +08:00 对 D-1 的裁定，原话：「Codex设等待时间这个是否可以取消？因为这个功能目前会消耗我的Codex额度，我已经关闭了，你可以保留一个记录，后续我如果额度充裕的话再开启吧。其他都从默认来吧」。Codex 前置条件的删除由 Human 认可，本身不算发现。
- **基线：** `origin/main` 仍为 `bedee83cd65dee5148d6475b5f971de183adf097`。核对方式：
  - 只读 clone 的 `rev-parse HEAD origin/main` 两者都等于该值，工作树干净；
  - `gh api` GET `branches/main` 的 `commit.sha` 等于该值；
  - `refs/heads/kos-workspace-002*` 为 0 个，open PR 为 0 个。
- **披露：** 审阅者为 `KOS Architecture Reviewer`（agent id `fcb4dac4-3537-48b6-9d1b-1659f0fe9f9e`），独立于执行线（iOS开发大师 / Executor），受 DoubleShy0N 指派为 Architecture reviewer。如实披露：与执行线共享同一台主机（box）与同一 gh 账号 `shchnk1103`。本报告不自行认定独立性，是否满足 required-independent 由 Human 最终判定。
- **Quality lane：** 本报告未查阅 Quality lane 的任何输出。CM 中出现的 Quality 报告 sha 与编号（例如 W0R2-Q-*），本报告只作为字符串引用。

## 1. 结论

**Pass。**

- **W0Rb 各项：** W0Rb-01（按 15:56 裁定处理）、W0Rb-02、W0Rb-03 关闭。W0Rb-06 的第 1、2 点关闭，第 3 点由 CM 明示不改，本 lane 接受。W0Rb-04、05 记入 WD 第 10 节，留待 W-DOC 审阅。
- **D-1：** 满足。
- **15:56 裁定：** Codex 的关闭在 PD、AS、AU、CM、WD、WA 中记录一致，W0 范围内已没有任何等待 Codex 或发 `@codex review` 的残留措辞。
- **PL 与 plan 检查：** PL 只改了第 3 行。新 sha 为 `1958fbae…0ff0`，AS、PD、AU 已同步。scratch 落库后 `kos_plan_check --lifecycle` exit 0，binding 为 `bound`。
- **15 个文件：** 交叉核对通过。
- **CF 绑定链：** 单向，没有 sha 循环。原话模板中没有 ASCII 双引号或反斜杠，嵌入 JSON 安全（已实测）。
- **hunk：** 全部可以归类。
- **新发现：** W0Rc-01..05，都是 Note，不构成条件。

## 2. 输入与逐字节核对

| 对象 | 字节 | 行 | sha256 |
|---|---|---|---|
| Rev 3 tar `KW002-W0-Rev3-drafts.tar` | 92160 | — | `97520f7da0b53a0b38d97c8f15f064fbb3bc7e62caad6da577d976fceb2fa676` |
| Rev 2 tar `KW002-W0-Rev2-drafts.tar` | 81920 | — | `e4a1509854d31b3cf085cea00106c9eb410437478656d8e708e1766f78b1696c` |
| PL `2026-10-16-1600-KW002-PL-rev3.md` | 5893 | 39 | `1958fbae281fde9bbf5e888f4456ee6a93a25c2d823aee90a042f6e9c9380ff0`（git blob `d9d1f6cfbd96c172018633855a2dfad79fdb976d`） |
| AS `2026-10-16-1605-KW002-AS-rev3.md` | 12201 | 124 | `5797dd4ee71c3d9544c5c5f637984d63fadfa1fea071dac3420061b0e4beda15` |
| AP `2026-10-16-1606-KW002-AP-rev3.md` | 3992 | 48 | `1c0a9d2b78d9e18b50fa15918fbb8f92c929feeb200fdf2f2f64f8ed406f6bba` |
| PD `2026-10-16-1607-KW002-PD-rev3.md` | 7113 | 64 | `9e9686ccb13f08a09fe35629a8e37236d93970405f6d1dfc4330384e7edb98cd` |
| AU `2026-10-16-1608-KW002-AU-rev3.md` | 4724 | 47 | `0df3aec794b65642dd617aac46bcd14bb23b38b507e9226edb25517cce640e4c` |
| CM `2026-10-16-1615-KW002-CM-rev3.md` | 20477 | 138 | `dfbcba14f3c59db9bbb4ff54b00f815ed1d77ce486588416a23e4ebf13180112` |
| WD `2026-10-16-1620-KW002-WD-rev3.md`（参考） | 16914 | 148 | `170496b8a54a4325950b58fb46e747c8d4f81c4683251b507d91c0612aa43172` |
| WA `2026-10-16-1621-KW002-WA-rev3.md`（参考） | 7185 | 84 | `ced27ca9560ec403df7a8aa70cb379dae85c81ca2e93f447d1702e4da03df372` |

- **全部复算。** 上表的 sha256 都由本 lane 重新计算，与派单给出的值一致。以下数值也与复算结果一致：CM §1 表中的 5 个值；CM:26 的 PL 字节数、sha 与 blob；CM:28 中 WD 与 WA 的 sha。
- **解压与比对。** 两个 tar 都只解压到 `/workspace/kos-ws-002-review/w0rev3/`。Rev 3 tar 的 8 个成员与 human-seen 中同名的 `*-rev3.md` 逐字节相同（`cmp`）。Rev 2 tar 的成员与上一轮核对的 sha 相同。
- **AP 字节数不变的原因。** AP 的字节数与 Rev 2 相同（3992），但 sha 不同，因为唯一的改动是把 CM 文件名从 `1545-…-rev2` 换成 `1615-…-rev3`，两者等长。

## 3. W0Rb 与 D-1 的状态

| ID | 状态 | Rev 3 证据 |
|---|---|---|
| W0Rb-01 | 关闭（按 15:56 裁定，以记录替代前置条件） | PD:57 新增 Codex 段：不等待 Codex，不发 `@codex review`，PR 描述写「未经 Codex 审阅（已关闭）」，是否重开由 Human 决定，恢复需要后续 revision 或 Decision。同一内容镜像在：AS:64（15:56 原话与记录）、PD:15（`decision_source` 加入 15:56 原话）、AU:44（明示不发）、CM:12、CM:57、CM:84、CM:121 第 (4) 项、WD:128、WA:36。原第 3 项的等待和 `@codex review` 措辞在 W0 文件中已全部删除，AS:18 的 executor 字段也删去了 `@codex review` |
| W0Rb-02 | 关闭 | PD:48 定义 `H` 为合并时的最终 head，每有新提交就对新的 `H` 重做第 2–6 项。PD:50 规定由一条 lane 或 Human 对最终 `H` 做一次只读核对，内容是第 5 项，结果写进 PR 描述，再有提交就重做。CM:84 与 AS:117（"合并时的最终 head `H`"）一致。Rev 2 中"两条 lane 与 Human""打开时的 head"等旧措辞已经清零（本 lane 用 `rg` 检查过） |
| W0Rb-03 | 关闭 | PD:52 第 5 项与 CM §4（:72-80）的机械核对 1–5 覆盖：5 个记录文件的代入 sha、审计草案、CM、处置文件、6 份报告与 CF 的原字节 sha、CF 原话等于模板，以及 `--name-status` 恰好是 15 行 `A`，没有 M、D、R |
| W0Rb-04 | 留待 W-DOC（参考） | WD:145-147 第 10 节如实记录，正文未改 |
| W0Rb-05 | 留待 W-DOC（参考） | WD:148 如实记录，措辞与本 lane 上一轮一致 |
| W0Rb-06 | 部分关闭（剩余部分接受） | 第 1 点：AU:47 已改为第 1 或第 2 类并含到期，与 AS:53 一致。第 2 点：PD:42 与 CM:70 写明 `<N>` 与 `H` 是命令变量，不是占位。第 3 点（Rev 1 不落库）由 CM:138 明示本轮不改，本 lane 接受，补充见 W0Rc-04 |
| D-1 | 满足 | 走的是 Rev 3 路线：Codex 部分按 15:56 裁定以记录替代，其余（`H` 的定义、机械核对范围）按默认修订 |

**`H` 的一致性。** PD:48、50、52、54，CM:72、84，以及 AS:117 用的都是"最终 `H`"。AU 不定义 `H`，只引用 `PW0-M1`。

**一次只读核对的可执行性。** PD:50 规定 PR 打开之后由执行者请一条 lane 或 Human 核对。核对内容就是第 5 项与 CM §4 的 1–5，都是机械可复算的。结果写在 PR 描述里，再由 WD:125 的 S1 History 落库。可以执行。

**恢复 Codex。** PD:57 写明重开由 Human 决定，恢复需要后续 revision 或 Decision，这满足"保留记录、以后可以重开"的要求。可以直接沿用的原文在已落库的处置文件 M-3 第 3 项（`2026-10-15-2305-KW002-W0-Ra-disposition.md:62-67`）里，见 W0Rc-01。

## 4. PL 第 3 行、AS 的 blob 与 lifecycle 复测

- **PL 只改了第 3 行**（`-U0` 只有 1 个 hunk，`@@ -3 +3 @@`）。新文本不再写 CM 的文件名和 sha，改为指代"W0 确认原话按 sha256 指定的 change map"。这样 CM 再改版时不必连带修改 PL，与 CM:16 的说明一致。没有其他改动。
- **字节值：** 5893 B，sha256 `1958fbae281fde9bbf5e888f4456ee6a93a25c2d823aee90a042f6e9c9380ff0`，`git hash-object` 为 `d9d1f6cfbd96c172018633855a2dfad79fdb976d`。
- **同步：**
  - AS:31-32 的 `plan_sha256` 与 `plan_git_blob` 已更新为新值；
  - PD:16 的 `scope`、AU:17 的 binding、CM:26 与 CM:121 第 (1) 项也都是新值；
  - Rev 2 的 `b046622b…` / `fcb3dc59…` 已声明作废（CM:26）。
- **scratch 复测。** 从只读 clone 以 `git clone --no-hardlinks` 克隆到 `w0rev3/k`，scratch 位于 `/workspace`，只读 clone 内没有写入。按 CM §2 落入 15 个文件：CF 与 6 份报告用占位文件，记录中的占位填测试值。运行 Python 时用 `-B`、`PYTHONDONTWRITEBYTECODE=1`，`TMPDIR=/dev/shm/w0rev3-tmp`，用后已删除。结果：
  - **CM §7 第 1 项（scratch-root）：** exit 0，`pass`，`[KOS2006]`。
  - **第 2 项（lifecycle）：** exit 0，恰好 2 条 KOS3418，`approved: true`，`bound`（实际值 `1958fbae…`、`d9d1f6cf…`），AUTH 链 exit 0；不加 `--accept-proposed` 时 exit 2。
  - **第 3 项（ledger）：** `--consistency` 与 `--closeout` 都 exit 1，诊断为 `[KOS3418, KOS3418, KOS3113]`。
  - **第 4 项（tests）：** `bash tests/run.sh` 在 `/workspace` 上 386 OK；`git diff --check origin/main...HEAD` 无输出。
  - **第 6 项（反向替换）：** 4 份记录反向替换后，sha 前缀依次为 `5797dd4e`、`1c0a9d2b`、`9e9686cc`、`0df3aec7`，与 CM §1 一致。
- **原话嵌入后的复测。** 把 CM:121 的模板代入真实的 CM sha 和两个测试 sha，填入 PD 与 AP 的 `decision_source`。JSON 解析通过，envelope 分别为 4048 B 与 3608 B，远低于 65536 的上限。`kos_plan_check --lifecycle` 仍为 exit 0。
- **CM §7 的替换一致。** 检查项与期望值同 Rev 2。第 6 项改为指向 §4 的 1–5。环境说明只做了精简，没有实质改动。

## 5. 15 个新增文件的交叉核对

- **CM §2 的清单（:36-43）与 :45 的合计：**
  - §1 的 5 个文件；
  - human-seen 4 个：审计草案、CM Rev 3、处置文件、CF；
  - `docs/reviews/` 6 个：W0 两份，Rev 2 差异核对两份，Rev 3 差异核对两份。

  合计 15 个。
- **为什么比 Rev 2 多 2 个。** Rev 2 是 5 + 4 + 4 = 13。多出的 2 个是本轮新增的两份 Rev 3 差异核对报告，即 `KOS-WORKSPACE-002-W0-Rev3-quality.md` 与 `-architecture.md`（CM:43）。human-seen 仍是 4 个：CM 由 Rev 2 换成 Rev 3，Rev 2 的 CM 不落库。
- **实测。** 在 scratch clone 中提交后，`git diff --name-status origin/main...HEAD` 恰好是 15 行，全部为 `A`，路径与 CM §2 逐一相同。
- **与其他记录一致。** AS:117 写"6 份 review 报告"，PD:52 写"确认文件和 6 份报告"与"15 个新增文件"，CM §4 第 2、3 项也与此一致。CF 的落库由 CM:40 与 CM §4 第 3 项覆盖。

## 6. CM §8：原话模板与绑定链

- **单向，没有循环。** 绑定链是：§1 的文件 ← CM Rev 3 ← Rev 3 差异核对报告 ← CF/原话 ← 落库记录。
  - CM 不含自身 sha，也不含 Rev 3 报告的 sha，只有 `<QD3 sha256>`、`<AD3 sha256>` 两个占位。
  - 本报告引用了 CM 的 sha，这是指向上游，不构成循环。
  - Rev 2 报告的 sha 直接写在模板里（CM:121）。那两份报告审阅的是 Rev 2，属于上游，不构成循环。
  - PL 不再引用 CM，所以 CM 改版不会反过来改变 PL 的 sha。这样还去掉了一条潜在的"CM 名称 → PL → CM §1"连带关系。
- **JSON 安全。** CM:121 整行有 1434 B，ASCII 双引号与反斜杠的数量都是 0。15:56 的原话里只有全角标点，PD:15 中嵌入了这段原话，JSON 解析通过。
- **Human 确认的内容。** Human 确认的是 CF 中的原话：CM:121 的模板，`<CM sha256>` 填为 `dfbcba14f3c59db9bbb4ff54b00f815ed1d77ce486588416a23e4ebf13180112`，再填入两份 Rev 3 报告的 sha。它直接绑定：
  1. CM Rev 3 的字节，由 CM 间接绑定：
     - §1 中 AS、AP、PL、PD、AU 的落库形态，从而包括 PD 中 `PW0-M1` 的全文与 Codex 段；
     - §2 的 15 个文件清单、§4 的变换与机械核对、§7 的期望、§8 的流程；
     - 审计草案的 sha（CM:8）；
  2. W0 的两份报告、处置文件、Rev 2 的两份报告、Rev 3 的两份报告；
  3. 原话中的动作 (1)–(4)。第 (4) 项明示"不含 Codex 核对，见 15:56 裁定"。
- **原话不绑定的内容。** CF 文件自身的字节：CF 的 sha 只列在 PR 描述里（CM §4 第 3 项），见 W0Rc-02。此外还有 WD、WA，它们按设计只是参考。

## 7. WD 第 10 节与其他 WD/WA 改动（仅参考，观察）

- **WD:145-148 第 10 节。** 如实记下了 W0Rb-04 与 W0Rb-05，并写明"本轮不改正文、留待 W-DOC 正式审阅"。这个处理方式合适。
- **WD:125、WD:128 与 WA:36。** Codex 一项改为与 W0 相同的"不等待、不发、注明已关闭、恢复需要 revision 或 Decision"，符合 15:56 的共同事实。
- **WD:3 有过期引用。** 它仍然写"见 WA 草案 `2026-10-16-1551-KW002-WA-rev2.md`"，而当前 WA 是 `1621-…-WA-rev3`。同一句写"现有版本（Rev 0、Rev 1）是在方向输入下起草的"，没有把 Rev 2 列进去。这些是 W-DOC 的编辑项，见 W0Rc-05。

## 8. diff hunk 分类（Rev 2 → Rev 3）

`diff -U3` 的 hunk 数，本 lane 实测为 PL 1、AS 4、AP 1、PD 2、AU 2、CM 5、WD 3、WA 2，与 CM 附录（:129-136）完全一致。

| 文件 | `-U0` hunk 及归类 |
|---|---|
| PL（1） | -3：不再写 CM 文件名（编辑；防止连带改版） |
| AS（5） | -18：executor 字段去掉 `@codex review`（15:56）；-31,2：plan 新 sha 与 blob（随 PL）；-64：插入 15:56 原话与记录（15:56），CM 改名；-116：History 改为最终 `H`、只读核对、6 份报告、「未经 Codex 审阅（已关闭）」，合并后事实不再列 Codex 结果（W0Rb-02、W0Rb-03、15:56）；-121：Related records 中 CM 改名 |
| AP（1） | -15：`decision_source` 中 CM 改名 |
| PD（6） | -15,2：`decision_source` 中 CM 改名，加 15:56 原话；`scope` 改为 plan 新值；+42：命令变量段（W0Rb-06）；-46：第 1 项最终 `H`（W0Rb-02）；-48：第 3 项改为只读核对 `H`，替换原 Codex 项（15:56、W0Rb-02）；-50：第 5 项机械核对（W0Rb-03）；+56：Codex 段（15:56、W0Rb-01） |
| AU（4） | -17：binding 改为 plan 新 sha；-20：`scope` 中 CM 改名；-44：执行范围中去掉 `@codex review`、明示不发（15:56）；-47：消费兜底改为第 1 或第 2 类并含到期（W0Rb-06） |
| CM（25，`-U3` 为 5） | 按附录（:134）的 5 组归类，都已逐节核对：页首、输入与 §1（15:56，新 sha）；§2（Rev 3 报告、15 个文件，W0Rb-03）；§3 第 4、5 项去掉 Codex（15:56）；§4 的命令变量与机械核对 1–5（W0Rb-06、W0Rb-03）、§5 要点、§6 范围；§7 第 6 项与环境说明精简、§8 占位改为 QD3/AD3、CF 内容、原话模板、附录。CM:5 的基线时刻更新为 16:01，属于事实更新，本 lane 已复核 |
| WD（5，`-U3` 为 3） | -1：Rev 1→2（编辑）；-3：性质（15:56）；-125：S1 History 中的 Codex 结果改为 `H` 核对结果（15:56、W0Rb-02）；-128：Codex 句（15:56）；+144：第 10 节（W0Rb-04、05） |
| WA（2） | -3：性质（15:56）；-36：WD-3 第 3 项 Codex（15:56） |

没有无法归类的改动。CM 附录中，AS 的第 ④ 组合并了 `-U0` 的 -116 与 -121 两个 hunk，PD 的第 ② 组合并了 +42 到 +56，这只是分组方式不同，内容一致。

## 9. 新发现

### W0Rc-01（Note）恢复 Codex 时可以直接引用的原文没有写明出处

- **证据：** PD:57 与 AU:44 只写了"恢复需要后续 revision 或 Decision"。原来的 Codex 前置条件（PR 打开时自动审阅、新提交后发 `@codex review`、核对 review comments / inline suggestions / reviews / reactions、等待上限）完整保留在已落库的处置文件 `2026-10-15-2305-KW002-W0-Ra-disposition.md:62-67`（M-3 第 3 项）中。
- **建议：** 以后需要重开 Codex 时，在那份 revision 或 Decision 里引用处置文件中的这段原文作为模板，并重新加上上一轮 W0Rb-01 提出的"打开 PR 后没有出现自动审阅"的处理路径。本轮不需要修改。

### W0Rc-02（Note）CF 文件自身的 sha 只由 PR 描述承载

- **证据：** CM §4 第 3 项写"sha 等于 PR 描述所列"；CM:40；CM §8 第 2 项。
- **分析：** Human 确认的是原话，不是 CF 文件。CF 中具有规范效力的只有原话，CM §4 第 4 项已经核对原话等于模板；文件名与 sha 表都可以复算。所以 CF 的 sha 不被确认绑定，并不造成缺口。
- **建议：** 在 PR 描述中把 CF 的 sha 和第 4 项的核对结果放在一起写。不需要修改文本。

### W0Rc-03（Note）`--name-status` 检查不出文件模式

- **证据：** CM §4 第 5 项与 PD:52 只用 `git diff --name-status`。新增文件的模式（例如意外设成 100755）不会出现在这个输出里。
- **建议：** 执行时另跑一次 `git diff --summary origin/main...H`，在 PR 描述中写明 15 个文件都是 `create mode 100644`。这属于执行层面的补充，不需要修改文本。

### W0Rc-04（Note）Rev 2 的 CM 与记录同样不落库

- **证据：** CM §2 只落 Rev 3 的 CM；CM:138 写明 W0Rb-06 第 3 点本轮不改。
- **分析：** 已落库的 Rev 2 差异核对报告（包括本 lane 的 `4780eedf…ebea`）所引用的 Rev 2 行号，在仓库内同样无法复核，只能依靠 box 上的 Rev 2 tar（`e4a15098…696c`）。这是 W0Rb-06 第 3 点的延伸，属于已知并且被接受的取舍。
- **建议：** 可以在 W-DOC S1 的 History 中记下 Rev 1、Rev 2、Rev 3 三个 tar 的 sha，便于以后对照。

### W0Rc-05（Note，WD 参考）WD:3 有过期引用

- **证据：** WD:3 仍写 WA `2026-10-16-1551-KW002-WA-rev2.md`，而当前 WA 是 `1621-…-WA-rev3`（`ced27ca9…f372`）。"现有版本（Rev 0、Rev 1）"也没有把 Rev 2 列进去。
- **建议：** 在 W-DOC 的下一次修订中更正。不影响 W0。

## 10. Non-claims

- 审阅者为 `KOS Architecture Reviewer`（agent id `fcb4dac4-3537-48b6-9d1b-1659f0fe9f9e`），独立于执行线（iOS开发大师 / Executor），受 DoubleShy0N 指派为 Architecture reviewer。如实披露：与执行线共享同一台主机（box）与同一 gh 账号 `shchnk1103`。本报告不自行认定独立性，是否满足 required-independent 由 Human 最终判定。
- 本报告未查阅 Quality lane 的任何输出。
- **范围：** 本报告只核对 Rev 2→Rev 3 的差异，不是全面复审。对 WD 与 WA 只作观察。
- **性质：** 本报告不是 Decision，也不是 AUTH。它不授权新建 clone、开分支、push、开 PR、merge 或任何删除。
- **只读：**
  - `gh api` 只用 GET。
  - 只读 clone 上只执行了 `rev-parse`、`status`，以及作为克隆来源的读取。
  - `/workspace/kw001/` 下没有改动任何文件，也没有接触 `/workspace/kw001/kos-agent-kit`。
  - 所有验证都在 `/workspace/kos-ws-002-review/w0rev3/` 进行。其中提交只发生在 scratch clone 内，用于 `--name-status` 实测。
  - Python 以 `-B`、`PYTHONDONTWRITEBYTECODE=1` 运行，`TMPDIR` 设在 `/dev/shm`，用后已删除。

## 已授权 / 待授权 / Blocker

- **已授权：**
  - 本 lane 对 W0 Rev 3 做只读快速差异核对（PM agent 派单）。
  - Codex 前置条件按 Human 2026-10-16 15:56 +08:00 的裁定改为记录：不等待 Codex，不发 `@codex review`，PR 描述写「未经 Codex 审阅（已关闭）」。
  - W0 立项、AUTH-KOS-WORKSPACE-002-PLAN、新建 clone、开分支、push、开 PR、merge 与分支删除，都还没有被授权。
- **待授权：** Human 逐字确认 CF 中的原话。原话即 CM:121 的模板，绑定 CM Rev 3 `dfbcba14f3c59db9bbb4ff54b00f815ed1d77ce486588416a23e4ebf13180112`、两份 Rev 3 差异核对报告的 sha，以及原话中已列出的其余各 sha。确认的内容是：
  - 接受 Approach 与 Plan（plan Rev 1 `1958fbae…0ff0`）；
  - 命名两位 reviewer；
  - 签发 AUTH-KOS-WORKSPACE-002-PLAN；
  - 由 agent `工程师` 新建 clone、开立项 PR，并按 `PW0-M1` 执行 squash-merge 与合并时删除远端 head 分支。这是 `ops/workspace-resources.md:222` 后半句的一次性例外，不含 Codex 核对。
- **Blocker：** 无。
