# KOS 2.2 Operational Reliability — Design Proposal

## Status

Proposed under [`KOS-2.2-OPS-001`](../assignments/KOS-2.2-OPS-001.md).
KOS 2.0 remains the frozen kernel; this proposal is an additive operations
package and may not replace its authority model.

## Problem

KOS already says who may decide, which document owns a fact and when work must
stop. At scale, the remaining defects are operational:

- the same lifecycle fact is copied into several Markdown files and drifts;
- evidence grade records who checked a claim but not its environment, artifact,
  coverage, freshness or permitted claim;
- a short authorization can be misread as permission for adjacent actions;
- Gate requirements live in prose and allow invalid evidence substitution;
- review findings are manually transcribed and can lose disposition state;
- intake/program containers are forced into executable Assignment lifecycle;
- human/device instructions are reconstructed conversationally instead of from
  a stable packet.

## First-principles model

A governance record must answer five questions without conversation history:

1. **Identity:** what object is this and which version is being read?
2. **Authority:** who may perform the exact next action?
3. **State:** what transition has actually occurred?
4. **Evidence:** what artifact/environment supports which bounded claim?
5. **Next legal action:** which Gate, owner or dependency controls progress?

Markdown remains the explanatory source. A small machine-readable envelope near
the top holds only the fields needed to check those five questions.

## Record envelope and field ownership

Version 1 uses a fenced `kos-record` JSON object so it can be parsed with a
standard library and still reviewed in ordinary Markdown:

```kos-record
{
  "schema_version": {"major": 1, "minor": 0},
  "record_id": "EXAMPLE-001",
  "record_type": "assignment",
  "lifecycle": "ready",
  "authorization_action": "implementation",
  "authorization_refs": ["AUTH-EXAMPLE-001"],
  "updated_at": "2026-08-25T00:00:00+08:00",
  "revalidation_triggers": ["scope_changed"]
}
```

For an envelope-bearing record, field ownership is fixed:

| Field class | Canonical owner | Markdown handling |
|---|---|---|
| record ID/type/schema version | Envelope | headings may display a derived mirror |
| lifecycle/status/current phase | Envelope | Current Status cells are mandatory derived mirrors |
| authority references | Envelope | prose explains the boundary but does not redefine references |
| updated time/revalidation triggers | Envelope | prose may explain why they apply |
| scope, rationale, alternatives, detailed evidence | Markdown owner record | envelope points to, but does not copy, the explanation |
| cross-document summaries | owning Assignment/Decision; summary is downstream | always non-authoritative mirror |

An envelope-bearing record therefore has one canonical representation for each
machine field. The validator must compare every required same-record Markdown
mirror with its Envelope and fail on conflict; projects cannot disable this
intra-record check. Cross-document Dashboard/Active Work checks may be configured
because legacy summaries are not uniform. A generated summary never becomes an
authority source, and the validator never chooses the newer-looking side of a
conflict.

## Work Item types

- `program`: coordinating outcome composed of child work;
- `intake`: observations awaiting classification and decomposition;
- `assignment`: executable bounded work under Assignment Policy;
- `decision`: Product or Architecture authority record;
- `gate`: one independently closable requirement;
- `evidence`: immutable or explicitly expiring observation;
- `review`: independent conclusion over a frozen input;
- `tech_debt`: accepted unresolved risk.

Only `assignment` uses the full Assignment lifecycle. A program or intake may
contain pending children without pretending to be an executable Assignment.

## Gate object and transitions

A Gate records:

- ID and class (`code`, `architecture`, `quality`, `environment`,
  `human_operated`, `external_service`, `product`, `release`);
- owner, evidence reviewer, close authority and risk-acceptance authority;
- required artifact and environment;
- acceptable evidence dimensions;
- substitution rule, defaulting to no substitution;
- status (`open`, `blocked`, `passed`, `accepted_risk`, `closed`);
- evidence pointers, expiry and revalidation triggers.

Legal transitions are:

```text
open -> blocked -> open
open -> passed -> closed
open/blocked -> accepted_risk -> closed
```

- `passed` must reference support bound to the frozen input. At least one
  current Evidence record must satisfy the Gate's environment, artifact, claim
  and frozen-input dimensions together; a Review may add an independent
  conclusion but cannot replace those Evidence dimensions by itself.
