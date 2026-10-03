# KOS-WORKSPACE-001 R2 S6 findings 处置（供 Human 逐字确认）

**基线：** S6 已 squash-merge 进 main `c2280de3ba399865e09aacfef35717f8d099ec26`（父 `a2b5a18`），最终 head `bc4481d4e892ac0e0aba55e3f2dcfd7d90c0415d`，合并 2026-10-02 23:06:43 +08:00（PR #25）。其前一个合并是 record-only PR #24（REC-1，`a2b5a18f54ba358b2dcb55ad2083a3b1bda7a258`，22:26:24）。

**两份只读复核（不绑定文件字节，下一个 PR 中逐字节落库）：**
- Architecture：Pass with conditions，不阻塞 S7；Minor 3（R2S6-01、02、06），Note 8（R2S6-03、04、05、07、08、09、10、11）。`R2-S6-verification-architecture.md`，sha256 `663c26df82eb20c2d88f66a56faa67aca7a958fda0c91e6148d2df408b4956c6`。
- Quality：Bounded Pass with conditions，无 Blocker；Medium 1（S6-Q-01，未披露），Low 3（S6-Q-02、03、04），Info 4（S6-Q-05、06、07、08）。`R2-S6-verification-quality.md`，sha256 `1a9f8c6e9411fbbb32110006c4242992db04f0e06fd59a6fbd5ad6392b6d934e`。S6-Q-04、S6-Q-05 指向 L-01 工具：按 D-13 (a)，处置前 R2 AUTH 对下一次 merge 为 `UNKNOWN`。

**缩写：** [T5] = T5 破限处置 `2026-10-02-2205-T5-S5-reconcile-overdue.md`（sha256 `aa48030ddab652a32d08c60b26d3c6a00a3af29106c42ffa7db66ce5c397d366`），其 Human 确认为 [H6]（2026-10-02 22:02 +08:00）；1615 = S5 findings 处置 `2026-10-01-1615-S5-findings-disposition.md`（sha256 `afbf6b2dc563fc7bfc202fe73e5571cabf71050d6ad870cc62e8dcc50aca4318`），其 Human 确认为 [H7]（2026-10-02 21:54 +08:00）。

**确认方式：** 回复中逐字写出“确认 S6 findings 处置 `2026-10-02-2348-S6-findings-disposition.md`，sha256 `<本文件完整 sha256>`”。确认时间以聊天时间戳为准，记为 +08:00。任一项要改，直接写出修改后的原文，另出新版本重算 sha256。本文件可以独立于合并修复 Decision + AUTH 草案 `2026-10-02-2348-E1-fix-Decision-AUTH.md`（下称 [E1]）确认，**建议先确认本文件**（理由见第 0 节）。

---

## 0. 时限与先后（先读）
- PR #25 合并后的 T3 期限是 **2026-10-03 23:06:43 +08:00**（RES-1..16 及新行）。按 [T5] F-6，下一个 PR 若可能赶不上，Orchestrator 须在 **2026-10-03 19:06:43 +08:00** 前开 record-only PR（`kos-workspace-001/r2-rec-2-<slug>`）保住期限。
- **任何 merge（包括 F-6 的 record-only PR）都要求 §7.4 第 9 项 open 计数为 0。** S6 的 19 个 finding 在本文件确认前都是未处置，S6-Q-04 / S6-Q-05 还使 R2 AUTH 为 `UNKNOWN`。因此本文件须在那次 merge 之前确认；若到 2026-10-03 23:06:43 仍未确认，T3 将再次逾期，按 T5 处理。
- 本文件的处置不依赖 [E1] 的结论：凡需要 [E1] 的项都写明“carried，待 [E1]”，以及 [E1] 不采纳时的去向。

## 1. 需要你拍板的项（Human 决定）

