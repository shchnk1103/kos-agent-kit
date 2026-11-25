import Foundation
import Combine

/// 设置持久化（UserDefaults）。App 不依赖 KOS_WORK_DIR 环境变量（Finder/Dock 启动不继承 shell 环境）。
final class SettingsStore: ObservableObject {
    private let defaults: UserDefaults

    @Published var workDir: String { didSet { defaults.set(workDir, forKey: Keys.workDir) } }
    @Published var kitRoot: String { didSet { defaults.set(kitRoot, forKey: Keys.kitRoot) } }
    @Published var pythonPath: String { didSet { defaults.set(pythonPath, forKey: Keys.pythonPath) } }
    @Published var minutes: Int { didSet { defaults.set(minutes, forKey: Keys.minutes) } }
    @Published var target: Int { didSet { defaults.set(target, forKey: Keys.target) } }

    private enum Keys {
        static let workDir = "kosbar.workDir"
        static let kitRoot = "kosbar.kitRoot"
        static let pythonPath = "kosbar.pythonPath"
        static let minutes = "kosbar.minutes"
        static let target = "kosbar.target"
    }

    init(defaults: UserDefaults = .standard) {
        self.defaults = defaults
        workDir = defaults.string(forKey: Keys.workDir) ?? "~/.kos-work/Universe-Keyboard"
        kitRoot = defaults.string(forKey: Keys.kitRoot) ?? ""
        pythonPath = defaults.string(forKey: Keys.pythonPath) ?? "/usr/bin/python3"
        minutes = defaults.object(forKey: Keys.minutes) as? Int ?? 20
        target = defaults.object(forKey: Keys.target) as? Int ?? 4
    }

    var expandedWorkDir: String {
        (workDir as NSString).expandingTildeInPath
    }

    /// kit 根路径解析（设计稿 §3.1）：手工设置 → 可执行文件向上找 scripts/kos_pm_poll.py → nil（error 态）。
    func resolvedKitRoot() -> String? {
        let marker = "scripts/kos_pm_poll.py"
        if !kitRoot.isEmpty {
            let expanded = (kitRoot as NSString).expandingTildeInPath
            if FileManager.default.fileExists(atPath: expanded + "/" + marker) {
                return expanded
            }
        }
        guard let exe = Bundle.main.executableURL?.resolvingSymlinksInPath().path else { return nil }
        var dir = (exe as NSString).deletingLastPathComponent
        for _ in 0..<8 {
            if FileManager.default.fileExists(atPath: dir + "/" + marker) {
                return dir
            }
            let parent = (dir as NSString).deletingLastPathComponent
            if parent == dir { break }
            dir = parent
        }
        return nil
    }
}
