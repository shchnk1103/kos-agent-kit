# KOS-WORKSPACE-001 R5 Rev 5 差异核对 findings 处置（供 Human 逐字确认）

**确认方式：** 回复中逐字写出“确认 R5 Rev 5 差异核对处置 `2026-10-08-2250-R5-Rev5-diffcheck-disposition.md`，sha256 `<本文件完整 sha256>`，全部按默认（L-1..L-8）”；若不按默认，逐项写明。确认时间以聊天时间戳为准，记为 +08:00。

**本文件不签发、不消费任何 AUTH，不授权开分支、推送、PR、`@codex review` 评论、删除或 merge。** L-5 的默认是把一项已知限制记入 DS，不改代码；其余各项的默认都是在 Rev 6 中修正。**Rev 6 只改 phase doc 的内容**；BDA-R5、change map 与批准文本只重填 sha、blob、字节数与版本号，另把本文件的确认记入批准文本（第 3 节）。**没有任何一项改动 AUTH-R5 或 BDA-R5 的 scope 字面。** 标“**修正 [RAD4] 字面**”的项会改写 22:26 已确认处置 K-1、K-2、K-3、K-6 中的个别措辞，意图不变；你确认本文件后，[RAD4] 中相应措辞以本文件为准。这是对处置文字的取代，**不修改任何已确认的 Decision**（[ARD]、[APR]、S10 R2A 裁定、[RAD]..[RAD3] 均不变）。这些项都要等你按 HD2-7 确认 Rev 6 批准文本之后才生效。

**缩写：** [RAD4] = R5 Rev 4 差异核对处置（`b4640fbb…aada7`，22:26 确认）；PH / BD / DA / CM = Rev 5 的 phase doc（`3526e60b…2862`）、BDA-R5（`48b3d36b…f3ac`）、批准文本（`6db9a5bb…e863`）、change map（`467ca778…3100`）；KW / KLC / KPC / KC 行号以 `717d06e` 为准。

## 0. 事实

- **输入（sha256 已复算一致）：** AR5 `/workspace/kos-ws-001-review/R5-Ra-rev5-architecture.md`，24909 B，`aca53850d54ed4ff6dd53006e3a725e704b9663c8a627c719fb47de4508a2916`；QR5 `/workspace/kos-ws-001-review/R5-Ra-rev5-quality.md`，28497 B，`67d9562bf91676820620a4590bf71b9db6bd2980030987c4745dc92121580e2c`。
- **结论：**
  - AR5：**Pass**，无 Blocker / Major / Minor。K-1..K-7 落实；R5Rb4-345..347 关闭；scope、exclusions、`#M-S1` / `#M-REC` 与 Rev 4 逐字节相同；sha 链无环；50 处简写 sha 全部一致。新增 Note R5Rb5-349。
  - QR5：**Pass with conditions**。K-1..K-7 写入；R5Ra4-Q-345..348 落实（Q-345、Q-347 的余项转为 Q-350、Q-349）。条件为 Medium R5Ra5-Q-350；Low Q-349、Q-351、Q-352；Info 5 项（未立 ID）。实测：K-3 fixture 加固定 `--as-of` 三次输出逐字节相同；K-6、K-7 命令有效。
- **两条 lane 共同确认：** Rev 4→5 计数 `-U3` 11 / 2 / 4、`-U0` 18 / 4 / 15，与 CM 相同；[RAD4]:23 把 `-U0` 的 31 写成 `-U3`（`-U3` 为 15），K-5 结论不受影响（AR5 第 5 节 (a)；QR5 Info-1）。
- **披露：** 两条 lane 都写明与执行线共用同一台 box 与 gh 账号 `shchnk1103`；AR5 未读 Quality 产出，QR5 未读 Architecture 产出，只算 sha。两者沿用 [RAD] G-13 的认定，本文件不改变它。
- **编号冲突：** [RAD4] 定为从 349 起共用序列，两条 lane 都从 349 编号（R5Rb5-349 与 R5Ra5-Q-349）；前缀不同，ID 仍唯一。
- **Executor 复核（只读，`717d06e`；模拟用 `python3 -B`，TMPDIR 在 tmpfs）：**
  - `schemas/project-profile-v2.schema.json`:65 要求 `limits` 含全部五键；:69–70 下限 `max_document_bytes` 1024、`max_envelope_bytes` 256。完整 v2 Profile（五键，512 或 4096）经 `kw.schema_errors` 为 `[]`；少一键报 `missing max_files`。
  - KLC:135 为 `load_records_checked(..., limits=self.limits())`；`Context.limits` 是方法（KLC:163）。KLC:543 为 `dict(ctx.limits(), max_envelope_bytes=1 << 62)`。
  - 首次读取后的 `fatal` 门：KPC `main`（:760–762）、KLC `main`（:1015–1018）、KC `execute`（:1056）。
  - KPC fast path（:422–428）：envelope 为 `None` 时，路径匹配 `docs_only_paths` 即 `docs_only`，否则 `outside_docs_only_paths`；属既有行为。DA:93 AUTH-R5 scope 把 KPC 改动限于“passing Profile envelope limits”，修改该判定超出 scope。
  - KLC 解析器（:982–989）：`--branch-delete-check RES_ID`、位置参数 `assignment_id`、`--records-root`、`--project-root`、`--observations`、`--as-of`；无 records root 且无 Profile 时报 UsageError（:103）。PH:120 的 J-10 简写约定含位置参数与 `--records-root docs`，但不含 `--project-root`。
  - `tests/fixtures/kos_plan_world.json`:219–228 的 Profile `kos.planning`：`version` "1.0"，`docs_only_paths` `["docs/guides/", "README.md", "docs/notes/*.md"]`。

