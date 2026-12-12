import Foundation
import AppKit

/// 子进程调用 kos_pm_poll.py / kos_board.py（10s 超时保护 + 派生队列阻塞执行；
/// single-flight 防堆积由 AppModel 的 inFlight 标记保证）。
final class KOSDataService {
    struct Outcome {
        var poll: PollSnapshot?
        var board: BoardSnapshot?
        /// O124：QUEUE.json 快照（缺失/空/损坏一律空态）。
        var queue: QueueSnapshot = .empty
        var errorText: String?
        var timedOut: Bool

        var succeeded: Bool { poll != nil || board != nil }
    }

    static let timeoutSeconds: TimeInterval = 10

    /// 释放牌子的结果：成功与否 + 失败时的 stderr/stdout 摘要（供 UI 展示）。
    struct ReleaseResult {
        let succeeded: Bool
        let detail: String?
    }

    /// KOS-BAR-POLISH-001：判成功只看子进程退出码——`exitStatus == 0 && !timedOut`。
    /// 退出码 0 但 stderr 有提示仍算成功（提示不等于失败）；spawn 失败时
    /// exitStatus 为 nil，一律失败。
    static func releaseSucceeded(timedOut: Bool, exitStatus: Int32?) -> Bool {
        !timedOut && exitStatus == 0
    }

    /// KOS-BAR-POLISH-001：子进程运行打包进 .app 的数据脚本时不允许在
    /// `Contents/Resources/scripts/` 下生成 `__pycache__`（污染已签名 bundle）。
    static func childPythonEnvironment(base: [String: String] = ProcessInfo.processInfo.environment) -> [String: String] {
        base.merging(["PYTHONDONTWRITEBYTECODE": "1"]) { _, new in new }
    }

    private let queue = DispatchQueue(label: "dev.kos.KOSBar.data", qos: .userInitiated)
    private let settings: SettingsStore

    init(settings: SettingsStore) {
        self.settings = settings
    }

