# KOS-WORKSPACE-001 R2 S7（ops 合同与契约登记表）合并后只读核验 — Architecture

| 项 | 值 |
|---|---|
| 审阅者 / 身份披露 | 审阅者为 `KOS Architecture Reviewer`（agent id `fcb4dac4-3537-48b6-9d1b-1659f0fe9f9e`），独立于执行线（iOS开发大师 / Executor），受 DoubleShy0N 指派为 Architecture reviewer。如实披露：与执行线共享同一台主机（box）与同一 gh 账号 `shchnk1103`。本报告不自行认定独立性，是否满足 required-independent 由 Human 最终判定。 |
| 核验时间 | 2026-10-03 15:56:06–16:12 Asia/Shanghai（+08:00；API 的 `Z` 时间均已换算） |
| 仓库 / main HEAD | `shchnk1103/kos-agent-kit`。`main` = `b0b560c8d313fc0be087e64bd5428a75617c7e8f`（tree `8ae80f8f…`），单 parent `6878b9a13c1f84e9904044d059cd9473878ae7ef`，合并 2026-10-03 15:53:13 |
| PR #27 | 分支 `kos-workspace-001/r2-s7-ops-registry`（RES-18），最终 head `7e48532adc3de61fc748aa1f1ddffa7399c7be32`（tree 同为 `8ae80f8f…`，与 squash 一致）；4 个提交 `8f76e9b` → `6b07b34` → `4cac176` → `7e48532`；创建 14:57:47，合并 15:53:13；没有打开的 PR |
| 授权链 | Human 2026-10-03 14:43 逐字确认 [F1D]（AS:2026）→ S7 Entry（[F1D] 第 5 节）；Human 15:48 逐字确认 [S7R]（AS:2111）；merge 条款 `PD-KOS-WORKSPACE-001-PHASE-R2#M-S1..S9`；RES-17 删除依据 `AUTH-KOS-WORKSPACE-001-R2-BRANCH-DELETE`；`AUTH-KOS-WORKSPACE-001-R2-E1-FIX` 本 PR 标 `consumed` |
| 方法 | 只用 `gh api` GET（含 tarball、contents、compare、check-runs、job logs、activity），未 clone，无任何 GitHub 写操作。`/workspace/kw001/**` 只读（读取 human-seen 与 `s7-work/` 证据），未修改。自有副本 `r2s7/t-b0b560c`（226 个 blob，与 tree 逐一比对 0 个不一致，无多余文件）；基线沿用 FIX-1 轮已核验的 `r2fix1/t-6878b9a`。全部 Python 运行带 `-B` 与 `PYTHONDONTWRITEBYTECODE=1`；变异与测试只在我自建的 `/dev/shm/r2s7-*` 临时目录中进行，结束后已删除 |

**已核 sha256：**

| 文件 | sha256 |
|---|---|
| [F1D] `human-seen/2026-10-03-1329-FIX1-findings-disposition.md`（box 与落库） | `a1f7499ffdec53dbb1d8056032e1c697e8c11d584526f0653470161bb4a50697`，21679 字节，box 与落库 `cmp` 一致 |
| [S7R] `human-seen/2026-10-03-1528-S7-premerge-rulings.md`（box 与落库） | `d8d948232023ddf8ac213b73fdd0045a1dea15beaf5951de038e19c4c77b7e1c`，1975 字节，box 与落库 `cmp` 一致 |
| 我的 FIX-1 报告（落库 `docs/reviews/KOS-WORKSPACE-001-R2-FIX-1-verification-architecture.md`） | `83753cf5c86d678ccd5e0f8170d6dbd813be1a16604e47bcbe6754f82807dde6`，与本地原件 `cmp` 一致 |
| Quality FIX-1 报告（落库） | `4371f05fec905da275727c9f11d219fa1a4d712cdf15b506c9177dbc8866b61c`，与 box `/workspace/kos-ws-001-review/R2-FIX-1-verification-quality.md` `cmp` 一致 |
| `ops/workspace-resources.md`（339 行）/ `ops/planning-lifecycle.md`（148 行）/ `ops/contract-registry.md`（287 行） | `bed68790…06ee8559` / `18c2a831…8365a029` / `28bcd5af…015cd0f1` |
| `tests/test_kos_contract_registry.py`（256 行）/ `tests/fixtures/kos_workspace_vrows.json` | `1bfcb6f5…162abc4a` / `293c713f…2e1bdd4e` |
| AUTH E1-fix / AUTH branch-delete（零 diff） | `1aa30bba…4da76f81` / `84d2e632…7921a26d` |
| Assignment / R2 evidence @b0b560c | `4aa4a4d6…916d9022` / `4bb1e646…f5b4033c` |

