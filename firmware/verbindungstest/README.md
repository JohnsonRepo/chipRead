# Verbindungstest (Falle ↔ Server ↔ Handy, über WLAN und LTE)

Diese Testfirmware verbindet den ESP32 über WLAN, bei Ausfall über das Modem, mit dem Fallenserver ([`server/`](../../server/README.md)). Das Handy steuert die Falle über die Web-App des Servers: Livebild, Foto, Ping und Auslösen. Ein Chipleser FK-134H (oder WL-134/ZC-134) meldet gelesene Chipnummern an die Web-App. **Auslösen ist nur simuliert**, es hängt kein Hubmagnet daran.

Plan in [`docs/15`](../../docs/15-steuerplatine.md#verbindung-zur-falle-stufe-1-wlan), Testablauf in [`docs/06`](../../docs/06-testplan.md) Schritt 29. Steht der Server im Internet, geht derselbe Weg über das A7670E (LTE), Schritt 38.

## Aufbau

- Steckbrett vom Vortest: Waveshare ESP32-S3-DEV-KIT-N8R8 mit OV7670. Die Pins kommen aus [`../kameratest/src/pins.h`](../kameratest/src/pins.h).
- Ohne Kamera gehen Ping, Auslösen und Ereignisse trotzdem.
- Das Modem (A7670E-HAT) ist der Ersatzweg ohne WLAN, siehe unten. Ohne Modem geht alles andere trotzdem. Pins aus [`../modemtest/src/pins.h`](../modemtest/src/pins.h).
- Der Taster **BOOT** des Boards meldet einen Fang (Test des Alarms).
- Der Chipleser ist optional, siehe unten.
- Ersatz für das Waveshare-Board ist ein ideaspark ESP32 mit anderen Pins und ohne Kamera, siehe „Ersatzboard ideaspark“.

## Chipleser FK-134H

Das gekaufte Lesemodul ist der Übergang, bis die Steuerplatine mit dem EM4095 da ist. Seit 23.12.2026 ist es das FK-134H (liest laut Entwickler mit der neuen Antenne viel besser), das ZC-134 bleibt Ersatz. Beide geben dasselbe 30-Byte-Paket aus, die Firmware ist gleich. Es hängt an **GPIO 12** (Leiste links, Nr. 18). Auf der Platine ist das derselbe Pin (`LESER_RX`). Schaltplan mit Kamera, Modem und Leser: [`hardware/schaltplan_vortest.svg`](../../hardware/schaltplan_vortest.svg).

| Lesemodul | FK-134H | ZC-134 | nach | Hinweis |
|---|---|---|---|---|
| GND | Pin 8 | J1 Stift 1 | GND-Schiene, dazu Akku − | gemeinsame Masse, sonst kommt kein Signal an |
| VCC (5–9 V) | Pin 9 | J1 Stift 2 | 8-V-Ausgang der NP-F-Platte (Stecker 5,5 × 2,1 mm) über Schalter und Sicherung 0,5 A, oder 9-V-Block | nie der 12-V-Ausgang, kein Wandler, nicht die 5 V des Boards. Der ESP32 hängt am selben Ausgang über einen Linearregler, nie über einen Schaltregler (der kostet viel Reichweite), das Modem an USB-A ([docs/15](../../docs/15-steuerplatine.md#vortest-auf-dem-steckbrett-seit-10122026), „Ein Akku für alles“) |
| TXD | Pin 5 | J1 Stift 4 | BAT85: Ring (Kathode) an TXD, andere Seite an GPIO 12. Dazu 10 kΩ von GPIO 12 nach 3V3 | **nie direkt**: TXD liegt in Ruhe bei ca. 4,5–4,7 V, der ESP32 verträgt 3,6 V |

Die Nummern der beiden Module nicht verwechseln: 8 V auf Pin 2 (Antenne) können das FK-134H zerstören. Am FK-134H gehören dazu die Antenne an Pin 1 und 2, 2,2 nF und der Trimmer bis 120 pF parallel von Pin 2 nach Pin 8, 10 Ω vor Pin 9 und 1000 µF an Pin 9/8 ([docs/12](../../docs/12-napfstation.md#kondensatoren-einlöten)).

1. FK-134H: Pin 1 ist am Pfeil „→ 1“, vor dem Einschalten Pin 8 und 9 auf eine Lötbrücke prüfen. Beim ZC-134 ist nicht beschriftet, welches Ende von J1 Stift 1 ist. Vorher stromlos bestimmen ([Tischtest](../tischtest/README.md#verdrahtung)), verpolt geht das Modul kaputt.
2. Alles verdrahten, GPIO 12 noch offen lassen. ESP32 und Modul einschalten und zwischen Diode und 10 kΩ gegen GND messen: ca. 3,3 V. Erst dann an GPIO 12 stecken.
3. `chip roh an` in der Konsole, Testchip senkrecht zur Antennenfläche an die Mitte der Antenne halten: Es kommen 30 Bytes, dann „Chip gelesen“, die LED blitzt weiß, und die Nummer steht in der Web-App.
4. Antenne mindestens 30 cm weg von Steckbrett, Kamera, Mac und Netzteilen und nicht auf Metall (Schätzwert, ausprobieren).

**Ohne Modul** prüft `chip test` den Weg bis aufs Handy: Die Nummer 999 000000000001 (Testcode) erscheint dort mit dem Zusatz „Test“.

**Was gemeldet wird:** Lesungen eines Chips mit weniger als 30 s Pause zählen als eine Sichtung. Die erste Lesung geht sofort an den Server, weitere höchstens alle 10 s als Nachtrag. Ohne Verbindung warten die letzten 16 Sichtungen im Arbeitsspeicher und gehen später mit ihrem Alter hinaus. Ein Neustart verliert sie, die Fallen-Firmware muss sie speichern.

**Leser und Kamera gleichzeitig:** Das Lesemodul sendet, solange es Strom hat. Für die Falle gilt: Livebild und Chiplesen nie gleichzeitig. Am Steckbrett geht beides zugleich, das ist zum Vergleichen gedacht (Bild und Reichweite mit und ohne den anderen).

Mit dem EM4095 ändert sich nur `src/leser.cpp` (Auswertung von DEMOD_OUT im ESP32), alles andere bleibt. Bis dahin hält die Firmware auf der Platine den EM4095 aus und erwartet ein fertiges Modul an J10 (Lötbrücke JP1 auf 2-3).

## Ersatzboard ideaspark

Seit 24.12.2026, weil das Waveshare-Board nicht mehr startet ([`docs/06`](../../docs/06-testplan.md), Protokoll). Das ideaspark ESP32 (ESP-WROOM-32, 0,96″-OLED, Micro-USB) hat kein PSRAM: **kein Livebild und kein Foto**. WLAN, Server, Chipleser, Modem, Fang per Taster BOOT und Updates sind eingebaut. Die Firmware ist gebaut, am Board aber noch nicht gelaufen. Das Display bleibt dunkel, diese Firmware benutzt es nicht.

**Die Kabel des Waveshare-Boards nicht einfach übernehmen, die Pins sind andere:**

| Signal | Waveshare | ideaspark (Aufdruck) | warum |
|---|---|---|---|
| TXD des Lesers, über BAT85 und 10 kΩ nach 3V3 | GPIO 12 | **D26** | GPIO 12 legt beim älteren ESP32 die Spannung des Flash fest. Liegt dort beim Einschalten High, startet das Board nicht |
| Modem, P2 RX, über 1 kΩ | GPIO 16 | TX2 (GPIO 17) | wie aufgedruckt |
| Modem, P2 TX, über 1 kΩ | GPIO 17 | RX2 (GPIO 16) | wie aufgedruckt |
| Modem RI, über 1 kΩ | GPIO 9 | D27 | GPIO 6–11 hängen hier am Flash |
| Modem DTR, über 1 kΩ | GPIO 10 | D32 | wie oben |
| Modem PWR, über 1 kΩ | GPIO 11 | D33 | wie oben |

1. Das Board zuerst **allein** an den Mac stecken, ohne ein Kabel vom Steckbrett.
2. Auf dem Board kann noch die Firmware vom Prüfstand oder der Napfstation liegen, samt gespeicherter Besuche. Vor dem Flashen sichern (Port mit `ls /dev/cu.usbserial*` nachsehen):

   ```bash
   /opt/homebrew/opt/platformio/libexec/bin/python ~/.platformio/packages/tool-esptoolpy/esptool.py --chip esp32 --port /dev/cu.usbserial-XXXX --baud 460800 read_flash 0 0x400000 ideaspark-sicherung.bin
   ```

   Die Sicherung enthält ein gespeichertes WLAN-Passwort im Klartext: nicht ins Repo legen.
3. `pio run -e ideaspark -t upload`, dann WLAN einrichten (unten, mit dem Port des ideaspark), `server https://<Name>` und neu koppeln. Der Server führt es als neue Falle.
4. Erst dann den Leser: GND verbinden, seinen Strom einschalten, zwischen Diode und 10 kΩ gegen GND messen. Bei höchstens 3,3 V an D26 stecken.
5. Strom für das Board nur über Micro-USB. An VIN nie mehr als 5 V und nie zugleich mit USB.

## Ersatzweg SMS: kein WLAN, dann das Modem

Dieser Abschnitt gilt, solange der Fallenserver im WLAN steht (Mac). Mit dem Mietserver kommt der nächste Abschnitt dazu.

Findet die Falle 60 s lang kein WLAN, startet sie das Modem und meldet sich per SMS (seit Firmware 1.3.0, Hintergrund in [`docs/15`](../../docs/15-steuerplatine.md#ersatzweg-über-das-modem-23122026)).

**Einrichten** (einmal, in der Konsole; die Nummer liegt danach nur im NVS des ESP32):

```
modem nummer +49...     deine Handynummer, auch 01... geht
modem test              startet das Modem, schickt eine SMS, schaltet es wieder aus
```

Verdrahtung wie im Modemtest: P2 RX an GPIO 16, TX an 17, PWR an 11 (je über 1 kΩ), GND gemeinsam, eigener Strom am HAT. RI und DTR braucht der Ersatzweg nicht. SIM ohne PIN-Abfrage.

**Was die Falle schickt** (nur an diese eine Nummer):

| Anlass | SMS (Beispiel) |
|---|---|
| WLAN weg | `Testfalle: Kein WLAN, Meldungen kommen jetzt per SMS.` (höchstens alle 6 h) |
| Fang, Chip | `Testfalle: Tuer zu (Test: Taster BOOT), gerade eben. Chip 276 098100123456, vor 1 min.` |
| Du schickst `status` | `Testfalle: Kein WLAN. Handynetz gut. Laeuft seit 1 h 5 min. Letzter Chip …` |

- **Zurück zum WLAN** geht sie erst, wenn der Fallenserver wieder antwortet, nicht schon mit dem WLAN allein. Dann fährt sie das Modem herunter. Der Server bekommt Fang und Chipnummern trotzdem, mit der richtigen Zeit.
- **Kosten:** höchstens 12 SMS je Stunde, mit Fängen 20. Derselbe Chip kommt höchstens einmal je Stunde. Mehreres steht in einer SMS.
- **Sicherheit:** Sie nimmt nur `status` an, und nur von der gespeicherten Nummer. Auslösen geht per SMS nicht. SMS anderer Absender bleiben auf der SIM liegen.
- Klappt eine SMS nicht, versucht sie es nach 30 s, 1, 2, 5 und dann alle 10 min wieder.
- **Grenzen:** Ist das WLAN da, aber der Server aus, kommt keine SMS. Ein Neustart verliert, was noch nicht gemeldet ist.

**Testen, ohne den Router auszuschalten:** `wlan aus`, nach 60 s startet das Modem. Zurück mit `wlan an`.

## Mietserver: Web-App auch über das Handynetz

Seit Firmware 1.4.0. Der Server muss dafür im Internet stehen ([`server/README.md`](../../server/README.md#auf-dem-mietserver)). Hintergrund in [`docs/15`](../../docs/15-steuerplatine.md#stufe-2-web-app-über-lte-24122026), Test in [`docs/06`](../../docs/06-testplan.md) Schritt 38.

**Umstellen** (einmal, in der Konsole):

```
server https://falle.example.org
```

Dann in der Web-App „Neue Falle hinzufügen“ (bei der ersten Falle auf der Startseite, danach unter Hilfe → Technik) und kurz darauf „Ja, hinzufügen“ tippen. Zurück zum Mac: `server auto`, dann neu koppeln.

- **Weg:** Zuerst immer das WLAN. Fehlt es 60 s oder antwortet der Server darüber nicht (WLAN ohne Internet), startet das Modem, und die Web-App geht über LTE weiter: Livebild, Foto, Ping, Tür schließen, Chipnummern. Alle 5 min und nach jeder neuen WLAN-Verbindung probiert die Falle das WLAN wieder. Antwortet der Server, geht sie zurück und schaltet das Modem aus.
- **SMS:** Ein Fang geht über LTE **zusätzlich** per SMS hinaus, weil die Web-App das gesperrte Handy nicht weckt. Chipnummern kommen nur dann per SMS, wenn auch über LTE länger als 2 min kein Server antwortet. Ohne gespeicherte Handynummer geht nur die Web-App.
- **Verschlüsselung:** TLS 1.2, auch im WLAN. Die Falle prüft Name und Zertifikat des Servers gegen die Stammzertifikate von Let's Encrypt (`src/stammzertifikate.h`), andere nimmt sie nicht an. Das Ablaufdatum prüft sie nicht.
- **Schlüssel:** Wechselt die Falle von oder zu einem Server im Internet, vergisst sie ihren Schlüssel und muss neu gekoppelt werden.
- **Datenmenge:** in Ruhe ca. 2–3 MB am Tag, ein Livebild mit 320 × 240 ca. 1 MB je Minute (am Rechner gemessen, siehe `docs/06`).
- **Updates** nur über WLAN.

Aufbau: `src/strecke.cpp` ist der eine Weg zum Server (WLAN oder Modem, mit und ohne TLS), `lib/tls` die Verschlüsselung (mbedTLS im ESP32), `lib/modemsms/modemnetz.cpp` die Verbindung über die Socket-Befehle des A7670E.

## Flashen

Vor dem ersten Mal den Schlüssel für Updates anlegen, sonst nimmt die Firmware später keine an: `python3 server/firmware_paket.py schluessel` (im Hauptordner des Repos, Erklärung in [`server/README.md`](../../server/README.md#firmware-updates)).

```bash
cd firmware/verbindungstest
pio run -e vortest -t upload
```

- Hochladen über den nativen USB-Port (303A:1001). Die Konsole läuft über den CH343: `pio device monitor -e vortest`, in diesem Ordner starten.
- Die Firmware gibt getippte Zeichen nicht zurück, der Monitor zeigt sie selbst an (`monitor_echo`).
- Für die Platine `-e platine`, dort läuft die Konsole über USB-CDC. Für das Ersatzboard `-e ideaspark`, Hochladen und Konsole über seinen einen USB-Port.
- Ab 1.2.0 hat der Flash zwei Programmplätze (`default_8MB.csv`). WLAN-Daten und Kopplung liegen an derselben Stelle wie in 1.0 und 1.1 und sollten beim Flashen bleiben.
- Tests ohne Hardware: `pio test -e native` (89 Tests: HTTP, Adressen und Textformat in `lib/verbindung`, Chipsichtungen in `lib/sichtungen`, Firmware-Pakete in `lib/firmwarepaket`, SMS und Internet des Modems gegen einen Nachbau in `lib/modemsms`, Umschalten und SMS-Texte in `lib/smsweg`). Der Parser des Lesemoduls kommt aus `../tischtest/lib/fdxb`.

## Updates über den Server

Nach dem ersten Flashen kommen neue Versionen über den Fallenserver: Version in `src/version.h` erhöhen, packen, in der Web-App hochladen und starten (Schritte in [`server/README.md`](../../server/README.md#firmware-updates), Hintergrund in [`docs/15`](../../docs/15-steuerplatine.md#updates-über-den-server-17122026)).

- Die Falle nimmt nur Pakete an, die mit deinem Schlüssel signiert, für dieses Gerät gebaut und neuer als die laufende Firmware sind.
- Während des Ladens blinkt die LED türkis. Die alte Firmware bleibt im anderen Programmplatz liegen.
- Nach dem Neustart läuft die neue 5 min auf Probe. Antwortet der Server, bleibt sie. Sonst, bei einem Absturz oder mit RST, startet wieder die alte.
- `update` in der Konsole zeigt Version, Programmplatz und ob Updates gehen.
- Kamera und Chipleser: Die Kamera steht während des Ladens. Noch nicht gemeldete Chipnummern schickt die Falle vor dem Neustart.

## WLAN einrichten

Das Passwort nicht in die Konsole tippen, sonst steht es im Terminal. Besser das Werkzeug der Teststation nehmen. Es fragt das Passwort verdeckt ab und schickt es über USB:

```bash
/opt/homebrew/opt/platformio/libexec/bin/python firmware/teststation/tools/wlan_einrichten.py /dev/cu.usbmodem5B900936271
```

- Der serielle Monitor darf dabei nicht laufen.
- Der Port ist der des CH343 am Steckbrett. `ls /dev/cu.usbmodem*` zeigt die Ports.
- Name und Passwort liegen danach nur im NVS des ESP32 (Namensraum `verbindung`). Die Firmware gibt das Passwort nie aus.
- Nur 2,4 GHz.

## Ablauf

1. Server auf dem Mac starten: `python3 server/fallenserver.py`. Beim ersten Mal das Passwort der Web-App festlegen und die Firewall-Frage mit „Erlauben“ beantworten.
2. Firmware flashen, WLAN einrichten, Monitor starten. Die Falle verbindet sich mit dem WLAN und sucht den Server per Bonjour.
3. In der Web-App (Adresse zeigt der Server beim Start) erscheint „Neue Falle gefunden“. „Ja, hinzufügen“ tippen (die Konsole nennt den Knopf noch „Zulassen“). Die Falle speichert ihren Schlüssel und bleibt gekoppelt, auch nach einem Neustart.
4. Testen und in `docs/06` eintragen:
   - **Ping:** Zeit vom Tippen bis zur Quittung (Hilfe → Technik → „Letzte Befehle“).
   - **Livebild** 320 × 240 und 640 × 480: Bilder/s und kB/s unter dem Bild (vorher unter Hilfe → Technik einschalten, dort steht auch die Bildgröße), Zusammenfassung in der Konsole.
   - **Foto** in beiden Größen.
   - **Tür schließen:** erscheint nur während des Livebilds (ohne Bild: „Auslösen“ unter Technik). LED blinkt rot, die Web-App meldet „Test erfolgreich“.
   - **Taster BOOT:** „Die Falle ist zu!“ erscheint rot in der Web-App. Wie lange dauert es?
   - **Chip:** Testchip an die Antenne, Nummer und Zeit in der Web-App prüfen, Namen vergeben (`docs/06` Schritt 30).
   - **Server neu starten** (Strg+C, wieder starten): Die Falle verbindet sich von selbst wieder, ohne neue Kopplung.
   - **Handy sperren** während des Livebilds: Nach 30 s ohne Zuschauer endet es von selbst.
   - **WLAN** kurz weg (Falle weit weg tragen oder Router neu starten): Die Falle verbindet sich wieder.

## LED (RGB auf dem Board)

| Farbe | Zustand |
|---|---|
| aus | kein WLAN eingerichtet |
| blau | verbindet mit dem WLAN |
| türkis | sucht den Fallenserver |
| gelb | wartet auf „Ja, hinzufügen“ in der Web-App |
| grün | gekoppelt, wartet auf Befehle (dunkler bei Verbindungsfehlern) |
| magenta | Livebild läuft |
| türkis blinkend | lädt ein Update |
| rot blinkend | Auslösen (nur simuliert) |
| kurz weiß | Chip gelesen |
| orange blinkend | kein WLAN, Modem startet oder sucht ein Netz (langsam: Fehler, Pause) |
| orange | kein WLAN, bereit für SMS |

## Konsole

Befehle mit oder ohne `!`.

| Befehl | Wirkung |
|---|---|
| `status` | WLAN, Server, Kopplung, Kamera, freier Speicher |
| `wlan` | WLAN-Zustand (das Passwort wird nie angezeigt) |
| `wlan name <SSID>`, `wlan passwort <…>` | WLAN-Daten speichern. Besser mit `wlan_einrichten.py`, siehe oben. |
| `wlan suchen` | Netze in Reichweite mit Empfang |
| `wlan loeschen` | WLAN-Daten löschen |
| `wlan aus`, `wlan an` | WLAN abschalten, um den Ersatzweg zu testen. Gilt bis zum Neustart |
| `modem` | Ersatzweg: Zustand, Empfang, letzter Fehler (die Handynummer nur gekürzt) |
| `modem nummer <+49…>`, `modem nummer loeschen` | Handynummer für die SMS. Ohne Nummer bleibt das Modem aus |
| `modem test` | Modem starten, eine SMS schicken, wieder ausschalten |
| `modem an\|aus` | Ersatzweg erlauben oder abschalten, bleibt gespeichert |
| `modem apn <Name>\|auto` | APN fest setzen. `auto`: `internet.telekom`, falls das Modem noch keinen hat |
| `modem roh an\|aus` | alle Zeilen vom und zum Modem zeigen (enthält die Handynummer) |
| `server` | gefundenen Fallenserver anzeigen |
| `server <Adresse> [Port]` | Server fest eintragen, falls Bonjour nicht geht, z. B. `server 192.168.1.20` |
| `server https://<Name>[:Port]` | Server im Internet, siehe „Mietserver“ |
| `server auto` | wieder per Bonjour suchen |
| `koppeln` | Schlüssel vergessen und neu koppeln (auch nach „Ablehnen“) |
| `name <Text>` | Name in der Web-App, gilt ab der nächsten Kopplung |
| `ereignis [art] [text]` | Ereignis melden, ohne Angabe ein Fang (wie Taster BOOT) |
| `chip` | Chipleser: empfangene Bytes, Lesungen, Prüfsummenfehler, letzte Nummer, was noch zu melden ist |
| `chip test [Nummer]` | Lesung nachmachen, ohne Modul. Erscheint in der Web-App als Test |
| `chip roh an\|aus` | empfangene Bytes des Lesemoduls als Hex zeigen |
| `update` | Firmware, Gerät, Programmplatz (app0 oder app1), Probelauf, ob Updates über den Server gehen |
| `kamera [vga\|qvga]` | ein Bild holen und umwandeln, ohne Senden |
| `testbild balken\|verlauf\|aus` | Testbild aus dem Sensor statt Kamerabild. Es entsteht digital im Sensor: Störungen darin kommen aus der Übertragung (Kabel, Takt), Rauschen nur im Kamerabild aus dem Sensor (wenig Licht). In den 8 Balken führen D5–D7, D3–D4 und D0–D2 je denselben Pegel, eine vertauschte oder lose Leitung darin fällt nicht auf; im Verlauf wechseln alle |
| `leitungen` | wertet 5 Bilder aus: wie oft jede Datenleitung D0–D7 zur Zeile darüber wechselt und wie viele Pixel springen. Mit `testbild verlauf` sollten alle Werte klein sein, ein einzelner hoher Wert zeigt das Kabel mit Wackelkontakt |
| `ruhig [an\|aus]` | Livebild nur aus Bildern, deren Aufnahme nach dem letzten Senden begann (Standard aus). Zum Vergleich, ob das Senden über WLAN die Kamera stört; am Steckbrett half es nicht (14.12.2026) und halbiert die Bildrate |

Nach jedem Livebild steht in der Konsole eine Zusammenfassung: Bilder/s, kB je Bild, kB/s und die Zeiten je Bild für Holen, JPEG und Hochladen.

## Fehlersuche

| Meldung | Ursache, was tun |
|---|---|
| „Noch kein Fallenserver gefunden“ | Läuft `server/fallenserver.py` im selben WLAN? Bonjour kann im Gäste-WLAN oder hinter manchen Repeatern gesperrt sein, dann `server <IP des Macs>`. |
| „keine Verbindung zum Server (läuft er? macOS-Firewall?)“ | In den Systemeinstellungen unter Netzwerk und Firewall Python erlauben. Oder der Server ist beendet. |
| „Kopplung in der Web-App abgelehnt“ | Mit `koppeln` neu anfragen |
| „Der Server nimmt gerade keine neue Falle an“ | Mietserver: in der Web-App auf „Neue Falle hinzufügen“ tippen (Startseite oder Hilfe → Technik), das gilt 10 min |
| „Name des Servers nicht gefunden (WLAN ohne Internet?)“ | Adresse prüfen (`server`). Stimmt sie, hat das WLAN kein Internet, nach 60 s übernimmt das Modem |
| „nicht der richtige Server“, „Verschlüsselung gescheitert“ | Adresse prüfen. Der Server braucht ein Zertifikat von Let's Encrypt für genau diesen Namen |
| „Der Server kennt die Falle nicht (mehr)“ | Sie wurde in der Web-App entkoppelt, oder der Datenordner des Servers ist neu. Die Falle fragt von selbst neu an. |
| „WLAN: keine Verbindung … Passwort falsch?“ | `wlan_einrichten.py` noch einmal laufen lassen, 2,4-GHz-Netz prüfen (`wlan suchen`) |
| Kamera: „Start gescheitert“ | Verkabelung mit dem Kameratest prüfen (Leitungstest). Ping und Auslösen gehen trotzdem. |
| „Chip … nicht gemeldet: Der Fallenserver ist zu alt“ | Es läuft noch der Server von vorher. Mit Strg+C beenden und neu starten, Passwort und Kopplung bleiben. Die Falle schickt die Nummer dann nach. |
| `chip` zeigt „Leitung dauernd Low“ | Diode verpolt, oder das Modul hat keinen Strom und zieht die Leitung nach unten |
| `chip` zeigt „noch keine Daten“, obwohl das Modul piept oder blinkt | TXD ist nicht verbunden, GND fehlt oder TXD sitzt am falschen Stift. „Leitung High“ zeigt der ESP32 auch ganz ohne Modul. |
| Viele Prüfsummenfehler | Störungen auf der Leitung: Kabel kürzen, GND prüfen, Antenne weiter weg |
| „Updates über den Server: nein (kein Schlüssel eingebaut)“ | `firmware_paket.py schluessel` fehlte beim Bauen. Schlüssel anlegen und einmal per USB flashen. |
| Update „Signatur falsch“ | Das Paket ist mit einem anderen Schlüssel signiert oder verändert. Neu packen; wurde der Schlüssel neu angelegt, einmal per USB flashen. |
| Update „Gescheitert: kein Kontakt zum Server im Probelauf“ | Die neue Firmware erreichte den Server 5 min lang nicht. Lief er? Sonst die neue Version per USB flashen und in der Konsole ansehen. |
| „Modem antwortet nicht“ | Hat das HAT Strom? RX und TX vertauscht? PWR an GPIO 11? Lief vorher der Livetest mit schnellerer UART (`!baud`), das HAT mit dessen `!aus` herunterfahren und neu starten |
| „SIM nicht erkannt“, „Die SIM will die PIN“ | SIM nur stromlos stecken, Sitz und Richtung prüfen. PIN-Abfrage im Handy abschalten |
| „Noch kein Mobilfunknetz“ | Antenne am LTE-Anschluss (nicht GNSS)? Ans Fenster stellen. Genauer mit `!test` im [Modemtest](../modemtest/README.md) |
| Am Android-Handy öffnet `….local` nicht | Die IP-Adresse aus der Startmeldung des Servers nehmen |

## Datenschutz

Mit dem Server auf dem Mac gehen die Bilder nur durchs eigene WLAN. Mit dem Mietserver gehen sie verschlüsselt durchs Internet und kurz über diesen Server. Der Server hält nur das letzte Bild im Arbeitsspeicher und speichert keine Bilder. Chipnummern und Namen der Katzen speichert er bei sich, außerhalb des Repos. Das WLAN-Passwort und die Handynummer für die SMS stehen nur im NVS des ESP32, der Schlüssel der Falle im NVS und als Hash beim Server.