    /// 拉取 pm_poll 与 board 快照并解码；任一失败保留成功侧，全部失败进 error。
    /// O124：同时只读加载 QUEUE.json（零脚本调用，失败回空态）。
    ///
    /// KOS-HOME-MIGRATION-001（Step 2）：**看板根与任务根分开**——
    ///   看板根（board / QUEUE.json / roles 现场）→ 新现场（KOS_STATE_HOME）
    ///   任务根（任务工作区与 `<TASK-ID>/reports`）→ 迁移 Step 3 之前仍在旧根
    func fetchNow() async -> Outcome {
        let boardRoot = settings.expandedWorkDir
        let taskRoot = settings.expandedTaskRoot
        let queue = loadQueue(kanbanRoot: boardRoot, taskRoot: taskRoot)
        // O124-r2：workDir 有效性前置校验——脚本对无效 work-dir 仍退出码 0 并返回空数据，
        // 这里直接给出明确错误（state=.error 横幅），杜绝静默「无成员数据」。
        if !settings.isWorkDirValid() {
            let candidates = SettingsStore.discoverWorkDirs(kosWorkRoot: settings.kosWorkRoot)
            return Outcome(poll: nil, board: nil, queue: queue,
                           errorText: Self.workDirInvalidMessage(workDir: boardRoot, candidates: candidates),
                           timedOut: false)
        }
        guard let kitRoot = settings.resolvedKitRoot() else {
            return Outcome(poll: nil, board: nil, queue: queue,
                           errorText: "未找到 kos-agent-kit 根目录（需含 scripts/kos_pm_poll.py）。请在「设置」中手工指定 kit 根路径。",
                           timedOut: false)
        }
        guard FileManager.default.fileExists(atPath: settings.pythonPath) else {
            return Outcome(poll: nil, board: nil, queue: queue,
                           errorText: "python3 不存在：\(settings.pythonPath)。请在「设置」中修正 python3 路径。",
                           timedOut: false)
        }
        // KOS-HOME-MIGRATION-001：poll 用任务根（需要找 <TASK-ID>/reports），board 用看板根（读看板/QUEUE/roles）。
        let pollArgs = ["\(kitRoot)/scripts/kos_pm_poll.py", "--json",
                        "--work-dir", taskRoot, "--minutes", String(settings.minutes), "--target", String(settings.target)]
        let boardArgs = ["\(kitRoot)/scripts/kos_board.py", "show", "--json", "--work-dir", boardRoot]

        async let pollRaw = runScript(arguments: pollArgs)
        async let boardRaw = runScript(arguments: boardArgs)
        let (pollOut, boardOut) = await (pollRaw, boardRaw)

        var errorParts: [String] = []
        let timedOut = pollOut.timedOut || boardOut.timedOut

        var poll: PollSnapshot?
        if let data = pollOut.stdout.data(using: .utf8),
           let decoded = try? JSONDecoder().decode(PollSnapshot.self, from: data) {
            poll = decoded
        } else {
            errorParts.append("pm_poll 解码失败" + stderrHead(pollOut.stderr))
        }

        var board: BoardSnapshot?
        if let data = boardOut.stdout.data(using: .utf8),
           let decoded = try? JSONDecoder().decode(BoardSnapshot.self, from: data) {
            board = decoded
        } else {
            errorParts.append("board 解码失败" + stderrHead(boardOut.stderr))
        }

        if poll == nil && board == nil {
            if timedOut {
                errorParts.insert("子进程超时（> \(Int(Self.timeoutSeconds))s）", at: 0)
            }
            return Outcome(poll: nil, board: nil, queue: queue,
                           errorText: errorParts.isEmpty ? "数据拉取失败（无输出）" : errorParts.joined(separator: "\n"),
                           timedOut: timedOut)
        }
        // O124-r2：退出码 0 但「看板 members=0 且窗口内无报告」——实测为 work-dir 配错的典型形态
        // （脚本静默返回空数据）。不再静默空态，转为明确错误。
        if let board, Self.isEmptySnapshotSuspicious(boardMembers: board.members.count,
                                                     recentReportCount: poll?.recentReports.count) {
            return Outcome(poll: nil, board: nil, queue: queue,
                           errorText: Self.emptySnapshotMessage(workDir: boardRoot),
                           timedOut: timedOut)
        }
        return Outcome(poll: poll, board: board, queue: queue,
                       errorText: errorParts.isEmpty ? nil : errorParts.joined(separator: "\n"),
                       timedOut: timedOut)
    }

    // MARK: - O124-r2：明确报错（不再静默空态）

    /// workDir 无效（缺 KOS-ROLES-001/BOARD.md）时的错误文案：含当前路径、有效性标记与探测候选。
    static func workDirInvalidMessage(workDir: String, candidates: [String]) -> String {
        var lines = ["工作区目录不是有效 KOS 工作区（缺 \(SettingsStore.workDirMarker)）：\(workDir)"]
        if candidates.isEmpty {
            lines.append("未在 ~/.kos-work/ 下发现可用项目目录。请打开「设置」手工指定工作区路径。")
        } else {
            lines.append("自动探测到的候选（按最近活跃排序）：")
            for candidate in candidates.prefix(3) {
                lines.append("- \(candidate)")
            }
        }
        return lines.joined(separator: "\n")
    }

    /// 「退出码 0 但全空」可疑判定：members=0 且（无 poll 或窗口内无报告）。
    static func isEmptySnapshotSuspicious(boardMembers: Int, recentReportCount: Int?) -> Bool {
        boardMembers == 0 && (recentReportCount == nil || recentReportCount == 0)
    }

    /// 全空可疑时的错误文案（含 work-dir，便于定位配置错误）。
    static func emptySnapshotMessage(workDir: String) -> String {
        "看板数据为空（members=0 且窗口内无报告，脚本退出码 0）。工作区可能配置错误或看板/花名册格式变更：\(workDir)。请检查「设置」中的工作区路径。"
    }