**缩写：** AS = `docs/assignments/KOS-WORKSPACE-001.md`；EV = `docs/evidence/KOS-WORKSPACE-001-R2-implementation.md`；DS = `docs/reviews/KOS-WORKSPACE-001-R1-disposition.md`；WR = `ops/workspace-resources.md`；PL = `ops/planning-lifecycle.md`；CR = `ops/contract-registry.md`；TR = `tests/test_kos_contract_registry.py`；E1F = `docs/authorizations/KOS-WORKSPACE-001-R2-E1-fix.md`；P = phase doc `docs/design/kos-workspace-001-phase-R2.md`；KC / KL / KW = `scripts/kos_cleanup.py` / `kos_lease.py` / `kos_workspace.py`；[F1D]、[S7R] 见上表（行号指落库文件）。行号除另注外以 `b0b560c` 为准。

## 1. 结论

**Pass with conditions。不阻塞 S8 开始；S8 的 merge 须先按 M-03 处置本报告 R2S7-01..07（§7.4 第 9 项 open 0）。** 新增 Minor 1、Note 6，无 Blocker。两项禁令（真实路径 `kos_cleanup --apply`；真实 lease / adapter）继续有效，本 PR 未改变任何解除条件。

- **范围合规。** `6878b9a → b0b560c` 共 14 个文件（+2066 / −14），全部在 S7 文件列、W、SUPP-1 第 6 项内，另有 E1F 的消费修改（依据 [E1] 第 5 节与 [F1D] 第 4 节第 3 项，仅改允许字段）。`scripts/`、`schemas/`、`.github/`、`core/`、`templates/`、phase doc、设计 Rev 3、其余测试与 fixture、allowlist 全部零 diff（`diff -rq`）。S7 没有任何代码改动。
- **落库逐字节一致。** [F1D]、[S7R]、我的 FIX-1 报告（`83753cf5…`）、Quality FIX-1 报告（`4371f05f…`）均 `cmp` 一致；DS、review 索引、EV 均为严格前缀扩展。
- **登记表准确。** CR 代码块 92 行 = `KW.CODES` 92 个，双向差集为空，token 与退出码逐一相等，无重复；KOS3204–3211、KOS3528–3532 均在。独立 AST 扫描 5 个工具源：76 个直接发出的 token 字面量全部在表内；表内只有 KOS3527 不被任何源引用（与 [S7R] (a) 死表项一致）。TR 对 8 种变异（删行、加伪码、改退出码、改 token、重复行、移出 block、工具新增未登记码、工具改退出码）全部杀死，未变异对照通过。
- **[F1D] 落实忠实。** R2F1-01 按 G-1 (a) 追认为已知限制 + 偏差（未修复），并列为 `--apply` 禁令解除前置条件；R2F1-02/03/05/06 均在 WR 第七节表内；R2F1-04 的载体 / owner / 目标步骤 / 守卫已写明（AS:2042–2043、WR:286–290）；R2S5-04 在 WR:295；FIX-2 范围按 G-3 扩大并加入 [S7R] (a)(b)，仍未起草、未签发。
- **测试与 CI。** 本地 3.10.21 / 3.12.14 / 3.13.5 各 292 项 OK（277 + 15）；托管 CI 在 4 个 PR 提交与 squash 上全部 success，最终 head 与 squash 均 3.10 / 3.12 各 `Ran 292 tests` OK。`kos_validate`（scratch 根）exit 0，只有 KOS2006；`--consistency` exit 0（18 行）。
- **分支与期限。** RES-17 按 T1 删除（activity `45323110312`，before `9f9f56e`，在首提交 CI 全绿之后），pr_ref `{26, 9f9f56e, 6878b9a}` 与平台一致；RES-18 在线（`7e48532`），pr_ref `{27, null, null}` 待 S8 补齐；RES-1..18 无漂移，无未登记分支。FIX-1 的 T3 已满足；S7 的 T3 为 **2026-10-04 15:53:13 +08:00**，F-6 兜底 **11:53:13**。
- **主要问题。** ops 合同的规范正文没有写出 FIX-1 新增的两项 fail-closed 守卫（clone 行 git 状态守卫、lease base 集合解析），已知限制表却引用它们；R2 后续步骤的文件列都不含 `ops/`，需要另定载体（R2S7-01）。其余为记录与边界类 Note。

## 2. 授权与基线

