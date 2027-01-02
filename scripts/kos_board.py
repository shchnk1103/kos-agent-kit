#!/usr/bin/env python3
"""KOS 岗位牌子（通用版，KOS-AGENT-KIT-BOARD-LAYER-001）：读取/维护 <work-dir>/KOS-ROLES-001/BOARD.md。

项目运行目录通过 ``--work-dir`` 参数或环境变量 ``KOS_WORK_DIR`` 指定，
默认回落到 ``~/.kos-work/Universe-Keyboard``（不硬编码唯一路径）。

用法：
  kos_board.py set <名字> busy|idle <TASK-ID> [状态] [--keep-done] [--work-dir DIR]
  kos_board.py show [--json] [--work-dir DIR]         （PM 派发前看；标出疑似忘记交卸的牌子）
  kos_board.py lines [--target N] [--json] [--no-reports] [--work-dir DIR]
      输出「当前 N 线并行状态」Markdown 块（5 列：线 | 部门 | 成员 | 任务 | 挂牌时间）。
  kos_board.py pick --role <定位> [--exclude <a,b>] [--all] [--reserve TASK] [--ttl S] [--work-dir DIR]
      按职责定位（ROSTER.md）+ 空闲 + 最久未工作自动推荐人选（默认排除 PM Jack）。

部门归属解析自 <work-dir>/KOS-ROLES-001/(roles/)ROSTER.md：部门池表优先，
人员表「角色」列兜底；部门池名单条目中的括号注记（如「Nick（设计）」）会被剥除。
"""
import argparse
import fcntl
import glob
import json
import os
import re
import sys
import time
import uuid
from contextlib import contextmanager

from pathlib import Path

import kos_state_home


def _maybe_emit_authority(event, *, task, seat, claim_id, work_dir, task_dir=None, session_id=None):
    """Append claim/release record to out-of-workspace authority when configured.

    Strictly opt-in via ``KOS_AUTHORITY_DIR`` so unrelated board invocations and
    legacy runs never touch ``~/.kos-authority``.
    """
    if not os.environ.get("KOS_AUTHORITY_DIR"):
        return
    try:
        sdir = str(Path(__file__).resolve().parent)
        if sdir not in sys.path:
            sys.path.insert(0, sdir)
        import kos_authority
    except ImportError:
        return
    ws = Path(task_dir or os.environ.get("KOS_TASK_DIR") or work_dir)
    kos_authority.append_record(
        kos_authority.resolve_authority_dir(),
        event,
        task_id=str(task),
        revision=0,
        active_step="board_claim" if event == "claim" else "board_release",
        seat=str(seat),
        claim_id=str(claim_id),
        session_id=session_id or os.environ.get("KOS_SESSION_ID") or str(claim_id),
        workspace_root=ws,
        task_terminal=False,
    )

# 解析顺序（KOS-HOME-MIGRATION-001 Step 1，权威出处见 scripts/kos_state_home.py）：
# --work-dir 参数 > KOS_STATE_HOME > KOS_WORK_DIR > 旧默认 ~/.kos-work/Universe-Keyboard。
DEFAULT_WORK_DIR = kos_state_home.LEGACY_STATE_HOME
TERMINAL_STATUSES = ("DONE", "PASS", "FAIL", "STOPPED", "PARTIAL", "BLOCKED", "CHANGES_REQUESTED")
ROLES_SUBDIR = "KOS-ROLES-001"

ROLE_ALIASES = {
    "code": "Executor（代码）",
    "impl": "Executor（代码）",
    "executor（代码）": "Executor（代码）",
    "doc": "Executor（记录/文档）",
    "docs": "Executor（记录/文档）",
    "executor（文档）": "Executor（记录/文档）",
    "merge": "Executor（记录/文档）",
    "release": "Executor（记录/文档）",
    "publish": "Executor（记录/文档）",
    "preflight": "Preflight",
    "precheck": "Preflight",
    "quality": "Quality",
    "architect": "Architect",
    "design": "Architect",
    "arch-review": "独立 Architecture 审查",
}


# ---------------------------------------------------------------- work dir

def resolve_work_dir(args):
    """--work-dir 参数 > KOS_STATE_HOME > KOS_WORK_DIR > 默认旧路径（见 kos_state_home.py）。

    KOS_STATE_HOME 指向不存在的目录时 fail-closed（明确报错，不静默创建或回落）。
    """
    return kos_state_home.resolve(
        explicit=getattr(args, "work_dir", None), verify_env_dir=True)


