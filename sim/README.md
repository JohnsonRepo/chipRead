# Antennen-Simulation

Grobes Feldmodell (Biot-Savart), um Antennenpositionen in der Falle (82 × 37 × 37 cm) **miteinander zu vergleichen**, für die Vereinsfalle mit Stahlgitter und eine Eigenbau-Falle ohne Gitter. Absolute Reichweiten liefert erst die Messung mit Test-Transpondern (siehe [`docs/06-testplan.md`](../docs/06-testplan.md)).

```bash
pip install numpy          # einzige Abhängigkeit
python3 feldmodell.py      # Selbsttest + Windungszahlen für 580 µH
python3 vergleich.py       # Vergleichstabellen aller Varianten
python3 vergleich.py --decke
python3 vergleich.py --ring
python3 kalibrierung.py                      # gemessene Reichweite -> Ringreserve (Übersicht)
python3 kalibrierung.py --reichweite 4.5     # Messwert aus der Testbox in cm
python3 kalibrierung.py --induktivitaet 350  # Windungen für den Ring bei gemessener Induktivität
python3 eigenbau.py                          # Eigenbau-Falle ohne Gitter: Ring, Rahmen, Zylinderspule, Seitenpaar
python3 eigenbau.py --falle 82x30x30         # andere Innenmaße in cm
python3 eigenbau.py --antenne 97x97 --reichweite 15   # mit Testbox-Messung kalibriert
python3 vergleich.py --kasten  # Kastenfalle: Antennen außen, dazu Chip links (docs/08)
python3 vergleich.py --boden   # Kastenfalle: Antenne im Boden am Napf, Metall unter der Falle (docs/08)
python3 vergleich.py --ring-seite  # Ring plus Rechteckantenne links neben dem Napf (docs/05)
python3 schwanz.py             # Kastenfalle: Spalte an der Tür, Reichweite des Schwanzes, Wucht (docs/07)
python3 teststation.py        # Teststation am Napf: Spule 45° im Schrägschlitz unter dem Napf, allgemeine Varianten (docs/11), Teil 3 Napfstation flach (docs/12)
python3 teststation.py --reichweite 12   # mit gemessener Freifeld-Reichweite in cm
python3 fraestest.py          # Frästest (nicht mehr aktuell): Testplatten mit eingefräster Antenne, Lesekarte und Napfposition (docs/13)
python3 fraestest.py --hoehe 12   # mit dem Messwert von Platte R (Chip senkrecht über der Mitte, cm)
python3 boxabstand.py         # Spulenhalterung: wie weit die Elektronikbox von der Spule weg muss (Verstimmung, Einkopplung)
python3 napfspule.py          # Kastenfalle Rev. 28: Antenne am Napf statt am Eingang, Varianten, Lage des Rings, Durchlaufen vs. Fressen (docs/07)
python3 napfspule.py --reichweite 10   # mit gemessener Reichweite der gekauften Rahmenantenne in cm
python3 wickelrahmen.py        # Kastenfalle Rev. 36/37: Steifigkeit des Wickelrahmens der Napfspule (Balkenmodell, Rev. 35, 36 und 37, docs/07)
python3 wickelrahmen.py --varianten   # zusätzlich Zwischenstufen (nur Rippe, ohne Rippe, nur tiefer Steg, nur Rippe hinten)
```

## Begriffe

- **Feldreserve:** Feldstärke am Chip geteilt durch die Lesegrenze. Die Lesegrenze ist auf die Händlerangabe des WL-134 kalibriert: 2 × 12-mm-Glaschip, 18 cm vor der Mitte der 97 × 97-mm-Originalantenne. Reserve 1 heißt also „gerade so gelesen, großer Chip, Idealbedingungen“. **Ziel: ≥ 2.**
- **k:** Wirkung des Stahlgitters hinter der Antenne als Spiegelstrom. k = 1 ist der ungünstigste Fall (ideal leitende Platte), k = 0 heißt kein Gitter.
- **Fress-Zone:** Nacken beim Fressen, 15–22 cm vor der Rückwand, 9–16 cm hoch, ±5 cm um die Mitte, Kopf 30° gesenkt.
- **Lauf-Zone:** Nacken beim Durchlaufen, 17–24 cm hoch, Chip waagerecht längs.
- **Sitz-Zone** (`eigenbau.py`): Nacken irgendwo in der geschlossenen Falle, 10 cm hinter der Tür bis 10 cm vor der Rückwand, 8–22 cm hoch.
- **Zylinderspule:** Windungen gleichmäßig über eine Länge um den Fallenkörper verteilt. Induktivität nach Wheeler, gegen das Neumann-Integral geprüft.
- **Kippwinkel:** größte Neigung des Chips gegen die Längsachse, bei der beim Fressen überall noch gelesen wird.
- **Kalibrierung:** `kalibrierung.py` ersetzt die Händlerangabe durch die in der Testbox gemessene Reichweite eines Moduls ([`docs/09-testbox.md`](../docs/09-testbox.md)). Weil der Ring auf dieselbe Induktivität gewickelt wird wie die Originalantenne, skalieren alle Reserven mit einem Faktor.
- **Lesekarte** (`fraestest.py`): Höhe über der Testplatte, in der ein Chip beim Absenken von oben zuerst gelesen wird, je Messpunkt und Chiplage. Mit `--hoehe` oder `--reichweite` gilt ein Messwert statt der Händlerangabe, das Skript rechnet dann auch die Zeilen der Kastenfalle neu.

## Was das Modell nicht abbildet

- **Verstimmung durch Metall:** Wird in der Praxis über die Resonanzkondensatoren des Moduls ausgeglichen.
- **Wirbelstromverluste und Gitterstruktur:** Das Gitter ist vereinfacht als Spiegelstrom modelliert, nicht als echte Maschenstruktur.
- **Abschirmung durch Körpergewebe:** Bei 134 kHz gering.
- **Exakte Chiplage:** Sie streut je Tier.

Die Ergebnisse stehen in [`docs/05-antenne.md`](../docs/05-antenne.md), für die Antennen außen an der Kastenfalle in [`docs/08`](../docs/08-erkennung-und-chippruefung.md), für die zwei Testplatten (Frästest, nicht mehr aktuell) in [`docs/13`](../docs/13-fraestest.md).
