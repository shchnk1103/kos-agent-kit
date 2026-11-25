import Foundation

/// 变化监听：DispatchSource vnode 监听 BOARD.md 与活跃任务 reports/ 目录，
/// 300ms 防抖合并触发，叠加 30s 定时兜底轮询（防漏报 vnode 事件）。
final class WatchService {
    var onChange: (() -> Void)?

    private var sources: [DispatchSourceFileSystemObject] = []
    private var fallbackTimer: DispatchSourceTimer?
    private let debounceQueue = DispatchQueue(label: "dev.kos.KOSBar.watch", qos: .utility)
    private var debounceWork: DispatchWorkItem?
    private static let debounceInterval: TimeInterval = 0.3
    private static let fallbackInterval: TimeInterval = 30

    /// 开始监听。每次成功刷新后由 AppModel 重建订阅（活跃任务集合变化时）。
    func start(workDir: String, reportDirs: [String]) {
        stop()
        var paths: [String] = [workDir + "/KOS-ROLES-001/BOARD.md"]
        paths += reportDirs
        for path in paths where FileManager.default.fileExists(atPath: path) {
            let fd = open(path, O_EVTONLY)
            guard fd >= 0 else { continue }
            let source = DispatchSource.makeFileSystemObjectSource(
                fileDescriptor: fd,
                eventMask: [.write, .delete, .rename, .extend],
                queue: debounceQueue
            )
            source.setEventHandler { [weak self] in
                self?.scheduleDebounced()
            }
            source.setCancelHandler { close(fd) }
            source.resume()
            sources.append(source)
        }
        let timer = DispatchSource.makeTimerSource(queue: debounceQueue)
        timer.schedule(deadline: .now() + Self.fallbackInterval, repeating: Self.fallbackInterval)
        timer.setEventHandler { [weak self] in
            self?.scheduleDebounced()
        }
        timer.resume()
        fallbackTimer = timer
    }

    func stop() {
        sources.forEach { $0.cancel() }
        sources.removeAll()
        fallbackTimer?.cancel()
        fallbackTimer = nil
        debounceWork?.cancel()
        debounceWork = nil
    }

    private func scheduleDebounced() {
        debounceWork?.cancel()
        let work = DispatchWorkItem { [weak self] in
            DispatchQueue.main.async { self?.onChange?() }
        }
        debounceWork = work
        debounceQueue.asyncAfter(deadline: .now() + Self.debounceInterval, execute: work)
    }

    deinit {
        stop()
    }
}
