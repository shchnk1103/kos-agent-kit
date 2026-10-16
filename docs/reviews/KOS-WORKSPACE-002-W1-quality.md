# KOS-WORKSPACE-002 W1 Rev 1 正式审阅（Quality lane）

- 审阅对象（已自行核验）：
  - phase doc `/workspace/kw001/human-seen/2026-10-16-2157-KW002-W1-rev1.md`：18595 B，sha256 `54b201096575e7947b4e8d9db756b14205a78df263959749e4685e055e9394b4`，git blob `86c62b2befcaeac33a48752840a77ed0c7d38cfe`；
  - WA `/workspace/kw001/human-seen/2026-10-16-2157-KW002-W1-WA-rev1.md`：9480 B，sha256 `908cda3a8da33a074939e8fea66368444088fa81fcdce78f19656ede296b9c2e`；
  - 附件 `/workspace/kw001/human-seen/2026-10-16-2203-KW002-Human-quotes-2130-2136.md`：451 B，sha256 `6b659eb1be26c56113c9ba53516cd977a3c1ab73fdc4fc075ff13513543125bd`。
- 基线：`main` = `74e5035fcc8bacc54079d391b81323b869bcf70a`（`git fetch` 与 GET `branches/main` 一致；PR #52 `merged: true`，`merge_commit_sha` 相同）。下文行号：phase doc 记作 W1:n，WA 记作 WA:n；仓库文件行号都按 `74e5035f`。
- 审阅时刻：2026-10-16 22:02–22:20 +08:00。这是 W1 唯一的正式审阅，两份新文档全文阅读；W-DOC 已定规则只核对引用。
- 方式：只读。GitHub 只用 GET 与 `git fetch`；没有 commit、push、评论、review、merge 或 rerun；没有接受 Decision，没有签发或消费 AUTH；没有安装，没有改 git 配置；没有删除任何文件或目录。dry-run 中的提交都是一次性 scratch clone 内的本地提交，从未 push。没有对真实共享目录运行盘点工具（工具尚不存在），`kos_cleanup` dry-run 只在 scratch 中运行。
- 独立性：本 lane 没有阅读任何 Architecture Reviewer 的输出。phase doc W1:32 中 WDOCS1-A-01..07 与偏差 2–7 的裁定无法由本 lane 核对，只核对了其报告 sha256 与 W-DOC S1 最终 H 核对中记下的值一致。
- 共享说明：box 与 gh 账户 `shchnk1103` 由本 Human 的全部 agent 共享（含 Engineer 与 Architecture lane）。

## 1. 结论

**Pass with conditions。** 需要 Rev 2（差异核对即可）。条件是 W1R1-Q-01 至 Q-06 在 Human 确认之前修正；它们都只改文字，不涉及已定规则。其余为 Low / Info，可按收敛标准记入 History。

- 参考 dry-run 在 `74e5035f` 的 scratch 副本上复现：6.4 的钉定期望中，scratch-root 校验、`--consistency`、`--closeout`（exit 1，恰好 1 条 KOS3101 `$.rows[RES-1]`，#51、#52 都 `match`）、`--assignment-diff`（exit 0，KOS3418 ×3，WDOC AUTH 为 `M` 且是字段级规则）、标题核对、围栏计数、`bash tests/run.sh` 412 OK 全部成立；**`--lifecycle` 的“三项 bound”不成立**（只有 W1 phase doc 与 plan 两项，见 Q-01）。
- 第 2 节对 A-03 / WDOCS1-Q-01 的说法经实测成立：写入第二项（#52，`pr` 不同）后 `--closeout` 与 `--consistency` 都 exit 0，两项都 `match`；同一 `pr` 的重复项仍被静默折叠，但 W1 不写重复项。
- 第 2 节表中 GitHub 事实逐项 GET 核对一致。
- V-W1-1 的快照方法做了负对照：它抓得到内容改写、index 刷新写与 `__pycache__`，但抓不到临时文件的创建并删除、chmod 后复原、无权限目录内写入、经 symlink 写到快照外、xattr（Q-03）。

