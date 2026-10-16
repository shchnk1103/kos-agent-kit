# KOS-WORKSPACE-002 W-DOC Rev 4 → Rev 5 差异核对（Quality lane，只读）

- 审阅者：Grok Bot agent `KOS Quality Reviewer`。独立于 Architecture lane，没有读它的任何产出；只按要求核对了 Rev 4 Architecture 报告的 sha256。
- 时间：2026-10-16 19:25–19:40 +08:00。
- 基线：`kos-agent-kit` `main` `014fea1d7f74b9cf7125027f1327b83dd8dc14c8`。在 `/workspace/kos-ws-001-review/repo` 中 `git fetch`，`origin/main` 与 `ls-remote origin refs/heads/main` 都是这个 sha；`refs/heads/kos-workspace-002/*` 为空。
- 披露：box 由该用户的全部 agent 共用；GitHub 只用共用账号 `shchnk1103` 做 GET，本轮实际没有发出 GitHub 请求。
- 范围：只核对 Rev 4 → Rev 5 的 diff、N-1..N-21 的落实情况、变更清单与 hunk 的对应，以及 Rev 5 的 S1 dry-run 复现。

## 0. 结论

**Verdict：Pass with conditions。**

N-1..N-21 在文本上全部落实。我的 Q-01..11 与 Info-1..5 都已关闭，部分有残余，见第 2 节。变更清单列出的 hunk 与 `diff -U3` 实测完全一致（WD 9 个，WA 7 个）。

但复现中发现一个新问题，必须在 Human 确认之前处理：

- **WDOC5-Q-01（High）。** WA 按原字节落入 `docs/product-decisions/human-seen/` 之后，因为一个 `.md` 中有两个 `kos-record` envelope，`--lifecycle`、`--consistency`、`--closeout`、`--assignment-diff` 都会报 KOS3419（KOS2112），exit 2；`bash tests/run.sh` 中 V-ARC-12 失败。7.3 第 3 项钉定的期望在 `H` 上无法达到。
- 这个问题从 Rev 4 起就存在。起草方的 dry-run、我的 Rev 4 dry-run 都没有模拟 WA 落库，所以本 lane 在 Rev 4 审阅中漏报了，在此更正。
- 按 7.3 第 5 项和 N-15，S1 需要 7.1 以外的处理时就要停下来出新 revision，不能在 S1 内消化，所以应当现在出 Rev 6 修正。

**条件：** Rev 6 修正 WDOC5-Q-01（High）与 WDOC5-Q-02（Medium），两条 lane 再做一次 diff-only 核对，之后才制作确认文件。其余各项为 Low/Info。

## 1. 输入核对

| 文件 | 字节 | sha256 | 结果 |
|---|---|---|---|
| 处置 `2026-10-16-1907-KW002-WDOC-Rev4-disposition.md` | 21683 | `796ab395795f9a14cdfb707c0227eed25ae319b6b2b4c562d30699d4bbfe97ac` | 一致；文件中没有 `kos-record` 围栏 |
| WD Rev 5 `2026-10-16-1916-KW002-WD-rev5.md` | 37193 | `6ca16c09f67de85beb37427e440e5efba3a5d4d6942705d082b97f8e5174d702` | 一致；`git hash-object` 得到 `e384db681bbb9cb2c3f8675b7bbe4d22e1220fce`，一致；导出树中复算结果相同 |
| WA Rev 5 `2026-10-16-1921-KW002-WA-rev5.md` | 19055 | `f589d022bed9a6f74be646ae1a52d833a0b1ee9c78ce80cf390106dac06a1948` | 一致 |
| 变更清单 `2026-10-16-1924-KW002-WDWA-rev5-changes.md` | 7461 | `f9aa4b401567b29f908ee5a69044c718672f39d5fdcc8e245057fab538b133a0` | 一致 |
| `/workspace/kw001/KW002-WDOC-Rev5-drafts.tar` | — | `8abcabfb884df502688bfe6a8749b888e9e340cf184512e6c836c306e8e37b19` | 一致；3 个成员与 human-seen 副本 `cmp` 相同（处置不在 tar 中） |
| WD / WA Rev 4 | 25698 / 15646 | `6a1e338c…05c2` / `4be03dfb…572a` | 一致 |
| QW（本 lane Rev 4 报告） | 26393 | `1d2dc02d907cd407d8952a3befdfc730f9defe7e95721ead52e60ef75a9a2654` | 一致，与 WA:148、:156 相符 |
| AW（只核 hash，未读内容） | 30648 | `fadacad20fa24982db62295bca20e491ec716578218b0ddbb44769222628fde8` | 一致，与 WA:148、:156 相符 |

