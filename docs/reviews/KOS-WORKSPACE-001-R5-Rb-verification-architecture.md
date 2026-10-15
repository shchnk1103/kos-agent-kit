# KOS-WORKSPACE-001 R5 R-b 类 exit review — Architecture

只读。本报告写在 `/tmp/kw001-r5rb-arch/review.md`，不在 git 里，也还没有落在 `main` 上。

## 0. 身份与范围

- 本 lane 是本次 R-b 类 exit review 的 Architecture lane。它不是固定审阅人，与另一条 lane 共用这台 Mac 和同一 GitHub 账号。不记为 required-independent。没有读取另一条 lane 的报告，也没有读取 `/tmp/kw001-r5rb-qual/`。
- Human 2026-10-15「授权收尾审查」只授权这次只读 exit review。它不是关闭授权，不是删除 RES-25 的授权，也不是把本报告写入仓库的执行授权。
- 本报告不建议关闭 Assignment，不建议删除 RES-25，不建议解除两项禁令。
- 只读命令：在 `/Users/doubleshy0n/Dev/kw001/r5-s1-clone` 上 `git ls-remote`、`git show`、`git diff`、`git grep`、`git rev-parse`、`git cat-file`，以及 `gh pr view` / `gh api` 只读。没有 checkout、commit、push、PR、评论或删分支。本地 `main` 仍是 `7b1ee91e4351d5d904646ca20b124056ba3f1606`，本报告不用它做基线。

## 1. 冻结输入

2026-10-15 读取时，`github`（`https://github.com/shchnk1103/kos-agent-kit.git`）的 `refs/heads/main` 是 `29e77fb7544f6b458b3488ae2cc2c92b38ac1569`。`main` 没有再前进。

