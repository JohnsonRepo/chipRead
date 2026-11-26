# Teststation-Firmware

Liest das Lesemodul ZC-134 im Dauerbetrieb, fasst die Lesungen zu Besuchen zusammen, speichert sie im Flash und gibt sie per Bluetooth LE an die iPhone-App ([`ios/`](../../ios/README.md)). Plan, Aufbau und Messablauf: [`docs/11`](../../docs/11-teststation-napf.md).

Board: das ideaspark-ESP32 mit 0,96"-OLED vom Prüfstand. Der Parser `lib/fdxb` kommt aus dem [Tischtest](../tischtest/README.md) und ist dort am echten Modul geprüft.

Optional ein **Entfernungssensor VL53L0X** (Napfstation, [`docs/12`](../../docs/12-napfstation.md)): Er erkennt Besuche am Napf auch ohne Chiplesung und ordnet ihnen die Lesungen zu. Ohne Sensor läuft alles wie bisher.

## Verkabelung

Schaltplan: [`hardware/schaltplan_napfstation.svg`](../../hardware/schaltplan_napfstation.svg) (Variante A, Variante B und die Option RXD, erzeugt mit `hardware/schaltplan_napfstation.py`).

**Ein Akku, ein Schalter (Stand 26.11.2026):** NP-F750 mit Akkuplatte. Ihr **8-V-Ausgang** geht über eine Sicherung 0,5 A und den **Hauptschalter S1**, der die ganze Station schaltet. Dahinter teilt sich die Leitung: direkt ans Modul, ohne Wandler (die Akkuspannung 6,0–8,4 V liegt im Bereich 5–9 V des Moduls), und über den Linearregler **U5** (5 V) und die Diode **D2** an den 5-V-Pin des ESP32. Den USB-Ausgang des Akkus nicht nutzen: Er ist ein Schaltwandler, und der ESP32 hinge nicht an S1. Der USB-Anschluss des ESP32 bleibt fürs Flashen und die Konsole. Den **12-V-Ausgang nie ans Modul** (höchstens 9 V). Keinen Step-up-Wandler einbauen, seine Störungen kosten Reichweite. Vorher prüfen, ob am 8-V-Ausgang die Akkuspannung direkt anliegt (voll ca. 8,2–8,4 V, sie sinkt mit der Ladung), und die Reichweite gegen den eigenen 9-V-Akku messen ([`docs/06`](../../docs/06-testplan.md#napf--und-teststation-versorgung)). Bisherige Lösung und nötig für Variante B: zwei getrennte Akkus, das Modul allein am 9-V-Akku; ein Schalter für beide ist dann zweipolig (ein Pol je Akku). Akku, U5, ESP32 und Kabel so weit wie möglich von der Antenne weg.

**Regler U5** (5 V für den ESP32): ein Linearregler mit kleiner Dropout-Spannung, z. B. **LM2940CT-5.0** (TO-220) mit C1 0,47 µF (Keramik) am Eingang und C2 22 µF (Elko, ab 10 V) am Ausgang, beide direkt an U5. Oder ein fertiges **AMS1117-5.0-Modul** (Kondensatoren drauf, Dropout ca. 1,1 V: Es regelt bis ca. 6,2 V Akkuspannung, darunter reicht die Spannung dem ESP32 trotzdem). Kein Schaltregler-Modul (LM2596, MP1584 und ähnliche), kein Step-up. Ein 7805 nur zur Not: Er braucht ca. 2 V mehr am Eingang und fällt gegen Ende der Ladung aus der Regelung. U5 setzt ca. 0,3–0,4 W in Wärme um (8,4 V auf 5 V bei ca. 0,1 A), er wird warm, ein Kühlkörper ist nicht nötig.

**D2 1N5819** zwischen U5 und dem 5-V-Pin des ESP32, Ring (Kathode) zum ESP32. Am ESP32 kommen ca. 4,7 V an, das reicht seinem Regler. Ohne D2 würde der Mac beim Flashen über USB auch U5 und das Lesemodul speisen.

**Variante A, gemeinsame Masse** (Standard, wie am Prüfstand):

| Lesemodul ZC-134 | nach | Hinweis |
|---|---|---|
| +5-9V | 8-V-Ausgang der NP-F-Platte + über Sicherung 0,5 A und Hauptschalter S1 (oder eigener 9-V-Akku) | kein Regler, nie der 12-V-Ausgang |
| GND | 8-V-Ausgang − **und** ESP32 GND, kurze Leitung | gemeinsame Masse, sonst kommt kein Signal an |
| TXD | BAT85: Kathode an TXD, Anode an GPIO 26. Dazu 10 kΩ von GPIO 26 nach 3V3 | pegelunabhängig, der ESP32 sieht 3,3 V bzw. ca. 0,3 V |
| RXD | frei | siehe unten |
| ANT1, ANT2 | Antenne | Originalzuleitung, Polung egal |

| ESP32 | nach |
|---|---|
| 5V (Aufdruck 5V oder VIN) | U5 OUT über D2 1N5819 (Ring zum ESP32). Für die Messung „Modul allein“ hier abziehen |
| GND | 8 V − der Akkuplatte (auch GND von U5), kurze Leitung zum GND des Moduls |
| USB | nur zum Flashen und für die Konsole (Mac), die Station darf dabei an oder aus sein |
| GPIO 25 | über R6 1 kΩ an GPIO 26 (Selbsttest-Brücke, siehe [Bedienung](#bedienung)) |
| GPIO 27 | optional: Taster S2 nach GND (kurz: Anzeige wechseln, beim Einschalten halten: Selbsttest). Ohne Taster offen lassen, der interne Pull-up hält den Pin auf High |
| GPIO 21 / 22 | OLED (auf dem Board) |

**VL53L0X** (optional) am selben I²C-Bus wie das OLED, Adresse 0x29:

| VL53L0X | nach | Hinweis |
|---|---|---|
| VIN (auf der HW-843 „UCC“) | ESP32 3V3 | die üblichen Platinen haben einen eigenen Regler, 3,3 V gehen bei allen |
| GND | ESP32 GND | |
| SDA | GPIO 21 | parallel zum OLED |
| SCL | GPIO 22 | parallel zum OLED |
| XSHUT, GPIO1 | frei | XSHUT kann an einen GPIO, dann `TOF_XSHUT_PIN` in `src/config.h` setzen |

Die Leitungen kurz halten (unter ca. 30 cm) und nicht dicht an der Antenne entlang führen.

**Variante B, ohne gemeinsame Masse:** Falls die Reichweite sinkt, sobald der ESP32 angeschlossen ist (Vergleich mit der Lese-LED am Modul allein). Geht nur mit zwei getrennten Akkus, ein gemeinsamer Akku verbindet die Massen immer.

| PC817 | nach |
|---|---|
| Pin 1 (Anode) | über 1 kΩ an TXD des Moduls |
| Pin 2 (Kathode) | GND des Moduls |
| Pin 4 (Kollektor) | GPIO 26, dazu 4,7 kΩ nach 3V3 |
| Pin 3 (Emitter) | GND des ESP32 |

Dann in `src/config.h` `MODUL_RX_INVERTIERT = true` setzen. Prüfsummenfehler: 4,7 kΩ auf 2,2 kΩ verkleinern. Fällt TXD mit dem Optokoppler unter ca. 3 V, 1 kΩ auf 2,2 kΩ erhöhen.

**RXD (wiederholte Ausgabe):** Das Modul meldet eine Nummer nur einmal je Annäherung. Laut Händler gibt es sie erneut aus, wenn RXD kurz auf Low geht. Erst den Ruhepegel an RXD messen. Dann Variante A über einen 2N7000 (Drain an RXD, Source an GND, Gate über 220 Ω an GPIO 33, 100 kΩ von Gate nach GND), Variante B über einen zweiten PC817. In `config.h` `RXD_PIN = 33`. Die Firmware zieht RXD dann etwa dreimal pro Sekunde für 50 ms auf Low.

## Flashen

Im Ordner `firmware/teststation`:

```bash
pio run -e esp32 -t upload
```

```bash
pio device monitor -e esp32
```

```bash
pio test -e native
```

Die Tests prüfen Besuchslogik, Sensorbesuche und Nachrichten ohne Hardware.

## Bedienung

- **S1 einschalten** genügt: Modul und ESP32 starten zusammen, das Modul liest dauernd, die Station speichert jeden Besuch. Wer mitten in einem Besuch ausschaltet, verliert diesen einen Besuch (siehe [Besuche](#besuche)).
- **OLED:** oben `BLE` (App verbunden), `UHR` (Uhr gestellt), `A3` (Aufbau 3), rechts die Zahl der Besuche seit dem Start. Darunter die letzte Nummer: Land, dann zweimal 6 Ziffern, unten die Lesungen im Besuch und wie lange die letzte her ist. Der **Punkt** rechts oben leuchtet, solange der Chip gelesen wird.
- **Taster kurz** (falls S2 eingebaut ist): Übersicht (Aufbau, Besuche, Lesungen, Prüfsummenfehler) und zurück. Dieselben Zahlen zeigt die App unter „Station“.
- **Selbsttest** (prüft die ESP32-Seite: Empfang an GPIO 26, Parser, Besuch, BLE-Meldung):
  - **Starten:** in der App (Live, Menü ⋯ → Selbsttest), mit `test` in der Konsole oder, falls S2 eingebaut ist, beim Einschalten den Taster halten. Der Taster ist also nicht nötig (Stand 25.11.2026).
  - **Brücke:** GPIO 25 über R6 (1 kΩ) an GPIO 26. In Variante A darf sie fest bleiben, dann geht der Test bei geschlossener Box: Modul eingeschaltet, kein Chip an der Antenne, Modul-TXD bleibt angeschlossen. Die Diode sperrt, solange das Modul nichts sendet. Low an GPIO 26 ist dann ca. 0,3 V (R6 gegen R1 10 kΩ). Sendet das Modul doch, begrenzt R6 den Strom auf ca. 3 mA und der Test schlägt fehl. Ist das Modul aus, ist der Pegel an GPIO 26 unbestimmt. Variante B: wie bisher ein Draht als Brücke, nur zum Test, Modul-TXD abziehen (R6 gegen R3 = 2,2 kΩ ergäbe kein sicheres Low).
  - **Ergebnis:** `TEST OK` auf dem OLED. In der App erscheint der Testchip 999 000000123456 als letzte Lesung. Bleibt er aus, ist der Test fehlgeschlagen. Den Grund zeigen nur OLED und Konsole: `TEST: BRÜCKE?` heißt, GPIO 26 folgt GPIO 25 nicht; `TEST: UART` heißt, der Pegel stimmt, aber keine Nummer kam an.
  - Der Testchip landet als Besuch im Verlauf und zählt in der Auswertung des aktuellen Aufbaus mit.
  - Ob Antenne und Modul lesen, zeigt nur ein echter Transponder am Napf.
- **USB-Konsole** (115200 Baud): `status`, `test`, `zeit <unix>`, `aufbau <n> [name]`, `verlauf`, `loeschen`. Für den Sensor: `tof` (Zustand), `tof <mm>` (Schwelle), `tof roh` (jeden Messwert ausgeben, nochmal = aus), `tofverlauf`.
- **Mit VL53L0X:** unten rechts der letzte Messwert (`T  87` in mm, `T  --` = nichts im Sichtfeld). Das **Quadrat** rechts oben leuchtet, solange laut Sensor eine Katze am Napf ist. In der Übersicht `ToF-Bes.` = Sensorbesuche seit dem Start, `ToF fehlt` = kein Sensor gefunden.

## Besuche

Lesungen derselben Nummer mit weniger als 30 s Abstand ergeben einen Besuch. Er endet 30 s nach der letzten Lesung, beim Wechsel des Aufbaus oder wenn mehr als 4 Katzen gleichzeitig offen sind (dann der älteste). Erst dann steht er im Flash (36 Byte, bis zu 4000 Besuche, danach fällt die ältere Hälfte weg). Fällt der Strom während eines Besuchs aus, fehlt dieser eine Besuch.

Die Station hat keine Uhr. Sie zählt die Starts und die Sekunden seit dem Start. Stellt die App die Uhr, merkt sich die Station die Unix-Zeit dieses Starts (für die letzten 16 Starts). Besuche aus Starts ohne gestellte Uhr haben `von` = 0, die App zeigt sie dann mit der Startnummer.

## Entfernungssensor (VL53L0X)

Der Sensor misst 10-mal pro Sekunde (Dauermessung, 33 ms Messzeit). Werte über 2 m (oder ohne Ziel) gelten als „nichts im Sichtfeld“.

- **Nah:** näher als die **Schwelle** (Start 200 mm, mit `tof <mm>` oder `{"tof_schwelle":…}` ändern, bleibt nach dem Neustart). Mit 30 mm Hysterese, damit es an der Schwelle nicht flackert.
- **Sensorbesuch:** beginnt, wenn 0,3 s lang etwas nah ist (einzelne Ausreißer zählen nicht), und endet 30 s nach dem letzten nahen Wert, wie die Chipbesuche. Kurz den Kopf heben teilt den Besuch also nicht.
- **Lesungen zuordnen:** Jede Chiplesung während eines Sensorbesuchs und bis 5 s vor seinem Beginn gehört dazu. Gespeichert werden die erste Nummer, die Zahl der Lesungen und ob mehrere Nummern dabei waren. **Ein Sensorbesuch ohne Nummer ist ein Besuch ohne Lesung.**
- Dazu die Zeit im Sichtfeld (ungefähr, auf die Sekunde) und der kleinste Abstand.
- Die Sensorbesuche stehen in einer eigenen Datei (40 Byte, bis zu 4000) mit eigenen IDs. `loeschen` löscht beide Verläufe.
- Fehlt der Sensor beim Start oder antwortet er nicht mehr, sucht die Station ihn alle 30 s erneut.

Schwelle finden: `tof roh` einschalten, Hand oder Stofftier über und vor den Napf halten, Werte ablesen. Ohne Katze sollte nichts unter der Schwelle liegen. Sieht der Sensor den Napfrand (konstanter kleiner Wert), sitzt er zu tief.

## Protokoll (BLE)

Name `ChipRead-Station`. Ein Dienst, drei Merkmale, Nachrichten als JSON unter 180 Byte (iOS handelt eine MTU von 185 aus).

| Merkmal | UUID | Art |
|---|---|---|
| Dienst | `b6b03b2d-402c-4c0c-a0c9-38d733c83e7b` | |
| `status` | `148f17e8-d497-4443-a4c0-b0036cddd692` | lesen, melden (alle 5 s und nach jedem Befehl) |
| `daten` | `25642039-a4f5-4db8-a1ef-b5861746d1b4` | melden |
| `befehl` | `a41a8f1c-7584-47b4-bdbf-c1bf6d4436d3` | schreiben (mit Antwort) |

Von der Station:

```json
{"t":"status","fw":"1.1","up":812,"uhr":1,"boot":3,"a":2,"name":"Keil +45","bes":57,"next":61,"les":930,"err":0,"offen":1}
{"t":"lesung","nr":"276098100123456","zeit":1763650012,"s":812,"boot":3,"a":2,"id":60,"n":5}
{"t":"besuch","id":57,"nr":"276098100123456","von":1763650100,"bis":1763650142,"vs":100,"bs":142,"boot":3,"n":14,"a":2,"offen":0}
{"t":"ende","next":61}
{"t":"tof","mm":87,"nah":1,"ok":1,"id":12,"tb":40,"sw":200}
{"t":"tbes","id":12,"von":1763650100,"bis":1763650160,"vs":100,"bs":160,"boot":3,"a":2,"ns":41,"mm":35,"n":7,"nr":"276098100123456","mehr":0}
{"t":"tende","next":13}
```

| Feld | Bedeutung |
|---|---|
| `up`, `s` | Sekunden seit dem Start |
| `uhr` | 1 = Uhr gestellt |
| `boot` | Nummer des Starts |
| `a`, `name` | Aufbau (Nummer und Kurzname, von der App gesetzt) |
| `bes` | gespeicherte Besuche, `next` = nächste Besuchs-ID |
| `les`, `err` | Lesungen und Prüfsummenfehler seit dem Start |
| `zeit`, `von`, `bis` | Unix-Zeit, 0 = Uhr für diesen Start unbekannt |
| `vs`, `bs` | Beginn und Ende in Sekunden seit dem Start |
| `id`, `n` | Besuchs-ID und Zahl der Lesungen im Besuch |
| `offen` | 1 = Besuch läuft noch (nur in Live-Meldungen) |
| `tof`: `mm`, `nah`, `ok` | letzter Messwert (−1 = nichts im Sichtfeld oder kein Sensor), Katze am Napf, Sensor gefunden |
| `tof`: `id`, `tb`, `sw` | laufender Sensorbesuch (0 = keiner), gespeicherte Sensorbesuche, Schwelle in mm |
| `tbes`: `ns`, `mm` | Sekunden im Sichtfeld, kleinster Abstand in mm (−1 = keiner) |
| `tbes`: `n`, `nr`, `mehr` | Chiplesungen im Sensorbesuch, erste Nummer (`""` = **ohne Lesung**), 1 = mehrere Nummern |

Eine `lesung` kommt bei jeder Lesung, ein `besuch` mit `offen: 0`, wenn ein Besuch endet. Auf `verlauf_ab` schickt die Station alle gespeicherten Besuche ab dieser ID als `besuch` und zum Schluss `ende`.

Mit Sensor: `tof` alle 0,5 s, solange die App verbunden ist, und sofort bei jedem Wechsel von nah zu fern. `tbes`, wenn ein Sensorbesuch endet. Auf `tof_verlauf_ab` schickt die Station die gespeicherten Sensorbesuche ab dieser ID und zum Schluss `tende`. Seit Firmware 1.1; ältere Apps ignorieren die neuen Nachrichten.

An die Station (Merkmal `befehl`):

```json
{"zeit":1763650000}
{"aufbau":2,"name":"Keil +45"}
{"verlauf_ab":0}
{"loeschen":true}
{"test":true}
{"status":true}
{"tof_schwelle":180}
{"tof_verlauf_ab":0}
```

Mit nRF Connect oder LightBlue lässt sich das ohne App prüfen: verbinden, `daten` und `status` abonnieren, Befehle als UTF-8-Text schreiben.

## Ungeprüft

- RXD-Verhalten des ZC-134 (Händlerangabe).
- Reichweite mit angeschlossenem ESP32 und NP-F (Variante A gegen B).
- NimBLE-Arduino 1.4.2 mit iOS 17: gebaut, noch nicht am iPhone getestet.
- VL53L0X (Bibliothek pololu/VL53L0X 1.3.1): gebaut und die Besuchslogik getestet, noch nicht am Sensor. Die App zeigt die Sensorwerte seit 24.11.2026, ihre Oberfläche ist noch nicht in Xcode gebaut.
