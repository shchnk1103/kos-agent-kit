# KOS-WORKSPACE-002 W-DOC Rev 7 差异核对（Quality lane）

- 审阅者：KOS Quality Reviewer（Grok Bot agent），Quality lane
- 时间：2026-10-16 20:22 +08:00
- 基线：`shchnk1103/kos-agent-kit` `main` = `014fea1d7f74b9cf7125027f1327b83dd8dc14c8`（`gh api …/git/ref/heads/main`，只读 GET；`matching-refs/heads/kos-workspace-002/` 为 0 条）。本地 `/workspace/kos-ws-001-review/repo` 含该 commit 对象，只用于 `git archive` 与本地 clone。
- 性质：只读差异核对，范围是 Rev 6 → Rev 7 的 diff 与两份变更清单的映射。没有 commit、push、PR、评论或任何 GitHub 写操作；没有 Accept Decision，也没有签发或消费 AUTH。
- 修订说明：本报告于 2026-10-16 20:25 +08:00 后修订。依据是 Human 在 20:20 +08:00 采纳的收敛标准：只审 Rev 6 → 7 的改动，以及影响 S1 或后续阶段的内容；只剩 Low/Info 时不出 Rev 8。修订内容只有三项：给每条发现加处理标记、写明是否需要 Rev 8、加本说明。没有重跑任何检查，也没有扩大审阅范围，其余内容与修订前相同。
- 环境披露：box 是共享机器，gh 账户为 `shchnk1103`。box 于 2026-10-16 19:47:41 +08:00 启动（`uptime -s`）。

## 1. 输入与核对

| 输入 | 字节 | sha256 | 结果 |
|---|---|---|---|
| `human-seen/2026-10-16-2006-KW002-WD-rev7.md` | 56064 | `ab15659f5bd5abb5a6c8383e12372550cc26bc8530a25277372e0c247e60d5bc`（blob `2ff86eb9c0837c6237fd89dd6fad7c9d700ae47f`） | 一致 |
| `human-seen/2026-10-16-2007-KW002-WA-rev7.md` | 23283 | `c1e741b8af1ebf1b1f469d91f111754ef05d5e6a8cb91a8ab93170b9d0b708c8` | 一致 |
| `human-seen/2026-10-16-2013-KW002-WDWA-rev7-changes.md`（Rev 6 → 7） | 9887 | `5f3c2bf48a47bb5b994e69a3d6752e0426ff543644ba6f37628d950ca1e1c541` | 一致 |
| `human-seen/2026-10-16-2014-KW002-WDWA-rev5-to-rev7-changes.md`（Rev 5 → 7） | 7746 | `061c9a104d8a710026c487f85a14dfad6a721fe3d2d03fc1e54443e89f17eded` | 一致 |
| `/workspace/kw001/KW002-WDOC-Rev7-drafts.tar` | 102400 | `70d8d22c040152dcc7497ac65d9be1ea29cea126f25422aa6795dc12df07d9c7` | 一致；见下 |
| WD Rev 6 / WA Rev 6 | 49707 / 21408 | `60efe53a…`（全值 `60efe53a4a8963028d110d8c277e10e85df113da324f10235b9f9217d6558c5f`）/ `ac9a3967b13f019bc56481cb450cc4f8e83acd5340d75c1253243ac7598f0e89` | 一致 |
| WD Rev 5 / WA Rev 5 | 37193 / 19055 | `6ca16c09f67de85beb37427e440e5efba3a5d4d6942705d082b97f8e5174d702` / `f589d022bed9a6f74be646ae1a52d833a0b1ee9c78ce80cf390106dac06a1948` | 一致 |
| 本 lane Rev 6 报告 | 22161 | `7715259827e104ad61bf5e1f5d0deac5f6c05f038dce4da2298369835158e0e9` | 与 WA C、D 节写入值一致 |
| Architecture Rev 6 报告 | 27240 | `5d129f2f96dcd4d30675ca428e40360d6c7c8ad886eaf7c968732700f8ceb7f8` | **只算 hash，未读内容**；与 WA 写入值一致 |

