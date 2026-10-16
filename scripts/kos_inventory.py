#!/usr/bin/env python3
"""kos-inventory: read-only workspace inventory (phase doc KOS-WORKSPACE-002-PHASE-W1, section 3).

``kos_inventory.py <assignment> RR --accept-proposed --as-of <t> --git-dir <d>... --task-root <p> [--provider-root <p>...]
--tmp-root <p>... --scan-root <p>... --name-only-root <p>... [--repository <o>/<r>] [--observations <f>]
[--max-entries N]``

The report is a non-authoritative derived view. It is not a reconcile report and satisfies no reconcile, closeout or
cleanup gate, nor is it the input of any gate. Sections:

1. ``worktrees``        ``git worktree list --porcelain`` per ``--git-dir``; ``prunable`` / ``locked`` and their reasons
                        are kept as listed.
2. ``local_branches``   ``for-each-ref refs/heads`` with the sha and the carrier PRs (open or merged) whose head it is.
                        Carrier PRs are enumerated with ``kos_ledger_check.enumerate_carriers`` / ``CarrierSource``.
3. ``remote_branches``  paginated GET ``branches`` (raw body sha256 as in ``kos_ledger_check``), or ``--observations``;
                        each branch is classified ``default`` / ``registered`` / ``open_pr_head`` /
                        ``carrier_merged_not_deleted`` / ``unregistered`` against every ledger's ``kind: branch`` rows,
                        the Assignment's ``carrier_history`` and the open PR heads. No tokens are emitted for them.
4. ``roots``            depth 1 under ``--task-root`` / ``--provider-root`` / ``--scan-root`` (type, uid, mtime; recursive
                        lstat size only for ``attribution: task`` entries, ``not_measured`` for ``report_only`` ones);
                        ``--tmp-root`` deduplicated by realpath, ``report_only`` entries only counted and summed (own
                        lstat size, no names); ``--name-only-root`` names only; ``ledger_paths`` lists every path-kind
                        ledger row of every Assignment with the same attribution rules.
5. ``eligibility``      unregistered -> ``not_eligible:unregistered``; the Assignment's registered path rows -> the
                        ``kos_cleanup.py`` dry-run conclusion (one subprocess, never ``--apply``); other Assignments'
                        rows -> ``not_assessed:other_assignment``; branches -> ``not_assessed``.

Read-only rules: git runs only as ``git --no-optional-locks -c gc.auto=0 -c core.fsmonitor=false -c trace2.*Target=0
-C <d>`` with ``worktree list --porcelain`` / ``for-each-ref`` (``rev-parse`` is also allowed and unused); every
subprocess gets the environment without ``GIT_*`` plus ``GIT_CONFIG_NOSYSTEM=1``, ``GH_NO_UPDATE_NOTIFIER=1`` and
``PYTHONDONTWRITEBYTECODE=1``; sizes come from an lstat walk (no symlink is followed, no ``st_dev`` is crossed, no file is
opened); a walk that reaches ``--max-entries`` is ``size_partial: true``; an unreadable entry carries ``error`` and the
run goes on. The tool writes no file and creates no temporary file. Only the Assignment's registered locators and paths
under its task root are ``attribution: task``; everything else is ``report_only`` (path name and metadata only: no
content read, no git run inside it, no directory listing, no proposed action).

Exit codes: 0 complete report (single-entry errors are inside the entries); 2 hosting observation failed
(``hosting_observation_unavailable``, no partial report) or records unreadable; 64 usage. No new token. Output is
deterministic JSON (sorted keys) on stdout: two runs on the same input differ only in ``observed_at``. Standard library
only; Python >= 3.10.
"""

from __future__ import annotations

import sys

sys.dont_write_bytecode = True

import argparse  # noqa: E402
import json  # noqa: E402
import os  # noqa: E402
import socket  # noqa: E402
import stat  # noqa: E402
import subprocess  # noqa: E402
from datetime import datetime, timezone  # noqa: E402
from pathlib import Path  # noqa: E402
from typing import Any, Callable, Iterable, Mapping  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))

import kos_ledger_check as klc  # noqa: E402
import kos_workspace as kw  # noqa: E402

TOOL = "kos-inventory"
MODE = "inventory"
LEDGER = "kos.resource-ledger"
REMOTE = "origin"
DEFAULT_BRANCH = "main"  # the carrier enumeration of kos_ledger_check is fixed to base=main as well
BRANCH_PER_PAGE = 100
BRANCH_MAX_PAGES = 50
DEFAULT_MAX_ENTRIES = 200000
GIT_PREFIX = ("git", "--no-optional-locks", "-c", "gc.auto=0", "-c", "core.fsmonitor=false", "-c", "trace2.normalTarget=0",
              "-c", "trace2.perfTarget=0", "-c", "trace2.eventTarget=0")
