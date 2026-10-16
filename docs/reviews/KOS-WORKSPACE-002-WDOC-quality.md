# KOS-WORKSPACE-002 W-DOC Rev 4 正式审阅（Quality lane，只读）

- 审阅者：Grok Bot agent `KOS Quality Reviewer`（Quality lane），独立于 Architecture lane；没有读 Architecture 报告的内容，只核对了它们的 sha256。
- 审阅时间：2026-10-16 18:54–19:05 +08:00。
- 基线：`kos-agent-kit` `main` `014fea1d7f74b9cf7125027f1327b83dd8dc14c8`（在本 lane 的 clone `/workspace/kos-ws-001-review/repo` 里 `git fetch` 后复核；`ls-remote origin refs/heads/main` 返回同一 sha）。它的父提交是 `bedee83cd65dee5148d6475b5f971de183adf097`，`bedee83..014fea1d` 有 15 个 `A`，`ops/ scripts/ tests/ templates/ schemas/` 没有改动。
- 环境披露：box 由该用户的所有 agent 共用；GitHub 只读 GET 用的是共用账户 `shchnk1103`。本 lane 没有向 GitHub 写入任何东西。

## 0. 结论

**Verdict：Pass with conditions。**

起草方的 S1 dry-run 在新导出的 `014fea1d` 上逐项复现，正常路径和 4 个负对照都一致，没有偏差。7.5 节的 W0 事实全部经 GitHub GET 核实无误。Codex 段落的措辞与 Human 2026-10-16 15:56 裁定一致。Rev 3 → Rev 4 diff 与变更清单相符。

条件（S1 开工前，在 Rev 5 中处理，或由 Human 裁定接受）：WDOC-Q-01、-02、-03、-04（均为 Medium）。其余 Low/Info 项可以在 Rev 5 中一并修，也可以记作残余。没有 Blocker。

## 1. 输入核对

| 文件 | 字节 | sha256 | 结果 |
|---|---|---|---|
| `human-seen/2026-10-16-1845-KW002-WD-rev4.md` | 25698 | `6a1e338cfe92c68ef07de022bb8022e6be82dc4c283f7656f4126ffbd6d205c2` | 一致；git blob `7cd25ddf87668f73911ee6d839a22291835ee301`（导出副本中 `git hash-object` 复算） |
| `human-seen/2026-10-16-1850-KW002-WA-rev4.md` | 15646 | `4be03dfbc0fd3034a96ec5584d3c0bf3808849d326aebcb8f97a388b804c572a` | 一致 |
| `human-seen/2026-10-16-1852-KW002-WDWA-rev4-changes.md` | 6185 | `e47f69182366e987834c4b7a5f8e8917c10dea5debda4013d85dd792361381f4` | 一致 |
| `/workspace/kw001/KW002-WDOC-Rev4-drafts.tar` | — | `99b9fc4663c23d2439bc2d7f78a2cf0c0efce5ff93710bfa5a7734cbdc014072` | 一致；3 个成员与上面 3 个文件逐字节相同（`cmp`），只解包到 scratch |
| WD Rev 3 `2026-10-16-1620-KW002-WD-rev3.md` | 16914 | `170496b8a54a4325950b58fb46e747c8d4f81c4683251b507d91c0612aa43172` | 一致 |
| WA Rev 3 `2026-10-16-1621-KW002-WA-rev3.md` | 7185 | `ced27ca9560ec403df7a8aa70cb379dae85c81ca2e93f447d1702e4da03df372` | 一致 |
| 本 lane 前序报告 `W0-PR51-H-check-quality.md` | 16712 | `166e3df483da649cb93f160697d2ba7a9fc772c3ba358a90d514f82c399c37fa` | 一致（WD 7.5 引用值） |
| Architecture 报告（只核 hash） | — | W0-Ra `496c2819…`、W0-Rev2 `4780eedf…`、W0-Rev3 `36190a7e…` | 未读内容 |

WD/WA 都没有行尾空格，末尾各有一个换行。

## 2. S1 dry-run 复现（重点 1）

