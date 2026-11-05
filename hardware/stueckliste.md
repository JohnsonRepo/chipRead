# Stückliste Eigenbau-Falle

Stand 05.11.2026. Alle Teile für eine Falle, passend zum Schaltplan [`schaltplan.svg`](schaltplan.svg) und zu [`docs/10`](../docs/10-schaltung.md). Bezeichnungen wie Q4 oder R5 stehen so im Schaltplan.

Status: **vorhanden**, **bestellt**, **kaufen**, **drucken** (Bambu A1, PETG oder ASA), **optional**. Kleinteile wie Transistoren, Widerstände und LEDs lieber in 5er- oder 10er-Packungen kaufen, als Reserve.

## Module

| Menge | Teil | Beispiel | Status, Hinweis |
|---|---|---|---|
| 1 | ESP32-S3-Board (U3) | Soldered NULA DeepSleep ESP32-S3 | **kaufen**. Alternative: Espressif ESP32-S3-DevKitM-1 |
| 1 | Lesemodul 134,2 kHz FDX-B (U4) | WL-134 mit 97 × 97-mm-Antenne | **kaufen**, Empfehlung. Endgültig nach der Messung in der Testbox ([04](../docs/04-hardware-konzept.md)) |
| 1 | Testmodul | DONGKER 26 × 26 mm mit Antenne | **bestellt**, nur für Tischtest und Testbox |
| 1 | Raspberry Pi Zero 2 W (U6) | | **vorhanden** |
| 1 | LTE-Modem (U5) | Waveshare SIM7600G-H-4G-HAT mit LTE-Antenne | **vorhanden**. Power-LED ablöten |
| 1 | Kamera | Raspberry Pi Camera Module 3 NoIR Wide | **kaufen**. Alternative mit Tagfarben: Arducam 8MP IMX219 IR-Cut (B0154) |
| 1 | Funkempfänger 433 MHz mit Lerncode (U7) | QIACHIP RX480E-4 | **kaufen** |
| 2 | Handsender 433 MHz | QIACHIP TX118SA-4 | **kaufen**, einer als Reserve |
| 1 | Step-down-Wandler 5 V / 3,2 A (U2) | Pololu D36V28F5 | **kaufen**. Kein LM2596- oder XL4015-Modul |

## Akku und Versorgung

| Menge | Teil | Beispiel | Status, Hinweis |
|---|---|---|---|
| 2 | Kamera-Akku NP-F, 7,2 V | NP-F750 oder NP-F970, am besten mit USB-C-Buchse und Ladeanzeige (z. B. SmallRig, Viltrox) | **kaufen**. Einer steckt, einer lädt |
| 1 | NP-F-Akkuplatte mit Kabelausgang | für Kamera-Rigs oder LED-Leuchten | **kaufen**. Ohne eingebauten Spannungswandler, die Akkuspannung muss direkt herauskommen |
| 1 | USB-C-Ladegerät | Handy-Ladegerät | meist **vorhanden**. Sonst ein NP-F-Ladegerät |
| 1 | Sicherung 5 A (F1) mit Halter | Kfz-Flachsicherung Mini, fliegender Halter | **kaufen**, dazu 2 Ersatzsicherungen |

## Halbleiter

| Menge | Teil | Typ | Wofür |
|---|---|---|---|
| 1 | Spannungsregler 4,0 V (U1) | MCP1703A-4002 (SOT-89 oder SOT-23) | Versorgung des Boards über VBAT |
| 1 | P-MOSFET (Q4) | AO4407A (SO-8) | 5-V-Schiene |
| 2 | P-MOSFET (Q1, Q6) | AO3401A (SOT-23) | Lesemodul, Pi |
| 3 | N-MOSFET (Q1a, Q4a, Q6a) | 2N7000 (TO-92) | Ansteuerung der Highside-Schalter |
| 1 | N-MOSFET (Q2) | IRLB8721 (TO-220) | Hubmagnet |
| 2 | N-MOSFET (Q3, Q5) | AO3400A (SOT-23) | IR-LEDs der Lichtschranken, IR-Strahler der Kamera |
| 1 | Schottky-Diode (D1) | SB540 oder 1N5822 | Freilauf am Hubmagneten |
| 2 | IR-LED 940 nm (D3, D4) | Vishay TSAL6200 | Lichtschranke hinten, Türschranke |
| 2 | Fototransistor mit Tageslichtfilter (FT1, FT2) | Osram SFH 300 FA (5 mm) | Empfänger der Lichtschranken |
| 4 | IR-LED 850 nm, Abstrahlwinkel ±20° oder mehr | | IR-Strahler der Kamera |
| 1 | Satz SMD-Adapterplatinen | 5 × SOT-23/SOT-89, 1 × SO-8 auf 2,54-mm-Raster | für U1, Q1, Q3, Q4, Q5, Q6 |

