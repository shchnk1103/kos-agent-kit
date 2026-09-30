# KOS-WORKSPACE-001 阶段 R2 phase doc Rev 3：Architecture round 3 窄范围 diff 复核（只读）

- **审阅者与独立性披露：** 审阅者为 `KOS Architecture Reviewer`（agent id `fcb4dac4-3537-48b6-9d1b-1659f0fe9f9e`），是独立于执行线（iOS开发大师 / Grok Bot Executor）的单独 agent，未参与 KOS-WORKSPACE-001 的设计与实现，也没有参与本草案的起草或修订。结论未采纳执行者自评：§12 的处置结论和 supplied diff 都只作为待核对对象。需如实披露的共享面：各 agent 运行在同一台共享主机上，`gh` 登录的也是同一 GitHub 账号 `shchnk1103`（见 ARCH-18）；复核全程只读。**是否据此认定本复核满足 required-independent，由 Human 最终判定。**
- **输入核对（全部一致，未发现不符）：**
  - **Rev 3：** `/workspace/kw001/drafts/kos-workspace-001-phase-R2.md`，只读复制为 `r2doc/kos-workspace-001-phase-R2.rev3.md`。97287 bytes，**710 行**，LF，合法 UTF-8；**sha256 `8deb30b83096c57a898bd97bf299f981aa9edf4a69877c6e9a2d88403ff27702`**；**git blob `8bd8df80430582f0dbe3121525a38781fee2177f`**。
  - **Rev 2 保留件：** `kos-workspace-001-phase-R2.rev2.md`，sha256 `b32c23b09e0702ecab05a8133b33e8aeb4c29b9ee81741230bf4c1363a1e8581`，与我 round 2 的副本 `r2doc/kos-workspace-001-phase-R2.rev2.md` `cmp` 逐字节一致。
  - **supplied diff：** `phase-R2-rev2-to-rev3.diff`，复制为 `r2doc/supplied-rev2-to-rev3.diff`。617 行，sha256 `e1c1250430b56b751fb2dc4f3ddeb7990b4ba203f8fc5ef303e6b5f1bef21a7f`。**我没有采信它**，而是自行生成了 `r2doc/own-rev2-to-rev3.diff`（`diff -u`，617 行）。两者去掉头两行（文件名与 mtime）后逐字节相同，supplied diff 如实反映了 Rev 2 → Rev 3 的改动。
- **基线：** kos-agent-kit `main` = `d68d1d6da54c25878b719431c0b487104769337a`，本地副本在 `src-r1c/`。2026-09-30 13:49 Asia/Shanghai 核对时 **main 未前移**。
- **复核时间：** 2026-09-30 13:49–14:15 Asia/Shanghai。
- **范围与方法：**
  - 只看 diff 涉及的 §0、§2、§3.1–3.3、§4.2、§4.3（T0–T5）、§5、§6.1、§6.3（D-13）、§7.1、§7.3、§7.4、§7.5、§8、§9、§10、§11、§12，以及这些改动的影响面。
  - 本地复算：§7.4 第 3 项的快照 digest 命令对 `src-r1c` 中的 Assignment 输出 `36113dca587c9f9db060d6e0b5477c7dbc65b1ee7ed20a41c2c173c09f839606`，与 R3:473 的自检值一致。
  - 逐一数出 §6.1 的 V-ID：V-L01 27 个、V-L02 13 个、V-F01 7 个、V-X 5 个，另有 8 个单行（V-MIG-1、V-SCH-1/2、V-REG-1/2、V-TPL-1、V-CI-1、V-COV-1），**共 60 个**，与 R3:383 一致。
  - 未 clone，未写任何远端，未 commit 或 push，没有修改 `/workspace/kw001`。
- 行号记法：Rev 3 行号记作 `R3:<n>`；仓库文件按 `src-r1c` 的实际行号。

---

## 1. 结论：**Pass with conditions**。Rev 3 **适合**按 path + sha256 + blob 绑定，可交 Human 批准

- round 2 的 R2A-15..R2A-22，以及 R2A-02、03、05 的剩余部分，在文本中都已实际落实（见 §2），但 R2A-17 (c) 的事后复核方法写得无法执行（R2A-23）。
- 本轮新发现 **2 个 Minor**（R2A-23、R2A-24）与 **2 个 Note**（R2A-25、R2A-26），都不要求改变授权边界。R2A-23、R2A-24 可以用**两种方式**之一处理：
  - **（推荐）** 由批准 Decision 逐字写入，作为额外的收窄条件。这样不改变被绑定字节，属于记录类条件（HD2-5），不需要新的冻结复审；
  - 或者出 Rev 4，由本 lane 做 link / diff / hash 核对。
