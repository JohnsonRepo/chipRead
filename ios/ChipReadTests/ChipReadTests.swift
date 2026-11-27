// Tests ohne Station: Nachrichten (gleiche Beispiele wie firmware/teststation/test),
// Befehle, Chipnummer und CSV. In Xcode mit ⌘U.

import Foundation
import Testing
@testable import ChipRead

struct NachrichtenTests {
    @Test func status() {
        let json = #"{"t":"status","fw":"1.0","up":812,"uhr":1,"boot":3,"a":2,"name":"Keil +45","bes":57,"next":61,"les":930,"err":0,"offen":1}"#
        guard case .status(let s) = Nachricht.lesen(Data(json.utf8)) else {
            Issue.record("kein Status")
            return
        }
        #expect(s.uhrGestellt)
        #expect(s.a == 2 && s.name == "Keil +45" && s.next == 61 && s.offen == 1)
    }

    @Test func lesung() {
        let json = #"{"t":"lesung","nr":"276098100123456","zeit":1763650012,"s":812,"boot":3,"a":2,"id":57,"n":5}"#
        #expect(Nachricht.lesen(Data(json.utf8)) == .lesung(LesungNachricht(
            nr: "276098100123456", zeit: 1763650012, s: 812, boot: 3, a: 2, id: 57, n: 5)))
    }

    @Test func besuchMitUndOhneUhr() {
        let mit = #"{"t":"besuch","id":57,"nr":"276098100123456","von":1763650100,"bis":1763650142,"vs":100,"bs":142,"boot":3,"n":14,"a":2,"offen":0}"#
        guard case .besuch(let b) = Nachricht.lesen(Data(mit.utf8)) else {
            Issue.record("kein Besuch")
            return
        }
        #expect(b.vonDatum == Date(timeIntervalSince1970: 1763650100))
        #expect(b.n == 14 && b.bs - b.vs == 42)

        let ohne = #"{"t":"besuch","id":3,"nr":"999000000123456","von":0,"bis":0,"vs":5,"bs":5,"boot":1,"n":1,"a":0,"offen":0}"#
        guard case .besuch(let c) = Nachricht.lesen(Data(ohne.utf8)) else {
            Issue.record("kein Besuch")
            return
        }
        #expect(c.vonDatum == nil && c.bisDatum == nil)
    }

    @Test func ende() {
        #expect(Nachricht.lesen(Data(#"{"t":"ende","next":61}"#.utf8)) == .ende(next: 61))
    }

    @Test func unbekanntUndKaputt() {
        if case .unbekannt = Nachricht.lesen(Data("{}".utf8)) {} else { Issue.record("{} erkannt") }
        if case .unbekannt = Nachricht.lesen(Data(#"{"t":"besuch","id":1}"#.utf8)) {} else { Issue.record("halber Besuch erkannt") }
        if case .unbekannt = Nachricht.lesen(Data("kein json".utf8)) {} else { Issue.record("Text erkannt") }
        if case .unbekannt = Nachricht.lesen(Data(#"{"t":"tof","mm":5}"#.utf8)) {} else { Issue.record("halber tof erkannt") }
    }

    @Test func kenntSensor() {
        func status(_ fw: String) -> StationStatus {
            StationStatus(fw: fw, up: 0, uhr: 0, boot: 1, a: 0, name: "", bes: 0, next: 1, les: 0, err: 0, offen: 0)
        }
        #expect(!status("1.0").kenntSensor)
        #expect(status("1.1").kenntSensor)
        #expect(status("1.10").kenntSensor)
        #expect(status("2.0").kenntSensor)
        #expect(!status("").kenntSensor)
    }
}

/// Entfernungssensor VL53L0X, Beispiele aus firmware/teststation/test/test_protokoll
struct SensorNachrichtenTests {
    @Test func tofLive() {
        let json = #"{"t":"tof","mm":87,"nah":1,"ok":1,"id":12,"tb":40,"sw":200}"#
        let t = TofNachricht(mm: 87, nah: 1, ok: 1, id: 12, tb: 40, sw: 200)
        #expect(Nachricht.lesen(Data(json.utf8)) == .tof(t))
        #expect(t.abstand == 87 && t.istNah && t.sensorDa && t.laufenderBesuch == 12)

        let leer = #"{"t":"tof","mm":-1,"nah":0,"ok":0,"id":0,"tb":0,"sw":200}"#
        guard case .tof(let l) = Nachricht.lesen(Data(leer.utf8)) else {
            Issue.record("kein tof")
            return
        }
        #expect(l.abstand == nil && !l.istNah && !l.sensorDa && l.laufenderBesuch == nil)
    }

    @Test func sensorbesuchMitLesung() {
        let json = #"{"t":"tbes","id":12,"von":1763650100,"bis":1763650160,"vs":100,"bs":160,"boot":3,"a":2,"ns":41,"mm":35,"n":7,"nr":"276098100123456","mehr":0}"#
        guard case .sensorbesuch(let b) = Nachricht.lesen(Data(json.utf8)) else {
            Issue.record("kein Sensorbesuch")
            return
        }
        #expect(b.id == 12 && b.a == 2 && b.ns == 41 && b.n == 7 && b.mehr == 0)
        #expect(b.vonDatum == Date(timeIntervalSince1970: 1763650100))
        #expect(b.minAbstand == 35 && !b.ohneLesung)
    }

    @Test func sensorbesuchOhneLesungUndUhr() {
        let json = #"{"t":"tbes","id":13,"von":0,"bis":0,"vs":0,"bs":0,"boot":0,"a":0,"ns":0,"mm":-1,"n":0,"nr":"","mehr":0}"#
        guard case .sensorbesuch(let b) = Nachricht.lesen(Data(json.utf8)) else {
            Issue.record("kein Sensorbesuch")
            return
        }
        #expect(b.ohneLesung && b.minAbstand == nil)
        #expect(b.vonDatum == nil && b.bisDatum == nil)
    }

    @Test func wlan() {
        // gleiche Beispiele wie firmware/teststation/test/test_protokoll (test_wlan)
        let bereit = Nachricht.lesen(Data(#"{"t":"wlan","w":2,"ip":"192.168.178.23"}"#.utf8))
        #expect(bereit == .wlan(WlanNachricht(w: 2, ip: "192.168.178.23")))
        if case .wlan(let w) = bereit { #expect(w.zustand == .bereit) }
        let ohneDaten = Nachricht.lesen(Data(#"{"t":"wlan","w":3}"#.utf8))
        #expect(ohneDaten == .wlan(WlanNachricht(w: 3, ip: nil)))
        if case .wlan(let w) = ohneDaten { #expect(w.zustand == .keineDaten) }
        // unbekannter Zustand einer neueren Firmware: wie aus
        #expect(WlanNachricht(w: 9, ip: nil).zustand == .aus)
    }

    @Test func sensorEnde() {
        #expect(Nachricht.lesen(Data(#"{"t":"tende","next":14}"#.utf8)) == .sensorEnde(next: 14))
        // "ende" und "tende" nicht verwechseln
        #expect(Nachricht.lesen(Data(#"{"t":"ende","next":14}"#.utf8)) == .ende(next: 14))
    }
}

struct TofKurveTests {
    private func tof(_ mm: Int, nah: Bool = false, ok: Bool = true) -> TofNachricht {
        TofNachricht(mm: mm, nah: nah ? 1 : 0, ok: ok ? 1 : 0, id: 0, tb: 0, sw: 200)
    }

    @Test func lueckeTrenntAbschnitte() {
        var k = TofKurve()
        let t0 = Date(timeIntervalSince1970: 1000)
        for (i, mm) in [300, 250, -1, -1, 180, 150, -1, 400].enumerated() {
            k.anhaengen(tof(mm), am: t0.addingTimeInterval(Double(i) * 0.5))
        }
        #expect(k.punkte.count == 8)
        #expect(k.messwerte.map(\.mm) == [300, 250, 180, 150, 400])
        #expect(k.messwerte.map(\.abschnitt) == [0, 0, 1, 1, 2])
        #expect(k.einzelne.map(\.mm) == [400])
        #expect(k.sekunden(k.punkte[0]) == -3.5)
        #expect(k.naechster(bei: -1.2)?.mm == 150)
    }

    @Test func ohneSensorKeineWerte() {
        var k = TofKurve()
        k.anhaengen(tof(87, ok: false), am: .now)
        #expect(k.punkte.count == 1 && k.messwerte.isEmpty)
    }

    @Test func nurDieLetzten60Sekunden() {
        var k = TofKurve()
        let t0 = Date(timeIntervalSince1970: 1000)
        for i in 0...200 { k.anhaengen(tof(100), am: t0.addingTimeInterval(Double(i) * 0.5)) }
        #expect(k.punkte.count == 121)
        #expect(k.sekunden(k.punkte[0]) == -60)
        k.leeren()
        #expect(k.punkte.isEmpty)
    }

    @Test func obergrenze() {
        #expect(TofKurve.obergrenze(schwelle: 200, werte: []) == 400)
        #expect(TofKurve.obergrenze(schwelle: 100, werte: [50]) == 300)
        #expect(TofKurve.obergrenze(schwelle: 200, werte: [1234]) == 1300)
    }
}

struct BefehlTests {
    @Test func json() {
        #expect(StationBefehl.zeit(Date(timeIntervalSince1970: 1763650000)).json == #"{"zeit":1763650000}"#)
        #expect(StationBefehl.aufbau(nummer: 2, name: "Keil +45").json == #"{"aufbau":2,"name":"Keil +45"}"#)
        #expect(StationBefehl.verlaufAb(120).json == #"{"verlauf_ab":120}"#)
        #expect(StationBefehl.loeschen.json == #"{"loeschen":true}"#)
        #expect(StationBefehl.tofSchwelle(180).json == #"{"tof_schwelle":180}"#)
        #expect(StationBefehl.tofVerlaufAb(7).json == #"{"tof_verlauf_ab":7}"#)
        #expect(StationBefehl.tofVerlaufAb(-3).json == #"{"tof_verlauf_ab":0}"#)
    }

    @Test func live() {
        #expect(StationBefehl.live(true).json == #"{"live":1}"#)
        #expect(StationBefehl.live(false).json == #"{"live":0}"#)
    }

    @Test func update() {
        #expect(StationBefehl.update.json == #"{"update":true}"#)
    }

    @Test func tofSchwelleBegrenzt() {
        // Die Station nimmt nur 20–2000 mm an, sonst ignoriert sie den Befehl
        #expect(StationBefehl.tofSchwelle(5).json == #"{"tof_schwelle":20}"#)
        #expect(StationBefehl.tofSchwelle(5000).json == #"{"tof_schwelle":2000}"#)
    }

    @Test func displayName() {
        #expect(StationBefehl.displayName("Keil +45° Größe") == "Keil +45 Groesse")
        #expect(StationBefehl.displayName(#"a"b\c"#) == "abc")
        #expect(StationBefehl.displayName("Keil −30, Napf Kunststoff").count == 16)
    }
}

struct ChipnummerTests {
    @Test func eingabeVonHand() {
        #expect(Chipnummer.bereinigt("276 098 100-123 456") == "276098100123456")
        #expect(Chipnummer.bereinigt("٢٧٦") == "")
        #expect(Chipnummer.gueltig("276098100123456"))
        #expect(!Chipnummer.gueltig("27609810012345"))
        #expect(!Chipnummer.gueltig("27609810012345x"))
    }

    @Test func format() {
        #expect(Chipnummer.formatiert("276098100123456") == "276 098100123456")
        #expect(Chipnummer.formatiert("123") == "123")
    }

    @Test func land() {
        #expect(Chipnummer.land("276098100123456") == "Deutschland")
        #expect(Chipnummer.land("040098100123456") == "Österreich")
        #expect(Chipnummer.land("999000000123456") == "Testchip")
        #expect(Chipnummer.land("941000012345678") == "Herstellercode 941")
    }
}

struct CSVTests {
    @Test func zeilen() {
        let z = BesuchZeile(stationsID: 57, nummer: "276098100123456", katze: "Mia; die Kleine",
                            von: Date(timeIntervalSince1970: 1763650100), bis: nil, dauer: 42, lesungen: 14,
                            aufbauNummer: 2, aufbauName: "Keil +45", boot: 3, vs: 100, bs: 142)
        let text = CSVExport.text([z], zeitzone: TimeZone(identifier: "UTC")!)
        let zeilen = text.split(separator: "\n").map(String.init)
        #expect(zeilen[0] == CSVExport.kopf)
        #expect(zeilen[1] == #"57;276098100123456;"Mia; die Kleine";2025-11-20 14:48:20;;42;14;2;Keil +45;3;100;142"#)
    }

    @Test func sensorZeilen() {
        let mit = SensorbesuchZeile(stationsID: 12, von: Date(timeIntervalSince1970: 1763650100), bis: nil, dauer: 60,
                                    imSichtfeld: 41, minAbstand: 35, lesungen: 7, nummer: "276098100123456",
                                    katze: "Mia", mehrereNummern: false, aufbauNummer: 2, aufbauName: "flach",
                                    boot: 3, vs: 100, bs: 160)
        var ohne = mit
        ohne.stationsID = 13
        ohne.von = nil
        ohne.minAbstand = nil
        ohne.lesungen = 0
        ohne.nummer = ""
        ohne.katze = ""
        let zeilen = CSVExport.sensorText([mit, ohne], zeitzone: TimeZone(identifier: "UTC")!)
            .split(separator: "\n", omittingEmptySubsequences: false).map(String.init)
        #expect(zeilen[0] == CSVExport.sensorKopf)
        #expect(zeilen[1] == "12;2025-11-20 14:48:20;;60;41;35;0;7;276098100123456;Mia;0;2;flach;3;100;160")
        #expect(zeilen[2] == "13;;;60;41;;1;0;;;0;2;flach;3;100;160")
        #expect(zeilen[3] == "")
        #expect(zeilen.count == 4)
    }

    @Test func median() {
        #expect(ChipRead.median([]) == 0)
        #expect(ChipRead.median([3, 1, 2]) == 2)
        #expect(ChipRead.median([1, 2, 3, 10]) == 2)
    }
}

struct EreignismelderTests {
    let utc = TimeZone(identifier: "UTC")!
    let minka = Ereignismelder.Katzeninfo(name: "Minka", melden: true)
    let nummer = "276098100123456"
    /// 24.11.2025, 16:00 UTC
    let t0 = Date(timeIntervalSince1970: 1_764_000_000)

    @Test func wiederDa() {
        var m = Ereignismelder()
        let vorher = t0.addingTimeInterval(-(3 * 3600 + 12 * 60))
        let meldung = m.ankunft(nummer: nummer, boot: 3, besuch: 57, zeit: t0, katze: minka, letzterBesuch: vorher,
                                einstellungen: MeldeEinstellungen(), zeitzone: utc)
        #expect(meldung == Meldung(kennung: "ankunft-3-57", titel: "Minka ist am Napf",
                                   text: "Wieder da nach 3 h 12 min · 16:00 Uhr", gruppe: nummer))
    }

    @Test func ersterBesuch() {
        var m = Ereignismelder()
        let meldung = m.ankunft(nummer: nummer, boot: 1, besuch: 1, zeit: t0, katze: minka, letzterBesuch: nil,
                                einstellungen: MeldeEinstellungen(), zeitzone: utc)
        #expect(meldung?.text == "Erster Besuch · 16:00 Uhr")
    }

    @Test func jederBesuchNurEinmal() {
        var m = Ereignismelder()
        let e = MeldeEinstellungen()
        #expect(m.ankunft(nummer: nummer, boot: 3, besuch: 57, zeit: t0, katze: minka, letzterBesuch: nil, einstellungen: e) != nil)
        // dieselbe Lesung nach einem Verbindungsabbruch
        #expect(m.ankunft(nummer: nummer, boot: 3, besuch: 57, zeit: t0, katze: minka, letzterBesuch: nil, einstellungen: e) == nil)
        // gleiche ID nach einem Neustart der Station ist ein anderer Besuch
        #expect(m.ankunft(nummer: nummer, boot: 4, besuch: 57, zeit: t0, katze: minka, letzterBesuch: nil, einstellungen: e) != nil)
        // auch nach dem Neustart der App, mit den gespeicherten Schlüsseln
        var neu = Ereignismelder(gemeldet: m.gemeldet)
        #expect(neu.ankunft(nummer: nummer, boot: 4, besuch: 57, zeit: t0, katze: minka, letzterBesuch: nil, einstellungen: e) == nil)
    }

    @Test func unbekannterChip() {
        var m = Ereignismelder()
        let meldung = m.ankunft(nummer: nummer, boot: 3, besuch: 58, zeit: t0, katze: nil, letzterBesuch: nil,
                                einstellungen: MeldeEinstellungen(), zeitzone: utc)
        #expect(meldung?.titel == "Unbekannter Chip am Napf")
        #expect(meldung?.text.hasPrefix("276 098100123456 (Deutschland) · 16:00 Uhr") == true)
        var ohne = MeldeEinstellungen()
        ohne.unbekannte = false
        #expect(m.ankunft(nummer: nummer, boot: 3, besuch: 59, zeit: t0, katze: nil, letzterBesuch: nil, einstellungen: ohne) == nil)
    }

    @Test func abgeschaltet() {
        var m = Ereignismelder()
        var aus = MeldeEinstellungen()
        aus.an = false
        #expect(m.ankunft(nummer: nummer, boot: 1, besuch: 1, zeit: t0, katze: minka, letzterBesuch: nil, einstellungen: aus) == nil)
        let stumm = Ereignismelder.Katzeninfo(name: "Tiger", melden: false)
        #expect(m.ankunft(nummer: nummer, boot: 1, besuch: 2, zeit: t0, katze: stumm, letzterBesuch: nil,
                          einstellungen: MeldeEinstellungen()) == nil)
        // Selbsttest der Station
        #expect(m.ankunft(nummer: "999000000123456", boot: 1, besuch: 3, zeit: t0, katze: nil, letzterBesuch: nil,
                          einstellungen: MeldeEinstellungen()) == nil)
    }

    @Test func pause() {
        var m = Ereignismelder()
        var e = MeldeEinstellungen()
        e.pauseMinuten = 10
        #expect(m.ankunft(nummer: nummer, boot: 1, besuch: 1, zeit: t0, katze: minka,
                          letzterBesuch: t0.addingTimeInterval(-5 * 60), einstellungen: e) == nil)
        #expect(m.ankunft(nummer: nummer, boot: 1, besuch: 2, zeit: t0, katze: minka,
                          letzterBesuch: t0.addingTimeInterval(-15 * 60), einstellungen: e) != nil)
        // ohne vorigen Besuch gilt keine Pause
        #expect(m.ankunft(nummer: nummer, boot: 1, besuch: 3, zeit: t0, katze: minka, letzterBesuch: nil, einstellungen: e) != nil)
    }

    @Test func merkGrenze() {
        var m = Ereignismelder()
        for id in 1...250 {
            _ = m.ankunft(nummer: nummer, boot: 1, besuch: id, zeit: t0, katze: minka, letzterBesuch: nil,
                          einstellungen: MeldeEinstellungen())
        }
        #expect(m.gemeldet.count == Ereignismelder.merkGrenze)
        #expect(m.gemeldet.first == "1-51" && m.gemeldet.last == "1-250")
    }

    @Test func zusammenfassung() {
        var m = Ereignismelder()
        let tiger = "276098100654321"
        let katzen = [nummer: minka, tiger: Ereignismelder.Katzeninfo(name: "Tiger", melden: true)]
        // Besuch 10 wurde schon live gemeldet
        _ = m.ankunft(nummer: nummer, boot: 2, besuch: 10, zeit: t0, katze: minka, letzterBesuch: nil,
                      einstellungen: MeldeEinstellungen())
        let besuche = [
            Ereignismelder.Nachgeholt(nummer: nummer, boot: 2, besuch: 10, beginn: t0),
            Ereignismelder.Nachgeholt(nummer: nummer, boot: 2, besuch: 11, beginn: t0.addingTimeInterval(600)),
            Ereignismelder.Nachgeholt(nummer: tiger, boot: 2, besuch: 12, beginn: t0.addingTimeInterval(700)),
            Ereignismelder.Nachgeholt(nummer: nummer, boot: 2, besuch: 13, beginn: t0.addingTimeInterval(800)),
            Ereignismelder.Nachgeholt(nummer: "276098100000001", boot: 2, besuch: 14, beginn: t0.addingTimeInterval(900)),
            Ereignismelder.Nachgeholt(nummer: "999000000123456", boot: 2, besuch: 15, beginn: t0.addingTimeInterval(950)),
            // zu alt, ohne Uhr
            Ereignismelder.Nachgeholt(nummer: tiger, boot: 2, besuch: 16, beginn: t0.addingTimeInterval(-2 * 86400)),
            Ereignismelder.Nachgeholt(nummer: tiger, boot: 2, besuch: 17, beginn: nil),
        ]
        let jetzt = t0.addingTimeInterval(3600)
        let meldung = m.zusammenfassung(besuche, katzen: katzen, einstellungen: MeldeEinstellungen(), jetzt: jetzt)
        #expect(meldung?.titel == "4 Besuche, während das iPhone weg war")
        #expect(meldung?.text == "Minka 2×, Tiger 1×, 1 unbekannter Chip")
        // ein zweiter Abgleich meldet nichts mehr
        #expect(m.zusammenfassung(besuche, katzen: katzen, einstellungen: MeldeEinstellungen(), jetzt: jetzt) == nil)
    }

    @Test func kenntGemeldete() {
        var m = Ereignismelder()
        #expect(!m.kennt(boot: 1, besuch: 5))
        _ = m.ankunft(nummer: nummer, boot: 1, besuch: 5, zeit: t0, katze: nil, letzterBesuch: nil,
                      einstellungen: MeldeEinstellungen())
        #expect(m.kennt(boot: 1, besuch: 5))
    }

    @Test func einstellungen() {
        let d = UserDefaults(suiteName: "ChipReadTests")!
        d.removePersistentDomain(forName: "ChipReadTests")
        #expect(MeldeEinstellungen.laden(d) == MeldeEinstellungen())
        d.set(false, forKey: MeldeEinstellungen.schluesselUnbekannte)
        d.set(30, forKey: MeldeEinstellungen.schluesselPause)
        #expect(MeldeEinstellungen.laden(d) == MeldeEinstellungen(an: true, unbekannte: false, pauseMinuten: 30))
        #expect(MeldeEinstellungen.pauseText(0) == "bei jedem Besuch")
        #expect(MeldeEinstellungen.pauseText(30) == "nach 30 min Pause")
        #expect(MeldeEinstellungen.pauseText(180) == "nach 3 h Pause")
    }

    @Test func dauer() {
        #expect(Ereignismelder.dauer(45) == "45 s")
        #expect(Ereignismelder.dauer(600) == "10 min")
        #expect(Ereignismelder.dauer(3600) == "1 h")
        #expect(Ereignismelder.dauer(3 * 3600 + 12 * 60) == "3 h 12 min")
        #expect(Ereignismelder.dauer(86400 + 5) == "1 Tag")
        #expect(Ereignismelder.dauer(3 * 86400) == "3 Tagen")
        #expect(Ereignismelder.dauer(-5) == "0 s")
    }
}
