# 11 – Teststation am Napf (Planung 20.11.2026)

Ein Fressplatz für die eigenen Katzen: Eine gedruckte Abdeckung steckt mit ihren Wänden in einer gelaserten Rechtecknut der Spanplatte. Innen hält sie die Antenne um 45° geneigt zwischen zwei Schrägen, die untere Antennenkante sitzt 20 mm tief in einer Grube (gefräste Nut, gelaserte Stufen). Oben ist die Abdeckung glatt und hat einen Rand für eine Silikonmatte, darauf steht der Napf. An der Seite hängt eine Kunststoffbox mit Lesemodul, ESP32 und Akkus. Der ESP32 speichert jede Lesung und gibt sie per Bluetooth (BLE) an eine iPhone-App. So lässt sich an echten Katzen messen, **ob und wie zuverlässig eine geneigte Antenne unter dem Napf beim Fressen liest**. Das ist die Messung, die dem Feldmodell fehlt (die Nackenhöhe ist geschätzt), und sie hilft bei der Antennenwahl für die Kastenfalle ([07](07-kastenfalle.md), [08](08-erkennung-und-chippruefung.md)).

**Stand 20.11.2026:** Aufbau nach der Fusion-Skizze des Entwicklers vom 20.11.2026. Er ersetzt die Keile vor der Platte und die Haube mit Einsatz vom selben Tag. Geschrieben, noch nichts gebaut: Laser-Skript (`cad/Teststation/laser.py`), Druckteile (`cad/Teststation/Teststation.py`, läuft in Fusion), Materialtest gemessen, Firmware (`firmware/teststation`, baut, 29 Tests bestanden, seit 23.11.2026 mit VL53L0X) und App (`ios/`, Logik unter Linux getestet, noch nicht in Xcode gebaut). Offene Punkte [am Ende](#noch-offen).

## Festgelegt (Angaben und Entscheidungen vom 20.11.2026)

| Punkt | Festlegung |
|---|---|
| Aufbau | **Abdeckung steckt in einer gelaserten Rechtecknut**, oben glatt mit **Rand für eine Silikonmatte**, darauf der Napf. Innen zwei **parallele 45°-Schrägen**, dazwischen die Spule. Ihre untere Kante sitzt in einer **Grube, 20 mm tief**: **gefräste Nut** (Oberfräse, 6 mm) für die untere Wicklung, **gelaserte Treppen** unter den Seiten („schräg auf fast schräg“). **Spule tiefer, 45° bleibt, der Napf sinkt mit** (Vorgabe 20.11.2026). Fräsen statt Lasern: Vorschlag des Entwicklers 20.11.2026, Fräser 3/4/5/6 mm vorhanden, Oberfräse mit Tiefenanschlag. **Kunststoffbox an der Seite**, mit Spax an der Platte |
| Kipprichtung | **beide**: Grube 1 für „hohe Kante vorn“ (zur Katze), Grube 2 für „hohe Kante hinten“, je eine Abdeckung |
| Reichweite | ca. **15 cm** Freifeld mit dem ZC-134 und der 97er-Antenne (Chipgröße und Batterie noch nicht notiert) |
| Antenne | **hohle Drahtspule**, außen 100 mm, innen 97 mm, **1,8 mm dick** |
| Laser | läuft, Air Assist und Absaugung vorhanden, G-Code aus einem Skript im Repo |
| Platte | Spanplatte **155 × 135 × 25 mm** (155 mm in Laufrichtung der Katze) |
| Napf | Ø 13 cm, 3 cm hoch, **Aluminium** (siehe [Metallnapf](#metallnapf)) |
| Matte | wird nach dem Rand zugeschnitten (155 × 135 mm) |
| Box | **9-V-Li-Ion-Akku** (Modul) und **NP-F750 mit 5-V-USB-Ausgang** (ESP32), dazu Lesemodul und ESP32 |
| Steuerung | **ESP32 vom Prüfstand** (ideaspark mit OLED). Der Arduino Uno R3 hat kein Bluetooth |
| Betrieb | Dauerbetrieb, Anwesenheitssensor VL53L0X optional (Firmware seit 23.11.2026, Halter in der Napfstation [12](12-napfstation.md)) |
| Katzen | mehr als 8, Chip bei allen links im Nacken |
| App | iOS 17, Projekt per XcodeGen im Repo |

## Aufbau

```
 Schnitt längs durch eine Seite der Spule, waagerecht 2 mm je Zeichen
 Abdeckung_vorn: Spule █ zwischen den Schrägen ╲, steigt zur Katze (links) an,
 in der Platte ▒ steht die untere Spule auf der Treppe

       ╭─────────────── Napf Ø 130 auf der Silikonmatte ────────────────╮
 ┌═════════════════════════════════════════════════════════════════════════════┐
    │ ╲█ ╲                                                                  │
    │    ╲ █ ╲                                                              │
    │        ╲█ ╲                                                           │
    │           ╲ █ ╲                                                       │
    │               ╲█ ╲                                                    │
    │                  ╲ █ ╲                                                │
    │                      ╲█ ╲                                             │
    │                         ╲ █ ╲                                         │
════╨═══════════════════════════════════════════════════════════════════════╨═════
 ▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒ █        ▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒
 ▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒ █     ▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒
 ▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒ █  ▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒
 ▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒
 ╨ = Wände der Abdeckung in der Rechtecknut. Über der Platte 7 mm je Zeile, in der Platte 6 mm.
```

Abdeckung_hinten ist spiegelbildlich: untere Spulenkante in Grube 2 vorn, obere Kante über Grube 1. In beiden Fällen liegt die Spule unter der vorderen Napfhälfte.

Plattenkoordinaten: u = Abstand von der Vorderkante (Seite der Katze), v = Abstand von der linken Kante (aus Sicht der Katze).

| Teil | Lage, Maße | Bemerkung |
|---|---|---|
| Rechtecknut | Außenkante 4 mm von den Plattenkanten, 2,4 mm breit, 1,6 mm tief (2 Durchgänge) | darin stecken die 2 mm dicken Wände der Abdeckung |
| Grube 1 | oben u = 60,2–82,2 mm, v = 16,5–118,5 mm, 20 mm tief | untere Spulenkante von Abdeckung_vorn. **Fräsnut** über die ganze Länge, u = 75,8–81,8 mm (6 mm, Außenkante u = 81,8 mm), 20 mm tief, Eintauchpunkte v = 16,5 und 118,5 mm (runde Enden reichen 3 mm darüber). Darin sitzt die untere Wicklung und die gerundeten Ecken der Spule (Eckradius 5 mm, gemessen). Unter den beiden **Seiten** der Spule je eine gelaserte **Treppe** bis 15,5 mm tief (31 Stufen zu 0,5 mm), Gegenwand senkrecht. Ziffer 1 daneben |
| Grube 2 | oben u = 10,0–32,0 mm, Fräsnut u = 10,4–16,4 mm (Außenkante u = 10,4 mm), sonst gleich | untere Spulenkante von Abdeckung_hinten, spiegelbildlich. Ziffer 2 |
| Spule | 45°, unterste Kante 20 mm in der Platte, oberste 51,6 mm über der Platte, Mitte ca. 46 mm hinter der Vorderkante und 16 mm hoch | zwischen den Schrägen (0,15 mm Spiel je Seite), untere Kante auf dem Grund der Fräsnut, obere 0,5 mm unter der Decke. Der Schrägschlitz hält Lage und Winkel, die Breite der Nut stört nicht |
| Abdeckung | 155 × 135 × 62 mm, je Kipprichtung eine | Decke bündig mit der Platte, 4 mm dick, Rand 4 mm. Wände 2 mm in der Nut, innen 52,1 mm hoch. Zwei Schrägen 2,4 mm, seitlich mit Wangen geschlossen. Die rechte Wange hat ein Fenster für die Zuleitung, die rechte Wand einen Durchlass (u = 20–70 mm) |
| Napf | auf der Matte, Napfboden ca. 58 mm über der Platte, **ca. 8 cm über dem Boden** | Matte 2 mm angenommen, auf 150 × 130 mm zuschneiden |
| Elektronikbox | rechts direkt an der Plattenkante auf dem Boden, 155 × 69 × 47 mm, innen 150 × 64 × 45 mm | 3 Spax 4 × 30 von innen in die Mitte der Plattenkante (Ø 2,5 vorbohren). Durchlass für die Zuleitung gegenüber dem der Abdeckung. Deckel mit Kragen |

**Zusammenbau:** Abdeckung kopfüber hinlegen, Spule von unten in den Schlitz zwischen den Schrägen schieben, bis sie an der Decke anstößt. Die Zuleitung durch das Fenster der rechten Wange und den Durchlass der Wand führen. Abdeckung umdrehen und aufsetzen: Die Wände gehen in die Rechtecknut, die untere Spulenkante in die Grube. Die Spule geht dabei senkrecht nach unten, dafür ist die Grube von oben offen.

**Sicherheit für die Katzen:** Spule und Zuleitung liegen unter der Abdeckung. Zwischen Abdeckung und Box bleibt nur ein Spalt von ca. 4 mm, durch den die Zuleitung zur Box läuft. Rand und Außenecken der Abdeckung sind gerundet, die drei Spax sitzen in der Box. Das 134-kHz-Feld ist so schwach wie bei einem Lesegerät beim Tierarzt.

## Was das Modell sagt

`python3 sim/teststation.py --reichweite 15`, Teil 2. Die Maße kommen direkt aus `laser.py` und `Teststation.py`. Grobes Modell: Median der Feldreserve / Anteil der Nackenpositionen mit Reserve ≥ 1, Chip längs, Kopf 0° oder 30° gesenkt. Ohne Metallnapf gerechnet. Weil der Napf ca. 8 cm hoch steht, ist die Nackenzone zusätzlich tiefer angenommen.

| Spule | Nacken 9–16 cm über dem Napfboden (wie am Boden) | Nacken 4–11 cm (erhöhter Napf) | erhöht, Chip links |
|---|---|---|---|
| Grube 1, hohe Kante vorn | 0,35 / 0 % | 0,86 / 41 % | 0,79 / 36 % |
| Grube 2, hohe Kante hinten | 0,37 / 0 % | 0,87 / 42 % | 0,77 / 33 % |
| zum Vergleich, so nicht gebaut: flach direkt unter der Decke | 0,71 / 22 % | 1,88 / 91 % | 1,58 / 85 % |

Folgerungen:

- **Der Abstand zum Nacken entscheidet.** Unter dem Napf liegt der Nacken 10–20 cm von der Spule entfernt. Bei 45° liegt die Hälfte der Spule tief unten, weiter weg als eine flache Spule direkt unter der Decke.
- Die beiden Kipprichtungen liegen im Modell gleichauf.
- Die tiefere Lage (20 statt 3,2 mm) ändert am Lesen nichts: Spule, Abdeckung und Napf sinken gemeinsam um knapp 17 mm. Der Napf steht dafür niedriger.
- Das Modell kennt die echte Kopfhaltung nicht. Wie hoch der Nacken am erhöhten Napf liegt, zeigt erst die Messung.
- War die 15-cm-Messung mit dem kleinen Chip (1,4 × 8 mm), reicht der große weiter und alle Werte steigen.

### Metallnapf

Aluminium leitet bei 134 kHz sehr gut. Im Napfboden entstehen Wirbelströme, die das Feld darüber schwächen und die Antenne verstimmen. Hier liegt der Napfboden nur ca. 6 mm über der oberen Spulenkante und über dem größten Teil der Spule. Das Modell bildet das nicht ab. **Für die Messung einen Napf aus Kunststoff oder Keramik in gleicher Größe nehmen** (in der Kastenfalle ist ohnehin einer aus Kunststoff oder Keramik geplant). Den Alunapf einmal im Stabtest gegenprüfen, das zeigt den Effekt. Die App hat dafür eigene Aufbauten.

## Lasern mit CNCjs

CNCjs schickt nur G-Code an GRBL, die Kontur entsteht vorher. `python3 cad/Teststation/laser.py` erzeugt sie aus den Maßen oben im Skript. Ablauf in [`cad/Teststation/README.md`](../cad/Teststation/README.md).

| Datei | Werkstück | Zeit (Schätzung) |
|---|---|---|
| `1_materialtest.nc` | Reststück derselben Platte, ≥ 110 × 60 mm | ca. 20 min |
| `2a_passprobe_markierung.nc` | Reststück, groß genug zum Fräsen (z. B. 150 × 100 mm): Umriss der Fräsnut für das Endstück von Grube 1 | unter 1 min |
| *fräsen* | Nut 6 mm, 20 mm tief, an den Kreuzen eintauchen | – |
| `2b_passprobe_stufen.nc` | Reststück wieder am Anschlag: Stufen des Endstücks, 3 Pausen | ca. 8 min plus Pausen |
| `3_platte_markierung.nc` | Platte: Mittelstriche, Ziffern 1 und 2, Umriss beider Fräsnuten mit Kreuzen für die Vorbohrungen | unter 1 min |
| `4_platte_nut.nc` | Platte: Rechtecknut für die Wände der Abdeckung, 2 Durchgänge | ca. 36 min |
| *fräsen* | beide Fräsnuten, 6 mm, 20 mm tief | – |
| `5_platte_stufen1.nc` | Platte wieder am Anschlag: Stufen von Grube 1, 3 Pausen | ca. 16 min plus Pausen |
| `6_platte_stufen2.nc` | Stufen von Grube 2, 3 Pausen | ca. 16 min plus Pausen |

**Die Grube:** Die Spule geht senkrecht von oben hinein, die Grube ist von oben offen. Sie besteht aus zwei Teilen:

- **Fräsnut** (Vorschlag des Entwicklers 20.11.2026): gerade Nut mit der Oberfräse, Fräser 6 mm (`FRAESER_D`), 20 mm tief mit dem Tiefenanschlag. Der Laser markiert vorher ihren Umriss und die Eintauchpunkte (Kreuze, dort vorbohren). Ihre **Außenkante** liegt an der Seite gegenüber den Stufen und muss genau sitzen (Grube 1: u = 81,8 mm, Grube 2: u = 10,4 mm ab der Vorderkante), zu den Stufen hin ist sie so breit wie der Fräser. Die Breite stört nicht: Lage und Winkel der Spule hält der Schrägschlitz der Abdeckung, unten steht sie auf dem Grund, oben ist 0,5 mm Luft. Mit 6 mm liegen auch die gerundeten Ecken der Spule ganz in der Nut. Die Wicklung ist unter 45° waagerecht 1,66 mm breit (1,5 × 1,8 mm, gerundet).
- **Treppen** unter den beiden Seiten der Spule, gelasert **nach** dem Fräsen: jede Stufe ein Durchgang, die Spule liegt auf den Stufenkanten („fast schräg“). Sie reichen 0,5 mm in die Fräsnut (`LASER_IN_NUT`), damit kein Steg stehen bleibt, und gehen nur noch bis 15,5 mm. Die tiefen Stufen liegen an der offenen Nut, der Rauch zieht dorthin ab.

**Fokus in der Tiefe:** Die erste Passprobe (gelaserter Schacht, 25 Durchgänge, Fokus je Durchgang 0,8 mm tiefer) kam nur 10 mm tief und 4,5 mm breit. Senkt man den Fokus um mehr, als der Laser abträgt, läuft er dem Grund davon: Der Fleck am Grund wird größer, der Abtrag kleiner, das schaukelt sich auf. Senkt man ihn um weniger, eilt der Grund etwas voraus, bis der Abtrag gleich der Stufe ist, das regelt sich selbst. Deshalb geht der Fokus in der Grube je Durchgang nur **0,5 mm** tiefer (`GRUBE_STUFE`). Alle 10 Durchgänge hält der G-Code an (`M0`, Kopf hoch und zur Ecke): Kohle heraussaugen, Tiefe der tiefsten Stufe neben der Nut messen. Liegt sie mehr als 1 mm unter dem Soll, abbrechen. In CNCjs mit *Resume* fortsetzen.

Nach dem Fräsen die Tiefe der Nut in `GRUBE_TIEFE_GEMESSEN` (`laser.py`) eintragen und das Fusion-Skript neu laufen lassen: Spule, Abdeckung und Napf folgen der gemessenen Tiefe. Erst dann drucken. Mit `GRUBE_FRAESEN = False` erzeugt `laser.py` wieder die rein gelaserte Grube (2-mm-Schacht, ca. 2 h je Grube). `lage()` rechnet Grube und Spulenlage aus, das Fusion-Skript und `sim/teststation.py` nutzen dieselbe Funktion.

Konventionen des Engravers (Repo `JohnsonRepo/engraver`): Nullpunkt G54 an der Innenecke des Anschlags vorn rechts, das Werkstück liegt bei X ≤ 0 und Y ≥ 0. `$32=1`, `$30=1000`, `M4`. Z0 ist der Fokus auf der Oberfläche (Autofokus, 25 mm vorher einlernen). Mit jeder Stufe bzw. jedem Durchgang geht der Fokus um die Tiefe eines Durchgangs nach unten. Die Platte liegt mit der Vorderkante (Katze) rechts am Anschlag, mit der linken Kante vorn.

**Sicherheit:** Beim Fräsen die Platte bzw. das Reststück fest einspannen, Schutzbrille und Absaugung. Spanplatte enthält Leim. Beim Lasern entstehen Rauch und Formaldehyd, Nut und Stufen können glimmen, tief an der Fräsnut sieht man Glut schlechter. Nur rohe Platte, Absaugung und Air Assist an, dabeibleiben, Schutzbrille für 450 nm.

## Elektronik und Verkabelung

Gezeichneter Schaltplan (gilt auch für die Napfstation): [`hardware/schaltplan_napfstation.svg`](../hardware/schaltplan_napfstation.svg).

**Ein Akku, ein Schalter (Stand 26.11.2026):** NP-F750 mit Akkuplatte. Ihr 8-V-Ausgang geht über eine Sicherung 0,5 A und den Hauptschalter S1, dahinter direkt ans Modul (6,0–8,4 V, ohne Wandler) und über einen Linearregler 5 V (U5) und D2 an den ESP32. S1 schaltet so die ganze Station, der USB-Ausgang des Akkus bleibt frei. Der 12-V-Ausgang nie ans Modul (höchstens 9 V), kein Step-up-Wandler. Erst messen, ob am 8-V-Ausgang die Akkuspannung direkt anliegt, und die Reichweite gegen den eigenen 9-V-Akku vergleichen ([06](06-testplan.md#napf--und-teststation-versorgung)). Bisher und für Variante B: zwei getrennte Akkus, das Modul allein am 9-V-Akku (ein Schalter für beide: S1 zweipolig). Die Zuleitung der Spule läuft durch das Fenster der rechten Wange, den Durchlass der Abdeckung und den der Box zum Modul.

**Variante A, gemeinsame Masse** (wie am Prüfstand, dort geprüft):

```
 NP-F 8 V + ──F1 0,5 A──S1 (Hauptschalter)──┬──► ZC-134 +5-9V   (oder eigener 9-V-Akku)
                                            └──► U5 IN (Regler 5 V, z. B. LM2940-5)
 U5 OUT ──►|── D2 1N5819 (Ring zum ESP32) ──► ESP32 5V (VIN)
 NP-F 8 V − ──────────────────────────────► ZC-134 GND ───┐  (auch U5 GND)
                                                          │
 ZC-134 TXD ──◄|── D1 BAT85 ──┬──────────► GPIO 26        │
            (Kathode an TXD)  └─ R1 10 kΩ ─► 3V3          │
                                                          │
 ESP32 GND ◄──────────────────────────────────────────────┘
 ESP32 USB: nur zum Flashen und für die Konsole, USB-Ausgang des Akkus frei
 NP-F 12 V: nicht anschließen
 ZC-134 ANT1/ANT2 ── Antenne (Originalzuleitung)
 ZC-134 RXD: frei (später, siehe unten)
 GPIO 25 ── R6 1 kΩ ── GPIO 26   Selbsttest-Brücke, darf fest bleiben
 GPIO 27 ── Taster S2 ── GND     optional, Selbsttest auch per App
```

**Variante B, galvanisch getrennt**, falls die Reichweite sinkt, sobald der ESP32 angeschlossen ist:

```
 ZC-134 TXD ── R2 1 kΩ ──► PC817 Pin 1 (Anode)     PC817 Pin 4 (Kollektor) ──┬──► GPIO 26
 ZC-134 GND ─────────────► PC817 Pin 2 (Kathode)                             └─ R3 4,7 kΩ ─► 3V3
                                                   PC817 Pin 3 (Emitter) ──────► ESP32 GND
```

Keine Verbindung der Massen. Der Optokoppler kehrt das Signal um, die Firmware empfängt dann invertiert (Einstellung `MODUL_RX_INVERTIERT`). Kommen Prüfsummenfehler, R3 auf 2,2 kΩ verkleinern. Fällt TXD mit angeschlossenem R2 unter ca. 3 V, R2 auf 2,2 kΩ erhöhen.

**Prüfen, welche Variante nötig ist:** Reichweite einmal mit dem Modul allein messen (Lese-LED am Modul), dann mit eingeschaltetem ESP32 und NP-F in der Box. Sinkt sie, Variante B, und den NP-F mit seinem USB-Wandler ans hintere Ende der Box legen.

| Punkt | Hinweis |
|---|---|
| Nähe zur Spule | Die Box sitzt direkt an der Platte, die Elektronik ist nur ca. 2–10 cm von der Spule entfernt (Vorgabe). Schaltwandler (ggf. im 9-V-Akku oder in der Akkuplatte) können stören, deshalb der Vergleich oben. Deshalb hängt der ESP32 an einem Linearregler statt am USB-Ausgang des Akkus |
| 9-V-Li-Ion-Akku | Viele Akkus dieser Bauart erzeugen die 9 V mit einem eingebauten Spannungswandler. Wurden die 15 cm mit diesem Akku gemessen, passt es. Sonst einmal gegen einen Alkaline-Block vergleichen |
| Laufzeit | Modul ca. 120–150 mA (Händler bzw. Labornetzteil am 07.11.), also ca. 1,1–1,4 W. Am eigenen 9-V-Akku hält es etwa 2,5–3,5 h. Hängt alles am NP-F750 (ca. 3,5 Ah nutzbar), ziehen Modul und ESP32 zusammen geschätzt 0,2–0,27 A (der Linearregler nimmt am Eingang so viel Strom, wie der ESP32 braucht): ca. 13–17 h |
| RXD | Das Modul meldet eine Nummer nur einmal je Annäherung (07.11.). Für „wie lange war der Chip lesbar“ soll RXD dreimal pro Sekunde kurz auf Low, dann kommt die Nummer wiederholt. Erst den Ruhepegel an RXD messen, dann anschließen: Variante A über einen 2N7000 (Drain an RXD, Source an GND, Gate über 220 Ω an GPIO 33, 100 kΩ Gate–GND), Variante B über einen zweiten PC817 |
| VL53L0X (optional) | am I2C-Bus des OLED (Adresse 0x29), zählt Besuche auch ohne Lesung. Firmware seit 23.11.2026, Verkabelung in `firmware/teststation/README.md` |

## Firmware `firmware/teststation`

Neues PlatformIO-Projekt, nutzt `lib/fdxb` aus dem Tischtest mit (`lib_extra_dirs`), kein kopierter Parser.

- **Dauerbetrieb.** Jede gültige Lesung erzeugt ein Ereignis: Zeit, Nummer, Aufbau.
- **Besuche:** Lesungen derselben Nummer mit weniger als 30 s Abstand ergeben einen Besuch (Beginn, Ende, Zahl der Lesungen, Aufbau).
- **Speicher:** Besuche im Flash (LittleFS), überleben Akkuwechsel und Neustart.
- **Zeit:** Die App stellt beim Verbinden die Uhr. Ereignisse davor werden umgerechnet, solange kein Neustart dazwischen lag.
- **Aufbau:** Die App setzt die aktuelle Konfiguration (Grube bzw. Kipprichtung, Napf). Jedes Ereignis trägt deren Nummer.
- **OLED:** letzte Nummer, Besuche seit dem Start, BLE-Status, Aufbau.
- **BLE (NimBLE):** ein Dienst mit drei Merkmalen, Nachrichten als kurzes JSON (unter 180 Byte), damit sie sich auch mit nRF Connect oder LightBlue lesen lassen.

| Merkmal | Art | Inhalt |
|---|---|---|
| `status` | lesen, melden | Firmware, Laufzeit, Zeit gestellt, Aufbau, Zahl der Besuche, Lesungen gesamt, Prüfsummenfehler |
| `daten` | melden | `{"t":"lesung",…}` live, `{"t":"besuch",…}` bei jeder Änderung eines Besuchs, beim Abruf des Verlaufs am Schluss `{"t":"ende"}` |
| `befehl` | schreiben | `{"zeit":…}`, `{"aufbau":{…}}`, `{"verlauf_ab":n}`, `{"loeschen":true}`, `{"test":true}` |

## iOS-App `ios/`

SwiftUI, CoreBluetooth, SwiftData, iOS 17, Projekt per XcodeGen.

| Ansicht | Inhalt |
|---|---|
| Live | Verbindung, letzte Nummer groß, Katzenname, Land (276 = Deutschland, 9xx = Hersteller, 999 = Testchip), Punkt bei laufender Lesung |
| Verlauf | Besuche nach Tag, Filter nach Katze und Aufbau. Beim Verbinden holt die App alles Neue |
| Katzen | Nummer einer Katze zuordnen. Unbekannte Nummern fallen auf |
| Aufbau | Vorlagen: 45° in Grube 1 bzw. 2, je mit Kunststoff- und Alunapf. Die Auswahl geht an die Station |
| Auswertung | je Aufbau und Katze: Besuche, Lesungen je Besuch, Dauer |
| Export | CSV über das Teilen-Menü, für [06](06-testplan.md) |

## Messablauf

1. **Stabtest je Aufbau:** Testchip am Holzstab über dem Napf in Fressposition, 4, 8 und 12 cm über dem Napfboden, 6 und 13 cm vor der Napfmitte, längs, 0° und 30° geneigt. Einmal mit dem Alunapf, einmal mit Kunststoff. Ergebnis in [06](06-testplan.md).
2. **Katzen:** Die App lernt die Nummern beim ersten Lesen, dann Namen zuordnen. Mit dem Heimtierausweis abgleichen.
3. **Je Aufbau einige Fütterungen**, Reihenfolge: Grube 1 (Abdeckung_vorn), Grube 2 (Abdeckung_hinten). Ohne Sensor notieren, welche Katzen gefressen haben, sonst fehlen die Besuche ohne Lesung.
4. **Auswertung:** Lesequote je Aufbau. Weicht sie vom Modell ab, die Nackenzone in `sim/` anpassen.

## Umsetzung

| # | Schritt | Wer | Stand |
|---|---|---|---|
| 1 | `cad/Teststation/laser.py`: Materialtest, Passprobe, Rechtecknut, Umriss der Fräsnuten, Stufen | Claude | fertig |
| 2 | Materialtest lasern und messen (erledigt 20.11.: 600 mm/min, 100 %, 0,8 mm je Durchgang), Passprobe, Platte lasern | du | Materialtest fertig |
| 3 | `cad/Teststation/Teststation.py`: Abdeckung_vorn und Abdeckung_hinten mit Schrägschlitz, Elektronikbox mit Deckel | Claude | läuft in Fusion (Rev. 5), noch nicht gedruckt |
| 4 | `firmware/teststation` mit BLE und Verlauf, seit 23.11.2026 mit VL53L0X | Claude | baut, 29 Tests bestanden, am Board ungeprüft |
| 5 | iOS-App (`ios/`) | Claude, Bauen in Xcode: du | Logik getestet, Oberfläche ungebaut |
| 6 | Verkabeln (Variante A), Reichweite mit und ohne ESP32 vergleichen | du | |
| 7 | Stabtest, Messung mit den Katzen, Eintrag in 06 | du | |

## Noch offen

1. **Tiefe:** Fräsnut nachmessen (Wert in `GRUBE_TIEFE_GEMESSEN`), und schafft der Laser die Stufen neben der Nut bis 15,5 mm mit 0,5 mm je Durchgang? Die Passprobe zeigt es. Schneidenlänge des 6-mm-Fräsers: reicht sie für 20 mm?
2. **Zuleitung der Spule:** Wo verlässt sie die Spule, und wie lang ist sie bis zum Modul? Das Fenster der rechten Wange liegt zwischen 12 mm über der Platte und 12 mm unter der Decke, der Durchlass in Abdeckung und Box bei u = 20–70 mm auf der rechten Seite.
3. **Box:** Innenmaße 150 × 64 × 45 mm sind aus Händlermaßen geschätzt (NP-F750 ca. 70 × 38 × 38 mm). Mit den echten Teilen vergleichen, bevor die Box gedruckt wird.
4. **Matte:** Dicke (angenommen 2 mm) bestimmt nur die Napfhöhe, der Rand ist 4 mm hoch.
5. **15 cm Reichweite:** mit welchem Chip (2 × 12 oder 1,4 × 8 mm) und mit welcher Batterie gemessen?
6. **Napf:** Gibt es einen Kunststoff- oder Keramiknapf in ähnlicher Größe?
