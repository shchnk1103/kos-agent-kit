R1 收尾方案（一个 docs PR，绿了 squash-merge）：
1. 两份核对报告按原字节存进 `docs/reviews/`，同时把你 09:52 看到的"方案 1–7"原文（sha256 `166966b0…a416`）和这份方案的原文一并入库，补上 digest。
2. 接受 `PD-KOS-WORKSPACE-001-APPROACH-2` 和 `PD-KOS-WORKSPACE-001-PLAN-REV3`，按 A-1 到 A-5 写：`decision_source` 改成你的逐字确认；APPROACH-2 对旧 Capability 表的引用按 blob `684914eb…` 固定；`parent_refs` 写入被取代的两个 ID；PLAN-REV3 以后若被取代，HD-5 随之重新评估。
3. 你逐字确认三条规则：HD2-5 的结论用词对应关系、HD2-2 的"merge 授权必须写明删不删分支，没写就不删"、HD2-7 的"按建议式确认要引用 digest"；并认定 round 1 和 round 2 共四份报告都满足独立审阅。
4. 授权方式选 Architecture 倾向的做法：现有 `AUTH-KOS-WORKSPACE-001-PLAN` 标为 superseded，签发一份新的 `plan_only` AUTH（`supersedes_ref` 指回旧的），只覆盖 R2 phase doc 的起草，不含实现、merge 或删分支。
5. 补记 PR #15 的 squash `3d8b1b8` 和 CI run，修正 RES-6 触发条件与 RES-2 创建时间两处记录。
6. 删除分支：授权删除 RES-6（PR #15 的分支）和本 PR 自己的 head 分支，合并后删除并在台账记为已释放。
7. 在 Assignment History 记录 R1 收尾。
合并后请两位 reviewer 做链接、diff 和哈希核对。R2 phase doc 的正文另行起草，批准和 R2 的实现 AUTH 仍需你单独确认。
