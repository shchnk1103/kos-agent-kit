审阅者是本机 Grok 子代理（Architecture lane），不是固定 agent fcb4dac4-3537-48b6-9d1b-1659f0fe9f9e（该 id 在这台 Mac 上不存在）。与执行线共用同一台 Mac 和 gh 账号 shchnk1103；不自行认定独立性。

# KOS-WORKSPACE-001 R5 S1 R — Architecture 审阅

- **对象：** 冻结 head H `6db657c285e0674c1c5017e7ad33e3b5b99170d0`（`kos-workspace-001/r5-s1-ledger-archive`）相对 GitHub main `717d06eb40416abd714e2a26f68cf6f0834718c8` 的实现提交：c1 `9ab9a55`、补记 `f142a6b`、c2 `cbdd2d4`、c3 `8de899b`、浅克隆修复 `b0162d4`、cA `6db657c`。
- **仓库：** `/Users/doubleshy0n/Dev/kw001/r5-s1-clone`。remote `github` → `https://github.com/shchnk1103/kos-agent-kit.git`。`origin` 指向本机另一份 checkout（`origin/main` = `37e8f11`）。本审阅不以 `origin/main` 为基线。本克隆没有 `refs/remotes/github/main`。
- **工作树：** `git rev-parse HEAD` = H；`git status --porcelain` 空。审阅过程只写 `/tmp/kw001-s1r-arch/`，未改仓库。
- **merge-base：** `git merge-base 717d06e H` = `717d06eb40416abd714e2a26f68cf6f0834718c8`。
- **权威：** 已批准阶段文档 `docs/design/kos-workspace-001-phase-R5.md`（57905 B，sha256 `3b69a71b5c671eaa4062f1c99f65f78251946730702d9147dcc911012ddb9b7a`，blob `d031beda37b3ccec80598e5e338dfb6099c44a89`）。§7.4 人工核对权威；工具 `--accept-proposed` 为辅助。不重审该文件起草过程。
- **本轮不执行：** 删除、commit、push、PR、GitHub 评论、lease、`kos_cleanup --apply`。

## Verdict

**Pass with conditions**

HD2-5：Pass 高于本结论。条件见文末。首次归档批次本身（15 行、字符串序 digest、指针与 evidence 绑定、RES-1 / RES-2..7 / RES-23 / RES-24 仍在 `rows`、RES-23 仍 `live`）符合第 3.4 节与 §7.5 在 cW 之前的形态。不得把「尚未 released」写成缺陷。

## Findings

计数：Blocker 0，Major 2，Minor 2，Note 0。共 4。

### R5S1A-01 — Major — S1 白名单外测试文件

- **路径：** `tests/test_kos_contract_registry.py`、`tests/test_kos_workspace_schemas.py`（c3 `8de899b`）。
- **命令：**  
  `python3 -B scripts/kos_plan_check.py KOS-WORKSPACE-001 --records-root docs --assignment-diff --step S1 --allowlist tests/fixtures/kos_plan_r5_allowlist.json --accept-proposed --base 717d06eb40416abd714e2a26f68cf6f0834718c8 --head HEAD`  
  退出码 **1**。诊断除 3 条 KOS3418 外：  
  `KOS3308 path_outside_allowlist` 各一条，path 即上述两文件，message `not in the S1 allowlist or W`。
- **diff：** 计数钉 `92→98`、exit-1 `59→65`，以及 FIX2 预折叠哈希把 `archive_` token 排除在外。第 3.2 节 c3 文件列与第 3.6 节 allowlist（fixture 与围栏 JSON 相等）都不含这两文件。Executor History 已自承「不在第 3.6 节 allowlist 内；本步仍改了这两处计数钉」。
- **为何 Major：** 第 3.1 节 merge 前条件 (2) 与 §7.4 第 1 项要求 `base..head` 属于该步白名单。新码登记在 `ops/contract-registry.md`（在列）后，V-REG-1 计数钉必须改，否则测试红；正确路径是扩大 allowlist（须 Human 确认）或把钉改限制在已列文件。实现选择了改白名单外文件。
- **不建议：** 为了让测试变绿而撤回新码或削弱 V-REG-1。