## 2. 发现

| ID | 严重度 | 位置 | 内容 | 建议 | 标签 |
|---|---|---|---|---|---|
| W1R1-Q-01 | Medium | W1:133，W1:143；`scripts/kos_plan_check.py:302` | 6.4 钉定 `--lifecycle` 中“W-DOC phase doc、W1 phase doc 与 plan 三项都为 `bound`”。`kos_plan_check` 只绑定 `decision_ref` 等于当前 AUTH `decision_source` 的 `phase_docs` 项，W-DOC phase doc 的 `decision_ref` 是 `PD-KOS-WORKSPACE-002-PHASE-WDOC`，永远不会出现在 W1 AUTH 的绑定中。本 lane 复现只有两项 `bound`。W1:143 称参考 dry-run“与上述期望相同”，与此不符。按 6.4 末句，`R` 上不符就要停止并出新 revision，所以现在不改，实现阶段必然触发一次停止 | 改为“W1 phase doc 与 plan 两项都为 `bound`，AUTH 链 exit 0；W-DOC phase doc 仍列在 `phase_docs`，不在当前绑定中”，并更正 W1:143 的 dry-run 陈述 | 必须确认前修 |
| W1R1-Q-02 | Medium | WA:49-54；对照 `docs/product-decisions/KOS-WORKSPACE-002-phase-WDOC-approval.md:52-67` | W1-3 写“同 WD-3 第 1–8 项，只做以下替换”，替换只列了 `<branch>`、第 5 项与第 3 项。但 WD-3 正文多处写的是 W-DOC 的字面值而不是 `<branch>`：第 4 项 `pulls?head=…:kos-workspace-002/wdoc-s1` 与 `base=kos-workspace-002/wdoc-s1`；第 8 项 `refs/heads/kos-workspace-002/wdoc-s1`；第 6 项“phase doc 7.3 的检查”（其期望是 exit 1 加 KOS3302，与 W1 的 exit 0 相反）；第 3 项“随 W1 的第一个工作 PR”应为 W2；第 7 项“列入 W1 盘点”。W1-3 是合并与删除分支这一不可逆动作的授权，字面不一致会让前置条件无法逐字执行 | 在 W1-3 中逐项写出第 3、4、6、7、8 项的替换（或给出完整正文），并写明第 5 项被整体替换后仍保留“`git diff --name-status R H` 只有实现审阅报告的 `A`”与冻结清单核对（W1:131 已引用 WD 7.3 第 1–4 项，但 WD-3 第 5 项的对应句被整体替换掉了） | 必须确认前修 |
| W1R1-Q-03 | Medium | W1:62，W1:79，W1:87 | V-W1-1 / V-W1-9 的快照字段 `(relpath, mode, size, mtime_ns, ino, link target, sha256)` 不足以证明“不写任何文件、不创建临时文件”。本 lane 的负对照（第 5.4 节）：box 的 ext 文件系统时间戳粒度为 4 ms，fixture 建好后立即运行时，子目录内创建再删除临时文件、chmod 后复原都不改变快照；无权限目录内的写入、经 symlink 写到快照根之外的目标、xattr 也都抓不到。内容改写（即使复原 mtime）、未加 `--no-optional-locks` 的 `git status` 刷新 index、不带 `-B` 运行 Python 写 `__pycache__` 能抓到 | V-W1-1 增加：(1) 快照前把 fixture 全部路径的时间戳 `os.utime` 到固定的过去时刻，并等待超过时间戳粒度后再取“前”快照；(2) 记录 `st_ctime_ns`；(3) symlink 的外部目标放在另一个也取快照的目录；(4) 无权限目录用例在 euid 为 0 时跳过或改判，并断言测试以非 root 运行；(5) 另加进程内审计：用 `sys.addaudithook` 拦截以写方式打开、`os.mkdir`、`os.remove`、`os.rename`、`os.chmod`、`os.utime`、`tempfile` 等事件，并记录全部子进程 argv（只允许已列出的 git 子命令与不含 `--apply` 的 `kos_cleanup`） | 必须确认前修 |
| W1R1-Q-04 | Medium | W1:79；WA:82（exclusions `worktree`）；W1:127（同 WD 7.2“不建 worktree”）；先例 `tests/test_kos_cleanup.py:11` | V-W1-1 要求 fixture 含 linked worktree 与 prunable worktree。既有测试为遵守“不建 worktree”，对 linked worktree 用的是假 git runner（`test_kos_cleanup.py:11`、:521）。W1 若在测试中运行真实 `git worktree add`，就与 AUTH exclusions 的 `worktree` 及硬规则冲突；若用假 runner，V-W1-1 对真实 git 的树不变证明就不成立 | Rev 2 写明二选一：Human 明确允许测试在临时目录内运行 `git worktree add`（只限测试 fixture）；或 fixture 手工构造 `.git/worktrees/<name>/`（`gitdir`、`HEAD`、`commondir`）与工作树中的 `.git` 文件，prunable 用 `gitdir` 指向不存在路径的管理目录，由真实 `git worktree list --porcelain` 读取 | 必须确认前修 |
| W1R1-Q-05 | Medium | W1:55，W1:65 | “已登记的 locator 标为 `attribution: task`”与“已登记的路径类行给 `kos_cleanup` dry-run 结论”都没有限定 Assignment。工具读取全部台账（W1:46），001 的 RES-1 是 `live` 的 clone `/workspace/kw001/kos-agent-kit`（001 已 `closed`）。照字面，它会被标为 task，并对它运行 `kos_cleanup` dry-run；该 dry-run 对 clone 行会在目标内运行 `git status`、`git stash list` 与 `lsof +D` 等探测（`scripts/kos_cleanup.py:114-119`、:176、:319）。这个目录不属于 002，共享 box 上也有其他 lane 明确不得触碰它 | 写明：`attribution: task` 只限 002 的行与 002 task root；其他 Assignment 的已登记行分类为 `registered`（带 `assignment`），但按 `report_only` 处理；`kos_cleanup` 只以 `KOS-WORKSPACE-002` 调用 | 必须确认前修 |
| W1R1-Q-06 | Low | W1:71-72 | RES-1 的写法有几处照字面会失败：`review_by` 写作日期 `2026-12-31`，schema 要求 date-time；`retention: keep` 必填 `reason`，文中没有；行的 `owner_lane` 与 `owner` 没有规定，若不以 `KOS-WORKSPACE-002/` 开头，`kos_cleanup` 报 `other_task`（实测 KOS3110）；表行要求“与 envelope 同步”，但现有表头没有 `created_at_source` 列，节内必须声明“省略的列：`created_at_source`”，`baseline` 写全长 SHA，`retention` 列写 class 投影，否则 `--consistency` 报 KOS3112 / KOS3111（实测）。6.4 能拦住其中的 schema 与表错误，但拦不住 `other_task` | 在第 4 节写全 RES-1 的值：`owner_lane` / `owner` 为 `KOS-WORKSPACE-002/executor`，retention `{"class":"keep","owner":…,"reason":…,"review_by":"2026-12-31T23:59:59+08:00"}`；`created_at` 取哪个 reflog（`logs/HEAD` 第一条）及换算为 `+08:00`；`baseline` 为 `74e5035f…` 全长；并钉定 Resource Ledger 节的新文本（同 WD 7.1 钉 293 B 的做法） | 必须确认前修 |
| W1R1-Q-07 | Low | W1:55，W1:59 | `kos_cleanup` 子进程的边界没写清：dry-run 有跳过项时 exit 1 是常态；task root 不存在（W1:149 预期 `absent`）时报 `tool_unavailable` KOS3517（实测）；RES-1 为 keep，结论是 `keep_row`；`kos_cleanup` 自己的 git 命令只带 `--no-optional-locks`，不带 `gc.auto=0` 与 `core.fsmonitor=false`，并会运行 `git status`，所以 W1:59 的“不跑 status”只对工具自身成立 | 写明 exit 码映射、task root 缺失时的处理（不传或记录 `tool_unavailable`）、子进程以 `sys.executable -B` 启动并清除 `GIT_*`；把 W1:59 的适用范围写成“工具自身的 git 命令” | 可记入 History / 请 Human 接受 |
| W1R1-Q-08 | Low | W1:59-62 | 只读保证的其他缺口：git 选项必须放在子命令之前（`git --no-optional-locks -c gc.auto=0 -c core.fsmonitor=false -C <d> <sub>`），放错会报错而不是静默写；继承的 `GIT_DIR`、`GIT_INDEX_FILE` 等可把命令导向别的仓库（`kos_cleanup.scrubbed_environment` 已有先例）；`GIT_TRACE*` 或配置中的 `trace2.*Target` 会让每条 git 命令写日志文件；在线 GET 若经 `gh`，`gh` 可能写自身状态文件；Python 不带 `-B` 会写 `scripts/__pycache__`；目录读取在 `relatime` 下仍可能更新 atime | 写明 argv 形状；清除 `GIT_*`，设 `GIT_CONFIG_NOSYSTEM=1` 或显式关闭 trace2；`GH_NO_UPDATE_NOTIFIER=1`；工具启动时 `sys.dont_write_bytecode = True`；“不写”的范围注明不含内核 atime | 可记入 History / 请 Human 接受 |
| W1R1-Q-09 | Low | W1:52，W1:60，W1:66，W1:151 | `report_only` 写“只给路径名与元数据，不读内容”，但第 4 节要给深度 1 条目的 `size`，对目录意味着递归列目录（读取目录项），等于进入他人目录；`--max-entries` 没有缺省值；`--tmp-root` 同时列 `/dev/shm` 与 `$TMPDIR`，而本 box `TMPDIR=/dev/shm`，会重复 | 写明 `report_only` 目录是否递归计尺寸（建议：只做 `lstat`，尺寸记 `not_measured`，或递归但只用 `lstat`、不读文件、上限 N）；给出 `--max-entries` 缺省值；按 realpath 去重 | 可记入 History / 请 Human 接受 |
| W1R1-Q-10 | Low | W1:156 | 只读复现要求 Quality “按同一命令复现”，同一命令的 `--git-dir` 是 Engineer 的 box clone `/workspace/kw001/kw002-work/kos-agent-kit/.git`。Quality lane 现行的硬规则禁止触碰该目录 | Rev 2 或确认时写明复现方式：Human 单独允许 Quality 对该 clone 只读运行；或 Quality 用自有 clone 作 `--git-dir`、其余参数相同，只比较 roots 与远端分支分类 | 请 Human 接受 |
| W1R1-Q-11 | Low | W1:30-36 | 第 2 节要求 History 逐字写入 Human 21:30 与 21:36 的原话，但没有指明原话的来源文件。附件 `2026-10-16-2203-KW002-Human-quotes-2130-2136.md`（sha256 `6b659eb1…25bd`）是 box-only，不在 6.1 清单中。21:30 原话中的“C-1、C-2”只是编号，其定义（W1:33-34）不是 Human 原话，来源也没有写 | History 写明原话取自该附件及其 sha256（或把附件按原字节加入 6.1 的 human-seen）；C-1、C-2 写明 Human 21:30 当时看到的定义文本及其出处 | 可记入 History / 请 Human 接受 |
| W1R1-Q-12 | Low | W1:75，W1:81，W1:85 | V-W1-3 写“四类”，第 3 节列了五类（漏了 `default`）；V-W1-7 只覆盖 ephemeral 行，而真实运行中 RES-1 为 keep（结论 `keep_row`）；“`kos_workspace_vrows.json` 追加，满足 V-COV-1”与 S1 偏差 2 的事实冲突（V-COV-1 把 `steps` 钉为 60 个 R2 V-ID，只能另开新键） | V-W1-3 改为五类；V-W1-7 加 keep 行与 task root 缺失用例；写明新键名（例如 `w1_steps.S1`）及引用规则测试 | 可记入 History / 请 Human 接受 |
| W1R1-Q-13 | Info | W1:138 | 围栏计数“钉定行数”没有给出数字；路径数取决于 W1 审阅轮次，只能在 `H` 时确定 | 给出公式：6.1 human-seen 与 reviews 路径在 `H` 上展开后的条数；WA `.md.txt` 为 2，其余为 0 | 可记入 History |
| W1R1-Q-14 | Info | W1:119，W1:141 | `responsibilities.executor` 现在只写 W0 与 W-DOC S1，6.4 的 `steps.S1.envelope_fields` 不含 `responsibilities`，所以 W1 S1 不能更新它；`authorization_history` 追加 WDOC 项时没有写 `decision_ref`（dry-run 中取 `PD-KOS-WORKSPACE-002-PHASE-W1`，与 PLAN 项的先例一致） | 要么在 envelope_fields 加 `responsibilities` 并更新执行者文字，要么写明不更新；写明 `decision_ref` | 可记入 History |
| W1R1-Q-15 | Info | W1:180 | Q5 默认只扫 `/workspace/kw001`。box 上还有与 KOS 相关的目录：两条审阅 lane 的 clone 与 scratch（`/workspace/kos-ws-001-review/`、`/workspace/kos-ws-002-review/`，后者含本 lane 为 002 建的多个 clone；按审阅规则从不删除），以及 `/workspace/worktrees/` | 见第 3 节 Q5 | 可记入 History / 请 Human 接受 |

