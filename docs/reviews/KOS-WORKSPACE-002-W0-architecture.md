# KOS-WORKSPACE-002 W0 立项草案：Architecture lane 只读审阅

- **Lane：** Architecture（只读）
- **审阅时刻：** 2026-10-15 22:53 +08:00
- **审阅依据：** Human 2026-10-15 22:41 +08:00「全部按默认，先发两位审阅者审 W0」
- **基线：** `kos-agent-kit` `main` `bedee83cd65dee5148d6475b5f971de183adf097`（只读 clone `/workspace/kw001/wbrlg-audit/kos-agent-kit`，`git rev-parse HEAD` 相同，工作树干净；远端 `main` 经 `gh api` GET 相同）
- **披露：** 审阅者为 `KOS Architecture Reviewer`（agent id `fcb4dac4-3537-48b6-9d1b-1659f0fe9f9e`），独立于执行线（iOS开发大师 / Executor），受 DoubleShy0N 指派为 Architecture reviewer。如实披露：与执行线共享同一台主机（box）与同一 gh 账号 `shchnk1103`。本报告不自行认定独立性，是否满足 required-independent 由 Human 最终判定。
- **Quality lane：** 本报告未查阅 Quality lane 的任何输出。

## 1. 结论

**Pass with conditions。**

W0 的方向与 Kit 合同大体一致：不启用 L-01 台账、记录随立项 PR、合并后事实查询派生，这些做法都不触发现行的写回规则。但草案按现状被确认后会出现以下问题：

1. merge 授权没有明示覆盖 `ops/workspace-resources.md:222`；
2. merge 授权没有记录载体，也没有条款 ID；
3. 合并与删除缺少前置条件，包括 head sha 绑定、Codex 检查、对 CI 的实际核对；
4. 确认原话没有绑定记录草案的字节；
5. Assignment 的 `kos.planning` 不合 schema，`kos_plan_check --lifecycle` 退出 2。

这五项都是文本修订，可以在 Human 确认之前完成。条件 C-1..C-6 见第 5 节。满足之后，再做一轮 diff 核对。

## 2. 输入

| 文件（`/workspace/kw001/human-seen/`） | 字节 | 行 | sha256 | 角色 |
|---|---|---|---|---|
| `2026-10-15-2230-WBRLG-gap-audit-plan-draft.md` | 32352 | 278 | `ea9c3458a8154e09bfe58e7897d843d62ff694ed97fda9fd4389e5a1c70a1730` | 设计输入 |
| `2026-10-15-2300-KW002-founding-change-map.md` | 6514 | 62 | `a53bb0cfbf47a3a8e2627964848e52618899b2a78433f6523e65868b6d7d5244` | 审阅对象 |
| `2026-10-15-2305-KW002-assignment-draft.md` | 9089 | 115 | `8a79953f86b0d36b45055aa20e02463a0df7c9e527ac48a3a50b0900ff025129` | 审阅对象 |
| `2026-10-15-2310-KW002-approach-decision-draft.md` | 3793 | 47 | `dc835514b10b45ea800bda7c72d9ec545e92e39e6399df0b115fa9ec8d423c51` | 审阅对象 |
| `2026-10-15-2315-KW002-plan-draft.md` | 4652 | 40 | `28482d2962db6b9405b8e32af81415615c4bf3049f13e7eaa821df2d9417cb62` | 审阅对象 |
| `2026-10-15-2320-KW002-plan-decision-draft.md` | 2765 | 44 | `a8f27003289b38bcd44c8bfda498e42d3f5d50646a7d44d5cfca883bd8f29ed3` | 审阅对象 |
| `2026-10-15-2325-KW002-plan-only-auth-draft.md` | 3741 | 47 | `7c90d2a077adb02a43d6377f03772cdf859401bfb1760be3452cb020952e92ec` | 审阅对象 |
| `2026-10-15-2330-KW002-W-DOC-phase-doc-draft.md` | 13272 | 138 | `08ad7033281be847f3748f79bdf2daa734fcc3686f6a0936b3b5a463b5055ae6` | 仅参考 |
| `2026-10-15-2340-KW002-W-DOC-decision-auth-draft.md` | 5884 | 78 | `5af14825e0986fbc8b48d41395c896dd272f1d101784a28a90fc7d1b9f1dd0a3` | 仅参考 |

