# Teststation am Napf – Laserdateien und Druckteile

Aufbau (Vorgabe 20.11.2026, nach der Fusion-Skizze des Entwicklers): Die gedruckte Abdeckung steckt mit ihren Wänden in einer gelaserten Rechtecknut der Spanplatte. Oben ist sie glatt und hat einen Rand für die Silikonmatte, darauf steht der Napf. Innen hält sie die Spule der 97er-Antenne zwischen zwei parallelen 45°-Schrägen. Die untere Spulenkante sitzt 20 mm tief in einer gelaserten Grube, die obere stößt fast an die Decke, die Spule ist eingeklemmt (Vorgabe 20.11.2026: Spule tiefer, 45° bleibt, Napf sinkt mit). Je Kipprichtung gibt es eine Abdeckung. Rechts hängt die Elektronikbox. Plan und Hintergrund: [`docs/11`](../../docs/11-teststation-napf.md).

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
| Grube 1 | u = 60,5–82,2 mm oben, Schacht u = 78,2–82,2 mm | untere Spulenkante, Abdeckung_vorn (hohe Kante zur Katze) |
| Grube 2 | u = 10,0–31,7 mm oben, Schacht u = 10,0–14,0 mm | untere Spulenkante, Abdeckung_hinten (hohe Kante hinten) |

