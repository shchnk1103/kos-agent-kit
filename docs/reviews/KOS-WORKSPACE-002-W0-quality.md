# KOS-WORKSPACE-002 W0 只读审阅（Quality lane）

- **审阅者：** Grok Bot executor（Quality lane），只读；2026-10-15 22:44–22:54 +08:00。
- **指令：** Human 2026-10-15 22:41 +08:00 原话「全部按默认，先发两位审阅者审 W0」。
- **基线：** `kos-agent-kit` `main` = `bedee83cd65dee5148d6475b5f971de183adf097`。核实方式：在 `/workspace/kos-ws-001-review/repo` 执行 `git fetch` 后，`origin/main` 与 `ls-remote refs/heads/main` 都等于该值。随后用 `git archive bedee83` 导出到 scratch，所有验证器和测试都在导出副本中运行。
- **独立性披露：** 本 lane 与执行线共用同一台 box，也共用同一个 gh 账号 `shchnk1103`。本次没有触碰 `/workspace/kw001/kos-agent-kit`，也没有读取或运行 `/workspace/kw001/wbrlg-audit/kos-agent-kit`。没有读取 Architecture lane 的任何报告或 scratch：`/workspace/kos-ws-002-review/w0ra/` 未打开。
- **输入：** sha256 与字节数全部自行复算，与派发值（含简写）一致，没有不符项。

| 文件（`/workspace/kw001/human-seen/`） | 字节 | sha256 | 角色 |
|---|---|---|---|
| `2026-10-15-2230-WBRLG-gap-audit-plan-draft.md` | 32352 | `ea9c3458a8154e09bfe58e7897d843d62ff694ed97fda9fd4389e5a1c70a1730` | 背景（同时核对） |
| `2026-10-15-2300-KW002-founding-change-map.md` | 6514 | `a53bb0cfbf47a3a8e2627964848e52618899b2a78433f6523e65868b6d7d5244` | 范围内（下称 CM） |
| `2026-10-15-2305-KW002-assignment-draft.md` | 9089 | `8a79953f86b0d36b45055aa20e02463a0df7c9e527ac48a3a50b0900ff025129` | 范围内（AS） |
| `2026-10-15-2310-KW002-approach-decision-draft.md` | 3793 | `dc835514b10b45ea800bda7c72d9ec545e92e39e6399df0b115fa9ec8d423c51` | 范围内（AP） |
| `2026-10-15-2315-KW002-plan-draft.md` | 4652 | `28482d2962db6b9405b8e32af81415615c4bf3049f13e7eaa821df2d9417cb62` | 范围内（PL） |
| `2026-10-15-2320-KW002-plan-decision-draft.md` | 2765 | `a8f27003289b38bcd44c8bfda498e42d3f5d50646a7d44d5cfca883bd8f29ed3` | 范围内（PD） |
| `2026-10-15-2325-KW002-plan-only-auth-draft.md` | 3741 | `7c90d2a077adb02a43d6377f03772cdf859401bfb1760be3452cb020952e92ec` | 范围内（AU） |
| `2026-10-15-2330-KW002-W-DOC-phase-doc-draft.md` | 13272 | `08ad7033281be847f3748f79bdf2daa734fcc3686f6a0936b3b5a463b5055ae6` | 仅参考 |
| `2026-10-15-2340-KW002-W-DOC-decision-auth-draft.md` | 5884 | `5af14825e0986fbc8b48d41395c896dd272f1d101784a28a90fc7d1b9f1dd0a3` | 仅参考 |

- **派生值：** 按 PL:1 的说明，落库的 plan 取 2315 文件第 1 行之后的全部字节，共 4483 B，sha256 `44094a8e5f75c2f7c6574b437d0fc8183006a36e3c98d13f1d0f3e1525b5d070`，git blob `f7ae3f7151612317a65ebc84454a5bd1a505a5eb`。

## 结论

**Pass with conditions**

