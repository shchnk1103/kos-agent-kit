# KOS-WORKSPACE-001 R2 S5 合并后 Quality 核验报告

| 项 | 内容 |
|---|---|
| reviewer_ref | KOS Quality Reviewer（独立、只读 Quality lane；agent `a5c8e452-45a6-436f-bd24-be2a3668c72d`） |
| 性质 | R2 S5（kos-cleanup，PR #23）合并后独立 Quality 核验，含 S5-C-1..10 条件核对 |
| 被审对象 | squash `bc429c4e668ccf0caa24157044635e1ab63f7338`（单 parent `1b8aa1ce7e90777efed789f5c0f0a4aa01474161`，提交时刻 15:39:30 +08:00）；PR 最终 head `3db47c2e320119e6a0402f22244d2fc93f61941b`（树与 `bc429c4` 相同）；13 个文件，+3128 / −15 |
| 基线 | `1b8aa1c`（S4 squash）→ `bc429c4`；冻结路径另对 `d68d1d6` 比对 |
| 日期 | 2026-10-01（Asia/Shanghai，+08:00）；本报告取数截至约 16:00 +08:00 |
| 取数方式 | `git fetch` + `git archive` 到 scratch；`gh api` GET（pulls/23、commits、check-runs、actions runs/jobs、job 日志 6 份、activity、branches、issues/22 events、issues/23 timeline）；在本地用 3 个解释器跑全套；在 scratch 副本中复现执行方的 17 个变异，并另做 63 个变异；validator 与 dogfood 在 scratch 中运行 |
| `.pyc` 规则 | 本审阅的所有 Python 命令都在 `PYTHONDONTWRITEBYTECODE=1`（shell 级 export）下运行，并显式带 `-B`（`tests/run.sh` 内的 `python3` 依靠该环境变量）。结束时核对：15:42 之后，uv 解释器目录、`/usr/lib/python3.13`、`/usr/lib/python3/dist-packages`、`~/.local/lib` 下新写入的 `.pyc` 均为 0 |
| 证据等级 | 平台 GET 原文 + 本地复现；执行方证据只作对照，不作依据 |
| 没能核验 | ① Human 14:54 的回复只见于执行方 History 的逐字引语（编排方转述），本审阅无法看到聊天原文；② websockets 安装的归属只能做间接佐证（`/tmp/qq-scan-1234.json` 的 mtime 为 12:35:35），不能直接归因；③ Architecture S5 报告尚不存在 |
| 独立性 | 不接受 Decision、不消费 AUTH，不改仓库与 `/workspace/kw001/*`；Architecture 报告只核 hash |

## §1 结论

**Bounded Pass with conditions.**

- **合并与 CI：** PR #23 已 squash 合并。最终 head `3db47c2` 上的全部 check（GitGuardian、3.10、3.12，各 199 tests）都在合并（15:39:30）之前结束。push run 也是绿的，两个 action pin 未变。
- **本地测试：** 在 `bc429c4` 上，3.10.21 / 3.12.14 / 3.13.5 都是 `Ran 199 tests` OK。
- **执行方的变异：** 17 个变异我全部复现，17/17 被杀死。
- **我的变异：** 63 个变异中 38 个被杀死，25 个存活。其中 6 个是等价变异或只影响 token，其余 **19 个是有意义的存活**，集中在删除路径守卫上：git 探针失败时的处理、`--trigger` 必填、host、24h 判定用 ctime、多层后代、真实 git 的 worktree 格式等。代码本身是正确的，但测试没有锁住这些行为。记为 S5-Q-01（Medium）。
- **S5-C-1..10：** 全部满足，C-9 附一条 Info 级的环境副作用。
- **记录：** 161 个 ID，open 0；RES-13 删除、T3 与写回都在期限内。
- **新 finding：** 1 条 Medium、2 条 Low、6 条 Info。没有违反安全规则的项。
- **S6 开始不被阻断。** S5-Q-01 指向 L-01 清理工具（台账规则的实现）。按 D-13 (a)，在 M-03 处置前，R2 AUTH 对 S6 merge 为 `UNKNOWN`。

## §2 S5-C-1..10 状态

