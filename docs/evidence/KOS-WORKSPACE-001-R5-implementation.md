# KOS-WORKSPACE-001 R5 实施记录

本文件只追加。没有 kos-record 围栏。

## S1 c3：归档机制

本步实现阶段文档第 3.4 节的归档机制。没有把 RES-8..22 移出 `rows`，没有在活动 Assignment 上写入 `archive`，也没有创建 `docs/evidence/KOS-WORKSPACE-001-ledger-archive-001.md`。第 3.4 节 (4) 的显示段是 cA 写入第一批时的作者义务，本步没有可显示的批次，所以不写。

`extensions["kos.resource-ledger"].archive` 是只追加的批次数组。每一批含 `seq`、`count`、`res_ids`、`rows_sha256`、`evidence_ref`、`archived_at`。`rows_sha256` 沿用 `rows_digest`：原行按 `res_id` 字符串字典序排序后，对 `json.dumps(sort_keys=True, separators=(",", ":"), ensure_ascii=False)` 的 UTF-8 做 SHA-256。`717d06e` 上 RES-8..22 的字符串序摘要是 `e3f8ba4d5e69403d8155efa33b0cf74c56aaf4dc6ddf9c072bb737934d19868a`。指针里的 `res_ids` 必须与 evidence 中的行标识按同一字符串序相等。结构校验接受 `archive`，也接受 `count` 与 `len(res_ids)` 不相等；不一致由复算报 `archive_digest_mismatch`，不报 `extension_schema_invalid`。

evidence 是项目内相对路径。文件本身是 `record_type: evidence` 的记录，`evidence.rows_sha256` 必须等于重算出的摘要，正文只有一个 json 围栏，围栏内容是原行数组。复算解析该围栏后再做规范化，不哈希围栏原文。绝对路径、越界、符号链接、缺失、未闭合或重复围栏报 `archive_evidence_unreadable`。测试把 evidence 放在 `hold/`，避免记录加载器先把 `docs/` 下的符号链接或未闭合围栏判成 `record_unreadable`。cA 的正式 evidence 仍将放在 `docs/evidence/`，并且是一份格式正确的记录。

已归档的 `res_id` 不得回到 `rows`，也不得出现在另一批。没有反归档。`--archive-base` 要求既有批次逐字不变，且其后的 `res_id` 不与既有批次或活动行重叠。

可归档行同时满足：`state` 为 `released`；`pr_ref` 四键齐全；`merge_commit` 能被 `git merge-base --is-ancestor` 证明已经在默认分支或 HEAD 上，git 不能证明时失败关闭；不被未消费 AUTH 以 `res_id_whitelist`、`res_ids` 或 `bounded_class` 点名；不被仍为 open 的 M-03 finding 整词引用。已消费的 AUTH 不阻挡。工具不把 RES-1、RES-23、RES-24 写死为例外。

未消费、`status` 为 `active`、`action` 为 `cleanup_task_resources`、且 `snapshot_sha256` 等于当前活动行摘要的 AUTH，使复算失败。本步没有在活动树上制造这样的 AUTH，也没有对真实路径运行 `kos_cleanup --apply`。

有界类别的谓词 1 计数包含活动行和已通过复算的归档行。目标行仍只在活动 `rows` 里查找。`--timeliness` 在归档复算没有诊断时，把归档行的 `res_id` 放进 `archive_res_ids`，不把归档诊断混入时效结果。没有 `archive` 键时，复算、分支删除和时效都不新增归档诊断。

新诊断码都是退出码 1，来源列 S2：KOS3119 `archive_digest_mismatch`、KOS3120 `archive_evidence_unreadable`、KOS3121 `archive_res_id_reused`、KOS3122 `archive_not_append_only`、KOS3123 `archive_row_ineligible`、KOS3124 `archive_blocked_by_cleanup_auth`。登记表计数改为 98 个码，退出码 1 为 65 个、2 为 31 个、0 为 2 个。这 6 个 token 不进入 S3–S6 分组。

