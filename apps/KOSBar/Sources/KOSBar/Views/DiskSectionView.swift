import SwiftUI

/// 分区③：磁盘剩余空间（used_percent 条形 + 剩余/总量；低空间红色横幅另见 banner）。
struct DiskSectionView: View {
    let disk: DiskInfo

    var body: some View {
        VStack(alignment: .leading, spacing: 6) {
            sectionTitle("磁盘空间")
            HStack {
                ProgressView(value: max(0, min(100, disk.usedPercent)), total: 100)
                    .tint(disk.lowDiskWarning ? Color.red : Color.blue)
                Text("剩余 \(String(format: "%.1f", disk.availableGib)) GiB / \(String(format: "%.1f", disk.totalGib)) GiB")
                    .font(.caption)
                    .foregroundStyle(.secondary)
                    .fixedSize()
            }
            if disk.lowDiskWarning {
                Text("低空间告警：可用 < \(Int(DiskInfo.lowThresholdGIB)) GiB")
                    .font(.caption)
                    .foregroundColor(.red)
            }
            // O114：告警语义透明化——阈值静态标注（与脚本 LOW_DISK_GIB 一致）。
            Text("预警阈值：\(Int(DiskInfo.lowThresholdGIB)) GiB（可用 < 阈值即告警）")
                .font(.caption2)
                .foregroundStyle(.secondary)
        }
    }
}
