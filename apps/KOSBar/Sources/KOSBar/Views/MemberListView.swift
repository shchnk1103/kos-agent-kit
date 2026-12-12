import SwiftUI
import AppKit

/// 成员行视图（O124 重构：由 MemberListView 抽出，供池聚合视图展开复用）。
/// 含 QUEUE 占用角标、疑似忘交高亮、右键「复制调度信息」与「打开任务目录」。
struct MemberRow: View {
    let member: MemberRecord
    /// 任务目录定位根路径（<task_root>/<TASK>/），空串则禁用「打开任务目录」。
    var taskRoot: String = ""
    /// 真实队列占用成员名单（小写，O121 判据过滤后）。
    var queueOccupiedNames: Set<String> = []

    private var isQueueOccupied: Bool {
        !member.name.isEmpty && queueOccupiedNames.contains(member.name.lowercased())
    }

    var body: some View {
        HStack(spacing: 6) {
            Rectangle()
                .fill(member.staleReportWarning ? Color.yellow : Color.clear)
                .frame(width: 3, height: 18)
            Text(member.staleReportWarning ? "⚠️ \(member.name)" : member.name)
                .font(.callout.weight(member.status == "工作中" ? .semibold : .regular))
            if isQueueOccupied { queueBadge }
            statusBadge(member.status)
            Text(member.task.isEmpty ? "—" : member.task)
                .font(.caption)
                .foregroundStyle(.secondary)
                .lineLimit(1)
                .truncationMode(.tail)
            Spacer()
            Text(TimeFormatting.minutesSince(member.since) ?? member.since)
                .font(.caption2)
                .foregroundStyle(.secondary)
        }
        .help(member.note.isEmpty ? member.name : member.note)
        .contextMenu {
            Button("复制调度信息") {
                KOSDataService.copyDispatchSummary(
                    KOSDataService.dispatchSummaryText(for: member, poolName: member.department))
            }
            Button("打开任务目录") { revealTaskDirectory() }
                .disabled(member.task.isEmpty || taskRoot.isEmpty)
        }
        .padding(.vertical, 1)
    }

    /// O121：排队占用中的成员叠加「QUEUE 占用」角标。
    private var queueBadge: some View {
        Text("QUEUE")
            .font(.caption2.weight(.semibold))
            .padding(.horizontal, 5)
            .padding(.vertical, 1)
            .background(Color.orange.opacity(0.18))
            .foregroundColor(.orange)
            .cornerRadius(4)
    }

    private func statusBadge(_ status: String) -> some View {
        Text(status)
            .font(.caption2)
            .padding(.horizontal, 5)
            .padding(.vertical, 1)
            .background(Self.statusColor(status).opacity(0.18))
            .foregroundColor(Self.statusColor(status))
            .cornerRadius(4)
    }

    /// 打开任务目录：Finder 中高亮 <task_root>/<TASK>/（不自动打开任何可执行内容）。
    private func revealTaskDirectory() {
        guard !member.task.isEmpty, !taskRoot.isEmpty else { return }
        let url = URL(fileURLWithPath: taskRoot + "/" + member.task)
        NSWorkspace.shared.activateFileViewerSelecting([url])
    }

    static func statusColor(_ status: String) -> Color {
        switch status {
        case "工作中": return .blue
        case "空闲": return .gray
        default: return .orange
        }
    }
}