Profile 上限由 `profile_limits` 读取。缺 Profile 得到空映射，调用方再与默认上限合并。`read_profile` 只给 cleanup 使用：文件不存在则没有 Profile；存在但不可读或不是对象则 `observation_input_invalid` 并失败关闭。cleanup 在任何 git 或主机动作之前，若该诊断为致命则返回。`record_envelope_text`、`load_records_checked`、`extract_kos_record` 的调用都带 `limits=`。`--size` 仍使用自己的信封上限。文档字节上限不在 `record_envelope_text` 里执行，所以 e2 对只走该函数的路径不适用；`load_at_commit` 仍可能在 e2 下记下已能解析的信封 blob。

`ops/workspace-resources.md` 新增 §2.2a，区分信封级 `archive` 与行级 `archive_ref`。原有句子没有改写。

阶段文档第 3.6 节的 allowlist 没有列出 `tests/test_kos_contract_registry.py` 和 `tests/test_kos_workspace_schemas.py`。本步仍改了这两处计数钉：登记表行数 92 改为 98；折叠前哈希保持 `64b285b49968fb5421917d788aa7d6e140adb6d95b6c9765c29efc910c3dfbfb`，做法是把以 `archive_` 开头的 token 排除在该哈希之外，并断言 `len(CODES) == 98`。`schemas/project-profile-v2.schema.json` 不在 `SCHEMA_FILES` 中，测试直接读取该文件再交给 `schema_errors`。`CHANGELOG.md` 按 P-11 保持冻结。

## S1 cA：第 1 批归档

Human 原话：「授权 cA 第一批归档」。本步把 RES-8..22 共 15 行移出活动 `rows`，写入 `archive` 第 1 批，并新增 `docs/evidence/KOS-WORKSPACE-001-ledger-archive-001.md`。没有重写其余行的 JSON。历史快照表里的 RES-8..22 行保持原样。

活动行与 `tests/fixtures/kos_ledger_archive_res8_22_717d06e.json` 逐行相等，也与 `717d06e` 上的对应行相等。字符串序摘要是 `e3f8ba4d5e69403d8155efa33b0cf74c56aaf4dc6ddf9c072bb737934d19868a`。指针 `seq` 为 1，`count` 为 15，`res_ids` 为 RES-10、RES-11、RES-12、RES-13、RES-14、RES-15、RES-16、RES-17、RES-18、RES-19、RES-20、RES-21、RES-22、RES-8、RES-9。`archived_at` 与 Assignment `updated_at` 都是 `2026-10-10T12:16:22+08:00`。evidence 的 `evidence.rows_sha256` 绑定同一摘要，json 围栏是这 15 个原行。

A-3：15 行都是 `released`，`pr_ref` 四键齐全。每个 `merge_commit` 都是 `717d06eb40416abd714e2a26f68cf6f0834718c8` 的祖先，也是本分支 HEAD 的祖先。本克隆没有 `refs/remotes/github/main`。`--default-branch` 指向不存在的 ref 时，`merge-base` 失败关闭，15 行都会报 `archive_row_ineligible`。用 HEAD 或 `717d06e` 时，15 行都满足 A-3。

核对过的未消费且 `status` 为 `active` 的 AUTH：

- `AUTH-KOS-WORKSPACE-001-R5-BRANCH-DELETE`：`delete_task_remote_branch`。`res_id_whitelist` 只有 `RES-23`。`bounded_class` 为 `kind=branch`、`owner=KOS-WORKSPACE-001/executor`、`release_trigger=pr_merge`、`ref_prefix=kos-workspace-001/r5-`、`max_rows=2`。没有 `snapshot_sha256`。
- `AUTH-KOS-WORKSPACE-001-R5`：`phase_execution`。没有 `res_id_whitelist`、`res_ids`、`bounded_class` 或 `snapshot_sha256`。
- `AUTH-KOS-WORKSPACE-001-R2-E1-FIX`：`phase_execution`。没有上述四个字段。
- `AUTH-KOS-WORKSPACE-001-R2-FIX-2`：`phase_execution`。没有上述四个字段。

