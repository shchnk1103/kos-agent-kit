# KW002 W0 确认文件（CF）

**本文件名：** `2026-10-16-1615-KW002-CF-confirmation.md`。落库位置：`docs/product-decisions/human-seen/2026-10-16-1615-KW002-CF-confirmation.md`（CM Rev 3 §2），按原字节落库。

**性质：** 按 CM Rev 3（`2026-10-16-1615-KW002-CM-rev3.md`，sha256 `dfbcba14f3c59db9bbb4ff54b00f815ed1d77ce486588416a23e4ebf13180112`）§8 第 2 项制作。只含：本文件名、填好的确认原话、sha 表。本文件不另行审阅；本文件不写自身的 sha256，它的 sha 列在立项 PR 描述中（CM §4 第 3 项）。本文件不是 Decision，也不是 AUTH。

## 1. 确认原话

由 CM Rev 3 §8 模板只把 `<CM sha256>`、`<QD3 sha256>`、`<AD3 sha256>` 3 处替换为下表第 2、8、9 行的 sha256 得到，其余字节相同（CM §4 第 4 项）。Human 逐字确认的是下面这一行 `> ` 之后、行尾换行之前的文字：

> 确认 KW002 W0 立项 Rev 3：变更清单 `2026-10-16-1615-KW002-CM-rev3.md` sha256 `dfbcba14f3c59db9bbb4ff54b00f815ed1d77ce486588416a23e4ebf13180112`（按其 §1 绑定 AS、AP、PL、PD、AU 的落库形态）；W0 审阅报告 `W0-Ra-quality.md` sha256 `f98ff3984c85cb558d61fd8ed98fa3dd974df7ede3569f994623bf46ec4d43fc`、`W0-Ra-architecture.md` sha256 `496c2819f6f27a4e3aec8214bf93aa39d8bfbb1152cc9055e9f36c7d46e09671`；W0 R-a 处置 sha256 `e6f3ce1c9b40a40f18a989f19a0749d2649113f2d664efcb86bfdc238e3b9831`；Rev 2 差异核对报告 `W0-Rev2-diffcheck-quality.md` sha256 `b879f5ffbd44810c7df2cdd48b178f2bd94cd5120699d98f21f0a3b8b9b9a877`、`W0-Rev2-diffcheck-architecture.md` sha256 `4780eedf95658662e851e8a6a0599fff65eb5b2fec3989536aa2dd378a02ebea`；Rev 3 差异核对报告 Quality sha256 `8734e4be98c51fa462782d0870b595bf7bf68032c84be48e154d7154396e81fc`、Architecture sha256 `36190a7ec1fab9a7ebf58da703fbbed77aa10a00979fd56c9e5fdbbcf49ed6c2`。据此：(1) 接受 PD-KOS-WORKSPACE-002-APPROACH 与 PD-KOS-WORKSPACE-002-PLAN（plan Rev 1 sha256 `1958fbae281fde9bbf5e888f4456ee6a93a25c2d823aee90a042f6e9c9380ff0`）；(2) 命名两位 reviewer 为 KOS Architecture Reviewer 与 KOS Quality Reviewer；(3) 签发 AUTH-KOS-WORKSPACE-002-PLAN，到期 2026-12-31；(4) 由工程师 bot（`7fa7acdf-f85c-45b8-888a-b9fdf8f375c8`）按 CM §2、§3 第 5 项新建 clone、开立项 PR，并按 PW0-M1 squash-merge、在合并时删除远端 head 分支（`ops/workspace-resources.md:222` 后半句的一次性例外；不含 Codex 核对，见 Human 2026-10-16 15:56 裁定）。

## 2. sha 表

复算：对 box 路径的文件计算字节数与 sha256（`wc -c`、`sha256sum`）；落库后对落库路径再算一次，应与本表相同。

### 2.1 原字节落库的文件（CM §4 第 2 项）

