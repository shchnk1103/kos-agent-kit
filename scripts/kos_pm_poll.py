#!/usr/bin/env python3
"""KOS PM 一次性返报轮询（通用版，KOS-AGENT-KIT-BOARD-LAYER-001）：
汇总最近落盘报告、看板并行状态（带部门列）与磁盘水位，支持 ``--json`` 结构化输出。

项目运行目录通过 ``--work-dir`` 参数、``KOS_STATE_HOME`` 或 ``KOS_WORK_DIR`` 指定，
默认回落到 ``~/.kos-work/Universe-Keyboard``（不硬编码唯一路径）。

``ack <report>`` 子命令（KOS-HOME-MIGRATION kit 侧 G1）：把一份终态报告按实测
SHA-256 幂等写入 ``<看板根>/REPORT_ACK.json``，是键盘仓 ``kos-pm-poll.py ack``
的 kit 侧等价物。两根分工与现场解析一致：

- **看板根**（``kos_board.resolve_work_dir``，KOS_STATE_HOME 归一）放
  ``REPORT_ACK.json`` / ``REPORT_ACK.lock``——即「写入落新现场」；
- **任务根**（``kos_board.resolve_task_root``，KOS_HOME 优先）放报告，
  销账键 ``rel`` 相对任务根（形如 ``<TASK-ID>/reports/<file>.md``，与既有台账同形）。

复刻键盘仓版的行为：首行终态校验（8 个终态词 + 历史尾缀/CJK 前缀容忍，记 ``legacy``）、
销账前 lint 闸门（调用同目录 ``kos_report_lint.py``，工具缺失 fail-closed；
``--no-lint-gate`` / ``--reack`` 豁免并记 ``lint_gate``）、HASH-DRIFT 检测与
``--reack`` 重冻结、fcntl 独占锁 + 原子写、``(rel, sha256)`` 双匹配幂等（ACK-NOOP）。
简化（与键盘仓版的差异，详见 docs/design/kos-state-home-step2-ack.md）：不做
objectives 门禁 / 工作中工牌守卫 / 意见·战绩·教训·reconcile 副作用 / ``--all`` 批量。
"""

import argparse
import errno
import fcntl
import glob
import hashlib
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import kos_board  # noqa: E402

DEFAULT_WORK_DIR = kos_board.DEFAULT_WORK_DIR
LOW_DISK_GIB = 15.0
DEFAULT_REPO = "/Users/doubleshy0n/Dev/Universe Keyboard"

disk_usage = shutil.disk_usage  # 可注入替身，便于测试


def low_disk_warning(available_gib: float) -> bool:
    """可用空间低于 LOW_DISK_GIB（15 GiB）时告警。"""
    return available_gib < LOW_DISK_GIB


def disk_block_from_usage(total: int, used: int, free: int) -> dict:
    total_gib = total / (1024 ** 3)
    free_gib = free / (1024 ** 3)
    return {
        "available_gib": round(free_gib, 2),
        "total_gib": round(total_gib, 2),
        "used_percent": round((used / total) * 100, 1) if total else 0.0,
        "low_disk_warning": low_disk_warning(free_gib),
    }


def find_recent_reports(task_root: str, minutes: int) -> list:
    """任务工作区根下最近 minutes 分钟落盘的报告。

    ``task_root`` 是任务目录根（见 kos_board.resolve_task_root），不是看板根：
    Step 2 只迁运行态，任务目录迁移前仍在旧现场。
    """
    cutoff = time.time() - minutes * 60
    results = []
    for path in glob.glob(os.path.join(task_root, "*", "reports", "*.md")):
        try:
            st = os.stat(path)
        except OSError:
            continue
        if st.st_mtime >= cutoff:
            results.append((st.st_mtime, path))
    results.sort(key=lambda x: x[0], reverse=True)
    return results


