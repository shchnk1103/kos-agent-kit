# Agent 执行与指令卫生（可选）

本包由项目在 Upgrade Review 中显式采用，适用于采用后新建的 Assignment。它解释已授权工作的
执行方法，不修改冻结 `core/`、Assignment 必填项、生命周期、Gate 或 schema。既有 Active
Assignment 保持原基线；迁移遵循 [编排合同](agent-orchestration.md) 的 checkpoint 规则。

## 指令与事实

- 项目事实、已完成验收与既有决定以 owner source 和可验证证据为准。会话摘要不能证明它们。
- 当前用户目标、纠正、约束和已明确授权在任务内持续有效；用户插话是对当前任务的补充，除非
  明确取消或替换目标。不得因上下文压缩、换角色或技能加载而重复索取相同授权。
- 这些执行指令不能覆盖宿主的更高优先级约束。当前有权用户改变决定时，记录来源、范围、
  生效边界和受影响的 Assignment。若涉及冻结合同，完成必要的 amendment/revalidation 后
  才执行依赖动作；用户意图不伪造旧 Gate 通过，也不转移未授予的角色权威。
- 技能、模板和示例不能扩展用户请求。请求 commit 不授权 push，push 不授权 merge，merge
  不授权 Release。显式授权的动作无需因模板的默认确认句再次询问。

## B-01 — 简洁批准说明（可选）

只有确实需要 Human decision 时，批准请求才应简短说明：精确 action、受限 target/scope、
即时外部或不可逆影响、适用 Assignment/Decision，以及明确 exclusions。它只是对 A-01
已解析授权边界的说明，不创建 Gate、不替代权威记录、不泄露敏感数据，也不重复仍有效授权。

## 分阶段执行与停止

Assignment 所有必填责任必须明确命名或有审阅理由的 Not Applicable，`UNKNOWN` 仍阻止 Ready / Active。
本包不允许 Executor 自行补 assignee、把未知改成 N/A、拆分任务来规避 Gate 或降低 Entry Criteria。

由 Assignment Authority 在进入 Ready 前写清阶段依赖：

| 阶段 | 已授权动作与输出 | Entry / 依赖 owner / 解除证据 | 停止边界 |
|---|---|---|---|
| 机器准备 | 有界调查、实现、适用自动验证 | 完整 Assignment、冻结输入、可用工作区 | 必需输入或权限缺失 |
| 人工或独立验证 | 具体设备轮次或独立复审 | 命名操作者/reviewer 与要求的证据 | 不能用模拟、角色改名替代 |
| 发布 | 明确的 commit / push / merge / Release | 相应授权及项目全部必需 Gate | 未授权动作之前 |

这张表是可选示意，项目按实际任务填写，不要求每个任务都有三阶段。未来阶段的依赖可以尚未
满足，但不得是当前阶段的必需输入，也不能让现有 Assignment 的全局 Entry Criteria 失效。
已有 Assignment 若全局要求该输入，仍停止该任务；需 Authority 明确调整阶段或另行授权有界准备。
边界清楚的只读问题按内核例外继续，不为回答问题虚构 formal Assignment。

遇到阻塞，先安全保存已完成工作；继续其他**独立且已授权、Entry 已满足**的工作。
提出问题时提供具体待决结果、阻塞动作、来源文件和条款；区分规则明文与 agent 自己的解释。
没有新信息不重复请求、不重复登录、不无界重试。安全/权限拒绝仍按宿主要求处理。

## 渐进读取与文档卫生

- 默认入口保留短的项目硬约束和任务路由；选择一个最接近的 Reading Map，足以回答或行动后停止扩读。
- Active Work 只保留当前 Ready / Active 的短链接与状态；历史通过 Assignment 目录查找。
- ADR、领域合同、证据、执行技能按任务加载。索引不复制历史 review、PR 与细粒度状态。
- 审查模型可见的整个指令面：AGENTS、兼容入口、skills 及引用文件、playbooks、bootstrap、
  模板和操作手册。Envelope include 仅决定结构校验范围，不证明外部文档正确，也不免除其治理。
- 过期 snapshot 标明“待复核”，不可继续宣称 current healthy。重要事实通过源码、配置或证据抽查。
- 默认用简洁正文说明结果、证据、限制和下一动作；记录模板的必填字段保留，用户回复不必复制整张模板。

## 委派与连续性

已获授权且上下文独立的调查、审查或不重叠实现可以并行；短小、强依赖或共享状态任务顺序执行。
先明确输入、输出、文件边界和验证责任，不为填满并发槽创建 agent。正式独立复审仍需独立 runtime。
采用 [编排合同](agent-orchestration.md) 的项目继续遵守 lane、writer lease、provider fact sheet、
routing approval 和 fallback；本包不批准任何模型映射，也不绕过不可用 reviewer。

## 验证与复用

从实际变更、阶段与发布意图选择项目要求的检查。测试应验证行为或不变式；不为机械改字新增
镜像测试。合法合同变化可以更新旧测试，不能为获得绿色结果削弱标准。

复用证据必须逐项确认：验证对象/最终内容、基线、依赖、命令及覆盖范围、环境、结果、时间和
失效触发均适用，且项目策略允许复用。新改动、rebase/merge 引入变化、依赖/环境改变、过期、
失败或覆盖不足触发重验证。无法证明相等就重跑。单纯再次说“merge”不使合格证据失效；
显式要求重新运行则照做。必需质量门全部完成后，无新失败、改动或未决疑点就进入交付。

