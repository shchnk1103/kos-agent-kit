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

## §6 追加：R1 round 2 条件与新 finding 的处置、carried-forward 续列（2026-09-30 追加）

> 本节在定稿记录末尾**追加**（上文 §0–§8 未改，行号不变）。依据：
> [Architecture round 2](KOS-WORKSPACE-001-R1-round2-architecture-review.md)（Pass with conditions；RC-1–RC-4、
> C-R2-1–C-R2-5、ARCH-21..27）、[Quality round 2](KOS-WORKSPACE-001-R1-round2-quality-review.md)（Bounded Pass with
> conditions；RC-1–RC-4、R2-Q-01..14），以及 Human 决定
> [`PD-KOS-WORKSPACE-001-R1-HD2`](../product-decisions/KOS-WORKSPACE-001-R1-human-decisions-round2.md)（2026-09-30 10:14
> Asia/Shanghai）。严重度按报告原文。M-03 处置均为 `fix`；无 `accept`、无 `tech_debt`。“落点”取值：
> **fix now** = 本记录更正 PR 已落实（仍待提出该条件的 lane 以 link / diff / hash 核对，HD2-5、HD2-8）；
> **carried → R2** = 写入 R2 phase doc 的要求（续列编号见下文）；**carried → 接受步骤** = Human 接受
> `PD-KOS-WORKSPACE-001-APPROACH-2` / `PD-KOS-WORKSPACE-001-PLAN-REV3` 时必须满足；**note** = 已记录说明，无独立动作。

### Architecture round 2 条件

| 条件 | 指向 | 来源 | 处置 | 落点 | 说明 |
|---|---|---|---|---|---|
| RC-1 | 阶段 R1 | ARCH-21 | fix | fix now | Assignment History 与 RES-5 行如实记录 PR #14 head 分支 09:35:01 的显式删除及其越界；Human 追认（HD2-2）；Stop Conditions 增“远端分支删除缺少授权”；今后 merge 授权须写明是否删分支 |
| RC-2 | 阶段 R1 | ARCH-08、ARCH-14 | fix | fix now | History 补记 squash `5dba7c3d43fc19016e1bd39eb861d5404fc68da8`、PR head、CI run；RES-5 `live → observed_absent → released`（期限 2026-10-01 09:35 Asia/Shanghai） |
| RC-3 | 阶段 R1 | ARCH-22 | fix | fix now | 设计 Rev 1 原字节落库于 `docs/design/kos-workspace-001-resource-ledger-lease-planning-rev1.md`（HD2-4） |
| RC-4 | 阶段 R1（接受时） | ARCH-24、ARCH-21 | fix | carried → 接受步骤 | 见下文 A-1..A-4；本次不接受任何 Decision |
| C-R2-1 | R2 phase doc | ARCH-23 | fix | carried → R2（第 16 项） | |
| C-R2-2 | R2 phase doc | ARCH-21 | fix | carried → R2（第 17 项） | |
| C-R2-3 | R2 phase doc | §6 | fix | carried → R2（第 19 项） | |
| C-R2-4 | R2 phase doc | ARCH-25 | fix | carried → R2（第 20 项） | 与 R2-Q-06 存在冲突，见第 20 项 |
| C-R2-5（建议） | R2 phase doc | ARCH-26 | fix | carried → R2（第 21 项） | |

### Architecture 新 finding（ARCH-21..ARCH-27）

| ID | 严重度 | 摘要 | 处置 | 落点 | 交叉引用 |
|---|---|---|---|---|---|
| ARCH-21 | Major | 远端 head 分支删除超出生效授权；模式在 AUTH 生效后复现 | fix | fix now（RC-1 记录、HD2-2 追认、Stop Condition、merge 授权须写明分支处理）+ carried → R2（C-R2-2，第 17 项） | R2-Q-03、R2-Q-04 |
| ARCH-22 | Minor | 设计 Rev 1 已批准字节未落库 | fix | fix now（RC-3） | R2-Q-07 |
| ARCH-23 | Minor | extension 引用的非阶段 AUTH 不受 validator 检查；fail-closed 只覆盖 Authorization 上的 `kos.*` | fix | carried → R2（C-R2-1，第 16 项） | — |
| ARCH-24 | Minor | proposed Decision 接受机制需补齐 | fix | carried → 接受步骤（RC-4，A-1..A-4） | R2-Q-14 |
| ARCH-25 | Note | `plan_only` AUTH 事后签发、无到期、无绑定 | fix | carried → R2（C-R2-4，第 20 项）；`AUTH-KOS-WORKSPACE-001-PLAN` 本身不改 | R2-Q-13 |
| ARCH-26 | Note | CI action 按可变 tag、Python 未固定；CI 结果不在仓库 | fix | carried → R2（C-R2-5，第 21 项）；CI run ID 已记入 Assignment History（fix now） | R2-Q-05、R2-Q-10 |
| ARCH-27 | Note | `kos.release-evidence` 作为 extensions 先例不准确 | fix | carried → R2（第 8 项登记表区分“合同标识”与“extension 命名空间”两列）；设计 Rev 3 与 `docs/project-adaptation.md` 措辞本次不改 | — |

### Quality round 2 条件

| 条件 | 来源 | 处置 | 落点 | 说明 |
|---|---|---|---|---|
| RC-1 | R2-Q-04、R2-Q-05 | fix | fix now | 同 Architecture RC-2；merge 授权来源为 HD2-3 |
| RC-2 | R2-Q-01 | fix | fix now | Human 逐字再确认 HD-6、HD-8、HD-10（HD2-1） |
| RC-3 | R2-Q-02 | fix | fix now（HD2-5 映射）+ carried（第 22 项：下一次 substantive plan revision 写入 plan 正文） | 不改 plan Rev 3 字节 |
| RC-4 | R2-Q-03 | fix | carried → R2（第 18 项） | 过渡做法：本 PR 分支登记为 RES-6，`release_trigger: assignment_close`，合并时不删除，合并后仍为 `live`，不形成“merge 后立即失真”的行 |

### Quality 新 finding（R2-Q-01..R2-Q-14）

| ID | 严重度 | 摘要 | 处置 | 落点 |
|---|---|---|---|---|
| R2-Q-01 | Medium | HD-6 / HD-8 / HD-10 与“按你的建议”之间不可追溯 | fix | fix now（HD2-1；HD2-7 规定此后“按建议”式确认须引用被确认文本 digest） |
| R2-Q-02 | Medium | R1 / R2 Exit verdict 词汇不一致 | fix | fix now（HD2-5）+ carried（第 22 项） |
| R2-Q-03 | Medium | 承载分支无法在自身 PR 中如实记账；24h 回写的 merge 授权来源 | fix | carried → R2（第 18 项） |
| R2-Q-04 | Low | RES-5 仍记 `live`；handoff 时点未做 reconcile | fix | fix now（RES-5 回写；按确定性字段补做 reconcile，并如实记录 round 2 handoff 时未做） |
| R2-Q-05 | Low | History 未记 squash `5dba7c3`；CI run 不在仓库 | fix | fix now（History 补记 squash、PR head `386b4bbec62e4a3d68ac92985f870baf769e0021`、run 36655724344 / 36655805916） |
| R2-Q-06 | Low | “R2 AUTH 取代本 AUTH”会触发 KOS2436 | fix | carried → R2（第 20 项）；AUTH 文本不改 |
| R2-Q-07 | Low | 设计 Rev 1 原字节未落库 | fix | fix now（同 ARCH-22） |
| R2-Q-08 | Low | plan 与设计的 substantive 定义文本不一致；优先级只在 DISP:143 且 HD 引用有误 | fix | carried（第 23 项：下一次 substantive plan / 设计修订统一文本并写明优先级）；DISP:143 勘误见下文（不改原行） |
| R2-Q-09 | Low | EV 运行时间陈述与时间线矛盾 | fix | fix now（在 EV 末尾追加更正） |
| R2-Q-10 | Info | `@v4` 非 SHA pin；“绿后合并”非平台强制 | fix | note（HD2 已写明由 Executor 流程保证）+ carried → R2（第 21 项） |
| R2-Q-11 | Info | Markdown 台账 `retention` 列为投影 | fix | fix now（Assignment 台账表前声明该列是 `retention.class` 的投影） |
| R2-Q-12 | Info | reconcile 记录为散文，未用确定性字段 | fix | fix now（History 中的 reconcile 报告按 `res_id / recorded_state / observed / drift / observer / observed_at / method` 列表输出） |
| R2-Q-13 | Info | `plan_only` AUTH 无 `expires_at`、无绑定；`independent_review_findings` trigger 未定义 | fix | carried → R2（第 20 项；trigger 词汇随第 15 项）；AUTH 本身不改 |
| R2-Q-14 | Info | HD-5 与 PA3 的双重来源 | fix | carried → 接受步骤（A-5） |

### carried-forward 续列（接 §6 第 1–15 项；R2 phase doc 输入）

16. C-R2-1 / ARCH-23：extension 中的 AUTH 引用须满足与 KOS2402 / KOS2437 等价的检查（存在；`status: active`；
    `action` 与引用槽位一致；`target` = Assignment ID；`issuer_role` = `product_approver`；`decision_source` 为
    accepted Decision）并补 V 行；fail-closed 扩大为“任何参与授权解析的 `kos.*` extension，无论挂在哪类记录上”
    （含 Assignment 上的 `kos.resource-ledger`、`kos.planning`）；extension 引用只是指针；Handoff Snapshot 列出此类 AUTH；
17. C-R2-2 / ARCH-21：是否设一个与 merge 授权绑定的窄删除 action（如受限形态的 `delete_task_remote_branch`），
    或明确禁止 `--delete-branch`；
18. R2-Q-03 / Quality RC-4：承载分支（carrier branch）台账规则（例如预登记与事后 `release_evidence` 补写、不单独构成
    漂移；closeout PR 分支的处理），以及台账外删除 24h 回写所需 merge 授权的来源（是否在 `plan_only` 范围内预授权
    record-only merge，需 Human 决定）；
19. C-R2-3：R2 phase doc 逐条复述 §6 第 1–15 项、ARCH-19 与本续列；
20. C-R2-4 / ARCH-25 / R2-Q-06 / R2-Q-13：R2 AUTH 须有 `expires_at` 与非空 `artifact_bindings`（sha256 绑定 phase doc）。
    **两条 lane 的建议冲突：** C-R2-4 要求 R2 AUTH 设 `supersedes_ref: "AUTH-KOS-WORKSPACE-001-PLAN"`，而 R2-Q-06 复现该写法
    会触发 `KOS2436`（validator 要求前后 AUTH 同 action）。R2 phase doc 须二选一（或提出第三种）并写明理由，例如
    plan_only AUTH 在阶段切换时标 `consumed`、替换关系只写 History；
21. C-R2-5 / ARCH-26 / R2-Q-10：CI 以 commit SHA 固定 action，显式固定 Python 版本；
22. R2-Q-02：HD2-5 的 verdict 映射与记录类条件闭环方式在下一次 substantive plan revision 时写入 plan 正文；
23. R2-Q-08：统一 plan “Revision rule” 与设计 F-01 “Revision 规则”的 substantive 定义（plan 含 “reviewer”，设计不含），
    并在被绑定正文中写明优先级；
24. Quality round 2 §1 中的 Info 建议：V 行中的“阻止 ready / closed”写成“非零退出并输出 token”，D:639–640 要求补充的
    V 行纳入 R2 Exit（Q-02）；cleanup 固定下限是否补 `tag`（Q-10）；“adopter 声明为普通文档的路径”的声明位置（Q-13）；
    receipt schema（ARCH-03）；ARCH-18 的长期方案（Human 独立账号或签名提交）并入第 9 项。

### 接受步骤的要求（Human 接受 APPROACH-2 / PLAN-REV3 时；Architecture RC-4 等）

- A-1：`decision_source` 改写为 Human 明示确认的逐字记录（HD-6、HD2-1）；
- A-2：`PD-KOS-WORKSPACE-001-APPROACH-2` 对已 superseded 的 `PD-KOS-WORKSPACE-001-APPROACH` Capability 1–3 表的引用按 git blob
  `684914eb57306e9f23a0ab2fa34cb3eef0522d57`（`5dba7c3` 上该文件的 blob）固定，或声明其仅供参考、只有设计 Rev 3 为规范性内容；
- A-3：在 `parent_refs` 或 extension 中加入被取代者 ID（`PD-KOS-WORKSPACE-001-APPROACH` / `PD-KOS-WORKSPACE-001-PLAN`）；
- A-4：接受决定同时写明接受记录所在 PR 的 merge 授权及是否删除其 head 分支（HD2-2）；
- A-5：写明若 `PD-KOS-WORKSPACE-001-PLAN-REV3` 被否决，HD-5 是否随之失效（R2-Q-14）；
- 两份 Decision 的 “Default-branch commit” 栏所指的 History 条目已由本次更正补记（`5dba7c3…`）。

### 勘误（不改原行）

- **DISP:143（QC3 行）：** “规则以 Plan ‘Revision rule’为准（HD-3）”中的 HD 引用有误——HD-3 决定的是恢复 merge，不涉及规则
  优先级；该优先级是 Executor 的表述，没有任何 HD 作此决定。在第 23 项统一文本之前，两处文本不一致时按较严格的解读
  （判为 substantive）处理，与两处共有的“无法判定时按 substantive”一致。
- **DISP:169（ARCH-08 计数）：** 该行把 ARCH-08 记为“完全在 R1-rev 落实”；Architecture round 2 判为“部分解决”（设计 Rev 1
  未落库、squash commit 未记）。两项缺口由本次更正补足（RC-2、RC-3），待该 lane 核对。原计数表不改。

## §6 追加 2：round 2 核对记录的新观察与 finding 的处置（2026-09-30 追加）

> 本节在记录末尾**追加**（上文未改，行号不变）。依据：
> [Architecture 核对记录](KOS-WORKSPACE-001-R1-round2-verification-architecture.md)（N-1..N-4、§3）、
> [Quality 核对记录](KOS-WORKSPACE-001-R1-round2-verification-quality.md)（R2V-Q-01..R2V-Q-05），以及 Human 决定
> [`PD-KOS-WORKSPACE-001-R1-CLOSEOUT`](../product-decisions/KOS-WORKSPACE-001-R1-closeout-decision.md)（2026-09-30 11:00
> Asia/Shanghai，确认收尾方案 sha256 `ee3a2954e6df8f49c0b9f222ff7609c07ab8a2b39f5498d9b0dd1e2c3a0bef4a`）。严重度按报告原文。M-03 处置均为
> `fix`；无 `accept`、无 `tech_debt`。“落点”取值同 “§6 追加”；**fix now** 仍待提出该项的 lane 以 link / diff / hash 核对（CO-9）。

### Quality 核对 finding（R2V-Q-01..R2V-Q-05）

| ID | 严重度 | 摘要 | 处置 | 落点 |
|---|---|---|---|---|
| R2V-Q-01 | Medium | HD2-5、HD2-2 规则、HD2-7 出自 Executor 对未落库“方案 1–7”的转述 | fix | fix now：“方案 1–7”原文按原字节落库并在 HD2 末尾补记 digest（sha256 `166966b0…a416`）；三条规则由 Human 按 digest 逐字确认（CLOSEOUT CO-3） |
| R2V-Q-02 | Low | round 1 报告独立性只追溯到“按你的建议定”；round 2 报告独立性未决定 | fix | fix now：Human 认定四份报告满足 required-independent（CLOSEOUT CO-4） |
| R2V-Q-03 | Info | PR #15 squash、head、CI run 与空提交原因未入库 | fix | fix now：Assignment History 补记（CLOSEOUT CO-6） |
| R2V-Q-04 | Info | RES-6 `release_trigger: assignment_close` 偏离 plan Rev 3 P:55 的 `pr_merge`；“先建后登记”是否算漂移 | fix | fix now：RES-6 `release_trigger` 更正为 `pr_merge`（其删除由 CLOSEOUT CO-7 授权，于本 PR 合并后执行）；“先建后登记”的判定并入第 18 项（carried → R2） |
| R2V-Q-05 | Info | (a) RES-2 `created_at` 与 GitHub CreateEvent 相差 7 分 40 秒；(b) RES-5 的命令形式不可由平台核验 | fix | fix now：(a) RES-2 `created_at` 更正为 CreateEvent `2026-09-29T22:22:40+08:00`，并在 History 写明 `created_at` 的含义；(b) RES-5 `release_evidence.method` 中的命令形式标为 Executor 陈述；其余行 `created_at` 的逐行核对并入第 18 项 |

### Architecture 核对新观察（N-1..N-4）与 §3 立场

| ID | 性质 | 处置 | 落点 |
|---|---|---|---|
| N-1 | Note（HD 只追加前向指针，可接受） | fix（无需动作） | note |
| N-2 | Note（HD2-2 规则依据弱但 fail-safe） | fix | fix now：同 R2V-Q-01（CLOSEOUT CO-3） |
| N-3 | Note（`3d8b1b8` 未入 History；RES-6 仍 `live`） | fix | fix now：History 补记；RES-6 删除于本 PR 合并后执行，写回在下一次记录事件（第 18 项承载分支规则，carried → R2） |
| N-4 / §3 | Note（撤回 C-R2-4 的 `supersedes_ref` 要求；阶段切换“消费 + 记录”；R1→R2 起草期的 `plan_only` 覆盖二选一） | fix | fix now：Human 选择 §3 选项 (ii)（CLOSEOUT CO-5：`AUTH-KOS-WORKSPACE-001-PLAN` 标 `superseded`，由同 action 的 `AUTH-KOS-WORKSPACE-001-PLAN-2` 取代）；第 20 项更新如下 |

### carried-forward 更新（不改上文编号）

- **第 18 项（补充）：** 承载分支规则还须覆盖：“先建后登记”（分支在登记前已存在）是否构成漂移（R2V-Q-04）；`created_at` 的含义
  （远端 CreateEvent 时刻，还是 PR 创建时刻；RES-3 记为 PR 创建时刻 `22:43:36`，CreateEvent 为 `22:43:35`；RES-4、RES-5 的 CreateEvent
  未由 events API 返回；R2V-Q-05）；本 R1 收尾 PR 的 RES-6 / RES-7 删除写回（合并后执行，下一次记录事件写为 `released`）所需的记录
  PR 及其 merge 授权来源。
- **第 20 项（更新）：** R1 收尾时的 `plan_only` 覆盖问题已按 Architecture 核对 §3 选项 (ii) 决定（CO-5）。R2 phase doc 仍须写明：
  R2 AUTH 的 `supersedes_ref` 为 `null`（跨 action 不使用 `supersedes_ref`，Architecture 核对 §3 第 1 点，撤回 C-R2-4 该部分）、`expires_at`
  与非空 `artifact_bindings`（sha256 绑定 phase doc），以及 `AUTH-KOS-WORKSPACE-001-PLAN-2` 在 R2 AUTH 签发时的处置（`consumed` 或其他）。

## §6 追加 3：R1 收尾核对观察与 R2 phase doc R-a 审阅 finding 的处置（2026-09-30 追加；S0b）

> 本节在记录末尾**追加**（上文未改，行号不变）。依据：R1 收尾核对记录
> [Architecture](KOS-WORKSPACE-001-R1-closeout-verification-architecture.md)（O-1..O-5，sha256 `9e849d7940b9fb14b062322bb30a720ca9667da52dc38d9c1c382472695d1383`）与
> [Quality](KOS-WORKSPACE-001-R1-closeout-verification-quality.md)（CO-Q-01..CO-Q-05，sha256 `2d9f863c8b3a3692cf96880af5a13d1ae45c588462a77a38078304f1329f956f`）；
> R2 phase doc R-a round 1–4 八份审阅（[review 索引](KOS-WORKSPACE-001-R1-review-index.md)“R2 phase doc R-a 审阅记录”；下文 [A4] / [Q4] 指 round 4
> Architecture `01ee052a55a20beddbf07947d28ac9bad85adf3449110583d8de13ca848c229a` / Quality `62d81d9cd81ba296da43982633e3cd49174bd602dc7093827dfcba3321d3e966`）；
> phase doc Rev 4（sha256 `7e46d4411e407a3ef381417129dc21daf7f91cd11fc837152df44c78cc395b55`）§12；Human 决定
> [`PD-KOS-WORKSPACE-001-PHASE-R2`](../product-decisions/KOS-WORKSPACE-001-phase-R2-approval.md)（2026-09-30 14:24 Asia/Shanghai，确认批准确认原文 sha256
> `d122f7138e75478ce3300c329a1e29f3aacdbcdaaec43f3415cc3c7780be3777`）。严重度按报告原文。M-03 处置均为 `fix`；无 `accept`、无 `tech_debt`。
> “fix now”指改动已在被批准的 phase doc 字节、批准 Decision 或已合并的 PR 中；“carried”指去向已在 phase doc 中写明的延后项。本节是
> phase doc §7.4 第 9 项（D-13 执行点；按 N-4 统计两条 lane 的全部 finding）在 S0b 的计数依据。

### R1 收尾核对：Architecture 观察（O-1..O-5）

| ID | 性质 | 处置 | 落点 |
|---|---|---|---|
| O-1 | Note（AUTH-PLAN-2 `expires_at` 由 Executor 设定） | fix | fix now：Human 于 2026-09-30 14:10 确认该值（写回方案 Rev 2 第 4 项，S0a PR #17）；R2 两份 AUTH 的 `expires_at` 由 Human 逐字写出（PR2-8） |
| O-2 | Note（“方案 1–7”只以截断 digest 出现） | fix | fix now：完整 sha256 引用规则（写回方案 Rev 2 第 5 项，S0a）；完整值已记于 Assignment History 14:10 条目 |
| O-3 | Note（A-5 措辞“被取代”） | fix（无需动作） | note |
| O-4 | Note（RES-6 / RES-7 写回期限与授权来源） | fix | fix now：S0a PR #17 于 2026-09-30 14:19:52 合并，早于 2026-10-01 11:15；授权来源为 Human 14:10 确认 |
| O-5 | Note（`created_at` 语义已统一） | fix（无需动作） | note；R2 起按 phase doc §4.3 T0 `created_at_source` |

