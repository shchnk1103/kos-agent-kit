import XCTest
@testable import KOSBar

/// O124-KOSBAR-AUTO-DISCOVER-FIX-001 r2 回归单测：
/// - SettingsStore 对 workDir 的有效性校验 + `~/.kos-work/<project>` 自动发现（唯一/最近活跃优先）
/// - 遗留无效 workDir 的自动纠正与持久化
/// - pythonPath 探测回退
/// - KOSDataService 对「无效 workDir」与「退出码 0 但全空数据」的明确报错（不再静默空态）
final class WorkDirAutoDiscoverTests: XCTestCase {

    private var tempRoot: URL!

    override func setUpWithError() throws {
        tempRoot = URL(fileURLWithPath: NSTemporaryDirectory())
            .appendingPathComponent("kosbar-autodiscover-r2-\(UUID().uuidString)", isDirectory: true)
        try FileManager.default.createDirectory(at: tempRoot, withIntermediateDirectories: true)
    }

    override func tearDownWithError() throws {
        try? FileManager.default.removeItem(at: tempRoot)
    }

    private func freshDefaults() -> UserDefaults {
        let name = "kosbar-autodiscover-r2-\(UUID().uuidString)"
        let d = UserDefaults(suiteName: name)!
        d.removePersistentDomain(forName: name)
        return d
    }

    /// 在 <tempRoot>/kos-work/<project>/KOS-ROLES-001/BOARD.md 建一个有效 KOS 工作区，返回项目目录。
    @discardableResult
    private func makeWorkDir(project: String, boardModified: Date? = nil) -> URL {
        let board = tempRoot
            .appendingPathComponent("kos-work")
            .appendingPathComponent(project)
            .appendingPathComponent("KOS-ROLES-001")
            .appendingPathComponent("BOARD.md")
        try? FileManager.default.createDirectory(at: board.deletingLastPathComponent(),
                                                 withIntermediateDirectories: true)
        FileManager.default.createFile(atPath: board.path, contents: Data("# board\n".utf8))
        if let date = boardModified {
            try? FileManager.default.setAttributes([.modificationDate: date], ofItemAtPath: board.path)
        }
        return board.deletingLastPathComponent().deletingLastPathComponent()
    }

    private func kosWorkRoot() -> String {
        tempRoot.appendingPathComponent("kos-work").path
    }

    // MARK: - workDir 自动发现与自动纠正

    func testStaleWorkDirAutoDiscoversValidProject() {
        // 复现现场：遗留 workDir 指向非 KOS 工作区（kit 仓库，无 KOS-ROLES-001/BOARD.md）
        let stale = tempRoot.appendingPathComponent("Dev/kos-agent-kit", isDirectory: true).path
        try? FileManager.default.createDirectory(atPath: stale, withIntermediateDirectories: true)
        let expected = makeWorkDir(project: "Universe-Keyboard")

        let defaults = freshDefaults()
        defaults.set(stale, forKey: "kosbar.workDir")
        let store = SettingsStore(defaults: defaults, kosWorkRoot: kosWorkRoot())

        XCTAssertEqual(store.workDir, expected.path,
                       "遗留无效 workDir 应自动纠正为发现的唯一有效项目目录")
        XCTAssertEqual(defaults.string(forKey: "kosbar.workDir"), expected.path,
                       "自动纠正结果应持久化，界面设置项同步显示真实路径")
        XCTAssertTrue(store.isWorkDirValid())
    }

    func testValidPersistedWorkDirIsKept() {
        let valid = makeWorkDir(project: "Universe-Keyboard")
        let defaults = freshDefaults()
        defaults.set(valid.path, forKey: "kosbar.workDir")
        let store = SettingsStore(defaults: defaults, kosWorkRoot: kosWorkRoot())

        XCTAssertEqual(store.workDir, valid.path, "已有效的 workDir 不得被自动发现改写")
        XCTAssertTrue(store.isWorkDirValid())
    }

    func testDiscoveryPicksMostRecentlyActiveProject() {
        let older = makeWorkDir(project: "Alpha",
                                boardModified: Date(timeIntervalSinceNow: -3600))
        let newer = makeWorkDir(project: "Beta",
                                boardModified: Date(timeIntervalSinceNow: -60))

        let discovered = SettingsStore.discoverWorkDirs(kosWorkRoot: kosWorkRoot())
        XCTAssertEqual(discovered.first, newer.path, "多候选时应选最近活跃（BOARD.md 最新）的项目")
        XCTAssertGreaterThanOrEqual(discovered.count, 2)
        XCTAssertTrue(discovered.contains(older.path))
    }

    func testDiscoverySkipsDirectoriesWithoutBoardMarker() {
        makeWorkDir(project: "Valid-One")
        // 无标记目录（如 kos-agent-kit 任务包目录）不得入选
        let noise = tempRoot.appendingPathComponent("kos-work/NoBoard", isDirectory: true)
        try? FileManager.default.createDirectory(at: noise, withIntermediateDirectories: true)

        let discovered = SettingsStore.discoverWorkDirs(kosWorkRoot: kosWorkRoot())
        XCTAssertEqual(discovered, [makeWorkDirPath(project: "Valid-One")])
    }

