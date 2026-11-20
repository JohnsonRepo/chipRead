# 11 – Teststation am Napf (Planung 20.11.2026)

Ein Fressplatz für die eigenen Katzen: Spanplatte mit gelaserter Kontur für die Antenne, darauf ein fest stehender Napf. Ein ESP32 liest das Lesemodul aus, speichert jede Lesung und gibt sie per Bluetooth (BLE) an eine iPhone-App. So lässt sich an echten Katzen messen, **welche Lage und welcher Kippwinkel der Antenne beim Fressen zuverlässig liest**. Das ist die Messung, die dem Feldmodell fehlt (die Nackenhöhe ist geschätzt), und sie beantwortet für die Kastenfalle die Frage Bodenspule ja oder nein ([07](07-kastenfalle.md), [08](08-erkennung-und-chippruefung.md)).

**Stand:** Plan, nichts gebaut. Offene Fragen stehen [am Ende](#rückfragen). Annahmen sind als solche markiert.

## Was schon da ist

| Teil | Stand | Quelle |
|---|---|---|
| Diodenlaser (LASER TREE 4 W optisch, 450 nm), GRBL 1.1, CNCjs auf Pi Zero 2 W, Autofokus über Z | in Inbetriebnahme | Repo `engraver`: `docs/pi.md`, `docs/verkabelung.md` |
| Arbeitsfeld $130 × $131 = 385 × 325 mm, Werkstück bis ca. 58 mm hoch, Nullpunkt G54 an der Anschlagecke vorn rechts (X ≤ 0, Y ≥ 0) | eingestellt | `engraver/docs/spannmittel.md` |
| 2 × ZC-134 (Bauart WL-134), Antenne 97 × 97 mm, **1,8 mm dick** (Angabe 20.11.2026), 9600 Baud, 30-Byte-Paket bestätigt, meldet eine Nummer nur einmal je Annäherung | Reichweite noch nicht gemessen | [06](06-testplan.md#messprotokoll) |
| Firmware `firmware/tischtest` mit Parser `lib/fdxb` (Paket und Textzeile, Tests) | am Prüfstand geprüft | [README](../firmware/tischtest/README.md) |
| ideaspark-ESP32 mit OLED (ESP32 ohne S3, kann BLE 4.2) | vorhanden | dto. |
| Bambu Lab A1, Fusion-Skripte | vorhanden | [cad/](../cad/README.md) |

## Voraussetzung: Freifeld-Reichweite

Der Nacken einer fressenden Katze liegt etwa 9–16 cm über dem Boden (Annahme aus `sim/`). Eine Antenne in der Platte liest also nur, wenn das Modul im Freifeld deutlich weiter reicht. Bisher gemessen sind 1–3 mm am Labornetzteil, mit dem 9-V-Block „deutlich mehr“, aber ohne Zahl.

**Schritt 0, vor allem anderen:** ZC-134 mit 9-V-Block oder Akku direkt am Modul, ESP32 ohne USB am Laptop-Netzteil, Reichweite des 2 × 12- und des 1,4 × 8-mm-Chips auf der Antennenachse messen ([09](09-testbox.md)). Dann:

```bash
cd sim && python3 teststation.py --reichweite <cm>
```

Unter etwa 10 cm sinkt im Modell auch die beste Keil-Variante auf rund 30 % Lesequote (Median der Feldreserve 0,6). Dann lohnt die Teststation am Boden nicht, und die Antenne muss näher an den Kopf (Ring um den Napf, [05](05-antenne.md)). Das zuerst klären.

## Was das Modell zum Kippwinkel sagt

`python3 sim/teststation.py`. Grobes Modell, Reserve 1 = Händlerangabe WL-134 (18 cm, ungeprüft). Median der Feldreserve / Anteil der Nackenpositionen mit Reserve ≥ 1, Chip längs, Kopf 0° oder 30° gesenkt. Napf Ø 15 cm (Annahme).

| Antenne | Nacken wie angenommen | 3 cm weiter vorn | 3 cm höher |
|---|---|---|---|
| flach in der Platte, Mitte 6 cm vor der Napfmitte (beste flache Lage) | 1,48 / 78 % | 1,24 / 69 % | 0,90 / 42 % |
| flach, 13 cm vor der Napfmitte (vor dem Napf) | 0,93 / 46 % | 1,22 / 63 % | 0,54 / 13 % |
| Keil +15°, Fläche zur Katze | 1,23 / 62 % | 1,40 / 72 % | 0,66 / 26 % |
| Keil +30°, Fläche zur Katze | 1,76 / 80 % | 1,85 / 82 % | 0,88 / 42 % |
| Keil +45°, Fläche zur Katze | 2,66 / 91 % | 2,45 / 91 % | 1,19 / 59 % |
| Keil −30°, katzenseitige Kante oben | 1,77 / 81 % | 2,43 / 98 % | 1,01 / 51 % |
| Keil −45°, katzenseitige Kante oben | 2,72 / 93 % | 3,55 / 100 % | 1,44 / 78 % |

Keil: napfseitige Kante 1 cm vor dem Napfrand, die Antenne steigt also direkt vor dem Napf an.

Folgerungen:

- **30–45° lohnen sich** (Vorgabe 20.11.2026), 15° kaum. Der Gewinn kommt vor allem daher, dass die hohe Kante näher an den Nacken rückt, weniger aus der Feldrichtung.
- **Beide Kipprichtungen messen.** Im Modell liegen sie gleichauf, welche besser ist, hängt von der echten Kopfhaltung ab.
- Die **Nackenhöhe** verschiebt alles stärker als der Winkel. Genau das soll die Station an echten Katzen zeigen.
- **Ein Keil ist nötig, die Dicke spielt keine Rolle:** Bei 30° steht die hohe Kante 97 mm × sin 30° = 49 mm über der niedrigen, bei 45° sind es 69 mm. Das geht in keiner Spanplatte, auch nicht mit der dünnen Antenne. Die geringe Dicke von 1,8 mm macht dafür die flache Vergleichsmessung einfach: Eine 2 mm tiefe Nut reicht, die Antenne liegt bündig.

## Aufbau

```
 Seitenansicht, Keil +30° (Katze kommt von links)

                            Antenne unter dem Deckel
                          ╱
                        ╱ │
                      ╱   │ 49 mm (bei 45°: 69 mm)
                    ╱  ▫  │      ╭────Napf────╮      ┌─Box─┐
  ════════════════╧═══════╧══○═══╧════════════╧══════╧═════╧════ Platte
                  ▫ = Lesemodul im Keil    ○ = Passstift, 1 cm vor dem Napfrand
```

Lage auf der Platte, x in cm ab der Napfmitte, die Katze kommt von −x:

| Element | x | Bemerkung |
|---|---|---|
| Napf Ø 15 (Annahme) | −7,5 … +7,5 | im gedruckten Napfring |
| Kontur 0° | −10,9 … −1,2, Mitte −6 | liegt halb unter dem Napf, beste flache Lage im Modell |
| Keil 30° | −16,9 … −8,5 | hohe Kante 4,9 cm über der Platte |
| Keil 45° | −15,4 … −8,5 | hohe Kante 6,9 cm über der Platte |
| Passstifte des Keils | um −8,5, seitlich ±40 mm | innerhalb der Kontur 0°, treffen die Nut nicht |
| Elektronikbox | ab +10 | mindestens 20 cm von der Antenne |
| Skala | −30 … +10 | Striche je cm, Zahlen je 5 cm |

- **Grundplatte:** rohe Spanplatte, nicht melaminbeschichtet, Annahme 19 mm, ca. 400 × 250 mm. Gelasert wird nur der hintere Teil (Napf, Kontur, Keilplatz, ca. 320 × 250 mm), der passt ins Arbeitsfeld 385 × 325 mm. Kanten gefast, unten vier Filzgleiter oder Gummifüße. Holz ist für 134 kHz durchsichtig, Sperrholz ginge genauso.
- **Napf:** Keramik oder Kunststoff, **kein Edelstahl** (Metall verstimmt und schirmt). Ein gedruckter Napfring sitzt in einer gelaserten Kreisnut, damit die Katze den Napf nicht wegschiebt.
- **Kontur 0°** (Vergleich, entspricht der Bodenspule): Nut 2 mm tief nach der gemessenen Antenne, Mitte 6 cm vor der Napfmitte, dazu eine Zuleitungsnut zum Plattenrand. Darüber Klebeband oder ein 1 mm dünner gedruckter Deckel.
- **Keile 30° und 45°**, je ein Druckteil (optional 15° und 60° für die Kurve), hohl, PETG (für drinnen reicht PLA). Oben eine Tasche für die Antenne mit Klemmdeckel, das ist die „Abdeckung“, über die der Winkel genau stimmt. Unter dem Keil zwei Passstifte in zwei gebohrten Löchern an der napfseitigen Kante. So steht der Keil in beiden Richtungen (+ und −) reproduzierbar und rutscht nicht. Im Hohlraum sitzt das Lesemodul hinter der Antenne, die Originalzuleitung bleibt unverändert. Alle Kanten gerundet, kein Metall, standfest, auch wenn die Katze sich abstützt.
- **Elektronikbox** hinter dem Napf, mindestens 20 cm von der Antenne entfernt: ESP32 mit OLED, Akku, Schalter, Taster. Das Kabel zum Modul (4 Adern) läuft unter der Platte bzw. in einer gedruckten Abdeckleiste. **Kein Kabel darf für die Katze erreichbar sein.**

## Lasern mit CNCjs

CNCjs schickt nur G-Code an GRBL, die Kontur entsteht vorher. Zwei Wege:

1. **Skript im Repo (Vorschlag):** `cad/Teststation/laser.py` (nur Standardbibliothek) erzeugt aus denselben Maßen wie das Fusion-Skript den G-Code und eine SVG-Vorschau. Vorteile: exakte Maße aus einer Quelle, Z-Zustellung je Durchgang, Materialtest, keine Handarbeit in LightBurn. Die SVG lässt sich auch in LightBurn öffnen.
2. **LightBurn auf dem Mac**, wie bisher: SVG/DXF importieren, Ebenen anlegen, mit „Start From: Absolute Coords“ und Ursprung vorn rechts als G-Code speichern (Repo [`engraver`](https://github.com/JohnsonRepo/engraver), `docs/pi.md`, Abschnitt „LightBurn auf dem Mac“).

### Was im G-Code stehen muss (Konventionen des Engravers)

| Punkt | Wert | Warum |
|---|---|---|
| Einheiten, Koordinaten | `G21 G90 G54` | Bezug auf den Nullpunkt an der Anschlagecke |
| Lage | Platte an der Anschlagecke, alle Koordinaten X ≤ 0, Y ≥ 0 | sonst ALARM:2 / `error:15` beim Rahmen |
| Laser | `M4` (dynamisch), `S0`–`S1000`, `$32=1`, `$30=1000` | Leistung folgt der Geschwindigkeit, Laser im Stillstand aus |
| Fokus | Z0 = Fokus auf der Plattenoberfläche, per Autofokus. Plattendicke vorher einlernen | `engraver/docs/autofokus.md` |
| Tiefe | je Durchgang Z um die gemessene Tiefe absenken (z. B. `G0 Z-0.3`) | der Fokus wandert mit in die Nut |
| Ende | `M5`, `G0 Z0`, zurück zum Nullpunkt | |

### Ebenen

| Ebene | Inhalt | Leistung / Vorschub (Startwerte, ungeprüft) | Zeit (Schätzung) |
|---|---|---|---|
| 0 Materialtest | eigenes Reststück: Linien und 5 × 5-mm-Felder, Vorschub 100–800 mm/min × Leistung 60–100 % × 1/2/4 Durchgänge, daneben eingebrannte Nummern | Raster | ca. 10 min |
| 1 Markierung | Mittellinie, Napfkreis, Skala in cm ab Napfmitte, Keilumrisse, Bohrkreuze, Beschriftung | schnell, schwach (nur bräunen) | 5–10 min |
| 2 Führungsnuten | Kreisnut für den Napfring, ca. 1,2 mm breit (mehrere Linien nebeneinander), 1,5 mm tief | nach Materialtest | 10–20 min |
| 3 Kontur 0° | Nut für die Antenne, 2 mm tief, Breite nach Messung, dazu die Zuleitungsnut | nach Materialtest | 30–90 min |

Ebene 3 hängt an der Bauform der Antenne: Ist sie eine **hohle Drahtspule** (mit Band umwickelt), wird nur ein Ring von wenigen Millimetern Breite ausgeräumt, das ist machbar. Ist sie eine **volle Platte** 97 × 97 mm, müsste die ganze Fläche 2 mm tief weg, mit 4 W in Spanplatte viele Stunden. Dann besser nur einen flachen Rahmen lasern und die Antenne mit einem 1 mm dünnen Druckdeckel auf die Platte legen (elektrisch fast gleich: 2 mm Unterschied).

Bei jeder Nut gilt: Erst laufen die beiden Randlinien und geben saubere Kanten, dann wird dazwischen in Bahnen mit ca. 0,1–0,15 mm Abstand ausgeräumt. Die Tiefe je Durchgang kommt aus dem Materialtest (Messschieber, Tiefenmaß).

### Ablauf an der Maschine

1. Schalter an, CNCjs öffnen, **Homing**.
2. Platte an den Anschlag, mit Exzenter und Niederhalter spannen (Niederhalter außerhalb der Laserfläche).
3. **Autofokus** (Plattendicke vorher einlernen), damit ist Z0 auf der Oberfläche.
4. Datei hochladen, Makro **Rahmen**, Hand am Not-Aus, dann **Start**.
5. **Dabeibleiben**, Schutzbrille für 450 nm.

**Sicherheit:** Spanplatte enthält Leim. Beim Lasern entstehen Rauch und Formaldehyd, und die Platte kann glimmen. Nur rohe Platte (kein Melamin), Absaugung nach draußen oder gut lüften, Air Assist gegen Flammen, Feuerlöscher oder Wasser in Reichweite, nie unbeaufsichtigt.

## Elektronik und Verkabelung

Stufe 1: Ein Modul läuft dauernd, kein Schaltregler im Modulzweig (er kostet Reichweite, siehe Messung 12.11.2026).

```
 Akku 7,2 V ──S1──F1 (1 A)──┬──────────────────────────────► ZC-134 +5-9V
 (NP-F oder 2S 18650)       │
                            ├──R1 100 kΩ──┬──────────────────► GPIO 34 (Akkuspannung)
                            │             ├──R2 33 kΩ──GND
                            │             └──C3 100 nF──GND
                            │
                            └──U1 LM1117-5.0──D1 1N5819──────► ESP32 5V/VIN
                                  C1 10 µF ein, C2 10 µF aus

 GPIO 26 ──D2 BAT85 ►|── ZC-134 TXD          GPIO 26 ──R3 10 kΩ── 3V3
 GPIO 33 ──R4 220 Ω── Gate Q2 2N7000         Gate ──R5 100 kΩ── GND
                       Drain Q2 ── ZC-134 RXD (nur nach Messung, unten)
                       Source Q2 ── GND
 GPIO 27 ── Taster ── GND                    OLED: SDA 21, SCL 22 (auf dem Board)

 Akku −  ── ZC-134 GND ── U1 GND ── ESP32 GND   (ein gemeinsamer Massepunkt)
```

| Von | Nach | Hinweis |
|---|---|---|
| Akku + über S1 und F1 | ZC-134 `+5-9V` | direkt, ohne Regler. NP-F: 6,0–8,4 V, im Händlerbereich 5–9 V (ungeprüft) |
| Akku + | U1 LM1117-5.0 → D1 → ESP32 `5V` | linear. Kein 7805: Er braucht ca. 2 V mehr und fällt bei 6–7 V Akku aus. D1 trennt USB und Akku |
| ZC-134 `TXD` | GPIO 26 über D2 (Kathode an TXD) und 10 kΩ nach 3V3 | unabhängig vom TXD-Pegel ([README](../firmware/tischtest/README.md#verdrahtung)). Der ESP32 sieht 3,3 V bzw. ca. 0,3 V |
| ZC-134 `RXD` | Drain von Q2, Gate an GPIO 33 | nur, wenn die Nummer wiederholt kommen soll (unten). **Vorher den Ruhepegel an RXD messen**, bis dahin frei lassen |
| Akku + über 100 kΩ / 33 kΩ | GPIO 34 (ADC1, nur Eingang) | 8,4 V → 2,08 V. Akkustand für App und Display |
| Taster | GPIO 27 / GND | wie im Tischtest |
| ZC-134 `ANT1`, `ANT2` | Antenne | Originalzuleitung, nicht kürzen, sonst neu abstimmen |

**RXD und wiederholte Ausgabe:** Das Modul meldet eine Nummer bisher nur einmal je Annäherung (07.11.2026). Für die Auswertung wäre „wie lange war der Chip lesbar“ viel aussagekräftiger als „einmal gelesen“. Laut Händlerbild löst RXD bei Low eine neue Ausgabe aus. Die Firmware zieht RXD dann etwa dreimal pro Sekunde kurz auf Low und zählt die Lesungen je Besuch. Ob das so funktioniert, zeigt der erste Versuch.

**Stromverbrauch (Schätzung):** Modul ca. 120 mA (Händler, ungeprüft), ESP32 mit BLE 40–100 mA, zusammen ca. 0,2 A. Ein NP-F970 hält damit grob einen Tag, ein 9-V-Block nur wenige Stunden. Für tagelange Messungen gibt es zwei Wege: Netz über ein **lineares** Trafo-Netzteil (vorher gegen den Akku auf Reichweite prüfen) oder Stufe 2.

**Stufe 2 (optional):**

- **Anwesenheitssensor** VL53L0X (Laser-Entfernungsmesser, I2C 0x29, am Bus des OLED) auf der Box, Blick über den Fressplatz. Er zählt Besuche auch ohne Lesung, erst damit gibt es eine echte Lesequote. Zugleich kann er das Modul nur bei Anwesenheit einschalten.
- **Modul schaltbar:** Highside-Schalter wie Q1/Q1a in [10](10-schaltung.md) (AO3401A + 2N7000) an GPIO 32.
- **Zweites Modul** (zweiter ZC-134, UART an GPIO 16): zwei Aufbauten gleichzeitig vergleichen, z. B. flach und 45°, **abwechselnd senden** (ca. 300 ms, [06](06-testplan.md) Schritt 10). Die Antennen koppeln, wenn sie nah beieinander liegen, deshalb jede vorher allein abstimmen.

## Firmware `firmware/teststation`

Neues PlatformIO-Projekt, nutzt `lib/fdxb` aus dem Tischtest mit (`lib_extra_dirs`), kein kopierter Parser.

- **Dauerbetrieb** statt Lesefenster. Jede gültige Lesung erzeugt ein Ereignis: Zeit, Nummer, Aufbau.
- **Besuche:** Lesungen derselben Nummer mit weniger als 30 s Abstand ergeben einen Besuch (Beginn, Ende, Zahl der Lesungen, Aufbau). Mit Stufe 2 beginnt ein Besuch mit dem Sensor, auch ohne Lesung.
- **Speicher:** Ringpuffer im Flash (LittleFS), einige tausend Besuche. Er überlebt Akkuwechsel und Neustart.
- **Zeit:** Der ESP32 hat keine Uhr. Die App setzt beim Verbinden die Uhrzeit. Ereignisse vor dem ersten Stellen tragen die Zeit seit dem Start und werden umgerechnet, solange kein Neustart dazwischen lag.
- **Aufbau:** Die App setzt die aktuelle Konfiguration (Antenne, flach oder Keil, Winkel, Richtung, Lage). Jedes Ereignis trägt deren Nummer, damit die Auswertung später stimmt.
- **OLED:** letzte Nummer (Katzenname, falls bekannt), Besuche heute, BLE-Status, Akkuspannung.
- **BLE (NimBLE):** ein eigener Dienst mit drei Merkmalen. Jede Nachricht ist ein kurzes JSON-Objekt (unter 180 Byte), damit sie sich auch mit nRF Connect oder LightBlue lesen lässt, bevor die App fertig ist.

| Merkmal | Art | Inhalt |
|---|---|---|
| `status` | lesen, melden | Firmware, Akku in mV, Laufzeit, Zeit gestellt ja/nein, Aufbau, Zahl der gespeicherten Besuche, Modul an/aus |
| `daten` | melden | `{"t":"lesung","nr":"276098100123456","z":…,"a":3}` live, `{"t":"besuch","n":57,"nr":…,"von":…,"bis":…,"lesungen":14,"a":3}`, beim Abruf des Verlaufs am Schluss `{"t":"ende"}` |
| `befehl` | schreiben | `{"zeit":…}`, `{"aufbau":{…}}`, `{"verlauf_ab":120}`, `{"loeschen":true}`, `{"modul":"ein"}`, `{"test":true}` |

- **Tests:** Besuchslogik und JSON-Ausgabe als native Unit-Tests wie beim Parser (`pio test -e native`). Den Selbsttest mit der Brücke D25–D26 aus dem Tischtest übernehmen.
- Über USB weiter das Rohprotokoll, aber **gemessen wird ohne USB**: Ein Laptop am Netzteil stört wie das Labornetzteil.

## iOS-App

SwiftUI und CoreBluetooth, Daten in SwiftData. Mindestens iOS 17 (Vorschlag).

| Ansicht | Inhalt |
|---|---|
| Verbinden | Suche nach der Station, Verbindung merken, automatisch neu verbinden |
| Live | letzte Nummer groß, Katzenname, Land (276 = Deutschland, 9xx = Hersteller, 999 = Testchip), Punkt bei laufender Lesung, Akku |
| Verlauf | Besuche nach Tag, Filter nach Katze und Aufbau. Beim Verbinden holt die App automatisch alles Neue |
| Katzen | Nummer einer Katze zuordnen (Name, Foto). Unbekannte Nummern fallen auf |
| Aufbau | aktuelle Konfiguration wählen, wird an die Station geschickt. Liste aller Aufbauten mit Zeitraum |
| Auswertung | je Aufbau und Katze: Besuche, Besuche mit Lesung (mit Sensor), Lesungen je Besuch, Lesedauer |
| Export | CSV über das Teilen-Menü, für [06](06-testplan.md) |

Aufbau im Code: ein `@Observable`-Objekt für BLE (Suche, Verbindung, Merkmale, Warteschlange für Befehle), dazu Codable-Typen passend zu den JSON-Nachrichten, SwiftData-Modelle `Katze`, `Besuch`, `Aufbau`. `NSBluetoothAlwaysUsageDescription` in der Info.plist. Hintergrundbetrieb ist nicht nötig, die Station speichert selbst.

## Messablauf

1. **Stabtest je Aufbau** (objektiv, schnell): Testchip am Holzstab in Fressposition, 9, 12 und 15 cm hoch, 8 und 15 cm vor der Napfmitte, längs, 0° und 30° geneigt. Ergebnis in [06](06-testplan.md).
2. **Katzen:** Nummern vorher aus dem Heimtierausweis notieren. Liest die Station eine Nummer, mit dem Ausweis vergleichen.
3. **Je Aufbau mindestens 3 Tage oder 15 Mahlzeiten je Katze**, Reihenfolge: 0° (Kontur), +30°, +45°, −30°, −45°. Ohne Sensor notieren, wann die Katzen gefressen haben (oder kurz beobachten), sonst fehlt die Zahl der Besuche ohne Lesung.
4. **Auswertung:** Lesequote und Lesedauer je Aufbau. Weicht das vom Modell ab, die Nackenzone in `sim/` anpassen ([05](05-antenne.md), Arbeitsregel). Für die Kastenfalle folgt daraus, ob die Bodenspule trägt und ob eine schräge Antenne am Napf besser wäre.

## Umsetzung

| # | Schritt | Wer | hängt ab von |
|---|---|---|---|
| 0 | Rückfragen klären, Antenne vermessen, Freifeld-Reichweite mit Akku messen, `teststation.py --reichweite` | du | – |
| 1 | `cad/Teststation/laser.py`: Materialtest, Grundplatte (G-Code und SVG) | Claude | 0 |
| 2 | Materialtest lasern, Tiefe je Durchgang messen, Werte eintragen, Grundplatte lasern, Löcher bohren | du | 1 |
| 3 | `cad/Teststation/Teststation.py` (Fusion): Keile 30/45°, Antennendeckel, Napfring, Elektronikbox, Kabelabdeckung; Maße aus einer Quelle mit `laser.py` | Claude | 0 |
| 4 | Drucken, Antenne einsetzen, nachstimmen, falls nötig | du | 3 |
| 5 | Elektronik auf dem Steckbrett, TXD- und RXD-Pegel messen, dann Lochraster | du | – |
| 6 | `firmware/teststation` mit BLE und Verlauf, Unit-Tests | Claude | 5 (Pins) |
| 7 | iOS-App, Projekt im Repo unter `ios/` | Claude, Bauen in Xcode: du | 6 (Protokoll) |
| 8 | Stabtest, dann Messung mit den Katzen, Eintrag in 06 | du | 2, 4, 6 |

Schritte 1/3, 5 und 6/7 laufen parallel. Firmware und App lassen sich am Tisch mit dem Testchip prüfen, bevor die Platte fertig ist.

## Rückfragen

**Blockierend:**

1. **Reichweite:** Hast du seit dem 12.11. mit dem 9-V-Block eine Freifeld-Reichweite gemessen (Zahl in cm, welcher Chip)?
2. **Antenne:** Ist sie eine hohle Drahtspule oder eine volle Platte? Außenmaß, Innenmaß bzw. Breite des Wickels, Länge der Zuleitung? Davon hängt Ebene 3 ab.
3. **Laser:** Hat der Engraver schon gelasert (Inbetriebnahme bis „Laser“)? Gibt es Air Assist und eine Absaugung?
4. **Napf:** Durchmesser, Höhe, Material? Darf direkt vor dem Napf ein 5–7 cm hoher Keil stehen (Keile 30/45° in beide Richtungen)?

**Mit Vorschlag, bitte bestätigen oder ändern:**

5. G-Code direkt aus einem Skript im Repo (Vorschlag) oder lieber LightBurn mit SVG/DXF aus dem Skript?
6. Platte: rohe Spanplatte 19 mm, ca. 400 × 250 mm? Was hast du da?
7. Strom: Steckdose am Futterplatz? Wie lange soll die Station allein laufen? NP-F-Akku schon da, sonst 2S 18650?
8. ESP32: das ideaspark-Board vom Prüfstand (Vorschlag) oder schon das NULA ESP32-S3?
9. Anwesenheitssensor (VL53L0X) gleich mit einplanen, damit die App eine echte Lesequote zeigt?
10. Katzen: wie viele, Nummern bekannt? Weißt du, wo der Chip sitzt (Tierarzt)?
11. App: iOS 17 als Minimum? Projekt per XcodeGen im Repo, oder legst du das Xcode-Projekt an und ich liefere die Quellen? Nur für dich oder später auch für den Verein (TestFlight)?
