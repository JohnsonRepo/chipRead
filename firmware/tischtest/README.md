# Tischtest-Firmware

Liest das bestellte FDX-B-Lesemodul über UART und zeigt die Chipnummer live auf dem Display des ideaspark-ESP32. Gedacht für Testplan Schritt 1 und 2 ([`docs/06`](../../docs/06-testplan.md)) am [Prüfstand](../../cad/README.md).

- **Taster drücken** öffnet ein Lesefenster von 60 s, wie später der Hubmagnet in der Falle. Erneut drücken verlängert es, **lang drücken (1,5 s)** beendet es. Die BOOT-Taste auf dem Board funktioniert auch.
- Gelesene Nummern stehen groß auf dem Display: Ländercode, Land und die 12-stellige Kennnummer, dazu die Zahl der Lesungen. Ein **Punkt oben rechts** leuchtet, solange der Chip gerade gelesen wird. Damit lässt sich die Reichweite am Schlitten abtasten.
- Das Display wird beim Start erkannt: zuerst ein 0,96"-OLED am I2C-Bus, sonst das 1,14"-Farb-TFT.

## Verdrahtung

| Lesemodul J1 | ESP32 | Hinweis |
|---|---|---|
| Pin 1 GND | GND | |
| Pin 2 VCC | 5V (bei manchen Boards VIN) | 5 V aus dem USB-Anschluss |
| Pin 4 TXD | **GPIO 26 über Spannungsteiler** | siehe unten |
| Pin 7 L1, Pin 8 L2 | Antenne | Polung egal, Zuleitung kurz und verdrillt |
| Pin 3, 5, 6 (NC) und J3 | frei lassen | |

| Taster | ESP32 |
|---|---|
| Kontakt 1 | GPIO 27 |
| Kontakt 2 | GND |

**TXD-Pegel zuerst messen.** Das Modul läuft mit 5 V, die ESP32-Eingänge vertragen höchstens 3,3 V. Modul an 5 V und GND anschließen, TXD noch offen lassen und die Spannung zwischen TXD und GND messen (in Ruhe liegt eine UART-Leitung auf High):

- **Über 3,6 V:** Spannungsteiler. TXD → 1 kΩ → GPIO 26, und GPIO 26 → 2 kΩ → GND. Aus 5 V werden so 3,3 V.
- **3,3 V oder weniger:** TXD direkt an GPIO 26.

## Flashen

Mit PlatformIO (VS Code-Erweiterung oder Kommandozeile), im Ordner `firmware/tischtest`:

```bash
pio run -e esp32 -t upload
```

```bash
pio device monitor -e esp32
```

Der serielle Monitor (115200 Baud) zeigt jede Lesung mit Zeitstempel, dazu alle Rohbytes des Moduls als Hex und Text. Befehle im Monitor: `start`, `stop`, `fenster 120` (Fensterlänge in s), `baud 19200` (Baudrate des Moduls).

Die Parser-Tests laufen ohne Hardware:

```bash
pio test -e native
```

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

## Ungeprüfte Annahmen

- **OLED-Pins:** gesucht wird an SDA/SCL 21/22, 4/15 (Reset 16) und 5/4, Adresse 0x3C oder 0x3D. Der serielle Monitor meldet beim Start, was gefunden wurde.
- **TFT-Pins** (ideaspark 1,14"): SCLK 18, CS 15, DC 2, RST 4, Hintergrundlicht 32 stammen aus dem Herstellerhandbuch. MOSI 23 ist der ESP32-Standard und nicht bestätigt.
- Steht das Bild auf dem Kopf: `OLED_DREHUNG` bzw. `TFT_DREHUNG` in `src/config.h` ändern.
- GPIO 26 und 27 sind bei beiden Display-Varianten frei. Falls das Board sie nicht herausführt, in `src/config.h` andere Pins eintragen.
