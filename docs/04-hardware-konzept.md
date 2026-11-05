# 04 – Hardware-Konzept Chip-Lesegerät

**Ziel:** Geht eine Katze in die Falle, wird ihre Chipnummer automatisch ausgelesen und dem Verein angezeigt oder geschickt.

**Grundsatz:** Die bestehende, reparierte Fallenelektronik bleibt **unangetastet**. Das Lesegerät ist ein eigenes Modul mit eigener Stromversorgung und wird nur über einen Optokoppler angebunden.

## Blockschaltbild

```
 Hubmagnet der Falle ──► Optokoppler ──► ESP32 (Weckeingang)
                                             │ UART
                                             ▼
 Ring-Antenne ◄── kurze, verdrillte ──► LF-Lesemodul 134,2 kHz FDX-B
 um den Napf       Zuleitung                 ▲
                                             │ 5–9 V, ohne Schaltregler
                                   Akku 2S Li-Ion (7,4 V nominal)
                                             │
                                             └─► Ausgabe: E-Paper / BLE / LTE-M / LoRaWAN (offen)
```

## Lesemodul: Kandidaten

| Modul | Daten | Bewertung |
|---|---|---|
| **WL-134** | FDX-B ISO 11784/85, UART TTL, 5–9 V, **ca. 120 mA @ 9 V**, Modul 35 × 36 mm, Antenne 97 × 97 mm / **580 µH**, mehrere wählbare Resonanzkondensatoren, Lese-LED, −40 … +80 °C. Händler: 2 × 12-mm-Glaschip **> 18 cm**, 30-mm-Ohrmarke > 36 cm. Schaltnetzteile/DC-DC verringern laut Händler die Reichweite. Preis ca. 29 € (eBay). Ein anderer Händler nennt 14 cm. **Nutzerbericht** (circuitsonline.net, implantierbarer Glaschip): ca. **18 cm bei 9 V, 16 cm bei 5 V**. Arduino-Forum: 8–15 cm, Modul und Antenne dort nicht immer klar. Software: ESPHome-Komponente `wl_134`, Arduino-Bibliothek Makuna/Rfid134 | **Empfehlung (30.10.2026).** Gute Reichweite, hoher Verbrauch. Passt direkt an den 2S-Akku, Ringwindungen für 580 µH stehen in [05](05-antenne.md) |
| **Priority 1 Design RFIDRW-E-TTL** | 125/134 kHz, ISO 11784/11785 (FDX-B und HDX), Lesen/Schreiben, **38 mA**, 66 × 37 mm, ca. 45 $. Betriebstemperatur laut Listing **0 … 85 °C**, im Winter draußen kritisch! Die Treiberfrequenz folgt der Antennenresonanz (100–150 kHz), ein Befehl misst die Betriebsfrequenz, das hilft beim Abstimmen eigener Spulen. Hersteller: **> 5 cm** (TIRIS-Tags) mit der kleinen Spule RFIDCOIL-49A, empfindlich gegen Rauschen auf der Versorgung | Sparsam, aber die Reichweite ist unklar und laut Hersteller deutlich kleiner als beim WL-134. Nur wenn der Verbrauch entscheidet, und dann erst in der Testbox messen. Ausgabeformat prüfen: Im Arduino-Forum wurde berichtet, dass die ausgegebene Nummer anders dargestellt wird als die auf dem Tag gedruckte, eventuell ist eine Umrechnung von Länder-/Herstellercode und Nummer nötig. |
| **DONGKER, 26 × 26 mm** (Testmodul, bestellt 21.10.2026) | FDX-B ISO 11784/85, UART TTL 9600 Baud, **5 V**, < 50 mA, Modul 26 × 26 × 11 mm, Antenne 74 × 54 × 1,5 mm (Induktivität unbekannt). Händler: Ohrmarke 6 cm, Fußring 4 cm; Listing eines ähnlichen Moduls: 2 × 12-mm-Glaschip 4 cm. Alles ungeprüft | Günstig zum Testen. Für den Ring laut Modell erst ab ca. 6 cm Freifeld-Reichweite (2 × 12 mm) brauchbar, mit 4 cm zu schwach, siehe [07](07-testbox.md). Braucht 5 V, am 2S-Akku also einen LDO |
| Agrident ABR200 (OEM-Modul, Agrident GmbH, Barsinghausen) | FDX-B, HDX, ISO 14223. UART 3,3 V und USB. Versorgung 5 V oder 2,2–4,5 V (Li-Ion direkt, eingebauter Step-up-Wandler), bis 1,7 W bei aktivem Feld, Standby < 1 µA. Hersteller: 25 cm mit 30-mm-Transpondern und 100-mm-Ferritantenne, 22 cm mit 75-mm-Ferritantenne. Preis auf Anfrage | Profi-Alternative mit Datenblatt, falls das WL-134 enttäuscht. Teuer, hoher Verbrauch, keine Angabe für Glaschips. Ob eine Ringantenne geht, beim Hersteller erfragen |
| Promag RF310 (134,2 kHz) | Lesereichweite bis 30 mm | Zu kurz |
| RDM6300, RC522 | 125 kHz bzw. 13,56 MHz | **Ungeeignet**, siehe [03](03-chip-grundlagen.md) |
| Stationäre Nutztier-Leser | Große Reichweite bei Ohrmarken | Teuer und stromhungrig, bei kleinen Glaschips im Nacken kaum Vorteil |
| Selbstbau mit Analog-Frontend (z. B. EM4095) | Volle Kontrolle | Viel Aufwand, dieselbe Physik |

