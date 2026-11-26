// Darstellung der 15-stelligen Chipnummer nach ISO 11784: 3 Ziffern Land
// (oder Herstellercode 900–998, 999 = Testchip), dann 12 Ziffern Kennnummer.

import Foundation

enum Chipnummer {
    static let laender: [Int: String] = [
        276: "Deutschland", 40: "Österreich", 756: "Schweiz", 250: "Frankreich", 528: "Niederlande",
        56: "Belgien", 442: "Luxemburg", 208: "Dänemark", 616: "Polen", 203: "Tschechien",
        380: "Italien", 724: "Spanien", 620: "Portugal", 826: "Vereinigtes Königreich", 372: "Irland",
        752: "Schweden", 578: "Norwegen", 246: "Finnland", 348: "Ungarn", 703: "Slowakei",
        705: "Slowenien", 191: "Kroatien", 642: "Rumänien", 100: "Bulgarien", 300: "Griechenland",
        792: "Türkei", 840: "USA",
    ]

    /// "276098100123456" -> "276 098100123456"
    static func formatiert(_ nummer: String) -> String {
        guard nummer.count == 15 else { return nummer }
        return "\(nummer.prefix(3)) \(nummer.dropFirst(3))"
    }

    static func landcode(_ nummer: String) -> Int? { Int(nummer.prefix(3)) }

    /// Eingabe von Hand: nur die Ziffern ("276 098 100 123 456" -> "276098100123456")
    static func bereinigt(_ eingabe: String) -> String { String(eingabe.filter(\.isASCII).filter(\.isNumber)) }

    /// 15 Ziffern wie in ISO 11784 (FDX-B)
    static func gueltig(_ nummer: String) -> Bool { nummer.count == 15 && nummer.allSatisfy { $0.isASCII && $0.isNumber } }

    static func land(_ nummer: String) -> String {
        guard let code = landcode(nummer) else { return "?" }
        switch code {
        case 999: return "Testchip"
        case 900...998: return "Herstellercode \(code)"
        default: return laender[code] ?? "Land \(code)"
        }
    }
}
