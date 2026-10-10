审阅者是本机 Grok 子代理（Quality lane），不是固定 agent a5c8e452-45a6-436f-bd24-be2a3668c72d（该 id 在这台 Mac 上不存在）。与执行线共用同一台 Mac 和 gh 账号 shchnk1103；不自行认定独立性。

# KOS-WORKSPACE-001 R5 S1 R Quality 审阅

- **Lane：** Quality，只读。未打开 `/tmp/kw001-s1r-arch`，未读 Architecture 报告，未派子代理。
- **仓库：** `/Users/doubleshy0n/Dev/kw001/r5-s1-clone`
- **冻结 head H：** `6db657c285e0674c1c5017e7ad33e3b5b99170d0`（`git rev-parse HEAD` 一致）
- **分支：** `kos-workspace-001/r5-s1-ledger-archive`
- **diff 基线：** GitHub `main` = `717d06eb40416abd714e2a26f68cf6f0834718c8`。本克隆无 `refs/remotes/github/main`。`origin/main` = `37e8f11f6870b4592cd68426e5ef391c094502c6`，未当基线。
- **工作树：** `git status --porcelain` 空；审阅过程未改仓库。scratch 仅 `/tmp/kw001-s1r-qual/`。
- **阶段文档：** `docs/design/kos-workspace-001-phase-R5.md` 已批准，本轮不重审起草。权威清单为该文件 §7.4 第 1–12 项。工具 `--accept-proposed` 为辅助。

## 结论

**Pass with conditions**

当前 H 上第 1 批归档（RES-8..22，15 行）的指针、evidence 摘要、`--size` / `--consistency` / `--closeout`、A-3 逐行祖先证明、RES-23 删除检查形态，以及 V-ARC-1..14 在 Python 3.10.22 与 3.12.4 上的运行结果，均与阶段文档第 3.4 节 (3)、第 4.2 节和第 6 节的按模式定义一致。CHANGELOG 相对 `717d06e` 零差异。本轮未执行删除。

不能给 Pass：`--archive-base` 在删除整个 `archive` 键时失败开放（与「不得反归档」及 V-ARC-6 不完全锁定）；c3 改了第 3.6 节 allowlist 外的两份登记表钉测试。cA 改 `tests/test_kos_ledger_archive.py` 的 V-ARC-12 是应披露的必要伴随改动，已披露，失败关闭，不立 finding，也不建议削弱失败关闭来迁就浅克隆。

## Findings（3）

| ID | 严重度 | 摘要 |
|---|---|---|
| R5S1Q-01 | Major | 删除 `archive` 键时 `--archive-base` 不报 `archive_not_append_only` |
| R5S1Q-02 | Major | c3 改了第 3.6 节 S1 allowlist 外的 `tests/test_kos_contract_registry.py` 与 `tests/test_kos_workspace_schemas.py` |
| R5S1Q-03 | Minor | `--archive-base` 在 `git show` 成功但 envelope 不可提取时把基线当成空 archive |

Blocker 0，Major 2，Minor 1，Note 0。

条件：合并前在同一 PR（c3 文件列）修复 R5S1Q-01，并给 V-ARC-6 补「删除 `archive` 键」负向；Human 按 M-03 接受或否决 R5S1Q-02（冻结的 3.6 文本不能在 S1 改）；R5S1Q-03 建议一并修。

---

## 0. 入口核对

```
git rev-parse HEAD
# 6db657c285e0674c1c5017e7ad33e3b5b99170d0   exit 0
git status --porcelain
# 空   exit 0
```

实现提交（`717d06e..H`，线性）：

| 标签 | SHA | 说明 |
|---|---|---|
| c1 | `9ab9a55252f70d495f7f0b398e45cb07146745b8` | 进入阶段记录 |
| （c1 日志） | `f142a6bc094ae577afb525c2284092098cae8734` | 落库 Python 3.10 测试日志 |
| c2 | `cbdd2d43e8a380c780c244732f86725e62608da0` | RES-24 `pr_ref.number` = 33 |
| c3 | `8de899b8a31a2f4630b62254c0cc6ab46de6efa4` | archive 机制 |
| 浅克隆修复 | `b0162d4fb1a0e1ba72f3967112d284316b19872d` | RES-8..22 digest fixture |
| cA = H | `6db657c285e0674c1c5017e7ad33e3b5b99170d0` | 第 1 批归档 |

