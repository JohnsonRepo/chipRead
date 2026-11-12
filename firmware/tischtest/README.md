# Tischtest-Firmware

Liest das bestellte FDX-B-Lesemodul über UART und zeigt die Chipnummer live auf dem Display des ideaspark-ESP32. Gedacht für Testplan Schritt 1 und 2 ([`docs/06`](../../docs/06-testplan.md)) am [Prüfstand](../../cad/README.md).

- **Taster drücken** öffnet ein Lesefenster von 60 s, wie später der Hubmagnet in der Falle. Erneut drücken verlängert es, **lang drücken (1,5 s)** beendet es. Die BOOT-Taste auf dem Board funktioniert auch.
- Gelesene Nummern stehen groß auf dem Display: Ländercode, Land und die 12-stellige Kennnummer, dazu die Zahl der Lesungen. Ein **Punkt oben rechts** leuchtet, solange der Chip gerade gelesen wird. Damit lässt sich die Reichweite am Schlitten abtasten.
- Das Display wird beim Start erkannt: zuerst ein 0,96"-OLED am I2C-Bus, sonst das 1,14"-Farb-TFT.

## Verdrahtung

Das Modul hat zwei Stiftleisten: J1 mit 6 Stiften und gegenüber J3 mit 2 Stiften. Beschriftet ist keiner, die Zuordnung unten folgt aus der Händler-Pinliste (1 GND, 2 VCC, 3 NC, 4 TXD, 5 NC, 6 NC, 7 L1, 8 L2).

| Lesemodul | ESP32 | Hinweis |
|---|---|---|
| J1 Pin 1 GND | GND | welches Ende Pin 1 ist, erst messen (unten) |
| J1 Pin 2 VCC | VIN | 5 V aus dem USB-Anschluss |
| J1 Pin 4 TXD | **GPIO 26 über Spannungsteiler** | siehe unten |
| J3 Pin 7 L1, Pin 8 L2 | Antenne | Polung egal, Zuleitung kurz und verdrillt |
| J1 Pin 3, 5, 6 (NC) | frei lassen | |

**Pin 1 finden, Modul dabei stromlos.** Verpolte 5 V können das Modul zerstören.

1. Auf der Lötseite hat Pin 1 oft ein eckiges Pad. Das ist ein Hinweis, keine Garantie.
2. Mit dem Durchgangsprüfer gegen den 8-beinigen Chip IC1 messen. Ist er ein LM358 oder ein anderer Doppel-Operationsverstärker (Aufschrift lesen), ist dessen Pin 4 GND und Pin 8 VCC. Der J1-Stift, der gegen IC-Pin 4 piept, ist GND.
3. GND und VCC sollten nebeneinander am Ende von J1 liegen. Keiner der beiden J3-Stifte darf Durchgang zu GND oder VCC haben.

| Taster | ESP32 |
|---|---|
| Kontakt 1 | GPIO 27 |
| Kontakt 2 | GND |

**TXD-Pegel zuerst messen.** Die ESP32-Eingänge vertragen höchstens 3,6 V (VDD + 0,3 V), sicher sind 3,3 V. High erkennen sie erst ab etwa 2,5 V (0,75 × VDD). Modul an seine Betriebsspannung und GND anschließen, TXD noch offen lassen und die Spannung zwischen TXD und GND messen (in Ruhe liegt eine UART-Leitung auf High). Dann so an GPIO 26:

| TXD in Ruhe | Verbindung | Am GPIO 26 |
|---|---|---|
| bis 3,3 V | direkt | wie gemessen |
| 3,3–4,3 V | TXD → 1 kΩ → GPIO 26, GPIO 26 → 4,7 kΩ → GND (oder 2,2 kΩ / 10 kΩ) | 2,7–3,5 V |
| um 5 V (Testmodul 26 × 26 mm an 5 V: 4,7 V gemessen, 31.10.2026) | TXD → 1 kΩ → GPIO 26, GPIO 26 → 2 kΩ → GND | 3,3 V (bei 4,7 V etwa 3,1 V) |
| um 6 V (Module mit 100 × 100-Antenne an 9 V, gemessen) | TXD → 1 kΩ → GPIO 26, GPIO 26 → 1 kΩ → GND | 3,0 V |
| um 9 V | TXD → 2 kΩ → GPIO 26, GPIO 26 → 1 kΩ → GND | 3,0 V |

