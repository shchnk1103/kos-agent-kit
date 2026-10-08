# KOS-WORKSPACE-001 R2 R-b（Exit 审阅）：Architecture lane

| 项 | 内容 |
|---|---|
| 审阅类型 | R2 Exit 审阅（R-b，P:469–473；X4，P:451），只读 |
| 指派 | Human 2026-10-08 14:20 +08:00 逐字指示：“按 FIX-2 处置 G-2 指派 Architecture 与 Quality 两条 lane 做 R-b：冻结输入 main 303e4399e628e7bef7131211effa220703cf3269，只读，范围为 R2 相对 d68d1d6 的全量 diff，核对清单按 G-2。” |
| 依据 | FIX-2 findings 处置 [F2D] G-2（F2D:79–103，Human 2026-10-08 10:21 +08:00 确认，全部按默认）；P:469–473 |
| 冻结输入 | `main` `303e4399e628e7bef7131211effa220703cf3269`（F-6 PR #31 的 squash，单 parent `fe6cb9a`，2026-10-08 10:27:50 +08:00）及其相对 `d68d1d6da54c25878b719431c0b487104769337a` 的全量 diff（15 个 commit，104 个文件） |
| 审阅者与独立性披露 | 审阅者为 `KOS Architecture Reviewer`（agent id `fcb4dac4-3537-48b6-9d1b-1659f0fe9f9e`），独立于执行线（iOS开发大师 / Executor），受 DoubleShy0N 指派为 Architecture reviewer。如实披露：与执行线共享同一台主机（box）与同一 gh 账号 `shchnk1103`。本报告不自行认定独立性，是否满足 required-independent 由 Human 最终判定。 |
| Quality lane | 本报告**没有**查阅、依赖或引用 Quality lane 的 R-b 结论；只把已落库（或 box 中更早轮次）的 Quality 报告当作历史记录 |
| 审阅时间 | 2026-10-08 14:21–15:40 +08:00 |
| 方式 | 只用 `gh api` GET；冻结输入与基线经 API tarball 取得，放在自己的只读副本 `/workspace/kos-ws-001-review/r2rb/t-303e439`（242 个 blob，0 差异）与 `t-d68d1d6`；未 clone 到 kw001，未触碰 `/workspace/kw001/kos-agent-kit`，未修改 `/workspace/kw001` 下任何文件；Python 一律 `-B`、`PYTHONDONTWRITEBYTECODE=1`，`TMPDIR` 在 `/dev/shm/r2rb-*`，代码副本在 `r2rb/run-*`，用后删除 |

## 输入与产物的 sha256

| 对象 | sha256 / 标识 |
|---|---|
| [F2D] `/workspace/kw001/human-seen/2026-10-04-1705-FIX2-findings-disposition.md`（40799 B） | `4c1c51116c13d1d63bfae0df307e711430bc2a8b9b44320ea43f37ad84f9a316`（重算一致） |
| [S9D] `…/2026-10-04-1250-S9-findings-disposition.md` | `245b170affb2e3a38ca70888091f4b7935eb56242341de08aa3b58d77cb148f5` |
| [S10D] S10 执行草案（box，未确认，10-08 14:18） | `85b57d63c2bb5a9fb4fad4bdc3fc4f15ea6ebeba8dd45bd689f7d3bc9056b972` |
| [CLD] CL-FIX Decision + AUTH 草案（box，未确认，10-08 14:18） | `f8ee2db74f53f41ef5bb4f22de458a5c5a704468040e12812983890a99b09f8e` |
| AS @ 303e439（2721 行） | `e5ef54de4ac3bb934f5c71832c711306e845a835e170456d10bb7cf8acedaa0b` |
| EV @ 303e439 | `f018f97ab1c316cf960580ea74f5edcc31ea1c800bd66d012ee4aeb9a0576c49` |
| CL @ 303e439（与 S9 `19f61e2`、FIX-2 `fe6cb9a` 相同） | `7a356a558d63c1ff93a3c23b486b1aadfa4d42d8cba5e70eef403f4357c63906` |
| P（自 S0b `0a81df6` 起未改） | `7e46d4411e407a3ef381417129dc21daf7f91cd11fc837152df44c78cc395b55` |
| AL `tests/fixtures/kos_plan_r2_allowlist.json` | `b7089e75a77728bacd7c5d4524a7fb4729dfc10c098a3bb67dba3b3948d69e58` |
| 本轮日志（box `r2rb/`） | `mutation-rb.log` `eeda41e7…`；`probe-fastpath-t-303e439.log` `abf4ae52…`；`timeliness-actual.json` `deef15bf…`；`timeliness-events-actual.json` `b7d31441…`；`size.json` `ac370011…`；`consistency.json` `ede0f3d1…` |