WD 与 WA Rev 5 都没有行尾空格。

## 2. Q-01..11 与 Info-1..5 的关闭情况

处置文件 §2 末段写明：Q-01..04 对应 N-4、N-5、N-1、N-3。逐项对照后映射正确。

| 本 lane ID | 处置 | Rev 5 落点 | 状态 |
|---|---|---|---|
| Q-01 精确文件清单 | N-4、N-16 | WD:142-154、WD:174、WA:76-78、WA:117 | 关闭。残余：plan-only AUTH 是否列入 allowlist（WDOC5-Q-02）；human-seen 从 2 项改为 3 项（WDOC5-Q-04） |
| Q-02 `--discover-prefix` 的 fail-closed | N-5 | WD:103-104、WD:131 | 关闭（恰好 1 条且 sha 相等；(d)(e)；raw sha256；离线与在线） |
| Q-03 T2 的检查对象 | N-1 | WD:15-20、WD:55、WD:90-96、WD:102、WD:120-121、WD:132-133 | 关闭（前缀列举加离线 events；23h59m/24h01m 边界） |
| Q-04 "工具 advisory" | N-3 | WD:75、WD:128 | 关闭（工具声称已删除，改为文本审阅） |
| Q-05 V-ARC-12 的断言强度 | N-10 | WD:112、WD:127 | 关闭（独立解析、子集守卫、depth-1 断言、参数化入口） |
| Q-06 `phase` 与 `version` | N-9 | WD:20、WD:157 | 关闭（复现：缺 `phase` 时 KOS3403；Rev 5 已写入） |
| Q-07 `<base.sha>` | N-6 | WA:13、WA:63、WA:72 | 关闭（记号已删除，`B` 已声明）。残余见 WDOC5-Q-07（Info） |
| Q-08 activity 的重试 | N-8 | WD:47、WA:83 | 关闭 |
| Q-09 钉定期望 | N-11 | WD:176-182 | 文本关闭；但钉定值在修正 WDOC5-Q-01 之前无法达到 |
| Q-10 V-WDOC-8 的对象 | N-12 | WD:126 | 关闭 |
| Q-11 缺测的规则与 History 定稿 | N-1、N-13 | WD:94、WD:96、WD:134-136 | 关闭。残余：V-WDOC-18 的 token 没有点名（WDOC5-Q-05） |
| Info-1 行号 | N-18 | WD:91 | 关闭 |
| Info-2 / Info-4 | N-17 | WD:119、WD:130 | 关闭 |
| Info-3 | N-14 | WD:19 | 关闭（复现：现行工具对 3 个新键都报 KOS3403，`kos_validate` 不报） |
| Info-5 | N-19 | WD:188、WA:85 | 关闭 |

## 3. N 项落实表