`f142a6b` 只改 Assignment History 与 `docs/evidence/KOS-WORKSPACE-001-R5/c1-tests-3.10.22.log`（`A`），属于 W5 + 只新增，不立 finding。

---

## 1. §7.4 第 1 项：白名单、冻结路径、只新增

**冻结路径**（`core/`、`schemas/kos-record-v1.schema.json`、`scripts/kos_validate.py`、`scripts/validate-kos.sh`、`VERSION`、`.github/`、`README.md`、`docs/project-adaptation.md`、`CHANGELOG.md`、P、PLAN、D、`templates/`）：

```
git diff --exit-code 717d06eb40416abd714e2a26f68cf6f0834718c8 HEAD -- <冻结路径>
# exit 0
```

逐提交同样为零。CHANGELOG 相对 `717d06e` 零差异。

**只新增前缀**（`docs/product-decisions/human-seen/`、`docs/reviews/`、`docs/evidence/KOS-WORKSPACE-001-R2-S10-postmerge/`、`docs/evidence/KOS-WORKSPACE-001-R5/`；DS / IDX 除外）：每个提交 `git diff --name-status <c>~1 <c>` 在这些前缀下只有 `A`。c1 对 `docs/reviews/KOS-WORKSPACE-001-R1-disposition.md` 与 `KOS-WORKSPACE-001-R1-review-index.md` 为 `M`（阶段文档允许的 append-only 例外）。无 VIOLATION。

**第 3.6 节 S1 allowlist（权威人工；工具辅助）：**

```
python3 -B scripts/kos_plan_check.py KOS-WORKSPACE-001 --records-root docs \
  --assignment-diff --step S1 --allowlist tests/fixtures/kos_plan_r5_allowlist.json \
  --accept-proposed --base 717d06eb40416abd714e2a26f68cf6f0834718c8 --head HEAD \
  --git-dir /Users/doubleshy0n/Dev/kw001/r5-s1-clone
# 进程 exit 1；tool_result.exit_code 1
# 3×KOS3418 + 2×KOS3308 path_outside_allowlist
#   tests/test_kos_contract_registry.py
#   tests/test_kos_workspace_schemas.py
```

与 §7.4 第 1 项不一致处立 **R5S1Q-02**（工具与人工一致，不是执行者 History 数字）。cA 的 `tests/test_kos_ledger_archive.py` 在 3.6 S1 `paths` 内，assignment-diff 未报。

---

## 2. §7.4 第 2 项：逐提交 Assignment / 只在 c1 / 上限 / V-TPL-1

从 envelope JSON 逐提交 flatten：

- **c1：** 顶层 `authorization_refs`、`updated_at`、`current_phase`；`kos.planning.phase_docs` 与 `authorization_history` 各尾部追加 1 项；`kos.resource-ledger.authorization_refs` 与 `rows`（RES-23 `pr_ref` 补齐，RES-24 登记且**不写** `pr_ref` 键）。lifecycle=`active`、`authorization_action=phase_execution` 相对 `717d06e` 不变。
- **c1 日志 / 浅克隆修复：** envelope 零差异（只 History / 测试）。
- **c2：** `rows`（RES-24 `pr_ref.number=33`，其余三键 null）、`updated_at`、`current_phase`。
- **c3：** 仅 `updated_at`、`current_phase`。
- **cA：** `archive` 第 1 批、`rows` 移出 RES-8..22、`updated_at`、`current_phase`。

`kos.planning` 除上述两处 append 外，其余键 base↔c1 逐字相等；c1..HEAD 整段相等。JSON 对照写在 scratch `planning-base.json` / `planning-c1.json` / `planning-head.json`。R5 evidence 目录**没有** H-11 要求的该 JSON diff 原文件；内容由本 lane 复算通过，不另立 ID。

`## Stage dependencies` 正文 c1..HEAD 相等（只在 c1 改）。

