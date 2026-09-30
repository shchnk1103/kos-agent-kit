# KOS-WORKSPACE-001 R1 收尾（closeout）Architecture 核对（link / diff / hash，只读；非冻结审阅）

- **审阅者与独立性披露：** 审阅者为 `KOS Architecture Reviewer`（agent id `fcb4dac4-3537-48b6-9d1b-1659f0fe9f9e`），是独立于执行线（iOS开发大师 / Grok Bot Executor）的单独 agent，未参与 KOS-WORKSPACE-001 的设计与实现，结论未采纳执行者自评。需如实披露的共享面：各 agent 运行在同一台共享主机上，`gh` 登录的也是同一 GitHub 账号 `shchnk1103`（见 ARCH-18）；核对全程只读。**是否据此认定本核对记录满足 required-independent，由 Human 最终判定。**（CO-4 只认定了四份 review 报告，没有认定任何核对记录，见 `docs/product-decisions/KOS-WORKSPACE-001-R1-closeout-decision.md:70`、`:84`。）
- **性质：** 按 CO-9（closeout decision:75），这是对 R1 收尾 PR 做的 link / diff / hash 核对，**不是**冻结审阅，也不重新评价设计、plan 或 Decision 的内容。
- **核对 SHA：** `d68d1d6da54c25878b719431c0b487104769337a`（PR #16 squash；committer 时间 2026-09-30 11:15:44 Asia/Shanghai；唯一父提交 `3d8b1b896e6ace152340b395ea8621c542dc140c`；PR head `f06f0606d730aebf34a8b6cd41922b5018285187`）
- **对照 SHA：** `3d8b1b896e6ace152340b395ea8621c542dc140c`
- **核对时间：** 2026-09-30 11:18–11:35 Asia/Shanghai
- **main 是否已前移：** **否。** 11:18 Asia/Shanghai 核对时 `main` HEAD = `d68d1d6…`。本记录只核对该 SHA。
- **方法：** 用已认证的只读 `gh api` GET 获取以下内容：`compare`、`git/trees`、`git/blobs`、`contents?ref=`、PR / issue events、repo events、`branches`、`actions/runs`、check-runs。全树 147 个文件存于 `/workspace/kos-ws-001-review/src-r1c/`，每个文件都按树中给出的 blob SHA 复算，0 处不一致。box 本地做了以下核对：sha256 与 blob 复算、`cmp`、前缀比对（判断是否只追加）、引文逐字比对，以及在 scratch-root 中复跑 validator 并做 5 组负向对照。未 clone，未写任何远端。

缩写（行号均指 d68d1d6）：
- CO = `docs/product-decisions/KOS-WORKSPACE-001-R1-closeout-decision.md`
- A2 = `…-approach-2.md`；PR3 = `…-plan-approval-rev3.md`
- AU1 = `docs/authorizations/KOS-WORKSPACE-001-plan-only.md`；AU2 = `…-plan-only-2.md`
- AS = `docs/assignments/KOS-WORKSPACE-001.md`（612 行）
- DI = `docs/reviews/KOS-WORKSPACE-001-R1-disposition.md`
- HS = `docs/product-decisions/human-seen/2026-09-30-1105-r1-closeout-proposal.md`
- V = `scripts/kos_validate.py`

---

## 1. 结论

