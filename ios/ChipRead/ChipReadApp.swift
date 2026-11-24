// ChipRead: App zur Teststation am Napf (docs/11-teststation-napf.md).
// Verbindet sich per Bluetooth mit der Station (firmware/teststation), zeigt
// Lesungen live, speichert die Besuche und ordnet Chipnummern den Katzen zu.

import SwiftData
import SwiftUI

@main
struct ChipReadApp: App {
    private let container: ModelContainer
    @State private var station: StationVerbindung

    init() {
        do {
            container = try ModelContainer(for: Katze.self, Besuch.self, Aufbau.self, Sensorbesuch.self)
        } catch {
            fatalError("Datenbank lässt sich nicht öffnen: \(error)")
        }
        _station = State(initialValue: StationVerbindung(kontext: container.mainContext))
    }

    var body: some Scene {
        WindowGroup {
            HauptAnsicht()
                .environment(station)
        }
        .modelContainer(container)
    }
}

struct HauptAnsicht: View {
    var body: some View {
        TabView {
            LiveAnsicht()
                .tabItem { Label("Live", systemImage: "dot.radiowaves.left.and.right") }
            VerlaufAnsicht()
                .tabItem { Label("Verlauf", systemImage: "list.bullet") }
            KatzenAnsicht()
                .tabItem { Label("Katzen", systemImage: "cat") }
            AufbauAnsicht()
                .tabItem { Label("Aufbau", systemImage: "triangle") }
            AuswertungAnsicht()
                .tabItem { Label("Auswertung", systemImage: "chart.bar") }
        }
    }
}