基线 sha：上表仓库行号都取自 `74e5035fcc8bacc54079d391b81323b869bcf70a`；phase doc 与 WA 行号取自上列 sha256 的文件。

## 3. 开放问题 Q1–Q6

| Q | 默认 | 本 lane 意见 | 理由 |
|---|---|---|---|
| Q1 最终 H 核对报告落库 | 落为 `docs/reviews/KOS-WORKSPACE-002-WDOC-S1-finalH-check-quality.md` | 同意 | W0 有先例；该报告 6886 B、sha256 `53f5cc024093a6d6fd6bc4bcb4a4120b9d071cbe7b7ea877cd7fec41c36e1d51`，与 W1:35 一致；没有 kos-record 围栏，没有行尾空白，dry-run 中落库后各检查无新诊断 |
| Q2 A-03 / WDOCS1-Q-01 不在 W1 修 | 记入 History，留给 W3 | 同意 | 实测第二项（不同 `pr`）正常；W1 不写同一 `pr` 的重复项。W3 修复前，审阅仍需逐项核对 `carrier_history` 的 `pr` 唯一 |
| Q3 WDOCS1H-Q-01 在 W1 修 | `Env` 加 `git config gc.auto 0` | 同意，建议加强 | 先例 `tests/test_kos_plan_check.py:124-125` 同时设 `gc.auto 0` 与 `maintenance.auto false`；`Env` 还向 bare origin push，origin 侧也应设置（`gc.auto 0`，或 `receive.autogc false`）。根因没有被证实（本地 10/10 通过），所以 History 应写“降低风险”，不要写“已修复” |
| Q4 `platform_query` 留给后续 | C-1 继续有效 | 同意 | W1 没有保留分支行，RES-1 是 clone 行，不涉及该 method |
| Q5 扫描范围 | 只扫 `/workspace/kw001` 加临时目录，provider root 为空 | 建议改判：另加 `/workspace/kos-ws-002-review` 与 `/workspace/kos-ws-001-review` 为 `report_only` 扫描根（深度 1，只做 `lstat`） | 这两处是 001 / 002 审阅 lane 在本 box 上的 clone 与 scratch，属于“看见全部资源”的范围，而且按审阅规则只增不删，会持续增长；只取深度 1 元数据，触及面很小。需要说明的是 `kos-ws-002-review` 是本 lane 自己的目录。`/workspace/worktrees/` 与 Universe Keyboard 相关目录不属于 Kit，可以不扫，但宜在 summary 中注明未扫 |
| Q6 合并时删除本 PR head 不算违反零删除 | 不算 | 同意 | W-DOC 已批准 `w-doc-1` 合并规则；删除对象不是盘点资源；W1-3 单独授权（Q-02 修正后） |