**KC / KPC：** `git diff` 只含第 3.4 节 (6) 所列：`read_profile` / `profile_limits`、`self.limits`、`execute()` 开头 `fatal`、以及 `record_envelope_text` / `load_records_checked` / `record_files` / `auth_lifecycle_change` / `kw_record_path` 的 `limits=`。无 `limits=None` 调用字面值。

**KLC：** 上限相关为 `Context.limits()` → `kw.profile_limits`、`find_record_file` / `envelope_from_text` / `ledger_rows_at` 加 `limits=`；其余新增为 archive 复算、`--archive-base`、`--timeliness` 保留已归档 id、`evaluate_branch_delete` 计入已归档行（第 3.4 节 (1)(3)(8)(13)）。`envelope_display` 函数体未改（hunk 只是后续插入）。

**`tests/test_kos_templates_scratch.py`：** 只改对照对象（顶层 `authorization_refs` 所指 AUTH）、KOS2293 as-of（该 AUTH `expires_at` + 1 年）、helper `top_level_auth_path`（glob `KOS-WORKSPACE-001-*.md`）与 docstring。符合 Q-11 / H-3。

schema 只在 `kos-resource-ledger-v1.schema.json` 加可选 `archive`（`additionalProperties: false` 保持）。

---

## 3. §7.4 第 3 项：rows digest

算法：`res_id` 字符串序，`json.dumps(sort_keys=True, separators=(',', ':'), ensure_ascii=False)`，UTF-8 SHA-256。

| 对象 | 结果 |
|---|---|
| `717d06e` 活动 rows（23 行） | `3d04c999e2c7cb8530895ee0d672ee42aa40c0f9a06f2fa76c15be52abd27405`（与 P:489 一致） |
| 第 1 批 RES-8..22 字符串序 | `e3f8ba4d5e69403d8155efa33b0cf74c56aaf4dc6ddf9c072bb737934d19868a` |
| 同批数值序（负对照） | `e9c5dc5ad37e41bfc4c43ddb7b4feb25719505313bffc63d147c8864e2f59cab` |
| H 活动 rows（9 行） | `a41fc72f8c82458aa3ff3c1ff24f42d3a3bd01df29ba03148b70d4e3aa5a70e6` |

---

## 4. §7.4 第 4 项：RES-23 / RES-24 / T0 / `r5-` 行数

- **RES-23：** `live`；locator `origin:kos-workspace-001/r2-s10-closeout`；c1 补齐 `pr_ref`：number 32、head `117f9f487934cfecf98c9cab1bfedd4c0b2f37d9`、merge `717d06eb40416abd714e2a26f68cf6f0834718c8`、`merge_authorization_ref` 仍为 Human R2 closeout 句。远端 `git ls-remote` 仍为 `117f9f4…`。
- **RES-24：** c1 登记 `live`、无 `pr_ref` 键；c2 写入 `number: 33`，其余三键 null。locator `origin:kos-workspace-001/r5-s1-ledger-archive`。远端 head = H。
- **`r5-` 行：** 活动 rows 中仅 RES-24，1 ≤ 2。归档批无 `r5-` id。
- **T0：** 分支行在 c1（第一推送提交）登记。

---

## 5. §7.4 第 5 项：指针与 evidence 手工复算

文件 `docs/evidence/KOS-WORKSPACE-001-ledger-archive-001.md`（41116 B）。

- kos-record：`record_type: evidence`，`evidence.rows_sha256` = `e3f8ba4d5e69403d8155efa33b0cf74c56aaf4dc6ddf9c072bb737934d19868a`。
- 正文**一个** `json` 围栏，15 行，存储顺序已是字符串序（`RES-10`…`RES-9`）。
- 指针：`seq=1`，`count=15`，`res_ids` 与字符串序相同，`rows_sha256` 相同，`evidence_ref` 指向该文件。
- 本机按 `res_id` 字符串序 + 规定 `json.dumps` 复算 SHA-256 **等于**指针与 envelope。
- 派生段（表后空一行）：`已归档：第 1 批 RES-10…RES-9（15 行），见 docs/evidence/KOS-WORKSPACE-001-ledger-archive-001.md，digest e3f8ba4d…868a`。符合第 3.4 节 (4)。

---

## 6. §7.4 第 6 项：既有批次 / 不复用

