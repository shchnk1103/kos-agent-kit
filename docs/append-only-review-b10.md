# B10 append-only 审查说明

本 PR（fix/b10-lease-time-guards）为修复 backlog B10 新增诊断码 KOS3212 `lease_time_abnormal`，
码表总数由 102 变为 103，退出码 `2` 由 32 变为 33，S6 视图由 8 个码变为 9 个。以下既有测试断言
因此被改写为包含新码的新值；这是计数守卫随码表增长的同步更新，不是覆盖削弱——旧断言守护的
每个原值都在新断言中保持或被包含，且新断言额外覆盖 KOS3212。逐条改写与新值：

| 文件 | 旧断言 | 新断言 | 说明 |
| --- | --- | --- | --- |
| tests/test_kos_contract_registry.py | `len(registry), 102` | `103` | 码表新增 KOS3212 |
| tests/test_kos_contract_registry.py | `tally, {1: 66, 2: 32, 0: 4}` | `{1: 66, 2: 33, 0: 4}` | KOS3212 退出 2 |
| tests/test_kos_contract_registry.py | `range(3204, 3212)` | `range(3204, 3213)` | S6 覆盖含 KOS3212（REPORT） |
| tests/test_kos_contract_registry.py | `计数：102 个码…2\` 32 个…` | `103 … 33 …` | registry 计数行同步 |
| tests/test_kos_lease.py | `range(4, 12)` | `range(4, 13)` | ToolGuardTests S6 码集含 KOS3212 |
| tests/test_kos_workspace_schemas.py | `len(kw.CODES), 102` | `103` | 码表总数 |
| tests/test_kos_workspace_schemas.py | `len(views), 8 + 10 + 6 + 8` | `… + 9` | S6 视图码数 |
| tests/test_kos_workspace_schemas.py | 固定哈希排除注释与排除表 | 注释更新、`lease_time_abnormal` 入排除表 | 保持 19f61e2 哈希钉住（REPORT，其一） |

新增测试 `B10LeaseTimeGuardTests`（5 个用例）随本 PR 一并加入，覆盖远超被改写断言失去的守护面。
以上改写为 B10 任务（维护者派发）直接要求的结果；本文件即为审查依据。
append-only-authorize: tests/test_kos_contract_registry.py 374d0221bc5afcd3b9feddeaea28e36cd6d899ebc99c5ddcb3970be84859532a B10 adds KOS3212 to the code table; count guards updated to the new totals per docs/append-only-review-b10.md (assertions strengthened, not weakened)
append-only-authorize: tests/test_kos_contract_registry.py 19203ff74bc6451f9020599192343303fd9eafb776792959e8a0589fbf25c94c B10 adds KOS3212 to the code table; count guards updated to the new totals per docs/append-only-review-b10.md (assertions strengthened, not weakened)
append-only-authorize: tests/test_kos_contract_registry.py 65d35b9331578a30284f55370a7b2fd3f065ec1ea7e59dbb9275c2c2d63ee7d1 B10 adds KOS3212 to the code table; count guards updated to the new totals per docs/append-only-review-b10.md (assertions strengthened, not weakened)
append-only-authorize: tests/test_kos_lease.py e32663aaafdfc576fbb9e0662cc78be2f28fec7d4ca66dab6775f3c2dd7bd074 B10 adds KOS3212 to the code table; count guards updated to the new totals per docs/append-only-review-b10.md (assertions strengthened, not weakened)
append-only-authorize: tests/test_kos_workspace_schemas.py 4c0f0db8508ceddda62681c38d8e4547a560fa58300d18deb6a5226194aaca81 B10 adds KOS3212 to the code table; count guards updated to the new totals per docs/append-only-review-b10.md (assertions strengthened, not weakened)
append-only-authorize: tests/test_kos_workspace_schemas.py b057d1a680b2a6a58b48fc2f8c1f15e2729e599b237aaa779cba8ecbe946e1a8 B10 adds KOS3212 to the code table; count guards updated to the new totals per docs/append-only-review-b10.md (assertions strengthened, not weakened)
