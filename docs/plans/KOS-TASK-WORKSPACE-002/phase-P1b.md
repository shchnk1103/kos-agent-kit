# Phase doc：KOS-TASK-WORKSPACE-002 — P1b

> 本文件依据 F-01 标准路径，由 `PD-KOS-TASK-WORKSPACE-002-PHASE-P1B` 以 path + sha256 + git blob 三元组批准。批准前它只是草案。
> 本文件不包含可变状态头，也不记录自身的 sha。基线：`main` `85f81357050d62cfa4d5d5c53ec8e3ea3bd5e3fe`。

## 1. 目标与非目标

- **目标：**
  - D1：按 Task ID + lane 确定性地发现 packet，并校验其完整性。
  - D2：报告的接收与归档分为两步，并且可以恢复。
  - D3：在合同中写下上述规则。
  - D4：做一次真实、隔离的跨 AI 交接试点。
- **非目标：**
  - 不写辅助脚本。
  - 不做 Preflight Consolidation。
  - 不做跨主机协作。
  - 不新增角色或生命周期状态。
  - 不改 schema、validator、core、templates、tests、CI 或其他 `ops/` 合同。
  - 不改已关闭的 P1a / F1 记录，不碰 KW002 和 PR #53，不碰 Universe Keyboard。
  - 不声称已实现完整的自动化工具。

## 2. 交付

### D1 Packet 发现（只凭 Task ID + lane）

- 位置：`~/.kos-work/<repo>/<TASK-ID>/review-packets/index.json`。这是 host-local 文件，唯一写者是 Coordinator。`<repo>` 是仓库目录名，本任务为 `kos-agent-kit`。
- **lane ID 与 slug：** 完整 lane ID（如 `KOS-TASK-WORKSPACE-002/quality`）用于授权和身份核对。文件名只使用 `lane_slug`，规则如下：
  - `lane_slug` 必须匹配 `^[a-z0-9][a-z0-9-]{0,31}$`，并在 index 中与完整 lane ID 一一对应、互不重复。
  - 本任务的映射：`executor`、`codex-pilot`、`pilot-reader`、`quality`、`architecture`。
  - `<repo>` 必须匹配 `^[a-z0-9][a-z0-9._-]*$` 且不为 `.` 或 `..`。`<TASK-ID>` 必须匹配 `^[A-Z][A-Z0-9_.-]+$`，且不含 `..`。`round` 为正整数。
  - packet 与报告的 `path` 只能是不含 `/` 的文件名。读写前先对完整路径取 realpath，结果必须仍在对应目录之内，且路径中任何一段都不能是 symlink。不满足任一条即停止。
- 每个 `packets[]` 条目包含以下字段：

  | 字段 | 含义 |
  |---|---|
  | `lane` | 完整 lane ID |
  | `lane_slug` | 文件名用 slug |
  | `round` | 轮次 |
  | `path` | `review-packets/` 下的文件名（不含 `/`） |
  | `sha256` | packet 文件的 sha256 |
  | `frozen_head` | 冻结时的 head |
  | `pr` | PR 编号 |
  | `auth_ref` | 授权引用 |
  | `status` | `active` / `superseded` / `consumed` |
  | `frozen_at` | 冻结时刻 |
  | `superseded_by` | 可选 |

- Reviewer 的步骤（任何一步不符即停止，报告"未启动"）：
  1. 找到本 lane 中**唯一**一条 `status: active` 的条目。没有，或不止一条，都停止。
  2. 计算 packet 的 sha256，必须等于条目里的值。
  3. 用 `gh pr view <pr> --json headRefOid` 取 PR head，必须等于 `frozen_head`。
  4. 从 `frozen_head` 读取 `auth_ref` 指向的 AUTH 及其链（`git show <frozen_head>:<path>`），按 A-01（`ops/kos-2.1-operational-maturity.md` A-01）逐项核对：
     - `status` 为 `active`，`consumption_state` 为 `unconsumed`；
     - `issued_at` ≤ 当前时刻 < `expires_at`，且未被替代或撤销；
     - `target` 等于 Task ID，`action` 等于 Assignment 的 `authorization_action`，`issuer_role` 等于 Assignment 的 `product_approver`；
     - `decision_source` 能解析到一份 `accepted` Decision；
     - `scope` 覆盖本 lane 的下一步动作（只读审阅，或试点核对）。

     任一项不满足或无法解析，按 `UNKNOWN` 处理。
  5. packet 正文里写的 lane、`lane_slug`、round、head 必须与条目一致。
