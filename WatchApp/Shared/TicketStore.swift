import Foundation
import SwiftUI

struct Ticket: Identifiable, Codable, Hashable {
    let id: String
    let type: String      // "ТЗ" or "ПЗ"
    let num: Int
    let category: String
    let title: String
    let question: String
    let keywords: String
    let solution: String
    let answer: String
    let note: String
    let diagram: String?

    var hasDiagram: Bool {
        guard let d = diagram else { return false }
        return !d.isEmpty
    }

    var isWarning: Bool {
        !note.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty
    }

    var shortCategory: String {
        switch category {
        case "Числа и алгебра": return "Числа"
        case "Корни и выражения": return "Корни"
        case "Стереометрия": return "Стерео"
        case "Векторы и координаты": return "Векторы"
        case "Тела и объёмы": return "Фигуры"
        case "Тригонометрия": return "Тригон."
        default: return category
        }
    }

    var normalizedSearchBlob: String {
        TicketStore.normalize("\(id) \(type)\(num) \(type) \(num) \(num) \(category) \(title) \(question) \(keywords) \(answer)")
    }
}

enum TicketFilter: String, CaseIterable, Identifiable {
    case all = "Все"
    case pz = "ПЗ"
    case tz = "ТЗ"
    case favorites = "★"
    case numbers = "Числа"
    case roots = "Корни"
    case stereo = "Стерео"
    case vectors = "Векторы"
    case solids = "Фигуры"
    case trig = "Тригон."

    var id: String { rawValue }

    func matches(_ ticket: Ticket, favorites: Set<String>) -> Bool {
        switch self {
        case .all: return true
        case .pz: return ticket.type == "ПЗ"
        case .tz: return ticket.type == "ТЗ"
        case .favorites: return favorites.contains(ticket.id)
        case .numbers: return ticket.category == "Числа и алгебра"
        case .roots: return ticket.category == "Корни и выражения"
        case .stereo: return ticket.category == "Стереометрия"
        case .vectors: return ticket.category == "Векторы и координаты"
        case .solids: return ticket.category == "Тела и объёмы"
        case .trig: return ticket.category == "Тригонометрия"
        }
    }
}

final class TicketStore: ObservableObject {
    @Published private(set) var tickets: [Ticket] = []
    @Published var favorites: Set<String> = []
    @Published var recents: [String] = []
    @Published var fontStep: Int = 1 // 0 = compact, 1 = normal, 2 = large

    private let favoritesKey = "wt_favorites_v1"
    private let recentsKey = "wt_recents_v1"
    private let fontKey = "wt_font_v1"

    init() {
        loadPreferences()
        loadTickets()
    }

    private func loadTickets() {
        guard let url = Bundle.main.url(forResource: "tickets", withExtension: "json"),
              let data = try? Data(contentsOf: url),
              let decoded = try? JSONDecoder().decode([Ticket].self, from: data) else {
            self.tickets = []
            return
        }
        self.tickets = decoded
    }

    private func loadPreferences() {
        let defaults = UserDefaults.standard
        if let favArray = defaults.stringArray(forKey: favoritesKey) {
            favorites = Set(favArray)
        }
        if let recArray = defaults.stringArray(forKey: recentsKey) {
            recents = recArray
        }
        if defaults.object(forKey: fontKey) != nil {
            fontStep = max(0, min(2, defaults.integer(forKey: fontKey)))
        }
    }

    func toggleFavorite(_ id: String) {
        if favorites.contains(id) {
            favorites.remove(id)
        } else {
            favorites.insert(id)
        }
        UserDefaults.standard.set(Array(favorites), forKey: favoritesKey)
    }

    func recordRecent(_ id: String) {
        recents.removeAll { $0 == id }
        recents.insert(id, at: 0)
        if recents.count > 10 {
            recents = Array(recents.prefix(10))
        }
        UserDefaults.standard.set(recents, forKey: recentsKey)
    }

