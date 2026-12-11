import Foundation

/// 报告首行的状态决定是否进入最近报告列表。
enum ReportFormat {
    static let terminalStatuses: Set<String> = [
        "APPROVE", "BLOCKED", "CHANGES_REQUESTED", "CONDITIONAL", "DONE",
        "FAIL", "PARTIAL", "PASS", "STOPPED", "WAITING_CI",
    ]

    static func isTerminalReport(_ text: String) -> Bool {
        let first = String(text.split(separator: "\n", omittingEmptySubsequences: false).first ?? "")
            .trimmingCharacters(in: .whitespacesAndNewlines)
        let status = String(first.prefix { $0.isASCII && ($0.isLetter || $0 == "_") }).uppercased()
        let lower = first.lowercased()
        return terminalStatuses.contains(status)
            && !lower.contains("in progress") && !first.contains("进行中")
    }

    static func colorName(_ status: String) -> String {
        switch status.trimmingCharacters(in: .whitespacesAndNewlines).uppercased() {
        case "PASS": return "pass"
        case "FAIL", "STOPPED": return "fail"
        case "DONE": return "done"
        case "BLOCKED", "PARTIAL": return "warning"
        case "APPROVE", "CHANGES_REQUESTED", "CONDITIONAL", "WAITING_CI": return "review"
        default: return "unknown"
        }
    }
}