**缩写：** P = R2 phase doc；AS = Assignment；EV = R2 实施证据；CL = `CHANGELOG.md`；WR / PL / CR = `ops/workspace-resources.md` / `ops/planning-lifecycle.md` / `ops/contract-registry.md`；KW / KPC / KLC / KC / KL = `scripts/kos_workspace.py` / `kos_plan_check.py` / `kos_ledger_check.py` / `kos_cleanup.py` / `kos_lease.py`；TP = `tests/test_portable_ops_contracts.py`；DS / RI = R1 处置记录 / review 索引；AL = R2 allowlist fixture；R2A = `AUTH-KOS-WORKSPACE-001-R2`；BDA = `AUTH-KOS-WORKSPACE-001-R2-BRANCH-DELETE`；PD-R2 = R2 批准 Decision。行号均指 303e439 上的文件，box 文件另注。

## 1. 结论

**Pass with conditions。**

R2 相对 `d68d1d6` 的全量 diff 在架构上成立：冻结路径零差异；每个 PR 的文件都在其步骤列、W、SUPP-1 或已签发 AUTH 之内；登记表与码表双向一致（92 / 92）；三个 Python 版本各 362 个测试通过；hosted CI 在 303e439 上全绿；没有未披露的设计放宽（R2F2-01 是唯一已知放宽，已按 G-3 接受，本轮在 303e439 上复现）。

不判 Fail 的理由：没有新发现的放宽、越界或数据错误。未闭合的都是记录类或时序类问题，Human 已在 [S9D]:46 与 [F2D]:84 确定由 S10 落地、由提出方 lane 以 diff 核对（P:473）。具体是：

- CL 的更正未进入冻结输入（[S9D]:46 已预期）；
- F-6 没有带上 [F2D] 指定给它的 W 内更正；
- D-7 的记录口径前后不一；
- X6 的字面要求（`--timeliness` 退出 0）对 R2 实际时间线不可满足；
- R2 之后台账在 15 / 15 与 G-4 之下进入僵局。

新增 Minor 5、Note 5（R2Rb-01..10）。两项禁令持续有效，R2 内不解除。

## 2. 范围与方法

- **范围：** `d68d1d6..303e439` 的 15 个 squash commit（PR #17–#31），逐 PR 用 compare API 取文件清单（`r2rb/per-pr-files.txt`）。全量 diff 有 104 个文件：10 个修改，其余为新增。
- **核对清单：** P:470（PL 第 23、5、11 项）加 [F2D] G-2 第 1–10 项（F2D:92–102）。
- **本轮自做：**
  - 三个 Python 版本的测试；
  - `kos_validate`（scratch root）；
  - `--consistency`、`--size`，以及 `--timeliness`（58 个实际事件）；
  - 登记表与码表比对；
  - squash 提交信息扫描；
  - refs / PR / tag / release GET；
  - 独立计数；
  - fast path 探针；
  - 10 个变异加 1 个对照。

## 3. 全量 diff：冻结路径、append-only 与范围

**冻结路径（P §6.2 第 3、5、6 行；X3）：** 以下路径在两份副本间逐字节相同：

- `core/`、`schemas/kos-record-v1.schema.json`、`schemas/project-profile-v2.schema.json`、`schemas/project-profile.schema.yaml`、`schemas/release-evidence-v1.schema.json`；
- `scripts/kos_validate.py`、`scripts/validate-kos.sh`、`VERSION`、`README.md`、`BOOTSTRAP.md`；
- `docs/project-adaptation.md`；
- `docs/design/` 下 R2 之前的全部文件；
- `ops/agent-orchestration.md`。

另有两类核对结果：

- 只在基线存在的文件：0 个。
- 自 S0b 以来 0 次提交（commits API）：P、R2A、BDA。

**append-only：**

- DS、RI 在 303e439 上以 `d68d1d6` 的字节为前缀。
- 各 PR 对 DS、RI、EV 的删除行数为 0。
- TP 只有插入、没有删除行；main guard 后移由 FIX-2 AUTH scope (7) 授权。

**逐 PR 范围：** 把每个 PR 的文件清单与 AL 对应步骤的 `paths` / `authorized_paths`、W、SUPP-1 第 5–6 项以及 S4-LEDGER-FIX 补充逐一比对。AL 之外只有 3 处修改，均有依据，且已在先前轮次审过：

| PR | 文件 | 依据 |
|---|---|---|
| #20 S2 `f503b67` | PD-R2 末尾追加 SUPP-1（+23 / −0） | Human 2026-10-01 10:16 逐字确认（PD-R2:83–104）；我在 S2 核验 R2S2-04 已审，并已处置 |
| #23 S5 `bc429c4` | S4-LEDGER-FIX AUTH 由 `active` 改为 `consumed`（+9 / −4） | PL 第五节的字段级迁移，只改 `status` / `updated_at` / `consumption_state` / 镜像行，另加一段追加 |
| #27 S7 `b0b560c` | E1-FIX AUTH 由 `active` 改为 `consumed`（+9 / −4） | 同上 |