    func cycleFont(delta: Int) {
        fontStep = max(0, min(2, fontStep + delta))
        UserDefaults.standard.set(fontStep, forKey: fontKey)
    }

    var bodyFontSize: CGFloat {
        switch fontStep {
        case 0: return 12
        case 2: return 16
        default: return 14
        }
    }

    var recentTickets: [Ticket] {
        recents.compactMap { id in tickets.first(where: { $0.id == id }) }
    }

    func ticket(byId id: String) -> Ticket? {
        tickets.first(where: { $0.id == id })
    }

    func ticket(type: String, number: Int) -> Ticket? {
        tickets.first(where: { $0.type == type && $0.num == number })
    }

    func neighbor(of ticket: Ticket, offset: Int) -> Ticket? {
        guard let idx = tickets.firstIndex(where: { $0.id == ticket.id }) else { return nil }
        let target = idx + offset
        guard target >= 0 && target < tickets.count else { return nil }
        return tickets[target]
    }

    func search(query: String, filter: TicketFilter) -> [Ticket] {
        let base = tickets.filter { filter.matches($0, favorites: favorites) }
        let normQ = Self.normalize(query)
        if normQ.isEmpty {
            return base
        }
        let tokens = normQ.split(separator: " ").map(String.init)
        let qCompact = normQ.replacingOccurrences(of: " ", with: "")

        // Exact ID match ("пз74", "пз 74", "74", "тз5", "тз 5") gets boosted to top
        let exactNumber = Int(qCompact)
        let scored: [(Ticket, Int)] = base.compactMap { t in
            let blob = t.normalizedSearchBlob
            guard tokens.allSatisfy({ blob.contains($0) }) else { return nil }
            var score = 0
            let normId = Self.normalize(t.id)
            if normId == qCompact {
                score += 1000
            } else if let n = exactNumber, t.num == n {
                score += (t.type == "ПЗ" ? 900 : 850)
            } else if normId.hasPrefix(qCompact) {
                score += 700
            } else if Self.normalize(t.title).contains(normQ) {
                score += 300
            }
            if t.type == "ПЗ" { score += 5 }
            return (t, score)
        }
        return scored.sorted { lhs, rhs in
            if lhs.1 != rhs.1 { return lhs.1 > rhs.1 }
            if lhs.0.type != rhs.0.type { return lhs.0.type == "ПЗ" }
            return lhs.0.num < rhs.0.num
        }.map { $0.0 }
    }

    static func normalize(_ raw: String) -> String {
        var s = raw.lowercased()
        let replacements: [(String, String)] = [
            ("ё", "е"),
            ("−", "-"),
            ("–", "-"),
            ("—", "-"),
            ("·", " "),
            ("•", " "),
            ("×", " "),
            ("÷", "/"),
            ("π", "п"),
            ("√", "корень "),
            ("∛", "корень3 "),
            ("∜", "корень4 "),
            ("²", "2"),
            ("³", "3"),
            ("⁴", "4"),
            ("⁵", "5"),
            ("⁶", "6"),
            ("⁷", "7"),
            ("⁸", "8"),
            ("⁹", "9"),
            ("⁰", "0"),
            ("₁", "1"),
            ("₂", "2"),
            ("₃", "3"),
            ("₄", "4"),
            (",", "."),
            ("°", ""),
            ("(", " "),
            (")", " "),
            (";", " "),
            (":", " "),
            ("⃗", "")
        ]
        for (a, b) in replacements {
            s = s.replacingOccurrences(of: a, with: b)
        }
        // Collapse latin/cyrillic lookalikes for ticket lookup
        s = s.replacingOccurrences(of: "pz", with: "пз")
        s = s.replacingOccurrences(of: "tz", with: "тз")
        // Collapse whitespace
        while s.contains("  ") {
            s = s.replacingOccurrences(of: "  ", with: " ")
        }
        return s.trimmingCharacters(in: .whitespacesAndNewlines)
    }
}
