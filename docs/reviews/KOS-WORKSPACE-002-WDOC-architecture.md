# KOS-WORKSPACE-002 W-DOC Rev 4 正式审阅：Architecture lane（只读）

- **Lane：** Architecture（只读正式审阅）
- **审阅时刻：** 2026-10-16 19:01 +08:00
- **请求方：** PM agent（执行线）
- **对象：** W-DOC phase doc Rev 4（WD）、Decision 与 AUTH 草案 Rev 4（WA）、Rev 3→Rev 4 变更清单（参考）
- **披露：** 审阅者为 `KOS Architecture Reviewer`（agent id `fcb4dac4-3537-48b6-9d1b-1659f0fe9f9e`），独立于执行线（iOS开发大师 / Executor），受 DoubleShy0N 指派为 Architecture reviewer。如实披露：与执行线共享同一台主机（box）与同一 gh 账号 `shchnk1103`。本报告不自行认定独立性，是否满足 required-independent 由 Human 最终判定。
- **Quality lane：** 本报告未查阅 Quality lane 的任何输出。WD 7.5 中 W0 `H` 核对报告的 sha 与 Q 编号，本报告只作为字符串引用，没有打开、也没有复算该文件。

## 1. 结论

**Pass with conditions。**

WD/WA Rev 4 的总体架构成立：
- 规则集按 envelope 键分流，`t1-t5` 保持原样；
- 合并时删除由 merge 条款写明，并配有合并后的只读复核；
- WA → WD 是单向的 sha 绑定，没有循环；
- AUTH 以 `kind: sha256` 绑定，权限分离与 001 的做法一致；
- 15:56 的 Codex 裁定落实正确。

但有 2 项 Major 必须在 Rev 5 中修正。phase doc 的 digest 被 Decision 与 AUTH 绑定，所以修正只能在确认之前完成。
- **WDOC-A-01：** `w-doc-1` 把工作 PR 的 head 移出台账之后，没有任何工具模式能列举这些 head。closeout 的"必须定稿"与 T2 `branch_lingering` 因此无法机械核对，`--closeout` 会在 `rows: []` 上空洞通过。
- **WDOC-A-02：** W-DOC 的 Exit（WD:175）要等 W1 的第一个工作 PR 合并，而 plan 规定 W1 的 Entry 是 W-DOC closeout，两者构成时序循环。

另有 6 项 Minor（WDOC-A-03..08）与 4 项 Note（WDOC-A-09..12）。

**条件：**
- **C-1：** 出 WD/WA Rev 5，处理 WDOC-A-01、WDOC-A-02，送两条 lane 做差异核对。
- **C-2：** WDOC-A-03..08 在 Rev 5 中一并处理，或由 Human 逐项裁定按现状接受。
- Note 不构成条件。

## 2. 输入与基线

| 对象 | 字节 | 行 | sha256 |
|---|---|---|---|
| `human-seen/2026-10-16-1845-KW002-WD-rev4.md` | 25698 | 198 | `6a1e338cfe92c68ef07de022bb8022e6be82dc4c283f7656f4126ffbd6d205c2`（git blob `7cd25ddf87668f73911ee6d839a22291835ee301`） |
| `human-seen/2026-10-16-1850-KW002-WA-rev4.md` | 15646 | 154 | `4be03dfbc0fd3034a96ec5584d3c0bf3808849d326aebcb8f97a388b804c572a` |
| `human-seen/2026-10-16-1852-KW002-WDWA-rev4-changes.md`（参考） | 6185 | 74 | `e47f69182366e987834c4b7a5f8e8917c10dea5debda4013d85dd792361381f4` |
| `KW002-WDOC-Rev4-drafts.tar` | 51200 | — | `99b9fc4663c23d2439bc2d7f78a2cf0c0efce5ff93710bfa5a7734cbdc014072` |
| 对照：`human-seen/2026-10-16-1620-KW002-WD-rev3.md` | 16914 | 148 | `170496b8a54a4325950b58fb46e747c8d4f81c4683251b507d91c0612aa43172` |
| 对照：`human-seen/2026-10-16-1621-KW002-WA-rev3.md` | 7185 | 84 | `ced27ca9560ec403df7a8aa70cb379dae85c81ca2e93f447d1702e4da03df372` |

