# KOS-WORKSPACE-001 R2 FIX-2 合并后核验（Quality lane）

- **角色：** 独立、只读的 KOS Quality Reviewer（不接受 Decision，不消费 AUTH，不写 GitHub）。
- **对象：** PR #30（FIX-2 carried 修复批），squash-merge 为 `main` `fe6cb9a8fcb2cb9233b65d58a0a58a3544e142c4`（2026-10-04 16:13:32 +08:00，单 parent `19f61e25429f234c40819da3a939f27419d3afe5`），最终 head `76bac97dbc64c2a4abd59d2e7a701901a047dfc7`。
- **基线 SHA：** 下文所有 finding 的基线均为 `fe6cb9a`（与 `76bac97` 同 tree `6178dad7…`）；代码与测试的最终树为 `5061ff5`（`5061ff5..76bac97` 只改 Assignment 与 R2 实施证据两份记录）。
- **依据：** Human 2026-10-04 16:12 +08:00 指示（合并后停在 S10 之前，两条 review lane 复核 FIX-2）；[FX2] `docs/product-decisions/human-seen/2026-10-03-2341-FIX2-decision-auth-draft.md`（sha256 `da5eb824f30a307ffd8c4ff5dec07cf88672f56c588206bb23849c8b577f3442`，42268 B，12:10 确认）第 7 节合并后 reviewer 步骤；[S9D] `docs/product-decisions/human-seen/2026-10-04-1250-S9-findings-disposition.md`（sha256 `245b170affb2e3a38ca70888091f4b7935eb56242341de08aa3b58d77cb148f5`，33985 B，13:30 确认）。两份文件在 box 上全文读过，sha256 与给定值一致。
- **核验时间：** 2026-10-04 16:16–16:40 +08:00。
- **方法：** 只用 GET（`gh api`）与 `git fetch`；`git archive fe6cb9a` 的 scratch 副本；Python 一律 `-B` 且 `PYTHONDONTWRITEBYTECODE=1`；TMPDIR 为 tmpfs `/dev/shm/kq-f2`（noexec，只放临时文件）；变异副本放在可执行的 overlay 目录 `/workspace/kos-ws-001-review/tmp-f2/`；不全局设 `GIT_DIR`，一律 `git -C`。Architecture 的报告只核 hash，未读内容。

## 0. 结论

**Bounded Pass with conditions。**

- FIX-2 的合并事实、逐提交 CI、范围、记录落库与 open 计数都与声明一致。
- 测试独立复跑：3 个解释器 × tmpfs / overlay 两种 TMPDIR，共 6 次，均为 `Ran 362 tests` OK。
- 执行方的 52 个变异在 3.10 / 3.12 / 3.13 上全部复现：50 个被杀死，QK14 与 G16 存活，与声明逐项一致。我另加 41 个变异，32 个被杀死、9 个存活；其中 5 个是有意义的测试缺口（FIX2-Q-02），4 个为等价或调用点等价。
- 没有 Blocker。本 lane 的 8 个新 finding 为 Low 2 个、Info 6 个，都不阻断 S10。
- **S10 本身仍未到可开始的状态：** 按 [FX2] 第 7 节，两份 FIX-2 报告的 finding 须先由 Human 处置，且 CL-only Decision + AUTH（[S9D] G-1）须先确认。这是流程门，不是本 lane 的 Blocker。
- 两项禁令（`kos_cleanup --apply`、真实 lease / adapter）**仍然有效**。第 6 节的解除条件没有全部满足；即使满足，解除也须另签 Human AUTH。

**自注（上一份报告的勘误，不计 ID）：** 我的 S9 报告（`docs/reviews/KOS-WORKSPACE-001-R2-S9-verification-quality.md` 第 2.10 节）把“6 个 schema 的 extension 版本均为 `1.0-proposed`”打了 ✓，这是错的。规范值为 `"1.0"`，`1.0-proposed` 只用于试点、只读读取（`ops/workspace-resources.md`:28–29）。该项已含在 Architecture 的 R2S9-01 中，由 [S9D] G-1 的 CL-only Decision + AUTH 在 S10 PR 中更正。本报告第 2.12 节的 T3 复跑也印证了这一点：Assignment 的 3 个 `kos.*` extension 仍为 `1.0-proposed`，`--accept-proposed` 下报 KOS3418（info，exit 0）。

## 1. 合并事实

| 项 | 结果 |
|---|---|
| PR #30 | 创建于 12:34:16，13 个提交，31 个文件，+3229 / −204；`merged_at` 16:13:32（GET 原值 08:13:32Z），由 `shchnk1103` 合并；open PR 为 0（16:3x GET） |
| squash 提交 | `fe6cb9a` 只有一个 parent `19f61e2`；tree `6178dad7…` 与 `76bac97` 的相同（`git rev-parse fe6cb9a^{tree} 76bac97^{tree}`） |
| main 上的身份 | author `DoubleShy0N <761962425@qq.com>`，committer `GitHub <noreply@github.com>`，16:13:31 |
| 合并命令 | `gh pr merge 30 --squash --match-head-commit 76bac97…`（box `merge.log`，16:13:29–16:13:33，exit 0），没有带 `--delete-branch` |
| 远端 ref（16:27 `git fetch` 后） | `main` = `fe6cb9a`；`kos-workspace-001/r2-fix-2-carried-batch` = `76bac97`（RES-21 保留，branches GET 200，`protected: false`）；RES-20 分支 GET 404 |
| 机器人评论 | PR #29 review comment 4176129474（P1）与 PR #30 4176164453（P2，review 5404353027）都没有回复，与 [S9D] G-2、第 7 节一致 |

## 2. 逐项核验

### 2.1 测试（项 1）

- **本 lane 在 `fe6cb9a` 上复跑**（`git archive` 副本；`python<v> -B -m unittest discover -s tests -p 'test_*.py'`）：

  | 解释器 | tmpfs `/dev/shm/kq-f2/t<v>` | overlay `/tmp/kq-f2-ovl/t<v>` |
  |---|---|---|
  | 3.10.21 | Ran 362 OK（23.6 s） | Ran 362 OK（26.3 s） |
  | 3.12.14 | Ran 362 OK（22.6 s） | Ran 362 OK（25.1 s） |
  | 3.13.5 | Ran 362 OK（19.6 s） | Ran 362 OK（22.1 s） |

  另外，`tests/test_h01_validation.sh` PASS；副本内 `__pycache__` / `.pyc` 为 0。
