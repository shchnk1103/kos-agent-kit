# Authorization: <AUTH-ID — Title>

```kos-record
{
  "schema_version": {"major": 1, "minor": 0},
  "record_id": "AUTH-ID",
  "record_type": "authorization",
  "title": "Title",
  "status": "active",
  "updated_at": "TODO: ISO-8601 with timezone",
  "revalidation_triggers": ["scope_changed", "authority_revoked"],
  "authorization": {
    "action": "TODO",
    "target": "TODO",
    "artifact_bindings": [],
    "scope": "TODO",
    "exclusions": ["merge", "release"],
    "issuer_role": "Product Lead",
    "decision_source": "TODO",
    "issued_at": "TODO: ISO-8601 with timezone",
    "expires_at": "TODO: ISO-8601 with timezone",
    "supersedes_ref": null,
    "consumption_state": "unconsumed"
  }
}
```

## Current Status

| Field | Value |
|---|---|
| Status | active |

---

本记录只证明一项权威决定被记录。它不是认证令牌，也不能让工具仅凭
`status: active` 执行外部、破坏性、merge 或 release 动作。