### R5S1A-02 — Major — 删除整个 `archive` 键时 `--archive-base` 不跑

- **路径：** `scripts/kos_ledger_check.py` `archive_recompute` 约 701–705 行：`archive_pointer()` 为 `None` 时直接 `return []`，不调用 `archive_base_unchanged`。
- **对照：** 第 3.4 节 (1)「不得反归档」；V-ARC-6「反归档或既有批次被改」。`test_v_arc_06_append_only` 只锁 `archived_at` 被改，以及追加第 2 批；不测整键删除。
- **命令 / 推理：** 当前 H 上 `--consistency --archive-base 717d06e --default-branch 717d06e --accept-proposed` 退出码 0（基线无 archive，第 1 批是合法 append）。一旦日后 `--archive-base` 指向已有批次的 ref（生效后的 `main`），把可选键整段删掉会让指针变 `None`，复算提前返回，报不出 `archive_not_append_only`。这正是反归档。
- **Codex PR #33 review comment 4236395663（H，P1）** 描述同一缺口。本 lane 独立确认，立为 finding。不要用「本轮基线还没有 archive」来关闭：机制必须在批次进入基线之后仍失败关闭。
- **不建议：** 削弱失败关闭，或把 V-ARC-6 改成接受整键删除。

### R5S1A-03 — Minor — H 上 R5 evidence 缺少第 3.7 / H-11 所列若干原字节

- **路径：** `docs/evidence/KOS-WORKSPACE-001-R5/`（H 共 26 个非 md 文件：size / consistency / closeout / 测试日志 / 变异证明）。没有：kos.planning JSON diff（§7.4 第 2 项 H-11）、第 4.2 节 PR/分支 GET、Codex 五端点 GET、c1 与 H 的 RES-23 删除检查原文。
- **命令：** `ls docs/evidence/KOS-WORKSPACE-001-R5/`；`rg -i 'plan|json-diff|get|codex|res23' ` 无命中。
- **本 lane：** kos.planning 已用 JSON deep-diff 复算（base→c1 只追加 `phase_docs` / `authorization_history` 各 1 项，其余键逐字不变；c1..H 零差异）。H 上只读 GET 原文在 scratch，不在仓库。缺的是落库，不是不变量本身。merge 前条件 (8) 仍未满足。

### R5S1A-04 — Minor — `--archive-base` 在基线信封不可抽取时当成空批次

- **路径：** `scripts/kos_ledger_check.py` `archive_base_unchanged` 约 687–690 行。`git show` 成功但 `envelope_from_text` 得不到 mapping 时，`extensions` 落成 `{}`，`base` 落成 `[]`，随后把任意当前 `archive` 当成「对空前缀的 append」。
- **对照：** 第 3.4 节 (3) 失败关闭；Codex comment 4236395668（P2）。717d06e 信封可读，本轮 `--archive-base 717d06e` 因此是真通过，不是被这条路径放行。仍是机制缺口。
- **不建议：** 把不可读基线改成静默通过。

**Codex 未采纳：** comment 4236395666（P1，「应用 `pr_ref.merge_commit` 祖先检查代替写回提交」）。第 3.4 节 A-3 写明「写回已在 main」且 `pr_ref` 四键齐全；对本批 RES-8..22，`merge_commit` 已是 `717d06e` 的祖先（本 lane `git merge-base --is-ancestor` 15/15 退出码 0）。不按该建议改 A-3。

**V-ARC-12 在 cA 改测试文件：** 见下文「披露」，不立 finding。

---

## 预检