- 在对照设计 Rev 3 的放宽扫描中，**没有发现新的设计放宽**（§4）。
- **Blocker：无。**

绑定三元组（Human 在批准 Decision 中逐字写出）：`docs/design/kos-workspace-001-phase-R2.md`、sha256 `8deb30b83096c57a898bd97bf299f981aa9edf4a69877c6e9a2d88403ff27702`、git blob `8bd8df80430582f0dbe3121525a38781fee2177f`。S0b PR head 上该文件的字节必须与此逐字节一致（R3:421–422、R3:452–454）。

---

## 2. R2A-01..22 状态

| Finding | 状态 | 证据（Rev 3） |
|---|---|---|
| R2A-01 | resolved | R3:72–73；R3:266–267（T4）；D-1（R3:564）；X6 |
| R2A-02 | **resolved** | W（R3:115–121）；R2 AUTH scope（R3:522）逐项写入 `updated_at`、“in S1 only the lifecycle change ready -> active”、record-only 写回 PR 的内容与分支名；V-F01-7（R3:370）。W 与 AUTH 的措辞差异见 R2A-26 |
| R2A-03 | **resolved（文本层）**，待 Human 逐字采纳（D-5） | 谓词 1–6（R3:215–224）；ruleset（R3:218–219）；固定下限 11 个（R3:231–233）；V-L01-25 / V-L01-27（R3:358–360）；删除依据（R3:236–238）；§8.2（R3:544–556）；事后复核方法见 R2A-23 |
| R2A-04 | **pending-Human** | S0a 的文本已就绪（R3:131）；依赖 Human 对写回方案 Rev 2（`48933891…934b`）的逐字确认，**期限 2026-10-01 11:15 Asia/Shanghai**。截至本复核，我没有看到任何确认的记录 |
| R2A-05 | **resolved** | T0–T2（R3:255–262）；T3 的起算点（R3:263–265）；T5（R3:268–269） |
| R2A-06 | resolved | R3:122–124；revert 另需授权（R3:125） |
| R2A-07 | resolved | §4.1 本地分支行；§11 第 8 条（R3:609–610） |
| R2A-08 | resolved | D-10（R3:574）；V-L01-24 |
| R2A-09 | 可接受的 deferred | §2 大小策略段 |
| R2A-10 | resolved | D-4（R3:568）；V-REG-2（R3:380） |
| R2A-11 | resolved | §8.1 的 trigger 与三项 sha256 绑定 |
| R2A-12 | resolved | §0（R3:26–27、R3:37–45）；§5 的已关闭行 |
| R2A-13 | resolved | §3.2 表头 |
| R2A-14 | resolved | R3:421–422（E1 指向最后一轮复核的字节）；R3:452–454 |
| **R2A-15** | **resolved** | R3:171–173（`"1.0-proposed"` 只在只读模式、包括 `--branch-delete-check` 中经 `--accept-proposed` 读取，输出 `non_authoritative`，“不能作为任何破坏性动作的依据”）；R3:236–238（全部 R2 删除以 §7.4 为权威依据，二者不一致即停止）；S3 行（R3:135）；§7.4 标题与 R3:463–466；D-14 (a)（R3:578）；§11 第 15 条（R3:617） |
| **R2A-16** | **resolved** | R3:522（scope 镜像 W，覆盖 record-only PR 内容，merge 另由条款授权）；R3:261（T2 写明内容由 R2 AUTH scope 授权、merge 由 D-2 条款授权）；D-2（R3:566） |
| **R2A-17** | **partially** | (a) V-L01-27（R3:360）与谓词 6（R3:224）：resolved；(b) `rules/branches/<b>` 须为空（R3:218–219）：resolved；(c) 残余竞态已写明（R3:228–230），但事后复核“以 DeleteEvent 与 PR head 复核被删 head”**无法执行**，见 R2A-23；(d) merge 授权列表含 S0b 条款与 D-2 条款，S10 明示不覆盖（R3:551–552、R3:266–267、R3:492）：resolved；(e) `kos-workspace-001/r2-rec-<n>-<slug>`（R3:112–113、R3:261、R3:493、R3:549–550）：resolved |
| **R2A-18** | **resolved** | T3 自删除时刻起算，删除时刻不可观察时以观察时刻起算，并标 `deleted_at: null` / `deletion_time_unknown`（R3:263–265）；T5 破限时记入 History、暂停 D-2 全部条款、交 Human、登记 M-03 残余项（R3:268–269）；V-L01-22（R3:355） |
| **R2A-19** | **resolved（文本层）**，待 Human 逐字采纳（D-13） | §6.3（R3:409）已收紧为 fail-closed：指向 phase doc、任一 AUTH、共享库或台账规则时全部 `UNKNOWN`；只指向单步时暂停该步；不能认定时按前者处理。D-13 (a)（R3:577）；E2（R3:424–425）；§8（R3:502–503）。每次 merge 前的条件没有接入这条规则，见 R2A-24 |
| **R2A-20** | **resolved** | D-12 改引 D:396（R3:576）；§11 第 8 条改引 D:398（R3:609）；§5 第 19 项（R3:305）；“两条 lane 均同意”已删除，只剩 §12 中对该删除的描述（R3:684）；引述都带 [A1] / [Q1] / [A2] / [Q2] 来源（R3:47–48、§9 R3:560–561） |
| **R2A-21** | **resolved（文本层）**，待 Human 明示 | R3:239–250：主来源（方案 Rev 2 第 6 项）加上 S0b 批准确认中的逐字明示；仓库 `github.com/shchnk1103/kos-agent-kit`，ref 为 S0a 合并后 RES-8 行 `locator` 的逐字值，须在批准确认中写出（R3:243）；替代判据（R3:244–246）；时点（R3:247）；失效条件（R3:248–249）；“不构成先例”（R3:250） |
| **R2A-22** | **resolved** | V-REG-2（R3:380）：兼用集合 `{phase_execution, plan_only, cleanup_task_resources}`，此外两列不相交；兼用 token 只在对应种类的 AUTH 中作为 action |