- **tar：** 3 个成员都解压到 `/dev/shm/wdoc4-arch/tar`，与 human-seen 中的同名文件 `cmp` 逐字节相同。
- **sha：** 上表 4 个对象的 sha 与派单一致；WA:10 中的 WD 字节数、sha 与 blob 也与复算一致。
- **hunk：** Rev 3→Rev 4 的 `diff -U3` hunk 数为 WD 5、WA 4，与变更清单:12 一致。WD 的 5 个 hunk 与变更清单 WD 第 1–10 项能逐一对应，没有找到无法解释的改动。
- **基线：** `main` 为 `014fea1d7f74b9cf7125027f1327b83dd8dc14c8`。核对方式：
  - 新建 scratch clone `/workspace/kos-ws-002-review/wdoc4/k`，`git fetch` 后 `rev-parse HEAD origin/main` 两者都等于该值；
  - `gh api` GET `branches/main` 的 `commit.sha` 等于该值；
  - `bedee83..014fea1d` 只新增 15 个 `docs/` 文件，`ops/`、`scripts/`、`tests/`、`templates/`、`schemas/` 都没有改动。WD:5 的这项声明成立。
- **W0 分支：** 已删除。
  - GET `git/ref/heads/kos-workspace-002/w0-founding` 返回 404；
  - `ls-remote --heads` 中只有 `main` 与 001 的 16 个 `s33-*` 分支，没有任何 `kos-workspace-002/*`；
  - 没有 open PR；`pulls?head=shchnk1103:kos-workspace-002/wdoc-s1&state=all` 为 0 条。

## 3. 焦点 1：WD-3 merge 条款（WA:59-84）

- **与 15:56 裁定一致。**
  - WA:84 与 WD:154 都明示：不等待 Codex，不发 `@codex review`，PR 描述写「未经 Codex 审阅（已关闭）」；
  - 重开 Codex 时以已落库的处置文件 :62-67 为模板，并补上"PR 打开后没有出现自动审阅"时的处理路径（W0Rc-01 已处理）；
  - AUTH 正文 WA:139 也写明不发 `@codex review`；
  - 8 项前置条件中没有任何 Codex 等待或核对。
- **结构与 `PW0-M1` 对等。**
  - 第 1 项：最终 `H`；
  - 第 3 项：由一条 lane 或 Human 对 `H` 做一次只读核对，再有提交就重做；
  - 第 5 项：机械核对，新增 `R..H` 只有 `A` 与 `--summary` 为 100644，采纳了 W0Rc-03；
  - 第 7 项：在 clone 外以 `--repo` 运行 `--squash --delete-branch --match-head-commit H`；
  - 第 8 项：合并后只读核对。

  以下几点都已沿用：gh 2.46.0 带 `--repo` 时不删本地分支、按名另发 DELETE 并吞掉 422（W0Rb-05）；以 check runs 为准；合并前再 GET 一次 base。
- **分支删除的复核。** 第 8 项在合并之后核对以下几项，任一不符就停止，不重试删除，也不恢复分支：
  - 分支返回 404；
  - 有 `head_ref_deleted`；
  - activity 中 branch-deletion 的 `before` 等于 `H`；
  - 合并提交的 tree 等于 `H` 的 tree。

  这弥补了客户端吞掉 422 的缺口。本 lane 用 W0 PR #51 的真实数据验证过这些查询都可以取得（见第 4 节）。
- **fail-closed。** 合并前的各项都是"不满足就不合并"。合并后的核对只能"停止并交 Human"，这在合并已发生的前提下是正确的。仍有缺口：
  - 第 4 项只要求 PR 的 `base.sha` 是 `H` 的祖先，没有要求当前 `main` 的 tip 是 `H` 的祖先。如果 main 已前移，第 8 项的 tree 相等会在合并之后才失败（WDOC-A-05）。
  - 第 2 项只点名两个 tests job，其他 check（如 GitGuardian）失败时不阻止合并（WDOC-A-06）。
  - 第 8 项与 WD 3.4 (iv) 对"activity 查不到"的处理不一致（WDOC-A-07）。
  - 第 5 项中"只涉及 AUTH `scope` 所列的文件"是对散文的核对，不是机械核对（WDOC-A-04）。
- **依据（WA:65）。** WA:65 说明这次合并时删除不再是对 :222 的例外，而是 `w-doc-1` 的自举。这在架构上成立：
  - 规则由 Decision 接受之后才打开 PR；
  - 本 lane 实测过：在 `014fea1d` 的现行工具上，带 `carrier_rules` 的台账报 KOS3403（exit 2）。规则与工具不在同一 PR 时会 fail-closed。

## 4. 焦点 2：S1 History 中的 W0 事实（WD:156-170）

逐项以 GitHub GET 与 git 复核，全部一致：

