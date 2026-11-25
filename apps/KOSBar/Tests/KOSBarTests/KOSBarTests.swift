import XCTest
@testable import KOSBar

/// KOS-BAR-IMPL-001 验收：Codable 解码（正常 JSON、缺省字段容错、low_disk_warning 边界）与
/// MenuBarLabel 格式化、时间解析辅助。全部基于实测 JSON 契约（设计稿 §1）。
final class KOSBarTests: XCTestCase {

    // MARK: - PollSnapshot（kos_pm_poll.py --json）

    private let fullPollJSON = """
    {
      "work_dir": "/Users/doubleshy0n/.kos-work/Universe-Keyboard",
      "generated_at": "2026-11-25T11:50:00+0800",
      "recent_reports": [
        {"path": "KOS-DEMO-001/reports/demo-r1.md", "modified_at": "2026-11-25T11:49:00+0800",
         "status": "DONE", "sha256": "abc123", "suggestions": "ok"},
        {"path": "KOS-DEMO-002/reports/demo-r2.md", "modified_at": "2026-11-25T11:48:00+0800",
         "status": "FAIL", "sha256": "", "suggestions": "补 SHA"}
      ],
      "active_lines": [
        {"name": "Lucy", "department": "Executor（代码）部门", "status": "工作中",
         "task": "KOS-DEMO-001", "since": "2026-11-25 11:15", "note": "done=2026-11-25 11:14",
         "stale_report_warning": false, "line": 1}
      ],
      "idle_count": 9,
      "disk": {"available_gib": 10.19, "total_gib": 460.4, "used_percent": 97.8, "low_disk_warning": true}
    }
    """

    func testDecodeFullPollSnapshot() throws {
        let data = Data(fullPollJSON.utf8)
        let poll = try JSONDecoder().decode(PollSnapshot.self, from: data)
        XCTAssertEqual(poll.workDir, "/Users/doubleshy0n/.kos-work/Universe-Keyboard")
        XCTAssertEqual(poll.recentReports.count, 2)
        XCTAssertEqual(poll.recentReports[0].status, "DONE")
        XCTAssertEqual(poll.activeLines.count, 1)
        XCTAssertEqual(poll.activeLines[0].name, "Lucy")
        XCTAssertEqual(poll.activeLines[0].department, "Executor（代码）部门")
        XCTAssertEqual(poll.activeLines[0].line, 1)
        XCTAssertTrue(poll.activeLines[0].staleReportWarning == false)
        XCTAssertEqual(poll.idleCount, 9)
        XCTAssertEqual(poll.disk.availableGib, 10.19, accuracy: 0.001)
        XCTAssertTrue(poll.disk.lowDiskWarning)
    }

    func testPollDecodeToleratesMissingFields() throws {
        // 缺 recent_reports / active_lines / idle_count / disk / 内层可选字段 → 不崩溃，给默认值
        let json = """
        {"work_dir": "/tmp/wd", "generated_at": "", "recent_reports": [{}], "active_lines": [{}]}
        """
        let poll = try JSONDecoder().decode(PollSnapshot.self, from: Data(json.utf8))
        XCTAssertEqual(poll.workDir, "/tmp/wd")
        XCTAssertEqual(poll.idleCount, 0)
        XCTAssertEqual(poll.disk, DiskInfo())
        XCTAssertEqual(poll.recentReports[0].path, "")
        XCTAssertEqual(poll.activeLines[0].name, "")
        XCTAssertFalse(poll.activeLines[0].staleReportWarning)
        XCTAssertNil(poll.activeLines[0].line)
    }

    func testPollDecodeIgnoresUnknownKeys() throws {
        let json = """
        {"work_dir": "/tmp/wd", "generated_at": "", "recent_reports": [], "active_lines": [],
         "idle_count": 3, "disk": {}, "future_field": {"nested": true}}
        """
        let poll = try JSONDecoder().decode(PollSnapshot.self, from: Data(json.utf8))
        XCTAssertEqual(poll.idleCount, 3)
        XCTAssertEqual(poll.disk, DiskInfo())
    }

    // MARK: - BoardSnapshot（kos_board.py show --json，实测仅 work_dir / generated_at / members）

