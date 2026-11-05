# ChipRead

Chip-Lesegerät für eine Lebendfalle eines Tierschutzvereins. Wenn eine Streunerkatze in die Falle geht, soll ihre **Mikrochipnummer** (ISO 11784/11785, FDX-B, 134,2 kHz) automatisch ausgelesen und angezeigt oder verschickt werden.

## Stand (05.11.2026)

- ✅ **Lichtschranke der Falle repariert:** gebrochene Lötstelle am Empfänger nachgelötet, die Falle funktioniert wieder. Isolierung und Zugentlastung sind noch offen.
- ✅ **Konzept Chip-Leser:** LF-Lesemodul + ESP32 + eigener Akku, angebunden per Optokoppler am Hubmagneten.
- ✅ **Antennenposition simuliert:** Ein **Ring um den Futternapf** ist klar die beste Lösung, die Decke scheidet aus.
- ✅ **Testmodul bestellt (21.10.2026):** DONGKER, 26 × 26 mm, Antenne 74 × 54 mm. Laut Händlerangabe vermutlich zu schwach für den Ring, das klärt die Messung.
- ✅ **Testbox geplant:** Messschiene für reproduzierbare Reichweitenmessungen, Kalibrierung des Modells per `sim/kalibrierung.py`.
- ✅ **Eigenbau-Falle geplant (30.10.2026):** Holzrahmen und Plexiglas statt Stahlgitter. Antennenempfehlung: eine Zylinderspule um den Fallenkörper (`sim/eigenbau.py`, [`docs/05`](docs/05-antenne.md)).
- ✅ **Schaltung der Eigenbau-Falle geplant (05.11.2026):** ESP32 mit gepulster Lichtschranke, Hubmagnet und Leser, dazu Kamera und LTE über Pi Zero 2 W und SIM7600G-H-HAT, nur bei Bedarf eingeschaltet, Fernstart per SMS oder Anruf, Benachrichtigung per SMS und E-Mail, wechselbarer Kamera-Akku, Funkfernbedienung für die Handauslösung, Türschranke als Sicherung ([`docs/08`](docs/08-schaltung.md)).
- ⏳ **Nächster Schritt:** Test-Transponder besorgen, Tischtest, Testbox bauen und messen, danach die Spule für die Eigenbau-Falle wählen, wickeln und testen. NoIR-Kamera, ESP32-S3-Board und NP-F-Akkus bestellen, die Schaltung auf dem Steckbrett aufbauen und den Strom messen.
- ❓ **Offen:** Modulwahl, Ausgabe an der Vereinsfalle, ob die Eigenbau-Falle ohne Netz scharf gehen darf (Verein).

## Inhalt

| Pfad | Inhalt |
|---|---|
| [`CLAUDE.md`](CLAUDE.md) | Kontext und Arbeitsregeln für Claude Code |
| [`docs/01-falle-bestand.md`](docs/01-falle-bestand.md) | Falle, Elektronik, Lichtschranke |
| [`docs/02-lichtschranke-reparatur.md`](docs/02-lichtschranke-reparatur.md) | Fehler, Diagnose, Reparatur, offene Nacharbeiten, Ersatzteile |
| [`docs/03-chip-grundlagen.md`](docs/03-chip-grundlagen.md) | Haustierchips, Lage am Tier, warum nicht UHF |
| [`docs/04-hardware-konzept.md`](docs/04-hardware-konzept.md) | Lesemodule, Strom, Anbindung, Ausgabe |
| [`docs/05-antenne.md`](docs/05-antenne.md) | Simulationsergebnisse, Ring-Bauvorschlag, Windungszahlen |
| [`docs/06-testplan.md`](docs/06-testplan.md) | Testschritte und Messprotokoll |
| [`docs/07-testbox.md`](docs/07-testbox.md) | Testbox: Bauplan, Verdrahtung, Messablauf, Auswertung |
| [`docs/08-schaltung.md`](docs/08-schaltung.md) | Schaltung der Eigenbau-Falle: Lichtschranke, Hubmagnet, Leser, Kamera und LTE, Pinbelegung, Strombilanz |
| [`docs/quellen.md`](docs/quellen.md) | Datenblätter und Quellen |
| [`hardware/`](hardware/) | Schaltplan der Eigenbau-Falle als Übersicht (`schaltplan.svg`, erzeugt mit `schaltplan.py`) und Stückliste (`stueckliste.md`) |
| [`sim/`](sim/) | Feldmodell (Python/numpy) zum Vergleich von Antennenpositionen, Eigenbau-Varianten, Kalibrierung mit Messwerten |
| `docs/fotos/` | Fotos der Falle und der Sensoren |

## Simulation ausführen

```bash
cd sim
pip install -r requirements.txt
python3 vergleich.py
```
