# KOS-WORKSPACE-001 R2 phase doc 草案 Quality 审阅（R-a）

- reviewer_ref：Grok Bot agent 'KOS Quality Reviewer'
- 性质：R2 phase doc 批准前的 Quality 审阅（草案 §7.2 R-a）。重点：carry-forward 映射、V 行可测性、S0a 写回、D-3/D-4 AUTH 字段、新问题。
- 被审对象：box `/workspace/kw001/drafts/kos-workspace-001-phase-R2.md`，53217 bytes，419 行，mtime 2026-09-30 11:38:44 Asia/Shanghai。实测 sha256 为 `8dfb66c3134acd19939379e5c8e63f60edd160f8b5532cb95f8552696023ac05`，**与预期一致**。
- 基线：Kit `main` `d68d1d6da54c25878b719431c0b487104769337a`（PR #16 squash）。本次 `git fetch` 后 `origin/main` 仍为 `d68d1d6`，未前移。
- 日期：2026-09-30，约 13:06–13:40 Asia/Shanghai
- 取数方式：box 上已登录的 `gh`（账号 `shchnk1103`），全部为只读操作：`git fetch` 到 `/workspace/kos-ws-001-review/repo`；`gh api` GET（branches、git matching-refs、pulls、repo events，以及 `actions/checkout`、`actions/setup-python` 的 tag ref）。scratch-root validator 在临时目录中运行，已删除。
- 证据等级：
  - Quality 独立复现：草案与参考输入的 sha256（第 30–37 行，8 个值全部一致）；GitHub 分支、事件与 PR 状态；用 `d68d1d6` 的 `scripts/kos_validate.py` 对草案 §8 的 R2 AUTH 形态做 scratch 校验，含 9 组负向对照（§4）。
  - 只读核对：草案全文；设计 Rev 3（D）、plan Rev 3（P）的被引行；本 lane 各轮报告的 carry-forward 项。
- 没能核验：
  - D-1..D-10 的最终选择：尚未决定，凡依赖它们的 V 行只能按条件判定。
  - 草案 §4 中的平台行为（macOS `ps -o lstart=` / `sysctl -n kern.boottime`、`lsof` 在非 root 下的可见范围）：box 上没有 macOS，也没有安装 `lsof`，这些只按文档与常识判断，未实测。
  - Architecture 收尾核对记录（`9e849d79…`）：只核对了 hash，没有读内容。
  - hosted CI 上 Python 3.10 / 3.12 矩阵能否运行：S1 尚未实施。
- 独立性：没有读取 Architecture lane 的报告正文或其工作文件，只对其接收源文件计算了 sha256。本 lane 与 Executor lineage 独立。

行号：DR = 草案行号；D = `docs/design/kos-workspace-001-resource-ledger-lease-planning.md`；P = `docs/design/kos-workspace-001-plan.md`（均为 `d68d1d6` 版本）。

## 结论

**Bounded Pass with conditions**（按 HD2-5 等同于 Pass with conditions）。

草案结构完整。设计 Rev 3 的 22 个 V 行全部保留（DR:217-247），另新增 29 行，每行都指定了执行者、子步骤与测试文件。§8 的 R2 AUTH 形态经 scratch 校验只出现 `KOS2006`，负向对照分别得到 KOS2437、KOS2436、KOS2293、KOS2296 与 KOS2290。carry-forward 映射没有静默丢弃的项。

但有两个 Medium：
- **R2D-Q-01**：`kos-cleanup` 的本地分支守卫新增 `merge_evidence` 路径，放宽了被绑定设计 D:393 的规则。
- **R2D-Q-02**：S0a 写回有 2026-10-01 11:15 +08:00 的期限，但草案没有给它指定 merge 授权与分支处理来源（CO-Q-01 仍 open）。

**条件（批准前处置）：**
- **RC-1**：R2D-Q-01。删除 `merge_evidence` 路径，恢复 D:393 规则（ancestor 或已推送的归档 tag）；或者把它作为设计 substantive 偏离交 Human 与 Architecture 决定，并改用平台可核验的证据。
- **RC-2**：R2D-Q-02。S0a 在期限前取得单独的 Human merge 与分支处理授权。这是 Human 动作，phase doc 本身只需写明 S0a 的授权来源。
- **RC-3**：R2D-Q-03 与 R2D-Q-04。子步骤“文件”列与 V 行测试文件对齐；V-TPL-1 改为 `tests/` 内的测试；“报告”类 V 行写明退出码。
- **RC-4**：R2D-Q-08。R2 AUTH 的 `revalidation_triggers` 加入 plan / 设计 digest 变化。

