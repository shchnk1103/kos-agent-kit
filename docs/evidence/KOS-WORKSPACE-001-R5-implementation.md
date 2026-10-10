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
