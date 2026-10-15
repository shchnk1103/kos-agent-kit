# D-7 Decision 草案：PD-KOS-WORKSPACE-001-R5-D7

**性质：** 草案。确认本文件之前，不改 `README.md`，不改 `docs/project-adaptation.md`。本文件的 sha256 不写进本文件。

**基线：** `main` `b74942cd42a11858a711f66786ed81bf4c94c51a`。

**引用：** 本草案引用 PR2-2，也引用 R2 R-b 处置 G-3。PR2-2 曾授权 `README.md` 一行索引在 S9 落地；该授权绑定 S9，并已随 S9 合并失效。G-3 把这一行索引和 `docs/project-adaptation.md` 的最小澄清延后到 R2 之后另立的 Decision，并要求该 Decision 引用 PR2-2 与 G-3。本文件就是那份 Decision。

## 1. 默认：只做这一处澄清

`README.md` 第 26–27 行已经指向可选发布证据合同，来自 `59eca2d0`。本文件不再加一行，也不改 `README.md` 的任何字节。

`docs/project-adaptation.md` 第 40 行现在把 `kos.release-evidence` 放在「如」后面，读起来像命名空间例子。按 R2S7-04，最小澄清是：它是合同标识，不是 extension 命名空间。只替换这一处括号。其余字节不动。

替换前：

`kos.` 前缀保留给 Kit 可选合同（如 `kos.release-evidence`）；项目命名空间不得

替换后：

`kos.` 前缀保留给 Kit 可选合同。`kos.release-evidence` 是合同标识，不是 extension 命名空间。项目命名空间不得

不改阶段文档、`core/`、schema、validator、`.github/`、`CHANGELOG.md`。不关闭 Assignment。不删除 RES-25。两项禁令保持。

## 2. 记录与实施

确认句必须同时写出「D-7」和「PR2-2」。确认并完成两条只读 lane 之后，另有一句执行授权，才开分支 `kos-workspace-001/s33-d7-1-clarify`。该分支只做第 1 节这一处替换、落库本文件、写入 History，并登记一个新行。

不使用 `r5-` 前缀，不把该前缀登记成有界类别，不新增分支删除 AUTH。新行 `state` `live`。第一个推送提交不写 `pr_ref`。PR 打开后只补 `number`。合并后保持 `live`，不带 `--delete-branch`。V-ARC-12 已知项加上这个新行。

## 3. 审阅

按 D33-7，执行前先做两条只读 lane。确认本文件不等于执行授权，也不等于关闭或删除。

## 4. 确认原话

确认 D-7 Decision 草案 `2026-10-15-2005-R5-d7-decision-draft.md`，sha256 `<本文件完整 sha256>`，第 1–3 节按默认，并引用 PR2-2
