# Teststation am Napf – Laserdateien und Druckteile

Aufbau (Vorgabe 20.11.2026): Die Spule der 97er-Antenne steht um 45° geneigt mit ihrer unteren Kante in einem gelaserten Schlitz der Spanplatte. Ein gedruckter Einsatz hält sie, die gedruckte Abdeckung klemmt den Einsatz, ist oben glatt und hat einen Rand für die Silikonmatte, darauf steht der Napf. Rechts hängt die Elektronikbox. Plan und Hintergrund: [`docs/11`](../../docs/11-teststation-napf.md).

Zwei Skripte, eine Quelle für die Maße (`laser.py`, Funktion `lage()`):

- `laser.py`: G-Code für die Spanplatte (unten)
- `Teststation.py`: Fusion-Skript für die Druckteile ([Druckteile](#druckteile))

```bash
python3 cad/Teststation/laser.py
```

Die Dateien landen in `gcode/`. Alle Maße und Laserwerte stehen oben im Skript. Nach jeder Änderung das Skript neu laufen lassen, die `.nc`-Dateien nicht von Hand ändern.

![Vorschau](gcode/teststation.svg)

## Schlitze

| Schlitz | Lage (u ab Vorderkante) | Spule |
|---|---|---|
| 1 | 73,96–77,23 mm | hohe Kante vorn, zur Katze |
| 2 | 6,11–9,39 mm | hohe Kante hinten, unter dem Napf |

Beide 3,27 mm breit, 1,5 mm tief, v = 16,5–118,5 mm (102 mm lang). Die Breite folgt aus der Neigung: Die 1,8 mm dicke Spule braucht unter 45° im Schlitz waagerecht ihre Dicke geteilt durch sin 45° plus die Schlitztiefe, dazu 0,25 mm Spiel je Seite. Neben den Schlitzen sind die Ziffern 1 und 2 eingebrannt.

## Reihenfolge

1. **Materialtest** (`1_materialtest.nc`) auf einem Reststück derselben Spanplatte, mindestens 110 × 60 mm. Neun Felder 15 × 4 mm: Zeilen = Vorschub 300/600/1200 mm/min (beschriftet 3/6/12), Spalten = Leistung 60/80/100 %. Die Spalte ganz links hat 2/4/6 Durchgänge bei 600 mm/min und 100 %, der Fokus geht je Durchgang 0,3 mm tiefer.
   - Je Feld messen: Tiefe mit dem Tiefenmaß des Messschiebers, Breite oben, Brandspuren und Glut.
   - Eintragen in `laser.py`: `NUT_F`, `NUT_S` (die schnellste Einstellung ohne starke Brandspuren), `TIEFE_JE_DURCHGANG` (Tiefe eines Durchgangs bei dieser Einstellung; bei 600 mm/min und 100 % genauer aus der linken Spalte: Tiefe nach 4 Durchgängen geteilt durch 4), `KERF` (gemessene Breite minus 4,0 mm plus 0,15 mm). Werte auch in [`docs/06`](../../docs/06-testplan.md) eintragen.
2. **Passprobe** (`2_passprobe.nc`) auf einem Reststück mindestens 45 × 50 mm: zwei 30 mm lange Schlitze, Nr. 1 in Sollbreite, Nr. 2 0,3 mm breiter. Eine Kante der Spule unter 45° hineinstellen: Sie muss ohne Kraft bis auf den Grund gehen. Passt nur Nr. 2, `SCHLITZ_SPIEL` um 0,15 erhöhen.
3. **Platte** 155 × 135 × 25 mm: `3_platte_markierung.nc`, dann `4_platte_schlitze.nc`.

## An der Maschine

1. Schalter an, CNCjs öffnen, **Homing**.
2. Werkstück in die Ecke am Anschlag: **Vorderkante (Seite der Katze) rechts am Anschlag, linke Kante vorn**. Die Vorschau zeigt die Lage von oben, der Anschlag ist rechts unten. Seitlich mit dem Exzenter halten.
3. **Autofokus.** Die Dicke 25 mm vorher einlernen (`engraver/docs/autofokus.md`). Damit ist Z0 der Fokus auf der Oberfläche.
4. **Air Assist und Absaugung an.**
5. Datei hochladen, Makro **Rahmen**, Hand am Not-Aus, dann **Start**. Dabeibleiben, Schutzbrille.
6. Die Schlitze laufen in mehreren Durchgängen. Zwischen den Durchgängen auf Glut achten, CNCjs darf pausieren.

## G-Code

- `G21 G90 G54`, Laser mit `M4` (Leistung folgt der Geschwindigkeit, `$32=1`), `S` von 0 bis 1000.
- Koordinaten: X = −u, Y = v (u ab der Vorderkante, v ab der linken Kante). Alles liegt bei X ≤ 0, Y ≥ 0.
- Kein Strahl näher als 1,5 mm an der Kante zum Anschlag (`RAND_FREI`).
- Mehrere Durchgänge senken den Fokus je Durchgang um `TIEFE_JE_DURCHGANG` (`G0 Z-…`), am Ende `G0 Z0`. Abschalten mit `Z_NACHFUEHREN = False`.
- Die Zeitschätzung rechnet ohne Beschleunigung, real dauert es etwas länger.

## Druckteile

`Teststation.py` ist ein Fusion-Skript (Ordner mit `Teststation.manifest` nach `~/Library/Application Support/Autodesk/Autodesk Fusion 360/API/Scripts/` kopieren, **mitsamt `laser.py`**, aus dem es die Maße holt). Es legt ein neues Dokument an:

| Körper | Zweck | Druck |
|---|---|---|
| `Abdeckung` | Haube über die ganze Platte (160 × 140 × 88 mm): Schürze 8 mm um die Plattenkante, Innenhöhe 72 mm, glatte Decke 4 mm, Rand 4 mm für die Matte (Matte auf 155 × 135 mm zuschneiden). Anschlagwand hinter dem Einsatz, Durchlass für die Zuleitung rechts bei u = 20–70 mm | kopfüber auf dem Rand, PETG, ohne Stützen |
| `Einsatz_45` | zwei Wangen mit 45°-Nut für die Seiten der Spule, zwei Stege unten (81 × 105 × 72 mm). Steht im Modell für Schlitz 1, für Schlitz 2 um 180° drehen. 0,2 mm höher als der Innenraum, die Decke klemmt ihn | stehend auf den Stegen, PETG |
| `Elektronikbox` | rechts neben der Platte auf dem Boden, innen 150 × 64 × 45 mm, für 9-V-Akku, NP-F750, Lesemodul und ESP32. Flansch unter der Schürze, drei Löcher für Spax 4 × 30 in die Plattenkante, Durchlass gegenüber dem der Abdeckung | auf dem Boden, PETG |
| `Elektronikbox_Deckel` | Platte mit Kragen, greift innen in die Box | flach, Kragen oben |
| `REF_Platte`, `REF_Spule`, `REF_Napf` | nur zur Ansicht (Platte mit beiden Schlitzen, Spule in Schlitz 1) | nicht drucken |

**Zusammenbau:** Einsatz auf die Platte stellen (Stege vorn und hinten, Wangen links und rechts), Spule von oben in die Nuten der Wangen schieben, bis ihre untere Kante im Schlitz sitzt. Zuleitung zum Durchlass rechts führen. Abdeckung aufsetzen, die Decke drückt den Einsatz auf die Platte. Box rechts an die Platte stellen und von innen mit drei Spax 4 × 30 in die Plattenkante schrauben (Ø 2,5 vorbohren). Matte in den Rand, Napf darauf.

Ohne Fusion prüft `python3 cad/Teststation/Teststation.py` Abstände und Bauraum. Annahmen: Innenmaße der Box (aus Händlermaßen), Matte 2 mm. Das Skript ist ohne Fusion geschrieben und nur gegen eine Attrappe der API gelaufen: Meldungen beim ersten Lauf bitte zurückgeben.