- **直接以脚本运行与 discovery 的测试数（3.12）：** 12 个文件逐一相等：6 / 63 / 19 / 52 / 52 / 37 / 5 / 44 / 9 / 40 / 15 / 20，合计 362。
- **执行方日志：**
  - `tests-final-<v>.log` 头两行为 `head 76bac97… dirty=0`，3 个解释器各 `Ran 362 tests` OK，exit 0，时间 14:15:42–14:16:40。最终 head、`dirty=0` ✓。
  - 但 History 14:10 条目写的“`dirty=0` 的 `5061ff5`”没有日志支持：`tests-c13-*.log` 为 `head 5061ff5… dirty=2`（14:12:55，两份记录文件尚未提交），`tests-c12-*.log` 为 `head dc65855… dirty=1`。见 FIX2-Q-01。
- **tree 相等：** `fe6cb9a` 与 `76bac97` 的 tree 相同 ✓。

### 2.2 变异（项 2；[FX2] §6 条件 2 与第 7 节）

**方法：**
- 自写 runner `mrun.py`。基底是 `git archive fe6cb9a`，代码与 `5061ff5` 相同。
- **先跑未变异的对照：** 9 个模块共 292 个测试，在 3.10 / 3.12 / 3.13 上都 OK。
- 每个变异单独复制一份新的副本。替换处计数必须恰好为 1，否则记为 NOT APPLIED；替换后与基底 `cmp` 必须不同，否则记为 NO-OP。结果中 NOT APPLIED 与 NO-OP 均为 0。
- 确认导入的是变异后的模块：打印了每个被改脚本的 `__file__`，全部位于各自的副本之内。日志里的 `IMPORT-OUTSIDE` 字样是 runner 用相对路径比较造成的误报，打印出的路径本身都在副本内。
- **S6-Q-01 陷阱没有复发：** 副本所在的 overlay 没有 noexec；对照全绿；被杀死的变异，失败的都是与该变异直接相关的测试，例如 QL14 → `test_fix2_ql14_record_loading_error_never_reaches_the_adapter`，R19 → `test_section_column_follows_the_code_range`。
- 以 ERROR（而非 FAIL）被杀死的 5 个，逐一看过，都是变异本身引起的：
  - QL17：未解析的 base 集合导致异常；
  - QK15：变异路径崩溃；
  - G13 / L2：fake adapter 被调用；
  - rawinj：缺 `raw_body_sha256` 键。
- 执行方的 spec（`mut-fixq01.spec`、`mut-final.spec`）复制到本 lane 的 scratch 后转换使用，没有改动执行方目录。

**执行方的 52 个（在 3.10 / 3.12 / 3.13 上各跑一遍，结果完全相同）：**

| 组 | 数量 | 被杀死 | 存活 |
|---|---|---|---|
| FIX1-Q-01 的 20 个（cleanup 9：QG16b、QB4c、QD1b、QD16c、QMNT2、QDEL1、QR8、QH6、QQ5；lease 6：QL8、QL14、QL15、QL17、QP1b、QO5b；klc 4：QK12、QK14、QK15、QK19；kpc 1：QP4c） | 20 | 19 | QK14 |
| 其余 32 个（G01–G16、R18 / R19 / R20、m13、V12 / V13、Q07、guardTP、AT0null、HSold、TSskip、t0single / t0base / t0dir、rwunread、rawinj） | 32 | 31 | G16fences |

- **G11、t0dir、rwunread：** 在最终树上都被 c11 / c12 补的测试杀死，即 `test_fix2_absolute_records_root_inside_the_project_is_still_refused`、`test_branch_rewrites_single_change_from_another_source_to_platform_event_is_a_rewrite`、`test_branch_rewrites_unreadable_intermediate_commit` ✓。
- **QL14 / QL15：** 被杀死；对应测试断言 `self.adapter.calls == []`，且输出中没有 `adapter_call` / `base_set`（`tests/test_kos_lease.py`:1103–1124）✓。
- **§6 条件 2（清理工具 9 个变异，须带通过的对照复跑）：** 本 lane 在三个解释器上确认 9 / 9 被杀死，**满足**。

**QK14 与 G16 是否真的等价（独立判断）：**

- **QK14（`scripts/kos_ledger_check.py`:483，去掉 `isinstance(…number, int)`）：**
  - **在 CLI 层面等价。** 我写了区分测试 `dq14.py`，用 27 种输入分别跑原代码与变异：`number` 取 True / False / 1.0 / 30.0 / "1" / None / 0 / −1 / 2^70 / {} / [] / 1，各带或不带 `--accept-proposed`；`pr_ref` 取 "30" / [30] / 30。两边的 `(exit, tokens)` 完全相同。原因是 KW 的 schema 中 `integer` 明确排除 bool 与 float（`scripts/kos_workspace.py`:321），schema 不合格时 ledger 值不进入 `ctx.rows`。
  - **在函数层面可以区分。** 直接构造 `Context` 并改写 `ctx.values` 后调用 `mode_consistency`（`dq14b.py`），原代码报 `row_unresolved_field`，变异报 `[]`。所以 QK14 准确的定性是“经 CLI 不可达的防御检查”，而不是严格意义上的等价变异。见 FIX2-Q-03。
- **G16（`scripts/kos_ledger_check.py`:544，去掉 `fences != 1`）：** **真等价。**
  - `extract_kos_record` 的每个返回点中，`payload` 不为 None 的分支都显式写 `fences=1`（`scripts/kos_workspace.py`:1833–1860）。
  - 20000 例随机文档模糊测试中，“payload 存在但 fences ≠ 1”出现 0 次。
  - 同一批输入下，`kw.extract_kos_record` 与 `kos_validate.py` 私有的 `_extract_record`（只在本 lane 的副本内调用）在 envelope 与诊断码上 0 处不一致。这一项也作为 [FX2] 第 7 节“KW 共享库变更对全部调用点影响”的独立证据：调用点分布为 KC 3 处、KLC 4 处、KPC 5 处，KL 经 `load_records_checked` 调用。
  - G16 写不出区分测试，除非让共享库违反自己的不变式。

**本 lane 自加的 41 个变异（3.10 / 3.12 / 3.13 上结果相同）：**

