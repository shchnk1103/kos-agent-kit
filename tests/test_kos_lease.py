"""KOS-WORKSPACE-001 R2 S6: kos-sim lease helper (scripts/kos_lease.py) and the S6 additions of kos_workspace.py.

V rows (phase doc section 6.1 / section 3.2 S6 row): V-L02-1, V-L02-2, V-L02-3, V-L02-5, V-L02-6, V-L02-7, V-L02-8,
V-L02-9, V-L02-10, V-L02-11, V-L02-12 and V-L02-13. Every test method names the V-ID(s) it covers in its docstring.
It also carries the S5 verification item "kos_lease.py in the tool guard" (R2S5-10 carry-over list).

Every lease root is a ``tempfile`` directory passed with an explicit ``--lease-root``; no test writes ``~/.kos/leases``
(checked at module teardown). Environment operations go only through the fake adapter, which performs nothing. Host
identity probes (clock, sleep, host name, boot ID, pid liveness and start time) are injected fakes, except the
read-only smoke tests of the real ``/proc`` probe and one concurrency test that starts two real ``kos_lease.py``
processes against a temporary lease root. No worktree is created. Standard library only; no network.
"""

import ast
import contextlib
import copy
import io
import json
import os
import stat
import subprocess
import sys
import tempfile
import threading
import unittest
import unittest.mock
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "tests"))

import kos_lease as kl  # noqa: E402
import kos_workspace as kw  # noqa: E402
import test_kos_plan_check as tpc  # noqa: E402  (superseded_uses tool-guard scanner)

CASES = json.loads((ROOT / "tests" / "fixtures" / "kos_lease_cases.json").read_text(encoding="utf-8"))
LEASE_SCHEMA = kw.load_schema("kos-lease-file-v1.schema.json")
REPORTS = kw.load_schema("kos-workspace-reports-v1.schema.json")
HOST = CASES["host"]
BOOT = CASES["boot_id"]
NOW = kw.parse_datetime(CASES["now"])
OWNERS = CASES["owners"]
HOME_LEASES = Path.home() / ".kos"


def _home_snapshot():
    if not HOME_LEASES.exists():
        return None
    return sorted((str(path), path.stat().st_mtime_ns) for path in HOME_LEASES.rglob("*"))


HOME_BEFORE = _home_snapshot()


def tearDownModule():
    if _home_snapshot() != HOME_BEFORE:
        raise AssertionError("test_kos_lease changed ~/.kos")


class FakeProbes(kl.Probes):
    """Injected host: clock, sleep, host name, boot ID and a pid table ``pid -> start time`` (None = alive, unobservable)."""

    def __init__(self, now=NOW, host=HOST, boot=BOOT, procs=None, liveness_unknown=False, on_sleep=None):
        super().__init__(platform="linux", proc_root="/nonexistent-kos-proc")
        self.clock = now
        self.host = host
        self.boot = boot
        self.procs = {owner["pid"]: owner["pid_start_time"] for owner in OWNERS.values()} if procs is None else dict(procs)
        self.liveness_unknown = liveness_unknown
        self.slept = []
        self.on_sleep = on_sleep

    def now(self):
        return self.clock

    def sleep(self, seconds):
        self.slept.append(seconds)
        if self.on_sleep:
            self.on_sleep(self)
        self.clock += timedelta(seconds=seconds)

    def hostname(self):
        return self.host

    def boot_id(self):
        return self.boot

    def pid_alive(self, pid):
        return None if self.liveness_unknown else pid in self.procs

    def pid_start_time(self, pid):
        return self.procs.get(pid)


def owner_args(name):
    owner = OWNERS[name]
    return ["--task", owner["task"], "--lane", owner["lane"], "--runtime-instance", owner["runtime_instance"],
            "--owner-pid", str(owner["pid"])]


def full_owner(name):
    owner = dict(OWNERS[name])
    owner.update({"host": HOST, "boot_id": BOOT})
    return owner


class LeaseCase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(prefix="kos-lease-test-")
        self.root = Path(self._tmp.name) / "leases"
        self.probes = FakeProbes()
        self.adapter = kl.FakeAdapter()

    def tearDown(self):
        self._tmp.cleanup()

    def run_tool(self, *argv, probes=None, adapter=None):
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            code, out = kl.execute([argv[0], "--lease-root", str(self.root), *argv[1:]], probes=probes or self.probes,
                                   adapter=adapter or self.adapter)
        if out is not None:
            self.assertEqual(kw.schema_errors(REPORTS, out["tool_result"]), [], out["tool_result"])
            self.assertEqual(kw.evaluate_report(out["tool_result"]), [])
            self.assertEqual(out["tool_result"]["exit_code"], code)
            for event in out["events"]:
                self.assertEqual(kw.schema_errors(REPORTS, event, "lease_event"), [], event)
                self.assertEqual(kw.evaluate_report(event), [])
        return code, out

    def acquire(self, name="a", lease_id="L1", resource="sim-1", mode="exclusive", ttl=None, kind="simulator", probes=None):
        argv = ["acquire", "--kind", kind, "--lease-id", lease_id, "--resource-id", resource, "--mode", mode, "--purpose", "ui tests",
                *owner_args(name)]
        if ttl is not None:
            argv += ["--ttl-seconds", str(ttl)]
        return self.run_tool(*argv, probes=probes)

    def lease_file(self, lease_id="L1", kind="simulator"):
        return self.root / kind / f"{lease_id}.json"

    def read_lease(self, lease_id="L1", kind="simulator"):
        return json.loads(self.lease_file(lease_id, kind).read_text(encoding="utf-8"))

    def write_lease(self, value, lease_id="L1", kind="simulator"):
        path = self.lease_file(lease_id, kind)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(value) + "\n", encoding="utf-8")
        return path

    def tokens(self, out):
        return [item["token"] for item in out["tool_result"]["diagnostics"]]

    def codes(self, out):
        return [item["code"] for item in out["tool_result"]["diagnostics"]]


