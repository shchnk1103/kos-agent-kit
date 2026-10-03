# KOS-WORKSPACE-001 R2 S6（kos-sim lease helper）合并后核验，含 record-only PR #24 — Architecture

| 项 | 值 |
|---|---|
| 审阅者 / 身份披露 | 审阅者为 `KOS Architecture Reviewer`（agent id `fcb4dac4-3537-48b6-9d1b-1659f0fe9f9e`），独立于执行线（iOS开发大师 / Executor），受 DoubleShy0N 指派为 Architecture reviewer。如实披露：与执行线共享同一台主机（box）与同一 gh 账号 `shchnk1103`。本报告不自行认定独立性，是否满足 required-independent 由 Human 最终判定。 |
| 核验时间 | 2026-10-02 23:09:54–23:20:35 Asia/Shanghai（+08:00；API 返回的 `Z` 时间均已换算） |
| 仓库 / main HEAD | `shchnk1103/kos-agent-kit`。`main` = `c2280de3ba399865e09aacfef35717f8d099ec26`（tree `af844041…`），单 parent `a2b5a18f54ba358b2dcb55ad2083a3b1bda7a258`，提交时间 23:06:43；23:20:35 复查未变 |
| PR #24（REC-1） | head `467f2143d8d86507d5ead8ae76c73474b90adcd4`。squash 为 `a2b5a18…`（tree `46e58b00…`），单 parent **`bc429c4e668ccf0caa24157044635e1ab63f7338`**，合并时间 22:26:24 |
| PR #25（S6） | head `bc4481d4e892ac0e0aba55e3f2dcfd7d90c0415d`，squash 为 `c2280de…`，合并时间 23:06:43；当前没有打开的 PR |
| 方法 | 只用 `gh api` GET 与 tarball GET，未 clone，无任何 GitHub 写操作。`/workspace/kw001/**` 只读（读取 human-seen 并做一次 `git worktree list`），未作任何修改。自有副本 `r2s6/t-bc429c4`、`t-a2b5a18`（206 个 blob）、`t-c2280de`（212 个 blob）均与 tree 逐一比对，0 个不一致。本轮全部 Python 运行均带 `-B` 或 `PYTHONDONTWRITEBYTECODE=1`，事后核查未产生新的 `.pyc` |
| 已核 sha256 | 见下表 |

| 文件 | sha256 |
|---|---|
| T5 原文 `2026-10-02-2205-T5-S5-reconcile-overdue.md`（box） | `aa48030ddab652a32d08c60b26d3c6a00a3af29106c42ffa7db66ce5c397d366`；落库方式为 EV:624–656 围栏内逐字节嵌入（3869 字节，提取后一致） |
| [1615] | `afbf6b2dc563fc7bfc202fe73e5571cabf71050d6ad870cc62e8dcc50aca4318`（落库文件与 box 源文件 cmp 一致） |
| 我的 S5 报告（落库） | `a0078715b8654dd162f98c5a1e53372725625aaa50a17c2c9818bba41a0c4f1c`，与本地原件 cmp 一致；**落库的不是 `3e3098fd…`** |
| Quality S5 报告（落库） | `6a386c9f56ad039fc89fd2d53851ade841b0fbd94bb2433b8f1678384d5f16a4`，与本地原件 cmp 一致 |
| `scripts/kos_lease.py` | `4357a3df…8e63` |
| `tests/test_kos_lease.py` | `db261a41…0eff` |
| `scripts/kos_workspace.py` | `261d33d5…cfa7` |
| `tests/fixtures/kos_lease_cases.json` | `3da596dc…b1b1` |
| Assignment @c2280de | `f64a3c8a…c24d` |
| 本审对抗测试 `r2s6/adv/test_adv_r2s6.py` | `6cfd5fe1b7832308d60b5f8dc82354d2d8f9e4a8b264bc8ddc32c1c3183ec433` |

**缩写：** AS = `docs/assignments/KOS-WORKSPACE-001.md`；EV = `docs/evidence/KOS-WORKSPACE-001-R2-implementation.md`；DS = `docs/reviews/KOS-WORKSPACE-001-R1-disposition.md`；P = phase doc `docs/design/kos-workspace-001-phase-R2.md`；D = 设计 Rev 3 `docs/design/kos-workspace-001-resource-ledger-lease-planning.md`；KL = `scripts/kos_lease.py`；KW = `scripts/kos_workspace.py`；TL = `tests/test_kos_lease.py`；[T5] = 上述 T5 原文；[1615] = `docs/product-decisions/human-seen/2026-10-01-1615-S5-findings-disposition.md`。

行号默认以 `c2280de` 为准，另注明 @a2b5a18 的除外。

## 1. 结论

**结论：Pass with conditions，不阻塞 S7。**