| 条件 | 状态 | 证据 |
|---|---|---|
| C-1 补记 S4 的 check | **满足** | History 15:16 条目的表格列出 5 个 PR 提交的 run / job / GitGuardian、squash `1b8aa1c`（`--match-head-commit 5a74d66…`，未带 `--delete-branch`）以及 push run `36823928363`。与我 S4 报告中的 ID 逐一相符 |
| C-2 RES-13 `pr_ref` | **满足** | `head_sha` `5a74d66…`、`merge_commit` `1b8aa1c…`。来源是 pulls/22、activity `45107056262` / `45113041721` 和分支 GET，原文在 `s5-work/res13/`（`pull22.json`、`branch_pre.txt`、`act_pre.json`）。我自己 GET 了 activity，结果一致 |
| C-3 RES-13 删除 | **满足** | ① `res13/do.sh` 用的是 `git push origin --delete refs/heads/kos-workspace-001/r2-s4-plan-check`，没有 force，rc 0，时间 15:33:34–35。② 依据是 §7.4 人工核对（pre.py `fail= 0`）。辅助的 `--branch-delete-check` 在删除前（15:33:23）exit 0、`executed: false`，6 个谓词全部 pass；删除后 `activity_check: verified`。③ 我自己 GET 复核：分支 404；activity `45118833144` 为 `branch_deletion`，before `5a74d669821b…`，07:33:35Z = **15:33:35 +08:00**；`head_ref_deleted` `32231164367`（15:33:36）。④ 删除发生在 `d7f106c` 全部 check 绿（15:32:47）之后、合并之前。⑤ T2：写回在 `3db47c2` 中，15:39:30 合并，距删除约 6 分钟 |
| C-4 T3 | **满足** | `reconcile-post2.json` 显示 15:35:17–25 exit 0，14 行（RES-1..14）都是 `drift: none`（RES-1 与 RES-14 为 present），只有 info token。RES-13 平台创建时刻 12:43:05 已记录。15:39:30 合并，早于期限 2026-10-02 14:16:43 |
| C-5 AUTH 消费与 klc 冻结 | **满足** | `AUTH-…-S4-LEDGER-FIX` 的 envelope 中 `status` 与 `consumption_state` 都是 `consumed`，Current Status 已同步，追加的说明引用了 PR #22 / `1b8aa1c`（该文件 diff 为 +9/−4，只改了这些字段）。`kos_ledger_check.py`、`test_kos_ledger_check.py`、`kos_ledger_*.json` 对 `1b8aa1c` 零差异 |
| C-6 S4 finding 处置 | **满足** | 我重数：从 §6 追加 3 起有 164 行、**161 个不同 ID**（重复的只有 R2S3-05/06 与 S3-Q-02 的设计更新行），每个 ID 的最后一行都不是 open。S4-Q-01..11 各出现一次（L716–726）。S3-Q-02 补注了 carried（S7），S3-Q-04 / S3-Q-06 指定 S7 承接（L730–732）。处置在 `d7f106c`（15:30:35）中完成，早于 RES-13 删除和合并 |
| C-7 Human 追认 | **满足** | History 14:54 条目逐字记载了 Human 回复（“按第 1 节默认建议处置 D-A 至 D-F……”），D-A（3.13）与 D-C（supplement）都被接受。D-B 有执行方声明，Human 采纳了 (i)–(iii) |
| C-8 范围 | **满足** | ① diff 包含 S5 文件列 5 个、W 2 个、SUPP-1 第 5 / 6 项涉及的 5 个，另加 S4 AUTH 文件（依据 1310 §3 与 [H5] §2、§4，已披露）。② 我自己复现 `--assignment-diff --step S5 --supplement SUPP-1 --base 1b8aa1c --head bc429c4`：exit 1，**唯一越界路径是 `docs/authorizations/KOS-WORKSPACE-001-R2-S4-ledger-fix.md`**，另有 3 条 info；不带 supplement 时报 8 条。③ S4-Q-04 的两个盲点已有人工核对记录。我也自己核了：只用了 SUPP-1；`docs/reviews/` 与 `human-seen/` 下状态为 A 的只有 3 份新文件，状态为 M 的只有处置记录和 review 索引，二者都是字节前缀扩展。④ L346（现 L368）已同步。⑤ S3 / S4 交付文件、S2 schema 与测试、冻结路径都是零差异；`tests.yml` 仍按 SHA 固定 |
| C-9 清理安全与环境 | **满足（附 Info）** | ① 测试中的 `--apply` 全都在 `tempfile.TemporaryDirectory` 里的 fixture 世界中运行（仓库是临时的，`origin` 是本地 bare 仓库）。唯一用真实探针的 `kc.main(... "--apply")`（L768）因为缺参数，在任何动作之前就返回了 64。② 执行方 clone 只有一个 worktree，`/workspace/kw001/wt-*` 不存在。③ 没有安装任何东西；`.pyc` 副作用见 S5-Q-04 |
| C-10 判读与证据 | **满足** | ① 执行方的 `registration.json`：exit 1，`registered_in_first_commit: true`，`rows_on_default` **13**（当时 main 为 `1b8aa1c`），唯一非 info token 是 RES-2 @ `d68d1d6`。我在 `bc429c4` 上复跑，得到 `rows_on_default` 14（多出的是合并进来的 RES-14），`registered_in_first_commit: true`，token 相同。② 6 份测试日志的首行都是 `python3 --version`。③ GET 原文已保存。④ 变异在 scratch 副本中进行（`mutate.py` 先把文件复制到临时目录） |

## §3 核对表

