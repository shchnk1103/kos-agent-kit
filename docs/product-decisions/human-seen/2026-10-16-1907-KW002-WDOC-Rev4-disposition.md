# KOS-WORKSPACE-002 W-DOC Rev 4 正式审阅 findings 处置（供 Human 逐字确认）

**确认方式：** 回复中逐字写出：“确认 KW002 W-DOC Rev 4 处置 `2026-10-16-1907-KW002-WDOC-Rev4-disposition.md`，sha256 `<本文件完整 sha256>`，全部按默认（N-1..N-21）”。若有项不按默认，逐项写明。确认时间以聊天时间戳为准，记为 +08:00。

**本文件的边界：**
- 本文件在 `AUTH-KOS-WORKSPACE-002-PLAN`（`plan_only`）下起草，只是处置草案。
- 不接受任何 Decision，不签发任何 AUTH，不授权 S1、分支、推送、PR、merge 或任何删除。
- 确认本文件只授权按下列默认出 WD/WA Rev 5 草案。W-DOC 的接受与签发仍以你逐字确认 Rev 5 的确认原话为准（第 3 节）。
- Codex 自动审阅已按你 2026-10-16 15:56 +08:00 的裁定关闭：W-DOC 的任何一步都不等待 Codex，不发 `@codex review`，PR 描述写「未经 Codex 审阅（已关闭）」。

**缩写：**
- QW = `/workspace/kos-ws-002-review/W-DOC-Rev4-review-quality.md`（26393 B，`1d2dc02d907cd407d8952a3befdfc730f9defe7e95721ead52e60ef75a9a2654`）
- AW = `/workspace/kos-ws-002-review/W-DOC-Rev4-review-architecture.md`（30648 B，`fadacad20fa24982db62295bca20e491ec716578218b0ddbb44769222628fde8`）
- 两份 sha256 都由 Executor 复算，结果一致。
- WD = phase doc Rev 4 `2026-10-16-1845-KW002-WD-rev4.md`（`6a1e338c…05c2`，blob `7cd25ddf…e301`）；WA = `2026-10-16-1850-KW002-WA-rev4.md`（`4be03dfb…572a`）。
- Kit 行号以 `main` `014fea1d7f74b9cf7125027f1327b83dd8dc14c8` 为准。

## 0. 事实

- **结论：** 两条 lane 都是 **Pass with conditions**。
  - QW：Medium 为 Q-01..04，Low 为 Q-05..11，另有 Info-1..5。没有 Blocker。
  - AW：Major 为 A-01、A-02，在修正之前不宜进入 Human 确认；Minor 为 A-03..08；Note 为 A-09..12。条件是 C-1（A-01、A-02）和 C-2（A-03..08）。
- **两条 lane 独立复现、结果一致的部分：**
  - Executor 在 `014fea1d` 导出副本上的 S1 dry-run：正常路径 `[KOS2006]`；`--lifecycle` exit 0，KOS3418 ×3，两项都是 `bound`；`--consistency` 与 `--closeout` exit 0。
  - 4 个负对照：KOS3306、KOS3403、KOS3305、KOS3111。
  - `bash tests/run.sh` 386 OK。
- **WD 7.5 的 W0 事实：** 两条 lane 都用 GET 逐项核实，全部一致。H-check 报告的 sha 由 QW 核实，AW 只记录了字符串。
- **其他确认：** 两条 lane 都认可 Codex 段落、WA → WD 的单向绑定以及 AUTH 的 `kind: sha256`。
- **披露：** 两条 lane 都写明与执行线共用同一台 box 和同一 gh 账号 `shchnk1103`，也都写明没有读对方的产出。

## 1. 处置项

### 需要你留意（默认可以直接确认）

**N-1（AW A-01 Major；QW Q-03 Medium，Q-11 后半）未登记工作 PR head 的列举与定稿**
- **问题：** `w-doc-1` 下工作 PR head 不登记为台账行，但没有任何工具模式能列举这些 head。结果是：
  - `--closeout` 在 `rows: []` 上空洞通过，"closeout 必须定稿"无法机械核对；
  - T2 `branch_lingering` 不知道该检查哪些 head（`mode_timeliness` 以 `res_id` 为键，`kos_ledger_check.py:881-933`）；
  - V-WDOC-2/3 写不出确定的 fixture。
