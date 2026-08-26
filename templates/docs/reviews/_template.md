# Review: <REVIEW-ID — Title>

```kos-record
{
  "schema_version": {"major": 1, "minor": 0},
  "record_id": "REVIEW-ID",
  "record_type": "review",
  "title": "Title",
  "status": "draft",
  "updated_at": "TODO: ISO-8601 with timezone",
  "revalidation_triggers": ["reviewed_input_changed"],
  "review": {
    "assignment_ref": "TODO_ASSIGNMENT_ID",
    "reviewer_ref": "TODO",
    "risk_acceptance_authority": "TODO",
    "frozen_inputs": [{"kind": "commit", "identity": "TODO"}],
    "conclusion": "draft",
    "findings": []
  }
}
```

## Current Status

| Field | Value |
|---|---|
| Status | draft |

---

Finding disposition 只能是 `fix`、`accept` 或 `tech_debt:<ID>`。P0/P1
不能由 finding owner 仅凭 owner 身份自行接受。