| 命令 | 退出码 | 结论 |
|---|---|---|
| `git rev-parse HEAD` | 0 | `6db657c285e0674c1c5017e7ad33e3b5b99170d0` |
| `git status --porcelain` | 0，无输出 | 工作树干净 |
| `git merge-base 717d06e HEAD` | 0 | `717d06e` |
| `git rev-parse refs/remotes/github/main` | 128 | 不存在，未误用 |
| `git rev-parse origin/main` | 0 | `37e8f11`，**不用作基线** |
| `git ls-remote github refs/heads/main` | 0 | `717d06e`（GitHub main） |
| `git ls-remote github refs/heads/kos-workspace-001/r5-s1-ledger-archive` | 0 | H |
| `git ls-remote github refs/heads/kos-workspace-001/r2-s10-closeout` | 0 | `117f9f487934cfecf98c9cab1bfedd4c0b2f37d9` |

---

## §7.4 逐项（权威）

### 1. 白名单与冻结路径

**冻结路径（每个提交 `git diff --name-status <c>^ <c>`，区间作辅助）：**  
`core/`、`schemas/kos-record-v1.schema.json`、`scripts/kos_validate.py`、`scripts/validate-kos.sh`、`VERSION`、`.github/`、`README.md`、`docs/project-adaptation.md`、`CHANGELOG.md`、`templates/`、`docs/design/kos-workspace-001-phase-R2.md`、plan、设计 D：六个实现提交全部 ZERO。区间 `717d06e..H` 对上述路径亦空。

**只新增前缀（每个提交）：**  
`docs/product-decisions/human-seen/`、`docs/reviews/`（DS / IDX 除外）、`docs/evidence/KOS-WORKSPACE-001-R2-S10-postmerge/`、`docs/evidence/KOS-WORKSPACE-001-R5/` 只出现 `A`。BASE 上已有 human-seen 与已有 review 报告（DS/IDX 除外）零差异。

**DS / IDX：** 仅 c1 `M`，`numstat` 28/0 与 30/0，unified diff 只在文件末尾追加「§6 追加 18/19」与 S10/R5 索引表。其后提交零差异。符合「只追加」。

**白名单：** 见 R5S1A-01。其余变更路径落在第 3.6 节 S1 `paths` 或 W5。allowlist fixture `tests/fixtures/kos_plan_r5_allowlist.json` 与阶段文档 §3.6 JSON 围栏语义相等。

c3 文件列还写了 `tests/test_kos_cleanup.py`、`tests/test_kos_plan_check.py`、`tests/fixtures/kos_workspace_vrows.json`「只追加」；`717d06e..H` 对它们零差异。未改为通过：V-ARC 进了新文件 `tests/test_kos_ledger_archive.py`。

### 2. 逐提交 Assignment / 只在 c1 的字段 / 上限改动 / V-TPL-1

**lifecycle / authorization_action：** 全程 `active` / `phase_execution`，未改。

**只在 c1 的字段：**

| 字段 | c1 | c1 之后 |
|---|---|---|
| 顶层 `authorization_refs` | `R2` → `R5` | 零差异 |
| `kos.planning.phase_docs` | 尾部追加 R5 一项（sha256 与 blob 等于本文件） | c1..H 整个 `kos.planning` JSON 相等 |
| `kos.planning.authorization_history` | 尾部追加 R2 consumed / replaced_by R5 | 同上 |
| `kos.planning` 其他键 | 与 BASE 逐字相等 | 不变 |
| `## Stage dependencies` | R2 行改为 closed out；R5 行改为 active | 其后提交零差异 |
| R2 AUTH | 仅 PL 第五节消费：`status`/`consumption_state`/`updated_at`/Status 表，正文末尾追加消费说明 | 其后零差异 |

H-11 要求的 JSON diff 原文未入 R5 evidence（R5S1A-03）。本 lane 复算结论：不变量成立。

**W5 其余：** 各提交 envelope 只动 `updated_at`、`current_phase`、`extensions.kos.resource-ledger`（c1 换 BDA-R5、补 RES-23 `pr_ref` 两键、登记 RES-24 且不写 `pr_ref` 键；c2 写入 `pr_ref.number=33` 其余三键 null；cA 增 `archive` 第 1 批、rows 24→9）。`## History` 均为字节前缀追加。`## Current Status` 为镜像。`## Resource Ledger` 表在 c1 加 RES-24 行、cA 去掉 RES-8..22 并在表后空一行写第 3.4 节 (4) 说明段。