**Blocker：无。** R2D-Q-02 有时限：若 2026-10-01 11:15 +08:00 前 S0a 未合并，台账将违反 D:121-123 的 24h 规则，届时应作为 R2 Entry（E5）的 Blocker 重新评估。

## 1. carry-forward 映射（任务 1）

| 项 | 草案位置（DR） | 已映射？ | 可验证？ | 缺口 |
|---|---|---|---|---|
| Q-02（V 行执行者；“阻止”= 非零退出码加 token；D:639 补行纳入 Exit） | 179、197、198、117、215-249 | 是 | 部分 | V-TPL-1 的“测试文件”是证据记录，不是 `tests/`（DR:247）；V-F01-1、V-F01-4 只写“报告”，没写退出码（DR:236-237）。见 R2D-Q-04 |
| Q-05 / Q-06 / Q-09（retention、台账行、reservation 的 JSON Schema） | 104、169、180 | 是（S2） | 部分 | 只有 parity test 与 V-L02-4。没有 schema 负向 V 行，例如 keep 缺 owner / review_by、按 kind 与 state 的必填、按 policy 的必填矩阵、禁止 `unknown` / `todo` 字面值（DR:74）。见 R2D-Q-05 |
| Q-08（lease schema、心跳、reclaim） | 149-153、172、233-235 | 是（S2、S6） | 是 | V-L02-6..13 覆盖 mode 兼容、非 owner 续约、PID 复用、TTL 边界、身份不可得。无缺口 |
| Q-10（cleanup 固定下限加入 `tag`） | 199、380 | 是（D-10） | 是（V-L01-24） | 期望 token 数（18 或 19）取决于 D-10（R2D-Q-04） |
| Q-13（docs-only 声明位置） | 200、239 | 是（Profile `kos.planning.docs_only_paths`） | 是（V-F01-6） | 无 |
| Q-12（守卫谓词与 V 行） | 135-148、168、224 | 是 | 部分 | 打开文件与虚拟挂载两项判定仍不完全确定（R2D-Q-06）；新增 squash 路径放宽了设计规则（R2D-Q-01） |
| Q-18（trigger 词汇表） | 181、267-279 | 是（§6.3、S7） | 部分 | “登记表含全部已用 trigger”没有 V 行或测试；V-REG-1 只覆盖 code / token（DR:246）。见 R2D-Q-05 |
| 第 18 项 / R2-Q-03（承载分支规则、写回授权来源） | 184、371、322、325 | 是（D-1、D-2） | 部分 | V-L01-22 的期望取决于 D-1 的选择（DR:230）；D-1 (A) 声称“写回总在 24h 内”，但草案没有可测的时限规则（R2D-Q-07） |
| 18a / R2V-Q-04 残余（先建后登记） | 185、371 规则 (3) | 是 | 部分 | V-L01-21 只测“存在但未登记”。“不在第一个推送提交中登记即为漂移”这条规则没有测试 |
| 18b / R2V-Q-05(a) 残余（`created_at` 来源） | 186 | 是（`created_at_source`） | 部分 | 只写“schema 测试”，没有 V-ID，V 行覆盖测试不会追踪它 |
| 18c / R2V-Q-05(b)（Executor 陈述与平台观察分开） | 187 | 是（`executor_statement`） | 部分 | 同上 |
| 第 20 项（R2 AUTH 字段） | 191、330-365、373-374 | 是（§8、D-3、D-4） | 是 | 草案 §6.2 第 4 行的三个负向对照本 lane 均已复现（§4）。`decision_source` 与 exclusions 只能人工核对（R2D-Q-09） |
| R2-Q-06（KOS2436） | 80、191、353、359 | 是（`supersedes_ref: null`，D-3 (i) consumed） | 是 | scratch 中 PLAN-2 标 consumed 且 R2 AUTH 为 null 时只有 KOS2006；改为指向 PLAN-2 时出现 KOS2436 |
| R2-Q-13（`expires_at`、binding、`independent_review_findings` 定义） | 181、274、345、352、374 | 是 | 是 | trigger 对**已签发**的 AUTH 有什么效果（是否暂停执行）没写，只写了“不得据以签发新授权”（Info，并入 R2D-Q-08） |
| R2-Q-10 / 第 21 项（actions 用 SHA 固定、Python 版本） | 103、194、377 | 是（S1、D-7） | 部分 | 只靠 hosted run 与证据记录，没有断言 workflow 以 40 位 SHA 固定的测试（R2D-Q-05）；tag 解析没有检查 `object.type`（R2D-Q-12） |
| R2-Q-14（HD-5 与 PA3 的双重来源） | —（DR:205 只提到 A-5 措辞） | 不需要 | — | R1 已由 PA3 的 A-5 解决（收尾核对已核实），R2 无残余 |
| R2-Q-08 / 第 23 项（统一 substantive 定义与优先级） | 196 | 是（S7；被绑定正文的改写延后并写明理由） | 部分 | S7 的统一定义没有核对项或 V 行 |
| R2-Q-02 / 第 22 项（HD2-5 写入 plan 正文） | 195、313-315 | 是（本文件复述；plan 正文改写延后并写明理由） | 延后（有理由） | 无（延后理由成立：plan 字节受 PLAN-REV3 绑定） |
| CO-Q-01（RES-6 / RES-7 写回及其授权） | 101、188、383-384、393、404 | 是（S0a、18d） | **否** | S0a 没有 merge 与分支处理的授权来源（R2D-Q-02） |
| CO-Q-02（human-seen 文件的命名时刻） | 203、379 | 是（D-9） | 部分 | 只有规则，没有核对项 |
| CO-Q-03（呈现文本须带被确认规则所在记录的 digest） | 203、287、379 | 是（D-9；E2 要求完整 64 位 digest） | 部分 | E2 只要求 phase doc 的 digest；被确认规则所在记录的 digest 只写在 D-9 中 |
| CO-Q-04（`not-recorded` 词汇） | 189、229、410 | 是（`recorded_state: null`、`drift: unregistered`） | 是（V-L01-21） | 无 |
| CO-Q-05①（`expires_at` 的决定权） | 192、352、374 | 是（D-4：由 Human 在确认中逐字写出） | 是（E2 / E3 可核对） | 无 |
| CO-Q-05②（核对记录的独立性） | 193、382 | 是（§9 开放问题，由 Human 决定） | 不适用（决定项） | 无 |
| 第 16 / 17 / 19 项（C-R2-1..3，Architecture） | 182、183、190 | 是 | 未评估（属 Architecture lane） | — |

