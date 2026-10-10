审阅者是本机 Grok 子代理（Architecture lane），不是固定 agent fcb4dac4-3537-48b6-9d1b-1659f0fe9f9e。与执行线共用同一台 Mac 和 gh 账号 shchnk1103。不自行认定 required-independent。

# KOS-WORKSPACE-001 R5 S1 RR — Architecture 复审

这是对上一轮 Architecture 报告的复审，不是重写。上一轮报告 `docs/reviews/R5-S1R-architecture.md` 为 22223 B，sha256 `815fca606809081356d0d4f2ac1898ad36b2ffd4a1ee95611258abe90faccd55`，与冻结记录一致。处置见 `docs/reviews/KOS-WORKSPACE-001-R1-disposition.md`「§6 追加 20」。未读 Quality 报告正文；该文件只核了落库字节。未打开 `/tmp/kw001-s1rr-qual` 或 `/tmp/kw001-s1r-qual`。

- **对象：** `8ae0d4da7a44f2cb3e5bf6e888b7a493e5dda250`（`kos-workspace-001/r5-s1-ledger-archive`）。父提交 `6db657c285e0674c1c5017e7ad33e3b5b99170d0`。`git rev-parse HEAD` 等于该 sha。`git status --porcelain` 为空。审阅结束时仍如此。
- **仓库：** `/Users/doubleshy0n/Dev/kw001/r5-s1-clone`。remote `github` 为 `https://github.com/shchnk1103/kos-agent-kit.git`。不以 `origin/main`（`37e8f11`）为 diff 基线。GitHub main 仍是 `717d06eb40416abd714e2a26f68cf6f0834718c8`（本克隆 `git cat-file -t` 为 commit）。
- **只读 GET：** PR #33 `state=open`、`merged=false`、`head.sha` 等于本 sha。未发评论，未补发 `@codex review`。Human 2026-10-10 原话是不再发「@codex review」。缺这条评论不是 finding，也不是 Blocker。
- **未做：** commit、push、merge、删分支、改仓库、`kos_cleanup --apply`、lease、删除 RES-23。scratch 只在 `/tmp/kw001-s1rr-arch/`。未把 `rereview_status` 写入仓库。

## Verdict

**Pass**

HD2-5：Pass 高于 Pass with conditions。本复审没有新的 Blocker、Major、Minor 或 Note。上一轮要在本提交修复的 R5S1A-02 与 R5S1A-04 为 **closed**。这不是合并许可，也不是 cW 许可。

## Findings

计数：Blocker 0，Major 0，Minor 0，Note 0。共 0。没有新 ID（未使用 R5S1A-05）。

R5S1A-01 与 R5S1A-03 在「§6 追加 20」中是 `accept`。本复审不把它们改判成必须在 `8ae0d4d` 修复。不宣称第 3.1 节 merge 条件 (2) 已满足：本提交没有改阶段文档、allowlist fixture，也没有撤回 c3 那些白名单外计数钉。不宣称 §7.4 第 11 项已满足：本机没有 `/workspace/kw001/s10-work/`，17 个第 3.7 节文件的 `cmp` 仍未做。不宣称 §7.4 第 9 项已经为零：本 lane 只关闭自己的两条 `fix`；Quality 的对应 ID 不由本报告关闭。

## R5S1A-02 — closed

Codex comment `4236395663`（P1，正文仍是「current key is absent 时不得跳过 `archive_base_unchanged`」；`commit_id` 仍为 `6db657c285e0674c1c5017e7ad33e3b5b99170d0`）随此项关闭。不另计 ID。

`scripts/kos_ledger_check.py` 的 `archive_recompute`（约 704–717 行）：`archive_pointer()` 为 `None` 且 `args.archive_base` 为真时，调用 `archive_base_unchanged(ctx, [])`，不再直接 `return []`。没有 `--archive-base` 时仍 `return []`。`--consistency`（约 763 行）与 `--closeout`（约 258 行）都走这个函数。第 3.4 节 (3) 的复算入口就是这两处。

`archive_pointer` 只在键不存在时返回 `None`。空列表相对已有批次时，`archive[:len(base)] != base`，诊断为 `archive_not_append_only`（KOS3122，退出码 1），消息 `existing archive batches changed or were removed`。

证据：

1. 本机命令（exit 0，1 test OK，0.929s）：

```
cd /Users/doubleshy0n/Dev/kw001/r5-s1-clone
PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3.10 -B -m unittest tests.test_kos_ledger_archive.ArchiveDigestTests.test_v_arc_06_append_only
```