**f142a6b / b0162d4：** envelope JSON 无差异；只追加 History（及对应 evidence / fixture）。

**KC / KPC / KLC：** 仅 c3 改这三文件 + KW。其后提交脚本零差异。`limits=None` 字面调用未出现。V-ARC-10 单测通过（见第 4 项）。未对 3.4(6) 清单做独立 AST 全量人工逐调用点重扫；以测试与 diffstat 为辅。若 Quality lane 的 AST 与 3.4(6) 冲突，以阶段文档为准。

**`tests/test_kos_templates_scratch.py`：** 只在 c1。新增 `top_level_auth_path`（glob `KOS-WORKSPACE-001-*.md`）、docstring、负向对照对象改为顶层 ref 所指 AUTH、KOS2293 as-of = 该 AUTH `expires_at`+1 年。符合 Q-11 / H-3。c1 之后零差异。

### 3. rows digest（P:489）

命令（对 BASE）：

```
git show 717d06e:docs/assignments/KOS-WORKSPACE-001.md | python3 -c '...P:489...'
```

| rev | 退出码 | sha256 | 行数 |
|---|---|---|---|
| 717d06e | 0 | `3d04c999e2c7cb8530895ee0d672ee42aa40c0f9a06f2fa76c15be52abd27405` | 23 |
| H | 0 | `a41fc72f8c82458aa3ff3c1ff24f42d3a3bd01df29ba03148b70d4e3aa5a70e6` | 9 |

BASE 值与 BDA-R5 `artifact_bindings` 及第 4.2 节谓词 1 快照一致。  
`python3 -B scripts/kos_ledger_check.py KOS-WORKSPACE-001 --records-root docs --digest --accept-proposed` 退出码 0，报告同一 H digest（辅助）。

### 4. RES-23、RES-24、T0、`r5-` 行数

H 上活动行：RES-1 `live` clone；RES-2..7 `released` 仍在 `rows`；RES-23 `live`；RES-24 `live`。

**RES-23：** locator `origin:kos-workspace-001/r2-s10-closeout`；`pr_ref` 四键齐全：number 32、head `117f9f4…`、merge `717d06e`、merge_authorization_ref 为 S10 Human 确认句。远端 head（`git ls-remote github` 与 GET branch）= `117f9f4…`。

**RES-24：** T0 在 c1 登记 `live`、无 `pr_ref` 键；c2 写入 number 33，其余三键 null。locator `origin:kos-workspace-001/r5-s1-ledger-archive`。PR #33 OPEN，head = H。`r5-` 活动行 1 ≤ 2。归档批次不含 `r5-` 行。

### 5. 指针与 evidence 手工复算

指针（H envelope `archive[0]`）：

- seq 1，count 15
- `res_ids` 字符串序：RES-10..RES-22，然后 RES-8、RES-9
- `rows_sha256` `e3f8ba4d5e69403d8155efa33b0cf74c56aaf4dc6ddf9c072bb737934d19868a`
- `evidence_ref` `docs/evidence/KOS-WORKSPACE-001-ledger-archive-001.md`
- `archived_at` `2026-10-10T12:16:22+08:00`

evidence：41116 B，sha256 `ce1e94a0f488013dc8049776688c9d81d9db1826ee781a0b7c8146e99c45b941`；`record_type: evidence`；`evidence.rows_sha256` 与指针相同；一个 `json` 围栏保存 15 行原件。

本 lane 按 `res_id` 字符串序 `json.dumps(sort_keys=True, separators=(",",":"), ensure_ascii=False)` 复算 digest，与指针、V-ARC-2 期望值、717d06e 原行（排序后）全部相等。数值序 digest `e9c5dc5a…f59cab` 与字符串序不同，未被采用。`res_ids` == 证据 id 的字符串排序。count=15。

