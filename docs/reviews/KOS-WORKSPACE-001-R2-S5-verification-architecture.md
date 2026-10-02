# KOS-WORKSPACE-001 R2 S5（kos-cleanup）合并后核验 — Architecture

| 项 | 值 |
|---|---|
| 审查者 / 身份披露 | 审阅者为 `KOS Architecture Reviewer`（agent id `fcb4dac4-3537-48b6-9d1b-1659f0fe9f9e`），独立于执行线（iOS开发大师 / Executor），受 DoubleShy0N 指派为 Architecture reviewer。如实披露：与执行线共享同一台主机（box）与同一 gh 账号 `shchnk1103`。本报告不自行认定独立性，是否满足 required-independent 由 Human 最终判定 |
| 核验时间 | 2026-10-01 15:42:30–15:52:02 Asia/Shanghai（+08:00；API 的 `Z` 时间已换算） |
| 仓库 / main HEAD | `shchnk1103/kos-agent-kit`；`main` = `bc429c4e668ccf0caa24157044635e1ab63f7338`（tree `55afe9a1…`，单 parent `1b8aa1ce7e90777efed789f5c0f0a4aa01474161`，提交时间 15:39:30）；15:52:02 复查未变 |
| PR | #23 `kos-workspace-001/r2-s5-cleanup`，final head `3db47c2e320119e6a0402f22244d2fc93f61941b`，squash-merge 15:39:30；当前 open PR 数 0 |
| 方法 | 只用 `gh api` 读取（GET）+ tarball GET；未 clone；无任何 GitHub 写操作；未改 `/workspace/kw001/**`。自有副本：`r2s5/t-bc429c4`（206 个 blob 与 tree 逐一比对一致）、`r2s5/t-1b8aa1c`（基线） |
| 已核 sha256 | `scripts/kos_cleanup.py` `ee9a3511…aec79`；`tests/test_kos_cleanup.py` `a20d068c…6d3e`；`scripts/kos_workspace.py` `659d919d…f2ec`；`tests/fixtures/kos_cleanup_world.json` `45041a0f…7faf`；human-seen [1442] `885c35dddb2d5a39df2a8e99abd81c8b84b6bb0b9a9f8c43cb5871f4955d92a6`；S4 Architecture 报告 `710ce285d22005e5b867943edb378aeb2431d67dddba85f03e4f5e1c8bd6c99c`；S4 Quality 报告 `1ebe05190a830439aa5d809e4b96988c6c845e11d1f56bfaa42afda47021b870`；S4 LEDGER-FIX AUTH（consumed 后）`f63ddceb…a8f8`；phase doc Rev 4 `7e46d441…5b55`（未变）；本审对抗测试 `r2s5/adv/test_adv_r2s5.py` `c55ca64b…cea2` |

文中引用缩写：AS = `docs/assignments/KOS-WORKSPACE-001.md`；P = `docs/design/kos-workspace-001-phase-R2.md`；D = `docs/design/kos-workspace-001-resource-ledger-lease-planning.md`（Rev 3）；KC = `scripts/kos_cleanup.py`；KW = `scripts/kos_workspace.py`；TC = `tests/test_kos_cleanup.py`；DS = `docs/reviews/KOS-WORKSPACE-001-R1-disposition.md`；EV = `docs/evidence/KOS-WORKSPACE-001-R2-implementation.md`；[1310] / [1442] = `docs/product-decisions/human-seen/2026-10-01-1310-S4-ledger-fix-AUTH.md` / `…-1442-S4-findings-disposition.md`。行号均以 `bc429c4` 为准，另注明者除外。

## 1. 结论

**Pass with conditions，不阻塞 S6。**

- 合并链、checks、T1 顺序、RES-13 删除、文件范围、[1442] 与两份 S4 报告落库、open 计数（161 个 ID，open 0），全部经平台 GET 或本地副本独立复核成立。
- `kos_cleanup` 的 fail-closed 主干成立：A-01 失败、floor 缺项、快照 digest 不符、symlink / `..` / 根外绝对路径、异设备、挂载点、非 allowlist fstype、换成 symlink、部分失败、dry-run 只读，共 18 项对抗测试全部按预期拒绝或保持只读。我怀疑过“A-01 只出 exit-1 诊断时仍会删除”，静态核对和测试都排除了：`resolve_authorization` 的全部失败 token 都是 exit 2。
- 发现两处 **Minor** 设计 / 实现缺口，都是对抗测试实际复现的删除，但只发生在 Human 批准的快照行上：
  - **R2S5-01**：`clone` 行只经过路径守卫就被 rmtree，有未提交的工作也会删；本任务真实的 RES-1 就属于这类。
  - **R2S5-02**：`--task-root` 由操作者传入，不绑定 AUTH 或台账；receipt 也不记录 task root / trigger / closeout。
