import SwiftUI

@main
struct WatchTicketsApp: App {
    @StateObject private var store = TicketStore()

    var body: some Scene {
        WindowGroup {
            NavigationStack {
                ContentView()
            }
            .environmentObject(store)
            .preferredColorScheme(.dark)
        }
    }
}
