import Foundation

/// 子进程调用 kos_pm_poll.py / kos_board.py（10s 超时保护 + 派生队列阻塞执行；
/// single-flight 防堆积由 AppModel 的 inFlight 标记保证）。
final class KOSDataService {
    struct Outcome {
        var poll: PollSnapshot?
        var board: BoardSnapshot?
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
    func fetchNow() async -> Outcome {
        guard let kitRoot = settings.resolvedKitRoot() else {
            return Outcome(poll: nil, board: nil,
                           errorText: "未找到 kos-agent-kit 根目录（需含 scripts/kos_pm_poll.py）。请在「设置」中手工指定 kit 根路径。",
                           timedOut: false)
        }
        guard FileManager.default.fileExists(atPath: settings.pythonPath) else {
            return Outcome(poll: nil, board: nil,
                           errorText: "python3 不存在：\(settings.pythonPath)。请在「设置」中修正 python3 路径。",
                           timedOut: false)
        }
        let workDir = settings.expandedWorkDir
        let pollArgs = ["\(kitRoot)/scripts/kos_pm_poll.py", "--json",
                        "--work-dir", workDir, "--minutes", String(settings.minutes), "--target", String(settings.target)]
        let boardArgs = ["\(kitRoot)/scripts/kos_board.py", "show", "--json", "--work-dir", workDir]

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
            return Outcome(poll: nil, board: nil,
                           errorText: errorParts.isEmpty ? "数据拉取失败（无输出）" : errorParts.joined(separator: "\n"),
                           timedOut: timedOut)
        }
        return Outcome(poll: poll, board: board,
                       errorText: errorParts.isEmpty ? nil : errorParts.joined(separator: "\n"),
                       timedOut: timedOut)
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
