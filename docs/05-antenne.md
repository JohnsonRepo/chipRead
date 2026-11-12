# 05 – Antenne: Position, Simulation, Bauvorschlag

## Ergebnis vorweg

- **Vereinsfalle mit Stahlgitter:** Ein Ring um den Futternapf ist mit großem Abstand die beste Lösung. Die Deckenmontage scheidet auch mit Abstand zum Gitter aus.
- **Eigenbau-Falle ohne Gitter:** Eine **Zylinderspule um den Fallenkörper** ist die beste Lösung, eine Antenne reicht. Siehe [Eigenbau-Falle ohne Gitter](#eigenbau-falle-ohne-gitter).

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

## Zweite Antenne links neben dem Napf

**Ergebnis:** Der Ring liest den Normalfall (Chip längs) allein. Eine zweite Antenne links neben dem Napf hilft nur, wenn der Chip quer oder senkrecht liegt, also gewandert ist oder die Katze schräg steht. Erst nach einer Messung entscheiden.

Gerechnet mit `python3 vergleich.py --ring-seite`:

- **Ring:** Ø 20 cm, Ringebene 7 cm vor der Napfmitte.
- **Seitenantenne:** Originalantenne 97 × 97 mm an der linken Seite der Katze, innen 5 cm vor dem Gitter, Mitte 12 cm hoch.
- **Betrieb:** abwechselnd, je Position zählt die bessere Antenne.
- **Werte:** Anteil der Nackenpositionen mit Reserve ≥ 1, in Klammern ≥ 2. Die Spanne ergibt sich aus k = 1,0 bis 0,5.

| Nacken, Chiplage | nur Ring | Ring + Seitenantenne auf der Ringebene | Ring + Seitenantenne 8 cm davor |
|---|---|---|---|
| Kopf im Ring, Chip mittig, längs | 100 % (100 %) | 100 % (100 %) | 100 % (100 %) |
| Kopf im Ring, Chip links, längs | 100 % (100 %) | 100 % (100 %) | 100 % (100 %) |
| Kopf im Ring, Chip links, quer | 85 % (70–71 %) | **100 %** (99–100 %) | 88–95 % (72 %) |
| Kopf im Ring, Chip links, senkrecht | 55 % (29–30 %) | 65–66 % (31–33 %) | 56 % (29–30 %) |
| 10–20 cm vor dem Ring, längs | 99–100 % (54–57 %) | 99–100 % (54–57 %) | 99–100 % (55–58 %) |
| 10–20 cm vor dem Ring, quer | 14 % (0 %) | 14 % (0 %) | 30–37 % (8–11 %) |
| 30 cm um den Ring, Lage beliebig | 58–59 % (41 %) | 61–63 % (43–44 %) | 63–65 % (46–47 %) |

Zonen: „Kopf im Ring“ heißt Nacken 6 cm vor bis 2 cm hinter der Ringebene, 7–14 cm hoch. „Chip links“ heißt 3–6 cm links der Körpermitte. „Lage beliebig“ ist das Mittel über längs, quer und senkrecht, etwa für eine Katze, die sich nach dem Fang dreht.

**Warum der Gewinn klein ist:** Das Feld der Seitenantenne läuft quer durch die Falle. Ein längs liegender Chip sieht davon fast nichts, und diesen Fall deckt der Ring schon ab.

**Die beiden Antennen koppeln, wenn die Seitenantenne nicht auf der Ringebene sitzt.** Koppelfaktor laut Modell (ohne Gitter):

| Mitte der Seitenantenne vor der Ringebene | 0 cm | 3 cm | 5 cm | 8 cm | 12 cm |
|---|---|---|---|---|---|
| Koppelfaktor | 0 % | 2,7 % | 3,8 % | 3,3 % | 2,0 % |

- **Mittig auf der Ringebene** heben sich die Felder auf, die Antennen beeinflussen sich nicht.
- **Versetzt** zieht der Schwingkreis des gerade abgeschalteten Moduls Energie aus dem Ring. Bei einer Güte von ca. 25 (Abschätzung, ungeprüft) und 3–4 % Kopplung kann der Strom im Ring grob auf die Hälfte bis zwei Drittel fallen, falls der Schwingkreis des abgeschalteten Moduls geschlossen bleibt. Ob das beim ZC-134 so ist, ist nicht gemessen.
- **Folge:** Die Seitenantenne gehört mit ihrer Mitte genau auf die Ringebene. Die Variante „8 cm davor“ liest zwar vor dem Ring etwas mehr, kostet aber womöglich Reichweite am Ring.

**Preis der zweiten Antenne:** zweites Modul, mehr Strom, jede Antenne liest nur die halbe Zeit, ein weiteres Kabel in Reichweite der Katze.

**Vorgehen:** Zuerst den Ring allein bauen und mit dem Test-Transponder längs, quer und senkrecht messen ([06](06-testplan.md), Schritt 5). Bleibt quer eine Lücke, das zweite Modul mit seiner Originalantenne links dazusetzen und die Reichweite des Rings einmal mit und einmal ohne angeschlossene Seitenantenne messen.

**Kastenfalle:** Das Bild ist fast dasselbe (Chip links quer 84 % → 100 %, senkrecht 54 % → 70 %, Seitenantenne außen auf dem Polycarbonat). Ein Ring im Innenraum widerspricht dort aber der Vorgabe „Antennen außen“, siehe [08](08-erkennung-und-chippruefung.md).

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

## Eigenbau-Falle ohne Gitter

Holzrahmen, Seiten aus Plexiglas oder Polycarbonat (Stand 30.10.2026). Ohne Gitter darf die Spule **um den ganzen Fallenkörper** laufen. Sie liegt außen auf den Wänden, die Katze kommt nicht heran, und im Innenraum steht nichts, das scheue Katzen abschreckt. Das Feld läuft längs durch die Falle, also in Chiprichtung.

Simulation mit [`sim/eigenbau.py`](../sim/eigenbau.py), Falle innen 82 × 37 × 37 cm, Kalibrierung auf die WL-134-Händlerangabe:

| Variante | Fressen Median / Min | Kippwinkel | Laufbahnen ≥ 2 | Sitzpositionen ≥ 1 / ≥ 2 |
|---|---|---|---|---|
| Ring Ø 16 cm um den Napf | 21,6 / 9,1 | 84° | 22 % | 32 % / 22 % |
| Rahmenspule (alle Windungen in einem Rahmen, 20 cm vor der Rückwand) | 4,4 / 3,9 | 75° | 100 % | 58 % / 43 % |
| 3 Rahmen in Reihe | 3,2 / 3,1 | 71° | 100 % | 100 % / 100 % |
| Zylinderspule 30 cm (hinterer Teil) | 6,0 / 5,4 | 79° | 100 % | 91 % / 74 % |
| **Zylinderspule 57 cm** (15 cm hinter der Tür bis 10 cm vor der Rückwand) | **5,0 / 4,5** | **77°** | **100 %** | **100 % / 100 %** |

- **Sitzpositionen:** Nacken irgendwo in der geschlossenen Falle, 8–22 cm hoch. Das zählt, weil das Lesegerät erst nach dem Auslösen aufwacht. Dann sitzt die Katze nicht unbedingt am Napf.
- **Kippwinkel:** So weit darf der Chip gegen die Längsachse geneigt sein und wird beim Fressen überall noch gelesen.
- **Verteilt wickeln statt bündeln:** Bei gleicher Induktivität passen verteilt mehr Windungen auf die Spule, das gibt mehr Feld (3 gebündelte Rahmen: Minimum 3,1, verteilt: 4,5).
- **Kleinerer Querschnitt hilft:** Bei 30 × 30 cm liegen die großen Spulen ca. 30 % höher (`python3 eigenbau.py --falle 82x30x30`).

### Wie stark muss das Modul sein?

Die großen Spulen brauchen ein Modul, das die Händlerangabe annähernd erreicht. Nötige Freifeld-Reichweite des WL-134 (2 × 12 mm, längs, 97 × 97-mm-Antenne), damit die Feldreserve an allen Fresspositionen ≥ 2 ist:

| Variante | Reichweite ab |
|---|---|
| Ring Ø 16 cm | 10 cm |
| Zylinderspule 30 cm | 12,5 cm |
| Zylinderspule 57 cm | 13,5 cm |
| Rahmenspule | 14,3 cm |
| 3 Rahmen | 15,5 cm |

Der Nutzerbericht zum WL-134 (16–18 cm, siehe [04](04-hardware-konzept.md)) liegt darüber. **Entscheidung nach der Testbox-Messung** (`python3 eigenbau.py --antenne 97x97 --reichweite <cm>`): ab ca. 14 cm die Zylinderspule über die ganze Falle, zwischen 10 und 14 cm die Zylinderspule über den hinteren Teil oder den Ring um den Napf, unter 10 cm reicht das Modul nicht.

### Wie viele Antennen?

**Eine.** Die Zylinderspule liest Chips, die längs liegen, und bei Reserve 4,5 auch solche, die bis ca. 77° geneigt sind. Es fehlen nur Chips, die nahezu quer liegen. Dafür wäre ein **Seitenpaar** die zweite Antenne: je eine Spule an beiden Seitenwänden, in Reihe, Feld quer durch die Falle. Es liest quer liegende Chips auf allen Laufbahnen und an 65 % der Sitzpositionen, längs liegende gar nicht. Es braucht ein eigenes Modul, beide senden abwechselnd (ca. 300 ms), nie gleichzeitig. Nachrüsten erst, wenn beim Nachscannen mit dem Handlesegerät Chips auffallen, die das Gerät verpasst hat.

### Bauhinweise

- **Wicklung** (580 µH, Falle 82 × 37 × 37 cm): Zylinderspule 57 cm mit ca. 48 Windungen im Abstand von ca. 12 mm, ca. 75 m Draht. Der Draht ist viel länger als bei der Originalantenne, deshalb dicker nehmen (Kupferlackdraht 0,5–0,6 mm oder isolierte Litze 0,25 mm²), damit der Gleichstromwiderstand nicht über dem der Originalantenne liegt. Halt geben vier Eckleisten mit Kerben im Windungsabstand, aus Holz oder als gedruckte Kammleisten aus PETG.
- **Abgleich:** ein paar Windungen mehr wickeln, mit dem LCR-Meter auf ca. 580 µH bringen (für das WL-134 werden im Forum 600–620 µH genannt) und im eingebauten Zustand mit den Kondensatoren des Moduls abstimmen.
- **Außen und geschützt:** Der Draht liegt außen auf den Wänden, unter dem Boden in Nuten oder über Kufen, damit er beim Abstellen nicht scheuert. Gegen Wetter abdecken.
- **Metall mindestens 20 cm von der Spule:** Türmechanik, Hubmagnet, Akku (die Zellen haben Stahlbecher) und Elektronik vor das vordere Spulenende setzen. Keine Alu-Leisten, kleine Schrauben stören kaum. **Napf aus Kunststoff oder Keramik, kein Edelstahl.**
- **Zuleitung** zum Modul kurz und verdrillt, das Modul nahe am Spulenende.

### Gehäuse und Tierschutz

- **Polycarbonat statt Acrylglas:** Acryl kann brechen, wenn eine panische Katze dagegen springt, besonders bei Kälte. Polycarbonat (z. B. Makrolon) ist praktisch unzerbrechlich. Für draußen UV-beständige Platten nehmen.
- **Belüftung:** Eine geschlossene durchsichtige Box heizt sich in der Sonne schnell auf. Reichlich Lüftungslöcher oder -schlitze vorsehen, die Falle in den Schatten stellen und nach dem Fang abdecken.
- Plattenkanten in Nuten führen, keine scharfen Kanten im Innenraum.

## Annahmen der Simulation

- Napfmitte ca. 7 cm vor der Rückwand.
- Nacken beim Fressen 15–22 cm vor der Rückwand und 9–16 cm hoch, Kopf um 30° gesenkt. Beim Laufen 17–24 cm hoch.
- Chip liegt längs im Nacken.
- Alle Spulen auf 580 µH abgestimmt.
- Gitter als leitende Fläche mit k = 0,5–1,0. Eigenbau-Falle: kein Gitter, Spule 1 cm außerhalb der Innenmaße.
- Sitzpositionen (Eigenbau): 10 cm hinter der Tür bis 10 cm vor der Rückwand, ±8 cm um die Mitte, 8–22 cm hoch, Chip längs.
- Lesegrenze (Feldreserve 1) aus der WL-134-Händlerangabe. Für ein anderes Modul gelten alle Reserven mal dem Faktor, den [`sim/kalibrierung.py`](../sim/kalibrierung.py) aus der gemessenen Freifeld-Reichweite berechnet, siehe [09](09-testbox.md).

**Diese Annahmen müssen mit Test-Transpondern überprüft werden**, siehe [06](06-testplan.md).