tar 只解到 `tmp-wdoc7q/tar/` 中。它有 4 个成员，分别是上表前 4 个文件，字节和 sha256 与 human-seen 中的同名文件逐一相同。

**A 项判断方式：** WDOC6-A-01..06 只依据两份变更清单和 WD/WA 草案正文判断。本 lane 没有读 Architecture lane 的任何输出，只算了它的 hash。

**`/dev/shm` 上旧临时目录的现状（只陈述事实，没有重建）：**
- `/dev/shm/kq-wdoc4q`：不存在。
- `/dev/shm/kq-wdoc5q`：不存在。
- `/dev/shm/kq-wdoc6q`：存在，创建于重启之后（19:54–19:56），内容与 Rev 6 报告 §8 所列一致。

`/workspace` 下的 `tmp-wdoc4q`、`tmp-wdoc5q`、`tmp-wdoc6q` 都还在。

## 2. 结论

**Pass。**

对 Rev 6 → Rev 7 的核对结果：
- Rev 6 → 7 变更清单的 14 + 8 个 hunk 头与实际 `diff -U3` 逐字相同，每个 hunk 的描述都与内容相符。
- 没有处置或发现之外的改动。
- WDOC6-Q-02..05 全部落实，A-01..06 在草案正文中都有落点。

我在 `014fea1d` 的全新导出与本地 scratch clone 上独立复现。记录更新只依据 WD Rev 7 §7.1 写出，WA 放在最终路径 `.md.txt`。结果：
- 全部钉定期望成立。
- `bash tests/run.sh` 386 OK。
- 新的围栏计数与标题唯一性核对按原文运行可行，并且 fail-closed。

**是否需要 Rev 8：不需要。** WDOC7-Q-01..06 都是 Info，都标为「可记入 History / 请 Human 接受」，没有「必须确认前修」的项。按 20:20 的收敛标准，可以直接进入确认文件。其中 Q-02..Q-06 涉及 S1 及以后的执行细节，建议在 S1 实现审阅或 History 中处理。

下列发现都是 Info，不构成条件：
- Rev 5 → 7 累积清单有 3 处描述错误（WDOC7-Q-01）。
- 新命令有两处使用细节（WDOC7-Q-02、-03）。
- 终止项和完整定稿项各有一处未写明的情形（WDOC7-Q-04、-05）。
- Gates 期限行可以加一个机械项（WDOC7-Q-06）。

## 3. 发现

基线 sha 都指 `014fea1d7f74b9cf7125027f1327b83dd8dc14c8`。

