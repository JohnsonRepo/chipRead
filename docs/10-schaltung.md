# 10 – Schaltung der Eigenbau-Falle

> **Seit 02.12.2026 abgelöst durch die Steuerplatine ([15](15-steuerplatine.md)):** kein Pi, keine Arducam B0423, kein gekauftes Lesemodul (EM4095 auf der Platine), Akku 10 h statt 30 h. Lichtschranken, Hubmagnet, Bedienung, Modem-Anschluss und Sicherheitsregeln aus diesem Dokument gelten weiter.

Stand 05.11.2026, Lage des Lesemoduls und Antenne aktualisiert am 02.12.2026 (Eingangsspule im Stirnbrett, CAD Rev. 23) und am 04.12.2026 (Napfspule am Futternapf, CAD Rev. 28). Gilt für die Eigenbau-Falle, also die Kastenfalle aus [07](07-kastenfalle.md) (Spanplatte, Polycarbonat, Lichtschranken, Napfspule). Wo die Teile sitzen, zeigt das CAD-Modell ab Rev. 12 ([07, Elektronik auf dem Dach](07-kastenfalle.md#elektronik-auf-dem-dach-rev-12)). Für die Vereinsfalle bleibt es bei der Anbindung per Optokoppler aus [04](04-hardware-konzept.md).

## Ergebnis vorweg

- **Der ESP32 bleibt die Steuerung.** Er ist immer an und schläft fast immer, mit den drei gepulsten Lichtschranken braucht er dabei ca. 0,4 mA. Nur er löst den Hubmagneten aus, und er liest den Chip.
- **Pi Zero 2 W, Raspberry-Pi-Kamera und SIM7600G-H-4G-HAT bilden die Kamera- und Funkeinheit.** Der ESP32 schaltet den Pi nur für kurze Sitzungen ein (ca. 1,5 min): nach dem Auslösen, für Kontrollbilder, zu festen Zeiten und auf Abruf.
- **Fernstart (Entscheidung 05.11.2026):** Eine SMS oder ein Anruf an die SIM der Falle weckt sie, nach ca. 1 min kommt das Foto. Dafür bleibt das Modem während des Einsatzes in Bereitschaft im Netz, während Pi und Leser aus sind. Deshalb sitzt das HAT neben dem Pi statt darauf, und der Pi bekommt einen eigenen Schalter.
- **Benachrichtigung ohne App (Vorschlag):** SMS für Alarm und Befehle, E-Mail für Fotos und kurze Videos. Das erreicht alle Mitglieder, auch ohne Telegram. MMS gibt es in Deutschland nicht mehr. Telegram kann zusätzlich laufen.
- **Den Pi nicht statt des ESP32 nehmen.** Er hat keinen Schlafmodus und zieht im Leerlauf ca. 100–130 mA, heruntergefahren immer noch ca. 45 mA. Der Akku wäre nach gut einem Tag leer. Er braucht 20–40 s zum Starten, die Lichtschranke muss aber in Millisekunden reagieren. Und die Falle soll nicht von einem Linux-System mit SD-Karte abhängen.
- **Kamera und Funk laufen nie gleichzeitig mit dem Leser.** Step-down-Wandler, Pi und Modem können die Reichweite verringern. Deshalb erst lesen, dann senden. Während des Lesens ist auch die Bereitschaft aus.
- **Akku (Vorgabe 05.11.2026: ein Einsatz dauert höchstens ca. 30 h, danach wird geladen):** ein wechselbarer Kamera-Akku im NP-F-Format, außen in einem Fach. Er hat 7,2 V wie zwei Li-Ion-Zellen in Reihe, an der Schaltung ändert sich nichts. Ein Einsatz braucht ca. 0,35–0,55 Ah, schon der kleinste NP-F-Akku reicht mit Reserve. Ein Solarmodul ist nicht nötig.
- **Einfache Bedienung für den Verein:** Akku einschieben, Futter hinein, Tür öffnen, Schalter AUTO/FUNK stellen, Taster drücken. Rückmeldung per Leuchtring und SMS, die Elektronik bleibt verschlossen.
- **Aufnahme bei Bewegung (Entscheidung 05.11.2026):** Lichtschranke A hinter dem Eingang startet eine Videoaufnahme. Löst danach ein anderes Tier die Falle aus, sieht man in der Fangmeldung, welches. Der Pi braucht ca. 10–30 s bis zum ersten Bild, das Hereinkommen selbst ist deshalb oft nicht drauf, das Tier in der Falle schon.
- **Funkfernbedienung (Entscheidung 05.11.2026):** Mit einem Kippschalter AUTO/FUNK wählt man, ob die Lichtschranke auslöst oder eine Person per Handsender, wie Modus 1 der Vereinsfalle. FUNK geht auch ohne Netz. Dazu kommt eine **Türschranke** direkt hinter der Tür (Entscheidung 05.11.2026): Solange etwas in der Tür ist, fällt die Tür nicht, in AUTO und in FUNK.

## Blockschaltbild

Den vollständigen Schaltplan als Übersicht erzeugt [`hardware/schaltplan.py`](../hardware/schaltplan.py) als [`hardware/schaltplan.svg`](../hardware/schaltplan.svg). Nach Änderungen an Pins oder Bauteilen in diesem Dokument neu erzeugen.

```
 NP-F-Akku (7,2 V) ─ Akkuplatte ─ Sicherung 5 A ─ VBAT (6,0–8,4 V)
                                                    │
 ┌──────────────────────────────────────────────────┘
 │
 ├─ LDO (MCP1703A) ──► ESP32-S3-Board, immer an, Tiefschlaf mit ULP
 │                     ├─ 3 Lichtschranken: hinten, Eingang A, Tür (IR gepulst, ADC)
 │                     ├─ Taster „Scharf“ mit Leuchtring, Türkontakt
 │                     ├─ Funkempfänger 433 MHz über Kippschalter AUTO/FUNK
 │                     └─ Akkuspannung über Teiler 1 MΩ / 330 kΩ
 ├─ Q2 ─► Hubmagnet 6 V ..................... ESP32, Puls ≥ 0,5 s
 ├─ Q1 ─► Lesemodul, UART zum ESP32 ......... ESP32, nach dem Auslösen
 └─ Q4 ─► Step-down 5 V / 3,2 A ............. ESP32, Bereitschaft und Sitzungen
            │
            ├─ SIM7600G-H-HAT, neben dem Pi ── LTE-Antenne
            │    ├─ RI ───► ESP32 (weckt bei SMS oder Anruf)
            │    └─ PWR ◄── ESP32 (Modem ein und aus)
            └─ Q6 ─► Pi Zero 2 W ............ ESP32, nur für Sitzungen
                       ├─ USB ──► Modem im HAT (Internet)
                       ├─ CSI ──► Kamera
                       ├─ Q5 ───► IR-Strahler 940 nm
                       └─ UART und „Pi ist aus“ ◄──► ESP32
```

## Stromversorgung

| Schiene | Quelle | Geschaltet von | Verbraucher | Strom |
|---|---|---|---|---|
| VBAT 6,0–8,4 V | NP-F-Akku (2 Li-Ion-Zellen in Reihe, mit Schutzschaltung), Akkuplatte, Sicherung 5 A | – | alles | |
| Board, immer an | LDO MCP1703A (2 µA Eigenverbrauch, bis 16 V), je nach Board 3,3 oder 4,0 V, siehe „Mikrocontroller-Board“ | – | ESP32-Board, Empfänger der Lichtschranke (über GPIO), Taster, Türkontakt | Tiefschlaf ca. 10–20 µA, aktiv 40–80 mA |
| Lesemodul | WL-134 direkt an VBAT, 5-V-Module über MCP1703A-5002 | ESP32 über Q1 | Lesemodul | 50–120 mA (Händler) |
| 5 V Funk | Step-down 5 V / 3,2 A (Pololu D36V28F5) | ESP32 über Q4 (vor dem Wandler) | HAT mit Modem, über Q6 der Pi | Bereitschaft geschätzt 5–10 mA am Akku, Sitzung im Mittel 0,4–0,6 A, Spitzen bis ca. 3 A |
| 5 V Pi | 5-V-Schiene | ESP32 über Q6 | Pi, Kamera, IR-Strahler | im Mittel ca. 0,25 A |
| Hubmagnet | VBAT | ESP32 über Q2 | Hubmagnet 6 V | 1–2 A für ca. 0,5 s |
| IR-LEDs der Lichtschranken | VBAT über je 68 Ω | ULP über Q3 | 2 IR-LEDs (hinten, Tür) | je ca. 70–100 mA für ca. 0,1 ms |

### Hauptpfad und Versorgung des Boards

```
               F1 5 A
 Akkuplatte + ────▭─────────────┬───────── VBAT
                                │
                           C1 470 µF / 16 V
                                │
 Akkuplatte − ──────────────────┴───────── GND (Sternpunkt)


 VBAT ──┬──── IN   MCP1703A-3302   OUT ────┬───────┬──── 3V3
        │              GND                 │       │
      1 µF              │                1 µF   220 µF
        │               │                  │       │
 GND ───┴───────────────┴──────────────────┴───────┴────
```

So für ein Board, das 3,3 V direkt am 3V3-Pin bekommt (z. B. ESP32-S3-DevKitM-1). Beim empfohlenen NULA-Board stattdessen ein MCP1703A-4002 an dessen Akkueingang VBAT, 3V3 kommt dann aus dem Regler des Boards. In den Schaltungen unten ist 3V3 immer die 3,3-V-Versorgung des Boards.

### Highside-Schalter (Q4 für die 5-V-Schiene, Q1 für das Lesemodul, Q6 für den Pi)

```
 VBAT ──────┬────────────┐
            │            │ S
        R1 100 kΩ      ┌─┴──┐
            │        G │ Q4 │  P-MOSFET AO4407A
            ├──────────┤    │  (Q1 für den Leser: AO3401A)
            │          └─┬──┘
            │            │ D
            │            └──────────► Step-down IN (bei Q1: VCC Lesemodul)
            │ D
          ┌─┴───┐
          │ Q4a │  N-MOSFET 2N7000 / 2N7002
 ESP32 ───┤     │  Gate über R2 1 kΩ an den ESP32, R3 100 kΩ vom Gate nach GND
      G   └─┬───┘
            │ S
 GND ───────┴───────────────────────
```

- **Aus heißt wirklich aus:** Ist Q4a gesperrt, zieht R1 das Gate auf VBAT, es fließt kein Strom. Im Tiefschlaf hält R3 den Schalter sicher aus. Soll die Bereitschaft während des Tiefschlafs laufen, hält der ESP32 den Pin für Q4a per RTC-Hold auf High.
- **Q6 für den Pi** ist derselbe Aufbau an der 5-V-Schiene: P-MOSFET AO3401A, R1 an 5 V statt an VBAT.
- **Immer die Plusleitung schalten, nie die Masse.** Sonst sucht sich der Strom des Pi einen Weg über UART- und USB-Leitungen.
- **Den Enable-Eingang des Pololu-Wandlers nicht zum Abschalten nutzen.** Laut Pololu zieht der Wandler dann noch ca. 10–20 µA pro Volt Eingangsspannung, an 8 V also bis ca. 160 µA. Das wäre mehr als der ganze Ruhezustand. Deshalb Q4 vor dem Wandler, EN offen lassen.
- **Kein LM2596-Modul:** Es schaltet mit 150 kHz, direkt neben 134,2 kHz. Auch XL4015-Module (180 kHz) meiden. Der Pololu-Wandler (5 V, 3,2 A) hat laut Hersteller einen Verpolschutz. Sein Leerlaufstrom (laut Pololu bis ca. 3 mA) zählt in der Bereitschaft mit.
- Falls die Schutzplatine beim Einschalten von Q4 abschaltet (Einschaltstrom): 100 nF zwischen Gate und Source von Q4 und 10 kΩ zwischen Q4a und Gate einfügen. Das schaltet in ca. 1 ms sanft ein.

## Akku

**Empfehlung: Kamera-Akku im NP-F-Format**, wie für Videoleuchten und Kameramonitore.

- **7,2 V Nennspannung, 8,4 V voll:** dieselben zwei Li-Ion-Zellen in Reihe wie bisher geplant. An der Schaltung ändert sich nichts.
- **Wechseln wie an einer Kamera:** Akku auf die Akkuplatte schieben, bis er einrastet. Zum Laden die Entriegelung drücken und abziehen.
- **Laden:** Viele NP-F-Akkus haben eine USB-C-Buchse und laden am normalen Handy-Ladegerät, mit 4 LEDs oder Display für den Ladestand (z. B. von SmallRig, Viltrox oder B.I.G.). Sonst ein USB-Ladegerät für NP-F-Akkus.
- **Größe:** NP-F550 (ca. 2,2 Ah), NP-F750 (ca. 4,4 Ah) oder NP-F970 (ca. 6,6 Ah). Für 30 h reicht schon der kleinste. Pro Falle zwei Akkus: einer steckt, einer lädt.
- **Schutz:** Die Akkus haben eine eigene Schutzschaltung, die Schutzplatine (BMS) in der Falle entfällt. Die Sicherung bleibt. Unter ca. 6,8 V schaltet der ESP32 alles ab, der Akku wird also nie tiefentladen.
- **Akkuplatte:** eine NP-F-Akkuplatte mit Kabelausgang, wie es sie für Kamera-Rigs und LED-Leuchten gibt, **ohne eingebauten Spannungswandler**: Die Akkuspannung muss direkt herauskommen. Die Platte sitzt außen am Elektronikgehäuse in einem Fach mit Klappe gegen Regen, das Kabel geht durch eine Verschraubung nach innen. Alternativ eine gedruckte Halterung mit Federkontakten.
- **Nach dem Wechsel** startet die Elektronik neu. Die Falle ist dann unscharf und meldet sich per SMS.

**Keine Powerbank.** Die meisten schalten ab, wenn weniger als ca. 50–200 mA fließen, die Falle braucht im Ruhezustand aber nur µA bis wenige mA. Sie liefern nur 5 V, zu wenig für den 6-V-Hubmagneten und die volle Reichweite des WL-134. Und ihr eingebauter Wandler läuft dauernd mit, auch während der Leser liest. Behelfe wie regelmäßige Lastimpulse kosten Strom und halten nicht jede Powerbank wach.

**Akkuschrauber-Akkus (18 V)** gingen auch, dann müssten aber Regler, Hubmagnet und Schwellen geändert werden. Das NP-F-Format passt ohne Änderung.

## Lichtschranken

Prinzip und Stromsparen in [04](04-hardware-konzept.md), Abschnitt „Lichtschranke der Eigenbau-Falle“. Die Falle hat drei gepulste Lichtschranken:

- **Hinten**, kurz vor dem Napf: Sie löst in AUTO aus, wenn die Katze ganz drin ist. In der Kastenfalle ist das Lichtschranke B, 100 mm vor dem Heckbrett und 100 mm hoch.
- **Türschranke** (Entscheidung 05.11.2026), ca. 3–5 cm hinter der geschlossenen Tür und ca. 5–10 cm hoch, im CAD-Modell **T**: 25 mm hinter dem Stirnbrett (48 mm hinter der Tür), 80 mm hoch. Solange sie belegt ist, fällt die Tür nicht, in AUTO und in FUNK. Das schützt eine Katze, die erst halb drin ist, eine zweite Katze in der Tür und die Hände beim Aufstellen. Einen Schwanz, der flach am Boden liegt, sieht sie nicht. Ihn schützt der 25-mm-Spalt unter der geschlossenen Tür ([07](07-kastenfalle.md#schwanzschutz-nachrechnung)).
- **Eingang A** (Entscheidung 05.11.2026), 175 mm hinter dem Stirnbrett und 100 mm hoch wie im Konzept [08](08-erkennung-und-chippruefung.md): Ist sie unterbrochen, startet der ESP32 eine **Videoaufnahme**, damit man sieht, welches Tier hereinkommt und gegebenenfalls die Falle auslöst. Sie löst nichts aus und sperrt nichts. Siehe „Aufnahme an Lichtschranke A“ im Abschnitt Kamera.

Der ULP-Coprozessor des ESP32 taktet alle drei IR-LEDs gemeinsam und misst die drei Empfänger, während der Hauptprozessor schläft. Sender und Empfänger sitzen außen an den Seitenwänden in gedruckten Abdeckungen, die Empfänger gegenüber den Sendern. Jede Abdeckung ist zugleich das Röhrchen: Lichtkanal Ø 5 mm, das 5-mm-Bauteil sitzt 8 mm hinter der Wand am Ende des Kanals (seit Rev. 42, Falle 356 statt 330 mm breit, bis Rev. 41 21 mm; der Abstand Sender–Empfänger bleibt ca. 380 mm; CAD ab Rev. 15, [07](07-kastenfalle.md#abdeckungen-der-lichtschranken-rev-15)).

**Sender:**

```
 VBAT ── R4  68 Ω ── IR-LED hinten (TSAL6200) ──┐
 VBAT ── R4b 68 Ω ── IR-LED Tür (TSAL6200) ─────┤
 VBAT ── R4c 68 Ω ── IR-LED Eingang A (TSAL6200)┤
                                                │ D
                                              ┌─┴──┐
 ESP32 GPIO 4 (ULP) ── 100 Ω ─────────────────┤ Q3 │  AO3400A, 100 kΩ vom Gate nach GND
                                           G  └─┬──┘
                                                │ S
 GND ───────────────────────────────────────────┘
```

**Empfänger**, jeder in einem ca. 3 cm langen schwarzen Röhrchen. Fototransistoren mit Tageslichtfilter, z. B. SFH 300 FA oder SFH 309 FA. GPIO 5 ist nur während der Messung High.

```
 ESP32 GPIO 5 (ULP) ──┬──────────────────────┬──────────────────────┐
                      │ C                    │ C                    │ C
                    ┌─┴──┐                 ┌─┴──┐                 ┌─┴──┐
                    │ FT │ hinten          │ FT │ Eingang A       │ FT │ Tür
                    └─┬──┘                 └─┬──┘                 └─┬──┘
                      │ E                    │ E                    │ E
 GPIO 6 (ADC) ◄───────┤    GPIO 3 (ADC) ◄────┤    GPIO 1 (ADC) ◄────┤
                  R5 4,7 kΩ            R5c 4,7 kΩ             R5b 4,7 kΩ
                      │                      │                      │
 GND ─────────────────┴──────────────────────┴──────────────────────┘
```

**Messung alle 100 ms**, für alle drei Schranken gleich (Schätzwert für alle zusammen ca. 0,4 mA im Mittel):

1. Empfänger einschalten, ca. 100 µs warten, ADC messen: Wert **ohne LED**.
2. IR-LEDs für ca. 100 µs ein, kurz vor dem Ende messen: Wert **mit LED**. LEDs und Empfänger aus.
3. Differenz = mit − ohne. Solange der Strahl frei ist, wird daraus langsam der Normalwert gemittelt.
4. **Unterbrochen** heißt: Die Differenz liegt unter ca. 50 % des Normalwerts. Ist die hintere Schranke oder A **dreimal hintereinander** unterbrochen (0,3 s), weckt der ULP den Hauptprozessor: hinten zum Auslösen, A für die Aufnahme.
5. **Geblendet** heißt: Schon der Wert ohne LED liegt nahe am Anschlag (z. B. Sonne direkt auf dem Empfänger). Dann sagt die Differenz nichts. **Hinten löst geblendet nie aus, an der Tür gilt geblendet als belegt.** Beides ist für die Katze die sichere Seite. A startet geblendet keine Aufnahme.
6. Ist der Normalwert zu klein (Schmutz, verstellt), bleibt die Falle unscharf und meldet „Lichtschranke prüfen“ bzw. „Türschranke prüfen“. Fällt nur A aus, bleibt die Falle scharf, es gibt dann nur keine Aufnahme, und die Statusmeldung sagt es.

**Regeln der Türschranke:**

- **AUTO:** Die Falle löst nur aus, wenn hinten unterbrochen und die Tür frei ist. Ist die Tür belegt, wartet sie, bis sie frei ist und hinten noch etwas ist.
- **FUNK:** Ist die Tür beim Druck auf den Handsender belegt, wartet die Falle bis zu 3 s. Bleibt sie belegt, löst sie nicht aus, und der Ring blinkt schnell.
- Beim Scharfschalten muss die Türschranke frei sein.
- Seit Rev. 28 liegt sie 55 cm vor der Napfspule (Rev. 23 bis 27: 32 mm hinter der Eingangsspule). **Lichtschranke B** liegt dagegen 75 mm hinter der Spulenebene im Feld der Napfspule: bei laufendem Leser prüfen ([06](06-testplan.md), Schritt 23). Ihre Kabel laufen am Ring durch die Nut der Zunge des Spulenhalters, unter der Wicklung hindurch.

R5, R5b und R5c so wählen (im Versuch 2,2–10 kΩ), dass der Wert ohne LED auch in voller Sonne und nachts bei eingeschaltetem IR-Strahler der Kamera unter ca. 2/3 des Messbereichs bleibt. Das ist wichtig, weil der Strahler während der Aufnahme an A leuchtet, während hinten und an der Tür gemessen wird. Das Röhrchen hilft dabei. Kamera und Lichtschranken leuchten beide mit 940 nm. Die Empfänger (SFH 300 FA, empfindlich etwa von 730 bis 1120 nm, am stärksten bei 880 nm) sehen den Strahler ohnehin, mit 850 nm wäre es kaum anders.

## Hubmagnet

```
 VBAT ──────┬─────────────┬──────────────┐
            │             │              │
       C2 1000 µF     Hubmagnet      D1 SB540
         / 16 V          6 V         (Kathode an VBAT)
            │             │              │
 GND ───────┘             ├──────────────┘
                          │ D
                        ┌─┴──┐
                        │ Q2 │  N-MOSFET IRLB8721 (schaltet bei 3,3 V voll durch)
 ESP32 ── 100 Ω ────────┤    │  100 kΩ vom Gate nach GND
                     G  └─┬──┘
                          │ S
 GND ─────────────────────┴──────────
```

- **Puls mindestens 0,5 s**, dann aus: Der Riegelstift darf erst zurückkommen, wenn die Tür unten ist (freier Fall ca. 0,22 s, [07](07-kastenfalle.md#auslösemechanik-riegel-am-hubmagneten)). Der 6-V-Magnet zieht über die ganze Entladung (6,0–8,4 V) sicher an.
- Der **100-kΩ-Pulldown** hält den Magneten aus, solange der ESP32 startet, schläft oder neu startet. Zusätzlich den Pin im Tiefschlaf auf Low halten (RTC-Pin).
- Nach dem Puls den Türkontakt prüfen. Ist die Tür nicht zu, einmal wiederholen, dann melden.
- **Nur der ESP32 kann den Hubmagneten schalten.** Der Pi hat keine Leitung dorthin.

## Funkfernbedienung

Wie Modus 1 der Vereinsfalle: Eine Person beobachtet die Falle und löst selbst aus, wenn die gewünschte Katze ganz drin ist. Das geht mit und ohne Netz.

- **Kippschalter AUTO/FUNK** außen am Gehäuse, wasserdicht, mit Schutzkappe und beschriftet:
  - **AUTO:** Die Lichtschranke löst aus. Der Funkempfänger ist aus und braucht keinen Strom.
  - **FUNK:** Der Funkempfänger ist an, und die Falle löst nur per Handsender aus. Die Lichtschranke löst dann nicht aus, damit keine falsche Katze gefangen wird.
  - Wird der Schalter umgelegt, während die Falle scharf ist, wird sie unscharf und der Ring blinkt. Dann den Taster neu drücken.
- **Handsender:** Taste A ca. 1 s gedrückt halten. Ein kurzer Druck, etwa in der Jackentasche, löst nicht aus.
- **Der Funkbefehl geht über den ESP32**, nicht direkt auf den Hubmagneten. So wird danach gelesen und gemeldet wie immer, und die Türschranke kann sperren.
- **Ohne Netz** zeigt der Leuchtring nach dem Lesen, ob ein Chip gelesen wurde: 3× langsam heißt Chip gelesen, schnell heißt kein Chip. Die SMS mit der Nummer folgt, sobald wieder Netz da ist.

```
 3V3 ── Kippschalter AUTO/FUNK ──┬──────────── VCC   Funkempfänger 433 MHz
                                 │
                                 ├──► ESP32 GPIO 17 (FUNK = High)
                                 │
                              100 kΩ
                                 │
 GND ────────────────────────────┴──────────── GND
                                               D0 ──┬──► ESP32 GPIO 2 (Taste A)
                                                    │
                                                 100 kΩ
                                                    │
                                               GND ─┘
```

- **Empfänger:** 433-MHz-Empfänger mit Decoder für Lerncodes (EV1527) und Logikausgängen, z. B. QIACHIP RX480E-4. Laut Anleitung 3,3–5 V, höchstens 5 mA Ruhestrom, vier Ausgänge. Die Betriebsart „Taster“ wählen: Der Ausgang ist High, solange die Taste gedrückt ist. An 3,3 V passen die Ausgänge direkt zum ESP32. Dazu passende Handsender, z. B. TX118SA-4.
- **Anlernen** (einmal beim Bau): Lerntaste am Empfänger einmal drücken, dann Taste A am Handsender. Nur angelernte Handsender lösen aus.
- **Reichweite** vor Ort testen. Die Antenne (ca. 17 cm Draht) senkrecht innen an der Gehäusewand, weg von Metall.
- Den Handsender der Vereinsfalle anzulernen ginge eventuell auch, wenn er einen Lerncode sendet. Dann lösen aber beide Fallen aus, wenn beide in Reichweite sind.

**Türschranke:** Solange etwas in der Tür ist, fällt die Tür nicht. Wird per Funk ausgelöst, während die Türschranke belegt ist, wartet die Falle bis zu 3 s, sonst löst sie nicht aus. Aufbau und Regeln im Abschnitt „Lichtschranken“.

## Lesemodul

```
 Q1 (Highside wie oben) ──┬──────────── VCC   Lesemodul (WL-134 direkt an VBAT,
                          │                    5-V-Module über MCP1703A-5002)
                      100 µF
                          │
 GND ─────────────────────┴──────────── GND
                                        TX ── 1 kΩ ──┬──► ESP32 RX
                                                     │
                                                  1,8 kΩ  (nur bei 5-V-Pegel)
                                                     │
                                        GND ─────────┘
```

- **TX-Pegel vorher messen** ([09](09-testbox.md), Inbetriebnahme Schritt 4): 5 V → Teiler wie gezeichnet. 3,3 V → nur 1 kΩ in Reihe, ohne 1,8 kΩ.
- **Ab 04.12.2026 (CAD Rev. 28):** ein Leser für die **Napfspule**, eine selbst gewickelte Rahmenspule (23 Windungen CuL 0,4, Ziel ca. 570 µH wie die Eingangsspule) um den Fallenraum, 105 mm vor der Napfmitte, seit Rev. 29 in einem gedruckten Wickelrahmen gewickelt und vergossen, seit Rev. 30 in Spulennuten oben im Boden und unten in den Oberholmen ([07](07-kastenfalle.md#napfspule-am-futternapf-rev-28)). Der Leser sitzt im Elektronikfach vorn neben der Trennwand, mit der [Steuerplatine](15-steuerplatine.md) auf der Platine. Die Zuleitung (ca. 0,9 m, verdrillte Litze) läuft im rechten Kabelkanal nach vorn und durch eine eigene Kabelverschraubung M12 in der rechten Stirnseite ins Gehäuse. Eingebaut abgleichen. Lesen und Auslösen am Napf: Vorschlag in [08](08-erkennung-und-chippruefung.md#lesen-am-napf-rev-28).
- *Vom 02.12. bis 04.12.2026 (CAD Rev. 23 bis 27):* ein Modul für die Eingangsspule im Stirnbrett ([07](07-kastenfalle.md#eingangsspule-im-stirnbrett-rev-23)), die Zuleitung direkt durch die Vorderwand des Gehäuses. Das Lesemodul-Gehäuse am Oberholm und das zweite Modul entfallen seit Rev. 23.
- Keine Leitung durch die Öffnung der Spule führen und keine um den Kasten schleifen (siehe [Aufbau](#aufbau)). Die Zuleitung der Napfspule verdrillt lassen.
- Während das Modul liest, sind Lichtschranke, Modem und 5-V-Schiene aus.

## Kamera- und Funkeinheit

### Pi und HAT

- **Hinweis (10.12.2026):** Vorhanden ist die Version (B) des HATs. Sie steckt per Federstiften unter dem Pi Zero, hat aber keine 12-polige Leiste: RI und DTR fehlen (Schaltplan, siehe [15](15-steuerplatine.md)).
- **Das HAT sitzt neben dem Pi, nicht darauf.** Aufgesteckt teilen sich beide die 5-V-Leitung der Stiftleiste, dann liefe der Pi in der Bereitschaft mit. Getrennt bekommt das HAT die 5 V direkt vom Wandler, über beide 5-V-Pins (2 und 4) und zwei GND-Pins seiner Buchsenleiste oder angelötet. Der Pi bekommt seine 5 V über Q6. **1000 µF / 10 V (low ESR)** direkt am HAT fangen die Sendespitzen des Modems ab (bis ca. 2 A). Leitungen kurz und dick (0,5 mm²).
- **Modem über USB anschließen:** Micro-USB-OTG-Kabel von der Datenbuchse des Pi („USB“) zur Buchse „USB“ des HATs. Das Modem erscheint dann als Netzwerkadapter (RNDIS- oder QMI-Modus, Anleitungen im Waveshare-Wiki). Die UART des Pi bleibt frei für den ESP32.
- **Steuerleitungen** vom HAT zum ESP32 über die 12-polige Leiste des HATs. Laut Schaltplan liegen RI und DTR dort auf 3,3-V-Pegel:

  ```
   HAT, 12-polige Leiste                     ESP32-Board

   RI  ───────────── 1 kΩ ──────────────────► GPIO 21 (Weckeingang)
   DTR ───────────── 100 kΩ ─────────────────  3V3
   PWR (Jumper gezogen) ◄── 1 kΩ ──┬────────── GPIO 1
                                   │
                                100 kΩ
                                   │
   GND ────────────────────────────┴────────── GND
  ```

  - **RI** geht bei einer SMS oder einem Anruf kurz auf Low und weckt den ESP32.
  - **DTR auf High** erlaubt dem Modem den Schlafmodus (`AT+CSCLK=1`). Ist DTR auf dem HAT schon hochgezogen, entfällt der Widerstand.
  - **PWR:** Den PWR-Jumper ziehen und den mittleren Pin an den ESP32 legen. Ein High-Puls von ca. 1–2 s schaltet das Modem ein, ca. 3 s schaltet es aus, wie bei den Waveshare-Beispielen über GPIO 6 (Zeiten im Waveshare-Wiki prüfen). So startet der ESP32 das Modem und schaltet es sauber aus, bevor er die 5 V wegnimmt.
- **Jumper:** Flugmodus offen lassen. UART-Auswahl so, dass das Modem nicht an der UART-Leiste hängt (laut einer Händlerbeschreibung Stellung C), notfalls Jumper ziehen.
- **Power-LED des HATs ablöten** (oder ihren Vorwiderstand). Sie leuchtet dauernd und kostet in der Bereitschaft mehrere mA. Die NET-LED lässt sich mit `AT+CNETLIGHT=0` abschalten.
- **Vor dem Einbau am HAT prüfen** (HAT an 5 V, Pi aus, USB-Kabel gesteckt):
  1. **Rückspeisung:** Am 5-V-Pin des Pi muss 0 V liegen. Sonst speist das HAT über die USB-Leitung zurück. Dann die VBUS-Ader über eine Schottky-Diode führen (Pi → HAT).
  2. **3,3-V-Seite:** RI liegt im Ruhezustand auf High, also ca. 3,3 V gegen GND messen. Liegen dort 0 V, bezieht das HAT seine 3,3 V sonst vom Pi. Dann den 3,3-V-Pin der HAT-Leiste (Pin 1) aus dem 3V3 des Boards versorgen (nur wenige µA).
  3. **Bereitschaftsstrom** mit eingebuchtem, schlafendem Modem messen. Geschätzt 3–8 mA bei 5 V.

### Fernstart per SMS oder Anruf

Ist der Pi aus, erreicht ihn keine Telegram- oder WhatsApp-Nachricht. Deshalb weckt man die Falle über das Mobilfunknetz:

1. Während des Einsatzes ist das Modem in **Bereitschaft**: eingebucht und im Schlafmodus, Pi und Leser sind aus. Kosten geschätzt 5–10 mA am Akku (Modem, HAT, Wandler im Leerlauf), messen.
2. Eine **SMS** an die Nummer der Falle (z. B. „foto“, „live 10“, „status“) oder ein **Anruf** zieht RI kurz auf Low. Das weckt den ESP32.
3. Der ESP32 schaltet den Pi ein (Q6). Der Pi liest die SMS über USB aus dem Modem, prüft den Absender gegen eine Liste erlaubter Nummern, führt den Befehl aus und löscht die SMS. Nach ca. 1 min ist das Foto da. Ein Anruf wird abgewiesen, kostet nichts und löst ein Foto aus. Ihn kann man aber nicht nach Absender filtern. Stören fremde Anrufe, nur SMS zulassen.
4. Bei 30 h pro Einsatz läuft die Bereitschaft rund um die Uhr. Bei Bedarf lässt sie sich per Befehl auf bestimmte Zeiten beschränken, außerhalb meldet sich die Falle dann nur nach dem Auslösen und zu den festen Zeiten.
5. **Während der Leser liest, ist die Bereitschaft aus.** Der ESP32 schaltet das Modem per PWR ab und dann Q4. Danach bucht sich das Modem in ca. 20 s wieder ein.

**SIM-Karte:** muss SMS und Anrufe können, also keine reine Daten-SIM. SIM-PIN abschalten.

### Verbindung zum ESP32

```
 Pi Pin 8  (GPIO 14, TXD) ── 1 kΩ ──────────► ESP32 RX
 Pi Pin 10 (GPIO 15, RXD) ◄── 1 kΩ ────────── ESP32 TX
 Pi Pin 37 (GPIO 26)      ── 1 kΩ ──┬───────► ESP32 „Pi ist aus“
                                    │
                                 100 kΩ
                                    │
 Pi Pin 6  (GND) ───────────────────┴──────── GND
```

- **Keine Rückspeisung:** Ist der Pi aus, schaltet der ESP32 seine beiden Pins zum Pi hochohmig (Eingang ohne Pull-up). Sonst versorgt er den Pi über die Schutzdioden der Eingänge mit und leert den Akku. Die 1-kΩ-Widerstände begrenzen den Strom, falls es doch passiert.
- **Sauber herunterfahren:** Der Pi schickt das Modem in die Bereitschaft oder meldet es ab (`AT+CPOF`), je nach Zeitplan, und fährt herunter. Danach setzt der Kernel GPIO 26 auf High (`gpio-poweroff`). Der ESP32 wartet 2 s und schaltet Q6 aus, ohne Bereitschaft auch Q4. **Spätestens nach 5 min** schaltet er hart ab, auch wenn der Pi hängt (auf Befehl länger, z. B. für ein Live-Bild).
- **Einstellungen am Pi:**

  ```
  # /boot/firmware/config.txt
  enable_uart=1
  dtoverlay=disable-bt
  dtoverlay=gpio-poweroff,gpiopin=26
  ```

  In `/boot/firmware/cmdline.txt` den Eintrag `console=serial0,115200` löschen, sonst landen Startmeldungen und Login beim ESP32.
- **SD-Karte schützen:** Das harte Abschalten darf nichts kaputt machen. Deshalb das Dateisystem schreibgeschützt betreiben (Overlay-Dateisystem in `raspi-config`), Fotos nur im RAM zwischenspeichern und eine SD-Karte für Dauerbetrieb (High Endurance) verwenden.

### Kamera und IR-Strahler

**Kauf** (Entscheidung des Entwicklers 12.11.2026: Starlight-Kamera mit IMX462, die Kamerahaube ist ab Rev. 18 dafür ausgelegt):

- **Arducam B0423:** 2 MP, Sony-Sensor IMX462, motorisierter IR-Sperrfilter, Objektiv M12 mit 4,3 mm. Im nahen Infrarot deutlich empfindlicher als das Camera Module 3, mit 940 nm also hellere Nachtbilder. Platine 38 × 38 mm. Bildfeld laut Arducam-Doku 80° × 45°, die Produktseite nennt 90° × 74° (ungeprüft, das Modell rechnet mit der kleineren Angabe). Die Kamera sitzt **hochkant** in der Haube, die lange Bildseite längs der Falle ([07](07-kastenfalle.md#elektronik-auf-dem-dach-rev-12)). Das Bild dreht der Dienst auf dem Pi vor dem Versand um 90°.
- **IR-Sperrfilter:** Er schaltet laut Hersteller selbst um und klickt dabei. In der Falle soll er dauerhaft offen bleiben (Nachtstellung), sonst klickt es womöglich, wenn die Kamera beim Start an A umschaltet und die Katze gerade hereinkommt. Wie man ihn festhält (Lichtsensor abdecken, Motor in Nachtstellung abklemmen oder per Software), beim Tischtest klären. Mit offenem Filter sind Tagbilder rotstichig wie bei einer NoIR-Kamera.
- **Objektiv:** M12, wechselbar, kein Autofokus. Beim Einbau auf die Mitte der Falle scharf stellen (ca. 45 cm) und den Objektivring mit einem Tropfen Kleber sichern. Zeigt die Kamera quer zu wenig von der Falle, ein M12-Objektiv mit kürzerer Brennweite nehmen.
- **Nicht geeignet** sind IMX462-Module mit festem IR-Sperrfilter wie die Arducam B0444, sie sehen kein IR-Licht.
- **Alternativen:** Camera Module 3 NoIR Wide (120° diagonal, Autofokus, Platine 25 × 24 mm, im Infrarot weniger empfindlich) oder für echte Tagfarben die Arducam 8MP IMX219 mit IR-Cut (B0154). Dann die Kameramaße im CAD-Skript zurückstellen (`kam_*`, Rev. 17).
- **Kabel:** Der Zero hat einen 22-poligen Kameraanschluss. Hat die Kamera ebenfalls 22 Pole (bei der B0423 laut Recherche so), braucht es ein Kabel 22 auf 22 Pole, sonst 22 auf 15. Länge ca. 15 cm. Beim Auspacken prüfen, welcher Stecker verbaut ist und was beiliegt.
- **Einrichten:** Den Eintrag für den Sensor in `/boot/firmware/config.txt` nach der Arducam-Anleitung setzen (für den IMX462 ein `dtoverlay`). Danach zeigt `rpicam-hello --list-cameras` den Sensor.

**Betrieb:**

- Nachts braucht jede Kamera IR-Licht, in der abgedeckten Falle gibt es kein Restlicht, das sich verstärken ließe. **Kein Weißlicht-Blitz**, das stresst die Katze.
- **Strahler mit 940 nm** (Entscheidung 12.11.2026): Er glimmt nicht, die Katze sieht ihn nicht. 850-nm-LEDs glimmen schwach rot, ob Katzen das bemerken, ist nicht belegt. Wildkameras für scheue Tiere nehmen deshalb 940 nm („No Glow“). Die Bilder werden dunkler als mit 850 nm, in der Falle sind es aber nur 20–80 cm. Vorher testen ([06](06-testplan.md), Schritt 9).
- Die B0423 hat keinen Autofokus, das Objektiv bleibt fest eingestellt (siehe oben).
- Kurze Videos nimmt der Pi mit `rpicam-vid` auf, 10 s sind ca. 2–5 MB.

**Aufnahme an Lichtschranke A** (Entscheidung 05.11.2026): Damit man sieht, welches Tier hereinkommt und ob ein anderes Tier als die gesuchte Katze die Falle auslöst.

1. A ist 0,3 s unterbrochen, die Falle ist scharf (AUTO oder FUNK). Der ULP weckt den ESP32, er schaltet die 5-V-Schiene und den Pi ein und schickt per UART „Aufnahme“.
2. Der Pi startet die Kamera als Erstes, noch vor dem Netz, und nimmt mit IR auf. Er nimmt auf, bis A und hinten 30 s frei sind, höchstens 3 min.
3. **Löst die Falle während der Aufnahme aus**, nimmt der Pi noch 20 s weiter auf und schickt das Video mit der Fangmeldung (siehe „Ablauf“, Schritt 6). Es zeigt dann das Tier, das ausgelöst hat.
4. **Ohne Fang** bleibt das Video auf der SD-Karte. Die nächste Statusmeldung nennt die Zahl der Besuche, `videos` per SMS schickt die letzten Videos per E-Mail. Soll jeder Besuch sofort gemeldet werden, ist das eine Einstellung.
5. Danach 5 min Sperrzeit und höchstens 20 Aufnahmen pro Einsatz (beides einstellbar), damit ein Tier, das immer wieder hereinschaut, den Akku nicht leert.

- **Startzeit:** Raspberry Pi OS Lite braucht auf dem Zero 2 W ca. 20–40 s bis zum ersten Bild. Mit einem schlanken System (keine unnötigen Dienste, Kamera-Dienst vor dem Netzwerk) sind ca. 10–15 s erreichbar (Schätzung, messen). Eine Katze, die vorsichtig ist, braucht oft länger bis zum Napf, dann ist das Auslösen drauf. Geht ein Tier zügig durch, zeigt das Video es erst in der geschlossenen Falle. Das reicht, um das Tier zu erkennen.
- **Nicht verzögern:** Das Auslösen wartet nicht auf die Kamera, sonst geht die Katze womöglich wieder. Wer das Hereinkommen selbst sehen will, braucht eine Kamera, die in ca. 1 s bereit ist: ein ESP32-S3-Kameraboard mit eigener Kamera (schwächere Nachtbilder, mehr Programmierarbeit) oder eine handelsübliche Wildkamera, die auf die Falle zielt.
- **Vor dem Lesen:** Der Leser liest nie gleichzeitig mit Pi und Modem. Falls der Verein „Lesen vor dem Auslösen“ wählt, liest erst der Leser, und die Aufnahme beginnt danach.

```
 5 V ── R6 27 Ω / 0,5 W ── IR-LED 940 nm ── IR-LED 940 nm ──┐
 5 V ── R7 27 Ω / 0,5 W ── IR-LED 940 nm ── IR-LED 940 nm ──┤
                                                            │ D
                                                          ┌─┴──┐
 Pi Pin 33 (GPIO 13) ── 100 Ω ────────────────────────────┤ Q5 │  AO3400A
                                                       G  └─┬──┘  100 kΩ vom Gate nach GND
                                                            │ S
 GND ───────────────────────────────────────────────────────┘
```

LEDs: Vishay TSAL6400 (940 nm, ±25°, 5 mm). Flussspannung ca. 1,35 V, höchstens 100 mA Dauerstrom, deshalb 27 Ω statt bisher 18 Ω: je Strang ca. 85 mA. Der Strahler leuchtet nur während der Aufnahme, nur ein und aus, keine PWM-Dimmung (sie würde die Messung der Lichtschranken und das Kamerabild stören). **Reicht das Licht nicht,** einen dritten Strang gleicher Art dazu.

### Software (später)

- **Pi:** Raspberry Pi OS Lite und ein Dienst: Ereignis vom ESP32 lesen, beim Fernstart die SMS aus dem Modem lesen und den Absender prüfen, Fotos aufnehmen (`rpicam-still`), Videos bei einer Aufnahme an A (`rpicam-vid`, als Erstes nach dem Start), SMS senden (AT-Befehle über USB) und Fotos per E-Mail (SMTP), Befehle abholen, Modem in die Bereitschaft schicken oder abmelden, herunterfahren.
- **Benachrichtigung:** siehe nächster Abschnitt.
- **Datenvolumen:** ein Foto ca. 200–300 kB, bei 5–10 Sitzungen am Tag ca. 100–200 MB im Monat. SIM mit LTE, SMS-Flat und Telefonie (in Deutschland ist Band 20 auf dem Land wichtig, das SIM7600G-H kann es).
- **ESP32:** ESP-IDF mit ULP-Programm für Lichtschranke, Taster und Türkontakt.

### Benachrichtigung

**Vorschlag (05.11.2026): SMS und E-Mail.** Nicht alle Mitglieder des Vereins haben Telegram. SMS und E-Mail erreichen jeden, ohne App und ohne Konto bei einem Dienst.

| Kanal | Wofür | Hinweise |
|---|---|---|
| **SMS** | Alarm („Falle zu“, Chipnummer, Akku schwach, Störung) an alle eingetragenen Nummern, Befehle an die Falle | Jede Nummer bekommt eine eigene SMS, deshalb eine SIM mit SMS-Flat. Braucht kaum Bandbreite und kommt auch an, wenn das Netz für Fotos zu schwach ist |
| **E-Mail** | Fotos und kurze Videos (10 s ca. 2–5 MB) an eine Verteilerliste | Eigenes Postfach für die Falle, Versand per SMTP. Kostet nur Datenvolumen |
| Anruf (optional) | Nachts als Wecker für die Person mit Bereitschaftsdienst | Die Falle lässt es kurz klingeln und legt auf, das kostet nichts |
| Telegram (optional) | Zusätzlich für alle, die es haben | läuft während der Sitzungen mit |

- **Befehle per SMS** von erlaubten Nummern, z. B. `foto`, `video`, `videos` (die letzten Aufnahmen an A), `status`, `scharf`, `unscharf`. Fotos und Videos gehen per E-Mail raus, die Antwort kommt per SMS.
- **MMS geht nicht mehr.** Vodafone hat sie im Januar 2023 abgeschaltet, Telekom, 1&1 und O2 Ende Juni bzw. Anfang Juli 2026. Innerhalb Deutschlands waren außerdem nur ca. 300 kB erlaubt, für Video viel zu wenig.
- **WhatsApp** ginge nur über die WhatsApp Business Platform von Meta: Meta-Business-Konto, genehmigte Nachrichtenvorlagen, ca. 4–6 Cent pro Meldung, Befehle nur über einen eigenen Server. Für diesen Zweck zu aufwendig. Inoffizielle Bibliotheken, die ein normales WhatsApp-Konto fernsteuern, verstoßen gegen die Nutzungsbedingungen.
- **Live-Video** geht weder per SMS noch per E-Mail. Auf Befehl kommt ein kurzes Video per E-Mail. Ein echtes Live-Bild ginge nur über ein VPN (z. B. Tailscale) mit App auf dem Handy.

## Taster, Türkontakt und Akkuspannung

```
 3V3 ── Taster „Scharf“ ──┬──► ESP32 (ULP)        aktiv High
                          │
                       100 kΩ
                          │
 GND ─────────────────────┘

 3V3 ── 1 MΩ ──┬──► ESP32 (ULP)                   Low = Tür zu (3,3 µA, solange zu)
               │
         Reedkontakt, schließt bei geschlossener Tür (Magnet in der Tür)
               │
 GND ──────────┘

 ESP32 ── 1 kΩ ── LED-Ring des Tasters ── GND      im Betrieb aus, blinkt nur nach dem Drücken

 VBAT ── 1 MΩ ──┬─────┬──► ESP32 ADC              8,4 V → 2,1 V, 6,3 µA
                │     │
             330 kΩ  100 nF
                │     │
 GND ───────────┴─────┘
```

## Mikrocontroller-Board

Das vorhandene Board mit Display eignet sich nicht. Display, Regler und USB-Wandler ziehen im Ruhezustand ein Vielfaches des ganzen Budgets.

**Empfehlung: Soldered NULA DeepSleep ESP32-S3**

- Für Tiefschlaf gebaut: laut Hersteller ca. 7 µA. Die RGB-LED lässt sich mit der Lötbrücke JP1 abtrennen.
- Modul ESP32-S3-WROOM-1-N8R8 wie im Plan, laut Händler 22 GPIOs, USB-C zum Flashen.
- **Eingebaute Echtzeituhr** (PCF85063A): weckt minutengenau zu den festen Zeiten. Der interne Takt des ESP32 driftet im Tiefschlaf um einige Prozent.
- Akkuanschluss VBAT für eine 1S-Li-Ion-Zelle: dort mit ca. 4 V aus einem MCP1703A-4002 versorgen, als hinge eine Zelle dran. Vorher im Schaltplan des Boards nachsehen, ob USB beim Flashen gleichzeitig stecken darf. Sicher ist: Akku abziehen, dann flashen.
- Hersteller in der EU (Kroatien), Shop auch auf Deutsch.

**Alternative: Espressif ESP32-S3-DevKitM-1** (offizielles Board, günstig, alle Pins herausgeführt). Eine Messung ergab ca. 8 µA im Tiefschlaf bei 3,3 V, aber erst nach Entfernen eines 0-Ω-Widerstands auf dem Board, sonst ca. 0,9 mA. Es hat keine Echtzeituhr.

**Nicht geeignet:** Boards mit Display, ESP32-S3-DevKitC-1 (Regler AMS1117, mehrere mA), XIAO ESP32S3 (zu wenige Pins), ESP32-C3 (kein ULP).

## Pinbelegung

ESP32-S3, GPIO-Nummern des Chips. Welche davon das gekaufte Board herausführt, steht in seinem Pinout, die Belegung dann daran anpassen. Funktionen mit RTC-Pin brauchen GPIO 0–21, die ADC-Funktionen GPIO 1–10. Beim Modul mit Octal-PSRAM (N8R8) sind GPIO 35–37 belegt.

| Funktion | GPIO | Hinweis |
|---|---|---|
| Türschranke messen | 1 | ADC1 |
| Funkempfänger, Ausgang D0 | 2 | RTC-Pin, vom ULP abgefragt, 100 kΩ nach GND |
| IR-LEDs der Lichtschranken (Q3) | 4 | RTC-Pin, vom ULP getaktet |
| Empfänger der Lichtschranken versorgen | 5 | RTC-Pin, nur während der Messung High |
| Lichtschranke hinten messen | 6 | ADC1 |
| Lichtschranke A (Eingang) messen | 3 | ADC1. Strapping-Pin, wirkt aber nur mit gesetzter eFuse für die JTAG-Auswahl. R5c hält ihn beim Start auf Low |
| Akkuspannung | 7 | ADC1 |
| Hubmagnet (Q2) | 8 | RTC-Pin, im Tiefschlaf Low halten |
| Lesemodul ein (Q1a) | 9 | |
| 5-V-Schiene ein (Q4a) | 10 | RTC-Pin, in der Bereitschaft im Tiefschlaf High halten |
| „Pi ist aus“ | 11 | Eingang, 100 kΩ nach GND |
| Türkontakt | 12 | RTC-Pin, vom ULP abgefragt |
| Taster „Scharf“ | 13 | RTC-Pin, vom ULP abgefragt |
| Leuchtring des Tasters | 14 | |
| Modem PWR | 15 | Ein-/Aus-Puls, 100 kΩ nach GND |
| Pi ein (Q6a) | 16 | |
| Schalter AUTO/FUNK | 17 | RTC-Pin, vom ULP abgefragt, 100 kΩ nach GND |
| Lesemodul TX → ESP32 | 18 | UART |
| Modem RI | 21 | RTC-Pin, Weckquelle |
| ESP32 TX → Pi | 38 | UART, 1 kΩ in Reihe |
| Pi → ESP32 RX | 39 | UART, 1 kΩ in Reihe |
| ESP32 → Lesemodul RX, falls nötig | 40 | UART |
| Programmieren | USB (19/20) | |

- Der **Funk des ESP32 bleibt aus**, die Verbindung läuft über den Pi. Soll der ESP32 doch WLAN oder BLE nutzen, braucht er einen Regler mit mehr als 250 mA.
- Die Echtzeituhr des NULA-Boards hängt an I²C und einem eigenen Weckpin, beide stehen im Pinout des Boards.

**Pi Zero 2 W:**

| Pin | GPIO | Funktion |
|---|---|---|
| 2, 4 | – | 5 V über Q6 |
| 6 | – | GND, gemeinsam mit dem ESP32 |
| 8 | 14 (TXD) | UART zum ESP32 |
| 10 | 15 (RXD) | UART vom ESP32 |
| 33 | 13 | IR-Strahler (Q5) |
| 37 | 26 | „Pi ist aus“ |
| CSI | – | Kamera, Kabel mit 22 Polen am Zero |
| USB (Daten) | – | Modem im HAT |

Das HAT steckt nicht auf dem Pi, die Stiftleiste des Pi ist frei für diese Leitungen.

## Bedienung im Verein

Die Mitglieder sind keine Technikfans. An der Falle gibt es deshalb **nur den Akku, einen Taster mit Leuchtring und den Schalter AUTO/FUNK**, alles andere läuft per SMS.

1. **Akku einschieben.** Der Leuchtring leuchtet kurz. Nach ca. 1 min kommt die SMS „Falle bereit, Akku 100 %, Netz gut“.
2. **Futter hinein, Tür öffnen.**
3. **Schalter stellen:** AUTO, dann löst die Lichtschranke aus. FUNK, dann löst du mit dem Handsender aus.
4. **Taster drücken.** Der Ring blinkt 60 s, Zeit zum Weggehen. Dann ist die Falle scharf, der Ring geht aus, und die SMS „Falle scharf (AUTO)“ bzw. „(FUNK)“ kommt.

- **FUNK:** Wenn die Katze ganz drin ist, Taste A am Handsender ca. 1 s halten. Das geht auch ohne Netz.

- **Fang:** SMS „Falle zu“ und Foto per E-Mail, mit dem Video von Lichtschranke A, falls eine Aufnahme lief. Wenige Minuten später kommt die Chipnummer per SMS.
- **Besuche ohne Fang** (Lichtschranke A) zählt die Statusmeldung, die Videos holt `videos` per SMS.
- **Abbau:** Tür schließen, Akku abziehen und laden.
- **Fehler:** Der Ring blinkt schnell, und eine SMS sagt im Klartext, was los ist, z. B. „Tür ist zu, erst öffnen, dann Taster drücken“ oder „Türschranke verdeckt“.
- **Per SMS** an die Nummer der Falle: `status`, `foto`, `aus`.
- **Aufkleber** am Gehäuse mit den vier Schritten und der Telefonnummer der Falle.
- **Ohne Netz** bleibt die Falle in AUTO nach diesem Vorschlag unscharf, weil sie einen Fang nicht melden könnte. Ob sie ohne Netz trotzdem scharf gehen darf, dann nur mit regelmäßiger Kontrolle vor Ort, entscheidet der Verein. In FUNK ist ohnehin jemand vor Ort, dort geht es auch ohne Netz.

**Verborgen:** Die Elektronik sitzt in einem verschraubten Gehäuse, die Kabel laufen in Kanälen oder unter Abdeckungen, die LTE-Antenne liegt innen, Lichtschranke und Kamera stecken unter gedruckten Abdeckungen. Zugänglich sind nur Akkufach, Taster, Schalter und Aufkleber.

## Ablauf

1. **Aufstellen** wie in „Bedienung im Verein“. Vor dem Scharfschalten prüft der ESP32 Tür, alle drei Lichtschranken, Akku und Netz. Stimmt etwas nicht, blinkt der Leuchtring schnell, die Falle bleibt unscharf, und eine SMS nennt den Grund (sofern Netz da ist).
2. **Warten:** Der ESP32 schläft, der ULP misst alle 100 ms alle drei Lichtschranken und fragt Taster und Türkontakt ab. Das Modem ist in Bereitschaft. Zu festen Zeiten (z. B. 8, 14 und 20 Uhr) gibt es eine Statussitzung: Foto per E-Mail mit Akkuspannung und „scharf“.
3. **Fernstart:** SMS oder Anruf, RI weckt den ESP32, der Pi startet und führt den Befehl aus (Foto, Video, Status). Danach ist der Pi wieder aus, das Modem bleibt in Bereitschaft.
4. **Bewegung am Eingang:** A ist 0,3 s unterbrochen. Pi ein, Aufnahme (siehe „Aufnahme an Lichtschranke A“). Ohne Fang ist der Pi danach wieder aus.
5. **Auslösen:** In AUTO ist der Strahl hinten 0,3 s unterbrochen, in FUNK ist Taste A des Handsenders ca. 1 s gedrückt. Der ULP weckt den ESP32. Ist die Türschranke frei, gibt er einen Puls auf den Hubmagneten und prüft den Türkontakt. Ist sie belegt, wartet er (Regeln im Abschnitt „Lichtschranken“).
6. **Sofort melden:** Pi ein (oder er läuft schon für die Aufnahme), SMS „Falle zu“ an alle, Foto per E-Mail (nachts mit IR), mit dem Video von A, falls eine Aufnahme lief. Nach ca. 1–2 min ist der Pi wieder aus.
7. **Lesen:** Lichtschranken aus, Modem und 5-V-Schiene aus, Lesemodul ein, bis zu 5 min lesen. Nach drei gleichen Nummern ist Schluss, dann Lesemodul aus.
8. **Chipnummer melden:** Pi ein. Er bekommt per UART Uhrzeit, Chipnummer (oder „kein Chip gelesen“), Akkuspannung und Türstatus, schickt die Nummer per SMS und 2–3 Fotos per E-Mail und fährt herunter.
9. **Solange die Tür zu ist:** alle 30 min (einstellbar) erst kurz lesen, dann ein Kontrollbild per E-Mail.
10. **Akku:** Unter ca. 7,0 V steht in jeder Meldung eine Warnung, und die Bereitschaft geht aus. Unter ca. 6,8 V kommt die letzte Meldung „Akku leer, Falle unscharf“, danach löst die Falle nicht mehr aus. Eine Falle, die keinen Fang mehr melden kann, soll auch keinen machen. So wird der Akku auch nie tiefentladen.
11. **Uhrzeit:** Die Echtzeituhr des Boards (sonst der ESP32 selbst) weckt zu den festen Zeiten. Der Pi stellt sie bei jeder Sitzung nach der Netzzeit.

**Bleibt eine Statusmeldung aus, hinfahren.** Die Fernüberwachung ersetzt nicht die regelmäßige Kontrolle vor Ort.

**Live-Video** ginge über ein VPN (z. B. Tailscale), weil Mobilfunkanschlüsse von außen meist nicht erreichbar sind, und kostet ca. 100 mAh pro 10 min. Befehle im Telegram-Chat (falls genutzt) holt der Pi bei der nächsten Sitzung ab, sofort geht es per SMS oder Anruf.

## Strombilanz

Schätzwerte, Methode wie in [04](04-hardware-konzept.md). Angenommen für eine Sitzung: Pi mit Kamera ca. 0,25 A und HAT ca. 0,2 A bei 5 V, 90 s lang, Wandler mit 85 % Wirkungsgrad.

| Verbraucher | Ladung |
|---|---|
| Sitzung Kamera und Funk, gutes Netz (ca. 1,5 min) | ca. 10 mAh |
| Sitzung bei schlechtem Netz (ca. 3 min) | ca. 20 mAh |
| Auslösung: 5 min lesen (WL-134) und ESP32 aktiv | ca. 14 mAh |
| Aufnahme an Lichtschranke A ohne Fang: Pi starten, ca. 1 min Video, herunterfahren, nichts senden | ca. 8–10 mAh |
| Live-Bild 10 min | ca. 100 mAh |
| Bereitschaft: Modem eingebucht und schlafend, Pi aus (grob 5–10 mA) | 5–10 mAh pro Stunde |
| Funkempfänger in FUNK (laut Anleitung höchstens 5 mA) | höchstens ca. 0,15 Ah in 30 h |
| Pi dauernd an statt ESP32 (ca. 0,12 A bei 5 V) | ca. 2,3 Ah pro Tag |

**Ein Einsatz von 30 h** (Vorgabe 05.11.2026, danach wird geladen):

| Betriebsart | Ladung pro Einsatz | mit einem NP-F750 (ca. 3,5 Ah nutzbar) |
|---|---|---|
| **Plan:** Pi schläft, Bereitschaft rund um die Uhr, 4 Statusbilder, 1 Auslösung mit Meldungen und 4 Kontrollbildern, 2 Fernabrufe, 5 Aufnahmen an A | ca. 0,4 Ah, bei schlechtem Netz und 10 mA Bereitschaft ca. 0,65 Ah | 5- bis 9-fache Reserve |
| dasselbe mit 20 Aufnahmen an A (Obergrenze) | ca. 0,55 Ah, bei schlechtem Netz ca. 0,8 Ah | 4- bis 6-fache Reserve |
| Alternative: Pi während des ganzen Einsatzes online (lohnt sich nur mit Telegram) | ca. 3,5–5 Ah | zu klein, mit NP-F970 (ca. 5,3 Ah nutzbar) knapp |

Zum Vergleich längere Einsätze ohne Laden, Laufzeit mit 80 % der Nennkapazität (nutzbar: NP-F550 ca. 1,8 Ah, NP-F750 ca. 3,5 Ah, NP-F970 ca. 5,3 Ah). Gerechnet mit Ruhestrom 40 µA, den drei gepulsten Lichtschranken ca. 0,4 mA, Selbstentladung und 7 mA Bereitschaft, ohne Aufnahmen an A (jede kostet ca. 10 mAh):

| Szenario | pro Tag | 2,8 Ah nutzbar | 5,6 Ah nutzbar |
|---|---|---|---|
| Warten, 1 Statusbild am Tag | ca. 21 mAh | ca. 117 Tage | ca. 205 Tage |
| **Warten, 3 Statusbilder am Tag** | ca. 41 mAh | **ca. 64 Tage** | ca. 118 Tage |
| dasselbe bei schlechtem Netz | ca. 71 mAh | ca. 38 Tage | ca. 72 Tage |
| 1 Auslösung am Tag (2 Meldungen und 4 Kontrollbilder), 3 Statusbilder | ca. 115 mAh | ca. 24 Tage | ca. 46 Tage |
| dasselbe bei schlechtem Netz | ca. 205 mAh | ca. 13 Tage | ca. 27 Tage |
| 2 Auslösungen am Tag (Annahme aus [04]), 3 Statusbilder | ca. 189 mAh | ca. 15 Tage | ca. 29 Tage |
| **Bereitschaft 6 h am Tag** (z. B. abends), 3 Statusbilder, 2 Fernabrufe | ca. 103 mAh | ca. 26 Tage | **ca. 51 Tage** |
| Bereitschaft 12 h am Tag, 3 Statusbilder, 2 Fernabrufe | ca. 145 mAh | ca. 19 Tage | ca. 37 Tage |
| Bereitschaft rund um die Uhr, 3 Statusbilder, 2 Fernabrufe | ca. 229 mAh | ca. 12 Tage | ca. 24 Tage |
| Pi dauernd an statt ESP32 | ca. 2,3 Ah | ca. 1 Tag | ca. 2 Tage |

Bei der Vorgabe von 30 h reicht **jeder NP-F-Akku** mit großer Reserve, auch bei schlechtem Netz, schon der kleinste (NP-F550). Einen großen Akku (NP-F970) bräuchte es nur, wenn der Pi dauernd online bleiben oder die Falle mehrere Tage ohne Laden stehen soll. Ein Solarmodul ist nicht nötig. Die Werte für Sitzung und Bereitschaft sind Schätzungen. Messen, siehe [06](06-testplan.md).

## Aufbau

Die Lage aller Teile steht im CAD-Modell der Kastenfalle (`cad/Kastenfalle`, ab Rev. 12) und in [07, Elektronik auf dem Dach](07-kastenfalle.md#elektronik-auf-dem-dach-rev-12).

- **Elektronikgehäuse** (gedruckt, ASA oder PETG, hell, verschraubt) vorn auf dem Dach direkt hinter dem Stirnbrett, auf zwei Füßen 55 mm über dem Dach, in die Oberholme und ins Stirnbrett geschraubt. Kein Lüftungsloch wird zugedeckt, unter der Kamerahaube entfallen zwei. Links das **Akkufach** mit Klappe (NP-F-Akku auf der Akkuplatte), rechts das **Elektronikfach**: HAT und Pi nebeneinander, darüber die Lochrasterplatine mit ESP32-Board, Wandler und Funkempfänger. Auf dem Deckel Taster mit Leuchtring und Kippschalter AUTO/FUNK. Direkt davor läuft im Stirnbrett der obere Schenkel der Eingangsspule, der Akku steht 32 mm dahinter (im fertigen Aufbau abgleichen). Kabel durch Verschraubungen M12, ein Druckausgleichselement gegen Kondenswasser.
- **Lesemodul** im Elektronikfach (ab Rev. 23), die Zuleitung der Napfspule kommt seit Rev. 28 im rechten Kabelkanal und durch eine eigene Verschraubung M12 in der rechten Stirnseite (bis Rev. 27 die Zuleitung der Eingangsspule direkt durch die Vorderwand). Bis Rev. 22 saßen die Module in einem eigenen Gehäuse am linken Oberholm neben Dach- und Seitenantenne.
- **Lichtschranken:** Türschranke T 25 mm hinter dem Stirnbrett, A 175 mm, B 100 mm vor dem Heckbrett (im Feld der Napfspule). Sender und Empfänger außen an den Seitenwänden in gedruckten Abdeckungen, die zugleich die Röhrchen sind, je ein verdrilltes Kabelpaar zum Gehäuse. Die Kabel laufen in Kabelkanälen außen an den Oberholmen, links und rechts getrennt, am Ring der Napfspule unterbrochen (Kabel dort in der Nut der Zunge).
- **Keine Leiterschleife um den Fallenkörper.** Ein Kabel, das einmal um die Falle läuft, wirkt wie eine Windung der Spule. Das gilt etwa für eine Hinleitung über die linke und eine Rückleitung über die rechte Seite, oder eine Masseleitung zwischen Sender und Empfänger. Darin wird die 134-kHz-Spannung des Lesers induziert, und als geschlossene Schleife entzieht sie dem Leser Energie. Sender und Empfänger nur über das Elektronikgehäuse verbinden. Dasselbe gilt für Metallbänder und Winkel rund um die Falle.
- **Kamera** (Arducam B0423, hochkant) vorn oben in der Kamerahaube unter dem Elektronikgehäuse, 45° nach hinten geneigt, Blick durch das Dach in die Falle. Sie sieht von 5° bis 78° gegen die Senkrechte, also den Boden ab ca. 6 cm hinter dem Stirnbrett bis hinten und den Kopf einer Katze am Napf. Quer sieht sie an Lichtschranke A ca. 17 von 25 cm Breite. Das Objektiv sitzt ca. 6 mm über dem Dach, die zwei IR-Strahler daneben in eigenen Fächern, deren Wände bis aufs Dach reichen (Moosgummi), sonst spiegeln sie sich in der Scheibe. Das Kamerakabel bleibt kurz. **Nur ins Falleninnere filmen** (Datenschutz, keine Passanten).
- **LTE-Antenne** innen an der Rückwand des Elektronikfachs (Kunststoff), mit etwas Abstand zu Akku und Platinen. Ist der Empfang zu schwach, außen und außer Reichweite der Katze. Die GNSS-Antenne des HATs wird nicht gebraucht.
- **Masse sternförmig** am Akku-Minus hinter der Schutzplatine: Hubmagnet, Wandler und ESP32 mit Leser bekommen je eine eigene Leitung. Das Kabel zum Hubmagneten verdrillen.

## Stückliste

Die vollständige Stückliste mit Mengen, Status (vorhanden, bestellt, kaufen, drucken) und Alternativen steht in [`hardware/stueckliste.md`](../hardware/stueckliste.md).

## Offen und zu prüfen

1. **Bestellen:** Kamera (Arducam B0423) mit passendem Kabel und ESP32-S3-Board (NULA DeepSleep). Danach die Pinbelegung an das Pinout des Boards anpassen, Platine, Filterblock und Objektiv der Kamera messen und in `cad/Kastenfalle` eintragen.
2. **HAT prüfen**, siehe „Pi und HAT“: Rückspeisung über USB, 3,3-V-Seite ohne Pi, Strom in der Bereitschaft. Jumper und Belegung der 12-poligen Leiste im Waveshare-Wiki bzw. Schaltplan nachsehen.
3. **Benachrichtigung (entschieden 05.11.2026): SMS und E-Mail.** Liste der Nummern und E-Mail-Adressen anlegen, Postfach für die Falle einrichten.
4. **Betriebsart:** Pi schläft, SMS weckt. Mit SMS und E-Mail braucht es keinen dauerhaft eingeschalteten Pi.
5. **Akku:** NP-F-Modell und eine Akkuplatte ohne Spannungswandler auswählen.
6. **Verein:** Darf die Falle in AUTO ohne Netz scharf gehen, dann nur mit Kontrolle vor Ort?
7. **Funk und Türschranke:** Ruhestrom des Empfängers messen, Reichweite vor Ort testen. Prüfen, dass die Tür nicht fällt, solange etwas in der Türschranke ist, in AUTO und in FUNK. Dafür einen Karton oder Holzklotz nehmen, nicht die Hand.
8. **Aufnahme an A:** Startzeit des Pi bis zum ersten Bild messen und kürzen (Ziel 10–15 s). Nachts mit laufender Aufnahme prüfen, dass der IR-Strahler die Lichtschranken hinten und an der Tür nicht blendet. Im Probebetrieb zählen, wie oft A ohne Fang auslöst, und Sperrzeit und Obergrenze anpassen.
9. **Messen** ([06](06-testplan.md)): Ruhestrom, Sitzung, Bereitschaft, Lichtschranke in der Sonne, Störtest M8 in der Testbox ([09](09-testbox.md)).

## Später möglich

- **Lesen vor dem Auslösen** (offene Entscheidung des Vereins, [04](04-hardware-konzept.md)) braucht keine andere Schaltung, nur andere Firmware: Lichtschranke unterbrochen, erst lesen, dann prüfen, ob die Schranke noch belegt ist, dann auslösen oder nicht.
- **Fernauslösung per SMS:** ein Befehl an den ESP32, der nur auslöst, wenn die Lichtschranke hinten belegt und die Türschranke frei ist. So fällt die Tür nie auf eine Katze, die erst halb drin ist.
- **Zweites Lesemodul** (Seitenpaar, [05](05-antenne.md)): ein weiterer Highside-Schalter und ein UART-Eingang, abwechselnd betrieben. Mit einer einzigen Spule (Eingangsspule ab 02.12.2026, Napfspule ab 04.12.2026) nicht mehr nötig.
- **Lesen am Napf** (Napfspule, ab 04.12.2026, [08](08-erkennung-und-chippruefung.md#lesen-am-napf-rev-28)): A oder T schaltet den Leser ein, er liest, solange B belegt ist; ausgelöst wird nach einer Lesung oder nach einigen Sekunden ohne Lesung (Zeiten einstellbar). Mit dem Pi gilt weiter: Leser nie gleichzeitig mit Pi, Modem und 5-V-Schiene, also Aufnahme an A und Lesen am Napf nacheinander. Mit der Steuerplatine darf der Leser dauernd laufen ([15](15-steuerplatine.md)). Bis 04.12.2026 war das Lesen beim Hereinlaufen durch die Eingangsspule geplant.
- **Eigene iOS-App.**