所有 sha256 都由本 lane 对文件重新计算，与派单给出的缩写一致。文件名中的时刻是 2300–2340，实际 mtime 是 22:30–22:34，以下引用一律用文件名。下文用这些简称引用草案：CM = 2300，AS = 2305，AP = 2310，PL = 2315，PD = 2320，AU = 2325，WD = 2330，WA = 2340。Kit 文件的行号都按 `bedee83`。

### 2.1 本 lane 的只读验证（只在 scratch 中进行）

- **scratch 树。** `git archive bedee83` 解压到 `/workspace/kos-ws-002-review/w0ra/tree`。草案的落库形态是 scratch 中模拟出来的：去掉第 1 行注释，占位填入测试值。
- **plan 的预期字节。** 假定"去掉第 1 行"，plan 的预期值为：
  - sha256 `44094a8e5f75c2f7c6574b437d0fc8183006a36e3c98d13f1d0f3e1525b5d070`
  - git blob `f7ae3f7151612317a65ebc84454a5bd1a505a5eb`
  - 4483 B
- **scratch-root 的构造。** 沿用 `tests/test_kos_templates_scratch.py:33-45`：`templates/` 加 001 的全部记录，Decision 放在 `docs/decisions`。在此之上加入 002 的四份记录。
- **`kos_validate --as-of 2026-10-16T00:00:00+08:00`。**
  - 只有 001 时：只报 `KOS2006`。
  - 加入 002 后：exit 0，但多出 3 条 `KOS2243`（见 W0Ra-06）。
- **`kos_plan_check --lifecycle KOS-WORKSPACE-002 --accept-proposed`。**
  - 按草案原样：exit 2，报 `KOS3403` `$: missing plan_git_blob`。
  - 只补 `plan_git_blob` 并放入 plan 文件：exit 0，只报 `KOS3418`，`plan_approval.binding.classification: bound`。
  - 不加 `--accept-proposed`：exit 2（`1.0-proposed`，符合预期）。
- **完整测试。** 在 scratch clone 中按 CM §2 的路径放入全部 W0 文件，两份 review 报告用占位代替。`bash tests/run.sh` 结果：386 tests OK；`git diff --check` 无输出。
- **`gh api`（只用 GET）。** 仓库 `private: true`，`delete_branch_on_merge: false`，`allow_squash_merge: true`。
  - `branches/main` 返回 `protected: false`，`required_status_checks.enforcement_level: off`。
  - `branches/main/protection` 与 `rulesets` 都返回 403：「Upgrade to GitHub Pro or make this repository public to enable this feature.」
  - `kos-workspace-002/w0-founding` 没有对应的 PR，`refs/heads/kos-workspace-002*` 为 0 个，当前没有 open PR。
  - workflow 只有 `tests`（`.github/workflows/tests.yml`）。
- **Codex 历史。** 搜索 `is:pr commenter:chatgpt-codex-connector[bot]`，命中 PR #27–#37 共 10 个；`reviewed-by` 命中 7 个。#48、#49、#50 的 reviews、comments、reactions 都为空。
- **`gh pr merge --help`（gh 2.46.0）。** `-d, --delete-branch  Delete the local and remote branch after merge`；`--match-head-commit SHA` 可用。
- **CM §3.5 提到的 box clone。** `/workspace/kw001/kw002-work/kos-agent-kit` 目前不存在。

## 3. 发现

### W0Ra-01（Major）merge 授权没有明示覆盖 `ops/workspace-resources.md:222`

- **证据。**
  - `ops/workspace-resources.md:222` 规定：「清理工具永不删除远端分支；merge 时不使用合并时删除分支的选项。」
  - 确认原话 CM:54 第 (4) 项只写「全部 check 绿后 squash-merge，并在合并时删除 head 分支」。
  - CM:44 只论证满足「现行 Stop Condition」，也就是 001 的 `docs/assignments/KOS-WORKSPACE-001.md:723-724`：merge 授权须写明是否删除 head；同时论证 :96-97 不适用。CM:44 完全没有提到 :222。
  - AS:61、AS:110 以及 AU:45 同样没有提到 :222。
  - PL:10 只要求 merge 授权"写明是否删除"。
