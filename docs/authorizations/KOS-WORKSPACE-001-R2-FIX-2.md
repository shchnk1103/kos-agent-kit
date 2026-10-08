# Authorization: AUTH-KOS-WORKSPACE-001-R2-FIX-2 — KOS-WORKSPACE-001 R2 carried 修复批（子步骤 FIX-2，phase_execution）

```kos-record
{
  "schema_version": {"major": 1, "minor": 0},
  "record_id": "AUTH-KOS-WORKSPACE-001-R2-FIX-2",
  "record_type": "authorization",
  "title": "KOS-WORKSPACE-001 R2 sub-step FIX-2: carried fixes of the shared library, plan, cleanup, lease and ledger tools, ops contract and registry corrections, and S8 template / coverage-test precision items (phase_execution)",
  "status": "consumed",
  "updated_at": "2026-10-08T15:15:00+08:00",
  "revalidation_triggers": ["scope_changed", "authority_revoked", "baseline_changed", "phase_doc_digest_changed", "independent_review_findings"],
  "parent_refs": ["KOS-WORKSPACE-001", "PD-KOS-WORKSPACE-001-R2-FIX-2"],
  "authorization": {
    "action": "phase_execution",
    "target": "KOS-WORKSPACE-001",
    "artifact_bindings": [
      {"kind": "sha256", "identity": "docs/design/kos-workspace-001-phase-R2.md", "sha256": "7e46d4411e407a3ef381417129dc21daf7f91cd11fc837152df44c78cc395b55"},
      {"kind": "sha256", "identity": "scripts/kos_workspace.py", "sha256": "261d33d5a64a2b2a9c5e510db63da964e7def5f358982d7f059595a09091cfa7"},
      {"kind": "sha256", "identity": "tests/test_kos_workspace_schemas.py", "sha256": "eb5de28aed597398c2d3e98fdec0be7202714d43c157fcec667c1136e07514d1"},
      {"kind": "sha256", "identity": "tests/fixtures/kos_workspace_cases.json", "sha256": "3dc8035c3456679e94ac55752e10150184a7e0f428018d20d72b7e46e9a11b36"},
      {"kind": "sha256", "identity": "scripts/kos_plan_check.py", "sha256": "9456c235f3400f3cdbbb72a2d0882d71b16ce020bb222a6aa2d9cbfd90163d68"},
      {"kind": "sha256", "identity": "tests/test_kos_plan_check.py", "sha256": "31742282fd4bd82d01025ad6fd8ed1385d09169c40358a71a40b7a91ece1c6d2"},
      {"kind": "sha256", "identity": "tests/fixtures/kos_plan_r2_allowlist.json", "sha256": "6c53f9c7a2580d7f3483c4f9bba6f95a5be001fff7af138e4bb9402104fbb344"},
      {"kind": "sha256", "identity": "tests/fixtures/kos_plan_world.json", "sha256": "c0d124a130d46991375fedc4a8853b7dc276e9998b1ce8ba18a2e1998ff514af"},
      {"kind": "sha256", "identity": "scripts/kos_cleanup.py", "sha256": "5c756040a675f26127c0828f38c494ce913ff8e7ae7471deb34fde37c98e05a4"},
      {"kind": "sha256", "identity": "tests/test_kos_cleanup.py", "sha256": "949124b5d4da2bddd95907d16ac56c47b1c705163fe7d3af106d2b9c5607ff23"},
      {"kind": "sha256", "identity": "tests/fixtures/kos_cleanup_world.json", "sha256": "45041a0f0986646778bad52ed1f696e8e3e81112b378645b4dfdb9b2f9937faf"},
      {"kind": "sha256", "identity": "scripts/kos_lease.py", "sha256": "c011cb03b7acc7029b9ef4a0c2bf2e8e30660872331f875c6282077631bbc10f"},
      {"kind": "sha256", "identity": "tests/test_kos_lease.py", "sha256": "81615d9394ea8b30ffca1ca4e923031896340f909d995946cf3aa353be1de592"},
      {"kind": "sha256", "identity": "tests/fixtures/kos_lease_cases.json", "sha256": "3da596dc44cd809b2decdab27e909b7f3982958d74c7e8ea5df522777223b1b1"},
      {"kind": "sha256", "identity": "scripts/kos_ledger_check.py", "sha256": "067626bfe0493d3c4caebc02853dd84d39ec8f33d8a6427a62ca3c3e658324e7"},
      {"kind": "sha256", "identity": "tests/test_kos_ledger_check.py", "sha256": "dc5fbe8b66eea46b073764cafc7b6bec624ea0dcde77ddd96ffb745d8003c826"},
      {"kind": "sha256", "identity": "tests/fixtures/kos_ledger_events.json", "sha256": "eaf216f3d0211b887980d849b2ee74598a3c6dbfaed6801c050c36ae25593fac"},
      {"kind": "sha256", "identity": "tests/fixtures/kos_ledger_observations.json", "sha256": "eb5290ddb756979cc39163ceb12e204066289f3a5d8cf6476f55a8564b3229af"},
      {"kind": "sha256", "identity": "tests/fixtures/kos_ledger_world.json", "sha256": "7b024837b7c918d9f21f69ca4ed5e0a7f1032a68dcef22355a9be853a230ab46"},
      {"kind": "sha256", "identity": "ops/workspace-resources.md", "sha256": "bed68790f947ccb99e75f3ce6a45c82e4bf6b1646a34540a64fa320606ee8559"},
      {"kind": "sha256", "identity": "ops/contract-registry.md", "sha256": "28bcd5afffc8e8a2380a3b9cb7baacfd3cca0f0ab004fffc80f252c0015cd0f1"},
      {"kind": "sha256", "identity": "ops/planning-lifecycle.md", "sha256": "18c2a8317c2f3b2417033109046fb7db7abfa4a77b419327bc17abe98365a029"},
      {"kind": "sha256", "identity": "tests/test_kos_contract_registry.py", "sha256": "1bfcb6f55412943a3fc8ea4b86dead63209df51e5c920e0d2d5701d4162abc4a"},
      {"kind": "sha256", "identity": "templates/docs/assignments/_template.md", "sha256": "7cff5f52d9a6ff36382780dc5eb078d495798a6235ed8ff91e4183846ac9e960"},
      {"kind": "sha256", "identity": "templates/docs/kos/HANDOFF_SNAPSHOT.md", "sha256": "7c40e44cca6ec7bc407d7cc934d0ea95f36d9305ffd84c8ad9348d9265b85544"},
      {"kind": "sha256", "identity": "tests/test_portable_ops_contracts.py", "sha256": "1fc7645a71d2dc19d9dc104a9ac60069ddc80162cae92c8b514751cd84225115"},
      {"kind": "sha256", "identity": "tests/test_kos_vrow_coverage.py", "sha256": "ffa7dd06ea31bbf62e21af8b114c6bc60e25dc4a9fa4eda72f88c60c429fe675"},
      {"kind": "sha256", "identity": "tests/test_kos_templates_scratch.py", "sha256": "0fa43278174ad2e2096a00d5c98cd188abac18630067b470bee188c4249cc8bf"},
      {"kind": "sha256", "identity": "docs/product-decisions/human-seen/2026-10-03-2341-S8-findings-disposition.md", "sha256": "d0f5f914fa20f9c533b0cf75dda6c167dc3a16906ab464e1acf50b4d3922e28c"}
    ],
    "scope": "KOS-WORKSPACE-001 phase R2 sub-step FIX-2 only (one PR, branch kos-workspace-001/r2-fix-2-carried-batch, inserted between S9 and S10 by PD-KOS-WORKSPACE-001-R2-FIX-2), limited to the items of section 2 of the confirmed text, each failing closed, narrowing and never widening, with existing diagnostic codes and tokens only except the exit-code mappings of KOS3527 (to 2, code and token kept) and, only if every call site stays fail-closed, KOS3517, with no new code, no reused code, no token change and no schema change: (1) scripts/kos_workspace.py limited to a public line-by-line kos-record extraction function equivalent to kos_validate (R2S4-05 shared-library part, R2F1-08), the KOS3527 and KOS3517 mapping items, and folding the import-time code-table append sections into the table body with the main guard last (S3-Q-05, S5-Q-09), with tests/test_kos_workspace_schemas.py and tests/fixtures/kos_workspace_cases.json limited to appended tests; (2) scripts/kos_plan_check.py limited to R2S4-04 / S4-Q-03 (supplement renaming, de-duplication, A-01 resolution of authorization_ref) and the R2S5-08 field-level check of authorization lifecycle transitions, with tests/test_kos_plan_check.py limited to appended tests for these and the surviving mutant QP4c, tests/fixtures/kos_plan_world.json limited to appended cases, and tests/fixtures/kos_plan_r2_allowlist.json limited to the R2S4-04 renaming and de-duplication plus one added FIX-2 step row that mirrors this scope, annotated with this authorization id; (3) scripts/kos_cleanup.py limited to R2F1-01 / the remaining R2S5-02 trigger and closeout binding derived from records (no receipt schema change), the three R2F1-02 clone-guard bypasses and GIT_* environment scrubbing, and fail-closed fixes revealed by the tests for the FIX1-Q-01 surviving mutants QG16b QB4c QD1b QD16c QMNT2 QDEL1 QR8 QH6 QQ5, with tests/test_kos_cleanup.py and tests/fixtures/kos_cleanup_world.json limited to appended tests and fixture entries using the fake git runner only; (4) scripts/kos_lease.py limited to R2F1-03 / FIX1-Q-04 base-set resolution for every non-read operation with the record root bound to the default-branch records, deciding before any adapter call for QL14 QL15 QL17, the R2F1-05 evaluation without a new code, and the R2F1-06 / FIX1-Q-03 token guard, with tests/test_kos_lease.py and tests/fixtures/kos_lease_cases.json limited to appended tests for these and the surviving mutants QL8 QL14 QL15 QL17 QP1b QO5b; (5) scripts/kos_ledger_check.py limited to reporting in-branch created_at rewrites under --registration --branch without blocking (FIX1-Q-07, S7-Q-05, S8-Q-02) within the existing report schema, the raw response sha256 of predicate 3 in observed (S7 pre-merge ruling (b)), GIT_* scrubbing, the shared extraction function, and fail-closed fixes revealed by the tests for QK12 QK14 QK15 QK19, with tests/test_kos_ledger_check.py and tests/fixtures/kos_ledger_*.json limited to appended tests; (6) ops/workspace-resources.md, ops/contract-registry.md and ops/planning-lifecycle.md limited to the corrections of section 2.6 (R2S7-01, S7-Q-01, S7-Q-02, S7-Q-06, R2S7-03 per the X-1 answer, the R2S7-02 source note, and updating the known-limitation tables and registry rows to the merged behaviour), and tests/test_kos_contract_registry.py limited to the S7-Q-03 column and strict exit-code assertions and the registry changes of this scope; (7) only if the S8 findings disposition bound above is confirmed as written: templates/docs/assignments/_template.md limited to the R2S8-01 pr_ref.number placeholder and note, templates/docs/kos/HANDOFF_SNAPSHOT.md limited to the R2S8-04 (1) lease line, tests/test_portable_ops_contracts.py limited to moving the existing main guard to the end and appended assertions for R2S8-01 and R2S8-04, tests/test_kos_vrow_coverage.py limited to the R2S8-03 has_tests restriction with its one self-test, the S8-Q-01 step-mapping assertion, the S8-Q-07 regex boundary and an appended main-guard check over all tests/test_*.py (R2S8-02), and tests/test_kos_templates_scratch.py limited to appended parametrized negative controls (S8-Q-03); tests/fixtures/kos_workspace_vrows.json unchanged; (8) the confirmed text verbatim, the new Decision and AUTH records of this change, the R2 records under the W allowance and SUPP-1 items 5 and 6, and for FIX-2 the envelope current_phase and the Stage dependencies R2 row; no existing test removed or weakened; no change to schemas/, scripts/kos_validate.py or any frozen path, docs/design/, docs/project-adaptation.md, .github/, core/, CHANGELOG.md, README.md or any other file; an item that needs anything beyond this is stopped and reported, not worked around; merge only under PD-KOS-WORKSPACE-001-PHASE-R2#M-S1..S9 as declared by PD-KOS-WORKSPACE-001-R2-FIX-2 after the section 7.4 open-finding count is 0",
    "exclusions": ["core_change", "record_schema_v1_change", "validator_default_change", "required_mode_enable", "adopter_change", "host_or_environment_action", "real_environment_operation", "cleanup_task_resources", "remote_branch_delete", "version_change", "merge", "tag", "release", "tool_or_runtime_install", "worktree", "workspace_schema_change", "other_deliverable_change"],
    "issuer_role": "Human Product Owner DoubleShy0N acting as Product Lead",
    "decision_source": "PD-KOS-WORKSPACE-001-R2-FIX-2",
    "issued_at": "2026-10-04T12:10:00+08:00",
    "expires_at": "2026-10-17T23:59:59+08:00",
    "supersedes_ref": null,
    "consumption_state": "consumed"
  }
}
```

