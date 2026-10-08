# KOS-WORKSPACE-001 R2 CL-FIX Decision + AUTH 草案 Rev 2（只改 CHANGELOG，另加 R-b 接受记录；供 Human 逐字确认）

**Rev 2 说明：** 本文件取代 `2026-10-08-1418-CL-FIX-decision-auth-draft.md`（sha256 `f8ee2db74f53f41ef5bb4f22de458a5c5a704468040e12812983890a99b09f8e`，未经确认，不落库）。只做 [RBD] 第 5 节列出的 5 处修订，以〔C-R1〕..〔C-R5〕标注；另把文件名、[S10D2] 引用相应更新。其余内容与 1418 版相同。文件名中的 1455 是起草写入开始的时刻（+08:00）。

**状态：** 草案，**无效力**。依据 [F2D] G-7 默认（:180）与 [RBD] G-6 / G-7（Human 2026-10-08 14:54 +08:00 确认）。**确认之前，本文件不签发、不消费任何 AUTH，不得据此修改任何文件。** 确认后即签发 `AUTH-KOS-WORKSPACE-001-R2-CL-FIX`（记录文件在 S10 第一个推送提交中写入），也只在 S10 PR 中执行（[S9D] G-1 :39）。

**基线：** `main` = `303e4399e628e7bef7131211effa220703cf3269`。行号 CL:n 指该提交上的 `CHANGELOG.md`（10370 字节，sha256 `7a356a558d63c1ff93a3c23b486b1aadfa4d42d8cba5e70eef403f4357c63906`，git blob `c10a73a1beeef03d8d82eb558cdfcc1eb3ca40f0`；S9 PR #29 写入，此后未改）。

**缩写：** [S9D] = S9 findings 处置（sha256 `245b170affb2e3a38ca70888091f4b7935eb56242341de08aa3b58d77cb148f5`，Human 2026-10-04 13:30 +08:00 确认）；[F2D] = FIX-2 findings 处置（sha256 `4c1c51116c13d1d63bfae0df307e711430bc2a8b9b44320ea43f37ad84f9a316`，Human 2026-10-08 10:21 +08:00 确认）；[RBD] = R-b findings 处置 `2026-10-08-1450-Rb-findings-disposition.md`（sha256 `6b22bfbab27997691adf0ec9ca0806efba4fd6cd74069988d92246596bd25af1`，Human 2026-10-08 14:54 +08:00 确认，G-1..G-7 全部按默认）；[S10D2] = 同时呈交的 `2026-10-08-1455-S10-execution-draft-rev2.md`；P = phase doc（sha256 `7e46d441…5b55`）；WR = `ops/workspace-resources.md`（`303e439` 上 sha256 `ada476431cf6de417ab82869b671d508eb129a08f655dedaff50ca2bec3cc8e4`）；PL = `ops/planning-lifecycle.md`（`303e439` 上 sha256 `6bb9485436f42579ce2eff57dbf1554f648857bc0d395984af0ea61cedefb772`）；EV = R2 实施证据；AR / QR = 两份 FIX-2 核验报告。

**确认方式：** 回复中逐字写出“确认 CL-FIX Decision + AUTH 草案 Rev 2 `2026-10-08-1455-CL-FIX-decision-auth-draft-rev2.md`，sha256 `<本文件完整 sha256>`，`expires_at` `2026-10-31T23:59:59+08:00`，C-3、C-4、C-6 按默认”；若不按默认，逐项写明。确认时间以聊天时间戳为准，记为 +08:00；它同时是 Decision 的决定时刻与 AUTH 的 `issued_at` / `updated_at`。本文件与 [S10D2] 分别确认。

---

## 1. 依据与时点