### R1 收尾核对：Quality finding（CO-Q-01..CO-Q-05）

| ID | 严重度 | 摘要 | 处置 | 落点 |
|---|---|---|---|---|
| CO-Q-01 | Low | 合并后写回的记录 PR 无授权来源、有期限 | fix | fix now：同 O-4 |
| CO-Q-02 | Info | 时间标注不一致（① EV3 运行时间窗；② “1105” 文件名；③ “0952” mtime） | fix | fix now：Assignment History 本 PR 条目注明实际时刻（①）并重申 ②③ 的已披露事实；命名规则按 phase doc D-9 (a)（按呈现时刻命名、保存 mtime 另记），由 PR2-2 采纳 |
| CO-Q-03 | Info | CO-3 锚定的 HD2 digest 不在 Human 所见文本内 | fix | fix now：R2 批准确认原文第 1 项写出被确认规则所在记录的完整 digest（CO-Q-03 做法），见 PR2-1 |
| CO-Q-04 | Info | `recorded_state: not-recorded` 非状态表取值；`created_at` 来源 | fix | fix now：phase doc §4.3 T0（`recorded_state: null`、`drift: unregistered`，V-L01-21；`created_at_source`），由本 PR 起的 reconcile 使用 |
| CO-Q-05 | Info | ① `expires_at` 决定权；② 核对记录的独立性 | fix | fix now：① 同 O-1；② 批准确认原文第 12 项：记录类闭环核对不要求独立性认定（PR2-12） |

### R2 phase doc R-a round 1–3 finding（R2A-01..R2A-26、R2D-Q-01..14、R2D2-Q-01..14、R2D3-Q-01..08）

逐条改动位置见 phase doc Rev 4 §12.1–§12.3 的同 ID 行（被批准字节）；下表“phase doc 处置”列逐字取自该表。

| ID | 严重度 | phase doc 处置 | M-03 处置 | 落点 |
|---|---|---|---|---|
| R2A-01 | Major | resolved | fix | fix now：phase doc Rev 4 §12.1 该行 |
| R2A-02 | Major | resolved（Rev 3 补全） | fix | fix now：phase doc Rev 4 §12.1 该行 |
| R2A-03 | Major | deviation-for-Human | fix | fix now：§4.2 合同由 Human 逐字采纳（PR2-4）；RES-8 例外经 Human 明示（PR2-6），于本 PR 执行 |
| R2A-04 | Major | pending-Human | fix | fix now：Human 2026-09-30 14:10 确认写回方案 Rev 2，S0a 合并为 PR #17（`2c19376eb903c7b4f918a679eb8054f8293e79fd`，14:19:52），早于 2026-10-01 11:15 |
| R2A-05 | Minor | resolved（Rev 3 补全） | fix | fix now：phase doc Rev 4 §12.1 该行 |
| R2A-06 | Minor | resolved | fix | fix now：phase doc Rev 4 §12.1 该行 |
| R2A-07 | Minor | resolved | fix | fix now：phase doc Rev 4 §12.1 该行 |
| R2A-08 | Minor | resolved | fix | fix now：phase doc Rev 4 §12.1 该行 |
| R2A-09 | Minor | deferred | fix | carried：Ledger archive 机制延后到确有需要时（phase doc §2 大小策略；[A2] 判“可接受的 deferred”） |
| R2A-10 | Note | resolved | fix | fix now：phase doc Rev 4 §12.1 该行 |
| R2A-11 | Note | resolved | fix | fix now：phase doc Rev 4 §12.1 该行 |
| R2A-12 | Note | resolved | fix | fix now：phase doc Rev 4 §12.1 该行 |
| R2A-13 | Note | resolved | fix | fix now：phase doc Rev 4 §12.1 该行 |
| R2A-14 | Note | resolved | fix | fix now：phase doc Rev 4 §12.1 该行 |
| R2D-Q-01 | Medium | resolved | fix | fix now：phase doc Rev 4 §12.1 该行 |
| R2D-Q-02 | Medium | pending-Human | fix | fix now：同 R2A-04 |
| R2D-Q-03 | Low | resolved | fix | fix now：phase doc Rev 4 §12.1 该行 |
| R2D-Q-04 | Low | resolved | fix | fix now：phase doc Rev 4 §12.1 该行 |
| R2D-Q-05 | Low | resolved | fix | fix now：phase doc Rev 4 §12.1 该行 |
| R2D-Q-06 | Low | deferred（部分） | fix | fix now（守卫部分：§4.1、D-12 (a)）；carried（归档—校验—删除流程的实现延后到 R5 或 adopter 试点按需，phase doc §5 第 10 项） |
| R2D-Q-07 | Low | resolved | fix | fix now：phase doc Rev 4 §12.1 该行 |
| R2D-Q-08 | Low | resolved | fix | fix now：phase doc Rev 4 §12.1 该行 |
| R2D-Q-09 | Info | resolved | fix | fix now：phase doc Rev 4 §12.1 该行 |
| R2D-Q-10 | Info | resolved | fix | fix now：phase doc Rev 4 §12.1 该行 |
| R2D-Q-11 | Info | resolved | fix | fix now：phase doc Rev 4 §12.1 该行 |
| R2D-Q-12 | Info | resolved | fix | fix now：phase doc Rev 4 §12.1 该行 |
| R2D-Q-13 | Info | resolved | fix | fix now：phase doc Rev 4 §12.1 该行 |
| R2D-Q-14 | Info | resolved | fix | fix now：phase doc Rev 4 §12.1 该行 |
| R2A-15 | Major | resolved | fix | fix now：D-14 (a) 由 Human 采纳（PR2-7） |
| R2A-16 | Minor | resolved | fix | fix now：phase doc Rev 4 §12.2 该行 |
| R2A-17 | Minor | resolved（(c) 于 Rev 4 补全） | fix | fix now：phase doc Rev 4 §12.2 该行 |
| R2A-18 | Minor | resolved | fix | fix now：phase doc Rev 4 §12.2 该行 |
| R2A-19 | Minor | deviation-for-Human | fix | fix now：D-13 (a) 由 Human 逐字采纳（PR2-5） |
| R2A-20 | Note | resolved | fix | fix now：phase doc Rev 4 §12.2 该行 |
| R2A-21 | Minor | deviation-for-Human | fix | fix now：RES-8 例外经 Human 明示（PR2-6） |
| R2A-22 | Note | resolved | fix | fix now：phase doc Rev 4 §12.2 该行 |
| R2D2-Q-01 | Medium | deviation-for-Human | fix | fix now：同 R2A-21；替代判据写入 RES-8 receipt |
| R2D2-Q-02 | Low | resolved | fix | fix now：phase doc Rev 4 §12.2 该行 |
| R2D2-Q-03 | Low | resolved | fix | fix now：phase doc Rev 4 §12.2 该行 |
| R2D2-Q-04 | Low | resolved | fix | fix now：phase doc Rev 4 §12.2 该行 |
| R2D2-Q-05 | Low | resolved | fix | fix now：phase doc Rev 4 §12.2 该行 |
| R2D2-Q-06 | Low | resolved | fix | fix now：phase doc Rev 4 §12.2 该行 |
| R2D2-Q-07 | Low | resolved | fix | fix now：phase doc Rev 4 §12.2 该行 |
| R2D2-Q-08 | Low | resolved | fix | fix now：phase doc Rev 4 §12.2 该行 |
| R2D2-Q-09 | Low | resolved | fix | fix now：phase doc Rev 4 §12.2 该行 |
| R2D2-Q-10 | Low | resolved | fix | fix now：phase doc Rev 4 §12.2 该行 |
| R2D2-Q-11 | Low | resolved | fix | fix now：phase doc Rev 4 §12.2 该行 |
| R2D2-Q-12 | Info | resolved | fix | fix now：phase doc Rev 4 §12.2 该行 |
| R2D2-Q-13 | Info | resolved | fix | fix now：phase doc Rev 4 §12.2 该行 |
| R2D2-Q-14 | Info | resolved | fix | fix now：phase doc Rev 4 §12.2 该行 |
| R2A-23 | Minor | resolved | fix | fix now：phase doc Rev 4 §12.3 该行 |
| R2A-24 | Minor | resolved | fix | fix now：phase doc Rev 4 §12.3 该行 |
| R2A-25 | Note | resolved | fix | fix now：phase doc Rev 4 §12.3 该行 |
| R2A-26 | Note | resolved | fix | fix now：phase doc Rev 4 §12.3 该行 |
| R2D3-Q-01 | Medium | deviation-for-Human | fix | fix now：403 规则经 Architecture round 4 裁定“不构成设计放宽”（[A4] §3），随 §4.2 合同由 Human 采纳，并受 N-1、N-5 约束 |
| R2D3-Q-02 | Medium | resolved | fix | fix now：phase doc Rev 4 §12.3 该行 |
| R2D3-Q-03 | Low | resolved | fix | fix now：phase doc Rev 4 §12.3 该行 |
| R2D3-Q-04 | Low | resolved | fix | fix now：phase doc Rev 4 §12.3 该行 |
| R2D3-Q-05 | Info | resolved | fix | fix now：phase doc Rev 4 §12.3 该行 |
| R2D3-Q-06 | Info | resolved | fix | fix now：phase doc Rev 4 §12.3 该行 |
| R2D3-Q-07 | Info | resolved | fix | fix now：phase doc Rev 4 §12.3 该行 |
| R2D3-Q-08 | Info | resolved | fix | fix now：phase doc Rev 4 §12.3 该行 |

### R2 phase doc R-a round 4 finding（R2A-27..R2A-29、R2D4-Q-01..R2D4-Q-05；批准确认原文第 11 项“S0b 处置义务”）

phase doc 字节不改（批准确认原文第 11 项）；以下各项均由批准确认原文 N-1..N-6 采纳（PR2-11），与 phase doc 同等约束。

| ID | 严重度 | 摘要 | 处置 | 落点 |
|---|---|---|---|---|
| R2A-27 | Minor | 403 规则须限定端点、整串相等、同会话核对仓库私有与个人 owner、完整响应体进 receipt、失效条件 | fix | fix now：N-1（由本 PR 的 RES-8 删除首次执行） |
| R2A-28 | Note | activity API 延迟 / 同名多次删除：取不早于本次删除的最早一条；查不到时重试 | fix | fix now：N-2 |
| R2A-29 | Note | S7 通用合同保持中性，不硬编码 GitHub 403 原文 | fix | fix now：N-3（S7 与 R-b 核对） |
| R2D4-Q-01 | Low | V-L01-25 缺 404 反例、200 空正例未明列 | fix | fix now：N-6（S2 / S3 测试须逐项覆盖） |
| R2D4-Q-02 | Low | §7.4 第 9 项计数范围依赖独立性认定 | fix | fix now：N-4（两条 lane 的全部 finding） |
| R2D4-Q-03 | Info | `branches/<b>` 非 200 的处理未写 | fix | fix now：N-5（`UNKNOWN`，退出 2） |
| R2D4-Q-04 | Info | (a) activity 查不到时的重试窗口；(b) 两处 ref 不等即失效未明写 | fix | fix now：(a) N-2；(b) 批准确认原文第 6 项失效条件“`main` 上 RES-8 的 `locator` 与上面的 ref 不逐字相等” |
| R2D4-Q-05 | Info | 按 message 精确匹配的可用性代价 | fix | fix now：N-1 末句（措辞变化只能经 phase doc 修订并由 Human 采纳后更新）；完整响应体（含 `documentation_url`）进 receipt |

### 计数与 carried-forward

- 本节共 80 项（O 5、CO-Q 5、R2 phase doc R-a 70：Architecture 29、Quality 41），M-03 处置全部为 `fix`；其中 carried 2 项（R2A-09、R2D-Q-06 的归档流程部分），
  去向见上表；无 `accept`、无 `tech_debt`。
- 处置记录 §6 第 1–24 项 carried-forward 要求已由 phase doc Rev 4 §5 逐项映射（43 行：39 落地、3 已关闭、1 延后到 R5），随 phase doc 获批（PR2-1）
  成为 R2 的执行依据；其完成情况在 R2 Exit（X5）核对。
- 截至本节落库，指向 phase doc、R2 AUTH、分支删除 AUTH、S2 共享库或台账规则、尚未按 M-03 处置的 finding 数为 **0**（phase doc §7.4 第 9 项；
  逐 ID 核对方法与结果见 R2 实施验证记录 S0b 节）。

## §6 追加 4：R2 S0b 合并后核对 finding 的处置（2026-10-01 追加；S1）

> 本节在记录末尾**追加**（上文未改，行号不变）。依据：R2 S0b 合并后核对记录
> [Architecture](KOS-WORKSPACE-001-R2-S0b-verification-architecture.md)（R2S0b-01..08，sha256 `5e7c15e19f0e1c3f0f50d3693c903c48a8222f5e29d0179628dd822fd28a1ebe`）与
> [Quality](KOS-WORKSPACE-001-R2-S0b-verification-quality.md)（S0B-Q-01..08，sha256 `aeb5186e4d0f7bb6ccc8dfb33b4274f4f6b06d72e4fd682640e9ba972b9378b5`）；
> Human 2026-09-30 15:23 Asia/Shanghai 逐字确认（「确认 S0b 偏离处置与 S1 开工原文 sha256 bfe2b888cd98060bf0622dc16c98f9c7e63a5166632c2eb7cc7c5a5c38b90a60：书面知悉 R2S0b-01/02，按第 3–7 项开始 S1」）
> 的原文 [`human-seen/2026-09-30-1510-S0b-deviation-disposition-and-S1-start.md`](../product-decisions/human-seen/2026-09-30-1510-S0b-deviation-disposition-and-S1-start.md)
> （下称 [H]，第 1–7 项）。严重度按报告原文。M-03 处置均为 `fix`；无 `accept`、无 `tech_debt`。“fix now”指改动在本 S1 PR 内或已由 [H] 给出；
> “carried”指延后到写明的子步骤或下一次 phase doc 修订（phase doc 字节本 PR 不改）。Quality 报告 §6 的偏差标签 D-a..D-i 对应关系：D-a = S0B-Q-02，
> D-b = S0B-Q-01，D-c = S0B-Q-04，D-d = S0B-Q-03，D-e 不构成偏差，D-f = S0B-Q-05，D-g = S0B-Q-06，D-h = S0B-Q-07，D-i = S0B-Q-08。两条 lane 的认定：
> Architecture 明示其 findings 只指向 S0b 这一步（§6.3 / D-13 不使 R2 AUTH 进入 `UNKNOWN`）；Quality 报告认定“不阻塞 S1”，并要求在 S1 合并前处置（C-5）。
> 本节是 S1 合并前 phase doc §7.4 第 9 项的计数依据。

### Architecture（R2S0b-01..R2S0b-08）

| ID | 严重度 | 摘要 | 处置 | 落点 |
|---|---|---|---|---|
| R2S0b-01 | Minor | RES-8 删除命令形式（REST `DELETE git/refs`）偏离 §4.2 原文 `git push --delete` | fix | fix now：Human 书面知悉（[H] 第 1 项：删除有效，无需追认授权；该指令由 Executor（Grok Bot）于 2026-09-30 14:24 +08:00 下达给执行子流程，receipt 补记写入 S1 History）；自 S1 起删除一律用 `git push --delete`，不带 force（[H] 第 3 项；C-1），RES-9 按此删除 |
| R2S0b-02 | Minor | S0a / S0b 在 box 上建未登记的 worktree，违反 P:520 与台账登记义务 | fix | fix now：Human 书面知悉，只记为执行问题，不改规则（[H] 第 2 项）；自 S1 起不建 worktree，直接在主 clone 作业（[H] 第 3 项；C-2）；移除证据记入 S1 History |
| R2S0b-03 | Minor | `## Authorization frontier` 仍写 PLAN-2 `active` / `plan_only` | fix | fix now：S1 按 [H] 第 4 项更正该节（PLAN-2 `consumed`；R2 AUTH 与分支删除 AUTH `active`） |
| R2S0b-04 | Note | E6 要求同步 Stage dependencies，W 未列；S1–S9 能否同步 `current_phase` | fix | fix now：E6 覆盖 S0b 的那次改动；[H] 第 5 项允许 S1–S9 按 E6 同步 Stage dependencies 的 R2 行与 `current_phase`，每次只同步这两处；W 的措辞改正 carried 到下一次 phase doc 修订（同 S0B-Q-04） |
| R2S0b-05 | Note | RES-8 谓词 4 的“登记 head”系同次 GET 回填，有自证之嫌 | fix | fix now：RES-9 `pr_ref` 以 Architecture 核对 §2 第 14 行的三个平台来源（`pulls/18` `head.sha`、activity push id `45004567869` 的 `after`、`branches` GET）交叉取值并写明来源；删除时另以 `git ls-remote` 与 activity `before` 独立比较（C-3） |
| R2S0b-06 | Note | S0b 最终 head 的 run ID 推迟到 S1 记录 | fix | fix now：S1 History 补记 run `36680188320`、squash `0a81df6`、push run `36680269257`（Architecture §2 第 13 行的值；C-3） |
| R2S0b-07 | Note | Human 14:24 确认措辞非建议句式；会话由 Executor 转录 | fix（无需动作） | note；[H] 末句规定 Human 确认时刻以聊天记录时间戳（Asia/Shanghai）为准，S1 History 照此写明 +08:00 |
| R2S0b-08 | Note | S0a 落库 human-seen 原文不在方案 Rev 2 第 1–6 项字面内 | fix（无需动作） | note：记录性质的补充（原字节、只追加，符合 HD2-7），不需要追认 |

### Quality（S0B-Q-01..S0B-Q-08）

| ID | 严重度 | 摘要 | 处置 | 落点 |
|---|---|---|---|---|
| S0B-Q-01 | Low | S0b 使用未登记的 host worktree（D-b） | fix | fix now：同 R2S0b-02（[H] 第 2、3 项；C-3） |
| S0B-Q-02 | Low | 删除命令形式偏离 §4.2 字面（D-a） | fix | fix now：同 R2S0b-01（[H] 第 1、3 项；C-2）；carried：S3 的命令构造器与 V-L01-12 以 phase doc §4.2 的 `git push <remote> --delete` 为准 |
| S0B-Q-03 | Low | `pr_ref.head_sha` 由删除者同次 GET 回填，谓词 4 自证（D-d） | fix | fix now：同 R2S0b-05（C-1）；carried：S2 / S3 的谓词 4 evaluator 与 receipt 说明中注明回填值不能单独作为谓词 4 的证据，须另有独立观察（`ls-remote`、activity） |
| S0B-Q-04 | Info | W 与 E6 对 Stage dependencies 的要求不一致（D-c） | fix | fix now：[H] 第 5 项（同 R2S0b-04）；carried：下一次 phase doc 修订改正 W 的措辞 |
| S0B-Q-05 | Info | Human 确认未按规定句式、未写时间；Decided at 未标来源（D-f） | fix | fix now：[H] 末句：Human 确认时刻以聊天记录时间戳（Asia/Shanghai）为准；S1 History 注明 14:24 与 15:23 均为该时间戳（Executor 转录） |
| S0B-Q-06 | Info | 最终 head 的 run ID 结构上无法于合并前记入（D-g） | fix | fix now：同 R2S0b-06（C-1）；S1 自身最终 head 的 run ID 同样由 S2 补记 |
| S0B-Q-07 | Info | `do.sh` 的 `exit=` 恒为 0，不可作证据（D-h） | fix | fix now：S1 的删除脚本先把 `$?` 存入变量再输出；RES-9 receipt 以 `git push` 退出码与平台事件为证 |
| S0B-Q-08 | Info | “T0 登记含 `pr_ref`”与可行性不符（D-i） | fix | carried：下一次 phase doc 修订改为“首个提交登记行，PR 创建后于同一 PR 补 number”；R2 期间按此执行（RES-10 同） |

### 计数

- 本节共 16 项（Architecture 8：Minor 3、Note 5；Quality 8：Low 3、Info 5），M-03 处置全部为 `fix`；其中含 carried 部分的 5 项（R2S0b-04、S0B-Q-02、
  S0B-Q-03、S0B-Q-04、S0B-Q-08），去向见上表；无 `accept`、无 `tech_debt`。
- 截至本节落库，两条 lane 全部 finding 中未按 M-03 处置的数目为 **0**（phase doc §7.4 第 9 项；逐 ID 核对方法与结果见 R2 实施证据 S1 节）。

## §6 追加 5：R2 S1 合并后核验 finding 的处置（2026-10-01 追加；S2）

> 本节在记录末尾**追加**（上文未改，行号不变）。依据：R2 S1 合并后核验记录
> [Architecture](KOS-WORKSPACE-001-R2-S1-verification-architecture.md)（R2S1-01..06，sha256 `105f00cbbaf21a3d72874f683c0d2bc957d0a1939b680609f451098c3b31a9ef`）与
> [Quality](KOS-WORKSPACE-001-R2-S1-verification-quality.md)（S1-Q-01..06，sha256 `e859037c700ade9dbcd0dc3eb6291a20b003219a586f2c96ae1ce5293b0389a0`）；
> Human 2026-10-01 10:16 Asia/Shanghai（聊天记录时间戳，+08:00）逐字确认（「按建议确认 S1 findings 处置原文 sha256 2df36eb012f874f066c9c3d12dee6839e1539479bda2dccc98e23d27215733d3：SUPP-1 补充条款、S1-Q-02 从严认定并追认、其余按报告处置、满足 S2 条件；S2 绿后合并（S2 分支保留，RES-10 按 T1 用 git push --delete 删除）」）
> 的原文 [`human-seen/2026-10-01-1010-S1-findings-disposition.md`](../product-decisions/human-seen/2026-10-01-1010-S1-findings-disposition.md)
> （下称 [H2]，第 1–4 项）。严重度按报告原文。M-03 处置均为 `fix`；无 `accept`、无 `tech_debt`。“fix now”指改动在本 S2 PR 内或已由 [H2] 给出；
> “carried”指延后到写明的子步骤或下一次 phase doc 修订（phase doc 字节本 PR 不改）。两条 lane 的认定：Architecture 认定 R2S1-01 指向 R2 AUTH 的记录结构而非其有效性
> （§6.3 / D-13 不使 R2 AUTH 进入 `UNKNOWN`）；Quality 认定条件“不阻塞 S2 开始”，须在 S2 合并前完成（C-4、C-5）。本节是 S2 合并前 phase doc §7.4 第 9 项的计数依据。