- **G-1（S6-Q-01，Medium，未披露：变异证据失效）：**
  - 事实：Executor 证据（`docs/evidence/KOS-WORKSPACE-001-R2-implementation.md` S6 §2，L968）写“变异 38/38 杀死，存活 0”（Assignment History S6 条目只写“变异只在 scratch 副本中进行”，没有该数字）。变异副本放在 `TMPDIR=/dev/shm/…`，而 `/dev/shm` 以 `noexec` 挂载，`tests/test_kos_lease.py:760` 的 `os.access(…, X_OK)` 对每个副本（含未变异的副本）都失败，基线是红的，结果没有证据力。Executor 没有跑未变异对照，也没有披露。Quality 在可执行目录中重跑：**36/38**，M26（读取 lease 文件时去掉 `O_NOFOLLOW`，有意义）与 M27（去掉 NaN 拒绝，等价）存活。代码本身无误，CI 与 224 项测试结论不受影响。
  - **拟请你决定（默认）：**
    - (i) 认定为 **Executor 的披露失误**（证据流程问题），登记为 Executor 未披露偏差，不升级为安全违规；
    - (ii) 下一个 PR 按只追加方式更正：在 R2 证据与 Assignment History 追加更正条目（原行不改），注明原证据无效；在 scratch 副本中重跑 38 个变异，副本放在可执行目录，**第一项先跑未变异对照且必须通过**，报告 36/38（或实测值）与存活清单，M27 标明等价理由；
    - (iii) M26 的补测试归入 E-1 修复批（需 [E1] 纳入 `tests/test_kos_lease.py`，见 G-2）；
    - (iv) 今后所有变异运行一律先跑未变异对照；副本不得放在 `noexec` 挂载上，`TMPDIR` 只给测试用。
  - 备选：(b) 视为流程违规，下一次 merge 改为由你逐个 PR 授权；(c) 只更正证据，不登记为偏差。
- **G-2（lease 代码项：R2S6-01、R2S6-02、S6-Q-02、S6-Q-03，及 S6-Q-01 的 M26）：**
  - R2S6-01（Minor）：base 设备保护只看操作者传入的 `--base-env-id`，不从记录解析；不传时持有 exclusive lease 的调用方可以 erase / delete base 设备（fake adapter 已被调用）。
  - R2S6-02（Minor）/ S6-Q-03（Low）：时钟回拨时 `renew` / `accept-transfer` 抛出未捕获的 `RuntimeError`，exit 1、带 traceback、无 JSON，不符合 §3.3；`hold` 中出现时不 release。
  - S6-Q-02（Low）：13 个有意义的存活变异（A4、A5、A6、A7、A10、A11、R4、O5、O9、P1、P2、P4、X4），另加 M26；代码当前行为正确，但测试没有锁住。
  - `scripts/kos_lease.py` 与其测试不在 1615 E-1 (iii) 的修复范围内，也不在 S7 文件列内。**这一项会扩大范围，需 [E1]**（Decision 2：不得以补充条款扩大范围）。
  - **拟请你决定（默认）：** carried（E-1 修复批），由 [E1] 把 `scripts/kos_lease.py`、`tests/test_kos_lease.py`、`tests/fixtures/kos_lease_*.json` 明确列入；**在这些修复合并之前，禁止接入任何真实 adapter**（kos-sim 只用于 fake adapter 与临时 `--lease-root`，不对任何真实主机、设备或模拟器操作）。
  - 备选：[E1] 不纳入 lease 文件时，这 5 项改为已知限制写入 S7 `ops/workspace-resources.md` 的 lease 章节，真实 adapter 禁令长期有效，直至另立 Decision。
