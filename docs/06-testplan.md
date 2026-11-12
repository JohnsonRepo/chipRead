# 06 – Testplan und Messprotokoll

Die Simulation vergleicht nur Varianten. Ob das Konzept trägt, zeigen erst Messungen. **Vor dem Drucken von Gehäusen testen.**

## Material

- Lesemodul 134,2 kHz FDX-B (WL-134 und/oder RFIDRW-E-TTL). **Zum Testen bestellt:** DONGKER-Modul, Platine 26 × 26 mm, Antenne 74 × 54 × 1,5 mm, 5 V (Händlerangaben, Datenblatt fehlt noch), siehe [04](04-hardware-konzept.md) und [09](09-testbox.md)
- **Testbox** (Messschiene) für reproduzierbare Abstände, Bauplan und Messreihen in [09](09-testbox.md)
- **Prüfstand** für Schritt 1 und 2: [`cad/ChipLeser_Pruefstand`](../cad/README.md) (Antennenhalter, Messschiene mit Skala, Transponder-Schlitten), das gedruckte Gegenstück zur Testbox
- ESP32 ideaspark mit Display (58,4 × 31,4 mm) zum Anzeigen der Nummer, Firmware: [`firmware/tischtest`](../firmware/tischtest/README.md)
- **Test-Transponder FDX-B**, möglichst beide Größen: 2 × 12 mm und **1,4 × 8 mm** (z. B. 10 Stück für ca. 32 €)
- ESP32 oder USB-UART-Adapter zum Mitlesen
- LCR-Meter, Kupferlackdraht ca. 0,3 mm
- Holzstab oder Kunststoffstab als Transponderhalter (kein Metall)
- Akku 2S Li-Ion oder Labornetzteil (linear, kein Schaltnetzteil)

## Schritte

1. **Tischtest:** Modul mit Originalantenne betreiben, Nummer per UART lesen. Format prüfen: Stimmt die Ausgabe mit der auf dem Transponder gedruckten 15-stelligen Nummer überein? Ablauf in [09](09-testbox.md), Abschnitt „Inbetriebnahme“.
2. **Freifeld-Reichweite:** Transponder auf der Antennenachse, längs und quer zur Achse ausgerichtet, je Chipgröße. In der Testbox, Messreihen M1–M7 in [09](09-testbox.md). Das ist die Kalibrierung des Modells: `cd sim && python3 kalibrierung.py --reichweite <cm>`. Händlerangaben zum Vergleich: WL-134 18 cm (97 × 97 mm), DONGKER-ähnliches Modul ca. 4 cm (74 × 54 mm), jeweils 2 × 12 mm.
3. **Antenne in der Falle,** provisorisch an der geplanten Stelle, Abstand zum Gitter notieren. Abstimmung mit den Resonanzkondensatoren wiederholen.
4. **Durchgangstest:** Transponder am Stab **waagerecht in Laufrichtung** in Nackenhöhe durch die Falle führen (17–24 cm hoch), außerdem in Fressposition (9–16 cm hoch, 15–22 cm vor der Rückwand).
5. **Ring:** wickeln, auf die Induktivität der Originalantenne des Moduls abgleichen (WL-134: ca. 580 µH, sonst `python3 kalibrierung.py --induktivitaet <µH>`), einbauen, Schritt 4 wiederholen, zusätzlich mit dem Chip 0/5/10/15 cm vor der Ringebene.
6. **Stromaufnahme** messen: Lesen, Deep Sleep, Laufzeit mit dem Akku hochrechnen. Für die Eigenbau-Falle zusätzlich die ganze Schaltung, Tabelle „Strom der Schaltung“ unten und [10](10-schaltung.md).
7. **Temperatur:** Lesetest kalt (z. B. Kühlschrank), falls ein Modul mit 0 °C Untergrenze oder ohne Temperaturangabe (DONGKER) eingesetzt wird, siehe M7 in [09](09-testbox.md).

## Moduldaten (gemessen)

Aus der Inbetriebnahme, siehe [09](09-testbox.md).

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

## Strom der Schaltung (gemessen)

Eigenbau-Falle, Schaltung aus [10](10-schaltung.md). Ruhestrom mit dem Multimeter im µA-Bereich zwischen Akku und Hauptschalter messen, die Sitzung im mA-Bereich mit Stoppuhr oder mit einem USB-Messgerät am 5-V-Ausgang.

