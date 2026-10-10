# KOS-WORKSPACE-001 R5 Rev 2 增量复核 findings 处置（供 Human 逐字确认）

**确认方式：** 回复中逐字写出“确认 R5 Rev 2 增量复核处置 `2026-10-08-2050-R5-Rev2-rereview-disposition.md`，sha256 `<本文件完整 sha256>`，全部按默认（H-1..H-12）”；若不按默认，逐项写明。确认时间以聊天时间戳为准，记为 +08:00。

**本文件不签发、不消费任何 AUTH，不授权开分支、推送、PR、`@codex review` 评论、删除或 merge。** 所有项的默认处置都是在 Rev 3 中修正，不要求你接受任何已知限制。标“**AUTH-R5 scope 字面**”的项会改动 Rev 3 批准文本中 AUTH-R5 草案的文字；标“**修正 [RAD] 字面**”的项会改写 20:29 已确认处置中的个别措辞，意图不变。你确认本文件后，[RAD] 中相应的措辞以本文件为准。这些项都要等你按 HD2-7 确认 Rev 3 批准文本之后才生效。**没有任何一项修改 [ARD]、[APR] 或 S10 R2A 裁定（R-1 (b)）。**

**缩写：** [RAD] = R5 R-a 处置（`95569139…9258`，20:29 确认）；PH / BD / DA / CM = Rev 2 的 phase doc（`4e798ed6…2a73`）、BDA-R5（`0a41daf6…ab42`）、批准文本（`f90859a7…fd1b`）、change map（`22c543ed…438b`）；KW / KLC / KPC / KC 行号以 `717d06e` 为准。

## 0. 事实

- **输入（sha256 已复算一致）：** AR2 `/workspace/kos-ws-001-review/R5-Ra-rev2-architecture.md`，31243 B，`0d748d696b18d92a8d37851f02ede275a6bae0d0f64809bacc0195ff07790524`；QR2 `/workspace/kos-ws-001-review/R5-Ra-rev2-quality.md`，21245 B，`10404db702c4c5c20d5cc7cdc4aa392a22d47dcae532cd019e8a95aa1844430b`。
- **结论：**
  - AR2：**Pass with conditions**，无 Blocker / Major。R5Ra-02..14 关闭；R5Ra-01 部分关闭，余项转为 R5Rb2-01。新增 Minor R5Rb2-01..06、Note 07..09；建议 01、02 在 Rev 3 修正。
  - QR2：**Pass with conditions**。R5Ra-Q 关闭 11 项（其中 Q-03、Q-04、Q-12 附 Low 残留，Q-01、Q-05 附 Info）；Q-02（Low）与 Q-09（Medium）仍开放。新增 Medium R5Ra2-Q-01、Q-02（交确认前的 blocker），Low Q-03..07，Info Q-08；另列出 CM 未记载的 6 处改动。
- **两条 lane 共同确认：** 五项不变量未放宽；sha 链无环；G-2 / P-25 在 A-2 (7) 之内；CM 的“8 行”计数正确，[RAD] G-2 的“6 个调用点”有误（实为 8 行 10 次调用）。
- **Executor 复算：** 第 1 批 RES-8..22 的 `rows_sha256`（字符串序）为 `e3f8ba4d5e69403d8155efa33b0cf74c56aaf4dc6ddf9c072bb737934d19868a`，数值序为 `e9c5dc5a…9cab`，与 QR2 一致。

## 1. 需要你拍板的项（默认均为 Rev 3 修正）

- **H-1（R5Ra2-Q-01 Medium + R5Rb2-08 Note；即 R5Ra-Q-09 残留）RES-23 被接受形态与工具实际输出不符：** QR2 在 c1 模拟上用真实 GET 实测：`tool_result.diagnostics` 为 KOS3415（`$.predicates[4]`，`res_id` RES-23）加 3 条 KOS3418，工具 exit 2。
  - **默认：** 被接受形态改为上述实测值，写明 3 条 KOS3418 的路径（三个扩展的 `.version`）。receipt `exit_code` 2；谓词 4 `observed` 用工具键名与 40 位 sha：`merged: true`、`observed_head_sha` `117f9f487934cfecf98c9cab1bfedd4c0b2f37d9`、`observed_merge_commit` `717d06eb40416abd714e2a26f68cf6f0834718c8`、`pull_status` 200。c1 推送后，两条 lane 再实测一次，原文落入 R5 evidence；与写定形态不符即停止。改 PH 第 4.2 节与 BD 第 2 节 scope、第 3 节。**修正 [RAD] 字面**（G-6 的“全部诊断恰为 1 条 KOS3415，路径 `pr_ref.merge_authorization_ref`”）。
