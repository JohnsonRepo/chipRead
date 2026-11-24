// Export der Besuche als CSV (Semikolon, für Excel und Numbers mit deutscher Einstellung)

import CoreTransferable
import Foundation
import UniformTypeIdentifiers

struct BesuchZeile: Equatable {
    var stationsID: Int
    var nummer: String
    var katze: String
    var von: Date?
    var bis: Date?
    var dauer: Int
    var lesungen: Int
    var aufbauNummer: Int
    var aufbauName: String
    var boot: Int
    var vs: Int
    var bs: Int
}

/// Ein Sensorbesuch (VL53L0X) für die CSV. Leere Nummer = Besuch ohne Lesung.
struct SensorbesuchZeile: Equatable {
    var stationsID: Int
    var von: Date?
    var bis: Date?
    var dauer: Int
    var imSichtfeld: Int
    var minAbstand: Int?
    var lesungen: Int
    var nummer: String
    var katze: String
    var mehrereNummern: Bool
    var aufbauNummer: Int
    var aufbauName: String
    var boot: Int
    var vs: Int
    var bs: Int
}

enum CSVExport {
    static let kopf = "id;nummer;katze;von;bis;dauer_s;lesungen;aufbau;aufbau_name;boot;vs;bs"
    static let sensorKopf =
        "id;von;bis;dauer_s;nah_s;min_mm;ohne_lesung;lesungen;nummer;katze;mehrere;aufbau;aufbau_name;boot;vs;bs"

    static func text(_ zeilen: [BesuchZeile], zeitzone: TimeZone = .current) -> String {
        let datum = datumsformat(zeitzone)
        var ergebnis = [kopf]
        for z in zeilen {
            let felder = [
                String(z.stationsID), z.nummer, z.katze, datum(z.von), datum(z.bis), String(z.dauer),
                String(z.lesungen), String(z.aufbauNummer), z.aufbauName, String(z.boot), String(z.vs), String(z.bs),
            ]
            ergebnis.append(felder.map(feld).joined(separator: ";"))
        }
        return ergebnis.joined(separator: "\n") + "\n"
    }

    static func sensorText(_ zeilen: [SensorbesuchZeile], zeitzone: TimeZone = .current) -> String {
        let datum = datumsformat(zeitzone)
        var ergebnis = [sensorKopf]
        for z in zeilen {
            let felder = [
                String(z.stationsID), datum(z.von), datum(z.bis), String(z.dauer), String(z.imSichtfeld),
                z.minAbstand.map(String.init) ?? "", z.nummer.isEmpty ? "1" : "0", String(z.lesungen), z.nummer,
                z.katze, z.mehrereNummern ? "1" : "0", String(z.aufbauNummer), z.aufbauName, String(z.boot),
                String(z.vs), String(z.bs),
            ]
            ergebnis.append(felder.map(feld).joined(separator: ";"))
        }
        return ergebnis.joined(separator: "\n") + "\n"
    }

    /// Datum wie „2026-11-24 14:48:20“, leer wenn unbekannt
    private static func datumsformat(_ zeitzone: TimeZone) -> (Date?) -> String {
        let format = DateFormatter()
        format.locale = Locale(identifier: "en_US_POSIX")
        format.timeZone = zeitzone
        format.dateFormat = "yyyy-MM-dd HH:mm:ss"
        return { $0.map { format.string(from: $0) } ?? "" }
    }

    /// Feld in Anführungszeichen, wenn es Trennzeichen, Anführungszeichen oder Zeilenumbrüche enthält
    static func feld(_ s: String) -> String {
        guard s.contains(where: { $0 == ";" || $0 == "\"" || $0.isNewline }) else { return s }
        return "\"" + s.replacingOccurrences(of: "\"", with: "\"\"") + "\""
    }
}

/// Für ShareLink: die CSV als Datei
struct CSVDatei: Transferable {
    let text: String

    static var transferRepresentation: some TransferRepresentation {
        DataRepresentation(exportedContentType: .commaSeparatedText) { datei in
            Data(datei.text.utf8)
        }
        .suggestedFileName("ChipRead-Besuche.csv")
    }
}

/// Für ShareLink: die Sensorbesuche als Datei (eigener Typ wegen des Dateinamens)
struct SensorCSVDatei: Transferable {
    let text: String

    static var transferRepresentation: some TransferRepresentation {
        DataRepresentation(exportedContentType: .commaSeparatedText) { datei in
            Data(datei.text.utf8)
        }
        .suggestedFileName("ChipRead-Sensorbesuche.csv")
    }
}
