// Bluetooth-Verbindung zur Teststation (CoreBluetooth).
//
// Ablauf: Suche nach dem Dienst der Station, verbinden, status und daten
// abonnieren. Beim ersten Status nach dem Verbinden stellt die App die Uhr und
// holt alle Besuche ab, die sie noch nicht hat (ab Firmware 1.1 auch die
// Sensorbesuche des VL53L0X). Danach kommen Lesungen, Besuche und die Werte des
// Entfernungssensors live.
//
// Ereignismelder (26.11.2026): Beginnt ein Besuch, zeigt die App eine Mitteilung
// (Ereignismelder.swift entscheidet, Mitteilungen.swift zeigt). Das geht auch im
// Hintergrund (Hintergrundmodus bluetooth-central): Die Verbindung bleibt, iOS weckt
// die App für jede Lesung. Reißt die Verbindung ab, wartet ein Verbindungsauftrag,
// bis die Station wieder in Reichweite ist; hat iOS die App beendet, startet es sie
// dafür neu (State Restoration). Besuche ohne Verbindung meldet die App nach dem
// Abgleich in einer Sammelmeldung. Im Hintergrund schaltet sie die Live-Werte der
// Station ab (Befehl live, ab Firmware 1.2), damit das iPhone nicht zweimal pro
// Sekunde aufwacht.

import CoreBluetooth
import Foundation
import Observation
import SwiftData

@MainActor
@Observable
final class StationVerbindung: NSObject {
    enum Zustand: Equatable {
        case bluetoothAus
        case keineBerechtigung
        case suche
        case verbinde
        case verbunden
    }

    /// Ein Besuch, der gerade läuft (aus den Live-Lesungen)
    struct OffenerBesuch: Identifiable, Equatable {
        let id: Int
        let nummer: String
        var lesungen: Int
        var letzteLesung: Date
    }

    private(set) var zustand: Zustand = .suche
    private(set) var status: StationStatus?
    private(set) var letzteLesung: LesungNachricht?
    private(set) var letzteLesungAm: Date?
    private(set) var offeneBesuche: [OffenerBesuch] = []
    private(set) var verlaufLaeuft = false
    private(set) var verlaufNeu = 0
    private(set) var meldung: String?
    /// Letzter Wert des Entfernungssensors, nil = keiner seit dem Verbinden (Firmware vor 1.1)
    private(set) var tof: TofNachricht?
    /// Werte der letzten 60 s für das Diagramm
    private(set) var tofKurve = TofKurve()
    private(set) var sensorVerlaufLaeuft = false
    private(set) var sensorVerlaufNeu = 0
    /// Update über WLAN: letzter Zustand seit dem Verbinden, nil = keiner (Fenster nie geöffnet)
    private(set) var wlan: WlanNachricht?

    @ObservationIgnored private var zentrale: CBCentralManager!
    @ObservationIgnored private var station: CBPeripheral?
    @ObservationIgnored private var befehlMerkmal: CBCharacteristic?
    @ObservationIgnored private var warteschlange: [Data] = []
    @ObservationIgnored private var schreibtGerade = false
    @ObservationIgnored private var abgeglichen = false
    @ObservationIgnored private var sensorVerlaufAlles = false
    @ObservationIgnored private let kontext: ModelContext
    /// Entscheidet über Mitteilungen; die gemeldeten Besuche überstehen einen Neustart der App
    @ObservationIgnored private var melder = Ereignismelder(
        gemeldet: UserDefaults.standard.stringArray(forKey: StationVerbindung.gemeldetSchluessel) ?? [])
    /// Besuche, die erst beim Abgleich ankamen, für die Sammelmeldung
    @ObservationIgnored private var nachgeholt: [Ereignismelder.Nachgeholt] = []
    @ObservationIgnored private var imVordergrund = false

    private static let gemeldetSchluessel = "gemeldeteBesuche"
    private static let wiederherstellung = "de.chipread.station"