## 4. 第 2 节事实与引用核对

- 2026-10-16 22:07–22:13 +08:00 GET：PR #52 `commits` 2、`changed_files` 37、`merged_at` 2026-10-16T13:42:20Z（21:42:20 +08:00），head `ede98212…`，base `014fea1d…`；`74e5035f` 与 `H` 的 tree 都是 `2a39a7a6228b7b0de7f4058708e44fcbd7cc3a01`；push run `38909918409`（event `push`，head `74e5035f`）success，jobs `117002854860`（3.12）与 `117002856606`（3.10）success；`branches/kos-workspace-002%2Fwdoc-s1` 404；activity `46721827176` 13:42:21Z（21:42:21 +08:00），`before` = `H`；`head_ref_deleted` 13:42:22Z。
- `--closeout` 派生的 #52 raw sha256：events `0e8b45ae…cf80`、activity `8f287103…e63e` 与 W1:24 相同；pull 为 `164ae76d…24ed`（W1:24 为 `42f9385b…d149`），符合 W1:24“只记录，不比较”。
- 附件原话与文档：W1:21“Human 21:36 授权重跑一次”与附件 21:36 条一致（本 lane 的最终 H 核对记录 attempt 2 于 21:37:06 +08:00 开始）；W1:32 所列两份报告 sha 与附件 21:30 条的前后缀一致；本 lane 报告的 WDOCS1-Q-01..07 与偏差 1–9 与 W1:32 一致。
- 引用：`scripts/kos_ledger_check.py:1678`、`ops/planning-lifecycle.md` 第五节、WD §4 / §8 / 7.1–7.4、WD-3 / WD-4、plan W1 行与 Expected resources、Assignment 的 Q8 都存在且含义相符；plan sha256 `1958fbae…0ff0` 与基线文件一致；WA 中 phase doc 的 sha256 与 git blob 与输入文件一致。

