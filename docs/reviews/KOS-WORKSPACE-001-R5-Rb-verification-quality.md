# KOS-WORKSPACE-001 R5 R-b 类 exit review：Quality

日期：2026-10-15。只读。本报告写在 `/tmp/kw001-r5rb-qual/review.md`，尚未进入 git，也还没有落在 `main`。

本 lane 是本次 R-b 类 exit review 的 Quality 报告。它不是固定 Quality agent，与另一条 lane 共用这台 Mac 和 GitHub 账号 `shchnk1103`。两条 lane 未见对方报告。本报告不把这次审阅记为 required-independent。Human 2026-10-15「授权收尾审查」只授权这次只读 exit review。它不是关闭授权，也不是把本报告写入仓库的执行授权。

未改仓库文件，未开分支，未 push，未调用会写仓库的 git 命令。未读取 `/tmp/kw001-r5rb-arch/`。未建议关闭 Assignment，未建议删除 RES-25，未建议解除两项禁令。

## 1. 冻结输入

只读核对克隆 `/Users/doubleshy0n/Dev/kw001/r5-s1-clone`，远程名 `github`，仓库 `shchnk1103/kos-agent-kit`。

- `git ls-remote github refs/heads/main` 与本地 `github/main` 都是 `29e77fb7544f6b458b3488ae2cc2c92b38ac1569`。
- 该提交是 PR #46 的 squash。`gh pr view 46`：`MERGED`，`mergedAt` `2026-10-15T12:52:15Z`，`mergeCommit.oid` 同上，标题 `KOS-WORKSPACE-001: record the explicit rejection`。
- 父提交 `81c9789adfb0c24228c935f6e52aaa7e1e031f3a`。
- 树 `98426471ca7bde4a02c0980a09816690dfececde`，等于 `6b6fea7c8a734eebdeaf4d9e9b461e26c9e09eb9^{tree}`。
- 作者 `DoubleShy0N <761962425@qq.com>`，committer `GitHub <noreply@github.com>`。
- 本地 `main` 是 `7b1ee91e4351d5d904646ca20b124056ba3f1606`，比 `github/main` 落后 6 个提交。审阅不以本地 `main` 为基线。
- 当前检出分支是 `kos-workspace-001/s33-reject-1-record`，HEAD `6b6fea7`。`git diff --name-status github/main HEAD` 为空，工作树与 `github/main` 同树，且 `git status --porcelain` 为空。
- 远端 `refs/heads/kos-workspace-001/s33-reject-1-record` 仍是 `6b6fea7`。远端 `refs/heads/kos-workspace-001/r5-rec-1-archive-effect` 仍是 `8cbdbb1197a7dc11b41da41f1d5e0cf82a680b89`。本次未删除任何分支。

拒绝记录进入 `main` 的提交范围：

- `81c9789` → `ec3e88432b6cfae0229a55443ff54006025d3782`：Assignment History、拒绝草案原字节、`tests/test_kos_ledger_archive.py` 的 V-ARC-12 已知项。测试 diff 只把已知 live 余项从 RES-1 与 RES-25..36 扩成 RES-1 与 RES-25..37，并把 closeout 计数从十三条改成十四条。
- `ec3e884` → `6b6fea7`：只给 RES-37 增加 `pr_ref.number` 46，三个其余键为 null。

## 2. 可检验项

### 2.1 lifecycle

`docs/assignments/KOS-WORKSPACE-001.md` 的 envelope `lifecycle` 是 `active`。`current_phase` 写明明确拒绝已记录，Assignment 仍 active，RES-1 与 RES-25..37 仍 live，两项禁令仍在。最新 History（2026-10-15 20:48）再次写明本提交不改 `lifecycle`，也不是关闭。

### 2.2 RES-25

envelope 中 RES-25：`state` `live`，`kind` `branch`，`release_trigger` `pr_merge`，locator `origin:kos-workspace-001/r5-rec-1-archive-effect`。`pr_ref.number` 是 34。`head_sha`、`merge_commit`、`merge_authorization_ref` 都是 null。

`r5-` 行仍是两行：RES-24 `released`，RES-25 `live`。没有第三行。最新 History 写明不补这三个 null，不删除 RES-25，不扩展 `AUTH-KOS-WORKSPACE-001-R5-BRANCH-DELETE`。

### 2.3 明确拒绝草案

`github/main` 上的 `docs/product-decisions/human-seen/2026-10-15-2040-R5-reject-decision-draft.md`：

- 2234 字节。
- sha256 `9097bcf2b396b1fb9fbf28b4f2b14b287790e134450c051b3634aa90fe75e58d`。
- blob `a3b50fcfc7290d71da25f1b5821cb9e1a11d06f1`。
- 文件内基线仍是 `81c9789adfb0c24228c935f6e52aaa7e1e031f3a`，sha256 没有写回该文件。