class AcquireTests(LeaseCase):
    def test_acquire_writes_a_valid_lease_file_atomically(self):
        """V-L02-10, V-L02-12: acquire writes <root>/<kind>/<lease_id>.json matching kos-lease-file-v1 (default TTL 900,
        expires_at = heartbeat_at + ttl_seconds, owner tuple from the probes), mode 0600 in a 0700 directory, leaves no
        temporary file and emits one acquire lease_event."""
        code, out = self.acquire()
        self.assertEqual(code, 0, out)
        lease = self.read_lease()
        self.assertEqual(kw.schema_errors(LEASE_SCHEMA, lease), [])
        self.assertEqual(kw.evaluate_lease_file(lease), [])
        self.assertEqual(lease["ttl_seconds"], 900)
        self.assertEqual(lease["owner"], full_owner("a"))
        self.assertEqual(kw.parse_datetime(lease["expires_at"]) - kw.parse_datetime(lease["heartbeat_at"]), timedelta(seconds=900))
        self.assertEqual(lease["acquired_at"], CASES["now"])
        self.assertEqual(out["lease"], lease)
        self.assertEqual(stat.S_IMODE(self.lease_file().stat().st_mode), 0o600)
        self.assertEqual(stat.S_IMODE(self.lease_file().parent.stat().st_mode), 0o700)
        self.assertEqual(sorted(os.listdir(self.lease_file().parent)), [".lock", "L1.json"])
        self.assertEqual([event["event"] for event in out["events"]], ["acquire"])
        self.assertEqual(out["events"][0]["owner"], full_owner("a"))
        self.assertEqual(out["events"][0]["expires_at"], lease["expires_at"])

    def test_concurrent_acquire_exactly_one_wins(self):
        """V-L02-1: eight owners acquiring the same simulator at the same moment (threads released by a barrier) -> exactly
        one succeeds, every other one gets lease_conflict (KOS3207, exit 1) and one lease file exists; the same lease_id
        created twice through the store (bypassing the lock) is refused by the exclusive link, never overwritten."""
        barrier = threading.Barrier(8)
        results = []

        def worker(index):
            probes = FakeProbes(procs={5000 + i: f"2026-10-02T12:00:0{i}.000Z" for i in range(8)})
            argv = ["acquire", "--lease-root", str(self.root), "--kind", "simulator", "--lease-id", f"T{index}", "--resource-id", "sim-1",
                    "--purpose", "race", "--task", "KOS-TEST-001", "--lane", f"lane{index}", "--runtime-instance", f"rt{index}",
                    "--owner-pid", str(5000 + index)]
            barrier.wait()
            results.append(kl.execute(argv, probes=probes))

        threads = [threading.Thread(target=worker, args=(index,)) for index in range(8)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        self.assertEqual(sorted(code for code, _ in results), [0] + [1] * 7)
        for code, out in results:
            if code:
                self.assertEqual(self.tokens(out), ["lease_conflict"])
                self.assertEqual(self.codes(out), ["KOS3207"])
        self.assertEqual(len([name for name in os.listdir(self.root / "simulator") if name.endswith(".json")]), 1)
        store = kl.Store(self.root, "simulator")
        lease = self.read_lease(next(name[:-5] for name in os.listdir(self.root / "simulator") if name.endswith(".json")))
        before = self.lease_file(lease["lease_id"]).read_bytes()
        self.assertFalse(store.create({**lease, "purpose": "overwrite attempt"}))
        self.assertEqual(self.lease_file(lease["lease_id"]).read_bytes(), before)

    def test_concurrent_acquire_two_processes(self):
        """V-L02-1: two real kos_lease.py processes started together against one temporary --lease-root (real read-only
        identity probes) -> exactly one exit 0 and one exit 1 lease_conflict."""
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
        procs = []
        for index in range(2):
            argv = [sys.executable, "-B", str(ROOT / "scripts" / "kos_lease.py"), "acquire", "--lease-root", str(self.root), "--kind",
                    "simulator", "--lease-id", f"P{index}", "--resource-id", "sim-1", "--purpose", "race", "--task", "KOS-TEST-001",
                    "--lane", f"lane{index}", "--runtime-instance", f"proc{index}"]
            procs.append(subprocess.Popen(argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=env))
        outputs = [(proc.wait(timeout=60), proc.stdout.read(), proc.stderr.read()) for proc in procs]
        for proc in procs:
            proc.stdout.close()
            proc.stderr.close()
        self.assertEqual(sorted(code for code, _, _ in outputs), [0, 1], outputs)
        loser = next(json.loads(out) for code, out, _ in outputs if code == 1)
        self.assertEqual([item["token"] for item in loser["tool_result"]["diagnostics"]], ["lease_conflict"])

    def test_mode_compatibility(self):
        """V-L02-6: several shared-read leases coexist; exclusive after shared-read, shared-read after exclusive and exclusive
        after exclusive are refused (lease_conflict); another resource_id is independent."""
        self.assertEqual(self.acquire("a", "S1", mode="shared-read")[0], 0)
        self.assertEqual(self.acquire("b", "S2", mode="shared-read")[0], 0)
        code, out = self.acquire("c", "X1", mode="exclusive")
        self.assertEqual((code, sorted(self.tokens(out))), (1, ["lease_conflict", "lease_conflict"]))
        self.assertFalse(self.lease_file("X1").exists())
        self.assertEqual(self.acquire("c", "X2", resource="sim-2")[0], 0)
        code, out = self.acquire("a", "S3", resource="sim-2", mode="shared-read")
        self.assertEqual((code, self.tokens(out)), (1, ["lease_conflict"]))
        code, out = self.acquire("b", "X3", resource="sim-2")
        self.assertEqual((code, self.tokens(out)), (1, ["lease_conflict"]))
        code, out = self.acquire("b", "S1", resource="sim-3", mode="shared-read")
        self.assertEqual((code, self.tokens(out)), (1, ["lease_conflict"]))

    def test_acquire_without_observable_identity_writes_nothing(self):
        """V-L02-13: when pid_start_time or boot_id of the owner pid cannot be observed, acquire refuses with
        lease_owner_identity_unavailable (exit 2) and writes no file."""
        for probes in (FakeProbes(procs={}), FakeProbes(boot=None)):
            code, out = self.acquire(probes=probes)
            self.assertEqual((code, self.tokens(out)), (2, ["lease_owner_identity_unavailable"]))
            self.assertFalse(self.root.exists())


class RenewTests(LeaseCase):
    def test_non_owner_renew_is_rejected(self):
        """V-L02-7: renew or release by anyone whose owner tuple differs in any single field (task, lane, runtime_instance,
        pid, pid_start_time, host, boot_id) is refused with lease_not_owner (KOS3205, exit 1) and the file is unchanged."""
        self.assertEqual(self.acquire()[0], 0)
        before = self.lease_file().read_bytes()
        self.probes.clock = NOW + timedelta(seconds=60)
        for field, value in CASES["owner_field_changes"].items():
            owner = dict(OWNERS["a"], **{field: value})
            procs = {**self.probes.procs, owner["pid"]: owner["pid_start_time"]}
            probes = FakeProbes(now=self.probes.clock, procs=procs)
            argv = ["--kind", "simulator", "--lease-id", "L1", "--task", owner["task"], "--lane", owner["lane"],
                    "--runtime-instance", owner["runtime_instance"], "--owner-pid", str(owner["pid"])]
            for command in ("renew", "release"):
                with self.subTest(field=field, command=command):
                    code, out = self.run_tool(command, *argv, probes=probes)
                    self.assertEqual((code, self.codes(out)), (1, ["KOS3205"]))
        for field, probes in (("host", FakeProbes(now=self.probes.clock, host="other-host")),
                              ("boot_id", FakeProbes(now=self.probes.clock, boot="other-boot"))):
            with self.subTest(field=field):
                code, out = self.run_tool("renew", "--kind", "simulator", "--lease-id", "L1", *owner_args("a"), probes=probes)
                self.assertEqual((code, self.tokens(out)), (1, ["lease_not_owner"]))
        self.assertEqual(self.lease_file().read_bytes(), before)
        code, out = self.run_tool("renew", "--kind", "simulator", "--lease-id", "L1", *owner_args("a"))
        self.assertEqual(code, 0, out)
        self.assertEqual(out["lease"]["heartbeat_at"], kl.iso(self.probes.clock))

    def test_ttl_and_heartbeat_boundaries(self):
        """V-L02-10: --ttl-seconds accepts exactly [60, 3600] (59, 3601, 0, -1, non-integers -> usage 64); renew one second
        before expires_at extends expires_at to heartbeat_at + ttl_seconds; renew at expires_at is refused (lease_expired);
        a lease file outside the TTL range is lease_file_invalid."""
        for ttl in CASES["ttl_cli"]["accepted"]:
            with self.subTest(ttl=ttl):
                code, out = self.acquire(lease_id=f"T{ttl}", resource=f"sim-{ttl}", ttl=ttl)
                self.assertEqual(code, 0, out)
                self.assertEqual(out["lease"]["ttl_seconds"], ttl)
        for ttl in CASES["ttl_cli"]["usage"]:
            with self.subTest(ttl=ttl):
                code, out = self.acquire(lease_id="U1", resource="sim-u", ttl=ttl)
                self.assertEqual((code, out), (64, None))
        self.assertFalse(self.lease_file("U1").exists())
        self.probes.clock = NOW + timedelta(seconds=59)
        code, out = self.run_tool("renew", "--kind", "simulator", "--lease-id", "T60", *owner_args("a"))
        self.assertEqual(code, 0, out)
        self.assertEqual(out["lease"]["expires_at"], kl.iso(NOW + timedelta(seconds=119)))
        self.assertEqual([event["event"] for event in out["events"]], ["renew"])
        self.probes.clock = NOW + timedelta(seconds=119)
        code, out = self.run_tool("renew", "--kind", "simulator", "--lease-id", "T60", *owner_args("a"))
        self.assertEqual((code, self.codes(out)), (1, ["KOS3210"]))
        self.probes.clock = NOW + timedelta(seconds=60)
        code, out = self.run_tool("renew", "--kind", "simulator", "--lease-id", "T61", *owner_args("a"))
        self.assertEqual(code, 0, out)

    def test_hold_heartbeat_interval_bound(self):
        """V-L02-10, V-L02-12: hold renews every --heartbeat-interval seconds, which must be within [1, ttl_seconds / 3]
        (default ttl // 3), and reports acquire, the last renew and release; the lease is gone afterwards."""
        for case in CASES["heartbeat_cli"]:
            with self.subTest(case=case):
                probes = FakeProbes(procs={os.getpid(): "2026-10-02T12:00:00.000Z"})
                code, out = self.run_tool("hold", "--kind", "port", "--lease-id", f"H{case['ttl']}-{case['interval']}", "--resource-id",
                                          "8080", "--purpose", "dev server", "--task", "KOS-TEST-001", "--lane", "executor",
                                          "--runtime-instance", "agent-a", "--ttl-seconds", str(case["ttl"]),
                                          "--heartbeat-interval", str(case["interval"]), "--beats", "2", probes=probes)
                self.assertEqual(code, case["exit"], out)
                if code == 0:
                    self.assertEqual(probes.slept, [case["interval"]] * 2)
                    self.assertEqual([event["event"] for event in out["events"]], ["acquire", "renew", "release"])
                    renew = out["events"][1]
                    self.assertEqual(renew["at"], kl.iso(NOW + timedelta(seconds=2 * case["interval"])))
                    self.assertEqual(renew["expires_at"], kl.iso(NOW + timedelta(seconds=2 * case["interval"] + case["ttl"])))
                    self.assertEqual(out["renewals"], 2)
        probes = FakeProbes(procs={os.getpid(): "2026-10-02T12:00:00.000Z"})
        code, out = self.run_tool("hold", "--kind", "port", "--lease-id", "HD", "--resource-id", "8081", "--purpose", "dev",
                                  "--task", "T", "--lane", "executor", "--runtime-instance", "r", "--beats", "1", probes=probes)
        self.assertEqual((code, probes.slept), (0, [300]))
        self.assertEqual(sorted(os.listdir(self.root / "port")), [".lock"])
        before = {path.name: path.read_bytes() for path in self.root.rglob("*.json")}
        code, out = self.run_tool("hold", "--kind", "port", "--resource-id", "8082", "--purpose", "dev", "--task", "T", "--lane",
                                  "executor", "--runtime-instance", "r", "--owner-pid", "4101", "--beats", "1", probes=probes)
        self.assertEqual((code, out), (64, None))
        self.assertEqual({path.name: path.read_bytes() for path in self.root.rglob("*.json")}, before)

    def test_hold_stops_when_the_lease_is_lost_and_releases_on_interrupt(self):
        """V-L02-10, V-L02-12: a hold whose lease disappears stops renewing (lease_absent, exit 1); an interrupted hold releases
        its lease and reports acquire and release."""
        pid = os.getpid()

        def lose(probes):
            os.unlink(self.root / "port" / "HL.json")

        probes = FakeProbes(procs={pid: "2026-10-02T12:00:00.000Z"}, on_sleep=lose)
        code, out = self.run_tool("hold", "--kind", "port", "--lease-id", "HL", "--resource-id", "9000", "--purpose", "dev", "--task", "T",
                                  "--lane", "executor", "--runtime-instance", "r", "--beats", "3", probes=probes)
        self.assertEqual((code, self.tokens(out), out["stopped"]), (1, ["lease_absent"], "environment_lease_lost_or_expired"))
        self.assertEqual(probes.slept, [300])

        def interrupt(probes):
            raise KeyboardInterrupt

        probes = FakeProbes(procs={pid: "2026-10-02T12:00:00.000Z"}, on_sleep=interrupt)
        code, out = self.run_tool("hold", "--kind", "port", "--lease-id", "HI", "--resource-id", "9001", "--purpose", "dev", "--task", "T",
                                  "--lane", "executor", "--runtime-instance", "r", probes=probes)
        self.assertEqual((code, out["stopped"]), (0, "interrupted"))
        self.assertEqual([event["event"] for event in out["events"]], ["acquire", "release"])
        self.assertFalse((self.root / "port" / "HI.json").exists())


class ReclaimTests(LeaseCase):
    def reclaim(self, name="c", lease_id="L1", probes=None):
        return self.run_tool("reclaim", "--kind", "simulator", "--lease-id", lease_id, *owner_args(name), probes=probes)

    def test_no_reclaim_when_expired_but_alive_or_unexpired_but_gone(self):
        """V-L02-2: an expired lease whose owner still exists and an unexpired lease whose owner is gone are both refused with
        lease_not_reclaimable (KOS3208, exit 1); the lease file stays byte-identical and no reclaim record is written."""
        self.assertEqual(self.acquire(ttl=60)[0], 0)
        before = self.lease_file().read_bytes()
        alive = FakeProbes(now=NOW + timedelta(seconds=600))
        code, out = self.reclaim(probes=alive)
        self.assertEqual((code, self.codes(out), out["owner_state"]), (1, ["KOS3208"], "present"))
        gone = FakeProbes(now=NOW + timedelta(seconds=59), procs={OWNERS["c"]["pid"]: OWNERS["c"]["pid_start_time"]})
        code, out = self.reclaim(probes=gone)
        self.assertEqual((code, self.tokens(out)), (1, ["lease_not_reclaimable"]))
        self.assertEqual(self.lease_file().read_bytes(), before)
        self.assertFalse((self.root / "simulator" / "_reclaimed").exists())

    def test_reclaim_writes_a_record(self):
        """V-L02-3, V-L02-12: expired and owner gone -> the reclaim record <kind>/_reclaimed/<lease_id>.<UTC>.json is written
        (schema reclaim_record: original owner, reason, reclaimer, time), the lease file is removed and a reclaim event is
        emitted; the resource can then be acquired again."""
        self.assertEqual(self.acquire(ttl=60)[0], 0)
        lease = self.read_lease()
        at = NOW + timedelta(seconds=61)
        gone = FakeProbes(now=at, procs={OWNERS["c"]["pid"]: OWNERS["c"]["pid_start_time"]})
        code, out = self.reclaim(probes=gone)
        self.assertEqual(code, 0, out)
        records = sorted((self.root / "simulator" / "_reclaimed").iterdir())
        self.assertEqual([path.name for path in records], ["L1.20261002T140101Z.json"])
        record = json.loads(records[0].read_text(encoding="utf-8"))
        self.assertEqual(kw.schema_errors(LEASE_SCHEMA, record, "reclaim_record"), [])
        self.assertEqual(kw.evaluate_reclaim_record(record), [])
        self.assertEqual(record["original_owner"], lease["owner"])
        self.assertEqual(record["reclaimed_by"], full_owner("c"))
        self.assertEqual((record["reason"], record["reclaimed_at"]), ("expired_and_owner_absent", kl.iso(at)))
        self.assertEqual(out["reclaim_record"], record)
        self.assertFalse(self.lease_file().exists())
        self.assertEqual([event["event"] for event in out["events"]], ["reclaim"])
        self.assertEqual(out["events"][0]["owner"], lease["owner"])
        self.assertEqual(out["events"][0]["detail"]["reclaim_record"], str(records[0]))
        self.assertEqual(self.acquire("c", "L2", probes=gone)[0], 0)

    def test_pid_reuse_counts_as_owner_gone(self):
        """V-L02-8: expired lease whose pid is alive but with a different pid_start_time, or whose boot_id differs -> the
        owner is treated as gone and the lease is reclaimed; same pid, start time and boot -> not reclaimed; a second reclaim
        record for the same lease and second is never overwritten (lease_conflict, the lease stays)."""
        later = NOW + timedelta(seconds=61)
        for label, probes in (("start_time", FakeProbes(now=later, procs={4101: "2026-10-02T13:59:00.000Z", 4103: OWNERS["c"]["pid_start_time"]})),
                              ("boot_id", FakeProbes(now=later + timedelta(seconds=1), boot="boot-after-reboot", procs={4101: OWNERS["a"]["pid_start_time"],
                                                                                                4103: OWNERS["c"]["pid_start_time"]}))):
            with self.subTest(label=label):
                self.assertEqual(self.acquire(ttl=60)[0], 0)
                code, out = self.reclaim(probes=probes)
                self.assertEqual((code, out["owner_state"]), (0, "absent"), out)
                self.assertFalse(self.lease_file().exists())
        self.assertEqual(sorted(path.name for path in (self.root / "simulator" / "_reclaimed").iterdir()),
                         ["L1.20261002T140101Z.json", "L1.20261002T140102Z.json"])
        self.assertEqual(self.acquire(ttl=60)[0], 0)
        code, out = self.reclaim(probes=FakeProbes(now=later + timedelta(seconds=1)))
        self.assertEqual((code, self.tokens(out)), (1, ["lease_not_reclaimable"]))
        self.assertEqual(self.acquire(ttl=60, lease_id="L4", resource="sim-4")[0], 0)
        os.unlink(self.lease_file("L1"))
        self.assertEqual(self.acquire(ttl=60)[0], 0)
        gone = FakeProbes(now=later, procs={4103: OWNERS["c"]["pid_start_time"]})
        code, out = self.reclaim(probes=gone)
        self.assertEqual((code, self.tokens(out)), (1, ["lease_conflict"]))
        self.assertTrue(self.lease_file().exists())
        code, out = self.reclaim(probes=FakeProbes(now=later))
        self.assertEqual((code, self.tokens(out)), (1, ["lease_not_reclaimable"]))

    def test_identity_unavailable_never_reclaims(self):
        """V-L02-13: owner on another host, pid liveness unknown, start time unobservable for a live pid, or boot_id missing ->
        lease_owner_identity_unavailable (KOS3206, exit 2) and the expired lease is not reclaimed."""
        self.assertEqual(self.acquire(ttl=60)[0], 0)
        before = self.lease_file().read_bytes()
        later = NOW + timedelta(seconds=3600)
        reclaimer = {4103: OWNERS["c"]["pid_start_time"]}
        other_host = FakeProbes(now=later, host="other-host", procs=reclaimer)
        code, out = self.reclaim(probes=other_host)
        self.assertEqual((code, self.codes(out), out["owner_state"]), (2, ["KOS3206"], "unknown"))

        class StartUnknown(FakeProbes):
            def pid_alive(self, pid):
                return True

        for label, probes in (("liveness", FakeProbes(now=later, procs=reclaimer, liveness_unknown=True)),
                              ("start_time", StartUnknown(now=later, procs=reclaimer))):
            with self.subTest(label=label):
                code, out = self.reclaim(probes=probes)
                self.assertEqual((code, self.tokens(out)), (2, ["lease_owner_identity_unavailable"]))
        code, out = self.reclaim(probes=FakeProbes(now=later, boot=None))
        self.assertEqual((code, self.tokens(out)), (2, ["lease_owner_identity_unavailable"]))
        self.assertEqual(self.lease_file().read_bytes(), before)
        self.assertFalse((self.root / "simulator" / "_reclaimed").exists())


class TransferTests(LeaseCase):
    def test_transfer_requires_receiver_confirmation(self):
        """V-L02-11: the owner offers a transfer to {task, lane}; only that receiver confirms and takes over atomically,
        before expiry and without waiting for the TTL; the new lease carries only the new owner (no transfer_offer, the same
        purpose / mode / resource, no other field); the previous owner can no longer renew; a missing offer, another receiver,
        a stale offer or an offer by a non-owner is refused."""
        self.assertEqual(self.acquire()[0], 0)
        base = ["--kind", "simulator", "--lease-id", "L1"]
        code, out = self.run_tool("accept-transfer", *base, *owner_args("b"))
        self.assertEqual((code, self.codes(out)), (1, ["KOS3209"]))
        code, out = self.run_tool("offer-transfer", *base, *owner_args("c"), "--to-task", "KOS-TEST-001", "--to-lane", "quality")
        self.assertEqual((code, self.tokens(out)), (1, ["lease_not_owner"]))
        self.probes.clock = NOW + timedelta(seconds=10)
        code, out = self.run_tool("offer-transfer", *base, *owner_args("a"), "--to-task", "KOS-TEST-001", "--to-lane", "quality")
        self.assertEqual(code, 0, out)
        offered = self.read_lease()
        self.assertEqual(kw.schema_errors(LEASE_SCHEMA, offered), [])
        self.assertEqual(offered["transfer_offer"]["receiver"], {"task": "KOS-TEST-001", "lane": "quality"})
        code, out = self.run_tool("accept-transfer", *base, *owner_args("c"))
        self.assertEqual((code, self.tokens(out)), (1, ["lease_transfer_unconfirmed"]))
        self.probes.clock = NOW + timedelta(seconds=20)
        code, out = self.run_tool("accept-transfer", *base, *owner_args("b"))
        self.assertEqual(code, 0, out)
        taken = self.read_lease()
        self.assertEqual(sorted(taken), sorted(kw.LEASE_KEYS))
        self.assertEqual(taken["owner"], full_owner("b"))
        for key in ("lease_id", "kind", "resource_id", "mode", "acquired_at", "ttl_seconds", "purpose"):
            self.assertEqual(taken[key], offered[key])
        self.assertEqual(taken["heartbeat_at"], kl.iso(NOW + timedelta(seconds=20)))
        self.assertEqual(out["events"][0]["detail"]["inherits_authorization"], False)
        self.assertEqual(out["events"][0]["detail"]["from_runtime_instance"], "agent-a")
        code, out = self.run_tool("renew", *base, *owner_args("a"))
        self.assertEqual((code, self.tokens(out)), (1, ["lease_not_owner"]))
        stale = dict(taken, transfer_offer={"offered_by": full_owner("a"), "offered_at": kl.iso(NOW), "receiver": {"task": "KOS-TEST-002", "lane": "executor"}})
        self.write_lease(stale)
        code, out = self.run_tool("accept-transfer", *base, *owner_args("c"))
        self.assertEqual((code, self.tokens(out)), (1, ["lease_transfer_unconfirmed"]))
        self.assertEqual(self.read_lease(), stale)

    def test_expired_lease_is_not_transferred(self):
        """V-L02-11, V-L02-10: an expired lease cannot be offered or accepted (lease_expired); it follows the reclaim rule."""
        self.assertEqual(self.acquire(ttl=60)[0], 0)
        self.probes.clock = NOW + timedelta(seconds=30)
        self.assertEqual(self.run_tool("offer-transfer", "--kind", "simulator", "--lease-id", "L1", *owner_args("a"), "--to-task",
                                       "KOS-TEST-001", "--to-lane", "quality")[0], 0)
        self.probes.clock = NOW + timedelta(seconds=60)
        before = self.lease_file().read_bytes()
        code, out = self.run_tool("accept-transfer", "--kind", "simulator", "--lease-id", "L1", *owner_args("b"))
        self.assertEqual((code, self.tokens(out)), (1, ["lease_expired"]))
        self.assertEqual(self.lease_file().read_bytes(), before)
        code, out = self.run_tool("offer-transfer", "--kind", "simulator", "--lease-id", "L1", *owner_args("a"), "--to-task", "X",
                                  "--to-lane", "Y")
        self.assertEqual((code, self.tokens(out)), (1, ["lease_expired"]))
        self.assertEqual(self.lease_file().read_bytes(), before)


class InvalidFileTests(LeaseCase):
    def test_invalid_or_unknown_version_lease_files_are_refused(self):
        """V-L02-9: a lease file that does not match kos-lease-file-v1 (unknown or proposed version, missing / extra field,
        TTL out of range, unknown mode, expires_at != heartbeat_at + ttl, owner defects, kind / lease_id not matching its
        location, not JSON, non-finite numbers, symlink) -> lease_file_invalid (KOS3204, exit 2) for renew, release,
        reclaim, transfer, op, status and acquire on that kind, and the file is never rewritten."""
        self.assertEqual(self.acquire(ttl=900)[0], 0)
        good = self.read_lease()
        for case in CASES["invalid_lease_files"]:
            with self.subTest(case=case["name"]):
                if "raw" in case:
                    path = self.lease_file()
                    path.write_text(case["raw"], encoding="utf-8")
                else:
                    value = copy.deepcopy(good)
                    value.update(case.get("set", {}))
                    value["owner"].update(case.get("set_owner", {}))
                    for key in case.get("delete", []):
                        del value[key]
                    for key in case.get("delete_owner", []):
                        del value["owner"][key]
                    path = self.write_lease(value)
                before = path.read_bytes()
                for argv in (["renew", "--kind", "simulator", "--lease-id", "L1", *owner_args("a")],
                             ["release", "--kind", "simulator", "--lease-id", "L1", *owner_args("a")],
                             ["reclaim", "--kind", "simulator", "--lease-id", "L1", *owner_args("c")],
                             ["accept-transfer", "--kind", "simulator", "--lease-id", "L1", *owner_args("b")],
                             ["op", "--kind", "simulator", "--lease-id", "L1", "--resource-id", "sim-1", "--op", "boot", *owner_args("a")],
                             ["status", "--kind", "simulator"],
                             ["acquire", "--kind", "simulator", "--lease-id", "L9", "--resource-id", "sim-9", "--purpose", "p", *owner_args("b")]):
                    code, out = self.run_tool(*argv, probes=FakeProbes(now=NOW + timedelta(seconds=7200)))
                    self.assertEqual((code, self.codes(out)), (2, ["KOS3204"]), (argv[0], out))
                    self.assertEqual(path.read_bytes(), before)
                self.assertFalse(self.lease_file("L9").exists())
        self.write_lease(good)
        target = self.lease_file("L1")
        link = self.lease_file("LS")
        os.symlink(target, link)
        code, out = self.run_tool("renew", "--kind", "simulator", "--lease-id", "LS", *owner_args("a"))
        self.assertEqual((code, self.tokens(out)), (2, ["lease_file_invalid"]))

    def test_symlinked_lease_root_is_refused(self):
        """V-L02-9: a kind directory that is a symlink is a usage error (64); nothing is followed or written."""
        real = Path(self._tmp.name) / "elsewhere"
        real.mkdir()
        self.root.mkdir()
        os.symlink(real, self.root / "simulator")
        code, out = self.acquire()
        self.assertEqual((code, out), (64, None))
        self.assertEqual(os.listdir(real), [])


class OpGuardTests(LeaseCase):
    def op(self, op, name="a", lease_id="L1", resource="sim-1", base=(), probes=None):
        argv = ["op", "--kind", "simulator", "--lease-id", lease_id, "--resource-id", resource, "--op", op, *owner_args(name)]
        for item in base:
            argv += ["--base-env-id", item]
        return self.run_tool(*argv, probes=probes)

    def test_base_device_and_non_leased_operations_are_refused(self):
        """V-L02-5: through the fake adapter, erase / delete (and erase_clone / delete_clone) of a base device are refused
        with erase_or_delete_base_device (KOS3203) even under a lease, any other non-read operation on a base device and any
        operation on a resource the caller does not lease (no lease, another owner's lease, another resource, shared-read
        lease for a mutating op) are refused with operate_non_leased_resource (KOS3202); refused calls never reach the
        adapter, and an allowed call is recorded as not performed on the host."""
        self.assertEqual(self.acquire(resource="golden-17")[0], 0)
        for op in ("erase", "delete", "erase_clone", "delete_clone"):
            with self.subTest(op=op):
                code, out = self.op(op, resource="golden-17", base=["golden-17"])
                self.assertEqual((code, self.codes(out)), (1, ["KOS3203"]))
        before = {path.name: path.read_bytes() for path in self.root.glob("*.json")}
        for op in ("boot", "install", "test", "shutdown"):
            with self.subTest(op=op):
                code, out = self.op(op, resource="golden-17", base=["golden-17"])
                self.assertEqual((code, self.codes(out)), (1, ["KOS3202"]))
                self.assertEqual({path.name: path.read_bytes() for path in self.root.glob("*.json")}, before)
        before = self.lease_file().read_bytes()
        code, out = self.op("clone", resource="golden-17", base=["golden-17"])
        self.assertEqual((code, self.tokens(out)), (2, ["authorization_action_mismatch"]))
        self.assertEqual(self.adapter.calls, [])
        self.assertEqual(self.lease_file().read_bytes(), before)
        code, out = self.op("boot", lease_id="NONE", resource="clone-1")
        self.assertEqual((code, self.tokens(out)), (1, ["operate_non_leased_resource"]))
        self.assertEqual(self.acquire("b", "L2", resource="clone-2")[0], 0)
        code, out = self.op("boot", lease_id="L2", resource="clone-2")
        self.assertEqual((code, self.tokens(out)), (1, ["operate_non_leased_resource"]))
        code, out = self.op("boot", lease_id="L2", resource="clone-3", name="b")
        self.assertEqual((code, self.tokens(out)), (1, ["operate_non_leased_resource"]))
        self.assertEqual(self.acquire("c", "L3", resource="clone-4", mode="shared-read")[0], 0)
        code, out = self.op("install", name="c", lease_id="L3", resource="clone-4")
        self.assertEqual((code, self.tokens(out)), (1, ["operate_non_leased_resource"]))
        self.assertEqual(self.adapter.calls, [])
        self.assertEqual(self.op("inspect", name="c", lease_id="L3", resource="clone-4")[0], 0)
        self.adapter.calls.clear()
        before = self.lease_file("L2").read_bytes()
        code, out = self.op("boot", name="b", lease_id="L2", resource="clone-2")
        # B07: a leased non-read op with no Assignment no longer reaches the authorization gate.
        self.assertEqual((code, self.tokens(out)), (2, ["record_unreadable"]))
        self.assertNotIn("adapter_call", out)
        self.assertEqual(self.adapter.calls, [])
        self.assertEqual(self.lease_file("L2").read_bytes(), before)
        code, out = self.op("boot", name="b", lease_id="L2", resource="clone-2", probes=FakeProbes(now=NOW + timedelta(seconds=900)))
        self.assertEqual((code, self.tokens(out)), (1, ["lease_expired"]))
        before = {path.name: path.read_bytes() for path in self.root.glob("*.json")}
        code, out = self.op("format", resource="clone-2")
        self.assertEqual((code, out), (64, None))
        self.assertEqual({path.name: path.read_bytes() for path in self.root.glob("*.json")}, before)
        code, out = self.run_tool("op", "--kind", "simulator", "--lease-id", "L2", "--resource-id", "clone-2", "--op", "boot",
                                  "--adapter", "simctl", *owner_args("b"))
        self.assertEqual((code, out), (64, None))


class AuditTests(LeaseCase):
    def test_audit_events_are_complete(self):
        """V-L02-12: acquire, renew, transfer (offer and accept), release and reclaim each emit one kos-workspace-reports-v1
        lease_event on stdout (deterministic sorted-key JSON through main), covering all five event names."""
        seen = []
        for argv in (["acquire", "--kind", "device", "--lease-id", "D1", "--resource-id", "udid-1", "--purpose", "p", "--ttl-seconds", "60",
                      *owner_args("a")],
                     ["renew", "--kind", "device", "--lease-id", "D1", *owner_args("a")],
                     ["offer-transfer", "--kind", "device", "--lease-id", "D1", *owner_args("a"), "--to-task", "KOS-TEST-001", "--to-lane", "quality"],
                     ["accept-transfer", "--kind", "device", "--lease-id", "D1", *owner_args("b")],
                     ["release", "--kind", "device", "--lease-id", "D1", *owner_args("b")],
                     ["acquire", "--kind", "device", "--lease-id", "D2", "--resource-id", "udid-1", "--purpose", "p", "--ttl-seconds", "60",
                      *owner_args("a")]):
            code, out = self.run_tool(*argv)
            self.assertEqual(code, 0, out)
            seen.extend(out["events"])
        gone = FakeProbes(now=NOW + timedelta(seconds=61), procs={4103: OWNERS["c"]["pid_start_time"]})
        code, out = self.run_tool("reclaim", "--kind", "device", "--lease-id", "D2", *owner_args("c"), probes=gone)
        self.assertEqual(code, 0, out)
        seen.extend(out["events"])
        self.assertEqual([event["event"] for event in seen], ["acquire", "renew", "transfer", "transfer", "release", "acquire", "reclaim"])
        self.assertEqual({event["event"] for event in seen}, set(kw.LEASE_EVENTS))
        buffer = io.StringIO()
        original = kl.Probes
        try:
            kl.Probes = lambda: FakeProbes(now=NOW + timedelta(seconds=120))
            code = kl.main(["status", "--lease-root", str(self.root), "--kind", "device"], stdout=buffer)
        finally:
            kl.Probes = original
        self.assertEqual(code, 0)
        text = buffer.getvalue()
        self.assertEqual(text, kw.dumps(json.loads(text)) + "\n")
        self.assertEqual(json.loads(text)["leases"], [])

    def test_status_is_read_only(self):
        """V-L02-12, V-L02-2: status lists leases with expired / owner_state and never creates the lease root or rewrites a file."""
        code, out = self.run_tool("status", "--kind", "simulator")
        self.assertEqual((code, out["leases"]), (0, []))
        self.assertFalse(self.root.exists())
        self.assertEqual(self.acquire(ttl=60)[0], 0)
        before = self.lease_file().read_bytes()
        code, out = self.run_tool("status", "--kind", "simulator", probes=FakeProbes(now=NOW + timedelta(seconds=60), procs={}))
        self.assertEqual(code, 0)
        self.assertEqual([(item["lease"]["lease_id"], item["expired"], item["owner_state"]) for item in out["leases"]], [("L1", True, "absent")])
        self.assertEqual(self.lease_file().read_bytes(), before)

    def test_default_lease_root(self):
        """V-L02-9: without --lease-root the root is ~/.kos/leases (parsed only; the tests never use it)."""
        options = kl.parse_options(["status", "--kind", "simulator"])
        self.assertEqual(options.lease_root, Path.home() / ".kos" / "leases")


class ProbeTests(unittest.TestCase):
    def test_linux_proc_identity_probe(self):
        """V-L02-8, V-L02-13: pid_start_time is /proc/<pid>/stat field 22 (after a comm containing spaces and parentheses)
        converted with btime and SC_CLK_TCK; boot_id is /proc/sys/kernel/random/boot_id; a missing or malformed file gives
        None (identity unavailable), a missing pid directory gives "not alive", a missing /proc gives None."""
        proc = CASES["proc"]
        with tempfile.TemporaryDirectory(prefix="kos-lease-proc-") as tmp:
            root = Path(tmp)
            (root / str(proc["pid"])).mkdir()
            fields = ["S"] + ["0"] * 18 + [str(proc["starttime_ticks"])] + ["0"] * 30
            (root / str(proc["pid"]) / "stat").write_text(f"{proc['pid']} ({proc['comm']}) " + " ".join(fields) + "\n", encoding="utf-8")
            (root / "stat").write_text(f"cpu 1 2 3\nbtime {proc['btime']}\nprocesses 9\n", encoding="utf-8")
            (root / "sys" / "kernel" / "random").mkdir(parents=True)
            (root / "sys" / "kernel" / "random" / "boot_id").write_text(BOOT + "\n", encoding="utf-8")
            probes = kl.Probes(platform="linux", proc_root=str(root), clk_tck=proc["clk_tck"])
            self.assertEqual(probes.pid_start_time(proc["pid"]), proc["expected_start"])
            self.assertEqual(probes.boot_id(), BOOT)
            self.assertTrue(probes.pid_alive(proc["pid"]))
            self.assertFalse(probes.pid_alive(proc["pid"] + 1))
            self.assertIsNone(probes.pid_start_time(proc["pid"] + 1))
            (root / str(proc["pid"]) / "stat").write_text(f"{proc['pid']} ({proc['comm']}) S 1 2\n", encoding="utf-8")
            self.assertIsNone(probes.pid_start_time(proc["pid"]))
            (root / "stat").write_text("cpu 1 2 3\n", encoding="utf-8")
            self.assertIsNone(probes.pid_start_time(proc["pid"]))
            (root / "sys" / "kernel" / "random" / "boot_id").write_text("\n", encoding="utf-8")
            self.assertIsNone(probes.boot_id())
        missing = kl.Probes(platform="linux", proc_root=str(Path(tmp) / "absent"))
        self.assertIsNone(missing.pid_alive(1))
        self.assertIsNone(missing.boot_id())

    def test_macos_identity_probe_commands(self):
        """V-L02-8, V-L02-13: on macOS pid_start_time is ``ps -o lstart= -p <pid>`` and boot_id ``sysctl -n kern.boottime``
        (read-only commands through an injected runner); a failing or empty command gives None; other platforms give None."""
        calls = []

        def runner(command):
            calls.append(command)
            if command[0] == "ps":
                return 0, " Fri Oct  2 11:00:00 2026\n", ""
            return 0, "{ sec = 1790935200, usec = 0 } Fri Oct  2 10:00:00 2026\n", ""

        probes = kl.Probes(runner=runner, platform="darwin")
        self.assertEqual(probes.pid_start_time(42), "Fri Oct 2 11:00:00 2026")
        self.assertEqual(probes.boot_id(), "{ sec = 1790935200, usec = 0 } Fri Oct  2 10:00:00 2026")
        self.assertEqual(calls, [["ps", "-o", "lstart=", "-p", "42"], ["sysctl", "-n", "kern.boottime"]])
        failing = kl.Probes(runner=lambda command: (1, "", "no such process"), platform="darwin")
        self.assertIsNone(failing.pid_start_time(42))
        self.assertIsNone(failing.boot_id())
        empty = kl.Probes(runner=lambda command: (0, "  \n", ""), platform="darwin")
        self.assertIsNone(empty.pid_start_time(42))
        other = kl.Probes(platform="win32")
        self.assertIsNone(other.boot_id())
        self.assertIsNone(other.pid_start_time(42))

    @unittest.skipUnless(sys.platform.startswith("linux") and Path("/proc/self/stat").exists(), "Linux /proc only")
    def test_real_proc_probe_is_stable(self):
        """V-L02-8: the real read-only /proc probe returns a stable start time for this process and a boot ID."""
        probes = kl.Probes()
        first = probes.pid_start_time(os.getpid())
        self.assertIsNotNone(first)
        self.assertEqual(probes.pid_start_time(os.getpid()), first)
        self.assertTrue(probes.pid_alive(os.getpid()))
        self.assertIsNotNone(probes.boot_id())


class ToolGuardTests(unittest.TestCase):
    def test_kos_lease_tool_guard(self):
        """V-L02-9, V-L02-13 (code table): kos_lease.py is under the R2S3-01 / R2S3-02 tool guard (R2S5-10 carry-over): it uses
        no SUPERSEDED_FOR_TOOLS function through any import form, never names KOS3527 / remote_head_unverifiable, imports none
        of kos_ledger_check, kos_plan_check, kos_cleanup; the S6 codes are appended in KOS32xx without collisions, the
        section 4.1 lease tokens exist, every token literal it reports is in the code table, and every S6 token exits 1 or 2."""
        source = (ROOT / "scripts" / "kos_lease.py").read_text(encoding="utf-8")
        self.assertEqual(tpc.superseded_uses(source), set())
        self.assertNotIn("KOS3527", source)
        self.assertNotIn("remote_head_unverifiable", source)
        tree = ast.parse(source)
        imported = {alias.name for node in ast.walk(tree) if isinstance(node, ast.Import) for alias in node.names}
        imported |= {node.module for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)}
        self.assertFalse(imported & {"kos_ledger_check", "kos_plan_check", "kos_cleanup"})
        self.assertEqual(set(kw.S6_CODES), {f"KOS32{n:02d}" for n in range(4, 14)})
        earlier = set(kw.CODES) - set(kw.S6_CODES)
        for code, (token, exit_code) in kw.S6_CODES.items():
            self.assertRegex(code, r"^KOS32[0-9]{2}$")
            self.assertEqual(kw.CODES[code], (token, exit_code))
            self.assertNotIn(code, earlier)
            self.assertEqual([other for other in earlier if kw.CODES[other][0] == token], [])
            self.assertIn(exit_code, (1, 2))
        self.assertEqual(kw.CODES[kw.TOKEN_TO_CODE["lease_file_invalid"]][1], 2)
        self.assertEqual(kw.CODES[kw.TOKEN_TO_CODE["lease_owner_identity_unavailable"]][1], 2)
        self.assertEqual(kw.CODES[kw.TOKEN_TO_CODE["lease_not_owner"]][1], 1)
        self.assertEqual(len(kw.TOKEN_TO_CODE), len(kw.CODES))
        calls = [node for node in ast.walk(tree) if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                 and node.func.attr == "add" and node.args and isinstance(node.args[0], ast.Constant)]
        literals = {node.args[0].value for node in calls if isinstance(node.args[0].value, str)}
        self.assertEqual(sorted(literal for literal in literals if literal not in kw.TOKEN_TO_CODE), [])
        self.assertEqual(literals, {token for token, _ in kw.S6_CODES.values()} | {"erase_or_delete_base_device", "operate_non_leased_resource", "authorization_action_mismatch"})
        self.assertEqual((kw.LEASE_TTL_MIN, kw.LEASE_TTL_MAX, kw.LEASE_TTL_DEFAULT, kw.LEASE_HEARTBEAT_DIVISOR), (60, 3600, 900, 3))
        self.assertTrue(os.access(ROOT / "scripts" / "kos_lease.py", os.X_OK))