## 5. 复现

所有命令在 `/workspace/kos-ws-002-review/tmp-w1r1q/` 下运行，`python3 -B`，`PYTHONDONTWRITEBYTECODE=1`，`TMPDIR=/dev/shm` 只放临时文件。`m` 是从本 lane 自有仓库 `/workspace/kos-ws-001-review/repo` 克隆、checkout 到 `74e5035f` 的副本。

### 5.1 参考 dry-run（6.4 的期望）

- 构造（`bin/dry.py`，副本 `dry3`，3 个本地提交，2026-10-16T22:07:40+08:00）：
  - 提交 1（W-DOC closeout）：`carrier_history` 追加 #52（W1:18-24 的值）；WDOC AUTH 只改 `status`、`updated_at`、`consumption_state`、镜像行并追加说明；Gates 中 W-DOC 期限行标已满足；History 替身；最终 H 核对报告按原字节落库；
  - 提交 2（W1 记录）：phase doc 原字节、WA 以 `.md.txt` 原字节、按 WA BEGIN/END 落库的 Decision 与 AUTH（只替换 3 种占位，原话用替身）、确认文件与两份正式审阅报告的替身；Assignment `current_phase`、`authorization_refs`、`phase_docs` 追加 W1、`authorization_history` 追加 WDOC、Gates 追加 W1 期限行、Current Status 与 Authorization frontier 同步；
  - 提交 4（工具提交 3 尚不存在）：RES-1 与表行（按 Q-06 的修正写法）及 History 替身。