### Architecture（R2S1-01..R2S1-06）

| ID | 严重度 | 摘要 | 处置 | 落点 |
|---|---|---|---|---|
| R2S1-01 | Minor | [H] 第 4–6 项扩大了 R2 AUTH 在 S1–S9 的 scope，但只记在 History 与 human-seen 原文，未进入 Decision / AUTH 链 | fix | fix now：[H2] 第 1 项：`PD-KOS-WORKSPACE-001-PHASE-R2` 末尾只追加 SUPP-1（[H] 第 4–6 项为 R2 AUTH 签发者对 scope 的补充）；AUTH 正文不改、不重签；Assignment History 记指向 SUPP-1 的条目（C-1） |
| R2S1-02 | Note | V-CI-1 不检查 `# vX` 注释，也不检查 SHA 与 tag 的对应 | fix | carried：R-b 复核 tag 与 SHA 的对应；下一次 phase doc 修订考虑纳入“注释存在”断言（[H2] 第 3 项：测试覆盖缺口记 note）；S1 文件不改 |
| R2S1-03 | Note | “Next Human decision”一条的改写超出 [H] 第 4 项字面 | fix（无需动作） | note：以后同类更正逐条写明授权依据（本 PR 各更正条目均写明依据） |
| R2S1-04 | Note | 落库 [H] 原文所称依据（“末句”）不成立 | fix | fix now：S2 History 更正落库依据为 HD2-7（同 S1-Q-04）；SUPP-1 第 6 项此后覆盖 human-seen 原文落库 |
| R2S1-05 | Note | 删除命令形式只能凭 Executor 侧证据 | fix（无需动作） | note：S3 的命令构造器与 V-L01-12 落地后，以工具 receipt 作辅助证据（D-14 (a)）；RES-10 删除仍以 `git push origin --delete`、退出码与 activity `before` 为证 |
| R2S1-06 | Note | S1 最终 head 的 run ID 结构上只能由下一步补记 | fix | fix now：S2 History 补记 S1 最终 head run `36803390600`、squash `820ae42`、push run `36803475576`（C-2）；S2 自身最终 head 的 run ID 同样由 S3 补记 |

### Quality（S1-Q-01..S1-Q-06）

| ID | 严重度 | 摘要 | 处置 | 落点 |
|---|---|---|---|---|
| S1-Q-01 | Low | S1 的 W 外改动以 [H] 为依据，R2 AUTH 记录的 scope 与实际允许范围不一致 | fix | fix now：同 R2S1-01（SUPP-1；[H2] 第 1 项） |
| S1-Q-02 | Low | S1 期间在 box 上新装 CPython 3.10.21（`~/.local/share/uv/python/`），未披露 | fix | fix now：[H2] 第 2 项：按 `host_or_environment_action` 从严认定为偏离；S2 History 补披露，Human 追认本次；已装运行时保留（box 用户目录、仅验证用、不入仓库）；自 S2 起未经 Human 事先同意不在 box 或用户电脑上新装任何工具或运行时，本地验证只用已存在的运行时（C-4） |
| S1-Q-03 | Info | V-CI-1 文本断言的覆盖缺口（行内映射、其他 workflow 文件、`exclude:`、与 tag 不对应的 SHA；带引号写法与块状矩阵误报） | fix | carried：下一次 phase doc 修订（[H2] 第 3 项：测试覆盖缺口记 note）；S1 文件不改 |
| S1-Q-04 | Info | History 写“按 [H] 末句落库 [H] 原文”，与 [H] 不符 | fix | fix now：S2 History 更正落库依据为 HD2-7（只追加更正，原条目不改） |
| S1-Q-05 | Info | `current_phase` 与 Stage dependencies 合并后仍写“S1 in progress” | fix | fix now：S2 按 [H] 第 5 项 / SUPP-1 同步两处 |
| S1-Q-06 | Info | 证据写“全部 9 个 Decision”，实际为 8 个 | fix | fix now：R2 实施证据 S2 节以追加方式更正为 8 个并列出文件名（S0b、S1 小节原文不改） |

### 计数

- 本节共 12 项（Architecture 6：Minor 1、Note 5；Quality 6：Low 2、Info 4），M-03 处置全部为 `fix`；其中含 carried 部分的 2 项（R2S1-02、S1-Q-03），去向见上表；
  无 `accept`、无 `tech_debt`。
- 截至本节落库，两条 lane 全部 finding 中未按 M-03 处置的数目为 **0**（phase doc §7.4 第 9 项；逐 ID 核对方法与结果见 R2 实施证据 S2 节）。

## §6 追加 6：R2 S2 合并后核验 finding 的处置（2026-10-01 追加；S3）

> 本节在记录末尾**追加**（上文未改，行号不变）。依据：R2 S2 合并后核验记录
> [Architecture](KOS-WORKSPACE-001-R2-S2-verification-architecture.md)（R2S2-01..07，sha256 `918d57a6b958b5c6a460a1842552c82075fa03102b2d8d4d4640fe6f3cb583c9`）与
> [Quality](KOS-WORKSPACE-001-R2-S2-verification-quality.md)（S2-Q-01..07，sha256 `52cd34e13f03a729ac5b9f6c9c067f6a1044b9c6e01d9509bd5ef1769efb86f6`）；
> Human 2026-10-01 11:07 Asia/Shanghai（聊天记录时间戳，+08:00）逐字确认（「按建议确认 S2 findings 处置原文 sha256 fb773cb1e2d8ede55e875306e15cf8466e749b77a050784f79ad112af30b7918：决策一选 (a) 在白名单内规范化 RES-2..11 的 method，决策二采纳建议（SUPP-1 保留、以后不再用补充条款扩范围、不正式化），必做修复与其余 findings 按原文在 S3 处置，S3 绿后合并（S3 分支保留，RES-11 按 T1 用 git push --delete 删除）」）
> 的原文 [`human-seen/2026-10-01-1106-S2-findings-disposition.md`](../product-decisions/human-seen/2026-10-01-1106-S2-findings-disposition.md)
> （下称 [H3]；“必做修复”第 1–5 项、决策一、决策二、“其余 findings”、“S3 条件”）。严重度按报告原文。M-03 处置均为 `fix`；无 `accept`、无 `tech_debt`。
> “fix now”指改动在本 S3 PR 内；“carried”指延后到写明的子步骤（S7、S8）。两条 lane 的认定：Architecture 认定条件不阻塞 S3 开始、须在 S3 合并前满足（C-1..C-4）；
> Quality 依 D-13 (a) 认定 S2-Q-01..05 指向共享库 / 台账规则，处置前 R2 AUTH 对 S3 merge 为 `UNKNOWN`（S3-C-5）——本节即该处置。本节是 S3 合并前 phase doc §7.4
> 第 9 项的计数依据。

### Architecture（R2S2-01..R2S2-07）

| ID | 严重度 | 摘要 | 处置 | 落点 |
|---|---|---|---|---|
| R2S2-01 | Major | 谓词 3 只要见到逐字 403 即放行，未实现 N-1 第 3 项（`private: true` 且 `owner.type: User`）；receipt 未保留完整响应体（N-1 第 5 项） | fix | fix now：[H3] 必做第 1 项：`scripts/kos_workspace.py` 只追加 `evaluate_branch_delete_checked`（同签名；403 分支要求同一次评估观察到 `private is True` 且 `owner.type == "User"`，否则 `branch_rules_unverifiable` 退出 2；predicate 3 的 `observed` 记 `repository_body` / `branch_body` / `rules_body` 完整响应体（确定性 JSON 文本，含 `documentation_url`）与 `repository_private` / `repository_owner_type`）；`kos-ledger-check --branch-delete-check` 只用该函数；`tests/test_kos_ledger_check.py` 补 public / Organization / 字段缺失（5 例）均退出 2。reports schema 不改（S2 schema 不在 S3 文件列；完整 body 以字符串放入已有的 `observed` 标量映射，receipt 仍通过 schema）。修复落地前不引用谓词 3 的工具输出；RES-11 删除仍以人工 §4.2 / §7.4 核对为依据 |
| R2S2-02 | Minor | `verify_deletion_activity` 取最近一条 `branch_deletion`，无删除时刻入参；N-2 要求“不早于删除时刻的最早一条” | fix | fix now：[H3] 必做第 2 项：追加 `verify_deletion_activity_since(activities, ref, head_sha, deleted_at)`（原函数与签名不变，S3 工具不调用）；CLI `--activity` 须与 `--deleted-at` 同给，查不到为 `hosting_observation_unavailable` 退出 2（“post-hoc SHA unverifiable”，由调用方至少隔 5 分钟重试并记录原文）；测试含同一 ref 两次删除 |
| R2S2-03 | Minor | 台账 RES-2..RES-10 的 `release_evidence.method` 为自由文本（含命令），共享库对真实记录恒为 `extension_schema_invalid`（退出 2），§6.2 第 7 行 dogfood 期望不成立 | fix | fix now：[H3] 决策一 (a)：在 W（envelope `extensions.kos.resource-ledger.rows`）内把 RES-2..RES-10 的 `method` 规范化为枚举值（RES-2..5 `platform_event`、RES-6..7 `hosting_api`、RES-8..10 `receipt`），原文本移入 `summary`（去掉命令文本），命令移入 `executor_statement{command, stated_by}`；`released_by` / `observed_at` / `evidence_ref` 不变；不触发 `resource_ledger_changed`（kind、host、locator、retention 未变）；Assignment History 以 JSON 原文保留每行原 `release_evidence` 对照；RES-11 删除后的写回自始按枚举写。§6.2 第 7 行 dogfood 结果记入 R2 实施证据 S3 节 |
| R2S2-04 | Minor | SUPP-1 是设计外的“补充条款”机制，写在 envelope 之外，工具不可解析；第 6 项实际来源为 [H2]、比 [H] 第 6 项宽 | fix（无需动作） | note：[H3] 决策二：SUPP-1 保留（Human 已选定）；此后不再用补充条款扩大 AUTH 范围，扩范围一律走新 Decision 或新 AUTH；该机制不正式化。R-b 与后续审阅按“AUTH scope + SUPP-1，SUPP-1 第 6 项的授权来源为 [H2]”判定；SUPP-1 第 5、6 项随 `AUTH-KOS-WORKSPACE-001-R2` 到期或消费一同失效 |
| R2S2-05 | Note | `load_records` 遇 symlink 记录文件静默跳过，`kos_validate` 报 KOS2107 | fix | fix now：[H3] 必做第 3 项：追加 `load_records_checked`（`os.walk(followlinks=False)`；symlink 文件或目录报 `record_unreadable` 退出 2，消息带 `KOS2107`，解析到 project root 之外时带 `KOS2106`）；S3 工具只用该函数；原 `load_records` 不变 |
| R2S2-06 | Note | §3.3 最低集合之外的 token（含 KOS3525–3527 等）须进 S7 登记表并接受 V-REG-1 双向核对 | fix | carried：S7（契约登记表）；S3 新增的 KOS3111–KOS3118（`ledger_table_mismatch`、`ledger_column_undeclared`、`ledger_missing`、`ledger_drift`、`resource_unregistered`、`registration_rewritten`、`profile_mode_unsupported`、`observation_input_invalid`）一并登记；S3 对码表只追加（碰撞即抛错） |
| R2S2-07 | Note | S2 的结构性补记由 S3 承担（最终 head run、squash、push run、RES-11 `pr_ref`、T3、RES-11 删除） | fix | fix now：S3 History 补记 GitGuardian `110194941362`、run `36807483310`（3.10 `110194948972` / 3.12 `110194948720`）、squash `f503b67`、push run `36807573512`；RES-11 `pr_ref` 填 head `ce5b126…` / merge `f503b67…`（来源 `pulls/20`、activity `45100022461`、branches GET）；T3 reconcile 在期限前完成；RES-11 按 T1 用 `git push origin --delete` 删除并写回 |

### Quality（S2-Q-01..S2-Q-07）

| ID | 严重度 | 摘要 | 处置 | 落点 |
|---|---|---|---|---|
| S2-Q-01 | Medium | 真实台账在 S2 schema 下无效，共享库对本 Assignment 一律退出 2（含顶层 phase AUTH 解析），S4 起删除会停 | fix | fix now：同 R2S2-03（[H3] 决策一 (a)）；规范化后 `interpret_extensions(accept_proposed=True)` 无 `extension_schema_invalid`，dogfood 结果见 R2 实施证据 S3 节 |
| S2-Q-02 | Low | 谓词 2/3/4 与 A-01 的 5 个负例未被测试钉住（变异体存活） | fix | fix now：[H3] 必做第 5 项：`tests/test_kos_ledger_check.py` 经由 `--branch-delete-check` 与 `evaluate_branch_delete_checked` 补 issuer 只差大小写 / 首尾空白（退出 2）、supersedes 前任为 `active` / `revoked`（退出 2）、行 `host` 不同（谓词 2 退出 1）、`protected` 为 null / 缺失（谓词 3 退出 1）、`merged: false` 而 head 与 merge SHA 相符（谓词 4 退出 1） |
| S2-Q-03 | Low | `remote_head_unverifiable`（KOS3527）退出码为 0，未披露，且无处使用 | fix | fix now + carried：[H3] 必做第 4 项：S3 工具不发出 KOS3527，任何无法核实的观察都以退出 2 的 token 报告；码表断言“名字含 `unverifiable` / `unavailable` 的 token 退出码 ≠ 0”，唯一例外 `UNVERIFIABLE_EXIT0_EXCEPTIONS = {KOS3527}`；测试断言 `kos_ledger_check.py` 不引用 KOS3527；端到端负例：ls-remote 失败、ruleset 无法核实均退出 2。已有常量因只追加规则不改（披露：表项仍为 exit 0、从不发出）；carried：S7 契约登记表核对时改为 exit 2 或删除 |
| S2-Q-04 | Info | `method` / `created_at_source` 枚举完备性、`resolution_state` 取值 parity、activity 判据的测试缺口 | fix | fix now：测试断言 `EVIDENCE_METHODS`、`CREATED_AT_SOURCES` 与 schema `enum` 集合相等；`resolution_state: "resolved"` 由 schema 与 evaluator 双方拒绝；activity 判据见 R2S2-02（同一 ref 两次删除用例）。与设计词表的相等比较随 S7 登记表 carried |
| S2-Q-05 | Info | V-COV-1 只查 docstring 中是否出现 V-ID | fix | fix now + carried：S3 加 ast 检查“引用 V-ID 的测试方法至少含一个 `assert*` 调用”（`test_vrow_tests_contain_assertions`）；S3 的 vrows 列表与 phase doc S3 行 V 列一致（V-L01-25 已在 S2 列表中，不重复列）；carried：S8 的 60 个 V-ID 全等比较 |
| S2-Q-06 | Info | 删除依据的台账版本未写明；RES-11 `created_at`（10:40:00 executor_clock）与平台创建时刻 10:41:47 不同 | fix | fix now：S3 History 与 R2 实施证据 S3 节写明“`--branch-delete-check` 与 §7.4 人工核对以删除所在 PR 头上的台账为准，并与平台 GET 交叉核对”；T3 reconcile 记下 RES-11 平台创建时刻 10:41:47（activity `45099691632`），原行 `created_at` 不改 |
| S2-Q-07 | Info | 证据小出入（History “RES-2..RES-9” 实含 RES-10；测试日志无 Python 版本行；`s2-work/t3/` 缺 10:11 `pulls/19` 原文） | fix | fix now：S3 History 追加更正（原条目不改）；S3 测试日志首行打印 `python3 --version`；S3 引用的 GET 均保存原文于 `/workspace/kw001/s3-work/`（box） |

### 计数

- 本节共 14 项（Architecture 7：Major 1、Minor 3、Note 3；Quality 7：Medium 1、Low 2、Info 4），M-03 处置全部为 `fix`；其中含 carried 部分的 4 项（R2S2-06、
  S2-Q-03、S2-Q-04、S2-Q-05），去向见上表；无 `accept`、无 `tech_debt`。
- 截至本节落库，两条 lane 全部 finding 中未按 M-03 处置的数目为 **0**（phase doc §7.4 第 9 项；逐 ID 核对方法与结果见 R2 实施证据 S3 节）。

## §6 追加 7：R2 S3 合并后核验 finding 的处置（2026-10-01 追加；S4）

> 本节在记录末尾**追加**（上文未改，行号不变）。依据：R2 S3 合并后核验记录
> [Architecture](KOS-WORKSPACE-001-R2-S3-verification-architecture.md)（R2S3-01..10，sha256 `adc5888fcd511427d7af57bd7701462c26d6e1d78d3beade8ceec52c86f50115`）与
> [Quality](KOS-WORKSPACE-001-R2-S3-verification-quality.md)（S3-Q-01..08，sha256 `6c4113deea7623a3dd23979266b273a68ea9e986a57cfdc8bddf521f8a96886a`）；
> Human 2026-10-01 12:12 Asia/Shanghai（聊天记录时间戳，+08:00）逐字确认（「按建议确认 S3 findings 处置原文 sha256 d7fe1d2ed51102fef015d0b8c305c2dc8cfafdb0087d47470a6ecb9f6a7b4288：决策一选 (a) 保留规则、--registration 按 token 判读；S3-Q-07 失效条款改归属 Executor、默认不具约束力；KOS3527/响应体格式/registration 根因留 S7；必做修复与其余 findings 按原文在 S4 处置，S4 绿后合并（S4 分支保留，RES-12 按 T1 用 git push --delete 删除）」）
> 的原文 [`human-seen/2026-10-01-1210-S3-findings-disposition.md`](../product-decisions/human-seen/2026-10-01-1210-S3-findings-disposition.md)
> （下称 [H4]；“必做修复”第 1–6 项、决策一、“记录更正”、“留给 S7 的 Human 决策”、“其余 findings”、“S4 条件”）。严重度按报告原文；ID 按报告编号（[H4] 必做第 4–6 项所写 ID
> 与报告相差一位，见下表“[H4] 所用编号”）。“fix now”指改动在本 S4 PR 内；“carried”指延后到写明的子步骤（S5、S6、S7）。
>
> **范围冲突（Executor 披露，未自行裁定）：** [H4] 必做第 2 项（S3-Q-02 / R2S3-06）与第 6 项（R2S3-05）要求修改 `scripts/kos_ledger_check.py`（S3 交付文件）。该文件不在 phase doc
> §3.2 S4 行的文件列内（S4 列：`scripts/kos_plan_check.py`、`scripts/kos_workspace.py` 只追加、`tests/test_kos_plan_check.py`、`tests/fixtures/kos_plan_*.json`、
> `tests/fixtures/kos_workspace_vrows.json`），也不在 S5–S9 任一行内；`AUTH-KOS-WORKSPACE-001-R2` 的 scope 限于各子步骤所列文件，[H4]“S4 条件”第 5 条要求“S3 交付文件零差异”，
> [H3] 决策二要求扩范围一律走新 Decision 或新 AUTH，§3.1 规定改动越出白名单即停止。`kos_workspace.py` 的只追加改动无法改变 `kos_ledger_check.py` 的行为。因此这三个 ID 在本节
> **未处置完毕（open）**，本 S4 PR 不合并、RES-12 不删除（[H4] 第 3 条“删除须在 C-2/C-3/C-5 满足之后”），等待 Human 裁定（选项见 Assignment History S4 阻塞条目）。

### Architecture（R2S3-01..R2S3-10）

