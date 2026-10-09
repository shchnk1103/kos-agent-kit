# KOS-WORKSPACE-001 R5 Rev 2 增量复核（Architecture）：phase doc、BDA-R5、批准文本 Rev 2 与 change map

| 项 | 内容 |
|---|---|
| 审阅者与独立性披露 | 审阅者为 `KOS Architecture Reviewer`（agent id `fcb4dac4-3537-48b6-9d1b-1659f0fe9f9e`），独立于执行线（iOS开发大师 / Executor），受 DoubleShy0N 指派为 Architecture reviewer。如实披露：与执行线共享同一台主机（box）与同一 gh 账号 `shchnk1103`。本报告不自行认定独立性，是否满足 required-independent 由 Human 最终判定。 |
| 独立性记录 | Human 已在 [RAD] G-13（2026-10-08 20:29 +08:00）记录独立性判断：两条审阅线认定为独立，共享主机与账号的限制已记录。本报告只引用这一记录，不自行作出判断 |
| 审阅类型 | R5 Rev 2 增量复核（只读）：只看 Rev 1→Rev 2 的差异、[RAD] G-1..G-13 的落实与 change map 第 3 节的偏离 |
| 审阅时间 | 2026-10-08 20:36–20:42 +08:00（box 时钟） |
| 上一轮 | 本 lane R5 R-a 报告 `/workspace/kos-ws-001-review/R5-Ra-architecture.md`，31834 B，sha256 `82685293c09d96feabefbc0cd662eb13918859af9783167a718c078458945afb`（已复算，一致），findings R5Ra-01..14 |
| 依据 | [RAD] `2026-10-08-2030-R5-Ra-findings-disposition.md`，15773 B，97 行，sha256 `95569139fe585b384a13e87c5acea2c8358fa92d340391f58914b7388a1d9258`（已复算，一致；Human 20:29 确认，G-1..G-13 按默认）；[ARD] `2026-10-08-1455-ledger-archive-decision-draft.md`，9624 B，`58fcbfca84d1174b44124abe317d717cdc1ca3c306a5d83a9e152db05f5c9fbb`（已复算，一致） |
| 基线 | `gh api` GET `git/matching-refs/heads`：`main` = `717d06eb40416abd714e2a26f68cf6f0834718c8`，未变；远端只有 `main` 与 `kos-workspace-001/r2-s10-closeout` @ `117f9f487934cfecf98c9cab1bfedd4c0b2f37d9`。代码核对沿用 R-a 时的解包副本 `/workspace/kos-ws-001-review/r5ra/t-717d06e/`（同一 commit） |
| Quality lane | **未参阅 Quality lane 的任何输出**（R-a 的 QR 文件与本轮的 Rev 2 复核都没有打开）。[RAD] 本身转述了 QR 的 Q-xx 编号与模拟数字，本 lane 按指派读了 [RAD]，但没有据此复核或引用 QR 的结论 |
| 方法 | 只读：`sha256sum` / `wc` / `git hash-object` 复算；`diff` Rev 1 与 Rev 2；对 `717d06e` 副本 `rg` / `sed`；只用 `gh api` GET。Python 只用于解析 JSON（`python3 -B`，`PYTHONDONTWRITEBYTECODE=1`）。这几次调用没有设置 TMPDIR，也没有产生临时文件，如实记录。scratch 只有 `/workspace/kos-ws-001-review/r5rev2/`（`r5-allowlist.json` 取自 PH 第 3.6 节，用于 JSON 合法性检查）。没有写仓库，没有在 GitHub 上评论，也没有修改 `/workspace/kw001` 下的任何文件（`s10-work/` 只做了列目录与 sha256 复算） |

缩写：PH / BD / DA = Rev 2 的 phase doc、BDA-R5、批准文本；PH1 / BD1 / DA1 = Rev 1；CM = change map；[RAD]、[ARD]、[APR] 同 [RAD] 第 0 节。`717d06e` 上的代码：KW = `scripts/kos_workspace.py`，KLC = `scripts/kos_ledger_check.py`，KPC = `scripts/kos_plan_check.py`，KC = `scripts/kos_cleanup.py`，AS = `docs/assignments/KOS-WORKSPACE-001.md`。

---

## 0. 对象复算

