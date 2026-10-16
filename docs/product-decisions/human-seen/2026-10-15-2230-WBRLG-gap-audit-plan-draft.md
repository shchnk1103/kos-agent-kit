# WBRLG 差距审计与分阶段计划草案（只读，仅供 Human 决定）

**性质：** 草案。本文件不是 Decision，不是 AUTH，不授权任何 merge、分支删除、`kos_cleanup --apply`、真实 lease / adapter 或 GitHub 写操作。审计全程只读：没有改代码，没有提交、推送、开 PR、评论，没有删除任何东西。

**基线（2026-10-15 22:2x Asia/Shanghai 只读观察）：**
- `kos-agent-kit` `main` = `bedee83cd65dee5148d6475b5f971de183adf097`（PR #50，2026-10-15 21:47）。全新 clone：`/workspace/kw001/wbrlg-audit/kos-agent-kit`。open PR：0。远端分支 17 个 = `main` + 16 个 `kos-workspace-001/s33-*`。
- `Universe-Keyboard` `main` = `eedbee99`（PR #210，2026-10-11），浅 clone。open PR：0，远端只有 `main`。
- clone 里跑 `bash tests/run.sh`（`python3 -B`，`TMPDIR=/dev/shm`）：386 个测试，OK。
- 需求文档：《KOS — Workspace, Branch & Resource Lifecycle Governance》（下称 spec）。
- 下文 `文件:行` 都按上面两个 sha。Kit 文件省略仓库前缀，UK 文件加 `UK:`。

**与派发说明不同的事实（已核实）：** KOS-WORKSPACE-001 **已经关闭**（`docs/assignments/KOS-WORKSPACE-001.md:9` `"lifecycle": "closed"`，PR #48）。G33-C、G33-D 先是"明确延后"（#41、#42），后来由 PR #46 改为**明确拒绝**。G33-H 的 D-7 已经实施（#45）。G33-A 和 G33-F 剩下的 L3/QK14/W3/A5 也在 #46 被拒绝。所以 R5 **没有**待挑的 G33-C/D/H 了。RES-25 已经删除并写回（#49、#50）。账本里还有 17 个 `live` 行：RES-1，以及 RES-26..RES-41（`KOS-WORKSPACE-001.md:680,690-705`）。

---

## 0. 结论摘要

1. KOS 已经有 WBRLG 的大约一半"判定层"：L-01 台账、状态机、reconcile、closeout gate、两类删除 AUTH、fail-closed 守卫、L-02 lease。**"执行层"和"自动化层"几乎是空的**：没有跨任务登记，没有自动触发，路径删除被禁，远端删除靠人工跑 `git push --delete`，没有磁盘/DerivedData 观测，没有工作区策略。
2. 采用度为零：Kit `VERSION` 仍是 `0.9.0`，R2 工具在 `CHANGELOG.md:6` 下标为 Unreleased。UK 钉在 v0.9.0（`UK:AGENTS.md:24`），`UK:.kos/project.json` 里没有台账。只有 Kit 自己的 Assignment 在用，而且是 `1.0-proposed`（`KOS-WORKSPACE-001.md:27`），只能出 non-authoritative 结果。
3. 最大的泄漏源是 **KOS 自己的记录流程**：每个记录事件都开一个分支和一个 PR。承载分支规则 T1/T4 让"删除一个分支"本身又产生新分支。41 个 KOS-WORKSPACE-001 PR 里，23 个是纯文档或记录 PR（见 §6）。
4. 建议另开 **KOS-WORKSPACE-002**（不是 001 的 R6），按"只读盘点 → 登记 → 判定/dry-run → 门控执行 → 远端最后"推进。**新增工作流 W-DOC（文档并入工作 PR）排在最前**，因为风险最低，而且能直接止住分支增长。
5. 默认保持 KOS 更严格的授权模型：merge、远端删除、路径 `--apply` 都要 Human 授权。spec 说的"自动清理"在 KOS 里解读为"自动**判定**并生成待批清单"；只有可再生成的临时资源可以经预授权自动回收。

---

## 1. 逐条差距映射

状态：**已有** / **部分** / **缺失** / **不适用**（或不建议）。

### 1.1 §3.1 资源登记（P0）

