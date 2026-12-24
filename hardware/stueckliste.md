# Stückliste Eigenbau-Falle (Kastenfalle)

Stand 05.11.2026, Eingangsspule und Gehäuseteile aktualisiert am 02.12.2026 (CAD Rev. 23), Napfspule am Futternapf am 04.12.2026 (CAD Rev. 28, Wickelrahmen Rev. 29, Spulennuten in Boden und Oberholmen Rev. 30, Wickelrahmen in zwei Lagen Rev. 32, Wickelkanal tiefer Rev. 33, Abdeckstreifen Rev. 34, Steckverbindungen Rev. 37, verschraubte Stöße am Wickelrahmen Rev. 38 am 16.12.2026, Schrauben M3 × 12 Rev. 39 am 16.12.2026, Birke-Multiplex 18 mm, Schrauben an allen vier Seiten des Wickelrahmens Rev. 42 am 18.12.2026, Epoxid über der Wicklung als Variante mit Rahmenstützen und Zuleitung LiYY 2 × 0,25 am 19.12.2026). Alle Teile für eine Falle, passend zum Schaltplan [`schaltplan.svg`](schaltplan.svg), zu [`docs/10`](../docs/10-schaltung.md) und zum CAD-Modell [`cad/Kastenfalle`](../cad/README.md#kastenfalle) (Rev. 12). Stromversorgung des Vortests mit Linearregler für den ESP32 am 24.12.2026. Bezeichnungen wie Q4 oder R5 stehen so im Schaltplan. Holz, Polycarbonat und die Druckteile der Mechanik stehen in der Zuschnittliste von [`docs/07`](../docs/07-kastenfalle.md#zuschnittliste-standardparameter).

Status: **vorhanden**, **bestellt**, **kaufen**, **drucken** (Bambu A1, PETG oder ASA), **optional**. Kleinteile wie Transistoren, Widerstände und LEDs lieber in 5er- oder 10er-Packungen kaufen, als Reserve.

## Module

| Menge | Teil | Beispiel | Status, Hinweis |
|---|---|---|---|
| 1 | ESP32-S3-Board (U3) | Soldered NULA DeepSleep ESP32-S3 | **kaufen**. Alternative: Espressif ESP32-S3-DevKitM-1 |
| 1 | Lesemodul 134,2 kHz FDX-B (U4) | WL-134 mit 97 × 97-mm-Antenne | **kaufen**, Empfehlung. Endgültig nach der Messung in der Testbox ([04](../docs/04-hardware-konzept.md)) |
| 1 | Testmodul | DONGKER 26 × 26 mm mit Antenne | **bestellt**, nur für Tischtest und Testbox |
| 1 | Reader mit Rahmenantenne (Eingangsspule) | Rahmenantenne innen frei 35,5 × 36 cm, 2 mm dick; Reader-Typ noch eintragen | **vorhanden** (02.12.2026), Reader liest damit. Sollte ins Stirnbrett der Kastenfalle (Rev. 23 bis 27). Seit Rev. 28 sitzt dort keine Spule mehr, die Antenne ist die selbst gewickelte Napfspule (unten). Die Rahmenantenne bleibt Vergleich und Teststand (Spulenhalterung); ihre Freifeld-Reichweite braucht `sim/napfspule.py` als Lesegrenze ([06](../docs/06-testplan.md), Schritt 23) |
| 2 | Lesemodule mit Antenne 100 × 100 mm | Typ, Spannung und Induktivität unbekannt | **vorhanden** (31.10.2026), ZC-134 (Bauart WL-134). Waren für Dach- und Seitenantenne der Kastenfalle gedacht, die entfallen seit 02.12.2026 ([08](../docs/08-erkennung-und-chippruefung.md#entscheidung-02122026-eingangsspule)); im Einsatz an der Napfstation |
| 1 | Raspberry Pi Zero 2 W (U6) | | **vorhanden** |
| 1 | LTE-Modem (U5) | Waveshare SIM7600G-H-4G-HAT mit LTE-Antenne | **vorhanden** ist die Version (B): nur USB, keine 12-polige Leiste ([15](../docs/15-steuerplatine.md)). Für die Steuerplatine bestellt (10.12.2026): SIM7600E LTE Cat-1 HAT, normales HAT mit 12-poliger Leiste. Power-LED ablöten |
| 1 | Kamera | Arducam B0423: 2 MP, IMX462 (Starlight), motorisierter IR-Sperrfilter, Objektiv M12 | **kaufen** (Entscheidung 12.11.2026). Die Kamerahaube ist ab Rev. 18 dafür ausgelegt, Platine 38 × 38 mm. IR-Sperrfilter dauerhaft offen ([10](../docs/10-schaltung.md#kamera-und-ir-strahler)). Maße messen und im CAD eintragen (`kam_*`) |
| 1 | Funkempfänger 433 MHz mit Lerncode (U7) | QIACHIP RX480E-4 | **kaufen** |
| 2 | Handsender 433 MHz | QIACHIP TX118SA-4 | **kaufen**, einer als Reserve |
| 1 | Step-down-Wandler 5 V / 3,2 A (U2) | Pololu D36V28F5 | **kaufen**. Kein LM2596- oder XL4015-Modul |

## Akku und Versorgung

| Menge | Teil | Beispiel | Status, Hinweis |
|---|---|---|---|
| 2 | Kamera-Akku NP-F, 7,2 V | NP-F750 oder NP-F970, am besten mit USB-C-Buchse und Ladeanzeige (z. B. SmallRig, Viltrox) | **kaufen**. Einer steckt, einer lädt |
| 1 | NP-F-Akkuplatte mit Kabelausgang | für Kamera-Rigs oder LED-Leuchten | **kaufen**. Maße im CAD eintragen (`platte_*`, Platzhalter 58 × 75 × 18). Ohne eingebauten Spannungswandler, die Akkuspannung muss direkt herauskommen |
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
| 3 | IR-LED 940 nm (D3, D4, D5) | Vishay TSAL6200 | Lichtschranke hinten, Türschranke, Eingang A |
| 3 | Fototransistor mit Tageslichtfilter (FT1, FT2, FT3) | Osram SFH 300 FA (5 mm) | Empfänger der Lichtschranken |
| 4 | IR-LED 940 nm, 5 mm, breit abstrahlend | Vishay TSAL6400 (±25°) | IR-Strahler der Kamera, glimmt nicht (Entscheidung 12.11.2026). 2 mehr für einen dritten Strang, falls das Licht nicht reicht |
| 1 | Satz SMD-Adapterplatinen | 5 × SOT-23/SOT-89, 1 × SO-8 auf 2,54-mm-Raster | für U1, Q1, Q3, Q4, Q5, Q6 |

## Widerstände

Metallschicht, 0,25 W, außer R6 und R7. Am einfachsten ein Sortiment (E12) und die beiden 27-Ω-Widerstände einzeln.

| Menge | Wert | Wo |
|---|---|---|
| 2 | 27 Ω, 0,5 W | IR-Strahler (R6, R7), je Strang ca. 85 mA |
| 3 | 68 Ω | IR-LEDs der Lichtschranken (R4, R4b, R4c) |
| 3 | 100 Ω | Gates von Q2, Q3, Q5 |
| 10 | 1 kΩ | Highside-Schalter (3), Lesemodul TX, Leuchtring, Modem RI und PWR, Pi TXD, RXD und GPIO 26 |
| 1 | 1,8 kΩ | Spannungsteiler Lesemodul TX (nur bei 5-V-Pegel) |
| 3 | 4,7 kΩ | Fototransistoren (R5, R5b, R5c) |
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
| 1 | Taster mit LED-Ring, wasserdicht (S1) | 16 mm, Schließer, LED für 3–6 V oder ohne Vorwiderstand | Taster „Scharf“, im Deckel des Elektronikfachs (Loch Ø 16) |
| 1 | Kippschalter, wasserdicht, mit Schutzkappe (S2) | 1 Pol, Ein/Aus, Gewinde M6 | AUTO/FUNK, beschriften, im Deckel (Loch Ø 6,5) |
| 1 | Reedkontakt mit Magnet | Tür- und Fensterkontakt im Kunststoffgehäuse | Türkontakt |
| 1 | Hubmagnet 6 V (L1) | Zughubmagnet mit Rückstellfeder, stromlos ausgefahren | Hub ≥ 7 mm, Kraft am Hubanfang ≥ ca. 3 N ([07](../docs/07-kastenfalle.md#auslösemechanik-riegel-am-hubmagneten)). Maße dann im CAD eintragen (`mag_*`, `riegel_hub`) |

## Pi und Kamera

| Menge | Teil | Hinweis |
|---|---|---|
| 1 | microSD 16–32 GB, High Endurance | für Dauerbetrieb |
| 1 | Kamerakabel für den Pi Zero, 22 Pole, ca. 15 cm | 22 auf 22 Pole, wenn die B0423 einen 22-poligen Stecker hat (laut Recherche), sonst 22 auf 15. Beim Auspacken prüfen, was beiliegt |
| 1 | Micro-USB-OTG-Kabel, Stecker auf Stecker, kurz | Pi ↔ HAT |

## Verdrahtung und Aufbau

| Menge | Teil | Hinweis |
|---|---|---|
| 1 | Lochrasterplatine 100 × 160 mm | Steuerplatine mit Board, Transistoren und Klemmen, auf ca. 70 × 90 mm zuschneiden (Platz im Elektronikfach) |
| 1 Satz | Stift- und Buchsenleisten 2,54 mm | Board und Adapterplatinen steckbar |
| ca. 10 | Schraubklemmen 5,08 mm, 2- und 3-polig | Akku, Hubmagnet, Sensoren, Lesemodul, 5-V-Schiene |
| 1 Satz | Dupont-Kabel | Leitungen zur 12-poligen Leiste des HATs |
| je 2 m | Litze 0,5 mm², rot und schwarz | Akku, 5-V-Schiene, Hubmagnet |
| ca. 6 m | Netzwerkkabel CAT 5e | verdrillte Paare für die drei Lichtschranken, Türkontakt und Lesemodul |
| 1 Satz | Schrumpfschlauch, Kabelbinder | |
| 1 | Steckbrett mit Steckkabeln | für den ersten Aufbau, ggf. **vorhanden** |

## Gehäuse und Druckteile

Gedruckt nach dem CAD-Modell [`cad/Kastenfalle`](../cad/README.md#kastenfalle) ab Rev. 12, Lage und Maße in [07, Elektronik auf dem Dach](../docs/07-kastenfalle.md#elektronik-auf-dem-dach-rev-12). Erst drucken, wenn die Kaufteile da und gemessen sind.

| Menge | Teil | Status, Hinweis |
|---|---|---|
| 1 | Elektronikgehäuse mit Akkufach und Elektronikfach, 90 × 250 × 136 mm | **drucken**, ASA oder PETG, hell |
| 1 | Deckel Elektronikfach mit Löchern für Taster und Kippschalter | **drucken** |
| 1 | Klappe Akkufach mit Scharnier und Regenschürze | **drucken** |
| 2 | Füße des Elektronikgehäuses, L-förmig (Rev. 23) | **drucken** |
| 1 | Kamerahaube mit Kamerafach und 2 IR-Fächern, 71 × 70 × 53 mm | **drucken**, schwarz, erst wenn die Kamera da ist und gemessen wurde |
| 8 Ecken und Kleinteile | Wickelrahmen der Napfspule, 2 Lagen mit je 4 Ecken (je ein L, vorn bis 218 × 140 × 17,4 mm, hinten bis 243 × 170 × 7,2 mm, Rev. 42), dazu 10 Steckstifte (+2 Reserve), 2 Abdeckstreifen für die Seitenschenkel (bis 228 × 5,4 × 1,7 mm), 2 Klötze für die Seitenschrauben (5,8 × 7,6 × 12 mm, 100 % Füllung, Rev. 42) und die Bohrlehre_Wickelrahmen (Rev. 38) | **drucken**, PETG oder ASA, ohne Stützen, alle in Drucklage in `cad/Kastenfalle/druck/Wickelrahmen_Druckteile.3mf` (vorher Passprobe, [06](../docs/06-testplan.md#kastenfalle-passprobe-wickelrahmen)). Form und Halter in einem: auf dem Wickelbrett die Ecken zusammenstecken (Schwalbenschwänze, Stifte, Rev. 37), oben und unten verschrauben (Rev. 38) und mit 2K-Epoxid verkleben, darin wickeln, mit Silikon vergießen, Abdeckstreifen eindrücken, an den Seiten Klotz und Schraube (Rev. 42), dann beim Zusammenbau vor Seitenwänden und Oberholmen in die Spulennuten von Boden und Oberholmen ([07](../docs/07-kastenfalle.md#verschraubte-stöße-oben-und-unten-rev-38)). Erst drucken, wenn Boden und Oberholme gefräst und nachgemessen sind. Seit Rev. 42 (Nut wie gefräst) alle acht Ecken und die zwei Klötze neu drucken, ältere Rahmen passen nicht mehr |
| 1 | Bohrlehre für die Schrauben ins Stirnbrett | **drucken**, PLA, ca. 10 min |
| 6 | Abdeckungen für Sender und Empfänger der Lichtschranken T, A und B, zugleich die Röhrchen | **drucken**, schwarzes PETG (CAD ab Rev. 15) |
| 1 | Scharnierstift Edelstahl Ø 3 × 81 mm | **kaufen**, Stab ablängen und entgraten |
| 2 | Neodym-Magnet 6 × 3 mm | **kaufen**, hält die Klappe zu |
| 6 | Gewindeeinsätze M3 (z. B. ruthex RX-M3 × 5,7) | **kaufen**. 4 Deckel, 2 Kamerahaube |
| 4 | Gewindeeinsätze M4 (z. B. ruthex RX-M4 × 8,1) | **kaufen**. Arme der Füße |
| 6 | Zylinderschrauben M3 × 8, Edelstahl | **kaufen** |
| 4 | Abstandsbolzen M3 × 18 (Kunststoff) | **kaufen**. Lesemodul im Elektronikfach, Lochbild am Modul messen |
| 4 | Zylinderschrauben M4 × 10, Edelstahl | **kaufen** |
| 4 + 4 | Schrauben M2 × 8 und Abstandshülsen 3 mm (Kunststoff) | **kaufen**. Kamera an die Halteplatte der Kamerahaube, Lochbild an der Kamera messen |
| 2 / 2 | Spax 4 × 40 (Edelstahl A2, seit Rev. 42, vorher 4 × 45) / 4 × 16 | **kaufen**. Füße durch die vorderen Dachleisten in die Oberholme (statt zwei Leistenschrauben, Rev. 26), Gehäuse ins Stirnbrett. Die übrigen Spax stehen in [07](../docs/07-kastenfalle.md#verschraubung), nah an der Napfspule in Edelstahl A2 |
| 4 | Kabelverschraubungen M12 (Kabel 3–6,5 mm) | **kaufen**. Hubmagnet, Kabel links, Kabel rechts, Zuleitung der Napfspule (Rev. 28, rechte Stirnseite) |
| 1 | Druckausgleichselement M12 | **kaufen**, gegen Kondenswasser |
| 1 | Moosgummi-Dichtband 3 × 10 mm, selbstklebend | **kaufen**. Deckel, Klappe, Unterkante der Kamerahaube, Strebenenden der Lichtschranken-Abdeckungen |
| 1 Kartusche | Silikon, neutral vernetzend, **schwarz** | **vorhanden** (20.12.2026, statt Heißkleber). Räume hinter den Fassungen und Kabelnuten der Lichtschranken-Abdeckungen lichtdicht schließen, vor dem Einbau aushärten lassen (ca. 3 Tage, [07](../docs/07-kastenfalle.md#abdeckungen-der-lichtschranken-rev-15)) |
| 1 Kartusche | Silikon, neutralvernetzend (essigsauer greift Kupfer an) | **kaufen** (Rev. 30): vergießt die Wicklung im Wickelrahmen, setzt den Rahmen in den Spulennuten fest, schließt die Fugen an den Füllstücken und die offenen Enden der Bodennut. Nicht in die Nuten der Seitenwände und nicht unter das Dach |
| 4 Stück | Moosgummi (Zellkautschuk), 2 mm, selbstklebend, je 5 × 15 mm | **kaufen** (Rev. 25), ein kleiner Rest genügt. Dämpfer auf dem Anschlag jeder Führung, Ersatz bereithalten ([07](../docs/07-kastenfalle.md#dämpfer-und-haltbarkeit-der-tür-rev-25)) |
| ca. 14 m | Weiches Dichtband, Zellkautschuk oder Moosgummi, selbstklebend, ca. 1,5 × 6 mm | **kaufen** (Rev. 24, Rev. 26). Je Seite auf die Ränder der Seitenwände (ca. 9 m) und für das Dach (ca. 4,5 m: oben auf die Oberholme, unter die Lippe der Dachleisten, vorn und hinten an den Dachrand), füllt das Spiel in der Nut, damit Wände und Dach nachgeben, aber keine Kralle klemmt ([07](../docs/07-kastenfalle.md#seitenwände-mit-spiel-rev-24), [Dach](../docs/07-kastenfalle.md#dach-in-der-nut-rev-26)) |
| 2 × 65 cm (eine 2-m-Stange) | Kabelkanal selbstklebend, PVC mit Deckel, 15 × 15 mm | **bestellt** (16.12.2026), außen an den Oberholmen von 20 bis 670 mm hinter dem Stirnbrett. Kein Aluminium, er läuft an der Napfspule vorbei. Breite höchstens ca. 17 mm (Oberholm 19 mm hoch, darüber die abnehmbare Dachleiste). Unten Kerben für die Kabel bei 25, 175 und 625 mm (Lichtschranken T, A, B), rechts bei 575 mm (Spulenenden) |
| 4 | Kammleisten für eine Zylinderspule | **drucken**, nur wenn die Spule gewählt wird |
| nach Bedarf | Halter für den Reedkontakt | **drucken**, Lage noch offen |
| 1 | Aufkleber mit den vier Bedienschritten und der Nummer der Falle | drucken oder laminieren, auf den Deckel |

### Stromversorgung im Vortest: Linearregler für den ESP32 (24.12.2026)

Der ESP32 ging am Akku immer wieder aus, vermutlich schaltet der USB-Ausgang der Akkuplatte bei zu kleinem Strom ab ([15](../docs/15-steuerplatine.md#vortest-auf-dem-steckbrett-seit-10122026), „Ein Akku für alles“). Er bekommt seine 5 V deshalb aus dem 8-V-Ausgang über einen Linearregler, Schaltplan [`schaltplan_vortest.svg`](schaltplan_vortest.svg). **Kein Schaltregler (Step-down, Buck):** Damit war die Reichweite des Chiplesers viel kleiner. Das Modem bleibt an USB-A. **Vor dem Kaufen prüfen:** Ist der ESP32 ausgegangen, müssen am 8-V-Ausgang noch gut 8 V anliegen ([06](../docs/06-testplan.md), Schritt 39).

| Menge | Teil | Status, Hinweis |
|---|---|---|
| 1 (+1 Reserve) | Linearregler LM2940T-5.0 (bis −40 °C) oder LM2940CT-5.0 (ab 0 °C), TO-220 | **kaufen**. 1 A, 0,11 V Spannungsabfall bei 100 mA (Datenblatt). Zum Ausprobieren geht ein L7805, er braucht aber ca. 7 V am Eingang |
| 1 | Aufsteckkühlkörper für TO-220, höchstens ca. 20 K/W | **kaufen**. Fahne = GND, darf also GND berühren, sonst nichts |
| 1 | Folienkondensator 0,47 µF, ab 16 V | **kaufen**, von IN nach GND direkt am Regler |
| 1 | Elko 100 µF, ab 16 V, ESR 0,1–1 Ω | **kaufen**, von OUT nach GND direkt am Regler. Pflicht, sonst kann der Regler schwingen (mindestens 22 µF). Kein Keramikkondensator |
| 1 (+1 Reserve) | Schottky-Diode 1N5822, bedrahtet (1N5819 oder SB540 gehen auch) | **kaufen**. Zwischen Regler und Pin 5V0, Ring zum ESP32. Ohne sie speist der Mac über das USB-Kabel rückwärts in Regler und Leser |
| 1 (+2 Reserve) | Sicherung 1 A mit fliegendem Halter (Feinsicherung 5 × 20 mm, träge) | **kaufen**, in die Leitung 8 V + zum Regler. Der Chipleser behält seine eigene Sicherung 0,5 A |
| 2 | Verbindungsklemme, 3-polig (z. B. Wago 221-413) | **kaufen**, teilt 8 V + und GND des einen DC-Steckers (5,5 × 2,1 mm) auf Leser und Regler auf |
| je ca. 0,5 m | Litze 0,25–0,5 mm², rot und schwarz | vom Stecker zum Regler und weiter zum Steckbrett |
| optional, 5 | Widerstand 220 Ω, 0,25 W | nur als Übergang, bis der Regler da ist: alle fünf parallel von 5V0 nach GND, ca. 100 mA zusätzlich, damit der USB-Ausgang vielleicht anbleibt. Werden warm. Vor dem Umbau entfernen |

### Testbox für den Vortest (Rev. 40)

Bis die Steuerplatine da ist, steht an der Stelle des Elektronikgehäuses die Testbox ([07](../docs/07-kastenfalle.md#testbox-für-den-vortest-rev-40)). Vorhanden: Akkuplatte NP-F mit NP-F750, Waveshare ESP32-S3-DEV-KIT-N8R8, A7670E Cat-1/GNSS HAT, OV7670, ZC-134, Steckbrett. Die Gewindeeinsätze und Schrauben oben (Deckel, Kamerahaube, Füße) gelten mit den Mengen hier.

| Menge | Teil | Status, Hinweis |
|---|---|---|
| 1 / 1 / 1 / 2 | Testbox 200 × 250 × 109 mm, Deckel, Klappe, Füße 160 mm lang | **drucken**, PETG oder ASA, ohne Stützen, alle in `cad/Kastenfalle/druck/Testbox_Druckteile.3mf`. Erst messen ([06](../docs/06-testplan.md), Schritt 33). Die Füße passen nicht unter das spätere Gehäuse (50 mm lang) |
| 1 | Kamerahaube für die OV7670 (Rev. 40) | **drucken**, schwarz, gleiche Haube wie später am Gehäuse |
| 9 / 7 | Gewindeeinsätze M3 / Zylinderschrauben M3 × 8 | **kaufen**. 7 im Deckel der Testbox, 2 in der Kamerahaube (deren Schrauben M3 × 8 von innen durch den Boden) |
| 4 / 4 | Gewindeeinsätze M4 / Zylinderschrauben M4 × 10 | **kaufen**, Arme der Füße |
| 1 + 1 | Schraube M6 × 10 (oder × 12, wenn das Gewinde der Akkuplatte mindestens 7 mm tief ist) mit Scheibe | **kaufen**, Akkuplatte durch die Trennwand |
| 4 | Schrauben M2,5 × 6, selbstschneidend in Kunststoff, oder M2,5 mit Mutter | **kaufen**, HAT auf die Säulen (Löcher Ø 2,2) |
| 3 + 1 | Kabelverschraubungen M12 / Druckausgleichselement M12 | **kaufen**. Napfspule und rechte Lichtschranken (rechte Stirnseite), linke Lichtschranken (Boden), Druckausgleich (Boden) |
| 2 / 2 | Spax 4 × 40 (A2, seit Rev. 42) / 4 × 16 | **kaufen**, wie beim Gehäuse |
| 1 / 1 | Neodym-Magnet 6 × 3 mm / Scharnierstift Edelstahl Ø 3 × 81 mm | **kaufen**, Klappe (wie beim Gehäuse, Stab ablängen und entgraten) |
| 1 | Stecker für den 8-V-Ausgang (5,5 × 2,1 mm) mit Litze, für Leser (Sicherung 0,5 A) und Linearregler (Sicherung 1 A) | **kaufen** bzw. vorhanden. Möglichst kurz, gewinkelt, wo der Platz knapp ist (unten nur 12 mm). Für den Regler mit Kühlkörper ist im Modell der Testbox noch kein Platz vorgesehen |
| 1 | Kabel USB-A auf USB-C (HAT, mindestens 2 A) | **kaufen** bzw. vorhanden. Das USB-C-Kabel zum ESP32 entfällt mit dem Linearregler (oben) |
| 1 / 1 | BAT85 und 10 kΩ | TXD des ZC-134 (5 V) an den GPIO des ESP32, wie an der Napfstation (Variante A) |

## Falle und Antennen

Die Falle selbst ist die Kastenfalle aus [`docs/07`](../docs/07-kastenfalle.md): Birke-Multiplex 18 mm (seit Rev. 42, Zeichnung [`Zuschnitt_Holz.pdf`](../cad/Kastenfalle/zuschnitt/Zuschnitt_Holz.pdf)), Polycarbonat (5 Platten, 0,73 m², ab Rev. 23 Dach 763 × 336, Zeichnungen in [`cad/Kastenfalle/zuschnitt`](../cad/Kastenfalle/zuschnitt/Zuschnitt_Polycarbonat.pdf)), gedruckte Führungen, Magnethalter, Riegelstift, Steckbolzen und Spax. Die Liste dort gilt.

| Menge | Teil | Hinweis |
|---|---|---|
| 1 | Napf aus Kunststoff oder Keramik | kein Edelstahl |
| ca. 35 m | Kupferlackdraht Ø 0,4 mm (Rolle 50 m) | **kaufen**, Napfspule (Rev. 28–42): 23 Windungen im Wickelrahmen für ca. 570 µH, ca. 30 m mit Enden (seit Rev. 41 breiter, seit Rev. 42 Drahtmitte 375 × 254,5, bis Rev. 40 ca. 29 m); für den 30-cm-Testrahmen ca. 22 Windungen, ca. 31 m (dann zwei Rollen). Mit dem LCR-Meter abgleichen. Bis Rev. 27 war die Antenne die vorhandene Rahmenantenne im Stirnbrett |
| 1 m (+1 m Reserve) | Steuerleitung LiYY 2 × 0,25 mm², rund, Adern verseilt, Außen-Ø ca. 4 mm (laut Händler prüfen, die Verschraubung M12 dichtet 3–6,5 mm) | **kaufen** (seit 19.12.2026, vorher verdrillte Silikonlitze 0,25–0,5 mm²: zwei lose Adern sind nicht rund und dichten in der Verschraubung schlecht), Zuleitung der Napfspule vom Kabelkanal bis zum Leser (ca. 0,9 m). Im Kabelkanal ca. 4 cm abmanteln, je Ader an ein Ende des Lackdrahts löten, Schrumpfschlauch Ø 1,6 über jede Lötstelle und Ø 6 über beide samt Mantelende. Liegt im Kanal und im Gehäuse, nicht in der Sonne. Länge vor dem Abgleich festlegen, danach nicht mehr kürzen |
| 1 | Wickelbrett, Plattenrest 368 × 231 × 18 mm (seit Rev. 42; Rev. 41 363 × 231, bis Rev. 40 340 × 231; seit Rev. 37 ein Rechteck) | Rest vom Zuschnitt, je Seite 0,5 mm kleiner als die Öffnung des Wickelrahmens. Hält ihn beim Verkleben, Wickeln und Aushärten rechtwinklig ([07](../docs/07-kastenfalle.md#wickelrahmen-und-spulennuten-rev-30)) |
| 1 | 2K-Epoxidkleber mit langer Verarbeitungszeit (30 min oder mehr) | **kaufen**, Ecken des Wickelrahmens verkleben (8 Teile und 10 Stifte brauchen Zeit, 5-Minuten-Epoxid reicht dafür nicht) |
| optional | Schnelles 2K-Epoxid (beim Entwickler: Topfzeit 8 min, handfest 15 min, Herstellerangabe), Paketband, Einwegspritze ohne Nadel, Zahnstocher | **vorhanden** (Epoxid), nur für die Variante „Wicklung mit Epoxid überziehen“ (19.12.2026, [07](../docs/07-kastenfalle.md#wicklung-mit-epoxid-überziehen-variante-19122026)): vier Durchgänge zu je ca. 2 ml, Rahmen hochkant. Für die Ecken des Rahmens nicht geeignet (zu schnell) |
| optional, 2 | Rahmenstützen, PETG, 40 × 120 × 22 mm ([`druck/Rahmenstuetzen.3mf`](../cad/Kastenfalle/druck/Rahmenstuetzen.3mf), `rahmenstuetzen_3mf.py`) | **drucken**, nur für diese Variante: halten Rahmen und Wickelbrett hochkant, Freistich unter dem Kanal; passen auch für den 30-cm-Testrahmen |
| 4 (+2 Reserve) / 4 (+2 Reserve) | Senkschraube M3 × 12, DIN 963 (ISO 2009) oder DIN 965 (ISO 7046, Kreuzschlitz), Polyamid / Mutter M3, DIN 934, Polyamid | **vorhanden** (Schrauben M3 × 12 beim Entwickler, Rev. 39; Rev. 38 war für M3 × 16 ausgelegt; Menge prüfen, seit Rev. 42 vier statt zwei), verschrauben die Stöße des Wickelrahmens oben und unten und seit Rev. 42 auch an beiden Seiten (durch die Rippen und einen gedruckten Klotz), Kopf 4,2 mm tief in einer Bohrung Ø 6. Kein Metall an der Spule ([07](../docs/07-kastenfalle.md#senkschrauben-m3--12-rev-39)) |
| optional | Kegelsenker 90°, Bohrer 3,5 mm | nur für vordere Ecken aus Rev. 37: Loch mit der Bohrlehre bohren, Senkung von Hand auf Ø 6 mm |
| optional | Drehteller (ca. 30 cm) | erleichtert das Wickeln |
| 14 | Spax 4 × 25 und 4 × 50 | vordere Führungsschienen und vordere Bodenschrauben. Bis Rev. 27 in Edelstahl A2 (nah an der Eingangsspule), seit Rev. 28 nicht mehr nötig |
| 10 | Spax 4 × 30 Senkkopf, Edelstahl A2 (seit Rev. 42, bis Rev. 41 4 × 35) | Dachleisten in die Oberholme, 8,5 mm von der Außenkante (Rev. 26, statt 10 × 4 × 20 mit Karosseriescheiben durchs Dach). A2 auch wegen der Napfspule: die nächste Schraube liegt 13 mm von der Wicklung |
| 4 | Dachleisten Birke-Multiplex 18 mm (seit Rev. 42), 352,5 × 47 mm mit Falz 16,5 × 6 | aus dem Holzzuschnitt ([Zeichnung](../cad/Kastenfalle/zuschnitt/Zuschnitt_Holz.pdf)), halten das Dach in der Nut |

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
| Raspberry Pi Camera Module 3 NoIR Wide | statt der B0423: Autofokus, 120° diagonal, kleinere Platine, im Infrarot weniger empfindlich. Kameramaße im CAD zurückstellen |
| Arducam 8MP IMX219 IR-Cut (B0154) | statt der B0423, wenn der Verein bei Tag echte Fellfarben will |
| M12-Objektiv mit kürzerer Brennweite | wenn die B0423 quer zu wenig von der Falle zeigt |