| N | 内容 | 落点 | 状态 |
|---|---|---|---|
| N-1 | `carrier_prefix`/`carrier_history`；分页列举并记 raw sha256，任一页失败 exit 2；`--closeout` 核对 `carrier_history`；T2 以分支名为键；V-WDOC-14/15 与边界用例；PR #51 作为第一项 | WD:15-20、55、90-96、102、106、108-109、120-121、132-133、157、192 | 落实。"未定稿时阻止 closed"与"缺项"合并为 V-WDOC-14，可以接受 |
| N-2 | Exit 在 S1 合并时判定；closeout 由 W1 首个 PR 的最早提交承载；区间核对；兜底 | WD:210-215、WA:56、WA:143 | 落实。区间核对用 `--state merged`，比处置写的 `--state all` 更窄更准，同义 |
| N-3 | 删除工具声称 | WD:75、WD:128 | 落实 |
| N-4 | 精确路径；子集与 100644；冻结 R；原字节 sha；`--assignment-diff` | WD:142-154、174、180；WA:76-79、WA:117 | 落实，带两处偏差：(a) 见第 5 节与 WDOC5-Q-02/-03；(b) 见 WDOC5-Q-04 |
| N-5 | 恰好 1 条且 sha 相等；(d)(e)；raw sha256；实现要求 | WD:103-104、131 | 落实 |
| N-6 | `B` = `branches/main` 的 tip，等于 `base.sha`，fetch 之后是 `H` 的祖先 | WD:47(ii)、WA:13、63、72 | 落实 |
| N-7 | 全部 check runs 为 completed，且属于允许的 conclusion | WA:70 | 落实（WD:233 保留了旧说法，变更清单 N-7 行已说明） |
| N-8 | 端点、`:218-220` 重试、不可验证、`before≠H` 即停止 | WD:47(iv)、WA:83 | 落实 |
| N-9 | `phase`、`version`、`responsibilities.executor` | WD:20、157 | 落实 |
| N-10 | V-ARC-12 的 4 点；措辞 | WD:112、127 | 落实 |
| N-11 | 钉定期望 | WD:176-182 | 文本落实（受 WDOC5-Q-01 影响） |
| N-12 | V-WDOC-8 | WD:126 | 落实 |
| N-13 | V-WDOC-16..18；scope | WD:134-136、WA:117 | 落实（WDOC5-Q-05） |
| N-14 | 先决条件与 KOS3403 | WD:19 | 落实 |
| N-15 | R 的定义、diff-only 复审、需改 phase doc 即停止 | WD:174、183-184、154 | 落实 |
| N-16 | 三者原字节、sha 列入 | WD:153-154、WA:76 | 落实（但 WA 的落点触发 WDOC5-Q-01） |
| N-17 | V-1/4/7/12/2-3 精确化 | WD:119-130 | 落实 |
| N-18 | :1173-1205 | WD:91 | 落实 |
| N-19 | Codex 评论一句 | WD:188、WA:85 | 落实；Codex 措辞仍与 15:56 裁定一致 |
| N-20、N-21 | 接受 | WD:235 | 已记录 |

确认原话模板（WA:156）绑定了 WD 的 sha 与 blob、`<WA sha256>`、QW、AW、处置 sha、`<QD sha256>`、`<AD sha256>`，与处置 §3 第 3 步一致。没有环：WA 不含自身的 sha，也不含差异核对报告的 sha。

## 4. 变更清单与 hunk

- `diff -U3` 实测头部，WD 为 `-1,6 +1,6`、`-12,8 +12,12`、`-40,7 +44,7`、`-48,7 +52,7`、`-68,7 +72,7`、`-81,58 +85,80`、`-145,17 +171,25`、`-168,22 +202,29`、`-191,8 +232,10`；WA 为 `-1,21 +1,21`、`-30,7 +30,7`、`-42,7 +42,7`、`-53,35 +53,36`、`-101,7 +102,7`、`-110,10 +111,10`、`-139,16 +140,17`。
- 以上与变更清单 D1–D9、A1–A7 逐一相同，没有漏列或多列。各 hunk 的内容与所标的处置项相符，没有发现处置之外的改动。
- 唯一例外是 7.1 human-seen 增加了处置原字节：变更清单把它记在 N-16 名下，但 N-16 与 N-4 都没有这一项（WDOC5-Q-04）。