- **G-3（S6-Q-04 Low 与 R2S6-08 Note：overlay 主机上 `test_kos_cleanup` 不封闭，`kos_cleanup` fail-closed 误报）：**
  - 事实：box `/tmp`（overlayfs，未启用 xino）自 2026-10-01 18:18:39 重启后对文件与目录报告不同的 `st_dev`；`kos_cleanup.py` 拿根目录 `st_dev` 与每层后代比较，报 `virtual_or_foreign_mount`（拒绝删除，方向保守）；`tests/test_kos_cleanup.py` 用真实 `lstat`，默认 `TMPDIR` 下 20 个失败。托管 CI 不受影响。
  - **拟请你决定（默认）：** carried（E-1 修复批）：测试 fixture 注入 `st_dev`（`tests/test_kos_cleanup.py` 在 1615 E-1 范围内）；工具判定**不放宽**（仍是“设备不一致即拒绝”）；S7 ops 合同写明 overlay / xino 的已知误报。修复合并之前的运行缓解：本地全套把代码树放在可执行目录、`TMPDIR` 指向 tmpfs，每步记为偏差。执行仍以 [E1] 获确认为前提（[E1] 就是 1615 E-1 (iii) 要求的那份 AUTH）。
  - 备选：只作为环境问题记录，不改测试。
- **G-4（S6-Q-05 Info：`--registration` 依赖本地 `main`）：**
  - 事实：本地 `main` 落后时，不带 `--default-branch` 的 `--registration` 得到 `rows_on_default` 偏少、`registered_late` 等误报。
  - **拟请你决定（默认）：** carried（E-1 修复批，`scripts/kos_ledger_check.py`，与 S5-Q-08 同批）：默认分支改用 `<remote>/<default>`，或本地默认分支落后时报用法错误。修复合并之前的运行缓解：判读时一律显式传 `--default-branch origin/main`。
  - 备选：作为已知限制写入 S7 ops 合同，长期依赖显式参数。
- **G-5（R2S6-06 Minor：5 个“归 S7”的项要改 S7 文件列以外的代码或测试）：** R2S4-05、R2S4-06、R2S4-09、S4-Q-04、S4-Q-07 现记为“归 S7”，但 S7 无权改 `scripts/kos_plan_check.py`、`scripts/kos_ledger_check.py`、`scripts/kos_workspace.py` 及其测试。**拟请你决定（默认）：** carried，**由 [E1] 第 3 节逐项裁定去向**（文件逐一列明）；[E1] 确认之前保持“carried，待 [E1]”，S7 不开始（1615 E-1 (iii)）。这一项会扩大范围，需 [E1]。
- **G-6（lease 的 Note / Info：R2S6-03、R2S6-04、R2S6-05、S6-Q-06）：**
  - R2S6-03：未来时间（如 2099）的 lease 结构有效，永不过期、不可回收，status 无提示。
  - R2S6-04 / S6-Q-06：owner 元组由调用方自报，同一 uid 的进程可以冒用；lease 是协作式约定，不是认证。
  - R2S6-05：只检查 lease root、kind 目录与 `_reclaimed` 本身是否 symlink，不检查上级路径；`op` 读 lease 不加 `flock`；`link` / `replace` 后不 `fsync` 目录。
  - **拟请你决定（默认）：** carried（S7，`ops/workspace-resources.md` lease 章节，在 S7 文件列内）：写明威胁模型（同一 uid 内的协作式约定，不是安全边界；更强保证需另行设计 per-lease token）、未来时间 lease 与上级 symlink / `op` 无锁 / 无目录 fsync 为已知限制。代码不改。
  - 备选：把 R2S6-03、R2S6-05 的代码加固并入 E-1 修复批（需 [E1] 已纳入 lease 文件），同时补测试。

## 2. 直接处置（已定，下一个 PR 执行）
- **R2S6-07（Note，RES-15 在 PR #24 内没有写 `pr_ref.number`）：** accept（只记录）：S6 删除前已从 pulls/24 补齐，无影响。流程规则：record-only PR 同样在 PR 内写入 `pr_ref.number`。`--consistency` 检查 `pr_merge` 行必须带 `pr_ref` 已在 E-1 修复批（1615 第 2 节）。
- **R2S6-09（Note）与 S6-Q-08（Info），扩大环境清单：** fix（流程，自下一个 PR 起）：
  - 时间窗从 **2026-10-02 22:28 +08:00** 起算（之后每步从上一次检查的结束时刻起算）；
  - 列整机非 `.pyc` 写入的差异，包括 `/tmp` 下的虚拟环境（如 `/tmp/cdpvenv`，10-02 13:34）与 `~/.cache/pip`（13:34:08），以及其他包管理器（npm 等）的写入；
  - root（平台）写入与 box 用户写入分开列出（例如 2026-10-01 17:56–17:58 与 19:38 的 root 平台预置、10-02 22:34:16 的 `cursor-agent-store-fuse`）；
  - 归属由 Orchestrator 或 Human 认定，清单本身不归责。现有证据不表明 Executor 安装过任何东西。