| 对象 | 声明 | 复算（B / 行 / sha256 / git blob） | 结果 |
|---|---|---|---|
| PH `2026-10-08-2035-R5-phase-doc-draft-rev2.md` | 32170 B，`4e798ed6…3a73` | 32170 / 286 / `4e798ed6798acf709b0a6190706d5ef3cb9bffda99a70a1ae4993715f3602a73` / `a340a95161d3108d02acdfcf29955565b367bbc0` | 一致（blob 等于 BD:7、DA:15、CM:7） |
| BD `2026-10-08-2035-R5-branch-delete-auth-draft-rev2.md` | 7907 B，`0a41daf6…ab42` | 7907 / 83 / `0a41daf6062efe6c383bf08e11bba03a534841ef41a75adf869e6594029aab42` / `4568bf1542a73de7775905909afc5194c06b2567` | 一致（blob 等于 DA:16、CM:8） |
| DA `2026-10-08-2035-R5-decision-auth-draft-rev2.md` | 15071 B，`f90859a7…bfd1b` | 15071 / 116 / `f90859a788e35d6c4ec1142ae4836648e5013aae4cb2800d068db682851bfd1b` | 一致 |
| CM `2026-10-08-2035-R5-rev2-change-map.md` | 5715 B，`22c543ed…438b` | 5715 / 45 / `22c543edf13241c1289d8d67541363bac16a080f1876bb1f6d577f91f6bf438b` | 一致 |
| PH1 `2026-10-08-2010-R5-phase-doc-draft.md` | `f1fe7700…1f1e` | 20990 / 150 / `f1fe7700423043cf6cb3846668ade5eb32db72481967b284627894cab5901f1e`（mtime 20:05:25） | 未变 |
| BD1 `2026-10-08-2010-R5-branch-delete-auth-draft.md` | `0f5fb4fb…7a4c` | 6952 / 69 / `0f5fb4fb23e9d260d32a2389b79af758cc2f1da12243ba17fdb9dbaf13277a4c`（mtime 20:06:50） | 未变 |
| DA1 `2026-10-08-2010-R5-decision-auth-draft.md` | `8a459c54…f569` | 13284 / 98 / `8a459c54cfb21f291193d2efa1327584428c9f937984da91e34b9bb35b6ff569`（mtime 20:07:43） | 未变 |

