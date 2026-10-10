# PD-KOS-WORKSPACE-001-LEDGER-ARCHIVE Decision 草案（资源台账 archive；下一阶段 Entry 条件；供 Human 逐字确认）

**状态：** 草案，**无效力**。依据 [RBD] G-2 (4)（Human 2026-10-08 14:54 +08:00 确认）：“Orchestrator 现在就并行起草 `PD-KOS-WORKSPACE-001-LEDGER-ARCHIVE`（只起草、无效力），在 S10 合并前交你，另行逐字确认。”文件名中的 1455 是起草写入开始的时刻（+08:00）。

**确认之前，本文件不签发、不消费任何 AUTH，也不改变任何已确认条款。确认之后，本 Decision 同样不签发 AUTH：** 它只定下 archive 机制须满足的条件与定位；实现须在下一阶段另立 phase doc、Decision + AUTH 与带新有界类别的分支删除 AUTH，并各自经你确认。**它的确认不是 S10 merge 的前提**（起草是前提，已完成；[RBD] G-2 (4)、QR C-5）。

**基线与缩写：** `main` = `303e4399e628e7bef7131211effa220703cf3269`。P = `docs/design/kos-workspace-001-phase-R2.md`（sha256 `7e46d441…5b55`）；KW = `scripts/kos_workspace.py`；AS = `docs/assignments/KOS-WORKSPACE-001.md`；[F2D] = FIX-2 findings 处置（sha256 `4c1c51116c13d1d63bfae0df307e711430bc2a8b9b44320ea43f37ad84f9a316`，Human 2026-10-08 10:21 确认；G-4 末句已按 [RBD] G-2 (2) 修改）；[RBD] = R-b findings 处置 `2026-10-08-1450-Rb-findings-disposition.md`（sha256 `6b22bfbab27997691adf0ec9ca0806efba4fd6cd74069988d92246596bd25af1`，Human 2026-10-08 14:54 确认）；[S10D2] = `2026-10-08-1455-S10-execution-draft-rev2.md`。

**确认方式：** 回复中逐字写出“确认 ledger archive Decision 草案 `2026-10-08-1455-ledger-archive-decision-draft.md`，sha256 `<本文件完整 sha256>`，A-1..A-5 全部按默认”；若不按默认，逐项写明。确认时间以聊天时间戳为准，记为 +08:00。

---

## 1. 事实

- **大小：** `303e439` 上 Assignment envelope 53005 字节；`--size` 的预算为上限的 75%（49152），已报 KOS3103（exit 1，已知）；硬上限 65536（KOS2113，超过即 envelope 不可读）。S10 最终 envelope 估计约 56.3 KB（[S10D2] 第 3.9 节）。按从简写回估算：RES-23 释放后约 57.0 KB，此后每增加一个分支的完整生命周期约 +1.5–1.6 KB（[RBD] G-2 事实；以 `--size` 实测为准）。61440 字节停止线对 S10 适用，并延续到 archive 生效（[RBD] G-2 (3)）。
- **P:108–110 的延后条款（逐字）：** “**Ledger archive 机制延后**到确有需要时，届时须满足：归档条目 append-only、不得反归档；envelope 为 canonical（D:127–129），归档形式为 envelope `archive` 指针（count + 规范化 SHA-256）加外部 `evidence` 记录；`--closeout` 与 `--consistency` 复算归档 digest；Markdown 表说明已归档行的显示方式；存在引用当前快照的未消费 cleanup AUTH 时禁止归档。Kit 参考上限不改。”
- **schema：** `303e439` 上 `schemas/kos-resource-ledger-v1.schema.json` 没有 `archive` 字段，各对象 `additionalProperties: false`；加指针属于 workspace schema 变更（R2 各 AUTH 的 exclusion `workspace_schema_change`），只能在下一阶段另行授权。`state` 枚举为 `live`、`observed_absent`、`released`、`retained`、`transferred`、`release-failed`。
- **上限来源：** `record_envelope_text`（KW:2165）调用 `extract_kos_record` 时不传 `limits`，即使用 KW:1753 `DEFAULT_LIMITS`（`max_envelope_bytes` 65536、`max_json_depth` 24），不读 Project Profile（R2F2-03 (3)）。
- **2 行限制（修改后的 [F2D] G-4 末句，逐字）：** “archive 生效之前，R2 之后的 phase 至多再登记 **2** 个台账行。用途依次为：(a) 实现 archive 的代码步骤分支，它同时充当 S10 之后的第一次记录事件，负责落库 S10 合并后的事实与 T3 报告，并按该阶段的分支删除 AUTH 删除 RES-23；(b) 为同一目的保留的 1 个后备名额。每一行都须事先有该阶段的 Decision + AUTH，以及带新有界类别（新前缀，例如 `kos-workspace-001/r5-`）的分支删除 AUTH；R2 的 BDA 不覆盖。每次推送都运行 `--size`，任何提交的 envelope 若会超过 61440 字节，推送前停止并报你。新写回一律从简。archive 生效后此限制解除。”
- **RES-23：** S10 合并后如实 `live`（T4），删除需下一阶段授权（[RBD] G-2 (1)；P:515）。

## 2. 决定项（默认与备选）