- **H-2（R5Ra2-Q-02 Medium）cW 之后才产生的证据无法记入 cW 的 History：**
  - **默认：** 按 S10 先例（AS:2939）分层：
    - cW 的 History 只记录 cW 之前已有的证据：H 上的 run ID、Codex、lane 结论；cW 内容上本地运行的 `--size` 与复算（G-3 第 1 部分不变）。
    - cW 自身的 check run ID、Codex 结果、两条 lane 对 cW 的核对结论，在 merge 前保存在 box（sha256），merge 后由 REC-1 补记，原字节落入 `docs/evidence/KOS-WORKSPACE-001-R5/`。
    - M-S1 的条件改为“两条 lane 已向你报告对 cW 的核对（box 报告 sha256），CI 全绿，Codex 条件满足”，不要求已记入 History。
    - **预算约束：** REC-1 的补记只用 G-3 预算中的第 2 行。第 2 行已被 T2 回落或重做占用时，按 G-3 停止规则报你，补记随新 Decision 承载的第一次记录事件落库，不得登记第 3 个 `r5-` 行。
  - 改 PH 第 3.1 节 merge 前条件、第 3.2 节 cW 行与 REC-1 行、第 4.1 节，以及 DA 第 2 节第 3 项（`#M-S1` 条款文字；批准文本尚未确认，不构成修改已确认的 Decision）。
- **H-3（R5Rb2-01 Minor；即 R5Ra-01 余项 + R5Ra-Q-01 Info）为传递上限需要改函数签名，Rev 2 字面不允许：**
  - **默认：** 允许下列函数增加可选关键字参数 `limits=None`（`None` 回落 `DEFAULT_LIMITS`），并在其调用处传入；除此之外不改动：KC `load_at_commit`、`check_snapshot`、`kw_record_path`；KPC `record_files`、`mode_fast_path`、`check_assignment`、`auth_lifecycle_change`；KLC `find_record_file`。
  - `tests/test_kos_templates_scratch.py` 的允许范围写明三项：对照对象与 as-of、一个读取顶层 ref 的小 helper（glob 限于 `KOS-WORKSPACE-001-*.md`）、相应的 docstring。
  - 改 PH 第 3.2 节 c1 / c3 行与 §7.4 第 2 项。**AUTH-R5 scope 字面**（DA 第 4 节）。**修正 [RAD] 字面**（G-2 的“只限调用点”，以及“6 个调用点”应为 8 行 10 次调用）。
- **H-4（R5Rb2-02 Minor + QR2 第 4 节 Info KLC:618）同一工具内两条读记录路径的上限不一致：**
  - **默认：** 采用 AR2 的选项 (a)。KC:519、KC:549、KPC:170 的 `load_records_checked` 与 KLC:618 的 `extract_kos_record` 传入同一个上限对象（KLC:131、:543 已有先例，:543 保持 `--size` 的特殊上限）。V-ARC-10 覆盖这些路径。
  - **AUTH-R5 scope 字面**（DA 第 4 节的 KC / KPC 限定加入这些调用）。它超出 A-2 (7) 的字面，但属其目的之内，**不修改 [ARD]**。
- **H-5（R5Rb2-03 Minor + R5Ra2-Q-04 Low）`profile_limits(project_root)` 会忽略 `--profile`：**
  - **默认：** 函数改为 `profile_limits(profile: Mapping | None)`，对已加载的 Profile 求值，取法同 KLC:163–166。KPC、KLC 传入 `ctx.profile`。KC 经 KW 共享读取函数，从 `--project-root` 的默认路径读一次；Profile 存在但不可读时报 `observation_input_invalid` 并 fail-closed，不静默回落。V-ARC-10 增加 `--profile` 用例与不可读用例。
  - 改 PH 第 3.4 节 (6) 与 P-25。**AUTH-R5 scope 字面**（“one shared helper call each”改为“shared kos_workspace helpers”）。