## 5. Dry-run 复现

**做法：**
- 导出：`git -C /workspace/kos-ws-001-review/repo archive 014fea1d | tar -x`，每个用例各自导出到 `/dev/shm/kq-wdoc5q/<用例>`。
- 记录更新：由 `tmp-wdoc5q/bin/s1sim5.py` 按 WD Rev 5 7.1 独立写出，没有读起草方的产物。内容包括：
  - `revision: 5`、`phase: "W-DOC"`、`responsibilities.executor`、`version "1.0-proposed"`、`rows: []`；
  - 现行工具不认识 3 个新键，所以正常路径中省略它们；
  - Gates、Authorization frontier、History 各追加一行；只有表头的 `## Resource Ledger`；
  - plan-only AUTH 只做允许的字段迁移；
  - human-seen 落入 WA 原字节、处置原字节和确认文件替身；reviews 放替身。
- 公共参数：`PYTHONDONTWRITEBYTECODE=1 TMPDIR=/dev/shm/kq-wdoc5q/tmp python3 -B …`；RR 为三个 records-root；`--accept-proposed`；`--as-of 2026-10-20T10:05:00+08:00`。原始输出在 `tmp-wdoc5q/out/`。

| # | 情形 | 命令 | exit | 诊断 | Rev 5 声称 | 一致 |
|---|---|---|---|---|---|---|
| 1 | 按 7.1 全部落库（含 WA） | scratch-root `kos_validate` | 0 | `[KOS2006]` | `[KOS2006]` | 是 |
| 2 | 同上 | `--lifecycle --accept-proposed` | **2** | KOS3418 ×3 + **KOS3419**（`docs/product-decisions/human-seen/2026-10-16-1921-KW002-WA-rev5.md`，"KOS2112 同一 owner record 只能有一个 canonical envelope"） | exit 0，×3 | **否** → WDOC5-Q-01 |
| 3 | 同上 | `--lifecycle`（不加 accept） | 2 | KOS3402 ×3 + KOS3419 | exit 2 | exit 码一致，诊断不同 |
| 4 | 同上 | `--consistency` / `--closeout` | **2 / 2** | KOS3418 ×3 + KOS3419 | 0 / 0，×3 | **否** |
| 5 | 同上 | `bash tests/run.sh`（复制到 `/workspace/kos-ws-002-review/tmp-wdoc5q/s1run`） | **1** | 386 个测试，`FAIL: test_v_arc_12_known_remainder`（诊断中多出 KOS3419，路径同上） | — | **否** |
| 6 | WA 移出 records-root（删除，或移到 `docs/reviews/`），其余不变 | `--lifecycle --accept-proposed` | 0 | KOS3418 ×3；phase doc 与 plan 都为 `bound`；`AUTH-KOS-WORKSPACE-002-WDOC` 链 0 | 同 | 是 |
| 7 | 同 6 | 不加 accept | 2 | KOS3402 ×3 | 2 | 是 |
| 8 | 同 6 | `--consistency` / `--closeout` | 0 / 0 | KOS3418 ×3 | 同 | 是 |
| 9 | 同 6 | scratch-root `kos_validate` | 0 | `[KOS2006]` | 同 | 是 |
| 10 | 同 6 | `bash tests/run.sh`（`tmp-wdoc5q/s1run-wa-out`） | 0 | 386 OK | — | 是 |
| 11 | 基线 `014fea1d` 导出 | `bash tests/run.sh`（`tmp-wdoc5q/main`） | 0 | 386 OK | 386 | 是 |
| 12 | 同 6，phase doc 加 1 字节 | `--lifecycle` | 2 | KOS3306（phase doc 为 `substantive`） | KOS3306 | 是 |
| 13 | 同 6，绑定用 `kind: file` | `--lifecycle` | 2 | KOS3305 | KOS3305 | 是 |
| 14 | 同 6，缺 `phase` | `--lifecycle` | 2 | KOS3403 | — | 印证 N-9 |
| 15 | 同 6，缺 `## Resource Ledger` | `--consistency` | 1 | KOS3111 | — | 符合 |
| 16 | N-1 新键负对照：`carrier_rules`、`carrier_prefix`、`carrier_history`、3 键全加（含 WA） | `--lifecycle` / `--consistency` / `--closeout` | 2 | 每种情形都有 KOS3403（另有 KOS3419，来自 WA） | KOS3403，exit 2 | 是（KOS3403 与 WA 无关） |
| 17 | 同 16 | scratch-root `kos_validate` | 0 | `[KOS2006]` | 不报 | 是 |

