import XCTest
@testable import KOSBar

/// KOS-HOME-MIGRATION-001（Step 2 KOSBar 侧）回归单测：
/// - env（KOS_STATE_HOME / KOS_WORK_DIR）→ 看板根的三级归一（v → v/kanban → v 原值）
/// - fail-closed：env 指向不存在目录时不回落、不被自动发现顶掉
/// - fallback：env 全未设时 workDir 与迁移前逐字相同
/// - 显式（UserDefaults）优先于 env
/// - 看板根 / 任务根分离（任务与报告目录迁移 Step 3 之前仍在旧根）
///
/// 全部用临时 fixture 目录，不碰真实 `~/.kos` / `~/.kos-work`。
final class StateHomeResolutionTests: XCTestCase {

    private var tempRoot: URL!

    override func setUpWithError() throws {
        tempRoot = URL(fileURLWithPath: NSTemporaryDirectory())
            .appendingPathComponent("kosbar-statehome-\(UUID().uuidString)", isDirectory: true)
        try FileManager.default.createDirectory(at: tempRoot, withIntermediateDirectories: true)
    }

    override func tearDownWithError() throws {
        try? FileManager.default.removeItem(at: tempRoot)
    }

    private func freshDefaults() -> UserDefaults {
        let name = "kosbar-statehome-\(UUID().uuidString)"
        let d = UserDefaults(suiteName: name)!
        d.removePersistentDomain(forName: name)
        return d
    }

    /// 在指定目录下造 `KOS-ROLES-001/BOARD.md`（一个有效的看板/工作区标记），返回该目录。
    @discardableResult
    private func makeBoard(at dir: URL, modified: Date? = nil) -> URL {
        let board = dir.appendingPathComponent(SettingsStore.workDirMarker)
        try? FileManager.default.createDirectory(at: board.deletingLastPathComponent(),
                                                 withIntermediateDirectories: true)
        FileManager.default.createFile(atPath: board.path, contents: Data("# board\n".utf8))
        if let date = modified {
            try? FileManager.default.setAttributes([.modificationDate: date], ofItemAtPath: board.path)
        }
        return dir
    }

    /// 旧任务根（`<tempRoot>/kos-work/<project>`，与生产 `~/.kos-work/<project>` 同形）。
    private func makeLegacyProject(_ name: String, modified: Date? = nil) -> URL {
        makeBoard(at: tempRoot.appendingPathComponent("kos-work").appendingPathComponent(name),
                  modified: modified)
    }

    private func kosWorkRoot() -> String {
        tempRoot.appendingPathComponent("kos-work").path
    }

    // MARK: - env → 看板根（三级归一）

    func testEnvPointingAtKanbanRootIsUsedAsIs() {
        // 现场形态一：env 值本身就是看板根（含 KOS-ROLES-001/BOARD.md）。
        let boardRoot = makeBoard(at: tempRoot.appendingPathComponent("kanban-root"))
        let store = SettingsStore(defaults: freshDefaults(),
                                  kosWorkRoot: kosWorkRoot(),
                                  env: [SettingsStore.envKeyStateHome: boardRoot.path])
        XCTAssertEqual(store.workDir, boardRoot.path)
        XCTAssertTrue(store.isWorkDirValid())
    }

    func testEnvPointingAtStateRootResolvesKanbanSubdir() {
        // 现场形态二（真实迁移 Step 1）：KOS_STATE_HOME=~/.kos，看板在 <值>/kanban 下。
        let stateRoot = tempRoot.appendingPathComponent("new-state")
        makeBoard(at: stateRoot.appendingPathComponent("kanban"))
        let store = SettingsStore(defaults: freshDefaults(),
                                  kosWorkRoot: kosWorkRoot(),
                                  env: [SettingsStore.envKeyStateHome: stateRoot.path])
        XCTAssertEqual(store.workDir, stateRoot.appendingPathComponent("kanban").path,
                       "env 值本身不是看板根、其 kanban 子目录是 → 必须落到 kanban 子目录，否则读到空看板")
        XCTAssertTrue(store.isWorkDirValid())
    }

