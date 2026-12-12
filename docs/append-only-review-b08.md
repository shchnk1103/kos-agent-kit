# B08 append-only 审查说明

本 PR（feat/b08-profile-base-devices）为 Project Profile 新增顶层可选节 `base_devices`，
并为「该节存在但内容不可解析」新增诊断码 KOS3213 `profile_base_devices_invalid`，
码表总数由 103 变为 104，退出码 `2` 由 33 变为 34，S6 视图由 9 个码变为 10 个。以下既有测试断言
因此被改写为包含新码的新值；这是计数守卫随码表增长的同步更新，不是覆盖削弱——旧断言守护的
每个原值都在新断言中保持或被包含，且新断言额外覆盖 KOS3213。逐条改写与新值：

| 文件 | 旧断言 | 新断言 | 说明 |
| --- | --- | --- | --- |
| tests/test_kos_contract_registry.py | `len(registry), 103` | `104` | 码表新增 KOS3213 |
| tests/test_kos_contract_registry.py | `tally, {1: 66, 2: 33, 0: 4}` | `{1: 66, 2: 34, 0: 4}` | KOS3213 退出 2 |
| tests/test_kos_contract_registry.py | `计数：103 个码…2\` 33 个…` | `104 … 34 …` | registry 计数行同步 |
| tests/test_kos_lease.py | `range(4, 13)` | `range(4, 14)` | ToolGuardTests S6 码集含 KOS3213 |
| tests/test_kos_workspace_schemas.py | `len(kw.CODES), 103` | `104` | 码表总数 |
| tests/test_kos_workspace_schemas.py | `len(views), 8 + 10 + 6 + 9` | `… + 10` | S6 视图码数 |

以下三处为脚本报出的 REPORT（不影响退出码，只作记录，未申请授权）：

| 文件 | 内容 | 说明 |
| --- | --- | --- |
| tests/test_kos_contract_registry.py | `range(3204, 3213)` | S6 覆盖区间随新码后移一位，旧覆盖全部保留 |
| tests/test_kos_workspace_schemas.py | 固定哈希排除注释与排除表 | 排除表新增 `profile_base_devices_invalid`，保持既有哈希钉住 |
| tests/test_kos_workspace_schemas.py | `"lease_time_abnormal"))` | B10 遗留的排除项文本，随排除表新增一并保留 |

新增测试（`ProfileBaseDevicesTests` 等 5 个用例）随本 PR 一并加入，覆盖远超被改写断言失去的守护面：
有效节→admit bases、空节→显式声明无 base、缺节→回退 per-call 且 provenance 记未贡献、
坏节→专用码拒绝、Profile 与 per-call 合并取并集。
以上改写为 B08 任务（维护者派发）直接要求的结果；本文件即为审查依据。
append-only-authorize: tests/test_kos_contract_registry.py 68dbd40d8844143169547af9328451e9e6f05a35742051e6e50bf455693fe00e B08 adds KOS3213 to the code table; count guards updated to the new totals per docs/append-only-review-b08.md (assertions strengthened, not weakened)
append-only-authorize: tests/test_kos_contract_registry.py 777a93ce8f2c223a7d4698dc0fe6552cff2855afd965e48e61abd79f39a4e29b B08 adds KOS3213 to the code table; count guards updated to the new totals per docs/append-only-review-b08.md (assertions strengthened, not weakened)
append-only-authorize: tests/test_kos_contract_registry.py 311927adae848fcc97218d4df9bbfabe5da0e06bda634ea65fefb804fa189663 B08 adds KOS3213 to the code table; count guards updated to the new totals per docs/append-only-review-b08.md (assertions strengthened, not weakened)
append-only-authorize: tests/test_kos_lease.py 1ef273c0d2aaf09a78081d6592901a35eda7e93c42ca32c3523f92fc9f318077 B08 adds KOS3213 to the code table; count guards updated to the new totals per docs/append-only-review-b08.md (assertions strengthened, not weakened)
append-only-authorize: tests/test_kos_workspace_schemas.py 5eff6cf2050a4c0219a3e6bde94da0b3c8bc2d0806ec0db607d05a220c39efd8 B08 adds KOS3213 to the code table; count guards updated to the new totals per docs/append-only-review-b08.md (assertions strengthened, not weakened)
append-only-authorize: tests/test_kos_workspace_schemas.py 57d4abd00e1cd92bdc8d8041261f5177844cc5a3361624e738098cc17b4aa9ba B08 adds KOS3213 to the code table; count guards updated to the new totals per docs/append-only-review-b08.md (assertions strengthened, not weakened)

合入 B18 后的基线更新：码表 104→105，退出码 2 的数量 34→35；S4 保持 11，S6 由 9→10。固定哈希仍排除 B18 与 B08 的新增项。以下授权针对当前主分支的旧断言。
append-only-authorize: tests/test_kos_contract_registry.py b666aef6da2a35f70633c667f6c057758b7398fee52fa9ad6899df4d685c117b B08 adds KOS3213; update count guards against the B18 baseline while retaining existing coverage.
append-only-authorize: tests/test_kos_contract_registry.py 4a0fd02b1960901992aba66bbdaac1e6439c0cdbdbe2e3dcaea76b0e48ab6ab3 B08 adds KOS3213; update count guards against the B18 baseline while retaining existing coverage.
append-only-authorize: tests/test_kos_contract_registry.py c4075a25cf0bf2dbd7a23dfff3897cf2d25fc597bd0edfb4004fac4a610fbe62 B08 adds KOS3213; update count guards against the B18 baseline while retaining existing coverage.
append-only-authorize: tests/test_kos_workspace_schemas.py 86b034f82f8eaf15f703663e5a52b9508e94dca29070ef57c1d637df3ea4a525 B08 adds KOS3213; update count guards against the B18 baseline while retaining existing coverage.
append-only-authorize: tests/test_kos_workspace_schemas.py b877be764ecce3cc39df0b50547e73be5a4cf371f729772c5ed46d9b51dd99b3 B08 adds KOS3213; update count guards against the B18 baseline while retaining existing coverage.