### `--assignment-diff` 实测

- **做法：** 在 `/dev/shm/kq-wdoc5q/ad-*` 中，从本 lane 的本地 clone `git clone --no-checkout` 出一次性 scratch clone，`checkout --detach 014fea1d` 后应用上面的模拟，再做**仅本地**的 scratch 提交。提交身份为 `scratch <scratch@invalid>`，时刻为 `2026-10-20T10:10:00+08:00`。这些 clone 的 remote 只指向本地 clone，从未推送。
- **allowlist：** 按 WD:180 独立重建，写为 `tests/fixtures/kos_plan_wdoc_allowlist.json`：
  - W：`updated_at`、`current_phase`、`extensions.kos.resource-ledger`；Current Status、Resource Ledger、History 三节，其中 History 只追加。
  - S1：`lifecycle`（只允许 `acknowledged→ready`）、`authorization_action`、`authorization_refs`、`responsibilities`、`extensions.kos.planning`；Gates、Authorization frontier 两节。
  - 路径为 7.1 清单。默认**不含** plan-only AUTH，以便走工具内建的字段级核对。
- **命令：** `python3 -B scripts/kos_plan_check.py --assignment-diff KOS-WORKSPACE-002 --step S1 --allowlist tests/fixtures/kos_plan_wdoc_allowlist.json --base 014fea1d… --head <scratch HEAD> RR --accept-proposed --as-of 2026-10-20T10:15:00+08:00`

| 用例 | exit | 诊断（KOS3418 计数另列） | 说明 |
|---|---|---|---|
| 按 7.1 全部落库（含 WA） | **2** | KOS3419（WA） + KOS3418 ×3 | KOS3419 使整个模式提前失败，其他诊断都不出现 → WDOC5-Q-01 |
| WA 移出 | 1 | **KOS3302 `docs/assignments/KOS-WORKSPACE-002.md:## Resource Ledger`** + KOS3418 ×3 | 与起草方的预测量一致，位置确认；plan-only AUTH 的 rule 为 `PL section 5 AUTH lifecycle transition (field-level)` |
| 加改清单外路径 `scripts/kos_plan_check.py` | 1 | 上述 KOS3302 + KOS3308（该路径） | 额外诊断独立出现 |
| 改写已有的 History 行 | 1 | KOS3310 `…:## History` + 上述 KOS3302 | 同上 |
| `lifecycle` 改为 `active` | 1 | KOS3302 `$assignment.lifecycle` + 上述 KOS3302 | 同上 |
| 改动 `## Authority` 节 | 1 | KOS3302 `…:## Authority` + 上述 KOS3302 | 同上 |
| **新增两个 `## Resource Ledger` 节** | 1 | **仍只有 1 条** KOS3302 | 工具按标题以 dict 归并，重复节被吞 → WDOC5-Q-03 |
| 篡改 plan-only AUTH 的 `scope`，该文件不在 allowlist | 1 | 上述 KOS3302 + **KOS3308**（plan-only AUTH） | 字段级核对生效 |
| **同上，但 plan-only AUTH 列入 allowlist 路径（照 WD:180 "S1 路径即 7.1 的清单"）** | 1 | **只有**上述 KOS3302 + KOS3418 ×3，等于钉定期望 | 篡改被放行 → WDOC5-Q-02 |