S0b 的 plan-only-2 AUTH `consumed` 落在 AL S0b 的 `docs/authorizations/` 之内。F-6 只改 AS（+80 / −3：`updated_at`、台账行、Next handoff 行、History 追加）与 EV（+7 / −0），与 AL `S-REC`（W only）一致。

**AUTH 状态（303e439）：**

| AUTH | 状态 | 消费 | 到期 |
|---|---|---|---|
| R2A | `active` | `unconsumed` | 12-31 |
| BDA | `active` | `unconsumed` | 12-31 |
| FIX-2 | `active` | `unconsumed` | 10-17 |
| S4-LEDGER-FIX | `consumed` | — | — |
| E1-FIX | `consumed` | — | — |
| PLAN-2 | `consumed` | — | — |

不存在任何 `cleanup_task_resources` 或 lease 类 AUTH。

## 4. 设计放宽与共享抽取调用点（G-2 第 3 项）

- **R2F2-01 在 303e439 上复现。** 代码与 `fe6cb9a` 逐字节相同（`diff -rq` 只差 AS、EV）。探针日志 `probe-fastpath-t-303e439.log` 的结果：
  - docs-only 路径上，单个 authority 记录仍为 `authority_bearing_record`（exit 1）；
  - 以下情形都是 `docs_only`（exit 0）：两份、嵌在通用 fence 中（两种写法）、过深、过大、畸形 JSON、未闭合。其中后两种在 S9 上就已是 `docs_only`。
  - 位置：KPC:422 `kw.record_envelope_text(text)`。
- **其他调用点只收窄（复核）：**

  | 调用点 | 拿不到 envelope 时 |
  |---|---|
  | KLC:543 | `record_unreadable`，exit 2 |
  | KLC:618 `ledger_rows_at` | 返回 `None`，由调用方报 `record_unreadable` |
  | KPC:539、KPC:637 | 报 unreadable 或拒绝 |
  | KC:544 | 不建 blob 映射，随后由 `load_records_checked` 报 unreadable |
  | KC:587 | `snapshot_digest_mismatch` |
  | KC:1129、KLC:118、KPC:110（按 `record_id` 找文件） | 畸形文件不计入，解析失败即 fail-closed |
  | KW:1900、KW:2115 | 报 `record_unreadable` |

  只有 KPC:422 把“拿不到 envelope”当作“不是 authority 记录”。
- **已知限制的写法与补偿控制：**
  - G-3（F2D:111–115）已决定：`accept`，R5 修复；补偿控制为 §7.4 对每个 docs-only 路径人工执行 `rg -n '^```kos-record'`。
  - 303e439 上只有 AS:2682 一句“已知限制、R5 修复、附补偿控制”。补偿控制原文不在 `main`，WR 第七节与 CL 都没有这一行；CLD 已列入，S10 待执行。见 R2Rb-03、R2Rb-08。
- **全量 diff 中其他放宽：** 没有新的。以下先前已审、已处置，本轮抽查结论不变：
  - S2 的 SUPP-1（envelope 外的补充机制，R2S2-04）；
  - FIX-2 的码表例外（KOS3527 由 0 改为 2，更严格）。

## 5. 登记表与代码（双向）

- CR 第 2 节表中的 `KOS3xxx` 与 `scripts/*.py` 中出现的 `KOS3xxx` 各 92 个，差集双向为空。
- 92 行的 token 与退出码都与 `kw.CODES` 相同。
- 退出码分布 59 / 31 / 2，与 CR:165 一致。
- `test_kos_contract_registry` 在三个版本上通过。

## 6. 测试、校验与 CI

| 项 | 结果 |
|---|---|
| `bash tests/run.sh` @ 303e439 | Python 3.10.21 / 3.12.14 / 3.13.5 各 `Ran 362 tests` OK，exit 0；运行后副本无差异（`tests-main-<v>.treediff` 为空） |
| `kos_validate`（scratch root；as-of 10:27 与 14:40） | `structural_result: pass`，只有 KOS2006（12 个 Decision、8 个 AUTH 的提示） |
| `--consistency` | exit 0，22 行 |
| `--size` | exit 1，KOS3103：envelope **53005** 字节 ≥ 49152；距 61440 停止线 8435 字节 |
| hosted CI @ 303e439（push，2026-10-08 10:27:55–10:28:53 +08:00） | tests (3.10) job `113118833937`、tests (3.12) job `113118834093`，均 success；日志中各为 `Ran 362 tests` OK |
| refs（14:27 GET） | `main` `303e439`、RES-21 `kos-workspace-001/r2-fix-2-carried-batch` `76bac97`、RES-22 `kos-workspace-001/r2-rec-2-fix2-t3` `cd57f14`；没有其他分支，没有 open PR |
| tag / release | 最新为 `v0.9.0`（`c98b281`）；R2 没有 tag，也没有 Release |

## 7. 台账、分支与 BDA