| 项 | 复核结果 |
|---|---|
| PR #51 | `state: closed`，`merged: true`，head ref `kos-workspace-002/w0-founding`，head sha `fc1fda111889dcd6b83e2de4ebae105882a7fc0d`，base sha `bedee83…f097`，1 个 commit，`changed_files` 15，`pulls/51/files` 15 个都是 `added`，deletions 0 |
| squash | `merge_commit_sha` 为 `014fea1d…14c8`；`merged_at` 2026-10-16T09:38:31Z，即 17:38:31 +08:00；`014fea1d^{tree}` 与 `fc1fda11^{tree}`（经 `refs/pull/51/head` 取得）都是 `4cff770d300470e598e5e82078820fc2e7460e94` |
| CI | `commits/fc1fda11/check-runs` 中 `tests (3.10)` 与 `tests (3.12)` 都是 `completed/success`，run 为 38880710541（`actions/runs` GET：`pull_request`，success，head sha 相同）；另有 GitGuardian，结果 success |
| 分支删除 | issue events：`merged` 17:38:31，`closed` 17:38:32，`head_ref_deleted` 17:38:34（+08:00）；activity：`branch_deletion` 17:38:33 +08:00，`before` 等于 `fc1fda11…7fc0d`，`after` 为全 0；ref 返回 404 |
| 确认 | PR #51 描述记载 Human 确认时刻为 2026-10-16T17:22:00+08:00。`main` 上的 CF 为 8278 B，sha256 `5b88c712…16e1`，与 WD:167 一致。原话文件为 1588 B，sha256 `c91f21b1…8709`，与 WD:167 一致 |
| tar | Rev 1 为 61440 B `944d595c…9195`，Rev 2 为 81920 B `e4a15098…696c`，Rev 3 为 92160 B `97520f7d…a676`，都与 WD:169 一致（W0Rc-04 已处理） |
| `H` 核对报告 | 本 lane 未核验（Quality lane 输出），只记录 WD:168 所写的 sha 字符串 `166e3df4…37fa` |

WD:158 规定 S1 的 Executor 按第 4 节重新查询，"不符就停止"，这是 fail-closed 的。

## 5. 焦点 3：WA → WD 绑定

- **WA 中的 WD 值与复算一致。** WA:10、WA:33（Decision `scope`）、WA:113（AUTH `artifact_bindings`）、WA:154（原话模板）中的 WD sha256 都是 `6a1e338c…05c2`，blob 都是 `7cd25ddf…e301`。
- **WD 不引用 WA。** WD 中没有 WA 的文件名或 sha（`rg 'WA|1850'` 无匹配；WD:3 有意如此，W0R3-Q-02 与 W0Rc-05 已处理）。
- **链条单向，没有循环。** 链条为：WD ← WA ← 两份 W-DOC 审阅报告 ← 确认文件/原话 ← 落库记录。
  - WA 不写自身的 sha（WA:5），原话只用 `<WA sha256>`、`<QW sha256>`、`<AW sha256>` 占位；
  - Decision 的 `decision_source` 嵌入原话，原话含 WA 的 sha。WA 的 sha 是对含 `<确认原话>` 占位的模板计算的，所以这不构成循环。
- **JSON 安全。** 原话模板填入 sha 之后为 973 B，ASCII 双引号与反斜杠都是 0 个，嵌入 Decision envelope 后 JSON 解析通过。
- **CF 的 sha。** 与 W0 相同，CF 自身的 sha 只出现在 PR 描述与 WD-3 第 5 项的核对中（W0Rc-02 的情况仍在，见 WDOC-A-12）。

## 6. 焦点 4：阶段 AUTH 的绑定与范围

- **`kind: sha256` 是必需的。** `scripts/kos_plan_check.py:313-314` 要求 phase doc 有 `kind == "sha256"` 的绑定，`:318-323` 对其他 `sha256` 绑定按文件字节核对。WA:113-114 的两项绑定符合要求。001 的 R2 AUTH 同为 `sha256`（`docs/authorizations/KOS-WORKSPACE-001-R2.md:17-19`）。W0 的 plan-only AUTH 用的是 `kind: file`，因为 plan-only 不走 phase 链，两者不矛盾。
- **dry-run 复测。** 在 `/workspace/kos-ws-002-review/wdoc4/sim`（`014fea1d` 的 scratch clone）中按 WD 7.1 模拟 S1 的记录更新：
  - phase doc 原字节落库；
  - 取 WA BEGIN/END 之间的字节，代入 3 种占位；
  - Assignment 改为 `ready`、`phase_execution`，加 `phase_docs`、`authorization_history`，加 `kos.resource-ledger` `{"version":"1.0-proposed","rows":[]}`，不加 `carrier_rules`，加 `## Resource Ledger` 表头节；
  - plan-only AUTH 标为 `consumed`。

  结果：

  | 检查 | 结果 |
  |---|---|
  | scratch-root `kos_validate` | exit 0，`pass`，`[KOS2006]`。镜像行未同步时另报 KOS2238，说明 7.1 中"Current Status 同步"是必需的 |
  | `--lifecycle` | exit 0，KOS3418 ×3；phase doc `bound`，`scope_binds: true`；plan `bound`；AUTH-WDOC 链 exit 0；不加 `--accept-proposed` 时 exit 2 |
  | `--consistency`、`--closeout` | 都 exit 0，KOS3418 ×3 |
  | `bash tests/run.sh`（在 `/workspace` 上） | 386 OK |
  | 加 `carrier_rules: "w-doc-1"` 后 | `--consistency` exit 2，KOS3403 `$.carrier_rules: not allowed`；`--lifecycle` exit 2 |

  以上与 WD:150 及变更清单:57-67 的参考值一致。
