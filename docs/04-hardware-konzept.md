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

Das Blockschaltbild zeigt die Vereinsfalle. Die Schaltung der Eigenbau-Falle mit Lichtschranke, Kamera und LTE steht in [10](10-schaltung.md).

## Lesemodul: Kandidaten

| Modul | Daten | Bewertung |
|---|---|---|
| **WL-134** | FDX-B ISO 11784/85, UART TTL, 5–9 V, **ca. 120 mA @ 9 V**, Modul 35 × 36 mm (laut Nutzer 33 × 33 mm), Antenne 97 × 97 mm (im Prüfstand braucht sie eine 100,5 mm lange Nut) / **580 µH**, mehrere wählbare Resonanzkondensatoren, Lese-LED, −40 … +80 °C. Händler: 2 × 12-mm-Glaschip **> 18 cm**, 30-mm-Ohrmarke > 36 cm. Schaltnetzteile/DC-DC verringern laut Händler die Reichweite. Preis ca. 29 € (eBay). Ein anderer Händler nennt 14 cm. **Nutzerbericht** (circuitsonline.net, implantierbarer Glaschip): ca. **18 cm bei 9 V, 16 cm bei 5 V**. Arduino-Forum: 8–15 cm, Modul und Antenne dort nicht immer klar. Software: ESPHome-Komponente `wl_134`, Arduino-Bibliothek Makuna/Rfid134 | **Empfehlung (30.10.2026).** Gute Reichweite, hoher Verbrauch. Passt direkt an den 2S-Akku, Ringwindungen für 580 µH stehen in [05](05-antenne.md) |
| **Priority 1 Design RFIDRW-E-TTL** | 125/134 kHz, ISO 11784/11785 (FDX-B und HDX), Lesen/Schreiben, **38 mA**, 66 × 37 mm, ca. 45 $. Betriebstemperatur laut Listing **0 … 85 °C**, im Winter draußen kritisch! Die Treiberfrequenz folgt der Antennenresonanz (100–150 kHz), ein Befehl misst die Betriebsfrequenz, das hilft beim Abstimmen eigener Spulen. Hersteller: **> 5 cm** (TIRIS-Tags) mit der kleinen Spule RFIDCOIL-49A, empfindlich gegen Rauschen auf der Versorgung | Sparsam, aber die Reichweite ist unklar und laut Hersteller deutlich kleiner als beim WL-134. Nur wenn der Verbrauch entscheidet, und dann erst in der Testbox messen. Ausgabeformat prüfen: Im Arduino-Forum wurde berichtet, dass die ausgegebene Nummer anders dargestellt wird als die auf dem Tag gedruckte, eventuell ist eine Umrechnung von Länder-/Herstellercode und Nummer nötig. |
| **DONGKER, 26 × 26 mm** (Testmodul, bestellt) | FDX-B ISO 11784/85, UART TTL 9600 Baud, **5 V**, < 50 mA, Modul 26 × 26 × 11 mm inklusive Stiftleiste, Antenne 74 × 54 × 1,5 mm (Induktivität unbekannt). Händler: Ohrmarke 6 cm, Fußring 4 cm; Listing eines ähnlichen Moduls: 2 × 12-mm-Glaschip 4 cm. Pinliste des Händlers: 1 GND, 2 VCC, 3 NC, 4 TXD, 5 NC, 6 NC, 7 L1, 8 L2 (L1/L2 = Antenne). Auf der Platine sind das die 6-polige Stiftleiste J1 (Pin 1–6) und gegenüber die 2-polige J3 (Pin 7–8, Antenne). Die Stifte sind nicht beschriftet: Lage von Pin 1 per Durchgangsprüfung bestimmen (siehe [Firmware-README](../firmware/tischtest/README.md)). Nur TXD, also keine Befehle an das Modul. Alles ungeprüft | Günstig zum Testen, für den Tischtest am [Prüfstand](../cad/README.md). Für den Ring laut Modell erst ab ca. 6 cm Freifeld-Reichweite (2 × 12 mm) brauchbar, mit 4 cm zu schwach, siehe [09](09-testbox.md). Braucht 5 V, am 2S-Akku also einen LDO. Vor dem Anschluss an den ESP32 den Pegel am TX-Pin messen: Bei 5 V braucht es einen Spannungsteiler, die ESP32-Eingänge vertragen nur 3,3 V. |
| **Vorhandene Module mit Antenne 100 × 100 mm** (2 Stück seit 31.10.2026, inzwischen bestimmt: ZOCORFID ZC-134, Bauart WL-134, Antenne 97 × 97 mm, siehe Zeile WL-134) | FDX-B 134,2 kHz, **9-V-Eingang**, Ausgabe per UART. **Gemessen 07.11.2026:** ca. 0,15 A bei 9 V (Anzeige Labornetzteil), liest einen 1,4 × 8-mm-Testchip, aber nur auf 1–3 mm. TXD in Ruhe ca. 6 V (bei 9 V Versorgung), Teiler 1 kΩ / 1 kΩ. Induktivität, Resonanzeinstellung und Ausgabeformat noch unbekannt | Reichweite weit unter Erwartung, vermutlich ein Fehler im Aufbau: [Fehlersuche](06-testplan.md#fehlersuche-reichweite-viel-zu-gering) |
| Agrident ABR200 (OEM-Modul, Agrident GmbH, Barsinghausen) | FDX-B, HDX, ISO 14223. UART 3,3 V und USB. Versorgung 5 V oder 2,2–4,5 V (Li-Ion direkt, eingebauter Step-up-Wandler), bis 1,7 W bei aktivem Feld, Standby < 1 µA. Hersteller: 25 cm mit 30-mm-Transpondern und 100-mm-Ferritantenne, 22 cm mit 75-mm-Ferritantenne. Preis auf Anfrage | Profi-Alternative mit Datenblatt, falls das WL-134 enttäuscht. Teuer, hoher Verbrauch, keine Angabe für Glaschips. Ob eine Ringantenne geht, beim Hersteller erfragen |
| Promag RF310 (134,2 kHz) | Lesereichweite bis 30 mm | Zu kurz |
| RDM6300, RC522 | 125 kHz bzw. 13,56 MHz | **Ungeeignet**, siehe [03](03-chip-grundlagen.md) |
| Stationäre Nutztier-Leser | Große Reichweite bei Ohrmarken | Teuer und stromhungrig, bei kleinen Glaschips im Nacken kaum Vorteil |
| Selbstbau mit Analog-Frontend (z. B. EM4095) | Volle Kontrolle | Viel Aufwand, dieselbe Physik |

**Beim Modulwechsel:** Jedes Modul ist auf eine bestimmte Antenneninduktivität abgestimmt. Die Windungszahl des Rings ans Datenblatt des Moduls anpassen.

**Stand der Planung (20.10.2026):** Noch keine Kaufentscheidung dokumentiert. Die Empfehlung lautet: Mit dem Ring um den Napf reicht ein sparsames Modul wie das RFIDRW-E-TTL, sein Temperaturbereich muss aber geprüft werden. Das WL-134 ist die Referenz der Simulation (bekannte Antennendaten) und eine gute Wahl, wenn die Reichweite im Test knapp wird. *Überholt, siehe 30.10.2026.*

**21.10.2026:** Zum Testen ist das DONGKER-Modul bestellt. Damit werden Datenformat, Test-Transponder und Messverfahren geklärt und die Reichweite in der Testbox gemessen ([09](09-testbox.md)). Die Entscheidung für das endgültige Modul bleibt offen, bis gemessen ist.

**30.10.2026, Empfehlung: WL-134 mit 97 × 97-mm-Antenne.** Laut `python3 kalibrierung.py --antenne 97x97` braucht der Ring damit eine Freifeld-Reichweite (2 × 12 mm, längs) von ca. **6,6 cm** für eine Feldreserve ≥ 2 im Median und ca. **10 cm** für ≥ 2 an allen Nackenpositionen beim Fressen. Der Nutzerbericht (18 cm bei 9 V, 16 cm bei 5 V) liegt deutlich darüber, die schwächeren Forumswerte (8–15 cm) zumindest über der Grenze für den Median. Das WL-134 läuft direkt am 2S-Akku, die Antenneninduktivität ist bekannt, und es gibt fertige Software. Der höhere Strom stört nur bei Dauerbetrieb (Lesen vor dem Auslösen). Das RFIDRW-E-TTL ist sparsamer, seine Reichweite aber unklar, die frühere Empfehlung dafür ist damit überholt. **Abnahme in der Testbox:** d_max ≥ 10 cm. Die Kaufentscheidung trifft der Entwickler.

## Stromversorgung

- **9-V-Blöcke der Falle nicht mitbenutzen.** Bei 120 mA wären sie in wenigen Stunden leer, außerdem soll die Fallenschaltung unabhängig bleiben.
- **Akku 2S Li-Ion** (6,0–8,4 V über die Entladung): liegt im Bereich 5–9 V des WL-134 und versorgt das Modul **direkt, ohne Schaltregler**.
- Ein Modul, das nur **5 V** verträgt (z. B. das DONGKER-Testmodul), bekommt stattdessen einen **5-V-Linearregler (LDO)** am Akku, ebenfalls ohne Schaltregler.
- ESP32 über einen eigenen LDO-Regler, z. B. 3,3 V.
- **Betrieb:** ESP32 im Deep Sleep. Der Optokoppler am Hubmagneten weckt ihn beim Auslösen. Danach Lesemodul einschalten (Highside-Schalter/MOSFET) und **einige Minuten** lesen, dann wieder schlafen.
- **Optokoppler:** Vorwiderstand passend zur (noch zu messenden) Spannung am Hubmagneten, Freilauf beachten. Die Spannung am Magneten ist **noch nicht gemessen**.

### Akkugröße (Abschätzung, 05.11.2026)

**Ergebnis:** Für das Lesegerät reicht **2S1P aus zwei 18650-Zellen** (je ca. 3,5 Ah, zusammen 7,4 V und ca. 26 Wh, nebeneinander ca. 40 × 75 mm). Bei zwei Auslösungen pro Tag hält das gut zwei Monate, **vorausgesetzt, der Ruhestrom bleibt unter ca. 50 µA**. Die Ströme sind Datenblatt- und Händlerwerte. Den Strom des Lesers misst Messreihe M5 in der Testbox ([09](09-testbox.md)).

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
| Zusätzlich Lichtschranke dauernd an (ca. 16 mA) | ca. 420 mAh | ca. 7 Tage | ca. 13 Tage |
| Zusätzlich Lichtschranke gepulst (ca. 0,2 mA) | ca. 42 mAh | ca. 67 Tage | ca. 124 Tage |
| Lesen vor dem Auslösen im Dauerbetrieb (ca. 130 mA) | ca. 3,1 Ah | unter 1 Tag | ca. 2 Tage |

Faustformel: Tage = nutzbare Kapazität / (Ruhestrom × 24 h + Auslösungen pro Tag × 16 mAh + Selbstentladung).

- **Der Ruhestrom entscheidet, nicht der Leser.** Ein typisches ESP32-Entwicklerboard (Power-LED, USB-Wandler, AMS1117) zieht im Tiefschlaf 5–15 mA. Deshalb ein eigenes LDO mit wenigen µA Ruhestrom, das 8,4 V verträgt (z. B. MCP1703A-3302 oder HT7333), keine Power-LED und kein dauerhaft versorgter USB-Wandler. Den Ruhestrom mit dem Multimeter nachmessen.
- **Lichtschranke der Eigenbau-Falle:** Läuft sie dauernd am selben Akku, verbraucht sie mehr als alles andere. Gepulst fällt sie kaum ins Gewicht, siehe nächster Abschnitt. Der Hubmagnet bekommt nur einen kurzen Puls, das zählt nicht.
- **Lesen vor dem Auslösen** im Dauerbetrieb bräuchte ca. 23 Wh pro Tag: im Sommer ein Solarmodul von ca. 10 W, im Winter eher 40–50 W und einen deutlich größeren Akku. Sparsamer wäre ein Sensor am Eingang, der den Leser nur weckt, wenn ein Tier hineingeht. In der Eigenbau-Falle übernimmt die Lichtschranke diese Rolle ([10](10-schaltung.md)). Ob überhaupt vor dem Auslösen gelesen wird, entscheidet der Verein.
- **Kamera und LTE** in der Eigenbau-Falle (05.11.2026): Jede Sitzung (Foto und Meldung, ca. 1,5 min) kostet ca. 10 mAh, bei schlechtem Netz ca. 20 mAh. Beim Warten mit 3 Statusbildern am Tag hält 2S1P ca. 70 Tage, mit einer Auslösung am Tag und Kontrollbildern ca. 4 Wochen. Für den **Fernstart** per SMS oder Anruf bleibt das Modem in Bereitschaft im Netz (geschätzt 5–10 mA). **Vorgabe (05.11.2026): Ein Einsatz dauert höchstens ca. 30 h, danach wird geladen.** Ein Einsatz braucht damit ca. 0,35–0,55 Ah. Als Akku dient ein wechselbarer Kamera-Akku im NP-F-Format (7,2 V wie 2S, mit Schutzschaltung, Laden per USB-C), der außen in einem Fach steckt. Schon der kleinste reicht mit Reserve, ein Solarmodul ist nicht nötig. Strombilanz in [10](10-schaltung.md).
- **Zum Akku:** Markenzellen (z. B. Samsung 35E, LG MJ1), 2S-Schutzplatine (BMS) und Sicherung, Balancer-Anschluss zum Laden mit einem 2S-Ladegerät. Nicht unter 0 °C laden. Den Akku mindestens 20 cm von der Spule entfernt einbauen, die Zellen haben Stahlbecher (siehe [05](05-antenne.md)). In der Eigenbau-Falle stattdessen ein wechselbarer Kamera-Akku im NP-F-Format, siehe [10](10-schaltung.md).

### Lichtschranke der Eigenbau-Falle (05.11.2026)

Die Eigenbau-Falle löst per **Lichtschranke** aus (Entscheidung des Entwicklers). Läuft sie wie in der Vereinsfalle dauernd, also mit ständig leuchtender IR-LED, braucht sie mehr Strom als alles andere. Außerdem fällt durch die durchsichtigen Wände viel Sonnenlicht auf den Empfänger. Deshalb **gepulst** betreiben: alle 50–100 ms die IR-LED für ca. 50–100 µs einschalten, den Empfänger einmal mit und einmal ohne LED messen und nur die Differenz auswerten. Das blendet Sonnenlicht aus.

Laufzeit mit Lichtschranke (Schätzwerte), Lesegerät mit sparsamem Ruhezustand und 2 Auslösungen pro Tag:

| Lichtschranke | Strom im Mittel | 2S1P | 2S2P |
|---|---|---|---|
| Dauernd an wie in der Vereinsfalle | ca. 16 mA | ca. 7 Tage | ca. 13 Tage |
| Modulierter Empfänger für Lichtschranken (z. B. TSSP4038) mit 38-kHz-Paketen | ca. 0,6 mA | ca. 55 Tage | ca. 100 Tage |
| **Gepulst durch den ULP-Coprozessor des ESP32** | **ca. 0,2 mA** | **ca. 67 Tage** | ca. 124 Tage |
| Gepulst durch einen kleinen Extra-Controller (z. B. ATtiny) | ca. 0,1 mA | ca. 71 Tage | ca. 130 Tage |

**Damit reicht 2S1P.**

- **ULP-Variante:** Der ESP32 bleibt im Tiefschlaf, sein ULP-Coprozessor taktet die LED über einen Transistor und misst den Empfänger mit dem ADC. Erst nach 2–3 unterbrochenen Messungen hintereinander weckt er den Hauptprozessor. Der löst den Hubmagneten aus und schaltet den Leser ein, ein Optokoppler ist in der Eigenbau-Falle nicht nötig. Dafür einen ESP32 mit ULP nehmen: ESP32 oder ESP32-S3 (beim S3 lässt sich der ULP in C programmieren), **nicht den ESP32-C3**, der hat keinen.
- **Extra-Controller:** arbeitet unabhängig von der ESP32-Firmware, die Falle löst also auch aus, wenn der ESP32 hängt. Dafür ist ein zweiter Chip zu programmieren.
- **Sensoren außen an der Wand:** Infrarot geht durch klares Polycarbonat und Acryl. Sender und Empfänger können außen sitzen, die Katze kommt nicht heran und es braucht keine Löcher. Kratzer und Schmutz schwächen das Signal, deshalb die Schwelle relativ zum gemessenen Normalwert setzen, nicht fest.
- **Position:** möglichst weit hinten, kurz vor dem Napf, damit die Katze ganz in der Falle ist, wenn die Tür fällt (Schwanz).
- **Hubmagnet:** einen für 6 V wählen, dann zieht er über die ganze Entladung (6,0–8,4 V) sicher an. Nur kurz pulsen, Freilaufdiode.
- Während der Leser läuft, ist die Lichtschranke aus und stört ihn nicht.
- **Türschranke** (05.11.2026): Eine zweite gepulste Lichtschranke direkt hinter der Tür sperrt das Auslösen, solange etwas in der Tür ist. Sie kostet ca. 0,1 mA zusätzlich, siehe [10](10-schaltung.md).
- **Lichtschranke A am Eingang** (05.11.2026): Eine dritte gepulste Lichtschranke startet eine Videoaufnahme, damit man sieht, welches Tier hereinkommt oder die Falle auslöst. Sie kostet ebenfalls ca. 0,1 mA, jede Aufnahme ca. 10 mAh, siehe [10](10-schaltung.md).

## Ausgabe (Entscheidung offen)

| Option | Wann sinnvoll |
|---|---|
| E-Paper an der Falle | Zeigt die Nummer auch ohne Strom weiter an, einfach |
| Bluetooth LE an eine iPhone-App (Swift) | Wenn jemand in der Nähe wartet |
| LTE-M oder LoRaWAN | Unbeaufsichtigte Fallen: sofortige Nachricht mit Chipnummer |
| LTE mit Kamera | Unbeaufsichtigte Fallen mit Foto der Katze. Mehr Strom pro Meldung (ca. 10 mAh) |

**Eigenbau-Falle (05.11.2026):** Der Entwickler will Kamera und Internet ausprobieren, mit dem vorhandenen SIM7600G-H-4G-HAT (LTE Cat 4), einem Pi Zero 2 W und einer Raspberry-Pi-Kamera. Der ESP32 bleibt die Steuerung und schaltet die Kamera- und Funkeinheit nur bei Bedarf ein. **Abruf (Entscheidung 05.11.2026):** nach dem Auslösen, zu festen Zeiten und per Fernstart (SMS oder Anruf an die SIM der Falle). Schaltung, Ablauf und Strombilanz in [10](10-schaltung.md). **Benachrichtigung (Entscheidung 05.11.2026): SMS (Alarm, Befehle) und E-Mail (Fotos, kurze Videos),** weil nicht alle Mitglieder Telegram haben. Telegram kann zusätzlich laufen. MMS ist in Deutschland seit Juli 2026 in allen Netzen abgeschaltet, WhatsApp ginge nur über ein Meta-Business-Konto.

## Mehrere Antennen

Falls doch mehrere Antennen nötig sind (z. B. eine pro Seite): pro Antenne ein Modul, vom ESP32 **abwechselnd** einschalten (ca. 300 ms), **nie gleichzeitig**.

In der Eigenbau-Falle ohne Gitter reicht eine Zylinderspule um den Fallenkörper. Ein Seitenpaar für quer liegende Chips wäre die zweite Antenne mit eigenem Modul, siehe [05](05-antenne.md).

## Hinweise für den Verein

- **Kein Chip gelesen heißt nicht kein Chip.** Jede gefangene Katze trotzdem mit dem Handlesegerät nachscannen.
- **Lesen vor dem Auslösen** (registrierte Katzen gar nicht erst fangen) wäre technisch möglich und ist eine Entscheidung des Vereins: Vermisste Katzen will er eventuell gerade fangen. Mit Dauerbetrieb des Lesers kostet es ca. 3 Ah pro Tag (siehe Akkugröße). Besser weckt ein Sensor am Eingang den Leser. Konzept für die eigene Kastenfalle in [08](08-erkennung-und-chippruefung.md): Eigene IR-Lichtschranken wecken die Leser, die Leser laufen also nur, solange eine Katze in der Falle ist. Die Antennen sitzen außen am Kasten, der ESP32 schaltet den Hubmagneten selbst.
- Kabel und Antenne für Katzen unerreichbar verlegen, keine scharfen Kanten im Innenraum.
- Für draußen PETG oder ASA statt PLA drucken.