GIT_SUBCOMMANDS = (("worktree", "list", "--porcelain"), ("for-each-ref",), ("rev-parse",))
CLEANUP = Path(__file__).resolve().parent / "kos_cleanup.py"
SUMMARY_NOTE = "非本任务的路径只报告；处理需由 Human 另行决定。"
AUTHORITY_NOTE = ("non-authoritative derived view: not a reconcile report; satisfies no reconcile, closeout or cleanup gate "
                  "and is not the input of any gate")
NOT_SCANNED_NOTE = ("paths outside the listed roots were not scanned; report_only entries carry metadata only (size "
                    "not_measured, no directory listing, no content read); tmp-root report_only entries are only counted "
                    "and summed; name-only roots list names only")

Runner = Callable[[list[str], "Path | None"], "tuple[int, str]"]


class HostingUnavailable(Exception):
    """A hosting answer is missing or failed: hosting_observation_unavailable, exit 2, no partial report."""


def environment() -> dict[str, str]:
    env = klc.scrubbed_environment()
    env.update({"GIT_CONFIG_NOSYSTEM": "1", "GH_NO_UPDATE_NOTIFIER": "1", "PYTHONDONTWRITEBYTECODE": "1"})
    return env


def run(command: list[str], cwd: Path | None = None) -> tuple[int, str]:
    """The only subprocess entry point of the tool (gh GETs, git reads and the kos_cleanup dry-run)."""
    try:
        completed = subprocess.run(command, cwd=cwd, capture_output=True, text=True, timeout=600, check=False,
                                   env=environment())
    except (OSError, subprocess.TimeoutExpired) as error:
        return 127, str(error)
    return completed.returncode, completed.stdout


def git_command(git_dir: str, *sub: str) -> list[str]:
    if not any(tuple(sub[:len(allowed)]) == allowed for allowed in GIT_SUBCOMMANDS):
        raise ValueError(f"git subcommand not allowed: {sub!r}")
    return [*GIT_PREFIX, "-C", git_dir, *sub]


# --------------------------------------------------------------------------
# Records
# --------------------------------------------------------------------------
def interpreted_assignments(ctx: klc.Context) -> tuple[list[dict[str, Any]], list[kw.Diagnostic]]:
    """Every Assignment with a kos.* extension, interpreted through the shared loader. The task Assignment reuses the
    Context interpretation; the others are interpreted here (their KOS3418 / KOS3402 tokens are reported as well)."""
    found: list[kw.Diagnostic] = []
    result = []
    for record in sorted(ctx.records, key=lambda item: str(item.get("record_id"))):
        if record.get("record_type") != "assignment":
            continue
        record_id = str(record.get("record_id"))
        extensions = record.get("extensions") if isinstance(record.get("extensions"), Mapping) else {}
        if not any(str(name).startswith("kos.") for name in extensions):
            continue
        if record_id == ctx.args.assignment_id:
            values = ctx.values
        else:
            view = kw.interpret_extensions(record, f"$assignments[{record_id}]", accept_proposed=ctx.args.accept_proposed,
                                           record_type="assignment")
            found.extend(view.diagnostics)
            values = view.values
        ledger = values.get(LEDGER) if isinstance(values.get(LEDGER), Mapping) else {}
        rows = [row for row in ledger.get("rows", []) if isinstance(row, Mapping)]
        history = [item for item in ledger.get("carrier_history", []) or [] if isinstance(item, Mapping)]
        result.append({"assignment": record_id, "task": record_id == ctx.args.assignment_id, "rows": rows,
                       "carrier_history": history})
    return result, found


def is_path_row(row: Mapping[str, Any]) -> bool:
    locator = row.get("locator")
    return row.get("kind") != "branch" and isinstance(locator, str) and locator.startswith("/")


def normalized(path: str) -> str:
    return os.path.normpath(os.path.abspath(path))


def inside(path: str, root: str | None) -> bool:
    return root is not None and (path == root or path.startswith(root.rstrip(os.sep) + os.sep))