| 依据 | 位置 | 本 PR 的使用 | 核验 |
|---|---|---|---|
| [F1D] Human 14:43 逐字确认 | AS:2025–2054；DS:866 起“§6 追加 12” | S7 Entry、第 4 节 13 项、第 6 节分支处理 | 原话中的文件名与 sha256 与 box 文件一致；按默认 G-1 (a)…G-5 |
| [S7R] Human 15:48 逐字确认 | AS:2108–2123 | 合并前四项裁定 (a)–(d) | `7e48532`（15:51:59 提交）在确认之后；merge 15:53:13 在该提交 CI 全绿（15:52:46）之后 |
| [E1] 第 5 节 | E1F:69–76 | AUTH-E1-FIX 标 `consumed` | 只改 `status`、`updated_at`、`consumption_state`、镜像行（E1F:9、10、39、48）与追加段（E1F:72–76），其余字节不变，符合 PL:83–90 |
| `#M-S1..S9` | P:143（S7 行） | squash-merge #27 | Entry“S6 已合并”满足；open 0（216 个 ID） |
| BRANCH-DELETE AUTH | `docs/authorizations/KOS-WORKSPACE-001-R2-branch-delete.md`（零 diff） | 删除 RES-17 | `active` / `unconsumed`，`expires_at` 2026-12-31T23:59:59+08:00；有界类别 RES-9..18 共 10 行 ≤ 15 |

## 3. 文件范围（6878b9a → b0b560c，14 个文件，+2066 / −14）

| 文件 | 变化 | 归属 | 判定 |
|---|---|---|---|
| `ops/workspace-resources.md`、`ops/planning-lifecycle.md`、`ops/contract-registry.md` | 新增 339 / 148 / 287 行 | S7 文件列（P:143） | 合规 |
| `tests/test_kos_contract_registry.py` | 新增 256 行，15 个测试 | S7 文件列 | 合规 |
| `tests/fixtures/kos_workspace_vrows.json` | 追加 `"S7": ["V-REG-1", "V-REG-2"]`（S6 行仅多一个逗号） | S7 文件列 | 合规 |
| `docs/project-adaptation.md` | **未改** | S7 文件列（另需 D-7） | 按 [S7R] (d) 延后，见 R2S7-04 |
| AS | +155 / −4（envelope `current_phase`、`updated_at`、台账；Current Status；派生表；History） | W / SUPP-1 第 5 项 | 合规 |
| EV、DS、review 索引 | 追加（前缀扩展） | W / SUPP-1 第 6 项 | 合规 |
| 落库：[F1D]、[S7R]、两份 FIX-1 报告 | 新增 | SUPP-1 第 6 项 | 逐字节一致 |
| E1F | 消费修改 | [E1] 第 5 节、[F1D] 第 4 节第 3 项（allowlist 外，R2S5-08 已知） | 合规，`--assignment-diff` 报 `path_outside_allowlist` 已披露（AS:2115–2118） |

**零 diff（`diff -rq` 全树）：** `scripts/`（含 KC / KL / KLC / KW / `kos_plan_check.py` / `kos_validate.py`）、`schemas/`、`.github/`（`tests.yml` 仍按 SHA 固定）、`core/`、`templates/`、P、设计 Rev 3、README、AGENTS、其余 AUTH 与 PD、FIX-1 改过的全部测试与 fixture。

## 4. 落库与 [F1D] 逐项落实

| [F1D] 项 | 要求 | 落点 | 判定 |
|---|---|---|---|
| G-1 (a) R2F1-01 / R2S5-02 剩余 | 追认已知限制 + 偏差；不算 resolved；trigger / closeout 推导与 R2S5-04 为 `--apply` 解除前置条件 | AS:2037–2038；WR:294–295；DS“§6 追加 12” | 忠实（追认，**未修复**；KC:829–855 仍只绑定 host / task_root，KC:835 `triggers` / `closeout` 为 `not_bound`） |
| G-2 R2F1-02 | 三种 clone 绕过与 `GIT_*` 继承写入合同；`--apply` 前置条件 | WR:296 | 忠实；但守卫本身未在规范正文中定义（R2S7-01） |
| G-2 R2F1-03 / FIX1-Q-04 | 两处 base 集合残余；真实 adapter 前置条件 | WR:300 | 忠实；同上（R2S7-01） |
| G-3 R2F1-04 | 载体 FIX-2；owner；目标步骤；守卫 | AS:2042–2043；WR:286–290 | 已写明：Orchestrator 起草、Human 确认；S7 登记表完成后、S10 前；FIX-2 合并且两条 lane 复核前两项禁令不得解除 |
| G-4 R2F1-07 / FIX1-Q-02 | History 范围解释 | AS:2039–2041 | 忠实 |
| G-5 FIX1-Q-07 | 合同写明 T0 一次更正与工具盲点 | WR:218–221、WR:307 | 忠实 |
| 第 2 节 R2F1-05 | KOS3204 三种来源与 `message` 前缀 | WR:265–270；CR:92 | 与代码一致：KL:511/599/769/796（文件无效）、KL:531（`clock rollback:`）、KL:845（`internal error <类型>:`） |
| 第 2 节 R2F1-06 / FIX1-Q-03 | allowlist 注释性；转发 token 附注 | WR:308；PL:145；CR:170–173；TR:133–142 | 忠实 |
| 第 2 节 R2F1-08 | carried FIX-2 | WR:312 | 忠实 |
| 第 4 节第 6 项 | 登记 KOS3204–3211、KOS3528–3532、KOS3419 等；V-REG 双向 | CR:68–163；TR:80–114 | 忠实（第 5 节） |
| 第 4 节第 7 项 | 已知限制全集与承接方 / 前置条件 | WR:292–314 | 逐项在表；R2S6-01 Profile 部分承接方与 E1F 不一致（R2S7-03） |
| 第 4 节第 12 项 | 两项禁令 | WR:286–290；AS:2051、2122 | 明示保留 |
| [S7R] (a)–(d) | 默认 | CR:157；WR:198–199、313；AS:2112–2114 | 忠实；(d) 无载体（R2S7-04） |

