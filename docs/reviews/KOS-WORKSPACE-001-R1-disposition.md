# KOS-WORKSPACE-001 R1 finding / 条件处置记录

> **状态：定稿。** 本表由 Executor（Grok Bot）起草，Human Product Owner DoubleShy0N（Product Lead）于
> `2026-09-30 09:10 Asia/Shanghai` 明示确认「12 项全部按你的建议定，开 R1 修订 docs PR，绿了就合并，然后交两个
> bot 复核」，逐字记录于 [`PD-KOS-WORKSPACE-001-R1-HD`](../product-decisions/KOS-WORKSPACE-001-R1-human-decisions.md)。
> 所有 `needs-Human-decision` 行已按该决定定案为 `fix`。本轮**没有** `accept` 与 `tech_debt` 处置（HD-12）。
>
> 本文件是 Markdown 处置记录，不是 `kos-record` review envelope：schema 的 finding `severity` 只接受
> `P0..P3`，两份报告的刻度（Architecture：Blocker/Major/Minor/Note；Quality：High/Medium/Low/Info）到 P 级的
> 映射按 HD-12 延后，由 reviewer 在写机器 envelope 时给出。每个 `fix` 的 fix commit 为本 R1 修订 PR 的 squash
> commit（merge 后记入 Assignment History），re-review 为同一 lane 的 R1 round 2。
> 两份 review 正文未作任何修改。

## 0. 输入与约定

| 项 | 值 |
|---|---|
| Architecture review | [`KOS-WORKSPACE-001-R1-architecture-review.md`](KOS-WORKSPACE-001-R1-architecture-review.md)（sha256 `cbecae1e1967bcd6beb7b60fb9d2e4c18f831ccdd6f044ceca429e25297e7daf`）；Pass with conditions；ARCH-01..20；C1–C11 |
| Quality review | [`KOS-WORKSPACE-001-R1-quality-review.md`](KOS-WORKSPACE-001-R1-quality-review.md)（sha256 `0de03ac7961f507bbff445a2a3cf21b0082293398e767a3d7ba9d4afb478ab32`）；Bounded Pass with conditions；Q-01..19；条件 1–4（下文记 QC1–QC4） |
| 被审基线 | `1d66d9922b6b7046b71bdf3a75556a5c3b43fd5e` |
| 修订起点 | `main` `27ab55225c1026f79602a1e059219702871e79ee` |
| Human 决定 | [`PD-KOS-WORKSPACE-001-R1-HD`](../product-decisions/KOS-WORKSPACE-001-R1-human-decisions.md)（2026-09-30 09:10 Asia/Shanghai） |

- **缩写：** Design = [`docs/design/kos-workspace-001-resource-ledger-lease-planning.md`](../design/kos-workspace-001-resource-ledger-lease-planning.md)（Rev 3）；
  Plan = [`docs/design/kos-workspace-001-plan.md`](../design/kos-workspace-001-plan.md)（Rev 3）；
  PD-APPROACH / PD-PLAN = 原 Decision（已 `superseded`）；PD-APPROACH-2 / PD-PLAN-REV3 = 取代者（`proposed`）；
  PD-HD = `PD-KOS-WORKSPACE-001-R1-HD`；AUTH = `AUTH-KOS-WORKSPACE-001-PLAN`；Assignment = `docs/assignments/KOS-WORKSPACE-001.md`；
  Evidence = [`docs/evidence/KOS-WORKSPACE-001-R1-revision-verification.md`](../evidence/KOS-WORKSPACE-001-R1-revision-verification.md)。
  注意：Architecture 报告中 `PA`=Approach、`PP`=Plan Approval；Quality 报告中 `PA`=Plan Approval、`AP`=Approach。
- **落点：** `R1-rev` = 本 R1 修订（已落实）；`carried → R2` = 写入 R2 phase doc 的实现规格要求（本轮未实现，
  见 §6）；`carried → R5` = 证据驱动收紧阶段。