    private func makeWorkDirPath(project: String) -> String {
        tempRoot.appendingPathComponent("kos-work").appendingPathComponent(project).path
    }

    func testNoCandidateKeepsPersistedValueAndReportsInvalid() {
        let stale = tempRoot.appendingPathComponent("Dev/kos-agent-kit", isDirectory: true).path
        try? FileManager.default.createDirectory(atPath: stale, withIntermediateDirectories: true)
        // kos-work 根下只有无标记目录 → 无候选
        let noise = tempRoot.appendingPathComponent("kos-work/NoBoard", isDirectory: true)
        try? FileManager.default.createDirectory(at: noise, withIntermediateDirectories: true)

        let defaults = freshDefaults()
        defaults.set(stale, forKey: "kosbar.workDir")
        let store = SettingsStore(defaults: defaults, kosWorkRoot: kosWorkRoot())

        XCTAssertEqual(store.workDir, stale, "无候选时保留原值，由 fetch 阶段给出明确错误")
        XCTAssertFalse(store.isWorkDirValid())
    }

    // MARK: - 有效性判定

    func testIsValidWorkDirChecksBoardMarker() {
        let valid = makeWorkDir(project: "Universe-Keyboard")
        XCTAssertTrue(SettingsStore.isValidWorkDir(valid.path))
        XCTAssertFalse(SettingsStore.isValidWorkDir("/nonexistent/kos-agent-kit"))
        XCTAssertFalse(SettingsStore.isValidWorkDir("/Users/doubleshy0n/Dev/kos-agent-kit"))
    }

    // MARK: - pythonPath 探测回退

    func testPythonPathProbeFallsBackToExistingCandidate() {
        let defaults = freshDefaults()
        defaults.set("/nonexistent/python3", forKey: "kosbar.pythonPath")
        var existing: Set<String> = ["/usr/local/bin/python3"]
        let store = SettingsStore(defaults: defaults,
                                  kosWorkRoot: kosWorkRoot(),
                                  fileExists: { existing.contains($0) })
        XCTAssertEqual(store.pythonPath, "/usr/local/bin/python3")
        XCTAssertEqual(defaults.string(forKey: "kosbar.pythonPath"), "/usr/local/bin/python3")
    }

    func testPythonPathKeptWhenItExists() {
        let defaults = freshDefaults()
        defaults.set("/opt/custom/python3", forKey: "kosbar.pythonPath")
        var existing: Set<String> = ["/opt/custom/python3", "/usr/bin/python3"]
        let store = SettingsStore(defaults: defaults,
                                  kosWorkRoot: kosWorkRoot(),
                                  fileExists: { existing.contains($0) })
        XCTAssertEqual(store.pythonPath, "/opt/custom/python3", "已存在的 pythonPath 不得被改写")
        _ = existing // 静默 unused 告警
    }

    // MARK: - KOSDataService 明确报错（不再静默空态）

    func testWorkDirInvalidMessageMentionsPathMarkerAndCandidates() {
        let message = KOSDataService.workDirInvalidMessage(
            workDir: "/Users/doubleshy0n/Dev/kos-agent-kit",
            candidates: ["/Users/doubleshy0n/.kos-work/Universe-Keyboard"])
        XCTAssertTrue(message.contains("/Users/doubleshy0n/Dev/kos-agent-kit"))
        XCTAssertTrue(message.contains(SettingsStore.workDirMarker),
                      "错误信息需指明有效性标记 \(SettingsStore.workDirMarker)")
        XCTAssertTrue(message.contains("/Users/doubleshy0n/.kos-work/Universe-Keyboard"))
    }

    func testWorkDirInvalidMessageWithoutCandidatesStillGuides() {
        let message = KOSDataService.workDirInvalidMessage(workDir: "/tmp/bad", candidates: [])
        XCTAssertTrue(message.contains("/tmp/bad"))
        XCTAssertFalse(message.isEmpty)
    }

    func testEmptySnapshotSuspiciousDetection() {
        // 实测根因形态：退出码 0 + members=[] + 窗口内无报告 → 可疑，须报错而非静默空态
        XCTAssertTrue(KOSDataService.isEmptySnapshotSuspicious(boardMembers: 0, recentReportCount: nil))
        XCTAssertTrue(KOSDataService.isEmptySnapshotSuspicious(boardMembers: 0, recentReportCount: 0))
        XCTAssertFalse(KOSDataService.isEmptySnapshotSuspicious(boardMembers: 12, recentReportCount: 0))
        XCTAssertFalse(KOSDataService.isEmptySnapshotSuspicious(boardMembers: 0, recentReportCount: 3))
    }

    func testEmptySnapshotMessageMentionsWorkDir() {
        let message = KOSDataService.emptySnapshotMessage(workDir: "/Users/doubleshy0n/Dev/kos-agent-kit")
        XCTAssertTrue(message.contains("/Users/doubleshy0n/Dev/kos-agent-kit"))
    }
}