**统计：** 共 25 项，其中 1 项（R2-Q-14）在 R1 已解决，不需要映射。其余 24 项**全部已映射**，没有静默丢弃。可验证性：
- 完全可验证：8 项（Q-08、Q-10、Q-13、第 20 项、R2-Q-06、R2-Q-13、CO-Q-04、CO-Q-05①）；
- 部分可验证：12 项；
- 不可验证：1 项（CO-Q-01）；
- 决定项、延后或不属本 lane：3 项。

草案自己的计数（DR:208-211：40 行，36 落地、3 部分延后、1 整体延后）与 DR:167-206 的实际行数一致。

## 2. V 行与覆盖（任务 2）

**执行者：** §6.1 共 51 个 V-ID：设计原有 22 个，新增 29 个。
- 设计原有：V-L01-1..9、V-L02-1..8、V-F01-1..3、V-X-1、V-MIG-1，经 D:616-637 逐一对照，均已保留。
- 新增：V-L01-10..24、V-L02-9..13、V-F01-4..6、V-X-2..5、V-REG-1、V-TPL-1。

执行者都是 R2 交付物（S2–S8 的工具、共享库或模板断言），或现有的 `kos_validate.py`（V-TPL-1）。执行者与设计的“Executor（R2）”列一致，例如 V-L01-7 为 `kos-ledger-check --reconcile`，V-L02-4 为 `--ready`。

**确定性：** 多数 V 行有明确的 token 与退出码（DR:117 的约定为 0 / 1 / 2 / 64），以及具体输入（§4 数值：TTL ∈ [60, 3600]、心跳 ≤ ttl/3、时钟偏差 300 s、envelope 75% 上限）。不确定的有：
- V-F01-1 与 V-F01-4 只写“报告”，没写退出码。
- V-L01-22、V-L01-24、V-F01-6 的期望依赖 D-1、D-10 与 Profile 中的值。
- V-L01-10 与 V-L01-14 对“探针不可用”的归属不一致：DR:139 归 V-L01-10，DR:145 与 DR:224 归 V-L01-14。

以上见 R2D-Q-04。

