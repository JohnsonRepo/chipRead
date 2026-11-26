// Daten der App (SwiftData). Verknüpft wird über die Chipnummer und die
// Aufbau-Nummer, so bleiben Besuche auch ohne zugeordnete Katze erhalten.

import Foundation
import SwiftData

@Model
final class Katze {
    @Attribute(.unique) var chipnummer: String
    var name: String
    var notiz: String
    var erstellt: Date
    /// Mitteilung bei jedem Besuch (Ereignismelder). Mit Standardwert, damit ältere Daten ohne
    /// das Feld beim Update der App weiter laden.
    var melden: Bool = true

    init(chipnummer: String, name: String, notiz: String = "", melden: Bool = true) {
        self.chipnummer = chipnummer
        self.name = name
        self.notiz = notiz
        self.erstellt = .now
        self.melden = melden
    }
}

@Model
final class Besuch {
    /// ID der Station, eindeutig je Station
    @Attribute(.unique) var stationsID: Int
    var nummer: String
    var von: Date?
    var bis: Date?
    var boot: Int
    var vs: Int
    var bs: Int
    var lesungen: Int
    var aufbauNummer: Int
    var empfangen: Date

    init(_ n: BesuchNachricht) {
        stationsID = n.id
        nummer = n.nr
        von = n.vonDatum
        bis = n.bisDatum
        boot = n.boot
        vs = n.vs
        bs = n.bs
        lesungen = n.n
        aufbauNummer = n.a
        empfangen = .now
    }

    func aktualisieren(_ n: BesuchNachricht) {
        nummer = n.nr
        if let d = n.vonDatum { von = d }
        if let d = n.bisDatum { bis = d }
        boot = n.boot
        vs = n.vs
        bs = n.bs
        lesungen = n.n
        aufbauNummer = n.a
    }

    /// Dauer von der ersten bis zur letzten Lesung in Sekunden
    var dauer: Int { max(0, bs - vs) }
    /// Zum Sortieren und Gruppieren: Beginn, sonst Empfang in der App
    var zeitpunkt: Date { von ?? empfangen }
}

/// Ein Besuch nach dem Entfernungssensor VL53L0X (Napfstation, docs/12). Zählt auch
/// Besuche, in denen der Chip nicht gelesen wurde. Eigene IDs, unabhängig von `Besuch`.
@Model
final class Sensorbesuch {
    /// ID der Station, eindeutig je Station
    @Attribute(.unique) var stationsID: Int
    var von: Date?
    var bis: Date?
    var boot: Int
    var vs: Int
    var bs: Int
    var aufbauNummer: Int
    /// Sekunden, in denen etwas näher als die Schwelle war
    var imSichtfeld: Int
    /// kleinster Abstand in mm, nil = keiner
    var minAbstand: Int?
    /// Chiplesungen im Besuch
    var lesungen: Int
    /// erste Chipnummer, "" = Besuch ohne Lesung
    var nummer: String
    var mehrereNummern: Bool
    var empfangen: Date

    init(_ n: SensorbesuchNachricht) {
        stationsID = n.id
        von = n.vonDatum
        bis = n.bisDatum
        boot = n.boot
        vs = n.vs
        bs = n.bs
        aufbauNummer = n.a
        imSichtfeld = n.ns
        minAbstand = n.minAbstand
        lesungen = n.n
        nummer = n.nr
        mehrereNummern = n.mehr == 1
        empfangen = .now
    }

    func aktualisieren(_ n: SensorbesuchNachricht) {
        if let d = n.vonDatum { von = d }
        if let d = n.bisDatum { bis = d }
        boot = n.boot
        vs = n.vs
        bs = n.bs
        aufbauNummer = n.a
        imSichtfeld = n.ns
        minAbstand = n.minAbstand
        lesungen = n.n
        nummer = n.nr
        mehrereNummern = n.mehr == 1
    }

    /// Dauer vom ersten bis zum letzten nahen Messwert in Sekunden
    var dauer: Int { max(0, bs - vs) }
    /// Zum Sortieren und Gruppieren: Beginn, sonst Empfang in der App
    var zeitpunkt: Date { von ?? empfangen }
    var ohneLesung: Bool { nummer.isEmpty }
}

@Model
final class Aufbau {
    @Attribute(.unique) var nummer: Int
    var name: String
    /// 0 = flach, sonst Neigung der Spule in Grad
    var winkel: Int
    /// -1 = hohe Kante vorn zur Katze (Grube 1), +1 = hohe Kante hinten (Grube 2), 0 = flach
    var richtung: Int
    var napf: String
    var notiz: String
    var zuletztAktiv: Date?

    init(nummer: Int, name: String, winkel: Int, richtung: Int, napf: String = "Kunststoff", notiz: String = "") {
        self.nummer = nummer
        self.name = name
        self.winkel = winkel
        self.richtung = richtung
        self.napf = napf
        self.notiz = notiz
    }

    /// Kurzname für das OLED der Station
    var kurzname: String { StationBefehl.displayName(name) }

    /// Die Aufbauten aus docs/11: Spule 45° in Grube 1 bzw. 2 (je eine Abdeckung), jeweils mit dem
    /// Napf aus Kunststoff und zum Vergleich mit dem Alunapf
    static func vorlagen() -> [Aufbau] {
        [
            Aufbau(nummer: 1, name: "45 Kante vorn", winkel: 45, richtung: -1),
            Aufbau(nummer: 2, name: "45 Kante hinten", winkel: 45, richtung: 1),
            Aufbau(nummer: 3, name: "45 vorn Alu", winkel: 45, richtung: -1, napf: "Aluminium"),
            Aufbau(nummer: 4, name: "45 hinten Alu", winkel: 45, richtung: 1, napf: "Aluminium"),
        ]
    }
}
