# ChipRead

Chip-Lesegerät für eine Lebendfalle eines Tierschutzvereins. Wenn eine Streunerkatze in die Falle geht, soll ihre **Mikrochipnummer** (ISO 11784/11785, FDX-B, 134,2 kHz) automatisch ausgelesen und angezeigt oder verschickt werden.

## Stand (20.10.2026)

- ✅ **Lichtschranke der Falle repariert:** gebrochene Lötstelle am Empfänger nachgelötet, die Falle funktioniert wieder. Isolierung und Zugentlastung sind noch offen.
- ✅ **Konzept Chip-Leser:** LF-Lesemodul + ESP32 + eigener Akku, angebunden per Optokoppler am Hubmagneten.
- ✅ **Antennenposition simuliert:** Ein **Ring um den Futternapf** ist klar die beste Lösung, die Decke scheidet aus.
- 🛠️ **Eigene Kastenfalle (31.10.2026):** innen 75 × 25 × 25 cm, Gerüst aus Spanplatte, Dach und Seiten aus Polycarbonat mit Lüftungslöchern und ins Holz eingenutet, vorn Falltür mit Riegel am Hubmagneten, hinten eine zweite Tür zum Herausholen (Steckbolzen per Hand). Erstes CAD-Modell, noch nicht gebaut.
- ⏳ **Nächster Schritt:** Lesemodul und Test-Transponder besorgen, Tischtest, Ring wickeln, Reichweite in der Falle messen.
- 📝 **Konzept Erkennung vor dem Auslösen (31.10.2026):** für die Kastenfalle. Zwei IR-Lichtschranken und die zwei 100-mm-Antennen sitzen außen (Dach und linke Seitenwand), der ESP32 löst den Hubmagneten selbst aus. Noch nichts gebaut.
- ❓ **Offen:** Ausgabe (E-Paper, BLE-App, LTE-M/LoRaWAN), Modulwahl, Lesen vor dem Auslösen (Verein).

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
| [`docs/07-kastenfalle.md`](docs/07-kastenfalle.md) | Eigene Kastenfalle: Gerüst, Türen vorn und hinten, Riegel, Schwanzschutz, Zuschnittliste |
| [`docs/08-erkennung-und-chippruefung.md`](docs/08-erkennung-und-chippruefung.md) | Konzept Kastenfalle: Katze per IR-Lichtschranke erkennen, Chip mit Antennen außen prüfen, erst dann auslösen |
| [`docs/quellen.md`](docs/quellen.md) | Datenblätter und Quellen |
| [`cad/`](cad/README.md) | Fusion-Skripte: Prüfstand für das Lesemodul, Kastenfalle |
| [`firmware/tischtest/`](firmware/tischtest/README.md) | ESP32-Firmware für den Tischtest: Chipnummer live aufs Display |
| [`sim/`](sim/) | Feldmodell (Python/numpy) zum Vergleich von Antennenpositionen |
| `docs/fotos/` | Fotos der Falle und der Sensoren |

## Simulation ausführen

```bash
cd sim
pip install -r requirements.txt
python3 vergleich.py
```