## 1. 需要你拍板的项

- **L-1（R5Ra5-Q-350 Medium；含 QR5 Info-2）V-ARC-10 (e1)/(e2) 的逐条断言在 CLI 层大多不可观测：** fixture 中 envelope 一律 ≥ 1024 B 时，KPC:170、KLC:135、KC:519 先拒绝全部记录，`fatal` 后不进入模式，7 条入口被遮蔽、变异体存活；fast path 在 `docs_only_paths` 内按现行实现返回 `docs_only`、exit 0。AR5 未提出此点。
  - **默认：** PH 第 3.5 节 V-ARC-10 (e1)/(e2) 改为**函数层**逐条断言（直接调用该入口的函数，上限按 J-2 路径传入）；只有目标记录 envelope ≥ 1024 B、文档 ≥ 8192 B（(e2)），其余 fixture 记录 envelope < 512 B、文档 < 4096 B。预期改为下表；每行附变异证明（去掉该入口内部的上限传递后断言失败）。调用处的关键字由 (a) 覆盖。(e2) 的“无 Profile 接受”对照保留（Info-2）。

| # | 入口（函数层调用） | 对照（无 Profile） | (e1) `max_envelope_bytes` 512 | (e2) `max_document_bytes` 4096 |
|---|---|---|---|---|
| 1 | KC `Cleanup.load_working_tree()`（KC:519） | 含目标记录，无诊断 | 不含；`record_unreadable`，消息含 KOS2113 | 不含；`record_unreadable`，消息含 KOS2108 |
| 2 | KC `Cleanup.load_at_commit(<c>)`（KC:544、:549；临时 git 仓库） | 含目标，`blobs` 含其 ID | 不含，`blobs` 不含；`record_unreadable` 含 KOS2113 | 不含；`record_unreadable` 含 KOS2108 |
| 3 | KC `kw_record_path(root, roots, id, limits=…)`（KC:1129） | 返回路径 | `None` | 不适用 |
| 4 | KPC `Context(args)` 的 `ctx.records`（KPC:170） | 含目标 | 不含；`record_unreadable` 含 KOS2113 | 不含；`record_unreadable` 含 KOS2108 |
| 5 | KPC `record_files(root, roots, limits=…)`（KPC:173→:110） | 含目标 ID | 不含 | 不适用 |
| 6 | KPC `mode_fast_path(ctx, as_of)`（KPC:422），目标 decision 记录在 `notes/decision.md`（`docs_only_paths` 之外） | verdict `authority_bearing_record` | verdict `outside_docs_only_paths` | 不适用 |
| 7 | KPC `check_assignment(…)`（KPC:539） | 无 `record_unreadable` | `record_unreadable`“kos-record envelope not readable at base or head” | 不适用 |
| 8 | KPC `auth_lifecycle_change(before, after, limits=…)`（KPC:637），只改 consumption 的合法 AUTH 对 | `None` | “not an authorization record at base and head” | 不适用 |
| 9 | KLC `find_record_file(root, roots, id, limits=…)`（KLC:118） | 返回路径 | `None` | 不适用 |
| 10 | KLC `envelope_from_text(text, label, limits=…)`（:615、:618；`mode_digest --at-commit` 经 :511） | `(envelope, [])` | `(None, ["KOS2113"])` | `(None, ["KOS2108"])` |
| 11 | KLC `ledger_rows_at(git_dir, rev, path, limits=…)`（:638） | rows 字典 | `None` | `None` |

  - 第 4、5 行合为 [RAD3] 所列“KPC records / files”一条，入口总数仍为 10。`docs_only_paths` 内的 fast path 不作“拒绝”断言，见 L-5。只改 PH 第 3.5 节。**修正 [RAD4] 字面**（K-1 的 (e1)/(e2) 与预期列）。