- **权限分离。**
  - AUTH 的 `exclusions` 含 `merge` 与 `remote_branch_delete`（WA:117），merge 与删除只由 Decision 条款 WD-3 授权（WA:140），与 001 的做法一致；
  - 签发者是 Human；Executor 只提议 `expires_at`，而且它只收窄授权（WA:141）；
  - 审阅由两条 lane 完成，`H` 核对由一条 lane 或 Human 完成；
  - 没有 Executor 自我接受的环节。

  Executor 依 Human 条款合并自己的 PR，这与 W0 的 `PW0-M1` 相同，由第 3 项只读核对制衡。
- **范围。**
  - `scope`（WA:116）按节列出了 `ops/` 中的修改目标。本 lane 逐项核对了 §2.2 的 :64、§2.3 的 :96-97、§2.4 的 :101 与 :105、§四的 :222、§五的 :224-240、`ops/planning-lifecycle.md` §五（:81-90）、`ops/kos-2.1-operational-maturity.md` 的 M-02 小节（:9 起，:23-25），都与 WD 第 3 节一致。
  - 缺口 1：WD 3.7（WD:71）与 V-WDOC-10（WD:117）要求 `kos-plan-check` 给出 advisory，但 `scripts/kos_plan_check.py` 不在 WD 第 5 节的表中，也不在 AUTH `scope` 中（WDOC-A-03）。
  - 缺口 2：`tests` 与"including fail-closed fixes revealed by tests"是开放描述（WDOC-A-04）。
- **AUTH 链的语义。** WA:138 的 A-01 链与 `check_phase_authority`（`kos_plan_check.py:294-324`）的实现一致。

## 7. 焦点 5：S1 的 Assignment 改动与 Resource Ledger 节

- **与 001 进入 R2 的做法一致。** 对照 `docs/assignments/KOS-WORKSPACE-001.md:1096-1100` 中 S0b 的第 (5)、(6) 项：plan-only AUTH 标 `consumed`；`plan_only → phase_execution`；`authorization_refs` 切换；增加 `phase_docs` 与 `authorization_history`；`acknowledged → ready`。`phase_docs` 与 `authorization_history` 的形状和 001 的条目相同。
- **字段迁移规则。** 按 `ops/planning-lifecycle.md:85-88`，plan-only AUTH 只允许改 `status`、`updated_at`、`consumption_state`、镜像行与一条追加说明，WA:54 的 WD-2 引用正确。但 `:89` 规定这次迁移由 `kos-plan-check --assignment-diff` 做字段级核对，WD 7.3 的合并前检查没有这一项。该模式需要 `--step` 与 `--allowlist`，本 lane 实测不带这两个参数时会报 usage error（WDOC-A-04）。
- **Resource Ledger 节。** `kos_ledger_check.py:397-399` 用 `^## Resource Ledger` 定位这一节，只有表头的派生视图可以通过（实测 `--consistency` 与 `--closeout` 不再报 KOS3113）。
- **extension 的 `version` 未写明。** WD 7.1 没有写 002 台账 extension 的 `version` 应取 `"1.0"` 还是 `"1.0-proposed"`。`ops/workspace-resources.md:28-31` 规定两者的权威性不同（WDOC-A-08）。
- **是否构成平行体系。** `carrier_rules` 是同一 extension 内的可选键，按记录生效（WD:15、183），不另立新的 extension 命名空间或 registry，也不改 `core/` 与 `kos-record-v1`。本 lane 认为它不构成平行体系。但它把工作 PR head 的审计轨迹从台账行移到了 History 散文，台账 hard gate（`ops/workspace-resources.md` §2.5）因此失去了对这类 head 的列举（WDOC-A-01）。

## 8. 焦点 6：`carrier_rules` 与工具同一 PR 落库

