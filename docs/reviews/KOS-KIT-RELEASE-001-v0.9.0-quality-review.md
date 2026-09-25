# KOS-KIT-RELEASE-001 — v0.9.0 独立 Quality Review

## 结论

**Pass（P0=0，P1=0，P2=0）。** 本 receipt 是针对 v0.9.0 精确候选的全新独立 Quality review。候选 tree、13-file raw payload digest、版本/发行事实、三项 P2 文档修订、optional adopter boundary 与 evidence pointers 均通过本次复核；未发现阻塞质量 finding。

本 review 不读取或依赖 Architecture reviewer 的结论。判断基于指定 Git tree/blob、Release Assignment、Product Decision、候选文档、独立命令结果和独立事实核对。

## Reviewer identity and exact input

| 项目 | 值 |
|---|---|
| Reviewer runtime | `/root/kos_v090_quality_review` |
| Review role | 全新独立 Quality reviewer；不是 Executor、Architecture reviewer、evidence author 或 P2 remediation reviewer |
| Repository | `/private/tmp/kos-agent-kit-kos-ops-publish-001` |
| Baseline commit | `cab8f076ca88867f7f73d4bd7a6d7c5f0f5eb7c8` |
| Candidate Git tree | `b84cfd76d7ca7cd0064da1de528c01135fe57566` |
| Candidate tree type | `tree` |
| Baseline type | `commit` |
| 13-file payload SHA-256 | `2c7663ed1b150863206e0617f90ea493a68a092ac3c8e69669681bf3c023088c` |
| Exact archive used for checks | `/private/tmp/kos-v090-quality.1hedZN` |
| Reviewed at | `2026-09-24T23:31:09+0800` |

我没有把 `HEAD`、index 或共享 worktree 当作 candidate。candidate tree 与 baseline 先通过 Git object type/identity 检查；任何身份或 digest mismatch 都会停止本 review，本次未发生 mismatch。

## Independent payload recomputation

以下路径按记录的 13-file 顺序，从 `git cat-file blob b84cfd76d7ca7cd0064da1de528c01135fe57566:<path>` 读取原始字节，无分隔拼接后执行 `shasum -a 256`：

1. `README.md`
2. `CHANGELOG.md`
3. `VERSION`
4. `docs/adoption-guide.md`
5. `docs/assignments/KOS-RELEASE-EVIDENCE-PORTABILITY-001.md`
6. `docs/assignments/KOS-RELEASE-EVIDENCE-PORTABILITY-002.md`
7. `docs/product-decisions/KOS-RELEASE-EVIDENCE-PORTABILITY-002-adoption.md`
8. `ops/release-evidence.md`
9. `schemas/release-evidence-v1.schema.json`
10. `scripts/validate_release_evidence.py`
11. `templates/docs/RELEASE_EVIDENCE_PROFILE.md`
12. `tests/fixtures/release_evidence_cases.json`
13. `tests/test_release_evidence.py`

13 个路径均存在于指定 tree；独立重算结果为 `2c7663ed1b150863206e0617f90ea493a68a092ac3c8e69669681bf3c023088c`，与输入摘要完全匹配。

## Required quality gates

所有命令均在精确 tree 的归档目录运行；py_compile 的缓存目录位于归档目录之外。

| 检查 | 结果 |
|---|---|
| `PYTHONDONTWRITEBYTECODE=1 bash tests/run.sh` | 通过；`Ran 72 tests`，`OK`，exit 0 |
| `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p test_release_evidence.py -v` | 通过；`Ran 20 tests`，`OK`，exit 0 |
| `python3 -m json.tool schemas/release-evidence-v1.schema.json` | 通过 |
| `python3 -m json.tool tests/fixtures/release_evidence_cases.json` | 通过 |
| `PYTHONPYCACHEPREFIX=/private/tmp/kos-v090-quality-pycache python3 -m py_compile scripts/validate_release_evidence.py` | 通过，exit 0 |
| candidate 全部 Markdown 相对链接 | 通过；95 个 checked，0 个 missing，0 个越出仓库根目录 |
| `git diff --check cab8f076ca88867f7f73d4bd7a6d7c5f0f5eb7c8 b84cfd76d7ca7cd0064da1de528c01135fe57566` | 通过，exit 0 |

