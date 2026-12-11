# 清理授权范围不一致：复现记录

以下为修复前在提交 `f51ffd5` 上得到的临时夹具探针结果。删除函数由探针替换为只记录调用的函数；没有物理删除资源。临时目录和提交仅在当次夹具中存在。

调用 `kos_cleanup.execute(argv, probes=P())`，其中 `P.remove_checked(path, identity, is_dir)` 只把 `path` 加入列表。准确参数：

```text
KOS-T-1 --task-root /Users/doubleshy0n/.config/alma/scratch/kos-scope-repro-4v6an8p0/task --records-root docs/assignments --records-root docs/authorizations --records-root docs/product-decisions --project-root /Users/doubleshy0n/.config/alma/scratch/kos-scope-repro-4v6an8p0/repo --git-dir /Users/doubleshy0n/.config/alma/scratch/kos-scope-repro-4v6an8p0/repo --host kos-test-host --apply --auth AUTH-T-CLEAN --snapshot-commit 5f2431b52400dc51aa32d8d767d0e60219cc6040 --triggered-by test-operator --run-id run-1 --trigger assignment_close --trigger pr_merge
```

夹具 Assignment 的唯一资源行是 `RES-B`，路径为上述 task 根下 `resource-B`。有效授权 `AUTH-T-CLEAN` 的 action 为 `cleanup_task_resources`，target 为 `KOS-T-1`，状态 active、消费状态 unconsumed；scope 为 `KOS-T-1 resource ledger rows RES-A only`。其资源台账扩展则列出 `res_ids: [RES-B]`、hosts `kos-test-host` 和 `github.com`，快照 SHA-256 `9b7af14a5e317204834ebd769dca49e2a5b9273231b80e4040ed4adc556aaf0b`，未来行限制为 derived_data 或 cache、ephemeral、上述 task 根、最多 3 行和 1048576 字节；快照绑定使用同一摘要。

夹具构造方式：复制原第一条资源行，将 `res_id` 改为 `RES-B`、`locator` 改为临时 task 根下 `resource-B`，并令台账只包含该行；将授权 scope 改为上述 `RES-A only`，扩展 `res_ids` 改为 `[RES-B]`。夹具生成器重新计算快照摘要，调用 `Env.argv()` 构造上述参数，再通过 `execute` 注入探针。

授权其他字段：issuer_role 为 `Human Product Owner T acting as Product Lead`，decision_source 为 `PD-T-1`，issued_at 为 `2026-10-01T07:00:00+08:00`，expires_at 为 `2099-12-31T23:59:59+08:00`，supersedes_ref 为 null。exclusions 为 `dirty_worktree`, `ignored_files_in_worktree`, `unmerged_or_unarchived_branch`, `remote_branch_delete`, `path_not_in_ledger`, `row_outside_snapshot_or_bounds`, `evidence_hold_original`, `keep_row`, `other_task`, `symlink_or_root_escape`, `virtual_or_foreign_mount`, `recent_write_24h`, `open_files`, `erase_or_delete_base_device`, `operate_non_leased_resource`, `force_flags`, `merge`, `release`, `tag`。扩展 version 为 `1.0`。

探针输出：退出码 0；`RES-B` 的 action 为 `delete`、result 为 `released`、token 为 null、coverage 为 `snapshot`；唯一诊断类别为 `KOS3518 orphan_reported`。探针截获一次对 `/Users/doubleshy0n/.config/alma/scratch/kos-scope-repro-4v6an8p0/task/resource-B` 的删除调用，检查显示该目录仍然存在。该结果证明进入了未获 scope 覆盖的删除调用，并不证明实际发生了删除。