# --------------------------------------------------------------------------
# Hosting (read-only GETs or --observations)
# --------------------------------------------------------------------------
def branch_pages(observations: Mapping[str, Any] | None, observer: klc.LiveObserver | None, owner: str, repo: str
                 ) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    branches: list[dict[str, Any]] = []
    pages: list[dict[str, Any]] = []
    offline = observations.get("branch_pages") if observations is not None else None
    if observations is not None and not isinstance(offline, list):
        raise HostingUnavailable("--observations carries no branch_pages")
    for page in range(1, BRANCH_MAX_PAGES + 1):
        if offline is not None:
            if page > len(offline):
                break
            status, body, digest = klc.InjectedCarrierSource._answer(offline[page - 1])
        else:
            assert observer is not None
            status, body = observer._get(f"repos/{owner}/{repo}/branches?per_page={BRANCH_PER_PAGE}&page={page}")
            digest = observer.last_raw_sha256
        pages.append({"page": page, "status": status, "raw_sha256": digest})
        if status != 200 or not isinstance(body, list):
            raise HostingUnavailable(f"branches page {page}: status {status}")
        for item in body:
            commit = item.get("commit") if isinstance(item, Mapping) and isinstance(item.get("commit"), Mapping) else None
            if commit is None or not isinstance(item.get("name"), str) or not isinstance(commit.get("sha"), str):
                raise HostingUnavailable(f"branches page {page}: malformed item")
            branches.append({"name": item["name"], "sha": commit["sha"]})
        if offline is None and len(body) < BRANCH_PER_PAGE:
            break
    else:
        raise HostingUnavailable(f"branches exceeded {BRANCH_MAX_PAGES} pages")
    return sorted(branches, key=lambda item: item["name"]), pages


def observe_hosting(ctx: klc.Context, observations: Mapping[str, Any] | None, runner: Runner) -> dict[str, Any]:
    if observations is not None:
        source: klc.CarrierSource = klc.InjectedCarrierSource(observations)
        observer = None
        owner = repo = ""
        mode = "observations"
    else:
        given = ctx.args.repository
        if not isinstance(given, str) or given.count("/") != 1 or not all(given.split("/")):
            raise HostingUnavailable("owner/repo not given (pass --repository OWNER/REPO)")
        owner, repo = given.split("/")
        observer = klc.LiveObserver(ctx.project_root, runner)
        source = klc.LiveCarrierSource(ctx.project_root, owner, repo, runner=runner)
        mode = "live"
    try:
        pulls, pull_pages = klc.enumerate_carriers(ctx, source, "")
    except klc.CarrierUnavailable as error:
        raise HostingUnavailable(str(error)) from error
    branches, pages = branch_pages(observations, observer, owner, repo)
    return {"source": mode, "pulls": pulls, "pull_pages": pull_pages, "branches": branches, "branch_pages": pages}


# --------------------------------------------------------------------------
# git (worktrees, local branches)
# --------------------------------------------------------------------------
def parse_worktrees(text: str) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    current: dict[str, Any] | None = None
    for line in text.splitlines():
        if not line:
            current = None
            continue
        key, _sep, value = line.partition(" ")
        if key == "worktree":
            current = {"path": value, "head": None, "branch": None, "bare": False, "detached": False, "locked": False,
                       "locked_reason": None, "prunable": False, "prunable_reason": None}
            items.append(current)
        elif current is None:
            continue
        elif key == "HEAD":
            current["head"] = value
        elif key == "branch":
            current["branch"] = value
        elif key in ("bare", "detached"):
            current[key] = True
        elif key in ("locked", "prunable"):
            current[key] = True
            current[f"{key}_reason"] = value or None
    return items


def git_section(git_dirs: list[str], runner: Runner) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    worktrees, branches = [], []
    for git_dir in git_dirs:
        code, out = runner(git_command(git_dir, "worktree", "list", "--porcelain"), None)
        if code != 0:
            worktrees.append({"git_dir": git_dir, "error": f"git worktree list exit {code}", "worktrees": []})
        else:
            worktrees.append({"git_dir": git_dir, "worktrees": parse_worktrees(out)})
        code, out = runner(git_command(git_dir, "for-each-ref", "--format=%(refname)%09%(objectname)", "refs/heads"), None)
        if code != 0:
            branches.append({"git_dir": git_dir, "error": f"git for-each-ref exit {code}", "branches": []})
            continue
        listed = []
        for line in out.splitlines():
            ref, _sep, sha = line.partition("\t")
            if ref.startswith("refs/heads/") and sha:
                listed.append({"ref": ref, "branch": ref[len("refs/heads/"):], "sha": sha})
        branches.append({"git_dir": git_dir, "branches": sorted(listed, key=lambda item: item["ref"])})
    return worktrees, branches