- **L-2（R5Rb5-349 Note）“Profile 只设某一键”不符合 Profile schema：** AR5 建议在 c3 写全五键、不出 Rev 6，也可不处理；QR5 未提。
  - **默认：** 既然出 Rev 6，一并写入 PH V-ARC-10：fixture Profile 为完整 project-profile-v2 对象，测试写入 `<临时目录>/.kos/project.json`，并断言 `kw.schema_errors(<schema>, profile) == []`。文件为 `tests/fixtures/kos_ledger_archive_profile_e1.json` 与 `…_profile_e2.json`（在既有 glob 内，白名单不改）。内容：`{"version": 2, "project": {"name": "kos-ledger-archive-fixture", "repository": "github.com/shchnk1103/kos-agent-kit"}, "record_envelopes": {"mode": "advisory", "supported_schema": {"major": 1, "minor": 0}, "record_roots": ["docs"], "include": [], "exclude": [], "legacy_yaml_policy": "absent", "intra_record_mirrors": "required", "cross_document_mirrors": "off", "limits": {"max_files": 5000, "max_records": 1000, "max_document_bytes": 1048576, "max_envelope_bytes": 512, "max_json_depth": 24}}, "claims": [], "environments": [], "gate_policies": [], "legacy_exemptions": [], "extensions": {"kos.planning": {"version": "1.0", "docs_only_paths": ["docs/guides/", "README.md", "docs/notes/*.md"]}}}`；e2 只把 `max_document_bytes` 改为 4096、`max_envelope_bytes` 改为 65536。其余键都等于 `DEFAULT_LIMITS`（KW:1753）。“只设”改为“只有该键偏离默认值”。**修正 [RAD4] 字面**（K-1“只设”）。
- **L-3（R5Ra5-Q-349 Low）K-2 (i) 的取值白名单漏了 `self.limits()`：** KLC:135 已传 `limits=self.limits()`，按 J-2 不改，按字面写的 AST 测试会在这一行失败。AR5 认为 K-2 已落实，未提此点。
  - **默认：** PH V-ARC-10 (a)(i) 的取值白名单改为：参数名 `limits`、`self.limits`、`ctx.limits`、`ctx.limits()`，以及 KLC `Context` 方法内的 `self.limits()`（KLC:135、:139）。(iii) 不变（KLC:543 只查关键字）。只改 PH。**修正 [RAD4] 字面**（K-2 (i)）。
- **L-4（R5Ra5-Q-352 Low；含 QR5 Info-4）V-ARC-14 命令照抄 exit 64：** PH:120 的 J-10 简写约定会补上位置参数与 `--records-root docs`，但 fixture 在临时目录，还需要 `--project-root`。
  - **默认：** PH V-ARC-14 命令列写全：`python3 -B scripts/kos_ledger_check.py KOS-WORKSPACE-001 --branch-delete-check RES-23 --records-root docs --project-root <临时目录> --observations <临时目录>/observations.json --as-of 2026-10-09T12:00:00+08:00 --accept-proposed`（`<临时目录>` 为测试新建的绝对路径，`observations.json` 由 fixture 的 `observations` 写出）。另写明：fixture 不含 `.kos/project.json`；日后加入 Profile 时同步更新 fixture。只改 PH。**修正 [RAD4] 字面**（K-3 的命令）。
- **L-5（R5Ra5-Q-351 Low）fast path 对不可读 envelope 失败开放：** KPC:422–428 在 `717d06e` 上已如此；c3 之后较小的 Profile `max_envelope_bytes` 也会触发。QR5 建议不扩大代码范围，记为已知限制；AR5 未提。修正需改 KPC 判定逻辑，超出 AUTH-R5 scope（DA:93“limited to passing Profile envelope limits”），不能在 R5 S1 内修正。
  - **默认：** 不改代码。PH 第 3.2 节 c1 行的 DS“§6 追加 19”加记此项为已知限制；第 3.3 节加一项后续工作：“R5Ra5-Q-351：fast path 对存在 kos-record 围栏但提取失败的 `.md` 改为 `unreadable`（失败关闭），另立 Decision + AUTH”。只改 PH。
