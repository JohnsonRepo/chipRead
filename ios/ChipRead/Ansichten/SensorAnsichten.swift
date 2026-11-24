// Entfernungssensor VL53L0X der Napfstation (docs/12): Live-Wert mit Diagramm und
// Schwelle, letzter Sensorbesuch und die Zeile für Sensorbesuche im Verlauf.
// Die Station schickt die Werte ab Firmware 1.1 (Nachrichten tof, tbes, tende).

import Charts
import SwiftData
import SwiftUI

/// Abschnitte im Tab Live, sobald die Station Sensorwerte schickt
struct SensorAbschnitt: View {
    let tof: TofNachricht
    @Environment(StationVerbindung.self) private var station
    @Query private var katzen: [Katze]
    @Query(SensorAbschnitt.neuester) private var neueste: [Sensorbesuch]
    @State private var schwelleEntwurf: Int?

    static var neuester: FetchDescriptor<Sensorbesuch> {
        var abfrage = FetchDescriptor<Sensorbesuch>(sortBy: [SortDescriptor(\.stationsID, order: .reverse)])
        abfrage.fetchLimit = 1
        return abfrage
    }

    var body: some View {
        Section {
            if tof.sensorDa {
                messwert
                TofDiagramm(kurve: station.tofKurve, schwelle: tof.sw)
                    .padding(.vertical, 4)
                schwelle
            } else {
                Label("VL53L0X nicht gefunden", systemImage: "exclamationmark.triangle")
                Text("Die Station sucht ihn alle 30 s. Verkabelung prüfen: SDA an GPIO 21, SCL an GPIO 22, "
                     + "VIN an 3V3. Ohne Sensor zählt sie nur Chipbesuche.")
                    .font(.footnote).foregroundStyle(.secondary)
            }
            LabeledContent("Gespeicherte Sensorbesuche", value: "\(tof.tb)")
        } header: {
            Text("Entfernungssensor")
        } footer: {
            if tof.sensorDa {
                Text("Grau: näher als die Schwelle. Bleibt es 0,3 s so, zählt die Station eine Katze am Napf. "
                     + "Der Sensorbesuch endet 30 s nach dem letzten nahen Wert.")
            }
        }
        if let b = neueste.first {
            Section("Letzter Sensorbesuch") {
                SensorbesuchAnzeige(besuch: b, katze: name(b.nummer), aufbau: nil)
            }
        }
    }

    private var messwert: some View {
        VStack(alignment: .leading, spacing: 4) {
            HStack(alignment: .firstTextBaseline) {
                Text(tof.abstand.map { "\($0) mm" } ?? "–")
                    .font(.largeTitle.bold())
                Spacer()
                if tof.istNah {
                    Label("Katze am Napf", systemImage: "cat.fill").font(.headline)
                } else {
                    Label("frei", systemImage: "cat").foregroundStyle(.secondary)
                }
            }
            if tof.abstand == nil {
                Text("Nichts im Sichtfeld (bis 2 m)").font(.footnote).foregroundStyle(.secondary)
            }
            if let id = tof.laufenderBesuch {
                Text("Sensorbesuch \(id) läuft").font(.footnote).foregroundStyle(.secondary)
            }
        }
    }

    /// Schwelle erst einstellen, dann senden: Jeder Schritt einzeln ginge sonst an die Station
    @ViewBuilder private var schwelle: some View {
        let wert = schwelleEntwurf ?? tof.sw
        Stepper(value: Binding(get: { wert }, set: { schwelleEntwurf = $0 }),
                in: StationBefehl.tofSchwelleBereich, step: 10) {
            Text("Schwelle \(wert) mm")
        }
        if let entwurf = schwelleEntwurf, entwurf != tof.sw {
            HStack {
                Button("Verwerfen") { schwelleEntwurf = nil }
                Spacer()
                Button("\(entwurf) mm an die Station") {
                    station.tofSchwelleSetzen(entwurf)
                    schwelleEntwurf = nil
                }
                .bold()
            }
            .buttonStyle(.borderless)
        }
    }

    private func name(_ nummer: String) -> String? {
        nummer.isEmpty ? nil : katzen.first { $0.chipnummer == nummer }?.name
    }
}

/// Abstand der letzten 60 s mit der Schwelle. Eine Reihe, deshalb ohne Legende.
/// Die Linie reißt ab, wo nichts im Sichtfeld war. Antippen zeigt den Wert an der Stelle.
struct TofDiagramm: View {
    let kurve: TofKurve
    let schwelle: Int
    @Environment(\.colorScheme) private var schema
    @State private var auswahl: Double?

