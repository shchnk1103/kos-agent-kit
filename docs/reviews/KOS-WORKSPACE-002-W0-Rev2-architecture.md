# KOS-WORKSPACE-002 W0 Rev 2：Architecture lane 只读差异核对

- **Lane：** Architecture（只读，只做差异核对）
- **审阅时刻：** 2026-10-16 15:51 +08:00
- **请求方：** PM agent（原称 iOS开发大师，同一执行线）
- **依据：** Human 2026-10-16 15:28 +08:00 确认的 W0 R-a 处置 `2026-10-15-2305-KW002-W0-Ra-disposition.md`。M-1..M-21 全部按默认。
- **前一轮：** `W0-Ra-architecture.md`（29547 B，sha256 `496c2819f6f27a4e3aec8214bf93aa39d8bfbb1152cc9055e9f36c7d46e09671`），包括 W0Ra-01..15 与 C-1..C-6。
- **基线：** `kos-agent-kit` `main` `bedee83cd65dee5148d6475b5f971de183adf097`。核对方法：
  - 只读 clone `/workspace/kw001/wbrlg-audit/kos-agent-kit`：`HEAD` 与 `origin/main` 都等于该值，工作树干净；
  - `gh api` GET `branches/main` 的 `commit.sha` 等于该值。
- **披露：** 审阅者为 `KOS Architecture Reviewer`（agent id `fcb4dac4-3537-48b6-9d1b-1659f0fe9f9e`），独立于执行线（iOS开发大师 / Executor），受 DoubleShy0N 指派为 Architecture reviewer。如实披露：与执行线共享同一台主机（box）与同一 gh 账号 `shchnk1103`。本报告不自行认定独立性，是否满足 required-independent 由 Human 最终判定。
- **Quality lane：** 本报告未查阅 Quality lane 的任何输出。处置文件与 CM 中写有 Quality 报告的 sha256，本报告只把它当作字符串引用，没有打开该报告。

## 1. 结论

**Pass with conditions。**

- **M 项：** M-1..M-21 全部落实。M-17 有一处措辞的位置不同（见 §4）。
- **前一轮发现与条件：** C-1..C-6 全部满足。W0Ra-01..13 关闭，W0Ra-14、15 不需动作。
- **hunk：** 所有 hunk 都能归到某个 M 项或某项编辑修订，没有无法解释的内容改动。
- **M-8 的 3 项偏差：** 都已复现，都可以接受。
- **CF 方案：** 绑定链是单向的，没有 sha 循环。

本轮新发现 3 项 Minor（W0Rb-01..03），都出在 `PW0-M1` 前置条件的可执行性上。它们会让执行者在正常路径上被迫停下，但不会导致不安全的合并，因为现有条件都是 fail-closed。条件 D-1 见 §7。

## 2. 输入与逐字节核对

| 对象 | 字节 | 行 | sha256 |
|---|---|---|---|
| 处置 `2026-10-15-2305-KW002-W0-Ra-disposition.md` | 20440 | 245 | `e6f3ce1c9b40a40f18a989f19a0749d2649113f2d664efcb86bfdc238e3b9831` |
| Rev 1 tar `KW002-W0-WDOC-drafts.tar` | 61440 | — | `944d595cd8e9afc1512aa1035db714e6a8a5f4937219c9adff2ef14381819195` |
| Rev 2 tar `KW002-W0-Rev2-drafts.tar` | 81920 | — | `e4a1509854d31b3cf085cea00106c9eb410437478656d8e708e1766f78b1696c` |
| PL `2026-10-16-1530-KW002-PL-rev2.md` | 5822 | 39 | `b046622b98e6305147272ca555fa30ff9db272eab3ce3062d924bc80d9bc51ae`（git blob `fcb3dc59901d1e714e1f4f7dfbf9d342f3959ff7`） |
| AS `2026-10-16-1535-KW002-AS-rev2.md` | 11506 | 123 | `2b4ee922e920837b71ad7a4582deb31429b4c9772efcd11730d3f474f9a156f0` |
| AP `2026-10-16-1536-KW002-AP-rev2.md` | 3992 | 48 | `1ccbc79d6634b767c8e94a8e429e64fbb418d08e524e9730cb063b03efc48741` |
| PD `2026-10-16-1537-KW002-PD-rev2.md` | 5895 | 60 | `7abb2c51e0e074dfaefc6e02db689c3c215dafc94e2938242eafb5d4d02e633e` |
| AU `2026-10-16-1538-KW002-AU-rev2.md` | 4640 | 47 | `f969a47ae794f6c1664d7a8fd0c4432db96c03106e11753a63b02e23a13562a7` |
| CM `2026-10-16-1545-KW002-CM-rev2.md` | 18850 | 121 | `f13815761035e6d08a2cf9a1272d8aa181bf56f1e9873996de779bb93cdf701c` |
| WD `2026-10-16-1550-KW002-WD-rev2.md`（参考） | 15834 | 143 | `7c125dfaaaf70f3c26d1c6401a407e102d2c6c0ef41204f81d4e727e930188a1` |
| WA `2026-10-16-1551-KW002-WA-rev2.md`（参考） | 7102 | 84 | `70d67666e5a6bb8847ac0c1586813eee35d845cf0a6e397ff48b5462fdafa7c4` |