S7 开始前须满足两件事：
- 按 [1615] E-1 (iii) 起草合并修复的 Decision + AUTH；
- 在该草案中一并裁定 R2S6-06（5 个“归 S7”却涉及代码的 carried 项）。

逐项判断：
- **PR #24 的 T5 处理忠实于 P:281（R2A-18）与 [T5]。**
  - 违反记录：AS:1722–1732；
  - merge 条款暂停：Oct 1 15:39:30 合并之后，到 Oct 2 22:20:30 REC-1 建分支之前，activity 中没有任何合并、推送或删除事件；
  - 交 Human 处置并获确认：22:02；
  - 按 M-03 登记残余项 `T5-REC-1`（open → resolved）；
  - 改动只在 W 内；
  - [T5] 全文与 Human 原话已逐字节写入 EV。
- **逾期期间没有应被阻止却发生的合并。**
- **S6 文件范围合规。** S3、S4、S5 交付物与冻结路径相对 bc429c4 零 diff；`kos_lease.py` 已纳入 tool guard。
- **lease 设计符合 D:452–474 与 P:197–201。** 已核的方面：原子创建、per-kind `flock`、`O_NOFOLLOW`、损坏文件 exit 2、身份不可得时不回收、PID 复用 / boot_id 判定、TTL / 心跳、移交需接收方确认。
- **8 项对抗测试全部通过。**
- **新增 2 个 Minor：**
  - R2S6-01：base 设备保护依赖操作者传入的 `--base-env-id`；
  - R2S6-02：时钟回拨时抛出未捕获的 `RuntimeError`，exit 1 且不输出 JSON，不符合 §3.3 UNKNOWN=2。
  - 当前只有 fake adapter，二者都不造成实际破坏，但必须在接入任何真实 adapter 之前修复。
- **另有 1 个 Minor：** R2S6-06，carried 项的承接方没有改代码的权限。
- 其余为 Note。

## 2. PR #24（REC-1，record-only）

### 2.1 时间线与 T5

时间均为 +08:00，来源为 activity、timeline、runs。

| 时刻 | 事件 |
|---|---|
| 10-01 15:39:30 | PR #23 合并（bc429c4），T3 期限为 10-02 15:39:30 |
| 10-01 15:39:30 → 10-02 22:20:30 | activity 中**无任何事件**：没有合并、删除或推送。逾期期间未发生应被阻止的合并 |
| 10-02 22:02 | Human 逐字确认 [T5]（AS:1716–1720，EV:659–663） |
| 22:04:45–22:04:55 | 补做 reconcile：RES-1..14 drift none，无未登记行（AS:1733–1741，EV:665 起）。我核对平台现状，与之一致 |
| 22:20:30 | RES-15 `branch_creation` `45260117778`（after `5a8ccc7`） |
| 22:20:28 / 22:25:11 | 提交 `5a8ccc7` 与 `467f214`（push `45260535255`，fast-forward）；timeline 无 force-push |
| 22:21:42 / 22:26:06 | 两个 head 全绿：run `37019216172` / `37019743935`，3.10 / 3.12 / GitGuardian 均 success |
| 22:26:24 | squash 为 `a2b5a18`，单 parent `bc429c4` |
| 22:27:16 | push run `37019882949` success |

### 2.2 文件范围（bc429c4 → a2b5a18）

只改了 2 个文件，均在 W 内：

| 文件 | 改动 | 依据 | 判定 |
|---|---|---|---|
| AS | `updated_at`（L12）；envelope `kos.resource-ledger` 新增 RES-15 行（@a2b5a18 AS:314–327）；Resource Ledger 派生表新增 1 行（@a2b5a18 L522）；Current Status 的“Next handoff”“Residuals”两行（@a2b5a18 L383–384）；History 只追加（@a2b5a18 L1682–1725）。`current_phase` 未改 | [T5] F-3 第 1 点（登记 RES-15）；F-1（违反记录）；W | 合规 |
| EV | 只追加（前缀逐字节相同，612 行 → 930 行）：[T5] 全文、Human 原话、F-2 reconcile 报告、环境检查、推送前后记录 | [T5] F-2、F-3 | 合规 |

没有代码、schema、测试、AUTH 正文或 Decision 的改动，也没有新增文件。

**授权是否完全吻合：** [T5] F-3 列出的内容是 F-1、F-2、[T5] 全文和 Human 原话。Current Status 两行和派生表属于 RES-15 登记与 History 追加的派生镜像，W 允许，判为在授权内。合并依据是 F-4 一次性恢复的 M-REC，合并前全绿，§7.4 第 9 项 open 0（AS:1750–1758）。

### 2.3 RES-15

- PR #24 分支 `kos-workspace-001/r2-rec-1-t3-s5-overdue`，命名符合 P:274 的 `r2-rec-<n>-<slug>`。
- 第一个提交登记为 `executor_clock`，同一 PR 内更正为 `platform_event` 22:20:30，与 `45260117778` 一致（T0）。
- PR #24 内**没有 `pr_ref`**，S6 才补齐，见 R2S6-07。

