# 08 – Schaltung der Eigenbau-Falle

Stand 05.11.2026. Gilt für die Eigenbau-Falle (Holzrahmen, Polycarbonat, Lichtschranke, Zylinderspule). Für die Vereinsfalle bleibt es bei der Anbindung per Optokoppler aus [04](04-hardware-konzept.md).

## Ergebnis vorweg

- **Der ESP32 bleibt die Steuerung.** Er ist immer an und schläft fast immer, mit gepulster Lichtschranke braucht er dabei ca. 0,2 mA. Nur er löst den Hubmagneten aus, und er liest den Chip.
- **Pi Zero 2 W, Raspberry-Pi-Kamera und SIM7600G-H-4G-HAT bilden die Kamera- und Funkeinheit.** Der ESP32 schaltet sie nur für kurze Sitzungen ein (ca. 1,5 min): nach dem Auslösen, für Kontrollbilder und zu festen Zeiten.
- **Den Pi nicht statt des ESP32 nehmen.** Er hat keinen Schlafmodus und zieht im Leerlauf ca. 100–130 mA, heruntergefahren immer noch ca. 45 mA. 2S1P wäre nach gut einem Tag leer. Er braucht 20–40 s zum Starten, die Lichtschranke muss aber in Millisekunden reagieren. Und die Falle soll nicht von einem Linux-System mit SD-Karte abhängen.
- **Kamera und Funk laufen nie gleichzeitig mit dem Leser.** Step-down-Wandler, Pi und Modem können die Reichweite verringern. Deshalb erst lesen, dann senden.
- **Akku:** 2S1P reicht weiterhin für übliche Einsätze. Beim Warten mit 3 Statusbildern am Tag hält er ca. 2 Monate, mit täglichen Auslösungen 2–4 Wochen. 2S2P nur, wenn die Falle lange ohne Laden stehen soll oder die Kamera oft abgerufen wird.

## Blockschaltbild

```
 2 × 18650 ─ BMS 2S ─ Sicherung 5 A ─ Hauptschalter ─ VBAT (6,0–8,4 V)
                                                        │
 ┌──────────────────────────────────────────────────────┘
 │
 ├─ LDO 3,3 V (MCP1703A) ──► ESP32-S3, immer an, Tiefschlaf mit ULP
 │                             ├─ Lichtschranke (IR-LED gepulst, Empfänger am ADC)
 │                             ├─ Taster „Scharf“, Status-LED, Türkontakt
 │                             └─ Akkuspannung über Teiler 1 MΩ / 330 kΩ
 ├─ Q2 ─► Hubmagnet 6 V ..................... ESP32, Puls ca. 0,2 s
 ├─ Q1 ─► Lesemodul, UART zum ESP32 ......... ESP32, nach dem Auslösen
 └─ Q4 ─► Step-down 5 V / 3,2 A ............. ESP32, nur für Sitzungen
            │
            ├─ SIM7600G-H-HAT (5 V über die Stiftleiste) ── LTE-Antenne
            └─ Pi Zero 2 W, HAT aufgesteckt
                 ├─ USB ──► Modem im HAT (Internet)
                 ├─ CSI ──► Kamera
                 ├─ Q5 ───► IR-Strahler 850 nm
                 └─ UART und „Pi ist aus“ ◄──► ESP32
```

## Stromversorgung

| Schiene | Quelle | Geschaltet von | Verbraucher | Strom |
|---|---|---|---|---|
| VBAT 6,0–8,4 V | 2S-Akku, BMS, Sicherung 5 A, Hauptschalter | – | alles | |
| 3V3, immer an | LDO MCP1703A-3302 (2 µA Eigenverbrauch, bis 16 V) | – | ESP32, Empfänger der Lichtschranke (über GPIO), Taster, Türkontakt | Tiefschlaf 10–20 µA, aktiv 40–80 mA |
| Lesemodul | WL-134 direkt an VBAT, 5-V-Module über MCP1703A-5002 | ESP32 über Q1 | Lesemodul | 50–120 mA (Händler) |
| 5 V Kamera/Funk | Step-down 5 V / 3,2 A (Pololu D36V28F5) | ESP32 über Q4 (vor dem Wandler) | Pi, HAT mit Modem, Kamera, IR-Strahler | im Mittel 0,4–0,6 A, Spitzen bis ca. 3 A |
| Hubmagnet | VBAT | ESP32 über Q2 | Hubmagnet 6 V | 1–2 A für ca. 0,2 s |
| IR-LED Lichtschranke | VBAT über 68 Ω | ULP über Q3 | IR-LED | ca. 70–100 mA für ca. 0,1 ms |