- **严重度：** 按报告原文，不做映射。

## 1. 主题分组

| 主题 | Architecture | Quality | 核心问题 | 本轮落点 |
|---|---|---|---|---|
| T1 授权 / digest 绑定与可达性 | ARCH-08、ARCH-07(3)、ARCH-17、C8、C11 | Q-03、Q-04、Q-15、Q-17、QC3 | Rev 1 批准对象不在 main；Approach 只按路径绑定；状态头打碎 digest；悬空 AUTH；“CI 绿”表述 | R1-rev |
| T2 cleanup AUTH 范围与消费 | ARCH-01、02、03、12、C1–C3 | Q-10、Q-11、Q-12 | 签发后可变、跨主机、远端写；evidence-hold 预授权；AUTH 当执行许可；多次执行 vs 单次消费；exclusions 计数 | R1-rev（语义）+ carried → R2（工具守卫） |
| T3 台账对账、release trigger 与 closeout gate | ARCH-04、05、13、14、C4、C5 | Q-01、05、06、07、16、QC1 | 无 reconcile；close 互锁；24h 守卫；M-03 挪用；owner/receiver；状态机；retention 语法 | R1-rev |
| T4 extensions 命名空间与 validator 行为 | ARCH-06、07、C6、C7 | Q-06、Q-17、Q-18 | `kos.*` 与 `project-adaptation.md` 冲突；fail-open；validator 实际行为；多 AUTH | R1-rev + carried → R2 / R5 |
| T5 L-02 lease 与 environment reservation | ARCH-11、10、C10 | Q-08、Q-09 | 单写者、transfer、pid 复用、审计、`lease` kind；reservation 只覆盖 simulator | R1-rev（决定）+ carried → R2（字段） |
| T6 验证矩阵归属与可测 Entry/Exit | ARCH-07、ARCH-19 | Q-02、Q-14、QC2 | V 行无执行者；Exit 不可测 | R1-rev + carried → R2 |
| T7 规划生命周期 | ARCH-08、15、16 | Q-04、Q-13、Q-18 | `plan_only` 未定义；editorial 规则；fast path；状态 owner；`R<n>` 标签 | R1-rev |
| T8 Kit / adopter 边界 | ARCH-09、10、20、C9 | Q-09（部分） | Exit 依赖 adopter 试点；Apple 化词汇 | R1-rev |
| T9 review 独立性 vs 提前接受 | ARCH-17、18、C11 | Q-03、Q-19 | 审阅前接受；Human 决定来源；共享账号；design 接受后被改 | R1-rev + Human（HD-1、HD-6） |

## 2. Human 决定（HD）——已定案

全部按 Executor 建议定案（PD-HD，2026-09-30 09:10 Asia/Shanghai）。