## Current Status

| Field | Value |
|---|---|
| Status | consumed |

---

本记录只证明一项权威决定被记录。它不是认证令牌，也不能让工具仅凭 `status: active` 执行外部、
破坏性、merge 或 release 动作。

- **来源：** Human 确认原文 [`human-seen/2026-10-03-2341-FIX2-decision-auth-draft.md`](../product-decisions/human-seen/2026-10-03-2341-FIX2-decision-auth-draft.md)
  （sha256 `da5eb824f30a307ffd8c4ff5dec07cf88672f56c588206bb23849c8b577f3442`）第 5 节；除 `issued_at` 与 `updated_at` 外，全部字段逐字取自该节的 JSON；`issued_at` 与 `updated_at` 为 Human 确认该原文的聊天时间
  2026-10-04 12:10 +08:00（原文“`issued_at` / `updated_at` 在落库时填入确认时刻”）。第 3 节 X-1、X-2、X-3 均为“否”，scope 与 bindings 不变。
- **A-01 链：** Assignment [`KOS-WORKSPACE-001`](../assignments/KOS-WORKSPACE-001.md) History（2026-10-04 12:10 条目）→ 本 AUTH → `decision_source`
  [`PD-KOS-WORKSPACE-001-R2-FIX-2`](../product-decisions/KOS-WORKSPACE-001-R2-FIX-2.md)（`accepted`）。按 W 限制与原文第 5 节，**不**改 Assignment 顶层
  `authorization_refs`（仍为 [`AUTH-KOS-WORKSPACE-001-R2`](KOS-WORKSPACE-001-R2.md)）。