**全部一致。** 另外复核了以下各项：
- PH:23、DA:17 中 [RAD] 的 15773 B 与完整 sha256；PH:24 中本 lane R-a 报告的 31834 B 与 `82685293…5afb`；DA:9 中 Rev 1 三份的 sha256 前后缀。
- Rev 2 三份文本中没有行尾空白。
- 已落库或待落库的文本中都没有 ```` ```kos-record ```` 围栏（PH 与 BD 中只以行内文字提到 `kos-record`）。

---

## 1. 总体结论

**Pass with conditions。** 无 Blocker，无 Major。

- [RAD] G-1..G-13 在 Rev 2 中逐项落实，内容没有超出处置原文。R5Ra-01..14 中：13 项已关闭；R5Ra-01 部分关闭，主体已落实，剩下的 scope 字面精度问题转为 R5Rb2-01。
- 五项不变量都没有放宽：2 行限制、61440 停止线、两项禁令、BDA-R5 `res_id_whitelist` 边界、Codex / `@codex review` 范围（第 4 节）。
- sha 绑定链仍然无环，可以定稿（第 3.5 节）。
- 新 findings：Minor 6 项，Note 3 项（第 5 节）。

**条件：** R5Rb2-01、R5Rb2-02 涉及 AUTH-R5 scope 字面（DA:82）与 PH 第 3.2 节的文件限定。Human 一旦确认，这些文字就被 sha256 冻结，所以建议在 Human 按 HD2-7 确认之前出 Rev 3 修正；或由 Human 逐字裁定接受（附已知限制）。R5Rb2-03..06 建议一并修正，也可以在 c1 的 History 中补记。Note 可在实现时处理。

---

## 2. Rev 1→Rev 2 逐项核对（G-1..G-13）

逐文件 `diff`：PH 差异 334 行（大幅改写），BD 与 DA 为局部改写。BD 的 envelope `extensions` 段（BD:40–52）与 BD1 逐字相同。

| G | 处置要求（[RAD]） | Rev 2 落点 | 判定 |
|---|---|---|---|
| G-1 | `tests/test_kos_templates_scratch.py` 进入 c1 清单，只改对照对象与 as-of；变异证明；c1 预期；次序 | PH:68（次序、V-TPL-1 修正、文件限定）；PH:136（allowlist）；PH:206（c1 预期，`717d06e` 上仍检出 KOS2437）；PH:244（§7.4 第 2 项）；DA:32（次序）；DA:82（scope 限定） | 忠实 |
| G-2 | KC、KPC 进入 c3 清单，只改调用点传入 Profile 上限，测试只追加 | PH:70；PH:98–101；PH:122（V-ARC-10）；DA:82；新增 P-25（PH:281） | 基本忠实；偏离见第 3.1 节，精度问题见 R5Rb2-01..03 |
| G-3 | 生效时点；预算与停止规则；`r5-` 至多 2 行；关闭未合并的 RES-24；BD:59 更正 | PH:43–52；PH:73–75；PH:230、:233（X3、X6）；PH:246；PH:280（P-15）；BD:65–75；BD:81–82；DA:82（“at most 2 … including r5-rec branches, a third never registered”）；BD:31 | 忠实 |
| G-4 | merge 确认写 H，授权 H..cW 只改 W5 的 cW；时间预算；T2 出路 | PH:73；PH:167；PH:194；DA:25 | 忠实 |
| G-5 | Codex 判据、起点、60 分钟、重新请求 1 次、只在 DS 处置、5 个端点 GET | PH:55–60；PH:161；DA:34；DA:82 | 忠实；措辞问题见 R5Rb2-07 |
| G-6 | RES-23 被接受的精确形态、失效条件、不构成先例、GET 落库 | PH:175–188；PH:250；BD:59–64；DA:30 | 忠实；字段名精度见 R5Rb2-08 |
| G-7 | `--timeliness` 事件源含 archive evidence；预期 exit 1；不得声称 exit 0 | PH:208–211；PH:125（V-ARC-13） | 忠实 |
| G-8 | 原字节落库到两个 evidence 路径；`env-check-c3.log` 例外；P-14 改写 | PH:143–161；PH:60 (8)；PH:253；PH:279；DA:82 | 基本忠实；文件选择见第 3.2 节与 R5Rb2-04 |
| G-9 | V-ARC 表、变异证明、第 3.3 节逐项指针、W3 / A5 并入 | PH:107–125；PH:84 | 忠实 |
| G-10 | (a) “通过”定义；(b) KLC `--base`；(c) allowlist 内容；(d) 说明段落；(e) 已归档行计数；(f) 字典序 | (a) PH:95、:230；(b) PH:94（`--archive-base`）、:248；(c) PH:127–141；(d) PH:96；(e) PH:103、:121；(f) PH:91、:114 | 忠实 |
| G-11 | 估算；逐提交 `--size`；A-3 “open”定义；整批停止；A-2 (5) 时点；删除单独确认格式 | PH:35–36；PH:60 (7)；PH:104；PH:71；PH:97、:249；PH:3、BD:3 | 忠实 |
| G-12 | RES-2..7 延后项；exclusions 加两项；WR 区分 `archive` / `archive_ref`；CL 已知限制；占位符检查 | PH:87；DA:83、:100（REG:234 的项目自有 token，只收窄）；PH:105；PH:85；PH:252、DA:94 | 忠实 |
| G-13 | 确认句保留独立性认定 | DA:5；DA:36；DA:116；PH:239 | 忠实 |

### 2.1 R5Ra-01..14 逐项状态

| ID | 原严重度 | 状态 | Rev 2 证据 |
|---|---|---|---|
| R5Ra-01 | Major | **部分关闭** | KC、KPC 已进入 c3 清单与 AUTH-R5 scope（PH:70、DA:82），全部 8 行 / 10 次调用都已列出（PH:101）。剩余问题：按字面理解，scope 不允许为传递上限而改动所在函数的签名，见 R5Rb2-01；相关的一致性问题见 R5Rb2-02、R5Rb2-03 |
| R5Ra-02 | Major | 关闭 | PH:74（生效 = Human 在 S1 合并后的逐字确认）；PH:75（REC-1 在生效之后，第 2 行未被占用才能登记）；PH:43–52（预算、超限后果、停止规则）；DA:82 改写 |
| R5Ra-03 | Minor | 关闭 | PH:178–187；BD:60–63（精确形态、失效条件、不构成先例）。字段名精度见 R5Rb2-08（Note） |
| R5Ra-04 | Minor | 关闭 | PH:57–59（摘要评论 Commit = head、Completed、时刻晚于请求；PR 上的 👍 只作辅助；5 个端点 GET 落库）。措辞问题见 R5Rb2-07（Note） |
| R5Ra-05 | Minor | 关闭 | PH:167；DA:25（H 与 cW 的关系，`git diff --name-only H..cW`）；PH:194（T2 出路） |
| R5Ra-06 | Minor | 关闭 | PH:95；PH:230（“通过”定义） |
| R5Ra-07 | Minor | 关闭 | PH:94（KLC `--archive-base`）；PH:119（V-ARC-6）；PH:141、:244（“只在 c1”改为人工核对） |
| R5Ra-08 | Minor | 关闭 | PH:50、:75；BD:72、:74、:82（第 2 行只能由非 `r5-` 事件删除；第 3 行使所有 `r5-` 行谓词 1 失败） |
| R5Ra-09 | Minor | 关闭 | PH:208–211；PH:125 |
| R5Ra-10 | Note | 关闭 | PH:103；PH:121。核实：远端分支删除的谓词只在 KLC `--branch-delete-check` 中求值（KLC:893–915）；KC 不删除远端分支（KC:660、:879），所以只在 KLC 中传入已归档行就够了 |
| R5Ra-11 | Note | 关闭 | PH:96 |
| R5Ra-12 | Note | 关闭（`accept`，延后） | PH:87 |
| R5Ra-13 | Note | 关闭 | (1) PH:36；(2) PH:104；(3) PH:71；(4) PH:97；(5) PH:3、BD:3 |
| R5Ra-14 | Note | 关闭 | (1) DA:83、:100；(2) PH:105；(3) PH:85 |

计数：关闭 13，部分关闭 1（R5Ra-01），仍 open 0。

**自我更正：** R-a 报告 R5Ra-01 写的是“7 处调用中有 6 处”在 KC 与 KPC。按 `717d06e` 实数，`record_envelope_text(` 的调用为 KC 3 处、KPC 6 处、KLC 1 处，共 10 次调用、8 行。CM:44 与 PH:101 的“8 行”是正确的；[RAD] G-2 的“6 个调用点”沿用了不精确的口径。结论不受影响。

---

## 3. change map 第 3 节的偏离与指定核对项

### 3.1 P-25：共享函数 `profile_limits`

**代码事实（`717d06e`）：**
- KC 不读 Profile：`rg -i profile scripts/kos_cleanup.py` 无命中；参数只有 `--project-root`（KC:1148），没有 `--profile`（KC:1145–1163）。所以只改调用点，KC 无法拿到 Profile 上限，CM:44 的说法属实。
- KPC 已经读取 Profile：`load_profile(project_root, profile)`（KPC:67–75）支持 `--profile`，并在 KPC:166 存入 `ctx.profile`。KLC 也一样（KLC:72–82，取法见 KLC:163–166）。
- 调用处所在的函数：KC:544 在 `load_at_commit`（KC:523），KC:587 在 `check_snapshot`（KC:580），KC:1129 在模块级 `kw_record_path(project_root, roots, record_id)`（KC:1119）；KPC:110 在模块级 `record_files(project_root, roots)`（KPC:96），KPC:422 在 `mode_fast_path`（KPC:397），KPC:539 在 `check_assignment`（KPC:531），KPC:637 在模块级 `auth_lifecycle_change(before, after)`（KPC:628）；KLC:118 在模块级 `find_record_file`（KLC:106）。
- 同一工具内另有一条读取记录的路径没有传上限：KC:519、KC:549、KPC:170 的 `kw.load_records_checked(...)` 都没有 `limits`，回落 `DEFAULT_LIMITS`（KW:1881）。KLC:131 传了 `limits=self.limits()`。
- `extract_kos_record` 把传入的上限与 `DEFAULT_LIMITS` 合并（KW:1837），所以只传部分键也成立。
- Profile schema 允许 `max_envelope_bytes` 为 256..1048576、`max_json_depth` 为 2..64（`schemas/project-profile-v2.schema.json`:70–71）。
- 本仓库根目录没有 `.kos/project.json`；`templates/.kos/project.json` 的 `limits` 与 `DEFAULT_LIMITS`（KW:1753）逐值相同。

**判定：**
1. **是否在 G-2 语义与 [ARD] A-2 (7) 之内：** 在。A-2 (7) 要求 `record_envelope_text` 的使用方改读 Profile 上限，无 Profile 时回落 `DEFAULT_LIMITS`。对 KC 来说，每个工具一处取上限的调用是最小实现；备选方案（KC 只回落默认值）会使 A-2 (7) 在 KC 上不完整。对 KPC 来说，这次调用不是必需的，因为 `ctx.profile` 已经存在（见 R5Rb2-03）。
2. **文件范围：** 没有扩大。KC、KPC 已由 G-2 加入；KW 本来就在清单内（PH:70）。
3. **AUTH-R5 allowlist / scope：** DA:82 写的是“limited to passing Profile envelope limits at their record_envelope_text call sites through one shared kos_workspace helper call each, with append-only tests”，有界且已显式写出。但按这句字面（以及 PH:70“**只限**调用处”、PH:244“只改第 3.2 节所限位置”），KC:1119、KPC:96、KPC:628 等函数的签名与调用方都不能改，而这些改动是传入上限所必需的，见 R5Rb2-01。
4. **工具行为变化：** 对本仓库与模板采用方，无变化（没有 Profile，或者 Profile 的上限等于默认值）。对上限非默认的 Profile，KC / KPC 的接受与拒绝边界会按 Profile 改变，这正是 A-2 (7) 的意图。这一变化与两项禁令无关：KC 的 `--apply`、删除与 cleanup 路径都不改，PH:31 也写明了这一点。附带的不一致见 R5Rb2-02、R5Rb2-03。

### 3.2 G-8 的文件选择

- CM:45 选用 box `s10-work/c3/assignment-diff-c3.txt`（16:02:23，5195 B，`ea0d5e54…6743`），不选 `assignment-diff-c3-wt.json`（15:49:19，工作树上的运行）。AS:2945 写的是“在提交后运行”，c3 的提交信息文件时刻为 16:01:29，所以这个选择正确。但输出中 `"head": "HEAD"` 是符号名，不是 sha，见 R5Rb2-04。
- PH:145–159 列出的 10 个文件，字节数与 sha256 前后缀都已在 box 上逐一复算，全部一致，合计 50601 B（= [RAD] G-8 的 45406 B + 5195 B）。`env-check-c3.log` 12235924 B、`e57fa757…1e85` 为大小例外，一致。
- **遗漏：** [APR] 第 13 项（`2026-10-08-2000-R5-approach-draft.md`:23）写的是“c3 `--assignment-diff` **与 c3 的 check**（AS:2945）”。box 上 c3 head `117f9f4` 的 check-runs 原文是 `get/cr-117f9f487934cfecf98c9cab1bfedd4c0b2f37d9.json`（13528 B，`93a791e1…a8d8`，3 个 run 均为 `success`），不在列表中。AS:2945 说的提交后复跑日志 `tests-c3-<v>.log`，在 box 上的实际文件名是 `tests-c3post-<v>.log`，同样没有处理。另外 `post/` 下两个 0 字节的 `.err` 文件没有说明。见 R5Rb2-04。

### 3.3 allowlist 新增 `extensions.kos.planning`

- 位置：S1 step 的 `envelope_fields`（PH:137），JSON 合法（已解析）。先例：R2 allowlist 的 S0b step 同样含有 `extensions.kos.planning`（`tests/fixtures/kos_plan_r2_allowlist.json`）。
- **它能写什么：** KPC 按字段粒度比较 envelope（KPC:542–549：`envelope_changes` 之后按字段名查规则），所以在整个 S1 PR（`base..head`）内，`kos.planning` 整个 extension 的**任何键**都能通过工具检查，包括 `phase_docs`、`authorization_history` 以外的键，工具也不区分“只在 c1”。
- **边界：** 文字上有界：W5 写的是“只在 S1 c1：`.phase_docs` 与 `.authorization_history` 追加”（PH:53），AUTH-R5 scope 写的是“append-only extensions[\"kos.planning\"] phase_docs and authorization_history entries”（DA:82），PH:141 写明“由 §7.4 第 2 项逐提交核对”。但 §7.4 第 2 项（PH:244）只写了“只在 c1 的字段只出现在 c1”，没有写“其他键逐字不变、两个数组只追加”。结论：有界，但只靠人工核对，而且核对项写得不够具体，见 R5Rb2-09（Note）。S-REC 的 `envelope_fields` 为空（PH:138），REC 不能改 `kos.planning`。

### 3.4 M-REC 写 R5 evidence 路径

- 边界：DA:26 与 PH:168 写明 M-REC 只改 W5 与 `docs/evidence/KOS-WORKSPACE-001-R5/`；allowlist 的 S-REC `paths` 只有该目录（PH:138），`envelope_fields` 为空。AUTH-R5 scope 限定为“byte-identical machine outputs”（DA:82）；§7.4 第 11 项要求与 box 源 `cmp`（PH:253）。
- 结论：按路径前缀有界，工具可以检查。内容只靠文字与人工核对来限定，有两个缺口：
  - 没有限制文件类型。KW 的 `load_records` 会扫描 records root 下所有 `*.md` 中的 envelope（KW:1880、:1896），而 Profile 模板的 `record_roots` 含 `docs/evidence`。往该目录写入带 envelope 的 `.md`，就等于新增记录。
  - PH:161 把“测试日志摘要”列为该目录的内容，而摘要不是 DA:82 所说的“byte-identical machine outputs”，两处文字不一致。
- 另外，M-REC 的 merge 前条件（PH:60）不含 lane review。见 R5Rb2-06。

### 3.5 sha 绑定链

- 方向：PH（不含其他文件的 sha，只按文件名提到 DA 与 CM：PH:3、:201）→ BD（BD:7 绑定 PH 的 sha256 与 blob）→ DA（DA:5、:15–16 绑定 PH 与 BD；DA:17 引用 [RAD]）。[RAD] 是上游文件，不含任何 Rev 2 的 sha。CM 绑定 PH 与 BD（CM:7–8），刻意不含 DA（CM:9）。DA 只按文件名引用 CM（DA:9），不含 CM 的 sha256。
- 结论：**无环，可以定稿。** Human 只需确认 DA 的 sha256 `f90859a7…bfd1b`；DA:5 的确认句已写入 PH 与 BD 的完整 sha256。
- 缺口：CM 不在任何绑定中，也不在 c1 的落库清单中（PH:68），但 PH:201 把“[RAD] G-1..G-13 的映射”指向 CM。E2（PH:219）依赖的两份 Rev 2 增量复核报告，也不在落库清单中。见 R5Rb2-05。补救方案不会产生环：CM 位于 DA 上游，可以把 CM 的 sha256 加进 DA 第 1 节的表。

---

## 4. 不变量

| 不变量 | Rev 2 证据 | 判定 |
|---|---|---|
| 2 行限制（[ARD]:19） | PH:43–51（含 `r5-rec-*` 至多 2 行，不得登记第 3 行）；DA:82；BD:31（“a third row never registered”）；BD:45 `max_rows: 2` 与 BD1 相同。G-3 把生效时点定在 Human 确认，使 REC-1 在 [ARD] 意义上位于生效之后，但 AUTH-R5 与 BDA-R5 仍把 R5 期间的 `r5-` 行限制在 2 行 | 未放宽 |
| 61440 停止线 | PH:35（生效前沿用 [ARD]:19 原句；`base..head` 的每个提交都运行 `--size`）；PH:36（峰值 c2 约 56.3 KB）；机器输出不进 envelope | 未放宽（还加严为逐提交检查） |
| 两项禁令 | PH:31（非范围；KC 的改动只为 A-2 (7)）；DA:37；DA:82 结尾；DA:83 保留 `cleanup_task_resources`、`real_environment_operation`、`host_or_environment_action`，新增 `tool_or_runtime_install`、`worktree`（只收窄）；DA:107 | 未放宽 |
| BDA-R5 `res_id_whitelist` | BD:44 `["RES-23"]`，BD:40–52 与 BD1 逐字相同；BD:32 exclusions 不变；BD:74 不覆盖其他 `r2-` 行与 RES-1；RES-23 的接受形态与失效条件收紧（BD:60–62） | 未放宽 |
| Codex / `@codex review` 范围 | DA:34、DA:82：PR 打开**之后**每次推送一条正文恰为 `@codex review` 的评论（Rev 1 是“after each push”），无响应时可再请求 1 次；建议只在 DS 中处置，不回复；不含其他评论、回复、review、resolve、label 或关闭 PR | 未超出 G-5。评论总数上限是每个 head 至多 2 条，比 Rev 1 多出的那一条是 Human 在 G-5 中确认的；PR 打开前不发评论，又比 Rev 1 收窄 |

---

## 5. 新 findings

| ID | 严重度 | 证据 | 内容 | 建议 |
|---|---|---|---|---|
| R5Rb2-01 | Minor | PH:70（“**只限** `record_envelope_text` 调用处传入 Profile 上限，以及每个工具一处……调用”）；PH:244；DA:82；KC:1119（`kw_record_path` 无 ctx）、KPC:96（`record_files`）、KPC:628（`auth_lifecycle_change(before, after)`，无 ctx，也无 project_root）、KC:523 / :580 | 有 3 个调用处位于模块级函数中，拿不到上限。要传入上限，必须给这些函数加参数并改它们的调用方。PH:70、PH:244 与 DA:82 的字面不允许这些改动。按字面执行，§7.4 第 2 项会判越界而停止；为了绕开限制，执行方又可能改用模块级全局状态之类更差的做法。这与 R5Ra-01 属同一类问题（实现即越界），只是规模小 | 在 Rev 3 中把限定改为：“为传递上限，可以给所在函数（KC `load_at_commit`、`check_snapshot`、`kw_record_path`；KPC `record_files`、`mode_fast_path`、`check_assignment`、`auth_lifecycle_change`；KLC `find_record_file`）增加可选关键字参数 `limits=None`（`None` → `DEFAULT_LIMITS`），并在其调用处传入；除此之外不改动”。DA:82 同步修改，§7.4 第 2 项按此核对 |
| R5Rb2-02 | Minor | KC:519、KC:549、KPC:170 `load_records_checked(...)` 不传 `limits`；对照 KLC:131 传了 `limits=self.limits()`；KW:1881 | S1 之后，同一个工具（KC、KPC）读取记录时有两条路径：`load_records_checked` 用默认上限，`record_envelope_text` 用 Profile 上限。只要 Profile 的上限不是默认值，就会出现某条记录在 `ctx.records` 中存在，按 record_id 找文件（KC:1129、KPC:110）或做 diff（KPC:539、:637）时却读不出 envelope 的情况，反过来也一样。S1 之前两条路径都用默认值，是一致的；这个分歧是由 S1 引入的。A-2 (7) 的字面只要求 `record_envelope_text`，但它的目的是让工具服从 Profile 上限 | 二选一：(a) 把 KC:519、:549 与 KPC:170 并入同一限定（传入同一个上限对象），DA:82 同步修改；(b) 列为已知限制，加入第 3.3 节，并写进 History，A-4 (ii) 的 review 按此判断。推荐 (a)：改动只有 3 行，与 KLC 的做法一致 |
| R5Rb2-03 | Minor | PH:99（`profile_limits(project_root)`）；KPC:67–75、:166 与 KLC:72–82 支持 `--profile`；KC 没有 `--profile`（KC:1145–1163） | 共享函数只接受 `project_root`，所以总是读默认路径 `.kos/project.json`。KPC 与 KLC 在使用 `--profile <路径>` 时会出现分歧：`docs_only_paths` 与 `profile_checks` 用的是 `--profile` 指定的文件，上限却来自默认路径。另外，Profile 文件存在但不可读或格式不合时，函数怎么处理没有写：是 fail-closed，还是静默回落默认值？ | 把函数定为对已加载的 Profile 求值，例如 `profile_limits(profile: Mapping \| None)`，取法同 KLC:163–166。KPC 与 KLC 传入 `ctx.profile`；KC 用 KPC:68 的默认路径读取一次。Profile 存在但不可读时，出 `observation_input_invalid` 并 fail-closed，不得静默回落。V-ARC-10 补上 `--profile` 用例与不可读用例 |
| R5Rb2-04 | Minor | [APR]:23 第 13 项（“c3 `--assignment-diff` 与 c3 的 check（AS:2945）”）；AS:2945（“提交后在本提交上复跑，日志 `tests-c3-<v>.log`”；“结果与本提交的 check 由合并后的下一次记录事件补记（box `c3/`）”）；PH:145–160；box `s10-work/get/cr-117f9f487934cfecf98c9cab1bfedd4c0b2f37d9.json`（13528 B，`93a791e101ad8cde969c6c69f972cfd64c6d5ad5a3ba32100b8fcbed2966a8d8`）；`tests-c3post-3.10/3.12/3.13.log`（65909 / 82495 / 82494 B，`b8ca3907…fa72` / `3530f2c9…f5be` / `c82cdf10…c48d`）；`c3/assignment-diff-c3.txt` 中的 `"head": "HEAD"` | G-8 的清单漏了 [APR] 第 13 项中的“c3 的 check”，以及 AS:2945 许诺的提交后复跑日志（box 上的实际文件名与 AS 所写不同）。`assignment-diff-c3.txt` 中 `head` 只是符号名 `HEAD`，原文本身不能证明运行时的 head 是 `117f9f4`。`post/` 下两个 0 字节的 `.err` 没有说明。这几项都不影响 envelope 大小，也都在 DA:82 的 S10-postmerge 路径范围内 | PH 第 3.7 节加入 `get/cr-117f9f48….json`（原字节）。3 份 `tests-c3post-<v>.log` 加入原字节，或者只记 sha256 与摘要，并在 History 中写明它们就是 AS:2945 所说的 `tests-c3-<v>.log`。History 写明 `assignment-diff-c3.txt` 运行时（16:02:23）的 HEAD 为 `117f9f4`（提交 16:01），并说明依据。两个空 `.err` 要么落库，要么注明“stderr 为空”。CM:45 同步修改 |
| R5Rb2-05 | Minor | PH:201（“[RAD] G-1..G-13 → 见 change map”）；PH:68（c1 落库清单：human-seen 6 份 R5 文本加 [APR]、[ARD]、[R2AR]、S10 处置、[RAD]；AR / QR 各 2 份）；PH:219（E2 依赖“两条 lane 对 Rev 2 的增量复核”）；DA:9 | 获批的 phase doc 把 G 项映射指向 CM，但 CM 既不在 c1 落库清单中，也不在任何 sha 绑定中，落库后这个指针会悬空。E2 与 [RAD] 第 2 节“25 个 fix 在增量复核确认后关闭”所依赖的两份 Rev 2 增量复核报告，同样不在落库清单中，DS“§6 追加 19”的关闭依据因此不可复核（HD2-7） | c1 落库清单加入 CM（原字节）与两份 Rev 2 增量复核报告（`docs/reviews/`）。DA 第 1 节的表加一行 CM 的 sha256（CM 位于 DA 上游，不会成环）。DS“§6 追加 19”的关闭记录引用这两份报告的 sha256 |
| R5Rb2-06 | Minor | PH:138（S-REC `paths` 为整个目录）；PH:161（目录内容含“测试日志摘要”）；DA:26；DA:82（“byte-identical machine outputs”）；KW:1880、:1896（扫描所有 `*.md` 中的 envelope）；`templates/.kos/project.json` 的 `record_roots` 含 `docs/evidence`；PH:60（M-REC 的条件不含 lane review） | R5 evidence 目录只按前缀限定，不限文件类型。M-REC 不经 lane review 就合并，在这里写入的 `.md` 一旦带 envelope，就成为新的记录，可能被读成 Decision 或 AUTH。PH:161 的“摘要”与 DA:82 的“byte-identical”互相矛盾 | 二选一：(a) 写明该目录只放非 `.md` 的机器输出（`.json`、`.txt`、`.log`、`.tsv`）；(b) 在 §7.4 加一项：`docs/evidence/KOS-WORKSPACE-001-R5/` 与 `…-R2-S10-postmerge/` 下没有 ```` ```kos-record ```` 围栏（`rg` 无命中）。把“测试日志摘要”改为原字节日志，或者把摘要写进 History，不放进该目录 |
| R5Rb2-07 | Note | PH:56（“PR 打开时的自动 review 即为 c1 / c2 的请求”）；PH:69（c2 在“开 PR 后”写入 `pr_ref.number`）；DA:34；PH:57（“或者请求评论自身上的 👍”） | (1) c2 必然在 PR 打开之后才推送，所以 c2 这次推送要不要发 `@codex review`，PH:56 前后两句冲突。(2) “请求评论上的 👍”这条判据没有绑定 head：如果请求之后又有推送，这个 👍 不能证明最终 head 已被 review | (1) 改为“自动 review 覆盖 PR 打开时的 head；此后每次推送（含 c2）各发一条”，或者明确写 c2 不另发；(2) 👍 判据加一个条件：请求的 `created_at` 晚于该 head 的推送，且从请求到 merge 之间没有新的推送 |
| R5Rb2-08 | Note | PH:180–182；BD:60；KW:1696–1704（实际键为 `merged`、`observed_head_sha`、`observed_merge_commit`、`pull_status`；诊断路径为 `row_path + ".pr_ref.merge_authorization_ref"`） | 被接受的形态用了口语化的“head / merge”和 7 位前缀，与工具实际输出的键名不同，不能逐字机械比对 | 写成工具的实际键名与完整 40 位 sha，并加上 `pull_status` 为 200。诊断路径按工具实际输出的 `row_path` 写出 |
| R5Rb2-09 | Note | PH:137；PH:53；PH:141；PH:244；KPC:542–549 | `extensions.kos.planning` 在整个 S1 中按 extension 整体放行（见第 3.3 节），工具无法强制“只追加 `phase_docs` 与 `authorization_history`、其他键不变、只在 c1”，而 §7.4 第 2 项没有写出这一核对 | §7.4 第 2 项补一句：“`kos.planning` 在 base 与 c1 之间，只有 `phase_docs`、`authorization_history` 两个数组尾部追加，其他键逐字不变；c1..head 之间零差异”，并把 JSON diff 原文落入 R5 evidence |

计数：Blocker 0，Major 0，Minor 6（R5Rb2-01..06），Note 3（R5Rb2-07..09）。

---

## 6. Non-claims

- 审阅者为 `KOS Architecture Reviewer`（agent id `fcb4dac4-3537-48b6-9d1b-1659f0fe9f9e`），独立于执行线（iOS开发大师 / Executor），受 DoubleShy0N 指派为 Architecture reviewer。如实披露：与执行线共享同一台主机（box）与同一 gh 账号 `shchnk1103`。本报告不自行认定独立性，是否满足 required-independent 由 Human 最终判定。
- Human 的独立性判断见 [RAD] G-13（20:29），本报告只引用这一记录。
- 未参阅、未引用、也未依赖 Quality lane 的任何输出（R-a 的 QR 与本轮的 Rev 2 复核都没有打开）。[RAD] 中转述的 Q-xx 内容只用于理解处置项的范围，没有拿来复核。
- Human 的聊天原话（20:29 等）本 lane 无法读取。DA:9 的引文只与 [RAD]:3 的确认格式做了对照（DA:9 没有反引号，这与聊天原文是否一致，本 lane 无法判断）。
- 本报告不接受、不修改、不取代任何 Decision，不签发或消费任何 AUTH，不授权开分支、推送、PR、`@codex review` 评论、删除或 merge，也不解除任何禁令。代码层面的判断以 `717d06e` 为准，不预测 S1 的实现。
- 未在 GitHub 上写任何内容，只用了 `gh api` GET。`/workspace/kw001`（含 `kos-agent-kit`）下没有任何文件被修改。

---

## 7. 授权状态

- **已授权：** 本报告范围内的只读增量复核（DoubleShy0N 2026-10-08 20:36 +08:00 指派；只用 `gh api` GET、`717d06e` 解包副本与 box 只读核对）。
- **待授权：**
  - Human 对 R5Rb2-01..09 的 M-03 处置。建议 R5Rb2-01、02 在 Rev 3 中修正 PH 第 3.2 节、§7.4 第 2 项与 DA:82 的 scope 字面（或由 Human 逐字裁定接受并记录已知限制），R5Rb2-03..06 一并修正；
  - 之后，Human 按 HD2-7 引用最终批准文本的 sha256 逐字确认，才可以开 R5-S1。AUTH-R5 与 BDA-R5 的签发、按替代判据删除 RES-23、`@codex review` 评论和各次 merge，都只能在该确认之后进行；
  - 两项禁令继续有效；RES-23 保持 `live`；R2A 保持 `active`，在 S1 c1 之前不使用。
- **Blocker：** 无。