# --------------------------------------------------------------------------
# Inserted in FIX-1 under AUTH-KOS-WORKSPACE-001-R2-E1-FIX ([E1] section 2.3, option L). Nothing above is changed.
# Records for the base-set tests are rendered into the test's temporary directory; no real lease root is used.
# --------------------------------------------------------------------------
RESERVATION_CLONE = {"version": "1.0", "needs": ["simulator"], "env_policy": "clone-per-task",
                     "reservations": [{"kind": "simulator", "base_env_id": "iPhone-15-base", "allowed_ops": ["boot", "install"],
                                       "release_trigger": "assignment_close"}]}


class LeaseFix1Case(LeaseCase):
    def project(self, extensions=None, record_id="KOS-TEST-001"):
        base = Path(self._tmp.name) / "project"
        (base / "docs" / "assignments").mkdir(parents=True, exist_ok=True)
        envelope = {"record_id": record_id, "record_type": "assignment", "status": "active"}
        if extensions is not None:
            envelope["extensions"] = extensions
        (base / "docs" / "assignments" / f"{record_id}.md").write_text(
            f"# {record_id}\n\n```kos-record\n{json.dumps(envelope, indent=2)}\n```\n", encoding="utf-8")
        return base

    def op(self, op, resource, *extra, name="a", lease_id="L1", probes=None):
        return self.run_tool("op", "--kind", "simulator", "--lease-id", lease_id, "--resource-id", resource, "--op", op,
                             *owner_args(name), *extra, probes=probes)