# --------------------------------------------------------------------------
# File system (lstat only)
# --------------------------------------------------------------------------
def entry_stat(entry: os.DirEntry) -> os.stat_result:  # tests replace this to fake a device boundary
    return entry.stat(follow_symlinks=False)


def root_stat(path: str) -> os.stat_result:  # tests replace this to fake a device boundary
    return os.lstat(path)


def kind_of(mode: int) -> str:
    if stat.S_ISLNK(mode):
        return "symlink"
    if stat.S_ISDIR(mode):
        return "dir"
    if stat.S_ISREG(mode):
        return "file"
    return "other"


def tree_size(path: str, max_entries: int) -> dict[str, Any]:
    """Recursive lstat size: no symlink followed, no st_dev crossed, no file opened."""
    info = root_stat(path)
    total, count, partial, skipped, errors = info.st_size, 1, False, 0, []
    if stat.S_ISDIR(info.st_mode):
        stack = [path]
        while stack and not partial:
            directory = stack.pop()
            try:
                with os.scandir(directory) as listing:
                    for entry in listing:
                        if count >= max_entries:
                            partial = True
                            break
                        try:
                            item = entry_stat(entry)
                        except OSError as error:
                            errors.append(f"{os.path.relpath(entry.path, path)}: {error.strerror or error}")
                            continue
                        count += 1
                        total += item.st_size
                        if stat.S_ISDIR(item.st_mode):
                            if item.st_dev == info.st_dev:
                                stack.append(entry.path)
                            else:
                                skipped += 1
            except OSError as error:
                errors.append(f"{os.path.relpath(directory, path)}: {error.strerror or error}")
    result: dict[str, Any] = {"size": total, "entries_counted": count, "size_partial": partial or bool(errors),
                              "other_device_dirs_skipped": skipped}
    if errors:
        result["error"] = "; ".join(sorted(errors))
    return result


class Attribution:
    def __init__(self, assignments: list[dict[str, Any]], task_root: str) -> None:
        self.task_root = normalized(os.path.realpath(task_root))
        self.by_locator: dict[str, list[dict[str, Any]]] = {}
        for item in assignments:
            for row in item["rows"]:
                if is_path_row(row):
                    self.by_locator.setdefault(normalized(row["locator"]), []).append(
                        {"assignment": item["assignment"], "res_id": row.get("res_id"), "state": row.get("state"),
                         "task": item["task"]})

    def classify(self, path: str) -> dict[str, Any]:
        matches = self.by_locator.get(normalized(path), [])
        task_rows = [item for item in matches if item["task"]]
        registered = [{key: item[key] for key in ("assignment", "res_id", "state")} for item in matches]
        if task_rows or inside(normalized(path), self.task_root):
            attribution = "task"
        else:
            attribution = "report_only"
        if registered:
            classification = "registered"
        else:
            classification = "unregistered"
        return {"attribution": attribution, "classification": classification,
                "registered": sorted(registered, key=lambda item: (item["assignment"], str(item["res_id"])))}


def metadata(path: str, info: os.stat_result, tz: Any) -> dict[str, Any]:
    return {"type": kind_of(info.st_mode), "uid": info.st_uid, "lstat_size": info.st_size,
            "mtime": datetime.fromtimestamp(info.st_mtime_ns / 1e9, tz).isoformat()}


def describe(path: str, name: str, attribution: Attribution, max_entries: int, tz: Any, *, report_only: bool = False
             ) -> dict[str, Any]:
    entry: dict[str, Any] = {"name": name, "path": path}
    entry.update(attribution.classify(path))
    if report_only:
        entry["attribution"] = "report_only"
    try:
        info = os.lstat(path)
    except OSError as error:
        entry["error"] = f"lstat: {error.strerror or error}"
        return entry
    entry.update(metadata(path, info, tz))
    if entry["attribution"] == "task":
        try:
            entry.update(tree_size(path, max_entries))
        except OSError as error:
            entry["size"] = "not_measured"
            entry["error"] = f"lstat: {error.strerror or error}"
    else:
        entry["size"] = "not_measured"
    return entry


def list_root(root: str) -> tuple[str, list[str] | None, str | None]:
    real = normalized(os.path.realpath(root))
    try:
        info = os.lstat(real)
    except FileNotFoundError:
        return real, None, "absent"
    except OSError as error:
        return real, None, f"error: {error.strerror or error}"
    if not stat.S_ISDIR(info.st_mode):
        return real, None, "error: not a directory"
    try:
        with os.scandir(real) as listing:
            names = sorted(entry.name for entry in listing)
    except OSError as error:
        return real, None, f"error: {error.strerror or error}"
    return real, names, None


