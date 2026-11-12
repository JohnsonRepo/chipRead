# Antennen-Simulation

Grobes Feldmodell (Biot-Savart), um Antennenpositionen in der Falle (82 × 37 × 37 cm) **miteinander zu vergleichen**. Absolute Reichweiten liefert erst die Messung mit Test-Transpondern (siehe [`docs/06-testplan.md`](../docs/06-testplan.md)).

```bash
pip install numpy          # einzige Abhängigkeit
python3 feldmodell.py      # Selbsttest + Windungszahlen für 580 µH
python3 vergleich.py       # Vergleichstabellen aller Varianten
python3 vergleich.py --decke
python3 vergleich.py --ring
python3 vergleich.py --kasten  # Kastenfalle: Antennen außen, dazu Chip links (docs/08)
python3 vergleich.py --boden   # Kastenfalle: Antenne im Boden am Napf, Metall unter der Falle (docs/08)
python3 vergleich.py --ring-seite  # Ring plus Rechteckantenne links neben dem Napf (docs/05)
python3 schwanz.py             # Kastenfalle: Spalte an der Tür, Reichweite des Schwanzes, Wucht (docs/07)
```

## Begriffe

- **Feldreserve:** Feldstärke am Chip geteilt durch die Lesegrenze. Die Lesegrenze ist auf die Händlerangabe des WL-134 kalibriert: 2 × 12-mm-Glaschip, 18 cm vor der Mitte der 97 × 97-mm-Originalantenne. Reserve 1 heißt also „gerade so gelesen, großer Chip, Idealbedingungen“. **Ziel: ≥ 2.**
- **k:** Wirkung des Stahlgitters hinter der Antenne als Spiegelstrom. k = 1 ist der ungünstigste Fall (ideal leitende Platte), k = 0 heißt kein Gitter.
- **Fress-Zone:** Nacken beim Fressen, 15–22 cm vor der Rückwand, 9–16 cm hoch, ±5 cm um die Mitte, Kopf 30° gesenkt.
- **Lauf-Zone:** Nacken beim Durchlaufen, 17–24 cm hoch, Chip waagerecht längs.

## Was das Modell nicht abbildet

- **Verstimmung durch Metall:** Wird in der Praxis über die Resonanzkondensatoren des Moduls ausgeglichen.
- **Wirbelstromverluste und Gitterstruktur:** Das Gitter ist vereinfacht als Spiegelstrom modelliert, nicht als echte Maschenstruktur.
- **Abschirmung durch Körpergewebe:** Bei 134 kHz gering.
- **Exakte Chiplage:** Sie streut je Tier.

Die Ergebnisse stehen in [`docs/05-antenne.md`](../docs/05-antenne.md), für die Antennen außen an der Kastenfalle in [`docs/08`](../docs/08-erkennung-und-chippruefung.md).
