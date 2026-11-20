# Teststation am Napf – Laserdateien, Fräsnut und Druckteile

Aufbau (Vorgabe 20.11.2026, nach der Fusion-Skizze des Entwicklers): Die gedruckte Abdeckung steckt mit ihren Wänden in einer gelaserten Rechtecknut der Spanplatte. Oben ist sie glatt und hat einen Rand für die Silikonmatte, darauf steht der Napf. Innen hält sie die Spule der 97er-Antenne zwischen zwei parallelen 45°-Schrägen. Die untere Spulenkante sitzt 20 mm tief in einer Grube aus gefräster Nut und gelaserten Stufen, die obere stößt fast an die Decke, die Spule ist eingeklemmt (Vorgabe 20.11.2026: Spule tiefer, 45° bleibt, Napf sinkt mit). Je Kipprichtung gibt es eine Abdeckung. Rechts hängt die Elektronikbox. Plan und Hintergrund: [`docs/11`](../../docs/11-teststation-napf.md).

Zwei Skripte, eine Quelle für die Maße (`laser.py`, Funktion `lage()`):

- `laser.py`: G-Code für die Spanplatte (unten)
- `Teststation.py`: Fusion-Skript für die Druckteile ([Druckteile](#druckteile))

```bash
python3 cad/Teststation/laser.py
```

Die Dateien landen in `gcode/`. Alle Maße und Laserwerte stehen oben im Skript. Nach jeder Änderung das Skript neu laufen lassen, die `.nc`-Dateien nicht von Hand ändern.

![Vorschau](gcode/teststation.svg)

## Nut und Gruben

| | Lage (u ab Vorderkante, v ab linker Kante) | Zweck |
|---|---|---|
| Rechtecknut | Außenkante 4 mm von den Plattenkanten, 2,4 mm breit, 1,6 mm tief (2 Durchgänge) | Wände der Abdeckung (2 mm) |
| Fräsnut 1 | u = 75,8–81,8 mm (Außenkante **81,8 mm**), eintauchen bei v = 16,5 und 118,5 mm | untere Wicklung und Ecken der Spule, Abdeckung_vorn (hohe Kante zur Katze) |
| Stufen 1 | u = 60,2–76,3 mm oben, unter den beiden Seiten der Spule (je 2,7 mm breit) | Seiten der Spule |
| Fräsnut 2 | u = 10,4–16,4 mm (Außenkante **10,4 mm**), eintauchen bei v = 16,5 und 118,5 mm | Abdeckung_hinten (hohe Kante hinten) |
| Stufen 2 | u = 15,9–32,0 mm oben | Seiten der Spule |

**Grube = Fräsnut + Stufen** (Vorschlag des Entwicklers 20.11.2026, `GRUBE_FRAESEN = True`). Beide Gruben sind 20 mm tief und reichen über v = 16,5–118,5 mm (Draufsicht in der [Vorschau](gcode/teststation.svg), Schnitt in [`docs/11`](../../docs/11-teststation-napf.md#aufbau)):

- **Fräsnut:** gerade Nut mit der Oberfräse, 6 mm Fräser (`FRAESER_D`, vorhanden 3/4/5/6 mm), 20 mm tief (`TREPPE_TIEFE`, Tiefenanschlag). Der Laser brennt vorher ihren Umriss (gerade Kanten, runde Enden) und je ein Kreuz an den Eintauchpunkten ein, dort vorbohren (Ø kleiner als der Fräser). Die runden Enden reichen 3 mm über die Eintauchpunkte hinaus, so ist die Nut von v = 16,5 bis 118,5 mm voll breit. **Genau sitzen muss nur die Außenkante** (gegenüber den Stufen), die Nut wird zu den Stufen hin breiter. Die Breite stört nicht: Lage und Winkel der Spule hält der Schrägschlitz der Abdeckung. Die Wicklung ist unter 45° waagerecht 1,66 mm breit (1,5 × 1,8 mm, gerundet), die Ecken der Spule (Radius 5 mm, gemessen) liegen bei 6 mm ganz in der Nut.
- **Stufen:** unter den beiden Seiten der Spule, gelasert nach dem Fräsen. Jede Stufe ist ein Durchgang, mit jeder Stufe rückt die Fläche zur Nut, die Spule liegt auf den Stufenkanten. 31 Stufen zu 0,5 mm (`GRUBE_STUFE`), bis 15,5 mm, darunter liegt alles in der Nut. Die Stufen reichen 0,5 mm in die Nut (`LASER_IN_NUT`), damit kein Steg stehen bleibt, wenn die Nut etwas versetzt ist.

Mit einem schmaleren Fräser muss der Laser tiefer: 3 bis 5 mm brauchen 40 Stufen bis 20 mm (Ecken), ca. 22–34 min je Grube. Mit `GRUBE_FRAESEN = False` lasert der Laser alles (2-mm-Schacht, ca. 2 h je Grube).

**Fokus:** In der Grube geht der Fokus je Durchgang nur 0,5 mm tiefer, obwohl der Laser flach 0,8 mm abträgt. Die erste Passprobe (gelaserter Schacht, 0,8 mm je Durchgang) kam nur 10 mm tief: Senkt man den Fokus schneller, als der Laser abträgt, läuft er dem Grund davon und der Abtrag bricht ein. Mit kleinerer Stufe eilt der Grund etwas voraus und der Abtrag pendelt sich auf die Stufe ein. Alle 10 Durchgänge hält der G-Code an (`PAUSE_ALLE`).

Die Gegenwand der Stufen ist senkrecht, denn die Grube muss von oben offen sein: Die Spule geht senkrecht hinein. `spule_in_grube()` prüft bei jedem Lauf am Querschnitt der Wicklung entlang der ganzen Spule, dass sie beim Einsetzen nirgends am Holz ansteht (Fräsnut und Stufen zusammen). Neben den Gruben sind die Ziffern 1 und 2 eingebrannt.

## Reihenfolge

1. **Materialtest** (erledigt 20.11.2026: 600 mm/min bei 100 %, 0,8 mm je Durchgang, Werte in `laser.py` und [`docs/06`](../../docs/06-testplan.md#laser-materialtest-für-die-teststation)), Datei `1_materialtest.nc`, auf einem Reststück derselben Spanplatte, mindestens 110 × 60 mm. Neun Felder 15 × 4 mm: Zeilen = Vorschub 300/600/1200 mm/min (beschriftet 3/6/12), Spalten = Leistung 60/80/100 %. Die Spalte ganz links hat 2/4/6 Durchgänge bei 600 mm/min und 100 %, der Fokus geht je Durchgang 0,3 mm tiefer.
   - Je Feld messen: Tiefe mit dem Tiefenmaß des Messschiebers, Breite oben, Brandspuren und Glut.
   - Eintragen in `laser.py`: `NUT_F`, `NUT_S` (die schnellste Einstellung ohne starke Brandspuren), `TIEFE_JE_DURCHGANG` (Tiefe eines Durchgangs bei dieser Einstellung; bei 600 mm/min und 100 % genauer aus der linken Spalte: Tiefe nach 4 Durchgängen geteilt durch 4), `KERF` (gemessene Breite minus 4,0 mm plus 0,15 mm). Werte auch in [`docs/06`](../../docs/06-testplan.md) eintragen.
2. **Passprobe** auf einem Reststück derselben Platte, groß genug zum sicheren Fräsen (z. B. 150 × 100 mm): das 30 mm lange Endstück von Grube 1.
   - `2a_passprobe_markierung.nc` (unter 1 min): Umriss der Fräsnut, Kreuze an den Eintauchpunkten.
   - Fräsen: Reststück einspannen, an den Kreuzen vorbohren, mit 6 mm in mehreren Tiefenschritten auf 20 mm. Tiefe nachmessen.
   - Reststück wieder genau an den Anschlag (gleiche Ecke, gleiche Seite oben), Autofokus.
   - `2b_passprobe_stufen.nc` (ca. 8 min plus Pausen): Stufen. In den Pausen (nach 10, 20 und 30 Durchgängen, Soll 5, 10 und 15 mm) Kohle saugen und die tiefste Stufe neben der Nut messen. Liegt sie mehr als 1 mm darunter, abbrechen und melden.
   - Prüfen: Geht die Spulenecke unter 45° bis auf den Grund, liegt die Seite auf den Stufen? Klemmt es, `TREPPE_SPIEL` um 0,15 erhöhen.
3. **Platte** 155 × 135 × 25 mm:
   - `3_platte_markierung.nc` (unter 1 min): Mittelstriche, Ziffern, Umriss beider Fräsnuten mit Kreuzen.
   - `4_platte_nut.nc` (ca. 36 min): Rechtecknut.
   - Fräsen: beide Nuten, 6 mm, 20 mm tief, Außenkante genau auf die Linie (Grube 1: u = 81,8 mm, Grube 2: u = 10,4 mm ab der Vorderkante). Platte fest einspannen.
   - Platte wieder an den Anschlag, Autofokus, `5_platte_stufen1.nc` und `6_platte_stufen2.nc` (je ca. 16 min plus Pausen).
   - Zusammen ca. 1,1 h am Laser. Kohle in den Pausen saugen, am Ende ausbürsten.
4. **Tiefe eintragen:** Tiefe beider Fräsnuten messen, den Mittelwert in `GRUBE_TIEFE_GEMESSEN` (`laser.py`) eintragen, dann das Fusion-Skript neu laufen lassen. Spule, Abdeckung und Napf folgen der gemessenen Tiefe. Erst dann die Abdeckungen drucken.

## An der Maschine

1. Schalter an, CNCjs öffnen, **Homing**.
2. Werkstück in die Ecke am Anschlag: **Vorderkante (Seite der Katze) rechts am Anschlag, linke Kante vorn**. Die Vorschau zeigt die Lage von oben, der Anschlag ist rechts unten. Seitlich mit dem Exzenter halten.
3. **Autofokus.** Die Dicke 25 mm vorher einlernen (`engraver/docs/autofokus.md`). Damit ist Z0 der Fokus auf der Oberfläche.
4. **Air Assist und Absaugung an.**
5. Datei hochladen, Makro **Rahmen**, Hand am Not-Aus, dann **Start**. Dabeibleiben, Schutzbrille.
6. Nut und Stufen laufen in mehreren Durchgängen. Zwischen den Durchgängen auf Glut achten, tief an der Fräsnut sieht man sie schlechter. In den Stufen hält der G-Code alle 10 Durchgänge selbst an (`M0`, Laser aus, Kopf hoch und zur Anschlagecke). Weiter mit *Resume* in CNCjs.

## G-Code

- `G21 G90 G54`, Laser mit `M4` (Leistung folgt der Geschwindigkeit, `$32=1`), `S` von 0 bis 1000.
- Koordinaten: X = −u, Y = v (u ab der Vorderkante, v ab der linken Kante). Alles liegt bei X ≤ 0, Y ≥ 0.
- Kein Strahl näher als 1,5 mm an der Kante zum Anschlag (`RAND_FREI`).
- Jeder Durchgang senkt den Fokus (`G0 Z-…`): in der Nut um `TIEFE_JE_DURCHGANG` (0,8 mm), in den Gruben um `GRUBE_STUFE` (0,5 mm) je Stufe, am Ende `G0 Z0`. Abschalten mit `Z_NACHFUEHREN = False`.
- Pausen in den Stufen bzw. Gruben: `M5`, `G0 Z0`, `G0 X0 Y0`, Hinweis als Kommentar, `M0`.
- Die Zeitschätzung rechnet ohne Beschleunigung, real dauert es etwas länger.

## Druckteile

`Teststation.py` ist ein Fusion-Skript (Ordner mit `Teststation.manifest` nach `~/Library/Application Support/Autodesk/Autodesk Fusion 360/API/Scripts/` kopieren, **mitsamt `laser.py`**, aus dem es die Maße holt). Es legt ein neues Dokument an:

| Körper | Zweck | Druck |
|---|---|---|
| `Abdeckung_vorn` | für Grube 1: Spule steigt zur Katze an. 155 × 135 × 62 mm, innen 52,3 mm hoch, Decke bündig mit der Platte, Rand 4 mm für die Matte (auf 150 × 130 mm zuschneiden). Wände 2 mm in der Rechtecknut, zwei Schrägen 2,4 mm mit dem Schlitz für die Spule, seitlich mit Wangen geschlossen. Fenster in der rechten Wange und Durchlass in der rechten Wand (u = 20–70 mm) für die Zuleitung | kopfüber auf dem Rand, PETG, ohne Stützen (die Schrägen stehen 45° über) |
| `Abdeckung_hinten` | für Grube 2: Spule steigt nach hinten an, sonst gleich. Im Modell neben die Platte gerückt | wie oben |
| `Elektronikbox` | rechts direkt an der Plattenkante auf dem Boden, innen 150 × 64 × 45 mm, für 9-V-Akku, NP-F750, Lesemodul und ESP32. Drei Löcher für Spax 4 × 30 in die Mitte der Plattenkante, Durchlass gegenüber dem der Abdeckung | auf dem Boden, PETG |
| `Elektronikbox_Deckel` | Platte mit Kragen, greift innen in die Box | flach, Kragen oben |
| `REF_Platte`, `REF_Spule`, `REF_Napf` | nur zur Ansicht (Platte mit Rechtecknut, Fräsnuten und Stufen, Spule für Grube 1) | nicht drucken |

**Zusammenbau:** Abdeckung kopfüber hinlegen, Spule von unten in den Schlitz zwischen den Schrägen schieben, bis sie an der Decke anstößt. Zuleitung durch das Fenster der rechten Wange und den Durchlass der Wand führen. Abdeckung umdrehen und aufsetzen: Die Wände gehen in die Rechtecknut, die untere Spulenkante senkrecht in die Grube. Box rechts an die Platte stellen und von innen mit drei Spax 4 × 30 in die Plattenkante schrauben (Ø 2,5 vorbohren). Matte in den Rand, Napf darauf.

Ohne Fusion prüft `python3 cad/Teststation/Teststation.py` Abstände und Bauraum. Annahmen: Innenmaße der Box (aus Händlermaßen), Matte 2 mm. Das Skript läuft in Fusion (Rev. 5 getestet, Rev. 8 mit der Fräsnut ist nur mit einer Attrappe der Fusion-API geprüft). Es lädt `laser.py` bei jedem Lauf frisch aus seinem Ordner, weil Fusion Module zwischen den Läufen behält.