- 6 份草案的方向、Q1–Q8 的主体以及 AUTH 的大框架与审计草案和 001 的先例一致。001 的事实（两位 reviewer 的 agent id、`plan_only` 由 closeout Decision 签发的先例、HD-6、D33-7、001 Stop Condition）逐条与 `bedee83` 一致。4 份记录在 scratch-root 上 `kos_validate` 的 `structural_result` 都是 `pass`。
- 但有 4 项 High，必须在 Human 确认 CM 之前修正：
  - **Q-01：** 立项 PR 的 merge 与“合并时删除 head 分支”只出现在确认原话中。两份 Decision 的 `outcome` 都写明不授权 merge 与删除，AUTH 也排除了这两项，因此这项授权在记录中没有可机读的落点，并与多处文字矛盾。
  - **Q-02：** 合并时删除 head 分支与 Kit 合同 `ops/workspace-resources.md:222` 冲突，而 merge 授权没有写明这是对 :222 的一次性例外。
  - **Q-03：** 确认原话只绑定 CM 与 plan 的 sha256，4 份记录草案（scope、exclusions 都在其中）的字节没有被任何 sha 绑定。
  - **Q-04：** Assignment 的 `kos.planning` 缺少 schema 必填键 `plan_git_blob`。现有工具会报 KOS3403 `extension_schema_invalid`，`kos_plan_check --lifecycle` 以 exit 2 结束。
- 还有 Medium 5 项（Q-05..Q-09）、Low 3 项、Info 3 项。
- 无 Blocker。这些问题都可以在草案层修正，目前没有任何写入或外部动作发生。

## (a) kos-record 块与 schema / 验证器（实测）

**方法：**
- 4 个 `kos-record` 块按草案说明落库：去掉第 1 行 HTML 注释，Decision 按 V-TPL-1 的做法放进 scratch 的 `docs/decisions/`。
- 占位做两种处理：(i) 原样保留；(ii) 用合理值填充：时刻填 `2026-10-15T23:50:00+08:00`，plan sha / blob 填上面的派生值，`<…>` 填 CM 的 sha256，原话填占位文本。
- scratch-root 为 `templates/` 的副本，可选加入 001 的全部记录（同 `tests/test_kos_templates_scratch.py:33-46`）。命令：`python3 -B scripts/kos_validate.py <root> --as-of 2026-10-15T23:59:00+08:00 --format json`。
- 扩展部分另用 `kos_workspace.interpret_extensions` 与 `kos_plan_check.py --lifecycle` 检查。

| 情形 | exit | `structural_result` | 诊断 |
|---|---|---|---|
| D 对照：只有 templates | 0 | pass | KOS2006（模板 Profile 的 TODO，预期） |
| A：templates 加 002 记录（已填占位） | 0 | pass | KOS2006；KOS2401 ×2（引用的 KOS-WORKSPACE-001 不在 root 中，预期）；**KOS2243 ×3**（AP、PD、AU 的 Status mirror） |
| B：templates 加 001 记录加 002 记录（已填占位） | 0 | pass | KOS2006；**KOS2243 ×3** |
| C：002 记录保留占位 | 0 | pass | KOS2217 ×4（`<确认后写入时刻>`）；KOS2291（`<确认时刻>`）；KOS2290（`<plan sha256>`）；KOS2401 ×2；KOS2243 ×3。这些都由占位引起，属于预期 |
| H：6 份草案原字节（含第 1 行注释）直接放入 record roots | 0 | pass | 同 C；另有 CM 与 PL 报 KOS2103（不是记录文件，本来就不应放进 record root） |
| E：B 再删去 Status 行中的“（Human 确认之后才成立）” | 0 | pass | **只剩 KOS2006** |
| F 负对照：E 中 AU 的 `issuer_role` 改为 `Product Lead` | 0 | pass | KOS2006 加 KOS2437 |
| G 负对照：E 中 AU 的 `expires_at` 早于 as-of | 0 | pass | KOS2006 加 KOS2293 加 KOS2296 |

**逐块结论（已填占位）：**

| 块 | `kos_validate` | 扩展 / 工具 |
|---|---|---|
| AS `KOS-WORKSPACE-002` | 通过，mirror 一致 | `kos.planning` → **KOS3403 `$: missing plan_git_blob`**（`schemas/kos-planning-v1.schema.json` 的 `assignment_extension` 必填键为 `version, plan_path, plan_sha256, plan_git_blob, plan_ref`）；另有 KOS3418 ×2（`1.0-proposed`，预期） |
| AP `PD-KOS-WORKSPACE-002-APPROACH` | KOS2243（AP:28） | — |
| PD `PD-KOS-WORKSPACE-002-PLAN` | KOS2243（PD:28） | — |
| AU `AUTH-KOS-WORKSPACE-002-PLAN` | KOS2243（AU:37）；`"kind": "file"` 的 binding 被接受 | — |