- **H-6（R5Rb2-04 Minor + R5Ra2-Q-05 Low；即 R5Ra-Q-04 残留）第 3.7 节清单不完整：** 漏列 [APR] 第 13 项的“c3 的 check”，AS:2945 的提交后复跑日志，以及 2 个空 `.err` 文件。
  - **默认：** 全部按原字节补列，S10-postmerge 清单从 10 个文件 50601 B 增至 17 个文件 295118 B，路径仍在 scope 内，不进 envelope：
    - `get/cr-117f9f4….json`（13528 B，`93a791e1…a8d8`）、`get/runs-117f9f4….tsv`（91 B，`dc4b1dfd…d3eb`）；
    - `tests-c3post-3.10 / 3.12 / 3.13.log`（65909 / 82495 / 82494 B，`b8ca3907…fa72` / `3530f2c9…f5be` / `c82cdf10…c48d`）；
    - 两个 0 B 的 `.err`（`e3b0c442…b855`）。
  - History 写明两点：`tests-c3post-<v>.log` 即 AS:2943 / :2945 所称的 `tests-c3-<v>.log`；`assignment-diff-c3.txt` 中的 `"head": "HEAD"` 在运行时（16:02:23）为 `117f9f4`，依据是该提交时刻 16:02:19（`pulls/32/commits`），且 PR #32 共 4 个提交、其后无提交。
  - `env-check-c3.log` 的大小例外不变。改 PH 第 3.7 节与 §7.4 第 11 项。
- **H-7（R5Rb2-06 Minor + R5Ra2-Q-07 Low）证据目录只按前缀限定，且缺少“只新增”的要求：**
  - **默认：** 两个 evidence 目录只放非 `.md` 的机器输出（`.json`、`.txt`、`.log`、`.tsv`），“测试日志摘要”改为原字节日志，摘要写进 History。`docs/evidence/KOS-WORKSPACE-001-R5/`、`…-R2-S10-postmerge/`、`docs/product-decisions/human-seen/`、`docs/reviews/`（W 的两个 append-only 文件除外）只允许新增文件。§7.4 第 1 项改用 `git diff --name-status`（这些前缀下只允许 `A`），另加检查：两个 evidence 目录中没有 `kos-record` 围栏。
  - 改 PH 第 3.1、3.7 节与 §7.4。**AUTH-R5 scope 字面**（只收窄：“byte-identical non-Markdown machine outputs, new files only”）。
- **H-8（R5Rb2-05 Minor）change map 与 Rev 2 复核报告不在落库与绑定中：**
  - **默认：** c1 落库清单加入：CM Rev 2 与 Rev 3 change map（原字节，human-seen）；AR2、QR2 与 Rev 3 差异核对报告（`docs/reviews/`）。DA Rev 3 第 1 节的表加 Rev 3 change map 的 sha256；它位于 DA 上游，不会成环，CM 也不写 DA 的 sha。DS“§6 追加 19”的关闭记录引用这些报告的 sha256。改 PH 第 3.2 节 c1 行、第 5 节，以及 DA 第 1 节。
- **H-9（R5Ra-Q-02 残留 Low + R5Ra-Q-03 残留 Low + R5Ra2-Q-03 Low + R5Ra2-Q-08 Info）验证口径补全：**
  - **默认：**
    - V-ARC 表加“命令 / 测试名”列；V-ARC-2 写定值 `e3f8ba4d…868a`（第 1 批，字符串序），并以数值序值 `e9c5dc5a…9cab` 作为负对照；V-ARC-10 改为结构测试：扫描 KC / KPC / KLC 中 `record_envelope_text(`、`load_records_checked(`、`extract_kos_record(` 的调用均传入 `limits`，`--size` 那一处除外。
    - 第 3.3 节补入 AS:2793 的 P7 / A1（`active → revoked`）与 AS:2794 的 A4 对拍用例（R2Rb-07）。
    - 第 6 节写明 c1 / c2 的 `--consistency` 与 `--closeout` 预期：c1 有 KOS3102 `$.rows[RES-24].pr_ref`（R2S9-05 已知限制，c2 后消失）。
    - X3 的“通过”按模式分写：`--closeout` 恰为 KOS3101（RES-1、RES-24）加 3 条 KOS3418；`--consistency` 恰为 3 条 KOS3418；REC 行存在时相应调整。**修正 [RAD] 字面**（G-10 (a)）。
- **H-10（R5Rb2-07 Note + R5Ra-Q-05 Info）Codex 请求与 👍 判据：**
  - **默认：** 自动 review 只覆盖 PR 打开时的 head；此后每次推送（含 c2）各发一条请求。“请求评论上的 👍”须满足：请求的 `created_at` 晚于该 head 的推送，且从请求到 merge 之间没有新推送。AUTH-R5 scope 已写“after the pull request is open, one … per push”，字面不变。**修正 [RAD] 字面**（G-5 的“自动 review 替代 c1 / c2 的请求”与 👍 判据，属收窄）。