| # | 核对项 | 判定 | 证据 |
|---|---|---|---|
| 1 | A-1..A-5（A2 / PR3 接受） | **满足** | A2:9、PR3:9 为 `accepted`；两份 Decision 的 `decision_source` 引文（A2:15、PR3:15）与 CO:15、CO:46 **逐字相同**（程序比对）；HS 重算为 1539 bytes，sha256 `ee3a2954e6df8f49c0b9f222ff7609c07ab8a2b39f5498d9b0dd1e2c3a0bef4a`（以 `ee3a2954` 开头，以 `ef4a` 结尾），正是 Human 引文与 CO:52 所引的文件；A-2 固定于 A2:45–46、A2:82–84，blob `684914eb…` 仍可解析（8413 bytes），PA 在树中的 blob 未变；A-3 见 A2:12、PR3:12；A-4 见 A2:48、PR3:48；A-5 见 PR3:17、PR3:50；被绑定的设计与 plan 零差异 |
| 2 | AUTH 取代（选项 (ii)） | **满足** | AU1 为 `superseded`、`unconsumed`，带 S-03 banner；AU2 与 AU1 同 action / target，`supersedes_ref` 指向 AU1，scope 只覆盖 R2 phase doc 起草，排除项完整，`issuer_role` 与 `decision_source` 可解析；AS:15 已切换，AS:11 仍为 `plan_only`；validator 基线只有 `KOS2006`，负向对照如期出现 KOS2436 / 2437 / 2433 / 2293 |
| 3 | round 2 核对记录落库 | **满足** | `docs/reviews/KOS-WORKSPACE-001-R1-round2-verification-architecture.md`：22305 bytes，sha256 `2f766c4f6b98e3b4e5f4c1416b7b7ae84af6bdef27b66c290ea7ea121219146a`，blob `826374533e229a7b15e9dc8dbb266e53d86e675d`，与 box 源文件 `cmp` 一致 |
| 4 | RES-6 / RES-7 删除、PR #16 head、N-3 | **满足**（写回按计划推迟） | 两个分支的 `branches/<name>` 均返回 404；PR #16 于 11:15:47 发生 `head_ref_deleted`（RES-7），PR #15 于 11:15:48 发生 `head_ref_deleted`（RES-6），actor 均为 `shchnk1103`，都在 11:15:45 merge 之后；删除授权见 CO:15、CO:46、CO:73；`3d8b1b8` 已记入 AS:520–528 |
| 5 | PR #16 改动范围与冻结文件 | **满足** | 共 14 个文件，均在收尾范围内；5 个被修改的旧文件中，3 个只追加，另 2 个是 Decision / AUTH 的状态更正；冻结文件的 blob 全部相同 |

**是否阻挡 R2 phase doc 起草：没有 Blocker。** AU2 生效，起草已获授权，A-01 链可解析（AS:344 起 → AU2 → CO，状态 `accepted`）。下面 §3 列出的观察都是 Note。其中有两点需要在起草 R2 phase doc 时记住：一是起草成果所在 PR 的 merge 和分支处理，需要 Human 另行授权（AU2:21 排除 `merge`，见 AU2:54）；二是 RES-6 / RES-7 的写回有期限（O-4）。

---

## 2. 逐项核对与证据

### 2.1 A-1..A-5

- **状态：** A2:9、PR3:9 为 `"status": "accepted"`；Current Status 镜像同为 accepted（diff 已核）。
- **A-1（`decision_source`）：** 我在本地解析了三份 envelope，并逐字比对：
  - CO:15 中「…」内的引文与 CO:46 正文引文**完全相同**；
  - A2:15 与 PR3:15 的 `decision_source` 以 CO:15 的 `decision_source` 全文为前缀，其中引文**完全相同**，末尾只多了 “recorded in PD-KOS-WORKSPACE-001-R1-CLOSEOUT”；
  - 引文中写明了收尾方案的完整 sha256 `ee3a2954…ef4a`。