- **为什么需要新的 Decision + AUTH：** 现有 R2 步骤都改不了 CL（[S9D]:31–37）：P:146 S10 的文件列不含 CL；R2A scope 只覆盖 S1–S9；record-only PR 只改 W；FIX-2 明确排除 CL；按 Decision 2 扩范围只能新立 Decision + AUTH。S10 的文件范围同样不含新的 Decision 记录（[RBD] G-6 事实）。
- **已确认的载体（[S9D] G-1 默认）：** “一份新的小 Decision + AUTH（只改 CHANGELOG），在 S10 PR 中执行，不另开分支”；“S10 Entry 增加‘该 Decision + AUTH 已确认’”；“**任何 tag / Release 都必须先完成这项更正**（tag / Release 本身另需授权）”（[S9D]:39–47）。
- **补充 scope（[F2D] G-7 默认，:181–185）：** (a) 在 CL 中直接点名 FIX-2 未修复的项；(b) 只写两份 FIX-2 报告支持的修复；(c) 两项禁令的写法不变；在 S10 PR 中执行，由提出方 lane 以 diff 核对。
- **[RBD] G-7：** 已知限制的指针加 PL 第十一节；禁令句不变；不写 `runs-on`。**[RBD] G-6：** 本 AUTH scope 第 (2) 项增加 RB-ACCEPT 记录路径，只此一个新路径。
- **处置的 finding：** R2S9-01（Minor）、R2S9-02（Note）、S9-Q-03（Info）（[S9D] 第 3 节）；R2F2-06 中“G-7 的 CL-FIX 须……”所涉部分（[F2D]:227）；〔C-R3〕R2Rb-01（Minor）、Rb-Q-01（Low）（[RBD] G-7）。

## 2. 逐项修改（现行原文 → 拟改原文）

只改下列 4 处；CL 的其他字节（含 CL:6 标题、CL:8–10 引言中的“`v0.10.0` 只是候选名，`VERSION` 仍为 `0.9.0`，不 tag、不 Release”、CL:12–15、CL:18–26、CL:30–32、`## 0.9.0` 及以下各节）一律不改。

### 2.1 CL:16–17（R2S9-01：版本表述）

现行（CL:16–17）：

```text
- 新增 6 个 opt-in JSON Schema（`kos.*` extension 版本均为 `1.0-proposed`）：`kos-resource-ledger-v1`、`kos-environment-reservation-v1`、
  `kos-environment-lease-v1`、`kos-lease-file-v1`、`kos-planning-v1`、`kos-workspace-reports-v1`。
```

拟改：

```text
- 新增 6 个 opt-in JSON Schema：`kos-resource-ledger-v1`、`kos-environment-reservation-v1`、`kos-environment-lease-v1`、
  `kos-lease-file-v1`、`kos-planning-v1`、`kos-workspace-reports-v1`。`kos.*` extension 的规范版本为 `1.0`；`1.0-proposed` 只是合同
  发布前试点记录的值，只能经 `--accept-proposed` 只读读取（info token `KOS3418`，`non_authoritative`），`kos-cleanup --apply` 不接受。
```

依据：WR:28–31；`scripts/kos_cleanup.py`（`303e439`）:17“`"1.0-proposed"`, `--accept-proposed` and `--as-of` are never accepted”；KOS3418 映射为退出 0（`scripts/kos_workspace.py`:84）。

### 2.2 CL:27（S9-Q-03 (2)：CI 措辞）

现行（CL:27）：

```text
- CI：`.github/workflows/tests.yml` 的 action 以 commit SHA 固定，加 `actions/setup-python`，在 Python 3.10 与 3.12 上运行。
```

拟改：

```text
- CI：新增 `.github/workflows/tests.yml`（相对 `v0.9.0` 为新文件）：action 以 commit SHA 固定，含 `actions/setup-python`，在 Python 3.10 与 3.12 上运行。
```

依据：tag `v0.9.0` 中没有该文件；该文件由 `5dba7c3`（R1 PR #14）新增，S1（PR #19）按 SHA 固定；`303e439` 上 tests.yml:18、:20–21。不写 `runs-on`（[RBD] G-7）。

