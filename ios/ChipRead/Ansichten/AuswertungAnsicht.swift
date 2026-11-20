import SwiftData
import SwiftUI

/// Kennzahlen je Aufbau und Katze. Ohne Anwesenheitssensor fehlen die Besuche
/// ohne Lesung, deshalb zählt hier, wie oft und wie lange gelesen wurde.
struct AuswertungAnsicht: View {
    @Query private var besuche: [Besuch]
    @Query(sort: \Katze.name) private var katzen: [Katze]
    @Query(sort: \Aufbau.nummer) private var aufbauten: [Aufbau]

    var body: some View {
        NavigationStack {
            List {
                Section {
                    Text("Besuche ohne Lesung sieht die Station nicht. Notiere, wann welche Katze gefressen hat, "
                         + "und vergleiche mit den Besuchen je Aufbau.")
                        .font(.footnote).foregroundStyle(.secondary)
                }
                ForEach(aufbauNummern, id: \.self) { nummer in
                    let liste = besuche.filter { $0.aufbauNummer == nummer }
                    Section(aufbauName(nummer)) {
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

    private var aufbauNummern: [Int] { Array(Set(besuche.map(\.aufbauNummer))).sorted() }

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
