# KOS-WORKSPACE-001 R2 S0b 合并后核对：Architecture（只读）

- **审阅者与独立性披露：** 审阅者为 `KOS Architecture Reviewer`（agent id `fcb4dac4-3537-48b6-9d1b-1659f0fe9f9e`），是独立于执行线（iOS开发大师 / Grok Bot Executor）的单独 agent，未参与 KOS-WORKSPACE-001 的设计与实现，也没有参与 S0a、S0b 的执行。结论未采纳执行者自评：History、证据文件与 receipt 中的陈述都只作为待核对对象，凡能核对的都以本 lane 自己的只读 GET 或本地计算重新核对。需如实披露的共享面：各 agent 运行在同一台共享主机上（`grok-bot-vm-405893368`），`gh` 登录的也是同一 GitHub 账号 `shchnk1103`（见 ARCH-18）；核对全程只读。**是否据此认定本核对满足 required-independent，由 Human 最终判定。**
- **核对时间：** 2026-09-30 14:52–15:10 Asia/Shanghai。
- **基线：** `main` = **`0a81df671dd94bedfac5177b7f831484b1a19635`**。14:52:37 与 14:57:38 Asia/Shanghai 两次核对均为此值；结束时复核见文末。唯一父提交为 `2c19376eb903c7b4f918a679eb8054f8293e79fd`（S0a，PR #17），其父为 `d68d1d6…`。
- **方法：** 只用 `gh api` GET：
  - commits、pulls、pulls/commits、check-runs、status、contents（raw，`?ref=`）、git/trees、git/refs、branches；
  - `activity`（按 `activity_type` 与 `ref` 过滤）；
  - repo、rules。
  另在本机只读执行：`git hash-object`、`sha256sum`、按 §7.4 第 3 项计算快照 digest、`git -C /workspace/kw001/kos-agent-kit worktree list`，以及读取 `/workspace/kw001/s0b-work/res8/`。
  未 clone，未写任何远端，未 commit 或 push，没有修改 `/workspace/kw001`。落库文件的只读副本在 `s0b/`。
- **行号：** `AS:<n>` 为 `main` `0a81df6` 上 `docs/assignments/KOS-WORKSPACE-001.md` 的行号；`P:<n>` 为 `docs/design/kos-workspace-001-phase-R2.md` 的行号；`HS:<n>` 为 `docs/product-decisions/human-seen/2026-09-30-R2-approval-proposal.md` 的行号；`PD:<n>` 为 `docs/product-decisions/KOS-WORKSPACE-001-phase-R2-approval.md` 的行号；`EV:<n>` 为 `docs/evidence/KOS-WORKSPACE-001-R2-implementation.md` 的行号。

**已核对的哈希**（`main` `0a81df6` 上的字节）：

| 文件 | git blob | sha256 | 对照 |
|---|---|---|---|
| `docs/design/kos-workspace-001-phase-R2.md` | `622aaf020763313bc68dc533be49d86a54561693` | `7e46d4411e407a3ef381417129dc21daf7f91cd11fc837152df44c78cc395b55` | = round 4 复核的 Rev 4 字节 |
| `human-seen/2026-09-30-R2-approval-proposal.md` | `c4c625a1d52005fd0f7cdb6650e577f608113fd8` | `d122f7138e75478ce3300c329a1e29f3aacdbcdaaec43f3415cc3c7780be3777` | = box `/workspace/kw001/human-seen/` 同名文件 |
| `human-seen/2026-09-30-1320-record-writeback-proposal-rev2.md`（S0a） | `e2b63c4872cf5d268179f172094ad37461cca007` | `48933891bec453d34e48297f4a9e37a5ce5ad21d9d89fc2701fd647ac6ed934b` | = 写回方案 Rev 2 |
| plan / 设计（R2 AUTH 的绑定） | — | `b5082ead…9b24` / `921deb99…f0b5` | = AUTH 中的值 |
| 分支删除 AUTH 的快照 binding | — | `16382c62f2f9446d1f35967969f351eeb56d79311d76c731613e6af023f6c40e` | 本 lane 在 `2c19376` 的 Assignment 上按 §7.4 第 3 项复算，结果一致 |

---

## 1. 结论：**Pass with conditions**。**不阻挡 S1 开始**，但带 3 项 S1 条件

S0a 与 S0b 的实质结果都成立：