| ID | 严重度 | 标记 | 位置 | 问题 | 建议 |
|---|---|---|---|---|---|
| WDOC7-Q-01 | Info | 可记入 History / 请 Human 接受 | `2026-10-16-2014-KW002-WDWA-rev5-to-rev7-changes.md` §2 第 3 行、§3 第 1、5 行 | 累积清单的 hunk 头都正确，但有 3 处描述与内容不符：(a) WD hunk `-52,7` 写作“3.3 T2 行”，实际 T2 行在 3.5（WD:49-59）；(b) WA hunk `-1,13` 列了“命令变量声明”（5Q-07），但该 hunk 没有改命令变量，声明的改动在 hunk `-60,7`（WA:63）；(c) WA hunk `-60,7` 写“命令变量 `<origin/main>`”，但 WA:63 列的是 `<N>`、`H`、`R`、`B`、`<o>`、`<r>`、`<branch>`，没有 `<origin/main>` | 该清单只在 box 上使用，不落库，不影响落库字节。如果再出版本就顺手改正；否则在确认文件中注明即可 |
| WDOC7-Q-02 | Info | 可记入 History / 请 Human 接受 | WD:165、WA:77 | 按原文运行时有两处会读错：(a) “rc 为 0”指的是 rg 的退出码，但命令后接 `\| sort`，shell 的 `$?` 取的是 sort 的值。文件缺失时 `$?` 仍为 0，只有 `${PIPESTATUS[0]}` 为 2（实测）。“每个路径恰好 1 行”仍能抓到缺失（14 行变 13 行），所以结论仍是 fail-closed。(b) bash 默认不开 nullglob，所以 glob 先展开时，未匹配的 `…-S1-rereview-*.md` 会原样传给 rg，rg 报错 rc 2。这会造成误报，不会漏报 | 写明“rg 的退出码（`${PIPESTATUS[0]}` 或 `set -o pipefail`）为 0”。glob 用 `shopt -s nullglob` 展开，或用 `git ls-tree -r --name-only H` 筛出显式路径，并写明期望路径数（当前为 14） |
| WDOC7-Q-03 | Info | 可记入 History / 请 Human 接受 | WD:208 | `git show H:… \| rg '^## ' \| sort \| uniq -d` 在 `git show` 失败时同样没有输出，管道 rc 为 0（实测），单看这一项会误判为通过。`comm -13` 期望恰好 1 行，失败时为空，会抓到，所以三项合用时仍 fail-closed | 加上 `set -o pipefail`，或要求 `git show` 单独成功。不改也可以，因为现有的合用要求已能抓到 |
| WDOC7-Q-04 | Info | 可记入 History / 请 Human 接受 | WD:97-100、WD:141 | 终止项的 PR 绑定只定义了“合并前为唯一 open”与“合并后 `merged_at` 最晚”两种情形，没有覆盖：(a) 终止项的 PR 在列举中为 closed 未合并，或不在列举中；(b) `merged_at` 相同的平局。V-WDOC-19 也没有单独的 `head_ref` 不一致用例，(e)(f) 改的是 `pr` | 写明 (a) 报 `ledger_drift`；(b) 平局视为不唯一，报 `ledger_drift`。V-WDOC-19 加一条“`pr` 对、`head_ref` 不符”的用例。这些都可以在 S1 实现审阅时补 |
| WDOC7-Q-05 | Info | 可记入 History / 请 Human 接受 | WD:94、WD:98、WD:325 | 完整定稿项要求 8 个键都存在且 `additionalProperties: false`。按 3.4 (iv) 记为“事后 SHA 不可验证”时，`deletion_before` 没有可用的值，WD 也没有写这时填什么（null 或标记值），键形 schema 可能把这种合法情形判为不合格 | 写明这时 `deletion_before` 的取值（例如允许 `null`，并在 History 叙述），并在 V-WDOC-19 (g) 或 V-WDOC-11 中加一条键形用例 |
| WDOC7-Q-06 | Info | 可记入 History / 请 Human 接受 | WD:178、WD:331 | Gates 期限行规定了内容，没有钉定字节。Gates 在 S1 allowlist 内，所以 `--assignment-diff` 不检查它的内容。另外，WA:143 允许 Human 更改 AUTH `expires_at`，改了之后 Gates 中写死的日期会过期 | WD-3 第 5 项加一个机械项：`rg -c '2026-12-24T23:59:59\+08:00' docs/assignments/KOS-WORKSPACE-002.md` 至少为 1，并且该行含 `merged_at` 与 `30`。写明 `expires_at` 一旦更改，这一行随同一 PR 更新 |

## 4. 关闭情况

### 4.1 Quality（WDOC6-Q-02..05）

