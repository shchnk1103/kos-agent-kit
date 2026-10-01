# KOS-WORKSPACE-001 R2 S1 合并后核对：Architecture（只读）

- **审阅者与独立性披露：** 审阅者为 `KOS Architecture Reviewer`（agent id `fcb4dac4-3537-48b6-9d1b-1659f0fe9f9e`），是独立于执行线（iOS开发大师 / Grok Bot Executor）的单独 agent，未参与 KOS-WORKSPACE-001 的设计与实现，也没有参与 S1 的执行。结论未采纳执行者自评：History、证据文件、`/workspace/kw001/s1-work/` 中的陈述都只作为待核对对象，凡能核对的都以本 lane 的只读 GET 或本地计算重新核对。需如实披露的共享面：各 agent 运行在同一台共享主机上（`grok-bot-vm-405893368`），`gh` 登录的也是同一 GitHub 账号 `shchnk1103`（见 ARCH-18）；核对全程只读。**是否据此认定本核对满足 required-independent，由 Human 最终判定。**
- **核对时间：** 2026-10-01 09:58–10:20 Asia/Shanghai。
- **基线：** `main` = **`820ae420cacf6281c2af7c6dd51c95aab68fd418`**。09:58:59 与 10:02:24 Asia/Shanghai 两次核对均为此值；结束时复核见文末。唯一父提交为 `0a81df671dd94bedfac5177b7f831484b1a19635`（S0b）。
- **方法：** 只用 `gh api` GET：
  - commits、compare、pulls、pulls/commits、actions/runs、runs/jobs、jobs/logs、check-runs、contents（raw，`?ref=`）、git/refs、branches、issues/events；
  - `activity`（按 `ref` 过滤）；
  - `repos/actions/{checkout,setup-python}` 的 `git/ref/tags`、`commits` 与 `releases`。

  在本机只读执行：`sha256sum`、`git hash-object`、`git -C /workspace/kw001/kos-agent-kit worktree list`、`ls`，并读取 `s1-work/res9/`。另用一段 finding ID 抽取脚本核对计数。

  未 clone，未写任何远端，未 commit 或 push，没有修改 `/workspace/kw001`。本 lane 的副本在 `r2s1/`。
- **行号：** `AS:<n>` 为 `main` `820ae42` 上 `docs/assignments/KOS-WORKSPACE-001.md` 的行号；`P:<n>` 为 `docs/design/kos-workspace-001-phase-R2.md`（Rev 4，未变）的行号；`H:<n>` 为 `docs/product-decisions/human-seen/2026-09-30-1510-S0b-deviation-disposition-and-S1-start.md` 的行号；`DISP:<n>` 为 `docs/reviews/KOS-WORKSPACE-001-R1-disposition.md` 的行号；`EV:<n>` 为 `docs/evidence/KOS-WORKSPACE-001-R2-implementation.md` 的行号；`T:<n>` 为 `tests/test_ci_workflow_pins.py` 的行号；`W:<n>` 为 `.github/workflows/tests.yml` 的行号；`AUTH-R2:<n>` 为 `docs/authorizations/KOS-WORKSPACE-001-R2.md` 的行号。

**已核对的哈希**（`main` `820ae42` 上的字节）：

| 文件 | git blob | sha256 | 对照 |
|---|---|---|---|
| Human 处置原文 [H] | `4a0f185dd31bc908c24db02fa1adf7a07212d4cb` | `bfe2b888cd98060bf0622dc16c98f9c7e63a5166632c2eb7cc7c5a5c38b90a60` | = box `/workspace/kw001/human-seen/` 同名文件 |
| `docs/reviews/KOS-WORKSPACE-001-R2-S0b-verification-architecture.md` | `b7e577d89c25cdc07019846a5567d8d777f58467` | `5e7c15e19f0e1c3f0f50d3693c903c48a8222f5e29d0179628dd822fd28a1ebe` | = 我的 S0b 报告 |
| `docs/reviews/KOS-WORKSPACE-001-R2-S0b-verification-quality.md` | `e7792f00427f43beca0ab02c2b069262ac3bf89d` | `aeb5186e4d0f7bb6ccc8dfb33b4274f4f6b06d72e4fd682640e9ba972b9378b5` | = box 上 Quality 的 S0b 报告 |
| phase doc | `622aaf02…` | `7e46d4411e407a3ef381417129dc21daf7f91cd11fc837152df44c78cc395b55` | 未变 |
| `.github/workflows/tests.yml` | `88db1253…` | `29c5e4584e6d0344b99c8e71788989ee138950451c18a223b7e17f041153a709` | — |
| `tests/test_ci_workflow_pins.py` | `c8c29dad…` | `59ab137e0cc9003ab9c47dfd4a7a43535eaf260277b44ada742cbf9261578da9` | — |