| 目标 | 变异 | 结果 |
|---|---|---|
| S8-Q-01 步骤映射 | QA1：V-X-4 从 S8 移到既有的 S7（不新增键）；QA2：phase doc V-L01-25 的 S 列改为 `S3、S2`；QA3：V-L01-25 改登记到第二个步骤 S3 | 3 / 3 被杀死（`test_fixture_steps_equal_the_phase_doc_step_column`） |
| S8-Q-07 / R2S8-02 | QA4：边界改为 `(?![0-9])`；QA5：在 TS 末尾重复一个 main guard | 2 / 2 被杀死 |
| S8-Q-03 参数化负向对照 | QS1 / QS2 / QS3：在副本的 `kos_validate.py` 中分别去掉 KOS2293、KOS2436、KOS2290（binding）检查，只跑 TS | 3 / 3 被杀死（`test_parametrized_negative_controls_are_detected`） |
| S7-Q-03 R18 / R19 / R20 的同类 | R21：另一行的区段列；R22：来源由 S2 改为 S3；R23：KOS3418 的退出码由 0 改为 1；R24：退出码格写成 `1.0` | 4 / 4 被杀死 |
| S7-Q-02 / R2F1-06 KOS3418 转发 | L4：`blocking = list(view.diagnostics)`；L5：`FORWARDED_TOKENS` 加入 KOS3418；L6：CR 附注去掉“被过滤，不转发”；L3：去掉 `kos_lease.py`:604 的 token 过滤 | L4 / L5 / L6 被杀死；**L3 存活，等价**：KOS3418 的退出码为 0，已被 `exit_code != EXIT_PASS` 排除，token 过滤是冗余的 |
| R2F1-03 部分 / 先判定后调用 | L1：允许 `../` 逃逸出项目根；L2：只对 `record_unreadable` 先判定 | 2 / 2 被杀死 |
| KW 抽取 / KOS3527 | W1：放行过深的 envelope（`record_envelope_text` 不看 `ok`）；W5：同时还原 KOS3527 的映射与 exit-0 例外；W2：开栏改为 `startswith`；W3：KOS2113 上限 +1；W4：`mask_kos_record` 对多个 fence 也做遮盖 | W1 / W5 被杀死；**W2、W3 存活（测试缺口）**；**W4 存活**（函数层面可区分；KPC 调用点 `scripts/kos_plan_check.py`:561 / 662 之前有 `record_envelope_text` 判定，是否在调用层面等价未逐路径证实） |
| KPC 字段级生命周期 / A-01 | P1：顶层字段检查；P3：`updated_at` 回退；P4：AUTH 名 supplement 不解析；P6：任意位置插入；P2：去掉 `record_id` 检查；P5：`resolve_allowlist_ref` 恒返回 True；P7：迁移集合加入 `active → revoked` | P1 / P3 / P4 / P6 被杀死；**P2 存活，等价**（`record_id` 变化已被 L643 的顶层字段检查拦下）；**P5 存活，等价**（返回值在 `scripts/kos_plan_check.py`:691 未被使用）；**P7 存活（测试缺口）** |
| KC clone 守卫 | C1：未推送探针去掉 `HEAD`；C2：`--ignored` 探针去掉 `--ignore-submodules=none`；C3：只清除 `GIT_DIR` | 3 / 3 被杀死 |
| KLC `branch_rewrites` / 原始 sha / 环境清除 | K1：`seen` 不更新；K2：只比较时间；K4：空行分隔只认 `\n\n`；K6：`branch_rewrites` 置空；K7：只清除 `GIT_DIR`；K3：merge-base 不可读时当作空；K5：repository 键判定改为 `>= 2` | K1 / K2 / K4 / K6 / K7 被杀死；**K3 存活**（近似等价：merge-base 位于默认分支 first-parent 历史上时，L690 已报同一个 `record_unreadable`）；**K5 存活（测试缺口）**：随后的 `pulls/<n>` GET（含 3 个 `/`）会覆盖 `repository_body_raw_sha256` |
| TP | T1：AT0 骨架 `"number": 0` | 被杀死 |

- **S9-Q-01（首提交 KOS3102）：** FIX-2 没有工具侧改动，按 [S9D] G-2 留给 R5，因此没有可变异的新代码。本 lane 在 `6455a22` 上复现了 `--consistency` exit 1（KOS3102，RES-21），在 `3cbb8eb` 上为 exit 0，见第 2.7 节。
- **杀死率：**
  - 执行方的 52 个：50 / 52；去掉 G16（真等价）与 QK14（CLI 等价）后为 50 / 50。
  - 本 lane 的 41 个：32 / 41；去掉 L3、P2、P5（等价）与 W4（调用点等价，待证实）后为 32 / 37 = 86.5%。
  - 有意义的存活 5 个：W2、W3、P7、K5，以及近似等价的 K3。见 FIX2-Q-02。

### 2.3 §6 解除条件（项 3）

| 禁令 | 条件 | 状态（`fe6cb9a`，16:40） |
|---|---|---|
| `kos_cleanup --apply` | 1. FIX-2 已合并，两条 lane 复核 ≥ Pass with conditions，FIX-2 finding open 0 | 部分满足：已合并；本 lane 给出 Bounded Pass；Architecture 的结论未知（只核 hash）；FIX-2 的 finding 尚未处置 |
| | 2. 9 个清理存活变异被杀死，并经 Quality 带对照复跑确认 | **满足**（本报告第 2.2 节，三个解释器） |
| | 3. R2F1-01、R2F1-02 resolved；R2S5-04 resolved 或由 Human 接受为残余 | **未满足**：R2F1-01 / R2S5-02 停止；R2F1-02 部分修复（`ls-remote`、子模块递归停止）；R2S5-04 因 X-1 为否，保持已知限制 |
| | 4. WR 写明守卫与 base 集合语义 | 满足（`ops/workspace-resources.md`:148、:265–271） |
| | 5. 另签 `cleanup_task_resources` AUTH 并逐行点名 | 未满足 |
| | 6. 先做 dry-run 并附输出 | 未满足 |
| 真实 lease / adapter（R2 内不得解除） | R2F1-03 resolved；QL14 / QL15 / QL17 被杀死；R2S6-01 resolved 或被接受；R2S6-03 / 05 按 G-6；另一份 Decision | QL 项满足（本 lane 复现）；R2F1-03 部分修复（不带 `--assignment-id` 的 base 集合与默认分支绑定停止）；R2S6-01 未满足（X-1 否）；没有另一份 Decision |

**结论：** 两项禁令**仍然有效**。`ops/workspace-resources.md`:324–326 写明“两项禁令均持续有效”，与本表一致。解除须另签 Human AUTH；真实 adapter 禁令在 R2 内不得解除。

### 2.4 carried 项与范围（项 4）