- phase doc Rev 4 按原字节落库；
- 批准 Decision 逐字采纳了批准确认原文第 1–13 项，其中含 R2A-27..29 的收窄条件 N-1..N-3；
- 两份 AUTH 的形态、绑定与期限正确；AUTH-PLAN-2 已 `consumed`；
- RES-8 的删除对象、时点与谓词都与授权一致，本 lane 用自己的 activity GET 证实了删除前后的 SHA；
- 我的 8 份 Architecture 报告全部逐字节落库，没有缺失。

执行中有两处**已自行披露**的偏离：删除命令形式与 §4.2 原文不同（R2S0b-01）；在主机上建了未登记的 worktree（R2S0b-02）。另有一处派生叙述已经失真（R2S0b-03）。这些都不影响已完成动作的有效性，也不指向 phase doc、AUTH、共享库或台账规则本身。**本 lane 作为提出方认定：它们只指向 S0b 这一步**，该步已合并，因此按 §6.3 / D-13（P:422）**不使 R2 AUTH 进入 `UNKNOWN`**。

**S1 条件：**

- **C-1（R2S0b-01）：** S1 删除 RES-9 时，必须按 §4.2 原文（P:233）用 `git push origin --delete refs/heads/kos-workspace-001/r2-s0b-approval`（不带 force 类参数）；如果要继续用托管 API 的 `DELETE git/refs`，须先取得 Human 的书面认可。RES-8 的方法偏离，须在 S1 的 History 与处置记录中按 M-03 处置，并附 Human 的书面知悉。
- **C-2（R2S0b-02）：** S1 起不再在主机上创建 worktree（直接在 RES-1 上作业），否则须先经 Human 修订 §7.5 的规则并登记台账行。wt-s0a、wt-s0b 两处违规，须在 S1 按 M-03 处置并附 Human 知悉；移除证据记入 S1。
- **C-3（R2S0b-05、06）：** S1 按 T0 为 RES-9 补齐 `pr_ref`，并记下 S0b 最终 head 的 run ID，都使用本核对以平台数据得出的值（见 §2 第 13、14 行），不以同一次 GET 的结果自证。

**Blocker：无。**

---

## 2. 核对表

