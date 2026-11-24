# ChipRead-App

iPhone-App zur Teststation am Napf ([`docs/11`](../docs/11-teststation-napf.md)) und zur gedruckten Napfstation mit Entfernungssensor VL53L0X ([`docs/12`](../docs/12-napfstation.md)). Sie verbindet sich per Bluetooth LE mit der Station ([`firmware/teststation`](../firmware/teststation/README.md)), zeigt Lesungen und den Abstand live, speichert die Besuche, ordnet Chipnummern den Katzen zu und exportiert alles als CSV.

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
| Live | Verbindung, letzte Nummer mit Land und Katzenname, grüner Punkt, solange gelesen wird, Katzen gerade am Napf, Status der Station. Mit Entfernungssensor (Firmware ab 1.1): Abstand, „Katze am Napf“, Diagramm der letzten 60 s mit der Schwelle (grau = nah, antippen zeigt den Wert), Schwelle einstellen und senden, letzter Sensorbesuch. Menü: Uhr stellen, Besuche abholen, ganzen Verlauf neu laden, Selbsttest, Verlauf auf der Station löschen |
| Verlauf | Besuche nach Tag, Filter nach Katze und Aufbau, CSV-Export über das Teilen-Menü. Gibt es Sensorbesuche, schaltet oben ein Umschalter zwischen Chip- und Sensorbesuchen um; Sensorbesuche ohne Lesung sind orange markiert, Filter „Nur ohne Lesung“, eigene CSV |
| Katzen | unbekannte Nummern antippen und benennen, Katzen bearbeiten oder löschen |
| Aufbau | Aufbauten anlegen (Vorlagen: Spule 45° in Grube 1 oder 2, je mit Kunststoff- und Alunapf), antippen schickt den Aufbau an die Station |
| Auswertung | je Aufbau: Besuche, Katzen, Lesungen und Dauer je Besuch (Median), Besuche mit nur einer Lesung, aufgeteilt nach Katze. Mit Sensor zusätzlich: Sensorbesuche, davon gelesen und ohne Lesung, Zeit nah (Median); kurze Sensorbesuche lassen sich ausblenden (ab N s nah) |

## Ablauf

1. Station einschalten, App öffnen. Die App sucht die Station von selbst (Dienst-UUID) und verbindet sich.
2. Beim ersten Status nach dem Verbinden stellt die App die Uhr der Station und holt alle Besuche, die sie noch nicht hat (ab der höchsten bekannten Besuchs-ID). Ab Firmware 1.1 holt sie danach ebenso die Sensorbesuche (eigene IDs). Kennt die Station nur kleinere Sensor-IDs als die App (neu geflasht), holt sie alle.
3. **Aufbau:** erst umbauen, dann im Tab *Aufbau* umschalten. Jeder Besuch trägt den Aufbau, der beim Lesen aktiv war.
4. Neue Nummern erscheinen unter *Katzen* als unbekannt. Namen vergeben, Nummer mit dem Heimtierausweis vergleichen.
5. Nach der Messung im *Verlauf* als CSV exportieren und die Ergebnisse in [`docs/06`](../docs/06-testplan.md) eintragen.

## Aufbau des Codes

| Datei | Inhalt |
|---|---|
| `Station/Nachrichten.swift` | JSON-Nachrichten und Befehle, Gegenstück zu `firmware/teststation/lib/protokoll` |
| `Station/StationUUIDs.swift` | UUIDs, gleich wie in `firmware/teststation/src/ble.h` |
| `Station/StationVerbindung.swift` | CoreBluetooth: suchen, verbinden, abonnieren, Befehle nacheinander schreiben, Besuche und Sensorbesuche speichern |
| `Station/TofKurve.swift` | Werte des Entfernungssensors der letzten 60 s für das Diagramm, Lücken bei „nichts im Sichtfeld“ |
| `Modelle/Modelle.swift` | SwiftData: `Katze`, `Besuch`, `Sensorbesuch`, `Aufbau`, verknüpft über Chipnummer und Aufbau-Nummer |
| `Modelle/Chipnummer.swift` | Format „276 098100123456“, Land bzw. Herstellercode |
| `Modelle/CSVExport.swift` | CSV mit Semikolon (Besuche und Sensorbesuche), Dateien für das Teilen-Menü |
| `Ansichten/` | die fünf Tabs, `SensorAnsichten.swift`: Entfernungssensor (Live-Abschnitt, Diagramm mit Swift Charts, Zeile für Sensorbesuche) |
| `ChipReadTests/` | Swift Testing: Nachrichten (gleiche Beispiele wie die Firmware-Tests, auch `tof`, `tbes`, `tende`), Befehle, Nummern, CSV, Kurve |

## Stand

Geschrieben ohne Xcode. Die reine Logik (Nachrichten, Befehle, Nummern, CSV, Kurve des Entfernungssensors) ist unter Linux mit Swift 6.1 kompiliert und getestet (22 Tests, Stand 24.11.2026), die Oberfläche, SwiftData, Swift Charts und CoreBluetooth sind **noch nicht übersetzt**, nur auf Syntax geprüft. Fehlermeldungen beim ersten Bauen bitte melden.

Die Sensorbesuche (`Sensorbesuch`) sind ein neues Modell. SwiftData sollte es in einer vorhandenen Datenbank von selbst ergänzen (leichte Migration, die bisherigen Besuche bleiben), ausprobiert ist das noch nicht.