**工具层：** 把 4 份记录、plan 与两份 human-seen 原字节放进 `bedee83` 导出副本的对应路径后运行：
- `kos_plan_check.py --lifecycle KOS-WORKSPACE-002 --records-root docs/assignments --records-root docs/product-decisions --records-root docs/authorizations --accept-proposed --as-of 2026-10-15T23:59:00+08:00`：**exit 2**（KOS3403）。
- 只在 AS 中补上 `"plan_git_blob": "f7ae3f71…05a5eb"` 后重跑：**exit 0**。此时只剩 KOS3418 ×2，`plan_approval.approved: true`，binding 的 `actual_sha256` / `actual_git_blob` 与落库 plan 一致，AUTH 链 `exit_code: 0`。这一变异证明 KOS3403 唯一的原因就是缺这个键。
- 同一落库副本上运行 `bash tests/run.sh`：386 个测试 OK（基线 `bedee83` 也是 386 OK）。也就是说，现有测试覆盖不到 002 记录的上述缺陷（见 Q-09）。

## (b) file:line 引用与 `bedee83` 的一致性

**范围内 6 份文件：** 用脚本匹配 `路径:行`，并人工补查不带路径的引用。
- `ops/workspace-resources.md:96-97`（CM:44）：一致。原文是台账外删除的 24 小时写回规则。
- `ops/kos-2.1-operational-maturity.md:18-19`（CM:45）：第 18 行是空行，引文实际在第 19 行（偏 1 行）。引文只截取了半句；第 19–20 行接着写“合并后通过一份可追踪的 closeout 更新这些事实；它可以是文档 PR”（见 Q-11）。
- 非行号事实：
  - 两位 reviewer 的 agent id `fcb4dac4-…-1fe9f9e` / `a5c8e452-…-be2a3668c72d` 与 `docs/assignments/KOS-WORKSPACE-001.md:21-22` 一致。
  - “001 由 `PD-KOS-WORKSPACE-001-R1-CLOSEOUT` 签发 `plan_only`”（PD:33）与 `docs/authorizations/KOS-WORKSPACE-001-plan-only-2.md:23` 一致。
  - HD-6（AS:61）与 `KOS-WORKSPACE-001.md:578` 一致。
  - D33-7（CM:50）与 `docs/product-decisions/human-seen/2026-10-10-1518-R5-section-33-decision-draft.md:45` 一致。
  - “Stop Condition 要求 merge 授权写明是否删除 head 分支”（CM:44）与 `KOS-WORKSPACE-001.md:722-724` 一致。
  - PR #46、#48 等 PR 号未逐一 GET。
- CM:62 把“合并时保留”称为“001 惯例”，但它其实是 Kit 合同 `ops/workspace-resources.md:222` 的明文（见 Q-02）。
- AP:46 引用的 spec §5 Phase 2、§7.2、§7.4 无法核实：spec 不在仓库中，也不在落库清单中（见 Info-1）。

**背景审计草案：**
- 脚本枚举了带路径的引用 68 处，全部在 `bedee83` 上找到，内容与所述一致。逐条输出已在 scratch 中核对；scratch 结束后已删除。
- 抽查不带路径的 `ops/workspace-resources.md` 引用：:80、:92-93、:101、:105、:110、:121、:127-128、:130、:162、:172-174、:184、:191、:200-206、:222、:226-238、:255-270、:289-290、:301-304、:309、:311、:331、:355-356，全部一致。
- 草案 :248 的 `:18-25` 同样从空行起算，属于范围内问题，已并入 Q-11。
- 草案 :6、:8 的事实已复现：远端分支为 17 个（`main` 加 16 个 `kos-workspace-001/s33-*`），open PR 为 0，`bash tests/run.sh` 386 OK。

## (c) Q1–Q8、Human 原话与取舍的记录