| # | 项目 | 结果 | 证据（本 lane 独立核对） |
|---|---|---|---|
| 1 | PR #18 → `0a81df6` | ✅ | `pulls/18`：`merged: true`，`merged_at` 06:49:27Z（**14:49:27 Asia/Shanghai**），`merge_commit_sha` `0a81df6…`，head `kos-workspace-001/r2-s0b-approval` @ `8bba4ad9211872961a29204dec48cc025ca58ef0`，base `2c19376…`；共两个提交：`2103c6e…`（14:40:08）与 `8bba4ad…`（14:48:30） |
| 2 | `2c19376` 的身份 | ✅ | S0a，PR #17：squash of head `0521571ef045dd5a9d738a15a1c0edeb3875ea14` onto `d68d1d6`，`merged_at` 06:19:52Z = **14:19:52 Asia/Shanghai**，**早于 2026-10-01 11:15 Asia/Shanghai 的期限**，也早于 RES-6 / RES-7 删除（11:15:47 / 11:15:48）后 24h |
| 3 | S0a 内容对照方案 Rev 2 第 1–6 项 | ✅（附 R2S0b-08） | 第 1 项：两份 R1 收尾核对记录的 blob `e79dda55…`（= 我的 `9e849d79…`）与 `ca8e905f…`（= Quality `2d9f863c…`）。第 2 项：PR #16 补记，含 squash、run、GitGuardian（AS:646 起）。第 3 项：RES-6 / RES-7 为 `released`，附 activity id 与 404 证据，并做了 reconcile。第 4 项：PLAN-2 的 `expires_at` 已确认，S0a 中该文件字节未改（仍为 `773f6994…`）。第 5 项：完整 SHA 规则。第 6 项：RES-8 以 `live` 预登记；activity 显示该 ref 14:18:27 创建，直到 14:42:16 才被删除，**合并时确实保留**。S0a 的 CI：head check 为 success（tests `36677590348`、GitGuardian）；merge 后 push run `36677673139` 为 success |
| 4 | phase doc 按原字节落库 | ✅ | S0b commit 文件清单中该文件的 blob `622aaf02…`；raw 内容的 sha256 为 `7e46d441…5b55` |
| 5 | 批准确认原文（`d122f713…3777`）对照 §8.3 与 R2A-27 | ✅ | 绑定三元组（HS:22–25）；D-1..D-14，含 D-7 文件与 README（HS:27–48）；三条 merge 条款与分支处理（HS:50–55）；§4.2 合同、11 个固定下限、403 规则、activity 复核、签发分支删除 AUTH 及 version（HS:57–73）；D-13 照录（HS:75–78，与 P:422–423 一致）；RES-8 例外，含确切 ref `refs/heads/docs/kos-workspace-001-r1-writeback`、替代判据、时点、失效条件、不构成先例、明示句（HS:80–98）；D-14（HS:100–101）；两个 `expires_at`（HS:103–105）；PLAN-2（HS:107–108）；R2A-23 / 24（HS:110–112）；**R2A-27 的约束 1–6 全部采纳为 N-1**（HS:115–122，另加“平台措辞变化只能经修订更新”）；R2A-28 → N-2（HS:123–124）；R2A-29 → N-3（HS:125） |
| 6 | `PD-KOS-WORKSPACE-001-PHASE-R2` | ✅ | `status: accepted`（PD:9）。`decision_source` 逐字引用 Human 14:24 的确认，含批准原文与 phase doc 的完整 sha256，以及 `expires_at`、README、“授权按 §4.2 例外删除 RES-8”、独立性认定、M-S0b（PD:15、PD:45）。`scope` 含 path + sha256 + blob 与第 1–13 项（PD:16）。Human 的确认措辞与 HS:14 建议的句式不同，但引用了完整 digest；该会话是 Executor 转录的，本 lane 无法核实（见非声明） |
| 7 | `AUTH-KOS-WORKSPACE-001-R2` | ✅ | `action: phase_execution`；三项 `sha256` 绑定与 `main` 上的实际值一致；scope = §8.1 文本（占位符已填）；13 个 exclusions；`issuer_role` = `responsibilities.product_approver`；`issued_at` 14:36；`expires_at` `2026-12-31T23:59:59+08:00`；`supersedes_ref: null`；`unconsumed`；没有 `kos.*` extension。Assignment 顶层 `authorization_refs` = [R2]，`authorization_action: phase_execution` |
| 8 | `AUTH-KOS-WORKSPACE-001-R2-BRANCH-DELETE` | ✅ | `action: delete_task_remote_branch`；binding 为 `2c19376` 上的快照 `16382c62…`（已复算）；scope 引用 §4.2、§8.2 与 N-1..N-6；白名单为空；有界类别（branch / pr_merge / owner / 前缀 `kos-workspace-001/r2-` / ≤15 行）；merge 授权 = M-S0b、M-S1..S9、M-REC（不含 S10）；11 个 exclusions 与 P:243 的列表逐项相同；extension `version: "1.0-proposed"`；`expires_at` 相同；`supersedes_ref: null`；`unconsumed`。只经 `kos.resource-ledger.authorization_refs` 引用 |
| 9 | AUTH-PLAN-2 | ✅ | `status` 与 `consumption_state` 都是 `consumed`，只追加了说明；`kos.planning.authorization_history` 记录了替换（PLAN-2 → R2） |
| 10 | 审阅报告落库 | ✅ | S0b 落库的 8 份，是 R2 phase doc round 1–4 × Architecture / Quality，blob 全部与本地一致。**我的 8 份 Architecture 报告全部逐字节在 `main` 上，没有缺失：** `cbecae1e…` → `R1-architecture-review.md`；`c94b67c1…` → `R1-round2-architecture-review.md`；`2f766c4f…` → `R1-round2-verification-architecture.md`；`9e849d79…` → `R1-closeout-verification-architecture.md`（S0a）；`322c6a18…` / `d020fe10…` / `7f382200…` / `01ee052a…` → `R2-phase-doc-round1..4-architecture.md`（S0b）。review 索引中这 8 个 sha 各出现一次 |
| 11 | RES-8 删除 | ✅（方法见 R2S0b-01） | **activity GET（本 lane）：** id `45004120840`，`branch_deletion`，ref `refs/heads/docs/kos-workspace-001-r1-writeback`，`before` `0521571e…ea14`，`after` 全零，06:42:16Z = **14:42:16 Asia/Shanghai**，actor `shchnk1103`。该 ref 的全部 activity 只有 creation（14:18:27，`after` `0521571e…`）与这一次 deletion，**期间没有任何 push**，所以删除的正是 PR #17 的 head。`git/refs` 与 `branches` 现在都返回 404。这个 ref 与批准确认中逐字写出的 ref（HS:81）、以及 `2c19376` 上 RES-8 的 `locator` 一致。**时序：** Human 确认 14:24 → AUTH `issued_at` 14:36 → S0b 分支创建 14:40:14 → 首个 head 的 check 全绿 14:41:09 → 谓词 14:42:12–15 → `ls-remote` 与删除 14:42:16 → S0b 合并 14:49:27。删除发生在 S0b 的 check 全绿之后、S0b 合并之前，到合并 7 分 11 秒，远小于 24h。失效条件无一成立。403 的响应体整串逐字写入了 receipt（AS:781 起；原始输出 `s0b-work/res8/do.log`），N-1 第 1–5 项都在同一会话中核对。RES-8 不经分支删除 AUTH，AUTH 的期限与之无关 |
| 12 | RES-9 | ✅ `live`（应保留） | `origin:kos-workspace-001/r2-s0b-approval`，即 PR #18 的 head 分支；`branches` GET 显示仍在，`commit` `8bba4ad…`，`protected: false`；按 M-S0b / D-1 保留，由 S1 删除（AS:178） |
| 13 | S0b 最终 head 与合并后的 CI | ✅（记录延后，见 R2S0b-06） | `8bba4ad`：tests run `36680188320`（check-run `109773717849`，14:48:39–14:49:13，success）；GitGuardian check-run `109773705620`（14:48:34–36，success）；都早于合并（14:49:27）。`0a81df6`：push run `36680269257`（check-run `109773960648`，14:49:33–14:50:06，success） |
| 14 | RES-9 `pr_ref` 的预期值（供 S1 核对） | — | `number` 18；`head_sha` `8bba4ad9211872961a29204dec48cc025ca58ef0`（三个来源一致：PR head、activity push id `45004567869` 的 `after`、branches GET）；`merge_commit` `0a81df671dd94bedfac5177b7f831484b1a19635`；平台创建时刻为 activity id `45003975297`，14:40:14 |
| 15 | S0b 改动范围 | ✅（附 R2S0b-04） | 改动的文件都在 S0b 文件列（phase doc、`docs/product-decisions/`、`docs/authorizations/`、`docs/reviews/`）与 W（Assignment、R2 证据文件）之内。Assignment 的改动键见 EV:61；`## Stage dependencies` 的 R2 行（AS:437）在 W 之外，见 R2S0b-04 |