- **分析。**
  - L-01 合同整体 opt-in（:3-4），002 在 W0 不带台账，所以可以主张 :222 不约束 W0。但 :222 的后半句是对 merge 操作本身的一般规定，并没有限定在台账行上。
  - Human 已经要求把对 :222 的推翻写进 merge 授权。
  - CM:40 说 W0「不援引尚未批准的新规则」，但合并时删除恰恰是 WD:43 中 `w-doc-1` 的缺省做法。不写明覆盖，就等于在 W-DOC 获批之前事实上先行采用了新规则，日后可能需要追加更正。
- **附带问题。** CM:62 写「001 是合并时保留，由下一个 PR 删除」，这不完整。001 早期也用过 `--delete-branch`（`KOS-WORKSPACE-001.md:146`、:595、:851），:222 是后来才写入的规则。
- **建议。** 在第 (4) 项写明以下四点，并在 PD（或 W0Ra-02 所建议的条款）与 AS 的 History 中逐字镜像：
  - 本项是对 `ops/workspace-resources.md:222` 后半句的单次例外，只限 `kos-workspace-002/w0-founding`；
  - :222 前半句（清理工具永不删除远端分支）不变；
  - 本项不构成先例；
  - 在 W-DOC 规则落库之前，其他 PR 仍按 :222 执行。

  同时把 CM:62 改为准确的表述。

### W0Ra-02（Major）merge 与删除授权没有记录载体，也没有条款 ID

- **证据。**
  - AU:22 的 exclusions 含 `merge` 与 `remote_branch_delete`。AU:45 说两者由确认原话第 (4) 项单独授权。
  - PD:18 的 outcome 写「approves no ... merge」，AP:18 的 outcome 同样写「authorizes no ... deletion, version, merge」。
  - 第 (4) 项只作为原话的一部分，出现在 PD:16 与 AP:16 的 `decision_source` 字符串中。
  - 001 的做法是给 merge 授权一个 Decision 条款（例如 `PD-KOS-WORKSPACE-001-R1-HD2` 的 HD2-3，见 `KOS-WORKSPACE-001.md:638`、:748）。
  - L-01 的 `merge_authorization_ref` 要求格式「Decision ID + 条款 ID」或「Decision ID + PR 号」（`ops/workspace-resources.md:64`、:192、:208-209）。
- **分析。** 按现状落库，唯一一份 merge 授权就只存在于一段原话引文里。而载有这段引文的两份 Decision，其 outcome 都声明不授权 merge。读者和工具都无法把这次 merge 与删除解析到一个 accepted 条款。W-DOC S1 若要追溯 W0 的合并依据，也没有可以引用的 ID。
- **建议。** 在 PD 正文增设一节「W0 立项合并授权」，条款 ID 例如 `PW0-M1`，写明第 (4) 项的全部内容，包括 W0Ra-01 的例外文本与 W0Ra-03 的前置条件。PD:18 的 outcome 相应改为「approves no merge other than PW0-M1」。AU:45 和 AS:61 都改为引用该条款 ID。

### W0Ra-03（Major）合并与删除的前置条件缺失：head 绑定、CI、Codex、分支占用、本地分支

- **证据。** CM:54 第 (4) 项只有「全部 check 绿后」这一个条件。CM:44 和 AU:45 也没有给出其他条件。实测情况如下：
  - `main` 未受保护，没有 required status checks；protection 与 rulesets 端点都返回 403。因此"check 绿"在平台层面不会被强制。
  - Codex 只出现在 #27–#37。#48–#50 没有任何 Codex 活动，可见自动审阅并不可靠。
  - 用户的共用规则要求：merge 前核对 Codex 的 review comments、inline suggestions、reviews 与 reactions；之后的提交需要 `@codex review`，或者注明未经审阅。
  - `gh pr merge --delete-branch` 会同时删除本地分支（gh 2.46.0 help）。AU:45 却把「本地或远端分支删除」列为不授权，只通过第 (4) 项的「删除 head 分支」为远端开了例外。
  - 预期的合并命令（参考 `KOS-WORKSPACE-001.md:146` 的 `gh pr merge --squash --delete-branch`）没有绑定 head。
