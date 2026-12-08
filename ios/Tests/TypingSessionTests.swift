import XCTest
@testable import TypingCore

final class TypingSessionTests: XCTestCase {
    func testFullArticleHasNoTenCharacterLimit() {
        var session = TypingSession()
        let text = String(repeating: "你好世界", count: 1000)
        session.load(text, multiline: false)
        XCTAssertEqual(session.count, 4000)
    }
    func testEmojiIsOneCharacter() {
        var session = TypingSession()
        session.load("👨‍👩‍👧‍👦中", multiline: false)
        XCTAssertEqual(session.count, 2)
        XCTAssertEqual(session.current, "👨‍👩‍👧‍👦")
    }
    func testPausePositionAndResume() {
        var session = TypingSession()
        session.load("甲乙丙", multiline: false)
        session.advance()
        XCTAssertEqual(session.current, "乙")
        session.advance()
        XCTAssertEqual(session.current, "丙")
    }
    func testNewlineModes() {
        var session = TypingSession()
        session.load("甲\r\n乙\r丙", multiline: true)
        XCTAssertEqual(String(session.characters), "甲\n乙\n丙")
        session.load("甲\n乙", multiline: false)
        XCTAssertEqual(String(session.characters), "甲 乙")
    }
    func testControlsAndTabs() {
        var session = TypingSession()
        session.load("甲\t乙\u{1b}\u{7f}", multiline: false)
        XCTAssertEqual(String(session.characters), "甲    乙")
    }
    func testResetAndCompletion() {
        var session = TypingSession()
        session.load("中", multiline: false)
        session.advance()
        session.advance()
        XCTAssertTrue(session.finished)
        XCTAssertNil(session.current)
        session.reset()
        XCTAssertEqual(session.current, "中")
    }
}