- **R2S6-10（Note）与 S6-Q-07（Info），记录时序与文件命名：** fix（下一个 PR 的 History 追加一条说明，原条目不改）：
  - [H7]（21:54）条目追加于 S6 PR，排在 [H6]（22:02）与 REC-1 条目之后；条目时刻为 Human 确认时刻，不是追加时刻；
  - human-seen 文件今后以起草（写入）时刻命名；`2026-10-02-2205-T5-…md` 的文件名与其 mtime（21:56）、确认时刻（22:02）不一致，如实注明，不改文件名与字节；
  - 今后倒序追加的条目在开头标“补记”。
- **R2S6-11（Note，S7 承接清单）：** fix：并入第 4 节。
- **S6-Q-06（Info）：** 同 G-6。

## 3. 处置后的 open 计数
- 本处置新增的 finding 共 19 个：Architecture 11 个（R2S6-01..11：Minor 3、Note 8），Quality 8 个（S6-Q-01..08：Medium 1、Low 3、Info 4）。
- 去向（按默认）：
  - carried（E-1 修复批，待 [E1]）7 项：R2S6-01、R2S6-02、R2S6-08、S6-Q-02、S6-Q-03、S6-Q-04、S6-Q-05；
  - carried（[E1] 第 3 节裁定）1 项：R2S6-06；
  - carried（S7）4 项：R2S6-03、R2S6-04、R2S6-05、S6-Q-06；
  - fix（下一个 PR 的记录与流程）5 项：R2S6-09、R2S6-10、R2S6-11、S6-Q-07、S6-Q-08；
  - accept 2 项：R2S6-07；S6-Q-01（Executor 披露失误，附只追加更正与 M26 carried）。
- 计数为 180 + 19 = **199**，确认后 **open = 0**。

## 4. 下一步须满足（两份报告合并）
“下一个子步骤 PR”指 [E1] 选 (a) 时的 FIX-1 PR，否则为 S7 PR；只属 S7 的项另行标明。

1. **补记 S6 的 check，保存 GET 原文：**
   - `fbd84e0`：run `37023161856`（3.10 `110891063359`、3.12 `110891063821`），GitGuardian `110891055174`；
   - `bc4481d`：run `37024500057`（3.10 `110895562378`、3.12 `110895561982`），GitGuardian `110895556259`（23:05:52）；
   - squash `c2280de`（23:06:43，单 parent `a2b5a18`），合并命令陈述 `gh pr merge 25 --squash --match-head-commit bc4481d4e892ac0e0aba55e3f2dcfd7d90c0415d --subject "KOS-WORKSPACE-001 R2 S6: kos-sim lease helper (#25)"`，未带 `--delete-branch`；
   - push run `37024650731`（3.10 `110896070413`、3.12 `110896070554`）。