| 核对项 | 结果 |
|---|---|
| PR #23 | closed / merged，`merged_at` 07:39:30Z = **15:39:30 +08:00**，merged_by `shchnk1103`，head `3db47c2`，`merge_commit_sha` `bc429c4`，base `1b8aa1c`。PR 创建于 15:31:44 |
| 提交 | `d7f106c`（15:30:35）→ `3db47c2`（15:38:12）。activity 中 `45119192327` 是快进 push（before `d7f106c`）。timeline 只有 2 个 committed、merged、closed，没有 force push。RES-14 仍为 live（GET 返回 `3db47c2`，`protected: false`），这符合 phase doc L141“由 S6 删除” |
| Human 1442 原文 | 落库文件的 sha256 是 `885c35dd…d92a6`（6280 B），与 box 源文件（mtime 14:40:40）相同 |
| S4 报告落库 | Quality：`1ebe0519…b870`，与我的文件字节相同。Architecture（只核 hash）：`710ce285…c99c`，与 box 文件相同 |
| D-A / D-B | 都记录在 History 14:54 条目中。D-B (iii) 的“已安装包清单”已出现在 `envcheck-1.txt`（15:18:24）和证据 S5 §4 |
| RES-14 | `created_at` 从 15:01:32（executor_clock，本地 reflog 时刻）更正为 **15:31:20 +08:00**（`platform_event`）。我 GET 到的 activity `45118657625`（branch_creation，07:31:20Z）与之一致。但这一行**没有 `pr_ref`**，见 S5-Q-03 |
| 交付文件 hash | kos_cleanup `ee9a3511…`（49617 B）、test_kos_cleanup `a20d068c…`（49623 B）、cleanup_world `45041a0f…`（10813 B）、kos_workspace `659d919d…`（109361 B）、vrows `440f62d7…`（751 B），都与证据 S5 §1 一致 |
| `kos_workspace.py` | 是 `1b8aa1c` 版本的字节前缀，+30/−0，单个 hunk 在 L2075 之后；只新增 `S5_CODES` 与 4 个常量（带碰撞检查） |
| 新诊断码 KOS3528–3532 | 都属于 phase doc §3.3 的 `KOS35xx` 空间（cleanup 守卫），按 S3–S6 只追加的规则加入，在范围内。退出码：`snapshot_digest_mismatch` 2、`snapshot_row_changed` 2、`main_or_locked_worktree` 1、`target_absent` 1、`future_rows_bound_exceeded` 1。**没有一个码会在观察无法核实时 exit 0**。工具中无法核实的观察一律映射到 `tool_unavailable`（1，逐行）或 `record_unreadable` / A-01 系列（2）。S7 需要按 V-REG-1 登记这些码 |
| dry-run 默认 | `--apply` 是 `store_true`，默认 False。只有 `if o.apply:` 时才调用 `delete()`（变异 G1 被杀死）。dry-run 时 git 一律带 `--no-optional-locks`，不 fetch；只有本地分支行才会做只读的 `ls-remote` |
| receipt 为 null | 只在 fetch 失败、快照或 A-01 无法读取时出现。此时诊断为 exit 2，并在 `delete()` 之前返回，**不会删除任何东西**，所以是 fail-closed。与设计“apply 报告即 receipt”的字面不一致，已披露为实现选择 ④，见 S5-Q-05 |
| 文件 mode | `kos_cleanup.py` 是 100644，带 shebang；`kos_ledger_check.py` 和 `kos_plan_check.py` 是 100755（`kos_validate.py` 与 `kos_workspace.py` 也是 644）。仓库记录中没有披露这一点，见 S5-Q-06 |
| validator | scratch-root，as-of 15:45：只有 KOS2006，rc 0 |
| dogfood（`bc429c4`，git-dir 用本审阅 clone） | `--closeout` exit 1（只有 RES-1 和 RES-14 `row_not_terminal`，符合预期）；`--consistency` 0；`--size` 0；`--lifecycle` 0；`--registration` 1（见 C-10）；`--assignment-diff` 见 C-8 |
| 3.13 | S5 的托管 CI 只有 3.10 / 3.12。phase doc 没有要求托管 3.13，S5 也没有 Human 条件要求 3.13，所以本地 3.13 覆盖可以接受（我独立复现了 199 OK）。至于“由 D-A 追认”的说法，D-A 针对的是 1310 第 37 行（S4 的条件），History 中的“S5 沿用”是扩大解读，见 S5-Q-07 |
| 原始证据位置 | 就在 `/workspace/kw001/s5-work/`（`res13/`、`tests-*.log`、`tests2-*.log`、`mutate.py`、`mutation.log`、`envcheck-1.txt`、`registration.json`、`assignment-diff-*.json`、`res14-act.json`、dogfood JSON 等），与所声称的一致 |

## §4 测试充分性

### 4.1 V 行覆盖

S5 的 V 行（phase doc L141、L354–366）是 V-L01-3..6、8、9、10–16、20 和 V-X-1。27 个测试的 docstring 都引用了 V-ID，vrows 的 `S5` 列表里 14 个 ID 都被引用了（V-X-1 在 S2 列表里）。下表按变异结果标出各 V 行实际被锁住的程度：

