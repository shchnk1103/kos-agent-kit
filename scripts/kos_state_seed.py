#!/usr/bin/env python3
"""KOS-HOME-MIGRATION-001 Step 2 前置：把旧现场的「运行态文件」补齐到新现场。

为什么需要它
------------
Step 1 只复制了看板（KOS-ROLES-001/BOARD.md + 角色卡）和 QUEUE.json。切到新现场
之后，其它运行态文件在新现场是不存在的，而工具对缺失文件的行为各不相同：

* ``REPORT_ACK.json`` 缺失 → 已销账的 2799 条记录消失，报告会被当成「没销过账」；
* ``SUGGESTIONS.json`` 缺失 → 观察与改进意见的重复计数从 0 开始，第三次自动
  立项的判断失效；
* ``PARALLEL_LIMIT.json`` 缺失 → 并行上限回落到代码默认值，（PM 调过的）8 变 4；
* ``PRIORITY.md`` / ``QUEUE-LOG.md`` 缺失 → 队列视图与历史断档。

所以 Step 2 的验收条件之一是：新现场这些文件与旧现场**逐字节一致**，然后写入方
才允许切换。

行为约定（全部为了可回滚、不可破坏）
------------------------------------
1. **只补缺**：目标文件已存在就绝不覆盖；内容不同一律报 ``differ`` 并以退出码 1
   结束，由人决定谁是对的。
2. **不删任何东西**：源现场只读，结束时不留下任何副本或临时文件。
3. 复制后立刻回读 SHA-256，与源不一致算失败（退出码 2），不静默当成功。
4. 默认 dry-run：只打印计划；``--apply`` 才真正复制。重复执行同样安全（幂等）。

用法
----
::

    # 看计划（默认，不写文件）
    python3 kos_state_seed.py --home ~/.kos --from ~/.kos-work/Universe-Keyboard
    # 真复制
    python3 kos_state_seed.py --home ~/.kos --from ~/.kos-work/Universe-Keyboard --apply
    # 机器可读
    python3 kos_state_seed.py --json

    --home 省略时用 KOS_STATE_HOME（未设则 ~/.kos），并归一成看板根；
    --from 省略时用 KOS_WORK_DIR（未设则旧默认 ~/.kos-work/Universe-Keyboard）。

退出码：0 = 已一致 / 补齐成功；1 = 有冲突或复制失败；2 = 参数或 IO 错误。
"""
import argparse
import hashlib
import json
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import kos_state_home  # noqa: E402

# 要补齐的运行态文件，相对**看板根**。
# 顺序按「缺了最疼」排：销账台账 → 并行上限 → 意见库 → 队列视图/历史 → 战绩。
STATE_FILES = (
    ("REPORT_ACK.json", "销账冻结台账（报告 ack 记录）"),
    ("PARALLEL_LIMIT.json", "并行上限"),
    ("SUGGESTIONS.json", "观察与改进意见库"),
    ("PRIORITY.md", "队列视图（kos_q 生成物）"),
    ("QUEUE-LOG.md", "队列历史（append-only）"),
    ("RECORDS.json", "战绩与军衔"),
)


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def plan(target_root, source_root):
    """逐个文件判断状态，不写任何东西。

    返回 (entries, needs_apply, has_conflict)。每个 entry 形如::

        {"file": "SUGGESTIONS.json", "label": "...",
         "status": "pending" | "identical" | "differ" | "absent_both" | "target_only",
         "source_sha256": ..., "target_sha256": ...}
    """
    entries = []
    needs_apply = False
    has_conflict = False
    for rel, label in STATE_FILES:
        src = os.path.join(source_root, rel)
        dst = os.path.join(target_root, rel)
        entry = {"file": rel, "label": label, "source": src, "target": dst}
        src_exists, dst_exists = os.path.exists(src), os.path.exists(dst)
        if not src_exists and not dst_exists:
            entry["status"] = "absent_both"
        elif not src_exists:
            # 新现场已经有了、旧现场没有：多半是已经切过去了，不用管。
            entry["status"] = "target_only"
            entry["target_sha256"] = sha256_of(dst)
        elif not dst_exists:
            entry["status"] = "pending"
            entry["source_sha256"] = sha256_of(src)
            needs_apply = True
        else:
            src_hash, dst_hash = sha256_of(src), sha256_of(dst)
            entry["source_sha256"], entry["target_sha256"] = src_hash, dst_hash
            if src_hash == dst_hash:
                entry["status"] = "identical"
            else:
                entry["status"] = "differ"
                has_conflict = True
        entries.append(entry)
    return entries, needs_apply, has_conflict


