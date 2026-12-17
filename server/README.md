# Fallenserver mit Web-App (Stufe 1: im WLAN)

Der Fallenserver verbindet die Falle mit dem Handy, auf iPhone und Android gleich, ohne App aus dem Store. Hintergrund und Plan stehen in [`docs/15`](../docs/15-steuerplatine.md#verbindung-zur-falle-stufe-1-wlan), der Testablauf in [`docs/06`](../docs/06-testplan.md) Schritt 29.

```
Handy (Browser) ──HTTP──▶ Fallenserver (Mac) ◀──HTTP── Falle (ESP32, firmware/verbindungstest)
                          server/fallenserver.py         oder server/simulator.py
```

Die Falle baut die Verbindung zum Server auf und fragt dort nach Befehlen. Das Handy erreicht die Falle nie direkt. So geht es später auch über LTE, wo die SIM hinter der NAT des Anbieters steckt (Stufe 2: Server im Internet, gleiches Protokoll).

**Stufe 1 läuft nur im eigenen WLAN und über HTTP, ohne Verschlüsselung.** Den Port nie im Router nach außen freigeben. Für Stufe 2 kommt HTTPS dazu.

## Starten

Nur die Standardbibliothek von Python 3 ist nötig.

```bash
python3 server/fallenserver.py
```

- Beim ersten Start fragt der Server nach einem **Passwort für die Web-App** (mindestens 8 Zeichen, wird nicht angezeigt). Gespeichert wird nur ein Hash (PBKDF2). Neues Passwort: `--passwort`, dabei werden alle Handys abgemeldet.
- Daten liegen in `~/.chipread/fallenserver/fallenserver.json`, also außerhalb des Repos: Passwort-Hash, Sitzungen, gekoppelte Fallen (deren Schlüssel nur als Hash), die letzten 500 Chipsichtungen und die Namen der Katzen. Bilder speichert der Server nicht, er hält nur das letzte Bild jeder Falle im Arbeitsspeicher.
- Port 8090 (`--port`). Der Server meldet sich per Bonjour als `_chipread-falle._tcp`, so findet ihn die Falle von selbst (`--ohne-bonjour` schaltet das ab).
- **macOS-Firewall:** Beim ersten Start fragt macOS eventuell, ob Python eingehende Verbindungen annehmen darf. Ohne „Erlauben“ erreichen Handy und Falle den Server nicht.
- Beim Start zeigt der Server die Adresse für das Handy, z. B. `http://192.168.1.20:8090`. Android-Handys kennen oft keine `.local`-Namen, deshalb die IP-Adresse nehmen.

- Nach einer neuen Fassung des Servers: mit Strg+C beenden und neu starten, dann die Web-App im Handy neu laden. Passwort, Kopplungen und Namen bleiben.

## Am Handy

1. Im gleichen WLAN die angezeigte Adresse öffnen und mit dem Passwort anmelden. Die Anmeldung gilt 30 Tage.
2. Optional als Symbol auf den Startbildschirm legen: iPhone in Safari über „Teilen“ und „Zum Home-Bildschirm“, Android in Chrome über das Menü und „Zum Startbildschirm hinzufügen“. Über HTTP ist das nur ein Lesezeichen mit Symbol. Eine echte installierte Web-App mit Mitteilungen (Web Push) braucht HTTPS, das kommt mit Stufe 2.
3. Meldet sich eine neue Falle an, erscheint oben eine gelbe Karte. Mit „Zulassen“ wird die Falle gekoppelt.

Je Falle zeigt die Web-App:

| Knopf | Was passiert |
|---|---|
| Livebild | Die Falle schickt Bilder, bis „Stoppen“ gedrückt wird, 60 s um sind oder 30 s lang niemand zuschaut (Seite im Hintergrund, Handy gesperrt). Größe 320 × 240 oder 640 × 480, umschaltbar, während es läuft. Unter dem Bild stehen Bilder/s und kB/s. |
| Foto | Ein Bild in der gewählten Größe |
| Ping | Die Falle antwortet sofort. Die Zeit vom Tippen bis zur Antwort steht unter „Ereignisse“. |
| Auslösen (Test) | **Im Test nur simuliert:** Die Falle meldet, dass sie ausgelöst hätte. Die LED blinkt rot. Ein Hubmagnet hängt nicht daran. Die echte Firmware prüft vorher die Türschranke T. |
| Befehle und Verbindung | Die letzten Befehle mit Zustand und Zeit, dazu die Werte der Falle (WLAN-Empfang, Laufzeit, Kamera) und „Falle entkoppeln“ |

**Chip:** Über dem Bild steht die zuletzt gelesene Chipnummer mit Zeit und Herkunft (die ersten drei Ziffern: Land oder Hersteller). Das Feld ist 15 s lang grün. Mit „Name geben“ bekommt die Nummer einen Namen, er gilt für alle Fallen und erscheint bei jeder weiteren Lesung. Antippen markiert die ganze Nummer, kopiert werden 15 Ziffern ohne Leerzeichen. Darunter stehen die letzten 10 Lesungen der Falle. Über die Konsole oder den Simulator nachgemachte Lesungen tragen den Zusatz „Test“.

**Update:** Liegt eine neuere Firmware für das Gerät dieser Falle bereit, erscheint oben in der Karte „Update … liegt bereit“. Wie sie dorthin kommt, steht unter [Firmware-Updates](#firmware-updates).

Ereignisse der Falle, z. B. ein Fang (Taster BOOT am Steckbrett), stehen unten in der Liste. Ein Fang erscheint rot. Mitteilungen aufs gesperrte Handy gibt es in Stufe 1 nicht, dafür ist später die SMS da.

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

3. In der Web-App ganz unten „Firmware“ aufklappen und die Datei aus `firmware/verbindungstest/updates` hochladen. Der Server behält je Gerät das letzte Paket.
4. Bei der Falle auf „Update starten“ tippen. Solange sie lädt, sind die anderen Knöpfe gesperrt, „Abbrechen“ geht bis zum Neustart.

Die Falle prüft Signatur, Gerät und Version selbst. Antwortet der Server der neuen Firmware nicht innerhalb von 5 min, startet wieder die alte, und die Web-App zeigt „Gescheitert“. Der Server kann eine falsche Signatur nicht erkennen, er hat keinen Schlüssel: So ein Paket lehnt erst die Falle ab.

## Ohne ESP32 testen: Simulator

`simulator.py` spielt eine Falle mit demselben Protokoll. Er schickt Testbilder mit Bildnummer und Uhrzeit, so sieht man, ob das Bild ruckelt oder steht.

```bash
python3 server/simulator.py
```

- `--server http://192.168.1.20:8090` nimmt einen Server auf einem anderen Rechner.
- `--fps 2` stellt die Bilder pro Sekunde ein.
- `--fang-nach 60` meldet nach 60 s einen Fang.
- `--chip-nach 10` meldet nach 10 s (bis 25 s später) einen Chip, mit `--chip 999000000000002` einen bestimmten.
- `--version 1.0.0` gibt sich als ältere Firmware aus, ein hochgeladenes Paket für das Steckbrett ist dann ein Update. Der Simulator lädt und prüft es wie die Falle (samt Signatur, wenn dein Schlüssel da ist) und stellt den Neustart nach. Mit `--geraet platine` spielt er die Steuerplatine, mit `--update-scheitert` den Rückfall.

Den Schlüssel der Kopplung legt der Simulator in `~/.chipread/simulator-<id>.token` ab.

## Tests

```bash
python3 -m unittest discover -s server -v
```

55 Tests. Sie brauchen das Programm `openssl` (bei macOS dabei), starten einen Server auf einem freien Port mit eigenem Ordner im Temp-Verzeichnis und prüfen:

- Web: Anmeldung, Sperre nach Fehlversuchen, lange Abfrage
- Kopplung: Zulassen, Ablehnen, fremde Anfrage, verlorene Antwort, Neustart
- Befehle: Livebild mit Ende ohne Zuschauer, Befehle während des Livebilds, Foto, Quittungen, Ereignisse, zu große Bilder
- Chip: erste Lesung und Nachtrag, doppelte und verspätete Meldungen, Namen, Neustart, ungültige Nummern
- Firmware-Pakete: Aufbau, Signatur, Rechte des privaten Schlüssels, Prüfungen vor dem Signieren
- Updates: Freigabe, falsches Gerät, ältere Version, fremde Signatur, Abbruch, verlorener Befehl, Rückfall, Neustart des Servers mittendrin
- einmal den ganzen Weg mit dem Simulator

## Protokoll der Falle

Die Falle spricht Text mit einer Angabe je Zeile, `name=wert`, über HTTP/1.1 mit Keep-Alive. So bleibt es auf dem ESP32 und später über die AT-Befehle des Modems einfach. Alles außer `/falle/anmelden` braucht `Authorization: Bearer <Schlüssel>`.

| Anfrage | Körper | Antwort |
|---|---|---|
| `POST /falle/anmelden` | `id`, `name`, `anfrage` (Zufallszahl, 16 Hex), `firmware` | `zustand=wartet`, `abgelehnt`, `voll` oder `gekoppelt` mit `token`. Den Schlüssel bekommt nur, wer dieselbe `anfrage` schickt. |
| `POST /falle/warten` | Werte der Falle (`netz`, `rssi`, `laufzeit`, …). Für Updates: `geraet`, `version`, `updates=ja` | `befehl=keiner`, `live` (mit `nr`, `dauer`, `groesse`), `foto` (mit `nr`, `groesse`), `ping` oder `ausloesen` (mit `nr`), `update` (mit `nr`, `version`). Lange Abfrage: Die Antwort kommt sofort, wenn ein Befehl wartet, sonst nach 25 s. |
| `POST /falle/bild?art=live\|foto` | JPEG (oder PNG) | `weiter=1` oder `weiter=0`, `rest` in s, dazu der nächste Befehl, falls einer wartet |
| `POST /falle/quittung` | `nr`, `ergebnis`, `text` | `ok=1` |
| `POST /falle/ereignis` | `art` (z. B. `fang`), `text` | `ok=1` |
| `POST /falle/chip` | `nummer` (15 Ziffern), `tier`, `test`, `lesungen`, `erste_ms` und `letzte_ms` (Alter der ersten und letzten Lesung), `start`, `sichtung`, `leser` | `ok=1`. `start` (Zufallszahl je Start der Falle) und `sichtung` machen die Meldung eindeutig: Noch einmal geschickt, ändert sie den Eintrag, statt einen neuen anzulegen. |
| `POST /falle/firmware` | `version`, `ab`, `laenge` (höchstens 65536) | dieser Teil des Pakets als Bytes. Ohne Freigabe in der Web-App 409. Aufbau des Pakets: Kopf von `firmware_paket.py` |
| `POST /falle/update` | `version`, `ergebnis=ok` oder `zurueck`, `text` | `ok=1`. Nach dem Neustart: Die neue Firmware läuft, oder die Falle ist zur alten zurückgekehrt. |

- **401 mit `fehler=unbekannt`:** Der Server kennt die Falle nicht mehr. Sie vergisst dann ihren Schlüssel und koppelt neu.
- **Neue Anfrage:** Jede Anfrage der Falle beendet ihre ältere lange Abfrage. Die Falle hat nur eine Verbindung; schickt sie etwas anderes, hat sie die Abfrage aufgegeben.

Die Web-App spricht JSON unter `/api/…` mit einem Sitzungs-Cookie (HttpOnly, SameSite=Strict). POST-Anfragen brauchen den Kopf `X-ChipRead: 1`, die Seite hat eine strenge Content-Security-Policy.