- **303e439 上的台账：** 22 行，RES-1..22。
  - RES-1：clone，`live`，`assignment_close`，box 路径存在。
  - RES-2..20：`released`。
  - RES-21：`live`，`pr_ref` `{30, 76bac97…, fe6cb9a…, #M-S1..S9}`。
  - RES-22：`live`，`pr_ref` `{31, null, null, #M-REC}`。
  - 平台 refs 与 `live` / `released` 一一对应，没有漂移，也没有未登记分支。
- **BDA 有界类别：** 计数为 14 行（RES-9..22，不论 state），上限 15。
- **预算：** [S9D] G-3 的预算表与“任何情况下都不得登记第 16 行”记在 AS:2559–2568；F-6 的名额说明在 AS:2662。第 15 个名额留给 S10（RES-23）。
- **BDA 的覆盖：** 不含 S10 分支（BDA scope 末句；T4，P:279）。
- **BDA 状态：** `active` / `unconsumed`，自 S0b 起零修改。本轮没有任何删除，也不需要 BDA 动作。RES-21、RES-22 由 S10 按 T1 删除，前提见 [F2D]:76。

## 8. open ID 计数（独立抽取）

- DS 中各节表格首列的 ID，按 R2 口径计：§6 追加 3（80，含 R-a 70 项与 R1 收尾 10 项）+ 追加 4..15（16 + 12 + 14 + 18 + 21 + 19 + 19 + 17 + 13 + 14 + 12）= **255**。与 AS:2550 一致。
- FIX-2 一轮的 15 个 ID（R2F2-01..07、FIX2-Q-01..08）只在 AS:2657 / AS:2682 的 History 中，合计 **270**。Human 10:21 确认后 open 0。
- DS“§6 追加 16”、两份 FIX-2 报告与 [F2D] 的原字节都未落库（`rg` 在 `docs/reviews/` 中 0 命中），按 [F2D]:63 由 S10 落库。
- 本报告新增 R2Rb-01..10，计入后为 280，open 10，待 Human 按 M-03 处置。

## 9. 核对清单逐项（[F2D] G-2 第 1–10 项与 P:470）

| # | 项 | 结果 |
|---|---|---|
| P:470 第 23 项 | PL 的 substantive 统一定义与优先级 | **满足：** PL:58–68 含 “reviewer”，删除或放宽授权边界一律为 substantive，无法判定时按 substantive；PL:66–68 规定不一致时“按较严格的解读”；PL:152 写明被绑定正文延后改写 |
| P:470 第 5 项 | 中性词汇 | **满足：** `ops/` 中 simulator / UDID / xcodebuild / simctl / 供应商路径只出现在 WR:350（附录 A，non-normative，WR:335 起） |
| P:470 第 11 项 | 无 adopter 数据 | **满足：** `ops/` 中没有 Universe Keyboard、主机名、GB 数值、账号或 box 路径（`ops/agent-orchestration.md` 的命中为英文单词片段，且该文件不在 R2 内改动） |
| 1 | S9-Q-03 / R2S9-01 / R2S9-02（CL:16、:27、:28–29、:33） | **未在冻结输入中更正（[S9D]:46 预期如此）。** 303e439 上的 CL 与 S9 逐字节相同。CL:16 仍写 “`kos.*` extension 版本均为 `1.0-proposed`”，而 KW:36–37 的规范版本为 `1.0`、`1.0-proposed` 只是试点值，6 份 schema 的枚举都含两者。CL:28–29 的已知限制指针只指 WR 第七节，没有 PL 第十一节、模板项与 R2F2-01。CL:27、CL:33 未改。CLD 已起草、未确认。记录类条件，S10 后由我以 diff 核对（R2Rb-01） |
| 2 | D-7 | **未交付，记录口径不一：** README 与 `docs/project-adaptation.md` 零 diff；`project-adaptation.md`:40 的问题（把合同标识 `kos.release-evidence` 当作 namespace 示例）仍在。X-2 = 否已如实记录（AS:2479、EV:1343）。但 PD-R2:64 已记“README 一行授权，落在 S9”（AS:1046、AS:1090 同），而 AS:2252、AS:2371、AS:2443、EV:1253 / :1272 都把未交付归因于“未获 D-7 确认”（R2Rb-02） |
| 3 | R2F2-01 | **复现；其他调用点只收窄；补偿控制原文未上 `main`**（第 4 节；R2Rb-08） |
| 4 | R2F2-03 | 冻结输入 `--size` 为 53005（exit 1）。预测：S10 合并后约 56.1 KB（[S10D] 模拟 56112 B）至 58.8 KB（F2D:139），低于 61440；F2D:140 预测释放 S10 行后约 61.2 KB。F-6 已在 History 记录 52863 → 53005（AS:2676），但 60 KiB 停止线未写入 `main`。archive Decision **尚未起草**（[S10D]:174 列为待起草）（R2Rb-05） |
| 5 | R2F2-04 / FIX2-Q-07 / 偏差 (iv) | 停止项在 WR:302–317 列为已知限制，AS:2620–2633 的禁令表与 EV:1379 也列出。真实 lease / adapter 一行写明“R2 内不得解除”（AS:2630）。但 `--apply` 一行与 WR:324–326 只写“持续有效”。G-6 的逐字明示（F2D:171）**不在 `main`**，CL:28–29 也没有。实质上没有任何解除禁令的 AUTH，所有记录都写“持续有效”（R2Rb-03） |
| 6 | R2F2-06 (2)–(5)、(7) 与 FIX2-Q-05 | 清单逐项仍在冻结输入中：WR:200、WR:278、WR:294–298、WR:314、WR:324–326、WR:332–333；PL:89–90；TP:96；KLC `raw_body_sha256`（KLC:817）的 docstring；KW:1756 `_validator_module`、KW:2137 `KOS_RECORD_FENCE`。WR 与 `fe6cb9a` 逐字节相同。载体为 R5（F2D:197）。History 指针尚未上 `main`（R2Rb-06） |
| 7 | R2F2-05 / FIX2-Q-02 / -03 | 在 303e439 的副本上复跑（第 10 节）：P3 与 5 个对应 FIX2-Q-02 位置的自拟变异全部存活，4 个对照被杀死。R5 测试清单须写全（R2Rb-07） |
| 8 | R2F2-02 | 15 个 R2 squash 中只有 `fe6cb9a` 带 `Co-authored-by: t <t@x>`。15 个的 author 均为 `DoubleShy0N <761962425@qq.com>`、committer 均为 GitHub、verified 均为 true，单 parent。G-5 的只追加更正**不在 `main`**，AS:2541 “squash merge 时 `main` 上的提交身份不取自分支提交”仍是唯一表述（R2Rb-03） |
| 9 | [S9D] G-2 长期解释、G-3 预算表、[F2D] G-1 的 T3 记录 | G-2 原文在 AS:2554，G-3 预算表在 AS:2559–2568，均在 FIX-2 History 中。FIX-2 合并后的 T3 于 10-05 11:03:32 在 `fe6cb9a` 上执行，早于期限 16:13:32，记在 AS:2653。F-6 合并后的 T3 于 10-08 10:29:25–10:29:40 在 303e439 上执行（box `f6-work/t3-run4.log`，reconcile 与 consistency 均 exit 0），按 [F2D]:75 随 S10 进入 History，尚未落库 |
| 10 | X1–X7 | 见第 11 节；X6 见 R2Rb-04 |