def resolve_task_root(state_root, args=None):
    """任务工作区根（``<根>/<TASK>/reports`` 所在处）。

    - 调用者显式给了 ``--work-dir``：就按他点名的目录找报告（测试与单次排查
      都靠这个，保持既有行为）；
    - 否则走 :func:`kos_state_home.task_workspace`：迁移进行中（设了
      ``KOS_STATE_HOME``/``KOS_WORK_DIR``）任务目录仍在旧现场，报告扫描不能
      跟着看板跑到新现场去。
    """
    explicit = getattr(args, "work_dir", None) if args is not None else None
    if explicit:
        return os.path.expanduser(explicit)
    return kos_state_home.task_workspace(state_root)


def roles_dir_for(work_dir):
    return os.path.join(work_dir, ROLES_SUBDIR)


# ---------------------------------------------------------------- board I/O

@contextmanager
def board_lock(roles_dir, exclusive=False):
    """Lock the board inode for the entire read/modify/write transaction.
    读命令不得创建缺失的 BOARD.md：共享锁仅对已存在的看板生效。"""
    p = board_path(roles_dir)
    if not exclusive and not os.path.exists(p):
        yield
        return
    with open(p, 'a+' if exclusive else 'r', encoding='utf-8') as board:
        fcntl.flock(board, fcntl.LOCK_EX if exclusive else fcntl.LOCK_SH)
        try:
            yield
        finally:
            fcntl.flock(board, fcntl.LOCK_UN)


def board_path(roles_dir):
    return os.path.join(roles_dir, "BOARD.md")


def board_load(roles_dir):
    p = board_path(roles_dir)
    rows = {}
    if os.path.exists(p):
        for l in open(p, encoding="utf-8"):
            c = [x.strip() for x in l.strip().strip("|").split("|")]
            if len(c) >= 5 and c[0] not in ("名字", "---", "") and not c[0].startswith("-"):
                rows[c[0]] = c
    return rows


def board_save(roles_dir, rows):
    out = ["# 岗位牌子（领取角色时自动挂“工作中”，收尾运行 kos-role-release.sh 改回“空闲”）",
           "| 名字 | 牌子 | 任务 | 更新时间 | 备注 |", "|---|---|---|---|---|"]
    for n in sorted(rows):
        out.append("| " + " | ".join(rows[n][:5]) + " |")
    open(board_path(roles_dir), "w", encoding="utf-8").write("\n".join(out) + "\n")


# ---------------------------------------------------------------- roster / departments

_NAME_TOKEN_RE = re.compile(r"([A-Za-z]+)")


class Roster:
    """ROSTER.md 解析结果：人员表 + 部门池。"""

    def __init__(self, names, roles, departments, pools):
        self.names = names                  # [name, ...]（保持表格行序）
        self.roles = roles                  # {name: role}
        self.departments = departments      # [(name, department), ...]（保持行序）
        self.pools = pools                  # {pool_name: [member, ...]}


def roster_path_for(work_dir):
    roles = roles_dir_for(work_dir)
    for rel in ("roles/ROSTER.md", "ROSTER.md"):
        p = os.path.join(roles, rel)
        if os.path.exists(p):
            return p
    return os.path.join(roles, "roles/ROSTER.md")


def load_roster(work_dir):
    path = roster_path_for(work_dir)
    names, roles = [], {}
    pools = {}
    pool_section = False
    if os.path.exists(path):
        for line in open(path, encoding="utf-8"):
            stripped = line.strip()
            if stripped.startswith("#"):
                pool_section = "部门池" in stripped
                continue
            if not stripped.startswith("|"):
                continue
            cells = [c.strip() for c in stripped.strip("|").split("|")]
            if len(cells) < 2 or not cells[0] or set(cells[0]) <= set("-"):
                continue
            if pool_section and len(cells) >= 3:
                # 部门池表：| 部门池 | 全员名单 | 对应单卡 |，成员条目可带括号注记
                members = []
                for token in cells[1].split("、"):
                    m = _NAME_TOKEN_RE.match(token.strip())
                    if m:
                        members.append(m.group(1))
                if cells[0] != "部门池":
                    pools[cells[0]] = members
                continue
            if cells[0] == "名字" or not _NAME_TOKEN_RE.match(cells[0]):
                continue
            names.append(cells[0])
            roles[cells[0]] = cells[1]
    departments = []
    for n in names:
        dep_pools = [p for p, ms in pools.items() if n in ms]
        departments.append((n, "、".join(dep_pools) if dep_pools else roles.get(n, "")))
    return Roster(names, roles, departments, pools)


def department_of(roster, name):
    for n, dep in roster.departments:
        if n == name:
            return dep
    return ""


# ---------------------------------------------------------------- timestamps / done fragments

def _parse_ts(ts_str):
    ts_str = (ts_str or "").strip()
    if not ts_str:
        return 0.0
    try:
        return time.mktime(time.strptime(ts_str, "%Y-%m-%d %H:%M"))
    except ValueError:
        return 0.0


DONE_RE = re.compile(r"done=(\d{4}-\d{2}-\d{2} \d{2}:\d{2})")