- **22:28 方向原话：** 「全部按默认，开始起草 W0 和 W-DOC 文档」在 CM:7、AS:60、AP:16、PD:16、PL:29 中逐字一致。AS:73 简写为「全部按默认」，属于标题，可以接受。
- **Q1–Q8：** AS:77-84 对照审计草案 :216-223。Q1、Q2、Q4、Q5、Q7、Q8 一致；Q6 省略了“spec 写的是 48h”这一注释，不影响默认值。**Q3 (d) 不一致（Q-06）：** 审计草案 :263 的 4 类是“Assignment 关闭 / 无工作 PR 时的 Decision 原字节 / T5 违约记录 / 安全事件”，AS:79 的 4 类是“关闭 / Decision 原字节 / T5 与安全事件合并为一类 / 已关闭记录的更正”。“全部按默认”接受的是审计草案的版本。
- **22:41 原话：** 「全部按默认，先发两位审阅者审 W0」（即 CM §6 的 3 个默认值）在任何草案中都没有记录。这些草案写于它之前，按 mtime 为 22:30–22:32（Q-08）。
- **用户列出的取舍逐项对照：**

| 取舍 | 记录情况 |
|---|---|
| 新开 002，不重开 001 | AS:77、AP:45 已记录 |
| W0 不建台账 | CM:43、AS:110 已记录；后果 KOS3113 没有说明（Q-10） |
| 立项分支合并时删除，推翻 :222 的做法，并写入 merge AUTH | 只有确认原话第 (4) 项写了删除；没有任何文件写明这是对 `ops/workspace-resources.md:222` 的例外；可机读的记录反而写着“不授权删除”（Q-01、Q-02） |
| 新规则下已合并的分支不登记，合并时删除、事后查询 | W0 文件中没有记录（PL:36 只写“按 W-DOC 规则”）。参考草案 2330 §3.5 写 T0“不变”，§7 S1“登记 S1 自己的分支行”，§3.2“envelope 仍然是 `live`”，与这一取舍相反（Q-07） |
| 台账 schema 新增可选 `carrier_rules` | PL:18 已记录；它属于 `kos-resource-ledger-v1`，不与 AP:17 的“不改 kos-record-v1 schema”冲突 |
| 沿用 001 的两位 reviewer | AS:22-23 已记录，与 001 逐字一致 |

## (d) AUTH 的 exclusions 与删除授权

- **AU:22 的 exclusions：** 共 14 个，覆盖了 001 `plan-only-2` 的全部 13 个，并加上 `real_environment_operation`。代码、执行、phase doc 批准、阶段 AUTH 签发、host / 环境、真实环境操作、`cleanup_task_resources`（涵盖 `--apply` 与本地分支删除）、`remote_branch_delete`、adopter、`VERSION`、merge、tag、release 都已排除。AU:45 的文字也补充了 `--apply`、真实 adapter、Universe Keyboard 与分支删除。
- **可以收紧的地方（Q-12）：**
  - 加入阶段 AUTH 使用的登记 token `core_change`、`record_schema_v1_change`、`validator_default_change`、`required_mode_enable`。它们本已被 `source_change` 隐含，显式列出便于工具核对。
  - 加入 Kit 自用 token `worktree`、`tool_or_runtime_install`（`ops/contract-registry.md` 3.2 允许）。
  - 用一个任务自有 token，例如 `resource_ledger_adoption`，把“W0 不建台账”写成可机读的约束。
- **立项分支合并时删除：** 只由确认原话第 (4) 项授权（CM:54），AU:45 也这样声明。但 AP:18、PD:18 的 `outcome` 写的是“不授权 merge 与删除”，AS:51 的 Material non-claims 写“不删除任何分支或路径”。没有任何记录的 `outcome` 或 `scope` 承载这项授权（Q-01）。参考草案 2340 在 PD-WDOC 的 `outcome` 与 WD-3 中写了合并加删除，这正是 W0 缺少的形态。

## (e) 可验证性与测试计划

- **W0 的验证只有 PL:17 的“两条 lane；`kos_validate` scratch-root”：** 没有命令，没有 Profile 或 root 的构成，没有期望输出，也没有负对照。
- **现有测试覆盖不到 002：** `tests/test_kos_templates_scratch.py` 的 glob 限定为 `KOS-WORKSPACE-001-*`（:38-39、:60）。实测带着 Q-04、Q-05 缺陷落库后，`bash tests/run.sh` 仍是 386 OK（Q-09）。
- **CM:42 的查询命令可以运行（只读实测）：**
  - `gh pr list --repo shchnk1103/kos-agent-kit --head kos-workspace-002/w0-founding --state all` 目前返回 `[]`。
  - 对已删除的分支 `kos-workspace-001/r2-s10-closeout` 返回 PR #32 `MERGED`，说明分支删除后仍可按名查到 PR。
  - 建议断言“恰好 1 条”，以防同名分支被复用（Info-2）。