| V 行 | 有测试 | 有缺口的变异（存活） |
|---|---|---|
| V-L01-3（dirty / ignored / symlink / worktree） | 是 | W3（`locked <reason>`）、W9（未列出的 worktree）、D14（指向根内的 symlink） |
| V-L01-4（24h / 打开文件） | 是 | D1（忽略 ctime）、D4（closeout 豁免不限 kind） |
| V-L01-5 / 6 / 9 / 11 / 12 / 13 / 16 / 20 | 是 | 没有存活（G11 是等价变异） |
| V-L01-8（快照外 / 有界类别） | 是 | G14（行 host ≠ 本机）、G16（`max_bytes`）、G17（前缀本身） |
| V-L01-10（挂载） | 是 | D13（mountinfo 中有坏行时整表不判废）、D16（只检查一层后代） |
| V-L01-14（探针不可用） | **部分** | W5 / W6（`git status` 失败被当作干净）、B3（symbolic-ref 失败）、B4（分支守卫中 `worktree list` 失败）、B6（`merge-base` 出错被当作 ancestor）、D19（orphan 扫描失败） |
| V-L01-15（ancestor / 归档 tag / 检出） | 是 | B6（同上）、B9（不限 `archive/*` 的 tag）、B10（dry-run 用本地默认分支）；B2 由 worktree list 的主 worktree `branch` 行兜住，属冗余 |
| CLI 闸门 | 是 | G3（`--apply` 不带 `--trigger` 时不报 64） |

### 4.2 执行方的 17 个变异（复现）

我把 `mutate.py` 中的变异原样抽出来，施加到 `bc429c4` 的 scratch 副本上，在 3.13.5 下用 `-B` 运行 `tests.test_kos_cleanup`。**结果 17/17 被杀死**，与 `mutation.log` 一致。小问题：标注为“M15 S5 code collides”的变异，实际改的是 KOS3532 的退出码（BLOCKED → PASS），标签不准确，但不影响结论。

### 4.3 本审阅的变异（63 个，scratch 副本，`-B`，`tests.test_kos_cleanup`）

- **apply / dry-run 闸门（23 个，G1–G23）：** 杀死 G1、G2、G4、G5、G6、G8、G9、G10、G12、G13、G15、G18、G19、G20、G22、G23。存活 G3、G14、G16、G17，以及等价的 G7（`ext is None` 在 apply 中不可达）、G11（apply 中 chain 恒非空）、G21（schema 中 retention 只有 3 类）。
- **worktree 检测（10 个，W1–W10）：** 杀死 W1、W2、W4、W7、W8、W10。存活 W3、W5、W6、W9。
- **分支删除谓词（10 个，B1–B10）：** 杀死 B1、B5、B8。存活 B3、B4、B6、B9、B10，以及冗余的 B2、只改变 token 的 B7（`ls-remote` 失败后仍判为 `unmerged_or_unarchived_branch`，依然阻断）。
- **路径守卫与删除（20 个，D1–D20）：** 杀死 D2、D3、D5、D6、D7、D8、D9、D10、D11、D12、D15、D17、D18。存活 D1、D4、D13、D14、D16、D19，以及等价的 D20（`within(path, "/")` 恒为真）。

**汇总：** 杀死 38 / 63 = **60%**。去掉 6 个等价或只改 token 的变异后，杀死 38 / 57 = **67%**。有意义的存活有 19 个：G3、G14、G16、G17、W3、W5、W6、W9、B3、B4、B6、B9、B10、D1、D4、D13、D14、D16、D19。其中按真实后果排序，最值得关注的是：

1. **B6：** `merge-base --is-ancestor` 出错（例如 rc 128）时被当作 ancestor，会删掉一个未合并的分支。
2. **B4：** 分支守卫中 `worktree list` 失败时被放行，可能删掉被其他 worktree 检出的分支（`update-ref -d` 不会拦）。
3. **D16：** 只检查一层后代。两层以下的挂载点会被 `rmtree` 跨过去。
4. **G3：** 不带 `--trigger` 时 trigger 过滤被关闭，所有 live 行都会被评估为可删。
5. **W5 / W6：** `git status` 失败时被当作干净。这一点部分被 `git worktree remove`（不带 force）自身的拒绝所缓解，但 ignored 文件不受缓解。
6. **D1：** 只看 mtime，回拨 mtime 就能绕过 24h 守卫。

### 4.4 worktree 场景只用模拟 git runner 的评估

- **能覆盖的：** 守卫的判定逻辑和命令形态（不带 `--force` 的 `worktree remove`，以及在主 worktree 上执行）。W1、W2、W4、W8、W10 被杀死，说明分支覆盖到位。
- **覆盖不到的真实 git 行为：**
  1. `--porcelain` 的真实格式变体：`locked <reason>`（W3 存活正好对应这里）、`prunable`、`bare`、`detached`，以及含特殊字符的路径引用方式；
  2. 路径规范化：git 报告的是 realpath 还是带符号链接的临时目录路径（macOS 上 `/var` 与 `/private/var`）；
  3. `git -C <linked worktree> worktree list` 中主 worktree 的位置；
  4. `git worktree remove` 对 ignored 文件**不会拒绝**（它只检查修改和未跟踪文件），所以 ignored 文件守卫是唯一的防线，而这条防线只有 fake 测试；
  5. `git update-ref -d` 删除一个被 linked worktree 检出的分支时，git 不会阻止，而工具在删除前没有重新核对 `worktree list`（属 TOCTOU）；
  6. 不同 git 版本的输出差异。
