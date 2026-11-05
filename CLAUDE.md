# CLAUDE.md – Projektkontext ChipRead

## Worum es geht

Ein **Tierschutzverein** fängt Streunerkatzen mit einer elektrischen Lebendfalle, um sie zu vermitteln. Ziel dieses Repos: ein **Chip-Lesegerät** nachrüsten, das die **Mikrochipnummer** einer gefangenen Katze automatisch ausliest. Die Falle gehört dem Verein, die bestehende Fallenelektronik wird **nicht verändert**.

**Neu (30.10.2026):** Der Entwickler baut eine **eigene Falle** (Holzrahmen, Seiten aus Plexiglas bzw. Polycarbonat, kein Stahlgitter). Die Vereinsfalle bleibt als Referenz dokumentiert.

Ausführlich in `docs/01`–`08`. Diese Datei ist die Kurzfassung.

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
- **Eigenbau-Falle (Plan 05.11.2026, `docs/08`):** Ein ESP32-S3-Board bleibt die Steuerung (Lichtschranke per ULP, Hubmagnet, Leser). Das vorhandene Board mit Display ist ungeeignet, Empfehlung: Soldered NULA DeepSleep ESP32-S3 (wird bestellt). Kamera und Internet über **Pi Zero 2 W + SIM7600G-H-4G-HAT** (vorhanden) und eine NoIR-Kamera (wird bestellt, Empfehlung Camera Module 3 NoIR Wide). Das HAT sitzt neben dem Pi. Der ESP32 schaltet die 5-V-Schiene (Highside-P-MOSFET vor dem Wandler) und den Pi getrennt, eine Sitzung kostet ca. 10 mAh. **Fernstart:** Das Modem bleibt in Bereitschaft (geschätzt 5–10 mA), eine SMS oder ein Anruf weckt den ESP32 über RI. **Nie gleichzeitig mit dem Leser.** Nur der ESP32 schaltet den Hubmagneten. Kann die Falle keinen Fang mehr melden (Akku leer), entschärft sie sich. Vorgabe: Ein Einsatz dauert höchstens ca. 30 h, danach wird geladen (ca. 0,35–0,55 Ah pro Einsatz, kein Solarmodul). **Akku: wechselbarer Kamera-Akku im NP-F-Format** (7,2 V wie 2S, eigene Schutzschaltung, Laden per USB-C), außen in einem Fach mit Klappe. Keine Powerbank, sie schaltet bei kleinem Strom ab. **Bedienung für technisch unerfahrene Vereinsmitglieder:** an der Falle nur Akku und ein Taster mit Leuchtring (Akku einschieben, Futter hinein, Tür öffnen, Schalter AUTO/FUNK, Taster drücken), Rückmeldung per SMS, Elektronik verschlossen und verborgen. **Funkfernbedienung (05.11.2026):** 433-MHz-Empfänger mit Lerncode, Kippschalter AUTO/FUNK. FUNK heißt Handauslösung wie Modus 1 der Vereinsfalle, die Lichtschranke löst dann nicht aus, geht auch ohne Netz. **Türschranke (entschieden 05.11.2026):** zweite Lichtschranke direkt hinter der Tür. Solange sie belegt ist, fällt die Tür nicht (AUTO und FUNK), geblendet gilt als belegt.
- Mehrere Lesemodule **nie gleichzeitig** senden lassen, sondern abwechselnd (ca. 300 ms).

## Offene Entscheidungen (nicht eigenmächtig festlegen, nachfragen)