### 2.3 CL:28–29（R2S9-02、S9-Q-03 (1)、R2Rb-01：已知限制的指针；[F2D] G-7 (a)–(c)）

现行（CL:28–29）：

```text
- 已知限制与后续：合同正文的已知限制表（[`ops/workspace-resources.md`](ops/workspace-resources.md) 第七节）列出参考实现尚未修复的问题；
  对真实路径执行 `kos-cleanup --apply` 与任何真实 lease / adapter 操作，在这些前置条件满足并另行授权之前不应使用。
```

拟改（〔C-R1〕首句加 PL 第十一节）：

```text
- 已知限制与后续：以 FIX-2 合并后的已知限制表（[`ops/workspace-resources.md`](ops/workspace-resources.md) 第七节与
  [`ops/planning-lifecycle.md`](ops/planning-lifecycle.md) 第十一节）为准；其中 `ops/workspace-resources.md` 第七节的导语与部分
  “已满足”的措辞早于 FIX-2 合并后的复核，其更新承接后续阶段。参考实现中 FIX-2 未修复、或只部分修复的项：
  - `kos-cleanup` 的 `--trigger` / `--closeout` 只回显，不从记录推出，也不 fail-closed；receipt 不记录 task root、trigger、closeout 与
    host（R2F1-01 / R2S5-02 剩余部分）；
  - clone 守卫不以 `ls-remote` 核对过期的 remote-tracking 引用，也不逐个子模块递归核对未推送提交（R2F1-02 未修部分）；
  - `kos-sim` 不带 `--assignment-id` 的 boot / shutdown / install / test 不解析 base 集合，记录根未绑定到默认分支提交（R2F1-03 未修部分）；
  - Project Profile 没有文件系统类型字段与 base 设备字段，只能用 CLI 参数收窄（R2S5-04；R2S6-01 的 Profile 部分）；
  - `tests/fixtures/kos_plan_r2_allowlist.json` 中 supplement 条目的改名未做（R2S4-04 改名）；
  - `kos-plan-check --fast-path` 遇到两份、嵌套、过深或过大的 authority 记录时，在 docs-only 路径上由退出 1 变为 `docs_only` 退出 0
    （R2F2-01，已知放宽）。
  对真实路径执行 `kos-cleanup --apply` 与任何真实 lease / adapter 操作，在这些前置条件满足并另行授权之前不应使用。
```

依据（每一项都只写 FIX-2 合并证据支持的状态，[F2D] G-7 (b)）：

| 项 | 证据（`303e439`） |
|---|---|
| R2F1-01 / R2S5-02 | WR:302；EV:1379 第 6 项 |
| R2F1-02 | WR:304（部分修复；未修：`ls-remote`、子模块递归）；EV:1379 |
| R2F1-03 | WR:308（部分修复；未修：不带 id 的非 read 操作、默认分支绑定）；EV:1379 |
| R2S5-04、R2S6-01 Profile 部分 | WR:303、WR:309（X-1 否，承接 R5） |
| R2S4-04 改名 | EV:1317；EV:1379 |
| R2F2-01 | AR 第 5.2 节 KPC:422 行（AR:127，“**放宽**”）；[F2D] 第 3 节 R2F2-01 行（`accept`，D-13 (a)） |
| “导语与‘已满足’措辞过时” | [F2D] G-7 事实（:179：WR:294–298、WR:314、WR:324 已过时，R2F2-06 (1)(2)）；WR 在 R2 内不改 |
| 〔C-R1〕PL 第十一节指针（R2Rb-01） | PL:144–152（R2S4-04 / S4-Q-03、R2F1-06、R2S5-08、R2S4-08、第 22、23 项）；[RBD] G-7 |

不列入：R2S8-01（FIX-2 已修，EV:1335；AT0:120 为 `"number": 1`）；G-6 的禁令表述（[RBD] G-7：禁令句保持 [F2D] G-7 (c) 不变，G-6 明示只逐字写入 History）。末句与现行 CL:29 逐字相同。