§12 的计数（R3:676、R3:702）是 Executor 的自评，本 lane 不采纳，以上表为准。**§12 声称已完成但文本不支持的只有一处**：R2A-17 被标为 resolved（R3:681），而 (c) 的事后复核方法写得无法执行。

---

## 3. 新 findings（R2A-23 起）

| ID | 严重度 | 位置 | 依据 | 建议 |
|---|---|---|---|---|
| R2A-23 | Minor | R3:228–230（“删除后以 DeleteEvent 与 PR head 复核被删 head 等于 `head_sha`”）；R3:590 | GitHub DeleteEvent 的 payload 只有 `ref`、`ref_type`、`pusher_type`，**不含被删 ref 的 SHA**；PR 的 `head.sha` 是 PR 记录中的值，不能证明删除时远端 ref 指向何处。按原文，这项事后复核永远无法完成，也就无法发现竞态窗口内被改写的 ref。repo events API 本身还有延迟，R1 收尾核对中已经观察到 | 改为可执行的只读来源，例如仓库 activity API（`GET repos/<owner>/<repo>/activity?ref=refs/heads/<b>&activity_type=branch_deletion`，取 `before` 字段），或其他能给出删除前 SHA 的平台记录；如果拿不到，就在 receipt 中写明“事后 SHA 不可验证”，以谓词 5 加上删除紧随其后作为唯一保障。具体端点的可用性由 Executor 在 S0b 前以只读 GET 实测并记录。可在批准 Decision 中逐字写入，不需要改字节 |
| R2A-24 | Minor | R3:122–124（每次 merge 前的可核验条件）；R3:463–483（§7.4）；R3:409（§6.3） | D-13 规定：指向 phase doc、AUTH、共享库或台账规则的 finding 会让 R2 AUTH 对后续全部 merge 为 `UNKNOWN`。但每次 merge 前的条件与 §7.4 清单都**没有**“检查是否存在未处置的此类 finding”这一项，而 validator 与工具都不检查它（§2 缺口）。按原文，fail-closed 的规则没有执行点 | 在每次 merge 前的条件中增加一项：列出所有 required-independent lane 已落库或已交付、指向本 phase doc、R2 AUTH、分支删除 AUTH、S2 或台账规则、且尚未 M-03 处置的 finding，数目须为零；指向本步的 finding 也须为零；记入 History。可在批准 Decision 中逐字写入，作为收窄条件 |
| R2A-25 | Note | R3:544–553（§8.2） | 分支删除 AUTH 本身携带 `extensions["kos.resource-ledger"]`（scope 须逐字镜像），但 §8.2 没有写该 extension 的 `version`。按 D:42–44，自用记录应写 `"1.0-proposed"`，这与 D-14 (a) 一致；如果写成 `"1.0"`，会与尚未发布的合同版本冲突 | 签发时写 `"version": "1.0-proposed"`，并由 §7.4 第 6 项逐字核对；可在批准 Decision 或签发记录中写明 |
| R2A-26 | Note | R3:116–118（W：lifecycle / `current_phase` / `authorization_*`，“仅 S0b、S1、S10”）对照 R3:522（R2 AUTH：S1 只允许 lifecycle `ready -> active`） | W 对 S1 允许的字段比 R2 AUTH 宽。以 AUTH 为准时结果是安全的（更窄），但 V-F01-7 的 allowlist fixture 应当按更窄的一方实现 | S4 的 `kos_plan_r2_allowlist.json` 对 S1 只放行 lifecycle 字段；或者在 W 中写明“S1 只允许 lifecycle” |