- **Human 所见文件：** 重算 HS 为 1539 bytes，sha256 `ee3a2954e6df8f49c0b9f222ff7609c07ab8a2b39f5498d9b0dd1e2c3a0bef4a`（以 `ee3a2954` 开头、`ef4a` 结尾），blob `9095db543735c85c16d0824087ab8ecd5677cd1a`，LF，合法 UTF-8，与 CO:52 一致；它就是 Human 引文中引用的文件。另一份 `human-seen/2026-09-30-0952-plan-1-7-as-shown.md` 重算为 1478 bytes，sha256 `166966b0b87ea3c052a7a8ae13b4483e22c69476e46e7ae6671f38250569a416`，blob `3b2a44cd…10c4`，与 CO:53 一致。HS 第 3 行（第 2 条）的内容与 A-1–A-5 对应。
- **A-2（固定 PA 表）：** A2:45–46、A2:82–84 按 blob `684914eb57306e9f23a0ab2fa34cb3eef0522d57` 固定，并写明“两者不一致时以设计 Rev 3 为准”。`git/blobs/684914eb…` 可解析（8413 bytes）。d68d1d6 树中 `docs/product-decisions/KOS-WORKSPACE-001-approach.md` 的 blob 仍为 `684914eb…`，即 PA 内容未变。
- **A-3（`parent_refs`）：** A2:12 含 `PD-KOS-WORKSPACE-001-APPROACH`，PR3:12 含 `PD-KOS-WORKSPACE-001-PLAN`；两者另外都加了 `PD-KOS-WORKSPACE-001-R1-CLOSEOUT`。CO:12 的 parent 为 `KOS-WORKSPACE-001` 与 `…-R1-HD2`，没有形成环。validator 未对 parent_refs 报任何 diagnostic。
- **A-4（接受记录 PR 的 merge 与删分支）：** A2:48、PR3:48，以及 CO:68、CO:73。Human 引文包含「授权删除 RES-6 和本 PR 的 head 分支。PR 绿了 squash-merge」（CO:46），满足 HD2-2 的“写明删不删”。
- **A-5：** 不是我 RC-4 的 A-1..A-4 之一，而是 Quality R2-Q-14 的要求（DI:314）。PR3:17（outcome）与 PR3:50–52 写明：若本 Decision 以后被取代，HD-5 随之重新评估，不自动延续也不自动失效，由取代它的 Plan Approval 写明结论。**Architecture 判断：合适。** HD-5 定的 Exit 边界（R2 + R5 Kit 侧；R3/R4 移交 adopter）是 plan Rev 3 的结构性内容，应当随 Plan Approval 的取代一并复审；写成“由后继者显式决定”，比“自动失效”或“自动延续”更符合 fail-closed。DI:314 原写作“被否决”，这里改为“被取代”；由于 PR3 现在已是 accepted，“被取代”是正确的触发条件。
- **被绑定文件零差异：** 设计 Rev 3 的 blob 为 `3e66799b54d8572ac0d2917abfbaf95e97f67065`（sha256 `921deb99…f0b5`），plan Rev 3 的 blob 为 `c3fbf1ca8048afe6a8dbe133630bcf2240bb4418`（sha256 `b5082ead…9b24`），在 d68d1d6 与 3d8b1b8 相同；A2:67–68、PR3:68–69 的记载一致。A2:69、PR3:70 的 “Default-branch commit” 已填为 `5dba7c3…`。

### 2.2 AUTH 取代（Architecture 核对 §3 选项 (ii)）

- **旧 AUTH（AU1）：** `status` 由 `active` 改为 `superseded`（diff：envelope 与 Current Status 均已改），`consumption_state` 保持 `unconsumed`，并新增 S-03 banner，说明“从未被消费……不再授权任何动作”，以及 AU1 原“消费”段落中的两个选项均未采用。
  - **判断：合理。** `superseded` 是终态；被取代而未被消费的 AUTH 保留 `unconsumed` 如实反映了事实。V:1177 只要求被取代者处于 `superseded` / `revoked`。
