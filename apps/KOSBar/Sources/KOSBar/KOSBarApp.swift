import SwiftUI

enum DataState {
    case loading
    case ready
    case error
}

/// 全部状态收敛：UI 只读快照，唯一写路径是「释放卡住牌子」的受控子进程调用。
@MainActor
final class AppModel: ObservableObject {
    @Published private(set) var state: DataState = .loading
    @Published private(set) var poll: PollSnapshot?
    @Published private(set) var board: BoardSnapshot?
    /// O124：QUEUE.json 快照（缺失/空/损坏一律空态）。
    @Published private(set) var queue: QueueSnapshot = .empty
    @Published private(set) var errorText: String?
    @Published private(set) var lastGeneratedAt: String = ""
    @Published private(set) var refreshing = false
    @Published var settings: SettingsStore

    private let service: KOSDataService
    private let watch = WatchService()
    private var inFlight = false
    private var wantsRefreshAfterInFlight = false

    init(settings: SettingsStore = SettingsStore()) {
        self.settings = settings
        self.service = KOSDataService(settings: settings)
        watch.onChange = { [weak self] in
            self?.refresh(force: false)
        }
        Task { self.refresh(force: true) }
    }

    deinit {
        watch.stop()
    }

    // MARK: - 菜单栏标题

    /// 全忙池（O124：菜单栏 ⚠n 与 tooltip 数据源；仅 ready 态派生）。
    var fullyBusyPools: [DepartmentPool] {
        guard state == .ready, let board else { return [] }
        return board.poolsByDepartment().filter { $0.isFullyBusy }
    }

    var menuBarTitle: String {
        let active: Int? = state == .ready ? (poll?.activeLines.count ?? 0) : nil
        let target = state == .ready ? settings.target : nil
        return MenuBarLabel.title(active: active, target: target,
                                  lowDiskWarning: poll?.disk.lowDiskWarning ?? false,
                                  fullyBusyPools: fullyBusyPools.count)
    }

    var menuBarTooltip: String {
        MenuBarLabel.tooltip(fullyBusyPoolNames: fullyBusyPools.map { $0.name },
                             lowDiskWarning: poll?.disk.lowDiskWarning ?? false)
    }

    var menuBarIsWarning: Bool {
        MenuBarLabel.isWarning(active: state == .ready ? (poll?.activeLines.count ?? 0) : nil,
                               target: state == .ready ? settings.target : nil,
                               lowDiskWarning: poll?.disk.lowDiskWarning ?? false)
    }

    // MARK: - 派生数据

    /// O121：真实队列占用成员名单（小写；豁免项与 pm/human/jack 不在内）。
    var queueOccupiedNames: Set<String> {
        Set(queue.items.filter { $0.isOccupying }.map { $0.owner.lowercased() })
    }

    /// stale_report_warning 成员（未交卸告警，池视图与队列段均高亮）。
    var staleMembers: [MemberRecord] {
        board?.members.filter { $0.staleReportWarning } ?? []
    }

    var activeTasks: [String] {
        poll?.activeLines.compactMap { $0.task.isEmpty ? nil : $0.task } ?? []
    }

    /// 「释放卡住牌子」候选：stale_report_warning，或备注 done 时间早于挂牌时间。
    var stuckPlateCandidates: [MemberRecord] {
        board?.members.filter { Self.isStuck($0) } ?? []
    }

    nonisolated static func isStuck(_ m: MemberRecord) -> Bool {
        guard m.status == "工作中", !m.task.isEmpty else { return false }
        if m.staleReportWarning { return true }
        guard let done = TimeFormatting.doneTime(from: m.note),
              let since = TimeFormatting.sinceFormatter.date(from: m.since) else { return false }
        return done < since
    }

    // MARK: - 刷新（single-flight）

    func refresh(force: Bool) {
        if inFlight {
            if force { wantsRefreshAfterInFlight = true }
            return
        }
        inFlight = true
        refreshing = true
        Task {
            let outcome = await service.fetchNow()
            apply(outcome)
        }
    }

    private func apply(_ outcome: KOSDataService.Outcome) {
        inFlight = false
        refreshing = false
        if let p = outcome.poll { poll = p }
        if let b = outcome.board { board = b }
        queue = outcome.queue
        if outcome.succeeded {
            state = .ready
            errorText = outcome.errorText
            lastGeneratedAt = poll?.generatedAt ?? lastGeneratedAt
            // KOS-HOME-MIGRATION-001：看板文件（BOARD.md）随看板根切到新现场；
            // 任务报告目录迁移 Step 3 之前仍在旧根，因此 reportDirs 用任务根。
            let boardRoot = settings.expandedWorkDir
            let taskRoot = settings.expandedTaskRoot
            let reportDirs = activeTasks.map { "\(taskRoot)/\($0)/reports" }
            watch.start(workDir: boardRoot, reportDirs: reportDirs)
        } else {
            state = .error
            errorText = outcome.errorText
            watch.stop()
        }
        if wantsRefreshAfterInFlight {
            wantsRefreshAfterInFlight = false
            refresh(force: false)
        }
    }

    // MARK: - 受控写路径

    /// O124：复制全部池的调度摘要到粘贴板（纯只读 + NSPasteboard）。
    func copyPoolsDispatchSummary() {
        let text = pools.map { KOSDataService.dispatchSummaryText(for: $0) }
            .joined(separator: "\n\n")
        guard !text.isEmpty else { return }
        KOSDataService.copyDispatchSummary(text)
    }

    /// 当前部门池聚合（仅 ready 态）。
    var pools: [DepartmentPool] {
        guard state == .ready, let board else { return [] }
        return board.poolsByDepartment()
    }

    func releaseStuckPlate(name: String, task: String) async -> KOSDataService.ReleaseResult {
        let result = await service.releasePlate(name: name, task: task)
        refresh(force: true)
        return result
    }

    func switchWorkDir(to url: URL) {
        settings.workDir = url.path
        poll = nil
        board = nil
        refresh(force: true)
    }
}

final class AppDelegate: NSObject, NSApplicationDelegate {
    func applicationDidFinishLaunching(_ notification: Notification) {
        // 打包为 .app 前直接运行二进制的兜底：等效 LSUIElement，不占 Dock。
        NSApp.setActivationPolicy(.accessory)
    }
}

@main
struct KOSBarApp: App {
    @NSApplicationDelegateAdaptor(AppDelegate.self) private var delegate
    @StateObject private var model = AppModel()

    var body: some Scene {
        MenuBarExtra {
            PopoverRootView()
                .environmentObject(model)
        } label: {
            Text(model.menuBarTitle)
                .foregroundColor(model.menuBarIsWarning ? Color.red : Color.primary)
                .help(model.menuBarTooltip)
        }
        .menuBarExtraStyle(.window)
    }
}