    func testResolveKanbanDirPreservesTildeStyle() {
        // 纯函数：返回值保持 env 值的书写风格（设置界面直接显示，不变形为绝对路径）。
        let exists: (String) -> Bool = { $0 == "/Users/doubleshy0n/.kos/kanban/KOS-ROLES-001/BOARD.md" }
        XCTAssertEqual(SettingsStore.resolveKanbanDir(from: "~/.kos", fileExists: exists),
                       "~/.kos/kanban")
        // 两者都不含标记 → 原值透传（不回落）。
        XCTAssertEqual(SettingsStore.resolveKanbanDir(from: "~/nowhere", fileExists: { _ in false }),
                       "~/nowhere")
    }

    // MARK: - fail-closed：env 无效不回落、不被自动发现顶掉

    func testEnvPointingAtMissingDirFailsClosedAndIsNotAutoDiscovered() {
        // 自动发现有一个好候选——但 env 来源的值不得被它顶掉（否则 env 等于没用）。
        let discovered = makeLegacyProject("Universe-Keyboard")
        let missing = tempRoot.appendingPathComponent("does-not-exist").path

        let defaults = freshDefaults()
        let store = SettingsStore(defaults: defaults,
                                  kosWorkRoot: kosWorkRoot(),
                                  env: [SettingsStore.envKeyStateHome: missing])

        XCTAssertEqual(store.workDir, missing,
                       "env 指向不存在目录 → 保留 env 原值并明确报错，不静默回落到自动发现（\(discovered.lastPathComponent)）")
        XCTAssertFalse(store.isWorkDirValid(), "无效 env 值应交给 isWorkDirValid 明确报错")
        XCTAssertNil(defaults.string(forKey: "kosbar.workDir"),
                     "env 未生效的值不得写入 UserDefaults（否则下次启动会抢在 env 之前成为显式值）")
    }

    // MARK: - fallback：env 全未设，与迁移前逐字相同

    func testUnsetEnvKeepsLegacyFallbackVerbatim() {
        // aujourd'hui 的默认值就是 "~/.kos-work/Universe-Keyboard"（原样字符串，未展开）。
        let store = SettingsStore(defaults: freshDefaults(),
                                  kosWorkRoot: kosWorkRoot(),   // 空目录 → 自动发现无候选
                                  env: [:])
        XCTAssertEqual(store.workDir, "~/.kos-work/Universe-Keyboard",
                       "env 全未设时 fallback 必须与迁移前逐字相同")
    }

    func testUnsetEnvStillAutoDiscoversLikeBefore() {
        // fallback 来源保留今天的自动纠正行为：默认值无效 → 自动发现最近活跃项目。
        // 注意：isValidWorkDir 展开 "~/.kos-work/Universe-Keyboard" 时会命中真实系统路径。
        // 注入 fileExists，只认 fixture 目录下的路径，屏蔽对真实 ~ 的访问，保证单测隔离。
        let expected = makeLegacyProject("Universe-Keyboard")
        // 只有 fixture 目录下存在的路径才返回 true。
        let fixtureExists: (String) -> Bool = { path in
            path.hasPrefix(self.tempRoot.path) && FileManager.default.fileExists(atPath: path)
        }
        let store = SettingsStore(defaults: freshDefaults(),
                                  kosWorkRoot: kosWorkRoot(),
                                  fileExists: fixtureExists,
                                  env: [:])
        XCTAssertEqual(store.workDir, expected.path,
                       "fallback 来源应保持今天的自动发现纠正行为")
    }

    // MARK: - 优先级：显式 > KOS_STATE_HOME > KOS_WORK_DIR

    func testStoredWorkDirTakesPrecedenceOverEnv() {
        let stored = makeBoard(at: tempRoot.appendingPathComponent("stored-root"))
        let envRoot = makeBoard(at: tempRoot.appendingPathComponent("env-root"))
        let defaults = freshDefaults()
        defaults.set(stored.path, forKey: "kosbar.workDir")

        let store = SettingsStore(defaults: defaults,
                                  kosWorkRoot: kosWorkRoot(),
                                  env: [SettingsStore.envKeyStateHome: envRoot.path])
        XCTAssertEqual(store.workDir, stored.path, "显式（UserDefaults）优先于 env")
    }

