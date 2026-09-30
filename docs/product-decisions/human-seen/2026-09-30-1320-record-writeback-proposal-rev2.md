记录写回方案 Rev 2（一个纯记录 docs PR，绿了 squash-merge；取代 sha256 3bcef9f2818b0cdfad2f04b93c498ddebe668ed72d3a887419ecc8a1dc221452 的第 6 项）：
1. 把两份 R1 收尾核对报告按原字节存进 `docs/reviews/`。
2. 在 Assignment History 补记 PR #16：squash `d68d1d6da54c25878b719431c0b487104769337a`、CI run、GitGuardian。
3. RES-6 和 RES-7 写回为 released，附上删除时间和 404 证据，并做一次 reconcile。必须在 2026-10-01 11:15（UTC+8）前完成。
4. 确认新 AUTH `AUTH-KOS-WORKSPACE-001-PLAN-2` 的 `expires_at` 为 2026-10-31T23:59:59+08:00。
5. 以后引用 human-seen 原文一律写完整 sha256。
6. 本 PR 的 head 分支预登记为 RES-8（live）。合并时保留该分支（不删除），由下一个记录 PR（S0b）删除并写回 released；分支在就是 live，台账始终真实。
不改任何已绑定哈希的文件，不签发 AUTH，不批准 R2 phase doc。
