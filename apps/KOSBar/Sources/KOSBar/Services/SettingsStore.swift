import Foundation
import Combine

/// 设置持久化（UserDefaults）。App 不依赖 KOS_WORK_DIR 环境变量（Finder/Dock 启动不继承 shell 环境）。
/// O124-KOSBAR-AUTO-DISCOVER-FIX-001 r2：workDir 有效性校验 + `~/.kos-work/<project>` 自动发现纠正
/// + pythonPath 探测回退（杜绝遗留错误设置导致静默空数据）。
///
/// KOS-HOME-MIGRATION-001（Step 2 KOSBar 侧）：KOS_STATE_HOME / KOS_WORK_DIR 解析。
/// 解析顺序（镜像 scripts/kos_state_home.py）：
///   显式（UserDefaults 存储的 workDir） > KOS_STATE_HOME > KOS_WORK_DIR > 旧默认
/// 注意：KOSBar 从 Finder/Dock 启动时 ProcessInfo.environment 通常不含 KOS_STATE_HOME，
/// 该分支仅在从终端启动时生效；GUI 场景仍以设置界面手工指定或自动发现为主。
/// 若要让 GUI 也生效，需另行通过 launchctl setenv 注入（超出本任务范围，PR 中已说明）。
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
    /// KOS-HOME-MIGRATION-001：env 指定看板根时的旧任务根（任务/报告目录迁移 Step 3 之前所在处）。
    /// nil = 任务根与看板根相同（env 未设，或显式指定了看板根）。
    private var envTaskRoot: String?

    @Published var workDir: String {
        didSet {
            defaults.set(workDir, forKey: Keys.workDir)
            // 手工换看板根后，任务根跟随看板根（env 派生的旧任务根随之失效）。
            envTaskRoot = nil
        }
    }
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

    // MARK: - KOS-HOME-MIGRATION-001：env 解析（镜像 kos_state_home.py）

    /// KOS 状态家环境变量（Step 2 切换现场时设置，如 export KOS_STATE_HOME=~/.kos）。
    static let envKeyStateHome = "KOS_STATE_HOME"
    /// 既有 per-project 变量（语义与 kos_state_home.py 一致）。
    static let envKeyWorkDir = "KOS_WORK_DIR"
    /// 旧默认（迁移完成前一直保留，与 kos_state_home.py LEGACY_STATE_HOME 一致）。
    static let legacyStateHome = "~/.kos-work/Universe-Keyboard"

    /// 看板根解析来源（供 fail-closed 判断：env 来源的值不被自动发现覆盖）。
    enum KanbanRootSource {
        /// env 未设，使用旧默认 / 自动发现
        case fallback
        /// 来自 KOS_STATE_HOME 或 KOS_WORK_DIR
        case env
    }

    /// 把 env 值 v 解析为看板根（含 KOS-ROLES-001/BOARD.md 的目录）：
    ///   v/KOS-ROLES-001/BOARD.md 存在 → v
    ///   v/kanban/KOS-ROLES-001/BOARD.md 存在 → v/kanban
    ///   否则 → v 原值（不回落、不被自动发现顶掉；交给 isWorkDirValid 明确报错）
    ///
    /// 返回值保持 env 值的书写风格（如 "~/.kos" → "~/.kos/kanban"），便于设置界面显示；
    /// 展开 ~ 由 `expandedWorkDir` / `expandedTaskRoot` 负责。
    /// `fileExists` 可注入（单测用）。
    static func resolveKanbanDir(from envValue: String,
                                 fileExists: (String) -> Bool = { FileManager.default.fileExists(atPath: $0) }) -> String {
        let expanded = (envValue as NSString).expandingTildeInPath
        if fileExists((expanded as NSString).appendingPathComponent(workDirMarker)) {
            return envValue
        }
        let kanban = (expanded as NSString).appendingPathComponent("kanban")
        if fileExists((kanban as NSString).appendingPathComponent(workDirMarker)) {
            return (envValue as NSString).appendingPathComponent("kanban")
        }
        // env 值本身不含看板根：原值透传（不回落到旧默认、不被自动发现顶掉），
        // 由 isWorkDirValid 给出明确报错（fail-closed）。
        return envValue
    }

    /// 解析看板根初始值（顺序镜像 scripts/kos_state_home.py）：
    ///   1 显式：UserDefaults 存过的 workDir（不被 env 覆盖）
    ///   2 KOS_STATE_HOME → resolveKanbanDir(值)，来源标 .env
    ///   3 KOS_WORK_DIR  → resolveKanbanDir(值)，来源标 .env
    ///   4 旧默认 legacyStateHome，来源标 .fallback（走自动发现纠正）
    ///
    /// `env` 和 `fileExists` 可注入（单测用）。
    static func resolveInitialWorkDir(storedValue: String?,
                                      env: [String: String] = ProcessInfo.processInfo.environment,
                                      fileExists: (String) -> Bool = { FileManager.default.fileExists(atPath: $0) })
        -> (path: String, source: KanbanRootSource) {
        // 1 显式：只要 UserDefaults 写过就优先，不被 env 覆盖。
        if let stored = storedValue, !stored.isEmpty {
            return (stored, .fallback)   // 来源标 fallback：允许自动发现纠正遗留无效值
        }
        // 2 / 3 环境变量（KOS_STATE_HOME 优先于 KOS_WORK_DIR，与 kos_state_home.py 一致）。
        for key in [envKeyStateHome, envKeyWorkDir] {
            if let envVal = env[key], !envVal.isEmpty {
                return (resolveKanbanDir(from: envVal, fileExists: fileExists), .env)
            }
        }
        // 4 fallback：旧默认（与今天逐字相同），走自动发现纠正逻辑。
        return (legacyStateHome, .fallback)
    }

    /// 旧任务根（迁移 Step 3 之前，任务/报告目录所在处）：
    /// 优先最近活跃的 `~/.kos-work/<project>`，否则旧默认 `~/.kos-work/Universe-Keyboard`。
    static func legacyTaskRoot(kosWorkRoot: String,
                               fileExists: (String) -> Bool = { FileManager.default.fileExists(atPath: $0) }) -> String {
        if let first = discoverWorkDirs(kosWorkRoot: kosWorkRoot, fileExists: fileExists).first {
            return first
        }
        return legacyStateHome
    }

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
         fileExists: ((String) -> Bool)? = nil,
         env: [String: String] = ProcessInfo.processInfo.environment) {
        self.defaults = defaults
        self.bundleResourceURL = bundleResourceURL
        self.infoPlistKitRoot = infoPlistKitRoot
        self.devCandidates = devCandidates ?? SettingsStore.defaultDevCandidates
        self.kosWorkRoot = kosWorkRoot ?? (NSHomeDirectory() as NSString).appendingPathComponent(".kos-work")
        self.fileExistsCheck = fileExists ?? { FileManager.default.fileExists(atPath: $0) }
        // KOS-HOME-MIGRATION-001：workDir 初始值由 env 解析（存储值优先，其次 env，最后旧默认）。
        let resolved = Self.resolveInitialWorkDir(
            storedValue: defaults.string(forKey: Keys.workDir),
            env: env,
            fileExists: self.fileExistsCheck)
        workDir = resolved.path
        kitRoot = defaults.string(forKey: Keys.kitRoot) ?? ""
        pythonPath = defaults.string(forKey: Keys.pythonPath) ?? "/usr/bin/python3"
        minutes = defaults.object(forKey: Keys.minutes) as? Int ?? 20
        target = defaults.object(forKey: Keys.target) as? Int ?? 4

        // O124-r2 自动纠正：遗留无效 workDir（如误指向 kit 仓库）→ 自动发现 `~/.kos-work/<project>`
        // 最近活跃项目并持久化，保证启动即自动发现，无需手工设置；无候选时保留原值，
        // 由 KOSDataService 在拉取阶段给出明确错误（不静默空态）。
        //
        // KOS-HOME-MIGRATION-001：自动发现**只**对 fallback 来源生效（env 全未设）。
        // env 来源的值即使无效也不得被自动发现顶掉——否则 env 设置等于没用，fail-closed 被打破。
        if resolved.source == .fallback,
           !Self.isValidWorkDir(workDir, fileExists: fileExistsCheck) {
            let discovered = Self.discoverWorkDirs(kosWorkRoot: self.kosWorkRoot, fileExists: fileExistsCheck)
            if let first = discovered.first {
                workDir = first
                defaults.set(first, forKey: Keys.workDir)
            }
        }
        // KOS-HOME-MIGRATION-001：看板根来自 env 时，任务/报告目录仍在旧根（迁移 Step 3 之前才搬），
        // 因此看板根与任务根分离。该值**不写入 UserDefaults**——写进去下次启动就会抢在 env 之前
        // 被当成显式值（显式优先），把看板根又拉回旧根。
        if resolved.source == .env {
            envTaskRoot = Self.legacyTaskRoot(kosWorkRoot: self.kosWorkRoot, fileExists: fileExistsCheck)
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

    /// 看板根（board/queue/roles 现场读取根），展开 "~"。
    var expandedWorkDir: String {
        (workDir as NSString).expandingTildeInPath
    }

    // MARK: - 看板根 vs 任务根（迁移 Step 3 之前分离）

    /// 任务根（任务工作区，含 `<TASK-ID>/reports` 与报告文件）。
    /// - env 全未设：与看板根逐字相同（今天的行为）。
    /// - env 指定了新现场：任务目录仍在旧根（迁移 Step 3 之前），看板根与任务根分离。
    var taskRoot: String { envTaskRoot ?? workDir }

    /// 任务根，展开 "~"。
    var expandedTaskRoot: String { (taskRoot as NSString).expandingTildeInPath }

    /// 看板根与任务根是否已分离（env 指定新现场时为 true）。
    var usesSeparateTaskRoot: Bool { envTaskRoot != nil }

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
