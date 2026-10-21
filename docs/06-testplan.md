# 06 – Testplan und Messprotokoll

Die Simulation vergleicht nur Varianten. Ob das Konzept trägt, zeigen erst Messungen. **Vor dem Drucken von Gehäusen testen.**

## Material

- Lesemodul 134,2 kHz FDX-B (WL-134 und/oder RFIDRW-E-TTL). **Zum Testen bestellt (21.10.2026):** DONGKER-Modul 26 × 26 mm mit Antenne 74 × 54 mm, siehe [07](07-testbox.md)
- **Testbox** (Messschiene) für reproduzierbare Abstände, Bauplan in [07](07-testbox.md)
- **Test-Transponder FDX-B**, möglichst beide Größen: 2 × 12 mm und **1,4 × 8 mm** (z. B. 10 Stück für ca. 32 €)
- ESP32 oder USB-UART-Adapter zum Mitlesen
- LCR-Meter, Kupferlackdraht ca. 0,3 mm
- Holzstab oder Kunststoffstab als Transponderhalter (kein Metall)
- Akku 2S Li-Ion oder Labornetzteil (linear, kein Schaltnetzteil)

## Schritte

1. **Tischtest:** Modul mit Originalantenne betreiben, Nummer per UART lesen. Format prüfen: Stimmt die Ausgabe mit der auf dem Transponder gedruckten 15-stelligen Nummer überein? Ablauf in [07](07-testbox.md), Abschnitt „Inbetriebnahme“.
2. **Freifeld-Reichweite:** Transponder auf der Antennenachse, längs und quer zur Achse ausgerichtet, je Chipgröße. In der Testbox, Messreihen M1–M7 in [07](07-testbox.md). Das ist die Kalibrierung des Modells: `cd sim && python3 kalibrierung.py --reichweite <cm>`. Händlerangaben zum Vergleich: WL-134 18 cm (97 × 97 mm), DONGKER-ähnliches Modul ca. 4 cm (74 × 54 mm), jeweils 2 × 12 mm.
3. **Antenne in der Falle,** provisorisch an der geplanten Stelle, Abstand zum Gitter notieren. Abstimmung mit den Resonanzkondensatoren wiederholen.
4. **Durchgangstest:** Transponder am Stab **waagerecht in Laufrichtung** in Nackenhöhe durch die Falle führen (17–24 cm hoch), außerdem in Fressposition (9–16 cm hoch, 15–22 cm vor der Rückwand).
5. **Ring:** wickeln, auf die Induktivität der Originalantenne des Moduls abgleichen (WL-134: ca. 580 µH, sonst `python3 kalibrierung.py --induktivitaet <µH>`), einbauen, Schritt 4 wiederholen, zusätzlich mit dem Chip 0/5/10/15 cm vor der Ringebene.
6. **Stromaufnahme** messen: Lesen, Deep Sleep, Laufzeit mit dem Akku hochrechnen.
7. **Temperatur:** Lesetest kalt (z. B. Kühlschrank), falls ein Modul mit 0 °C Untergrenze oder ohne Temperaturangabe (DONGKER) eingesetzt wird, siehe M7 in [07](07-testbox.md).

## Moduldaten (gemessen)

Aus der Inbetriebnahme, siehe [07](07-testbox.md).

| Eigenschaft | DONGKER (Testmodul) | Bemerkung |
|---|---|---|
| Pinbelegung bestätigt | | |
| Antenne: Maße, Widerstand (Ω), Induktivität (µH) | | |
| Abstimmmöglichkeit (Lötbrücken, Trimmer) | | |
| Strom ohne / mit Chip (mA), Spannung am Modul (V) | | |
| TX-Ruhepegel (V) | | |
| Ausgabeverhalten (einmal / wiederholt, Takt) | | |
| Datenformat: Rohdaten (Hex) und Nummer vom Aufkleber | | |
| Fehllesungen in 5 min ohne Chip | | |

## Messprotokoll

Reichweite d_max = größter Abstand mit mindestens 9 von 10 Lesungen, d_ein = erste Lesung bei langsamer Annäherung (Begriffe in [07](07-testbox.md)).

| Datum | Messreihe | Modul | Antenne / Position | Abstand Gitter | Versorgung (U am Modul) | Chip (Größe, Nr.) | Ausrichtung, Versatz | d_ein / d_max / Ergebnis | Bemerkung |
|---|---|---|---|---|---|---|---|---|---|
| | | | | | | | | | |