## 10. 变异复跑（G-2 第 7 项）

在 303e439 的副本上运行（`r2rb/mutate_rb.py`，Python 3.13.5，每个变异跑全量 362 个测试）：

| ID | 变异 | 结果 |
|---|---|---|
| CTRL | 不变异 | OK |
| P3 | KPC:620–623 加入 `consumed → active` | **存活**（R2F2-05） |
| A1 | KPC 加入 `active → revoked`（对应 FIX2-Q-02 P7） | **存活** |
| A2 | KLC:933 `elif key.count("/") == 2` 改为 `False`（不记 repository 原始 sha；对应 K5） | **存活** |
| A3 | KLC:753–755 merge-base 不可读时不报诊断（对应 K3） | **存活** |
| A4 | KW:1825 开栏判定 `==` 改为 `startswith`（对应 W2） | **存活**：与 `kos_validate.py:470` 的相等判定产生分歧，但 16 例对拍没有覆盖 |
| A5 | KW:1848 大小上限改为 `> max_bytes + 1`（对应 W3） | **存活**：边界未测 |
| K1 / P2 / C1 / G1 | 未闭合 fence 放行 / authorization 任意字段可改 / KC 不清 `GIT_*` / KLC 不清 `GIT_*`（对照） | 全部被杀死 |

A1–A5 是我按 [F2D]:190 给出的位置自拟的变异，不是 Quality 的原规格。它们都存活，与 FIX2-Q-02 的结论一致。

## 11. X1–X7 证据（G-2 第 10 项）

| X | 冻结输入上的状态 |
|---|---|
| X1 | 三个版本 362 个测试通过，含 `test_kos_vrow_coverage`（V-COV-1） |
| X2 | 本地在 303e439 上通过，hosted CI 在 303e439 上通过（第 6 节）。但 X2 要的是“R2 最终 `main` commit”，即 S10 的 squash，须由 S10 补记 run ID |
| X3 | 满足（第 3 节） |
| X4 | 本报告：Pass with conditions；条件待 M-03 处置 |
| X5 | 尚未汇编。P:298 / :303 / :304 / :323 / :324 的部分延后已写明原因。第 16 项的 “S7（D-7：`docs/project-adaptation.md` 同步）” 与 P:70 的 README 一行未完成，须标“延后（附原因）”（R2Rb-02） |
| X6 | S1–S9 的分支行 RES-9..20 已按 T1 释放；RES-21（FIX-2）、RES-22（F-6）待 S10；没有 `phase_exit` 行。`--timeliness` 对实际时间线 exit 1（R2Rb-04）。phase exit 时点的 reconcile 待 S10 |
| X7 | R2A 尚未 `consumed`；BDA 待按 §8.2 处置；squash commit 已记入 History 14 / 15 个（`303e439` 待 S10）；CL 有 `Unreleased`；没有 tag，没有 Release |