| 要求 | KOS 现有能力（证据） | 状态 | 差距 | 风险 |
|---|---|---|---|---|
| Task ID 关联资源 | L-01 台账放在 Assignment envelope `extensions["kos.resource-ledger"]`（`ops/workspace-resources.md:39`），`res_id`/`owner`/`owner_lane`（:52-56） | 部分 | 台账在单个 Assignment 内，没有跨任务视图 | 跨任务资源看不见 |
| 复用现有 ID / 持久化 | 记录 envelope + git 历史，就是持久化 | 已有 | — | — |
| 多 Agent / 多 worktree / 多分支 | `kind` 含 worktree/branch/clone/cache 等（`scripts/kos_workspace.py:229`） | 已有 | — | — |
| 主 Agent 与 Subagent 继承 | 只有 `owner_lane` 字符串；lease 移交写明不继承授权（`ops/workspace-resources.md:265`） | 部分 | 没有 parent/child 关系字段 | 子任务资源归属不清 |
| 引用计数 / 租约 | L-02 lease 只覆盖 `simulator/device/port`（`kos_workspace.py:234`） | 部分 | worktree/branch 没有 lease 或引用 | 并发误删 |
| 重启后恢复 | git 中的记录天然可恢复 | 已有 | — | — |
| 并发读写原子性 | 台账"唯一 writer"（`ops/workspace-resources.md:44`），writer lease（`ops/agent-orchestration.md:113`） | 部分 | 靠协议，不靠工具；跨 Assignment 不协调 | 低（单 writer） |
| 识别是否被其他任务使用 | 守卫 `other_task`（`ops/workspace-resources.md:197`） | 部分 | 只看本台账 | 中 |
| 未登记的资源记为 unmanaged，不删 | reconcile 报 `unregistered`（`scripts/kos_ledger_check.py:384-387`）；cleanup 对 orphan 只报告（`kos_cleanup.py:932`，`ops/workspace-resources.md:165`） | 已有 | 发现范围只有远端前缀和台账 locator；不扫 worktree list、task root、`~/.codex/worktrees` | 泄漏看不见 |

### 1.2 §3.2 分支生命周期（P0）

| 要求 | 现有（证据） | 状态 | 差距 | 风险 |
|---|---|---|---|---|
| A 统一命名并关联元数据 | 习惯用 `<task>/<step>` 前缀；行字段有 `baseline`、`pr_ref`（`ops/workspace-resources.md:59,64`） | 部分 | 命名只是惯例；"是否允许自动清理"没有字段 | 低 |
| A 不按分支名判断归属 | BDA 用 res_id 白名单加有界前缀类别（:191） | 已有 | — | — |
| B 减少不必要的分支 | 编排合同说"短小顺序工作优先单 agent，单 writer"（`ops/agent-orchestration.md:108-114`） | **缺失**（实际反向） | 承载分支规则 T0/T1/T4（:226-236）加上"每个记录事件一个分支"，让分支随记录线性增长（§6） | **高**：这正是 spec 点名的问题 |
| C 本地删除：ancestor 或 archive tag | `kos_cleanup.py:919-930` | 部分 | squash/rebase 合并后的本地分支**永远不合格**（不是 ancestor），只能靠 archive tag；没有 patch-id 或 PR 证据路径 | 安全（fail-closed），但清不掉 |
| C 处理 squash/rebase/cherry-pick/合并后新提交 | 远端谓词 4/5 用 PR 的 `merged` + `head_sha`/`merge_commit` 全等，再用 `ls-remote` 比对 head（`kos_workspace.py:1721-1750`）：squash 和"合并后新提交"都正确 | 部分 | 本地路径没有 PR 证据；cherry-pick 没有判定（只会 fail-closed） | 低 |
| C 未推送提交 / detached HEAD | clone 守卫检查未推送提交和 stash（`ops/workspace-resources.md:155`）；R2F1-02 绕过未修（:311） | 部分 | stale remote-tracking 和子模块未覆盖 | 中（这是 apply 禁令的前置条件） |
| D 远端：默认要授权，Fail Closed | `delete_task_remote_branch` 独立 AUTH，6 个谓词，UNKNOWN 时退出 2（:184-222）；工具只读 `executed:false`（`kos_ledger_check.py:1228`）；Stop Condition 要求 merge 授权写明是否删分支（`KOS-WORKSPACE-001.md:722-724`） | **已有**（比 spec 更严） | 没有执行器，删除靠人手跑 `git push --delete` | 人工步骤容易漏 |
| D 保护分支 / ruleset | 谓词 3 + 平台常量（:200-206，`kos_workspace.py:203`） | 已有 | Release/Hotfix 长期分支没有显式类别 | 低 |
| E 清理顺序、幂等、可恢复 | T1 次序（:230），`release-failed` 状态（:92-93） | 部分 | 没有"worktree → 本地 → 远端 → prune refs"的统一编排 | 中 |

### 1.3 §3.3 worktree（P0）