### Hauptpfad und 3,3 V

```
              F1 5 A      S1
 BMS P+ ───────▭─────────o/ o────┬───────── VBAT
                                 │
                            C1 470 µF / 16 V
                                 │
 BMS P− ─────────────────────────┴───────── GND (Sternpunkt)


 VBAT ──┬──── IN   MCP1703A-3302   OUT ────┬───────┬──── 3V3
        │              GND                 │       │
      1 µF              │                1 µF   220 µF
        │               │                  │       │
 GND ───┴───────────────┴──────────────────┴───────┴────
```

### Highside-Schalter (Q4 für die 5-V-Schiene, Q1 für das Lesemodul)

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

- **Aus heißt wirklich aus:** Ist Q4a gesperrt, zieht R1 das Gate auf VBAT, es fließt kein Strom. Im Tiefschlaf hält R3 den Schalter sicher aus.
- **Immer die Plusleitung schalten, nie die Masse.** Sonst sucht sich der Strom des Pi einen Weg über UART- und USB-Leitungen.
- **Den Enable-Eingang des Pololu-Wandlers nicht zum Abschalten nutzen.** Laut Pololu zieht der Wandler dann noch ca. 10–20 µA pro Volt Eingangsspannung, an 8 V also bis ca. 160 µA. Das wäre mehr als der ganze Ruhezustand. Deshalb Q4 vor dem Wandler, EN offen lassen.
- **Kein LM2596-Modul:** Es schaltet mit 150 kHz, direkt neben 134,2 kHz. Auch XL4015-Module (180 kHz) meiden. Der Pololu-Wandler (5 V, 3,2 A) hat laut Hersteller einen Verpolschutz.
- Falls die Schutzplatine beim Einschalten von Q4 abschaltet (Einschaltstrom): 100 nF zwischen Gate und Source von Q4 und 10 kΩ zwischen Q4a und Gate einfügen. Das schaltet in ca. 1 ms sanft ein.

## Lichtschranke

Prinzip und Stromsparen in [04](04-hardware-konzept.md), Abschnitt „Lichtschranke der Eigenbau-Falle“. Der ULP-Coprozessor des ESP32 taktet die IR-LED und misst den Empfänger, während der Hauptprozessor schläft.

**Sender** (außen an einer Seitenwand):

```
 VBAT ── R4 68 Ω ── IR-LED 940 nm (TSAL6200), Anode → Kathode ──┐
                                                                │ D
                                                              ┌─┴──┐
 ESP32 (ULP) ── 100 Ω ────────────────────────────────────────┤ Q3 │  AO3400A
                                                           G  └─┬──┘  100 kΩ vom Gate nach GND
                                                                │ S
 GND ───────────────────────────────────────────────────────────┘
```

**Empfänger** (außen an der gegenüberliegenden Wand):

```
 ESP32 (ULP), nur während der Messung High ──┐
                                             │ C
                                           ┌─┴──┐
                                           │ FT │  Fototransistor mit Tageslichtfilter
                                           └─┬──┘  (z. B. SFH 300 FA oder SFH 309 FA)
                                             │ E
 ESP32 ADC ◄─────────────────────────────────┤
                                         R5 4,7 kΩ (im Versuch 2,2–10 kΩ)
                                             │
 GND ────────────────────────────────────────┘
```

**Messung alle 100 ms** (Schätzwert ca. 0,2 mA im Mittel):

