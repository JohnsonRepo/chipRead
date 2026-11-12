# CLAUDE.md – Projektkontext ChipRead

## Worum es geht

Ein **Tierschutzverein** fängt Streunerkatzen mit einer elektrischen Lebendfalle, um sie zu vermitteln. Ziel dieses Repos: ein **Chip-Lesegerät** nachrüsten, das die **Mikrochipnummer** einer gefangenen Katze automatisch ausliest. Die Falle gehört dem Verein, die bestehende Fallenelektronik wird **nicht verändert**.

Ausführlich in `docs/01`–`08`. Diese Datei ist die Kurzfassung.

## Über den Entwickler

- Spricht **Deutsch**. Doku, Kommentare und Antworten auf Deutsch, metrische Einheiten.
- Hauptberuflich iOS-Entwickler (Swift/SwiftUI). Eine eventuelle Begleit-App wäre also nativ in Swift.
- CAD per **Python-Skript in Autodesk Fusion**, 3D-Druck auf **Bambu Lab A1**. Für Außenteile PETG oder ASA, nicht PLA.
- Hat Multimeter und Lötwerkzeug und misst selbst. Messwerte immer in `docs/06-testplan.md` eintragen.

## Die Falle (Fakten)

- **82 × 37 × 37 cm** (L × B × H), Holzrahmen, **Stahlgitter**, Alu-Leisten.
- Auslösung durch **Hubmagnet**, der die Falltür freigibt.
- **Modus 1:** Funk (DieseRC 12 V / 10 A, 1 Kanal, Relaisausgang), funktioniert.
- **Modus 2:** **Einweg-IR-Lichtschranke.** Sender (IR-LED) und Empfänger (NPN-Fototransistor, schwarze Linse) mit je 2 Adern, in Chrom-LED-Fassungen M8. Auswertung auf eigener Platine mit 2 Trimmern (100 kΩ).
- Versorgung 2 × 9-V-Block. Spannung am Hubmagneten **noch nicht gemessen**.
- **20.10.2026:** Lichtschranke war dauerhaft „belegt“. Ursache war eine gebrochene Lötstelle am Empfänger, nachgelötet, Falle funktioniert wieder. Isolierung, Zugentlastung und Sicherung der Mutter sind noch offen (Checkliste in `docs/02`).

## Chip-Leser: Festgelegte Eckpunkte

- **Nur 134,2 kHz FDX-B (ISO 11784/11785).** Keine 125-kHz-Module (RDM6300), kein 13,56 MHz (RC522), **kein UHF**. Diese lesen keine Tierchips.
- Chip sitzt bei Katzen **links im Nacken** (wandert Richtung linke Schulter) und liegt **längs**. Größen 2 × 12 mm und 1,4 × 8 mm.
- **Antenne: Ring um den Futternapf** (Innen-Ø 18–20 cm, senkrecht, Ringebene 5–8 cm vor der Napfmitte, offener Rahmen, PETG, Kunststoffschrauben). Simulation in `sim/` und `docs/05`. Decke und Seitenwände fallen in der Simulation klar durch.
- Windungen für 580 µH (WL-134): Ø 20 cm ≈ 34, Ø 16 cm ≈ 39. Immer mit LCR-Meter abgleichen, eingebaut nachstimmen.
- **Architektur:** LF-Lesemodul (UART) + **ESP32** + **eigener Akku 2S Li-Ion**. Das Modul wird direkt versorgt, **ohne Schaltregler** (der kostet Reichweite). Wecken per **Optokoppler am Hubmagneten**, dann einige Minuten lesen, danach Deep Sleep.
- Mehrere Lesemodule **nie gleichzeitig** senden lassen, sondern abwechselnd (ca. 300 ms).

## Eigene Kastenfalle (Planung seit 31.10.2026)