| ID | 严重度 | [H4] 所用编号 | 摘要 | 处置 | 落点 |
|---|---|---|---|---|---|
| R2S3-01 | Minor | R2S3-01 | S2 的有缺陷函数仍被导出；防护测试只扫 `kos_ledger_check.py`，且只识别 `kw.<name>`，`from kos_workspace import …` 可绕过 | fix | fix now：[H4] 必做第 1 项：`tests/test_kos_plan_check.py` 的 `ToolGuardTests` 用 ast 扫描 `kos_plan_check.py` 与 `kos_ledger_check.py`，识别 `import kos_workspace [as X]` 后的 `X.<name>`、`from kos_workspace import <name> [as y]` / `*`、`getattr` 与任何字符串字面量，对 `SUPERSEDED_FOR_TOOLS` 三个函数断言零使用；扫描器自测覆盖各 import 形式。carried：S5（`kos_cleanup.py`）、S6（`kos_lease.py`）在各自测试中加同等断言；S7 合同把三个函数标为 deprecated |
| R2S3-02 | Note | R2S3-02 | KOS3527 `remote_head_unverifiable` 退出码仍为 0 | fix | fix now：同一测试断言两个工具源文件不含 `KOS3527` / `remote_head_unverifiable`，`run_plan` 对每次 kos-plan-check 输出断言不出现该 token；S4 新码均为 KOS33xx 且退出码 ∈ {1, 2}，无未决类 token 映射为 0。carried：S7 改为 exit 2 或删除（[H4]“留给 S7 的 Human 决策”：KOS3527 死表项的修正由 Human 在 S7 裁定） |
| R2S3-03 | Note | R2S3-02/响应体（必做第 4 项） | 谓词 3 的响应体是规范化 JSON 文本，不是原字节 | fix | carried：S7。[H4] 必做第 4 项：“若 reports schema 不在 S4 范围，记为 S7 承接项并在 History 写明”——reports schema 不在 S4 文件列，记为 S7 承接项（Assignment History S4 条目写明）；最终存储格式由 Human 在 S7 裁定（[H4]“留给 S7 的 Human 决策”）。在此之前删除的权威依据仍是 §7.4 人工核对，响应体逐字记入 History |
| R2S3-04 | Note | R2S3-03（必做第 5 项） | 落库测试未覆盖 `private` 为字符串、`owner.type` 大小写、仓库 GET 非 200 叠加逐字 403、经 checked 路径的子串 / 大小写变体 | fix | fix now：[H4] 必做第 5 项：`tests/test_kos_plan_check.py` 的 `PredicateThreeCaseTests` 经 `kos-ledger-check --branch-delete-check`（即 `evaluate_branch_delete_checked`）补 `private: "true"`、`owner.type` `user` / `USER`、仓库 GET 404 / 500 / 0 叠加逐字 403、消息子串 / 后缀 / 前后空白 / 小写 / 附加句，均退出 2（`tests/test_kos_ledger_check.py` 不在 S4 文件列，故放在 S4 的测试文件中） |
| R2S3-05 | Note | R2S3-04（必做第 6 项） | `LiveObserver` 把分支名直接拼进 API 路径，未做 URL 编码；`#`、`%` 会让请求查到另一个分支 | fix（S4，**受阻**） | **open**：[H4] 必做第 6 项要求在 S4 对 API 路径中的分支名做 URL 编码；改动点 `scripts/kos_ledger_check.py:726–735`（`LiveObserver.branch` / `branch_rules`）不在 S4 文件列，见上文“范围冲突”。现状缓解（不构成处置）：本 Assignment 的有界类别前缀 `kos-workspace-001/r2-` 与现有全部台账分支名都不含 `#`、`%`；删除的权威依据为 §7.4 人工核对（逐字 ref 的 GET）。修正草案（未提交）：`quote(branch, safe="/")` |
| R2S3-06 | Note | （同 S3-Q-02，必做第 2 项） | `--registration` 中 `git show` 失败时 `ledger_rows_at` 返回 `{}`，可能少报 `registration_rewritten`；`tool_unavailable`（KOS3517）退出 1 | fix（S4，**受阻**） + carried | **open**：fail-open 修正（[H4] 必做第 2 项）改动点 `scripts/kos_ledger_check.py:597–600` 不在 S4 文件列，见上文“范围冲突”。carried：S7——KOS3517 退出码复核，以及“`--registration` 少报的根因处理”由 Human 在 S7 裁定（[H4]“留给 S7 的 Human 决策”）。在此之前 S4 证据中的 `--registration` 结果按 token 判读（[H4] 决策一 (a)），并以 `git show` 逐提交可读为前提另行核对（R2 实施证据 S4 节） |
| R2S3-07 | Note | — | `updated_at` 曾晚于提交时刻；RES-12 `created_at`（executor_clock）比平台创建时刻早约 19 分钟 | fix | fix now：`kos-plan-check --assignment-diff` 报 `updated_at_after_commit`（KOS3311，退出 1：envelope `updated_at` 晚于 head commit 的 `%cI`），S4 的提交前检查以此逐提交核对；RES-13 在本 PR 第一个推送提交中按 `executor_clock` 登记，推送后在本 PR 内更正为 `platform_event`（branch_creation activity 时刻；T0 允许同一 PR 内更正）。phase doc §7.4 第 7 项文本不改（冻结路径；规则由工具与每步检查执行） |
| R2S3-08 | Note | — | reconcile 的 `observed_at` 用 UTC，与 History 的 +08:00 混用 | fix | fix now：S4 的 T3 报告与 History 中的时刻一律按 +08:00 展示；工具输出或平台返回的 UTC 值换算后注明原值（`Z`） |
| R2S3-09 | Note | — | 为使 `--consistency` 成立补了 `## Resource Ledger` 说明句（已披露） | fix（无需动作） | note：以后对说明句的改动同样逐条披露；S4 未改说明句（只加 RES-13 一行、改 RES-12 不显示的 `pr_ref`） |
| R2S3-10 | Note | — | S4 须补记 S3 最终 head 的 check、squash、push run；RES-12 `pr_ref`；T3；RES-12 删除并写回 | fix | fix now：补记、RES-12 `pr_ref`（非循环来源）、T3 reconcile 均在本 PR（Assignment History S4 条目）。RES-12 删除：**待执行**——[H4] 第 3 条要求删除在 C-2 / C-3 / C-5 满足之后，C-5（finding open 计数为 0）因 R2S3-05 / R2S3-06 / S3-Q-02 未满足，故未删除 |

### Quality（S3-Q-01..S3-Q-08）

| ID | 严重度 | 摘要 | 处置 | 落点 |
|---|---|---|---|---|
| S3-Q-01 | Low | 10 个非等价变异存活（`created_at_source`、75% 等号边界、无 reconcile、只 `resolution_state: "unresolved"`、discover 失败、records root 为 symlink、receipt `exit_code` 重算、恰好 24h、早于删除的写回、`--activity` 单独给出） | fix | fix now：[H4] 必做第 3 项：`tests/test_kos_plan_check.py` 的 `LedgerCheckGapTests` 补 ①–⑩ 全部用例（经 `kos-ledger-check` CLI；`tests/test_kos_ledger_check.py` 不在 S4 文件列）。以报告 §4 的 10 个变异逐一复现（单字符串替换于 box 副本，跑 `tests.test_kos_plan_check`）：10 个全部被杀死（R2 实施证据 S4 节） |
| S3-Q-02 | Low | `ledger_rows_at` 在 `git show` 失败时返回 `{}`，`--registration` fail-open（`--assignment-path` 写错也 exit 0） | fix（S4，**受阻**） | **open**：同 R2S3-06（[H4] 必做第 2 项，改动点在 `scripts/kos_ledger_check.py:597–600`，不在 S4 文件列）。修正草案（未提交）：`git show` 失败时用 `git ls-tree` 区分“该提交树中确无此路径”（返回空）与其他失败（返回 None → `record_unreadable` 退出 2） |
| S3-Q-03 | Low | 按 V-L01-26 字面，`--registration` 对本 Assignment 永远 exit 1（RES-2 @ `d68d1d6` 的 R1 历史更正） | accept（已知例外） | [H4] 决策一 (a)：保留 V-L01-26 规则不放宽；本 Assignment 的 `--registration` 按 token 判读，RES-2 @ `d68d1d6` 的 `registration_rewritten` 为唯一允许的 token，退出码不单独作信号；记录与规则都不改。Assignment History 记载；S4 起每步证据按此判读 |
| S3-Q-04 | Info | 精确 403 且非 private + User 时，覆盖谓词 3 结果，`default_or_protected_branch` 被改写为 `branch_rules_unverifiable`（仍阻断，原因被掩盖） | fix | fix now：补“protected + public + 逐字 403”用例，断言仍退出 2 且报 `branch_rules_unverifiable`（`PredicateThreeCaseTests`）。carried：保留原 token（`prior_token`）须改 S3 函数 `evaluate_branch_delete_checked`（只追加规则不允许改既有函数）或改 `kos_ledger_check.py` 的调用点，二者都不在 S4 文件列；承接步骤与上文“范围冲突”一并待 Human 裁定 |
| S3-Q-05 | Info | S3 代码追加在 main guard 之后；import 时改写 `CODES` / `TOKEN_TO_CODE` | fix | carried：S7（V-REG-1）把 S3 / S4 码并入码表正文，追加区移到 main guard 之前。S4 同样只追加在文件末尾（只追加规则）；`kos-plan-check` 以模块方式 import `kos_workspace`，不经其脚本入口；无脚本入口依赖 S3 / S4 码 |
| S3-Q-06 | Info | `--size` 不检查扩展版本（`"1.0-proposed"` 不带 `--accept-proposed` 也 exit 0、`non_authoritative: false`），与 docstring 及披露 ⑥ 不符 | fix | fix now：Assignment History 与 R2 实施证据 S4 节更正披露 ⑥：版本门槛只对 `--digest` 成立，`--size` 不检查扩展版本、不标 `non_authoritative`（原条目不改）。carried：模块 docstring（`scripts/kos_ledger_check.py:22`）的同一更正不在 S4 文件列，承接步骤与上文“范围冲突”一并待 Human 裁定 |
| S3-Q-07 | Low | History L1233–1234 在“决策二”名下写入 [H3] 与 SUPP-1 原文都没有的失效条款 | fix | fix now：Assignment History 追加更正（原条目不改）：“SUPP-1 第 5、6 项随 `AUTH-KOS-WORKSPACE-001-R2` 到期或消费一同失效”是 Executor 的解读，不是 Human 决定，默认不具约束力（[H4]“记录更正”；Human 未要求其具约束力） |
| S3-Q-08 | Info | ① 证据 L335 把 `d68d1d6` 写作“R1 写回”；② 测试日志只留摘要；③ 合并后 `current_phase` 仍写“S3 进行中” | fix | fix now：① History 与证据 S4 节追加更正：`d68d1d6` 是 R1 closeout（PR #16，含 RES-2 的更正）；② S4 测试日志保存完整 `-v` 输出，首行 `python3 --version`；③ 按 SUPP-1 第 5 项同步 `current_phase` 与 Stage deps R2 行 |

### 计数

- 本节共 18 项（Architecture 10：Minor 1、Note 9；Quality 8：Low 4、Info 4）。处置：`fix` 17、`accept` 1（S3-Q-03，Human 决策一 (a)）；无 `tech_debt`。含 carried 部分的
  7 项（R2S3-01、R2S3-02、R2S3-03、R2S3-06、S3-Q-04、S3-Q-05、S3-Q-06），去向见上表；其中 S3-Q-04、S3-Q-06 的 carried 部分承接步骤待定。
- 截至本节落库，**open 3 项：R2S3-05、R2S3-06、S3-Q-02**（[H4] 要求在 S4 修复，改动点在 S4 文件列之外，见“范围冲突”）。两条 lane 全部 finding（122 + 18 = 140 个 ID）中未按
  M-03 处置完毕的数目为 **3**，phase doc §7.4 第 9 项不满足，S4 不合并、RES-12 不删除，待 Human 裁定后本节以追加方式更新计数。

## §6 追加 8：R2S3-05、R2S3-06、S3-Q-02 的处置更新（2026-10-01 追加；S4，选项 A）

> 本节在记录末尾**追加**（上文含“§6 追加 7”均未改，行号不变）。依据：Human 2026-10-01 13:55 Asia/Shanghai（聊天时间戳，+08:00；经编排方转述，回复逐字原文未转给 Executor）
> 确认的原文 [`human-seen/2026-10-01-1310-S4-ledger-fix-AUTH.md`](../product-decisions/human-seen/2026-10-01-1310-S4-ledger-fix-AUTH.md)
> （sha256 `807d3af87769caae504d5a79a8d4df5ec1a6f5a69025b393e967fab3035ff482`），即新 Decision
> [`PD-KOS-WORKSPACE-001-R2-S4-LEDGER-FIX`](../product-decisions/KOS-WORKSPACE-001-R2-S4-ledger-fix.md)（选项 A）与新 AUTH
> [`AUTH-KOS-WORKSPACE-001-R2-S4-LEDGER-FIX`](../authorizations/KOS-WORKSPACE-001-R2-S4-ledger-fix.md)。“§6 追加 7”的“范围冲突”由此解决；下表**取代**“§6 追加 7”表中这三行的
> “处置 / 落点”列（原行不改），其余 15 行不变。

| ID | 处置 | 落点 |
|---|---|---|
| R2S3-05 | fix（**resolved**） | fix now：`scripts/kos_ledger_check.py` 的 `LiveObserver.branch` / `branch_rules` 对 API 路径中的分支名用 `urllib.parse.quote(branch, safe='/')` 编码（新 AUTH scope 第 (1) 项）；`tests/test_kos_ledger_check.py` 末尾追加 `LedgerFixS4Tests.test_live_observer_url_encodes_branch_names`（`#`、`%`、空格被编码，`/` 保留）。将该改动回退的变异被杀死（Assignment History S4 条目） |
| R2S3-06 | fix（**resolved**） + carried | fix now：`ledger_rows_at` 在 `git show` 失败时以 `git ls-tree --name-only <rev> -- <path>` 判别：只有退出 0 且输出为空（该提交树确无此路径）才返回空；其他失败返回 `None`，`--registration` 以既有 token `record_unreadable` 退出 2（新 AUTH scope 第 (1) 项；无新码、无新 token、无签名或退出码改动）；追加 `LedgerFixS4Tests.test_registration_fails_closed_when_git_show_fails`。carried 部分不变：S7——KOS3517 退出码复核与“`--registration` 少报的根因处理”（[H4]“留给 S7 的 Human 决策”）。**残余（披露）：** 路径在被检查的每个提交上都不存在时（例如 `--assignment-path` 写成不存在的路径），`git ls-tree` 证明缺失，结果仍为 0 行、退出 0；这属上述 S7 承接项，不在新 AUTH scope 内，未改 |
| S3-Q-02 | fix（**resolved**） | fix now：同 R2S3-06 |

- S3-Q-04 的代码部分（`prior_token` 保留）与 S3-Q-06 的脚本 docstring 更正：新 Decision 明确**不覆盖**，仍为 carried，承接步骤另行裁定；本节不改其状态。S3-Q-05 与 S7 承接项不变。

### 计数（更新）

- 本节落库后，“§6 追加 7”的 18 项中 open **0** 项（R2S3-05、R2S3-06、S3-Q-02 均为 resolved）。两条 lane 全部 finding（122 + 18 = 140 个 ID）中未按 M-03 处置完毕的数目为 **0**，
  phase doc §7.4 第 9 项满足（核对见 Assignment History S4 条目与 R2 实施证据 S4 节 §8）。

## §6 追加 9：R2 S4 合并后核验 finding 的处置（2026-10-01 追加；S5）

> 本节在记录末尾**追加**（上文含“§6 追加 7”“§6 追加 8”均未改，行号不变）。依据：R2 S4 合并后核验记录
> [Architecture](KOS-WORKSPACE-001-R2-S4-verification-architecture.md)（R2S4-01..10，sha256 `710ce285d22005e5b867943edb378aeb2431d67dddba85f03e4f5e1c8bd6c99c`）与
> [Quality](KOS-WORKSPACE-001-R2-S4-verification-quality.md)（S4-Q-01..11，sha256 `1ebe05190a830439aa5d809e4b96988c6c845e11d1f56bfaa42afda47021b870`）；
> Human 2026-10-01 14:54 Asia/Shanghai（聊天时间戳，+08:00）逐字确认（「确认 S4 findings 处置 `2026-10-01-1442-S4-findings-disposition.md`，sha256 `885c35dddb2d5a39df2a8e99abd81c8b84b6bb0b9a9f8c43cb5871f4955d92a6`。按第 1 节默认建议处置 D-A 至 D-F。开始 S5；分支处理：合并时保留 S5 分支；RES-13 按 T1 用 git push origin --delete 删除，并核对 before=5a74d66。」）
> 的原文 [`human-seen/2026-10-01-1442-S4-findings-disposition.md`](../product-decisions/human-seen/2026-10-01-1442-S4-findings-disposition.md)（下称 [H5]；第 1 节 D-A..D-F 取默认建议，
> 第 2 节直接处置，第 4 节 S5 合并前事项）。严重度按报告原文。“fix now”指改动在本 S5 PR 内；“carried（S7）”指由 S7 承接（[H5] 第 1 节 D-E / D-F、第 2 节）。

### Architecture（R2S4-01..R2S4-10）

| ID | 严重度 | 摘要 | 处置 | 落点 |
|---|---|---|---|---|
| R2S4-01 | Minor | `ledger_rows_at` 的 `git ls-tree` pathspec 相对 cwd；`--git-dir` 指工作树子目录且 blob 缺失时被判为“不存在”，`--registration` exit 0 | fix（carried） | carried（S7）：[H5] D-E（默认）归入 S7 承接项“`--registration` 少报的根因处理”（`--full-tree` 或 `--show-toplevel` 校验）；`kos_ledger_check.py` 不在 S5–S9 文件列，S5 不改。S5 的 `--registration` 以 `--git-dir` = 仓库顶层运行并按 token 判读（R2 实施证据 S5 节）；`kos_cleanup.py` 自身的 git 读取用 `rev-parse --show-toplevel` 与 `ls-tree --full-tree`，不受此影响 |
| R2S4-02 | Minor | 12:35:20 box `~/.local` 有一次 `pip --user` 安装 `websockets 17.1`，证据写“未安装”而检查脚本只查 worktree | accept（Human） | [H5] D-B（默认）：(i) 认定非 Executor 所为，不升级为违规（Executor 声明见 Assignment History S5 条目）；(ii) 不卸载；(iii) 自 S5 起每步环境检查加入已安装包清单（各解释器 `pip list --user`、`~/.local/lib/python3.*/site-packages` 与 `~/.local/bin` 的 mtime、`uv` 是否存在），S5 结果见 R2 实施证据 S5 节 |
| R2S4-03 | Minor | 13:55 Human 确认经转述，逐字回复未入记录 | fix | fix now：[H5] D-D（默认）接受“以 sha256 绑定的转述确认”这一记录形态；本次 Human 14:54 的逐字回复记入 Assignment History S5 条目与本节引语，即构成留痕 |
| R2S4-04 | Note | allowlist 以 AUTH ID 为键的 supplement 有术语风险；`authorization_ref` 不经 A-01 解析 | accept（Human） + carried | [H5] D-C（默认）：作为记录载体接受、不回退；carried（S7）：改名、去掉重复的 human-seen 路径、工具对 `authorization_ref` 做 A-01 解析。S5 的 `--assignment-diff` 不带该 supplement（R2 实施证据 S5 节） |
| R2S4-05 | Note | git blob 文本的 `kos-record` fence 抽取另用正则，未闭合 / 多个 / 嵌套与 `kos_validate` 不一致 | fix（carried） | carried（S7）：共用的文本 envelope 抽取函数，未闭合、多个或缺失一律 unreadable（[H5] 第 2 节）。`kos_cleanup.py` 读取默认分支 commit 上的记录时把 blob 写入临时目录再经 `load_records_checked`（复用 kos_validate），只在定位文件时用 `record_envelope_text` |
| R2S4-06 | Note | 无 git / `rev-list` 失败时 KOS3517 退出 1 而非 2 | fix（carried） | carried（S7）：与 R2S3-06 的 KOS3517 退出码复核一并裁定（[H5] 第 2 节）。`kos_cleanup.py` 中 git 读取失败在 A-01 / 记录层面为 `record_unreadable`（exit 2），逐行探针失败为 `tool_unavailable`（phase doc §4.1 / V-L01-14 规定的 token） |
| R2S4-07 | Note | [H4] 第 4–6 项所写 ID 与报告编号相差一位 | fix（carried） | carried（S7）：[H5] 第 2 节归 S7；Human 原文按原字节保存、不改（“§6 追加 7”已按报告编号登记并注明原文编号）；起草 [H5] 时已按报告编号核对 |
| R2S4-08 | Note | 分步 AUTH 只能经 History 文字链到达，工具与 validator 不解析 | fix（carried） | carried（S7）：契约规定分步 AUTH 的机器可达引用位置（例如 `kos.planning.authorization_history`）（[H5] 第 2 节） |
| R2S4-09 | Note | S4 追加的测试位于 main guard 之后 | fix（carried） | carried（S7）：与 S3-Q-05 一并处理（[H5] 第 2 节）。S5 的 `tests/test_kos_cleanup.py` 是新文件，测试均在 main guard 之前；`kos_workspace.py` 的 S5 追加段仍在文件末尾（只追加规则） |
| R2S4-10 | Note | S5 承接项列表（S4 check / run 补记、RES-13 `pr_ref`、T3、RES-13 删除、AUTH consumed、`current_phase`、tool guard） | fix | fix now：本 S5 PR（Assignment History S5 条目、RES-13 行、`AUTH-KOS-WORKSPACE-001-R2-S4-LEDGER-FIX` 记录、`tests/test_kos_cleanup.py::ToolGuardTests`）；RES-13 的删除与写回在本 PR 内于第一个推送提交全绿后执行 |

### Quality（S4-Q-01..S4-Q-11）