## Widerstände

Metallschicht, 0,25 W, außer R6 und R7. Am einfachsten ein Sortiment (E12) und die beiden 18-Ω-Widerstände einzeln.

| Menge | Wert | Wo |
|---|---|---|
| 2 | 18 Ω, 0,5 W | IR-Strahler (R6, R7) |
| 2 | 68 Ω | IR-LEDs der Lichtschranken (R4, R4b) |
| 3 | 100 Ω | Gates von Q2, Q3, Q5 |
| 10 | 1 kΩ | Highside-Schalter (3), Lesemodul TX, Leuchtring, Modem RI und PWR, Pi TXD, RXD und GPIO 26 |
| 1 | 1,8 kΩ | Spannungsteiler Lesemodul TX (nur bei 5-V-Pegel) |
| 2 | 4,7 kΩ | Fototransistoren (R5, R5b) |
| 15 | 100 kΩ | Highside-Schalter (6), Pulldowns an Gates und Eingängen (8), DTR am Modem |
| 1 | 330 kΩ | Akkuspannung |
| 2 | 1 MΩ | Akkuspannung, Türkontakt |

## Kondensatoren

| Menge | Wert | Wo |
|---|---|---|
| 1 | 1000 µF / 16 V, Elko | am Hubmagneten (C2) |
| 1 | 1000 µF / 16 V, Elko low ESR | direkt am HAT (C5) |
| 1 | 470 µF / 16 V, Elko | Akkuspannung (C1) |
| 1 | 100 µF / 16 V, Elko | Lesemodul |
| 2 | 1 µF, Keramik X7R, ≥ 16 V | Ein- und Ausgang von U1 |
| 1 | 100 nF, Keramik | Akkuspannung, dazu einige als Reserve |

## Bedienung, Sensoren, Aktor

| Menge | Teil | Beispiel | Hinweis |
|---|---|---|---|
| 1 | Taster mit LED-Ring, wasserdicht (S1) | 16 mm, Schließer, LED für 3–6 V oder ohne Vorwiderstand | Taster „Scharf“ |
| 1 | Kippschalter, wasserdicht, mit Schutzkappe (S2) | 1 Pol, Ein/Aus | AUTO/FUNK, beschriften |
| 1 | Reedkontakt mit Magnet | Tür- und Fensterkontakt im Kunststoffgehäuse | Türkontakt |
| 1 | Hubmagnet 6 V (L1) | Zughubmagnet | Bauform und Hub hängen von der Türmechanik ab, erst nach deren Konstruktion kaufen |

## Pi und Kamera

| Menge | Teil | Hinweis |
|---|---|---|
| 1 | microSD 16–32 GB, High Endurance | für Dauerbetrieb |
| 1 | Pi-Zero-Kamerakabel 22 auf 15 Pole | Länge nach Einbaulage. Beim Camera Module 3 extra kaufen, bei Arducam B0154 liegt es bei |
| 1 | Micro-USB-OTG-Kabel, Stecker auf Stecker, kurz | Pi ↔ HAT |

## Verdrahtung und Aufbau

| Menge | Teil | Hinweis |
|---|---|---|
| 1–2 | Lochrasterplatine 100 × 160 mm | Steuerplatine mit Board, Transistoren und Klemmen |
| 1 Satz | Stift- und Buchsenleisten 2,54 mm | Board und Adapterplatinen steckbar |
| ca. 10 | Schraubklemmen 5,08 mm, 2- und 3-polig | Akku, Hubmagnet, Sensoren, Lesemodul, 5-V-Schiene |
| 1 Satz | Dupont-Kabel | Leitungen zur 12-poligen Leiste des HATs |
| je 2 m | Litze 0,5 mm², rot und schwarz | Akku, 5-V-Schiene, Hubmagnet |
| ca. 5 m | Netzwerkkabel CAT 5e | verdrillte Paare für Lichtschranken, Türkontakt und Lesemodul |
| 1 Satz | Schrumpfschlauch, Kabelbinder | |
| 1 | Steckbrett mit Steckkabeln | für den ersten Aufbau, ggf. **vorhanden** |