| Messung | Erwartet (Schätzung) | Gemessen | Bemerkung |
|---|---|---|---|
| Ruhestrom, Lichtschranke aus | < 50 µA | | |
| Ruhestrom mit den drei gepulsten Lichtschranken | ca. 0,4 mA | | |
| Lesen (Lesemodul und ESP32) | ca. 170 mA | | Modul notieren |
| Kamera- und Funksitzung: Dauer, mittlerer Strom, Ladung | ca. 1,5 min, ca. 10 mAh | | Netzqualität notieren |
| Bereitschaft: Modem eingebucht und schlafend, Pi aus | ca. 5–10 mA | | Power-LED des HATs entfernt? |
| HAT an, Pi aus, USB gesteckt: Spannung am 5-V-Pin des Pi | 0 V | | sonst Schottky-Diode in der VBUS-Ader |
| HAT an, Pi aus: Pegel an RI | ca. 3,3 V | | sonst 3,3 V vom Board an Pin 1 der HAT-Leiste |
| Funkempfänger im FUNK-Betrieb | höchstens ca. 5 mA | | |
| Reichweite der Fernbedienung vor Ort | | | in m, Gelände und Lage des Gehäuses notieren |
| Türschranke: Tür fällt nicht, solange etwas in der Tür ist | Sperre greift in AUTO und FUNK | | mit Karton oder Holzklotz prüfen, nicht mit der Hand |
| Aufnahme an Lichtschranke A: Zeit von der Unterbrechung bis zum ersten Videobild | 10–15 s mit schlankem System, 20–40 s mit Standardsystem | | Pi-Image und Startdienste notieren |
| Aufnahme an Lichtschranke A ohne Fang: Ladung | ca. 8–10 mAh | | Dauer der Aufnahme notieren |
| Nachts, Aufnahme läuft (IR-Strahler an): Werte ohne LED an hinten, Tür und A | unter 2/3 des Messbereichs, keine Schranke geblendet | | sonst R5, R5b, R5c anpassen oder Strahler anders ausrichten |
| 5-V-Schiene aus, Pi aus | 0 µA | | Kontrolle: keine Rückspeisung über die UART |
| Alle drei Lichtschranken in voller Sonne: Wert ohne LED | unter 2/3 des Messbereichs | | sonst R5, R5b bzw. R5c anpassen |

### Kastenfalle: Erkennung und Lesen vor dem Auslösen ([08](08-erkennung-und-chippruefung.md))

8. **Lichtschranken auf dem Tisch:** 25 cm Strecke, unterbrechen mit der Hand und mit einem dünnen Stab (Bein), Ansprechzeit notieren. Mit Taschenlampe und in der Sonne prüfen, ob „frei“ stabil bleibt. LED-Strom so weit senken, wie es sicher geht.
9. **Durch das Polycarbonat:** Kamera-Test durch zwei Platten, dann Schritt 8 mit den Platten im Strahl wiederholen. **Kamera im Dunkeln** mit dem 940-nm-Strahler durch das Dach: Ein Stofftier in 20–80 cm Abstand muss gut erkennbar sein. Sonst einen dritten LED-Strang ([10](10-schaltung.md#kamera-und-ir-strahler)). Mit der Arducam B0423 dabei prüfen, dass der IR-Sperrfilter offen bleibt und beim Einschalten nicht klickt, und das Objektiv auf ca. 45 cm scharf stellen. Platine, Filterblock und Objektiv messen und in `cad/Kastenfalle` eintragen (`kam_*`).
10. **Module:** Zeit vom Einschalten bis zur ersten Lesung messen, sie bestimmt die Wechselzeit (Startwert 300 ms). Hörtest: Ohr an die Antenne, tickt es beim Wechseln?
11. **Antennen außen** (Dach und linke Seitenwand, je 50 cm hinter dem Stirnbrett): Transponder am Stab, waagerecht längs, durch den Kasten führen, 10, 15 und 20 cm hoch, mittig und 5 cm links und rechts. Außerdem in Fressposition (9–16 cm hoch, 15–22 cm vor dem Heckbrett). Jede Antenne einmal mit und einmal ohne die zweite. Ergebnis gegen `python3 vergleich.py --kasten` halten.
12. **Auslösen ohne Katze:** Magnet per ESP32 20-mal auslösen, dazu Neustarts und Akku ab- und anstecken: Der Magnet darf dabei nie zucken. Bedingung „A seit 2 s frei“ prüfen. **Schwanzschutz:** Schläuche 10, 20 und 25 mm dick unter die Tür legen und auslösen. Die Tür muss auf dem Anschlag stehen bleiben und darf keinen Schlauch berühren, der Riegel muss einrasten. Spalt unter der geschlossenen Tür messen, auch angehoben bis an den Riegel ([07](07-kastenfalle.md#schwanzschutz-nachrechnung)). Erst danach mit Tieren.
13. **Probebetrieb A:** einige Nächte fangen und protokollieren: Lesung schon beim Hereinlaufen? Zeit am Napf (B unterbrochen), Lesungen je Besuch, Fehlauslösungen der Schranken. Daraus die Zeiten für Betriebsart B festlegen.

## Messprotokoll

Reichweite d_max = größter Abstand mit mindestens 9 von 10 Lesungen, d_ein = erste Lesung bei langsamer Annäherung (Begriffe in [09](09-testbox.md)).

| Datum | Messreihe | Modul | Antenne / Position | Abstand Gitter | Versorgung (U am Modul) | Chip (Größe, Nr.) | Ausrichtung, Versatz | d_ein / d_max / Ergebnis | Bemerkung |
|---|---|---|---|---|---|---|---|---|---|
| | | | | | | | | | |