| ID | 严重度 | 摘要 | 处置 | 落点 |
|---|---|---|---|---|
| S4-Q-01 | Low | 1310 第 37 行“CI 在 3.10 / 3.12 / 3.13 全绿”按字面未满足（托管只有 3.10 / 3.12），记录未标注 | accept（Human 追认） | [H5] D-A（默认）：Human 追认“3.13 本地验证 + 3.10 / 3.12 托管 CI”满足该条；**偏差**在 Assignment History S5 条目与 R2 实施证据 S5 节标明。S5 同样以本地 3.13.5 覆盖 3.13 |
| S4-Q-02 | Low | S3-Q-02 的 fail-open 残余仍可复现；`--branch` 子模式把 `None` 当作无行 | fix（carried） | carried（S7）：[H5] D-E（默认）归入 S7“`--registration` 少报的根因处理”；S3-Q-02 补标 carried（见下文“对上文条目的补注”） |
| S4-Q-03 | Low | allowlist supplement 超出 AUTH scope (3) 字面（检查方编辑自身白名单） | accept（Human） + carried | [H5] D-C（默认）：Human 知悉并接受（记录载体，不作权威范围，以 §7.4 人工核对为准）；carried（S7）同 R2S4-04 |
| S4-Q-04 | Low | 存活变异：supplement 的 step 过滤、新文件前缀只限新增文件、`pull()` 路径 | fix（carried） | carried（S7）（[H5] 第 2 节）。S5 的 §7.4 人工核对逐项覆盖前两个盲点：所用 supplement 只含适用于 S5 的条目；`new_file_prefixes` 只放行状态 `A` 的文件（不修改既有 human-seen / reviews 文件）（R2 实施证据 S5 节） |
| S4-Q-05 | Low | Assignment L346 “Material non-claims”与证据 L472 仍写“S4 未改 S3 交付文件” | fix | fix now：Current Status “Material non-claims”行按事实更正；证据文件以追加方式更正 L472（原行不改）（Assignment History S5 条目、R2 实施证据 S5 节） |
| S4-Q-06 | Info | S3-Q-04 代码部分与 S3-Q-06 docstring 为 carried 但无承接步骤 | fix | fix now：[H5] D-F（默认）指定由 S7 承接（与 D-E 同批）；见下文补注 |
| S4-Q-07 | Info | S4 新测试追加在 `if __name__ == "__main__"` 之后 | fix（carried） | carried（S7）：同 R2S4-09 |
| S4-Q-08 | Info | 已合并的 PR #22 标题仍写“(BLOCKED: scope conflict, do not merge)” | accept | [H5] 第 2 节：仅显示问题；squash 提交已用 `--subject` 写明正确内容；不改已合并 PR 的标题，在 Assignment History S5 条目注明 |
| S4-Q-09 | Info | S4 时段内一次无法归因的 pip 用户级安装 | accept（Human） | 同 R2S4-02（[H5] D-B）；Executor 声明：非 Executor 所为 |
| S4-Q-10 | Info | 变异测试在执行方 clone 中原地进行；授权前已起草补丁 | accept | [H5] 第 2 节：无需动作（已还原；补丁只在 box、未提交）。S5 的变异测试一律在 scratch 副本中进行（R2 实施证据 S5 节） |
| S4-Q-11 | Info | S3-Q-01 的补充测试放在 `test_kos_plan_check.py` | accept | [H5] 第 2 节：无需动作（符合 [H4]） |

### 对上文条目的补注（不改原行）

- **S3-Q-02 / R2S3-06**（“§6 追加 8”第 678–679 行）：两处修复维持 **resolved**；其**剩余盲点**（路径在每个被检查提交都不存在时 exit 0；`--git-dir` 子目录；`--branch` 的 `or {}`）补标
  **carried（S7）**——承接项“`--registration` 少报的根因处理”（[H5] D-E、第 2 节）。
- **S3-Q-04**（代码部分：`prior_token` 保留）与 **S3-Q-06**（`scripts/kos_ledger_check.py` docstring 更正）：承接步骤指定为 **S7**（[H5] D-F）。
- R2S3-05 维持 resolved。

### 计数

- 本节共 21 项（Architecture 10：Minor 3、Note 7；Quality 11：Low 5、Info 6）。处置：`fix` 13——fix now 4 项（R2S4-03、R2S4-10、S4-Q-05、S4-Q-06），carried（S7）9 项（R2S4-01、
  R2S4-05、R2S4-06、R2S4-07、R2S4-08、R2S4-09、S4-Q-02、S4-Q-04、S4-Q-07）；`accept` 8 项（R2S4-02、R2S4-04、S4-Q-01、S4-Q-03、S4-Q-08、S4-Q-09、S4-Q-10、S4-Q-11；其中 R2S4-02、
  R2S4-04、S4-Q-01、S4-Q-03、S4-Q-09 为 Human 在 [H5] D-A..D-C 的裁定，R2S4-04、S4-Q-03 另有 carried（S7）部分）；无 `tech_debt`。
- 两条 lane 全部 finding（140 + 21 = **161** 个 ID）中未按 M-03 处置完毕的数目为 **0**，phase doc §7.4 第 9 项满足（核对见 Assignment History S5 条目与 R2 实施证据 S5 节）。

## §6 追加 10：R2 S5 合并后核验 finding 的处置（2026-10-02 追加；S6）

> 本节在记录末尾**追加**（上文含“§6 追加 9”均未改，行号不变）。依据：R2 S5 合并后核验记录
> [Architecture](KOS-WORKSPACE-001-R2-S5-verification-architecture.md)（R2S5-01..10，sha256 `a0078715b8654dd162f98c5a1e53372725625aaa50a17c2c9818bba41a0c4f1c`）与
> [Quality](KOS-WORKSPACE-001-R2-S5-verification-quality.md)（S5-Q-01..09，sha256 `6a386c9f56ad039fc89fd2d53851ade841b0fbd94bb2433b8f1678384d5f16a4`）；
> Human 2026-10-02 21:54 Asia/Shanghai（聊天时间戳，+08:00）逐字确认（「确认 S5 findings 处置 `2026-10-01-1615-S5-findings-disposition.md`，sha256 `afbf6b2dc563fc7bfc202fe73e5571cabf71050d6ad870cc62e8dcc50aca4318`。按第 1 节默认建议处置 E-1 至 E-4。开始 S6；分支处理：合并时保留 S6 分支；RES-14 按 T1 用 git push origin --delete 删除，并核对 before=3db47c2。」）
> 的原文 [`human-seen/2026-10-01-1615-S5-findings-disposition.md`](../product-decisions/human-seen/2026-10-01-1615-S5-findings-disposition.md)（下称 [H7]；第 0 节对 1442 的更正，
> 第 1 节 E-1..E-4 取默认建议，第 2 节直接处置，第 4 节 S6 合并前事项）。严重度按报告原文。“fix now”指改动在本 S6 PR 内；“carried（E-1 修复批）”指由 [H7] E-1 (iii)
> 在 S7 开始前起草、经 Human 逐字确认的合并修复 Decision + AUTH 承接（执行载体与时机写在那份 AUTH 里；S6 不改 S3 / S4 / S5 交付文件）；“carried（S7）”指由 S7 在其文件列
> （`ops/*`、`docs/project-adaptation.md`、`tests/test_kos_contract_registry.py`、vrows）内承接。

### Architecture（R2S5-01..R2S5-10）

| ID | 严重度 | 摘要 | 处置 | 落点 |
|---|---|---|---|---|
| R2S5-01 | Minor | `clone` 行只过路径守卫即整树删除，不查 git 状态（含未提交文件的 clone 被删；RES-1 属此类） | fix（carried） | carried（E-1 修复批）：[H7] E-1 默认。(ii) **立即生效的禁令**：修复合并且 Human 另行授权之前，不对任何真实路径（含 RES-1）运行 `kos_cleanup --apply`，closeout 不依赖它（本 S6 PR 遵守：未以任何模式对真实路径运行 `kos_cleanup`） |
| R2S5-02 | Minor | `--task-root` / `--trigger` / `--closeout` / `--host` 由操作者传入，不绑定 AUTH，receipt 不记录 | fix（carried） | carried（E-1 修复批）：同 R2S5-01（[H7] E-1 默认；禁令同上）；receipt schema 字段扩充属 schema 变更，随该 AUTH 裁定 |
| R2S5-03 | Minor | RES-14 无 `pr_ref` | fix | fix now：本 S6 PR 第一个推送提交补齐 RES-14 `pr_ref` `{23, 3db47c2e…, bc429c4e…, PD-KOS-WORKSPACE-001-PHASE-R2#M-S1..S9}`（来源 pulls/23、activity `45118657625` / `45119192327`、branches GET；Assignment History S6 条目），之后才按 T1 删除；`--consistency` 未报出该项列入 E-1 修复批（[H7] 第 2 节） |
| R2S5-04 | Note | `--fstype-deny` 代替读 Profile，Profile 收窄被静默忽略 | fix（carried） | carried（E-1 修复批）（[H7] 第 2 节） |
| R2S5-05 | Note | KOS3528–3532 未入登记表 | fix（carried） | carried（S7）：`ops/contract-registry.md` 收录并经 V-REG-1 双向核对（[H7] 第 2 节）；S6 新增 KOS3204–3211 同样由 S7 收录 |
| R2S5-06 | Note | 非 root Linux 上 `--apply` 对路径行必然 `tool_unavailable`，本 box 无法在 closeout 时用该工具删除路径行 | fix（carried） | carried（S7）：closeout 执行方式写入 ops 合同；具体方式由 Human 在 closeout 前另定（[H7] 第 2 节） |
| R2S5-07 | Note | 环境披露漏记 15:06 的 4 个 stdlib `.pyc` | accept | [H7] 第 2 节 Info：完整清单——2026-10-01 15:06 写入 4 个（uv 3.10 / 3.12 各 2 个，`uuid`、`platform`，来自本地测试 import），15:18 `pip list` 写入 409 个（3.10 204 个、3.12 205 个）；均为字节码缓存，无安装。S6 起环境检查一律 `-B`，并按时间段列出 `.pyc` 与非 `.pyc` 写入（R2 实施证据 S6 节） |
| R2S5-08 | Note | AUTH 生命周期迁移无机器可核对规则 | fix（carried） | carried（S7）：写入 ops 合同（[H7] 第 2 节） |
| R2S5-09 | Note | 删除前身份比对后 `rmtree` 按路径打开，残余竞态窗口 | fix（carried） | carried（E-1 修复批）（[H7] 第 2 节） |
| R2S5-10 | Note | S6 承接清单（第 11 节 1–8） | fix | fix now：本 S6 PR——S5 checks / runs 补记、RES-14 `pr_ref`、RES-14 按 T1 删除（`before` = `3db47c2…`）与写回、`current_phase` 同步、`kos_lease.py` 纳入 tool guard（`tests/test_kos_lease.py::ToolGuardTests`）、open 计数、环境清单写全。第 3 项“T3 在 2026-10-02 15:39:30 前”未满足，已由 REC-1（PR #24，T5 处置 [H6]）记录与补做 |

### Quality（S5-Q-01..S5-Q-09）

| ID | 严重度 | 摘要 | 处置 | 落点 |
|---|---|---|---|---|
| S5-Q-01 | Medium | 删除路径守卫测试缺口（19 个有意义的存活变异） | fix（carried） | carried（E-1 修复批）：[H7] E-1 默认（(i) S6 照常进行；(ii) `--apply` 禁令立即生效；(iii) 补测试随合并修复 AUTH）。按 D-13 (a)，本处置记录落库后 R2 AUTH 对 S6 merge 不再为 `UNKNOWN` |
| S5-Q-02 | Low | worktree 只做 fake git 测试；分支删除前不重核检出状态 | fix（carried） | carried（E-1 修复批）：删除前复核与真实检出状态测试；[H7] E-3（Human 确认）：“不建 worktree”包括 fixture 与临时目录，worktree 场景继续只用 fake git runner，测试缺口按此接受 |
| S5-Q-03 | Low | RES-14 登记时无 `pr_ref`，未披露 | fix | fix now：同 R2S5-03；`--consistency` 检查 `pr_merge` 行带 `pr_ref` 列入 E-1 修复批。S6 的 RES-16 在 PR 内写入 `pr_ref.number`（Assignment History S6 条目） |
| S5-Q-04 | Info | 环境检查时 `pip list` 写入字节码缓存（409 + 4） | accept | [H7] 第 2 节 Info：不是安装，无需清理；同 R2S5-07 |
| S5-Q-05 | Info | fetch / 快照失败时 receipt 为 null（fail-closed，但不合设计字面） | fix（carried） | carried（E-1 修复批）（[H7] 第 2 节） |
| S5-Q-06 | Info | `kos_cleanup.py` mode 100644 | fix（carried） | carried（E-1 修复批）：改为 755（[H7] 第 2 节）；S6 新增的 `scripts/kos_lease.py` 以 100755 提交 |
| S5-Q-07 | Info | 把“3.13 由 D-A 追认”扩大到 S5 | accept（Human） | [H7] E-2（Human 追认）：S5 到 S9 每一步接受“托管 3.10 / 3.12 + 本地 3.13 验证”，每步在记录中标明偏差，不再逐步追认。措辞按建议更正为“phase doc 不要求托管 3.13，由本地 3.13 覆盖”（Assignment History S6 条目） |
| S5-Q-08 | Info | `--registration --branch origin/<b>` 不带 `--branch-ref` 误报 `registered_late` | fix（carried） | carried（E-1 修复批）（[H7] 第 2 节）；S6 的 `--registration` 用本地分支名 |
| S5-Q-09 | Info | `kos_workspace.py` S5 段在 import 时改写码表 | fix（carried） | carried（S7）：与 S3-Q-05 / R2S4-09 一起由 V-REG-1 处理（[H7] 第 2 节）；S6 段同样只追加并带碰撞检查 |

### 对上文条目的补注（不改原行）

- **[H7] 第 0 节（对 1442 处置的更正）：** “§6 追加 9”中按 [H5] D-E、D-F 标为 carried（S7）的**代码修复**部分改记为 **carried，待 E-1 的合并修复 AUTH**：R2S4-01、S4-Q-02、
  S3-Q-02 剩余盲点（`--registration` 少报的根因处理：`--full-tree` 与全程缺路径）、S3-Q-04 代码部分（`prior_token` 保留）、S3-Q-06（`scripts/kos_ledger_check.py` docstring）。
  其中的文档、登记表部分仍由 S7 承接。
- **提请注意（不改去向）：** “§6 追加 9”中按 [H5] 第 2 节归 S7 的 R2S4-05、R2S4-06、R2S4-09、S4-Q-04、S4-Q-07 同样涉及 S7 文件列以外的代码或测试
  （`scripts/kos_plan_check.py`、`scripts/kos_ledger_check.py`、`scripts/kos_workspace.py` 及其测试）；[H7] 第 0 节只点名 D-E / D-F，本补注不改这些项的去向，提请在 E-1 合并修复
  Decision + AUTH 起草时一并裁定。
- **E-1 修复批追加一项（Executor 观察，非新 finding）：** box 于 2026-10-01 18:18:39 重启后 `/tmp`（overlayfs）对普通文件与目录报告不同的 `st_dev`，`tests/test_kos_cleanup.py` 在默认
  `TMPDIR` 下有 20 个失败（全部 `virtual_or_foreign_mount`，pristine `main` 上相同）；测试依赖真实 `lstat`，对宿主文件系统不封闭。S6 不改 S5 测试，本地以 `TMPDIR=/dev/shm/…` 运行并记为偏差；
  测试封闭性（例如注入 `st_dev` 或在 fixture 中固定设备）列入 E-1 修复批。

### 计数

- 本节共 19 项（Architecture 10：Minor 3、Note 7；Quality 9：Medium 1、Low 2、Info 6）。处置：`fix` 16——fix now 3 项（R2S5-03、R2S5-10、S5-Q-03），carried（E-1 修复批）9 项
  （R2S5-01、R2S5-02、R2S5-04、R2S5-09、S5-Q-01、S5-Q-02、S5-Q-05、S5-Q-06、S5-Q-08），carried（S7）4 项（R2S5-05、R2S5-06、R2S5-08、S5-Q-09）；`accept` 3 项（R2S5-07、S5-Q-04、
  S5-Q-07；S5-Q-07 为 Human 在 [H7] E-2 的裁定）；无 `tech_debt`。
- 两条 lane 全部 finding（161 + 19 = **180** 个 ID）中未按 M-03 处置完毕的数目为 **0**，phase doc §7.4 第 9 项满足（核对见 Assignment History S6 条目与 R2 实施证据 S6 节）。

## §6 追加 11：R2 S6 合并后核验 finding 的处置（2026-10-03 追加；FIX-1）

> 本节在记录末尾**追加**（上文含“§6 追加 10”均未改，行号不变）。依据：R2 S6 合并后核验记录
> [Architecture](KOS-WORKSPACE-001-R2-S6-verification-architecture.md)（R2S6-01..11，sha256 `663c26df82eb20c2d88f66a56faa67aca7a958fda0c91e6148d2df408b4956c6`）与
> [Quality](KOS-WORKSPACE-001-R2-S6-verification-quality.md)（S6-Q-01..08，sha256 `1a9f8c6e9411fbbb32110006c4242992db04f0e06fd59a6fbd5ad6392b6d934e`）；
> Human 2026-10-03 11:53 Asia/Shanghai（聊天时间戳，+08:00）逐字确认（「确认 S6 findings 处置 `2026-10-02-2348-S6-findings-disposition.md`，sha256 `1345291cdbe97005f55dd358295aee0c5edb193cb64a44a423c3a90a6a5d13c5`，按默认处置 G-1 至 G-6。确认 E-1 合并修复 Decision 与 AUTH 原文 `2026-10-02-2348-E1-fix-Decision-AUTH.md`，sha256 `71c9f486341d481666af677d40ce630c5303033fe08e3d0e3792724bf560b82c`，按各节默认（放置 (a)；选项 L、P、A 纳入；第 3 节按默认）。开始 FIX-1；分支处理：FIX-1 PR 按 T1 用 git push origin --delete 删除 RES-16（核对 before=bc4481d），合并时保留 FIX-1 分支。」）
> 的原文 [`human-seen/2026-10-02-2348-S6-findings-disposition.md`](../product-decisions/human-seen/2026-10-02-2348-S6-findings-disposition.md)（下称 [S6D]；G-1..G-6 取默认，第 2 节直接处置，
> 第 4 节下一步事项）与 [`human-seen/2026-10-02-2348-E1-fix-Decision-AUTH.md`](../product-decisions/human-seen/2026-10-02-2348-E1-fix-Decision-AUTH.md)（下称 [E1]；放置 (a)，选项 L、P、A 纳入，第 3 节默认）。
> 严重度按报告原文。“carried（E-1 修复批）”的执行载体为 [E1] 签发的 `AUTH-KOS-WORKSPACE-001-R2-E1-FIX` 与子步骤 FIX-1（本 PR）；“carried（S7）”指由 S7 在其文件列内承接；“fix（下一个 PR）”即本 FIX-1 PR。
> 各 carried 项在本 PR 中的实际完成情况，在本 PR 末尾另行追加补注（本节各行不改）。

### Architecture（R2S6-01..R2S6-11）

| ID | 严重度 | 摘要 | 处置 | 落点 |
|---|---|---|---|---|
| R2S6-01 | Minor | base 设备保护只看操作者传入的 `--base-env-id`，不从记录解析 | fix（carried） | carried（E-1 修复批）：[S6D] G-2 默认；[E1] 选项 L 纳入（第 2.3 节）。修复合并之前禁止接入任何真实 adapter |
| R2S6-02 | Minor | 时钟回拨时 `renew` / `accept-transfer` 抛出未捕获的 `RuntimeError`（exit 1、无 JSON） | fix（carried） | carried（E-1 修复批）：同 R2S6-01（[E1] 第 2.3 节，既有 exit-2 token `lease_file_invalid`） |
| R2S6-03 | Note | 未来时间的 lease 结构有效，永不过期、不可回收 | fix（carried） | carried（S7）：[S6D] G-6 默认，`ops/workspace-resources.md` lease 章节写为已知限制，代码不改 |
| R2S6-04 | Note | owner 元组由调用方自报，不是认证 | fix（carried） | carried（S7）：[S6D] G-6 默认，lease 章节写明威胁模型 |
| R2S6-05 | Note | 上级路径 symlink 不查；`op` 读 lease 不加 `flock`；无目录 `fsync` | fix（carried） | carried（S7）：[S6D] G-6 默认，写为已知限制，代码不改 |
| R2S6-06 | Minor | R2S4-05 / 06 / 09、S4-Q-04 / 07 记为“归 S7”却要改 S7 文件列以外的代码或测试 | fix（carried） | 按 [E1] 第 3 节裁定：R2S4-05、R2S4-06 的 `kos_ledger_check.py` 部分与 R2S4-09、S4-Q-07、S4-Q-04 U8 并入 FIX-1；S4-Q-04 P4 / P5 经选项 P 只追加测试并入 FIX-1；R2S4-05 的 `kos_workspace.py` 部分与 R2S4-06 的码表映射 carried（FIX-2） |
| R2S6-07 | Note | RES-15 在 PR #24 内没有写 `pr_ref.number` | accept | [S6D] 第 2 节：只记录（S6 删除前已补齐）；流程规则：record-only PR 同样在 PR 内写 `pr_ref.number`；`--consistency` 检查 `pr_merge` 行带 `pr_ref` 在 E-1 修复批（[E1] 第 2.2 节） |
| R2S6-08 | Note | `test_kos_cleanup` 对宿主文件系统不封闭（overlay `/tmp` 下 20 个失败） | fix（carried） | carried（E-1 修复批）：[S6D] G-3 默认，[E1] 第 2.1 节（fixture 注入 `st_dev`，工具判定不放宽）；修复合并前本地测试以可执行目录 + tmpfs `TMPDIR` 运行 |
| R2S6-09 | Note | 环境清单未覆盖其他会话的写入（`/tmp/cdpvenv`、`~/.cache/pip`） | fix | fix（本 PR 起）：[S6D] 第 2 节口径，自 2026-10-02 22:28 起算，区分 root 与 box 用户写入（R2 实施证据 FIX-1 节） |
| R2S6-10 | Note | History 中 [H7]（21:54）条目排在 22:20 条目之后 | fix | fix（本 PR）：Assignment History 追加时序说明，原条目不改（[S6D] 第 2 节） |
| R2S6-11 | Note | S7 承接清单 | fix | fix：并入 [S6D] 第 4 节（本 PR 执行其中非“只属 S7”的各项） |

### Quality（S6-Q-01..S6-Q-08）

