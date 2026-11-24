# Knowledge Index

这是导航入口，不记录领域实现事实。

## 开始

- 当前正式工作：[`ACTIVE_WORK.md`](ACTIVE_WORK.md)
- 任务路径：[`READING_MAPS.md`](READING_MAPS.md)
- 任务 Assignment：[`assignments/`](assignments/)
- 长期角色：[`VIRTUAL_ENGINEERING_TEAM.md`](VIRTUAL_ENGINEERING_TEAM.md)
- 文档权威：[`DOCUMENTATION_GOVERNANCE.md`](DOCUMENTATION_GOVERNANCE.md)
- 长期决策：[`adr/`](adr/)
- 技术债：[`TECH_DEBT.md`](TECH_DEBT.md)
- 交接结构：[`HANDOFF.md`](HANDOFF.md)

## 回流验证脚本（可选 F01/F04/F05）

- 导航检查：`scripts/kos_navigation_check.py` — 验证 nav_profile 路由与入口（只读）
- 输入验证：`scripts/kos_verify_inputs.py` — 按 manifest 校验受信根文件 SHA-256（只读）
- 输入冻结：`scripts/kos_packet_freeze.py` — 独占临时文件 + 原子硬链接发布
- 报告检查：`scripts/kos_report_check.py` — 按断言 profile 检查报告内容（只读）
- 身份检查：`scripts/kos_identity_check.py` — 校验 git 提交者/作者身份（只读）
- 路径安全：`scripts/kos_path_safety.py` — 共享 O_NOFOLLOW / linkat 原语

为每个领域添加一个唯一 Source of Truth 链接；不要在这里复制该领域规则。