class BaseSetFix1Tests(LeaseFix1Case):
    def test_base_set_is_resolved_from_the_records(self):
        """V-L02-5 / R2S6-01: the base set comes from the Assignment's kos.environment-reservation base_env_id: erase / delete of
        that device is refused (erase_or_delete_base_device) without any --base-env-id, other non-read operations on it are
        refused, --base-env-id only adds devices, and a non-base clone under a lease is still operated through the fake adapter."""
        base = self.project({"kos.environment-reservation": RESERVATION_CLONE})
        records = ("--assignment-id", "KOS-TEST-001", "--project-root", str(base), "--records-root", "docs/assignments")
        self.assertEqual(self.acquire(resource="iPhone-15-base")[0], 0)
        for op in ("erase", "delete", "erase_clone", "delete_clone"):
            with self.subTest(op=op):
                code, out = self.op(op, "iPhone-15-base", *records)
                self.assertEqual((code, self.tokens(out)), (1, ["erase_or_delete_base_device"]))
                self.assertEqual(out["base_set"], ["iPhone-15-base"])
        code, out = self.op("boot", "iPhone-15-base", *records)
        self.assertEqual((code, self.tokens(out)), (1, ["operate_non_leased_resource"]))
        self.assertEqual(self.acquire("a", "L2", resource="extra-base")[0], 0)
        before = self.lease_file("L2").read_bytes()
        code, out = self.op("erase", "extra-base", *records, "--base-env-id", "other", lease_id="L2")
        self.assertEqual((code, self.tokens(out)), (2, ["authorization_action_mismatch"]))
        self.assertEqual(out["base_set"], ["iPhone-15-base", "other"])
        self.assertEqual(self.adapter.calls, [])
        self.assertEqual(self.lease_file("L2").read_bytes(), before)
        code, out = self.op("erase", "extra-base", *records, "--base-env-id", "extra-base", lease_id="L2")
        self.assertEqual((code, self.tokens(out)), (1, ["erase_or_delete_base_device"]))
        profile = Path(self._tmp.name) / "profile.json"
        profile.write_text(json.dumps({"record_envelopes": {"record_roots": ["docs/assignments"]}}), encoding="utf-8")
        code, out = self.op("delete", "iPhone-15-base", "--assignment-id", "KOS-TEST-001", "--project-root", str(base), "--profile", str(profile))
        self.assertEqual((code, self.tokens(out)), (1, ["erase_or_delete_base_device"]))

    def test_destructive_op_without_a_resolvable_base_set_is_refused(self):
        """V-L02-5 / R2S6-01: a destructive operation is refused with record_unreadable (exit 2) and never reaches the adapter when
        no --assignment-id is given, the Assignment is missing, it has no kos.environment-reservation, the reservation is not
        interpretable, or no records root / Profile is available; read operations under a lease are unaffected."""
        self.assertEqual(self.acquire(resource="clone-1")[0], 0)
        missing_ext = self.project({}, record_id="KOS-TEST-001")
        cases = {
            "no_assignment_id": (),
            "assignment_missing": ("--assignment-id", "KOS-NOPE-1", "--project-root", str(missing_ext), "--records-root", "docs/assignments"),
            "no_reservation": ("--assignment-id", "KOS-TEST-001", "--project-root", str(missing_ext), "--records-root", "docs/assignments"),
            "no_roots_no_profile": ("--assignment-id", "KOS-TEST-001", "--project-root", str(missing_ext)),
        }
        for name, extra in cases.items():
            with self.subTest(case=name):
                code, out = self.op("erase", "clone-1", *extra)
                self.assertEqual(code, 2, out)
                self.assertIn("record_unreadable", self.tokens(out))
        bad = self.project({"kos.environment-reservation": dict(RESERVATION_CLONE, reservations="x")}, record_id="KOS-TEST-002")
        code, out = self.op("delete", "clone-1", "--assignment-id", "KOS-TEST-002", "--project-root", str(bad), "--records-root", "docs/assignments")
        self.assertEqual(code, 2, out)
        self.assertIn("record_unreadable", self.tokens(out))
        self.assertEqual(self.adapter.calls, [])
        self.assertEqual(self.op("inspect", "clone-1")[0], 0)
        self.assertEqual(self.kw_code("record_unreadable"), "KOS3419")

    def kw_code(self, token):
        return kw.TOKEN_TO_CODE[token]

    def test_read_op_on_a_base_device_needs_a_lease(self):
        """V-L02-5 / S6-Q-02 O9: a read operation on a base device is allowed only under the caller's lease; without one it is
        operate_non_leased_resource (exit 1) and never reaches the adapter."""
        code, out = self.op("inspect", "golden-17", "--base-env-id", "golden-17", lease_id="NONE")
        self.assertEqual((code, self.tokens(out)), (1, ["operate_non_leased_resource"]))
        self.assertEqual(self.adapter.calls, [])


class ClockRollbackFix1Tests(LeaseFix1Case):
    def test_rollback_in_renew_transfer_and_op(self):
        """V-L02-10 / R2S6-02 / S6-Q-03: a clock earlier than heartbeat_at / acquired_at (or offered_at) gives a deterministic
        lease_file_invalid (exit 2, "clock rollback") with a tool_result for renew, offer-transfer, accept-transfer and op, and
        the lease file is unchanged."""
        self.assertEqual(self.acquire()[0], 0)
        before = self.lease_file().read_bytes()
        back = FakeProbes(now=NOW - timedelta(seconds=30))
        for argv in (["renew", "--kind", "simulator", "--lease-id", "L1", *owner_args("a")],
                     ["offer-transfer", "--kind", "simulator", "--lease-id", "L1", *owner_args("a"), "--to-task", "KOS-TEST-001", "--to-lane", "quality"],
                     ["op", "--kind", "simulator", "--lease-id", "L1", "--resource-id", "sim-1", "--op", "boot", *owner_args("a")]):
            with self.subTest(command=argv[0]):
                code, out = self.run_tool(*argv, probes=back)
                self.assertEqual((code, self.tokens(out)), (2, ["lease_file_invalid"]), out)
                self.assertIn("clock rollback", out["tool_result"]["diagnostics"][0]["message"])
                self.assertEqual(self.lease_file().read_bytes(), before)
        later = FakeProbes(now=NOW + timedelta(seconds=60))
        self.assertEqual(self.run_tool("offer-transfer", "--kind", "simulator", "--lease-id", "L1", *owner_args("a"), "--to-task", "KOS-TEST-001",
                                       "--to-lane", "quality", probes=later)[0], 0)
        offered = self.lease_file().read_bytes()
        code, out = self.run_tool("accept-transfer", "--kind", "simulator", "--lease-id", "L1", *owner_args("b"),
                                  probes=FakeProbes(now=NOW + timedelta(seconds=30)))
        self.assertEqual((code, self.tokens(out)), (2, ["lease_file_invalid"]), out)
        self.assertEqual(self.lease_file().read_bytes(), offered)

    def test_internal_errors_end_with_a_tool_result(self):
        """V-L02-10 / R2S6-02 / S6-Q-03: an internal error inside a command (here an OSError from the store) is caught by
        execute and reported as lease_file_invalid (exit 2) with a tool_result instead of a traceback and exit 1."""
        self.assertEqual(self.acquire()[0], 0)
        original = kl.Store.replace

        def broken(store, value):
            raise OSError("disk full (injected)")

        kl.Store.replace = broken
        try:
            code, out = self.run_tool("renew", "--kind", "simulator", "--lease-id", "L1", *owner_args("a"),
                                      probes=FakeProbes(now=NOW + timedelta(seconds=60)))
        finally:
            kl.Store.replace = original
        self.assertEqual((code, self.tokens(out)), (2, ["lease_file_invalid"]), out)
        self.assertIn("internal error OSError", out["tool_result"]["diagnostics"][0]["message"])

    def test_hold_releases_on_clock_rollback(self):
        """V-L02-10, V-L02-12 / R2S6-02: when the clock moves back during hold the renewal is refused (lease_file_invalid, exit
        2), the helper stops with stopped = clock_rollback and releases its lease (acquire and release events)."""
        pid = os.getpid()

        def rollback(probes):
            probes.clock -= timedelta(seconds=600)

        probes = FakeProbes(procs={pid: "2026-10-02T12:00:00.000Z"}, on_sleep=rollback)
        code, out = self.run_tool("hold", "--kind", "port", "--lease-id", "HR", "--resource-id", "9002", "--purpose", "dev", "--task", "T",
                                  "--lane", "executor", "--runtime-instance", "r", "--beats", "3", probes=probes)
        self.assertEqual((code, self.tokens(out), out["stopped"]), (2, ["lease_file_invalid"], "clock_rollback"))
        self.assertEqual([event["event"] for event in out["events"]], ["acquire", "release"])
        self.assertFalse((self.root / "port" / "HR.json").exists())