| # | 名称 | box 路径 | 落库路径 | 字节 | sha256 |
|---|---|---|---|---|---|
| 1 | 审计草案（CM 页首所列） | `/workspace/kw001/human-seen/2026-10-15-2230-WBRLG-gap-audit-plan-draft.md` | `docs/product-decisions/human-seen/2026-10-15-2230-WBRLG-gap-audit-plan-draft.md` | 32352 | `ea9c3458a8154e09bfe58e7897d843d62ff694ed97fda9fd4389e5a1c70a1730` |
| 2 | 变更清单 `2026-10-16-1615-KW002-CM-rev3.md` | `/workspace/kw001/human-seen/2026-10-16-1615-KW002-CM-rev3.md` | `docs/product-decisions/human-seen/2026-10-16-1615-KW002-CM-rev3.md` | 20477 | `dfbcba14f3c59db9bbb4ff54b00f815ed1d77ce486588416a23e4ebf13180112` |
| 3 | W0 R-a 处置 | `/workspace/kw001/human-seen/2026-10-15-2305-KW002-W0-Ra-disposition.md` | `docs/product-decisions/human-seen/2026-10-15-2305-KW002-W0-Ra-disposition.md` | 20440 | `e6f3ce1c9b40a40f18a989f19a0749d2649113f2d664efcb86bfdc238e3b9831` |
| 4 | W0 审阅报告 `W0-Ra-quality.md` | `/workspace/kos-ws-002-review/W0-Ra-quality.md` | `docs/reviews/KOS-WORKSPACE-002-W0-quality.md` | 28793 | `f98ff3984c85cb558d61fd8ed98fa3dd974df7ede3569f994623bf46ec4d43fc` |
| 5 | W0 审阅报告 `W0-Ra-architecture.md` | `/workspace/kos-ws-002-review/W0-Ra-architecture.md` | `docs/reviews/KOS-WORKSPACE-002-W0-architecture.md` | 29547 | `496c2819f6f27a4e3aec8214bf93aa39d8bfbb1152cc9055e9f36c7d46e09671` |
| 6 | Rev 2 差异核对报告 `W0-Rev2-diffcheck-quality.md` | `/workspace/kos-ws-002-review/W0-Rev2-diffcheck-quality.md` | `docs/reviews/KOS-WORKSPACE-002-W0-Rev2-quality.md` | 25624 | `b879f5ffbd44810c7df2cdd48b178f2bd94cd5120699d98f21f0a3b8b9b9a877` |
| 7 | Rev 2 差异核对报告 `W0-Rev2-diffcheck-architecture.md` | `/workspace/kos-ws-002-review/W0-Rev2-diffcheck-architecture.md` | `docs/reviews/KOS-WORKSPACE-002-W0-Rev2-architecture.md` | 30525 | `4780eedf95658662e851e8a6a0599fff65eb5b2fec3989536aa2dd378a02ebea` |
| 8 | Rev 3 差异核对报告 Quality | `/workspace/kos-ws-002-review/W0-Rev3-diffcheck-quality.md` | `docs/reviews/KOS-WORKSPACE-002-W0-Rev3-quality.md` | 21365 | `8734e4be98c51fa462782d0870b595bf7bf68032c84be48e154d7154396e81fc` |
| 9 | Rev 3 差异核对报告 Architecture | `/workspace/kos-ws-002-review/W0-Rev3-diffcheck-architecture.md` | `docs/reviews/KOS-WORKSPACE-002-W0-Rev3-architecture.md` | 20422 | `36190a7ec1fab9a7ebf58da703fbbed77aa10a00979fd56c9e5fdbbcf49ed6c2` |

### 2.2 落库形态的 5 个记录（CM §1 与 §4 第 1 项）

占位计数列依次为 `<确认后写入时刻>` / `<确认时刻>` / `<确认原话>` / `<…>` 在左列文件中的出现次数。代入值：`<确认原话>` = §1 的原话（逐字）；`<…>` = `dfbcba14f3c59db9bbb4ff54b00f815ed1d77ce486588416a23e4ebf13180112`；`<确认后写入时刻>`、`<确认时刻>` 由 Executor 在确认后按 CM §4 填入。`<N>` 与 `H` 是命令变量，不替换。