- **事实上已强制。** 依据有三：WD:135 规定一个分支一个 PR，WD 7.1 把 schema、工具、测试与记录放进同一个 S1；WD-3 第 6 项要求 7.3 的检查在 `H` 上全部达到期望；本 lane 实测，在现行工具上写 `carrier_rules` 会报 KOS3403 并 exit 2。所以规则与工具拆开落库会 fail-closed，无法通过合并前检查。
- **缺口一：没有成文的通用规则。** WD 没有一句通用规则约束其他 Assignment 或 adopter："只有当 base 或同一 PR 中的 schema、evaluator 与工具已经认识 `carrier_rules` 时，记录才能写这个键。"变更清单:65 有这层意思，但它不落库，也不受确认绑定（WDOC-A-09）。
- **缺口二：版本号不变的影响。** `carrier_rules` 以加法修订进入 `kos-resource-ledger-v1`，extension 的 `version` 不变。旧 Kit 读到新记录时得到的是 KOS3403（schema invalid），而不是 `extension_version_unsupported`。这仍是 fail-closed，但诊断语义不同，应在 §2 与 CHANGELOG 中写明（WDOC-A-09）。
- **实现上可行。**
  - 现行 schema 的 `pr_ref` 要求 4 个键都在（`schemas/kos-resource-ledger-v1.schema.json:263-271`），evaluator 中 `keys` 既是必需键也是允许键（`kos_workspace.py:660-663`）；
  - `evaluate_ledger_row(row, path)` 拿不到台账级的 `carrier_rules`；
  - schema 已在用 `allOf/if/then`（:432 起），`schema_keywords_supported` 也支持 `if/then/else`（`kos_workspace.py:450-464`）。

  所以可以在 `assignment_extension` 层用 `if carrier_rules == "w-doc-1" then rows.items` 引用另一套行定义，evaluator 则需要把台账上下文传给行评估。这属于实现细节，在实现审阅中核对即可。

## 9. 开放问题的 Architecture 意见

1. **W0Rb-04：改工具（`open_pr_head`）还是只改 V-WDOC-12 的期望？** 支持缺省方案，即改工具。理由：
   - 理由一：`w-doc-1` 下 reconcile 的时点是"下一个工作 PR 的 merge 之前"（WD 3.3），这时承载它的工作 PR 恰好是 open 的。如果工具不变，每一次按规定执行的 reconcile 都会把自己的 head 报为 `resource_unregistered`，fail-closed 信号就会被常态化忽略，架构上不可接受。
   - 理由二：方案本身是 fail-closed 的：只有"恰好 1 条 open PR，并且 `head.sha` 等于 ref 的 sha"才降为信息项，没有 PR 时照旧报，查询失败报 `hosting_observation_unavailable`，`t1-t5` 不变（V-WDOC-13）。

   实现时要注意 WDOC-A-11：现行 `observe_live` 丢弃了 ref 的 sha，`--observations` 离线输入也没有 PR 信息。
2. **S1 是否落库 WA 原字节、W-DOC 确认文件与 W0 `H` 核对报告？** 支持全部落库，即缺省方案。理由：
   - Decision 与 AUTH 的落库字节等于 WA 两个标记之间的字节，确认原话绑定 WA 的 sha，只有 WA 原字节在仓库内，WD-3 第 5 项才能被任何人复算；
   - 确认文件是 Human 确认对象的唯一载体；
   - `H` 核对报告是 W0 `PW0-M1` 第 3 项的证据，按 WD 3.7 末段，"已关闭阶段的追加"随工作 PR 落库正是新规则的用法；
   - W0Rc-04 的经验是，不落库的轮次在仓库内无法复核。

   建议：把 WD-3 第 5 项对这 3 个文件的核对写成"原字节 sha 等于确认文件或 WD 7.5 所列"。WD 7.5 已列出 `H` 核对报告的 sha，WA 原字节由原话绑定，确认文件的 sha 由 PR 描述承载。
3. **两轮审阅（现在审 phase doc 与 WA，S1 合并前再审实现）是否合适？** 合适，并且必要：
   - 第一轮审的是被 digest 绑定的规则与授权，确认之后不可改；第二轮审的是实现与 `H` 之前的记录；
   - 这与 001 中"phase doc 审阅后再做实现审阅"的分工相同，也符合 plan:8"Human 先确认 phase doc，然后 Executor 才写实现提交"。

   建议补两点：
   - **(a)** 写明实现审阅如果发现 phase doc 本身需要修改（例如 WDOC-A-01 的列举方式在实现中证明不可行），就停止。这次修改属于 `phase_doc_digest_changed`，要出 phase doc 新 revision、重新确认，不能在 S1 内以"fail-closed fix"消化。
   - **(b)** 实现审阅的 `R` 必须是含全部实现与记录的 head。`R..H` 只允许新增两份报告，WD:148 已经写明，这一点合适。
