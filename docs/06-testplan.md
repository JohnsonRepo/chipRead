# 06 – Testplan und Messprotokoll

Die Simulation vergleicht nur Varianten. Ob das Konzept trägt, zeigen erst Messungen. **Vor dem Drucken von Gehäusen testen.**

## Material

- Lesemodul 134,2 kHz FDX-B (WL-134 und/oder RFIDRW-E-TTL)
- **Bestellt (30.10.2026):** FDX-B-Lesemodul, Platine 26 × 26 mm, Antenne 74 × 54 × 1,5 mm, 5 V (alles Händlerangaben, Typbezeichnung und Datenblatt fehlen noch), siehe [04](04-hardware-konzept.md)
- ESP32 ideaspark mit Display (58,4 × 31,4 mm) zum Anzeigen der Nummer, Firmware: [`firmware/tischtest`](../firmware/tischtest/README.md)
- **Prüfstand** für Schritt 1 und 2: [`cad/ChipLeser_Pruefstand`](../cad/README.md) (Antennenhalter, Messschiene mit Skala, Transponder-Schlitten)
- **Test-Transponder FDX-B**, möglichst beide Größen: 2 × 12 mm und **1,4 × 8 mm** (z. B. 10 Stück für ca. 32 €)
- ESP32 oder USB-UART-Adapter zum Mitlesen
- LCR-Meter, Kupferlackdraht ca. 0,3 mm
- Holzstab oder Kunststoffstab als Transponderhalter (kein Metall)
- Akku 2S Li-Ion oder Labornetzteil (linear, kein Schaltnetzteil)

## Schritte

1. **Tischtest:** Modul mit Originalantenne betreiben, Nummer per UART lesen. Format prüfen: Stimmt die Ausgabe mit der auf dem Transponder gedruckten 15-stelligen Nummer überein?
2. **Freifeld-Reichweite:** Transponder auf der Antennenachse, längs und quer zur Achse ausgerichtet, je Chipgröße. Das ist die Kalibrierung des Modells: Händlerangabe 18 cm für 2 × 12 mm.
3. **Antenne in der Falle,** provisorisch an der geplanten Stelle, Abstand zum Gitter notieren. Abstimmung mit den Resonanzkondensatoren wiederholen.
4. **Durchgangstest:** Transponder am Stab **waagerecht in Laufrichtung** in Nackenhöhe durch die Falle führen (17–24 cm hoch), außerdem in Fressposition (9–16 cm hoch, 15–22 cm vor der Rückwand).
5. **Ring:** wickeln, auf ca. 580 µH abgleichen, einbauen, Schritt 4 wiederholen, zusätzlich mit dem Chip 0/5/10/15 cm vor der Ringebene.
6. **Stromaufnahme** messen: Lesen, Deep Sleep, Laufzeit mit dem Akku hochrechnen.
7. **Temperatur:** Lesetest kalt (z. B. Kühlschrank), falls ein Modul mit 0 °C Untergrenze eingesetzt wird.

## Messprotokoll

| Datum | Modul | Antenne / Position | Abstand Gitter | Chip | Ausrichtung | Max. Leseabstand / Ergebnis | Bemerkung |
|---|---|---|---|---|---|---|---|
| | | | | | | | |