Den Teiler nach der Messung wählen, nicht nach der Versorgung: Ein 9-V-Modul kann intern mit 5 V arbeiten, dann bekäme der ESP32 mit dem 9-V-Teiler nur 1,7 V und liest nichts. Ebenso käme der 1-kΩ/2-kΩ-Teiler bei 3,7 V nur auf 2,5 V, genau auf die Schaltschwelle, und der Empfang wäre unzuverlässig. **Nach dem Umbau am GPIO 26 nachmessen: 2,7–3,3 V.** Mehr als 3,6 V ist zu viel.

Unabhängig vom Pegel, robuster für den Akkubetrieb: Schottkydiode (z. B. BAT85), Kathode an TXD, Anode an GPIO 26, dazu 10 kΩ von GPIO 26 nach 3V3. Ist TXD high, sperrt die Diode und der Widerstand zieht auf 3,3 V. Ist TXD low, zieht die Diode auf etwa 0,3 V.

**Module mit 9-V-Eingang** (z. B. die zwei mit Antenne 100 × 100 mm): nicht an VIN, sondern an ein eigenes Netzteil oder einen 9-V-Block. Minus der Versorgung mit GND des ESP32 verbinden, sonst kommt kein Signal an. Möglichst ein lineares Labornetzteil oder eine Batterie, Schaltnetzteile stören auf 134 kHz. Ist die Reichweite viel zu gering: [Fehlersuche im Testplan](../../docs/06-testplan.md#fehlersuche-reichweite-viel-zu-gering).

## Flashen

Mit PlatformIO (VS Code-Erweiterung oder Kommandozeile), im Ordner `firmware/tischtest`:

```bash
pio run -e esp32 -t upload
```

```bash
pio device monitor -e esp32
```

Der serielle Monitor (115200 Baud) zeigt jede Lesung mit Zeitstempel, dazu alle Rohbytes des Moduls als Hex und Text. Befehle im Monitor: `start`, `stop`, `test` (Selbsttest), `fenster 120` (Fensterlänge in s), `baud 19200` (Baudrate des Moduls).

Die Parser-Tests laufen ohne Hardware:

```bash
pio test -e native
```

## Selbsttest ohne Modul und Chip

Prüft Empfangspin, Auswertung und Display, bevor ein Test-Transponder da ist. Der ESP32 schickt sich dabei selbst ein Testpaket im WL-134-Format.

1. **Modul-TXD von GPIO 26 abziehen** (GND und VCC dürfen dranbleiben).
2. Eine **Drahtbrücke von D25 nach D26** stecken (GPIO 25 → GPIO 26, auf dem Board nebeneinander).
3. Selbsttest starten: im seriellen Monitor `test` eingeben, oder **beim Einstecken bzw. Drücken von EN/Reset den Taster an GPIO 27 halten**. Die BOOT-Taste geht dafür nicht, sie schaltet den ESP32 beim Start in den Flash-Modus.

| Anzeige | Bedeutung |
|---|---|
| `TEST OK` und `999 Testchip` / `000000` / `123456` | Testpaket ist über GPIO 26 angekommen. Empfang, Auswertung und Display funktionieren |
| `TEST: BRÜCKE?` | Schon der einfache Pegeltest scheitert: GPIO 26 folgt GPIO 25 nicht. Brücke sitzt nicht auf D25/D26, hat keinen Kontakt, oder der Modul-TXD hängt noch an GPIO 26 |
| `TEST: UART` | Die Verbindung steht, aber über die UART kam keine Nummer an. Dann liegt es an der Firmware: Ausgabe des seriellen Monitors sichern |

Bei `BRÜCKE?` und `UART` zeigt die Firmware die Testnummer trotzdem an, intern eingespeist. Damit ist zumindest belegt, dass Display und Auswertung funktionieren.

Der Sendepin GPIO 25 ist nur während des Tests (unter 0,3 s) aktiv, sonst ein Eingang. Eine vergessene Brücke stört den normalen Betrieb also nicht. Danach Brücke ziehen und Modul-TXD wieder an GPIO 26.

## Lesemodul WL-134 (Antenne 97 × 97 mm)

Die Verdrahtung oben gilt für das 26-mm-Testmodul. Das Modul mit der großen Antenne (ZOCORFID ZC-134, Bauart WL-134) ist anders belegt und beschriftet. Alle Werte stammen von der Bestellseite und sind ungeprüft.

| Modul | Anschluss | Hinweis |
|---|---|---|
| +5-9V | eigene Quelle 5–9 V, **nicht VIN des ESP32** | Händler: 120 mA, 9 V empfohlen. VIN liefert am USB höchstens 5 V, also das untere Ende des Bereichs. Kein Schaltregler, laut Händler kostet er Reichweite |
| GND | Minus der Quelle und GND des ESP32 | gemeinsame Masse, sonst kommt kein Signal an |
| TXD | GPIO 26, vorher Pegel messen | Regel unter [Verdrahtung](#verdrahtung) |
| RXD | vorerst frei lassen | aktiv bei Low, siehe unten |
| ANT1, ANT2 | Antenne | Polung egal |

**Nur einmal je Annäherung?** Laut Händlerbild ist RXD bei Low aktiv, und für eine wiederholte Ausgabe soll ein Controller ihn ansteuern, zum Beispiel dreimal pro Sekunde. Vermutlich kommt die Nummer ohne das nur einmal, bis der Chip das Feld wieder verlassen hat. Die Firmware steuert RXD noch nicht an, das beim ersten Test prüfen. Das Paketformat und die 9600 Baud erwartet der Parser bereits.

## Was die Anzeige bedeutet

| Anzeige | Bedeutung |
|---|---|
| `BEREIT` | Kein Lesefenster offen, Daten vom Modul werden verworfen |
| `LESEN 47s` | Lesefenster offen, noch 47 s |
| `#12` | 12 gültige Lesungen in diesem Fenster |
| `276 Deutschland` / `098100` / `123456` | Ländercode, Land und Kennnummer. Zusammen ergeben sie die 15-stellige Nummer vom Etikett. 999 steht für Testchips, 900–998 für Herstellercodes |
| `Daten, Format?` | Das Modul sendet, aber in einem unbekannten Format. Darunter die letzten Bytes |
| `Prüfsummenfehler` | Paket erkannt, aber gestört (Verdrahtung, Pegel oder Störungen) |

## Ausgabeformat des Moduls

Der Parser (`lib/fdxb`) erkennt zwei Formate:

1. **WL-134-Paket**, 30 Byte mit Prüfsumme, Aufbau nach der Bibliothek [Makuna/Rfid134](https://github.com/Makuna/Rfid134). Die meisten 134,2-kHz-Module dieser Bauart senden so, mit 9600 Baud.
2. **Textzeile** mit 15 Ziffern, wie sie manche Module direkt ausgeben.

Welches Format das bestellte Modul nutzt, ist **nicht bestätigt**. Zeigt das Display „Daten, Format?“, bitte die `roh`-Zeilen aus dem seriellen Monitor sichern, dann lässt sich der Parser anpassen. Kommt nur Zeichensalat, mit `baud 19200` oder `baud 115200` probieren.

## Am Prüfstand bestätigt (31.10.2026)

- **Display:** Das Board am Prüfstand ist die OLED-Variante. Gefunden wird ein SSD1306 an SDA 21, SCL 22, Adresse 0x3C.
- **USB:** Seriell-Wandler CH340 (USB-ID 1A86:7523). macOS bringt den Treiber mit, der Port heißt `/dev/cu.usbserial-…`. PlatformIO findet ihn beim Flashen selbst.
- Flashen, Start und die Konsolenbefehle `start`/`stop`/`test` funktionieren.
- **Selbsttest** mit Brücke D25–D26: `TEST OK`. Alle 30 Byte des Testpakets kamen bei 9600 Baud über GPIO 26 an, ohne Prüfsummenfehler. Empfangspin, UART, Parser und Display sind damit geprüft.

## Ungeprüfte Annahmen

- **OLED-Pins** anderer Boards: gesucht wird an SDA/SCL 21/22, 4/15 (Reset 16) und 5/4, Adresse 0x3C oder 0x3D. Der serielle Monitor meldet beim Start, was gefunden wurde.
- **TFT-Pins** (ideaspark 1,14"): SCLK 18, CS 15, DC 2, RST 4, Hintergrundlicht 32 stammen aus dem Herstellerhandbuch. MOSI 23 ist der ESP32-Standard und nicht bestätigt.
- Steht das Bild auf dem Kopf: `OLED_DREHUNG` bzw. `TFT_DREHUNG` in `src/config.h` ändern.
- GPIO 26 und 27 sind bei beiden Display-Varianten frei. Falls das Board sie nicht herausführt, in `src/config.h` andere Pins eintragen.