| 要求 | 现有 | 状态 | 差距 |
|---|---|---|---|
| owner/任务/分支/时间/状态 | 台账行字段 | 部分 | 没有"最后活动时间"和活跃租约 |
| 未提交 / 未追踪 / ignored 检测 | `kos_cleanup.py:777-792` | 已有 | "重要 ignored"不区分，一律拒绝（UK 的 Vendor 二进制正是 ignored，`UK:docs/ACTIVE_WORK.md:343`） |
| locked / 主 worktree | `kos_cleanup.py:799-810` | 已有 | — |
| 不按时间或进程退出判断 | 24h 守卫只是附加条件（`ops/workspace-resources.md:157`） | 已有 | — |
| 缺失路径 / 残留元数据（prune） | reconcile 报 `observed_absent` | 部分 | 不读 `git worktree list --porcelain` 的 `prunable` |
| 正在构建或测试的保护 | 打开文件探针，但非 root 一定 `tool_unavailable`（:162, :172-174） | 部分 | macOS 普通用户实际不可用 |
| remove 和 prune 区分 | 只用 `git worktree remove`，不带 force（`kos_cleanup.py:126`） | 已有 | — |
| Codex 等 provider 的 worktree | "provider 根保持原位，但须登记"（:130），`--provider-root` | 部分 | 没有 provider 生命周期接口；`~/.codex/worktrees` 实际未登记（`UK:docs/ACTIVE_WORK.md:339`） |

### 1.4 §3.4 临时目录与持久存储（P0）

| 要求 | 现有 | 状态 | 差距 |
|---|---|---|---|
| 持久资源不放系统 temp | 合同禁止（`ops/workspace-resources.md:129,357`） | 部分（只有规则） | 没有工具检查；UK 实际用过 `/private/tmp`（`UK:docs/ACTIVE_WORK.md:315`） |
| WORKSPACE/SCRATCH/EVIDENCE/CACHE 四根 | 只有 `~/.kos-work/<repo>/<TASK-ID>/` 建议（:127-128），lease 根 `~/.kos/leases`（`kos_lease.py:82`） | 部分 | 没有可配置的根，Profile 里没有字段 |
| 重启后可恢复 | 文本规则 | 缺失（无验证） | — |

### 1.5 §3.5 状态机（P0）

KOS 状态：`live / retained / observed_absent / released / transferred / release-failed`（:80-97），转移必须有证据，守卫命中就进 `release-failed`。和 spec 的对应：`ACTIVE` ≈ live，`PROTECTED` ≈ retained(keep/evidence-hold)，`CLEANUP_FAILED` ≈ release-failed，`ORPHANED` ≈ `unregistered`/`observed_absent`。**缺少**：`INTEGRATED`/`CLEANUP_ELIGIBLE` 作为派生判定，`RECOVERY_REQUIRED`。**建议：不新增持久状态，只在 audit 报告里派生 eligibility 列**，避免和 L-01 状态机重复（spec §3.1 第 3 条也这样要求）。状态：部分。

### 1.6 §3.6 GC（P1）

| 接口 | 现有 | 状态 |
|---|---|---|
| audit | `kos_ledger_check --reconcile`（只读）+ `--closeout`/`--consistency`（`kos_ledger_check.py:49`） | 部分（单 Assignment、单 host） |
| gc --dry-run | `kos_cleanup.py` 默认 dry-run，盘点前后树不变（`ops/workspace-resources.md:166`） | 已有 |
| gc --apply | 存在，但对真实路径**禁用**（:301-304, :331） | 部分（被禁） |
| status/report | 没有跨任务汇总，没有空间报告 | 缺失 |
| 自动触发（完成 / 合并 / 启动 / 定期 / 低磁盘） | 只有"时点"规则（reconcile :101），靠 agent 执行 | **缺失** |
| 与 Agent 生命周期解耦 | 无 | **缺失**（根因 R2） |

### 1.7 §3.7 Xcode / DerivedData / 磁盘（P1）

`kind: derived_data/cache` 能登记，closeout 时豁免 24h 守卫（`ops/workspace-resources.md:117`，`kos_workspace.py:2296-2298`）。没有尺寸测量、阈值、共享缓存和任务缓存的区分。UK 脚本把 DerivedData 放在 evidence 目录下（`UK:scripts/run_t9_responsive_r4b.sh:17`）；`UK:AGENTS.md:72,89` 固定模拟器为 iPhone 17 Pro，`-derivedDataPath` 没有约定。状态：**缺失**（只有登记形状）。平台细节按合同留给 adopter（:355-356）。

### 1.8 §3.8 工作区策略（P1）

只有原则：单 writer、并行只读优先、并发写用隔离 worktree（`ops/agent-orchestration.md:108-114, 232-234, 357`）。没有 `READ_ONLY..PARALLEL_WORKTREES` 枚举，也没有"复用已有资源"的检查。状态：**部分**。建议：在 Assignment / phase 模板里加一个 `workspace_policy` 字段，加只读 advisory 检查，不做调度器。

### 1.9 §3.9 多 Agent 并发（P0）

lease 有 owner 元组、TTL、心跳、移交、"过期只是可回收、owner 必须 absent"（:255-270）；lease 只是协作约定，不是安全边界（:289-290）。真实 lease 禁令仍然有效。worktree/branch 资源没有 lease。清理互斥：cleanup 没有全局锁。状态：**部分**。