    var body: some View {
        let werte = kurve.messwerte
        let oben = TofKurve.obergrenze(schwelle: schwelle, werte: werte.compactMap(\.mm))
        Chart {
            // Bereich „nah“ unter der Schwelle
            RectangleMark(xStart: .value("Zeit", -TofKurve.dauer), xEnd: .value("Zeit", 0.0),
                          yStart: .value("Abstand", 0), yEnd: .value("Abstand", schwelle))
                .foregroundStyle(Color.gray.opacity(0.15))
            RuleMark(y: .value("Schwelle", schwelle))
                .lineStyle(StrokeStyle(lineWidth: 1))
                .foregroundStyle(Color.secondary)
                .annotation(position: .top, alignment: .leading) {
                    Text("Schwelle \(schwelle) mm").font(.caption2).foregroundStyle(.secondary)
                }
            ForEach(werte) { p in
                LineMark(x: .value("Zeit", kurve.sekunden(p)), y: .value("Abstand", p.mm ?? 0),
                         series: .value("Abschnitt", "\(p.abschnitt)"))
                    .lineStyle(StrokeStyle(lineWidth: 2, lineCap: .round, lineJoin: .round))
                    .foregroundStyle(linie)
            }
            ForEach(kurve.einzelne) { p in
                PointMark(x: .value("Zeit", kurve.sekunden(p)), y: .value("Abstand", p.mm ?? 0))
                    .symbolSize(50)
                    .foregroundStyle(linie)
            }
            if let auswahl, let p = kurve.naechster(bei: auswahl) {
                RuleMark(x: .value("Zeit", kurve.sekunden(p)))
                    .lineStyle(StrokeStyle(lineWidth: 1))
                    .foregroundStyle(Color.secondary)
                    .annotation(position: .top, spacing: 0,
                                overflowResolution: .init(x: .fit(to: .chart), y: .disabled)) {
                        Text(beschriftung(p))
                            .font(.caption)
                            .padding(4)
                            .background(.regularMaterial, in: RoundedRectangle(cornerRadius: 6))
                    }
            }
        }
        .chartXScale(domain: -TofKurve.dauer...0)
        .chartYScale(domain: 0...oben)
        .chartXAxis {
            AxisMarks(values: [-60.0, -45.0, -30.0, -15.0, 0.0]) { wert in
                AxisGridLine()
                AxisValueLabel {
                    if let s = wert.as(Double.self) {
                        Text(s == 0 ? "jetzt" : "−\(Int(-s)) s")
                    }
                }
            }
        }
        .chartYAxis { AxisMarks(position: .leading) }
        .chartYAxisLabel("mm")
        .chartXSelection(value: $auswahl)
        .frame(height: 180)
    }

    /// Reihe 1 der Diagrammpalette, je eine Stufe für Hell und Dunkel (Kontrast ≥ 3:1 geprüft)
    private var linie: Color {
        schema == .dark
            ? Color(red: 57 / 255.0, green: 135 / 255.0, blue: 229 / 255.0)    // #3987e5
            : Color(red: 42 / 255.0, green: 120 / 255.0, blue: 214 / 255.0)    // #2a78d6
    }

    private func beschriftung(_ p: TofPunkt) -> String {
        let wert = p.mm.map { "\($0) mm" } ?? "nichts im Sichtfeld"
        let vor = Int((-kurve.sekunden(p)).rounded())
        return vor == 0 ? wert : "\(wert), vor \(vor) s"
    }
}

/// Eine Zeile für einen Sensorbesuch (Live und Verlauf)
struct SensorbesuchAnzeige: View {
    let besuch: Sensorbesuch
    /// Name der Katze, falls die Nummer bekannt ist
    let katze: String?
    /// Aufbau, nil = nicht anzeigen
    let aufbau: String?

    var body: some View {
        VStack(alignment: .leading, spacing: 4) {
            HStack {
                if besuch.ohneLesung {
                    Label("Ohne Lesung", systemImage: "exclamationmark.triangle.fill")
                        .font(.headline)
                        .foregroundStyle(.orange)
                } else {
                    Text(katze ?? Chipnummer.formatiert(besuch.nummer)).font(.headline)
                }
                Spacer()
                Text(zeit).monospacedDigit().foregroundStyle(.secondary)
            }
            HStack {
                Text(details)
                Spacer()
                if let aufbau { Text(aufbau) }
            }
            .font(.footnote)
            .foregroundStyle(.secondary)
        }
    }

    private var zeit: String {
        if let von = besuch.von { return von.formatted(date: .omitted, time: .shortened) }
        return "Start \(besuch.boot), +\(besuch.vs) s"
    }

    private var details: String {
        var teile = ["\(besuch.dauer) s, davon \(besuch.imSichtfeld) s nah"]
        if let mm = besuch.minAbstand { teile.append("min. \(mm) mm") }
        if !besuch.ohneLesung { teile.append("\(besuch.lesungen)× gelesen") }
        if besuch.mehrereNummern { teile.append("mehrere Nummern") }
        return teile.joined(separator: " · ")
    }
}
