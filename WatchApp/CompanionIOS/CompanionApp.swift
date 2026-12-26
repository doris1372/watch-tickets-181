import SwiftUI

@main
struct CompanionApp: App {
    @StateObject private var store = TicketStore()

    var body: some Scene {
        WindowGroup {
            CompanionView()
                .environmentObject(store)
                .preferredColorScheme(.dark)
        }
    }
}