- **全部复算。** 上表的 sha256 都由本 lane 重新计算，与派单给出的值一致。CM §1 表中的 5 个值、CM:24 的 plan 字节数、sha256 与 blob、CM:26 中 WD 与 WA 的 sha256，也都与复算结果一致。
- **Rev 2 tar。** 两个 tar 都只解压到 `/workspace/kos-ws-002-review/w0rev2/`。Rev 2 tar 的 8 个成员与 human-seen 中的 `*-rev2.md` 逐字节相同（`cmp`）。
- **Rev 1 tar。** Rev 1 tar 的 8 个成员与 2026-10-15 的 2300–2340 原件逐字节相同，sha 与前一轮报告 §2 一致。Rev 1 tar 不含审计草案 2230，这与 Rev 1 的落库清单一致。
- **时间戳。** 处置文件的 mtime 是 2026-10-15 23:01，确认是 2026-10-16 15:28，确认引用的是完整 sha，所以以 sha 为准。

## 3. 前一轮 ID 的状态

| ID | 状态 | Rev 2 证据 |
|---|---|---|
| W0Ra-01 | 关闭 | PD:42 逐字引用 :222 后半句「merge 时不使用合并时删除分支的选项」，与 `ops/workspace-resources.md:222` 原文一致。例外只适用于 `kos-workspace-002/w0-founding`；前半句不变；不构成先例；W-DOC 落库前其他 PR 一律按 :222 执行。CM:50、AS:116、PD:17 的 outcome 与 CM:106 的原话第 (4) 项都有镜像。CM:50 更正了 Rev 1 中"001 惯例"的说法 |
| W0Ra-02 | 关闭 | PD:38-53 新设条款 `PW0-M1`，PD:40 写出 `merge_authorization_ref`。PD:17 与 AP:17 的 outcome 都写明只有 `PW0-M1`。AS:51、64、106 和 AU:45 都引用该条款 |
| W0Ra-03 | 关闭（残余见 W0Rb-01、02） | PD:46-53 列出 8 项前置条件：head 绑定、CI、Codex、分支占用、未审提交、记录合法、`--repo` 合并命令、合并后核对 |
| W0Ra-04 | 关闭（残余见 W0Rb-03） | CM §1（:16-22）给出 sha 与字节两列；CM §4（:56-65）只允许占位替换；CM:65 规定 `diff -U0` 与对 `H` 的核对。本 lane 把测试值代入后再反向替换，4 份记录的 sha 都回到 CM §1 的值 |
| W0Ra-05 | 关闭 | AS:32 加了 `plan_git_blob`。实测 `kos_plan_check --lifecycle` exit 0（见 §5） |
| W0Ra-06 | 关闭 | AP:27、PD:27、AU:36 的 Status 都只写最终值。实测 scratch-root 只报 `[KOS2006]` |
| W0Ra-07 | 关闭 | CM:24 定义为"全部字节到 EOF"，并给出 5822 B 与 sha、blob，已复算一致。Rev 1 的值声明作废 |
| W0Ra-08 | 关闭 | CM:51、PL:16、AS:53、AU:47 写明兜底（例外名单第 1 或第 2 类）。PL 的 W0 Exit 写了"待完成" |
| W0Ra-09 | 关闭 | CM:48 的查询加了 `--base main` 并断言恰好 1 条，列出权威字段。PD:53 写明不自行恢复、`refs/pull/<N>/head`、恢复须 Human 单独授权 |
| W0Ra-10 | 关闭 | CM:52 与 AU:44 写明 clone 将新建、不建 worktree、不安装工具，并列出 GitHub 写入白名单。AU:20、43 写明起草路径为 box 路径，并说明 WD、WA 现有版本的性质。AU:21 增加了 `worktree`、`tool_or_runtime_install` 等 token（`ops/contract-registry.md:241` 允许）。AU:45 写明不授权本地分支删除 |
| W0Ra-11 | 关闭 | PL:21 中 W4 的 Entry 加了 W3 closeout 与第七节（:299 起）；PL:22 中 W5 改为独立授权；PL:23 中 W6 的 Entry 改为 W4 closeout，与 AP"远端最后"一致 |
| W0Ra-12 | 关闭（WD 参考；观察见 W0Rb-05） | WD:43 与 WD:140 删去了"分支保护"的依据，改为 (i)–(iv)。WA:33-39 的 WD-3 同步 |
| W0Ra-13 | 关闭（WD 参考；观察见 W0Rb-04） | WD:99-100 补列 `_ledger_assignment`、`evaluate_ledger_row` 与 parity 用例。WD:118 的 V-WDOC-11 同时断言 schema 与 evaluator。WD:128 规定 `R`→`H` 只允许新增 `docs/reviews/` 文件 |
| W0Ra-14 | 不需动作 | — |
| W0Ra-15 | 不需动作（更正本 lane 一处） | 前一轮称 `kos-2.1-operational-maturity.md:18-19` 引文准确。复核后发现第 18 行是空行，引文实际在 :19-20。M-18 的更正（CM:42、CM:51）正确 |

