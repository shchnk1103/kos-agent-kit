# KOS-WORKSPACE-001 R1 Quality Review

- reviewer_ref：Grok Bot agent 'KOS Quality Reviewer'
- 审阅基线 SHA：`1d66d9922b6b7046b71bdf3a75556a5c3b43fd5e`（PR #10 squash，合并于 2026-09-29 22:35:32 Asia/Shanghai）
- 审阅时间：2026-09-29 22:43–22:50 Asia/Shanghai
- 审阅角色：独立 Quality Reviewer，只读；未引用或依赖执行者（iOS开发大师 / Grok Bot）与 Architecture Reviewer 的结论。
- 证据等级：Quality Reviewer 独立复现（只读）。
- 取数方式：仓库实际为 private（API `private: true`），公共 raw / codeload 地址 404；改用 box 上已登录 `gh` 的只读 GET（tarball/<sha>、contents、commits、pulls、check-runs）。无 git clone、无写操作；临时目录 `/workspace/kos-review-1d66d99` 已删除。

## 结论：Bounded Pass with conditions

记录链完整可核验：Plan Approval 绑定的 Rev 1 sha256 实测相符，plan Rev 2 确属 editorial，validator 与 `tests/run.sh` 可复现且与 PR 描述一致。但有两个 High 级缺口影响 R2 能否按验收落地：台账漂移无对账机制（RES-2 在基线上已漂移）；验证矩阵若干行的执行者不在 R2 交付物与授权范围内。另有多项 Medium（字段定义精度、cleanup 安全边界、fast path 判定）。

条件（须在 R2 phase doc 获 Human 批准前处置为 fix / accept / tech_debt:<ID>）：
1. Q-01：加入 reconcile 机制并修正 RES-2 台账状态。
2. Q-02：验证矩阵每一行都有 R2 范围内的执行者，或把相应行明确移出 R2 Exit。
3. Q-03 / Q-04：为设计文件（Approach Decision 对象）补 digest 绑定与修订记录，并说明 editorial 规则以哪份文件为准。
4. Q-05 至 Q-13：写入 R2 phase doc 作为明确实现规格，或逐条处置。

## 已核验事实

### 1. 被绑定文件与 sha256（实测）
被 `PD-KOS-WORKSPACE-001-PLAN` 绑定的是 `docs/design/kos-workspace-001-plan.md`（plan-approval.md:16、:54），不是 design 文件。

| 文件 | commit | sha256 | 字节 |
|---|---|---|---|
| plan.md | 320cbadffc2721832e110444ced8b8811a053be1 | 4e138a6d0a8f2c7f6e66b382adf1f977aab06e5e900211d979c64ad4608e8118 | 7075 |
| plan.md | 1d66d9922b6b7046b71bdf3a75556a5c3b43fd5e | 20c3576695b4bba51de005bd5ae231ae669329ddccab380980755793f284faa9 | 7790 |
| （参考）resource-ledger-lease-planning.md | 320cbad | 0896614956e1ece1f3cc68df92a2e18b8e141e629897a37bced80af72c0d44c2 | 24111 |
| （参考）同上 | 1d66d99 | 58bdb866ff1d7185348cbcfdfe2866001a9b275492028371e65ffa473286b067 | 24356 |

- 两个 plan 哈希与 plan-approval.md:57、:63 及 Assignment `approved_plan_sha256` 一致。
- `76a93d6` 与 `1d66d99` 上四个文件 sha256 完全相同。
- 时间线（Asia/Shanghai）：`320cbad` 22:22:38，早于 Human 22:27 决定；`76a93d6` 22:34:02；squash merge 22:35:32。

