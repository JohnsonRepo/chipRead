// Ereignismelder: entscheidet, wann die App eine Mitteilung zeigt, und formuliert sie.
// Reine Logik ohne UserNotifications und SwiftData, damit sie sich ohne iPhone testen lässt.
// StationVerbindung ruft sie bei jeder Live-Lesung und nach dem Abgleich des Verlaufs auf,
// Mitteilungen.swift zeigt das Ergebnis an.

import Foundation

/// Einstellungen der Mitteilungen (in der App im Tab Katzen, gespeichert in UserDefaults)
struct MeldeEinstellungen: Equatable {
    var an = true
    /// Auch Chips melden, die noch keiner Katze zugeordnet sind
    var unbekannte = true
    /// Nur melden, wenn die Katze mindestens so viele Minuten nicht am Napf war, 0 = jeder Besuch
    var pauseMinuten = 0

    static let pausen = [0, 10, 30, 60, 180]

    static let schluesselAn = "meldenAn"
    static let schluesselUnbekannte = "meldenUnbekannte"
    static let schluesselPause = "meldenPause"

    /// Aus UserDefaults (dieselben Schlüssel wie @AppStorage in der Ansicht Mitteilungen)
    static func laden(_ d: UserDefaults = .standard) -> MeldeEinstellungen {
        MeldeEinstellungen(an: d.object(forKey: schluesselAn) as? Bool ?? true,
                           unbekannte: d.object(forKey: schluesselUnbekannte) as? Bool ?? true,
                           pauseMinuten: d.object(forKey: schluesselPause) as? Int ?? 0)
    }

    /// Für die Auswahl: "bei jedem Besuch", "nach 30 min Pause", "nach 1 h Pause"
    static func pauseText(_ minuten: Int) -> String {
        if minuten <= 0 { return "bei jedem Besuch" }
        return minuten % 60 == 0 ? "nach \(minuten / 60) h Pause" : "nach \(minuten) min Pause"
    }
}

/// Eine Mitteilung, fertig zum Anzeigen
struct Meldung: Equatable {
    /// Kennung der Mitteilung, eine neue mit gleicher Kennung ersetzt die alte
    let kennung: String
    let titel: String
    let text: String
    /// Mitteilungen derselben Katze stehen in der Mitteilungszentrale zusammen
    let gruppe: String
}

struct Ereignismelder {
    /// Was die App über eine Chipnummer weiß (nil = keiner Katze zugeordnet)
    struct Katzeninfo: Equatable {
        let name: String
        let melden: Bool
    }

    /// Ein Besuch, den die App erst beim Abgleich erfahren hat, weil das iPhone nicht verbunden war
    struct Nachgeholt: Equatable {
        let nummer: String
        let boot: Int
        let besuch: Int
        /// Beginn, nil = Uhr der Station war nicht gestellt
        let beginn: Date?
    }

    /// Nachgeholte Besuche, die älter sind, meldet die Sammelmeldung nicht mehr
    static let nachholenBis: TimeInterval = 24 * 3600
    /// So viele gemeldete Besuche merkt sich die App
    static let merkGrenze = 200

    /// Schlüssel der schon gemeldeten Besuche („Start-ID“), die neuesten zuletzt
    private(set) var gemeldet: [String]

    init(gemeldet: [String] = []) {
        self.gemeldet = Array(gemeldet.suffix(Self.merkGrenze))
    }

    /// Ein Besuch ist eindeutig über die Nummer des Starts der Station und seine ID
    static func schluessel(boot: Int, besuch: Int) -> String { "\(boot)-\(besuch)" }

    static func istTestchip(_ nummer: String) -> Bool { Chipnummer.landcode(nummer) == 999 }

    /// Schon gemeldet? Spart bei weiteren Lesungen desselben Besuchs die Abfragen der Datenbank.
    func kennt(boot: Int, besuch: Int) -> Bool { gemeldet.contains(Self.schluessel(boot: boot, besuch: besuch)) }