| 条件 | 状态 | 证据 |
|---|---|---|
| C-1（:222 例外） | 满足 | PD:42、PD:17、CM:50、CM:106 第 (4) 项 |
| C-2（条款载体） | 满足 | PD:38-53、PD:17、AP:17、AS:106、AU:45 |
| C-3（前置条件） | 满足 | PD:46-53。Codex 与本地分支的两个裁定点已由 15:28 按默认确认（处置 M-3、M-15）。可执行性残余见 W0Rb-01、02 |
| C-4（字节绑定与变换） | 满足 | CM §1、§4、§8；AP、PD、AU 的 Status 为最终值 |
| C-5（plan_git_blob 与验证） | 满足 | AS:32；PL:16；CM §7，复现结果见 §5 |
| C-6（阶段顺序等） | 满足 | PL:21-23；CM:24、48、51、52 |

## 4. M-1..M-21 落实核对

| M | 落实 | 证据 |
|---|---|---|
| M-1 | 是 | PD:38-40、PD:17、AP:17、AP:28、AS:51、AS:64、AS:106、AU:45。AU:21 保留 `merge` 与 `remote_branch_delete` |
| M-2 | 是 | PD:42、CM:50；CM:50 更正了 Rev 1 的 :62 |
| M-3 | 是 | PD:44-53。合并命令带 `--repo` 在 clone 外运行，本地分支保留（PD:52） |
| M-4 | 是 | CM §1、§4、§8；4 份记录第 1 行都没有注释；CM:39-40 写明各报告所审的输入 |
| M-5 | 是 | AP:27、PD:27、AU:36；CM:14 |
| M-6 | 是 | AS:31-32、PD:16、AU:17 都写实值，PL 没有占位 |
| M-7 | 是 | CM:24 |
| M-8 | 是 | PL:16、CM §7（:77-94），偏差见 §5 |
| M-9 | 是 | AS:51、CM:49 |
| M-10 | 是 | AS:84、PD:36、WD:64-69，与审计草案 :263 的 4 类一致 |
| M-11 | 是 | PL:17、PL:35、AS:62；WD:9、31、49、51、53、88、109-110、125 |
| M-12 | 是 | AS:62、AP:15、PD:15、CM:9、CM:73 |
| M-13 | 是 | CM:51、PL:16、AS:53、AU:47。AU 只写了第 2 类，见 W0Rb-06 |
| M-14 | 是 | CM:48、PD:53 |
| M-15 | 是 | CM:52、AU:43-44、AS:18、AS:73、AS:116 |
| M-16 | 是 | PL:21-23 |
| M-17 | 是，措辞位置不同 | AU:21 加了 6 个 token。"W0 不建台账"写在正文 AU:45，没有写进 envelope 的 `scope`（AU:20）。语义等价，不影响校验 |
| M-18 | 是 | CM:42（审计 :248 的勘误）、CM:51（:19-20 全文） |
| M-19 | 是 | AP:45、AP:47。审计草案按原字节落库，所以"spec 不落库"的说明写在 AP 中 |
| M-20 | 是（参考） | WD 与 WA 的修订见 §6 |
| M-21 | 是 | CM:74、AS:76 |

## 5. M-8 的三项实测偏差：复现与判断

**复现环境。** 用 `git clone --no-hardlinks` 从只读 clone 克隆到 `w0rev2/k`。只读 clone 里没有写入，scratch 中 `HEAD` 为 `bedee83`。按 CM §2 放入全部 13 个文件，其中 CF 与 4 份报告用占位文件。占位值为：`<确认后写入时刻>`=`2026-10-16T16:00:00+08:00`，`<确认时刻>`=`2026-10-16T15:59:00+08:00`，`<确认原话>`=`TESTCONFIRM`，`<…>`=CM sha。所有命令以 `python3 -B` 运行，设 `PYTHONDONTWRITEBYTECODE=1`，`TMPDIR=/dev/shm/w0rev2-tmp`（用后已删除）。