**测试文件：** 除 V-TPL-1（“证据记录”）外，每行都指定了 `tests/` 中的测试文件。V 行覆盖测试（DR:249）是好的设计，但它没有归属任何子步骤，所用 fixture 文件也未指明。V-X-4 需要改 `tests/test_portable_ops_contracts.py`，V-REG-1 需要改 `tests/test_kos_workspace_schemas.py`，但这两个文件都不在对应子步骤（S8、S7）的“文件”列里。而 DR:96-97 规定“文件列之外的路径出现在 diff 中即停止”。见 R2D-Q-03。

**kos-cleanup 七类边界**（对照 round 1 覆盖矩阵，`0de03ac7…` 报告的“覆盖矩阵”节）：

| 边界 | round 1 | 草案 | 依据（DR） | 残余 |
|---|---|---|---|---|
| 脏 worktree（含 ignored） | 部分 | **覆盖** | 142；V-L01-3 | 无 |
| 未合并分支 / squash | 部分 | **覆盖，但放宽了设计** | 143-144；V-L01-15、V-L01-16；先 fetch；比较后删除；远端永不删除 | `merge_evidence` 路径超出 D:393（R2D-Q-01） |
| symlink 逃逸 / TOCTOU | 部分 | **覆盖** | 141；V-L01-3、V-L01-13；`(st_dev, st_ino)` 复核；`shutil.rmtree.avoids_symlink_attacks`（box 实测 Python 3.13.5 为 `True`） | 小：“已登记 provider 根”由谁登记没写 |
| 24h 内写入 | 部分 | **覆盖** | 140；V-L01-4、V-L01-23；递归 `lstat`，取 max(mtime, ctime)；时钟偏差；豁免条件与 D:244-245 一致；命中后按 D:395 为 `release-failed` | 无 |
| 进程占用 | 部分 | **部分** | 145；V-L01-4、V-L01-14 | 非 root 的 `lsof` 看不到其他用户的进程，也不会报错，“权限不足即拒绝”无法判定；`lsof` 的退出码 1 同时表示“无匹配”与部分错误（R2D-Q-06） |
| 虚拟 / 外部挂载 | 部分 | **部分** | 139；V-L01-10 | 文件系统类型 allowlist 的具体取值没写，测试期望不确定；探针不可用的 V 行归属不一致 |
| 归档校验失败 | 覆盖 | **R2 不执行，以拒绝方式兜底** | 176（R2 不交付归档工具）；V-L01-5（evidence-hold 原件拒绝删除） | D:353-373 的归档—校验—删除流程在 R2 没有执行者，也没写由谁、在哪个阶段实现（R2D-Q-06） |

合计：完全覆盖 4 类（其中 1 类放宽了设计），部分覆盖 2 类，归档 1 类不执行、以拒绝方式兜底。round 1 的六个“部分”中，四个已补全。

## 3. S0a 写回（任务 3）

草案 DR:101 所载内容与本次 GitHub 只读核对的对比：

| S0a 内容 | 实况（Asia/Shanghai） | 一致 |
|---|---|---|
| RES-6 `head_ref_deleted` 11:15:48 | PR #15 issue event `head_ref_deleted` 03:15:48Z；repo DeleteEvent `docs/kos-workspace-001-r1-record-correction` 03:15:48Z（本次已由 events API 返回）；branches API 返回 404 | ✓ |
| RES-7 `head_ref_deleted` 11:15:47 | PR #16 issue event 03:15:47Z；DeleteEvent `docs/kos-workspace-001-r1-closeout` 03:15:47Z；404 | ✓ |
| PR #16 squash `d68d1d6da54c25878b719431c0b487104769337a` | PR #16 `merge_commit_sha` 一致，merged 03:15:45Z | ✓ |
| run `36663508674` / `36663605257` | 前者为 pull_request，head `f06f060`，success；后者为 push main，`d68d1d6`，success（本 lane 收尾核对已核实；run 列表未变） | ✓ |
| 远端其他分支 | `git/matching-refs/heads` 只有 `refs/heads/main` | ✓ |

新增可用的证据：repo events 现在返回了 RES-7 的 CreateEvent，时间 03:04:31Z = **11:04:31 +08:00**，与 Assignment 记录值逐秒一致。S0a 可以把 RES-7 的 `created_at_source` 记为 `platform_event`，并把两条 DeleteEvent 作为 `release_evidence`（R2D-Q-14）。

**期限：** 2026-10-01 11:15 +08:00（D:121-123）。本次审阅时约剩 22 小时。S0a 与 R2 实施相互独立，可以单独合并（DR:383-384）。

