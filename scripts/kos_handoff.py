#!/usr/bin/env python3
"""kos_handoff.py — kit-side handoff renderer (KOS-KIT-MIGRATION-531 batch 1).

Offline, read-only renderer that converges on the pinned product contract for
the `dispatch` surface. It prints the 7-line task dispatch block without an
outer fence:

    任务：<task-name>
    角色：<role>
    包路径：<packet-path>
    SHA-256：<measured packet sha256>
    授权，直接执行
    领取：... (claim footer, real-name claim, no proxy claim)
    终态报告落盘后立即本人交牌：... (release footer, self-release last)

No board, CURRENT, network, or repository state is touched.
"""
import argparse
import hashlib
import json
import os
import sys

BADGE_FIRST_CLAIM_HINT = (
    "领取：本人原子领岗——python3 tools/kos-board.py"
    " claim --role <角色行的成员表角色> --task {task}；实名领取，禁止代领。"
)
BADGE_FIRST_RELEASE_HINT = (
    "终态报告落盘后立即本人交牌：python3 tools/kos-board.py"
    " set <领到的实名> idle {task}；即使报告要转 Quality 复核或"
    "下一步另有安排，也必须先交牌——Quality/后续步骤另行领牌，PM 不代收。"
)


def fail(message):
    print("STOPPED: %s" % message, file=sys.stderr)
    sys.exit(2)


def format_dispatch_block(task_name, role, packet_path, sha256):
    return "\n".join([
        "任务：%s" % task_name,
        "角色：%s" % role,
        "包路径：%s" % packet_path,
        "SHA-256：%s" % sha256,
        "授权，直接执行",
        BADGE_FIRST_CLAIM_HINT.format(task=task_name),
        BADGE_FIRST_RELEASE_HINT.format(task=task_name),
    ])


def cmd_dispatch(args):
    task_name = (args.task_name or "").strip()
    role = (args.role or "").strip()
    packet = args.packet
    if not task_name:
        fail("dispatch requires a non-empty --task-name")
    if not role:
        fail("dispatch requires a non-empty --role")
    if not packet or not os.path.isfile(packet):
        fail("dispatch packet not found: %r" % (packet,))
    with open(packet, "rb") as fh:
        digest = hashlib.sha256(fh.read()).hexdigest()
    print(format_dispatch_block(task_name, role, packet, digest))
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(prog="kos_handoff.py")
    sub = parser.add_subparsers(dest="cmd")
    p_dispatch = sub.add_parser("dispatch", help="print the unified 7-line dispatch block")
    p_dispatch.add_argument("--packet", required=True)
    p_dispatch.add_argument("--role", required=True)
    p_dispatch.add_argument("--task-name", required=True)
    p_dispatch.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    if args.cmd == "dispatch":
        if getattr(args, "json", False):
            # JSON mode is not part of the dispatch block surface; reject it
            # explicitly rather than emitting a second, divergent format.
            fail("dispatch does not support --json")
        return cmd_dispatch(args)
    parser.print_usage(sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