## 6. 两处偏差的意见

**(a) 用 N-4 的内建回退把 KOS3302 钉为期望，`## Resource Ledger` 节由人按 `ops/planning-lifecycle.md:89-90` 逐行确认。**

- 我读了 `014fea1d` 的 :89-90。它规定 `--assignment-diff` 对 AUTH 文件做字段级核对，"人工仍逐行确认只有上述字段与追加段落变化"。人工逐行确认是这里对 **AUTH 生命周期迁移**的补充要求，而不是允许把任意工具诊断改由人工替代的一般规则。
- N-4 第 4 项的回退本来针对"该模式不能作用于 AUTH 文件"这种情形。实测 AUTH 是可以的。起草方把回退用在了另一个对象上：现行工具在 `check_assignment` 中对**新增节**一律报 KOS3302（`rule = … if a is not None and b is not None else None`），无法加入 allowlist。这是对处置文字的扩展，应当在变更清单中标为偏差。
- 实质上可以接受：
  1. 这是可以机械判定的：期望是"exit 1，KOS3418 ×3，加恰好 1 条 KOS3302，其 `path` = `docs/assignments/KOS-WORKSPACE-002.md:## Resource Ledger`"，而工具输出的 `path` 字段正是这个字符串。
  2. 对其他越界改动是 fail-closed 的：4 个对照各自多出独立的诊断，工具没有短路。
- 残余有两点：
  1. 重复的同名节会被吞（WDOC5-Q-03）。
  2. 这节内容工具完全不看，人工确认的对象应当钉成一个可比较的模板，例如节文本的 sha。
- 结论：sound，需要补上 WDOC5-Q-03 的机械小项。前提是 WDOC5-Q-01 先修，否则该模式在 `H` 上只会给出 KOS3419。

**(b) WD 7.1 的 human-seen 从 2 项扩为 3 项，增加 Rev 4 处置的原字节。**

- 不在 N-4 的字面范围内：N-4 写的是 2 项，N-16 只列 WA、确认文件与 H-check。
- 但这样做有先例：`014fea1d` 上已经落了 W0 R-a 处置 `docs/product-decisions/human-seen/2026-10-15-2305-KW002-W0-Ra-disposition.md`，001 也落过多份处置。
- 它已经写进 AUTH `scope`（WA:117）、前置条件 5 的原字节 sha 核对（WA:76）、7.5 末行（WD:205），确认原话也绑定了处置的 sha（WA:156）。所以 Human 确认 Rev 6 的原话时就覆盖了它，不越权。
- 后果：
  - 冻结的 name-status 多 1 行 `A`。
  - 确认文件的 sha 表要列出处置（`docs/product-decisions/human-seen/2026-10-16-1907-KW002-WDOC-Rev4-disposition.md`，21683 B，`796ab395…`）。
  - 处置中没有 `kos-record` 围栏，不会触发 KOS3419（已核）。
  - 变更清单应当把它写成"处置之外的起草方补充"，而不是记在 N-16 名下（WDOC5-Q-04）。
- 结论：同意保留。

## 7. 发现