| HD | 决定（已定） | 来源 finding | 落点 |
|---|---|---|---|
| HD-1 | **Decided（PD-HD）：** 取代两份 accepted Decision；旧记录 `superseded` + S-03 banner + 前向链接；新 Decision 增加 review 相关 revalidation trigger | ARCH-17、C11；Q-03 | PD-APPROACH、PD-PLAN（superseded）；PD-APPROACH-2、PD-PLAN-REV3（proposed） |
| HD-2 | **Decided（PD-HD）：** 为 Kit 可选合同保留 `kos.*`；extensions 只收窄、未知即 `UNKNOWN`；授权修改 `docs/project-adaptation.md` | ARCH-06、C6 | `docs/project-adaptation.md`；Design “extensions 命名空间与 fail-closed 规则” |
| HD-3 | **Decided（PD-HD）：** 恢复 merge；Rev 2 删除 merge 记为 substantive | Q-03 | Design “Stop and next decision”、Revision log |
| HD-4 | **Decided（PD-HD）：** evidence-hold 原件不纳入任何预授权删除 | ARCH-02、C2 | Design `cleanup_task_resources`、“证据归档规则” |
| HD-5 | **Decided（PD-HD）：** Exit = R2 + R5 Kit 侧；R3/R4 移交未来的 Universe Keyboard Assignment（仅记录交接） | ARCH-09、C9；Q-14 | Plan Rev 3；Assignment Gates / responsibilities |
| HD-6 | **Decided（PD-HD）：** 两份 R1 报告满足 required-independent；根 Decision 以 Human 明示会话确认的逐字记录为确认机制 | ARCH-18；Q-19；报告文首披露 | PD-HD；Design F-01；Assignment Authority |
| HD-7 | **Decided（PD-HD）：** 方案 A + C（§5） | ARCH-08、C8 | `docs/design/kos-workspace-001-plan-rev1.md`；PD-PLAN Binding addendum；Design F-01 |
| HD-8 | **Decided（PD-HD）：** 签发真实 `plan_only` AUTH，`issuer_role` 逐字等于 `product_approver` | Q-17、ARCH-07(3) | AUTH；Assignment `authorization_refs` |
| HD-9 | **Decided（PD-HD）：** 保留 `R1..R5`，加消歧说明 | ARCH-15 | Design “ID selection”；Plan “Phase labels” |
| HD-10 | **Decided（PD-HD）：** 引入 hosted CI 运行 `bash tests/run.sh` | Q-15 | `.github/workflows/tests.yml` |
| HD-11 | **Decided（PD-HD）：** 授权本 R1 修订 docs PR（含 RES-2 更正）及绿后 squash-merge | Q-01 建议 5 | 本 PR |
| HD-12 | **Decided（PD-HD）：** 本轮无 `accept`；accept 的 risk owner 与严重度 → P0–P3 映射延后 | M-03 / R-06 | 本记录文首 |

## 3. Architecture findings（ARCH-01..ARCH-20）

