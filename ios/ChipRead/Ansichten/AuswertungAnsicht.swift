import SwiftData
import SwiftUI

/// Kennzahlen je Aufbau und Katze. Die Chipbesuche zählen, wie oft und wie lange gelesen
/// wurde. Besuche ohne Lesung zählt nur die Napfstation mit Entfernungssensor (Sensorbesuche).
struct AuswertungAnsicht: View {
    @Query private var besuche: [Besuch]
    @Query private var sensorbesuche: [Sensorbesuch]
    @Query(sort: \Katze.name) private var katzen: [Katze]
    @Query(sort: \Aufbau.nummer) private var aufbauten: [Aufbau]
    /// Sensorbesuche kürzer als das zählen nicht (Katze nur vorbeigelaufen)
    @State private var mindestNah = 0

    var body: some View {
        NavigationStack {
            List {
                Section {
                    if sensorbesuche.isEmpty {
                        Text("Besuche ohne Lesung sieht die Station nur mit dem Entfernungssensor (Napfstation). "
                             + "Ohne ihn: notiere, wann welche Katze gefressen hat, und vergleiche mit den Besuchen je Aufbau.")
                            .font(.footnote).foregroundStyle(.secondary)
                    } else {
                        Stepper("Sensorbesuche ab \(mindestNah) s nah", value: $mindestNah, in: 0...60)
                        Text("Sensorbesuche zählen auch die Besuche ohne Lesung. Kurze Besuche (nur vorbeigelaufen) "
                             + "lassen sich hier ausblenden.")
                            .font(.footnote).foregroundStyle(.secondary)
                    }
                }
                ForEach(aufbauNummern, id: \.self) { nummer in
                    let liste = besuche.filter { $0.aufbauNummer == nummer }
                    let sensor = sensorbesuche.filter { $0.aufbauNummer == nummer && $0.imSichtfeld >= mindestNah }
                    Section(aufbauName(nummer)) {
                        if !sensor.isEmpty { sensorKennzahlen(sensor) }
                        if sensor.isEmpty && liste.isEmpty {
                            Text("Keine Sensorbesuche ab \(mindestNah) s").foregroundStyle(.secondary)
                        }
                        if !liste.isEmpty {
                            kennzahlen(liste)
                            DisclosureGroup("Je Katze") {
                                ForEach(nachKatze(liste)) { gruppe in
                                    HStack {
                                        Text(name(gruppe.id) ?? Chipnummer.formatiert(gruppe.id))
                                        Spacer()
                                        Text("\(gruppe.besuche.count) Besuche, Median \(median(gruppe.besuche.map(\.lesungen)))×")
                                            .monospacedDigit().foregroundStyle(.secondary)
                                    }
                                    .font(.footnote)
                                }
                            }
                        }
                    }
                }
            }
            .navigationTitle("Auswertung")
        }
    }

    @ViewBuilder private func kennzahlen(_ liste: [Besuch]) -> some View {
        let lesungen = liste.map(\.lesungen)
        LabeledContent("Besuche", value: "\(liste.count)")
        LabeledContent("Katzen", value: "\(Set(liste.map(\.nummer)).count)")
        LabeledContent("Lesungen je Besuch (Median)", value: "\(median(lesungen))")
        LabeledContent("Dauer je Besuch (Median)", value: "\(median(liste.map(\.dauer))) s")
        LabeledContent("Besuche mit nur einer Lesung", value: anteil(lesungen.filter { $0 <= 1 }.count, von: liste.count))
    }

    /// Der Kern der Messung: Wie viele Besuche am Napf blieben ohne Lesung?
    @ViewBuilder private func sensorKennzahlen(_ liste: [Sensorbesuch]) -> some View {
        let ohne = liste.filter(\.ohneLesung)
        let mit = liste.filter { !$0.ohneLesung }
        LabeledContent("Sensorbesuche", value: "\(liste.count)")
        LabeledContent("davon gelesen", value: anteil(mit.count, von: liste.count))
        LabeledContent("davon ohne Lesung", value: anteil(ohne.count, von: liste.count))
        LabeledContent("Zeit nah je Sensorbesuch (Median)", value: "\(median(liste.map(\.imSichtfeld))) s")
        if !ohne.isEmpty {
            LabeledContent("Zeit nah ohne Lesung (Median)", value: "\(median(ohne.map(\.imSichtfeld))) s")
        }
        let mehrere = liste.filter(\.mehrereNummern).count
        if mehrere > 0 {
            LabeledContent("mit mehreren Nummern", value: "\(mehrere)")
        }
    }

    private var aufbauNummern: [Int] {
        Array(Set(besuche.map(\.aufbauNummer)).union(sensorbesuche.map(\.aufbauNummer))).sorted()
    }

    private struct Gruppe: Identifiable {
        let id: String          // Chipnummer
        let besuche: [Besuch]
    }

    private func nachKatze(_ liste: [Besuch]) -> [Gruppe] {
        Dictionary(grouping: liste, by: \.nummer)
            .map { Gruppe(id: $0.key, besuche: $0.value) }
            .sorted { (name($0.id) ?? $0.id) < (name($1.id) ?? $1.id) }
    }

    private func name(_ nummer: String) -> String? { katzen.first { $0.chipnummer == nummer }?.name }

    private func aufbauName(_ nummer: Int) -> String {
        if let a = aufbauten.first(where: { $0.nummer == nummer }) { return "\(a.nummer) – \(a.name)" }
        return nummer == 0 ? "Ohne Aufbau" : "Aufbau \(nummer)"
    }
}

func median(_ werte: [Int]) -> Int {
    guard !werte.isEmpty else { return 0 }
    let s = werte.sorted()
    return s.count % 2 == 1 ? s[s.count / 2] : (s[s.count / 2 - 1] + s[s.count / 2]) / 2
}

func anteil(_ teil: Int, von ganzes: Int) -> String {
    guard ganzes > 0 else { return "–" }
    return "\(teil) (\(Int((Double(teil) / Double(ganzes) * 100).rounded())) %)"
}
