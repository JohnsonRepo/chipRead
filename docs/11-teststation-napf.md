# 11 – Teststation am Napf (Planung 20.11.2026)

Ein Fressplatz für die eigenen Katzen: Spanplatte mit gelaserter Nut für die Antenne, darauf der Napf. Davor steht für die schrägen Varianten ein gedruckter Keil mit der Antenne. Ein ESP32 liest das Lesemodul aus, speichert jede Lesung und gibt sie per Bluetooth (BLE) an eine iPhone-App. So lässt sich an echten Katzen messen, **welche Lage und welcher Kippwinkel der Antenne beim Fressen zuverlässig lesen**. Das ist die Messung, die dem Feldmodell fehlt (die Nackenhöhe ist geschätzt). Für die Kastenfalle beantwortet sie, ob eine Antenne im Boden reicht oder eine schräge am Napf besser ist ([07](07-kastenfalle.md), [08](08-erkennung-und-chippruefung.md)).

**Stand 20.11.2026:** Geschrieben, noch nichts gebaut: Laser-Skript (`cad/Teststation/laser.py`), Druckteile (`cad/Teststation/Teststation.py`), Firmware (`firmware/teststation`, baut, 14 Tests bestanden) und App (`ios/`, Logik unter Linux getestet, noch nicht in Xcode gebaut). Offene Punkte [am Ende](#noch-offen).

## Festgelegt (Angaben und Entscheidungen vom 20.11.2026)

| Punkt | Festlegung |
|---|---|
| Reichweite | ca. **15 cm** Freifeld mit dem ZC-134 und der 97er-Antenne (Chipgröße und Batterie noch nicht notiert) |
| Antenne | **hohle Drahtspule**, außen 100 mm, innen 97 mm, **1,8 mm dick** |
| Laser | läuft, Air Assist und Absaugung vorhanden |
| Napf | Ø 13 cm, 3 cm hoch, **Aluminium** (siehe [Metallnapf](#metallnapf)) |
| G-Code | aus einem Skript im Repo |
| Platte | Spanplatte **155 × 135 × 25 mm** (155 mm in Laufrichtung der Katze) |
| Neigung | **30–45°** (Vorgabe), beide Kipprichtungen |
| Strom | Lesemodul an einem **9-V-Li-Ion-Akku 3800 mWh**, ESP32 über USB an einem **NP-F750 mit 5-V-USB-Ausgang**. Die Station muss nur einige Stunden laufen |
| Steuerung | **ESP32 vom Prüfstand** (ideaspark mit OLED). Der Arduino Uno R3 hat kein Bluetooth, die App bräuchte dann ein Zusatzmodul |
| Betrieb | Dauerbetrieb, Anwesenheitssensor VL53L0X eventuell später |
| Katzen | mehr als 8, Chip bei allen links im Nacken |
| App | iOS 17, Projekt per XcodeGen im Repo |

## Was das Modell sagt

`python3 sim/teststation.py --reichweite 15`, Teil 2 (gebaute Station). Grobes Modell: Median der Feldreserve / Anteil der Nackenpositionen mit Reserve ≥ 1, Chip längs, Kopf 0° oder 30° gesenkt. Ohne Metallnapf gerechnet.

| Antenne | Nacken wie angenommen | 3 cm weiter vorn | 3 cm höher | Chip links |
|---|---|---|---|---|
| flach in der Nut, 2,8 cm vor der Napfmitte | 0,74 / 27 % | 0,55 / 10 % | 0,50 / 4 % | 0,68 / 20 % |
| Keil +30° | 1,30 / 62 % | 1,23 / 61 % | 0,62 / 26 % | 1,09 / 54 % |
| Keil +45° | 2,15 / 81 % | 1,86 / 76 % | 0,93 / 45 % | 1,70 / 75 % |
| Keil −30° | 1,11 / 58 % | 1,54 / 77 % | 0,63 / 22 % | 0,97 / 48 % |
| Keil −45° | 1,83 / 80 % | 2,54 / 98 % | 0,97 / 47 % | 1,52 / 73 % |

+ = napfseitige Kante oben (die Fläche schaut zur Katze), − = katzenseitige Kante oben. Keil wie gedruckt (`Teststation.py`): Schrägfläche 118 mm, Spule mittig, Spulenmitte 130 mm (45°) bzw. 139 mm (30°) vor der Napfmitte.

Folgerungen:

- **Die Keile sind die eigentliche Messung, die flache Nut ist der Vergleich.** Auf der kleinen Platte liegt die flache Antenne fast unter dem Napf, dort liest sie laut Modell schlecht. Sie zeigt trotzdem, was eine Antenne im Boden der Kastenfalle bringt.
- **45° ist besser als 30°.** Der Gewinn kommt vor allem daher, dass die hohe Kante näher an den Nacken rückt.
- Die **Nackenhöhe** verschiebt alles stärker als der Winkel. Genau das soll die Station an echten Katzen zeigen.
- War die 15-cm-Messung mit dem kleinen Chip (1,4 × 8 mm), reicht der große weiter und alle Werte steigen.
- **Ein Keil ist nötig, die Dicke der Spule spielt dafür keine Rolle:** Bei 30° steht die hohe Kante 97 mm × sin 30° = 49 mm über der niedrigen, bei 45° 69 mm.

### Metallnapf

Aluminium leitet bei 134 kHz sehr gut. Im Napfboden entstehen Wirbelströme, die das Feld darüber schwächen und die Antenne verstimmen. Bei der flachen Antenne liegt der Napf über rund 80 % der Spulenfläche. Das Modell bildet das nicht ab. **Für die Messung einen Napf aus Kunststoff oder Keramik in gleicher Größe nehmen** (in der Kastenfalle ist ohnehin einer aus Kunststoff oder Keramik geplant). Den Alunapf einmal im Stabtest gegenprüfen (mit und ohne Napf), das zeigt den Effekt.

## Aufbau

```
 Seitenansicht, Keil +45° (Katze kommt von links)

                     Antenne in der Schrägfläche, darüber ein Deckel
                   ╱│
                 ╱  │ 69 mm über der Platte
               ╱    │
             ╱      │══╗ Lasche mit 2 Passstiften
           ╱  Keil  │  ║   ╭──────Napf Ø 130──────╮
  ═══════╧══════════╧══╩═══╧═══════════════════════╧═══ Platte 155 × 25 mm
  Boden              ↑ Vorderkante der Platte
```

Plattenkoordinaten: u = Abstand von der Vorderkante (Seite der Katze), v = Abstand von der linken Kante (aus Sicht der Katze).

| Element | Lage | Bemerkung |
|---|---|---|
| Napf Ø 130 | Mitte u = 88 mm, mittig | 2 mm vor der Hinterkante, Kreis gelasert. Gegen Rutschen eine dünne Antirutschmatte oder doppelseitiges Klebeband |
| Nut für die Spule | Außenkante bei u = 10 mm, mittig | 2,0 mm breit, 2,0 mm tief, Ecken nach der Spule gerundet. Antennenmitte 28 mm vor der Napfmitte |
| Zuleitungsnut | u = 98 mm zur rechten Kante, 3 mm breit | Austrittsstelle an der Spule messen (`ZULEITUNG_U`) |
| Passstiftlöcher | u = 17 mm, v = 32,5 / 102,5 mm, Ø 5, 12 mm tief | 2,8 mm Holz zur Nut. Liegen in der Spule, nicht in der Nut |
| Keil | vor der Platte auf dem Boden, Lasche auf der Platte | Schrägfläche 118 × 118 mm mit derselben Nut wie die Platte, Deckel 1,2 mm mit vier Stiften. Je Winkel und Richtung ein Druck (+30, +45, −30, −45). Steht 83 mm (45°) bzw. 102 mm (30°) vor der Platte, die Spule reicht bis 77–80 mm bzw. 54–57 mm über die Platte. Details in [`cad/Teststation/README.md`](../cad/Teststation/README.md#druckteile) |
| Lesemodul | Box neben der Platte rechts | Originalzuleitung der Antenne, nicht kürzen |
| ESP32 und NP-F | hinter dem Napf, mindestens 30 cm von der Antenne | |

Für die Messung auf dem Keil wird die Spule aus der Nut genommen. Eine zweite Spule im Feld, auch ohne Strom, verstimmt die erste.

**Sicherheit für die Katzen:** kein Kabel erreichbar (Zuleitung in der Nut unter Klebeband, Kabel zur Box in einer Abdeckleiste), alle Kanten am Keil gerundet, kein Metall in Reichweite. Der Keil muss stehen bleiben, wenn sich eine Katze daraufstützt. Das 134-kHz-Feld ist so schwach wie bei einem Lesegerät beim Tierarzt.

## Lasern mit CNCjs

CNCjs schickt nur G-Code an GRBL, die Kontur entsteht vorher. `python3 cad/Teststation/laser.py` erzeugt sie aus den Maßen oben im Skript. Ablauf und Dateien in [`cad/Teststation/README.md`](../cad/Teststation/README.md).

| Datei | Werkstück | Zeit (Schätzung) |
|---|---|---|
| `1_materialtest.nc` | Reststück derselben Platte, ≥ 110 × 60 mm | ca. 20 min |
| `2_passprobe.nc` | Reststück ≥ 120 × 120 mm: Umriss zum Auflegen der Spule, eine Ecke der Nut in voller Tiefe | ca. 2 min |
| `3_platte_markierung.nc` | Platte: Napfkreis, Mittelstriche, Körner für die Passstifte | ca. 1 min |
| `4_platte_nut.nc` | Platte: Nut für die Spule und Zuleitung | ca. 85 min mit den Startwerten |

Konventionen des Engravers (Repo `JohnsonRepo/engraver`): Nullpunkt G54 an der Innenecke des Anschlags vorn rechts, das Werkstück liegt bei X ≤ 0 und Y ≥ 0. `$32=1`, `$30=1000`, `M4`. Z0 ist der Fokus auf der Oberfläche (Autofokus, 25 mm vorher einlernen). Die Nut senkt den Fokus je Durchgang um die gemessene Tiefe ab. Die Platte liegt mit der Vorderkante (Katze) rechts am Anschlag, mit der linken Kante vorn.

**Sicherheit:** Spanplatte enthält Leim. Beim Lasern entstehen Rauch und Formaldehyd, die Nut kann glimmen. Nur rohe Platte, Absaugung und Air Assist an, dabeibleiben, Schutzbrille für 450 nm.

## Elektronik und Verkabelung

Zwei getrennte Akkus: Das Modul hängt allein am 9-V-Akku, ohne Regler. Der ESP32 läuft über sein USB-Kabel am NP-F750. Verbunden sind beide Seiten nur über die Datenleitung.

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

**Prüfen, welche Variante nötig ist:** Reichweite einmal mit dem Modul allein messen (Lese-LED am Modul), dann mit angeschlossenem ESP32 am NP-F. Sinkt sie, Variante B.

| Punkt | Hinweis |
|---|---|
| 9-V-Li-Ion-Akku | Viele Akkus dieser Bauart erzeugen die 9 V mit einem eingebauten Spannungswandler. Der kann auf 134 kHz stören (wie das Labornetzteil am 12.11.). Wurden die 15 cm mit diesem Akku gemessen, passt es. Sonst einmal gegen einen Alkaline-Block vergleichen |
| Laufzeit | Modul ca. 120–150 mA (Händler bzw. Labornetzteil am 07.11.), also ca. 1,1–1,4 W: der Akku hält etwa 2,5–3,5 h. Der NP-F750 reicht für den ESP32 deutlich länger |
| Abstand | ESP32, NP-F und USB-Kabel mindestens 30 cm von der Antenne |
| RXD | Das Modul meldet eine Nummer nur einmal je Annäherung (07.11.). Für „wie lange war der Chip lesbar“ soll RXD dreimal pro Sekunde kurz auf Low, dann kommt die Nummer wiederholt. Erst den Ruhepegel an RXD messen, dann anschließen: Variante A über einen 2N7000 (Drain an RXD, Source an GND, Gate über 220 Ω an GPIO 33, 100 kΩ Gate–GND), Variante B über einen zweiten PC817 |
| Später | VL53L0X am I2C-Bus des OLED (Adresse 0x29), zählt Besuche auch ohne Lesung |

## Firmware `firmware/teststation`

Neues PlatformIO-Projekt, nutzt `lib/fdxb` aus dem Tischtest mit (`lib_extra_dirs`), kein kopierter Parser.

- **Dauerbetrieb.** Jede gültige Lesung erzeugt ein Ereignis: Zeit, Nummer, Aufbau.
- **Besuche:** Lesungen derselben Nummer mit weniger als 30 s Abstand ergeben einen Besuch (Beginn, Ende, Zahl der Lesungen, Aufbau).
- **Speicher:** Besuche im Flash (LittleFS), überleben Akkuwechsel und Neustart.
- **Zeit:** Die App stellt beim Verbinden die Uhr. Ereignisse davor werden umgerechnet, solange kein Neustart dazwischen lag.
- **Aufbau:** Die App setzt die aktuelle Konfiguration (flach oder Keil, Winkel, Richtung, Napf). Jedes Ereignis trägt deren Nummer.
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
| Aufbau | aktuelle Konfiguration wählen, geht an die Station |
| Auswertung | je Aufbau und Katze: Besuche, Lesungen je Besuch, Dauer |
| Export | CSV über das Teilen-Menü, für [06](06-testplan.md) |

## Messablauf

1. **Stabtest je Aufbau:** Testchip am Holzstab in Fressposition, 9, 12 und 15 cm hoch, 8 und 15 cm vor der Napfmitte, längs, 0° und 30° geneigt. Ergebnis in [06](06-testplan.md). Einmal mit dem Alunapf, einmal mit Kunststoff.
2. **Katzen:** Die App lernt die Nummern beim ersten Lesen, dann Namen zuordnen. Mit dem Heimtierausweis abgleichen.
3. **Je Aufbau einige Fütterungen**, Reihenfolge: flach, +45°, −45°, +30°, −30°. Ohne Sensor notieren, welche Katzen gefressen haben, sonst fehlen die Besuche ohne Lesung. Ob die Katzen über den Keil fressen, zeigt sich dabei.
4. **Auswertung:** Lesequote je Aufbau. Weicht sie vom Modell ab, die Nackenzone in `sim/` anpassen.

## Umsetzung

| # | Schritt | Wer | Stand |
|---|---|---|---|
| 1 | `cad/Teststation/laser.py`: Materialtest, Passprobe, Platte | Claude | fertig |
| 2 | Materialtest lasern und messen, Werte eintragen, Passprobe, Platte lasern, Löcher bohren | du | |
| 3 | `cad/Teststation/Teststation.py`: Keile ±30/±45°, Deckel, Passstifte, Modulbox, Kabelleiste | Claude | geschrieben, in Fusion noch nicht gelaufen |
| 4 | `firmware/teststation` mit BLE und Verlauf | Claude | baut, 14 Tests bestanden, am Board ungeprüft |
| 5 | iOS-App (`ios/`) | Claude, Bauen in Xcode: du | Logik getestet, Oberfläche ungebaut |
| 6 | Verkabeln (Variante A), Reichweite mit und ohne ESP32 vergleichen | du | |
| 7 | Stabtest, Messung mit den Katzen, Eintrag in 06 | du | |

## Noch offen

1. **Eckradius der Spule** (außen) messen und in `laser.py` eintragen (`SPULE_ECKRADIUS`, angenommen 4 mm). Die Passprobe zeigt, ob er stimmt.
2. **Wo verlässt die Zuleitung die Spule** (Abstand von einer Ecke), und wie lang ist sie bis zum Modul? Bestimmt `ZULEITUNG_U` und den Platz der Modulbox.
3. **15 cm Reichweite:** mit welchem Chip (2 × 12 oder 1,4 × 8 mm) und mit welcher Batterie gemessen?
4. **Napf:** Gibt es einen Kunststoff- oder Keramiknapf in ähnlicher Größe?
