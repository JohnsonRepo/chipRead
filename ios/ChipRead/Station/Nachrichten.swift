// Nachrichten zwischen App und Station (BLE), Gegenstück zu
// firmware/teststation/lib/protokoll. Jede Nachricht ist ein kurzes JSON-Objekt.
// Aufbau: firmware/teststation/README.md, Abschnitt „Protokoll“.

import Foundation

/// Status der Station, kommt alle 5 s und nach jedem Befehl.
struct StationStatus: Decodable, Equatable {
    let fw: String
    let up: Int        // Sekunden seit dem Start
    let uhr: Int       // 1 = Uhr gestellt
    let boot: Int      // Nummer des Starts
    let a: Int         // aktueller Aufbau
    let name: String   // Kurzname des Aufbaus
    let bes: Int       // gespeicherte Besuche
    let next: Int      // nächste Besuchs-ID
    let les: Int       // Lesungen seit dem Start
    let err: Int       // Prüfsummenfehler seit dem Start
    let offen: Int     // offene Besuche

    var uhrGestellt: Bool { uhr == 1 }
}

/// Eine einzelne Lesung, live.
struct LesungNachricht: Decodable, Equatable {
    let nr: String
    let zeit: Int      // Unix-Zeit, 0 = Uhr nicht gestellt
    let s: Int         // Sekunden seit dem Start
    let boot: Int
    let a: Int
    let id: Int        // Besuch, zu dem die Lesung gehört
    let n: Int         // Lesungen in diesem Besuch
}

/// Ein abgeschlossener Besuch (live oder aus dem Verlauf).
struct BesuchNachricht: Decodable, Equatable {
    let id: Int
    let nr: String
    let von: Int       // Unix-Zeit, 0 = unbekannt
    let bis: Int
    let vs: Int        // Sekunden seit dem Start
    let bs: Int
    let boot: Int
    let n: Int         // Lesungen
    let a: Int         // Aufbau
    let offen: Int

    var vonDatum: Date? { von > 0 ? Date(timeIntervalSince1970: TimeInterval(von)) : nil }
    var bisDatum: Date? { bis > 0 ? Date(timeIntervalSince1970: TimeInterval(bis)) : nil }
}

enum Nachricht: Equatable {
    case status(StationStatus)
    case lesung(LesungNachricht)
    case besuch(BesuchNachricht)
    case ende(next: Int)
    case unbekannt(String)

    private struct Kopf: Decodable { let t: String }
    private struct Ende: Decodable { let next: Int }

    static func lesen(_ daten: Data) -> Nachricht {
        let dekoder = JSONDecoder()
        let text = String(decoding: daten, as: UTF8.self)
        guard let kopf = try? dekoder.decode(Kopf.self, from: daten) else { return .unbekannt(text) }
        do {
            switch kopf.t {
            case "status": return .status(try dekoder.decode(StationStatus.self, from: daten))
            case "lesung": return .lesung(try dekoder.decode(LesungNachricht.self, from: daten))
            case "besuch": return .besuch(try dekoder.decode(BesuchNachricht.self, from: daten))
            case "ende": return .ende(next: try dekoder.decode(Ende.self, from: daten).next)
            default: return .unbekannt(text)
            }
        } catch {
            return .unbekannt(text)
        }
    }
}

/// Befehle an die Station (Merkmal „befehl“).
enum StationBefehl: Equatable {
    case zeit(Date)
    case aufbau(nummer: Int, name: String)
    case verlaufAb(Int)
    case loeschen
    case test
    case status

    var json: String {
        switch self {
        case .zeit(let datum): return #"{"zeit":\#(Int(datum.timeIntervalSince1970))}"#
        case .aufbau(let nummer, let name): return #"{"aufbau":\#(nummer),"name":"\#(Self.displayName(name))"}"#
        case .verlaufAb(let id): return #"{"verlauf_ab":\#(max(0, id))}"#
        case .loeschen: return #"{"loeschen":true}"#
        case .test: return #"{"test":true}"#
        case .status: return #"{"status":true}"#
        }
    }

    var daten: Data { Data(json.utf8) }

    /// Das OLED kann nur ASCII: Umlaute umschreiben, Rest weglassen, höchstens 16 Zeichen.
    static func displayName(_ name: String) -> String {
        let ersetzt = name
            .replacingOccurrences(of: "ä", with: "ae").replacingOccurrences(of: "ö", with: "oe")
            .replacingOccurrences(of: "ü", with: "ue").replacingOccurrences(of: "Ä", with: "Ae")
            .replacingOccurrences(of: "Ö", with: "Oe").replacingOccurrences(of: "Ü", with: "Ue")
            .replacingOccurrences(of: "ß", with: "ss").replacingOccurrences(of: "−", with: "-")
        var ergebnis = String.UnicodeScalarView()
        for zeichen in ersetzt.unicodeScalars where ergebnis.count < 16 {
            if zeichen.value >= 0x20 && zeichen.value < 0x7F && zeichen != "\"" && zeichen != "\\" {
                ergebnis.append(zeichen)
            }
        }
        return String(ergebnis)
    }
}