V-ARC-6 的 `deleted_key` 子例：基线提交有 archive，工作树 `pop("archive")`，`--consistency --archive-base <base>`，断言退出码 1，且 `archive_` token 恰为 `archive_not_append_only`。`missing_key_without_base` 断言没有 `archive_` token。落库的修复前原文 `docs/evidence/KOS-WORKSPACE-001-R5/s1r-varc6-survive-3.10.22.txt`（2389 B，sha256 `356455e437a18a09d33c2ca0d9d12b96c407437f7e28c0c5515245c53944c531`）显示这两则在旧检查器上是 exit 0、诊断为空。修复后模块日志 `s1r-archive-module-after-fix-3.10.22.txt`（2996 B，sha256 `0e3f9064ab06fa2135801fafae3f4e64bf8b1eada54e3c4af26357c28a876f0d`）为 15 项 OK。

2. 同一断言的消息探针（scratch，未改仓库）：`deleted_key` 为 exit 1，唯一归档诊断 `(archive_not_append_only, existing archive batches changed or were removed)`。

3. 活动信封整键删除（只改 `/tmp/kw001-s1rr-arch/delkey` 里的副本，`--git-dir` 指向本克隆）：

```
cd /Users/doubleshy0n/Dev/kw001/r5-s1-clone
PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3.10 -B scripts/kos_ledger_check.py KOS-WORKSPACE-001 \
  --records-root docs --project-root /tmp/kw001-s1rr-arch/delkey \
  --git-dir /Users/doubleshy0n/Dev/kw001/r5-s1-clone \
  --consistency --archive-base 8ae0d4da7a44f2cb3e5bf6e888b7a493e5dda250 \
  --default-branch 717d06eb40416abd714e2a26f68cf6f0834718c8 --accept-proposed
```

退出码 1。归档诊断恰一条：KOS3122 `archive_not_append_only`，path `$.archive`，消息同上。其余只是 3 条 KOS3418。同一副本去掉 `--archive-base` 后退出码 0，归档诊断 0 条，只剩 3 条 KOS3418。

## R5S1A-04 — closed

Codex comment `4236395668`（P2，正文仍要求非 mapping 的基线不得当成空 archive）。GET 显示其 `commit_id` 现为 `8ae0d4da7a44f2cb3e5bf6e888b7a493e5dda250`、`line` 693，`created_at` 仍是 `2026-10-10T04:32:55Z`。这是锚点随推送移动，不是新的 review。不另计 ID。当前 689–690 行已在提取结果不是 mapping 时返回。

`archive_base_unchanged`：`git show` 成功后，`envelope_from_text` 的结果若不是 mapping（含 `None`：无围栏、不是对象、超过文档上限），发 `archive_not_append_only`，消息 `envelope at {ref} is unreadable`。可读信封没有 `archive` 键时 `base` 仍是 `[]`，第一批追加不是反归档。

证据：

1. 上列 V-ARC-6 中 `unreadable_base`（无 kos-record 围栏的已提交文件）与 `first_batch_on_empty_base` 均随该测试 OK。消息探针：`unreadable` 为 exit 1，唯一归档诊断的消息为 `envelope at adbc8f94467945be7b2d64d6160d968aeaa89aab is unreadable`。
2. 活动信封相对 `717d06e`（该提交可读且没有 archive 键，当前是第 1 批）没有归档诊断。见下方一致性命令。这是正例，不是不可读路径。

## Codex `4236395666`

维持 DS 的 `accept`（不采纳）。本 diff 没有改 A-3，也没有改写回证明。不建议改用写回提交代替 `pr_ref.merge_commit`。该 comment 的 `commit_id` 现同样显示为 `8ae0d4d`，正文仍是原 P1；`kos_ledger_check.py` 的本次 diff 只动 archive 复算，不到达该建议所讨论的行。

## 范围

`git diff --name-status 6db657c285e0674c1c5017e7ad33e3b5b99170d0..8ae0d4da7a44f2cb3e5bf6e888b7a493e5dda250`：

| 路径 | 状态 | 判定 |
|---|---|---|
| `scripts/kos_ledger_check.py` | M，12 增 3 删 | c3 起文件列；只改 `archive_base_unchanged` / `archive_recompute` |
| `tests/test_kos_ledger_archive.py` | M，58 增 1 删 | 同上；V-ARC-6 追加四个子例，未改其他用例的预期 |
| `docs/assignments/KOS-WORKSPACE-001.md` | M，12 增 0 删 | W5 History 只追加。未改 `current_phase`、`updated_at`、rows、archive |
| `docs/evidence/KOS-WORKSPACE-001-R5-implementation.md` | M，14 增 0 删 | 只追加。整文件现为 10485 B，sha256 `4f4297b7f9aacb46804edb3ae8ed0ac765ec245e7a69bee158a9cfd69a178c0e`，与 History 的「追加后整文件」记法一致（cA 条记的也是当时整文件 7860 B） |
| `docs/reviews/KOS-WORKSPACE-001-R1-disposition.md` | M，40 增 0 删 | 只追加「§6 追加 20」 |
| `docs/reviews/KOS-WORKSPACE-001-R1-review-index.md` | M，18 增 0 删 | 只追加。Architecture blob `6115db66638b391450c3da67aa55287ee7a964e9` 与索引一致 |
| `docs/reviews/R5-S1R-architecture.md` | A | 22223 B，sha256 同上 |
| `docs/reviews/R5-S1R-quality.md` | A | 23203 B，sha256 `c156272cd0ed9eb3f8df4b8e6f9d0d3ba185e8b1d53eb1183742732e14caf439`，blob `7213f4483c852a007fd628160b009b48b45a8490`。只核字节，不当复审输入 |
| `docs/evidence/KOS-WORKSPACE-001-R5/s1r-*.txt` 与三份 `s1r-fix-tests-*.log` | A | 非 md。History 所写字节与 sha256 均相符。三份日志均为 `Ran 377 tests`、`OK (skipped=2)`。新文件中无 kos-record 围栏行 |