1. Empfänger einschalten, ca. 100 µs warten, ADC messen: Wert **ohne LED**.
2. IR-LED für ca. 100 µs ein, kurz vor dem Ende messen: Wert **mit LED**. LED und Empfänger aus.
3. Differenz = mit − ohne. Solange der Strahl frei ist, wird daraus langsam der Normalwert gemittelt.
4. **Unterbrochen** heißt: Die Differenz liegt unter ca. 50 % des Normalwerts. Ist das **dreimal hintereinander** so (0,3 s), weckt der ULP den Hauptprozessor.
5. **Geblendet** heißt: Schon der Wert ohne LED liegt nahe am Anschlag (z. B. Sonne direkt auf dem Empfänger). Dann sagt die Differenz nichts. **Geblendet löst nie aus**, die Falle wartet. Das ist für die Katze die sichere Seite.
6. Ist der Normalwert zu klein (Schmutz, verstellt), bleibt die Falle unscharf und meldet „Lichtschranke prüfen“.

Den Lastwiderstand R5 so wählen, dass der Wert ohne LED auch in voller Sonne unter ca. 2/3 des Messbereichs bleibt. Dazu den Empfänger in ein ca. 3 cm langes schwarzes Röhrchen setzen. Das hilft auch gegen den IR-Strahler der Kamera.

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

- **Puls ca. 0,2 s**, dann aus. Der 6-V-Magnet zieht über die ganze Entladung (6,0–8,4 V) sicher an.
- Der **100-kΩ-Pulldown** hält den Magneten aus, solange der ESP32 startet, schläft oder neu startet. Zusätzlich den Pin im Tiefschlaf auf Low halten (RTC-Pin).
- Nach dem Puls den Türkontakt prüfen. Ist die Tür nicht zu, einmal wiederholen, dann melden.
- **Nur der ESP32 kann den Hubmagneten schalten.** Der Pi hat keine Leitung dorthin.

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

- **TX-Pegel vorher messen** ([07](07-testbox.md), Inbetriebnahme Schritt 4): 5 V → Teiler wie gezeichnet. 3,3 V → nur 1 kΩ in Reihe, ohne 1,8 kΩ.
- Das Modul sitzt in einem kleinen Kunststoffgehäuse direkt am Spulenende, die Zuleitung zur Spule ist kurz und verdrillt ([05](05-antenne.md)). Zur Elektronikbox führt ein 4-adriges Kabel (VCC, GND, TX, ggf. RX).
- Während das Modul liest, sind Lichtschranke und 5-V-Schiene aus.

## Kamera- und Funkeinheit

### Pi und HAT

- **HAT auf den Pi Zero 2 W stecken**, wie vorgesehen. Die 5 V vom Wandler kommen auf Pin 2/4 und GND auf Pin 6 der Stiftleiste (dicke, kurze Leitungen, 0,5 mm²). Pi und HAT hängen an derselben Leitung. **1000 µF / 10 V (low ESR)** direkt am HAT abfangen die Sendespitzen des Modems (bis ca. 2 A).
- **Modem über USB anschließen**, nicht über die UART: Micro-USB-OTG-Kabel von der Datenbuchse des Pi („USB“) zur Buchse „USB“ des HATs. Das Modem erscheint dann als Netzwerkadapter (RNDIS- oder QMI-Modus, Anleitungen im Waveshare-Wiki). Die UART des Pi bleibt frei für den ESP32.
- **Jumper am HAT** (vorher im Waveshare-Wiki prüfen):
  - **PWR auf 3V3** (Werkseinstellung): Das Modem startet von selbst, sobald die 5 V anliegen.
  - **Flugmodus offen** lassen.
  - **UART-Auswahl** so setzen, dass GPIO 14/15 des Pi frei bleiben. Laut einer Händlerbeschreibung ist das Stellung C (Modem ↔ USB-UART des HATs), notfalls die Jumper ziehen.
