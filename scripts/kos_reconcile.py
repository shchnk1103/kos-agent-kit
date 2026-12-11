#!/usr/bin/env python3
"""看板 BOARD.md 和各任务 CURRENT.json 的只读对账。

规范实现在本仓库（kos-agent-kit）。本工具只读：不改看板、不改 CURRENT、
不改名册、不改状态。deploy=repo-only：不把脚本复制进现场 tools，也不删除现场文件。
键盘仓里的 scripts/kos/kos-reconcile.py 是下游副本，本任务不修改它。

人的角色用名册 roster.roles，别名用 kos_board.ROLE_ALIASES 折成规范写法
（例如 code 和 Executor（代码）是同一个角色）。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kos_board  # noqa: E402

# 终态：人已经做完或交给 PM，看板却还挂着「工作中」就是漂移。
TERMINAL_STATES = ("COMPLETED", "UPGRADED_TO_PM")

LABELS = {
    "board-working-current-unclaimed": "看板工作中但 CURRENT 不是 CLAIMED 或缺 claimed_by",
    "board-working-current-missing": "看板工作中但 CURRENT 缺失或不可读",
    "board-working-current-terminal": "CURRENT 已终态但看板仍工作中",
    "current-claimed-board-idle": "CURRENT 已 CLAIMED 但该人看板不是工作中或任务不符",
    "current-claimed-board-missing": "CURRENT 已 CLAIMED 但看板上没有这个人",
    "claim-owner-mismatch": "看板名字和 claimed_by 不是同一个人",
    "role-mismatch-roster": "CURRENT.role 和名册角色对不上",
    "role-mismatch-packet": "CURRENT.role 和任务包角色对不上",
    "current-unreadable": "CURRENT 无法读取",
    "board-unreadable": "看板无法读取",
}

# 任务包里「角色：」一行，或「你的角色：」这种抬头。和下游副本同一套两段正则。
_PACKET_BULLET = re.compile(r"^\s*[-*]\s*角色\s*[：:]\s*([^\n]+)", re.M)
_PACKET_HEADING = re.compile(r"你的角色\s*[：:]\s*([^。\n*]+)")


def canonical_role(value):
    """先去掉空白和结尾的「部门」，再用小写别名表折成规范角色。

    CURRENT 和任务包常写成「Quality 部门」。部门只是后缀，不是另一个角色。
    对不上别名表就保留去掉后缀后的原文。
    """
    if value is None:
        return None
    text = str(value).strip()
    if text.endswith("部门"):
        text = text[:-2].strip()
    if not text:
        return None
    return kos_board.ROLE_ALIASES.get(text.lower(), text)


def _known_role_keys(roster):
    """别名、规范角色、名册里写过的角色，全部小写，用来认任务包里的角色前缀。"""
    known = set()
    for alias, canon in kos_board.ROLE_ALIASES.items():
        known.add(alias.lower())
        if canon and canon.strip():
            known.add(canon.strip().lower())
    for role in roster.roles.values():
        if role and str(role).strip():
            known.add(str(role).strip().lower())
    return known


def packet_role_from_text(text, roster):
    """抽出任务包里的角色。尾巴若粘了任务说明，取能对上的最长前缀。"""
    match = _PACKET_BULLET.search(text)
    if not match:
        match = _PACKET_HEADING.search(text)
    if not match:
        return None
    raw = match.group(1).strip().strip("*` ")
    known = _known_role_keys(roster)
    for end in range(len(raw), 0, -1):
        candidate = raw[:end].strip()
        if candidate and candidate.lower() in known:
            return candidate
    return raw


def _load_board_rows(work_dir, drifts):
    board = Path(work_dir) / "KOS-ROLES-001" / "BOARD.md"
    rows = []
    try:
        lines = board.read_text(encoding="utf-8").splitlines()
    except OSError as exc:
        drifts.append(dict(kind="board-unreadable", task="-", detail=f"看板无法读取 {exc}"))
        return rows
    for line in lines:
        if not line.lstrip().startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) >= 5 and cells[0] != "名字" and not cells[0].startswith("-"):
            rows.append(cells[:5])
    return rows


def _load_tasks(work_dir, drifts):
    """任务目录：有 CURRENT.json，或有 reports/，且目录名不以点开头。"""
    tasks = {}
    home = Path(work_dir)
    if not home.is_dir():
        return tasks
    for directory in sorted(home.iterdir()):
        if not directory.is_dir() or directory.name.startswith("."):
            continue
        current = directory / "CURRENT.json"
        if not current.is_file() and not (directory / "reports").is_dir():
            continue
        if not current.is_file():
            tasks[directory.name] = None
            continue
        try:
            data = json.loads(current.read_text(encoding="utf-8"))
            if not isinstance(data, dict):
                raise ValueError("expected JSON object")
            tasks[directory.name] = data
        except (OSError, ValueError, UnicodeError) as exc:
            tasks[directory.name] = None
            drifts.append(dict(
                kind="current-unreadable",
                task=directory.name,
                detail=f"CURRENT 无法读取 {exc}",
            ))
    return tasks


def _add(drifts, kind, task, detail):
    drifts.append(dict(kind=kind, task=task, detail=detail))


def collect_drifts(work_dir):
    work_dir = Path(work_dir)
    drifts = []
    rows = _load_board_rows(work_dir, drifts)
    roster = kos_board.load_roster(str(work_dir))
    tasks = _load_tasks(work_dir, drifts)

    for name, badge, task, updated, _note in rows:
        if badge != "工作中":
            continue
        data = tasks.get(task)
        if not data:
            _add(drifts, "board-working-current-missing", task,
                 f"{name} 看板={updated} CURRENT=缺失或不可读")
            continue
        state = data.get("state", "")
        when = data.get("updated_at") or data.get("claimed_at") or "-"
        detail = f"{name} 看板={updated} CURRENT={state} 时间={when}"
        if state in TERMINAL_STATES:
            _add(drifts, "board-working-current-terminal", task, detail)
        elif state != "CLAIMED" or not data.get("claimed_by"):
            _add(drifts, "board-working-current-unclaimed", task, detail)
        elif data.get("claimed_by") != name:
            _add(drifts, "claim-owner-mismatch", task,
                 detail + f" claimed_by={data.get('claimed_by')}")
        # 名字对得上才比角色，避免「人都不对」时再误报一条角色漂移。
        owner = data.get("claimed_by") or name
        if owner == name:
            expected = roster.roles.get(name)
            actual = data.get("role")
            if actual and expected and canonical_role(actual) != canonical_role(expected):
                _add(drifts, "role-mismatch-roster", task,
                     f"{name} 看板={updated} CURRENT={actual} 名册={expected} 时间={when}")

    for task, data in tasks.items():
        if not data:
            continue
        when = data.get("claimed_at") or data.get("updated_at") or "-"
        if data.get("state") == "CLAIMED":
            owner = data.get("claimed_by") or ""
            matching = [row for row in rows if row[0] == owner]
            if not owner or not matching:
                _add(drifts, "current-claimed-board-missing", task,
                     f"{owner or '-'} CURRENT={when} 看板=没有这个人")
            elif not any(row[1] == "工作中" and row[2] == task for row in matching):
                row = matching[0]
                _add(drifts, "current-claimed-board-idle", task,
                     f"{owner} CURRENT={when} 看板={row[1]} 任务={row[2]} 时间={row[3]}")
        package = data.get("package_path")
        if package and data.get("role"):
            path = Path(package).expanduser()
            if not path.is_absolute():
                path = work_dir / path
            try:
                text = path.read_text(encoding="utf-8")
            except (OSError, UnicodeError):
                continue
            packet_role = packet_role_from_text(text, roster)
            if packet_role and canonical_role(data["role"]) != canonical_role(packet_role):
                _add(drifts, "role-mismatch-packet", task,
                     f"CURRENT={data['role']} 任务包={packet_role} 时间={when}")
    return SimpleNamespace(drifts=drifts, tasks=len(tasks), board_rows=len(rows))


def format_report(result):
    if not result.drifts:
        return f"RECONCILE: OK tasks={result.tasks} board_rows={result.board_rows}"
    lines = [
        f"RECONCILE: DRIFT {len(result.drifts)} tasks={result.tasks} board_rows={result.board_rows}"
    ]
    for item in result.drifts:
        label = LABELS.get(item["kind"], item["kind"])
        lines.append(f"- {label} | {item['task']} | {item['detail']}")
    return "\n".join(lines)


def _is_forwarder(path):
    """现场短脚本用 os.execv 转到仓库脚本时，哈希不同是设计，不是旧副本。"""
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeError):
        return False
    return len(text) <= 4096 and "os.execv(" in text


def collect_live_drift(deploy_dir, scripts_dir):
    """只按文件名比 sha256。不复制、不删除。

    kind 为 content、deploy-missing、repo-missing 或 forwarder。
    forwarder 表示现场是转到仓库的短入口，两边本就该不同。
    """
    deploy = Path(deploy_dir)
    scripts = Path(scripts_dir)

    def files_in(directory):
        if not directory.is_dir():
            return {}
        return {p.name: p for p in directory.glob("*.py") if p.is_file()}

    deploy_files = files_in(deploy)
    repo_files = files_in(scripts)
    diffs = []
    for name in sorted(set(deploy_files) | set(repo_files)):
        def digest(path):
            if path is None:
                return None
            return hashlib.sha256(path.read_bytes()).hexdigest()

        deployed = deploy_files.get(name)
        repo = repo_files.get(name)
        left = digest(deployed)
        right = digest(repo)
        if left == right:
            continue
        if deployed is not None and repo is not None and _is_forwarder(deployed):
            kind = "forwarder"
        elif deployed is None:
            kind = "deploy-missing"
        elif repo is None:
            kind = "repo-missing"
        else:
            kind = "content"
        diffs.append(dict(file=name, deploy=left, repo=right, kind=kind))
    return SimpleNamespace(diffs=diffs)


def actionable_live_diffs(diffs):
    """转发器不算必须处理的漂移。缺文件和内容不同仍然算。"""
    return [item for item in diffs if item.get("kind") != "forwarder"]


def format_live_report(result):
    actionable = actionable_live_diffs(result.diffs)
    forwarders = [item for item in result.diffs if item.get("kind") == "forwarder"]
    if not actionable:
        lines = [f"RECONCILE-LIVE: OK forwarders={len(forwarders)}"]
    else:
        lines = [f"RECONCILE-LIVE: DRIFT {len(actionable)}"]
    for item in result.diffs:
        if item.get("kind") == "forwarder":
            lines.append(f"- {item['file']} | 本就不同 | 现场是转到仓库脚本的转发器")
            continue
        left = "#" + item["deploy"][:12] if item["deploy"] else "缺失"
        right = "#" + item["repo"][:12] if item["repo"] else "缺失"
        lines.append(f"- {item['file']} | deploy={left} | repo={right}")
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work-dir", default=None,
                        help="项目运行目录；否则 KOS_STATE_HOME > KOS_WORK_DIR，再否则 ~/.kos-work/Universe-Keyboard；"
                             "env 值按看板根归一（~/.kos → ~/.kos/kanban），显式值按原样使用")
    parser.add_argument("--fail-on-drift", action="store_true",
                        help="有漂移时退出码 1，否则 0")
    parser.add_argument("--live-drift", action="store_true",
                        help="只比较现场目录和本仓库脚本的哈希，不改文件")
    parser.add_argument("--deploy-dir", default=None,
                        help="配合 --live-drift：拿这个目录里的 *.py 来比")
    parser.add_argument("--scripts-dir", default=None,
                        help="本仓库 scripts 目录，默认就是本文件所在目录")
    args = parser.parse_args(argv)
    if args.live_drift:
        if not args.deploy_dir:
            parser.error("--live-drift 需要 --deploy-dir")
        scripts = args.scripts_dir or str(Path(__file__).resolve().parent)
        result = collect_live_drift(args.deploy_dir, scripts)
        print(format_live_report(result))
        drift = actionable_live_diffs(result.diffs)
    else:
        work = kos_board.resolve_work_dir(argparse.Namespace(work_dir=args.work_dir))
        result = collect_drifts(work)
        print(format_report(result))
        drift = result.drifts
    return int(bool(args.fail_on_drift and drift))


if __name__ == "__main__":
    raise SystemExit(main())