### 2. Editorial 判定
- plan Rev 1 到 Rev 2：确属 editorial。只改了文首 3–8 行（status、Assignment / Decision 状态、链接、Current revision）、Revision log 中 Rev 1 的 Approval ref（pending 改为 accepted + 哈希）、新增 Rev 2 行。各阶段 Goal / Deliverables / Entry / Exit / Verification / Environment / Resources / Reviewer 与 Authority rule 逐字未变。PA:61–65 对 editorial 修订的处理写得清楚且被遵守；缺口见 Q-04。
- design 文件（同一 commit 修改，无 Revision log）：不能全算 editorial。3–7 行状态与链接属 editorial；但 “Stop and next decision” 从 “R2 实施、版本、merge、tag 与 Release 各需独立授权” 改为 “R2 实施、版本、tag 与 Release 各需独立授权”（design:368）。删掉 merge 触及授权边界，按 F-01 自身规则（design:281–282 “无法判定时按 substantive”）应视为 substantive，见 Q-03。

### 3. validator 与 tests 实测（1d66d99 tarball）
| 命令 | 结果 |
|---|---|
| `bash scripts/validate-kos.sh .`（Kit 根） | exit 1；8 行 FAIL（缺 AGENTS.md、docs/KNOWLEDGE_INDEX.md、docs/READING_MAPS.md、docs/ACTIVE_WORK.md、docs/VIRTUAL_ENGINEERING_TEAM.md、docs/DOCUMENTATION_GOVERNANCE.md、docs/kos/UPGRADE_STATUS.md、.kos/project.yaml or .kos/project.json），1 行 PASS（docs/assignments）。原因是 Kit 仓库不是 adopter 根。 |
| scratch 基线：cp -r templates，`KOS_AS_OF=2026-09-29T22:45:00+08:00 bash scripts/validate-kos.sh <scratch>` | exit 1；来自模板本身：H-01 占位 `ValueError: run table Run ID must be resolved non-empty text` 与 `WARNING KOS2006`。 |
| 同上，加入 Assignment 和两份 Decision（放 docs/decisions/，因模板 profile 的 record_roots 不含 docs/product-decisions） | exit 1；相对基线只多两行：`WARNING KOS2219 …KOS-WORKSPACE-001.md`（machine-readable 必填状态含 UNKNOWN）与 `WARNING KOS2402 … 引用不存在: AUTH-KOS-WORKSPACE-001-PLAN`。两份 Decision 无 diagnostics。 |
| `python3 scripts/kos_validate.py <scratch> --as-of … --format json` | structural_result: pass；3 条 diagnostics（KOS2006、KOS2219、KOS2402），均为 warning。 |
| 设计里的示例 AUTH JSON 放入 scratch docs/authorizations/ | JSON 合法；除模板自带 KOS2006 外无 diagnostics。 |
| `bash tests/run.sh` | exit 0；`PASS  H-01 structure, cross-binding, digest, state invariants and optional-absence fixtures`；`Ran 72 tests in 3.278s`，OK。 |
| 5 个目标文件行尾空白与相对链接 | 无行尾空白、无断链。`git diff --check` 需 git 历史未执行，做了等价扫描。 |

对照：5 个目标文件内没有记录 validator / tests 输出（Q-15）。PR #10 正文记录的 `validate-kos.sh .` exit 1、scratch 只出现 KOS2219 / KOS2402、tests 72 OK，三项全部复现一致。Hosted CI：仓库 workflows total_count = 0，Actions runs 为 0；1d66d99 上 check-runs = 0、combined status pending 且 0 个 status；PR head 76a93d6 只有 GitGuardian Security Checks 一个 check（success，22:34:37）。validator 与 tests 从未在 hosted CI 上运行；Assignment 所写 “CI 绿后 squash-merge” 实际只对应一次 GitGuardian 扫描。

### 4. RES-2 实际状态
- `GET branches/docs%2Fkos-workspace-001-design` 与 `git/ref/heads/docs/kos-workspace-001-design` 均 404，分支只剩 main。
- PR #10 issue events：merged 22:35:32，head_ref_deleted 22:35:36（actor shchnk1103）。仓库 `delete_branch_on_merge: false`，删除为显式操作。
- 1d66d99 上 Assignment envelope（AS:41–52）与 Markdown 台账（AS:167）仍记 RES-2 `state: live`、`release_trigger: assignment_close`。台账已漂移，且删除时点不符合其登记的 release trigger。
- RES-1：`/workspace/kw001/kos-agent-kit` 存在，realpath 与登记一致，live 属实；但 `host: "agent-box"` 不是实际 hostname（实测 `grok-bot-vm-405893368`）。

