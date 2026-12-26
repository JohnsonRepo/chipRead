# Fallenserver mit Web-App

Der Fallenserver verbindet die Falle mit dem Handy, auf iPhone und Android gleich, ohne App aus dem Store. Hintergrund und Plan stehen in [`docs/15`](../docs/15-steuerplatine.md#verbindung-zur-falle-stufe-1-wlan), der Testablauf in [`docs/06`](../docs/06-testplan.md) Schritt 29.

```
Handy (Browser) ──HTTP──▶ Fallenserver (Mac) ◀──HTTP── Falle (ESP32, firmware/verbindungstest)
                          server/fallenserver.py         oder server/simulator.py
```

Die Falle baut die Verbindung zum Server auf und fragt dort nach Befehlen. Das Handy erreicht die Falle nie direkt. So geht es auch über LTE, wo die SIM hinter der NAT des Anbieters steckt.

Es gibt zwei Orte für den Server, Protokoll und Web-App sind gleich:

| | Im eigenen WLAN (Stufe 1) | Auf dem Mietserver (Stufe 2) |
|---|---|---|
| Läuft auf | Mac, solange das Programm offen ist | Server im Internet, immer |
| Web-App | nur im selben WLAN, HTTP ohne Verschlüsselung | von überall, HTTPS |
| Falle | WLAN | WLAN, und über LTE, wenn das WLAN ausfällt (Firmware ab 1.4.0) |
| Anleitung | „Starten“ | „Auf dem Mietserver“ |

**Den Port des Servers auf dem Mac nie im Router nach außen freigeben**, dort ist nichts verschlüsselt.

## Starten

Nur die Standardbibliothek von Python 3 ist nötig.

```bash
python3 server/fallenserver.py
```

- Beim ersten Start fragt der Server nach einem **Passwort für die Web-App** (mindestens 8 Zeichen, wird nicht angezeigt). Gespeichert wird nur ein Hash (PBKDF2). Neues Passwort: `--passwort`, dabei werden alle Handys abgemeldet.
- Für den Bereich „Service“ gibt es ein **zweites Passwort**, siehe [Servicebereich](#servicebereich). Ohne dieses Passwort bleibt der Bereich zu.
- Daten liegen in `~/.chipread/fallenserver/fallenserver.json`, also außerhalb des Repos: Passwort-Hash, Sitzungen, gekoppelte Fallen (deren Schlüssel nur als Hash), die letzten 500 Chipsichtungen, die Namen der Katzen und die letzten 200 Fänge. Bilder speichert der Server nicht, er hält nur das letzte Bild jeder Falle im Arbeitsspeicher.
- Port 8090 (`--port`). Der Server meldet sich per Bonjour als `_chipread-falle._tcp`, so findet ihn die Falle von selbst (`--ohne-bonjour` schaltet das ab).
- **macOS-Firewall:** Beim ersten Start fragt macOS eventuell, ob Python eingehende Verbindungen annehmen darf. Ohne „Erlauben“ erreichen Handy und Falle den Server nicht.
- Beim Start zeigt der Server die Adresse für das Handy, z. B. `http://192.168.1.20:8090`. Android-Handys kennen oft keine `.local`-Namen, deshalb die IP-Adresse nehmen.

- Nach einer neuen Fassung des Servers: mit Strg+C beenden und neu starten, dann die Web-App im Handy neu laden. Passwort, Kopplungen und Namen bleiben.

## Am Handy

1. Im gleichen WLAN die angezeigte Adresse öffnen (Mietserver: von überall die Adresse mit `https://`) und mit dem Passwort anmelden. Die Anmeldung gilt 30 Tage.
2. Optional als Symbol auf den Startbildschirm legen: iPhone in Safari über „Teilen“ und „Zum Home-Bildschirm“, Android in Chrome über das Menü und „Zum Startbildschirm hinzufügen“. Über HTTP ist das nur ein Lesezeichen mit Symbol. Eine echte installierte Web-App mit Mitteilungen (Web Push) braucht HTTPS, also den Mietserver, und ist noch nicht gebaut.
3. Mietserver: zuerst auf „Neue Falle hinzufügen“ tippen (bei der ersten Falle auf der Startseite, danach unter Hilfe → Service). Meldet sich eine neue Falle an, erscheint „Neue Falle gefunden“. Mit „Ja, hinzufügen“ wird die Falle gekoppelt.

Die Web-App ist für Vereinsmitglieder gedacht, die sich mit der Technik nicht auskennen (Vorgabe 22.12.2026). Deshalb stehen in den vier Bereichen unten keine Messwerte und keine Fachwörter. Alles, was man nur zum Einrichten, Testen und Warten braucht, steht getrennt davon unter **Hilfe → Service**, mit eigenem Passwort.

| Bereich | Was dort steht |
|---|---|
| **Falle** | Oben in einem Satz, wie es der Falle geht (Tabelle unten). Darunter der Blick in die Falle (Livebild oder Foto), die zuletzt erkannte Katze und Akku, Tür, Schalter und Empfang in Worten. Bei mehreren Fallen wählt man oben eine aus. |
| **Katzen** | Alle Katzen, deren Chip gelesen wurde, die letzte zuerst. Antippen: Name geben, Nummer kopieren, Hinweis auf TASSO und FINDEFIX. Der Name gilt für alle Fallen. |
| **Verlauf** | Fänge und Chiplesungen nach Tagen. Wird ein Chip mit weniger als 30 s Pause wieder gelesen, ist das ein Eintrag mit „von … bis“. Wie oft gelesen wurde und die genaue Zeit stehen unter **Hilfe → Service → Letzte Chiplesungen** |
| **Hilfe** | Falle aufstellen, was bei einem Fang zu tun ist, was der Chip sagt, keine Verbindung, Symbol auf dem Startbildschirm, Handy abmelden |

**Lage der Falle.** Der Server leitet sie her (`_lage()` in `fallenserver.py`), die Web-App zeigt sie mit Farbe, Zeichen und Text:

| Lage | Anzeige | Wann |
|---|---|---|
| `fang` | rot, „Die Falle ist zu!“ mit den nächsten drei Schritten | nach dem Ereignis `fang`, bis jemand „Die Falle ist wieder leer“ tippt oder die Falle wieder scharf ist. Steht in der Datei, ein Neustart des Servers vergisst sie nicht. Auf allen anderen Seiten erscheint oben ein roter Balken. |
| `bereit` | grün, „Falle ist bereit“ | die Falle meldet `scharf=ja` |
| `startet` | gelb, „Falle ist gleich bereit“ | `scharf=gleich` (60 s nach dem Knopf) |
| `aus` | gelb, „Falle ist nicht bereit“ mit Grund (`hinweis`) | `scharf=nein` |
| `getrennt` | grau, „Keine Verbindung zur Falle“, nach 5 min die Bitte hinzufahren | 40 s kein Kontakt |
| `update` | weiß, „Falle wird aktualisiert“ | Update läuft |
| `unbekannt` | weiß, „Falle ist verbunden“, Testversion | die Falle meldet `scharf` nicht. So ist es bei `firmware/verbindungstest`. |

Erreicht das Handy den Server nicht, steht dort „Dein Handy ist nicht verbunden“. Ein altes „bereit“ bleibt dann nicht stehen.

**Livebild und Tür schließen:** Das Livebild läuft 2 min oder endet, wenn 30 s niemand zuschaut. Der Knopf „Tür jetzt schließen“ erscheint **nur, solange das Livebild läuft**, und fragt noch einmal nach. Kommt der Befehl nicht innerhalb von 30 s bei der Falle an, verfällt er, damit die Tür nicht später fällt, wenn niemand mehr hinsieht. **Mit der Testfirmware ist das Auslösen nur simuliert:** Die LED blinkt rot, ein Hubmagnet hängt nicht daran. Die Web-App sagt das dazu.

**Keine Mitteilungen:** Aufs gesperrte Handy kommt von der Web-App nichts, die Hilfe weist darauf hin. Dafür ist die SMS da (bisher nur, wenn die Falle über das Handynetz läuft).

Die Dateien: `web/app.js` (einfache Ansichten), `web/service.js` (Service: Anmeldung und Messwerte), `web/technik.js` (Service: Ping, Updates, Name, Protokoll), `web/basis.js` (gemeinsame Hilfen), `web/stil.css`. Kein Framework, keine fremden Dateien.

## Servicebereich

Für die Person, die die Falle baut und wartet (Wunsch des Entwicklers 26.12.2026). Die Messwerte sind für die **Steuerplatine** gedacht. Die Testfirmware am Steckbrett liefert keine, der Rest des Bereichs geht auch mit ihr.

**Passwort festlegen** (mindestens 8 Zeichen, anders als das der Web-App, wird nicht angezeigt). Auf dem Mac den Server vorher mit Strg+C beenden:

```bash
python3 server/fallenserver.py --service-passwort
```

Auf dem Mietserver:

```bash
ssh -t root@<Server> chipread-passwort service
```

**Anmelden:** in der Web-App unter Hilfe → Service, oder gleich im Anmeldefenster über „Zum Service“. Das gilt 12 h, die normale Anmeldung bleibt danach bestehen. Nach 10 falschen Versuchen ist der Service für diese Adresse gesperrt, unabhängig von der normalen Anmeldung. Ein neues Service-Passwort beendet alle Service-Anmeldungen.

**Was nur dort geht:** Messwerte, Probeauslösung, Ping, Firmware und Updates, Name ändern, Falle entfernen, Protokoll, letzte Befehle und Chiplesungen, Bildgröße auf diesem Handy. Updates, Entfernen, Umbenennen und alles rund um die Messwerte lehnt der Server ohne Service-Anmeldung ab. Neue Fallen hinzufügen, Livebild und „Tür jetzt schließen“ gehen weiter mit dem normalen Passwort.

### Messwerte

„Messung starten“ schaltet den Leser ein, die Falle schickt dann jede Sekunde neue Werte. Die Messung endet nach 10 min, 30 s nach dem Schließen der Seite oder wenn jemand das Livebild startet. Die letzten Werte bleiben gespeichert, der Verlauf behält die letzten 200 Einträge.

| Gruppe | Werte | Wozu |
|---|---|---|
| Antenne und Leser | Resonanz in kHz, daraus die Induktivität und ein Vorschlag für die Kondensatoren (C26, C30, C31). Lesequote und Prüfsummenfehler mit Testchip, Störungen ohne Chip | Spule abgleichen, Bruch, Feuchtigkeit und Störer finden |
| Lichtschranken | Signal in mV, wievielfach über der Schwelle, Fremdlicht, je für Tür, Eingang und hinten | ausrichten, Schmutz, Sonne |
| Akku | in Ruhe, mit eingeschaltetem Leser, tiefster Wert seit dem Start | alter Akku, schlechter Kontakt |
| Letzte Auslösung | Spannungseinbruch beim Magnetpuls, Zeit bis zum Türkontakt, Anzahl | Magnet, Kabel, klemmende Tür |
| Schalter und Taster | AUTO/FUNK, Türkontakt, Taster, Fernbedienung. Der Haken kommt, wenn in dieser Messung beide Stellungen da waren | Verdrahtung prüfen |
| Steuerung | Grund des letzten Neustarts, Zähler, Spannungseinbrüche, Temperatur im Chip, freier Speicher | Abstürze, Hitze |

- **Die Grenzen für „in Ordnung“ und „auffällig“ sind vorläufig.** Sie stehen in `GRENZEN` in `messwerte.py`, kommen aus Schaltplan und Datenblättern und sind noch an keiner Platine gemessen.
- **Sollwerte:** nach dem Einbau, wenn alles stimmt, „Als Sollwerte speichern“. Spätere Messungen vergleicht die App damit, das ist verlässlicher als die festen Grenzen.
- **Platine:** Beschriftung (z. B. „Platine 2“) und die Kapazität von C25 bis C31 zusammen, ab Werk 2420 pF. Nach dem Löten ändern, sonst stimmen Induktivität und Vorschlag nicht. Beschriftung, Sollwerte und Verlauf bleiben, auch wenn die Falle entfernt und neu gekoppelt wird.
- **Probeauslösung:** Die Tür fällt wirklich. Sie geht nur, wenn die Falle nicht scharf ist und kein Fang offen ist, und erst, wenn jemand innerhalb von 60 s **vor Ort den Taster drückt**. Die Falle prüft das selbst noch einmal, auch die Türschranke. Als Fang zählt sie nicht.

Nicht enthalten: Antennenstrom und Antennenspannung (dafür hat die Platine keine Messstelle, Oszilloskop), Gesamtstrom (Multimeter), Werte von Modem und Kamera und eine geführte Prüfung Schritt für Schritt.

## Auf dem Mietserver

Auf dem Server laufen zwei Programme: **Caddy** nimmt HTTPS an und holt das Zertifikat (Let's Encrypt) selbst, dahinter läuft der Fallenserver ohne root-Rechte, von außen nicht direkt erreichbar. Offen sind nur SSH, HTTP (leitet auf HTTPS um) und HTTPS.

**Einrichten** (Ubuntu, SSH-Zugang als root, vom Mac aus):

```bash
bash server/mietserver/hochladen.sh root@<Server> falle.example.org
ssh -t root@<Server> chipread-passwort
```

- Der Name muss schon auf die IP-Adresse des Servers zeigen. Ohne eigene Domain geht zum Testen `<IP mit Bindestrichen>.sslip.io`, z. B. `192-0-2-1.sslip.io` (ein kostenloser Dienst, der nur den Namen auflöst).
- `chipread-passwort` fragt das Passwort der Web-App verdeckt ab. Vorher kann sich niemand anmelden. Später ändert derselbe Befehl es, dabei werden alle Handys abgemeldet. Mit `service` dahinter legt er das Passwort für den [Servicebereich](#servicebereich) fest.

**Neue Fassung aufspielen:** `bash server/mietserver/hochladen.sh root@<Server>`. Passwort, Kopplungen, Namen und Fänge bleiben.

**Auf eine eigene Domain umziehen:** beim Anbieter der Domain einen A-Eintrag auf die IP-Adresse des Servers setzen, `hochladen.sh` mit dem neuen Namen aufrufen, dann an jeder Falle in der Konsole `server https://<Name>`. Weil der Schlüssel zum Server gehört, danach neu koppeln. Eine Falle, die weit weg steht, also vor dem Umzug holen. Die alte Adresse geht nach dem Umzug nicht mehr.

**Neue Falle koppeln:** Im Internet nimmt der Server nur dann eine neue Falle an, wenn jemand in der Web-App auf „Neue Falle hinzufügen“ getippt hat, für 10 min. Der Knopf steht bei der ersten Falle auf der Startseite, danach unter Hilfe → Service. Sonst könnte sich jeder Fremde als Falle melden.

**Gut zu wissen**

- Der Server holt Sicherheitsupdates selbst. Braucht eins einen Neustart, startet er nachts um 4:30 Uhr neu. Die Falle verbindet sich danach von selbst.
- Alle Daten liegen in `/var/lib/chipread/fallenserver.json` (Bilder speichert er nicht). Sicherung: `scp root@<Server>:/var/lib/chipread/fallenserver.json <Ordner außerhalb des Repos>`.
- Nachsehen, was los ist: `ssh root@<Server> journalctl -u chipread-fallenserver -n 50`.
- Der private Schlüssel für Firmware-Updates gehört **nicht** auf den Server. Wer den Server übernimmt, könnte sonst der Falle eigene Firmware unterschieben.
- Adresse und Zugang des Servers nicht ins Repo schreiben, es ist öffentlich.

Dateien in `mietserver/`: `hochladen.sh` (vom Mac), `einrichten.sh` (auf dem Server, beliebig oft), `Caddyfile`, `chipread-fallenserver.service`, `chipread-passwort`.

## Firmware-Updates

Voraussetzung: Auf der Falle läuft `verbindungstest` ab 1.2.0, mit deinem Schlüssel gebaut und einmal per USB geflasht.

**Einmal: Schlüssel anlegen** (im Terminal, fragt nach einer Passphrase):

```bash
python3 server/firmware_paket.py schluessel
```

- Der private Schlüssel liegt danach in `~/.chipread/firmware-schluessel`. Er gehört nicht ins Repo und nicht auf den Server. **Den Ordner sichern und die Passphrase merken:** Ohne beides gehen Updates nur noch per USB.
- Der öffentliche Schlüssel wird in `firmware/verbindungstest/src/update_schluessel.h` eingetragen. Er ist nicht geheim und darf ins Repo.

**Für jedes Update:**

1. In `firmware/verbindungstest/src/version.h` die Version erhöhen. Die Falle nimmt nur eine neuere an.
2. Bauen und signieren. Für die Steuerplatine `--env platine` anhängen:

   ```bash
   python3 server/firmware_paket.py packen --bauen
   ```

3. In der Web-App unter Hilfe → Service → „Firmware“ die Datei aus `firmware/verbindungstest/updates` hochladen. Der Server behält je Gerät das letzte Paket.
4. Dort bei der Falle auf „Update starten“ tippen. Solange sie lädt, sind die anderen Knöpfe gesperrt, „Abbrechen“ geht bis zum Neustart.

Die Falle prüft Signatur, Gerät und Version selbst. Antwortet der Server der neuen Firmware nicht innerhalb von 5 min, startet wieder die alte, und die Web-App zeigt „Gescheitert“. Der Server kann eine falsche Signatur nicht erkennen, er hat keinen Schlüssel: So ein Paket lehnt erst die Falle ab.

## Ohne ESP32 testen: Simulator

`simulator.py` spielt eine Falle mit demselben Protokoll. Er schickt Testbilder mit Bildnummer und Uhrzeit, so sieht man, ob das Bild ruckelt oder steht.

```bash
python3 server/simulator.py
```

- `--server http://192.168.1.20:8090` nimmt einen Server auf einem anderen Rechner.
- `--fps 2` stellt die Bilder pro Sekunde ein.
- `--fang-nach 60` meldet nach 60 s einen Fang, mit `--leeren-nach 60` ist die Falle 60 s später wieder scharf.
- Er meldet wie die spätere Fallen-Firmware auch Tür, Schalter und Akku. `--akku 15`, `--funk`, `--hinweis "Türschranke verdeckt"` (nicht scharf, mit Grund) und `--tuer-belegt` (die Tür fällt nicht) und `--kamera-defekt` (Livebild und Foto scheitern) zeigen die übrigen Fälle. `--steckbrett` lässt das alles weg wie `firmware/verbindungstest`, auch die Messwerte.
- **Servicebereich:** Der Simulator erfindet passende Messwerte einer Steuerplatine. Alle 20 s liegt für 10 s ein Testchip an der Antenne, der Schalter wechselt von selbst. Für die Probeauslösung `--unscharf` angeben, den Taster drückt er nach 5 s selbst. `--fehler` stellt Fehler nach, auch mehrere: `spule`, `verstimmt`, `schranke`, `licht`, `akku`, `magnet`, `tuer`, `taster`, `expander`, `brownout`, z. B. `--unscharf --fehler verstimmt --fehler magnet`.
- `--chip-nach 10` meldet nach 10 s (bis 25 s später) einen Chip, mit `--chip 999000000000002` einen bestimmten.
- `--version 1.0.0` gibt sich als ältere Firmware aus, ein hochgeladenes Paket für das Steckbrett ist dann ein Update. Der Simulator lädt und prüft es wie die Falle (samt Signatur, wenn dein Schlüssel da ist) und stellt den Neustart nach. Mit `--geraet platine` spielt er die Steuerplatine, mit `--update-scheitert` den Rückfall.

Den Schlüssel der Kopplung legt der Simulator in `~/.chipread/simulator-<id>.token` ab.

## Tests

```bash
python3 -m unittest discover -s server -v
```

114 Tests. Sie brauchen das Programm `openssl` (bei macOS dabei), starten einen Server auf einem freien Port mit eigenem Ordner im Temp-Verzeichnis und prüfen:

- Web: Anmeldung, Sperre nach Fehlversuchen, lange Abfrage
- Kopplung: Zulassen, Ablehnen, fremde Anfrage, verlorene Antwort, Neustart
- Befehle: Livebild mit Ende ohne Zuschauer, Befehle während des Livebilds, Foto, Quittungen, Ereignisse, zu große Bilder
- Chip: erste Lesung und Nachtrag, doppelte und verspätete Meldungen, Namen, Neustart, ungültige Nummern
- Firmware-Pakete: Aufbau, Signatur, Rechte des privaten Schlüssels, Prüfungen vor dem Signieren
- Updates: Freigabe, falsches Gerät, ältere Version, fremde Signatur, Abbruch, verlorener Befehl, Rückfall, Neustart des Servers mittendrin
- Lage der Falle, Fang bis zur Bestätigung (auch über einen Neustart), Fang während des Livebilds, Katzen und Verlauf, Name der Falle, verfallenes Auslösen
- Service: eigenes Passwort, eigene Sperre, Ablauf nach 12 h, gesperrte Anfragen ohne Service-Anmeldung, Passwort im Terminal festlegen
- Messung: Beginn und Ende, Livebild geht vor, Probeauslösung mit allen Ablehnungen, Sollwerte, Platine, Neustart
- Messwerte: Bewertung jeder Gruppe, Abgleich des Schwingkreises (die vorgeschlagene Kapazität trifft 134,2 kHz), jeder Fehler des Simulators
- Betrieb im Internet: Anmeldung nur mit Passwort, Kopplung nur im offenen Fenster, Cookie nur über HTTPS
- einmal den ganzen Weg mit dem Simulator

Schneller geht es je Klasse und nebeneinander, z. B. `cd server && python3 -m unittest test_fallenserver.TestLage`.

## Protokoll der Falle

Die Falle spricht Text mit einer Angabe je Zeile, `name=wert`, über HTTP/1.1 mit Keep-Alive. So bleibt es auf dem ESP32 und über die AT-Befehle des Modems einfach. Alles außer `/falle/anmelden` braucht `Authorization: Bearer <Schlüssel>`.

| Anfrage | Körper | Antwort |
|---|---|---|
| `POST /falle/anmelden` | `id`, `name`, `anfrage` (Zufallszahl, 16 Hex), `firmware` | `zustand=wartet`, `abgelehnt`, `voll`, `geschlossen` (Mietserver, niemand hat „Neue Falle hinzufügen“ getippt) oder `gekoppelt` mit `token`. Den Schlüssel bekommt nur, wer dieselbe `anfrage` schickt. |
| `POST /falle/warten` | Werte der Falle (`netz`, `rssi`, `laufzeit`, …, höchstens 20). Zustand für die Web-App: siehe unten. Für Updates: `geraet`, `version`, `updates=ja` | `befehl=keiner`, `live` (mit `nr`, `dauer`, `groesse`), `foto` (mit `nr`, `groesse`), `ping` oder `ausloesen` (mit `nr`), `update` (mit `nr`, `version`), `messen` (mit `nr`, `dauer`). Lange Abfrage: Die Antwort kommt sofort, wenn ein Befehl wartet, sonst nach 25 s. |
| `POST /falle/bild?art=live\|foto` | JPEG (oder PNG) | `weiter=1` oder `weiter=0`, `rest` in s, dazu der nächste Befehl, falls einer wartet |
| `POST /falle/messwerte` | `anlass` (`live`, `start`, `taeglich`, `ausloesung`, `probe`), `scharf` und Messwerte (Namen, Einheiten und Bereiche: `WERTE` in `messwerte.py`) | `weiter=1` oder `weiter=0`, `rest` in s. Bei `live` dazu der nächste Befehl, falls einer wartet, auch `probe` (mit `nr`, `frist`) |
| `POST /falle/quittung` | `nr`, `ergebnis`, `text` | `ok=1` |
| `POST /falle/ereignis` | `art` (z. B. `fang`), `text`, `alter_ms` (freiwillig: so lange ist es her, falls die Falle keine Verbindung hatte) | `ok=1` |
| `POST /falle/chip` | `nummer` (15 Ziffern), `tier`, `test`, `lesungen`, `erste_ms` und `letzte_ms` (Alter der ersten und letzten Lesung), `start`, `sichtung`, `leser` | `ok=1`. `start` (Zufallszahl je Start der Falle) und `sichtung` machen die Meldung eindeutig: Noch einmal geschickt, ändert sie den Eintrag, statt einen neuen anzulegen. |
| `POST /falle/firmware` | `version`, `ab`, `laenge` (höchstens 65536) | dieser Teil des Pakets als Bytes. Ohne Freigabe in der Web-App 409. Aufbau des Pakets: Kopf von `firmware_paket.py` |
| `POST /falle/update` | `version`, `ergebnis=ok` oder `zurueck`, `text` | `ok=1`. Nach dem Neustart: Die neue Firmware läuft, oder die Falle ist zur alten zurückgekehrt. |

**Zustand für die Web-App (für die Fallen-Firmware, die Testfirmware schickt ihn nicht):** Diese Werte gehören in jede Anfrage `/falle/warten`. Fehlt `scharf`, behauptet die Web-App nichts über die Falle.

| Wert | Bedeutung |
|---|---|
| `scharf` | `ja`, `nein` oder `gleich` (die 60 s nach dem Knopf). `ja` beendet auch einen offenen Fang. |
| `tuer` | `offen` oder `zu` (Türkontakt) |
| `betrieb` | `auto` oder `funk` (Kippschalter) |
| `akku` | Ladung in Prozent. Unter 26 warnt die Web-App. |
| `hinweis` | Grund, warum sie nicht scharf ist, in einfachen Worten, ohne Punkt am Ende, höchstens 120 Zeichen, z. B. `Etwas verdeckt den Sensor an der Tür` |

- **Während des Livebilds** schickt die Falle nur Bilder, kein `/falle/warten`. Einen Fang meldet sie trotzdem sofort als Ereignis, der Server setzt dann selbst `scharf=nein` und `tuer=zu`. Ändert sich etwas anderes (Knopf, Schalter), das Livebild beenden und den neuen Zustand melden.
- **Quittung von `ausloesen`:** `ok` (Tür ist zu), `belegt` (etwas steht in der Tür, sie bleibt offen) oder `simuliert` (Testfirmware). Bei allem anderen zeigt die Web-App „Die Tür wurde nicht geschlossen“ mit `text`. Nach `ok` folgt das Ereignis `fang`.
- **Messwerte (nur Steuerplatine):** `service=ja` in `/falle/warten` sagt, dass die Falle messen kann. Nach `messen` schickt sie jede Sekunde `anlass=live` statt `/falle/warten`, quittiert mit der ersten Meldung `ok` und hört bei `weiter=0` auf. Mit einem anderen `anlass` meldet sie einmalig: nach dem Start, einmal am Tag und direkt nach jeder Auslösung.
- **`probe`** kommt nur während einer Messung. Die Falle prüft selbst: nicht scharf, Tür offen, Türschranke frei. Dann wartet sie bis `frist` s auf den Taster, löst aus, meldet `anlass=probe` mit `ausl_einbruch`, `ausl_tuer_ms` (−1: Tür nicht zu) und `ausl_zahl` und quittiert mit `ok`, `belegt`, `abgelaufen`, `abgebrochen` (Messung zu Ende) oder `fehler`. Ein Ereignis `fang` schickt sie dabei nicht. Der Simulator macht es vor.
- **401 mit `fehler=unbekannt`:** Der Server kennt die Falle nicht mehr. Sie vergisst dann ihren Schlüssel und koppelt neu.
- **Neue Anfrage:** Jede Anfrage der Falle beendet ihre ältere lange Abfrage. Die Falle hat nur eine Verbindung; schickt sie etwas anderes, hat sie die Abfrage aufgegeben.

Die Web-App spricht JSON unter `/api/…` mit einem Sitzungs-Cookie (HttpOnly, SameSite=Strict). POST-Anfragen brauchen den Kopf `X-ChipRead: 1`, die Seite hat eine strenge Content-Security-Policy.