def check_report_status(rpt: str, repo) -> tuple:
    """可选：调用 repo 内 scripts/kos/check_report.py 提取终态/SHA/建议；不可用时返回 UNKNOWN。"""
    status_line, sha_line, sug_line = "UNKNOWN", "", ""
    if not repo:
        return status_line, sha_line, sug_line
    check_script = os.path.join(repo, "scripts", "kos", "check_report.py")
    if not os.path.isfile(check_script):
        return status_line, sha_line, sug_line
    proc = subprocess.run(
        [sys.executable, check_script, rpt],
        cwd=repo,
        capture_output=True,
        text=True,
    )
    for line in proc.stdout.splitlines():
        if line.startswith("STATUS:") and status_line == "UNKNOWN":
            status_line = line
        elif line.startswith("REPORT SHA-256:") and not sha_line:
            sha_line = line
        elif line.startswith("SUGGESTIONS:") and not sug_line:
            sug_line = line
    return status_line, sha_line, sug_line


def poll_json(work_dir: str, minutes: int = 20, target: int = 4, repo=None,
              task_root: str = None) -> str:
    task_root = task_root or work_dir
    reports = find_recent_reports(task_root, minutes)
    recent = []
    for mtime, rpt in reports:
        status_line, sha_line, sug_line = check_report_status(rpt, repo)
        recent.append({
            "path": os.path.relpath(rpt, task_root),
            "modified_at": time.strftime("%Y-%m-%dT%H:%M:%S%z", time.localtime(mtime)),
            "status": status_line.replace("STATUS: ", "", 1) if status_line != "UNKNOWN" else status_line,
            "sha256": sha_line.replace("REPORT SHA-256: ", "", 1),
            "suggestions": sug_line.replace("SUGGESTIONS: ", "", 1),
        })

    roles_dir = kos_board.roles_dir_for(work_dir)
    rows = kos_board.board_load(roles_dir)
    roster = kos_board.load_roster(work_dir)
    records = kos_board.member_records(work_dir, rows, roster, task_root)
    active = []
    for i, m in enumerate([r for r in records if r["status"] == "工作中"], 1):
        entry = dict(m)
        entry["line"] = i
        active.append(entry)
    idle_count = sum(1 for r in records if r["status"] == "空闲")

    total, used, free = disk_usage(os.path.expanduser(task_root))
    return json.dumps({
        "work_dir": work_dir,
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "recent_reports": recent,
        "active_lines": active,
        "idle_count": idle_count,
        "disk": disk_block_from_usage(total, used, free),
    }, ensure_ascii=False, indent=2)


# --------------------------------------------------------------------- ack
#
# 以下 ack 相关逻辑是键盘仓 scripts/kos/kos-pm-poll.py ack 行为面的最小复刻。
# 词表/前缀与键盘仓 scripts/kos/kos_terminal_status.py 同值（这里内联一份，
# 因为 kit 侧尚无该模块；如需统一词表，应把词表提到 kit 再让两边共用）。
TERMINAL_STATUSES = (
    "CHANGES_REQUESTED", "WAITING_CI", "DONE", "PASS",
    "FAIL", "STOPPED", "BLOCKED", "PARTIAL",
)
LEGACY_TERMINAL_PREFIXES = (
    "DONE", "STOPPED", "PASS", "FAIL", "CHANGES_REQUESTED",
)
CJK_TERMINAL_PREFIXES = ("终态", "终態", "状态", "狀態")

# 销账前 lint 闸门：与脚本同目录发布的权威 lint 工具（不依赖 --repo）。
REPORT_LINT_TOOL = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "kos_report_lint.py")
LINT_GATE_PASSED = "passed"
LINT_GATE_SKIPPED_BYPASS = "skipped:no-lint-gate"
LINT_GATE_SKIPPED_REACK = "skipped:reack"


def _is_status_separator(ch: str) -> bool:
    """状态词后的分隔符判定：字母数字与下划线不算分隔符。

    因此 `DONEISH` 不会被当成 DONE，而 `DONE — 说明` 会（legacy 尾缀容忍）。
    """
    return not (ch.isalnum() or ch == "_")