### 1.10 §3.10 清理安全（P0）

spec 禁止的 10 项，KOS 用固定下限 exclusions 全部覆盖（cleanup 18 个、远端 11 个，`ops/contract-registry.md:204-235`）：symlink/root escape、inode 复核、不跟随删除（`ops/workspace-resources.md:158`）、force 检测（`kos_cleanup.py:186`）、receipt（:145-146）。**已有，而且更严。** 差距：receipt 里没有 task_root/host（R2F1-01，:309）；"每次清理前重验"只在 `--apply` 路径实现。

### 1.11 §4 默认策略表

| spec 默认 | KOS 对照 | 结论 |
|---|---|---|
| 只读任务不建分支 | 无工具约束；KOS 自己的记录事件反而每次建分支 | **缺失**，W-DOC 修 |
| 单 Agent 一个任务分支 | 编排原则有，实践违反（41 个 PR 对应 41 个分支） | 部分 |
| 并行时按需建 worktree | 有原则（`agent-orchestration.md:232`） | 部分 |
| 临时测试文件及时清理 | 只有 `ephemeral` 类别；apply 被禁 | 部分 |
| 已集成 worktree 保留 48h | 24h 无写入守卫（不是保留期） | 部分；保留时长做成可配置 |
| 有未提交修改禁删 / 未集成本地分支禁删 / 未合并远端禁删 | 已有守卫 | 已有 |
| 已集成 KOS 本地分支延迟清理 | ancestor 或 archive tag；squash 合并的分支不合格 | 部分 |
| 已集成远端分支，授权后清理 | 已有（BDA） | 已有 |
| Agent 异常退出 → 恢复检查 | lease 有 owner absent 判定；worktree 没有 | 部分 |
| 构建缓存按共享/压力管理 | 无 | 缺失 |
| 用户手建分支不自动管理 | 未登记就不删 | 已有 |

### 1.12 §5 Phase-4 测试表（24 项）

| 场景 | 现有测试/机制 | 状态 |
|---|---|---|
| 只读任务不产生新分支 | 无 | 缺失 |
| 单 Agent 不重复建工作区 | 无 | 缺失 |
| 多 Agent 正确隔离可写资源 | lease 并发获取测试（8 线程，`tests/test_kos_lease.py:181-205`），只覆盖 env | 部分 |
| 已集成 → 可回收 | 远端谓词测试；cleanup ancestor | 部分 |
| PR 未合并 → 保留 | `pr_not_merged` | 已有 |
| Squash Merge | 远端：PR 证据；本地：fail-closed | 部分 |
| Cherry-pick | 只会 fail-closed | 部分 |
| 合并后新提交 | 谓词 5 `remote_head_mismatch` | 已有 |
| Detached HEAD | clone 守卫计入 HEAD 可达的未推送提交 | 已有（clone）/ worktree 部分 |
| 未提交修改 / 重要未追踪 | `dirty_worktree`/`ignored_files_in_worktree` | 已有 |
| Agent 崩溃可重新识别 | lease reclaim；worktree 无 | 部分 |
| KOS 重启 Registry 恢复 | 台账在 git 中 | 已有 |
| macOS 重启持久工作区可用 | 只有规则 | 缺失 |
| 租约过期不直接删 | `_reclaimed` 记录，owner 必须 absent | 已有 |
| 多 Agent 同时清理无竞态 | inode 复核；没有全局锁 | 部分 |
| 远端受保护 → 拒绝 | 谓词 3 | 已有 |
| 未获授权 → 不删 | A-01 解析 | 已有 |
| GitHub 状态获取失败 → 保留 | UNKNOWN 时退出 2 | 已有 |
| 未登记历史 worktree 只审计 | orphan 只报告 | 已有（范围窄） |
| GC 幂等 | dry-run 树不变 | 部分 |
| 清理中断可恢复 | `release-failed` → 重试 | 部分 |
| 磁盘不足优先回收安全缓存 | 无 | 缺失 |
| 共享缓存使用中不清 | 无 | 缺失 |
| 隔离测试仓库 / 模拟远端 | 现有测试都用 fixture / fake git / 注入观察 | 已有（继续沿用） |

---

## 2. 与现有 KOS 规则的冲突及调和

