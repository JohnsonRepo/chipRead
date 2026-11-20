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

enum CSVExport {
    static let kopf = "id;nummer;katze;von;bis;dauer_s;lesungen;aufbau;aufbau_name;boot;vs;bs"

    static func text(_ zeilen: [BesuchZeile], zeitzone: TimeZone = .current) -> String {
        let format = DateFormatter()
        format.locale = Locale(identifier: "en_US_POSIX")
        format.timeZone = zeitzone
        format.dateFormat = "yyyy-MM-dd HH:mm:ss"
        let datum: (Date?) -> String = { $0.map { format.string(from: $0) } ?? "" }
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
