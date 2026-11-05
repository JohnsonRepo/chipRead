# CLAUDE.md – Projektkontext ChipRead

## Worum es geht

Ein **Tierschutzverein** fängt Streunerkatzen mit einer elektrischen Lebendfalle, um sie zu vermitteln. Ziel dieses Repos: ein **Chip-Lesegerät** nachrüsten, das die **Mikrochipnummer** einer gefangenen Katze automatisch ausliest. Die Falle gehört dem Verein, die bestehende Fallenelektronik wird **nicht verändert**.

**Eigene Falle (seit 30.10.2026):** Der Entwickler baut zusätzlich eine **eigene Kastenfalle** (Spanplatte und Polycarbonat, kein Stahlgitter), siehe Abschnitt „Eigene Kastenfalle“. Ältere Texte nennen sie „Eigenbau-Falle“. Die Vereinsfalle bleibt als Referenz dokumentiert.

Ausführlich in `docs/01`–`10`. Diese Datei ist die Kurzfassung.

## Über den Entwickler

- Spricht **Deutsch**. Doku, Kommentare und Antworten auf Deutsch, metrische Einheiten.
- Hauptberuflich iOS-Entwickler (Swift/SwiftUI). Eine eventuelle Begleit-App wäre also nativ in Swift.
- CAD per **Python-Skript in Autodesk Fusion**, 3D-Druck auf **Bambu Lab A1**. Für Außenteile PETG oder ASA, nicht PLA.
- Hat Multimeter und Lötwerkzeug und misst selbst. Messwerte immer in `docs/06-testplan.md` eintragen.

## Die Vereinsfalle (Fakten)

- **82 × 37 × 37 cm** (L × B × H), Holzrahmen, **Stahlgitter**, Alu-Leisten.
- Auslösung durch **Hubmagnet**, der die Falltür freigibt.
- **Modus 1:** Funk (DieseRC 12 V / 10 A, 1 Kanal, Relaisausgang), funktioniert.
- **Modus 2:** **Einweg-IR-Lichtschranke.** Sender (IR-LED) und Empfänger (NPN-Fototransistor, schwarze Linse) mit je 2 Adern, in Chrom-LED-Fassungen M8. Auswertung auf eigener Platine mit 2 Trimmern (100 kΩ).
- Versorgung 2 × 9-V-Block. Spannung am Hubmagneten **noch nicht gemessen**.
- **20.10.2026:** Lichtschranke war dauerhaft „belegt“. Ursache war eine gebrochene Lötstelle am Empfänger, nachgelötet, Falle funktioniert wieder. Isolierung, Zugentlastung und Sicherung der Mutter sind noch offen (Checkliste in `docs/02`).

## Chip-Leser: Festgelegte Eckpunkte

- **Nur 134,2 kHz FDX-B (ISO 11784/11785).** Keine 125-kHz-Module (RDM6300), kein 13,56 MHz (RC522), **kein UHF**. Diese lesen keine Tierchips.
- Chip sitzt bei Katzen **links im Nacken** (wandert Richtung linke Schulter) und liegt **längs**. Größen 2 × 12 mm und 1,4 × 8 mm.
- **Antenne in der Vereinsfalle (Stahlgitter): Ring um den Futternapf** (Innen-Ø 18–20 cm, senkrecht, Ringebene 5–8 cm vor der Napfmitte, offener Rahmen, PETG, Kunststoffschrauben). Simulation in `sim/` und `docs/05`. Decke und Seitenwände fallen in der Simulation klar durch.
- Windungen für 580 µH (WL-134): Ø 20 cm ≈ 34, Ø 16 cm ≈ 39. Immer mit LCR-Meter abgleichen, eingebaut nachstimmen.
- **Architektur:** LF-Lesemodul (UART) + **ESP32** + **eigener Akku 2S Li-Ion**. Das Modul wird direkt versorgt, **ohne Schaltregler** (der kostet Reichweite). Module, die nur 5 V vertragen, über einen LDO. Wecken per **Optokoppler am Hubmagneten**, dann einige Minuten lesen, danach Deep Sleep. Akku laut Abschätzung: **2S1P aus zwei 18650** reicht ca. 2 Monate bei 2 Auslösungen pro Tag, wenn der Ruhestrom unter 50 µA bleibt (`docs/04`).
- Mehrere Lesemodule **nie gleichzeitig** senden lassen, sondern abwechselnd (ca. 300 ms).