- **默认：fix（Rev 5）。** 采用"平台列举 + 结构化定稿"：
  1. **列举来源：** `kos.resource-ledger` 加可选键 `carrier_prefix`（002 取 `"kos-workspace-002/"`）。新增只读列举：分页 GET `pulls?state=all&base=main`，按 `head.ref` 前缀过滤（GitHub 不支持按前缀查询 head）。每页响应体记 raw sha256；任何一页失败都报 `hosting_observation_unavailable`，exit 2。离线时用 `--observations` 中的 PR 字段（与 N-5 共用）。
  2. **结构化落点：** `kos.resource-ledger` 加可选数组 `carrier_history`。每项记录：`pr`、`head_ref`、`head_sha`、`merge_commit`、`merged_at`、`head_ref_deleted_at`、`deletion_before`、`raw_sha256`。它不是台账行，不产生 T0–T5 义务。定稿时由下一个工作 PR 或 closeout 写入。History 正文仍然保留一份叙述。
  3. **`--closeout`（`w-doc-1`）：** 列举出的每个已合并 PR，都必须在 `carrier_history` 中有一项，并且与查询一致；缺项或不一致报 `ledger_drift`，阻止 `closed`。
  4. **`--timeliness`（`w-doc-1`）：** T2 以 head 分支名为键，输入是列举结果（或离线 events 中 `merged` 与 `branch_absent` 事件，带 PR 号、head 名和时刻）。
  5. **新增 V-WDOC：**
     - 未定稿时阻止 `closed`；
     - 列举失败时 exit 2；
     - T2 的 24h 边界：23h59m 不报，24h01m 报；
     - 一个已合并 PR 在 `carrier_history` 中缺项。
- **W0 的处理：** 前缀列举会找到 PR #51（`kos-workspace-002/w0-founding`）。所以 S1 除了在 History 写入 W0 事实，还要把 #51 写进 `carrier_history` 的第一项，值取 WD 7.5。
- **理由：** 两条 lane 都指出这是新规则唯一的机械缺口。只靠平台列举，定稿值仍然留在散文里，`--closeout` 没有东西可比；只靠 envelope 清单，又会漏掉没写进清单的 PR。两者结合，才能让 fail-closed 成立。
- **代价：** schema、evaluator 与 parity 用例多两个可选键，都在 S1 已经要改的文件内。
- **其他选项：** 只用 envelope 清单，不做平台列举。实现更省，但会漏记。不推荐。

**N-2（AW A-02 Major）W-DOC Exit 与 W1 Entry 的时序循环**
- **问题：** WD §8 的 Exit 要等"W1 第一个工作 PR 合并"；plan:18 规定 W1 的 Entry 是"W-DOC closeout"；而 W-DOC closeout 又只能由 W1 的第一个工作 PR 承载，因为例外名单里没有"phase closeout"这一类。三者无法按序满足。
- **默认：fix（Rev 5），作为 phase doc 内对 plan Exit 的解释，不改 plan。**
  1. W-DOC 的 Exit 在"S1 合并 + WD-3 第 8 项合并后只读核对全部符合 + CI 绿 + V-WDOC 全部通过"时判定。
  2. "没有新增独立写回或记录 PR"改为 W-DOC closeout 的核对项，在载体 PR 合并前执行：区间从 S1 的 `merged_at` 到载体 PR 的最终 `H`，用 `gh pr list --repo shchnk1103/kos-agent-kit --state all --search "merged:>=<S1 merged_at>"` 或 N-1 的列举只读核对。
  3. W-DOC closeout（S1 的合并后事实、`carrier_history` 定稿、AUTH-WDOC 消费、Exit 证据）由 W1 的第一个工作 PR 承载，并且**作为该 PR 最早的提交，先于任何 W1 实现提交**。W1 的 phase Decision 按 plan:8 也随这个 PR 落库，所以 W1 的 Entry 在同一 PR 内先行满足。W1 的 phase doc 要写明这一顺序。
  4. **兜底：** W1 被拒或停止时，W-DOC closeout 随例外名单第 2 类（拒绝或停止 W1 的 Decision 原字节）落库；002 整体收尾时随第 1 类落库。
- **理由：**
  - plan:17 的 Exit 只写"之后没有新增独立写回 PR"，没有规定观测窗口的终点。把它移到 closeout 核对，没有改变 plan 的 Exit、scope 或阶段顺序，所以按 plan:10 不算 substantive。
  - 在同一个 PR 内先 closeout、后实现，与 plan:8"阶段 Decision 可以和第一个工作 PR 一起落库"同构。