- **建议。** 在第 (4) 项（或 `PW0-M1`）中逐条写明以下前置条件。任一不满足即不合并、不删除，交 Human 处理。
  1. **reviewed head。** 记下 PR 当前的 head sha `H`，它必须等于两条 lane 与 Human 所见的 head（见 W0Ra-04）。之后若有任何新提交，`H` 失效，需要重新核对。
  2. **CI。** 对 `H` 跑 `gh pr checks`（或 GET `commits/H/check-runs`），`tests` workflow 的 3.10 与 3.12 两个 job 都必须为 success。由于没有 required checks，这一项必须由 Executor 自己核对并记录 run id。
  3. **Codex。** 按用户规则核对 Codex 的 review comments、inline suggestions、reviews 与 reactions。如果 PR 打开后没有出现 Codex 审阅，或 `H` 晚于 Codex 审阅的提交，由 Human 在确认原话中二选一：
     - 授权 Executor 在本 PR 发一次 `@codex review` 评论（这是 GitHub 写入，目前不在任何授权内）；
     - 在 PR 描述与 History 中写明"`H` 未经 Codex 审阅"。
  4. **分支占用。** GET `pulls?head=shchnk1103:kos-workspace-002/w0-founding&state=open` 恰好只返回本 PR；GET `pulls?base=kos-workspace-002/w0-founding&state=open` 为空集合。
  5. **没有未审提交。** `H` 之后没有新提交；PR 的 commits 列表与 lane 所见一致。
  6. **合并命令。** `gh pr merge <N> --repo shchnk1103/kos-agent-kit --squash --delete-branch --match-head-commit H`。命令要写明运行目录：
     - 如果在 box clone 内运行，就要明确授权同时删除该 clone 中的同名本地分支；
     - 否则在 clone 外以 `--repo` 运行，并注明本地分支在 W1 盘点时处理。
  7. **合并后的只读核对。** GET 确认 PR `merged: true`、`merge_commit_sha`，`refs/heads/kos-workspace-002/w0-founding` 返回 404，issue events 中有 `head_ref_deleted`。若 `head_ref_deleted` 缺失，或分支仍然存在，停止并交 Human，不自行重试删除。

### W0Ra-04（Major）确认原话没有绑定记录草案的字节；落库字节与审阅字节之间没有机械核对

- **证据。**
  - CM:11-19 的表只列出文件名，没有 sha256。
  - 确认原话 CM:54 只绑定两样东西：CM 自身的 sha，以及 plan 的 sha。
  - CM:56 规定确认后由 Executor 改 `status`、填 `decision_source`，然后才开分支。
  - 各草案第 1 行注释不落库（AS:1、AP:1、PD:1、AU:1、PL:1），占位需要在确认时填写。
  - CM:50 规定两份 review 报告原字节落库，但报告审阅的是草案字节。
- **分析。** Human 确认的是清单，而不是 AS、AP、PD、AU 的具体字节。从审阅版到落库版要经过"删注释、填占位、改状态"三种变换，目前没有任何文字规定变换只能限于这些。PR head 也没有任何 lane 或 Human 再核对一次。本轮审阅之后草案必然还会修订（见本报告的各项发现），届时报告所审的 sha 与落库草案的 sha 就会不同。
- **建议。**
  - CM §1 的表增加一列 sha256，写入修订定稿后的 AS、AP、PL、PD、AU。确认原话改为绑定 CM sha，由 CM 间接绑定这几份草案。这样不会形成循环，因为草案中的 CM sha 是占位，确认之后才填。
  - CM 写明允许的落库变换，并且只允许这些：
    1. 删除第 1 行；
    2. 替换列出的占位：`<确认后写入时刻>`、`<确认时刻>`、`<确认原话>`、`<plan sha256>`、`<plan blob>`、`<…>`；
    3. 删除 Status 镜像中的「（Human 确认之后才成立）」（见 W0Ra-06）。
  - 由 Executor 在 PR 描述中给出逐文件 diff：从草案到落库版本，只允许出现上述 hunk。
  - 合并前由一条 lane 或 Human 对 PR head 做一次只读 diff 核对，并把这次核对写进 W0Ra-03 的条件 1。
  - 两份 W0 报告落库时，在 CM 或 History 中注明各自所审的输入 sha，以及最终修订轮的报告。

### W0Ra-05（Major）Assignment 的 `kos.planning` 缺少必填的 `plan_git_blob`

- **证据。**
  - `schemas/kos-planning-v1.schema.json:166-175` 规定 `assignment_extension` 必填 `version`、`plan_path`、`plan_sha256`、`plan_git_blob`、`plan_ref`，且 `additionalProperties: false`。
  - AS:28-40 没有 `plan_git_blob`。
  - 实测 `kos_plan_check --lifecycle` 退出 2，报 `KOS3403` `extension_schema_invalid`（代码见 `scripts/kos_workspace.py:68`）。补上该字段后退出 0。
  - `kos_validate` 与 `bash tests/run.sh` 都不会发现这个问题：前者 exit 0，后者 386 OK。
  - PL:17 中 W0 的验证只写「`kos_validate` scratch-root」。