| CM §7 项 | 本 lane 实测 | 与 CM 一致 |
|---|---|---|
| 1 scratch-root | exit 0，`pass`，`[KOS2006]` | 是 |
| 2 lifecycle | exit 0，2 条 KOS3418，`approved: true`，`bound`，AUTH 链 exit 0；不加 `--accept-proposed` 时 exit 2 | 是 |
| 3 ledger | `--consistency` 与 `--closeout` 都 exit 1，诊断为 KOS3418（environment-reservation）、KOS3418（planning）、KOS3113 `ledger_missing`。对照：001 的 `--consistency` exit 0，只有 KOS3418 | 是 |
| 4 tests | 在 `/workspace` 上 386 OK；`git diff --check` 无输出 | 是 |
| 5a/5b/5e | `[KOS2006, KOS2437]`、`[KOS2006, KOS2293, KOS2296]`、`[KOS2006, KOS2243]`，exit 都是 0 | 是 |
| 5c | 改动 1 个字节（无论在中间还是 EOF）：exit 2，出现 KOS3306 `revision_treated_substantive`，`classification: substantive` | 是 |
| 5d | exit 2，KOS3403 | 是 |
| 6 | 反向替换后 4 份记录的 sha 等于 CM §1，PL 与 §1 逐字节相同 | 是 |

**偏差 1：** 期望的"KOS3113"实际是"KOS3418 ×2 + KOS3113"。**可接受。**

- `scripts/kos_workspace.py:83` 把 KOS3418 定为 `EXIT_PASS` 的提示：只要带 `--accept-proposed` 读取 `1.0-proposed` 的扩展，就会出现。002 有两个这样的扩展（AS:26、AS:28），所以是 2 条。
- KOS3113 定为 `EXIT_BLOCKED`（:117），这才是 exit 1 的来源。002 没有台账是设计选择（CM:49、AS:51）。
- CM:85 已经把期望改写为精确集合，符合"期望 = 实测"的做法。
- 附带后果：W-DOC 启用台账之前，`--closeout` 对 002 也是 exit 1。这本身就说明 002 不能在 W0 状态下 closeout，与 AS:100 一致。

**偏差 2：** PL 改 1 个字节报 KOS3306 substantive（exit 2），而不仅仅是"不再 bound"。**可接受，而且更严格。**

- `scripts/kos_plan_check.py:258-276` 的逻辑是：sha 与 blob 都不等，而且 Decision 中没有记录新 digest 的确认时，就判为 `substantive` 并报 `revision_treated_substantive`，退出码为 `EXIT_UNKNOWN`（`kos_workspace.py:138`）。
- 这符合 `ops/planning-lifecycle.md:58-65`："确认前，依赖该文件 digest 的绑定视为 `UNKNOWN`"。
- 处置 M-8 的期望"不再 bound，exit ≠ 0"被满足。CM:89 写出了精确的 token。

**偏差 3：** `tests/run.sh` 必须在 `/workspace` 上运行。**可接受。**

- `mount` 显示 `/dev/shm` 挂载为 `noexec`。
- 本 lane 在 `/dev/shm` 中分别跑了含 002 文件的副本和 `bedee83` 原始导出副本，都恰好失败 3 个：`test_fix1_cleanup_script_is_executable`、`test_fix1_token_set`、`test_kos_lease_tool_guard`。
- 同一套文件在 `/workspace` 上 386 OK。所以失败来自文件系统的执行权限，与 002 的文件无关。
- 这条要求不与"`TMPDIR` 放在 `/dev/shm`"冲突：本 lane 两轮都把 `TMPDIR` 设在 `/dev/shm`，只要仓库本身在 `/workspace`，结果都是 386 OK。新建的 clone 位于 `/workspace/kw001/kw002-work/` 下，所以满足这一要求。hosted CI 不受影响。

## 6. 重点项

### 6.1 `PW0-M1`（PD:38-53）与 :222 例外

- **条款要素齐全：**
  - 引用形态为 Decision ID + 条款 ID（PD:40）；
  - 对象唯一：head 为 `w0-founding`、base 为 `main` 的唯一 PR；
  - 执行者点名；
  - 任一前置条件不满足，就不合并、不删除（PD:44）；
  - 合并后不符时停止，不重试，不恢复（PD:53）。
- **:222 例外：**
  - 明示：逐字引用后半句；
  - 有界：限定为一个已命名、未登记的分支，与条款对象"唯一 PR"一起把范围限到恰好一个 PR；
  - 非先例：PD:42 写明"不构成先例"，并规定在 W-DOC 落库前其余 PR 按 :222 执行；
  - 前半句"清理工具永不删除远端分支"保留。删除由 `gh pr merge` 执行，不由 cleanup 工具执行，所以与前半句不冲突。
- 本 lane 认为 C-1 已满足。

### 6.2 `gh pr merge --repo … --squash --delete-branch --match-head-commit` 的行为

