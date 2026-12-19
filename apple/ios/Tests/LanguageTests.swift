import XCTest
@testable import DeltaX_Translator
final class LanguageTests: XCTestCase {
    func testAllDirections() {
        let pairs = Language.allCases.flatMap { a in Language.allCases.map { b in (a,b) } }
        XCTAssertEqual(pairs.filter { Language.authorized($0.0,$0.1) }.count, 14)
        XCTAssertEqual(pairs.filter { Language.available($0.0,$0.1) }.count, 2)
        for a in [Language.qu,.na,.ht] {
            for b in [Language.es,.en] {
                XCTAssertTrue(Language.authorized(a,b))
                XCTAssertTrue(Language.authorized(b,a))
                XCTAssertFalse(Language.available(a,b))
                XCTAssertFalse(Language.available(b,a))
            }
        }
    }
}