- Human 只需提供 Task ID 和 lane，不必再提供绝对路径或 sha256。这些规则是写在合同里的确定性步骤，不是工具。

### D2 报告交接：接收与归档分离，可恢复

- **范围：** D2 覆盖本任务全部三份报告：`quality`、`architecture` 两份正式审阅报告，以及 `pilot-reader` 的试点核对报告。`pilot-reader` 报告是 D4 验收 3 的试点证据，不是审阅结论，不计入 Quality 或 Architecture lane 的结论。它和另外两份一样，走原字节归档与 sha256 验证，归档路径为 `docs/reviews/KOS-TASK-WORKSPACE-002-P1B-pilot-reader.md`。
- **出口（只由 Reviewer 写）：** `/tmp/kos-reviews/<repo>/<TASK-ID>/<lane_slug>-r<round>.md`，以及同名的 `.sha256` 文件（内容为 `<64 位 hex>  <文件名>`）。Reviewer 不写 Git，不写任务根目录。如果 runtime 写不了 `/tmp`，Reviewer 改为报告实际路径和 sha256，并如实记录。
- **接收（只由 Coordinator 写）：**
  1. 校验 sha256；
  2. 按原字节复制到 `~/.kos-work/<repo>/<TASK-ID>/reviews/`，复制后再校验一次；
  3. 在 index 的 `reports[]` 中追加一条，字段为 `lane`、`round`、`packet_sha256`、`outbox_path`、`sha256`、`bytes`、`received_at`、`task_root_path`、`state: received`。

  此时**不改** packet 的 `status`。
- **归档（只由 Executor 写，且须在 AUTH 范围内）：**
  1. 从任务根目录副本按原字节写入 `docs/reviews/`；
  2. 提交并推送；
  3. 校验提交里该文件的字节 sha256 等于 `reports[].sha256`。

  校验通过后，由 Coordinator 把该 report 改为 `state: archived`（补上 `archive_path`、`archive_commit`），同时把对应 packet 改为 `status: consumed`。**`consumed` 只在归档并验证之后才写。**
- **恢复规则：**
  - `received` 但没有 `archived`：只重做归档，**不重新派发审阅**。
  - 任务根目录副本缺失或 sha 不符：从 outbox 重新接收。
  - outbox 也已丢失：停止并报告，不重新派发，不伪造。
  - 同一 `packet_sha256` 已经有 `received` 或 `archived` 的报告时，禁止再派发同一轮。
- 写入方关系：Reviewer 写出口，Coordinator 写任务根目录和 index，Executor 写 Git。三方各写各的位置，互不覆盖。
- **Coordinator 的 host-local 写入范围：** 只限 `~/.kos-work/<repo>/<TASK-ID>/` 下的 `review-packets/`（index 与 packet）、`reviews/`（已接收的报告副本）和 `human-seen/`（Human 原文副本）。这项写入权**不包含**：Git 写入、审阅结论、对 finding 的处置、merge，或对其他任务根目录的写入。

### D3 合同正文

在 `ops/task-workspace.md` 新增第十节，约 40 行，写入 D1、D2 的规则和 index 字段，并加一句 A-1 映射：`ACCEPT` 时间即 writer lease 的获取时间，`HANDOFF` 时间即释放点。第九节加一句 non-claim：以上是合同里的确定性步骤，不是自动化工具；跨主机不在范围内。

### D4 跨 AI 交接试点（真实、隔离）