### 2.4 CL:33（R2S9-01：同方向澄清）

现行（CL:32–33，只改 CL:33 中第二句）：

```text
  `scripts/kos_validate.py` / `scripts/validate-kos.sh` 的默认行为或 `required`；不新增 Assignment lifecycle 状态，不产生 Product、
  Quality、Gate、merge 或 Release 权威。`1.0-proposed` 的 extension 只在只读模式经 `--accept-proposed` 读取，工具报 info token `KOS3418`（退出 0）并标 `non_authoritative`。
```

拟改（CL:33）：

```text
  Quality、Gate、merge 或 Release 权威。extension 的规范版本为 `1.0`；`1.0-proposed`（合同发布前的试点记录）只在只读模式经 `--accept-proposed` 读取，工具报 info token `KOS3418`（退出 0）并标 `non_authoritative`，不能作为授权依据。
```

依据：WR:28–31。

## 3. scope 与禁止清单

**scope（只限以下内容，每项都只是更正或记录、不是新增功能声明）：**

1. `CHANGELOG.md`：第 2 节的 4 处修改，只在 `## Unreleased` 条目内（CL:6–33）；
2. 〔C-R2〕新增三份记录文件：本 Decision `docs/product-decisions/KOS-WORKSPACE-001-R2-CL-FIX.md`、本 AUTH `docs/authorizations/KOS-WORKSPACE-001-R2-CL-FIX.md`、R-b 接受记录 `docs/product-decisions/KOS-WORKSPACE-001-R2-RB-ACCEPT.md`（[RBD] G-6；内容见第 4.1 节）；
3. 本文件确认后的原字节落库 `docs/product-decisions/human-seen/2026-10-08-1455-CL-FIX-decision-auth-draft-rev2.md`（已属 PD-R2 SUPP-1 第 6 项）；
4. 执行载体：S10 PR（分支 `kos-workspace-001/r2-s10-closeout` = RES-23），由 [S10D2] 管理；本 AUTH 不授权开分支、merge 或删除。

**禁止：** 改 `VERSION`；tag；Release；改 `README.md`、`docs/project-adaptation.md`、`ops/`（含 WR 第七节与 PL 第十一节）、`scripts/`、`schemas/`、`templates/`、`tests/`（含 AL）、`.github/`、`core/`、`docs/design/`；改 CL 中第 2 节以外的任何字节；新增第 3 节第 2 项以外的任何记录；新增任何功能、修复或兼容性声明；以本 AUTH 开第二个 PR 或单独的分支；merge；远端分支删除。遇到需要上述任一项的情况，停止并报告，不变通。

## 4. Decision 草案（记录文件 `docs/product-decisions/KOS-WORKSPACE-001-R2-CL-FIX.md` 的 envelope）

