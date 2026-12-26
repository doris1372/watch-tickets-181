import SwiftUI
import WatchKit

struct NumPadView: View {
    @EnvironmentObject private var store: TicketStore
    @Binding var isPresented: Bool

    @State private var selectedType = "ПЗ"
    @State private var digits = ""
    @State private var activeTicket: Ticket?

    private var maxAllowed: Int { selectedType == "ПЗ" ? 100 : 38 }

    private var matchedTicket: Ticket? {
        guard let n = Int(digits), n >= 1, n <= maxAllowed else { return nil }
        return store.ticket(type: selectedType, number: n)
    }

    var body: some View {
        NavigationStack {
            VStack(spacing: 4) {
                // Toggle ПЗ / ТЗ + live readout
                HStack(spacing: 4) {
                    typeButton("ПЗ", color: .cyan)
                    typeButton("ТЗ", color: .orange)
                    Spacer()
                    Text(digits.isEmpty ? "—" : "\(selectedType)\(digits)")
                        .font(.system(size: 16, weight: .heavy, design: .rounded))
                        .foregroundColor(matchedTicket != nil ? .green : .white)
                        .lineLimit(1)
                        .minimumScaleFactor(0.7)
                }
                .padding(.horizontal, 2)

                // Compact 4-row keypad tailored for 41mm/45mm Apple Watch
                let rows = [
                    ["1", "2", "3"],
                    ["4", "5", "6"],
                    ["7", "8", "9"],
                    ["⌫", "0", "OK"]
                ]
                ForEach(rows, id: \.self) { row in
                    HStack(spacing: 4) {
                        ForEach(row, id: \.self) { key in
                            keyButton(key)
                        }
                    }
                }
            }
            .padding(.horizontal, 2)
            .navigationDestination(item: $activeTicket) { ticket in
                TicketDetailView(ticket: ticket)
            }
        }
    }

    private func typeButton(_ label: String, color: Color) -> some View {
        let active = selectedType == label
        return Button {
            WKInterfaceDevice.current().play(.click)
            selectedType = label
            digits = ""
        } label: {
            Text(label)
                .font(.system(size: 12, weight: .bold))
                .padding(.horizontal, 8)
                .padding(.vertical, 4)
                .background(Capsule().fill(active ? color.opacity(0.32) : Color(white: 0.16)))
                .foregroundColor(active ? color : .secondary)
        }
        .buttonStyle(.plain)
    }

    private func keyButton(_ key: String) -> some View {
        let isOK = (key == "OK")
        let isDel = (key == "⌫")
        let enabled = !isOK || matchedTicket != nil

        return Button {
            WKInterfaceDevice.current().play(.click)
            if isDel {
                if !digits.isEmpty { digits.removeLast() }
            } else if isOK {
                if let ticket = matchedTicket {
                    activeTicket = ticket
                }
            } else {
                if digits.count < 3 {
                    let next = digits + key
                    if let n = Int(next), n <= maxAllowed {
                        digits = next
                    } else if let single = Int(key), single <= maxAllowed {
                        digits = key
                    }
                }
            }
        } label: {
            Text(key)
                .font(.system(size: 15, weight: .semibold, design: .rounded))
                .frame(maxWidth: .infinity, minHeight: 30)
                .background(
                    RoundedRectangle(cornerRadius: 8)
                        .fill(isOK ? (enabled ? Color.green : Color(white: 0.14)) : Color(white: 0.18))
                )
                .foregroundColor(isOK ? (enabled ? .black : .secondary) : .white)
        }
        .buttonStyle(.plain)
        .disabled(!enabled)
    }
}