Beide Gruben sind 20 mm tief (`TREPPE_STUFEN` = 25 Durchgänge zu `TIEFE_JE_DURCHGANG`, laut Materialtest 0,8 mm bei 600 mm/min und 100 %) und reichen über v = 16,5–118,5 mm. Ausgelasert wird nur, was die hohle Spule braucht (Draufsicht in der [Vorschau](gcode/teststation.svg), Schnitt in [`docs/11`](../../docs/11-teststation-napf.md#aufbau)):

- **Schacht** über die ganze Länge für die untere Wicklung, volle Tiefe. 4 mm breit (`SCHACHT_MIN_BREITE`), obwohl die Wicklung unter 45° knapp 3 mm braucht: Tief unter dem Fokus ist der Strahl breiter und bliebe sonst an den Wänden hängen.
- **Ecken:** an beiden Enden breiter, weil die Spulenecke gerundet ist (`SPULE_ECKRADIUS`, 5 mm angenommen, nachmessen).
- **Seiten:** unter den beiden Seiten der Spule eine Treppe, jede Stufe ein Durchgang. Mit jeder Stufe rückt die Fläche in Richtung der Spule, die Spule liegt so auf den Stufenkanten.

Die Gegenwand ist senkrecht, denn die Grube muss von oben offen sein: Die Spule geht senkrecht hinein. Zwischen Schacht und Seiten bleibt Holz stehen. `spule_in_grube()` prüft bei jedem Lauf, dass die Spule nirgends am Holz ansteht. Neben den Gruben sind die Ziffern 1 und 2 eingebrannt.

## Reihenfolge

1. **Materialtest** (erledigt 20.11.2026: 600 mm/min bei 100 %, 0,8 mm je Durchgang, Werte in `laser.py` und [`docs/06`](../../docs/06-testplan.md#laser-materialtest-für-die-teststation)), Datei `1_materialtest.nc`, auf einem Reststück derselben Spanplatte, mindestens 110 × 60 mm. Neun Felder 15 × 4 mm: Zeilen = Vorschub 300/600/1200 mm/min (beschriftet 3/6/12), Spalten = Leistung 60/80/100 %. Die Spalte ganz links hat 2/4/6 Durchgänge bei 600 mm/min und 100 %, der Fokus geht je Durchgang 0,3 mm tiefer.
   - Je Feld messen: Tiefe mit dem Tiefenmaß des Messschiebers, Breite oben, Brandspuren und Glut.
   - Eintragen in `laser.py`: `NUT_F`, `NUT_S` (die schnellste Einstellung ohne starke Brandspuren), `TIEFE_JE_DURCHGANG` (Tiefe eines Durchgangs bei dieser Einstellung; bei 600 mm/min und 100 % genauer aus der linken Spalte: Tiefe nach 4 Durchgängen geteilt durch 4), `KERF` (gemessene Breite minus 4,0 mm plus 0,15 mm). Werte auch in [`docs/06`](../../docs/06-testplan.md) eintragen.
2. **Passprobe** (`2_passprobe.nc`, ca. 52 min) auf einem Reststück mindestens 50 × 45 mm: das 30 mm lange Endstück von Grube 1 mit Schacht, Ecke und Seite in voller Tiefe. Prüfen: Ist der Schacht wirklich 20 mm tief (Tiefenmaß des Messschiebers)? Geht die Spulenecke unter 45° bis auf den Grund und liegt die Seite auf den Stufen? Bleibt der Schacht flacher, `TIEFE_JE_DURCHGANG` an die gemessene Tiefe anpassen oder `SCHACHT_MIN_BREITE` erhöhen. Klemmt die Ecke, `SPULE_ECKRADIUS` messen und eintragen, klemmt es überall, `TREPPE_SPIEL` um 0,15 erhöhen.
3. **Platte** 155 × 135 × 25 mm: `3_platte_markierung.nc`, `4_platte_nut.nc` (ca. 36 min), `5_platte_grube1.nc` und `6_platte_grube2.nc` (je ca. 2,7 h). Zusammen ca. 6 h, die Gruben lassen sich an verschiedenen Tagen lasern (Platte nicht verschieben oder mit dem Anschlag neu anlegen). Zwischendurch Kohle aus dem Schacht saugen, am Ende ausbürsten.

## An der Maschine

1. Schalter an, CNCjs öffnen, **Homing**.
2. Werkstück in die Ecke am Anschlag: **Vorderkante (Seite der Katze) rechts am Anschlag, linke Kante vorn**. Die Vorschau zeigt die Lage von oben, der Anschlag ist rechts unten. Seitlich mit dem Exzenter halten.
3. **Autofokus.** Die Dicke 25 mm vorher einlernen (`engraver/docs/autofokus.md`). Damit ist Z0 der Fokus auf der Oberfläche.
4. **Air Assist und Absaugung an.**
5. Datei hochladen, Makro **Rahmen**, Hand am Not-Aus, dann **Start**. Dabeibleiben, Schutzbrille.
6. Nut und Gruben laufen in mehreren Durchgängen. Zwischen den Durchgängen auf Glut achten, tief im Schacht sieht man sie schlechter. CNCjs darf pausieren.

## G-Code

- `G21 G90 G54`, Laser mit `M4` (Leistung folgt der Geschwindigkeit, `$32=1`), `S` von 0 bis 1000.
- Koordinaten: X = −u, Y = v (u ab der Vorderkante, v ab der linken Kante). Alles liegt bei X ≤ 0, Y ≥ 0.
- Kein Strahl näher als 1,5 mm an der Kante zum Anschlag (`RAND_FREI`).
- Jeder Durchgang senkt den Fokus um `TIEFE_JE_DURCHGANG` (`G0 Z-…`), bei den Gruben je Stufe, am Ende `G0 Z0`. Abschalten mit `Z_NACHFUEHREN = False`.
- Die Zeitschätzung rechnet ohne Beschleunigung, real dauert es etwas länger.

## Druckteile

`Teststation.py` ist ein Fusion-Skript (Ordner mit `Teststation.manifest` nach `~/Library/Application Support/Autodesk/Autodesk Fusion 360/API/Scripts/` kopieren, **mitsamt `laser.py`**, aus dem es die Maße holt). Es legt ein neues Dokument an:

| Körper | Zweck | Druck |
|---|---|---|
| `Abdeckung_vorn` | für Grube 1: Spule steigt zur Katze an. 155 × 135 × 62 mm, innen 52,3 mm hoch, Decke bündig mit der Platte, Rand 4 mm für die Matte (auf 150 × 130 mm zuschneiden). Wände 2 mm in der Rechtecknut, zwei Schrägen 2,4 mm mit dem Schlitz für die Spule, seitlich mit Wangen geschlossen. Fenster in der rechten Wange und Durchlass in der rechten Wand (u = 20–70 mm) für die Zuleitung | kopfüber auf dem Rand, PETG, ohne Stützen (die Schrägen stehen 45° über) |
| `Abdeckung_hinten` | für Grube 2: Spule steigt nach hinten an, sonst gleich. Im Modell neben die Platte gerückt | wie oben |
| `Elektronikbox` | rechts direkt an der Plattenkante auf dem Boden, innen 150 × 64 × 45 mm, für 9-V-Akku, NP-F750, Lesemodul und ESP32. Drei Löcher für Spax 4 × 30 in die Mitte der Plattenkante, Durchlass gegenüber dem der Abdeckung | auf dem Boden, PETG |
| `Elektronikbox_Deckel` | Platte mit Kragen, greift innen in die Box | flach, Kragen oben |
| `REF_Platte`, `REF_Spule`, `REF_Napf` | nur zur Ansicht (Platte mit Nut und beiden Gruben, Spule für Grube 1) | nicht drucken |

**Zusammenbau:** Abdeckung kopfüber hinlegen, Spule von unten in den Schlitz zwischen den Schrägen schieben, bis sie an der Decke anstößt. Zuleitung durch das Fenster der rechten Wange und den Durchlass der Wand führen. Abdeckung umdrehen und aufsetzen: Die Wände gehen in die Rechtecknut, die untere Spulenkante senkrecht in die Grube. Box rechts an die Platte stellen und von innen mit drei Spax 4 × 30 in die Plattenkante schrauben (Ø 2,5 vorbohren). Matte in den Rand, Napf darauf.

Ohne Fusion prüft `python3 cad/Teststation/Teststation.py` Abstände und Bauraum. Annahmen: Innenmaße der Box (aus Händlermaßen), Matte 2 mm. Das Skript läuft in Fusion (Rev. 5 getestet, Rev. 6 mit der tiefen Grube ist nur mit einer Attrappe der Fusion-API geprüft). Es lädt `laser.py` bei jedem Lauf frisch aus seinem Ordner, weil Fusion Module zwischen den Läufen behält.
