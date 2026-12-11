#!/usr/bin/env python3
"""kos-sim: L-02 host-local environment lease helper (phase doc KOS-WORKSPACE-001-PHASE-R2, S6; section 4.1 lease rows).

``kos-sim`` is the logical name (D-6); the file is ``scripts/kos_lease.py``. It manages lease files
``<lease-root>/<kind>/<lease_id>.json`` (schema ``kos-lease-file-v1``; default root ``~/.kos/leases``, ``--lease-root``
overrides it) and drives environment operations only through an adapter. The only adapter shipped with the Kit is the
**fake** adapter: it records the requested call and touches nothing on the host (real platform adapters stay in the
adopter's Playbook, design L-02). Subcommands:

* ``acquire``          exclusive create (temporary file + ``link``; an existing file is never overwritten) under a
                       per-kind ``flock``; ``exclusive`` conflicts with every other lease on the same ``resource_id``,
                       several ``shared-read`` leases may coexist (``lease_conflict``, KOS3207). The directory is
                       ``fsync``'d after the link. A crash before ``link`` leaves only a dotfile, which is not a lease.
                       A crash after ``link`` and before that ``fsync`` can drop the directory entry on power loss;
                       concurrent readers still never see a partial JSON file. A corrupt or unreadable file in the kind
                       directory refuses the acquire (``lease_file_invalid``, KOS3204); it is never treated as free.
                       An expired lease is also not free: it still conflicts until reclaim.
* ``renew``            heartbeat by the owner only (the full owner tuple must be equal, ``lease_not_owner``); a lapsed
                       lease is not renewed (``lease_expired``); ``expires_at = heartbeat_at + ttl_seconds``.
* ``release``          by the owner only.
* ``offer-transfer`` / ``accept-transfer``
                       the owner writes a transfer offer naming the receiver ``{task, lane}``; the receiver confirms and
                       takes the lease over atomically without waiting for the TTL (``lease_transfer_unconfirmed``
                       otherwise). Only the owner tuple changes: the lease carries no authorization, so nothing else is
                       inherited.
* ``reclaim``          normally requires both an expired lease and an absent owner (pid not alive, or alive with
                       a different ``pid_start_time`` / ``boot_id``). B10: a future ``acquired_at`` / ``heartbeat_at``
                       or a distant ``expires_at`` beyond the explicit ``--clock-skew-seconds`` allowance (default 300)
                       is reported as ``lease_time_abnormal`` (KOS3212). Such a lease need not expire for reclaim, but
                       an absent owner is still required. The reclaim record is written to
                       ``<kind>/_reclaimed/<lease_id>.<UTC>.json`` before removing the lease, with the default reason
                       ``time_abnormal_owner_absent``. If the owner identity cannot be observed (other host, probe
                       missing) nothing is reclaimed (``lease_owner_identity_unavailable``).
* ``status``           read-only listing (never creates a directory); abnormal-time leases carry ``time_abnormal: true``
                       and the dedicated KOS3212 diagnostic.
* ``op``               environment operation through the adapter: refused on a base device for erase / delete
                       (``erase_or_delete_base_device``) and for every non-read operation, and refused unless the caller
                       owns a live lease on the resource (``operate_non_leased_resource``; ``shared-read`` allows only
                       read operations). FIX-1 (R2S6-01): the base set is resolved from the records (every
                       ``base_env_id`` of the Assignment's ``kos.environment-reservation``; ``--assignment-id`` with
                       ``--records-root`` or the Profile ``record_envelopes.record_roots``); ``--base-env-id`` only adds to
                       it. A destructive operation whose base set cannot be resolved is refused (``record_unreadable``,
                       exit 2). B08: the Profile may also name base devices in an explicit ``base_devices`` block
                       (project-profile-v2) — the parsed block's members join the set (union, only stricter); a Profile
                       without the block (or an unreadable Profile) contributes nothing and today's per-call behaviour
                       stands; an unparseable block refuses with ``profile_base_devices_invalid`` (KOS3213, exit 2).
                       FIX-2 (R2F1-03 part): every ``--records-root`` must be a relative path that stays inside
                       ``--project-root`` and, when the project's Profile (``<project-root>/.kos/project.json``) is
                       readable and lists ``record_envelopes.record_roots``, one of those roots; anything else is a usage
                       error (64). The adapter is called only when no UNKNOWN diagnostic was recorded (decide first) and the
                       operation is not state-changing, or the state-changing operation has no matching
                       ``environment_lease_op`` authorization. The scope object (action, operations, resources,
                       exclude, lease_id) is written once in ``ops/environment-op-authorization.json``. A free-text
                       scope is undecidable and is denied; it is never parsed into that object. The map itself never
                       grants an operation. A missing or malformed map denies every operation except ``inspect``.
                       ``inspect`` stays off the allow path. B07: every non-read operation resolves the base set before
                       the adapter (a missing ``--assignment-id`` is ``record_unreadable``); a resolved set records
                       ``base_set_provenance`` (which rule produced it). Binding the records root to the default-branch
                       commit is still not implemented. No ``kos.environment-lease`` binding
                       kind is added.
* ``hold``             resident helper: acquires with its own pid, renews every ``--heartbeat-interval`` seconds
                       (``<= ttl_seconds / 3``) and releases on exit. Clock and sleep are injectable.

Owner identity (section 4.1): ``pid_start_time`` from Linux ``/proc/<pid>/stat`` field 22 converted with ``btime`` and
``SC_CLK_TCK`` (macOS ``ps -o lstart=``); ``boot_id`` from Linux ``/proc/sys/kernel/random/boot_id`` (macOS
``sysctl -n kern.boottime``). Probes are read-only and injectable. Any lease file that does not match
``kos-lease-file-v1`` (including an unknown ``version``) is refused (``lease_file_invalid``).

Every acquire / renew / release / transfer / reclaim emits a ``lease_event`` (``kos-workspace-reports-v1``) on stdout
for the record writer to append to the Assignment History or an ``evidence`` record; ``hold`` reports the acquire, the
last renew and the release. Exit codes (section 3.3): 0 pass, 1 blocking token, 2 UNKNOWN, 64 usage (including a TTL
outside [60, 3600] or a heartbeat interval above ttl / 3). Output is deterministic JSON (sorted keys) with a
``tool_result``. FIX-1 (R2S6-02 / S6-Q-03): a clock earlier than a lease's ``acquired_at`` / ``heartbeat_at`` (or a
transfer offer's ``offered_at``) is reported as ``lease_file_invalid`` (exit 2, "clock rollback") and nothing is
written; any other internal error is caught and reported as ``lease_file_invalid`` (exit 2) with a ``tool_result``;
``hold`` releases its lease when a renewal fails because of a clock rollback. Standard library only; Python >= 3.10;
POSIX (``fcntl``).
"""

from __future__ import annotations

import argparse
import contextlib
import fcntl
import json
import os
import re
import signal
import socket
import subprocess
import sys
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Callable, Iterator, Mapping

sys.path.insert(0, str(Path(__file__).resolve().parent))

import kos_workspace as kw  # noqa: E402