def _extract_done(note):
    m = DONE_RE.search(note or "")
    return m.group(1) if m else None


def _parse_done(c):
    raw = _extract_done(c[4] if len(c) > 4 else "")
    if raw:
        ts = _parse_ts(raw)
        if ts > 0.0:
            return ts, raw
    raw = (c[3] if len(c) > 3 else "") or ""
    return _parse_ts(raw), (raw if _parse_ts(raw) > 0.0 else "")


def _compose_note(text, done_raw):
    body = DONE_RE.sub("", text or "").strip()
    if done_raw:
        return f"{body} done={done_raw}".strip()
    return body


def _queue_owners(work_dir):
    qpath = os.path.join(work_dir, "QUEUE.json")
    owners = {}
    if not os.path.exists(qpath):
        return owners
    try:
        data = json.load(open(qpath, encoding="utf-8"))
        for item in data.get("items", []):
            if item.get("zone") == "queue":
                owner = (item.get("owner") or "").strip()
                if owner and owner.lower() not in ("pm", "human", "jack"):
                    owners[owner.lower()] = item.get("id", "")
    except Exception:
        pass
    return owners


_QUEUE_TOKEN_BOUNDARY = r'(?<![A-Za-z0-9._/\-]){}(?![A-Za-z0-9._/\-])'


def _queue_registered(token, queue_text):
    if not token or not queue_text:
        return False
    return re.search(_QUEUE_TOKEN_BOUNDARY.format(re.escape(token)), queue_text) is not None


def stale_report_warning(task_root, name, task, since):
    """工作中成员的任务目录下是否已有比挂牌更新的终态报告（疑似忘记交卸）。

    ``task_root`` 是任务工作区根（见 :func:`resolve_task_root`），不是看板根：
    迁移进行中报告还在旧现场。
    """
    if not task:
        return False
    since_ts = _parse_ts(since)
    for f in glob.glob(os.path.join(task_root, task, "reports", "*.md")):
        try:
            if os.path.getmtime(f) <= since_ts:
                continue
            with open(f, encoding="utf-8") as fh:
                first = fh.readline().strip().split()
        except OSError:
            continue
        if first and first[0] in TERMINAL_STATUSES:
            return True
    return False


def member_records(work_dir, rows, roster, task_root=None):
    """按 roster 行序输出全员结构化记录（show --json / lines --json 共用）。

    ``work_dir`` 是看板根（工牌、名册、QUEUE.json），``task_root`` 是任务目录根
    （报告）；不给 ``task_root`` 时退回 ``work_dir``，即迁移前的单根行为。
    """
    task_root = task_root or work_dir
    records = []
    for n in roster.names:
        c = rows.get(n, [n, "空闲", "", "", ""])
        status, task, since, note = c[1], c[2], c[3], (c[4] if len(c) > 4 else "")
        records.append({
            "name": n,
            "department": department_of(roster, n),
            "status": status,
            "task": task,
            "since": since,
            "note": note,
            "stale_report_warning": bool(status == "工作中" and
                                         stale_report_warning(task_root, n, task, since)),
        })
    return records


def now_iso():
    return time.strftime("%Y-%m-%dT%H:%M:%S%z")


# ---------------------------------------------------------------- show

def cmd_show(roles_dir, work_dir, args):
    rows = board_load(roles_dir)
    if args.json:
        print(show_json(work_dir, task_root=resolve_task_root(work_dir, args)))
        return
    roster = load_roster(work_dir)
    for m in member_records(work_dir, rows, roster, resolve_task_root(work_dir, args)):
        flag = "  ⚠ 该任务已有终态报告，可能忘了交卸" if m["stale_report_warning"] else ""
        print(f"{m['name']:6} {m['status']:4} {m['task']} {m['since']}{flag}")


def show_json(work_dir, task_root=None):
    rows = board_load(roles_dir_for(work_dir))
    roster = load_roster(work_dir)
    return json.dumps({
        "work_dir": work_dir,
        "generated_at": now_iso(),
        "members": member_records(work_dir, rows, roster, task_root),
    }, ensure_ascii=False, indent=2)


# ---------------------------------------------------------------- lines

DEFAULT_PARALLEL_LIMIT = 4
PARALLEL_LIMIT_FILE = "PARALLEL_LIMIT.json"


def _parallel_limit(work_dir):
    """Read PARALLEL_LIMIT.json from the board root; fall back to 4 on any error.

    Same contract as the keyboard repo's kos-board (KOS-BOARD-PARALLEL-LIMIT-SYNC-001):
    the file is the single source of the line limit, and a broken/missing file
    must never shrink the limit to zero.
    """
    try:
        with open(os.path.join(work_dir, PARALLEL_LIMIT_FILE), encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, ValueError):
        return DEFAULT_PARALLEL_LIMIT
    limit = data.get("limit") if isinstance(data, dict) else None
    if isinstance(limit, bool) or not isinstance(limit, int) or limit <= 0:
        return DEFAULT_PARALLEL_LIMIT
    return limit