- **`artifact_bindings`：** 29 项，`identity` 为仓库路径。前 28 项为 `main` `e35d9fe371032006799a65fd8648a0bd3ffbf20f` 上的 SHA-256（S9 未改这些文件），第 29 项为 S9 PR 落库的 S8 findings 处置原文。FIX-2 改动前 Executor 在
  `main` `19f61e25429f234c40819da3a939f27419d3afe5` 上逐项复算（2026-10-04 12:27，Assignment History），29 项全部一致，故本 AUTH 适用。
- **本 AUTH 上不放任何 `kos.*` extension**，因此无 scope 镜像要求。
- **`issuer_role`** 逐字等于 Assignment `responsibilities.product_approver`。
- **范围边界：** `merge` 与 `remote_branch_delete` 在 exclusions 中：FIX-2 PR 的 merge 由 `PD-KOS-WORKSPACE-001-PHASE-R2#M-S1..S9`（经 `PD-KOS-WORKSPACE-001-R2-FIX-2` 声明）授权，且须 §7.4 open 计数为 0；
  RES-20 的删除由 [`AUTH-KOS-WORKSPACE-001-R2-BRANCH-DELETE`](KOS-WORKSPACE-001-R2-branch-delete.md) 授权。`cleanup_task_resources` 与 `real_environment_operation` 在 exclusions 中：本 AUTH
  不授权对任何真实路径运行 `kos_cleanup --apply`，也不授权任何真实 lease 或 adapter 操作（原文第 6 节）。
