#!/usr/bin/env python3
"""KOS PM 一次性返报轮询（通用版，KOS-AGENT-KIT-BOARD-LAYER-001）：
汇总最近落盘报告、看板并行状态（带部门列）与磁盘水位，支持 ``--json`` 结构化输出。

项目运行目录通过 ``--work-dir`` 参数、``KOS_STATE_HOME`` 或 ``KOS_WORK_DIR`` 指定，
默认回落到 ``~/.kos-work/Universe-Keyboard``（不硬编码唯一路径）。
"""

import argparse
import glob
import json
import os
import shutil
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


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="KOS PM one-shot return poll（通用版）")
    parser.add_argument("--minutes", type=int, default=20, help="报告回看窗口分钟数（默认 20）")
    parser.add_argument("--target", type=int, default=4, help="目标并行线位数（默认 4）")
    parser.add_argument("--repo", default=DEFAULT_REPO, help="包含 scripts/kos/check_report.py 的仓库（可选）")
    parser.add_argument("--json", action="store_true", help="输出结构化 JSON（供 KOSBar 等消费）")
    kos_board._add_work_dir(parser)
    args = parser.parse_args(argv if argv is not None else sys.argv[1:])

    work_dir = kos_board.resolve_work_dir(args)
    task_root = kos_board.resolve_task_root(work_dir, args)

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