| ID | 严重性 | 位置（基线 `014fea1d`；WD Rev 5 `6ca16c09…`；WA Rev 5 `f589d022…`） | 内容 | 建议 |
|---|---|---|---|---|
| WDOC5-Q-01 | **High** | WD:153、WA:3、WA:76、WA:117；工具：`scripts/kos_workspace.py:1931-1958`（`load_records` 对 records-root 用 `rglob("*.md")`） | WA 原字节含两个 `kos-record` envelope（A、B 两节），落入 `docs/product-decisions/human-seen/` 后，凡是以 `docs/product-decisions` 作 records-root 的工具都报 KOS3419（KOS2112），exit 2：`--lifecycle`、`--consistency`、`--closeout`、`--assignment-diff`。`tests/run.sh` 的 V-ARC-12 因此失败。7.3 第 3 项的钉定期望与 Exit 都无法达到，S1 会在 7.3 停下，并按 7.3 第 5 项回到出新 revision。Rev 4 也有同样的问题。001 落入 human-seen 的草案每个文件最多只有 1 个 envelope，所以没有先例可以照搬 | Rev 6 把 WA 原字节落到 records-root 以外的稳定路径，例如 `docs/reviews/human-seen/2026-10-16-1921-KW002-WA-rev5.md`（实测移到 `docs/reviews/` 后 #6–#10 全绿），同步改 WD 7.1、WA:3、AUTH `scope`、WA:76 与确认文件的表。dry-run 必须包含 WA 落库这一步，并补一个负对照"WA 放回 `docs/product-decisions/` → KOS3419"。也可以考虑在 V-WDOC 或 CHANGELOG 中写明："含多个 envelope 的原字节草案不得放在 records-root 下" |
| WDOC5-Q-02 | Medium | WD:180（"allowlist 的 S1 路径即 7.1 的清单"）与 WD:152（plan-only AUTH 列为 M）、WA:79 | `mode_assignment_diff` 只有在路径**不**匹配 allowlist 时，才对 `.md` 走 AUTH 生命周期的字段级核对（`kos_plan_check.py` 中 `rule is None and status == "M"` 分支）。照 WD:180 把 7.1 清单（含 plan-only AUTH）整份放进 S1 路径，字段级核对就被跳过：篡改 plan-only AUTH 的 `scope` 时输出与钉定期望完全相同（§5 最后一行），WD-2 与 N-4 第 4 项的消费核对形同虚设 | WD:180 写明 allowlist S1 路径 = 7.1 清单 **减去** `docs/authorizations/KOS-WORKSPACE-002-plan-only.md`（Assignment 由 W 覆盖）。钉定期望中加一条：报告里该路径的 `rule` 等于 `PL section 5 AUTH lifecycle transition (field-level)`。allowlist 文件本身在 S1 内新建，属于自我认证，所以在 `R` 时把它的 sha 写进 PR 描述，由实现审阅对照 WD:180 逐项核对 |
| WDOC5-Q-03 | Low | WD:180、WA:79 | 工具按标题以 dict 归并 Markdown 节，新增两个 `## Resource Ledger` 时仍只报 1 条 KOS3302（已实测），钉定期望无法区分。这一节的内容工具完全不检查 | WA:79 加两个机械小项：`H` 上 Assignment 恰好有 1 行 `## Resource Ledger`（`grep -c '^## Resource Ledger'` = 1）；节文本等于 7.1 规定的表头模板（钉定其 sha，或逐字给出）。把人工逐行确认变成可复算的比较 |
| WDOC5-Q-04 | Low | WD:153、变更清单:39、:61 | 处置原字节落库超出 N-4（2 项）和 N-16 的字面范围，变更清单却记在 N-16 名下 | 在 Rev 6 的变更清单中标为"起草方补充（W0 先例）"；确认文件的表列出处置的落库路径、字节与 sha。实质保留，见 §6(b) |
| WDOC5-Q-05 | Low | WD:136（V-WDOC-18） | 期望写"`ledger_event_invalid` 一类的 fail-closed 诊断"，但 `014fea1d` 的 registry 和工具里没有这个 token，期望没有钉定 | 点名一个已有 token，或者新登记一个（`ops/contract-registry.md` 已在 7.1 中），并写出退出码 |
| WDOC5-Q-06 | Info | WD:180 | 句子错位："KOS3302（Rev 5 … 实测如此） `assignment_change_out_of_bounds`，路径是……"；`--base <origin/main>` 用了一个没有声明的尖括号记号 | 改为"1 条 KOS3302 `assignment_change_out_of_bounds`（路径 `…:## Resource Ledger`；Rev 5 在 scratch 上实测如此）"，`--base origin/main`（或 `B`） |
| WDOC5-Q-07 | Info | WA:63、WA:83 | 落库 Decision 中"命令变量"一段只列了 `<N>`、`H`、`R`、`B`，但同一落库节的第 8 项还用了 `<o>`、`<r>`、`<branch>`。这三者只在 WA:13（不落库）声明 | 在 WA:63 补上这三者 |

