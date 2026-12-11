import XCTest
@testable import KOSBar

/// O124-KOSBAR-SYNC-IMPL-001：QueueSnapshot（~/QUEUE.json 容错模型 + O121 豁免判据）、
/// poolsByDepartment 聚合、调度摘要文本与菜单栏全忙提示符。
final class QueueSnapshotTests: XCTestCase {

    // MARK: - 临时目录辅助

    private var tempRoot: URL {
        FileManager.default.temporaryDirectory
            .appendingPathComponent("kosbar-queue-\(UUID().uuidString)")
    }

    private func writeFile(_ path: String, contents: String) {
        let url = URL(fileURLWithPath: path)
        try? FileManager.default.createDirectory(
            at: url.deletingLastPathComponent(), withIntermediateDirectories: true)
        try? Data(contents.utf8).write(to: url)
    }

    private func makeTempTask(workDir: URL, taskID: String, reportName: String, firstLine: String) {
        writeFile(workDir.appendingPathComponent("\(taskID)/reports/\(reportName)").path,
                  contents: firstLine + "\n正文\n")
    }

    // MARK: - 缺失 / 空 / 损坏 → 空态不报错

    func testMissingQueueFileReturnsEmpty() {
        let root = tempRoot
        let snap = QueueSnapshot.load(
            fromPath: root.appendingPathComponent("QUEUE.json").path,
            taskRoot: root.path)
        XCTAssertTrue(snap.items.isEmpty)
        XCTAssertEqual(snap, .empty)
    }

    func testCorruptQueueFileReturnsEmpty() {
        let root = tempRoot
        let path = root.appendingPathComponent("QUEUE.json").path
        writeFile(path, contents: "{这不是 JSON")
        let snap = QueueSnapshot.load(fromPath: path, taskRoot: root.path)
        XCTAssertEqual(snap, .empty)
    }

    func testEmptyQueueFileReturnsEmpty() {
        let root = tempRoot
        let path = root.appendingPathComponent("QUEUE.json").path
        writeFile(path, contents: "")
        let snap = QueueSnapshot.load(fromPath: path, taskRoot: root.path)
        XCTAssertEqual(snap, .empty)
    }

    func testEmptyJSONObjectReturnsEmptyItems() {
        let root = tempRoot
        let path = root.appendingPathComponent("QUEUE.json").path
        writeFile(path, contents: "{}")
        let snap = QueueSnapshot.load(fromPath: path, taskRoot: root.path)
        XCTAssertTrue(snap.items.isEmpty)
        XCTAssertEqual(snap.focus, "")
    }

    // MARK: - 正常解码（kos_q.py 契约：id/zone/rank/state/next/owner/hold/title/touched）

    private let queueJSON = """
    {
      "focus": "按角色并行",
      "items": [
        {"id": "KOS-DEMO-001", "zone": "queue", "rank": 1, "state": "执行中",
         "next": "出诊断包", "owner": "Lucy", "hold": "", "title": "演示任务", "touched": "2026-11-25"},
        {"id": "KOS-DEMO-002", "zone": "done", "owner": "Wendy", "title": "已完成"},
        {"id": "KOS-DEMO-003", "zone": "queue", "owner": "Lucy"}
      ]
    }
    """

    func testDecodeQueueItemsTolerantly() {
        let root = tempRoot
        let path = root.appendingPathComponent("QUEUE.json").path
        writeFile(path, contents: queueJSON)
        let snap = QueueSnapshot.load(fromPath: path, taskRoot: root.path)
        XCTAssertEqual(snap.focus, "按角色并行")
        XCTAssertEqual(snap.items.count, 3)
        XCTAssertEqual(snap.queueItems.map { $0.id }, ["KOS-DEMO-001", "KOS-DEMO-003"])
        let first = snap.items[0]
        XCTAssertEqual(first.owner, "Lucy")
        XCTAssertEqual(first.state, "执行中")
        XCTAssertEqual(first.next, "出诊断包")
        XCTAssertEqual(first.rank, 1)
        XCTAssertEqual(first.touched, "2026-11-25")
        // 缺省字段容错
        let third = snap.items[2]
        XCTAssertEqual(third.state, "")
        XCTAssertNil(third.rank)
        XCTAssertEqual(third.touched, "")
    }