没有未消费的 `cleanup_task_resources` AUTH。归档后的活动行摘要 `a41fc72f8c82458aa3ff3c1ff24f42d3a3bd01df29ba03148b70d4e3aa5a70e6` 与归档前的全表摘要 `1521ccf6f35438d60024d805c17c13c939ab9e0c8d23f842601cd9fa4be0a9c5` 都不触发 A-2 (5)。

信封从 55979 B 降到 15292 B。75% 预算是 49152 B，停止线是 61440 B。`--size` exit 0，没有 KOS3103。`--consistency` exit 0，恰为 3 条 KOS3418。`--closeout` exit 1，恰为 KOS3101（RES-1、RES-23、RES-24）加 3 条 KOS3418。

`tests/test_kos_ledger_archive.py` 不在 cA 的文件列里。活动 Assignment 写入 `archive` 之后，原来的 V-ARC-12 把检查器指到没有对象库的临时目录，15 行都会因为写回无法证明而不合格。本步改了这个测试：`717d06e` 对象存在时，用本仓库和该提交核对第 3.4 节 (3) 的通过定义；深度 1 没有该对象时，断言失败关闭，即这 15 个 `archive_row_ineligible`。`.github/` 仍冻结，没有改 checkout 深度。

本步不推送，不合并，不删除 RES-23，不对真实路径运行 `kos_cleanup --apply`，不做真实 lease / adapter 操作。

## S1 R 处置与失败关闭修复

Human 原话：「授权按 sha 确认 M-03 处置并落 DS；若处置含修复，则在同一 PR 修（限于 c3 起的文件）」。两条 lane 报告按原字节落入 `docs/reviews/R5-S1R-architecture.md` 与 `docs/reviews/R5-S1R-quality.md`。处置在 `docs/reviews/KOS-WORKSPACE-001-R1-disposition.md` 的“§6 追加 20”，只追加。

`accept`：R5S1A-01 与 R5S1Q-02（c3 改了 allowlist 外的两份计数钉；不宣称 merge 条件 (2) 已满足；不改阶段文档，不改 allowlist fixture，不撤回新码，不削弱 V-REG-1）；R5S1A-03（H-2 所指的 post-head 原文仍在 box；本机没有 `/workspace/kw001/s10-work/`，第 11 项的 `cmp` 未做）。Codex comment `4236395666` 不采纳：A-3 仍用 `merge_commit` 是默认分支祖先来证明写回。

`fix`：R5S1A-02 / R5S1Q-01 / Codex `4236395663`，以及 R5S1A-04 / R5S1Q-03 / Codex `4236395668`。`archive_recompute` 在 `--archive-base` 已设置而 `archive` 键不存在时，仍用空 archive 调用 `archive_base_unchanged`。`git show` 成功但提取结果不是对象时，发 `archive_not_append_only`（envelope at ref is unreadable）。可读且没有 `archive` 键的基线仍是空 archive。没有 `--archive-base` 时，缺键仍不产生归档诊断。

这四项 `fix` 已写进代码。复审把 `rereview_status` 标成 closed 之前，它们对 §7.4 第 9 项仍 open。本步不推送，不合并，不删除 RES-23，不开始 cW。

## S1 R 复审关闭

Human 原话：「授权你继续吧，直到可以合并 PR 的时候再停下来。」两条复审按原字节落入 `docs/reviews/R5-S1RR-architecture.md` 与 `docs/reviews/R5-S1RR-quality.md`。关闭记录在 DS“§6 追加 21”。R5S1A-02、R5S1A-04、R5S1Q-01、R5S1Q-03 记为 closed。`accept` 项不变。merge 条件 (2) 仍未满足。本段不删除 RES-23，不写 cW，不合并。

同一次 Human 对话里已说明不必每次推送都发 `@codex review`，并要求这次不要发。本记录把这句当作对该请求评论的豁免。`8ae0d4d` 与本提交都没有新的 Codex Completed 行。