- **结论：** 作为 R2 中“不对真实资源执行 `--apply`”的参考实现，这种做法可以接受。但在作为唯一证据之前，S7 应补一个在 `tempfile` fixture 仓库中运行真实 `git worktree add` 的测试。这需要 Human 澄清“不建 worktree”是否只针对任务仓库（见 S5-Q-02）。

### 4.5 本地全套

在 `bc429c4` 上用 `bash tests/run.sh -v`（PATH 前置 `python3` 链接，`PYTHONDONTWRITEBYTECODE=1`，并先执行 `python3 -B --version`）：3.13.5、3.10.21、3.12.14 都是 `Ran 199 tests` OK，rc 0。scratch 树中生成的 `.pyc` 数量为 0。

## §5 偏差表

| ID | 偏差 | 严重度 | 违反安全规则 | 需 Human | 阻断下一步 |
|---|---|---|---|---|---|
| D-1 | 有 19 个有意义的存活变异；V-L01-14 中的 git 探针失败只有部分覆盖 | Medium（S5-Q-01） | 否 | 否（M-03 处置） | 不阻断 S6 开始；D-13 (a)：S6 merge 在处置前为 UNKNOWN |
| D-2 | worktree 只做了 fake 测试；分支删除时没有再次核对检出状态 | Low（S5-Q-02） | 否 | 若要在 fixture 中跑真实 worktree，则需要澄清 | 否 |
| D-3 | RES-14 登记时没有 `pr_ref`（phase doc L514 要求“T0 登记，含 `pr_ref`”），也没有披露 | Low（S5-Q-03） | 否 | 否 | 否；须在删除 RES-14 前补齐 |
| D-4 | 15:18 跑 `pip list` 时写入了 409 个 `.pyc`，15:06 跑测试时又写入 4 个 | Info（S5-Q-04） | 否（不是安装） | 否 | 否 |
| D-5 | 失败时 receipt 为 null | Info（S5-Q-05） | 否（fail-closed） | 否 | 否 |
| D-6 | `kos_cleanup.py` mode 为 644，与另外两个 CLI 工具不一致，记录中没有披露 | Info（S5-Q-06） | 否 | 否 | 否 |
| D-7 | 把“3.13 由 D-A 追认”扩大到 S5 | Info（S5-Q-07） | 否 | 否 | 否 |
| D-8 | `--registration --branch origin/<b>` 不带 `--branch-ref` 时会误报 `registered_late` | Info（S5-Q-08） | 否 | 否 | 否 |
| D-9 | `kos_workspace.py` 在 import 时改写码表（S5 段） | Info（S5-Q-09） | 否 | 否 | 否 |
| 已披露 | 修改 AUTH 文件（标 consumed）超出 S5 文件列 | — | 否 | 已有依据（1310 §3、[H5]） | 否 |
| 已披露 | 对真实 Assignment 做了 dogfood dry-run（`--task-root /workspace/kw001`），只读，前后树快照不变 | — | 否 | 否 | 否 |

除 D-3、D-6 外，没有发现其他未披露的偏差。

## §6 CI

| Run | 事件 | head（checkout） | 结果 | 3.10 job | 3.12 job | GitGuardian |
|---|---|---|---|---|---|---|
| 36830851445 | pull_request | `d7f106c`（merge ref `bba3dd6` = Merge d7f106c into 1b8aa1c） | success，199 / 199（15:31:48–15:32:47） | 110266859807 | 110266859502 | 110266854895（15:31:48） |
| 36831477646 | pull_request | **`3db47c2`（最终 head）**（merge ref `07c97ba` = Merge 3db47c2 into 1b8aa1c） | success，199 / 199（15:38:18–15:39:08） | 110268858632（15:39:07） | 110268858841（15:39:06） | 110268850047（15:38:18） |
| 36831598091 | push | `bc429c4`（日志中 fetch 的是 `+bc429c4…`） | success，199 / 199（15:39:33–15:40:24） | 110269236155 | 110269235799 | — |

- 所有 run 都是 `run_attempt` 1。日志中的解释器是 CPython 3.10.21 / 3.12.14，action 为 checkout@`3d3c42e5…`、setup-python@`5fda3b95…`。`.github/` 对 `1b8aa1c` 零差异。
- 最终 head 上最后结束的 check 在 15:39:07，比合并早 23 秒。

## §7 证据完整性

- 证据 S5 节（L530 起）§1–§7 中的 hash 与我复算的一致。§2 的命令表、§4 的条件表、§6 推送后、§7 RES-13 删除，都与 History、GET 原文对得上。
- History 14:54 / 15:16 / 15:30 / 15:31 / 15:33:35 这几个条目齐全。最终 head `3db47c2` 的 check、squash `bc429c4` 和 push run 当然无法在本 PR 内记录，需要在 S6 补记（S6-C-1）。
- 执行方 clone 中还保留着 `r2-s0b` 到 `r2-s4` 这些本地分支。它们不是台账行（台账登记的是远端分支），会随 RES-1 一起释放。只作观察，不作 finding。

## §8 新 findings

> 基线 SHA 都是 `bc429c4`（对比 `1b8aa1c`）。每条注明 D-13 (a) 下“指向何处”。