def apply_pending(entries):
    """复制 plan 里 pending 的文件，并回读校验。返回失败列表。"""
    failures = []
    for e in entries:
        if e["status"] != "pending":
            continue
        os.makedirs(os.path.dirname(e["target"]), exist_ok=True)
        # copy2 保留 mtime：报告/台账的「多久没动」判断依赖它。
        shutil.copy2(e["source"], e["target"])
        after = sha256_of(e["target"])
        if after != e["source_sha256"]:
            failures.append({"file": e["file"], "reason": "sha256 mismatch after copy",
                             "source": e["source_sha256"], "target": after})
        else:
            e["status"] = "copied"
            e["target_sha256"] = after
    return failures


def render(entries, target_root, source_root, applied):
    lines = [
        "target: %s" % target_root,
        "source: %s" % source_root,
        "mode  : %s" % ("apply" if applied else "dry-run"),
        "",
    ]
    for e in entries:
        extra = ""
        if e["status"] == "differ":
            extra = "  (source %s… / target %s…)" % (
                e["source_sha256"][:12], e["target_sha256"][:12])
        lines.append("%-20s %-12s %s%s" % (e["file"], e["status"], e["label"], extra))
    counts = {}
    for e in entries:
        counts[e["status"]] = counts.get(e["status"], 0) + 1
    lines.append("")
    lines.append("summary: " + ", ".join("%s=%d" % kv for kv in sorted(counts.items())))
    return "\n".join(lines)


def resolve_roots(args):
    """解析目标/源根，并各自归一成看板根。"""
    if args.home:
        target = kos_state_home.resolve_board_root(args.home)
    else:
        state_home = os.environ.get("KOS_STATE_HOME") or kos_state_home.NEW_STATE_HOME
        target = kos_state_home.resolve_board_root(state_home)
    if args.source:
        source = kos_state_home.resolve_board_root(args.source)
    else:
        env_no_state = {k: v for k, v in os.environ.items() if k != "KOS_STATE_HOME"}
        source = kos_state_home.resolve(env=env_no_state)
    return target, source


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="补齐新现场的运行态文件（只补缺、不覆盖、不删除）")
    parser.add_argument("--home", default=None,
                        help="新现场（现场根或看板根皆可；默认 KOS_STATE_HOME，未设则 ~/.kos）")
    parser.add_argument("--from", dest="source", default=None,
                        help="旧现场（现场根或看板根皆可；默认 KOS_WORK_DIR，未设则旧默认）")
    parser.add_argument("--apply", action="store_true", help="真正复制（默认只打印计划）")
    parser.add_argument("--json", action="store_true", help="机器可读输出")
    args = parser.parse_args(argv)

    target, source = resolve_roots(args)
    if target == source:
        print("ERROR: 目标与源是同一个目录（%s），无从补齐" % target, file=sys.stderr)
        return 2
    if not os.path.isdir(source):
        # 源不存在时明确报错：把「没有旧现场」当成「全部已一致」会骗人。
        print("ERROR: 源现场不存在：%s" % source, file=sys.stderr)
        return 2
    if not os.path.isdir(target):
        print("ERROR: 目标现场不存在：%s（本工具只补文件，不建现场）" % target,
              file=sys.stderr)
        return 2

    entries, needs_apply, has_conflict = plan(target, source)
    failures = []
    if args.apply and needs_apply:
        failures = apply_pending(entries)

    if args.json:
        print(json.dumps({
            "target": target,
            "source": source,
            "applied": bool(args.apply),
            "entries": entries,
            "failures": failures,
        }, ensure_ascii=False, indent=2))
    else:
        print(render(entries, target, source, bool(args.apply)))
        for f in failures:
            print("FAIL: %s — %s" % (f["file"], f["reason"]), file=sys.stderr)

    if failures:
        return 2
    if has_conflict:
        # 冲突不自动解决：两份文件谁是权威只有人能定。
        print("CONFLICT: 存在内容不同的同名文件，未覆盖任何一份；请人工确认。",
              file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
