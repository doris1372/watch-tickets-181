import SwiftUI
import WatchKit

struct ContentView: View {
    @EnvironmentObject private var store: TicketStore
    @State private var query = ""
    @State private var selectedFilter: TicketFilter = .all
    @State private var showNumPad = false

    private var filtered: [Ticket] {
        store.search(query: query, filter: selectedFilter)
    }

    var body: some View {
        List {
            // Ultra-fast action bar: NumPad jump (2 taps to any ticket!)
            Section {
                Button {
                    WKInterfaceDevice.current().play(.click)
                    showNumPad = true
                } label: {
                    HStack(spacing: 6) {
                        Image(systemName: "number.square.fill")
                            .foregroundColor(.orange)
                            .font(.system(size: 18))
                        VStack(alignment: .leading, spacing: 1) {
                            Text("По номеру")
                                .font(.system(size: 14, weight: .semibold))
                            Text("ПЗ 1–100 · ТЗ 1–38")
                                .font(.system(size: 10))
                                .foregroundColor(.secondary)
                        }
                        Spacer()
                        Image(systemName: "chevron.right")
                            .font(.system(size: 11))
                            .foregroundColor(.secondary)
                    }
                }
                .listRowBackground(
                    RoundedRectangle(cornerRadius: 12)
                        .fill(Color(white: 0.14))
                )
            }

            // Category filter pills (compact horizontal scroll)
            Section {
                ScrollView(.horizontal, showsIndicators: false) {
                    HStack(spacing: 5) {
                        ForEach(TicketFilter.allCases) { filter in
                            let isSelected = (filter == selectedFilter)
                            Button {
                                WKInterfaceDevice.current().play(.click)
                                selectedFilter = filter
                            } label: {
                                Text(filter.rawValue)
                                    .font(.system(size: 12, weight: isSelected ? .bold : .medium))
                                    .padding(.horizontal, 9)
                                    .padding(.vertical, 5)
                                    .background(
                                        Capsule()
                                            .fill(isSelected ? Color.blue : Color(white: 0.18))
                                    )
                                    .foregroundColor(.white)
                            }
                            .buttonStyle(.plain)
                        }
                    }
                    .padding(.vertical, 2)
                }
                .listRowInsets(EdgeInsets(top: 2, leading: 0, bottom: 2, trailing: 0))
                .listRowBackground(Color.clear)
            }

            // Recents strip when no query is active
            if query.isEmpty && selectedFilter == .all && !store.recentTickets.isEmpty {
                Section("Недавние") {
                    ScrollView(.horizontal, showsIndicators: false) {
                        HStack(spacing: 5) {
                            ForEach(store.recentTickets) { t in
                                NavigationLink(value: t) {
                                    Text(t.id)
                                        .font(.system(size: 12, weight: .bold))
                                        .padding(.horizontal, 9)
                                        .padding(.vertical, 5)
                                        .background(
                                            Capsule().fill(t.type == "ПЗ" ? Color.blue.opacity(0.28) : Color.purple.opacity(0.28))
                                        )
                                        .foregroundColor(t.type == "ПЗ" ? .cyan : .purple)
                                }
                                .buttonStyle(.plain)
                            }
                        }
                    }
                    .listRowInsets(EdgeInsets(top: 2, leading: 0, bottom: 2, trailing: 0))
                    .listRowBackground(Color.clear)
                }
            }

            // Main tickets list
            Section("\(filtered.count) билетов") {
                if filtered.isEmpty {
                    Text("Ничего не найдено")
                        .font(.system(size: 13))
                        .foregroundColor(.secondary)
                } else {
                    ForEach(filtered) { ticket in
                        NavigationLink(value: ticket) {
                            TicketRowView(ticket: ticket, isFavorite: store.favorites.contains(ticket.id))
                        }
                    }
                }
            }
        }
        .listStyle(.carousel)
        .navigationTitle("Билеты 181")
        .searchable(text: $query, prompt: "Номер, слово, число")
        .navigationDestination(for: Ticket.self) { ticket in
            TicketDetailView(ticket: ticket)
        }
        .sheet(isPresented: $showNumPad) {
            NumPadView(isPresented: $showNumPad)
        }
    }
}

struct TicketRowView: View {
    let ticket: Ticket
    let isFavorite: Bool

    var body: some View {
        VStack(alignment: .leading, spacing: 2) {
            HStack(spacing: 4) {
                Text(ticket.id)
                    .font(.system(size: 13, weight: .heavy, design: .rounded))
                    .foregroundColor(ticket.type == "ПЗ" ? .cyan : .orange)
                if ticket.hasDiagram {
                    Image(systemName: "triangle")
                        .font(.system(size: 8.5, weight: .bold))
                        .foregroundColor(.cyan.opacity(0.85))
                }
                if isFavorite {
                    Image(systemName: "star.fill")
                        .font(.system(size: 9))
                        .foregroundColor(.yellow)
                }
                if ticket.isWarning {
                    Image(systemName: "exclamationmark.triangle.fill")
                        .font(.system(size: 9))
                        .foregroundColor(.red)
                }
                Spacer()
                Text(ticket.shortCategory)
                    .font(.system(size: 10))
                    .foregroundColor(.secondary)
            }
            Text(ticket.title)
                .font(.system(size: 12))
                .foregroundColor(.white)
                .lineLimit(2)
        }
        .padding(.vertical, 1)
    }
}
