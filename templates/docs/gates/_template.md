# Gate: <GATE-ID — Title>

```kos-record
{
  "schema_version": {"major": 1, "minor": 0},
  "record_id": "GATE-ID",
  "record_type": "gate",
  "title": "Title",
  "status": "open",
  "updated_at": "TODO: ISO-8601 with timezone",
  "revalidation_triggers": ["artifact_changed", "evidence_expired"],
  "gate": {
    "class": "quality",
    "owner": "TODO",
    "evidence_reviewer": "TODO",
    "close_authority": "TODO",
    "risk_acceptance_authority": "TODO",
    "required_evidence_refs": [],
    "required_environment_ids": [],
    "required_artifact_bindings": [],
    "required_claim_ids": [],
    "frozen_inputs": [],
    "closure_decision_ref": null,
    "risk_decision_ref": null,
    "risk_expires_at": null,
    "profile_risk_policy_ref": null,
    "substitution": {"mode": "none", "profile_policy_ref": null}
  }
}
```

## Current Status

| Field | Value |
|---|---|
| Status | open |

---

`passed` 需要冻结输入的 Evidence/Review；`closed` 还需要独立 closure
Decision。Validator 不改变 Gate 状态。