## Eigene Kastenfalle (Planung seit 31.10.2026)

- Eine neue, eigene Falle, getrennt von der Vereinsfalle. Details stehen in `docs/07`, das CAD-Modell in `cad/Kastenfalle`, die Schaltung in `docs/10`.
- Innen **75 × 25 × 25 cm** (Vorgabe). Gerüst aus **Spanplatte** (Boden, Stirnbrett, Heckbrett, zwei Oberholme). **Dach und Seitenwände aus Polycarbonat** (Vorgabe).
- **Polycarbonat ins Holz eingenutet** (Vorgabe 02.11.2026, Stoßschutz beim Tragen): Seitenwände ringsum in Nuten 5 × 8 mm, ohne Schrauben. Das Holz steht 12,5 mm über. Das Dach liegt 10 mm eingerückt auf den Oberholmen, steckt vorn und hinten in einer Nut in Stirn- und Heckbrett und ist verschraubt. Nuten nur in Plattenflächen, nie in Spanplattenkanten.
- **Lüftung:** kleine Löcher nur in den Polycarbonatteilen, **höchstens Ø 30 mm** (Vorgabe). Im Modell Ø 10 mm, damit keine Pfote durchpasst.
- **Tür:** eine einzelne Polycarbonatplatte (Fallschieber) in zwei gedruckten **Führungsschienen** (PETG, Schlitz, je Seite Abschnitte für den A1; Alu-U-Profil als Alternative).
- **Schwanzschutz** (Vorgabe 02.11.2026: Der Schwanz darf beim Schließen auf keinen Fall eingeklemmt werden). **Mechanisch gelöst (Rev. 8):** Die Tür bleibt auf einem Anschlag in den Führungen stehen, darunter bleiben **25 mm frei** (`spalt_unten`). Keine Schließkante (Rev. 9), nur die Türunterkante runden. Schwanz und Pfote werden nicht eingeklemmt, der Riegel rastet immer ein. Keine Lichtschranke dafür. **Keine Schwelle und keine feste Kante dicht vor oder hinter dem unteren Teil der Tür**, der Boden geht flach durch die Türebene. Eine Schwelle mit 0,5 mm Spalt war eine Scherstelle (Rev. 6). Mit 75 cm Innenlänge reicht ein ausgestreckter Schwanz bis unter die Tür. Rechnung: `sim/schwanz.py`, `docs/07`.
- **Hintere Tür statt Rückwand** (Vorgabe 02.11.2026: Katze von beiden Seiten herausholen). Gleiche Tür und Führungen wie vorn, Heckbrett mit gleicher Öffnung wie das Stirnbrett. Kein automatischer Mechanismus: je Seite ein **Steckbolzen** per Hand, oben = verriegelt (über der Tür), unten = hält die offene Tür. Elektronik deshalb auf dem Dach.
- **Hubmagnet auf dem Dach** direkt hinter dem Stirnbrett (Vorgabe 02.11.2026: nichts ragt nach vorn über die Falle). Sein Riegelstift (**Zughubmagnet**, stromlos ausgefahren) läuft durch eine Bohrung im Stirnbrett, hält die gespannte Tür und liegt bei geschlossener Tür über ihr, das ist die Aushebelsicherung. Strom fließt nur beim Auslösen.
- Vorläufig angenommen, noch nicht bestätigt: Öffnung 19 × 22 cm, Spanplatte 19 mm, Polycarbonat 4 mm, Nuten 5 × 8 mm, Lüftungslöcher Ø 10 mm. Der Hubmagnet ist noch nicht gewählt.
- **CAD-Aufbau (Rev. 12):** Jedes Teil ist eine eigene Komponente mit einem Körper, gruppiert in `Geruest_Spanplatte`, `Polycarbonat`, `Druckteile`, `Kaufteile`, `Elektronik`, `Referenz`. STEP je Teil mit `STEP_EXPORT = True` im Skript. Neue Teile in `GRUPPEN` eintragen. Zuschnitt-Zeichnungen (PDF, DXF) für das Polycarbonat erzeugt `python3 cad/Kastenfalle/zuschnitt.py` aus dem Skript; nach Modelländerungen neu erzeugen (PDF per Chromium aus der HTML-Datei). `python3 cad/Kastenfalle/pruefen.py` prüft das Modell ohne Fusion (Überschneidungen, Klappe, Bauraum, Elektronik-Bericht).
- **Elektronik auf dem Dach (Rev. 12, `docs/07`):** Gehäuse vorn direkt hinter dem Stirnbrett, von vorn nicht zu sehen, auf zwei Füßen 45 mm über dem Dach. Die Füße sind durch die vorhandenen Dachlöcher bei 30 mm in die Oberholme geschraubt (Spax 4 × 30), das Gehäuse zusätzlich ins Stirnbrett. **Kein Teil deckt ein Lüftungsloch zu.** Links Akkufach mit Klappe (NP-F, Scharnier vorn, offen lehnt sie am Stirnbrett), rechts Elektronikfach mit Deckel, darauf Taster mit Leuchtring und Kippschalter AUTO/FUNK. Kamerahaube darunter im lochfreien Streifen hinter dem Stirnbrett, Kamera und IR 45° geneigt, Blick durch das Dach. Lesemodul-Gehäuse am linken Oberholm neben den Antennen, hält an der Dachschraube bei 444 mm. Türschranke T 25 mm hinter dem Stirnbrett, 80 mm hoch. Alle Kaufteilmaße sind Platzhalter.
- Kein Stahlgitter: Für den Ring um den Napf ist das günstig. Napf aus Kunststoff oder Keramik.
- **Verschraubung (Rev. 10):** Dach mit Spax 4 × 20 in die Oberholme, Löcher Ø 7 (Wärmedehnung), Karosseriescheiben, Halbrund- oder Linsenkopf. Führungsschienen mit Spax 4 × 25, vorn und hinten je Seite eine 4 × 50 durch Führung und Stirn- bzw. Heckbrett in den Oberholm. Bohrplan in `docs/07`.
- **Antennen außen am Kasten** (Vorgabe 31.10.2026), im Innenraum nur der Napf. Laut Simulation (`python3 vergleich.py --kasten`) mit den zwei 100 × 100-mm-Antennen am besten: eine auf dem Dach, eine an der linken Seitenwand, je 50 cm hinter dem Stirnbrett. Das Dach liest schon beim Hereinlaufen, weil die Katze sich unter dem 25-cm-Dach duckt. Stufe 2: Rahmenspule außen um den Kasten (ca. 25 Windungen, ein Modul). Rückwand und Boden fallen durch. Details in `docs/08`. Im CAD-Modell (ab Rev. 3) als `REF_`-Platzhalter, dazu Lichtschranke A am Eingang (Bohrung wie B). Ring innen und Rahmenspule sind dort ausgeblendet.
- **Schaltung (Plan 05.11.2026, `docs/10`, Stückliste `hardware/stueckliste.md`):** Ein ESP32-S3-Board bleibt die Steuerung (Lichtschranke per ULP, Hubmagnet, Leser). Das vorhandene Board mit Display ist ungeeignet, Empfehlung: Soldered NULA DeepSleep ESP32-S3 (wird bestellt). Kamera und Internet über **Pi Zero 2 W + SIM7600G-H-4G-HAT** (vorhanden) und eine NoIR-Kamera (wird bestellt, Empfehlung Camera Module 3 NoIR Wide). Das HAT sitzt neben dem Pi. Der ESP32 schaltet die 5-V-Schiene (Highside-P-MOSFET vor dem Wandler) und den Pi getrennt, eine Sitzung kostet ca. 10 mAh. **Fernstart:** Das Modem bleibt in Bereitschaft (geschätzt 5–10 mA), eine SMS oder ein Anruf weckt den ESP32 über RI. **Nie gleichzeitig mit dem Leser.** Nur der ESP32 schaltet den Hubmagneten. Kann die Falle keinen Fang mehr melden (Akku leer), entschärft sie sich. Vorgabe: Ein Einsatz dauert höchstens ca. 30 h, danach wird geladen (ca. 0,35–0,55 Ah pro Einsatz, kein Solarmodul). **Akku: wechselbarer Kamera-Akku im NP-F-Format** (7,2 V wie 2S, eigene Schutzschaltung, Laden per USB-C), außen in einem Fach mit Klappe. Keine Powerbank, sie schaltet bei kleinem Strom ab. **Bedienung für technisch unerfahrene Vereinsmitglieder:** an der Falle nur Akku und ein Taster mit Leuchtring (Akku einschieben, Futter hinein, Tür öffnen, Schalter AUTO/FUNK, Taster drücken), Rückmeldung per SMS, Elektronik verschlossen und verborgen. **Funkfernbedienung (05.11.2026):** 433-MHz-Empfänger mit Lerncode, Kippschalter AUTO/FUNK. FUNK heißt Handauslösung wie Modus 1 der Vereinsfalle, die Lichtschranke löst dann nicht aus, geht auch ohne Netz. **Türschranke (entschieden 05.11.2026):** zweite Lichtschranke direkt hinter der Tür. Solange sie belegt ist, fällt die Tür nicht (AUTO und FUNK), geblendet gilt als belegt.