| spec 表述 | KOS 现行规则 | 建议的调和（默认） |
|---|---|---|
| "自动删除""自动回收"（§3.2C、§3.6、§6.2） | 每个破坏性动作都要 A-01 AUTH（`ops/workspace-resources.md:18-20`）；两项禁令（:301-304）；merge 授权必须写明是否删分支 | 默认采用 **自动判定 + 待批清单**。只有 `ephemeral` 且 `kind ∈ {derived_data, cache, scratch}` 的行，可以经任务级 `cleanup_task_resources` 预授权（Assignment 进入 `ready` 时随任务签发，:144）在守卫全过后自动执行。worktree、本地分支、远端分支仍要逐行 AUTH |
| 远端"已启用策略即可自动清理" | BDA + 6 谓词 + 人工执行 | 保持。可以允许"有界类别 + 已合并 + 谓词全过"的批量删除，但 BDA 仍由 Human 签发 |
| §3.5 新状态机 | L-01 六状态 | 不新增持久状态，在 audit 中派生 |
| §3.6 `kos resource ...` CLI | 已有 `kos_ledger_check`/`kos_cleanup`/`kos_lease` | 不建新 CLI 框架。只加一个只读聚合入口（例如 `kos_ledger_check --inventory` 或一个薄脚本），复用共享库 |
| "KOS 启动时 / 定期 / 低磁盘自动触发" | KOS 是文档 + 参考脚本，没有常驻进程 | 不做 daemon、不建 DB（spec §5 Phase 2、§7.4 也这么要求）。触发点放在：handoff/closeout 检查单、CI 的只读 job（远端分支盘点）、adopter 可选的 git hook 或 launchd 示例（non-normative） |
| 关闭 Assignment 前台账必须终态（:110-115） | 实际上 001 带着 17 个 live 行关闭了（`KOS-WORKSPACE-001.md:3174`），因为 `1.0-proposed` 只是 advisory | 002 要决定：closeout gate 对 Kit 自用记录是否硬性生效（见问题 Q4） |

**过度设计提示：** 不建议实现 Subagent 资源继承树、引用计数、通用调度器、共享 DerivedData 并发写协调、事件总线。理由：KOS 没有运行时，只能在记录和检查层落地；这些需求可以用"单 writer + 隔离 worktree + 只读 advisory"覆盖。DerivedData 共享缓存建议直接"按 worktree 隔离 `-derivedDataPath`，任务结束后按尺寸报告"，不做共享。

---

## 3. 资源泄漏根因（按 KOS 实际设计）

| # | 根因 | 证据 |
|---|---|---|
| R1 | **记录流程自己制造分支**：每个记录事件 = 1 个分支 + 1 个 PR；T1 要求 PR N 的分支由 PR N+1 删除，T4 让最后一个分支保持 live。删除动作本身也要一个记录 PR，所以分支数只增不减 | `ops/workspace-resources.md:226-236`；删 RES-25 一个分支用了 #49、#50，新增 RES-40、RES-41 两个 live 分支（`KOS-WORKSPACE-001.md:3180-3192`） |
| R2 | 清理依赖 agent 记得做：reconcile、写回、删除都是"时点规则"，没有触发器 | :101、:232-235；T5 违约记录 PR #24 |
| R3 | 登记范围只有单个 Assignment，而且要手写：box 上 `/workspace/kw001` 有约 25 个工作目录（s0b-work..s10-work、fix*-work、r5-post-* 等，共约 360 MB），只有 RES-1 登记；`uk/` clone 没登记 | 本次 `ls`/`du`（只读） |
| R4 | 执行层被禁：真实 `--apply` 和真实 adapter 两项禁令的前置条件仍未满足（R2F1-01/02、R2S5-04），001 关闭时 G33-A/C/D 又被拒绝 | :309-311、:331；PR #46 |
| R5 | 采用度为零：Kit 未发布，UK 钉在 v0.9.0，UK 没有台账 | `VERSION`；`CHANGELOG.md:6`；`UK:.kos/project.json` |
| R6 | provider 资源（Codex worktree、Grok box clone）不在 KOS 管理范围；macOS 普通用户拿不到全局打开文件探针 | `UK:docs/ACTIVE_WORK.md:339`；`ops/workspace-resources.md:172-174` |
| R7 | squash 合并在本地永远不合格 → 本地分支只能靠 archive tag 或手删 | `kos_cleanup.py:919-930` |
| R8 | 没有磁盘观测：看不到 DerivedData、worktree 的占用 | 无相关代码 |
| R9 | 授权粒度太细：每个分支都要白名单/类别 + merge 授权引用 + 三个 `pr_ref` 键齐全，缺一个就不能删 | RES-25 因三键为 null 卡住（`KOS-WORKSPACE-001.md:3180`） |

数据丢失风险：低。所有路径都 fail-closed，真正的风险来自**台账外的人工删除**和 **`/private/tmp` 的使用**（R3/R6）。

---

## 4. 分阶段计划（KOS-WORKSPACE-002 草案）

