# Relay profile contract (F07)

`scripts/kos_relay_check.py` is a **read-only** routing decision tool: it
consumes a versioned `relay-profile`, a finished report, and (optionally) an
identity attestation, and computes a routing suggestion (the next executor
or role) plus a handoff text. It never writes files, never mutates state,
and never launches agents. This page freezes the version 1 contract.

The tool is generic on purpose. No tier ladder, role name, status word, or
alias is hardcoded; every adopting project supplies its own profile. The
example files in this directory illustrate two very different ladders:

- `relay-profile-four-tier.example.json` — a four-tier ladder
  (spec → build → review → ship), `selection=forbid`,
  `identity_source=declared-only`.
- `relay-profile-custom-three-tier.example.json` — a **non-four-tier**
  custom ladder (author → audit → land), `selection=deterministic-order`,
  `identity_source=attested`, with `unknown_exit=2`.

They are examples only; shipping them as defaults for any project is out of
scope. A project must explicitly provide its own profile before the tool
produces any suggestion.

## Input files

    kos_relay_check.py --profile ABS --report ABS --tier NAME --roots ABS
                       [--attestation ABS]

Every path must be absolute and must fall strictly under one trusted root
declared in the `--roots` config. Reading goes through `kos_path_safety`
fd-based primitives only (every component rejects symlinks, leaves must be
regular files, containment is by component traversal). The tool contains no
OS-specific constants; on platforms without the required safe primitives it
fails closed.

## relay-profile (version 1, no free-form keys)

| Key | Type | Meaning |
| --- | --- | --- |
| `version` | `1` | Contract version; anything else is a usage error. |
| `tiers` | object | Tier name → `{"allowed_next": [roles], "require_roles": [roles]}`. Tier names are an open set; any ladder shape is allowed. `allowed_next` is the ordered candidate pool for that tier (an empty list models a terminal tier: every selection on it is `no_candidate`); `require_roles` lists roles that must already be present in the participant set. |
| `status_map` | object | Report status word → one of `pass`, `fail`, `blocked`, `unknown`. Explicit enumeration; unmapped words are never guessed. |
| `identity_source` | `declared-only` \| `attested` | `declared-only`: the report's self-declared identity may be used (output declares it is self-reported). `attested`: a binding attestation is required; missing → `unknown`. |
| `exclusion_policy` | object | Exactly `{"aliases": {canonical: [aliases...]}}`. Groups are the only machine-level identity primitive. |
| `selection` | `deterministic-order` \| `forbid` | How to act when more than one candidate survives exclusion. |
| `unknown_exit` | `1` \| `2` | Process exit code used for UNKNOWN-class outcomes. |
| `participants` | list (optional) | Names already involved in the task (role-card roster, prior actors). They and their whole alias groups are excluded from candidates. |

Any unknown top-level key, wrong value domain, or missing mapping is a
usage error: the tool exits `64` (`profile_incomplete`) without producing a
suggestion.

## Report contract

- First non-empty line: the status word (first whitespace token). It is
  looked up in `status_map`. An unmapped word yields an UNKNOWN outcome and
  never a guess.
- Second non-empty line: the identity line. The actor name is the leading
  text before the first `(` / `（` / `;` / `；` / `,` separator.

## Identity attestation (only when `identity_source` is `attested`)

```json
{"version": 1, "kind": "identity-attestation",
 "report_sha256": "<64 hex of the report bytes>",
 "actor": "<name>", "attested_by": "<name>", "method": "<non-empty>"}
```

The tool validates structure and binding only: the attested report hash
must match the report bytes it read, and the attested actor must match the
actor extracted from the report. A mismatch is `attestation_mismatch` and
never PASS. A well-formed attestation does **not** upgrade a
self-declaration into a verified remote fact — trust in `attested_by` and
`method` is a human/process decision outside this tool.

## Identity layering (machine matching vs. human independence)

- **Machine matching layer** — pure string/alias normalization
  (trim + casefold). It resolves a name to zero, one, or many alias groups.
  It says nothing about personhood.
- **Independence layer** — a human/process claim. The tool never certifies
  that different names are different people, and it marks every identity
  and independence field as a non-claim in its output.

Consequences:

- All names inside one alias group are treated as the same participant and
  excluded together.
- If the actor's name (or any participant's name) matches more than one
  alias group, the result is `ambiguous_identity`, the overall status is
  FAIL, and no suggestion is produced.

## Decision rules (fail-closed)

1. Unmapped status word, missing status word, or missing actor → UNKNOWN;
   exit `unknown_exit`.
2. Report status `fail`, `blocked`, or `unknown` → no next-executor
   selection; exit `1` for fail/blocked, `unknown_exit` for unknown.
3. `identity_source=attested` without an attestation → `attested_missing`
   (UNKNOWN, exit `unknown_exit`).
4. Unknown tier (not in `tiers`) → `profile_incomplete`, exit `64`.
5. A `require_roles` entry absent from the participant set →
   `missing_required_role`, exit `1`.
6. Zero candidates after exclusion → `no_candidate`, exit `1`.
7. More than one candidate with `selection=forbid` →
   `multi_candidate_forbid`, exit `1`.
8. Otherwise (exactly one candidate, or `selection=deterministic-order`
   picking the first surviving candidate) → PASS with a suggestion and a
   handoff text; exit `0`.

## Output

A single versioned JSON object on stdout (`version`, `tool`, `status`,
`result`, `items`, `non_claims`); diagnostics go to stderr. `result`
carries the normalized report status, identity resolution, excluded names,
surviving candidates, the suggestion, the handoff text, and machine-readable
reasons. Exit codes:

- `0` — PASS, suggestion produced.
- `1` — FAIL, no selection possible.
- profile's `unknown_exit` — UNKNOWN outcome.
- `2` — input integrity errors (paths, roots, unreadable files).
- `64` — profile schema violation or `profile_incomplete`.

## Limitations

Read-only and offline. The tool does not authenticate humans, does not
verify that participants are independent, and does not protect against a
hostile host environment with rename privileges over the trusted roots —
the trusted-host precondition is the adopter's responsibility, per the
path-safety contract in `kos_path_safety.py`.
