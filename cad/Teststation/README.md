# Teststation am Napf – Laserdateien und Druckteile

Aufbau (Vorgabe 20.11.2026, nach der Fusion-Skizze des Entwicklers): Die gedruckte Abdeckung steckt mit ihren Wänden in einer gelaserten Rechtecknut der Spanplatte. Oben ist sie glatt und hat einen Rand für die Silikonmatte, darauf steht der Napf. Innen hält sie die Spule der 97er-Antenne zwischen zwei parallelen 45°-Schrägen. Die untere Spulenkante sitzt in einer gelaserten Treppe, die obere stößt fast an die Decke, die Spule ist eingeklemmt. Je Kipprichtung gibt es eine Abdeckung. Rechts hängt die Elektronikbox. Plan und Hintergrund: [`docs/11`](../../docs/11-teststation-napf.md).

Zwei Skripte, eine Quelle für die Maße (`laser.py`, Funktion `lage()`):

- `laser.py`: G-Code für die Spanplatte (unten)
- `Teststation.py`: Fusion-Skript für die Druckteile ([Druckteile](#druckteile))

```bash
python3 cad/Teststation/laser.py
```

Die Dateien landen in `gcode/`. Alle Maße und Laserwerte stehen oben im Skript. Nach jeder Änderung das Skript neu laufen lassen, die `.nc`-Dateien nicht von Hand ändern.

![Vorschau](gcode/teststation.svg)

## Nut und Treppen

| | Lage (u ab Vorderkante, v ab linker Kante) | Zweck |
|---|---|---|
| Rechtecknut | Außenkante 4 mm von den Plattenkanten, 2,4 mm breit, 1,6 mm tief (2 Durchgänge) | Wände der Abdeckung (2 mm) |
| Treppe 1 | u = 77,3–82,2 mm oben, 79,7–82,2 mm am Grund | untere Spulenkante, Abdeckung_vorn (hohe Kante zur Katze) |
| Treppe 2 | u = 10,0–14,9 mm oben, 10,0–12,5 mm am Grund | untere Spulenkante, Abdeckung_hinten (hohe Kante hinten) |

Beide Treppen haben 4 Stufen, sind 3,2 mm tief und reichen über v = 16,5–118,5 mm. Jede Stufe ist ein Laserdurchgang (`TIEFE_JE_DURCHGANG`, laut Materialtest 0,8 mm bei 600 mm/min und 100 %). Mit jeder Stufe rückt die Fläche in Richtung der Spule, die Unterseite der Spule liegt so auf den Stufenkanten. Die Gegenwand ist senkrecht, denn die Grube muss von oben offen sein. Neben den Treppen sind die Ziffern 1 und 2 eingebrannt.

## Reihenfolge

1. **Materialtest** (erledigt 20.11.2026: 600 mm/min bei 100 %, 0,8 mm je Durchgang, Werte in `laser.py` und [`docs/06`](../../docs/06-testplan.md#laser-materialtest-für-die-teststation)), Datei `1_materialtest.nc`, auf einem Reststück derselben Spanplatte, mindestens 110 × 60 mm. Neun Felder 15 × 4 mm: Zeilen = Vorschub 300/600/1200 mm/min (beschriftet 3/6/12), Spalten = Leistung 60/80/100 %. Die Spalte ganz links hat 2/4/6 Durchgänge bei 600 mm/min und 100 %, der Fokus geht je Durchgang 0,3 mm tiefer.
   - Je Feld messen: Tiefe mit dem Tiefenmaß des Messschiebers, Breite oben, Brandspuren und Glut.
   - Eintragen in `laser.py`: `NUT_F`, `NUT_S` (die schnellste Einstellung ohne starke Brandspuren), `TIEFE_JE_DURCHGANG` (Tiefe eines Durchgangs bei dieser Einstellung; bei 600 mm/min und 100 % genauer aus der linken Spalte: Tiefe nach 4 Durchgängen geteilt durch 4), `KERF` (gemessene Breite minus 4,0 mm plus 0,15 mm). Werte auch in [`docs/06`](../../docs/06-testplan.md) eintragen.
2. **Passprobe** (`2_passprobe.nc`) auf einem Reststück mindestens 45 × 50 mm: zwei 30 mm lange Stücke von Treppe 1, Nr. 1 in Sollmaß, Nr. 2 0,3 mm weiter. Eine Kante der Spule unter 45° hineinstellen: Sie muss bis auf den Grund gehen und mit der Unterseite auf den Stufen liegen. Passt nur Nr. 2, `TREPPE_SPIEL` um 0,15 erhöhen.
3. **Platte** 155 × 135 × 25 mm: `3_platte_markierung.nc`, `4_platte_nut.nc`, `5_platte_treppen.nc`. Zusammen ca. 1,3 h. Danach die Kohle aus Nut und Treppen bürsten.

## An der Maschine

1. Schalter an, CNCjs öffnen, **Homing**.
2. Werkstück in die Ecke am Anschlag: **Vorderkante (Seite der Katze) rechts am Anschlag, linke Kante vorn**. Die Vorschau zeigt die Lage von oben, der Anschlag ist rechts unten. Seitlich mit dem Exzenter halten.
3. **Autofokus.** Die Dicke 25 mm vorher einlernen (`engraver/docs/autofokus.md`). Damit ist Z0 der Fokus auf der Oberfläche.
4. **Air Assist und Absaugung an.**
5. Datei hochladen, Makro **Rahmen**, Hand am Not-Aus, dann **Start**. Dabeibleiben, Schutzbrille.
6. Nut und Treppen laufen in mehreren Durchgängen. Zwischen den Durchgängen auf Glut achten, CNCjs darf pausieren.

## G-Code

- `G21 G90 G54`, Laser mit `M4` (Leistung folgt der Geschwindigkeit, `$32=1`), `S` von 0 bis 1000.
- Koordinaten: X = −u, Y = v (u ab der Vorderkante, v ab der linken Kante). Alles liegt bei X ≤ 0, Y ≥ 0.
- Kein Strahl näher als 1,5 mm an der Kante zum Anschlag (`RAND_FREI`).
- Jeder Durchgang senkt den Fokus um `TIEFE_JE_DURCHGANG` (`G0 Z-…`), bei den Treppen je Stufe, am Ende `G0 Z0`. Abschalten mit `Z_NACHFUEHREN = False`.
- Die Zeitschätzung rechnet ohne Beschleunigung, real dauert es etwas länger.

## Druckteile

`Teststation.py` ist ein Fusion-Skript (Ordner mit `Teststation.manifest` nach `~/Library/Application Support/Autodesk/Autodesk Fusion 360/API/Scripts/` kopieren, **mitsamt `laser.py`**, aus dem es die Maße holt). Es legt ein neues Dokument an:

| Körper | Zweck | Druck |
|---|---|---|
| `Abdeckung_vorn` | für Treppe 1: Spule steigt zur Katze an. 155 × 135 × 78 mm, Decke bündig mit der Platte, Rand 4 mm für die Matte (auf 150 × 130 mm zuschneiden). Wände 2 mm in der Rechtecknut, zwei Schrägen 2,4 mm mit dem Schlitz für die Spule, seitlich mit Wangen geschlossen. Fenster in der rechten Wange und Durchlass in der rechten Wand (u = 20–70 mm) für die Zuleitung | kopfüber auf dem Rand, PETG, ohne Stützen (die Schrägen stehen 45° über) |
| `Abdeckung_hinten` | für Treppe 2: Spule steigt nach hinten an, sonst gleich. Im Modell neben die Platte gerückt | wie oben |
| `Elektronikbox` | rechts direkt an der Plattenkante auf dem Boden, innen 150 × 64 × 45 mm, für 9-V-Akku, NP-F750, Lesemodul und ESP32. Drei Löcher für Spax 4 × 30 in die Mitte der Plattenkante, Durchlass gegenüber dem der Abdeckung | auf dem Boden, PETG |
| `Elektronikbox_Deckel` | Platte mit Kragen, greift innen in die Box | flach, Kragen oben |
| `REF_Platte`, `REF_Spule`, `REF_Napf` | nur zur Ansicht (Platte mit Nut und beiden Treppen, Spule für Treppe 1) | nicht drucken |

**Zusammenbau:** Abdeckung kopfüber hinlegen, Spule von unten in den Schlitz zwischen den Schrägen schieben, bis sie an der Decke anstößt. Zuleitung durch das Fenster der rechten Wange und den Durchlass der Wand führen. Abdeckung umdrehen und aufsetzen: Die Wände gehen in die Rechtecknut, die untere Spulenkante in die Treppe. Box rechts an die Platte stellen und von innen mit drei Spax 4 × 30 in die Plattenkante schrauben (Ø 2,5 vorbohren). Matte in den Rand, Napf darauf.

Ohne Fusion prüft `python3 cad/Teststation/Teststation.py` Abstände und Bauraum. Annahmen: Innenmaße der Box (aus Händlermaßen), Matte 2 mm. Das Skript läuft in Fusion (Rev. 5). Es lädt `laser.py` bei jedem Lauf frisch aus seinem Ordner, weil Fusion Module zwischen den Läufen behält.