**X6 的实情：**

- **自算结果：** 我用平台时刻自行汇编 58 个事件：15 次合并、13 次删除、13 次写回合并、17 次 reconcile。`--timeliness` exit 1，共 28 项检查，唯一的阻止项是 KOS3106 `reconcile_overdue` `$events[pr_merge 23]`：PR #23 于 10-01 15:39:30 合并，期限 10-02 15:39:30，实际 10-02 22:04:45 执行。
- **对照：** 只删去 PR #23 的合并事件就 exit 0（27 项检查）。
- **结论：**
  - X6 的 exit 0 只能靠剔除事件，或把 T5 的“resolved”当作补正，两者都会掩盖逾期。
  - 这次逾期在 AS:1856–1868 与 EV:891 有如实记录（T5-REC-1，含当时的辅助 `--timeliness` exit 1）。
  - `main` 上没有任何“`--timeliness` exit 0”的声称。
  - F-6 的 T5 判定（AS:2684–2691）只针对 FIX-2 的 T3，结论“无违反”成立：按 D-1b (i)（P:610），24 小时内执行即可。

## 12. 先前各轮条件的去向

- **S0b–S9、FIX-1：** 我各轮的报告已原字节落库（`docs/reviews/KOS-WORKSPACE-001-R2-*-verification-architecture.md`，sha256 与 box 原件相同）。各轮 finding 已在 DS “§6 追加 4..15” 中处置（第 8 节）。仍未闭合的条件都已有名义载体：
  - D-7：Residuals；
  - R2S9-01 / 02：CL-FIX、S10；
  - R2S9-05 工具侧：R5；
  - R2F1-01..03、R2S5-04、R2S6-01 Profile 部分：R5 或后续 Decision。
- **FIX-2 报告 §14 条件：**
  1. M-03 处置：已完成（10-08 10:21，open 0）。报告原字节落库待 S10。
  2. R2F2-01：已处置（G-3）。原文落库待 S10 与 CLD（R2Rb-03、R2Rb-08）。
  3. `--size`：已处置（G-4）。S10 必须运行。
  4. 偏差 (i) / (iv) 追认与禁令明示：已处置（G-5、G-6）。逐字落库待 S10。
  5. CL-FIX：已起草，未确认。
  6. **T3：** 我当时写的是“报告须在 10-05 16:13:32 前进入 `main`”，这比 D-1b (i)（P:610）与 [F2D] G-1（F2D:68、:75）严格。实际情况：reconcile 于 11:03:32 执行，在期限内；F-6 于 11:07:11 开出，早于 12:13:32；报告随 #31 于 10-08 进入 `main`。按已确认的读法，这不构成 T3 违反。**本报告撤回该条更严格的措辞**（R2Rb-10）。
  7. 禁令：持续有效。
- **FIX-2 报告 §14 承接项：**
  - FIX-2 的 check 与 merge 已补记（AS:2639–2648）；RES-21 `pr_ref` 已补（AS:2663）。
  - 待 S10：FIX-2 AUTH 标 `consumed`；`current_phase` 同步（303e439 上仍写 “FIX-2 … in progress”，F-6 按 F2D:64 不得改）；预算表更新；R2F2-02、R2F2-06 (1)(6) 的更正。

## 13. Findings

