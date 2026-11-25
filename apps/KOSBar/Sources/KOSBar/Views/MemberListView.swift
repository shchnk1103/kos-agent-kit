import SwiftUI

/// 分区①：部门在线与成员（board members 按 department 分组，PM 组置顶）。
struct MemberListView: View {
    let members: [MemberRecord]

    var body: some View {
        VStack(alignment: .leading, spacing: 6) {
            sectionTitle("部门在线与成员")
            if members.isEmpty {
                Text("（无成员数据）").font(.caption).foregroundStyle(.secondary)
            }
            ForEach(Self.grouped(members), id: \.0) { group in
                Text(group.0.isEmpty ? "（未标注部门）" : group.0)
                    .font(.caption.weight(.semibold))
                    .foregroundStyle(.secondary)
                ForEach(group.1) { m in
                    row(m)
                }
            }
        }
    }

    private func row(_ m: MemberRecord) -> some View {
        HStack(spacing: 6) {
            Rectangle()
                .fill(m.staleReportWarning ? Color.yellow : Color.clear)
                .frame(width: 3, height: 18)
            Text(m.staleReportWarning ? "⚠️ \(m.name)" : m.name)
                .font(.callout.weight(m.status == "工作中" ? .semibold : .regular))
            statusBadge(m.status)
            Text(m.task.isEmpty ? "—" : m.task)
                .font(.caption)
                .foregroundStyle(.secondary)
                .lineLimit(1)
                .truncationMode(.tail)
            Spacer()
            Text(TimeFormatting.minutesSince(m.since) ?? m.since)
                .font(.caption2)
                .foregroundStyle(.secondary)
        }
        .help(m.note.isEmpty ? m.name : m.note)
        .padding(.vertical, 1)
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

    static func statusColor(_ status: String) -> Color {
        switch status {
        case "工作中": return .blue
        case "空闲": return .gray
        default: return .orange
        }
    }

    /// 按 department 分组（保持出现顺序），PM 组置顶。
    static func grouped(_ members: [MemberRecord]) -> [(String, [MemberRecord])] {
        var order: [String] = []
        var dict: [String: [MemberRecord]] = [:]
        for m in members {
            if dict[m.department] == nil { order.append(m.department) }
            dict[m.department, default: []].append(m)
        }
        order.sort { lhs, rhs in
            (lhs.contains("PM") ? 0 : 1) < (rhs.contains("PM") ? 0 : 1)
        }
        return order.compactMap { key in dict[key].map { (key, $0) } }
    }
}
