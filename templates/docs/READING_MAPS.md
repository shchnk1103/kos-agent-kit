# Reading Maps

## 零上下文进入

阅读 `AGENTS.md`、Knowledge Index、Active Work，并依据任务选择下列路径。

## 创建或变更正式任务

阅读 Assignment Policy、相关 Product Decision、长期角色边界和该领域 Source of Truth。确认所有必填 Assignment 字段后才能 Ready。

## 实现或修复

阅读当前领域架构、适用 ADR、领域 Playbook、测试与发布规则。根因不清时先走调查路径。

## 第三方二进制、原生插件或预编译模型

若工作会构建、链接、分发、下载或部署预编译 artifact，先阅读项目的
`SUPPLY_CHAIN_ARTIFACT_GATE.md`（若项目采用）和对应领域架构/发布规则；再由 Assignment
确认来源、许可证、构建、运行时激活、回滚和独立验证门。不要把一次链接或下载成功当作
运行时能力或分发批准。

## 真人、真实设备或昂贵环境证据

若正式证据需要真人操作、真实设备或高成本重复步骤，先阅读项目的
`HUMAN_OPERATED_EVIDENCE_RUN.md`、独立冻结的 `HUMAN_OPERATED_EVIDENCE_MANIFEST.md`（若项目采用）
及对应 Assignment。人工开始前必须确认运行清单、命令副作用、停止条件、清理路径与人工轮次预算；
机器前置条件未通过时不得消耗人工轮次。

## 文档或治理

确认知识类型、唯一 Source of Truth、链接影响、生命周期和必要 ADR。索引只路由，不复制。

## 质量或发布

从 Assignment 和项目 Profile 获取当前验证矩阵、环境、人工 Gate 与残余项。历史绿色结果不能代替本次证据；符合项目新鲜度、最终内容、环境和覆盖要求的证据可按项目策略复用。

## 回流验证（可选 F01/F04/F05）

若任务要求交付前机器检查导航路由、冻结输入或报告断言，阅读 `scripts/kos_path_safety.py` 的
路径安全原语（O_NOFOLLOW、linkat 原子发布、仅常规文件），再按工具阅读对应的检查脚本：
`kos_navigation_check.py`（F01 路由/入口）、`kos_verify_inputs.py` + `kos_packet_freeze.py`（F04
输入验证与冻结）、`kos_report_check.py` + `kos_identity_check.py`（F05 报告断言与身份）。
所有工具只读、零写入；不可机器验证的事实标记 `UNKNOWN`，不声称已验证。
