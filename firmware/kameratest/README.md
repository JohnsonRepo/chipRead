# Kameratest

Prüft das Kameramodul der Steuerplatine (OV7670 ohne FIFO, später OV7725), bevor die Platinen da sind: am **Waveshare ESP32-S3-DEV-KIT-N8R8** auf dem Steckbrett ([`docs/15`](../../docs/15-steuerplatine.md#vortest-auf-dem-steckbrett-seit-10122026), „Vortest auf dem Steckbrett“). Derselbe Code läuft später auf der Platine, dafür wird nur die Pinliste getauscht.

Das Board öffnet ein eigenes WLAN. Im Browser (Mac oder iPhone) stehen das Livebild und eine Diagnose:

- **Sensor:** Typ und Kennung, wie der Treiber ihn erkennt (OV7670: PID 0x76).
- **Pull-ups an SIOD und SIOC:** ob die zwei Widerstände 4,7 kΩ von SIOD und SIOC zur 3V3-Schiene dran sind.
- **Leitungstest:** Während das Testbild läuft, müssen VSYNC, HREF, PCLK und D0–D7 ihren Pegel wechseln. Steht eine Leitung fest auf 0 oder 1, ist sie lose, falsch gesteckt oder hat Kurzschluss. Dazu die gemessene Frequenz von VSYNC (Bilder pro Sekunde des Sensors) und HREF (Zeilen pro Sekunde).
- **Testbild:** acht senkrechte Farbbalken vom Sensor. Stimmen Farben und Kanten, sind die Datenleitungen richtig.
- **Standbild** als JPEG oder verlustfrei als BMP.

Startet die Kamera nicht, sucht die Firmware selbst weiter: Sie gibt den Takt XCLK aus, fragt alle Adressen am SCCB ab (der OV7670 antwortet auf 0x21) und prüft die Leitungen ohne Testbild.

## Verdrahtung

Wie in `docs/15`:

| OV7670 | Board |
|---|---|
| 3V3, GND | 3V3, GND |
| SIOD, SIOC | GPIO 1, 2 direkt, dazu je ein Pull-up: 4,7 kΩ von der Leitung zur 3V3-Schiene (nicht in Reihe) |
| VSYNC, HREF, PCLK | GPIO 48, 18, 47 |
| XCLK | GPIO 21 |
| D7, D6, D5, D4 | GPIO 42, 41, 40, 39 |
| D3, D2, D1, D0 | GPIO 7, 6, 5, 4 |
| RESET, PWDN | an 3V3 bzw. an GND |

Pull-up heißt: Kamera und GPIO sind direkt verbunden, der Widerstand zweigt von dieser Leitung zur 3V3-Schiene ab. Für SIOC an GPIO 2 genauso:

```
Kamera SIOD (Stift 4) ────────┬──────── GPIO 1 (rechte Leiste Nr. 4)
                              │
                            4,7 kΩ
                              │
                         3V3-Schiene
```

Kabel so kurz wie möglich, eine zweite GND-Leitung schadet nicht. Die Pins stehen in [`src/pins.h`](src/pins.h).

Zum Verdrahten gibt es eine Übersicht mit dem Board von oben, beiden Stiftleisten (Nummer je Pin), Kamera und Modem: [`hardware/pinbelegung_vortest.svg`](../../hardware/pinbelegung_vortest.svg). Sie liest die Kamerapins aus `src/pins.h`; nach einer Änderung dort neu erzeugen mit `python3 hardware/pinbelegung_vortest.py`.

## Flashen

```bash
cd firmware/kameratest
```

```bash
pio run -e vortest -t upload
```

```bash
pio device monitor -e vortest
```

- Das Board hat eine USB-C-Buchse mit Hub, am Mac erscheinen zwei Ports: der native USB des ESP32 (`VID:PID=303A:1001`) und der CH343 (Hersteller WCH, `VID:PID=1A86:55D…`). Der Upload nimmt von selbst den nativen Port, der Monitor den CH343 (`monitor_port` in `platformio.ini`), denn dort läuft die Konsole. Meldet der Monitor, dass kein Port passt, mit `pio device list` den Port mit `1A86` suchen und mit `--port` angeben.
- Meldet der Upload „Failed to connect … No serial data received“ an `/dev/cu.Bluetooth-Incoming-Port`, sieht der Mac das Board gar nicht. Meist ist es ein Kabel ohne Datenleitungen (viele USB-C-Kabel laden nur) oder ein loser Stecker. Leuchtet die rote LED am Board, kommt wenigstens Strom an. Mit einem Datenkabel tauchen die zwei Ports in `ls /dev/cu.*` auf.
- Den Monitor in diesem Ordner starten, sonst nimmt PlatformIO 9600 statt 115200 Baud.
- Bricht der Upload mit `termios.error: (22, 'Invalid argument')` ab: in `platformio.ini` die Zeile `upload_speed = 115200` einkommentieren.
- Läuft noch ein Monitor, scheitert der Upload. Erst den Monitor beenden (Strg+C).

Die Konsole (115200 Baud) kennt diese Befehle, alle 5 s kommt eine Statuszeile:

| Befehl | Wirkung |
|---|---|
| `s` | Bericht |
| `l` | Leitungstest |
| `m` | Frequenzen von XCLK, PCLK, HREF und VSYNC mit dem Pulszähler, je ohne und mit Filter. Ein sauberes Signal zählt mit kurzem Filter gleich wie ohne. Zählt es nur ohne Filter, sind es Störspitzen. |
| `a` | Spannungen an D0–D3 (ADC), danach startet die Kamera neu |
| `t` | Testbild an oder aus |
| `b` | ein Bild als JPEG über USB, ohne WLAN: `python3 bild_usb.py /dev/cu.usbmodem… bild.jpg [--testbild]` (pyserial nötig, z. B. das Python von PlatformIO) |
| `g RR` | Register des Sensors lesen (hex) |
| `w RR WW` | Register schreiben (hex), gilt bis zum nächsten Kamerastart |
| `r` | Neustart |

## Bedienen

1. Am Mac oder iPhone das WLAN **ChipRead-Kamera-XXXX** wählen (XXXX aus der MAC-Adresse, steht auch in der Konsole). Passwort `kameratest-chipread` (steht in `src/main.cpp`, ein eigenes per `build_flags = ... -DAP_PASSWORT=\"...\"`). Das iPhone meldet „Keine Internetverbindung“, das ist richtig, verbunden bleiben.
2. Im Browser **http://192.168.4.1** öffnen.
3. Die Schalter unter „Sensor“ wirken sofort: Testbild, Spiegeln, Kopfüber, Automatik für Weißabgleich, Verstärkung und Belichtung. „Bytes tauschen“ dreht die Byte-Reihenfolge je Pixel um, nur zur Fehlersuche bei falschen Farben.
4. Unter „Kamera neu starten mit“: Format (Farbe, Graustufen, YUV422), Bildgröße (640 × 480, 320 × 240, 160 × 120), XCLK (10 oder 20 MHz) und Pixeltakt (1,25, 2,5 oder 5 MHz, 10 MHz nur mit XCLK 20). Die Auswahl bleibt auch nach einem Neustart des Boards erhalten.

Die LED auf dem Board: gelb beim Start, blau, wenn die Kamera läuft, blinkend, wenn nicht.

### Pixeltakt

Gemessen gilt beim OV7670: Pixeltakt = XCLK × PLL / (2 × (CLKRC + 1)). Der Kameratreiber (esp32-camera) stellt die PLL auf ×4 und bei Farbe CLKRC 1, das wären bei XCLK 10 MHz ebenfalls 10 MHz, bei Graustufen und YUV 20 MHz. Am Steckbrett antwortete der Sensor nach dem Einschalten der PLL nicht mehr (11.12.2026, mit losem GND-Kabel). Die Firmware lässt die PLL deshalb aus und teilt nur mit CLKRC. Start ist 5 MHz: bei 640 × 480 etwa 6 Bilder/s (gemessen VSYNC 6,0 Hz, HREF 2884 Hz). Bei 320 × 240 und 160 × 120 teilt der Sensor selbst weiter, die Bildrate bleibt gleich.

### Wenig Licht

Der Treiber lässt die Verstärkung des Sensors bis 128× laufen und filtert kein Rauschen. Im Dunkeln wird das Bild dann grobkörnig, das JPEG im Livebild macht Blöcke daraus. Die Firmware stellt deshalb ein: Verstärkung höchstens 8× (COM9 0x14), Nachtmodus (COM11 0x3B: im Dunkeln sinkt die Bildrate bis auf ein Viertel, dafür wird länger belichtet) und Rauschfilter (COM16 0x41, DNSTH 0x4C). Zum Ausprobieren: Konsole `w`.

### Eigenheiten des Treibers

Die Firmware lenkt einige Funktionen des Kameratreibers per Linker-Option `--wrap` (`platformio.ini`) in `src/main.cpp` um:

- Registerzugriffe (`SCCB_Read`, `SCCB_Write`) laufen über Wire. Nach einer Ruhepause auf dem Bus gehen erst 64 Zugriffe an eine leere Adresse. Mit dem anfangs losen GND-Kabel scheiterten sonst Zugriffe nach Pausen, ob es mit fester Masse noch nötig ist, ist offen.
- Die Erkennung von OV7670 und OV7725 liest nur die Kennung. Der Treiber schreibt vorher Register 0xFF (Bankwahl des OV2640).
- Der `cam_task` des Treibers bekommt 6 KB statt 2 KB Stack. Sonst stürzt das Board ab, sobald er einen Fehler meldet.

Im Browser kommen weniger Bilder an, als der Sensor liefert: Der OV7670 kann kein JPEG, die Firmware wandelt jedes Bild selbst um. Bei 640 × 480 sind das wenige Bilder pro Sekunde.

## Prüfablauf

Ergebnisse in [`docs/06`](../../docs/06-testplan.md), Schritt 26 und Tabelle „Steuerplatine: Kamera-Vortest“.

1. **Sensor:** In Konsole und Browser steht „OV7670 (PID 0x76 …)“, Pull-ups „ja / ja“.
2. **Leitungen:** Der Leitungstest läuft nach jedem Start mit Testbild. Alle elf Leitungen „wechselt“, VSYNC passt zum Pixeltakt.
3. **Testbild:** einschalten, acht senkrechte Farbbalken mit glatten Kanten. Falsche Farben oder Streifen: Reihenfolge D0 bis D7 prüfen.
4. **Bild:** Testbild aus, Objektiv auf etwa 45 cm scharf drehen (Mitte von 20–80 cm, Testplan Schritt 9), Standbild als BMP speichern.
5. **IR-Sperrfilter:** eine TV-Fernbedienung auf die Kamera richten und eine Taste drücken. Blinkt die Sendediode hell im Bild, hat das Objektiv keinen IR-Sperrfilter. So soll es sein (940-nm-Strahler).
6. **Graustufen:** einmal umschalten. Unter IR ist das Bild ohnehin schwarz-weiß, Graustufen brauchen halb so viel Speicher.
7. **Wenig Licht:** Raum abdunkeln, Bild mit und ohne Automatik ansehen. Später mit dem 940-nm-Strahler wiederholen.

## Fehlersuche

| Anzeige | Ursache, was tun |
|---|---|
| „Kein Sensor am SCCB“ (0x105) | 3V3 und GND am Modul, SIOD und SIOC vertauscht, Pull-ups fehlen, XCLK nicht an GPIO 21, RESET nicht an 3V3, PWDN nicht an GND. Die SCCB-Suche zeigt, ob überhaupt etwas antwortet. |
| SCCB-Suche findet 0x21, die Kamera startet trotzdem nicht | Fehlercode des Treibers in der Konsole lesen, Board neu starten. |
| Leitung „steht auf 0“ | Kabel lose oder am falschen Pin. „steht auf 1“: Kurzschluss nach 3V3. |
| Sensor erkannt, „ohne Bild“ zählt hoch | PCLK, VSYNC oder HREF fehlt. Leitungstest ansehen, Pixeltakt 5 MHz. |
| Testbild nur Rauschen, `m` zählt PCLK, HREF oder VSYNC nur ohne Filter | Störspitzen statt Signal: GND und 3V3 am Modul messen, Kabel der betroffenen Leitung prüfen. 11.12.2026: Das GND-Kabel hatte sich leicht vom Steckbrett gelöst. |
| Bild grobkörnig („verpixelt“), Testbild sauber | Zu wenig Licht, der Sensor verstärkt stark. Mehr Licht. Verstärkung, Nachtmodus und Rauschfilter siehe „Wenig Licht“. |
| Einzelne Streifen gestörter Zeilen, „falsche Länge“ | Störspitzen an HREF oder VSYNC: Kabel kürzen, GND, Pixeltakt senken. |
| Farben falsch, Testbild aber scharf | Zwei Datenleitungen vertauscht. Mit „Bytes tauschen“ gegenprüfen: Stimmt das Bild dann, liegt es an der Firmware, nicht an den Kabeln. |
| Graustufen flau, fast nur Konturen | Der Treiber nimmt das falsche Byte (Farbe statt Helligkeit). Farbe benutzen und notieren. |
| Board startet immer wieder neu | Konsole lesen, der Monitor zeigt die Stelle im Code. |

## Auf der Steuerplatine

`pio run -e platine -t upload` über USB-C J4. Die Konsole läuft dort über USB-CDC, weil UART0 (GPIO 43/44) der Kamera gehört. GPIO 8 schaltet vor dem Start die Kameraschiene ein. Die Kamera an J15 stecken, nicht zugleich an J7. Hinweise zur Inbetriebnahme in `docs/15`.
