#!/usr/bin/env python3
"""KOS-HOME-MIGRATION-001 Step 1 验收工具：同一套逻辑双读两个现场，报告是否一致。

用法：
  kos_state_verify.py                    # 比较解析出的现场 vs 旧现场（逐字节 + 工具双读）
  kos_state_verify.py --json             # 机器可读输出
  kos_state_verify.py --home A --legacy B  # 显式指定两个根目录

比较两层：
1. 文件层：BOARD.md（KOS-ROLES-001/ 下）与 QUEUE.json 的 SHA-256 逐字节对比。
2. 工具层： kos_board.py show --json 在两个根上各跑一次，比较规范化 JSON 输出。
   （证明「同一份命令在两条路径上读出相同内容」——迁移计划 Step 1 的验收判据。）

退出码：0 一致；1 有差异；2 环境/IO 错误（文件缺失等）。本工具只读，不写任何位置。
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys

SCRIPTS_DIR = os.path.dirname(os.path.abspath(__file__))

# 要比对的文件，相对现场根（旧现场与新现场布局相同）。
STATE_FILES = (
    ("KOS-ROLES-001/BOARD.md", "工牌看板"),
    ("QUEUE.json", "任务队列"),
    ("CURRENT.json", "当前任务指针"),
    ("RECORDS.json", "战绩与军衔"),
)


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def compare_files(home_a, home_b):
    """逐字节比较两个现场的状态文件。返回 (checks, identical)。"""
    checks = []
    identical = True
    for rel, label in STATE_FILES:
        pa = os.path.join(home_a, rel)
        pb = os.path.join(home_b, rel)
        ea, eb = os.path.exists(pa), os.path.exists(pb)
        if not ea and not eb:
            checks.append({"file": rel, "label": label, "status": "absent_both"})
            continue
        if ea != eb:
            identical = False
            checks.append({"file": rel, "label": label, "status": "missing_one_side",
                           "exists_in": home_a if ea else home_b})
            continue
        ha, hb = sha256_of(pa), sha256_of(pb)
        same = ha == hb
        identical = identical and same
        checks.append({"file": rel, "label": label, "status": "identical" if same else "differ",
                       "sha256_a": ha, "sha256_b": hb})
    return checks, identical


def normalized_board_json(home):
    """在指定现场根上跑 kos_board.py show --json，返回规范化后的 JSON 对象。"""
    proc = subprocess.run(
        [sys.executable, os.path.join(SCRIPTS_DIR, "kos_board.py"), "show", "--json",
         "--work-dir", home],
        capture_output=True, text=True, check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError("kos_board.py show --json failed on %s: %s" % (home, proc.stderr.strip()))
    return json.loads(proc.stdout)


def compare_tool_reads(home_a, home_b):
    """同一工具在两个根上各读一次，比较规范化 JSON。

    排除读取路径和生成时间：它们描述本次读取，而非现场状态。
    """
    a = normalized_board_json(home_a)
    b = normalized_board_json(home_b)
    for key in ("work_dir", "generated_at"):
        a.pop(key, None)
        b.pop(key, None)
    return {"tool": "kos_board.py show --json", "identical": a == b, "output_a": a, "output_b": b}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--home", default=None,
                        help="新现场根（默认 KOS_STATE_HOME，未设则 ~/.kos）；"
                             "按看板根归一：~/.kos → ~/.kos/kanban，~/.kos/kanban 不套娃")
    parser.add_argument("--legacy", default=None,
                        help="旧现场根（默认 KOS_WORK_DIR，未设则 ~/.kos-work/Universe-Keyboard）")
    parser.add_argument("--json", action="store_true", help="机器可读输出")
    args = parser.parse_args(argv)

    import kos_state_home

    # 现场根 → 看板根：用共享解析器 kos_state_home.resolve_board_root 归一，
    # 不再各自拼 "kanban" 子目录（否则各工具对同一 env 会读出不同的看板）。
    # 归一结果与 KOSBar 一致：~/.kos → ~/.kos/kanban；~/.kos/kanban → 不套娃。
    # 显式 --home 现在也走同一个归一器：传现场根（~/.kos）或看板根
    # （~/.kos/kanban）都落到同一处；非看板布局原值透传，既有测试不受影响。
    if args.home:
        home_a = kos_state_home.resolve_board_root(os.path.expanduser(args.home))
    else:
        state_home = os.environ.get("KOS_STATE_HOME") or kos_state_home.NEW_STATE_HOME
        home_a = kos_state_home.resolve_board_root(state_home)
    if args.legacy:
        home_b = os.path.expanduser(args.legacy)
    else:
        # 旧现场的 kanban 文件直接在旧根上（无 kanban/ 子目录）。
        env_no_state = {k: v for k, v in os.environ.items() if k != "KOS_STATE_HOME"}
        home_b = kos_state_home.resolve(explicit=None, env=env_no_state)

    if home_a == home_b:
        print("ERROR: 两个现场根相同（%s），无从比较" % home_a, file=sys.stderr)
        return 2
    if not os.path.isdir(home_a):
        print("ERROR: 新现场根不存在：%s" % home_a, file=sys.stderr)
        return 2

    try:
        checks, files_identical = compare_files(home_a, home_b)
        tool = compare_tool_reads(home_a, home_b)
    except (OSError, RuntimeError, ValueError) as exc:
        print("ERROR: %s" % exc, file=sys.stderr)
        return 2

    result = {
        "home": home_a,
        "legacy": home_b,
        "files_identical": files_identical,
        "file_checks": checks,
        "tool_read_identical": tool["identical"],
        "tool": {"name": tool["tool"], "identical": tool["identical"]},
    }
    result["identical"] = files_identical and tool["identical"]

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print("新现场 : %s" % result["home"])
        print("旧现场 : %s" % result["legacy"])
        print("")
        for c in checks:
            if c["status"] == "absent_both":
                print("  [两侧均无] %s（%s）" % (c["file"], c["label"]))
            elif c["status"] == "missing_one_side":
                print("  [缺失一侧] %s（%s）仅存在于 %s" % (c["file"], c["label"], c["exists_in"]))
            elif c["status"] == "identical":
                print("  [一致]     %s（%s）" % (c["file"], c["label"]))
            else:
                print("  [不同]     %s（%s）" % (c["file"], c["label"]))
        print("")
        print("工具双读（%s）：%s" % (
            tool["tool"], "一致" if tool["identical"] else "不一致"))
        print("结论：%s" % ("两个现场内容完全一致 ✅" if result["identical"] else "存在差异 ❌"))
    return 0 if result["identical"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
