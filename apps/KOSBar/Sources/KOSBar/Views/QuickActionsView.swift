import SwiftUI
import AppKit

/// 分区④：快捷操作（刷新 / 释放卡住牌子 / 切换项目目录 / 折叠设置）。
struct QuickActionsView: View {
    @EnvironmentObject var model: AppModel
    @State private var showReleaseSheet = false
    @State private var showSettings = false

    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            sectionTitle("快捷操作")
            HStack(spacing: 10) {
                Button("刷新") { model.refresh(force: true) }
                Button("复制调度摘要") { model.copyPoolsDispatchSummary() }
                    .disabled(model.pools.isEmpty)
                Button("释放卡住牌子") { showReleaseSheet = true }
                    .disabled(model.stuckPlateCandidates.isEmpty)
                Button("切换项目目录") { chooseDirectory() }
                Button(showSettings ? "收起设置" : "设置") { showSettings.toggle() }
            }
            .controlSize(.small)

            if showSettings {
                settingsRows
            }
        }
        .sheet(isPresented: $showReleaseSheet) {
            ReleasePlateSheet()
        }
    }

    private var settingsRows: some View {
        VStack(alignment: .leading, spacing: 6) {
            HStack {
                Text("kit 根目录").font(.caption).fixedSize()
                TextField("如 /Users/you/Dev/kos-agent-kit", text: $model.settings.kitRoot)
                    .font(.caption)
            }
            // KOS-BAR-AUTODISCOVER-001（O117）：只读展示当前实际命中的根路径与来源
            Group {
                if let hit = model.settings.resolvedKitRootWithSource() {
                    Text("当前命中：\(hit.root)（来源：\(hit.source)）")
                        .font(.caption2).foregroundColor(.secondary)
                } else {
                    Text("未找到 kos-agent-kit 根目录（需含 scripts/kos_pm_poll.py）")
                        .font(.caption2).foregroundColor(.red)
                }
            }
            HStack {
                Text("python3 路径").font(.caption).fixedSize()
                TextField("/usr/bin/python3", text: $model.settings.pythonPath)
                    .font(.caption)
            }
            HStack {
                Text("回看窗口(分)").font(.caption).fixedSize()
                Stepper("\(model.settings.minutes)", value: $model.settings.minutes, in: 1...240)
                    .font(.caption)
            }
            HStack {
                Text("目标线位").font(.caption).fixedSize()
                Stepper("\(model.settings.target)", value: $model.settings.target, in: 1...16)
                    .font(.caption)
            }
            Button("应用设置并刷新") { model.refresh(force: true) }
                .controlSize(.small)
        }
        .padding(8)
        .background(Color.secondary.opacity(0.08))
        .cornerRadius(8)
    }

    private func chooseDirectory() {
        let panel = NSOpenPanel()
        panel.canChooseDirectories = true
        panel.canChooseFiles = false
        panel.allowsMultipleSelection = false
        panel.message = "选择 KOS 项目运行目录（如 ~/.kos-work/Universe-Keyboard）"
        panel.begin { response in
            guard response == .OK, let url = panel.url else { return }
            model.switchWorkDir(to: url)
        }
    }
}

/// 释放卡住牌子：逐个确认（默认全不选，防误伤），成功后自动刷新。
struct ReleasePlateSheet: View {
    @EnvironmentObject var model: AppModel
    @Environment(\.dismiss) private var dismiss
    @State private var pendingRelease: MemberRecord?
    @State private var busy = false
    @State private var failureText: String?

    var body: some View {
        VStack(alignment: .leading, spacing: 10) {
            Text("释放卡住的牌子").font(.headline)
            Text("仅列出工作中且有终态报告（或 done 早于挂牌）的成员；释放执行 kos_board.py set <名字> idle <任务> --keep-done。")
                .font(.caption)
                .foregroundStyle(.secondary)
            let candidates = model.stuckPlateCandidates
            if candidates.isEmpty {
                Text("（当前无卡住牌子）").font(.callout)
            }
            ForEach(candidates) { m in
                HStack {
                    VStack(alignment: .leading) {
                        Text("\(m.name) — \(m.task)").font(.callout)
                        Text(TimeFormatting.minutesSince(m.since) ?? m.since)
                            .font(.caption2).foregroundStyle(.secondary)
                    }
                    Spacer()
                    Button("释放") { pendingRelease = m }
                        .controlSize(.small)
                        .disabled(busy)
                }
                .padding(.vertical, 2)
            }
            if let failureText {
                Text(failureText).font(.caption).foregroundColor(.red)
            }
            HStack {
                Spacer()
                Button("关闭") { dismiss() }
            }
        }
        .padding(16)
        .frame(width: 380)
        .alert("确认释放？", isPresented: alertBinding) {
            Button("取消", role: .cancel) { pendingRelease = nil }
            Button("释放", role: .destructive) {
                if let m = pendingRelease {
                    pendingRelease = nil
                    Task { await release(m) }
                }
            }
        } message: {
            if let m = pendingRelease {
                Text("将执行 kos_board.py set \(m.name) idle \(m.task) --keep-done --work-dir \(model.settings.workDir)")
            }
        }
    }

    private var alertBinding: Binding<Bool> {
        Binding(
            get: { pendingRelease != nil },
            set: { if !$0 { pendingRelease = nil } }
        )
    }

    private func release(_ m: MemberRecord) async {
        busy = true
        failureText = nil
        let result = await model.releaseStuckPlate(name: m.name, task: m.task)
        busy = false
        if !result.succeeded {
            // KOS-BAR-POLISH-001：失败附带子进程退出码与 stderr/stdout 摘要
            var text = "释放失败：\(m.name)"
            if let detail = result.detail, !detail.isEmpty {
                text += "（\(detail)）"
            }
            failureText = text
        }
    }
}
