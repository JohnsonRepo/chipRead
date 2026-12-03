# Teststation-Firmware

Liest das Lesemodul ZC-134 im Dauerbetrieb, fasst die Lesungen zu Besuchen zusammen, speichert sie im Flash und gibt sie per Bluetooth LE an die iPhone-App ([`ios/`](../../ios/README.md)). Plan, Aufbau und Messablauf: [`docs/11`](../../docs/11-teststation-napf.md).

Board: das ideaspark-ESP32 mit 0,96"-OLED vom Prüfstand. Der Parser `lib/fdxb` kommt aus dem [Tischtest](../tischtest/README.md) und ist dort am echten Modul geprüft.

Optional ein **Entfernungssensor VL53L0X** (Napfstation, [`docs/12`](../../docs/12-napfstation.md)): Er erkennt Besuche am Napf auch ohne Chiplesung und ordnet ihnen die Lesungen zu. Ohne Sensor läuft alles wie bisher.

## Verkabelung

Schaltplan: [`hardware/schaltplan_napfstation.svg`](../../hardware/schaltplan_napfstation.svg) (Variante A, Variante B und die Option RXD, erzeugt mit `hardware/schaltplan_napfstation.py`).

**Ein Akku, ein Schalter (Stand 26.11.2026):** NP-F750 mit Akkuplatte. Ihr **8-V-Ausgang** geht über eine Sicherung 0,5 A und S1a direkt ans Modul, ohne Wandler: Die Akkuspannung (6,0–8,4 V) liegt im Bereich 5–9 V des Moduls. Der **USB-Ausgang** versorgt den ESP32, die rote Ader (+5 V) des USB-Kabels läuft über S1b. **S1 ist zweipolig** (S1a und S1b, ein Schalter Ein/Aus) und schaltet so Modul und ESP32 zusammen. Den **12-V-Ausgang nie ans Modul** (höchstens 9 V). Keinen Step-up-Wandler einbauen, seine Störungen kosten Reichweite. Vorher prüfen, ob am 8-V-Ausgang die Akkuspannung direkt anliegt (voll ca. 8,2–8,4 V, sie sinkt mit der Ladung), und die Reichweite gegen den eigenen 9-V-Akku messen ([`docs/06`](../../docs/06-testplan.md#napf--und-teststation-versorgung)). Bisherige Lösung und nötig für Variante B: zwei getrennte Akkus, das Modul allein am 9-V-Akku, dann je Akku ein Pol von S1. Akku, ESP32 und Kabel so weit wie möglich von der Antenne weg.

**USB-Kabel mit S1b:** Den Mantel in der Mitte vorsichtig öffnen, nur die rote Ader (+5 V) durchtrennen, beide Enden an S1b löten und mit Schrumpfschlauch isolieren. Schwarz (GND) und die Datenadern bleiben ganz. Haben die Adern andere Farben, die +5-V-Ader mit dem Multimeter suchen (5 V gegen Masse, Kabel am Akku). Als S1 passt jeder kleine Schalter „2-polig Ein/Aus“ (DPST, oder DPDT mit je einem Kontakt), Strom unter 0,5 A. Zum Flashen und für die Konsole das Kabel am ESP32 abziehen und den Mac anstecken.

**Variante A, gemeinsame Masse** (Standard, wie am Prüfstand):

| Lesemodul ZC-134 | nach | Hinweis |
|---|---|---|
| +5-9V | 8-V-Ausgang der NP-F-Platte + über Sicherung 0,5 A und S1a (oder eigener 9-V-Akku) | kein Regler, nie der 12-V-Ausgang |
| GND | 8-V-Ausgang − **und** ESP32 GND, kurze Leitung | gemeinsame Masse, sonst kommt kein Signal an |
| TXD | BAT85: Kathode an TXD, Anode an GPIO 26. Dazu 10 kΩ von GPIO 26 an den 3V3-Pin des ESP32 (seine eigene 3,3 V, keine andere Quelle) | pegelunabhängig, der ESP32 sieht 3,3 V bzw. ca. 0,3 V |
| RXD | frei | siehe unten |
| ANT1, ANT2 | Antenne | Originalzuleitung, Polung egal |

| ESP32 | nach |
|---|---|
| USB | USB-Ausgang des NP-F750, die rote Ader (+5 V) über S1b. Für die Messung „Modul allein“ abziehen, zum Flashen den Mac anstecken |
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

**RXD (wiederholte Ausgabe):** Das Modul meldet eine Nummer nur einmal je Annäherung. Laut Händler gibt es sie erneut aus, wenn RXD kurz auf Low geht. Erst den Ruhepegel an RXD messen. Dann Variante A über einen kleinen NPN-Transistor, gewählt ist der 2N3904 (03.12.2026, BC337 o. ä. geht auch) (Kollektor an RXD, Emitter an GND, Basis über 4,7 kΩ an GPIO 33, 100 kΩ von der Basis nach GND), oder über einen 2N7000 (Drain an RXD, Source an GND, Gate über 220 Ω an GPIO 33, 100 kΩ von Gate nach GND). Variante B über einen zweiten PC817. Die Pinbelegung im TO-92-Gehäuse ist je Typ verschieden (flache Seite vorn, Beine unten, von links): 2N3904, 2N2222 (meist), S8050 E-B-C, BC337 C-B-E, C1815 E-C-B. Im Zweifel mit dem Diodentest des Multimeters prüfen: rote Spitze an der Basis, gegen Emitter und Kollektor je ca. 0,6–0,7 V, gegen den Emitter ein paar mV mehr. PNP-Typen (2N3906, BC327, S8550, A1015, 2N2907) passen hier nicht. In `config.h` `RXD_PIN = 33`. Die Firmware zieht RXD dann etwa dreimal pro Sekunde für 50 ms auf Low.

## Flashen

**Einmal per USB vom Mac**, danach läuft die Station allein am Akku. Spätere Updates gehen auch [über WLAN](#update-über-wlan) (ab Firmware 1.3, die selbst noch per USB drauf muss). Bricht das Hochladen per USB nach „Uploading stub“ mit `termios.error: (22, 'Invalid argument')` ab (27.11.2026), mit 115200 statt 460800 Baud flashen: in `platformio.ini` unter `[env:esp32]` vorübergehend `upload_speed = 115200` eintragen. Ablauf per USB:

1. PlatformIO installieren (`brew install platformio` oder die Erweiterung für VS Code). Der erste Build lädt Toolchain und Bibliotheken aus dem Netz, das dauert einige Minuten.
2. Vorher in `src/config.h` prüfen: `MODUL_RX_INVERTIERT = false` (Variante A), `RXD_PIN = -1`, solange Q1 für RXD nicht eingebaut ist.
3. Das USB-Kabel vom Akku (mit S1b) am ESP32 abziehen und das Kabel vom Mac anstecken. Das ideaspark-Board hat einen CH340, aktuelles macOS erkennt ihn ohne Treiber (`/dev/cu.usbserial-…`). Sonst den CH34x-Treiber von WCH installieren.
4. Hochladen (Befehl unten). Bricht es mit „Failed to connect … waiting for packet header“ ab: beim nächsten Versuch die Taste BOOT halten, bis „Writing …“ erscheint.
5. Im seriellen Log muss „ChipRead Teststation“ erscheinen. Beim ersten Start formatiert die Firmware den Flash für die Besuche (LittleFS), das dauert ein paar Sekunden. Spätere Updates löschen die gespeicherten Besuche nicht.
6. Mac abziehen, Akku-Kabel wieder anstecken, S1 ein. Die App stellt beim Verbinden die Uhr.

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

### Update über WLAN

Ab Firmware 1.3 lässt sich die Station ohne USB-Kabel aktualisieren. Das WLAN ist normalerweise **aus** und nur an, solange ein Update-Fenster offen ist.

1. **Einmal einrichten** (per USB, kein serieller Monitor offen), im Ordner `firmware/teststation`:

```bash
/opt/homebrew/opt/platformio/libexec/bin/python tools/wlan_einrichten.py
```

   Das Skript fragt WLAN-Name und Passwort ab (das Passwort verdeckt) und schickt beides an die Station. Es steht dann nur im NVS des ESP32, nicht im Repo und nicht in der Shell-History, und bleibt bei Updates erhalten. Von Hand geht es auch im Monitor (`pio device monitor -e esp32`, Echo ist an): `wlan name <SSID>`, `wlan passwort <Passwort>`. `wlan` zeigt den Stand (das Passwort nie), `wlan loeschen` löscht beides.
2. **Am Mac die Firmware bereitstellen**, im Ordner `firmware/teststation` (`--bauen` baut vorher mit `pio run -e esp32`):

```bash
python3 tools/update_server.py --bauen
```

   Das Skript (nur Standardbibliothek) startet einen kleinen HTTP-Server mit `/firmware.bin` und meldet ihn per Bonjour als `_chipread-update._tcp` an. Es zeigt Größe, Bauzeit und MD5 der Firmware und beendet sich, sobald die Station sie geladen hat.
3. **Fenster öffnen:** in der App Live › ⋯ › **Update über WLAN** (oder `update` in der Konsole). Die Station verbindet sich mit dem WLAN (manchmal erst im zweiten Versuch nach 15 s), die App zeigt „Bereit“ mit der IP, das OLED `WLAN 192.168.…`. Sie sucht alle 5 s nach dem Mac, lädt die Firmware (ca. 20 s), prüft die MD5-Prüfsumme, sichert offene Besuche und startet neu. Gespeicherte Besuche und Einstellungen bleiben. Die Reihenfolge von Schritt 2 und 3 ist egal. Ohne Update schließt das Fenster nach **5 min**, dann ist das WLAN wieder aus. Nochmal tippen verlängert es.

Getestet 27.11.2026: zweimal hintereinander gelungen, je 1,16 MB in 20 s über den devolo-Adapter. Beim Start zeigt die Konsole `läuft aus app0` bzw. `app1`, nach jedem Update wechselt das. Mac und Station müssen im selben Netz sein, der Mac darf per Kabel am Router hängen.

- Ein Passwort für das Update gibt es nicht. Schutz ist, dass das Fenster nur auf Befehl über Bluetooth oder USB aufgeht und nach 5 min schließt. Die Station prüft die MD5-Prüfsumme, eine kaputte Übertragung wird nie gestartet.
- Bricht der Download ab, bleibt die bisherige Firmware, das Fenster bleibt offen und die Station versucht es erneut.
- Erst war es ArduinoOTA (`espota`). Das brach über den devolo-Adapter (Ping 11–125 ms) in 6 von 6 Versuchen bei 20–35 % ab, weil es nach jedem 1,4-KB-Stück auf eine Bestätigung wartet. Der Download als Datenstrom verträgt das.
- „Kein WLAN eingerichtet“: Schritt 1 fehlt. „Keine Verbindung“: Die Konsole nennt den Grund (nicht gefunden, Passwort, Signal). `wlan suchen` listet die sichtbaren Netze mit Signalstärke, das gespeicherte ist mit `*` markiert. Der ESP32 kann nur 2,4 GHz.
- Mit WLAN belegt die Firmware ca. 88 % des Programmplatzes (1,25 MB, zwei Plätze für das Update). Wird sie größer, braucht es eine andere Partitionstabelle, die per USB geflasht werden muss und die gespeicherten Besuche löscht.

## Bedienung

- **S1 einschalten** genügt: Modul und ESP32 starten zusammen, das Modul liest dauernd, die Station speichert jeden Besuch. Wer mitten in einem Besuch ausschaltet, verliert diesen einen Besuch (siehe [Besuche](#besuche)).
- **OLED:** oben `BLE` (App verbunden), `UHR` (Uhr gestellt), `A3` (Aufbau 3), rechts die Zahl der Besuche seit dem Start. Darunter die letzte Nummer: Land, dann zweimal 6 Ziffern, unten die Lesungen im Besuch und wie lange die letzte her ist. Der **Punkt** rechts oben leuchtet, solange der Chip gelesen wird.
- **Taster kurz** (falls S2 eingebaut ist): Übersicht (Aufbau, Besuche, Lesungen, Prüfsummenfehler) und zurück. Dieselben Zahlen zeigt die App unter „Station“.
- **Selbsttest** (prüft die ESP32-Seite: Empfang an GPIO 26, Parser, Besuch, BLE-Meldung):
  - **Starten:** in der App (Live, Menü ⋯ → Selbsttest), mit `test` in der Konsole oder, falls S2 eingebaut ist, beim Einschalten den Taster halten. Der Taster ist also nicht nötig (Stand 25.11.2026).
  - **Brücke:** GPIO 25 über R6 (1 kΩ) an GPIO 26. In Variante A darf sie fest bleiben, dann geht der Test bei geschlossener Box: Modul eingeschaltet, kein Chip an der Antenne, Modul-TXD bleibt angeschlossen. Die Diode sperrt, solange das Modul nichts sendet. Low an GPIO 26 ist dann ca. 0,3 V (R6 gegen R1 10 kΩ). Sendet das Modul doch, begrenzt R6 den Strom auf ca. 3 mA und der Test schlägt fehl. Ist das Modul aus, ist der Pegel an GPIO 26 unbestimmt. Variante B: wie bisher ein Draht als Brücke, nur zum Test, Modul-TXD abziehen (R6 gegen R3 = 2,2 kΩ ergäbe kein sicheres Low).
  - **Ergebnis:** `TEST OK` auf dem OLED. In der App erscheint der Testchip 999 000000123456 als letzte Lesung. Bleibt er aus, ist der Test fehlgeschlagen. Den Grund zeigen nur OLED und Konsole: `TEST: BRÜCKE?` heißt, GPIO 26 folgt GPIO 25 nicht; `TEST: UART` heißt, der Pegel stimmt, aber keine Nummer kam an.
  - Der Testchip landet als Besuch im Verlauf und zählt in der Auswertung des aktuellen Aufbaus mit.
  - Ob Antenne und Modul lesen, zeigt nur ein echter Transponder am Napf. Der Selbsttest prüft die Leitung vom Modul nicht: Er läuft über GPIO 25 → R6 → GPIO 26.
- **Blaue LED am Modul blinkt, aber keine Nummer kommt an:** Das Modul liest, sein Signal erreicht GPIO 26 nicht. TXD direkt am Modul gegen GND des ESP32 messen, in Ruhe ca. 4,5 V. Liegt TXD bei ca. 3,3 V wie GPIO 26, hält das Modul die Leitung nicht selbst: gemeinsame Masse (GND Modul ↔ GND ESP32) und den TXD-Draht prüfen, dann die Diode (Ring zum TXD). So war es am 26.11.2026, danach kamen die Nummern an.
- **USB-Konsole** (115200 Baud): `status`, `test`, `zeit <unix>`, `aufbau <n> [name]`, `verlauf`, `loeschen`. Für den Sensor: `tof` (Zustand), `tof <mm>` (Schwelle), `tof roh` (jeden Messwert ausgeben, nochmal = aus), `tofverlauf`. Für das [Update über WLAN](#update-über-wlan): `update` (Fenster öffnen), `wlan`, `wlan name <SSID>`, `wlan passwort <Passwort>`, `wlan suchen`, `wlan aus`, `wlan loeschen`.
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
- **Antwortet er, misst aber nicht mehr** (1 s kein neuer Wert, typisch nach einem kurzen Wackler an VIN: Der Sensor startet dann neu und wartet ohne Dauermessung), richtet die Station ihn sofort neu ein. Bis dahin gilt er als fehlend, App und OLED zeigen keinen alten Wert. Steht er dreimal hintereinander, versucht sie es nur noch alle 30 s. `tof` in der Konsole zählt die Neustarts; steigen sie, Stecker an VIN und GND prüfen. Firmware vom 26.11.2026 und älter zeigte stattdessen den letzten Wert weiter an und „frei“, z. B. dauerhaft „23 mm, frei“.

Schwelle finden: `tof roh` einschalten, Hand oder Stofftier über und vor den Napf halten, Werte ablesen. Ohne Katze sollte nichts unter der Schwelle liegen. Sieht der Sensor den Napfrand (konstanter kleiner Wert), sitzt er zu tief.

**„VL53L0X nicht gefunden“, obwohl er angeschlossen ist:** zuerst SDA und SCL prüfen, am besten mit dem Durchgangsprüfer vom Aufdruck auf der Sensorplatine bis zu GPIO 21 (SDA) und GPIO 22 (SCL). Am 26.11.2026 waren sie vertauscht, das OLED lief trotzdem, weil es auf dem Board fest verdrahtet ist. Misst der Sensor dauernd ca. 2 cm, obwohl nichts davor ist, klebt vielleicht noch die Schutzfolie auf dem Baustein.

## Protokoll (BLE)

Name `ChipRead-Station`. Ein Dienst, drei Merkmale, Nachrichten als JSON unter 180 Byte (iOS handelt eine MTU von 185 aus).

| Merkmal | UUID | Art |
|---|---|---|
| Dienst | `b6b03b2d-402c-4c0c-a0c9-38d733c83e7b` | |
| `status` | `148f17e8-d497-4443-a4c0-b0036cddd692` | lesen, melden (alle 5 s, außer bei `live` 0, und nach jedem Befehl) |
| `daten` | `25642039-a4f5-4db8-a1ef-b5861746d1b4` | melden |
| `befehl` | `a41a8f1c-7584-47b4-bdbf-c1bf6d4436d3` | schreiben (mit Antwort) |

Von der Station:

```json
{"t":"status","fw":"1.2","up":812,"uhr":1,"boot":3,"a":2,"name":"Keil +45","bes":57,"next":61,"les":930,"err":0,"offen":1}
{"t":"lesung","nr":"276098100123456","zeit":1763650012,"s":812,"boot":3,"a":2,"id":60,"n":5}
{"t":"besuch","id":57,"nr":"276098100123456","von":1763650100,"bis":1763650142,"vs":100,"bs":142,"boot":3,"n":14,"a":2,"offen":0}
{"t":"ende","next":61}
{"t":"tof","mm":87,"nah":1,"ok":1,"id":12,"tb":40,"sw":200}
{"t":"tbes","id":12,"von":1763650100,"bis":1763650160,"vs":100,"bs":160,"boot":3,"a":2,"ns":41,"mm":35,"n":7,"nr":"276098100123456","mehr":0}
{"t":"tende","next":13}
{"t":"wlan","w":2,"ip":"192.168.178.23"}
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
| `wlan`: `w`, `ip` | Update über WLAN (1.3): 0 aus, 1 verbindet, 2 bereit (dann `ip`), 3 kein WLAN eingerichtet, 4 keine Verbindung, 5 Update läuft |

Eine `lesung` kommt bei jeder Lesung, ein `besuch` mit `offen: 0`, wenn ein Besuch endet. Auf `verlauf_ab` schickt die Station alle gespeicherten Besuche ab dieser ID als `besuch` und zum Schluss `ende`.

Mit Sensor: `tof` alle 0,5 s, solange die App verbunden ist, und sofort bei jedem Wechsel von nah zu fern. `tbes`, wenn ein Sensorbesuch endet. Auf `tof_verlauf_ab` schickt die Station die gespeicherten Sensorbesuche ab dieser ID und zum Schluss `tende`. Seit Firmware 1.1; ältere Apps ignorieren die neuen Nachrichten.

**Live-Werte aus (Firmware 1.2, 26.11.2026):** Geht die App in den Hintergrund, schickt sie `{"live":0}`. Die Station schickt dann keine `tof`-Werte mehr und keinen Status im 5-s-Takt, `lesung`, `besuch` und `tbes` kommen weiter. So weckt die Station das iPhone nur noch für Lesungen, und der Ereignismelder der App kann jeden Besuch melden, ohne den Akku des iPhones zu leeren. `{"live":1}` schaltet zurück (die Station schickt sofort einen `tof`-Wert), jede neue Verbindung beginnt mit Live-Werten. Ältere Firmware ignoriert den Befehl.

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
{"live":0}
{"update":true}
```

Mit nRF Connect oder LightBlue lässt sich das ohne App prüfen: verbinden, `daten` und `status` abonnieren, Befehle als UTF-8-Text schreiben.

## Geprüft

- **26.11.2026:** Vom Mac geflasht (ESP32 der Napfstation, CH340 an `/dev/cu.usbserial-…`), Firmware 1.2 startet, der erste Start legt den Speicher an (LittleFS).
- **26.11.2026:** BLE (NimBLE-Arduino 1.4.2) mit der iPhone-App: Die App verbindet sich wenige Sekunden nach dem Start, stellt die Uhr, holt Besuche und Sensorbesuche ab und schaltet im Hintergrund mit `live` 0 die Live-Werte ab.
- **26.11.2026:** Chiplesung über das ZC-134 bis in die App (Testchip 901 021000239915), bei erneutem Hinhalten kommt die Nummer wieder. Erst nach einer Korrektur an der Verkabelung TXD/GND (siehe [Bedienung](#bedienung)).
- **27.11.2026:** [Update über WLAN](#update-über-wlan) per HTTP-Download, zweimal hintereinander (app0 → app1 → app0), je 1,16 MB in 20 s, MD5 geprüft.
- **26.11.2026:** VL53L0X (HW-843) an der Napfstation erkannt: Adresse 0x29, Modell-ID 0xEE, 10 Messwerte pro Sekunde, keine I²C-Fehler. Erst nachdem SDA und SCL getauscht waren (siehe [Entfernungssensor](#entfernungssensor-vl53l0x)).

## Ungeprüft

- RXD-Verhalten des ZC-134 (Händlerangabe).
- Reichweite mit angeschlossenem ESP32 und NP-F (Variante A gegen B).
- Lesereichweite an der Napfstation (Abstand bisher nicht gemessen).
- Neueinrichten eines stehenden VL53L0X: gebaut, am Gerät noch nicht beobachtet.
- VL53L0X: Sensorbesuche und Schwelle am Napf. Die ersten Werte am Schreibtisch (26.11.2026) lagen dauernd bei 18–25 mm, Ursache offen (etwas direkt vor dem Sensor oder die Schutzfolie).