    init(kontext: ModelContext) {
        self.kontext = kontext
        super.init()
        zentrale = CBCentralManager(delegate: self, queue: .main,
                                    options: [CBCentralManagerOptionRestoreIdentifierKey: Self.wiederherstellung])
    }

    // MARK: Befehle

    func senden(_ befehl: StationBefehl) {
        guard zustand == .verbunden else {
            meldung = "Nicht verbunden"
            return
        }
        warteschlange.append(befehl.daten)
        naechsterBefehl()
    }

    func uhrStellen() { senden(.zeit(.now)) }

    func aufbauSetzen(_ aufbau: Aufbau) {
        senden(.aufbau(nummer: aufbau.nummer, name: aufbau.kurzname))
        aufbau.zuletztAktiv = .now
    }

    /// Holt alle Besuche, die die App noch nicht hat (alles = true: den ganzen Verlauf).
    /// Ab Firmware 1.1 danach auch die Sensorbesuche, die Station schickt beide nacheinander.
    func verlaufAbholen(alles: Bool = false) {
        guard zustand == .verbunden else {
            meldung = "Nicht verbunden"
            return
        }
        verlaufNeu = 0
        verlaufLaeuft = true
        senden(.verlaufAb(alles ? 0 : hoechsteID() + 1))
        if status?.kenntSensor == true { sensorVerlaufAbholen(alles: alles) }
    }

    /// Schwelle des Entfernungssensors; die Station antwortet sofort mit einem neuen Live-Wert
    func tofSchwelleSetzen(_ mm: Int) { senden(.tofSchwelle(mm)) }

    func meldungGelesen() { meldung = nil }

    /// Vom Lebenszyklus der App: Im Vordergrund Live-Werte an, im Hintergrund aus
    func vordergrund(_ aktiv: Bool) {
        guard aktiv != imVordergrund else { return }
        imVordergrund = aktiv
        if zustand == .verbunden && abgeglichen { senden(.live(aktiv)) }
    }

    private func sensorVerlaufAbholen(alles: Bool) {
        sensorVerlaufNeu = 0
        sensorVerlaufLaeuft = true
        sensorVerlaufAlles = alles
        senden(.tofVerlaufAb(alles ? 0 : hoechsteSensorID() + 1))
    }

    private func naechsterBefehl() {
        guard !schreibtGerade, let station, let befehlMerkmal, !warteschlange.isEmpty else { return }
        schreibtGerade = true
        station.writeValue(warteschlange.removeFirst(), for: befehlMerkmal, type: .withResponse)
    }

    // MARK: Ablauf

    /// Sucht die Station. Ist sie schon bekannt, wartet außerdem ein Verbindungsauftrag auf sie:
    /// Er läuft nicht ab und klappt auch im Hintergrund, sobald sie in Reichweite ist.
    private func suchen() {
        guard zentrale.state == .poweredOn else { return }
        zustand = .suche
        if let station, station.state != .connected {
            zentrale.connect(station)
        }
        zentrale.scanForPeripherals(withServices: [StationUUID.dienst])
    }

    /// Station vergessen (anderes Board, Fehler beim Verbinden)
    private func zuruecksetzen() {
        if let station { zentrale.cancelPeripheralConnection(station) }
        station = nil
        verbindungZuruecksetzen()
    }

    /// Alles, was zu einer Verbindung gehört; die Station selbst bleibt bekannt
    private func verbindungZuruecksetzen() {
        befehlMerkmal = nil
        warteschlange.removeAll()
        schreibtGerade = false
        abgeglichen = false
        verlaufLaeuft = false
        sensorVerlaufLaeuft = false
        offeneBesuche.removeAll()
        tof = nil
        tofKurve.leeren()
        wlan = nil
    }