| 项 | 状态 | 依据 |
|---|---|---|
| 1528 (a) KOS3527 改为 exit 2 | 已修 | `scripts/kos_workspace.py`:113；`UNVERIFIABLE_EXIT0_EXCEPTIONS` 为空（:1930）；G04 / W5 被杀死；CR:157 |
| 1528 (b) 原始响应体 sha256 | 已修（只报） | `scripts/kos_ledger_check.py`:813–822、:926–937；rawinj / K4 被杀死，K5 存活（FIX2-Q-02） |
| S7-Q-01 WR FIX1-Q-01 行的前置条件 | 已修 | `ops/workspace-resources.md`:314（前置条件列写了 9 项与 lease 项；“已满足”在本报告前就已写出，见 FIX2-Q-07） |
| S7-Q-02 KOS3418 转发登记 | 已修 | `scripts/kos_lease.py`:98；CR:129、:170–172；TR 断言集合等于 `FORWARDED_TOKENS`；G14 / L4 / L5 / L6 被杀死 |
| S7-Q-03 R18 / R19 / R20 | 已修 | `tests/test_kos_contract_registry.py`:263–299；R18–R24 共 7 个变异全部被杀死 |
| S7-Q-05 / S8-Q-02 工具侧 `branch_rewrites` | 已修（只报不拦） | `scripts/kos_ledger_check.py`:747–775；在真实分支上恰好报出一项 `t0_correction`（第 2.7 节） |
| S8-Q-01 步骤映射 | 已修 | `tests/test_kos_vrow_coverage.py`:150–179；fixture 零 diff；V12 / V13 / QA1–QA3 被杀死 |
| S8-Q-03 参数化负向对照 | 已修 | `tests/test_kos_templates_scratch.py`:128–149；TSskip / QS1–QS3 被杀死 |
| S8-Q-04 main guard | 已修 | `tests/test_kos_vrow_coverage.py`:187–198；guardTP / QA5 被杀死 |
| S8-Q-07 正则边界 | 已修 | Q07 / QA4 被杀死 |
| S9-Q-01 | 按 G-2 留在 R5（工具侧），按长期解释处理 | 首提交 KOS3102 已事先披露，并在 `3cbb8eb` 消除 |
| S9-Q-02 | 已修（披露 + 文件名规则） | 辅助运行原文以不同文件名保存（`t3/c12`、`t3/final`、`bdc-pre-run1`、`bdc-post-run1`、`mutation-*-final2`） |
| S9-Q-03 | 载体裁定：G-1，在 S10 PR 中执行 | `CHANGELOG.md` 零 diff，符合“FIX-2 不改 CL” |
| G-1 / G-2 / G-3 | 遵守 | G-1：CL 零 diff；G-2：RES-21 在首提交登记，`pr_ref` 与 T0 更正写在下一个提交，KOS3102 在删除与合并之前消除；G-3：有界类别为 13 行，预算 ≤ 15（`res20/do.log` P1 打印 `rows in class=13 <= 15`） |

**停止项与评估结论**（逐项见证据 FIX-2 节第 3、4、8 节）：
- **停止：** R2S4-04 改名；R2F1-01 / R2S5-02；R2F1-02 中的 `ls-remote` 与子模块递归；R2F1-03 中的 base 集合与默认分支绑定。
- **评估：** KOS3517 保持 1，符合 [FX2]:41“只有每个调用点仍 fail-closed、测试全部通过时才改”；R2F1-05 不新增码。
- **是否允许：** [FX2]:33 列举的停止原因是“新码、schema 变更、改冻结路径或改范围外文件”。执行方给出的原因是“须改既有测试”，原文没有逐字列出这一项，但属于共同限定“测试只追加”的范围，并且 [FX2]:190、:227 允许“停止的项如实列出并保持已知限制”。各项已在 WR 第七节、CR、PL 第十一节与证据中如实列出，因此判为**允许**。见 FIX2-Q-07。

**范围：**
- `19f61e2..fe6cb9a` 共 31 个文件，均在 AUTH 第 5 节 scope、W 与 SUPP-1 第 5、6 项之内，没有范围外文件。
- 以下路径零 diff：`schemas/`、`scripts/kos_validate.py`、`validate-kos.sh`、`docs/design/`、`docs/project-adaptation.md`、`.github/`、`core/`、`CHANGELOG.md`、`README.md`、VERSION、AGENTS、BOOTSTRAP、`tests/fixtures/kos_workspace_vrows.json`、`templates/docs/plans`、`templates/docs/authorizations`、`tests/test_ci_workflow_pins.py`、`tests/run.sh`、`tests/test_h01*`。
- `git diff --check` 干净。
- allowlist 的删除行是 R2S4-04 去重：从 S4-LEDGER-FIX 条目的 `new_file_prefixes` 中去掉 `human-seen/2026-10-01-1310-…`，并改写该条的 `source` 说明。这属于收窄，在 2.2 的范围内。

### 2.5 逐提交 CI（项 5）

13 个提交各有自己的 push 与 CI run，均为 success，各带 3.10 / 3.12 job 与 GitGuardian check。全部在合并（16:13:32）之前完成，最后一个在 14:16:20。

| c | 提交 | 提交时刻 | run |
|---|---|---|---|
| c1 | `6455a22` | 12:33:47 | 37177391691 |
| c2 | `3cbb8eb` | 12:43:30 | 37177836088 |
| c3 | `851456a` | 12:44:53 | 37177891659 |
| c4 | `8e48fc8` | 13:04:32 | 37178839051 |
| c5 | `4ac1c49` | 13:22:37 | 37179726588 |
| c6 | `9344c70` | 13:27:17 | 37179934283 |
| c7 | `dfbe3bd` | 13:33:14 | 37180229917 |
| c8 | `b007569` | 13:38:41 | 37180539171 |
| c9 | `151f38e` | 13:48:36 | 37180951719 |
| c10 | `0ea49f4` | 13:54:02 | 37181205168 |
| c11 | `dc65855` | 13:58:43 | 37181435693 |
| c12 | `5061ff5` | 14:04:43 | 37181752085 |
| c13 | `76bac97` | 14:15:10 | 37182265454 |

- **main push：** run 37188228125（`fe6cb9a`），16:13:34–16:14:32 +08:00（原值 08:13:34Z–08:14:32Z）；3.10 job 111394696478、3.12 job 111394696638 均 success。push 事件没有 GitGuardian，属正常。
- **推送方式：** repo activity 显示首次为 `branch_creation` 45390167336（12:34:15，after `6455a22`），之后是 12 次单提交 push。与 12:10 条目中“每个提交单独推送”的事先声明（Assignment:2479）一致，没有合并推送。

### 2.6 RES-20 T1 删除（项 6）

