import XCTest
@testable import KOSBar

final class ReportFormatTests: XCTestCase {
    func testTerminalHeaders() {
        XCTAssertTrue(ReportFormat.isTerminalReport("DONE\n\n# Report"))
        XCTAssertTrue(ReportFormat.isTerminalReport("DONE（任务完成）\n报告"))
        XCTAssertTrue(ReportFormat.isTerminalReport("STOPPED\nName\n执行进行中；若中断则等待协调"))
        XCTAssertTrue(ReportFormat.isTerminalReport("CHANGES_REQUESTED\nName"))
        XCTAssertFalse(ReportFormat.isTerminalReport("PARTIAL — In Progress\nName"))
        XCTAssertFalse(ReportFormat.isTerminalReport("# Human Authorization\nDONE"))
        XCTAssertFalse(ReportFormat.isTerminalReport("DONEISH\nName"))
    }

    func testStatusColors() {
        XCTAssertEqual(ReportFormat.colorName("STOPPED"), "fail")
        XCTAssertEqual(ReportFormat.colorName("PARTIAL"), "warning")
        XCTAssertEqual(ReportFormat.colorName("CHANGES_REQUESTED"), "review")
        XCTAssertEqual(ReportFormat.colorName("unexpected"), "unknown")
    }
}