**FIX-2 范围：** [F1D]:39 扩大到 KC / KL / KLC 与对应测试、fixture；[S7R] (a)(b) 再加两项（AS:2114）。仍是“尚未签发，不授权任何代码改动”；目标步骤“S7 登记表完成后、S10 前”现已到期，应开始起草。

## 5. 登记表（V-REG-1 / V-REG-2）

| 检查 | 方法 | 结果 |
|---|---|---|
| 码集合双向 | 解析 CR 代码块（CR:68–163）与 `KW.CODES` | 92 = 92，两方向差集空，无重复 |
| token / 退出码 | 逐行比对 | 92 行全部一致；计数行 CR:165“`1` 59、`2` 30、`0` 3”正确 |
| 实际发出 | AST 扫描 KW、KC、KLC、KL、`kos_plan_check.py`（排除码表本身） | 76 个字面量 token 全部在表；91 个 token 被引用；唯一未引用 KOS3527（死表项，CR:157） |
| 范围 | CR:10、CR:62 | 只登记 `KOS3xxx`；validator 的 167 个 `KOS2xxx` 明示不在本表，与 V-REG-1“工具常量表”（P:392）一致 |
| 语义抽样 | KOS3204（2）、KOS3206（2，UNKNOWN）、KOS3419（2）、KOS3418 / 3518（0，info）、KOS3515（1）、KOS3517（1，复核未定）、KOS3528 / 3529（2）、KOS3530–3532（1） | 与代码与 phase doc 一致；KOS3517 的“未定”如实写明（CR:147、CR:286） |
| 测试变异（本审，`/dev/shm` 副本，对照先行 OK） | 8 个变异 | 全部 FAILED（删行 6 失败、加伪码 3、改退出码 2、改 token 3、重复 6、移出 block 6、KW 新增未登记码 4、KW 改退出码 2） |
| vrows fixture | 与 P 的 V 表比对；V-COV-1 变异 | S7 = {V-REG-1, V-REG-2}，与 P:392–393 一致；把 TR 文档串中的 V-REG-1 改名后 `test_kos_vrow_coverage` 失败（有约束力，但只校验文档串引用，属 V-COV-1 既有设计） |
| V-REG-2 | TR:146–252 | action / exclusion 分列、兼用集合 `{phase_execution, plan_only, cleanup_task_resources}`、两个固定下限 18 / 11、trigger 与 P §6.3 的 12 个相等、命名空间与合同标识分列——均有断言 |

## 6. ops 合同对照代码（抽查）

