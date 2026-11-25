import Foundation
import Combine

/// 设置持久化（UserDefaults）。App 不依赖 KOS_WORK_DIR 环境变量（Finder/Dock 启动不继承 shell 环境）。
final class SettingsStore: ObservableObject {
    private let defaults: UserDefaults
    /// KOS-BAR-AUTODISCOVER-001（O117）：为单测注入的发现源；生产环境取 Bundle.main。
    private let bundleResourceURL: URL?
    private let infoPlistKitRoot: String?
    private let devCandidates: [String]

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

    /// O117 第 4 级：本机常见开发目录（按序探测，命中含 scripts/kos_pm_poll.py 的目录即用）。
    static let defaultDevCandidates: [String] = [
        "~/Dev/kos-agent-kit",
        "~/.kos-agent-kit",
        "~/.local/share/kos-agent-kit",
    ]

    init(defaults: UserDefaults = .standard,
         bundleResourceURL: URL? = Bundle.main.resourceURL,
         infoPlistKitRoot: String? = Bundle.main.object(forInfoDictionaryKey: "KOSKitRoot") as? String,
         devCandidates: [String]? = nil) {
        self.defaults = defaults
        self.bundleResourceURL = bundleResourceURL
        self.infoPlistKitRoot = infoPlistKitRoot
        self.devCandidates = devCandidates ?? SettingsStore.defaultDevCandidates
        workDir = defaults.string(forKey: Keys.workDir) ?? "~/.kos-work/Universe-Keyboard"
        kitRoot = defaults.string(forKey: Keys.kitRoot) ?? ""
        pythonPath = defaults.string(forKey: Keys.pythonPath) ?? "/usr/bin/python3"
        minutes = defaults.object(forKey: Keys.minutes) as? Int ?? 20
        target = defaults.object(forKey: Keys.target) as? Int ?? 4
    }

    var expandedWorkDir: String {
        (workDir as NSString).expandingTildeInPath
    }

    /// kit 根路径解析（O117 五级顺序）：
    /// 1 手工设置（非空且含 scripts/kos_pm_poll.py）
    /// 2 Bundle.main.resourceURL 自带 scripts/kos_pm_poll.py（App 内置兜底）
    /// 3 Info.plist KOSKitRoot（构建时写入的开发仓库路径，开发者模式回落）
    /// 4 本机常见开发目录（defaultDevCandidates）
    /// 5 可执行文件向上查找（swift run 开发态）
    /// 返回 (根路径, 命中来源说明)；全部未命中返回 nil。
    func resolvedKitRootWithSource() -> (root: String, source: String)? {
        let marker = "scripts/kos_pm_poll.py"
        let fm = FileManager.default

        // 1 手工设置
        if !kitRoot.isEmpty {
            let expanded = (kitRoot as NSString).expandingTildeInPath
            if fm.fileExists(atPath: expanded + "/" + marker) {
                return (expanded, "手动设置")
            }
        }
        // 2 Bundle Resources 内置脚本
        if let res = bundleResourceURL {
            let path = res.path
            if fm.fileExists(atPath: path + "/" + marker) {
                return (path, "App 内置脚本")
            }
        }
        // 3 Info.plist KOSKitRoot
        if let plistRoot = infoPlistKitRoot, !plistRoot.isEmpty {
            let expanded = (plistRoot as NSString).expandingTildeInPath
            if fm.fileExists(atPath: expanded + "/" + marker) {
                return (expanded, "Info.plist KOSKitRoot")
            }
        }
        // 4 常见开发目录
        for candidate in devCandidates {
            let expanded = (candidate as NSString).expandingTildeInPath
            if fm.fileExists(atPath: expanded + "/" + marker) {
                return (expanded, "常见开发目录")
            }
        }
        // 5 可执行文件向上查找
        guard let exe = Bundle.main.executableURL?.resolvingSymlinksInPath().path else { return nil }
        var dir = (exe as NSString).deletingLastPathComponent
        for _ in 0..<8 {
            if fm.fileExists(atPath: dir + "/" + marker) {
                return (dir, "可执行文件向上查找")
            }
            let parent = (dir as NSString).deletingLastPathComponent
            if parent == dir { break }
            dir = parent
        }
        return nil
    }

    /// 兼容旧调用方：只取根路径。
    func resolvedKitRoot() -> String? {
        resolvedKitRootWithSource()?.root
    }

    /// 只取命中来源说明（供设置界面/测试）。
    func resolvedKitRootSource() -> String? {
        resolvedKitRootWithSource()?.source
    }
}