```json
{
  "schema_version": {"major": 1, "minor": 0},
  "record_id": "PD-KOS-WORKSPACE-001-R2-CL-FIX",
  "record_type": "decision",
  "title": "KOS-WORKSPACE-001 R2 CHANGELOG Unreleased correction (R2S9-01, R2S9-02, S9-Q-03, R2Rb-01, Rb-Q-01) and the R-b acceptance record, executed in the S10 PR; issue AUTH-KOS-WORKSPACE-001-R2-CL-FIX",
  "status": "accepted",
  "updated_at": "<Human 确认时刻 +08:00>",
  "revalidation_triggers": ["scope_changed", "authority_revoked", "phase_doc_digest_changed", "independent_review_findings"],
  "parent_refs": ["KOS-WORKSPACE-001", "PD-KOS-WORKSPACE-001-PHASE-R2"],
  "decision": {
    "authority_role": "Product Lead",
    "decision_source": "Human Product Owner DoubleShy0N acting as Product Lead, session confirmation <时刻> of the text docs/product-decisions/human-seen/2026-10-08-1455-CL-FIX-decision-auth-draft-rev2.md (sha256 <本文件 sha256>), as relayed verbatim to the Executor by the orchestrating agent",
    "scope": "KOS-WORKSPACE-001 phase R2: per the S9 findings disposition G-1 (sha256 245b170affb2e3a38ca70888091f4b7935eb56242341de08aa3b58d77cb148f5, confirmed 2026-10-04 13:30 +08:00), the FIX-2 findings disposition G-7 (sha256 4c1c51116c13d1d63bfae0df307e711430bc2a8b9b44320ea43f37ad84f9a316, confirmed 2026-10-08 10:21 +08:00) and the R-b findings disposition G-6 and G-7 (sha256 6b22bfbab27997691adf0ec9ca0806efba4fd6cd74069988d92246596bd25af1, confirmed 2026-10-08 14:54 +08:00), correct the CHANGELOG.md Unreleased entry (CHANGELOG.md lines 16-17, 27, 28-29 and 33 at 303e4399e628e7bef7131211effa220703cf3269) exactly as in section 2 of the confirmed text, and write the R-b acceptance record docs/product-decisions/KOS-WORKSPACE-001-R2-RB-ACCEPT.md exactly as in section 4.1 of the confirmed text, executed in the S10 PR (branch kos-workspace-001/r2-s10-closeout) and nowhere else; issue AUTH-KOS-WORKSPACE-001-R2-CL-FIX with the scope of section 3",
    "outcome": "accepted: issues AUTH-KOS-WORKSPACE-001-R2-CL-FIX (phase_execution, unconsumed, expires <expires_at>) for the CHANGELOG correction and the R-b acceptance record; the correction must be merged before any tag or Release (tag and Release themselves need separate authorization); AUTH-KOS-WORKSPACE-001-R2, AUTH-KOS-WORKSPACE-001-R2-BRANCH-DELETE, the phase doc and the earlier disposition texts are unchanged",
    "expires_at": null
  }
}
```

Current Status 的 Material non-claims（拟）：不授权 merge、分支删除、tag、Release 或 `VERSION` 修改；不覆盖 `README.md`、`docs/project-adaptation.md`（D-7）与 CL 第 2 节以外的字节；不解除两项禁令；不是 Architecture / Quality 结论。

### 4.1 R-b 接受记录草案（`docs/product-decisions/KOS-WORKSPACE-001-R2-RB-ACCEPT.md` 的 envelope；〔C-R2〕，[RBD] G-6）

```json
{
  "schema_version": {"major": 1, "minor": 0},
  "record_id": "PD-KOS-WORKSPACE-001-R2-RB-ACCEPT",
  "record_type": "decision",
  "title": "KOS-WORKSPACE-001 R2 exit review (R-b): M-03 accept of R-b findings by the risk owner (X4)",
  "status": "accepted",
  "updated_at": "<写入时刻 +08:00，不早于 2026-10-08T14:54+08:00>",
  "revalidation_triggers": ["scope_changed", "authority_revoked", "phase_doc_digest_changed", "independent_review_findings"],
  "parent_refs": ["KOS-WORKSPACE-001", "PD-KOS-WORKSPACE-001-PHASE-R2"],
  "decision": {
    "authority_role": "Product Lead",
    "decision_source": "Human Product Owner DoubleShy0N acting as Product Lead (risk owner per responsibilities.product_approver), session confirmation 2026-10-08 14:54 +08:00 of the text docs/product-decisions/human-seen/2026-10-08-1450-Rb-findings-disposition.md (sha256 6b22bfbab27997691adf0ec9ca0806efba4fd6cd74069988d92246596bd25af1), all defaults G-1..G-7, as relayed verbatim to the Executor by the orchestrating agent",
    "scope": "KOS-WORKSPACE-001 phase R2 exit review (R-b, frozen input 303e4399e628e7bef7131211effa220703cf3269): bind the M-03 accept dispositions of the R-b findings to a risk-owner Decision as required by X4 (phase doc lines 451-452)",
    "outcome": "accepted: R2Rb-04 and Rb-Q-03 (G-1, X6 ruling); R2Rb-05 and Rb-Q-07 (G-2, RES-23 stays live after S10 and the amended last sentence of the FIX-2 disposition G-4); R2Rb-02 and Rb-Q-04 (G-3, D-7 delivery deferred); R2Rb-06, R2Rb-07 and R2Rb-08 (carried to R5); issues no AUTH; changes no phase doc, AUTH or merged bytes",
    "expires_at": null
  }
}
```