4. **其他。** 见第 10 节的 WDOC-A-01、A-02（Major），以及 WDOC-A-05、A-06（合并条款的 fail-closed 补强）。

## 10. 发现

### WDOC-A-01（Major）`w-doc-1` 下未登记的工作 PR head 没有机械列举来源，closeout 定稿与 T2 无法机械核对

- **证据：**
  - WD:49、53：工作 PR head 不登记，最后一个 PR 也不登记。
  - WD:87：`--derive-merged` 只对"省略了键的行"输出派生值。
  - WD:88：closeout 必须定稿；`--closeout` 只对"行"判定一致，未登记 head 的派生值只写进 History 散文。
  - WD:94：T2 `branch_absent` / `branch_lingering` 依赖 `--timeliness --events`，而现行 `mode_timeliness`（`kos_ledger_check.py:881-933`）以 `res_id` 为键，未登记的 head 没有 `res_id`。
  - WD:181：缓解措施写"closeout 必须定稿并记录 raw sha256"。
  - 本 lane 实测，`rows: []` 时 `--closeout` 为 exit 0。
- **影响：** 新规则把工作 PR 的审计轨迹从台账移到了平台与 History，台账 hard gate（§2.5）却没有相应的列举与核对，"必须定稿"会空洞通过。这与 WD:9 的目标和 WD:181 的缓解措施不符。
- **建议：** Rev 5 中定义以下 3 项，并加入 V-WDOC 用例，例如未定稿 → 阻止 `closed`，列举失败 → `hosting_observation_unavailable`：
  - 一个机械列举来源。例如按 Assignment 前缀分页取 `pulls?state=closed&base=main`，再按 `head.ref` 前缀过滤（GitHub 不支持按前缀查询 head），或在 envelope 中加一个机器可读的承载 PR 清单。
  - `--closeout` 在 `w-doc-1` 下对列举出的每个 head 核对 History 或清单中的定稿值与查询一致。
  - `--timeliness` 对未登记 head 的事件键改用分支名。

### WDOC-A-02（Major）W-DOC 的 Exit 与 W1 的 Entry 构成时序循环

- **证据：**
  - WD:175 的 Exit 含"从 S1 合并起，直到 W1 第一个工作 PR 合并，没有新增独立写回或记录 PR"。
  - plan:18 规定 W1 的 Entry 是"W-DOC closeout"。
  - WA:56（WD-4）与 WA:142 把 S1 的合并后事实和 AUTH 消费放到 W1 的第一个工作 PR。
  - 例外名单（WD:62-67）中没有"phase closeout"这一类，所以 W-DOC closeout 只能由 W1 的第一个工作 PR 承载。
- **影响：** W-DOC 的 closeout 需要 Exit 证据，Exit 需要 W1 的第一个工作 PR 已合并，而 W1 的 Entry 又需要 W-DOC 已 closeout，三者无法按序满足。
- **建议：** Rev 5 中改为：
  - W-DOC 的 Exit 在"S1 合并"加上合并后只读核对时判定；
  - "没有新增独立写回或记录 PR"改为在 W-DOC closeout 的载体 PR 合并前核对，核对区间是 S1 合并到该 PR 的 `H`；
  - 明示 W-DOC closeout 由 W1 的第一个工作 PR 承载，并且在任何 W1 实现提交之前落入该 PR。这与 plan:8"阶段 Decision 可以和第一个工作 PR 一起落库"同构，因此 W1 的 Entry 在同一 PR 内先行满足。

  需要说明这是 plan Exit 的解释还是 substantive 修订：plan:17 的 Exit 只写"之后没有新增独立写回 PR"，本 lane 认为这次修改属于 phase doc 内的解释，不改 plan。

### WDOC-A-03（Minor）3.7 的 `kos-plan-check` advisory 不在工具表与 AUTH 范围中

- **证据：** WD:71 写"记录 PR 一律视为违规，`kos-plan-check` 报 advisory"；WD:117 的 V-WDOC-10 要求"工具 advisory"；WD 第 5 节（:92-102）与 WA:116 的 `scope` 都只列 `kos_ledger_check.py` 与 `kos_workspace.py`；检测方式也未定义。
- **建议：** 二选一。要么删除这项工具要求，改为人工核对加 Exit 中的 `gh pr list`；要么把 `scripts/kos_plan_check.py` 加进第 5 节与 AUTH `scope`，定义检测输入（例如 PR 的路径集合只含 `docs/` 并且不在例外 4 类中）与对应的 V 行。

### WDOC-A-04（Minor）S1 的文件集合没有机械清单；AUTH 消费的 `--assignment-diff` 核对缺失

