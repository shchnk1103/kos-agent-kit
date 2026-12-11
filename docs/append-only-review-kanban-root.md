# KOS-STATE-HOME-KANBAN-ROOT-001 append-only 审查说明

本 PR（fix/kos-state-home-kanban-root）为 `KOS_STATE_HOME` 增加「现场根 → 看板根」归一。
真实现场 `~/.kos` 的看板在 `~/.kos/kanban/KOS-ROLES-001/BOARD.md`，归一后解析结果会附加 `/kanban`。

既有测试 `tests/test_kos_state_home.py::ResolveOrderTests::test_tilde_expansion` 的意图是
「只验证 `~` 展开成绝对路径」，但它原本直接用真实家目录。归一上线后，真实 `~/.kos`
布局会让该断言拿到 `~/.kos/kanban` 而非 `~/.kos`，与本用例要守护的语义无关。
因此把 HOME 指向 `tempfile.TemporaryDirectory()` 临时目录，隔离真实现场；env 行与断言行
随之被整体移进 `with` 块，**仅缩进变化、语句原文与期望值逐字保留**。看板根归一行为
另由新增的 `tests/test_kos_board_root.py`（19 个用例）完整覆盖。以下为这两条改写的授权标记：

append-only-authorize: tests/test_kos_state_home.py 115b3326bd05d8dcd4c4a22c7ef7aaa2d67cfd32d7b01fb26b8c76616784c6fb env 行移入临时 HOME 的 with 块：真实家目录 ~/.kos 下有 kanban/ 看板，归一逻辑会把结果改成 ~/.kos/kanban，污染「只验证 ~ 展开」的断言；语句原文未变，仅缩进调整。
append-only-authorize: tests/test_kos_state_home.py fe1d1109be8a97c6426a5f6b98b6908f99299c878d23fadd2b61fbcbfd67b2c0 断言行同样移入临时 HOME 的 with 块，期望值与断言对象完全保留；新断言覆盖同一语义（~ 展开成绝对路径），覆盖未削弱，看板根归一另由 tests/test_kos_board_root.py 的 19 个用例覆盖。