**S5-Q-01（Medium）：`kos_cleanup` 删除路径守卫的测试有缺口，有 19 个有意义的存活变异**
- 位置：`tests/test_kos_cleanup.py:348`（探针不可用）、`:315`（24h）、`:430`（挂载）、`:518`（worktree）、`:547`（本地分支）、`:598`（快照 / 有界类别）、`:754`（CLI）。对应代码：`scripts/kos_cleanup.py:673–706`（worktree 守卫）、`:708–757`（分支守卫）、`:301–313`（`tree_entries`）、`:645–650`（24h / 豁免）、`:987`（`--trigger` 闸门）、`:584`（host）。
- 现状：见 §4.3，杀死率 60%（去掉等价变异后为 67%）。执行方的 17 个变异属实，但没有覆盖 git 探针失败（W5、W6、B3、B4、B6）、多层后代（D16）、ctime（D1）、closeout 豁免的 kind 限制（D4）、`--trigger` 必填（G3）、行 host（G14）、`max_bytes`（G16）、`locked <reason>`（W3）、非 `archive/*` tag（B9）等。代码当前的实现是对的，问题在于测试没有锁住这些行为。V-L01-14 声称“git 任一探针缺失……→ 拒绝”已覆盖，但实际只有部分覆盖。
- 建议：
  - `kos_cleanup.py` 和 `test_kos_cleanup.py` 在 S6 起都已冻结（不在 S6 文件列中）。补测试应归入 S7，或另发一份限定 AUTH。
  - 优先补 B6、B4、D16、G3、W5、W6、D1、D4 这几项。
  - 在补齐之前，`kos-cleanup --apply` 不得用于任何真实资源。phase doc L79 已有这条规定，重申即可。
- 指向：**L-01 清理工具（台账规则的实现）**。按 D-13 (a)，M-03 处置前 R2 AUTH 对 S6 merge 为 `UNKNOWN`。

**S5-Q-02（Low）：worktree 只做 fake git 测试，分支删除时没有再次核对检出状态**
- 位置：`tests/test_kos_cleanup.py:518–546`、`:576–580`；`scripts/kos_cleanup.py:792`（`update-ref -d` 之前没有重新运行 `worktree list`）。
- 现状：见 §4.4。真实 git 的 porcelain 变体、路径规范化、`worktree remove` 对 ignored 文件不会拒绝、`update-ref -d` 能删掉被检出的分支，这些都无法通过 fake 测试发现。
- 建议：
  - S7 在 `tempfile` fixture 仓库中加一个真实 `git worktree add` 测试。这需要 Human 澄清“不建 worktree”只针对任务仓库，不针对临时 fixture 仓库。
  - `delete()` 在对分支执行 `update-ref -d` 之前，再核对一次 `worktree list` 与 HEAD。
- 指向：L-01 清理工具。

**S5-Q-03（Low）：RES-14 登记时没有 `pr_ref`，也没有披露**
- 位置：`docs/assignments/KOS-WORKSPACE-001.md:302` 起的 RES-14 envelope 行（表格在 L507）；规则见 `docs/design/kos-workspace-001-phase-R2.md:514`。
- 现状：phase doc 要求 S1–S9 的 PR 分支“T0 登记，含 `pr_ref`”。先例中 RES-12 / RES-13 都在 PR 内补了 `pr_ref.number`（S4 是在 f1cc1c0 中补的 22）。RES-14 在 `3db47c2` 时 PR #23 已经存在，却仍然没有 `pr_ref`。`--consistency` 也没有报出来（exit 0）。
- 建议：
  - S6 在第一个推送提交中补上 `pr_ref` = {23, `3db47c2…`, `bc429c4…`, `PD-KOS-WORKSPACE-001-PHASE-R2#M-S1..S9`}，来源须非循环（pulls/23、activity `45118657625` / `45119192327`、branches GET），之后才能删除 RES-14。
  - S7 让 `--consistency` 检查 `pr_merge` 分支行是否带 `pr_ref`。
- 指向：记录（台账行），不指向共享库。

**S5-Q-04（Info）：环境检查时 `pip list` 写入了字节码缓存**
- 位置：`~/.local/share/uv/python/cpython-3.10.21-…`（15:18 写入 204 个、15:06 写入 2 个）和 `cpython-3.12.14-…`（15:18 写入 205 个、15:06 写入 2 个），共 409 + 4 个，与执行方所披露的一致。
- 内容核对：全是 `pip/` 与标准库的 `.pyc`，以及 56 / 58 个 `__pycache__` 目录。S4 合并之后，那里没有任何非 `.pyc` 的新文件，任何地方都没有新的 dist-info；`uv python list` 没有变化；dpkg / apt 日志最后一次写入是 09-17。15:06 那 4 个（`uuid` / `platform`）来自本地测试，因为 `kos_cleanup` 新 import 了 `uuid`。
- 评估：**这不是安装**，没有违反“不安装”规则。它是对共享解释器目录的可再生副作用，已披露，之后的命令已改为 `-B`。另外还查到：14:37:57 有一次 `npm root --global`，属于只读查询，在 `~/.npm/_logs` 里留了日志，归属不明（不在执行方证据中），也不是安装。
- 建议：环境检查本身一律使用 `-B`，并把“解释器目录中非 dist-info 的新写入”纳入清单。不需要清理。
- 指向：环境。