**Beim Modulwechsel:** Jedes Modul ist auf eine bestimmte Antenneninduktivität abgestimmt. Die Windungszahl des Rings ans Datenblatt des Moduls anpassen.

**Stand der Planung (20.10.2026):** Noch keine Kaufentscheidung dokumentiert. Die Empfehlung lautet: Mit dem Ring um den Napf reicht ein sparsames Modul wie das RFIDRW-E-TTL, sein Temperaturbereich muss aber geprüft werden. Das WL-134 ist die Referenz der Simulation (bekannte Antennendaten) und eine gute Wahl, wenn die Reichweite im Test knapp wird. *Überholt, siehe 30.10.2026.*

**21.10.2026:** Zum Testen ist das DONGKER-Modul bestellt. Damit werden Datenformat, Test-Transponder und Messverfahren geklärt und die Reichweite in der Testbox gemessen ([07](07-testbox.md)). Die Entscheidung für das endgültige Modul bleibt offen, bis gemessen ist.

**30.10.2026, Empfehlung: WL-134 mit 97 × 97-mm-Antenne.** Laut `python3 kalibrierung.py --antenne 97x97` braucht der Ring damit eine Freifeld-Reichweite (2 × 12 mm, längs) von ca. **6,6 cm** für eine Feldreserve ≥ 2 im Median und ca. **10 cm** für ≥ 2 an allen Nackenpositionen beim Fressen. Der Nutzerbericht (18 cm bei 9 V, 16 cm bei 5 V) liegt deutlich darüber, die schwächeren Forumswerte (8–15 cm) zumindest über der Grenze für den Median. Das WL-134 läuft direkt am 2S-Akku, die Antenneninduktivität ist bekannt, und es gibt fertige Software. Der höhere Strom stört nur bei Dauerbetrieb (Lesen vor dem Auslösen). Das RFIDRW-E-TTL ist sparsamer, seine Reichweite aber unklar, die frühere Empfehlung dafür ist damit überholt. **Abnahme in der Testbox:** d_max ≥ 10 cm. Die Kaufentscheidung trifft der Entwickler.

## Stromversorgung

- **9-V-Blöcke der Falle nicht mitbenutzen.** Bei 120 mA wären sie in wenigen Stunden leer, außerdem soll die Fallenschaltung unabhängig bleiben.
- **Akku 2S Li-Ion** (6,0–8,4 V über die Entladung): liegt im Bereich 5–9 V des WL-134 und versorgt das Modul **direkt, ohne Schaltregler**.
- Ein Modul, das nur **5 V** verträgt (z. B. das DONGKER-Testmodul), bekommt stattdessen einen **5-V-Linearregler (LDO)** am Akku, ebenfalls ohne Schaltregler.
- ESP32 über einen eigenen LDO-Regler, z. B. 3,3 V.
- **Betrieb:** ESP32 im Deep Sleep. Der Optokoppler am Hubmagneten weckt ihn beim Auslösen. Danach Lesemodul einschalten (Highside-Schalter/MOSFET) und **einige Minuten** lesen, dann wieder schlafen.
- **Optokoppler:** Vorwiderstand passend zur (noch zu messenden) Spannung am Hubmagneten, Freilauf beachten. Die Spannung am Magneten ist **noch nicht gemessen**.

### Akkugröße (Abschätzung, 05.11.2026)

**Ergebnis:** Für das Lesegerät reicht **2S1P aus zwei 18650-Zellen** (je ca. 3,5 Ah, zusammen 7,4 V und ca. 26 Wh, nebeneinander ca. 40 × 75 mm). Bei zwei Auslösungen pro Tag hält das gut zwei Monate, **vorausgesetzt, der Ruhestrom bleibt unter ca. 50 µA**. Die Ströme sind Datenblatt- und Händlerwerte. Den Strom des Lesers misst Messreihe M5 in der Testbox ([07](07-testbox.md)).

| Verbraucher | Strom | Dauer | Ladung |
|---|---|---|---|
| Ruhezustand: ESP32 im Tiefschlaf (10–20 µA), LDO (2–4 µA), Schutzplatine (ca. 10 µA), Spannungsteiler (ca. 5 µA) | ca. 40 µA | dauernd | ca. 1 mAh pro Tag |
| Selbstentladung 2S1P (ca. 3 % im Monat) | | | ca. 3,5 mAh pro Tag |
| WL-134 nach dem Auslösen | ca. 120 mA (Händler, ungeprüft) | 5 min | 10 mAh |
| ESP32 aktiv, mit BLE | ca. 50 mA | 5 min | 4 mAh |
| Meldung per LTE-M, falls gewählt (E-Paper und LoRaWAN deutlich weniger) | | | ca. 2 mAh |
| **Summe pro Auslösung** | | | **ca. 16 mAh** |