- allowlist 按 W1:141 构造（`w1-allowlist.json`，在 clone 之外）。`<as-of>` 为运行时刻，`RR` 同 WD 7.3。

| 检查 | 6.4 期望 | 结果（`dry3`） |
|---|---|---|
| scratch-root `kos_validate` | `[KOS2006]` | exit 0，`pass`，`[KOS2006]`（002 记录 8 份） |
| `--lifecycle --accept-proposed` | exit 0，KOS3418 ×3，三项 `bound` | exit 0，KOS3418 ×3，AUTH 链 exit 0；**只有 W1 phase doc 与 plan 两项 `bound`**（Q-01）；不加 `--accept-proposed` 时 exit 2（KOS3402 ×3） |
| `--consistency` | exit 0，KOS3418 ×3 | 相同 |
| `--closeout`（在线 GET） | exit 1，KOS3418 ×3 + 恰好 1 条 KOS3101 `$.rows[RES-1]`；#51、#52 `match` | 相同：KOS3101 `state 'live' does not satisfy the closeout gate`；carriers `[(51, closed), (52, closed)]`，`carrier_history` `[(51, match), (52, match)]`；“本 PR open”在 scratch 中无法模拟 |
| `--assignment-diff --step S1 --allowlist … --base 74e5035f --head HEAD` | exit 0，KOS3418 ×3；WDOC AUTH `M`，字段级规则 | 相同：`rule: PL section 5 AUTH lifecycle transition (field-level)` |
| 标题核对（`LC_ALL=C`） | 集合与 `B` 相同 | `uniq -d`、`comm -23`、`comm -13` 都为空 |
| 围栏计数（`set -o pipefail`、`shopt -s nullglob`） | 钉定行数 | 5 个路径：WA `.md.txt` 为 2，确认文件替身、两份审阅替身与最终 H 报告为 0，rc 0；`find docs -name '*KW002-W1-WA-rev*.md'` 为空 |
| `git diff --check` / summary | rc 0 | rc 0，新增文件都是 `create mode 100644` |
| `bash tests/run.sh` | 全绿 | H-01 PASS，`Ran 412 tests`，`OK` |