| ID | 严重度 | 摘要 | 处置 | 落点 |
|---|---|---|---|---|
| S6-Q-01 | Medium | 执行方 S6 变异证据失效（副本在 noexec `/dev/shm`，未跑对照，未披露） | accept | [S6D] G-1 默认：认定为 Executor 的披露失误（证据流程问题），登记为 Executor 未披露偏差，不升级为安全违规；本 PR 按只追加方式更正证据并重跑 38 个变异（未变异对照先行，结果见 R2 实施证据 FIX-1 节）；M26 的补测试归 E-1 修复批（[E1] 第 2.3 节）；今后所有变异运行先跑未变异对照 |
| S6-Q-02 | Low | lease 守卫 13 个有意义的存活变异（另加 M26） | fix（carried） | carried（E-1 修复批）：[S6D] G-2 默认；[E1] 选项 L 纳入（第 2.3 节） |
| S6-Q-03 | Low | 时钟回拨异常未处理；`hold` 中不 release | fix（carried） | carried（E-1 修复批）：同 R2S6-02 |
| S6-Q-04 | Low | overlay 主机上 `test_kos_cleanup` 不封闭，`kos_cleanup` fail-closed 误报 | fix（carried） | carried（E-1 修复批）：同 R2S6-08（[S6D] G-3）；S7 ops 合同写明 overlay / xino 的已知误报。按 D-13 (a)，本处置记录落库后 R2 AUTH 对下一次 merge 不再为 `UNKNOWN` |
| S6-Q-05 | Info | `--registration` 依赖本地 `main` | fix（carried） | carried（E-1 修复批）：[S6D] G-4 默认，[E1] 第 2.2 节；修复合并前判读一律显式传 `--default-branch origin/main`。D-13 (a) 同上 |
| S6-Q-06 | Info | lease owner 身份由调用方自报 | fix（carried） | carried（S7）：同 R2S6-04（[S6D] G-6） |
| S6-Q-07 | Info | 记录时序与文件命名 | fix | fix（本 PR）：同 R2S6-10；human-seen 文件以起草（写入）时刻命名，`2026-10-02-2205-T5-…md` 的名称与其 mtime（21:56）、确认时刻（22:02）不一致，如实注明，不改文件名与字节 |
| S6-Q-08 | Info | 2026-10-01 15:39 之后 box 上的非执行方写入 | fix | fix（本 PR 起）：同 R2S6-09；归属由 Orchestrator 或 Human 认定，清单本身不归责 |

### 计数

- 本节共 19 项（Architecture 11：Minor 3、Note 8；Quality 8：Medium 1、Low 3、Info 4）。处置（[S6D] 第 3 节）：carried（E-1 修复批）7 项（R2S6-01、R2S6-02、R2S6-08、S6-Q-02、S6-Q-03、S6-Q-04、
  S6-Q-05）；按 [E1] 第 3 节裁定 1 项（R2S6-06）；carried（S7）4 项（R2S6-03、R2S6-04、R2S6-05、S6-Q-06）；fix（本 PR 的记录与流程）5 项（R2S6-09、R2S6-10、R2S6-11、S6-Q-07、S6-Q-08）；
  `accept` 2 项（R2S6-07；S6-Q-01，附只追加更正与 M26 carried）；无 `tech_debt`。
- 两条 lane 全部 finding（180 + 19 = **199** 个 ID）中未按 M-03 处置完毕的数目为 **0**，phase doc §7.4 第 9 项满足（核对见 Assignment History FIX-1 条目与 R2 实施证据 FIX-1 节）。

### FIX-1 补注（2026-10-03，PR #26；只追加）

[E1] 第 2 节各项在 FIX-1 中的结果（详见 R2 实施证据 FIX-1 节第 4–6 小节）：

| ID | FIX-1 结果 |
|---|---|
| R2S5-01、S5-Q-01、S5-Q-02、R2S5-09、S5-Q-05、S5-Q-06 | done（S5-Q-01 的 19 个变异全部被杀死；对照通过） |
| R2S5-02 | 部分 done（`--host`、`--task-root` 绑定 AUTH）；`--trigger` / `--closeout` 绑定与 receipt 记录仍 carried（需记录字段或 schema 变更，后续 Decision） |
| R2S5-04 | 仍 carried（Profile schema 无 fstype 字段，需 schema 变更；按 [E1] 第 2 节停止） |
| S6-Q-04、R2S6-08 | done（测试注入 `st_dev`；overlay `/tmp` 与 tmpfs 下均通过） |
| R2S4-01、S4-Q-02、S3-Q-02 剩余盲点、S3-Q-04（代码）、S3-Q-06、S5-Q-08、S6-Q-05、R2S4-05（klc）、R2S4-06（klc）、R2S4-09、S4-Q-07、S4-Q-04 U8 | done |
| R2S5-03 / S5-Q-03 / R2S6-07 的工具部分 | done（`--consistency` 检查 `pr_ref`） |
| R2S6-01 | done；Profile 部分为已知限制（Profile 无 base 设备字段） |
| R2S6-02、S6-Q-03、S6-Q-02、S6-Q-01 M26 | done（13 个变异与 M26 全部被杀死） |
| S4-Q-04 P4 / P5 | done（只追加测试，两个变异被杀死，未揭示缺陷） |

FIX-1 不新增 finding ID；199 个 ID 中 open 仍为 **0**。上表中仍 carried 的部分由 FIX-1 合并后的两条 lane 复核与后续 Decision 承接。

## §6 追加 12：R2 FIX-1 合并后核验 finding 的处置（2026-10-03 追加；S7）

> 本节在记录末尾**追加**（上文含“§6 追加 11”及其 FIX-1 补注均未改，行号不变）。依据：R2 FIX-1 合并后核验记录
> [Architecture](KOS-WORKSPACE-001-R2-FIX-1-verification-architecture.md)（R2F1-01..09，sha256 `83753cf5c86d678ccd5e0f8170d6dbd813be1a16604e47bcbe6754f82807dde6`）与
> [Quality](KOS-WORKSPACE-001-R2-FIX-1-verification-quality.md)（FIX1-Q-01..08，sha256 `4371f05fec905da275727c9f11d219fa1a4d712cdf15b506c9177dbc8866b61c`）；
> Human 2026-10-03 14:43 Asia/Shanghai（聊天时间戳，+08:00）逐字确认（「确认 FIX-1 findings 处置 `2026-10-03-1329-FIX1-findings-disposition.md`，sha256 `a1f7499ffdec53dbb1d8056032e1c697e8c11d584526f0653470161bb4a50697`，按各节默认（G-1 (a)；G-2 已知限制；G-3 载体为 FIX-2；G-4 追认 B9；G-5 已知限制）。开始 S7；分支处理：S7 PR 首推全绿且 open 为 0 后，按 T1 用 git push origin --delete 删除 RES-17（核对 before=9f9f56e），合并时保留 S7 分支。」）
> 的原文 [`human-seen/2026-10-03-1329-FIX1-findings-disposition.md`](../product-decisions/human-seen/2026-10-03-1329-FIX1-findings-disposition.md)（下称 [F1D]；G-1..G-5 取默认，第 2 节直接处置，
> 第 4 节下一步事项，第 5 节 S7 Entry，第 6 节分支处理）。严重度按报告原文。“FIX-2”指 [E1] 第 3 节规划、经 [F1D] G-3 扩大载体范围的后续 Decision + AUTH（尚未起草、未签发；[F1D] 只点名载体，不授权任何代码改动）；
> “S7 合同”指本 PR 新增的 `ops/workspace-resources.md`（L-01 / L-02）与 `ops/planning-lifecycle.md`（F-01）；“登记表”指 `ops/contract-registry.md`。

### Architecture（R2F1-01..R2F1-09）

| ID | 严重度 | 摘要 | 处置 | 落点 |
|---|---|---|---|---|
| R2F1-01 | Minor | R2S5-02 的 `--trigger` / `--closeout` 只回显，不 fail-closed；carry 超出 [E1] 字面 | accept（已知限制，偏差）+ carried（FIX-2） | [F1D] G-1 (a)：追认为已知限制，并作为对 [E1] 字面的偏差记录（D-13 (a)）；R2S5-02 保持“部分完成”；“`--trigger` / `--closeout` 由记录推出、无法推出时 exit 2”与 R2S5-04 为解除 `kos_cleanup --apply` 禁令的前置条件；S7 合同写明 |
| R2F1-02 | Minor | clone 守卫三种绕过；`GIT_*` 环境继承 | accept（已知限制）+ carried（FIX-2） | [F1D] G-2：`--apply` 禁令解除前置条件；S7 合同写明三种绕过与 `GIT_*` 继承 |
| R2F1-03 | Minor | lease base 集合残余：无 `--assignment-id` 的非破坏性操作；伪造 Assignment 可 erase base | accept（已知限制）+ carried（FIX-2） | [F1D] G-2：真实 adapter 禁令解除前置条件；S7 合同写明 |
| R2F1-04 | Minor | carried 项没有载体与 owner | fix（载体裁定） | [F1D] G-3：载体 FIX-2（owner：Orchestrator 起草、Human 确认；目标步骤：S7 登记表完成后、S10 前；守卫：FIX-2 合并且两条 lane 复核完成前两项禁令不得解除，解除仍须 Human 另签授权） |
| R2F1-05 | Note | 回拨与内部异常都映射为 `lease_file_invalid` | fix（record）+ carried（FIX-2） | [F1D] 第 2 节：S7 合同与登记表写明 KOS3204 的三种来源与 `message` 前缀约定；专用 exit-2 token 的评估归 FIX-2，经 V-REG-1 登记 |
| R2F1-06 | Note | allowlist 行约束靠人工；新 guard “完整集合”不准确 | fix（record）+ carried（FIX-2） | [F1D] 第 2 节：S7 合同注明 FIX-1 行的 `authorization_ref` 只是注释、“测试只插入”“allowlist 只加一行”靠 §7.4 人工核对；guard 改写归 FIX-2 |
| R2F1-07 | Note | B9 修复的范围解释未写入 History | accept（追认，偏差） | [F1D] G-4：追认为 [E1] §2.1 S5-Q-01 行授权范围内的 fail-closed 收窄，按 D-13 (a) 记为偏差；Assignment History S7 条目追加范围解释 |
| R2F1-08 | Note | klc 依赖冻结文件私有方法 `_extract_record` | fix（record）+ carried（FIX-2） | [F1D] 第 2 节：提为共享库公开函数并加 guard 测试，与 R2S4-05 的 KW 部分同批 |
| R2F1-09 | Note | S7 承接清单 | fix | 并入 [F1D] 第 4、5 节（本 PR 执行） |

### Quality（FIX1-Q-01..FIX1-Q-08）

| ID | 严重度 | 摘要 | 处置 | 落点 |
|---|---|---|---|---|
| FIX1-Q-01 | Low | 本 lane 独立变异 20 个有意义存活 | accept（已知限制）+ carried（FIX-2） | [F1D] G-3：FIX-2 优先 QL14、QL15、QB4c、QH6；清理工具相关项为 `--apply` 禁令解除前置条件 |
| FIX1-Q-02 | Low | B9 代码修复不在 AUTH scope (1) 枚举中 | accept（追认，偏差） | [F1D] G-4（同 R2F1-07）；今后 AUTH 草案在 scope 字符串中显式写入“测试揭示缺陷时的 fail-closed 修复” |
| FIX1-Q-03 | Info | lease token 守卫被绕开，新守卫覆盖不全 | fix（record）+ carried（FIX-2） | 登记表注明 kos-sim 转发记录加载类 token；守卫按实际发出的 token 枚举归 FIX-2 |
| FIX1-Q-04 | Info | base 设备上的非破坏性非读操作 | accept（已知限制）+ carried（FIX-2） | 同 R2F1-03 |
| FIX1-Q-05 | Info | 环境清单被截断 | fix（流程） | S7 起不截断，root 与 box 用户分列，apt / dpkg 日志 mtime 单列（R2 实施证据 S7 节） |
| FIX1-Q-06 | Info | Next handoff 悬空引用；合并后过时文本 | fix | 本 PR 只追加更正（Assignment History S7 条目；Current Status 同步） |
| FIX1-Q-07 | Info | RES-17 `created_at` PR 内改写，`--registration` 看不到 | accept（已知限制）+ carried（FIX-2） | [F1D] G-5：S7 合同写明 T0 时允许的 `created_at` 更正方式与工具不报告分支内改写；工具侧“只报不拦”归 FIX-2 |
| FIX1-Q-08 | Info | 代码提交没有单独 CI | accept | [F1D] 第 2 节流程说明：今后每个代码提交都应落在跑过 CI 的推送 head 上，否则在披露中写明 |

### 计数

- 本节共 17 项（Architecture 9：Minor 4、Note 5；Quality 8：Low 2、Info 6）。处置（[F1D] 第 3 节）：已知限制 + carried（FIX-2）5 项（R2F1-01、R2F1-02、R2F1-03、FIX1-Q-01、FIX1-Q-04）；
  载体裁定 1 项（R2F1-04）；追认为偏差 2 项（FIX1-Q-02、R2F1-07）；已知限制 + 工具侧 carried 1 项（FIX1-Q-07）；record（S7 落地，部分 carried FIX-2）4 项（R2F1-05、R2F1-06、R2F1-08、FIX1-Q-03）；
  fix（S7 的记录与流程）3 项（R2F1-09、FIX1-Q-05、FIX1-Q-06）；`accept`（只记录）1 项（FIX1-Q-08）；无 `tech_debt`。
- 两条 lane 全部 finding（199 + 17 = **216** 个 ID）中未按 M-03 处置完毕的数目为 **0**，phase doc §7.4 第 9 项满足（核对见 Assignment History S7 条目与 R2 实施证据 S7 节）。按 D-13 (a)，
  FIX1-Q-01、02、06、07 与 R2F1-01、02、07、08 已处置，R2 AUTH 对下一次 merge 不再为 `UNKNOWN`。

## §6 追加 13：R2 S7 合并后核验 finding 的处置（2026-10-03 追加；S8）

> 本节在记录末尾**追加**（上文含“§6 追加 12”均未改，行号不变）。依据：R2 S7 合并后核验记录
> [Architecture](KOS-WORKSPACE-001-R2-S7-verification-architecture.md)（R2S7-01..07，sha256 `716c48feaf23aae58c83ef215e573e163b18a40160ebe20a8a5a6e3a4e5fd501`）与
> [Quality](KOS-WORKSPACE-001-R2-S7-verification-quality.md)（S7-Q-01..06，sha256 `748325f052836cf05e8c2cd62a884fb2bd1b479cb7ac93221fe50da230079124`）；
> Human 2026-10-03 22:24 Asia/Shanghai（聊天时间戳，+08:00）逐字确认（「确认 S7 findings 处置 `2026-10-03-1618-S7-findings-disposition.md`，sha256 `46c047e0048217cb0d1642a416709fb01053d6a92aff893e153957d21a6b8b19`，按各节默认（G-1 载体为 FIX-2；G-2 FIX-2 单列 schema 项；G-3 FIX-2 单列 D-7 项；G-4 追认为偏差）。开始 S8；分支处理：S8 PR 首推全绿且 open 为 0 后，按 T1 用 git push origin --delete 删除 RES-18（核对 before=7e48532），合并时保留 S8 分支（RES-19）。」）
> 的原文 [`human-seen/2026-10-03-1618-S7-findings-disposition.md`](../product-decisions/human-seen/2026-10-03-1618-S7-findings-disposition.md)（下称 [S7D]；G-1..G-4 取默认，第 2 节直接处置，
> 第 4 节下一步事项，第 5 节 S8 Entry，第 6 节分支处理）。严重度按报告原文。“FIX-2”指 [F1D] G-3 点名、经 [S7D] G-1..G-3 再扩大范围的后续 Decision + AUTH（尚未起草、未签发；[S7D] 只点名载体，不授权任何改动）；
> WR / PL / CR / TR = `ops/workspace-resources.md` / `ops/planning-lifecycle.md` / `ops/contract-registry.md` / `tests/test_kos_contract_registry.py`。

### Architecture（R2S7-01..R2S7-07）

| ID | 严重度 | 摘要 | 处置 | 落点 |
|---|---|---|---|---|
| R2S7-01 | Minor | WR 规范正文缺 FIX-1 的 clone 行 git 状态守卫与 lease base 集合解析；已知限制表引用正文未定义的守卫 | 载体裁定（FIX-2；D-13 (a)） | [S7D] G-1：FIX-2 scope 加 WR（第 3.2 节补 clone 行守卫、第 6.3 节补 base 集合解析与失败语义）；S8 不改 `ops/`；FIX-2 合并前以实现为准（代码比合同严格），两项禁令兜底 |
| R2S7-02 | Note | PL 第九节把 D-9 (a) 命名规则放宽为“呈现或起草写入时刻”，未注明来源 | accept（追认，偏差） | [S7D] G-4：追认为按 [S6D] R2S6-10 / S6-Q-07 的推广，按 D-13 (a) 记为偏差；S8 History 补来源引用；PL 来源注明随 FIX-2 的 `ops/` 更正（若 FIX-2 不含 PL，只记 History）；今后此类推广先列入 Decision |
| R2S7-03 | Note | R2S6-01 Profile 部分去向不一致（AUTH E1-fix 追加段写 FIX-2，WR:301 写已知限制） | 载体裁定（FIX-2 单列 schema 项） | [S7D] G-2：FIX-2 草案单列“是否给 Profile 加 base 设备字段”，由 Human 决定，不加则保持已知限制；S8 History 追加更正；WR:301 更正在 FIX-2；AUTH 文件不改 |
| R2S7-04 | Note | D-7 `docs/project-adaptation.md` 最小澄清无载体；AS:461 过时 | 载体裁定（FIX-2 单列 D-7 项） | [S7D] G-3：FIX-2 草案单列 D-7 最小澄清（L40 `kos.release-evidence` namespace 示例），须 Human 逐字明示 D-7 确认；owner：Orchestrator 起草、Human 确认；目标步骤 S10 前；S8 同步 AS:461（只追加）并在 Residuals 记为待处理项、列入 R-b 核对清单；S9 `README.md` 的 D-7 另行确认 |
| R2S7-05 | Note | 任务内 finding ID 写进 ops 规范正文 | record | [S7D] 第 2 节：合同离开 proposed（R5）前把 WR 第七节与 PL 第十一节改为 non-normative“参考实现状态”附录；FIX-2（若顺带）或 R5 承接 |
| R2S7-06 | Note | WR / CR 最终 sha 未记录；TR sha 缩写错；`updated_at` 晚于提交时刻 | fix（S8 只追加更正） | Assignment History S8 条目：`b0b560c` 上 WR `bed68790…06ee8559`（339 行）、CR `28bcd5af…015cd0f1`（287 行）、TR `1bfcb6f5…162abc4a`；`8f76e9b` 的 15:00:00 为执行方预填、未校验；今后 `updated_at` 不晚于提交时刻 |
| R2S7-07 | Note | S8 承接清单 | fix | 并入 [S7D] 第 4、5、6 节（本 PR 执行） |

### Quality（S7-Q-01..S7-Q-06）

| ID | 严重度 | 摘要 | 处置 | 落点 |
|---|---|---|---|---|
| S7-Q-01 | Low | WR:306 把 FIX1-Q-01 前置条件弱化为“G-3”，优先项描述不准 | 载体裁定（FIX-2；D-13 (a)） | [S7D] G-1：FIX-2 更正 WR:306；S8 History 写明以 [F1D] 第 3 节表为准：解除 `--apply` 禁令前，FIX1-Q-01 中清理工具相关的 9 个存活变异（含 QB4c、QH6）须已杀死；lease 相关项（含 QL14、QL15）为解除真实 adapter 禁令的前置条件 |
| S7-Q-02 | Info | CR 称 kos-sim 转发 KOS3418，`kos_lease.py:572` 已过滤 | 载体裁定（FIX-2） | [S7D] G-1：CR 转发说明改为 4 个 token（KOS3419、3401、3402、3403）并调整 TR，与 R2F1-06 守卫改写同批 |
| S7-Q-03 | Info | TR 不断言登记表“合同 / 步骤”列 | 载体裁定（FIX-2，可选） | [S7D] G-1：TR 补列断言与退出码严格匹配 |
| S7-Q-04 | Info | 本地测试 / 变异不在最终 head；环境窗口早于合并 | accept（流程说明） | [S7D] 第 2 节：Quality 已在 `b0b560c` 复现；S8 起测试与变异在最终 head 上跑并记 head 与 `dirty=0`，环境清单覆盖到 merge |
| S7-Q-05 | Info | RES-18 `created_at` PR 内更正，`--registration` 看不到 | accept（已知限制，D-13 (a)） | [F1D] G-5 再现；S8 删除 RES-18 时在写回中注明 T0 更正（`executor_clock` 14:49:50 → `platform_event` 14:57:26，activity `45322993634`）；工具侧 FIX-2 |
| S7-Q-06 | Info | 合并后状态文本过时；WR:305 `op` 行承接方写“R5” | fix（记录部分，S8）+ 载体裁定（`ops/` 部分，FIX-2） | 记录部分：Assignment 状态同步与 RES-18 `pr_ref`（本 PR）；WR:305 改为“已知限制（承接：R5）”归 FIX-2（G-1） |

### 计数

- 本节共 13 项（Architecture 7：Minor 1、Note 6；Quality 6：Low 1、Info 5）。处置（[S7D] 第 3 节）：载体裁定（FIX-2，`ops/` 与 TR 更正）5 项（R2S7-01、S7-Q-01、S7-Q-02、S7-Q-03、R2S7-03）；
  载体裁定（D-7 单列项）1 项（R2S7-04）；追认为偏差 1 项（R2S7-02）；已知限制 1 项（S7-Q-05）；record 1 项（R2S7-05）；fix（S8 的记录与流程）3 项（R2S7-06、S7-Q-06、R2S7-07）；accept（流程说明）1 项（S7-Q-04）；无 `tech_debt`。
