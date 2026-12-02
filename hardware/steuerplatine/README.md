# Steuerplatine der Kastenfalle

KiCad-10-Projekt, komplett aus Python erzeugt. Plan und Begründungen: [docs/15](../../docs/15-steuerplatine.md).

**Nicht von Hand in KiCad ändern**, sondern in `schaltung.py` (Bauteile, Netze) bzw. `platzierung.py` (Lage) und neu erzeugen. Handänderungen gehen beim nächsten Lauf verloren.

| Datei | Inhalt |
|---|---|
| `schaltung.py` | Einzige Quelle: Bauteile, Werte, Footprints, Netze, Hersteller und Teilenummern, Netzklassen |
| `platzierung.py` | Lage jedes Bauteils (x, y, Drehung), Beschriftung |
| `erzeugen_sch.py` | Schaltplan `steuerplatine.kicad_sch` (globale Labels statt Drähten) |
| `erzeugen_pro.py` | Projektdatei: Netzklassen, Entwurfsregeln |
| `erzeugen_pcb.py` | Platine ohne Leiterbahnen: Umriss, Footprints, Netze, GND auf In1/In2 |
| `routen.py` | Leiterbahnen mit Freerouting, GND-Flächen außen |
| `fertigung.py` | Gerber, Bohrdaten, Stückliste, Bestückungsplan, PDFs, Ansichten, DRC/ERC nach `fertigung/` |
| `steuerplatine.ses` | Ergebnis von Freerouting (geprüfter Stand) |
| `fertigung/` | Upload für PCBWay: `steuerplatine_gerber.zip`, `steuerplatine_stueckliste.csv`, `steuerplatine_bestueckung.csv` |
| `steuerplatine.kicad_sym` | EM4095-Symbol (aus der Vorlage Rev 2.0) |
| `kicadlib.py` | Lesen der KiCad-Bibliotheken (S-Ausdrücke) |

## Erzeugen

```bash
cd hardware/steuerplatine
python3 erzeugen_sch.py && python3 erzeugen_pro.py
KPY=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3
$KPY erzeugen_pcb.py
FREEROUTING_JAR=~/Downloads/freerouting-2.6.0.jar $KPY routen.py 40
python3 fertigung.py
```

Den geprüften Stand ohne Freerouting nachbauen (nur wenn sich die Lage der Bauteile nicht geändert hat):

```bash
$KPY erzeugen_pcb.py && $KPY routen.py --ses steuerplatine.ses && python3 fertigung.py
```

- `erzeugen_pcb.py` und `routen.py` brauchen das Python von KiCad (Modul `pcbnew`).
- Freerouting 2.6.0 braucht Java 25 (`/opt/homebrew/opt/openjdk@25`, sonst `JAVA=…` setzen). Die JAR liegt nicht im Repo: [freerouting-2.6.0.jar](https://github.com/freerouting/freerouting/releases/download/v2.6.0/freerouting-2.6.0.jar).
- Freerouting verdrahtet bei jedem Lauf etwas anders. Die verdrahtete `steuerplatine.kicad_pcb` und `steuerplatine.ses` im Repo sind der geprüfte Stand.

## Stand 02.12.2026 (Rev 0.1)

- 179 Teile, 117 Netze, davon 156 Teile bestückt, 7 Teile frei (Abgleich C27–C31, J10, J14). J2 (Spule) sind nur Lötaugen.
- Schwingkreis für die Eingangsspule mit 570 µH (gemessen 02.12.2026): C25 2,2 nF + C26 220 pF.
- Spule an J2 gelötet (Lötaugen mit Zugentlastung, keine Schraubklemme), am besten über eine Litze 0,25–0,5 mm² (`docs/15`).
- Kamera: OV7725-Modul mit M12-Objektiv an J15 (2 × 9, 3,3 V geschaltet), FPC J7 als Reserve. Immer nur eine Kamera stecken.
- ERC 0, DRC 0 Fehler, 0 offene Verbindungen, Schaltplan und Platine stimmen überein. Übrig: 6 Hinweise, dass der Bestückungsdruck von USB-C und ESP32 an der Kante abgeschnitten wird (Teile stehen bündig).
- 1471 Leiterbahnen, 225 Vias. Strom (Akku, Magnet, Modem, IR) 1,0 mm, Versorgung 0,5 mm, Schwingkreis 0,6 mm.
- Autorouter-Layout, nicht von einem erfahrenen Layouter geprüft. Kritisch ansehen: Schaltregler U1/U2, Schwingkreis (ANT_HV und ANT_RET je ca. 44 mm lang, weil sieben Kondensatorplätze parallel liegen), Kameraleitungen (bis ca. 70 mm, weil sie J7 und J15 erreichen, teils mit Vias).
- Stecker J1 und J3: Pin 1 (links, Dreieck) = +.

## Aufbau

- 100 × 100 mm, 4 Lagen (F.Cu Signale, In1 GND, In2 GND, B.Cu Signale), 1,6 mm. Alle Bauteile oben.
- Leiterbahn/Abstand mindestens 0,15 mm, Vias 0,6/0,3 mm. Die Wärmevias im ESP32-Footprint haben 0,2 mm (PCBWay kann das).
- Netzklassen: `Strom` 1,0 mm (Akku, Magnet, Modem), `Versorgung` 0,5 mm, `Antenne` 0,6 mm mit 0,5 mm Abstand (bis ca. 170 Vss an J2 Pin 2).

## Vor der Bestellung

- Induktivität der Eingangsspule messen, Kondensatoren C25–C31 danach festlegen (`docs/15`).
- OV7725-Modul mit M12-Fassung: Belegung der Stiftleiste gegen J15 prüfen, NoIR-Objektiv (2,8 mm, F1,2–F1,6) besorgen.
- Teilenummern bei PCBWay prüfen lassen (Verfügbarkeit, Alternativen). „China alternatives“ = No, Kondensatoren C25, C26, C32 nur C0G/NP0 500 V.
- Bei PCBWay: 4 Lagen, 1,6 mm, HASL bleifrei oder ENIG, 5 Platinen, davon 2 bestücken (Testserie).