- **你的裁定点：** 是否同意把它作为 phase doc 内的解释。默认：同意。不同意时就改走 plan revision，需要新的 Plan Decision。

### 其余 fix（Rev 5）

**N-3（AW A-03 Minor；QW Q-04 Medium）"工具 advisory"的声称**
- **问题：** 3.7"记录 PR 一律视为违规，`kos-plan-check` 报 advisory"和 V-WDOC-10 的"工具 advisory"，都没有点名工具、mode、token，也没有测试；`scripts/kos_plan_check.py` 不在 §5 和 AUTH `scope` 中。
- **默认：fix，删除工具声称，改为文本审阅项。**
  - 3.7 末句改为：记录 PR 违规由合并前只读核对和 W-DOC closeout 的区间核对（N-2）发现，交 Human。
  - V-WDOC-10 改为：`t1-t5` 台账的输出与修订前逐字节相同（工具侧不变），另加一条文本核对。
- **理由：** "记录 PR"要按 PR 的路径集合和例外类别判定，做成 `kos_plan_check` 的新 mode 是一项独立设计，会扩大 S1。N-1 的列举已经给出机械的数据来源，以后可以由 W3 或单独的 phase 做成工具。

**N-4（AW A-04 Minor；QW Q-01 Medium；开放问题 2 的补充）S1 的精确文件清单与 AUTH 消费核对**
- **问题：** WD-3 第 5 项要求"只涉及 AUTH `scope` 所列的文件"，但 `scope` 是散文，含"including fail-closed fixes revealed by tests"，无法机械核对。`ops/planning-lifecycle.md:89-90` 要求的 `--assignment-diff` 也没有执行。
- **默认：fix。**
  1. WD 7.1 列出 S1 的**精确路径集合**，AUTH `scope` 按路径逐个写出：
     - ops 4 个；templates 2 个；schema 1 个；scripts 2 个；
     - 测试文件逐个点名，新文件放在点名的 fixture 目录下；
     - `CHANGELOG.md`；
     - 记录 5 个：phase doc、Decision、AUTH-WDOC、Assignment、plan-only AUTH；
     - human-seen 2 个：WA、确认文件；
     - `docs/reviews/` 7 个：正式审阅 2、Rev 5 差异核对 2、实现审阅 2、W0 H-check 1。
     - "测试暴露的 fail-closed 修复"限定在这些路径内。需要清单外的路径就停止，按 N-15 处理。
  2. WD-3 第 5 项改为：`git diff --name-status origin/main...H` 的路径集合 ⊆ 该清单。新增文件全部是 `create mode 100644`。打开 PR 时把 `origin/main...R` 的 name-status 全文冻结进 PR 描述，由实现审阅逐条确认；`H` 等于冻结清单加上两份实现审阅报告。
  3. 原字节文件的 sha（WA、确认文件、4 份 W-DOC 报告、H-check 报告）等于确认原话、确认文件或 WD 7.5 所列。
  4. AUTH 消费：WD 7.3 写出 `kos_plan_check --assignment-diff --step <S> --allowlist <json> --base origin/main --head H` 的 allowlist 内容，结果写进 PR 描述。Rev 5 起草时先在 scratch 上实测这个模式能否作用于 AUTH 文件；不能时，改为按 :89-90 后半句由人工逐行确认，并写明理由。

**N-5（QW Q-02 Medium；AW A-11 Note；开放问题 1）`--discover-prefix` 结合 PR 查询的 fail-closed**
- **裁定（开放问题 1）：** 按默认改工具（`open_pr_head`）。两条 lane 都支持。
- **默认：fix。** `w-doc-1` 下，只有"**恰好 1 条** open PR，并且其 `head.sha` 等于该 ref 的 sha"时才列为 `open_pr_head`。其他情形一律 fail-closed：
  - 有 2 条以上 open PR，或 sha 不等，都报 `resource_unregistered`，exit 非 0；
  - 查询失败报 `hosting_observation_unavailable`，exit 2，阻止后续步骤。
  - PR 查询的响应体记 raw sha256。
- V-WDOC-13 增加 (d) 多条 open PR、(e) sha 不等。
- **实现要求（写进 §5，也列入实现审阅清单）：**
  - `observe_live` 保留 `ls-remote` 返回的 sha；
  - 离线 `--observations` 增加 PR 字段；
  - 扩展 `kw.Observer` 接口，加入 `pulls?head=`、issue events 与 activity 的方法，并保持 raw sha256 记录；
  - 13 的各情形同时覆盖离线和在线两种输入。