2. **RES-16：** 删除前把 `pr_ref` 补成 `{25, bc4481d4e892ac0e0aba55e3f2dcfd7d90c0415d, c2280de3ba399865e09aacfef35717f8d099ec26, PD-KOS-WORKSPACE-001-PHASE-R2#M-S1..S9}`，来源非循环（pulls/25、activity `45263106911`（creation 22:54:05）与 `45264126580`（push `fbd84e0 → bc4481d`，23:05:24）、分支 GET）。下一个子步骤 PR 第一个推送提交全绿、open 为 0 之后，按 T1 用 `git push origin --delete refs/heads/kos-workspace-001/r2-s6-lease-helper` 删除，不带 force；核对 activity `before` = `bc4481d4e892ac0e0aba55e3f2dcfd7d90c0415d`；24 小时内写回。依据是 §7.4 人工核对，`--branch-delete-check` 只作辅助。
3. **T3：** 期限 2026-10-03 23:06:43 +08:00，覆盖 RES-1..16 与新行。下一个 PR 若可能赶不上，按 F-6 至迟在 **2026-10-03 19:06:43 +08:00** 开 record-only PR，不再等 Human 的下一次确认；该 PR 的 merge 同样要求本文件已确认（第 0 节）。
4. **`current_phase`** 同步为 S6 已合并（PR #25，`c2280de…`）及下一步进行中。
5. **只属 S7：登记表** `ops/contract-registry.md` 收录 S3–S6 追加的全部码，至少 KOS3204–3211 与 KOS3528–3532，逐项写出 token 与退出码，经 V-REG-1 与 `kos_workspace.py` 的 `CODES` / `TOKEN_TO_CODE` 双向核对。
6. **只属 S7：ops 合同** 写入：lease 威胁模型（R2S6-04、S6-Q-06）；overlay 的已知误报（S6-Q-04）；R2S5-06、R2S5-08 的说明；R2S6-03、R2S6-05 的已知限制（G-6 默认时）；`op` 不检查 AUTH 中 `kos.environment-lease` 绑定、正式 binding 延后到 R5（Architecture §5.1 说明）。
7. **S6-Q-01 的更正与变异规则：** 见 G-1 (ii)、(iv)；之后任何变异测试同样执行。
8. **环境清单：** 不安装、不建 worktree（含 fixture 与临时目录，E-3），所有 Python 带 `-B`；清单按第 2 节 R2S6-09 / S6-Q-08 的口径（自 2026-10-02 22:28 起算，区分 root 与 box 用户，含 `/tmp/cdpvenv`、`~/.cache/pip`、非 `.pyc` 写入与其他包管理器）。
9. **本地测试：** 代码树放在可执行目录，`TMPDIR` 指向 tmpfs；日志首行打印 Python 版本与 `TMPDIR`；托管 3.10 / 3.12 + 本地 3.13 按 E-2 标明偏差。
10. **`--registration`：** 按 token 判读；显式传 `--default-branch origin/main`；`--branch` 用本地分支名或同时给 `--branch-ref`；`registered_in_first_commit: true`，`rows_on_default` 非空（在 `c2280de` 上为 16）。
11. **范围：** S7 PR 只限 S7 文件列（`ops/workspace-resources.md`、`ops/planning-lifecycle.md`、`ops/contract-registry.md`、`tests/test_kos_contract_registry.py`、`tests/fixtures/kos_workspace_vrows.json`；`docs/project-adaptation.md` 另需 D-7 确认）+ W + SUPP-1；S2–S6 交付文件（含 `kos_lease.py`、`test_kos_lease.py`、`kos_lease_cases.json`）与冻结路径零 diff（FIX-1 已按 [E1] 改动的除外，以 FIX-1 合并后的字节为基准）；`tests.yml` 仍按 SHA 固定；运行 `--assignment-diff --step S7 --supplement SUPP-1`，人工核对两个盲点。FIX-1 PR 的范围按 [E1]。
12. **落库：** 两份 S6 报告与本文件按原字节落库（SUPP-1 第 6 项），review 索引与处置记录只追加（“§6 追加 11”）；History 记下 Human 对本文件的原话。
13. **禁令持续有效：** E-1 (ii)：不得对任何真实路径（含 RES-1）运行 `kos_cleanup --apply`；不做任何真实 lease 操作（G-2）。
14. **open 计数：** 每次 merge 前 199 + N 个 ID 中 open 为 0（§7.4 第 9 项），清单记入该 PR 的 History。