- activity 45394312150 `branch_deletion`，14:08:12 +08:00（原值 06:08:12Z），`before` 为 `386e98e4e05bd48290fcea6ca89bfc5212e5add9` ✓。
- 命令是 `git push origin --delete refs/heads/kos-workspace-001/r2-s9-changelog`（`res20/do.log`:16–17，rc=0）。`do.log` 与 `do.sh` 中 force / `-f` 的出现次数为 0 ✓。`do.log`:28 为 `BEFORE_MATCH` ✓。
- **前提：** 首推 CI 12:35:22 为绿；删除时 head `5061ff5` 的 CI 14:05:51 为绿；[S9D] 13:30 确认后 open 为 0 ✓。
- 分支现在 GET 返回 404 ✓。
- 写回在 c13 `76bac97`（14:15:10），在 T2（10-05 14:08:12）之内；`release_evidence` 为 receipt，`executor_statement` 是上面的命令，并注明了 T0 更正 ✓。
- **`pr_ref` 来源是非循环的：** `pr_ref` {29, `386e98e…`, `19f61e2…`, `#M-S1..S9`} 写在 c1（12:33:47）。来源 GET 的 mtime 都早于这个提交：`get/pulls29.json` 12:27:57、`commit-19f61e2.json` 12:27:58、`activity-res20.json` 12:27:58、`branch-res20.raw` 12:27:59。本 lane 解析 `pulls29.json`，得到 number 29、`head.sha` `386e98e…`、`merge_commit_sha` `19f61e2…`，与行一致 ✓。

### 2.7 RES-21 登记与 T3 复跑（项 7）

- **登记与 T0：** RES-21 在首个推送提交 `6455a22` 中登记（`executor_clock` 12:27:22，没有 `pr_ref`）。T0 更正与 KOS3102 已在 12:10 条目中事先披露。`3cbb8eb` 做了一次 T0 更正（→ `platform_event` 12:34:15），并补上 `pr_ref.number` 30 ✓。
- **本 lane 复现：** 在 clone 中临时 detach 到 `6455a22`，`--consistency` exit 1，诊断为 KOS3102 `row_unresolved_field` RES-21；在 `3cbb8eb` 上 exit 0 ✓。
- **T3 复跑**（clone 临时 detach 到 `fe6cb9a`，`dirty=0`，Python 3.12.14，16:27:35–16:27:52；显式传 `--default-branch origin/main`；之后恢复 `d68d1d6`，`dirty=0`）：
  - `--reconcile --accept-proposed --records-root docs/assignments --git-dir . --default-branch origin/main --discover-remote origin --discover-prefix kos-workspace-001/`：exit 0。RES-1..21 共 21 行全部 `drift: none`：RES-1 present，RES-2..20 absent，RES-21 present；唯一的诊断是 KOS3418（info）。
  - `--consistency`：exit 0，比较了 21 行。
  - `--registration --branch origin/kos-workspace-001/r2-fix-2-carried-batch`：exit 1，唯一的阻止项是已知的 RES-2 `registration_rewritten`（`d68d1d6`）。`registered_in_first_commit: true`，`first_commit` 为 `6455a22`，`merge_base` 为 `19f61e2`，`rows_on_default` 为 21。`branch_rewrites` 恰好一项：RES-21 在 `3cbb8eb` 的 `t0_correction`（`executor_clock` 12:27:22 → `platform_event` 12:34:15）✓。
  - 先用不是 git 仓库的 scratch 目录作为 project root 试跑，`--reconcile` 因 `ls-remote` 失败而 exit 2；随后改在 clone 中运行，得到上面的结果。

### 2.8 环境清单（项 8）

- **执行方：**
  - `env-check-1.log`（14:05:54）与 `env-check-2.log`（16:13:06）的窗口都从 12:25:22 起。各节完整：文件、目录、apt / dpkg mtime、venv、pip cache、pip `--user`、dist-info、`.pyc`、npm、worktree、`~/.kos`、TMPDIR、`/workspace` 按区域计数；`/workspace` 外的文件给出全量列表，没有截断。
  - root 与 box 用户分列：第二次 root 7 个文件、box 340 个文件，root 的全部是 `/tmp/*.log` 平台日志。
  - apt / dpkg 日志 mtime 仍为 2026-10-01 17:58:16；pip `--user` 中只有 3.13 的 `mss` 与 `websockets`，都早于窗口；新的 dist-info 为 0；`.pyc` 为 0。
  - 第二次检查在合并前 26 秒结束，没有覆盖到合并时刻；结果也尚未落库（已声明由下一个记录 PR 补记）。见 FIX2-Q-08。
- **本 lane 自查（自 2026-10-04 12:25 起，16:3x 执行）：**
  - `/var/log/apt/history.log`、`/var/log/dpkg.log`、`/var/lib/dpkg/status` 的 mtime 都是 2026-10-01 17:58:16；
  - `/usr/local`、`/opt`、`~/.local`、`/usr/local/lib` 下新的可执行文件或 dist-info 为 0；
  - 全盘（除 `/proc`、`/sys`、`/dev`、`/run`、`/workspace`）新的 dist-info / egg-info / `pyvenv.cfg` 为 0；
  - root 拥有的新文件，除 `/tmp/*.log` 外为 0；
  - pip `--user`：3.10 / 3.12 为空，3.13 为 `mss==10.2.0`、`websockets==17.1`（既有）。
  - **没有安装任何东西**，包括本 lane。

### 2.9 逐字节落库（项 9）

| 本地文件 | 仓库路径（`fe6cb9a`） | `cmp` | 字节数 / sha256 |
|---|---|---|---|
| 本 lane S9 报告 `/workspace/kos-ws-001-review/R2-S9-verification-quality.md` | `docs/reviews/KOS-WORKSPACE-001-R2-S9-verification-quality.md`（`b007569` 落库） | 相同 | 28720 B / `39937ebe034fd3036fee5a51d439453eeff4c0e4ea125a921b648b88574dd30c` |
| Architecture S9 报告（只核 hash） | `docs/reviews/KOS-WORKSPACE-001-R2-S9-verification-architecture.md`（`b007569`） | 相同 | 34660 B / `39cb9d7751717367924261648d209ca9517bdc104e5455f2c32449dc49cdf484` |
| [S9D] 1250 处置 | `docs/product-decisions/human-seen/2026-10-04-1250-S9-findings-disposition.md`（`b007569`） | 相同 | 33985 B / `245b170affb2e3a38ca70888091f4b7935eb56242341de08aa3b58d77cb148f5` |
| [FX2] 决策文件 | `docs/product-decisions/human-seen/2026-10-03-2341-FIX2-decision-auth-draft.md`（`6455a22`，首提交） | 相同 | 42268 B / `da5eb824f30a307ffd8c4ff5dec07cf88672f56c588206bb23849c8b577f3442` |

Human 12:10 的确认原话写在首提交 `6455a22` 的 History 12:10 条目（Assignment:2455 起）；13:30 的确认原话在 `b007569` 的 13:30 条目（Assignment:2528）✓。

### 2.10 open 计数（项 10）