Laufzeit mit 80 % der Nennkapazität (Kälte, Reserve):

| Szenario | Verbrauch pro Tag | 2S1P (2,8 Ah nutzbar) | 2S2P (5,6 Ah nutzbar) |
|---|---|---|---|
| **Lesegerät, sparsamer Ruhezustand, 2 Auslösungen pro Tag** | ca. 37 mAh | **ca. 75 Tage** | ca. 140 Tage |
| Wie oben, aber ESP32-Entwicklerboard (Ruhestrom ca. 10 mA) | ca. 275 mAh | ca. 10 Tage | ca. 20 Tage |
| Zusätzlich Lichtschranke dauernd an (ca. 20 mA) | ca. 520 mAh | ca. 5 Tage | ca. 11 Tage |
| Zusätzlich Lichtschranke gepulst (ca. 1 mA) | ca. 60 mAh | ca. 46 Tage | ca. 87 Tage |
| Lesen vor dem Auslösen im Dauerbetrieb (ca. 130 mA) | ca. 3,1 Ah | unter 1 Tag | ca. 2 Tage |

Faustformel: Tage = nutzbare Kapazität / (Ruhestrom × 24 h + Auslösungen pro Tag × 16 mAh + Selbstentladung).

- **Der Ruhestrom entscheidet, nicht der Leser.** Ein typisches ESP32-Entwicklerboard (Power-LED, USB-Wandler, AMS1117) zieht im Tiefschlaf 5–15 mA. Deshalb ein eigenes LDO mit wenigen µA Ruhestrom, das 8,4 V verträgt (z. B. MCP1703A-3302 oder HT7333), keine Power-LED und kein dauerhaft versorgter USB-Wandler. Den Ruhestrom mit dem Multimeter nachmessen.
- **Lichtschranke der Eigenbau-Falle:** Läuft sie dauernd am selben Akku, verbraucht sie mehr als alles andere. Besser gepulst (IR-LED kurz takten) oder eine Trittplatte mit Mikroschalter, die keinen Ruhestrom braucht. Der Hubmagnet bekommt nur einen kurzen Puls, das fällt nicht ins Gewicht.
- **Lesen vor dem Auslösen** im Dauerbetrieb bräuchte ca. 23 Wh pro Tag: im Sommer ein Solarmodul von ca. 10 W, im Winter eher 40–50 W und einen deutlich größeren Akku. Sparsamer wäre ein Sensor am Eingang, der den Leser nur weckt, wenn ein Tier hineingeht. Ob überhaupt vor dem Auslösen gelesen wird, entscheidet der Verein.
- **Zum Akku:** Markenzellen (z. B. Samsung 35E, LG MJ1), 2S-Schutzplatine (BMS) und Sicherung, Balancer-Anschluss zum Laden mit einem 2S-Ladegerät. Nicht unter 0 °C laden. Den Akku mindestens 20 cm von der Spule entfernt einbauen, die Zellen haben Stahlbecher (siehe [05](05-antenne.md)).

## Ausgabe (Entscheidung offen)

| Option | Wann sinnvoll |
|---|---|
| E-Paper an der Falle | Zeigt die Nummer auch ohne Strom weiter an, einfach |
| Bluetooth LE an eine iPhone-App (Swift) | Wenn jemand in der Nähe wartet |
| LTE-M oder LoRaWAN | Unbeaufsichtigte Fallen: sofortige Nachricht mit Chipnummer |

## Mehrere Antennen

Falls doch mehrere Antennen nötig sind (z. B. eine pro Seite): pro Antenne ein Modul, vom ESP32 **abwechselnd** einschalten (ca. 300 ms), **nie gleichzeitig**.

In der Eigenbau-Falle ohne Gitter reicht eine Zylinderspule um den Fallenkörper. Ein Seitenpaar für quer liegende Chips wäre die zweite Antenne mit eigenem Modul, siehe [05](05-antenne.md).

## Hinweise für den Verein

- **Kein Chip gelesen heißt nicht kein Chip.** Jede gefangene Katze trotzdem mit dem Handlesegerät nachscannen.
- **Lesen vor dem Auslösen** (registrierte Katzen gar nicht erst fangen) wäre technisch möglich, erfordert aber Dauerbetrieb des Lesers (ca. 3 Ah pro Tag, siehe Akkugröße) oder einen Sensor am Eingang, der den Leser weckt, und ist eine Entscheidung des Vereins: Vermisste Katzen will er eventuell gerade fangen.
- Kabel und Antenne für Katzen unerreichbar verlegen, keine scharfen Kanten im Innenraum.
- Für draußen PETG oder ASA statt PLA drucken.