- **消费：** 只用于一个 PR（FIX-2）。FIX-2 squash-merge 后即用尽，在下一个记录 PR（S10 PR 或 `kos-workspace-001/r2-rec-<n>-<slug>`）中标 `consumed`；PR 中未完成或停止的项如实列出，保持已知限制，
  不得以本 AUTH 再开第二个 PR；到 `expires_at` 仍未合并即作废。
- **签发：** 由 Executor 按 Human 确认的原文记录；Executor 未作出任何授权决定。
- **消费（2026-10-08 追加；S10 PR 第一个提交）：** 本 AUTH 的唯一用途（FIX-2 PR [#30](https://github.com/shchnk1103/kos-agent-kit/pull/30) 内原文第 2 节各项的限定修复、追加测试与记录）已随 PR #30 squash-merge 进入 `main`
  （`fe6cb9a8fcb2cb9233b65d58a0a58a3544e142c4`，单 parent `19f61e2`，2026-10-04 16:13:32 +08:00；head `76bac97dbc64c2a4abd59d2e7a701901a047dfc7`）完成，故标 `status: consumed`、`consumption_state: consumed`
  （上文“消费”段“FIX-2 squash-merge 后即用尽，在下一个记录 PR（S10 PR ……）中标 `consumed`”；Human 2026-10-08 15:08 +08:00 逐字确认的 S10 执行草案 Rev 2
  [`human-seen/2026-10-08-1455-S10-execution-draft-rev2.md`](../product-decisions/human-seen/2026-10-08-1455-S10-execution-draft-rev2.md) 第 3.6 节，时点为 S10 第一个提交；F-6 / REC-2 PR #31 只改 W，不能改本文件）。
  PR #30 中停止或只部分修复的项（R2S4-04 改名；R2F1-01 / R2S5-02 的 trigger、closeout 与 receipt；R2F1-02 的 `ls-remote` 与子模块递归；R2F1-03 不带 `--assignment-id` 的 base 集合与默认分支绑定；X-1 / X-2 / X-3 否的各项）保持已知限制，
  承接 R5 或后续 Decision；R2F2-01（FIX-2 引入的 `--fast-path` 放宽）按 FIX-2 findings 处置 G-3 为已知限制。S10 及以后的任何步骤不得据本 AUTH 改动代码、测试或 fixture；上文各条描述签发时的状态，按 append-only 不改。
