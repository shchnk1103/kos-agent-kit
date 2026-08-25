# KOS Kit 升级治理

## 目的

让采用 Kit 的项目能够发现上游版本、理解影响、作出可追溯的决定，并在适用时完成自身治理文件的升级。发现新版本不等于已经采用新规则。

## 项目必须保存的溯源

项目 Profile 必须包含：上游仓库、采用版本、检查渠道、升级 owner、最近检查时间和通知模式。项目的 `docs/kos/UPGRADE_STATUS.md` 是该项目升级状态的唯一事实来源。

## 发布分级

| 级别 | 含义 | 项目要求 |
|---|---|---|
| `patch` | 修正、澄清或不会改变项目义务的兼容性修复 | Owner 检查并记录采用、延期或不适用 |
| `minor` | 新增可选能力或新增运行卫生义务 | 必须进行 Upgrade Review；需要时更新 Profile、模板和 Playbook |
| `major` | 改变 KOS 内核、权威边界、生命周期或现有项目义务 | 必须建立独立 KOS Upgrade Assignment，并取得所需 Architecture / Product 决定 |
| `security` | 影响治理证据、访问控制或敏感数据边界的紧急修正 | 立即通知升级 owner；仍不得绕过适用的人类 Gate |

## 发现与通知

项目可以手动运行 `scripts/check-kos-update.sh`，或安装模板中的 GitHub Actions 工作流。该工作流只在发现版本不同后创建/复用“Upgrade Review Required” Issue；它不会修改项目文件、更新版本字段或关闭任何 Gate。

若上游 Kit 是私有仓库，目标项目的 GitHub Actions 必须提供最小权限的 `KOS_UPSTREAM_TOKEN` secret，用于读取上游 Release。当前仓库的 `GITHUB_TOKEN` 通常不能读取另一个私有仓库。

## 升级决策

每次检查到版本差异时，升级 owner 必须在升级状态页和升级记录中选择一种：

- `Adopted`：已完成适配、验证及版本更新；
- `Deferred`：明确原因、风险、到期日和下一复核人；
- `Not applicable`：说明该 Release 为何不适用于本项目。

`Deferred` 不是永久忽略。到期日到达或上游再次发布时必须复核。

## KOS 2.2 required 模式

从 legacy Profile 或 `advisory` 迁移到 `required` 是项目治理变化，即使 Kit
Release 仍是 minor。项目必须建立 Upgrade Assignment，清点 legacy exemption，
注册 claim/environment，修复或有期限地豁免现有 record，并由项目自己的
Architecture/Product 权威决定启用。Kit 更新、validator 绿测或模板存在都不能
自动完成该决定。