第 1 节点名并明确拒绝、不再实施：

- G33-C：evidence-hold 的归档、校验、删除。
- G33-D：Profile 新字段、`op` / `environment_lease` binding kind、schema minor、validator advisory、可选 PR/CI 检查，以及双读弃用路径。
- G33-A：R2F1-01、R2F1-02、R2F1-03。文件写明两条 lane 的 Fail 只说明当时不能实施，本文件才是明确拒绝。
- G33-F 停下的三个子项：L3、QK14、W3 / A5。

同一文件写明：这是一次新决定，不是把旧「明确延后」改写成拒绝；不改工具、`core/`、schema、`.github/`、`README.md`、`docs/project-adaptation.md`、阶段文档；不删除 evidence-hold 原件；不把检查设为 `required`；两项禁令不解除；本文件不是关闭，也不是删除 RES-25；R-b 另一次授权。

最新 History 复述了同一范围，并写明本次不是 R-b，也不是 PLAN:97 或阶段文档第 7.2 节的整阶段 Exit。该句写在拒绝记录进入 `main` 的当时，不与本次 review 矛盾。本次报告才是 R-b 本身，而且本报告还没有落库。

### 2.4 旧 History 的「明确延后」

最新一条之前，History 仍保留原词，没有被改写成拒绝：

- 2026-10-15 18:33，G33-C 标题仍是「明确延后」。该条没有「明确拒绝」。
- 2026-10-15 19:05，G33-D 标题仍是「明确延后」。文中「明确拒绝」只出现在「这不是明确拒绝」。
- 2026-10-15 19:25，G33-H 标题仍是「明确延后」。文中「明确拒绝」只出现在「这不是明确拒绝」。
- 2026-10-15 19:50，Close 缺口条目仍写 G33-C、G33-D、G33-H 是明确延后，不是明确拒绝，并且写明不得把当时的 G33-A Fail 写成明确拒绝。

最新一条自己也保留「明确延后」二字，用来说明旧条目不改写。G33-H 在最新一条仍是延后，不在本次拒绝范围内。

### 2.5 D-7

`docs/project-adaptation.md` 第 40 行是：

`` `kos.` 前缀保留给 Kit 可选合同。`kos.release-evidence` 是合同标识，不是 extension 命名空间，也不是上一分句所说的合同命名空间的例子。项目命名空间不得 ``

该句把 `kos.release-evidence` 写成合同标识，并明确它不是上一分句所说的合同命名空间的例子。该片段在文件内恰好一次。第 39 行仍说 extensions 只能承载项目命名空间或 Kit 可选合同命名空间。第 41 行仍是「使用 `kos.` 前缀。」

`README.md` 相对 `b74942cd42a11858a711f66786ed81bf4c94c51a` 无差异。两边都是 5220 字节，sha256 `c6b55a97d34ef4ed0853fc0387dcd566c794c2187d2621d9b0faa85d307944cb`。

D-7 草案也在 `main`：`docs/product-decisions/human-seen/2026-10-15-2005-R5-d7-decision-draft.md`，2384 字节，sha256 `761657c984e46df8bdb3cfe2a41eb1e637f5efc94a689cbbc79150e0a4bb16b6`。这是已落地的更窄替换，不是本次拒绝对象。

### 2.6 G33-F 已落地测试

以下函数仍在 `github/main`：

- `tests/test_kos_plan_check.py:1157` `test_fix2_rejected_transitions_and_record_id_reason`
- `tests/test_kos_ledger_check.py:622` `test_pulls_key_does_not_overwrite_repository_raw_sha`
- `tests/test_kos_ledger_check.py:1414` `test_branch_rewrites_unreadable_merge_base_reports`
- `tests/test_kos_workspace_schemas.py:610` `test_suffixed_open_line_is_not_a_kos_record_fence`
- `tests/test_kos_plan_check.py:1180` `test_resolve_allowlist_ref_returns_false_for_an_unresolvable_id`
- `tests/test_kos_ledger_archive.py:798` `test_v_arc_11_boundary`

拒绝 diff 没有删除或改写这六个测试的函数体。`test_v_arc_11_boundary` 的函数体未出现在该 diff 中。被改的是同文件里 `test_v_arc_12_known_remainder` 的已知余项列表。最新 History 明确不撤销上述测试。

### 2.7 两项禁令

最新 History 写明两项禁令保持，并且本次拒绝不解除它们：真实路径 `kos_cleanup --apply`，以及真实 lease / adapter。拒绝草案第 1 节有同一句。阶段文档第 1 节非范围仍把解除这两项禁令排除在外。本次没有看到解除禁令的 Decision 或工具改动。

### 2.8 计划第 97 行与阶段文档第 7.2 节

