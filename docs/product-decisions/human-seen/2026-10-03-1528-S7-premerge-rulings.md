# KOS-WORKSPACE-001 R2 S7 合并前四项裁定（供 Human 逐字确认）

**背景：** S7 PR #27（head `4cac176871402f1e4bc0aa389bce91362cbc0773`）CI 全绿，RES-17 已按 T1 删除（14:59:58，before `9f9f56e` 核对一致）并写回。S3 findings 处置中有几项写的是“在 S7 一并处置时”裁定，`docs/project-adaptation.md` 在 D-7 下也有歧义，所以合并前需要你裁定下列四项。

**确认方式：** 回复中逐字写出“确认 S7 合并前裁定 `<本文件名>`，sha256 `<完整 sha256>`”，并写明按默认或你修改后的原文。确认时间以聊天时间戳为准，记为 +08:00。

## 裁定项
- **(a) KOS3527 `remote_head_unverifiable` 死表项：** 默认在 S7 登记表中按现值登记为死表项，并注明；由 FIX-2（FIX-1 处置 G-3 载体）改为 exit 2 或删除。
- **(b) 谓词 3 响应体的最终存储格式：** 默认在 S7 合同中写明现状，即存的是规范化 JSON 文本；FIX-2 在 schema 允许时另加原始响应体的 sha256。
- **(c) `--registration` 少报根因：** FIX-1 的 `--full-tree` 已修复。默认确认关闭。
- **(d) `docs/project-adaptation.md` 的 D-7 最小澄清（L40 把合同标识 `kos.release-evidence` 当作命名空间示例）：** 默认不在 S7 PR 内修改，另行处理，并在 S7 History 中记为待处理项。

## 确认后执行
1. 把你的原话和 `--assignment-diff` 的人工核对结果记入 S7 History，推送并等 CI 全绿。
2. open 为 0 后 squash-merge #27（`--match-head-commit <新 head>`，不带 `--delete-branch`），保留 S7 分支（RES-18），由 S8 按 T1 删除。合并后停在 S8 之前。
3. 两项禁令持续有效：不对任何真实路径运行 `kos_cleanup --apply`；不做任何真实 lease 或 adapter 操作。
4. 期限：S7 合并前仍以 T3 2026-10-04 12:55:49 +08:00 为准（F-6 兜底 08:55:49）；RES-17 写回须在 2026-10-04 14:59:59 +08:00 前进入 main（T2）。
