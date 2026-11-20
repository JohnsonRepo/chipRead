import SwiftData
import SwiftUI

struct VerlaufAnsicht: View {
    @Query(sort: \Besuch.stationsID, order: .reverse) private var besuche: [Besuch]
    @Query(sort: \Katze.name) private var katzen: [Katze]
    @Query(sort: \Aufbau.nummer) private var aufbauten: [Aufbau]
    @State private var filterKatze: String?
    @State private var filterAufbau: Int?

    var body: some View {
        NavigationStack {
            List {
                if besuche.isEmpty {
                    ContentUnavailableView("Noch keine Besuche", systemImage: "cat",
                                           description: Text("Verbinde dich mit der Station, die App holt die Besuche dann ab."))
                }
                ForEach(tage) { tag in
                    Section("\(tag.id.formatted(date: .complete, time: .omitted)) · \(tag.besuche.count)") {
                        ForEach(tag.besuche) { b in zeile(b) }
                    }
                }
            }
            .navigationTitle("Verlauf")
            .toolbar {
                ToolbarItem(placement: .topBarLeading) { filter }
                ToolbarItem(placement: .topBarTrailing) {
                    ShareLink(item: CSVDatei(text: CSVExport.text(gefiltert.map(exportZeile))),
                              preview: SharePreview("ChipRead-Besuche.csv")) {
                        Image(systemName: "square.and.arrow.up")
                    }
                    .disabled(gefiltert.isEmpty)
                }
            }
        }
    }

    private var gefiltert: [Besuch] {
        besuche.filter {
            (filterKatze == nil || $0.nummer == filterKatze) && (filterAufbau == nil || $0.aufbauNummer == filterAufbau)
        }
    }

    private struct Tag: Identifiable {
        let id: Date
        let besuche: [Besuch]
    }

    private var tage: [Tag] {
        Dictionary(grouping: gefiltert) { Calendar.current.startOfDay(for: $0.zeitpunkt) }
            .sorted { $0.key > $1.key }
            .map { Tag(id: $0.key, besuche: $0.value.sorted { $0.zeitpunkt > $1.zeitpunkt }) }
    }

    private var filter: some View {
        Menu {
            Picker("Katze", selection: $filterKatze) {
                Text("Alle Katzen").tag(String?.none)
                ForEach(katzen) { k in Text(k.name).tag(String?.some(k.chipnummer)) }
            }
            Picker("Aufbau", selection: $filterAufbau) {
                Text("Alle Aufbauten").tag(Int?.none)
                ForEach(aufbauten) { a in Text("\(a.nummer) – \(a.name)").tag(Int?.some(a.nummer)) }
            }
        } label: {
            Image(systemName: filterKatze == nil && filterAufbau == nil
                  ? "line.3.horizontal.decrease.circle" : "line.3.horizontal.decrease.circle.fill")
        }
    }

    private func zeile(_ b: Besuch) -> some View {
        VStack(alignment: .leading, spacing: 4) {
            HStack {
                Text(name(b.nummer) ?? Chipnummer.formatiert(b.nummer)).font(.headline)
                Spacer()
                Text(zeit(b)).monospacedDigit().foregroundStyle(.secondary)
            }
            HStack {
                Text("\(b.lesungen)× gelesen, \(b.dauer) s")
                Spacer()
                Text(aufbauName(b.aufbauNummer))
            }
            .font(.footnote)
            .foregroundStyle(.secondary)
        }
    }

    private func zeit(_ b: Besuch) -> String {
        if let von = b.von { return von.formatted(date: .omitted, time: .shortened) }
        return "Start \(b.boot), +\(b.vs) s"
    }

    private func name(_ nummer: String) -> String? { katzen.first { $0.chipnummer == nummer }?.name }

    private func aufbauName(_ nummer: Int) -> String {
        aufbauten.first { $0.nummer == nummer }?.name ?? "Aufbau \(nummer)"
    }

    private func exportZeile(_ b: Besuch) -> BesuchZeile {
        BesuchZeile(stationsID: b.stationsID, nummer: b.nummer, katze: name(b.nummer) ?? "", von: b.von, bis: b.bis,
                    dauer: b.dauer, lesungen: b.lesungen, aufbauNummer: b.aufbauNummer,
                    aufbauName: aufbauName(b.aufbauNummer), boot: b.boot, vs: b.vs, bs: b.bs)
    }
}