- **CM:45 的合并后事实：** 列出了查询项，但没有写出具体命令与响应体 sha256 的记录格式。具体形态留给 W-DOC，W0 可以接受。

## (f) 遗漏、矛盾与绑定链

- **绑定链（Q-03）：**
  - CM 是被确认的文本，确认原话（CM:54）绑定 CM 与 plan 的 sha256。
  - CM §1（:11-19）只列文件名，没有 sha256。4 份记录草案的字节（AS、AP、PD、AU，其中包括 scope 与 exclusions）没有被任何 sha 绑定，也不在落库清单里以 human-seen 原字节出现（CM:32-33 只落审计草案与 CM）。
  - 确认原话里的 `<plan sha256>` 应为落库字节的 `44094a8e…d070`，而 Human 看到的 2315 文件 sha 是 `28482d29…7cb62`，两者不同，文中没有说明。
  - 两份 review 报告的 sha 也没有进入确认原话。
- **矛盾：** 见 Q-01（AP:18、PD:18、AU:22 / AU:45、AS:51 与 CM:54 第 (4) 项之间），以及 Q-07（取舍与 2330 参考草案之间）。
- **change map 覆盖面：** CM §2 的文件清单与 AS:110 的 History、AU:21 的 scope 一致。遗漏如下：
  - 4 份记录草案与 plan 草案的 human-seen 原字节（Q-03）；
  - 22:41 原话（Q-08）；
  - W0 期间 002 对 L-01 工具报 KOS3113 的说明（Q-10）；
  - CM:46 的 box clone 目前还不存在（`/workspace/kw001/kw002-work/kos-agent-kit` 不存在），写成“将新建”更准确（Info-3）。

## findings

### W0-Q-01（High）立项 PR 的 merge 与合并时删除没有可机读的授权落点，且与多处文字矛盾

- **证据：**
  - CM:54 第 (4) 项与 CM:44 授权 squash-merge 加 `--delete-branch`。
  - AP:18 与 PD:18 的 `outcome` 都写“authorizes / approves no … deletion … merge”。
  - AU:22 排除 `merge`、`remote_branch_delete`；AU:45 写“由立项确认原话第 (4) 项单独授权”。
  - AS:51 写“不删除任何分支或路径”，AS:110 写“在合并时删除”。
- **问题：** 确认原话只以引文形式出现在两份 Decision 的 `decision_source` 中，而这两份 Decision 的 `outcome` 明确否认 merge 与删除，Assignment 的 non-claims 也否认删除。日后按记录核对时，找不到这次 merge 与删除的授权条款。
- **建议：**
  - 在 PD-PLAN（或另立的立项 Decision）中加入条款，例如 M-W0，并写进 `outcome`：“authorizes the squash-merge of the W0 founding PR (head `kos-workspace-002/w0-founding`) once every check is green, with head-branch deletion at merge (`--delete-branch`); no other merge or deletion”。同 2340 的 WD-3 形态。
  - AP:18 与 PD:18 改为“除 M-W0 外不授权”。
  - AS:51 改为“除立项分支按 M-W0 在合并时删除外，不删除任何分支或路径”。
  - AU:45 改为指向该条款。
- **基线：** CM `a53bb0cf…5244`、AS `8a79953f…5129`、AP `dc835514…3c51`、PD `a8f27003…29ed3`、AU `7c90d2a0…92ec`；`main` `bedee83`。

### W0-Q-02（Medium）合并时删除与 Kit 合同 `ops/workspace-resources.md:222` 冲突，merge 授权没有写明例外