- **新 AUTH（AU2）：**
  - `action` `plan_only`（AU2:14），`target` `KOS-WORKSPACE-001`（AU2:15），与 AU1 相同；
  - `supersedes_ref` = `AUTH-KOS-WORKSPACE-001-PLAN`（AU2:26）；
  - `scope` 只覆盖 R2 phase doc（`docs/design/kos-workspace-001-phase-R2.md`）的起草（AU2:20）；
  - `exclusions` 包含 `source_change`、`phase_execution`、`implementation`、`phase_doc_approval`、`phase_authorization_issuance`、`host_or_environment_action`、`cleanup_task_resources`、`remote_branch_delete`、`adopter_change`、`version_change`、`merge`、`tag`、`release`（AU2:21）。这是 AU1 的 11 项加上 `phase_doc_approval` 和 `phase_authorization_issuance`，只收窄、不放宽；
  - `issuer_role` 与 `product_approver` 逐字相同（AU2:22）；
  - `decision_source` 为 `PD-KOS-WORKSPACE-001-R1-CLOSEOUT`（AU2:23），CO:9 为 `accepted`，CO-5（CO:71）和 Human 引文「签发新的 plan_only AUTH，只覆盖 R2 phase doc 起草」（CO:46）提供了依据；
  - `consumption_state` 为 `unconsumed`（AU2:27）。
- **`expires_at`：** `2026-10-31T23:59:59+08:00`（AU2:25）。Human 的引文与 HS 都**没有**指定这个值。AU2:57–58 自述“此值由 Executor 设定，只收窄授权……Human 可另行更改”。
  - **判断：** 到期时间只会让授权更窄，fail-closed，不构成越权；但它不是 Human 的决定。见 O-1。
- **`artifact_bindings`：** 非空（AU2:16–19），以 `kind: file` 加 sha256 绑定 plan Rev 3（`b5082ead…`）与设计 Rev 3（`921deb99…`），两个 digest 都与我的复算一致。
  - **判断：可以接受，而且比预期更强。** 我在 C-R2-4 中要求的“非空绑定（sha256 绑定 phase doc）”针对的是 **R2 AUTH**；起草阶段 phase doc 尚不存在，绑定起草所依据的两份正文是合理的收窄。validator 未报错。
- **Assignment：** `authorization_refs` 为 `["AUTH-KOS-WORKSPACE-001-PLAN-2"]`（AS:15），`authorization_action` 仍为 `plan_only`（AS:11），`kos.planning` 中 `plan_approval_state` 与 `approach_state` 均为 `accepted`（AS:160、AS:162）。Authorization frontier 从 AS:344 起已更新。
- **validator 复跑：** scratch-root 布局同前，放入 7 份 KOS-WORKSPACE-001 Decision 与 2 份 AUTH，`--as-of 2026-09-30T11:20:00+08:00`。

| 情形 | 结果 |
|---|---|
| 基线 | `structural_result: pass`，只有模板自带的 `KOS2006` |
| 负向 1：AU2 `action` 改为 `source_change` | `KOS2437`（Assignment）+ `KOS2436`（AU2） |
| 负向 2：AU1 envelope `status` 改回 `active` | `KOS2436`（AU2）+ `KOS2243`（AU1，envelope 与 Current Status 镜像不一致） |
| 负向 3：AU2 `supersedes_ref` 改为不存在的 ID | `KOS2433`（AU2） |
| 负向 4：Assignment 改为引用 AU1 | `KOS2437`（Assignment） |
| 负向 5：`--as-of 2026-11-01T00:00:00+08:00`（晚于到期） | `KOS2293`（AU2） |

结论：取代链在现行 validator 下成立，而且每一环都确实被检查。

### 2.3 round 2 核对记录落库

- 仓库文件 `docs/reviews/KOS-WORKSPACE-001-R1-round2-verification-architecture.md` 与 box 源文件 `/workspace/kos-ws-001-review/R1-round2-verification-architecture.md` 均为 22305 bytes，sha256 均为 `2f766c4f6b98e3b4e5f4c1416b7b7ae84af6bdef27b66c290ea7ea121219146a`，blob 均为 `826374533e229a7b15e9dc8dbb266e53d86e675d`，`cmp` 逐字节一致。
- round 1 与 round 2 的两份 Architecture 报告不在本 PR 的改动清单中，blob 与 3d8b1b8 相同（`caa95075…`、`684673d3…`）。
- Quality 核对记录的 sha256 为 `1beb9583…594c`，与 CO:67 一致；它不属于本 lane，未与源文件比对。

