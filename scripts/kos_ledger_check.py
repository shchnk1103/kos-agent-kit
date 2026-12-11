#!/usr/bin/env python3
"""kos-ledger-check: read-only checks of the L-01 resource ledger (phase doc KOS-WORKSPACE-001-PHASE-R2, S3).

Modes (exactly one per run):

* ``--closeout``            closeout hard gate: every row terminal (V-L01-1 / 2), 24h exemption (V-L01-23)
* ``--ready``               ready gate: reservation policy (V-L02-4) and resolved ledger fields
* ``--reconcile``           drift report ``res_id / recorded_state / observed / drift / observer / observed_at / method``
                            (V-L01-7, V-L01-21); observations are injected (``--observations``) or read with
                            ``git ls-remote`` / ``os.lstat``
* ``--consistency``         Markdown ``## Resource Ledger`` table versus the envelope (V-L01-18)
* ``--digest``              canonical rows digest (V-L01-17; phase doc section 7.4 item 3); ``--at-commit`` reads the
                            Assignment with ``git show``
* ``--size``                envelope size budget, 75% of the Profile limit (V-L01-19)
* ``--timeliness``          T2 / T3 deadlines from ``--events`` (V-L01-22)
* ``--registration``        T0 first-commit registration and immutable ``created_at`` (V-L01-26), local git only
* ``--derive-merged``       w-doc-1 only: derived post-merge values of the carrier PRs and of rows with omitted
                            ``pr_ref`` keys, with raw sha256 and ``derived: true`` (KOS-WORKSPACE-002 W-DOC section 4)
* ``--branch-delete-check`` section 4.2 predicates 1-6 for one row (V-L01-25); never deletes

``carrier_rules`` (KOS-WORKSPACE-002 W-DOC phase doc section 2): a ledger without the key, or with ``"t1-t5"``, is checked
exactly as before W-DOC. Under ``"w-doc-1"``, ``--closeout`` also checks ``carrier_history`` against the enumerated
carrier PRs, ``--timeliness`` applies the w-doc-1 T2 / T3, ``--consistency`` accepts omitted ``pr_ref`` keys,
``--reconcile`` adds ``--query-prs`` and the open-PR check of ``--discover-prefix``, and ``--registration`` does not
require carrier branches to be registered. Hosting queries are read-only GETs (``gh api``).

B16 (documented output marker): every ``tool_unavailable`` diagnostic of this tool carries the message prefix
``probe unavailable: `` (``kw.PREFIX_TOOL_UNAVAILABLE``), so a caller can recognise "probe unavailable" without parsing
prose. No other exit-1 token carries that prefix, and the exit code of ``tool_unavailable`` stays 1 (KOS3517); moving
it to 2 would need a separate substantive Decision.

Exit codes (section 3.3): 0 pass (info tokens allowed), 1 at least one blocking token, 2 UNKNOWN (authorization or
input cannot be resolved; fail-closed), 64 usage. Output is deterministic JSON (sorted keys) holding a
``tool_result`` (schema ``kos-workspace-reports-v1``) and, per mode, a schema-valid report or the computed values.
``"1.0-proposed"`` extensions are read only with ``--accept-proposed`` and the output is ``non_authoritative``;
``--size`` measures envelope bytes and has no version gate, ``--digest`` refuses a ``"1.0-proposed"`` ledger without
``--accept-proposed`` (FIX-1, S3-Q-06).
The tool reads records and observes; it never writes records, deletes resources or contacts a service with a
write method. Standard library only; Python >= 3.10.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import socket
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Callable, Iterable, Mapping
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).resolve().parent))

import kos_workspace as kw  # noqa: E402

TOOL = "kos-ledger-check"
MODES = ("closeout", "ready", "reconcile", "consistency", "digest", "size", "timeliness", "registration", "derive_merged",
         "branch_delete_check")
DAY = timedelta(hours=24)
CLOCK_SKEW = timedelta(seconds=300)
LEDGER = "kos.resource-ledger"
RESERVATION = "kos.environment-reservation"


class UsageError(Exception):
    pass


# --------------------------------------------------------------------------
# Inputs
# --------------------------------------------------------------------------
def read_json_file(path: str | None) -> tuple[Any, list[kw.Diagnostic]]:
    if path is None:
        return None, []
    try:
        return json.loads(Path(path).read_text(encoding="utf-8")), []
    except (OSError, ValueError) as error:
        return None, [kw.diag("observation_input_invalid", str(path), message=f"cannot read JSON input: {error}")]


def load_profile(project_root: Path, profile: str | None) -> tuple[dict[str, Any] | None, list[kw.Diagnostic]]:
    path = Path(profile) if profile else project_root / ".kos" / "project.json"
    if not path.exists():
        if profile:
            return None, [kw.diag("observation_input_invalid", str(path), message="profile not found")]
        return None, []
    data, found = read_json_file(str(path))
    if found or not isinstance(data, dict):
        return None, found or [kw.diag("observation_input_invalid", str(path), message="profile must be a JSON object")]
    return data, []


def profile_checks(profile: Mapping[str, Any] | None) -> list[kw.Diagnostic]:
    """V-MIG-1 row 5: a ``required`` Profile is a configuration error for the R2 tools (``required`` is enabled only by
    an adopter Upgrade Assignment, which R2 does not provide)."""
    if not profile:
        return []
    envelopes = profile.get("record_envelopes") if isinstance(profile.get("record_envelopes"), Mapping) else {}
    if envelopes.get("mode") == "required":
        return [kw.diag("profile_mode_unsupported", "$profile.record_envelopes.mode",
                        message="required mode is not enabled by an adopter Upgrade Assignment; R2 tools stop")]
    return []


def record_roots(args: argparse.Namespace, profile: Mapping[str, Any] | None) -> list[str]:
    if args.records_root:
        return list(args.records_root)
    envelopes = profile.get("record_envelopes") if profile and isinstance(profile.get("record_envelopes"), Mapping) else {}
    roots = envelopes.get("record_roots")
    if isinstance(roots, list) and roots and all(isinstance(item, str) for item in roots):
        return roots
    raise UsageError("no --records-root given and no Profile record_roots found")


def find_record_file(project_root: Path, roots: Iterable[str], record_id: str, limits: Mapping[str, int] | None = None) -> Path | None:
    for root in roots:
        base = project_root / root
        if not base.is_dir() or base.is_symlink():
            continue
        for current, dirnames, filenames in os.walk(base, followlinks=False):
            dirnames[:] = sorted(name for name in dirnames if not (Path(current) / name).is_symlink())
            for name in sorted(filenames):
                path = Path(current) / name
                if not name.endswith(".md") or path.is_symlink():
                    continue
                # FIX-2 R2S4-05: the shared line-by-line extraction; only a file with exactly one readable envelope counts
                envelope = kw.record_envelope_text(path.read_text(encoding="utf-8", errors="replace"), limits=limits)
                if isinstance(envelope, dict) and envelope.get("record_id") == record_id:
                    return path
    return None


class Context:
    """Records, the Assignment and its interpreted extensions for one run."""

    def __init__(self, args: argparse.Namespace, *, interpret: bool = True) -> None:
        self.args = args
        self.project_root = Path(args.project_root).resolve()
        self.diagnostics: list[kw.Diagnostic] = []
        self.profile, found = load_profile(self.project_root, args.profile)
        self.diagnostics.extend(found)
        self.diagnostics.extend(profile_checks(self.profile))
        self.roots = record_roots(args, self.profile)
        self.records, found = kw.load_records_checked(self.project_root, self.roots, limits=self.limits())
        self.diagnostics.extend(found)
        self.assignment = next((item for item in self.records if item.get("record_id") == args.assignment_id
                                and item.get("record_type") == "assignment"), None)
        self.path = find_record_file(self.project_root, self.roots, args.assignment_id, limits=self.limits())
        self.skipped: dict[str, str] | None = None
        self.non_authoritative = False
        self.values: dict[str, Any] = {}
        if self.assignment is None:
            self.diagnostics.append(kw.diag("record_unreadable", f"$.{args.assignment_id}", message="assignment not found under the records roots"))
            return
        extensions = self.assignment.get("extensions") if isinstance(self.assignment.get("extensions"), Mapping) else {}
        if not any(str(name).startswith("kos.") for name in extensions):
            # V-MIG-1 rows 1 and 4: not adopted / not migrated -> skipped and noted, no new diagnostics.
            self.skipped = {"record_id": args.assignment_id,
                            "reason": "no kos.* extension: L-01/L-02/F-01 not adopted; not migrated automatically; checks skipped"}
            return
        if not interpret:
            self.values = {LEDGER: None} if LEDGER in extensions else {}
            return
        view = kw.interpret_extensions(self.assignment, "$assignment", accept_proposed=args.accept_proposed, record_type="assignment")
        self.diagnostics.extend(view.diagnostics)
        self.non_authoritative = view.non_authoritative
        self.values = view.values
        if LEDGER not in extensions:
            self.diagnostics.append(kw.diag("ledger_missing", f"$assignment.extensions[{LEDGER!r}]",
                                            message="the Assignment adopts kos.* contracts but has no resource ledger"))

    def limits(self) -> dict[str, int]:
        return kw.profile_limits(self.profile)

    @property
    def fatal(self) -> bool:
        return kw.exit_code_for(self.diagnostics) == kw.EXIT_UNKNOWN

    @property
    def rows(self) -> list[dict[str, Any]]:
        ledger = self.values.get(LEDGER)
        return [row for row in (ledger or {}).get("rows", []) if isinstance(row, dict)]


def parse_as_of(text: str | None) -> datetime:
    if text is None:
        return datetime.now(timezone.utc)
    try:
        return kw.parse_datetime(text)
    except ValueError as error:
        raise UsageError(str(error)) from error


def _dt(value: Any) -> datetime | None:
    try:
        return kw.parse_datetime(value)
    except ValueError:
        return None


# --------------------------------------------------------------------------
# --closeout / --ready
# --------------------------------------------------------------------------
UNRESOLVED_FIELDS = ("host", "owner", "created_at", "baseline")


def unresolved_diagnostics(row: Mapping[str, Any]) -> list[kw.Diagnostic]:
    res_id = row.get("res_id")
    fields = [name for name in UNRESOLVED_FIELDS if row.get(name) is None]
    if fields or row.get("resolution_state") == "unresolved":
        return [kw.diag("row_unresolved_field", f"$.rows[{res_id}]", res_id, f"unresolved fields {fields}")]
    return []


def retained_within_lifecycle(row: Mapping[str, Any], assignment_id: str, as_of: datetime) -> bool:
    retention = row.get("retention") if isinstance(row.get("retention"), Mapping) else {}
    if retention.get("class") != "evidence-hold":
        return False  # keep rows outlive the Assignment and must be transferred first
    until = retention.get("until")
    if isinstance(until, str):
        moment = _dt(until)
        return moment is not None and moment <= as_of
    if isinstance(until, Mapping):
        return until.get("event") == "assignment_closed" and until.get("ref") == assignment_id
    return False


def closeout_exempt(row: Mapping[str, Any]) -> bool:
    """Design closeout 24h rule: only ephemeral derived_data / cache rows without evidence_refs are exempt."""
    retention = row.get("retention") if isinstance(row.get("retention"), Mapping) else {}
    return retention.get("class") == "ephemeral" and row.get("kind") in ("derived_data", "cache") and not row.get("evidence_refs")


def mode_closeout(ctx: Context, as_of: datetime) -> dict[str, Any]:
    rows_out = []
    observations, found = read_json_file(ctx.args.observations)
    ctx.diagnostics.extend(found)
    last_writes = (observations or {}).get("last_writes", {}) if isinstance(observations, Mapping) else {}
    if observations is not None and not isinstance(last_writes, Mapping):
        ctx.diagnostics.append(kw.diag("observation_input_invalid", "$observations.last_writes", message="must be an object"))
        last_writes = {}
    for row in ctx.rows:
        res_id = row.get("res_id")
        path = f"$.rows[{res_id}]"
        state = row.get("state")
        found = unresolved_diagnostics(row)
        terminal = False
        if state == "released":
            terminal = isinstance(row.get("release_evidence"), Mapping)
        elif state == "transferred":
            receiver = row.get("receiver") if isinstance(row.get("receiver"), Mapping) else {}
            terminal = all(receiver.get(key) for key in ("owner", "record_ref", "accepted_at"))
        elif state == "retained":
            terminal = retained_within_lifecycle(row, ctx.args.assignment_id, as_of)
        if not terminal:
            found.append(kw.diag("row_not_terminal", path, res_id, f"state {state!r} does not satisfy the closeout gate"))
        if res_id in last_writes:
            moment = _dt(last_writes[res_id])
            if moment is None:
                found.append(kw.diag("observation_input_invalid", f"$observations.last_writes[{res_id}]", res_id, "not a date-time"))
            elif moment > as_of + CLOCK_SKEW:
                found.append(kw.diag("clock_skew", path, res_id, "last write is later than as-of + 300 s"))
            elif as_of - moment < DAY and not closeout_exempt(row):
                found.append(kw.diag("recent_write_24h", path, res_id, "written within 24h and not exempt at closeout"))
        ctx.diagnostics.extend(found)
        rows_out.append({"res_id": res_id, "state": state, "terminal": terminal, "closeout_24h_exempt": closeout_exempt(row)})
    ctx.diagnostics.extend(archive_recompute(ctx))
    if is_wdoc(ctx):
        return {"rows": rows_out, **carrier_run(ctx, observations, lambda source, carriers: closeout_carriers(ctx, source, carriers))}
    return {"rows": rows_out}


def closeout_carriers(ctx: Context, source: CarrierSource, carriers: list[dict[str, Any]]) -> dict[str, Any]:
    """w-doc-1 --closeout: rows registered because the merge authorization kept the branch must be finalized and equal
    to the query (W-DOC section 4, V-WDOC-6); their PRs are covered by the row, not by carrier_history."""
    registered = {}
    path = "$.rows"
    for row in ctx.rows:
        if row.get("kind") != "branch" or row.get("release_trigger") != "pr_merge" or not isinstance(row.get("pr_ref"), Mapping):
            continue
        pr_ref, res_id = row["pr_ref"], row.get("res_id")
        if any(key not in pr_ref for key in ("number", "head_sha", "merge_commit")):
            ctx.diagnostics.append(kw.diag("ledger_drift", f"{path}[{res_id}].pr_ref", res_id, "pr_ref not finalized at closeout"))
            continue
        registered[pr_ref["number"]] = row
        derived = derive_carrier(source, {"number": pr_ref["number"]})
        wrong = [key for key, other in (("head_sha", "head_sha"), ("merge_commit", "merge_commit")) if pr_ref.get(key) != derived.get(other)]
        if wrong:
            ctx.diagnostics.append(kw.diag("ledger_drift", f"{path}[{res_id}].pr_ref", res_id, f"finalized row differs from the query: {wrong}"))
    result = carrier_history_check(ctx, [item for item in carriers if item["number"] not in registered], source)
    result["registered_carrier_rows"] = sorted(str(row.get("res_id")) for row in registered.values())
    return result


def mode_ready(ctx: Context, as_of: datetime) -> dict[str, Any]:
    reservation = ctx.values.get(RESERVATION)
    if reservation is not None:
        ctx.diagnostics.extend(kw.reservation_readiness(reservation, f"$assignment.extensions[{RESERVATION!r}]"))
    for row in ctx.rows:
        ctx.diagnostics.extend(unresolved_diagnostics(row))
    return {"reservation_checked": reservation is not None}


# --------------------------------------------------------------------------
# --reconcile
# --------------------------------------------------------------------------
def split_locator(locator: Any) -> tuple[str, str] | None:
    if isinstance(locator, str) and ":" in locator and not locator.startswith("/"):
        remote, ref = locator.split(":", 1)
        if remote and ref and "/" not in remote:
            return remote, ref
    return None


def scrubbed_environment() -> dict[str, str]:
    """FIX-2 R2F1-02 (klc part): the process environment without any ``GIT_*`` variable, so an inherited ``GIT_DIR`` /
    ``GIT_WORK_TREE`` / ``GIT_CONFIG_*`` cannot redirect a git probe to another repository."""
    return {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}


def run(command: list[str], cwd: Path | None = None) -> tuple[int, str]:
    try:
        completed = subprocess.run(command, cwd=cwd, capture_output=True, text=True, timeout=60, check=False,
                                   env=scrubbed_environment())
    except (OSError, subprocess.TimeoutExpired) as error:
        return 127, str(error)
    return completed.returncode, completed.stdout


def observe_live(ctx: Context) -> dict[str, Any]:
    """Real read-only observation: ``git ls-remote`` for remote branches, ``os.lstat`` for local paths on this host."""
    host = socket.gethostname()
    resources = []
    for row in ctx.rows:
        locator = row.get("locator")
        split = split_locator(locator)
        if split:
            code, out = run(["git", "ls-remote", split[0], f"refs/heads/{split[1]}"], ctx.project_root)
            observed = "unobservable" if code != 0 else ("present" if out.strip() else "absent")
        elif isinstance(locator, str) and locator.startswith("/") and row.get("host") == host:
            try:
                os.lstat(locator)
                observed = "present"
            except FileNotFoundError:
                observed = "absent"
            except OSError:
                observed = "unobservable"
        else:
            observed = "unobservable"
        resources.append({"locator": locator, "observed": observed, "deleted_at": None})
    if ctx.args.discover_remote and ctx.args.discover_prefix:
        code, out = run(["git", "ls-remote", "--heads", ctx.args.discover_remote], ctx.project_root)
        if code == 0:
            known = {item["locator"] for item in resources}
            for line in out.splitlines():
                parts = line.split()
                if len(parts) == 2 and parts[1].startswith("refs/heads/" + ctx.args.discover_prefix):
                    locator = f"{ctx.args.discover_remote}:{parts[1][len('refs/heads/'):]}"
                    if locator not in known:
                        # W-DOC section 5: the ls-remote sha is kept for the w-doc-1 open-PR check
                        resources.append({"locator": locator, "observed": "present", "deleted_at": None, "sha": parts[0]})
        else:
            ctx.diagnostics.append(kw.diag("hosting_observation_unavailable", "$discover", message="git ls-remote --heads failed"))
    return {"observer": f"{TOOL} @ {host}", "observed_at": datetime.now(timezone.utc).isoformat(),
            "method": "git ls-remote / os.lstat (read-only)", "resources": resources}


def mode_reconcile(ctx: Context, as_of: datetime) -> dict[str, Any]:
    if ctx.args.observations:
        data, found = read_json_file(ctx.args.observations)
        ctx.diagnostics.extend(found)
    else:
        data = observe_live(ctx)
    if not isinstance(data, Mapping) or not isinstance(data.get("resources"), list) or _dt(data.get("observed_at")) is None \
            or not all(isinstance(data.get(key), str) and data.get(key) for key in ("observer", "method")):
        ctx.diagnostics.append(kw.diag("observation_input_invalid", "$observations",
                                       message="needs observer, observed_at, method and a resources list"))
        return {}
    by_locator: dict[str, Mapping[str, Any]] = {}
    for item in data["resources"]:
        if isinstance(item, Mapping) and isinstance(item.get("locator"), str) and item.get("observed") in ("present", "absent", "unobservable"):
            by_locator[item["locator"]] = item
        else:
            ctx.diagnostics.append(kw.diag("observation_input_invalid", "$observations.resources", message=f"invalid entry {item!r}"))
    common = {"observer": data["observer"], "observed_at": data["observed_at"], "method": data["method"]}
    out_rows: list[dict[str, Any]] = []
    registered = set()
    for row in ctx.rows:
        res_id, locator, state = row.get("res_id"), row.get("locator"), row.get("state")
        registered.add(locator)
        item = by_locator.get(locator)
        observed = item.get("observed") if item else "unobservable"
        entry: dict[str, Any] = {"res_id": res_id, "locator": locator, "recorded_state": state, "observed": observed, **common}
        tokens: list[str] = []
        if observed == "unobservable":
            entry["drift"] = "unobservable"
            tokens.append("hosting_observation_unavailable")
        elif state in ("live", "retained") and observed == "absent":
            entry["drift"] = "absent"
            entry["suggested_state"] = "observed_absent"  # never released directly (V-L01-7)
            deleted_at = item.get("deleted_at") if item else None
            entry["deleted_at"] = deleted_at if _dt(deleted_at) else None
            tokens.append("ledger_drift")
            if entry["deleted_at"] is None:
                tokens.append("deletion_time_unknown")
        elif state in ("released", "transferred", "observed_absent") and observed == "present":
            entry["drift"] = "none"
            out_rows.append({"res_id": None, "locator": locator, "recorded_state": None, "observed": "present", "drift": "unregistered",
                             "tokens": ["resource_unregistered"], **common})
            ctx.diagnostics.append(kw.diag("resource_unregistered", f"$observations[{locator}]", None,
                                           f"present at the locator of {res_id} (recorded {state}); a new resource must be registered"))
        else:
            entry["drift"] = "none"
        entry["tokens"] = tokens
        for token in tokens:
            ctx.diagnostics.append(kw.diag(token, f"$.rows[{res_id}]", res_id, f"recorded {state}, observed {observed}"))
        out_rows.append(entry)
    prefix = carrier_prefix(ctx) if is_wdoc(ctx) else None
    source: CarrierSource | None = None
    extra: dict[str, Any] = {}
    for locator, item in sorted(by_locator.items()):
        split = split_locator(locator)
        if locator not in registered and item.get("observed") == "present" and prefix is not None and split and split[1].startswith(prefix):
            # W-DOC section 5: under w-doc-1 an unregistered ref under the prefix is open_pr_head only when exactly one
            # open PR has it as head with the same sha; otherwise resource_unregistered; a failed query is exit 2.
            if source is None:
                source = carrier_source(ctx, data if ctx.args.observations else None)
            if source is None:
                continue
            status, body, digest = source.open_pulls_for_head(split[1])
            extra.setdefault("open_pr_queries", []).append({"locator": locator, "status": status, "raw_sha256": digest})
            if status != 200 or not isinstance(body, list):
                ctx.diagnostics.append(kw.diag("hosting_observation_unavailable", f"$observations[{locator}]", None,
                                               f"open PR query for {split[1]} failed (status {status})"))
                continue
            heads = [pull.get("head", {}).get("sha") if isinstance(pull, Mapping) and isinstance(pull.get("head"), Mapping) else None
                     for pull in body]
            if len(body) == 1 and isinstance(item.get("sha"), str) and heads[0] == item.get("sha"):
                out_rows.append({"res_id": None, "locator": locator, "recorded_state": None, "observed": "present", "drift": "none",
                                 "tokens": ["open_pr_head"], **common})
                ctx.diagnostics.append(kw.diag("open_pr_head", f"$observations[{locator}]", None,
                                               f"head of open PR #{body[0].get('number')} (same sha)"))
                continue
            out_rows.append({"res_id": None, "locator": locator, "recorded_state": None, "observed": "present", "drift": "unregistered",
                             "tokens": ["resource_unregistered"], **common})
            ctx.diagnostics.append(kw.diag("resource_unregistered", f"$observations[{locator}]", None,
                                           f"present but not registered; {len(body)} open PR(s) with this head, sha match required"))
            continue
        if locator not in registered and item.get("observed") == "present":
            out_rows.append({"res_id": None, "locator": locator, "recorded_state": None, "observed": "present", "drift": "unregistered",
                             "tokens": ["resource_unregistered"], **common})
            ctx.diagnostics.append(kw.diag("resource_unregistered", f"$observations[{locator}]", None, "present but not registered"))
    report = {"report_type": "reconcile_report", "assignment_id": ctx.args.assignment_id, "observed_at": data["observed_at"],
              "non_authoritative": ctx.non_authoritative, "rows": out_rows}
    if ctx.args.query_prs:
        extra.update(query_prs(ctx, data if ctx.args.observations else None))
    return {"reconcile_report": report, **extra}


def query_prs(ctx: Context, observations: Any) -> dict[str, Any]:
    """--reconcile --query-prs (w-doc-1, W-DOC section 5): derived values and raw sha256 for the rows whose pr_ref keys
    are omitted, outside the reconcile_report rows (whose keys are fixed by kos-workspace-reports-v1). Exit 2 on failure."""
    if not is_wdoc(ctx):
        raise UsageError("--query-prs needs a ledger with carrier_rules w-doc-1")
    rows = rows_with_omitted_pr_ref(ctx)
    if not rows:
        return {"query_prs": []}
    source = carrier_source(ctx, observations)
    if source is None:
        return {}
    try:
        return {"query_prs": [derive_row(source, row) for row in rows]}
    except CarrierUnavailable as error:
        ctx.diagnostics.append(kw.diag("hosting_observation_unavailable", "$query_prs", message=str(error)))
        return {}


# --------------------------------------------------------------------------
# --consistency (Markdown table versus envelope)
# --------------------------------------------------------------------------
def ledger_section(text: str) -> str | None:
    match = re.search(r"^## Resource Ledger[^\n]*\n(.*?)(?=^## |\Z)", text, re.S | re.M)
    return match.group(1) if match else None


def declared_omitted(prose: str) -> set[str]:
    """Columns declared as omitted before the table: the backticked names after ``省略的列`` / ``Omitted columns``
    up to the end of that sentence."""
    names: set[str] = set()
    for match in re.finditer(r"(省略的列|Omitted columns)\s*[:：](.*?)(。|\.\s|\n\n)", prose, re.S):
        segment = re.sub(r"（[^）]*）|\([^)]*\)", "", match.group(2))
        names.update(re.findall(r"`([A-Za-z_][A-Za-z0-9_]*)`", segment))
    return names


def parse_table(section: str) -> tuple[str, list[str], list[list[str]]]:
    lines = section.splitlines()
    start = next((index for index, line in enumerate(lines) if line.startswith("|")), None)
    if start is None:
        return section, [], []
    prose = "\n".join(lines[:start])
    table = []
    for line in lines[start:]:
        if not line.startswith("|"):
            break
        table.append([cell.strip() for cell in line.strip().strip("|").split("|")])
    header = table[0] if table else []
    body = [row for row in table[2:]] if len(table) > 2 else []
    return prose, header, body


def cell_value(cell: str) -> str | None:
    text = cell.strip()
    if text.startswith("`") and text.endswith("`") and len(text) >= 2:
        text = text[1:-1]
    return None if text in ("", "null", "—") else text


def envelope_display(value: Any, column: str) -> str | None:
    if value is None:
        return None
    if column == "retention" and isinstance(value, Mapping):
        return value.get("class")  # declared projection retention -> retention.class (R2-Q-11)
    if isinstance(value, (dict, list)):
        return kw.compact_json(value)
    if isinstance(value, bool):
        return "true" if value else "false"
    return str(value)


PR_REF_KEYS = ("number", "head_sha", "merge_commit", "merge_authorization_ref")


def json_fence_body(text: str) -> str | None:
    """The single ```json fence body, or None when it is missing, unclosed or repeated."""
    collecting = False
    found = False
    body: list[str] = []
    for line in text.splitlines():
        if not collecting and line.strip() == "```json":
            if found:
                return None
            collecting = True
            body = []
            continue
        if collecting and line.strip() == "```":
            collecting = False
            found = True
            continue
        if collecting:
            body.append(line)
    if collecting or not found:
        return None
    return "\n".join(body)