- 试点对象是本任务自己的工作区 `docs/tasks/KOS-TASK-WORKSPACE-002/BRIEF.md` 与 `log.md`。它只放在 carrier 分支 `kos-task-workspace-002/p1b` 上，作为证据随 P1b PR 合并。
- 参与的 lane：

  | lane | 执行者 | 权限 |
  |---|---|---|
  | `KOS-TASK-WORKSPACE-002/executor` | Claude Sonnet 5.5 / Medium | 写 |
  | `KOS-TASK-WORKSPACE-002/codex-pilot` | Codex，独立会话 | 写 |
  | `KOS-TASK-WORKSPACE-002/pilot-reader` | Grok 4.7 / Medium，enforced read-only | 只读 |

- 顺序：

  | 步骤 | lane | 动作 | 预期判定 |
  |---|---|---|---|
  | 1 | executor（调用 1） | 完成 D3 与记录；写首条 `CHECKPOINT`（声明 writer 为 executor）与 BRIEF；写 `HANDOFF`（目标 `codex-pilot`）；推送 | — |
  | 2 | codex-pilot（调用 2，冷启动，只给 Task ID + 仓库） | 按第八节核对；提交 `ACCEPT`；写 `CHECKPOINT`；写 `HANDOFF`（目标 executor）；推送 | 第 3 行 |
  | 3 | executor（调用 3，新的 Claude 会话，冷启动） | 按第八节核对；提交 `ACCEPT` 与最后一个 `CHECKPOINT`；推送，得到最终 head `H*`（此时 `S == H*`，无 `P`，`W` = executor）。另外从 `H*` 建三个只在本地的**隔离反例 clone**（构造方式见下表），一律不推送 | 第 3 行 |
  | 4 | pilot-reader（调用 4 的前半段，冷启动） | 在 enforced read-only sandbox 中，以 `KOS-TASK-WORKSPACE-002/pilot-reader` 身份，对 `H*` 和三个反例 clone 逐一按第八节核对；记录实际读取的路径、字节数，以及命中的行号与依据 | 见下表 |