---

## 3. 对已披露偏离的裁定

**(a) RES-8 用 `gh api -X DELETE …/git/refs/heads/…`，而不是 §4.2 的 `git push <remote> --delete`（P:233）：记录在案的偏离，Minor。**

- **性质：** P:233 写在 §4.2 合同正文的“删除与记录”一条中，而 Human 在 HS:58 “采纳 §4.2 原文”。因此它是**规范性**的命令形式，不是示例。
- **效果是否等价：** 等价。两种方式都是无条件删除 ref，都不带 force 类参数，都存在同样的残余竞态。REST 接口本身没有 force 的概念，所以 D:398“永不传递 force 类参数”仍然满足。平台结果与 activity 记录相同。
- **紧接删除前的核对：** 谓词 1–6 在 14:42:12–15 逐项通过（`do.sh` 在 `pre.sh` 失败时退出，不会删除），`ls-remote` 与删除同在 14:42:16，谓词 5 满足“紧接删除”。谓词 2 核对的是 `git remote get-url origin`；REST 路径使用同一个 `owner/repo`，对象一致。
- **结论：** RES-8 删除有效，不需要追认授权本身。但偏离的是 Human 逐字采纳的合同文本，所以须在 S1 按 M-03 处置并附 Human 的书面知悉；以后的删除要么回到 P:233 的形式，要么先由 Human 书面认可 REST 形式（C-1）。receipt 中“按 Executor 所获指令”（AS:806–807）指谁的指令，本 lane 无法核实。

**(b) 在主机上使用 worktree（`/workspace/kw001/wt-s0b`；另有 S0a 的 `wt-s0a`）：Minor（流程违规，已自行披露），须 Human 知悉；以 C-2 的形式约束 S1。**

