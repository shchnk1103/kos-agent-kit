# 明确拒绝 Decision 草案：PD-KOS-WORKSPACE-001-R5-REJECT

**性质：** 草案。确认本文件之前，不关闭 Assignment，不删除任何分支，不改工具。本文件的 sha256 不写进本文件。

**基线：** `main` `81c9789adfb0c24228c935f6e52aaa7e1e031f3a`。

## 1. 默认：明确拒绝，不再实施

下面这些项在 R5 明确拒绝，不再实施：

- G33-C：evidence-hold 的归档、校验、删除。
- G33-D：Profile 新字段、`op` / `environment_lease` binding kind、schema minor、validator advisory、可选 PR/CI 检查，以及双读弃用路径。
- G33-A：R2F1-01、R2F1-02、R2F1-03。两条 lane 的 Fail 只说明现有文本不能实施，本文件才是明确拒绝。
- G33-F 停下的三个子项：L3、QK14、W3 / A5。

G33-C 与 G33-D 先前的记录是明确延后。本文件把它们改为明确拒绝。这不是把延后两个字改写成拒绝，而是一次新的决定。

不改 `scripts/kos_cleanup.py`、`scripts/kos_validate.py`、`scripts/validate-kos.sh`、`core/`、schema、`.github/`、`README.md`、`docs/project-adaptation.md`、阶段文档。不删除任何 evidence-hold 原件。不把检查设为 `required`。

两项禁令保持。本文件不解除真实路径 `kos_cleanup --apply`，也不解除真实 lease / adapter。

本文件不是关闭 Assignment，也不是删除 RES-25。R-b 类 exit review 另一次授权。

## 2. 记录事件

确认并完成两条只读 lane 之后，另有一句执行授权，才开记录分支 `kos-workspace-001/s33-reject-1-record`。该分支只落库本文件并写入 History。不改工具，不改 `lifecycle`。

不使用 `r5-` 前缀，不把该前缀登记成有界类别，不新增分支删除 AUTH。登记一个新行，`state` `live`。第一个推送提交不写 `pr_ref`。PR 打开后只补 `number`。合并后保持 `live`，不带 `--delete-branch`。V-ARC-12 已知项加上这个新行。

## 3. 审阅

按 D33-7，执行前先做两条只读 lane。确认本文件不等于执行授权，也不等于关闭或删除。

## 4. 确认原话

确认明确拒绝 Decision 草案 `2026-10-15-2040-R5-reject-decision-draft.md`，sha256 `<本文件完整 sha256>`，第 1–3 节按默认