## 8. 意见小结

- 核对范围内的 N-1..N-21 已逐项落实，没有回退。WD-3 合并条款（祖先、CI、activity）比 Rev 4 更完整，也更机械。
- WDOC5-Q-01 是本轮唯一的实质缺陷。修正面很小，只是换一个落点，但会动到 phase doc 7.1，因此 sha 要变，WA 也要随之重出。建议 Rev 6 一并处理 Q-02..07，两条 lane 再做 diff-only 核对，之后才制作确认文件。
- 自我更正：本 lane 的 Rev 4 报告（QW）宣称 7.1 的 dry-run "逐项复现、无偏差"，但模拟中没有落入 WA 原字节，因此漏掉了 WDOC5-Q-01。QW 的 sha 已经写进确认原话，保持不变；更正以本报告为准。

## 9. 副作用与临时目录（全部保留）

- **仓库与 GitHub：** 只读。在本 lane 的 clone 中执行了 `git fetch`、`ls-remote`、`archive`；该 clone 工作区干净，HEAD 未动。没有任何推送、PR、评论或 GitHub 写入。
- **scratch clone：** 一次性 clone 都在 `/dev/shm/kq-wdoc5q/ad-*` 下，里面的 scratch 提交是**仅本地**的（`scratch <scratch@invalid>`），remote 只指向本地 clone，从未推送。为了避免读取全局配置，使用了 `GIT_CONFIG_NOSYSTEM=1`，`HOME=/dev/shm/kq-wdoc5q/home`。
- **没有触碰：** `/workspace/kw001/kos-agent-kit`、`/workspace/kw001/kw002-work`、`/workspace/kw001/wbrlg-audit/kos-agent-kit`，以及任何 Architecture 产出。也没有读起草方的 scratch（`/dev/shm/kw2-wdoc5`）。
- **运行环境：** 没有安装任何东西。Python 一律用 `python3 -B`，`PYTHONDONTWRITEBYTECODE=1`，`TMPDIR=/dev/shm/kq-wdoc5q/tmp`；事后检查没有 `__pycache__` 或 `.pyc`。
- **权限：** 没有接受任何 Decision，也没有签发或消费任何 AUTH。
- **`/dev/shm/kq-wdoc5q/` 下保留的目录：**
  - 导出与 scratch-root：`s1`、`n-pd1`、`n-kind`、`n1-rules`、`n1-prefix`、`n1-history`、`n1-all3`、`x-wa-out`、`x-wa-in-reviews`、`y-pd1`、`y-kind`、`y-nophase`、`y-noledgersec`、`root-s1`、`root-x-wa-out`、`root-n1-*`
  - scratch clone：`ad-main`、`ad-wa-out`、`ad-neg-*`、`ad-w-neg-*`、`ad-w-planauth-allowlisted-clean`
  - 其他：`home`、`tmp`
- **`/workspace/kos-ws-002-review/tmp-wdoc5q/` 下保留的目录：** `bin/`（`s1sim5.py`、`run5.py`、`ad5.py`）、`out/`（全部原始输出与 3 份 run.sh 日志）、`tar/`（Rev 5 tar 解包）、`main/`（`014fea1d` 导出）、`s1run/`、`s1run-wa-out/`（两棵模拟树的副本，用于运行 `tests/run.sh`）、`gh/`（空）。
- **交付文件：** 只写了本报告。

**待授权**：本报告只是审阅意见。WDOC5-Q-01、-02 需要先在 Rev 6 中修正并经过 diff-only 核对，之后才能做确认文件、由 Human 逐字确认。不修正 Q-01 就确认 Rev 5，S1 必然在 7.3 停下，所以它实际上是确认前的阻断条件。