    /// Eine Live-Lesung. Gibt eine Mitteilung zurück, wenn damit ein Besuch beginnt, der noch nicht
    /// gemeldet ist und gemeldet werden soll. Jeder Besuch zählt nur einmal, auch wenn die
    /// Verbindung mitten im Besuch abreißt und wiederkommt.
    /// - letzterBesuch: Ende des vorigen Besuchs dieser Katze, nil = keiner bekannt
    mutating func ankunft(nummer: String, boot: Int, besuch: Int, zeit: Date, katze: Katzeninfo?,
                          letzterBesuch: Date?, einstellungen: MeldeEinstellungen,
                          zeitzone: TimeZone = .current) -> Meldung? {
        let s = Self.schluessel(boot: boot, besuch: besuch)
        guard !gemeldet.contains(s) else { return nil }
        merken(s)
        guard einstellungen.an, !Self.istTestchip(nummer) else { return nil }
        if let katze, !katze.melden { return nil }
        if katze == nil && !einstellungen.unbekannte { return nil }
        let abwesend = letzterBesuch.map { zeit.timeIntervalSince($0) }
        if einstellungen.pauseMinuten > 0, let abwesend, abwesend < Double(einstellungen.pauseMinuten * 60) {
            return nil
        }
        let uhr = Self.uhrzeit(zeit, zeitzone: zeitzone)
        guard let katze else {
            return Meldung(kennung: "ankunft-\(s)", titel: "Unbekannter Chip am Napf",
                           text: "\(Chipnummer.formatiert(nummer)) (\(Chipnummer.land(nummer))) · \(uhr) Uhr. "
                               + "In der App einer Katze zuordnen.",
                           gruppe: nummer)
        }
        let wann = abwesend.map { "Wieder da nach \(Self.dauer($0))" } ?? "Erster Besuch"
        return Meldung(kennung: "ankunft-\(s)", titel: "\(katze.name) ist am Napf", text: "\(wann) · \(uhr) Uhr",
                       gruppe: nummer)
    }

    /// Besuche, die beim Abgleich neu dazukamen, als eine Mitteilung: nur die der letzten 24 h,
    /// keine schon gemeldeten, keine Testchips.
    mutating func zusammenfassung(_ besuche: [Nachgeholt], katzen: [String: Katzeninfo],
                                  einstellungen: MeldeEinstellungen, jetzt: Date) -> Meldung? {
        var anzahl: [String: Int] = [:]
        var namen: [String] = []
        var unbekannt = 0
        for b in besuche {
            guard let beginn = b.beginn, jetzt.timeIntervalSince(beginn) <= Self.nachholenBis else { continue }
            let s = Self.schluessel(boot: b.boot, besuch: b.besuch)
            guard !gemeldet.contains(s) else { continue }
            merken(s)
            guard einstellungen.an, !Self.istTestchip(b.nummer) else { continue }
            if let katze = katzen[b.nummer] {
                guard katze.melden else { continue }
                if anzahl[katze.name] == nil { namen.append(katze.name) }
                anzahl[katze.name, default: 0] += 1
            } else if einstellungen.unbekannte {
                unbekannt += 1
            }
        }
        var teile = namen.map { "\($0) \(anzahl[$0] ?? 0)×" }
        if unbekannt > 0 { teile.append(unbekannt == 1 ? "1 unbekannter Chip" : "\(unbekannt) unbekannte Chips") }
        guard !teile.isEmpty else { return nil }
        let gesamt = anzahl.values.reduce(0, +) + unbekannt
        return Meldung(kennung: "nachgeholt-\(Int(jetzt.timeIntervalSince1970))",
                       titel: gesamt == 1 ? "1 Besuch, während das iPhone weg war" : "\(gesamt) Besuche, während das iPhone weg war",
                       text: teile.joined(separator: ", "), gruppe: "nachgeholt")
    }

    private mutating func merken(_ s: String) {
        gemeldet.append(s)
        if gemeldet.count > Self.merkGrenze { gemeldet.removeFirst(gemeldet.count - Self.merkGrenze) }
    }

    /// "16:05"
    static func uhrzeit(_ datum: Date, zeitzone: TimeZone = .current) -> String {
        var kalender = Calendar(identifier: .gregorian)
        kalender.timeZone = zeitzone
        let k = kalender.dateComponents([.hour, .minute], from: datum)
        return String(format: "%02d:%02d", k.hour ?? 0, k.minute ?? 0)
    }

    /// Für „Wieder da nach …“: "45 s", "12 min", "3 h 12 min", "1 Tag", "3 Tagen"
    static func dauer(_ sekunden: TimeInterval) -> String {
        let s = max(0, Int(sekunden))
        if s < 60 { return "\(s) s" }
        let minuten = s / 60
        if minuten < 60 { return "\(minuten) min" }
        let stunden = minuten / 60
        let rest = minuten % 60
        if stunden < 24 { return rest == 0 ? "\(stunden) h" : "\(stunden) h \(rest) min" }
        let tage = stunden / 24
        return tage == 1 ? "1 Tag" : "\(tage) Tagen"
    }
}
