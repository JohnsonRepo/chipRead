# 11 – Teststation am Napf (Planung 20.11.2026)

Ein Fressplatz für die eigenen Katzen: In einer Spanplatte steht die Antenne um 45° geneigt mit ihrer unteren Kante in einem gelaserten Schlitz. Eine gedruckte Abdeckung klemmt sie ein, ist oben glatt und hat einen Rand für eine Silikonmatte, darauf steht der Napf. An der Seite hängt eine Kunststoffbox mit Lesemodul, ESP32 und Akkus. Der ESP32 speichert jede Lesung und gibt sie per Bluetooth (BLE) an eine iPhone-App. So lässt sich an echten Katzen messen, **ob und wie zuverlässig eine geneigte Antenne unter dem Napf beim Fressen liest**. Das ist die Messung, die dem Feldmodell fehlt (die Nackenhöhe ist geschätzt), und sie hilft bei der Antennenwahl für die Kastenfalle ([07](07-kastenfalle.md), [08](08-erkennung-und-chippruefung.md)).

**Stand 20.11.2026:** Aufbau nach Vorgabe vom 20.11.2026 (ersetzt die Keile vor der Platte vom selben Tag). Geschrieben, noch nichts gebaut: Laser-Skript (`cad/Teststation/laser.py`), Druckteile (`cad/Teststation/Teststation.py`, in Fusion noch nicht gelaufen), Firmware (`firmware/teststation`, baut, 14 Tests bestanden) und App (`ios/`, Logik unter Linux getestet, noch nicht in Xcode gebaut). Offene Punkte [am Ende](#noch-offen).

## Festgelegt (Angaben und Entscheidungen vom 20.11.2026)

| Punkt | Festlegung |
|---|---|
| Aufbau | Spule **45° geneigt**, untere Kante in einem **gelaserten Schlitz** der Platte, **Abdeckung** klemmt sie ein, oben glatt mit **Rand für eine Silikonmatte**, darauf der Napf. **Kunststoffbox an der Seite**, mit Spax an der Platte |
| Kipprichtung | **beide**, der Einsatz ist umsteckbar: Schlitz 1 für „hohe Kante vorn“ (zur Katze), Schlitz 2 für „hohe Kante hinten“ |
| Reichweite | ca. **15 cm** Freifeld mit dem ZC-134 und der 97er-Antenne (Chipgröße und Batterie noch nicht notiert) |
| Antenne | **hohle Drahtspule**, außen 100 mm, innen 97 mm, **1,8 mm dick** |
| Laser | läuft, Air Assist und Absaugung vorhanden, G-Code aus einem Skript im Repo |
| Platte | Spanplatte **155 × 135 × 25 mm** (155 mm in Laufrichtung der Katze) |
| Napf | Ø 13 cm, 3 cm hoch, **Aluminium** (siehe [Metallnapf](#metallnapf)) |
| Matte | wird nach dem Rand zugeschnitten (155 × 135 mm) |
| Box | **9-V-Li-Ion-Akku** (Modul) und **NP-F750 mit 5-V-USB-Ausgang** (ESP32), dazu Lesemodul und ESP32 |
| Steuerung | **ESP32 vom Prüfstand** (ideaspark mit OLED). Der Arduino Uno R3 hat kein Bluetooth |
| Betrieb | Dauerbetrieb, Anwesenheitssensor VL53L0X eventuell später |
| Katzen | mehr als 8, Chip bei allen links im Nacken |
| App | iOS 17, Projekt per XcodeGen im Repo |

## Aufbau

```
 Schnitt längs, maßstäblich (2 mm je Zeichen waagerecht, 7 mm je Zeile senkrecht)
 Einsatz in Schlitz 1, Spule ╲ steigt zur Katze (links) an, ┃ = Anschlagwand

         ╭─────────────── Napf Ø 130 auf der Silikonmatte ────────────────╮
  ┌═══════════════════════════════════════════════════════════════════════════════┐
  │   ╲                                      ┃                                    │
  │      ╲                                   ┃                                    │
  │          ╲                               ┃                                    │
  │             ╲                            ┃                                    │
  │                 ╲                        ┃                                    │
  │                    ╲                     ┃                                    │
  │                        ╲                 ┃                                    │
  │                           ╲              ┃                                    │
  │                               ╲          ┃                                    │
  │                                  ╲       ┃                                    │
  │                                      ╲   ┃                                    │
══╧════2═════════════════════════════════1════════════════════════════════════════╧═
       Schlitz 2                         Schlitz 1                      Platte 155 × 25 mm
```

Mit dem Einsatz in Schlitz 2 (um 180° gedreht) steht die Spule spiegelbildlich: untere Kante vorn bei 2, obere Kante über Schlitz 1.

Plattenkoordinaten: u = Abstand von der Vorderkante (Seite der Katze), v = Abstand von der linken Kante (aus Sicht der Katze).

| Teil | Lage, Maße | Bemerkung |
|---|---|---|
| Schlitz 1 | u = 73,96–77,23 mm, v = 16,5–118,5 mm, 1,5 mm tief | untere Spulenkante, Spule steigt nach vorn zur Katze an. Ziffer 1 daneben |
| Schlitz 2 | u = 6,11–9,39 mm, sonst gleich | untere Spulenkante vorn, Spule steigt nach hinten unter den Napf an. Ziffer 2 |
| Spule | 45°, oberste Kante 70,5 mm über der Platte, Mitte ca. 41 mm hinter der Vorderkante und 34 mm hoch | in beiden Richtungen in der vorderen Hälfte, unter der vorderen Napfhälfte |
| Einsatz | u = 1–82 mm, 105 mm breit, 72,2 mm hoch | zwei Wangen mit 45°-Nut für die Spulenseiten, zwei Stege unten. Für Schlitz 2 um 180° drehen. 0,2 mm höher als der Innenraum, wird von der Decke geklemmt |
| Abdeckung | 160 × 140 × 88 mm | Haube über die ganze Platte, Schürze 8 mm um die Plattenkante, Innenhöhe 72 mm, Decke 4 mm, Rand 4 mm. Anschlagwand hinter dem Einsatz, Durchlass für die Zuleitung rechts |
| Napf | auf der Matte, Napfboden ca. 78 mm über der Platte, **ca. 10 cm über dem Boden** | Matte 2 mm angenommen |
| Elektronikbox | rechts neben der Platte auf dem Boden, 155 × 72 × 47 mm, innen 150 × 64 × 45 mm | Flansch unter der Schürze, 3 Spax 4 × 30 von innen in die Plattenkante (Ø 2,5 vorbohren). Durchlass für die Zuleitung gegenüber dem der Abdeckung. Deckel mit Kragen |

**Sicherheit für die Katzen:** Spule, Einsatz und Zuleitung liegen ganz unter der Abdeckung, kein Kabel ist erreichbar. Rand und Außenecken der Abdeckung sind gerundet. Die drei Spax sitzen in der Box. Das 134-kHz-Feld ist so schwach wie bei einem Lesegerät beim Tierarzt.

## Was das Modell sagt

`python3 sim/teststation.py --reichweite 15`, Teil 2. Die Maße kommen direkt aus `laser.py` und `Teststation.py`. Grobes Modell: Median der Feldreserve / Anteil der Nackenpositionen mit Reserve ≥ 1, Chip längs, Kopf 0° oder 30° gesenkt. Ohne Metallnapf gerechnet. Weil der Napf ca. 10 cm hoch steht, ist die Nackenzone zusätzlich tiefer angenommen.

| Spule | Nacken 9–16 cm über dem Napfboden (wie am Boden) | Nacken 4–11 cm (erhöhter Napf) | erhöht, Chip links |
|---|---|---|---|
| Schlitz 1, hohe Kante vorn | 0,36 / 1 % | 0,92 / 45 % | 0,83 / 39 % |
| Schlitz 2, hohe Kante hinten | 0,36 / 0 % | 0,86 / 41 % | 0,75 / 32 % |
| zum Vergleich, so nicht gebaut: flach direkt unter der Decke | 0,72 / 25 % | 1,92 / 93 % | 1,64 / 87 % |

Folgerungen:

- **Der Abstand zum Nacken entscheidet.** Unter dem Napf liegt der Nacken 10–20 cm von der Spule entfernt. Bei 45° liegt die Hälfte der Spule tief unten, weiter weg als eine flache Spule direkt unter der Decke.
- Die beiden Kipprichtungen liegen im Modell nah beieinander, „hohe Kante vorn“ etwas besser.
- Das Modell kennt die echte Kopfhaltung nicht. Wie hoch der Nacken am erhöhten Napf liegt, zeigt erst die Messung.
- War die 15-cm-Messung mit dem kleinen Chip (1,4 × 8 mm), reicht der große weiter und alle Werte steigen.

### Metallnapf

Aluminium leitet bei 134 kHz sehr gut. Im Napfboden entstehen Wirbelströme, die das Feld darüber schwächen und die Antenne verstimmen. Hier liegt der Napfboden nur ca. 7 mm über der oberen Spulenkante und über dem größten Teil der Spule. Das Modell bildet das nicht ab. **Für die Messung einen Napf aus Kunststoff oder Keramik in gleicher Größe nehmen** (in der Kastenfalle ist ohnehin einer aus Kunststoff oder Keramik geplant). Den Alunapf einmal im Stabtest gegenprüfen, das zeigt den Effekt. Die App hat dafür eigene Aufbauten.

## Lasern mit CNCjs

CNCjs schickt nur G-Code an GRBL, die Kontur entsteht vorher. `python3 cad/Teststation/laser.py` erzeugt sie aus den Maßen oben im Skript. Ablauf in [`cad/Teststation/README.md`](../cad/Teststation/README.md).

| Datei | Werkstück | Zeit (Schätzung) |
|---|---|---|
| `1_materialtest.nc` | Reststück derselben Platte, ≥ 110 × 60 mm | ca. 20 min |
| `2_passprobe.nc` | Reststück ≥ 45 × 50 mm: zwei kurze Schlitze, Sollmaß und 0,3 mm breiter | ca. 15 min |
| `3_platte_markierung.nc` | Platte: Mittelstriche, Ziffern 1 und 2 | unter 1 min |
| `4_platte_schlitze.nc` | Platte: Schlitz 1 und 2, je 3,27 × 102 mm, 1,5 mm tief | ca. 50 min mit den Startwerten |

**Warum der Schlitz 3,3 mm breit ist:** Der Laser schneidet nur senkrecht. Eine um 45° geneigte Spule (1,8 mm dick) braucht im Schlitz waagerecht ihre Dicke geteilt durch sin 45° plus die Schlitztiefe, dazu 0,25 mm Spiel je Seite. `lage()` in `laser.py` rechnet das aus, das Fusion-Skript nutzt dieselbe Funktion.

Konventionen des Engravers (Repo `JohnsonRepo/engraver`): Nullpunkt G54 an der Innenecke des Anschlags vorn rechts, das Werkstück liegt bei X ≤ 0 und Y ≥ 0. `$32=1`, `$30=1000`, `M4`. Z0 ist der Fokus auf der Oberfläche (Autofokus, 25 mm vorher einlernen). Mehrere Durchgänge senken den Fokus je Durchgang um die gemessene Tiefe ab. Die Platte liegt mit der Vorderkante (Katze) rechts am Anschlag, mit der linken Kante vorn.

**Sicherheit:** Spanplatte enthält Leim. Beim Lasern entstehen Rauch und Formaldehyd, die Schlitze können glimmen. Nur rohe Platte, Absaugung und Air Assist an, dabeibleiben, Schutzbrille für 450 nm.

## Elektronik und Verkabelung

Zwei getrennte Akkus in der Box: Das Modul hängt allein am 9-V-Akku, ohne Regler. Der ESP32 läuft über sein USB-Kabel am NP-F750. Verbunden sind beide Seiten nur über die Datenleitung. Die Zuleitung der Spule läuft durch die Durchlässe von Abdeckung und Box zum Modul.

**Variante A, gemeinsame Masse** (wie am Prüfstand, dort geprüft):

```
 9-V-Akku + ──S1──────────────────────────► ZC-134 +5-9V
 9-V-Akku − ──────────────────────────────► ZC-134 GND ──┐
                                                          │
 ZC-134 TXD ──◄|── D1 BAT85 ──┬──────────► GPIO 26        │
            (Kathode an TXD)  └─ R1 10 kΩ ─► 3V3          │
                                                          │
 ESP32 GND ◄──────────────────────────────────────────────┘
 ESP32 USB ◄── NP-F750, 5-V-Ausgang
 ZC-134 ANT1/ANT2 ── Antenne (Originalzuleitung)
 ZC-134 RXD: frei (später, siehe unten)
 GPIO 27 ── Taster ── GND (wie im Tischtest)
```

**Variante B, galvanisch getrennt**, falls die Reichweite sinkt, sobald der ESP32 angeschlossen ist:

```
 ZC-134 TXD ── R2 1 kΩ ──► PC817 Pin 1 (Anode)     PC817 Pin 4 (Kollektor) ──┬──► GPIO 26
 ZC-134 GND ─────────────► PC817 Pin 2 (Kathode)                             └─ R3 4,7 kΩ ─► 3V3
                                                   PC817 Pin 3 (Emitter) ──────► ESP32 GND
```

Keine Verbindung der Massen. Der Optokoppler kehrt das Signal um, die Firmware empfängt dann invertiert (Einstellung `MODUL_RX_INVERTIERT`). Kommen Prüfsummenfehler, R3 auf 2,2 kΩ verkleinern. Fällt TXD mit angeschlossenem R2 unter ca. 3 V, R2 auf 2,2 kΩ erhöhen.

**Prüfen, welche Variante nötig ist:** Reichweite einmal mit dem Modul allein messen (Lese-LED am Modul), dann mit eingeschaltetem ESP32 und NP-F in der Box. Sinkt sie, Variante B, und den NP-F mit seinem USB-Wandler ans hintere Ende der Box legen.

| Punkt | Hinweis |
|---|---|
| Nähe zur Spule | Die Box sitzt direkt an der Platte, die Elektronik ist nur ca. 2–10 cm von der Spule entfernt (Vorgabe). Schaltwandler (USB-Ausgang des NP-F, ggf. im 9-V-Akku) können stören, deshalb der Vergleich oben |
| 9-V-Li-Ion-Akku | Viele Akkus dieser Bauart erzeugen die 9 V mit einem eingebauten Spannungswandler. Wurden die 15 cm mit diesem Akku gemessen, passt es. Sonst einmal gegen einen Alkaline-Block vergleichen |
| Laufzeit | Modul ca. 120–150 mA (Händler bzw. Labornetzteil am 07.11.), also ca. 1,1–1,4 W: der 9-V-Akku hält etwa 2,5–3,5 h. Der NP-F750 reicht für den ESP32 deutlich länger |
| RXD | Das Modul meldet eine Nummer nur einmal je Annäherung (07.11.). Für „wie lange war der Chip lesbar“ soll RXD dreimal pro Sekunde kurz auf Low, dann kommt die Nummer wiederholt. Erst den Ruhepegel an RXD messen, dann anschließen: Variante A über einen 2N7000 (Drain an RXD, Source an GND, Gate über 220 Ω an GPIO 33, 100 kΩ Gate–GND), Variante B über einen zweiten PC817 |
| Später | VL53L0X am I2C-Bus des OLED (Adresse 0x29), zählt Besuche auch ohne Lesung |

## Firmware `firmware/teststation`

Neues PlatformIO-Projekt, nutzt `lib/fdxb` aus dem Tischtest mit (`lib_extra_dirs`), kein kopierter Parser.

- **Dauerbetrieb.** Jede gültige Lesung erzeugt ein Ereignis: Zeit, Nummer, Aufbau.
- **Besuche:** Lesungen derselben Nummer mit weniger als 30 s Abstand ergeben einen Besuch (Beginn, Ende, Zahl der Lesungen, Aufbau).
- **Speicher:** Besuche im Flash (LittleFS), überleben Akkuwechsel und Neustart.
- **Zeit:** Die App stellt beim Verbinden die Uhr. Ereignisse davor werden umgerechnet, solange kein Neustart dazwischen lag.
- **Aufbau:** Die App setzt die aktuelle Konfiguration (Schlitz bzw. Kipprichtung, Napf). Jedes Ereignis trägt deren Nummer.
- **OLED:** letzte Nummer, Besuche seit dem Start, BLE-Status, Aufbau.
- **BLE (NimBLE):** ein Dienst mit drei Merkmalen, Nachrichten als kurzes JSON (unter 180 Byte), damit sie sich auch mit nRF Connect oder LightBlue lesen lassen.

| Merkmal | Art | Inhalt |
|---|---|---|
| `status` | lesen, melden | Firmware, Laufzeit, Zeit gestellt, Aufbau, Zahl der Besuche, Lesungen gesamt, Prüfsummenfehler |
| `daten` | melden | `{"t":"lesung",…}` live, `{"t":"besuch",…}` bei jeder Änderung eines Besuchs, beim Abruf des Verlaufs am Schluss `{"t":"ende"}` |
| `befehl` | schreiben | `{"zeit":…}`, `{"aufbau":{…}}`, `{"verlauf_ab":n}`, `{"loeschen":true}`, `{"test":true}` |

## iOS-App `ios/`

SwiftUI, CoreBluetooth, SwiftData, iOS 17, Projekt per XcodeGen.

| Ansicht | Inhalt |
|---|---|
| Live | Verbindung, letzte Nummer groß, Katzenname, Land (276 = Deutschland, 9xx = Hersteller, 999 = Testchip), Punkt bei laufender Lesung |
| Verlauf | Besuche nach Tag, Filter nach Katze und Aufbau. Beim Verbinden holt die App alles Neue |
| Katzen | Nummer einer Katze zuordnen. Unbekannte Nummern fallen auf |
| Aufbau | Vorlagen: 45° in Schlitz 1 bzw. 2, je mit Kunststoff- und Alunapf. Die Auswahl geht an die Station |
| Auswertung | je Aufbau und Katze: Besuche, Lesungen je Besuch, Dauer |
| Export | CSV über das Teilen-Menü, für [06](06-testplan.md) |

## Messablauf

1. **Stabtest je Aufbau:** Testchip am Holzstab über dem Napf in Fressposition, 4, 8 und 12 cm über dem Napfboden, 6 und 13 cm vor der Napfmitte, längs, 0° und 30° geneigt. Einmal mit dem Alunapf, einmal mit Kunststoff. Ergebnis in [06](06-testplan.md).
2. **Katzen:** Die App lernt die Nummern beim ersten Lesen, dann Namen zuordnen. Mit dem Heimtierausweis abgleichen.
3. **Je Aufbau einige Fütterungen**, Reihenfolge: Schlitz 1, Schlitz 2. Ohne Sensor notieren, welche Katzen gefressen haben, sonst fehlen die Besuche ohne Lesung.
4. **Auswertung:** Lesequote je Aufbau. Weicht sie vom Modell ab, die Nackenzone in `sim/` anpassen.

## Umsetzung

| # | Schritt | Wer | Stand |
|---|---|---|---|
| 1 | `cad/Teststation/laser.py`: Materialtest, Passprobe, Schlitze | Claude | fertig |
| 2 | Materialtest lasern und messen, Werte eintragen, Passprobe, Platte lasern | du | |
| 3 | `cad/Teststation/Teststation.py`: Abdeckung, Einsatz 45°, Elektronikbox mit Deckel | Claude | geschrieben, in Fusion noch nicht gelaufen |
| 4 | `firmware/teststation` mit BLE und Verlauf | Claude | baut, 14 Tests bestanden, am Board ungeprüft |
| 5 | iOS-App (`ios/`) | Claude, Bauen in Xcode: du | Logik getestet, Oberfläche ungebaut |
| 6 | Verkabeln (Variante A), Reichweite mit und ohne ESP32 vergleichen | du | |
| 7 | Stabtest, Messung mit den Katzen, Eintrag in 06 | du | |

## Noch offen

1. **Zuleitung der Spule:** Wo verlässt sie die Spule, und wie lang ist sie bis zum Modul? Der Durchlass in Abdeckung und Box liegt bei u = 20–70 mm auf der rechten Seite.
2. **Box:** Innenmaße 150 × 64 × 45 mm sind aus Händlermaßen geschätzt (NP-F750 ca. 70 × 38 × 38 mm). Mit den echten Teilen vergleichen, bevor die Box gedruckt wird.
3. **Matte:** Dicke (angenommen 2 mm) bestimmt nur die Napfhöhe, der Rand ist 4 mm hoch.
4. **15 cm Reichweite:** mit welchem Chip (2 × 12 oder 1,4 × 8 mm) und mit welcher Batterie gemessen?
5. **Napf:** Gibt es einen Kunststoff- oder Keramiknapf in ähnlicher Größe?