def classify_terminal_first_line(first: str) -> tuple:
    """报告首行终态分类，返回 (状态词 or None, legacy 标记)。

    - 裸终态首行（恰为 TERMINAL_STATUSES 之一）→ (token, False)
    - 历史尾缀首行（DONE/STOPPED/PASS/FAIL/CHANGES_REQUESTED + 分隔符 + 说明）
      → (token, True)
    - 受限 CJK 协议前缀（终态/终態/状态/狀態 + 分隔符 + 终态词）→ (token, True)
    - 其余（IN-PROGRESS / 空行 / 未知）→ (None, False)
    """
    if not first:
        return None, False
    first = first.strip()
    if first in TERMINAL_STATUSES:
        return first, False
    for prefix in CJK_TERMINAL_PREFIXES:
        if not first.startswith(prefix):
            continue
        after = first[len(prefix):]
        if not after or not _is_status_separator(after[0]):
            continue
        rest = after.lstrip()
        if not rest:
            continue
        for token in TERMINAL_STATUSES:
            if rest.startswith(token):
                tail = rest[len(token):]
                if not tail or _is_status_separator(tail[0]):
                    return token, True
        return None, False
    for token in LEGACY_TERMINAL_PREFIXES:
        if first.startswith(token):
            rest = first[len(token):]
            if rest and _is_status_separator(rest[0]):
                return token, True
            break
    return None, False


def non_terminal_hint(first: str) -> str:
    """首行不是终态时给出可操作提示（只推荐分类器真正接受的写法）。"""
    stripped = (first or "").strip()
    if not stripped:
        return ("报告首行为空：首行必须是裸状态词之一（"
                + "/".join(TERMINAL_STATUSES) + "），例如 `DONE`。")
    for token in TERMINAL_STATUSES:
        if token in stripped:
            if token in LEGACY_TERMINAL_PREFIXES:
                return (f"首行含状态词 `{token}` 但未被识别为终态：请写成行首裸状态词 "
                        f"`{token}`（可容忍 `{token} — 说明`），去掉其他前缀。")
            return (f"首行含状态词 `{token}` 但未被识别为终态：请写成行首裸状态词 `{token}`。")
    return ("首行不是终态状态词：必须以裸状态词开头（"
            + "/".join(TERMINAL_STATUSES) + "），例如 `DONE`。")


def report_status_with_legacy(path: str) -> tuple:
    """读报告首行并返回 (状态词, legacy)；读失败 → (None, False)。"""
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            first = fh.readline()
    except OSError:
        return None, False
    return classify_terminal_first_line(first)