## Offene Entscheidungen (nicht eigenmächtig festlegen, nachfragen)

1. **Lesemodul:** WL-134 (Reichweite, ca. 120 mA @ 9 V, Referenz der Simulation) oder Priority 1 Design RFIDRW-E-TTL (38 mA, aber laut Listing 0 °C Untergrenze). Zum Testen bestellt: **DONGKER-Modul** 26 × 26 mm, Antenne 74 × 54 mm, 5 V, Händler: Ohrmarke 6 cm. Laut Modell für den Ring erst ab ca. 6 cm Freifeld-Reichweite (2 × 12 mm) brauchbar, siehe `docs/09`. **Empfehlung (30.10.2026): WL-134** mit 97 × 97-mm-Antenne (Nutzerbericht 16–18 cm, Ring braucht ≥ 10 cm), Abnahme in der Testbox, siehe `docs/04`.
2. **Ausgabe:** E-Paper an der Falle, BLE an eine iPhone-App, oder LTE-M/LoRaWAN für unbeaufsichtigte Fallen. **Kastenfalle (05.11.2026):** Kamera + LTE mit dem vorhandenen SIM7600G-H-HAT (Entscheidung des Entwicklers). Abruf entschieden: nach dem Auslösen, zu festen Zeiten und per Fernstart (SMS oder Anruf). Benachrichtigung entschieden (05.11.2026): SMS (Alarm, Befehle) + E-Mail (Fotos, kurze Videos), weil nicht alle Mitglieder Telegram haben; Telegram optional. MMS ist in Deutschland abgeschaltet (Juli 2026), WhatsApp nur über Meta-Business (zu aufwendig). Betriebsart: Pi schläft, SMS weckt. Offen (Verein): Darf die Falle ohne Netz scharf gehen?
3. **Lesen vor dem Auslösen** (registrierte Katzen nicht fangen): Entscheidung des Vereins. Mit Dauerbetrieb des Lesers ca. 3 Ah pro Tag (nur mit Solar), besser weckt ein Sensor am Eingang den Leser. Konzept für die Kastenfalle in `docs/08`: zwei eigene IR-Lichtschranken (940 nm, 38 kHz moduliert) strahlen von außen durch das Polycarbonat, A am Eingang, B am Napf. Der ESP32 schaltet den Hubmagneten selbst. Betriebsart A fängt jede Katze und meldet die Nummer, Betriebsart B fängt nur ohne Chip. Die Schaltung in `docs/10` braucht dafür nur andere Firmware: erst lesen, dann auslösen. Noch nichts gebaut.
4. **Kastenfalle:** Annahmen aus `docs/07` (Öffnung, Plattenstärke, Nutmaße, Lochgröße), Wahl des Hubmagneten. **Antenne:** Dach + linke Seite (Stufe 1) oder Rahmenspule um den Kasten (Stufe 2) laut `docs/08`, oder Zylinderspule über die Länge bzw. Ring um den Napf laut `sim/eigenbau.py` und `docs/05` (Empfehlung 30.10.2026, wenn das Modul in der Testbox ca. 14 cm schafft). Nach der Messung entscheiden. **Entschieden (05.11.2026):** Auslösung per **Lichtschranke** und per **Funk** (Kippschalter AUTO/FUNK), Lichtschranken gepulst über den ULP-Coprozessor (ESP32 oder ESP32-S3, nicht C3), dann reicht ein kleiner Akku. Der ESP32 löst den Hubmagneten selbst aus, kein Optokoppler. Schaltung und Pinbelegung in `docs/10`.
5. **Lichtschranke A** (175 mm, Konzept `docs/08`) hat im Pinplan (`docs/10`) keinen Eingang, die Türschranke T übernimmt ihre Aufgabe beim Auslösen. Weglassen oder mit einem dritten Eingang (GPIO 3) behalten, etwa für das Lesen beim Hereinlaufen? Die Bohrungen sind im Modell.