    func testDecodeIgnoresUnknownTopLevelKeys() {
        let root = tempRoot
        let path = root.appendingPathComponent("QUEUE.json").path
        writeFile(path, contents: #"{"items": [], "future_key": [1, 2, 3]}"#)
        let snap = QueueSnapshot.load(fromPath: path, taskRoot: root.path)
        XCTAssertTrue(snap.items.isEmpty)
    }

    // MARK: - O121 豁免判据（与 tools/kos-board.py _task_has_terminal_report 一致）

    func testO121ExemptWhenDONEAndPASSReportsExist() {
        let root = tempRoot
        makeTempTask(workDir: root, taskID: "KOS-DONE-A", reportName: "impl-r1.md", firstLine: "DONE")
        makeTempTask(workDir: root, taskID: "KOS-DONE-B", reportName: "review-r1.md", firstLine: "PASS 质检通过")
        XCTAssertTrue(QueueSnapshot.taskHasTerminalReport(taskID: "KOS-DONE-A", taskRoot: root.path))
        XCTAssertTrue(QueueSnapshot.taskHasTerminalReport(taskID: "KOS-DONE-B", taskRoot: root.path))
    }

    func testO121NotExemptWithoutTerminalReport() {
        let root = tempRoot
        makeTempTask(workDir: root, taskID: "KOS-FAIL-A", reportName: "impl-r1.md", firstLine: "FAIL")
        makeTempTask(workDir: root, taskID: "KOS-FAIL-B", reportName: "note.md", firstLine: "STOPPED 暂停")
        makeTempTask(workDir: root, taskID: "KOS-EMPTY", reportName: "", firstLine: "")
        XCTAssertFalse(QueueSnapshot.taskHasTerminalReport(taskID: "KOS-FAIL-A", taskRoot: root.path))
        XCTAssertFalse(QueueSnapshot.taskHasTerminalReport(taskID: "KOS-FAIL-B", taskRoot: root.path))
        XCTAssertFalse(QueueSnapshot.taskHasTerminalReport(taskID: "KOS-EMPTY", taskRoot: root.path))
        XCTAssertFalse(QueueSnapshot.taskHasTerminalReport(taskID: "KOS-NO-DIR", taskRoot: root.path))
    }

    func testO121ExemptionMarksQueueItemsOnLoad() {
        let root = tempRoot
        makeTempTask(workDir: root, taskID: "KOS-DONE-A", reportName: "impl-r1.md", firstLine: "DONE")
        let path = root.appendingPathComponent("QUEUE.json").path
        writeFile(path, contents: """
        {"items": [
          {"id": "KOS-DONE-A", "zone": "queue", "owner": "Lucy"},
          {"id": "KOS-WIP-B", "zone": "queue", "owner": "Lucy"},
          {"id": "KOS-DONE-A", "zone": "done", "owner": "Lucy"}
        ]}
        """)
        let snap = QueueSnapshot.load(fromPath: path, taskRoot: root.path)
        XCTAssertTrue(snap.items[0].isExempt, "任务目录有 DONE 报告的 queue 项应命中 O121 豁免")
        XCTAssertFalse(snap.items[1].isExempt, "无终态报告的 queue 项不豁免")
        XCTAssertFalse(snap.items[2].isExempt, "非 queue 项不做占用表达（豁免标志不置位）")
    }

    // MARK: - 占用判定（_queue_owners 复现：pm/human/jack 不算占用）

    func testIsOccupyingRules() {
        func item(zone: String, owner: String, exempt: Bool = false) -> QueueItem {
            QueueItem(id: "T", zone: zone, owner: owner, isExempt: exempt)
        }
        XCTAssertTrue(item(zone: "queue", owner: "Lucy").isOccupying)
        XCTAssertFalse(item(zone: "queue", owner: "Lucy", exempt: true).isOccupying, "O121 豁免不算占用")
        XCTAssertFalse(item(zone: "done", owner: "Lucy").isOccupying, "非 queue 区不算占用")
        XCTAssertFalse(item(zone: "queue", owner: "PM").isOccupying)
        XCTAssertFalse(item(zone: "queue", owner: "Human").isOccupying)
        XCTAssertFalse(item(zone: "queue", owner: "Jack").isOccupying)
        XCTAssertFalse(item(zone: "queue", owner: "").isOccupying, "空 owner 不算占用")
    }

    // MARK: - 查找顺序：~/QUEUE.json 优先，回退 <work_dir>/QUEUE.json

    func testQueueLookupPathsOrder() {
        let paths = KOSDataService.queueLookupPaths(kanbanRoot: "/tmp/wd", home: "/Users/demo")
        XCTAssertEqual(paths, ["/Users/demo/QUEUE.json", "/tmp/wd/QUEUE.json"])
        let noWorkDir = KOSDataService.queueLookupPaths(kanbanRoot: "", home: "/Users/demo")
        XCTAssertEqual(noWorkDir, ["/Users/demo/QUEUE.json"])
    }

    func testLoadPrefersHomeQueueOverWorkDirQueue() {
        let root = tempRoot
        let home = root.appendingPathComponent("home")
        writeFile(home.appendingPathComponent("QUEUE.json").path,
                  contents: #"{"items": [{"id": "FROM-HOME", "zone": "queue", "owner": "Lucy"}]}"#)
        writeFile(root.appendingPathComponent("workdir/QUEUE.json").path,
                  contents: #"{"items": [{"id": "FROM-WORKDIR", "zone": "queue", "owner": "Lucy"}]}"#)
        let snap = KOSDataService.queueSnapshot(
            lookupPaths: KOSDataService.queueLookupPaths(kanbanRoot: root.appendingPathComponent("workdir").path,
                                                         home: home.path),
            taskRoot: root.path)
        XCTAssertEqual(snap.queueItems.map { $0.id }, ["FROM-HOME"])
    }

    func testLoadFallsBackToWorkDirQueue() {
        let root = tempRoot
        let home = root.appendingPathComponent("home-empty") // 未创建 → 回退 work_dir
        writeFile(root.appendingPathComponent("workdir/QUEUE.json").path,
                  contents: #"{"items": [{"id": "FROM-WORKDIR", "zone": "queue", "owner": "Lucy"}]}"#)
        let snap = KOSDataService.queueSnapshot(
            lookupPaths: KOSDataService.queueLookupPaths(kanbanRoot: root.appendingPathComponent("workdir").path,
                                                         home: home.path),
            taskRoot: root.path)
        XCTAssertEqual(snap.queueItems.map { $0.id }, ["FROM-WORKDIR"])
    }

    func testLoadWithNoFilesReturnsEmpty() {
        let root = tempRoot
        let snap = KOSDataService.queueSnapshot(
            lookupPaths: [root.appendingPathComponent("a/QUEUE.json").path,
                          root.appendingPathComponent("b/QUEUE.json").path],
            taskRoot: root.path)
        XCTAssertEqual(snap, .empty)
    }

    // MARK: - poolsByDepartment 聚合（department 缺失兜底「未分组」）

    func testPoolsByDepartmentGroupsAndCounts() {
        let board = BoardSnapshot(members: [
            MemberRecord(name: "Jack", department: "PM", status: "工作中", task: "T1"),
            MemberRecord(name: "Lucy", department: "Executor（代码）", status: "工作中", task: "T2"),
            MemberRecord(name: "Quinn", department: "Executor（代码）", status: "空闲", task: ""),
            MemberRecord(name: "Nick", department: "Executor（代码）", status: "空闲", task: ""),
            MemberRecord(name: "Ivy", department: "", status: "空闲", task: ""),
        ])
        let pools = board.poolsByDepartment()
        XCTAssertEqual(pools.map { $0.name }, ["PM", "Executor（代码）", "未分组"])
        let code = pools[1]
        XCTAssertEqual(code.members.count, 3)
        XCTAssertEqual(code.busyCount, 1)
        XCTAssertEqual(code.idleCount, 2)
        XCTAssertFalse(code.isFullyBusy)
        XCTAssertTrue(pools[0].isFullyBusy, "PM 池唯一成员工作中 → 全忙")
        XCTAssertEqual(pools[2].members.map { $0.name }, ["Ivy"], "department 缺失不丢行")
    }

    func testPoolsByDepartmentTreatsWhitespaceDepartmentAsUngrouped() {
        let board = BoardSnapshot(members: [
            MemberRecord(name: "Sam", department: "  ", status: "空闲", task: ""),
        ])
        let pools = board.poolsByDepartment()
        XCTAssertEqual(pools.map { $0.name }, [BoardSnapshot.ungroupedPoolName])
    }

    func testFullyBusyRequiresNonEmptyPool() {
        let board = BoardSnapshot(members: [])
        XCTAssertTrue(board.poolsByDepartment().isEmpty)
        let pool = DepartmentPool(name: "空池", members: [])
        XCTAssertFalse(pool.isFullyBusy, "空池不算全忙")
    }

    // MARK: - 调度摘要文本（复制到 NSPasteboard 的结构化摘要）

    func testDispatchSummaryTextForMember() {
        let member = MemberRecord(name: "Lucy", department: "Executor（代码）", status: "工作中",
                                  task: "KOS-DEMO-001", since: "2026-11-25 11:15", note: "执行中")
        let text = KOSDataService.dispatchSummaryText(for: member, poolName: "Executor（代码）")
        XCTAssertTrue(text.contains("Lucy"))
        XCTAssertTrue(text.contains("Executor（代码）"))
        XCTAssertTrue(text.contains("工作中"))
        XCTAssertTrue(text.contains("KOS-DEMO-001"))
        XCTAssertTrue(text.contains("2026-11-25 11:15"))
    }

    func testDispatchSummaryTextForPoolIncludesFullBusySummary() {
        let pool = DepartmentPool(name: "Executor（代码）", members: [
            MemberRecord(name: "Lucy", department: "Executor（代码）", status: "工作中", task: "KOS-DEMO-001", since: "2026-11-25 11:15"),
            MemberRecord(name: "Quinn", department: "Executor（代码）", status: "工作中", task: "KOS-DEMO-002", since: "2026-11-25 11:20"),
        ])
        let text = KOSDataService.dispatchSummaryText(for: pool)
        XCTAssertTrue(text.contains("忙 2/2"))
        XCTAssertTrue(text.contains("空闲 0"))
        XCTAssertTrue(text.contains("全忙"))
        XCTAssertTrue(text.contains("Lucy｜工作中｜KOS-DEMO-001｜2026-11-25 11:15"))
        XCTAssertTrue(text.contains("Quinn｜工作中｜KOS-DEMO-002｜2026-11-25 11:20"))
    }

    // MARK: - 菜单栏全忙池提示符与 tooltip

    func testMenuBarTitleAppendsFullyBusyPoolCount() {
        XCTAssertEqual(MenuBarLabel.title(active: 3, target: 9, lowDiskWarning: false, fullyBusyPools: 0), "KOS 3/9")
        XCTAssertEqual(MenuBarLabel.title(active: 3, target: 9, lowDiskWarning: false, fullyBusyPools: 2), "KOS 3/9 ⚠2")
        XCTAssertEqual(MenuBarLabel.title(active: 3, target: 9, lowDiskWarning: true, fullyBusyPools: 1), "KOS 3/9 ⚠1 ⚠️")
        XCTAssertEqual(MenuBarLabel.title(active: nil, target: nil, lowDiskWarning: false, fullyBusyPools: 2), "KOS --/-")
    }

    func testMenuBarTooltipListsFullyBusyPools() {
        XCTAssertEqual(MenuBarLabel.tooltip(fullyBusyPoolNames: [], lowDiskWarning: false), "KOS 看板")
        XCTAssertEqual(MenuBarLabel.tooltip(fullyBusyPoolNames: ["PM", "Executor（代码）"], lowDiskWarning: false),
                       "全忙池：PM、Executor（代码）")
        let both = MenuBarLabel.tooltip(fullyBusyPoolNames: ["PM"], lowDiskWarning: true)
        XCTAssertTrue(both.contains("全忙池：PM"))
        XCTAssertTrue(both.contains("磁盘"))
    }
}