box 上是 gh 2.46.0（`/usr/bin/gh`，Debian 2.46.0-3）。本 lane 核对了该版本的源码 `pkg/cmd/pr/merge/merge.go`（tag v2.46.0），结论如下：

- **本地分支。** `opts.CanDeleteLocalBranch = !cmd.Flags().Changed("repo")`。只要带了 `--repo`，就不会检查也不会删除本地分支，与当前目录无关。`localBranchExists` 同样以这个值为前提。PD:52 要求在 clone 外运行，这是额外的保险，没有坏处。
- **不需要本地 checkout。** 带 `--repo` 时必须给出 PR 号。`warnIfDiverged` 在 `SelectorArg != ""` 时直接返回，所以整个过程不读本地 git。用 `--squash` 加 `-d` 之后也不会弹出交互提示。
- **head 绑定。** `--match-head-commit` 作为 `expectedHeadOid` 传给 GraphQL merge，由服务端拒绝 head 不等的合并。
- **远端删除。** 合并成功之后，客户端再按分支名调用 `api.BranchDeleteRemote`。这不是"比较后删除"的原子操作。HTTP 422 会被吞掉，并照样输出 "Deleted remote branch"。所以 gh 的输出不能作为删除证据，只有 PD:53 的只读核对（404 加上 `head_ref_deleted`）才算数。PD 已经这样规定。
- **CI 不由平台把关。** `main` 未受保护（`gh api` GET 返回 `protected: false`）。CI 失败时 PR 的 `mergeStateStatus` 是 `UNSTABLE`，gh 不会因此拒绝合并。所以 PD:47 的 CI 核对是唯一的 CI 门槛，必须由执行者严格执行。
- **仓库设置。** 仓库的 `squash_merge_commit_message` 为 `COMMIT_MESSAGES`，`delete_branch_on_merge` 为 `false`。平台不会自行删除分支，后来对 PR 描述的编辑也不会进入 squash commit。

**判断：** 只删远端、保留本地分支的做法安全可行。CI、分支占用（PD:49）、未审提交（PD:50）、合并后只读核对（PD:53）四项写法正确。Codex 与 `H` 的定义有可执行性问题，见 W0Rb-01、02。

### 6.3 CF 方案与绑定链（CM §8，:96-106）

**单向性成立。** 链条是：§1 的文件 ← CM ← 差异核对报告 ← CF/原话 ← 落库记录。

- CM 不含自身 sha，也不含报告的 sha，只有 `<QD sha256>`、`<AD sha256>` 两个占位。
- 本报告引用了 CM 的 sha，这指向上游，不构成循环。
- 记录里的 `<…>` 和 `<确认原话>` 在落库时才填，所以记录在 §1 中的字节不依赖下游。
- 本 lane 用测试值实测：反向替换后，4 份记录的 sha 回到 CM §1 的值。注意替换顺序：必须先还原原话，再还原 CM sha，因为原话本身也含 CM sha。CM §4 规定的是正向代入后比对，这个方向没有顺序问题。

**Human 实际确认的内容：** CF 中的原话，也就是 CM:106 的模板，把 `<CM sha256>` 填成 `f13815761035e6d08a2cf9a1272d8aa181bf56f1e9873996de779bb93cdf701c`，再填入两份 Rev 2 差异核对报告的 sha。这段原话直接绑定：

1. CM Rev 2 的字节，由 CM 间接绑定：
   - §1 中 AS、AP、PL、PD、AU 的落库形态（因此也包括 PD 里 `PW0-M1` 的全文）；
   - §4 的变换规则、§7 的期望、§8 的流程；
   - 审计草案的 sha（CM:8）；
2. W0 的两份报告；
3. 处置文件；
4. Rev 2 的两份差异核对报告；
5. 原话中的动作 (1)–(4)。

**不由原话绑定的内容：** CF 文件自身的字节（CF 中的 sha 表只供核对）、WD/WA（按设计只是参考），以及 Codex 与本地分支裁定的文字。后两项已经通过处置文件的 sha 以及 PD 中的 `PW0-M1` 间接绑定。

**残余：** CM §4 和 PD:50 的机械核对只覆盖 §1 的 5 个文件，没有覆盖原话中其余 sha 的落库文件，见 W0Rb-03。另外，CM 原话模板中没有 ASCII 双引号，嵌入 AP、PD 的 JSON 字符串时是安全的。

### 6.4 M-13、M-14、M-16

三项都已落实，见 §4。M-16 的新顺序是 W3 → W4 → W6，与 AP 的"远端最后"一致。W5 仍以 W2 closeout 为 Entry，但改为独立授权，不再借用已消费的 AUTH。

### 6.5 WD/WA（仅参考，观察，不作正式结论）