**S5-Q-05（Info）：失败时 `receipt` 为 null**
- 位置：`scripts/kos_cleanup.py:898–914`（`finish`，L903、L914）。
- 评估：只在 fetch、快照或 A-01 失败时出现，此时 exit 2 且不会进入 `delete()`，所以是 **fail-closed**。但设计 D:399 写的是“apply 报告即 receipt”，V-L01-20 写的是“每次 `--apply` 产生 receipt”，按字面，失败的尝试也应留下审计件。这一点已作为实现选择 ④ 披露。
- 建议：由 S7 契约裁定失败尝试是否需要 receipt，或者明确接受现状。
- 指向：L-01 清理工具（契约）。

**S5-Q-06（Info）：`kos_cleanup.py` 的 mode 是 100644，与另外两个 CLI 工具不一致，且没有披露**
- 位置：`scripts/kos_cleanup.py`（git mode 100644，带 shebang）；`kos_ledger_check.py` 和 `kos_plan_check.py` 是 100755。
- 评估：所有调用都是 `python3 scripts/…`，没有功能影响。但仓库记录中没有披露这一点，phase doc 也没有规定 mode。
- 建议：S7 统一（需要文件列授权），或者明确接受。
- 指向：交付形态。

**S5-Q-07（Info）：把“3.13 由 D-A 追认”扩大到了 S5**
- 位置：`docs/assignments/KOS-WORKSPACE-001.md` History 14:54 条目（“S5 沿用同一覆盖方式，偏差相同”）。
- 评估：D-A 追认的对象是 1310 第 37 行（S4 的条件）。S5 本身没有 Human 要求 3.13 托管 CI，phase doc 也没有，所以 S5 的覆盖本来就合规，不需要追认，也谈不上“偏差相同”。
- 建议：今后写成“phase doc 不要求托管 3.13，由本地 3.13 覆盖”。
- 指向：记录措辞。

**S5-Q-08（Info）：`--registration --branch origin/<b>` 不带 `--branch-ref` 时会误报 `registered_late`**
- 位置：`scripts/kos_ledger_check.py:650`（`locator = f"{remote}:{branch_ref or branch}"`）。
- 现状：我用 `--branch origin/kos-workspace-001/r2-s5-cleanup` 复现：locator 变成 `origin:origin/…`，结果 `registered_in_first_commit: false`，报 `registered_late` exit 1。加上 `--branch-ref` 后正确。执行方用的是本地分支名，所以不受影响。
- 建议：这属于 S3 交付文件（已冻结），与 D-E 一起在 S7 处理，例如自动去掉 `<remote>/` 前缀，或在出现 `<remote>/` 前缀时报用法错误。
- 指向：台账工具（klc）。

**S5-Q-09（Info）：`kos_workspace.py` 的 S5 段在 import 时改写码表**
- 位置：`scripts/kos_workspace.py:2085–2095`。
- 评估：与 S3-Q-05 同类，原因是只允许追加。有碰撞检查，tool guard 测试也覆盖了。
- 建议：与 S3-Q-05 / R2S4-09 一起在 S7 由 V-REG-1 处理。
- 指向：共享库的结构问题（不影响行为）。

## §9 S6 条件

1. **S6-C-1：补记 S5 的 check。** 在 S6 History 中记录：
   - 最终 head `3db47c2e320119e6a0402f22244d2fc93f61941b` 的 GitGuardian `110268850047`（15:38:18），以及 run `36831477646`（3.10 `110268858632`、3.12 `110268858841`），三者都早于合并；
   - `d7f106c` 的 run `36830851445`（已记）；
   - squash `bc429c4`（15:39:30，单 parent `1b8aa1c`；merge 命令与 `--match-head-commit` 参数原文）；
   - push run `36831598091`（3.10 `110269236155`、3.12 `110269235799`）。
   - 原文都要保存。
2. **S6-C-2：补齐 RES-14 `pr_ref`（S5-Q-03）。** 删除之前填 {23, `3db47c2…`, `bc429c4…`, `PD-KOS-WORKSPACE-001-PHASE-R2#M-S1..S9`}，来源须非循环：pulls/23、activity `45118657625`（creation，15:31:20）与 `45119192327`（push，`d7f106c` → `3db47c2`，15:38:13）、branches GET。
3. **S6-C-3：删除 RES-14。** 在 S6 PR 第一个推送提交的全部 check 绿之后，按 §4.2 用 `git push origin --delete refs/heads/kos-workspace-001/r2-s5-cleanup` 删除，不得用 force。
   - 依据是 §7.4 人工核对；辅助证据是 `--branch-delete-check RES-14 --accept-proposed`，删除前、删除后各一次（删除后带 `--activity` / `--deleted-at`）；
   - 删除开始时刻及之后的最早一条 activity，`before` 须等于 `3db47c2…`；
   - T2：写回须在 24h 内合并。