**做法：** `git -C /workspace/kos-ws-001-review/repo archive 014fea1d | tar -x`，导出到 `/dev/shm/kq-wdoc4q/s1`（每个负对照各自重新导出到相邻目录）。模拟脚本 `/workspace/kos-ws-002-review/tmp-wdoc4q/bin/s1sim.py` 只按 WD 7.1 写，不参考起草方的产物：

- phase doc 按原字节放到 `docs/design/kos-workspace-002-phase-W-DOC.md`。
- Decision 和 AUTH 取 WA 中 BEGIN/END 之间的字节，只替换 3 种占位：`<确认时刻>` = `2026-10-20T10:00:00+08:00`，`<确认后写入时刻>` = `…10:03…`，`<确认原话>` = D 节模板（填入 WA 的真实 sha，QW/AW 用假值 `c…`/`d…`）。
- Assignment 的改动：`lifecycle` 改为 `ready`；`authorization_action` 改为 `phase_execution`；`authorization_refs` 改为 `[AUTH-…-WDOC]`；`phase_docs` 追加 1 项（含 `phase: "W-DOC"`）；`authorization_history` 追加 PLAN（`consumed`，`replaced_by` WDOC）；`kos.resource-ledger` = `{"version": "1.0-proposed", "rows": []}`，不含 `carrier_rules`；Lifecycle 与 Current Phase 镜像行同步；加入只有表头的 `## Resource Ledger` 节。
- plan-only AUTH：只改 `status`、`updated_at`、`consumption_state`、镜像行，再追加一条说明。

**公共参数：** `PYTHONDONTWRITEBYTECODE=1 TMPDIR=/dev/shm/kq-wdoc4q/tmp python3 -B …`；`RR` 表示 `--records-root docs/assignments --records-root docs/product-decisions --records-root docs/authorizations`；`--as-of 2026-10-20T10:05:00+08:00`（与起草方相同）。驱动脚本为 `bin/runchk.py`，原始输出在 `tmp-wdoc4q/out/*.json`。

| # | 命令（在导出根目录执行） | exit | 诊断 | 起草方声称 | 一致 |
|---|---|---|---|---|---|
| V1 | `python3 -B scripts/kos_validate.py /dev/shm/kq-wdoc4q/root-s1 --as-of … --format json`（scratch-root = `templates/` 加 001、002 的全部记录） | 0 | `[KOS2006]`（warning，`.kos/project.json`），`structural_result: pass` | `[KOS2006]` | 是 |
| V2 | `python3 -B scripts/kos_plan_check.py --lifecycle KOS-WORKSPACE-002 RR --accept-proposed --as-of …` | 0 | KOS3418 ×3（environment-reservation、planning、resource-ledger 的 `version`）；phase doc `bound`（sha 与 blob 都相等），plan `bound`；`AUTH-KOS-WORKSPACE-002-WDOC` 链 exit 0 | exit 0，KOS3418 ×3，两者都 bound，链 0 | 是 |
| V2b | 同上，不加 `--accept-proposed` | 2 | KOS3402 ×3 | exit 2 | 是 |
| V3a | `python3 -B scripts/kos_ledger_check.py --consistency KOS-WORKSPACE-002 RR --accept-proposed --as-of …` | 0 | KOS3418 ×3 | exit 0，×3 | 是 |
| V3b | 同上，换成 `--closeout` | 0 | KOS3418 ×3 | exit 0，×3 | 是 |
| N1 | phase doc 末尾加 1 字节，然后运行 V2 | 2 | KOS3306 + KOS3418 ×3 | KOS3306，exit 2 | 是 |
| N2 | envelope 加 `"carrier_rules": "w-doc-1"`，然后运行 V2 / V3a | 2 / 2 | KOS3403 + KOS3418 ×3 | KOS3403 | 是（另见 Info-3：`kos_validate` 本身 exit 0，不报） |
| N3 | AUTH 中 phase doc 绑定改为 `"kind": "file"`，然后运行 V2 | 2 | KOS3305 + KOS3418 ×3 | KOS3305，exit 2 | 是 |
| N4 | 不加 `## Resource Ledger` 节，然后运行 V3a | 1 | KOS3111 + KOS3418 ×3 | KOS3111 | 是 |
| N5（本 lane 追加） | `phase_docs` 项只写 WD 7.1 列出的键（没有 `phase`），然后运行 V2 | 2 | KOS3403 + KOS3418 ×3 | — | 见 WDOC-Q-06 |
| N6（本 lane 追加） | 完全不加 `kos.resource-ledger`，然后运行 V3a | 1 | KOS3113 + KOS3418 ×2 | 与 7.3"不再报 KOS3113"对应 | 是 |
| 基线 | 在未改动的 `014fea1d` 导出上对 002 运行 V3a（as-of 2026-10-16T19:00+08:00） | 1 | KOS3113 + KOS3418 ×2 | — | 印证 KOS3113 是 S1 要消除的项 |
| 测试 | `bash tests/run.sh`，在 `/workspace/kos-ws-002-review/tmp-wdoc4q/main`（`014fea1d` 导出，非 git 目录）运行 | 0 | `Ran 386 tests … OK` | 386 | 是 |