---

## 1. 结论：**Pass with conditions**。**不阻挡 S2 开始**，但带 2 项 S2 条件

S1 的实质内容都成立：

- 两个 action 以真实存在的 tag commit SHA 固定，Python 3.10 / 3.12 矩阵生效；V-CI-1 测试确实强制执行这两点；
- RES-9 按 T1 次序、经分支删除 AUTH 删除并写回，平台数据证实删除前 SHA 为 `8bba4ad`；
- S0b 的三项条件 C-1..C-3 都已满足（C-1 的命令形式只能凭 Executor 侧证据，见 §3）；
- 两份 S0b 核对报告逐字节落库；16 项 finding 都已处置；本 lane 独立核对，96 个 finding ID 都出现在处置记录中；
- 没有发现设计放宽。

主要问题在授权记录的结构（R2S1-01）：S1 中超出 `AUTH-KOS-WORKSPACE-001-R2` scope 的改动，依据的是 Human 的会话确认 [H]，而 [H] 只记在 History 与 human-seen 原文中，没有进入 Decision 或 AUTH 这条 A-01 链。AUTH 的 scope 文本（S1 只允许改 lifecycle，不含 `docs/reviews/`）因此与实际做法不一致。而且 [H] 第 5 项是一项覆盖 S1–S9 的常设许可，S2 会再次用到它。

**S2 条件：**

- **C-1（R2S1-01）：** 在 S2 合并前，把 [H] 第 4–6 项作为对 R2 AUTH scope 的 Human 补充授权，接入可解析的记录链。可选做法：以一份引用 [H] 完整 digest 的 Decision 记录（或在 `PD-KOS-WORKSPACE-001-PHASE-R2` 下追加的、只追加的补充条款，经 Human 确认）落库；或者由 Human 书面确认“History + human-seen 原文”在 R2 中等同于 Decision 记录。在此之前，S2 改 `current_phase` 与 Stage dependencies 的依据仍只是会话记录，R-b 与工具按 AUTH 的 scope 文本判定时会把它们判为越界。
- **C-2（R2S1-06）：** S2 补记 S1 的最终 head run ID 与 merge 后的 run，为 RES-10 补齐 `pr_ref`，并在 S1 合并后 24h 内（**期限 2026-10-02 09:56:29 Asia/Shanghai**）完成 T3 reconcile。取值见 §2 第 12 行。

**Blocker：无。**

---

## 2. 核对表