def scan_root(root: str, attribution: Attribution, max_entries: int, tz: Any) -> dict[str, Any]:
    real, names, problem = list_root(root)
    result: dict[str, Any] = {"root": root, "realpath": real}
    if problem == "absent":
        result["status"] = "absent"
        return result
    if problem is not None:
        result.update({"status": "error", "error": problem[len("error: "):]})
        return result
    result["status"] = "present"
    result["entries"] = [describe(os.path.join(real, name), name, attribution, max_entries, tz) for name in names or []]
    return result


def tmp_roots(roots: list[str], attribution: Attribution, max_entries: int, tz: Any) -> list[dict[str, Any]]:
    grouped: dict[str, list[str]] = {}
    for root in roots:
        grouped.setdefault(normalized(os.path.realpath(root)), []).append(root)
    result = []
    for real, given in sorted(grouped.items()):
        item: dict[str, Any] = {"roots": sorted(set(given)), "realpath": real}
        _real, names, problem = list_root(real)
        if problem is not None:
            item.update({"status": "absent"} if problem == "absent" else {"status": "error", "error": problem[len("error: "):]})
            result.append(item)
            continue
        item["status"] = "present"
        listed, count, total, errors = [], 0, 0, 0
        for name in names or []:
            path = os.path.join(real, name)
            if attribution.classify(path)["attribution"] == "task":
                listed.append(describe(path, name, attribution, max_entries, tz))
                continue
            count += 1
            try:
                total += os.lstat(path).st_size
            except OSError:
                errors += 1
        item["entries"] = listed
        item["report_only"] = {"count": count, "lstat_size_total": total, "lstat_errors": errors}
        result.append(item)
    return result


def name_only(roots: list[str]) -> list[dict[str, Any]]:
    result = []
    for root in roots:
        real = normalized(os.path.realpath(root))
        try:
            names = sorted(os.listdir(real))
        except FileNotFoundError:
            result.append({"root": root, "realpath": real, "status": "absent"})
            continue
        except OSError as error:
            result.append({"root": root, "realpath": real, "status": "error", "error": error.strerror or str(error)})
            continue
        result.append({"root": root, "realpath": real, "status": "present", "names": names})
    return result


def ledger_paths(assignments: list[dict[str, Any]], attribution: Attribution, host: str, max_entries: int, tz: Any
                 ) -> list[dict[str, Any]]:
    result = []
    for item in assignments:
        for row in item["rows"]:
            if not is_path_row(row):
                continue
            path = normalized(row["locator"])
            entry: dict[str, Any] = {"assignment": item["assignment"], "res_id": row.get("res_id"), "kind": row.get("kind"),
                                     "state": row.get("state"), "host": row.get("host"), "locator": row["locator"],
                                     "retention_class": (row.get("retention") or {}).get("class")}
            if row.get("host") != host:
                entry.update({"attribution": "task" if item["task"] else "report_only", "status": "other_host",
                              "size": "not_measured"})
                result.append(entry)
                continue
            if not os.path.lexists(path):
                entry.update({"attribution": "task" if item["task"] else "report_only", "status": "absent",
                              "size": "not_measured"})
                result.append(entry)
                continue
            # another Assignment's row is report_only (own lstat only), even when it lies under the task root
            described = describe(path, os.path.basename(path), attribution, max_entries, tz, report_only=not item["task"])
            entry.update({key: value for key, value in described.items() if key not in ("name", "path")})
            entry["status"] = "error" if "error" in entry else "present"
            result.append(entry)
    return sorted(result, key=lambda item: (item["assignment"], str(item["res_id"])))


# --------------------------------------------------------------------------
# Classification and eligibility
# --------------------------------------------------------------------------
def branch_rows(assignments: list[dict[str, Any]]) -> dict[str, list[dict[str, Any]]]:
    rows: dict[str, list[dict[str, Any]]] = {}
    for item in assignments:
        for row in item["rows"]:
            if row.get("kind") == "branch" and isinstance(row.get("locator"), str):
                rows.setdefault(row["locator"], []).append({"assignment": item["assignment"], "res_id": row.get("res_id"),
                                                            "state": row.get("state")})
    return rows