## Findings（行号基于 1d66d99）
D = docs/design/kos-workspace-001-resource-ledger-lease-planning.md，P = docs/design/kos-workspace-001-plan.md，PA = docs/product-decisions/KOS-WORKSPACE-001-plan-approval.md，AP = docs/product-decisions/KOS-WORKSPACE-001-approach.md，AS = docs/assignments/KOS-WORKSPACE-001.md。

| 编号 | 严重度 | 文件:行 | 问题 | 建议 |
|---|---|---|---|---|
| Q-01 | High | AS:41–52、AS:167；D:91–94、D:96–105、D:356 | 台账无对账机制。RES-2 已于 22:35:36 删除，基线仍记 live。设计只在 closeout 要求“重新观察”（D:356），“自然消失并核实”（D:91）无证据形式；无 handoff / phase_exit / merge 时的 reconcile，无“观测缺失”中间状态，也未要求 `gh pr merge --delete-branch` 这类台账外删除回写台账。lease TTL 只作用于 L-02 lease，管不到台账行。漂移要到关闭时才被发现，期间 Handoff Snapshot 一直报错误的 live 计数。 | 1. 定义 reconcile：handoff、phase_exit、merge 后、生成 Snapshot 前必须逐行观察并输出确定性报告。2. 增加 `observed_absent`（或要求 released 行附 released_by / observed_at / 证据），禁止无证据从 live 直接变 released。3. 对台账资源的删除只能走 ledger 流程，或事后 24h 内回写。4. 验证矩阵加“台账外删除，reconcile 报告漂移”。5. 按实际更新 AS 中 RES-2（需另行授权的 docs 修改）。 |
| Q-02 | High | D:299–304、D:322–336、D:338；P:46、P:48 | R2 Exit 要求验证矩阵每行都有 fixture/test 并通过，但 V-L01-1/2（阻止 closed）、V-L02-4（阻止 ready）、V-F01-1/2（advisory 报告或判 UNKNOWN）需要 closeout gate / ready 检查器或 validator advisory；D:304 明确 validator advisory 属 R5、不在本 minor 默认范围，R2 Exit 又要求不改 validator 默认行为。R2 Exit 要么达不到，要么逼着越范围实现。 | R2 phase doc 为每个 V 行指定执行者（kos-cleanup / kos-sim / 新的 opt-in 检查脚本，不改 validator 默认行为），或把相应行明确移到 R5 并改写 R2 Exit。V-MIG-1 的“按上表处置”需写出输入组合与期望。 |
| Q-03 | Medium | D:3–7、D:366–368；AP:15、AP:50 | AP 的 scope 只以路径引用设计文件，无 commit / digest 绑定。设计文件在 Human 22:27 接受后于 76a93d6（22:34）被修改，sha256 从 0896…44c2 变为 58bd…b067，无修订记录；其中删除 merge 触及授权边界。实际影响有限，因 P:53、AP:102、AP:112、AS:146 仍要求 merge 单独授权。 | AP 补接受时的 design commit 320cbad 与 sha256；设计文件加 Revision log / History；恢复 merge，或按 substantive 记录并请 Human 确认。 |
| Q-04 | Medium | PA:61–65；P:9、P:94–99；D:281–282 | PA 说“按 plan 的 revision 规则”，但 plan 里没有规则文本，只有 Revision log 表；规则在 D:281–282（proposed 的 F-01），而 P:9 声明本文件不因此获得权威。editorial 由谁判定、谁复核也未写；本次 Rev 2 是执行者在记录 Decision 的同一 commit 自行判定的（本审阅独立核对后确认属 editorial）。 | 在 plan 或 PA 中直接写出（或引用并固定）editorial / substantive 判定规则；editorial 修订须附相对已批准 digest 的 diff，并由独立 reviewer 或 Human 事后确认。 |
| Q-05 | Medium | D:85、D:100–101、D:110、D:176 | retention_class 语法不完整：keep 要求“同时有 owner 与 review_by”、closeout 要求 retained 行有 owner，但两种语法都没有 owner 参数；`evidence-hold(until=<… or event>)` 的 event 词汇未定义，M-03 的“到期 / 复核日”无法判定；D:176 `keep(reason, review_by)` 与 D:85 `keep(reason=…, review_by=…)` 不一致；envelope JSON 里用字符串 mini-grammar 还是对象未说明。 | 改为结构化对象：`{"class":"keep","owner":…,"reason":…,"review_by":ISO-8601}` / `{"class":"evidence-hold","owner":…,"until":ISO-8601 或 {"event":<枚举>}}`，给出 event 枚举与 JSON 示例。 |
| Q-06 | Medium | D:37、D:70、D:76–89、D:176；AS:27 | 台账字段表无必填性与类型（只有 evidence_refs、archive_ref / transfer_ref 标可选）；设计里无台账行 JSON 示例；kind 枚举无 lease，与 D:37“lease 本身是被台账登记的资源”矛盾，按 D:79 会判 UNKNOWN；receiver 在 D:89 被引用却未定义；version 设计写 "1.0"，AS 写 "1.0-proposed"，版本规则未定义。 | 补“字段 / 类型 / 必填（按 kind、state 条件）/ 示例”表与合法 rows JSON 示例（R2 可落成 JSON Schema，放 extensions 约定）；决定 lease 是否入 kind；定义 receiver 与 version 取值。 |
| Q-07 | Medium | D:91–94、D:160 | 状态机不完整：retained 无出边（evidence-hold 到期或 keep 复核后怎么办）；“排除项命中则 cleanup-failed 或保持 live”二选一条件未写；24h / 进程占用守卫跳过后的状态未写。 | 给出完整状态转移表（含 retained 到 released / cleanup-failed / 续期），写明每类守卫命中后的确定状态。 |
| Q-08 | Medium | D:241–250；D:328–330 | lease 字段只有文字，无类型与 JSON 示例；ttl_seconds、heartbeat_at、expires_at 关系与心跳间隔未写；回收只凭“pid 已不存在”，未处理 PID 复用；shared-read 与 exclusive 的共存 / 冲突规则未定义；reclaim 记录位置与格式未定义；V-L02 缺 shared-read、非 owner 续约、PID 复用测试行。 | 给出 lease JSON Schema 与示例；规定 expires_at = heartbeat_at + ttl_seconds；owner 增加 pid_start_time / boot_id；定义 mode 兼容矩阵与 reclaim 记录路径；补 V 行。 |
| Q-09 | Medium | D:210、D:219–227 | Environment reservation 字段只覆盖 simulator，L-02 的 device、port 无预约字段；“需要 simulator 时为 UNKNOWN 则阻止 ready”中“需要 simulator”无判定字段；按 sim_policy 的必填性只写了 base_env_id，designated-exclusive 下 resolved_udid、lease_ref 是否必填未写。 | 改为通用 `reservations[]`（按 kind 定义字段）并加 `needs: [simulator|device|port]`；给出按 policy 的必填矩阵。 |
| Q-10 | Medium | D:135–144、D:157、D:159 | 正文称“六项固定 exclusions”，示例列 8 项；推测 merge / release 不算，但未写明，adopter 可能据此删任意项。symlink 逃逸、虚拟挂载、24h 写入、打开文件、keep 行、其他任务只写在工具规则或正文里，不在 AUTH exclusions 中，换工具执行时 AUTH 本身不约束这些边界。 | 明确列出六项固定项名；把 symlink_or_root_escape、virtual_or_foreign_mount、recent_write_24h、open_files、keep_row、other_task 加入固定 exclusions。 |
| Q-11 | Medium | D:86、D:127、D:158–159；AS:13 | AUTH 生命周期冲突：AUTH 在 ready 签发、“关闭 cleanup 后” consumed，但 phase_exit / handoff 触发的清理发生在关闭前，单次 consumption 如何覆盖多次执行未写；resource_ledger_changed 是 revalidation trigger，而执行中台账持续新增行，每登记一个资源预授权就失效一次。 | 定义多次执行语义（按 run 记录 consumption，或按 phase 各签一份 AUTH）；trigger 收窄为“已授权行的 retention / locator 改变”，新增行不触发。 |
| Q-12 | Medium | D:195–199、D:322–327 | kos-cleanup 守卫缺实现级定义：虚拟挂载无检测方法；24h 写入未说 mtime / ctime、是否递归；递归删除对目标内部 symlink 的处理与 TOCTOU 未写；远端分支“安全删除”无对应命令（`git push --delete` 无安全模式）；squash-merge 后分支永不是 ancestor，只能靠归档 tag；ignored 文件不出现在 `git status --porcelain` 却随 worktree 被删；lsof 不可用或权限不足时是否 fail-closed 未写。验证矩阵缺虚拟挂载、无有效 AUTH 却 --apply、orphan 只报告不删、force 参数等行。 | R2 phase doc 把每个守卫写成可测判定（如 st_dev / statfs fstype allowlist，递归取 max(mtime, ctime)，删除不跟随 symlink 且先 re-stat，远端删除前核对 PR merged 或 tree 等价，检测 --ignored，工具不可用时 fail-closed），并补 V 行。 |
| Q-13 | Medium | D:284–288；AP:64 | fast path 门槛不可判定且有滥用空间：“根因清楚”无证据标准与认定人；“docs-only”未按路径定义，Kit 里 core/、ops/ 合同、schemas 旁的文档都算 docs，修改治理规则的工作也能走 fast path；是否仍需 L-01 台账未写；执行中发现需多阶段时的退出未写。已有缓解：inline plan 仍需 Human Product Lead 批准。 | 用路径 allowlist 定义 docs-only，排除 authority-bearing 文档（core/、ops/ 合同、schemas/、templates/ 记录模板、AUTH / Decision）；Decision 中逐项勾选资格；出现第二阶段或环境需求即转完整路径并写一条 substantive revision。 |
| Q-14 | Medium | P:35–36、P:62、P:75 | 若干 Entry/Exit 不可测：R1 Exit 只写“review 完成”，无 Pass 门槛，也无 review 记录路径；R1 Verification 要求在 <root> 跑 validate-kos.sh，但在 Kit 根上必然 exit 1，期望结果未写；R3“lease 无冲突或冲突被正确拒绝”在从未冲突时空洞通过；R4“revision 分类无争议”是主观判断。 | R1 Exit 改为“两份独立 review 记录结论为 Pass 或 Bounded Pass 且条件已处置”，写明路径（如 docs/reviews/）；Verification 改为明确的 scratch-root 方法与期望 diagnostics 集合；R3 加一次故意冲突测试；R4 改为“每个 revision 都有分类且 reviewer 确认”。 |
| Q-15 | Medium | P:36；AS:94、AS:187、AS:209 | R1 要求如实记录输出，但仓库文件无任何 validator / tests 输出，只在 PR #10 正文。“CI 绿后 squash-merge”：仓库无 workflow，Actions runs 为 0，1d66d99 无 check，唯一 check 是 76a93d6 上的 GitGuardian。 | 在 AS History 或 evidence 文件记录命令、KOS_AS_OF、输出摘要与证据等级（Executor-recorded）；把“CI 绿”改为如实表述；R2 可考虑增加 hosted `tests/run.sh`（需另行授权）。 |
| Q-16 | Low | AS:32–33、AS:166–167；D:80–81 | RES-1 `host: "agent-box"` 与实际 hostname `grok-bot-vm-405893368` 不符，机器无法核对；Markdown mirror baseline 写短 SHA 37e8f11，envelope 写全长，非逐字 mirror。 | host 用可核验值；mirror 与 envelope 逐字一致，或声明允许的显示差异。 |
| Q-17 | Low | AS:15 | authorization_refs 指向未签发的 AUTH-KOS-WORKSPACE-001-PLAN，validator 持续报 KOS2402；文档已诚实说明（AS:181–184）。 | 留空待签发后填，或作为已知 advisory 记录。 |
| Q-18 | Info | PA:11；AS:13；D:127 | plan_revision_substantive、resource_ledger_changed、simulator_lease_lost_or_expired 等 trigger 字符串无统一词汇定义；schema 允许任意字符串，不影响结构校验。 | R2 在 ops 合同中列 trigger 词汇表。 |
| Q-19 | Info | — | 任务说明称仓库公共，实际 private，公共 raw / codeload 404；本审阅用已登录 gh 只读读取。若 Human 希望第三方独立复核需知悉。 | handoff 注明复核所需访问方式。 |