**结论：** 起草方的正常路径与 4 个负对照全部复现，没有偏差。附带观察见 Info-2（001 在非 git 导出上的 `--consistency` exit 1 是 V-ARC-12 文档化的回退路径，不是回归）。

## 3. V-WDOC-1..13 可测性（重点 2）

| ID | 能否机械核对 | 命令或期望 | 缺口 |
|---|---|---|---|
| 1 | 能 | 对同一 001 fixture，分别用 `014fea1d` 的脚本和 `H` 的脚本运行 `--timeliness` / `--consistency` / `--closeout`，固定 `--as-of`（及 `--events`），比较 stdout 字节 | 要写明是否传 `--git-dir/--default-branch`（不传时会走 KOS3123 回退，见 Info-2），并规定把旧脚本当作基线的方式（例如 `git show 014fea1d:scripts/kos_ledger_check.py` 放进 scratch） |
| 2 | 部分 | `--timeliness` 加 events fixture，期望没有 `branch_lingering` | **未登记的 head 从哪里来，没有定义**（WDOC-Q-03） |
| 3 | 部分 | 合并 25h 后仍存在，期望 `branch_lingering` | 同上；还要写明 24h 的边界（例如 23h59m 与 24h01m） |
| 4 | 能 | `--consistency` 不出现 KOS3102/KOS3125；`--derive-merged` 用注入的 runner（`LiveObserver(cwd, runner)` 可以注入）输出派生值、`derived: true`、raw sha256 | 要写明 raw sha256 的取值对象（响应体原字节） |
| 5 | 能 | 注入 5xx/403，期望 KOS3526，exit 2；运行前后对 fixture 目录做快照比较 | 无 |
| 6 | 部分 | 已登记的保留行：`--closeout` 报 `ledger_drift`（KOS3114），exit 1 | 未登记 head 的派生值只写进 History（正文），工具无法比较（WDOC-Q-11） |
| 7 | 能 | `--registration` 不出现 KOS3104；`--reconcile --discover-prefix` 对合并后仍存在的 ref 报 KOS3115 | 文中写的是 `unregistered`，实际 drift 值为 `unregistered`、token 为 `resource_unregistered`，建议写 token |
| 8 | 不明确 | `--timeliness` 对该 PR 没有 T2/T3 条目 | "写回或定稿 PR"指哪一类、它是否适用 w-doc-1 的 T2，与 WD:51 冲突（WDOC-Q-10） |
| 9 | 部分 | 删除一行 live 后测试仍通过 | V-ARC-12 读的是 `ROOT/docs`，没有入口可以把它指向变异后的 docs，需要加参数化入口；另见 WDOC-Q-05（断言强度） |
| 10 | 否 | "文本核对加工具 advisory" | 没有点名工具、mode 或 token（WDOC-Q-04） |
| 11 | 能 | parity 用例：schema 与 evaluator 都判 KOS3403 | 无。注意 `t1-t5` 下省略 `pr_ref` 键在现行代码中已经无效（`kos_workspace.py:662-663` 四键都必填，schema 的 `pr_ref` 也是四键 required），所以这是回归保护 |
| 12 | 能，但没有区分力 | `--consistency` 在 `rows: []` 下本来就不要求；现行 `--discover-prefix`（`:318-388`）只列出存在的 ref，合并后已删除的 ref 本来就不报 | 在 `014fea1d` 上也会通过（Info-4） |
| 13 | 能 | 对 `run`（`observe_live` 直接调用模块级 `run`，不经过 `LiveObserver`）做 monkeypatch，注入 ls-remote 与 PR 查询的结果 | 缺两种情形：多条 open PR、单条 open PR 但 sha 不等（WDOC-Q-02）；PR 查询的 raw sha256 也没有说明是否记录 |