- **证据：**
  - WA:78 规定 `origin/main...H` "只涉及 AUTH `scope` 所列的文件"，但 `scope`（WA:116）是散文，其中有"tests (...)"与"including fail-closed fixes revealed by tests"；
  - WD 7.1（:129-130）以"第 3、5、6 节列出的文件"间接指代；
  - `ops/planning-lifecycle.md:89-90` 要求以 `--assignment-diff` 核对 AUTH 迁移，而 WD 7.3 没有这一项，该模式需要 `--step` 与 `--allowlist`。

  W0 是精确的 15 个文件；S1 退化成了对散文的核对。
- **建议：** WD 7.1 列出 S1 的精确路径集合（测试文件逐个写出），WD-3 第 5 项改为"`--name-status` 的路径集合 ⊆ 该清单，新增文件全为 100644"。另外二选一：附一份 `--assignment-diff` 的 allowlist JSON，并把结果写进 PR 描述；或者明示按 :89-90 后半句由人工逐行确认，并说明为什么本次不用工具。

### WDOC-A-05（Minor）合并前的祖先核对应针对当前 `main` 的 tip

- **证据：** WA:72 要求 `base.sha` 是 `H` 的祖先，其中 `base.sha` 取自 PR 对象；WA:82 与 WD:43 (iv) 要求合并提交的 tree 等于 `H` 的 tree。
- **分析：** squash 结果的 tree 等于 `H` 的 tree，前提是合并时 `main` 的 tip 是 `H` 的祖先。PR 对象中的 `base.sha` 可能滞后，如果 main 已前移，第 8 项会在合并已经完成之后才失败。
- **建议：** 第 4 项改为 GET `branches/main` 的 `commit.sha`，并确认它是 `H` 的祖先（并且等于 PR 的 `base.sha`），从而把这项检查前移到合并之前。

### WDOC-A-06（Minor）CI 前置条件只点名两个 tests job

- **证据：** WA:70 只要求 `tests (3.10)` 与 `tests (3.12)` 为 success。PR #51 的 `H` 上还有 `GitGuardian Security Checks`。`main` 未受保护，失败的 check 不会阻止合并（Rev 2 一轮已经核实）。
- **建议：** 改为"`H` 上全部 check run 都是 `completed`，`conclusion` 属于 `success`、`neutral` 或 `skipped`，并且其中含两个 tests job 的 success"。这样安全扫描失败时会 fail-closed。

### WDOC-A-07（Minor）"activity 查不到"的处理，WD 3.4 (iv) 与 WD-3 第 8 项不一致

- **证据：** WD:43 (iv) 写"按第四节的查询与重试方式取得，仍查不到时在 History 写'事后 SHA 不可验证'"，参照 `ops/workspace-resources.md:218-220`；WA:82 写"任一不符就停止"，没有区分"查不到"与"不符"。
- **建议：** 二者统一。本 lane 建议采用 3.4 (iv) 的写法：按 :218-220 重试，仍然查不到时记为"事后 SHA 不可验证"并交 Human；`before` 不等于 `H` 时停止。并在 WD-3 第 8 项中写明。

### WDOC-A-08（Minor）S1 记录更新有两处未写明

- **证据一：** WD:131 只写台账 `rows: []` 与 `w-doc-1`，没有写 extension 的 `version`。`ops/workspace-resources.md:28-31` 规定 `"1.0"` 是规范值，`"1.0-proposed"` 只能以 `--accept-proposed` 读取，并且不能作为授权依据。
- **证据二：** 现行 Assignment 的 `responsibilities.executor` 把 agent `工程师` 的职责限于 W0 立项 PR，WD 7.1 的同步清单没有包括这个字段。
- **建议：** 7.1 写明 `version` 的取值和理由；把 `responsibilities.executor` 列入同步项，改为包含 S1。

### WDOC-A-09（Note）`carrier_rules` 的先决条件与版本语义应当成文

- **证据：** 见第 8 节。KOS3403 已实测；变更清单:65 不落库。
- **建议：** WD §2 加一句通用规则："`carrier_rules` 只能写入 schema、evaluator 与工具已在 base 或同一 PR 中支持它的记录"。同时说明旧 Kit 读取新记录时得到 KOS3403，属于 fail-closed，并在 CHANGELOG 中注明。

### WDOC-A-10（Note）V-ARC-12 改写的独立性

- **证据：** WD:102 与 WD:186。现行测试（`tests/test_kos_ledger_archive.py:809-835`）同时断言了完整历史与 depth-1 两条路径；depth-1 路径断言 KOS3123 的集合。
- **建议：** 改写后，期望集合由测试自己解析 envelope 推导，不调用被测工具的解析代码，以免同义反复。depth-1 分支的断言保留。