**N-6（AW A-05 Minor；QW Q-07 Low）合并前的祖先核对与未声明的记号**
- **默认：fix。** WD-3 第 4 项改为：
  - 合并前 GET `branches/main` 的 `commit.sha`，记为 `B`；
  - `B` 必须等于 PR 的 `base.sha`；
  - 先 `git fetch origin refs/pull/<N>/head`，再确认 `git merge-base --is-ancestor B H`。
- 这样 tree 相等的前提在合并之前就得到保证。`B` 加进命令变量声明（WA 的落库变换段与 WD-3 的"命令变量"段），删去 `<base.sha>` 记号。

**N-7（AW A-06 Minor）CI 前置条件**
- **默认：fix。** WD-3 第 2 项改为：GET `commits/H/check-runs` 中**全部** check run 都是 `completed`，`conclusion` 属于 `success`、`neutral` 或 `skipped`；其中 `tests (3.10)` 与 `tests (3.12)` 都必须是 `success`。
- **理由：** `main` 未受保护，GitGuardian 之类的安全扫描失败时，原写法不会阻止合并。

**N-8（AW A-07 Minor；QW Q-08 Low）activity 查不到的处理**
- **默认：fix。** WD 3.4 (iv) 与 WD-3 第 8 项统一引用 `ops/workspace-resources.md:218-220`：
  - 24 小时内至少间隔 5 分钟重试一次；
  - 仍查不到，就在 History 和 `carrier_history` 中记为"事后 SHA 不可验证"，并交 Human；
  - `before` 不等于 `H` 时立即停止，不重试，不恢复。
- 端点写为 `repos/<o>/<r>/activity?activity_type=branch_deletion&ref=refs/heads/<branch>`（QW 对 PR #51 实测可用）。删去 3.4 (iv) 中有歧义的"第四节"。

**N-9（AW A-08 Minor；QW Q-06 Low）S1 记录更新漏写的字段**
- **默认：fix。** WD 7.1 补写以下 3 项：
  - `phase_docs` 项含 schema 必填的 `phase: "W-DOC"`。
  - `kos.resource-ledger` 的 `version` 取 `"1.0-proposed"`。理由是 002 的其他 extension 都是 `1.0-proposed`，AS 的 Q4 写明"先不转；W-DOC 之后再决定"。按 `ops/workspace-resources.md:28-31`，这类记录只能以 `--accept-proposed` 读取，不能作为授权依据；授权链仍由 Decision 与 AUTH 承担。
  - `responsibilities.executor` 列入同步项，改为包含 W-DOC S1。

**N-10（QW Q-05 Low；AW A-10 Note）V-ARC-12 改写的断言强度与独立性**
- **默认：fix。** 改写后的 V-ARC-12 满足以下 4 点：
  - 测试自己解析 envelope，推导 `state == live` 的集合，不调用被测工具的解析代码；
  - 加子集守卫：live 集合 ⊆ 原来的 17 个 RES id，并且非空；
  - 保留 depth-1 分支对 KOS3123 集合的断言；
  - 加参数化入口，让 V-WDOC-9 能指向变异后的 docs。
- 措辞改为"对新增不弱；对减少，由 001 History 的追加更正审阅"。

**N-11（QW Q-09 Low）前置条件 6 的期望事先钉定**
- **默认：fix。** WD 7.3 写出 `H` 上的期望：
  - scratch-root 恰好 `[KOS2006]`；
  - `--lifecycle` exit 0，诊断恰好为 KOS3418 ×3；
  - `--consistency` 与 `--closeout` exit 0，诊断恰好为 KOS3418 ×3。前提是 S1 的 schema 已经认识 `carrier_rules`；若 S1 实测得到不同的确切列表，就在实现审阅时作为条件处理，不在合并前临时改期望。
  - `tests/run.sh` 的总数等于 386 加上 PR 描述在 `R` 时写明的新增数。

**N-12（QW Q-10 Low）V-WDOC-8 的对象**
- **默认：fix。** 对象限定为例外名单 PR（3.7 第 1–4 类）。期望写成：没有 T2/T3 到期条目；合并后仍然存在时，由 `--discover-prefix` 报 `resource_unregistered`。与 V-WDOC-7 对齐。工作 PR（包括承载定稿的 W1 首个工作 PR）照常受 T2 约束。

