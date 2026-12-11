import AppKit
import SwiftUI

/// 分区②：最近落盘报告流（modified_at 降序；点击 Finder 定位，右键/双击默认编辑器打开）。
struct ReportListView: View {
  let reports: [RecentReport]
  /// 任务工作区根（报告落在 `<task_root>/<TASK-ID>/reports/`）。
  /// KOS-HOME-MIGRATION-001：看板根切到新现场后，报告目录迁移 Step 3 之前仍在旧根。
  let taskRoot: String

  var body: some View {
    let sorted = Self.formalReports(reports, taskRoot: taskRoot)
    return VStack(alignment: .leading, spacing: 6) {
      sectionTitle("最近落盘报告")
      if sorted.isEmpty {
        Text(reports.isEmpty ? "（窗口内无新报告）" : "（窗口内无终态报告）").font(.caption).foregroundStyle(.secondary)
      }
      ForEach(sorted) { r in
        row(r)
      }
    }
  }

  /// Receipts and nonterminal milestone rows remain on disk but do not enter
  /// the formal recent-report feed.
  static func formalReports(_ reports: [RecentReport], taskRoot: String) -> [RecentReport] {
    reports
      .filter { report in
        guard
          let content = try? String(
            contentsOf: URL(fileURLWithPath: taskRoot).appendingPathComponent(report.path),
            encoding: .utf8
          )
        else { return true } // 文件暂时不可读时保留原有记录。
        return ReportFormat.isTerminalReport(content)
      }
      .sorted { $0.modifiedAt > $1.modifiedAt }
  }

  private func row(_ r: RecentReport) -> some View {
    let fileURL = URL(fileURLWithPath: taskRoot + "/" + r.path)
    return HStack(spacing: 6) {
      Text(r.status.isEmpty ? "?" : r.status)
        .font(.caption2.weight(.semibold))
        .padding(.horizontal, 5)
        .padding(.vertical, 1)
        .background(Self.statusColor(r.status).opacity(0.18))
        .foregroundColor(Self.statusColor(r.status))
        .cornerRadius(4)
      VStack(alignment: .leading, spacing: 1) {
        Text(Self.middleTruncated(r.path))
          .font(.caption)
          .lineLimit(1)
        if !r.suggestions.isEmpty, r.suggestions.lowercased() != "ok" {
          Text(r.suggestions)
            .font(.caption2)
            .foregroundColor(.orange)
            .lineLimit(2)
        }
      }
      Spacer()
      Text(TimeFormatting.relativeTime(r.modifiedAt) ?? r.modifiedAt.description)
        .font(.caption2)
        .foregroundStyle(.secondary)
    }
    .contentShape(Rectangle())
    .onTapGesture(count: 2) { open(fileURL) }
    .onTapGesture { reveal(fileURL) }
    .contextMenu {
      Button("用默认编辑器打开") { open(fileURL) }
      Button("在 Finder 中定位") { reveal(fileURL) }
    }
  }

  private func reveal(_ url: URL) {
    NSWorkspace.shared.activateFileViewerSelecting([url])
  }

  private func open(_ url: URL) {
    NSWorkspace.shared.open(url)
  }

  static func statusColor(_ status: String) -> Color {
    switch ReportFormat.colorName(status) {
    case "pass": return .green
    case "fail": return .red
    case "done": return .blue
    case "review": return .indigo
    case "warning": return .orange
    default: return .gray
    }
  }

  /// 长路径截断中段：KOS-XXX-001/reports/…-r1.md
  static func middleTruncated(_ path: String, maxCharacters: Int = 44) -> String {
    guard path.count > maxCharacters else { return path }
    let head = maxCharacters / 2 - 2
    let tail = maxCharacters - head - 3
    return String(path.prefix(head)) + "…" + String(path.suffix(tail))
  }
}