| ID | 严重度 | 摘要 | 处置 | R1-rev 已落实（文件 / 节） | carried-forward | 交叉引用 |
|---|---|---|---|---|---|---|
| ARCH-01 | Major | cleanup 预授权绑定可变台账，跨主机，含远端删除 | fix | Design `cleanup_task_resources`：快照 digest + `res_id` 白名单、有界未来类别、`target` = Assignment ID + host 列表、`remote_branch_delete` 拆出、`resource_ledger_changed` 重定义 | → R2：台账规范化 digest 算法 | Q-10、Q-11、Q-12、C1 |
| ARCH-02 | Major | 预授权含 evidence-hold 原件删除 | fix（HD-4） | Design：scope 只含 ephemeral；exclusion `evidence_hold_original`；“证据归档规则”增加独立 AUTH、Gate passed/closed、retention policy 前置 | — | Q-05、Q-07、C2 |
| ARCH-03 | Major | AUTH 当执行许可；多次执行 vs 单次 consumed；无逐次审计 | fix | Design：`--apply` 前完整 A-01 链 + 取默认分支 HEAD + 记录触发者；receipt 消费模型与落点 | → R2：`kos-cleanup` 实现 | Q-11、Q-12、Q-01、C3 |
| ARCH-04 | Major | close gate 与 `assignment_close` 互锁；24h 守卫；M-03 挪用 | fix | Design “Closeout 次序与 hard gate”：`assignment_close` = closeout 开始；次序；24h 豁免规则；合规 retained 不是残余；完整 M-03 词表 | — | Q-07、Q-05、Q-01、C4 |
| ARCH-05 | Major | 关闭后 retained 行与项目级归档无 owner | fix | Design：`owner`、`receiver` 字段；“关闭后的 owner 与移交”；已关闭 Assignment 只追加 History 并说明 M-02 | — | Q-05、Q-06、ARCH-13、C5 |
| ARCH-06 | Major | `kos.*` 违反 `project-adaptation.md`；fail-open；无 schema；版本不一 | fix（HD-2） | `docs/project-adaptation.md`；Design 命名空间规则（只收窄、镜像 scope/exclusions、未知即 `UNKNOWN`、version 规则、命名空间登记） | → R2：每命名空间 JSON Schema + evaluator；→ R5：正式字段双读 / 弃用迁移 | Q-06、Q-18、ARCH-07、C6 |
| ARCH-07 | Major | “不改 validator 也兼容”不实（KOS2219/2437/2402/2113） | fix | Design：更正 Boundary 与 Compatibility 表述；“现行 validator 行为”表；`null` + 状态字段；多 AUTH 并存约定；AUTH 签发（HD-8） | → R2：phase doc 复述并扩充行为表；台账大小策略 | Q-17、Q-02、C7 |
| ARCH-08 | Major | `plan_only`/`source_change` 未定义；签发者冲突；phase doc 批准记录；digest 稳定性；`320cbad` 不可达 | fix（HD-7） | Design F-01“词汇”“绑定与可达性”；删除“或随 Plan Approval”；phase doc 批准 = accepted Decision；去除 Design/Plan 状态头；Rev 1 原字节落库；PD-PLAN Binding addendum | — | Q-03、Q-04、Q-14、ARCH-16、C8 |
| ARCH-09 | Major | Kit Exit 依赖 adopter 试点与 host 清理 | fix（HD-5） | Plan Rev 3 R3/R4 移出并给 adopter 建议；Assignment Exit、`environment_executor`、Authority separation | — | Q-14、ARCH-10、ARCH-20、C9 |
| ARCH-10 | Minor | 通用词汇 Apple 化；`kind` 无扩展点 | fix | Design：`env_policy`、`resource_id`、`env_clone`、`environment_lease`、Profile 登记的 adopter kind、Apple 示例移入附录 A | → R2：ops 合同全文中性词汇 | Q-09、ARCH-09 |
| ARCH-11 | Major | L-02 单写者、replacement、pid、审计、`lease` kind | fix | Design：唯一 writer；owner 身份（含 `pid_start_time` / `boot_id`）；transfer；事件审计镜像；`kind: lease` | → R2：lease 字段 / JSON Schema | Q-08、Q-06、C10 |
| ARCH-12 | Minor | “六项” exclusions 与 8 项不符 | fix | Design：18 个固定下限 token 明列于示例 `exclusions`，含 `keep_row`、`other_task` 与 L-02 两项 | — | Q-10 |
| ARCH-13 | Minor | owner/receiver 缺失；Markdown 台账无 mirror 校验 | fix | Design：字段表补 `owner`、`receiver`；Markdown 为派生视图与允许差异；Assignment 表逐字 mirror 并声明省略列 | → R2：一致性 evaluator | Q-06、Q-16、ARCH-05 |
| ARCH-14 | Note | RES-2 漂移 | fix（HD-11） | Assignment：RES-2 → `released`（附 release_evidence）；补登记 RES-3/RES-4；History reconcile 条目 | — | Q-01、Q-16 |
| ARCH-15 | Minor | 无登记表；`R<n>` 易混；映射未登记；`cleanup-failed` 同名 | fix（HD-9） | Design/Plan 消歧说明；L-01 状态改名 `release-failed`；命名空间 → 合同映射表 | → R2：全 Kit 的 ID / 命名空间登记表 | Q-18 |
| ARCH-16 | Minor | 阶段状态多 owner | fix | Design F-01“状态归属”；Plan / Design 去除状态头；Assignment Stage dependencies 标注为派生视图；Decision Current Status 不复述阶段 | — | ARCH-08、Q-14 |
| ARCH-17 | Major | Approach 在独立审阅前接受架构选择 | fix（HD-1） | PD-APPROACH / PD-PLAN `superseded` + S-03；PD-APPROACH-2 / PD-PLAN-REV3（proposed）含 review trigger；本表逐条处置；Domain Owner 立场以 round 2 结论与 Human 接受记录 | — | Q-03、Q-04、C11 |
| ARCH-18 | Note | Human 决定来源只能靠 Executor 转录；共享账号 | fix（HD-6） | PD-HD 逐字引用 Human 确认；Design F-01“根 Decision 的 Human 确认” | → R2：是否推广为通用规则 | Q-19 |
| ARCH-19 | Note | `tar`+`zstd` 与“标准库”不匹配；单副本 | fix | —（Design 注明依赖下限由 R2 固定） | → R2：依赖与版本下限，或 stdlib 可用格式 | Quality 覆盖矩阵 |
| ARCH-20 | Note | Kit 设计含 adopter 证据 | fix | Design 写明 trigger evidence 不进入未来 ops 合同 | → R2：phase doc 写明 `ops/workspace-resources.md` 不携带 adopter 数据 | ARCH-09、ARCH-10 |