**N-13（QW Q-11 前半）缺测试的规则**
- **默认：fix。** 补 V-WDOC 用例：
  - T3 的新语义：下一个工作 PR merge 之前必须已有 reconcile；
  - `--query-prs` 输出派生值和 raw sha256；
  - 事件 kind `branch_absent` 的解析。
- 编号接在 N-1、N-5 新增的用例之后，`scope` 与 Exit 的 V-WDOC 范围同步。

**N-14（AW A-09 Note；QW Info-3）`carrier_rules` 的先决条件与版本语义**
- **默认：fix（成本低）。** WD §2 加一条通用规则："只有当 base 或同一 PR 中的 schema、evaluator 与工具已经支持 `carrier_rules`（以及 N-1 的两个键）时，记录才能写这些键"。
- 同时写明：旧 Kit 读取带这些键的记录时，`kos_plan_check` 与 `kos_ledger_check` 报 KOS3403（fail-closed），`kos_validate` 本身不报。`CHANGELOG.md` 也写明这一点。

**N-15（开放问题 3；QW §9.3；AW §9.3）两轮审阅的规则**
- **裁定（开放问题 3）：** 按默认采用两轮审阅：正式审阅 phase doc 与 WA（现在这一轮及其差异核对）→ S1 实现审阅。合并前还有一次对最终 `H` 的只读核对。
- **默认：fix。** WD 7.3 补写：
  1. 实现审阅的 `R` 必须是含全部实现与记录的 head。
  2. 实现审阅提出需要改代码的条件时，`R` 会变：修复后由两条 lane 对"旧 `R`..新 `R`"做 diff-only 复审，报告同样落入 `docs/reviews/`，N-4 的清单相应增加。
  3. 实现中如果发现 phase doc 本身需要修改（例如 N-1 的列举方式不可行），就**停止**。这属于 `phase_doc_digest_changed`：出 phase doc 新 revision，重新审阅、重新确认，不能在 S1 内以"fail-closed fix"消化。

**N-16（开放问题 2）S1 落库 WA 原字节、确认文件、W0 H-check 报告**
- **裁定（开放问题 2）：** 按默认三者都按原字节落库。原话文件保持 box-only，与 W0 相同。两条 lane 都支持。
- **默认：fix。** 三者的 sha 列入 N-4 的冻结清单。WD-3 第 5 项写成"原字节 sha 等于确认原话、确认文件或 WD 7.5 所列"。

**N-17（QW §3 表、Info-2、Info-4）V-WDOC 表的精确化**
- **默认：fix。**
  - V-WDOC-1：写明 `--git-dir` / `--default-branch` 的取法；旧脚本基线取 `git show 014fea1d:scripts/kos_ledger_check.py`，放进 scratch。
  - V-WDOC-4：raw sha256 指响应体原字节。
  - V-WDOC-7：期望写 token `resource_unregistered`（drift 值为 `unregistered`）。
  - V-WDOC-12：标明是回归项，有区分力的是 V-WDOC-13 (a)。
  - V-WDOC-2/3：输入按 N-1 定义。

**N-18（QW Info-1）行号**
- **默认：fix。** WD §4 中 `LiveObserver` 的引用改为 `kos_ledger_check.py:1173-1205`。

**N-19（QW Info-5）重新开启 Codex 后出现的评论**
- **默认：fix（一句）。** WD 7.4 与 WA 的 Codex 段补一句：你在自己账户中重新开启 Codex 后，如果 PR 上自动出现了 Codex 评论，就记入 PR 描述，但不构成前置条件；要把它加回合并条款，仍需后续 revision 或 Decision。

### 不需要动作

**N-20（AW A-12 Note；沿用 W0Rc-02）**
- **默认：accept，记录在案。** 确认文件自身的 sha 只由 PR 描述承载。你确认的是原话，原话绑定 WA 和全部报告，确认文件的 sha 表可以复算，所以没有缺口。WD 7.5 中 H-check 报告的 sha 由 QW 核实。

**N-21（两份报告的独立性披露）**
- **默认：accept。** 沿用 W0 的认定（M-21，你 2026-10-16 15:28 确认；001 [RAD] G-13）：共用 box 与 gh 账号不构成不独立。

## 2. 计数与开放问题