**为什么新开 002，而不是 001 的 R6：** 001 已经 `closed`。已关闭的台账只能追加更正（`ops/workspace-resources.md:121`）。001 的 Exit 只覆盖 L-01/L-02/F-01 合同。WBRLG 范围更大（worktree、存储根、磁盘、工作区策略、文档流程）。001 的 R5 拒绝只在 R5 范围内有效，002 可以用新的 Decision 重新立项（例如 Profile 字段），并显式引用 PR #46。复用 001 的 L-01 schema、守卫、BDA、T 规则、两条 review lane、phase doc + AUTH 绑定 digest 的流程。UK 的 host、Xcode、模拟器部分仍按 HD-5 交给 UK 自己的 adopter Assignment（建议命名 `UK-WORKSPACE-ADOPT-001`）。

**和 R5 的衔接：** R5 已经没有待挑项。G33-D（Profile 的 fstype/base 设备、`op` binding）和 W2/W3 重叠，要在 002 里另立 Decision 并引用 PR #46 的拒绝。G33-C（evidence-hold 归档）放到 W5 之后按需处理。001 留下的 17 个 live 行（RES-1、RES-26..41）作为 002 W4 的首批"历史资源"，按 spec §5 Phase 3 末段"先审计分类"处理；不在 002 的 W0 里顺手删。

| 阶段 | 目标 | 交付 | Entry / Exit | 需要的 Decision / AUTH | 测试 | 风险 |
|---|---|---|---|---|---|---|
| **W0 立项** | 写 Assignment、Approach、Plan | 002 Assignment；Approach（本草案定稿）；Plan | Entry：Human 同意立项。Exit：Approach + Plan accepted，reviewer 已命名 | PD-002-APPROACH、PD-002-PLAN、plan_only AUTH | 不涉及 | 低 |
| **W-DOC 文档并入工作 PR**（最先实施） | 停止产生独立的 docs-only 和记录 PR，止住分支增长 | 修订 T0–T5、`pr_ref` 补号、AUTH 消费位置、模板、V-ARC-12 类测试（见 §6） | Exit：一个"工作 PR 自带记录"的试点合并，之后零新增独立写回 PR；`--timeliness` 改为认 GitHub 查询结果 | Decision（修订 `ops/workspace-resources.md` 第五节、`planning-lifecycle.md:88`、模板）；phase AUTH | fixture：写回 PR 不产生自身的写回；查询派生的 squash sha 和 GitHub 一致 | 中：审计轨迹从"写死在 main"改为"main + 平台查询"（§6.3） |
| **W1 只读盘点** | 看见全部资源：跨任务、跨 host、远端、worktree、temp、DerivedData 尺寸 | 只读 `inventory` 报告（扩展 `kos-workspace-reports-v1`）：`git worktree list --porcelain`（含 prunable）、远端分支对照全部 Assignment 台账、task root/provider root/`TMPDIR` 扫描、`du` 尺寸；派生 eligibility 列（§1.5） | Exit：在 Kit box 和 UK host 各跑一次（UK 由 adopter），报告落库，**零删除** | Decision + AUTH（`source_change`，只读工具）；UK 侧要 host 执行授权 | 树不变测试；未登记资源只报告；GitHub 失败 → unobservable | 低 |
| **W2 登记与存储根** | 资源进入登记 | Profile 加 `workspace_roots`（WORKSPACE/SCRATCH/EVIDENCE/CACHE）、`retention` 默认值、fstype 收窄（重议 G33-D 的子集）；模板加 `workspace_policy`；advisory 检查"持久资源不在系统 temp" | Exit：schema minor + 双读；默认行为不变 | Decision（schema minor，引用 PR #46）；AUTH | schema parity；`/tmp`、`/private/tmp` 判定为 advisory 违规 | 中：schema 变更 |
| **W3 判定与 dry-run** | 补齐 eligibility | 本地分支加"PR 已合并 + head 相等"证据路径（squash/rebase）；cherry-pick 用 `git cherry`/patch-id 只作提示，不作删除依据；修 R2F1-02（`ls-remote` 核对 stale tracking、子模块）、R2F1-01（trigger/closeout 从记录推出）；统一清理编排的 dry-run | Exit：§1.12 中"部分"的测试全部变"已有"；变异测试 | Decision（这会触及 G33-A 被拒的项，要新 Decision）；AUTH | spec §5 的 24 项里 22 项（磁盘 2 项放 W5） | 中：改既有测试要事先点名 |
| **W4 门控 apply + 历史资源** | 解除 `--apply` 禁令（仅限 ephemeral），处理历史资源 | 禁令解除 Decision；按行点名的 `cleanup_task_resources` AUTH；先 dry-run 再 apply；001 遗留行逐行分类（release/keep/transfer）；本地分支删除 | Entry：§7 前置条件全部满足。Exit：一次真实 apply 的 receipt 落库，零越界 | 解除禁令 Decision；逐行 AUTH；路径行的执行者和权限由 Human 事先决定（:172-174） | 隔离仓库端到端；中断后重试；并发清理 | **高**：第一次真实删除 |
| **W5 磁盘与 Xcode（adopter）** | 磁盘可观测，缓存可回收 | UK adopter：`-derivedDataPath` 放在 task root 下，并登记为 `derived_data`；尺寸报告；阈值只告警 | Exit：UK 一个试点任务按 L-01 hard gate 关闭 | UK Assignment 自己的 Decision/AUTH | 模拟 low-disk fixture | 中 |
| **W6 远端（最后）** | 远端批量清理 | BDA 有界类别批量删除执行器（仍要 Human 签 BDA），删除后 `fetch --prune` 写回；先处理 16 个 `kos-workspace-001/s33-*` 分支 | Exit：远端只剩 main + 活跃分支；receipt 完整 | BDA（新签）+ merge 授权引用 | 保护分支、ruleset 403、head 不等、GitHub 失败 | 中（外部可见） |
| **W7 调度复用（可选）** | 减少重复建资源 | 模板加 `workspace_policy` 选择规则；"重试时先查已有资源"检查单 | 可以不做或降级为文档 | Decision | 只读/单 agent 场景检查 | 低 |