    // MARK: - O124：QUEUE.json 只读加载（零脚本调用、零文件写入）

    /// QUEUE.json 查找顺序（注入 home 供单测）：
    /// 1 `~/QUEUE.json`（设计契约 ~/QUEUE.json）
    /// 2 `<kanban_root>/QUEUE.json`（kos_board.py 实际读取位置）
    /// 首个存在的文件生效；两者皆缺失 → 空态。
    ///
    /// KOS-HOME-MIGRATION-001：QUEUE.json 跟看板根走（board/roles 现场），与任务根无关。
    static func queueLookupPaths(kanbanRoot: String, home: String = NSHomeDirectory()) -> [String] {
        var paths = [home + "/QUEUE.json"]
        let expanded = (kanbanRoot as NSString).expandingTildeInPath
        if !expanded.isEmpty {
            paths.append(expanded + "/QUEUE.json")
        }
        return paths
    }

    /// 按查找顺序加载首个存在的 QUEUE.json（测试可注入路径列表）。
    /// - taskRoot：任务工作区根（传给 QueueSnapshot.load 用于豁免判定）。
    static func queueSnapshot(lookupPaths: [String], taskRoot: String) -> QueueSnapshot {
        for path in lookupPaths where FileManager.default.fileExists(atPath: path) {
            return QueueSnapshot.load(fromPath: path, taskRoot: taskRoot)
        }
        return .empty
    }

    /// 只读加载 QUEUE.json 快照：缺失/空/损坏一律空态，不报错、不写任何文件。
    /// - kanbanRoot：看板根（QUEUE.json 存放位置）。
    /// - taskRoot：任务工作区根（传给豁免判定）。
    func loadQueue(kanbanRoot: String, taskRoot: String, home: String = NSHomeDirectory()) -> QueueSnapshot {
        Self.queueSnapshot(lookupPaths: Self.queueLookupPaths(kanbanRoot: kanbanRoot, home: home),
                           taskRoot: taskRoot)
    }

    // MARK: - O124：调度摘要（纯只读 + NSPasteboard，零脚本调用、零文件写入）

    /// 成员行「复制调度信息」摘要：姓名/部门池/status/task/since（+ 备注）。
    static func dispatchSummaryText(for member: MemberRecord, poolName: String) -> String {
        [
            "姓名：\(member.name)",
            "部门池：\(poolName.isEmpty ? BoardSnapshot.ungroupedPoolName : poolName)",
            "状态：\(member.status.isEmpty ? "—" : member.status)",
            "任务：\(member.task.isEmpty ? "—" : member.task)",
            "挂牌：\(member.since.isEmpty ? "—" : member.since)",
            "备注：\(member.note.isEmpty ? "—" : member.note)",
        ].joined(separator: "\n")
    }

    /// 池行「复制调度信息」摘要：池名 + 忙/空闲汇总（全忙标注）+ 成员明细行。
    static func dispatchSummaryText(for pool: DepartmentPool) -> String {
        var lines = ["池：\(pool.name) · 忙 \(pool.busyCount)/\(pool.members.count) · 空闲 \(pool.idleCount)" +
                     (pool.isFullyBusy ? "（全忙）" : "")]
        for m in pool.members {
            lines.append("- \(m.name)｜\(m.status.isEmpty ? "—" : m.status)｜\(m.task.isEmpty ? "—" : m.task)｜\(m.since.isEmpty ? "—" : m.since)")
        }
        return lines.joined(separator: "\n")
    }

    /// 写入系统粘贴板（仅主线程调用）。
    @MainActor
    static func copyDispatchSummary(_ text: String) {
        NSPasteboard.general.clearContents()
        NSPasteboard.general.setString(text, forType: .string)
    }