另外，T3 的新语义、`--query-prs`、事件 kind `branch_absent`、3.7"记录 PR 报 advisory"都没有对应的 V-WDOC（WDOC-Q-04、-11）。

## 4. S1 History 中的 W0 事实（重点 3，只用 GitHub GET）

响应体保存在 `tmp-wdoc4q/gh/`，sha256 为：pr51 `84fd9d6b…`、events `3a817f27…`、check-runs `2c613dbc…`、activity `2e9de21c…`、pulls?head `a962007d…`。

| WD 7.5 项 | GET 结果 | 一致 |
|---|---|---|
| #51，head `kos-workspace-002/w0-founding`，base `main` `bedee83…`，15 个新增文件 | `pulls/51`：head.ref 相同，base.sha `bedee83cd65dee5148d6475b5f971de183adf097`，`changed_files` 15，`deletions` 0；本地 `git diff --name-status bedee83 014fea1d` 是 15 个 `A`；`pulls?head=…&state=all` 恰好 1 条；`pulls?base=…` 为 0 条 | 是 |
| `H` = `fc1fda11…` | `head.sha` = `fc1fda111889dcd6b83e2de4ebae105882a7fc0d` | 是 |
| squash `014fea1d…`，`merged_at` 17:38:31+08:00，tree `4cff770d…` | `merged: true`，`merge_commit_sha` 一致，`merged_at` `2026-10-16T09:38:31Z` = 17:38:31 +08:00；`git rev-parse 014fea1d^{tree}` 与 `fc1fda11^{tree}` 都是 `4cff770d300470e598e5e82078820fc2e7460e94` | 是 |
| CI run `38880710541`，3.10/3.12 success | `commits/H/check-runs`：`tests (3.10)`、`tests (3.12)` 为 success，run 38880710541；另有 GitGuardian success（共 3 条） | 是 |
| 分支 404、`head_ref_deleted` 17:38:34、activity 17:38:33，`before` = `H` | `git/ref/heads/kos-workspace-002/w0-founding` 返回 HTTP 404；events 中 `head_ref_deleted` 为 `09:38:34Z`（17:38:34 +08:00）；`activity?activity_type=branch_deletion&ref=refs/heads/kos-workspace-002/w0-founding` 中 `before` = `fc1fda11…`，`after` 为全 0，`09:38:33Z`（17:38:33 +08:00）；`ls-remote 'refs/heads/kos-workspace-002/*'` 为空 | 是 |
| 确认文件 8278 B `5b88c712…`，原话 1588 B `c91f21b1…` | box 文件字节与 sha 一致；`014fea1d` 中 `docs/product-decisions/human-seen/2026-10-16-1615-KW002-CF-confirmation.md` 为 8278 B | 是 |
| H-check 报告 16712 B `166e3df4…` | 一致 | 是 |
| 3 个 tar 的字节与 sha | 61440 `944d595c…`、81920 `e4a15098…`、92160 `97520f7d…` | 是 |
| `main` 未受保护 | `branches/main` `protected: false` | 是 |

## 5. WD-3 合并条款的机械可执行性（重点 4）