class StoreHardeningFix1Tests(LeaseFix1Case):
    def test_symlinked_root_and_reclaimed_dir_are_refused(self):
        """V-L02-9 / S6-Q-02 A4, A5: a lease root that is itself a symlink, or a _reclaimed directory that is a symlink, is a usage
        error (64); nothing is written through the link."""
        real = Path(self._tmp.name) / "elsewhere"
        real.mkdir()
        os.symlink(real, self.root)
        self.assertEqual(self.acquire(), (64, None))
        self.assertEqual(self.run_tool("status", "--kind", "simulator"), (64, None))
        self.assertEqual(os.listdir(real), [])
        os.unlink(self.root)
        (self.root / "simulator").mkdir(parents=True)
        os.symlink(real, self.root / "simulator" / "_reclaimed")
        self.assertEqual(self.acquire(), (64, None))
        self.assertEqual(os.listdir(real), [])

    def test_lock_file_symlink_is_not_followed(self):
        """V-L02-9 / S6-Q-02 A6: a .lock that is a symlink is not followed (O_NOFOLLOW): acquire fails closed (exit 2, a
        tool_result) and the link target is neither created nor written."""
        (self.root / "simulator").mkdir(parents=True)
        target = Path(self._tmp.name) / "victim"
        os.symlink(target, self.root / "simulator" / ".lock")
        code, out = self.acquire()
        self.assertEqual((code, self.tokens(out)), (2, ["lease_file_invalid"]), out)
        self.assertFalse(target.exists())
        self.assertFalse(self.lease_file().exists())

    def test_renew_and_transfer_replace_the_file_atomically(self):
        """V-L02-10 / S6-Q-02 A7: renew and offer-transfer write a new file and rename it over the lease (a new inode; the
        old content is never truncated in place) and leave no temporary file."""
        self.assertEqual(self.acquire()[0], 0)
        first = self.lease_file().stat().st_ino
        held = os.open(self.lease_file(), os.O_RDONLY)
        try:
            old = os.read(held, 65536)
            self.assertEqual(self.run_tool("renew", "--kind", "simulator", "--lease-id", "L1", *owner_args("a"),
                                           probes=FakeProbes(now=NOW + timedelta(seconds=60)))[0], 0)
            os.lseek(held, 0, os.SEEK_SET)
            self.assertEqual(os.read(held, 65536), old)  # the old inode still holds the complete old lease
        finally:
            os.close(held)
        second = self.lease_file().stat().st_ino
        self.assertNotEqual(first, second)
        self.assertEqual(self.run_tool("offer-transfer", "--kind", "simulator", "--lease-id", "L1", *owner_args("a"), "--to-task",
                                       "KOS-TEST-001", "--to-lane", "quality", probes=FakeProbes(now=NOW + timedelta(seconds=90)))[0], 0)
        self.assertNotEqual(self.lease_file().stat().st_ino, second)
        self.assertEqual(sorted(os.listdir(self.root / "simulator")), [".lock", "L1.json"])

    def test_oversized_lease_file_is_invalid(self):
        """V-L02-2 / S6-Q-02 A10: a lease file above 64 KiB is lease_file_invalid (exit 2) even when it is otherwise valid JSON."""
        self.assertEqual(self.acquire()[0], 0)
        lease = self.read_lease()
        self.lease_file().write_text(json.dumps(lease) + " " * 70000 + "\n", encoding="utf-8")
        code, out = self.run_tool("renew", "--kind", "simulator", "--lease-id", "L1", *owner_args("a"))
        self.assertEqual((code, self.tokens(out)), (2, ["lease_file_invalid"]))
        self.assertIn("64 KiB", out["tool_result"]["diagnostics"][0]["message"])

    def test_default_lease_ids_are_unique(self):
        """V-L02-1 / S6-Q-02 A11: acquire without --lease-id generates a fresh lease_id each time, so two leases on different
        resources coexist."""
        ids = []
        for resource in ("sim-1", "sim-2"):
            code, out = self.run_tool("acquire", "--kind", "simulator", "--resource-id", resource, "--purpose", "p", *owner_args("a"))
            self.assertEqual(code, 0, out)
            ids.append(out["lease"]["lease_id"])
        self.assertNotEqual(ids[0], ids[1])
        self.assertTrue(all(lease_id.startswith("lease-") for lease_id in ids))

    def test_release_without_kind_directory_reports_lease_absent(self):
        """V-L02-7 / S6-Q-02 R4: release when the kind directory does not exist reports lease_absent (exit 1), never a silent
        exit 0, and creates nothing."""
        code, out = self.run_tool("release", "--kind", "simulator", "--lease-id", "L1", *owner_args("a"))
        self.assertEqual((code, self.tokens(out)), (1, ["lease_absent"]))
        self.assertFalse(self.root.exists())

    def test_symlinked_lease_file_is_refused(self):
        """V-L02-2 / S6-Q-01 M26: a lease file that is a symlink to a valid lease elsewhere (same lease_id and kind) is not
        followed: renew, release and status report lease_file_invalid (exit 2) and the target is unchanged."""
        self.assertEqual(self.acquire()[0], 0)
        lease = self.read_lease()
        elsewhere = Path(self._tmp.name) / "elsewhere.json"
        elsewhere.write_text(json.dumps(lease) + "\n", encoding="utf-8")
        os.unlink(self.lease_file())
        os.symlink(elsewhere, self.lease_file())
        before = elsewhere.read_bytes()
        for argv in (["renew", "--kind", "simulator", "--lease-id", "L1", *owner_args("a")],
                     ["release", "--kind", "simulator", "--lease-id", "L1", *owner_args("a")],
                     ["status", "--kind", "simulator"]):
            with self.subTest(command=argv[0]):
                code, out = self.run_tool(*argv)
                self.assertEqual((code, self.tokens(out)), (2, ["lease_file_invalid"]), out)
        self.assertEqual(elsewhere.read_bytes(), before)
        self.assertTrue(self.lease_file().is_symlink())


class CliAndTransferFix1Tests(LeaseFix1Case):
    def test_lease_id_and_kind_are_validated(self):
        """V-L02-9 / S6-Q-02 P1, P2, P4: a --lease-id with "/" or a leading "." and a --kind that is not a known or adopter kind
        (e.g. "../x") are usage errors (64) and nothing is created."""
        for lease_id in ("a/b", ".hidden", "../L1"):
            with self.subTest(lease_id=lease_id):
                self.assertEqual(self.acquire(lease_id=lease_id), (64, None))
        for kind in ("../x", "x/y", "kos.sim", ""):
            with self.subTest(kind=kind):
                self.assertEqual(self.acquire(kind=kind), (64, None))
        self.assertFalse(self.root.exists())

    def test_only_the_named_receiver_lane_accepts(self):
        """V-L02-11 / S6-Q-02 O5: an offer names {task, lane}; the same task in another lane cannot accept it
        (lease_transfer_unconfirmed, exit 1), the named receiver can."""
        self.assertEqual(self.acquire()[0], 0)
        self.assertEqual(self.run_tool("offer-transfer", "--kind", "simulator", "--lease-id", "L1", *owner_args("a"), "--to-task", "KOS-TEST-001",
                                       "--to-lane", "quality")[0], 0)
        other_lane = ["--task", "KOS-TEST-001", "--lane", "architecture", "--runtime-instance", "agent-x", "--owner-pid", str(OWNERS["c"]["pid"])]
        code, out = self.run_tool("accept-transfer", "--kind", "simulator", "--lease-id", "L1", *other_lane)
        self.assertEqual((code, self.tokens(out)), (1, ["lease_transfer_unconfirmed"]))
        self.assertEqual(self.read_lease()["owner"], full_owner("a"))
        self.assertEqual(self.run_tool("accept-transfer", "--kind", "simulator", "--lease-id", "L1", *owner_args("b"))[0], 0)

    def test_main_registers_sigterm_so_hold_releases(self):
        """V-L02-10 / S6-Q-02 X4: main installs the SIGTERM handler that turns termination into KeyboardInterrupt, so a
        terminated hold takes the interrupted path and releases its lease."""
        import signal
        previous = signal.getsignal(signal.SIGTERM)
        try:
            signal.signal(signal.SIGTERM, signal.SIG_DFL)
            original = kl.Probes
            kl.Probes = lambda: FakeProbes()
            try:
                self.assertEqual(kl.main(["status", "--lease-root", str(self.root), "--kind", "simulator"], stdout=io.StringIO()), 0)
            finally:
                kl.Probes = original
            self.assertIs(signal.getsignal(signal.SIGTERM), kl._interrupt)
            with self.assertRaises(KeyboardInterrupt):
                kl._interrupt(signal.SIGTERM, None)
        finally:
            signal.signal(signal.SIGTERM, previous)


class ToolGuardFix1Tests(unittest.TestCase):
    def test_fix1_token_set(self):
        """V-L02-9, V-L02-13 (code table) / R2S6-01: every token kos-sim reports (Lease.add literals plus the FIX-1 base-set token
        emitted through kw.diag) is in the code table; the full set is the S6 set, the two op guard tokens and record_unreadable
        (KOS3419, exit 2); kos_lease.py stays executable (S5-Q-06 pattern)."""
        source = (ROOT / "scripts" / "kos_lease.py").read_text(encoding="utf-8")
        tree = ast.parse(source)
        literals = {node.args[0].value for node in ast.walk(tree) if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                    and node.func.attr in ("add", "diag") and node.args and isinstance(node.args[0], ast.Constant)
                    and isinstance(node.args[0].value, str)}
        literals.add(kl.BASE_SET_UNRESOLVED_TOKEN)
        expected = {token for token, _ in kw.S6_CODES.values()} | {"erase_or_delete_base_device", "operate_non_leased_resource", "record_unreadable", "authorization_action_mismatch"}
        self.assertEqual(literals, expected)
        self.assertEqual(sorted(token for token in literals if token not in kw.TOKEN_TO_CODE), [])
        self.assertEqual(kw.CODES[kw.TOKEN_TO_CODE[kl.BASE_SET_UNRESOLVED_TOKEN]], ("record_unreadable", 2))
        self.assertIn("kw.diag(BASE_SET_UNRESOLVED_TOKEN", source)
        self.assertTrue(os.access(ROOT / "scripts" / "kos_lease.py", os.X_OK))