    private let fullBoardJSON = """
    {
      "work_dir": "/Users/doubleshy0n/.kos-work/Universe-Keyboard",
      "generated_at": "2026-11-25T11:50:00+0800",
      "members": [
        {"name": "Jack", "department": "PM", "status": "空闲", "task": "", "since": "", "note": "", "stale_report_warning": false},
        {"name": "Lucy", "department": "Executor（代码）部门", "status": "工作中",
         "task": "KOS-DEMO-001", "since": "2026-11-25 11:15", "note": "执行中", "stale_report_warning": true}
      ]
    }
    """

    func testDecodeBoardSnapshotShowJSON() throws {
        let board = try JSONDecoder().decode(BoardSnapshot.self, from: Data(fullBoardJSON.utf8))
        XCTAssertEqual(board.members.count, 2)
        XCTAssertEqual(board.members[0].department, "PM")
        XCTAssertTrue(board.members[1].staleReportWarning)
        XCTAssertNil(board.members[0].line)
        // 空闲成员由 App 侧过滤派生（设计稿 §1.2 修正项）
        XCTAssertEqual(board.idleMembers.map { $0.name }, ["Jack"])
    }

    func testBoardDecodeToleratesMissingFields() throws {
        let json = """
        {"work_dir": "", "generated_at": "", "members": [{"name": "Wendy"}]}
        """
        let board = try JSONDecoder().decode(BoardSnapshot.self, from: Data(json.utf8))
        XCTAssertEqual(board.members[0].name, "Wendy")
        XCTAssertEqual(board.members[0].status, "")
        XCTAssertFalse(board.members[0].staleReportWarning)
        XCTAssertEqual(board.idleMembers.count, 0)
    }

    // MARK: - low_disk_warning 边界（< 15 GiB，严格小于）

    func testDiskLowWarningBoundary() {
        XCTAssertTrue(DiskInfo.isBelowThreshold(14.99))
        XCTAssertFalse(DiskInfo.isBelowThreshold(15.0))
        XCTAssertFalse(DiskInfo.isBelowThreshold(32.5))
        XCTAssertTrue(DiskInfo.isBelowThreshold(0))
    }