def cmd_lines_output(work_dir, target=3, no_reports=False, task_root=None):
    """lines 子命令的文本输出（供测试与 kos_pm_poll 复用）。"""
    task_root = task_root or work_dir
    roles_dir = roles_dir_for(work_dir)
    rows = board_load(roles_dir)
    roster = load_roster(work_dir)
    busy = [m for m in member_records(work_dir, rows, roster, task_root)
            if m["status"] == "工作中"]
    chunks = []
    if not busy:
        chunks.append("### 当前 0 线并行状态")
        chunks.append("")
        chunks.append("当前无在跑线位。")
    else:
        chunks.append(f"### 当前 {len(busy)} 线并行状态")
        chunks.append("")
        chunks.append("| 线 | 部门 | 成员 | 任务 | 挂牌时间 |")
        chunks.append("|---|---|---|---|---|")
        for i, m in enumerate(busy, 1):
            task_cell = f"{m['task']}（{m['note']}）" if m["note"] else m["task"]
            chunks.append(f"| 线 {i} | {m['department']} | {m['name']} | {task_cell} | {m['since']} |")
    if len(busy) < target:
        free = [m["name"] for m in member_records(work_dir, rows, roster, task_root)
                if m["status"] == "空闲"]
        chunks.append("")
        chunks.append(f"空闲槽位 {target - len(busy)} 个（目标 {target} 线）：{ '、'.join(free) if free else '无空闲成员' }。")
    if not no_reports:
        try:
            with open(os.path.join(work_dir, 'QUEUE.json'), encoding='utf-8') as queue:
                registered = queue.read()
        except FileNotFoundError:
            registered = ''
        recent = []
        for path in glob.glob(os.path.join(task_root, '*', 'reports', '*.md')):
            try:
                age = time.time() - os.path.getmtime(path)
                if 0 <= age <= 86400:
                    rel = os.path.relpath(path, task_root)
                    base = os.path.basename(path)
                    if not (_queue_registered(rel, registered) or _queue_registered(base, registered)):
                        recent.append((os.path.getmtime(path), path))
            except FileNotFoundError:
                continue
        if recent:
            chunks.append('')
            chunks.append('近期未登记报告（待核验，最多显示 5 条）：')
            for _, path in sorted(recent, reverse=True)[:5]:
                chunks.append(f'- {os.path.relpath(path, task_root)}')
    return "\n".join(chunks)


def lines_json(work_dir, target=3, no_reports=True, task_root=None):
    task_root = task_root or work_dir
    rows = board_load(roles_dir_for(work_dir))
    roster = load_roster(work_dir)
    busy = [m for m in member_records(work_dir, rows, roster, task_root)
            if m["status"] == "工作中"]
    entries = []
    for i, m in enumerate(busy, 1):
        entry = dict(m)
        entry["line"] = i
        entries.append(entry)
    free = [m["name"] for m in member_records(work_dir, rows, roster, task_root)
            if m["status"] == "空闲"]
    return json.dumps({
        "work_dir": work_dir,
        "generated_at": now_iso(),
        "target": target,
        "lines": entries,
        "idle_members": free,
    }, ensure_ascii=False, indent=2)


def cmd_lines(roles_dir, work_dir, args):
    task_root = resolve_task_root(work_dir, args)
    target = args.target if args.target is not None else _parallel_limit(work_dir)
    if args.json:
        print(lines_json(work_dir, target=target,
                         no_reports=args.no_reports, task_root=task_root))
        return
    print(cmd_lines_output(work_dir, target=target,
                           no_reports=args.no_reports, task_root=task_root))


# ---------------------------------------------------------------- pick

