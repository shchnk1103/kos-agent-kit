import Foundation

/// 菜单栏标题计算（纯函数，供单测）。
/// ready：`KOS <active>/<target>`；追加全忙池提示符 `⚠n`（O124）；
/// low_disk_warning 时再追加 ⚠️；数据错误/超时（active/target 缺失）：`KOS --/-`。
enum MenuBarLabel {
    static func title(active: Int?, target: Int?, lowDiskWarning: Bool, fullyBusyPools: Int = 0) -> String {
        guard let active, let target else { return "KOS --/-" }
        var text = "KOS \(active)/\(target)"
        if fullyBusyPools > 0 { text += " ⚠\(fullyBusyPools)" }
        if lowDiskWarning { text += " ⚠️" }
        return text
    }

    /// 菜单栏 tooltip：列出全忙池名（O124）与磁盘告警语义。
    static func tooltip(fullyBusyPoolNames: [String], lowDiskWarning: Bool) -> String {
        var lines: [String] = []
        if !fullyBusyPoolNames.isEmpty {
            lines.append("全忙池：\(fullyBusyPoolNames.joined(separator: "、"))")
        }
        if lowDiskWarning {
            lines.append("磁盘剩余 < \(Int(DiskInfo.lowThresholdGIB)) GiB")
        }
        return lines.isEmpty ? "KOS 看板" : lines.joined(separator: "\n")
    }

    /// 标题是否应渲染为红色（warning 态）。
    static func isWarning(active: Int?, target: Int?, lowDiskWarning: Bool) -> Bool {
        guard active != nil, target != nil else { return false }
        return lowDiskWarning
    }
}

/// 时间展示辅助（since 挂牌时长、报告相对时间）。
enum TimeFormatting {
    /// 脚本输出格式 "yyyy-MM-dd HH:mm"，无时区，按本地时区解析（设计稿 §7 尽力而为）。
    static let sinceFormatter: DateFormatter = {
        let f = DateFormatter()
        f.dateFormat = "yyyy-MM-dd HH:mm"
        f.timeZone = .current
        f.locale = Locale(identifier: "en_US_POSIX")
        return f
    }()

    static let reportFormatter: DateFormatter = {
        let f = DateFormatter()
        f.dateFormat = "yyyy-MM-dd'T'HH:mm:ssZ"
        f.locale = Locale(identifier: "en_US_POSIX")
        return f
    }()

    /// "2026-11-25 11:15" → "已挂 60 分钟"；解析失败返回 nil（调用方展示原文）。
    static func minutesSince(_ since: String, now: Date = Date()) -> String? {
        guard let d = sinceFormatter.date(from: since) else { return nil }
        let minutes = Int(now.timeIntervalSince(d) / 60)
        guard minutes >= 0 else { return nil }
        return "已挂 \(minutes) 分钟"
    }

    /// "2026-11-25T11:57:00+0800" → "3 分钟前"；解析失败返回 nil。
    static func relativeTime(_ iso: String, now: Date = Date()) -> String? {
        guard let d = reportFormatter.date(from: iso) else { return nil }
        let seconds = Int(now.timeIntervalSince(d))
        guard seconds >= 0 else { return nil }
        if seconds < 60 { return "刚刚" }
        if seconds < 3600 { return "\(seconds / 60) 分钟前" }
        if seconds < 86400 { return "\(seconds / 3600) 小时前" }
        return "\(seconds / 86400) 天前"
    }

    /// 备注列 done= 片段时间（"done=yyyy-MM-dd HH:mm"），解析失败返回 nil。
    static func doneTime(from note: String) -> Date? {
        guard let range = note.range(of: "done=") else { return nil }
        let raw = String(note[range.upperBound...]).prefix(16)
        return sinceFormatter.date(from: String(raw))
    }
}
