import SwiftData
import SwiftUI

struct AufbauAnsicht: View {
    @Environment(StationVerbindung.self) private var station
    @Environment(\.modelContext) private var kontext
    @Query(sort: \Aufbau.nummer) private var aufbauten: [Aufbau]
    @State private var bearbeiten: Aufbau?
    @State private var neu = false

    var body: some View {
        NavigationStack {
            List {
                Section {
                    ForEach(aufbauten) { a in
                        Button {
                            station.aufbauSetzen(a)
                        } label: {
                            HStack {
                                VStack(alignment: .leading) {
                                    Text("\(a.nummer) – \(a.name)").font(.headline)
                                    Text(beschreibung(a)).font(.footnote).foregroundStyle(.secondary)
                                }
                                Spacer()
                                if station.status?.a == a.nummer {
                                    Image(systemName: "checkmark.circle.fill").foregroundStyle(.green)
                                }
                            }
                        }
                        .tint(.primary)
                        .swipeActions {
                            Button("Bearbeiten") { bearbeiten = a }.tint(.blue)
                        }
                    }
                    .onDelete { indizes in
                        for i in indizes { kontext.delete(aufbauten[i]) }
                    }
                } header: {
                    Text("Aufbau wählen")
                } footer: {
                    Text("Antippen schickt den Aufbau an die Station. Jeder Besuch trägt den Aufbau, der beim Lesen aktiv war. "
                         + "Erst umbauen, dann hier umschalten.")
                }
                if aufbauten.isEmpty {
                    Button("Vorlagen anlegen (45°, Schlitz 1 und 2)") {
                        for a in Aufbau.vorlagen() { kontext.insert(a) }
                        try? kontext.save()
                    }
                }
            }
            .navigationTitle("Aufbau")
            .toolbar {
                ToolbarItem(placement: .topBarTrailing) {
                    Button("Neu", systemImage: "plus") { neu = true }
                }
            }
            .sheet(item: $bearbeiten) { a in AufbauBearbeiten(aufbau: a) }
            .sheet(isPresented: $neu) { AufbauBearbeiten(aufbau: nil) }
        }
    }

    private func beschreibung(_ a: Aufbau) -> String {
        let lage: String
        switch a.richtung {
        case 1: lage = "Spule \(a.winkel)°, hohe Kante hinten (Schlitz 2)"
        case -1: lage = "Spule \(a.winkel)°, hohe Kante vorn (Schlitz 1)"
        default: lage = a.winkel == 0 ? "Spule flach" : "Spule \(a.winkel)°"
        }
        return "\(lage) · Napf: \(a.napf)"
    }
}

struct AufbauBearbeiten: View {
    let aufbau: Aufbau?
    @Environment(\.modelContext) private var kontext
    @Environment(\.dismiss) private var schliessen
    @Query(sort: \Aufbau.nummer) private var aufbauten: [Aufbau]
    @State private var name = ""
    @State private var winkel = 45
    @State private var richtung = 1
    @State private var napf = "Kunststoff"
    @State private var notiz = ""

    var body: some View {
        NavigationStack {
            Form {
                TextField("Name (höchstens 16 Zeichen fürs Display)", text: $name)
                Picker("Lage", selection: $richtung) {
                    Text("Hohe Kante vorn (Schlitz 1)").tag(-1)
                    Text("Hohe Kante hinten (Schlitz 2)").tag(1)
                    Text("Flach").tag(0)
                }
                if richtung != 0 {
                    Stepper("Winkel \(winkel)°", value: $winkel, in: 5...90, step: 5)
                }
                Picker("Napf", selection: $napf) {
                    ForEach(["Kunststoff", "Keramik", "Aluminium"], id: \.self) { Text($0) }
                }
                TextField("Notiz", text: $notiz, axis: .vertical)
            }
            .navigationTitle(aufbau == nil ? "Neuer Aufbau" : "Aufbau \(aufbau!.nummer)")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .cancellationAction) { Button("Abbrechen") { schliessen() } }
                ToolbarItem(placement: .confirmationAction) {
                    Button("Sichern") { sichern() }.disabled(name.trimmingCharacters(in: .whitespaces).isEmpty)
                }
            }
            .onAppear {
                guard let a = aufbau else { return }
                name = a.name
                winkel = max(5, a.winkel)
                richtung = a.richtung
                napf = a.napf
                notiz = a.notiz
            }
        }
    }

    private func sichern() {
        let w = richtung == 0 ? 0 : winkel
        if let a = aufbau {
            a.name = name
            a.winkel = w
            a.richtung = richtung
            a.napf = napf
            a.notiz = notiz
        } else {
            let nummer = (aufbauten.map(\.nummer).max() ?? 0) + 1
            kontext.insert(Aufbau(nummer: nummer, name: name, winkel: w, richtung: richtung, napf: napf, notiz: notiz))
        }
        try? kontext.save()
        schliessen()
    }
}
