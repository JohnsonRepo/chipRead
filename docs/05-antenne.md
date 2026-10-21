# 05 – Antenne: Position, Simulation, Bauvorschlag

## Ergebnis vorweg

**Ein Ring um den Futternapf ist mit großem Abstand die beste Lösung.** Die Deckenmontage scheidet auch mit Abstand zum Gitter aus.

## Simulationsergebnisse

Feldmodell in [`sim/`](../sim/). Feldreserve 1 = Lesegrenze des 2 × 12-mm-Chips laut Händler, **Ziel ≥ 2**. Die Werte unten gelten für eine Antenne **5 cm vom Gitter**, die Spanne ergibt sich aus der Gitterwirkung k = 1,0 (ungünstigster Fall) bis k = 0,5.

| Variante | Feldreserve beim Fressen (Median) | Nackenpositionen beim Fressen mit Reserve ≥ 1 |
|---|---|---|
| **Ring Ø 16 cm um den Napf** | **ca. 21** | **100 %** (auch ≥ 2: 100 %) |
| Rückwand, Spule 30 × 25 cm (selbst gewickelt) | 1,8–2,4 | 100 % (≥ 2: 37–70 %) |
| Rückwand, Originalantenne 97 × 97 | 1,3–1,5 | 67–81 % |
| Decke, Spule 30 × 30 cm | 0,5–0,7 | 0–12 % |
| Decke, Originalantenne 97 × 97 | 0,25–0,30 | 0 % |
| Seitenwände beidseitig, abwechselnd | ca. 0,8 | 34–39 % |
| Seitenwand einseitig | ca. 0,4 | 17–20 % |

**Decke bei mehr Abstand zum Gitter** (Originalantenne / Spule 30 × 30, k = 1):

| Abstand | Reserve beim Fressen |
|---|---|
| 3 cm | 0,15 / 0,30 |
| 5 cm | 0,28 / 0,52 |
| 8 cm | 0,52 / 0,89 |
| 10 cm | 0,78 / 1,17 |

Noch tiefer geht nicht, sonst stößt die Katze dagegen.

**Ring: Chip liegt vor der Ringebene** (Kopf nicht ganz durchgesteckt, minimale Reserve, k = 1):

| Ring-Ø (Windungen) | 0 cm | 5 cm | 10 cm | 15 cm |
|---|---|---|---|---|
| 16 cm (39) | 19,8 | 5,2 | 2,3 | 1,2 |
| 20 cm (34) | 13,9 | 4,7 | 2,2 | 1,2 |
| 24 cm (30) | 10,2 | 4,2 | 2,1 | 1,2 |

## Warum

- **Decke:** Beim Fressen ist der Nacken nur 9–16 cm hoch, also 16–23 cm von der Deckenantenne entfernt. Unter der Antenne zeigt das Feld senkrecht nach unten, der Chip liegt aber fast waagerecht. Gelesen würde nur unter den Antennenkanten.
- **Seitenwand:** Das Gitter liegt zwischen Antenne und Katze. Das Feld läuft quer zur Falle, der Chip liegt längs. Außerdem sitzt der Chip links, bei rechter Körperseite zur Antenne liegt der Hals dazwischen.
- **Rückwand:** Das Feld läuft längs zur Falle, passend zum Chip, aber der Abstand zum Nacken ist groß.
- **Ring:** Der Nacken liegt direkt im Ring oder knapp davor, und das Feld läuft längs, also in Chiprichtung. Das Gitter stört kaum, weil die Feldlinien parallel zu Seitenwänden, Boden und Decke laufen und die Rückwand ca. 14 cm entfernt ist.

## Bauvorschlag Ring

- **Innendurchmesser 18–20 cm**, damit er nicht zu eng wirkt.
- **Einbau:** senkrecht stehend, Unterkante knapp über dem Boden, Ringebene **5–8 cm vor der Napfmitte**.
- Als **offener Rahmen**, nicht als Tunnel, damit scheue Katzen nicht abgeschreckt werden.
- **Lichtschranke nicht verdecken.**
- **Gehäuse:** PETG (oder ASA) mit Drahtnut, fest am Boden verschraubt, **Kunststoffschrauben**, kein Metall in Spulennähe.
- **Zuleitung zum Modul:** kurz und verdrillt. Sie gehört zum Schwingkreis, jede Änderung erfordert neues Abstimmen.

### Windungszahlen für 580 µH (WL-134)

Grobe Startwerte aus [`sim/feldmodell.py`](../sim/feldmodell.py), Kupferlackdraht ca. 0,3 mm:

| Ring-Ø | Windungen |
|---|---|
| 10 cm | ca. 53 |
| 15 cm | ca. 41 |
| 16 cm | ca. 39 |
| 18 cm | ca. 36 |
| 20 cm | ca. 34 |
| 24 cm | ca. 30 |

Vorgehen: ein paar Windungen mehr wickeln, mit dem **LCR-Meter** messen, Windungen abnehmen bis ca. 580 µH, dann **im eingebauten Zustand** mit den Resonanzkondensatoren des Moduls abstimmen.

**Anderes Modul:** Die Tabelle gilt für 580 µH. Für ein anderes Modul die Induktivität seiner Originalantenne messen und die Windungen mit `python3 kalibrierung.py --induktivitaet <µH>` bestimmen. Der Ring braucht mehr Draht als die Originalantenne, daher etwas dickeren Draht nehmen, damit der Gleichstromwiderstand nicht höher wird.

## Falls doch an Decke, Rückwand oder Seite

- **Abstand zum Gitter** mindestens 3–4 cm, mehr ist besser. Alternativ **Ferritfolie** für 125/134 kHz zwischen Antenne und Gitter.
- **Seitenmontage außen:** Das Gitter vor der Antenne durch eine **Polycarbonatplatte** ersetzen, mindestens doppelt so groß wie die Antenne, damit kein Metallrahmen eng um die Spule liegt.
- Antenne **über bzw. hinter dem Köder** platzieren, denn dort senkt die Katze den Kopf.

## Annahmen der Simulation

- Napfmitte ca. 7 cm vor der Rückwand.
- Nacken beim Fressen 15–22 cm vor der Rückwand und 9–16 cm hoch, Kopf um 30° gesenkt. Beim Laufen 17–24 cm hoch.
- Chip liegt längs im Nacken.
- Alle Spulen auf 580 µH abgestimmt.
- Gitter als leitende Fläche mit k = 0,5–1,0.
- Lesegrenze (Feldreserve 1) aus der WL-134-Händlerangabe. Für ein anderes Modul gelten alle Reserven mal dem Faktor, den [`sim/kalibrierung.py`](../sim/kalibrierung.py) aus der gemessenen Freifeld-Reichweite berechnet, siehe [07](07-testbox.md).

**Diese Annahmen müssen mit Test-Transpondern überprüft werden**, siehe [06](06-testplan.md).