## 3. S6 核验表

| # | 项 | 结果（独立核对） | 判定 |
|---|---|---|---|
| 1 | main / parent | `c2280de`，单 parent `a2b5a18` | 成立 |
| 2 | PR #25 提交 | `fbd84e0`（22:53:45）、`bc4481d`（23:05:11）；push `45264126580` 为 fbd84e0 → bc4481d（23:05:24，fast-forward）；timeline 只有 committed×2 / merged / closed，无 force-push | 成立 |
| 3 | final head checks | run `37024500057`：3.10 `110895562378`（23:06:17，Python 3.10.21，“Ran 224 tests … OK”）、3.12 `110895561982`（23:06:17，3.12.14，224 OK）、GitGuardian `110895556259`（23:05:52），均早于合并 23:06:43 | 成立 |
| 4 | 其他 run | fbd84e0 run `37023161856` success（22:55:17）；push run `37024650731` success（23:07:31） | 成立 |
| 5 | 本地测试（3.13） | `TMPDIR=/dev/shm/…` 下 224 项 OK；默认 `/tmp` 下 20 项 FAIL，全部在 `test_kos_cleanup`，与执行方披露一致（第 8 节） | 成立 |
| 6 | 记录校验 | scratch root（templates + Assignment + 9 份 Decision 放在 `docs/decisions` + 全部 AUTH），`kos_validate --as-of 2026-10-02T23:15:00+08:00`：pass，只有 `KOS2006`。`kos_ledger_check --consistency --accept-proposed`：exit 0，只有 info 级 `proposed_version_non_authoritative` | 成立 |
| 7 | 文件范围 | 见第 4 节 | 成立 |
| 8 | [1615] 与 Human 原话 | 落库文件 sha256 `afbf6b2d…4318`，与 box cmp 一致；Human 原话见 AS:1760–1765 | 成立 |
| 9 | E-4 | AS:1773–1776 记下更正：正确表述为 KOS Architecture Reviewer、独立于执行线、共享主机与 gh 账号、独立性由 Human 判定。S4 报告字节未改（第 6 行仍是旧措辞，sha256 仍为 `710ce285…`），按 E-4 处理 | 成立 |
| 10 | tool guard | TL:728–761 `ToolGuardTests.test_kos_lease_tool_guard`：未使用 superseded 函数；未 import ledger、plan 或 cleanup；S6 码无冲突；token 都在码表内；exit 码为 1 或 2；`kos_lease.py` 可执行（tree mode 100755） | 成立（我 S5 承接项 6） |
| 11 | `current_phase` | AS:10 写“REC-1 … merged (PR #24, a2b5a18…); S6 … in progress”，`updated_at` 23:05:00，早于提交时间 23:05:11 | 成立（合并后由 S7 同步） |

## 4. S6 文件范围（a2b5a18 → c2280de，12 个文件）

**依据：** P:142 S6 文件列；W；SUPP-1 第 5、6 项（`docs/product-decisions/KOS-WORKSPACE-001-phase-R2-approval.md` L98–99）。

| 文件 | 改动 | 归属 | 判定 |
|---|---|---|---|
| `scripts/kos_lease.py` | 新增，773 行，100755 | S6 列 | 合规 |
| `scripts/kos_workspace.py` | 只在末尾追加（前缀逐字节相同，109361 → 110891 字节）：`S6_CODES` KOS3204–3211 带冲突检查，以及 L-02 常量（KW:2110–2138） | S6 列（只追加） | 合规 |
| `tests/test_kos_lease.py` | 新增，764 行，25 项测试 | S6 列 | 合规 |
| `tests/fixtures/kos_lease_cases.json` | 新增 | S6 列 | 合规 |
| `tests/fixtures/kos_workspace_vrows.json` | 新增 `S6` 列表 V-L02-1..3、5..13，与 P:142 V 列一致 | S6 列 | 合规 |
| AS | envelope 改动 RES-14 / 15 / 16 与 `updated_at`（W）；`current_phase` 与 Stage dependencies（SUPP-1 第 5 项）；Current Status、派生表、History 追加（W） | W / SUPP-1 #5 | 合规 |
| EV | 只追加 | W | 合规 |
| DS、review-index | 只追加 | SUPP-1 #6 | 合规 |
| 两份 S5 报告、[1615] | 新增，原字节 | SUPP-1 #6 | 合规 |

**相对 bc429c4 的零 diff 检查（cmp）：**
- 文件：`kos_ledger_check.py` 与其测试、`kos_plan_check.py` 与其测试、`kos_cleanup.py` 与其测试、`kos_cleanup_world.json`、`kos_validate.py`、`tests.yml`；
- 目录：全部 `schemas/`；
- 设计：phase doc 与设计 Rev 3；
- AUTH：AUTH-R2、BRANCH-DELETE、S4-LEDGER-FIX；
- 其余：全部 PD。

结果：S3、S4、S5 交付物与冻结路径零 diff。

## 5. lease 分析与对抗结果

### 5.1 与设计对照

| 规则（D:452–474；P:197–201） | 实现（file:line） | 判定 |
|---|---|---|
| 位置 `<root>/<kind>/<id>.json`，`--lease-root` 可覆盖 | KL:67、KL:190–222、KL:382 | 符合 |
| schema v1，未知版本或不合 schema 拒绝（exit 2） | KL:224–244（64 KiB 上限、拒绝 NaN 等非有限值、`evaluate_lease_file`、lease_id / kind 与文件位置一致）；KW:937–978 另做语义检查：`expires == heartbeat + ttl`，且 heartbeat 不早于 acquired | 符合 |
| 原子获取：排他创建，不覆盖 | KL:270–280，临时文件经 `O_EXCL\|O_NOFOLLOW` 写入后 `link`；KL:516–527 在 per-kind `flock` 下先扫描冲突再创建 | 符合 |
| mode 兼容 | KL:520，exclusive 与任何 lease 互斥，shared-read 可共存 | 符合 |
| TTL ∈ [60, 3600]、缺省 900、心跳 ≤ ttl/3 | KL:338–345、KL:431–442；KW:2133–2136 | 符合 |
| 只由 owner 续约（owner 元组全等） | KL:329–330、KL:546；过期后不能续约（KL:549） | 符合（元组只是协作约定，不是认证，见 R2S6-04） |
| owner 身份 | KL:151–169 取 `/proc/<pid>/stat` 第 22 字段并结合 `btime` / `SC_CLK_TCK`；KL:127–134 取 boot_id；KL:309–326 中 host 不同或探针缺失为 unknown，boot_id 不同或 pid 不存在 / 启动时间不同为 absent | 符合（V-L02-8 / 13） |
| 回收：过期且 owner 不存在 | KL:638–674：未过期或 owner present → `lease_not_reclaimable`；unknown → `lease_owner_identity_unavailable`（exit 2）；先写 `_reclaimed/<id>.<UTC>.json` 再删除 | 符合 |
| 过期 lease 不会被 acquire 隐式回收 | KL:517–522 冲突扫描不看是否过期（B02 已证） | 符合 fail-closed |
| 移交需接收方确认，不继承授权 | KL:577–636；事件中写 `inherits_authorization: false` | 符合 |
| 审计事件 | KL:475–486（`lease_event`，按 reports schema 校验）；hold 只报 acquire / 最后一次 renew / release（KL:716–739） | 符合 |
| base 设备只读、非租约不可操作 | KL:687–714 | 符合；但 base 集合由操作者输入，见 R2S6-01 |
| Kit 与项目边界 | 只附带 fake adapter（KL:176–187，`performed: false`），`--adapter` 只能选 fake（KL:427） | 符合 D:26、D:484–485 |
| 退出码（§3.3） | KW:2115–2122：`lease_file_invalid` / `lease_owner_identity_unavailable` 为 2，其余为 1，用法错误为 64 | 基本符合；时钟回拨路径例外，见 R2S6-02 |
| 只读 status | KL:676–685 不创建目录（B08 已证） | 符合 |

- **非 finding 说明：** `op` 不检查 AUTH 中的 `kos.environment-lease` 绑定（D:443–449）。P:142 的 S6 行与 V-L02-5 只要求拒绝非租约操作，正式 binding 推迟到 R5（P:93、P:337）。本步不判为缺陷，S7 合同应写明。
- **新码：** KOS3204–3211 位于 KOS32xx（reservation / lease）段，只追加并带冲突检查，须进入 S7 登记表（DS 中 R2S5-05 的落点已写明）。

### 5.2 对抗测试

`r2s6/adv/test_adv_r2s6.py` 共 8 项，lease root 都在 `/tmp/r2s6adv-*` 临时目录下。3.13 运行结果“Ran 8 tests … OK”，`~/.kos` 运行前后都不存在。

| # | 场景 | 结果 |
|---|---|---|
| B01 | 并发 acquire：12 个线程，再加 6 个真实进程 | 线程恰好 1 个 exit 0、11 个 exit 1；进程恰好 1 个 exit 0、5 个 exit 1；只生成 1 个 lease 文件 |
| B02 | stale lease：过期但 owner 存活 / 未过期但 owner 不存在 / 过期 lease 阻挡 acquire / 过期后续约 / 过期且 owner 不存在 / boot_id 变化 / 其他主机 | 前两种不回收，过期 lease 阻挡 acquire（`lease_conflict`），过期续约报 `lease_expired`；过期且 owner 不存在时回收并写记录；boot_id 变化判为 absent 并回收；其他主机 exit 2 `lease_owner_identity_unavailable` |
| B03 | 损坏文件：截断、二进制、超过 70 KB、空文件；lease 文件是指向外部的 symlink | renew / release / reclaim 均 exit 2 `lease_file_invalid`；同 kind 其他 acquire 也 exit 2（fail-closed）；symlink 不被跟随，外部文件保留，symlink 也不被删除 |
| B04 | kind 目录或 `_reclaimed` 是 symlink；kind / lease-id 中含 `../`、`/`、`kos.*`、`.`、`_` 开头，或长度超过 128 | 全部 exit 64，外部目录为空。**lease root 的上级路径是 symlink 时被接受**（R2S6-05） |
| B05 | 时钟回拨 10 分钟后 renew；未来时间（2099）的 lease | **回拨：未捕获 `RuntimeError`**（R2S6-02），lease 文件未改。**2099 的 lease：结构有效，status 返回 0 且无提示，十年后仍不可回收（`lease_not_reclaimable`），持续阻挡该资源**（R2S6-03） |
| B06 | 冒用 owner：复用 lease 文件中公开的 owner 字段，再传 `--owner-pid` | **release 成功**（R2S6-04） |
| B07 | 不传 `--base-env-id`，对 golden 设备执行 erase | **adapter 被调用**（fake，`performed: false`）；传入该参数后被拒绝（R2S6-01） |
| B08 | 对不存在的 root 执行 status、renew | 不创建任何目录；renew 报 `lease_absent` |

## 6. [1615] E-1..E-4 与 R2S5-01 / 02

| 项 | 默认处置（[1615] 行号） | S6 的落实 | 判定 |
|---|---|---|---|
| E-1 | (i) S6 照常进行；(ii) **立即禁止**对任何真实路径（含 RES-1）运行 `kos_cleanup --apply`，closeout 也不得依赖它；(iii) S7 开始前起草合并修复的 Decision + AUTH，范围为 cleanup、ledger_check 及其测试（L18–27） | AS:1767–1769 记录禁令；DS:757–758 中 R2S5-01 / 02 为 carried（E-1 修复批）；`kos_cleanup.py` 零 diff；执行方声明未以任何模式对真实路径运行该工具。我平台侧不可见，只能核实代码未变、禁令已入记录 | 落实；禁令持续有效 |
| E-2 | S5–S9 每步接受“托管 3.10 / 3.12 + 本地 3.13”，标明偏差即可（L28） | AS:1770–1771；EV:1006 | 落实 |
| E-3 | “不建 worktree”包括 fixture 与临时目录（L29） | AS:1772；lease 测试不涉及 worktree | 落实 |
| E-4 | 身份措辞更正，S4 字节不动（L30） | AS:1773–1776 | 落实 |
| §0 | 1442 D-E / D-F 中的代码修复项改记为“carried，待 E-1 AUTH”（L13–14） | DS:782–785 补注 | 落实；残留不一致见 R2S6-06 |
| §2 | RES-14 `pr_ref` 补齐；R2S5-04 / 09、S5-Q-05 / 06 / 08 列入修复批；R2S5-05 / 06 / 08、S5-Q-09 归 S7（L32–49） | DS:757–780 | 落实 |

- **R2S5-01 / 02 的拦截效果：**
  - 代码未修，在 E-1 修复批中；
  - 文字禁令已被 Human 确认并记入 AS:1767–1769；
  - 本 box 的 `/tmp` 与 `/workspace` 在 overlay 上，文件与目录的 `st_dev` 不同（实测文件 40、目录 39），对真实路径执行 `--apply` 时所有路径行都会 fail-closed，报 `virtual_or_foreign_mount`。这是附带的物理屏障，但**不能替代禁令**：换到 ext4 主机上 R2S5-01 / 02 仍可复现。

## 7. 分支

| RES | 平台（23:1x 时 GET） | 台账（c2280de） | 判定 |
|---|---|---|---|
| RES-14 `r2-s5-cleanup` | 404。`branch_deletion` `45263300015`，22:56:16，**before `3db47c2e…`**；PR #23 `head_ref_deleted` `32343153859`，22:56:16 | released；`pr_ref` {23, 3db47c2, bc429c4, M-S1..S9}（AS:302 起），与 pulls/23 的 head / merge 一致，不是自引 | 一致 |
| RES-15 `r2-rec-1-t3-s5-overdue` | 404。`45263365945`，22:57:01，**before `467f2143…`** = pulls/24 head；PR #24 `head_ref_deleted` `32343206574`，22:57:02 | released；`pr_ref` {24, 467f214, a2b5a18, **M-REC**}（AS:325 起）。M-REC 在 BRANCH-DELETE AUTH 的 `merge_authorizations` 中（`docs/authorizations/KOS-WORKSPACE-001-R2-branch-delete.md` L34） | 一致 |
| RES-16 `r2-s6-lease-helper` | 200，`bc4481d`，`protected: false`；创建事件 `45263106911` 22:54:05 | live，`platform_event` 22:54:05，baseline a2b5a18；`pr_ref` {25, null, null, M-S1..S9}（AS:348 起），PR 内已写 number | 一致；head / merge 须在 S7 补齐 |
| RES-1 | clone 存在；只有主 worktree（`bc4481d [r2-s6-lease-helper]`） | live | 一致 |
| RES-2..13 | 404（与 S5 时相同） | released | 一致 |
| 未登记 | matching-refs 只有 `main` 与 RES-16 | — | 无漂移 |

**T1 顺序（RES-14 / 15）：**
1. fbd84e0 全绿 22:55:17；
2. 谓词核对：RES-14 22:56:12–15，RES-15 22:56:56–57:00（执行方记录，AS:1836–1856）；
3. 删除：RES-14 22:56:16，RES-15 22:57:01；
4. 写回 push 23:05:24；
5. bc4481d 全绿 23:06:17；
6. 合并 23:06:43。

顺序成立。

**其余核对：**
- **24h（T2）：** 删除到写回进入 main 约 10 分钟。
- **T3：** PR #24 合并后的 reconcile 在 23:02:22（RES-1..16 drift none，AS:1862 起），早于期限 10-03 22:26:24。
- **receipt：** N-1 的 403 完整响应体与我 GET 的逐字一致；仓库 private / User；N-5 protected false；N-2 的 activity id 与 before 值和我的 GET 一致。
- **AUTH 状态：** BRANCH-DELETE AUTH 为 `active` / `unconsumed`，到期 2026-12-31 23:59:59。

## 8. 披露的本地偏差与环境

- **`TMPDIR=/dev/shm`：** 已核实。
  - `/`、`/tmp`、`/workspace` 是同一个 overlay。新建目录 `st_dev` 为 39，新建文件为 40；`uptime -s` = 2026-10-01 18:18:39。`/dev/shm` 是 tmpfs，只有一个设备号（49）。
  - `test_kos_cleanup` 用真实 `lstat` 取 `st_dev`，用注入的探针取 fstype。在 tmpfs 上设备一致，且 fstype 是注入的 ext4，所以**测试语义不变**。
  - 默认 `/tmp` 下 20 个失败全部是 `virtual_or_foreign_mount`，即工具更保守，不是更宽松。托管 runner 不受影响，CI 224 项全绿。
  - 我 S5 时的对抗测试在重启前（10-01 15:4x）运行，结论不受影响。
  - 测试封闭性已列入 E-1 修复批（DS:791–793），见 R2S6-08。
- **Python 3.13 只在本地：** E-2 已追认，EV:1006 标明了偏差。
- **环境清单：**
  - `pip list --user` 仍是 `mss 10.2.0` 和 `websockets 17.1`；websockets 的归属维持 [1442] D-B 的 Human 裁定（不是 Executor 所为，不卸载）。
  - 执行方的检查窗口（22:03 / 22:28 之后）内，没有安装行为，也没有新的 `.pyc`，与我的复查一致。
  - 以下写入在执行方的会话窗口之外，执行方清单未列出：`/tmp/cdpvenv` 虚拟环境（`websocket_client-1.9.2`、`pip-25.1.1`，10-02 13:34）、`~/.cache/pip` 的 HTTP 缓存（13:34:08）、`websockets` 的 `.pyc`（08:43、12:36）、npm `ws` 8.22.0（09:41，REC-1 已披露）、平台写入的 `/usr/local/bin/cursor-agent-store-fuse*`（22:34，S6 已披露）。
  - 我无法据此把这些写入归于任何一方，见 R2S6-09。

## 9. open 计数

- **来源：** `docs/reviews/KOS-WORKSPACE-001-R2-*.md` 与 `R1-closeout-*`（@c2280de）。按行首定义独立提取，共 19 个族，**合计 180 个 ID**，每族编号连续：
  - 旧有 17 个族共 161 个；
  - 新增 R2S5（10 个）与 S5-Q（9 个）；
  - 尚无 R2S6 / S6-Q。
- **与处置记录比对：** DS 自 L363 起的唯一 ID 正好 180 个，与提取结果双向差集为空；R2S5-01..10 在 DS:757–766，S5-Q-01..09 在 DS:772–780。DS:794–799 计数为 fix 16（fix now 3、E-1 修复批 9、S7 4）、accept 3，open 0。**我核对的结果相同：open 0。**
- **carried 去向：**
  - E-1 修复批 9 项；
  - S7 4 项；
  - 另有补注 DS:782–788，其中 5 个旧项的承接方存在问题（R2S6-06）。
- **`current_phase`：** 已同步到“S6 进行中”（AS:10）。

## 10. Findings

| ID | 严重度 | file:line | 内容 | 建议 |
|---|---|---|---|---|
| R2S6-01 | Minor | KL:426、KL:689–696；D:478–481；V-L02-5 | base 设备（golden 模板）的保护只看操作者传入的 `--base-env-id`，不读 Assignment `kos.environment-reservation` 的 `base_env_id` 或 Profile。不传该参数时，持有 exclusive lease 的调用方可以 erase 或 delete base 设备（B07：fake adapter 被调用）。这与 R2S5-02 同类，都是破坏性守卫的输入没有绑定到记录 | 接入任何真实 adapter 之前修复：从记录解析 base 集合；破坏性操作在 base 集合无法解析时 fail-closed（exit 2）。纳入 E-1 修复批或 S7 合同，由 Human 裁定载体 |
| R2S6-02 | Minor | KL:498–502（`_checked` 抛出）；KL:552、KL:630（renew / accept 写入新的 `heartbeat_at`）；KL:749–757（只捕获 `UsageError`） | 时钟回拨（now 早于 acquired_at）时 renew 或 accept-transfer 抛出未捕获的 `RuntimeError`。CLI 以 Python 默认的 exit 1 退出并打印 traceback，不输出 JSON，与 §3.3 的“UNKNOWN 为 2、输出确定性 JSON”不符。数据侧安全：写入前已检查，文件未改 | 检测 now 小于 heartbeat_at 或 acquired_at（容差由 S7 合同定），以 UNKNOWN 处理并 exit 2（P:158 已把 `clock_skew` 列为必需 token；但现有 KW:100 `KOS3515` 映射为 EXIT_BLOCKED=1（KW:42），因此需另立 lease 用的 exit-2 码，或由 S7 / E-1 裁定沿用哪个码）；`execute` 兜底捕获内部错误，输出 exit 2 的 tool_result |
| R2S6-03 | Note | KW:972–977；KL:305–306、KL:676–685 | 未来时间（如 2099）的 lease 结构有效，永不过期也不可回收，status 返回 0 且没有提示，会持续阻挡该资源（B05）。属于可用性风险，不是破坏性风险 | `acquired_at` 或 `heartbeat_at` 晚于 now + 容差（建议 ≤ 300 s，由 S7 合同定）时报 `lease_file_invalid` 或 `clock_skew`（exit 2）；status 标出这类异常 |
| R2S6-04 | Note | KL:329–330、KL:390、KL:466–473、KL:619 | owner 元组不是认证。同一 uid 的任何进程，只要复用 lease 文件中公开的字段并传入 `--owner-pid`，就能 renew、release 或 offer-transfer（B06）；accept-transfer 只核对接收方的 `{task, lane}`。这符合设计“元组全等”的字面，但只是协作式约定 | S7 的 ops 合同写明：lease 是同一 uid 内的协作式约定，不是安全边界；如需更强保证，可加 per-lease 随机 token（另行设计） |
| R2S6-05 | Note | KL:198–205、KL:700、KL:260–285 | 只检查 root、kind 目录和 `_reclaimed` 本身是否为 symlink，不检查上级路径（B04 中被接受）；`op` 读 lease 时不加 `flock`，与 release / transfer 存在竞态；`link` / `replace` 后没有对目录 `fsync` | S7 合同或 E-1 修复批：用 `O_NOFOLLOW` 逐级打开 lease root，或要求它在 `$HOME` 下且不含 symlink；`op` 在锁内读取；需要时补目录 fsync |
| R2S6-06 | Minor | DS:782–788（补注“提请注意”）；[1615] L13–14、L26 | R2S4-05、R2S4-06、R2S4-09、S4-Q-04、S4-Q-07 仍记为“归 S7”，但都要改 S7 文件列以外的代码或测试（`kos_plan_check.py`、`kos_ledger_check.py`、`kos_workspace.py` 及其测试），S7 没有权限执行。这与 [1615] 第 0 节的逻辑相同，但 [1615] 只点名了 D-E / D-F，这 5 项现在没有可执行的承接方 | S7 开始前，在 E-1 合并修复的 Decision + AUTH 草案中逐项裁定这 5 项：并入修复批、改为已知限制，或另立 AUTH；Human 确认后再开始 S7 |
| R2S6-07 | Note | @a2b5a18 AS:314–327（RES-15 无 `pr_ref`）；AS:325 起（S6 已补齐） | RES-15 在 PR #24 内没有写 `pr_ref.number`。这与 R2S5-03 / S5-Q-03 相同，而 Human 21:54 刚确认过这条教训，PR #24 的两个提交在 22:20 / 22:25。S6 删除前已从 pulls/24 补齐，没有造成影响 | record-only PR 同样在 PR 内写入 number；`--consistency` 检查 `pr_merge` 行必须带 `pr_ref`（已在 E-1 修复批中） |
| R2S6-08 | Note | DS:791–793；EV:1007–1008；`tests/test_kos_cleanup.py`（零 diff） | `test_kos_cleanup` 对宿主文件系统不封闭：在 overlay 的 `/tmp` 下有 20 个失败。已核实失败方向是 fail-closed，`/dev/shm` 下语义不变 | E-1 修复批中注入 `st_dev`，或在 fixture 中固定设备号；在此之前，每一步的本地测试都标明 TMPDIR 偏差 |
| R2S6-09 | Note | EV:992–1003；AS:1737–1741 | 环境清单只覆盖执行方自己的会话窗口和 `~/.local`、`/usr/local`、`~/.cache`、`~/.npm`，没有发现 `/tmp/cdpvenv`（10-02 13:34）和 `~/.cache/pip`（13:34:08）这类其他会话的写入。我不把这些写入归于 Executor | 清单改为“自上一步以来整机非 `.pyc` 写入”的差异，包括 `/tmp` 下的 venv；归属由 Orchestrator 或 Human 认定 |
| R2S6-10 | Note | AS:1750 → AS:1760 | History 是只追加的，[H7]（21:54）条目排在 22:20 条目之后，按标注时刻读会乱序 | 在条目中注明“追加于 S6 PR，时刻为 Human 确认时刻”，或今后按追加顺序标注 |
| R2S6-11 | Note | — | S7 承接清单 | 见第 12 节“待授权 / 承接” |

本轮未发现新的设计放宽。R2S6-01 / 02 / 03 属于实现与设计字面之间的缺口，或设计未明确规定的地方，且只影响 fake adapter 路径。

## 11. Non-claims

- **身份：** 审阅者为 `KOS Architecture Reviewer`（agent id `fcb4dac4-3537-48b6-9d1b-1659f0fe9f9e`），独立于执行线（iOS开发大师 / Executor），受 DoubleShy0N 指派为 Architecture reviewer。如实披露：与执行线共享同一台主机（box）与同一 gh 账号 `shchnk1103`。本报告不自行认定独立性，是否满足 required-independent 由 Human 最终判定。
- **未在真实路径上运行破坏性工具：** `kos_cleanup` 本轮完全未运行；`kos_lease` 只在 `/tmp/r2s6adv-*` 与 `/dev/shm` 临时目录中运行。
- **只引用、未复做的执行方内容：** 谓词核对的时刻、执行方变异测试、执行方 `--assignment-diff` / `--registration` 的输出。
- **未核实：** 执行方关于“未对真实路径运行 `kos_cleanup`”的声明，平台侧不可见；macOS 探针路径。
- **对 `/workspace/kw001`：** 只读（human-seen 文件、一次 `git worktree list`），未做任何修改。
- **授权：** 本报告不构成 Accept、merge、分支删除或任何授权。

## 12. 已授权 / 待授权 / Blocker

- **已授权（依据 Human 文本）：**
  - [T5] F-1..F-6（22:02）：REC-1 一次性按 M-REC 合并，M-S1..S9 恢复；
  - [1615] E-1..E-4（21:54）；
  - S6 合并（M-S1..S9）；
  - RES-14 / 15 按 T1 删除（[H7] 与 [H6] 的原话）。
  - 以上都已按文本执行。
- **持续有效的禁令：** E-1 (ii)。修复合并且 Human 另行授权之前，不得对任何真实路径（含 RES-1）运行 `kos_cleanup --apply`。
- **待授权 / 承接（S7 或之前）：**
  1. 补记 S6 的 runs（`37023161856`、`37024500057`、`37024650731`）与 GitGuardian 结果；
  2. RES-16 的 `pr_ref` 补齐为 {25, bc4481d, c2280de, M-S1..S9}，来源为 pulls/25，然后按 T1 删除，before = `bc4481d4…`；
  3. **T3 期限 2026-10-03 23:06:43 +08:00**。按 [T5] F-6，如 Human 确认可能晚于期限，须在 **19:06:43** 前开 record-only PR 保住期限；
  4. 同步 `current_phase`；
  5. S7 登记表收录 KOS3204–3211 与 KOS3528–3532，经 V-REG-1 双向核对；
  6. S7 合同写入 R2S5-06 / 08、R2S6-04 / 05 的说明；
  7. S7 开始前起草 E-1 合并修复的 Decision + AUTH，覆盖 R2S5-01 / 02、R2S6-01 / 02 / 03（如 Human 同意并入）、R2S6-06 中的 5 项，以及测试封闭性；
  8. 把 R2S6 与 Quality 的 S6 findings 计入 open 计数，S7 合并前为 0。
- **Blocker：** 无。不阻塞 S7，但 S7 开始前须满足第 7 项中的起草，以及 R2S6-06 的裁定。