- `docs/reviews/KOS-WORKSPACE-001-R1-disposition.md` 在 `fe6cb9a` 上的内容以 `19f61e2` 上的旧内容为严格前缀（96350 → 99710 字节），只追加。
- 追加的“§6 追加 15”恰好包含 12 个 ID：R2S9-01..06 与 S9-Q-01..06。每个 ID 在追加段中出现 1 次，在旧内容中出现 0 次。
- 处置与 [S9D] 一致：
  - R2S9-01、R2S9-02、S9-Q-03 为载体裁定；
  - R2S9-03、R2S9-04、R2S9-06、S9-Q-02、S9-Q-05 为 fix；
  - S9-Q-04 为 fix（流程）；
  - R2S9-05、S9-Q-01 为长期解释 + 已知限制；
  - S9-Q-06 为预算裁定。
- 计数句（disposition:1036–1037）：“243 + 12 = **255**”，open 0 ✓。
- 本报告新增 8 个 ID（FIX2-Q-01..08），加上 Architecture 的 FIX-2 ID（N_A，本 lane 未读），处置后应为 255 + 8 + N_A。

### 2.11 已披露的偏差（项 11）

| 偏差 | 是否真实 | 描述是否准确 | 影响 |
|---|---|---|---|
| c5 `4ac1c49` 的 author / committer 为 `t <t@x>` | 真实（`git log`） | 准确（证据 §8.5；History 12:44–13:34） | squash 后 main 上为 DoubleShy0N / GitHub，main 不受影响；没有泄露任何真实身份；只是 RES-21 分支与 PR #30 提交列表上存在错误归属。S10 删除分支后，`refs/pull/30/head` 仍保留该提交。改写须 force，不建议。见 FIX2-Q-06 |
| 停止项改为已知限制 | 真实：R2S4-04 改名、R2F1-01 / R2S5-02、R2F1-02 两项、R2F1-03 一项 | 准确，WR 第七节、CR、PL 第十一节、证据 §3 / §8.6 一致 | [FX2]:33、:190、:227 允许；后果是 §6 条件 3 与 adapter 条件无法以“已修复”满足。见 FIX2-Q-07 |
| §2.6 以外的过时措辞未改 | 真实：`ops/workspace-resources.md`:200（原始响应体 sha256“由 FIX-2 在 schema 允许时另加”，实际已加）、:278（KOS3204“评估由 FIX-2 承接”，实际已评估）、:332（T0 与 AUTH 生命周期“只能人工核对”，实际已有只报工具）；`ops/planning-lifecycle.md`:89–90（“工具侧的字段级核对由 FIX-2 承接”，实际已实现）；`tests/test_portable_ops_contracts.py`:96 注释“defined after the __main__ guard”（guard 已移到末尾 :272） | 准确。证据 §8.7 的“约 WR:277–278”实为 :278 一处，“约 WR:200”准确 | 只影响文档，没有行为影响；会误导读者以为这些功能还未实现。见 FIX2-Q-05 |
| c3 收紧既有断言 | 真实：`851456a` 改了 TLC / TPC 的 `UNVERIFIABLE_EXIT0_EXCEPTIONS` 断言各一处，以及 TR 中 tally、exit-0 集合、计数句的断言 | 准确（证据 §8.1） | 纯收紧：旧断言 `== {"KOS3527"}` 改为 `== frozenset()`，并加了 `CODES["KOS3527"] == (…, 2)`；没有删除，也没有放宽。这是 KOS3527 映射改变后的必然同步，[FX2] 只点名“同步 TR”，另两个文件作为偏差列出，可以接受 |

### 2.12 记录（项 12）

- **S9 checks 补记：** 12:24:40 条目（Assignment:2482）写入了 S9 的 checks 37176858726、37176920285，GET 原文在 `fix2-work/get/`（12:27:57–12:28:03）✓。
- **`updated_at`：** 本 lane 逐提交解析每个改动的 kos-record：
  - Assignment：12:31:00 ≤ 12:33:47；12:43:00 ≤ 12:43:30；13:38:00 ≤ 13:38:41；14:15:00 ≤ 14:15:10。
  - AUTH / Decision：12:10:00 ≤ 12:33:47。
  - 两处为模板或草案占位，不适用。
  - 没有一处晚于提交时刻 ✓。
- **AUTH-FIX-2** 在 `fe6cb9a` 上为 `active / unconsumed`。按 [FX2] 应在下一个记录 PR 中标 `consumed`。
- **状态字段：** `current_phase`（Assignment:10）、Current Phase（:529）、Next handoff（:531）仍写“FIX-2 … in progress”，T3 仍写 S9 的 10-05 12:24:40。没有写“停在 S10 之前，待两条 lane 复核 FIX-2”，也没有写 FIX-2 的合并事实。原因是 Human 16:12 的指示与合并都在最终 head（14:15）之后，属于固有滞后。见 FIX2-Q-04。
- **CHANGELOG：** 零 diff，正确。S9-Q-03 按 G-1 在 S10 PR 中修。

### 2.13 S9 报告下一步条件 1–13 逐条核对

| # | 条件 | 状态 |
|---|---|---|
| 1 | FIX-2 先有 Human 确认 | 满足（12:10；首提交 12:33:47） |
| 2 | S9 findings 处置，open 0（255） | 满足（13:30；`b007569` 落库） |
| 3 | T3 期限 10-05 12:24:40，F-6 兜底 08:24:40 | 满足（FIX-2 于 10-04 16:13:32 合并）；新 T3 见第 4 节 |
| 4 | 补记 S9 的 merge 与 checks | 满足（第 2.12 节） |
| 5 | RES-20 `pr_ref`、T1 删除、before 核对、24 小时内写回 | 满足（第 2.6 节） |
| 6 | RES-21 首提交登记；T0 更正与 KOS3102 事先披露 | 满足（第 2.7 节） |
| 7 | 状态同步 | 合并前满足；合并后滞后（FIX2-Q-04） |
| 8 | 环境清单从 12:25:22 起 | 满足；第二次检查早于合并 26 秒，尚未落库（FIX2-Q-08） |
| 9 | 测试在最终 head 上跑，`dirty=0`；变异证明；辅助运行原文用不同文件名保存 | 满足（`tests-final` 为 `76bac97` `dirty=0`）；14:10 条目的 `dirty=0` 描述不准（FIX2-Q-01） |
| 10 | 显式 `--default-branch origin/main` | 满足（`t3/run.sh`；本 lane 复跑同样显式传入） |
| 11 | 两项禁令持续有效 | 满足 |
| 12 | R-b 冻结输入包含 FIX-2；核对清单加 S9-Q-03 与 D-7 | 未到期（S10 事项），列入第 4 节 |
| 13 | 本 lane 与 Architecture 的 S9 报告逐字节落库 | 满足（第 2.9 节） |