- **证据：** `ops/workspace-resources.md:222`（`bedee83`）原文：“清理工具永不删除远端分支；merge 时不使用合并时删除分支的选项。”CM:44 只论证了 :96-97 不适用；CM:62 把 :222 称为“001 惯例”；CM:54 第 (4) 项没有提到 :222。
- **问题：** :222 是 Kit 合同的明文，不只是 001 的做法。W-DOC 才会修订它（2330 §3.4），而 W-DOC 尚未批准。CM:40 又说“不援引尚未批准的新规则”。按用户的取舍，这次推翻必须写进 merge 授权，目前没有写。
- **建议：** 在 Q-01 的 M-W0 条款与 CM 确认原话第 (4) 项中写明：“这是对 `ops/workspace-resources.md:222` 的一次性例外，只适用于未登记的立项分支 `kos-workspace-002/w0-founding`；:222 本身不变，修订留给 W-DOC。”CM:44、CM:62 一并改为引用 :222。
- **基线：** CM `a53bb0cf…5244`；`main` `bedee83`。

### W0-Q-03（High）确认原话只绑定 CM 与 plan，4 份记录草案的字节没有绑定

- **证据：**
  - CM:11-19 的表没有 sha256 列。
  - CM:54 只有 `<本文件完整 sha256>` 与 `<plan sha256>` 两个绑定。
  - CM:32-33 只把审计草案与 CM 作为 human-seen 原字节落库。
  - 落库 plan 的 sha `44094a8e…d070` 与 2315 文件 sha `28482d29…7cb62` 不同，文中没有说明。
- **问题：** Human 确认 CM 时，AS、AP、PD、AU 的内容（AUTH 的 scope、exclusions、到期，Decision 的 `outcome`）可以在确认之后被改写而不违背任何 sha。001 的批准文本按 sha 绑定了每份被批准的文本。
- **建议：**
  - CM §1 加 sha256 与字节数两列，写入 2305、2310、2320、2325 的 sha（它们不含 CM 的 sha，因此不形成循环），并写入 plan 落库字节的 sha 与 blob（同时注明 2315 文件本身的 sha）。
  - 确认原话改为引用这一张表。
  - 4 份草案与 plan 草案也以 human-seen 原字节落库。
  - 两份 W0 review 报告产生后，把它们的 sha 写进确认原话或表中。
- **基线：** CM `a53bb0cf…5244`、PL `28482d29…7cb62`；`main` `bedee83`。

### W0-Q-04（High）Assignment 的 `kos.planning` 缺少必填键 `plan_git_blob`，现有工具报 KOS3403

- **证据：**
  - AS:28-40 的键为 `version, plan_path, plan_revision, plan_sha256, plan_ref, …`，没有 `plan_git_blob`。
  - `schemas/kos-planning-v1.schema.json` 的 `assignment_extension.required` 包含 `plan_git_blob`。
  - 001 的 Assignment 带有该键。
  - 实测 `interpret_extensions` 报 `KOS3403 $: missing plan_git_blob`；`kos_plan_check --lifecycle` exit 2；补上该键后 exit 0（§(a)）。`kos_validate` 不检查扩展，所以没有发现这个问题。
- **建议：** AS 加 `"plan_git_blob": "<plan blob>"`，确认时填落库 plan 的 blob。001 Assignment 中的 `last_approved_plan` / `previous_approved_plan` 是否需要，由 Architecture 判断（schema 中是可选键）。
- **基线：** AS `8a79953f…5129`；`main` `bedee83`。

### W0-Q-05（Medium）三份记录的 Status mirror 带有括号说明，落库后报 KOS2243

- **证据：** AP:28、PD:28、AU:37 写的是“accepted / active（Human 确认之后才成立）”。实测这三份记录各报 KOS2243“Status mirror 与 canonical envelope 不一致”，删去括号后不再出现（§(a) E）。
- **问题：** 草案注释（AP:1 等）说“正文按确认之后的落库状态书写”，但这段括号既不是占位，也不应落库。
- **建议：** 把括号说明移到第 1 行的不落库注释中，Status 行只写 `accepted` / `active`。或者在 CM §5 写明落库时删除这段括号。
- **基线：** AP `dc835514…3c51`、PD `a8f27003…29ed3`、AU `7c90d2a0…92ec`；`main` `bedee83`。

### W0-Q-06（Medium）Q3 (d) 例外名单与审计草案的默认值不同