### Architecture 放行条件（C1–C11）

原文：须在批准 R2 phase doc 或签发 R2 AUTH 之前满足。以下为 Executor 的落实声明，满足与否由 Architecture
lane 在 round 2 判定。

| 条件 | 摘要 | 处置 | 落实 | 依赖 HD |
|---|---|---|---|---|
| C1 | cleanup 预授权签发时有界、target、远端分支另授权、trigger | fix | 随 ARCH-01 | — |
| C2 | evidence-hold 移出预授权；Gate + retention 前置 | fix | 随 ARCH-02 | HD-4 |
| C3 | 完整 A-01 链；逐次 receipt；最新默认分支 | fix | 随 ARCH-03（实现 → R2） | — |
| C4 | `assignment_close` 时点与次序；24h；不挪用 M-03 | fix | 随 ARCH-04 | — |
| C5 | 关闭后 owner 与移交；`owner`/`receiver` | fix | 随 ARCH-05、ARCH-13 | — |
| C6 | `kos.` 规则；镜像 scope/exclusions；schema 计划与 R5 迁移 | fix | 随 ARCH-06（schema → R2，迁移 → R5） | HD-2 |
| C7 | validator 行为（KOS2219/2402/2437/2113）；多 AUTH；`plan_only` AUTH | fix | 随 ARCH-07；AUTH 已签发 | HD-8 |
| C8 | phase doc 批准 = accepted Decision + 可达 blob / digest；无可变状态；词汇 | fix | 随 ARCH-08 | HD-7 |
| C9 | Exit = R2（+R5 Kit 侧）；R3/R4 移交 | fix | 随 ARCH-09 | HD-5 |
| C10 | L-02 唯一 writer、审计、transfer、owner 身份、`lease` kind | fix | 随 ARCH-11（字段 → R2） | — |
| C11 | Decision 审阅 trigger；findings 逐条处置 | fix | 随 ARCH-17；本表 | HD-1 |

## 4. Quality findings（Q-01..Q-19）