| # | 项目 | 结果 | 证据（本 lane 独立核对） |
|---|---|---|---|
| 1 | PR #19 → `820ae42` | ✅ | `pulls/19`：`merged: true`，`merged_at` 01:56:29Z（**09:56:29 Asia/Shanghai**），head `kos-workspace-001/r2-s1-ci-pins` @ `99c30a0000de849a7437b803a8a1b3427e23eb29`，base `0a81df6`；共两个提交：`6c5d2d6…`（09:50:40）与 `99c30a0…`（09:55:19）。`main` HEAD 为 `820ae42`，其父为 `0a81df6` |
| 2 | CI | ✅ | run `36803040634`（pull_request，head `6c5d2d6`）：success，jobs `tests (3.10)` `110181382554` 与 `tests (3.12)` `110181382651`，09:51:02–09:51:35；GitGuardian `110181391633` 为 success。run `36803390600`（pull_request，head **`99c30a0`**）：success，jobs `110182446761` / `110182446540`，09:55:29–09:56:11；GitGuardian `110182432573`（09:55:23–24）为 success。**最终 head 的全部 check 都在合并（09:56:29）前完成且为 success。** push run `36803475576`（`820ae42`）：success，jobs `110182696065` / `110182696253`，09:56:34–09:57:10。最终 head 的 job 日志显示下载的是 `actions/checkout@3d3c42e5…` 与 `actions/setup-python@5fda3b95…`，Python 3.10.21 / 3.12.14，各 `Ran 78 tests … OK`（72 + 6） |
| 3 | SHA 固定（W:20–21） | ✅ | `actions/checkout`：`git/ref/tags/v7.0.1` → `object.type: commit`，`sha` `3d3c42e5aac5ba805825da76410c181273ba90b1`；`commits/<sha>` 存在（“prep v7.0.1 release”）；该 release 已发布，且为 `latest`。`actions/setup-python`：`v7.0.0` → `commit` `5fda3b95a4ea91299a34e894583c3862153e4b97`，存在，已发布且为 `latest`。两者都是轻量 tag，不需要解引用。仓库中唯一的 workflow 就是 `tests.yml` |
| 4 | 矩阵与 runner（W:13–18、W:23） | ✅ | `runs-on: ubuntu-24.04`；`matrix.python-version: ["3.10", "3.12"]`，`fail-fast: false`；setup-python 读取矩阵值 |
| 5 | 放宽扫描（workflow） | ✅ 没有放宽 | `permissions: contents: read` 不变（W:8–9）；触发器仍为 `pull_request` 与 `push: main`，**没有 `pull_request_target`**；没有 `continue-on-error`；`timeout-minutes: 10` 不变。ripgrep 的 apt 安装（W:24–25）原本就有，不是第三方 action |
| 6 | V-CI-1 测试（T:15–64） | ✅（附 R2S1-02） | `uses:` 必须匹配 `owner/repo@[0-9a-f]{40}`（T:16、T:30–35）；用反例确认会拒绝 `@v4`、短 SHA、`@main`、非 hex 与无 ref 的写法（T:59–64）；`runs-on` 必须为 `ubuntu-24.04`（T:42–47）；矩阵必须恰有一个，且含 3.10 与 3.12（T:49–54）；setup-python 必须读取矩阵值（T:56–57）。没有检查的：`# vX` tag 注释，以及 SHA 与 tag 是否对应（见 R2S1-02） |
| 7 | RES-9 删除 | ✅ | **activity（本 lane）：** id `45096775991`，`branch_deletion`，ref `refs/heads/kos-workspace-001/r2-s0b-approval`，`before` `8bba4ad…`，`after` 全零，01:52:59Z = **09:52:59 Asia/Shanghai**。该 ref 的全部 activity 只有 creation `45003975297`、push `45004567869`（`after` `8bba4ad`）与这一次 deletion，删除的正是 PR #18 的最终 head。`git/refs` 与 `branches` 现在都返回 404；`issues/18/events` 中有 `head_ref_deleted` 01:52:59Z。台账行为 `released`，带 `release_evidence` 与 `pr_ref`（AS:178 起）；receipt 在 AS:925 起 |
| 8 | T1 / T2 / T3 次序与期限（P:271–278） | ✅ | T1：首个 head 全绿 09:51:35 → 谓词 09:52:55–57（`do.log`）→ `ls-remote` 09:52:58 → 删除 09:52:59 → 写回推送 09:55:20（activity `45096911444`）→ 再次全绿 09:56:11 → 合并 09:56:29，次序正确。T2：从删除到写回进入 `main` 3 分 30 秒，远小于 24h。T3：S0b 合并（2026-09-30 14:49:27）后的 reconcile 于 09:42 执行（AS:887 起），随 S1 合并，早于 2026-10-01 14:49:27 的期限。删除发生在 S0b 合并后约 19 小时，phase doc 没有规定“合并后多久必须删除” |
| 9 | 谓词与 N-1 / N-2 / N-5 | ✅ | receipt（AS:925 起）与 `s1-work/res9/do.log` 一致：同会话中核对仓库 `private: true`、`owner.type: User`；branch 返回 200 且 `protected: false`；`rules/branches` 返回 403，message 整串相等，完整响应体进 receipt；PR #18 `merged`，`head.sha` 与 `merge_commit` 与行一致，`merge_authorization_ref` `#M-S0b` 在 AUTH 列表内；`head_sha` 另以 branches GET 与 activity 两个来源独立佐证，避免自证（S0B-Q-03）；`ls-remote` 紧接删除；AUTH 按 §7.4 第 6 项逐项为真。N-2：一次即查到，唯一一条，`before` = `head_sha`，查询 URL 与响应原文进 receipt。本 lane 复算后，有界类别中现有 2 行（RES-9、RES-10），不超过 15 |
| 10 | RES-10 | ✅ `live`（应保留） | `origin:kos-workspace-001/r2-s1-ci-pins` 是 PR #19 的 head 分支；branches GET 显示仍在，`commit` `99c30a0`，`protected: false`。该行已登记在**第一个推送提交** `6c5d2d6` 中（T0；`pr_ref` 当时为 null，`number` 在第二个提交中补入，即 S0B-Q-08 的做法）。activity：creation `45096641603`（09:50:42），push `45096911444`（09:55:20） |
| 11 | S0b 报告落库 | ✅ | 两份逐字节一致（见文首）；review 索引追加了一节（`IDX` diff） |
| 12 | 交给 S2 的预期值 | — | S1 最终 head `99c30a0000de849a7437b803a8a1b3427e23eb29`：run `36803390600`（jobs `110182446761` / `110182446540`），GitGuardian `110182432573`；squash `820ae420cacf6281c2af7c6dd51c95aab68fd418`；push run `36803475576`（jobs `110182696065` / `110182696253`）。RES-10 `pr_ref`：`number` 19，`head_sha` `99c30a0…`（三个来源一致：`pulls/19` head.sha、activity push `45096911444` 的 `after`、branches GET），`merge_commit` `820ae42…` |
| 13 | 处置记录“§6 追加 4”（DISP:489–532） | ✅ | R2S0b-01..08 与 S0B-Q-01..08 各有一行处置，全部为 `fix`，carried 部分写明了去向。R2S0b-01 / 02 的 Human 书面知悉见 [H] 第 1、2 项（H:5–6），并由 Human 15:23 的逐字确认覆盖（AS:851 起）。**第 9 项计数（本 lane 独立核对）：** 从 `main` 上 12 份 R2 相关审阅记录中抽取 finding ID（R2A、R2D、R2D2、R2D3、R2D4、CO-Q、O、R2S0b、S0B-Q），共 **96 个不同 ID，全部出现在处置记录中**，与 Executor 所述的 96 一致。这只验证了“已列入处置记录”，没有逐项评审处置的实质 |