def classify_remote(branches: list[dict[str, Any]], pulls: list[dict[str, Any]], assignments: list[dict[str, Any]],
                    prefix: str | None) -> list[dict[str, Any]]:
    registered = branch_rows(assignments)
    task = next((item for item in assignments if item["task"]), {"carrier_history": []})
    history_heads = {item.get("head_ref") for item in task["carrier_history"]}
    result = []
    for branch in branches:
        name, sha = branch["name"], branch["sha"]
        rows = sorted(registered.get(f"{REMOTE}:{name}", []), key=lambda item: (item["assignment"], str(item["res_id"])))
        open_prs = [pr for pr in pulls if pr["head_ref"] == name and pr.get("state") == "open"]
        merged_carriers = [pr for pr in pulls if pr["head_ref"] == name and pr.get("merged_at") and prefix
                           and name.startswith(prefix)]
        entry: dict[str, Any] = {"name": name, "sha": sha, "eligibility": "not_assessed"}
        if name == DEFAULT_BRANCH:
            entry["classification"] = "default"
        elif rows:
            entry.update({"classification": "registered", "registered": rows})
        elif open_prs:
            entry.update({"classification": "open_pr_head",
                          "pulls": [{"number": pr["number"], "sha_matches": pr.get("head_sha") == sha} for pr in open_prs]})
        elif name in history_heads or merged_carriers:
            entry.update({"classification": "carrier_merged_not_deleted",
                          "pulls": sorted({pr["number"] for pr in merged_carriers}
                                          | {item.get("pr") for item in task["carrier_history"] if item.get("head_ref") == name
                                             and isinstance(item.get("pr"), int)})})
        else:
            entry["classification"] = "unregistered"
        result.append(entry)
    return result


def annotate_local(branches: list[dict[str, Any]], pulls: list[dict[str, Any]], assignments: list[dict[str, Any]],
                   prefix: str | None) -> list[dict[str, Any]]:
    registered = branch_rows(assignments)
    carriers = [pr for pr in pulls if prefix and pr["head_ref"].startswith(prefix)]
    for group in branches:
        for branch in group["branches"]:
            prs = [pr for pr in carriers if pr["head_ref"] == branch["branch"]
                   and (pr.get("state") == "open" or pr.get("merged_at"))]
            branch["carrier_prs"] = [{"number": pr["number"], "state": "open" if pr.get("state") == "open" else "merged",
                                      "sha_matches": pr.get("head_sha") == branch["sha"]} for pr in prs]
            rows = registered.get(branch["ref"], [])
            branch["classification"] = ("default" if branch["branch"] == DEFAULT_BRANCH else
                                        "registered" if rows else "unregistered")
            if rows:
                branch["registered"] = sorted(rows, key=lambda item: (item["assignment"], str(item["res_id"])))
            branch["eligibility"] = "not_assessed"
    return branches


def cleanup_argv(args: argparse.Namespace, host: str) -> list[str]:
    argv = [sys.executable, "-B", str(CLEANUP), args.assignment_id, "--task-root", args.task_root]
    for root in args.records_root:
        argv += ["--records-root", root]
    argv += ["--accept-proposed", "--as-of", args.as_of, "--host", host]
    assert "--apply" not in argv
    return argv


def eligibility(args: argparse.Namespace, assignments: list[dict[str, Any]], project_root: Path, host: str,
                runner: Runner) -> dict[str, Any]:
    task_path_rows = [row for item in assignments if item["task"] for row in item["rows"] if is_path_row(row)]
    run_info: dict[str, Any] = {"invoked": False}
    conclusions: dict[str, tuple[str, str | None]] = {}
    if task_path_rows:
        argv = cleanup_argv(args, host)
        code, out = runner(argv, project_root)
        run_info = {"invoked": True, "argv": ["<sys.executable>", *argv[1:]], "cwd": str(project_root), "exit_code": code}
        parsed: Any = None
        try:
            parsed = json.loads(out)
        except ValueError:
            parsed = None
        if code in (0, 1) and isinstance(parsed, Mapping) and isinstance(parsed.get("plan"), Mapping):
            for row in parsed["plan"].get("rows", []):
                if isinstance(row, Mapping):
                    conclusions[str(row.get("res_id"))] = (str(row.get("result")), row.get("token"))
            diagnostics = (parsed.get("tool_result") or {}).get("diagnostics", [])
            run_info["diagnostics"] = sorted({(str(item.get("code")), str(item.get("token")), str(item.get("path")))
                                              for item in diagnostics if isinstance(item, Mapping)})
            run_info["diagnostics"] = [list(item) for item in run_info["diagnostics"]]
        else:
            run_info["error"] = "kos_cleanup dry-run exit 2 or unparsable output"
    rows = []
    for item in assignments:
        for row in item["rows"]:
            entry = {"assignment": item["assignment"], "res_id": row.get("res_id"), "kind": row.get("kind"),
                     "locator": row.get("locator"), "state": row.get("state")}
            if not item["task"]:
                entry["conclusion"] = "not_assessed:other_assignment"
            elif row.get("kind") == "branch" or not is_path_row(row):
                entry["conclusion"] = "not_assessed"
            elif "error" in run_info:
                entry["conclusion"] = "error"
            elif str(row.get("res_id")) in conclusions:
                result, token = conclusions[str(row.get("res_id"))]
                entry.update({"conclusion": f"dry_run:{result}", "token": token})
            else:
                entry["conclusion"] = "dry_run:not_listed"
            rows.append(entry)
    return {"cleanup": run_info, "rows": sorted(rows, key=lambda item: (item["assignment"], str(item["res_id"]))),
            "unregistered": "not_eligible:unregistered", "branches": "not_assessed"}