def pr_ref_complete(row: Mapping[str, Any]) -> bool:
    pr = row.get("pr_ref")
    if not isinstance(pr, Mapping) or any(key not in pr or pr[key] is None for key in PR_REF_KEYS):
        return False
    number = pr.get("number")
    if isinstance(number, bool) or not isinstance(number, int) or number < 1:
        return False
    head, merge = pr.get("head_sha"), pr.get("merge_commit")
    if not (isinstance(head, str) and kw.SHA40.match(head) and isinstance(merge, str) and kw.SHA40.match(merge)):
        return False
    ref = pr.get("merge_authorization_ref")
    return isinstance(ref, str) and bool(ref.strip())


def writeback_on_main(ctx: Context, merge_commit: str) -> bool:
    """The release write-back commit is an ancestor of the default branch (``--default-branch``, else HEAD)."""
    git_dir = Path(ctx.args.git_dir or ctx.project_root)
    ref = ctx.args.default_branch or "HEAD"
    code, _out = run(["git", "-C", str(git_dir), "merge-base", "--is-ancestor", merge_commit, ref])
    return code == 0


def row_in_bounded_class(row: Mapping[str, Any], bounded: Mapping[str, Any]) -> bool:
    parsed = split_locator(row.get("locator"))
    prefix = bounded.get("ref_prefix")
    return (parsed is not None and isinstance(prefix, str) and parsed[1].startswith(prefix)
            and row.get("kind") == bounded.get("kind") and row.get("owner") == bounded.get("owner")
            and row.get("release_trigger") == bounded.get("release_trigger"))