### 2.4 RES-6、RES-7、PR #16 head，以及 N-3

- **404：** `branches/docs/kos-workspace-001-r1-record-correction`（RES-6）与 `branches/docs/kos-workspace-001-r1-closeout`（RES-7）均返回 HTTP 404；`branches` 接口只列出 `main`。
- **删除事件：**
  - PR #16：`merged` 于 11:15:45，`head_ref_deleted` 于 **11:15:47**，actor `shchnk1103`，这是 RES-7；
  - PR #15：`head_ref_deleted` 于 **11:15:48**，actor `shchnk1103`，这是 RES-6。
  - 两次删除都在 merge 之后，与 CO:73“删除只在 merge 成功之后执行”一致。
  - repo events API 在核对时尚未返回这两次 DeleteEvent（平台延迟），因此只能以 issue events 为据。
- **合并前 check：** PR #16 head `f06f060` 上 GitGuardian 于 11:14:33 success，`tests` 于 11:15:07 success；merge 于 11:15:45；merge 后 `d68d1d6` 上的 `tests` 于 11:16:24 success。“绿后合并”成立。
- **授权：** Human 逐字「授权删除 RES-6 和本 PR 的 head 分支」（CO:15、CO:46）；CO-7（CO:73）；CO:82 写明这两个分支之外不授权任何删除；AS 的 Boundary 例外一节也已同步。**这两次删除都在授权范围内，ARCH-21 的模式没有再次出现。**
- **写回推迟：** 冻结文本中 RES-6 与 RES-7 仍为 `live`（AS:120–130、AS:133–143），与实际状态（已删除）不一致。这一点已在 CO:73 与 AS:587–590 事先写明：承载分支无法在自身 PR 中如实记为已释放，要在下一次记录事件中写回为 `released`，并在合并后 24 小时内 reconcile。见 O-4。
- **N-3（`3d8b1b8` 入 History）：** AS:520–528 记录了 PR #15 squash `3d8b1b8…`、head `1d30173…`、空提交的原因、各 check 与 run ID，以及“无 `head_ref_deleted`”。我独立核对了三个 run：`36659897783`（pull_request，`33bafc6`，success）、`36661461799`（pull_request，`1d30173`，success）、`36661546612`（push，`3d8b1b8`，success），都与记载一致。**N-3 已解决。**
- **RES-6 `release_trigger`：** 已更正为 `pr_merge`（AS:129），与 plan Rev 3 P:55 一致。RES-7 同为 `pr_merge`（AS:142）。

### 2.5 PR #16 改动清单与冻结文件

`compare 3d8b1b8...d68d1d6` 为 ahead 1 / behind 0，全树 diff 与之一致，共 14 个文件：

| 状态 | 文件 | 性质 |
|---|---|---|
| 新增 | CO | 本次 Human 决定 |
| 新增 | `human-seen/2026-09-30-1105-r1-closeout-proposal.md`、`human-seen/2026-09-30-0952-plan-1-7-as-shown.md` | Human 所见文本的原字节（HD2-7） |
| 新增 | AU2 | 新 AUTH（CO-5） |
| 新增 | `docs/reviews/…-round2-verification-architecture.md`、`…-round2-verification-quality.md` | 核对记录落库（CO-1） |
| 新增 | `docs/evidence/KOS-WORKSPACE-001-R1-closeout-verification.md` | Executor-recorded 验证 |
| 修改 | A2（+33 / −14）、PR3（+30 / −12） | 接受：状态、`decision_source`、`parent_refs`、outcome、Acceptance 节、Default-branch commit |
| 修改 | AU1（+10 / −3） | 状态改为 superseded，加 banner 与 Current Status |
| 修改 | AS（+149 / −33） | 收尾记录：envelope、台账、Current Status、Authority、Boundary、Gates、frontier、Stage、Handoff、History、Related |
| 修改 | DI（+38 / −0）、`…-review-index.md`（+35 / −0）、HD2（+19 / −0） | **只追加**：3d8b1b8 上的旧字节是新文件的精确前缀（本地逐字节比对） |

