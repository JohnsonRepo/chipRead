import SwiftData
import SwiftUI

struct VerlaufAnsicht: View {
    /// Chipbesuche (Lesemodul) oder Sensorbesuche (VL53L0X, auch ohne Lesung)
    enum Art: Hashable {
        case chip
        case sensor
    }

    @Query(sort: \Besuch.stationsID, order: .reverse) private var besuche: [Besuch]
    @Query(sort: \Sensorbesuch.stationsID, order: .reverse) private var sensorbesuche: [Sensorbesuch]
    @Query(sort: \Katze.name) private var katzen: [Katze]
    @Query(sort: \Aufbau.nummer) private var aufbauten: [Aufbau]
    @State private var filterKatze: String?
    @State private var filterAufbau: Int?
    @State private var art: Art = .chip
    @State private var nurOhneLesung = false

    var body: some View {
        NavigationStack {
            List {
                if !sensorbesuche.isEmpty {
                    Picker("Art", selection: $art) {
                        Text("Chipbesuche").tag(Art.chip)
                        Text("Sensorbesuche").tag(Art.sensor)
                    }
                    .pickerStyle(.segmented)
                    .listRowBackground(Color.clear)
                    .listRowInsets(EdgeInsets())
                }
                if zeigtSensor {
                    ForEach(nachTagen(sensorGefiltert, zeitpunkt: \Sensorbesuch.zeitpunkt)) { tag in
                        Section(sensorKopf(tag)) {
                            ForEach(tag.eintraege) { b in
                                SensorbesuchAnzeige(besuch: b, katze: name(b.nummer), aufbau: aufbauName(b.aufbauNummer))
                            }
                        }
                    }
                } else {
                    if besuche.isEmpty {
                        ContentUnavailableView("Noch keine Besuche", systemImage: "cat",
                                               description: Text("Verbinde dich mit der Station, die App holt die Besuche dann ab."))
                    }
                    ForEach(nachTagen(gefiltert, zeitpunkt: \Besuch.zeitpunkt)) { tag in
                        Section("\(tag.id.formatted(date: .complete, time: .omitted)) · \(tag.eintraege.count)") {
                            ForEach(tag.eintraege) { b in zeile(b) }
                        }
                    }
                }
            }
            .navigationTitle("Verlauf")
            .toolbar {
                ToolbarItem(placement: .topBarLeading) { filter }
                ToolbarItem(placement: .topBarTrailing) {
                    if zeigtSensor {
                        ShareLink(item: SensorCSVDatei(text: CSVExport.sensorText(sensorGefiltert.map(exportZeile))),
                                  preview: SharePreview("ChipRead-Sensorbesuche.csv")) {
                            Image(systemName: "square.and.arrow.up")
                        }
                        .disabled(sensorGefiltert.isEmpty)
                    } else {
                        ShareLink(item: CSVDatei(text: CSVExport.text(gefiltert.map(exportZeile))),
                                  preview: SharePreview("ChipRead-Besuche.csv")) {
                            Image(systemName: "square.and.arrow.up")
                        }
                        .disabled(gefiltert.isEmpty)
                    }
                }
            }
        }
    }

    /// Sensorbesuche nur, wenn es welche gibt (Napfstation mit VL53L0X)
    private var zeigtSensor: Bool { art == .sensor && !sensorbesuche.isEmpty }

    private var gefiltert: [Besuch] {
        besuche.filter {
            (filterKatze == nil || $0.nummer == filterKatze) && (filterAufbau == nil || $0.aufbauNummer == filterAufbau)
        }
    }

    private var sensorGefiltert: [Sensorbesuch] {
        sensorbesuche.filter {
            (filterKatze == nil || $0.nummer == filterKatze) && (filterAufbau == nil || $0.aufbauNummer == filterAufbau)
                && (!nurOhneLesung || $0.ohneLesung)
        }
    }

    private struct Tag<Eintrag>: Identifiable {
        let id: Date
        let eintraege: [Eintrag]
    }

    private func nachTagen<Eintrag>(_ liste: [Eintrag], zeitpunkt: (Eintrag) -> Date) -> [Tag<Eintrag>] {
        Dictionary(grouping: liste) { Calendar.current.startOfDay(for: zeitpunkt($0)) }
            .sorted { $0.key > $1.key }
            .map { Tag(id: $0.key, eintraege: $0.value.sorted { zeitpunkt($0) > zeitpunkt($1) }) }
    }

    private func sensorKopf(_ tag: Tag<Sensorbesuch>) -> String {
        let ohne = tag.eintraege.filter(\.ohneLesung).count
        return "\(tag.id.formatted(date: .complete, time: .omitted)) · \(tag.eintraege.count), \(ohne) ohne Lesung"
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
            if zeigtSensor {
                Toggle("Nur ohne Lesung", isOn: $nurOhneLesung)
            }
        } label: {
            Image(systemName: filterAktiv ? "line.3.horizontal.decrease.circle.fill" : "line.3.horizontal.decrease.circle")
        }
    }

    private var filterAktiv: Bool {
        filterKatze != nil || filterAufbau != nil || (zeigtSensor && nurOhneLesung)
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

    private func name(_ nummer: String) -> String? {
        nummer.isEmpty ? nil : katzen.first { $0.chipnummer == nummer }?.name
    }

    private func aufbauName(_ nummer: Int) -> String {
        aufbauten.first { $0.nummer == nummer }?.name ?? "Aufbau \(nummer)"
    }

    private func exportZeile(_ b: Besuch) -> BesuchZeile {
        BesuchZeile(stationsID: b.stationsID, nummer: b.nummer, katze: name(b.nummer) ?? "", von: b.von, bis: b.bis,
                    dauer: b.dauer, lesungen: b.lesungen, aufbauNummer: b.aufbauNummer,
                    aufbauName: aufbauName(b.aufbauNummer), boot: b.boot, vs: b.vs, bs: b.bs)
    }

    private func exportZeile(_ b: Sensorbesuch) -> SensorbesuchZeile {
        SensorbesuchZeile(stationsID: b.stationsID, von: b.von, bis: b.bis, dauer: b.dauer, imSichtfeld: b.imSichtfeld,
                          minAbstand: b.minAbstand, lesungen: b.lesungen, nummer: b.nummer,
                          katze: name(b.nummer) ?? "", mehrereNummern: b.mehrereNummern,
                          aufbauNummer: b.aufbauNummer, aufbauName: aufbauName(b.aufbauNummer), boot: b.boot,
                          vs: b.vs, bs: b.bs)
    }
}