- **违反的规则：**
  - phase doc 规则 P:520：“R2 不在 host 创建 worktree…（`env_policy: none`）”。S0b 属于 R2 的子步骤。
  - 设计中的台账完整性不变量：任务创建的资源都要登记。wt-s0a、wt-s0b 都在 reconcile 中被如实报告为 `unregistered`（AS:695–700、AS:754、AS:760），也就是“台账外资源”这一漂移。设计为此提供了 reconcile 路径，所以这属于**登记义务的违反**，已被 reconcile 发现并记录，没有改变任何授权边界。RES-8 的删除脚本也是在 wt-s0b 中运行的。
  - 本 lane 认定：这不构成对设计的放宽，也不指向台账规则本身，而是指向 S0b 这一步的执行。
- **移除证据：** 本 lane 在 14:5x Asia/Shanghai 于同一台主机上只读观察到：`git -C /workspace/kw001/kos-agent-kit worktree list` 只列出主 worktree（`0a81df6 [main]`）；`/workspace/kw001/wt-*` 不存在。
  这只说明**当前**没有这两个 worktree，不能证明它们何时被移除，也不能说明其他主机的情况。移除时刻与方式须由 Executor 在 S1 记录。
- **是否需要 Human：** 需要知悉，不需要新授权。条件是 S1 起不再使用 worktree；如确有需要，先修订 §7.5 的规则，并按 §4.1 登记。

---

## 4. Findings（R2S0b-01 起）

| ID | 严重度 | 位置 | 内容 | 建议 |
|---|---|---|---|---|
| R2S0b-01 | Minor | AS:806–807；P:233；HS:58 | 删除命令形式偏离了 Human 逐字采纳的 §4.2 原文。效果等价，也没有 force | 见 §3 (a) 与 C-1 |
| R2S0b-02 | Minor | AS:695–700、AS:754、AS:760、AS:821；EV:12；P:520 | 主机上创建了未登记的 worktree（wt-s0a、wt-s0b），违反 P:520 与台账登记义务；已自行披露，目前观察不到 | 见 §3 (b) 与 C-2 |
| R2S0b-03 | Minor | AS:398–405（`## Authorization frontier`，失真句在 AS:400–405） | “Current authorization chain”仍写着 PLAN-2 `active` / `plan_only`，与 envelope 矛盾（PLAN-2 已 `consumed`，R2 AUTH 与分支删除 AUTH 为 `active`）。W 不含该节，Executor 未改，只在 History 中注明“派生叙述以 envelope 为准”（AS:776–777） | 请 Human 以记录类条款授权把该节加入 W（或在 M-REC 中允许一次追加更正），或至少在该节开头追加一行“已过时，见 envelope”。在此之前，读者只能以 envelope 为准 |
| R2S0b-04 | Note | AS:437；P:444（E6）对照 P:120–122（W） | E6 要求 Stage dependencies 与 `current_phase` 同步，W 却不含该节。phase doc 内部不一致；Executor 按更具体的 E6 执行，并作了披露（EV:61）。另外，按 R2A-26，S1 只能改 lifecycle，因此 `current_phase` 与 Stage dependencies 在 S1–S9 会停留在“S0b 进行中”的状态 | 在 M-03 处置中确认：E6 覆盖 S0b 这次改动；S1–S9 是否允许同步 `current_phase` 与 Stage dependencies，由 Human 明示（收窄的补充条款），否则维持现状直到 S10，并在 History 中注明 |
| R2S0b-05 | Note | AS:801–803；AS:158 起 | RES-8 谓词 4 的替代判据“`head.sha` 等于登记的 head”：所谓“登记值”是用同一次 PR GET 事后补填的，有循环自证之嫌。本 lane 用 activity 独立证实该 ref 从创建到删除都停在 `0521571e…`，实质成立 | S1 为 RES-9 补 `pr_ref` 时，以三个平台来源交叉取值（§2 第 14 行），并写入 receipt |
| R2S0b-06 | Note | AS:822–826；P:127–128（§3.1） | §3.1 要求 merge 前在该 PR 的 History 中记下全部 check 的 run ID；最终 head `8bba4ad` 的 run ID 被推迟到 S1 记录，这在同一 PR 内无法避免。本 lane 已证实这些 check 在合并前全部为 success | S1 按 §2 第 13 行的值记录，并注明这是对 S0b 的补记 |
| R2S0b-07 | Note | PD:15、PD:45；HS:14 | Human 的确认措辞不是 HS:14 所建议的句式，但包含完整 sha256 与全部可变项；会话原文由 Executor 转录，本 lane 无法独立核实 | 不需要处理；如有异议，由 Human 自行更正 |
| R2S0b-08 | Note | S0a 新增 `docs/product-decisions/human-seen/2026-09-30-1320-record-writeback-proposal-rev2.md` | 方案 Rev 2 第 1–6 项只列 `docs/reviews/` 与 Assignment，没有列 human-seen 原文的落库；phase doc 的 S0a 行也如此。这次落库是原字节、只追加，并且符合 HD2-7 “按 digest 引用”的做法 | 在 M-03 处置中注明这是记录性质的补充，不需要追认 |