- An die Pins des Pi kommt man mit aufgestecktem HAT über eine **Stapelleiste** (lange Stifte) oder Drähte, die unten am Pi angelötet werden.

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
- **Sauber herunterfahren:** Der Pi meldet das Modem ab (`AT+CPOF`) und fährt herunter. Danach setzt der Kernel GPIO 26 auf High (`gpio-poweroff`). Der ESP32 wartet 2 s und schaltet Q4 aus. **Spätestens nach 5 min** schaltet er hart ab, auch wenn der Pi hängt (auf Befehl länger, z. B. für ein Live-Bild).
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

- **Welche Kamera?** `rpicam-hello --list-cameras` zeigt den Sensor: ov5647 = Kamera v1, imx219 = v2, imx708 = Camera Module 3. Beim Camera Module 3 stehen NoIR und Weitwinkel im Namen (z. B. `imx708_wide_noir`).
- **Nachts sieht nur eine NoIR-Kamera etwas**, und nur mit IR-Licht. Normale Kameras haben einen IR-Sperrfilter. Für die Falle passt am besten das **Camera Module 3 NoIR Wide** (Weitwinkel, Autofokus). Mit der vorhandenen Kamera kann man tagsüber testen. Bei Tag sehen NoIR-Bilder rötlich aus, das stört hier nicht.
- **Kein Weißlicht-Blitz**, das stresst die Katze. 850 nm glimmt schwach rot, 940 nm ist unsichtbar, gibt aber dunklere Bilder.
- Am Pi Zero braucht die Kamera das **schmale Zero-Kabel** (22 auf 15 Pole).

```
 5 V ── R6 18 Ω / 0,5 W ── IR-LED 850 nm ── IR-LED 850 nm ──┐
 5 V ── R7 18 Ω / 0,5 W ── IR-LED 850 nm ── IR-LED 850 nm ──┤
                                                            │ D
                                                          ┌─┴──┐
 Pi Pin 33 (GPIO 13) ── 100 Ω ────────────────────────────┤ Q5 │  AO3400A
                                                       G  └─┬──┘  100 kΩ vom Gate nach GND
                                                            │ S
 GND ───────────────────────────────────────────────────────┘
```

Je Strang ca. 100 mA. LEDs mit breitem Abstrahlwinkel (±20° oder mehr) nehmen. Der Strahler leuchtet nur während der Aufnahme.

### Software (später)

- **Pi:** Raspberry Pi OS Lite und ein Dienst: Ereignis vom ESP32 lesen, Fotos aufnehmen (`rpicam-still`), Nachricht mit Fotos senden, Befehle abholen, Modem abmelden, herunterfahren.
- **Benachrichtigung, Vorschlag:** Telegram-Bot. Er schickt Push-Nachrichten aufs iPhone und versteht Befehle wie `/foto`, `/scharf`, `/intervall`. Ein eigener Server ist nicht nötig. Eine eigene iOS-App geht später immer noch.
- **Datenvolumen:** ein Foto ca. 200–300 kB, bei 5–10 Sitzungen am Tag ca. 100–200 MB im Monat. Prepaid- oder IoT-SIM mit LTE (in Deutschland ist Band 20 auf dem Land wichtig, das SIM7600G-H kann es). SIM-PIN abschalten.
- **ESP32:** ESP-IDF mit ULP-Programm für Lichtschranke, Taster und Türkontakt.

## Bedienung und Akkuspannung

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

 ESP32 ── 1 kΩ ── Status-LED ── GND                im Betrieb aus, blinkt nur nach dem Taster

 VBAT ── 1 MΩ ──┬─────┬──► ESP32 ADC              8,4 V → 2,1 V, 6,3 µA
                │     │
             330 kΩ  100 nF
                │     │
 GND ───────────┴─────┘