**自身 PR 的分支处理与 merge 授权（CO-Q-01）：没有写明。**
- DR:101 没有写授权来源。
- DR:322 说各 PR 分支的删除“按 D-1 / D-2 / D-5”，但这些选择要等批准 Decision（S0b）才会作出，而批准又以 R-a 审阅完成（E4）为前提。
- DR:383-384 只承认“若 R-a 不能在期限前完成，S0a 需单独的 merge 授权”，没有给出授权形态。
- `AUTH-KOS-WORKSPACE-001-PLAN-2` 排除了 `merge` 与 `remote_branch_delete`。

因此 CO-Q-01 仍 open，见 R2D-Q-02。

另外，S0a 的“两份 R1 收尾核对记录按原字节落库”对应的 box 源文件，sha256 与 DR:36-37 一致：`2d9f863c…956f`（27477 B）、`9e849d79…1383`（22226 B）。

## 4. D-3 / D-4 与 R2 AUTH 字段（任务 4）

**逐字段核对（DR:330-365、373-374）：**

| 字段 | 草案 | 判定 |
|---|---|---|
| digest 绑定 | `{"kind": "sha256", "identity": "docs/design/kos-workspace-001-phase-R2.md", "sha256": "<完整 SHA-256>"}`；blob 写在 Decision `scope` 与 `kos.planning.phase_docs` | 符合 D:510；validator 接受 `kind: sha256` 加路径形式的 identity（与 D:287 示例同型）。占位符 `<本文件完整 SHA-256>` 不填会得到 KOS2290（已实测） |
| action | `phase_execution`（D-4） | Assignment `authorization_action` 同步切换后没有 KOS2437；不切换时出现 KOS2437（已实测） |
| exclusions | 13 项，含 `merge`、`tag`、`release`、`remote_branch_delete`、`cleanup_task_resources`、`version_change`、`validator_default_change` 等 | 覆盖 plan 的“Separate authority”（P:71）。validator 不检查 exclusions 的内容：删掉 merge / tag / release 仍只有 KOS2006（已实测），只能人工核对或由 R2 工具核对 |
| `expires_at` | `<Human 指定，D-4>`，建议 `2026-12-31T23:59:59+08:00`，须由 Human 在确认中逐字写出 | 决定权在 Human，CO-Q-05① 已解决。过期出现 KOS2293；早于 `issued_at` 出现 KOS2296（已实测） |
| `supersedes_ref` | `null`；D-3 (i) 把 PLAN-2 标为 `status: consumed` / `consumption_state: consumed` | 与 validator 一致：base 只有 KOS2006；指向 PLAN-2 时出现 KOS2436（R2-Q-06 已解决）。`consumed` 是 authorization 的合法状态（`kos_validate.py:90`） |
| `revalidation_triggers` | `scope_changed`、`authority_revoked`、`baseline_changed`、`phase_doc_digest_changed`、`independent_review_findings` | `independent_review_findings` 已有定义（DR:274，R2-Q-13 已解决）。缺 plan / 设计 digest 类 trigger（R2D-Q-08） |
| `issuer_role` | `Human Product Owner DoubleShy0N acting as Product Lead` | 与 `product_approver` 逐字相等；改为 `"Product Lead"` 时出现 KOS2437（已实测） |
| `decision_source` | `PD-KOS-WORKSPACE-001-PHASE-R2`（accepted，E2） | 指向批准 Decision，不是 proposed Decision。但 validator 不解析它：指向不存在的 ID，或指向 `proposed` Decision，都只有 KOS2006（已实测）。S0b 时 R2 工具（V-F01-5）尚未交付，E3 只能人工核对（R2D-Q-09） |

**scratch 方法：** 解包 `d68d1d6`，按 plan 的 R1 Verification 方法搭 scratch-root（templates + Assignment + 7 份 Decision + AUTH），另加 4 处改动：
1. 一份 accepted 的 `PD-KOS-WORKSPACE-001-PHASE-R2` 示例；
2. 按 §8 构造的 `AUTH-KOS-WORKSPACE-001-R2`（绑定草案实测 sha256，`expires_at` 取建议值）；
3. PLAN-2 按 D-3 (i) 标为 consumed；
4. Assignment 设为 `authorization_action: phase_execution`、`authorization_refs: [R2 AUTH]`、`lifecycle: ready`，并同步 mirror 表。

以 `--as-of 2026-09-30T13:10:00+08:00` 运行，结果如下（exit 均为 0，`structural_result` 均为 pass）：