def cmd_pick(roles_dir, work_dir, args):
    excludes = {x.strip().lower() for x in args.exclude.split(",") if x.strip()}
    excludes.add("jack")  # PM 不参与普通执行/预检派发
    raw_role = args.role.strip()
    target_role = ROLE_ALIASES.get(raw_role.lower(), raw_role)
    target_kw = target_role.lower()

    rows = board_load(roles_dir)
    now = time.time()
    released = []
    for n, c in rows.items():
        if c[1] != "已预占":
            continue
        m_ttl = re.search(r"TTL ([0-9.]+)s", c[4] or "")
        ttl = float(m_ttl.group(1)) if m_ttl else args.ttl
        if now - _parse_ts(c[3]) > ttl:
            c[1] = "空闲"
            c[3] = time.strftime("%Y-%m-%d %H:%M")
            c[4] = _compose_note("（预占超时自动释放）", _extract_done(c[4]))
            released.append(n)
    if released:
        board_save(roles_dir, rows)
    q_owners = _queue_owners(work_dir)
    roster = load_roster(work_dir)
    matched = []
    fallback = []
    excluded = []
    for n, role in roster.roles.items():
        same_role = target_kw == role.lower() or (raw_role.lower() not in ROLE_ALIASES and target_kw in role.lower())
        c = rows.get(n, [n, "空闲", "", "", ""])
        state, task = c[1], c[2]
        reasons = []
        if n.lower() in excludes:
            reasons.append('指定排除' if n.lower() != 'jack' else 'PM')
        if state == '工作中':
            reasons.append('在跑')
        if state == '已预占':
            reasons.append('已预占')
        if n.lower() in q_owners:
            reasons.append('QUEUE占用')
        if reasons:
            if same_role:
                excluded.append((n, reasons))
            continue
        done_ts, done_raw = _parse_done(c)
        entry = (done_ts, n, role, task or "-", done_raw or "从未记录")
        if target_kw == role.lower() or (raw_role.lower() not in ROLE_ALIASES and target_kw in role.lower()):
            matched.append(entry)
        else:
            fallback.append(entry)

    matched.sort(key=lambda x: (x[0], x[1]))
    fallback.sort(key=lambda x: (x[0], x[1]))

    top = None
    if matched:
        top = matched[0]
        print(f"PICK [{target_role}]: {top[1]}（{top[2]} | 上次：{top[4]} {top[3]}）")
        for idx, (_, n, role, task, ts) in enumerate(matched, 1):
            print(f"  {idx}. {n:6} [{role}]  上次={ts}  任务={task}")
    elif fallback:
        top = fallback[0]
        print(f"PICK(兜底，无空闲专职 '{target_role}'): {top[1]}（{top[2]} | 上次：{top[4]} {top[3]}）")
        for idx, (_, n, role, task, ts) in enumerate(fallback, 1):
            print(f"  {idx}. {n:6} [{role}]  上次={ts}  任务={task}")
    else:
        print("PICK: NONE（当前无可用空闲成员）")
        for n, reasons in excluded:
            print(f"排除 {n}: {'、'.join(reasons)}")
        sys.exit(1)

    for n, reasons in excluded:
        print(f"排除 {n}: {'、'.join(reasons)}")

    if args.reserve and top:
        reserve_name = top[1]
        prev_done = _extract_done(rows.get(reserve_name, ["", "", "", "", ""])[4])
        rows[reserve_name] = [reserve_name, "已预占", args.reserve,
                              time.strftime("%Y-%m-%d %H:%M"),
                              _compose_note(f"预占（TTL {args.ttl:g}s）", prev_done)]
        board_save(roles_dir, rows)
        print(f"RESERVE: {reserve_name} -> 已预占（任务 {args.reserve}，TTL {int(args.ttl)}s）")

    if args.all and matched and fallback:
        print("其他空闲成员（非该职责定位）：")
        for _, n, role, task, ts in fallback:
            print(f"  - {n:6} [{role}]  上次={ts}  任务={task}")


# ---------------------------------------------------------------- claim ledger (CLEANUP-STAGE-4)
#
# A badge release must be traceable to the claimant's own claim.  Every claim
# that actually changes the board appends one record to an append-only JSONL
# ledger next to BOARD.md; a release either quotes that claim_id (verified) or
# is recorded as unverified and reported by ``audit``.  This is how a release
# made by another session on somebody else's behalf ("代还") is spotted.

CLAIM_LEDGER_NAME = "BOARD-CLAIMS.jsonl"


def claim_ledger_path(roles_dir):
    return os.path.join(roles_dir, CLAIM_LEDGER_NAME)


def append_claim_record(roles_dir, record):
    with open(claim_ledger_path(roles_dir), "a", encoding="utf-8") as fh:
        fh.write(json.dumps(record, ensure_ascii=False) + "\n")


def read_claim_records(roles_dir):
    path = claim_ledger_path(roles_dir)
    records = []
    if not os.path.exists(path):
        return records
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                records.append(json.loads(line))
            except ValueError:
                continue
    return records


def _claim_records_for(roles_dir, name, task):
    return [r for r in read_claim_records(roles_dir)
            if r.get("name") == name and r.get("task") == task]


# ---------------------------------------------------------------- claim（O117/O118/O120）