- **证据：** 审计草案 :263 为“Assignment 关闭、Human Decision 原字节落库（没有对应工作 PR）、T5 违约记录、安全事件”；AS:79 为“关闭、没有工作 PR 时的 Decision 原字节、T5/安全事件、已关闭记录的更正”。2330 §3.7 沿用的是 AS 的版本。
- **问题：** Human 说“全部按默认”，接受的是审计草案中的 4 类。AS 合并了两类，又新增了“已关闭记录的更正”，而 Q3 是 Plan Decision 要记录的默认值（PD:37）。
- **建议：** 二选一。(i) AS:79 改回审计草案的 4 类；(ii) 保留新版本，但写明它与审计草案 :263 不同，请 Human 在确认原话中单独确认。
- **基线：** AS `8a79953f…5129`、审计草案 `ea9c3458…1730`。

### W0-Q-07（Medium）“已合并分支不登记”这一取舍没有记录，参考草案的写法与它相反

- **证据：** PL:36 只写“按 W-DOC 规则登记；PR head 分支按 W-DOC 规则处理”。参考草案 2330 §3.5 写 T0“不变”，§7 S1“登记 S1 自己的分支行”，§3.2“envelope 仍然是 `live`，不得写成 `released`”。
- **问题：** 用户确认的取舍是“新规则下已合并的分支不登记：合并时删除，事后查询”。W0 的 plan 是 W-DOC 的上位文件，却没有写下这一方向；W-DOC 草案按现在的写法会与之冲突。
- **建议：** PL 的 W-DOC 行与 Expected resources 写明这一方向，例如“工作 PR 的 head 分支在合并时删除，不作为 live 行登记（或登记即终态），合并后的事实查询派生”。请 Human 或 Architecture 在 W-DOC 起草前裁定它与 2330 §3.5 T0 的关系。
- **基线：** PL `28482d29…7cb62`；参考 2330 `08ad7033…5ae6`。

### W0-Q-08（Low）22:41 原话与 CM §6 三项的默认处置没有记录

- **证据：** CM:58-62 列出 3 个待决事项；Human 22:41 的「全部按默认，先发两位审阅者审 W0」没有出现在 CM、AS 的 Authority 节或两份 Decision 的 `decision_source` 中。
- **建议：** AS 的 Authority 节与两份 Decision 的 `decision_source` 追加第二条方向输入：“2026-10-15T22:41:00+08:00 verbatim: 「全部按默认，先发两位审阅者审 W0」（CM §6 items 1-3 at defaults）”。CM §6 标明已按默认处置。
- **基线：** CM `a53bb0cf…5244`、AS `8a79953f…5129`。

### W0-Q-09（Medium）W0 的验证不具体，现有测试覆盖不到 002 记录

- **证据：** PL:17 的验证列只有一句。`tests/test_kos_templates_scratch.py:38-39`、:60 只取 `KOS-WORKSPACE-001-*`。实测带缺陷落库后 386 个测试仍全部 OK（§(a)）。
- **建议：** 在 CM 或 PL 中写出可以运行的 W0 检查：
  - (1) scratch-root：`templates/` 加 001 与 002 的全部记录，运行 `kos_validate.py <root> --as-of <最晚 updated_at> --format json`，期望 exit 0、`structural_result: pass`，诊断恰为 `[KOS2006]`；
  - (2) `kos_plan_check.py --lifecycle KOS-WORKSPACE-002 --records-root docs/assignments --records-root docs/product-decisions --records-root docs/authorizations --accept-proposed`，期望 exit 0、恰为 2 条 KOS3418、`plan_approval.approved: true`；
  - (3) 负对照：AU 的 `issuer_role` 改动 → KOS2437；`expires_at` 改为过去 → KOS2293；plan 改 1 字节 → binding 不符；删去 `plan_git_blob` → KOS3403；
  - (4) `bash tests/run.sh` 386 OK 加 hosted CI 绿。
  - W0 不改 `tests/`，所以这些检查作为手工命令写入，结果原文随 PR 落入 `docs/reviews/` 或 History。
- **基线：** PL `28482d29…7cb62`；`main` `bedee83`。

### W0-Q-10（Low）W0 期间 L-01 工具对 002 报 KOS3113，没有说明

- **证据：** AS 采用了 `kos.environment-reservation` 与 `kos.planning`，没有 `kos.resource-ledger`（CM:43）。实测 `kos_ledger_check --consistency` 与 `--closeout` 对 KOS-WORKSPACE-002 都报 KOS3113 `ledger_missing`，exit 1。
- **建议：** 在 AS 的 Material non-claims 或 CM §3 第 2 项写明：“W0 期间 `kos_ledger_check` 对 002 预期报 KOS3113，直到 W-DOC 启用台账”，避免被误读为违规。
- **基线：** AS `8a79953f…5129`；`main` `bedee83`。