| ID | 严重度 | 摘要 | 处置 | R1-rev 已落实（文件 / 节） | carried-forward | 交叉引用 |
|---|---|---|---|---|---|---|
| Q-01 | High | 无对账机制；RES-2 仍记 `live` | fix（RES-2 更正经 HD-11） | Design “Reconcile”、`observed_absent` 状态、`release_evidence` 必填、台账外删除 24h 回写、V-L01-7；Assignment RES-2 更正与 History reconcile 条目 | → R2：reconcile 工具（`kos-ledger-check --reconcile`）与 fixture | ARCH-14、ARCH-03、ARCH-04、ARCH-11、QC1 |
| Q-02 | High | R2 Exit 要求的 V 行执行者不在 R2 范围 | fix | Design validation matrix 增 “Executor（R2）”列（opt-in `kos-ledger-check` / `kos-plan-check` / `kos-cleanup` / `kos-sim`，不改 validator 默认）；V-MIG-1 输入组合表；Plan R2 Exit 改写 | → R2：phase doc 固化 V 行 → 执行者映射 | ARCH-07、ARCH-04、QC2 |
| Q-03 | Medium | Approach 只按路径绑定；design 接受后被改且删 merge | fix（HD-3） | PD-APPROACH “Design binding addendum”（`320cbad`、blob `59341ba…`、sha256 `0896…44c2`）；Design Revision log；merge 恢复；PD-APPROACH-2 以 path + sha256 + blob 绑定 Rev 3 | — | ARCH-17、ARCH-08、QC3 |
| Q-04 | Medium | editorial 规则只在 proposed F-01；判定人未写 | fix | Plan “Revision rule”内联；Design F-01 “Revision 规则”（Executor 不自定案、附 diff、独立 reviewer 或 Human 事后确认） | — | ARCH-08、ARCH-16、QC3 |
| Q-05 | Medium | `retention_class` 语法不完整 | fix | Design：`retention` 结构化对象、`until.event` 枚举、JSON 示例 | → R2：JSON Schema | ARCH-05、ARCH-02、ARCH-04 |
| Q-06 | Medium | 字段无类型/必填；无示例；`lease` kind；receiver；version | fix | Design：字段/类型/必填表、合法行 JSON 示例、`kind: lease`、`receiver`、version 规则 | → R2：JSON Schema | ARCH-11、ARCH-13、ARCH-06 |
| Q-07 | Medium | 状态机不完整 | fix | Design “状态转移表”（含 retained 出边、守卫命中后确定状态） | — | ARCH-04、Q-12 |
| Q-08 | Medium | lease 字段、TTL、PID 复用、mode、reclaim、V 行 | fix | Design：owner 身份（`pid_start_time` / `boot_id`）、`expires_at = heartbeat_at + ttl_seconds`、mode 兼容规则、非 owner 续约拒绝、审计镜像；V-L02-6/7/8 | → R2：lease JSON Schema、心跳间隔、reclaim 记录格式与路径 | ARCH-11 |
| Q-09 | Medium | reservation 只覆盖 simulator；必填性不全 | fix | Design：`needs` + `env_policy` + `reservations[]` 与按 policy 的必填矩阵；Assignment 自用格式同步 | → R2：各 kind 字段细化 | ARCH-10、ARCH-11 |
| Q-10 | Medium | exclusions 计数；守卫不在 AUTH exclusions | fix | Design：18 个固定下限 token（含 `symlink_or_root_escape`、`virtual_or_foreign_mount`、`recent_write_24h`、`open_files`、`keep_row`、`other_task`） | — | ARCH-12 |
| Q-11 | Medium | 多次执行 vs 单次 consumed；trigger 过宽 | fix | Design：receipt 消费模型；`resource_ledger_changed` 收窄 | — | ARCH-01、ARCH-03 |
| Q-12 | Medium | `kos-cleanup` 守卫缺实现级定义；缺 V 行 | fix | Design：ignored 文件检查、检测工具不可用 fail-closed、远端分支移出工具 apply 范围 | → R2：各守卫的可测判定（挂载、时间戳、symlink/TOCTOU、squash 后分支等）与 V 行 | ARCH-01、ARCH-03、Q-07 |
| Q-13 | Medium | fast path 门槛不可判定 | fix | Design F-01 “Fast path”：路径 allowlist、排除 authority-bearing 路径、资格勾选、退出规则、仍需 L-01 | — | ARCH-08 |
| Q-14 | Medium | Entry/Exit 不可测 | fix | Plan Rev 3：R1 Exit 5 项可测条件与记录路径；R1 Verification scratch-root 方法与期望 diagnostics；R3/R4 移交后的 adopter 建议（故意冲突测试、每个 revision 分类并经确认） | — | ARCH-09、Q-02、ARCH-16 |
| Q-15 | Medium | 仓库无验证输出；“CI 绿”不实 | fix（HD-10） | Evidence（命令、`KOS_AS_OF`、输出摘要、证据等级）；Assignment Authority 更正“CI 绿”；`.github/workflows/tests.yml` | — | ARCH-07、ARCH-18 |
| Q-16 | Low | RES-1 host 不可核验；mirror 短 SHA | fix | Assignment：RES-1 `host` = `grok-bot-vm-405893368`；Markdown 台账逐字 mirror（全长 SHA）；Design 声明允许的显示差异 | — | ARCH-13、ARCH-14 |
| Q-17 | Low | 悬空 AUTH 引用（KOS2402） | fix（HD-8） | AUTH 已签发；scratch-root 复现无 KOS2402 / KOS2437（Evidence） | — | ARCH-07、ARCH-08 |
| Q-18 | Info | trigger 词汇无统一定义 | fix | —（本轮只重定义 `resource_ledger_changed`、改名 `environment_lease_lost_or_expired`） | → R2：ops 合同 trigger 词汇表 | ARCH-15、ARCH-01 |
| Q-19 | Info | 私有仓库，复核需授权访问 | fix | Assignment Handoff “复核访问方式” | — | ARCH-18 |

