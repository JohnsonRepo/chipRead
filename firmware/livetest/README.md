# Livetest

Misst, wie viele Kamerabilder pro Sekunde der ESP32 über das LTE-HAT ins Internet schafft ([`docs/15`](../../docs/15-steuerplatine.md#livebild-über-lte), Testplan [`docs/06`](../../docs/06-testplan.md) Schritt 28). Am Steckbrett hängen die **OV7670** (wie im [Kameratest](../kameratest/README.md)) und das **A7670E Cat-1/GNSS HAT** (wie im [Modemtest](../modemtest/README.md)) zugleich am **Waveshare ESP32-S3-DEV-KIT-N8R8**. Derselbe Code baut für die Platine (Env `platine`).

Die Frage dahinter: Reicht der ESP32 mit dem A7670E für ein Livebild der Falle, oder braucht es mehr (Pi, ESP32-P4)? Ein Livebild geht ohnehin nur über einen eigenen Server im Internet, weil die SIM hinter der NAT des Anbieters steckt. Dieser Test misst vorher die drei Engstellen einzeln und zusammen:

1. **Kamera und JPEG:** Der OV7670 liefert Rohbilder, das JPEG rechnet der ESP32 in Software.
2. **UART zum Modem:** Bei 115200 Baud gehen höchstens 11,5 kB/s ans Modem, also bei 40 kB je Bild höchstens ca. 0,3 Bilder/s. `!baud` stellt sie schneller.
3. **LTE Cat-1 im Upload:** laut Datenblatt bis 5 Mbit/s (ungeprüft), in der Praxis weniger, je nach Empfang. Über 2G (GSM) nur wenige kB/s.

## Datenschutz und Datenvolumen

Hinaus gehen **Füllbytes** (`chipread-livetest-0123…`), nicht das Kamerabild: Für die Datenrate ist das gleich, und das Bild verlässt das Board nicht. Ziel ist der Speedtest von Cloudflare (`http://speed.cloudflare.com/__up`, HTTP-POST ohne Verschlüsselung). Er verwirft die Daten und meldet nur zurück, wie viele Byte angekommen sind (Kopfzeile `cf-meta-upload-bytes`). Mit `!ziel` lässt sich ein eigener Server eintragen.

Jeder Upload kostet Datenvolumen der SIM: `!netz` 200 kB (Standard), `!live 20` bei 2 Bildern/s à 40 kB ca. 1,6 MB. Die ganze Reihenfolge unten braucht grob 3–5 MB.

## Verdrahtung

Kamera wie im [Kameratest](../kameratest/README.md#verdrahtung), Modem wie im [Modemtest](../modemtest/README.md#verdrahtung) (GND, RX, TX, PWR über je 1 kΩ). Beide nutzen verschiedene Pins und bleiben zugleich angeschlossen, Übersicht in [`hardware/pinbelegung_vortest.svg`](../../hardware/pinbelegung_vortest.svg). Das HAT hat eigenen Strom über USB-C (Netzteil mit mindestens 2 A), gemeinsam ist nur GND. RI und DTR braucht dieser Test nicht, DTR bleibt Low (wach).

Die Pins kommen aus `../kameratest/src/pins.h` und `../modemtest/src/pins.h`, es gibt keine eigene Liste.

## Flashen

Das ersetzt die Modemtest-Firmware auf dem Board. Zurück: `pio run -e vortest -t upload` in `firmware/modemtest`.

```bash
cd firmware/livetest
```

```bash
pio run -e vortest -t upload
```

```bash
pio device monitor -e vortest
```

Wie beim Modemtest: Monitor in diesem Ordner starten (sonst 9600 Baud), Konsole über den CH343, Upload über den nativen Port. Läuft der Monitor, mit `--upload-port /dev/cu.usbmodem…` (Zeile mit 303A:1001 in `pio device list`) flashen.

Die Logik des Hochladens (`lib/hochladen`) läuft auch am Mac gegen ein simuliertes Modem, ohne Board:

```bash
pio test -e native
```

## Bedienen

Eine Zeile ohne `!` geht mit Enter ans Modem (z. B. `AT+CPSI?`). Im Protokoll heißt `>` ans Modem, `<` vom Modem, `*` Hinweis. Während `!netz` und `!live` blendet die Firmware den Verkehr mit dem Modem aus und meldet alle 2 s den Stand.

| Befehl | Wirkung |
|---|---|
| `!kamera [n]` | n Bilder holen und als JPEG umwandeln, ohne Senden (Standard 20): Bildrate der Kamera, Zeit für JPEG, Größe je Bild. Merkt sich die Größe für die Schätzung bei `!netz` |
| `!netz [kB] [b\|t]` | Füllbytes hochladen (Standard 200 kB). `b` Befehlsmodus (Standard), `t` transparent. Ergebnis: Netz, Empfang, Aufbauzeit, Rate ans Modem und bis zum Server, Prüfung der angekommenen Byte, geschätzte Bildrate |
| `!live [s] [b\|t]` | Livebild nachgestellt: Bild holen, JPEG, gleich viele Füllbytes senden, das Ganze s Sekunden lang (Standard 20). Ergebnis: Bilder/s und Zeiten je Bild |
| `!bild [vga\|qvga] [farbe\|grau] [5–95]` | Bildgröße, Farbe, JPEG-Qualität (Start: vga farbe 60) |
| `!pclk <kHz>` | Pixeltakt der Kamera: 1250, 2500, 5000 (Start, 6 Bilder/s bei 640 × 480), 10000 (am Steckbrett noch nicht geprüft) |
| `!baud <Rate>` | UART zum Modem umstellen: 115200, 230400, 460800, 921600, 1842000, 3686400 |
| `!suche` | Baudrate des Modems suchen |
| `!ziel [Host [Port [Pfad]]]` | Testserver ansehen oder ändern, `!ziel standard` stellt Cloudflare wieder ein |
| `!ein` | Modem einschalten (PWR 1 s, wartet bis 20 s auf die erste Antwort) |
| `!pwr <ms>` | PWR drücken, 3000 schaltet aus |
| `!status` | Pins, Baudrate, Kamera, bisherige Messwerte |
| `!hilfe` | Liste der Befehle |

**Baudrate:** `!baud` schickt `AT+IPR=<Rate>` und stellt den ESP32 um. `AT+IPR` speichert laut Handbuch nicht: Nach einem Neustart des Modems gilt wieder 115200 (der ESP32 findet die Rate beim Start und mit `!suche` selbst). `AT+IPREX` würde sie dauerhaft speichern, das nicht benutzen. Antwortet das Modem bei der neuen Rate nicht (Dupont-Kabel am Steckbrett), stellt die Firmware beide auf 115200 zurück.

**Befehlsmodus und transparent:** Im Befehlsmodus geht jedes Paket (bis 1500 Byte) mit `AT+CIPSEND`, das Modem bestätigt es, bevor das nächste kommt. Das ist sicher, kostet aber je Paket eine Rückfrage. Transparent (`AT+CIPMODE=1`) gehen die Bytes ohne Rückfrage durch. Ohne Flusskontrolle (an der Leiste P2 gibt es kein RTS und CTS) kann das Modem dabei Bytes verlieren, wenn das Netz langsamer ist als die UART. Die Firmware merkt das an der Byte-Zahl des Servers.

## Prüfablauf

1. Modem an, eingebucht (`AT+CPSI?` zeigt LTE). Der APN muss schon gesetzt sein (Modemtest `!internet`, Internet geht).
2. `!kamera` (640 × 480), dann `!bild qvga` und `!kamera`, dann `!bild vga`.
3. `!netz` bei 115200 Baud.
4. `!baud 921600`, `!netz`. 3686400 ging am Steckbrett nicht (Modem danach bis zum Neustart stumm, siehe Fehlersuche).
5. Mit der schnellsten Rate, die läuft: `!netz 200 t` (transparent).
6. `!live 20` und `!live 20 t`, dann dasselbe mit `!bild qvga`.
7. Ergebnisse in [`docs/06`](../../docs/06-testplan.md#steuerplatine-livebild-über-lte) eintragen: Netz, Empfang, Baudrate, Art, kB/s bis zum Server, Bilder/s.

Laut Rechnung (noch nicht gemessen): Bei 921600 Baud gehen höchstens 92 kB/s ans Modem, bei 40 kB je Bild also gut 2 Bilder/s. Mehr als die 6 Bilder/s des Sensors (Pixeltakt 5 MHz) geht ohnehin nicht, mit JPEG vermutlich weniger.

## Fehlersuche

| Anzeige | Ursache, was tun |
|---|---|
| „Modem antwortet nicht“ | Läuft das Modem (NET-LED)? Sonst `!ein`. Falsche Rate: `!suche` |
| „Datenverbindung: Fehler …, APN gesetzt?“ | Kein APN oder kein Netz: Modemtest `!internet`, dort steht der Befehl für den APN |
| „TCP-Verbindung zu …: Fehler 11 (Name nicht aufgelöst)“ | Name nicht aufgelöst: Netz da? Sonst `!ziel` mit einer IP-Adresse |
| „Sendepuffer des Modems voll“ | Das Netz ist langsamer als die UART. Baudrate senken oder schlechter Empfang |
| „Server hat X von Y Byte bekommen“ oder „keine Antwort vom Server“ (transparent) | Bytes unterwegs verloren, ohne Flusskontrolle zu schnell: Baudrate senken oder Befehlsmodus |
| „Modem antwortet bei keiner Rate“ nach `!baud` | Die Leitung schafft die neue Rate nicht, das Modem hat aber schon umgestellt. Am Steckbrett ging 3686400 nicht (14.12.2026), 921600 ging. Zurück: `!pwr 3000` (fährt das Modem herunter), ca. 10 s warten, `!ein`. Danach gilt wieder 115200 |
| Rate bei 921600 Baud nicht höher als bei 115200 | Dann bremst das Netz, nicht die UART. Empfang (`AT+CSQ`) und Band (`AT+CPSI?`) notieren |