- 构造过程中的两次失败（保留，未删除）：`dry` 中 WDOC AUTH 的 envelope 被重新排版，不符合字段级规则，弃用；`dry2` 中表行没有声明省略列、`baseline` 写了短 SHA、`retention` 列多写了文字，`--consistency` 报 KOS3112 与 KOS3111 ×2；时间占位晚于提交时刻，`--assignment-diff` 报 KOS3311。这些都是本 lane 构造的问题，但说明 Q-06 所列的写法要求是真实的门槛。

### 5.2 A-03 / WDOCS1-Q-01（第二项）

- `dry3-c1`（`dry3` 回到提交 1）：`--consistency` exit 0，KOS3418 ×3；在线 `--closeout` exit 0，`carrier_history` `[(51, match), (52, match)]`，与 W1:40 一致。
- `dry3-dup`：在 #52 正确项之前插入一条 `head_sha` 错误的 #52 重复项，`--closeout` 仍 exit 0、两项 `match`。重复折叠仍在，只是 W1 不会触发它。

### 5.3 `kos_cleanup` dry-run（scratch，Q-05 至 Q-07）

- `dry3-kc`：RES-1 的 locator 改为 scratch clone `kc-target`，task root 用不存在的 scratch 路径。
- `owner` 为 `Executor (agent 工程师)` 时：`other_task`（KOS3110），exit 1。
- `owner` 改为 `KOS-WORKSPACE-002/executor` 后：RES-1 `keep_row`（KOS3506），另有 `tool_unavailable` KOS3517 `task root scan failed: [Errno 2] …`，exit 1；`commands` 为空。
- `kc-target` 前后快照（1502 条，含 ctime）摘要相同 `5b5f4be4…9d442`。

### 5.4 V-W1-1 快照负对照（`bin/snapnc.py`，`nc-tree`、`nc-tree2`、`nc-gran`）