### Quality 条件（QC1–QC4）

原文：须在 R2 phase doc 获 Human 批准前处置。满足与否由 Quality lane 在 round 2 判定。

| 条件 | 摘要 | 处置 | 落实 |
|---|---|---|---|
| QC1 | reconcile 机制并修正 RES-2 | fix | 随 Q-01（HD-11） |
| QC2 | 每个 V 行有 R2 范围内执行者，或移出 R2 Exit | fix | 随 Q-02：全部 V 行指定 R2 opt-in 执行者，无行移出 |
| QC3 | 设计文件 digest 绑定与修订记录；editorial 规则以哪份为准 | fix | 随 Q-03、Q-04：规则以 Plan “Revision rule”为准（HD-3） |
| QC4 | Q-05..Q-13 写入 R2 phase doc 或逐条处置 | fix | 本表逐条处置：Q-05/06/07/09/10/11/13 语义已在 Design 落实；Q-08/Q-12 的实现规格 → R2 |

## 5. Plan Rev 1 重绑（HD-7：方案 A + C，已执行）

- **A 保全原字节：** Rev 1 原字节逐字落库于 [`docs/design/kos-workspace-001-plan-rev1.md`](../design/kos-workspace-001-plan-rev1.md)
  （git blob `514bfad9c95e4efb1c688f2659ea0751de46502b`，sha256 `4e138a6d0a8f2c7f6e66b382adf1f977aab06e5e900211d979c64ad4608e8118`，
  7075 bytes；由 `git cat-file blob` 取自 `320cbadffc2721832e110444ced8b8811a053be1` 并复算）。PD-PLAN 追加 Binding addendum，
  写明 `76a93d6e1b68bccf7bfd9bd996aee5a7ca5e1c2f` 与 `1d66d9922b6b7046b71bdf3a75556a5c3b43fd5e`。
- **C 前向修复：** Plan Rev 3 与 Design Rev 3 去除状态头，由 PD-PLAN-REV3 / PD-APPROACH-2 以 path + sha256 + git blob 绑定；
  merge 后在 Assignment History 补记 squash commit（本 PR 内无法完成，列为后续）。
- 同法补 PD-APPROACH 对 design Rev 1 的绑定（Q-03）。

## 6. 处置计数与 carried-forward 要求

| 处置 | Architecture（20） | Quality（19） | 合计（39） |
|---|---|---|---|
| fix（草案原为 fix） | 14 | 17 | 31 |
| fix（草案为 needs-Human-decision，经 HD 定案） | 6：ARCH-02、06、08、09、17、18 | 2：Q-03、Q-17 | 8 |
| accept | 0 | 0 | 0 |
| tech_debt:<ID> | 0 | 0 | 0 |

按本轮落实程度：

| 类别 | 数量 | Findings |
|---|---|---|
| 完全在 R1-rev 落实 | 20 | ARCH-02、04、05、08、09、12、14、16、17；Q-03、04、07、10、11、13、14、15、16、17、19 |
| R1-rev 落实语义 / 决定，另有 carried-forward 部分 | 17 | ARCH-01、03、06、07、10、11、13、15、18、20；Q-01、02、05、06、08、09、12 |
| 仅 carried-forward（本轮无改动） | 2 | ARCH-19、Q-18 |

