# KOS-WORKSPACE-001 R1 修订验证记录

- **Assignment:** [`KOS-WORKSPACE-001`](../assignments/KOS-WORKSPACE-001.md)
- **证据等级:** `Executor-recorded`（Grok Bot，box `grok-bot-vm-405893368`）；不是 Quality-reverified，不构成任何 Gate 证据
- **对象:** 分支 `docs/kos-workspace-001-r1-revision`（起点 `main` `27ab55225c1026f79602a1e059219702871e79ee`）的工作树，提交前运行
- **运行时间:** 2026-09-30 09:35 Asia/Shanghai 前后；`KOS_AS_OF=2026-09-30T09:35:00+08:00`
- **环境:** Python 3.13.5（box 默认）；另用 Python 3.12.14 在工作树副本上复跑 `tests/run.sh`（对应 hosted runner 可能的 Python 版本）
- **目的:** 满足 Q-15（仓库内记录命令、`KOS_AS_OF`、输出摘要与证据等级），沿用 Quality R1 报告 §3 的 scratch-root 方法

## 结果

| # | 命令 | 结果 |
|---|---|---|
| 1 | `bash tests/run.sh` | exit 0；`PASS  H-01 structure, cross-binding, digest, state invariants and optional-absence fixtures`；`Ran 72 tests`，`OK` |
| 2 | 同上，Python 3.12.14，在修订后工作树的副本上运行 | exit 0；H-01 PASS；72 tests OK（用于确认 hosted runner 可能的 Python 版本兼容；修订不改代码与测试） |
| 3 | `git diff --check` | 无输出，exit 0 |
| 4 | scratch-root 基线：复制 `templates/` 到临时目录，`KOS_AS_OF=… bash scripts/validate-kos.sh <scratch>` | exit 1；仅模板固有项：H-01 占位 `ValueError: run table Run ID must be resolved non-empty text`（`FAIL  H-01 JSON structure is invalid`）与 `WARNING KOS2006 .kos/project.json` |
| 5 | scratch-root 加入记录：Assignment → `docs/assignments/`；全部 `docs/product-decisions/KOS-WORKSPACE-001-*.md`（5 份 Decision）→ `docs/decisions/`（模板 profile 的 `record_roots` 不含 `docs/product-decisions`）；`docs/authorizations/KOS-WORKSPACE-001-plan-only.md` → `docs/authorizations/`；`python3 scripts/kos_validate.py <scratch> --as-of 2026-09-30T09:35:00+08:00 --format json` | `structural_result: pass`；diagnostics 恰为 1 条 `KOS2006`（warning，模板 profile）。**无** KOS2219、KOS2402、KOS2437 |
| 6 | 同 5，`bash scripts/validate-kos.sh <scratch>` | exit 1；输出与基线 4 相同（仅模板固有项） |
| 7 | 负向对照：同 5，但把 AUTH 的 `issuer_role` 改为 `"Product Lead"` | 出现 `WARNING KOS2437 docs/assignments/KOS-WORKSPACE-001.md`，证明 AUTH 与 Assignment 确被扫描、`issuer_role` 约定生效 |
| 8 | Assignment envelope 大小 | 6633 bytes（模板上限 65536，无 KOS2113 风险） |
| 9 | 本 PR 修改的 Markdown 相对链接扫描 | 无断链 |

对照 `main` `27ab552`（修订前）的同法第 5 步：diagnostics 为 `KOS2006` 与 `KOS2402 … 引用不存在: AUTH-KOS-WORKSPACE-001-PLAN`；
KOS2402 已由 HD-8 签发的 AUTH 消除。Quality R1 报告在 `1d66d99` 上观察到的 KOS2219 来自当时 envelope 中的 reviewer
`UNKNOWN`，已于 PR #11 替换。

## 被绑定文件摘要（提交前计算）

| 文件 | git blob | sha256 |
|---|---|---|
| `docs/design/kos-workspace-001-plan-rev1.md`（plan Rev 1 原字节） | `514bfad9c95e4efb1c688f2659ea0751de46502b` | `4e138a6d0a8f2c7f6e66b382adf1f977aab06e5e900211d979c64ad4608e8118` |
| `docs/design/kos-workspace-001-plan.md`（plan Rev 3） | `c3fbf1ca8048afe6a8dbe133630bcf2240bb4418` | `b5082eadb93800652cea3937e6b0c7afd4184772bce6656878706a4543829b24` |
| `docs/design/kos-workspace-001-resource-ledger-lease-planning.md`（design Rev 3） | `3e66799b54d8572ac0d2917abfbaf95e97f67065` | `921deb99e2020d14c838ab5fe86381d3f7c6acdbc6695c1d0a36004fed37f0b5` |
| `docs/reviews/KOS-WORKSPACE-001-R1-architecture-review.md`（未修改） | — | `cbecae1e1967bcd6beb7b60fb9d2e4c18f831ccdd6f044ceca429e25297e7daf` |
| `docs/reviews/KOS-WORKSPACE-001-R1-quality-review.md`（未修改） | — | `0de03ac7961f507bbff445a2a3cf21b0082293398e767a3d7ba9d4afb478ab32` |

## Hosted CI

HD-10 新增的 `.github/workflows/tests.yml` 在本 PR 上首次运行；其结果与 GitGuardian Security Checks 的结果记录在 PR
上，不在本文件内（本文件写于 push 之前）。

## 非声明

- 结构校验不表示 Product、Architecture、Quality、Gate、合并或发布已获批准；
- Kit 根不是 adopter 根，`bash scripts/validate-kos.sh .` 按设计 exit 1，不作为判据（plan Rev 3 R1 Verification）。

## 更正与补记（2026-09-30 追加；R2-Q-09、R2-Q-05）

- **运行时间更正：** 上文“运行时间：2026-09-30 09:35 Asia/Shanghai 前后”不准确。本记录所在提交
  `386b4bbec62e4a3d68ac92985f870baf769e0021` 的 author / committer 时间均为 `2026-09-30T09:33:10+08:00`，上表各项在该提交
  之前运行，确切时刻未记录。`KOS_AS_OF=2026-09-30T09:35:00+08:00` 是选定的固定值，不是运行时刻（Quality round 2 以同值
  及 `09:50:00+08:00` 复现结果一致）。
- **Hosted CI 结果（`gh api` 只读核对，时间为 Asia/Shanghai）：**

| run id | event | head_sha | 结论 | 时间 |
|---|---|---|---|---|
| 36655724344 | pull_request（PR #14） | `386b4bbec62e4a3d68ac92985f870baf769e0021` | success | 创建 09:33:59，check `tests` 09:34:03–09:34:40 |
| 36655805916 | push（`main`） | `5dba7c3d43fc19016e1bd39eb861d5404fc68da8` | success | 创建 09:35:01，check `tests` 09:35:04–09:35:38 |

  PR head 上另有 `GitGuardian Security Checks` success（09:33:59）。PR #14 于 09:34:59 merge，在两个 check 都成功之后。
- 本更正不改变上表任何结果；原文未改。