- **变量：** `<N>`、`H`、`R` 的定义清楚（WA:13、:63、:69）。但 Decision 落库字节里还有一个没有声明的尖括号记号 `<base.sha>`（WA:72，见 WDOC-Q-07）。
- **合并命令：** `gh pr merge <N> --repo shchnk1103/kos-agent-kit --squash --delete-branch --match-head-commit H`（WA:81）可以直接执行。box 上是 `gh version 2.46.0`，与 W0 合并时同一版本，W0 的结果（`head_ref_deleted`，activity `before` = `H`）证明这个组合可用。在 clone 外运行、只删远端、本地分支列入 W1 盘点，这个设计合理。
- **前置条件 1、2、4、8：** 都可以用 GET 或 `git` 机械判定。第 4 项的 `git merge-base --is-ancestor` 需要本地已有 `H` 和 base 的对象（例如 `git fetch origin refs/pull/<N>/head`），建议写明。第 8 项与 3.4(iv) 的重试和回退不一致（WDOC-Q-08）。
- **前置条件 5：** `git diff --name-status R H` 的核对是精确的。但 `origin/main...H` "只涉及 AUTH `scope` 所列的文件"（WA:78）不能机械判定，因为 scope 是按类别写的散文，还含"including fail-closed fixes revealed by tests"（WA:116），不像 W0 那样有一份精确文件清单（WDOC-Q-01）。
- **前置条件 6：** 期望值有一部分要在 `H` 上实测后才确定（WD:150），因此"全部达到期望"有一部分是自定义的（WDOC-Q-09）。
- **判定：** 除前置条件 5 第 5 小项和前置条件 6 的部分期望之外，WD-3 可以机械执行。

## 6. Codex 段落（重点 5）

Human 原话：「Codex设等待时间这个是否可以取消？因为这个功能目前会消耗我的Codex额度，我已经关闭了，你可以保留一个记录，后续我如果额度充裕的话再开启吧。其他都从默认来吧」。

逐项对照 WD:152-154、WA:84、WA:139、WA:154：

- 自动审阅已关闭，原因是额度：一致。
- 合并不等待 Codex，不发 `@codex review`：一致。
- PR 描述写「未经 Codex 审阅（已关闭）」：一致。
- 重新开启由 Human 决定；加回 merge 条款要经过 revision 或 Decision：一致（"保留一个记录"由这一段和恢复模板 `disposition.md:62-67` 承担，该文件在 `014fea1d` 中存在，62-67 行就是 M-3 第 3 项）。
- WA 中没有残留的 Codex 前置条件，确认原话写明"不含 Codex 核对"。

**判定：一致。** 小缺口：Human 在自己的账户里重新开启 Codex 后，如果 PR 上自动出现了 Codex 评论，该怎么处理没有写（Info-5）。

## 7. Rev 3 → Rev 4 diff（重点 6）

- hunk 数：WD 5、WA 4（`diff -U3`），与变更清单相同。
- WD 的 5 个 hunk 分别是：页首/基线、§2、§3.4、§5/§6、§7–§11。变更清单 WD 1–10 项逐一能在 diff 中找到对应改动。diff 中没有清单之外的改动，§3.1–3.3、3.5–3.9 和 §4 都没有变。
- WA 基本重写，清单 WA 1–6 项都在正文中找到；dry-run 小节的声明经第 2 节复现。
- 清单中引用的 `W0Rc-*`（Architecture 的发现编号）：本 lane 只核对了 Architecture 报告的 hash，没有读内容，所以无法核对这些编号的原意。
- 行号复核（WD:5 说按 `014fea1d` 逐条复核过）：`ops/workspace-resources.md:64、96-97、101、105、218-220、222、224-240`，`ops/kos-2.1-operational-maturity.md:23-25`，`ops/planning-lifecycle.md:45-46、83-86、88`，两个模板的 :27/:33/:131，`kos_workspace.py:618、660-670、733-746、1718-1728`，`test_kos_workspace_schemas.py:136`，`test_kos_ledger_archive.py:809-835`，`KOS-WORKSPACE-001.md:1098-1100`：全部正确。唯一偏差是 `LiveObserver` 的 class 定义在 :1173，WD:86 写的是 :1176-1205（:1176 是 `__init__`），见 Info-1。

## 8. 发现