---

## 3. S0b 条件 C-1..C-3 的状态

| 条件 | 状态 | 证据与局限 |
|---|---|---|
| C-1：RES-9 用 `git push --delete` 删除，不带 force | ✅（命令形式只有 Executor 侧证据） | `s1-work/res9/do.sh` 中的命令是 `git push origin --delete refs/heads/…`（不带 force），在主 clone 中执行；`do.log` 有退出码 0 与 ` - [deleted]` 输出；receipt（AS:925 起）的写法一致。**局限：** 平台 activity 只记录 `branch_deletion` 与 `before` / `after`，git 协议推送与 REST DELETE 在平台上不可区分；`do.sh` 与 `do.log` 由 Executor 产生，本 lane 只能确认它们存在且彼此一致，不能证明实际执行的就是该命令 |
| C-2：S1 不在主机上建 worktree | ✅（只就本主机而言） | 本 lane 于 10:0x Asia/Shanghai 观察：`git -C /workspace/kw001/kos-agent-kit worktree list` 只列出主 worktree（`820ae42 [main]`）；`/workspace/kw001/wt-*` 不存在；`/workspace/kw001` 下没有新的 worktree 目录（只有 `s1-work`，是普通证据目录）。`do.sh` 的工作目录是主 clone。**非声明：** 我不能证明 S1 期间从未短暂创建过 worktree，也没有核实其他机器 |
| C-3：RES-9 `pr_ref`（head `8bba4ad`，merge `0a81df6`）与 S0b 最终 head run `36680188320` | ✅ | RES-9 `pr_ref` = {18, `8bba4ad…`, `0a81df6…`, `#M-S0b`}，并注明来源不是同一次 GET（AS:178 起）；History 补记了 run `36680188320`、check-run `109773717849`、GitGuardian `109773705620`、squash `0a81df6`、push run `36680269257`，以及 worktree 移除的说明 |

---

## 4. 文件范围（`0a81df6..820ae42`，共 9 个文件）