- **建议。**
  - AS 增加 `"plan_git_blob": "<plan blob>"`，并把它列入 W0Ra-04 的占位清单。
  - PL:17 的 W0 验证增加 `kos_plan_check --lifecycle KOS-WORKSPACE-002 --accept-proposed`（在 scratch-root 中运行，exit 0），以及 `bash tests/run.sh`。
  - 这些结果要求写入 PR 描述。
  - 在 CI 绿之外，把"记录合法"作为单独的合并前置条件，因为 CI 不校验 002 的记录。

### W0Ra-06（Minor）Status 镜像中的说明文字会产生 `KOS2243`

- **证据。**
  - AU:37 为「active（Human 确认之后才成立）」；PD:28 与 AP:28 为「accepted（Human 确认之后才成立）」。
  - `scripts/kos_validate.py:634-638` 把镜像规范化后与 envelope 的 `status` 比较。
  - 在 scratch-root 中实测，这 3 个文件各报一条 `KOS2243`。001 的记录只报 `KOS2006`。
- **建议。** 落库时删掉这段说明文字（列入 W0Ra-04 的变换清单），或者在草案中直接写成最终值，说明文字移到第 1 行注释。

### W0Ra-07（Minor）"plan 原字节"的定义不够精确

- **证据。**
  - CM:30 写「plan Rev 1 原字节（等于 2315 草案正文）」，PL:1 写「下面一行之后的字节就是要落库的」。
  - 确认原话 CM:54 需要填入 plan 的 sha256。
- **建议。** CM:30 改为「2315 草案第 2 行起的全部字节，末尾保留换行」。同时在 CM 中给出预期值，供 Human 在确认时对照：
  - sha256 `44094a8e5f75c2f7c6574b437d0fc8183006a36e3c98d13f1d0f3e1525b5d070`
  - git blob `f7ae3f7151612317a65ebc84454a5bd1a505a5eb`
  - 4483 B

  这些是本 lane 在 scratch 中计算出来的。若 PL 再有修订，需重新计算。

### W0Ra-08（Minor）合并后事实与 PLAN 消费的载体只有 W-DOC S1，没有兜底

- **证据。**
  - CM:45 与 AS:53、AS:110 规定：合并后事实（PR 号、squash sha、合并时刻、CI run id、`head_ref_deleted`）由 W-DOC 第一个工作 PR 写入。
  - AU:47 规定：PLAN 的消费随 W-DOC 的第一个工作 PR 落库。
  - WD:120 确实把这两件事列入 S1，WA:58 的 scope 也包含 `docs/assignments/KOS-WORKSPACE-002.md`。
  - AU:26 规定 PLAN 在 2026-12-31 到期。
  - `ops/kos-2.1-operational-maturity.md:18-20` 允许"标为待完成"，但要求由一份可追踪的 closeout 收尾。
  - PL:17 的 W0 Exit 没有提到待完成的事实。
- **分析。** 如果 W-DOC 被 Decision 拒绝、长期停滞，或者 PLAN 在 S1 合并前到期，这些事实就没有承载者。最终只能再开一个 docs-only PR，而这正是 002 要消除的模式。
- **建议。**
  - 在 CM §3.4 中写明兜底：W-DOC 被拒、停止或 PLAN 到期时，事实随 Q3(d) 例外中的"关闭"或"没有工作 PR 时的 Decision 原字节"那一份记录写入（AS:79）。
  - PL:17 的 W0 Exit 加上「合并后事实标为待完成，载体为 W-DOC S1 或上述兜底」。

### W0Ra-09（Minor）删除后的可查询性与恢复路径没有写明

- **证据。**
  - CM:42 说可以用 `gh pr list --head kos-workspace-002/w0-founding --state all` 查到 PR。
  - AS:105 指出仓库是 private。
  - `ops/workspace-resources.md:218-220` 对远端删除后的不一致规定「停止并交 Human 处置，不自行恢复分支」，但 W0 的删除不在台账内，这条规定不覆盖它。