- **W0Ra-12。** WD:43 的 (i)–(iv) 不再以分支保护为依据，这是正确的。但 (i)"平台在合并时删除的正是被合并 PR 的 head ref"不够准确。按 §6.2，删除是 gh 客户端在合并之后按分支名发出的单独请求，不是平台的原子语义，所以谓词 5 想要防的竞态仍然存在（参见 `ops/workspace-resources.md:217-220`）。观察见 W0Rb-05。
- **W0Ra-13。** WD:99-100、118 补齐。WD:128 的 `R`→`H` 规则（`git diff --name-status R H` 只允许新增 `docs/reviews/`）是好的做法，W0 的 `PW0-M1` 可以借用，见 W0Rb-02。
- **V-WDOC-12（WD:119）。** 它要求 `--reconcile --discover-prefix` 只在未登记的 head 合并后仍存在时才报 `unregistered`。但 WD:95 写的是 `--discover-prefix` 的行为不变，而现行实现（`scripts/kos_ledger_check.py:318-388`）会把前缀下任何"存在但未登记"的 ref 报为 `resource_unregistered`，包括 open PR 的 head。两处互相矛盾，见 W0Rb-04。

## 7. 新发现

### W0Rb-01（Minor）Codex 没有在 PR 打开时自动审阅的情况，没有执行路径

- **证据。**
  - PD:48 和 CM:69 只写了"打开时通常会自动审阅；打开之后若有提交，就发 `@codex review`"。
  - AU:44 和 CM:52 把 `@codex review` 限定在"按 `PW0-M1` 第 3 项"发出。
  - 实测（`gh api` GET search）：`commenter:chatgpt-codex-connector[bot]` 只命中 #27–#37 共 10 个 PR，最后一个是 #37（创建于 2026-10-10 16:52 +08:00）。#38 到 #50 连续 13 个 PR 都没有 Codex 活动。
- **分析。** 最可能的情况是：立项 PR 打开后既没有 Codex 审阅，也没有新提交。这时第 3 项既不允许发 `@codex review`，也没有说明要停下来，"已核对"就会变成空核对。用户的规则要求核对 Codex，并且对未审的内容注明"未经审阅"；现在的文本没有"注明未经 Codex 审阅"这条出口。
- **建议。** 第 3 项增加一条：PR 打开后 30 分钟内没有出现 Codex 审阅，就对 `H` 发一次 `@codex review`，再等最多 30 分钟。仍然没有审阅时，停下交 Human。Human 可以裁定在 PR 描述与 History 中写"`H` 未经 Codex 审阅"后合并。AU:44 与 CM:52 的白名单同步。

### W0Rb-02（Minor）`H` 的定义与"lane 核对的 head"无法同时满足

- **证据。**
  - PD:46 规定打开时记下 `H`，合并时 head 必须仍为 `H`，且等于"两条 lane 与 Human 所核对的 head"。
  - PD:48 允许"每个新 head"发 `@codex review`。
  - PD:50 要求 commits 等于"两条 lane 与 Human 核对的列表"。
  - CM:65 写的是"一条 lane 或 Human"。
  - AS:116 写的是"PR 打开时的 head `H`"。
  - CM:40 规定两份 Rev 2 差异核对报告随 PR 落库，所以 lane 交付报告时 PR 还不存在，lane 不可能事先核对 `H`。
- **分析。**
  - 按字面，打开 PR 之后的任何提交（包括修复 Codex 建议的提交）都会让第 1 项不成立，只能停下交 Human。第 3 项中"每个新 head"那一支就成了无法执行的死分支。
  - "两条 lane"与"一条 lane 或 Human"互相矛盾。
  - 打开 PR 之后由谁、何时、对什么做 head 核对，结果写在哪里，都没有规定。
  - 这些缺口都是 fail-closed，不会导致不安全的合并，但正常路径上也可能走不通。
- **建议。** 采用 WA:34 的 `R`/`H` 写法：
  - `H` 是合并时的最终 head；
  - 只要出现新提交，就要对新的 `H` 重新满足第 2、3、5、6 项；
  - 打开 PR 之后，由一条 lane（或 Human）对 `H` 做一次只读核对，核对内容是落库 diff 与 CM §2 文件清单；
  - 核对结果写进 PR 描述，统一为"一条 lane 或 Human"。

### W0Rb-03（Minor）机械核对没有覆盖原话中其余 sha 的落库文件，也没有核对文件清单

- **证据。**
  - CM:65 与 PD:50 只核对 CM §1 的 5 个文件。
  - 原话（CM:106）还绑定了：CM、两份 W0 报告、处置文件、两份 Rev 2 报告。CM:35-40 另外规定了审计草案与 CF 的落库。
  - 没有任何前置条件核对 `origin/main...H` 的变更清单是否恰好等于 CM §2。