- `closed` must additionally reference a separate closure Decision by the close
  authority; the status field cannot prove its own validity.
- `accepted_risk` must reference a current Risk Decision/Authorization with
  scope, expiry and revalidation triggers.
- Product and Release Gates cannot be replaced by `accepted_risk` by default.
  A project Profile may permit it only through an explicit policy owned by the
  corresponding Product/Release authority.
- Substitution defaults to `none`. Any environment, artifact or evidence-grade
  substitution must have a pre-existing active Authorization whose action,
  target, issuer and frozen input match the Gate. The referenced Profile policy
  owner must match the Gate owner; risk-policy owner must match the Gate's risk
  acceptance authority.
- Expired Evidence makes the Gate structurally unsatisfied. The validator
  reports that fact but never reopens or edits the Gate.

Each record type has its own status vocabulary. Only `assignment` may use the
complete KOS 2.0 Assignment lifecycle.

## Evidence envelope

Evidence has independent dimensions:

- provenance: `executor_recorded`, `quality_reverified`, `device_attested`;
- environment class and identity;
- artifact bindings (commit/build/archive/hash as applicable);
- coverage (`focused`, `suite`, `matrix`, `exploratory`);
- freshness (`observed_at`, optional `valid_until`, revalidation triggers);
- `permits_claim_ids` and `prohibits_claim_ids`, using stable IDs registered in
  the adopting project's Profile.

A missing dimension remains `unknown`; it cannot be inferred from a green
command or aggregate status. Environment class, artifact binding and coverage
are typed fields. Free text may explain a claim but cannot create one.
`quality_reverified` and `device_attested` reference the reviewer/operator from
the owning Assignment. Evidence revisions create a new revision/record identity
rather than silently replacing the original observation.

## Authorization receipt

An authorization receipt records action, target, frozen commit/artifact where
applicable, scope, exclusions, issuer role, decision source, issued/expiry time,
supersession and consumption state. It is evidence that a bounded authority
decision was recorded, not a bearer token, authentication mechanism or machine
permission source. Assignment envelopes declare a bounded
`authorization_action` and contain only `authorization_refs`; the validator
binds active status, action, target and issuer to that Assignment.
Program, intake, evidence and review records cannot carry execution authority.
Consumption state is an audit observation; the validator never changes it and
it provides no replay protection.

External, destructive, merge and release actions must still resolve the current
applicable human Decision/Assignment at execution time. A successful validation
must never be worded as "authorized to execute".
Ambiguous natural language must be restated for confirmation when it would
materially broaden external or destructive action.

## Review findings

Every finding has a stable ID, severity, owner, disposition, evidence pointer,
fix commit when applicable and re-review status. Dispositions reuse KOS 2.1
M-03 exactly: `fix`, `accept` or `tech_debt:<ID>`. `fix` requires a frozen fix
commit and an independently resolvable pass re-review bound to that commit;
`accept` requires a decision from the authorized risk
acceptor; `tech_debt` must resolve to an existing open debt record. Finding
owners cannot accept their own P0/P1 risk merely by being owners. P0/P1 findings
without a valid disposition block the configured review Gate. Review conclusions
bind a frozen commit/input set and expire when that set changes.

## Human Test Packet

A packet freezes artifact/build, device/environment, preconditions, one-action
steps, expected observations, allowed evidence, privacy exclusions, human-round
budget and invalidation conditions. It does not authorize device, account or
release operations by itself.

## Validator/Profile executable contract

KOS 2.2 strict mode uses `.kos/project.json` with
`schemas/project-profile-v2.schema.json`. Existing `.kos/project.yaml` remains
the legacy v1 profile for KOS 2.0/2.1 structural validation. This avoids regex
parsing of nested configuration and avoids introducing a YAML dependency into
the strict validator.

The two profiles are never merged. If `project.json` exists, it is the sole v2
Profile. With `legacy_yaml_policy: ignored`, legacy YAML is treated as opaque
compatibility history and is not parsed, compared or used by strict validation;
with `absent`, its presence is an error. Without JSON, the wrapper runs only the
legacy v1 structural checks.