### WDOC-A-11（Note）`--discover-prefix` 结合 PR 查询的实现要点

- **证据：**
  - `observe_live`（`kos_ledger_check.py:318-327`）丢弃了 `ls-remote` 返回的 sha；
  - `--observations` 离线输入（:335-337）没有 PR 信息；
  - `LiveObserver`（:1173-1206）只有 `pull(number)` 方法，没有 `pulls?head=`、issue events 与 activity 的方法；
  - WD:86 写"复用 `LiveObserver`"。
- **建议：** 实现审阅中核对以下几点：
  - 保留 ref 的 sha；
  - 为离线 observations 定义 PR 字段；
  - 扩展 `kw.Observer` 接口，并保持 raw sha256 记录；
  - V-WDOC-13 的 (a)、(b)、(c) 覆盖离线与在线两种输入。

### WDOC-A-12（Note）沿用 W0 的已知取舍

- CF 自身的 sha 仍只由 PR 描述承载（W0Rc-02）。Human 确认的是原话，原话绑定 WA 与两份报告，因此可以接受。
- WD 7.5 中 `H` 核对报告的 sha 由 WD 的 digest 绑定，本 lane 未核验文件本身。

## 11. W0 遗留项的处理状态

| 遗留项 | 状态 | 依据 |
|---|---|---|
| W0Rb-04 | 已处理 | WD:95、WD:120、WD:190，意见见第 9 节第 1 项 |
| W0Rb-05 | 已处理 | WD:43 (i)、(iv)，WD:191 |
| W0Rc-01 | 已处理 | WD:154、WA:84 |
| W0Rc-02 | 沿用 | 见 WDOC-A-12 |
| W0Rc-03 | 已处理 | WD:148、WA:78 |
| W0Rc-04 | 已处理 | WD:169 |
| W0Rc-05 | 已处理 | WD:3 |

## 12. Non-claims

- 审阅者为 `KOS Architecture Reviewer`（agent id `fcb4dac4-3537-48b6-9d1b-1659f0fe9f9e`），独立于执行线（iOS开发大师 / Executor），受 DoubleShy0N 指派为 Architecture reviewer。如实披露：与执行线共享同一台主机（box）与同一 gh 账号 `shchnk1103`。本报告不自行认定独立性，是否满足 required-independent 由 Human 最终判定。
- 本报告未查阅 Quality lane 的任何输出。
- **性质：** 本报告不是 Decision，也不是 AUTH。它不授权 S1、push、PR、merge 或任何删除。
- **范围：** 本报告是对 phase doc 与 WA 的正式审阅，不是实现审阅。dry-run 只模拟了记录更新，没有实现任何工具改动。
- **只读：**
  - `gh api` 只用 GET；
  - 没有修改 `/workspace/kw001/` 下的任何文件，也没有接触 `/workspace/kw001/kos-agent-kit`；
  - 两个 scratch clone 位于 `/workspace/kos-ws-002-review/wdoc4/`（`k` 为基线，`sim` 为模拟）。`tests/run.sh` 在 `sim` 上运行，因为 `/dev/shm` 为 noexec。`sim` 中的提交只存在于本地 scratch clone，用于试运行 `--assignment-diff`。
  - 临时目录 `/dev/shm/wdoc4-arch/` 按 PM 指示保留，没有删除；
  - Python 以 `-B`、`PYTHONDONTWRITEBYTECODE=1` 运行。

## 已授权 / 待授权 / Blocker

- **已授权：**
  - 本 lane 对 W-DOC Rev 4 做只读正式审阅（PM agent 派单）；
  - `AUTH-KOS-WORKSPACE-002-PLAN`（`plan_only`）下 phase doc 与 Decision、AUTH 草案的起草；
  - Codex 前置条件按 Human 2026-10-16 15:56 +08:00 的裁定改为记录。
  - S1、`PD-KOS-WORKSPACE-002-PHASE-WDOC`、`AUTH-KOS-WORKSPACE-002-WDOC`、push、PR、merge 与分支删除都还没有被授权。
- **待授权：** 两步，依次进行：
  1. 出 WD/WA Rev 5 处理 C-1（WDOC-A-01、A-02）与 C-2（A-03..A-08，或由 Human 逐项裁定按现状接受），并由两条 lane 做差异核对。
  2. Executor 做确认文件，Human 逐字确认原话。原话绑定 phase doc Rev 5 的 sha 与 blob、WA Rev 5 的 sha，以及两份审阅报告的 sha。
- **Blocker：** WDOC-A-01、WDOC-A-02 未处理之前，不宜进入 Human 确认。