| 合同表述 | 代码 | 判定 |
|---|---|---|
| WR:149 时间戳晚于 now + 300 s 拒绝 | KC:72、KC:733 | 一致 |
| WR:154 调用者 cwd 在目标内拒绝 | KC:739–740 | 一致 |
| WR:160 `--task-root` 须**等于** `task_root_prefix`（展开后），否则 exit 2 | KC:845–855（`realpath(expanduser(prefix)) == task_root`） | 一致；只在 AUTH 已解析时绑定（KC:837） |
| WR:148 文件系统类型只能收窄 | KC:723–728、KC:1144 | 一致 |
| WR:250 64 KiB | KL:78 | 一致 |
| WR:253 TTL [60, 3600]、缺省 900、心跳 ≤ ttl / 3 | KW:2133–2135；KL:355–356、409、417、419 | 一致 |
| WR:259 `_reclaimed/<lease_id>.<UTC>.json` | KL:23、KL:76 | 一致 |
| WR:281 只检查 root、kind、`_reclaimed` 是否 symlink | KL:210–213 | 一致（如实写为已知限制） |
| WR:198–199 谓词 3 存规范化 JSON | [S7R] (b) | 如实写为现状 |
| PL:98–99 authority-bearing 前缀 | KW:2006；`kos_plan_check.py:414` | 一致 |
| PL:50–54 `authorization_history` | `schemas/kos-planning-v1.schema.json:124、228` | 字段一致（`auth_ref`、`action`、`state` 必填） |
| PL:135–136 非 `plan_only` 须 `plan_ref` | `kos_plan_check.py:282–338` | 一致 |
| **WR:151 / WR:144–160 守卫表** | **KC:790–827 clone 行守卫（toplevel、status、ignored、未推送提交、stash → `dirty_worktree` / `tool_unavailable`）** | **合同未写**（R2S7-01） |
| **WR:262 base 环境只读** | **KL:536–580、KL:774–785（破坏性操作须解析 base 集合，失败 `record_unreadable` exit 2）** | **合同未写解析规则与失败语义**（R2S7-01） |
| PL:125–126 human-seen 文件名时刻“呈现或起草写入” | P:618 D-9 (a)“按呈现时刻命名” | 与已批准选项措辞不同（R2S7-02） |

没有发现超出实现的声明：凡实现未做的（未来时间 lease、上级 symlink、`op` 绑定检查、trigger / closeout 绑定等）都写为已知限制。问题在于反方向：两项已实现的 fail-closed 守卫没有进入规范正文。

## 7. 披露的偏差

| 偏差（AS:2119–2121） | 判定 |
|---|---|
| ① AUTH 消费修改在 allowlist 外 | 有 [E1] §5 与 [F1D] 依据；人工核对与我的 diff 一致 |
| ② `docs/project-adaptation.md` 未改 | [S7R] (d) 授权延后；无载体（R2S7-04） |
| ③ vrows 一行“删除”只是逗号 | 属实 |
| ④ FIX-1 merge 命令输出未存 | 属实，平台证据充分 |
| ⑤ 未更新 PR 描述正文 | 属实，无影响 |
| ⑥ 被绑定 plan / 设计正文未改（第 22、23 项） | 与 P:323–324 一致 |
| ⑦ 变异中 1 个未生效、1 次对照因缺 `docs/design` 报错 | 已剔除并重跑；我的 8 个变异独立复现“全部杀死” |
| 未披露 | KOS3527 的“死表项”措辞与断言在 `4cac176`（裁定前）已写入，`7e48532` 只改附注；merge 在裁定之后，不构成越权。最终 WR / CR 的 digest 未记录（R2S7-06） |

## 8. 测试、记录校验与托管 CI

| 项 | 结果 |
|---|---|
| 本地全套（自有副本，`TMPDIR` 为自建 tmpfs 目录，用后删除） | 3.10.21 / 3.12.14 / 3.13.5 各 `Ran 292 tests` OK，`test_h01_validation.sh` 通过 |
| `kos_validate`（scratch 根：FIX-1 轮的 scratch 加 `b0b560c` 的 7 份 AUTH、11 份 Decision 与 Assignment，`--as-of 2026-10-03T16:30:00+08:00`） | exit 0，只有 KOS2006（模板 Profile 的 TODO）；仓库根本身无 v2 Profile（KOS2001），与前几轮相同 |
| `kos_ledger_check --consistency --accept-proposed` | exit 0，18 行，声明省略 3 列，只有 info 级 KOS3418 |
| 托管 CI | `8f76e9b` run `37104755013`（14:57:50–14:58:49）；`6b07b34` `37104967844`；`4cac176` `37106290838`；`7e48532` `37107771524`（jobs `111159563220` / `111159563387`，15:52:08–15:52:45）；squash push `37107838578`（jobs `111159744008` / `111159744093`，15:53:20–15:54:46）。全部 success；GitGuardian 全部 success；最终 head 与 squash 各 3.10 / 3.12 `Ran 292 tests` OK |

## 9. 分支