### W0-Q-11（Low）`ops/kos-2.1-operational-maturity.md:18-19` 的引用偏 1 行，且只引了半句

- **证据：** CM:45。第 18 行是空行，引文在第 19 行；第 19–20 行接着写“合并后通过一份可追踪的 closeout 更新这些事实；它可以是文档 PR”。审计草案 :248 的 `:18-25` 同样从空行起算。
- **建议：** 改为 `:19-20`，并完整引用或加以说明：M-02 本身允许合并后另开 closeout 文档 PR，002 选择把这些事实并入下一个工作 PR，这比 M-02 更严，不是 M-02 的要求。
- **基线：** CM `a53bb0cf…5244`；`main` `bedee83`。

### W0-Q-12（Low）plan_only AUTH 的 exclusions 可以更紧，也更便于机读

- **证据：** AU:22。
- **建议：** 加入 `core_change`、`record_schema_v1_change`、`validator_default_change`、`required_mode_enable`、`worktree`、`tool_or_runtime_install`；再加一个任务自有 token，例如 `resource_ledger_adoption`，表达“W0 不建台账”。现有列表已覆盖 001 先例的全部 token，所以这一项不是条件。
- **基线：** AU `7c90d2a0…92ec`；`main` `bedee83`（`ops/contract-registry.md` 3.2）。

### Info

- **Info-1：** AP:46 引用的 spec 章节无法核实，spec 不在仓库中，也不在落库清单中。建议注明 spec 的来源与 sha，或只引用审计草案。
- **Info-2：** CM:42 的 `gh pr list --head … --state all` 实测可用（对已删除分支也能查到 PR #32）。建议断言“恰好 1 条”。
- **Info-3：** CM:46 与 PL:35 的 box clone `/workspace/kw001/kw002-work/kos-agent-kit` 目前不存在，建议写成“将新建”。

## 条件（Pass with conditions）

1. 在 Human 确认 CM 之前修正 Q-01、Q-02、Q-03、Q-04、Q-05，并按 Q-09 跑通 W0 检查。
2. Q-06、Q-07 需要 Human 裁定，或按建议修订之后再确认。
3. Q-08、Q-10..Q-12 与 Info 可以随修订一并处理。
4. 修订后的草案只需做差异核对。

## 副作用

- 在 `/workspace/kos-ws-001-review/repo` 执行了 `git fetch` 与 `git ls-remote origin refs/heads/main`、`--heads`（约 22:44 与 22:50 +08:00）。该克隆的 HEAD 与工作树没有改动。
- 只读 GitHub 查询：`gh pr list --head kos-workspace-002/w0-founding --state all`、`gh pr list --head kos-workspace-001/r2-s10-closeout --state all`、`gh pr list --state open`。没有任何 GitHub 写入、评论、PR、merge 或删除；没有接受任何 Decision，也没有签发或消费任何 AUTH。
- 读取的内容：human-seen 中的 9 份文件，以及 `bedee83` 导出副本。对不存在的路径 `/workspace/kw001/kw002-work/kos-agent-kit` 做过一次 `ls` 与 `git -C … rev-parse`（失败，没有产生写入）。
- 写入：
  - 新建 `/workspace/kos-ws-002-review/W0-Ra-quality.md`（本报告）。该目录原已存在，内有 `w0ra/`，本次未打开。
  - scratch：`/workspace/kos-ws-002-review/tmp-w0q/`（脚本、`bedee83` 导出与两份落库模拟副本）与 `/dev/shm/kq-w0q/`（TMPDIR）。两者在交付前已删除。
  - 测试与验证器一律以 `python3 -B` 加 `PYTHONDONTWRITEBYTECODE=1` 运行。没有创建 scratch git 仓库，没有安装任何东西，没有删除他人的文件，没有设置全局 `GIT_DIR`。

## 收尾

- **已授权：** 本次只读审阅已完成。
- **待授权：** Human 处置 W0-Q-01..12（其中 Q-06、Q-07 需要裁定）；修订后的 W0 草案经两条 lane 做差异核对；之后 Human 才按 CM §5 逐字确认，立项 PR 才能开。
- **Blocker：** 无。