def entry_eligibility(entry: dict[str, Any], rows: list[dict[str, Any]], task_id: str) -> None:
    if entry.get("classification") != "registered":
        entry["eligibility"] = "not_eligible:unregistered"
        return
    conclusions = []
    for match in entry.get("registered", []):
        if match["assignment"] != task_id:
            conclusions.append("not_assessed:other_assignment")
            continue
        row = next((item for item in rows if item["assignment"] == task_id and item["res_id"] == match["res_id"]), None)
        conclusions.append(row["conclusion"] if row else "not_assessed")
    entry["eligibility"] = conclusions[0] if len(set(conclusions)) == 1 else sorted(set(conclusions))


def walk_entries(roots: Mapping[str, Any]) -> Iterable[dict[str, Any]]:
    for name in ("task", "provider", "scan", "tmp"):
        for root in roots.get(name, []):
            yield from root.get("entries", [])


# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------
class Parser(argparse.ArgumentParser):
    def error(self, message: str) -> None:  # usage errors exit 64
        raise klc.UsageError(message)


def build_parser() -> argparse.ArgumentParser:
    parser = Parser(prog="kos_inventory.py", description="Read-only workspace inventory (exit 0 / 2 / 64).")
    parser.add_argument("assignment_id")
    parser.add_argument("--records-root", action="append", default=[])
    parser.add_argument("--project-root", default=".")
    parser.add_argument("--profile")
    parser.add_argument("--accept-proposed", action="store_true")
    parser.add_argument("--as-of", required=True)
    parser.add_argument("--git-dir", action="append", default=[], required=True)
    parser.add_argument("--task-root", required=True)
    parser.add_argument("--provider-root", action="append", default=[])
    parser.add_argument("--tmp-root", action="append", default=[], required=True)
    parser.add_argument("--scan-root", action="append", default=[], required=True)
    parser.add_argument("--name-only-root", action="append", default=[], required=True)
    parser.add_argument("--repository", metavar="OWNER/REPO")
    parser.add_argument("--observations")
    parser.add_argument("--max-entries", type=int, default=DEFAULT_MAX_ENTRIES)
    return parser


def counts(values: Iterable[Any]) -> dict[str, int]:
    result: dict[str, int] = {}
    for value in values:
        key = value if isinstance(value, str) else json.dumps(value, sort_keys=True)
        result[key] = result.get(key, 0) + 1
    return dict(sorted(result.items()))