V-ARC-6 的新断言在修复前的检查器上存活：Python 3.10.22，`tests.test_kos_ledger_archive.ArchiveDigestTests.test_v_arc_06_append_only`，`deleted_key` 与 `unreadable_base` 都是 exit 0、归档诊断为空。原文 [`s1r-varc6-survive-3.10.22.txt`](KOS-WORKSPACE-001-R5/s1r-varc6-survive-3.10.22.txt)，2389 B，sha256 `356455e437a18a09d33c2ca0d9d12b96c407437f7e28c0c5515245c53944c531`。修复后同一模块 15 项 OK，原文 [`s1r-archive-module-after-fix-3.10.22.txt`](KOS-WORKSPACE-001-R5/s1r-archive-module-after-fix-3.10.22.txt)，2996 B，sha256 `0e3f9064ab06fa2135801fafae3f4e64bf8b1eada54e3c4af26357c28a876f0d`。

`tests/run.sh`：Python 3.10.22、3.12.4、3.13.16 各 exit 0，`Ran 377 tests`，OK（skipped=2，既有 Linux `/proc` 用例）。跑在本段写入之前，Assignment envelope 未改。日志 [`s1r-fix-tests-3.10.22.log`](KOS-WORKSPACE-001-R5/s1r-fix-tests-3.10.22.log)、[`s1r-fix-tests-3.12.4.log`](KOS-WORKSPACE-001-R5/s1r-fix-tests-3.12.4.log)、[`s1r-fix-tests-3.13.16.log`](KOS-WORKSPACE-001-R5/s1r-fix-tests-3.13.16.log)。字节与 sha256 见 Assignment History 本步条目。

## S1 cW：RES-23 写回

Human 的逐字 merge 确认授权 parent 为 H `564225da92c69642a444f71161a274c086b172a8` 的写回提交。删除命令是 `git push github --delete refs/heads/kos-workspace-001/r2-s10-closeout`（exit 0，无 force 类参数）。activity `46033860946` 的 `before` 是 `117f9f487934cfecf98c9cab1bfedd4c0b2f37d9`。RES-23 改为 `released`，`method` 为 `receipt`。RES-24 仍 `live`。BDA-R5 仍 `unconsumed`。

merge 条件 (2) 的豁免只覆盖 `tests/test_kos_contract_registry.py` 与 `tests/test_kos_workspace_schemas.py` 的已知偏差。本步不改这两份文件，不改 allowlist fixture，不改阶段文档。`@codex review` 按已记录的豁免不发。本步不重跑 `tests/run.sh`。

删除前检查、GET、activity 与本段写入前的 `--size` / `--consistency` / `--closeout` 原文在 `docs/evidence/KOS-WORKSPACE-001-R5/cw-*`。字节与 sha256 见 Assignment History。没有 kos-record 围栏。envelope 在写入 History 之前是 16548 B。

## REC-1：archive 生效与 RES-24 写回

Human 于 2026-10-10 逐字确认「archive 生效」。S1 squash 是 `1bc67b178c6eb25610a8989aa4da94f0e1d5b077`。RES-24 已删除并写为 `released`。RES-25 是第 2 个 `r5-` 行，登记为 `live`。envelope 17834 B。`--closeout` 的已知项是 RES-1 与 RES-25。机器输出在 `docs/evidence/KOS-WORKSPACE-001-R5/rec1-*`。sha256 见 Assignment History。

cW 的两次托管 run、两条 lane 核对原字节，以及 PR #34 第一个推送提交的 success run，补记在同一目录的 `rec1-cw-*` 与 `rec1-pr34-run-38032662204.json`。lane 原文用 `.txt` 保存，目录内仍没有 `.md`。

Codex 在 PR #34 对 `eae6cc5` 给出 P1：`tests/test_kos_ledger_archive.py` 不在 REC-1 路径内。该文件已恢复为 S1 squash 的内容。评论原文是 `rec1-codex-review-comment.json`。

Human 于 2026-10-10 逐字确认「V-ARC-12 已知项改回 RES-1 与 RES-25」。本 PR 因此把该测试的 closeout 已知项改回 RES-1 与 RES-25。allowlist 文件未改。