def sha256_of(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _ack_paths(work_dir: str) -> tuple:
    """销账台账与其锁文件都落在**看板根**（新现场）。"""
    return (os.path.join(work_dir, "REPORT_ACK.json"),
            os.path.join(work_dir, "REPORT_ACK.lock"))


def load_ack_book(ack_file: str) -> dict:
    try:
        with open(ack_file, encoding="utf-8") as fh:
            data = json.load(fh)
        if isinstance(data, dict) and isinstance(data.get("acked"), dict):
            return data
    except (OSError, json.JSONDecodeError):
        pass
    return {"acked": {}}


def save_ack_book(ack_file: str, book: dict) -> None:
    tmp = ack_file + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        fh.write(json.dumps(book, indent=2, ensure_ascii=False) + "\n")
    os.replace(tmp, ack_file)


def _ack_record(digest: str, legacy: bool, lint_gate: str = None) -> dict:
    """与键盘仓版同形的销账记录：sha256 + acked_at，可选 legacy / lint_gate。"""
    record = {
        "sha256": digest,
        "acked_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
    }
    if legacy:
        record["legacy"] = True
    if lint_gate is not None:
        record["lint_gate"] = lint_gate
    return record


def _lint_gate_report(report_path: str) -> int:
    """销账前跑同目录 kos_report_lint.py：0 通过；1 拦截（失败或工具缺失）。

    工具缺失 fail-closed（与键盘仓版一致）——半个部署不该让门禁隐形失效；
    唯一出口是显式 --no-lint-gate，且会在记录里留痕 lint_gate。
    """
    if not os.path.isfile(REPORT_LINT_TOOL):
        print(f"ERROR: report lint tool missing — cannot verify report lint "
              f"({REPORT_LINT_TOOL}); deploy the lint tool, or re-run with "
              f"--no-lint-gate (PM only; the skip is recorded)", file=sys.stderr)
        return 1
    env = dict(os.environ)
    env["KOS_NO_RELEASE"] = "1"  # 防御性：销账路径绝不该触发任何 release 动作
    proc = subprocess.run(
        [sys.executable, REPORT_LINT_TOOL, report_path],
        cwd=os.path.dirname(REPORT_LINT_TOOL),
        capture_output=True, text=True, env=env)
    if proc.returncode == 0:
        return 0
    for ln in (proc.stdout + proc.stderr).splitlines():
        if ln.strip():
            print(f"LINT-GATE: {ln}", file=sys.stderr)
    print("ERROR: report fails lint — fix before ack; use --no-lint-gate "
          "to bypass (PM only)", file=sys.stderr)
    return 1


def cmd_ack(report_arg, work_dir: str, task_root: str,
            reack: bool = False, no_lint_gate: bool = False) -> int:
    """销账一份终态报告：校验 → lint 闸门 → 锁内查漂移 → 幂等写入 REPORT_ACK.json。

    `work_dir` 是看板根（台账写入处）；`task_root` 是任务根（报告所在处）。
    报告必须位于 task_root 内，销账键 rel 相对 task_root。
    """
    if report_arg is None:
        print("ERROR: ack 需要 <report路径>", file=sys.stderr)
        return 2
    report_path = os.path.abspath(os.path.expanduser(report_arg))
    if not os.path.isfile(report_path):
        print(f"ERROR: report not found: {report_path}", file=sys.stderr)
        return 1
    try:
        rel = os.path.relpath(report_path, os.path.abspath(os.path.expanduser(task_root)))
    except ValueError:
        rel = None
    if rel is None or rel == os.pardir or rel.startswith(os.pardir + os.sep):
        print(f"ERROR: report outside managed task root {task_root}: "
              f"{report_path}", file=sys.stderr)
        return 1
    status, legacy = report_status_with_legacy(report_path)
    if status is None:
        try:
            with open(report_path, encoding="utf-8", errors="replace") as fh:
                first_line = fh.readline().strip()
        except OSError:
            first_line = ""
        print(f"ERROR: not a terminal-state report (first line must be one of "
              f"{', '.join(TERMINAL_STATUSES)}, or a legacy-suffixed "
              f"{', '.join(LEGACY_TERMINAL_PREFIXES)} line): {report_path}",
              file=sys.stderr)
        print(f"HINT: {non_terminal_hint(first_line)}", file=sys.stderr)
        return 1

    # 终态通过后、冻结前跑 lint 闸门（--reack / --no-lint-gate 豁免并留痕）。
    if reack:
        lint_gate = LINT_GATE_SKIPPED_REACK
    elif no_lint_gate:
        lint_gate = LINT_GATE_SKIPPED_BYPASS
        print(f"WARN: --no-lint-gate 生效：本次销账未做 lint，"
              f"冻结记录标记 lint_gate={lint_gate}", file=sys.stderr)
    else:
        if _lint_gate_report(report_path) != 0:
            return 1
        lint_gate = LINT_GATE_PASSED

    digest = sha256_of(report_path)
    ack_file, lock_file = _ack_paths(work_dir)
    os.makedirs(os.path.dirname(lock_file), exist_ok=True)
    with open(lock_file, "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        book = load_ack_book(ack_file)
        existing = book["acked"].get(rel)
        if isinstance(existing, dict) and existing.get("sha256") == digest:
            ack_line = f"ACK-NOOP {rel} sha256={digest} (already acked, unchanged)"
        else:
            # 已有销账记录但磁盘哈希不匹配 ⇒ 冻结哈希漂移。
            # 绝不静默重冻结：仅显式 --reack 才用新哈希覆写。
            refreeze = isinstance(existing, dict) and isinstance(existing.get("sha256"), str)
            suffix = " legacy" if legacy else ""
            if refreeze and not reack:
                print(f"ERROR: HASH-DRIFT {rel} ack={existing['sha256']} disk={digest} "
                      f"（报告在 ack 后被修改；绝不静默重冻结，PM 授权修正后"
                      f"用 ack <report> --reack 重冻结）", file=sys.stderr)
                return 1
            book["acked"][rel] = _ack_record(digest, legacy, lint_gate)
            save_ack_book(ack_file, book)
            if refreeze:
                ack_line = (f"REACKED {rel} status={status} sha256={digest} "
                            f"(was {existing['sha256']}){suffix}")
            else:
                ack_line = f"ACKED {rel} status={status} sha256={digest}{suffix}"
    print(ack_line)
    return 0


# ------------------------------------------------------------------ drift
#
# Opt-in read-only drift classification for a REPORT_ACK.json snapshot.
# This path never resolves live state roots, never writes a ledger/lock/temp
# file, and never calls ACK or notification code.  Both the snapshot and the
# report root must be given explicitly on the command line.

DRIFT_SCHEMA = "kos.pm_poll.drift.v1"
DRIFT_EXIT_CODES = {"clean": 0, "drift": 1, "incomplete": 2, "invalid": 3}
_DRIFT_SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
_DRIFT_RECORD_KEYS = frozenset(("sha256", "acked_at", "legacy", "lint_gate"))


class _DriftFailure(Exception):
    """Internal failure carrying only a stable reason code (no paths/bodies)."""

    def __init__(self, reason: str):
        super().__init__(reason)
        self.reason = reason


class _DuplicateJsonKey(Exception):
    pass


def _drift_explicit_path(value, prefix: str) -> str:
    """Validate an explicitly supplied path without consulting any live root."""
    if not isinstance(value, str) or not value or "\x00" in value:
        raise _DriftFailure(prefix + "_path_invalid")
    if not os.path.isabs(value):
        raise _DriftFailure(prefix + "_path_not_absolute")
    if os.path.normpath(value) != value:
        raise _DriftFailure(prefix + "_path_not_normalized")
    return value


def _drift_real_path_is_trusted(path: str) -> bool:
    """True if path has no symlink components (standard OS temp aliases ok)."""
    resolved = os.path.realpath(path)
    if resolved == path:
        return True
    # macOS exposes /var, /tmp and /etc as standard system aliases of /private.
    for alias in ("/var/", "/tmp/", "/etc/"):
        if path.startswith(alias) and resolved == "/private" + path:
            return True
    return False


def _drift_validate_snapshot_path(snapshot_path):
    path = _drift_explicit_path(snapshot_path, "snapshot")
    try:
        st = os.lstat(path)
    except FileNotFoundError:
        raise _DriftFailure("snapshot_missing")
    except PermissionError:
        raise _DriftFailure("snapshot_permission_denied")
    except OSError:
        raise _DriftFailure("snapshot_io_error")
    if stat.S_ISLNK(st.st_mode):
        raise _DriftFailure("snapshot_symlink")
    if not stat.S_ISREG(st.st_mode):
        raise _DriftFailure("snapshot_not_regular")
    if st.st_nlink != 1:
        raise _DriftFailure("snapshot_unsafe_alias")
    if not _drift_real_path_is_trusted(path):
        raise _DriftFailure("snapshot_untrusted_root")
    return path, st


def _drift_validate_report_root(report_root):
    path = _drift_explicit_path(report_root, "report_root")
    try:
        st = os.lstat(path)
    except FileNotFoundError:
        raise _DriftFailure("report_root_missing")
    except PermissionError:
        raise _DriftFailure("report_root_permission_denied")
    except OSError:
        raise _DriftFailure("report_root_io_error")
    if stat.S_ISLNK(st.st_mode):
        raise _DriftFailure("report_root_symlink")
    if not stat.S_ISDIR(st.st_mode):
        raise _DriftFailure("report_root_not_directory")
    if not _drift_real_path_is_trusted(path):
        raise _DriftFailure("report_root_untrusted")
    return path, st


def _drift_read_regular_bytes(path: str, initial_stat) -> bytes:
    """Read one regular file without following links, checking for races."""
    flags = os.O_RDONLY
    if hasattr(os, "O_NOFOLLOW"):
        flags |= os.O_NOFOLLOW
    if hasattr(os, "O_CLOEXEC"):
        flags |= os.O_CLOEXEC
    try:
        fd = os.open(path, flags)
    except FileNotFoundError:
        raise _DriftFailure("race_detected")
    except PermissionError:
        raise _DriftFailure("permission_denied")
    except OSError as exc:
        if exc.errno == errno.ELOOP:
            raise _DriftFailure("symlink_target")
        if exc.errno in (errno.EACCES, errno.EPERM):
            raise _DriftFailure("permission_denied")
        raise _DriftFailure("io_error")
    try:
        try:
            opened = os.fstat(fd)
        except OSError:
            raise _DriftFailure("io_error")
        if not stat.S_ISREG(opened.st_mode):
            raise _DriftFailure("nonregular_target")
        if (opened.st_dev, opened.st_ino) != (initial_stat.st_dev, initial_stat.st_ino):
            raise _DriftFailure("race_detected")
        if opened.st_nlink != 1:
            raise _DriftFailure("unsafe_alias")
        if opened.st_size != initial_stat.st_size:
            raise _DriftFailure("race_detected")
        chunks = []
        total = 0
        while True:
            try:
                chunk = os.read(fd, 1 << 20)
            except OSError as exc:
                if exc.errno in (errno.EACCES, errno.EPERM):
                    raise _DriftFailure("permission_denied")
                raise _DriftFailure("io_error")
            if not chunk:
                break
            chunks.append(chunk)
            total += len(chunk)
        try:
            final = os.fstat(fd)
        except OSError:
            raise _DriftFailure("io_error")
        if total != opened.st_size:
            raise _DriftFailure("partial_read")
        if ((final.st_dev, final.st_ino, final.st_size)
                != (opened.st_dev, opened.st_ino, opened.st_size)):
            raise _DriftFailure("race_detected")
        try:
            after = os.lstat(path)
        except OSError:
            raise _DriftFailure("race_detected")
        if ((after.st_dev, after.st_ino, after.st_size)
                != (opened.st_dev, opened.st_ino, opened.st_size)):
            raise _DriftFailure("race_detected")
        return b"".join(chunks)
    finally:
        try:
            os.close(fd)
        except OSError:
            pass


def _drift_valid_report_rel(rel) -> bool:
    """Accept only a normalized, relative POSIX report path under the root."""
    if not isinstance(rel, str) or not rel or "\x00" in rel or "\\" in rel:
        return False
    if any(ord(ch) < 32 or ord(ch) == 127 for ch in rel):
        return False
    if rel.startswith("/") or rel.endswith("/") or "//" in rel:
        return False
    parts = rel.split("/")
    if any(part in ("", ".", "..") for part in parts):
        return False
    return True


def _drift_load_snapshot(snapshot_path):
    path, st = _drift_validate_snapshot_path(snapshot_path)
    try:
        raw = _drift_read_regular_bytes(path, st)
    except _DriftFailure as exc:
        raise _DriftFailure("snapshot_" + exc.reason)
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        raise _DriftFailure("snapshot_invalid_encoding")

    def object_pairs(pairs):
        obj = {}
        for key, value in pairs:
            if key in obj:
                raise _DuplicateJsonKey()
            obj[key] = value
        return obj

    def reject_constant(_value):
        raise ValueError("non-finite JSON constant")

    try:
        book = json.loads(
            text, object_pairs_hook=object_pairs, parse_constant=reject_constant)
    except _DuplicateJsonKey:
        raise _DriftFailure("snapshot_duplicate_key")
    except (json.JSONDecodeError, ValueError, RecursionError):
        raise _DriftFailure("snapshot_invalid_json")
    if not isinstance(book, dict) or set(book.keys()) != {"acked"}:
        raise _DriftFailure("snapshot_invalid_schema")
    acked = book.get("acked")
    if not isinstance(acked, dict):
        raise _DriftFailure("snapshot_invalid_schema")
    entries = []
    for rel, record in acked.items():
        if not _drift_valid_report_rel(rel):
            raise _DriftFailure("snapshot_unsafe_path")
        if not isinstance(record, dict):
            raise _DriftFailure("snapshot_invalid_record")
        if set(record.keys()) - _DRIFT_RECORD_KEYS:
            raise _DriftFailure("snapshot_invalid_record")
        digest = record.get("sha256")
        if not isinstance(digest, str) or not _DRIFT_SHA256_RE.match(digest):
            raise _DriftFailure("snapshot_malformed_digest")
        if "acked_at" in record and not isinstance(record["acked_at"], str):
            raise _DriftFailure("snapshot_invalid_record")
        if "legacy" in record and not isinstance(record["legacy"], bool):
            raise _DriftFailure("snapshot_invalid_record")
        if "lint_gate" in record and not isinstance(record["lint_gate"], str):
            raise _DriftFailure("snapshot_invalid_record")
        entries.append((rel, digest))
    entries.sort(key=lambda item: item[0])
    return entries


def _drift_classify_target(root: str, rel: str, expected_sha256: str) -> dict:
    parts = rel.split("/")
    current = root
    for index, part in enumerate(parts):
        current = os.path.join(current, part)
        try:
            st = os.lstat(current)
        except FileNotFoundError:
            reason = "absent_leaf" if index == len(parts) - 1 else "absent_parent"
            return {"path": rel, "class": "missing", "reason": reason}
        except PermissionError:
            return {"path": rel, "class": "unreadable", "reason": "permission_denied"}
        except OSError as exc:
            if exc.errno in (errno.EACCES, errno.EPERM):
                return {"path": rel, "class": "unreadable", "reason": "permission_denied"}
            return {"path": rel, "class": "unreadable", "reason": "io_error"}
        if stat.S_ISLNK(st.st_mode):
            reason = "symlink_target" if index == len(parts) - 1 else "symlink_component"
            return {"path": rel, "class": "invalid", "reason": reason}
        if index < len(parts) - 1:
            if not stat.S_ISDIR(st.st_mode):
                return {"path": rel, "class": "invalid",
                        "reason": "non_directory_component"}
            continue
        if not stat.S_ISREG(st.st_mode):
            return {"path": rel, "class": "invalid", "reason": "nonregular_target"}
        if st.st_nlink != 1:
            return {"path": rel, "class": "invalid", "reason": "unsafe_alias"}
        try:
            data = _drift_read_regular_bytes(current, st)
        except _DriftFailure as exc:
            if exc.reason in ("nonregular_target", "unsafe_alias", "symlink_target"):
                return {"path": rel, "class": "invalid", "reason": exc.reason}
            return {"path": rel, "class": "unreadable", "reason": exc.reason}
        digest = hashlib.sha256(data).hexdigest()
        if digest == expected_sha256:
            return {"path": rel, "class": "unchanged", "reason": "digest_match"}
        return {"path": rel, "class": "changed", "reason": "digest_mismatch"}
    # The loop always returns on the final component; keep a defensive fallback.
    return {"path": rel, "class": "invalid", "reason": "unexpected_path"}


def _drift_payload(status: str, entries=None, error_codes=None,
                   snapshot_valid: bool = True):
    entries = entries or []
    counts = {"total": len(entries), "unchanged": 0, "changed": 0,
              "missing": 0, "unreadable": 0, "invalid": 0}
    for entry in entries:
        name = entry.get("class")
        if name in counts:
            counts[name] += 1
    return {
        "schema": DRIFT_SCHEMA,
        "status": status,
        "exit_code": DRIFT_EXIT_CODES[status],
        "snapshot": {"valid": snapshot_valid},
        "counts": counts,
        "entries": entries,
        "errors": [{"code": code} for code in (error_codes or [])],
    }


def cmd_drift(snapshot_path: str, report_root: str) -> int:
    """Read-only drift classification; prints one JSON object and returns code."""
    try:
        snapshot_entries = _drift_load_snapshot(snapshot_path)
    except _DriftFailure as exc:
        payload = _drift_payload("invalid", [], [exc.reason],
                                 snapshot_valid=False)
        print(json.dumps(payload, ensure_ascii=False, sort_keys=True, indent=2))
        return DRIFT_EXIT_CODES["invalid"]
    try:
        root, _root_stat = _drift_validate_report_root(report_root)
    except _DriftFailure as exc:
        payload = _drift_payload("invalid", [], [exc.reason])
        print(json.dumps(payload, ensure_ascii=False, sort_keys=True, indent=2))
        return DRIFT_EXIT_CODES["invalid"]
    entries = [_drift_classify_target(root, rel, digest)
               for rel, digest in snapshot_entries]
    counts = {"unchanged": 0, "changed": 0, "missing": 0,
              "unreadable": 0, "invalid": 0}
    for entry in entries:
        name = entry.get("class")
        if name in counts:
            counts[name] += 1
    if counts["invalid"]:
        status = "invalid"
    elif counts["unreadable"]:
        status = "incomplete"
    elif counts["changed"] or counts["missing"]:
        status = "drift"
    else:
        status = "clean"
    payload = _drift_payload(status, entries, [])
    print(json.dumps(payload, ensure_ascii=False, sort_keys=True, indent=2))
    return DRIFT_EXIT_CODES[status]


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="KOS PM one-shot return poll（通用版）")
    parser.add_argument("--minutes", type=int, default=20, help="报告回看窗口分钟数（默认 20）")
    parser.add_argument("--target", type=int, default=4, help="目标并行线位数（默认 4）")
    parser.add_argument("--repo", default=DEFAULT_REPO, help="包含 scripts/kos/check_report.py 的仓库（可选）")
    parser.add_argument("--json", action="store_true", help="输出结构化 JSON（供 KOSBar 等消费）")
    kos_board._add_work_dir(parser)
    sub = parser.add_subparsers(dest="cmd")
    ack_p = sub.add_parser(
        "ack", help="销账：把一份终态报告按实测 SHA-256 幂等写入 <看板根>/REPORT_ACK.json")
    ack_p.add_argument("report", nargs="?", default=None,
                       help="报告路径（必须位于任务根内，如 <任务根>/<TASK-ID>/reports/x.md）")
    ack_p.add_argument("--reack", action="store_true",
                       help="显式重冻结：仅当报告在 ack 后被修改（HASH-DRIFT）且已获授权时使用，"
                            "用新哈希覆写销账记录；无此旗标遇漂移即拒绝")
    ack_p.add_argument("--no-lint-gate", dest="no_lint_gate", action="store_true",
                       help="跳过销账前的报告 lint 闸门（例外时使用；留痕 lint_gate=skipped:no-lint-gate）")
    # --work-dir 放在子命令后也要能解析；SUPPRESS 防止子解析器默认值覆盖
    # 顶层已经解析到的 --work-dir（argparse 子解析器会把默认值写回命名空间）。
    ack_p.add_argument("--work-dir", default=argparse.SUPPRESS,
                       help="同顶层 --work-dir（显式给时任务根与看板根都跟随它）")
    drift_p = sub.add_parser(
        "drift", help="只读漂移分类：按显式 ACK 快照核对显式报告根，绝不写台账")
    drift_p.add_argument("--snapshot", required=True,
                         help="显式 REPORT_ACK.json 快照路径（类型: 绝对、无符号链接）")
    drift_p.add_argument("--report-root", required=True,
                         help="显式、受限的报告根目录（类型: 绝对、无符号链接）")
    args = parser.parse_args(argv if argv is not None else sys.argv[1:])

    if getattr(args, "cmd", None) == "drift":
        return cmd_drift(args.snapshot, args.report_root)

    work_dir = kos_board.resolve_work_dir(args)
    task_root = kos_board.resolve_task_root(work_dir, args)

    if getattr(args, "cmd", None) == "ack":
        return cmd_ack(args.report, work_dir, task_root,
                       reack=args.reack, no_lint_gate=args.no_lint_gate)

    if args.json:
        print(poll_json(work_dir, minutes=args.minutes, target=args.target,
                        repo=args.repo, task_root=task_root))
        return 0

    reports = find_recent_reports(task_root, args.minutes)
    print(f"=== 最近 {args.minutes} 分钟落盘报告 ({len(reports)} 份) ===")
    for mtime, rpt in reports:
        ts = time.strftime("%H:%M:%S", time.localtime(mtime))
        rel = os.path.relpath(rpt, task_root)
        status_line, sha_line, sug_line = check_report_status(rpt, args.repo)
        print(f"- [{ts}] {rel} | {status_line} | {sha_line} | {sug_line}")

    print()
    print(kos_board.cmd_lines_output(work_dir, target=args.target,
                                     no_reports=False, task_root=task_root))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