**顺序依据：** spec §5 Phase 3 要求先登记、再安全存储、再判定、dry-run、GC，远端放在第 8 步；§7.8 要求先只读审计，再逐步开启自动清理。W-DOC 是流程规则，不涉及删除，所以排在 W1 前面或和 W1 并行。

---

## 5. 需要 Human 回答的问题（每题带推荐默认）

| # | 问题 | 推荐默认 |
|---|---|---|
| Q1 | 新开 KOS-WORKSPACE-002，还是重开 001 做 R6？ | **新开 002**；001 保持 closed，只追加更正 |
| Q2 | "自动清理"的边界 | 只有 `ephemeral` 的 cache/derived/scratch 行，在任务级预授权下自动执行；worktree/本地分支/远端分支仍要逐行 AUTH |
| Q3 | 文档 PR 的新规则（§6）选哪个组合 | **(a)+(b)+(c)，(d) 只保留短名单**：记录随工作 PR；合并后的事实改为查询或批量带入下一个工作 PR；写回 PR 不产生自身的写回；独立 docs PR 只允许名单里的场景 |
| Q4 | Kit 自用记录是否从 `1.0-proposed` 转 `1.0`，让 closeout gate 硬性生效 | 先不转；002 W-DOC 之后再决定 |
| Q5 | 001 留下的 16 个远端 `s33-*` 分支和 RES-1 clone | 推荐（最终由你定）：W1 盘点后，在 W6 用一份新 BDA 一次删完；在此之前保持不动 |
| Q6 | 保留期默认值 | 已集成 worktree 24h（沿用现有守卫，spec 写的是 48h），可配置 |
| Q7 | UK 侧的 host/Xcode/DerivedData 部分 | 另开 UK adopter Assignment，由 Codex（MacBook）执行；Kit 不改 UK |
| Q8 | box 上约 25 个未登记的工作目录 | 只在 W1 报告中列出，不删除；你确认后再处理 |

---

## 6. 工作流 W-DOC：文档更新并入对应工作 PR

### 6.1 当前强制产生独立 docs/记录 PR 的规则

| 规则 | 位置 | 作用 |
|---|---|---|
| `pr_ref` "合并后由下一个记录 PR 补齐" | `ops/workspace-resources.md:64` | merge commit、head 只能在合并后写，所以需要下一个 PR |
| 台账外删除后 24h 内写回 | :96-97 | 删除 → 写回 PR |
| Reconcile 时点（任务相关 PR 合并后 24h 内），报告进 History | :101, :105 | 每次合并 → reconcile 记录 |
| Closeout 次序与终态 | :110-121 | closeout 记录 PR |
| T0 分支行在首个推送提交中登记 | :226 | 每个分支（包括记录分支）都是新行 |
| T1 PR N 的分支由 PR N+1 删除并写回 | :230 | 链式依赖 |
| T2 写回滞后不超过 24h，否则开 record-only PR | :232-233 | 强制独立写回 PR |
| T3 合并后 24h reconcile，随下一个记录 PR 进 History | :234-235 | 同上 |
| T4 最后一个 PR 的分支留作 live，由下一次记录事件处理 | :236 | **不终止的根源** |
| T5 违约要追加记录 | :237-238 | 违约 → 再一个 PR（#24） |
| `--timeliness` 检查 T2/T3 | `scripts/kos_ledger_check.py:881-` | 工具强制执行上面的时限 |
| `--consistency` 的 KOS3125/KOS3102：PR 号未知时要先开 PR 再补号提交 | `kos_workspace.py:52,133`，`kos_ledger_check.py:750-763` | 每个 PR 至少两个提交 |
| AUTH 消费记录写在"消费之后的第一个记录 PR" | `ops/planning-lifecycle.md:88` | 消费 → 下一个 PR |
| 模板固化 T1 | `templates/docs/plans/_phase_template.md:27,33`；`templates/docs/assignments/_template.md:131` | 新任务照抄 |
| 测试硬编码 live 行清单 V-ARC-12 | `tests/test_kos_ledger_archive.py:809-835` | 每个记录 PR 都要改测试文件 |
| M-02：合并后的 closeout"可以是文档 PR"，但不递归 | `ops/kos-2.1-operational-maturity.md:18-25` | 已有终止规则，但**只覆盖 M-02，不覆盖 L-01 分支行**，所以 T4 仍然无限循环 |

