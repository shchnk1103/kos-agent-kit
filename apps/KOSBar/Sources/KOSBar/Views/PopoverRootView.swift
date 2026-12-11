import SwiftUI

/// 分区标题（跨视图共用）。
func sectionTitle(_ text: String) -> some View {
    Text(text).font(.headline)
}

/// Popover 四分区容器（单列滚动，宽约 420pt，深浅色跟随系统）。
struct PopoverRootView: View {
    @EnvironmentObject var model: AppModel

    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 14) {
                if model.state == .error {
                    errorBanner
                }
                if model.poll?.disk.lowDiskWarning == true {
                    DiskSectionView.banner
                }

                // O124 分区编排：池 → 队列 → 报告 → 磁盘 → 操作
                // KOS-HOME-MIGRATION-001：池展开/报告列表都指向**任务工作区根**（任务与报告目录），
                // 看板根只用于现场读取（board / QUEUE.json / roles）。
                if let board = model.board {
                    DepartmentPoolView(pools: board.poolsByDepartment(),
                                       taskRoot: model.settings.expandedTaskRoot,
                                       queueOccupiedNames: model.queueOccupiedNames)
                    Divider()
                }
                QueueSectionView(items: model.queue.queueItems,
                                 staleMembers: model.staleMembers)
                Divider()
                if let poll = model.poll {
                    ReportListView(reports: poll.recentReports,
                                   taskRoot: poll.workDir.isEmpty ? model.settings.expandedTaskRoot : poll.workDir)
                    Divider()
                    DiskSectionView(disk: poll.disk)
                    Divider()
                }

                QuickActionsView()

                Divider()
                footer
            }
            .padding(14)
        }
        .frame(width: 420, height: 520)
    }

    private var errorBanner: some View {
        VStack(alignment: .leading, spacing: 4) {
            Text("数据拉取失败").font(.headline).foregroundColor(.red)
            Text(model.errorText ?? "")
                .font(.caption)
                .foregroundStyle(.secondary)
                .lineLimit(4)
            Button("重试") { model.refresh(force: true) }
                .controlSize(.small)
        }
        .padding(8)
        .frame(maxWidth: .infinity, alignment: .leading)
        .background(Color.red.opacity(0.08))
        .cornerRadius(8)
    }

    private var footer: some View {
        HStack {
            Text(model.lastGeneratedAt.isEmpty ? "尚未拉取数据" : "更新于 \(model.lastGeneratedAt)")
                .font(.caption2)
                .foregroundStyle(.secondary)
            Spacer()
            if model.refreshing {
                ProgressView().controlSize(.mini)
            }
        }
    }
}

extension DiskSectionView {
    /// low_disk_warning 顶部红色横幅（固定于 Popover 顶部）。
    static var banner: some View {
        Text("磁盘剩余 < 15 GiB，请清理后再跑构建/打包")
            .font(.caption)
            .foregroundColor(.white)
            .padding(6)
            .frame(maxWidth: .infinity)
            .background(Color.red)
            .cornerRadius(6)
    }
}