| 项 | 证据 | 判定 |
|---|---|---|
| RES-17 T1 次序 | 首推 `8f76e9b` 14:57:26（activity `45322993634`）→ CI 全绿 14:58:49 → 删除 14:59:59（activity `45323110312`，`before` `9f9f56e`，`after` 0；PR #26 `head_ref_deleted` `32385714606` 同刻）→ 写回 `6b07b34` 15:01:26 → 全绿 15:02:31 → … → 最终 head 全绿 15:52:46 → merge 15:53:13 | 次序正确；[F1D] 确认（14:43）与 open 0 在删除之前 |
| RES-17 pr_ref | `8f76e9b` 起即为 `{26, 9f9f56e…, 6878b9a…, #M-S1..S9}`；pulls/26 与 FIX-1 轮核验一致 | 一致；`released` / `method: receipt`；branches GET 404 |
| T2 | 删除 14:59:59 → 写回进入 `main` 15:53:13（期限 2026-10-04 14:59:59） | 满足 |
| RES-18 | 平台 `7e48532`，`protected: false`；行 `live`，`created_at` 14:57:26 `platform_event`（`8f76e9b` 中为 14:49:50 `executor_clock`，`6b07b34` 中一次更正）；pr_ref `{27, null, null, #M-S1..S9}` | 合规（T0 一次更正已披露）；S8 补 `{27, 7e48532…, b0b560c…}` 后按 T1 删除 |
| RES-1..18 漂移 | `git/matching-refs/heads` 只有 `main` 与 RES-18；activity 中 RES-2..17 的 `branch_deletion` 齐全；RES-1 clone 在 box | 无漂移，无未登记分支 |
| BRANCH-DELETE AUTH | 零 diff；`active` / `unconsumed`；有界类别 10 行 | 使用合规 |
| AUTH-E1-FIX | `consumed`；只改允许字段 | 合规；`updated_at` 时刻见 R2S7-06 |

## 10. T3

- FIX-1 的 T3（2026-10-04 12:55:49 +08:00）：reconcile 15:20:44–15:20:55 运行（AS:2096–2099），报告随 `4cac176` 进入 History，于 15:53:13 随 S7 进入 `main`，**已满足**；我对平台的独立观察与其结论一致（RES-1、RES-18 present；RES-2..17 absent；无 unregistered）。F-6 兜底 08:55:49 不再相关。
- S7 的 T3：**2026-10-04 15:53:13 +08:00**（覆盖 RES-1..18 及新行）；按 [T5] F-6，S8 可能赶不上时 Orchestrator 须在 **2026-10-04 11:53:13 +08:00** 前开 record-only PR。该 PR 的 merge 同样要求本轮 findings 已处置（open 0）。

## 11. ID 登记与 open 计数

- FIX-1 两份落库报告中独立抽取：R2F1-01..09（9 个）、FIX1-Q-01..08（8 个），无多余；17 个 ID 在 DS“§6 追加 12”表中各有一行处置；199 + 17 = **216**，open **0**（与 [F1D] 第 3 节、AS:2050 一致）。
- 本 PR 不含新 finding；本报告新增 R2S7-01..07（7 个），连同 Quality S7 报告的 ID，S8 merge 前须按 M-03 处置。
- `current_phase`（AS:10）在 `main` 上仍为“S7 … in progress”，Current Status AS:461 仍写“D-7 覆盖待 Human 确认”：merge 后的状态同步属 S8（与前几轮模式一致），列为承接项。S7 Entry（S6、FIX-1 已合并且 [F1D] 已确认）满足；S7 Exit 的 V-REG-1 / V-REG-2 满足，D-7 交付按 [S7R] (d) 延后。

## 12. 设计放宽与环境

- **代码层：** 无（S7 零代码 diff）。
- **合同层：** WR 第七节与 PL 第十一节没有把任何 fail-closed 规则写成放宽；两项禁令明示保留。两处需要处置：规范正文缺两项已实现守卫（R2S7-01，反向缺口，会让按合同实现的 adopter 少一层保护）；PL:125–126 把 D-9 (a)“按呈现时刻命名”扩为“呈现或起草写入时刻，须声明口径”，来源是 [S6D]:62 对本 Assignment 的处置，未在合同或 History 中注明（R2S7-02）。
- **环境：** 自 2026-10-03 12:57:19 起，`~/.local/lib`、`~/.local/bin`、`/usr/lib/python3`、`/usr/local/lib`、`~/.cache/pip` 均无新文件；`/home/box`、`/workspace` 下无新 dist-info，无新 `__pycache__`；apt / dpkg 日志 mtime 仍为 2026-10-01 17:58:16；三个解释器 `pip --user` 计数 0 / 0 / 2 与上轮相同。websockets 17.1 的归属状态与前几轮相同，本轮无新增证据。执行方 EV S7 节与 AS:2100–2103 的环境清单结论与我的观察一致。

## 13. Findings

