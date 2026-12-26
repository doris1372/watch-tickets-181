import SwiftUI

struct CompanionView: View {
    @EnvironmentObject private var store: TicketStore
    @State private var query = ""
    @State private var selectedFilter: TicketFilter = .all

    private var filtered: [Ticket] {
        store.search(query: query, filter: selectedFilter)
    }

    var body: some View {
        NavigationStack {
            VStack(spacing: 0) {
                ScrollView(.horizontal, showsIndicators: false) {
                    HStack(spacing: 8) {
                        ForEach(TicketFilter.allCases) { filter in
                            let isSelected = (filter == selectedFilter)
                            Button {
                                selectedFilter = filter
                            } label: {
                                Text(filter.rawValue)
                                    .font(.subheadline.weight(isSelected ? .bold : .medium))
                                    .padding(.horizontal, 12)
                                    .padding(.vertical, 6)
                                    .background(Capsule().fill(isSelected ? Color.blue : Color(white: 0.16)))
                                    .foregroundColor(.white)
                            }
                            .buttonStyle(.plain)
                        }
                    }
                    .padding(.horizontal)
                    .padding(.vertical, 8)
                }

                List(filtered) { ticket in
                    NavigationLink(value: ticket) {
                        VStack(alignment: .leading, spacing: 4) {
                            HStack {
                                Text(ticket.id)
                                    .font(.headline.weight(.heavy))
                                    .foregroundColor(ticket.type == "ПЗ" ? .cyan : .orange)
                                if store.favorites.contains(ticket.id) {
                                    Image(systemName: "star.fill")
                                        .foregroundColor(.yellow)
                                        .font(.caption)
                                }
                                if ticket.isWarning {
                                    Image(systemName: "exclamationmark.triangle.fill")
                                        .foregroundColor(.orange)
                                        .font(.caption)
                                }
                                Spacer()
                                Text(ticket.category)
                                    .font(.caption)
                                    .foregroundColor(.secondary)
                            }
                            Text(ticket.title)
                                .font(.subheadline)
                                .foregroundColor(.primary)
                                .lineLimit(2)
                        }
                        .padding(.vertical, 2)
                    }
                }
                .listStyle(.plain)
            }
            .navigationTitle("Билеты 181 (\(filtered.count))")
            .searchable(text: $query, prompt: "Номер (74), слово, число")
            .navigationDestination(for: Ticket.self) { ticket in
                ScrollView {
                    VStack(alignment: .leading, spacing: 14) {
                        HStack {
                            Text(ticket.id)
                                .font(.title2.weight(.heavy))
                                .foregroundColor(ticket.type == "ПЗ" ? .cyan : .orange)
                            Spacer()
                            Button {
                                store.toggleFavorite(ticket.id)
                            } label: {
                                Image(systemName: store.favorites.contains(ticket.id) ? "star.fill" : "star")
                                    .font(.title3)
                                    .foregroundColor(store.favorites.contains(ticket.id) ? .yellow : .gray)
                            }
                        }
                        if ticket.isWarning {
                            Text("⚠ \(ticket.note)")
                                .font(.footnote)
                                .foregroundColor(.orange)
                                .padding(10)
                                .frame(maxWidth: .infinity, alignment: .leading)
                                .background(RoundedRectangle(cornerRadius: 10).fill(Color.orange.opacity(0.14)))
                        }
                        if !ticket.answer.isEmpty && ticket.type == "ПЗ" {
                            VStack(alignment: .leading, spacing: 4) {
                                Text("ОТВЕТ").font(.caption.weight(.heavy)).foregroundColor(.green)
                                Text(ticket.answer).font(.title3.weight(.bold)).foregroundColor(.green)
                            }
                            .padding(12)
                            .frame(maxWidth: .infinity, alignment: .leading)
                            .background(RoundedRectangle(cornerRadius: 12).fill(Color.green.opacity(0.13)))
                        }
                        VStack(alignment: .leading, spacing: 4) {
                            Text(ticket.type == "ТЗ" ? "ВОПРОС" : "УСЛОВИЕ")
                                .font(.caption.weight(.bold)).foregroundColor(.secondary)
                            Text(ticket.question).font(.body)
                        }
                        if let key = ticket.diagram, !key.isEmpty,
                           let url = Bundle.main.url(forResource: key, withExtension: "png"),
                           let uiImage = UIImage(contentsOfFile: url.path) {
                            VStack(alignment: .leading, spacing: 4) {
                                Text("РИСУНОК").font(.caption.weight(.bold)).foregroundColor(.secondary)
                                Image(uiImage: uiImage)
                                    .resizable()
                                    .aspectRatio(contentMode: .fit)
                                    .frame(maxWidth: .infinity)
                                    .cornerRadius(12)
                                    .overlay(RoundedRectangle(cornerRadius: 12).stroke(Color(white: 0.22), lineWidth: 1))
                            }
                        }
                        Divider()
                        VStack(alignment: .leading, spacing: 6) {
                            Text(ticket.type == "ТЗ" ? "ОТВЕТ НА ЛИСТ" : "РЕШЕНИЕ 1-В-1")
                                .font(.caption.weight(.heavy)).foregroundColor(.cyan)
                            Text(ticket.solution)
                                .font(.body)
                                .lineSpacing(4)
                                .textSelection(.enabled)
                        }
                    }
                    .padding()
                }
                .navigationTitle(ticket.id)
                .navigationBarTitleDisplayMode(.inline)
                .onAppear { store.recordRecent(ticket.id) }
            }
        }
    }
}