正文（按 D-9 (a)，PL 第九节）：逐字引用你 2026-10-08 14:54 +08:00 的原话“确认 R-b findings 处置 2026-10-08-1450-Rb-findings-disposition.md，sha256 6b22bfbab27997691adf0ec9ca0806efba4fd6cd74069988d92246596bd25af1，全部按默认（G-1..G-7），本步不删除任何分支，RES-21/RES-22 保留由 S10 删除”；逐字引用 [RBD] G-1 裁定原文、G-2 (1)–(2)（含修改后的 [F2D] G-4 末句）、G-3 说明原文，以及 [RBD] 第 2 节 R2Rb-06 / 07 / 08 的处置原文；列出上述 9 个 ID。不加其他内容。

## 5. AUTH 草案（记录文件 `docs/authorizations/KOS-WORKSPACE-001-R2-CL-FIX.md` 的 envelope）

```json
{
  "schema_version": {"major": 1, "minor": 0},
  "record_id": "AUTH-KOS-WORKSPACE-001-R2-CL-FIX",
  "record_type": "authorization",
  "title": "KOS-WORKSPACE-001 R2 CHANGELOG Unreleased correction and the R-b acceptance record in the S10 PR (phase_execution)",
  "status": "active",
  "updated_at": "<Human 确认时刻 +08:00>",
  "revalidation_triggers": ["scope_changed", "authority_revoked", "baseline_changed", "phase_doc_digest_changed", "independent_review_findings"],
  "parent_refs": ["KOS-WORKSPACE-001", "PD-KOS-WORKSPACE-001-R2-CL-FIX"],
  "authorization": {
    "action": "phase_execution",
    "target": "KOS-WORKSPACE-001",
    "artifact_bindings": [
      {"kind": "sha256", "identity": "CHANGELOG.md", "sha256": "7a356a558d63c1ff93a3c23b486b1aadfa4d42d8cba5e70eef403f4357c63906"},
      {"kind": "sha256", "identity": "docs/design/kos-workspace-001-phase-R2.md", "sha256": "7e46d4411e407a3ef381417129dc21daf7f91cd11fc837152df44c78cc395b55"},
      {"kind": "sha256", "identity": "ops/workspace-resources.md", "sha256": "ada476431cf6de417ab82869b671d508eb129a08f655dedaff50ca2bec3cc8e4"},
      {"kind": "sha256", "identity": "ops/planning-lifecycle.md", "sha256": "6bb9485436f42579ce2eff57dbf1554f648857bc0d395984af0ea61cedefb772"},
      {"kind": "sha256", "identity": "docs/product-decisions/human-seen/2026-10-04-1250-S9-findings-disposition.md", "sha256": "245b170affb2e3a38ca70888091f4b7935eb56242341de08aa3b58d77cb148f5"},
      {"kind": "sha256", "identity": "docs/product-decisions/human-seen/2026-10-04-1705-FIX2-findings-disposition.md", "sha256": "4c1c51116c13d1d63bfae0df307e711430bc2a8b9b44320ea43f37ad84f9a316"},
      {"kind": "sha256", "identity": "docs/product-decisions/human-seen/2026-10-08-1450-Rb-findings-disposition.md", "sha256": "6b22bfbab27997691adf0ec9ca0806efba4fd6cd74069988d92246596bd25af1"}
    ],
    "scope": "KOS-WORKSPACE-001 phase R2, CHANGELOG correction and the R-b acceptance record only, executed in the S10 PR (branch kos-workspace-001/r2-s10-closeout) and in no other PR or branch: (1) CHANGELOG.md, only the four edits of section 2 of the confirmed text inside the Unreleased entry (lines 16-17, 27, 28-29 and 33 at 303e4399e628e7bef7131211effa220703cf3269), every other byte unchanged; (2) the new records docs/product-decisions/KOS-WORKSPACE-001-R2-CL-FIX.md, docs/authorizations/KOS-WORKSPACE-001-R2-CL-FIX.md and docs/product-decisions/KOS-WORKSPACE-001-R2-RB-ACCEPT.md (R-b findings disposition G-6, content as in section 4.1 of the confirmed text); the confirmed text itself lands verbatim under SUPP-1 item 6; no change to VERSION, README.md, docs/project-adaptation.md, ops/, scripts/, schemas/, templates/, tests/ (including the R2 allowlist), .github/, core/ or docs/design/; no other new record; no new feature, fix or compatibility claim; no tag and no Release; an edit that needs anything beyond this is stopped and reported",
    "exclusions": ["core_change", "record_schema_v1_change", "validator_default_change", "required_mode_enable", "adopter_change", "host_or_environment_action", "real_environment_operation", "cleanup_task_resources", "remote_branch_delete", "version_change", "merge", "tag", "release", "tool_or_runtime_install", "worktree", "workspace_schema_change", "other_deliverable_change"],
    "issuer_role": "Human Product Owner DoubleShy0N acting as Product Lead",
    "decision_source": "PD-KOS-WORKSPACE-001-R2-CL-FIX",
    "issued_at": "<Human 确认时刻 +08:00>",
    "expires_at": "<Human 逐字写出；默认 2026-10-31T23:59:59+08:00>",
    "supersedes_ref": null,
    "consumption_state": "unconsumed"
  }
}
```

