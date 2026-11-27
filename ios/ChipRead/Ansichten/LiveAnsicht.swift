import SwiftData
import SwiftUI

struct LiveAnsicht: View {
    @Environment(StationVerbindung.self) private var station
    @Query private var katzen: [Katze]
    @Query(sort: \Aufbau.nummer) private var aufbauten: [Aufbau]
    @State private var zuordnen: NummerAuswahl?
    @State private var loeschenFragen = false

    var body: some View {
        NavigationStack {
            List {
                Section { verbindung }
                Section("Letzte Lesung") { letzteLesung }
                if !station.offeneBesuche.isEmpty {
                    Section("Gerade am Napf") {
                        ForEach(station.offeneBesuche) { b in
                            HStack {
                                Text(name(b.nummer) ?? Chipnummer.formatiert(b.nummer))
                                Spacer()
                                Text("\(b.lesungen)×").monospacedDigit().foregroundStyle(.secondary)
                            }
                        }
                    }
                }
                if let t = station.tof { SensorAbschnitt(tof: t) }
                if let w = station.wlan, w.zustand != .aus { wlanAbschnitt(w) }
                if let s = station.status { stationAbschnitt(s) }
            }
            .navigationTitle("Teststation")
            .toolbar { menue }
            .sheet(item: $zuordnen) { auswahl in
                KatzeBearbeiten(chipnummer: auswahl.id)
            }
            .alert(station.meldung ?? "", isPresented: Binding(
                get: { station.meldung != nil },
                set: { if !$0 { station.meldungGelesen() } })) {
                Button("OK", role: .cancel) {}
            }
            .confirmationDialog("Alle Besuche auf der Station löschen?", isPresented: $loeschenFragen,
                                titleVisibility: .visible) {
                Button("Auf der Station löschen", role: .destructive) { station.senden(.loeschen) }
            } message: {
                Text("Chip- und Sensorbesuche. In der App bleiben sie erhalten.")
            }
        }
    }

    private var verbindung: some View {
        HStack {
            Image(systemName: symbol).foregroundStyle(farbe)
            Text(zustandText)
            Spacer()
            if station.verlaufLaeuft || station.sensorVerlaufLaeuft {
                ProgressView()
                Text("\(station.verlaufNeu + station.sensorVerlaufNeu)").monospacedDigit().foregroundStyle(.secondary)
            }
        }
    }

    @ViewBuilder private var letzteLesung: some View {
        if let l = station.letzteLesung, let am = station.letzteLesungAm {
            TimelineView(.periodic(from: .now, by: 1)) { kontext in
                let vor = Int(kontext.date.timeIntervalSince(am))
                VStack(alignment: .leading, spacing: 6) {
                    HStack {
                        Text(Chipnummer.formatiert(l.nr)).font(.title2.monospacedDigit().bold())
                        Spacer()
                        Circle().fill(vor < 2 ? Color.green : Color.clear).frame(width: 12, height: 12)
                    }
                    Text(Chipnummer.land(l.nr)).foregroundStyle(.secondary)
                    if let n = name(l.nr) {
                        Text(n).font(.headline)
                    } else {
                        Button("Katze zuordnen") { zuordnen = NummerAuswahl(id: l.nr) }
                    }
                    Text("\(l.n) Lesungen in diesem Besuch, vor \(vor) s").font(.footnote).foregroundStyle(.secondary)
                }
            }
        } else {
            Text("Noch keine Lesung seit dem Verbinden").foregroundStyle(.secondary)
        }
    }

    private func stationAbschnitt(_ s: StationStatus) -> some View {
        Section("Station") {
            LabeledContent("Aufbau", value: aufbauName(s))
            LabeledContent("Uhr", value: s.uhrGestellt ? "gestellt" : "nicht gestellt")
            LabeledContent("Gespeicherte Besuche", value: "\(s.bes)")
            LabeledContent("Lesungen seit dem Start", value: "\(s.les)")
            LabeledContent("Prüfsummenfehler", value: "\(s.err)")
            LabeledContent("Laufzeit", value: Duration.seconds(s.up).formatted(.units(allowed: [.hours, .minutes])))
            LabeledContent("Start Nr.", value: "\(s.boot)")
            LabeledContent("Firmware", value: s.fw)
        }
    }

    /// Update über WLAN: Die Station verbindet sich auf Befehl für 5 min mit dem WLAN
    /// (firmware/teststation/README.md, „Update über WLAN“).
    private func wlanAbschnitt(_ w: WlanNachricht) -> some View {
        Section("Update über WLAN") {
            switch w.zustand {
            case .verbindet:
                HStack { ProgressView(); Text("Verbindet mit dem WLAN …") }
            case .bereit:
                LabeledContent("Bereit", value: w.ip ?? "")
                Text("Sucht 5 min lang den Mac. Dort in firmware/teststation: python3 tools/update_server.py --bauen")
                    .font(.footnote).foregroundStyle(.secondary)
            case .keineDaten:
                Text("Kein WLAN eingerichtet. Einmal per USB in der Konsole: wlan name <SSID>, dann wlan passwort <Passwort>.")
            case .fehler:
                Text("Keine Verbindung zum WLAN. Name, Passwort und Reichweite prüfen.").foregroundStyle(.orange)
            case .update:
                HStack { ProgressView(); Text("Update läuft, danach startet die Station neu …") }
            case .aus:
                EmptyView()
            }
        }
    }

    private var menue: some ToolbarContent {
        ToolbarItem(placement: .topBarTrailing) {
            Menu {
                Button("Uhr stellen", systemImage: "clock") { station.uhrStellen() }
                Button("Neue Besuche abholen", systemImage: "arrow.down.circle") { station.verlaufAbholen() }
                Button("Ganzen Verlauf neu laden", systemImage: "arrow.clockwise") { station.verlaufAbholen(alles: true) }
                Button("Selbsttest", systemImage: "checkmark.seal") { station.senden(.test) }
                Button("Update über WLAN", systemImage: "wifi") { station.senden(.update) }
                Divider()
                Button("Verlauf auf der Station löschen", systemImage: "trash", role: .destructive) { loeschenFragen = true }
            } label: {
                Image(systemName: "ellipsis.circle")
            }
            .disabled(station.zustand != .verbunden)
        }
    }

    private func name(_ nummer: String) -> String? { katzen.first { $0.chipnummer == nummer }?.name }

    private func aufbauName(_ s: StationStatus) -> String {
        if let a = aufbauten.first(where: { $0.nummer == s.a }) { return "\(a.nummer) – \(a.name)" }
        return s.a == 0 ? "nicht gesetzt" : "\(s.a) \(s.name)"
    }

    private var zustandText: String {
        switch station.zustand {
        case .bluetoothAus: return "Bluetooth ist aus"
        case .keineBerechtigung: return "Bluetooth nicht erlaubt (Einstellungen)"
        case .suche: return "Suche Station …"
        case .verbinde: return "Verbinde …"
        case .verbunden: return "Verbunden"
        }
    }

    private var symbol: String {
        station.zustand == .verbunden ? "antenna.radiowaves.left.and.right" : "antenna.radiowaves.left.and.right.slash"
    }

    private var farbe: Color { station.zustand == .verbunden ? .green : .orange }
}

struct NummerAuswahl: Identifiable {
    let id: String
}