| ID | 严重度 | 位置 | 问题 | 建议 |
|---|---|---|---|---|
| R2S7-01 | Minor | WR:144–160（守卫表）、WR:262（base 只读）；对照 KC:790–827、KL:536–580、KL:774–785；WR:296、WR:300；P:144–146 | ops 合同的规范正文没有写出 FIX-1 新增的两项 fail-closed 守卫：(1) clone 行的 git 状态守卫（非 toplevel、未提交 / 未跟踪 / 被忽略、未推送提交、stash → `dirty_worktree`，探针失败 `tool_unavailable`）；(2) lease 的 base 集合解析（破坏性操作须从 Assignment reservation 解析 base 集合，失败 `record_unreadable` exit 2）。已知限制表 WR:296、WR:300 描述这两项守卫的绕过，却引用了正文中没有定义的守卫。合同因此比实现弱：按合同实现的 adopter 不会有 R2S5-01 / R2S6-01 的保护。S8–S10 的文件列都不含 `ops/`，R2 内没有可修改它的步骤 | 把“WR 第 3.2 节补 clone 行守卫、第 6.3 节补 base 集合解析与失败语义”并入 FIX-2 的 Decision + AUTH（scope 显式加入 `ops/workspace-resources.md`），或由 Human 另签一个只改该文件的记录补充；在此之前两项禁令兜底，S8 History 记一条待处理 |
| R2S7-02 | Note | PL:118–128；P:618（D-9 (a)）；[S6D] `human-seen/2026-10-02-2348-S6-findings-disposition.md`:62；AS:2089 | Kit 合同的回退规则把 D-9 (a)“human-seen 文件按呈现时刻命名”改为“带一个时刻，并声明口径（呈现时刻或起草写入时刻）”。依据是 [S6D] 对本 Assignment 的命名处置，合同与 History 都没有注明来源，也没有作为对 D-9 (a) 措辞的偏差记录。追溯性靠“声明口径”保住，风险低，但这是对已批准选项文本的改写 | Human 在 S7 处置中追认（按 D-13 (a) 记偏差），或在 PL 第九节注明来源 [S6D] R2S6-10 / S6-Q-07；今后此类推广先列入 Decision |
| R2S7-03 | Note | E1F:72–76；WR:301；[F1D]:34–38、[F1D]:105；AS:2042 | R2S6-01 的 Profile 部分去向不一致：E1F 追加段写它“保持 carried，载体按 G-3 为 FIX-2”；WR:301 写“已知限制（不计划在 R2 修复）”、前置条件“无”；[F1D] G-3 的清单与 AS:2042 都不含它 | S8 History 追加一句以哪一处为准（建议按 [F1D] 第 4 节第 7 项记为已知限制，FIX-2 草案中决定是否给 Profile 加 base 设备字段）；E1F 按 append-only 不改 |
| R2S7-04 | Note | P:143（S7 行含 D-7 `docs/project-adaptation.md`）；P:144–146；[S7R]:11；AS:2114；AS:461 | [S7R] (d) 把 D-7 最小澄清移出 S7，“另行处理、需要时另请 Human 确认载体”，但没有 owner、载体与目标步骤；S8–S10 的文件列都不含该文件，因此在 R2 内不会自然有人处理。Current Status（AS:461）仍写“D-7 覆盖待 Human 确认”，已过时 | S8 前由 Human 点名载体（S9 按 D-7 加入该文件，或 FIX-2，或延后 R5）与目标步骤，并写入 Residuals 与 R-b 核对清单；S8 同步 AS:461 |
| R2S7-05 | Note | WR:284–314；PL:140–148；WR:313（链接到本 Assignment 的 human-seen 文件，并写“合同以此现状为准”） | 面向 adopter 的 Kit 合同（proposed）把本 Assignment 的 finding ID、“两项禁令”、FIX-2 载体与 Human 裁定写进了规范正文。这是 [F1D] 第 4 节第 7 项要求的，本身合规，但合同定稿时会把任务内治理状态带给 adopter | 合同离开 proposed（R5）前，把第七节与第十一节改为 non-normative 的“参考实现状态”附录，禁令改写为“参考实现的使用限制”，任务内的追踪留在 Assignment；现在只记录 |
| R2S7-06 | Note | AS:2079–2081、EV:1181–1183；AS:2082；AS:12 与 E1F:10 在 `8f76e9b` 中的 `updated_at` | 记录准确性：(1) History 与证据记录的 WR、CR digest（`a5e95b98…`、337 行；`0760eda9…`）是 `4cac176` 的值，`7e48532` 按 [S7R] 修改后，最终合并的 `bed68790…06ee8559`（339 行）与 `28bcd5af…015cd0f1` 没有记录；(2) AS:2082 把测试文件 sha 缩写为 `1bfcb6f5…a4a`，实际结尾是 `…162abc4a`；(3) `8f76e9b`（14:57:19 提交）把 envelope 与 E1F 的 `updated_at` 写成 15:00:00，比提交时刻晚约 3 分钟，未说明 | S8 History 只追加更正：记录 `b0b560c` 上 S7 交付文件的最终 sha256 与 blob；更正缩写；说明 15:00:00 的口径。今后 `updated_at` 不晚于提交时刻 |
| R2S7-07 | Note | — | S8 承接清单 | 见第 14 节 |