- **字段说明：** `action` 与 `exclusions` 沿用 `AUTH-KOS-WORKSPACE-001-R2-FIX-2` 的形态（17 个 exclusion，逐字相同）；`issuer_role` 逐字等于 Assignment `responsibilities.product_approver`；本 AUTH 上不放任何 `kos.*` extension；`supersedes_ref: null`。
- **`artifact_bindings`：** 第 1–4 项是 `303e439` 上的 sha256（2026-10-08 14:55 +08:00 复算；第 4 项 PL 为〔C-R1〕新增）；第 5 项已在 `main`；第 6、7 项在 S10 PR 中与本 AUTH 同时落库（第 7 项是 RB-ACCEPT 记录的来源，随〔C-R2〕新增）。S10 执行修改之前，Executor 在 S10 分支起点上逐项复算，任一不一致即停止（`baseline_changed`）。
- **A-01 链：** Assignment History（确认条目）→ 本 AUTH → `decision_source` `PD-KOS-WORKSPACE-001-R2-CL-FIX`（`accepted`）。按 W 限制与 FIX-2 先例，**不**改 Assignment 顶层 `authorization_refs`。
- **`expires_at`**〔C-R4〕：由你逐字写出。默认 `2026-10-31T23:59:59+08:00`：R-b 已完成，其处置经你 2026-10-08 14:54 确认；S10 尚未开出，须待 [S10D2] 与本文件确认。该值留出 S10 的合理完成时间，也不长于 R2A / BDA 的 `2026-12-31T23:59:59+08:00`。到期仍未随 S10 合并即作废，CL 保持已知不准确（同时阻止任何 tag / Release）。

## 6. 执行与核对（在 S10 PR 中）