| ID | 严重度 | 位置 | 问题 | 建议 |
|---|---|---|---|---|
| R2Rb-01 | Minor | CL:16、CL:27、CL:28–29、CL:33；KW:36–37；[CLD] | 冻结输入上的 CL 仍是 S9 原文：版本表述与代码不符；已知限制指针不全，缺 PL 第十一节、模板项与 R2F2-01；CL-FIX 只有草案。这是 [S9D]:46 预期的状态，但在 S10 之前，R2 的发布说明不准确 | Human 确认 CLD 后在 S10 执行；S10 合并前我按 P:473 以 diff / hash 核对 CL:16、:27、:28–29、:33；CL:28–29 须点名 R2F2-01 与 G-6 的禁令表述 |
| R2Rb-02 | Minor | PD-R2:64；AS:1046、AS:1090 与 AS:2252、AS:2371、AS:2443；EV:1253、EV:1272；P:70、P:310；`docs/project-adaptation.md`:40 | D-7 的记录前后矛盾：批准 Decision 已逐字授权“README 一行”在 S9 落地，后来的记录却称“未获 D-7 确认”而不改 README。S9 已合并，AL 的 S10 行不含 README，R2 内已无交付路径。`project-adaptation.md` 的最小澄清（X-2 否）如实记为待处理 | S10 History 只追加一条更正：README 一行由 PR2-2 授权，S9 未使用（执行线取了更严格的读法），现延后，并写明原因与载体；X5 汇编中 P 第 16 项与 P:70 标“延后（附原因）”；是否在后续交付由 Human 决定 |
| R2Rb-03 | Minor | [F2D]:52–60、:154、:171、:188–200；AS:2541、AS:2643、AS:2683；box `f6-work/` | F-6 没有执行 [F2D] G-1 与第 2 节指定由它完成的 W 内项：<br>• G-5 更正；<br>• FIX2-Q-01 / -03 / -08 与 R2F2-05 流程规则；<br>• R2F2-06 (1)(6)；<br>• FIX2-Q-05 指针；<br>• G-3 补偿控制原文、G-6 逐字明示、G-4 停止线。<br>AS:2683 已如实写“不在本提交内”，[S10D] 已承接。<br>另有三项只在 box 中、未上 `main`：<br>• Human 10:27 对 #31 merge 的授权；<br>• F-6 合并后的 T3（run4）；<br>• #31 merge 前没有环境清单（box `f6-progress` Q-9），而该窗口内平台于 10-06 08:22 +08:00 重装过包（`/var/log/apt/history.log`） | S10 第一个提交按 D-13 (a) 记为流程偏差，并逐项只追加执行上述更正；逐字写入 G-6 明示与 G-3 补偿控制；补记 #31 merge 授权原话、run4 的 sha256、环境清单缺口与平台重装的事实；S10 的环境清单自 F2D:200 所定时点起算，并单列 10-06 的平台变更 |
| R2Rb-04 | Minor | P:454；`r2rb/timeliness-actual.json`；AS:1856–1868；EV:891 | X6 的字面要求“`--timeliness` 对 R2 实际时间线退出 0”不可满足：唯一阻止项是 PR #23 的 T3 逾期（T5-REC-1）。只有剔除事件或把 resolved 当作补正才能得到 exit 0，而这会掩盖逾期 | Human 对 X6 作出裁定（M-03；[S10D] Q-2）：按“逾期已记录、已按 T5 处置”接受，不得声称 exit 0；S10 与 closeout 引用本节的 exit 1 原文 |
| R2Rb-05 | Minor | BDA scope；P:279（T4）；F2D:140、F2D:145；[S10D]:174 | S10 登记 RES-23 后，有界类别为 15 / 15，且不得有第 16 行。S10 分支不在 BDA 覆盖内，而 G-4 规定 archive 生效（R5 实现）之前任何 phase 不得再登记台账行。释放 RES-23 的“下一次记录事件”因此没有可用的分支行，也没有删除授权；预测释放后约 61.2 KB，已超过 60 KiB 停止线。archive Decision 尚未起草 | S10 合并前由 Human 裁定 RES-23 的去向（保持如实 `live` 直到 archive，或另立 Decision、新的有界类别与例外），并起草 archive Decision（G-4）；裁定写入 S10 History |
| R2Rb-06 | Note | WR:200、:278、:294–298、:314、:324–326、:332–333；PL:89–90；TP:96；KLC:817；KW:1756、KW:2137；AS 的 envelope `current_phase` | 过时措辞与死代码清单在冻结输入中逐项仍在。WR:324–326 仍写“FIX-2 合并后两条 review lane 的只读复核尚未进行”，也没有 R2 内不解除 `--apply` 禁令的表述。`current_phase` 仍为 “FIX-2 … in progress”。均在预期之内 | 载体 R5（F2D:197）；S10 追加 History 指针并同步 `current_phase`；R5 修 WR 第七节时并入 G-6 的表述 |
| R2Rb-07 | Note | KPC:620–623；KLC:753–755、KLC:933；KW:1825、KW:1848 | 6 个有意义的变异存活（第 10 节）。A4 是对 `kos_validate` 的对拍分歧（```` ```kos-record<任意后缀> ```` 会被当作开栏），16 例对拍没有覆盖 | R5 测试清单写全：反向迁移、`active → revoked`、repository 原始 sha、merge-base 不可读、开栏判定严格相等（加对拍用例）、大小上限边界 |
| R2Rb-08 | Note | KPC:422；`probe-fastpath-t-303e439.log`；AS:2682 | R2F2-01 在 303e439 上复现，畸形 JSON 与未闭合 fence 同样落入 `docs_only`（既有缺口）；补偿控制在 `main` 上只有一句概括 | 补偿控制原文随 S10 与 CL-FIX 落库；R5 修复时把畸形 JSON 与未闭合也改为 `record_unreadable`（exit 2） |
| R2Rb-09 | Note | `fe6cb9a` 的提交信息；AS:2541 | 已复核 15 个 squash：残余只在 `fe6cb9a`；AS:2541 的不实表述仍在 | 并入 R2Rb-03 的 G-5 更正；G-5 的固定检查（F2D:155）在 S10 照做并记录 |
| R2Rb-10 | Note | 本人 FIX-2 报告 §14 条件 6 | 该条措辞比 D-1b (i) 严格，按已确认的读法不构成违反 | 记录撤回；今后的条件措辞以 P:610 为准 |

## 14. 条件与承接项

**条件（S10 合并之前；1–3 也是 S10 Entry 的一部分，F2D:268 起）：**

1. Human 按 M-03 处置 R2Rb-01..10（open 0），本报告在 S10 PR 中按原字节落库于 `docs/reviews/`。
2. CL-FIX Decision + AUTH 经 Human 逐字确认后在 S10 执行，我以 diff / hash 核对 CL（R2Rb-01；P:473）。
3. S10 第一个提交只追加完成 R2Rb-03 所列各项、R2Rb-02 的更正以及 R2Rb-06 的指针与 `current_phase` 同步。
4. X6 与 RES-23 / archive 两项由 Human 裁定，并写入 S10 History（R2Rb-04、R2Rb-05）。
5. S10 需要做到：
   - 运行 `--size` 并记录，最终 head 低于 61440，否则停止；
   - 运行 `--consistency` 与 reconcile；
   - 只在 Human 对 R2 收尾的确认与 S10 head 全绿之后，才按 T1 删除 RES-21（before `76bac97…`）与 RES-22（before `cd57f14…`）；
   - 24 小时内写回（T2）；
   - 补记 X2 的 run ID、全部 squash commit（含 `303e439` 与 S10）、R2A `consumed` 与 BDA 处置（X7）。
6. S10 只改 AL S10 行、W、SUPP-1 第 6 项与 CL-FIX scope 内的文件。若改动 `scripts/`、`tests/`、`ops/`、`schemas/`、`templates/` 或 P，须重新做冻结 review（P:473）。
7. 两项禁令持续有效：不对任何真实路径（含 RES-1）运行 `kos_cleanup --apply`；不做任何真实 lease 或 adapter 操作。R2 内不解除。

**承接项（R5 或后续 Decision）：**

- R2F2-01 的修复（R2Rb-08）；
- R2Rb-07 的测试清单；
- R2Rb-06 的措辞与死代码；
- G-5 固定检查写入 WR 或流程文档；
- R2S9-05 / S9-Q-01 的工具侧；
- archive 的实现，以及 `record_envelope_text` 读取 Profile 上限；
- R2F1-01..03、R2S5-04、R2S6-01 Profile 部分（须由逐个点名既有测试的 Decision 授权）；
- D-7 的后续交付（Human 决定）。

## 15. Non-claims

- 审阅者为 `KOS Architecture Reviewer`（agent id `fcb4dac4-3537-48b6-9d1b-1659f0fe9f9e`），独立于执行线（iOS开发大师 / Executor），受 DoubleShy0N 指派为 Architecture reviewer。如实披露：与执行线共享同一台主机（box）与同一 gh 账号 `shchnk1103`。本报告不自行认定独立性，是否满足 required-independent 由 Human 最终判定。
- 本报告没有查阅、依赖或引用 Quality lane 的 R-b 结论。
- 本报告不是 Product、Quality、Gate、merge 或 Release 的批准。不接受任何 Decision，不签发或消费任何 AUTH，不构成 M-03 处置，也不认定 X4 已满足。
- 未写仓库，未在 GitHub 上评论或回复，未删除任何分支或远端对象，未修改 `/workspace/kw001` 下任何文件。
- 本轮没有安装任何工具。box 于 10-06 08:22 +08:00 的包变更来自平台。
- 暂存目录 `r2rb/run-*` 与 `/dev/shm/r2rb-*` 已删除。
- 没有核对 S10：它尚未存在。CL 的更正、记录落库与 X2 / X5 / X7 的最终状态都待 S10 后按记录类条件核对。
- 变异 A1–A5 是自拟规格，不等同于 Quality 的原变异。
- 环境变更只依据 box 上可读的日志，不推断执行线的行为。

## 16. 已授权 / 待授权 / Blocker

- **已授权：** 本 R-b 只读审阅（Human 2026-10-08 14:20 指示；[F2D] G-2）。
- **待授权：**
  - Human 对 R2Rb-01..10 的 M-03 处置；
  - CL-FIX Decision + AUTH 的逐字确认；
  - X6 裁定（R2Rb-04）；
  - RES-23 与 archive Decision 的裁定（R2Rb-05）；
  - D-7 是否在后续交付；
  - R2 收尾确认，以及 S10 的执行、删除（RES-21 / RES-22）与 merge 授权。
- **Blocker：** 对本 R-b 结论无。对 S10 合并：条件 1、2、4 未满足之前不得合并。