def cmd_claim(roles_dir, work_dir, args):
    """O117/O118：在排他锁下按职责原子领取一个空闲成员牌并标为工作中（默认防同任务重复领牌）。
    O120：--wait <秒> 全忙时轮询等待，每 --interval 秒重新加排他锁尝试（等待期间释放锁，
    O117/O118 防抢牌与同任务防重语义不变）；--wait 0（默认）保持立即失败行为。
    成功输出 CLAIMED: <名字>（exit 0）；超时输出到 stderr 并 exit 1。"""
    raw_role = args.role.strip()
    target_role = ROLE_ALIASES.get(raw_role.lower(), raw_role)
    target_kw = target_role.lower()
    exclude_set = {x.strip().lower() for x in args.exclude.split(",") if x.strip()}
    exclude_set.add("jack")

    def _attempt():
        """持排他锁尝试领取一次。成功返回 (名字, 角色)；无匹配返回 None；
        同任务防重命中直接 sys.exit(1)（ALREADY_ACTIVE 不随 --wait 重试）。"""
        rows = board_load(roles_dir)
        if not args.allow_multi:
            already = [n for n, c in rows.items() if len(c) > 2 and c[1] == "工作中" and c[2] == args.task]
            if already:
                print(
                    f"CLAIM: ALREADY_ACTIVE（任务 {args.task} 已由 {', '.join(already)} 领牌工作中；"
                    "若为子代理请沿用父会话员工身份，勿重复领牌；确需多人并行请加 --allow-multi）",
                    file=sys.stderr,
                )
                sys.exit(1)
        q_owners = _queue_owners(work_dir)
        matched = []
        for n, role in load_roster(work_dir).roles.items():
            if n.lower() in exclude_set:
                continue
            c = rows.get(n, [n, "空闲", "", "", ""])
            state = c[1] if len(c) > 1 else "空闲"
            if state in ("工作中", "已预占") or n.lower() in q_owners:
                continue
            done_ts, _ = _parse_done(c)
            if target_kw == role.lower() or (raw_role.lower() not in ROLE_ALIASES and target_kw in role.lower()):
                matched.append((done_ts, n, role, c))
        matched.sort(key=lambda x: (x[0], x[1]))
        if not matched:
            return None
        _, chosen, chosen_role, prev_row = matched[0]
        ts = time.strftime("%Y-%m-%d %H:%M")
        prev_done = _extract_done(prev_row[4] if len(prev_row) > 4 else "")
        rows[chosen] = [chosen, "工作中", args.task, ts, _compose_note("", prev_done)]
        board_save(roles_dir, rows)
        claim_id = uuid.uuid4().hex
        append_claim_record(roles_dir, {
            "kind": "claim", "claim_id": claim_id, "name": chosen,
            "task": args.task, "ts": ts, "recorded_at": now_iso(),
        })
        _maybe_emit_authority(
            "claim",
            task=args.task,
            seat=chosen,
            claim_id=claim_id,
            work_dir=work_dir,
            task_dir=getattr(args, "task_dir", None),
            session_id=getattr(args, "session_id", None),
        )
        return chosen, chosen_role, claim_id

    deadline = time.time() + max(0.0, args.wait)
    while True:
        with board_lock(roles_dir, exclusive=True):
            hit = _attempt()
        if hit is not None:
            print(f"CLAIMED: {hit[0]}（{hit[1]} | 任务 {args.task}）")
            if getattr(args, "emit_claim_id", False):
                print(f"CLAIM_ID: {hit[2]}")
            return
        if args.wait <= 0 or time.time() >= deadline:
            if args.wait > 0:
                print(f"CLAIM: NONE（{target_role} 当前无可用空闲成员；--wait {args.wait:g}s 已超时）",
                      file=sys.stderr)
            else:
                print(f"CLAIM: NONE（{target_role} 当前无可用空闲成员）", file=sys.stderr)
            sys.exit(1)
        time.sleep(min(max(0.05, args.interval), max(0.05, deadline - time.time())))

def cmd_task_close(roles_dir, work_dir, args):
    """523: opt-in `task_close` authority record (only when KOS_AUTHORITY_DIR is set).

    The board is not a trust root; this only appends the chained record so the
    520 r4 authority ledger stays written by the same opt-in path as claim/release.
    """
    emitted = None
    if os.environ.get("KOS_AUTHORITY_DIR"):
        sdir = str(Path(__file__).resolve().parent)
        if sdir not in sys.path:
            sys.path.insert(0, sdir)
        import kos_authority
        ws = Path(args.task_dir or os.environ.get("KOS_TASK_DIR") or work_dir)
        emitted = kos_authority.append_record(
            kos_authority.resolve_authority_dir(),
            "task_close",
            task_id=str(args.task),
            revision=int(args.revision),
            active_step=str(args.step or ""),
            seat=str(args.seat),
            claim_id=str(args.claim_id),
            session_id=args.session_id or os.environ.get("KOS_SESSION_ID") or str(args.claim_id),
            workspace_root=ws,
            disposable_root=Path(args.disposable_root) if args.disposable_root else None,
            task_terminal=True,
        )
    out = {
        "event": "task_close",
        "emitted": bool(emitted),
        "task_id": args.task,
        "claim_id": args.claim_id,
        "seat": args.seat,
        "authority_ref": (
            f"{emitted['task_id']}:{emitted['claim_id']}:{emitted['authority_nonce']}" if emitted else None
        ),
    }
    print(json.dumps(out, ensure_ascii=False))
    return 0