- **分析。**
  - 同名分支日后可能被重建，到那时 `--head` 查询就会有歧义。
  - squash-merge 之后，分支上的提交不在 `main` 上，只能通过 `refs/pull/<N>/head` 访问。
  - 恢复分支（平台的 restore 功能，或 `git push <sha>:refs/heads/<b>`）是外部写入，不在任何授权之内。
- **建议。**
  - 查询命令加上 `--base main`，在 PR 描述中记录 `H`（见 W0Ra-03）。
  - 写明后续的权威查询方式：PR 的 `merged`、`merge_commit_sha`、`head.sha`，以及 issue events 中的 `head_ref_deleted`。
  - 写明"删除后不自行恢复；需要恢复时由 Human 单独授权；`H` 仍可经 `refs/pull/<N>/head` 读取"。

### W0Ra-10（Minor）AUTH 与确认原话没有覆盖 clone 创建、工具安装、worktree 与 GitHub 写入

- **证据。**
  - AU:21 的 scope 只写记录写入与起草，AU:22 的 exclusions 含 `host_or_environment_action`。AU:45 没有提到 clone、worktree、工具安装或 PR 评论。
  - CM:46 提到新建 box clone `/workspace/kw001/kw002-work/kos-agent-kit`，但这个路径目前不存在，确认原话也没有授权创建它。
  - 开分支、push、开 PR 都只隐含在第 (4) 项的「开立项 PR」里。
  - AU:21 写「drafting ... under docs/product-decisions/human-seen/」，读起来像是仓库内路径，而实际草案放在 box 的 `/workspace/kw001/human-seen/`。另外，WD 与 WA 在 AUTH 签发之前已经存在：草案按 Human 22:28 的方向起草，WD:3 却说起草「由 AUTH-...-PLAN 覆盖」。
- **建议。**
  - 在确认原话或 AU:45 中写明以下各项允许与否：
    - 新建 box clone：允许，W0 期间不登记，作为 W1 的第一个登记对象；
    - 不建 worktree；
    - 不安装工具：只用 box 上现有的 `git`、`gh`、`python3`；
    - 允许的 GitHub 写入只限 push 本分支、开本 PR、编辑 PR 描述；`@codex review` 按 W0Ra-03 的条件 3 处理。
  - AU:21 的起草路径改为 box 路径（不入库）。
  - 写明 WD、WA 的现有版本是方向输入下的草案，AUTH 生效之后的修订才是授权起草。
  - 现有的 exclusions（`cleanup_task_resources`，即任何路径的 `kos_cleanup --apply`；`real_environment_operation`；`remote_branch_delete`；`merge` 等）范围是恰当的，没有越界。

### W0Ra-11（Minor）plan 阶段的依赖与 Approach 的顺序不一致

- **证据。**
  - PL:22 中 W4 的 Entry 是「§七 前置条件全部满足」，没有写明文件（应为 `ops/workspace-resources.md:299` 的第七节），也没有要求 W3 closeout。可 W4 的交付是「先 dry-run 再 apply」，而 dry-run 正是 W3 的交付。
  - PL:23 中 W5 的 Entry 是 W2 closeout，授权却写「随 W2 或 W3 的 AUTH」。W2 已经 closeout，它的 AUTH 已经消费，不能再承载 W5。
  - PL:24 中 W6 的 Entry 是 W3 closeout，因此 W6 可以排在 W4 之前。这与 AP:37「W4 → W5 → W6」以及 AP:18「remote last」不一致。
- **建议。**
  - W4 的 Entry 改为「W3 closeout 且 `ops/workspace-resources.md` 第七节的前置条件全部满足」。
  - W5 的授权改为「独立 phase Decision + AUTH，或在 W2/W3 phase doc 中预先列入」。
  - W6 的 Entry 二选一：改为 W4 closeout；或者保留 W3 closeout，但同时修订 AP:37 的顺序。这属于 substantive 修订，必须在 Rev 1 确认之前定下来。

### W0Ra-12（Major，仅参考 W-DOC；不阻断 W0）"平台分支保护替代谓词 3 和 5"的依据不成立

- **证据。**
  - WD:43 写「平台的分支保护和合并前 head 校验替代谓词 3 和 5；谓词 4 天然满足」，WD:135 的风险表也这样写。
  - 谓词 3 要求的是"被删的 ref 本身不是默认分支，不受保护，也没有规则集"（`ops/workspace-resources.md:200-207`），不是"有分支保护"。
  - 本仓库实测 `main` 的 `protected: false`，protection 与 rulesets 的 API 都返回 403。
  - 谓词 4 中的 `merge_authorization_ref` 必须解析为 accepted 条款（:208-209），不会"天然"满足。