def unconsumed_auth_cites(ctx: Context, row: Mapping[str, Any]) -> bool:
    res_id = row.get("res_id")
    for record in ctx.records:
        if record.get("record_type") != "authorization" or record.get("status") != "active":
            continue
        body = record.get("authorization") if isinstance(record.get("authorization"), Mapping) else {}
        if body.get("consumption_state") != "unconsumed":
            continue
        extensions = record.get("extensions") if isinstance(record.get("extensions"), Mapping) else {}
        ext = extensions.get(LEDGER)
        if not isinstance(ext, Mapping):
            continue
        named = [item for item in list(ext.get("res_id_whitelist") or []) + list(ext.get("res_ids") or [])]
        if res_id in named:
            return True
        bounded = ext.get("bounded_class")
        if isinstance(bounded, Mapping) and row_in_bounded_class(row, bounded):
            return True
    return False


def finding_still_open(finding: Mapping[str, Any]) -> bool:
    """M-03: a finding stays open until disposition is accept, tech_debt:<ID>, or fix with rereview closed."""
    disposition = finding.get("disposition")
    if not isinstance(disposition, str) or not disposition.strip():
        return True
    if disposition == "accept":
        return False
    if disposition.startswith("tech_debt:") and disposition.removeprefix("tech_debt:").strip():
        return False
    if disposition == "fix":
        return finding.get("rereview_status") != "closed"
    return True


def open_finding_cites(ctx: Context, res_id: str) -> bool:
    pattern = re.compile(rf"(?<![A-Za-z0-9_-]){re.escape(res_id)}(?![A-Za-z0-9_-])")
    for record in ctx.records:
        review = record.get("review") if isinstance(record.get("review"), Mapping) else {}
        findings = review.get("findings") if isinstance(review, Mapping) and isinstance(review.get("findings"), list) else []
        for finding in findings:
            if not isinstance(finding, Mapping) or not finding_still_open(finding):
                continue
            if pattern.search(json.dumps(finding, ensure_ascii=False, sort_keys=True)):
                return True
    return False


def archive_row_eligible(ctx: Context, row: Mapping[str, Any]) -> bool:
    """A-3: released, write-back on main, pr_ref complete, not named by an unconsumed AUTH, not cited by an open finding."""
    if row.get("state") != "released" or not pr_ref_complete(row):
        return False
    if not writeback_on_main(ctx, row["pr_ref"]["merge_commit"]):
        return False
    if unconsumed_auth_cites(ctx, row) or open_finding_cites(ctx, str(row.get("res_id"))):
        return False
    return True


def read_archive_evidence(ctx: Context, evidence_ref: Any) -> tuple[list[Any] | None, Mapping[str, Any] | None]:
    if not isinstance(evidence_ref, str) or not evidence_ref or evidence_ref.startswith("/"):
        return None, None
    path = ctx.project_root / evidence_ref
    try:
        path.resolve().relative_to(ctx.project_root)
    except ValueError:
        return None, None
    if path.is_symlink() or not path.is_file():
        return None, None
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeError):
        return None, None
    envelope, _codes = envelope_from_text(text, evidence_ref, limits=ctx.limits())
    raw = json_fence_body(text)
    if not isinstance(envelope, dict) or raw is None:
        return None, envelope if isinstance(envelope, dict) else None
    try:
        parsed = json.loads(raw)
    except ValueError:
        return None, envelope
    if not isinstance(parsed, list):
        return None, envelope
    return parsed, envelope


def evidence_binds_digest(envelope: Mapping[str, Any] | None, digest: str) -> bool:
    if not isinstance(envelope, Mapping) or envelope.get("record_type") != "evidence":
        return False
    evidence = envelope.get("evidence")
    return isinstance(evidence, Mapping) and evidence.get("rows_sha256") == digest


def cleanup_auth_blocks_archive(ctx: Context, rows: list[Mapping[str, Any]]) -> bool:
    """A-2 (5): an unconsumed cleanup_task_resources AUTH whose snapshot_sha256 is the current rows digest."""
    try:
        digest = kw.rows_digest(rows)
    except ValueError:
        return False
    for record in ctx.records:
        if record.get("record_type") != "authorization" or record.get("status") != "active":
            continue
        body = record.get("authorization") if isinstance(record.get("authorization"), Mapping) else {}
        if body.get("action") != "cleanup_task_resources" or body.get("consumption_state") != "unconsumed":
            continue
        extensions = record.get("extensions") if isinstance(record.get("extensions"), Mapping) else {}
        ext = extensions.get(LEDGER)
        if isinstance(ext, Mapping) and ext.get("snapshot_sha256") == digest:
            return True
    return False


def archive_pointer(ctx: Context) -> list[Any] | None:
    """The ledger ``archive`` array, or None when the extension is absent. An absent key is not an archive."""
    ledger = ctx.values.get(LEDGER)
    if not isinstance(ledger, Mapping) or "archive" not in ledger:
        return None
    archive = ledger.get("archive")
    return archive if isinstance(archive, list) else []


def archived_rows_from_evidence(ctx: Context) -> tuple[list[dict[str, Any]], list[kw.Diagnostic]]:
    """Validated original rows from every archive batch. Any batch failure returns no rows (no partial archive)."""
    archive = archive_pointer(ctx)
    if not archive:
        return [], []
    found: list[kw.Diagnostic] = []
    loaded: list[dict[str, Any]] = []
    seen: list[str] = []
    live = {row.get("res_id") for row in ctx.rows}
    for index, batch in enumerate(archive):
        path = f"$.archive[{index}]"
        if not isinstance(batch, Mapping):
            found.append(kw.diag("archive_digest_mismatch", path, message="archive batch is not an object"))
            continue
        rows, envelope = read_archive_evidence(ctx, batch.get("evidence_ref"))
        if rows is None or not isinstance(envelope, dict):
            found.append(kw.diag("archive_evidence_unreadable", path + ".evidence_ref", message="archive evidence is missing or unreadable"))
            continue
        try:
            digest = kw.rows_digest(rows)
        except ValueError as error:
            found.append(kw.diag("archive_digest_mismatch", path, message=str(error)))
            continue
        ids = sorted((row["res_id"] for row in rows), key=str)
        listed = batch.get("res_ids")
        # res_ids in the pointer are the evidence ids in string order, the same order as the digest.
        ids_ok = isinstance(listed, list) and list(listed) == ids
        if (batch.get("count") != len(rows) or not ids_ok or batch.get("rows_sha256") != digest
                or not evidence_binds_digest(envelope, digest)):
            found.append(kw.diag("archive_digest_mismatch", path, message="archive count, res_ids, digest or evidence binding does not match"))
            continue
        for row in rows:
            if not isinstance(row, Mapping):
                found.append(kw.diag("archive_row_ineligible", path, message="archived row is not an object"))
                continue
            res_id = row.get("res_id")
            if res_id in live or res_id in seen:
                found.append(kw.diag("archive_res_id_reused", path, res_id, "archived res_id is in rows or in another batch"))
            elif not archive_row_eligible(ctx, row):
                found.append(kw.diag("archive_row_ineligible", path, res_id, "archived row does not meet A-3"))
            else:
                loaded.append(dict(row))
            if isinstance(res_id, str):
                seen.append(res_id)
    if found:
        return [], found
    if cleanup_auth_blocks_archive(ctx, ctx.rows):
        found.append(kw.diag("archive_blocked_by_cleanup_auth", "$.archive", message="unconsumed cleanup_task_resources AUTH is bound to the current rows digest"))
        return [], found
    return loaded, found


def archive_base_unchanged(ctx: Context, archive: list[Any]) -> list[kw.Diagnostic]:
    ref = getattr(ctx.args, "archive_base", None)
    if not ref:
        return []
    if ctx.path is None:
        return [kw.diag("archive_not_append_only", "$.archive", message="assignment path is unknown")]
    relative = ctx.path.relative_to(ctx.project_root).as_posix()
    git_dir = Path(ctx.args.git_dir or ctx.project_root)
    text = git_show(git_dir, ref, relative)
    if text is None:
        return [kw.diag("archive_not_append_only", "$.archive", message=f"assignment at {ref} is unreadable")]
    envelope, _codes = envelope_from_text(text, f"{ref}:{relative}", limits=ctx.limits())
    # A readable assignment with no archive key is an empty base. A blob that is not one envelope object is not.
    if not isinstance(envelope, Mapping):
        return [kw.diag("archive_not_append_only", "$.archive", message=f"envelope at {ref} is unreadable")]
    extensions = envelope.get("extensions") if isinstance(envelope.get("extensions"), Mapping) else {}
    base_ledger = extensions.get(LEDGER) if isinstance(extensions.get(LEDGER), Mapping) else {}
    base = base_ledger.get("archive") if isinstance(base_ledger, Mapping) and "archive" in base_ledger else []
    if not isinstance(base, list) or archive[:len(base)] != base:
        return [kw.diag("archive_not_append_only", "$.archive", message="existing archive batches changed or were removed")]
    prior = {res_id for batch in base if isinstance(batch, Mapping) for res_id in (batch.get("res_ids") or [])}
    later = {res_id for batch in archive[len(base):] if isinstance(batch, Mapping) for res_id in (batch.get("res_ids") or [])}
    live = {row.get("res_id") for row in ctx.rows}
    if prior & later or prior & live:
        return [kw.diag("archive_not_append_only", "$.archive", message="an archived res_id was reused after the archive base")]
    return []


def archive_recompute(ctx: Context) -> list[kw.Diagnostic]:
    """Consistency and closeout archive recompute (phase doc 3.4 (3)).

    No archive key and no ``--archive-base`` means there is no archive to recompute.
    With ``--archive-base`` set, a missing key is an empty archive and is still compared, so deleting the key cannot skip the append-only check.
    """
    archive = archive_pointer(ctx)
    if archive is None:
        if not getattr(ctx.args, "archive_base", None):
            return []
        return archive_base_unchanged(ctx, [])
    _rows, found = archived_rows_from_evidence(ctx)
    found.extend(archive_base_unchanged(ctx, archive))
    return found