| 用例 | 文档所述快照能否发现 | 加 ctime | 说明 |
|---|---|---|---|
| 改写内容并复原 mtime | 能 | 能 | sha256 变化 |
| chmod 后复原 | 不能 | 不能 | 同一时间戳刻度内 ctime 也不变 |
| 子目录内创建并删除临时文件 | 不能 | 不能 | 目录 mtime 停在同一 4 ms 刻度 |
| 同上，并复原目录 mtime | 不能 | 不能 | |
| 无权限目录内写入 | 不能 | 不能 | 快照无法列出（以 uid 1000 运行） |
| 经 symlink 写到快照根之外 | 不能 | 不能 | 目标不在快照中 |
| 设置 xattr | 不能 | 不能 | |
| 只读访问（对照） | 未报告 | 未报告 | 正确 |
| 不加 `--no-optional-locks` 的 `git status`（index 的 stat 信息已过期） | 能 | 能 | index 经重命名写入，ino 变化 |
| 加 `--no-optional-locks -c gc.auto=0 -c core.fsmonitor=false` 的 `git status` | 未报告 | 未报告 | 不写 |
| `worktree list --porcelain`、`for-each-ref`、`rev-parse`（带同样选项） | 未报告 | 未报告 | 不写 |
| 不带 `-B` 运行 Python | 能 | 能 | `__pycache__`；只有脚本目录在快照内时才能发现 |
| 带 `-B` | 未报告 | 未报告 | |

- 时间戳粒度：200 次连续创建只得到 2 个不同的 mtime，最小步长 4 ms；间隔 50 ms 后，目录 mtime 与 ctime 都能变化。把 fixture 时间戳统一改到过去时刻后，“创建并删除临时文件”能被发现；chmod 后复原仍需要等待超过一个刻度（ctime 无法被设置到过去）。

## 6. 其他质量核对

- WA：BEGIN/END 落库形态经 dry-run 验证，Decision 与 AUTH 能被各工具读取；确认原话模板含 phase doc sha256 与 git blob、WA、审阅报告 sha 与 Q1–Q6 的占位，表格要求逐行列出各原字节文件，与 W-DOC 做法一致。
- AUTH `scope` 以 6.1 为准，exclusions 与 W-DOC AUTH 相同；`expires_at` 2026-12-31 与 W1 closeout 期限（W1:164）相容。
- W1 closeout 由 W2 第一个工作 PR 承载（W1:164、WA:55），兜底同 WD-4，前后一致。
- 证据文件 `docs/evidence/KOS-WORKSPACE-002-W1-inventory.md` 用 json 围栏，不含 kos-record 围栏，V-ARC-12（`--records-root docs`）不会把它当记录读入。报告会列出 `/tmp`、`/dev/shm` 与扫描根下他人条目的名称，仓库为 private，但仍宜在 summary 注明。

## 7. 临时目录（全部保留，未删除）

位于 `/workspace/kos-ws-002-review/tmp-w1r1q/`：

- `m/`：基线 `74e5035f` 的一次性 clone，本地分支 `scratch-main`；
- `dry/`、`dry2/`：构造有误的 dry-run 副本（见 5.1），保留；
- `dry3/`：最终 dry-run 副本（3 个本地 scratch 提交）；
- `dry3-c1/`：回到提交 1 的副本；
- `dry3-dup/`：重复项探测副本；
- `dry3-kc/`、`kc-target/`：`kos_cleanup` dry-run 副本与目标 clone；
- `scratch-root-DRY2/`、`scratch-root-DRY3/`：scratch-root 校验目录；
- `nc-tree/`、`nc-tree2/`、`nc-gran/`：快照负对照与时间戳粒度探测；
- `bin/`：`dry.py`、`s64.py`、`snapnc.py`；`out/`：全部输出；`w1-allowlist.json`。

自有仓库 `/workspace/kos-ws-001-review/repo` 只做了 `git fetch origin main`。`/workspace/kw001/kos-agent-kit` 与 `/workspace/kw001/kw002-work` 未触碰；对 `/workspace` 与 `/workspace/kw001` 只做了一次目录名列表（`ls`）。

已授权：只读 GET、`git fetch`、本地一次性 clone 与 scratch 提交、scratch 内的 `kos_cleanup` dry-run 与负对照、本报告的撰写；均已完成，没有任何 GitHub 写入。
待授权：Human 决定 W1R1-Q-01 至 Q-06 是否按建议出 Rev 2（差异核对），以及 Q-07 至 Q-15、Q5 改判与 Q-10 复现方式的接受；W1 phase doc 与 WA 的确认、Decision 接受与 AUTH 签发。
Blocker：无（Rev 2 之前不宜确认）。
