import SwiftUI

/// 分区②：排队与销账（O120 / O121）。
/// 展示 QUEUE.json 排队区条目：排队中 / O121 已完工待销账灰显；
/// 未交卸告警（stale_report_warning）成员在本段高亮提示。
/// 边界声明：App 只表达排队文件态（代理指标），不表达 --wait 轮询的进行时。
struct QueueSectionView: View {
    /// zone == "queue" 的条目（含 O121 豁免项）。
    let items: [QueueItem]
    /// stale_report_warning 成员（未交卸告警）。
    let staleMembers: [MemberRecord]

    var body: some View {
        VStack(alignment: .leading, spacing: 6) {
            sectionTitle("排队与销账")
            if items.isEmpty {
                Text("（无排队项）").font(.caption).foregroundStyle(.secondary)
            }
            ForEach(items) { item in
                row(item)
            }
            if !staleMembers.isEmpty {
                Text("未交卸告警：" + staleMembers.map { $0.name }.joined(separator: "、") + "（报告疑似忘交）")
                    .font(.caption)
                    .foregroundColor(.orange)
            }
        }
    }

    private func row(_ item: QueueItem) -> some View {
        let detail = [item.owner.isEmpty ? nil : "owner \(item.owner)",
                      item.title.isEmpty ? nil : item.title,
                      item.state.isEmpty ? nil : item.state]
            .compactMap { $0 }
            .joined(separator: " · ")
        return HStack(spacing: 6) {
            stateBadge(item)
            VStack(alignment: .leading, spacing: 1) {
                Text(item.id.isEmpty ? "（无任务 token）" : item.id)
                    .font(.caption.weight(.semibold))
                if !detail.isEmpty {
                    Text(detail)
                        .font(.caption2)
                        .foregroundStyle(.secondary)
                        .lineLimit(1)
                        .truncationMode(.tail)
                }
            }
            Spacer()
            if item.isExempt {
                Text("已完工待销账")
                    .font(.caption2)
                    .foregroundStyle(.secondary)
            }
        }
        // O121 已完工待销账：整行灰显，不算占用。
        .opacity(item.isExempt ? 0.55 : 1)
    }

    private func stateBadge(_ item: QueueItem) -> some View {
        let (text, color): (String, Color) = item.isExempt
            ? ("销账", .gray)
            : (QueueItem.isNonBlockingOwner(item.owner) ? "等 \(item.owner.isEmpty ? "外部" : item.owner)" : "排队", .blue)
        return Text(text)
            .font(.caption2.weight(.semibold))
            .padding(.horizontal, 5)
            .padding(.vertical, 1)
            .background(color.opacity(0.18))
            .foregroundColor(color)
            .cornerRadius(4)
    }
}