## Nächste Schritte

1. **Test-Transponder** (beide Größen) besorgen. Das Testmodul (DONGKER, 26 × 26 mm) ist bestellt. **31.10.2026:** Zusätzlich vorhanden: 2 Lesemodule mit je einer Antenne 100 × 100 mm (Typ, Spannung, Induktivität unbekannt).
2. Tischtest: UART-Ausgabe lesen, Nummernformat gegen den Aufdruck prüfen. Firmware `firmware/tischtest` (PlatformIO; Taster öffnet ein Lesefenster, Nummer live aufs Display, Rohbytes über USB) am Prüfstand `cad/ChipLeser_Pruefstand` (Fusion-Skript, ESP32 ideaspark mit Display). Ablauf in `docs/09`, Inbetriebnahme.
3. **Testbox** bzw. Prüfstand: Freifeld-Reichweite messen und das Modell kalibrieren (`sim/kalibrierung.py`, Händlerangabe WL-134 18 cm).
4. Antenne der Kastenfalle nach der Messung wählen (`python3 vergleich.py --kasten`, `sim/eigenbau.py`), anbauen bzw. wickeln, abgleichen, provisorisch testen (Transponder am Holzstab, waagerecht in Laufrichtung).
5. Teile nach `hardware/stueckliste.md` bestellen (u. a. NoIR-Kamera, ESP32-S3-Board, NP-F-Akkus, Akkuplatte). HAT prüfen (Rückspeisung über USB, 3,3-V-Seite ohne Pi, Bereitschaftsstrom). Schaltung auf dem Steckbrett aufbauen, Ruhe-, Sitzungs- und Bereitschaftsstrom messen (`docs/06`).
6. Maße der gekauften Teile (Akkuplatte, Board, Taster, Schalter, Lesemodule) in `cad/Kastenfalle` eintragen, `pruefen.py` laufen lassen, dann die Gehäuse drucken.
7. Erst danach: Antennen- bzw. Spulenhalter und Abdeckungen der Lichtschranken als Fusion-Skript, dazu die eigentliche Firmware (`firmware/` für den ESP32, Deep Sleep, dazu ein Dienst auf dem Pi).