def cmd_set(roles_dir, args):
    """挂/收牌。收牌（idle）走 claim 账本审计：本人 claim_id 验证通过才记 verified；
    没带 claim_id 或对不上任何本人 claim 的归还记录为 unverified 并告警（不改历史）。"""
    name, mode, task = args.name, args.mode, args.task
    claim_id = getattr(args, "claim_id", None)
    records = _claim_records_for(roles_dir, name, task)
    claims_by_id = {r.get("claim_id"): r for r in records if r.get("kind") == "claim"}
    if mode == "idle":
        if claim_id:
            if claim_id not in claims_by_id:
                print(
                    "DENIED: claim_id %s is not a claim record of %s on task %s — "
                    "a release must quote the claimant's own claim_id" % (claim_id, name, task),
                    file=sys.stderr,
                )
                return 2
        else:
            # Product contract convergence: release without --claim-id is still
            # recorded as unverified, but no stderr audit warning is printed by
            # default (the pinned product tool prints none; `audit` still
            # reports it). Legacy callers can opt in to the warning.
            reason = "unknown_claim" if not any(r.get("kind") == "claim" for r in records) else "missing_claim_id"
            if getattr(args, "audit_warning", False):
                print(
                    "AUDIT-WARNING: release of %s on task %s has no --claim-id (%s); recorded as "
                    "unverified — if this is a proxy release, stop and let the claimant release it"
                    % (name, task, reason),
                    file=sys.stderr,
                )
            append_claim_record(roles_dir, {
                "kind": "release", "claim_id": None, "name": name, "task": task,
                "verified": False, "reason": reason, "recorded_at": now_iso(),
            })
    rows = board_load(roles_dir)
    ts = time.strftime("%Y-%m-%d %H:%M")
    prev_done = _extract_done(rows.get(name, ["", "", "", "", ""])[4])
    if mode == "idle" and not args.keep_done:
        new_done = ts
    else:
        new_done = prev_done
    rows[name] = [name, "工作中" if mode == "busy" else "空闲", task, ts, _compose_note(args.note or "", new_done)]
    board_save(roles_dir, rows)
    if mode == "idle" and claim_id:
        append_claim_record(roles_dir, {
            "kind": "release", "claim_id": claim_id, "name": name, "task": task,
            "verified": True, "recorded_at": now_iso(),
        })
        _maybe_emit_authority(
            "release",
            task=task,
            seat=name,
            claim_id=claim_id,
            work_dir=getattr(args, "work_dir", None) or DEFAULT_WORK_DIR,
            task_dir=getattr(args, "task_dir", None),
            session_id=getattr(args, "session_id", None),
        )
    return 0


def cmd_audit(roles_dir, args):
    """只读审计：把没有 claim_id 佐证的归还（代还 / 无 claim）列出来并返回 1。"""
    records = read_claim_records(roles_dir)
    claims = [r for r in records if r.get("kind") == "claim"]
    releases = [r for r in records if r.get("kind") == "release"]
    unverified = [r for r in releases if not r.get("verified")]
    verified = [r for r in releases if r.get("verified")]
    if getattr(args, "json", False):
        print(json.dumps({
            "claims": len(claims), "releases": len(releases),
            "verified": len(verified), "unverified": len(unverified),
            "unverified_releases": unverified, "ok": not unverified,
        }, ensure_ascii=False, indent=2))
    else:
        print("CLAIMS: %d  RELEASES: %d  VERIFIED: %d  UNVERIFIED: %d"
              % (len(claims), len(releases), len(verified), len(unverified)))
        for r in unverified:
            print("AUDIT-WARNING: release_without_claim_id name=%s task=%s reason=%s recorded_at=%s"
                  % (r.get("name"), r.get("task"), r.get("reason"), r.get("recorded_at")))
        print("RESULT: %s" % ("OK" if not unverified else "UNVERIFIED-RELEASE"))
    return 1 if unverified else 0


# ---------------------------------------------------------------- CLI

def _add_work_dir(p):
    p.add_argument("--work-dir", default=None,
                   help="KOS 项目运行目录（回落 KOS_STATE_HOME > KOS_WORK_DIR，再回落 ~/.kos-work/Universe-Keyboard）；"
                        "env 值按看板根归一（~/.kos → ~/.kos/kanban），显式值按原样使用")