    func testDiskWarningDecodingBothStates() throws {
        let low = try JSONDecoder().decode(PollSnapshot.self, from: Data(
            #"{"disk": {"available_gib": 10.2, "total_gib": 460.4, "used_percent": 97.8, "low_disk_warning": true}}"#.utf8))
        XCTAssertTrue(low.disk.lowDiskWarning)
        let ok = try JSONDecoder().decode(PollSnapshot.self, from: Data(
            #"{"disk": {"available_gib": 39.9, "total_gib": 460.4, "used_percent": 91.3, "low_disk_warning": false}}"#.utf8))
        XCTAssertFalse(ok.disk.lowDiskWarning)
    }

    // MARK: - MenuBarLabel 格式化

    func testMenuBarTitleReady() {
        XCTAssertEqual(MenuBarLabel.title(active: 2, target: 4, lowDiskWarning: false), "KOS 2/4")
        XCTAssertEqual(MenuBarLabel.title(active: 0, target: 4, lowDiskWarning: false), "KOS 0/4")
    }

    func testMenuBarTitleLowDiskWarning() {
        XCTAssertEqual(MenuBarLabel.title(active: 2, target: 4, lowDiskWarning: true), "KOS 2/4 ⚠️")
        XCTAssertTrue(MenuBarLabel.isWarning(active: 2, target: 4, lowDiskWarning: true))
        XCTAssertFalse(MenuBarLabel.isWarning(active: 2, target: 4, lowDiskWarning: false))
    }

    func testMenuBarTitleErrorState() {
        XCTAssertEqual(MenuBarLabel.title(active: nil, target: nil, lowDiskWarning: false), "KOS --/-")
        XCTAssertEqual(MenuBarLabel.title(active: nil, target: nil, lowDiskWarning: true), "KOS --/-")
        XCTAssertFalse(MenuBarLabel.isWarning(active: nil, target: nil, lowDiskWarning: true))
    }

    // MARK: - 时间解析辅助

    func testMinutesSinceParsing() throws {
        let now = try XCTUnwrap(TimeFormatting.sinceFormatter.date(from: "2026-11-25 12:15"))
        XCTAssertEqual(TimeFormatting.minutesSince("2026-11-25 11:15", now: now), "已挂 60 分钟")
        XCTAssertEqual(TimeFormatting.minutesSince("2026-11-25 12:15", now: now), "已挂 0 分钟")
        XCTAssertNil(TimeFormatting.minutesSince("garbage", now: now))
        XCTAssertNil(TimeFormatting.minutesSince("", now: now))
    }

    func testRelativeTimeParsing() throws {
        let now = try XCTUnwrap(TimeFormatting.reportFormatter.date(from: "2026-11-25T12:00:00+0800"))
        XCTAssertEqual(TimeFormatting.relativeTime("2026-11-25T11:57:00+0800", now: now), "3 分钟前")
        XCTAssertEqual(TimeFormatting.relativeTime("2026-11-25T11:00:00+0800", now: now), "1 小时前")
        XCTAssertEqual(TimeFormatting.relativeTime("2026-11-25T11:59:30+0800", now: now), "刚刚")
        XCTAssertNil(TimeFormatting.relativeTime("not-a-date", now: now))
    }

    func testDoneTimeExtraction() throws {
        let note = "执行中 done=2026-11-25 11:14"
        let done = try XCTUnwrap(TimeFormatting.doneTime(from: note))
        let since = try XCTUnwrap(TimeFormatting.sinceFormatter.date(from: "2026-11-25 11:15"))
        XCTAssertLessThan(done, since)
        XCTAssertNil(TimeFormatting.doneTime(from: "无片段"))
    }
}

// MARK: - KOS-BAR-AUTODISCOVER-001（O117）：SettingsStore 自动发现优先级

final class SettingsStoreDiscoveryTests: XCTestCase {

    private let marker = "scripts/kos_pm_poll.py"

    private func makeTempKit(label: String = "kit") -> URL {
        let dir = FileManager.default.temporaryDirectory
            .appendingPathComponent("kosbar-discover-\(label)-\(UUID().uuidString)")
        try? FileManager.default.createDirectory(
            at: dir.appendingPathComponent("scripts"), withIntermediateDirectories: true)
        FileManager.default.createFile(
            atPath: dir.appendingPathComponent(marker).path, contents: Data("# poll\n".utf8))
        return dir
    }

    private func freshDefaults() -> UserDefaults {
        let name = "kosbar-discover-test-\(UUID().uuidString)"
        let d = UserDefaults(suiteName: name)!
        d.removePersistentDomain(forName: name)
        return d
    }

    /// 五级发现顺序：1 手工 → 2 Bundle Resources → 3 Info.plist KOSKitRoot → 4 常见开发目录 → 5 可执行文件向上。
    private func makeStore(defaults: UserDefaults,
                           kitRoot: String = "",
                           bundleResourceURL: URL? = nil,
                           infoPlistKitRoot: String? = nil,
                           devCandidates: [String] = []) -> SettingsStore {
        let store = SettingsStore(defaults: defaults,
                                  bundleResourceURL: bundleResourceURL,
                                  infoPlistKitRoot: infoPlistKitRoot,
                                  devCandidates: devCandidates)
        if !kitRoot.isEmpty {
            store.kitRoot = kitRoot
        }
        return store
    }

    func testPriority1ManualSettingWinsOverEverything() {
        let manual = makeTempKit(label: "manual")
        let bundleKit = makeTempKit(label: "bundle")
        let store = makeStore(defaults: freshDefaults(),
                              kitRoot: manual.path,
                              bundleResourceURL: bundleKit,
                              infoPlistKitRoot: makeTempKit(label: "plist").path,
                              devCandidates: [makeTempKit(label: "dev").path])
        XCTAssertEqual(store.resolvedKitRoot(), manual.path)
        XCTAssertEqual(store.resolvedKitRootSource(), "手动设置")
    }

    func testPriority2BundleResourcesBeatsInfoPlistAndDevDirs() {
        let bundleKit = makeTempKit(label: "bundle2")
        let store = makeStore(defaults: freshDefaults(),
                              bundleResourceURL: bundleKit,
                              infoPlistKitRoot: makeTempKit(label: "plist2").path,
                              devCandidates: [makeTempKit(label: "dev2").path])
        XCTAssertEqual(store.resolvedKitRoot(), bundleKit.path)
        XCTAssertEqual(store.resolvedKitRootSource(), "App 内置脚本")
    }

    func testPriority3InfoPlistKitRootBeatsDevDirs() {
        let plistKit = makeTempKit(label: "plist3")
        let store = makeStore(defaults: freshDefaults(),
                              bundleResourceURL: nil,
                              infoPlistKitRoot: plistKit.path,
                              devCandidates: [makeTempKit(label: "dev3").path])
        XCTAssertEqual(store.resolvedKitRoot(), plistKit.path)
        XCTAssertEqual(store.resolvedKitRootSource(), "Info.plist KOSKitRoot")
    }

    func testPriority4CommonDevDirectoryUsedWhenNothingElseSet() {
        let devKit = makeTempKit(label: "dev4")
        let store = makeStore(defaults: freshDefaults(),
                              bundleResourceURL: nil,
                              infoPlistKitRoot: nil,
                              devCandidates: ["/nonexistent/kos-agent-kit", devKit.path])
        XCTAssertEqual(store.resolvedKitRoot(), devKit.path)
        XCTAssertEqual(store.resolvedKitRootSource(), "常见开发目录")
    }

    func testInvalidManualSettingFallsThroughToBundle() {
        let bundleKit = makeTempKit(label: "bundle5")
        let store = makeStore(defaults: freshDefaults(),
                              kitRoot: "/nonexistent/kit-root",
                              bundleResourceURL: bundleKit)
        XCTAssertEqual(store.resolvedKitRoot(), bundleKit.path)
    }

    func testNothingFoundReturnsNil() {
        // 测试进程可执行文件向上目录里没有 scripts/kos_pm_poll.py
        let store = makeStore(defaults: freshDefaults(),
                              bundleResourceURL: nil,
                              infoPlistKitRoot: nil,
                              devCandidates: [])
        XCTAssertNil(store.resolvedKitRoot())
    }

    func testDefaultDevCandidatesIncludeStandardLocations() {
        XCTAssertEqual(SettingsStore.defaultDevCandidates,
                       ["~/Dev/kos-agent-kit", "~/.kos-agent-kit", "~/.local/share/kos-agent-kit"])
    }
}

// MARK: - KOS-BAR-POLISH-001：exit status 严格校验 + 防 __pycache__ 污染

final class KOSBarPolishTests: XCTestCase {

    /// exitStatus == 0 即成功，即使 stderr 有提示（修掉 stderr.isEmpty 误判）。
    func testReleaseSucceedsOnZeroExitEvenWithStderrNotes() {
        XCTAssertTrue(KOSDataService.releaseSucceeded(timedOut: false, exitStatus: 0))
    }

    /// exitStatus != 0 必须判失败，无论 stderr/stdout 内容如何。
    func testReleaseFailsOnNonZeroExit() {
        XCTAssertFalse(KOSDataService.releaseSucceeded(timedOut: false, exitStatus: 1))
        XCTAssertFalse(KOSDataService.releaseSucceeded(timedOut: false, exitStatus: 2))
    }

    /// 超时判失败（spawn 失败时 exitStatus 为 nil）。
    func testReleaseFailsOnTimeoutOrSpawnFailure() {
        XCTAssertFalse(KOSDataService.releaseSucceeded(timedOut: true, exitStatus: nil))
        XCTAssertFalse(KOSDataService.releaseSucceeded(timedOut: false, exitStatus: nil))
    }

    /// 子进程环境注入 PYTHONDONTWRITEBYTECODE=1，防止 .app Resources 生成 __pycache__。
    func testChildPythonEnvironmentDisablesBytecode() {
        let env = KOSDataService.childPythonEnvironment(base: ["PATH": "/usr/bin", "HOME": "/tmp"])
        XCTAssertEqual(env["PYTHONDONTWRITEBYTECODE"], "1")
        XCTAssertEqual(env["PATH"], "/usr/bin")
        XCTAssertEqual(env["HOME"], "/tmp")
    }

    /// 默认基座取当前进程环境。
    func testChildPythonEnvironmentDefaultsToCurrentProcess() {
        let env = KOSDataService.childPythonEnvironment()
        XCTAssertEqual(env["PYTHONDONTWRITEBYTECODE"], "1")
        XCTAssertFalse(env.isEmpty)
    }
}
