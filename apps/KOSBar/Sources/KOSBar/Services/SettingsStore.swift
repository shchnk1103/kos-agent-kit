import Foundation
import Combine

/// 设置持久化（UserDefaults）。App 不依赖 KOS_WORK_DIR 环境变量（Finder/Dock 启动不继承 shell 环境）。
/// O124-KOSBAR-AUTO-DISCOVER-FIX-001 r2：workDir 有效性校验 + `~/.kos-work/<project>` 自动发现纠正
/// + pythonPath 探测回退（杜绝遗留错误设置导致静默空数据）。
final class SettingsStore: ObservableObject {
    private let defaults: UserDefaults
    /// KOS-BAR-AUTODISCOVER-001（O117）：为单测注入的发现源；生产环境取 Bundle.main。
    private let bundleResourceURL: URL?
    private let infoPlistKitRoot: String?
    private let devCandidates: [String]
    /// O124-r2：`~/.kos-work` 根目录（自动发现扫描起点；单测注入临时目录）。
    let kosWorkRoot: String
    /// O124-r2：存在性检查（单测注入假文件系统）。
    private let fileExistsCheck: (String) -> Bool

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

    /// O124-r2：KOS 工作区有效性标记（与 scripts/kos_board.py 实际读取位置一致）。
    static let workDirMarker = "KOS-ROLES-001/BOARD.md"

    /// O124-r2：pythonPath 探测候选（持久化值不存在时按序回退）。
    static let pythonPathCandidates: [String] = [
        "/opt/homebrew/bin/python3",
        "/usr/local/bin/python3",
        "/usr/bin/python3",
    ]

    init(defaults: UserDefaults = .standard,
         bundleResourceURL: URL? = Bundle.main.resourceURL,
         infoPlistKitRoot: String? = Bundle.main.object(forInfoDictionaryKey: "KOSKitRoot") as? String,
         devCandidates: [String]? = nil,
         kosWorkRoot: String? = nil,
         fileExists: ((String) -> Bool)? = nil) {
        self.defaults = defaults
        self.bundleResourceURL = bundleResourceURL
        self.infoPlistKitRoot = infoPlistKitRoot
        self.devCandidates = devCandidates ?? SettingsStore.defaultDevCandidates
        self.kosWorkRoot = kosWorkRoot ?? (NSHomeDirectory() as NSString).appendingPathComponent(".kos-work")
        self.fileExistsCheck = fileExists ?? { FileManager.default.fileExists(atPath: $0) }
        workDir = defaults.string(forKey: Keys.workDir) ?? "~/.kos-work/Universe-Keyboard"
        kitRoot = defaults.string(forKey: Keys.kitRoot) ?? ""
        pythonPath = defaults.string(forKey: Keys.pythonPath) ?? "/usr/bin/python3"
        minutes = defaults.object(forKey: Keys.minutes) as? Int ?? 20
        target = defaults.object(forKey: Keys.target) as? Int ?? 4

        // O124-r2 自动纠正：遗留无效 workDir（如误指向 kit 仓库）→ 自动发现 `~/.kos-work/<project>`
        // 最近活跃项目并持久化，保证启动即自动发现，无需手工设置；无候选时保留原值，
        // 由 KOSDataService 在拉取阶段给出明确错误（不静默空态）。
        if !Self.isValidWorkDir(workDir, fileExists: fileExistsCheck) {
            let discovered = Self.discoverWorkDirs(kosWorkRoot: self.kosWorkRoot, fileExists: fileExistsCheck)
            if let first = discovered.first {
                workDir = first
                defaults.set(first, forKey: Keys.workDir)
            }
        }
        // O124-r2 pythonPath 探测回退：持久化值不存在时按候选序回退到首个存在的 python3。
        if !fileExistsCheck(pythonPath) {
            if let candidate = Self.pythonPathCandidates.first(where: fileExistsCheck) {
                pythonPath = candidate
                defaults.set(candidate, forKey: Keys.pythonPath)
            }
        }
    }

    // MARK: - O124-r2：workDir 有效性校验与自动发现

    /// 有效性判定：`<work-dir>/KOS-ROLES-001/BOARD.md` 存在（与 scripts/kos_board.py 实际读取位置一致）。
    static func isValidWorkDir(_ path: String,
                               fileExists: (String) -> Bool = { FileManager.default.fileExists(atPath: $0) }) -> Bool {
        let expanded = (path as NSString).expandingTildeInPath
        return fileExists((expanded as NSString).appendingPathComponent(workDirMarker))
    }

    /// 当前 workDir 是否有效（使用注入的存在性检查）。
    func isWorkDirValid() -> Bool {
        Self.isValidWorkDir(workDir, fileExists: fileExistsCheck)
    }

    /// 扫描 `<kosWorkRoot>/<project>/KOS-ROLES-001/BOARD.md`：
    /// 返回含标记的项目目录（绝对路径），按 BOARD.md 最近修改时间降序（最近活跃优先）。
    static func discoverWorkDirs(kosWorkRoot: String,
                                 fileExists: (String) -> Bool = { FileManager.default.fileExists(atPath: $0) }) -> [String] {
        let fm = FileManager.default
        guard let entries = try? fm.contentsOfDirectory(atPath: kosWorkRoot) else { return [] }
        var candidates: [(path: String, modified: Date)] = []
        for entry in entries.sorted() where !entry.hasPrefix(".") {
            let project = (kosWorkRoot as NSString).appendingPathComponent(entry)
            let board = (project as NSString).appendingPathComponent(workDirMarker)
            guard fileExists(board) else { continue }
            let attrs = try? fm.attributesOfItem(atPath: board)
            let modified = (attrs?[.modificationDate] as? Date) ?? Date.distantPast
            candidates.append((project, modified))
        }
        return candidates.sorted { $0.modified > $1.modified }.map { $0.path }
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