---

## 4. 对照设计 Rev 3 的放宽扫描（针对整个 diff）

| 维度 | 设计依据 | Rev 3 的改动 | 判定 |
|---|---|---|---|
| closeout hard gate | D:234–242 | T4：S10 分支如实 `live`，由下一次记录事件处理（R3:266–267）；X6 排除 S10；没有终端例外 | **没有放宽** |
| 24h 规则 | D:121–123、D:220 | T3 自删除时刻起算（R3:263–265）；T2 的上界更严（R3:260–262）；T5 规定破限处理（R3:268–269） | **没有放宽**（比设计更严，或与之等同） |
| fail-closed / `UNKNOWN` | D:39–44；A-01 | `"1.0-proposed"` 的工具输出不能作为破坏性动作的依据（R3:171–173）；`merge_authorization_unresolved` 与 `delete_auth_floor_missing` 退出 2（R3:222–224）；§6.3 收紧（R3:409） | **没有放宽**。执行点缺口见 R2A-24 |
| `kos.*` extension 规则 | D:32–47 | R2 AUTH 上仍不放 `kos.*`；分支删除 AUTH 的 extension 与 scope 相互镜像（R3:210–213、R3:545） | 一致；version 见 R2A-25 |
| 固定下限 18 | D:339–340 | cleanup 的下限仍为 18（V-L01-24）；分支删除 action 另有 11 个下限，adopter 只能增加（R3:231–233、V-L01-27） | **没有放宽** |
| A-01 / R-05 | `ops/kos-2.1-operational-maturity.md:67–79`；`ops/kos-2.2-operational-reliability.md:25` | 常规删除走 A-01 全链解析（谓词 6）；RES-8 用替代判据，即 Human 的逐字确认，作为一次性例外，不构成先例（R3:239–250） | 符合 R-05（执行时解析有效的人类决定）；对 D:337–338 的例外已写明，须由 Human 明示 |
| 远端删除的 force 约束 | D:398 | 不带 force 类参数；残余竞态已写明（R3:228–230；§11 第 16 条 R3:618–619） | 一致；事后复核的方法见 R2A-23 |
| Kit / 项目边界 | D:29–30；P:73–79 | 仓库名 `github.com/shchnk1103/kos-agent-kit` 只出现在本 Assignment 的 phase doc 与 AUTH 中（R3:243、R3:548）；S7 的合同仍须中性（第 5、11 项） | 一致；R-b 须核对 S7 不带入这些数据 |
| 平行系统 | D:648 | 新增的只有 fixture（`kos_plan_r2_allowlist.json`）与 token，没有新的记录来源 | 没有 |

**§11 新增条目**（R3:626 分号之后）：`deleted_at: null` / `deletion_time_unknown`、`branch_rules_present`、`delete_auth_floor_missing`、record-only 分支命名、`release_evidence.method` 枚举。它们都是收窄或报告性质的字段，属 **phase doc 层面，批准即可**。不需要设计 Rev 4，也不需要取代 APPROACH-2。

---

## 5. 批准 Decision 须逐字采纳的内容

`PD-KOS-WORKSPACE-001-PHASE-R2` 的 `decision_source` 必须逐字引用 Human 的明示确认，并且该确认中写出以下各项（E2，R3:423–425；R3:502–503）：