**越界标记：** 没有发现收尾范围之外的改动。没有触及代码、脚本、schema、模板、`core/`、`ops/`、CI 配置或任何被绑定文件。

**冻结文件的 blob 在 3d8b1b8 与 d68d1d6 完全相同：**

| 文件 | blob |
|---|---|
| 设计 Rev 3 | `3e66799b54d8572ac0d2917abfbaf95e97f67065` |
| plan Rev 3 | `c3fbf1ca8048afe6a8dbe133630bcf2240bb4418` |
| plan Rev 1 | `514bfad9c95e4efb1c688f2659ea0751de46502b` |
| 设计 Rev 1 | `59341ba555ce21573b7d2d8b07da8e375326bbc1` |
| `docs/project-adaptation.md` | `22d3d91fa223d17cc3235ffb124f64391214b10c` |
| `.github/workflows/tests.yml` | `5d294c1c84418b880b4fccba2130ca9250737fe0` |
| PA（superseded） | `684914eb57306e9f23a0ab2fa34cb3eef0522d57` |

另外，round 1 与 round 2 报告、HD（blob `acd7078f…`）都不在改动清单中。

---

## 3. 观察（均为 Note，不阻挡 R2 phase doc 起草）

- **O-1（AU2 `expires_at` 由 Executor 设定）：** Human 的授权没有给出到期值（CO:46、HS 第 4 条都没有）；AU2:57–58 如实说明了这一点。这只让授权更窄，fail-closed，Architecture 认为可以接受。**建议：** Human 在下一次决定中顺带确认或更改这个值，因为 AUTH 的时效属于授权边界，最好由签发者本人表态。
- **O-2（“方案 1–7”在 HS 中只以截断 digest 出现）：** HS 第 1 条写的是 `166966b0…a416`（前 8 位加后 4 位），不是完整 digest。0952 文件的完整 sha256 只记在 CO:53 与 HD2 末尾（HD2:87–89）。CO:56–59 也如实写明 Executor 无法独立证明该文件与当时会话显示的字节相同。
  - 影响有限：CO-3（CO:69）说三条规则以 HD2 在 3d8b1b8 上的版本为准，而 Human 引文直接点名了 HD2-5、HD2-2、HD2-7，这三条的文本早已落库在 `main` 上（3d8b1b8），可以复核。
  - **建议：** 今后按 HD2-7 引用 digest 时写完整的 64 位；这一条可以并入第 18 或第 22 项，放到 R2 处理。
- **O-3（A-5 的措辞变化）：** DI:314 写“被否决”，PR3:50 写“被取代”。在 PR3 已为 accepted 的前提下，“被取代”是正确的触发条件，没有弱化原意。
- **O-4（RES-6 / RES-7 写回的期限与授权来源）：** 冻结文本中两行仍为 `live`（AS:130、AS:143），实际已在 11:15:47 与 11:15:48 删除。按设计 Rev 3 D:121–123 与 D:220（`docs/design/kos-workspace-001-resource-ledger-lease-planning.md`），写回须在 24 小时内完成，即 **2026-10-01 11:15 Asia/Shanghai 前**。AS:587–590 写明了这件事，但写回记录 PR 本身的 merge 授权来源仍未定（DI 第 18 项，carried → R2；DI:355–358）。
  - **建议：** 下一次 Human 授权时（例如 R2 phase doc 起草 PR 的 merge 授权）一并写明写回内容与分支处理，否则 24 小时期限会与“无 merge 授权”发生冲突。如果 R2 phase doc 起草 PR 在期限前合并，就在那个 PR 里一并写回并登记它自己的分支。
