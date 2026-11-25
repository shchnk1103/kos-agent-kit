// swift-tools-version: 5.9
// KOSBar — macOS 菜单栏看板（KOS-AGENT-KIT-BOARD-LAYER-001 / KOS-BAR-IMPL-001）
// 零第三方依赖；MenuBarExtra 需 macOS 13+。
import PackageDescription

let package = Package(
    name: "KOSBar",
    platforms: [
        .macOS(.v13)
    ],
    targets: [
        .executableTarget(
            name: "KOSBar",
            path: "Sources/KOSBar"
        ),
        .testTarget(
            name: "KOSBarTests",
            dependencies: ["KOSBar"],
            path: "Tests/KOSBarTests"
        )
    ]
)