- 二者都不影响 S6（kos-lease），但必须在**对真实路径做任何 `--apply` 之前**（最迟 closeout）裁定或修复。
- 另有 1 个 Minor（RES-14 缺 `pr_ref`）和若干 Note。

## 2. 核验总表

| # | 项 | 结果（独立核对方式） | 判定 |
|---|---|---|---|
| 1 | main HEAD / parent | `branches/main` = `bc429c4`；`commits/bc429c4` 单 parent `1b8aa1c`，15:39:30 | 成立 |
| 2 | PR #23 提交 | `d7f106c3b658…`（15:30:35）、`3db47c2`（15:38:12）；timeline 只有 committed×2 / merged / closed，**无 `head_ref_force_pushed`**；activity push `45119192327` 为 d7f106c→3db47c2（15:38:13，fast-forward） | 成立，无 force-push |
| 3 | final head checks | run `36831477646`（PR，3db47c2）：3.10 job `110268858632` 15:39:07、3.12 job `110268858841` 15:39:06、GG job `110268850047` 15:38:18，均 success；早于 merge 15:39:30 | 成立 |
| 4 | 其他 run | `36830851445`（PR，d7f106c，15:31:48–15:32:47，3 job success）；push run `36831598091`（bc429c4，15:39:33–15:40:24，3.10/3.12 success）；job 日志为 Python 3.10.21 / 3.12.14，“Ran 199 tests” | 成立 |
| 5 | 本地测试 | 在 `r2s5/t-bc429c4` 上跑 `bash tests/run.sh`：H-01 通过，`Ran 199 tests … OK`（3.13），其中 TC 27 项 | 成立 |
| 6 | 记录校验 | scratch root（templates + Assignment + 9 份 KOS-WORKSPACE-001 Decision 放在 `docs/decisions` + 全部 AUTH），`kos_validate --as-of 2026-10-01T15:45:00+08:00`：`pass`，exit 0，只有模板固有的 `KOS2006`；consumed 状态的 LEDGER-FIX AUTH 结构有效 | 成立 |
| 7 | T1 顺序 | d7f106c 全绿 15:32:46 → 谓词 15:33:31–34（执行方记录，AS:1646 起）→ 删除 15:33:35 → 写回 push 15:38:13 → 3db47c2 全绿 15:39:07 → merge 15:39:30 | 成立 |
| 8 | RES-13 删除 | activity `45118833144` `branch_deletion`，ref `refs/heads/kos-workspace-001/r2-s4-plan-check`，**before `5a74d669821ba3941a251d73c4a8ba9721cde0f5`**，after 全 0，15:33:35（07:33:35Z），actor shchnk1103；`branches/…r2-s4-plan-check` 404；PR #22 `head_ref_deleted` `32231164367` 15:33:36 | 成立 |
| 9 | RES-13 `pr_ref` 非循环 | 对照平台 `pulls/22`：merged=true，head `5a74d66`，merge_commit `1b8aa1c`；与 AS:279–300 行的 `pr_ref` 一致。来源是平台对象，不是台账自引 | 成立 |
| 10 | 24h（T2） | PR #22 merge 14:16:43 → 删除 15:33:35，约 1h17m；删除 → 写回 merge 约 6 分钟；T3 截止 2026-10-02 14:16:43，15:39:30 已到 main | 成立 |
| 11 | receipt N-1 / N-2 / N-5 | AS:1646–1666：N-1 403 全文、private / User；N-5 protected false；N-2 activity id 与我 GET 的一致 | 成立 |
| 12 | T3 reconcile | 平台现状：refs 只有 `main` bc429c4 与 `r2-s5-cleanup` 3db47c2；RES-2..13 分支 GET 404，RES-14 200；RES-1 `/workspace/kw001/kos-agent-kit` 存在，worktree list 只有主 worktree，无 `/workspace/kw001/wt-*`。与台账 RES-1..14 无漂移，无未登记分支 | 成立 |
| 13 | BRANCH-DELETE AUTH | 与 1b8aa1c 字节一致，仍 `unconsumed` | 成立 |
| 14 | [1442] 与 Human 逐字回复 | 落库文件 sha256 = `885c35dd…92a6`，与 box 源文件 cmp 相同；逐字回复见 AS:1548，History 条目 AS:1543–1564 | 成立 |
| 15 | S4 报告落库 | 我的报告 `710ce285…c99c`、Quality `1ebe0519…b870`，均与本地原件 cmp 相同 | 成立 |
| 16 | open 计数 | 161 个 ID，open 0（第 7 节） | 成立 |
| 17 | `current_phase` | AS:10 写“S4 merged (PR #22, 1b8aa1c…; …LEDGER-FIX consumed); … S5 … in progress”；`updated_at` 15:38:00（AS:12），早于提交 15:38:12 | 成立（合并后由 S6 同步） |

## 3. 文件范围（1b8aa1c → bc429c4，共 13 个文件）

S5 文件列（P:141）：`scripts/kos_cleanup.py`；`kos_workspace.py`（只追加）；`tests/test_kos_cleanup.py`；`tests/fixtures/kos_cleanup_*.json`；vrows。W：记录文件。SUPP-1：记录 / 证据补充。

| 文件 | 改动 | 归属 | 判定 |
|---|---|---|---|
| `scripts/kos_cleanup.py` | 新增，1017 行 | S5 列 | 符合 |
| `scripts/kos_workspace.py` | 只在文件尾追加 S5 段（KW:2080–2107 起），107493→109361 字节，前缀字节相同 | S5 列（只追加） | 符合 |
| `tests/test_kos_cleanup.py` | 新增，804 行 | S5 列 | 符合 |
| `tests/fixtures/kos_cleanup_world.json` | 新增 | S5 列 | 符合 |
| `tests/fixtures/kos_workspace_vrows.json` | +2/−1，加入 S5 的 V 行（V-L01-3..6、8、9、10..16、20） | S5 列 | 符合 |
| AS | +157/−10；派生段 Current Status（L368“Material non-claims”，1b8aa1c 时为 L346）按 S4-Q-05 在原处更正；History 只追加 | W | 符合 |
| EV | +84，只追加（L472 原行未改；更正写在 EV:590–592） | W / SUPP-1 | 符合 |
| DS、review-index | 只追加（§6 追加 9 在 DS:688–740） | W | 符合 |
| human-seen [1442]、两份 S4 报告 | 新增 | W | 符合 |
| `docs/authorizations/KOS-WORKSPACE-001-R2-S4-ledger-fix.md` | +9/−4 | **不在 S5 列，也不在 W** | 已披露（AS:1585–1588），由 Human 文本授权，见第 4 节 |

与 1b8aa1c 逐字节相同（cmp）：
- `kos_ledger_check.py` + `test_kos_ledger_check.py`
- `kos_plan_check.py` + `test_kos_plan_check.py`
- 全部 `kos_plan_*.json` / `kos_ledger_*.json`
- AUTH-R2、BRANCH-DELETE AUTH、phase doc、设计 Rev 3
- `tests.yml`、`kos_validate.py`、全部 schema
- 各 PD（含 phase-R2-approval）

S3 / S4 交付物没有任何改动。

## 4. consumed 编辑的裁定

**实际字节改动**（diff 1b8aa1c→bc429c4）：
- envelope `status` active→consumed（L9）
- `updated_at` 13:55→15:30（L10）
- `authorization.consumption_state` unconsumed→consumed（L28）
- Current Status 镜像 `| Status | consumed |`（L37）
- 追加一段“消费”说明（L58–62）

scope、exclusions、bindings、expires_at、issuer、A-01 链都没动。除这些生命周期字段和追加说明外没有其他字节变化。

**授权依据，只看 Human 文本：**
- [1310] §3 L34：“PR #22 squash-merge 后本 AUTH 即用尽；在下一个记录 PR（S5 PR 或 r2-rec）中标 `consumed`”。该文件是 Human 13:55 逐字确认的原文，AUTH 自身 L56 逐字复述了这一条。
- [1442] §2 L30：“新 AUTH 标 consumed … S5（或 r2-rec）记录 PR 中标 `consumed`”。
- [1442] §4 L39：“`AUTH-...-S4-LEDGER-FIX` 标 consumed”。
- [1442] 经 Human 14:54 逐字确认（AS:1548）。
- 我在 S4 提出的 C-1“新 AUTH 标 consumed”只是审查条件，**不构成授权**；本裁定不依赖它。

**是否属于设计允许的生命周期变化：**
- `consumed` 是 AUTH 的既有终态。先例：AUTH-PLAN-2 已是 consumed，AUTH-PLAN 是 superseded。
- 我的 scratch `kos_validate` 结果为 pass。
- P:203–205 关于 cleanup AUTH 的写法同样是“由 writer……标 `consumed`”。
- 该 AUTH 自己写明“签发：由 Executor 按 Human 确认的原文记录”，writer 是 Executor，且是在 Human 指定的那个 PR 里标的。

**裁定：** 这次编辑由 Human 文本授权，属于允许的状态生命周期变化，改动只限生命周期字段加追加说明。成立。

**残余：** Kit 合同尚未用机器可核对的方式规定 AUTH 生命周期迁移，包括谁可以标、允许改哪些字节、在哪个 PR 里标。`--assignment-diff` 把该路径报为 `path_outside_allowlist`，目前只能靠人工核对（R2S5-08）。

## 5. kos_cleanup 分析

### 5.1 合规点（与 P §4.1、D:388–401、D-6 对照）

| 规则 | 实现（file:line） | 判定 |
|---|---|---|
| 默认 dry-run；`--apply` 前置条件 | KC:957；KC:983–988：`--apply` 必须带 auth / git-dir / snapshot-commit / triggered-by / trigger，并拒绝 `--accept-proposed` / `--as-of`（D-6，P:176） | 符合 |
| 在 fetch 下来的默认分支 commit 上解析 A-01 | KC:858–865 先 fetch 再 `load_at_commit`；KC:457–481 在 slot `kos.resource-ledger` 上调用 `resolve_authorization`，`required_action=cleanup_task_resources` | 符合 |
| UNKNOWN 即退出 2，不删除 | KC:886 `if self.fatal: return`。`resolve_authorization`（KW:1350 起）的 11 种失败 token 全部 exit 2（对抗 A10 静态断言）；floor 缺项 `cleanup_auth_floor_missing` KOS3417 exit 2；缺 `snapshot_sha256` / `hosts` 为 `extension_schema_invalid` exit 2 | 符合 |
| exclusion floor 18 项 | `KW.CLEANUP_FLOOR` 共 18 项，与 D 的 18 个 token 一致；`check_exclusion_floor` 只接受超集 | 符合 |
| 快照绑定 | KC:483–509：快照 commit 上的 rows digest 必须同时等于 `ext.snapshot_sha256` 与某个 `artifact_bindings` sha256；res_ids 行的 kind / host / locator / retention / owner 不得改变 | 符合 |
| 路径守卫 | KC:605–671：locator 必须是绝对路径；目标是 symlink 即拒绝；realpath 必须在 task root / provider 根内且不等于根本身；全部后代 `st_dev` 与根相同；后代中有挂载点即拒绝；fstype 在 allowlist 内；24h / clock skew；cwd 在目标内；open-file 只认全局可见 | 符合 P:185–190 |
| TOCTOU | KC:796–804 删除前重新 lstat，比对 `(st_dev, st_ino)`，并检查不是 symlink；KC:811–814 要求 `rmtree.avoids_symlink_attacks` | 符合 P:187 |
| worktree | KC:673–706：status / ignored / main / locked；`git worktree remove` 不带 force | 符合 |
| 本地分支 | KC:708–757：ancestor 或已推送的归档 tag，不是 HEAD，未被检出；用 `update-ref -d <expected>` 删除 | 符合 |
| 远端分支 / env_clone / lease | KC:562–564、KC:581–582 一律 skip | 符合 |
| force | `KW.FORCE_ARGUMENTS`；KC:148 `force_arguments`（也拒绝 `+` refspec）；KC:412 `git()` 运行时拒绝 | 符合 |
| orphan | KC:759–780 只报告 | 符合 |
| receipt | KC:898–914：只有 default_commit、digest、chain 齐全时才生成；AUTH 不被改写（TC:220–249） | 符合 |
| tool guard（我 S4 的 C-1 末项） | TC:771–800 `ToolGuardTests.test_kos_cleanup_tool_guard`：`superseded_uses` 为空，不出现 KOS3527 / `remote_head_unverifiable`，不 import ledger / plan check，S5 码无冲突，所报 token 都在码表内 | 符合 |
| 测试中的 `--apply` 只落在临时目录 | TC 全部 `Env(tmp)`（共 42 处 `TemporaryDirectory`）；TC:420–427 的 `/home/x` 只用于字符串解析 fstype，不删除 | 符合 |

### 5.2 新诊断码 KOS3528–3532（KW:2085–2096）

| 码 | token | exit |
|---|---|---|
| KOS3528 | `snapshot_digest_mismatch` | 2 |
| KOS3529 | `snapshot_row_changed` | 2 |
| KOS3530 | `main_or_locked_worktree` | 1 |
| KOS3531 | `target_absent` | 1 |
| KOS3532 | `future_rows_bound_exceeded` | 1 |

- 位于 KOS35xx cleanup 段（P:155–157），只追加。
- 导入时有冲突检查（KW:2092–2094）。
- exit 映射合理：快照覆盖失败为 UNKNOWN；行级失败为 1。
- P:157 的列表写的是“至少包括”，所以新增是允许的。但这几个码**必须进入 S7 登记表，并由 V-REG-1 双向核对**（P:157、P:669），见 R2S5-05。

### 5.3 `--fstype-deny` 与 Profile

- P:185 规定“Profile 只能从 allowlist 删除类型，不能增加”。实现没有读 Profile，改为 CLI `--fstype-deny`（KC:969、KC:645），计算 `allowlist − deny`，**数学上不可能增加类型**（A07：`--fstype-deny overlay` 不会放行 overlay；`--fstype-deny ext4` 会让 ext4 也被拒）。
- 不传该参数时使用设计初值 {ext4, xfs, btrfs, apfs, hfs}（KW:2101），等于设计基线，**是安全的默认**，没有放宽。
- 缺口：
  - schema 里没有 Profile 的 fstype 字段（`rg fstype schemas/` 无结果），P:670 把“fstype allowlist 初值”留给 S7 登记；
  - 因此 adopter 在 Profile 里收窄 allowlist 时会被静默忽略。
- 归为 Note（R2S5-04）。

### 5.4 对抗测试结果

`r2s5/adv/test_adv_r2s5.py`：18 项，全部在 `/tmp/r2s5adv-*` 临时目录中运行；用 3.13 跑，`Ran 18 tests … OK`。

| # | 场景 | 结果 |
|---|---|---|
| A01 | 目标被换成指向根外的 symlink | `symlink_or_root_escape`，根外 sentinel 仍在 |
| A02 | 父目录是指向根外的 symlink | `symlink_or_root_escape`，sentinel 仍在 |
| A03 | `{task}/../outside/victim`（`..` 穿越） | `symlink_or_root_escape`，sentinel 仍在 |
| A04 | 根外绝对路径 | `symlink_or_root_escape`，sentinel 仍在 |
| A05 | 相对 locator；locator 等于 task root 本身 | 前者 `row_unresolved_field`，后者 `symlink_or_root_escape`，根未删 |
| A06 | 后代 `st_dev` 不同；后代是挂载点 | 均为 `virtual_or_foreign_mount`，未删 |
| A07 | overlay、tmpfs、nfs4、fuse.sshfs、cifs、autofs、devfs、smbfs、zfs、空串、`EXT4`；deny 不会增加类型；探针返回 None | 全部 `virtual_or_foreign_mount`；探针 None 为 `tool_unavailable` |
| A08 | worktree 行指向主 worktree（放宽了 root） | `main_or_locked_worktree`，`.git` 仍在 |
| A09 | 18 个 floor token 逐一删除；status consumed；缺 expires_at；已过期；缺 hosts；缺 snapshot_sha256；bindings 为空；issuer 错；target 错 | 全部 exit 2，`executed_rows=[]`，文件和分支都在 |
| A10 | `resolve_authorization` 全部失败 token 的 exit 值 | 都是 2，**排除了“exit-1-only 的 fail-open”假设** |
| A11 | `--snapshot-commit` 用错 | `snapshot_digest_mismatch` exit 2，未删 |
| A12 | 默认 dry-run（带 `--closeout`、auth、trigger） | 整棵树快照不变，无 receipt |
| A13 | 部分失败（RES-1 rmtree 抛 PermissionError） | RES-1 `release-failed/tool_unavailable` 且仍在；RES-2 released；exit ≠ 0；receipt 仍生成 |
| A14 | before_delete 把目标换成 symlink | `inventory_changed`，sentinel 仍在 |
| A15 | 本机真实 Probes（`/tmp` 是 overlay） | RES-1 / RES-2 都是 `virtual_or_foreign_mount`，fail-closed，未删 |
| A16 | 快照行位于根外，操作者把 `--task-root` 放宽到上级 | **`released`，根外目录被删**（R2S5-02） |
| A17 | `kind: clone` 的 git 仓库，含未提交文件 | **`released`，clone 被 rmtree**（R2S5-01） |
| A18 | 快照外新增 capture 行（不在 future_rows.kinds 内） | `row_outside_snapshot_or_bounds`，未删 |

## 6. 分支

| RES | 平台（15:52 前 GET） | 台账（bc429c4） | 判定 |
|---|---|---|---|
| RES-1 | clone 目录存在，只有主 worktree | live（AS 台账首行，kind `clone`，ephemeral，`assignment_close`） | 一致 |
| RES-2..RES-12 | 分支 404 | released | 一致 |
| RES-13 | 404；deletion before = 5a74d66 | released，`pr_ref` {22, 5a74d66, 1b8aa1c, M-S1..S9}（AS:279–300） | 一致 |
| RES-14 | 200，head 3db47c2 | live，`created_at` 15:31:20 `platform_event`（与 activity `45118657625` 一致），baseline 1b8aa1c；**无 `pr_ref`**（AS:301–314） | 一致；缺 `pr_ref`（R2S5-03） |
| 未登记分支 | 无（matching-refs 只有 main 与 RES-14） | — | 无漂移 |

## 7. open 计数（独立提取）

- 来源：`docs/reviews/KOS-WORKSPACE-001-R2-*.md` 加上 `R1-closeout-*`。按行首定义提取 ID，共 17 个族，**合计 161 个**，每族编号连续无缺口：

| 族 | 数量 | 族 | 数量 | 族 | 数量 |
|---|---|---|---|---|---|
| R2A | 29 | R2D-Q | 14 | R2D2-Q | 14 |
| R2D3-Q | 8 | R2D4-Q | 5 | CO-Q | 5 |
| O | 5 | S0B-Q | 8 | R2S0b | 8 |
| R2S1 | 6 | S1-Q | 6 | R2S2 | 7 |
| S2-Q | 7 | R2S3 | 10 | S3-Q | 8 |
| R2S4 | 10 | S4-Q | 11 | | |

- DS 自 L363 起的处置行共 164 行、161 个唯一 ID，与提取结果双向差集为空。
- 重复的 3 个 ID（R2S3-05、R2S3-06、S3-Q-02）是“§6 追加 8”（DS:666–683）的更新行，DS:677–679 都已 resolved。
- §6 追加 9（DS:688–740）为 21 项：fix now 4、carried（S7）9、accept 8；DS:740 写明 161 个 ID、open 0。**我独立核对的结果相同：open 0。**
- carried 项都明确指向 S7，没有悬空项：
  - DS:701–710、DS:716–726，以及补注 DS:728–733；
  - S3-Q-02 剩余盲点、S3-Q-04 代码部分、S3-Q-06 docstring 归 S7（[1442] D-E / D-F，L20–21；AS:1593–1594）。
- “L346 / L472”指的文件：
  - L346 是 **AS** 在 1b8aa1c 时的 Current Status“Material non-claims”行，现为 AS:368，已按事实改写（AS:1591–1592）；
  - L472 是 **EV** 的 S4 节“范围（S4-C-7）”行，原行保留（EV:472），更正以追加方式写在 EV:590–592，EV:579 有说明。
  - 二者处理方式与各自文件的规则（派生段 / 只追加）一致。

## 8. 我的 S4 条件 C-1..C-5 状态

| 条件 | 子项 | 状态 |
|---|---|---|
| C-1 | S4 runs 补记 | AS:1569–1578，与我 S4 时的 GET 一致 — 满足 |
| | RES-13 `pr_ref` 5a74d66 / 1b8aa1c | AS:279–300，来源非循环（AS:1582–1584，经 pulls/22 复核）— 满足 |
| | T3 早于 2026-10-02 14:16:43 | 15:39:30 已到 main — 满足 |
| | RES-13 删除 | 第 2 节 #8 — 满足 |
| | 新 AUTH 标 consumed | 第 4 节，依据 Human 文本 — 满足 |
| | `current_phase` 同步 | AS:10 — 满足 |
| | kos_cleanup 纳入 tool guard | TC:771–800 — 满足 |
| C-2 | websockets 归因 + 环境检查中的安装清单 | [1442] D-B（L17）由 Human 裁定，认定非 Executor 所为、不卸载、以后附清单；清单在 AS:1625–1628。我复查：14:16 以来 `~/.local/lib`、`~/.local/bin`、`/usr/local/*` 无新文件；uv 目录无新的常规文件，只有 pyc（披露的约 409 个在 15:18，另有 4 个 15:06 的 stdlib pyc 未披露，R2S5-07）；`pip list --user` 仍只有 mss、websockets 17.1 — 满足 |
| C-3 | Human 逐字回复入记录 | AS:1548 — 满足 |
| C-4 | Human 知悉 supplement 裁定 | [1442] D-C（L18），14:54 逐字确认“按第 1 节默认建议处置 D-A 至 D-F” — 满足 |
| C-5 | open 0 | 第 7 节 — 满足 |
| R2S4-01 | `--full-tree` | 按 [1442] D-E（L20）归入 S7，“`--registration` 少报的根因处理”，不发新 AUTH（DS:701）；`kos_ledger_check.py` 未改，与此一致 — 已授权的 carried，**未修复** |

## 9. Findings

| ID | 严重度 | file:line | 内容 | 建议 |
|---|---|---|---|---|
| R2S5-01 | Minor | KW:2105（`CLEANUP_PATH_KINDS` 含 `clone`）；KC:586–587、KC:810–817；D:393–397；AS 台账 RES-1（kind `clone`、ephemeral、`assignment_close`） | `clone` 行只过路径守卫就被 `rmtree`，**不查 git 状态**（未提交 / 未跟踪 / ignored / 未推送提交 / stash）。A17 复现：含未提交文件的 clone 被删。设计只给 worktree 定了 dirty / ignored 守卫，对 clone 没有规定，是设计空白。本任务的 RES-1 `/workspace/kw001/kos-agent-kit` 正是这类行，closeout 时若进入快照就会被整树删除。缓解：快照行需 Human 批准并绑定 digest；本机 `/tmp` 为 overlay、`/proc` 非全局可见，当前会 fail-closed | S7 合同二选一：(a) 对 `clone` 套用 worktree 守卫，并加“无未推送提交 / 无 stash”检查（如 `git status --porcelain --untracked-files=all --ignored` 为空，`git log --branches --not --remotes` 为空，`git stash list` 为空）；(b) 把 `clone` 移出 `CLEANUP_PATH_KINDS`，只允许人工处理。须在对真实路径执行任何 `--apply` 之前完成或由 Human 裁定 |
| R2S5-02 | Minor | KC:952（`--task-root`）、KC:962（`--provider-root`）、KC:963–964（`--trigger` / `--closeout`）、KC:968（`--host`）；KC:624–627；KC:905–910（receipt 字段）；D:394“登记的 task root” | 路径守卫的根由操作者传入，不绑定 AUTH 或台账。A16 复现：快照行位于预期根外，`--task-root` 放宽到上级后该行被删。trigger、closeout 豁免、host 也都是操作者自报。receipt 的 schema 为 `additionalProperties: false`，不记录 task_root / triggers / closeout，事后无法审计这些输入 | S7：task root 绑定到 AUTH（如必填 `task_root`，或要求等于 `future_rows.task_root_prefix`），拒绝 `/`、`$HOME` 等宽根；receipt schema 增加 task_root、triggers、closeout、host 字段；trigger 尽量由记录推导（如 PR merged / Assignment closed） |
| R2S5-03 | Minor | AS:301–314（RES-14 无 `pr_ref`）；P:514“T0 登记，含 `pr_ref`” | RES-14 没有 `pr_ref`。S4 的 RES-13 在本 PR 内已写入 `pr_ref.number`，属不一致。head 不能写自身 sha，属正常；但 `number: 23` 在 15:31:44 已知 | S6 第一个提交补齐 `{23, 3db47c2e…, bc429c4e…, PD-…#M-S1..S9}`，来源取平台 `pulls/23`（非循环），之后才能按 T1 删除 RES-14 |
| R2S5-04 | Note | KC:969、KC:645；KW:2101；P:185、P:670 | 用 `--fstype-deny` 代替读 Profile。只能删除类型、不能增加，默认等于设计初值，安全；但 adopter 在 Profile 里的收窄会被静默忽略，schema 里也没有对应字段 | S7 定义 Profile 字段（只允许子集）并在工具中读取，读不出来时 fail-closed；CLI 只作为额外收窄 |
| R2S5-05 | Note | KW:2085–2096；P:155–157、P:669 | KOS3528–3532 是 S5 新增码，段位、冲突检查、exit 映射都正确，但尚未进入任何登记表 | S7 登记表收录这 5 个码，并用 V-REG-1 双向核对；登记表写明 `future_rows_bound_exceeded` 是行级 exit 1，而非覆盖失败（exit 2）的理由 |
| R2S5-06 | Note | KC:243 起 `_linux_holders`；KC:660–664；P:190 | 非 root 的 Linux 上 `/proc/*/fd` 不全可读，所以 `--apply` 对路径行一定是 `tool_unavailable`；本 box 的 `/tmp` 是 overlay（A15）。行为符合设计（fail-closed），但意味着本任务 closeout 时无法在本 box 上用该工具删除路径行 | closeout 计划须写明路径行由谁、在哪个主机、以什么权限执行（root 主机或 Human 人工），不得为此放宽探针 |
| R2S5-07 | Note | AS:1625–1628 | 环境披露写“约 409 个 `.pyc`（15:18）”，另有 4 个 15:06 的 stdlib pyc（uv 3.10 / 3.12 的 `uuid`、`platform`）未提及。没有安装行为 | S6 清单写全：按时间段列出 pyc 写入数量，或说明 pyc 不计入 |
| R2S5-08 | Note | AUTH L9、L10、L28、L37、L58–62；AS:1585–1588 | consumed 编辑已授权（第 4 节），但工具把该路径报为 `path_outside_allowlist`，AUTH 生命周期迁移没有机器可核对的规则 | S7 合同规定：允许改的字段（status、updated_at、consumption_state、镜像、追加说明）、writer 角色、所在 PR；`--assignment-diff` 据此核对 |
| R2S5-09 | Note | KC:796–817 | TOCTOU 的残余窗口：身份比对之后 `rmtree(target)` 仍按路径打开；如果父目录在两次调用之间被换成 symlink，存在极小的竞态窗口。设计要求的 lstat 比对加 `avoids_symlink_attacks` 已按字面满足 | S7 可选：先 `os.open(parent, O_DIRECTORY\|O_NOFOLLOW)` 逐级打开，再用 `rmtree(dir_fd=…)` 删除 |
| R2S5-10 | Note | — | S6 承接清单 | 见第 11 节“待授权 / 承接” |

本轮没有发现设计放宽：A-01、floor、快照、fstype 初值、force、orphan、evidence-hold 都没有比 D / P 更宽。R2S5-01 / 02 是设计没有规定或规定不够具体的地方，不是实现放宽了既有规则。

## 10. Non-claims

- 不自行认定独立性（与执行线共享主机与同一 gh 账号 `shchnk1103`），由 Human 最终判定。
- 未在真实路径上运行 `kos_cleanup`，任何模式都没有。执行方记录的 dogfood dry-run（`--task-root /workspace/kw001`）没有复跑，也不据此作结论。
- 执行方记录的 17 个变异全杀没有复做。
- 谓词时刻 15:33:31–34 来自执行方记录；平台侧我只核对了删除事件与 before 值。
- 未验证 macOS（`lsof` / apfs）路径。
- 本报告不构成 Accept、merge、分支删除或任何授权。

## 11. 已授权 / 待授权 / Blocker

- **已授权（依据 Human 文本）：**
  - S5 merge（M-S1..S9）；
  - RES-13 按 T1 删除（[1442] 14:54 回复，AS:1548）；
  - LEDGER-FIX AUTH 标 consumed（[1310] L34，[1442] L30、L39）；
  - R2S4-01 / S4-Q-02 / S3-Q-04 / S3-Q-06 归 S7（D-E / D-F）。
- **待授权 / 承接（S6）：**
  1. 补记 S5 的 runs（36830851445、36831477646、36831598091）与 final head 3db47c2 的 checks；
  2. RES-14 补 `pr_ref` {23, 3db47c2, bc429c4, M-S1..S9}（R2S5-03）；
  3. T3 在 2026-10-02 15:39:30 前到 main；
  4. RES-14 按 T1 删除，before = 3db47c2，须 Human 对 S5 findings 的处置回复；
  5. `current_phase` 同步到“S5 merged (PR #23, bc429c4)”；
  6. tool guard 纳入 `kos_lease.py`；
  7. open 计数纳入 R2S5-01..10 与 Quality 的 S5 findings，S6 合并前为 0；
  8. 环境清单写全（R2S5-07）。
- **须 Human 裁定（在任何真实 `--apply` / closeout 之前）：** R2S5-01 的 `clone` 处理方式；R2S5-02 的 task root 绑定和 receipt 字段扩充（S7 合同 / schema 变更）。
- **Blocker：** 无，不阻塞 S6。
