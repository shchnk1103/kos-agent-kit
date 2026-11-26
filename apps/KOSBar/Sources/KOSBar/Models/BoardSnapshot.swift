import Foundation

/// kos_board.py show --json 的 members[i]（亦复用于 pm_poll 的 active_lines[i]，line 仅为后者携带）。
struct MemberRecord: Codable, Hashable, Identifiable {
    var name: String
    var department: String
    var status: String
    var task: String
    var since: String
    var note: String
    var staleReportWarning: Bool
    /// 仅 active_lines 条目携带的线位号；members 条目为 nil。
    var line: Int?

    enum CodingKeys: String, CodingKey {
        case name, department, status, task, since, note, line
        case staleReportWarning = "stale_report_warning"
    }

    init(name: String = "", department: String = "", status: String = "", task: String = "",
         since: String = "", note: String = "", staleReportWarning: Bool = false, line: Int? = nil) {
        self.name = name
        self.department = department
        self.status = status
        self.task = task
        self.since = since
        self.note = note
        self.staleReportWarning = staleReportWarning
        self.line = line
    }

    init(from decoder: Decoder) throws {
        let c = try decoder.container(keyedBy: CodingKeys.self)
        name = try c.decodeIfPresent(String.self, forKey: .name) ?? ""
        department = try c.decodeIfPresent(String.self, forKey: .department) ?? ""
        status = try c.decodeIfPresent(String.self, forKey: .status) ?? ""
        task = try c.decodeIfPresent(String.self, forKey: .task) ?? ""
        since = try c.decodeIfPresent(String.self, forKey: .since) ?? ""
        note = try c.decodeIfPresent(String.self, forKey: .note) ?? ""
        staleReportWarning = try c.decodeIfPresent(Bool.self, forKey: .staleReportWarning) ?? false
        line = try c.decodeIfPresent(Int.self, forKey: .line)
    }

    var id: String { line.map { "\($0)-\(name)" } ?? name }
}

/// kos_board.py show --json 顶层快照。
/// 实测顶层键仅：work_dir / generated_at / members[]（无 lines / idle_members，空闲成员由 App 侧过滤 status == "空闲" 派生）。
struct BoardSnapshot: Codable, Hashable {
    var workDir: String
    var generatedAt: String
    var members: [MemberRecord]

    enum CodingKeys: String, CodingKey {
        case workDir = "work_dir"
        case generatedAt = "generated_at"
        case members
    }

    init(workDir: String = "", generatedAt: String = "", members: [MemberRecord] = []) {
        self.workDir = workDir
        self.generatedAt = generatedAt
        self.members = members
    }

    init(from decoder: Decoder) throws {
        let c = try decoder.container(keyedBy: CodingKeys.self)
        workDir = try c.decodeIfPresent(String.self, forKey: .workDir) ?? ""
        generatedAt = try c.decodeIfPresent(String.self, forKey: .generatedAt) ?? ""
        members = try c.decodeIfPresent([MemberRecord].self, forKey: .members) ?? []
    }

    /// 空闲成员一律由 App 侧从 members 过滤派生（设计稿 §1.2 修正项）。
    var idleMembers: [MemberRecord] {
        members.filter { $0.status == "空闲" }
    }
}

// MARK: - O124：部门池聚合（O122-① / O125-①）

/// 部门池：department 聚合结果（纯 App 端派生，脚本零改动）。
struct DepartmentPool: Hashable, Identifiable {
    let name: String
    let members: [MemberRecord]

    /// 工作中成员数（忙 X）。
    var busyCount: Int { members.filter { $0.status == "工作中" }.count }
    /// 空闲成员数（空闲 Z）。
    var idleCount: Int { members.filter { $0.status == "空闲" }.count }
    /// 全忙：池内全部成员工作中（空池不算）。
    var isFullyBusy: Bool { !members.isEmpty && busyCount == members.count }

    var id: String { name }
}

extension BoardSnapshot {
    /// department 缺失 / 为空的成员归入的兜底池名（不丢行）。
    static let ungroupedPoolName = "未分组"

    /// 按 department 聚合为部门池（保持出现顺序，PM 组置顶——与既有的 grouped() 排序语义一致）。
    func poolsByDepartment() -> [DepartmentPool] {
        var order: [String] = []
        var dict: [String: [MemberRecord]] = [:]
        for m in members {
            let key = m.department.trimmingCharacters(in: .whitespaces).isEmpty
                ? Self.ungroupedPoolName : m.department
            if dict[key] == nil { order.append(key) }
            dict[key, default: []].append(m)
        }
        order.sort { lhs, rhs in
            (lhs.contains("PM") ? 0 : 1) < (rhs.contains("PM") ? 0 : 1)
        }
        return order.compactMap { key in dict[key].map { DepartmentPool(name: key, members: $0) } }
    }
}