4. **S6-C-4：T3。** 在 **2026-10-02 15:39:30 +08:00** 之前合并，覆盖 RES-1..14（以及 S6 的新行），记下 RES-14 平台创建时刻 15:31:20（`45118657625`）。
5. **S6-C-5：处置 S5 finding。** 两条 lane 的 S5 finding（S5-Q-01..09 与 Architecture S5 报告中的 finding）须在 S6 合并之前、RES-14 删除之前按 M-03 处置完毕，计数为 161 + N，open 0。S5-Q-01 处置前，R2 AUTH 对 S6 merge 为 `UNKNOWN`。补测试只能放到 S7 或另发限定 AUTH，S6 不得改 S5 交付文件。
6. **S6-C-6：范围。**
   - diff 只限 S6 文件列（`scripts/kos_lease.py`、`kos_workspace.py` 只追加、`tests/test_kos_lease.py`、`tests/fixtures/kos_lease_*.json`、vrows 追加）、W 与 SUPP-1；
   - S3 / S4 / S5 交付文件（含 `kos_cleanup.py`、`test_kos_cleanup.py`、`kos_cleanup_world.json`）、S2 schema、冻结路径零差异；`tests.yml` 仍按 SHA 固定；
   - `--assignment-diff --step S6 --supplement SUPP-1` 加人工核对，人工核对须覆盖 S4-Q-04 的两个盲点。
7. **S6-C-7：lease 只用 fake adapter。** 测试只能在 `tempfile` 目录中运行，并显式传 `--lease-root`，不得写入真实的 `~/.kos/leases`；owner 身份（`/proc/<pid>/stat`、`boot_id`）只能注入或只读，不得对真实 host 做任何 lease 操作（phase doc L79）。V-L02-1..3、5..13 要逐项引用；在 scratch 副本中对 TTL 区间、心跳间隔、owner 元组全等、移交、未知 `version` 做变异测试，并报告杀死率与存活清单。
8. **S6-C-8：环境。** 不安装、不建 worktree。所有 Python 命令（包括环境检查）都用 `-B` 或 `PYTHONDONTWRITEBYTECODE=1`。环境清单要包括：3 个解释器的 `pip list --user`（用 `-B`）、新的 dist-info、解释器目录与 `~/.local` 中非 `.pyc` 的新写入、`~/.npm` 等其他包管理器的新写入。
9. **S6-C-9：`--registration` 判读。** 按 token 判读：除 RES-2 @ `d68d1d6` 外不得有其他 token；`registered_in_first_commit: true`；`rows_on_default` 非空（在 `bc429c4` 上为 14）。`--branch` 用本地分支名，或者同时给 `--branch-ref`（S5-Q-08）。
10. **S6-C-10：证据。** 完整测试日志首行打印版本（3.10 / 3.12 / 3.13）；GET 原文都保存；变异在 scratch 副本中进行，用 `-B`。S5-Q-07 的措辞按建议更正。

## §10 是否阻断

- **S6 开始：不阻断。**
- **S6 合并与 RES-14 删除：** 受 S6-C-2、S6-C-3、S6-C-5 约束。S5-Q-01 处置前，R2 AUTH 对 S6 merge 为 `UNKNOWN`。
- 没有违反安全规则的项，没有 Fail 级问题。

## §11 边界声明

- 本审阅只做了 `gh api` GET 与 `git fetch`。没有 commit、push、PR、merge、删分支或评论，没有接受任何 Decision，也没有消费任何 AUTH，没有安装任何东西。
- Architecture 报告只核了 hash。没有修改 `/workspace/kw001/*`。对执行方 clone 只做了只读的 `git worktree list`、`branch --list` 和 `status --short`；复查 `.git/index` 的 mtime 仍为 15:38:12，未被改写。
- 我做 npm 只读查询（`npm root -g`）时，在 `~/.npm/_logs` 留下了 2 份日志（15:58:31），已删除；`~/.npm/_update-notifier-last-checked` 的 mtime 因此被更新到 15:58:31，这一点无法还原，特此说明。
- scratch 目录 `/workspace/kos-ws-001-review/tmp-s5/` 已在写完报告后删除，`repo/` 保留。
- 本报告不等于 Product、Architecture、Gate、合并或发布批准。

## 收尾

- **已授权：** S6 按 `AUTH-KOS-WORKSPACE-001-R2`（含 SUPP-1）开始执行。RES-14 的删除依 `AUTH-KOS-WORKSPACE-001-R2-BRANCH-DELETE`，须满足 S6-C-2、S6-C-3、S6-C-5。
- **待授权：**
  - 两条 lane 对 S5 finding 的 M-03 处置，其中 S5-Q-01 的补测试只能放到 S7 或另发限定 AUTH；
  - 如果 S7 要在 fixture 中跑真实 `git worktree add`，需要 Human 澄清“不建 worktree”的适用范围（S5-Q-02）。
- **Blocker：** 无（S6 开始不被阻断）。S6 合并的前置条件是 S6-C-5。S5-Q-01 处置前，R2 AUTH 对 S6 merge 为 `UNKNOWN`。