    private func hoechsteID() -> Int {
        var abfrage = FetchDescriptor<Besuch>(sortBy: [SortDescriptor(\.stationsID, order: .reverse)])
        abfrage.fetchLimit = 1
        return (try? kontext.fetch(abfrage).first?.stationsID) ?? 0
    }

    private func hoechsteSensorID() -> Int {
        var abfrage = FetchDescriptor<Sensorbesuch>(sortBy: [SortDescriptor(\.stationsID, order: .reverse)])
        abfrage.fetchLimit = 1
        return (try? kontext.fetch(abfrage).first?.stationsID) ?? 0
    }

    /// Beim ersten Status nach dem Verbinden: Uhr stellen und fehlende Besuche holen
    private func abgleichen(_ status: StationStatus) {
        guard !abgeglichen else { return }
        abgeglichen = true
        uhrStellen()
        // Kennt die Station kleinere IDs als die App (neu geflasht, anderes Board), alles holen
        verlaufAbholen(alles: status.next <= hoechsteID())
        // Jede Verbindung beginnt mit Live-Werten; im Hintergrund braucht die App sie nicht
        if !imVordergrund { senden(.live(false)) }
    }

    private func verarbeiten(_ daten: Data) {
        switch Nachricht.lesen(daten) {
        case .status(let s):
            status = s
            abgleichen(s)
        case .lesung(let l):
            letzteLesung = l
            letzteLesungAm = .now
            if let i = offeneBesuche.firstIndex(where: { $0.id == l.id }) {
                offeneBesuche[i].lesungen = l.n
                offeneBesuche[i].letzteLesung = .now
            } else {
                offeneBesuche.append(OffenerBesuch(id: l.id, nummer: l.nr, lesungen: l.n, letzteLesung: .now))
            }
            ankunftMelden(l)
        case .besuch(let b):
            offeneBesuche.removeAll { $0.id == b.id }
            speichern(b)
        case .ende:
            verlaufLaeuft = false
            try? kontext.save()
            if !sensorVerlaufLaeuft { verlaufGeladen() }
        case .tof(let t):
            tof = t
            tofKurve.anhaengen(t, am: .now)
        case .sensorbesuch(let b):
            speichern(b)
        case .sensorEnde(let next):
            sensorVerlaufLaeuft = false
            try? kontext.save()
            if !sensorVerlaufAlles && next <= hoechsteSensorID() {
                // Die Station kennt nur kleinere IDs als die App (neu geflasht, anderes Board): alles holen
                sensorVerlaufAbholen(alles: true)
            } else if !verlaufLaeuft {
                verlaufGeladen()
            }
        case .wlan(let w):
            wlan = w
        case .unbekannt(let text):
            print("Station, unbekannte Nachricht: \(text)")
        }
    }

    /// Eine Meldung, wenn Chip- und Sensorbesuche da sind. Besuche, die die App so erst erfährt,
    /// meldet der Ereignismelder zusammen.
    private func verlaufGeladen() {
        var teile: [String] = []
        if verlaufNeu > 0 { teile.append("\(verlaufNeu) Besuche") }
        if sensorVerlaufNeu > 0 { teile.append("\(sensorVerlaufNeu) Sensorbesuche") }
        if imVordergrund {
            meldung = teile.isEmpty ? "Verlauf aktuell" : teile.joined(separator: " und ") + " geladen"
        }
        guard !nachgeholt.isEmpty else { return }
        if let m = melder.zusammenfassung(nachgeholt, katzen: alleKatzeninfos(), einstellungen: .laden(), jetzt: .now) {
            Mitteilungen.zeigen(m)
        }
        nachgeholt.removeAll()
        gemeldeteSichern()
    }

    // MARK: Ereignismelder