def checked_out_branch(git_dir: Path) -> str | None:
    """Branch checked out in a worktree at ``git_dir``.

    ``git rev-parse --is-inside-work-tree`` must print ``true``. A bare repository and a
    common ``.git`` directory still have a symbolic HEAD, but no branch is checked out there
    (PR #37 Codex P2). Detached HEAD prints ``HEAD``. An empty name, a failed probe, or that
    literal is not a branch.
    """
    code, inside = run(["git", "-C", str(git_dir), "rev-parse", "--is-inside-work-tree"])
    if code != 0 or inside.strip() != "true":
        return None
    code, out = run(["git", "-C", str(git_dir), "rev-parse", "--abbrev-ref", "HEAD"])
    name = out.strip()
    if code != 0 or not name or name == "HEAD" or "\n" in name:
        return None
    return name


def pr_ref_number_present(row: Mapping[str, Any]) -> bool:
    """True only when ``pr_ref.number`` is an int and not a bool.

    ``bool`` is a subclass of ``int``. A bool must not count as a written PR number.
    """
    pr = row.get("pr_ref")
    if not isinstance(pr, Mapping):
        return False
    number = pr.get("number")
    return isinstance(number, int) and not isinstance(number, bool)


def awaiting_pr_number_on_this_branch(row: Mapping[str, Any], git_dir: Path) -> bool:
    """G33-B: the whole ``pr_ref`` key is absent, and this row's locator ref is the checked-out branch.

    ``pr_ref: null``, a missing ``number``, or ``number`` that is not an int (including ``None`` and bool) do not qualify.
    Those stay ``row_unresolved_field`` when they reach this layer. Schema still rejects a present invalid object first.
    """
    if "pr_ref" in row:
        return False
    split = split_locator(row.get("locator"))
    if split is None:
        return False
    return split[1] == checked_out_branch(git_dir)


def mode_consistency(ctx: Context, as_of: datetime) -> dict[str, Any]:
    if ctx.path is None:
        ctx.diagnostics.append(kw.diag("record_unreadable", f"$.{ctx.args.assignment_id}", message="assignment file not found"))
        return {}
    section = ledger_section(ctx.path.read_text(encoding="utf-8"))
    if section is None:
        ctx.diagnostics.append(kw.diag("ledger_table_mismatch", "## Resource Ledger", message="section missing"))
        return {}
    prose, header, body = parse_table(section)
    omitted = declared_omitted(prose)
    if not header or "res_id" not in header:
        ctx.diagnostics.append(kw.diag("ledger_table_mismatch", "## Resource Ledger", message="no table with a res_id column"))
        return {}
    table_rows = {}
    for cells in body:
        record = dict(zip(header, cells))
        if len(cells) != len(header):
            ctx.diagnostics.append(kw.diag("ledger_table_mismatch", "## Resource Ledger", record.get("res_id"), "row has a different number of cells"))
        table_rows[cell_value(record.get("res_id", ""))] = record
    envelope_rows = {row.get("res_id"): row for row in ctx.rows}
    wdoc = is_wdoc(ctx)
    for res_id in sorted(set(table_rows) ^ set(envelope_rows), key=str):
        ctx.diagnostics.append(kw.diag("ledger_table_mismatch", "## Resource Ledger", res_id, "row only in one of table / envelope"))
    for res_id in sorted(set(table_rows) & set(envelope_rows), key=str):
        row, cells = envelope_rows[res_id], table_rows[res_id]
        for column in header:
            if column == "res_id":
                continue
            if column == "state" and wdoc and cell_value(cells.get(column, "")) == "released (derived)" and row.get("state") == "live":
                continue  # W-DOC section 3.2: the derived view shows released (derived); the envelope stays live
            if cell_value(cells.get(column, "")) != envelope_display(row.get(column), column):
                ctx.diagnostics.append(kw.diag("ledger_table_mismatch", f"## Resource Ledger[{res_id}].{column}", res_id,
                                               f"table {cells.get(column)!r} != envelope {envelope_display(row.get(column), column)!r}"))
    git_dir = Path(ctx.args.git_dir or ctx.project_root)
    for row in ctx.rows:
        # FIX-1 (R2S5-03 / S5-Q-03 / R2S6-07): a non-terminal pr_merge branch row must carry pr_ref (at least the PR
        # number, written inside the PR). Terminal released / transferred rows are not re-checked: RES-3..RES-7 were
        # released in R1, before the R2 "T0 registration incl. pr_ref" rule (known limitation, FIX-1 evidence).
        # G33-B: the whole key absent on the checked-out branch is info KOS3125 (exit 0), not KOS3102.
        # Any other live pr_merge branch row that still has no integer number stays KOS3102.
        if wdoc and isinstance(row.get("pr_ref"), Mapping):
            continue  # W-DOC section 3.1: under w-doc-1 number / head_sha / merge_commit may be omitted (derived by query)
        if row.get("kind") == "branch" and row.get("release_trigger") == "pr_merge" and row.get("state") not in ("released", "transferred") \
                and not pr_ref_number_present(row):
            if awaiting_pr_number_on_this_branch(row, git_dir):
                ctx.diagnostics.append(kw.diag("pr_ref_awaiting_number", f"$.rows[{row.get('res_id')}].pr_ref", row.get("res_id"),
                                               "current branch first commit has not written pr_ref"))
            else:
                ctx.diagnostics.append(kw.diag("row_unresolved_field", f"$.rows[{row.get('res_id')}].pr_ref", row.get("res_id"),
                                               "pr_merge branch row without pr_ref.number"))
    used = sorted({key for row in ctx.rows for key, value in row.items() if value is not None})
    for key in used:
        if key not in header and key not in omitted:
            ctx.diagnostics.append(kw.diag("ledger_column_undeclared", f"## Resource Ledger.{key}", None,
                                           "non-null envelope field has no column and is not declared omitted"))
    ctx.diagnostics.extend(archive_recompute(ctx))
    return {"columns": header, "declared_omitted": sorted(omitted), "rows_compared": len(set(table_rows) & set(envelope_rows))}


# --------------------------------------------------------------------------
# --digest / --size
# --------------------------------------------------------------------------
def git_show(git_dir: Path, rev: str, path: str) -> str | None:
    code, out = run(["git", "-C", str(git_dir), "show", f"{rev}:{path}"])
    return out if code == 0 else None


def mode_digest(ctx: Context, as_of: datetime) -> dict[str, Any]:
    source = "records"
    ledger = None
    if ctx.args.at_commit:
        if ctx.path is None:
            ctx.diagnostics.append(kw.diag("record_unreadable", f"$.{ctx.args.assignment_id}", message="assignment file not found"))
            return {}
        relative = ctx.path.relative_to(ctx.project_root).as_posix()
        text = git_show(Path(ctx.args.git_dir or ctx.project_root), ctx.args.at_commit, relative)
        envelope, _codes = envelope_from_text(text, f"{ctx.args.at_commit}:{relative}", limits=ctx.limits()) if text is not None else (None, [])
        if not isinstance(envelope, dict):
            ctx.diagnostics.append(kw.diag("record_unreadable", f"{ctx.args.at_commit}:{relative}", message="no readable kos-record envelope"))
            return {}
        ledger = (envelope.get("extensions") or {}).get(LEDGER) if isinstance(envelope.get("extensions"), Mapping) else None
        source = f"git show {ctx.args.at_commit}:{relative}"
    else:
        extensions = ctx.assignment.get("extensions") if isinstance(ctx.assignment.get("extensions"), Mapping) else {}
        ledger = extensions.get(LEDGER)
    if not isinstance(ledger, Mapping):
        ctx.diagnostics.append(kw.diag("ledger_missing", "$.extensions['kos.resource-ledger']"))
        return {}
    version = ledger.get("version")
    if version != kw.SUPPORTED_VERSION and not (version == kw.PROPOSED_VERSION and ctx.args.accept_proposed):
        ctx.diagnostics.append(kw.diag("extension_version_unsupported", "$.extensions['kos.resource-ledger'].version", message=f"version {version!r}"))
        return {}
    if version == kw.PROPOSED_VERSION:
        ctx.non_authoritative = True
    try:
        digest = kw.rows_digest(ledger.get("rows"))
    except ValueError as error:
        ctx.diagnostics.append(kw.diag("extension_schema_invalid", "$.extensions['kos.resource-ledger'].rows", message=str(error)))
        return {}
    return {"digest": {"algorithm": "sha256 over canonical rows (phase doc section 3.3)", "sha256": digest,
                       "rows": len(ledger.get("rows")), "source": source, "version": version}}


