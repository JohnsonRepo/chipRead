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
| **WL-134** | FDX-B ISO 11784/85, UART TTL, 5–9 V, **ca. 120 mA @ 9 V**, Modul 35 × 36 mm, Antenne 97 × 97 mm / **580 µH**, mehrere wählbare Resonanzkondensatoren, Lese-LED, −40 … +80 °C. Händler: 2 × 12-mm-Glaschip **> 18 cm**, 30-mm-Ohrmarke > 36 cm. Schaltnetzteile/DC-DC verringern laut Händler die Reichweite. Preis ca. 29 € (eBay) | Gute Reichweite, hoher Verbrauch |
| **Priority 1 Design RFIDRW-E-TTL** | 125/134 kHz, ISO 11784/11785, Lesen/Schreiben, **38 mA**, 66 × 37 mm. Betriebstemperatur laut Listing **0 … 85 °C**, im Winter draußen kritisch! | Sparsam, für den Ring reicht die Reichweite vermutlich. Ausgabeformat prüfen: Im Arduino-Forum wurde berichtet, dass die ausgegebene Nummer anders dargestellt wird als die auf dem Tag gedruckte, eventuell ist eine Umrechnung von Länder-/Herstellercode und Nummer nötig. |
| **DONGKER, 26 × 26 mm** (Testmodul, bestellt 21.10.2026) | FDX-B ISO 11784/85, UART TTL 9600 Baud, **5 V**, < 50 mA, Modul 26 × 26 × 11 mm, Antenne 74 × 54 × 1,5 mm (Induktivität unbekannt). Händler: Ohrmarke 6 cm, Fußring 4 cm; Listing eines ähnlichen Moduls: 2 × 12-mm-Glaschip 4 cm. Alles ungeprüft | Günstig zum Testen. Für den Ring laut Modell erst ab ca. 6 cm Freifeld-Reichweite (2 × 12 mm) brauchbar, mit 4 cm zu schwach, siehe [07](07-testbox.md). Braucht 5 V, am 2S-Akku also einen LDO |
| Promag RF310 (134,2 kHz) | Lesereichweite bis 30 mm | Zu kurz |
| RDM6300, RC522 | 125 kHz bzw. 13,56 MHz | **Ungeeignet**, siehe [03](03-chip-grundlagen.md) |
| Stationäre Nutztier-Leser | Große Reichweite bei Ohrmarken | Teuer und stromhungrig, bei kleinen Glaschips im Nacken kaum Vorteil |
| Selbstbau mit Analog-Frontend (z. B. EM4095) | Volle Kontrolle | Viel Aufwand, dieselbe Physik |

**Beim Modulwechsel:** Jedes Modul ist auf eine bestimmte Antenneninduktivität abgestimmt. Die Windungszahl des Rings ans Datenblatt des Moduls anpassen.

**Stand der Planung (20.10.2026):** Noch keine Kaufentscheidung dokumentiert. Die Empfehlung lautet: Mit dem Ring um den Napf reicht ein sparsames Modul wie das RFIDRW-E-TTL, sein Temperaturbereich muss aber geprüft werden. Das WL-134 ist die Referenz der Simulation (bekannte Antennendaten) und eine gute Wahl, wenn die Reichweite im Test knapp wird.

**21.10.2026:** Zum Testen ist das DONGKER-Modul bestellt. Damit werden Datenformat, Test-Transponder und Messverfahren geklärt und die Reichweite in der Testbox gemessen ([07](07-testbox.md)). Die Entscheidung für das endgültige Modul bleibt offen, bis gemessen ist.

## Stromversorgung

- **9-V-Blöcke der Falle nicht mitbenutzen.** Bei 120 mA wären sie in wenigen Stunden leer, außerdem soll die Fallenschaltung unabhängig bleiben.
- **Akku 2S Li-Ion** (6,0–8,4 V über die Entladung): liegt im Bereich 5–9 V des WL-134 und versorgt das Modul **direkt, ohne Schaltregler**.
- Ein Modul, das nur **5 V** verträgt (z. B. das DONGKER-Testmodul), bekommt stattdessen einen **5-V-Linearregler (LDO)** am Akku, ebenfalls ohne Schaltregler.
- ESP32 über einen eigenen LDO-Regler, z. B. 3,3 V.
- **Betrieb:** ESP32 im Deep Sleep. Der Optokoppler am Hubmagneten weckt ihn beim Auslösen. Danach Lesemodul einschalten (Highside-Schalter/MOSFET) und **einige Minuten** lesen, dann wieder schlafen.
- **Optokoppler:** Vorwiderstand passend zur (noch zu messenden) Spannung am Hubmagneten, Freilauf beachten. Die Spannung am Magneten ist **noch nicht gemessen**.

## Ausgabe (Entscheidung offen)

| Option | Wann sinnvoll |
|---|---|
| E-Paper an der Falle | Zeigt die Nummer auch ohne Strom weiter an, einfach |
| Bluetooth LE an eine iPhone-App (Swift) | Wenn jemand in der Nähe wartet |
| LTE-M oder LoRaWAN | Unbeaufsichtigte Fallen: sofortige Nachricht mit Chipnummer |

## Mehrere Antennen

Falls doch mehrere Antennen nötig sind (z. B. eine pro Seite): pro Antenne ein Modul, vom ESP32 **abwechselnd** einschalten (ca. 300 ms), **nie gleichzeitig**.

## Hinweise für den Verein

- **Kein Chip gelesen heißt nicht kein Chip.** Jede gefangene Katze trotzdem mit dem Handlesegerät nachscannen.
- **Lesen vor dem Auslösen** (registrierte Katzen gar nicht erst fangen) wäre technisch möglich, erfordert aber Dauerbetrieb des Lesers und ist eine Entscheidung des Vereins: Vermisste Katzen will er eventuell gerade fangen.
- Kabel und Antenne für Katzen unerreichbar verlegen, keine scharfen Kanten im Innenraum.
- Für draußen PETG oder ASA statt PLA drucken.