- **建议（W-DOC 轮）。** 改为由下面这组条件替代谓词 3–5：
  - 平台在合并时删除 head 的语义；
  - `--match-head-commit H`；
  - W0Ra-03 中的条件 4 与条件 7；
  - `merge_authorization_ref` 解析为 accepted 条款。

  同时删掉"分支保护"这一依据。这些条件也应该写进 S1 的 WD-3（WA:33）。

### W0Ra-13（Minor，仅参考 W-DOC）`carrier_rules` 涉及的手写 evaluator 与报告落库后的新提交

- **证据。**
  - `schemas/kos-resource-ledger-v1.schema.json:593-596` 中 `assignment_extension` 为 `additionalProperties: false`。新增可选键属于加法修订，与 L-01 兼容。
  - 但 `scripts/kos_workspace.py:733-746` 的 `_ledger_assignment` 硬编码了允许键 `["version", "rows", "authorization_refs", "archive"]`。`tests/test_kos_workspace_schemas.py:136` 做 schema 与 evaluator 的 parity 测试。
  - WD §5（WD:90-98）只列了 schema，没有列出 `_ledger_assignment`、`evaluate_ledger_row` 中 `pr_ref` 的省略逻辑以及 parity 用例；WA:58 的 scope 则已经包含 `scripts/kos_workspace.py`。
  - WA:33 要求在「两份 review 报告已落库之后」merge。报告的提交晚于 lane 所审的 head，也晚于 Codex 的开 PR 自动审阅。
- **建议（W-DOC 轮）。**
  - WD §5 补列 `kos_workspace.py` 的这两处与 parity 用例。V-WDOC-11 需要同时断言 schema 与 evaluator。
  - 在 WD-3 中写明：报告提交之后的 head 只允许新增 `docs/reviews/` 文件，并用 diff 核对；Codex 按用户规则处理（`@codex review` 或注明未审）。

### W0Ra-14（Note）用 Plan Decision 作 plan_only AUTH 的 decision_source，有先例

PD:33 引用的先例成立：`docs/authorizations/KOS-WORKSPACE-001-plan-only-2.md:23` 的 `decision_source` 是 `PD-KOS-WORKSPACE-001-R1-CLOSEOUT`。AU:22 的 exclusions 是 001 PLAN-2（:21）的超集，多了 `real_environment_operation`，这些 token 都已在 `ops/contract-registry.md` 中登记，或有 001 的先例可循。不需要动作。

### W0Ra-15（Note）其他一致性观察，无需动作

- W0 不启用台账，因此 T0–T5（:224-240）、`pr_ref` 补号（:64）、24h 写回（:96-97）确实都不适用。CM §3.2 的论证成立。
- 消费字段的迁移路径（`ops/planning-lifecycle.md:84-90`，"消费事件之后的第一个记录 PR"）与 AU:47 一致。
- `ops/kos-2.1-operational-maturity.md:18-19` 引文准确。
- sha 链没有循环：CM 不含自身 sha（CM:3），草案中的 CM sha 是占位，PL 不含自身 sha，AU 绑定的审计 sha 与文件一致。
- 001 遗留的 16 个 `kos-workspace-001/s33-*` 远端分支仍在，按 Q5（AS:81）留到 W6 处理。
- AS:19、AS:22、AS:23 中 executor 与 reviewer 字段的平台名称写法沿用 001，本 lane 不作评价。

## 4. 对派单 6 项的逐项回答

1. **与 Kit 合同、schema、工具及 001 规则的一致性。** 不一致的有：W0Ra-05（planning schema）、W0Ra-06（validator 镜像）、W0Ra-01（:222）、W0Ra-02（merge 授权的引用形态）。其余一致的部分见 W0Ra-14 与 W0Ra-15。`carrier_rules` 的 schema 兼容性见 W0Ra-13。
2. **AUTH 的范围。** exclusions 偏紧且恰当。缺口有两处：clone、worktree、工具与 GitHub 写入没有写明（W0Ra-10）；merge 与删除没有载体（W0Ra-02、W0Ra-03）。Codex 在 W0 中完全没有被提及（W0Ra-03 条件 3）。
3. **是否会引出后续 docs-only PR。** 按草案原样，有三处风险：
   - :222 冲突，日后需要追加更正（W0Ra-01）；
   - W-DOC 受阻时没有兜底（W0Ra-08）；
   - 草案修订后报告与落库字节不一致（W0Ra-04）。

   这三项都修订之后，W0 自身就满足"记录随 PR、合并后事实查询派生"的新规则方向。