**关于 D-13 的认定（§6.3，P:422）：** 以上 findings 都由本 lane 认定为指向 **S0b 这一子步骤的执行**，而不是指向 phase doc、R2 AUTH、分支删除 AUTH、共享库或台账规则本身，因此不使 R2 AUTH 对后续 merge 进入 `UNKNOWN`。它们仍须在 S1 中按 M-03 处置：处置前，§7.4 第 9 项的“指向本步”计数不涉及 S1，但全体计数应当把它们列入清单并标明已处置。

---

## 5. 明确非声明

- 本核对**不是** Accept：不认可、不修改任何 Decision；不认定 S1 的 Entry 已经满足；不签发、不消费、不修改任何 AUTH；不授权 S1–S10、任何 merge、任何分支删除（含 RES-9）、revert、tag、Release、`VERSION` 或修改 adopter。
- 全程只读 GET；没有 clone；没有在 GitHub 上做任何写入；没有 commit 或 push；没有修改 `/workspace/kw001` 下的任何文件（只读取了 `s0b-work/res8/` 与 `human-seen/`，并执行了 `git worktree list`）。
- Human 在 14:10 与 14:24 的会话确认，以及“按 Executor 所获指令”的来源，都是 Executor 转录的，本 lane 无法核实。
- wt-s0a、wt-s0b 的移除时刻，以及其他主机或用户机器上的状态，本 lane 没有核实，只观察到当前主机上已经不存在。
- `do.sh` / `pre.sh` 中的时间戳由 Executor 本地时钟产生。本 lane 以 activity、check-run 与 PR 的时间独立佐证了关键时序，但没有逐秒核实脚本的执行。
- Quality 的落库报告与 Quality 的结论，本 lane 没有评价；“§6 追加 3”中 80 项处置的实质也没有逐项评审，只抽查了 R2A-23..29 已列入。
- 本核对的独立性资格由 Human 判定。

## 6. 收尾状态

- **已授权**（现有记录，本核对未授予任何授权）：
  - `PD-KOS-WORKSPACE-001-PHASE-R2`（`accepted`）；
  - `AUTH-KOS-WORKSPACE-001-R2`（`phase_execution`，`active`，至 2026-12-31 23:59:59 Asia/Shanghai）；
  - `AUTH-KOS-WORKSPACE-001-R2-BRANCH-DELETE`（`active`，同一期限，白名单为空，有界类别覆盖 `kos-workspace-001/r2-*`）；
  - merge 条款 M-S1..S9 与 M-REC；
  - README 一行（S9）；
  - Assignment 处于 `ready`；AUTH-PLAN-2 已 `consumed`。
- **待授权 / 待 Human：**
  1. 对 R2S0b-01（删除方法）与 R2S0b-02（worktree）的书面知悉与 M-03 处置，在 S1 中记录；如要继续使用 REST 删除或 worktree，须另作书面认可或修订规则；
  2. R2S0b-03：是否授权更正 `## Authorization frontier` 这一派生叙述；
  3. R2S0b-04：S1–S9 是否允许同步 `current_phase` 与 Stage dependencies；
  4. S10 的 merge、revert、版本、tag、Release 各需独立授权；
  5. R-b 的独立性认定。
- **Blocker：无。** S1 可以开始，但须遵守 C-1..C-3。S1 的 merge 须满足 §3.1 与 §7.4 第 9 项的全部条件，其中包括本核对 findings 的处置。