**未披露偏差的检查：** 除 FIX2-Q-01（14:10 条目的 `dirty=0` 描述）与 FIX2-Q-07 中“WR:314 在 Quality 复跑前就写了‘已满足’”这两处措辞外，没有发现未披露的偏差。

## 3. 新 finding

| ID | 严重度 | 位置（基线 `fe6cb9a`） | 问题 | 建议 |
|---|---|---|---|---|
| FIX2-Q-01 | Low | `docs/assignments/KOS-WORKSPACE-001.md`:2595 | 14:10 交付核对写“各 `Ran 362 tests` OK（`dirty=0` 的 `5061ff5`）”，但没有日志支持：在 `5061ff5` 上的运行为 `dirty=2`（`tests-c13-*.log`，14:12:55，两份记录文件尚未提交）。真正 `dirty=0` 的是之后在最终 head `76bac97` 上的运行（`tests-final-*.log`，14:15:42–14:16:40）。代码与测试树相同，所以结论不受影响，但记录的描述不准确 | 在下一个记录 PR 的补记中改写为“代码与测试树 = `5061ff5`，工作区 2 个记录文件未提交（`dirty=2`）”，并写入 `tests-final` 的 head、`dirty=0` 与时间；今后“`dirty=0`”只写日志头实际打印的值 |
| FIX2-Q-02 | Low | `scripts/kos_plan_check.py`:620（P7）；`scripts/kos_ledger_check.py`:933（K5）、:753（K3）；`scripts/kos_workspace.py`:1825（W2）、:1848（W3） | 本 lane 自加的放宽类变异中有 5 个存活，暴露测试缺口：P7，生命周期迁移集合多出 `active → revoked` 仍放行；K5，repository 键判定写成 `>= 2` 时，`pulls/<n>` GET 会覆盖 `repository_body_raw_sha256`；W2，kos-record 开栏改为前缀匹配后，与 `kos_validate` 的语义分叉（例如 "```kos-record x"）；W3，KOS2113 上限差一；K3，merge-base 不可读时当作空（近似等价）。当前代码本身正确（模糊测试 0 处不一致），缺的只是测试 | 在下一个获授权的代码步骤（R5，或另行授权的步骤）中追加测试：断言 `AUTH_LIFECYCLE_TRANSITIONS` 与 PL 第五节逐项相等；用含 pulls GET 的 LiveObserver 用例锁住三个原始 sha 的归属；开栏的近似变体与 KOS2113 恰在上限的边界用例。S10 不需要处理 |
| FIX2-Q-03 | Info | `scripts/kos_ledger_check.py`:483；`tests/test_kos_ledger_check.py`:1194；`ops/workspace-resources.md`:314 | QK14 被判为“等价变异”。实际情况是 CLI 层面等价（27 种输入结果相同），函数层面可以区分（直接调用 `mode_consistency` 时原代码报 `row_unresolved_field`，变异不报），应定性为“经 CLI 不可达的防御检查”。G16 是真等价（结构不变式；20000 例模糊测试 0 次违反）。另有 L3（`scripts/kos_lease.py`:604 的 token 过滤冗余）、P2（`scripts/kos_plan_check.py`:640 被顶层字段检查覆盖）、P5（:616 的返回值在 :691 未被使用）三个等价变异 | 处置时把 QK14 的措辞改为“经 CLI 不可达”，可以选择追加一个函数级用例；L3、P2、P5 记为冗余代码或死返回值，留给 R5 清理，不要求修改 |
| FIX2-Q-04 | Info | `docs/assignments/KOS-WORKSPACE-001.md`:10、:529、:531 | 合并后的状态字段仍写“FIX-2 … in progress”，T3 仍是 S9 的期限，没有写“停在 S10 之前，待两条 lane 复核 FIX-2”。FIX-2 的合并（16:13:32）、main push run 37188228125、最终 head 复跑、env-check-2 与 T3 final 都还没有记入记录。这是固有滞后，记录 PR 只能在合并之后写 | 下一个记录 PR（S10 PR）同步这三处：写明 FIX-2 已合并（PR #30，`fe6cb9a`）、两条 lane 的复核与处置，新 T3 为 2026-10-05 16:13:32 +08:00、F-6 兜底 12:13:32；并补记上述各项 |
| FIX2-Q-05 | Info | `ops/workspace-resources.md`:200、:278、:332；`ops/planning-lifecycle.md`:89–90；`tests/test_portable_ops_contracts.py`:96 | §2.6 以外的过时措辞没有改（已披露）。它们把 FIX-2 已经做完的事写成“待 FIX-2”或“只能人工”；TP 的注释与 guard 的实际位置矛盾。没有行为影响 | 在 FIX-2 处置中为这几处指定载体（S10 若有 `ops/` 的写入范围就在 S10 改，否则留给 R5），并在 WR 第七节或 CR 附注中加一行指针；`tests/` 的注释须等允许改既有测试的步骤再改 |
| FIX2-Q-06 | Info | `4ac1c49`（RES-21 分支与 PR #30 提交列表）；证据 §8.5 | c5 的 author / committer 为 `t <t@x>`，原因是 13:08 在临时仓库导出了 `GIT_AUTHOR_*` / `GIT_COMMITTER_*` / `GIT_CONFIG_GLOBAL`。main 不受影响，没有泄露真实身份；但 S10 删除分支后，`refs/pull/30/head` 仍永久保留这个错误归属的提交。在 shell 中导出 `GIT_*` 是流程风险，与 R2F1-02 防的正是同一类变量 | 不改写（须 force 与 Human 确认）；在 FIX-2 处置中记为已知、仅限分支；把“提交前 `env | grep ^GIT_` 为空”写成执行方固定的提交前检查（History 已在执行，建议在 WR 或流程文档中固化） |
| FIX2-Q-07 | Info | 证据 FIX-2 §8.6；`ops/workspace-resources.md`:314、:324–326 | 停止原因“须改既有测试”不是 [FX2]:33 逐字列举的四类之一，属于以共同限定“测试只追加”加上 :190 / :227 作为依据，已如实披露，判为允许。另外，WR:314 在 Quality 复跑之前就把清理 9 项写成“**已满足**”（History 14:10 条目写的是“Quality 复跑未做”，两处不一致）；本报告已复跑确认，现在事实上满足 | 处置时由 Human 明示接受“须改既有测试”作为停止原因的解释；在下一个记录 PR 中把 WR:314 的依据补为本报告（Quality 在 3.10 / 3.12 / 3.13 上复跑 9 / 9） |
| FIX2-Q-08 | Info | box `fix2-work/env-check-2.log`（16:13:06）；Assignment:2603 | 第二次环境检查比合并（16:13:32）早 26 秒结束，窗口没有完全到合并时刻，结果也还没有落库。本 lane 的自查覆盖到 16:3x，没有任何安装 | 下一个记录 PR 补记 env-check-2，并写明窗口终点是 16:13:06；S10 的环境清单窗口从 16:13:06 起算，不从 16:13:32 起，以免出现空档 |