    /// Beginnt mit dieser Lesung ein Besuch, der noch nicht gemeldet ist: Mitteilung
    private func ankunftMelden(_ l: LesungNachricht) {
        guard !melder.kennt(boot: l.boot, besuch: l.id) else { return }
        let zeit = l.zeit > 0 ? Date(timeIntervalSince1970: TimeInterval(l.zeit)) : .now
        let m = melder.ankunft(nummer: l.nr, boot: l.boot, besuch: l.id, zeit: zeit, katze: katzeninfo(l.nr),
                               letzterBesuch: letzterBesuch(l.nr, ausser: l.id), einstellungen: .laden())
        gemeldeteSichern()
        if let m { Mitteilungen.zeigen(m) }
    }

    private func katzeninfo(_ nummer: String) -> Ereignismelder.Katzeninfo? {
        let abfrage = FetchDescriptor<Katze>(predicate: #Predicate { $0.chipnummer == nummer })
        guard let k = try? kontext.fetch(abfrage).first else { return nil }
        return Ereignismelder.Katzeninfo(name: k.name, melden: k.melden)
    }

    private func alleKatzeninfos() -> [String: Ereignismelder.Katzeninfo] {
        let katzen = (try? kontext.fetch(FetchDescriptor<Katze>())) ?? []
        var info: [String: Ereignismelder.Katzeninfo] = [:]
        for k in katzen { info[k.chipnummer] = Ereignismelder.Katzeninfo(name: k.name, melden: k.melden) }
        return info
    }

    /// Ende des letzten gespeicherten Besuchs dieser Chipnummer (ohne den laufenden)
    private func letzterBesuch(_ nummer: String, ausser id: Int) -> Date? {
        let abfrage = FetchDescriptor<Besuch>(predicate: #Predicate { $0.nummer == nummer && $0.stationsID != id })
        let besuche = (try? kontext.fetch(abfrage)) ?? []
        return besuche.map { $0.bis ?? $0.zeitpunkt }.max()
    }

    private func gemeldeteSichern() {
        UserDefaults.standard.set(melder.gemeldet, forKey: Self.gemeldetSchluessel)
    }

    private func speichern(_ n: BesuchNachricht) {
        let id = n.id
        let abfrage = FetchDescriptor<Besuch>(predicate: #Predicate { $0.stationsID == id })
        if let vorhanden = try? kontext.fetch(abfrage).first {
            vorhanden.aktualisieren(n)
        } else {
            kontext.insert(Besuch(n))
            verlaufNeu += 1
            if verlaufLaeuft {
                nachgeholt.append(Ereignismelder.Nachgeholt(nummer: n.nr, boot: n.boot, besuch: n.id, beginn: n.vonDatum))
            }
        }
        if !verlaufLaeuft { try? kontext.save() }
    }

    private func speichern(_ n: SensorbesuchNachricht) {
        let id = n.id
        let abfrage = FetchDescriptor<Sensorbesuch>(predicate: #Predicate { $0.stationsID == id })
        if let vorhanden = try? kontext.fetch(abfrage).first {
            vorhanden.aktualisieren(n)
        } else {
            kontext.insert(Sensorbesuch(n))
            sensorVerlaufNeu += 1
        }
        if !sensorVerlaufLaeuft { try? kontext.save() }
    }
}

// MARK: - CBCentralManagerDelegate

extension StationVerbindung: CBCentralManagerDelegate {
    nonisolated func centralManagerDidUpdateState(_ central: CBCentralManager) {
        MainActor.assumeIsolated {
            switch central.state {
            case .poweredOn:
                if let station, station.state == .connected {
                    // von iOS wiederhergestellt und noch verbunden: Merkmale neu abonnieren
                    zustand = .verbinde
                    station.discoverServices([StationUUID.dienst])
                } else {
                    suchen()
                }
            case .unauthorized: zustand = .keineBerechtigung
            default:
                verbindungZuruecksetzen()
                zustand = .bluetoothAus
            }
        }
    }

    /// iOS hat die App im Hintergrund neu gestartet: die Station von vorher übernehmen
    nonisolated func centralManager(_ central: CBCentralManager, willRestoreState dict: [String: Any]) {
        let geraete = dict[CBCentralManagerRestoredStatePeripheralsKey] as? [CBPeripheral] ?? []
        MainActor.assumeIsolated {
            guard let p = geraete.first else { return }
            station = p
            p.delegate = self
        }
    }

    nonisolated func centralManager(_ central: CBCentralManager, didDiscover peripheral: CBPeripheral,
                                    advertisementData: [String: Any], rssi RSSI: NSNumber) {
        MainActor.assumeIsolated {
            if let station {
                // Der Verbindungsauftrag für die bekannte Station läuft schon. Eine andere Station
                // nur übernehmen, solange die bekannte nicht verbunden ist (anderes Board).
                guard station != peripheral, station.state != .connected else { return }
                central.cancelPeripheralConnection(station)
            }
            station = peripheral
            peripheral.delegate = self
            zustand = .verbinde
            central.connect(peripheral)
        }
    }

    nonisolated func centralManager(_ central: CBCentralManager, didConnect peripheral: CBPeripheral) {
        MainActor.assumeIsolated {
            central.stopScan()
            peripheral.delegate = self
            zustand = .verbinde
            peripheral.discoverServices([StationUUID.dienst])
        }
    }

    nonisolated func centralManager(_ central: CBCentralManager, didFailToConnect peripheral: CBPeripheral,
                                    error: Error?) {
        MainActor.assumeIsolated {
            zuruecksetzen()
            suchen()
        }
    }

    nonisolated func centralManager(_ central: CBCentralManager, didDisconnectPeripheral peripheral: CBPeripheral,
                                    error: Error?) {
        MainActor.assumeIsolated {
            // eine abgelöste Station (anderes Board) betrifft die laufende Verbindung nicht
            guard peripheral == station else { return }
            try? kontext.save()
            verbindungZuruecksetzen()
            suchen()   // wartet auf die Station, auch im Hintergrund
        }
    }
}

// MARK: - CBPeripheralDelegate

extension StationVerbindung: CBPeripheralDelegate {
    nonisolated func peripheral(_ peripheral: CBPeripheral, didDiscoverServices error: Error?) {
        MainActor.assumeIsolated {
            guard let dienst = peripheral.services?.first(where: { $0.uuid == StationUUID.dienst }) else {
                meldung = "Station ohne ChipRead-Dienst"
                zentrale.cancelPeripheralConnection(peripheral)
                return
            }
            peripheral.discoverCharacteristics([StationUUID.status, StationUUID.daten, StationUUID.befehl], for: dienst)
        }
    }

    nonisolated func peripheral(_ peripheral: CBPeripheral, didDiscoverCharacteristicsFor service: CBService,
                                error: Error?) {
        MainActor.assumeIsolated {
            for merkmal in service.characteristics ?? [] {
                switch merkmal.uuid {
                case StationUUID.befehl: befehlMerkmal = merkmal
                case StationUUID.daten: peripheral.setNotifyValue(true, for: merkmal)
                case StationUUID.status:
                    peripheral.setNotifyValue(true, for: merkmal)
                    peripheral.readValue(for: merkmal)
                default: break
                }
            }
            zustand = .verbunden
        }
    }

    nonisolated func peripheral(_ peripheral: CBPeripheral, didUpdateValueFor characteristic: CBCharacteristic,
                                error: Error?) {
        MainActor.assumeIsolated {
            guard error == nil, let daten = characteristic.value, !daten.isEmpty else { return }
            verarbeiten(daten)
        }
    }

    nonisolated func peripheral(_ peripheral: CBPeripheral, didWriteValueFor characteristic: CBCharacteristic,
                                error: Error?) {
        MainActor.assumeIsolated {
            schreibtGerade = false
            if let error { meldung = "Befehl nicht angekommen: \(error.localizedDescription)" }
            naechsterBefehl()
        }
    }
}