H 上 `archive` 仅 1 批。`--archive-base 717d06e`（该提交无 archive）exit 0，仅 3×KOS3418，无 `archive_not_append_only`。活动 rows 与归档 `res_ids` 交集为空。批次内无重复 id。RES-8..22 不在活动 rows。

删除**整个键**的反归档见 R5S1Q-01（当前 H 未发生）。

---

## 7. §7.4 第 7 项：A-3 与 A-2 (5)

**未消费 / active AUTH（逐一）：**

| ID | status | consumption | action | whitelist / bounded_class | 是否点名 RES-8..22 |
|---|---|---|---|---|---|
| AUTH-KOS-WORKSPACE-001-R5 | active | unconsumed | phase_execution | 无 ledger 扩展 | 否 |
| AUTH-KOS-WORKSPACE-001-R5-BRANCH-DELETE | active | unconsumed | delete_task_remote_branch | whitelist `["RES-23"]`；bounded `kos-workspace-001/r5-` max_rows 2 | 否（RES-8..22 为 `r2-`） |
| AUTH-KOS-WORKSPACE-001-PLAN | superseded | unconsumed | plan_only | 无 | `unconsumed_auth_cites` 要求 `status==active`，不计入 |

其余 AUTH 均为 `consumed`。无 `cleanup_task_resources` 未消费记录。A-2 (5) 通过。

**A-3 15 行：** 皆 `released`；`pr_ref` 四键齐全；`merge_commit` 对 `717d06e` 的 `git merge-base --is-ancestor` 全部 exit 0。扫描带 `review.findings` 的记录，无 open finding 引用 RES-8..22。

---

## 8. §7.4 第 8 项：RES-23 谓词（本轮不删除）

只读 GET 原文在 scratch：`get-pr32.json`、`get-branch-res23.json`、`get-repo.json`、`get-branch-rules.json`、`ls-remote.txt`、`res23-observations.json`。

- PR #32 `merged: true`，head `117f9f4…`，merge `717d06e…`。
- 分支仍存在，sha `117f9f4…`，`protected: false`。
- rules：HTTP 403，message 恰为 `Upgrade to GitHub Pro or make this repository public to enable this feature.`
- 仓库 `private: true`，`owner.type: User`，`default_branch: main`。

```
python3 -B scripts/kos_ledger_check.py KOS-WORKSPACE-001 --records-root docs \
  --git-dir <本仓库> --default-branch 717d06eb40416abd714e2a26f68cf6f0834718c8 \
  --branch-delete-check RES-23 --observations /tmp/kw001-s1r-qual/res23-observations.json \
  --as-of 2026-10-09T12:00:00+08:00 --accept-proposed
# 进程 exit 2；tool_result.exit_code 2；receipt.exit_code 2；executed false
```

谓词 1/2/3/5/6 `pass`；谓词 4 `unknown` / `merge_authorization_unresolved`；observed：`merged: true`、`observed_head_sha` `117f9f4…`、`observed_merge_commit` `717d06e…`、`pull_status` 200，四键等于行值。诊断恰 4 条：KOS3415 `$.predicates[4]` RES-23 + 3×KOS3418。与第 4.2 节唯一被接受形态一致。V-ARC-14 测试亦锁住该诊断集（fixture 为 c2 记录，无 archive 诊断）。

未调用删除、`--apply`、lease 或 adapter。

---

## 9. §7.4 第 9 项：未处置 finding（含 Codex）

DS「§6 追加 19」称 R-a 至 Rev 5 已关闭、Rev 6 无新 ID。本轮是实现审查，不把草案 finding 再算一遍。

Codex（只读 GET，原文 `get-pr33-comments.json` 等）：

- 摘要表：Code Review **Completed** `2026-10-10T04:32:58.608446Z`，Commit `6db657c`，Manual request。完成时刻晚于请求评论 `6093780314`（`2026-10-10T04:30:09Z`，正文恰 `@codex review`）。该请求 reactions `[]`，无 👍；以摘要 Completed 行为准，H 的 Codex 完成条件满足。
- 更早 `6082732678` `@codex review` 后连接器回复 usage limit。
- 对 H 的 3 条 review comment（`pulls/33/comments`）：

  1. P1 删除 `archive` 键跳过 append-only → **采纳为 R5S1Q-01**。
  2. P1 应核对 released 写回而非 `pr_ref.merge_commit` → **不采纳为相对本阶段文档的缺陷**。第 3.4 节 A-3 的写回证明即 `merge_commit` 为 default-branch 祖先；本批 15 个 merge 均已是 `717d06e` 祖先，且这些行在 `717d06e` 上已是 `released`。加强核对超出已批准文本。
  3. P2 基线 envelope 不可读时失败开放 → **采纳为 R5S1Q-03**。