| 文件 | 分类 | 依据 |
|---|---|---|
| `.github/workflows/tests.yml` | 在范围内（S1 文件列） | P:137；D-7 (a) |
| `tests/test_ci_workflow_pins.py`（新增） | 在范围内（S1 文件列） | P:137 |
| `docs/evidence/KOS-WORKSPACE-001-R2-implementation.md`（+92/-0，只追加 S1 节 EV:98 起） | 在范围内（W） | P:122–123 |
| `docs/assignments/KOS-WORKSPACE-001.md`：envelope `lifecycle` `ready → active`、`updated_at`、`kos.resource-ledger.rows`（RES-9、RES-10）；`## Current Status` 镜像行；`## Resource Ledger` 派生表；`## History` 只追加（AS:851 起） | 在范围内（W；R2A-26 所允许的 S1 lifecycle 改动） | P:119–122；AUTH-R2:21 |
| 同上：envelope `current_phase`（AS:10）与 `## Stage dependencies` 的 R2 行（AS:461） | **由 Human 处置覆盖**，在 W / R2A-26 / AUTH scope 之外 | [H] 第 5 项（H:9）。AUTH scope 写的是“in S1 only the lifecycle change ready -> active”（AUTH-R2:21）。见 R2S1-01 |
| 同上：`## Authorization frontier` 的 “Current authorization chain” 与 “Next Human decision” 两条（AS:422–447） | **由 Human 处置覆盖**（一次性） | [H] 第 4 项（H:8）。“Next Human decision”的改写比字面要求宽一些，见 R2S1-03 |
| `docs/reviews/KOS-WORKSPACE-001-R2-S0b-verification-{architecture,quality}.md`（新增） | **由 Human 处置覆盖** | [H] 第 6 项“两份核对报告在 S1 原样落库”（H:10） |
| `docs/reviews/KOS-WORKSPACE-001-R1-disposition.md`（+45，追加“§6 追加 4”）与 `…-R1-review-index.md`（+22，追加一节） | **由 Human 处置覆盖**（隐含） | [H] 第 6 项要求在 merge 前处置 R2S0b-01..08 与 S0B-Q-01..08、使计数为 0，并让报告落库；处置与索引的追加是其必要载体，但 [H] 没有逐字列出这两个文件 |
| `docs/product-decisions/human-seen/2026-09-30-1510-S0b-deviation-disposition-and-S1-start.md`（新增） | 记录性质的补充 | Executor 称“按 [H] 末句”落库，但 H:12 只规定时刻取值，没有授权落库。这种原字节、只追加的落库符合 HD2-7，与 R2S0b-08 同类，见 R2S1-04 |

**没有不在范围内的文件**：没有改 `core/`、schema、validator、`scripts/`、`tests/run.sh`、`VERSION`、CHANGELOG、README、templates、任何 AUTH / Decision / phase doc / plan / 设计（compare API 的文件清单）。

**W 与 R2A-26 的关系：** W（P:121–122）与 AUTH scope（AUTH-R2:21）把 S1 收窄为只改 lifecycle，这是 R2A-26 的意图。S1 对 `current_phase` 与 Stage dependencies 的改动，依据是 Human 的后续许可 [H] 第 5 项，而不是 W；因此**没有违反 Human 的意愿，但 AUTH 的 scope 文本已经不能独立反映实际授权**，见 R2S1-01。

---

## 5. Findings（R2S1-01 起）

| ID | 严重度 | 位置 | 内容 | 建议 |
|---|---|---|---|---|
| R2S1-01 | Minor | AUTH-R2:21；H:8–10；AS:851 起；AS:10、AS:422–447、AS:461 | [H] 第 4–6 项实际扩大了 R2 AUTH 在 S1–S9 的 scope：`current_phase`、Stage dependencies、Authorization frontier、`docs/reviews/` 落库与处置追加。但这些许可只存在于 Assignment History 与 human-seen 原文中，没有进入 Decision / AUTH 记录，A-01 无法从 AUTH 解析到它们，AUTH 的 `scope_changed` trigger 也无从触发。这不是规则放宽（来源确是 Human），而是授权链的结构缺口；第 5 项是常设许可，S2–S9 会反复依赖它 | 见 §1 C-1：S2 合并前，以 Decision 记录或经 Human 确认的只追加补充条款接入链条，引用 [H] 的完整 sha256；或者由 Human 书面确认这种记录方式足够。R-b 按此口径核对 |
| R2S1-02 | Note | T:15–64；P:137（“注释写对应 tag”） | V-CI-1 不检查 `# vX` 注释，也不检查 SHA 与 tag 是否对应。本 lane 已用 GET 证实当前两处对应正确。S1 的文件此后冻结，后续步骤无法补这条测试 | 在 R-b 中复核 tag 与 SHA 的对应；下一次 phase doc 修订时考虑把“注释存在”纳入 V-CI-1（只用文本断言，不联网） |
| R2S1-03 | Note | AS:446–447 对照 H:8 | [H] 第 4 项字面只要求写明 PLAN-2 `consumed`、两份 AUTH `active`；S1 还把 “Next Human decision” 一条改写成新内容（S10 merge、revert、版本、R-b 独立性）。改写仍在该节之内、内容正确，但超出了字面 | M-03 记为 note；以后同类更正逐条写明授权依据 |
| R2S1-04 | Note | H:12；S1 新增的 human-seen 文件 | 落库 [H] 原文所称的依据（“末句”）不成立；不过原字节落库是 HD2-7 的既有做法 | 与 R2S0b-08 相同处理：记录性质的补充，不需要追认；以后写明依据为 HD2-7 |
| R2S1-05 | Note | AS:925 起；`s1-work/res9/do.sh` | C-1 的命令形式只能凭 Executor 侧证据（见 §3） | 不需要处理；S3 的命令构造器与 V-L01-12 落地后，以工具 receipt 作辅助证据（D-14 (a)） |
| R2S1-06 | Note | AS:971 起 | 与 S0b 相同，最终 head 的 run ID 结构上只能由下一步补记 | 见 §1 C-2 与 §2 第 12 行 |