- 两条 lane 全部 finding（216 + 13 = **229** 个 ID）中未按 M-03 处置完毕的数目为 **0**，phase doc §7.4 第 9 项满足（核对见 Assignment History S8 条目与 R2 实施证据 S8 节）。按 D-13 (a)，
  R2S7-01、S7-Q-01、S7-Q-05 已处置，R2 AUTH 对下一次 merge 不再为 `UNKNOWN`。
- S8 开工后 Human 2026-10-03 22:30 +08:00 的 V-COV-1 裁定（[`human-seen/2026-10-03-2230-S8-VCOV1-ruling.md`](../product-decisions/human-seen/2026-10-03-2230-S8-VCOV1-ruling.md)，选 A）是对 [S7D] 第 4 节第 6 项 / 第 5 节“`test_kos_vrow_coverage.py` 只加全量相等断言”的范围裁定，
  按 D-13 (a) 记为偏差（见 Assignment History S8 条目）；不新增 finding ID。

## §6 追加 14：R2 S8 合并后核验 finding 的处置（2026-10-04 追加；S9）

> 本节在记录末尾**追加**（上文含“§6 追加 13”均未改，行号不变）。依据：R2 S8 合并后核验记录
> [Architecture](KOS-WORKSPACE-001-R2-S8-verification-architecture.md)（R2S8-01..06，sha256 `574f38c091c6523af82a4f89416e72f55399ec73a0cdab5485ab4d9d0d7991ca`）与
> [Quality](KOS-WORKSPACE-001-R2-S8-verification-quality.md)（S8-Q-01..07，sha256 `5de9e3b20cbb97e7435bb517504cab4cb0c7751e036a1ed0d0412dd904d6877d`），以及 Orchestrator 披露的 S8-ORC-01；
> Human 2026-10-04 12:05 Asia/Shanghai（聊天时间戳，+08:00）逐字确认（「确认 S8 findings 处置 `2026-10-03-2341-S8-findings-disposition.md`，sha256 `d0f5f914fa20f9c533b0cf75dda6c167dc3a16906ab464e1acf50b4d3922e28c`，各项按默认。开始 S9；分支处理按第 6 节：首推全绿且 open 为 0 后按 T1 删除 RES-19（核对 before=a0a1b3c），合并时保留 S9 分支（RES-20）。」）
> 的原文 [`human-seen/2026-10-03-2341-S8-findings-disposition.md`](../product-decisions/human-seen/2026-10-03-2341-S8-findings-disposition.md)（下称 [S8D]；G-1..G-5 取默认，第 2 节直接处置，
> 第 4 节下一步事项，第 5 节 S9 Entry，第 6 节分支处理）。严重度按报告原文。“FIX-2”指 [F1D] G-3 点名、经 [S7D] G-1..G-3 与 [S8D] G-1..G-4 再扩大范围的后续 Decision + AUTH（草案已起草、未经 Human 确认、未签发；[S8D] 只点名载体，不授权任何改动）；
> AT0 / HS / TP / TS / TV = `templates/docs/assignments/_template.md` / `templates/docs/kos/HANDOFF_SNAPSHOT.md` / `tests/test_portable_ops_contracts.py` / `tests/test_kos_templates_scratch.py` / `tests/test_kos_vrow_coverage.py`。

### Architecture（R2S8-01..R2S8-06）

| ID | 严重度 | 摘要 | 处置 | 落点 |
|---|---|---|---|---|
| R2S8-01 | Minor | AT0 的 L-01 骨架 `pr_ref.number` 为 `null`，不合 schema；S8 测试测不出；R2 内无可改 `templates/` 的步骤 | 载体裁定（FIX-2；D-13 (a)） | [S8D] G-1：FIX-2 scope 单列 AT0（`number` 占位改为整数，L131 措辞更正）与 TP 的骨架 schema 校验断言；FIX-2 合并前为已知限制；S9 不改 `templates/` |
| R2S8-02 | Minor | TP 新类位于 `__main__` 守卫之后，直接脚本运行少跑 5 个且 exit 0；R2S4-09 类别再现 | 追认（偏差，D-13 (a)）+ 载体裁定（FIX-2） | [S8D] G-2：FIX-2 把 TP 的 main guard 移到文件末尾，守卫测试推广到全部 `tests/test_*.py`；FIX-2 合并前任何证据都不以直接脚本运行 TP 的结果为准 |
| R2S8-03 | Note | `has_tests` 偏宽（m13 存活）；“不自引用”守卫无断言；两条额外守卫未获明确授权 | 追认（偏差 (2)）+ 载体裁定（FIX-2） | [S8D] G-3：FIX-2（TV：`has_tests` 限 `TestCase` 子类方法）；S9 History 更正“守卫”措辞（防护由 TV:127 的钉死断言提供） |
| R2S8-04 | Note | HS:13 lease 明细、AT1 delete 示例、lease 绑定段超出 S8 行字面，未记偏差 | 追认（偏差，D-13 (a)） | [S8D] G-4：FIX-2 复核 HS:13（默认改为指针与持有数）；今后超出 V 行字面的模板内容先列为偏差 |
| R2S8-05 | Note | `4052299` 无独立 CI；AS:2252 先于日志引用复跑；P1 机器人评论未记录 | fix（S9 只追加） | Assignment History 2026-10-03 23:10:08 补记条目 |
| R2S8-06 | Note | S9 承接清单 | fix | 并入 [S8D] 第 4、5、6 节（本 PR 执行） |

### Quality（S8-Q-01..S8-Q-07）

| ID | 严重度 | 摘要 | 处置 | 落点 |
|---|---|---|---|---|
| S8-Q-01 | Info | V-COV-1 不断言步骤归属（V12、V13 存活） | 载体裁定（FIX-2） | [S8D] G-3：TV 加 fixture 步骤 → V-ID 映射与 phase doc 步骤列逐项相等的断言 |
| S8-Q-02 | Info | RES-19 首提交 `executor_clock`，PR 内 T0 更正为 `platform_event` | accept（已知限制，D-13 (a)） | [F1D] G-5 再现；工具侧 FIX-2；表述改为“首提交登记，PR 内一次 T0 更正为平台时刻”；S9 分支（RES-20）预先披露 |
| S8-Q-03 | Info | V-TPL-1 只有一项负向对照 | 载体裁定（FIX-2） | [S8D] 第 2 节：TS 参数化负向对照（至少 KOS2436、KOS2293、KOS2290） |
| S8-Q-04 | Info | 追加类位于守卫之后（同 R2S8-02） | 追认（偏差）+ 载体裁定（FIX-2） | 同 R2S8-02 |
| S8-Q-05 | Info | `4052299` 无单独推送与 CI | fix（流程） | [S8D] 第 2 节：S9 起每个提交单独推送并有 CI，或在 History 中预先声明合并推送 |
| S8-Q-06 | Info | 合并后状态字段过时；RES-19 `pr_ref` 未补齐 | fix | Assignment 状态同步与 RES-19 `pr_ref`（本 PR） |
| S8-Q-07 | Info | `referenced_ids` 抽出伪 V-ID “V-CI” | 载体裁定（FIX-2） | [S8D] G-3：TV 正则要求编号后紧跟边界 |

### Orchestrator 披露（S8-ORC-01）

| ID | 严重度 | 摘要 | 处置 | 落点 |
|---|---|---|---|---|
| S8-ORC-01 | 流程 | S8 中三次批准卡片（推送 `24a00d5`、推送 `a0a1b3c`、`gh pr merge 28`）在没有新拦截时预先请求，并复用 23:00 拦截的理由原文 | accept（追认为流程偏差，D-13 (a)；Human 已批准三张卡片） | [S8D] G-5：今后批准重试标志只在对该确切动作的真实拦截之后立即使用，理由为该次拦截原文，不跨动作复用；Assignment History S9 条目 |

### 计数

- 本节共 14 项（Architecture 6：Minor 2、Note 4；Quality 7：Info 7；Orchestrator 披露 1：流程）。处置（[S8D] 第 3 节）：载体裁定（FIX-2）5 项（R2S8-01、R2S8-03（含额外守卫追认）、S8-Q-01、S8-Q-03、S8-Q-07）；
  追认为偏差 + 载体 FIX-2 2 项（R2S8-02、S8-Q-04）；追认为偏差 1 项（R2S8-04，HS:13 由 FIX-2 复核）；已知限制 + 工具侧 FIX-2 1 项（S8-Q-02）；fix（S9 的记录与流程）4 项（R2S8-05、R2S8-06、S8-Q-05、S8-Q-06）；追认为流程偏差 1 项（S8-ORC-01）；无 `tech_debt`。
- **计数核对：** Quality 报告写的 236 = 229 + 7，只计了它自己的 7 个；两份报告合计 229 + 13 = 242；加上 S8-ORC-01 为 229 + 14 = **243**。
- 两条 lane 与 Orchestrator 披露的全部 ID（229 + 14 = **243** 个）中未按 M-03 处置完毕的数目为 **0**，phase doc §7.4 第 9 项满足（核对见 Assignment History S9 条目与 R2 实施证据 S9 节）。按 D-13 (a)，
  R2S8-01、S8-Q-02 已处置，R2 AUTH 对下一次 merge 不再为 `UNKNOWN`。
- Quality 报告第 1 节表格中 vrows fixture S8 行的笔误（写作 `[V-TPL-1, V-COV-1]`，实际 `["V-X-4", "V-TPL-1"]`）不计 ID；落库原字节不改。

## §6 追加 15：R2 S9 合并后核验 finding 的处置（2026-10-04 追加；FIX-2）

> 本节在记录末尾**追加**（上文含“§6 追加 14”均未改，行号不变）。依据：R2 S9 合并后核验记录
> [Architecture](KOS-WORKSPACE-001-R2-S9-verification-architecture.md)（R2S9-01..06，sha256 `39cb9d7751717367924261648d209ca9517bdc104e5455f2c32449dc49cdf484`）与
> [Quality](KOS-WORKSPACE-001-R2-S9-verification-quality.md)（S9-Q-01..06，sha256 `39937ebe034fd3036fee5a51d439453eeff4c0e4ea125a921b648b88574dd30c`）；
> Human 2026-10-04 13:30 Asia/Shanghai（聊天时间戳，+08:00）逐字确认（原话见 Assignment History 13:30 条目）
> 的原文 [`human-seen/2026-10-04-1250-S9-findings-disposition.md`](../product-decisions/human-seen/2026-10-04-1250-S9-findings-disposition.md)（下称 [S9D]；G-1..G-3 取默认，第 2 节直接处置，
> 第 4 节下一步条件，第 5 节 FIX-2 的门与 S10 Entry，第 6 节分支处理）。严重度按报告原文。CL = `CHANGELOG.md`；P = phase doc；WR = `ops/workspace-resources.md`。

### Architecture（R2S9-01..R2S9-06）

| ID | 严重度 | 摘要 | 处置 | 落点 |
|---|---|---|---|---|
| R2S9-01 | Minor | CL:16 称 `kos.*` extension 版本“均为 `1.0-proposed`”，规范值实为 `"1.0"`（WR:28–29）；R2 内没有能改 CL 的步骤 | 载体裁定 | [S9D] G-1：新的 CL-only Decision + AUTH（`PD-` / `AUTH-KOS-WORKSPACE-001-R2-CL-FIX`），在 FIX-2 合并、FIX-2 finding 处置完之后、S10 开始之前起草，另交 Human 逐字确认，在 S10 PR 中执行；之前为已知不准确；须先于任何 tag / Release；FIX-2 不改 CL |
| R2S9-02 | Note | CL 已知限制的指针不完整（WR 第七节已过时；R2S7-01、R2S8-01 未列） | 载体裁定 | 同 R2S9-01（按 FIX-2 合并后的 WR 第七节刷新） |
| R2S9-03 | Note | S9 记录仍写 FIX-2 未确认；Next handoff 未反映放置与 RES-20 的处理 | fix | [S9D] 第 2 节；PR #30 `6455a22` 已追加；规则：确认之后才提交的记录，提交前先核对确认状态 |
| R2S9-04 | Note | AS:2338 的行号失效（应为 AS:2271 / AS:2292）；KOS3414 那次运行的输出未保存 | fix | [S9D] 第 2 节；行号更正在 `3cbb8eb` 中追加；覆盖披露在 Assignment History 13:30 条目；规则：跨提交引用行号一律注明提交，辅助运行用不同文件名 |
| R2S9-05 | Note | P:514“T0 登记含 `pr_ref`”与首提交做法冲突；机器人 P1 待处置 | 长期解释 + 已知限制（D-13 (a)） | [S9D] G-2：同 PR 内满足的长期解释（Assignment History 13:30 条目）；机器人评论 `4176129474` 实质无效、不回复、不立 ID；工具侧 R5 |
| R2S9-06 | Note | 下一步承接清单 | fix | [S9D] 第 4、6 节（FIX-2 PR 执行） |

### Quality（S9-Q-01..S9-Q-06）

| ID | 严重度 | 摘要 | 处置 | 落点 |
|---|---|---|---|---|
| S9-Q-01 | Info | 首提交 KOS3102 的结构性冲突（已 3 次再现，FIX-2 为第 4 次） | 长期解释 + 已知限制（D-13 (a)） | 同 R2S9-05 |
| S9-Q-02 | Info | 第一次辅助 `--branch-delete-check` 的原文被覆盖，未披露 | fix | [S9D] 第 2 节；披露在 Assignment History 13:30 条目；今后用不同文件名 |
| S9-Q-03 | Info | CL 已知限制的指针不含模板项；CI 一行的措辞像是修改既有 workflow | 载体裁定 | 同 R2S9-01；列入 R-b 核对清单 |
| S9-Q-04 | Info（Quality 自查） | 落库的 Quality S8 报告有 4 行空白空行 | fix（流程） | Quality 交付前自查 `grep -n '[[:space:]]$'` 为 0；落库字节不改（两份 S9 报告为 0） |
| S9-Q-05 | Info | 合并后状态与 RES-20 `pr_ref` 滞后 | fix | [S9D] 第 4、6 节；`6455a22` 已追加 |
| S9-Q-06 | Info | 有界类别已用 12 / 15，FIX-2 加 S10 后为 14 / 15 | 预算裁定（D-13 (a)） | [S9D] G-3：14 为 S10，15 至多留给一个 F-6，不得有第 16 行；预算表在 Assignment History 13:30 条目 |

### 计数

- 本节共 12 项（Architecture 6：Minor 1、Note 5；Quality 6：Info 6）；本轮没有 Orchestrator 披露的 ID。处置（[S9D] 第 3 节）：载体裁定（新 CL-only Decision + AUTH，S10 PR）3 项（R2S9-01、R2S9-02、S9-Q-03）；
  长期解释 + 已知限制（工具侧 R5；D-13 (a)）2 项（R2S9-05、S9-Q-01）；预算裁定（D-13 (a)）1 项（S9-Q-06）；fix（FIX-2 PR 的记录只追加，或 Quality 的流程）6 项（R2S9-03、R2S9-04、R2S9-06、S9-Q-02、S9-Q-04、S9-Q-05）；无 `tech_debt`。
- **计数核对：** 243 + 12 = **255**（AR 第 11 节与 QR 第 2.9 节独立复核基数 243）；PR #29 机器人 P1、PR #30 机器人 P2 不是 required lane，不计；QR 第 2.10 节与 R2S9-01 的不一致含在 R2S9-01 中，不计。
- 两条 lane 的全部 ID（**255** 个）中未按 M-03 处置完毕的数目为 **0**，phase doc §7.4 第 9 项满足。按 D-13 (a)，R2S9-05、S9-Q-01、S9-Q-06 已处置，R2 AUTH 对下一次 merge 不再为 `UNKNOWN`；FIX-2 的 merge 另须满足 [FX2] 第 7 节与 §3.1 的全部条件（[S9D] 第 5 节）。

## §6 追加 16：R2 FIX-2 合并后核验 finding 的处置（2026-10-08 追加；S10）

> 本节在记录末尾**追加**（上文含“§6 追加 15”均未改，行号不变）。依据：R2 FIX-2 合并后核验记录
> [Architecture](KOS-WORKSPACE-001-R2-FIX-2-verification-architecture.md)（R2F2-01..07，sha256 `aa7a273462cbcdaac96c408e95572832b267089eadbddc840e2de9245f324f7f`）与
> [Quality](KOS-WORKSPACE-001-R2-FIX-2-verification-quality.md)（FIX2-Q-01..08，sha256 `669eb97596c04d01e96f721190474fa3cc285bba1a2897619f1e28e4084c3f90`）；
> Human 2026-10-08 10:21 Asia/Shanghai（聊天时间戳，+08:00）逐字确认（原话见 Assignment History 10:21 条目）
> 的原文 [`human-seen/2026-10-04-1705-FIX2-findings-disposition.md`](../product-decisions/human-seen/2026-10-04-1705-FIX2-findings-disposition.md)（下称 [F2D]；G-1..G-7 取默认，第 2 节直接处置）。
> 下表各行逐字取自 [F2D] 第 3 节表格；“落点”列中的 G-n 与“第 n 节”指 [F2D] 的条目。[F2D] G-4 末句已按 R-b 处置 G-2 (2)（Human 2026-10-08 14:54 确认）修改，见“§6 追加 17”。
> 编号说明（R2F2-06 (6)）：[S9D]:128 写“§6 追加 12”，本记录编为“§6 追加 15”；以本记录为准，本轮记为“§6 追加 16”。

### Architecture（R2F2-01..R2F2-07）

| ID | 严重度 | 摘要 | 处置 | 落点 |
|---|---|---|---|---|
| R2F2-01 | Minor | `--fast-path` 改用共享抽取后，两份、嵌套、过深或过大的 authority 记录在 docs-only 路径上由 exit 1 变为 `docs_only` exit 0；违反只收窄，且未披露 | `accept`（已知限制，D-13 (a)） | G-3：R5 修复为 `record_unreadable` exit 2；R5 之前 `docs_only` 只作辅助，人工 `rg` 核对 |
| R2F2-02 | Minor | `4ac1c49` 的占位身份以 `Co-authored-by: t <t@x>` 进入 `main`；AS:2525 说法不实 | `accept` 残余 + fix（更正） | G-5：不改写 `main`；只追加更正；提交或推送前做身份检查 |
| R2F2-03 | Minor | envelope 52225 / 49152，`--size` exit 1；距硬上限 13311 字节；执行方未运行 `--size` | 预算裁定（D-13 (a)） | G-4：R2 内接受告警，每个 PR 运行 `--size`；60 KiB 停止线；新写回从简；archive Decision 起草，R5 实现 |
| R2F2-04 | Minor | 停止项使 `--apply` 条件 3 与 adapter 前置条件在 R2 内不可满足；偏差 (iv) 待追认 | 明示 + 追认（D-13 (a)） | G-6：两项禁令在 R2 内不解除；R2F1-01..03 承接 R5 或后续 Decision |
| R2F2-05 | Note | 变异 P3 存活；QQ5 / QL17 规格不忠实；QK14 未证明 | fix（流程）+ `accept`（R5） | 第 2 节：R5 补负向测试；变异规格先在修复前提交上证明存活；QK14 按 FIX2-Q-03 定性 |
| R2F2-06 | Note | WR:314 / :324 夸大；WR:294–298、:333 过时且未披露；已披露的过时措辞；KLC docstring；[S9D]:128 编号；KW 死代码 | fix（(1)(6)）+ `accept`（其余，R5） | 第 2 节；G-7 的 CL-FIX 须避开 (1)(2)；R-b 核对清单 |
| R2F2-07 | Note | 下一步承接清单 | fix | 第 4、6 节 |

### Quality（FIX2-Q-01..FIX2-Q-08）

| ID | 严重度 | 摘要 | 处置 | 落点 |
|---|---|---|---|---|
| FIX2-Q-01 | Low | AS:2595 称 `dirty=0` 的 `5061ff5`，日志为 `dirty=2` | fix | 第 2 节：只追加更正；`dirty` 只照抄表头 |
| FIX2-Q-02 | Low | 5 个有意义的存活变异（P7、K5、K3、W2、W3） | `accept`（R5） | 第 2 节：R5 补测试；S10 不需要做什么 |
| FIX2-Q-03 | Info | QK14 应定性为 CLI 不可达的防御检查；G16 真等价；L3、P2、P5 冗余 | fix（记录）+ `accept`（R5） | 第 2 节 |
| FIX2-Q-04 | Info | 合并后的状态字段滞后（AS:10、:529、:531） | fix | 第 2 节：F-6 只同步 :531；:10、:529 由 S10 同步 |
| FIX2-Q-05 | Info | WR / PL / TP 的过时措辞没有载体 | `accept`（R5） | 第 2 节：History 加指针；R-b 核对清单 |
| FIX2-Q-06 | Info | 占位身份提交；`refs/pull/30/head` 永久保留 | 并入 R2F2-02 | G-5；“main 不受影响”的说法不准确（第 0 节） |
| FIX2-Q-07 | Info | 停止原因“须改既有测试”不在逐字四类之中；WR:314 早于复跑写“已满足” | 并入 R2F2-04 / R2F2-06 (1) | G-6：明示接受该解释；第 2 节：补依据 |
| FIX2-Q-08 | Info | env-check-2 比合并早 26 秒结束，且未落库 | fix | 第 2 节：补记；S10 环境窗口自 16:13:06 起 |

### 计数

- 本节共 15 项（Architecture 7：Minor 4、Note 3；Quality 8：Low 2、Info 6）；本轮没有 Orchestrator 披露的 ID。处置按 [F2D] 第 3 节：`accept`（已知限制，R5 修复，附补偿控制；D-13 (a)）1 项（R2F2-01）；预算裁定 1 项（R2F2-03）；
  `accept` 残余 + 流程检查 1 项（R2F2-02，并入 FIX2-Q-06）；明示 + 追认 1 项（R2F2-04，并入 FIX2-Q-07）；`accept`（承接 R5）2 项（FIX2-Q-02、FIX2-Q-05）；fix 7 项（R2F2-05、R2F2-06、R2F2-07、FIX2-Q-01、FIX2-Q-03、FIX2-Q-04、FIX2-Q-08）；无 `tech_debt`。
