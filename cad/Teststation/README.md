# Teststation am Napf – Laserdateien und Druckteile

Zwei Skripte, eine Quelle für die Maße (`laser.py`):

- `laser.py`: G-Code für die Spanplatte (unten)
- `Teststation.py`: Fusion-Skript für die Druckteile ([Druckteile](#druckteile))

`laser.py` erzeugt den G-Code für den Diodenlaser (Repo `JohnsonRepo/engraver`, GRBL 1.1, CNCjs) und eine Vorschau im Maßstab 1:1. Plan und Hintergrund: [`docs/11`](../../docs/11-teststation-napf.md).

```bash
python3 cad/Teststation/laser.py
```

Die Dateien landen in `gcode/`. Alle Maße und Laserwerte stehen oben im Skript. Nach jeder Änderung das Skript neu laufen lassen, die `.nc`-Dateien nicht von Hand ändern.

![Vorschau](gcode/teststation.svg)

## Reihenfolge

1. **Materialtest** (`1_materialtest.nc`) auf einem Reststück derselben Spanplatte, mindestens 110 × 60 mm. Neun Felder 15 × 4 mm: Zeilen = Vorschub 300/600/1200 mm/min (beschriftet 3/6/12), Spalten = Leistung 60/80/100 %. Die Spalte ganz links hat 2/4/6 Durchgänge bei 600 mm/min und 100 %, der Fokus geht je Durchgang 0,3 mm tiefer.
   - Je Feld messen: Tiefe mit dem Tiefenmaß des Messschiebers, Breite oben, Brandspuren und Glut.
   - Eintragen in `laser.py`: `NUT_F`, `NUT_S` (die schnellste Einstellung ohne starke Brandspuren), `TIEFE_JE_DURCHGANG` (Tiefe eines Durchgangs bei dieser Einstellung; bei 600 mm/min und 100 % genauer aus der linken Spalte: Tiefe nach 4 Durchgängen geteilt durch 4), `KERF` (gemessene Breite minus 4,0 mm plus 0,15 mm). Werte auch in [`docs/06`](../../docs/06-testplan.md) eintragen.
2. **Passprobe** (`2_passprobe.nc`) auf einem Reststück mindestens 120 × 120 mm. Erst die Spule auf den Umriss legen: Passen Außenmaß und Ecken? Dann eine Ecke der Spule in die Nut-Ecke drücken: Sie muss ohne Kraft bündig liegen. Sonst `SPULE_ECKRADIUS` oder `NUT_SPIEL` ändern und wiederholen.
3. **Platte** 155 × 135 × 25 mm: `3_platte_markierung.nc`, dann `4_platte_nut.nc`. Danach die zwei Passstiftlöcher Ø 5 mm an den Körnern bohren, 12 mm tief (Tiefenstopp oder Klebeband am Bohrer). Den Steg an der Zuleitungsnut zur Kante (0,3 mm) mit dem Cutter abstechen.

## An der Maschine

1. Schalter an, CNCjs öffnen, **Homing**.
2. Werkstück in die Ecke am Anschlag: **Vorderkante (Seite der Katze) rechts am Anschlag, linke Kante vorn**. Die Vorschau zeigt die Lage von oben, der Anschlag ist rechts unten. Seitlich mit dem Exzenter halten.
3. **Autofokus.** Die Dicke 25 mm vorher einlernen (`engraver/docs/autofokus.md`). Damit ist Z0 der Fokus auf der Oberfläche.
4. **Air Assist und Absaugung an.**
5. Datei hochladen, Makro **Rahmen**, Hand am Not-Aus, dann **Start**. Dabeibleiben, Schutzbrille.
6. Die Nut läuft in mehreren Durchgängen. Zwischen den Durchgängen auf Glut achten, CNCjs darf pausieren.

## G-Code

- `G21 G90 G54`, Laser mit `M4` (Leistung folgt der Geschwindigkeit, `$32=1`), `S` von 0 bis 1000.
- Koordinaten: X = −u, Y = v (u ab der Vorderkante, v ab der linken Kante). Alles liegt bei X ≤ 0, Y ≥ 0.
- Kein Strahl näher als 1,5 mm an der Kante zum Anschlag (`RAND_FREI`).
- Mehrere Durchgänge senken den Fokus je Durchgang um `TIEFE_JE_DURCHGANG` (`G0 Z-…`), am Ende `G0 Z0`. Abschalten mit `Z_NACHFUEHREN = False`.
- Die Zeitschätzung rechnet ohne Beschleunigung, real dauert es etwas länger.

## Annahmen

| Wert | Stand |
|---|---|
| Spule 100 / 97 × 1,8 mm | Angabe 20.11.2026 |
| `SPULE_ECKRADIUS` 4 mm | **Annahme, messen** |
| `ZULEITUNG_U` 98 mm | **Annahme, messen** (wo die Zuleitung die Spule verlässt) |
| Laserwerte, `KERF` 0,15 mm, 0,3 mm je Durchgang | Startwerte, kommen aus dem Materialtest |

## Druckteile

`Teststation.py` ist ein Fusion-Skript (Ordner mit `Teststation.manifest` nach `~/Library/Application Support/Autodesk/Autodesk Fusion 360/API/Scripts/` kopieren, mitsamt `laser.py`, aus dem es die Maße holt). Es legt ein neues Dokument an:

| Körper | Zweck | Druck |
|---|---|---|
| `Keil_p45`, `Keil_m45`, `Keil_p30`, `Keil_m30` | Antennenträger, p = napfseitige Kante oben, m = katzenseitige Kante oben. Steht vor der Platte auf dem Boden, die Lasche liegt auf der Platte | auf der **linken** Seitenfläche liegend (Kabelkanal oben), PETG, 15 % Infill, ohne Stützen |
| `Deckel` | 1,2 mm über der Spule, vier Stifte in die Löcher der Schrägfläche (alle Keile gleich) | flach, Stifte oben |
| `Passstift_1`, `_2` | Ø 4,9 mm mit Kopf, durch die Lasche in die Löcher der Platte | Kopf unten |
| `Modulbox`, `Modulbox_Deckel` | Lesemodul ZC-134 neben der Platte, Schlitze für Antennenzuleitung und Kabel | flach |
| `Kabelleiste` | 200 mm, deckt das Kabel auf dem Boden ab, Kanal 8 × 4 mm von unten | flach |
| `Bohrlehre_Passstifte` | ausgeblendet: Lochbild der Passstifte mit Anschlag an der Vorderkante, zum Prüfen der Körner | flach, PLA |
| `REF_Platte`, `REF_Napf` | nur zur Ansicht | nicht drucken |

Der Keil hat in der Schrägfläche (118 × 118 mm) dieselbe Nut wie die Platte, die Zuleitungsnut zur rechten Seite und von dort einen Kanal an der Seite hinunter zum Boden. Alle Kanten 2 mm verrundet, kein Metall. Die niedrige Spulenkante liegt bei „p“ auf Höhe der Plattenoberseite, bei „m“ bündig mit der Lasche. Lage der Spule (aus dem Skript):

| Keil | steht vor der Platte | Spule über der Platte | Spulenmitte vor der Napfmitte |
|---|---|---|---|
| p45 / m45 | 83 mm | 6–77 / 9–80 mm | 130 mm |
| p30 / m30 | 102 mm | 4–54 / 7–57 mm | 139 mm |

Ohne Fusion prüft `python3 cad/Teststation/Teststation.py` Abstände und Bauraum. Annahmen wie beim Laser: Eckradius der Spule und Austritt der Zuleitung, dazu die Innenhöhe der Modulbox (16 mm). Das Skript ist ohne Fusion geschrieben und nur gegen eine Attrappe der API gelaufen: Meldungen beim ersten Lauf bitte zurückgeben.