| # | 记录 | box 路径（§1 字节） | 落库路径 | 字节 | sha256（§1 字节） | 占位计数 | 落库形态的期望 |
|---|---|---|---|---|---|---|---|
| 10 | AS `KOS-WORKSPACE-002` | `/workspace/kw001/human-seen/2026-10-16-1605-KW002-AS-rev3.md` | `docs/assignments/KOS-WORKSPACE-002.md` | 12201 | `5797dd4ee71c3d9544c5c5f637984d63fadfa1fea071dac3420061b0e4beda15` | 1 / 2 / 1 / 1 | = sha256（左列字节按 CM §4 代入左列计数非 0 的占位）；两个时刻在确认后才确定，落库时按 CM §4 第 1 项复算 |
| 11 | AP `PD-KOS-WORKSPACE-002-APPROACH` | `/workspace/kw001/human-seen/2026-10-16-1606-KW002-AP-rev3.md` | `docs/product-decisions/KOS-WORKSPACE-002-approach.md` | 3992 | `1c0a9d2b78d9e18b50fa15918fbb8f92c929feeb200fdf2f2f64f8ed406f6bba` | 1 / 1 / 1 / 1 | = sha256（左列字节按 CM §4 代入左列计数非 0 的占位）；两个时刻在确认后才确定，落库时按 CM §4 第 1 项复算 |
| 12 | PL（plan 原字节） | `/workspace/kw001/human-seen/2026-10-16-1600-KW002-PL-rev3.md` | `docs/design/kos-workspace-002-plan.md` | 5893 | `1958fbae281fde9bbf5e888f4456ee6a93a25c2d823aee90a042f6e9c9380ff0` | 0 / 0 / 0 / 0 | = 左列 sha256（没有占位，逐字节相同） |
| 13 | PD `PD-KOS-WORKSPACE-002-PLAN` | `/workspace/kw001/human-seen/2026-10-16-1607-KW002-PD-rev3.md` | `docs/product-decisions/KOS-WORKSPACE-002-plan-approval.md` | 7113 | `9e9686ccb13f08a09fe35629a8e37236d93970405f6d1dfc4330384e7edb98cd` | 1 / 2 / 1 / 1 | = sha256（左列字节按 CM §4 代入左列计数非 0 的占位）；两个时刻在确认后才确定，落库时按 CM §4 第 1 项复算 |
| 14 | AU `AUTH-KOS-WORKSPACE-002-PLAN` | `/workspace/kw001/human-seen/2026-10-16-1608-KW002-AU-rev3.md` | `docs/authorizations/KOS-WORKSPACE-002-plan-only.md` | 4724 | `0df3aec794b65642dd617aac46bcd14bb23b38b507e9226edb25517cce640e4c` | 1 / 1 / 0 / 0 | = sha256（左列字节按 CM §4 代入左列计数非 0 的占位）；两个时刻在确认后才确定，落库时按 CM §4 第 1 项复算 |

### 2.3 草案 tar（不落库，供以后对照 Rev 1–3 行号）

| # | 名称 | box 路径 | 落库路径 | 字节 | sha256 |
|---|---|---|---|---|---|
| 15 | Rev 1 草案 tar | `/workspace/kw001/KW002-W0-WDOC-drafts.tar` | 不落库（box-only） | 61440 | `944d595cd8e9afc1512aa1035db714e6a8a5f4937219c9adff2ef14381819195` |
| 16 | Rev 2 草案 tar | `/workspace/kw001/KW002-W0-Rev2-drafts.tar` | 不落库（box-only） | 81920 | `e4a1509854d31b3cf085cea00106c9eb410437478656d8e708e1766f78b1696c` |
| 17 | Rev 3 草案 tar | `/workspace/kw001/KW002-W0-Rev3-drafts.tar` | 不落库（box-only） | 92160 | `97520f7da0b53a0b38d97c8f15f064fbb3bc7e62caad6da577d976fceb2fa676` |