- **建议。** 第 5 项扩展为三条：
  - 落库后的 `docs/product-decisions/human-seen/` 下的审计草案（`ea9c3458…1730`）、CM（`f1381576…701c`）、处置文件（`e6f3ce1c…9831`），以及 `docs/reviews/` 下的 4 份报告，sha256 都等于原话或 CM 中的值；
  - `git diff --name-status origin/main...H` 恰好是 CM §2 的 13 个新增文件，没有 M 或 D；
  - CF 原字节落库。

### W0Rb-04（Note，WD 参考）V-WDOC-12 与"`--discover-prefix` 行为不变"互相矛盾

- **证据：** WD:95、WD:119；`scripts/kos_ledger_check.py:318-388`。
- **建议（W-DOC 轮）：** 选一个改：
  - 让 `--discover-prefix` 在 `w-doc-1` 下结合 PR 查询，不报 open PR 的 head；
  - 或者改写 V-WDOC-12 的期望。

### W0Rb-05（Note，WD 参考）条件 (i) 不是平台的原子语义

- **证据：** WD:43 的 (i)；gh v2.46.0 的 `deleteRemoteBranch` 在合并后按分支名发出单独的 DELETE 请求，并且吞掉 422（§6.2）。
- **建议（W-DOC 轮）：** (i) 改写为"合并后由客户端按名删除"。再加一条：仓库 activity 中该次删除的 `before` 等于 `H`，参照 `ops/workspace-resources.md:218-220`。查不到时按同一节的规定处理。

### W0Rb-06（Note）其他

- AU:47 的消费兜底只写了第 2 类，而 AS:53 与 CM:51 写的是第 1 或第 2 类，并且包括"到期"。到期时 AUTH 自然失效，不需要消费，所以不矛盾。但 W-DOC 如果停滞而没有任何 Decision，就没有第 2 类记录可以承载这些事实，只能等到第 1 类。建议在 AU:47 中写成与 AS:53 相同的措辞。
- PD:40、47、52、53 中的 `<N>` 是 PR 号的符号，不是 §4 的占位，落库时保持原样。CM:14 说"只保留 §4 列出的占位"，机械扫描尖括号时会误报，建议在 CM §4 下加一句说明。
- Rev 1 的草案与 Rev 1 CM 不落库（CM §2）。所以已落库的两份 W0 报告所引用的 Rev 1 行号与 sha，在仓库内无法复核，只能依靠 box 上的 Rev 1 tar（`944d595c…9195`）。可以考虑把 Rev 1 tar 的成员一并原字节落入 human-seen，或者在 History 中写明这一点。

## 8. diff hunk 分类（Rev 1 → Rev 2）

`diff -U3` 的 hunk 数，本 lane 实测为 PL 1、AS 7、AP 4、PD 3、AU 3、CM 1、WD 8、WA 4，与 CM 附录（:110-119）完全一致。下面按 `-U0` 逐个归类。

| 文件 | -U0 hunk | 归类 |
|---|---|---|
| PL | 8 | -1：删注释（M-7）；-4：引用 CM（编辑）；-10：条款可解析（M-1）；-17,2：W0 行（M-1、M-8、M-13）与 W-DOC 方向（M-11）；-22,3：W4、W5、W6（M-16）；-29：默认值加 22:41（M-12）；-35,2：Expected resources（M-11、M-15）；-40：Revision log（编辑） |
| AS | 13 | -1：注释（M-4）；-19：executor（M-15）；-32：sha 与 blob（M-6）；-51：non-claims（M-1、M-9）；-53：合并后事实（M-13）；-60,2：Authority 输入与确认文本（M-12、M-4、M-1）；-70：执行者（M-15）；+76：独立性（M-21）；-79：Q3 (d)（M-10）；-96：Stop Condition（M-3）；+106：frontier（M-1）；-110：History（M-2、M-3、M-4、M-15）；+121：Related records（M-4） |
| AP | 6 | -1：注释（M-4）；-16：decision_source（M-4、M-12）；-18：outcome（M-1）；-28,2：Status 与 non-claims（M-5、M-1）；-46：spec 引用（M-19）；+47：spec 说明（M-19） |
| PD | 5 | -1,2：注释与标题（M-4、M-1）；-9：title（M-1）；-16,3：decision_source、scope、outcome（M-12、M-4、M-6、M-1、M-2）；-28,2：Status 与 non-claims（M-5、M-1）；-37：默认值注明（M-10）与新的 `PW0-M1` 节（M-1、M-2、M-3、M-14、M-15） |
| AU | 6 | -1：注释（M-4）；-18：binding（M-6）；-21,2：scope 路径（M-15）与 exclusions（M-17）；-37：Status（M-5）；-44,2：授权范围、执行范围、不授权（M-15、M-1、M-17）；-47：消费兜底（M-13） |
| CM | 18（`-U3` 为 1 个，全文重写） | 只有空行和少数标题行与 Rev 1 相同，其余逐节对应：§1（M-4、M-7、M-15、M-20）；§2（M-4、M-18）；§3（M-2、M-9、M-13、M-14、M-15、M-18）；§4（M-4）；§5（M-1、M-3、M-14）；§6（M-12、M-21）；§7（M-8，包括环境说明）；§8（M-4）；附录。CM:5 新增"15:31 `git fetch` 后仍为 bedee83"，属于事实更新，本 lane 已复核 |
| WD | 17 | -1：Rev 0→1（编辑）；-3：性质（M-15）；-9：目标（M-11）；-31、-49、-51、-53：§2.3 与 T0、T2、T4（M-11）；-43：谓词替代（W0Ra-12）；-66,2：4 类（M-10）；-86：定稿（M-11）；+99,2：§5（W0Ra-13）；-105,2：V-WDOC-2、3（M-11）；-114：V-WDOC-11、12（W0Ra-13、M-11）；-120：S1（M-11）；-123：`R`→`H` 与 Codex（W0Ra-13）；-128：Exit 改为 1..12（随 V-WDOC-12）；-135：风险（W0Ra-12） |
| WA | 4 | -3：性质（M-20、M-15）；-23：outcome（M-20）；-33：WD-3 的前置条件（W0Ra-12、13）；-78：确认原话草案（M-20） |

