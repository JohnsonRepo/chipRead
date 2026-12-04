# ChipRead

Chip-Lesegerät für eine Lebendfalle eines Tierschutzvereins. Wenn eine Streunerkatze in die Falle geht, soll ihre **Mikrochipnummer** (ISO 11784/11785, FDX-B, 134,2 kHz) automatisch ausgelesen und angezeigt oder verschickt werden.

## Stand (13.11.2026)

- ✅ **Lichtschranke der Falle repariert:** gebrochene Lötstelle am Empfänger nachgelötet, die Falle funktioniert wieder. Isolierung und Zugentlastung sind noch offen.
- ✅ **Konzept Chip-Leser:** LF-Lesemodul + ESP32 + eigener Akku, angebunden per Optokoppler am Hubmagneten.
- ✅ **Antennenposition simuliert:** Ein **Ring um den Futternapf** ist klar die beste Lösung, die Decke scheidet aus.
- ✅ **Testmodul bestellt:** DONGKER, 26 × 26 mm, Antenne 74 × 54 mm. Laut Händlerangabe vermutlich zu schwach für den Ring, das klärt die Messung.
- ✅ **Testbox geplant:** Messschiene für reproduzierbare Reichweitenmessungen, Kalibrierung des Modells per `sim/kalibrierung.py` ([`docs/09`](docs/09-testbox.md)). Dazu ein Prüfstand für den Tischtest ([`cad/`](cad/README.md), Firmware in [`firmware/tischtest`](firmware/tischtest/README.md)).
- ✅ **Eigenbau-Falle geplant (30.10.2026):** Holzrahmen und Polycarbonat statt Stahlgitter. Antennenempfehlung damals: eine Zylinderspule um den Fallenkörper (`sim/eigenbau.py`, [`docs/05`](docs/05-antenne.md)).
- 🛠️ **Eigene Kastenfalle (31.10.2026):** innen 75 × 25 × 25 cm (seit 02.12.2026 75 × 33 × 25 cm), Gerüst aus Spanplatte, Dach und Seiten aus Polycarbonat mit Lüftungslöchern und ins Holz eingenutet, vorn Falltür mit Riegel am Hubmagneten, hinten eine zweite Tür zum Herausholen (Steckbolzen per Hand). CAD-Modell, noch nicht gebaut ([`docs/07`](docs/07-kastenfalle.md)).
- 📝 **Konzept Erkennung vor dem Auslösen (31.10.2026):** für die Kastenfalle. IR-Lichtschranken und die zwei 100-mm-Antennen sitzen außen (Dach und linke Seitenwand), der ESP32 löst den Hubmagneten selbst aus ([`docs/08`](docs/08-erkennung-und-chippruefung.md)). Noch nichts gebaut.
- ✅ **Schaltung der Eigenbau-Falle geplant (05.11.2026):** ESP32 mit gepulsten Lichtschranken, Hubmagnet und Leser, dazu Kamera und LTE über Pi Zero 2 W und SIM7600G-H-HAT, nur bei Bedarf eingeschaltet, Fernstart per SMS oder Anruf, Benachrichtigung per SMS und E-Mail, wechselbarer Kamera-Akku, Funkfernbedienung für die Handauslösung, Türschranke als Sicherung, Videoaufnahme, sobald ein Tier hereinkommt ([`docs/10`](docs/10-schaltung.md)).
- 🛠️ **Elektronik im CAD-Modell (05.–12.11.2026, Rev. 12–18):** Elektronikgehäuse vorn auf dem Dach mit Akkufach und Klappe, Kamerahaube mit IR-Strahlern für die Starlight-Kamera Arducam B0423 (Rev. 18), Lesemodul-Gehäuse neben den Antennen, Türschranke hinter der Tür, Hauben für Dach- und Seitenantenne, Abdeckungen der Lichtschranken. Für die Rahmenspule (Stufe 2, per Schalter im Skript) Spulenhalter um den Kasten und Kufen. Kein Lüftungsloch wird zugedeckt, unter der Kamerahaube entfallen zwei ([`docs/07`](docs/07-kastenfalle.md#elektronik-auf-dem-dach-rev-12)).
- 🛠️ **Eingangsspule und breitere Kastenfalle (02.12.2026, CAD Rev. 23):** Eine gekaufte Rahmenantenne (innen frei 35,5 × 36 cm, 2 mm dick) liest mit dem Reader, nach den Tests des Entwicklers viel besser als die übrigen Antennen. Sie sitzt versteckt in einer Nut im Stirnbrett und mit dem unteren Schenkel im Boden, die Katze läuft hindurch. Die Falle ist dafür innen 33 statt 25 cm breit, Dach-, Seiten-, Boden- und Rahmenspule sind entfallen ([`docs/07`](docs/07-kastenfalle.md#eingangsspule-im-stirnbrett-rev-23)).
- 🛠️ **Seitenwände und Dach mit Spiel, Dämpfer an der Tür (02.–03.12.2026, CAD Rev. 24–26):** Seitenwände und Dach stecken ringsum in Nuten mit je 1 mm Luft und weichem Dichtband, sie geben nach, wenn eine Katze dagegenspringt. Die Nut für die Längsseiten des Daches bilden aufgeschraubte Dachleisten mit Falz, Lücken dazwischen lassen Regen ablaufen. Die Tür landet auf 2 mm Moosgummi, darunter bleiben immer 25 mm frei ([`docs/07`](docs/07-kastenfalle.md#dach-in-der-nut-rev-26)).
- 🗄️ **Elektronik und Hubmagnet am Heck, Riegelstange aus GFK (04.12.2026, CAD Rev. 27, am selben Tag durch Rev. 28 abgelöst):** Vorgabe: genug Abstand zwischen der Eingangsspule und elektrischen oder magnetischen Bauteilen. Gehäuse, Akku, Kamerahaube und Hubmagnet stehen jetzt hinten vor dem Heckbrett, 67–72 cm hinter der Spule (Feld dort höchstens 2,3 % der Spulenmitte, vorher über 100 %). Eine GFK-Stange Ø 5 läuft im Rohr über das Dach zur Tür, vorn bleibt nur eine gedruckte Riegelführung. Die Zuleitung der Spule ist ca. 85 cm lang: eingebaut abgleichen. Das Dach hat ein neues Lochbild (95 Löcher). Noch nicht in Fusion gelaufen ([`docs/07`](docs/07-kastenfalle.md#zwischenstand-rev-27-am-heck)).
- 🛠️ **Antenne am Futternapf, Elektronik wieder vorn (04.12.2026, CAD Rev. 28):** Der Test des Entwicklers zeigt, dass ein kurzer Durchgang durch die Spule am Eingang nicht immer für eine Lesung reicht. Jetzt sitzt die Antenne als selbst gewickelte Rahmenspule (21 Windungen für ca. 570 µH) in einem gedruckten Ring außen um den Kasten, 105 mm vor der Napfmitte, wo die Katze einige Sekunden frisst; die Falle stand auf zwei Kufen (seit Rev. 29 Wickelrahmen und Nut im Boden). Laut `sim/napfspule.py` liest sie dort alle Nackenlagen, eine Spule im Heckbrett keine. Die Lichtschranken erkennen die Katze beim Hereinlaufen, ein Vorschlag für Lesen und Auslösen steht in [`docs/08`](docs/08-erkennung-und-chippruefung.md#lesen-am-napf-rev-28). Gehäuse und Hubmagnet stehen wieder vorn, 49–54 cm von der Spule ([`docs/07`](docs/07-kastenfalle.md#napfspule-am-futternapf-rev-28)).
- 🛠️ **Napfspule im Wickelrahmen, Nut im Boden (04.12.2026, CAD Rev. 29):** Vorgabe des Entwicklers: unten eine Nut im Boden statt Kufen, und die Spule darf sich im Halter nicht verformen. Jetzt wird sie in einem engen gedruckten Wickelrahmen auf einem Wickelbrett gewickelt, gemessen und mit Silikon vergossen. Dann kommt sie bei abgenommenem Heckbrett von hinten um den Kasten, unten in eine Nut 6 × 6 mm im Boden, oben auf zwei Auflagen. Die Falle steht wieder flach. Laut Modell liest sie wie in Rev. 28 ([`docs/07`](docs/07-kastenfalle.md#wickelrahmen-und-nut-im-boden-rev-29)).
- 🗄️ **Frästest ohne Falle (13.11.2026, nicht mehr aktuell seit 29.11.2026):** zwei Spanplatten mit von unten eingefräster Antenne, von denen die eigenen Katzen fressen. Eine mit der gekauften Antenne 100 × 100 mm, eine mit einer Ringspule Ø 160 mm auf einem herausnehmbaren Spulenträger. Sie liefern die Reichweite des Moduls und zeigen, ob beim Fressen gelesen wird. CAD-Skript, Fräsplan und Simulation bleiben im Repo, gebaut wird nichts ([`docs/13`](docs/13-fraestest.md)).
- 📝 **Teststation am Napf geplant (20.11.2026):** Eine gedruckte Abdeckung steckt in einer gelaserten Rechtecknut der Spanplatte und klemmt die 97er-Antenne 45° geneigt zwischen zwei Schrägen ein, ihre untere Kante 20 mm tief in einer gelaserten Grube. Oben trägt die Abdeckung Silikonmatte und Napf, die Elektronikbox hängt an der Seite. Der ESP32 speichert die Lesungen und gibt sie per BLE an eine iPhone-App. Damit wird an den eigenen Katzen gemessen, wie eine Antenne unter dem Napf liest ([`docs/11`](docs/11-teststation-napf.md)).
- 📝 **Napfstation geplant (23.11.2026):** komplett gedruckt, 97er-Antenne flach unter einem Sockel mit Napfmulde für den Napf des Entwicklers (Ø 75 unten, Ø 105 oben; Antenne von unten mit einem Antennendeckel gehalten), dahinter die Elektronikbox mit einem VL53L0X, der über den Napf zur Katze schaut. Seitenwände an der Box führen die Katze von vorn an den Napf, wie in der Kastenfalle. Damit wird der Entfernungssensor als Besuchszähler getestet. Seit 26.11.2026 gibt es dazu einen geneigten Sockel für dieselbe Antenne (25°, Napf 20 mm höher) und einen Sockel für die runde Antenne Ø 130 eines zweiten Lesemoduls, die als Erstes getestet wird. Jeweils wird nur der Sockel neu gedruckt ([`docs/12`](docs/12-napfstation.md)).
- ⏳ **Nächster Schritt:** Test-Transponder besorgen, Eingangsspule und Reader nachmessen (Seiten, Wicklung, Zuleitung, Reader-Typ), dann Spulennut und Quernut fräsen und die Kastenfalle bauen. Kamera (Arducam B0423), ESP32-S3-Board und NP-F-Akkus bestellen, die Schaltung auf dem Steckbrett aufbauen und den Strom messen.
- ❓ **Offen:** Modulwahl, Ausgabe an der Vereinsfalle, Lesen vor dem Auslösen (Verein), ob die Kastenfalle ohne Netz scharf gehen darf (Verein).

## Inhalt

| Pfad | Inhalt |
|---|---|
| [`CLAUDE.md`](CLAUDE.md) | Kontext und Arbeitsregeln für Claude Code |
| [`docs/01-falle-bestand.md`](docs/01-falle-bestand.md) | Falle, Elektronik, Lichtschranke |
| [`docs/02-lichtschranke-reparatur.md`](docs/02-lichtschranke-reparatur.md) | Fehler, Diagnose, Reparatur, offene Nacharbeiten, Ersatzteile |
| [`docs/03-chip-grundlagen.md`](docs/03-chip-grundlagen.md) | Haustierchips, Lage am Tier, warum nicht UHF |
| [`docs/04-hardware-konzept.md`](docs/04-hardware-konzept.md) | Lesemodule, Strom, Anbindung, Ausgabe |
| [`docs/05-antenne.md`](docs/05-antenne.md) | Simulationsergebnisse, Ring-Bauvorschlag, Windungszahlen |
| [`docs/06-testplan.md`](docs/06-testplan.md) | Testschritte und Messprotokoll |
| [`docs/07-kastenfalle.md`](docs/07-kastenfalle.md) | Eigene Kastenfalle: Gerüst, Türen vorn und hinten, Riegel, Schwanzschutz, Elektronik auf dem Dach, Zuschnittliste |
| [`docs/08-erkennung-und-chippruefung.md`](docs/08-erkennung-und-chippruefung.md) | Konzept Kastenfalle: Katze per IR-Lichtschranke erkennen, Chip mit Antennen außen prüfen, erst dann auslösen |
| [`docs/09-testbox.md`](docs/09-testbox.md) | Testbox: Bauplan, Verdrahtung, Messablauf, Auswertung |
| [`docs/10-schaltung.md`](docs/10-schaltung.md) | Schaltung der Eigenbau-Falle: Lichtschranken, Hubmagnet, Leser, Kamera und LTE, Pinbelegung, Strombilanz |
| [`docs/11-teststation-napf.md`](docs/11-teststation-napf.md) | Teststation am Napf: Abdeckung in gelaserter Rechtecknut, Spule 45° im Schrägschlitz, untere Kante in einer 20 mm tiefen Grube, Rand für die Matte, Lasern mit CNCjs, Verkabelung ESP32 und Lesemodul, Firmware mit BLE, iOS-App, Messablauf |
| [`docs/12-napfstation.md`](docs/12-napfstation.md) | Napfstation, gedruckt: Antenne flach unter dem Sockel, 25° geneigt im Schrägschlitz oder runde Antenne Ø 130, Napfmulde für den vorhandenen Napf, Elektronikbox mit VL53L0X, Seitenwände, Modell, Zusammenbau, Messablauf |
| [`docs/13-fraestest.md`](docs/13-fraestest.md) | Frästest ohne Falle (nicht mehr aktuell): zwei Spanplatten mit eingefräster Antenne, Erwartung des Modells, Messablauf mit Test-Transponder und Katzen |
| [`docs/quellen.md`](docs/quellen.md) | Datenblätter und Quellen |
| [`cad/`](cad/README.md) | Fusion-Skripte: Prüfstand für das Lesemodul, Halter für den Katzentest, Testplatten mit eingefräster Antenne samt Fräsplan, Kastenfalle mit Elektronikgehäuse, Zuschnitt und Prüfung ohne Fusion |
| [`firmware/tischtest/`](firmware/tischtest/README.md) | ESP32-Firmware für den Tischtest: Chipnummer live aufs Display |
| [`hardware/`](hardware/) | Schaltplan der Eigenbau-Falle als Übersicht (`schaltplan.svg`, erzeugt mit `schaltplan.py`), Schaltplan der Napf- und Teststation (`schaltplan_napfstation.svg`, erzeugt mit `schaltplan_napfstation.py`) und Stückliste (`stueckliste.md`) |
| [`sim/`](sim/) | Feldmodell (Python/numpy) zum Vergleich von Antennenpositionen, Eigenbau-Varianten, Kastenfalle, Teststation, Napfstation, Testplatten (Frästest), Kalibrierung mit Messwerten |
| `docs/fotos/` | Fotos der Falle und der Sensoren |

## Simulation ausführen

```bash
cd sim
pip install -r requirements.txt
python3 vergleich.py
```