## 4. S10 的条件

1. **finding 处置：** FIX-2 两份报告（本 lane 的 FIX2-Q-01..08，与 Architecture 的 FIX-2 ID）都由 Human 处置，open 为 0，计数为 255 + 8 + N_A；两份报告在 S10 PR 中原字节落库，并追加 review 索引。
2. **CL-only Decision + AUTH（[S9D] G-1）：** `PD-` / `AUTH-KOS-WORKSPACE-001-R2-CL-FIX` 在 S10 开始前起草并经 Human 逐字确认，在 S10 PR 中执行，覆盖 R2S9-01、R2S9-02、S9-Q-03（按 FIX-2 合并后的 WR 第七节刷新），并须先于任何 tag / Release。S10 Entry 增加“该 Decision + AUTH 已确认”。
3. **R-b：** 冻结输入为 R2 最终 main 提交（`fe6cb9a` 或 S10 之前的最终 main），相对 `d68d1d6` 的 diff 包含 FIX-2；核对清单加入 S9-Q-03 与 D-7。
4. **预算（[S9D] G-3 / S9-Q-06）：** 有界类别目前已用 13 行（RES-9..21）；S10 为第 14 行；F-6 至多第 15 行（登记为 RES-22）；不得有第 16 行；R2 内不再开 FIX-3 或单独的 CL PR。分支删除 AUTH 只在其 `expires_at` 前、在预算内使用，到最后一次删除时标 `consumed`。
5. **删除 RES-21（T1，由 S10 执行）：**
   - `pr_ref` 为 {30, `76bac97dbc64c2a4abd59d2e7a701901a047dfc7`, `fe6cb9a8fcb2cb9233b65d58a0a58a3544e142c4`}，取自非循环 GET：`pulls/30`、activity 45390167336 及之后的 push、`branches`；
   - 删除前核对 before = `76bac97`；`git push origin --delete`，不带 force；
   - 删除后 GET 返回 404；activity `branch_deletion` 的 before 一致；24 小时内写回；
   - S10 自己的分支在首提交登记，按 G-2 写 `pr_ref`，并事先披露 KOS3102。S10 分支本身不在分支删除 AUTH 的覆盖范围内（T4）。
6. **AUTH-FIX-2** 在 S10 PR（下一个记录 PR）中标 `consumed`，不得用它开第二个 PR。
7. **D-7**（README、`docs/project-adaptation.md`:39–41；X-2 为否）保持待处理，并列入 R-b 核对清单。
8. **T3：** 新期限 2026-10-05 16:13:32 +08:00；F-6 兜底 2026-10-05 12:13:32 +08:00（由 Orchestrator 决定）。S9 的 T3（12:24:40）已由 FIX-2 合并满足。
9. **两项禁令继续有效：** `--apply` 的解除须满足 §6 全部条件并另签 AUTH（条件 3 在 R2 内只能由 Human 接受为残余）；真实 adapter 禁令在 R2 内不得解除。
10. **补记：** FIX-2 的合并（16:13:32，`fe6cb9a`）、main push run 37188228125、`tests-final`（`76bac97`，`dirty=0`）、T3 final、env-check-2；同步状态字段（FIX2-Q-04）；更正 14:10 条目的 `dirty` 描述（FIX2-Q-01）。
11. **环境清单** 从 16:13:06 起，到 S10 合并为止，不截断，root 与 box 分列，apt / dpkg mtime 单列。
12. **测试** 在 S10 最终 head 上跑，`dirty=0`，3 个解释器；辅助运行原文用不同文件名保存（S9-Q-02）。
13. **台账：** `--registration` / `--reconcile` 显式传 `--default-branch origin/main`。

## 5. 副作用（本 lane）

- **`git fetch origin`**（clone `/workspace/kos-ws-001-review/repo`；会话开始时一次，16:27 一次）：
  - `origin/main` 从 `19f61e2` 更新到 `fe6cb9a`；
  - 新建 `origin/kos-workspace-001/r2-fix-2-carried-batch` = `76bac97`；
  - 没有 prune，本地留有过时的远端跟踪 ref。
- **clone 临时 detach**（16:27:35–16:27:52）：先后到 `fe6cb9a`、`6455a22`、`3cbb8eb`，用于跑 KLC。之后恢复到 `d68d1d6`，`dirty=0`，clone 内 `__pycache__` 为 0。
- **GitHub GET**（`gh api`，只读）：PR #29 / #30 的 review comments、issue comments、reviews；open pulls；以及会话前段的 pulls/30、commits、runs、jobs、check-runs、repo activity、branches（RES-20 404、RES-21 200）。KLC `--reconcile` 经 `git ls-remote` 只读访问远端。gh CLI 可能留有本地缓存。
- **只读查看** `/workspace/kw001/`（执行方证据与 human-seen）；只把 `mut-fixq01.spec`、`mut-final.spec` 复制到本 lane 的 scratch。没有修改执行方目录，也没有修改其他会话的目录。
- **scratch：** `/workspace/kos-ws-001-review/tmp-f2/`、`/dev/shm/kq-f2/`、`/tmp/kq-f2-ovl/`。交付前删除，保留 `repo/`。
- **写入：** 只新建了本报告 `/workspace/kos-ws-001-review/R2-FIX-2-verification-quality.md`。
- **没有做的事：** 没有安装任何东西；没有 commit / push / PR / merge / 删分支 / 评论；没有接受 Decision，也没有消费 AUTH。

## 6. 收尾

- **已授权：** 本 lane 的只读复核（Human 16:12 指示，[FX2] 第 7 节）：GET、`git fetch`、scratch 副本中的测试与变异、本报告写到 box。
- **待授权：**
  - Human 处置 FIX2-Q-01..08，以及 Architecture 的 FIX-2 ID；
  - Human 逐字确认 CL-only Decision + AUTH（G-1）；
  - S10 的开始（S10 Entry：S9 与 FIX-2 已合并，FIX-2 的 finding 已处置，CL-FIX 已确认）；
  - S10 中对 RES-21 的 T1 删除（在分支删除 AUTH 与预算内）；
  - 任何 `--apply` / 真实 adapter 禁令的解除，都须另签 AUTH，真实 adapter 禁令在 R2 内不得解除。
- **Blocker：** 无。S10 不被本 lane 阻断，但在第 4 节第 1、2 项完成之前不得开始。
