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
    }
}

struct BefehlTests {
    @Test func json() {
        #expect(StationBefehl.zeit(Date(timeIntervalSince1970: 1763650000)).json == #"{"zeit":1763650000}"#)
        #expect(StationBefehl.aufbau(nummer: 2, name: "Keil +45").json == #"{"aufbau":2,"name":"Keil +45"}"#)
        #expect(StationBefehl.verlaufAb(120).json == #"{"verlauf_ab":120}"#)
        #expect(StationBefehl.loeschen.json == #"{"loeschen":true}"#)
    }

    @Test func displayName() {
        #expect(StationBefehl.displayName("Keil +45° Größe") == "Keil +45 Groesse")
        #expect(StationBefehl.displayName(#"a"b\c"#) == "abc")
        #expect(StationBefehl.displayName("Keil −30, Napf Kunststoff").count == 16)
    }
}

struct ChipnummerTests {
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

    @Test func median() {
        #expect(ChipRead.median([]) == 0)
        #expect(ChipRead.median([3, 1, 2]) == 2)
        #expect(ChipRead.median([1, 2, 3, 10]) == 2)
    }
}