`git diff --exit-code` 对 `docs/design/kos-workspace-001-phase-R5.md`、`tests/fixtures/kos_plan_r5_allowlist.json`、`CHANGELOG.md`、`.github` 退出码 0。阶段文档仍为 57905 B，sha256 `3b69a71b5c671eaa4062f1c99f65f78251946730702d9147dcc911012ddb9b7a`。

## 活动信封

```
cd /Users/doubleshy0n/Dev/kw001/r5-s1-clone
PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3.10 -B scripts/kos_ledger_check.py KOS-WORKSPACE-001 --records-root docs --size
```

退出码 0。`size.envelope_bytes` 为 15292。`tool_result.diagnostics` 为空。

```
cd /Users/doubleshy0n/Dev/kw001/r5-s1-clone
PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3.10 -B scripts/kos_ledger_check.py KOS-WORKSPACE-001 \
  --records-root docs \
  --consistency \
  --archive-base 717d06eb40416abd714e2a26f68cf6f0834718c8 \
  --default-branch 717d06eb40416abd714e2a26f68cf6f0834718c8 \
  --git-dir /Users/doubleshy0n/Dev/kw001/r5-s1-clone \
  --accept-proposed
```

退出码 0。诊断恰为 3 条 KOS3418 `proposed_version_non_authoritative`（ledger、environment-reservation、planning）。归档诊断 0 条。`non_authoritative` 为 true。符合第 3.4 节 (3) 在 cW 之前、基线尚无 archive 时的通过定义。

RES-23 在活动信封中仍为 `live`。`pr_ref` 仍是 number 32、head `117f9f487934cfecf98c9cab1bfedd4c0b2f37d9`、merge `717d06eb40416abd714e2a26f68cf6f0834718c8`。`archive` 仍只有第 1 批。未删除。

## RES-23（J-4，cW 之前）

只读 GET 原文在 `/tmp/kw001-s1rr-arch/gh/`（`pr32.include`、`branch.include`、`rules.include`、`repo.include`、`ls-remote.txt`）。未写入仓库。

- PR #32：HTTP 200，`merged: true`，`head.sha` `117f9f487934cfecf98c9cab1bfedd4c0b2f37d9`，`merge_commit_sha` `717d06eb40416abd714e2a26f68cf6f0834718c8`，`state` closed。
- 分支 `kos-workspace-001/r2-s10-closeout`：HTTP 200，sha 同上，`protected: false`。`git ls-remote github refs/heads/kos-workspace-001/r2-s10-closeout` 为同一 sha。分支仍在。
- rules：HTTP 403，message 与 `RULESET_UNAVAILABLE_MESSAGE` 逐字相同。
- 仓库：HTTP 200，`private: true`，`owner.type` User，`default_branch` main。

注入观测（`/tmp/kw001-s1rr-arch/res23-live-observations.json`）后：

```
cd /Users/doubleshy0n/Dev/kw001/r5-s1-clone
PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3.10 -B scripts/kos_ledger_check.py KOS-WORKSPACE-001 \
  --records-root docs \
  --branch-delete-check RES-23 --accept-proposed \
  --observations /tmp/kw001-s1rr-arch/res23-live-observations.json
```

退出码 2。谓词 1、2、3、5、6 为 `pass`；谓词 4 为 `unknown` / `merge_authorization_unresolved`。谓词 4 的 `observed`：`merged: true`，`observed_head_sha` 与 `observed_merge_commit` 等于行值，`pull_status` 200，`number` / `head_sha` / `merge_commit` / `merge_authorization_ref` 等于行值。谓词 3：`protected: false`，`rules_status` 403，`n1_item3` passed。`tool_result.diagnostics` 恰为 KOS3415（`$.predicates[4]`，RES-23）加 3 条 KOS3418。receipt `exit_code` 2，`executed: false`。与阶段文档第 4.2 节在 cW 之前的形态一致。未执行删除。

## 非声明

- 不合并，不开始 cW，不删除 RES-23。
- 不宣称 merge 条件 (2)、§7.4 第 9 项、第 11 项或条件 (8) 已满足。
- 不把本结论写成 required-independent 已经满足。
- 不要求、不补发 `@codex review`。