显示段（表后空一行，非表格行）：「已归档：第 1 批 RES-10、…、RES-8、RES-9（15 行），见 docs/evidence/KOS-WORKSPACE-001-ledger-archive-001.md，digest e3f8ba4d…868a」。前 8 位 + 后 4 位正确。

### 6. 既有 archive 批次；无 res_id 复用

BASE 无 `archive` 键。H 仅一批。活动 `rows` 与该批 `res_ids` 无交集。`--consistency --archive-base 717d06e --default-branch 717d06e --accept-proposed` 退出码 0，无 archive 诊断。机制在「当前键被整段删除」时的缺口见 R5S1A-02。

### 7. A-3 与 A-2 (5)

**未消费且 `status: active` 的 AUTH（记录加载 + 本 lane 列表）：**

| record_id | 路径 | action | res_id_whitelist | bounded_class |
|---|---|---|---|---|
| AUTH-KOS-WORKSPACE-001-R5-BRANCH-DELETE | `docs/authorizations/KOS-WORKSPACE-001-R5-branch-delete.md` | `delete_task_remote_branch` | `["RES-23"]` | kind branch，`pr_merge`，owner `KOS-WORKSPACE-001/executor`，prefix `kos-workspace-001/r5-`，max_rows 2 |
| AUTH-KOS-WORKSPACE-001-R5 | `docs/authorizations/KOS-WORKSPACE-001-R5.md` | `phase_execution` | 无 ledger 扩展 | 无 |

另：`docs/product-decisions/human-seen/` 里 E1-FIX / FIX-2 **草稿**信封仍写 active/unconsumed，但无 ledger 扩展、不以 res_id 点名、不构成 bounded_class。权威副本在 `docs/authorizations/` 已 consumed。P-6：BDA-R5 的快照 digest 绑定不算引用。

**无** `action: cleanup_task_resources` 且未消费的 AUTH。A-2 (5)：**不阻断**。当前 rows digest `a41fc72f…70e6` 无 cleanup AUTH 与之绑定。

**RES-8..22（15 行）逐行：** 皆 `released`；`pr_ref` 四键齐全；`git merge-base --is-ancestor <merge_commit> 717d06e` 与对 HEAD 均为退出码 0；不被上表 AUTH 点名或纳入 `r5-` 类别（其 locator 为 `r2-` / R1 路径）；记录信封内 open finding 0。不在活动 `rows`。RES-1、RES-23、RES-24 未进本批，符合 A-3 排除。

### 8. 删除谓词 1–6 与 receipt

本轮**不删除**。无 receipt，属预期。

**只读 GET（原文在 `/tmp/kw001-s1r-arch/gh/` 与 `res23-h-live-observations.json`）：**  
PR #32 `merged: true`，head `117f9f4…`，merge `717d06e`；分支仍在，sha 相同，`protected: false`；rules GET **403**，message 与 `RULESET_UNAVAILABLE_MESSAGE` 逐字相同；`git ls-remote github` 同 sha。

注入上述观测后：

```
python3 -B scripts/kos_ledger_check.py KOS-WORKSPACE-001 --records-root docs \
  --branch-delete-check RES-23 --accept-proposed \
  --observations /tmp/kw001-s1r-arch/res23-h-live-observations.json
```

退出码 **2**。谓词 1/2/3/5/6 `pass`；谓词 4 `unknown` / `merge_authorization_unresolved`；`pull_status` 200，`merged: true`，observed head/merge 等于行值；`tool_result.diagnostics` 恰为 KOS3415（`$.predicates[4]`，RES-23）+ 3 条 KOS3418。`executed: false`。**与第 4.2 节写定形态一致。** V-ARC-14 单测通过（锁 c2 形态，不替代 H 实测）。

