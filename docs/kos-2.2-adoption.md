# KOS 2.2 渐进采用指南

## 目标

在不重写现有 KOS 2.0/2.1 项目事实的前提下，引入机器可检查记录。采用过程不能改变现有 Gate、角色或发布状态。

## 采用步骤

1. 建立项目自己的 KOS Upgrade Assignment。
2. 复制 `.kos/project.json` 模板，填写项目、record roots、claim 和 environment registry。
3. 若保留 legacy YAML，设置 `legacy_yaml_policy: ignored`；此时 v2 validator
   不读取、不比较也不合并 YAML。若必须避免双文件，使用 `absent`。
4. 以 `record_envelopes.mode: advisory` 运行 validator。
5. 把现有缺陷分为修复、带 owner/reason/expiry 的 legacy exemption，或明确不适用。
6. 先迁移一个完整 workflow：Authorization → Assignment → Evidence/Review → Gate → closure Decision。
7. 独立复核字段 Owner、权限边界、同记录 mirror 和 validator 只读性。
8. 由项目 Product/Architecture 权威决定是否改为 `required`。

## 确定性运行

```bash
KOS_AS_OF=2026-08-25T12:00:00+08:00 \
  bash path/to/kos-agent-kit/scripts/validate-kos.sh /path/to/project
```

同一输入和同一 `KOS_AS_OF` 必须产生稳定排序的诊断。CI 应把 evaluation time 记录进 artifact。

## Mirror 规范化

- Lifecycle：去除 Markdown `*`/反引号、trim、压缩空白、ASCII 小写，并把空格/连字符转为下划线。
- Status：使用与 Lifecycle 相同的规范化规则，并与非 Assignment record 的 Envelope `status` 精确对应。
- Current Phase：去除 Markdown `*`/反引号、trim 并压缩空白；文本必须与 Envelope 相同。
- 同记录 mirror 永远强制；跨文档 mirror 只能作为可选 advisory。

## JSON Schema 与 executable subset

Schema 文件定义便携合同；当前标准库 validator 执行的范围以 KOS 2.2 ops 文档和测试 parity 为准。项目不能仅因 JSON Schema 含有某关键字，就声称当前 validator 已执行该语义。

## 停止条件

- 需要猜测 authority、claim 或 environment；
- 发现现有 Markdown 与 Envelope 冲突；
- validator 尝试写入项目；
- required 模式需要无期限 exemption；
- 迁移会改变 Product/Quality/Release 结论。