def inventory(args: argparse.Namespace, runner: Runner = run, now: Callable[[], datetime] | None = None) -> dict[str, Any]:
    as_of = klc.parse_as_of(args.as_of)
    if args.max_entries < 1:
        raise klc.UsageError("--max-entries must be >= 1")
    args.remote = REMOTE
    ctx = klc.Context(args)
    output: dict[str, Any] = {"assignment_id": args.assignment_id, "as_of": as_of.isoformat()}

    def finish(diagnostics: list[kw.Diagnostic], body: Mapping[str, Any] | None) -> dict[str, Any]:
        if body is not None:
            output.update(body)
        output["tool_result"] = kw.tool_result(TOOL, MODE, diagnostics, non_authoritative=True)
        return output

    diagnostics = list(ctx.diagnostics)
    if ctx.fatal or ctx.assignment is None or ctx.skipped is not None:
        if ctx.skipped is not None:
            output["skipped"] = ctx.skipped
        return finish(diagnostics, None)
    assignments, found = interpreted_assignments(ctx)
    diagnostics.extend(found)
    if kw.exit_code_for(diagnostics) == kw.EXIT_UNKNOWN:
        return finish(diagnostics, None)
    observations = None
    if args.observations is not None:
        observations, found = klc.read_json_file(args.observations)
        if found or not isinstance(observations, Mapping):
            diagnostics.extend(found)
            diagnostics.append(kw.diag("hosting_observation_unavailable", "$observations",
                                       message="--observations must be a readable JSON object"))
            return finish(diagnostics, None)
    try:
        hosting = observe_hosting(ctx, observations, runner)
    except HostingUnavailable as error:
        diagnostics.append(kw.diag("hosting_observation_unavailable", "$hosting", message=str(error)))
        return finish(diagnostics, None)
    host = socket.gethostname()
    tz = as_of.tzinfo or timezone.utc
    prefix = klc.carrier_prefix(ctx) if klc.is_wdoc(ctx) else None
    worktrees, local = git_section(list(args.git_dir), runner)
    attribution = Attribution(assignments, args.task_root)
    roots = {
        "task": [scan_root(args.task_root, attribution, args.max_entries, tz)],
        "provider": [scan_root(root, attribution, args.max_entries, tz) for root in args.provider_root],
        "scan": [scan_root(root, attribution, args.max_entries, tz) for root in args.scan_root],
        "tmp": tmp_roots(list(args.tmp_root), attribution, args.max_entries, tz),
        "name_only": name_only(list(args.name_only_root)),
        "ledger_paths": ledger_paths(assignments, attribution, host, args.max_entries, tz),
    }
    eligible = eligibility(args, assignments, ctx.project_root, host, runner)
    for entry in walk_entries(roots):
        entry_eligibility(entry, eligible["rows"], args.assignment_id)
    by_row = {(item["assignment"], item["res_id"]): item["conclusion"] for item in eligible["rows"]}
    for entry in roots["ledger_paths"]:
        entry["eligibility"] = by_row.get((entry["assignment"], entry["res_id"]), "not_assessed")
    remote = classify_remote(hosting["branches"], hosting["pulls"], assignments, prefix)
    local = annotate_local(local, hosting["pulls"], assignments, prefix)
    entries = list(walk_entries(roots))
    summary = {
        "note": SUMMARY_NOTE,
        "not_scanned": NOT_SCANNED_NOTE,
        "scanned_roots": {"git_dir": sorted(args.git_dir), "task": [args.task_root], "provider": sorted(args.provider_root),
                          "scan": sorted(args.scan_root), "tmp": sorted(args.tmp_root), "name_only": sorted(args.name_only_root)},
        "worktrees": {"total": sum(len(group["worktrees"]) for group in worktrees),
                      "prunable": sum(item["prunable"] for group in worktrees for item in group["worktrees"]),
                      "locked": sum(item["locked"] for group in worktrees for item in group["worktrees"])},
        "local_branches": counts(branch["classification"] for group in local for branch in group["branches"]),
        "remote_branches": counts(item["classification"] for item in remote),
        "root_entries": counts(entry["attribution"] for entry in entries),
        "tmp_report_only": {"count": sum(item.get("report_only", {}).get("count", 0) for item in roots["tmp"]),
                            "lstat_size_total": sum(item.get("report_only", {}).get("lstat_size_total", 0) for item in roots["tmp"])},
        "entries_with_error": sum("error" in entry for entry in entries),
        "eligibility": counts(item["conclusion"] for item in eligible["rows"]),
        "proposed_tokens": sum(item.code == "KOS3418" for item in diagnostics),
    }
    observed = (now or (lambda: datetime.now(tz)))()
    body = {"report_type": "workspace_inventory", "non_authoritative": True, "authority": AUTHORITY_NOTE,
            "observed_at": observed.isoformat(timespec="seconds"), "host": host,
            "hosting": {"source": hosting["source"], "repository": args.repository, "pull_pages": hosting["pull_pages"],
                        "branch_pages": hosting["branch_pages"]},
            "worktrees": worktrees, "local_branches": local, "remote_branches": remote, "roots": roots,
            "eligibility": eligible, "summary": summary}
    return finish(diagnostics, body)


def execute(argv: list[str] | None, runner: Runner = run, now: Callable[[], datetime] | None = None
            ) -> tuple[int, dict[str, Any] | None]:
    try:
        args = build_parser().parse_args(argv)
        output = inventory(args, runner, now)
    except klc.UsageError as error:
        print(f"usage error: {error}", file=sys.stderr)
        return kw.EXIT_USAGE, None
    return output["tool_result"]["exit_code"], output


def main(argv: list[str] | None = None, stdout: Any = None) -> int:
    code, output = execute(argv)
    if output is not None:
        print(kw.dumps(output), file=stdout or sys.stdout)
    return code


if __name__ == "__main__":
    sys.exit(main())