1. **Lesemodul:** WL-134 (Reichweite, ca. 120 mA @ 9 V, Referenz der Simulation) oder Priority 1 Design RFIDRW-E-TTL (38 mA, aber laut Listing 0 °C Untergrenze). Zum Testen bestellt (21.10.2026): **DONGKER-Modul** 26 × 26 mm, Antenne 74 × 54 mm, 5 V, Händler: Ohrmarke 6 cm. Laut Modell für den Ring erst ab ca. 6 cm Freifeld-Reichweite (2 × 12 mm) brauchbar, siehe `docs/07`. **Empfehlung (30.10.2026): WL-134** mit 97 × 97-mm-Antenne (Nutzerbericht 16–18 cm, Ring braucht ≥ 10 cm), Abnahme in der Testbox, siehe `docs/04`.
2. **Ausgabe:** E-Paper an der Falle, BLE an eine iPhone-App, oder LTE-M/LoRaWAN für unbeaufsichtigte Fallen. **Eigenbau-Falle (05.11.2026):** Kamera + LTE mit dem vorhandenen SIM7600G-H-HAT (Entscheidung des Entwicklers). Abruf entschieden: nach dem Auslösen, zu festen Zeiten und per Fernstart (SMS oder Anruf). Benachrichtigung entschieden (05.11.2026): SMS (Alarm, Befehle) + E-Mail (Fotos, kurze Videos), weil nicht alle Mitglieder Telegram haben; Telegram optional. MMS ist in Deutschland abgeschaltet (Juli 2026), WhatsApp nur über Meta-Business (zu aufwendig). Betriebsart: Pi schläft, SMS weckt. Offen (Verein): Darf die Falle ohne Netz scharf gehen?
3. **Lesen vor dem Auslösen** (registrierte Katzen nicht fangen): Entscheidung des Vereins. Braucht Dauerbetrieb (ca. 3 Ah pro Tag, nur mit Solar) oder einen Sensor am Eingang, der den Leser weckt. In der Eigenbau-Falle ginge es mit der Lichtschranke ohne Dauerbetrieb: erst lesen, dann auslösen (`docs/08`).
4. **Eigenbau-Falle:** Maße und Antenne. Empfehlung (30.10.2026): **Zylinderspule um den Fallenkörper** (Rechteck, Windungen über die Länge verteilt, eine Antenne), wenn das Modul in der Testbox ca. 14 cm schafft, sonst Ring um den Napf (`sim/eigenbau.py`, `docs/05`). Gehäuse aus Polycarbonat statt Acryl, gut belüftet. Auslösung per **Lichtschranke** (Entscheidung 05.11.2026), gepulst betreiben (ULP-Coprozessor des ESP32 oder kleiner Extra-Controller), dann reicht 2S1P. ESP32 mit ULP wählen (ESP32 oder ESP32-S3, nicht C3). Der ESP32 löst den Hubmagneten selbst aus, kein Optokoppler (`docs/04`). Schaltung und Pinbelegung in `docs/08`.

## Nächste Schritte

1. **Test-Transponder** (beide Größen) besorgen. Das Testmodul (DONGKER) ist bestellt.
2. Tischtest: UART-Ausgabe lesen, Nummernformat gegen den Aufdruck prüfen (`docs/07`, Inbetriebnahme).
3. **Testbox** bauen (`docs/07`), Freifeld-Reichweite messen und das Modell kalibrieren (`sim/kalibrierung.py`).
4. Antenne für die Eigenbau-Falle nach der Messung wählen (`sim/eigenbau.py`), wickeln, abgleichen, provisorisch testen (Transponder am Holzstab, waagerecht in Laufrichtung).
5. Teile nach `hardware/stueckliste.md` bestellen (u. a. NoIR-Kamera, ESP32-S3-Board, NP-F-Akkus, Akkuplatte). HAT prüfen (Rückspeisung über USB, 3,3-V-Seite ohne Pi, Bereitschaftsstrom). Schaltung auf dem Steckbrett aufbauen, Ruhe-, Sitzungs- und Bereitschaftsstrom messen (`docs/06`).
6. Erst danach: Falle und Spulenträger als Fusion-Skript und Firmware (geplant: `firmware/` für den ESP32, dazu ein Dienst auf dem Pi).

## Arbeitsregeln für dieses Repo

- **Erst messen, dann drucken.** Die Simulation vergleicht Varianten, absolute Reichweiten kommen aus Messungen.
- Händlerangaben (Reichweite, Strom) sind **ungeprüft**. Als solche kennzeichnen, bis sie gemessen sind.
- Neue Messergebnisse in `docs/06-testplan.md` eintragen. Weicht die Messung von der Simulation ab, `sim/` anpassen und `docs/05` aktualisieren.
- Die Fallenelektronik des Vereins nicht umbauen. Das Chip-Modul muss sich rückstandslos entfernen lassen.
- Sicherheit der Tiere geht vor: keine erreichbaren Kabel, keine Kanten, keine Teile, die eine Katze verletzen oder die Falltür blockieren können.
- Schaltplan: `cd hardware && python3 schaltplan.py` erzeugt `hardware/schaltplan.svg` (nur Standardbibliothek). Ändern sich Pins oder Bauteile in `docs/08`, Schaltplan und `hardware/stueckliste.md` mitziehen.
- Simulation: `cd sim && python3 feldmodell.py && python3 vergleich.py` (nur numpy). `feldmodell.py` enthält einen Selbsttest. Messwerte aus der Testbox: `python3 kalibrierung.py --reichweite <cm>`, Eigenbau-Falle: `python3 eigenbau.py --antenne 97x97 --reichweite <cm>`.