- **计数核对：** 255 + 15 = **270**，open 0（[F2D] 第 3 节；Assignment History 2026-10-08 10:21 条目）。W 内的 fix 项原定由 F-6 带，实际在 S10 第一个提交中只追加执行（R-b 处置 G-4；Assignment History 2026-10-08 15:08 条目）。

## §6 追加 17：R2 Exit 审阅（R-b）finding 的处置（2026-10-08 追加；S10）

> 本节在记录末尾**追加**（上文含“§6 追加 16”均未改）。依据：R2 Exit 审阅记录（冻结输入 `main` `303e4399e628e7bef7131211effa220703cf3269`，范围 R2 相对 `d68d1d6` 的全量 diff）
> [Architecture](KOS-WORKSPACE-001-R2-Rb-verification-architecture.md)（R2Rb-01..10，sha256 `425e036a22e296f52932a81e5d0f6cddfa2d6143011b9f2e57f96902d0db2be8`）与
> [Quality](KOS-WORKSPACE-001-R2-Rb-verification-quality.md)（Rb-Q-01..07，sha256 `5d7670d638dc55abc08eb4924aff9b30aaecf3e00b78b35e446434fd5a0ca8a3`），以及 Orchestrator 自我披露的 RB-ORC-01；
> Human 2026-10-08 14:54 Asia/Shanghai（聊天时间戳，+08:00）逐字确认（原话见 Assignment History 2026-10-08 15:08 条目）
> 的原文 [`human-seen/2026-10-08-1450-Rb-findings-disposition.md`](../product-decisions/human-seen/2026-10-08-1450-Rb-findings-disposition.md)（下称 [RBD]；G-1..G-7 取默认，第 2 节直接处置）。
> 下表各行逐字取自 [RBD] 第 3 节表格；“落点”列中的 G-n 与“第 n 节”指 [RBD] 的条目，[CLD] 指其后经 Human 2026-10-08 15:08 确认的 CL-FIX Decision + AUTH 草案 Rev 2。9 项 `accept` 由 [`PD-KOS-WORKSPACE-001-R2-RB-ACCEPT`](../product-decisions/KOS-WORKSPACE-001-R2-RB-ACCEPT.md) 绑定（X4，[RBD] G-6）。

### Architecture（R2Rb-01..R2Rb-10）

| ID | 严重度 | 摘要 | 处置 | 落点 |
|---|---|---|---|---|
| R2Rb-01 | Minor | 冻结输入上 CL 未更正；指针缺 PL 第十一节与 R2F2-01；CL-FIX 只有草案 | fix | G-7：[CLD] Rev 2 加 PL 第十一节；S10 执行；AR 以 diff 核对四处 |
| R2Rb-02 | Minor | D-7 记录矛盾：PD-R2:64 授权 README 一行在 S9，后续记录称“未获 D-7 确认” | `accept`（延后） | G-3：History 说明以 [S8D] 为准、PR2-2 随 S9 合并失效；X5 标“延后（附原因）” |
| R2Rb-03 | Minor | F-6 未带 [F2D] 指定的 W 内项；10:27 授权、run4、环境清单缺口与 10-06 平台变更只在 box | fix | G-4：S10 c1 逐项只追加；记为流程偏差；环境清单单列子窗口与 apt 事件 |
| R2Rb-04 | Minor | X6 字面要求 `--timeliness` exit 0，对真实时间线不可满足（T5-REC-1） | `accept`（X6 裁定） | G-1：全部真实事件，唯一阻止项为 T5-REC-1 时视为满足；不得剔除事件 |
| R2Rb-05 | Minor | RES-23 之后 15 / 15，且 [F2D] G-4 禁止 archive 前登记新行，形成僵局；archive Decision 未起草 | `accept` + 修改 [F2D] G-4 | G-2：RES-23 如实 `live`；archive 前至多 2 行的有界例外；停止线延续；现在起草 archive Decision |
| R2Rb-06 | Note | 过时措辞与死代码仍在；`current_phase` 未同步 | `accept`（R5）+ S10 指针与同步 | 第 2 节 |
| R2Rb-07 | Note | 6 个有意义的变异存活（含 A4 对拍分歧） | `accept`（R5） | 第 2 节；G-4 的 R5 清单 |
| R2Rb-08 | Note | R2F2-01 复现；畸形 JSON 与未闭合 fence 也落入 `docs_only` | `accept`（R5，扩大修复范围） | 第 2 节；补偿控制原文由 S10 写入 |
| R2Rb-09 | Note | 残余只在 `fe6cb9a`；AS:2541 不实表述仍在 | fix | 并入 G-4（G-5 更正与身份检查） |
| R2Rb-10 | Note | AR 撤回 FIX-2 报告 §14 条件 6 的更严措辞 | fix（记录） | 第 2 节；History 指针 |

### Quality（Rb-Q-01..Rb-Q-07）

| ID | 严重度 | 摘要 | 处置 | 落点 |
|---|---|---|---|---|
| Rb-Q-01 | Low | CL:16 / :27 / :28–29 / :33 未更正；`runs-on` 未提（Info） | fix | G-7：[CLD] Rev 2；QR 核 S9-Q-03 部分；不写 `runs-on` |
| Rb-Q-02 | Low | [F2D] 第 2 节的 W 内项未随 F-6 落库；#31 合并前没有环境清单 | fix | 同 R2Rb-03（G-4） |
| Rb-Q-03 | Low | X6 字面要求与 T5-REC-1 冲突，`main` 上没有裁定 | `accept`（X6 裁定） | 同 R2Rb-04（G-1） |
| Rb-Q-04 | Info | PD-R2 的 README 一行授权与 [S8D] 的“另行确认”关系未说明 | `accept`（延后） | 同 R2Rb-02（G-3） |
| Rb-Q-05 | Info | `fe6cb9a` 第 86 行；AS:2541 未更正 | fix | 同 R2Rb-09（G-4） |
| Rb-Q-06 | Info | QR 对其 FIX-2 报告两处说法的自我更正 | fix（记录） | 第 2 节；随报告落库，History 指针 |
| Rb-Q-07 | Info | archive Decision 未起草；S10 之后的记录事件暂无载体 | `accept` + 修改 [F2D] G-4 | 同 R2Rb-05（G-2） |

### Orchestrator 披露（RB-ORC-01）

| ID | 严重度 | 摘要 | 处置 | 落点 |
|---|---|---|---|---|
| RB-ORC-01 | Info | R-b 指派消息把 G-2 第 1 项转述为“在 S10 落地”，容易读成已落地 | fix（流程） | 第 2 节；今后逐字引用并标状态 |

### 计数

- 本节共 18 项（Architecture 10：Minor 5、Note 5；Quality 7：Low 3、Info 4；Orchestrator 披露 1：Info）。处置按 [RBD] 第 3 节：`accept`（Human 作为 risk acceptor）9 项（R2Rb-04、Rb-Q-03、R2Rb-05、Rb-Q-07、R2Rb-02、Rb-Q-04、R2Rb-06、R2Rb-07、R2Rb-08）；
  fix（S10 中只追加执行或流程）9 项（R2Rb-01、Rb-Q-01、R2Rb-03、Rb-Q-02、R2Rb-09、Rb-Q-05、R2Rb-10、Rb-Q-06、RB-ORC-01）；无 `tech_debt`。
- **计数核对：** 270 + 18 = **288**；全部 **288** 个 ID 中未按 M-03 处置完毕的数目为 **0**，phase doc §7.4 第 9 项满足。

## §6 追加 18：S10 记录类核对 finding 的处置（2026-10-09 追加；R5 S1 c1）

> 本节在记录末尾**追加**（上文含“§6 追加 17”均未改）。依据：S10 记录类核对
> [Architecture](R2-S10-record-check-architecture.md)（21998 B，sha256 `11072a82607faf72930d9825a8809fdb32180f949dc10bd6e108fd33f3f0ee1d`）与
> [Quality](R2-S10-record-check-quality.md)（23518 B，sha256 `9ccf4b4f30cbb167c9087be675536d06bfeebd3333cf873f175a849f5b5fccf2`），以及 Human 2026-10-08 15:40 +08:00 确认的
> [`human-seen/2026-10-08-1535-S10-record-check-findings-disposition.md`](../product-decisions/human-seen/2026-10-08-1535-S10-record-check-findings-disposition.md)
> （7602 B，sha256 `2117f8938a926fe147630a93a2a20d47f98583b7e109ec73d35995b62fc0c44b`，G-1..G-4 按默认）。
> 这三份原字节此前只在 box，按该处置 G-4 (3) 与 Assignment History 2026-10-08 15:43 条目，随本记录事件落库。处置结果已记入该 History 条目：R2S10-01 fix（记录），S10-Q-01 `accept`，S10-Q-02 fix（记录）。291 个 ID 中 open 0。本节不改写该处置原文的表格。

## §6 追加 19：R5 起草各轮 finding 的关闭记录（2026-10-09 追加；R5 S1 c1）

> 本节在记录末尾**追加**（上文含“§6 追加 18”均未改）。各轮处置均已由 Human 逐字确认，关闭记录引用报告 sha256。处置表格以落库原文为准，本节不改写。

| 轮次 | ID 数 | 报告 sha256 | 处置原文 sha256 | Human 确认 |
|---|---|---|---|---|
| R-a | 27 | AR `82685293c09d96feabefbc0cd662eb13918859af9783167a718c078458945afb`；QR `7583ad6af53e39fb04954a744764608c331f708686e06f787da02ace60a2d5a4` | `95569139fe585b384a13e87c5acea2c8358fa92d340391f58914b7388a1d9258` | 2026-10-08 20:29 +08:00 |
| Rev 2 增量复核 | 17 | AR2 `0d748d696b18d92a8d37851f02ede275a6bae0d0f64809bacc0195ff07790524`；QR2 `10404db702c4c5c20d5cc7cdc4aa392a22d47dcae532cd019e8a95aa1844430b` | `3d8ac7327ec51af29a52ba8e3fe79ef46cc3b3c7a77e004d0fca670169231720` | 2026-10-08 20:59 +08:00 |
| Rev 3 差异核对 | 10 | AR3 `400c218d7c3063402d759bb28bb88009aaa19b245a1b50763b0e20017a37ed7e`；QR3 `a5e68c919f72289a3b82b3ca61cd5cf650d67009572282124800661092261410` | `7c461eea0105077269db7190b72fa17613a91dfbcc0d533be89bb37ebdc3ea12` | 2026-10-08 21:54 +08:00 |
| Rev 4 差异核对 | 7 | AR4 `9aafa362141e10adad640207f52f1907156da3bba1e8b0c475b59581488b0e2a`；QR4 `613226c0f8c5cfa94ced864133a3296d96439c498ba32a520147232724b33fc6` | `b4640fbbf807878fe24691cf8d1ecfd4a8a74b160877562e3ac79fdb144aada7` | 2026-10-08 22:26 +08:00 |
| Rev 5 差异核对 | 5 | AR5 `aca53850d54ed4ff6dd53006e3a725e704b9663c8a627c719fb47de4508a2916`；QR5 `67d9562bf91676820620a4590bf71b9db6bd2980030987c4745dc92121580e2c` | `2acc7cd5099b244d082c17b3d5867de40df3729aadfab0358b900900d65f13dd` | 2026-10-09 20:32 +08:00 |
| Rev 6 差异核对 | 0 | AR6 `2f4279005b9eee61391a1827ff43999124061b88e820270212942ee2f22bed5e`；QR6 `6c2ea4feed525c525a2ee2d692a47d88f03bbef27643192f96c2e4cb6122e918` | 无新处置稿 | 无新 ID |

- **J-9：** `docs/evidence/KOS-WORKSPACE-001-R2-S10-postmerge/tests-c3post-<v>.log` 即 Assignment History 2026-10-08 16:02 条目 AS:2942 所称的 `tests-c3-<v>.log`。
- **K-4：** phase doc Rev 2 第 24 行、Rev 3 第 26 行、Rev 4 第 27 行的报告 sha 简写勘误，以落库的 Rev 5 / Rev 6 phase doc 与对应 change map 为准；报告原字节不改。
- **L-6：** [`human-seen/2026-10-08-2220-R5-Rev4-diffcheck-disposition.md`](../product-decisions/human-seen/2026-10-08-2220-R5-Rev4-diffcheck-disposition.md) 第 23 行所写 “`diff -U3` … 31 个 hunk” 应为 `diff -U0` 31 个改动块（`-U3` 为 15）。该处置原文的字节不改。
- **L-5：** KPC fast path（`scripts/kos_plan_check.py` 422–428 行）对存在 kos-record 围栏但提取失败的 `.md` 失败开放。这是已知限制。R5 S1 不改该判定（R5Ra5-Q-351）。
- **计数：** 291 + 27 + 17 + 10 + 7 + 5 = **357**。上述 ID 均已按各自已确认的默认处置关闭。Rev 6 没有新 ID。357 个 ID 中 open 0。

## §6 追加 20：R5 S1 R finding 的处置（2026-10-10 追加；S1 R 修复）

> 本节在记录末尾**追加**（上文含“§6 追加 19”均未改）。依据：冻结 head H `6db657c285e0674c1c5017e7ad33e3b5b99170d0` 上的两条 lane 报告，按接收字节落库，未做编辑。
> Architecture [`R5-S1R-architecture.md`](R5-S1R-architecture.md)（22223 B，sha256 `815fca606809081356d0d4f2ac1898ad36b2ffd4a1ee95611258abe90faccd55`，源 `/tmp/kw001-s1r-arch/R5-S1R-architecture.md`）。
> Quality [`R5-S1R-quality.md`](R5-S1R-quality.md)（23203 B，sha256 `c156272cd0ed9eb3f8df4b8e6f9d0d3ba185e8b1d53eb1183742732e14caf439`，源 `/tmp/kw001-s1r-qual/R5-S1R-quality.md`）。
> Human 原话：「授权按 sha 确认 M-03 处置并落 DS；若处置含修复，则在同一 PR 修（限于 c3 起的文件）」。该句按上述两个 sha256 确认本节处置。没有另存一份处置稿，所以本节不引用处置稿 sha。报告字节不改。
> 两份报告都是 Pass with conditions。审阅者是本机 Grok 子代理，不是固定 agent；与执行线共用主机和 gh 账号 `shchnk1103`。本节不把这写成 required-independent 已经满足。
> `fix` 在本提交落地。检查器对 `fix` 要等 `rereview_status == closed` 才算关闭。这些 ID 不在 review kos-record 的 `findings` 里，本 Markdown 不会被 `finding_still_open` 读到。复审之前，不把 §7.4 第 9 项对 `fix` 项写成 0，也不把本提交写成可合并。

### Architecture

| ID | 严重度 | 摘要 | 处置 | 落点 |
|---|---|---|---|---|
| R5S1A-01 | Major | c3 改了第 3.6 节 allowlist 外的 `tests/test_kos_contract_registry.py` 与 `tests/test_kos_workspace_schemas.py`（计数钉 92→98、exit-1 59→65，FIX2 预折叠哈希排除 `archive_` token） | `accept` | Human 本句接受该已知偏差，risk acceptor 为 Human Product Owner。阶段文档与 allowlist fixture 在 S1 不能改；撤回新码或削弱 V-REG-1 会让套件变红，不采用。不宣称第 3.1 节 merge 条件 (2) 已满足。`kos_plan_check --assignment-diff --step S1` 对这两条路径仍是 KOS3308 `path_outside_allowlist` |
| R5S1A-02 | Major | 删除整个 `archive` 键时 `archive_recompute` 直接返回，`--archive-base` 不报 `archive_not_append_only`。Codex review comment `4236395663`（P1，H）是同一缺口 | `fix` | 本 PR：`scripts/kos_ledger_check.py` 的 `archive_recompute`。`--archive-base` 已设置且指针为 None 时，把空 archive 交给 `archive_base_unchanged`。没有 `--archive-base` 时，缺键仍无归档诊断。V-ARC-6 增加整键删除负例。复审把该项标 closed 之前，对 §7.4 第 9 项仍 open |
| R5S1A-03 | Minor | H-11 planning JSON diff、§4.2 与 Codex 的 GET 原文、c1 与 H 的 RES-23 删除检查原文未入 `docs/evidence/KOS-WORKSPACE-001-R5/`。Quality 复算了 planning JSON，未另立 ID | `accept` | H-2：对已提交 head 的 lane、Codex 与 check-run 原文在该 head 与 cW 之间留在 box。两条 lane 都复算过 base→c1 只追加 `phase_docs` 与 `authorization_history` 各一项，c1..H 其余键逐字节相同。§7.4 第 11 项对 17 个第 3.7 节文件与 `/workspace/kw001/s10-work/` 的 `cmp` 在本机未做（路径不存在），不发明结果，不宣称第 11 项或 merge 条件 (8) 已完全满足。本提交不新打 GitHub GET |
| R5S1A-04 | Minor | `git show` 成功但信封不是对象时，`archive_base_unchanged` 把基线当成空 archive。Codex review comment `4236395668`（P2，H）是同一缺口 | `fix` | 本 PR：同一函数。提取结果不是 mapping 时发 `archive_not_append_only`，消息为 envelope at ref is unreadable。可读信封没有 `archive` 键仍是空基线。V-ARC-6 增加该负例，并锁住“可读空基线上的第一批”不是反归档。复审前对 §7.4 第 9 项仍 open |

### Quality

| ID | 严重度 | 摘要 | 处置 | 落点 |
|---|---|---|---|---|
| R5S1Q-01 | Major | 与 R5S1A-02 同一缺陷 | `fix` | 同 R5S1A-02 |
| R5S1Q-02 | Major | 与 R5S1A-01 同一缺陷 | `accept` | 同 R5S1A-01。不宣称 merge 条件 (2) 已满足 |
| R5S1Q-03 | Minor | 与 R5S1A-04 同一缺陷 | `fix` | 同 R5S1A-04 |

### Codex 建议（不在 GitHub 回复）

| comment | 严重度 | 摘要 | 处置 | 落点 |
|---|---|---|---|---|
| `4236395663` | P1 | 删除整个可选 `archive` 键会跳过 `archive_base_unchanged` | `fix` | 同 R5S1A-02。不另计 lane ID |
| `4236395666` | P1 | 用写回提交而不是 `pr_ref.merge_commit` 证明写回 | `accept`（不采纳） | 已批准的 A-3 是：`merge_commit` 为默认分支的祖先。RES-8..22 的 15 个 `merge_commit` 都是 `717d06eb40416abd714e2a26f68cf6f0834718c8` 的祖先。不改 A-3，不改代码 |
| `4236395668` | P2 | `git show` 成功但历史信封提不出时，基线被当成空 archive | `fix` | 同 R5S1A-04。不另计 lane ID |

### 计数

- 本节 lane ID 共 7 个。`accept` 3 项（R5S1A-01、R5S1A-03、R5S1Q-02），由本句关闭。`fix` 4 项（R5S1A-02、R5S1A-04、R5S1Q-01、R5S1Q-03），实现在本提交，复审前对 §7.4 第 9 项仍 open。无 `tech_debt`。
- Codex 三条并入上述缺陷，或记为不采纳（`4236395666`）。不把 7 个 ID 加进上文 357 后再写成 open 0。上文 357 的关闭记录不改。
- 不宣称 merge 条件 (2)、第 11 项、条件 (8)，也不宣称本提交可合并。

## §6 追加 21：R5 S1 R 复审关闭四项 fix（2026-10-10 追加）

> 本节在记录末尾**追加**（上文含“§6 追加 20”均未改）。依据：对 `8ae0d4da7a44f2cb3e5bf6e888b7a493e5dda250` 的两条复审，按接收字节落库，未做编辑。
> Architecture [`R5-S1RR-architecture.md`](R5-S1RR-architecture.md)（11973 B，sha256 `42028d54ad4992ef1f4f365d186bcd863e51e8153c22c801415538d04775248f`，源 `/tmp/kw001-s1rr-arch/R5-S1RR-architecture.md`）。结论 Pass。R5S1A-02、R5S1A-04 为 closed。
> Quality [`R5-S1RR-quality.md`](R5-S1RR-quality.md)（11821 B，sha256 `350c59a5af3e0ad2657e2335889126b701a4805bbc395271e75aaa561f17ceb7`，源 `/tmp/kw001-s1rr-qual/R5-S1RR-quality.md`）。结论 Pass。R5S1Q-01、R5S1Q-03 为 closed。
> Human 原话：「授权你继续吧，直到可以合并 PR 的时候再停下来。」该句接在上一轮已出示的上述两个 sha256 之后，确认把这四项 `fix` 按复审结果关闭并继续到合并门。没有另存处置稿。
> 审阅者是本机 Grok 子代理，不是固定 agent。本节不把这写成 required-independent 已经满足。
> 这些 ID 不在 review kos-record 的 `findings` 里。关闭记在本 Markdown：四项 `fix` 的复审状态为 closed。`accept` 三项维持「§6 追加 20」。

| ID | 复审 | 状态 |
|---|---|---|
| R5S1A-02 | Architecture，同一缺陷含 R5S1Q-01、Codex `4236395663` | closed |
| R5S1A-04 | Architecture，同一缺陷含 R5S1Q-03、Codex `4236395668` | closed |
| R5S1Q-01 | Quality | closed |
| R5S1Q-03 | Quality | closed |

- R5S1A-01、R5S1Q-02、R5S1A-03 与 Codex `4236395666` 维持 `accept`。merge 条件 (2) 仍未满足：allowlist 外的两份计数钉还在 `base..head` 里。第 11 项的 `cmp` 仍未做。
- 本节不授权删除 RES-23，不授权 cW，也不授权 squash-merge。