def parse_args(argv):
    parser = argparse.ArgumentParser(prog="kos_board.py", description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_set = sub.add_parser("set", help="挂/收岗位牌子")
    p_set.add_argument("name")
    p_set.add_argument("mode", choices=("busy", "idle"))
    p_set.add_argument("task")
    p_set.add_argument("note", nargs="?", default="")
    p_set.add_argument("--keep-done", action="store_true")
    p_set.add_argument("--claim-id", default=None,
                       help="the claim_id printed by `claim`；收牌时引用本人的 claim_id 才记为 verified")
    p_set.add_argument("--audit-warning", action="store_true",
                       help="opt in to printing the legacy unverified-release stderr warning")
    p_set.add_argument("--task-dir", default=None, help="可选任务工作区目录，供 KOS_AUTHORITY_DIR 记录 workspace_root_real")
    p_set.add_argument("--session-id", default=None, help="可选会话 ID，供 KOS_AUTHORITY_DIR 记录")
    _add_work_dir(p_set)

    p_show = sub.add_parser("show", help="查看岗位牌子")
    p_show.add_argument("--json", action="store_true")
    _add_work_dir(p_show)

    p_lines = sub.add_parser("lines", help="当前 N 线并行状态")
    p_lines.add_argument("--target", type=int, default=None,
                         help="期望线位总数；缺省读 PARALLEL_LIMIT.json 的 limit（再缺省 4）")
    p_lines.add_argument("--json", action="store_true")
    p_lines.add_argument("--no-reports", action="store_true")
    _add_work_dir(p_lines)

    p_pick = sub.add_parser("pick", help="按职责定位推荐人选")
    p_pick.add_argument("--role", required=True)
    p_pick.add_argument("--exclude", default="")
    p_pick.add_argument("--all", action="store_true")
    p_pick.add_argument("--reserve", default="")
    p_pick.add_argument("--ttl", type=float, default=600.0)
    _add_work_dir(p_pick)

    p_audit = sub.add_parser("audit", help="审计 claim 账本：无 claim_id 的归还（代还/无 claim）会被报警")
    p_audit.add_argument("--json", action="store_true")
    _add_work_dir(p_audit)

    p_claim = sub.add_parser("claim", help="按职责原子领取空闲成员牌并标为工作中（O117/O118）")
    p_claim.add_argument("--role", required=True)
    p_claim.add_argument("--task", required=True)
    p_claim.add_argument("--exclude", default="")
    p_claim.add_argument("--allow-multi", action="store_true")
    p_claim.add_argument("--emit-claim-id", action="store_true",
                         help="opt in to the legacy CLAIM_ID stdout line")
    p_claim.add_argument("--wait", type=float, default=0.0,
                         help="部门全忙时最长等待秒数（0=不等待，立即失败；O120）")
    p_claim.add_argument("--interval", type=float, default=5.0,
                         help="--wait 轮询间隔秒数（默认 5）")
    p_claim.add_argument("--task-dir", default=None, help="可选任务工作区目录，供 KOS_AUTHORITY_DIR 记录 workspace_root_real")
    p_claim.add_argument("--session-id", default=None, help="可选会话 ID，供 KOS_AUTHORITY_DIR 记录")
    _add_work_dir(p_claim)

    p_tc = sub.add_parser("task-close", help="523: 可选写一条 task_close 权限账本记录（仅 KOS_AUTHORITY_DIR 开启时）")
    p_tc.add_argument("--task", required=True)
    p_tc.add_argument("--seat", required=True)
    p_tc.add_argument("--claim-id", required=True)
    p_tc.add_argument("--revision", type=int, required=True)
    p_tc.add_argument("--step", default="")
    p_tc.add_argument("--disposable-root", default=None)
    p_tc.add_argument("--task-dir", default=None)
    p_tc.add_argument("--session-id", default=None)
    _add_work_dir(p_tc)

    return parser.parse_args(argv)


def main(argv):
    args = parse_args(argv)
    work_dir = resolve_work_dir(args)
    roles_dir = roles_dir_for(work_dir)
    if args.cmd == "show":
        with board_lock(roles_dir, exclusive=False):
            cmd_show(roles_dir, work_dir, args)
    elif args.cmd == "lines":
        with board_lock(roles_dir, exclusive=False):
            cmd_lines(roles_dir, work_dir, args)
    elif args.cmd == "pick":
        with board_lock(roles_dir, exclusive=True):
            cmd_pick(roles_dir, work_dir, args)
    elif args.cmd == "claim":
        # O120：claim 自持锁——--wait 轮询须在两次尝试之间释放锁，否则等待期间其他会话无法收/挂牌。
        cmd_claim(roles_dir, work_dir, args)
    elif args.cmd == "set":
        with board_lock(roles_dir, exclusive=True):
            rc = cmd_set(roles_dir, args)
        if rc:
            sys.exit(rc)
    elif args.cmd == "audit":
        sys.exit(cmd_audit(roles_dir, args))
    elif args.cmd == "task-close":
        cmd_task_close(roles_dir, work_dir, args)


if __name__ == "__main__":
    main(sys.argv[1:])