| ID | 严重性 | 位置 | 内容 | 建议 |
|---|---|---|---|---|
| WDOC-Q-01 | Medium | WA:78、WA:116、WD:150 | 前置条件 5 要求 `git diff --name-status origin/main...H` 只涉及 AUTH `scope` 所列的文件。但 scope 是按类别写的散文，还有"including fail-closed fixes revealed by tests"这种开放项，没有可以逐行比较的路径集合。W0 时有精确的 15 个文件清单，这里退化成了人工判断 | 在 S1 打开 PR 时，把 `origin/main...R` 的 name-status 全文作为冻结清单写进 PR 描述，并由两份实现审阅报告逐条确认；`H` 必须等于这份清单加上 `docs/reviews/` 下的两份报告。或者在 scope 中列出固定路径（ops 5 个、templates 2 个、schema 1 个、scripts 2 个、点名的测试文件、CHANGELOG、记录 4 个、human-seen 2 个、reviews 5 个），只把"测试暴露的修复"限制在这些路径之内 |
| WDOC-Q-02 | Medium | WD:95、WD:120 | `w-doc-1` 下 `--discover-prefix` 只定义了 3 种情形：恰好 1 条 open PR 且 sha 相等、没有 open PR、查询失败。有 2 条以上 open PR，或只有 1 条但 `head.sha` 与 ref 的 sha 不等（推送竞态、陈旧响应）时怎么处理没有写。实现时如果落进 `open_pr_head`，就会把未经核对的 ref 当成良性项 | 写明 fail-closed：这两种情形都报 `resource_unregistered`（或新增一个不匹配 token，退出非 0）。V-WDOC-13 增加 (d) 多条 open PR、(e) sha 不等；PR 查询的响应也按 `LiveObserver` 的做法记录 raw sha256 |
| WDOC-Q-03 | Medium | WD:51、WD:94、WD:109-110 | T2（`w-doc-1`）要求按 head 分支名检查合并后 24h 内分支不存在，并且"不依赖台账行"。但没有定义 `--timeliness` 从哪里得到需要检查的未登记 head 集合（现行 CLI 只有 `--events`/`--observations`），所以 V-WDOC-2/3 无法写成确定的 fixture | 明确输入来源，例如 events 文件中每个已合并工作 PR 的 `merged` 与 `branch_absent` 事件（包含 PR 号、head 名和时刻），或者用 `pulls?state=closed&base=main` 按分支前缀查询；同时写明 24h 边界用例 |
| WDOC-Q-04 | Medium | WD:71、WD:117 | 两处声称由工具 advisory 执行的规则，没有写明工具、mode、token，也没有测试：3.7 的"记录 PR 一律视为违规，`kos-plan-check` 报 advisory"没有对应的 V-WDOC，第 5 节也没有登记 token；V-WDOC-10 的"工具 advisory"同样没有点名 | 要么点名 mode 和 token（登记进 `contract-registry`），并补对应的 V-WDOC；要么把这两处改为文本审阅项，删掉"工具 advisory"的说法 |
| WDOC-Q-05 | Low | WD:102、WD:186 | V-ARC-12 改为从台账推导期望集合后，原测试对 001 数据的钉扎（固定 17 个 RES id）就没有了。001 中一行被误改成 `released`，或新增了一行 `live`，测试仍会通过，所以"不弱于原断言"这个说法不严格成立 | 加一个子集守卫：live 集合 ⊆ 原 17 个 id 且非空。这样 W6 删除遗留分支时不需要改测试，新增或复活的 live 行仍会被拦下。同时把措辞改成"对新增不弱，对减少由 001 History 追加更正审阅" |
| WDOC-Q-06 | Low | WD:131 | 7.1 列出的 `phase_docs` 键漏了 schema 必填的 `phase`（`kos-planning-v1` 的 `phase_doc.required`）。照字面写会得到 KOS3403，exit 2（N5 复现）。`kos.resource-ledger` 的 `version` 也没有写；dry-run 的 KOS3418 ×3 意味着用的是 `"1.0-proposed"` | 补上 `phase: "W-DOC"` 与 `version: "1.0-proposed"` |
| WDOC-Q-07 | Low | WA:72（Decision 落库字节）、WA:13、WA:63 | 落库字节中有尖括号记号 `<base.sha>`，但它不在声明的命令变量（`<N>`、`H`、`R`、`<o>`、`<r>`）之内。按 W0 的做法用占位扫描时，它会被误判为残留占位 | 在 WA:13 和 :63 中声明它，或改写为 `B`（"上一步 GET 的 `base.sha`"） |
| WDOC-Q-08 | Low | WD:43、WD:86、WA:82 | 3.4(iv) 写"按第四节……的查询与重试方式"，但 WD 第 4 节没有讲重试，讲重试的是 `ops/workspace-resources.md` 第四节 :218-220，指代有歧义。WA 第 8 项又省略了重试和"事后 SHA 不可验证"的回退，只写"任一不符就停止"，所以 activity 有延迟时会误停。WD:86 也没有给出 activity 的具体端点 | WA 第 8 项明确引用 `ops/workspace-resources.md:218-220`（24h 内至少间隔 5 分钟重试一次，仍查不到就写"事后 SHA 不可验证"，`before` 不等于 `H` 才停止）。端点写为 `repos/<o>/<r>/activity?activity_type=branch_deletion&ref=refs/heads/<branch>`（本 lane 对 PR #51 实测可用） |
| WDOC-Q-09 | Low | WD:150、WA:80 | 前置条件 6 的台账期望只写了"不再报 KOS3113"，精确列表"在 `H` 上实测"，测试数是"386 加新增用例"，都没有事先钉定，所以只读核对无法独立判断是否达标 | 写明 `H` 上的期望：`--consistency` 与 `--closeout` exit 0，诊断恰好为 KOS3418 ×3（或写出确切列表）；`--lifecycle` 同上；测试总数等于 386 加上 `R` 时 PR 描述中写明的新增数 |
| WDOC-Q-10 | Low | WD:115、WD:51 | V-WDOC-8 的对象（"写回或定稿 PR"）与 `w-doc-1` 的 T2 相冲突：W1 的第一个工作 PR 本身就是定稿 PR，它要受 T2 的 `branch_absent` 检查；例外名单 PR 按 3.6 由 reconcile 覆盖 | 把对象限定为例外名单 PR（3.7 第 1–4 类），期望写成"没有 T2/T3 到期条目，合并后仍存在时由 `--discover-prefix` 报告"，与 V-WDOC-7 对齐 |
| WDOC-Q-11 | Low | WD:88、WD:94-95 | 有几项没有测试：T3 的新语义（下一个工作 PR merge 之前要有 reconcile）、`--query-prs`、事件 kind `branch_absent`。未登记 head 的派生值只写进 History 正文，`--closeout` 无法核对，所以"closeout 必须定稿"对这类 head 不由工具强制 | 补 V-WDOC-14/15（T3、`--query-prs`）。对未登记 head，或者规定一个结构化落点（例如 envelope 中的派生事实数组），或者写明这一项只做文本审阅 |
| Info-1 | Info | WD:86 | `LiveObserver` 的 class 定义在 `kos_ledger_check.py:1173`，不是 :1176 | 改成 :1173-1205 |
| Info-2 | Info | WD:108 | 在非 git 的导出上，001 的 `--consistency` exit 1，KOS3123 ×15（RES-8..22）。这是 V-ARC-12 docstring 中写明的回退路径，不是回归 | V-WDOC-1 要固定 `--git-dir`/`--default-branch` 的取法 |
| Info-3 | Info | 变更清单:65 | 带 `carrier_rules` 时，`kos_validate` 本身 exit 0，只报 KOS2006；KOS3403 来自 plan_check 和 ledger_check。与"schema/evaluator 必须与记录同一 PR 落库"的结论一致 | 无 |
| Info-4 | Info | WD:119 | V-WDOC-12 在 `014fea1d` 上也会通过，是回归保护，真正有区分力的是 V-WDOC-13(a) | 在表中标明它是回归项 |
| Info-5 | Info | WD:154、WA:84 | Human 在自己账户中重新开启 Codex 后，如果 PR 上自动出现 Codex 评论，处理方式没有写 | 加一句：记入 PR 描述，不构成前置条件，除非后续 revision 改变 |