# --------------------------------------------------------------------------
# Inserted in FIX-2 under AUTH-KOS-WORKSPACE-001-R2-FIX-2 (section 2.4). Nothing above is changed.
# --------------------------------------------------------------------------
class LeaseFix2Tests(LeaseFix1Case):
    """FIX-2 section 2.4: record-root binding (R2F1-03 part), decide-before-call (QL14 / QL15 / QL17), the FIX1-Q-01 lease
    survivors QL8, QP1b, QO5b and the R2F1-06 guard over the tokens actually emitted. The fake adapter's call list must stay
    empty for every refused operation."""

    def records(self, base, root="docs/assignments", record_id="KOS-TEST-001"):
        return ("--assignment-id", record_id, "--project-root", str(base), "--records-root", root)

    def test_fix2_records_root_is_bound_to_the_project(self):
        """R2F1-03 / FIX1-Q-04 (record-root part): an absolute --records-root, one that escapes --project-root, or one the
        project's Profile does not list (a forged minimal Assignment in an operator-chosen directory) is a usage error (64)
        and never reaches the adapter; a listed root still resolves the base set."""
        base = self.project({"kos.environment-reservation": RESERVATION_CLONE})
        forged = base / "forged"
        forged.mkdir()
        (forged / "KOS-TEST-001.md").write_text("# KOS-TEST-001\n\n```kos-record\n" + json.dumps(
            {"record_id": "KOS-TEST-001", "record_type": "assignment", "status": "active",
             "extensions": {"kos.environment-reservation": dict(RESERVATION_CLONE, reservations=[])}}) + "\n```\n", encoding="utf-8")
        self.assertEqual(self.acquire(resource="iPhone-15-base")[0], 0)
        outside = Path(self._tmp.name) / "outside"
        outside.mkdir()
        for root in (str(outside), "../outside", "docs/../../outside"):
            with self.subTest(root=root):
                self.assertEqual(self.op("erase", "iPhone-15-base", *self.records(base, root)), (64, None))
        (base / ".kos").mkdir()
        (base / ".kos" / "project.json").write_text(json.dumps({"record_envelopes": {"record_roots": ["docs/assignments"]}}), encoding="utf-8")
        self.assertEqual(self.op("erase", "iPhone-15-base", *self.records(base, "forged")), (64, None))
        self.assertEqual(self.adapter.calls, [])
        code, out = self.op("erase", "iPhone-15-base", *self.records(base, "docs/assignments/"))
        self.assertEqual((code, self.tokens(out)), (1, ["erase_or_delete_base_device"]))

    def test_fix2_ql14_record_loading_error_never_reaches_the_adapter(self):
        """QL14: an unreadable record under the records root makes the base set unresolvable (record_unreadable, exit 2);
        no base set is computed and the adapter is never called, even for a non-base clone under a lease."""
        base = self.project({"kos.environment-reservation": RESERVATION_CLONE})
        (base / "docs" / "assignments" / "broken.md").write_text("# broken\n\n```kos-record\n{not json\n```\n", encoding="utf-8")
        self.assertEqual(self.acquire(resource="clone-1")[0], 0)
        code, out = self.op("erase", "clone-1", *self.records(base))
        self.assertEqual(code, 2, out)
        self.assertIn("record_unreadable", self.tokens(out))
        self.assertNotIn("base_set", out)
        self.assertNotIn("adapter_call", out)
        self.assertEqual(self.adapter.calls, [])

    def test_fix2_ql15_blocking_extension_diagnostic_never_reaches_the_adapter(self):
        """QL15: a blocking diagnostic of the Assignment's extensions (here an invalid kos.resource-ledger next to a valid
        reservation) makes the base set unresolvable (exit 2); no base set is computed and the adapter is never called."""
        base = self.project({"kos.environment-reservation": RESERVATION_CLONE, "kos.resource-ledger": {"version": "1.0"}})
        self.assertEqual(self.acquire(resource="clone-1")[0], 0)
        code, out = self.op("delete", "clone-1", *self.records(base))
        self.assertEqual(code, 2, out)
        self.assertNotIn("base_set", out)
        self.assertEqual(self.adapter.calls, [])

    def test_fix2_ql17_clone_destruction_resolves_the_base_set(self):
        """QL17: erase_clone / delete_clone resolve the base set like erase / delete: without --assignment-id they are
        record_unreadable (exit 2) and the adapter is never called; with the records they run on a non-base clone."""
        self.assertEqual(self.acquire(resource="clone-1")[0], 0)
        base = self.project({"kos.environment-reservation": RESERVATION_CLONE})
        for op in ("erase_clone", "delete_clone"):
            with self.subTest(op=op):
                code, out = self.op(op, "clone-1")
                self.assertEqual((code, self.tokens(out)), (2, ["record_unreadable"]))
                self.assertEqual(self.adapter.calls, [])
        before = self.lease_file().read_bytes()
        code, out = self.op("erase_clone", "clone-1", *self.records(base))
        self.assertEqual((code, self.tokens(out)), (2, ["authorization_action_mismatch"]))
        self.assertEqual(out["base_set"], ["iPhone-15-base"])
        self.assertEqual(self.adapter.calls, [])
        self.assertEqual(self.lease_file().read_bytes(), before)

    def test_fix2_decide_before_call(self):
        """QL14 / QL15 (code): an UNKNOWN diagnostic recorded before the adapter call stops the operation; the adapter is
        called only from a run whose diagnostics are all below exit 2."""
        source = (ROOT / "scripts" / "kos_lease.py").read_text(encoding="utf-8")
        body = source.split("    def op(self) -> None:", 1)[1].split("\n    def ", 1)[0]
        self.assertLess(body.index("kw.exit_code_for(self.diags) == kw.EXIT_UNKNOWN"), body.index("self.adapter.execute("))
        self.assertEqual(self.acquire(resource="clone-1")[0], 0)
        lease = kl.Lease(kl.parse_options(["op", "--lease-root", str(self.root), "--kind", "simulator", "--lease-id", "L1", "--resource-id",
                                            "clone-1", "--op", "inspect", *owner_args("a")]), self.probes, self.adapter)
        lease.add("lease_file_invalid", "$", "injected UNKNOWN before the call")
        lease.op()
        self.assertEqual(self.adapter.calls, [])

    def test_fix2_ql8_rollback_before_heartbeat_is_detected(self):
        """QL8: a clock between acquired_at and a later heartbeat_at is a rollback (lease_file_invalid, exit 2): renew writes
        nothing and op never reaches the adapter."""
        self.assertEqual(self.acquire(resource="clone-1")[0], 0)
        self.assertEqual(self.run_tool("renew", "--kind", "simulator", "--lease-id", "L1", *owner_args("a"),
                                       probes=FakeProbes(now=NOW + timedelta(seconds=300)))[0], 0)
        before = self.lease_file().read_bytes()
        between = FakeProbes(now=NOW + timedelta(seconds=100))
        code, out = self.run_tool("renew", "--kind", "simulator", "--lease-id", "L1", *owner_args("a"), probes=between)
        self.assertEqual((code, self.tokens(out)), (2, ["lease_file_invalid"]))
        self.assertIn("heartbeat_at", out["tool_result"]["diagnostics"][0]["message"])
        self.assertEqual(self.lease_file().read_bytes(), before)
        code, out = self.op("inspect", "clone-1", probes=between)
        self.assertEqual((code, self.tokens(out)), (2, ["lease_file_invalid"]))
        self.assertEqual(self.adapter.calls, [])

    def test_fix2_qp1b_lease_id_must_not_start_with_a_dash(self):
        """QP1b: a --lease-id starting with "-" (given as --lease-id=-x so argparse passes it) is a usage error (64) and
        nothing is created."""
        for lease_id in ("-x", "-", "--x"):
            with self.subTest(lease_id=lease_id):
                code, out = self.run_tool("acquire", "--kind", "simulator", f"--lease-id={lease_id}", "--resource-id", "sim-1",
                                          "--purpose", "p", *owner_args("a"))
                self.assertEqual((code, out), (64, None))
        self.assertFalse(self.root.exists())
        self.assertIsNone(kl.LEASE_ID.match("-x"))
        self.assertIsNotNone(kl.LEASE_ID.match("x-"))

    def test_fix2_qo5b_receiver_task_is_checked(self):
        """QO5b: accept-transfer checks the receiver's task as well as its lane: the named lane of another task cannot accept
        (lease_transfer_unconfirmed, exit 1) and the owner is unchanged; the named {task, lane} can."""
        self.assertEqual(self.acquire()[0], 0)
        self.assertEqual(self.run_tool("offer-transfer", "--kind", "simulator", "--lease-id", "L1", *owner_args("a"),
                                       "--to-task", "KOS-TEST-002", "--to-lane", "executor")[0], 0)
        other_task = ["--task", "KOS-TEST-009", "--lane", "executor", "--runtime-instance", "agent-x", "--owner-pid", str(OWNERS["c"]["pid"])]
        code, out = self.run_tool("accept-transfer", "--kind", "simulator", "--lease-id", "L1", *other_task)
        self.assertEqual((code, self.tokens(out)), (1, ["lease_transfer_unconfirmed"]))
        self.assertEqual(self.read_lease()["owner"], full_owner("a"))
        self.assertEqual(self.run_tool("accept-transfer", "--kind", "simulator", "--lease-id", "L1", *owner_args("c"))[0], 0)

    def test_fix2_guard_covers_the_tokens_actually_emitted(self):
        """R2F1-06 / FIX1-Q-03: the tokens kos-sim actually emits are its own literals plus exactly the four forwarded
        record-loading tokens (KOS3419, KOS3401, KOS3402, KOS3403); proposed_version_non_authoritative (KOS3418) is filtered
        and never emitted. Every emitted token is in the code table."""
        self.assertEqual(kl.FORWARDED_TOKENS, {"record_unreadable", "extension_namespace_unknown", "extension_version_unsupported",
                                               "extension_schema_invalid"})
        self.assertEqual(sorted(kw.TOKEN_TO_CODE[token] for token in kl.FORWARDED_TOKENS), ["KOS3401", "KOS3402", "KOS3403", "KOS3419"])
        source = (ROOT / "scripts" / "kos_lease.py").read_text(encoding="utf-8")
        tree = ast.parse(source)
        literals = {node.args[0].value for node in ast.walk(tree) if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                    and node.func.attr in ("add", "diag") and node.args and isinstance(node.args[0], ast.Constant)
                    and isinstance(node.args[0].value, str)} | {kl.BASE_SET_UNRESOLVED_TOKEN}
        self.assertNotIn("full set", source)
        self.assertEqual(self.acquire(resource="clone-1")[0], 0)
        cases = {
            "record_unreadable": {"kos.environment-reservation": RESERVATION_CLONE},
            "extension_namespace_unknown": {"kos.environment-reservation": RESERVATION_CLONE, "kos.not-a-namespace": {"version": "1.0"}},
            "extension_version_unsupported": {"kos.environment-reservation": dict(RESERVATION_CLONE, version="9.0")},
            "extension_schema_invalid": {"kos.environment-reservation": dict(RESERVATION_CLONE, env_policy="nonsense")},
            "proposed": {"kos.environment-reservation": dict(RESERVATION_CLONE, version="1.0-proposed")},
        }
        emitted: dict[str, set] = {}
        for name, extensions in cases.items():
            with self.subTest(case=name):
                base = self.project(extensions, record_id=f"KOS-G-{len(emitted)}")
                if name == "record_unreadable":
                    (base / "docs" / "assignments" / "zz-broken.md").write_text("```kos-record\n[\n```\n", encoding="utf-8")
                code, out = self.op("erase", "clone-1", *self.records(base, record_id=f"KOS-G-{len(emitted)}"), "--accept-proposed")
                emitted[name] = set(self.tokens(out))
                if name == "record_unreadable":
                    (base / "docs" / "assignments" / "zz-broken.md").unlink()
                self.assertEqual(code, 2, out)
                self.assertEqual(self.adapter.calls if code == 2 else [], [])
                self.adapter.calls.clear()
        everything = set().union(*emitted.values())
        self.assertLessEqual(everything, literals | kl.FORWARDED_TOKENS)
        for token in kl.FORWARDED_TOKENS:
            self.assertIn(token, emitted[token], emitted)
        self.assertNotIn("proposed_version_non_authoritative", everything)
        self.assertEqual(sorted(token for token in everything if token not in kw.TOKEN_TO_CODE), [])

    def test_fix2_absolute_records_root_inside_the_project_is_still_refused(self):
        """R2F1-03 (record-root part), relaxation guard: an absolute --records-root is a usage error (64) even when it
        resolves inside --project-root and the project has no Profile record_roots list; the relative spelling of the
        same directory still resolves the base set."""
        base = self.project({"kos.environment-reservation": RESERVATION_CLONE})
        self.assertFalse((base / ".kos" / "project.json").exists())
        self.assertEqual(self.acquire(resource="iPhone-15-base")[0], 0)
        self.assertEqual(self.op("erase", "iPhone-15-base", *self.records(base, str(base / "docs" / "assignments"))), (64, None))
        self.assertEqual(self.adapter.calls, [])
        code, out = self.op("erase", "iPhone-15-base", *self.records(base, "docs/assignments"))
        self.assertEqual((code, self.tokens(out)), (1, ["erase_or_delete_base_device"]))


class AuthorizationBoundaryTests(LeaseFix1Case):
    def test_each_state_changing_row_is_denied_and_a_free_text_scope_cannot_pass(self):
        """B13: every state-changing row in the map is denied with authorization_action_mismatch. The lease file
        is unchanged and the adapter is not called. A free-text scope is undecidable, so it is denied too.
        A positive pass is not claimed: no registered action can admit these operations yet."""
        mapped = json.loads(kl.OP_AUTHORIZATION_MAP.read_text(encoding="utf-8"))
        rows = {row["op"]: row for row in mapped["operations"]}
        self.assertEqual(set(rows), set(kl.ADAPTER_OPS))
        base = self.project({"kos.environment-reservation": RESERVATION_CLONE})
        records = ("--assignment-id", "KOS-TEST-001", "--project-root", str(base), "--records-root", "docs/assignments")
        self.assertEqual(self.acquire(resource="clone-1")[0], 0)
        before = self.lease_file().read_bytes()
        for op, row in rows.items():
            with self.subTest(op=op):
                if not row["state_changing"]:
                    self.assertIsNone(row["covering_action"])
                    self.assertEqual(row["scope_admission"], "not_applicable")
                    self.assertEqual(self.op(op, "clone-1", *records)[0], 0)
                    continue
                self.assertEqual(row["covering_action"], "environment_lease_op")
                self.assertEqual(row["target"], "resource_id")
                self.assertEqual(row["issuer"], "issuer_role")
                self.assertEqual(row["scope_admission"], "record")
                code, out = self.op(op, "clone-1", *records)
                self.assertEqual((code, self.codes(out)), (2, ["KOS3407"]))
                self.assertNotIn("adapter_call", out)
                self.assertEqual(self.lease_file().read_bytes(), before)
        self.assertEqual(self.adapter.calls, [{"adapter": "fake", "op": "inspect", "kind": "simulator", "resource_id": "clone-1", "performed": False}])
        # No single value in the map admits an operation: allow with no registered action, and a
        # registered action with any admission other than allow, both stay denied.
        self.assertFalse(kl.operation_admitted({"covering_action": None, "scope_admission": "allow"}))
        self.assertFalse(kl.operation_admitted({"covering_action": "not_an_action", "scope_admission": "allow"}))
        self.assertFalse(kl.operation_admitted({"covering_action": "phase_execution", "scope_admission": "allow"}))
        original = kl.OP_AUTHORIZATION_MAP
        scratch = Path(self._tmp.name)
        try:
            allowed = json.loads(original.read_text(encoding="utf-8"))
            for row in allowed["operations"]:
                if row["op"] == "clone":
                    row["covering_action"] = "phase_execution"
                    row["scope_admission"] = "allow"
            forged = scratch / "forged-map.json"
            forged.write_text(json.dumps(allowed), encoding="utf-8")
            kl.OP_AUTHORIZATION_MAP = forged
            self.assertIsNotNone(kl.state_changing_ops())
            code, out = self.op("clone", "clone-1")
            self.assertEqual((code, self.tokens(out)), (2, ["authorization_action_mismatch"]))
            broken = scratch / "broken-map.json"
            broken.write_text("{", encoding="utf-8")
            kl.OP_AUTHORIZATION_MAP = broken
            # B07: boot without an Assignment is record_unreadable before the map is consulted.
            # Pass the Assignment so this still tests the broken-map denial.
            code, out = self.op("boot", "clone-1", *records)
            self.assertEqual((code, self.tokens(out)), (2, ["authorization_action_mismatch"]))
            code, out = self.op("inspect", "clone-1")
            self.assertEqual(code, 0, out)
        finally:
            kl.OP_AUTHORIZATION_MAP = original
        self.assertEqual(self.lease_file().read_bytes(), before)

    def write_auth(self, base, op, resource="clone-1", *, operations=None, resources=None, exclude=None,
                   lease_id="L1", target=None, issuer="environment-approver", scope=None, record_id="AUTH-ENV-1"):
        """One authorization record. ``scope`` replaces the object; a string stays free text and must be denied."""
        if scope is None:
            scope = {
                "action": "environment_lease_op",
                "operations": [op] if operations is None else operations,
                "resources": [resource] if resources is None else resources,
                "exclude": [] if exclude is None else exclude,
                "lease_id": lease_id,
            }
        body = {
            "action": "environment_lease_op", "target": resource if target is None else target, "scope": scope,
            "exclusions": [], "issuer_role": issuer, "decision_source": "human-2026-12-11",
            "issued_at": "2026-12-11T00:00:00+08:00", "consumption_state": "not_applicable",
        }
        record = {"record_id": record_id, "record_type": "authorization", "status": "active", "authorization": body}
        (base / "docs" / "assignments" / f"{record_id}.md").write_text(
            f"# {record_id}\n\n```kos-record\n{json.dumps(record)}\n```\n", encoding="utf-8")

    def test_each_state_changing_op_passes_only_a_matching_scope(self):
        """B13: one positive case per state-changing op reaches the adapter. The same op is denied when the
        operation is missing, the resource is absent, an exclusion names the pair, or lease_id mismatches.
        Free text stays denied and is not parsed."""
        base = self.project({"kos.environment-reservation": RESERVATION_CLONE})
        records = ("--assignment-id", "KOS-TEST-001", "--project-root", str(base), "--records-root", "docs/assignments",
                   "--authorization-id", "AUTH-ENV-1", "--issuer-role", "environment-approver")
        self.assertEqual(self.acquire(resource="clone-1")[0], 0)
        mapped = {row["op"]: row for row in json.loads(kl.OP_AUTHORIZATION_MAP.read_text(encoding="utf-8"))["operations"]}
        for op, row in mapped.items():
            if not row["state_changing"]:
                continue
            with self.subTest(op=op, case="pass"):
                self.write_auth(base, op)
                self.adapter.calls.clear()
                code, out = self.op(op, "clone-1", *records)
                self.assertEqual(code, 0, out)
                self.assertEqual(self.adapter.calls, [{"adapter": "fake", "op": op, "kind": "simulator", "resource_id": "clone-1", "performed": False}])
            with self.subTest(op=op, case="missing-operation"):
                self.write_auth(base, op, operations=["boot"] if op != "boot" else ["clone"])
                self.adapter.calls.clear()
                code, out = self.op(op, "clone-1", *records)
                self.assertEqual((code, self.tokens(out)), (2, ["authorization_action_mismatch"]))
                self.assertEqual(self.adapter.calls, [])
            with self.subTest(op=op, case="resource"):
                self.write_auth(base, op, resources=["other-device"])
                self.adapter.calls.clear()
                code, out = self.op(op, "clone-1", *records)
                self.assertEqual((code, self.tokens(out)), (2, ["authorization_target_mismatch"]))
                self.assertEqual(self.adapter.calls, [])
            with self.subTest(op=op, case="exclude"):
                self.write_auth(base, op, exclude=[{"operation": op, "resource": "clone-1"}])
                self.adapter.calls.clear()
                code, out = self.op(op, "clone-1", *records)
                self.assertEqual((code, self.tokens(out)), (2, ["authorization_action_mismatch"]))
                self.assertEqual(self.adapter.calls, [])
            with self.subTest(op=op, case="lease"):
                self.write_auth(base, op, lease_id="lease-other")
                self.adapter.calls.clear()
                code, out = self.op(op, "clone-1", *records)
                self.assertEqual((code, self.tokens(out)), (2, ["authorization_action_mismatch"]))
                self.assertEqual(self.adapter.calls, [])
        self.write_auth(base, "boot", scope="please boot clone-1")
        self.adapter.calls.clear()
        code, out = self.op("boot", "clone-1", *records)
        self.assertEqual((code, self.tokens(out)), (2, ["authorization_action_mismatch"]))
        self.assertIn("free-text", out["tool_result"]["diagnostics"][0]["message"])
        self.assertEqual(self.adapter.calls, [])
        self.write_auth(base, "boot", target="other-device")
        self.adapter.calls.clear()
        code, out = self.op("boot", "clone-1", *records)
        self.assertEqual((code, self.tokens(out)), (2, ["authorization_target_mismatch"]))
        self.assertEqual(self.adapter.calls, [])
        self.write_auth(base, "boot")
        self.adapter.calls.clear()
        code, out = self.op("boot", "clone-1", *records[:-1], "someone-else")
        self.assertEqual((code, self.tokens(out)), (2, ["authorization_issuer_mismatch"]))
        self.assertEqual(self.adapter.calls, [])


