# 15 – Steuerplatine der Kastenfalle (Planung seit 02.12.2026)

Eigene Platine für die Kastenfalle: Chip-Leser, Steuerung, Kamera und Modem auf einer Leiterplatte. Bestellt wird bei PCBWay (bestückt). Ausgangspunkt ist der Entwurf `em4095-esp32-134khz-reader` (Rev 2.0 vom 01.12.2026, Kopie in `hardware/em4095_vorlage_rev2`). Davon bleiben das EM4095-Symbol, der Schwingkreis-Aufbau und die Magnetstufe, der Rest ist neu.

Stand 04.12.2026: Schaltplan, Layout und Fertigungsdateien erzeugt (`hardware/steuerplatine`, Rev 0.1). ERC 0, DRC 0 Fehler, alle Verbindungen verdrahtet (Freerouting). Vor der Bestellung geprüft (03.12.2026). Bestellung bei PCBWay: 5 Platinen, alle bestückt (siehe „Bestellung bei PCBWay“). Gemessen ist bisher nur die Eingangsspule (570 µH). Erzeugt per Python aus `schaltung.py` und `platzierung.py`, siehe README dort.

## Vorgaben des Entwicklers (02.12.2026)

- **Eigene Platine mit EM4095** statt gekaufter Lesemodule: günstiger bei mehreren Fallen (5 Platinen bei PCBWay), echte Bauteile statt möglicher Nachbauten.
- **Nur ein Leser** mit der **Eingangsspule** im Stirnbrett (Rahmen ca. 35,5 × 36 cm, Kastenfalle Rev. 23 auf dem Branch `claude/funny-thompson-iuelxo`, noch nicht in `main`). **Seit 04.12.2026 (Kastenfalle Rev. 28)** ist die Antenne die **Napfspule** am Futternapf, selbst gewickelt auf dieselbe Induktivität (Ziel 570 µH), siehe [Leser](#leser-em4095-mit-eingangsspule). An der Platine ändert sich nichts.
- **Kein Raspberry Pi.** Eine Kamera direkt am ESP32 reicht. Die Arducam B0423 entfällt.
- **SIM7600G-H-HAT direkt am ESP32.**
- **Akku: ca. 10 h pro Einsatz reichen** (bisher 30 h). Damit darf der Leser während des Einsatzes dauernd lesen.
- Das Elektronikfach wird an die Platine angepasst, nicht umgekehrt.

Was gleich bleibt (`docs/10`): NP-F-Akku, Auslösen per Lichtschranke oder Funk (Kippschalter AUTO/FUNK), Türschranke T verhindert das Fallen der Tür, Lichtschranke A startet die Aufnahme, nur der ESP32 schaltet den Hubmagneten, Bedienung nur mit Akku, Taster mit Leuchtring und Kippschalter.

## Blockschaltbild

```
 NP-F-Akku 7,2 V ─ Akkuplatte ─ J1 ─ Sicherung 5 A ─ Verpolschutz ─ VBAT (6,0–8,4 V)
                                                                      │
 USB-C (Flashen, Tischbetrieb) ── Schottky ───────────────────────────┤
                                                                      │
 ├─ U1 Step-down 3,3 V (immer an) ─► ESP32-S3, Port-Expander, Kamera-LDOs
 ├─ U3 LDO 5 V (MCP1703A) ─────────► EM4095 (Leser) ── Schwingkreis ── J2 Eingangsspule
 ├─ U2 Step-down 5 V, EN vom ESP32 ─► J5 SIM7600G-H-HAT (Bereitschaft, Senden)
 ├─ Q Hubmagnet ───────────────────► J3 Hubmagnet (Puls ≥ 0,5 s)
 ├─ Q IR-LEDs der Lichtschranken ──► J6 Sender T, A, hinten (gepulst)
 ├─ Q IR-Strahler der Kamera ──────► J8 IR-Strahler 940 nm
 └─ Q Leuchtring ──────────────────► J9 Taster mit Leuchtring

 ESP32-S3 ── DVP (14 Leitungen) ── J15 Kamera OV7725 mit M12-Objektiv (Reserve: J7, FPC 24-polig)
          ── I²C ── Port-Expander (Leuchtring, IR, Modem PWR/DTR, Sensorversorgung,
                                    AUTO/FUNK, Türkontakt)
          ── ADC ── Lichtschranken T, A, hinten, Akkuspannung
          ── UART, RI ── Modem
```

## Versorgung und Strombilanz

| Schiene | Quelle | Verbraucher | Hinweis |
|---|---|---|---|
| VBAT 6,0–8,4 V | NP-F über J1, Sicherung 5 A, Verpolschutz (P-MOSFET), TVS | alles | |
| 3V3 | Step-down 3,3 V AP63203 (U1, 22 µA Ruhestrom, 2 A) | ESP32-S3, Port-Expander, Lichtschranken-Empfänger, 433-MHz-Empfänger, Kamera | Immer an. Ein LDO wie der MCP1703A reicht nicht mehr, die Kamera braucht mehr als 250 mA |
| 5V_LESER | LDO 5 V MCP1703A-5002 (U3, SOT-223, 250 mA, 2 µA, bis 16 V) | EM4095 | Kein Schaltregler (kostet Reichweite). Verlust bis ca. 0,45 W, SOT-223 mit Kühlfläche |
| 5V_MODEM | Step-down 5 V AP63205 (U2), EN von GPIO 10 (Pulldown, also standardmäßig aus) | HAT | 1000 µF low ESR auf der Platine an J5. Spitzen bis ca. 2 A (Stromgrenze 2,5–3,1 A) |
| Kamera | OV7725 an J15: 3,3 V über Q9 (P-MOSFET). Reserve-FPC J7: LDOs TLV75528 (2,8 V für AVDD und DOVDD) und TLV75515 (1,5 V für DVDD). Beides an GPIO 8 | Kamera | Pulldown: bei jedem Reset aus |

**Strombilanz im Einsatz** (Schätzung, alles am Akku, messen):

| Verbraucher | Strom |
|---|---|
| EM4095 mit Eingangsspule, dauernd | ca. 130 mA |
| ESP32-S3 aktiv ohne Funk, über den Step-down | ca. 25 mA |
| Lichtschranken (gepulst) und 433-MHz-Empfänger | ca. 5 mA |
| Modem in Bereitschaft | ca. 5–10 mA |
| **Summe** | **ca. 170 mA** |
| je Aufnahme mit Upload (Kamera, IR, LTE) | ca. 10 mAh |

Für 10 h mit 5 Aufnahmen also ca. 1,75 Ah. Der **NP-F750** (ca. 3,5 Ah nutzbar) reicht sicher, etwa 20 h. Der NP-F550 wäre knapp.

**Gepulstes Lesen** als Reserve: Ein FDX-B-Telegramm dauert 30,5 ms (128 Bit × 32 Perioden / 134,2 kHz). Feld alle 0,5 s für ca. 0,1 s an spart etwa 100 mA. Die Firmware kann das später, die Schaltung bleibt gleich.

**Modem und Leser gleichzeitig:** Bisher galt „nie gleichzeitig“ (`docs/10`). Mit Dauerlesung muss das Modem für den Fernstart in Bereitschaft bleiben. Getrennte Regler und Filter sollen das ermöglichen. Testen, ob der Leser beim Einbuchen und Senden des Modems Lesungen verliert. Falls ja, pausiert die Firmware das Lesen, solange das Modem sendet.

## Leser: EM4095 mit Eingangsspule

- **EM4095** von EM Microelectronic, 100–150 kHz, Brücke an 5 V. Seine PLL folgt der Resonanz der Antenne. RDY/CLK geht an einen Zähler (PCNT), so zeigt die Firmware die Resonanzfrequenz zum Abgleichen an.
- **Spitzenstrom der Antenne höchstens 250 mA** (Application Note von EM). Vorwiderstand 2 × 47 Ω parallel (umbestückbar). Mit der Eingangsspule (angenommen 585 µH, ca. 7,5 Ω) ergibt das ca. 0,17 A Spitze, Güte ca. 13 und ca. 190 Vss an der Spule. Selbst mit einer Spule ohne Widerstand bleibt es bei ca. 0,22 A Spitze und 210 Vss (Treiberwiderstand 3 Ω laut AN404).
- **Napfspule (seit 04.12.2026, Kastenfalle Rev. 28):** Die Eingangsspule wird ersetzt durch eine selbst gewickelte Rahmenspule am Futternapf, 23 Windungen Kupferlackdraht 0,4 mm, Drahtmitte 346 × 254 mm, ca. 4,0 Ω (Rev. 30; Rev. 29: 21 Windungen, 406 × 294 mm, 4,2 Ω), in einem gedruckten Wickelrahmen gewickelt und mit Silikon vergossen ([07](07-kastenfalle.md#wickelrahmen-und-spulennuten-rev-30)). Sie wird auf dieselben **ca. 570 µH** gewickelt, damit C25/C26 bleiben. Mit ca. 4 Ω liegt der Antennenstrom zwischen den beiden Fällen unten, ca. 0,19 A Spitze, an DEMOD_IN ca. 3,2 Vss (gerechnet mit 4,2 Ω, mit 4,0 Ω kaum anders). Die Zuleitung ist **ca. 0,9 m** lang (verdrillte Litze, im Kabelkanal vom Wickelrahmen nach vorn, ca. 0,92 m). Ihre Kapazität zwischen den Adern (geschätzt 40–60 pF, ungeprüft) liegt parallel zur Spule und senkt die Resonanz um ca. 1 %: Dann eher 2,2 nF + 180 pF statt 220 pF bestücken (freie Plätze), eingebaut abgleichen.
- **Schwingkreis auf der Platine direkt an J2.** Die Zuleitung der Eingangsspule aus dem Stirnbrett ins Elektronikfach war kurz (bis Rev. 27); die der Napfspule ist ca. 0,9 m lang (oben).
  - **Anschluss gelötet statt geklemmt** (Hinweis des Entwicklers 02.12.2026): Der Kupferlackdraht (ca. 0,3 mm, 0,07 mm²) liegt unter dem Mindestquerschnitt einer Schraubklemme (0,14 mm²), die Schraube kann ihn abquetschen, und ein einzelner dünner Draht lockert sich mit Erschütterung und Temperatur. J2 sind deshalb zwei Lötaugen mit je einem Zugentlastungsloch 12,6 mm dahinter: Kabel von unten durch das Loch, dann ins Lötauge.
  - **Empfehlung:** Den Kupferlackdraht nicht bis zur Platine führen. Am Ausgang der Spulennut im Stirnbrett an eine verdrillte Litze (Silikonlitze 0,25–0,5 mm²) löten, Lötstelle mit Schrumpfschlauch isolieren und im Silikon der Nut festlegen. Die Litze geht durch die Vorderwand ins Elektronikfach und wird in J2 gelötet. **Napfspule (Rev. 30):** die Enden kommen verdrillt am rechten Seitenschenkel des Wickelrahmens aus dem Silikon (225 mm über dem Boden), laufen in der Vertiefung unter dem Oberholm nach außen und von unten durch eine Kerbe in den rechten Kabelkanal, dort auf die Litze löten, die Litze durch die Verschraubung M12 in der rechten Stirnseite des Gehäuses. Lackdraht bricht leicht an Knickstellen, und an der Durchführung kann der Lack durchscheuern (Pin 2 führt bis ca. 170 Vss). Danach eingebaut abgleichen, die Litze zählt mit zur Induktivität. **Seit 19.12.2026** statt zweier loser Litzen das runde Kabel LiYY 2 × 0,25 mm² (Adern verseilt, ca. 4 mm): Die Verschraubung M12 (3–6,5 mm) dichtet nur an einem runden Kabel ([Stückliste](../hardware/stueckliste.md)).
  - **Eingangsspule gemessen: 570 µH** (Entwickler, 02.12.2026, Messfrequenz nicht notiert). Für 134,2 kHz braucht es 2467 pF. Davon liefert der Teiler CDV1/CDV2 27 pF, Leitungen, Klemme und Spule geschätzt ca. 15 pF. Bleiben ca. 2425 pF.
  - Bestückt: 2,2 nF (C25) und 220 pF (C26), C0G, 1206, 500 V. Ohne Streukapazität ergibt das 134,8 kHz, mit 15 pF ca. 134,4 kHz.
  - Toleranz der Kondensatoren ± 5 %, also ± 2,5 % Frequenz. Die PLL des EM4095 folgt der Resonanz, für die beste Reichweite trotzdem eingebaut abgleichen (Frequenz an RDY/CLK, Firmware zeigt sie an).
  - Frei zum Abgleichen: drei weitere 1206-Plätze und zwei Plätze für Folienkondensatoren (THT, von Hand lötbar).
  - Damit gehen ca. 300–1000 µH. Vor der Bestückung die Spule mit dem LCR-Meter messen und die Werte festlegen, danach eingebaut abgleichen.
  - Kein Trimmer: Kleine Keramiktrimmer sind meist nur bis 100 V spezifiziert, an der Spule liegen bis ca. 105 V Spitze.
- **DEMOD_IN** über einen kapazitiven Teiler vom heißen Ende der Spule (AN404: CDV2 1–2 nF nach VSS, Signal höchstens ca. 4 Vss, AN403: zwischen VSS + 0,5 V und VDD − 0,5 V): CDV1 27 pF (C0G 500 V), CDV2 1,5 nF, Teiler 1 : 57. Bei ca. 170 Vss an der Spule kommen 3,0 Vss an, bei den höchstens möglichen 210 Vss 3,7 Vss. Bis 03.12.2026 waren 33 pF geplant: Das hätte mit einer sehr niederohmigen Spule und den Toleranzen von Kondensatoren und 5-V-Regler über 4 Vss ergeben.
- Weitere Werte nach AN404: CDEC 100 nF, CDC2 10 nF, CFCAP 10 nF, CAGND 1 µF, 100 nF direkt zwischen DVDD und DVSS. MOD fest an VSS (AN404: Lesen ohne Schreiben).
- **SHD über einen Inverter** (2N7002, 10 kΩ nach 5 V): GPIO 11 High = Feld an. Bei Reset, beim Flashen und im Tiefschlaf zieht 100 kΩ den GPIO auf Low, SHD ist dann High und das Feld aus.
- DEMOD_OUT und RDY/CLK über Teiler 4,7 k / 8,2 k auf 3,3 V. Die Dekodierung übernimmt die RMT-Einheit, nicht eine Interruptroutine.
- **Rückfallebene:** Stiftleiste J10 (5V_LESER, GND, TX) für ein fertiges Lesemodul. Eine Lötbrücke legt dann dessen TX statt DEMOD_OUT an den Eingang, der EM4095 bleibt aus.

## Kamera

**Gewählt (02.12.2026, Vorgabe: möglichst gute Bilder bei wenig Licht): OV7725 auf einer Modulplatine mit M12-Objektivfassung**, angeschlossen an der 2×9-Stiftleiste J15.

| Sensor (vom ESP32-S3 unterstützt) | Auflösung | Pixel | Empfindlichkeit (Datenblatt) |
|---|---|---|---|
| **OV7725** | 640 × 480 | **6,0 µm** | **3,0 V/(lux·s)** |
| OV7670 | 640 × 480 | 3,6 µm | 1,3 V/(lux·s) |
| OV2640 | 1600 × 1200 | 2,2 µm | 0,6 V/(lux·s) |
| OV5640 | 2592 × 1944 | 1,4 µm | kleinere Pixel als OV2640 |

- Der OV7725 ist je Pixel etwa fünfmal so empfindlich wie der OV2640 der üblichen ESP32-Kameras. 640 × 480 reicht, um zu sehen, welches Tier in der Falle ist. Nachtmodus im Sensor: Er senkt bei wenig Licht selbst die Bildrate (bis 1/8) und verstärkt bis 32×.
- **Objektiv ist so wichtig wie der Sensor:** M12-Objektiv **ohne IR-Sperrfilter**, lichtstark (F1,2–F1,6), Brennweite 2,8 mm (ca. 70° waagerecht auf dem 1/4"-Sensor). Die meisten Module werden mit IR-Sperrfilter verkauft: Entweder steckt er im Objektiv (dann ein NoIR-Objektiv kaufen) oder als Glasplättchen in der Fassung (dann herausnehmen).
- IR-Strahler 940 nm wie entschieden, am Ausgang J8 (VBAT, Low-Side-MOSFET, bis 1 A). Die Sensoren sehen 940 nm deutlich schwächer als 850 nm: lieber einen kräftigen Strahler nehmen.
- Kein JPEG im Sensor: Der ESP32 nimmt RGB565/YUV auf und wandelt in JPEG (`esp32-camera` kann OV7725 und `frame2jpg`). Fotoserie oder MJPEG mit wenigen Bildern pro Sekunde. Erstes Bild nach weniger als 1 s.
- **Versorgung:** 3,3 V (AVDD 3,0–3,6 V, Kern 1,8 V intern), RESET aktiv Low, PWDN aktiv High (Datenblatt OV7725 V1.2). J15 bekommt geschaltete 3,3 V (Q9/Q10, an mit GPIO 8 wie die FPC-Kamera, Anlauf ca. 1 ms).
- **J15, Belegung der üblichen OV7670/OV7725-Module (2 × 9, 2,54 mm):** 1 3V3, 2 GND, 3 SIOC, 4 SIOD, 5 VSYNC, 6 HREF, 7 PCLK, 8 XCLK, 9 D7, 10 D6, 11 D5, 12 D4, 13 D3, 14 D2, 15 D1, 16 D0, 17 RESET, 18 PWDN. Die Reihenfolge ist bei manchen Herstellern anders: **vor dem Einstecken mit dem Aufdruck des Moduls vergleichen.** Verbindung mit einem 18-poligen Flachkabel (Buchse–Buchse, 1:1) aus dem Elektronikfach in die Kamerahaube, so kurz wie möglich. Einzelne Dupont-Kabel (Buchse–Buchse) gehen zum Testen. In der Falle die Stecker je Reihe zu einem Block verkleben, denn einzelne rutschen bei Erschütterung ab, und vertauschte 3V3 und GND zerstören das Modul. Möglichst unter 15 cm, bei Bildfehlern XCLK senken (z. B. 10 MHz).
- **Nur Module ohne FIFO kaufen** (Hinweis 04.12.2026): Module mit Bildspeicher AL422B (z. B. ATK-OV7725 von Alientek) haben ebenfalls 2 × 9 Pins, geben aber FIFO-Signale (RCLK, WRST, RRST, OE, WEN) statt XCLK, PCLK und HREF heraus und haben einen eigenen Takt. An J15 funktionieren sie nicht. Erkennbar am Chip AL422B auf der Rückseite. Auch die nackten OV7725-Sensoren mit 24-poligem Flachkabel passen nicht: J15 ist eine Stiftleiste, und an J7 liegen 2,8 V statt der 3,0–3,3 V, die AVDD des OV7725 braucht.
- **Ersatz: OV7670-Modul ohne FIFO** (04.12.2026: Ein OV7725 ohne FIFO ist in Deutschland nicht kurzfristig zu bekommen). Zum Beispiel bei roboter-bausatz.de, sofort lieferbar. Die Belegung ist laut Produktfoto genau wie an J15, das Modul hat eigene Spannungsregler, und `esp32-camera` unterstützt den OV7670. Er ist etwa halb so empfindlich wie der OV7725 (Tabelle oben). Sein Sensor ist kleiner (1/6 Zoll): Mit 2,8 mm sähe er nur ca. 45° waagerecht. Für den geplanten Bildausschnitt braucht er ein M12-Objektiv mit 1,7–1,8 mm ohne IR-Sperrfilter (1,8 mm: ca. 65° × 51°, 1,7 mm: ca. 68° × 54°). Weitwinkelobjektive dieser Größe haben meist F2,0–F2,4. Laut Foto sitzt kein Glas in der Fassung, ein IR-Sperrfilter kann also nur im mitgelieferten Objektiv stecken. Prüfen: die IR-LED einer Fernbedienung mit der Handykamera ansehen, dann das Objektiv davorhalten. Verschwindet der Lichtpunkt, hat es einen Filter. Das Objektiv nach dem Scharfstellen sichern (Tropfen Lack), sonst verstellt es sich, wenn die Tür zuschlägt.
- **Reserve: FPC-Buchse J7** (24-polig, wie ESP32-S3-EYE) für die üblichen ESP32-Kameramodule (OV2640, OV5640 NoIR). Sie hängt an denselben Leitungen. **Immer nur eine Kamera anschließen.**
- FPC-Belegung und Spannungen wie beim ESP32-S3-EYE (Espressif, V2.2): Pin 3 SDA, 5 SCL, 6 RESET, 7 VSYNC, 8 PWDN, 9 HREF, 12 Y9, 13 XCLK, 14 Y8, 16 Y7, 17 PCLK, 18 Y6, 19 Y2, 20 Y5, 21 Y3, 22 Y4, 4 AVDD 2,8 V, 10 DVDD 1,5 V, 11 DOVDD 2,8 V. RESET mit 10 kΩ nach DOVDD, PWDN mit 10 kΩ nach GND, XCLK über 33 Ω.
- Wird die Reserve genutzt: prüfen, ob das Modul dieselbe Belegung hat und auf welcher Seite die Kontakte liegen (Buchse Hirose FH12-24S-0.5SH, FPC-Kabel Typ A oder B).

## Modem: LTE-HAT direkt am ESP32

- UART (TX, RX) mit 3,3 V, dazu RI (Weckquelle), PWR (Ein/Aus-Puls) und DTR (Schlafmodus) über den Port-Expander, alle Leitungen mit 1 kΩ in Reihe. 5 V über U2.
- Internet über PPP mit `esp_modem` von Espressif (unterstützt den SIM7600). Damit gehen E-Mails mit Fotos und SMS direkt vom ESP32.
- **Vorhanden ist die Version (B), sie passt nicht an J5** (Fotos und Schaltplan „SIM7600X 4G HAT (B) V2“, geprüft 10.12.2026). Das (B) ist für den Pi Zero gebaut. Das Modem hängt nur an USB, hinter einem Hub-Chip FE1.1S, dessen Eingang an der Micro-USB-Buchse „USB HUB“ und an zwei Federstiften (D+, D−) liegt. Zwei weitere Federstifte führen 5 V und GND. Dazu zwei USB-A-Buchsen, Lötpads „USB3“, eine Klinke mit Audio-Codec NAU8810, ein Nano-SIM-Halter (SMN-303) und die U.FL-Buchsen MAIN, AUX und GNSS. TXD, RXD, RI, DTR, RESET und FLIGHTMODE des Moduls sind nirgends angeschlossen. POWERKEY liegt über R26 (0 Ω) fest an GND: Das Modem startet, sobald 5 V anliegen, und geht nur durch Abschalten der 5 V aus (vorher `AT+CPOF`). VBAT (ca. 3,9 V) kommt aus einem Linearregler SPX29302 (V1 hatte einen Schaltregler MP1482). An J5 ginge nur 5 V und GND. Kabel an die Modulpins löten scheidet aus (1,8-V-Pegel, Pads am Modulrand).
  - **Entschieden (10.12.2026): ein normales HAT ohne (B) kaufen**, statt das (B) per USB an J4 zu betreiben (dann hätte RI gefehlt, J4 wäre zum Flashen belegt gewesen, und die Firmware hätte USB-Host durch den Hub gebraucht). **Bestellt am 10.12.2026: Waveshare SIM7600E LTE Cat-1 HAT** (Artikel 17954, welectron, 69,90 €), passt ohne Löten. Laut Foto dieselbe Platine „SIM7600X 4G HAT“ wie unten (Leiste H1, UART-Jumper A/B/C, PWR-Jumper mit D6), J5 und Kabel bleiben. Modul SIM7600E: LTE Cat-1 bis 10 Mbit/s Empfang und 5 Mbit/s Senden, Bänder LTE B1/B3/B5/B7/B8/B20, 3G B1/B5/B8, 2G 900/1800 MHz. B28 (700 MHz) fehlt, die hat nur die globale Version G-H. Für SMS, E-Mails mit Fotos und kurze Videos reicht das, die UART zum ESP32 ist ohnehin langsamer. Laut Händlertext sitzt ein Pegelwandler TXS0108E darauf (im Schaltplan unten TXB0108), die Spannung der UART-Seite ist wählbar: **VCCIO muss auf 3,3 V stehen** (laut Schaltplan ab Werk), bei 5 V bekäme der ESP32 5-V-Pegel. PWR-Jumper ab Werk auf PWR–3V3. Platine 65 × 56 mm, SIM im Standardformat (laut Wiki, Nano-SIM mit Adapter). Lieferumfang: LTE- und GPS-Antenne, zwei USB-Kabel, Schrauben. Das (B) bleibt für Tests am Pi Zero 2 W (siehe „Vortest“).
  - **Vorhanden seit 11.12.2026 (Fotos des Entwicklers): Waveshare A7670E Cat-1/GNSS HAT** (Artikel 26631, Eckstein 35,95 €, Aufdruck „A7670X Cat-1/GNSS HAT“, Modul A7670E; am 10.12.2026 als günstigere Alternative geprüft). Gleiche LTE-Bänder wie das SIM7600E (B1/B3/B5/B7/B8/B20), 2G 900/1800 MHz, kein 3G (in Deutschland ohnehin abgeschaltet), dazu GNSS. Nur eine LTE-Antenne (kein zweiter Empfangszweig wie AUX beim SIM7600E), Lieferumfang laut Händler Flachantenne (FPC), GPS-Antenne, USB-C-Kabel, Schrauben. Platine 65 × 30,5 mm, Nano-SIM (SMN-303, Rückseite). AT-Befehle laut Waveshare weitgehend wie SIM7600, SMS und PPP sind Standardbefehle. Ob `esp_modem` ohne Anpassung damit läuft, ist ungeprüft. Laut Schaltplan „A7670X Cat-1/GNSS HAT“ (geprüft 11.12.2026):
    - **Leiste P2** (6-polig auf der Vorderseite, Aufdruck „5V GND RX TX PWR VBAT“): 5V (Eingang, dieselbe Schiene wie USB-C und Pi-Leiste Pin 2/4), GND, **RX** (Modem empfängt, an TX des ESP32), **TX** (Modem sendet, an RX des ESP32), PWR, VBAT (ca. 4,2 V, frei lassen).
    - **Pegelwandler TXB0104** zwischen Modul (1,8 V, VDD_EXT) und Leiste (3,3 V): B1 DTR, B2 TXD, B3 RXD, B4 RI. OE hängt an VDD_EXT, bei ausgeschaltetem Modul sind die Leitungen hochohmig. Die 3,3 V erzeugt das HAT selbst (LDO RT9193-33 aus VBAT), J5 Pin 10 bleibt frei. Widerstände nach 3,3 V oder GND an diesen Leitungen müssen mindestens ca. 50 kΩ haben (Datenblatt TXB0104; auf der Platine R34 100 kΩ an RI), die Vorwiderstände 1 kΩ stören nicht.
    - **RI an TP1, DTR an TP2:** zwei runde Lötpunkte ohne Aufdruck auf der Rückseite, zwischen dem TXB0104 (14 Beine, Aufdruck „YE04“) samt seinen zwei Kondensatoren und den sechs Lötstellen von P2. Rückseite so gehalten, dass die 40-polige Buchsenleiste unten liegt: **oberer Punkt TP1 (RI), unterer TP2 (DTR)** (Foto `fotos/08-a7670-hat-tp1-tp2.jpg`). Die Zuordnung stammt aus den Leiterbahnen auf dem Produktfoto von Waveshare (11.12.2026): Der obere Punkt läuft auf die oberste der vier Bahnen unter dem Chip, der untere auf die unterste, dazwischen RX und TX zu P2; ohne Kreuzung geht die oberste an Pin 10, die unterste an Pin 13. Vor dem Löten mit Durchgang prüfen: TP1 an Pin 10 (B4), TP2 an Pin 13 (B1). Pin 1 liegt in dieser Lage oben rechts (weißer Punkt auf der Platine, Aufdruck steht auf dem Kopf), die B-Seite ist die untere Reihe, von rechts Pin 14, 13, 12, 11, 10, 9, 8. Dünne Litze anlöten und mit Heißkleber oder Kaptonband entlasten.

      ![A7670E-HAT, Rückseite: TP1 und TP2](fotos/08-a7670-hat-tp1-tp2.jpg)
    - **PWR** geht über R28 (0 Ω, laut Text im Schaltplan-PDF) direkt auf die Basis eines NPN (MMBT3904, 47 kΩ nach GND), der PWRKEY nach GND zieht: High heißt Taste gedrückt. Laut SIMCom (A7672X/A7670X Hardware Design V1.03) schaltet ein Puls von typ. 50 ms ein (UART nach ca. 8 s bereit), ausschalten braucht mindestens 2,5 s, danach mindestens 2 s Pause bis zum nächsten Einschalten; Waveshare nennt pauschal länger als 2,5 s. Die Testfirmware drückt zum Einschalten 1 s (schaltet ein laufendes Modem nie aus) und schaltet mit `AT+CPOF` aus. Vom ESP32 nur über einen Widerstand ansteuern (auf der Platine R35 1 kΩ), direkt am GPIO läge die Basis-Emitter-Diode ohne Begrenzung. Beim Anlegen der 5 V startet das Modem laut Schaltplan von selbst: Ein Puffer 74LVC1G126 schaltet nach einem RC-Glied (100 kΩ, 10 µF) und gibt über einen Kondensator einen Puls auf dieselbe Basis. Im Vortest (11.12.2026) antwortete es aber erst nach einem Puls an PWR (`!ein`). Die Firmware fragt deshalb erst mit `AT`, bevor sie PWR pulst.
    - **Versorgung:** 5 V → SPX29302 (ca. 4,2 V) → P-MOSFET AO3401 als Diode → VBAT. An der USB-C-Buchse hängt VBUS direkt an 5 V, im Schaltplan sind keine CC-Widerstände zu sehen: Mit einem Kabel USB-A auf USB-C versorgen, ein Kabel C auf C bekommt von vielen Netzteilen keinen Strom. Nie zugleich USB-C und 5 V an P2 oder der Pi-Leiste.
    - **Pi-Leiste:** Pin 2 und 4 5V, Pin 6 GND, Pin 7 PWR (P4, BCM 4), Pin 8 RX (BCM 14), Pin 10 TX (BCM 15), jeweils über einen Widerstand an dieselben Leitungen wie P2. 3V3 der Pi-Leiste wird nicht benutzt.
    - **LEDs:** Power-LED über 4,3 kΩ an VBAT (ca. 0,5 mA, ablöten), NET-LED über einen Transistor an NETLIGHT (beim SIM7600 aus mit `AT+CNETLIGHT=0`; das AT-Handbuch der A76XX-Reihe, V1.09, kennt dafür keinen Befehl, im Einsatz also ablöten).
    - **RI und DTR** (Hardware Design V1.03): RI ist in Ruhe High, bei einer SMS 120 ms Low, bei anderen Meldungen 60 ms, bei einem Anruf Low, bis er angenommen wird oder endet. Die Zeiten stellt `AT+CFGRI` ein (wird nicht gespeichert); laut Handbuch heißt der erste Wert 0 aus. Gemessen am 11.12.2026 (A7670E-FASE, Firmware A7670M7_V1.11.1): `AT+CFGRI?` meldet `0,60,120`, bei einer SMS geht RI trotzdem 115 bis 120 ms auf Low. Über LTE (11.12.2026): SMS 119 ms, die Meldung `+CMTI` kommt erst am Ende des Pulses (121 ms nach der fallenden Flanke). Bei einem Anruf kommt `RING` gleich mit der fallenden Flanke, RI ist je `RING` (alle 6 s) 5,9 s Low und 0,1 s High, bis der Anruf endet. Nach `AT+CSCLK=1` schläft das Modem bei DTR High, sobald es nichts zu tun hat, die UART antwortet dann nicht; DTR Low weckt es (`AT+CSCLK` wird nicht gespeichert).
    - **Störpulse an RI beim Senden** (11.12.2026, Steckbrett, Litze an TP1, 1 kΩ, interner Pull-up): Während `AT+HTTPINIT` über 2G kamen an GPIO 9 Hunderte Pulse, gemessen unter 1 bis 83 ms Low, alle Vielfache von 4,6 ms (Takt der GSM-Rahmen). Die UART blieb ungestört. Über LTE (Band 20, −79 dBm) kam bei `!internet` kein einziger Puls. Vermutlich sind es Spitzen von wenigen µs, deren steigende Flanke der Interrupt nicht mitbekommt, gemessen wird dann bis zur nächsten Spitze. Die Testfirmware prüft den Pegel deshalb selbst und meldet „steigende Flanke nicht angekommen“ (am Board noch nicht gelaufen). **Für die Fallen-Firmware:** RI weckt nur. Was es war, fragt die Firmware danach selbst ab: ungelesene SMS mit `AT+CMGL="REC UNREAD"`, einen Anruf mit `AT+CLCC`. Auf `+CMTI` allein ist kein Verlass, es kommt 120 ms nach der fallenden Flanke. Aus dem Tiefschlaf braucht der ESP32 bis zur bereiten UART vermutlich länger (nicht gemessen), die Meldung ginge dann verloren. Ist nichts da, wieder schlafen. Die Pulslänge allein reicht nicht (Störpulse bis 83 ms gemessen, andere Meldungen 60 ms). RI erst als Low werten, wenn der Pegel einige ms hält. Litze an TP1 kurz halten und mit einer GND-Ader verdrillen, auch im Kabel an J5.
    - **SMS-Prompt:** Nach `AT+CMGS` schickt das A7670E `> ` als eigene Zeile mit Zeilenende, 20 ms nach dem Befehl (11.12.2026). Viele Modems schicken ihn ohne Zeilenende. Die Testfirmware erkannte ihn deshalb erst nicht („kein Prompt“), seit dem 11.12.2026 erkennt sie beides. Die Fallen-Firmware muss das auch.
    - **Ausschalten:** Erst `AT+CPOF` (Antwort bis 9 s) oder PWRKEY, dann den Strom weg. Laut SIMCom kann der Flash des Moduls Schaden nehmen, wenn VBAT im Betrieb wegfällt.
    - **USB des Moduls (USB-C):** Waveshare bietet nur einen Treiber für Windows an. Am Mac ist kein serieller Port zu erwarten (nicht geprüft), AT-Befehle deshalb über den ESP32 (siehe „Vortest“).
    - **Kabel J5 → A7670E-HAT** (am HAT Dupont-Stecker, TP1 und TP2 als angelötete Litze):

      | J5 | Netz | A7670E-HAT |
      |---|---|---|
      | 1, 2 | 5V_MODEM | P2 5V und Pi-Leiste Pin 2 (zwei Adern wegen der Sendespitzen) |
      | 3, 4 | GND | P2 GND und Pi-Leiste Pin 6 |
      | 5 | HAT_RXD (ESP32 sendet) | P2 RX |
      | 6 | HAT_TXD (ESP32 empfängt) | P2 TX |
      | 7 | HAT_RI | TP1 |
      | 8 | HAT_PWR | P2 PWR |
      | 9 | HAT_DTR | TP2 |
      | 10 | +3V3 | **nicht anschließen** |

      P2 VBAT und USB-C bleiben frei.
  - **Nicht geeignet:** das **A7670E Cat-1 HAT ohne GNSS** (Artikel 20049). Dort ist RI des Moduls nicht angeschlossen (Schaltplan „A7670X Cat-1 HAT“), ein Fernstart per SMS ginge nur über einen Umweg. Das A7600E-HAT (gleiche Platine wie das SIM7600X-HAT) ist eingestellt.
- **Nur SIM7600E-HAT. Laut Schaltplan des normalen HATs** (Waveshare „SIM7600X 4G HAT“ ohne (B), geprüft 10.12.2026): Die UART des Modems geht über den Pegelwandler TXB0108 (1,8 V ↔ 3,3 V) an die 12-polige Leiste H1: 1 5V, 2 GND, 3 TXD (Modem sendet), 4 RXD (Modem empfängt), 5 RTS, 6 CTS, 7 DTR, 8 DCD, 9 RI, 10 POWERKEY, 11 ADC1, 12 GPIO43. Die 3,3 V für die Pegelseite erzeugt das HAT selbst (LDO RT9193-33 aus 5 V), sie kommen nicht vom Pi. Der Pegelwandler arbeitet nur, solange das Modem läuft (OE an VDD_1V8 des Moduls). Ist es aus, sind die Leitungen hochohmig.
- **UART-Jumper (J1, Stellungen A/B/C) abziehen.** C verbindet die Modem-UART zusätzlich mit dem USB-Seriell-Wandler CP2102 des HATs, dessen TX dann gegen den ESP32 treibt. B legt sie zusätzlich an die Pi-Leiste, was ohne Pi nicht stört. A verbindet nur Pi und CP2102.
- **PWR:** Die Taste am HAT und H1 Pin 10 (POWERKEY) liegen direkt am Modul und sind aktiv Low. Der Steuereingang für den Pi (D6, Pi-Leiste Pin 31) schaltet POWERKEY über einen NPN-Transistor, High heißt also „Taste gedrückt“. Dafür ist HAT_PWR auf der Platine ausgelegt (High-Puls, 100 kΩ nach GND). Neuere HATs haben laut Wiki einen PWR-Jumper: PWR–3V3 startet das Modem beim Einschalten, PWR–D6 überlässt es dem Pi. Mit der Platine diesen Jumper auf PWR–D6 stecken. **HAT_PWR nicht an H1 Pin 10:** Dort wäre die Logik umgekehrt, und R36 hielte die Taste dauernd gedrückt.
- **Micro-USB „USB TO UART“ des HATs:** Ihr VBUS hängt direkt an der 5-V-Schiene des HATs. Nie zusammen mit J5 oder einem anderen Netzteil einstecken, sonst speisen sich die Quellen gegenseitig.
- **Kabel J5 → SIM7600E-HAT** (nur normales HAT ohne (B); am HAT Dupont-Stecker, vorher mit dem Aufdruck vergleichen; für das A7670E-HAT siehe oben):

  | J5 | Netz | HAT |
  |---|---|---|
  | 1, 2 | 5V_MODEM | H1 Pin 1 und Pi-Leiste Pin 2 (zwei Adern wegen der Sendespitzen) |
  | 3, 4 | GND | H1 Pin 2 und Pi-Leiste Pin 6 |
  | 5 | HAT_RXD (ESP32 sendet) | H1 Pin 4 (RXD) |
  | 6 | HAT_TXD (ESP32 empfängt) | H1 Pin 3 (TXD) |
  | 7 | HAT_RI | H1 Pin 9 (RI) |
  | 8 | HAT_PWR | Pi-Leiste Pin 31 (D6), PWR-Jumper auf PWR–D6 |
  | 9 | HAT_DTR | H1 Pin 7 (DTR) |
  | 10 | +3V3 | **nicht anschließen** (wird nicht gebraucht, siehe oben) |

- Power-LED des HATs ablöten (grün; normales HAT laut Schaltplan 1,5 kΩ an der Modulversorgung, ca. 1 mA, solange das HAT 5 V hat; beim (B) 4,3 kΩ, ca. 0,4 mA), NET-LED per `AT+CNETLIGHT=0` aus (wie bisher).

## Lichtschranken, Hubmagnet, Bedienung

- **Lichtschranken T, A, hinten** wie in `docs/10`: alle IR-LEDs gemeinsam gepulst (Q4, je 68 Ω 1206 auf der Platine), Empfänger (Fototransistoren) mit Lastwiderstand 4,7 kΩ und RC-Filter (1 kΩ, 10 nF) an je einem ADC-Eingang. Die Empfänger hängen an einer schaltbaren Sensorschiene V_SENS (3,3 V, P-MOSFET Q5 über den Port-Expander).
- **Das Gate von Q4 ist über 100 nF gekoppelt:** Auch wenn GPIO 5 hängt, leuchten die LEDs höchstens ca. 1 ms (sonst je 0,7 W in den Widerständen).
- Stecker nach Seiten getrennt, weil Sender und Empfänger in gegenüberliegenden Kabelkanälen liegen: J6 Sender (Anoden T, A, hinten, gemeinsame Kathode), J13 Empfänger (V_SENS, T, A, hinten, GND).
- **Hubmagnet** an VBAT, Low-Side mit zwei AO3400A, Freilaufdiode, 100-kΩ-Pulldown am Gate (aus beim Start, Schlafen und Neustart). Die Firmware löst nur aus, wenn die Türschranke frei ist.
- **Taster mit Leuchtring** (J9: 3,3 V, Taster, Ring + über 330 Ω an VBAT, Ring − über 2N7002; 330 Ω statt 47 Ω seit 03.12.2026, damit auch ein Ring ohne eigenen Vorwiderstand höchstens ca. 20 mA bekommt, ein Ring für 3–6 V ca. 9 mA), **Kippschalter AUTO/FUNK** und **Türkontakt** (J11), **433-MHz-Empfänger** (J12) wie in `docs/10`: Der Kippschalter legt in FUNK 3,3 V an den Empfänger und an den Eingang des Expanders. Der Taster (aktiv High) weckt den ESP32 aus dem Tiefschlaf.
- Status-LED D3 auf der Platine (über den Expander) für die Fehlersuche im Gehäuse.
- Kein Summer, kein Display: Die Elektronik ist verschlossen und verborgen.

## Pinbelegung (ESP32-S3-WROOM-1-N8R2)

Modul mit Quad-PSRAM (2 MB, reicht für JPEG bis 2 MP), damit GPIO 35–37 frei bleiben. Beim N8R8/N16R8 (Octal-PSRAM) wären sie belegt, dann reichen die Pins nicht.

| GPIO | Funktion | Hinweis |
|---|---|---|
| 0 | Taster BOOT | Strapping-Pin, nur zum Flashen |
| 1 | Lichtschranke T (Tür) | ADC1 |
| 2 | Lichtschranke A (Eingang) | ADC1 |
| 3 | Lichtschranke hinten | ADC1, Strapping-Pin (wirkt nur mit eFuse), Lastwiderstand zieht ihn beim Start auf Low |
| 4 | Akkuspannung | ADC1, Teiler 1 MΩ / 330 kΩ, 100 nF |
| 5 | IR-LEDs der Lichtschranken | gepulst |
| 6 | Hubmagnet | 100 kΩ nach GND, im Tiefschlaf Low halten |
| 7 | Taster „Scharf“ | RTC-Pin, Weckquelle |
| 8 | Kamera-Schiene ein | Pulldown: bei jedem Reset aus |
| 9 | Modem RI | RTC-Pin, Weckquelle |
| 10 | 5V_MODEM ein | Pulldown, im Tiefschlaf per RTC-Hold halten |
| 11 | EM4095 SHD über Inverter | High = Feld an, 100 kΩ nach GND = Feld aus |
| 12 | EM4095 DEMOD_OUT | RMT-Empfang |
| 13 | EM4095 RDY/CLK | PCNT, Frequenzanzeige |
| 14, 15 | I²C SDA, SCL (Port-Expander) | eigener Bus, nicht der der Kamera |
| 16, 17 | Modem UART TX, RX | |
| 18 | Kamera HREF | |
| 19, 20 | USB D−, D+ | Flashen und Konsole (USB-CDC statt UART0) |
| 21 | Kamera XCLK | |
| 35–42 | Kamera D0–D7 | |
| 43, 44 | Kamera SIOD, SIOC | UART0 frei, Pull-ups an der Kameraschiene |
| 45 | frei | Strapping-Pin (VDD_SPI), nur mit Vorsicht |
| 46 | 433-MHz-Empfänger D0 | nur Eingang (ob GPIO 46 auch Ausgang kann, ist unklar), Strapping-Pin, wirkt nur im Download-Modus |
| 47 | Kamera PCLK | |
| 48 | Kamera VSYNC | |

**Port-Expander** (TCA9535, 16 Bit, ca. 1 µA in Ruhe): Leuchtring, IR-Strahler, Modem PWR, Modem DTR, Sensorschiene, Status-LED, Eingänge AUTO/FUNK und Türkontakt, Rest als Reserve. Alles, was beim Start sicher aus sein muss (Hubmagnet, Modem, Kamera), hängt direkt am ESP32 mit Pulldown.

Weil der Leser im Einsatz dauernd liest, schläft der ESP32 nur, solange die Falle nicht scharf ist. Der ULP wird dafür nicht gebraucht.

## Stecker

| | Funktion | Bauform |
|---|---|---|
| J1 | Akku (NP-F-Platte) | Schraubklemme 5,08 mm |
| J2 | Eingangsspule | Lötaugen mit Zugentlastungsloch (für Litze bis 0,5 mm², Abstand 4,6 mm), kein Stecker |
| J3 | Hubmagnet | Schraubklemme 5,08 mm |
| J4 | USB-C | Flashen, Tischbetrieb |
| J5 | SIM7600-HAT: 5 V (2×), GND (2×), TX, RX, RI, PWR, DTR, 3V3 (am HAT nicht anschließen, Kabel siehe „Modem“) | JST-XH 10-polig |
| J6 | Lichtschranken Sender | JST-XH 4-polig |
| J7 | Kamera (Reserve, ESP32-Kameramodule) | FPC 24-polig, 0,5 mm |
| J8 | IR-Strahler | JST-XH 2-polig |
| J9 | Taster mit Leuchtring | JST-XH 4-polig |
| J10 | Lesemodul (Rückfallebene) | Stiftleiste 3-polig, nicht bestückt |
| J11 | Kippschalter AUTO/FUNK, Türkontakt | JST-XH 4-polig |
| J12 | 433-MHz-Empfänger | Stiftleiste 3-polig |
| J13 | Lichtschranken Empfänger | JST-XH 5-polig |
| J14 | freie Pins des Expanders | Stiftleiste 6-polig, nicht bestückt |
| J15 | Kamera OV7725 (Hauptkamera) | Stiftleiste 2 × 9, 2,54 mm |

Unterschiedliche Bauformen für Spule, Magnet und Akku, damit nichts vertauscht wird (Farbe oder Rastermaß der Klemmen, Beschriftung im Bestückungsdruck).

## Platine

- 100 × 100 mm, **4 Lagen** (F.Cu Signale, In1 GND, In2 GND, B.Cu Signale), 1,6 mm, alle Bauteile oben. 4 statt 2 Lagen wegen der Schaltregler, der Kamera (DVP ca. 20 MHz) und des empfindlichen Empfangsteils des EM4095: Das kostet bei PCBWay mehr als 2 Lagen, den Aufpreis im Angebot prüfen.
- ESP32-Antenne am oberen Rand. Der Footprint sperrt darunter und davor x 24–72 mm, y 0–6 mm auf allen Lagen (Funk bleibt aus, aber BLE soll später gehen können).
- Getrennte Zonen: Leser (EM4095, Schwingkreis an J2) weg vom Step-down des Modems und vom Magneten. Hochstrompfade (Akku, Magnet, Modem) kurz und breit.
- Schutzlack nach dem Test (Feuchte im Freien).

## Prüfung vor der Bestellung (03.12.2026)

**Geändert** (nur Werte und Teilenummern, Lage und Leiterbahnen gleich, Geometrie Stück für Stück verglichen):

- **U4 EM4095HMSO16B** statt …16A: gleicher Chip, B kommt auf Gurt und ist lieferbar, A (Stange) kaum.
- **CDV1 (C32) 27 pF** statt 33 pF, siehe „Leser“.
- **R51 330 Ω** statt 47 Ω: Mit 47 Ω hätte ein Leuchtring ohne eigenen Vorwiderstand (laut Stückliste erlaubt) über 100 mA bekommen, LED und Widerstand wären durchgebrannt.
- **R7/R8 RC2512FK-0747RL** statt RC2512FR-0747RL (bei der Bestellung): Die alte Teilenummer gibt es nicht, PCBWay meldete sie als nicht lieferbar. Ersatz geht: jeder Dickschichtwiderstand 47 Ω in 2512 mit mindestens 1 W, 1 % oder 5 %. Jeder der beiden setzt höchstens ca. 0,27 W um (0,22 A Spitze, halber Strom je Widerstand).

**Geprüft ohne Befund:** Pinbelegung aller ICs und Transistoren gegen die Datenblätter (EM4095, MCP1703A im SOT-223, AP63203/AP63205, TLV755P, TCA9535, USBLC6, MOSFETs, Dioden, Elkos), Werte nach AN404, Strapping-Pins des ESP32 (GPIO 45 offen, 46 mit Pulldown, 0 mit Taster), Spulen und Kondensatoren der Wandler, Ströme und Wärme (Antenne höchstens ca. 0,22 A Spitze, MCP1703A höchstens ca. 0,5 W, EM4095 höchstens ca. +20 °C), Antennenbereich des ESP32 auf allen vier Lagen frei, Leiterbahnbreiten der Netzklassen, Abstand 0,5 mm um den Schwingkreis, Flächenfüllung aktuell, DRC und ERC, Stückliste und Bestückungsplan (156 Teile, gleiche Referenzen), Gerber vollständig (4 Lagen, Masken, Paste, Druck, Umriss, Bohrdaten mit und ohne Durchkontaktierung).

**Für Inbetriebnahme und Firmware:**

1. Erste Inbetriebnahme ohne Spule und Modem, Spannungen an TP1–TP5 messen (VBAT, 3,3 V, GND, 5 V Leser, 5 V Modem aus).
2. Zum Flashen den Akku einstecken. Nur über USB speist D2 die Akkuschiene mit ca. 4,6 V und lädt dabei ca. 600 µF Elkos: Manche USB-Anschlüsse schalten dann kurz ab.
3. J1 nur an den Akku (höchstens 8,4 V), nie an einen 12-V-Ausgang: Die TVS-Diode D1 leitet ab ca. 11 V, dann brennt F1 durch.
4. Resonanz eingebaut abgleichen: Frequenz an TP6 (RDY/CLK, 5-V-Rechteck) mit dem Multimeter (Hz) oder per Firmware (PCNT) messen, Ziel 134,2 kHz. Zu hoch: Folienkondensatoren (FKP2, 630 V, Raster 5 mm) in C30/C31 einlöten, das geht mit dem Lötkolben; C27–C29 (1206) nur, wenn jemand SMD löten kann. Zu niedrig: C26 (220 pF, 1206) auslöten und einen kleineren Folienkondensator in C30 setzen.
5. **GPIO 43 ist zugleich U0TXD:** Der ROM-Bootloader treibt ihn beim Start High und gibt Text aus, während die Kamera noch aus ist (CAM_SIOD). Firmware: GPIO 43 und 44 gleich zu Beginn umstellen. Wer die ROM-Ausgabe ganz abschalten will: eFuse `UART_PRINT_CONTROL` (nicht umkehrbar).
6. Der TCA9535 hat keine Pull-ups: Unbenutzte Pins (P06, P07, P12–P17) als Ausgang Low setzen. Sein INT ist nicht am ESP32, die Eingänge (AUTO/FUNK, Türkontakt) fragt die Firmware ab. Nach dem Einschalten stehen seine Ausgangsregister auf 0xFF: Beim Umstellen auf Ausgang erst das Ausgangsregister schreiben, dann die Richtung, sonst geht z. B. MODEM_PWR (P02) kurz auf High (Taste gedrückt). Der TCA9535 behält seinen Zustand, wenn der ESP32 neu startet.
7. GPIO 46 (FUNK_D0) ist kein RTC-Pin: Er weckt nur aus dem Light Sleep, nicht aus dem Tiefschlaf. In FUNK wach bleiben oder Light Sleep.
8. **Modem ausschalten:** erst `AT+CPOF`, warten, bis es nicht mehr antwortet, dann MODEM_EN (GPIO 10) Low (siehe „Modem“, Flash des Moduls). Jeder Neustart des ESP32 (Flashen, Watchdog, Absturz) lässt GPIO 10 los, R4 zieht EN auf Low und schaltet 5V_MODEM hart ab. Vor geplanten Neustarts deshalb `AT+CPOF`. Ob `gpio_hold_en()` (GPIO 10 ist ein RTC-Pin) den Pegel über einen Neustart hält, mit der Platine prüfen.
9. **Stört der 3,3-V-Wandler den Leser?** (24.12.2026) Am Vortest kostete ein Buck-Converter viel Reichweite (siehe „Vortest auf dem Steckbrett“). Auf der Platine bekommt der EM4095 seine 5 V zwar über einen LDO, U1 (AP63203) läuft aber immer an derselben Akkuschiene. Er schaltet laut Datenblatt nur bei höherem Strom fest mit 1,1 MHz, bei kleiner Last lässt er Pulse aus. Geschätzt (Pulse mit 450 mA Spitze, 4,7 µH) kommen sie bei ca. 35 mA an 3,3 V im Takt von etwa 134 kHz, bei ca. 70 mA mit dem Doppelten, also genau im erwarteten Strombereich. Mit der ersten Platine vergleichen: Reichweite normal und mit 3,4 V aus einem Linearregler an TP2 (dann sollte U1 nicht mehr schalten, höchstens 3,6 V), dazu 5V_MODEM an und aus. Bei einem deutlichen Unterschied braucht die nächste Platine einen Filter vor U1 oder einen Regler, der immer mit fester Frequenz läuft.

## Bestellung bei PCBWay (04.12.2026)

- **5 Platinen, alle 5 bestückt** (Entscheidung des Entwicklers 04.12.2026, geplant waren 2 von 5): Zu Hause lassen sich die Platinen nicht bestücken. Von Hand kommt nur Bedrahtetes dazu: die Spule an J2, bei Bedarf die Stiftleisten J10/J14 und Folienkondensatoren für den Abgleich in C30/C31. Angebot 381,98 $: Bauteile 231,94 $, Bestückung 88,00 $, Leiterplatten 62,04 $, also 76,40 $ je Platine.
- PCBWay hat die Dateien vom Vormittag des 03.12.2026, also von vor der Prüfung. Gerber und Bestückungsplan sind mit dem geprüften Stand identisch, nur die Stückliste weicht ab. Nach Rückfrage kauft PCBWay C32 CC1206JRNPOBBN270 (27 pF), R51 RC1206FR-07330RL (330 Ω) und R7/R8 RC2512FK-0747RL (47 Ω). U4 bleibt EM4095HMSO16A, den PCBWay beschafft hat (gleicher Chip wie 16B). Damit stimmt die Bestückung mit `fertigung/steuerplatine_stueckliste.csv` überein: 63 Positionen, 156 Teile (verglichen am 04.12.2026).
- PCBWays Notiz zu R7/R8 nannte zuerst versehentlich „330 Ohm ±1 % 1206“. Das ist der Wert von R51. In der Fassung von 10:23 Uhr steht die Notiz bei R51, die Teilenummer für R7/R8 stimmte in beiden Fassungen. **Nach der Lieferung über R7 messen**, solange die Spule noch nicht angelötet ist: ca. 23,5 Ω (R7 parallel R8). Ca. 165 Ω hieße, dass 330 Ω bestückt sind.
- C1, F1, U3, U4 und U7 kauft PCBWay zu: 7–10 Arbeitstage, bevor bestückt wird.
- **Rückfrage von PCBWay beim Bestücken (19.12.2026), zwei Fehler in unserer Stückliste:**
  - **C1:** EEE-FK1E101P ist die Bauform 8 × 6,2 mm, der Footprint `CP_Elec_6.3x7.7` gehört zu 6,3 × 7,7 mm. Die Anschlüsse stehen etwas über die Pads, löten geht laut PCBWay. Elektrisch gleich und niedriger. Der Sockel (8,3 × 8,3 mm) stößt laut Platinendatei an kein Nachbarteil, am engsten 0,2 mm zur Sperrfläche von C3. Vorgeschlagene Antwort: so bestücken. Für spätere Bestellungen steht jetzt EEE-FK1E101XP (6,3 × 7,7 mm) in der Stückliste.
  - **D2, D4:** Das SS34 von onsemi gibt es nur im Gehäuse SMC (DO-214AB), es passt nicht auf `D_SMA`. Ersatz **MBRA340T3G** (onsemi, Schottky 40 V 3 A, SMA/DO-214AC), ausweichend B340A-13-F (Diodes Inc., stand schon in der Vorlage Rev 2.0). Kathode (Ring) an Pad 1 wie bisher.
  - Nach der Lieferung am Aufdruck prüfen, was bestückt ist. Geändert sind `schaltung.py`, `fertigung.py` und die Stückliste. Schaltplan, Platinendatei und die PDFs nennen noch SS34 und EEE-FK1E101P, bis `fertigung.py` wieder mit KiCad läuft (am 19.12.2026 auf dem Mac nicht installiert). Kupfer, Gerber und Bestückungsplan ändern sich dadurch nicht.

## Vortest auf dem Steckbrett (seit 10.12.2026)

Kamera und Modem lassen sich prüfen, bevor die Platinen da sind. Vorhanden (Angabe 10.12.2026): ein **Waveshare ESP32-S3-DEV-KIT-N8R8**, **zwei OV7670-Module**, das **SIM7600G-H 4G HAT (B)** und ein **Pi Zero 2 W**. Bestellt am 10.12.2026: das **SIM7600E LTE Cat-1 HAT** (normales HAT, siehe „Modem“). Vorhanden seit 11.12.2026: das **A7670E Cat-1/GNSS HAT** (siehe „Modem“).

**Testbox an der Falle (17.12.2026, CAD Rev. 40):** Für den Test an der Kastenfalle, bis die Platinen da sind, gibt es eine eigene Box vorn auf dem Dach ([07](07-kastenfalle.md#testbox-für-den-vortest-rev-40)): Akkuplatte NP-F, ganzes Steckbrett mit diesem Board, A7670E-HAT, ZC-134 an der Napfspule, OV7670 in der Kamerahaube, Durchführungen für die Lichtschranken. Druckteile in `cad/Kastenfalle/druck/Testbox_Druckteile.3mf`, vorher messen ([06](06-testplan.md), Schritt 33). Eine Firmware für alles zusammen gibt es noch nicht.

- **Board laut Schaltplan von Waveshare:** Modul ESP32-S3-WROOM-1-N8R8 mit Octal-PSRAM, GPIO 35–37 sind deshalb belegt, obwohl sie an der Leiste liegen. Der USB-Seriell-Wandler CH343 hängt über 0 Ω an GPIO 43/44, die RGB-LED (WS2812B) über R5 an GPIO 38, die Taste BOOT an GPIO 0. Eine USB-C-Buchse mit Hub (CH334), am Mac erscheinen zwei Ports (nativer USB und CH343). 3,3 V aus einem SGM2212 bzw. AMS1117. PlatformIO: `board = esp32-s3-devkitc-1`, `board_build.arduino.memory_type = qio_opi`, `build_flags = -DBOARD_HAS_PSRAM`.
- Die Pins weichen deshalb von der Platine ab: SCCB nicht an 43/44, D0–D3 nicht an 35–38. Die Firmware hält die Pins in einer Liste (`firmware/kameratest/src/pins.h`), für die Platine wird nur diese getauscht. Übersicht zum Verdrahten (Board von oben mit beiden Stiftleisten, Kamera und Modem): [`hardware/pinbelegung_vortest.svg`](../hardware/pinbelegung_vortest.svg), und der **Schaltplan** mit Kamera, Modem, Chipleser, allen Widerständen und der Versorgung (A3): [`hardware/schaltplan_vortest.svg`](../hardware/schaltplan_vortest.svg). Beide erzeugt `python3 hardware/pinbelegung_vortest.py`, die Pins liest es aus der Firmware (`kameratest`, `modemtest`, `verbindungstest`).
- **Kamera:** Nur Module mit 18 Pins (2 × 9) passen. 22 Pins und ein Chip AL422B auf der Rückseite bedeuten ein Modul mit FIFO (siehe „Kamera“). Belegung mit dem Aufdruck vergleichen. Das zweite Modul ist Ersatz, falls beim Verdrahten eines kaputtgeht.

  | OV7670 | Board |
  |---|---|
  | 3V3, GND | 3V3, GND |
  | SIOD, SIOC | GPIO 1, 2 direkt, dazu je ein Pull-up: 4,7 kΩ von der Leitung zur 3V3-Schiene (nicht in Reihe) |
  | VSYNC, HREF, PCLK | GPIO 48, 18, 47 |
  | XCLK | GPIO 21, zum Start 10 MHz |
  | D7, D6, D5, D4 | GPIO 42, 41, 40, 39 |
  | D3, D2, D1, D0 | GPIO 7, 6, 5, 4 |
  | RESET, PWDN | an 3V3 bzw. an GND |

- **Firmware `firmware/kameratest`** (10.12.2026, baut für das Steckbrett `vortest` und die Platine `platine`, läuft seit 11.12.2026 am Steckbrett; Anleitung in ihrer README): Das Board öffnet ein eigenes WLAN, im Browser stehen Livebild, Sensor-ID, Pull-up-Prüfung an SIOD/SIOC, ein Leitungstest (wechseln VSYNC, HREF, PCLK und D0–D7 bei laufendem Testbild ihren Pegel?), das Testbild des Sensors und ein Standbild als JPEG oder BMP. Startet die Kamera nicht, gibt die Firmware selbst XCLK aus, sucht am SCCB und prüft die Leitungen.
  - **Fund im Kameratreiber** (`esp32-camera` in arduino-esp32 2.0.17, aus der Bibliothek gelesen): Er stellt im OV7670 die PLL auf ×4 (DBLV 0x4A), bei RGB565 CLKRC 1, bei Graustufen und YUV CLKRC 0. Gemessen gilt Pixeltakt = XCLK × PLL / (2 × (CLKRC + 1)) (11.12.2026: XCLK 10 MHz, PLL aus, CLKRC 0 gibt 4,98 MHz und 6 Bilder/s bei 640 × 480). Mit den Werten des Treibers wären es XCLK bzw. 2 × XCLK, zu schnell für Dupont-Kabel. Die Testfirmware lässt die PLL aus und setzt CLKRC selbst (Start 5 MHz), die spätere Fallen-Firmware muss das auch. Der Treiber setzt für den OV7670 kein `set_reg`, Register gehen nur über `SCCB_Write`. XCLK nie 16 MHz wählen, das schaltet beim S3 den experimentellen EDMA-Modus ein.
  - **Inbetriebnahme am Steckbrett (11.12.2026, Ergebnis in `docs/06` Schritt 26):** Zuerst „Sensor nicht unterstützt“ (0x106), dann nur Rauschen im Bild. Ursache: Das GND-Kabel der Kamera hatte sich leicht vom Steckbrett gelöst. PCLK, HREF und VSYNC kamen am ESP nur als Störspitzen an (Messung mit dem Pulszähler und Filter, XCLK als Gegenprobe sauber), D0–D3 nie unter ca. 0,75 V. Mit festem GND läuft die Kamera, das Testbild ist sauber. Für die Fallen-Firmware übernehmen:
    - PLL aus lassen: Der Treiber schaltet sie ein, bevor CLKRC teilt. Am Steckbrett antwortete der Sensor danach nicht mehr (mit dem losen GND-Kabel; auf der Platine prüfen, ob es mit PLL geht).
    - Bei wenig Licht Verstärkung höchstens 8× (COM9 0x14), Nachtmodus mit Bildrate bis 1/4 (COM11 0x3B) und Rauschfilter (COM16 0x41 Bit 4, DNSTH 0x4C). Ohne das wird das Bild im Dunkeln grobkörnig (Treiber erlaubt 128×).
    - Der `cam_task` des Treibers hat im vorkompilierten Arduino-Paket nur 2 KB Stack (`CONFIG_CAMERA_TASK_STACK_SIZE`). Meldet er einen Fehler, läuft der Stack über und das Board startet neu. Die Testfirmware gibt ihm per Linker-Option `--wrap` 6 KB, in einem eigenen ESP-IDF-Build die Option erhöhen.
    - `frame2jpg()` hat einen festen Puffer von 128 KB und schneidet ein verrauschtes 640 × 480-Bild ab, `frame2jpg_cb()` nehmen.
    - SCCB: Mit dem losen GND-Kabel scheiterten Zugriffe nach Ruhepausen auf dem Bus. Die Testfirmware leitet die Registerzugriffe des Treibers über Wire und schickt nach einer Pause erst 64 Zugriffe an eine leere Adresse. Auf der Platine ohne diesen Vorlauf prüfen.

- **Modem: das vorhandene HAT (B) am Pi Zero 2 W** (Anschluss laut Bild auf der Produktseite von Waveshare; Lieferumfang: LTE-Antenne, GPS-Antenne, je ein Zwischenkabel U.FL auf SMA, USB-Kabel, vier Abstandshalter mit Schrauben). An das ESP32-Board lässt es sich nicht verdrahten (siehe „Modem“).
  1. LTE-Antenne über ein Zwischenkabel an MAIN, die GPS-Antenne über das zweite an GNSS (optional), AUX frei lassen. U.FL senkrecht aufdrücken, bis er einrastet, zum Abziehen am Stecker hebeln, nie am Kabel ziehen.
  2. Nano-SIM nur ohne Strom einstecken. PIN vorher im Handy abschalten oder mit `AT+CPIN` eingeben.
  3. Das HAT kommt unter den Pi: Seite mit SIM, USB-A und Federstiften nach oben, das Modul zeigt nach unten. Der Pi liegt mit den Bauteilen nach oben darauf, die vier Abstandshalter dazwischen. Die Federstifte 5V und GND drücken von unten auf die 5-V- und GND-Kontakte der Stiftleiste (Ende an der SD-Karte), D+ und D− auf Testpunkte unter der Buchse „USB“ des Pi. Waveshare nennt nur Zero und Zero W, führt das HAT aber unter Zero 2 W.
  4. Vor dem ersten Einschalten mit dem Multimeter prüfen: Durchgang zwischen Pin 2 (5 V) der Pi-Leiste und dem Pad „5V“ bei USB3, ebenso zwischen Pin 6 (GND) und „GND“. Zwischen Pin 2 und Pin 6 darf kein Kurzschluss sein.
  5. Netzteil 5 V mit mindestens 2,5 A nur an die Buchse PWR des Pi. Die Buchse „USB“ des Pi und „USB HUB“ des HATs frei lassen: Sie hängen an denselben Datenleitungen, „USB HUB“ außerdem an den 5 V. Das Modem startet von selbst (PWR grün, NET blinkt laut Wiki etwa einmal pro Sekunde, wenn es im Netz ist).
  6. `sudo minicom -D /dev/ttyUSB2` (115200 Baud). Ist die USB-Buchse des Pi als Netzwerkkarte eingerichtet, erkennt er den Hub nicht. Dann laut Wiki `dtoverlay=dwc2,dr_mode=host` in die `config.txt` und `modules-load=dwc2,g_ether` aus der `cmdline.txt` nehmen.
- **Modem: das A7670E Cat-1/GNSS HAT am Board** (seit 11.12.2026). Über USB-C am Mac geht es ohne Treiber vermutlich nicht (siehe „Modem“), AT-Befehle deshalb über den ESP32. Für den ersten Test (Netz, Empfang, SMS, Datenverbindung) reichen GND, RX und TX. Laut Schaltplan startet das Modem beim Einschalten von selbst, im ersten Test (11.12.2026) antwortete es aber erst nach `!ein` (PWR). PWR, RI und DTR erst für Bereitschaft, Wecken und Ein/Aus.
  1. LTE-Antenne an den U.FL-Anschluss für LTE, die GNSS-Antenne optional an GNSS. Nie ohne LTE-Antenne einschalten.
  2. Nano-SIM nur ohne Strom einstecken (Halter auf der Rückseite). PIN vorher im Handy abschalten oder mit `AT+CPIN` eingeben. Für die Falle muss die PIN-Abfrage aus sein, sie startet unbeaufsichtigt. Die congstar-Karte vom 11.12.2026 kam schon ohne PIN-Abfrage (`READY`).
  3. Verdrahten nach der Tabelle, erst dann Strom: USB-Netzteil mit mindestens 2 A über ein Kabel USB-A auf USB-C an das HAT. Die Power-LED leuchtet sofort, die NET-LED zeigt den Netzstatus.
  4. Testfirmware [`firmware/modemtest`](../firmware/modemtest/README.md) flashen (ersetzt die Kamerafirmware): Die Konsole reicht AT-Befehle ans Modem durch, `!test` prüft SIM, Empfang, Netz und Band mit Zusammenfassung, `!sms` sendet, ankommende SMS liest sie selbst, Pulse an RI misst sie, `!internet` prüft die Datenverbindung (APN, IP-Adresse, Ping, Webseite; ohne IP-Adresse den APN setzen, im Telekom-Netz, auch congstar, `AT+CGDCONT=1,"IP","internet.telekom"`). `!ein`/`!aus` (PWR, `AT+CPOF`) und `!schlaf`/`!wach` (DTR) für die späteren Schritte. Strom am HAT erst nach `!aus` abziehen. **Stand 11.12.2026:** SIM, Netz, SMS-Empfang mit RI-Puls und Datenverbindung gehen. Die congstar-Prepaid-Karte (Telekom-Netz, PIN-Abfrage ab Werk aus) hatte keinen APN (Kontext 1 nicht angelegt). Ohne APN blieb das Modem im 2G-Netz (GSM 900, −93 bis −99 dBm) und bekam keine Datenverbindung. Mit `AT+CGDCONT=1,"IP","internet.telekom"` und danach `AT+CFUN=4`/`AT+CFUN=1` war es 5 s später im LTE-Netz (Band 20, −79 dBm), `!internet`: Ping 25–30 ms, Prüfseite in 0,1 s. Die Fallen-Firmware muss deshalb beim Start den APN prüfen (`AT+CGDCONT?`) und ihn setzen, falls er fehlt (bleibt im Modem gespeichert). Beim Senden über 2G kamen Störpulse an RI, über LTE keine (siehe „RI und DTR“). SMS senden geht auch (`!sms` über LTE, `+CMGS` 0,7 s nach dem Text). Antwort-SMS und Anruf gehen über LTE (RI siehe „RI und DTR“). Aus/Ein, DTR und Bereitschaftsstrom stehen noch aus (`docs/06`, Schritt 27).

  | HAT | Board |
  |---|---|
  | P2 GND | GND |
  | P2 RX (Modem empfängt) | über 1 kΩ an GPIO 16 (TX des ESP32) |
  | P2 TX (Modem sendet) | über 1 kΩ an GPIO 17 (RX des ESP32) |
  | P2 PWR (später) | über 1 kΩ an GPIO 11, nie direkt (R28 ist 0 Ω), High heißt Taste gedrückt |
  | TP1 RI (später, Litze anlöten) | über 1 kΩ an GPIO 9 |
  | TP2 DTR (später, Litze anlöten) | über 1 kΩ an GPIO 10 |
  | P2 5V | frei, solange USB-C angeschlossen ist |
  | P2 VBAT | frei |
  | USB-C | USB-A der Akkuplatte (Kabel A auf C) oder USB-Netzteil 5 V, mindestens 2 A, nie vom Board und nie zugleich mit P2 5V |

  Mit dem SIM7600E-HAT: Pins am Board gleich, am HAT die Leiste H1 statt P2, PWR an Pi-Leiste Pin 31 (D6) mit PWR-Jumper auf PWR–D6, UART-Jumper ab (siehe „Modem“).
- **Chipleser: gekauftes Modul am Board** (seit 16.12.2026, Entscheidung des Entwicklers: Übergang, bis PCBWay die Platine liefert). Seit 23.12.2026 das **FK-134H** statt des ZC-134: Es funktioniert laut Entwickler mit der neuen Antenne viel besser. Pin 5 TXD, Pin 8 GND, Pin 9 VCC, Schwingkreis mit 2,2 nF und Trimmer von Pin 2 nach Pin 8 ([12](12-napfstation.md#kondensatoren-einlöten)), das ZC-134 bleibt Ersatz. TXD über eine BAT85 (Kathode an TXD) an **GPIO 12**, dazu 10 kΩ von GPIO 12 nach 3V3, also Variante A der Napfstation. Versorgung aus dem 8-V-Ausgang der NP-F-Platte (oder einem 9-V-Block, nie 12 V), Massen verbunden. GPIO 12 ist auch auf der Platine `LESER_RX`. Schaltplan: [`hardware/schaltplan_vortest.svg`](../hardware/schaltplan_vortest.svg), Anleitung in der [README des Verbindungstests](../firmware/verbindungstest/README.md#chipleser-fk-134h).
- **Ein Akku für alles** (17.12.2026, Frage des Entwicklers; seit 24.12.2026 soll der ESP32 über einen Linearregler an den 8-V-Ausgang, noch nicht gebaut): Ein NP-F-Akku mit Akkuplatte versorgt ESP32, Modem und Chipleser. Nie Plus verschiedener Ausgänge verbinden. Ausgänge laut Aufdruck der Platte (Foto, nicht nachgemessen):

  | Ausgang der Platte | laut Aufdruck | für |
  |---|---|---|
  | USB-C (PD, auch Eingang zum Laden) | 5 V 3 A, 9 V 2 A, 12 V 2 A | frei, nur zum Laden (bis 24.12.2026 ESP32-Board mit Kamera) |
  | USB-A (QC) | 5 V 2,6 A, 9 V 2 A | Modem-HAT (Kabel USB-A auf USB-C) |
  | DC 5521 (Stecker 5,5 × 2,1 mm) | 8 V 5 A (gemessen 8,3 V mit vollem Akku, 26.11.2026) | Chipleser über Schalter und Sicherung 0,5 A, **Linearregler für den ESP32 über Sicherung 1 A** |
  | DC 5525 (Stecker 5,5 × 2,5 mm) | 12 V 2 A | **frei lassen, abkleben** |

  - Ein Stecker mit 2,1 mm Innenloch passt normalerweise nicht auf die 12-V-Buchse, einer mit 2,5 mm passt auf beide. Vor dem Anschließen Spannung (höchstens 8,4 V) und Polung am Stecker messen.
  - **Warum nicht mehr über USB (24.12.2026):** Der Entwickler meldet, dass der ESP32 am Akku immer wieder ausgeht. Vermutlich schaltet der USB-Ausgang der Platte ab, wenn zu wenig Strom fließt, wie bei einer Powerbank ([10](10-schaltung.md): oft unter 50–200 mA; das Board braucht geschätzt ca. 100 mA). Die Schutzschaltung im Akku trennt dagegen bei leerem Akku oder zu hohem Strom. Noch nicht nachgemessen (`docs/06` Schritt 39). Am USB-A-Ausgang droht dem Modem dasselbe (unten).
  - **Kein Schaltregler (24.12.2026):** Zuerst stand hier ein Step-down-Wandler (Pololu D36V28F5). Der Entwickler meldet: Mit einem Buck-Converter leidet die Reichweite des Lesers extrem, ohne liest er viel besser. Typ und Anschluss des Wandlers sind nicht notiert. Vermutlich stört er nahe der Lesefrequenz 134,2 kHz, über die gemeinsame 8-V-Leitung oder als Magnetfeld: Ein Modul mit LM2596 schaltet mit 110–173 kHz (Datenblatt), viele andere senken bei kleiner Last ihre Frequenz und können dabei in denselben Bereich geraten.
  - **Linearregler:** LM2940T-5.0 (bis −40 °C) oder LM2940CT-5.0 (ab 0 °C, reicht im Haus), TO-220, 1 A. Er schaltet nicht und hat keinen Mindeststrom. Spannungsabfall 0,11 V bei 100 mA, höchstens 0,8 V bei 1 A (25 °C, Datenblatt), er läuft also bis zum leeren Akku. Von vorn: 1 IN, 2 GND, 3 OUT, Fahne = GND. **Beide Kondensatoren sind Pflicht:** 0,47 µF an IN, Elko 100 µF an OUT (mindestens 22 µF, ESR 0,1–1 Ω, also kein Keramikkondensator), beide direkt am Regler, sonst kann er schwingen. Zweig vor der Sicherung des Lesers mit eigener Sicherung 1 A.
  - **Preis dafür:** Gut ein Drittel der Energie für den ESP32 wird im Regler zu Wärme, geschätzt 0,4–0,9 W bei 100–250 mA. Ein kleiner Kühlkörper zum Aufstecken reicht. Der Akku hält etwas kürzer als mit einem Wandler.
  - **Zum schnellen Ausprobieren** geht ein L7805 (0,33 µF an IN, 10 µF an OUT, Beine ebenfalls IN, GND, OUT). Er braucht ca. 7 V am Eingang, der ESP32 geht also aus, lange bevor der Akku leer ist.
  - **ESP32 über eine Diode 1N5822 an Pin 5V0** (links 21). Laut Schaltplan von Waveshare liegt 5V0 hinter der Diode der USB-Buchse (D1, B5819WS) direkt am Eingang des 3,3-V-Reglers. Der Regler kann also nicht in den Mac zurückspeisen, der Mac ohne die 1N5822 aber über 5V0 rückwärts in den Regler und damit in die 8-V-Leitung des Lesers. Mit ihr darf der Mac jederzeit zum Flashen und für die Konsole stecken, auch bei ausgeschaltetem Akku. **Nie 8 V an 5V0.**
  - **Das Modem bleibt an USB-A:** Mit Spitzen bis ca. 2 A ist es zu viel für den Linearregler. Offen ist, ob USB-A anbleibt, wenn das Modem aus ist und fast nichts zieht. Schaltet er ab, bekommt der Ersatzweg keinen Strom. Das entscheidet sich mit der neuen LTE-Antenne. Dann käme ein eigener Wandler infrage, der nur läuft, solange das Modem gebraucht wird, wie auf der Steuerplatine. Auch in der Akkuplatte steckt für USB ein Schaltregler: Reichweite einmal mit abgezogenem USB-A messen.
  - Vor dem Anschließen den Regler allein messen: 4,8–5,2 V. Reihenfolge des Umbaus auf dem [Schaltplan](../hardware/schaltplan_vortest.svg), Teile in der [Stückliste](../hardware/stueckliste.md#stromversorgung-im-vortest-linearregler-für-den-esp32-24122026).
  - Übergang, bis der Regler da ist: ESP32 an einem eigenen USB-Netzteil oder am Mac. Oder weiter an USB-C der Platte mit fünf Widerständen 220 Ω (0,25 W) parallel von 5V0 nach GND, ca. 100 mA zusätzlich. Ob das reicht, hängt von der Platte ab. Vor dem Umbau entfernen.
  - Der Entwickler nennt zwei 8-V-Anschlüsse, auf dem Aufdruck steht nur einer mit 8 V und eine Zeile „Battery Capacity: 8.4V“. Den zweiten vor der Benutzung messen.
  - Offen: Bleibt der 8-V-Ausgang an, wenn USB abschaltet (sonst hilft der Umbau nicht), Reichweite mit dem Linearregler gegen den Leser allein, Laufzeit (mit einem Wandler waren 5–8 h mit einem NP-F750 geschätzt, mit dem Linearregler etwas weniger), Modem an USB-A (`docs/06` Schritte 30 und 39).
- Kamera, Modem und Chipleser nutzen verschiedene Pins und können gleichzeitig angeschlossen sein. Das Lesemodul sendet, solange es Strom hat. Ob sein Feld Kamera oder Reichweite stört, ist zu messen (`docs/06` Schritt 30).
- Messen und in `docs/06` eintragen (Kamera Schritt 26, Modem Schritt 27): Sensor erkannt, Leitungstest, Testbild, IR-Sperrfilter im Objektiv (Test mit der Fernbedienung), Bild mit dem 1,8-mm-Objektiv, höchster Pixeltakt ohne Fehler. Beim Modem Netz und Band (`AT+CPSI?`), Empfang (`AT+CSQ`), SMS senden und empfangen. Mit dem A7670E-HAT (oder SIM7600E-HAT): Strom am 5-V-Eingang in Bereitschaft (eingebucht, `AT+CSCLK=1`, DTR High; dafür 5 V über das Multimeter an P2 statt über USB-C), RI bei SMS und Anruf, Ein- und Ausschalten über PWR (am (B) misst man Pi und HAT nur zusammen).

## Livebild über LTE

**Frage des Entwicklers (13.12.2026): Geht ein Livebild der Falle aufs Handy, und braucht es dafür einen Raspberry Pi?** Antwort: Nein, der ESP32 kann Einzelbilder als MJPEG schicken (ruckelig, wenige Bilder pro Sekunde). Einen kleinen Server im Internet braucht es in jedem Fall: Die SIM steckt hinter der NAT des Anbieters, das Handy erreicht die Falle nicht direkt. Die Falle baut die Verbindung zum Server auf, das Handy schaut dort zu. Livebild und Chiplesen nie gleichzeitig (Störungen, Strom), Livebild nur auf Befehl und mit Zeitgrenze. Ein ESP32-P4 hätte H.264 in Hardware (für eine spätere Platine).

Vor dem Bau wird gemessen, wo es klemmt: Testfirmware [`firmware/livetest`](../firmware/livetest/README.md) (13.12.2026, Env `vortest` und `platine`, Testplan `docs/06` Schritt 28). Sie misst Kamera mit JPEG ohne Senden (`!kamera`), den Upload über das Modem (`!netz`, HTTP-POST an Cloudflares Speedtest, der die angekommenen Byte zurückmeldet) und beides zusammen (`!live`). Statt der Bilder gehen Füllbytes gleicher Länge hinaus. Die Logik des Hochladens (`lib/hochladen`) ist am Mac gegen ein simuliertes Modem geprüft (`pio test -e native`, 13 Tests).

**Messung am Steckbrett (14.12.2026, LTE Band 20, −67 bis −73 dBm, Werte in `docs/06` Schritt 28):**

- **Livebild 320 × 240 farbig: 1,45 Bilder/s** (16 kB je Bild), **640 × 480 farbig: 0,58 Bilder/s** (48 kB je Bild). Ruckelig, aber genug, um zu sehen, welches Tier in der Falle ist. Ein Pi ist dafür nicht nötig.
- **Grenze bei wenig Licht ist die Kamera:** Der OV7670 lieferte nur 1,7 statt 6 Bilder/s, vermutlich der Nachtmodus (Bildrate bei wenig Licht bis 1/4, COM11 0xC0). Nachts in der Falle bleibt das so, gleich wie schnell das Modem ist (Abwägung: Nachtmodus 1/2 gibt mehr Bilder, aber dunklere und verrauschtere).
- **Upload:** Befehlsmodus bei 115200 Baud 9,7 kB/s (Grenze UART), bei 921600 Baud 33 kB/s (Grenze ist die Rückfrage je Paket, ca. 45 ms je 1500 Byte, davon 16 ms UART; einzelne Pakete hingen bis 1,9 s). Transparent bei 460800 Baud kamen alle Bytes an, **bis zum Server 38 kB/s** (0,3 Mbit/s, das Modem pufferte ca. 34 kB); bei 921600 Baud gingen Bytes verloren. Ob 38 kB/s die Grenze des Netzes oder des Modems ist, ist offen.
- **3686400 Baud geht am Steckbrett nicht** (1 kΩ in Reihe, Dupont-Kabel, Pegelwandler auf dem HAT); das Modem bleibt dann bis zu seinem Neustart stumm. Auf der Platine noch prüfen.
- **Für die Fallen-Firmware:** Befehlsmodus bei 921600 Baud ist sicher (jedes Paket bestätigt). Transparent ist schneller, aber ohne Flusskontrolle nur, wenn die Firmware selbst unter ca. 35 kB/s bleibt. Mehr Bilder/s brächten: JPEG und Senden auf beiden Kernen (laut Messung 1,9 statt 1,45 Bilder/s bei 320 × 240), Graustufen, bei Tag die volle Bildrate der Kamera.
- Noch offen: 1842000 Baud, Graustufen, Messung bei Tageslicht, länger als 20 s.

## Verbindung zur Falle (Stufe 1: WLAN)

**Frage des Entwicklers (14.12.2026): Er braucht iOS und Android, bleibt dann nur eine Web-App?** Antwort: Nicht nur (Flutter, React Native oder zwei native Apps gingen auch), aber eine Web-App auf einem eigenen Server ist der einfachste Weg. Sie läuft auf beiden ohne App-Store, Updates kommen mit dem Server. Grenzen: Mitteilungen aufs gesperrte Handy (Web Push) gibt es auf dem iPhone nur für Web-Apps auf dem Home-Bildschirm (iOS 16.4+) und nur über HTTPS; Bluetooth aus dem Browser geht auf dem iPhone nicht. Deshalb bleibt die SMS für den Alarm, die Web-App ist für Livebild, Fotos und Befehle. Auslösen aus der Ferne nur nach Anmeldung, und die Falle prüft vorher selbst die Türschranke T.

Aufbau in zwei Stufen. **Stufe 1 (gebaut 14.12.2026):** im eigenen WLAN, Server auf dem Mac. **Stufe 2 (gebaut 24.12.2026):** über das A7670E, Server im Internet auf einem kleinen Mietserver, mit HTTPS, am echten Modem noch zu prüfen, siehe „Stufe 2: Web-App über LTE“. Dazwischen: ohne WLAN per SMS, siehe „Ersatzweg über das Modem“. Das Protokoll bleibt gleich: Die Falle baut die Verbindung auf und fragt nach Befehlen (lange Abfrage), das Handy erreicht die Falle nie direkt. Über LTE geht es wegen der NAT des Anbieters nicht anders.

Gebaut:

- **Fallenserver** [`server/fallenserver.py`](../server/README.md), nur Python-Standardbibliothek, Port 8090, Bonjour `_chipread-falle._tcp`. Web-App (`server/web/`) auf Deutsch, für das Handy, hell und dunkel, ohne fremde Dateien. Passwort nur als Hash, Sitzung 30 Tage, Sperre nach 10 Fehlversuchen. Neue Fallen erscheinen in der Web-App und werden mit „Zulassen“ gekoppelt; ihr Schlüssel liegt beim Server nur als Hash. Das Livebild endet nach 60 s (verlängerbar) oder wenn 30 s niemand zuschaut. Bilder nur im Arbeitsspeicher (das letzte je Falle).
- **Simulator** `server/simulator.py`: Falle ohne ESP32 mit Testbildern, damit sich die Web-App auf beiden Handys ausprobieren lässt. 75 Tests (`python3 -m unittest discover -s server`).
- **Testfirmware** [`firmware/verbindungstest`](../firmware/verbindungstest/README.md) (Env `vortest`, `platine`, `native`): WLAN (Daten mit `wlan_einrichten.py` der Teststation), Server per Bonjour oder fest eingetragen, Kopplung, lange Abfrage, Livebild und Foto vom OV7670 als JPEG, Ping, Auslösen **nur simuliert** (LED blinkt rot), Fang-Ereignis mit dem Taster BOOT. HTTP und Textformat in `lib/verbindung`, Chipsichtungen in `lib/sichtungen`, Kopf der Firmware-Pakete in `lib/firmwarepaket`, zusammen 27 Tests am Mac. Kameracode aus `firmware/livetest`.
- Protokoll der Falle: Text mit `name=wert` je Zeile über HTTP/1.1 (Tabelle in `server/README.md`), damit es auf dem ESP32 und später über `AT+CIPSEND` einfach bleibt.

Geprüft (14.12.2026): Server und Simulator mit den Tests und im eingebauten Browser am Mac (Desktop und Handyformat, hell und dunkel): Kopplung, Livebild in beiden Größen, Umschalten, Stoppen, Foto, Ping, Auslösen, Neustart des Servers ohne neue Kopplung, Abmelden. Die Firmware baut für `vortest` und `platine` ohne Warnung.

**Am ESP32 und am iPhone (14.12.2026, `docs/06` Schritt 29):** Kopplung, Livebild, Foto und neues Verbinden nach dem Flashen gehen über WLAN. Livebild 320 × 240 und 640 × 480 je ca. 1,4–1,6 Bilder/s. Bei 640 × 480 kostet je Bild das Umwandeln in JPEG 270–320 ms und das Hochladen 150–390 ms. Ein Android-Handy fehlt noch. **Offen: Das Livebild hat Farbfehler** (Falschfarben mit Höhenlinien, verschobene Zeilen), das Testbild mit Farbbalken ist sauber. Vermutlich ein Wackelkontakt an einer Kameraleitung am Steckbrett, nicht bewiesen. Das Senden über WLAN ist es nicht (`ruhig an` half nicht). Prüfen mit `testbild verlauf` und `leitungen`.

### Chipnummer in der Web-App (16.12.2026)

- **Weg:** Lesemodul → `src/leser.cpp` (UART, Parser `fdxb` aus dem Tischtest) → `lib/sichtungen` → `POST /falle/chip` → Server → Web-App. Für den EM4095 ändert sich nur `leser.cpp`.
- **Bündeln:** Lesungen mit weniger als 30 s Pause sind eine Sichtung. Die erste geht sofort hinaus, weitere höchstens alle 10 s als Nachtrag. Das WL-134 meldet einen Chip einmal je Annäherung, der EM4095 wird ihn bis zu 30-mal je Sekunde liefern, über LTE wäre das zu viel.
- **Nichts doppelt, wenig verloren:** Jede Meldung trägt eine Startnummer und die Nummer der Sichtung, der Server erkennt Wiederholungen. Ohne Verbindung warten 16 Sichtungen im Arbeitsspeicher, die Falle schickt ihr Alter mit (sie hat keine Uhr). **Die Fallen-Firmware muss sie im Flash sichern**, sonst gehen sie bei einem Neustart verloren.
- **Web-App:** letzte Nummer groß über dem Bild, Herkunft aus den ersten drei Ziffern, Name je Nummer für alle Fallen, die letzten 10 Sichtungen (seit 22.12.2026 unter „Zuletzt erkannt“, „Verlauf“ und „Hilfe → Technik“). „Zuletzt erkannt“ zeigt seit 24.12.2026 die Uhrzeit der letzten Lesung statt der ersten, vorher sah es beim Testen so aus, als kämen weitere Lesungen nicht an. Der Server speichert die letzten 500 Sichtungen und die Namen in `~/.chipread/fallenserver`, nicht im Repo, und fragt keine Register ab.
- **Geprüft:** Tests (Server 36, Firmware 22) und die Web-App im eingebauten Browser mit dem Simulator (Breite 390 und 320, hell und dunkel, auch während des Livebilds). **Am Steckbrett mit echtem Modul noch nicht** (`docs/06` Schritt 30).
- **Noch offen für die Falle:** Leser und Kamera abwechselnd (GPIO 11 schaltet auf der Platine das Feld), eine Lesung löst hier nichts aus (Regeln in `docs/08`).

### Oberfläche für die Vereinsmitglieder (22.12.2026)

**Vorgabe des Entwicklers:** erst einmal bei der Web-App bleiben, aber die Oberfläche für die Falle neu machen. Die späteren Nutzer kennen sich mit der Technik nicht aus, alles muss einfach verständlich sein. Bis dahin war sie eine Messoberfläche (dBm, kB/s, Ping, Protokoll), und ob es der Falle gut geht, musste man sich zusammenreimen.

- **Eine Aussage oben:** „Falle ist bereit“, „Die Falle ist zu!“, „Falle ist nicht bereit“ mit Grund oder „Keine Verbindung zur Falle“, jeweils mit dem, was zu tun ist. Vier Bereiche: Falle, Katzen, Verlauf, Hilfe. Alles Technische steht unter Hilfe → Technik. Beschreibung in [`server/README.md`](../server/README.md#am-handy).
- **Ein Fang geht nicht verloren:** Der Server speichert ihn, bis jemand „Die Falle ist wieder leer“ tippt oder die Falle wieder scharf ist. Vorher stand er nur in der Ereignisliste im Arbeitsspeicher.
- **Tür schließen nur mit Blick ins Livebild** und mit Nachfrage. Der Befehl verfällt nach 30 s, wenn die Falle ihn nicht abholt. Vorher hätte er beliebig lange gewartet und die Tür später ohne Aufsicht fallen lassen.
- **Die Web-App behauptet nichts, was die Falle nicht meldet.** Die Testfirmware kennt weder Tür noch Schalter noch Akku, dort steht nur „Falle ist verbunden“ und „Testversion“. **Die Fallen-Firmware muss `scharf`, `tuer`, `betrieb`, `akku` und `hinweis` melden** (Tabelle in `server/README.md`), der Simulator macht es vor.
- **Geprüft:** 65 Servertests und die Web-App in Chromium mit dem Simulator (Breite 390 und 320, hell und dunkel, große Schrift): Fang, Tür schließen und belegt, Name, mehrere Fallen, Neustart des Servers, Handy ohne Netz. **Auf echten Handys, mit der Testfirmware und mit Vereinsmitgliedern noch nicht** (`docs/06` Schritt 36).
- **Offen:** Die Hilfe „Falle aufstellen“ folgt der geplanten Bedienung in `docs/10` (Akku, AUTO/FUNK, Knopf mit Leuchtring), an der fertigen Falle prüfen. Grenzen für Akku (25 und 10 %) und Empfang sind Startwerte. Bildgröße für LTE neu festlegen (640 × 480 schafft dort nur 0,58 Bilder/s). Alle Handys teilen sich ein Passwort, auch für den Bereich Technik.

### Updates über den Server (17.12.2026)

**Frage des Entwicklers:** Kann er die Firmware später über den Server auf die Falle bringen, wenn er sie jetzt einmal flasht? Ja, ab `verbindungstest` 1.2.0. Diese Version muss einmal per USB aufs Board, weil sie den Flash neu aufteilt: zwei Programmplätze zu 3264 kB (`default_8MB.csv`, die Firmware braucht ca. 890 kB) statt einem. WLAN-Daten und Kopplung liegen an derselben Stelle wie vorher und sollten bleiben.

Ablauf:

1. **Packen am Mac:** Version in `src/version.h` erhöhen, dann `python3 server/firmware_paket.py packen --bauen`. Das Werkzeug baut, prüft und signiert die Firmware (Datei `.chipfw`).
2. **Hochladen und freigeben in der Web-App:** Das Paket erscheint nur bei Fallen mit dem gleichen Gerät und einer älteren Version. Geladen wird erst nach „Update starten“.
3. **Die Falle** holt das Paket in Stücken zu 16 kB über die vorhandene Verbindung (`POST /falle/firmware`), prüft zuerst die Signatur, dann Gerät und Version, schreibt in den freien Platz und vergleicht am Ende die Prüfsumme. Geht ein Stück verloren, holt sie nur dieses noch einmal (bis zu 15 Versuche).
4. **Probelauf:** Nach dem Neustart muss der Server der neuen Firmware antworten. Passiert das 5 min lang nicht, stürzt sie ab oder verliert sie den Strom, startet wieder die alte, und die Web-App zeigt „Gescheitert“ mit Grund.

Sicherheit:

- **Signatur (ECDSA P-256 mit SHA-256):** Der private Schlüssel liegt nur auf dem Mac des Entwicklers (`~/.chipread/firmware-schluessel`, auf Wunsch mit Passphrase), nicht im Repo und nicht auf dem Server. Der öffentliche steckt in der Firmware (`src/update_schluessel.h`). Wer den Server übernimmt, kann deshalb keine eigene Firmware aufspielen, auch keine ältere.
- **Schlüssel sichern:** Geht er verloren, nimmt die Falle keine Updates mehr an, dann hilft nur USB.
- **Gerät im signierten Teil:** Steckbrett (`vortest`) und Platine (`platine`) haben andere Pins und anderes PSRAM, jedes braucht sein eigenes Paket.
- USB geht immer. Bootloader und Flash-Aufteilung ändert ein Update nicht.

Geprüft (17.12.2026): 55 Servertests (u. a. falsche Signatur, falsches Gerät, ältere Version, Abbruch, Rückfall, Neustart des Servers mittendrin), 27 Firmware-Tests, beide Fassungen bauen, Web-App mit dem Simulator und einem echten Paket. Der Bootloader des Arduino-Pakets enthält den Rückfall (im Maschinencode nachgesehen). **Am Steckbrett läuft 1.2.0 seit 17.12.2026** (per USB geflasht, WLAN-Daten und Kopplung blieben, der Schlüssel wird gelesen). Das erste Update über den Server (1.2.1, 911 kB über WLAN) ging am selben Tag, ca. 15 s von der Freigabe bis zur laufenden neuen Firmware. Auch der Rückfall geht am Board (1.2.2 ohne Server, nach 5 min wieder 1.2.1), ebenso ein unterbrochenes Laden. Offen sind dort RST im Probelauf und ein verfälschtes Paket (`docs/06` Schritt 31).

**Für die Fallen-Firmware:** Sie darf nur neu starten, wenn die Falle nicht scharf ist, keine Tür gespannt ist, kein Tier darin sitzt und der Akku reicht. Die Stelle dafür ist `updateHindernis()` in `src/main.cpp`, dort steht bisher nur die Prüfung auf Schlüssel und offene Ereignisse. Wer im Probelauf auch Kamera, Leser oder Lichtschranken prüfen will, tut das vor `fernupdate::bestaetigen()`.

### Ersatzweg über das Modem (23.12.2026)

**Wunsch des Entwicklers:** Findet die Falle kein WLAN, soll das Modem starten. Auf Rückfrage gewählt: zuerst per SMS, danach die Web-App über LTE mit einem kleinen Mietserver. Der erste Schritt ist gebaut (Firmware 1.3.0, [README](../firmware/verbindungstest/README.md#ersatzweg-sms-kein-wlan-dann-das-modem)), am echten Modem noch nicht geprüft (`docs/06` Schritt 37).

SMS zuerst, weil der Fallenserver auf dem Mac im Heimnetz läuft: Über LTE erreicht ihn die Falle nicht, eine SMS geht ohne Server. Mit einem Server im Internet geht seit Firmware 1.4.0 auch die Web-App über LTE (nächster Abschnitt).

- **Umschalten** (`lib/smsweg`): 60 s ohne WLAN, auch direkt nach dem Start oder ganz ohne WLAN-Daten. Ein WLAN, das nur wenige Sekunden da ist, zählt nicht. Zurück erst, wenn der Server der gekoppelten Falle antwortet. Bis dahin käme ein Fang auf keinem anderen Weg an.
- **Modem** (`lib/modemsms`): PWR 1 s (auf der Platine startet es zuerst mit 5V_MODEM, PWR nur, wenn es dann nicht antwortet), SIM, APN, SMS-Textmodus, Netz. Aus nur mit `AT+CPOF`, der Strom geht erst weg, wenn es bestätigt hat und schweigt. Antwortet es nicht, bleibt der Strom an.
- **APN:** Der ab Werk fehlende APN wird einmal gesetzt (`internet.telekom`), das Modem merkt ihn sich. Einen vorhandenen lässt die Falle in Ruhe.
- **SMS:** Fang und Chipnummer mit Alter, höchstens 160 Zeichen, Umlaute ausgeschrieben. Grenzen: 12 je Stunde, mit Fängen 20, derselbe Chip einmal je Stunde, „Kein WLAN“ höchstens alle 6 h und nicht nach einem Absturz.
- **Befehle:** nur `status`, nur von der gespeicherten Nummer. Der Absender einer SMS lässt sich fälschen, deshalb löst die Falle per SMS nichts aus.
- **Nichts geht dem Server verloren:** Bisher ging ein Ereignis verloren, wenn der Server gerade nicht da war. Jetzt warten die letzten 8 (und 16 Chipsichtungen) im Arbeitsspeicher und kommen mit ihrem Alter nach.
- **Neustart und Update:** Solange das Modem läuft, nimmt die Falle kein Update an, im Probelauf einer neuen Firmware bleibt das Modem aus. Ein Absturz schaltet 5V_MODEM auf der Platine trotzdem hart ab (siehe „Prüfung vor der Bestellung“, Punkt 8).

Für die Fallen-Firmware offen: Ereignisse und Sichtungen im Flash sichern, mehrere Handynummern (alle Mitglieder), Wecken aus dem Deep Sleep über RI. Ein WLAN ohne erreichbaren Server startet den Ersatzweg nur mit dem Mietserver, nicht mit dem Mac: Der ist auf dem Schreibtisch oft aus, das kostete jedes Mal SMS.

### Stufe 2: Web-App über LTE (24.12.2026)

**Auftrag des Entwicklers:** die Web-App über LTE mit einem Mietserver vorbereiten. Auf Rückfrage gewählt: zuerst eine Testadresse (`<IP>.sslip.io`), später eine eigene Domain, und der Server wird mit einem Skript aus dem Repo eingerichtet. Anleitungen: [`server/README.md`](../server/README.md#auf-dem-mietserver) und [`firmware/verbindungstest`](../firmware/verbindungstest/README.md#mietserver-web-app-auch-über-das-handynetz). **Am echten Modem noch nicht geprüft** (`docs/06` Schritt 38).

- **Server** (`server/mietserver/`): Caddy mit HTTPS vor dem Fallenserver, der nur lokal erreichbar ist und ohne root-Rechte läuft. Firewall, Updates von selbst. Im Internet gilt: ohne Passwort keine Anmeldung, neue Fallen nur 10 min lang nach „Neue Falle hinzufügen“.
- **Verschlüsselung im ESP32** mit mbedTLS, nicht im Modem (`AT+CCH…`): So gilt dieselbe Prüfung für WLAN und LTE, das Modem sieht den Schlüssel der Falle nie, und alles lässt sich ohne Modem testen. TLS 1.2, Name und Zertifikatskette werden geprüft, erlaubt sind nur die vier Stammzertifikate von Let's Encrypt. Ein Aufbau kostet beim ersten Mal ca. 3,8 kB, danach (Sitzung fortgesetzt) ca. 0,3 kB.
- **Modem** im Befehlsmodus (`AT+CIPSEND`, `AT+CIPRXGET`) bei 921600 Baud, weil SMS daneben weitergehen müssen. Laut Messung vom 14.12.2026 bremst das auf 33 statt 38 kB/s, dafür gehen keine Bytes verloren. Klappt die schnelle UART nicht, bleibt es bei 115200 Baud.
- **Umschalten:** wie beim Ersatzweg nach 60 s, hier auch, wenn das WLAN kein Internet hat. Nach Fehlern über LTE wartet die Falle 5 s bis 5 min (verdoppelnd), ein Fang wird sofort versucht. Zurück ins WLAN, sobald der Server darüber antwortet.
- **Fang** immer auch per SMS, solange die Falle über LTE läuft. **Im WLAN kommt weiter keine SMS** (das Modem ist dort aus). Ob ein Fang immer eine SMS schicken soll, ist mit der Fallen-Firmware zu klären.
- **Datenmenge** in Ruhe, am Rechner mit nachgebautem Modem gemessen: 1,8–2,2 MB am Tag zwischen ESP32 und Modem, mit TCP/IP geschätzt ca. 3 MB. Livebild 320 × 240 ca. 1 MB je Minute.

Offen:

- Am ESP32 über WLAN gemessen (24.12.2026, `docs/06` Schritt 38): erster TLS-Aufbau 3,4 s, fortgesetzt ca. 1 s, dazu TCP 0,15–1,3 s, 188 kB Arbeitsspeicher frei (Kamera dabei nicht gestartet).
- Am ESP32 offen: freier Speicher mit Kamera und TLS, 921600 Baud am Steckbrett, Strom, alles über das echte Modem (LTE-Antenne defekt, Ersatz wird bestellt).
- Ob die NAT des Anbieters eine ruhige Verbindung nach weniger als 25 s trennt.
- Updates über LTE (gleicher Weg, ca. 1 MB je Update, bisher gesperrt).
- Web Push auf iPhone und Android (optional, SMS bleibt). HTTPS dafür ist jetzt da.
- Das Ablaufdatum des Zertifikats prüft die Falle nicht. Wechselt Let's Encrypt die Stammzertifikate, braucht sie vorher ein Update.

## Ablauf

1. Plan prüfen (dieses Dokument). Erledigt 02.12.2026.
2. Schaltplan in KiCad, erzeugt per Skript, ERC sauber. Werte des EM4095 nach AN404. Erledigt 02.12.2026, Kameramodul noch festlegen.
3. Layout und Routing (Freerouting), DRC sauber, Fertigungsdateien für PCBWay (Gerber, Stückliste, Bestückungsplan) in `hardware/steuerplatine/fertigung`. Erledigt 02.12.2026 (Autorouter, vor der Bestellung Schaltregler, Schwingkreis und Kameraleitungen ansehen).
4. **Testserie:** 5 Platinen, alle bestückt (Entscheidung 04.12.2026, siehe „Bestellung bei PCBWay“). Zuerst eine Platine in Betrieb nehmen (siehe oben), die anderen erst, wenn sie läuft. Reichweite an der Napfstation gegen das FK-134H messen (11 cm), dann erst die Falle bauen. Messwerte in `docs/06`.
5. Elektronikfach der Kastenfalle an die Platine anpassen (nach dem Zusammenführen von Rev. 23/24).
6. Firmware: EM4095 per RMT, Lichtschranken, Hubmagnet, Kamera, PPP und SMS.

## Offen

- Napfspule (Rev. 28/29): Induktivität und Widerstand nach dem Wickeln am Wickelbrett messen, dann mit der 0,9-m-Zuleitung eingebaut, danach C25/C26 festlegen. Bis Rev. 27 war es die Eingangsspule im Stirnbrett.
- Kameramodul ohne FIFO kaufen: OV7725 mit NoIR-Objektiv 2,8 mm F1,2–F1,6 oder, weil kurzfristig lieferbar, OV7670 mit NoIR-Objektiv 1,7–1,8 mm (siehe „Kamera“). Belegung gegen J15 prüfen. IR-Strahler (Leistung, Anschluss).
- Hubmagnet (6 V, Strom) noch nicht gewählt.
- Ob Leser und Modem gleichzeitig laufen können (Test).
- Ob der 3,3-V-Wandler der Platine den Leser stört (Inbetriebnahme, Punkt 9).
- Livebild über LTE: gemessen 14.12.2026 (320 × 240 1,45 Bilder/s, siehe „Livebild über LTE“). Offen: Übertragungsart (Befehlsmodus oder transparent mit eigener Drosselung), Nachtmodus der Kamera.
- Verbindung zur Falle: Stufe 1 (WLAN, Server auf dem Mac) gebaut 14.12.2026, am ESP32 und iPhone geprüft, Android und die Farbfehler im Livebild offen (`docs/06` Schritt 29). Chipnummer vom Lesemodul in der Web-App gebaut 16.12.2026, das FK-134H liest seit 23.12.2026 fehlerfrei am ESP32, Anzeige am Handy noch testen (Schritt 30). Updates über den Server gebaut 17.12.2026, Update und Rückfall am ESP32 geprüft (Schritt 31). Ersatzweg per SMS ohne WLAN gebaut 23.12.2026, am echten Modem noch zu prüfen (Schritt 37). Stufe 2 (Web-App über LTE, Mietserver mit HTTPS) gebaut 24.12.2026, am echten Modem noch zu prüfen (Schritt 38), eigene Domain offen.
- Ob die Falle ohne Netz scharf gehen darf (Verein, `CLAUDE.md`).
