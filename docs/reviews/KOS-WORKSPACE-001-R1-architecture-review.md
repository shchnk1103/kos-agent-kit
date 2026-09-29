# KOS-WORKSPACE-001 独立架构审阅（R1，只读）

- **审阅基线 SHA：** `1d66d9922b6b7046b71bdf3a75556a5c3b43fd5e`（PR #10 squash，committer 时间 2026-09-29 22:35 Asia/Shanghai；父提交 `37e8f11f6870b4592cd68426e5ef391c094502c6`；已通过 GitHub API 确认该 SHA 存在，签名 verified）
- **审阅时间：** 2026-09-29 22:53 Asia/Shanghai
- **main 是否已前移：** **是。** 当前 `main` HEAD = `0ff2cb2337bffe49b239f03b9ecd8111eadb63ff`（2026-09-29 22:44 Asia/Shanghai，“assign independent Architecture and Quality reviewers (#11)”），比基线多 1 个提交：修改了 `docs/assignments/KOS-WORKSPACE-001.md`（命名 reviewer），并新增 5 个 `__pycache__/*.pyc` 文件。**本审阅只针对基线 SHA**，未审阅 #11 的内容。
- **审阅范围（均在基线 SHA）：**
  - `docs/design/kos-workspace-001-resource-ledger-lease-planning.md`（368 行）
  - `docs/design/kos-workspace-001-plan.md`（99 行）
  - `docs/product-decisions/KOS-WORKSPACE-001-approach.md`（113 行）
  - `docs/product-decisions/KOS-WORKSPACE-001-plan-approval.md`（81 行）
  - `docs/assignments/KOS-WORKSPACE-001.md`（238 行）
  - 参照材料：`core/*`、`ops/*`（重点 `kos-2.1-operational-maturity.md` 的 M-02/M-03/A-01，`kos-2.2-operational-reliability.md` 的 R-01/R-05/R-06/R-08，`human-operated-evidence-gate.md` 的 H-01，`agent-orchestration.md` 的 writer lease），`schemas/kos-record-v1.schema.json`、`scripts/kos_validate.py`、`docs/project-adaptation.md`、`templates/`，以及全仓库 122 个文本文件（用于 ID 冲突扫描）。
- **方法：** 通过已认证的 `gh api` 做只读 contents 调用，按基线 SHA 取文件（raw.githubusercontent 返回 404；未匿名 API 被限流），副本存于 `/workspace/kos-ws-001-review/src/`，用 `nl -ba` / `rg` 引用行号。未 clone 仓库，未写入任何远端。
- **审阅者与独立性披露：** 审阅者为 `KOS Architecture Reviewer`（agent id `fcb4dac4-3537-48b6-9d1b-1659f0fe9f9e`），是独立于执行线（iOS开发大师 / Grok Bot Executor）的单独 agent，未参与 KOS-WORKSPACE-001 的设计与实现，结论未采纳执行者自评。基线版 Assignment 要求 Architecture reviewer 不来自 Executor lineage（`docs/assignments/KOS-WORKSPACE-001.md:106`）。需如实披露的共享面：各 agent 运行在同一台共享主机上，`gh` 登录的也是同一 GitHub 账号 `shchnk1103`（见 ARCH-18）；审阅全程只读。**是否据此把本报告认定为满足 required-independent 的 Architecture 结论，由 Human 最终判定。**

---

## 结论：**Pass with conditions**

总体方向在架构上成立：三份合同都是可选的 ops 追加，采用前须经 Upgrade Review；台账挂在已有 Assignment 记录上，没有另建全局数据库；lease 运行态放在 host 本地，并明确不做权威记录；F-01 不新增 Assignment lifecycle 状态。按 `core/upgrade-governance.md:16`，这属于兼容 minor 的形态。不过我独立核对后发现，设计有几处与现有 core/ops/schema/validator 文本存在**可证实的冲突或缺口**：
- 预授权清理的目标集合在签发后仍可变，还超出了已记录的 Human 输入（H-01、A-01）；
- close gate 与 `assignment_close` 触发器会互相卡死，且把 M-03 的语义挪作他用；
- `extensions` 的用法违反 `docs/project-adaptation.md:39`；
- “validator 不解释 extensions”的说法与 `kos_validate.py` 的实际行为不符；
- 按现有 validator 规则，phase AUTH 与 cleanup AUTH 无法同时挂在一个 Assignment 上；
- Kit Assignment 伸进了 adopter 的试点工作。

这些问题都能在 R2 phase doc 或设计修订中解决，不必推翻已选路线。因此给 Pass with conditions，条件见下文，**在满足前不应批准 R2 phase doc 或签发 R2 AUTH**。

---

## Findings

> 严重度：Blocker / Major / Minor / Note。行号均指基线 SHA。缩写：D = `docs/design/kos-workspace-001-resource-ledger-lease-planning.md`，P = `docs/design/kos-workspace-001-plan.md`，PA = `docs/product-decisions/KOS-WORKSPACE-001-approach.md`，PP = `docs/product-decisions/KOS-WORKSPACE-001-plan-approval.md`，AS = `docs/assignments/KOS-WORKSPACE-001.md`，V = `scripts/kos_validate.py`，S = `schemas/kos-record-v1.schema.json`。

### ARCH-01 — Major — 预授权清理绑定在一个可变台账上，签发后目标集合仍可扩大；目标跨主机，并包含外部写入
- **位置：** D:127、D:130–134、D:157–159；AS:42–51（RES-2 `host: github.com`、`kind: branch`）
- **问题：** AUTH 的 `artifact_bindings` 只是 `{"kind":"file","identity":"docs/assignments/EXAMPLE-TASK.md#resource-ledger"}`，没有 digest（D:132）。scope 是“ledger rows … whose release_trigger fired”（D:134），而 L-01 要求任务过程中持续登记新行（D:62–64）。所以签发时可删除的集合**尚不确定**，签发后还会增长。同时，`revalidation_triggers` 包含 `resource_ledger_changed`（D:127）：只要新增一行，AUTH 就该重新校验，这与“ready 时签发、关闭时消费”（D:158）自相矛盾。`target` 写的是 “… on host example-host”（D:130），但台账行本来就跨主机（远端分支用 `github.com`，D:80）。删除远端分支属于外部可见写入，却被归进单主机的预授权里。
- **依据：** H-01 “每个原子操作记录副作用集合…和适用授权”（`ops/human-operated-evidence-gate.md:29`）；“每个非 `read-only` 原子操作都必须引用…覆盖该目标和副作用的有效授权…把 `cleanup` 写进 allowlist 也不会自动授权破坏性删除”（同文件:52–54）；“按固定身份和单独授权清理”（同文件:88）。A-01：“action、target、scope、exclusions…必须精确覆盖当前动作…范围扩大一律为 `UNKNOWN`”（`ops/kos-2.1-operational-maturity.md:72–76`）。R-05：“外部、破坏性…动作仍须在执行时解析当前有效的人类 Decision/Assignment”（`ops/kos-2.2-operational-reliability.md:25`）。
- **建议：** 签发时把 AUTH 绑定到台账快照（规范化 `extensions["kos.resource-ledger"]` 的 `sha256`，或逐行 `res_id` 白名单）。新增行只能二选一：（a）重新签发或追加 AUTH；（b）AUTH 事先写明**有界**的未来类别（kind 白名单、`ephemeral`、host 列表、行数/字节上限、task root 前缀），且超出即 `UNKNOWN`。`target` 改为 Assignment ID 加显式 host 列表。远端分支删除从本类中拆出，另设 action 与 AUTH。去掉或重新定义 `resource_ledger_changed`，例如只在“快照外的行被纳入”时触发。

### ARCH-02 — Major — 预授权范围扩展到删除 `evidence-hold` 原件，超出已记录的 Human 输入，也缺少 H-01 要求的 Gate/保留政策前置
- **位置：** D:115（“Human…已表达接受‘带固定排除项的 ephemeral 预授权清理’这一方向”）、D:134（“…ephemeral, or evidence-hold after a verified archive”）；PA:60–61；AS:116–117
- **问题：** 已记录的 Human 输入第 1 条只接受 **ephemeral** 预授权清理（PA:60，AS:116）；第 2 条“原始证据经 tar + digest 归档并完成校验后可删除”（PA:61）是**删除条件**，没有说“预授权”。设计却把 evidence-hold 原件也放进同一预授权 scope（D:134）。归档流程（D:164–177）只要求解包校验，没有要求确认相关 Gate 已满足、项目保留政策允许删除。
- **依据：** H-01：“测试环境 cleanup 和审核证据 retention 是两个独立动作，删除审核证据前必须满足项目的 Gate 与保留政策”（`ops/human-operated-evidence-gate.md:136–137`）。KOS 2.0：“权威未知…时停止”（`core/kos-2.0-spec.md:17`）。
- **建议：** 从 `cleanup_task_resources` 中移除 evidence-hold，或者取得 Human 对“证据原件预授权删除”的**明确**决定并单独记录。删除证据原件前增加两项前置：引用证据的 Gate 已 passed/closed，且项目 retention policy 已解析。两项都写进 exclusions 与工具规格。

### ARCH-03 — Major — `kos-cleanup` 把 AUTH 当成机器执行许可；多次使用与单次消费语义不一致；缺少逐次审计轨迹
- **位置：** D:193（“只有显式 `--apply` 且提供解析到 active、未消费 `cleanup_task_resources` 的 AUTH 引用才执行”）、D:158–159（“在关闭 cleanup 执行后记为 `consumed`”）、D:86（`release_trigger` 含 `handoff`/`phase_exit`/`date`）、D:203
- **问题：** （1）工具只检查 AUTH 是否 active 且未消费，没有要求解析 Assignment → AUTH → accepted Decision 整条链，也没有逐字段精确覆盖。（2）release trigger 会在 phase_exit、handoff、date 等时点多次触发，一份 AUTH 因此会在任务期间被多次使用，却只在最后记 `consumed`。schema 的 `consumption_state` 只有 `unconsumed|consumed|not_applicable`（S:189），无法表示部分消费，中间的每次执行都不留消费痕迹。（3）确定性报告（D:203）没有规定落到哪里、以什么记录类型保存。（4）工具在 host 本地运行，读的是本地 checkout，可能拿到已被撤销（`revoked`，S:100）但尚未拉取的旧 AUTH。
- **依据：** R-05：“它不是 bearer token、认证机制或机器执行许可”（`ops/kos-2.2-operational-reliability.md:25`）。Authorization 模板：“不能让工具仅凭 `status: active` 执行外部、破坏性…动作。它必须由引用它的 Assignment 和一份 `accepted` Decision…共同解析”（`templates/docs/authorizations/_template.md:36–40`）。A-01（`ops/kos-2.1-operational-maturity.md:70–76`）。H-01 cleanup 须“输出零残留或明确失败”，并进入交接（`ops/human-operated-evidence-gate.md:88–91`）。
- **建议：** `--apply` 前完整解析 A-01 链；`--apply` 必须由有权操作者显式触发，并记录触发者。二选一：一次 cleanup 事件对应一份 AUTH；或者规定一份 AUTH 下每次执行都写一条消费/receipt 条目（append-only，进入 Assignment History 或作为 `evidence` 记录提交），最后一次再标 `consumed`。解析 AUTH 前先取默认分支最新 HEAD，并在报告中记下所用 commit。

### ARCH-04 — Major — close gate 与 `assignment_close` 触发器互相卡死；24h 守卫加剧；M-03 被挪用，形成双重 gate
- **位置：** D:86、D:98–110、D:176、D:198；AS:50（RES-2 `release_trigger: assignment_close`）
- **问题：**
  - **卡死：** gate 要求“Assignment 进入 `closed` 前，台账每一行必须是…`released`…”（D:98–100），而 `release_trigger: assignment_close`（D:86）按字面要到关闭时才触发。关闭前触发器没有发生，关闭又要求它已释放。本仓库自用的 RES-2 就是这种情况（AS:50）。
  - **24h 守卫：** “目标内最近写入不足 24 小时则跳过”（D:198）意味着最后一次构建后 24 小时内无法清理，这一行只能停在 `live` 或 `cleanup-failed`，两者都阻止关闭（D:104）。
  - **M-03 挪用：** M-03 的对象是 Architecture/Quality“有条件通过”的残余项，处置为 `fix`/`accept`/`tech_debt:<ID>`（`ops/kos-2.1-operational-maturity.md:41`；R-06 `ops/kos-2.2-operational-reliability.md:29` 规定 `accept` 须绑定有权风险决定）。设计把它扩到台账行，删掉了 `fix`（D:109–110）。“超出 Assignment 生命周期的 `retained` 行”在关闭时几乎都成立，于是每个 retained 行，包括每个证据归档本身（D:176，`keep`），都要走一次**风险接受** Decision。把合规保留当作风险接受，语义不对。gate 第 2 条（D:101，“retained 且具有 owner 与到期…”）与 D:109 实际构成两道不一致的门。
- **依据：** 如上。另有 KOS 2.0 生命周期 `Completed -> Reviewed -> Closed`（`core/kos-2.0-spec.md:34–35`）。
- **建议：** 把 `assignment_close` 定义为“closeout 开始”（`reviewed` 之后、`closed` 之前），并写出次序：reviewed → cleanup → 台账终态 → closed。说明 24h 守卫与 closeout 如何配合，例如关闭时允许 `ephemeral` 的 derived 类资源豁免 24h，或以显式 `cleanup-failed → transferred` 收尾。符合保留政策的 retained 行**不**算残余项，只有例外（`cleanup-failed`、超出政策的 `keep`）进入残余处置。要么沿用完整 M-03 词表（含 `fix`），要么另定词表并说明它不是 M-03。

### ARCH-05 — Major — 关闭后 retained/keep 行与项目级归档没有 owner，Assignment 关闭后的记录变更未定义
- **位置：** D:82（`owner_lane`…“不是 runtime 名”）、D:85（“`keep` 必须同时有 owner 与 `review_by`”）、D:101、D:176、D:182
- **问题：** 字段表里没有 `owner` 字段，只有任务级的 `owner_lane`，而 lane 随 Assignment 结束而退役（`ops/agent-orchestration.md:103–105`）。项目级归档放在 `~/.kos-work/<repo>/archive/`（D:182），却登记成**任务** Assignment 的台账行（D:176）。Assignment `closed` 后，谁来复核 `review_by`、谁来更新行状态、改动已关闭 Assignment 是否构成新的 M-02 trigger，都没有说明。
- **依据：** “一次任务的 Assignment 不创建或转移长期角色”（`core/kos-2.0-spec.md:12`）。“每个状态、文件范围和副作用在任一时刻只能有一个主要 owner”（`core/permanent-roles.md:15`）。M-02 trigger 身份与非递归收尾（`ops/kos-2.1-operational-maturity.md:13–28`）。
- **建议：** 关闭时把跨生命周期的行移交给一个常设 owner 记录，例如由长期角色拥有的项目级 retention 登记，或 `tech_debt` 记录。台账增加显式 `owner` 与 `receiver` 字段。规定已关闭 Assignment 的台账只能以 append-only History 追加，并说明这是否构成 M-02 trigger。

### ARCH-06 — Major — `extensions` 用法违反现有规则：用 Kit 命名空间，承载与授权相关的数据，未知消费者会 fail-open
- **位置：** D:17–18、D:69–70、D:216–217、D:231–234、D:299–300；AS:25–69（`kos.planning` 含 `plan_ref`、`approved_plan_sha256`）
- **问题：**
  - **规则冲突：** 仓库唯一成文的 extensions 规则是“`extensions` 只能承载**项目命名空间**，不能覆盖 core 字段或**产生授权**”（`docs/project-adaptation.md:39`，位于 KOS 2.2 Profile 边界一节；它是否也约束 record envelope 的 extensions，文本没有说清）。设计却用了 `kos.*` Kit 命名空间，并在其中放入：会**收窄**授权的 `simulator_lease` 绑定（D:231–234）；供 gating 使用的 `plan_ref`（D:299–300）；批准 digest（AS:65–66）。
  - **语法兼容但语义不安全：** S:45 的 `"extensions": {"type": "object"}` 让任何 v1 记录都能通过 schema，但不认识 L-02 的 A-01 解析方会忽略 extensions，把一份实际受租约约束的 AUTH 当成范围更宽的授权（fail-open）。设计只在 exclusions 里加了 `operate_non_leased_simulator`（D:235）作部分缓解。
  - **与先例不一致：** 同样是 `kos.*` 合同，`kos.release-evidence` 有独立 schema 和 reference evaluator（`ops/release-evidence.md:6–8、17–21`），这里的 extensions 载荷却没有 schema。版本号也不统一：设计写 `"1.0"`（D:70），自用记录写 `"1.0-proposed"`（AS:27、56、60）。
  - **升级风险：** R5 计划把 binding kind 正式化成 schema minor（D:233–234，P:86）。按 KOS 2.2 设计，“a newer minor fails closed until the Kit is upgraded”（`docs/design/kos-2.2-operational-reliability.md:207–208`），届时会同时存在 extensions 与正式字段两种表示。
- **判定：** 按 `core/upgrade-governance.md:16`，用 extensions 本身**可以**算兼容 minor，因为 schema 与 validator 都不变。但若不先补齐规则，它不满足“不能产生授权”这条现有约束。
- **建议：** 由 Architecture 权威作出决定：为 Kit 可选合同保留 `kos.` 命名空间（修订或澄清 `docs/project-adaptation.md:39` 的适用范围）；明文规定 extensions 只能收窄、不能放宽授权，且消费者**无法解释** Authorization 上的 `kos.*` extension 时，必须按 `UNKNOWN`（fail-closed）处理；所有收窄约束同时写进 `scope`/`exclusions` 文本；每个命名空间发布 JSON Schema 和 evaluator，版本号统一；为 R5 写明从 extension 迁到正式字段的双读与弃用路径。

### ARCH-07 — Major — “不改 validator 也兼容”的说法与现行 validator 行为不符，多处会在 advisory/required 模式报错
- **位置：** D:17–18（“validator 当前不解释其内容”）、D:79、D:221、D:224（设计要求字面值 `UNKNOWN`）、D:130、D:145、D:270；AS:11、AS:15、AS:181–184
- **问题（已核对源码）：**
  1. `_contains_unknown` 会递归扫描**整个 envelope**，extensions 也在内（V:566–567、V:1446–1456）。设计规定的 `kind: UNKNOWN`、`sim_policy: UNKNOWN`、`resolved_udid: UNKNOWN` 都会触发 KOS2219。所以“不解释”一说不准确。
  2. `_valid_assignment_authorization` 要求 AUTH 的 `target == assignment.record_id`、`action == assignment.authorization_action`、`issuer_role == responsibilities.product_approver`（V:1180–1191，报 KOS2437）。设计示例的 target 是自由文本（D:130），issuer 写 `"Product Lead"`（D:145），而本仓库的 product_approver 是 “Human Product Owner DoubleShy0N acting as Product Lead”（AS:23）。更根本的是，`authorization_action` 是单个字符串（S:37、S:51），phase AUTH（F-01）与 `cleanup_task_resources` 不可能同时出现在同一个 Assignment 的 `authorization_refs` 里而不触发 KOS2437。
  3. `authorization_refs` 要求 `minItems: 1`（S:54），且每项必须解析为已存在的 authorization（V:911–915、V:1353–1356，KOS2402）。F-01 要求批准前为 `plan_only`（D:270），这就需要一份真实存在的 `plan_only` AUTH。本仓库 Assignment 引用的 `AUTH-KOS-WORKSPACE-001-PLAN` 并未签发（AS:15、AS:181–184；PP:78），是悬空引用（本仓库无 `.kos/project.json`，目前不扫描，R-08 `ops/kos-2.2-operational-reliability.md:37`）。
  4. 模板 Profile 的 `max_envelope_bytes` 为 65536（`templates/.kos/project.json:20`）。超限时整份 envelope 不解析（V:483–486，KOS2113），大型台账会让整条记录结构失败。
- **依据：** R-08 “`required`：配置的结构缺陷 fail-closed”（`ops/kos-2.2-operational-reliability.md:40`）。
- **建议：** R2 phase doc 必须写清：多份 AUTH 如何并存（例如 `authorization_action` 表示“当前阶段动作”，cleanup AUTH 从台账 extension 引用而不进 `authorization_refs`，或定义 target 约定）；`plan_only` AUTH 由谁签发、格式如何；extensions 里用 `null` 加显式状态字段代替字面 `UNKNOWN`，或者明确接受 KOS2219；给出台账大小策略。若确需改 validator，按 R5 单独决策，并在兼容性表中写明 required 模式下的已知不兼容。

### ARCH-08 — Major — F-01 与 A-01：新词汇、签发者、phase doc 批准记录、digest 稳定性、批准 commit 可达性
- **位置：** D:158（“授权在 Assignment 进入 `ready` 时随任务签发（或随 Plan Approval）”）对比 D:271（“只批准计划，不自动签发各阶段 AUTH”）与 PP:17、PP:78；D:270、D:272、D:281–282；P:21–23；PP:16、PP:56–59、PP:61–63
- **问题：**
  - `plan_only`（authorization_action）与 `source_change`（exclusion）是新词汇，全仓库只出现在本 PR 的文件里（已 rg 核对），A-01 中没有定义。
  - D:158 允许“随 Plan Approval”签发 cleanup AUTH，与 D:271 和 PP:17/PP:78 冲突。
  - phase doc “由 Human Product Lead 批准”（D:272），但没有说用什么记录类型。A-01 要求 AUTH 的 `decision_source` 解析到 accepted Decision（`ops/kos-2.1-operational-maturity.md:70–72、77–78`），而 Plan Approval 明确不签发阶段 AUTH，phase AUTH 的 `decision_source` 该指向哪份 Decision 没有着落。
  - **digest 稳定性：** “phase doc 变化使 AUTH 失效”（D:272），任何字节变化都算，包括状态头更新。已实测：plan 的 editorial Rev 2 就让 SHA-256 从 `4e138a6d…8118`（`320cbad`）变成了 `20c35766…faa9`（基线），与 PP:57/PP:63 所记一致。phase doc 若沿用同样的状态头写法，每次更新状态都会让 AUTH 失效。CRLF/编码规范化也没有规定。
  - **可达性：** 我核对了 GitHub compare：`320cbad` 与基线是 `diverged`，merge-base 为 `37e8f11`，即 `320cbad` **不是** main 的祖先，只能通过 PR #10 的 refs 取到。PP:59 的复核命令 `git show 320cbad:…` 在只含 main 的普通 clone 中会失败（我经 API 验证 digest 属实）。
- **建议：** phase doc 批准记录为一份 accepted Decision，其 `scope` 绑定 path、`sha256` 以及**默认分支可达**的 commit 或 git blob SHA；phase AUTH 的 `decision_source` 指向该 Decision。被绑定的文件内不放可变状态，状态放在 Assignment。规定规范化方式（UTF-8、LF），或直接绑定 git blob SHA。substantive 修订须新 Decision 加新 AUTH（`supersedes_ref`）；editorial 修订不得改动被绑定的文件。在 F-01 合同中定义 `plan_only`/`source_change`，并说明与 A-01、B-01 的关系。Plan Approval 的绑定补记可达的 squash commit（基线中 Rev 1 内容可由 Rev 2 editorial diff 复原，但须显式记录）。

### ARCH-09 — Major — Kit/项目边界：Kit Assignment 的退出条件依赖 adopter 试点，host 清理也挂在 Kit Assignment 下
- **位置：** P:55–79（R3/R4 在 Universe Keyboard 执行）；AS:19、AS:108（Environment Executor = 用户 Mac 上的 Codex，负责 “R3 host 清理与 simulator 工作”）；AS:173–174（Exit：“试点证据（R3/R4）”）
- **问题：** R3/R4 的交付物是 adopter 自己的 Upgrade Review、Playbook 和试点 Assignment（P:60、P:73），但 Kit Assignment 的 Exit 要求这些证据，且把 adopter 主机上的清理列为本 Assignment 的职责。结果是 Kit Assignment 的生命周期依附于 adopter 的决定与执行。Apple adapter 本身确实留在项目侧（D:259–260，PA:100），这一点是干净的。
- **依据：** “更新或 merge 上游 Kit 不编辑采用者…采用者先完成既有 Upgrade Review”（`ops/agent-orchestration.md:213–214`）；“不得迁移为通用规则：任何特定产品的…设备证据…人员授权”（`docs/project-adaptation.md:26–28`）；Kit “不能凭地址创造项目中不存在的授权”（`core/one-link-bootstrap.md:5`）。
- **建议：** Kit Assignment 以 R2（加上 R5 的 Kit 侧收紧）为 Exit。R3/R4 改为 Universe Keyboard 仓库内的 adopter Assignment，由其自己的 Authority 和 Environment Executor 承担；其证据以 non-authoritative input 形式回流到 R5 Decision。

### ARCH-10 — Minor — 通用合同词汇带 Apple/供应商色彩；ledger `kind` 是封闭枚举，没有 adopter 扩展点
- **位置：** D:79（`derived_data`、`sim_clone`、`result_bundle`；“未列出的类型为 `UNKNOWN`，阻止 cleanup”）、D:185（`~/.codex/worktrees`）、D:221–224（`sim_policy`、`resolved_udid`）、D:257（`-destination id=<UDID>`，这是 xcodebuild 语法）；对比 D:211（lease `kind` “adopter 可登记更多”）
- **依据：** `docs/project-adaptation.md:18、28`；`ops/agent-orchestration.md:360–361`（设备、清理规则参数化到项目 Profile/Playbook）。
- **建议：** 通用字段中性化，例如 `env_policy`、`resource_id`、“按解析出的稳定设备 ID 绑定，而不是按名称”。ledger `kind` 提供 Profile 注册的 adopter 命名空间扩展。Apple 示例移到附录或 adopter Playbook。

### ARCH-11 — Major — L-02：与 writer lease 的交互、lane replacement、崩溃与 pid 语义、审计轨迹都有缺口
- **位置：** D:37（“lease 本身就是一种被台账登记的 host-local 资源”）对比 D:79（kind 枚举中没有 `lease`）；D:210–212、D:241–250；D:22–23
- **问题：**
  1. **单写者：** 台账行由 Environment Executor 在另一台主机观察（D:22），Assignment 记录却可能由 Executor 持有 writer lease。设计没有说台账由谁写，存在两个 writer 写同一记录的风险。
  2. **缺少移交与 replacement：** writer lease 要求“释放点与 receiver 确认”（`ops/agent-orchestration.md:113–114`），replacement 须继承 lane（同文件:96–97）。L-02 的 owner 含 `provider`/`pid`（D:243），没有 transfer 或 receiver 确认，替换后的 runtime 只能等 TTL 过期且 pid 消失才能回收。
  3. **pid 语义：** 以“每条命令一个短命 shell”方式运行的 agent，其 pid 该取哪个进程没有定义；pid 复用会让 lease 永不可回收；heartbeat（D:246）隐含需要一个常驻进程。
  4. **审计：** reclaim 记录（D:247–248）存放在哪里没有规定；lease 文件不进 Git（D:241），事后无法证明某次被授权的 simulator 操作发生时确实持有租约（`simulator_lease_lost_or_expired`，D:236）。
  5. 自称 lease 会登记进台账（D:37），但 kind 枚举里没有 `lease`（D:79），按 D:79 会被当作 `UNKNOWN`。
- **依据：** `ops/agent-orchestration.md:96–97、103–105、113–114`；R-07 Handoff Snapshot 须包含“环境、未消费授权”（`ops/kos-2.2-operational-reliability.md:31`）。
- **建议：** 规定台账唯一 writer（writer lease 持有者），Environment Executor 通过 handoff 提交观察结果。acquire、final renew、release、reclaim 事件以 append-only 方式镜像到 Assignment History 或 Evidence。owner 身份定义为 lane + host + runtime 实例 + 进程启动时间。增加带 receiver 确认的 transfer 协议。要么把 `lease` 加入 kind，要么删掉 D:37 的说法。

### ARCH-12 — Minor — “六项固定 exclusions”与实际列出的 8 项对不上；部分排除只写在正文里
- **位置：** D:136–143（8 项：`dirty_worktree`…`force_flags`、`merge`、`release`）对比 D:157（“六项固定 exclusions 不得被 adopter 删除或弱化”）；D:159（`keep` 行排除只在正文中）；D:235（L-02 固定排除没有并入 cleanup 示例）
- **问题：** “只能增加、不能删除”的下限规则依赖一份精确清单，现在是哪六项有歧义。
- **建议：** 列出不可删除的确切 exclusion token，把 `keep_row`、`other_task`、L-02 的两项并入机器可读的 `exclusions`。

### ARCH-13 — Minor — 台账字段与 mirror 有缺口；Markdown 台账不受同记录 mirror 校验
- **位置：** D:85/D:101（要求 owner，但没有对应字段）、D:89（`transferred` 要求 receiver，但没有对应字段）、D:70（“冲突时以 envelope 为准”）；AS:164–167（Markdown 表缺 `evidence_refs`/`archive_ref` 列）
- **依据：** validator 的同记录 mirror 只解析 Current Status 表（V:502–520）；R-01 规定 envelope 只拥有机器字段，“理由与详细证据仍由 Markdown 持有”（`ops/kos-2.2-operational-reliability.md:7`）。
- **建议：** 补 `owner`、`receiver` 字段；在 L-01 中明确 Markdown 台账是派生视图，并提供 evaluator 做一致性检查。

### ARCH-14 — Note — 自用台账已经出现漂移
- **观察：** 基线中 RES-2 `origin:docs/kos-workspace-001-design` 状态是 `live`（AS:44–51；PR #10 head ref 即此分支）。审阅时 GitHub API 显示远端只剩 `main`，该分支已不存在。**删除时间和执行者无法核实**（可能是合并时自动删除，也可能在基线之后）。L-01 尚未采用（AS:162），这不构成违规，但印证了 D:356 所说的“台账与实际状态漂移”风险，也说明 ARCH-03/ARCH-11 的逐次审计轨迹确有必要。RES-1 路径 `/workspace/kw001/kos-agent-kit` 在共享 box 上仍然存在（只读 `ls` 核对）。

### ARCH-15 — Minor — 编号：没有冲突，但缺少集中登记，还有易混标签
- **核对结果：** 扫描全仓库 122 个文本文件，`L-0x`、`F-0x` 只出现在本 PR 的 5 个文件中，**没有冲突**。D:28–32 列出的已用 ID 与实际一致（M-01–M-05、E-01、A-01、B-01、G-01–G-05、H-01、H-02、P-01、D-01、R-01–R-08、S-02/S-03、W-01）。
- **问题：** （1）仓库没有集中的合同 ID 登记表，ID 选择靠人工扫描（D:28–32）。（2）plan 阶段标签 `R1..R5`（P:13–14）除了与 `R-01..R-08` 相近，还与现有 review round 文件命名冲突，例如 `docs/reviews/KOS-EXECUTION-001-architecture-r2.md`（其标题为 “Round 2”）、`…-quality-r3.md`、`…-quality-r4.md`。（3）4 个 extension 命名空间对应 3 个合同 ID，映射没有登记。（4）L-01 的行状态 `cleanup-failed`（D:87）与 H-01 的运行状态 `cleanup-failed`（`ops/human-operated-evidence-gate.md:104`）同名，但语义层级不同。
- **建议：** 新增 ID/命名空间登记表（ops 或 README 索引），登记 L-01/L-02/F-01 与 `kos.*` 的映射；为 `R<n>` 阶段标签加消歧说明（Human 已接受该标签，改名需 Human 决定）；L-01 状态改名（如 `release-failed`）或显式声明与 H-01 无关。

### ARCH-16 — Minor — F-01 让阶段状态有多个 owner
- **位置：** D:290–294；AS:10、AS:193–203（Stage dependencies 表）；P:3、P:8；PP:28（“Current phase”）
- **问题：** 阶段状态同时出现在 envelope `current_phase`、Assignment 的 Stage dependencies 表、plan 文首、Decision 的 Current Status 等多处。F-01 只要求 Active Work 不复制，没有处理 `ops/agent-execution.md:24–39` 与 `templates/docs/assignments/_template.md:74–78` 中已有的阶段依赖表。
- **依据：** “每一项持久知识只有一个 Source of Truth”（`core/kos-2.0-spec.md:9`）；`core/documentation-governance.md:7`。
- **建议：** F-01 明确分工：plan 拥有阶段定义，Assignment envelope `current_phase` 拥有当前状态；采用 F-01 后，Stage dependencies 表只保留链接。

### ARCH-17 — Major — 权威分离：Approach Decision 在独立架构审阅之前就接受了架构性选择
- **位置：** PA:41–42（Product Lead 接受“L-01 / L-02 / F-01 ID 选择与 `simulator_lease` 正式 binding kind 延至 R5”）、PA:11（revalidation_triggers 没有 review 相关触发）；P:35（R1 Exit 次序是“独立 Architecture 与 Quality review 完成；Human 对 Approach Decision 与 Plan Approval 作出处置”）；AS:17（Domain Owner = Architecture & Knowledge Steward，但没有任何 Steward 立场的记录）
- **问题：** ID 体系、extensions 用法、schema binding kind 的延后，都属于架构或知识权威范畴。它们由 Product Lead 在独立审阅之前接受，与 plan 自己写的 R1 Exit 次序相反。这不构成越权（Product 有权接受路线），但架构结论目前没有任何 Architecture 权威背书。
- **依据：** Product Lead “不得替代：架构…结论”；Architecture Steward 拥有“架构边界、ADR、知识权威”（`core/kos-2.0-spec.md:24–25`；`core/permanent-roles.md:10`）。
- **建议：** 给 Approach Decision 与 Plan Decision 增加 revalidation trigger，例如 `architecture_review_findings`。本审阅的 findings 在 R2 phase doc 之前由有权 owner 处置（fix/accept/tech_debt）。若处置改变了路线，例如 ARCH-06/07/09，就用新的 Decision 取代原 Decision（S-03 supersession banner，`ops/kos-2.1-operational-maturity.md:102`）。

### ARCH-18 — Note — Human 决定的来源只能靠 Executor 转录
- **观察：** 两份 Decision 的来源是“会话决定，由 Executor（Grok Bot）按原意记录”（PA:40，PP:48）。PR #10 的开启者和合并者都是账号 `shchnk1103`（API 核对），而共享 agent box 上 `gh` 登录的也是这个账号，所以 git 来源无法区分 Human 操作与 Executor 操作。这与仓库先例一致（`docs/product-decisions/KOS-KIT-RELEASE-001-v0.9.0.md:21`），因此只列为 Note。
- **建议：** 后续 AUTH 的根 Decision 最好附一项 Human 自证的确认，例如 Human 本人的 PR review approval 或签名声明，以加强 A-01 链的根。

### ARCH-19 — Note — 归档工具链与“标准库”参考脚本不匹配；归档只有单副本
- **位置：** D:166（`tar` + `zstd`）；P:46（参考脚本用“标准库”）；D:361
- **观察：** box 上 Python 3.13.5 没有 `compression.zstd`（实测 `ModuleNotFoundError`），标准库 zstd 模块要到 Python 3.14 才有。参考脚本因此要么依赖外部 `zstd` 二进制，要么要求 Python ≥ 3.14。host 本地归档只有一份，异地备份交给 adopter（D:361）。
- **建议：** R2 phase doc 明确依赖与版本下限，或允许 `tar` + stdlib 可用的压缩格式。

### ARCH-20 — Note — Kit 设计文档中带有 adopter 触发证据
- **位置：** D:42–56（Universe Keyboard 主机数据）
- **观察：** 已标为 non-authoritative，放在设计文档里可以接受；但将来的 `ops/workspace-resources.md` 不应携带这些内容（`docs/project-adaptation.md:28`）。

---

## 对 9 个审阅焦点的逐项回答

| # | 焦点 | 结论 | 相关 findings |
|---|---|---|---|
| 1 | 与 KOS 原则和权威分离的一致性 | 基本一致：可选、opt-in，未改 core，Executor 不自我审阅（AS:107）。但架构选择在审阅前已被接受；台账 writer 与跨主机观察者的分工未定义 | ARCH-17、ARCH-11、ARCH-18 |
| 2 | 是否引入平行系统 | 台账扩展了 Assignment（好），没有全局数据库（D:346）；lease 运行态放 host 本地（合理）。但借用了 M-03 语义，与 H-01 状态同名，阶段状态有多处 owner | ARCH-04、ARCH-15、ARCH-16 |
| 3 | `extensions` 是否合适、是否兼容 minor | 语法上兼容（S:45），按 upgrade-governance 可算 minor；但违反 `project-adaptation.md:39`，未知消费者会 fail-open，“validator 不解释”一说不准确，R5 有升级双表示风险 | ARCH-06、ARCH-07 |
| 4 | close gate 与 M-02/M-03 | 与 M-02 的“同一 closeout transaction”方向一致；但 `assignment_close` 会卡死，M-03 被挪用且形成双重 gate，关闭后状态无 owner | ARCH-04、ARCH-05 |
| 5 | 预授权清理是否满足 H-01 | **目前不满足**：目标可变（不是“固定身份”），跨主机外部写入，含证据删除，工具把 AUTH 当许可，消费与审计不足。可撤销性依赖 `revoked` 状态，但本地副本可能过期 | ARCH-01、ARCH-02、ARCH-03、ARCH-12 |
| 6 | L-02 本地 lease 边界 | “不进 Git、非权威”这一边界清楚；但与 writer lease 的配合、replacement/transfer、pid/heartbeat 语义、reclaim 审计都有缺口 | ARCH-11 |
| 7 | F-01 与 A-01 | 没有新增 record 类型，这点好；但 `plan_only`/`source_change` 是未定义的新 action/exclusion；签发者表述前后冲突；phase doc 批准的记录类型未定；digest 不稳定；批准 commit 不在 main 上；单一 `authorization_action` 与多份 AUTH 冲突 | ARCH-08、ARCH-07 |
| 8 | Kit/项目边界 | Apple adapter 留在项目侧，这部分干净；但 Kit Assignment 依赖 adopter 试点和 host 清理，通用词汇有 Apple 色彩 | ARCH-09、ARCH-10、ARCH-20 |
| 9 | 编号 | 没有冲突（全仓扫描）；缺登记表；`R<n>` 与 review round 的 `-r<n>` 易混 | ARCH-15 |

---

## 放行条件（Pass with conditions，须在批准 R2 phase doc 或签发 R2 AUTH 之前满足）

| 条件 | 内容 | 映射 |
|---|---|---|
| C1 | cleanup 预授权改为签发时有界：台账快照 digest 或逐行白名单，或者有界的未来类别；target 为 Assignment 加 host 列表；远端分支删除另行授权；修正 `resource_ledger_changed` 的语义 | ARCH-01 |
| C2 | evidence-hold 删除移出预授权，或取得 Human 明确决定；增加“Gate 已满足 + retention policy 已解析”前置 | ARCH-02 |
| C3 | 工具执行前完整解析 A-01 链；定义逐次消费与 receipt 的落点（提交为记录）；解析 AUTH 前取最新默认分支 | ARCH-03 |
| C4 | 定义 `assignment_close` 的时点与 closeout 次序、24h 守卫在关闭时的处理；retained 行的残余语义不再挪用 M-03，或完整沿用 M-03 | ARCH-04 |
| C5 | 关闭后跨生命周期行的 owner 与移交机制；补 `owner`/`receiver` 字段 | ARCH-05、ARCH-13 |
| C6 | Architecture 决定 `kos.` 命名空间与“extensions 只收窄、未知即 UNKNOWN”规则；收窄约束镜像到 scope/exclusions；给出每个命名空间的 schema 计划与 R5 迁移路径 | ARCH-06 |
| C7 | R2 phase doc 如实写出现行 validator 下的行为（KOS2219/KOS2402/KOS2437/KOS2113）及对策；定义多份 AUTH 并存方式与 `plan_only` AUTH 的签发 | ARCH-07 |
| C8 | phase doc 批准 = accepted Decision，绑定可达 commit 或 blob 加 digest；被绑定文件内不放可变状态；定义 `plan_only`/`source_change` | ARCH-08 |
| C9 | Kit Assignment 以 R2（+R5 Kit 侧）为 Exit；R3/R4 移交 adopter Assignment | ARCH-09 |
| C10 | L-02 定义台账唯一 writer、lease 事件审计镜像、transfer/replacement、owner 身份（含进程启动时间）；解决 `lease` kind 的矛盾 | ARCH-11 |
| C11 | Approach/Plan Decision 增加审阅相关的 revalidation trigger，本审阅 findings 由有权 owner 逐条处置（fix/accept/`tech_debt:<ID>`） | ARCH-17 |

Minor 与 Note（ARCH-10、12–16、18–20）建议在 R2 一并处理，或按 M-03 登记处置，不作为放行前提。

---

## 明确非声明（non-claims）

- 本审阅**不构成** Accept：不接受、不修改、不取代任何 Decision（含 `PD-KOS-WORKSPACE-001-APPROACH`、`PD-KOS-WORKSPACE-001-PLAN`）。
- **不授权**合并、tag、Release、`VERSION`/CHANGELOG 变更，也不授权修改任何 adopter。
- **不签发、不消费**任何 AUTH（含 `AUTH-KOS-WORKSPACE-001-PLAN` 与任何 R2 AUTH），不批准任何 phase doc。
- 不是 Quality 结论，不产生 `Quality-reverified` 证据；未运行 `validate-kos.sh` 或 `tests/run.sh`。validator 行为结论来自源码阅读，属于 `Executor-recorded` 等级。
- 未在 GitHub 上开启、评论、批准或合并任何 PR/Issue，未创建分支，未在任何地方发布内容。本报告只保存在 box 的 `/workspace/kos-ws-001-review/REPORT.md`。
- 未审阅基线之后的 `0ff2cb2`（#11）。本报告的独立性资格最终由 Human 判定（见文首披露）。
- 未采信设计文档中执行者的自评。例如 D:17–18 的“validator 不解释”、D:315 的“validator 不变即兼容”，都已独立核对，结论见 ARCH-06/07。

## 收尾状态

- **已授权：** 本审阅没有授权任何事项。基线中已记录：Approach Decision `accepted`、plan Rev 1 `accepted`（digest `4e138a6d…8118` 已独立复算一致）；**不存在任何 Authorization 记录**；Assignment 为 `acknowledged`，`authorization_action: plan_only`。
- **待授权 / 待决：** （1）本审阅 findings 的处置（fix/accept/`tech_debt:<ID>`，由有权 owner 决定）；（2）是否接受本报告作为 required-independent 的 Architecture 结论（Human）；（3）R2 phase doc 批准及绑定其 digest 的 R2 AUTH（Human Product Lead，须在 C1–C11 满足后）；（4）悬空的 `AUTH-KOS-WORKSPACE-001-PLAN` 引用如何处理；（5）`kos.` 命名空间与 extensions 规则（Architecture 权威）；（6）版本、merge、tag、Release 均各需独立授权。
- **Blocker：** 本审阅**没有 Blocker 级 finding**。但 R2 入口目前被以下事项阻挡：条件 C1–C11 尚未满足；Assignment 自身的 Entry 也未满足（没有已批准的 phase doc，没有 AUTH，见 AS:171–172）。