Human 确认本报告之前，上述 ID 仍 open。这是 S1 R 的产出，不是「item 9 预先为零」。

托管 check（H）：GitGuardian success；`tests (3.10)` success；`tests (3.12)` success。

---

## 10. §7.4 第 10 项：占位

命令按 K-7。允许模式：`<n>`、`<slug>`、`<seq 三位>`、`<ref>`、`<res_id>`、`<json>`、`<evidence_ref>`、`<path>`。

| 对象 | `rg -o -n '<[^<>]+>'` | 结论 |
|---|---|---|
| PD-R5 | exit 1，0 命中 | 通过 |
| LEDGER-ARCHIVE | exit 1，0 命中 | 通过 |
| AUTH-R5 | exit 0，行 53 `<n>`、`<slug>` | 在白名单（`r5-rec-<n>-<slug>`） |
| BDA-R5 | exit 1，0 命中 | 通过 |
| Assignment envelope（awk 提取，15293 B） | exit 1，0 命中 | 通过 |

---

## 11. §7.4 第 11 项：第 3.7 节 17 文件

本机对 `docs/evidence/KOS-WORKSPACE-001-R2-S10-postmerge/` 17 个文件复算：字节合计 **295118**，各文件字节与 sha256 前缀均与阶段文档表一致（含两个空 `.err` 的 `e3b0c442…`）。文件数 17，无额外、无缺失。

box 源 `/workspace/kw001/s10-work/` 在本机不存在，`cmp` **未测**，不编造。

---

## 12. §7.4 第 12 项：evidence 目录无 `.md`、无 kos-record 围栏

```
find docs/evidence/KOS-WORKSPACE-001-R2-S10-postmerge/ docs/evidence/KOS-WORKSPACE-001-R5/ -name '*.md'
# 输出空，exit 0

rg -uuu -n '^[[:space:]]*```[[:space:]]*kos-record' \
  docs/evidence/KOS-WORKSPACE-001-R2-S10-postmerge/ docs/evidence/KOS-WORKSPACE-001-R5/
# exit 1（无命中 = 通过）
```

---

## 13. `--size` / `--consistency` / `--closeout`（H，本机重跑）

`--git-dir` 本仓库，`--default-branch 717d06eb40416abd714e2a26f68cf6f0834718c8`。无 `github/main`。

| 命令 | 进程 exit | 诊断 | 结论 |
|---|---|---|---|
| `--size` | 0 | 无；`envelope_bytes=15292`，budget 49152，max 65536 | 归档后回到 KOS3103 告警线以下；约 15.3 KB |
| `--consistency --accept-proposed` | 0 | 恰 3×KOS3418；archive 码为零 | 第 3.4 节 (3) / 第 6 节 cA |
| `--closeout --accept-proposed` | 1 | KOS3101 RES-1/23/24 + 3×KOS3418；archive 码为零 | 同上 |
| `--consistency --accept-proposed --archive-base 717d06e` | 0 | 恰 3×KOS3418 | 相对空基线 append-only 成立 |

不传 `--git-dir` 但在本仓库跑 `--consistency` 亦 exit 0（`project_root` 即本库，对象存在）。把 `docs/` 拷到无 git 的临时目录再跑：exit 1，15×KOS3123（RES-8..22）+ 3×KOS3418。失败关闭，与 cA 后 V-ARC-12 浅克隆分支一致。

---

## 14. 登记表与 CHANGELOG

`ops/contract-registry.md`：

| Code | Token | 退出码 | 实现 `kw.CODES` |
|---|---|---|---|
| KOS3119 | `archive_digest_mismatch` | 1 | `(token, EXIT_BLOCKED=1)` |
| KOS3120 | `archive_evidence_unreadable` | 1 | 同 |
| KOS3121 | `archive_res_id_reused` | 1 | 同 |
| KOS3122 | `archive_not_append_only` | 1 | 同 |
| KOS3123 | `archive_row_ineligible` | 1 | 同 |
| KOS3124 | `archive_blocked_by_cleanup_auth` | 1 | 同 |

`len(CODES)=98`；退出码计数 `{1: 65, 2: 31, 0: 2}`；表下「计数：98 个码；退出码 `1` 65 个、`2` 31 个、`0` 2 个」一致。

CHANGELOG vs `717d06e`：`git diff --exit-code` **0**。

---

## 15. V-ARC-1..14 是否锁住第 3.5 节

命令（各一次，仓库未写 `.pyc`）：

```
PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3.10 -B -m unittest tests.test_kos_ledger_archive
# Python 3.10.22；Ran 15；OK；exit 0；约 3.624s

PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest tests.test_kos_ledger_archive
# Python 3.12.4；Ran 15；OK；exit 0；约 3.785s
```

`tests/run.sh`（`PYTHONDONTWRITEBYTECODE=1`，本机 python3 3.12.4）：exit 0；`Ran 377 tests`（362+15），`OK (skipped=2)`。未跑 3.13 全套；hosted `tests (3.10)` / `tests (3.12)` 已绿。

| V 行 | 锁定强度 | 说明 |
|---|---|---|
| V-ARC-1 | 够 | schema + evaluator 接受 archive、拒绝未知键；count≠len(res_ids) 不走 schema，交给复算 |
| V-ARC-2 | 够 | 字符串序摘要钉死；数值序钉死且不得被接受；有对象时 fixture=`git show` 717d06e 行 |
| V-ARC-3 | 够 | count / res_ids / digest 三例均 `archive_digest_mismatch`，且仍 schema-valid |
| V-ARC-4 | 够 | missing / escape / absolute / symlink / unclosed / repeated |
| V-ARC-5 | 够 | rows 重现与两批列出 |
| V-ARC-6 | **偏弱（R5S1Q-01）** | 锁住改 `archived_at` 与空数组截断；**不锁删除整个 `archive` 键**。实现：空数组会报 KOS3122；删键则 `archive_pointer` 返回 None，`--archive-base` 被跳过 |
| V-ARC-7 | 够用 | live、缺 `pr_ref` 键、未消费点名、类别、无 disposition 的 finding；消费 AUTH 正路径无 archive 码。未覆盖 M-03 已关闭 finding 不拦截（实现有 `finding_still_open`） |
| V-ARC-8 | 够 | 未消费 cleanup + 当前 rows digest |
| V-ARC-9 | 够 | 谓词 1 `row_outside_snapshot_or_bounds`，archived 计入 bounded_class |
| V-ARC-10 | 够 | AST (a)(i)–(iii)；e1/e2 函数层入口；不可读 Profile `observation_input_invalid`；`--profile` 覆盖 |
| V-ARC-11 | 够 | 默认 65536 与 Profile 512，恰上限过、+1 无 envelope |
| V-ARC-12 | 够（双路径） | 有 `717d06e` 对象：archive 码为零，其余恰为已知项。无对象：15×KOS3123。本克隆走前者；后者在无 git 的 docs 拷贝上独立复现 |
| V-ARC-13 | 够 | 仅存在于 archive evidence 的 id 的 deletion/writeback 不丢 |
| V-ARC-14 | 够 | 谓词形态 + 恰 4 条诊断 + exit 2；成功路径无 archive 码。H 实测与第 4.2 节一致 |

变异证明 `docs/evidence/KOS-WORKSPACE-001-R5/c3-varc-mutation.txt`：c2 上新测试 FAILED；c3 拷贝上 14 个变异均 KILLED。不把该文件数字当本轮证据；本轮测试已重跑。

---

## 16. cA 改 V-ARC-12：必要伴随，不立 finding

cA `git diff --name-status`：

```
M docs/assignments/KOS-WORKSPACE-001.md
M docs/evidence/KOS-WORKSPACE-001-R5-implementation.md
A docs/evidence/KOS-WORKSPACE-001-R5/ca-*.json|log
A docs/evidence/KOS-WORKSPACE-001-ledger-archive-001.md
M tests/test_kos_ledger_archive.py
```

`tests/test_kos_ledger_archive.py` **不在**第 3.2 节 cA 文件列（W5 + evidence md），**在**第 3.6 节 S1 paths。History 与 implementation.md 已写明：旧 V-ARC-12 把检查器指到无对象库的临时目录，写入 archive 后 15 行会因写回无法证明而不合格。

cA 后的测试：对象存在则 `--git-dir` 本仓库、`--default-branch` `717d06e`，断言第 3.4 节 (3)；深度 1 无对象则断言 15×KOS3123，**不是**跳过或改成通过。本 lane 在无 git 拷贝上得到同样 15×KOS3123。判定为**应披露的必要伴随改动**，已披露，失败关闭。**不立 finding。不要削弱失败关闭来迁就浅克隆。** `.github/` 仍冻结。

`docs/evidence/KOS-WORKSPACE-001-R5-implementation.md` 相对浅克隆修复提交为前缀追加（+23 行）。

---

## 17. Finding 详情

### R5S1Q-01 Major — 删 `archive` 键时 append-only 失败开放

- **路径：** `scripts/kos_ledger_check.py` `archive_recompute` / `archive_pointer`（约 615–708 行）
- **diff 行为：** `archive` 键缺失 → `archive_pointer` 返回 `None` → `archive_recompute` 直接 `return []`，不调用 `archive_base_unchanged`。
- **命令（scratch，未改仓库）：** 拷贝 `docs/`，删除 envelope 的 `archive` 键，`--archive-base 6db657c`、`--consistency --accept-proposed`。**exit 0**，诊断仅 3×KOS3418，**无** `archive_not_append_only`。对照：同法把 `archive` 改为 `[]`，exit 1，出现 KOS3122。
- **为何 Major：** 第 3.4 节 (1)「不得反归档」；V-ARC-6 标题含「反归档」；Codex P1 同点。空数组路径已锁，删键未锁。当前 H 未发生反归档，故不是 Blocker。
- **修复方向：** `--archive-base` 有值时即使当前键缺失也要跑基线比较；V-ARC-6 增加删键用例。不要把浅克隆改成跳过。

### R5S1Q-02 Major — allowlist 外测试钉

- **路径：** `tests/test_kos_contract_registry.py`、`tests/test_kos_workspace_schemas.py`（c3）
- **命令：** 上文 assignment-diff，exit 1，两路径 KOS3308。
- **diff：** 计数 92→98、退出码 1 的 59→65；`archive_` token 不进入 FIX-2 折叠前哈希。History 已披露「不在第 3.6 节 allowlist 内；本步仍改了这两处计数钉」。
- **为何仍立 finding：** §7.4 第 1 项白名单是权威清单，工具与人工一致。V-REG-1 需要改钉，3.6 在 c1 已锁定且 S1 不改 phase doc，故这是**必要但越界**的伴随，须 Human 接受例外，不能当成白名单已允许。
- **对比 V-ARC-12：** 该测试文件在 3.6 S1 paths 内，故不立 ID。

### R5S1Q-03 Minor — 基线 envelope 不可读当空 archive

- **路径：** `scripts/kos_ledger_check.py` `archive_base_unchanged`（约 676–698 行）
- **代码：** `git show` 为 None 时已报 `archive_not_append_only`；`git show` 成功但 `envelope_from_text` 得 `None` 时，`extensions={}`、`base=[]`，当前 archive 被当成「相对空基线的纯追加」而通过。
- **Codex P2** 同点。需损坏的历史 Assignment 才触发，故 Minor。建议与 R5S1Q-01 同改。

---

## 18. 未测 / 未执行

- 第 3.7 节与 box `/workspace/kw001/s10-work/` 的 `cmp`（源不在本机）。
- `tests/run.sh` 的 Python 3.13 解释器（本机跑了 3.12.4；archive 套件另跑 3.10.22；hosted 3.10/3.12 绿）。
- 真实 `kos_cleanup --apply`、真实 lease/adapter、RES-23 删除（按授权禁止 / 本轮不执行）。
- 未读 Architecture 产出。

工作树在全部命令后仍干净：`git status --porcelain` 空，HEAD 仍为 H。
