#!/usr/bin/env python3
"""KOS 现场根目录解析（KOS-HOME-MIGRATION-001 Step 1）：集中定义「活动 KOS 现场」在哪。

## 解析顺序（唯一权威出处）

1. 显式参数（``--work-dir`` / ``--root``）——调用者点名时最高优先。
2. 环境变量 ``KOS_STATE_HOME``——Step 2 切换现场时设置（如 ``export KOS_STATE_HOME=~/.kos``）。
3. 环境变量 ``KOS_WORK_DIR``——既有 per-project 变量，语义保持不变。
4. 旧默认 ``~/.kos-work/Universe-Keyboard``——迁移完成（Step 4 观察期结束）前一直保留。

该模块只做**路径解析**：不创建目录，不切换写入位置，不复制文件。
写入方何时切到新现场由后续步骤决定；在那之前旧路径仍是唯一被写入的位置。

注意：``KOS_HOME`` 是另一个既有变量（任务工作区根 ``~/.kos-work``，见
``new_task_dir.sh`` / ``kos_q.py``），与本模块的现场根语义不同，不要混用。
"""
import os

# 旧默认现场（legacy）。迁移期间一直保留；Step 4 封存后才考虑移除。
LEGACY_STATE_HOME = "~/.kos-work/Universe-Keyboard"

# 新现场根（migration target）。
NEW_STATE_HOME = "~/.kos"

# 解析顺序文档化于此；修改任何工具的回落链时必须同步本文件。
RESOLUTION_ORDER = (
    "1. explicit --work-dir/--root argument",
    "2. env KOS_STATE_HOME",
    "3. env KOS_WORK_DIR",
    "4. legacy default ~/.kos-work/Universe-Keyboard",
)


def resolve(explicit=None, env=None, verify_env_dir=False):
    """按上述顺序解析现场根，返回展开后的绝对路径（str）。

    ``explicit``：显式参数值（可为 None）。
    ``env``：环境字典（默认 os.environ，便于测试注入）。
    ``verify_env_dir``：路径来自 KOS_STATE_HOME 时校验目录存在（fail-closed）。
    显式参数与旧默认不校验，保持既有行为。
    """
    if env is None:
        env = os.environ
    raw = (
        explicit
        or env.get("KOS_STATE_HOME")
        or env.get("KOS_WORK_DIR")
        or LEGACY_STATE_HOME
    )
    expanded = os.path.expanduser(raw)
    if verify_env_dir and explicit is None and env.get("KOS_STATE_HOME"):
        require_existing_dir(expanded)
    return expanded


def require_existing_dir(path):
    """校验目录存在且是目录；不存在时抛 FileNotFoundError（明确报错，不静默创建/回落）。

    用于 env 指向不存在的目录这一 fail-closed 场景。
    """
    expanded = os.path.expanduser(path)
    if not os.path.isdir(expanded):
        raise FileNotFoundError(
            "KOS_STATE_HOME points at a nonexistent directory: %s "
            "(refusing to create or silently fall back; set it to an existing "
            "state home or unset it to use the legacy path)" % expanded
        )
    return expanded
