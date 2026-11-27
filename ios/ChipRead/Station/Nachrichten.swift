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

    /// Ab Firmware 1.1 kennt die Station den Entfernungssensor (tof, tbes, tende).
    /// Ältere Firmware ignoriert die Befehle dazu, dann käme nie ein „tende“.
    var kenntSensor: Bool {
        let teile = fw.split(separator: ".").map { Int($0) ?? 0 }
        let haupt = teile.first ?? 0
        let neben = teile.count > 1 ? teile[1] : 0
        return haupt > 1 || (haupt == 1 && neben >= 1)
    }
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

/// Live-Wert des Entfernungssensors VL53L0X (ab Firmware 1.1). Kommt alle 0,5 s,
/// solange die App verbunden ist, und sofort bei jedem Wechsel von nah zu fern.
/// Auch ohne Sensor, dann mit ok = 0.
struct TofNachricht: Decodable, Equatable {
    let mm: Int        // letzter Messwert, -1 = nichts im Sichtfeld oder kein Sensor
    let nah: Int       // 1 = Katze am Napf (entprellt)
    let ok: Int        // 1 = Sensor gefunden
    let id: Int        // laufender Sensorbesuch, 0 = keiner
    let tb: Int        // gespeicherte Sensorbesuche
    let sw: Int        // Schwelle in mm

    var abstand: Int? { mm >= 0 ? mm : nil }
    var istNah: Bool { nah == 1 }
    var sensorDa: Bool { ok == 1 }
    var laufenderBesuch: Int? { id > 0 ? id : nil }
}

/// Ein abgeschlossener Besuch nach dem Entfernungssensor (live oder aus dem Verlauf).
/// Ohne Chipnummer ist es ein Besuch ohne Lesung, genau der Fall, den die Messung sucht.
struct SensorbesuchNachricht: Decodable, Equatable {
    let id: Int
    let von: Int       // Unix-Zeit, 0 = unbekannt
    let bis: Int
    let vs: Int        // Sekunden seit dem Start
    let bs: Int
    let boot: Int
    let a: Int         // Aufbau
    let ns: Int        // Sekunden im Sichtfeld (nah)
    let mm: Int        // kleinster Abstand, -1 = keiner
    let n: Int         // Chiplesungen im Besuch
    let nr: String     // erste Chipnummer, "" = ohne Lesung
    let mehr: Int      // 1 = mehr als eine Chipnummer

    var vonDatum: Date? { von > 0 ? Date(timeIntervalSince1970: TimeInterval(von)) : nil }
    var bisDatum: Date? { bis > 0 ? Date(timeIntervalSince1970: TimeInterval(bis)) : nil }
    var minAbstand: Int? { mm >= 0 ? mm : nil }
    var ohneLesung: Bool { nr.isEmpty }
}

/// Update über WLAN (ab Firmware 1.3): Zustand des Update-Fensters, kommt bei jedem Wechsel.
struct WlanNachricht: Decodable, Equatable {
    let w: Int          // Zustand, siehe WlanZustand
    let ip: String?     // nur, wenn verbunden

    enum Zustand: Int {
        case aus = 0, verbindet = 1, bereit = 2, keineDaten = 3, fehler = 4, update = 5
    }

    var zustand: Zustand { Zustand(rawValue: w) ?? .aus }
}

enum Nachricht: Equatable {
    case status(StationStatus)
    case lesung(LesungNachricht)
    case besuch(BesuchNachricht)
    case ende(next: Int)
    case tof(TofNachricht)
    case sensorbesuch(SensorbesuchNachricht)
    case sensorEnde(next: Int)
    case wlan(WlanNachricht)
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
            case "tof": return .tof(try dekoder.decode(TofNachricht.self, from: daten))
            case "tbes": return .sensorbesuch(try dekoder.decode(SensorbesuchNachricht.self, from: daten))
            case "tende": return .sensorEnde(next: try dekoder.decode(Ende.self, from: daten).next)
            case "wlan": return .wlan(try dekoder.decode(WlanNachricht.self, from: daten))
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
    /// Schwelle des Entfernungssensors in mm (die Station nimmt 20–2000)
    case tofSchwelle(Int)
    /// Sensorbesuche ab dieser ID, zum Schluss kommt „tende“
    case tofVerlaufAb(Int)
    /// Live-Werte des Sensors und Status-Takt an (Vordergrund) oder aus (Hintergrund), ab Firmware 1.2.
    /// Ältere Firmware ignoriert den Befehl.
    case live(Bool)
    /// WLAN an und auf ein Update warten (ab Firmware 1.3), Antwort kommt als „wlan“.
    case update

    static let tofSchwelleBereich = 20...2000

    var json: String {
        switch self {
        case .zeit(let datum): return #"{"zeit":\#(Int(datum.timeIntervalSince1970))}"#
        case .aufbau(let nummer, let name): return #"{"aufbau":\#(nummer),"name":"\#(Self.displayName(name))"}"#
        case .verlaufAb(let id): return #"{"verlauf_ab":\#(max(0, id))}"#
        case .loeschen: return #"{"loeschen":true}"#
        case .test: return #"{"test":true}"#
        case .status: return #"{"status":true}"#
        case .tofSchwelle(let mm):
            let begrenzt = min(max(mm, Self.tofSchwelleBereich.lowerBound), Self.tofSchwelleBereich.upperBound)
            return #"{"tof_schwelle":\#(begrenzt)}"#
        case .tofVerlaufAb(let id): return #"{"tof_verlauf_ab":\#(max(0, id))}"#
        case .live(let an): return #"{"live":\#(an ? 1 : 0)}"#
        case .update: return #"{"update":true}"#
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