```

## Pinbelegung

| Funktion | ESP32-S3 (Empfehlung) | ESP32 | Hinweis |
|---|---|---|---|
| IR-LED Lichtschranke (Q3) | GPIO 4 | GPIO 25 | RTC-Pin, vom ULP getaktet |
| Empfänger versorgen | GPIO 5 | GPIO 26 | RTC-Pin, nur während der Messung High |
| Empfänger messen | GPIO 6 (ADC1) | GPIO 34 (ADC1) | |
| Akkuspannung | GPIO 7 (ADC1) | GPIO 35 (ADC1) | |
| Hubmagnet (Q2) | GPIO 8 | GPIO 27 | RTC-Pin, im Tiefschlaf Low halten |
| Lesemodul ein (Q1a) | GPIO 9 | GPIO 13 | |
| Kamera/Funk ein (Q4a) | GPIO 10 | GPIO 23 | |
| „Pi ist aus“ | GPIO 11 | GPIO 36 | Eingang, 100 kΩ nach GND |
| Türkontakt | GPIO 12 | GPIO 4 | RTC-Pin, vom ULP abgefragt |
| Taster „Scharf“ | GPIO 13 | GPIO 2 | RTC-Pin, vom ULP abgefragt |
| Status-LED | GPIO 14 | GPIO 14 | |
| Lesemodul TX → ESP32 | GPIO 18 | GPIO 16 | UART |
| ESP32 → Lesemodul RX, falls nötig | GPIO 17 | GPIO 17 | UART |
| ESP32 TX → Pi | GPIO 38 | GPIO 18 | UART, 1 kΩ in Reihe |
| Pi → ESP32 RX | GPIO 39 | GPIO 19 | UART, 1 kΩ in Reihe |
| Programmieren | USB (GPIO 19/20) | UART0 (GPIO 1/3), EN, GPIO 0 | |
| frei für einen 32-kHz-Quarz (genauere Uhr) | GPIO 15/16 | GPIO 32/33 | optional |

- **ESP32-S3 empfohlen:** Der ULP lässt sich in C programmieren, und zum Flashen genügt USB ohne zusätzlichen USB-Wandler, der Ruhestrom kosten würde. Der klassische ESP32 geht auch, sein ULP wird in Assembler programmiert. Der ESP32-C3 hat keinen ULP.
- **Kein Entwicklerboard in der Falle** (Ruhestrom 5–15 mA, siehe [04](04-hardware-konzept.md)). Zum Ausprobieren auf dem Steckbrett ist es in Ordnung. In der Falle das Modul (z. B. ESP32-S3-WROOM-1) auf einer Adapterplatine oder ein Board, dessen 3,3-V-Pin direkt vom MCP1703A versorgt wird.
- Der **Funk des ESP32 bleibt aus**, die Verbindung läuft über den Pi. Soll der ESP32 doch WLAN oder BLE nutzen, braucht er einen LDO mit mehr als 250 mA.
- Beim klassischen ESP32 ist GPIO 2 ein Startpin. Mit Pulldown und Taster nach 3V3 stört er nicht. GPIO 12 und 15 bleiben frei, GPIO 14 flackert beim Start kurz (nur die LED). Bei WROVER-Modulen (mit PSRAM) sind GPIO 16/17 belegt, dann andere Pins für die UART nehmen.

**Pi Zero 2 W:**

| Pin | GPIO | Funktion |
|---|---|---|
| 2, 4 | – | 5 V vom Wandler (auch für den HAT) |
| 6 | – | GND, gemeinsam mit dem ESP32 |
| 8 | 14 (TXD) | UART zum ESP32 |
| 10 | 15 (RXD) | UART vom ESP32 |
| 33 | 13 | IR-Strahler (Q5) |
| 37 | 26 | „Pi ist aus“ |
| CSI | – | Kamera, Zero-Kabel |
| USB (Daten) | – | Modem im HAT |

Vom HAT belegt sind je nach Jumper GPIO 4 (Flugmodus), GPIO 6 (PWR) sowie GPIO 14/15 (UART). Mit den Jumpern wie oben bleiben sie frei, GPIO 4 und 6 trotzdem nicht anderweitig verwenden.

## Ablauf

1. **Aufstellen:** Hauptschalter ein, Futter hinein, Tür öffnen. Taster „Scharf“ drücken, die LED blinkt 60 s, dann ist die Falle scharf. Ist die Tür zu oder die Lichtschranke gestört, blinkt die LED schnell und die Falle bleibt unscharf.
2. **Warten:** Der ESP32 schläft, der ULP misst alle 100 ms die Lichtschranke und fragt Taster und Türkontakt ab. Zu festen Zeiten (z. B. 8, 14 und 20 Uhr) gibt es eine Statussitzung: Foto, Akkuspannung, „scharf“, Befehle abholen.
3. **Auslösen:** Der Strahl ist 0,3 s unterbrochen, der ULP weckt den ESP32. Der gibt einen Puls auf den Hubmagneten und prüft den Türkontakt.
4. **Lesen:** Lichtschranke aus, Lesemodul ein, bis zu 5 min lesen. Nach drei gleichen Nummern ist Schluss, dann Lesemodul aus.
5. **Melden:** Kamera und Funk ein. Der Pi bekommt per UART Uhrzeit, Chipnummer (oder „kein Chip gelesen“), Akkuspannung und Türstatus. Er macht 2–3 Fotos, nachts mit IR, schickt sie mit der Nummer, holt Befehle ab und fährt herunter.
6. **Solange die Tür zu ist:** alle 30 min (einstellbar) erst kurz lesen, dann ein Kontrollbild.
7. **Akku:** Unter ca. 7,0 V steht in jeder Meldung eine Warnung. Unter ca. 6,8 V kommt die letzte Meldung „Akku leer, Falle unscharf“, danach löst die Falle nicht mehr aus. Eine Falle, die keinen Fang mehr melden kann, soll auch keinen machen.
8. **Uhrzeit:** Der Pi holt die Zeit aus dem Netz und gibt sie bei jeder Sitzung an den ESP32.

**Bleibt eine Statusmeldung aus, hinfahren.** Die Fernüberwachung ersetzt nicht die regelmäßige Kontrolle vor Ort.

**Abruf:** Ein Befehl wie `/foto` wird bei der nächsten Sitzung abgeholt. Die Wartezeit ist also das Abfrageintervall. Wer zu bestimmten Zeiten öfter schauen will, verkürzt das Intervall per Befehl, z. B. abends alle 15 min (je ca. 10 mAh). Ein Blick „jederzeit sofort“ hieße, dass das Modem dauernd im Netz bleibt und den ESP32 per SMS weckt. Das kostet grob 5–10 mA dauernd, braucht getrennte Versorgung von Modem und Pi und die RI-Leitung des Modems und ist nur mit Solarmodul sinnvoll. Es ist nicht Teil dieses Plans. Live-Video geht über ein VPN (z. B. Tailscale), weil Mobilfunkanschlüsse von außen meist nicht erreichbar sind, und kostet ca. 100 mAh pro 10 min.

## Strombilanz

Schätzwerte, Methode wie in [04](04-hardware-konzept.md). Angenommen für eine Sitzung: Pi mit Kamera ca. 0,25 A und HAT ca. 0,2 A bei 5 V, 90 s lang, Wandler mit 85 % Wirkungsgrad.

| Verbraucher | Ladung |
|---|---|
| Sitzung Kamera und Funk, gutes Netz (ca. 1,5 min) | ca. 10 mAh |
| Sitzung bei schlechtem Netz (ca. 3 min) | ca. 20 mAh |
| Auslösung: 5 min lesen (WL-134) und ESP32 aktiv | ca. 14 mAh |
| Live-Bild 10 min | ca. 100 mAh |
| Modem dauernd im Netz (Abruf jederzeit, grob 5–10 mA) | 120–240 mAh pro Tag |
| Pi dauernd an statt ESP32 (ca. 0,12 A bei 5 V) | ca. 2,3 Ah pro Tag |

Laufzeit mit 80 % der Nennkapazität, Ruhestrom 40 µA, gepulste Lichtschranke 0,2 mA und Selbstentladung:

| Szenario | pro Tag | 2S1P (2,8 Ah) | 2S2P (5,6 Ah) |
|---|---|---|---|
| Warten, 1 Statusbild am Tag | ca. 16 mAh | ca. 145 Tage | ca. 245 Tage |
| **Warten, 3 Statusbilder am Tag** | ca. 36 mAh | **ca. 70 Tage** | ca. 130 Tage |
| dasselbe bei schlechtem Netz | ca. 66 mAh | ca. 40 Tage | ca. 77 Tage |
| 1 Auslösung am Tag (Meldung und 4 Kontrollbilder), 3 Statusbilder | ca. 100 mAh | ca. 27 Tage | ca. 52 Tage |
| dasselbe bei schlechtem Netz | ca. 180 mAh | ca. 15 Tage | ca. 30 Tage |
| 2 Auslösungen am Tag (Annahme aus [04]), 3 Statusbilder | ca. 164 mAh | ca. 17 Tage | ca. 33 Tage |
| Abruf jederzeit (Modem im Netz, ca. 7 mA), 3 Statusbilder | ca. 204 mAh | ca. 14 Tage | ca. 27 Tage |
| Pi dauernd an statt ESP32 | ca. 2,3 Ah | ca. 1 Tag | ca. 2 Tage |

Eine Falle steht normalerweise einige Tage bis wenige Wochen. Dafür reicht **2S1P** auch bei schlechtem Netz. **2S2P** lohnt sich, wenn die Falle länger ohne Laden stehen soll, wenn viele Kontroll- oder Live-Bilder gewünscht sind, oder als Reserve für den Winter. Die Sitzungswerte sind Schätzungen. Messen, siehe [06](06-testplan.md).

## Aufbau

- **Elektronikbox** (IP65, hell, im Schatten): ESP32-Platine, Akku, Wandler, Pi mit HAT. Mindestens **20 cm von der Spule**, laut [05](05-antenne.md) vor dem vorderen Spulenende bei Tür und Hubmagnet. Kabel durch Verschraubungen, ein Druckausgleichselement gegen Kondenswasser.
- **Lichtschranke** hinten kurz vor dem Napf, Sender und Empfänger außen an den Seitenwänden, zwischen zwei Windungen. Je ein verdrilltes Kabelpaar zur Box, beide an derselben Kante entlang.
- **Keine Leiterschleife um den Fallenkörper.** Ein Kabel, das einmal um die Falle läuft, wirkt wie eine Windung der Spule. Das gilt etwa für eine Hinleitung über die linke und eine Rückleitung über die rechte Seite, oder eine Masseleitung zwischen Sender und Empfänger. Darin wird die 134-kHz-Spannung des Lesers induziert, und als geschlossene Schleife entzieht sie dem Leser Energie. Sender und Empfänger nur über die Box verbinden. Dasselbe gilt für Metallbänder und Winkel rund um die Falle.
- **Kamera** vorn oben, Blick schräg nach hinten in die Falle. Sie sieht dann die ganze Falle und die Tür. Alternativ hinten an der Rückwand, dann sieht sie die Katze am Napf von vorn, braucht aber ein längeres Kamerakabel. Das Objektiv dicht an die Scheibe setzen (Gummiring), die IR-LEDs daneben mit einer Trennwand, sonst spiegeln sie sich in der Scheibe. **Nur ins Falleninnere filmen** (Datenschutz, keine Passanten).
- **LTE-Antenne** außen an der Box, senkrecht, außer Reichweite der Katze. Die GNSS-Antenne des HATs wird nicht gebraucht.
- **Masse sternförmig** am Akku-Minus hinter der Schutzplatine: Hubmagnet, Wandler und ESP32 mit Leser bekommen je eine eigene Leitung. Das Kabel zum Hubmagneten verdrillen.

## Stückliste

| Teil | Beispiel | Hinweis |
|---|---|---|
| Mikrocontroller | ESP32-S3-WROOM-1 auf Adapterplatine | |
| LDO 3,3 V | MCP1703A-3302 | 2 µA Eigenverbrauch, bis 16 V |
| LDO 5 V, nur für 5-V-Lesemodule | MCP1703A-5002 | |
| Step-down 5 V | Pololu D36V28F5 (5 V, 3,2 A) | EN offen lassen |
| P-MOSFET Q4 | AO4407A (SO-8) | oder ähnlich, niedriger R_DS(on) bei −4,5 V |
| P-MOSFET Q1 | AO3401A (SOT-23) | |
| N-MOSFET Q1a, Q4a | 2N7000 oder 2N7002 | |
| N-MOSFET Q2 | IRLB8721 (TO-220) | Hubmagnet |
| N-MOSFET Q3, Q5 | AO3400A (oder IRLB8721) | IR-LEDs |
| Freilaufdiode D1 | SB540 oder 1N5822 | |
| IR-LED Lichtschranke | TSAL6200 (940 nm) | |
| Fototransistor | SFH 300 FA (5 mm) oder SFH 309 FA (3 mm) | mit Tageslichtfilter |
| IR-LEDs Kamera | 4 × 850 nm, ±20° oder breiter | |
| Reedkontakt mit Magnet, Taster, LED | | |
| Kondensatoren | 1000 µF / 16 V, 1000 µF / 10 V low ESR, 470 µF / 16 V, 220 µF / 6,3 V, 100 µF / 16 V, 1 µF, 100 nF | |
| Widerstände | 68 Ω, 2 × 18 Ω / 0,5 W, 100 Ω, 1 kΩ, 1,8 kΩ, 4,7 kΩ, 100 kΩ, 330 kΩ, 1 MΩ | |
| Sicherung 5 A mit Halter, Hauptschalter | | |
| Akku 2 × 18650, BMS 2S | siehe [04](04-hardware-konzept.md) | |
| Pi Zero 2 W | **vorhanden** | |
| SIM7600G-H-4G-HAT mit LTE-Antenne | **vorhanden** | |
| Raspberry-Pi-Kamera | **vorhanden**, Modell prüfen | für nachts: Camera Module 3 NoIR Wide |
| Pi-Zero-Kamerakabel 22 auf 15 Pole | | |
| Micro-USB-OTG-Kabel, kurz | | Pi ↔ HAT |
| Stapelleiste 2 × 20, lange Stifte | | Zugang zu den Pi-Pins |
| microSD 16–32 GB, High Endurance | | |
| SIM-Karte mit Datentarif | | ca. 100–200 MB im Monat |
| Gehäuse IP65, Kabelverschraubungen, Druckausgleichselement | | |

## Offen und zu prüfen

1. **Kamera:** welches Modell, NoIR oder nicht? Ohne NoIR gibt es nachts keine Bilder.
2. **HAT:** Version und Jumper (PWR, UART) im Waveshare-Wiki prüfen.
3. **Abruf:** Bilder bei Ereignissen und zu festen Zeiten (dieser Plan) oder jederzeit sofort (Modem in Bereitschaft, Solarmodul)?
4. **Benachrichtigungsweg:** Vorschlag Telegram-Bot.
5. **ESP32-Board:** Welches ist vorhanden? Für die Falle das Modul oder ein Board mit niedrigem Ruhestrom.
6. **Messen** ([06](06-testplan.md)): Ruhestrom der Schaltung, Strom einer Sitzung, Lichtschranke in der Sonne, Störtest M8 in der Testbox ([07](07-testbox.md)).

## Später möglich

- **Lesen vor dem Auslösen** (offene Entscheidung des Vereins, [04](04-hardware-konzept.md)) braucht keine andere Schaltung, nur andere Firmware: Lichtschranke unterbrochen, erst lesen, dann prüfen, ob die Schranke noch belegt ist, dann auslösen oder nicht.
- **Fernauslösung** wie Modus 1 der Vereinsfalle: ein Befehl an den ESP32, der nur auslöst, wenn die Lichtschranke gerade belegt ist. So fällt die Tür nie auf eine Katze, die erst halb drin ist.
- **Solarmodul** (ca. 10 W) mit 2S-Laderegler und Ladesperre unter 0 °C, für den Abruf jederzeit.
- **Zweites Lesemodul** (Seitenpaar, [05](05-antenne.md)): ein weiterer Highside-Schalter und ein UART-Eingang, abwechselnd betrieben.
- **Eigene iOS-App** statt Telegram.