- Eine neue, eigene Falle, getrennt von der Vereinsfalle. Details stehen in `docs/07`, das CAD-Modell in `cad/Kastenfalle`.
- Innen **75 × 25 × 25 cm** (Vorgabe). Gerüst aus **Spanplatte** (Boden, Stirnbrett, Heckbrett, zwei Oberholme). **Dach und Seitenwände aus Polycarbonat** (Vorgabe).
- **Polycarbonat ins Holz eingenutet** (Vorgabe 02.11.2026, Stoßschutz beim Tragen): Seitenwände ringsum in Nuten 5 × 8 mm, ohne Schrauben. Das Holz steht 12,5 mm über. Das Dach liegt 10 mm eingerückt auf den Oberholmen, steckt vorn und hinten in einer Nut in Stirn- und Heckbrett und ist verschraubt. Nuten nur in Plattenflächen, nie in Spanplattenkanten.
- **Lüftung:** kleine Löcher nur in den Polycarbonatteilen, **höchstens Ø 30 mm** (Vorgabe). Im Modell Ø 10 mm, damit keine Pfote durchpasst.
- **Tür:** eine einzelne Polycarbonatplatte (Fallschieber) in zwei gedruckten **Führungsschienen** (PETG, Schlitz, je Seite Abschnitte für den A1; Alu-U-Profil als Alternative).
- **Schwanzschutz** (Vorgabe 02.11.2026: Der Schwanz darf beim Schließen auf keinen Fall eingeklemmt werden). **Mechanisch gelöst (Rev. 8):** Die Tür bleibt auf einem Anschlag in den Führungen stehen, darunter bleiben **25 mm frei** (`spalt_unten`). Keine Schließkante (Rev. 9), nur die Türunterkante runden. Schwanz und Pfote werden nicht eingeklemmt, der Riegel rastet immer ein. Keine Lichtschranke dafür. **Keine Schwelle und keine feste Kante dicht vor oder hinter dem unteren Teil der Tür**, der Boden geht flach durch die Türebene. Eine Schwelle mit 0,5 mm Spalt war eine Scherstelle (Rev. 6). Mit 75 cm Innenlänge reicht ein ausgestreckter Schwanz bis unter die Tür. Rechnung: `sim/schwanz.py`, `docs/07`.
- **Hintere Tür statt Rückwand** (Vorgabe 02.11.2026: Katze von beiden Seiten herausholen). Gleiche Tür und Führungen wie vorn, Heckbrett mit gleicher Öffnung wie das Stirnbrett. Kein automatischer Mechanismus: je Seite ein **Steckbolzen** per Hand, oben = verriegelt (über der Tür), unten = hält die offene Tür. Elektronik deshalb auf dem Dach.
- **Hubmagnet auf dem Dach** direkt hinter dem Stirnbrett (Vorgabe 02.11.2026: nichts ragt nach vorn über die Falle). Sein Riegelstift (**Zughubmagnet**, stromlos ausgefahren) läuft durch eine Bohrung im Stirnbrett, hält die gespannte Tür und liegt bei geschlossener Tür über ihr, das ist die Aushebelsicherung. Strom fließt nur beim Auslösen.
- Vorläufig angenommen, noch nicht bestätigt: Öffnung 19 × 22 cm, Spanplatte 19 mm, Polycarbonat 4 mm, Nuten 5 × 8 mm, Lüftungslöcher Ø 10 mm. Der Hubmagnet ist noch nicht gewählt.
- **CAD-Aufbau (ab Rev. 11):** Jedes Teil ist eine eigene Komponente mit einem Körper, gruppiert in `Geruest_Spanplatte`, `Polycarbonat`, `Druckteile`, `Kaufteile`, `Referenz`. STEP je Teil mit `STEP_EXPORT = True` im Skript. Neue Teile in `GRUPPEN` eintragen. Zuschnitt-Zeichnungen (Polycarbonat: PDF und DXF, Spanplatte: PDF mit Nuten und Ausschnitten, Boden mit eigenem Blatt für die Unterseite) erzeugt `python3 cad/Kastenfalle/zuschnitt.py` aus dem Skript; nach Modelländerungen neu erzeugen.
- Kein Stahlgitter: Für den Ring um den Napf ist das günstig. Napf aus Kunststoff oder Keramik.
- **Verschraubung (Rev. 10/12):** Dach mit Spax 4 × 20 in die Oberholme, Löcher Ø 7 (Wärmedehnung), Karosseriescheiben, Halbrund- oder Linsenkopf. Führungsschienen mit Spax 4 × 25, vorn und hinten je Seite eine 4 × 50 durch Führung und Stirn- bzw. Heckbrett in den Oberholm. Boden von unten mit je Wange einer Spax 4 × 50 (Senkkopf) in Stirn- und Heckbrett, 106 mm neben der Mitte (Rev. 12); mehr passt nicht wegen Seitenwandnut und unterster Führungsschraube. Bohrplan in `docs/07`.
- **Antennen außen am Kasten** (Vorgabe 31.10.2026), im Innenraum nur der Napf. **Stand 12.11.2026 (Rev. 13, Vorgabe: Antenne in den Boden fräsen): Dachantenne 100 × 100 mm, Mitte 50 cm hinter dem Stirnbrett, plus Bodenspule.** Das Dach liest schon beim Hereinlaufen, weil die Katze sich unter dem 25-cm-Dach duckt. Die **Bodenspule** ist eine selbst gewickelte Ringspule Ø 20 cm (Startwert 34 Windungen für 580 µH) in einer Kreisnut 5 × 13 mm in der **Unterseite** des Bodens, 6 mm bleiben oben stehen, die Oberseite bleibt glatt. Mitte 640 mm hinter dem Stirnbrett (4 cm vor der Napfmitte), Zuleitungsnut 5 × 6 mm zur linken Bodenkante vor dem Heckbrett. Sie liest am Napf (laut `python3 vergleich.py --boden` besser als Dach plus Seite), aber nicht beim Hereinlaufen und kaum auf Metalluntergrund. Die gekaufte Antenne genau unter der Napfmitte wäre schlechter als das Dach. Die Seitenantenne links (bisheriger Plan, `--kasten`) bleibt als Alternative ausgeblendet im Modell. Stufe 2: Rahmenspule außen um den Kasten (ca. 25 Windungen, ein Modul). Die Rückwand fällt durch. Induktivität der vorhandenen Antennen ist noch nicht gemessen: vor dem Fräsen Vorversuch (`docs/06`, Schritt 11). Details in `docs/07` (Bodenspule) und `docs/08`. Im CAD-Modell als `REF_`-Platzhalter, dazu Lichtschranken A und B. Ring innen und Rahmenspule sind ausgeblendet.

