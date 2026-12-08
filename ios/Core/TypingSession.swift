import Foundation

struct TypingSession {
    private(set) var characters: [Character] = []
    private(set) var position = 0
    var count: Int { characters.count }
    var current: String? { position < count ? String(characters[position]) : nil }
    var finished: Bool { position >= count }

    mutating func load(_ text: String, multiline: Bool) {
        let normalized = text.replacingOccurrences(of: "\r\n", with: "\n")
            .replacingOccurrences(of: "\r", with: "\n")
            .replacingOccurrences(of: "\t", with: "    ")
        let clean = normalized.unicodeScalars.filter {
            $0.value == 10 || ($0.value >= 32 && $0.value != 127)
        }.map(String.init).joined()
        characters = Array(multiline ? clean : clean.replacingOccurrences(of: "\n", with: " "))
        position = 0
    }

    mutating func advance() { if position < count { position += 1 } }
    mutating func reset() { position = 0 }
}
