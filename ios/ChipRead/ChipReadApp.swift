// ChipRead: App zur Teststation am Napf (docs/11-teststation-napf.md).
// Verbindet sich per Bluetooth mit der Station (firmware/teststation), zeigt
// Lesungen live, speichert die Besuche und ordnet Chipnummern den Katzen zu.
// Der Ereignismelder meldet jeden Besuch als Mitteilung, auch im Hintergrund.

import SwiftData
import SwiftUI
import UserNotifications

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
        UNUserNotificationCenter.current().delegate = MitteilungsDelegat.shared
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
    @Environment(StationVerbindung.self) private var station
    @Environment(\.scenePhase) private var phase
    @AppStorage(MeldeEinstellungen.schluesselAn) private var meldenAn = true

    var body: some View {
        TabView {
            LiveAnsicht()
                .tabItem { Label("Live", systemImage: "dot.radiowaves.left.and.right") }
            VerlaufAnsicht()
                .tabItem { Label("Verlauf", systemImage: "list.bullet") }
            KatzenAnsicht()
                .tabItem { Label("Katzen", systemImage: "cat") }
            // Tab Aufbau ausgeblendet (26.11.2026): Aufgebaut ist nur die flache Antenne, die
            // Varianten (45°, Grube 1 und 2) werden gerade nicht gebraucht. AufbauAnsicht und das
            // Modell Aufbau bleiben, damit gespeicherte Besuche ihren Aufbau behalten. Zum
            // Wiedereinschalten:
            //   AufbauAnsicht()
            //       .tabItem { Label("Aufbau", systemImage: "triangle") }
            AuswertungAnsicht()
                .tabItem { Label("Auswertung", systemImage: "chart.bar") }
        }
        .task {
            station.vordergrund(phase != .background)
            if meldenAn { await Mitteilungen.erlaubnisAnfragen() }
        }
        // Im Hintergrund schaltet die Station ihre Live-Werte ab, Lesungen kommen weiter
        .onChange(of: phase) { _, neu in station.vordergrund(neu != .background) }
    }
}
