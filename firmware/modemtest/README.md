# Modemtest

AT-Test für das LTE-HAT der Steuerplatine über den ESP32 ([`docs/15`](../../docs/15-steuerplatine.md#modem-lte-hat-direkt-am-esp32), Testplan [`docs/06`](../../docs/06-testplan.md) Schritt 27). Am Steckbrett hängt das **A7670E Cat-1/GNSS HAT** (Waveshare 26631) am **Waveshare ESP32-S3-DEV-KIT-N8R8**. Derselbe Code läuft später auf der Platine, dafür wird nur die Pinliste getauscht.

Der ESP32 reicht die Konsole an die UART des Modems durch (115200 8N1). Eine Zeile mit Enter geht als AT-Befehl ans Modem, die Antworten erscheinen mit Zeitstempel, einige mit Erklärung (dBm, Netzstatus, Fehlertexte). Eigene Befehle beginnen mit `!`: Grundtest mit Zusammenfassung, SMS senden, Datenverbindung prüfen (APN, IP-Adresse, Ping, Webseite), Modem ein- und ausschalten, Schlaf über DTR. Ankommende SMS liest die Firmware selbst, Pulse an RI misst sie auf die Millisekunde, Störpulse fasst sie zusammen.

## Verdrahtung

Wie in `docs/15`, Übersicht in [`hardware/pinbelegung_vortest.svg`](../../hardware/pinbelegung_vortest.svg). Jede Signalleitung über 1 kΩ:

| HAT | Board | Wann |
|---|---|---|
| P2 GND | GND | zuerst |
| P2 RX (Modem empfängt) | GPIO 16 | zuerst |
| P2 TX (Modem sendet) | GPIO 17 | zuerst |
| P2 PWR | GPIO 11 | zuerst: `!ein` (das Modem startete im ersten Test nicht von selbst), `!pwr` |
| TP1 = RI (Litze anlöten) | GPIO 9 | für den RI-Test |
| TP2 = DTR (Litze anlöten) | GPIO 10 | für `!schlaf` und `!wach` |
| P2 5V, VBAT | frei lassen | |

PWR nie ohne Widerstand: R28 auf dem HAT ist 0 Ω, die Leitung geht direkt auf die Basis eines Transistors. PWR High heißt Taste gedrückt.

**Strom:** Das HAT bekommt eigenen Strom über seine USB-C-Buchse, von einem USB-Netzteil mit mindestens 2 A oder vom USB-A-Ausgang der NP-F-Akkuplatte (laut Aufdruck 5 V, 2,6 A), jeweils mit einem Kabel USB-A auf USB-C. Beim Senden zieht das Modem Spitzen bis 2 A, das schafft der ESP32 nicht. Der ESP32 bleibt am Mac. Gemeinsam ist nur GND. Laut Schaltplan startet das HAT das Modem beim Einstecken von selbst, im ersten Test (11.12.2026) antwortete es aber erst nach `!ein`.

**Reihenfolge:** Antenne anschrauben, SIM nur stromlos einlegen (PIN-Abfrage vorher im Handy abschalten), verdrahten, dann erst das Netzteil.

## Flashen

Das ersetzt die Kamerafirmware auf dem Board. Zurück: `pio run -e vortest -t upload` in `firmware/kameratest`.

```bash
cd firmware/modemtest
```

```bash
pio run -e vortest -t upload
```

```bash
pio device monitor -e vortest
```

- Den Monitor in diesem Ordner starten, sonst nimmt PlatformIO 9600 statt 115200 Baud. Die Konsole läuft über den CH343 (`monitor_port` in `platformio.ini`), der Upload über den nativen USB-Port.
- Läuft der Monitor, den Upload mit dem nativen Port starten, dann darf er offen bleiben: `pio run -e vortest -t upload --upload-port /dev/cu.usbmodem…` (in `pio device list` die Zeile mit 303A:1001). Ohne `--upload-port` erst den Monitor beenden (Strg+C).
- Bricht der Upload mit `termios.error: (22, 'Invalid argument')` ab: in `platformio.ini` die Zeile `upload_speed = 115200` einkommentieren.

## Bedienen

Was man tippt, geht erst mit Enter ans Modem. Das Echo des Modems blendet die Firmware aus. Im Protokoll heißt `>` ans Modem, `<` vom Modem, `!` eigener Befehl, `*` Hinweis der Firmware.

| Befehl | Wirkung |
|---|---|
| `AT…` | geht ans Modem, z. B. `AT+CSQ` |
| `!test` | Grundtest: `ATI`, SIM, Empfang, Netz (2G und LTE), Betreiber, Band, SMS-Speicher, RI-Einstellung; am Ende eine Zusammenfassung mit Hinweisen |
| `!sms <Nr> <Text>` | SMS senden (Textmodus, Zeichensatz IRA). Umlaute schreibt die Firmware aus (ä wird ae), höchstens 160 Zeichen |
| `!internet` | Datenverbindung prüfen: Netz, APN, IP-Adresse, Ping, Webseite, am Ende eine Zusammenfassung mit Hinweisen (siehe unten) |
| `!internet <URL>` | dasselbe mit einer anderen Seite (nur `http://`) |
| `!ein` | Modem einschalten: Antwortet es nicht, PWR 1 s drücken und bis 20 s warten. Zeigt, wie lange es bis zur ersten Antwort gebraucht hat |
| `!aus` | Modem mit `AT+CPOF` herunterfahren und prüfen, dass es nicht mehr antwortet |
| `!pwr <ms>` | PWR drücken: 1000 schaltet ein, 3000 schaltet aus (ab 2500 ms) |
| `!schlaf` | `AT+CSCLK=1`, dann DTR High: Das Modem schläft, sobald es nichts zu tun hat |
| `!wach` | DTR Low, dann `AT+CSCLK=0` |
| `!dtr 0` / `!dtr 1` | DTR setzen |
| `!ri` | Pegel an RI und die gemessenen Pulse |
| `!suche` | Baudrate des Modems suchen (115200, 9600 … 921600) |
| `!baud <Rate>` | Baudrate am ESP32 umstellen |
| `!5v 0` / `!5v 1` | nur auf der Platine: 5V_MODEM aus bzw. an |
| `!status` | Pins und Zustand |
| `!hilfe` | Liste der Befehle |

**SMS von Hand:** `AT+CMGF=1`, dann `AT+CMGS="<Nummer>"`. Nach dem Prompt `>` den Text tippen, Enter gibt eine neue Zeile in der SMS, Strg+Z sendet, ESC bricht ab. Das A7670E schickt `>` als eigene Zeile mit Zeilenende. Bis zum 11.12.2026 erkannte die Firmware ihn dann nicht und brach nach 10 s mit „kein Prompt“ ab, jetzt erkennt sie beides.

**Ankommende SMS:** Das Modem meldet sie mit `+CMTI: "SM",<Platz>`, die Firmware liest sie dann mit `AT+CMGR`. Sie bleiben auf der SIM: `AT+CMGD=<Platz>` löscht eine, `AT+CMGD=1,4` alle.

**Internet:** `!internet` fragt der Reihe nach das Netz ab (`AT+CPSI?`, `AT+CREG?`, `AT+CGREG?`, `AT+CEREG?`, `AT+CGATT?`), dann die Datenverbindung über Kontext 1 (`AT+CGDCONT?` mit dem APN, `AT+CGACT?`, `AT+CGPADDR=1` mit der IP-Adresse). Danach `AT+CPING` auf google.com mit 4 Paketen; kommt keins zurück, noch einmal auf 8.8.8.8 ohne Namensauflösung. Zum Schluss lädt sie mit `AT+HTTPINIT`, `AT+HTTPACTION=0` und `AT+HTTPREAD` Apples Prüfseite `http://captive.apple.com/hotspot-detect.html`, die mit „Success“ antwortet. Kommt etwas anderes, steht eine Vorschaltseite des Anbieters dazwischen (Datenoption fehlt?). Auf 2G baut die Firmware die Verbindung mit `AT+CGACT=1,1` selbst auf, wenn Kontext 1 angelegt ist. Sie bleibt danach stehen, `AT+CGACT=0,1` trennt sie. Auf LTE steht sie mit dem Einbuchen. Der Test braucht ein paar KB und meist unter 30 s. Ping und Webseite warten höchstens je 60 s. Ohne Verbindung (keine IP-Adresse) lässt sie beide weg: `AT+HTTPINIT` meldete am A7670E ohne Verbindung erst nach 12 s einen Fehler.

**APN:** Ohne Datenverbindung fehlt meist der APN, `!internet` nennt dann den Befehl. Im Telekom-Netz `AT+CGDCONT=1,"IP","internet.telekom"`, auch für congstar (Vodafone `web.vodafone.de`, o2 `internet`, andere Zweitmarken teils anders). Der APN bleibt im Modem gespeichert. Danach `AT+CFUN=4` und `AT+CFUN=1` (bucht neu ein), dann `!test` und `!internet`. Am 11.12.2026 war mit einer congstar-Prepaid-Karte ab Werk gar kein Kontext angelegt (`AT+CGDCONT?` antwortete nur `OK`, `!internet` meldet dann „Kontext 1 nicht angelegt“). Danach meldete das Modem über 20 min etwa fünfmal pro Minute `+CGEV: ME PDN DEACT 1` (Datenverbindung 1 vom Modem getrennt), vermutlich vergebliche Versuche ohne APN. Mit APN und `AT+CFUN=4`/`AT+CFUN=1` war das Modem 5 s später im LTE-Netz (Band 20, vorher nur 2G), `!internet`: Internet geht.

**Fehlertexte:** Die Firmware schickt beim Start, bei `!test` und bei `!internet` `AT+CMEE=2`, dann meldet das Modem Fehler als Text statt als Nummer (gilt bis zum Neustart des Modems).

## Prüfablauf (docs/06, Schritt 27)

1. GND, RX, TX und PWR verdrahtet, HAT am Netzteil: Meldet sich das Modem nicht nach ca. 8 s von selbst (`*ATREADY`, `+CPIN: READY`, `SMS DONE`, `PB DONE`, je nach Firmware), mit `!ein` einschalten (am 11.12.2026 nötig). `!test` und die Zusammenfassung abschreiben.
2. `!sms <eigene Handynummer> Test von der Falle`, kommt sie an?
3. Eine SMS vom Handy an die SIM: `+CMTI` erscheint, die Firmware liest sie.
4. `!internet`: Die Zusammenfassung zeigt Netz, APN, IP-Adresse, Ping und ob die Prüfseite kam. Ohne IP-Adresse den APN setzen (siehe „APN“).
5. TP1 angelötet: Bei der SMS aus Schritt 3 geht RI 120 ms auf Low (`RI wieder High nach 120 ms Low`). Gemessen am 11.12.2026: 115 bis 120 ms, obwohl `AT+CFGRI?` `0,60,120` meldet (laut Handbuch heißt 0 aus). Kommt kein Puls: `AT+CFGRI=1` (wird nicht gespeichert) und noch einmal. Ein Anruf hält RI Low, bis er endet oder `ATH` auflegt. Gemessen über LTE (11.12.2026): je `RING` (alle 6 s) 5,9 s Low und 0,1 s High. Bei einer SMS kommt `+CMTI` erst am Ende des RI-Pulses, `RING` gleich mit der fallenden Flanke.
6. `!aus`, die NET-LED geht aus. Dann `!ein`, die Firmware misst die Zeit bis zur ersten Antwort.
7. TP2 angelötet: `!schlaf`, nach einigen Sekunden den Strom am HAT messen (USB-Messgerät zwischen Netzteil und HAT), dann `!wach`. Eine SMS weckt das Modem auch im Schlaf, RI meldet sie.

Ergebnisse in die Tabelle „Steuerplatine: Modem-Vortest“ in `docs/06`.

**Strom erst nach `!aus` abziehen.** Laut SIMCom kann der Flash des Moduls Schaden nehmen, wenn die Versorgung wegfällt, während das Modem läuft. Mit `!aus` bleibt das HAT am Netzteil, das Modem ist aber aus. Zum Wiedereinschalten `!ein` (braucht PWR).

## Fehlersuche

- **Keine Antwort:** Power-LED am HAT an? NET-LED blinkt (Modem an)? Sonst `!ein`. GND verbunden? RX und TX gekreuzt (GPIO 16 an P2 RX)? Zum Probieren die beiden Kabel tauschen. `!suche` probiert andere Baudraten.
- **SIM nicht bereit** (`+CME ERROR: SIM not inserted` bzw. `SIM PIN required`): SIM stromlos neu einlegen, Richtung prüfen. Will sie die PIN (`+CPIN: SIM PIN`): PIN-Abfrage im Handy abschalten (für die Falle nötig, sie startet unbeaufsichtigt) oder einmal `AT+CPIN=<PIN>`. Nach drei falschen Eingaben ist die Karte gesperrt, dann hilft nur die PUK. Meldet `AT+CPIN?` `READY`, braucht es keine PIN (so die congstar-Karte am 11.12.2026).
- **Nicht im Netz** (`+CEREG: 0,2` sucht noch): Antenne dran? 1 bis 2 Minuten warten. `AT+CPSI?` zeigt das Band, `AT+CSQ` den Empfang.
- **Keine Datenverbindung** (`!internet`: keine IP-Adresse, „Kontext 1 nicht angelegt“ oder `AT+CGACT=1,1` meldet einen Fehler): APN setzen (siehe „APN“). Datenoption der SIM gebucht und aktiv?
- **Nur 2G** (`+CPSI: GSM…`, `+CEREG: 0,0`): APN gesetzt? Ohne APN blieb das A7670E am 11.12.2026 im 2G-Netz, mit APN und `AT+CFUN=4`/`AT+CFUN=1` ging es ins LTE-Netz. Sonst Empfang mit `!test` prüfen, Antenne am LTE-Anschluss (nicht an GNSS)? `AT+CNMP?` sollte 2 melden (automatisch), 13 heißt nur GSM: `AT+CNMP=2`.
- **SMS geht nicht raus** (`+CMS ERROR: 330`): Nummer der SMS-Zentrale fehlt, `AT+CSCA?` zeigt sie.
- **RI meldet sich ständig:** Ohne angelötete Litze hält ein interner Pull-up GPIO 9 auf High. Wackelt die Litze, gibt es Flanken. Beim Senden über 2G (etwa während `!internet`) kamen am 11.12.2026 Hunderte Störpulse, gemessen unter 1 bis 83 ms Low, alle Vielfache von 4,6 ms (Takt der GSM-Rahmen), die UART blieb sauber. Über LTE kam bei `!internet` kein Puls. Die Firmware fasst sie zusammen (`RI: danach noch … Pulse …`). Steht dort „steigende Flanke nicht angekommen“, sind es Spitzen von wenigen µs, deren steigende Flanke der Interrupt nicht mitbekam. Litze kurz halten und mit einer GND-Ader verdrillen.

## Auf der Steuerplatine

`pio run -e platine -t upload` über USB-C J4, die Konsole läuft dort über USB-CDC. PWR und DTR hängen am Port-Expander (TCA9535, P02 und P03), 5V_MODEM schaltet GPIO 10. Nach dem Start ist 5V_MODEM aus. `!ein` schaltet die 5 V ein. Laut Schaltplan startet das HAT das Modem dann von selbst, antwortet es nicht, drückt die Firmware PWR. `!aus` fährt es herunter und schaltet die 5 V erst ab, wenn es nicht mehr antwortet. **Jeder Neustart des ESP32, auch das Flashen, schaltet 5V_MODEM hart ab** (R4 zieht EN auf Low). Vorher `!aus`.