- **O-5（`created_at` 语义已统一）：** AS:554–556 起规定分支行的 `created_at` 取远端 CreateEvent 时刻，RES-2 已更正为 `22:22:40`。我核对 repo events，CreateEvent 为 `2026-09-29T14:22:40Z`，即 22:22:40 Asia/Shanghai，一致。

---

## 4. 明确非声明（non-claims）

- 本记录**不是**冻结审阅，不重新评价设计 Rev 3、plan Rev 3、A2、PR3、CO 或 AU2 的内容正确性；只核对链接、差异、哈希与授权链。
- **不构成** Accept：不接受、不修改、不取代任何 Decision，不认定 R1 收尾的有效性，不认定 R2 已开始。“R1 已收尾”是 CO 与 AS 的记录内容，由 Human 决定，不由本记录确认。
- **不签发、不消费、不修改**任何 AUTH，不批准任何 phase doc，不授权 R2 实施。
- **不授权** merge、分支删除、写回记录 PR、tag、Release、`VERSION`/CHANGELOG，也不授权修改任何 adopter。
- 未 clone；未在 GitHub 上开启、评论、approve 或合并任何 PR/Issue；未创建或删除分支；没有在任何地方发布内容。所有访问都是只读 GET。validator 的复跑与负向对照只在 box 本地的 `/tmp/kos-r1c` 中进行。
- 本记录的核对结果**不是** `Quality-reverified` 证据，也不是 Gate 证据；R1 Exit (1)–(5) 的逐项证据核对属于 Quality lane 的交接范围（AS 的 Handoff 一节）。
- 未采信执行者自评：CO、AS History、DI、AU2 与 evidence 中的陈述都已按上文独立核对；删除时刻、actor、check 时间与 run 结论都直接取自 API。
- 本记录的独立性资格由 Human 最终判定（见文首披露）。

## 5. 收尾状态

- **已授权（记录在 d68d1d6 中，非本记录授予）：**
  - `PD-KOS-WORKSPACE-001-R1-CLOSEOUT`（accepted，Human 11:00 逐字确认）：接受 A2 与 PR3；确认 HD2-5、HD2-2、HD2-7；认定四份报告满足 required-independent；AU1 由 AU2 取代；收尾 PR 在全部 check 绿后 squash-merge 并删除其 head 分支；删除 RES-6。merge 与两次删除都已按授权执行，并由 API 核实。
  - `AUTH-KOS-WORKSPACE-001-PLAN-2`：active、`plan_only`，只覆盖 R2 phase doc 起草，到期 2026-10-31 23:59:59 Asia/Shanghai，`supersedes_ref` 为 `AUTH-KOS-WORKSPACE-001-PLAN`（superseded）。
  - Assignment：`acknowledged` / `plan_only`。
  - 本记录**没有**授权任何事项。
- **待授权 / 待决：**
  1. RES-6 与 RES-7 写回为 `released`、补记 PR #16 squash `d68d1d6`，须在 2026-10-01 11:15 Asia/Shanghai 前完成，承载该写回的记录 PR 及其 merge 需要授权（O-4，第 18 项）；
  2. 由 Human 确认或更改 AU2 的 `expires_at`（O-1，建议项）；
  3. R2 phase doc 的起草成果，以及它所在 PR 的 merge 与分支处理，需 Human 单独授权（AU2:54）；
  4. R2 phase doc 的批准（accepted Decision，绑定 path + sha256 + blob），以及 R2 AUTH（`supersedes_ref: null`、`expires_at`、sha256 绑定 phase doc，处置 AU2；DI:359–361）；R2 phase doc 须纳入 C-R2-1–C-R2-5 与第 16–24 项；
  5. 是否认定两份 round 2 核对记录及本记录满足 required-independent（Human；CO:84）；
  6. 版本、tag、Release 各需独立授权。
- **Blocker：无。** 起草 R2 phase doc 没有架构层面的阻挡。