| N | 来源 | 严重度 | 处置 | 需裁定 |
|---|---|---|---|---|
| N-1 | A-01 / Q-03 / Q-11（后半） | Major / Medium / Low | fix | 随确认（方案选择） |
| N-2 | A-02 | Major | fix（phase doc 内解释） | **是**（解释还是 plan revision） |
| N-3 | A-03 / Q-04 | Minor / Medium | fix（删除工具声称） | 随确认 |
| N-4 | A-04 / Q-01 | Minor / Medium | fix | — |
| N-5 | Q-02 / A-11 / 开放问题 1 | Medium / Note | fix | 开放问题 1 按默认 |
| N-6 | A-05 / Q-07 | Minor / Low | fix | — |
| N-7 | A-06 | Minor | fix | — |
| N-8 | A-07 / Q-08 | Minor / Low | fix | — |
| N-9 | A-08 / Q-06 | Minor / Low | fix | — |
| N-10 | Q-05 / A-10 | Low / Note | fix | — |
| N-11 | Q-09 | Low | fix | — |
| N-12 | Q-10 | Low | fix | — |
| N-13 | Q-11（前半） | Low | fix | — |
| N-14 | A-09 / Info-3 | Note / Info | fix | — |
| N-15 | 开放问题 3 | — | fix | 开放问题 3 按默认 |
| N-16 | 开放问题 2 | — | fix | 开放问题 2 按默认 |
| N-17 | Info-2 / Info-4 / QW §3 | Info | fix | — |
| N-18 | Info-1 | Info | fix | — |
| N-19 | Info-5 | Info | fix | — |
| N-20 | A-12 | Note | accept | — |
| N-21 | 独立性披露 | — | accept（沿用 M-21） | — |

两条 lane 的 28 个 ID 全部对应到处置项：QW 有 Q-01..11 和 Info-1..5，AW 有 A-01..12。没有任何一项按 `accept` 接受一个已知缺陷。AW 的条件：C-1 → N-1、N-2；C-2 → N-3、N-4、N-6、N-7、N-8、N-9。QW 的条件 Q-01..04 → N-4、N-5、N-1、N-3。

**开放问题 4（WA 绑定 WD 的 sha，WD 一改 WA 就要出新版）：** 两条 lane 都没有异议，属于设计上的预期。Rev 5 同时出 WD 和 WA。

## 3. 后续步骤（确认本文件之后再做，现在不做）

1. **Rev 5 草案：** 用新的时刻命名，例如 `2026-10-16-HHMM-KW002-WD-rev5.md`、`…-WA-rev5.md`，另附 Rev 4 → Rev 5 变更清单，逐条把每个 hunk 对应到 N 项，hunk 数用 `diff -U3` 实测。打一个 tar。Rev 4 的文件按原字节保留。
   - **WD：** N-1..N-19 中涉及 phase doc 的部分。`phase_docs.revision` 改为 5。
   - **WA：** 绑定 WD Rev 5 的 sha 与 blob。处理 WD-3（N-4、N-6、N-7、N-8、N-16、N-19）、AUTH `scope`（N-1、N-3、N-4、N-13）、Codex 段（N-19）和 D 节原话模板。
   - **起草前在 scratch 上实测：** `--assignment-diff` 的用法（N-4），以及带 N-1 新键时的负对照。
2. **双 lane 差异核对：** 只核对 Rev 4 → Rev 5 的 diff，以及各 N 项是否落实。报告按原字节落入 `docs/reviews/`。
3. **确认文件与逐字确认：** 差异核对报告交付之后，Executor 按 WA Rev 5 D 节制作确认文件，附机械核对结果。你逐字确认其中的原话。原话绑定：
   - WD Rev 5 的 sha256 与 git blob；
   - WA Rev 5 的 sha256；
   - 两份 Rev 4 正式审阅报告（QW、AW）的 sha256；
   - 两份 Rev 5 差异核对报告的 sha256。
4. **之后才开 S1：** 确认之后，`PD-KOS-WORKSPACE-002-PHASE-WDOC` 与 `AUTH-KOS-WORKSPACE-002-WDOC` 才随 S1 落库，并由工程师 bot（`7fa7acdf-f85c-45b8-888a-b9fdf8f375c8`）开 S1。两项禁令持续有效。KOS-WORKSPACE-001 不变。
5. **Codex：** 全程不等待 Codex，不发 `@codex review`，PR 描述写「未经 Codex 审阅（已关闭）」，依据你 2026-10-16 15:56 +08:00 的裁定。