## 覆盖矩阵：kos-cleanup 七类边界
| 边界 | 状态 | 依据 | 缺口 |
|---|---|---|---|
| 脏 worktree | 部分覆盖 | D:195（porcelain + untracked=all 为空、非主 worktree、未 locked、不用 --force）；D:136；V-L01-3（D:324） | ignored 文件不在检查内却随 worktree 被删，可能带走 ignored 目录里的证据 |
| 未合并分支 | 部分覆盖 | D:196（须 ancestor，否则须已推送归档 tag 并安全删除）；D:137；V-L01-3 | 远端无“安全删除”命令；squash-merge 后必非 ancestor；未要求先 fetch；台账外删除（RES-2）不在工具视野（Q-01） |
| symlink 逃逸 | 部分覆盖 | D:81（登记时解析 realpath，目标变化使行失效）；D:197（realpath 须在 task root / provider 根内）；V-L01-3 | 目标内部 symlink / hardlink 递归删除处理、检查到删除的 TOCTOU、provider 根扩大允许范围 |
| 24h 内写入 | 部分覆盖 | D:198；V-L01-4（D:325） | 时间戳种类、是否递归、时钟来源未定义；跳过后状态与对 closeout 的影响未定义（Q-07） |
| 进程占用 | 部分覆盖 | D:199（含调用者自身及 cwd，须从目标外运行）；trigger #5（D:54）；V-L01-4 | 检测工具不可用或无权限时未要求 fail-closed；mmap、其他用户进程、simulator 守护进程是否计入未写 |
| 虚拟挂载（CoreDevice / DeviceFS） | 部分覆盖 | D:53（trigger #4）；D:194（只处理台账行）；D:197（拒绝虚拟挂载）；D:345 | 无检测方法（挂载边界、fstype allowlist）；验证矩阵无对应 V 行 |
| 归档校验失败 | 覆盖 | D:164–177（tar+zstd、逐文件 SHA-256、完整解包后校验、全部通过才删、追加式更新指针）；D:139；V-L01-5（D:326） | 小缺口：失败后行状态、残留半成品归档与校验目录的清理未写 |