计划 `docs/design/kos-workspace-001-plan.md` 第 97 行的 R5 Exit 仍是：每项收紧都有独立 accepted Decision，且已实施或明确拒绝。阶段文档第 7.2 节的 R5 整体仍是：第 3.3 节各组或完成、或由 Human 明示延后；再加上 PLAN:97；再加上 R-b 类 exit review。阶段文档没有被这次拒绝改写。

第 3.3 节的分组以已落库的 `docs/product-decisions/human-seen/2026-10-10-1518-R5-section-33-decision-draft.md` 为准。拒绝记录进入 `main` 之后，各组状态如下。

| 组 | 内容 | 拒绝记录进入 main 之后 |
|---|---|---|
| G33-A | R2F1-01 / 02 / 03 | 未实施。明确拒绝草案与最新 History 点名拒绝。旧 Close 缺口条目仍写当时是 Fail，该旧句未被改写 |
| G33-B | R2S9-05，首提交待编号 | 已实施。History 2026-10-10 16:47 |
| G33-C | evidence-hold 归档、校验、删除 | 未实施。新决定明确拒绝。旧 History 仍写明确延后 |
| G33-D | Profile、binding kind、schema minor、validator advisory、可选 PR/CI，以及双读弃用路径 | 未实施。新决定明确拒绝。旧 History 仍写明确延后，并仍写「这不是明确拒绝」 |
| G33-E | R2F2-01 fast path | 已实施。History 2026-10-10 17:08 |
| G33-F | 第 5 项测试 | 已落地的测试仍在。L3、QK14、W3 / A5 未实施，并由新决定明确拒绝。阶段文档原把 W3 / A5 并入 S1 的 V-ARC-11；G33-F 执行时停止追加或改动 `test_v_arc_11_boundary`，该函数仍在 |
| G33-G | WR 措辞、S10-Q-01、R2S7-05、CHANGELOG | 已实施。History 2026-10-10 16:03。不在本次拒绝范围 |
| G33-H | D-7 | 第 10 项已由 2026-10-15 20:12 的更窄替换实施。旧 G33-H 条目仍是明确延后，最新拒绝条目仍说 G33-H 是延后。这是旧记录保留，不是未处置的收紧项 |
| G33-I | 是否修改 A-3 | 已明确拒绝修改 A-3。History 2026-10-10 15:25。RES-2..7 仍是 `released`，没有 `pr_ref` |
| G33-J | R5Ra5-Q-351 | 已实施。History 2026-10-10 17:26 |

因此，在拒绝记录进入 `main` 之后，第 3.3 节各项收紧要么已经实施，要么已经有明确拒绝。没有发现「仍未实施且没有明确拒绝」的项，也没有发现台账与 Decision 互相矛盾。

PLAN:97 的实施或明确拒绝这一半，到拒绝记录进入 `main` 时已经齐。阶段文档第 7.2 节的 R5 整体还要 R-b。R-b 就是本次审阅。本报告仍在 `/tmp`，所以不能把 R-b 说成已经在 `main` 上，也不能把整阶段 Exit 说成已经落库。

### 2.9 只读 ledger check

仓库没有 `.kos/project.json`。第一次 `--consistency` 未给 `--records-root`，脚本 exit 64：`no --records-root given and no Profile record_roots found`。这是调用参数不完整，不是台账失败。

补上 `--records-root docs` 后，在同树工作区执行：

`PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/kos_ledger_check.py KOS-WORKSPACE-001 --consistency --project-root . --records-root docs --git-dir . --default-branch github/main --accept-proposed`

结果 exit 0。诊断恰为 3 条 `KOS3418` / `proposed_version_non_authoritative`，没有别的码。

同参数的 `--size` exit 0，没有诊断。envelope 26081 字节，预算 49152，硬上限 65536。

两次输出只写到 `/tmp/kw001-r5rb-qual/`。没有为了让检查变绿而改文件。没有生成仓库内 `__pycache__` 或 `.pyc`。

## 3. 未验证

- 未重跑 hosted tests，也未本地重跑 `tests/run.sh`。本次只核对函数仍在，并只读调用 ledger check。
- 未读取另一条 lane 的报告，因此不对那条 lane 的结论作对照。
- 未把本报告写入仓库，也未做 HD2-7 落库确认。

## 4. 条件

本裁决的条件只有这两件，而且都不是改代码：

1. 本报告还在 `/tmp/kw001-r5rb-qual/review.md`，尚未落库，也尚未进入 `main`。
2. 关闭 Assignment 和删除 RES-25 仍要另一次原话。本次「授权收尾审查」不含这两件事。

这两条条件不扩大成改代码、解除禁令、补 RES-25 的三个 null，或删除远端分支。

Pass with conditions