- **H-11（R5Rb2-09 Note + R5Ra2-Q-06 Low；即 R5Ra-Q-12 残留）人工核对项补全：**
  - **默认：**
    - §7.4 第 2 项补写：`kos.planning` 在 base 与 c1 之间只有 `phase_docs`、`authorization_history` 各尾部追加 1 项，其他键逐字不变，c1..head 零差异；JSON diff 原文落入 R5 evidence。
    - 占位检查改为白名单：新记录中 `<…>` 只允许 `<n>`、`<slug>`、`<seq 三位>` 等模式文本，任何其他 `<…>` 都算命中；这样能覆盖 [ARD]:51、:56 的 `<写入时刻 +08:00>` 与 `<时刻>`。
- **H-12（QR2 第 5 节 CM 未列出的 6 处改动；Info，未立 ID）：**
  - **默认：**
    - (1)(2) Rev 3 恢复 PH P-1..P-15、BD P-21、P-24 与 DA P-16..P-19 的“备选”及其依据，Rev 1 原文能保留的照录，被 G 项改写的则写出新的备选，确保“不答即按默认”时你仍能看到全部可选项；恢复 BD 第 1 节“其余 14 个 `r2-` 行已 `released`”。
    - (3) 改正 DA 第 6 节标题。
    - (4) DA 第 5 节“S1 / REC 以外”属更正，记入 Rev 3 change map。
    - (5) PH 第 0 节定义 [RBD] = R-b findings 处置（`6b22bfba…5af1`，Human 2026-10-08 14:54 +08:00 确认）。
    - (6) `decision_source` 中的 [RAD] 时刻按分钟精度写为“2026-10-08 20:29 +08:00（聊天时间戳，分钟精度）”，不补零秒。
    - Rev 3 change map 逐条记载上述改动。

## 2. 计数

| ID | 严重度 | 处置 | H |
|---|---|---|---|
| R5Ra2-Q-01 / R5Rb2-08（R5Ra-Q-09 残留） | Medium / Note | fix | H-1 |
| R5Ra2-Q-02 | Medium | fix | H-2 |
| R5Rb2-01（R5Ra-01 余项） | Minor | fix（scope 字面） | H-3 |
| R5Rb2-02 | Minor | fix（scope 字面） | H-4 |
| R5Rb2-03 / R5Ra2-Q-04 | Minor / Low | fix（scope 字面） | H-5 |
| R5Rb2-04 / R5Ra2-Q-05（R5Ra-Q-04 残留） | Minor / Low | fix | H-6 |
| R5Rb2-06 / R5Ra2-Q-07 | Minor / Low | fix（scope 字面，收窄） | H-7 |
| R5Rb2-05 | Minor | fix | H-8 |
| R5Ra2-Q-03、R5Ra2-Q-08（R5Ra-Q-02、Q-03 残留） | Low / Info | fix | H-9 |
| R5Rb2-07（R5Ra-Q-05 Info） | Note | fix | H-10 |
| R5Rb2-09、R5Ra2-Q-06（R5Ra-Q-12 残留） | Note / Low | fix | H-11 |
| QR2 第 5 节 6 处（未立 ID） | Info | fix | H-12 |

- 新增 17 个 ID（AR2 R5Rb2-01..09 共 9 个，QR2 R5Ra2-Q-01..08 共 8 个）：基数 318 + 17 = **335**。新增 ID 全部按 fix 处置，无 `accept`。
- 尚未关闭的前轮 ID：R5Ra-01、R5Ra-Q-02、R5Ra-Q-09。这 3 个 ID，连同 17 个新 ID，在两条 lane 对 Rev 3 的差异核对确认后关闭，届时 open = 0。前轮其余 24 个 ID 已由 AR2 / QR2 确认关闭。

## 3. 下一步

1. 你确认本文件。
2. Executor 出 Rev 3：phase doc → BDA-R5 → Rev 3 change map → 批准文本，按此顺序重算 sha。只读，不写仓库。H-3、H-4、H-5、H-7 进入 AUTH-R5 草案 scope 字面；H-2 进入 `#M-S1` 条款文字。
3. 两条 lane 只核对 Rev 2→3 的差异与本文件各项。
4. 你按 HD2-7 引用 Rev 3 批准文本的 sha256 逐字确认，之后才进入 R5-S1 Entry（E1–E6）。本文件、AR2 / QR2 与差异核对报告在 c1 落库，DS“§6 追加 19”记入本轮。
5. 两项禁令持续有效；RES-23 保持 `live`；R2A 保持 `active`，在 S1 c1 之前不使用。