| 项 | 读到的值 |
|---|---|
| 对象 | squash commit `29e77fb7544f6b458b3488ae2cc2c92b38ac1569` |
| 父提交 | `81c9789adfb0c24228c935f6e52aaa7e1e031f3a` |
| 树 | `98426471ca7bde4a02c0980a09816690dfececde`，等于 `6b6fea7c8a734eebdeaf4d9e9b461e26c9e09eb9` 的树 |
| 作者 / 提交者 | DoubleShy0N；GitHub squash |
| 时间 | `2026-10-15T20:52:14+08:00` |
| 标题 | `KOS-WORKSPACE-001: record the explicit rejection (#46)` |
| PR | [#46](https://github.com/shchnk1103/kos-agent-kit/pull/46)，`MERGED`，`mergedAt` `2026-10-15T12:52:15Z`，head `kos-workspace-001/s33-reject-1-record` |

相对父提交只改三处：`docs/assignments/KOS-WORKSPACE-001.md`、新增 `docs/product-decisions/human-seen/2026-10-15-2040-R5-reject-decision-draft.md`、`tests/test_kos_ledger_archive.py`（V-ARC-12 已知项加上 RES-37）。

## 2. PLAN:97（计划 R5 Exit）

计划 `docs/design/kos-workspace-001-plan.md` 的 R5 Exit 仍是：每项收紧都有独立 accepted Decision，且已实施或明确拒绝；`required` 只能由 adopter 自己的 Upgrade Assignment 启用。阶段文档第 3.3 节是这些收紧项的分组。分组 Decision 是已确认并落库的 human-seen 草案加 History，不是带 `status: accepted` 的 schema Decision 记录。本 lane 按该仓库既有的第 3.3 节落库方式核对，不把缺 schema `status` 单独判成未接受。

没有发现仍未实施、也未被明确拒绝的收紧项。逐项如下。

| 组 | 阶段文档第 3.3 节 | 判定 | 依据（均在冻结 `main` 上） |
|---|---|---|---|
| G33-G | [APR] 第 6 项：WR 第七节措辞、S10-Q-01、R2S7-05、CHANGELOG archive 条目 | 已实施 | History `2026-10-10 16:03`。确认句 sha256 `e417be77305f4295943ebd70b317911acda86ca96138e36e0037411ad0247013`。执行句「批准并授权继续」。squash `12edd409587c051db723daec501e10fc7956208e` 相对 `70efc284` 改了 `ops/workspace-resources.md`、`ops/planning-lifecycle.md`、`CHANGELOG.md`、`scripts/kos_workspace.py`、`scripts/kos_ledger_check.py`、`tests/test_portable_ops_contracts.py`。`CHANGELOG.md` blob `3b44d13a4f2ddd8b7e6e68f4c6d3cf38188c7c98` 从该 squash 保持到本次冻结 tip，并含 ledger archive 条目。WR 第 2.2a 节区分信封级 `archive` 与行级 `archive_ref`。 |
| G33-B | [APR] 第 7 项：R2S9-05 | 已实施 | History `2026-10-10 16:47`。`scripts/kos_ledger_check.py` 在整键 `pr_ref` 缺失时发 `pr_ref_awaiting_number`（KOS3125，exit 0）。`scripts/kos_workspace.py` 登记 KOS3125。测试在 `tests/test_kos_ledger_check.py`。 |
| G33-E | [APR] 第 4 项：R2F2-01 | 已实施 | History `2026-10-10 17:08`。`scripts/kos_plan_check.py` 对 KOS2114、KOS2111 发既有 `record_unreadable`。测试 docstring 标明 G33-E。 |
| G33-J | R5Ra5-Q-351（L-5） | 已实施 | History `2026-10-10 17:26`。同一 fast path 对 KOS2112、KOS2113、KOS2115、KOS2116 发 `record_unreadable`。与 E 的码集合不相交。测试 docstring 标明 G33-J。 |
| G33-F 已落地测试 | [APR] 第 5 项中已做的测试 | 已实施 | History `2026-10-10 19:20`：只加测试。五个测试函数与 `test_v_arc_11_boundary` 仍在。`tests/test_kos_plan_check.py`、`tests/test_kos_ledger_check.py`、`tests/test_kos_workspace_schemas.py` 的 blob 与 G33-F squash `7b1ee91` 相同。拒绝提交没有改这三个文件。 |
| G33-F 停下的 L3、QK14、W3 / A5 | 同组未做子项 | 明确拒绝 | 拒绝 Decision 第 1 节与 History `2026-10-15 20:48` 点名这三项不再实施。G33-F 当时的 History 已写明 L3 停止、QK14 与 W3 / A5 不追加。W3 / A5 的既有 `test_v_arc_11_boundary` 未被改、未被删。 |
| G33-I | 是否修改 [ARD] A-3 | 明确拒绝 | 第 3.3 节 Decision 第 2 节 D33-2 默认「明确拒绝修改 A-3」。落库原文 6492 B，sha256 `f11370ce1d9002eeddc734c63b1ad83b32c850fee059663824bf364dca7e4ebf`。History `2026-10-10 15:25` 写「G33-I 拒绝修改 A-3」。RES-2..7 仍无 `pr_ref`，仍在 `rows`。 |
| G33-C | [APR] 第 8 项：evidence-hold 归档、校验、删除 | 明确拒绝 | 2026-10-15 18:33 的旧条目仍是「明确延后 / 明确不做」，未被改写。新的拒绝 Decision 与 20:48 History 把该项改为不再实施。`scripts/kos_cleanup.py` blob 在拒绝提交前后都是 `8342da695f1f1f23a636966d96f696b26ee147fb`。`evidence_hold_original` 仍在，原件删除路径没有被放开。 |
| G33-D | [APR] 第 3、9 项：Profile、binding kind、schema minor、validator advisory、可选 PR/CI，以及双读弃用路径 | 明确拒绝 | 19:05 旧条目仍写「明确延后」和「也不写成已关闭或已拒绝」。20:48 新 History 点名这些项与双读弃用路径不再实施。冻结 tip 上没有 `"mode": "required"`。`required` 没有被本 Assignment 打开。 |
| G33-A | [APR] 第 2 项：R2F1-01 / 02 / 03 | 明确拒绝 | 早先两条 lane 的 Fail 仍留在 B 组 History 里，没有被改写成拒绝。拒绝 Decision 写明 Fail 只说明当时不能实施，本文件才是明确拒绝。没有对应的实现 diff。 |
| G33-H，随后的 D-7 | [APR] 第 10 项 | 先延后，后已实施 | 19:25 History 仍是「明确延后」，并写明那次确认不是 D-7。其后 D-7 Decision 2384 B，sha256 `761657c984e46df8bdb3cfe2a41eb1e637f5efc94a689cbbc79150e0a4bb16b6`，确认句同时有「D-7」和「PR2-2」。History `2026-10-15 20:12`。相对 `b74942cd42a11858a711f66786ed81bf4c94c51a`，`README.md` 无差异；`docs/project-adaptation.md` 只改第 40 行括号，现文是更窄的那句：`kos.release-evidence` 是合同标识，不是 extension 命名空间，也不是上一分句所说的合同命名空间的例子。 |

明确延后本身不算拒绝。覆盖 C、D、A 与 F 的 L3、QK14、W3 / A5 的，是 2026-10-15 已经在该 `main` 上的拒绝记录，不是旧延后条目。

## 3. 阶段文档第 7.2 节 R5 整体

阶段文档 blob 仍是 `d031beda37b3ccec80598e5e338dfb6099c44a89`。第 7.2 节前两项：

1. 第 3.3 节各组或完成、或由 Human 明示延后。上表各组或已实施，或已被 2026-10-15 的明确拒绝覆盖。H 的延后原文还在，D-7 已另外实施。此项在冻结 `main` 上成立。
2. PLAN:97。上表没有未决收紧项。`required` 仍未由本 Assignment 启用。此项在冻结 `main` 上成立。

第 3 项是 R-b 类 exit review。本次报告就是该项的 Architecture 一半。在本报告进入 git 之前，不得写成第 3 项已经存在于 `main`。冻结树上的 `docs/reviews/` 只有 R5 R-a、Rev 2–6 与 S1 R / RR，以及 R2 的 Rb 核验。没有本份 R5 R-b exit review。

## 4. Lifecycle、RES-25、禁令、旧 History

- envelope `lifecycle` 仍是 `active`。拒绝提交只改了 `current_phase` 文案，没有把 lifecycle 改成 `closed`。
- RES-25 仍 `live`，locator `origin:kos-workspace-001/r5-rec-1-archive-effect`。`pr_ref` 为 `{"number": 34, "head_sha": null, "merge_commit": null, "merge_authorization_ref": null}`。三个 null 键还在。
- RES-37 是拒绝记录行，`live`，只有 `number` 46，另外三键为 null。`rows` 共 22 行，archive 仍 1 批。
- 两项禁令仍在。AUTH-R5 exclusions 仍含 `cleanup_task_resources`、`real_environment_operation`、`host_or_environment_action`。PD-R5 的 Material non-claims 仍写不解除真实路径 `kos_cleanup --apply`，也不解除真实 lease / adapter。拒绝 History 再次写明本次拒绝不解除这两项。
- 2026-10-15 18:33、19:05、19:25 与 Close 缺口 19:50 的旧条目仍写「明确延后」或「现在不关闭、不删除」。拒绝 diff 是追加，没有替换这些旧句。C、D、H 的 human-seen 原文 sha256 仍分别是 `c6459e18…`、`a7e821a2…`、`cd0a279f…`。

## 5. 拒绝记录没有改冻结路径，也没有删已落地内容

相对父提交 `81c9789`，拒绝 squash 没有改 `scripts/`、`schemas/`、`.github/`、`README.md`、`docs/project-adaptation.md`、`docs/design/`、`core/`、`docs/evidence/`。`docs/evidence` 在该区间的 diff 为空。G33-F 三个测试文件 blob 与 `7b1ee91` 相同。V-ARC-12 只把已知 live 余项从 RES-1、RES-25..RES-36 扩到加上 RES-37，没有删除已落地测试。

## 6. 本 lane 不做的事

- 不重跑 `tests/run.sh`，也不把旧 hosted run 写成这次 exit review 的新验证。
- 不把本报告写成已落库，不把第 7.2 节第 3 项写成 `main` 上已有。
- 不关闭 Assignment，不删除 RES-25，不解除禁令，不改任何仓库文件。

## 7. 条件

- 本报告尚未落库。它现在只在 `/tmp/kw001-r5rb-arch/review.md`。
- 关闭 Assignment，以及删除 RES-25，仍各要另一次原话。本次「授权收尾审查」两者都不是。

Pass with conditions