## 边界声明
全程只读：未写实现代码；未创建、修改或删除任何 GitHub 内容（未开 PR、未评论、未建 issue / 分支、未合并、未 push）；无 git clone、无 git 操作；未 Accept 任何 Decision，未消费任何 AUTH；未触碰 RES-1 目录 `/workspace/kw001/kos-agent-kit`（只做只读 ls / realpath）。tarball 解压与测试仅在 `/workspace/kos-review-1d66d99`，已删除。

## 收尾
已授权：本次只读 Quality Review（读取文件与元数据，临时目录内复现 validator 与 tests/run.sh，结束后删除），已完成。

待授权（需 Human Product Lead 决定）：
1. Q-01 至 Q-19 逐项处置（fix / accept / tech_debt:<ID>），其中 Q-01、Q-02 是本结论的必要条件。
2. 一个 docs 修正 PR：更新 RES-2 台账状态、AP 补 design digest、设计文件补修订记录并处理被删的 merge、仓库内记录 R1 验证输出。需单独授权。
3. R2 phase doc：吸收 Q-02、Q-05 至 Q-13 的规格澄清，获 Human 批准并配一份绑定其 digest 的 AUTH。
4. 是否为本仓库引入 hosted CI（运行 tests/run.sh）。

Blocker：对 R1 本身无 Blocker（Bounded Pass）。对 R2：若不处理 Q-02，R2 Exit 在现有范围内达不到，会成为 R2 的 Blocker。