基线 sha：所有行号都相对于 `014fea1d7f74b9cf7125027f1327b83dd8dc14c8`（ops/scripts/tests/schemas/templates）以及上表中的 WD/WA sha。

## 9. 开放问题意见

1. **W0Rb-04：改工具（`open_pr_head`，默认）还是只改 V-WDOC-12？** 支持默认的改工具。如果只改 V-WDOC-12，S1 和以后每个工作 PR 打开期间，handoff 和 `phase_exit` 时点的 reconcile 都会报 `resource_unregistered`（exit 1）。这是已知的误报，会削弱 reconcile 作为门禁的价值。前提是先补上 WDOC-Q-02 的 fail-closed 情形，并让 PR 查询记录 raw sha256。改动范围仍在 `--discover-prefix` 的 `w-doc-1` 分支内，`t1-t5` 下的输出与修订前相同（V-WDOC-13 末句），风险可控。
2. **S1 是否落库 WA 原字节、确认文件、H-check 报告（默认：落库）？** 同意落库。三者都已在 AUTH `scope` 中点名（WA:116）；本 lane 的 H-check 报告现在仍是 16712 B、`166e3df4…`，可以按原字节落库。原话文件保持 box-only，与 W0 的做法一致。建议在前置条件 5 中把这三者的 sha 列入冻结清单（见 WDOC-Q-01）。
3. **两轮审阅（phase doc 正式审阅加 S1 实现审阅）是否合适？** 合适，再加上合并前对最终 `H` 的一次只读核对，与 W0 的结构相同。缺口在于：如果实现审阅提出需要改代码的条件，`R` 会变，WD:148 只允许 `R..H` 新增报告。建议写明修复后由两条 lane 对 `R1..R2` 做 diff-only 复审，报告同样落入 `docs/reviews/`，避免整轮重来，也避免在没有规则的情况下临时处理。
4. **其他：**
   - WDOC-Q-03 与 WDOC-Q-04 应在 S1 编码之前定下来，否则两条实现 lane 会各自补完规则。
   - `expires_at` 2026-12-31 与 001 相同，没有异议。
   - D 节确认原话的 sha 依赖关系无环：WA 不含自身和报告的 sha，报告引用 WD/WA 的 sha，确认文件引用三者。