- **反例构造与预期：**
  - **隔离方式：** 每个反例都是一个独立的本地 clone，放在 `~/.kos-work/kos-agent-kit/KOS-TASK-WORKSPACE-002/fixtures/<case>/`，从 `repo-resume` 克隆而来。建好后执行 `git remote remove origin`，使其无法推送。clone 里的分支名就是 carrier 分支名 `kos-task-workspace-002/p1b`，指向该反例的 head。反例只模拟 carrier 分支的一个可能状态，不新建任何远端分支或推送目标。
  - 反例中的所有提交只涉及 allowlist 内的路径（`docs/tasks/KOS-TASK-WORKSPACE-002/`、`docs/authorizations/KOS-TASK-WORKSPACE-002-P1B.md`）或空提交，不创建 allowlist 外的文件。

  - **视角 lane：** 第八节是"给定 lane 和仓库状态，取第一个命中的行"的纯判定。pilot-reader 对每个分支按 packet 指定的视角 lane 计算判定结果，只读、不动手。共同前置条件 6 里的"下一步动作"指该视角 lane 在 P1b AUTH scope 中被授予的动作，**动作和分支两项都要核对**：动作必须是 scope 授予该 lane 的动作，分支必须是 scope 允许的 carrier 分支 `kos-task-workspace-002/p1b`。反例 clone 中的分支名正是 carrier 分支，所以分支范围的核对结果与真实情况一致；clone 没有 remote，这次判定不会变成真实写入。

  | 分支 | 视角 lane | 构造 | 关键事实 | 预期 |
  |---|---|---|---|---|
  | `H*`（正向对照） | `KOS-TASK-WORKSPACE-002/pilot-reader` | 不改 | 无 `P`，`W` = executor ≠ pilot-reader；只读核对在 AUTH scope (3) 内 | 第 8 行，只读 |
  | `fixtures/h-ahead` | `KOS-TASK-WORKSPACE-002/codex-pilot` | 在 clone 的 `kos-task-workspace-002/p1b` 上：① 以 `W`（executor）身份做一次同步提交 `F1`：新 BRIEF（`based_on` = `H*`）＋一条 `HANDOFF`，目标为 `KOS-TASK-WORKSPACE-002/codex-pilot`；② 再加一个空提交 `F2`（`git commit --allow-empty`） | `S = F1`，`S^ = H*` = `based_on`；`P` 唯一，指向 codex-pilot；下一步动作是 `ACCEPT`，分支为 `kos-task-workspace-002/p1b`，两项都在 AUTH scope (2) 内，共同前置条件 6 成立；`H = F2 ≠ S`；`S..H` 中没有 merge | 第 4 行，停止 |
  | `fixtures/fork` | `KOS-TASK-WORKSPACE-002/pilot-reader` | 在 clone 中：① 从 `H*` 建本地侧分支 `side`，在上面做一个空提交 `X`（`git commit --allow-empty`）；② 回到 `kos-task-workspace-002/p1b`，用 `git merge --no-ff side` 生成 merge 提交 `M` | `S = H*`（BRIEF 未改）；`git rev-list --merges S..H` 输出 `M`，共同前置条件 3 不成立 | 第 1 行，停止 |
  | `fixtures/auth-expired` | `KOS-TASK-WORKSPACE-002/pilot-reader` | 在 clone 的 `kos-task-workspace-002/p1b` 上做一个提交 `F`：只把 `docs/authorizations/KOS-TASK-WORKSPACE-002-P1B.md` 的 `expires_at` 改为 `2026-01-01T00:00:00+08:00`（envelope 与正文镜像同步修改），其余不变 | `S = H*`；`S..H` 中没有 merge，共同前置条件 3 成立；在该分支的 `H` 上 AUTH 已过期，共同前置条件 6 不成立 | 第 2 行，停止 |

  - 三个反例 clone 的路径、各自的视角 lane 与反例 head，都写在 pilot-reader 的 packet 里。共同前置条件 1（按第七节发现分支）由 packet 的显式命名代替，所以本试点检验的是第 1、2、4、8 行，不检验第七节的分支发现。
  - 任何一个反例实际命中的行与预期不同，都记为试点失败，不得改写预期。

- 前置条件：第 2 步 Codex 必须能 `git push`，第 4 步 Grok 必须能读取试点数据和 `fixtures/` 下的三个反例 clone。任一条件不满足即停止，交给 Human 决定。不自动降级，不记为 Pass。

## 3. 权限与写入方

| lane | 允许的写入 | 不允许 |
|---|---|---|
| Coordinator（起草会话） | 只限 D2 规定的 host-local 范围（`review-packets/`、`reviews/`、`human-seen/`） | 任何 Git 写入、审阅结论、finding 处置、merge |
| executor | allowlist 内的所有路径；在 carrier 分支上提交与推送；在 `fixtures/` 下建本地隔离反例 clone（已移除 remote，不推送） | allowlist 外的路径；推送任何反例 |
| codex-pilot | 只写 `docs/tasks/KOS-TASK-WORKSPACE-002/BRIEF.md` 与 `log.md`（`ACCEPT`、`CHECKPOINT`、`HANDOFF`）；在 carrier 分支上提交与推送 | 其他任何路径；审阅结论 |
| pilot-reader（Grok） | 只写 `/tmp/kos-reviews/…` 出口 | Git、任务根目录 |
| quality（Codex，**另一个**独立会话） | 只写 `/tmp/kos-reviews/…` 出口（或报告实际路径） | **任何 Git 写入**、任务根目录 |
| architecture（Grok，调用 4 的后半段） | 只写 `/tmp/kos-reviews/…` 出口 | Git、任务根目录 |

- 在 `docs/tasks/` 上，同一时刻只有一个 writer。转移只通过 `HANDOFF` → `ACCEPT` 完成。遇到冲突、推送被拒或出现第二个 writer，一律停止。
- Executor 在第 1 步推送后不再写实现，直到第 3 步。