TOOL = "kos-sim"
DEFAULT_LEASE_ROOT = "~/.kos/leases"
RECLAIMED_DIR = "_reclaimed"
LOCK_NAME = ".lock"
MAX_LEASE_BYTES = 65536
# B09 / R2F1-05: the three sources of lease_file_invalid (KOS3204, exit 2) share one token and are
# distinguished only by the documented message prefix. These are the complete set; every emission
# path in this file goes through invalid_lease_file_message(), clock_rolled_back() or the
# execute() catch, each of which applies exactly one of them.
PREFIX_INVALID_FILE = "invalid lease file: "
PREFIX_CLOCK_ROLLBACK = "clock rollback: "
PREFIX_INTERNAL_ERROR = "internal error "
# B10: tolerate a small, explicit host-clock difference when classifying existing files.
# 300 seconds is the L-02 section 6.6 allowance: long enough for routine host-clock drift,
# and bounded rather than accepting a timestamp that could occupy a resource indefinitely.
# It is not a grace period for the strict mutating-command rollback checks.
DEFAULT_CLOCK_SKEW_SECONDS = 300
LEASE_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$")
OWNER_KEYS = ("task", "lane", "host", "runtime_instance", "pid", "pid_start_time", "boot_id")
READ_OPS = frozenset({"inspect", "clone"})
DESTRUCTIVE_OPS = frozenset({"erase", "delete", "erase_clone", "delete_clone"})
ADAPTER_OPS = READ_OPS | DESTRUCTIVE_OPS | frozenset({"boot", "shutdown", "install", "test"})
RESERVATION = "kos.environment-reservation"
# FIX-1 R2S6-01: the one token kos-sim reports outside the S6 set; emitted through kw.diag (existing code KOS3419,
# exit 2) so the S6 tool-guard literal set of Lease.add stays unchanged. FIX-2 R2F1-06: besides its own literals kos-sim
# forwards the record-loading tokens of the shared library (record_unreadable, extension_namespace_unknown,
# extension_version_unsupported, extension_schema_invalid; proposed_version_non_authoritative is filtered, never
# forwarded); FORWARDED_TOKENS names them and the FIX-2 guard test checks the tokens actually emitted.
BASE_SET_UNRESOLVED_TOKEN = "record_unreadable"
FORWARDED_TOKENS = frozenset({"record_unreadable", "extension_namespace_unknown", "extension_version_unsupported", "extension_schema_invalid"})
OP_AUTHORIZATION_MAP = Path(__file__).resolve().parent.parent / "ops" / "environment-op-authorization.json"
ENVIRONMENT_LEASE_OP = "environment_lease_op"
SCOPE_KEYS = frozenset({"action", "operations", "resources", "exclude", "lease_id"})


def state_changing_ops() -> frozenset[str] | None:
    """State-changing operations the map lists, or None when the map cannot be read.

    The map never grants an operation. None means the file is missing or malformed, so the caller
    denies every operation except ``inspect``.
    """
    try:
        data = json.loads(OP_AUTHORIZATION_MAP.read_text(encoding="utf-8"))
        rows = data["operations"]
        if not isinstance(rows, list) or not rows:
            return None
        changing: set[str] = set()
        seen: set[str] = set()
        for row in rows:
            if not isinstance(row, dict):
                return None
            op = row.get("op")
            if not isinstance(op, str) or op not in ADAPTER_OPS or op in seen:
                return None
            if not isinstance(row.get("state_changing"), bool):
                return None
            seen.add(op)
            if row["state_changing"]:
                changing.add(op)
        if seen != set(ADAPTER_OPS):
            return None
        return frozenset(changing)
    except (OSError, json.JSONDecodeError, TypeError, KeyError):
        return None


def operation_admitted(row: dict) -> bool:
    """A map row never admits an operation.

    Naming ``environment_lease_op`` or setting ``scope_admission`` to ``allow`` in the map is not an
    authorization. Admission is ``environment_scope_denial`` on a real record. The argument is unused.
    """
    del row
    return False


def environment_scope_denial(record: Mapping[str, Any] | None, *, op: str, resource_id: str, lease_id: str,
                             issuer: str | None, allowed_ops: frozenset[str]) -> tuple[str, str] | None:
    """None when the record admits ``op``; otherwise ``(token, message)``.

    Free text is denied and never parsed. An exclusion wins. A missing or mismatched action, target,
    issuer, operation, resource, or lease id denies. ``inspect`` is not an admissible operation name.
    """
    if not isinstance(record, Mapping):
        return ("authorization_action_mismatch", f"{op} has no authorization record; a missing field is denied")
    body = record.get("authorization")
    if not isinstance(body, Mapping):
        return ("authorization_action_mismatch", f"{op} authorization has no body")
    if body.get("action") != ENVIRONMENT_LEASE_OP:
        return ("authorization_action_mismatch", f"action {body.get('action')!r} != {ENVIRONMENT_LEASE_OP!r}")
    if body.get("target") != resource_id:
        return ("authorization_target_mismatch", f"target {body.get('target')!r} != resource {resource_id!r}")
    if not isinstance(issuer, str) or not issuer or body.get("issuer_role") != issuer:
        return ("authorization_issuer_mismatch", f"issuer_role {body.get('issuer_role')!r} != {issuer!r}")
    scope = body.get("scope")
    if isinstance(scope, str) or not isinstance(scope, Mapping):
        return ("authorization_action_mismatch", f"{op} free-text scope is undecidable and is denied")
    if set(scope) != SCOPE_KEYS or scope.get("action") != ENVIRONMENT_LEASE_OP:
        return ("authorization_action_mismatch", f"{op} scope is not the adopted environment_lease_op object")
    operations = scope.get("operations")
    resources = scope.get("resources")
    exclude = scope.get("exclude")
    if (not isinstance(operations, list) or not isinstance(resources, list) or not isinstance(exclude, list)
            or any(not isinstance(name, str) or name not in allowed_ops for name in operations)
            or any(not isinstance(name, str) or not name for name in resources)):
        return ("authorization_action_mismatch", f"{op} scope lists an operation or resource the map does not admit")
    for item in exclude:
        if not isinstance(item, Mapping) or set(item) != {"operation", "resource"}:
            return ("authorization_action_mismatch", f"{op} exclude entry is not {{operation, resource}}")
        if item.get("operation") == op and item.get("resource") == resource_id:
            return ("authorization_action_mismatch", f"{op} on {resource_id} is excluded and exclusion wins")
    if op not in operations:
        return ("authorization_action_mismatch", f"{op} is not in scope.operations")
    if resource_id not in resources:
        return ("authorization_target_mismatch", f"{resource_id} is not in scope.resources")
    if scope.get("lease_id") != lease_id:
        return ("authorization_action_mismatch", f"lease_id {scope.get('lease_id')!r} != live lease {lease_id!r}")
    return None


class UsageError(Exception):
    pass


Runner = Callable[[list[str]], "tuple[int, str, str]"]


def run(command: list[str]) -> tuple[int, str, str]:
    try:
        completed = subprocess.run(command, capture_output=True, text=True, timeout=30, check=False)
    except (OSError, subprocess.TimeoutExpired) as error:
        return 127, "", str(error)
    return completed.returncode, completed.stdout, completed.stderr