### 6.2 计数（`main` 上全部 50 个已合并 PR，按文件列表只读统计）

- 全部 50 个里：只改 `docs/` 或 `*.md` 的有 14 个（#4、7、9、10、13、15–18、24、29、31–33）。
- KOS-WORKSPACE-001 时期（#10–#50，41 个）：**纯文档 11 个**，加上**"记录 + 只改 V-ARC-12 测试清单" 12 个**（#34、35、41–50），共 **23 个（约 56%）**，其中 #45 是实质文档修改。真正的工具/测试工作 PR 16 个（#14、19–23、25–28、30、36–40），#11/#12 是 pycache 清理。
- 明确由合并后写回、reconcile 或补号驱动的：#17、#24、#31、#34、#49、#50（另有 #32、#33 是阶段收尾和进场记录）。

### 6.3 选项与取舍

| 选项 | 做法 | 安全 / 审计影响 | 和时限规则的关系 |
|---|---|---|---|
| (a) 记录随工作 PR | 合并前就知道的事实（Decision 原字节、History、台账新行、AUTH 消费）全部写进工作 PR；PR 号用"创建 PR 后追加提交"或者改为允许 `pr_ref` 缺省、由查询补 | 无损：事实在合并前经过 review | 去掉 `planning-lifecycle.md:88` 的"下一个 PR"要求 |
| (b) 合并后的事实改为派生 | squash sha、merge 时刻、run id、`head_ref_deleted` 不写回，由 `kos_ledger_check` 从 GitHub API 只读查询（已有 `LiveObserver`，`kos_ledger_check.py:1176-1205`），或批量带入**下一个工作 PR** | 审计依赖平台可用。缓解：平台不可用 → `UNKNOWN`（fail-closed）；需要时把查询结果的 raw sha256 写进下一个工作 PR | T2/T3 从"24h 内开 PR"改为"24h 内可查询；写入随下一个工作 PR，最迟在 closeout 时写入" |
| (c) 终止规则 | 写回/记录 PR 的分支不登记为新的 `live` 行（或登记即 `released`、随合并删除，`merge_authorization` 写明删除）；T4 不适用于记录分支 | 小幅放宽：记录分支是短命的、只含文档，可以用"合并时删除"代替 BDA 流程；仍要 merge 授权写明 | 直接终止 R1 循环；和 M-02 的非递归规则对齐 |
| (d) 例外名单 | 只有下面这些场景允许独立 docs PR：Assignment 关闭、Human Decision 原字节落库（没有对应工作 PR）、T5 违约记录、安全事件 | 可预期、可审计 | 其余一律随工作 PR |

**推荐默认：** (a)+(b)+(c) 一起做，(d) 保留上面 4 类。代价：(b) 把一部分审计轨迹从仓库移到托管平台，所以 closeout 时必须一次性把查询结果固化写入；(c) 要修订 `ops/workspace-resources.md` 第五节和模板，并调整 V-ARC-12 这类测试，改为从台账推出，不再硬编码。这是规则变更，风险低，适合放在 002 的第一个实施阶段（W-DOC）。

---

## 7. 解除 `--apply` 禁令的前置条件（引用现状）

还没满足的有：R2F1-01（trigger/closeout 从记录推出）、R2S5-04（Profile 没有 fstype 字段）、R2F1-02（stale tracking、子模块）（`ops/workspace-resources.md:309-311, 331`）。都排在 W2/W3。满足之后仍要 Human 签解除 Decision 和逐行 AUTH。真实 adapter 禁令（R2F1-03）放在 W5，由 UK adopter 决定。

## 8. 未能核实的事项

- UK host 上的实际 worktree、`~/.codex/worktrees`、DerivedData 占用、`/private/tmp` 残留：没有访问 MacBook，只看到仓库里的文字记录。
- Grok/Codex adapter 内部是否有 worktree 生命周期接口：仓库里没有相关描述，没有外部核实。
- 本地 box 上 `/workspace/kw001/kos-agent-kit`（RES-1，detached `7b1ee91`，18 个本地分支）没有逐个检查分支状态，也没有改动它。
- "约 56%"是按文件路径分类的结果，没有逐个 PR 读正文确认动机。