## Offene Entscheidungen (nicht eigenmächtig festlegen, nachfragen)

1. **Lesemodul:** WL-134 (Reichweite, ca. 120 mA @ 9 V, Referenz der Simulation) oder Priority 1 Design RFIDRW-E-TTL (38 mA, aber laut Listing 0 °C Untergrenze).
2. **Ausgabe:** E-Paper an der Falle, BLE an eine iPhone-App, oder LTE-M/LoRaWAN für unbeaufsichtigte Fallen.
3. **Lesen vor dem Auslösen** (registrierte Katzen nicht fangen): Entscheidung des Vereins. Konzept für die Kastenfalle in `docs/08`: zwei eigene IR-Lichtschranken (940 nm, 38 kHz moduliert) strahlen von außen durch das Polycarbonat, A am Eingang, B am Napf. Der ESP32 schaltet den Hubmagneten selbst. Betriebsart A fängt jede Katze und meldet die Nummer, Betriebsart B fängt nur ohne Chip. Noch nichts gebaut.
4. **Kastenfalle:** Annahmen aus `docs/07` (Öffnung, Plattenstärke, Nutmaße, Lochgröße), Wahl des Hubmagneten, wer auslöst (Funk, Lichtschranke, ESP32).

## Nächste Schritte

1. Lesemodul und **Test-Transponder** (beide Größen) besorgen. **30.10.2026:** Ein Testmodul ist bestellt (26 × 26 mm, Antenne 74 × 54 mm, 5 V, Typ unbekannt). Dazu gibt es einen Prüfstand in `cad/ChipLeser_Pruefstand` (Fusion-Skript, ESP32 ideaspark mit Display). **31.10.2026:** Zusätzlich vorhanden: 2 Lesemodule ZOCORFID ZC-134, Bauart WL-134, mit je einer Antenne 97 × 97 mm (anfangs als 100 × 100 mm notiert). Laut Bestellseite (ungeprüft) 5–9 V, 9 V empfohlen, 120 mA, TTL. Induktivität ungemessen. Beschaltung in `firmware/tischtest`.
2. Tischtest: UART-Ausgabe lesen, Nummernformat gegen den Aufdruck prüfen. Firmware dafür: `firmware/tischtest` (PlatformIO; Taster öffnet ein Lesefenster, Nummer live aufs Display, Rohbytes über USB). **07.11.2026:** Ein ZC-134 liest einen 1,4 × 8-mm-Testchip, aber nur auf 1–3 mm (9 V Labornetzteil, ca. 0,15 A). Diesen Wert nicht zur Kalibrierung verwenden, Fehlersuche in `docs/06`. **12.11.2026:** Mit Labornetzteil deutlich geringere Reichweite als mit 9-V-Block, für Messungen nur Batterie oder Akku direkt am Modul.
3. Freifeld-Reichweite messen und das Modell kalibrieren (Händlerangabe 18 cm). Für den Lesetest an einer Katze gibt es `cad/ChipLeser_Katzentest` (Antennenhalter, Modulhalter und 9-V-Block auf einer Platte, ohne ESP32, Lesung über die LED des Moduls).
4. Ring wickeln, abgleichen, provisorisch in der Falle testen (Transponder am Holzstab, waagerecht in Laufrichtung).
5. Erst danach: Ringhalter als Fusion-Skript (Drahtnut, Bodenbefestigung) und die eigentliche Firmware für die Falle (`firmware/`, ESP32, Deep Sleep).

## Arbeitsregeln für dieses Repo

- **Erst messen, dann drucken.** Die Simulation vergleicht Varianten, absolute Reichweiten kommen aus Messungen.
- Händlerangaben (Reichweite, Strom) sind **ungeprüft**. Als solche kennzeichnen, bis sie gemessen sind.
- Neue Messergebnisse in `docs/06-testplan.md` eintragen. Weicht die Messung von der Simulation ab, `sim/` anpassen und `docs/05` aktualisieren.
- Die Fallenelektronik des Vereins nicht umbauen. Das Chip-Modul muss sich rückstandslos entfernen lassen.
- Sicherheit der Tiere geht vor: keine erreichbaren Kabel, keine Kanten, keine Teile, die eine Katze verletzen oder die Falltür blockieren können.
- **An allem, was sich bewegt (Tür, Riegel), Spalte zu festen Kanten nachrechnen.** Entweder setzt die Tür flach auf (kein Spalt), oder der Spalt ist so groß, dass nichts gequetscht wird (Finger nach ISO 13854: mindestens 25 mm). Alles dazwischen ist eine Scherstelle. Im Zweifel nicht auslösen.
- Simulation: `cd sim && python3 feldmodell.py && python3 vergleich.py` (nur numpy). `feldmodell.py` enthält einen Selbsttest. Schwanzschutz der Kastenfalle: `python3 schwanz.py` (ohne numpy).
