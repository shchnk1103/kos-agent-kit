# Decision: <DECISION-ID — Title>

```kos-record
{
  "schema_version": {"major": 1, "minor": 0},
  "record_id": "DECISION-ID",
  "record_type": "decision",
  "title": "Title",
  "status": "recorded",
  "updated_at": "TODO: ISO-8601 with timezone",
  "revalidation_triggers": ["scope_changed", "authority_revoked"],
  "decision": {
    "authority_role": "TODO",
    "decision_source": "TODO",
    "scope": "TODO",
    "outcome": "TODO",
    "expires_at": null
  }
}
```

## Current Status

| Field | Value |
|---|---|
| Status | recorded |

---

Decision 的 `authority_role` 必须与引用它的 Gate close/risk authority 一致。