没有无法归类的内容改动。

## 9. 条件

- **D-1（W0Rb-01、02、03）：** 在 Human 确认 CF 之前，二选一：
  - 出一个 Rev 3，只改 PD 的 `PW0-M1` 第 1、3、5 项，以及 CM:52、65、69 与 AU:44 的对应措辞，然后由两条 lane 做一次很小的差异核对；
  - 或者 Human 书面裁定在 Rev 2 下照 fail-closed 执行：打开 PR 后有任何新提交，或者没有出现 Codex 审阅，一律停下交 Human。

按 CM:104，确认 Rev 2 的 CF 之后就不能再改 Rev 2。所以第二条路要在确认 CF 之前另外记录。

W0Rb-04..06 不构成条件。

## 10. Non-claims

- 审阅者为 `KOS Architecture Reviewer`（agent id `fcb4dac4-3537-48b6-9d1b-1659f0fe9f9e`），独立于执行线（iOS开发大师 / Executor），受 DoubleShy0N 指派为 Architecture reviewer。如实披露：与执行线共享同一台主机（box）与同一 gh 账号 `shchnk1103`。本报告不自行认定独立性，是否满足 required-independent 由 Human 最终判定。
- 本报告未查阅 Quality lane 的任何输出。
- 本报告只核对 Rev 1→Rev 2 的差异和 M 项的落实，不是对 W0 的全面复审。对 WD/WA 只作观察，不下正式结论。
- 本报告不是 Decision，也不是 AUTH。它不授权开分支、push、开 PR、`@codex review`、merge 或任何删除。
- 本 lane 只做了只读操作：
  - `gh api` 只用 GET；
  - 只读 clone 上只执行了 `rev-parse`、`status`、`log`、`archive`，以及作为克隆来源的读取；
  - `/workspace/kw001/` 下没有改动任何文件，也没有接触 `/workspace/kw001/kos-agent-kit`；
  - 所有验证都在 `/workspace/kos-ws-002-review/w0rev2/` 进行，Python 以 `-B`、`PYTHONDONTWRITEBYTECODE=1` 运行，`TMPDIR` 设在 `/dev/shm`，用后已删除。
- gh 行为的判断依据是 gh v2.46.0 的公开源码与 box 上的 `gh pr merge --help`，本 lane 没有实际执行任何合并。

## 已授权 / 待授权 / Blocker

- **已授权：** 本 lane 对 W0 Rev 2 做只读差异核对（PM agent 派单；依据 Human 2026-10-16 15:28 +08:00 对处置的确认）。W0 的立项、AUTH-KOS-WORKSPACE-002-PLAN、新建 clone、开分支、push、开 PR、`@codex review`、merge 与分支删除，都还没有被授权。
- **待授权：**
  - D-1 的处理方式：Rev 3，或 Human 对 fail-closed 执行的书面裁定；
  - 之后 Human 逐字确认 CF 中的原话。原话绑定 CM `f13815761035e6d08a2cf9a1272d8aa181bf56f1e9873996de779bb93cdf701c`（如出 Rev 3 则用新值）以及各报告的 sha，内容是：
    - 接受 Approach 与 Plan；
    - 命名 reviewer；
    - 签发 AUTH-KOS-WORKSPACE-002-PLAN；
    - 由 agent `工程师` 新建 clone、开立项 PR，并按 `PW0-M1` 执行 squash-merge 与合并时删除远端 head（`ops/workspace-resources.md:222` 后半句的一次性例外）。
- **Blocker：** 无。
