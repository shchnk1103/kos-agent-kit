#!/usr/bin/env python3
"""KOS 现场根目录解析（KOS-HOME-MIGRATION-001 Step 1/2）：集中定义「活动 KOS 现场」在哪。

## 解析顺序（唯一权威出处）

1. 显式参数（``--work-dir`` / ``--root``）——调用者点名时最高优先。
2. 环境变量 ``KOS_STATE_HOME``——Step 2 切换现场时设置（如 ``export KOS_STATE_HOME=~/.kos``）。
3. 环境变量 ``KOS_WORK_DIR``——既有 per-project 变量，角色不变（仍在 ``KOS_STATE_HOME`` 之后）。
4. 旧默认 ``~/.kos-work/Universe-Keyboard``——迁移完成（Step 4 观察期结束）前一直保留。

## 「现场根」与「看板根」

``KOS_STATE_HOME`` 指的是**现场根**；真正放着工牌看板的是**看板根**。真实布局：

- 新现场：看板在 ``<现场根>/kanban/KOS-ROLES-001/BOARD.md``；
- 旧现场：看板直接在 ``<现场根>/KOS-ROLES-001/BOARD.md``。

env 值若不归一，工具就会拿「现场根」直接找看板文件，读到**空看板**（文件不在那儿）。
因此 env 分支必须先经 :func:`resolve_board_root` 归一成看板根。

归一规则与 KOSBar（``apps/KOSBar/Sources/KOSBar/Services/SettingsStore.swift`` 的
``resolveKanbanDir``，PR #90 落地）**逐条一致**：

- ``<值>/KOS-ROLES-001/BOARD.md`` 存在 → ``<值>`` 本身即看板根，原样返回；
- ``<值>/kanban/KOS-ROLES-001/BOARD.md`` 存在 → ``<值>/kanban``；
- 两者都不存在 → ``<值>`` 原值透传（fail-closed：不回落旧默认、不被自动发现顶掉）。

归一只在 **env 分支**生效：显式参数（调用者点名了目录）与旧默认（迁移前既有行为）都
**不做**归一，保证「无 env 时行为与今天逐字相同」。显式参数不归一也与 KOSBar 的
「显式 UserDefaults 优先」一致。

该模块只做**路径解析**：不创建目录，不切换写入位置，不复制文件。
写入方何时切到新现场由后续步骤决定；在那之前旧路径仍是唯一被写入的位置。

注意：``KOS_HOME`` 是另一个既有变量（任务工作区根 ``~/.kos-work``，见
``new_task_dir.sh`` / ``kos_q.py``），与本模块的现场根语义不同，不要混用。
任务目录（``<TASK>/reports/...``）的根由 :func:`task_workspace` 单独解析：
Step 2 只迁运行态，任务目录留在旧现场，两块根不能混成一个。
"""
import os

# 旧默认现场（legacy）。迁移期间一直保留；Step 4 封存后才考虑移除。
LEGACY_STATE_HOME = "~/.kos-work/Universe-Keyboard"

# 新现场根（migration target）。
NEW_STATE_HOME = "~/.kos"

# 看板标记文件（相对「看板根」）：含它的目录才算看板根。
ROLES_SUBDIR = "KOS-ROLES-001"
BOARD_MARKER = os.path.join(ROLES_SUBDIR, "BOARD.md")

# 看板根候选子目录：新现场布局为 <现场根>/kanban/KOS-ROLES-001/BOARD.md。
KANBAN_SUBDIR = "kanban"

# 解析顺序文档化于此；修改任何工具的回落链时必须同步本文件。
RESOLUTION_ORDER = (
    "1. explicit --work-dir/--root argument",
    "2. env KOS_STATE_HOME",
    "3. env KOS_WORK_DIR",
    "4. legacy default ~/.kos-work/Universe-Keyboard",
)

# 看板根归一规则（与 KOSBar 的 resolveKanbanDir 一一对应）。
BOARD_ROOT_ORDER = (
    "1. <value>/KOS-ROLES-001/BOARD.md exists -> <value>",
    "2. <value>/kanban/KOS-ROLES-001/BOARD.md exists -> <value>/kanban",
    "3. neither exists -> <value> (passthrough, fail-closed, no fallback)",
)

# 任务工作区根用的环境变量：沿用 KOS_HOME 的旧语义（~/.kos-work，任务目录所在处），
# 与 KOS_STATE_HOME 不是一回事（见模块 docstring 末段）。
TASK_WORKSPACE_ENV = "KOS_HOME"