## 14. S8 前的条件与承接项

**条件（S8 merge 之前）：**
1. Human 按 M-03 处置 R2S7-01..07 与 Quality S7 报告的 ID（D-13 (a)：R2S7-01 指向 ops 合同与 L-01 / L-02 规则，处置前 R2 AUTH 对下一次 merge 为 `UNKNOWN`）；两份 S7 报告按原字节落库。
2. R2S7-01：确认载体（FIX-2 scope 加入 `ops/workspace-resources.md`，或单独记录补充）；未修复前两项禁令维持。
3. R2S7-04：点名 D-7 `docs/project-adaptation.md` 的载体与目标步骤。
4. 两项禁令持续有效：不对任何真实路径（含 RES-1）运行 `kos_cleanup --apply`；不做任何真实 lease 或 adapter 操作。
5. T3：S7 的 reconcile 报告在 2026-10-04 15:53:13 +08:00 前进入 `main`；赶不上时至迟 11:53:13 开 F-6 record-only PR。

**承接项（S8 PR）：**
- 补记 S7 的 check（`7e48532`：run `37107771524`、jobs `111159563220` / `111159563387`、GitGuardian `111159557795`；squash `b0b560c` push run `37107838578`）与 merge 命令输出（`/workspace/kw001/s7-work/merge.log`）。
- RES-18 pr_ref 补成 `{27, 7e48532adc3de61fc748aa1f1ddffa7399c7be32, b0b560c8d313fc0be087e64bd5428a75617c7e8f, #M-S1..S9}`；S8 首推全绿、open 0 后按 T1 删除（核对 before = `7e48532`），24 小时内写回；登记 S8 分支（RES-19）。
- 同步 `current_phase`、Current Status（含 AS:461 的 D-7 文本）、Next handoff：S7 已合并、S8 进行中。
- R2S7-03、R2S7-06 的只追加更正。
- 按 [F1D] G-3 的目标步骤（S7 登记表完成后、S10 前）起草 FIX-2 Decision + AUTH，范围包括 [F1D]:39 所列、[S7R] (a)(b)，以及本轮决定并入的 R2S7-01。
- V-COV-1 的全量相等断言属 S8 文件列（P:144），届时核对 vrows 与 P 的 V 表一致。

## 15. Non-claims

- 审阅者为 `KOS Architecture Reviewer`（agent id `fcb4dac4-3537-48b6-9d1b-1659f0fe9f9e`），独立于执行线（iOS开发大师 / Executor），受 DoubleShy0N 指派为 Architecture reviewer。如实披露：与执行线共享同一台主机（box）与同一 gh 账号 `shchnk1103`。本报告不自行认定独立性，是否满足 required-independent 由 Human 最终判定。
- 本报告不接受、不修改、不取代任何 Decision，不签发或消费任何 AUTH，不授权任何 merge、分支删除或禁令解除。
- 未运行执行方的 reconcile 命令（需要 git 仓库）；漂移结论来自平台 GET 与台账的独立比对。未核验 merge 命令行本身，只核验平台结果。未复查 FIX-1 代码（零 diff，沿用 FIX-1 轮结论）。
- Quality lane 的 S7 结论不在本报告范围。

## 16. 已授权 / 待授权 / Blocker

- **已授权：** Human 2026-10-03 14:43 确认 [F1D]（S7 Entry、G-1..G-5 默认、RES-17 删除）；15:48 确认 [S7R]（(a)–(d) 默认）；S7 依 `#M-S1..S9` 合并（`b0b560c`）；RES-17 依 BRANCH-DELETE AUTH 按 T1 删除并写回；AUTH-E1-FIX 依 [E1] §5 标 `consumed`；RES-18 保留。
- **持续有效的禁令：** 真实路径 `kos_cleanup --apply`（不得解除：G-1 / G-2 前置条件与 R2S7-01 均未满足）；真实 lease / adapter 操作（不得解除：R2F1-03 / FIX1-Q-04 前置条件未满足）。
- **待授权：** Human 对 R2S7-01..07 的 M-03 处置（R2S7-01 载体、R2S7-04 载体需拍板）；S8 中按 T1 删除 RES-18；FIX-2 Decision + AUTH（含扩大范围）；D-7 `docs/project-adaptation.md` 的载体；将来解除禁令所需的 `cleanup_task_resources` AUTH 与真实 adapter Decision。
- **Blocker：** 无。
