# 06 – Testplan und Messprotokoll

Die Simulation vergleicht nur Varianten. Ob das Konzept trägt, zeigen erst Messungen. **Vor dem Drucken von Gehäusen testen.**

## Material

- Lesemodul 134,2 kHz FDX-B (WL-134 und/oder RFIDRW-E-TTL). **Zum Testen bestellt (30.10.2026):** DONGKER-Modul, Platine 26 × 26 mm, Antenne 74 × 54 × 1,5 mm, 5 V (Händlerangaben, Datenblatt fehlt noch), siehe [04](04-hardware-konzept.md) und [09](09-testbox.md)
- **Vorhanden (31.10.2026):** 2 Lesemodule 134,2 kHz (ZOCORFID ZC-134, Bauart WL-134) mit je einer Antenne 97 × 97 mm (anfangs als 100 × 100 mm notiert), Versorgung über einen 9-V-Eingang. Erster Test am 07.11.2026 siehe [Fehlersuche](#fehlersuche-reichweite-viel-zu-gering)
- **Testbox** (Messschiene) für reproduzierbare Abstände, Bauplan und Messreihen in [09](09-testbox.md)
- **Prüfstand** für Schritt 1 und 2: [`cad/ChipLeser_Pruefstand`](../cad/README.md) (Antennenhalter, Messschiene mit Skala, Transponder-Schlitten), das gedruckte Gegenstück zur Testbox
- **Zwei Testplatten** für Schritt 19–22 (geplant 13.11.2026, **nicht mehr aktuell** seit 29.11.2026): Spanplatte 450 × 250 × 19 mm mit eingefräster Antenne, eine mit der gekauften Antenne 100 × 100 mm, eine mit einer Ringspule Ø 160 mm, dazu Chipwinkel für den Transponder. Bau und Messablauf in [13](13-fraestest.md), CAD in [`cad/ChipLeser_Fraestest`](../cad/README.md#chipleser_fraestest)
- ESP32 ideaspark mit Display (58,4 × 31,4 mm) zum Anzeigen der Nummer, Firmware: [`firmware/tischtest`](../firmware/tischtest/README.md). Am Prüfstand: OLED-Variante (SSD1306, I2C an GPIO 21/22, 0x3C), USB-Seriell CH340
- **Test-Transponder FDX-B**, möglichst beide Größen: 2 × 12 mm und **1,4 × 8 mm** (z. B. 10 Stück für ca. 32 €). Aufbewahrung in gedruckten Dosen mit eingedrücktem Deckel: [`cad/Chipdosen`](../cad/README.md#chipdosen)
- **Messstativ** für die geschlossenen Dosen (24.12.2026): hält die Dose, senkrecht verschiebbar, Skala 14 bis 200 mm, Chip in 30°-Schritten drehbar, ohne Metall: [`cad/Messstativ`](../cad/README.md#messstativ), Passprobe und Ablauf [unten](#messstativ-passprobe-und-höhe-messen)
- ESP32 oder USB-UART-Adapter zum Mitlesen
- LCR-Meter, Kupferlackdraht ca. 0,3 mm
- Holzstab oder Kunststoffstab als Transponderhalter (kein Metall)
- Akku 2S Li-Ion oder Labornetzteil (linear, kein Schaltnetzteil)

## Schritte

1. **Tischtest:** Modul mit Originalantenne betreiben, Nummer per UART lesen. Format prüfen: Stimmt die Ausgabe mit der auf dem Transponder gedruckten 15-stelligen Nummer überein? Ablauf in [09](09-testbox.md), Abschnitt „Inbetriebnahme“.
2. **Freifeld-Reichweite:** Transponder auf der Antennenachse, längs und quer zur Achse ausgerichtet, je Chipgröße. In der Testbox, Messreihen M1–M7 in [09](09-testbox.md). Das ist die Kalibrierung des Modells: `cd sim && python3 kalibrierung.py --reichweite <cm>`. Händlerangaben zum Vergleich: WL-134 18 cm (97 × 97 mm), DONGKER-ähnliches Modul ca. 4 cm (74 × 54 mm), jeweils 2 × 12 mm. Kalibrieren nur mit einem 2 × 12-mm-Chip, Mini-Chips (1,4 × 8 mm) reichen deutlich weniger weit.
3. **Antenne in der Falle,** provisorisch an der geplanten Stelle, Abstand zum Gitter notieren. Abstimmung mit den Resonanzkondensatoren wiederholen.
4. **Durchgangstest:** Transponder am Stab **waagerecht in Laufrichtung** in Nackenhöhe durch die Falle führen (17–24 cm hoch), außerdem in Fressposition (9–16 cm hoch, 15–22 cm vor der Rückwand).
5. **Ring:** wickeln, auf die Induktivität der Originalantenne des Moduls abgleichen (WL-134: ca. 580 µH, sonst `python3 kalibrierung.py --induktivitaet <µH>`), einbauen, Schritt 4 wiederholen, zusätzlich mit dem Chip 0/5/10/15 cm vor der Ringebene. Den Chip dabei auch **quer und senkrecht** halten (gewanderter Chip). Bleibt dort eine Lücke, eine zweite Antenne links neben dem Napf erproben ([05](05-antenne.md#zweite-antenne-links-neben-dem-napf)) und die Reichweite des Rings mit und ohne angeschlossene zweite Antenne messen.
6. **Stromaufnahme** messen: Lesen, Deep Sleep, Laufzeit mit dem Akku hochrechnen. Für die Eigenbau-Falle zusätzlich die ganze Schaltung, Tabelle „Strom der Schaltung“ unten und [10](10-schaltung.md).
7. **Temperatur:** Lesetest kalt (z. B. Kühlschrank), falls ein Modul mit 0 °C Untergrenze oder ohne Temperaturangabe (DONGKER) eingesetzt wird, siehe M7 in [09](09-testbox.md).

### Kastenfalle: Erkennung und Lesen vor dem Auslösen ([08](08-erkennung-und-chippruefung.md))

8. **Lichtschranken auf dem Tisch:** 25 cm Strecke, unterbrechen mit der Hand und mit einem dünnen Stab (Bein), Ansprechzeit notieren. Mit Taschenlampe und in der Sonne prüfen, ob „frei“ stabil bleibt. LED-Strom so weit senken, wie es sicher geht.
9. **Durch das Polycarbonat:** Kamera-Test durch zwei Platten, dann Schritt 8 mit den Platten im Strahl wiederholen. **Kamera im Dunkeln** mit dem 940-nm-Strahler durch das Dach: Ein Stofftier in 20–80 cm Abstand muss gut erkennbar sein. Sonst einen dritten LED-Strang ([10](10-schaltung.md#kamera-und-ir-strahler)). Mit der Arducam B0423 dabei prüfen, dass der IR-Sperrfilter offen bleibt und beim Einschalten nicht klickt, und das Objektiv auf ca. 45 cm scharf stellen. Platine, Filterblock und Objektiv messen und in `cad/Kastenfalle` eintragen (`kam_*`).
10. **Module:** Zeit vom Einschalten bis zur ersten Lesung messen, sie bestimmt die Wechselzeit (Startwert 300 ms). Hörtest: Ohr an die Antenne, tickt es beim Wechseln?
11. *Entfällt seit 02.12.2026 (Eingangsspule, Schritt 23), steht als Verlauf hier:* **Antennen außen** (Dach bei 50 cm hinter dem Stirnbrett; dazu die Bodenspule, als Alternative die linke Seitenwand bei 50 cm): Transponder am Stab, waagerecht längs, durch den Kasten führen, 10, 15 und 20 cm hoch, mittig und 5 cm links und rechts. Außerdem in Fressposition (9–16 cm hoch, 15–22 cm vor dem Heckbrett). Jede Antenne einmal mit und einmal ohne die zweite. Ergebnis gegen `python3 vergleich.py --kasten` halten. **Bodenspule** ([08](08-erkennung-und-chippruefung.md#antenne-im-boden-am-napf)), vor dem Fräsen: Antenne bzw. probeweise gewickelte Ringspule Ø 16 cm (39 Windungen) lose unter den Boden legen (Falle auf zwei Holzleisten), Mitte unter der Napfmitte und 4–5 cm davor. Transponder in Fressposition, waagerecht und 30° nach vorn unten geneigt. Einmal auf Holz oder Erde, einmal auf einem Blech. Ergebnis gegen `python3 vergleich.py --boden` halten.
12. **Auslösen ohne Katze:** Magnet per ESP32 20-mal auslösen, dazu Neustarts und Akku ab- und anstecken: Der Magnet darf dabei nie zucken. Bedingung „A seit 2 s frei“ prüfen. **Schwanzschutz:** Schläuche 10, 20 und 25 mm dick unter die Tür legen und auslösen. Die Tür muss auf dem Anschlag stehen bleiben und darf keinen Schlauch berühren, der Riegel muss einrasten. Spalt unter der geschlossenen Tür messen, auch angehoben bis an den Riegel ([07](07-kastenfalle.md#schwanzschutz-nachrechnung)). **Seitenwände (Rev. 24):** mit der flachen Hand mitten auf jede Wand drücken, Durchbiegung grob messen (Rechnung: ca. 6 mm bei 100 N), sie muss zurückfedern und darf nicht klappern; am Nutrand unten und vorn mit einem 1-mm-Blechstreifen prüfen, dass kein Spalt aufgeht ([07](07-kastenfalle.md#seitenwände-mit-spiel-rev-24)). **Dach (Rev. 26):** von innen mit der flachen Hand mitten gegen das Dach drücken, es muss nachgeben, zurückfedern und darf nicht klappern; Dichtband an Dachleisten, Stirn- und Heckbrett liegt ringsum an. Riegelführung und Magnethalter prüfen: Das angehobene Dach darf sie nicht berühren (Soll 0,5 mm Luft). **Riegelstange (Rev. 27):** Magnet 20-mal bestromen, die Spitze muss jedes Mal hinter die Tür zurückgehen und stromlos wieder 2 mm vor der Tür stehen (an der Kupplung einstellen), die Stange darf im Rohr nicht klemmen, auch nicht nach einer Stunde in der Sonne. Mit der Federwaage die Kraft am Hubanfang messen (Soll ≥ 3 N). Eine Gießkanne Wasser aufs Dach: Es muss durch die drei Lücken je Seite ablaufen, nichts darf auf dem Dach stehen bleiben ([07](07-kastenfalle.md#dach-in-der-nut-rev-26)). **Dauertest Tür (Rev. 25):** vorher Ecken, Unterkante und Riegelloch beider Türen fotografieren (Gegenlicht). Vordere Tür 200-mal auslösen (Magnet per ESP32, zwischendurch spannen), hintere Tür 50-mal aus der offenen Stellung fallen lassen. Nach 50, 100 und 200 Mal: Ecken, Unterkante und Rand des Riegellochs auf weiße Haarlinien prüfen (Taschenlampe flach anleuchten), Spalt unter der geschlossenen Tür messen (Soll 26,5 mm, nie unter 25), prüfen, ob der Riegel einrastet, Dämpfer auf Setzen, Ablösen und Risse ansehen, Führung am Anschlag auf Abrieb. Ergebnis unten in [Kastenfalle: Dauertest Tür](#kastenfalle-dauertest-tür) ([07](07-kastenfalle.md#dämpfer-und-haltbarkeit-der-tür-rev-25)). Erst danach mit Tieren.
13. **Probebetrieb A:** einige Nächte fangen und protokollieren: Lesung schon beim Hereinlaufen? Zeit am Napf (B unterbrochen), Lesungen je Besuch, Fehlauslösungen der Schranken. Daraus die Zeiten für Betriebsart B festlegen.

### Napfstation ([12](12-napfstation.md))

14. **VL53L0X an der Napfstation:** leer 10 min messen (Streuung, „außer Reichweite“), Hand oder Stofftier vor und über dem Napf in 3–15 cm, Sensorhöhen 80/90/100 mm vergleichen, 70 mm zur Kontrolle (misst er ohne Katze den Napfrand?), Reichweite des Lesemoduls mit und ohne angeschlossenen VL53L0X, Katzenbesuche mit und ohne Seitenwände. Danach Besuche nach dem VL53L0X mit den Chiplesungen vergleichen. Platine (HW-843, 1,6 mm dick, Sensormitte 4,35 mm über der Kante gegenüber der Stiftleiste, gemessen 24.11.2026), Lesemodul (33 × 33 mm, 12 mm hoch mit Bauteilen, gemessen 24.11.2026) und Napf stehen im Skript. Die Antennenzuleitung (100 mm) reicht mit dem Napf Ø 105; vorher die Freifeld-Reichweite einmal messen ([12](12-napfstation.md#antennenzuleitung)).
15. **Passprobe der Napfstation** vor dem Druck der Box ([12](12-napfstation.md#passprobe)): Schieber in den Führungen, Sensorschacht mit der echten HW-843, Schwalbenschwanz, Antennendeckel. Ergebnis unten in [Napfstation: Passprobe](#napfstation-passprobe).
16. **Versorgung aus einem NP-F750** (Akkuplatte mit 8-V- und 12-V-Ausgang): Spannung am 8-V-Ausgang mit vollem und mit halb leerem Akku messen. Folgt sie der Ladung (voll ca. 8,2–8,4 V), liegt die Akkuspannung direkt an. Bleibt sie immer gleich, steckt ein Wandler in der Platte. Dann die Freifeld-Reichweite, gleicher Chip, gleiche Lage: Modul am eigenen 9-V-Akku, Modul am 8-V-Ausgang (USB-Kabel am ESP32 abgezogen), am 8-V-Ausgang mit ESP32 und VL53L0X. Seit 26.11.2026 ist S1 zweipolig und schaltet beide. Den 12-V-Ausgang nie ans Modul. Ergebnis unten in [Napf- und Teststation: Versorgung](#napf--und-teststation-versorgung).
17. **Geneigter Sockel der Napfstation** ([12](12-napfstation.md#geneigter-sockel-rev-15), Rev. 15): Geht die Antenne von unten ganz in den Schrägschlitz, steht sie aufgestellt mit der unteren Kante auf dem Boden? Reicht die Zuleitung (Rechnung ca. 96 von 100 mm)? Freifeld-Reichweite einmal im Sockel messen. Dann je einige Tage flach und geneigt (Sensor bei 100 mm) und zur Kontrolle flach mit 20 mm Unterlage unter dem Napf: Anteil der Sensorbesuche ohne Lesung. Ergebnis unten in [Napfstation: Passprobe](#napfstation-passprobe).
18. **Runde Antenne Ø 130 (zweites Lesemodul FK-134H)** ([12](12-napfstation.md#runde-antenne-ø-130-rev-16), Rev. 17): Kondensatoren einlöten (2,2 nF und Trimmer von Pin 2 nach GND, 1000 µF an VCC), Trimmer im fertigen Aufbau auf größten Modulstrom stellen (Strom notieren), dann die **Freifeld-Reichweite** mit gleichem Chip und gleicher Messart wie bei der 97er messen (Händler: 11 cm mit 2 × 12-mm-Glaschip an 9 V; erst ab ca. 15 cm liest der Ring im Modell so gut wie die 97er). Dicke des Rings messen (`RUND_DICKE`). Danach den Sockel drucken und im Sockel gegen die 97er vergleichen. Ergebnis unten in [Napfstation: Passprobe](#napfstation-passprobe).

### Frästest: Antenne in der Platte, Katze frisst ohne Falle ([13](13-fraestest.md))

**Nicht mehr aktuell** (Entscheidung 29.11.2026): Die Platten werden nicht gebaut, die Schritte 19–22 bleiben nur zum Nachlesen.

Zwei Testplatten mit von unten eingefräster Antenne: Platte R mit der gekauften Antenne 100 × 100 mm, Platte K mit einer Ringspule Ø 160 mm. Sie nehmen die Messung für die Bodenspule aus Schritt 11 vorweg. Ablauf und Erwartungswerte in [13](13-fraestest.md), Werte in die Tabellen [Frästest (gemessen)](#frästest-gemessen).

19. **Antennen frei auf dem Tisch:** Widerstand und Induktivität der Originalantenne messen, den Ring darauf abgleichen. Chip senkrecht über der Antennenmitte, von oben absenken, Höhe der ersten Lesung notieren. Für die Originalantenne ist das die Freifeld-Reichweite, also auch ein Wert für Schritt 2.
20. **Lesekarte in der Platte:** an den Messpunkten P1 bis P6 den Chip im Chipwinkel von oben absenken, senkrecht, längs waagerecht und längs 30° geneigt, an P6 auch quer. Je dreimal, mittleren Wert eintragen. Mindestens P1 senkrecht und P3 geneigt an beiden Platten.
21. **Einflüsse:** P1 senkrecht auf dem Boden des Testraums und auf einem 20 cm hohen Karton (Metall im Boden), mit frischer und gebrauchter Batterie, mit und ohne ESP32, Platte R gegen den freien Aufbau.
22. **Fresstest:** je Katze Chipnummer, Chiplage und Nackenhöhe beim Fressen notieren. Je Platte und Napfmarke (0, 5, 10) mindestens 5 Besuche: gelesen ja oder nein, Zeit bis zur Lesung, Haltung. Nur unter Aufsicht. Auswertung mit `cd sim && python3 fraestest.py --hoehe <cm>` (P1 senkrecht an Platte R).

### Kastenfalle: Napfspule ([07](07-kastenfalle.md#napfspule-am-futternapf-rev-28), ab 04.12.2026, CAD Rev. 28, Wickelrahmen ab Rev. 29, Spulennuten in Boden und Oberholmen ab Rev. 30)

23. **Napfspule (selbst gewickelt im Wickelrahmen, 575 mm hinter dem Stirnbrett, unten in der Spulennut oben im Boden, oben in den Spulennuten der Oberholme, [07](07-kastenfalle.md#wickelrahmen-und-spulennuten-rev-30)):** Vor dem Druck des Rahmens nachmessen (Prüftabellen der Schritte 13, 14 und 22 in der [Schritt-für-Schritt-Anleitung](../cad/Kastenfalle/zuschnitt/Holzteile_Schritt_fuer_Schritt.pdf)): Spulennuten in Boden und Oberholmen (Soll 18 bis 18,3 breit seit Rev. 36, drei Gänge mit dem Fräser 6, bis Rev. 35 6 breit; 14,5 tief seit Rev. 33; Mitte 575 mm hinter der Innenseite des Stirnbretts, außen gestoppt 6,5 mm vor der Außenkante seit Rev. 42, Rev. 41 9, bis Rev. 40 20,5), Seitenwandnuten (Soll 17 bis 23 mm von der Außenkante seit Rev. 42, wie im Boden gefräst, bis Rev. 41 30 bis 36; 8 tief; der Rahmen steht seit Rev. 42 1,5 mm daneben, siehe Schritt 34), Höhe vom Grund der Bodennut bis zum Grund der Oberholmnut, probeweise ohne Rahmen zusammengesetzt (Soll 260 mm: 14,5 + 231 + 14,5 seit Rev. 33, mit 18-mm-Multiplex seit Rev. 42 gleich; der Rahmen ist an den Seiten 259,5 mm hoch, oben bleiben 0,5 mm Luft; am Steg 264,5 mm); Abweichungen in `cad/Kastenfalle` eintragen, `pruefen.py` laufen lassen (Vordruck: Prüfliste, Blatt 8 von [`Holzbearbeitung.pdf`](../cad/Kastenfalle/zuschnitt/Holzbearbeitung.pdf)). Dann die Passprobe von Feder, Nut, Klebezunge, Rippe, Schwalbenschwanz, Steckstift, Schraube und seit Rev. 42 Seitenschraube mit Klotz (Rev. 32/35/36/37/38/42, [unten](#kastenfalle-passprobe-wickelrahmen)), erst danach den Rahmen drucken. **Am Wickelbrett** (368 × 231 mm seit Rev. 42, Rev. 41 363 × 231) nach dem Wickeln (Startwert 23 Windungen CuL 0,4, rechnerisch 22,4 seit Rev. 42: mit 23 ca. 600, mit 22 ca. 550 µH) eintragen: Windungen, Induktivität (Ziel ca. 570 µH, LCR-Meter bei 100 kHz oder so nah an 134 kHz wie möglich), Gleichstromwiderstand (geschätzt 4,2 Ω); nach dem Vergießen und Aushärten noch einmal L (ändert das Silikon etwas?). **Mit Epoxid über der Wicklung** ([Variante](07-kastenfalle.md#wicklung-mit-epoxid-überziehen-variante-19122026), 19.12.2026, Rahmen hochkant in den [Rahmenstützen](../cad/Kastenfalle/druck/Rahmenstuetzen.3mf)) dreimal messen, jedes Mal gleiche Messfrequenz und gleiche Lage der Messleitungen: (1) L und Widerstand nach dem Abgleich, direkt vor dem Epoxid (danach lässt sich keine Windung mehr ändern); (2) L 24 h nach dem letzten Durchgang; (3) L nach dem Silikon und dem Abdeckstreifen. Erwartet wird höchstens eine kleine Änderung (die Kapazität der Wicklung steigt um einige pF, Verstimmung unter 0,5 %, ungemessen). Ändert sich L um mehr als ca. 2 %, das Ergebnis notieren und vor dem Einbau melden. Dazu Raumtemperatur und Epoxid (Name, Topfzeit) notieren. Eingebaut mit der Zuleitung (ca. 0,9 m verdrillt bis zum Leser) noch einmal L und Resonanz, Schwingkreis abgleichen. **Im fertigen Aufbau** (Akku im Fach, Gehäuse, Hubmagnet, Schrauben): Testchip 2 × 12 und 1,4 × 8 mm am Stab oder am [Messstativ](#messstativ-passprobe-und-höhe-messen) in Fressposition: 6, 10 und 16 cm vor der Napfmitte, 6, 10 und 14 cm hoch, mittig und 4 cm links, längs, waagerecht und 20–30° nach vorn unten geneigt. Je Lage gelesen ja/nein und Zeit bis zur Lesung. Einmal mit und einmal ohne Akku im Fach, einmal mit eingeschalteter Kamera bzw. Modem. **Lichtschranke B bei laufendem Leser:** Rohwerte frei und belegt mit und ohne Leser vergleichen, B darf durch das Feld nicht falsch schalten. Ergebnis gegen `cd sim && python3 napfspule.py --reichweite <cm>` halten (Reichweite der gekauften Rahmenantenne auf ihrer Achse, aus Schritt 23 bis Rev. 27 oder an der Spulenhalterung gemessen). Ergebnis unten im Messprotokoll.
    *Bis Rev. 27 (Eingangsspule im Stirnbrett):* Spule vor dem Fräsen nachmessen, Freifeld-Reichweite auf dem Tisch, probelesen am liegenden Stirnbrett, im fertigen Aufbau den Testchip durch die Türöffnung führen. Die Freifeld-Reichweite der gekauften Antenne (Testchip 2 × 12 mm längs zur Spulenachse, Mitte, Abstand vor der Spulenebene, Messart) braucht die Rechnung weiter als Lesegrenze.

24. **Ausgeschalteter Hubmagnet an der Spule (Spulenhalterung, Wunsch des Entwicklers 04.12.2026):** Klären, ob der stromlose Hubmagnet in der Lage bis Rev. 26 (direkt hinter dem Stirnbrett) die Eingangsspule stört. Davon hing ab, ob der Riegel vorn bleiben darf oder die GFK-Stange von Rev. 27 nötig ist. **Seit Rev. 28 für die Falle kaum noch nötig:** Die Antenne sitzt am Napf, der Magnet vorn ist 54 cm von ihr entfernt (Feld dort 3,4 % der Spulenmitte), die Zeilen „hinten 30 cm“ und „ohne Magnet“ reichen als Bestätigung. Die Vorgabe des Entwicklers, bis zu seinem Test nichts in `main` zu übernehmen, hat er am 10.12.2026 aufgehoben (Stand Rev. 34 in `main`); der Test selbst steht noch aus.
25. **Lesen beim Fressen mit den eigenen Katzen** (nach Schritt 23, unter Aufsicht, Tür festgelegt, nicht auslösbar): Futter in den Napf, Katze frisst. Je Besuch: Chipnummer, Zeit vom Betreten (A) bis zur ersten Lesung, wie lange B belegt war, Haltung (Kopf im Napf, seitlich). Daraus die Zeiten für das Auslösen festlegen ([08](08-erkennung-und-chippruefung.md#lesen-am-napf-rev-28)).
    - **Aufbau:** Spule in der Spulenhalterung mit dem eigenen Reader, Versorgung aus dem Akku wie im Einsatz (kein Labornetzteil). Im Umkreis von 50 cm kein Metall außer dem Magneten, kein Metalltisch. Zuleitung und Box mit Klebeband festlegen, zwischen den Messungen nur den Magneten bewegen. Magnet auf einem Klotz aus Holz, Pappe oder Styropor, seine Anschlussleitungen kurz und verdrillt.
    - **Magnet:** der vorgesehene Zughubmagnet oder ein ähnlich großer, Typ und Maße notieren. **Lage P1** wie bis Rev. 26: mittig, Magnetmitte ca. 86 mm unter der Mitte des oberen Schenkels, 3 cm hinter der Spulenebene, Achse quer zur Spulenebene (zeigt durch die Öffnung).
    - **Je Lage messen:** (1) Reichweite: Testchip 2 × 12 mm längs zur Spulenachse in der Spulenmitte langsam von vorn annähern, d_ein dreimal; einmal auch 10 cm über dem unteren Schenkel (Höhe der Katze). (2) Strom des Readers mit dem Multimeter in der Versorgung. (3) LCR-Meter an der Spule (vom Reader abgeklemmt, 100 kHz): L und Q bzw. ESR.
    - **Reihenfolge:** ohne Magnet (Bezug) – P1, Anschlüsse offen – P1 mit Freilaufdiode direkt über den Anschlüssen (wie auf der Steuerplatine, dort MBRA340T3G; für den Test reicht ein SS34 o. ä.; bei ausgeschaltetem MOSFET bildet sie mit der Magnetspule eine Schleife) – P1 mit Diode und Stahlstift Ø 5 durch die Öffnung (wie bis Rev. 26) – in der Spulenebene (ungünstigster Fall) – 10, 20 und 30 cm hinter der Spulenebene auf gleicher Höhe – zum Schluss noch einmal ohne Magnet (zeigt, ob sich sonst etwas verschoben hat). In der Bezugslage und in P1 mit Diode zusätzlich d_max (9 von 10).
    - **Erwartung laut Modell** (`sim/boxabstand.py`, Spule wie in der Halterung): In P1 ist das Feld so stark wie in der Spulenmitte (ca. 116 %), 10 cm dahinter 73 %, 20 cm 33 %, 30 cm 16 %, an der Lage von Rev. 27 (ca. 70 cm) ca. 2 %. Die Verstimmung durch einen Körper dieser Größe schätzt das Modell winzig (unter 0,02 %, ca. 10 Hz). Nicht gerechnet sind die Verluste durch Wirbelströme und Ummagnetisieren im Stahl und die Diode als Schleife. Sie zeigen sich als kleineres Q, geänderter Strom und kürzere Reichweite, genau das misst der Test.
    - **Bewertung (Vorschlag, entscheidet der Entwickler):** Liest es in P1 mit Diode höchstens ca. 1 cm bzw. 10 % kürzer als ohne Magnet und ändern sich L und Q um höchstens wenige Prozent, ist der ausgeschaltete Magnet vorn unkritisch. Ergebnis unten in [Spulenhalterung: ausgeschalteter Hubmagnet](#spulenhalterung-ausgeschalteter-hubmagnet).

### Steuerplatine: Vortest der Kamera ([15](15-steuerplatine.md#vortest-auf-dem-steckbrett-seit-10122026), ab 10.12.2026)

26. **OV7670 am Steckbrett** (Waveshare ESP32-S3-DEV-KIT-N8R8, Firmware `firmware/kameratest`, Ablauf in deren README): Sensor erkannt (PID 0x76), Pull-ups an SIOD und SIOC, Leitungstest mit Testbild (alle elf Leitungen wechseln; VSYNC bei 640 × 480 und 5 MHz Pixeltakt ca. 6 Hz, Konsole `m` misst PCLK, HREF und VSYNC mit dem Pulszähler), Testbild mit acht sauberen Farbbalken, Objektiv 1,8 mm auf ca. 45 cm scharf, IR-Test mit einer TV-Fernbedienung (helle Sendediode im Bild heißt: kein IR-Sperrfilter), Graustufen, wenig Licht. Den höchsten Pixeltakt suchen, der über die Dupont-Kabel noch ohne Fehler läuft (1,25, 2,5, 5 MHz, 10 MHz nur mit XCLK 20). Beide Module prüfen. Ergebnis unten in [Steuerplatine: Kamera-Vortest](#steuerplatine-kamera-vortest).
27. **A7670E Cat-1/GNSS HAT am Steckbrett** (am selben Board, Verdrahtung nach [15](15-steuerplatine.md#vortest-auf-dem-steckbrett-seit-10122026), AT-Befehle über den ESP32 mit der Testfirmware [`firmware/modemtest`](../firmware/modemtest/README.md), 115200 Baud): erst nur GND, RX und TX, Strom über USB-C. `!test` fragt `AT`, `ATI`, `AT+CPIN?` (READY), `AT+CSQ` (Empfang 0–31, 99 = kein Netz), `AT+CREG?`/`AT+CEREG?`, `AT+COPS?` und `AT+CPSI?` (Netz und Band) ab und fasst zusammen, `!sms <Nr> <Text>` sendet, eine SMS an die SIM liest die Firmware selbst. `!internet` prüft die Datenverbindung (Netz, APN, IP-Adresse, Ping auf google.com, Apples Prüfseite `http://captive.apple.com/hotspot-detect.html`), ohne IP-Adresse den APN setzen (Telekom-Netz, auch congstar: `AT+CGDCONT=1,"IP","internet.telekom"`, danach `AT+CFUN=4` und `AT+CFUN=1`). Danach PWR, TP1 (RI) und TP2 (DTR): RI bei SMS (120 ms, kam auch mit `AT+CFGRI` 0) und Anruf (Low bis zum Ende), sonst `AT+CFGRI=1`; Aus- und Einschalten mit `!aus` (`AT+CPOF`) und `!ein` (PWR 1 s, Zeit bis zur ersten Antwort, laut SIMCom ca. 8 s), Strom in Bereitschaft mit `!schlaf` (eingebucht, `AT+CSCLK=1`, DTR High; 5 V dafür über das Multimeter an P2 statt über USB-C). Ergebnis unten in [Steuerplatine: Modem-Vortest](#steuerplatine-modem-vortest).

### Steuerplatine: Livebild über LTE ([15](15-steuerplatine.md#livebild-über-lte), ab 13.12.2026)

28. **Bilder pro Sekunde über das A7670E** (Kamera und HAT zugleich am Steckbrett, Testfirmware [`firmware/livetest`](../firmware/livetest/README.md), Ablauf in deren README): Erst `!kamera` (Bild holen und JPEG ohne Senden, 640 × 480 und 320 × 240), dann `!netz` (200 kB Füllbytes per HTTP-POST an Cloudflares Speedtest, der meldet die angekommenen Byte zurück) bei 115200 Baud, dann schneller mit `!baud 921600` und `!baud 3686400` (`AT+IPR`, nicht gespeichert), im Befehlsmodus (`AT+CIPSEND` je 1500 Byte) und transparent (`!netz 200 t`, ohne Flusskontrolle). Zum Schluss `!live 20` (Bild, JPEG, Senden im Wechsel). Statt der Bilder gehen Füllbytes gleicher Länge hinaus, das Kamerabild verlässt das Board nicht. Datenvolumen der ganzen Reihe grob 3–5 MB. Netz, Band und Empfang mit notieren. Ergebnis unten in [Steuerplatine: Livebild über LTE](#steuerplatine-livebild-über-lte).

### Steuerplatine: Verbindung zur Falle ([15](15-steuerplatine.md#verbindung-zur-falle-stufe-1-wlan), ab 14.12.2026)

29. **Falle, Server und Handy im WLAN (Stufe 1):** Server auf dem Mac starten ([`server/README.md`](../server/README.md)), Testfirmware [`firmware/verbindungstest`](../firmware/verbindungstest/README.md) aufs Steckbrett, WLAN mit `wlan_einrichten.py`, in der Web-App koppeln. Mit iPhone und Android-Handy prüfen: Anmelden, Ping (Zeit vom Tippen bis zur Quittung), Livebild 320 × 240 und 640 × 480 (Bilder/s, kB/s), Foto, Auslösen (nur simuliert), Taster BOOT (Fang erscheint rot, Zeit), Server neu starten (Falle verbindet sich wieder), Handy sperren (Livebild endet nach 30 s ohne Zuschauer), WLAN kurz weg. Ergebnis unten in [Steuerplatine: Verbindung zur Falle](#steuerplatine-verbindung-zur-falle).
30. **Chipleser am Steckbrett:** FK-134H (seit 23.12.2026, vorher ZC-134) nach [`hardware/schaltplan_vortest.svg`](../hardware/schaltplan_vortest.svg) an GPIO 12 anschließen (Reihenfolge auf dem Blatt, Spannung am Knoten vor dem Anstecken messen). Fallenserver neu starten, Firmware `verbindungstest` 1.2.0 flashen (vorher den Schlüssel aus Schritt 31 anlegen). Erst `chip test` (ohne Modul, Nummer muss als „Test“ in der Web-App stehen), dann den Testchip an die Antenne halten. Messen: Nummer gegen den Aufdruck, Zeit vom Hinhalten bis zur Anzeige am Handy, Reichweite mit Kamera und Livebild aus und an, Bild mit Leser aus und an (stört das Feld die Kamera?), Server aus, Chip lesen, Server an (Nummer kommt nach). Versorgung aus einem NP-F-Akku ([15](15-steuerplatine.md#vortest-auf-dem-steckbrett-seit-10122026), „Ein Akku für alles“, ESP32 seit 24.12.2026 über einen Linearregler, Schritt 39): Reichweite mit ESP32 und HAT am Akku und nur mit dem Leser am Akku (ESP32 am Mac) vergleichen, beim Senden des Modems auf Neustarts achten, Laufzeit notieren. Ergebnis in dieselbe Tabelle wie Schritt 29.
31. **Update über den Server:** Einmal `python3 server/firmware_paket.py schluessel`, dann `verbindungstest` 1.2.0 per USB flashen. WLAN und Kopplung müssen danach noch da sein, `update` in der Konsole zeigt „Updates über den Server: ja“. Dann der Reihe nach, Ablauf in [`docs/15`](15-steuerplatine.md#updates-über-den-server-17122026):
    - **Update:** Version in `src/version.h` auf 1.2.1, `packen --bauen`, in der Web-App hochladen und starten. Dauer vom Tippen bis „Fertig“ notieren, `update` zeigt danach den anderen Programmplatz (app1 statt app0).
    - **Rückfall:** Version 1.2.2 packen und starten. Erst wenn im Terminal des Servers „geladen und geprüft … startet neu“ steht, den Server mit Strg+C beenden (ca. 5 s Zeit). Früher bricht nur das Laden ab, das sieht am Ende genauso aus (1.2.1 läuft), prüft den Rückfall aber nicht. Nach 5 min muss 1.2.1 wieder laufen, nach dem Start des Servers steht „Gescheitert“ in der Web-App.
    - **Stromausfall im Probelauf:** noch einmal 1.2.2, Server beenden, dann am Board RST drücken. 1.2.1 muss sofort wieder laufen.
    - **Unterbrochen:** während des Ladens das WLAN kurz stören (oder „Abbrechen“ tippen). Es muss weitergehen bzw. 1.2.1 weiterlaufen.
    - **Verfälschtes Paket:** In einer Kopie der `.chipfw` im Kopf eine Ziffer bei `gebaut=` ändern und hochladen. Der Server nimmt es an, die Falle muss es mit „Signatur falsch“ ablehnen.
    - **Anderes Gerät:** Ein Paket mit `--env platine` darf beim Steckbrett nicht angeboten werden.

### Kastenfalle: zweite Antennengröße ([07](07-kastenfalle.md#zweiter-wickelrahmen-30-cm-teststand-15122026), ab 15.12.2026)

32. **Wickelrahmen 30 cm gegen 25 cm** (Teststand, der 30-cm-Rahmen passt nicht in die 25-cm-Falle; seit 17.12.2026 23 mm breiter wie seit Rev. 41 auch der Rahmen der Falle, [`docs/07`](07-kastenfalle.md#23-mm-breiter-17122026)): Rahmen aus `Wickelrahmen_30cm_Druckteile.3mf` auf dem Wickelbrett 368 × 282 mm (seit Rev. 42, vorher 363 × 281) zusammenstecken und verkleben wie den 25-cm-Rahmen, wickeln (Startwert 22 Windungen CuL 0,4, rechnerisch 21,3), eintragen: Windungen, Induktivität (Ziel ca. 570 µH, gleiche Messfrequenz wie beim 25-cm-Rahmen), Gleichstromwiderstand. **Vergleich** am selben Reader und am selben Platz, beide Spulen auf ca. 570 µH und abgeglichen, Versorgung aus dem Akku, kein Metall im Umkreis von 50 cm: Testchip 2 × 12 und 1,4 × 8 mm längs zur Spulenachse auf der Achse von vorn annähern (d_ein dreimal), dann in der Spulenebene 5 cm über dem unteren Schenkel und 5 cm neben einem Seitenschenkel; Strom des Readers. Erwartung laut Modell bei gleichem Strom auf der Achse: Mitte 85 %, 10 cm 94 %, 15 cm 99 % des Felds der 25-cm-Spule, beide 23 mm breiter (gegen die schmale 25-cm-Spule bis Rev. 40: 81/91/97 %) (`cd sim && python3 napfspule.py`). Ergebnis unten im Messprotokoll.

### Kastenfalle: Testbox für den Vortest ([07](07-kastenfalle.md#testbox-für-den-vortest-rev-40), ab 17.12.2026, CAD Rev. 40)

33. **Testbox:** Seit Rev. 41 (Napfspule breiter) liegt das Feld an der Testbox laut Modell knapp unter der Grenze von 5 % der Spulenmitte (Rev. 41 4,9 %, seit Rev. 42 5,0 % mit der Box 58 statt 55 mm über dem Dach): beim Vortest die Lesereichweite mit und ohne eingeschaltete Testbox-Elektronik vergleichen. Vor dem Druck an den echten Teilen messen und in `cad/Kastenfalle/Kastenfalle.py` eintragen (Parameter `tb_*`, `kam_*`), dann `python3 cad/Kastenfalle/pruefen.py` und `python3 cad/Kastenfalle/testbox_3mf.py` laufen lassen. Die Werte kommen in die Tabelle [unten](#kastenfalle-testbox).
    - **Akkuplatte:** Lage der Buchsen (USB-C, USB-A, 2 × 8 V, 12 V: an welcher Seite, wie hoch über der Unterkante), in welche Richtung der Akku aufschiebt, Tiefe des M6-Gewindes (ab 7 mm M6 × 12 statt × 10), Spannung am 8-V-Ausgang mit vollem und halb leerem Akku (liegt die Akkuspannung direkt an?), was der USB-A-Ausgang liefern kann (Aufdruck).
    - **Stecker:** Länge der USB-Stecker samt Knickschutz (Modell 50 mm mit Kabelbogen), Art des 8-V-Steckers (Hohlstecker?) und ob es ihn gewinkelt gibt (oben 39 mm Platz, unten nur 12 mm).
    - **Platinen:** Steckbrett (Modell 165,5 × 55 × 9,5 mm), ESP32-S3-DEV-KIT (63,3 × 25,4 mm), A7670E-HAT (65 × 30,5 mm, Lochbild 58 × 23, Seite des USB-C, Höhe der Buchsenleiste), ZC-134 (33 × 33 × 12 mm, wo die Anschlüsse liegen), Kameramodul OV7670 (35 × 35 mm, Lochbild, Lage der Stiftleiste, Objektiv 25 mm hoch), Größe der FPC- und der GNSS-Antenne.
    - **Nach dem Druck:** Akkuplatte einsetzen und den Akku abnehmen (geht er vorn oder hinten an den Steckern vorbei?), Klappe auf und zu, Deckel mit den 7 Schrauben, alle Kabel durch die Durchlässe. Box auf die Falle, Napfspule an das ZC-134: Induktivität der Napfspule mit Zuleitung gegen die der 97er-Antenne des ZC-134 (beide notieren), Strom des ZC-134 mit beiden, Testchip 2 × 12 mm wie in Schritt 23 in Fressposition. Zum Vergleich einmal mit der 97er-Antenne auf dem Tisch. Ergebnis unten in der Tabelle und im Messprotokoll.

### Kastenfalle: gefräste Seitenwandnut ([07](07-kastenfalle.md#gefräste-nut-birke-multiplex-und-schrauben-an-den-seiten-rev-42), ab 18.12.2026, CAD Rev. 42)

34. **Seitenwandnuten im Boden nachmessen** (vor dem Fräsen der übrigen Teile und vor dem Druck des Wickelrahmens): Das Modell folgt seit Rev. 42 den Fotos des Entwicklers (ca. 16,8 bis 23,6 mm von der Außenkante). Mit dem Messschieber an beiden Längskanten je vorn, in der Mitte und hinten messen: Außenkante bis nahe Nutkante, Außenkante bis ferne Nutkante, Nuttiefe; dazu Dicke des Bodens (Soll 18) und Gesamtbreite (Soll 400). **Grenzen für den Rahmen:** nahe Nutkante mindestens 16 mm, ferne Nutkante höchstens 24,5 mm von der Außenkante (Modell 17 bis 23, dazu 1 mm Reserve `nut_tol` und 0,5 mm Luft). Liegt ein Wert außerhalb, im Skript `innen_b` = 396 − 2 × (Außenkante bis Nutmitte) eintragen (bei 20 mm also 356) und `pruefen.py`, `zuschnitt.py`, `holzbearbeitung.py`, `holz_schritte.py --pdf` und `wickelrahmen_3mf.py` neu laufen lassen. Danach die Oberfräse für Stirnbrett, Heckbrett und Oberholme **am gefrästen Boden** einstellen (Fräser in die Bodennut, Anschlag an die Kante) und an einem Reststück gegenprüfen: Die Nuten aneinanderstoßender Teile müssen fluchten. Ergebnis unten in der Tabelle der [Passprobe](#kastenfalle-passprobe-wickelrahmen).

### Kastenfalle: Abdeckungen der Lichtschranken ([07](07-kastenfalle.md#abdeckungen-der-lichtschranken-rev-15), ab 20.12.2026, CAD Rev. 43)

35. **Abdeckung der Lichtschranke, Passprobe** (vor den anderen fünf): eine Abdeckung aus [`druck/Lichtschranken_Abdeckungen.3mf`](../cad/Kastenfalle/druck/Lichtschranken_Abdeckungen.3mf) drucken (schwarzes PETG, Wandseite auf dem Bett). TSAL6200 und SFH 300 FA trocken von außen in die Fassung stecken: Geht der Kragen ohne Gewalt hinein (Fassung Soll Ø 6,2, sonst Bohrer Ø 6 von Hand), steht die Spitze am Lichtkanal an, sieht man von der Wandseite die Linse mittig? Ein Paar aus dem CAT-5e-Kabel durch den Kabelkanal (4 × 4 mm) fädeln. Dann mit einem Reststück Polycarbonat mit Bohrung Ø 9 (oder der Seitenwand) auf dem Tisch Sender und Empfänger in zwei Abdeckungen 36 cm auseinander (Innenbreite der Falle plus Wände) wie in Schritt 8 betreiben. Nach dem Vergießen mit schwarzem Silikon und Aushärten ([07](07-kastenfalle.md#abdeckungen-der-lichtschranken-rev-15), Schritte 6 und 7) **lichtdicht prüfen:** Lichtkanal des Empfängers von der Wandseite mit dem Finger zuhalten, eine IR-Fernbedienung (meist 940 nm) von hinten und von der Seite an Silikon und Strebe halten und Tasten drücken: Der Empfänger darf nichts sehen. Ergebnis in der Tabelle der [Passprobe](#kastenfalle-passprobe-wickelrahmen).

### Web-App für die Vereinsmitglieder ([15](15-steuerplatine.md#oberfläche-für-die-vereinsmitglieder-22122026), ab 22.12.2026)

36. **Verstehen Laien die Web-App?** Server auf dem Mac, dazu der Simulator (`python3 server/simulator.py --name "Falle Gartenweg" --chip-nach 60 --fang-nach 120`). Zuerst selbst auf iPhone und Android ansehen (auch mit großer Schrift, bei gesperrtem und wieder entsperrtem Handy und einmal mit der Testfirmware am Steckbrett). Danach zwei oder drei Vereinsmitgliedern ohne Erklärung in die Hand geben und nur zusehen:
    - „Geht es der Falle gut?“ Antwort nach dem ersten Blick?
    - „Schau in die Falle.“ Finden sie das Livebild, und wissen sie, dass es ruckeln darf?
    - Der Fang kommt nach 2 min: Was würden sie jetzt tun? Finden sie die Chipnummer, und könnten sie sie weitergeben?
    - „Die Falle ist wieder leer.“ Finden sie den Knopf, und tippen sie ihn nicht zu früh?
    - Simulator beenden: Verstehen sie „Keine Verbindung zur Falle“, und würden sie hinfahren?
    - Welche Wörter haben sie nicht verstanden? Aufschreiben und in `server/web/` ändern.

### Ersatzweg per SMS ([15](15-steuerplatine.md#ersatzweg-über-das-modem-23122026), ab 23.12.2026)

37. **Kein WLAN, dann das Modem** (Steckbrett mit A7670E-HAT und Chipleser, `firmware/verbindungstest` ab 1.3.0, Konsole mitschreiben). Kostet ca. 6 SMS:
    - `modem nummer +49…` und `modem test`: Kommt die SMS an, wie lange dauert es? Ist das Modem danach aus (NET-LED dunkel)?
    - `wlan aus`: Nach 60 s startet das Modem. Zeit bis „bereit für SMS“ (LED orange) und bis zur ersten SMS.
    - Taster BOOT und Testchip an die Antenne: Kommen Fang und Nummer an, stimmen die Zeiten?
    - `status` an die SIM schicken: Zeit bis zur Antwort. Dasselbe von einem anderen Handy: Es darf keine Antwort kommen.
    - `wlan an` bei beendetem Server: Das Modem muss anbleiben, ein Fang noch per SMS kommen. Dann den Server starten: Modem aus, Fang und Chips stehen mit der richtigen Zeit in der Web-App.
    - Einmal echt: Router aus oder Falle außer Reichweite tragen. Antenne des HATs abziehen: Meldet die Konsole „Noch kein Mobilfunknetz“, und geht es danach von selbst weiter?
    - Liest der Chipleser, während das Modem sendet (Reichweite mit und ohne)? Schafft der USB-A-Ausgang der Akkuplatte die Stromspitzen, ohne dass der ESP32 neu startet?

### Web-App über das Handynetz ([15](15-steuerplatine.md#stufe-2-web-app-über-lte-24122026), ab 24.12.2026)

38. **Mietserver, WLAN weg, Web-App geht weiter** (Aufbau wie Schritt 37, Firmware ab 1.4.0, Konsole mitschreiben, Handy im Mobilfunk statt im WLAN). Zuerst Schritt 37:
    - Passwort setzen (`ssh -t root@<Server> chipread-passwort`), Web-App mit `https://` öffnen, anmelden.
    - `server https://<Adresse>`, in der Web-App „Neue Falle hinzufügen“. Zeile „Mit dem Fallenserver verbunden (…)“ notieren: Zeit für TCP und TLS. `status`: freier Speicher.
    - Livebild und Ping über WLAN, zum Vergleich mit dem Mac (Schritt 29).
    - `wlan aus`: Zeit, bis die Web-App die Falle wieder zeigt. Zeile mit „über das Handynetz“ notieren, `modem` zeigt die Baudrate (921600 oder 115200).
    - Über LTE: Ping, Foto, Livebild 320 × 240 und 640 × 480, „Tür jetzt schließen“ (simuliert).
    - Taster BOOT: Fang in der Web-App **und** per SMS. Testchip: Nummer in der Web-App, keine SMS.
    - 30 min ruhig stehen lassen: Bleibt die Verbindung, oder baut die Falle sie dauernd neu auf (NAT)? Verbrauchte Daten beim Anbieter ansehen.
    - `wlan an`: Zeit bis zurück im WLAN, Modem danach aus?
    - Einmal echt: Router vom Internet trennen, WLAN an lassen. Nach ca. 2 min muss die Falle über LTE da sein.

### Stromversorgung im Vortest ([15](15-steuerplatine.md#vortest-auf-dem-steckbrett-seit-10122026), „Ein Akku für alles“, ab 24.12.2026)

39. **Geht der ESP32 am Akku aus?** Ergebnis in die Tabelle [„Verbindung zur Falle“](#steuerplatine-verbindung-zur-falle).
    - **Vor dem Umbau**, voller Akku, ESP32 an USB-C der Platte: Zeit vom Einschalten bis zum Ausgehen, dreimal (immer etwa gleich spricht für eine Abschaltung bei kleinem Strom, unregelmäßig eher für einen Wackelkontakt). Danach sofort messen: 8-V-Ausgang (gut 8 V = der Akku ist in Ordnung), 5 V an USB-A. Bleiben am 8-V-Ausgang keine 8 V, hilft der Umbau nicht.
    - **Übergang:** mit fünf Widerständen 220 Ω parallel von 5V0 nach GND noch einmal, mindestens 30 min.
    - **Nach dem Umbau** ([Schaltplan](../hardware/schaltplan_vortest.svg)): Linearregler allein 4,8–5,2 V, an 5V0 ca. 4,5–4,9 V (hinter der Diode). Läuft der ESP32 mindestens 2 h durch (Konsole `status`, „läuft seit“)? Wird der Regler so heiß, dass man ihn nicht anfassen kann, braucht er einen größeren Kühlkörper. Akku ab, Mac an: Am 8-V-Stecker dürfen dann keine 4–5 V liegen, sonst fehlt die Diode oder sie ist verpolt.
    - **Reichweite des Lesers** mit demselben Chip an derselben Stelle, je in cm: 1. nur der Leser am Akku, ESP32 am Mac, 2. ESP32 über den Linearregler, 3. wie 2, dazu das Modem an USB-A, 4. zum Vergleich der ESP32 über den Buck-Converter (Typ und Aufdruck notieren). Ist 2 so gut wie 1, bleibt es beim Linearregler.
    - **Modem an USB-A** (erst mit neuer LTE-Antenne): Bleibt der Ausgang an, wenn das Modem 30 min aus ist? Danach muss `modem test` ohne Umstecken laufen.

## Moduldaten (gemessen)

Aus der Inbetriebnahme, siehe [09](09-testbox.md).

| Eigenschaft | DONGKER (Testmodul) | Bemerkung |
|---|---|---|
| Pinbelegung bestätigt | | |
| Antenne: Maße, Widerstand (Ω), Induktivität (µH) | 74 × 54 mm, 11 Ω (02.11.2026), Induktivität ungemessen | siehe Messprotokoll |
| Abstimmmöglichkeit (Lötbrücken, Trimmer) | | |
| Strom ohne / mit Chip (mA), Spannung am Modul (V) | | |
| TX-Ruhepegel (V) | 4,7 V an 5 V (31.10.2026) | Teiler 1 kΩ / 2 kΩ, siehe Messprotokoll |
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

## Frästest (gemessen)

**Nicht mehr aktuell** (29.11.2026), die Tabellen bleiben leer. Zu Schritt 19–22, Ablauf in [13](13-fraestest.md). „Modell“ ist die Vorhersage von `python3 fraestest.py` mit der ungeprüften Händlerangabe (18 cm). Sie liegt vermutlich zu hoch. Mit dem ersten Messwert an P1 neu rechnen (`--hoehe`) und die Modellzeilen ersetzen.

**Antennen** (Schritt 19):

| | Platte R: Originalantenne | Platte K: Ring Ø 160 |
|---|---|---|
| Maße der Wicklung (außen, Breite, Dicke) | | Spulenträger, mittlerer Ø 160,8 mm |
| Windungen | – | Startwert 39, gewickelt …, nach dem Abgleich … |
| Gleichstromwiderstand (Ω) | | |
| Induktivität mit Zuleitung (µH) | | |
| Länge der Zuleitung (mm) | | |
| Modul (1 oder 2), Versorgung, Spannung am Modul unter Last (V) | | |
| frei auf dem Tisch: Chip senkrecht über der Mitte, Höhe der ersten Lesung (cm) | | |

**Lesekarte** (Schritt 20): Höhe der Chipmitte über der Platte bei der ersten Lesung in cm, Chip von oben abgesenkt. Chip (Größe, Nummer): …

| Platte R | P1 (X 270) | P2 (X 245) | P3 (X 220) | P4 (X 190) | P5 (X 160) | P6 (4 cm links von P1) |
|---|---|---|---|---|---|---|
| senkrecht, Modell | 17,2 | 16,9 | 15,9 | 13,1 | 3,7 | 16,4 |
| senkrecht, gemessen | | | | | | |
| längs waagerecht, Modell | 0 | 9,9 | 11,9 | 12,5 | 11,7 | 0 |
| längs waagerecht, gemessen | | | | | | |
| längs 30° geneigt, Modell | 13,1 | 14,6 | 15,1 | 14,6 | 12,9 | 12,1 |
| längs 30° geneigt, gemessen | | | | | | |
| quer waagerecht, Modell | 0 | 0 | 0 | 0 | 0 | 11,3 |
| quer waagerecht, gemessen | | | | | | |

| Platte K | P1 (X 270) | P2 (X 230) | P3 (X 190) | P4 (X 160) | P5 (X 130) | P6 (4 cm links von P1) |
|---|---|---|---|---|---|---|
| senkrecht, Modell | 20,2 | 19,6 | 17,3 | 12,8 | 4,2 | 19,6 |
| senkrecht, gemessen | | | | | | |
| längs waagerecht, Modell | 0 | 12,1 | 14,3 | 14,4 | 13,4 | 0 |
| längs waagerecht, gemessen | | | | | | |
| längs 30° geneigt, Modell | 15,2 | 17,3 | 17,5 | 16,6 | 14,5 | 14,4 |
| längs 30° geneigt, gemessen | | | | | | |
| quer waagerecht, Modell | 0 | 0 | 0 | 0 | 0 | 12,1 |
| quer waagerecht, gemessen | | | | | | |

**Einflüsse** (Schritt 21), jeweils P1 senkrecht:

| Messung | Platte | Höhe (cm) | Bemerkung |
|---|---|---|---|
| auf dem Boden des Testraums | | | Bodenbelag notieren |
| auf einem 20 cm hohen Karton | | | gleich wie am Boden heißt: kein Metall im Boden |
| frische Batterie / gebrauchte Batterie | | | Spannung am Modul unter Last |
| ohne ESP32 / mit ESP32 | | | |
| Platte R eingebaut + 0,75 cm gegen frei auf dem Tisch | R | | Erwartung: gleich |

**Katzen** (Schritt 22):

| Katze | Chipnummer | Chip: Größe, Lage | Nackenhöhe beim Fressen (cm) | Bemerkung |
|---|---|---|---|---|
| | | | | |

**Fresstest** (Schritt 22). Modell: Anteil der Nackenpositionen mit Reserve ≥ 1 bei Napfmarke 0 / 5 / 10: Platte R 35 / 69 / 55 %, Platte K 85 / 99 / 83 %.

| Datum | Platte | Napfmarke | Katze | Besuche | davon gelesen | Zeit bis zur Lesung (s) | Haltung, Napf oder Teller | Spannung am Modul (V) | Bemerkung |
|---|---|---|---|---|---|---|---|---|---|
| 02.12.2026 | Induktivität | – | Eingangsspule der Kastenfalle (Rahmen ca. 35,5 × 36 cm), frei; Messfrequenz nicht notiert | – | LCR-Meter | – | – | **570 µH** | Angabe des Entwicklers. Schwingkreis der Steuerplatine darauf ausgelegt: 2,2 nF + 220 pF + 32 pF Teiler, ca. 134,6 kHz ohne Streukapazität (`docs/15`). Nachtragen: Widerstand, Messfrequenz, Wert eingebaut im Stirnbrett |
| | | | | | | | | | |

## Fehlersuche: Reichweite viel zu gering

**Stand 07.11.2026:** Ein Modul mit 100 × 100-mm-Antenne liest einen 1,4 × 8-mm-Testchip, aber nur auf **1–3 mm** (Messprotokoll unten). Versorgung 9 V vom Labornetzteil, ca. 0,15 A, der ESP32 hängt am USB. Der Wert ist sehr wahrscheinlich ein Fehler im Aufbau, keine Eigenschaft des Moduls. **Nicht zur Kalibrierung verwenden, `sim/` bleibt unverändert**, bis die Fehlersuche abgeschlossen ist.

Warum ein Fehler: Laut Feldmodell (100 × 100 mm, wie das WL-134 auf 580 µH angenommen) ist das Feld 1–3 mm über der Antenne, 2 cm innerhalb des Rands, rund **50-mal so stark** wie 18 cm vor der Antenne, wo das WL-134 laut Händler einen 2 × 12-mm-Chip noch liest. Ein Mini-Chip braucht mehr Feld als ein großer, nach grober Schätzung einige Male so viel, aber nicht 50-mal so viel. Außerdem ändert sich das Feld zwischen 1 und 10 mm Höhe kaum (unter 15 %). Eine scharfe Grenze bei 3 mm heißt also: Das ganze System arbeitet knapp an der Lesegrenze. Entweder ist das Feld viel zu schwach (Antenne verstimmt oder schlecht angeschlossen) oder der Empfang ist gestört.

Die Stromaufnahme von 0,15 A bei 9 V ist unauffällig (WL-134 laut Händler ca. 120 mA). Mehr Strom heißt nicht mehr Reichweite.

**Zuerst den ESP32 schützen:** Bei 9 V Versorgung kann auch der TXD-Pegel höher liegen als bei 5 V. Der Teiler 1 kΩ / 2 kΩ aus der [Firmware-README](../firmware/tischtest/README.md#verdrahtung) macht aus 9 V noch 6 V, das verträgt der ESP32 nicht. TXD in Ruhe bei eingeschalteten 9 V gegen GND messen und den Teiler nach der Tabelle in der README wählen. **Gemessen 07.11.2026:** TXD in Ruhe 5–6 V, hinter dem Teiler 1 kΩ / 2 kΩ ca. 4 V, also über der Grenze von 3,6 V. Der Wert hinter dem Teiler passt zu rund 6 V an TXD. Teiler auf 1 kΩ / 1 kΩ ändern (ergibt ca. 3,0 V) und nachmessen. Mit der Reichweite hat das nichts zu tun, es betrifft nur die Datenleitung. Für später (Akku 6,0–8,4 V) prüfen, ob der Pegel mit der Versorgung wandert.

Dann der Reihe nach prüfen, nach jedem Punkt die Reichweite neu messen und eintragen. Immer denselben Chip, dieselbe Lage und denselben Messpunkt nehmen (Abstand Antennenoberfläche bis Chipmitte).

| # | Prüfung | So geht es | Ergebnis |
|---|---|---|---|
| 1 | **Netzteil** | Spannung bleibt unter Last auf 9,0 V, Strombegrenzung nicht aktiv (CC-Anzeige aus), Grenze auf mindestens 0,5 A. Ist das Labornetzteil ein Schaltnetzteil, stört es auf 134 kHz (laut WL-134-Händler kostet das Reichweite). Gegenprobe: **9-V-Block** statt Netzteil | |
| 2 | **Störquellen** | Laptop vom Ladegerät trennen (auf Akku) oder den ESP32 aus einer Powerbank versorgen. Antenne mindestens 30 cm weg von Netzteil, Laptop, Monitor, Ladegeräten, LED-Lampen. Hat das Modul eine LED oder einen Summer, ganz ohne ESP32 testen | |
| 3 | **Zweites Modul und zweite Antenne** | Nur ein Modul eingeschaltet, zwei Leser auf 134 kHz stören sich ([03](03-chip-grundlagen.md)). Die zweite Antenne mindestens 50 cm entfernt oder von ihrem Modul abgeklemmt: Angeschlossen bleibt sie ein Schwingkreis auf 134 kHz und zieht Feld ab ([08](08-erkennung-und-chippruefung.md)) | |
| 4 | **Metall** | Antenne frei auf Holz oder Kunststoff, kein Metalltisch, keine Werkzeuge, Kabel oder ESP32-Platine im Umkreis von 10 cm | |
| 5 | **Antennenanschluss** | Lack an den Drahtenden ganz entfernt und verzinnt, fest verlötet oder geklemmt. Zuleitung kurz und verdrillt. Modul stromlos: Widerstand über die Antenne messen, erwartet einige Ohm (Schätzung). Kilo-Ohm oder „OL“ heißt Kontaktfehler. Beim Lesen an der Zuleitung wackeln | 07.11.: Lackdraht direkt aufs Modul gelötet, Enden blank. Widerstand: … Ω |
| 6 | **Strom mit und ohne Antenne** | Modul aus, Antenne abklemmen, kurz einschalten und den Strom ablesen, wieder aus, Antenne anklemmen. Bei den üblichen Schaltungen fließt mit Antenne deutlich mehr Strom, weil dann der Antennenstrom dazukommt (Annahme). Kaum Unterschied: Die Antenne wird nicht richtig angesteuert | ohne: … A, mit: … A |
| 7 | **Abstimmung** | Induktivität der Antenne mit dem LCR-Meter messen, Zuleitung mit. Resonanz bei 134,2 kHz: C = 1 / ((2π · 134,2 kHz)² · L), also 500 µH → 2,8 nF, 580 µH → 2,4 nF, 700 µH → 2,0 nF. Hat das Modul Jumper, Lötbrücken oder einen Trimmer für die Resonanzkondensatoren (wie das WL-134), die Einstellung notieren, dann Stufe für Stufe durchprobieren. Foto beider Platinenseiten nach `docs/fotos` | L = … µH |
| 8 | **Gegenprobe** | Das zweite Modul mit seiner Antenne: gleich schlecht heißt Umgebung, Netzteil oder Chip, deutlich besser heißt das erste Modul oder seine Antenne. Denselben Chip am Handlesegerät des Vereins oder beim Tierarzt prüfen. Wenn vorhanden, einen 2 × 12-mm-Chip messen | |
| 9 | **Lage** | Gemessen wurde mit der Chipachse senkrecht zur Antenne, 2 cm innerhalb des Rands. Das ist eine gute Lage. Zusätzlich in der Mitte messen, und einmal flach quer über der Wicklung | |

Mit **Oszilloskop** (falls vorhanden): An der Antenne sollte ein sauberer Sinus mit 134,2 kHz liegen, die Amplitude notieren. Vorsicht: Am Schwingkreis können über 100 V Spitze-Spitze anliegen, Tastkopf auf 10:1.

### Magnetfeld messen mit einer Feldsonde

Der Leser arbeitet mit dem **magnetischen** Wechselfeld der Antenne. Das elektrische Feld spielt bei 134 kHz keine Rolle. Gemessen wird mit einer kleinen Spule: Das Feld induziert darin eine Wechselspannung, eine Diode richtet sie gleich, das Multimeter zeigt Gleichspannung. Den Wechselspannungsbereich des Multimeters nicht nehmen, er reicht meist nur bis etwa 1 kHz.

```
           BAT85
   ┌───────►|──────┬─────────┬──── Multimeter V= (+)
   │               │         │
 Spule           47 nF     1 MΩ
 50 Wdg.           │         │
 Ø 20 mm           │         │
   └───────────────┴─────────┴──── Multimeter V= (−)
```

- **Spule:** 50 Windungen Kupferlackdraht 0,2–0,3 mm auf einen Kunststoff- oder Holzkern Ø 20 mm (kein Metall), Wicklung schmal, unter 5 mm breit.
- **Gleichrichter:** Schottkydiode (BAT85, BAT43, 1N5817 oder 1N5819), Keramikkondensator 10–100 nF mit mindestens 50 V, 1 MΩ parallel, damit die Anzeige beim Wegnehmen wieder fällt. Zuleitung zum Multimeter verdrillt.
- **Lage:** Sondenachse senkrecht zur Antenne, also wie ein gut liegender Chip. Für Vergleiche immer derselbe Punkt, am besten mittig. Pro Messung nur eine Sache ändern.
- **Umrechnung** (50 Windungen, Ø 20 mm): 13,2 mV je µT Scheitelwert. B ≈ (U + 0,2 V) / 13,2 mV × 1 µT. Die 0,2 V Diodenspannung sind grob, unter etwa 0,2 V zeigt die Sonde kaum etwas. Dann mehr Windungen.

Der absolute Wert ist weniger wichtig als der Vergleich:

- **Einstellungen vergleichen:** Labornetzteil gegen 9-V-Block, mit und ohne zweite Antenne, jede Resonanzeinstellung, Modul 1 gegen Modul 2. Die höchste Spannung zeigt die beste Abstimmung.
- **Verlauf über der Höhe** gegen das Modell, Sonde mittig auf Holz- oder Kunststoffklötzen. Modell für 100 × 100 mm, bezogen auf 5 mm Höhe: 20 mm 0,83 · 40 mm 0,53 · 60 mm 0,31 · 80 mm 0,18 · 100 mm 0,11. Weicht der Verlauf stark ab, liegt Metall in der Nähe oder die Sonde steht schief.
- **Deutung:** Ist das Feld bei beiden Modulen ähnlich und kräftig, die Reichweite aber trotzdem nur wenige Millimeter, liegt es eher am Empfang (Störungen) als am Feld. Zeigt die Sonde mittig auf der Antenne fast nichts, ist das Feld zu schwach (Ansteuerung, Abstimmung, Anschluss).
- Mit **Oszilloskop** die Spule ohne Diode direkt anschließen: Amplitude, Frequenz und bei ausgeschaltetem Modul die Störungen aus der Umgebung.

| Messung (Sonde mittig, 5 mm) | U (V) | B (µT) |
|---|---|---|
| Modul 1, Labornetzteil | | |
| Modul 1, 9-V-Block | | |
| Modul 1, zweite Antenne weit weg | | |
| Modul 2, eigene Antenne | | |

## Kastenfalle: Dauertest Tür

Schritt 12, Dämpfer auf dem Anschlag seit Rev. 25 ([07](07-kastenfalle.md#dämpfer-und-haltbarkeit-der-tür-rev-25)). Soll: Spalt unter der geschlossenen Tür 26,5 mm (Dämpfer 2 mm, Schlitzende 24,5 mm), nie unter 25 mm; Riegel rastet jedes Mal ein; keine Haarlinien.

| Datum | Tür | Auslösungen | Spalt unter der Tür (mm) | Riegel eingerastet | Haarlinien (Ecken, Unterkante, Riegelloch) | Dämpfer | Führung am Anschlag | Bemerkung |
|---|---|---|---|---|---|---|---|---|
| | vorn | 0 | | | | | | Ausgangszustand, Fotos |
| | vorn | 50 | | | | | | |
| | vorn | 100 | | | | | | |
| | vorn | 200 | | | | | | |
| | hinten | 50 | | | | | | von Hand fallen lassen |

## Messprotokoll

Reichweite d_max = größter Abstand mit mindestens 9 von 10 Lesungen, d_ein = erste Lesung bei langsamer Annäherung (Begriffe in [09](09-testbox.md)).

| Datum | Messreihe | Modul | Antenne / Position | Abstand Gitter | Versorgung (U am Modul) | Chip (Größe, Nr.) | Ausrichtung, Versatz | d_ein / d_max / Ergebnis | Bemerkung |
|---|---|---|---|---|---|---|---|---|---|
| 31.10.2026 | – | Testmodul 26 × 26 mm (Typ unbekannt) | Prüfstand, Originalantenne | – | – | keiner | – | Inbetriebnahme: Tischtest-Firmware geflasht, OLED erkannt, Lesefenster 8 s ohne Transponder: 0 Byte vom Modul | Ohne Transponder erwartet. Datenfluss Modul → ESP32 erst mit Transponder prüfbar |
| 31.10.2026 | – | Testmodul 26 × 26 mm (Typ unbekannt) | – | – | – | – | – | TXD-Ruhepegel 4,7 V | Modul an 5 V vom ESP32. Über der Grenze von 3,6 V, daher Teiler 1 kΩ / 2 kΩ (≈ 3,1 V an GPIO 26) |
| 31.10.2026 | – | keins (TXD abgezogen) | – | – | – | Testpaket 999 000000123456 | – | Selbsttest mit Brücke D25–D26: TEST OK, 30 Byte über UART (9600 Baud), 0 Prüfsummenfehler | ESP32-Seite geprüft: GPIO 26, UART, Parser, Display |
| 31.10.2026 | – | – | – | – | – | – | – | Lesefenster öffnete sich bei 2 von 5 Neustarts ohne Tastendruck (nach 1,8 s und 3,4 s) | Ursache offen, vermutet: Störungen auf der Tasterleitung GPIO 27 (schwacher interner Pull-up). Bei den letzten 2 Neustarts nicht mehr aufgetreten |
| 02.11.2026 | – | Testmodul 26 × 26 mm (Typ unbekannt) | Originalantenne 74 × 54 mm | – | – | – | – | Gleichstromwiderstand der Antenne 11 Ω | Spule durchgängig. Vorher kein Messwert, weil der Lack an den Drahtenden isolierte |
| 02.11.2026 | – | Testmodul 26 × 26 mm (Typ unbekannt) | Prüfstand, Originalantenne | – | – | Typ nicht festgehalten | senkrecht zur Antenne (Anweisung) | 2 Lesefenster, 90 s und 60 s: 0 Byte vom Modul | Ob der Chip in beiden Fenstern davorlag, ist nicht bestätigt. Prüfung von J3, D26 und Modulstrom steht aus, Ursache offen |
| 07.11.2026 | – | Modul mit 9-V-Eingang (eins der zwei, Typ unbekannt), 9 V Labornetzteil, ca. 0,15 A | mitgelieferte Antenne 100 × 100 mm, Tischtest | – | – | Glas 1,4 × 8 mm | Achse senkrecht zur Antennenebene, ca. 2 cm innerhalb des Rands | **1–3 mm**, Nummer gelesen | ESP32 per USB. Viel zu gering, siehe [Fehlersuche](#fehlersuche-reichweite-viel-zu-gering). Nicht zur Kalibrierung verwenden. Abgleich mit dem Aufdruck noch offen |
| 07.11.2026 | – | ZC-134 (Bauart WL-134) | Originalantenne 97 × 97 mm, Tischaufbau | ohne Gitter | – | Nummer `901 021000239915`, Bauform nicht notiert | nicht notiert | 20 gültige Lesungen in etwa 4 Minuten, kein Prüfsummenfehler. Abstand nicht gemessen | Paketformat (30 Byte) und 9600 Baud am echten Modul bestätigt. TXD ca. 4,5–4,7 V, hinter dem Teiler 1 kΩ / 2 kΩ ca. 3 V. Das Modul meldet eine Nummer nur einmal je Annäherung |
| 12.11.2026 | – | ZC-134 (Bauart WL-134) | Originalantenne 97 × 97 mm, Tischaufbau | ohne Gitter | – | nicht notiert | nicht notiert | Mit Labornetzteil deutlich geringere Reichweite als mit 9-V-Block. Abstände nicht gemessen | Das Netzteil stört den Empfänger (Typ nicht notiert). Für Messungen nur Batterie oder Akku direkt am Modul verwenden |
| 26.11.2026 | – | Lesen nicht geprüft | Napfstation | – | ESP32 per USB am Mac | keiner | – | Inbetriebnahme: Teststation-Firmware 1.2 geflasht, Speicher (LittleFS) beim ersten Start angelegt. iPhone-App nach 3,5 s per BLE verbunden, Uhr gestellt, Besuche und Sensorbesuche abgefragt, `live` 0 angenommen | NimBLE-Arduino 1.4.2 mit dem iPhone bestätigt. VL53L0X zuerst nicht gefunden: SDA und SCL vertauscht (I²C-Scan: 0x29 nur mit SDA an GPIO 22, SCL an GPIO 21). Nach dem Tauschen erkannt, Modell-ID 0xEE, 10 Hz, 0 I²C-Fehler. Werte am Schreibtisch dauernd 18–25 mm, Ursache offen (etwas vor dem Sensor oder Schutzfolie). Aufbau 0 (nicht gesetzt, Tab Aufbau ausgeblendet) |
| 26.11.2026 | – | ZC-134 (Bauart WL-134), Napfstation, Variante A | Originalantenne 97 × 97 mm flach im Sockel | ohne Gitter | NP-F750 laut Aufbau, U nicht gemessen; ESP32 per USB am Mac | Testchip `901 021000239915` | senkrecht über der Antennenmitte, ca. 2–3 cm über dem Sockel | Modul liest (blaue LED bei jedem Hinhalten), zuerst aber **kein Byte an GPIO 26** (Mithörer: keine Flanken). Gegen GND des ESP32: TXD 3,27 V, GPIO 26 3,25 V (Soll TXD ca. 4,5 V). Nach einer Änderung an der Verkabelung saubere 30-Byte-Pakete bei jedem Hinhalten, Nummer bis in die App | Abstand nicht gemessen. Was geändert wurde, ist nicht notiert; vermutet war eine fehlende gemeinsame Masse. Die einzige frühere Lesung (999 000000123456) kam vom Selbsttest, der über GPIO 25 → R6 läuft und das Modul nicht braucht |
| 02.12.2026 | – | Reader des Entwicklers (Typ noch nachtragen) | gekaufte Rahmenantenne, innen frei 35,5 × 36 cm, 2 mm dick | ohne Gitter | nicht notiert | nicht notiert | nicht notiert | **Reader funktioniert** (Angabe des Entwicklers) | Nach den Tests des Entwicklers liest die Spule am Eingang viel besser als die übrigen Antennen, sie wird ab Rev. 23 im Stirnbrett der Kastenfalle eingebaut ([07](07-kastenfalle.md#eingangsspule-im-stirnbrett-rev-23)). Reichweite, Versorgung, Chip und Messart nachtragen (Schritt 23) |
| 04.12.2026 | – | Reader des Entwicklers (Typ noch nachtragen) | gekaufte Rahmenantenne, senkrecht, Katze läuft hindurch (Aufbau vermutlich die Spulenhalterung mit Leitwänden, nachtragen) | ohne Gitter | nicht notiert | Chip der Katze | Katze läuft kurz durch die Spule | **Nicht immer gelesen** (Angabe des Entwicklers, Zahl der Durchgänge nicht notiert) | Ein kurzer Durchgang reicht nicht sicher. Folge: Antenne an den Futternapf, die Katze frisst dort einige Sekunden, die Lichtschranken erkennen sie beim Hereinlaufen (CAD Rev. 28, [07](07-kastenfalle.md#napfspule-am-futternapf-rev-28)). Modell: beim Durchlaufen 0–19 Telegramme je nach Chip, Tempo und Kopfhaltung, am Napf ca. 98 in 3 s (`sim/napfspule.py`) |
| bis 20.11.2026 | – | ZC-134 (Bauart WL-134) | Originalantenne 97 × 97 mm (hohle Drahtspule, außen 100, innen 97, 1,8 mm dick) | ohne Gitter | nicht notiert (Batterie) | nicht notiert | nicht notiert | **ca. 15 cm** (Angabe 20.11.2026, Messart nicht notiert) | Noch nicht zur Kalibrierung: Chipgröße, Batterie und ob d_max oder d_ein fehlen. Für die Teststation vorläufig `python3 sim/teststation.py --reichweite 15` ([11](11-teststation-napf.md)) |
| | | | | | | | | | |

## Laser: Materialtest für die Teststation

Diodenlaser des Entwicklers (LASER TREE 4 W, Repo `engraver`), roher Spanplatten-Rest 25 mm, Datei `cad/Teststation/gcode/1_materialtest.nc`, Air Assist und Absaugung an. Werte stehen in `cad/Teststation/laser.py`.

| Datum | Einstellung | Ergebnis | Bemerkung |
|---|---|---|---|
| 20.11.2026 | Raster 300/600/1200 mm/min × 60/80/100 %, je 1 Durchgang | **600 mm/min bei 100 % am besten** (Angabe des Entwicklers) | 300 mm/min verkohlt stark (dicke Kohlekruste, Foto), 1200 mm/min trägt wenig ab |
| 20.11.2026 | 600 mm/min, 100 %, 1 Durchgang | **0,8 mm tief** | wird `TIEFE_JE_DURCHGANG` und Stufenhöhe der Treppe |
| 20.11.2026 | 600 mm/min, 100 %, 2/4/6 Durchgänge, Fokus je Durchgang tiefer | Absenken über Z funktioniert (Angabe des Entwicklers) | Einzelwerte nicht notiert |
| offen | Breite eines Feldes (Soll 4,0 mm) | – | ergibt `KERF` für die flache Nut (Breite − 4,0 + 0,15), bis dahin Startwert 0,15 mm |
| 20.11.2026 | Passprobe Grube 1 (Stand mit 4-mm-Schacht): 25 Durchgänge, 600 mm/min, 100 %, Fokus je Durchgang 0,8 mm tiefer, Bahnen über 3,85 mm Breite | **Schacht 4,5 mm breit, nur 10 mm tief** (Soll 20 mm) | Breite ergibt `KERF_GRUBE` = 0,65 mm. Tiefe: Der Fokus lief dem Grund davon (Soll 0,8 mm je Durchgang, im Mittel 0,4 mm abgetragen). Neu: Fokus je Durchgang nur 0,5 mm tiefer (`GRUBE_STUFE`), 40 Durchgänge, Pause alle 10. Schacht 2 mm (Vorgabe: 1,8–2 mm reichen) |
| 20.11.2026 | Eckradius der Spule (97er-Antenne), außen | **5 mm** | wie angenommen, `SPULE_ECKRADIUS` |
| offen | Passprobe mit Fräsnut (6 mm, 20 mm tief) und gelaserten Stufen, 0,5 mm je Durchgang: Tiefe der tiefsten Stufe nach 10/20/30 Durchgängen, Spule bis auf den Grund? | – | Tiefe der Fräsnut in `GRUBE_TIEFE_GEMESSEN` (`laser.py`), dann Fusion-Skript neu |

## Napfstation: Passprobe

Ausschnitte aus `cad/Napfstation/Napfstation.py` mit `PASSPROBE = True` ([12](12-napfstation.md#passprobe)). Startwerte: `SCHIEBER_SPIEL` 0,5, `SENSOR_SPIEL` 0,25 je Seite, `SENSOR_SCHLITZ_SPIEL` 0,4, `SCHWALBE_SPIEL` 0,2 je Flanke, `ANT_DECKEL_PRESS` 0,15.

| Datum | Teil | Ergebnis | neuer Wert im Skript |
|---|---|---|---|
| 25.11.2026 | Führung (Schlitz 2,5 mm), Streifen 1,8 / 2,0 / 2,2 mm | 2,0 mm (echte Dicke des Schiebers) wackelt leicht, 2,2 mm geht leicht | `SCHIEBER_SPIEL` 0,5 → **0,4** (Schlitz 2,4 mm, Rev. 13). Zwischen beiden, mit Reserve für den 108 mm langen Schieber |
| 25.11.2026 | Sensorschacht mit HW-843 | passt | bleibt (`SENSOR_SPIEL` 0,25, `SENSOR_SCHLITZ_SPIEL` 0,4) |
| 25.11.2026 | Schwalbenschwanz | passt | bleibt (`SCHWALBE_SPIEL` 0,2) |
| 25.11.2026 | Antennendeckel | passt | bleibt (`ANT_DECKEL_PRESS` 0,15) |
| 25.11.2026 | Box gedruckt (Rev. 13), echter Schieber 108 mm in den Führungen | gleitet gut | `SCHIEBER_SPIEL` 0,4 bestätigt |
| 25.11.2026 | Sockel und Antennendeckel (Rev. 13) mit der echten Antenne | Antenne geht nicht ganz in die Nut (0,2 mm Spiel je Seite, 0,3 mm Luft), der Antennendeckel nicht bündig hinein, die Unterseite ist nicht glatt | Rev. 14: `NUT_SPIEL` 0,2 → **1,5**, `NUT_LUFT` 0,3 → **1,0** (Nut 4,5 × 2,8 mm), Sammelkanal 6 mm breit, Kanal 2,8 mm tief. Zu viel Spiel stört beim Test nicht, in der Falle füllt Silikon die Lücke (Vorgabe). Sockel und Deckel neu drucken |
| 26.11.2026 | Sockel und Antennendeckel (Rev. 14) mit der echten Antenne | Antenne passt | `NUT_SPIEL` 1,5 und `NUT_LUFT` 1,0 bestätigt |
| 26.11.2026 | Antennenzuleitung (100 mm) beim Zusammenbau | reicht ohne Zug bis an die Anschlüsse des Lesemoduls | bleibt (`ANTENNE_ZULEITUNG` 100, Rechnung ca. 91 mm bestätigt) |
| 26.11.2026 | Runde Antenne und zweites Lesemodul (FK-134H) gemessen | Ring außen Ø 131, innen Ø 129 mm, Zuleitung 110 mm, Modul 45 × 20 × 4 mm | `RUND_AUSSEN` 131, `RUND_INNEN` 129, `RUND_ZULEITUNG` 110, `MODUL_RUND` (Rev. 17) |
| 26.11.2026 | FK-134H mit runder Antenne, erster Test **ohne den 2,2-nF-Schwingkreiskondensator** (noch nicht eingelötet) | Reichweite **ca. 40 mm** (Händler: 11 cm mit 2 × 12-mm-Glaschip an 9 V) | ohne den 2,2 nF ist der Kreis nicht abgestimmt, der Wert zählt nicht. Danach 2,2 nF (Pin 2 nach GND) und 10 Ω vor Pin 9 eingelötet, Messung folgt. Strom, Chip und Versorgung nachtragen |
| 26.11.2026 | FK-134H nach Einbau von 2,2 nF (Pin 2–8), 10 Ω vor Pin 9 und 1000 µF an Pin 9/8 | erst eine winzige Lötbrücke zwischen Pin 8 und 9: der 10-Ω-Widerstand brannte ab, Modul blieb heil. Nach Beseitigen der Brücke und neuem Widerstand Reichweite weiter **ca. 40 mm** | Ursache offen: Lage des Kondensators, Abstimmung (Induktivität der Antenne unbekannt), Versorgung, Chip und Messart, Umgebung. Strom mit und ohne 2,2 nF, Chip und Versorgung nachtragen; Vergleich mit ZC-134 und 97er bei gleichem Chip |
| 27.11.2026 | FK-134H, Reichweite je nach Abstand zum PC | weiter weg vom PC liest es besser (Wert noch nachtragen) | Störungen vom Rechner und Monitor, Reichweite nur fern von PC und Netzteilen messen |
| 27.11.2026 | FK-134H mit runder Antenne, Freifeld-Reichweite (Angabe des Entwicklers) | **ca. 11 cm** | so viel wie die Händlerangabe (11 cm, 2 × 12-mm-Glaschip, 9 V). Chip, Versorgung, Trimmerstellung und Messart noch nachtragen. Laut Modell (`sim/teststation.py`, Teil 5–7) liest die runde Antenne damit flach 1 %, als Ring um den Napf (30°) 27 %, im Keil vor dem Napf (Rev. 23, 30°) 33 %, im Keil mit Napf im Ring (Rev. 24, 30°) 4 % ([12](12-napfstation.md#keil-mit-napf-im-ring-rev-24)) |
| 23.12.2026 | FK-134H mit neuer Antennenform, Trimmer bis 120 pF parallel zum 2,2 nF (Pin 2 nach Pin 8) eingelötet und abgeglichen (Angabe des Entwicklers) | Modul funktioniert mit der neuen Antenne **viel besser** (schon ohne Trimmer), der Abgleich hat funktioniert | Werte nachtragen: Antenne (Maße, Induktivität), Strom an Pin 9 und Reichweite vor und nach dem Abgleich, Chip, Versorgung. Das FK-134H ist jetzt der Leser im Vortest (Schritt 30) |
| 24.12.2026 | Induktivität der jetzigen Antenne am FK-134H (Angabe des Entwicklers) | **ca. 585 µH** | Am FK-134H passt das (590 µH laut Händler, der Trimmer reicht). Auf der Steuerplatine lägen damit laut Rechnung ca. 130 kHz an (Kabel LiYY 0,92 m mit ca. 110 pF nach LAPP-Datenblatt, dazu 15 pF geschätzt): C26 (220 pF) auslöten und ca. 47–56 pF in C30 setzen, endgültiger Wert nach der Frequenz an TP6. Nachtragen: Maße, Windungen, Widerstand, Messfrequenz, mit oder ohne Zuleitung gemessen, Kapazität des Kabels |
| 27.11.2026 | Sockel_rund (Rev. 17) mit der runden Antenne gedruckt | Antenne passt nicht ganz hinein: ca. 2–3 mm breiter als die Ringnut (Ø 126–134), der Antennendeckel staucht sie | Rev. 18: `RUND_SPIEL_AUSSEN` 5,5, `RUND_SPIEL_INNEN` 2,5 mm, Nut Ø 124–142, Sockel 176 × 162 mm, Antennendeckel Ø 148 / 118. Beide neu drucken |
| 27.11.2026 | NP-F-Akkuplatte gemessen (für die Befestigung an der Rückwand) | 92 × 52 × 23 mm ohne Akku, mit NP-F750 71 mm dick, M6-Innengewinde mittig | Rev. 19: `AKKUPLATTE` (92, 52, 23), `AKKU_STAPEL` 71, Loch Ø 6,8 in der Rückwand, Box innen 110 statt 86 mm tief ([12](12-napfstation.md#akkuplatte-an-der-rückwand-rev-19)) |
| 27.11.2026 | Napfstation am eigenen Kater (zwei Fotos des Entwicklers), runde Antenne flach unter dem Napf | Chip wird **nicht gelesen**. Auf den Fotos steckt nur der Kopf zwischen den Seitenwänden, der Kater kauert davor, Nacken und Schulter (dort sitzt der Chip) bleiben vor den Wänden und hoch über der Antenne | so wie im Modell (flach bei 11 cm ca. 1 %). Eine senkrechte Antenne als Tor vor dem Napf (Ringebene 2–3 cm vor dem Napfrand, Mitte ca. 9 cm über dem Napfboden, Achse in Laufrichtung) läse im Modell bei 11 cm ca. 93–99 %, Keil (Rev. 24) 4 %, Ring um den Napf (Rev. 20) 27 %. Erst als Provisorium testen (Antenne mit Pappe senkrecht vor den Napf). Noch prüfen: liest das Modul den Chip des Katers direkt am Nacken, Reichweite im fertigen Aufbau mit der Akkuplatte daneben, Napf aus Kunststoff oder Keramik, Trimmer nach dem Einbau nachgestimmt (Antenne im Sockel Rev. 17 gestaucht) |
| offen | Akkuplatte an der Rückwand (Rev. 19): Tiefe des M6-Gewindes, Lage der Ausgänge und Länge der Stecker, Weg des Akkus beim Abnehmen, Platz hinter dem VL53L0X (geschätzt 30 mm) | – | Schraubenlänge wählen (M6 × 10 geht ca. 6 mm ins Gewinde), bei Bedarf `AKKUPLATTE_Y`, `AKKU_ABNEHMEN`, `SENSOR_KABEL` ändern, dann Box und Deckel drucken |
| offen | Tor vor dem Napf (Rev. 25): Pappring mit Loch Ø 118 mm (Mitte 95 mm über dem Boden) vor den Napf, frisst der Kater durch die Öffnung? Danach die Antenne provisorisch senkrecht dort, Reichweite mit dem Testchip vor dem Tor | – | passt die Höhe nicht: `TOR_MITTE_Z` ändern; dann `Sockel_tor` und `Antennendeckel_tor` drucken ([12](12-napfstation.md#tor-vor-dem-napf-rev-25)) |
| offen | 97er in der linken Seitenwand (Rev. 26): zuerst die Freifeld-Reichweite der 97er mit dem Testchip (2 × 12 mm, längs zur Achse, 8 oder 9 V, fern vom PC), Messart notieren. Nach dem Einbau die Reichweite im Gang: Testchip längs, 3 und 6 cm neben der Wand, auf Höhe der vorderen Spulenkante und 3 cm davor | – | Modell (`sim/teststation.py`, Teil 9): bei 15 cm 56 % von vorn, mit dem Chip links im Nacken fast immer; bei 11 cm 24 / 82 %. Flach bei 15 cm 41 / 32 % ([12](12-napfstation.md#antenne-in-der-seitenwand-rev-26)) |
| offen | Runde Antenne in der zweiten linken Seitenwand (Rev. 27, zum Tauschen gegen die 97er-Wand): FK-134H mit C1, Trimmer und Elko in der Tasche, Trimmer in der Wand auf größten Modulstrom (Strom notieren). Reichweite im Gang wie bei der 97er-Wand: Testchip längs, 3 und 6 cm neben der Wand, auf Höhe der vorderen Kante des Rings und 3 cm davor. Dicke des Rings messen (`RUND_DICKE`). Dann je einige Tage runde und 97er-Wand, derselbe flache Sockel mit leerer Nut, Zeitpunkt jedes Tauschs notieren | – | Modell (`sim/teststation.py`, Teil 10) mit den gemessenen 11 cm: 24 / 88 % (Nacken irgendwo / Chip links), die 97er in der Wand bei 11 cm 24 / 82 %, bei 15 cm 56 / 100 %. In der rechten Wand 0 % mit dem Chip links ([12](12-napfstation.md#runde-antenne-in-der-seitenwand-rev-27)) |
| offen | Runde Antenne: Dicke des Rings, Modulstrom nach dem Abgleich, Messbedingungen der 11 cm (Chip, Versorgung) | – | `RUND_DICKE` eintragen, Reichweite mit der 97er vergleichen, erst dann Sockel_rund drucken |
| offen | Sockel_geneigt (Rev. 15) mit der echten Antenne: Schrägschlitz (3,0 mm, vorn 1,5 mm Spiel), Spule unten auf dem Boden, Zuleitung (ca. 96 mm nötig) | – | klemmt die Spule: `SCHLITZ_SPIEL` erhöhen; reicht die Zuleitung nicht: Modul in der Box weiter nach vorn oder verlängern ([12](12-napfstation.md#antennenzuleitung)) |

## Messstativ: Passprobe und Höhe messen

[`cad/Messstativ`](../cad/README.md#messstativ) (Rev. 1, 24.12.2026) hält eine geschlossene Chipdose in ablesbarer Höhe, für jede Messung mit einem Testchip (z. B. Schritt 2 und 23).

**Passprobe** nach dem Druck. Am wichtigsten ist die Skala gegen ein Lineal: Gedrucktes PETG schrumpft etwas, 1 mm Abweichung auf 200 mm ist möglich. Nach einer Änderung der Werte in `Messstativ.py` `messstativ_3mf.py` neu laufen lassen und nur das betroffene Teil neu drucken.

| Datum | Prüfung | Soll | Ergebnis | Wenn nicht: Wert im Skript |
|---|---|---|---|---|
| | Säule im Fuß | geht mit Handkraft bis zum Tisch, wackelt nicht | | `KLEMM_PRESS` (0,10) |
| | Skala gegen Lineal, vom Tisch bis zur Mitte des Strichs bei 20 / 100 / 200 | 20 / 100 / 200 mm | | nichts drucken, Faktor notieren |
| | Schieber | gleitet von Hand, bleibt mit Dose überall stehen, Arm hängt nicht durch | | `FEDER_VOR` (0,9) |
| | Halter auf dem Zapfen, 0° / 30° / 90° | rastet, sitzt ohne Spiel, geht von Hand ab | | `TASCHE_SW` (11,8) |
| | Dose 2x12 und 1,4x8 im Halter | geht bis zum Anschlag, klappert nicht, Deckel bleibt zu, an der Öse wieder heraus | | `BLATT_VOR` (0,6), `KANAL_SPIEL` (0,2) |
| | Höhe des Kreuzes gegen die Ablesung bei 100 mm | 100 mm | | melden |

**Höhe messen:** Leser nur aus dem Akku, kein Metall im Umkreis von 50 cm, die zweite Dose mindestens 1 m entfernt.

- **Reichweite über einer flach liegenden Antenne:** Halter auf **90°**, geschlossenes Ende unten (Chip senkrecht = längs zur Antennenachse). Waagerecht liest ihn über der Mitte keine Antenne (Feld längs zum Chip null). Kreuz über die Antennenmitte stellen; bei der Napfspule steht das Stativ innen im Rahmen. Schieber ganz nach oben, dann langsam nach unten bis zur ersten Lesung (d_ein, dreimal). Danach in 2-mm-Schritten je 10 Versuche, größte Höhe mit mindestens 9 von 10 Lesungen = d_max. Dazwischen den Chip aus dem Feld nehmen (Schieber nach oben), manche Module melden eine Nummer nur einmal je Annäherung.
- **Abstand** = abgelesene Höhe minus Höhe der Antennenebene über dem Tisch (Mitte der Wicklung, liegende Napfspule 8,7 mm). Reicht es über 200 mm hinaus, das Stativ auf einen Klotz stellen und dessen Höhe dazurechnen.
- **Höhe in der stehenden Napfspule** (Falle oder Teststand): Halter auf **0°**, der Arm zeigt längs durch den Ring. Höhen 6, 10 und 14 cm wie in Schritt 23, dazu einmal 30° geneigt. Die Chipmitte liegt 80 mm vor der Vorderkante des Fußes (Pfeil und Kerbe).
- Ergebnis ins [Messprotokoll](#messprotokoll), mit Winkel des Halters und Höhe der Antennenebene.

## Spulenhalterung: Passprobe

Gedruckte Teile aus `cad/Spulenhalterung/Spulenhalterung.py` mit der fertig gewickelten Rechteckspule ([cad/README](../cad/README.md#spulenhalterung)).

| Datum | Teil | Ergebnis | neuer Wert im Skript |
|---|---|---|---|
| 02.12.2026 | Rahmen und Deckel (Rev. 3) mit der eingelegten Spule | Breite passt, in der Höhe wird die Spule im Rahmen **zusammengedrückt**. Die Nut muss ca. 1,2 cm höher sein (Angabe des Entwicklers, Spule nicht nachgemessen) | Rev. 5: `OBEN_LAENGER` 12 mm. Nur die oberen Teile werden länger: Rahmen_A_oben, Rahmen_B_oben, Deckel_A_oben, Deckel_B_oben neu drucken. Die unteren Rahmen_A, Rahmen_B, Deckel_A, Deckel_B, Standfüße, Keile und Riegel bleiben. Nut außen 364 × 366 statt 364 × 354 mm |
| offen | Spule außen nachmessen (Breite und Höhe), vor dem Druck der oberen Teile | – | Nut außen 366 mm hoch: mit 2 mm Spiel je Seite für ca. 362 mm Spule. Ist die Spule höher, `OBEN_LAENGER` entsprechend vergrößern |

## Spulenhalterung: ausgeschalteter Hubmagnet

Schritt 24, seit Rev. 28 für die Falle kaum noch nötig (der Magnet sitzt 54 cm vor der Napfspule). Reader, Akku, Testchip und Magnet (Typ, Maße) in die erste Zeile. Abstand = Magnetmitte bis Spulenebene, Höhe = Magnetmitte unter der Mitte des oberen Schenkels. d_ein als Mittel aus drei Annäherungen.

| Datum | Lage | Abstand / Höhe | Anschlüsse | Stahlstift | d_ein Mitte (cm) | d_ein 10 cm über unten (cm) | d_max (cm) | Strom Reader (mA) | L (µH) | Q bzw. ESR | Bemerkung |
|---|---|---|---|---|---|---|---|---|---|---|---|
| offen | ohne Magnet (Bezug) | – | – | – | | | | | | | |
| offen | P1 | 3 cm / 86 mm | offen | nein | | | – | | | | |
| offen | P1 | 3 cm / 86 mm | Diode SS34 | nein | | | | | | | |
| offen | P1 | 3 cm / 86 mm | Diode SS34 | ja | | | – | | | | |
| offen | Spulenebene | 0 / 86 mm | Diode SS34 | nein | | | – | | | | |
| offen | hinten | 10 cm / 86 mm | Diode SS34 | nein | | | – | | | | |
| offen | hinten | 20 cm / 86 mm | Diode SS34 | nein | | | – | | | | |
| offen | hinten | 30 cm / 86 mm | Diode SS34 | nein | | | – | | | | |
| offen | ohne Magnet (Kontrolle) | – | – | – | | | | | | | |

## Kastenfalle: Passprobe Wickelrahmen

Rev. 32: Der Wickelrahmen besteht aus zwei Lagen, verbunden durch eine Feder 0,6 × 0,4 mm (vordere Lage) in einer Nut 0,9 × 0,6 mm (hintere Lage), Spiel 0,15 mm je Seite ([07](07-kastenfalle.md#zwei-lagen-versetzte-stöße-rev-32)). Seit Rev. 35 liegt die hintere Lage an den Seitenschenkeln und am Steg mit 0,2 mm Klebespalt an einer Klebezunge der vorderen ([07](07-kastenfalle.md#klebezunge-rev-35)). Seit Rev. 36 ist der Rahmen überall 17,4 mm stark und steckt in 18 mm breiten Spulennuten, an den Seitenschenkeln sitzt vorn eine Rippe ([07](07-kastenfalle.md#steifer-wickelrahmen-rev-36)). Seit Rev. 37 halten Schwalbenschwänze an allen Stößen und 10 Steckstifte zwischen den Lagen den Rahmen zusammen, verklebt wird zusätzlich ([07](07-kastenfalle.md#steckverbindungen-rev-37)). Seit Rev. 38 sind die Stöße oben und unten mit je einer Senkschraube M3 × 16 und Mutter aus Polyamid verschraubt, die Stöße der hinteren Lage liegen dort 57 mm neben denen der vorderen ([07](07-kastenfalle.md#verschraubte-stöße-oben-und-unten-rev-38)). Seit Rev. 39 für Senkschrauben M3 × 12: Der Kopf sitzt 4,2 mm tief in einer Bohrung Ø 6 ([07](07-kastenfalle.md#senkschrauben-m3--12-rev-39)). Seit Rev. 42 ist der Rahmen auch an den Seiten verschraubt: je Seitenschenkel eine M3 × 12 durch beide Rippen und einen gedruckten Klotz über dem Abdeckstreifen ([07](07-kastenfalle.md#gefräste-nut-birke-multiplex-und-schrauben-an-den-seiten-rev-42)). Vor dem großen Druck in Bambu Studio je ein Stück von ca. 30 mm am Stoß einer vorderen und einer hinteren Ecke abschneiden und drucken, aus dem Seitenschenkel, damit Zunge und Rippe dabei sind. Seit Rev. 37 dazu die vier unteren Ecken um den unteren Stoß, seit Rev. 38 so: `vorn_unten_links` 60 mm links der Mitte abschneiden (Zapfen, Stiftlöcher, Loch mit Senkung), `vorn_unten_rechts` 25 mm rechts, `hinten_unten_rechts` 25 mm rechts (Stiftlöcher, Tasche der Mutter, Aufnahme bei 51 bis 57 mm links), `hinten_unten_links` 80 mm links (Zapfen; Maße von der Tür aus gesehen), dazu drei Steckstifte, eine Senkschraube M3 × 12 (seit Rev. 39, vorher M3 × 16) und eine Mutter aus Polyamid (Rev. 37: 40, 20, 20 und 60 mm).

| Datum | Teil | Ergebnis | neuer Wert im Skript |
|---|---|---|---|
| 11.12.2026 | Wickelrahmen Rev. 35 (Angabe des Entwicklers) | „sehr wackelig“ | Rev. 36: Laut `sim/wickelrahmen.py` waren die vier Ecken in den 6-mm-Spulennuten ein offenes C (5,4 × 5,5 mm, Drillsteifigkeit ca. 8 mm⁴) und wirkten wie Gelenke. Spulennuten 18 statt 6 mm (`bn_b`, drei Gänge mit `bn_fraeser` 6), Rahmen überall 17,4 mm, Rippe 10 mm an den Seitenschenkeln (`sr_rippe`). Laut Modell gegen Verdrehen ca. 17-mal, gegen Kippen ca. 38-mal, in der Ebene ca. 6-mal so steif. Nicht gemessen |
| 14.12.2026 | Wickelrahmen Rev. 36 (Angabe des Entwicklers) | „Das eigentliche Wickeln klappt gut, aber die Antenne bleibt nicht stabil auf Dauer.“ | Rev. 37 (Wunsch des Entwicklers: Steckverbindungen und zusätzlich verkleben): Schwalbenschwänze an allen acht Stößen (`sr_sw_*`, Spiel 0,15), 10 Steckstifte Ø 5 × 8 zwischen den Lagen (`sr_stift_*`, Loch 5,3), Steg so tief wie die Füllstücke (`sr_sz0`), Rippe auch hinten (`sr_rx2`), hintere Lage mit der Rückseite auf dem Bett. Laut Modell gegen Verdrehen ca. 1,4-mal so steif wie Rev. 36. Nicht gemessen; was genau nachgegeben hat (Klebestellen, Rahmen, Verguss), ist offen |
| 16.12.2026 | Wickelrahmen Rev. 37 (Angabe des Entwicklers) | „Jetzt ist die Verbindung an den Seiten stabil, aber oben und unten ist es sehr wackelig, weil es nur seitlich einen Abstandshalter gibt, aber nicht oben und unten.“ | Rev. 38: Die linke und die rechte Hälfte hängen nur oben und unten zusammen, die Schwalbenschwänze lassen sich in Richtung der Spulenachse schieben, in der Überlappung der Lagen saß nur ein Stift (Drehpunkt). Je Stoß oben und unten eine Senkschraube M3 × 16 DIN 963 mit Mutter DIN 934 aus Polyamid zwischen zwei Stiften (`sr_schr_*`, `sr_senk_d`, `sr_mu_*`), Stöße der hinteren Lage dort 57 statt 30 mm daneben (`sr_versatz_ou`), oben hinten der Schwalbenschwanz umgedreht, `Bohrlehre_Wickelrahmen` für schon gedruckte vordere Ecken. Neu drucken nur die vier hinteren Ecken. Nicht gemessen |
| 16.12.2026 | Schrauben für den Wickelrahmen (Angabe des Entwicklers) | „ich habe m3x12 da. Reicht das oder muss ich längere bestellen?“ Mit Rev. 38 nicht: Die Spitze endete 1,2 mm vor der Mutter. | Rev. 39 (auf Rückfrage gewählt: Senkkopf, Modell anpassen): Bohrung Ø 6 vor der Senkung, Kopf 4,2 statt 0,2 mm unter der Vorderseite (`sr_kopf_x` aus `sr_schr_l` 12 und `sr_schr_ueber` 0,4), Spitze weiter 0,4 mm über die Mutter; Schrauben 0,5 mm zum Kanal hin (`sr_schr_dz`), dünnste Wand oben 2,0 mm. Alle acht Ecken neu drucken (war ohnehin geplant). Nicht gemessen |
| 17.12.2026 | Wickelrahmen der Falle (Vorgabe des Entwicklers) | „Der Wickelrahmen muss 23 mm breiter werden.“ Die Falle bleibt 25 cm hoch, die Polycarbonatplatten sind bestellt („mach den Rahmen tiefer“). | Rev. 41: `sr_breiter` 23 mm, Seitenschenkel je Seite 11,5 mm weiter außen, Stöße oben und unten 11,5 mm neben der Mitte, Füllstück außen zwischen Seitenwandnut und Seitenschenkel, Spulennuten je Seite 11,5 mm länger (Fräsermitte bis 12 mm vor der Außenkante), Wickelbrett 363 × 231 mm, Startwert weiter 23 Windungen ([07](07-kastenfalle.md#breiterer-wickelrahmen-rev-41)) |
| 18.12.2026 | Seitenwandnuten im gefrästen Boden (Fotos des Entwicklers, mit Lineal abgelesen) | ca. 16,7 bis 16,8 mm (nahe Nutkante) bis 23,6 mm (ferne Nutkante) von der Längskante statt 30 bis 36 mm im Modell; Brett laut Aufkleber Birke 18 × 822 × 400. Der Rahmen aus Rev. 41 hätte je Seite 1,5 bis 2 mm in der Seitenwand gelegen. Spulennut noch nicht gefräst. | Rev. 42: `nut_y0`/`nut_y1` 177/183 (`innen_b` 356), `nut_tol` 1, `span_d` 18, `innen_h` 249, `sr_breiter` 0 (Drahtmitte 375 × 254,5), Spulennut bis 9,5 mm vor der Außenkante, dazu Seitenschrauben mit Klotz ([07](07-kastenfalle.md#gefräste-nut-birke-multiplex-und-schrauben-an-den-seiten-rev-42)). Mit dem Messschieber nachmessen: Schritt 34 |
| offen | Rev. 42, Seitenschraube: ein Stück Seitenschenkel um die Schraube aus `vorn_oben_links` (z 110 bis 150 mm) und `hinten_unten_links` abschneiden, dazu ein Klotz, ein Stück Abdeckstreifen, Schraube M3 × 12 und Mutter: Mutter in die Tasche der hinteren Rippe, Streifen in den Kanal, Klotz darüber zwischen die Rippen schieben, Schraube von vorn durch, handfest; Klotz klemmt? Wackelt er? Kopf ca. 4,2 mm unter der Vorderseite? | – | Klotz klemmt zwischen den Rippen: `sr_klotz_spiel` (0,1) erhöhen, wackelt deutlich: verringern; drückt auf den Streifen: `sr_klotz_luft` (0,2) erhöhen; Loch im Klotz trifft nicht: `sr_klotz_l` und Lage nachmessen, Ergebnis hier eintragen |
| offen | Abdeckung Lichtschranke Rev. 43 (Schritt 35): Kragen in der Fassung (leicht, stramm, zu eng), Spitze am Anschlag, Linse mittig, Kabelpaar durch den Kanal, nach dem Silikon lichtdicht (IR-Fernbedienung von hinten); Rev. 42 ließ das Bauteil gar nicht hinein (Rückwand geschlossen) | – | `lsh_spiel` (0,4 mm, Fassung Ø 6,2), `lsh_kabel` (4 mm) |
| offen | Rahmenstützen (19.12.2026, für das Epoxid über der Wicklung, [07](07-kastenfalle.md#wicklung-mit-epoxid-überziehen-variante-19122026), [`druck/Rahmenstuetzen.3mf`](../cad/Kastenfalle/druck/Rahmenstuetzen.3mf)): fertig gewickelten Rahmen samt Wickelbrett hochkant in die zwei Stützen stellen, Mitte jeder Stütze 80 mm neben der Mitte der Seite, nacheinander auf alle vier Seiten. Steht er ohne Wackeln? Liegen beide Kanalwände (an den Seiten die Rippen) auf? Bleibt der Kanal über dem Freistich frei? Berühren die Wände das Wickelbrett nicht? Kommen die Spulenenden am rechten Schenkel frei vorbei? | – | Schlitz zu eng: `SPIEL` (0,4) erhöhen, wackelt deutlich: verringern; Wände stoßen ans Brett: `WAND` (12) verringern; danach `python3 cad/Kastenfalle/rahmenstuetzen_3mf.py` neu |
| offen | Rev. 37, untere Ecken am unteren Stoß abgeschnitten (siehe oben) und drei Stifte: Zapfen von oben in die Aufnahme setzen (vorn und hinten), Stifte in die Löcher, beide Lagen aufeinander; geht es ohne Kraft, wackelt der Zapfen? Feder in der Nut neben der Aufnahme | – | Schwalbenschwanz klemmt: `sr_sw_spiel` (0,15) erhöhen, wackelt deutlich: verringern; Stift klemmt: `sr_stift_spiel` (0,15) erhöhen, fällt heraus: verringern (Epoxid füllt bis ca. 0,3 mm) |
| offen | Rev. 38/39, untere Ecken wie oben abgeschnitten, Senkschraube M3 × 12 und Mutter: Mutter in die Tasche, beide Lagen mit Stiften aufeinander, Schraube von vorn durch, handfest; Tiefe des Kopfs messen (Soll ca. 4,2 mm unter der Vorderseite), Länge der Schraube nachmessen (Soll 12,0 mit Kopf) | – | Mutter klemmt in der Tasche: `sr_mu_s` (5,8) erhöhen, fällt heraus: Krepp genügt; Schraube geht nicht durch die Brückenschichten: mit 3,5 mm nachbohren, bei mehr als einer Stelle `sr_schr_loch` (3,5) erhöhen; Kopf geht nicht in die Bohrung: `sr_senk_d` (6) erhöhen; Spitze greift nicht ganz durch die Mutter (Schraube kürzer als 12): `sr_schr_ueber` (0,4) erhöhen, der Kopf sitzt dann tiefer; Spitze steht über die Rückseite: `sr_schr_ueber` verringern; Schraubendreher passt nicht in die Bohrung Ø 6: schlanken Schaft nehmen, keinen Bithalter; verschraubt wackelt es noch: Spiel der Stifte prüfen |
| offen | Rev. 38/39, `Bohrlehre_Wickelrahmen` auf einer vorderen Ecke aus Rev. 37 (nur wenn sie nicht neu gedruckt wird): Zapfen in die Stiftlöcher bei 15 und 45 mm, Loch 3,5 bohren, seit Rev. 39 von vorn Ø 6 × 4 aufbohren, Senkung von Hand | – | Die Zapfen sind so dick wie die Stifte (Ø `sr_stift_d` 5, Loch 5,3): klemmen sie, leicht abschleifen, statt die Löcher aufzubohren; Loch trifft die Tasche der hinteren Ecke nicht: Lehre und Stiftlöcher nachmessen, Ergebnis hier eintragen |
| offen | Stück vordere und hintere Lage (PETG oder ASA, ohne Stützen): Feder in die Nut stecken, Kanalbreite (Soll 3,0 mm) und Kanaltiefe (Soll 4,0 mm vom Kanalgrund bis zur Kante, Rev. 33) messen, Fäden und Oberfläche im Kanal ansehen; hintere Lage an der Klebezunge entlang aufsetzen (Rev. 35); dazu ein Stück Abdeckstreifen (Rev. 34): Rippe in den Kanal stecken; seit Rev. 36: Stück in die gefräste Spulennut stecken (Nut 18 bis 18,3 breit, Rahmen 17,4), Abdeckstreifen liegt hinter der Rippe des Rahmens (seit Rev. 37 zwischen den Rippen beider Lagen) | – | klemmt die Feder: `sr_feder_spiel` (0,15) erhöhen, wackelt sie deutlich: verringern; klemmt die hintere Lage an der Zunge: `sr_kl_spiel` (0,2) erhöhen; Kanal zu schmal: Kanalbreite `ns_t` prüfen (Platz für den Draht 3 × 3 mm, Rev. 33); Rippe klemmt: `sr_abd_spiel` (0,3) erhöhen; Stück klemmt in der Spulennut: `sr_spiel` (0,3) erhöhen (`bn_b` bleibt ein Vielfaches von 6) |

## Leitwände: Passprobe

Gedruckte Teile aus `cad/Leitwaende/Leitwaende.py` an der Spulenhalterung ([cad/README](../cad/README.md#leitwaende)).

| Datum | Teil | Ergebnis | neuer Wert im Skript |
|---|---|---|---|
| 03.12.2026 | Lage des Lochs Ø 8 in der Seitenwand der Box (gemessen vom Entwickler, Angabe in mm bestätigt) | 28 mm hinter der Vorderkante, 33 mm hoch (angenommen waren 29 / 30) | Rev. 2: `BOX_LOCH` (28, 33, 8), Haube 44 statt 40 mm hoch |
| 03.12.2026 | Zuleitung und Abstand der Box | Zuleitung lang, der Abstand ist frei wählbar (Angabe des Entwicklers, Länge nicht gemessen) | Rev. 3: Box steht 30 cm neben dem Rahmen (Angabe des Entwicklers 03.12.2026), `BOX_ABSTAND` 300 mm, Kanalteile 163 und 153 mm, Weg der Leitung im Kanal ca. 369 mm. Laut `sim/boxabstand.py` verstimmt der Inhalt der Box die Spule schon ab ca. 10 cm kaum noch, die Einkopplung von Störungen fällt bis 30 cm auf ca. 4 % (Feld dort im Vergleich zur Spulenmitte). Das Skript geht mit zwei Kanalteilen von 15 bis 47 cm |
| offen | Box-Abstand an der fertigen Spule: Testchip an der Lesegrenze fest hinlegen, Box nacheinander 10, 20, 30, 40 cm neben den Rahmen stellen, jeweils mit ESP32 an und aus, Modulstrom notieren | – | Ändert sich zwischen 20 und 40 cm nichts, reicht der kleinere Abstand. Erst danach den Kanal drucken, am endgültigen Platz den Trimmer nachstellen |
| offen | `Eckadapter_rechts` (Rev. 4, 31 g) von außen auf die untere rechte Ecke schieben, Kabelbinder bei 95 mm zwischen den Leisten, Kabelkanal bis zum Anschlag einschieben | – | sitzt ohne Wackeln, die Drähte liegen ganz im Eckschacht und unter der Zunge, der Kanal liegt flach. Zu stramm oder zu lose: `KLEMME_SPIEL` (0,4) ändern. Danach mit dem Testchip lesen und den Trimmer nachstellen, falls die Leitung anders liegt als vorher |
| offen | `Rahmenklemme_rechts_oben` (zuerst drucken, 8 g) auf den senkrechten Schenkel schieben | – | sitzt ohne Wackeln und lässt sich ohne Kraft schieben, sonst `KLEMME_SPIEL` (0,4) ändern |
| offen | Reichweite mit dem Testchip im Rahmen vor und nach dem Aufbau der Wände | – | Die Wände sind aus Kunststoff und sollten nichts verstimmen |

## Napf- und Teststation: Versorgung

Schaltplan `hardware/schaltplan_napfstation.svg`. Reichweite mit gleichem Chip, gleicher Lage und gleicher Messart.

| Datum | Versorgung des Moduls | Spannung am Modul | ESP32 an | Reichweite | Bemerkung |
|---|---|---|---|---|---|
| | eigener 9-V-Akku (bisher) | | nein | | Bezug |
| 26.11.2026 | NP-F750, 8-V-Ausgang der Platte | 8,3 V am 8-V-Ausgang | nein | | Akku voll. Passt zur Akkuspannung (voll 8,2–8,4 V), sicher erst mit der Messung halb leer. Reichweite noch offen |
| | NP-F750, 8-V-Ausgang der Platte | | nein | | Akku halb leer: Sind es ca. 7,4 V, liegt die Akkuspannung direkt an. Bleiben es ca. 8,3 V, steckt ein Wandler in der Platte |
| | NP-F750, 8-V-Ausgang der Platte | | ja, mit VL53L0X | | |

## Steuerplatine: Kamera-Vortest

Firmware `firmware/kameratest` (Env `vortest`), Board Waveshare ESP32-S3-DEV-KIT-N8R8, Verdrahtung nach [15](15-steuerplatine.md#vortest-auf-dem-steckbrett-seit-10122026). Schritt 26.

| Datum | Modul | Sensor (PID, VER) | Pull-ups SIOD/SIOC | Leitungen | VSYNC (Hz) bei Pixeltakt | Testbild | IR-Test | Höchster Pixeltakt ohne Fehler | Bemerkung |
|---|---|---|---|---|---|---|---|---|---|
| 11.12.2026 | OV7670 (erstes getestetes, Nummer nicht notiert) | 0x76, 0x73 (MID 0x7FA2) | ja / ja | alle elf wechseln, erst nachdem das lose GND-Kabel wieder fest steckte | 6,0 bei 4,98 MHz (HREF 2884 Hz, mit Pulszähler und Filter) | acht saubere Balken | offen | offen, 5 MHz läuft | Vorher nur Rauschen: PCLK, HREF und VSYNC kamen am ESP als Störspitzen an (mit 12,5 ns Filter blieb von PCLK fast nichts, XCLK als Gegenprobe sauber; HREF wechselte auch bei schlafendem Sensor), D0–D3 kamen nie unter ca. 0,75 V (danach bis 0 V). **Ursache: Das GND-Kabel der Kamera hatte sich leicht vom Steckbrett gelöst** (Angabe des Entwicklers). Vereinzelt noch gestörte Zeilen. Im Dunkeln grobkörnig (Verstärkung bis 128×, JPEG 119 KB), mit höchstens 8×, Nachtmodus und Rauschfilter glatt (53 KB), jetzt Standard der Firmware. Starker Rot-/Orangestich, IR-Test offen. PLL des Sensors aus, sonst antwortete er nach dem Einschalten der PLL nicht mehr. |
| | OV7670 Nr. 2 | | | | | | | | |

## Steuerplatine: Modem-Vortest

A7670E Cat-1/GNSS HAT (Waveshare 26631) am Waveshare ESP32-S3-DEV-KIT-N8R8, Verdrahtung nach [15](15-steuerplatine.md#vortest-auf-dem-steckbrett-seit-10122026). Schritt 27.

| Datum | Versorgung | `AT` | SIM (`AT+CPIN?`) | Empfang (`AT+CSQ`) | Netz, Band (`AT+CPSI?`) | SMS senden / empfangen | TP1 = RI, TP2 = DTR geprüft | RI bei SMS / Anruf | PWR aus / ein | Bereitschaft (mA) | Bemerkung |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 11.12.2026 | | OK (115200 Baud, `firmware/modemtest`) | READY | 7–9 (−99 bis −95 dBm, schwach) | GSM (2G), PGSM 900, Telekom 262-01; LTE nicht eingebucht (`+CEREG: 0,0`) | senden noch offen / empfangen ja (2 SMS des Anbieters, von der Firmware gelesen) | TP1 = RI ja (Pulse kommen an GPIO 9 an), TP2 noch offen | SMS 120 und 115 ms, obwohl `AT+CFGRI?` `0,60,120` meldet (laut Handbuch 0 = aus); Anruf noch offen | ein: `!ein` (PWR 1 s), `*ATREADY` nach 8,0 s, erste Antwort nach 9,0 s; aus noch nicht | | Modem A7670E-FASE, Firmware A7670M7_V1.11.1. Antwortete erst nicht (Modem war aus), `!ein` startete es. `SMS DONE` nach 11,2 s, `PB DONE` nach 20,7 s. Beim Einschalten ein RI-Puls unter 1 ms, 7,1 s nach PWR (0,9 s vor `*ATREADY`): Die Fallen-Firmware muss ihn ignorieren, sonst weckt er den ESP32. Eine SMS des Anbieters kam als UCS2 (Hex), die Firmware zeigt sie roh. Datenverbindung in der nächsten Zeile. |
| 11.12.2026, 2. Lauf | | OK | READY ohne PIN (congstar Prepaid im Telekom-Netz, PIN-Abfrage ab Werk aus) | 10 (−93 dBm) | GSM (2G), PGSM 900, Telekom 262-01; `+CGREG: 0,1`, `+CGATT: 1`; LTE nicht eingebucht (`+CEREG: 0,0`, `AT+CNMP?` 2 = automatisch) | | | Während `AT+HTTPINIT` Hunderte Störpulse an RI: gemessen unter 1 bis 83 ms Low, alle Vielfache von 4,6 ms (GSM-Rahmen), UART ungestört. Vermutlich µs-Spitzen, deren steigende Flanke der Interrupt verpasst (die Firmware prüft das seither, noch nicht am Board) | nach dem Neuflashen antwortete das Modem nicht, `!ein` startete es; beim nächsten Aufspielen (über den nativen USB-Port) lief es weiter und antwortete sofort | | `!internet` am Board: Kontext 1 nicht angelegt (`AT+CGDCONT?` nur `OK`), `AT+CGACT=1,1` sofort `ERROR`, `AT+HTTPINIT` nach 12 s `+CME ERROR: AT command timeout`. Danach meldete das Modem über 20 min etwa fünfmal pro Minute `+CGEV: ME PDN DEACT 1`, einmal `+CGEV: NW REATTACH` und `+CGEV: EPS PDN ACT 8`. Mit APN siehe nächste Zeile. |
| 11.12.2026, 3. Lauf | | OK | READY | 17 (−79 dBm, gut) | LTE, Band 20 (800 MHz), Telekom 262-01; `+CEREG: 0,1`, `+CGREG: 0,1` | senden ja: `!sms` an das eigene Handy, `+CMGS: 0` 0,7 s nach dem Text, SMS kam an (über LTE) / empfangen ja: Antwort vom Handy, `+CMTI`, die Firmware las sie (über LTE) | | SMS: 119 ms Low, `+CMTI` kam erst am Ende des Pulses (121 ms nach der fallenden Flanke). Anruf: `RING` gleich mit der fallenden Flanke, RI je `RING` (alle 6 s) 5,9 s Low und 0,1 s High, bis der Anruf endete (am Handy aufgelegt: `+CLCC` Status 6, `VOICE CALL: END`, `NO CARRIER`). Bei `!internet` über LTE kein einziger Störpuls | | | APN gesetzt mit `AT+CGDCONT=1,"IP","internet.telekom"` (Kontext 1), dann `AT+CFUN=4` (`+CGEV: ME DETACH`) und `AT+CFUN=1`: 5 s später `+CGEV: EPS PDN ACT 1`, das Modem ist im LTE-Netz. Ohne APN war es nur im 2G-Netz geblieben. `!internet`: Verbindung steht (Kontext 1 aktiv, dazu Kontext 8 `ims`), Ping auf google.com 4 von 4, 25–30 ms (Mittel 26 ms), Prüfseite HTTP 200 in 0,1 s, Inhalt stimmt: Internet geht. Firmware des ESP32 dazwischen neu aufgespielt (mit RI-Zusammenfassung, Abschnitt RI in `docs/15`). Der erste `!sms` scheiterte an der Firmware: Das A7670E schickt den Prompt `> ` als eigene Zeile, 20 ms nach `AT+CMGS`. Sie wartete auf ihn ohne Zeilenende und brach nach 10 s ab, gesendet wurde nichts. Behoben, neu aufgespielt, dann ging die SMS raus. Der Anruf kam vermutlich über VoLTE: Das Netz baute dafür einen eigenen Träger auf (`+CGEV: NW ACT 8,10`, am Ende `NW DEACT 8,10`). |

## Steuerplatine: Livebild über LTE

A7670E Cat-1/GNSS HAT und OV7670 zugleich am Waveshare ESP32-S3-DEV-KIT-N8R8, Firmware `firmware/livetest`, Ziel `http://speed.cloudflare.com/__up`. Schritt 28. „Bis Server“ heißt: Nutzdaten geteilt durch die Zeit vom ersten Byte bis zur Antwort des Servers.

| Datum | Netz, Band, Empfang (`AT+CPSI?`, `AT+CSQ`) | Baud | Art (Befehl/transparent) | Messung (`!kamera`, `!netz`, `!live`) | Bild (Größe, Farbe, Qualität, kB je Bild) | kB/s ans Modem | kB/s bis Server | Server-Bytes stimmen | Bilder/s | Bemerkung |
|---|---|---|---|---|---|---|---|---|---|---|
| 14.12.2026 | LTE, Band 20, Telekom 262-01, −71 dBm | – | – | `!kamera` (20 Bilder) | 640 × 480 farbig, Q60, 27,0 kB (26,8–27,1) | – | – | – | 1,5 (Kamera allein 1,7, Bild holen 373 ms, JPEG 280 ms) | Sensor lieferte nur 1,7 statt 6 Bilder/s, vermutlich der Nachtmodus (COM11 0xC0: bei wenig Licht Bildrate bis 1/4, 6,25/4 = 1,6). Licht nicht notiert. Beim Start einmal `cam_hal: FB-SIZE: 0 != 614400`, danach nicht mehr. Modem startete erst mit `!ein` (Antwort nach 7,0 s) |
| 14.12.2026 | LTE, Band 20, −71 dBm (CSQ 21) | 115200 | Befehl | `!netz` 200 kB | – | 9,7 | 9,6 | ja, 200 000 | (0,4 bei 27 kB) | Grenze ist die UART (11,5 kB/s). 134 Pakete, längstes 157 ms |
| 14.12.2026 | LTE, Band 20, −69 dBm (CSQ 22) | 921600 | Befehl | `!netz` 200 kB | – | 33,3 | 32,7 | ja, 200 000 | (1,2 bei 27 kB) | `AT+IPR=921600` lief über die Dupont-Kabel mit 1 kΩ sofort. Je Paket (1500 Byte) ca. 45 ms, davon UART nur 16 ms: Die Rückfrage je Paket (`AT+CIPSEND`, Prompt, `+CIPSEND`) bremst, nicht die UART. Längstes Paket 47 ms |
| 14.12.2026 | LTE, Band 20, −67 dBm (CSQ 23) | 921600 | transparent | `!netz 200 t` | – | 91,6 | – | **nein**, keine Antwort vom Server nach 30 s | – | Bytes verloren: Ohne Flusskontrolle nimmt das Modem (oder das Netz) keine 92 kB/s ab. Danach lief das Modem normal weiter |
| 14.12.2026 | LTE, Band 20, −69 dBm (CSQ 22) | 921600 | Befehl | `!live 20` | 640 × 480 farbig, Q60, Mittel 47,9 kB | 27,6 | 27,5 | ja, 574 666 | **0,58** (12 Bilder in 20,8 s) | Je Bild: holen 0 ms (Bild lag schon bereit), JPEG 300 ms, Senden 1436 ms (längstes 2203). Bilder fast doppelt so groß wie bei `!kamera` (Szene oder Licht anders, nicht notiert). JPEG und Senden gleichzeitig gäben ca. 0,7 Bilder/s |
| 14.12.2026 | LTE, Band 20 | – | – | `!kamera` (20 Bilder) | 320 × 240 farbig, Q60, 10,2 kB (9,4–17,2) | – | – | – | 1,6 (Kamera allein 1,7, Bild holen 573 ms, JPEG 71 ms) | Gleiche Bildrate des Sensors wie bei 640 × 480 (Nachtmodus). Beim Umstellen `gdma_disconnect(299): no peripheral is connected` und einmal `FB-SIZE: 0 != 153600`, beides nur beim Neustart der Kamera |
| 14.12.2026 | LTE, Band 20, −73 dBm (CSQ 20) | 921600 | Befehl | `!live 20` | 320 × 240 farbig, Q60, Mittel 15,8 kB | 22,9 | 22,8 | ja, 458 402 | **1,45** (29 Bilder in 20,0 s) | Je Bild: holen 76 ms, JPEG 76 ms, Senden 538 ms (längstes 2351). Ein Paket hing 1,9 s (Netz). Grenze ist hier fast die Kamera (1,7 Bilder/s). Bilder wieder größer als bei `!kamera`, Ursache offen. JPEG und Senden gleichzeitig gäben ca. 1,9 Bilder/s |
| 14.12.2026 | LTE, Band 20, −73 dBm (CSQ 20) | 460800 | transparent | `!netz 200 t` | – | 46,1 | **38,0** | ja, 200 000 | (3,7 bei 10,2 kB, 1,4 bei 27 kB) | Alle Bytes angekommen, Antwort 0,9 s nach dem letzten Byte: Das Modem hatte ca. 34 kB gepuffert, das Netz schaffte ca. 38 kB/s (0,3 Mbit/s). Ob das Netz oder der TCP-Stack des Modems die Grenze ist, ist offen. Dauerhaft über 38 kB/s liefe der Puffer voll (wie bei 921600) |
| 14.12.2026 | LTE, Band 20 | 3686400 | – | `!baud 3686400` | – | – | – | – | – | **Geht am Steckbrett nicht:** Modem bestätigte `AT+IPR=3686400` noch mit der alten Rate, danach keine Antwort bei keiner Rate (1 kΩ in Reihe, Dupont-Kabel, Pegelwandler TXB0104 auf dem HAT). Zurück nur mit Neustart des Modems (`!pwr 3000`, dann `!ein`), weil `AT+IPR` nicht gespeichert wird. 1842000 nicht probiert |

## Steuerplatine: Verbindung zur Falle

Fallenserver ([`server/`](../server/README.md)) auf dem Mac, Falle mit `firmware/verbindungstest` über WLAN, Web-App am Handy. Schritt 29. Zeiten laut Web-App (Tippen bis Quittung) bzw. Konsole.

| Datum | Falle | Handy, Browser | Test | Ergebnis | Bemerkung |
|---|---|---|---|---|---|
| 14.12.2026 | Simulator (`server/simulator.py`, 3 Bilder/s) am selben Mac | eingebauter Browser am Mac (Desktop und Handyformat 375 × 812, hell und dunkel) | Kopplung, Livebild beide Größen, Größe umschalten, Stoppen, Foto, Ping, Auslösen, Neustart des Servers, Abmelden | alles geht; Quittungen nach 1–14 ms; nach dem Neustart des Servers verbunden ohne neue Kopplung | nur Prüfung der Software (ohne Netz dazwischen), keine Messung. |
| 14.12.2026 | Steckbrett, Waveshare ESP32-S3 mit OV7670, WLAN −39 bis −54 dBm, Firmware 1.0 | iPhone | Kopplung, Livebild, Foto, Firmware neu geflasht | geht; nach dem Flashen verbunden ohne neue Kopplung. Livebild 320 × 240 ca. 1,57 Bilder/s, 640 × 480 ca. 1,4–1,6 Bilder/s, Testbild bis 2,0 Bilder/s | Je Bild bei 640 × 480: JPEG 270–320 ms, Hochladen 150–390 ms (längstes 1494 ms). Foto hochladen 50–230 ms. Android-Handy noch offen |
| 14.12.2026 | wie oben | iPhone | Bildfehler im Livebild | Falschfarben mit Höhenlinien und verschobene Zeilen, sauber 13–21 kB je Bild bei 640 × 480, gestört 50–94 kB. Testbild mit Farbbalken sauber (11 kB). Bei weniger Licht weniger Farbfehler | **Ursache offen**, vermutlich eine lose Kameraleitung (D0–D7, PCLK oder GND). `ruhig an` (nur Bilder nach dem Senden) half nicht und halbierte die Bildrate auf 0,77 Bilder/s: das Senden über WLAN ist nicht die Ursache |
| 16.12.2026 | Simulator mit nachgemachten Chiplesungen | eingebauter Browser am Mac (390 × 844 und 320 × 700, hell und dunkel) | Chipnummer, Name, Liste, verspätete Meldung, Nummer kopieren, Livebild daneben | alles geht | nur Prüfung der Software, kein Leser angeschlossen. Schritt 30 am Steckbrett steht aus |
| 17.12.2026 | Simulator, echtes Firmware-Paket 1.2.1 (911 kB) mit Wegwerfschlüssel | eingebauter Browser am Mac (375 × 812, dunkel) | Paket hochladen, Update starten, Fortschritt, Rückfall zur alten Firmware | alles geht | nur Prüfung der Software |
| 17.12.2026 | Steckbrett, `verbindungstest` 1.2.0 mit zwei Programmplätzen per USB geflasht (vorher ein Platz) | – | Start, WLAN, Kopplung, Schlüssel für Updates | WLAN-Daten und Kopplung sind noch da, läuft in app0, „Updates über den Server: ja“, 212 kB Arbeitsspeicher frei | Server lief dabei nicht |
| 17.12.2026 | Steckbrett, erstes Update über den Server: 1.2.0 → 1.2.1 (911 kB) über WLAN | Web-App am Mac | Paket hochladen, „Update starten“ | geht: 8,4 s von der Freigabe bis geladen und geprüft (ca. 110 kB/s), nach weiteren 6 s läuft 1.2.1, zusammen ca. 15 s. Danach app1, Kopplung und Kamera in Ordnung | Rückfall, Stromausfall im Probelauf, Unterbrechung und verfälschtes Paket (Schritt 31) stehen aus |
| 17.12.2026 | Steckbrett, Update 1.2.1 → 1.2.2, Server während des Updates beendet | – | Rückfall (Schritt 31) | **nicht geprüft, nur das Laden wurde unterbrochen:** 1.2.1 lief weiter. Flash ausgelesen: in app0 fehlt das Ende von 1.2.2 (Prüfsumme falsch), die Startauswahl zeigt unverändert auf app1, 1.2.2 ist nie gestartet | Der Schutz beim unterbrochenen Laden geht damit. Warum das Laden abbrach (Server zu früh beendet oder RST), ist nicht bekannt |
| 17.12.2026 | Steckbrett, Update 1.2.1 → 1.2.2 wiederholt, Server nach „startet neu“ beendet, Konsole mitgeschrieben | Web-App am Mac | Rückfall (Schritt 31) | **geht:** 1.2.2 geladen in 11,5 s und auf Probe gestartet, genau 5 min später „kein Kontakt zum Server, zurück zur alten Firmware“, 1 s danach läuft 1.2.1. Nach dem Start des Servers meldet die Falle den Grund von selbst | Offen aus Schritt 31: RST im Probelauf, verfälschtes Paket |
| 22.12.2026 | Simulator, neue Oberfläche für die Vereinsmitglieder | Chromium ohne Bildschirm (390 × 844 und 320 × 640, hell und dunkel, große Schrift) | acht Abläufe: Fang und Leeren, Tür schließen und belegt, Katze benennen, mehrere Fallen, Testfirmware, Neustart des Servers, Handy ohne Netz, zwei Handys zugleich | alles geht. Dabei gefunden und behoben: Nach einem Fang während des Livebilds stand wieder „Falle ist bereit“ da | nur Prüfung der Software. Echte Handys, Testfirmware und Vereinsmitglieder stehen aus (Schritt 36) |
| 23.12.2026 | Steckbrett, `verbindungstest` 1.2.1, FK-134H mit TXD (Pin 5) über BAT85 und 10 kΩ an GPIO 12, ESP32 am Mac, Konsole mitgeschrieben | – (Server lief nicht) | Chipleser am echten Modul (Schritt 30) | **Signal sauber:** 9 Lesungen, 0 Prüfsummenfehler, Testchip 901 021000239915, Pakete mit 30 Bytes von 02 bis 03, Prüfsumme und invertierte Prüfsumme von Hand nachgerechnet und richtig. 2 Bytes außerhalb der Pakete, vermutlich vom Einschalten | 2 Sichtungen warten auf den Server. Offen: Anzeige am Handy, Spannung am Knoten, Reichweite mit Kamera und Livebild. Kamera beim Start nicht gefunden (0x105) |
| 23.12.2026 | wie oben, danach Fallenserver gestartet, Terminal des Servers | – | Chipnummer bis zum Server (Schritt 30) | **geht:** die zwei wartenden Sichtungen kamen nach dem Start des Servers nach (vor 9 und vor 8 min gelesen), eine neue Lesung wurde sofort gemeldet, alle 901 021000239915 | Offen: Anzeige am Handy und Zeit bis dahin. Danach riss die Verbindung einmal ab (`ConnectionResetError` im Terminal; das USB-Kabel zum Mac war danach ab, vermutlich umgesteckt), die Falle verband sich von selbst wieder. Der Server zeigt solche Abbrüche jetzt nicht mehr als Fehler |
| 23.12.2026 | wie oben, nach dem Umstecken des ESP32 | – | Aussetzer: keine Chipnummer am ESP32 | ca. 11:43 bis 11:50 Uhr kein Paket an GPIO 12, obwohl das Modul selbst Lesungen anzeigte (Angabe des Entwicklers). Danach wieder eine saubere Lesung bis zum Server, 0 Prüfsummenfehler | Ursache nicht gefunden, vermutlich Wackelkontakt an TXD oder GND auf dem Steckbrett. Gleichzeitig ca. 4 min kein WLAN trotz −47 dBm, nach einem Neustart des ESP32 sofort wieder da. `chip` zeigt „Leitung High“ auch bei abgezogenem Kabel |
| 23.12.2026 | Firmware 1.3.0, Ersatzweg per SMS, nachgebildetes A7670E am Rechner | – | WLAN weg, Fang und Chip per SMS, `status`, WLAN zurück mit und ohne Server, SIM fehlt, Netz weg, SMS abgelehnt oder unbestätigt, SMS-Grenze, Modem startet von selbst neu | alles geht im Nachbau, 46 neue Tests, baut für Steckbrett und Platine | nur Prüfung der Software, **am echten Modem noch nicht gelaufen** (Schritt 37) |
| 23.12.2026 | Simulator mit `--kamera-defekt` (Anlass: Kamera beim Start nicht gefunden, 0x105) | Chromium ohne Bildschirm | Livebild und Foto ohne Kamera | gefunden und behoben: Der Server ließ das Livebild trotz Fehlermeldung der Falle weiterlaufen, am Handy hätte bis zu 2 min „Warte auf das nächste Bild …“ gestanden. Jetzt steht dort sofort, dass die Kamera gerade nicht geht | nur Prüfung der Software, am Steckbrett mit abgezogener Kamera ansehen (Schritt 29) |
| 24.12.2026 | Firmware 1.4.0 (Web-App über LTE), ganze Firmware am Rechner mit nachgebautem A7670E, gegen den echten Mietserver über HTTPS | Chromium ohne Bildschirm | Kopplung, Ping, Livebild, WLAN weg, LTE, Fang, Chip, `status` | geht: Zertifikat geprüft, TLS 464 ms, Web-App nach 47 s wieder da, Ping 0,9 s (WLAN) und 1,2 s (LTE), Livebild 1,6 Bilder/s über das nachgebaute Modem, Fang in der App und per SMS, in Ruhe 2,2 MB am Tag | Zeiten vom Rechner, nicht vom ESP32. **Am echten Modem noch nicht gelaufen** (Schritt 38) |
| 24.12.2026 | Steckbrett, `verbindungstest` 1.4.0 per USB geflasht (vorher 1.2.1), Mietserver über HTTPS, WLAN der FritzBox −44 bis −48 dBm, FK-134H | Web-App über das Internet | Schritt 38, nur der Teil über WLAN: Umstellen, Koppeln, Chiplesungen | **geht:** TCP 622 ms, erster TLS-Aufbau 3357 ms, fortgesetzt 963 und 1050 ms, 188 kB Arbeitsspeicher frei (ohne Verbindung 240 kB). Gekoppelt 10 s nach „Neue Falle hinzufügen“. Zwei Testchips, 11 Lesungen, 0 Prüfsummenfehler, alle Sichtungen auf dem Server, die erste nach unter 1 s, zwei weitere nach ca. 6 und 3 s | Rückmeldung des Entwicklers: Die LED des Moduls leuchtete weiter, die Web-App zeigte nur die erste Messung. Ursache war die Anzeige: Lesungen mit weniger als 30 s Pause sind eine Sichtung, und „Zuletzt erkannt“ zeigte deren erste Uhrzeit. Behoben. Kamera beim Start weiter nicht gefunden (0x105), Livebild deshalb nicht geprüft |
| 24.12.2026 | wie oben, vorher ohne WLAN | – | Ersatzweg über das echte Modem (Schritte 37 und 38) | **noch nicht möglich:** Die Falle startet nach 60 s das A7670E, richtet es ein und setzt den APN, das Modem findet aber kein Netz (`+CSQ: 99,99`, `+CREG: 0,0`, `+CEREG: 0,0`), auch nach einem Neustart. NET-LED leuchtet dauernd, laut Datenblatt „sucht Netz“. Zurück im WLAN schaltet die Falle das Modem wieder aus | LTE-Antenne defekt (Angabe des Entwicklers), Ersatz wird bestellt. Danach Schritte 37 und 38 über das Handynetz |
| 24.12.2026 | Steckbrett, Firmware 1.4.0, WLAN, Strom aus dem NP-F-Akku mit Akkuplatte | – | Dauerbetrieb am Akku (Schritt 39) | **ESP32 geht immer wieder aus** (Angabe des Entwicklers). Laut Server meldete er sich um 05:36:05 und schon um 05:38:41 wieder neu | Vermutung: Der USB-Ausgang der Platte schaltet bei zu kleinem Strom ab. Noch nicht nachgemessen. Der ESP32 soll über einen Linearregler an den 8-V-Ausgang (Schaltplan), noch nicht gebaut |
| 24.12.2026 | Steckbrett, FK-134H, Strom über einen Buck-Converter (Typ und Anschluss nicht notiert) | – | Reichweite mit und ohne Buck-Converter | **Mit Buck-Converter viel kleiner, ohne liest der Chip viel besser** (Angabe des Entwicklers, ohne Zahlen) | Vermutung: Der Wandler schaltet nahe 134,2 kHz. Der zuerst geplante Schaltregler ist deshalb gestrichen, stattdessen Linearregler. Reichweite in cm noch messen (Schritt 39) |
| 24.12.2026 | Waveshare ESP32-S3-DEV-KIT-N8R8, nach dem Umstecken der Stromversorgung wieder am Mac | – | Fehlersuche: Die Falle meldet sich nicht mehr beim Server | **ESP32 startet nicht mehr**, letzte Verbindung 06:34:38. Der Mac erkennt den CH343, der ESP32-S3 fehlt am USB. Konsole stumm, auch nach einem Neustart über RTS, der Bootloader antwortet nicht (`esptool chip_id`). RST gegen GND zuerst 0 V, kurz danach 3,44 V, danach weiter stumm | Vermutlich defekt, Ursache offen: Nicht bekannt ist, woran der ESP32 zuletzt hing und welche Spannung der Buck-Converter ausgibt. Vor dem nächsten Board messen. Server, Caddy und WLAN in Ordnung. Ersatz: ideaspark ESP32 ohne Kamera (`firmware/verbindungstest/README.md`) |
| 24.12.2026 | Steckbrett, FK-134H, Versorgung in dieser Zeit nicht notiert | – | Protokoll des Servers 06:07 bis 06:11 | **fünfmal die Nummer 000 000000000000** neben richtigen Lesungen der Testchips | Kein echter Chip: Ein Paket nur aus Nullen hat eine gültige Prüfsumme, der Parser nimmt es an. Ursache offen, vielleicht Störung durch den Wandler. In der Fallen-Firmware aussortieren |

## Kastenfalle: Testbox

Maße der Teile für die Testbox (Schritt 33, [07](07-kastenfalle.md#testbox-für-den-vortest-rev-40)). Annahmen im Modell in Klammern.

| Teil | Gemessen | Bemerkung |
|---|---|---|
| Akkuplatte: Lage der Buchsen USB-C, USB-A (Enden?), 8 V (Seiten?), 12 V | | Angabe des Entwicklers: USB-C/USB-A oben und unten, 8 V an beiden Seiten |
| Akkuplatte: Richtung, in die der Akku aufschiebt | | (längs) |
| Akkuplatte: Tiefe des M6-Gewindes | | (M6 × 10: 3,4 mm im Gewinde) |
| Akkuplatte: Spannung am 8-V-Ausgang, voll / halb leer | | voll 8,3 V (26.11.2026, Napfstation) |
| Akkuplatte: Strom am USB-A-Ausgang laut Aufdruck | | HAT braucht in Spitzen ca. 2 A |
| USB-Stecker mit Knickschutz, Länge | | (50 mm mit Kabelbogen) |
| 8-V-Stecker: Art, gerade oder gewinkelt, Länge | | (oben 35 mm) |
| Steckbrett | | (165,5 × 55 × 9,5 mm) |
| ESP32-S3-DEV-KIT | | (63,3 × 25,4 × 8 mm) |
| A7670E-HAT: Maße, Lochbild, Seite des USB-C | | (65 × 30,5 mm, 58 × 23, USB-C vorn) |
| ZC-134: Maße, Anschlüsse | | (33 × 33 × 12 mm) |
| Kameramodul OV7670: Maße, Lochbild, Stiftleiste | | (35 × 35 mm, Stiftleiste an der oberen Kante) |
| FPC-Antenne LTE, GNSS-Antenne | | |
| Induktivität 97er-Antenne des ZC-134 / Napfspule mit Zuleitung | | WL-134-Bauart erwartet ca. 580 µH |