| 变体 | 诊断 |
|---|---|
| base（按草案） | 只有 `KOS2006` |
| `issuer_role` 改为 `"Product Lead"` | + `KOS2437` |
| `supersedes_ref` 指向 PLAN-2 | + `KOS2436` |
| `--as-of 2027-01-01` | + `KOS2293` |
| `expires_at` 早于 `issued_at` | + `KOS2293`、`KOS2296` |
| binding sha256 为占位符 | + `KOS2290` |
| Assignment action 仍为 `plan_only` | + `KOS2437` |
| `decision_source` 指向不存在的 ID | 只有 KOS2006（validator 静默） |
| 批准 Decision 为 `proposed` | 只有 KOS2006（静默） |
| `artifact_bindings: []` | 只有 KOS2006（静默） |
| 去掉 merge / tag / release exclusion | 只有 KOS2006（静默） |

草案 §6.2 第 4 行的三个负向对照（KOS2437、KOS2436、KOS2293）均已复现。四个静默项与草案 §2 所述缺口（DR:85-86）一致。

## 5. 新发现（R2D-Q-xx）

| ID | 严重度 | 行（DR） | 问题 | 建议 |
|---|---|---|---|---|
| R2D-Q-01 | **Medium** | 143；对照 D:393、D:618 | 本地分支守卫新增第三条放行路径：行内 `merge_evidence{pr_head, merge_commit}` 满足“分支 head == `pr_head` 且 `merge_commit` 是 ancestor”即可删除。被绑定设计 D:393 只允许两种情况（是 `origin/<default>` 的 ancestor，或存在已推送的归档 tag），V-L01-3 也要求“未合并且无归档 tag 的分支”必须 `release-failed`。`merge_evidence` 由台账 writer 自行填写，“`merge_commit` 是 ancestor”并不能证明 `pr_head` 的内容已经并入。这放宽了一条安全规则，却没有列入 §11 的不一致清单，也没有进入 D 决定点。 | 恢复 D:393 规则：squash 情形用已推送的归档 tag，或保留为 `release-failed`。若要保留该路径，须作为设计 substantive 偏离交 Architecture 与 Human 决定，并改用平台可核验的证据，例如经托管 API 取得 PR 的 merged 状态与 head SHA，并验证 `merge_commit` 与 PR head 的 patch 等价。同时补对应的反例 V 行。 |
| R2D-Q-02 | **Medium** | 101、322、383-384、393 | S0a 有硬期限（2026-10-01 11:15 +08:00），但没有写明自身 PR 的 merge 授权与 head 分支处理（HD2-2 要求 merge 授权必须写明）。D-1 / D-2 要到批准 Decision 才作出，时间晚于 S0a；PLAN-2 又排除了 `merge`。按现有写法，S0a 在期限前没有授权来源。CO-Q-01 仍 open。 | 在 phase doc 或单独的记录中写明：S0a 需要 Human 单独授权 merge，并写明是否删除 head 分支（按 D-1 (A)，保留为如实的 `live`）。请 Human 在期限前给出该授权（见“待授权”第 1 项）。 |
| R2D-Q-03 | Low | 96-97、104、109、110、243、246、249 | “文件列之外的路径出现即停止”与 V 行的测试文件互相冲突：V-X-4 要改 `tests/test_portable_ops_contracts.py`，但 S8 的文件列没有它；V-REG-1 的测试在 `tests/test_kos_workspace_schemas.py`（S2 文件），执行在 S7，但 S7 的文件列没有任何测试文件；V 行覆盖测试没有归属子步骤；S1 没有测试文件。照字面执行，S7 与 S8 会触发停止。 | 在各子步骤的“文件”列补上所需的测试与 fixture 路径；V 行覆盖测试放入 S9 或 S2（后续子步骤增量更新 V-ID 清单）。 |
| R2D-Q-04 | Low | 236、237、247、230、232、239、139、145、224 | V 行的确定性与可测性：V-TPL-1 的测试是“证据记录”，与 X1（每一 V 行有测试）及 V 行覆盖测试矛盾；V-F01-1、V-F01-4 只写“报告”，没写退出码或 token；V-L01-22、V-L01-24、V-F01-6 的期望依赖 D-1、D-10 与 Profile 值，被绑定正文中没有期望值；“探针不可用”在 V-L01-10 与 V-L01-14 之间归属不一致。 | V-TPL-1 改为 unittest（在临时目录搭 scratch-root 并调用 validator）；“报告”统一为“退出 1 + token”或“退出 0 + info token”；依赖 D 选择的 V 行，在正文中写出两种选择各自的期望，或要求批准 Decision 写出具体期望值；统一探针 V 行。 |
| R2D-Q-05 | Low | 169、181、186、187、194、196、246 | 部分 carry-forward 只有规则、没有检查：Q-05/06/09 没有 schema 负向 V 行；Q-18 的 trigger 登记没有测试（V-REG-1 只覆盖 code / token）；18a 的“第一个推送提交登记”规则没有测试；18b、18c 只写“schema 测试”，没有 V-ID；第 21 项没有断言 workflow 以 SHA 固定的测试；第 23 项没有核对项。 | 新增 V 行（或把 V-REG-1 扩到 trigger 与 exclusion token）；为 18a–18c、第 21 项分配 V-ID，纳入 V 行覆盖测试。 |
| R2D-Q-06 | Low | 139、145、176；对照 D:353-373 | cleanup 边界尚有两项部分覆盖、一项不执行：进程占用（非 root 的 `lsof` 看不到其他用户进程；退出码 1 有歧义）；虚拟挂载（fstype allowlist 未给出取值）；归档—校验失败（R2 不交付归档工具，D:353-373 没有执行者，也没写移交阶段）。 | 进程守卫规定：只能证明“本用户可见范围内无占用”，并在报告中标出可见范围；无法确认全局时，closeout 应阻止还是降级，须写明。给出 allowlist 的初值。写明归档流程在 R2 由 `kos-cleanup` 拒绝，并指明由哪个阶段或 adopter 实现。 |
| R2D-Q-07 | Low | 371、392；对照 D:121-123、D:220、D:234、D:617 | D-1 (A) 声称“写回总在 24h 内”，但 N 的分支在 N+1 中删除，N+1 何时合并没有上限；PR N 合并后 24h 内的 reconcile（D:220）也要等到 N+1 合并才进入 main。R2 子步骤 PR 若超过 24h，就会违规。另外，“终端承载分支”例外与 D:234 / V-L01-2（`live` 阻止 `closed`）冲突，草案已承认。 | 写成可测规则，例如：N+1 只在合并前 T 内删除 N 的分支；N 合并后 24h 内若 N+1 未合并，须另开 record-only 写回。V-L01-22 覆盖这些时间窗。终端承载行默认走 `transferred`，不设例外。 |
| R2D-Q-08 | Low | 339 | R2 AUTH 的 `revalidation_triggers` 只绑定 phase doc，没有 plan / 设计的 digest 类 trigger（`plan_digest_changed`、`design_digest_changed` 或 `plan_revision_substantive`）。phase doc 依据的是 plan Rev 3 与设计 Rev 3（DR:19-24），PLAN-2 也带有 `plan_revision_substantive`。另外，`independent_review_findings` 对已签发 AUTH 的效果（是否暂停执行）没有写（DR:274）。 | 加入这两个 digest trigger，或在 `artifact_bindings` 中同时绑定 plan 与设计的 sha256（与 PLAN-2 做法一致）。§6.3 为该 trigger 写明对现行 AUTH 的效果。 |
| R2D-Q-09 | Info | 85、285-289 | validator 不检查 `authorization.decision_source` 的存在与状态、`artifact_bindings` 是否为空、exclusions 的内容（§4 实测均静默）。S0b 时 R2 工具（V-F01-2、V-F01-5）尚未交付，E2 / E3 的这些条件只能人工核对。 | 在 E3 中写明这些项为人工核对，并列出核对步骤；或者在 S0b 用一次性只读脚本核对，把输出记入证据。 |
| R2D-Q-10 | Info | 104、105、106、140、232、235 | 子步骤与 V 行对应关系有几处不一致：S2 行列了 V-L02-9，§6.1 写 S6；V-L01-17 的执行者 `--digest` 属于 S3，却放在 S2 测试；S4 行漏了 V-X-5；`clock_skew` token 不在 token 列中。 | 统一 §3 与 §6.1；把全部 token 列入 S7 登记表。 |
| R2D-Q-11 | Info | 125-127、143、186-189、91、362、200 | 草案引入了若干设计 Rev 3 没有的字段或约定：`merge_evidence`、`created_at_source`、`executor_statement`、envelope 的 `archive[]`、`recorded_state: null` / `drift: unregistered`、`kos.planning.authorization_history` / `phase_docs`、Profile 的 `kos.planning.docs_only_paths`、`KOS3xxx` 码段（实测设计中这些词均为 0 次出现）。§11 只列了其中一部分。 | 在 §11 完整列出，由 Architecture R-a 逐项判定 editorial 或 substantive。 |
| R2D-Q-12 | Info | 103 | S1 用 `gh api repos/actions/<action>/git/ref/tags/<tag>` 解析 SHA，但没有检查 `object.type`。annotated tag 返回的是 tag 对象的 SHA，不是 commit SHA。实测当前 `actions/checkout` 的 `v4` 与 `actions/setup-python` 的 `v5` 均为 `commit` 类型（`11d5960a…`、`a26af69b…`），暂无影响。 | 写明：若 `object.type == "tag"`，须再解引用到 commit。 |
| R2D-Q-13 | Info | 26、404、111、302 | 草案本应“不含可变状态”（DR:3），但有几处会过时的现状描述：DR:26“最后两行在 box 上、尚未落库”与 DR:404“main 上 RES-6 / RES-7 仍为 `live`”，在 S0a 先于 S0b 合并后，到绑定时已不成立。另有两处轻微问题：S9 修改的 `README.md` 不在 plan R2 Deliverables 中（P:63）；X6 的“`phase_exit` 触发的行已释放”没有对应的行，条件空洞成立。 | 改写为“截至 `d68d1d6`”的表述；README 一行由批准 Decision 明示，或删除；X6 写明“若有”。 |
| R2D-Q-14 | Info | 101 | S0a 可补充平台证据：RES-7 的 CreateEvent（11:04:31 +08:00）与两条 DeleteEvent（11:15:47、11:15:48）现在已由 events API 返回。 | 写回时 RES-7 的 `created_at_source` 记为 `platform_event`，`release_evidence` 引用 DeleteEvent 与 `head_ref_deleted`；命令形式按 18c 标为 Executor 陈述。 |

