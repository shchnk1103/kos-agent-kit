import Foundation

/// O124 / O121：KOS 排队登记（QUEUE.json）容错模型。
/// 契约来源：tools/kos-board.py `_queue_owners()` 与 scripts/kos_q.py（items[] 条目：
/// id / zone / rank / state / next / owner / hold / title / touched）。
/// 缺失 / 空文件 / 损坏 JSON 一律回空态，不报错。
struct QueueItem: Codable, Hashable, Identifiable {
    /// 任务 token（QUEUE.json "id"）。
    var id: String
    var zone: String
    var owner: String
    var title: String
    var state: String
    var next: String
    var hold: String
    var rank: Int?
    var touched: String
    /// O121 豁免：任务目录 reports/*.md 存在首 token 为 DONE/PASS 的终态报告（加载时判定）。
    /// 非 queue 区项不参与占用表达，恒为 false。
    var isExempt: Bool

    /// 与脚本 _queue_owners 一致：owner 属于 PM/Human/Jack（不区分大小写）不算真实队列占用。
    static let nonBlockingOwners: Set<String> = ["pm", "human", "jack"]

    init(id: String = "", zone: String = "", owner: String = "", title: String = "",
         state: String = "", next: String = "", hold: String = "", rank: Int? = nil,
         touched: String = "", isExempt: Bool = false) {
        self.id = id
        self.zone = zone
        self.owner = owner
        self.title = title
        self.state = state
        self.next = next
        self.hold = hold
        self.rank = rank
        self.touched = touched
        self.isExempt = isExempt
    }

    init(from decoder: Decoder) throws {
        let c = try decoder.container(keyedBy: CodingKeys.self)
        id = try c.decodeIfPresent(String.self, forKey: .id) ?? ""
        zone = try c.decodeIfPresent(String.self, forKey: .zone) ?? ""
        owner = try c.decodeIfPresent(String.self, forKey: .owner) ?? ""
        title = try c.decodeIfPresent(String.self, forKey: .title) ?? ""
        state = try c.decodeIfPresent(String.self, forKey: .state) ?? ""
        next = try c.decodeIfPresent(String.self, forKey: .next) ?? ""
        hold = try c.decodeIfPresent(String.self, forKey: .hold) ?? ""
        rank = try c.decodeIfPresent(Int.self, forKey: .rank)
        touched = try c.decodeIfPresent(String.self, forKey: .touched) ?? ""
        isExempt = false
    }

    enum CodingKeys: String, CodingKey {
        case id, zone, owner, title, state, next, hold, rank, touched
    }

    static func isNonBlockingOwner(_ owner: String) -> Bool {
        nonBlockingOwners.contains(owner.lowercased())
    }

    /// 真实队列占用（_queue_owners 语义的 App 端复现）：
    /// zone == "queue" 且 owner 非空且未命中 O121 豁免，
    /// 且 owner 不属于 pm/human/jack 非阻塞名单。
    var isOccupying: Bool {
        zone == "queue" && !owner.isEmpty && !isExempt && !QueueItem.isNonBlockingOwner(owner)
    }
}

/// QUEUE.json 顶层快照（顶层键：focus / items[]）。
struct QueueSnapshot: Codable, Hashable {
    var focus: String
    var items: [QueueItem]

    init(focus: String = "", items: [QueueItem] = []) {
        self.focus = focus
        self.items = items
    }

    init(from decoder: Decoder) throws {
        let c = try decoder.container(keyedBy: CodingKeys.self)
        focus = try c.decodeIfPresent(String.self, forKey: .focus) ?? ""
        items = try c.decodeIfPresent([QueueItem].self, forKey: .items) ?? []
    }

    enum CodingKeys: String, CodingKey {
        case focus, items
    }

    /// 空态（文件缺失 / 空 / 损坏时的统一回退值）。
    static let empty = QueueSnapshot()

    /// 排队区条目（zone == "queue"，含 O121 已完工待销账灰显项）。
    var queueItems: [QueueItem] {
        items.filter { $0.zone == "queue" }
    }

    /// O121 判据（与 tools/kos-board.py `_task_has_terminal_report` 一致）：
    /// `<task_root>/<taskID>/reports/*.md` 任一文件首行 strip 后按空白切分的
    /// 首 token 属于 {DONE, PASS} 即视为已完工待销账。
    ///
    /// KOS-HOME-MIGRATION-001：这里读的是**任务工作区根**（任务/报告目录），
    /// 不是看板根——迁移 Step 3 之前两者是分开的。
    static let terminalReportTokens: Set<String> = ["DONE", "PASS"]

    static func taskHasTerminalReport(taskID: String, taskRoot: String) -> Bool {
        guard !taskID.isEmpty, !taskRoot.isEmpty else { return false }
        let reportsDir = taskRoot + "/" + taskID + "/reports"
        let fm = FileManager.default
        guard let entries = try? fm.contentsOfDirectory(atPath: reportsDir) else { return false }
        for name in entries where name.hasSuffix(".md") {
            guard let handle = FileHandle(forReadingAtPath: reportsDir + "/" + name) else { continue }
            defer { try? handle.close() }
            let head = handle.readData(ofLength: 512)
            guard let line = String(data: head, encoding: .utf8)?
                .components(separatedBy: .newlines).first else { continue }
            // 与 Python `readline().strip().split()[:1]` 一致：任意空白切分取首 token。
            let token = line.split(whereSeparator: { $0.isWhitespace }).first.map(String.init)
            if let token, terminalReportTokens.contains(token) {
                return true
            }
        }
        return false
    }

    /// 从单个文件加载（调用方先按查找顺序选定文件）：
    /// 文件缺失 / 读取失败 / JSON 损坏 → 返回 .empty（不抛错、不写任何文件）。
    /// 加载时按 O121 判据为每个条目计算豁免标志。
    /// - taskRoot：任务工作区根（用于豁免判定：读 `<task_root>/<taskID>/reports`）。
    static func load(fromPath path: String, taskRoot: String) -> QueueSnapshot {
        guard FileManager.default.fileExists(atPath: path),
              let data = FileManager.default.contents(atPath: path),
              let snap = try? JSONDecoder().decode(QueueSnapshot.self, from: data) else {
            return .empty
        }
        var items = snap.items
        for i in items.indices where items[i].zone == "queue" {
            items[i].isExempt = taskHasTerminalReport(taskID: items[i].id, taskRoot: taskRoot)
        }
        return QueueSnapshot(focus: snap.focus, items: items)
    }
}