## Gehäuse und Druckteile

| Menge | Teil | Status, Hinweis |
|---|---|---|
| 1 | Elektronikgehäuse IP65, Kunststoff, ca. 200 × 150 × 75 mm innen | **kaufen**. Hell, für Steuerplatine, Wandler, Pi und HAT |
| ca. 6 | Kabelverschraubungen M12 und M16 | **kaufen** |
| 1 | Druckausgleichselement M12 | **kaufen**, gegen Kondenswasser |
| 1 | kleines Kunststoffgehäuse ca. 60 × 60 × 30 mm | **kaufen**, für das Lesemodul am Spulenende |
| 1 | Akkufach mit Klappe und Halter für die Akkuplatte | **drucken** |
| 4 | Abdeckungen für Sender und Empfänger der Lichtschranken, mit Röhrchen | **drucken** |
| 1 | Kamerahalter mit Trennwand zu den IR-LEDs | **drucken** |
| 4 | Kammleisten für die Zylinderspule | **drucken** |
| nach Bedarf | Kabelkanäle, Halter für Reedkontakt und Taster | **drucken** |
| 1 | Aufkleber mit den vier Bedienschritten und der Nummer der Falle | drucken oder laminieren |

## Falle und Spule (vorläufig)

Maße und Mechanik der Falle sind noch offen ([CLAUDE.md](../CLAUDE.md), Entscheidung 4). Die Mengen gelten für innen 82 × 37 × 37 cm.

| Menge | Teil | Hinweis |
|---|---|---|
| ca. 1,2 m² | Polycarbonat 3–4 mm, UV-beständig | Seiten, Dach, Rückwand, Tür. Kein Acrylglas |
| ca. 10 m | Holzleisten ca. 20 × 30 mm | Rahmen |
| 1 | Bodenplatte Multiplex oder Siebdruck 12 mm, ca. 85 × 40 cm | mit Nuten oder Kufen für den Spulendraht |
| 100 m | Kupferlackdraht 0,5–0,6 mm (oder isolierte Litze 0,25 mm²) | Zylinderspule, ca. 75 m nötig |
| 1 | Napf aus Kunststoff oder Keramik | kein Edelstahl |
| nach Bedarf | Edelstahlschrauben klein, Holzleim | keine Alu-Leisten, Metall mindestens 20 cm von der Spule |
| nach Bedarf | Türführung und Riegel | Holz oder Druckteile, Konstruktion folgt |

## Testen und Messen

| Menge | Teil | Hinweis |
|---|---|---|
| je ≥ 3 | Test-Transponder FDX-B 2 × 12 mm und 1,4 × 8 mm | **kaufen**, z. B. 10 Stück für ca. 32 € ([06](../docs/06-testplan.md)) |
| 1 | LCR-Meter | zum Abgleich der Spule auf ca. 580 µH, falls nicht vorhanden |
| 1 | USB-UART-Adapter mit 5-V-Einstellung | Tischtest des Lesemoduls ([09](../docs/09-testbox.md)) |
| 1 Satz | Material für die Testbox | Liste in [09](../docs/09-testbox.md), Abschnitt „Materialliste“ |

## Dienste

| Teil | Hinweis |
|---|---|
| SIM-Karte mit Daten, SMS-Flat und Telefonie | keine reine Daten-SIM, ca. 100–200 MB im Monat, SIM-PIN abschalten |
| E-Mail-Postfach für die Falle | Versand der Fotos per SMTP |

## Optional und Alternativen

| Teil | Wann |
|---|---|
| MCP1703A-5002 und 2 × 1 µF | nur wenn das Lesemodul 5 V braucht (z. B. DONGKER), hinter Q1 |
| MCP1703A-3302 und 220 µF / 6,3 V | nur mit dem ESP32-S3-DevKitM-1, das 3,3 V direkt am 3V3-Pin bekommt |
| Schottky-Diode VBUS | nur wenn das HAT über das USB-Kabel in den Pi zurückspeist (Prüfung in [10](../docs/10-schaltung.md)) |
| Arducam 8MP IMX219 IR-Cut (B0154) | statt Camera Module 3 NoIR Wide, wenn der Verein bei Tag echte Fellfarben will |
