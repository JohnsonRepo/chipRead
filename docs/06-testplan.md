# 06 – Testplan und Messprotokoll

Die Simulation vergleicht nur Varianten. Ob das Konzept trägt, zeigen erst Messungen. **Vor dem Drucken von Gehäusen testen.**

## Material

- Lesemodul 134,2 kHz FDX-B (WL-134 und/oder RFIDRW-E-TTL)
- **Bestellt (30.10.2026):** FDX-B-Lesemodul, Platine 26 × 26 mm, Antenne 74 × 54 × 1,5 mm, 5 V (alles Händlerangaben, Typbezeichnung und Datenblatt fehlen noch), siehe [04](04-hardware-konzept.md)
- ESP32 ideaspark mit Display (58,4 × 31,4 mm) zum Anzeigen der Nummer, Firmware: [`firmware/tischtest`](../firmware/tischtest/README.md). Am Prüfstand: OLED-Variante (SSD1306, I2C an GPIO 21/22, 0x3C), USB-Seriell CH340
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
| 31.10.2026 | Testmodul 26 × 26 mm (Typ unbekannt) | Prüfstand, Originalantenne | – | keiner | – | Inbetriebnahme: Tischtest-Firmware geflasht, OLED erkannt, Lesefenster 8 s ohne Transponder: 0 Byte vom Modul | Ohne Transponder erwartet. Datenfluss Modul → ESP32 erst mit Transponder prüfbar |
| 31.10.2026 | Testmodul 26 × 26 mm (Typ unbekannt) | – | – | – | – | TXD-Ruhepegel 4,7 V | Modul an 5 V vom ESP32. Über der Grenze von 3,6 V, daher Teiler 1 kΩ / 2 kΩ (≈ 3,1 V an GPIO 26) |
| 31.10.2026 | keins (TXD abgezogen) | – | – | Testpaket 999 000000123456 | – | Selbsttest mit Brücke D25–D26: TEST OK, 30 Byte über UART (9600 Baud), 0 Prüfsummenfehler | ESP32-Seite geprüft: GPIO 26, UART, Parser, Display |
| 31.10.2026 | – | – | – | – | – | Lesefenster öffnete sich bei 2 von 5 Neustarts ohne Tastendruck (nach 1,8 s und 3,4 s) | Ursache offen, vermutet: Störungen auf der Tasterleitung GPIO 27 (schwacher interner Pull-up). Bei den letzten 2 Neustarts nicht mehr aufgetreten |
| 02.11.2026 | Testmodul 26 × 26 mm (Typ unbekannt) | Originalantenne 74 × 54 mm | – | – | – | Gleichstromwiderstand der Antenne 11 Ω | Spule durchgängig. Vorher kein Messwert, weil der Lack an den Drahtenden isolierte |
| 02.11.2026 | Testmodul 26 × 26 mm (Typ unbekannt) | Prüfstand, Originalantenne | – | Typ nicht festgehalten | senkrecht zur Antenne (Anweisung) | 2 Lesefenster, 90 s und 60 s: 0 Byte vom Modul | Ob der Chip in beiden Fenstern davorlag, ist nicht bestätigt. Prüfung von J3, D26 und Modulstrom steht aus, Ursache offen |
| | | | | | | | |