**关于 D-13 的认定（§6.3）：** R2S1-01 指向 **R2 AUTH 授权记录的完整性**。按 §6.3 的字面，指向 R2 AUTH 的 finding 会使 R2 AUTH 对后续全部 merge 为 `UNKNOWN`，直至 M-03 处置。本 lane 的认定是：**R2S1-01 指向 AUTH 的记录结构，而不是 AUTH 的有效性**，Human 授权本身真实存在，因此不应冻结全部 merge。但为 fail-closed 起见，请在 **S2 合并前**完成 M-03 处置，即满足 C-1。S2 可以开始；S2 合并前，§7.4 第 9 项计数须包含本报告的全部 findings 并为 0。R2S1-02..06 只指向 S1 这一步（已合并），不触发 `UNKNOWN`。

---

## 6. 新的设计放宽或记录不一致

- **没有发现设计放宽：**
  - CI 的权限与触发器没有放宽；
  - 分支删除没有使用 force，按 T1 次序、经 A-01 解析的 AUTH 执行；
  - 24h 规则（T2 / T3）满足；
  - fail-closed 规则（N-1、N-5）都已执行；
  - 固定下限仍为 11 个；
  - `kos.*` extension 版本仍为 `"1.0-proposed"`；
  - Kit / 项目边界：S1 没有往 Kit 合同中写入任何 adopter 数据。
- **记录不一致：** 唯一的一处是 R2S1-01（AUTH scope 文本与 Human 后续许可不一致），其余都是 Note。

---

## 7. 明确非声明

- 本核对**不是** Accept：不认可、不修改任何 Decision；不认定 S2 的 Entry 已经满足；不签发、不消费、不修改任何 AUTH；不授权 S2–S10、任何 merge、任何分支删除（含 RES-10）、revert、tag、Release、`VERSION` 或修改 adopter。
- 全程只读；没有 clone；没有在 GitHub 上做任何写入；没有 commit 或 push；没有修改 `/workspace/kw001` 下的任何文件（只读取了 `s1-work/`、`human-seen/`，并执行了 `git worktree list`）。
- Human 15:23 的会话确认由 Executor 转录，本 lane 无法核实。
- C-1 的命令形式与 C-2“S1 期间从未建过 worktree”都无法由平台证明，只能如 §3 所述部分佐证。其他机器没有核实。
- 处置记录“§6 追加 4”中 16 项处置的实质，以及 Quality 的条件 C-1..C-5，本 lane 没有评价。
- 本核对的独立性资格由 Human 判定。

## 8. 收尾状态

- **已授权**（现有记录，本核对未授予任何授权）：
  - `PD-KOS-WORKSPACE-001-PHASE-R2`（`accepted`）及其 M-S1..S9 / M-REC 条款；
  - `AUTH-KOS-WORKSPACE-001-R2`（`active`）；
  - `AUTH-KOS-WORKSPACE-001-R2-BRANCH-DELETE`（`active`，`unconsumed`）；
  - Human [H] 第 3–7 项（会话确认，见 R2S1-01）；
  - Assignment `lifecycle: active`。
- **待授权 / 待 Human：**
  1. R2S1-01：把 [H] 第 4–6 项接入记录链，或书面确认现有记录方式足够（S2 合并前）；
  2. S10 的 merge、revert、版本、tag、Release 各需独立授权；
  3. R-b 的独立性认定。
- **Blocker：无。** S2 可以开始；S2 合并须满足 §3.1 与 §7.4 第 9 项（含本报告的 findings），以及 §1 的 C-1、C-2（T3 期限 2026-10-02 09:56:29 Asia/Shanghai）。
