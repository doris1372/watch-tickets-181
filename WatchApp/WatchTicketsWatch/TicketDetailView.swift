import SwiftUI
import WatchKit

struct TicketDetailView: View {
    @EnvironmentObject private var store: TicketStore
    let ticket: Ticket

    @State private var currentTicket: Ticket?
    @State private var showDiagramZoom = false

    private var shown: Ticket { currentTicket ?? ticket }

    private func loadDiagram(_ key: String?) -> UIImage? {
        guard let key = key, !key.isEmpty,
              let url = Bundle.main.url(forResource: key, withExtension: "png") else {
            return nil
        }
        return UIImage(contentsOfFile: url.path)
    }

    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 8) {
                // Header: ID, Category, Star, Font size controls
                HStack(spacing: 4) {
                    Text(shown.id)
                        .font(.system(size: 15, weight: .heavy, design: .rounded))
                        .foregroundColor(shown.type == "ПЗ" ? .cyan : .orange)
                    Text("· \(shown.shortCategory)")
                        .font(.system(size: 10))
                        .foregroundColor(.secondary)
                        .lineLimit(1)
                    Spacer()
                    Button {
                        WKInterfaceDevice.current().play(.click)
                        store.toggleFavorite(shown.id)
                    } label: {
                        Image(systemName: store.favorites.contains(shown.id) ? "star.fill" : "star")
                            .font(.system(size: 14))
                            .foregroundColor(store.favorites.contains(shown.id) ? .yellow : .gray)
                    }
                    .buttonStyle(.plain)
                }

                // Font zoom strip (A- / A+)
                HStack(spacing: 6) {
                    Button {
                        WKInterfaceDevice.current().play(.click)
                        store.cycleFont(delta: -1)
                    } label: {
                        Text("A−")
                            .font(.system(size: 11, weight: .bold))
                            .frame(maxWidth: .infinity, minHeight: 22)
                            .background(RoundedRectangle(cornerRadius: 6).fill(Color(white: 0.16)))
                    }
                    .buttonStyle(.plain)

                    Button {
                        WKInterfaceDevice.current().play(.click)
                        store.cycleFont(delta: 1)
                    } label: {
                        Text("A+")
                            .font(.system(size: 11, weight: .bold))
                            .frame(maxWidth: .infinity, minHeight: 22)
                            .background(RoundedRectangle(cornerRadius: 6).fill(Color(white: 0.16)))
                    }
                    .buttonStyle(.plain)
                }

                // Warning note if the original exam docx had a typo/mismatch
                if shown.isWarning {
                    VStack(alignment: .leading, spacing: 2) {
                        Text("⚠ ВНИМАНИЕ")
                            .font(.system(size: 10, weight: .heavy))
                            .foregroundColor(.orange)
                        Text(shown.note)
                            .font(.system(size: max(11, store.bodyFontSize - 2)))
                            .foregroundColor(.orange.opacity(0.95))
                    }
                    .padding(6)
                    .frame(maxWidth: .infinity, alignment: .leading)
                    .background(
                        RoundedRectangle(cornerRadius: 8)
                            .fill(Color.orange.opacity(0.14))
                            .overlay(RoundedRectangle(cornerRadius: 8).stroke(Color.orange.opacity(0.4), lineWidth: 1))
                    )
                }

                // Quick answer banner right at the top
                if !shown.answer.isEmpty && shown.type == "ПЗ" {
                    VStack(alignment: .leading, spacing: 2) {
                        Text("ОТВЕТ")
                            .font(.system(size: 9, weight: .heavy))
                            .foregroundColor(.green)
                        Text(shown.answer)
                            .font(.system(size: store.bodyFontSize + 1, weight: .bold))
                            .foregroundColor(.green)
                    }
                    .padding(6)
                    .frame(maxWidth: .infinity, alignment: .leading)
                    .background(
                        RoundedRectangle(cornerRadius: 8)
                            .fill(Color.green.opacity(0.13))
                    )
                }

                // Exact condition
                VStack(alignment: .leading, spacing: 2) {
                    Text(shown.type == "ТЗ" ? "ВОПРОС" : "УСЛОВИЕ")
                        .font(.system(size: 9, weight: .bold))
                        .foregroundColor(.secondary)
                    Text(shown.question)
                        .font(.system(size: max(11, store.bodyFontSize - 1)))
                        .foregroundColor(Color(white: 0.84))
                }

                // Crisp bundled geometry diagram (tap to enlarge)
                if let uiImage = loadDiagram(shown.diagram) {
                    VStack(alignment: .leading, spacing: 3) {
                        Text("РИСУНОК (нажми чтобы увеличить)")
                            .font(.system(size: 8.5, weight: .bold))
                            .foregroundColor(.secondary)
                        Button {
                            WKInterfaceDevice.current().play(.click)
                            showDiagramZoom = true
                        } label: {
                            Image(uiImage: uiImage)
                                .resizable()
                                .aspectRatio(contentMode: .fit)
                                .frame(maxWidth: .infinity)
                                .cornerRadius(8)
                                .overlay(RoundedRectangle(cornerRadius: 8).stroke(Color(white: 0.22), lineWidth: 1))
                        }
                        .buttonStyle(.plain)
                    }
                    .sheet(isPresented: $showDiagramZoom) {
                        ScrollView([.horizontal, .vertical]) {
                            Image(uiImage: uiImage)
                                .resizable()
                                .aspectRatio(contentMode: .fit)
                                .frame(width: 260)
                                .padding(4)
                        }
                    }
                }

                Divider().opacity(0.3)

                // Exact 1-to-1 solution to copy onto the sheet
                VStack(alignment: .leading, spacing: 3) {
                    Text(shown.type == "ТЗ" ? "ОТВЕТ НА ЛИСТ" : "РЕШЕНИЕ 1-В-1")
                        .font(.system(size: 9, weight: .heavy))
                        .foregroundColor(.cyan)
                    Text(shown.solution)
                        .font(.system(size: store.bodyFontSize))
                        .foregroundColor(.white)
                        .lineSpacing(2)
                        .fixedSize(horizontal: false, vertical: true)
                }

                // Bottom Prev / Next navigation
                HStack(spacing: 6) {
                    if let prev = store.neighbor(of: shown, offset: -1) {
                        Button {
                            WKInterfaceDevice.current().play(.click)
                            currentTicket = prev
                            store.recordRecent(prev.id)
                        } label: {
                            Text("← \(prev.id)")
                                .font(.system(size: 11, weight: .semibold))
                                .frame(maxWidth: .infinity, minHeight: 28)
                                .background(RoundedRectangle(cornerRadius: 8).fill(Color(white: 0.16)))
                        }
                        .buttonStyle(.plain)
                    }
                    if let next = store.neighbor(of: shown, offset: 1) {
                        Button {
                            WKInterfaceDevice.current().play(.click)
                            currentTicket = next
                            store.recordRecent(next.id)
                        } label: {
                            Text("\(next.id) →")
                                .font(.system(size: 11, weight: .semibold))
                                .frame(maxWidth: .infinity, minHeight: 28)
                                .background(RoundedRectangle(cornerRadius: 8).fill(Color(white: 0.16)))
                        }
                        .buttonStyle(.plain)
                    }
                }
                .padding(.top, 6)
            }
            .padding(.horizontal, 4)
            .padding(.bottom, 14)
        }
        .navigationTitle(shown.id)
        .onAppear {
            currentTicket = ticket
            store.recordRecent(ticket.id)
        }
    }
}