**LiveObserver 直连本克隆：** locator 远程名是 `origin`，而本克隆 `origin` 是本机路径 `/Users/doubleshy0n/Dev/kos-agent-kit`，故谓词 2 `repo_mismatch`、谓词 5 `ls_remote=""`. 这是克隆布局，不是产品缺陷。权威观测用 `github` remote + `gh api`。

仓库 R5 evidence **没有** c1 GET 原文（第 4.2 节要求 c1 后两条 lane 各测一次）。见 R5S1A-03。

### 9. 未处置 finding（含 Codex）

- 落库 review 信封：open finding 0。DS「§6 追加 19」记 R5 起草各轮 ID 已关闭，357 个 ID open 0。本 lane 不把起草过程重开。
- PR #33 Codex：摘要表 Commit `6db657c`、Status Completed（2026-10-10T04:32:58Z），触发 Manual request。请求评论 `6093780314` `@codex review`（04:30:09Z）早于完成。另有 c2 时代 `@codex review` 与用量上限回复。H 上 3 条 review comment：P1 反归档（本 lane = R5S1A-02）、P1 写回提交（不采纳）、P2 不可读基线（= R5S1A-04）。
- **本报告 4 条 finding 尚未按 M-03 落 DS。** merge 前条件 (5) 与 §7.4 第 9 项在处置确认前不为 0。这是 S1 R 的预期状态，不是把「尚未 released」当成缺陷。

### 10. 占位

命令（K-7）：

```
rg -o -n '<[^<>]+>' <四份 c1 新记录>
awk '/^```kos-record$/{f=1;next} /^```$/{f=0} f' docs/assignments/KOS-WORKSPACE-001.md > /tmp/kw001-s1r-arch/as-envelope.txt
rg -o -n '<[^<>]+>' /tmp/kw001-s1r-arch/as-envelope.txt
```

| 文件 | rg 退出码 | 命中 |
|---|---|---|
| phase-R5-approval.md | 1 | 无 |
| LEDGER-ARCHIVE.md | 1 | 无 |
| AUTH-R5.md | 0 | 第 53 行 `<n>`、`<slug>`（scope 中 `r5-rec-<n>-<slug>`） |
| AUTH-R5-branch-delete.md | 1 | 无 |
| Assignment envelope | 1 | 无 |

白名单允许 `<n>`、`<slug>`。无 `<写入时刻` 类残留。通过。

### 11. 第 3.7 节 17 文件与 box 源 `cmp`

`find docs/evidence/KOS-WORKSPACE-001-R2-S10-postmerge -type f`：17 个文件，合计 **295118** B，与阶段文档第 3.7 节表一致。各文件字节与 sha256 前缀与表中所列全值/前缀相符（含两个空 `.err` 的 `e3b0c442…`）。

box 源 `/workspace/kw001/s10-work/` 在本机不存在。`cmp` **未测**，不编造。仓库侧大小与摘要与表一致，不能替代 cmp。

### 12. 两 evidence 目录无 `.md`、无 kos-record 围栏

```
find docs/evidence/KOS-WORKSPACE-001-R2-S10-postmerge/ docs/evidence/KOS-WORKSPACE-001-R5/ -name '*.md'
```
无输出，find 退出码 0。