## Arbeitsregeln für dieses Repo

- **Erst messen, dann drucken.** Die Simulation vergleicht Varianten, absolute Reichweiten kommen aus Messungen.
- Händlerangaben (Reichweite, Strom) sind **ungeprüft**. Als solche kennzeichnen, bis sie gemessen sind.
- Neue Messergebnisse in `docs/06-testplan.md` eintragen. Weicht die Messung von der Simulation ab, `sim/` anpassen und `docs/05` aktualisieren.
- Die Fallenelektronik des Vereins nicht umbauen. Das Chip-Modul muss sich rückstandslos entfernen lassen.
- Sicherheit der Tiere geht vor: keine erreichbaren Kabel, keine Kanten, keine Teile, die eine Katze verletzen oder die Falltür blockieren können.
- Schaltplan: `cd hardware && python3 schaltplan.py` erzeugt `hardware/schaltplan.svg` (nur Standardbibliothek). Ändern sich Pins oder Bauteile in `docs/10`, Schaltplan und `hardware/stueckliste.md` mitziehen, bei neuen oder anderen Bauteilen auch die Platzhalter und Gehäuse in `cad/Kastenfalle/Kastenfalle.py`.
- **An allem, was sich bewegt (Tür, Riegel), Spalte zu festen Kanten nachrechnen.** Entweder setzt die Tür flach auf (kein Spalt), oder der Spalt ist so groß, dass nichts gequetscht wird (Finger nach ISO 13854: mindestens 25 mm). Alles dazwischen ist eine Scherstelle. Im Zweifel nicht auslösen.
- Simulation: `cd sim && python3 feldmodell.py && python3 vergleich.py` (nur numpy). `feldmodell.py` enthält einen Selbsttest. Messwerte aus der Testbox: `python3 kalibrierung.py --reichweite <cm>`, Eigenbau-Varianten: `python3 eigenbau.py --antenne 97x97 --reichweite <cm>`. Schwanzschutz der Kastenfalle: `python3 schwanz.py` (ohne numpy).