1. **绑定：** `docs/design/kos-workspace-001-phase-R2.md`，sha256 `8deb30b83096c57a898bd97bf299f981aa9edf4a69877c6e9a2d88403ff27702`，git blob `8bd8df80430582f0dbe3121525a38781fee2177f`；另外写出被确认规则所在记录的完整 digest（CO-Q-03）。
2. **D-1..D-14 的逐项选择**（R3:564–578），包括 D-7 逐项授权的文件：`.github/workflows/tests.yml`、`docs/project-adaptation.md`；`README.md` 一行由 Human 决定授权或删除。
3. **merge 条款（D-2 (b)），逐条、可撤回：**
   - S0b 条款；
   - S1–S9 条款；
   - record-only 写回 PR 条款。
   每条都写明分支处理：“合并时保留，由下一个 PR 按 §4.3 T1 删除”。每次 merge 前的条件按 §3.1 执行，外加 R2A-24 的收窄条件；T5 破限时暂停全部条款；revert 与 S10 不在条款之内。
4. **`delete_task_remote_branch` 合同（D-5 (i)）：** §4.2 的 AUTH 形态、谓词 1–6、11 个固定下限、receipt、残余竞态（事后复核方法按 R2A-23 更正）。**签发 `AUTH-KOS-WORKSPACE-001-R2-BRANCH-DELETE`**，形态按 §8.2，extension version 按 R2A-25。
5. **trigger 效果（D-13 (a)）：** §6.3 中 `independent_review_findings`、`architecture_review_findings`、`quality_review_findings` 对已签发 AUTH 的效果，原文照录（R3:409–410）。
6. **RES-8 一次性例外（§4.2，R3:239–250）：** 仓库名；RES-8 的确切 ref（S0a 合并后 `main` 上 `locator` 的逐字值）；替代判据；时点；失效条件；“不构成先例”；以及“授权按 §4.2 例外删除 RES-8”这句明示。
7. **D-14 (a)：** 本 Assignment 的删除与白名单判定以 §7.4 人工核对为权威依据，工具输出只作辅助证据。
8. **`expires_at`：** R2 AUTH 与分支删除 AUTH 的值，建议同为 `2026-12-31T23:59:59+08:00`，须由 Human 逐字写出。
9. **AUTH-PLAN-2** 按 D-3 (i) 标 `consumed`。
10. **（本 lane 建议写入）** R2A-23 的事后复核方法，以及 R2A-24 的每次 merge 前条件。

---

## 6. 明确非声明

- 本复核**不是** Accept：不批准 Rev 3，不接受、修改或取代任何 Decision，不认定 R2 Entry 成立，也不认定 §12 的任何处置已经 M-03 定案。
- **不签发、不消费、不修改**任何 AUTH；不授权 S0a、S0b、S1–S10 的任何内容、merge 或分支删除，也不授权 RES-8 例外；不授权 tag、Release、`VERSION` 或修改 adopter。
- 没有修改 `/workspace/kw001` 下的任何文件；没有 clone；没有在 GitHub 上做任何写入；没有 commit 或 push；本轮也没有调用写类 API。
- 不认定 Human 已确认写回方案 Rev 2：我没有看到任何确认的记录。
- R2A-23 所建议的 activity API 端点，其可用性与字段本 lane 没有实测，须由 Executor 以只读 GET 验证后再写入。
- 草案引述的 [Q1] / [Q2] 立场，本 lane 没有采纳，也没有评价。
- 本复核的独立性资格由 Human 判定。

## 7. 收尾状态

- **已授权**（现有记录，本复核未授予任何授权）：
  - `AUTH-KOS-WORKSPACE-001-PLAN-2`（`plan_only`，只覆盖 R2 phase doc 起草，2026-10-31 23:59:59 Asia/Shanghai 到期）；
  - Assignment 处于 `acknowledged` / `plan_only`。
- **待授权**（需 Human 决定）：
  1. **写回方案 Rev 2**（sha256 `48933891bec453d34e48297f4a9e37a5ce5ad21d9d89fc2701fd647ac6ed934b`）的逐字确认，以及据此执行 S0a（merge 并保留 RES-8）；**期限 2026-10-01 11:15 Asia/Shanghai**；
  2. 批准 Decision：§5 所列全部逐字采纳项；
  3. 签发 `AUTH-KOS-WORKSPACE-001-R2` 与 `AUTH-KOS-WORKSPACE-001-R2-BRANCH-DELETE`，AUTH-PLAN-2 标 `consumed`；
  4. 各份审阅是否满足 required-independent；
  5. 版本、tag、Release 各需独立授权。
- **Blocker：本复核没有 Blocker 级 finding。** 外部时间风险仍然存在：S0a 若在 2026-10-01 11:15 Asia/Shanghai 前未进入 `main`，E5 不成立（R3:429–430）。
