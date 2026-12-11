import SwiftUI

/// 分区①：部门池聚合视图（O122-① / O125-①）。
/// 每池一行「池名 · 忙 X/Y · 空闲 Z」；全忙整行强调色（与磁盘告警同一视觉语义）；
/// 行可展开显示该池成员明细（复用 MemberRow）；池行右键「复制调度信息」。
struct DepartmentPoolView: View {
    let pools: [DepartmentPool]
    /// 任务工作区根（成员任务目录在 `<task_root>/<TASK-ID>/`）。
    let taskRoot: String
    let queueOccupiedNames: Set<String>
    @State private var expandedPools: Set<String> = []

    var body: some View {
        VStack(alignment: .leading, spacing: 6) {
            sectionTitle("部门池")
            if pools.isEmpty {
                Text("（无成员数据）").font(.caption).foregroundStyle(.secondary)
            }
            ForEach(pools) { pool in
                poolSection(pool)
            }
        }
    }

    private func poolSection(_ pool: DepartmentPool) -> some View {
        VStack(alignment: .leading, spacing: 2) {
            poolRow(pool)
            if expandedPools.contains(pool.name) {
                ForEach(pool.members) { m in
                    MemberRow(member: m, taskRoot: taskRoot, queueOccupiedNames: queueOccupiedNames)
                        .padding(.leading, 14)
                }
            }
        }
    }

    private func poolRow(_ pool: DepartmentPool) -> some View {
        let expanded = expandedPools.contains(pool.name)
        return HStack(spacing: 6) {
            Image(systemName: expanded ? "chevron.down" : "chevron.right")
                .font(.caption2.weight(.semibold))
                .foregroundStyle(.secondary)
                .frame(width: 12)
            Text("\(pool.name) · 忙 \(pool.busyCount)/\(pool.members.count) · 空闲 \(pool.idleCount)")
                .font(.callout.weight(pool.isFullyBusy ? .semibold : .regular))
                .foregroundColor(pool.isFullyBusy ? .red : .primary)
            if pool.isFullyBusy {
                Text("全忙")
                    .font(.caption2.weight(.semibold))
                    .padding(.horizontal, 5)
                    .padding(.vertical, 1)
                    .background(Color.red.opacity(0.15))
                    .foregroundColor(.red)
                    .cornerRadius(4)
            }
            Spacer()
        }
        .contentShape(Rectangle())
        .onTapGesture { toggle(pool.name) }
        .contextMenu {
            Button("复制调度信息") {
                KOSDataService.copyDispatchSummary(KOSDataService.dispatchSummaryText(for: pool))
            }
        }
    }

    private func toggle(_ name: String) {
        if expandedPools.contains(name) {
            expandedPools.remove(name)
        } else {
            expandedPools.insert(name)
        }
    }
}