## 10. 副作用与临时目录

- 只做了只读操作：`git fetch` / `ls-remote` / `archive`（在本 lane 的 clone 中执行，`git status --porcelain` 为空），以及 GitHub GET（共用账户 `shchnk1103`）。没有提交、推送、PR、评论或任何 GitHub 写入。没有接受任何 Decision，也没有签发或消费任何 AUTH。没有碰 `/workspace/kw001/kos-agent-kit`、`/workspace/kw001/kw002-work`、`/workspace/kw001/wbrlg-audit/kos-agent-kit`，也没有碰 `/workspace/kos-ws-002-review/wdoc4`（不是本 lane 的目录）。没有安装任何东西。所有 Python 都用 `python3 -B`、`PYTHONDONTWRITEBYTECODE=1`、`TMPDIR=/dev/shm/kq-wdoc4q/tmp`，事后检查没有 `__pycache__` 或 `.pyc`。
- 按要求**保留**的临时目录：
  - `/dev/shm/kq-wdoc4q/`：`s1`、`n-pd1`、`n-carrier`、`n-kindfile`、`n-noledgersec`、`n-nophase`、`n-noledger`、`root-s1`、`root-n-carrier`、`tmp`
  - `/workspace/kos-ws-002-review/tmp-wdoc4q/`：`bin/`（s1sim.py、runchk.py）、`out/`（各次运行的原始输出和 run.sh 日志）、`gh/`（GET 响应体）、`main/`（`014fea1d` 导出，`tests/run.sh` 在这里运行）、`tar/`（Rev 4 tar 解包）
- 本报告是唯一写入的交付文件。

**待授权**：本报告只是审阅意见。W-DOC Decision 的接受、AUTH-KOS-WORKSPACE-002-WDOC 的签发和 S1 的开工，都需要 Human 按 WA D 节逐字确认；条件 WDOC-Q-01..04 由 Rev 5 处理，或由 Human 裁定接受。没有 Blocker。
