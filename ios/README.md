# ChipRead-App

iPhone-App zur Teststation am Napf ([`docs/11`](../docs/11-teststation-napf.md)). Sie verbindet sich per Bluetooth LE mit der Station ([`firmware/teststation`](../firmware/teststation/README.md)), zeigt Lesungen live, speichert die Besuche, ordnet Chipnummern den Katzen zu und exportiert alles als CSV.

SwiftUI, CoreBluetooth, SwiftData, iOS 17. Das Xcode-Projekt entsteht mit XcodeGen aus `project.yml`.

## Bauen

```bash
brew install xcodegen
```

```bash
cd ios && xcodegen generate && open ChipRead.xcodeproj
```

In Xcode unter *Signing & Capabilities* das eigene Team wählen, eventuell die Bundle-ID in `project.yml` ändern (`de.chipread.ChipRead`), dann auf dem iPhone starten. **Der Simulator hat kein Bluetooth**, die Verbindung zur Station geht nur auf einem echten Gerät. Die Tests (⌘U) laufen auch im Simulator.

`ChipRead.xcodeproj` und `Info.plist` entstehen bei jedem `xcodegen generate` neu und sind nicht eingecheckt. Neue Dateien in `ChipRead/` nimmt XcodeGen von selbst auf.

## Ansichten

| Tab | Inhalt |
|---|---|
| Live | Verbindung, letzte Nummer mit Land und Katzenname, grüner Punkt, solange gelesen wird, Katzen gerade am Napf, Status der Station. Menü: Uhr stellen, Besuche abholen, ganzen Verlauf neu laden, Selbsttest, Verlauf auf der Station löschen |
| Verlauf | Besuche nach Tag, Filter nach Katze und Aufbau, CSV-Export über das Teilen-Menü |
| Katzen | unbekannte Nummern antippen und benennen, Katzen bearbeiten oder löschen |
| Aufbau | Aufbauten anlegen (Vorlagen: Spule 45° in Schlitz 1 oder 2, je mit Kunststoff- und Alunapf), antippen schickt den Aufbau an die Station |
| Auswertung | je Aufbau: Besuche, Katzen, Lesungen und Dauer je Besuch (Median), Besuche mit nur einer Lesung, aufgeteilt nach Katze |

## Ablauf

1. Station einschalten, App öffnen. Die App sucht die Station von selbst (Dienst-UUID) und verbindet sich.
2. Beim ersten Status nach dem Verbinden stellt die App die Uhr der Station und holt alle Besuche, die sie noch nicht hat (ab der höchsten bekannten Besuchs-ID).
3. **Aufbau:** erst umbauen, dann im Tab *Aufbau* umschalten. Jeder Besuch trägt den Aufbau, der beim Lesen aktiv war.
4. Neue Nummern erscheinen unter *Katzen* als unbekannt. Namen vergeben, Nummer mit dem Heimtierausweis vergleichen.
5. Nach der Messung im *Verlauf* als CSV exportieren und die Ergebnisse in [`docs/06`](../docs/06-testplan.md) eintragen.

## Aufbau des Codes

| Datei | Inhalt |
|---|---|
| `Station/Nachrichten.swift` | JSON-Nachrichten und Befehle, Gegenstück zu `firmware/teststation/lib/protokoll` |
| `Station/StationUUIDs.swift` | UUIDs, gleich wie in `firmware/teststation/src/ble.h` |
| `Station/StationVerbindung.swift` | CoreBluetooth: suchen, verbinden, abonnieren, Befehle nacheinander schreiben, Besuche speichern |
| `Modelle/Modelle.swift` | SwiftData: `Katze`, `Besuch`, `Aufbau`, verknüpft über Chipnummer und Aufbau-Nummer |
| `Modelle/Chipnummer.swift` | Format „276 098100123456“, Land bzw. Herstellercode |
| `Modelle/CSVExport.swift` | CSV mit Semikolon, Datei für das Teilen-Menü |
| `Ansichten/` | die fünf Tabs |
| `ChipReadTests/` | Swift Testing: Nachrichten (gleiche Beispiele wie die Firmware-Tests), Befehle, Nummern, CSV |

## Stand

Geschrieben ohne Xcode. Die reine Logik (Nachrichten, Befehle, Nummern, CSV) ist unter Linux mit Swift kompiliert und getestet, die Oberfläche, SwiftData und CoreBluetooth sind **noch nicht übersetzt**. Fehlermeldungen beim ersten Bauen bitte melden.