修复已授权范围内的检查失败；范围外失败记录并交接。通过检查不会获得额外发布权限。

## 验证 worktree 归属约定

验证用 detached worktree 使用 `scripts/kos_verify_worktree.py` 创建，默认放在
`~/.kos-verify/<任务id>-<用途>-<随机数>`，不得放在 `/private/tmp`。创建时提供稳定的
会话归属，例如：

```sh
python3 -I scripts/kos_verify_worktree.py create --repo . --task-id TASK-001 --purpose tests --owner session:example
python3 -I scripts/kos_verify_worktree.py list
python3 -I scripts/kos_cleanup.py verify-worktrees --owner session:example --task-id TASK-001
```

创建器写入 `.kos-verify-owner`，记录任务、会话、创建时间和有效期。主线只有一条：
**创建器负责创建，`kos-cleanup verify-worktrees` 按标记回收**。默认 dry-run 只读盘点；
`--apply`（要求同时给出 `--owner` 与 `--task-id`）只删除同时满足以下条件的条目——归属、
任务、有效期全部匹配，且删除前的有界台账成员检查未命中：该检查读取标记仓库的 Profile
记录根（或显式 `--records-root`），把候选真实路径与其中全部 `kos.resource-ledger` 行的
绝对路径 locator 精确比对。命中（`ledger_member`）、记录读不出或无法判定
（`records_unreadable`）一律转人工，绝不自动删除。其余条目（无标记、他人标记、未过期、
标记无效）只列出原因供人工确认，不会被删除。

**Decision（2026-12-12，Human 授权）**：`~/.kos-verify` 是台账外专属命名空间。正常流程中
验证 worktree 不登记为 L-01 资源台账行；因此不必证明"从未出现在任何台账或归档"，只做
上述有界成员检查即可自动回收。若某个台账确实登记了某路径，仍按资源台账合同处理，命中
排除项不得换方式删除；不要通过底层 `remove` 绕过此限制。

已知问题（2026-12-11）：已证实一次并行会话误删另一个会话正在测试的 worktree，
导致大量文件不存在的假失败；其他几次消失没有足够证据确定删除者或原因。

## 回流验证脚本（可选 F01/F04/F05）

采用项目可在交付前运行 Kit 的回流验证脚本，机器检查导航路由、冻结输入和报告断言。
这些脚本是只读工具，不修改项目状态、不替代人工 Gate、不声称已验证不可机器验证的事实。

- **F01 导航检查**：`scripts/kos_navigation_check.py --profile ABS --roots ABS` — 验证
  `nav_profile.json` 的入口、阅读地图和路由在受信根下存在且无环。退出码 0 = 全部 MATCH，
  1 = 至少一项非 MATCH，2 = 错误。
- **F04 输入验证**：`scripts/kos_verify_inputs.py --manifest ABS --roots ABS --repo ABS --revision FULL40`
  — 按 manifest 逐项校验受信根文件的 SHA-256 与 git HEAD。退出码同上。
- **F04 输入冻结**：`scripts/kos_packet_freeze.py` — 以独占临时文件 + 原子硬链接发布冻结输出，
  不覆盖既有文件，失败只清理本次创建的临时文件。
- **F04 跨仓库冻结入口**：`scripts/kos_packet_freeze_repo.py DRAFT OUT --title T --role R
  --tool-repo REPO --repo-root REPO` — 当任务包的基线提交在 kit 仓、而包格式工具随产品仓
  分发时使用：复用 `--tool-repo` 中的权威 `freeze.py`（占位符替换、条款检查、fail-closed
  门禁都不变），只把 `--repo-root <目标仓库>` 显式交给其 `kos-pkg-lint.py` 门禁，并在未指定
  `--repo` 时把基线默认解析到目标仓库。门禁不可跳过：完整参数 `--no-pkg-lint` 及其
  argparse 缩写（如 `--no-pkg-l`）一律拒绝。检查失败同样删除包并非零退出。
- **F05 报告检查**：`scripts/kos_report_check.py --profile ABS --report ABS --roots ABS --repo ABS --revision FULL40`
  — 按断言 profile 检查报告中的字面量、SHA-256、计数和 git HEAD。
- **F05 身份检查**：`scripts/kos_identity_check.py --roots ABS --repo ABS --revision FULL40 --expect-author ABS --expect-committer ABS`
  — 独立校验 git 提交者/作者身份与受信根下的身份文件匹配。

路径安全原语（`scripts/kos_path_safety.py`）共享于以上工具：拒绝符号链接、拒绝 `..` 越界、
仅接受常规文件、写端用 `O_CREAT|O_EXCL|O_NOFOLLOW` + `linkat` 原子发布。不可机器验证的
事实（runtime_identity、independence、human_auth）在输出 JSON 中标记为 `UNKNOWN`。

## 采用验证

采用前运行 [行为场景](../docs/agent-execution-evaluation.md) 的独立只读 tabletop，并核对真实
项目的指令、测试 target 和入口。记录基线、执行者、日期、结果和未验证项。
Tabletop 只验证决策解释，不能证明真实任务耗时、token、测试或 Gate 已通过。
运行效率须用相同任务、环境和模型配置对照测量；无 telemetry 就报告读取字节、重复提问/检查等
可观察代理，不捏造节省比例。模型参数/异步工具能力留在宿主 adapter，不写成项目权限。