```
rg -uuu -n '^[[:space:]]*```[[:space:]]*kos-record' docs/evidence/KOS-WORKSPACE-001-R2-S10-postmerge/ docs/evidence/KOS-WORKSPACE-001-R5/
```
退出码 **1**（无命中 = 通过）。文件类型仅 err/json/log/tsv/txt。

---

## 第 3.4 节 / cA 第一批 / 辅助命令

**一致性 / closeout（H，`--default-branch 717d06e --accept-proposed`）：**

| 模式 | 退出码 | 诊断 |
|---|---|---|
| `--consistency` | 0 | 恰 3 条 KOS3418；archive 码 0 |
| `--closeout` | 1 | KOS3101 ×3（RES-1、RES-23、RES-24）+ 3 条 KOS3418；archive 码 0 |

符合第 6 节「cA 起」与第 3.4 节 (3) 在 RES-23 仍 live 时的形态。§7.5「S1 合并时 RES-23 released」是 cW 之后，本轮不要求。

**信封大小（独立抽取 kos-record payload UTF-8 字节；`--size --at-commit` 实际读工作树，故不用它当历史证据）：**

| 提交 | B | 相对 61440 停止线 / 65536 |
|---|---|---|
| 717d06e | 55009 | 已知 |
| c1 / f142a6b | 55851 | 低于停止线；KOS3103（75% 告警） |
| c2 | 55948 | 峰值估计原写 c2；c3 略增 |
| c3 / b0162d4 | 55979 | 仍低于 61440 |
| cA / H | 15292 | 低于 KOS3103 预算 49152 |

落库 `c*-size.json` 与上表一致。archive 生效前停止线未破。

**S1 R 前 plan-check：** 见 R5S1A-01（辅助，与 §7.4 第 1 项一致，故记 finding）。

**schema：** `kos-resource-ledger-v1.schema.json` 只加可选 `archive`（required 六键，`additionalProperties: false`）。version 仍 `"1.0-proposed"`。

**WR：** 新增 2.2a，区分信封级 `archive` 与行级 `archive_ref`。

**合同表：** c3 追加 KOS3119–KOS3124（exit 1），计数 98。

**V-ARC-1..14：** `python3 -B -m unittest tests.test_kos_ledger_archive -v` 退出码 0，Ran 15（含 allowlist 对拍），约 4.1 s。本克隆有 717d06e 对象，V-ARC-12 走「可证明写回」分支。

### V-ARC-12 在 cA 改 `tests/test_kos_ledger_archive.py`

cA 文件列是 W5 + ledger-archive-001.md。该测试文件在第 3.6 节 S1 路径内（c3 引入），不在 cA 列。cA 将 V-ARC-12 从「归档前剩余项」改为：有 717d06e 对象时按第 3.4 节 (3) 对活动树断言；深度 1 无该对象时断言 15 条 KOS3123 `archive_row_ineligible`。

**判断：应披露的必要伴随改动，不立 finding。** 理由：cA 之后旧断言（仅 3 条 KOS3418 + 三条 KOS3101、假装尚未归档）会与活动树和通过定义矛盾；深度 1 路径保持失败关闭，没有改成跳过或降级。不要为了托管 checkout 变绿而削弱失败关闭。浅克隆修复 `b0162d4` 把 V-ARC-2 的 717d06e 原行放到 fixture，有对象时仍与 `git show` 对拍，同属必要伴随，且在 c3 文件 glob 内。

---

## 条件（Pass with conditions）

1. **R5S1A-01：** Human 按 sha 确认扩大 S1 allowlist 以纳入那两个计数钉文件，或等价处置；在此之前不得声称 merge 前条件 (2) 已满足。
2. **R5S1A-02 / R5S1A-04：** 修复须保持失败关闭（整键删除与不可读 `--archive-base` 均须 `archive_not_append_only` 或同等 fail-closed）。修复文件限于 c3.. 范围。补 V-ARC-6 用例。不接受削弱。
3. **R5S1A-03 与 Codex：** 第 3.7 / H-11 原字节与本报告 / Codex 的 M-03 处置按 S1 R 落 DS；merge 前第 9 项归零。
4. RES-23 删除与 cW 仍按第 4.2 / 4.1 节，**本轮未授权**。H 上注入观测的工具形态已与写定形态一致，可作为 Human merge 确认的前置证据之一；另一条 lane 须独立实测。

## 未测 / 环境

- box `/workspace/kw001/s10-work/` 不存在，§7.4 第 11 项 `cmp` 未测。
- 未跑完整 `tests/run.sh` 三解释器（V-ARC 目标文件已跑通）。
- 未跑真实删除、activity API、lease、`kos_cleanup --apply`。
- LiveObserver 直连本克隆的 `origin` 不能代表 GitHub；H 形态以注入的 github GET 为准。
- 本报告不读取 Quality lane 输出，不与之通信。