条件 C1–C11 与 QC1–QC4 共 15 项，均为 `fix`，随对应 finding 落实。

**carried-forward 要求（R2 phase doc 输入；本轮不写 phase doc、不实现）：**

1. ARCH-01：台账 `rows` 规范化与快照 digest 算法；
2. ARCH-03 / Q-12：`kos-cleanup` 实现，含各守卫可测判定（`st_dev`/`statfs` 挂载 allowlist、递归 max(mtime, ctime)、
   不跟随 symlink 并先 re-stat、squash 后分支判定、`--ignored` 检测、工具不可用 fail-closed）与补充 V 行（虚拟挂载、
   orphan 只报告、force 参数等）；
3. ARCH-06：每个 `kos.*` 命名空间的 JSON Schema 与参考 evaluator；
4. ARCH-07：R2 phase doc 复述并扩充“现行 validator 行为”表；台账大小策略（KOS2113）；
5. ARCH-10：ops 合同全文中性词汇；
6. ARCH-11 / Q-08：lease JSON Schema、心跳间隔、reclaim 记录格式与路径；
7. ARCH-13：Markdown 台账与 envelope 的一致性 evaluator；
8. ARCH-15：全 Kit 的合同 ID / 命名空间登记表；
9. ARCH-18：根 Decision Human 确认机制是否推广为通用规则；
10. ARCH-19：归档依赖与版本下限（外部 `zstd` 或 Python ≥ 3.14，或 stdlib 可用格式）；
11. ARCH-20：写明 `ops/workspace-resources.md` 不携带 adopter 数据；
12. Q-01：reconcile 工具与 fixture；
13. Q-02：V 行 → 执行者映射在 phase doc 中固化；
14. Q-05 / Q-06 / Q-09：retention、台账行与 reservation 的 JSON Schema；
15. Q-18：trigger 词汇表。

**carried → R5：** ARCH-06 从 extension 迁到正式字段（含 `environment_lease` binding kind）的双读与弃用路径；
validator advisory 检查（若需要）。

## 7. 需要的复审（R1 round 2）

- **Architecture lane**（`Grok Bot agent 'KOS Architecture Reviewer' (agent id fcb4dac4-3537-48b6-9d1b-1659f0fe9f9e)`）：
  冻结输入 = R1 修订 squash commit 及相对 `1d66d99` 的 diff；复核 C1–C11，重点 ARCH-06/07/08/09/17 与新 Decision。
- **Quality lane**（`Grok Bot agent 'KOS Quality Reviewer' (agent id a5c8e452-45a6-436f-bd24-be2a3668c72d)`）：
  **必须**复核 Q-01、Q-02（其结论的必要条件），以及 QC3、QC4 的落点；复算新绑定的 sha256 / blob，复现 Evidence 中的
  validator / tests 输出。
- 两条 lane 互不依赖对方结论。Assignment 的记录类更正只需 link / diff 核对；Design / Plan / Decision 的 substantive
  修订需要新的冻结 review。
- R1 完成仍需：两条 lane round 2 结论 + Human 按 HD-6 机制接受 PD-APPROACH-2 与 PD-PLAN-REV3 + R1 closeout；此前不批准
  R2 phase doc、不签发 R2 AUTH。

## 8. 非声明

- 本记录不是 review 结论，不宣称任何条件已被 reviewer 认定满足；
- 不标记 R1 完成；不接受 PD-APPROACH-2 / PD-PLAN-REV3；
- 除 `AUTH-KOS-WORKSPACE-001-PLAN`（`plan_only`）外不签发任何 AUTH；不写、不批准 R2 phase doc；
- 不授权 `VERSION`、CHANGELOG、tag、Release 或任何 adopter 修改；未在 Universe Keyboard 仓库创建任何内容。