4. **合并时删除的安全性。** 见 W0Ra-03（前置条件）、W0Ra-09（可查询与恢复）、W0Ra-01（明示 :222）。
5. **阶段拆分与依赖。** 见 W0Ra-11。W0 → W-DOC 的 Entry/Exit 链（PL:17-18、WD:127）可以执行，没有 sha 循环。W0 Exit 需要补一句"待完成"（W0Ra-08）。
6. **其他。** W0Ra-12 与 W0Ra-13 只供 W-DOC 轮参考。

## 5. 条件（Human 确认 W0 之前必须满足）

- **C-1：** W0Ra-01，确认原话第 (4) 项明示 :222 的单次例外，并修正 CM:62。
- **C-2：** W0Ra-02，在 PD 中设合并授权条款（例如 `PW0-M1`），修正 PD:18 的 outcome，AU:45 与 AS:61 改为引用该条款。
- **C-3：** W0Ra-03，写入前置条件 1–7，其中包括 Codex 的二选一由 Human 决定。
- **C-4：** W0Ra-04 与 W0Ra-06，CM §1 增加 sha 列，写明允许的落库变换，要求 PR head 的 diff 核对。
- **C-5：** W0Ra-05，补 `plan_git_blob`，W0 验证增加 `kos_plan_check --lifecycle`。
- **C-6：** W0Ra-11 的阶段顺序在 Rev 1 中定下来。W0Ra-07、08、09、10 应一并修订；本 lane 在 diff 核对轮中确认。

## 6. Non-claims

- 审阅者为 `KOS Architecture Reviewer`（agent id `fcb4dac4-3537-48b6-9d1b-1659f0fe9f9e`），独立于执行线（iOS开发大师 / Executor），受 DoubleShy0N 指派为 Architecture reviewer。如实披露：与执行线共享同一台主机（box）与同一 gh 账号 `shchnk1103`。本报告不自行认定独立性，是否满足 required-independent 由 Human 最终判定。
- 本报告未查阅 Quality lane 的任何输出。
- 本报告不是 Decision，也不是 AUTH。它不接受任何 Decision，不批准 phase doc，不授权 merge、分支删除、`@codex review` 评论或任何外部写入。
- 本 lane 只做了只读操作：
  - 只读 clone 上没有任何写入类 git 操作；
  - `gh api` 只用 GET；
  - 所有验证都在 `/workspace/kos-ws-002-review/w0ra/` 的 scratch 中进行，Python 以 `-B`、`PYTHONDONTWRITEBYTECODE=1` 运行，`TMPDIR` 设在 `/dev/shm`，用后已清理；
  - `/workspace/kw001/` 下没有改动任何文件。
- 第 2.1 节中 plan 的 sha 与 blob 是基于"去掉第 1 行"这一假定算出的预期值，不代表 Executor 实际的落库结果。

## 已授权 / 待授权 / Blocker

- **已授权：** 本 lane 只读审阅 W0 草案 2300–2325（Human 2026-10-15 22:41 +08:00「全部按默认，先发两位审阅者审 W0」）。除此之外没有任何授权：W0 立项、AUTH-KOS-WORKSPACE-002-PLAN、开分支、push、开 PR、merge、分支删除都还没有被授权。
- **待授权：** 都需要 Human 在 C-1..C-6 修订之后逐字确认 CM：
  - Approach 与 Plan 的接受；
  - reviewer 的命名；
  - AUTH-KOS-WORKSPACE-002-PLAN 的签发；
  - 开立项 PR；
  - `PW0-M1`，即 squash-merge 加上合并时删除 `kos-workspace-002/w0-founding`，其中包括对 :222 的单次例外；
  - Codex 的二选一（授权一次 `@codex review` 评论，或注明未审）；
  - box clone 的创建；
  - 本地分支的处理方式。
- **Blocker：** 无。W0Ra-01..05 是 Major，但都可以在确认之前通过文本修订解决，属于 Pass with conditions 的条件，不构成 Blocker。
