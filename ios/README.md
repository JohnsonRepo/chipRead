# ChipRead-App

iPhone-App zur Teststation am Napf ([`docs/11`](../docs/11-teststation-napf.md)) und zur gedruckten Napfstation mit Entfernungssensor VL53L0X ([`docs/12`](../docs/12-napfstation.md)). Sie verbindet sich per Bluetooth LE mit der Station ([`firmware/teststation`](../firmware/teststation/README.md)), zeigt Lesungen und den Abstand live, speichert die Besuche, ordnet Chipnummern den Katzen zu und exportiert alles als CSV. Der **Ereignismelder** zeigt eine Mitteilung, sobald eine Katze an den Napf kommt, auch im Hintergrund.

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
| Live | Verbindung, letzte Nummer mit Land und Katzenname, grüner Punkt, solange gelesen wird, Katzen gerade am Napf, Status der Station. Mit Entfernungssensor (Firmware ab 1.1): Abstand, „Katze am Napf“, Diagramm der letzten 60 s mit der Schwelle (grau = nah, antippen zeigt den Wert), Schwelle einstellen und senden, letzter Sensorbesuch. Menü: Uhr stellen, Besuche abholen, ganzen Verlauf neu laden, Selbsttest, Update über WLAN (Firmware ab 1.3, zeigt „Bereit“ mit IP, siehe [Firmware-README](../firmware/teststation/README.md#update-über-wlan)), Verlauf auf der Station löschen |
| Verlauf | Besuche nach Tag, Filter nach Katze und Aufbau, CSV-Export über das Teilen-Menü. Gibt es Sensorbesuche, schaltet oben ein Umschalter zwischen Chip- und Sensorbesuchen um; Sensorbesuche ohne Lesung sind orange markiert, Filter „Nur ohne Lesung“, eigene CSV |
| Katzen | **+** legt eine Katze mit Chipnummer (15 Ziffern, aus dem Heimtierausweis) und Namen an, auch bevor die Station sie gelesen hat. Unbekannte Nummern antippen und benennen, Katzen bearbeiten oder löschen, je Katze „Besuche melden“ an oder aus, „zuletzt“ zeigt den letzten Besuch. Die **Glocke** öffnet die Einstellungen der Mitteilungen |
| ~~Aufbau~~ | **Ausgeblendet seit 26.11.2026**, aufgebaut ist nur die flache Antenne. Wieder einschalten in `ChipReadApp.swift` (`HauptAnsicht`). Der Tab legt Aufbauten an (Vorlagen: Spule 45° in Grube 1 oder 2, je mit Kunststoff- und Alunapf), antippen schickt den Aufbau an die Station |
| Auswertung | je Aufbau: Besuche, Katzen, Lesungen und Dauer je Besuch (Median), Besuche mit nur einer Lesung, aufgeteilt nach Katze. Mit Sensor zusätzlich: Sensorbesuche, davon gelesen und ohne Lesung, Zeit nah (Median); kurze Sensorbesuche lassen sich ausblenden (ab N s nah) |

## Ablauf

1. Station einschalten, App öffnen. Die App sucht die Station von selbst (Dienst-UUID) und verbindet sich.
2. Beim ersten Status nach dem Verbinden stellt die App die Uhr der Station und holt alle Besuche, die sie noch nicht hat (ab der höchsten bekannten Besuchs-ID). Ab Firmware 1.1 holt sie danach ebenso die Sensorbesuche (eigene IDs). Kennt die Station nur kleinere Sensor-IDs als die App (neu geflasht), holt sie alle.
3. **Aufbau:** Jeder Besuch trägt den Aufbau, der beim Lesen auf der Station aktiv war (Live › Station › Aufbau). Der Tab *Aufbau* zum Umschalten ist zurzeit ausgeblendet (nur flache Antenne). Mit wieder eingeschaltetem Tab gilt: erst umbauen, dann umschalten.
4. Neue Nummern erscheinen unter *Katzen* als unbekannt. Namen vergeben, Nummer mit dem Heimtierausweis vergleichen.
5. Nach der Messung im *Verlauf* als CSV exportieren und die Ergebnisse in [`docs/06`](../docs/06-testplan.md) eintragen.

## Ereignismelder (26.11.2026)

Kommt eine Katze an den Napf, zeigt das iPhone eine Mitteilung, z. B. **„Minka ist am Napf“ – „Wieder da nach 3 h 12 min · 16:05 Uhr“**, beim ersten Besuch „Erster Besuch“. Unbekannte Chips: „Unbekannter Chip am Napf“ mit Nummer und Land, antippen und in der App einer Katze zuordnen.

- **Auslöser:** die erste Lesung eines Besuchs (die Station fasst Lesungen mit weniger als 30 s Abstand zu einem Besuch zusammen). Jeder Besuch zählt nur einmal, auch wenn die Verbindung mitten im Besuch abreißt. Der Testchip des Selbsttests (999…) meldet nichts.
- **Einstellungen** (Tab *Katzen*, Glocke): Besuche melden an/aus, auch unbekannte Chips, „Erneut melden“: bei jedem Besuch oder erst nach 10 min, 30 min, 1 h, 3 h Pause (so lange war die Katze nicht am Napf). Je Katze in ihren Angaben „Besuche melden“.
- **Im Hintergrund:** Die App nutzt den Hintergrundmodus *bluetooth-central*. Die Verbindung bleibt, iOS weckt die App für jede Lesung. Reißt sie ab, wartet ein Verbindungsauftrag, bis die Station wieder in Reichweite ist; hat iOS die App beendet, startet es sie dafür neu (State Restoration). Nicht, wenn die App in der App-Übersicht weggewischt wurde: dann erst wieder nach dem nächsten Öffnen.
- **Reichweite:** Das iPhone muss in Bluetooth-Reichweite der Station sein (je nach Wänden ca. 5–20 m). Besuche, während es weg war, holt die App beim nächsten Verbinden und meldet sie gesammelt: „3 Besuche, während das iPhone weg war“ – „Minka 2×, Tiger 1×“ (nur die der letzten 24 h).
- **Akku des iPhones:** Im Hintergrund schaltet die App die Live-Werte der Station ab (Befehl `live`, Firmware ab 1.2), dann kommt nur noch bei Lesungen etwas an. Mit älterer Firmware kommen Abstand und Status weiter zweimal pro Sekunde, das kostet mehr Akku.
- Beim ersten Start fragt iOS, ob ChipRead Mitteilungen senden darf.

## Aufbau des Codes

| Datei | Inhalt |
|---|---|
| `Station/Nachrichten.swift` | JSON-Nachrichten und Befehle, Gegenstück zu `firmware/teststation/lib/protokoll` |
| `Station/StationUUIDs.swift` | UUIDs, gleich wie in `firmware/teststation/src/ble.h` |
| `Station/StationVerbindung.swift` | CoreBluetooth: suchen, verbinden, abonnieren, Befehle nacheinander schreiben, Besuche und Sensorbesuche speichern; Hintergrund (Wiederverbinden, State Restoration), Ereignisse an den Melder |
| `Station/Ereignismelder.swift` | reine Logik: wann melden (Einstellungen, je Katze, Pause, schon gemeldet), Texte, Sammelmeldung |
| `Station/Mitteilungen.swift` | UserNotifications: Erlaubnis, Mitteilung zeigen, Banner auch im Vordergrund |
| `Station/TofKurve.swift` | Werte des Entfernungssensors der letzten 60 s für das Diagramm, Lücken bei „nichts im Sichtfeld“ |
| `Modelle/Modelle.swift` | SwiftData: `Katze`, `Besuch`, `Sensorbesuch`, `Aufbau`, verknüpft über Chipnummer und Aufbau-Nummer |
| `Modelle/Chipnummer.swift` | Format „276 098100123456“, Land bzw. Herstellercode, Eingabe von Hand prüfen |
| `Modelle/CSVExport.swift` | CSV mit Semikolon (Besuche und Sensorbesuche), Dateien für das Teilen-Menü |
| `Ansichten/` | die Tabs (Aufbau zurzeit ausgeblendet), `SensorAnsichten.swift`: Entfernungssensor (Live-Abschnitt, Diagramm mit Swift Charts, Zeile für Sensorbesuche), `MitteilungenAnsicht.swift`: Einstellungen des Ereignismelders |
| `ChipReadTests/` | Swift Testing: Nachrichten (gleiche Beispiele wie die Firmware-Tests, auch `tof`, `tbes`, `tende`), Befehle, Nummern, CSV, Kurve, Ereignismelder |

## Stand

**26.11.2026:** In Xcode gebaut und auf dem iPhone installiert, die 35 Tests bestehen im Simulator. Mit der Station (Firmware 1.2) geprüft: Die App verbindet sich per Bluetooth, stellt die Uhr, holt Besuche und Sensorbesuche ab und schaltet im Hintergrund die Live-Werte ab. Eine Lesung mit echtem Chip (Testchip) erscheint in der App. Noch nicht geprüft: Werte des Entfernungssensors, Mitteilungen des Ereignismelders und der Hintergrundbetrieb über längere Zeit.

Geschrieben wurde die App ohne Xcode, die reine Logik (Nachrichten, Befehle, Nummern, CSV, Kurve des Entfernungssensors, Ereignismelder) zuerst unter Linux mit Swift 6.1 getestet.

`Katze.melden` (26.11.2026) ist ein neues Feld mit Standardwert, auch das sollte SwiftData von selbst ergänzen.

Die Sensorbesuche (`Sensorbesuch`) sind ein neues Modell. SwiftData sollte es in einer vorhandenen Datenbank von selbst ergänzen (leichte Migration, die bisherigen Besuche bleiben), ausprobiert ist das noch nicht.