def mode_size(ctx: Context, as_of: datetime) -> dict[str, Any]:
    if ctx.path is None:
        ctx.diagnostics.append(kw.diag("record_unreadable", f"$.{ctx.args.assignment_id}", message="assignment file not found"))
        return {}
    # FIX-2 R2S4-05: the payload of the single kos-record fence (shared extraction); none or several is unreadable
    result = kw.extract_kos_record(ctx.path.read_text(encoding="utf-8"), limits=dict(ctx.limits(), max_envelope_bytes=1 << 62))
    if result.payload is None or result.fences != 1:
        ctx.diagnostics.append(kw.diag("record_unreadable", f"$.{ctx.args.assignment_id}", message=f"{result.code or 'no'} kos-record envelope"))
        return {}
    size = len(result.payload.encode("utf-8"))
    limit = ctx.limits().get("max_envelope_bytes", kw.DEFAULT_LIMITS["max_envelope_bytes"])
    if size * 4 >= limit * 3:
        ctx.diagnostics.append(kw.diag("envelope_size_budget", f"$.{ctx.args.assignment_id}", None, f"{size} bytes >= 75% of {limit}"))
    return {"size": {"envelope_bytes": size, "max_envelope_bytes": limit, "budget_bytes": (limit * 3 + 3) // 4}}


# --------------------------------------------------------------------------
# --timeliness (T2 / T3)
# --------------------------------------------------------------------------
def mode_timeliness(ctx: Context, as_of: datetime) -> dict[str, Any]:
    data, found = read_json_file(ctx.args.events)
    ctx.diagnostics.extend(found)
    if data is None and not found:
        raise UsageError("--timeliness needs --events FILE")
    events = data.get("events") if isinstance(data, Mapping) else None
    if not isinstance(events, list):
        ctx.diagnostics.append(kw.diag("observation_input_invalid", "$events", message="needs an events list"))
        return {}
    parsed = []
    wdoc = is_wdoc(ctx)
    for index, event in enumerate(events):
        kind = event.get("kind") if isinstance(event, Mapping) else None
        if kind not in ("deletion", "writeback_merge", "pr_merge", "reconcile") and not (wdoc and kind == "branch_absent"):
            ctx.diagnostics.append(kw.diag("observation_input_invalid", f"$events[{index}]", message="unknown kind"))
            continue
        moment = _dt(event.get("at"))
        observed = _dt(event.get("observed_at"))
        if moment is None and not (kind == "deletion" and event.get("at") is None and observed is not None):
            ctx.diagnostics.append(kw.diag("observation_input_invalid", f"$events[{index}].at", message="not a date-time"))
            continue
        if wdoc and not wdoc_events_valid(ctx, index, event, kind, moment):
            continue
        parsed.append((kind, event, moment, observed))
    if wdoc:
        checks = wdoc_absent_bound(ctx, parsed)
        if checks is not None:
            return finish_timeliness(ctx, {"timeliness": wdoc_timeliness(ctx, as_of, checks)})
        return {}
    checks = []
    for kind, event, moment, observed in parsed:
        if kind == "deletion":
            res_id = event.get("res_id")
            base = moment if moment is not None else observed
            if moment is None:
                ctx.diagnostics.append(kw.diag("deletion_time_unknown", f"$events[deletion {res_id}]", res_id, "deadline counted from the observation time"))
            writebacks = [m for k, e, m, _o in parsed if k == "writeback_merge" and e.get("res_id") == res_id and m is not None and m >= base]
            done = min(writebacks) if writebacks else None
            deadline = base + DAY
            overdue = (done > deadline) if done else (as_of > deadline)
            checks.append({"rule": "T2", "res_id": res_id, "from": base.isoformat(), "deadline": deadline.isoformat(),
                           "done": done.isoformat() if done else None, "overdue": overdue})
            if overdue:
                ctx.diagnostics.append(kw.diag("carrier_writeback_overdue", f"$events[deletion {res_id}]", res_id))
        elif kind == "pr_merge":
            pr = event.get("pr")
            reconciles = [m for k, _e, m, _o in parsed if k == "reconcile" and m is not None and m >= moment]
            done = min(reconciles) if reconciles else None
            deadline = moment + DAY
            overdue = (done > deadline) if done else (as_of > deadline)
            checks.append({"rule": "T3", "pr": pr, "from": moment.isoformat(), "deadline": deadline.isoformat(),
                           "done": done.isoformat() if done else None, "overdue": overdue})
            if overdue:
                ctx.diagnostics.append(kw.diag("reconcile_overdue", f"$events[pr_merge {pr}]"))
    return finish_timeliness(ctx, {"timeliness": checks})


def finish_timeliness(ctx: Context, payload: dict[str, Any]) -> dict[str, Any]:
    archived, archive_found = archived_rows_from_evidence(ctx)
    if not archive_found:
        ids = [row.get("res_id") for row in archived if isinstance(row.get("res_id"), str)]
        if ids:
            payload["archive_res_ids"] = ids
    return payload


# --------------------------------------------------------------------------
# --registration (T0, local git only)
# --------------------------------------------------------------------------
def envelope_from_text(text: str, label: str, limits: Mapping[str, int] | None = None) -> tuple[dict[str, Any] | None, list[str]]:
    """The kos-record envelope of a Markdown blob, extracted by ``kw.extract_kos_record`` (the public line-by-line
    extraction equivalent to ``kos_validate.py``'s; FIX-2 R2F1-08: no private validator function is called). Returns
    ``(envelope, codes)``: ``envelope`` is ``None`` unless exactly one readable envelope exists (unclosed, repeated,
    missing, malformed, not an object, too large or too deep); ``codes`` lists the validator codes (e.g. KOS2111 /
    KOS2112). FIX-1 R2S4-05 (klc part); ``label`` is kept for callers.

    The document-size check uses the passed Profile ``max_document_bytes`` (phase doc 3.4 (6)); a missing key falls back
    to ``DEFAULT_LIMITS``."""
    merged = dict(kw.DEFAULT_LIMITS, **(limits or {}))
    if len(text.encode("utf-8")) > merged["max_document_bytes"]:
        return None, ["KOS2108"]
    result = kw.extract_kos_record(text, limits=limits)
    return (result.envelope if result.ok else None), ([result.code] if result.code else [])


def path_in_tree(git_dir: Path, rev: str, path: str) -> bool | None:
    """``True`` / ``False`` when ``git ls-tree --full-tree`` (root-relative, independent of ``--git-dir``) proves the path is
    present / absent in ``rev``; ``None`` when git fails (FIX-1 R2S4-01)."""
    code, out = run(["git", "-C", str(git_dir), "ls-tree", "--full-tree", "--name-only", rev, "--", path])
    if code != 0:
        return None
    return bool(out.strip())


def ledger_rows_at(git_dir: Path, rev: str, path: str, limits: Mapping[str, int] | None = None) -> dict[str, dict[str, Any]] | None:
    text = git_show(git_dir, rev, path)
    if text is None:
        # fail closed (S3-Q-02 / R2S3-06; AUTH-KOS-WORKSPACE-001-R2-S4-LEDGER-FIX): no rows only when git ls-tree proves the
        # path is absent from that commit's tree; any other failure is unreadable (None). FIX-1 R2S4-01: --full-tree.
        return {} if path_in_tree(git_dir, rev, path) is False else None
    # FIX-1 R2S4-05: the file exists, so an unclosed, repeated or missing envelope is unreadable (never "no rows")
    envelope, _codes = envelope_from_text(text, f"{rev}:{path}", limits=limits)
    if envelope is None:
        return None
    ledger = (envelope.get("extensions") or {}).get(LEDGER) if isinstance(envelope.get("extensions"), Mapping) else None
    rows = ledger.get("rows") if isinstance(ledger, Mapping) else []
    if not isinstance(rows, list):
        return None
    return {row["res_id"]: row for row in rows if isinstance(row, Mapping) and isinstance(row.get("res_id"), str)}


def resolve_ref(git_dir: Path, ref: str) -> str | None:
    code, out = run(["git", "-C", str(git_dir), "rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}"])
    return out.strip() if code == 0 and kw.SHA40.match(out.strip()) else None


def default_branch(ctx: Context, git_dir: Path) -> str:
    """FIX-1 S6-Q-05: without ``--default-branch`` the remote-tracking ``<remote>/main`` is used (falling back to the local
    ``main`` only when no remote-tracking ref exists, e.g. a repository without a remote). A local default branch that
    differs from its remote-tracking ref is a usage error (64), so a stale local branch never silently passes."""
    remote = ctx.args.remote
    given = ctx.args.default_branch
    if given is None:
        if resolve_ref(git_dir, f"refs/remotes/{remote}/main") is not None:
            return f"{remote}/main"
        given = "main"
    if not given.startswith(f"{remote}/") and resolve_ref(git_dir, f"refs/heads/{given}") is not None:
        tracking = resolve_ref(git_dir, f"refs/remotes/{remote}/{given}")
        if tracking is not None and tracking != resolve_ref(git_dir, f"refs/heads/{given}"):
            raise UsageError(f"local {given} differs from {remote}/{given}; pass --default-branch {remote}/{given} or update {given}")
    return given


def mode_registration(ctx: Context, as_of: datetime) -> dict[str, Any]:
    git_dir = Path(ctx.args.git_dir or ctx.project_root)
    if ctx.path is None:
        ctx.diagnostics.append(kw.diag("record_unreadable", f"$.{ctx.args.assignment_id}", message="assignment file not found"))
        return {}
    path = ctx.args.assignment_path or ctx.path.relative_to(ctx.project_root).as_posix()
    default = default_branch(ctx, git_dir)
    result: dict[str, Any] = {"default_branch": default}
    code, history = run(["git", "-C", str(git_dir), "rev-list", "--first-parent", "--reverse", default])
    if code != 0:
        ctx.diagnostics.append(kw.diag("tool_unavailable", "$git", message=kw.PREFIX_TOOL_UNAVAILABLE + f"git rev-list {default} failed"))
        # FIX-1 R2S4-06 (klc part): no git / rev-list failure must not end as exit 1; the history is unreadable
        ctx.diagnostics.append(kw.diag("record_unreadable", f"{default}:{path}", message="default-branch history not readable"))
        return result
    introduced: dict[str, tuple[str, Any, Any]] = {}
    rewrites: list[dict[str, Any]] = []
    present_somewhere = False
    for commit in history.split():
        rows = ledger_rows_at(git_dir, commit, path, limits=ctx.limits())
        if rows is None:
            ctx.diagnostics.append(kw.diag("record_unreadable", f"{commit}:{path}", message="envelope not readable"))
            present_somewhere = True
            continue
        if rows or path_in_tree(git_dir, commit, path):
            present_somewhere = True
        for res_id, row in rows.items():
            if res_id not in introduced:
                introduced[res_id] = (commit, row.get("created_at"), row.get("created_at_source"))
            elif (row.get("created_at"), row.get("created_at_source")) != introduced[res_id][1:]:
                # reported once per change (then compared against the new value)
                ctx.diagnostics.append(kw.diag("registration_rewritten", f"{commit}:{path}", res_id,
                                               f"created_at / created_at_source changed after {introduced[res_id][0]}"))
                rewrites.append({"res_id": res_id, "commit": commit, "from": introduced[res_id][1], "to": row.get("created_at")})
                introduced[res_id] = (commit, row.get("created_at"), row.get("created_at_source"))
    if not present_somewhere:
        # FIX-1 R2S4-01: the Assignment path is absent from every default-branch commit (wrong --assignment-path or
        # --git-dir): unreadable, never "0 rows, pass"
        ctx.diagnostics.append(kw.diag("record_unreadable", f"{default}:{path}", message="path absent from the whole default-branch history"))
    result["rows_on_default"] = len(introduced)
    result["rewrites"] = rewrites
    if ctx.args.branch:
        branch = ctx.args.branch
        branch_ref = ctx.args.branch_ref
        if branch_ref is None and branch.startswith(f"{ctx.args.remote}/"):
            # FIX-1 S5-Q-08: a remote-tracking name derives the locator ref; anything else ambiguous is a usage error
            if resolve_ref(git_dir, f"refs/remotes/{branch}") is None:
                raise UsageError(f"--branch {branch} looks remote-tracking but refs/remotes/{branch} does not resolve; pass --branch-ref")
            branch_ref = branch[len(ctx.args.remote) + 1:]
        code, base = run(["git", "-C", str(git_dir), "merge-base", default, branch])
        code2, commits = run(["git", "-C", str(git_dir), "rev-list", "--first-parent", "--reverse", f"{base.strip()}..{branch}"])
        if code != 0 or code2 != 0:
            ctx.diagnostics.append(kw.diag("tool_unavailable", "$git", message=kw.PREFIX_TOOL_UNAVAILABLE + f"merge-base / rev-list for {branch} failed"))
            ctx.diagnostics.append(kw.diag("record_unreadable", f"{branch}:{path}", message="branch history not readable"))  # FIX-1 R2S4-06
            return result
        first = commits.split()[0] if commits.split() else None
        locator = f"{ctx.args.remote}:{branch_ref or branch}"
        if first is None:  # nothing committed after the merge-base yet: T0 is not yet due
            result.update({"branch": branch, "merge_base": base.strip(), "first_commit": None, "locator": locator, "registered_in_first_commit": None})
            return result
        head_rows = ledger_rows_at(git_dir, branch, path, limits=ctx.limits())
        first_rows = ledger_rows_at(git_dir, first, path, limits=ctx.limits())
        if head_rows is None or first_rows is None:
            # FIX-1 R2S4-01: None is unreadable, never "no rows"
            for rev, rows in ((branch, head_rows), (first, first_rows)):
                if rows is None:
                    ctx.diagnostics.append(kw.diag("record_unreadable", f"{rev}:{path}", message="envelope not readable"))
            result.update({"branch": branch, "merge_base": base.strip(), "first_commit": first, "locator": locator, "registered_in_first_commit": None})
            return result
        res_id = next((rid for rid, row in head_rows.items() if row.get("locator") == locator), None)
        registered = any(row.get("locator") == locator for row in first_rows.values())
        result.update({"branch": branch, "merge_base": base.strip(), "first_commit": first, "locator": locator, "registered_in_first_commit": registered})
        prefix = carrier_prefix(ctx) if is_wdoc(ctx) else None
        if not registered and prefix is not None and res_id is None and (branch_ref or branch).startswith(prefix):
            # W-DOC section 3.5 T0: work PR and exception-list PR heads under carrier_prefix are not registered
            result["carrier_branch_unregistered"] = True
        elif not registered:
            ctx.diagnostics.append(kw.diag("registered_late", f"{first}:{path}", res_id, f"first commit of {branch} does not register {locator}"))
        result["branch_rewrites"] = branch_rewrites(ctx, git_dir, path, base.strip(), commits.split())
    return result


def branch_rewrites(ctx: Context, git_dir: Path, path: str, merge_base: str, commits: list[str]) -> list[dict[str, Any]]:
    """FIX-2 FIX1-Q-07 / S7-Q-05 / S8-Q-02: every ``created_at`` / ``created_at_source`` change inside the branch
    (merge-base first, then each first-parent commit), reported only (no token, the exit code is unchanged). Each change
    is classified ``t0_correction`` when it is the only change of a row registered inside the branch and goes from
    ``executor_clock`` to ``platform_event`` (the single T0 correction of section 4.3); every other change is
    ``rewrite``. A commit whose envelope cannot be read is ``record_unreadable`` (exit 2)."""
    base_rows = ledger_rows_at(git_dir, merge_base, path, limits=ctx.limits())
    if base_rows is None:
        ctx.diagnostics.append(kw.diag("record_unreadable", f"{merge_base}:{path}", message="envelope not readable"))
        return []
    seen = {res_id: (row.get("created_at"), row.get("created_at_source")) for res_id, row in base_rows.items()}
    changes: list[dict[str, Any]] = []
    for commit in commits:
        rows = ledger_rows_at(git_dir, commit, path, limits=ctx.limits())
        if rows is None:
            ctx.diagnostics.append(kw.diag("record_unreadable", f"{commit}:{path}", message="envelope not readable"))
            continue
        for res_id, row in rows.items():
            value = (row.get("created_at"), row.get("created_at_source"))
            if res_id in seen and value != seen[res_id]:
                changes.append({"res_id": res_id, "commit": commit, "from": seen[res_id][0], "to": value[0],
                                "from_source": seen[res_id][1], "to_source": value[1]})
            seen[res_id] = value
    for change in changes:
        same_row = [item for item in changes if item["res_id"] == change["res_id"]]
        single_t0 = (len(same_row) == 1 and change["res_id"] not in base_rows
                     and (change["from_source"], change["to_source"]) == ("executor_clock", "platform_event"))
        change["classification"] = "t0_correction" if single_t0 else "rewrite"
    return changes


# --------------------------------------------------------------------------
# --branch-delete-check (section 4.2; never deletes)
# --------------------------------------------------------------------------
class InjectedObserver(kw.Observer):
    """Observations from a JSON file: {"remote_url": str|null, "repository": [status, body], "branch": [...],
    "branch_rules": [...], "pull": [...], "ls_remote": str|null}."""

    def __init__(self, data: Mapping[str, Any]) -> None:
        self.data = data

    def _pair(self, key: str) -> tuple[int, Any]:
        value = self.data.get(key)
        if isinstance(value, list) and len(value) == 2 and isinstance(value[0], int):
            return value[0], value[1]
        return 0, None

    def remote_url(self, remote: str) -> str | None:
        return self.data.get("remote_url")

    def repository(self, owner: str, repo: str) -> tuple[int, Any]:
        return self._pair("repository")

    def branch(self, owner: str, repo: str, branch: str) -> tuple[int, Any]:
        return self._pair("branch")

    def branch_rules(self, owner: str, repo: str, branch: str) -> tuple[int, Any]:
        return self._pair("branch_rules")

    def pull(self, owner: str, repo: str, number: int) -> tuple[int, Any]:
        return self._pair("pull")

    def ls_remote(self, remote: str, ref: str) -> str | None:
        return self.data.get("ls_remote")


RAW_BODY_BASIS = "sha256 of the gh api --include response body as received (UTF-8 text after the header block, before JSON parsing)"
RAW_BODY_UNAVAILABLE = "unavailable: injected observations carry parsed JSON bodies, not the response bytes"


def raw_body_sha256(output: str) -> str:
    """FIX-2 ([S7R] (b)): sha256 of the response body text after ``subprocess.run(..., text=True)``.

    The hashed input is that decoded text, not the platform's raw bytes. The slice is the text after the first blank line.
    It is not re-serialised as JSON."""
    match = re.search(r"\r?\n\r?\n", output)
    body = output[match.end():] if match else ""
    return hashlib.sha256(body.encode("utf-8")).hexdigest()


def parse_gh_include(output: str) -> tuple[int, Any]:
    """Parse ``gh api --include`` output: status line, headers, blank line, JSON body."""
    text = output.replace("\r\n", "\n")
    head, _sep, body = text.partition("\n\n")
    match = re.match(r"^HTTP/[0-9.]+ ([0-9]{3})", head)
    if not match:
        return 0, None
    try:
        return int(match.group(1)), json.loads(body) if body.strip() else None
    except ValueError:
        return int(match.group(1)), None


class LiveObserver(kw.Observer):
    """Read-only GETs through ``gh api`` and ``git``; nothing is written."""

    def __init__(self, cwd: Path, runner: Callable[[list[str], Path | None], tuple[int, str]] = run) -> None:
        self.cwd, self.runner = cwd, runner
        self.raw_sha256: dict[str, str] = {}
        self.last_raw_sha256 = RAW_BODY_UNAVAILABLE

    def _get(self, path: str) -> tuple[int, Any]:
        _code, out = self.runner(["gh", "api", "--include", "-H", "Accept: application/vnd.github+json", path], self.cwd)
        self.raw_sha256[path] = self.last_raw_sha256 = raw_body_sha256(out)
        return parse_gh_include(out)

    def remote_url(self, remote: str) -> str | None:
        code, out = self.runner(["git", "remote", "get-url", remote], self.cwd)
        return out.strip() if code == 0 else None

    def repository(self, owner: str, repo: str) -> tuple[int, Any]:
        return self._get(f"repos/{owner}/{repo}")

    def branch(self, owner: str, repo: str, branch: str) -> tuple[int, Any]:
        return self._get(f"repos/{owner}/{repo}/branches/{quote(branch, safe='/')}")

    def branch_rules(self, owner: str, repo: str, branch: str) -> tuple[int, Any]:
        return self._get(f"repos/{owner}/{repo}/rules/branches/{quote(branch, safe='/')}")

    def pull(self, owner: str, repo: str, number: int) -> tuple[int, Any]:
        return self._get(f"repos/{owner}/{repo}/pulls/{number}")

    def ls_remote(self, remote: str, ref: str) -> str | None:
        code, out = self.runner(["git", "ls-remote", remote, ref], self.cwd)
        if code != 0:
            return None
        parts = out.split()
        return parts[0] if parts and kw.SHA40.match(parts[0]) else ""

    # W-DOC section 5: carrier queries; every response body digest is kept in raw_sha256 like the GETs above.
    def pulls_page(self, owner: str, repo: str, base: str, page: int) -> tuple[int, Any]:
        return self._get(f"repos/{owner}/{repo}/pulls?state=all&base={quote(base, safe='')}&per_page={CARRIER_PER_PAGE}&page={page}")

    def pulls_by_head(self, owner: str, repo: str, ref: str) -> tuple[int, Any]:
        return self._get(f"repos/{owner}/{repo}/pulls?head={quote(owner + ':' + ref, safe='')}&state=open")

    def issue_events(self, owner: str, repo: str, number: int) -> tuple[int, Any]:
        return self._get(f"repos/{owner}/{repo}/issues/{number}/events?per_page=100")

    def branch_deletions(self, owner: str, repo: str, ref: str) -> tuple[int, Any]:
        return self._get(f"repos/{owner}/{repo}/activity?activity_type=branch_deletion&ref={quote('refs/heads/' + ref, safe='')}")


def predicate3_prior_token(observed: Mapping[str, Any]) -> str | None:
    """FIX-1 S3-Q-04: the predicate-3 token as decided before the N-1 item 3 override, recomputed at the call site from the
    values predicate 3 itself recorded (repository / branch status, default branch, protected). The override only fires
    on the exact plan-unavailable 403, so the rules GET contributes no token here. Same precedence as the evaluator:
    the highest exit code wins, the first one on ties. ``kos_workspace.py`` is not changed."""
    found: list[kw.Diagnostic] = []
    branch = observed.get("branch")
    if observed.get("repository_status") != 200:
        found.append(kw.diag("hosting_observation_unavailable", "$.predicates[3]"))
    elif observed.get("default_branch") == branch:
        found.append(kw.diag("default_or_protected_branch", "$.predicates[3]"))
    if observed.get("branch_status") != 200:
        found.append(kw.diag("hosting_observation_unavailable", "$.predicates[3]"))
    elif observed.get("protected") is not False:
        found.append(kw.diag("default_or_protected_branch", "$.predicates[3]"))
    blocking = [item for item in found if item.exit_code != kw.EXIT_PASS]
    return max(blocking, key=lambda item: item.exit_code).token if blocking else None


def mode_branch_delete_check(ctx: Context, as_of: datetime) -> dict[str, Any]:
    res_id = ctx.args.branch_delete_check
    ledger = ctx.values.get(LEDGER) or {}
    auth_id = ctx.args.auth
    if auth_id is None:
        listed = [ref for ref in ledger.get("authorization_refs", []) if
                  ((next((r for r in ctx.records if r.get("record_id") == ref), {}) or {}).get("authorization") or {}).get("action") == "delete_task_remote_branch"]
        if len(listed) != 1:
            ctx.diagnostics.append(kw.diag("authorization_slot_mismatch", "$.authorization_refs", res_id,
                                           "exactly one delete_task_remote_branch AUTH must be listed, or pass --auth"))
            return {}
        auth_id = listed[0]
    if ctx.args.observations:
        data, found = read_json_file(ctx.args.observations)
        ctx.diagnostics.extend(found)
        if found or not isinstance(data, Mapping):
            if not found:
                ctx.diagnostics.append(kw.diag("observation_input_invalid", "$observations", res_id, "must be an object"))
            return {}
        observer: kw.Observer = InjectedObserver(data)
    else:
        observer = LiveObserver(ctx.project_root)
    archived, archive_found = archived_rows_from_evidence(ctx)
    if archive_pointer(ctx) is not None:
        archive_found = list(archive_found)
        archive_found.extend(archive_base_unchanged(ctx, archive_pointer(ctx) or []))
        ctx.diagnostics.extend(archive_found)
    receipt = kw.evaluate_branch_delete_checked(ctx.records, ctx.assignment, auth_id, res_id, observer, as_of=as_of,
                                                accept_proposed=ctx.args.accept_proposed, ref=ctx.args.ref,
                                                archived_rows=archived)
    predicate3 = receipt["predicates"][2] if len(receipt.get("predicates", [])) > 2 else {}
    observed3 = predicate3.get("observed") if isinstance(predicate3.get("observed"), dict) else None
    if observed3 is not None and str(observed3.get("n1_item3", "")).startswith("failed"):
        # FIX-1 S3-Q-04: N-1 item 3 replaced the predicate-3 token; keep the original one (e.g. default_or_protected_branch)
        prior_token = predicate3_prior_token(observed3)
        if prior_token is not None and prior_token != predicate3.get("token"):
            observed3["prior_token"] = prior_token
            ctx.diagnostics.append(kw.diag(prior_token, "$.predicates[3]", res_id, "predicate-3 token before the N-1 item 3 override"))
    if observed3 is not None:
        # FIX-2 ([S7R] (b)): the raw response-body digests of the predicate-3 GETs next to the normalised bodies
        if isinstance(observer, LiveObserver):
            for key, digest in observer.raw_sha256.items():
                if "/rules/branches/" in key:
                    observed3["rules_body_raw_sha256"] = digest
                elif "/branches/" in key:
                    observed3["branch_body_raw_sha256"] = digest
                elif key.count("/") == 2:
                    observed3["repository_body_raw_sha256"] = digest
            observed3["raw_body_sha256_basis"] = RAW_BODY_BASIS
        else:
            observed3["raw_body_sha256"] = RAW_BODY_UNAVAILABLE
    ctx.non_authoritative |= receipt["non_authoritative"]
    ctx.diagnostics.extend(kw.receipt_diagnostics(receipt))
    if ctx.args.activity is not None or ctx.args.deleted_at is not None:
        if ctx.args.activity is None or ctx.args.deleted_at is None:
            raise UsageError("--activity and --deleted-at go together")
        deleted_at = parse_as_of(ctx.args.deleted_at)
        activities, found = read_json_file(ctx.args.activity)
        ctx.diagnostics.extend(found)
        row = next((item for item in ctx.rows if item.get("res_id") == res_id), {})
        head = ((row.get("pr_ref") or {}) if isinstance(row.get("pr_ref"), Mapping) else {}).get("head_sha")
        check = kw.verify_deletion_activity_since(activities, receipt["ref"], head, deleted_at)
        receipt["activity_check"] = check
        if check["status"] == "mismatch":
            ctx.diagnostics.append(kw.diag("remote_head_mismatch", "$.activity_check", res_id, "activity before != head_sha"))
        elif check["status"] == "unverifiable":
            ctx.diagnostics.append(kw.diag("hosting_observation_unavailable", "$.activity_check", res_id,
                                           "post-hoc SHA unverifiable: no branch_deletion record at or after the deletion time"))
    return {"branch_delete_receipt": receipt}


# --------------------------------------------------------------------------
# w-doc-1 carrier rules (KOS-WORKSPACE-002 W-DOC phase doc sections 2-5)
# --------------------------------------------------------------------------
CARRIER_PER_PAGE = 100
CARRIER_MAX_PAGES = 50
CARRIER_OBSERVATION_KEYS = ("carrier_pages", "pulls", "issue_events", "branch_deletions", "open_pulls")


def ledger_value(ctx: Context) -> Mapping[str, Any]:
    ledger = ctx.values.get(LEDGER)
    return ledger if isinstance(ledger, Mapping) else {}


def carrier_rules(ctx: Context) -> str:
    """The ledger-level rule set; a ledger without the key keeps the rules before W-DOC (``t1-t5``)."""
    return str(ledger_value(ctx).get("carrier_rules", kw.CARRIER_T1T5))


def is_wdoc(ctx: Context) -> bool:
    return carrier_rules(ctx) == kw.CARRIER_WDOC


def carrier_prefix(ctx: Context) -> str | None:
    """The w-doc-1 carrier prefix. The schema and the evaluator already require it under w-doc-1, so a run that reaches a
    handler has a valid prefix; ``None`` is a defensive fail-closed value (callers report it and exit 2)."""
    prefix = ledger_value(ctx).get("carrier_prefix")
    return prefix if isinstance(prefix, str) and len(prefix) >= 2 and prefix.endswith("/") else None


def _iso(moment: datetime | None) -> str | None:
    return moment.isoformat() if moment is not None else None


def _same_time(a: Any, b: Any) -> bool:
    if a is None or b is None:
        return a is None and b is None
    first, second = _dt(a), _dt(b)
    return first is not None and second is not None and first == second


class CarrierSource:
    """Read-only hosting answers for the w-doc-1 carrier checks. Every method returns ``(status, body, raw_sha256)``;
    ``raw_sha256`` is the digest of the response body text (``RAW_BODY_BASIS``), or ``RAW_BODY_UNAVAILABLE`` when the
    answer was injected as parsed JSON."""

    def pulls_page(self, page: int) -> tuple[int, Any, str]:
        raise NotImplementedError

    def pull(self, number: int) -> tuple[int, Any, str]:
        raise NotImplementedError

    def issue_events(self, number: int) -> tuple[int, Any, str]:
        raise NotImplementedError

    def branch_deletions(self, ref: str) -> tuple[int, Any, str]:
        raise NotImplementedError

    def open_pulls_for_head(self, ref: str) -> tuple[int, Any, str]:
        raise NotImplementedError


class LiveCarrierSource(CarrierSource):
    """The extended ``LiveObserver`` (``gh api --include`` GETs only, W-DOC phase doc section 4); the raw body digest of
    every response is taken from ``LiveObserver.raw_sha256``."""

    def __init__(self, cwd: Path, owner: str, repo: str, runner: Callable[[list[str], Path | None], tuple[int, str]] | None = None) -> None:
        self.observer = LiveObserver(cwd, runner or run)
        self.owner, self.repo = owner, repo

    def _with_digest(self, answer: tuple[int, Any]) -> tuple[int, Any, str]:
        return answer[0], answer[1], self.observer.last_raw_sha256

    def pulls_page(self, page: int) -> tuple[int, Any, str]:
        return self._with_digest(self.observer.pulls_page(self.owner, self.repo, "main", page))

    def pull(self, number: int) -> tuple[int, Any, str]:
        return self._with_digest(self.observer.pull(self.owner, self.repo, number))

    def issue_events(self, number: int) -> tuple[int, Any, str]:
        return self._with_digest(self.observer.issue_events(self.owner, self.repo, number))

    def branch_deletions(self, ref: str) -> tuple[int, Any, str]:
        return self._with_digest(self.observer.branch_deletions(self.owner, self.repo, ref))

    def open_pulls_for_head(self, ref: str) -> tuple[int, Any, str]:
        return self._with_digest(self.observer.pulls_by_head(self.owner, self.repo, ref))


class InjectedCarrierSource(CarrierSource):
    """Offline input (``--observations``): ``carrier_pages`` (list of answers, in page order), ``pulls``, ``issue_events``,
    ``branch_deletions`` and ``open_pulls`` (objects keyed by PR number or head ref). An answer is ``[status, body]`` or
    ``[status, null, "<raw response body text>"]``; a missing answer counts as a failed query."""

    def __init__(self, data: Mapping[str, Any]) -> None:
        self.data = data

    @staticmethod
    def _answer(value: Any) -> tuple[int, Any, str]:
        if isinstance(value, list) and len(value) == 3 and isinstance(value[0], int) and isinstance(value[2], str):
            try:
                return value[0], json.loads(value[2]), hashlib.sha256(value[2].encode("utf-8")).hexdigest()
            except ValueError:
                return value[0], None, hashlib.sha256(value[2].encode("utf-8")).hexdigest()
        if isinstance(value, list) and len(value) == 2 and isinstance(value[0], int):
            return value[0], value[1], RAW_BODY_UNAVAILABLE
        return 0, None, RAW_BODY_UNAVAILABLE

    def _keyed(self, name: str, key: Any) -> tuple[int, Any, str]:
        table = self.data.get(name)
        return self._answer(table.get(str(key)) if isinstance(table, Mapping) else None)

    def pulls_page(self, page: int) -> tuple[int, Any, str]:
        pages = self.data.get("carrier_pages")
        if not isinstance(pages, list):
            return 0, None, RAW_BODY_UNAVAILABLE
        if page > len(pages):
            return 200, [], RAW_BODY_UNAVAILABLE
        return self._answer(pages[page - 1])

    def page_count(self) -> int | None:
        pages = self.data.get("carrier_pages")
        return len(pages) if isinstance(pages, list) else None

    def pull(self, number: int) -> tuple[int, Any, str]:
        return self._keyed("pulls", number)

    def issue_events(self, number: int) -> tuple[int, Any, str]:
        return self._keyed("issue_events", number)

    def branch_deletions(self, ref: str) -> tuple[int, Any, str]:
        return self._keyed("branch_deletions", ref)

    def open_pulls_for_head(self, ref: str) -> tuple[int, Any, str]:
        return self._keyed("open_pulls", ref)


class CarrierUnavailable(Exception):
    """A hosting answer needed by a w-doc-1 check is missing or failed (hosting_observation_unavailable, exit 2)."""


def repository_of(ctx: Context) -> tuple[str, str] | None:
    given = getattr(ctx.args, "repository", None)
    text = given
    if text is None:
        code, out = run(["git", "remote", "get-url", ctx.args.remote], ctx.project_root)
        normalized = kw.normalize_remote_url(out.strip()) if code == 0 else None
        text = normalized.split("/", 1)[1] if normalized and normalized.count("/") == 2 else None
    if not isinstance(text, str) or text.count("/") != 1 or not all(text.split("/")):
        return None
    owner, repo = text.split("/")
    return owner, repo


def carrier_source(ctx: Context, observations: Any) -> CarrierSource | None:
    """Offline when ``--observations`` carries ``carrier_pages``; otherwise the live read-only source (the default)."""
    if isinstance(observations, Mapping) and any(key in observations for key in CARRIER_OBSERVATION_KEYS):
        return InjectedCarrierSource(observations)
    repository = repository_of(ctx)
    if repository is None:
        ctx.diagnostics.append(kw.diag("hosting_observation_unavailable", "$carrier.repository",
                                       message="owner/repo not resolvable (pass --repository OWNER/REPO)"))
        return None
    return LiveCarrierSource(ctx.project_root, *repository)


def enumerate_carriers(ctx: Context, source: CarrierSource, prefix: str) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """W-DOC phase doc section 4: paginated GET pulls?state=all&base=main, filtered by head.ref starting with the prefix.
    Any failed or malformed page raises ``CarrierUnavailable`` (no partial result)."""
    carriers: list[dict[str, Any]] = []
    pages: list[dict[str, Any]] = []
    limit = source.page_count() if isinstance(source, InjectedCarrierSource) else None
    for page in range(1, CARRIER_MAX_PAGES + 1):
        if limit is not None and page > limit:
            break
        status, body, digest = source.pulls_page(page)
        pages.append({"page": page, "status": status, "raw_sha256": digest})
        if status != 200 or not isinstance(body, list):
            raise CarrierUnavailable(f"carrier PR enumeration page {page}: status {status}")
        for item in body:
            head = item.get("head") if isinstance(item, Mapping) and isinstance(item.get("head"), Mapping) else None
            number = item.get("number") if isinstance(item, Mapping) else None
            if head is None or not isinstance(head.get("ref"), str) or isinstance(number, bool) or not isinstance(number, int):
                raise CarrierUnavailable(f"carrier PR enumeration page {page}: malformed item")
            if head["ref"].startswith(prefix):
                carriers.append({"number": number, "head_ref": head["ref"], "head_sha": head.get("sha"),
                                 "state": item.get("state"), "merged_at": item.get("merged_at"),
                                 "merge_commit_sha": item.get("merge_commit_sha")})
        if limit is None and len(body) < CARRIER_PER_PAGE:
            break
    else:
        raise CarrierUnavailable(f"carrier PR enumeration exceeded {CARRIER_MAX_PAGES} pages")
    return sorted(carriers, key=lambda item: item["number"]), pages


def _deletion_record(body: Any, merged_at: datetime | None) -> tuple[str, str | None]:
    """The first branch-deletion activity at or after the merge: ``(before, timestamp)``; ``("unverifiable", None)`` when
    there is none (W-DOC phase doc section 3.4 (iv))."""
    if not isinstance(body, list):
        raise CarrierUnavailable("branch-deletion activity is not a list")
    found = []
    for item in body:
        if not isinstance(item, Mapping) or item.get("activity_type") not in (None, "branch_deletion"):
            continue
        moment = _dt(item.get("timestamp"))
        before = item.get("before")
        if moment is None or not (isinstance(before, str) and kw.SHA40.match(before)):
            continue
        if merged_at is None or moment >= merged_at:
            found.append((moment, before))
    if not found:
        return "unverifiable", None
    moment, before = min(found)
    return before, moment.isoformat()


def derive_carrier(source: CarrierSource, carrier: Mapping[str, Any]) -> dict[str, Any]:
    """Derived post-merge values of one carrier PR (W-DOC phase doc section 4: pulls/<n>, issues/<n>/events, activity)."""
    number = carrier["number"]
    status, pull, pull_raw = source.pull(number)
    if status != 200 or not isinstance(pull, Mapping) or not isinstance(pull.get("head"), Mapping):
        raise CarrierUnavailable(f"pulls/{number}: status {status}")
    status, events, events_raw = source.issue_events(number)
    if status != 200 or not isinstance(events, list):
        raise CarrierUnavailable(f"issues/{number}/events: status {status}")
    head_ref = pull["head"].get("ref")
    merged_at = _dt(pull.get("merged_at"))
    deleted = [_dt(item.get("created_at")) for item in events if isinstance(item, Mapping) and item.get("event") == "head_ref_deleted"]
    deleted = sorted(item for item in deleted if item is not None and (merged_at is None or item >= merged_at))
    raw = {"pull": pull_raw, "events": events_raw}
    derived = {"pr": number, "head_ref": head_ref, "head_sha": pull["head"].get("sha"), "merged": pull.get("merged") is True,
               "merge_commit": pull.get("merge_commit_sha"), "merged_at": _iso(merged_at),
               "head_ref_deleted_at": _iso(deleted[0]) if deleted else None, "deletion_before": None,
               "deletion_at": None, "raw_sha256": raw, "derived": True}
    if derived["merged"]:
        status, activity, activity_raw = source.branch_deletions(str(head_ref))
        if status != 200:
            raise CarrierUnavailable(f"branch-deletion activity for {head_ref}: status {status}")
        raw["activity"] = activity_raw
        derived["deletion_before"], derived["deletion_at"] = _deletion_record(activity, merged_at)
    return derived


ENTRY_COMPARED = ("head_ref", "head_sha", "merge_commit", "deletion_before")


def entry_mismatches(entry: Mapping[str, Any], derived: Mapping[str, Any]) -> list[str]:
    """Fields of a carrier_history entry that differ from the derived values (raw_sha256 is a record, not compared)."""
    found = [key for key in ENTRY_COMPARED if entry.get(key) != derived.get(key)]
    for key in ("merged_at", "head_ref_deleted_at"):
        if not _same_time(entry.get(key), derived.get(key)):
            found.append(key)
    return found


def carrier_history_check(ctx: Context, carriers: list[Mapping[str, Any]], source: CarrierSource) -> dict[str, Any]:
    """--closeout under w-doc-1 (W-DOC phase doc section 4): every merged carrier PR has a carrier_history entry equal to the
    query; open carriers do not count; the terminal item is at most one, last, needs lifecycle closed and is the closeout PR
    itself (the only open carrier before the merge, the latest merged_at after it). Every failure is ledger_drift (KOS3114),
    each with its own message (WDOC7-A-06)."""
    history = [item for item in (ledger_value(ctx).get("carrier_history") or []) if isinstance(item, Mapping)]
    terminals = [index for index, item in enumerate(history) if kw.carrier_item_is_terminal(item)]
    entries = {item.get("pr"): item for item in history if not kw.carrier_item_is_terminal(item)}
    merged = [item for item in carriers if item.get("merged_at")]
    open_ = [item for item in carriers if item.get("state") == "open"]
    path = f"$assignment.extensions[{LEDGER!r}].carrier_history"
    terminal = history[terminals[-1]] if terminals else None
    checked: list[dict[str, Any]] = []

    def drift(where: str, message: str) -> None:
        ctx.diagnostics.append(kw.diag("ledger_drift", where, None, message))

    if len(terminals) > 1 or (terminals and terminals[-1] != len(history) - 1):
        drift(path, "closeout terminal item: at most one, and it must be the last item")
    if terminal is not None and ctx.assignment.get("lifecycle") != "closed":
        drift(path, "closeout terminal item: the Assignment lifecycle must be closed")
    if terminal is not None:
        pr, ref = terminal.get("pr"), terminal.get("head_ref")
        target = next((item for item in carriers if item["number"] == pr), None)
        bound = False
        if target is not None and target.get("state") == "open":
            bound = len(open_) == 1 and target.get("head_ref") == ref
        elif target is not None and target.get("merged_at"):
            moments = [(_dt(item["merged_at"]), item["number"]) for item in merged]
            latest = max(moment for moment, _number in moments if moment is not None) if moments else None
            at_latest = [number for moment, number in moments if moment == latest]
            bound = at_latest == [pr] and target.get("head_ref") == ref
        if not bound:
            drift(f"{path}[{terminals[-1]}]", "closeout terminal item: not bound to the closeout PR (the only open carrier PR "
                  "before the merge, or the merged carrier PR with the latest merged_at after it, with the same head_ref)")
    terminal_pr = terminal.get("pr") if terminal is not None else None
    for carrier in merged:
        number = carrier["number"]
        if number == terminal_pr:
            checked.append({"pr": number, "result": "terminal_exempt"})
            continue
        entry = entries.get(number)
        if entry is None:
            drift(f"{path}[pr {number}]", "merged carrier PR has no carrier_history entry")
            checked.append({"pr": number, "result": "missing"})
            continue
        derived = derive_carrier(source, carrier)
        wrong = entry_mismatches(entry, derived)
        if wrong:
            drift(f"{path}[pr {number}]", f"carrier_history entry differs from the query: {wrong}")
        checked.append({"pr": number, "result": "mismatch" if wrong else "match", "derived": derived})
    merged_numbers = {item["number"] for item in merged}
    for number in sorted((key for key in entries if key not in merged_numbers), key=str):
        drift(f"{path}[pr {number}]", "carrier_history entry has no merged carrier PR in the enumeration")
    return {"carrier_history": checked, "open_carriers": [item["number"] for item in open_]}


def carrier_run(ctx: Context, observations: Any, body: Callable[[CarrierSource, list[dict[str, Any]]], dict[str, Any]]) -> dict[str, Any]:
    """Enumerate the carrier PRs and run ``body``; any hosting failure is hosting_observation_unavailable (exit 2)."""
    prefix = carrier_prefix(ctx)
    if prefix is None:
        ctx.diagnostics.append(kw.diag("extension_schema_invalid", f"$assignment.extensions[{LEDGER!r}].carrier_prefix",
                                       message="w-doc-1 requires carrier_prefix"))
        return {}
    source = carrier_source(ctx, observations)
    if source is None:
        return {}
    try:
        carriers, pages = enumerate_carriers(ctx, source, prefix)
        result = body(source, carriers)
    except CarrierUnavailable as error:
        ctx.diagnostics.append(kw.diag("hosting_observation_unavailable", "$carrier", message=str(error)))
        return {"carrier_enumeration": {"prefix": prefix, "complete": False}}
    result["carrier_enumeration"] = {"prefix": prefix, "complete": True, "pages": pages,
                                     "carriers": [{key: item[key] for key in ("number", "head_ref", "state", "merged_at")} for item in carriers],
                                     "raw_sha256_basis": RAW_BODY_BASIS if isinstance(source, LiveCarrierSource) else RAW_BODY_UNAVAILABLE}
    return result


def rows_with_omitted_pr_ref(ctx: Context) -> list[Mapping[str, Any]]:
    return [row for row in ctx.rows if row.get("kind") == "branch" and row.get("release_trigger") == "pr_merge"
            and isinstance(row.get("pr_ref"), Mapping) and any(key not in row["pr_ref"] for key in ("number", "head_sha", "merge_commit"))]


def derive_row(source: CarrierSource, row: Mapping[str, Any]) -> dict[str, Any]:
    """Derived pr_ref values for a w-doc-1 row with omitted keys: the PR is pr_ref.number, else the one PR whose head is
    the locator ref (open or merged carrier lookup through pulls/<n>)."""
    pr_ref = row["pr_ref"]
    split = split_locator(row.get("locator"))
    if split is None:
        raise CarrierUnavailable(f"{row.get('res_id')}: locator is not a remote branch")
    number = pr_ref.get("number")
    if not isinstance(number, int) or isinstance(number, bool):
        status, body, _raw = source.open_pulls_for_head(split[1])
        if status != 200 or not isinstance(body, list) or len(body) != 1 or not isinstance(body[0], Mapping):
            raise CarrierUnavailable(f"{row.get('res_id')}: PR for head {split[1]} not resolvable (status {status})")
        number = body[0].get("number")
    derived = derive_carrier(source, {"number": number})
    return {"res_id": row.get("res_id"), "number": number, "head_sha": derived["head_sha"],
            "merge_commit": derived["merge_commit"] if derived["merged"] else None, "merged": derived["merged"],
            "raw_sha256": derived["raw_sha256"], "derived": True}


def mode_derive_merged(ctx: Context, as_of: datetime) -> dict[str, Any]:
    """--derive-merged (read-only, w-doc-1): derived values of every merged carrier PR and of rows whose pr_ref keys are
    omitted, with raw sha256 and ``derived: true`` (W-DOC phase doc section 4)."""
    if not is_wdoc(ctx):
        raise UsageError("--derive-merged needs a ledger with carrier_rules w-doc-1")
    observations, found = read_json_file(ctx.args.observations)
    ctx.diagnostics.extend(found)
    if found:
        return {}

    def body(source: CarrierSource, carriers: list[dict[str, Any]]) -> dict[str, Any]:
        merged = [derive_carrier(source, item) for item in carriers if item.get("merged_at")]
        rows = [derive_row(source, row) for row in rows_with_omitted_pr_ref(ctx)]
        return {"derived_merged": {"carriers": merged, "rows": rows}}

    return carrier_run(ctx, observations, body)


def wdoc_timeliness(ctx: Context, as_of: datetime, parsed: list[tuple[str, Mapping[str, Any], datetime | None, datetime | None]]) -> list[dict[str, Any]]:
    """w-doc-1 T2 / T3 (W-DOC phase doc sections 3.5 and 5).

    T2: for each merged carrier PR (event ``pr_merge`` with ``pr`` and ``head_ref``), the head must be absent within 24h of
    the merge; ``branch_absent`` events are keyed by (PR number, head ref). Otherwise ``branch_lingering``. T3: a work PR
    merge needs a ``reconcile`` before the next work PR merge. ``pr_merge`` events with ``exception_class`` 1-4 (the
    exception list, section 3.7) get no T2 / T3 entry."""
    checks: list[dict[str, Any]] = []
    merges = []
    for kind, event, moment, _observed in parsed:
        if kind != "pr_merge":
            continue
        if event.get("exception_class") is not None:
            continue
        merges.append((moment, event))
    absent: dict[tuple[Any, Any], list[datetime]] = {}
    for kind, event, moment, _observed in parsed:
        if kind == "branch_absent" and moment is not None:
            absent.setdefault((event.get("pr"), event.get("head_ref")), []).append(moment)
    merges.sort(key=lambda item: item[0])
    for index, (moment, event) in enumerate(merges):
        pr, ref = event.get("pr"), event.get("head_ref")
        deadline = moment + DAY
        seen = sorted(item for item in absent.get((pr, ref), []) if item >= moment)
        done = seen[0] if seen else None
        overdue = (done > deadline) if done else (as_of > deadline)
        checks.append({"rule": "T2", "pr": pr, "head_ref": ref, "from": moment.isoformat(), "deadline": deadline.isoformat(),
                       "done": _iso(done), "overdue": overdue})
        if overdue:
            ctx.diagnostics.append(kw.diag("branch_lingering", f"$events[pr_merge {pr} {ref}]", None,
                                           "carrier head still present 24h after the merge"))
        following = merges[index + 1][0] if index + 1 < len(merges) else None
        if following is None:
            continue
        reconciles = [m for k, _e, m, _o in parsed if k == "reconcile" and m is not None and moment <= m < following]
        done3 = min(reconciles) if reconciles else None
        checks.append({"rule": "T3", "pr": pr, "from": moment.isoformat(), "deadline": following.isoformat(),
                       "done": _iso(done3), "overdue": done3 is None})
        if done3 is None:
            ctx.diagnostics.append(kw.diag("reconcile_overdue", f"$events[pr_merge {pr}]", None,
                                           "no reconcile before the next work PR merge"))
    return checks


def wdoc_events_valid(ctx: Context, index: int, event: Mapping[str, Any], kind: str, moment: datetime | None) -> bool:
    """w-doc-1 event fields: ``pr_merge`` needs ``pr`` and ``head_ref``; ``branch_absent`` needs ``pr``, ``head_ref`` and
    ``at`` (W-DOC V-WDOC-18). Invalid input is observation_input_invalid (KOS3118, exit 2), never "deleted"."""
    if kind not in ("pr_merge", "branch_absent"):
        return True
    pr, ref = event.get("pr"), event.get("head_ref")
    if isinstance(pr, bool) or not isinstance(pr, int) or not isinstance(ref, str) or not ref or moment is None:
        ctx.diagnostics.append(kw.diag("observation_input_invalid", f"$events[{index}]", message=f"{kind} needs pr, head_ref and at"))
        return False
    return True



def wdoc_absent_bound(ctx: Context, parsed: list[tuple[str, Mapping[str, Any], datetime | None, datetime | None]]
                      ) -> list[tuple[str, Mapping[str, Any], datetime | None, datetime | None]] | None:
    """A ``branch_absent`` event must follow a ``pr_merge`` event of the same (PR number, head ref) and must not be
    earlier than that merge; otherwise it is observation_input_invalid (KOS3118, exit 2) and never counts as deleted
    (V-WDOC-18). Returns the events that remain usable."""
    merges = {(event.get("pr"), event.get("head_ref")): moment for kind, event, moment, _o in parsed if kind == "pr_merge"}
    kept = []
    for kind, event, moment, observed in parsed:
        if kind == "branch_absent":
            key = (event.get("pr"), event.get("head_ref"))
            merged = merges.get(key)
            if merged is None or moment is None or moment < merged:
                ctx.diagnostics.append(kw.diag("observation_input_invalid", f"$events[branch_absent {key[0]} {key[1]}]",
                                               message="branch_absent has no pr_merge of the same (pr, head_ref) at or before it"))
                continue
        kept.append((kind, event, moment, observed))
    return kept


HANDLERS: dict[str, Callable[[Context, datetime], dict[str, Any]]] = {
    "closeout": mode_closeout, "ready": mode_ready, "reconcile": mode_reconcile, "consistency": mode_consistency,
    "digest": mode_digest, "size": mode_size, "timeliness": mode_timeliness, "registration": mode_registration,
    "derive_merged": mode_derive_merged, "branch_delete_check": mode_branch_delete_check,
}
NEEDS_LEDGER = {"closeout", "reconcile", "consistency", "derive_merged", "branch_delete_check"}
# --digest and --size work on bytes (canonical rows / envelope size) and do not interpret the extensions; the
# digest still refuses a "1.0-proposed" ledger without --accept-proposed.
BYTE_LEVEL = {"digest", "size"}


# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------
class Parser(argparse.ArgumentParser):
    def error(self, message: str) -> None:  # usage errors exit 64 (section 3.3)
        raise UsageError(message)


def build_parser() -> argparse.ArgumentParser:
    parser = Parser(prog="kos_ledger_check.py", description="Read-only L-01 ledger checks (exit 0 / 1 / 2 / 64). tool_unavailable messages start with 'probe unavailable: ' (B16).")
    modes = parser.add_mutually_exclusive_group(required=True)
    for name in MODES[:-1]:
        modes.add_argument(f"--{name.replace('_', '-')}", dest=name, action="store_true")
    modes.add_argument("--branch-delete-check", metavar="RES_ID")
    parser.add_argument("assignment_id")
    parser.add_argument("--records-root", action="append", default=[])
    parser.add_argument("--project-root", default=".")
    parser.add_argument("--profile")
    parser.add_argument("--accept-proposed", action="store_true")
    parser.add_argument("--as-of")
    parser.add_argument("--observations")
    parser.add_argument("--events")
    parser.add_argument("--at-commit")
    parser.add_argument("--git-dir")
    parser.add_argument("--default-branch")
    parser.add_argument("--branch")
    parser.add_argument("--branch-ref")
    parser.add_argument("--remote", default="origin")
    parser.add_argument("--assignment-path")
    parser.add_argument("--auth")
    parser.add_argument("--ref")
    parser.add_argument("--activity")
    parser.add_argument("--deleted-at")
    parser.add_argument("--archive-base", metavar="REF", help="git ref whose archive batches must be an unchanged prefix")
    parser.add_argument("--discover-remote")
    parser.add_argument("--discover-prefix")
    parser.add_argument("--query-prs", action="store_true", help="--reconcile: query omitted pr_ref keys (w-doc-1)")
    parser.add_argument("--repository", metavar="OWNER/REPO", help="hosting repository for w-doc-1 queries (default: --remote URL)")
    return parser


def main(argv: list[str] | None = None, stdout: Any = None) -> int:
    stdout = stdout or sys.stdout
    try:
        args = build_parser().parse_args(argv)
        mode = next(name for name in MODES if getattr(args, name, None))
        as_of = parse_as_of(args.as_of)
        ctx = Context(args, interpret=mode not in BYTE_LEVEL)
        output: dict[str, Any] = {}
        if ctx.skipped is not None and not ctx.fatal:
            output["skipped"] = ctx.skipped
        elif ctx.assignment is not None and not ctx.fatal:
            if mode in NEEDS_LEDGER and LEDGER not in ctx.values:
                pass  # ledger missing or not interpretable: already reported
            else:
                output.update(HANDLERS[mode](ctx, as_of))
    except UsageError as error:
        print(f"usage error: {error}", file=sys.stderr)
        return kw.EXIT_USAGE
    result = kw.tool_result(TOOL, mode, ctx.diagnostics, non_authoritative=ctx.non_authoritative)
    output.update({"tool_result": result, "as_of": as_of.isoformat(), "assignment_id": args.assignment_id})
    print(kw.dumps(output), file=stdout)
    return result["exit_code"]


if __name__ == "__main__":
    sys.exit(main())
