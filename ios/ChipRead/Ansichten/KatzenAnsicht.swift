import SwiftData
import SwiftUI

struct KatzenAnsicht: View {
    @Environment(\.modelContext) private var kontext
    @Query(sort: \Katze.name) private var katzen: [Katze]
    @Query private var besuche: [Besuch]
    @State private var bearbeiten: NummerAuswahl?

    var body: some View {
        NavigationStack {
            List {
                if !unbekannt.isEmpty {
                    Section {
                        ForEach(unbekannt, id: \.self) { nummer in
                            Button {
                                bearbeiten = NummerAuswahl(id: nummer)
                            } label: {
                                VStack(alignment: .leading) {
                                    Text(Chipnummer.formatiert(nummer)).monospacedDigit()
                                    Text("\(Chipnummer.land(nummer)) · \(anzahl(nummer)) Besuche")
                                        .font(.footnote).foregroundStyle(.secondary)
                                }
                            }
                        }
                    } header: {
                        Text("Unbekannte Nummern")
                    } footer: {
                        Text("Antippen und einen Namen vergeben. Nummer mit dem Heimtierausweis vergleichen.")
                    }
                }
                Section("Katzen") {
                    if katzen.isEmpty { Text("Noch keine Katze zugeordnet").foregroundStyle(.secondary) }
                    ForEach(katzen) { k in
                        Button {
                            bearbeiten = NummerAuswahl(id: k.chipnummer)
                        } label: {
                            VStack(alignment: .leading) {
                                Text(k.name).font(.headline)
                                Text("\(Chipnummer.formatiert(k.chipnummer)) · \(anzahl(k.chipnummer)) Besuche")
                                    .font(.footnote).monospacedDigit().foregroundStyle(.secondary)
                            }
                        }
                        .tint(.primary)
                    }
                    .onDelete { indizes in
                        for i in indizes { kontext.delete(katzen[i]) }
                    }
                }
            }
            .navigationTitle("Katzen")
            .sheet(item: $bearbeiten) { auswahl in KatzeBearbeiten(chipnummer: auswahl.id) }
        }
    }

    private var unbekannt: [String] {
        let bekannt = Set(katzen.map(\.chipnummer))
        return Set(besuche.map(\.nummer)).subtracting(bekannt).sorted()
    }

    private func anzahl(_ nummer: String) -> Int { besuche.filter { $0.nummer == nummer }.count }
}

/// Name und Notiz zu einer Chipnummer anlegen oder ändern
struct KatzeBearbeiten: View {
    let chipnummer: String
    @Environment(\.modelContext) private var kontext
    @Environment(\.dismiss) private var schliessen
    @Query private var katzen: [Katze]
    @State private var name = ""
    @State private var notiz = ""

    var body: some View {
        NavigationStack {
            Form {
                Section("Chip") {
                    Text(Chipnummer.formatiert(chipnummer)).monospacedDigit()
                    Text(Chipnummer.land(chipnummer)).foregroundStyle(.secondary)
                }
                Section("Katze") {
                    TextField("Name", text: $name)
                    TextField("Notiz", text: $notiz, axis: .vertical)
                }
            }
            .navigationTitle(vorhanden == nil ? "Katze zuordnen" : "Katze bearbeiten")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .cancellationAction) { Button("Abbrechen") { schliessen() } }
                ToolbarItem(placement: .confirmationAction) {
                    Button("Sichern") { sichern() }.disabled(name.trimmingCharacters(in: .whitespaces).isEmpty)
                }
            }
            .onAppear {
                name = vorhanden?.name ?? ""
                notiz = vorhanden?.notiz ?? ""
            }
        }
    }

    private var vorhanden: Katze? { katzen.first { $0.chipnummer == chipnummer } }

    private func sichern() {
        let n = name.trimmingCharacters(in: .whitespaces)
        if let k = vorhanden {
            k.name = n
            k.notiz = notiz
        } else {
            kontext.insert(Katze(chipnummer: chipnummer, name: n, notiz: notiz))
        }
        try? kontext.save()
        schliessen()
    }
}
