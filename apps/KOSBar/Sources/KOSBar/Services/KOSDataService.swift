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
    func releasePlate(name: String, task: String) async -> Bool {
        guard let kitRoot = settings.resolvedKitRoot() else { return false }
        let args = ["\(kitRoot)/scripts/kos_board.py", "set", name, "idle", task,
                    "--keep-done", "--work-dir", settings.expandedWorkDir]
        let (stdout, stderr, timedOut) = await runScript(arguments: args)
        _ = stdout
        return !timedOut && stderr.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty
    }

    // MARK: - 子进程

    /// 返回 (stdout, stderr, timedOut)。在派生队列上阻塞执行，watchdog 超时 terminate。
    private func runScript(arguments: [String], timeout: TimeInterval = KOSDataService.timeoutSeconds) async -> (stdout: String, stderr: String, timedOut: Bool) {
        let pythonPath = settings.pythonPath
        return await withCheckedContinuation { continuation in
            queue.async {
                let outPipe = Pipe()
                let errPipe = Pipe()
                let process = Process()
                process.executableURL = URL(fileURLWithPath: pythonPath)
                process.arguments = arguments
                process.standardOutput = outPipe
                process.standardError = errPipe

                let semaphore = DispatchSemaphore(value: 0)
                process.terminationHandler = { _ in semaphore.signal() }
                do {
                    try process.run()
                } catch {
                    continuation.resume(returning: ("", "启动失败：\(error.localizedDescription)", false))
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
                continuation.resume(returning: (stdout, stderr, timedOut))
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