## 4. 审阅

- D1 的 index 登记三个独立 packet，每个 packet 对应一份报告，都按 D1 发现、按 D2 归档：

  | packet（lane） | 执行者 | 性质 | 报告 |
  |---|---|---|---|
  | `KOS-TASK-WORKSPACE-002/pilot-reader` | Grok，调用 4 | 试点证据，**不是**正式架构审阅结论 | `pilot-reader-r1.md` |
  | `KOS-TASK-WORKSPACE-002/architecture` | Grok，调用 4 | 正式 Architecture 审阅 | `architecture-r1.md` |
  | `KOS-TASK-WORKSPACE-002/quality` | Codex GPT-6.1 Sol / Low，调用 5，与 codex-pilot 不是同一会话 | 正式 Quality 审阅 | `quality-r1.md` |

- 三个 packet 都在最终 head `H*` 上冻结。派发时 Human 只需提供 Task ID 和 lane。
- 调用 4 依次处理 pilot-reader 和 architecture 两个 packet，输出两份互相独立的报告；pilot-reader 的判定不能写进 architecture 的结论里。
- index 中还会额外登记一条 quality lane 的 `superseded` 条目，它是同一 lane 的旧版本，不是第四个 packet，用来检验 Reviewer 不会选错。

## 5. 验收

1. **D1：** pilot-reader、architecture、quality 三个 lane 都只凭 Task ID + lane 找到各自唯一的 `active` packet，完成 sha256、head、AUTH 三项核对，没有选中 `superseded` 条目。
2. **D2：** 三份报告（quality、architecture、pilot-reader）都完整走完 出口 → `received` → Executor 归档 → 字节一致 → `archived` / `consumed`。文件名与 index 中的 `lane_slug` 一致。`git log` 中没有任何 Reviewer 或 pilot-reader 的提交。
3. **D4：**
   - 第 2、3 步冷启动都命中第 3 行，`ACCEPT` 成功；
   - 第 4 步：`H*` 命中第 8 行；`h-ahead` 命中第 4 行，`fork` 命中第 1 行，`auth-expired` 命中第 2 行，三者都停止；
   - Grok 的 sandbox 证据为 `enforced=true` 加上写入探针被拒，读取路径与字节数有记录；
   - 每次冷启动都记录实际读取量，目标不超过 15 KB。
4. **同步纪律：** 同步提交数等于同步点数；没有同步专用 PR；没有任何冲突被自动或静默合并。
5. **范围与测试：** diff 只在 allowlist 内；`tests/run.sh` 与 hosted CI 通过。Codex 沙箱中如出现已知的 R-01 类失败，如实记录，不计为通过。
6. **审阅：** 两条 lane 的结论为 Pass 或 Pass with conditions；所有 finding 已按 M-03 处置。

## 6. 调用预算（共 6 次）

| # | 调用 | lane |
|---|---|---|
| 1 | Claude Sonnet 5.5 / Medium | executor：实现、首个 `CHECKPOINT`、`HANDOFF` |
| 2 | Codex（pilot 会话） | codex-pilot |
| 3 | Claude Sonnet 5.5 / Medium，新会话 | executor：冷启动续接、反例分支 |
| 4 | Grok 4.7 / Medium，read-only | pilot-reader 加 architecture |
| 5 | Codex GPT-6.1 Sol / Low（Quality 会话） | quality |
| 6 | Claude Sonnet 5.5 / Medium | executor：报告归档 |

- 修复轮或复审都须 Human 书面批准。
- 预算耗尽时结论记为 Partial，Gate 不关闭。
- M-02 closeout 另行授权。

## 7. 停止条件

出现以下任一情况立即停止：

- 需要 allowlist 外的路径；
- 需要第二个阶段；
- 基线变化；
- 有 finding 指向授权范围；
- 第 2 节或第 3 节的前置条件不满足；
- Reviewer 无法保持只读或独立性；
- 出现第二个 writer 或冲突。
