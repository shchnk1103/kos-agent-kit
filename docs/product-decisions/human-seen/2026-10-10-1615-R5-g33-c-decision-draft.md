# G33-C Decision 草案：PD-KOS-WORKSPACE-001-R5-G33-C

**性质：** 草案。确认本文件之前，不删除任何文件，不开分支。本文件的 sha256 不写进本文件。

**基线：** `main` `12edd409587c051db723daec501e10fc7956208e`。

## 1. 默认：明确不做

evidence-hold 的归档、校验、删除不在 R5 实施。它和 envelope 级 `archive` 不是同一机制。删除 evidence-hold 原件不在任何预授权里。

确认第 1–3 节按默认，就是 PLAN:97 的明确延后：不新增流程，不删除任何 evidence-hold 原件，不改 `scripts/kos_cleanup.py`。两项禁令保持。

备选是另写实施范围。本文件不提供该备选。

## 2. 记录事件

确认并完成两条只读 lane 之后，另有一句执行授权，才开记录分支 `kos-workspace-001/s33-c-1-defer`。该分支只把本文件原字节放入 `docs/product-decisions/human-seen/`，并在 Assignment History 记下「明确不做」。不改工具。

不使用 `r5-` 前缀，不把该前缀登记成有界类别，不新增分支删除 AUTH。登记一个新行，`state` `live`。第一个推送提交不写 `pr_ref`。PR 打开后只补 `number`。合并后保持 `live`，不带 `--delete-branch`。V-ARC-12 已知项加上这个新行。

## 3. 审阅

按 D33-7，执行前先做两条只读 lane。确认本文件不等于执行授权，也不等于可以删除原件。

## 4. 确认原话

确认 G33-C Decision 草案 `2026-10-10-1615-R5-g33-c-decision-draft.md`，sha256 `<本文件完整 sha256>`，第 1–3 节按默认
