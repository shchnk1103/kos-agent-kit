# Evidence: <EVIDENCE-ID — Title>

```kos-record
{
  "schema_version": {"major": 1, "minor": 0},
  "record_id": "EVIDENCE-ID",
  "record_type": "evidence",
  "title": "Title",
  "status": "current",
  "updated_at": "TODO: ISO-8601 with timezone",
  "revalidation_triggers": ["artifact_changed", "environment_changed"],
  "evidence": {
    "provenance": "executor_recorded",
    "environment_id": "TODO_REGISTERED_ENVIRONMENT_ID",
    "assignment_ref": "TODO_ASSIGNMENT_ID",
    "operator_ref": null,
    "reviewer_ref": null,
    "coverage": "focused",
    "observed_at": "TODO: ISO-8601 with timezone",
    "valid_until": null,
    "artifact_bindings": [{"kind": "commit", "identity": "TODO"}],
    "permits_claim_ids": [],
    "prohibits_claim_ids": []
  }
}
```

## Current Status

| Field | Value |
|---|---|
| Status | current |

---

## Method and observations

记录命令、输入边界、输出、原始 artifact 指针和不能由本次证据推出的结论。

### Observation statement（可选 E-01）

| Observation ID | Claim ref | Outcome | Observed at | Evidence ref | Environment ref | Artifact/input ref | Coverage ref | Comparison basis | Freshness |
|---|---|---|---|---|---|---|---|---|---|
| | | `pass` / `fail` / `inconclusive` / `not-run` | | | | | | | |

`not-run` 的 Evidence ref 可为 `UNKNOWN`。可比较且未处置的 current pass/fail 冲突必须记录为
`inconclusive`，不得用该 claim 关闭 Gate。

仅在项目明确采用后用于新 Assignment；既有 Active Assignment 不自动迁移。