| ID | Rev 7 落点 | 判定 | 依据 |
|---|---|---|---|
| Q-02 Low | WD:165（`--include-zero`、显式路径、rc 0、每路径 1 行、`find`）；WA:77 | **关闭** | 按原文复现（§6 #14-#18）：14 个路径各 1 行，WA `.md.txt` 为 2，其余为 0；删掉一个列出的文件后 rg rc 2、只剩 13 行；`find` 能抓到放在 human-seen 与 `docs/design/` 的 `.md` 副本。使用细节见 WDOC7-Q-02 |
| Q-03 Info | WD:212 | **关闭** | 措辞改为 validate 0、其余 4 项 exit 2，与复现相同（#7） |
| Q-04 Info | WD:133 | **关闭** | V-WDOC-11 已含 `--derive-merged` exit 2 |
| Q-05 Info | WD:178、WD:331 | **关闭** | Gates 期限行已加入；Gates 在 allowlist `sections` 内，加这一行没有引出额外诊断（#11）。日期核对：`2026-12-31T23:59:59+08:00` 减 7 天为 `2026-12-24T23:59:59+08:00`，正确。意见见 §7.2 与 WDOC7-Q-06 |

WDOC6-Q-01（自报）记入 WD:357，措辞准确。WDOC6-Q-06 由两份新清单与新 tar 替代，丢失说明写在 WD:356、WA:152 与 WA:158。

### 4.2 Architecture（WDOC6-A-01..06）

只依据两份变更清单与草案正文判断，未读 Architecture 输出。