def resolve(explicit=None, env=None, verify_env_dir=False):
    """按上述顺序解析现场根，返回展开后的绝对路径（str）。

    ``explicit``：显式参数值（可为 None）。
    ``env``：环境字典（默认 os.environ，便于测试注入）。
    ``verify_env_dir``：路径来自 KOS_STATE_HOME 时校验目录存在（fail-closed）。
    显式参数与旧默认不校验，保持既有行为。

    env 分支额外做「现场根 → 看板根」归一（见 :func:`resolve_board_root`）；
    显式参数与旧默认不归一。
    """
    if env is None:
        env = os.environ

    if explicit:
        # 显式参数优先，且不归一：调用者点名了具体目录，就按他说的读
        # （与 KOSBar 的「显式 UserDefaults 优先」一致）。
        return os.path.expanduser(explicit)

    state_home = env.get("KOS_STATE_HOME")
    if state_home:
        expanded = os.path.expanduser(state_home)
        if verify_env_dir:
            # fail-closed：env 指向不存在的目录时明确报错，不静默创建、不回落旧默认。
            require_existing_dir(expanded)
        return resolve_board_root(expanded)

    work_dir = env.get("KOS_WORK_DIR")
    if work_dir:
        # KOSBar 对两个 env 都做看板根归一（SettingsStore.swift resolveInitialWorkDir），
        # Python 侧保持一致；无标记文件时归一不改变结果，旧行为不变。
        return resolve_board_root(os.path.expanduser(work_dir))

    # 旧默认不归一：无 env 时行为与今天逐字相同。
    return os.path.expanduser(LEGACY_STATE_HOME)


def resolve_board_root(value, file_exists=None):
    """把「现场根」归一成「看板根」；与 KOSBar 的 ``resolveKanbanDir`` 逐条一致。

    ``value``：现场根路径（可含 ``~``）。
    ``file_exists``：判定路径是否存在的回调（默认 ``os.path.exists``；单测可注入）。

    规则（见 :data:`BOARD_ROOT_ORDER`）：

    1. ``<值>/KOS-ROLES-001/BOARD.md`` 存在 → ``<值>`` 本身即看板根，原样返回；
    2. ``<值>/kanban/KOS-ROLES-001/BOARD.md`` 存在 → 看板根是 ``<值>/kanban``；
    3. 两者都不存在 → ``<值>`` 原值透传：不回落旧默认、不被自动发现顶掉，
       由上层（``require_existing_dir`` 或工具自身的有效性检查）明确报错。

    Python 侧统一返回展开后的绝对路径；KOSBar 保留 env 值的书写风格
    （如 ``~/.kos/kanban``）供设置界面显示，两边指向同一个目录。

    纯函数：只读文件系统，不创建目录、不写任何文件。
    """
    if file_exists is None:
        file_exists = os.path.exists
    expanded = os.path.expanduser(value)
    if file_exists(os.path.join(expanded, BOARD_MARKER)):
        return expanded
    kanban_root = os.path.join(expanded, KANBAN_SUBDIR)
    if file_exists(os.path.join(kanban_root, BOARD_MARKER)):
        return kanban_root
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


def task_workspace(state_root, env=None):
    """任务工作区根：``<根>/<TASK-ID>/reports/...`` 所在的那个目录。

    为什么单独一个函数：Step 2 只迁**运行态**（看板/队列/台账），任务目录
    （报告、构建产物）留在旧现场直到 Step 3。两块根一旦混成一个，切到新现场
    后报告扫描就会去看 ``~/.kos/kanban/<TASK>/reports``，一条都看不见——
    看板还显示「工作中」，实际上永远不会被销账。键盘仓的 ``kos-board.py``
    （KOS-STATE-HOME-BOARD-001）已经按这个语义实现，这里照搬，避免两仓分叉。

    解析顺序：

    1. ``KOS_HOME``——沿用旧语义（任务工作区根），显式给了就听它的；
    2. 设了 ``KOS_STATE_HOME`` 或 ``KOS_WORK_DIR``（迁移进行中）→ 旧默认
       ``~/.kos-work/Universe-Keyboard``：任务目录尚未迁移；
    3. 都没有 env → 就是已解析的现场根 ``state_root``，也就是「今天的」行为
       （旧默认下两者本来就同一个目录）。

    纯函数：只读环境变量，不碰文件系统。
    """
    if env is None:
        env = os.environ
    kos_home = env.get(TASK_WORKSPACE_ENV)
    if kos_home:
        return os.path.expanduser(kos_home)
    if env.get("KOS_STATE_HOME") or env.get("KOS_WORK_DIR"):
        return os.path.expanduser(LEGACY_STATE_HOME)
    return state_root