class BaseSetB07Tests(LeaseFix1Case):
    """B07: non-read ops without an Assignment refuse before the adapter; a resolved set names its rule."""

    def test_non_read_ops_without_an_assignment_are_refused(self):
        """boot / shutdown / install / test with a live exclusive lease but no --assignment-id are
        record_unreadable (exit 2). The lease file is unchanged and the adapter is not called."""
        self.assertEqual(self.acquire(resource="clone-1")[0], 0)
        before = self.lease_file().read_bytes()
        for op in ("boot", "shutdown", "install", "test"):
            with self.subTest(op=op):
                self.adapter.calls.clear()
                code, out = self.op(op, "clone-1")
                self.assertEqual((code, self.tokens(out)), (2, ["record_unreadable"]))
                self.assertEqual(out["base_set_provenance"]["rule"], "unresolved_without_assignment")
                self.assertNotIn("base_set", out)
                self.assertNotIn("adapter_call", out)
                self.assertEqual(self.adapter.calls, [])
                self.assertEqual(self.lease_file().read_bytes(), before)

    def test_assignment_backed_base_set_still_admits_a_non_base_clone(self):
        """An Assignment-backed boot of a non-base clone still reaches the authorization gate
        (not record_unreadable) and records which rule produced the set."""
        base = self.project({"kos.environment-reservation": RESERVATION_CLONE})
        records = ("--assignment-id", "KOS-TEST-001", "--project-root", str(base), "--records-root", "docs/assignments")
        self.assertEqual(self.acquire(resource="clone-1")[0], 0)
        before = self.lease_file().read_bytes()
        code, out = self.op("boot", "clone-1", *records)
        self.assertEqual((code, self.tokens(out)), (2, ["authorization_action_mismatch"]))
        self.assertEqual(out["base_set"], ["iPhone-15-base"])
        # B08: the fixture Profile has no base_devices block, so the field records None (contributed nothing).
        # append-only-authorize: tests/test_kos_lease.py <sha256-of-old-assertion-lines> B08 provenance contract adds
        # profile_base_devices; the rewritten dict keeps every prior key/value and appends the new field.
        self.assertEqual(out["base_set_provenance"], {
            "rule": "assignment_reservation_plus_cli",
            "assignment_id": "KOS-TEST-001",
            "cli_base_env_id": [],
            "reservation_base_env_id": ["iPhone-15-base"],
            "records_binding": "working_tree_profile_roots",
            "profile_base_devices": None,
        })
        self.assertEqual(self.adapter.calls, [])
        self.assertEqual(self.lease_file().read_bytes(), before)

    def test_cli_base_env_id_records_its_own_rule(self):
        """A device named only by --base-env-id is refused as base without reading an Assignment,
        and the provenance says the CLI list was the rule."""
        self.assertEqual(self.acquire(resource="golden-17")[0], 0)
        before = self.lease_file().read_bytes()
        code, out = self.op("test", "golden-17", "--base-env-id", "golden-17")
        self.assertEqual((code, self.tokens(out)), (1, ["operate_non_leased_resource"]))
        self.assertEqual(out["base_set_provenance"]["rule"], "cli_base_env_id")
        self.assertEqual(out["base_set_provenance"]["records_binding"], "not_consulted")
        self.assertEqual(self.adapter.calls, [])
        self.assertEqual(self.lease_file().read_bytes(), before)


class BaseSetB08ProfileTests(LeaseFix1Case):
    """B08: the Profile ``base_devices`` block — an explicit list of environment ids. A named device is base
    (protected like any other base); a device not named is not; a missing block or unreadable Profile falls back
    to today's per-call behaviour (the Profile contributed nothing, recorded in provenance); an unparseable block
    refuses with profile_base_devices_invalid (KOS3213) before anything else is decided."""

    def write_profile(self, base, payload):
        """Write <project>/.kos/project.json; ``payload`` may be a dict, invalid JSON text, or None to skip."""
        if payload is None:
            return base
        target = base / ".kos"
        target.mkdir(parents=True, exist_ok=True)
        text = payload if isinstance(payload, str) else json.dumps(payload, indent=2)
        (target / "project.json").write_text(text, encoding="utf-8")
        return base

    def test_profile_block_admits_its_devices_as_base(self):
        """A device named only by the Profile block is base: with an Assignment resolving the set, erase on it is
        erase_or_delete_base_device (exit 1) and test on it is operate_non_leased_resource. (Without an Assignment
        the B07 refusal precedes the base guard — that contract is covered by its own tests.)"""
        base = self.write_profile(self.project({"kos.environment-reservation": RESERVATION_CLONE}),
                                  {"base_devices": ["golden-17"]})
        records = ("--assignment-id", "KOS-TEST-001", "--project-root", str(base), "--records-root", "docs/assignments")
        for op, token in (("erase", "erase_or_delete_base_device"), ("test", "operate_non_leased_resource")):
            with self.subTest(op=op):
                self.assertEqual(self.acquire(resource="golden-17")[0], 0)
                code, out = self.op(op, "golden-17", *records)
                self.assertEqual((code, self.tokens(out)), (1, [token]))
                self.assertNotIn("adapter_call", out)
                self.assertEqual(self.adapter.calls, [])
                # Exclusive leases lock the resource: release so the next subTest can acquire golden-17 again.
                self.assertEqual(self.run_tool("release", "--kind", "simulator", "--lease-id", "L1", *owner_args("a"))[0], 0)

    def test_empty_block_is_a_statement_not_an_absence(self):
        """``base_devices: []`` parses to the empty set — the project declares no bases. It still contributes
        nothing to the set (an empty union), so a non-read op without an Assignment is still record_unreadable."""
        base = self.write_profile(self.project(), {"base_devices": []})
        self.assertEqual(self.acquire(resource="clone-1")[0], 0)
        code, out = self.op("boot", "clone-1", "--project-root", str(base))
        self.assertEqual((code, self.tokens(out)), (2, ["record_unreadable"]))
        self.assertEqual(out["base_set_provenance"]["profile_base_devices"], [])
        self.assertEqual(out["base_set_provenance"]["rule"], "unresolved_without_assignment")

    def test_missing_block_falls_back_and_records_nothing_contributed(self):
        """No base_devices key (Profile present or absent) falls back to today's per-call behaviour: provenance
        records profile_base_devices None and the rule that actually decided."""
        for label, payload in (("profile without the key", {}), ("no profile file at all", None)):
            with self.subTest(profile=label):
                base = self.write_profile(self.project(), payload)
                # Exclusive leases lock the resource, not the lease id: release before the next subTest
                # would acquire clone-1 again.
                self.assertEqual(self.acquire(resource="clone-1")[0], 0)
                code, out = self.op("boot", "clone-1", "--project-root", str(base))
                self.assertEqual((code, self.tokens(out)), (2, ["record_unreadable"]))
                self.assertIsNone(out["base_set_provenance"]["profile_base_devices"])
                self.assertEqual(out["base_set_provenance"]["rule"], "unresolved_without_assignment")
                self.assertEqual(self.run_tool("release", "--kind", "simulator", "--lease-id", "L1", *owner_args("a"))[0], 0)

    def test_unreadable_profile_falls_back_when_roots_are_given(self):
        """A Profile file that is not JSON is not a parseable block: with explicit --records-root the resolution
        proceeds per-call (the missing record_envelopes names itself in the message) and the block contributed nothing."""
        base = self.write_profile(self.project(), "{not json")
        self.assertEqual(self.acquire(resource="clone-1")[0], 0)
        code, out = self.op("boot", "clone-1", "--project-root", str(base), "--records-root", "docs/assignments")
        self.assertEqual((code, self.tokens(out)), (2, ["record_unreadable"]))
        self.assertIsNone(out["base_set_provenance"]["profile_base_devices"])

    def test_unparseable_block_refuses_with_its_own_code(self):
        """A block that is present but not a list of valid environment ids is KOS3213 (exit 2), before any other
        decision — even with no Assignment (the B07 refusal does not mask it)."""
        for label, payload in (("not a list", {"base_devices": "golden-17"}),
                               ("entry not a string", {"base_devices": ["golden-17", 17]}),
                               ("entry not a resource id", {"base_devices": ["golden 17"]})):
            with self.subTest(block=label):
                base = self.write_profile(self.project(), payload)
                # Exclusive leases lock the resource, not the lease id: release before the next subTest
                # would acquire clone-1 again.
                self.assertEqual(self.acquire(resource="clone-1")[0], 0)
                code, out = self.op("boot", "clone-1", "--project-root", str(base))
                self.assertEqual((code, self.tokens(out)), (2, ["profile_base_devices_invalid"]))
                self.assertNotIn("base_set_provenance", out)
                self.assertNotIn("adapter_call", out)
                self.assertEqual(self.adapter.calls, [])
                self.assertEqual(self.run_tool("release", "--kind", "simulator", "--lease-id", "L1", *owner_args("a"))[0], 0)

    def test_assignment_union_with_the_profile_block(self):
        """Reservation devices plus Profile devices both protect: the resolved set is the union, the provenance
        names every source, and a destructive op on a Profile-only device is refused through the resolved set."""
        base = self.write_profile(self.project({"kos.environment-reservation": RESERVATION_CLONE}),
                                  {"base_devices": ["golden-17"]})
        records = ("--assignment-id", "KOS-TEST-001", "--project-root", str(base), "--records-root", "docs/assignments")
        self.assertEqual(self.acquire(resource="golden-17")[0], 0)
        code, out = self.op("erase", "golden-17", *records)
        self.assertEqual((code, self.tokens(out)), (1, ["erase_or_delete_base_device"]))
        # The set is reported sorted — the Profile device joins the reservation's, the union only grows stricter.
        self.assertEqual(out["base_set"], ["golden-17", "iPhone-15-base"])
        self.assertEqual(out["base_set_provenance"]["profile_base_devices"], ["golden-17"])
        self.assertEqual(out["base_set_provenance"]["rule"], "assignment_reservation_plus_cli")
        self.assertEqual(self.adapter.calls, [])

    def test_profile_only_device_does_not_mask_the_lease_gate(self):
        """A Profile-named base still needs a lease: without one, the lease diagnostic is reported — not the base
        guard (the lease checks come first for non-destructive non-read ops reached after resolution)."""
        base = self.write_profile(self.project(), {"base_devices": ["golden-17"]})
        code, out = self.run_tool("op", "--kind", "simulator", "--lease-id", "LX", "--resource-id", "golden-17",
                                  "--op", "test", *owner_args("a"), "--project-root", str(base))
        self.assertEqual(code, 1)
        self.assertEqual(self.tokens(out), ["operate_non_leased_resource"])


class B11LeaseDurabilityTests(LeaseCase):
    """B11: path, concurrent claim, corrupt/stale files, and what a crash still does not guarantee."""

    def test_parent_symlink_above_lease_root_is_refused(self):
        """An ancestor of --lease-root that is a symlink is a usage error (64). The link is not followed."""
        real_parent = Path(self._tmp.name) / "real-parent"
        real_parent.mkdir()
        link_parent = Path(self._tmp.name) / "link-parent"
        os.symlink(real_parent, link_parent)
        self.root = link_parent / "leases"
        code, out = self.acquire()
        self.assertEqual((code, out), (64, None))
        self.assertEqual(list(real_parent.rglob("*")), [])

    def test_expired_lease_is_not_treated_as_free(self):
        """A stale (expired, not reclaimed) lease still conflicts. The loser is lease_conflict / KOS3207, exit 1."""
        self.assertEqual(self.acquire(ttl=60)[0], 0)
        self.probes.clock = NOW + timedelta(seconds=120)
        code, out = self.acquire("b", "L2")
        self.assertEqual((code, self.codes(out), self.tokens(out)), (1, ["KOS3207"], ["lease_conflict"]))
        self.assertTrue(self.lease_file("L1").exists())
        self.assertFalse(self.lease_file("L2").exists())

    def test_corrupt_sibling_refuses_acquire_instead_of_looking_free(self):
        """A corrupt file in the kind directory is KOS3204 (exit 2), never skipped as an absent lease."""
        self.root.mkdir()
        kind = self.root / "simulator"
        kind.mkdir()
        (kind / "broken.json").write_text("{not-json", encoding="utf-8")
        code, out = self.acquire("b", "L9", resource="sim-9")
        self.assertEqual((code, self.codes(out), self.tokens(out)), (2, ["KOS3204"], ["lease_file_invalid"]))
        self.assertFalse(self.lease_file("L9").exists())

    def test_claim_and_release_cycle(self):
        """A normal acquire then release exits 0 with no diagnostic and removes the lease file."""
        code, out = self.acquire()
        self.assertEqual((code, self.codes(out)), (0, []))
        self.assertEqual([event["event"] for event in out["events"]], ["acquire"])
        code, out = self.run_tool("release", "--kind", "simulator", "--lease-id", "L1", *owner_args("a"))
        self.assertEqual((code, self.codes(out)), (0, []))
        self.assertEqual([event["event"] for event in out["events"]], ["release"])
        self.assertFalse(self.lease_file().exists())

    def test_crash_before_link_does_not_publish_a_lease(self):
        """Dying after the temp file is fsync'd and before link leaves no lease that scan will treat as held."""
        self.assertEqual(self.acquire()[0], 0)
        lease = self.read_lease()
        self.lease_file().unlink()
        store = kl.Store(self.root, "simulator")
        store._write_new(store._temp(lease["lease_id"]), lease)
        self.assertEqual(store.scan(), [])
        code, out = self.acquire("b", "L2")
        self.assertEqual((code, self.codes(out)), (0, []))

    def test_create_fsyncs_the_kind_directory(self):
        """Success is reported only after a directory fsync. Concurrent readers already see a whole file via link."""
        directory_fsyncs = []
        real = os.fsync

        def spy(fd):
            if stat.S_ISDIR(os.fstat(fd).st_mode):
                directory_fsyncs.append(fd)
            return real(fd)

        with unittest.mock.patch("os.fsync", spy):
            self.assertEqual(self.acquire()[0], 0)
        self.assertGreaterEqual(len(directory_fsyncs), 1)
        self.assertEqual(kw.evaluate_lease_file(self.read_lease()), [])