The strict validator is a self-contained Python standard-library program. JSON
Schema files document the portable contract; the implementation validates the
supported schema rules directly. Parity fixtures must prove every enforced
required field, enum, reference and relationship against both positive and
negative examples. The validator refuses a schema major newer than it supports.
It accepts the implemented major and any minor not newer than the validator's
supported minor; a newer minor fails closed until the Kit is upgraded. The
executable subset is explicitly limited to object/array/string/integer/boolean,
required fields, enums, constants, numeric/string bounds and local reference
relationships enforced by the validator.

The v2 Profile contains:

- `record_envelopes.mode`: `off`, `advisory` or `required`;
- supported schema major/minor;
- record roots and include/exclude paths;
- mandatory intra-record mirror policy;
- stable project claim registry;
- evidence environment registry;
- Gate authority and substitution policy;
- legacy exemptions, each with owner, reason and expiry;
- an `extensions` namespace isolated from core semantics.

The validator is read-only and deterministic. Time-sensitive checks require an
explicit `--as-of <ISO-8601>` value; output records that evaluation time. CI may
provide it from the run context. It may report:

- malformed/duplicate record envelopes;
- missing required fields or references;
- `ready`/`active` assignments with `UNKNOWN` responsibilities;
- invalid lifecycle/status vocabulary;
- parent/child identity errors;
- unresolved blocking review findings;
- passed/closed Gates without required evidence pointers;
- expired evidence or missing artifact bindings required by a Gate;
- inconsistent cross-document machine-readable mirrors when a project enables
  that optional check. Same-record Envelope/Markdown mirrors are always checked.

Intra-record envelope/Markdown mirror checks are always mandatory in advisory
and required modes. In required mode, all of the following are non-zero errors:

- unparseable Profile/record, missing validator runtime or unsupported schema
  major;
- duplicate/multiple canonical envelopes or duplicate record IDs;
- unknown core field, record type or lifecycle/status;
- required `unknown`/`UNKNOWN` values;
- missing, path-escaping, wrong-ID or wrong-type references;
- illegal/cyclic parent-child relationships;
- Gate evidence, closure Decision or accepted-risk Decision gaps;
- expired or incomplete Evidence bindings and illegal substitutions;
- unresolved P0/P1 findings.

The implementation caps envelope bytes, JSON depth and record count; ignores
examples, block quotes and nested fences; emits diagnostics in stable order; and
supports both text and JSON output. It hashes all scanned project files before
and after validation in its own test harness to prove read-only behavior.

It may not:

- select a role, accept risk or close a Gate;
- rewrite Markdown or generate commits;
- decide that a test is semantically sufficient;
- compare unconfigured project-specific claims;
- treat structural success as Product, Quality or Release approval.

## Compatibility and adoption

- Existing KOS 2.0/2.1 projects remain valid without a v2 Profile.
- A project opts into envelope enforcement through its Project Profile.
- Adoption starts in `advisory`, then may move to `required` after its own
  Upgrade Assignment and baseline cleanup.
- `off` and absence of v2 configuration retain the v1 structural checks;
  `advisory` reports without changing exit status or any Gate; `required` is
  enabled only by the adopting project's Upgrade Assignment.
- Schema changes are versioned; unknown major schema versions fail closed.
- Legacy exemptions are explicit, owned, reasoned and expiring; no record is
  silently bulk-migrated.
- Project-specific roles, environments, commands and product semantics remain
  in Project Profiles, never in the generic package.

## Alternatives rejected

- **Markdown regex only:** too fragile for nested objects and precise errors.
- **YAML-only canonical records:** requires a non-standard parser in the minimal
  validator and makes adoption less portable.
- **External database/dashboard:** breaks Git-native zero-context recovery and
  creates a second authority source.
- **Automatic transitions:** confuses observed structure with human authority.
- **Immediate bulk migration:** makes rollout risk larger than the reliability
  benefit and obscures project-owned conflicts.

## Verification strategy

- JSON Schema for every envelope subtype and the v2 Profile;
- standard-library validator over JSON Profile and Markdown fenced records;
- positive fixture with a complete bounded workflow;
- negative fixtures for UNKNOWN/Ready, missing evidence, illegal substitution,
  stale evidence, unresolved P1, duplicate IDs, reviewer non-independence,
  superseded authorization, invalid accepted risk, cyclic parents and path
  escape;
- shell wrapper compatible with the existing structural validator;
- independent Architecture review before implementation and Quality re-run
  after the implementation is frozen.
