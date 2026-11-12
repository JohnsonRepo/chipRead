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
5. **Ring:** wickeln, auf ca. 580 µH abgleichen, einbauen, Schritt 4 wiederholen, zusätzlich mit dem Chip 0/5/10/15 cm vor der Ringebene. Den Chip dabei auch **quer und senkrecht** halten (gewanderter Chip). Bleibt dort eine Lücke, eine zweite Antenne links neben dem Napf erproben ([05](05-antenne.md#zweite-antenne-links-neben-dem-napf)) und die Reichweite des Rings mit und ohne angeschlossene zweite Antenne messen.
6. **Stromaufnahme** messen: Lesen, Deep Sleep, Laufzeit mit dem Akku hochrechnen.
7. **Temperatur:** Lesetest kalt (z. B. Kühlschrank), falls ein Modul mit 0 °C Untergrenze eingesetzt wird.

### Kastenfalle: Erkennung und Lesen vor dem Auslösen ([08](08-erkennung-und-chippruefung.md))

8. **Lichtschranken auf dem Tisch:** 25 cm Strecke, unterbrechen mit der Hand und mit einem dünnen Stab (Bein), Ansprechzeit notieren. Mit Taschenlampe und in der Sonne prüfen, ob „frei“ stabil bleibt. LED-Strom so weit senken, wie es sicher geht.
9. **Durch das Polycarbonat:** Kamera-Test durch zwei Platten, dann Schritt 8 mit den Platten im Strahl wiederholen.
10. **Module:** Zeit vom Einschalten bis zur ersten Lesung messen, sie bestimmt die Wechselzeit (Startwert 300 ms). Hörtest: Ohr an die Antenne, tickt es beim Wechseln?
11. **Antennen außen** (Dach und linke Seitenwand, je 50 cm hinter dem Stirnbrett): Transponder am Stab, waagerecht längs, durch den Kasten führen, 10, 15 und 20 cm hoch, mittig und 5 cm links und rechts. Außerdem in Fressposition (9–16 cm hoch, 15–22 cm vor dem Heckbrett). Jede Antenne einmal mit und einmal ohne die zweite. Ergebnis gegen `python3 vergleich.py --kasten` halten.
12. **Auslösen ohne Katze:** Magnet per ESP32 20-mal auslösen, dazu Neustarts und Akku ab- und anstecken: Der Magnet darf dabei nie zucken. Bedingung „A seit 2 s frei“ prüfen. **Schwanzschutz:** Schläuche 10, 20 und 25 mm dick unter die Tür legen und auslösen. Die Tür muss auf dem Anschlag stehen bleiben und darf keinen Schlauch berühren, der Riegel muss einrasten. Spalt unter der geschlossenen Tür messen, auch angehoben bis an den Riegel ([07](07-kastenfalle.md#schwanzschutz-nachrechnung)). Erst danach mit Tieren.
13. **Probebetrieb A:** einige Nächte fangen und protokollieren: Lesung schon beim Hereinlaufen? Zeit am Napf (B unterbrochen), Lesungen je Besuch, Fehlauslösungen der Schranken. Daraus die Zeiten für Betriebsart B festlegen.

## Messprotokoll

| Datum | Modul | Antenne / Position | Abstand Gitter | Chip | Ausrichtung | Max. Leseabstand / Ergebnis | Bemerkung |
|---|---|---|---|---|---|---|---|
| 07.11.2026 | ZC-134 (Bauart WL-134) | Originalantenne 97 × 97 mm, Tischaufbau | ohne Gitter | Nummer `901 021000239915`, Bauform nicht notiert | nicht notiert | 20 gültige Lesungen in etwa 4 Minuten, kein Prüfsummenfehler. Abstand nicht gemessen | Paketformat (30 Byte) und 9600 Baud am echten Modul bestätigt. TXD ca. 4,5–4,7 V, hinter dem Teiler 1 kΩ / 2 kΩ ca. 3 V. Das Modul meldet eine Nummer nur einmal je Annäherung |
| 12.11.2026 | ZC-134 (Bauart WL-134) | Originalantenne 97 × 97 mm, Tischaufbau | ohne Gitter | nicht notiert | nicht notiert | Mit Labornetzteil deutlich geringere Reichweite als mit 9-V-Block. Abstände nicht gemessen | Das Netzteil stört den Empfänger (Typ nicht notiert). Für Messungen nur Batterie oder Akku direkt am Modul verwenden |