class B10LeaseTimeGuardTests(LeaseCase):
    """B10: future start times and implausibly distant expiries fail closed with a dedicated diagnostic.

    The clock-skew allowance classifies pre-existing lease files only; it does not weaken the strict
    renew/operation rollback checks. Reclaiming an abnormal lease still requires an absent owner and
    writes the ordinary reclaim record before removing the file.
    """

    def abnormal_lease(self, seconds=301):
        """Write a structurally valid lease whose heartbeat lies beyond now + the default allowance."""
        self.assertEqual(self.acquire(ttl=3600)[0], 0)
        lease = self.read_lease()
        heartbeat = NOW + timedelta(seconds=seconds)
        lease["heartbeat_at"] = kl.iso(heartbeat)
        lease["expires_at"] = kl.iso(heartbeat + timedelta(seconds=lease["ttl_seconds"]))
        path = self.write_lease(lease)
        return lease, path

    def status(self, *extra, probes=None):
        return self.run_tool("status", "--kind", "simulator", *extra, probes=probes)

    def test_future_start_and_distant_expiry_are_reported_and_refused(self):
        """Future heartbeat and a far-future expiry produce KOS3212 / lease_time_abnormal (exit 2),
        while acquire never treats the abnormal resource as free."""
        for seconds in (301, 3600 * 24 * 365):
            with self.subTest(seconds=seconds):
                lease, path = self.abnormal_lease(seconds)
                before = path.read_bytes()
                code, out = self.status()
                self.assertEqual((code, self.codes(out)), (2, ["KOS3212"]), out)
                self.assertEqual(self.tokens(out), ["lease_time_abnormal"])
                self.assertEqual([(item["lease"]["lease_id"], item["time_abnormal"]) for item in out["leases"]], [("L1", True)])
                self.assertEqual(path.read_bytes(), before)
                code, out = self.acquire("b", "L2")
                self.assertEqual((code, self.codes(out)), (2, ["KOS3212"]), out)
                self.assertEqual(path.read_bytes(), before)
                os.unlink(path)

    def test_future_acquired_at_is_independently_abnormal(self):
        """A future acquisition gets the precise acquired_at reason. Schema-valid files also
        have a future heartbeat, since heartbeat_at must not precede acquired_at."""
        self.assertEqual(self.acquire(ttl=60)[0], 0)
        lease = self.read_lease()
        lease["acquired_at"] = kl.iso(NOW + timedelta(seconds=301))
        lease["heartbeat_at"] = lease["acquired_at"]
        lease["expires_at"] = kl.iso(NOW + timedelta(seconds=361))
        self.write_lease(lease)
        self.assertEqual(kw.evaluate_lease_file(lease), [])
        code, out = self.status()
        self.assertEqual((code, self.tokens(out)), (2, ["lease_time_abnormal"]), out)
        self.assertIn("acquired_at", out["tool_result"]["diagnostics"][0]["message"])
        self.assertTrue(out["leases"][0]["time_abnormal"])
        code, out = self.acquire("b", "L2")
        self.assertEqual((code, self.tokens(out)), (2, ["lease_time_abnormal"]), out)

    def test_skew_within_allowance_is_accepted_and_configurable(self):
        """A 300-second heartbeat skew is tolerated by read-only status by default; an explicit
        smaller allowance changes that decision, and a negative allowance is a usage error."""
        self.abnormal_lease(300)
        code, out = self.status()
        self.assertEqual((code, self.tokens(out)), (0, []), out)
        self.assertEqual(out["leases"][0]["time_abnormal"], False)
        code, out = self.status("--clock-skew-seconds", "299")
        self.assertEqual((code, self.tokens(out)), (2, ["lease_time_abnormal"]), out)
        with self.assertRaises(kl.UsageError):
            kl.parse_options(["status", "--kind", "simulator", "--clock-skew-seconds", "-1"])

    def test_abnormal_unexpired_lease_is_reclaimable_only_when_owner_is_absent(self):
        """An abnormal lease need not expire, but a live/unknown owner still blocks reclaim. With the
        owner absent, reclaim writes time_abnormal_owner_absent evidence, removes the lease and frees the resource."""
        self.abnormal_lease(3600)
        code, out = self.run_tool("reclaim", "--kind", "simulator", "--lease-id", "L1", *owner_args("c"))
        self.assertEqual((code, self.codes(out), out["owner_state"]), (1, ["KOS3208"], "present"), out)
        self.assertTrue(self.lease_file().exists())
        gone = FakeProbes(procs={4103: OWNERS["c"]["pid_start_time"]}, liveness_unknown=True)
        code, out = self.run_tool("reclaim", "--kind", "simulator", "--lease-id", "L1", *owner_args("c"), probes=gone)
        self.assertEqual((code, self.codes(out), out["owner_state"]), (2, ["KOS3206"], "unknown"), out)
        self.assertTrue(self.lease_file().exists())
        absent = FakeProbes(procs={4103: OWNERS["c"]["pid_start_time"]})
        code, out = self.run_tool("reclaim", "--kind", "simulator", "--lease-id", "L1", *owner_args("c"), probes=absent)
        self.assertEqual((code, out["owner_state"]), (0, "absent"), out)
        record = out["reclaim_record"]
        self.assertEqual(record["reason"], "time_abnormal_owner_absent")
        self.assertEqual(kw.evaluate_reclaim_record(record), [])
        self.assertEqual(out["events"][0]["detail"]["reason"], "time_abnormal_owner_absent")
        self.assertFalse(self.lease_file().exists())
        self.assertEqual(self.acquire("c", "L2", probes=absent)[0], 0)

    def test_skew_allowance_does_not_relax_clock_rollback(self):
        """The pre-existing strict 30-second rollback refusal remains unchanged by the skew allowance."""
        self.assertEqual(self.acquire(ttl=900)[0], 0)
        before = self.lease_file().read_bytes()
        rolled_back = FakeProbes(now=NOW - timedelta(seconds=30))
        code, out = self.run_tool("renew", "--kind", "simulator", "--lease-id", "L1", "--clock-skew-seconds", "300",
                                  *owner_args("a"), probes=rolled_back)
        self.assertEqual((code, self.tokens(out)), (2, ["lease_file_invalid"]), out)
        self.assertIn("clock rollback", out["tool_result"]["diagnostics"][0]["message"])
        self.assertEqual(self.lease_file().read_bytes(), before)


class B09LeaseInvalidPrefixTests(LeaseCase):
    """B09 / R2F1-05: the three sources of lease_file_invalid (KOS3204, exit 2) are distinguishable by the
    documented message prefixes (contract-registry KOS3204 row, workspace-resources section 6.4). The
    PREFIX_* constants are the complete, tested interface; every emission path is covered."""

    INVALID = kl.PREFIX_INVALID_FILE
    ROLLBACK = kl.PREFIX_CLOCK_ROLLBACK
    INTERNAL = kl.PREFIX_INTERNAL_ERROR

    def message(self, out):
        return out["tool_result"]["diagnostics"][0]["message"]

    def assert_prefix(self, out, prefix):
        self.assertEqual((self.codes(out), self.tokens(out)), (["KOS3204"], ["lease_file_invalid"]), out)
        message = self.message(out)
        self.assertTrue(message.startswith(prefix), f"{message!r} does not start with {prefix!r}")
        return message

    def test_invalid_file_source_carries_the_documented_prefix(self):
        """A structurally broken lease file yields the ``invalid lease file:`` prefix on every command
        that loads it (renew, release, reclaim, accept-transfer, op, status, acquire), the same way the
        other two sources are prefixed."""
        self.assertEqual(self.acquire(ttl=900)[0], 0)
        good = self.read_lease()
        del good["purpose"]
        path = self.write_lease(good)
        before = path.read_bytes()
        for argv in (["renew", "--kind", "simulator", "--lease-id", "L1", *owner_args("a")],
                     ["release", "--kind", "simulator", "--lease-id", "L1", *owner_args("a")],
                     ["reclaim", "--kind", "simulator", "--lease-id", "L1", *owner_args("c")],
                     ["accept-transfer", "--kind", "simulator", "--lease-id", "L1", *owner_args("b")],
                     ["op", "--kind", "simulator", "--lease-id", "L1", "--resource-id", "sim-1", "--op", "boot", *owner_args("a")],
                     ["status", "--kind", "simulator"],
                     ["acquire", "--kind", "simulator", "--lease-id", "L9", "--resource-id", "sim-9", "--purpose", "p", *owner_args("b")]):
            with self.subTest(command=argv[0]):
                code, out = self.run_tool(*argv, probes=FakeProbes(now=NOW + timedelta(seconds=7200)))
                self.assert_prefix(out, self.INVALID)
                self.assertEqual(path.read_bytes(), before)

    def test_invalid_file_prefix_lists_the_schema_reason(self):
        """The prefix is followed by the underlying errors, so diagnosis keeps the detail."""
        path = self.lease_file()
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("not json at all\n", encoding="utf-8")
        code, out = self.run_tool("renew", "--kind", "simulator", "--lease-id", "L1", *owner_args("a"))
        message = self.assert_prefix(out, self.INVALID)
        self.assertIn("not JSON", message)

    def test_clock_rollback_source_carries_the_documented_prefix(self):
        """A clock earlier than a lease timestamp yields the ``clock rollback:`` prefix."""
        self.assertEqual(self.acquire()[0], 0)
        code, out = self.run_tool("renew", "--kind", "simulator", "--lease-id", "L1", *owner_args("a"),
                                  probes=FakeProbes(now=NOW - timedelta(seconds=30)))
        self.assert_prefix(out, self.ROLLBACK)

    def test_internal_error_source_carries_the_documented_prefix(self):
        """An internal exception yields the ``internal error <Type>:`` prefix."""
        self.assertEqual(self.acquire()[0], 0)
        original = kl.Store.replace

        def broken(store, value):
            raise OSError("disk full (injected)")

        kl.Store.replace = broken
        try:
            code, out = self.run_tool("renew", "--kind", "simulator", "--lease-id", "L1", *owner_args("a"),
                                      probes=FakeProbes(now=NOW + timedelta(seconds=60)))
        finally:
            kl.Store.replace = original
        message = self.assert_prefix(out, self.INTERNAL)
        self.assertTrue(message.startswith("internal error OSError:"), message)

    def test_prefix_constants_are_the_documented_set(self):
        """The constants are exactly the prefixes the registry row documents, and the excluded
        prefix ``internal error`` does not swallow a different prefix by accident."""
        self.assertEqual(self.INVALID, "invalid lease file: ")
        self.assertEqual(self.ROLLBACK, "clock rollback: ")
        self.assertEqual(self.INTERNAL, "internal error ")
        # The registry row names all three prefixes verbatim.
        registry = (ROOT / "ops" / "contract-registry.md").read_text(encoding="utf-8")
        row = next(line for line in registry.splitlines() if line.startswith("| KOS3204 |"))
        for prefix in (self.INVALID.strip(), self.ROLLBACK.strip(), "internal error <"):
            self.assertIn(f"`{prefix}", row)

    def test_documented_prefix_set_is_complete_over_all_emission_paths(self):
        """Every lease_file_invalid emission path in kos_lease.py goes through a documented prefix:
        the guard parses the AST and asserts (a) every Lease.add call with the lease_file_invalid
        literal builds its message from a documented PREFIX_* expression, and (b) the invalid-file
        helper (the one emitter for that source, used by existing / acquire / status / op) is the
        only other construction site (B09 completeness)."""
        source = (ROOT / "scripts" / "kos_lease.py").read_text(encoding="utf-8")
        tree = ast.parse(source)
        documented = {"PREFIX_INVALID_FILE", "PREFIX_CLOCK_ROLLBACK", "PREFIX_INTERNAL_ERROR"}
        add_sites = 0
        helper_calls = 0
        for node in ast.walk(tree):
            if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)):
                continue
            if node.func.attr == "add" and len(node.args) >= 3:
                token_node, message_node = node.args[0], node.args[2]
                if not (isinstance(token_node, ast.Constant) and token_node.value == "lease_file_invalid"):
                    continue
                add_sites += 1
                if isinstance(message_node, ast.BinOp) and isinstance(message_node.op, ast.Add) \
                        and isinstance(message_node.left, ast.Name):
                    self.assertIn(message_node.left.id, documented)
                elif isinstance(message_node, ast.BinOp) and isinstance(message_node.op, ast.Add) \
                        and isinstance(message_node.left, ast.Constant):
                    self.assertTrue(message_node.left.value.startswith(self.INTERNAL), message_node.left.value)
                else:
                    self.fail(f"lease_file_invalid message at line {node.lineno} is not built from a documented prefix")
            elif node.func.attr == "invalid_file" and isinstance(node.func.value, ast.Name) \
                    and node.func.value.id == "self":
                helper_calls += 1
        # Direct: the invalid-file helper, the clock-rollback check and the execute() catch.
        self.assertEqual(add_sites, 3, f"expected 3 direct emission sites, found {add_sites}")
        # Via the helper: existing(), the acquire scan, the status scan and op().
        self.assertEqual(helper_calls, 4, f"expected 4 invalid_file call sites, found {helper_calls}")


if __name__ == "__main__":
    unittest.main()