- **L-6（[RAD4] 第 0 节计数口径；AR5 第 5 节 (a)、QR5 Info-1）：**
  - **默认：** PH 第 3.2 节 c1 行的 DS“§6 追加 19”在 K-4 勘误旁加记：“[RAD4]:23 的‘`diff -U3` … 31 个 hunk’应为 `diff -U0` 31 个改动块（`-U3` 为 15）”。[RAD4] 原字节落库，不改。只改 PH。
- **L-7（QR5 Info-3）K-6 的退出码与二进制文件：** `rg` 无命中为 exit 1，exit 2 表示错误；`-uu` 不搜二进制文件。
  - **默认：** PH §7.4 第 12 项改用 `rg -uuu -n`（含二进制），并写明：exit 1 为通过，exit 0（有命中）或 2（如目录不存在）为失败。只改 PH。**修正 [RAD4] 字面**（K-6）。
- **L-8（QR5 Info-5）PH:110 的 KC 措辞：** “4 个函数从 `self.limits` 取值或加 `limits=None`”，但 `kw_record_path` 是模块级函数（KC:1119），只能走参数路径；PH:107 写法正确。
  - **默认：** PH:110 补写“`kw_record_path`（模块级，KC:1119）只经 `limits=None` 参数接收，KC:1049 传 `limits=self.limits`”。只改 PH。

## 2. 计数

| ID | 严重度 | 处置 | L |
|---|---|---|---|
| R5Ra5-Q-350（Info-2） | Medium | fix（修正 [RAD4] 字面） | L-1 |
| R5Rb5-349 | Note | fix（修正 [RAD4] 字面） | L-2 |
| R5Ra5-Q-349 | Low | fix（修正 [RAD4] 字面） | L-3 |
| R5Ra5-Q-352（Info-4） | Low | fix（修正 [RAD4] 字面） | L-4 |
| R5Ra5-Q-351 | Low | 已知限制入 DS，不改代码；第 3.3 节列后续 | L-5 |
| [RAD4]:23 计数口径（AR5 §5 (a)、QR5 Info-1；未立 ID） | Info | DS 勘误 | L-6 |
| QR5 Info-3（未立 ID） | Info | fix（修正 [RAD4] 字面） | L-7 |
| QR5 Info-5（未立 ID） | Info | fix | L-8 |

- 新增 5 个 ID（AR5 R5Rb5-349；QR5 R5Ra5-Q-349..352）：计数 352 + 5 = **357**。后缀 349 两条 lane 重复，前缀不同，ID 仍唯一。此后新 ID 从报告中最高号 352 之后接续，即从 **353** 起，两条 lane 共用。Info 不立 ID（同 [RAD2] H-12 先例）。
- 本轮关闭的前轮 ID（7 个）：R5Rb4-345..347、R5Ra4-Q-345..348（Q-345、Q-347 的余项由 Q-350、Q-349 承接）。
- 仍 open：5 个新 ID。R5Ra5-Q-351 按 L-5 以“已知限制”处置，记入 DS 后关闭；其余在两条 lane 对 Rev 6 的差异核对确认后关闭，届时 open = 0。

## 3. 下一步

1. 你确认本文件。
2. Executor 出 Rev 6，按 phase doc → BDA-R5 → Rev 6 change map → 批准文本的顺序重算 sha，只读，不写仓库。
   - **phase doc** 是唯一改内容的文本（L-1..L-8）。
   - **BDA-R5** 只重填 phase doc 的 sha256、blob、字节数与版本号。
   - **Rev 6 change map** 只重填 sha、blob、字节数与版本号，逐条列出 Rev 5→6 改动与 L 项的对应，`diff -U3` 与 `-U0` 计数实测。
   - **批准文本**只重填三者的 sha、blob、字节数与版本号；处置确认段在 20:29、20:59、21:54、22:26 四条之后逐字加记本文件的确认（分钟精度），第 1 节表加本文件一行，G-13 独立性句保留。
   - AUTH-R5、BDA-R5 的 scope 字面与 `#M-S1` / `#M-REC` 条款文字不变。
3. 两条 lane 只核对 Rev 5→6 的差异与本文件各项。
4. 你按 HD2-7 引用 Rev 6 批准文本的 sha256 逐字确认，之后才进入 R5-S1 Entry（E1–E6）。下列文件在 c1 原字节落库，DS“§6 追加 19”记入本轮：本文件、AR5 / QR5、Rev 6 差异核对报告、Rev 5 与 Rev 6 文本。
5. 两项禁令持续有效；RES-23 保持 `live`；R2A 保持 `active`，在 S1 c1 之前不使用。