1. S10 的第一个推送提交中：落库本文件原字节（`cmp`）；新增第 3 节第 2 项的三份记录；按第 2 节修改 CL；History 记录你的原话、本文件 sha256 与 `artifact_bindings` 的复算结果。
2. 人工 diff：`git diff 303e439..<head> -- CHANGELOG.md` 只出现第 2 节的 4 处修改（逐行对照“拟改”原文）。
3. **提出方 lane 的记录类核对（P:471–473；[RBD] G-7）**〔C-R3〕：AR 核 CL:16、:27、:28–29、:33 全部四处（R2Rb-01，覆盖 R2S9-01 / 02）；QR 核 S9-Q-03 部分（CL:27、:28–29；Rb-Q-01 / C-1）。均以 `git diff 303e439..<S10 head> -- CHANGELOG.md` 只读核对；结果在 R2 收尾确认之前记入 History。
4. 测试：S10 最终 head 上 3 个解释器 `bash tests/run.sh`（CL 无测试依赖）。
5. `--assignment-diff --step S10`（辅助）会把 `CHANGELOG.md`、`docs/product-decisions/KOS-WORKSPACE-001-R2-CL-FIX.md`、`docs/product-decisions/KOS-WORKSPACE-001-R2-RB-ACCEPT.md` 报为不在 AL 的 S10 行内，预先披露（[S10D2] Q-7）；人工核对为权威（D-14 (a)）。

## 7. 分支与预算

- **CL-FIX 在 S10 PR 内执行，不另开分支，不占用新名额**（[S9D] G-1 :39、:48；[F2D] G-7 :185）。
- **它需要的是新的 Decision + AUTH（本文件），不需要新的预算、新的有界类别或新的分支删除 AUTH。**
- **单开 CL 分支不可行：** BDA `max_rows` 15；RES-9..21 = 13 行，RES-22（F-6）= 第 15 个名额，S10（RES-23）= 第 14 个名额，合计 15 / 15。单开分支将是第 16 行，会使该类别所有行的谓词 1 失败（[S9D]:69、:81、:174）。

## 8. 消费规则

- 本 AUTH 只用于一个 PR（S10），只用于第 3 节 scope。S10 合并即用尽；不得以本 AUTH 再开第二个 PR。
- **标 `consumed` 的时点：** 见 C-4（= [S10D2] Q-8）。默认在 S10 的写回提交中标 `consumed`，正文“消费”段写明“随 S10 合并生效；S10 若不合并，此标记不进入 `main`”。只改 PL 第五节允许的字段。
- S10 在 `expires_at` 之前未合并：本 AUTH 作废，CL 保持已知不准确，R2 收尾须改选 [S9D] G-1 备选 (ii)，或重新确认本文件的新版本。

## 9. 问题项〔C-R5〕

**已由 [RBD]（Human 2026-10-08 14:54 确认）决定：**

- C-2（第 2.3 节点名范围）：[RBD] G-7，6 项不变，另加 PL 第十一节指针（已写入第 2.3 节）。G-7 默认不写 `runs-on`，第 2.2 节不变。
- C-5（D-7）：[RBD] G-3，不并入。

**仍待你作答（不答即按默认）：**

- **C-1（`expires_at`）：** 必填，逐字写出。**默认 `2026-10-31T23:59:59+08:00`。**
- **C-3（第 2.3 节“导语过时”一句）：** **默认保留**（避免 CL 指向过时文字而不加说明，[F2D] G-7 事实 :179）。备选：删去该句，只给指针与点名清单。
- **C-4（消费时点）：** **默认在 S10 写回提交中标 `consumed`**，与 [S10D2] Q-8 相同，两处答案须一致。备选：留给下一次记录事件。
- **C-6（allowlist）：** **默认不改 AL**，接受 `--assignment-diff` 辅助越界（[S10D2] Q-7）。

## 10. 本文件不做

不修改任何文件；不开分支、不推送、不开 PR、不 merge、不删除分支、不 tag、不 Release、不在 GitHub 上回复；不签发、不消费任何 AUTH；两项禁令持续有效。
