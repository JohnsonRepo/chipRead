import SwiftData
import SwiftUI

struct KatzenAnsicht: View {
    @Environment(\.modelContext) private var kontext
    @Query(sort: \Katze.name) private var katzen: [Katze]
    @Query private var besuche: [Besuch]
    @State private var bearbeiten: NummerAuswahl?
    @State private var mitteilungen = false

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
                    if katzen.isEmpty {
                        Text("Noch keine Katze. Mit + eine Chipnummer und einen Namen anlegen oder oben eine gelesene Nummer antippen.")
                            .foregroundStyle(.secondary)
                    }
                    ForEach(katzen) { k in
                        Button {
                            bearbeiten = NummerAuswahl(id: k.chipnummer)
                        } label: {
                            HStack {
                                VStack(alignment: .leading) {
                                    Text(k.name).font(.headline)
                                    Text("\(Chipnummer.formatiert(k.chipnummer)) · \(anzahl(k.chipnummer)) Besuche")
                                        .font(.footnote).monospacedDigit().foregroundStyle(.secondary)
                                    if let z = zuletzt(k.chipnummer) {
                                        Text("zuletzt \(z, format: .relative(presentation: .named))")
                                            .font(.footnote).foregroundStyle(.secondary)
                                    }
                                }
                                Spacer()
                                if !k.melden {
                                    Image(systemName: "bell.slash").foregroundStyle(.secondary)
                                }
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
            .toolbar {
                ToolbarItem(placement: .topBarLeading) {
                    Button("Mitteilungen", systemImage: "bell") { mitteilungen = true }
                }
                ToolbarItem(placement: .topBarTrailing) {
                    Button("Katze anlegen", systemImage: "plus") { bearbeiten = NummerAuswahl(id: "") }
                }
            }
            .sheet(item: $bearbeiten) { auswahl in KatzeBearbeiten(chipnummer: auswahl.id) }
            .sheet(isPresented: $mitteilungen) { MitteilungenAnsicht() }
        }
    }

    private var unbekannt: [String] {
        let bekannt = Set(katzen.map(\.chipnummer))
        return Set(besuche.map(\.nummer)).subtracting(bekannt).sorted()
    }

    private func anzahl(_ nummer: String) -> Int { besuche.filter { $0.nummer == nummer }.count }

    /// Ende des letzten Besuchs
    private func zuletzt(_ nummer: String) -> Date? {
        besuche.filter { $0.nummer == nummer }.map { $0.bis ?? $0.zeitpunkt }.max()
    }
}

/// Name, Notiz und Mitteilung zu einer Chipnummer anlegen oder ändern. Leere Chipnummer: neue Katze,
/// die Nummer wird eingetippt (aus dem Heimtierausweis), auch bevor die Station sie gelesen hat.
struct KatzeBearbeiten: View {
    let chipnummer: String
    @Environment(\.modelContext) private var kontext
    @Environment(\.dismiss) private var schliessen
    @Query private var katzen: [Katze]
    @State private var eingabe = ""
    @State private var name = ""
    @State private var notiz = ""
    @State private var melden = true

    private var neu: Bool { chipnummer.isEmpty }
    private var nummer: String { neu ? Chipnummer.bereinigt(eingabe) : chipnummer }
    private var vorhanden: Katze? { katzen.first { $0.chipnummer == nummer } }

    var body: some View {
        NavigationStack {
            Form {
                Section {
                    if neu {
                        TextField("15 Ziffern", text: $eingabe)
                            .keyboardType(.numberPad)
                            .monospacedDigit()
                        if Chipnummer.gueltig(nummer) {
                            Text("\(Chipnummer.formatiert(nummer)) · \(Chipnummer.land(nummer))")
                                .foregroundStyle(.secondary)
                        } else if !eingabe.isEmpty {
                            Text("\(nummer.count) von 15 Ziffern").foregroundStyle(.secondary)
                        }
                        if let k = vorhanden {
                            Text("Die Nummer gehört schon zu \(k.name)").foregroundStyle(.red)
                        }
                    } else {
                        Text(Chipnummer.formatiert(chipnummer)).monospacedDigit()
                        Text(Chipnummer.land(chipnummer)).foregroundStyle(.secondary)
                    }
                } header: {
                    Text("Chip")
                } footer: {
                    if neu { Text("Die Nummer steht im Heimtierausweis oder auf dem Aufkleber des Chips.") }
                }
                Section {
                    TextField("Name", text: $name)
                    TextField("Notiz", text: $notiz, axis: .vertical)
                    Toggle("Besuche melden", isOn: $melden)
                } header: {
                    Text("Katze")
                } footer: {
                    Text("Mitteilung, sobald diese Katze an den Napf kommt (Einstellungen unter Mitteilungen).")
                }
            }
            .navigationTitle(neu ? "Katze anlegen" : (vorhanden == nil ? "Katze zuordnen" : "Katze bearbeiten"))
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .cancellationAction) { Button("Abbrechen") { schliessen() } }
                ToolbarItem(placement: .confirmationAction) {
                    Button("Sichern") { sichern() }.disabled(!kannSichern)
                }
            }
            .onAppear {
                guard !neu, let k = vorhanden else { return }
                name = k.name
                notiz = k.notiz
                melden = k.melden
            }
        }
    }

    private var kannSichern: Bool {
        !name.trimmingCharacters(in: .whitespaces).isEmpty && Chipnummer.gueltig(nummer) && !(neu && vorhanden != nil)
    }

    private func sichern() {
        let n = name.trimmingCharacters(in: .whitespaces)
        if !neu, let k = vorhanden {
            k.name = n
            k.notiz = notiz
            k.melden = melden
        } else {
            kontext.insert(Katze(chipnummer: nummer, name: n, notiz: notiz, melden: melden))
        }
        try? kontext.save()
        schliessen()
    }
}
