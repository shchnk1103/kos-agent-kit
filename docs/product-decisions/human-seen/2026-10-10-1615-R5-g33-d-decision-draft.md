# G33-D Decision 草案：PD-KOS-WORKSPACE-001-R5-G33-D

**性质：** 草案。确认本文件之前，不改 schema，不开分支。本文件的 sha256 不写进本文件。

**基线：** `main` `12edd409587c051db723daec501e10fc7956208e`。

## 1. 默认：明确延后

Profile 新字段、`op` / `environment_lease` binding kind、schema minor、validator advisory、可选 PR/CI 检查，都不在 R5 实施。

不改 `schemas/kos-record-v1.schema.json`，不改 `scripts/kos_validate.py` 与 `scripts/validate-kos.sh` 的默认行为，不把检查设为 `required`。不改 `core/`、`VERSION`、`.github/`、阶段文档、allowlist、BDA-R5、AUTH-R5。

确认第 1–3 节按默认，就是 PLAN:97 的明确延后。备选是逐项点名 schema 与既有测试后再写实施 Decision。本文件不提供该备选。

## 2. 记录事件

确认并完成两条只读 lane 之后，另有一句执行授权，才开记录分支 `kos-workspace-001/s33-d-1-defer`。该分支只落库本文件并写入 History。不改工具，不改 schema。

不使用 `r5-` 前缀，不把该前缀登记成有界类别，不新增分支删除 AUTH。登记一个新行，`state` `live`。第一个推送提交不写 `pr_ref`。PR 打开后只补 `number`。合并后保持 `live`，不带 `--delete-branch`。V-ARC-12 已知项加上这个新行。

## 3. 审阅

按 D33-7，执行前先做两条只读 lane。确认本文件不等于执行授权。

## 4. 确认原话

确认 G33-D Decision 草案 `2026-10-10-1615-R5-g33-d-decision-draft.md`，sha256 `<本文件完整 sha256>`，第 1–3 节按默认
