// Live-Werte des Entfernungssensors der letzten 60 s, für das Diagramm im Tab Live.
// Reine Logik ohne SwiftUI, damit sie sich ohne Xcode testen lässt.

import Foundation

struct TofPunkt: Identifiable, Equatable {
    let id: Int
    let zeit: Date
    /// Abstand in mm, nil = nichts im Sichtfeld (oder kein Sensor)
    let mm: Int?
    /// Katze am Napf laut Station (entprellt)
    let nah: Bool
    /// Zusammenhängender Abschnitt: Nach einer Lücke beginnt ein neuer, damit die Linie dort abreißt
    let abschnitt: Int
}

struct TofKurve {
    /// So weit reicht das Diagramm zurück, in Sekunden
    static let dauer: TimeInterval = 60

    private(set) var punkte: [TofPunkt] = []
    private var naechsteID = 0
    private var abschnitt = 0
    private var luecke = false

    mutating func anhaengen(_ t: TofNachricht, am zeit: Date) {
        let mm = t.sensorDa ? t.abstand : nil
        if mm == nil {
            luecke = true
        } else if luecke {
            abschnitt += 1
            luecke = false
        }
        punkte.append(TofPunkt(id: naechsteID, zeit: zeit, mm: mm, nah: t.istNah, abschnitt: abschnitt))
        naechsteID += 1
        let grenze = zeit.addingTimeInterval(-Self.dauer)
        punkte.removeAll { $0.zeit < grenze }
    }

    mutating func leeren() { self = TofKurve() }

    /// Punkte mit Messwert
    var messwerte: [TofPunkt] { punkte.filter { $0.mm != nil } }

    /// Messwerte allein zwischen zwei Lücken: Eine Linie zeigt sie nicht, das Diagramm setzt dort einen Punkt
    var einzelne: [TofPunkt] {
        Dictionary(grouping: messwerte, by: \.abschnitt).values
            .filter { $0.count == 1 }
            .flatMap { $0 }
            .sorted { $0.id < $1.id }
    }

    /// x-Wert im Diagramm: Sekunden vor dem neuesten Punkt (0 = neuester, negativ = älter)
    func sekunden(_ p: TofPunkt) -> Double {
        guard let neuester = punkte.last?.zeit else { return 0 }
        return p.zeit.timeIntervalSince(neuester)
    }

    /// Punkt, der der Stelle im Diagramm (Sekunden wie bei `sekunden`) am nächsten liegt
    func naechster(bei x: Double) -> TofPunkt? {
        punkte.min { abs(sekunden($0) - x) < abs(sekunden($1) - x) }
    }

    /// Obere Grenze der y-Achse: mindestens die doppelte Schwelle und 300 mm, auf 100 mm aufgerundet
    static func obergrenze(schwelle: Int, werte: [Int]) -> Int {
        let hoechster = max(2 * schwelle, werte.max() ?? 0, 300)
        return (hoechster + 99) / 100 * 100
    }
}
