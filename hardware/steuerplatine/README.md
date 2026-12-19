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
- Prüfung vor der Bestellung (03.12.2026, `docs/15`): U4 EM4095HMSO16B (Gurt, lieferbar) statt …16A, CDV1 (C32) 27 pF statt 33 pF, R51 (Leuchtring) 330 Ω statt 47 Ω. Lage und Leiterbahnen unverändert.
- Rückfrage von PCBWay (19.12.2026, `docs/15`): C1 EEE-FK1E101XP statt …P (6,3 × 7,7 mm wie der Footprint, …P ist 8 × 6,2 mm), D2/D4 MBRA340T3G statt SS34 (das SS34 von onsemi ist SMC, nicht SMA). Geändert sind `schaltung.py`, `fertigung.py` und die Stückliste. Schaltplan, Platine und PDFs ziehen erst beim nächsten Lauf mit KiCad nach.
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

- Erledigt: Induktivität der Eingangsspule 570 µH (02.12.2026), C25/C26 danach gewählt.
- Offen, blockiert die Bestellung nicht: OV7725-Modul mit M12-Fassung kaufen und seine Stiftleiste gegen J15 prüfen (notfalls mit Steckbrücken umverdrahten), NoIR-Objektiv 2,8 mm, F1,2–F1,6.
- Offen: Widerstand der Spule (beeinflusst nur die Reichweite, R7/R8 lassen sich tauschen).
- Das Layout hat kein erfahrener Layouter geprüft (siehe oben).

## Bestellung bei PCBWay (Testserie: 5 Platinen, 2 bestückt)

Hochladen: `fertigung/steuerplatine_gerber.zip` (Platine), `fertigung/steuerplatine_stueckliste.csv` (BOM), `fertigung/steuerplatine_bestueckung.csv` (Centroid), unter „Other files“ `fertigung/steuerplatine_bestueckungszeichnung.pdf` (nur eine Datei möglich). Function test und Firmware loading: No.

**Platine**

| Feld | Wert |
|---|---|
| Board type | Single pieces |
| Size | 100 × 100 mm |
| Quantity | 5 |
| Layers | 4 |
| Material | FR-4, Standard-TG |
| Thickness | 1,6 mm |
| Min track/spacing | 6/6 mil (0,15 mm) |
| Min hole size | 0,2 mm (nur die 12 Wärmevias im Pad des ESP32, alle anderen ab 0,3 mm) |
| Solder mask / Silkscreen | Grün / Weiß |
| Surface finish | ENIG (flach, gut für USB-C, FPC 0,5 mm, TSSOP); HASL bleifrei geht auch |
| Via process | Tenting vias |
| Finished copper | außen 1 oz, innen Standard (nur GND-Flächen) |
| Impedance control, Gold fingers, Castellated holes, Edge plating | No |
| Confirm production file | Yes (Freigabe der aufbereiteten Daten vor der Fertigung) |

**Bestückung**

| Feld | Wert |
|---|---|
| Service | Turnkey (PCBWay beschafft alle Teile) |
| Board type | Single pieces |
| Assembly side | Top side |
| Quantity | 2 |
| Alternatives/substitutes made in China | No |
| Unique parts | 63 |
| SMD parts | 146 (448 Pads) |
| BGA/QFP parts | 0 |
| Through-hole parts | 10 (70 Pins: J1, J3, J5, J6, J8, J9, J11, J12, J13, J15) |

**Bemerkung an PCBWay** (Feld „Detailed information of assembly“ oder Remarks):

```
Layer stack: L1 = F_Cu (.gtl), L2 = In1_Cu (.g1, GND plane), L3 = In2_Cu (.g2, GND plane), L4 = B_Cu (.gbl).
All components on top side. Centroid origin = bottom left board corner, units mm.
Not populated on purpose: C27-C31, J2, J10, J14, TP1-TP7, H1-H4.
C25, C26, C32 must be C0G/NP0 500 V as specified (antenna resonance circuit), no substitutes.
Please confirm orientation of polarized parts (C1, C13, C53, D1-D4, U1-U9) before assembly.
If break-away rails are needed for assembly (USB-C J4 and ESP32 U5 at the board edge), please add them.
```
