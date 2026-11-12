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
| **WL-134** | FDX-B ISO 11784/85, UART TTL, 5–9 V, **ca. 120 mA @ 9 V**, Modul 35 × 36 mm (laut Nutzer 33 × 33 mm), Antenne 97 × 97 mm (im Prüfstand braucht sie eine 100,5 mm lange Nut) / **580 µH**, mehrere wählbare Resonanzkondensatoren, Lese-LED, −40 … +80 °C. Händler: 2 × 12-mm-Glaschip **> 18 cm**, 30-mm-Ohrmarke > 36 cm. Schaltnetzteile/DC-DC verringern laut Händler die Reichweite. Preis ca. 29 € (eBay) | Gute Reichweite, hoher Verbrauch |
| **Priority 1 Design RFIDRW-E-TTL** | 125/134 kHz, ISO 11784/11785, Lesen/Schreiben, **38 mA**, 66 × 37 mm. Betriebstemperatur laut Listing **0 … 85 °C**, im Winter draußen kritisch! | Sparsam, für den Ring reicht die Reichweite vermutlich. Ausgabeformat prüfen: Im Arduino-Forum wurde berichtet, dass die ausgegebene Nummer anders dargestellt wird als die auf dem Tag gedruckte, eventuell ist eine Umrechnung von Länder-/Herstellercode und Nummer nötig. |
| **Bestelltes Testmodul** (30.10.2026, Typ noch unbekannt) | FDX-B 134,2 kHz, Platine 26 × 26 mm, Antenne 74 × 54 × 1,5 mm, **5 V**. Pinliste des Händlers: 1 GND, 2 VCC, 3 NC, 4 TXD, 5 NC, 6 NC, 7 L1, 8 L2 (L1/L2 = Antenne). Auf der Platine sind das die 6-polige Stiftleiste J1 (Pin 1–6) und gegenüber die 2-polige J3 (Pin 7–8, Antenne). Die Stifte sind nicht beschriftet: Lage von Pin 1 per Durchgangsprüfung bestimmen (siehe [Firmware-README](../firmware/tischtest/README.md)). Nur TXD, also keine Befehle an das Modul. Höhe 11 mm inklusive Stiftleiste. Alles Händlerangaben, ungeprüft. Reichweite, Strom und Ausgabeformat unbekannt | Für den Tischtest am [Prüfstand](../cad/README.md). Vor dem Anschluss an den ESP32 den Pegel am TX-Pin messen: Bei 5 V braucht es einen Spannungsteiler, die ESP32-Eingänge vertragen nur 3,3 V. |
| **Vorhandene Module mit Antenne 100 × 100 mm** (2 Stück seit 31.10.2026, inzwischen bestimmt: ZOCORFID ZC-134, Bauart WL-134, Antenne 97 × 97 mm, siehe Zeile WL-134) | FDX-B 134,2 kHz, **9-V-Eingang**, Ausgabe per UART. **Gemessen 07.11.2026:** ca. 0,15 A bei 9 V (Anzeige Labornetzteil), liest einen 1,4 × 8-mm-Testchip, aber nur auf 1–3 mm. TXD in Ruhe ca. 6 V (bei 9 V Versorgung), Teiler 1 kΩ / 1 kΩ. Induktivität, Resonanzeinstellung und Ausgabeformat noch unbekannt | Reichweite weit unter Erwartung, vermutlich ein Fehler im Aufbau: [Fehlersuche](06-testplan.md#fehlersuche-reichweite-viel-zu-gering) |
| Promag RF310 (134,2 kHz) | Lesereichweite bis 30 mm | Zu kurz |
| RDM6300, RC522 | 125 kHz bzw. 13,56 MHz | **Ungeeignet**, siehe [03](03-chip-grundlagen.md) |
| Stationäre Nutztier-Leser | Große Reichweite bei Ohrmarken | Teuer und stromhungrig, bei kleinen Glaschips im Nacken kaum Vorteil |
| Selbstbau mit Analog-Frontend (z. B. EM4095) | Volle Kontrolle | Viel Aufwand, dieselbe Physik |

**Beim Modulwechsel:** Jedes Modul ist auf eine bestimmte Antenneninduktivität abgestimmt. Die Windungszahl des Rings ans Datenblatt des Moduls anpassen.

**Stand der Planung (20.10.2026):** Noch keine Kaufentscheidung dokumentiert. Die Empfehlung lautet: Mit dem Ring um den Napf reicht ein sparsames Modul wie das RFIDRW-E-TTL, sein Temperaturbereich muss aber geprüft werden. Das WL-134 ist die Referenz der Simulation (bekannte Antennendaten) und eine gute Wahl, wenn die Reichweite im Test knapp wird.

## Stromversorgung

- **9-V-Blöcke der Falle nicht mitbenutzen.** Bei 120 mA wären sie in wenigen Stunden leer, außerdem soll die Fallenschaltung unabhängig bleiben.
- **Akku 2S Li-Ion** (6,0–8,4 V über die Entladung): liegt im Bereich 5–9 V des WL-134 und versorgt das Modul **direkt, ohne Schaltregler**.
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
- **Lesen vor dem Auslösen** (registrierte Katzen gar nicht erst fangen) wäre technisch möglich und ist eine Entscheidung des Vereins: Vermisste Katzen will er eventuell gerade fangen. Konzept für die eigene Kastenfalle in [08](08-erkennung-und-chippruefung.md): Eigene IR-Lichtschranken wecken die Leser, die Leser laufen also nur, solange eine Katze in der Falle ist. Die Antennen sitzen außen am Kasten, der ESP32 schaltet den Hubmagneten selbst.
- Kabel und Antenne für Katzen unerreichbar verlegen, keine scharfen Kanten im Innenraum.
- Für draußen PETG oder ASA statt PLA drucken.
