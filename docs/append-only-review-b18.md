# B18 append-only 审查说明

本 PR（fix/b18-phased-auth-reachability）为 backlog B18 新增诊断码 KOS3313
`authorization_history_unverifiable`，码表总数由 103 变为 104，退出码 `2` 由 33 变为 34。
以下既有测试断言因此被改写为包含新码的新值；这是计数守卫随码表增长的同步更新，不是覆盖削弱——
旧断言守护的每个原值都在新断言中保持，新断言额外覆盖 KOS3313。逐条改写与新值：

| 文件 | 旧断言 | 新断言 | 说明 |
| --- | --- | --- | --- |
| tests/test_kos_contract_registry.py | `len(registry), 103` | `104` | 码表新增 KOS3313 |
| tests/test_kos_contract_registry.py | `tally, {1: 66, 2: 33, 0: 4}` | `{1: 66, 2: 34, 0: 4}` | KOS3313 退出 2 |
| tests/test_kos_contract_registry.py | `计数：103 个码…2\` 33 个…` | `104 … 34 …` | registry 计数行同步 |
| tests/test_kos_workspace_schemas.py | 排除元组不含 `authorization_history_unverifiable` | 加入该 token | 19f61e2 哈希钉住的是码表历史快照，新码必须与此前所有后加码一样排除在钉住之外 |
| tests/test_kos_workspace_schemas.py | `len(kw.CODES), 103` | `104` | 码表新增 KOS3313 |
| tests/test_kos_workspace_schemas.py | `len(views), 8 + 10 + 6 + 9` | `8 + 11 + 6 + 9` | S4 视图新增 KOS3313 |

新增测试类 `AuthorizationHistoryCoverageTests`（9 个用例）随本 PR 一并加入，覆盖远超被改写断言失去的守护面：
分步 AUTH 逐条报告、live 槽位不重复校验、缺失记录 fail-closed、action 不符 fail-closed、status 不符 fail-closed、
consumption_state 不符 fail-closed、consumed 声明接受 superseded 记录状态、未注册 AUTH 只报告不拦截、
summary 计数与声明条数一致。

以上改写为 B18 任务（维护者派发）直接要求的结果；本文件即为审查依据。
append-only-authorize: tests/test_kos_contract_registry.py 68dbd40d8844143169547af9328451e9e6f05a35742051e6e50bf455693fe00e B18 adds KOS3313 to the code table; count guards updated to the new totals per docs/append-only-review-b18.md (assertions strengthened, not weakened)
append-only-authorize: tests/test_kos_contract_registry.py 777a93ce8f2c223a7d4698dc0fe6552cff2855afd965e48e61abd79f39a4e29b B18 adds KOS3313 to the code table; count guards updated to the new totals per docs/append-only-review-b18.md (assertions strengthened, not weakened)
append-only-authorize: tests/test_kos_contract_registry.py 311927adae848fcc97218d4df9bbfabe5da0e06bda634ea65fefb804fa189663 B18 adds KOS3313 to the code table; count guards updated to the new totals per docs/append-only-review-b18.md (assertions strengthened, not weakened)
append-only-authorize: tests/test_kos_workspace_schemas.py 3383f594940d634c0649455db4cba1f547f99bdaeaf450da4ef5c450c8b15b82 B18 adds KOS3313; the token joins the post-pin exclusion list so the 19f61e2 folded-table hash stays pinned (no guard removed)
append-only-authorize: tests/test_kos_workspace_schemas.py 5eff6cf2050a4c0219a3e6bde94da0b3c8bc2d0806ec0db607d05a220c39efd8 B18 adds KOS3313 to the code table; the count guard is updated to 104 (assertions strengthened, not weakened)
append-only-authorize: tests/test_kos_workspace_schemas.py 57d4abd00e1cd92bdc8d8041261f5177844cc5a3361624e738098cc17b4aa9ba B18 adds KOS3313 to the S4 step view; the view-count guard is updated to 8+11+6+9 (assertions strengthened, not weakened)