| ID | 变更清单所指 | 草案正文 | 判定 |
|---|---|---|---|
| A-01 | WD hunk 10、WA hunk 5 | WD:208-209（`uniq -d`、`comm -23/-13`，三项合用）；WA:80 | 落点存在；复现：字节相同的重复 `## Boundary` 节时工具输出不变，`uniq -d` 报出（#20）；内容不同的重复节时工具多报 1 条 KOS3302（#22） |
| A-02 | WD hunk 3、4、7；WA hunk 7 | WD:75（例外 PR 在 `carrier_prefix` 下）；WD:97-100；V-WDOC-19 (e)(f)；AUTH scope（WA:118） | 落点存在；补充见 WDOC7-Q-04 |
| A-03 | WD hunk 2、4、5、7 | WD:18、WD:98-99、WD:112-113、WD:141 | 落点存在；意见见 §7.1 |
| A-04 | WD hunk 8 | WD:161 | 落点存在；核对：基线上 `2026-10-02-2348-E1-fix-Decision-AUTH.md` 与 `2026-10-03-2341-FIX2-decision-auth-draft.md` 各有 1 行 `` ```kos-record ``，并且是 human-seen 与 reviews 下仅有的 2 个含围栏文件 |
| A-05 | WD hunk 8 | WD:164 | 落点存在；在 `014fea1d` 核对：`kos_workspace.py:1948`（`rglob("*.md")`）、`:2159`（`endswith(".md")`）、`kos_ledger_check.py:115`、`kos_plan_check.py:108`、`kos_validate.py:386`（`include` 缺省为 `**/*.md`），行号都正确 |
| A-06 | WD hunk 10 | WD:202 | 落点存在；`kos_plan_check.py:471-472` 确实要求 `w.evidence_path` 为字符串 |

A 项的最终关闭以 Architecture lane 自己的判断为准。

## 5. 变更清单映射

### 5.1 Rev 6 → Rev 7（`2026-10-16-2013-…-rev7-changes.md`）

| 文件 | 清单 hunk 数 | `diff -U3` 实际 hunk 头 | 逐字一致 | 内容核对 |
|---|---|---|---|---|
| WD | 14 | `-1,6`；`-15,7`；`-72,7`；`-94,7 +94,10`；`-106,8 +109,8`；`-127,7 +130,7`；`-135,7 +138,7`；`-153,16 +156,16`；`-172,6 +175,7`；`-195,16 +199,17`；`-279,6 +284,8`；`-321,7 +328,7`；`-345,6 +352,9`；`-352,3 +362,4` | 是 | 14 项描述与 `diff -U0` 内容逐项相符，包括：删去 `resource_unregistered`；行号 :2162 改为 :2159；`revision: 7`；allowlist 加入 Rev 7 两份报告；Gates 行；丢失说明；修订记录 |
| WA | 8 | `-1,13`；`-15,7`；`-30,7`；`-42,7`；`-73,11`；`-103,7`；`-112,10`；`-148,11 +148,13` | 是 | 8 项相符。hunk 4 改的是 Decision Current Status 中的 Material non-claims 行；hunk 8 的原话写入 Rev 6 两份报告的 sha，并加 `<QD7 sha256>`、`<AD7 sha256>` |

清单 §3 对每个 ID 写明了处理方式，与草案一致。清单 §4 中参考 dry-run 的各项结论都被本轮独立复现证实，见 §6，包括：WA 以 `.md` 放在 `docs/reviews/` 时多一条 KOS3308；篡改 plan-only 的 `expires_at` 时报 KOS3308。

### 5.2 Rev 5 → Rev 7 累积（`2026-10-16-2014-…-rev5-to-rev7-changes.md`）

| 文件 | 清单 hunk 数 | 实际 `diff -U3` | 逐字一致 | 内容核对 |
|---|---|---|---|---|
| WD | 11 | `-1,6`；`-12,10`；`-52,7`；`-72,7`；`-93,24 +93,28`；`-118,7 +122,7`；`-126,14 +130,15`；`-150,12 +155,28`；`-173,13 +194,107`；`-202,17 +317,18`；`-225,17 +341,25` | 是 | 第 3 行的节号写错（应为 3.5，见 WDOC7-Q-01 (a)）；其余与内容相符 |
| WA | 9 | `-1,13`；`-15,7`；`-30,7`；`-42,7`；`-60,7`；`-73,10 +73,11`；`-102,7 +103,7`；`-111,10 +112,10`；`-146,11 +147,14` | 是 | 第 1、5 行有误，见 WDOC7-Q-01 (b)(c)；其余相符 |

累积清单 §1 对丢失的 Rev 6 清单的复述，与我 Rev 6 报告所见一致：WD 10 个 hunk、WA 9 个 hunk。原文已经丢失，无法逐字核对；清单本身也写明了“凭记录复述，不是原文”。

## 6. Dry-run 与负对照

**方法：**
- 所有 scratch 都在 `/workspace/kos-ws-002-review/tmp-wdoc7q/`。`TMPDIR=/dev/shm` 只用于临时文件，本轮没有在 `/dev/shm` 留下新文件。
- 导出用 `git archive 014fea1d`。记录更新由 `bin/s1sim7.py` 依据 WD Rev 7 §7.1 写出：
  - phase doc 用原字节，`revision: 7`；
  - Resource Ledger 节由脚本从 WD 原文中取出，先断言 293 B 与 sha，再插在 `## Authorization frontier` 之前；
  - Gates 加期限行，文本依 WD:178 写出；
  - Decision 与 AUTH 取 WA BEGIN/END 节，按 D 节模板填入原话；
  - WA 放在 `docs/product-decisions/human-seen/2026-10-16-2007-KW002-WA-rev7.md.txt`；
  - 处置用原件；本 lane 的 Rev 4、Rev 5、Rev 6 与 H 核对报告用原件；
  - 确认文件、Architecture 报告、Rev 7 报告与 S1 报告用不含围栏的替身；
  - 不加 `carrier_*` 键。
- `--as-of 2026-10-20T10:15:00+08:00`；`RR` 为三个 records-root。
- `--assignment-diff` 在 `w/ad-*` 的一次性本地 clone 中运行，每个 clone 只做 1 个本地 scratch 提交（作者 scratch，`GIT_CONFIG_NOSYSTEM=1`，提交时刻 10:10），从未 push。命令为 WD:202 原文：`… --assignment-diff KOS-WORKSPACE-002 RR --project-root . --git-dir .git --accept-proposed --as-of <as-of> --step S1 --allowlist tests/fixtures/kos_plan_wdoc_allowlist.json --base 014fea1d… --head <H>`。allowlist 由脚本从 WD 原文的 JSON 解析得到，S1 路径 37 条，不含 plan-only AUTH，含 Rev 7 两份报告。
- 机械核对由 `bin/mech7.sh` 按 WD:165、WD:207-208 原文执行，glob 用 nullglob 展开。
- 本轮脚本对已存在的目录一律拒绝复用；没有删除任何目录。

| # | 用例 | 结果 | 与 Rev 7 钉定 |
|---|---|---|---|
| 1 | phase doc sha / blob / 字节 | `ab15659f…60d5bc` / `2ff86eb9…d47f` / 56064 | 一致 |
| 2 | scratch-root `kos_validate` | exit 0，`[KOS2006]` | 一致 |
| 3 | `--lifecycle --accept-proposed` | exit 0，KOS3418×3；phase doc 与 plan 都为 `bound`；AUTH-WDOC exit 0 | 一致 |
| 4 | `--lifecycle`（不加 accept） | exit 2，KOS3402×3 | 一致 |
| 5 | `--consistency` | exit 0，KOS3418×3 | 一致 |
| 6 | `--closeout`（现行工具，没有在线列举） | exit 0，KOS3418×3 | 与参考 dry-run 一致；在线列举只能在 S1 实现后验证 |
| 7 | 负：WA 以 `.md` 放在 human-seen | validate exit 0；lifecycle（加或不加 accept）、consistency、closeout 都 exit 2（KOS3419）；`--assignment-diff` exit 2（KOS3419） | 与 WD:212 措辞一致 |
| 8 | 负：phase doc 多 1 字节 | exit 2，KOS3306，phase doc 变为 `substantive` | 一致 |
| 9 | 负：AUTH 绑定 `kind: file` | exit 2，KOS3305 | 一致 |
| 10 | `bash tests/run.sh`（`rs-s1`） | Ran 386 tests，OK，exit 0 | 一致 |
| 11 | `--assignment-diff` 主用例（`ad-main`） | exit 1；KOS3418×3；KOS3302×1，path `docs/assignments/KOS-WORKSPACE-002.md:## Resource Ledger（proposed L-01 format, not adopted）`，message `section changed, added or removed outside the allowed sections`；没有其他诊断；plan-only AUTH 为 `status: M`、`rule: PL section 5 AUTH lifecycle transition (field-level)` | 一致 |
| 12 | 同上：Resource Ledger 两项 | `rg -c '^## Resource Ledger'` = 1；节 293 B，sha `2c0b6ca8175c16f1e76d42f0d4020972a5bc3d86e2a9719b18a65968633c02a2` | 一致（Rev 7 没有改这一项） |
| 13 | 同上：标题唯一性与集合 | `uniq -d` 没有输出；`comm -23` 没有输出；`comm -13` 恰好是 `## Resource Ledger（proposed L-01 format, not adopted）` | 一致 |
| 14 | 围栏计数（主用例） | rg rc 0；14 行；WA `.md.txt` 为 2，其余 13 个为 0；`find` 没有输出 | 一致 |
| 15 | 负：删除列出的处置文件（副本 `w/fence-neg-missing`） | rg 报 `No such file`，`${PIPESTATUS[0]}` = 2，只剩 13 行；`\| sort` 之后的 `$?` 为 0 | 能区分 0 次匹配与文件缺失；`$?` 的读法见 WDOC7-Q-02 |
| 16 | 负：WA 以 `.md` 放在 human-seen | `find` 输出该路径；列出的 `.md.txt` 缺失，rg rc 2 | fail-closed |
| 17 | 负：多一份 WA `.md` 副本放在 `docs/design/` | `find` 输出 `docs/design/2026-10-16-2007-KW002-WA-rev7.md`；`--assignment-diff` 另报 KOS3308 | fail-closed |
| 18 | 对照：bash 默认 glob，rereview glob 没有匹配 | rg 把字面量当作路径，rc 2 | 误报方向，见 WDOC7-Q-02 (b) |
| 19 | 负：WA 以 `.md` 放在 `docs/reviews/` | `--assignment-diff` 另报 KOS3308 | 与清单 §4 一致 |
| 20 | 负：字节相同的重复 `## Boundary` 节 | 工具输出与 #11 完全相同；Resource Ledger 两项不变；`uniq -d` = `## Boundary`；`comm -13` 为 2 行 | 只有新加的唯一性核对能抓到，fail-closed |
| 21 | 负：重复的 Resource Ledger 节 | 工具输出与 #11 相同；`rg -c` = 2；`uniq -d` 与 `comm -13` 都报出 | fail-closed |
| 22 | 负：内容不同的重复 `## Boundary` 节 | 工具另报 KOS3302 `…:## Boundary`；`uniq -d` 也报出 | 与 WD:212 一致 |
| 23 | 负：篡改 plan-only AUTH 的 `expires_at` | 另报 KOS3308 `AUTH lifecycle check: authorization fields ['expires_at'] changed`，`rule: null` | 与 WD:212 一致 |
| 24 | 负：现行工具上加 `carrier_rules`/`carrier_prefix` | lifecycle exit 2，KOS3403 | 符合 S1 必须同时改 schema 与 evaluator 的前提 |
| 25 | `git show` 路径错误时的 `uniq -d` 管道 | 没有输出，rc 0 | 单看这一项会误判，见 WDOC7-Q-03 |

## 7. 意见

### 7.1 A-03：终止项的两层判定

| 性质 | 由谁判定（Rev 7） | 现在能否测 | 本轮结果或说明 |
|---|---|---|---|
| 键形：完整定稿项为 8 个键加 `additionalProperties: false`；终止项恰好 3 个键加 `const: true` | schema 与 evaluator（parity，V-WDOC-19 (g)） | 部分能测：现行 evaluator 的关键字支持 | 我写了一个 scratch schema，用 `014fea1d` 的 `kos_workspace.schema_errors` 测试（`bin/a03_shape.py`）。`oneOf`、`const`、`additionalProperties` 都在 `_KEYWORDS` 内（`kos_workspace.py:324-327`）。完整项与终止项通过；终止项多一个键、`closeout_carrier: false`、`closeout_carrier: 1`、完整项再加 `closeout_carrier: true`，都报 `does not match exactly one oneOf branch`。真正的 schema、parity 与 KOS3403 映射要等 S1 实现后才能测 |
| 数量至多 1 项，且位于末尾 | 只由 `--closeout` 判定，报 `ledger_drift` | 不能 | 同一个 scratch schema 下，2 项终止项、终止项不在末尾都**通过**键形层（实测）。这确认了该规则不能放在 schema 中，必须由 `--closeout` 承担，V-WDOC-19 (b) 覆盖。要等 S1 之后 |
| 有终止项时 `lifecycle` 必须为 `closed` | `--closeout` | 不能 | V-WDOC-19 (d)，要等 S1 之后 |
| 绑定 closeout PR：合并前为唯一 open 的前缀 PR，合并后为 `merged_at` 最晚的前缀 PR，且 `head_ref` 一致 | `--closeout`（需要在线列举或 `--observations`） | 不能 | V-WDOC-19 (c)(e)(f)，要等 S1 之后。未写明的情形见 WDOC7-Q-04 |
| 例外 PR 的 head 在前缀之下（3.7） | 文本审阅加列举 | 不能 | 后果：例外 PR 也进入承载列举，因此也需要 `carrier_history` 定稿项（WD:96“每个已合并承载 PR 都必须有一项”）。这与“由下一个工作 PR 定稿”一致，但 V-WDOC 中没有例外 PR 的列举用例，建议在实现审阅中留意 |
| token 与退出码 | `ledger_drift` | 能 | `ops/contract-registry.md:84` 中 KOS3114 `ledger_drift` 的 exit 为 1，没有新 token |

总体：简化是合理的。schema 能表达的只放键形，不能表达的放在能看到 Assignment 与列举的 `--closeout` 中，没有新机制，parity 的边界也写清楚了。它收窄了 Rev 6 的 E-4：删去 `resource_unregistered`，由“最晚合并”规则覆盖，(c) 改为 `ledger_drift`。变更清单 §3 与累积清单 §4 都写明这一点要交 Human 知悉。

### 7.2 Gates 期限行（WD:178）

- **措辞：** 两个触发条件与第 8 节（WD:331）一致。30 天的条件以 S1 `merged_at` 为起点，S1 写这一行时还不知道这个时刻，所以只能写成相对期限，这是合理的。7 天的条件写成了绝对时刻 `2026-12-24T23:59:59+08:00`，计算正确。
- **与 E-4 / Q-05 的关系：** 落实了我 Rev 6 的 Q-05，把期限放进记录，避免更换 Executor 会话后遗失。E-4 本身没有被扩大。
- **可核对性：** 内容由 WD:178 规定，但字节没有钉定，Gates 又在 allowlist 内，工具不检查它。要变成机械项，见 WDOC7-Q-06。另外，Human 一旦更改 `expires_at`，这一行要同步更新。

## 8. 临时目录与副作用

临时目录全部保留，没有删除任何目录：

- `/workspace/kos-ws-002-review/tmp-wdoc7q/`（本轮新建）：
  - `tar`：Rev 7 tar 的 4 个成员；
  - `bin`：`s1sim7.py`、`run7.py`、`ad7.py`、`ad7b.py`、`mech7.sh`、`a03_shape.py`；
  - `out`：各用例的 JSON 输出，以及 `mech7.txt`、`mech7-missing.txt`、`a03_shape.txt`、`runsh-s1.txt`；
  - `rs-s1`：`tests/run.sh` 的运行树；
  - `w`：`s1`、`neg-wa-md`、`neg-pd1`、`neg-kind`、`neg-carrier`、`root-S1`、`root-NEG-wa-md-hs`、`home`、`fence-neg-missing`（`ad-main` 的副本，按要求删掉了其中一个列出的文件），以及 `ad-main`、`ad-neg-planauth-expires`、`ad-neg-dup-boundary`、`ad-neg-dup-boundary-changed`、`ad-neg-dup-ledger`、`ad-neg-wa-md-hs`、`ad-neg-stray-wa-md`、`ad-neg-wa-md-reviews`。8 个 `ad-*` 都是一次性 clone，各含 1 个本地 scratch 提交，从未 push。
- 以前留下的、本轮没有改动的目录：`/workspace/kos-ws-002-review/tmp-wdoc4q`、`tmp-wdoc5q`、`tmp-wdoc6q`；`/dev/shm/kq-wdoc6q`。`/dev/shm/kq-wdoc4q` 与 `/dev/shm/kq-wdoc5q` 已因重启丢失，本轮没有重建。

副作用：
- 本轮唯一的删除，是按要求在新建的副本 `w/fence-neg-missing` 中删掉一个文件，用作负对照。没有删除任何目录。
- 没有触碰 `/workspace/kw001/kos-agent-kit` 与 `/workspace/kw001/kw002-work`。`/workspace/kos-ws-001-review/repo` 只用作 `git archive` 与本地 clone 的来源。
- 没有安装任何东西，没有修改 git 配置，没有任何 GitHub 写操作。
- `/dev/shm` 中的 `kw7-*` 与 `wdoc6-arch` 不是本 lane 创建的，我没有触碰。

已授权：只读审阅、`/workspace` 下的本地 scratch 构建与测试、GitHub 只读 GET。
待授权：由 Human 按确认文件逐字确认，然后 Accept PD-KOS-WORKSPACE-002-PHASE-WDOC 并签发 AUTH-KOS-WORKSPACE-002-WDOC；由 Human 接受 WDOC7-Q-01..06（都是 Info，都标为「可记入 History / 请 Human 接受」），不出 Rev 8。
Blocker：无。