def iso(moment: datetime) -> str:
    return moment.astimezone(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def stamp(moment: datetime) -> str:
    return moment.astimezone(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


class Probes:
    """Read-only host probes: clock, sleep, host name, boot ID, pid liveness and pid start time (section 4.1)."""

    def __init__(self, runner: Runner = run, platform: str | None = None, proc_root: str = "/proc",
                 clk_tck: int | None = None) -> None:
        self.runner = runner
        self.platform = platform or sys.platform
        self.proc_root = Path(proc_root)
        self._clk_tck = clk_tck

    def now(self) -> datetime:
        return datetime.now(timezone.utc)

    def sleep(self, seconds: float) -> None:
        import time
        time.sleep(seconds)

    def hostname(self) -> str:
        return socket.gethostname()

    def _read(self, path: Path) -> str | None:
        try:
            return path.read_text(encoding="utf-8", errors="strict")
        except (OSError, UnicodeDecodeError):
            return None

    def boot_id(self) -> str | None:
        if self.platform.startswith("linux"):
            text = self._read(self.proc_root / "sys" / "kernel" / "random" / "boot_id")
            return text.strip() or None if text is not None else None
        if self.platform == "darwin":
            code, out, _err = self.runner(["sysctl", "-n", "kern.boottime"])
            return out.strip() or None if code == 0 else None
        return None

    def pid_alive(self, pid: int) -> bool | None:
        if self.platform.startswith("linux"):
            if not self.proc_root.is_dir():
                return None
            return (self.proc_root / str(pid)).is_dir()
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            return False
        except PermissionError:
            return True
        except OSError:
            return None
        return True

    def pid_start_time(self, pid: int) -> str | None:
        if self.platform.startswith("linux"):
            stat_text = self._read(self.proc_root / str(pid) / "stat")
            host_stat = self._read(self.proc_root / "stat")
            if stat_text is None or host_stat is None or ")" not in stat_text:
                return None
            fields = stat_text[stat_text.rindex(")") + 1:].split()
            btime = [line.split()[1] for line in host_stat.splitlines() if line.startswith("btime ") and len(line.split()) == 2]
            try:
                hz = self._clk_tck or os.sysconf("SC_CLK_TCK")
                ticks = int(fields[19])  # field 22 of /proc/<pid>/stat (fields 3.. follow the comm field)
                boot = int(btime[0])
            except (IndexError, ValueError, OSError):
                return None
            if hz <= 0 or ticks < 0:
                return None
            seconds, rest = divmod(ticks, hz)
            started = datetime.fromtimestamp(boot + seconds, timezone.utc) + timedelta(milliseconds=rest * 1000 // hz)
            return started.isoformat(timespec="milliseconds").replace("+00:00", "Z")
        if self.platform == "darwin":
            code, out, _err = self.runner(["ps", "-o", "lstart=", "-p", str(pid)])
            return " ".join(out.split()) or None if code == 0 else None
        return None


class FakeAdapter:
    """The only Kit adapter: records each environment operation and performs nothing on the host."""

    name = "fake"

    def __init__(self) -> None:
        self.calls: list[dict[str, Any]] = []

    def execute(self, op: str, kind: str, resource_id: str) -> dict[str, Any]:
        call = {"adapter": self.name, "op": op, "kind": kind, "resource_id": resource_id, "performed": False}
        self.calls.append(call)
        return call


class Store:
    """Lease files of one kind below the lease root; every write is atomic and never follows a symlink."""

    def __init__(self, root: Path, kind: str) -> None:
        self.root = root
        self.kind = kind
        self.dir = root / kind

    def _check_dirs(self) -> None:
        """Refuse a symlink at the lease root, the kind directory, ``_reclaimed``, or any ancestor of the root.

        Ancestors are checked with ``lstat`` (``Path.is_symlink``), not ``resolve()``, so a parent link is not followed.
        """
        for path in (self.root, self.dir, self.dir / RECLAIMED_DIR):
            if path.is_symlink():
                raise UsageError(f"{path} is a symlink")
        parent = self.root.parent
        seen: set[Path] = set()
        while parent not in seen:
            seen.add(parent)
            if parent.is_symlink():
                raise UsageError(f"{parent} is a symlink")
            if parent.parent == parent:
                break
            parent = parent.parent

    def ensure(self) -> None:
        self._check_dirs()
        os.makedirs(self.dir, mode=0o700, exist_ok=True)

    def exists(self) -> bool:
        self._check_dirs()
        return self.dir.is_dir()

    @contextlib.contextmanager
    def lock(self) -> Iterator[None]:
        fd = os.open(self.dir / LOCK_NAME, os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW, 0o600)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX)
            yield
        finally:
            fcntl.flock(fd, fcntl.LOCK_UN)
            os.close(fd)

    def path(self, lease_id: str) -> Path:
        return self.dir / f"{lease_id}.json"

    def load(self, lease_id: str) -> tuple[dict[str, Any] | None, list[str]]:
        """(lease, []) for a valid file, (None, []) when absent, (None, errors) when it is not a valid lease file."""
        path = self.path(lease_id)
        try:
            fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
        except FileNotFoundError:
            return None, []
        except OSError as error:
            return None, [f"unreadable: {error.strerror or error}"]
        with os.fdopen(fd, "rb") as handle:
            data = handle.read(MAX_LEASE_BYTES + 1)
        if len(data) > MAX_LEASE_BYTES:
            return None, ["lease file exceeds 64 KiB"]
        try:
            value = json.loads(data.decode("utf-8"), parse_constant=_reject_constant)
        except (UnicodeDecodeError, ValueError) as error:
            return None, [f"not JSON: {error}"]
        errors = kw.evaluate_lease_file(value)
        if not errors and (value["lease_id"] != lease_id or value["kind"] != self.kind):
            errors = ["lease_id / kind do not match the file location"]
        return (None, list(errors)) if errors else (value, [])

    def scan(self) -> list[tuple[str, dict[str, Any] | None, list[str]]]:
        if not self.dir.is_dir():
            return []
        found = []
        for entry in sorted(os.listdir(self.dir)):
            if entry.startswith((".", "_")) or not entry.endswith(".json"):
                continue
            lease_id = entry[: -len(".json")]
            value, errors = self.load(lease_id)
            if value is None and not errors:
                continue
            found.append((lease_id, value, errors))
        return found

    def _write_new(self, path: Path, value: Mapping[str, Any]) -> None:
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(kw.dumps(value) + "\n")
            handle.flush()
            os.fsync(handle.fileno())

    def _fsync_dir(self, directory: Path) -> None:
        """Durability of the directory entry. Not atomic with the preceding link/replace/unlink.

        If this fails or the process dies before it returns, the caller must not treat the update as durable.
        The name swap itself (``link`` / ``replace``) is still atomic for concurrent readers on the same filesystem.
        """
        fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)

    def _temp(self, lease_id: str) -> Path:
        return self.dir / f".{lease_id}.{uuid.uuid4().hex}.tmp"

    def create(self, value: Mapping[str, Any]) -> bool:
        """Exclusive create: the complete file appears via ``link`` or not at all; an existing lease is never replaced.

        Returns True only after the kind directory has been ``fsync``'d. False means the final name already existed
        (the loser of a same-``lease_id`` race). A crash before ``link`` does not publish a lease.
        """
        temp = self._temp(value["lease_id"])
        self._write_new(temp, value)
        linked = False
        try:
            os.link(temp, self.path(value["lease_id"]))
            linked = True
        except FileExistsError:
            return False
        finally:
            try:
                os.unlink(temp)
            except FileNotFoundError:
                pass
        if linked:
            self._fsync_dir(self.dir)
        return True

    def replace(self, value: Mapping[str, Any]) -> None:
        temp = self._temp(value["lease_id"])
        self._write_new(temp, value)
        os.replace(temp, self.path(value["lease_id"]))
        # Readers see the old file or the new file, never a torn write. Durability of the new name waits for this fsync.
        self._fsync_dir(self.dir)

    def remove(self, lease_id: str) -> None:
        os.unlink(self.path(lease_id))
        self._fsync_dir(self.dir)

    def write_reclaim(self, record: Mapping[str, Any], moment: datetime) -> Path | None:
        directory = self.dir / RECLAIMED_DIR
        os.makedirs(directory, mode=0o700, exist_ok=True)
        path = directory / f"{record['lease_id']}.{stamp(moment)}.json"
        try:
            self._write_new(path, record)
        except FileExistsError:
            return None
        self._fsync_dir(directory)
        return path


def _reject_constant(name: str) -> Any:
    raise ValueError(f"non-finite number {name}")


def lease_expired(lease: Mapping[str, Any], now: datetime) -> bool:
    return now >= kw.parse_datetime(lease["expires_at"])


def owner_state(owner: Mapping[str, Any], probes: Probes) -> str:
    """``present`` / ``absent`` / ``unknown`` for a recorded owner tuple (V-L02-8, V-L02-13)."""
    if owner.get("host") != probes.hostname():
        return "unknown"
    boot = probes.boot_id()
    if boot is None:
        return "unknown"
    if boot != owner.get("boot_id"):
        return "absent"
    alive = probes.pid_alive(owner["pid"])
    if alive is None:
        return "unknown"
    if not alive:
        return "absent"
    started = probes.pid_start_time(owner["pid"])
    if started is None:
        return "unknown"
    return "present" if started == owner.get("pid_start_time") else "absent"


def same_owner(left: Mapping[str, Any], right: Mapping[str, Any]) -> bool:
    return all(left.get(key) == right.get(key) for key in OWNER_KEYS) and set(left) == set(right)


class Parser(argparse.ArgumentParser):
    def error(self, message: str) -> None:  # type: ignore[override]
        raise UsageError(message)


def _ttl(text: str) -> int:
    try:
        value = int(text)
    except ValueError as error:
        raise argparse.ArgumentTypeError("must be an integer") from error
    if not kw.LEASE_TTL_MIN <= value <= kw.LEASE_TTL_MAX:
        raise argparse.ArgumentTypeError(f"must be within [{kw.LEASE_TTL_MIN}, {kw.LEASE_TTL_MAX}]")
    return value


def _clock_skew(text: str) -> int:
    try:
        value = int(text)
    except ValueError as error:
        raise argparse.ArgumentTypeError("must be an integer") from error
    if value < 0:
        raise argparse.ArgumentTypeError("must be >= 0")
    return value


def _lease_id(text: str) -> str:
    if not LEASE_ID.match(text):
        raise argparse.ArgumentTypeError("must match [A-Za-z0-9][A-Za-z0-9._-]{0,127}")
    return text


def _kind(text: str) -> str:
    if text in kw.ENV_KINDS or (len(text) <= 128 and kw.ADOPTER_KIND.match(text) and not text.startswith("kos.")):
        return text
    raise argparse.ArgumentTypeError("must be simulator, device, port or an adopter <namespace>.<kind>")


def _text(text: str) -> str:
    if not text.strip() or len(text) > kw.MAX_TEXT or kw.PLACEHOLDER.match(text):
        raise argparse.ArgumentTypeError("must be non-empty text")
    return text


def _pid(text: str) -> int:
    try:
        value = int(text)
    except ValueError as error:
        raise argparse.ArgumentTypeError("must be an integer") from error
    if value < 1:
        raise argparse.ArgumentTypeError("must be >= 1")
    return value


def build_parser() -> argparse.ArgumentParser:
    parser = Parser(prog="kos_lease.py", description="kos-sim: L-02 host-local environment lease helper (fake adapter).")
    commands = parser.add_subparsers(dest="command", parser_class=Parser)
    commands.required = True

    def common(sub: argparse.ArgumentParser, *, owner: bool = True, lease_id: bool = True) -> None:
        sub.add_argument("--lease-root", default=DEFAULT_LEASE_ROOT, help="lease root (default ~/.kos/leases)")
        sub.add_argument("--clock-skew-seconds", type=_clock_skew, default=DEFAULT_CLOCK_SKEW_SECONDS,
                         help=f"allowed future timestamp drift when inspecting existing leases (default {DEFAULT_CLOCK_SKEW_SECONDS})")
        sub.add_argument("--kind", required=True, type=_kind)
        if lease_id:
            sub.add_argument("--lease-id", required=True, type=_lease_id)
        if owner:
            sub.add_argument("--task", required=True, type=_text)
            sub.add_argument("--lane", required=True, type=_text)
            sub.add_argument("--runtime-instance", required=True, type=_text)
            sub.add_argument("--owner-pid", type=_pid, help="pid of the resident helper holding the lease (default: this process)")

    acquire = commands.add_parser("acquire")
    common(acquire, lease_id=False)
    acquire.add_argument("--lease-id", type=_lease_id)
    acquire.add_argument("--resource-id", required=True, type=_text)
    acquire.add_argument("--mode", choices=sorted(kw.LEASE_MODES), default="exclusive")
    acquire.add_argument("--ttl-seconds", type=_ttl, default=kw.LEASE_TTL_DEFAULT)
    acquire.add_argument("--purpose", required=True, type=_text)

    hold = commands.add_parser("hold")
    common(hold, lease_id=False)
    hold.add_argument("--lease-id", type=_lease_id)
    hold.add_argument("--resource-id", required=True, type=_text)
    hold.add_argument("--mode", choices=sorted(kw.LEASE_MODES), default="exclusive")
    hold.add_argument("--ttl-seconds", type=_ttl, default=kw.LEASE_TTL_DEFAULT)
    hold.add_argument("--purpose", required=True, type=_text)
    hold.add_argument("--heartbeat-interval", type=int, help="seconds between renewals (default ttl // 3; at most ttl / 3)")
    hold.add_argument("--beats", type=int, default=0, help="renewals before releasing (0 = until interrupted)")

    for name in ("renew", "release"):
        common(commands.add_parser(name))
    reclaim = commands.add_parser("reclaim")
    common(reclaim)
    reclaim.add_argument("--reason", type=_text, default="expired_and_owner_absent")
    offer = commands.add_parser("offer-transfer")
    common(offer)
    offer.add_argument("--to-task", required=True, type=_text)
    offer.add_argument("--to-lane", required=True, type=_text)
    common(commands.add_parser("accept-transfer"))
    status = commands.add_parser("status")
    common(status, owner=False, lease_id=False)
    op = commands.add_parser("op")
    common(op)
    op.add_argument("--resource-id", required=True, type=_text)
    op.add_argument("--op", required=True, choices=sorted(ADAPTER_OPS))
    op.add_argument("--base-env-id", action="append", default=[], type=_text,
                    help="additional base / golden device (read-only template); adds to the base set from the records")
    op.add_argument("--assignment-id", type=_text, help="Assignment whose kos.environment-reservation names the base devices")
    op.add_argument("--project-root", default=".")
    op.add_argument("--records-root", action="append", default=[])
    op.add_argument("--profile")
    op.add_argument("--accept-proposed", action="store_true")
    op.add_argument("--adapter", choices=["fake"], default="fake")
    op.add_argument("--authorization-id", type=_text, help="authorization record that must admit a state-changing op")
    op.add_argument("--issuer-role", type=_text, help="must equal that record's issuer_role")
    return parser


def parse_options(argv: list[str] | None) -> argparse.Namespace:
    options = build_parser().parse_args(argv)
    if options.command == "hold":
        limit = options.ttl_seconds / kw.LEASE_HEARTBEAT_DIVISOR
        if options.heartbeat_interval is None:
            options.heartbeat_interval = options.ttl_seconds // kw.LEASE_HEARTBEAT_DIVISOR
        if not 1 <= options.heartbeat_interval <= limit:
            raise UsageError(f"--heartbeat-interval must be within [1, ttl_seconds / {kw.LEASE_HEARTBEAT_DIVISOR}] = [1, {limit:g}]")
        if options.beats < 0:
            raise UsageError("--beats must be >= 0")
        if options.owner_pid is not None:
            raise UsageError("hold always holds the lease with its own pid; --owner-pid is not accepted")
    options.lease_root = Path(os.path.expanduser(options.lease_root))
    return options


class Lease:
    """One kos-sim invocation."""

    def __init__(self, options: argparse.Namespace, probes: Probes, adapter: FakeAdapter) -> None:
        self.o = options
        self.probes = probes
        self.adapter = adapter
        self.store = Store(options.lease_root, options.kind)
        self.diags: list[kw.Diagnostic] = []
        self.events: list[dict[str, Any]] = []
        self.out: dict[str, Any] = {}

    # ------------------------------------------------------------------ helpers
    def add(self, token: str, path: str, message: str, res_id: str | None = None) -> None:
        self.diags.append(kw.diag(token, path, res_id, message))

    def now(self) -> datetime:
        return self.probes.now().astimezone(timezone.utc).replace(microsecond=0)

    def caller(self, pid: int | None = None) -> dict[str, Any] | None:
        pid = pid or self.o.owner_pid or os.getpid()
        started, boot = self.probes.pid_start_time(pid), self.probes.boot_id()
        if started is None or boot is None:
            self.add("lease_owner_identity_unavailable", "$.owner", f"pid_start_time / boot_id of pid {pid} not observable")
            return None
        return {"task": self.o.task, "lane": self.o.lane, "host": self.probes.hostname(), "runtime_instance": self.o.runtime_instance,
                "pid": pid, "pid_start_time": started, "boot_id": boot}

    def event(self, name: str, lease: Mapping[str, Any], owner: Mapping[str, Any], at: datetime, detail: dict[str, Any] | None = None,
              expires: bool = True) -> None:
        item: dict[str, Any] = {"report_type": "lease_event", "event": name, "lease_id": lease["lease_id"], "kind": lease["kind"],
                                "resource_id": lease["resource_id"], "owner": dict(owner), "at": iso(at)}
        if expires:
            item["expires_at"] = lease["expires_at"]
        if detail:
            item["detail"] = detail
        errors = kw.evaluate_report(item)
        if errors:
            raise RuntimeError(f"lease_event does not match kos-workspace-reports-v1: {errors}")
        self.events.append(item)

    def existing(self, lease_id: str) -> dict[str, Any] | None:
        """Load a lease for a mutating command; records lease_absent / lease_file_invalid."""
        lease, errors = self.store.load(lease_id) if self.store.exists() else (None, [])
        path = str(self.store.path(lease_id))
        if errors:
            self.invalid_file(path, errors, lease_id)
        elif lease is None:
            self.add("lease_absent", path, "no lease file", lease_id)
        return lease

    def invalid_file(self, path: str, errors: list[str], lease_id: str | None = None) -> None:
        """The one emitter for the invalid-file source of lease_file_invalid (B09 / R2F1-05): the message
        carries the documented ``invalid lease file:`` prefix so callers can tell the three sources apart."""
        self.add("lease_file_invalid", path, PREFIX_INVALID_FILE + "; ".join(errors), lease_id)

    def _checked(self, lease: Mapping[str, Any]) -> dict[str, Any]:
        errors = kw.evaluate_lease_file(lease)
        if errors:
            raise RuntimeError(f"kos-sim built an invalid lease file: {errors}")
        return dict(lease)

    def clock_rolled_back(self, lease: Mapping[str, Any], now: datetime, path: str) -> bool:
        """FIX-1 R2S6-02 / S6-Q-03: ``now`` earlier than ``acquired_at`` / ``heartbeat_at`` (or a transfer offer's
        ``offered_at``) is a clock rollback: lease_file_invalid (exit 2), nothing is written."""
        moments = [("acquired_at", lease.get("acquired_at")), ("heartbeat_at", lease.get("heartbeat_at"))]
        offer = lease.get("transfer_offer")
        if isinstance(offer, Mapping):
            moments.append(("transfer_offer.offered_at", offer.get("offered_at")))
        for name, value in moments:
            if isinstance(value, str) and now < kw.parse_datetime(value):
                self.add("lease_file_invalid", path,
                         PREFIX_CLOCK_ROLLBACK + f"now {iso(now)} is earlier than {name} {value}; nothing written",
                         lease.get("lease_id"))
                return True
        return False

    def time_abnormal(self, lease: Mapping[str, Any], now: datetime) -> str | None:
        """Return the abnormal-time reason, or None for a lease within the configured skew.

        A normal lease expires one TTL after its last heartbeat. Thus an acquisition or
        heartbeat beyond now + skew, or an expiry beyond heartbeat + TTL + skew, is not
        normal clock drift.
        The skew allowance classifies existing files only; it never weakens clock_rolled_back.
        """
        skew = timedelta(seconds=self.o.clock_skew_seconds)
        heartbeat = kw.parse_datetime(lease["heartbeat_at"])
        acquired = kw.parse_datetime(lease["acquired_at"])
        # The schema requires heartbeat >= acquired, so check acquisition first to avoid
        # having the necessarily future heartbeat hide the more precise acquisition reason.
        if acquired > now + skew:
            return f"acquired_at {lease['acquired_at']} is later than now {iso(now)} plus clock skew {self.o.clock_skew_seconds}s"
        if heartbeat > now + skew:
            return f"heartbeat_at {lease['heartbeat_at']} is later than now {iso(now)} plus clock skew {self.o.clock_skew_seconds}s"
        if kw.parse_datetime(lease["expires_at"]) > heartbeat + timedelta(seconds=lease["ttl_seconds"]) + skew:
            return f"expires_at {lease['expires_at']} is unreasonably far beyond heartbeat_at plus ttl_seconds"
        return None

    def bind_records_roots(self, project_root: Path, roots: list[str]) -> None:
        """FIX-2 R2F1-03 / FIX1-Q-04 (record-root part): an operator-chosen ``--records-root`` cannot point the base-set
        lookup at records outside the project: each root must be relative, resolve inside ``project_root`` and, when the
        project's own Profile names ``record_envelopes.record_roots``, be one of them. Otherwise ``UsageError`` (64).
        Binding to the records of the default-branch commit is not implemented (known limitation)."""
        listed: set[str] | None = None
        try:
            profile = json.loads((project_root / ".kos" / "project.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            profile = None
        envelopes = profile.get("record_envelopes") if isinstance(profile, Mapping) else None
        if isinstance(envelopes, Mapping) and isinstance(envelopes.get("record_roots"), list):
            listed = {os.path.normpath(item) for item in envelopes["record_roots"] if isinstance(item, str)}
        for root in roots:
            resolved = (project_root / root).resolve()
            if os.path.isabs(root) or (resolved != project_root and project_root not in resolved.parents):
                raise UsageError(f"--records-root {root!r} must be a relative path inside --project-root {project_root}")
            if listed is not None and os.path.normpath(root) not in listed:
                raise UsageError(f"--records-root {root!r} is not one of the Profile record_envelopes.record_roots {sorted(listed)}")

    def base_set(self) -> set[str] | None:
        """FIX-1 R2S6-01: base devices from the records plus ``--base-env-id``; ``None`` (with diagnostics) when the records
        cannot be resolved. B08: the Profile ``base_devices`` block, when present, contributes its members too — the union
        is only ever stricter (more devices are protected as base). A Profile that is absent, unreadable or without the
        block contributes nothing and today's per-call behaviour stands; a block that is present but unparseable refuses
        with ``profile_base_devices_invalid`` (KOS3213) before anything else is decided."""
        o = self.o
        base = set(o.base_env_id)
        unresolved = lambda message: self.diags.append(kw.diag(BASE_SET_UNRESOLVED_TOKEN, "$.base_env_id", o.resource_id, message))  # noqa: E731
        # B08: read the Profile once, up front. The base_devices block is checked before the B07 no-assignment
        # refusal so an unparseable block always names its own diagnostic code, whatever else is wrong.
        project_root = Path(o.project_root).resolve()
        profile_path = Path(o.profile) if o.profile else project_root / ".kos" / "project.json"
        profile_error = None
        profile = None
        if profile_path.exists():
            try:
                profile = json.loads(profile_path.read_text(encoding="utf-8"))
            except (OSError, ValueError) as error:
                profile_error = str(error)
        from_profile = kw.profile_base_devices(profile)
        if from_profile is not None and not isinstance(from_profile, list):
            self.add("profile_base_devices_invalid", str(profile_path),
                     f"{profile_path}: base_devices is present but unparseable; base operations are denied")
            return None
        if from_profile:
            base.update(from_profile)
        if not o.assignment_id:
            # B07: no Assignment means the set cannot be named. Record that, then refuse.
            self.out["base_set_provenance"] = {
                "rule": "unresolved_without_assignment",
                "assignment_id": None,
                "cli_base_env_id": sorted(set(o.base_env_id)),
                "reservation_base_env_id": [],
                "records_binding": "working_tree_profile_roots",
                # B08: ``[]`` stays ``[]`` — an explicit empty block is a statement ("no bases"), not an absence.
                "profile_base_devices": sorted(from_profile) if from_profile is not None else None,
            }
            unresolved("base set not resolvable: no --assignment-id (the records name the base devices)")
            return None
        roots = list(o.records_root)
        self.bind_records_roots(project_root, roots)
        if not roots:
            envelopes = profile.get("record_envelopes") if isinstance(profile, Mapping) else None
            roots = envelopes.get("record_roots") if isinstance(envelopes, Mapping) else None
            if not (isinstance(roots, list) and roots and all(isinstance(item, str) for item in roots)):
                detail = f" ({profile_error})" if profile_error else ""
                unresolved(f"base set not resolvable: no --records-root and the Profile is not readable or has no "
                           f"record_envelopes.record_roots{detail}")
                return None
        records, found = kw.load_records_checked(project_root, roots)
        if found:
            self.diags.extend(found)
            return None
        assignment = next((item for item in records if item.get("record_id") == o.assignment_id and item.get("record_type") == "assignment"), None)
        if assignment is None:
            unresolved(f"base set not resolvable: Assignment {o.assignment_id} not found under {roots}")
            return None
        extensions = assignment.get("extensions") if isinstance(assignment.get("extensions"), Mapping) else {}
        if RESERVATION not in extensions:
            unresolved(f"base set not resolvable: {o.assignment_id} has no {RESERVATION} extension")
            return None
        view = kw.interpret_extensions(assignment, "$assignment", accept_proposed=o.accept_proposed, record_type="assignment")
        blocking = [item for item in view.diagnostics if item.exit_code != kw.EXIT_PASS and item.token != "proposed_version_non_authoritative"]
        reservation = view.values.get(RESERVATION)
        if blocking or not isinstance(reservation, Mapping) or not isinstance(reservation.get("reservations"), list):
            self.diags.extend(blocking)
            unresolved(f"base set not resolvable: {RESERVATION} of {o.assignment_id} is not interpretable")
            return None
        from_reservation: set[str] = set()
        for item in reservation["reservations"]:
            if isinstance(item, Mapping) and isinstance(item.get("base_env_id"), str):
                from_reservation.add(item["base_env_id"])
                base.add(item["base_env_id"])
        # B07: the set used to be only ``base_set``. The rule that produced it is recorded beside it.
        # ``records_binding`` is the working tree under the bound roots, not the default-branch commit
        # (that binding is still the open half of R2F1-03).
        self.out["base_set"] = sorted(base)
        self.out["base_set_provenance"] = {
            "rule": "assignment_reservation_plus_cli",
            "assignment_id": o.assignment_id,
            "cli_base_env_id": sorted(set(o.base_env_id)),
            "reservation_base_env_id": sorted(from_reservation),
            "records_binding": "working_tree_profile_roots",
            # B08: members contributed by the Profile base_devices block. ``[]`` (an explicit empty block)
            # is kept as-is — it is a statement, not an absence; None means the Profile contributed nothing.
            "profile_base_devices": sorted(from_profile) if from_profile is not None else None,
        }
        return base

    # ------------------------------------------------------------------ commands
    def acquire(self, pid: int | None = None) -> dict[str, Any] | None:
        owner = self.caller(pid)
        if owner is None:
            return None
        self.store.ensure()
        now = self.now()
        lease = self._checked({
            "version": kw.SUPPORTED_VERSION, "lease_id": self.o.lease_id or f"lease-{uuid.uuid4().hex}", "kind": self.o.kind,
            "resource_id": self.o.resource_id, "owner": owner, "mode": self.o.mode, "acquired_at": iso(now), "heartbeat_at": iso(now),
            "ttl_seconds": self.o.ttl_seconds, "expires_at": iso(now + timedelta(seconds=self.o.ttl_seconds)), "purpose": self.o.purpose,
        })
        with self.store.lock():
            for lease_id, value, errors in self.store.scan():
                path = str(self.store.path(lease_id))
                if errors:
                    self.invalid_file(path, errors, lease_id)
                    continue
                abnormal = self.time_abnormal(value, now)
                if abnormal is not None:
                    # An abnormal timestamp must not masquerade as an ordinary conflict:
                    # that would leave the resource unusable with no documented recovery.
                    self.add("lease_time_abnormal", path, abnormal + "; inspect with status and reclaim after confirming the owner is absent", lease_id)
                elif value["resource_id"] == lease["resource_id"] and (lease["mode"] == "exclusive" or value["mode"] == "exclusive"):
                    self.add("lease_conflict", path,
                             f"{value['mode']} lease {lease_id} holds {value['resource_id']}; requested {lease['mode']}", lease_id)
            if self.diags:
                return None
            if not self.store.create(lease):
                self.add("lease_conflict", str(self.store.path(lease["lease_id"])), "lease file already exists", lease["lease_id"])
                return None
        self.event("acquire", lease, owner, now, {"mode": lease["mode"], "ttl_seconds": lease["ttl_seconds"]})
        self.out["lease"] = lease
        self.out["lease_path"] = str(self.store.path(lease["lease_id"]))
        return lease

    def renew(self, pid: int | None = None, lease_id: str | None = None) -> dict[str, Any] | None:
        owner = self.caller(pid)
        if owner is None:
            return None
        lease_id = lease_id or self.o.lease_id
        if not self.store.exists():
            return self.existing(lease_id)
        with self.store.lock():
            lease = self.existing(lease_id)
            if lease is None:
                return None
            now = self.now()
            path = str(self.store.path(lease_id))
            if not same_owner(owner, lease["owner"]):
                self.add("lease_not_owner", path, "only the owner (full owner tuple) renews", lease_id)
                return None
            if self.clock_rolled_back(lease, now, path):
                self.out["clock_rollback"] = True
                return None
            if lease_expired(lease, now):
                self.add("lease_expired", path, f"lease expired at {lease['expires_at']}; acquire again", lease_id)
                return None
            lease = self._checked({**lease, "heartbeat_at": iso(now), "expires_at": iso(now + timedelta(seconds=lease["ttl_seconds"]))})
            self.store.replace(lease)
        self.event("renew", lease, owner, now)
        self.out["lease"] = lease
        return lease

    def release(self, pid: int | None = None, lease_id: str | None = None) -> None:
        owner = self.caller(pid)
        if owner is None:
            return
        lease_id = lease_id or self.o.lease_id
        if not self.store.exists():
            self.existing(lease_id)
            return
        with self.store.lock():
            lease = self.existing(lease_id)
            if lease is None:
                return
            if not same_owner(owner, lease["owner"]):
                self.add("lease_not_owner", str(self.store.path(lease_id)), "only the owner (full owner tuple) releases", lease_id)
                return
            now = self.now()
            self.store.remove(lease_id)
        self.event("release", lease, owner, now, {"expired": lease_expired(lease, now)})

    def offer_transfer(self) -> None:
        owner = self.caller()
        if owner is None:
            return
        if not self.store.exists():
            self.existing(self.o.lease_id)
            return
        with self.store.lock():
            lease = self.existing(self.o.lease_id)
            if lease is None:
                return
            now = self.now()
            path = str(self.store.path(self.o.lease_id))
            if not same_owner(owner, lease["owner"]):
                self.add("lease_not_owner", path, "only the owner offers a transfer", self.o.lease_id)
                return
            if self.clock_rolled_back(lease, now, path):
                return
            if lease_expired(lease, now):
                self.add("lease_expired", path, "an expired lease is reclaimed, not transferred", self.o.lease_id)
                return
            receiver = {"task": self.o.to_task, "lane": self.o.to_lane}
            lease = self._checked({**lease, "transfer_offer": {"offered_by": owner, "offered_at": iso(now), "receiver": receiver}})
            self.store.replace(lease)
        self.event("transfer", lease, owner, now, {"phase": "offer", "receiver_task": receiver["task"], "receiver_lane": receiver["lane"]})
        self.out["lease"] = lease

    def accept_transfer(self) -> None:
        receiver = self.caller()
        if receiver is None:
            return
        if not self.store.exists():
            self.existing(self.o.lease_id)
            return
        with self.store.lock():
            lease = self.existing(self.o.lease_id)
            if lease is None:
                return
            now = self.now()
            path = str(self.store.path(self.o.lease_id))
            offer = lease.get("transfer_offer")
            if offer is None:
                self.add("lease_transfer_unconfirmed", path, "no transfer offer", self.o.lease_id)
                return
            if offer["receiver"] != {"task": receiver["task"], "lane": receiver["lane"]}:
                self.add("lease_transfer_unconfirmed", path, "the offer names another receiver", self.o.lease_id)
                return
            if not same_owner(offer["offered_by"], lease["owner"]):
                self.add("lease_transfer_unconfirmed", path, "the offer was not made by the current owner", self.o.lease_id)
                return
            if self.clock_rolled_back(lease, now, path):
                return
            if lease_expired(lease, now):
                self.add("lease_expired", path, "an expired lease is reclaimed, not transferred", self.o.lease_id)
                return
            previous = lease["owner"]
            taken = {key: value for key, value in lease.items() if key != "transfer_offer"}
            lease = self._checked({**taken, "owner": receiver, "heartbeat_at": iso(now),
                                   "expires_at": iso(now + timedelta(seconds=lease["ttl_seconds"]))})
            self.store.replace(lease)
        self.event("transfer", lease, receiver, now, {"phase": "accept", "from_task": previous["task"], "from_lane": previous["lane"],
                                                      "from_runtime_instance": previous["runtime_instance"], "from_pid": previous["pid"],
                                                      "inherits_authorization": False})
        self.out["lease"] = lease

    def reclaim(self) -> None:
        reclaimer = self.caller()
        if reclaimer is None:
            return
        if not self.store.exists():
            self.existing(self.o.lease_id)
            return
        with self.store.lock():
            lease = self.existing(self.o.lease_id)
            if lease is None:
                return
            now = self.now()
            path = str(self.store.path(self.o.lease_id))
            abnormal = self.time_abnormal(lease, now)
            if abnormal is None and not lease_expired(lease, now):
                self.add("lease_not_reclaimable", path, f"not expired (expires_at {lease['expires_at']})", self.o.lease_id)
                return
            state = owner_state(lease["owner"], self.probes)
            self.out["owner_state"] = state
            if state == "unknown":
                self.add("lease_owner_identity_unavailable", path, "owner identity not observable; not reclaimed", self.o.lease_id)
                return
            if state == "present":
                self.add("lease_not_reclaimable", path, "owner still exists (pid, pid_start_time and boot_id match)", self.o.lease_id)
                return
            if abnormal is not None:
                # status gives the full abnormal-time diagnosis. Reclaim's result is the
                # recovery decision: this lease was reclaimed despite being unexpired.
                reason = "time_abnormal_owner_absent" if self.o.reason == "expired_and_owner_absent" else self.o.reason
            else:
                reason = self.o.reason
            record = {"version": kw.SUPPORTED_VERSION, "lease_id": lease["lease_id"], "kind": lease["kind"], "resource_id": lease["resource_id"],
                      "original_owner": lease["owner"], "reason": reason, "reclaimed_by": reclaimer, "reclaimed_at": iso(now)}
            if kw.evaluate_reclaim_record(record):
                raise RuntimeError("kos-sim built an invalid reclaim record")
            written = self.store.write_reclaim(record, now)
            if written is None:
                self.add("lease_conflict", path, "a reclaim record for this lease and second already exists", self.o.lease_id)
                return
            self.store.remove(self.o.lease_id)
        self.event("reclaim", lease, lease["owner"], now, {"reason": reason, "reclaim_record": str(written),
                                                           "reclaimed_by_task": reclaimer["task"], "reclaimed_by_lane": reclaimer["lane"]})
        self.out["reclaim_record"] = record
        self.out["reclaim_record_path"] = str(written)

    def status(self) -> None:
        now = self.now()
        leases = []
        if self.store.exists():
            for lease_id, value, errors in self.store.scan():
                if errors:
                    self.invalid_file(str(self.store.path(lease_id)), errors, lease_id)
                    continue
                abnormal = self.time_abnormal(value, now)
                if abnormal is not None:
                    self.add("lease_time_abnormal", str(self.store.path(lease_id)), abnormal, lease_id)
                leases.append({"lease": value, "expired": lease_expired(value, now), "owner_state": owner_state(value["owner"], self.probes),
                               "time_abnormal": abnormal is not None})
        self.out["leases"] = leases

    def op(self) -> None:
        o = self.o
        base = set(o.base_env_id)
        # Destructive ops, and any op that names an Assignment, resolve before the lease checks
        # (FIX-1). boot / shutdown / install / test without an Assignment used to skip this and could
        # reach the adapter on a base device (B07). They resolve later, after the lease checks, so an
        # invalid lease still reports the lease diagnostic, and still before the adapter.
        if o.resource_id not in base and (o.op in DESTRUCTIVE_OPS or o.assignment_id):
            resolved = self.base_set()
            if resolved is None:
                return  # FIX-1 R2S6-01: no destructive operation without a resolvable base set
            base = resolved
        if o.op not in READ_OPS and o.resource_id in base and "base_set_provenance" not in self.out:
            # The caller named this device with --base-env-id; the Assignment was not consulted.
            self.out["base_set"] = sorted(base)
            self.out["base_set_provenance"] = {
                "rule": "cli_base_env_id",
                "assignment_id": o.assignment_id or None,
                "cli_base_env_id": sorted(base),
                "reservation_base_env_id": [],
                "records_binding": "not_consulted",
                # B08: this branch runs before the Profile is consulted, so record "unknown" as None.
                "profile_base_devices": None,
            }
        if o.resource_id in base:
            if o.op in DESTRUCTIVE_OPS:
                self.add("erase_or_delete_base_device", "$.op", f"{o.op} on base device {o.resource_id}", o.resource_id)
                return
            if o.op not in READ_OPS:
                self.add("operate_non_leased_resource", "$.op", f"base device {o.resource_id} is a read-only template; only "
                         f"{sorted(READ_OPS)} are allowed", o.resource_id)
                return
        caller = self.caller()
        if caller is None:
            return
        if not self.store.exists():
            self.add("operate_non_leased_resource", str(self.store.path(o.lease_id)),
                     f"the caller holds no lease {o.lease_id} on {o.resource_id}", o.resource_id)
            return
        # Hold the kind lock from the lease read through the adapter call so a concurrent release/replace
        # cannot make this op act on a lease that is already gone. The lock is advisory (same-uid cooperation).
        with self.store.lock():
            lease, errors = self.store.load(o.lease_id)
            path = str(self.store.path(o.lease_id))
            if errors:
                self.invalid_file(path, errors, o.lease_id)
                return
            if lease is None or lease["resource_id"] != o.resource_id or not same_owner(caller, lease["owner"]):
                self.add("operate_non_leased_resource", path, f"the caller holds no lease {o.lease_id} on {o.resource_id}", o.resource_id)
                return
            now = self.now()
            if self.clock_rolled_back(lease, now, path):
                return
            if lease_expired(lease, now):
                self.add("lease_expired", path, f"lease expired at {lease['expires_at']}", o.lease_id)
                return
            if lease["mode"] != "exclusive" and o.op not in READ_OPS:
                self.add("operate_non_leased_resource", path, f"{o.op} needs an exclusive lease", o.resource_id)
                return
            # B07: a non-read op whose target was not already named as base must resolve the set before
            # any authorization decision or adapter call. Without an Assignment that is record_unreadable.
            if o.op not in READ_OPS and "base_set_provenance" not in self.out:
                resolved = self.base_set()
                if resolved is None:
                    return
                if o.resource_id in resolved:
                    if o.op in DESTRUCTIVE_OPS:
                        self.add("erase_or_delete_base_device", "$.op", f"{o.op} on base device {o.resource_id}", o.resource_id)
                    else:
                        self.add("operate_non_leased_resource", "$.op", f"base device {o.resource_id} is a read-only template; only "
                                 f"{sorted(READ_OPS)} are allowed", o.resource_id)
                    return
            if kw.exit_code_for(self.diags) == kw.EXIT_UNKNOWN:
                return  # FIX-2 QL14 / QL15: decide first; an UNKNOWN diagnostic never reaches the adapter
            mapped = state_changing_ops()
            # B13: the map never grants. inspect is not state-changing and skips this gate. Every other
            # operation needs a real environment_lease_op record. A map that cannot be read denies those too.
            if mapped is None:
                if o.op != "inspect":
                    self.add("authorization_action_mismatch", "$.op",
                             f"{o.op} has no admitted authorization action; a free-text scope is undecidable and is denied",
                             o.resource_id)
                    return
            elif o.op in mapped:
                denial = environment_scope_denial(
                    self.authorization_record(), op=o.op, resource_id=o.resource_id, lease_id=lease["lease_id"],
                    issuer=o.issuer_role, allowed_ops=mapped)
                if denial is not None:
                    token, message = denial
                    self.add(token, "$.op", message, o.resource_id)
                    return
            self.out["adapter_call"] = self.adapter.execute(o.op, o.kind, o.resource_id)

    def authorization_record(self) -> dict[str, Any] | None:
        """The named authorization record, or None when it cannot be read. Never raises into a grant."""
        o = self.o
        if not o.authorization_id or not o.records_root:
            return None
        project_root = Path(o.project_root).resolve()
        roots = list(o.records_root)
        try:
            self.bind_records_roots(project_root, roots)
        except UsageError:
            return None
        records, found = kw.load_records_checked(project_root, roots)
        if found:
            return None
        return next((item for item in records
                     if item.get("record_id") == o.authorization_id and item.get("record_type") == "authorization"), None)

    def hold(self) -> None:
        pid = os.getpid()
        lease = self.acquire(pid)
        if lease is None:
            return
        events = self.events
        last_renew: dict[str, Any] | None = None
        beats = 0
        try:
            while self.o.beats == 0 or beats < self.o.beats:
                self.probes.sleep(self.o.heartbeat_interval)
                self.events = []
                if self.renew(pid, lease["lease_id"]) is None:
                    # FIX-1 R2S6-02: a clock rollback stops the helper explicitly and the lease is released below
                    self.out["stopped"] = "clock_rollback" if self.out.pop("clock_rollback", False) else "environment_lease_lost_or_expired"
                    break
                last_renew = self.events[0]
                beats += 1
        except KeyboardInterrupt:
            self.out["stopped"] = "interrupted"
        finally:
            self.events = events + ([last_renew] if last_renew else [])
        self.out["renewals"] = beats
        if "stopped" not in self.out or self.out["stopped"] in ("interrupted", "clock_rollback"):
            self.release(pid, lease["lease_id"])

    def execute(self) -> dict[str, Any]:
        command = self.o.command.replace("-", "_")
        try:
            getattr(self, command)()
        except UsageError:
            raise
        except Exception as error:  # noqa: BLE001  FIX-1 R2S6-02 / S6-Q-03: never exit 1 without JSON
            self.add("lease_file_invalid", "$",
                     PREFIX_INTERNAL_ERROR + f"{type(error).__name__}: {error}; the command did not complete")
        output = {"tool_result": kw.tool_result(TOOL, self.o.command, self.diags, non_authoritative=False), "events": self.events}
        output.update(self.out)
        return output


def execute(argv: list[str] | None, *, probes: Probes | None = None, adapter: FakeAdapter | None = None) -> tuple[int, dict[str, Any] | None]:
    """Python API used by the tests (injected probes, clock and sleep). ``main`` always passes the real probes."""
    try:
        options = parse_options(argv)
        output = Lease(options, probes or Probes(), adapter or FakeAdapter()).execute()
    except UsageError as error:
        print(f"usage error: {error}", file=sys.stderr)
        return kw.EXIT_USAGE, None
    return output["tool_result"]["exit_code"], output


def _interrupt(_signum: int, _frame: Any) -> None:
    raise KeyboardInterrupt


def main(argv: list[str] | None = None, stdout: Any = None) -> int:
    signal.signal(signal.SIGTERM, _interrupt)
    code, output = execute(argv)
    if output is not None:
        print(kw.dumps(output), file=stdout or sys.stdout)
    return code


if __name__ == "__main__":
    sys.exit(main())