- **A-1（定位）：** 本 Decision accepted 是 R2 之后**任何登记台账行的 phase** 的 Entry 条件；archive 的实现放在 R5 的代码步骤（即 2 行限制中的 (a) 行）。本 Decision 不授权任何文件修改、分支、删除或 schema 变更。备选：不设为 Entry 条件，只作为 R5 的设计输入（不推荐：2 行限制与 61440 停止线会无期限延续）。
- **A-2（机制条件）：** 实现须满足 P:108–110 的全部条件，逐条为：
  1. 归档条目 append-only，不得反归档；
  2. envelope 为 canonical；归档形式为 envelope `archive` 指针（count + 规范化 SHA-256）加外部 `evidence` 记录，被归档行的原 JSON 只在该 evidence 记录中保留；
  3. `--closeout` 与 `--consistency` 复算归档 digest，不一致即 fail-closed；
  4. `## Resource Ledger` Markdown 表说明已归档行的显示方式；
  5. 存在引用当前快照的未消费 cleanup AUTH 时禁止归档；
  6. Kit 参考上限（65536）不改。

  另加两项：(7) `record_envelope_text` 改为读取 Project Profile 的 `max_envelope_bytes` / `max_json_depth`，无 Profile 时（如 Kit 仓库）回落到 `DEFAULT_LIMITS`（R2F2-03 (3)，R5）；(8) `archive` 指针的 schema 增补按 workspace schema 变更走下一阶段的 AUTH 与独立 review。指针的具体字段、evidence 记录的路径与规范化算法由 R5 phase doc 定，并经 R-a 类独立 review。
- **A-3（可归档的行）：** **默认**只归档同时满足以下条件的行：`state` 为 `released`；写回已在 `main`；`pr_ref` 四键齐全（分支行）；不被任何未消费 AUTH 或未 resolved 的 finding 引用。`live` 行（RES-1、未释放前的 RES-23）一律不归档。备选：允许 `observed_absent` / `transferred` 等其他终态（须在 R5 phase doc 中逐个论证）。
- **A-4（“archive 生效”的定义）：** **默认**同时满足：(i) 实现 PR 按其阶段 AUTH 合并到 `main`；(ii) 两条 lane 对该实现的独立 review ≥ Pass with conditions，且条件已按 M-03 处置；(iii) 首次归档已在 `main` 上落库，`--closeout` 与 `--consistency` 复算 digest 通过，`--size` 实测记入 History。生效后，2 行限制与 61440 停止线解除，回到 KOS3103 告警加硬上限的常规策略；生效的事实由你逐字确认后记入 History。备选：只要求 (i)、(iii)。
- **A-5（记录落点）：** **默认**本 Decision 的记录文件 `docs/product-decisions/KOS-WORKSPACE-001-LEDGER-ARCHIVE.md` 不在 S10 写入（S10 与 CL-FIX AUTH 的范围都不含它）；随下一阶段第一份获批的记录事件写入（按 2 行限制即 (a) 行的分支，D-9 (a)：以你确认的 human-seen 原文为来源）。本文件原字节：若在 S10 合并前确认，按 [RBD] G-5 第 10 项随 S10 落库；否则随下一次记录事件落库。下一阶段的 phase doc、Decision、AUTH 与新分支删除 AUTH 的记录同样只能落在 (a) / (b) 两行内，具体由下一阶段 phase doc 定。备选：等下一阶段 approval 时由你另定落点。

## 3. 本 Decision 不做

不签发、不消费任何 AUTH；不改 P、schema、`scripts/`、`tests/`、`ops/`；不删除 RES-23 或任何分支；不改变 [F2D] G-4（已修改的末句）与 [RBD] 的任何条款；不是 S10 merge 的前提；两项禁令（真实路径上的 `kos_cleanup --apply`、真实 lease / adapter 操作）持续有效。

## 4. Decision envelope 草案（确认后，按 A-5 落点写入）

```json
{
  "schema_version": {"major": 1, "minor": 0},
  "record_id": "PD-KOS-WORKSPACE-001-LEDGER-ARCHIVE",
  "record_type": "decision",
  "title": "KOS-WORKSPACE-001 resource ledger archive: conditions and positioning as the next-phase Entry condition (implementation in R5)",
  "status": "accepted",
  "updated_at": "<写入时刻 +08:00>",
  "revalidation_triggers": ["scope_changed", "authority_revoked", "phase_doc_digest_changed", "independent_review_findings"],
  "parent_refs": ["KOS-WORKSPACE-001", "PD-KOS-WORKSPACE-001-PHASE-R2"],
  "decision": {
    "authority_role": "Product Lead",
    "decision_source": "Human Product Owner DoubleShy0N acting as Product Lead, session confirmation <时刻> of the text docs/product-decisions/human-seen/2026-10-08-1455-ledger-archive-decision-draft.md (sha256 <本文件 sha256>), as relayed verbatim to the Executor by the orchestrating agent",
    "scope": "KOS-WORKSPACE-001 resource ledger archive: the mechanism conditions of section 2 A-2 (phase doc lines 108-110 plus Profile limits and the schema route), archivable rows (A-3), the definition of archive effectiveness (A-4) and record placement (A-5); positioned as the Entry condition of any post-R2 phase that registers a ledger row, with implementation in R5",
    "outcome": "accepted: issues no AUTH; implementation needs a separate phase doc, Decision and AUTH and a branch-delete AUTH with a new bounded class; the two-row limit and the 61440-byte stop line of the amended FIX-2 disposition G-4 stay in force until archive is effective; not a precondition for the R2 S10 merge",
    "expires_at": null
  }
}
```