    /// 唯一写路径：释放卡住的牌子（kos_board.py set <name> idle <task> --keep-done --work-dir <dir>）。
    /// KOS-BAR-POLISH-001：以 `terminationStatus == 0` 严格判成功；失败时附带
    /// stderr/stdout 摘要（退出码 0 但 stderr 有提示仍成功）。
    func releasePlate(name: String, task: String) async -> ReleaseResult {
        guard let kitRoot = settings.resolvedKitRoot() else {
            return ReleaseResult(succeeded: false, detail: "未找到 kos-agent-kit 根目录")
        }
        let args = ["\(kitRoot)/scripts/kos_board.py", "set", name, "idle", task,
                    "--keep-done", "--work-dir", settings.expandedWorkDir]
        let outcome = await runScript(arguments: args)
        if Self.releaseSucceeded(timedOut: outcome.timedOut, exitStatus: outcome.exitStatus) {
            return ReleaseResult(succeeded: true, detail: nil)
        }
        var parts: [String] = []
        if outcome.timedOut {
            parts.append("子进程超时（> \(Int(Self.timeoutSeconds))s）")
        } else if let exit = outcome.exitStatus {
            parts.append("退出码 \(exit)")
        } else {
            parts.append("启动失败")
        }
        let stderr = outcome.stderr.trimmingCharacters(in: .whitespacesAndNewlines)
        let stdout = outcome.stdout.trimmingCharacters(in: .whitespacesAndNewlines)
        if !stderr.isEmpty { parts.append("stderr：\n" + stderr) }
        if !stdout.isEmpty { parts.append("stdout：\n" + stdout) }
        return ReleaseResult(succeeded: false,
                             detail: parts.isEmpty ? nil : parts.joined(separator: "\n"))
    }

    // MARK: - 子进程

    struct ScriptOutcome {
        let stdout: String
        let stderr: String
        let timedOut: Bool
        /// 正常退出时为 terminationStatus；spawn 失败为 nil。
        let exitStatus: Int32?
    }

    /// 返回 ScriptOutcome。在派生队列上阻塞执行，watchdog 超时 terminate。
    /// KOS-BAR-POLISH-001：注入 PYTHONDONTWRITEBYTECODE=1 防 __pycache__ 污染 bundle。
    private func runScript(arguments: [String], timeout: TimeInterval = KOSDataService.timeoutSeconds) async -> ScriptOutcome {
        let pythonPath = settings.pythonPath
        let environment = Self.childPythonEnvironment()
        return await withCheckedContinuation { continuation in
            queue.async {
                let outPipe = Pipe()
                let errPipe = Pipe()
                let process = Process()
                process.executableURL = URL(fileURLWithPath: pythonPath)
                process.arguments = arguments
                process.environment = environment
                process.standardOutput = outPipe
                process.standardError = errPipe

                let semaphore = DispatchSemaphore(value: 0)
                process.terminationHandler = { _ in semaphore.signal() }
                do {
                    try process.run()
                } catch {
                    continuation.resume(returning: ScriptOutcome(
                        stdout: "", stderr: "启动失败：\(error.localizedDescription)",
                        timedOut: false, exitStatus: nil))
                    return
                }
                var timedOut = false
                if semaphore.wait(timeout: .now() + timeout) == .timedOut {
                    timedOut = true
                    process.terminate()
                    _ = semaphore.wait(timeout: .now() + 2)
                }
                let outData = outPipe.fileHandleForReading.readDataToEndOfFile()
                let errData = errPipe.fileHandleForReading.readDataToEndOfFile()
                let stdout = String(data: outData, encoding: .utf8) ?? ""
                let stderr = String(data: errData, encoding: .utf8) ?? ""
                let exitStatus: Int32? = timedOut ? nil : process.terminationStatus
                continuation.resume(returning: ScriptOutcome(
                    stdout: stdout, stderr: stderr, timedOut: timedOut, exitStatus: exitStatus))
            }
        }
    }

    private func stderrHead(_ stderr: String) -> String {
        let lines = stderr.trimmingCharacters(in: .whitespacesAndNewlines)
            .split(separator: "\n").prefix(3)
        guard !lines.isEmpty else { return "" }
        return "：\n" + lines.joined(separator: "\n")
    }
}
