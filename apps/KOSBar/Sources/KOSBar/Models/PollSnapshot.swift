import Foundation

/// kos_pm_poll.py --json 的 disk 块（实测契约：available_gib / total_gib / used_percent / low_disk_warning）。
struct DiskInfo: Codable, Hashable {
    /// 严格小于该阈值（GiB）视为低空间（与 kos_pm_poll.py LOW_DISK_GIB 一致）。
    static let lowThresholdGIB = 15.0

    var availableGib: Double
    var totalGib: Double
    var usedPercent: Double
    var lowDiskWarning: Bool

    enum CodingKeys: String, CodingKey {
        case availableGib = "available_gib"
        case totalGib = "total_gib"
        case usedPercent = "used_percent"
        case lowDiskWarning = "low_disk_warning"
    }

    init(availableGib: Double = 0, totalGib: Double = 0, usedPercent: Double = 0, lowDiskWarning: Bool = false) {
        self.availableGib = availableGib
        self.totalGib = totalGib
        self.usedPercent = usedPercent
        self.lowDiskWarning = lowDiskWarning
    }

    init(from decoder: Decoder) throws {
        let c = try decoder.container(keyedBy: CodingKeys.self)
        availableGib = try c.decodeIfPresent(Double.self, forKey: .availableGib) ?? 0
        totalGib = try c.decodeIfPresent(Double.self, forKey: .totalGib) ?? 0
        usedPercent = try c.decodeIfPresent(Double.self, forKey: .usedPercent) ?? 0
        lowDiskWarning = try c.decodeIfPresent(Bool.self, forKey: .lowDiskWarning) ?? false
    }

    /// 与脚本侧 < 15 GiB 语义一致（严格小于）。
    static func isBelowThreshold(_ availableGib: Double) -> Bool {
        availableGib < lowThresholdGIB
    }
}

/// kos_pm_poll.py --json 的 recent_reports[i]。
struct RecentReport: Codable, Hashable, Identifiable {
    var path: String
    var modifiedAt: String
    var status: String
    var sha256: String
    var suggestions: String

    enum CodingKeys: String, CodingKey {
        case path
        case modifiedAt = "modified_at"
        case status
        case sha256
        case suggestions
    }

    init(path: String = "", modifiedAt: String = "", status: String = "", sha256: String = "", suggestions: String = "") {
        self.path = path
        self.modifiedAt = modifiedAt
        self.status = status
        self.sha256 = sha256
        self.suggestions = suggestions
    }

    init(from decoder: Decoder) throws {
        let c = try decoder.container(keyedBy: CodingKeys.self)
        path = try c.decodeIfPresent(String.self, forKey: .path) ?? ""
        modifiedAt = try c.decodeIfPresent(String.self, forKey: .modifiedAt) ?? ""
        status = try c.decodeIfPresent(String.self, forKey: .status) ?? ""
        sha256 = try c.decodeIfPresent(String.self, forKey: .sha256) ?? ""
        suggestions = try c.decodeIfPresent(String.self, forKey: .suggestions) ?? ""
    }

    var id: String { path + "#" + modifiedAt }
}

/// kos_pm_poll.py --json 顶层快照（实测顶层键：work_dir / generated_at / recent_reports / active_lines / idle_count / disk）。
struct PollSnapshot: Codable, Hashable {
    var workDir: String
    var generatedAt: String
    var recentReports: [RecentReport]
    var activeLines: [MemberRecord]
    var idleCount: Int
    var disk: DiskInfo

    enum CodingKeys: String, CodingKey {
        case workDir = "work_dir"
        case generatedAt = "generated_at"
        case recentReports = "recent_reports"
        case activeLines = "active_lines"
        case idleCount = "idle_count"
        case disk
    }

    init(workDir: String = "", generatedAt: String = "", recentReports: [RecentReport] = [],
         activeLines: [MemberRecord] = [], idleCount: Int = 0, disk: DiskInfo = DiskInfo()) {
        self.workDir = workDir
        self.generatedAt = generatedAt
        self.recentReports = recentReports
        self.activeLines = activeLines
        self.idleCount = idleCount
        self.disk = disk
    }

    init(from decoder: Decoder) throws {
        let c = try decoder.container(keyedBy: CodingKeys.self)
        workDir = try c.decodeIfPresent(String.self, forKey: .workDir) ?? ""
        generatedAt = try c.decodeIfPresent(String.self, forKey: .generatedAt) ?? ""
        recentReports = try c.decodeIfPresent([RecentReport].self, forKey: .recentReports) ?? []
        activeLines = try c.decodeIfPresent([MemberRecord].self, forKey: .activeLines) ?? []
        idleCount = try c.decodeIfPresent(Int.self, forKey: .idleCount) ?? 0
        disk = try c.decodeIfPresent(DiskInfo.self, forKey: .disk) ?? DiskInfo()
    }
}