## Document and boundary review

### Version, changelog, Product Decision and Release Assignment

- `VERSION` 精确为 `0.9.0`。
- `CHANGELOG.md` 顶部为 `## 0.9.0 — Optional release evidence and review-scope hygiene`，记录 optional `kos.release-evidence` v1.0、compatible minor 影响和不自动迁移边界；没有遗留 `Unreleased` 候选占位。
- `docs/product-decisions/KOS-KIT-RELEASE-001-v0.9.0.md` 的授权版本、`VERSION` 内容和 candidate digest 均与输入一致，并把 PR/merge/tag/Release 的完成状态保留为待 GitHub 核验事实。
- `docs/assignments/KOS-KIT-RELEASE-001.md` 的 baseline、13-file digest、v0.9.0 rationale、local/hosted/release gate 和 stop conditions 与 Product Decision 一致；它仍将 PR、merge、tag、GitHub Release 和 hosted checks 标为待完成。

### Three P2 document changes

- `P2-ARCH-001`：`KOS-RELEASE-EVIDENCE-PORTABILITY-001` 明确为 historical design slice；successor Assignment、Kit-side Product Decision、parent-only `Not started` review status 与 adopter non-claim 分开记录。
- `P2-ARCH-002`：README 与 adoption guide 仅提供 `ops/release-evidence.md` 的导航和采用入口，并把合同正文指定为字段、状态与判定规则的唯一来源；未复制 evaluator 语义或 Gate 权威。
- `P2-ARCH-003`：README 将 `schemas/` 说明为 Project Profile 与独立 optional schema，链接 `release-evidence-v1.schema.json`，并明确不接入既有 KOS record schema 或 validator。

三项修订与 `ops/release-evidence.md`、successor Assignment 和 Kit-side Product Decision 的 optional/no-authority 边界一致；未发现新事实矛盾或断链。

### Adopter boundary and evidence pointers

- `kos.release-evidence` 被明确为 Kit-side optional contract；adopter 必须在自己的 Upgrade Review 中 pin/决定是否采用，仅对采用后的新工作生效。
- candidate 明确不自动修改 adopter、不迁移 Active Assignment、不重算历史 evidence，也不改变既有 Product/Quality/Release 结论；不改变 KOS 2.0 core、既有 record schema、validator 或 `required` enforcement。
- `docs/evidence/KOS-KIT-RELEASE-PREP-001-p2-remediation.md` 明确标为 v0.9.0 授权前的 historical snapshot，旧 candidate tree/digest 与新 Release Assignment 分离；其 Architecture/Quality receipt links 均存在，且没有把旧 receipt 当成当前 v0.9.0 结论。
- Kit-side adoption decision 正确链接 implementation evidence 与独立 v0.9.0 Release Decision，并明确自身不创建 tag/Release、不替代 adopter Upgrade Review。当前 v0.9.0 candidate 的精确 identity/digest 由本 receipt 和对应独立 review lanes 重新绑定。

## Findings and review boundary

未发现 P0、P1 或 P2 finding。

本结论只表示 `b84cfd76d7ca7cd0064da1de528c01135fe57566` / `2c7663ed1b150863206e0617f90ea493a68a092ac3c8e69669681bf3c023088c` 的独立 Quality 复核通过。它不表示 Architecture review、Product acceptance、adopter Upgrade Review、hosted CI、PR review、merge readiness、tag、GitHub Release 或任何外部发布动作已完成或获本 receipt 授权。候选 payload、baseline、tree、digest、文档事实或 review input 变化后，本 receipt 失效，必须重新绑定并复核。

本 reviewer 只在共享 worktree 写入本 receipt；未修改 candidate tree 内容，未执行 commit、push、PR、merge、tag、Release 或任何外部写入。