计数：Medium 2、Low 6、Info 6。

**范围：** 草案遵守了 plan R2 的 Non-scope：
- 不改 `core/`、schema v1、validator 默认行为与 `VERSION`；
- 不做真实 host 动作；
- 不涉及 adopter。

超出 plan Deliverables 的只有三处：CI 固定、`docs/project-adaptation.md`（二者都已列为 D-7 交 Human 决定）与 `README.md`（R2D-Q-13）。没有发现断链引用或错误的 SHA：DR:23-24 与 DR:30-37 共 10 个 digest、DR:13 的基线、DR:101 的 squash 与 run ID 全部经重算或只读核对一致；抽查的 D / P 行号引用（D:121-123、D:220、D:223、D:234、D:399、D:510、D:568-569、D:639-640、P 的“Phase labels and placement”）均指向正确内容。

## 边界声明

全程只读：`git fetch`、`gh api` GET，以及在 `/workspace/kos-ws-001-review/` 下的临时解包与 scratch 目录（已删除，保留 `repo/`）。没有 commit、push、PR 或评论，没有修改任何 GitHub 内容，也没有修改草案。本 lane 只写了本文件。

## 收尾

### 已授权

- 本次只读 Quality 审阅（R-a）已完成。
- 草案起草由 `AUTH-KOS-WORKSPACE-001-PLAN-2`（plan_only，`active`，有效期至 2026-10-31 23:59:59 +08:00）授权。本审阅只核对，不授权任何事项。

### 待授权（需 Human Product Lead 决定）

1. **有时限，2026-10-01 11:15 +08:00 前：** S0a 记录 PR 的 merge 授权，并写明是否删除其 head 分支（HD2-2；R2D-Q-02 / CO-Q-01）。
2. 本审阅记录是否落库，以及落库方式（可并入 S0a 或 S0b）。
3. R2D-Q-01..14 逐项处置为 fix / accept / tech_debt:<ID>。其中 RC-1..RC-4 须在批准前处置；R2D-Q-01 若选择保留该路径，须作为设计偏离另行决定。
4. D-1..D-10 的选择，以及 R2 AUTH 的 `expires_at`（D-4）。
5. 批准 Decision `PD-KOS-WORKSPACE-001-PHASE-R2`、R2 AUTH 签发、S0b 的 merge 与分支处理。
6. §9 开放问题：HD2-5 核对记录是否需要独立性认定（CO-Q-05②）。

### Blocker

- 对本次审阅：无。
- 对批准本草案：没有硬 Blocker；RC-1..RC-4 为批准前条件。
- 对 R2 Entry：若 S0a 未在 2026-10-01 11:15 +08:00 前合并，E5 不成立，并构成 24h 规则违反，届时应列为 Blocker。
