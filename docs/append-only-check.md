# 测试与名单的变更检查

B14 的合同约束针对特定修复批次，不是所有未来任务的普遍授权。本检查额外对仓库中的 `tests/**/*.py`、`tests/**/*.sh`、`tests/fixtures/kos_plan_*_allowlist.json`、`tests/fixtures/kos_cleanup_*.json`、`tests/fixtures/kos_ledger_*.json`、`tests/fixtures/kos_lease_*.json`、`tests/fixtures/kos_workspace_cases.json` 和 `tests/fixtures/kos_plan_world.json` 建立保守的变更提示；不改变原合同、Assignment 或人工审查的权威性。新增测试也自动纳入后续比较。初始基线是 `06d9545`，不检查它之前的历史。四份现有名单为 `kos_plan_r2_allowlist.json`、`kos_plan_r5_allowlist.json`、`kos_plan_w1_allowlist.json`、`kos_plan_wdoc_allowlist.json`。

历史 FIX-1 的范围包括 `tests/test_kos_cleanup.py`、`tests/test_kos_ledger_check.py`、`tests/test_kos_lease.py`、`tests/test_kos_plan_check.py`、cleanup/ledger/lease fixture 以及 R2 allowlist；FIX-2 另涉及 workspace schema、portable ops 等测试和对应 fixture。具体路径及例外以 R2 allowlist 的 FIX-1、FIX-2 `path_notes` 为准，不能把它们当成永久授权。FIX-1 对 R2 名单限制的是新增一个结构化 step 条目，而不是一行物理文本。

原有 `kos-plan-check --assignment-diff` 能按选定 Assignment 的 allowlist 保护显式列出的文件和 History 章节；例如 S4 的 ledger 测试和 S8 的 portable ops 测试在相应步骤有字节前缀检查。但 FIX-1/FIX-2 写在 `path_notes` 的测试插入、fixture 追加和 R2 allowlist 条目数量约束没有对应机器检查。这些要求此前依靠名单注释、合同和人工复核，不存在对应的机器检查。本工具是独立检查，不替代原有检查。

| 差异 | 结果 | 边界 |
| --- | --- | --- |
| 删除或改写测试函数定义、断言 | BLOCK | 根据行文本匹配，不能证明语义等价 |
| 删除或改写名单行 | BLOCK | 相同内容只调整结尾逗号视为格式变化 |
| 测试文件只有删除、没有新增的非空代码行 | BLOCK | 按文件统计，不是语义分析 |
| 测试其他代码行改写、注释删除 | REPORT | 需要人工判断；列表案例改写也可能落入此类 |
| 纯追加、移动完全相同的行 | PASS | 按文件内行数匹配，不验证顺序 |
| 带匹配标记的删除 | AUTHORIZED | 标记本身不证明审批身份，仍需按项目流程审核 |

本工具只比较 Git 两棵提交树的 diff，不运行测试，也不覆盖工作区中未提交的内容。多行表达式、动态生成测试、修改测试辅助函数、跳过测试、间接削弱和语义等价性无法完整判断；REPORT 不阻塞，必须人工审阅。检查器及其规则本身也须经正常代码审查，不能作为防恶意修改的安全边界。

本地运行：`python3 scripts/kos_append_only.py --base origin/main --head HEAD`。默认 base 是初始基线，默认 head 是 HEAD；先提交待检查内容。CI 在 PR 上比较目标分支对应的 base SHA，在 main push 上比较 push 前的 SHA；基线不可读取时返回 2，不默默放行。退出 0 为无阻塞（可能有 REPORT），1 为 BLOCK，2 为 Git 读取失败。

确需删除时，先按项目现有流程获得相应授权，在同一个 diff 新增一行文本（可放入专门的审查说明文件）：

```
append-only-authorize: tests/test_example.py <被删除行的sha256> 具体理由和审批依据
```

摘要由检查器输出，也可对原始行的 UTF-8 字节计算，包含原有缩进、不包含换行符。每条标记只授权指定文件中一处内容相同的删除；路径可以包含空格，理由不得为空。标记必须是本次 diff 新增行，已有标记不会自动授权未来变更。审查者应核对理由和实际审批，标记不是自动授权。

即使 Git 属性将受保护文件标为二进制，检查器也按文本读取差异；遇到无法解码或包含 NUL 的受保护差异时返回错误，不能视为通过。
