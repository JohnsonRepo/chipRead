// Bluetooth-Verbindung zur Teststation (CoreBluetooth).
//
// Ablauf: Suche nach dem Dienst der Station, verbinden, status und daten
// abonnieren. Beim ersten Status nach dem Verbinden stellt die App die Uhr und
// holt alle Besuche ab, die sie noch nicht hat. Danach kommen Lesungen und
// Besuche live. Bei Verbindungsabbruch sucht die App von selbst weiter.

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

    @ObservationIgnored private var zentrale: CBCentralManager!
    @ObservationIgnored private var station: CBPeripheral?
    @ObservationIgnored private var befehlMerkmal: CBCharacteristic?
    @ObservationIgnored private var warteschlange: [Data] = []
    @ObservationIgnored private var schreibtGerade = false
    @ObservationIgnored private var abgeglichen = false
    @ObservationIgnored private let kontext: ModelContext

    init(kontext: ModelContext) {
        self.kontext = kontext
        super.init()
        zentrale = CBCentralManager(delegate: self, queue: .main)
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

    /// Holt alle Besuche, die die App noch nicht hat (alles = true: den ganzen Verlauf)
    func verlaufAbholen(alles: Bool = false) {
        guard zustand == .verbunden else {
            meldung = "Nicht verbunden"
            return
        }
        verlaufNeu = 0
        verlaufLaeuft = true
        senden(.verlaufAb(alles ? 0 : hoechsteID() + 1))
    }

    func meldungGelesen() { meldung = nil }

    private func naechsterBefehl() {
        guard !schreibtGerade, let station, let befehlMerkmal, !warteschlange.isEmpty else { return }
        schreibtGerade = true
        station.writeValue(warteschlange.removeFirst(), for: befehlMerkmal, type: .withResponse)
    }

    // MARK: Ablauf

    private func suchen() {
        guard zentrale.state == .poweredOn else { return }
        zustand = .suche
        zentrale.scanForPeripherals(withServices: [StationUUID.dienst])
    }

    private func zuruecksetzen() {
        station = nil
        befehlMerkmal = nil
        warteschlange.removeAll()
        schreibtGerade = false
        abgeglichen = false
        verlaufLaeuft = false
        offeneBesuche.removeAll()
    }

    private func hoechsteID() -> Int {
        var abfrage = FetchDescriptor<Besuch>(sortBy: [SortDescriptor(\.stationsID, order: .reverse)])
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
        case .besuch(let b):
            offeneBesuche.removeAll { $0.id == b.id }
            speichern(b)
        case .ende:
            verlaufLaeuft = false
            try? kontext.save()
            meldung = verlaufNeu == 0 ? "Verlauf aktuell" : "\(verlaufNeu) Besuche geladen"
        case .unbekannt(let text):
            print("Station, unbekannte Nachricht: \(text)")
        }
    }

    private func speichern(_ n: BesuchNachricht) {
        let id = n.id
        let abfrage = FetchDescriptor<Besuch>(predicate: #Predicate { $0.stationsID == id })
        if let vorhanden = try? kontext.fetch(abfrage).first {
            vorhanden.aktualisieren(n)
        } else {
            kontext.insert(Besuch(n))
            verlaufNeu += 1
        }
        if !verlaufLaeuft { try? kontext.save() }
    }
}

// MARK: - CBCentralManagerDelegate

extension StationVerbindung: CBCentralManagerDelegate {
    nonisolated func centralManagerDidUpdateState(_ central: CBCentralManager) {
        MainActor.assumeIsolated {
            switch central.state {
            case .poweredOn: suchen()
            case .unauthorized: zustand = .keineBerechtigung
            default:
                zuruecksetzen()
                zustand = .bluetoothAus
            }
        }
    }

    nonisolated func centralManager(_ central: CBCentralManager, didDiscover peripheral: CBPeripheral,
                                    advertisementData: [String: Any], rssi RSSI: NSNumber) {
        MainActor.assumeIsolated {
            guard station == nil else { return }
            central.stopScan()
            station = peripheral
            peripheral.delegate = self
            zustand = .verbinde
            central.connect(peripheral)
        }
    }

    nonisolated func centralManager(_ central: CBCentralManager, didConnect peripheral: CBPeripheral) {
        MainActor.assumeIsolated {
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
            try? kontext.save()
            zuruecksetzen()
            suchen()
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