    func testKosWorkDirEnvUsedWhenStateHomeUnset() {
        let boardRoot = makeBoard(at: tempRoot.appendingPathComponent("legacy-work-dir"))
        let store = SettingsStore(defaults: freshDefaults(),
                                  kosWorkRoot: kosWorkRoot(),
                                  env: [SettingsStore.envKeyWorkDir: boardRoot.path])
        XCTAssertEqual(store.workDir, boardRoot.path)
    }

    func testStateHomeTakesPrecedenceOverWorkDirEnv() {
        let stateBoard = makeBoard(at: tempRoot.appendingPathComponent("new-state/kanban"))
        let legacyBoard = makeBoard(at: tempRoot.appendingPathComponent("legacy-root"))
        let store = SettingsStore(defaults: freshDefaults(),
                                  kosWorkRoot: kosWorkRoot(),
                                  env: [SettingsStore.envKeyStateHome: tempRoot.appendingPathComponent("new-state").path,
                                        SettingsStore.envKeyWorkDir: legacyBoard.path])
        XCTAssertEqual(store.workDir, stateBoard.path,
                       "KOS_STATE_HOME 优先于 KOS_WORK_DIR（与 kos_state_home.py 一致）")
    }

    // MARK: - 看板根 / 任务根分离（迁移 Step 3 之前）

    func testEnvSourceSeparatesTaskRootAndDoesNotPersist() {
        // 看板已迁到新现场；任务/报告目录仍在旧根。
        let stateRoot = tempRoot.appendingPathComponent("new-state")
        makeBoard(at: stateRoot.appendingPathComponent("kanban"))
        let legacyTaskRoot = makeLegacyProject("Universe-Keyboard")

        let defaults = freshDefaults()
        let store = SettingsStore(defaults: defaults,
                                  kosWorkRoot: kosWorkRoot(),
                                  env: [SettingsStore.envKeyStateHome: stateRoot.path])

        XCTAssertEqual(store.workDir, stateRoot.appendingPathComponent("kanban").path,
                       "看板根走新现场")
        XCTAssertEqual(store.taskRoot, legacyTaskRoot.path,
                       "任务根仍是旧根（任务与报告目录迁移 Step 3 之前不动）")
        XCTAssertTrue(store.usesSeparateTaskRoot)
        XCTAssertNil(defaults.string(forKey: "kosbar.workDir"),
                     "env 派生的看板根不得落盘，否则下次启动变成显式值、抢在 env 之前")
    }

    func testLegacyTaskRootPicksMostRecentlyActiveProject() {
        makeLegacyProject("Alpha", modified: Date(timeIntervalSinceNow: -3600))
        let newer = makeLegacyProject("Beta", modified: Date(timeIntervalSinceNow: -60))
        XCTAssertEqual(SettingsStore.legacyTaskRoot(kosWorkRoot: kosWorkRoot()), newer.path)
    }

    func testUnsetEnvTaskRootEqualsKanbanRoot() {
        let valid = makeLegacyProject("Universe-Keyboard")
        let defaults = freshDefaults()
        defaults.set(valid.path, forKey: "kosbar.workDir")
        let store = SettingsStore(defaults: defaults, kosWorkRoot: kosWorkRoot(), env: [:])

        XCTAssertEqual(store.taskRoot, store.workDir, "env 未设时任务根与看板根是同一个（今天的行为）")
        XCTAssertFalse(store.usesSeparateTaskRoot)
    }

    func testManualSwitchClearsEnvDerivedTaskRoot() {
        // 用户在设置界面手工指定新看板根后，env 派生的旧任务根随之失效（不再偷偷指向旧根）。
        let stateRoot = tempRoot.appendingPathComponent("new-state")
        makeBoard(at: stateRoot.appendingPathComponent("kanban"))
        makeLegacyProject("Universe-Keyboard")
        let chosen = makeBoard(at: tempRoot.appendingPathComponent("chosen-root"))

        let store = SettingsStore(defaults: freshDefaults(),
                                  kosWorkRoot: kosWorkRoot(),
                                  env: [SettingsStore.envKeyStateHome: stateRoot.path])
        XCTAssertTrue(store.usesSeparateTaskRoot)

        store.workDir = chosen.path
        XCTAssertFalse(store.usesSeparateTaskRoot)
        XCTAssertEqual(store.taskRoot, chosen.path,
                       "手工换看板根后任务根跟随看板根（用户明确指定了完整工作区）")
    }
}
