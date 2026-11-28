# 12 – Napfstation, gedruckt (Planung 23.11.2026)

Ein zweiter Teststand am Napf, diesmal **komplett gedruckt** (keine Spanplatte, kein Laser, keine Fräse). Er hat zwei Aufgaben:

- **Entfernungssensor VL53L0X testen:** Er sitzt hinter dem Napf und schaut über den Napf zur Katze. Damit lässt sich prüfen, ob er einen Besuch am Napf zuverlässig erkennt, auch ohne Chiplesung.
- **Flache Antenne als Ausgangspunkt:** Die 97er-Antenne des ZC-134 liegt flach unter dem Napf. Seit Rev. 15 gibt es dazu einen [geneigten Sockel](#geneigter-sockel-rev-15) für dieselbe Antenne, seit Rev. 16 einen [Sockel für die runde Antenne Ø 130](#runde-antenne-ø-130-rev-16) des zweiten Lesemoduls, seit Rev. 20 dieselbe runde Antenne [schräg um den Napf](#ring-um-den-napf-rev-20). Alle nutzen dieselbe Box.

**Stand 26.11.2026:** Fusion-Skript `cad/Napfstation/Napfstation.py` (Rev. 14: für den Napf des Entwicklers, unten Ø 75, oben Ø 105, 45 mm hoch; kurze Seitenwände, Antennendeckel; Schacht für die VL53L0X-Platine HW-843, Fenster oben offen; Montageöffnung mit Schieber für das Lesemodul; Passprobe mit `PASSPROBE = True`; Antennennut mit reichlich Spiel) geschrieben. Getestet sind nur die Maßprüfung ohne Fusion und ein Lauf gegen eine Nachbildung der Fusion-Schnittstelle, nicht in Fusion selbst. Gedruckt (25.11.2026): die [Passprobe](#passprobe), danach die Box nach Rev. 13. Sensorschacht, Schwalbenschwanz und Antennendeckel passten in der Probe, der echte Schieber gleitet in den Führungen (Schlitz 2,4 mm) gut. Im Sockel nach Rev. 13 ging die Antenne nicht ganz in die Nut, der Antennendeckel nicht bündig hinein: Rev. 14 gibt der Nut deutlich mehr Spiel. Sockel und Antennendeckel nach Rev. 14 gedruckt (26.11.2026), die Antenne passt. Elektronik aufgebaut (26.11.2026) nach Variante A des [Schaltplans](../hardware/schaltplan_napfstation.svg): TXD über die Diode an GPIO 26, R1 an 3V3 des ESP32, RXD frei, ohne Optokoppler. Die Firmware passt dazu ohne Änderung (`MODUL_RX_INVERTIERT = false`, `RXD_PIN = -1`). **Rev. 15 (26.11.2026):** [geneigter Sockel](#geneigter-sockel-rev-15) für dieselbe Antenne, nur der Sockel wird neu gedruckt (25°, Napf 20 mm höher, Sensor bei 100 mm). Geschrieben und ohne Fusion geprüft, noch nicht gedruckt. **Rev. 16 (26.11.2026):** [Sockel für die runde Antenne Ø 130](#runde-antenne-ø-130-rev-16) des zweiten Lesemoduls, der Entwickler testet sie als Erstes. Schalter `SOCKEL` (`'rund'`, `'flach'`, `'geneigt'`) statt `NEIGUNG`. **Rev. 17:** Ring (Ø 131 / 129), Zuleitung (110 mm) und Modul FK-134H (45 × 20 × 4 mm) gemessen, nur die Dicke des Rings fehlt. Der Händler nennt mit dieser Antenne nur 11 cm Reichweite: vor dem Druck messen. **Rev. 18 (27.11.2026):** Im gedruckten Sockel_rund lag die Antenne ca. 2–3 mm breiter als die Ringnut und wurde gestaucht, die Nut hat jetzt außen 5,5 mm Spiel (Ø 124–142), Sockel und Antennendeckel neu drucken. **Rev. 19 (27.11.2026, für eine spätere Box):** [Akkuplatte an der Rückwand](#akkuplatte-an-der-rückwand-rev-19), mit einer M6-Schraube von außen verschraubt, die Box dafür innen 110 statt 86 mm tief. Ohne Fusion geprüft, noch nicht gedruckt; die gedruckte Box (Rev. 13) passt weiter zu allen Sockeln. **Rev. 20 (27.11.2026):** [Ring um den Napf](#ring-um-den-napf-rev-20): Die runde Antenne liegt schräg um den Napf, an der Box hoch, der Napf steht flach (Winkel einstellbar, Start 30°). Neuer Standard `SOCKEL = 'ring'`, Sockel, Antennenträger und Deckel neu drucken, Zuleitung verlängern. **Rev. 21 (27.11.2026):** Rev. 20 lief in Fusion, Träger, Deckel und Antenne lagen wie berechnet. Nur `Sockel_ring` war 171 statt 158 mm lang, weil die Rundung vorn hinten über die Hinterkante in die Box ragte. Behoben, das Skript warnt jetzt, wenn die Länge nicht stimmt. Rev. 21 läuft in Fusion ohne Warnungen (27.11.2026). Noch nicht gedruckt. **Rev. 23 (27.11.2026):** VL53L0X erst einmal weg (`MIT_VL53L0X = False`), die runde Antenne versteckt im Keil vor dem Napf (30°), neuer Standard `SOCKEL = 'keil'`. Das FK-134H liest inzwischen ca. 11 cm. **Rev. 24:** nach Bild des Entwicklers der [Napf mitten im Ring](#keil-mit-napf-im-ring-rev-24) auf einer Ablage, Keil und Napf zusammen zwischen den Seitenwänden (199 mm lang). **Rev. 24 läuft in Fusion ohne Warnungen (27.11.2026)**, mit Keil, Napfraum, Ringnut, Deckel und den Domen der Box (Rev. 22). Noch nicht gedruckt. **Rev. 25 (27.11.2026):** Auf zwei Fotos frisst der Kater von außen, sein Chip wird nicht gelesen. Die runde Antenne steht jetzt senkrecht als [Tor vor dem Napf](#tor-vor-dem-napf-rev-25), die Katze steckt den Kopf hindurch. Neuer Standard `SOCKEL = 'tor'`, Box und Seitenwände bleiben. Ohne Fusion und gegen eine Nachbildung der Fusion-Schnittstelle geprüft, noch nicht in Fusion gelaufen, noch nicht gedruckt. **Rev. 26 (27.11.2026):** Die rechteckige 97er steckt versteckt [in der linken Seitenwand](#antenne-in-der-seitenwand-rev-26), das Lesemodul ZC-134 in einer Tasche im Füllstück (`SEITE_ANTENNE = True`, unabhängig vom Sockel). Nur die linke Wand und ihr Deckel werden neu gedruckt, die Box bekommt ein Loch. Ebenso geprüft, noch nicht in Fusion gelaufen, noch nicht gedruckt. **Rev. 27 (28.11.2026):** eine [zweite linke Wand mit der runden Antenne](#runde-antenne-in-der-seitenwand-rev-27) zum Tauschen gegen die Wand mit der 97er (`SEITE_ANTENNE` ist jetzt `'rund'`, `'97'` oder `None`). Der Keil wird nicht mehr gebraucht, Standard ist wieder `SOCKEL = 'flach'`: Der Entwickler stellt einen flachen Sockel aus einem früheren Test auf. Ebenso geprüft, noch nicht in Fusion gelaufen, noch nicht gedruckt. **Rev. 22 (27.11.2026, nächste Box):** Der Deckel wird mit vier M3-Schrauben in Einschmelzgewinden der Box festgeschraubt ([Deckel verschrauben](#deckel-verschrauben-rev-22)). Firmware mit VL53L0X (`firmware/teststation`, 23.11.2026): baut, 29 Tests bestanden, am Sensor noch ungeprüft. App (`ios/`, 24.11.2026) zeigt Abstand, Schwelle und Sensorbesuche: Logik unter Linux getestet, Oberfläche noch nicht in Xcode gebaut.

## Vorgaben (23.11.2026)

| Punkt | Vorgabe |
|---|---|
| Bauweise | ganze Station gedruckt, einfacher als die Teststation aus [11](11-teststation-napf.md) |
| Antenne | rechteckige Antenne 100 × 100 mm (97er des ZC-134, hohle Drahtspule außen 100, innen 97, 1,8 mm dick, Eckradius 5 mm) |
| Napf | **runde Napfablage** als kleine Vertiefung (zuerst Ø 80 mm). Napf des Entwicklers (Angabe 24.11.2026): **unten Ø 75, oben Ø 105, 45 mm hoch**, die Mulde ist deshalb Ø 76. Kleiner gewählt als der erste (unten Ø 100, oben Ø 160), damit die 100-mm-Antennenzuleitung reicht |
| Seitenwände | Katze frisst von vorn wie in der Kastenfalle (24.11.2026), **Gang nicht zu tief**, damit die Wände kurz bleiben |
| Neigung | erste Fassung **flach**, ohne Neigung der Antenne. **26.11.2026:** dieselbe Antenne geneigt, **nur der Sockel wird neu gedruckt** ([Geneigter Sockel](#geneigter-sockel-rev-15)) |
| Sensor | VL53L0X (Time of Flight), vorhanden |
| Runde Antenne | **26.11.2026:** zweites Lesemodul mit runder Antenne **Ø 130 mm** angekommen, soll als Erstes getestet werden, nur der Sockel wird neu gedruckt ([Runde Antenne](#runde-antenne-ø-130-rev-16)) |
| Ohne VL53L0X, Keil | **27.11.2026:** den VL53L0X erst einmal weglassen, um sich auf das Chiplesen zu konzentrieren. Die runde Antenne **versteckt im Sockel**, Winkel bleibt (30°), flache Ablage für den Napf. Nach Bild des Entwicklers: **Napf mitten im Ring, Keil und Napf zusammen zwischen den Seitenwänden** ([Keil mit Napf im Ring](#keil-mit-napf-im-ring-rev-24)) |
| Seitenwand | **27.11.2026:** die rechteckige Antenne **in einer Seitenwand verstecken**, um zu testen, ob der Chip von der Seite gelesen wird, auch wenn der Winkel schlecht ist ([Antenne in der Seitenwand](#antenne-in-der-seitenwand-rev-26)) |
| Seitenwand rund | **28.11.2026:** die runde Antenne zum Vergleich in eine Seitenwand. Gefragt war die rechte Wand, gebaut ist eine **zweite linke Wand zum Tauschen** ([Runde Antenne in der Seitenwand](#runde-antenne-in-der-seitenwand-rev-27)) |
| Sockel | **28.11.2026:** Der Keil wird nicht mehr gebraucht, wieder ein **flacher Sockel** aus einem früheren Test |
| Tor | **27.11.2026:** Der Chip des Katers wird nicht gelesen. Auf den Fotos steckt nur sein Kopf zwischen den Seitenwänden, Nacken und Schulter bleiben davor. Die Antenne als **Tor vor dem Napf** ins Skript einbauen ([Tor vor dem Napf](#tor-vor-dem-napf-rev-25)) |
| Runde Antenne geneigt | **27.11.2026:** flach reicht die Reichweite nicht. Die Antenne **an der Seite der Elektronikbox anheben, 30–45°**, weil die Katze beim Fressen den Kopf senkt und ihre Schulter dann dorthin zeigt. **Der Napf bleibt flach.** Winkel im Skript einstellbar, Start 30° ([Ring um den Napf](#ring-um-den-napf-rev-20)) |

## Aufbau

```
 Schnitt durch die Mitte, Katze links, Maße in mm. Dahinter die Seitenwand (ab x = 44, 150 mm hoch).

                                                 ┌──────────────────┐ ─┬─ 114
                 Sichtfeld ca. 25°               │ Deckel           │  │
  · · · · · · · · · · · · · · · · · · · · · · ◄─▐█ VL53L0X          │  │
                                                 ▐ (70/80/90/100)   │  │
                   ╲  Napf unten Ø 75,   ╱       ▐ Lesemodul, ESP32,│  │
                    ╲ oben Ø 105, 45 hoch╱       ▐ Akkuplatte hinten│  │
 ╭───────────────────╲──────────────────╱────╮   ▐                  │  │
 │ Sockel 8,5 mm      ╰── Mulde Ø 76 ──╯      │═══╡                  │  │
 └▄▄─────────────────────────────▄▄───────────┘   └──────────────────┘ ─┴─ 0
  ▲ Antenne in der Nut, darunter der Antennendeckel  ▲ Laschen der Box
  0       61,5 = Antennenmitte  101,5 = Napfmitte  157                  272
```

Koordinaten: x ab der Vorderkante (Seite der Katze) nach hinten, y quer, z ab dem Boden.

| Teil | Lage, Maße | Bemerkung |
|---|---|---|
| Sockel_flach | 157 × 130 × 8,5 mm | Oberkanten und Ecken gerundet. Unten liegt die Antenne in einer Nut (Form der Spule, seit Rev. 14 mit 1,5 mm Spiel je Seite, also 4,5 mm breit, und 2,8 mm tief, 1 mm Luft über der Spule), darunter eine 1,5 mm flache Vertiefung für den Antennendeckel. Das Spiel ist gewollt: Die Antenne liegt lose auf dem Deckel, in der Falle füllt später Silikon die Lücke. Oben bleibt die Fläche glatt. Über der Nut 4,2 mm Material, unter der Mulde 1,2 mm |
| Antennendeckel | Rahmen 115 × 109 × 1,5 mm, dazu eine Zunge über dem Kanal bis zur Hinterkante | wird von unten bündig in die Vertiefung gedrückt und hält Antenne und Zuleitung. 8 Klemmrippen (Ø 1, drücken 0,15 mm in die Wand), kein Metall, keine Schrauben. Vorn eine Kerbe zum Heraushebeln |
| Napfmulde | Ø 76 mm, 3 mm tief, Mitte 101,5 mm hinter der Vorderkante | Rand gerundet, 0,5 mm Spiel je Seite um den Napffuß (Ø 75). Oben ist der Napf 105 mm breit, hinten bleiben 3 mm bis zur Box |
| Antenne | flach, Mitte 61,5 mm hinter der Vorderkante, also **40 mm vor der Napfmitte**. Sie liegt auf dem Antennendeckel, ihre Mitte 3,1 mm unter dem Napfboden | nicht mittig unter dem Napf, siehe [Was das Modell sagt](#was-das-modell-sagt). Zuleitung hinten in einen Sammelkanal (6 mm breit), durch einen Kanal unter dem Sockel (6 × 2,8 mm, bei y = −25) zur Box |
| Elektronikbox | **115** × 130 × 114 mm direkt hinter dem Sockel, innen **110** × 125 × 112 mm (Rev. 19; gedruckt ist Rev. 13 mit 91 bzw. 86 mm), an jeder Seite vorn zwei Schwalbenschwanz-Leisten | Platzhalter im Modell: Lesemodul 33 × 33 (vorn hinter der Montageöffnung, neben dem Durchlass der Zuleitung), ESP32 58,4 × 31,4, hinten die [Akkuplatte](#akkuplatte-an-der-rückwand-rev-19) mit NP-F750 an der Rückwand, darunter der 9-V-Akku liegend (bleibt frei, wenn das Modul am 8-V-Ausgang der Akkuplatte hängt). Akkuplatte gemessen, sonst Schätzungen außer den Platinen |
| Montageöffnung | 38 × 21,5 mm unten in der Vorderwand der Box, auf der Seite der Zuleitung (rechts aus Sicht der Katze), vom Boden bis 15 mm über die Oberseite des Sockels | in der Box kann man nicht löten, und die Antenne ist schon an das Lesemodul gelötet: Das Modul wird flach durch die Öffnung geschoben, bei angesetzter Box über den Sockel (Napf heraus), bei abgenommener Box auf Höhe des Bodens. Das Modul ist 33 × 33 mm, 12 mm hoch mit Bauteilen (gemessen 24.11.2026); die Öffnung ist je Seite 2,5 mm breiter und über dem Sockel 3 mm höher (Drahtenden). Ihre Oberkante ist eine Brücke von 38 mm; hängt sie beim Druck etwas durch, schadet das nicht |
| Elektronikbox_Schieber | 43,8 × 108 × 2 mm, innen an der Vorderwand | verschließt die Montageöffnung von innen. Gleitet von oben in zwei Führungen (Leiste an der Seitenwand, Steg mit Leiste zum Sensorschacht hin, 0,4 mm Spiel zur Dicke nach der Passprobe), steht auf dem Boden. Unten eine Kerbe 7 × 6 mm genau vor dem Kanal der Zuleitung, oben ein Griffloch 14 × 7 mm zum Herausziehen. Der Kragen des Deckels hält ihn unten |
| Laschen | zwei, 15 × 20 × 3 mm, am Boden der Box | greifen unter den Sockel. Der Sockel hat dort Taschen mit je einem Zapfen Ø 5, die Laschen ein Loch Ø 5,4: Box hinstellen, Sockel darauf absenken. So steht die Box immer gleich zum Napf |
| Sensorschacht | innen an der Vorderwand der Box, 25,5 mm breit, Fenster 19 mm breit und oben offen | die Platine wird von oben eingeschoben, Vorderwand und Schienen greifen je 3 mm über ihre Befestigungslaschen. Unten ein Anschlag, das Fenster beginnt 0,8 mm über der Unterkante der Platine. Oben offen, damit die Lötstellen der Stiftleiste beim Einschieben nicht an der Wand hängen bleiben |
| Deckel | Platte mit Kragen, vier Löcher Ø 3,4 | wie bei der Box der Teststation. Seit Rev. 22 mit vier Schrauben M3 × 10 in Einschmelzgewinden der Box festgeschraubt ([Deckel verschrauben](#deckel-verschrauben-rev-22)) |
| Dome für die Einschmelzgewinde | vier, 10 × 9,5 mm an den Seitenwänden, oben 110,5 mm über dem Boden, unten 45° schräg bis 92 mm | Rev. 22: vorn 15 mm hinter der Vorderwand (hinter Schieber und Führung), hinten in den Ecken |
| Akkustützen, Loch M6 | zwei Stützen 12 × 8 mm an der Rückwand, 20 mm hoch; Loch Ø 6,8 in der Rückwand, 48 mm über dem Boden, mittig | Rev. 19, siehe [Akkuplatte an der Rückwand](#akkuplatte-an-der-rückwand-rev-19) |
| Sensor_Distanz_10, _20 | so breit und dick wie die Platine | unter die Platine in den Schacht, heben den Sensor um 10, 20 oder 30 mm |
| Seitenwand_links, _rechts | 175 × 150 mm, 6 mm dick. **Gang 180 mm breit und 113 mm tief**: Die Wände beginnen 5 mm vor dem oberen Napfrand und enden 62 mm hinter der Vorderkante der Box. Kürzer geht nicht, sie müssen den Napf (oben Ø 105) seitlich ganz abdecken | hinten ein Füllstück bis zur Boxseite mit zwei Schwalbenschwanznuten (0,2 mm Spiel je Flanke), beide vorn an der Box. Von oben auf die Leisten der Box schieben, bis die Wand auf dem Boden steht; ohne Werkzeug abnehmbar. Obere vordere Ecke R 20, alle Kanten gerundet. Der Gang ist breiter als der Sockel, damit die Schnurrhaare nicht anstoßen (Kastenfalle: 250 mm). Die Wände liegen außerhalb des Sichtfelds des VL53L0X |

### VL53L0X

- Schaut **waagerecht über den Napf zur Katze**, 58 mm hinter der Napfmitte. Ohne Katze sieht er in den Raum oder den Boden davor (bei 80 mm Höhe ab ca. 35 cm vor dem Sensor, weiter als die Schwelle), mit Katze ihren Kopf in ca. 3–11 cm.
- **Sensormitte 70, 80, 90 oder 100 mm über dem Boden** (ohne Distanzstück, mit 10, 20, 10 + 20 mm). Das Sichtfeld (25°) weitet sich über den Napf: Am vorderen Napfrand, 11 cm vor dem Sensor, ist es schon ±25 mm hoch. Der Sensor muss so hoch sitzen, dass auch der **vordere** Napfrand unter dem Sichtfeld bleibt, sonst misst er dauernd ca. 11 cm, also „nah“. Mit dem Napf des Entwicklers (45 mm hoch, oben Ø 105) geht das ab **80 mm** (knapp, 4 mm Luft) und sicher ab 90 mm. 80 mm ist die beste Stellung, wenn er ohne Katze nichts Nahes misst: tief genug, dass er den Kopf im Napf sieht. 70 mm nur zum Vergleich (dort sieht er den Napfrand). Bei einem anderen Napf `NAPF_H` und `NAPF_OBEN_D` im Skript ändern, der Bericht nennt dann die passenden Höhen.
- **Platine HW-843 (VL53L0XV2)**, Maße vom Händlerbild, vom Entwickler an seiner Platine geprüft (24.11.2026): Körper 15,7 × 12,6 mm, mit den zwei Befestigungslaschen 25 mm breit, 6-polige Stiftleiste (15 mm) an der langen Kante gegenüber dem Sensor. Der Sensorbaustein (darin Laser und Empfänger) sitzt auf der beschrifteten Seite, seine Mitte 4,35 mm über der anderen langen Kante (gemessen 24.11.2026), laut Foto knapp 1 mm aus der Mitte zur VCC-Seite (das Fenster ist breit genug). Dicke 1,6 mm (gemessen 24.11.2026). Der Schacht hält die Platine an den Laschen, die Stiftleiste passt zwischen die Schienen (19 mm Platz).
- **Eingebaut liegt der Sensor unten** (Stiftleiste oben): Die Sensormitte ist 4,35 mm über der Unterkante der Platine (gemessen). Die Höhen 70/80/90/100 mm gelten für die Sensormitte.
- **Wo der Sensor misst:** Infrarot-Laser (940 nm) und Empfänger sitzen beide im schwarzen Sensorbaustein, er hat dafür zwei winzige Fenster. Die zwei runden Ösen an den Laschen sind nur Befestigungslöcher, dass der Schacht sie verdeckt, stört nicht. Frei bleiben muss nur die Fläche vor dem Baustein, das Fenster (19 mm breit) lässt dort rundum mehr als 7 mm Platz. Klebt auf dem Baustein eine kleine Schutzfolie, vor dem Einbau abziehen.
- **Stiftleiste anlöten** (liegt lose bei): von der **Rückseite** einstecken, also der Seite ohne Sensor, sodass der schwarze Kunststoff hinten liegt, und auf der Sensorseite löten. Die langen Stifte zeigen dann nach hinten in die Box, **nie zur Katze**. Die kurzen Enden und Lötstellen stehen vorn ca. 1,5 mm vor, sie liegen im Fenster. Gebraucht werden UCC, GND, SCL und SDA, GPIO1 und XSHUT bleiben frei. Wer keine Stecker will, lötet stattdessen vier Litzen direkt an, das ist flacher.
- Einbau: Sensor zur Katze, Stiftleiste oben, Dupont-Kabel nach hinten und oben.
- **Nichts vor den Sensor kleben** (keine Folie, kein Fenster): Eine Abdeckung spiegelt das Infrarot zurück und verfälscht die Messung. Das Fenster ist deshalb offen und breit.
- Elektrisch: am I²C-Bus des OLED auf dem ideaspark-ESP32 (SDA GPIO 21, SCL GPIO 22, Adresse 0x29), VIN (Aufdruck „UCC“) an 3V3. Schaltplan der ganzen Station: [`hardware/schaltplan_napfstation.svg`](../hardware/schaltplan_napfstation.svg), ein Akku für alles: der 8-V-Ausgang der NP-F-Platte über Sicherung und S1 ans Lesemodul, USB an den ESP32, S1 zweipolig schaltet beide, nie der 12-V-Ausgang, Tabellen in [`firmware/teststation/README.md`](../firmware/teststation/README.md).

### Firmware

Die Teststation-Firmware wertet den Sensor aus (Einzelheiten in [`firmware/teststation/README.md`](../firmware/teststation/README.md#entfernungssensor-vl53l0x)):

- 10 Messwerte pro Sekunde. Näher als die **Schwelle** (Start 200 mm, einstellbar) heißt „Katze am Napf“.
- **Sensorbesuch:** beginnt nach 0,3 s nah, endet 30 s nach dem letzten nahen Wert (wie die Chipbesuche).
- Chiplesungen im Sensorbesuch (und bis 5 s davor) werden ihm zugeordnet. **Ein Sensorbesuch ohne Nummer ist ein Besuch ohne Lesung.**
- Gespeichert im Flash: Beginn, Ende, Zeit im Sichtfeld, kleinster Abstand, Lesungen, erste Nummer.
- OLED: Messwert unten rechts, Quadrat oben rechts = Katze am Napf. USB-Konsole: `tof`, `tof <mm>`, `tof roh`, `tofverlauf`. BLE: `tof` live, `tbes` je Besuch.
- **App** (`ios/`): Im Tab *Live* der Abstand, ein Diagramm der letzten 60 s mit der Schwelle (grau = nah), die Schwelle zum Einstellen und Senden und der letzte Sensorbesuch. Im *Verlauf* ein Umschalter Chip-/Sensorbesuche mit Filter „Nur ohne Lesung“ und CSV-Export. In der *Auswertung* je Aufbau die Sensorbesuche und der Anteil ohne Lesung, kurze Besuche (nur vorbeigelaufen) lassen sich ausblenden.
- Die Schwelle hängt von der Sensorhöhe und der Umgebung ab: mit `tof roh` und einer Hand über dem Napf festlegen (Messablauf Schritt 2).

## Akkuplatte an der Rückwand (Rev. 19)

Vorgabe 27.11.2026 für eine spätere Box: Die NP-F-Akkuplatte wird mit ihrer M6-Schraube durch eine Wand der Box befestigt, und die Box wird auf der x-Achse etwas länger (gewählt: Rückwand, so lang wie nötig). Noch nicht gedruckt; die gedruckte Box (Rev. 13) bleibt in Gebrauch und passt weiter zu allen Sockeln.

| Punkt | Maß | Bemerkung |
|---|---|---|
| Akkuplatte | **92 × 52 × 23 mm** ohne Akku, mit NP-F750 **71 mm** dick, **M6-Innengewinde mittig** (gemessen 27.11.2026) | 8-V-, 12-V- und USB-Ausgang, versorgt die ganze Station ([Schaltplan](../hardware/schaltplan_napfstation.svg)) |
| Lage | hochkant innen an der Rückwand, lange Seite waagerecht, mittig (`AKKUPLATTE_Y` = 0), Unterkante 22 mm über dem Boden | zwei Stützen (12 × 8 mm, 20 mm hoch) tragen sie und halten sie gerade, sie kann sich um die Schraube nicht drehen. Darunter Platz für Kabel und den 9-V-Block liegend (nur Variante B oder zum Vergleich) |
| Befestigung | Loch Ø 6,8 in der Rückwand, 48 mm über dem Boden; **M6 × 10 mit Scheibe** (Ø 12) von außen | M6 × 10 geht ca. 6 mm ins Gewinde. Vorher messen, wie tief das Gewinde der Platte ist: Die Schraube darf nicht tiefer gehen (sonst M6 × 8). Nur handfest anziehen, die Rückwand ist 2,4 mm dick. Ist es doch 1/4"-20 (bei Kamerazubehör üblich), passt das Loch auch |
| Box | innen **110 statt 86 mm** tief, außen 115 × 130 × 114 mm | nötig sind ca. 107 mm, auf 5 mm aufgerundet. Vor dem Akku braucht es Platz für Stiftleiste, Dupont-Stecker und Kabelbogen hinter dem VL53L0X (geschätzt 30 mm, `SENSOR_KABEL`) und 5 mm zum Abziehen des Akkus (`AKKU_ABNEHMEN`). Die Vorderseite bleibt, die Box wächst nach hinten: Sockel, Laschen, Seitenwände, Schieber und Distanzstücke bleiben gleich, Box und Deckel werden neu gedruckt |
| Akku wechseln | Deckel ab, Akku auf der Platte entriegeln, ein Stück schieben, nach vorn abziehen und nach oben heraus | darüber ist alles frei bis zum Deckel. ESP32 und Lesemodul liegen vorn am Boden, tiefer als der Akku |
| Platz daneben | je Seite 16,6 mm bis zur Wand | reicht für Kabel, die nach unten oder zur Seite abgehen. Braucht ein gerader Stecker an einer Schmalseite mehr, `AKKUPLATTE_Y` verschieben (die Prüfung zeigt, ob alles noch passt) |

Warum hinten und warum so hoch: Die Rückwand ist die einzige freie Wand (vorn Sensorschacht und Montageöffnung, an den Seiten die Schwalbenschwänze der Seitenwände, der Boden steht auf dem Tisch). Am Boden stünde der Akku auf gleicher Höhe wie ESP32 und Lesemodul, dann müsste die Box ca. 120 mm tief werden. Über ihnen auf den Stützen genügen 110 mm.

`python3 cad/Napfstation/Napfstation.py` prüft die Lage der Platte in 3D (Überschneidungen mit der übrigen Elektronik, Stützen, Loch, Raum zum Abnehmen, nötige Tiefe der Box). Gegen die echten Teile noch prüfen: wo die Ausgänge der Platte sitzen und wie lang die Stecker sind, wie tief das Gewinde ist, wie weit der Akku beim Abnehmen geschoben wird.

## Deckel verschrauben (Rev. 22)

Wunsch des Entwicklers (27.11.2026): Der Deckel soll festgeschraubt werden, mit Einschmelzgewinden in der Box. Gilt für die nächste Box (die gedruckte nach Rev. 13 hat keine Dome).

| Punkt | Lage, Maße | Bemerkung |
|---|---|---|
| Einschmelzgewinde | 4 × **M3, ruthex RX-M3 × 5,7** | Einpressbohrung Ø 4,0, Sackloch 7,5 mm tief, oben 0,4 mm angefast (Datenblatt, nicht nachgemessen). Wand um den Einsatz mindestens 2,75 mm |
| Dome | 10 × 9,5 mm an den Seitenwänden, oben 110,5 mm über dem Boden, gerade bis 101,5 mm, darunter 45° schräg bis 92 mm | ohne Stützen druckbar. Vorn 15 mm hinter der Innenseite der Vorderwand: Schieber und Führung (bis 4 mm hinter der Wand) bleiben frei, der Schieber lässt sich weiter nach oben herausziehen. Hinten in den Ecken. Alle weit über Akkuplatte und Akku (bis 74 mm hoch) und neben dem Weg des Akkus beim Abnehmen |
| Lage | Einsatzmitte 4,75 mm neben der Innenseite der Seitenwand, 15 und 105 mm hinter der Innenseite der Vorderwand | symmetrisch, der Deckel passt in beiden Richtungen |
| Deckel | vier Löcher Ø 3,4, sonst unverändert | Die Dome enden unter seinem Kragen (Kragen 3 mm, dazu 0,5 mm Luft). Die Schraube geht durch den Deckel (2 mm) und 3,5 mm Luft in den Einsatz |
| Schrauben | 4 × **M3 × 10** (DIN 912 oder ISO 7380) | 4,5 mm im Einsatz. M3 × 12 passt auch (6,5 mm, das Sackloch ist tief genug) |
| Bohrlehre_Deckel | Rahmen in der Größe der Box, 2 mm, mit dem Lochbild, ausgeblendet | zum Auflegen auf die gedruckte Box und Prüfen des Lochbilds |

Einsetzen: Box auf die Rückseite oder aufrecht stellen, Einsatz auf die Fase setzen und mit dem Lötkolben senkrecht und langsam einschmelzen, bündig oder 0,1–0,2 mm tiefer. Nicht schräg drücken, die Dome sind nur 9,5 mm breit. Die Schrauben nur handfest anziehen.

## Was das Modell sagt

`python3 sim/teststation.py --reichweite 15`, Teil 3. Grobes Modell, Reichweite 15 cm wie in [11](11-teststation-napf.md) (noch nicht kalibriert). Die Katze fängt am oberen Napfrand an zu fressen, deshalb liegt die Nackenzone 0,5–7,5 cm vor dem oberen Rand, bei diesem Napf also ca. 6–13 cm vor der Napfmitte, 9–16 cm hoch.

| Antennenmitte vor der Napfmitte | wie angenommen | 3 cm weiter vorn | 3 cm höher | 3 cm tiefer | Chip links |
|---|---|---|---|---|---|
| 0 (mittig unter dem Napf) | 22 % | 6 % | 2 % | 51 % | 15 % |
| 2 cm | 34 % | 16 % | 5 % | 69 % | 26 % |
| 3 cm | 37 % | 22 % | 6 % | 75 % | 30 % |
| **4 cm (gebaut)** | **41 %** | **27 %** | **7 %** | **78 %** | **32 %** |
| 5 cm | 41 % | 34 % | 6 % | 78 % | 32 % |
| 6 cm | 38 % | 37 % | 6 % | 76 % | 30 % |

Anteil der Nackenpositionen mit Feldreserve ≥ 1 (seit Rev. 14 liegt die Antenne im Modell auf dem Antennendeckel wie im Betrieb, 0,3 mm tiefer als vorher angenommen; die Werte sinken dadurch um höchstens einen Prozentpunkt). Eine flache Antenne liest einen längs liegenden Chip direkt über ihrer Mitte schlecht, weil das Feld dort senkrecht steht. Vor ihrem Rand kippt das Feld, deshalb liest sie besser, wenn der Nacken über ihrer vorderen Hälfte liegt. 4 und 5 cm Versatz sind gleich gut. Gebaut sind 4 cm (`ANTENNE_VERSATZ = 40`), weil die Box dann 10 mm näher steht und die 100-mm-Zuleitung reicht (mit 5 cm wären es knapp 101 mm nötig). Mittig unter dem Napf läge der Nacken zu weit vor der Antenne (22 %). Mit der Händlerangabe (18 cm) liegen alle Werte höher, 4 und 5 cm sind dann ebenfalls fast gleich (77 und 76 %).

Feld 12 cm über der flachen Antenne (Modell, relativ zur Mitte), also ungefähr in Nackenhöhe:

| Abstand von der Antennenmitte | Feldstärke | Richtung (0° = senkrecht) | wirksam für den Chip waagerecht | Chip 30° gesenkt |
|---|---|---|---|---|
| 0 cm | 1,00 | 0° | 0,00 | 0,50 |
| 4 cm | 0,88 | 23° | 0,35 | 0,71 |
| 8 cm | 0,62 | 46° | 0,44 | 0,60 |
| 12 cm | 0,38 | 66° | 0,35 | 0,38 |

Der Chip liest nur den Anteil des Felds längs seiner Achse. Am besten ist es 4–8 cm neben der Antennenmitte. Der Nacken liegt im Mittel ca. 9 cm vor der Napfmitte. Mit 4 cm Versatz liegt er damit ca. 5 cm vor der Antennenmitte, mittig unter dem Napf wären es 9 cm, am Rand der Antenne, wo das Feld schwächer wird. Dasselbe Prinzip steckt in der Bodenspule der Kastenfalle (Mitte 4 cm vor der Napfmitte, [07](07-kastenfalle.md)).

### Katze frisst von der Seite

In der Kastenfalle kommt die Katze immer von vorn, der Gang ist nur 25 cm breit. An der Napfstation kann sie auch schräg oder von der Seite fressen, von hinten nicht (dort steht die Box). `python3 sim/teststation.py --reichweite 15`, Teil 3, Anteil mit Reserve ≥ 1, jeweils Nacken wie angenommen / **Chip links im Nacken** (wie bei allen eigenen Katzen):

| Katze frisst | Antenne mittig | 40 mm versetzt (gebaut) |
|---|---|---|
| von vorn | 22 / 15 % | **41 / 32 %** |
| 30° schräg von rechts (von vorn gesehen), Box rechts von ihr | 22 / 15 % | 36 / 43 % |
| 30° schräg von links, Box links von ihr | 22 / 15 % | 36 / 11 % |
| 45° schräg von rechts, Box rechts von ihr | 22 / 15 % | 32 / 44 % |
| 45° schräg von links, Box links von ihr | 22 / 15 % | 32 / 6 % |
| von der rechten Seite, Box rechts von ihr | 22 / 15 % | 15 / 28 % |
| von der linken Seite, Box links von ihr | 22 / 15 % | **15 / 0 %** |

Die Werte gelten für den Napf des Entwicklers (oben Ø 105).

- **Mittig** liest die Antenne aus jeder Richtung gleich, in Nackenhöhe ist ihr Feld fast rund. Der Nacken liegt dann aber zu weit vor der Antenne.
- **Versetzt** liest sie von vorn am besten, von der Seite schlechter. Der Nacken liegt dann neben dem Napf, über dem hinteren Teil der Antenne oder schon neben ihr.
- Am schlechtesten von der linken Seite: Der Chip sitzt links im Nacken und zeigt dann zur Box, also weg von der Antenne. Von rechts zeigt er zur Antenne hin und liest sogar besser als von vorn.
- Auch der **VL53L0X** schaut nur schmal über die Napfmitte nach vorn (Sichtfeld 25°, an der Napfmitte ca. ±12 mm breit). Frisst die Katze von der Seite, kann er sie verpassen.

Damit die Messung zur Kastenfalle passt, soll die Katze von vorn fressen. Dafür gibt es seit Rev. 3 die **Seitenwände** an der Box, seit Rev. 4 nur so lang, wie der Napf es verlangt. Ganz von der Seite geht es dann nicht mehr. Schräg bleibt möglich, weil der Nacken beim Fressen vor dem Anfang der Wände liegt. 30° schräg: 36 % statt 41 %, mit Chip links 11 % (Box links von der Katze) bis 43 % (Box rechts), von vorn 32 %. Beim Messen notieren, aus welcher Richtung die Katzen fressen.

Ob eine geneigte Antenne hier mehr bringt, soll der [geneigte Sockel](#geneigter-sockel-rev-15) zeigen (Modell dort in Teil 4). Die Werte aus [11](11-teststation-napf.md) gelten für einen erhöhten Napf und eine andere Nackenzone und sind nicht direkt vergleichbar. Absolute Werte gelten erst nach der Kalibrierung.

## Runde Antenne Ø 130 (Rev. 16)

Angekommen am 26.11.2026: ein zweites Lesemodul **FK-134H** (fonkan, AliExpress „134,2 kHz AGV-Lesemodul“, Variante „Module w D130mmAnt“) mit **runder Antenne**. Der Entwickler will sie als Erstes testen, nur der Sockel wird dafür neu gedruckt. Seit Rev. 17 stehen die gemessenen Maße im Skript.

Im Skript baut `SOCKEL = 'rund'` (Standard seit Rev. 16) `Sockel_rund` und `Antennendeckel_rund`, `SOCKEL = 'flach'` wieder den Sockel der 97er-Antenne, `SOCKEL = 'geneigt'` den [geneigten](#geneigter-sockel-rev-15).

![Schnitt und Draufsicht des Sockels für die runde Antenne](../cad/Napfstation/schnitt_rund.svg)

Maßstäblich aus dem Skript: `python3 cad/Napfstation/Napfstation.py --schnitt` schreibt `cad/Napfstation/schnitt_rund.svg`.

### Maße

| Maß | im Skript | Wert |
|---|---|---|
| Ring außen / innen | `RUND_AUSSEN`, `RUND_INNEN` | **Ø 131 / 129 mm** (gemessen 26.11.2026), der Ring ist nur 1 mm breit |
| Dicke an der dicksten Stelle (Klebeband, Ausgang der Zuleitung) | `RUND_DICKE` | **noch nicht gemessen**, 2,5 mm angenommen (Nut 3,5 mm tief) |
| Zuleitung bis zum Modul | `RUND_ZULEITUNG` | **110 mm** (gemessen), nötig ca. 80 mm |
| Spiel der Ringnut je Seite | `RUND_SPIEL_AUSSEN`, `RUND_SPIEL_INNEN` | **außen 5,5, innen 2,5 mm** (Rev. 18). Mit 1,5 mm lag der gedruckte Ring ca. 2–3 mm breiter als die Nut und wurde vom Antennendeckel gestaucht (27.11.2026): Der Lackdrahtring ist nicht ganz rund und federt auf |
| Modul FK-134H, Länge × Breite × Höhe | `MODUL_RUND` | **45 × 20 × 4 mm** (gemessen), Händler 47 × 22 × 8 mm. Eigener Wert, weil `MODUL` die Montageöffnung der schon gedruckten Box bestimmt |

### Modul FK-134H laut Händler (Produktbilder, ungeprüft)

| Punkt | Angabe |
|---|---|
| Anschlüsse | Pin 1 ANT1 (eckiges Pad), Pin 2 ANT2, Pin 4 LED/Summer (frei), **Pin 5 TXD, 5-V-TTL-Pegel**, Pin 8 GND, **Pin 9 VCC 5–9 V**, „saubere“ Versorgung. Pin 3, 6, 7 frei |
| Versorgung | ideal 9-V-Akku, 7,4-V-Lipo oder Linearnetzteil mit RC-Filter (10 Ω + 470 µF). Schaltregler, Powerbank oder USB verringern die Reichweite. Strom ca. 50 mA bei 5 V, ca. 80 mA bei 9 V |
| Ausgabe | UART 9600 Baud 8N1, nur Senden. 30-Byte-ASCII-Paket wie beim WL-134 (0x02, 10 Ziffern Kennnummer und 4 Ziffern Land, jeweils niederwertige zuerst, Flags, XOR-Prüfsumme, invertierte Prüfsumme, 0x03; bei HDX 0x07). **Unser Parser (`firmware/tischtest/lib/fdxb`) liest das Beispielpaket des Händlers richtig** (900 250000023921, unter Linux geprüft) |
| Antenne | Standardinduktivität 590 µH, Schwingkreiskondensator 2,2 nF, mit einem Trimmer auf größten Modulstrom abgleichen |
| Reichweite (9-V-Akku) | **mit Ø-130-Antenne: 2 × 12-mm-Glaschip 11 cm**, Ohrmarke 30 mm FDX-B 21 cm, HDX 22 cm. Mit Ø 65: 9 / 17 / 18 cm. An 5 V jeweils etwas weniger (Glaschip 10 cm mit Ø 130) |

Der Pegel von TXD (5 V) passt zur Variante A der Station: Die BAT85 mit R1 an 3V3 schützt GPIO 26 wie beim ZC-134. Der 8-V-Ausgang der Akkuplatte liegt im erlaubten Bereich, ob dort die Akkuspannung direkt anliegt, ist noch offen ([06](06-testplan.md), Schritt 16).

### Kondensatoren einlöten

Im Anwendungsschaltplan des Händlers hängt die Antenne zwischen ANT1 (Pin 1) und ANT2 (Pin 2). Vom Punkt ANT2 gehen **zwei Kondensatoren parallel nach GND**: C1 mit 2,2 nF und ein Trimmer (Drehkondensator) bis 120 pF. Antenne und Kondensatoren bilden den Schwingkreis, der Trimmer stimmt ihn fein ab. Der dritte Kondensator puffert die Versorgung. Im Plan heißen Trimmer und Elko beide „C2“, das ist ein Fehler im Plan. Das Foto daneben zeigt nur den 2,2-nF-Kondensator ohne Trimmer. Beides stimmt also: Der Trimmer kommt zusätzlich parallel dazu.

| Bauteil | wohin | Hinweise |
|---|---|---|
| Antenne | ein Draht an Pin 1 (ANT1), der andere an Pin 2 (ANT2) | Richtung egal |
| **C1, 2,2 nF** (Folienkondensator, Aufdruck 222) | **Pin 2 (ANT2) nach Pin 8 (GND)** | nicht gepolt, Beine kurz. Im Plan mit 630 V angegeben, im Foto ein 100-V-Typ (222J100). Als Ersatz einen Folienkondensator (MKP) mit mindestens 400 V nehmen, keinen Keramikkondensator (X7R ändert seinen Wert mit Temperatur und Spannung) |
| **Trimmer bis 120 pF** | **ebenfalls Pin 2 nach Pin 8**, also parallel zu C1 | den Anschluss, der mit der Stellschraube verbunden ist (Rotor), an GND, dann verstimmt der Schraubendreher den Kreis beim Abgleich nicht. Mit einem Kunststoff- oder Keramikschraubendreher drehen |
| **C2, 1000 µF** (Elko) | **Plus an Pin 9 (VCC), Minus an Pin 8 (GND)** | gepolt: Der Streifen am Becher ist Minus. Mindestens 16 V. Nah am Modul, er glättet die Versorgung |

**Lieferumfang (26.11.2026):** zwei gleich aussehende gelbe Folienkondensatoren, beide 2,2 nF (Aufdruck 222, einer davon **222J630**: 2,2 nF, ±5 %, 630 V), kein Trimmer und kein Elko. Eingebaut wird **ein** 2,2 nF von Pin 2 nach Pin 8, am besten der 630-V-Typ, der andere ist Ersatz. Beide parallel wären 4,4 nF, der Kreis läge dann bei ca. 100 kHz. Die Folienkondensatoren sind nicht gepolt, das längere Bein hat keine Bedeutung. Ohne Trimmer zum Feinabgleich kleine Kondensatoren (C0G/NP0 oder Folie, z. B. 47, 100, 150 pF) parallel zum 2,2 nF ausprobieren und den mit dem größten Modulstrom behalten, oder einen Trimmer bis ca. 120 pF nachkaufen. Den 1000-µF-Elko kann ein vorhandener ab 470 µF / 16 V ersetzen, für den ersten Test geht es ohne. Er gehört **direkt ans Modul** (Plus an Pin 9, Minus an Pin 8, kurze Beine). Besser so, wie der Händler es empfiehlt: **RC-Filter** aus 10 Ω (¼ W) in der Plusleitung vor Pin 9 und 470–1000 µF direkt am Modul. Der Widerstand dämpft Störungen auf der Leitung und begrenzt den Ladestrom beim Einschalten, sonst kann ein großer Elko die flinke 0,5-A-Sicherung F1 auslösen (dann eine träge nehmen). Am Widerstand fallen bei 50–80 mA nur 0,5–0,8 V ab.

Rechnung zur Abstimmung: 590 µH mit 2,2 nF schwingen bei ca. 140 kHz. Für 134,2 kHz braucht es ca. 2,38 nF, der Trimmer (bis 120 pF) und die Kapazität der Leitungen holen die Differenz. **Abgleich:** Antenne im fertigen Aufbau (im Sockel, Napf darauf, Box daneben, nicht auf Metall), Multimeter im mA-Bereich in die Leitung zu Pin 9, Trimmer langsam drehen und auf den **größten Strom** stellen (so verlangt es der Händler). Danach die Reichweite mit dem Testchip prüfen. Liegt der größte Strom am Ende des Trimmers (ganz eingedreht, Strom steigt noch), fehlt Kapazität: einen kleinen Folien- oder C0G-Kondensator (100–220 pF) zusätzlich parallel zu C1 löten und neu abgleichen. Im Betrieb liegt am Schwingkreis eine hohe Wechselspannung an (deshalb 630 V im Plan): Pin 1, Pin 2 und C1 nicht berühren und keine Litze lose liegen lassen.

### Aufbau

| Teil | Maße | Bemerkung |
|---|---|---|
| Sockel_rund | 176 × 162 × 9,2 mm, vorn halbrund (R 81 um die Antennenmitte, Rev. 18) | gleiche Hinterkante und gleiche Taschen mit Zapfen für die Laschen der Box wie der flache Sockel. Breiter als die Box (130 mm), zu den Seitenwänden bleiben je 9 mm. Oberkanten gerundet |
| Antenne | Ø 131 / 129, flach, Mitte 40 mm vor der Napfmitte wie die 97er, 3,4 mm unter dem Napfboden | liegt auf dem Antennendeckel in einer Ringnut **Ø 124–142 mm** (Rev. 18: außen 5,5 mm, innen 2,5 mm Spiel), 3,5 mm tief. Zuleitung durch einen Kanal 6 × 3,5 mm bei y = −25 zur Box: Ring so drehen, dass sie hinten rechts am Kanal herauskommt |
| Antennendeckel_rund | Ring Ø 148 / 118 × 1,5 mm, Zunge über dem Kanal bis zur Hinterkante | 8 Klemmrippen am Außenrand (0,15 mm Pressung wie beim eckigen Deckel), Kerbe vorn zum Heraushebeln |
| Napf | Napfboden 6,2 mm über dem Boden (0,7 mm höher als auf dem flachen Sockel) | VL53L0X wie bisher ab 80 mm |
| FK-134H | 45 × 20 × 4 mm | geht der Länge nach durch die Montageöffnung, auch bei angesetzter Box über den Sockel (14,3 mm frei), und liegt in der Box quer vor dem Sensorschacht. Die Kondensatoren an kurzen Beinen direkt am Modul, der Elko liegend |

### Was das Modell zur runden Antenne sagt

`python3 sim/teststation.py --reichweite 15`, Teil 5, gleiche Nackenzonen wie in Teil 3. Zuerst bei gleichem Strom und gleicher Induktivität wie die 97er:

| Antenne | wie angenommen | 3 cm weiter vorn | 3 cm höher | 3 cm tiefer | Chip links |
|---|---|---|---|---|---|
| 97er flach, 40 mm vor der Napfmitte (gebaut, 15 cm gemessen) | 41 % | 27 % | 7 % | 78 % | 32 % |
| Ø 131 flach, mittig unter dem Napf | 35 % | 16 % | 8 % | 73 % | 29 % |
| Ø 131 flach, 20 mm vor der Napfmitte | 48 % | 28 % | 15 % | 86 % | 42 % |
| **Ø 131 flach, 40 mm vor der Napfmitte (geplant)** | **53 %** | **44 %** | **17 %** | **91 %** | **47 %** |
| Ø 131 flach, 60 mm vor der Napfmitte | 49 % | 51 % | 15 % | 88 % | 43 % |

So gerechnet läse der Ring im Freifeld ca. 16 cm. **Der Händler nennt für das FK-134H mit dieser Antenne aber nur 11 cm** (2 × 12-mm-Glaschip, 9 V). Mit der Freifeld-Reichweite der runden Antenne selbst gerechnet, an derselben Stelle:

| Freifeld-Reichweite der runden Antenne | wie angenommen | 3 cm weiter vorn | 3 cm höher | 3 cm tiefer | Chip links |
|---|---|---|---|---|---|
| 11 cm (Händlerangabe, ungeprüft) | 1 % | 0 % | 0 % | 30 % | 0 % |
| 13 cm | 18 % | 11 % | 0 % | 53 % | 10 % |
| 15 cm (wie die 97er gemessen) | 41 % | 29 % | 6 % | 77 % | 34 % |

- **Entscheidend ist die Freifeld-Reichweite.** Erst ab ca. 15 cm liest der Ring so gut wie die 97er, darüber besser. Deshalb vor dem Druck des Sockels die Reichweite des FK-134H mit abgeglichenem Trimmer messen, gleicher Chip und gleiche Messart wie bei der 97er ([06](06-testplan.md), Schritt 18). Händlerangaben waren bisher eher zu hoch (97er: 18 cm angegeben, 15 cm gemessen).
- Wie bei der 97er liegt die beste Stelle vor der Napfmitte, 30–50 mm sind fast gleich. Gewählt sind 40 mm wie bei der 97er: Dann lassen sich beide Sockel direkt vergleichen, und der Ring bleibt weit genug von den Taschen der Box.
- Schräg fressen (30°, gleicher Strom): 49 % (97er 36 %), mit Chip links je nach Seite 27–55 % (11–43 %).

### Drucken und Einbauen

1. Dicke des Rings messen und eintragen (`RUND_DICKE`), `python3 cad/Napfstation/Napfstation.py` muss „Prüfung bestanden“ melden. Vorher die Freifeld-Reichweite messen (siehe oben).
2. In Fusion ausführen (Dokument `Napfstation_rund_r18`), `Sockel_rund` und `Antennendeckel_rund` als STL exportieren.
3. Drucken wie den flachen Sockel: PETG, ohne Stützen, den Sockel mit der Unterseite aufs Bett, den Antennendeckel flach.
4. Kondensatoren am Modul einlöten ([Kondensatoren einlöten](#kondensatoren-einlöten)), Antenne von unten in die Ringnut legen und so drehen, dass die Zuleitung hinten rechts am Kanal liegt, Zuleitung durch den Kanal zur Box. Antennendeckel_rund eindrücken, bis er bündig ist. Öffnen an der Kerbe vorn.
5. Das alte Lesemodul (ZC-134 mit der 97er) aus der Box nehmen: Deckel ab, Schieber heraus, über den Sockel herausziehen. Das FK-134H der Länge nach durch die Montageöffnung, quer vor den Sensorschacht legen. Anschluss wie beim ZC-134: Pin 5 (TXD) über die Diode an GPIO 26, Pin 8 an GND, Pin 9 an den 8-V-Zweig hinter S1 und der Sicherung. Die Firmware braucht keine Änderung, das Datenformat ist dasselbe.
6. Box hinter den Sockel stellen, Sockel auf die Laschen absenken, Trimmer abgleichen (Deckel der Box ab). VL53L0X wie bisher.

## Antenne in der Seitenwand (Rev. 26)

Wunsch des Entwicklers (27.11.2026): die **rechteckige 97er-Antenne in einer Seitenwand verstecken**, um zu testen, ob der Chip von der Seite gelesen wird, auch wenn der Winkel schlecht ist. Sie sitzt in der **linken** Wand, weil der Chip bei allen eigenen Katzen links im Nacken sitzt. Im Skript schaltet `SEITE_ANTENNE = '97'` das ein (in Rev. 26 `True`, das gilt weiter), unabhängig von `SOCKEL`: Statt `Seitenwand_links` entstehen `Seitenwand_links_antenne` und `Antennendeckel_seite`. Die rechte Wand, die Box (bis auf ein Loch) und der Sockel bleiben.

**Warum der Winkel weniger schlecht ist als gedacht:** Die Achse der Spule steht quer zur Katze, der Chip liegt längs im Nacken. Direkt vor der Mitte der Spule steht das Feld quer zum Chip, dort liest sie kaum. Neben einer senkrechten Kante der Spule läuft das Feld aber um den Draht herum und zeigt dort in Laufrichtung, also längs zum Chip. Deshalb liegt die **vordere senkrechte Kante neben dem Nacken**. Dazu kommt: Der Chip sitzt links im Nacken und damit nah an der linken Wand.

![Schnitt und Draufsicht: 97er in der linken Seitenwand, Lesemodul in der Tasche im Füllstück](../cad/Napfstation/schnitt_flach_seite.svg)

Maßstäblich aus dem Skript, gezeichnet mit `SOCKEL = 'flach'` (Nut im Sockel leer): `python3 cad/Napfstation/Napfstation.py --schnitt` schreibt `cad/Napfstation/schnitt_<SOCKEL>_seite.svg`.

### Aufbau

| Teil | Maße | Bemerkung |
|---|---|---|
| Seitenwand_links_antenne | 212 × 150 × 6 mm, hinten das Füllstück wie bisher | beginnt **37 mm weiter vorn** als die rechte Wand, damit die vordere Kante der Spule neben dem Nacken liegt (32 mm vor dem oberen Napfrand). Gleiche Höhe, gleiche Schwalbenschwänze. Zum Gang glatt und geschlossen |
| Antenne | 97er senkrecht, Mitte **35 mm vor der Napfmitte**, 86,5 mm über dem Boden | Nut von außen (103 / 94 mm, 2,8 mm tief, Spiel wie beim flachen Sockel), die Spule hängt unten in der Nut. Zum Gang bleiben 1,7 mm Wand. `SEITE_VERSATZ`, `SEITE_MITTE_Z` |
| Zuleitung | Sammelkanal hinter der unteren Hälfte der hinteren Spulenkante, Kanal 6 mm hoch unten zur Tasche | ab der hinteren unteren Ecke der Spule bis ins Modul ca. **80 mm**, vorhanden 100 mm. Dazu kommt der Weg vom Ausgang der Zuleitung bis zu dieser Ecke: Die Spule so drehen, dass er kurz ist. Reicht es nicht, um 2–3 cm verlängern ([Antennenzuleitung](#antennenzuleitung)) |
| Lesemodul ZC-134 | Tasche 35 × 35 × 13 mm im Füllstück, 12–48 mm über dem Boden | hochkant. Die Antennenleitung bleibt in der Wand. Nur Versorgung (8 V über Sicherung und S1), GND und TXD gehen durch ein **Loch Ø 8** im Boden der Tasche und in der linken Seitenwand der Box (29 mm hinter ihrer Vorderkante, 30 mm hoch, zwischen den Schwalbenschwänzen) |
| Antennendeckel_seite | 186 × 133 × 1,5 mm | deckt Nut, Sammelkanal, Kanal und Tasche ab, außen bündig, 12 Klemmrippen, Kerbe hinten zum Heraushebeln |
| Box | Loch Ø 8 in der linken Seitenwand | Die gedruckte Box wird durch das Loch im Füllstück der aufgesteckten Wand angebohrt. Im Skript hat die Box das Loch, wenn `SEITE_ANTENNE` gesetzt ist |

Die Tasche sitzt im Füllstück, weil die Wand davor nur 6 mm dick ist und neben dem Sockel im Gang kein Platz bleibt (das Tor ist 178 mm breit). Das Modul in die Box zu legen hieße, die Antennenleitung um ca. 10 cm zu verlängern und quer an ESP32 und Akku vorbei zu führen.

### Was das Modell sagt

`python3 sim/teststation.py --reichweite 15`, Teil 9, gleiche Nackenzonen wie in Teil 3. Anteil der Nackenpositionen mit Reserve ≥ 1, jeweils **Nacken wie angenommen / Chip links im Nacken**, mit der Reichweite der 97er selbst:

| 97er | 11 cm | 15 cm (bisher gemessen) | 18 cm (Händler WL-134) |
|---|---|---|---|
| flach unter dem Napf (Sockel_flach) | 2 / 0 % | 41 / 32 % | 77 / 69 % |
| in der Wand, Spule neben dem Napf (alte Wandlänge) | 12 / 39 % | 40 / 78 % | 74 / 98 % |
| in der Wand, 20 mm vor der Napfmitte | 19 / 63 % | 53 / 98 % | 79 / 100 % |
| **in der Wand, 35 mm vor der Napfmitte (Standard)** | **24 / 82 %** | **56 / 100 %** | **79 / 100 %** |
| in der Wand, 50 mm vor der Napfmitte | 26 / 86 % | 53 / 100 % | 74 / 100 % |

- Mit dem Chip links im Nacken liest die Wand im Modell **besser als die flache Antenne**, bei 15 cm fast immer. „Wie angenommen“ lässt den Chip überall im Nacken zu (±5 cm), auch rechts, weit weg von der Wand.
- Ganz hinten neben dem Napf (alte Wandlänge) läge der Nacken vor der Spule, deshalb ist die Wand länger. 30–50 mm vor der Napfmitte lesen fast gleich.
- Höher liest etwas besser (Spulenmitte 68 statt 86 mm: 50 statt 56 % bei 15 cm). Höher als 88 mm geht mit der 150 mm hohen Wand nicht.
- **Steht die Katze nicht mittig**, ändert sich viel. Nackenmitte 2 cm näher an der Antenne: 85 / 99 % (11 / 15 cm, Chip links), mittig 82 / 100 %, 2 cm weg 42 / 100 %, 4 cm weg 4 / 85 %. Die flache Antenne liest in allen Lagen weniger (höchstens 5 / 49 %).
- **Schräg:** 30° mit dem Nacken zur Antennenwand hin 79 / 100 %, 30° von ihr weg 27 / 71 % (15 cm).
- Alles hängt an der Reichweite der 97er. Die 15 cm stammen vom 20.11.2026 ohne Angabe, wie gemessen wurde: **zuerst messen**.

### Erst testen, dann drucken

1. **Freifeld-Reichweite der 97er** mit dem Testchip (2 × 12 mm, längs zur Achse) messen, Modul an 8 oder 9 V wie in der Station, fern von PC und Netzteil ([06](06-testplan.md)).
2. Wer vorher sehen will, ob es seitlich liest: die 97er provisorisch **außen an die linke Wand** kleben, die vordere Kante ca. 3 cm vor dem Wandanfang (dort mit Pappe verlängern), Mitte ca. 85 mm hoch, das Modul außen daneben. Den Testchip im Gang dort halten, wo der Nacken ist (3–6 cm neben der Wand, längs). **Nur unter Aufsicht**, die Kabel liegen dann frei.

### Drucken und Einbauen

1. `SEITE_ANTENNE = '97'`. `python3 cad/Napfstation/Napfstation.py` muss „Prüfung bestanden“ melden. In Fusion ausführen (mit `SOCKEL = 'flach'` Dokument `Napfstation_seite_r27`, der Sockel spielt dafür keine Rolle), `Seitenwand_links_antenne` und `Antennendeckel_seite` als STL exportieren.
2. Drucken (PETG, ohne Stützen): die Wand wie die anderen **flach mit der Außenseite aufs Bett**, dann liegen Vertiefung, Nut und Tasche unten (ihr Rand ist gegen den Elefantenfuß gebrochen). Über der Tasche entsteht eine Brücke von 35 mm. Den Deckel flach. Infill 10–15 %.
3. **Nur ein Lesemodul:** die runde Antenne samt FK-134H aus Sockel und Box nehmen. Auch abgeschaltet ist sie ein Schwingkreis auf 134 kHz und verstimmt die 97er. Als Sockel geht `Sockel_flach` mit leerer Nut oder `Sockel_rund` ohne Antenne, der Napf steht bei beiden gleich.
4. Die Wand mit der Außenseite nach oben hinlegen. Die 97er in die Nut legen und so drehen, dass die Zuleitung möglichst nah an der hinteren unteren Ecke herauskommt. Die Zuleitung in den Sammelkanal hinter der Spule und durch den Kanal unten in die Tasche, das ZC-134 (Antenne angelötet) hochkant in die Tasche. Drei einzelne Litzen für 8 V, GND und TXD durch das Loch im Boden der Tasche.
5. Die Wand von oben auf die Schwalbenschwänze der Box schieben. Von der Tasche aus durch das Loch im Füllstück ein **Loch Ø 8 in die linke Seitenwand der Box** bohren. Die Litzen hindurchfädeln und in der Box anschließen wie beim FK-134H: 8 V über die Sicherung und S1, GND, TXD über die BAT85 an GPIO 26. Das ZC-134 braucht keine zusätzlichen Kondensatoren.
6. Antennendeckel_seite eindrücken, bis er bündig ist. Öffnen: an der Kerbe hinten heraushebeln. Zum Abnehmen der Wand zuerst die Litzen in der Box abziehen und durch das Loch zurückziehen.
7. Reichweite im Aufbau messen: Testchip längs im Gang, 3 cm und 6 cm neben der Wand, auf Höhe der vorderen Spulenkante und 3 cm davor ([06](06-testplan.md)).

**Sicherheit:** Zum Gang ist die Wand geschlossen (1,7 mm vor der Antenne), innen glatt. Kein Kabel ist erreichbar: Die Antennenleitung liegt in der Wand unter dem Deckel, die Leitung zur Box geht aus der Tasche direkt durch das Füllstück. Die Wand ist vorn 37 mm länger als die rechte, ihre Vorderkante ist gerundet wie bisher. Beim ersten Test beobachten, ob die Katzen den längeren Gang annehmen und ob sie sich an die rechte Wand drücken (dann liest es schlechter, siehe oben).

## Runde Antenne in der Seitenwand (Rev. 27)

Wunsch des Entwicklers (28.11.2026): die **runde Antenne des FK-134H zum Vergleich in eine Seitenwand**, natürlich nie beide Lesemodule zugleich in Betrieb. Gefragt war die rechte Wand. Zwei Gründe sprechen dagegen, beide aus dem Modell (`python3 sim/teststation.py`, Teil 10):

- **Rechts liest sie bei euren Katzen nie.** Der Chip sitzt links im Nacken, von der rechten Spule 12–15 cm entfernt. Mit der Katze mittig im Gang und dem Chip links kommt die rechte Wand auf 0 %, auch bei 15 cm Reichweite, und die 97er gespiegelt ebenso. Erst wenn die Katze 6 cm an die rechte Wand rückt, liest sie. Man würde messen, wo die Katze steht, nicht wie gut die Antenne liest.
- **Zwei Antennen zugleich koppeln.** Auch abgeschaltet ist jede Antenne mit ihren Kondensatoren ein Schwingkreis. Über den Gang (ca. 19 cm, die Achsen fluchten) ist die Kopplung klein (k ≈ 0,011). Im ungünstigsten Fall (der abgeschaltete Kreis liegt genau auf 134 kHz und dämpft wenig) verliert die 97er gut 20 % Strom: bei 15 cm 46 / 98 % statt 56 / 100 %, bei 11 cm mit dem Chip links 61 statt 82 % (Rechnung mit dem Feldmodell und angenommenen Güten bis 60, nicht im Skript). Ob der Kreis des abgeschalteten FK-134H über seine Elektronik überhaupt geschlossen ist, ist unbekannt.

Deshalb gibt es eine **zweite linke Wand zum Tauschen**. Beide Antennen sitzen an derselben Stelle, in der Station steckt immer nur eine. Im Skript: `SEITE_ANTENNE = 'rund'` (Standard seit Rev. 27) baut `Seitenwand_links_rund` und `Antennendeckel_seite_rund`, `'97'` die Wand aus Rev. 26, `None` die alte Wand ohne Antenne. Box, rechte Wand und Sockel bleiben, die Box braucht kein zweites Loch.

![Schnitt und Draufsicht: runde Antenne in der zweiten linken Seitenwand, FK-134H in der Tasche im Füllstück](../cad/Napfstation/schnitt_flach_seite_rund.svg)

Maßstäblich aus dem Skript, gezeichnet mit `SOCKEL = 'flach'` (Nut im Sockel leer): `python3 cad/Napfstation/Napfstation.py --schnitt` schreibt `cad/Napfstation/schnitt_<SOCKEL>_seite_rund.svg`.

### Aufbau

| Teil | Maße | Bemerkung |
|---|---|---|
| Seitenwand_links_rund | 231,5 × 173 × 7 mm, hinten das Füllstück wie bisher | beginnt 56,5 mm weiter vorn als die rechte Wand, also 12,5 mm vor dem flachen Sockel, ist 23 mm höher und 1 mm dicker (nach außen, der Gang bleibt 180 mm breit). Gleiche Schwalbenschwänze. Zum Gang glatt und geschlossen (2 mm) |
| Antenne | Ø 131 senkrecht, Mitte **35 mm vor der Napfmitte, 88 mm über dem Boden** | wie die 97er (86,5 mm). Ringnut von außen Ø 124–142, 3,5 mm tief wie im runden Sockel, die Antenne liegt unten in der Nut. Vordere Kante 48 mm vor dem oberen Napfrand. `SEITE_RUND_VERSATZ`, `SEITE_RUND_MITTE_Z` |
| Zuleitung | verlässt den Ring hinten unten, Kanal 6 mm hoch (Mitte 46 mm über dem Boden) bis in die Tasche | ab dem Ring bis zu den Anschlüssen ca. 80 mm, vorhanden 110 mm. Der Ring lässt sich in der Nut beliebig drehen, den Rest der Zuleitung neben den Ring in die Nut legen |
| FK-134H | Tasche 47 × 37 × 13 mm im Füllstück, 20–57 mm über dem Boden | das Modul flach oben in der Tasche (36–56 mm), Bauteile und Trimmer zum Deckel. Darunter 16 mm für C1 (2,2 nF), Trimmer und Elko und das Loch zur Box |
| Leitung zur Box | 8 V, GND und TXD durch das Loch Ø 8 | dasselbe Loch wie bei der 97er-Wand (29 mm hinter der Vorderkante der Box, 30 mm hoch) |
| Antennendeckel_seite_rund | Ring Ø 148 / 118 mit Stücken über Kanal und Tasche, 218 × 150 × 1,5 mm | außen bündig, 14 Klemmrippen, Kerbe hinten |

Die Wand ist höher als 150 mm, weil der Deckel des Rings Ø 148 misst. In der alten Höhe läge die Antennenmitte bei höchstens 65 mm, unter dem Nacken. Dicker ist sie, weil die Ringnut 3,5 mm tief ist (Dicke des Rings noch nicht gemessen, 2,5 mm angenommen): Bei 6 mm blieben zum Gang nur 1 mm.

### Was das Modell sagt

`python3 sim/teststation.py`, Teil 10, gleiche Nackenzonen wie in Teil 3. Anteil der Nackenpositionen mit Reserve ≥ 1, jeweils **Nacken wie angenommen / Chip links im Nacken**, jede Antenne mit ihrer eigenen Freifeld-Reichweite:

| Antenne | 8 cm | 11 cm | 15 cm |
|---|---|---|---|
| rund flach (Sockel_rund) | 0 / 0 % | 1 / 0 % | 41 / 34 % |
| rund als Tor (Rev. 25) | 79 / 66 % | 96 / 90 % | 100 / 100 % |
| **rund, linke Wand (Rev. 27)** | 7 / 29 % | **24 / 88 %** | 55 / 100 % |
| rund, rechte Wand (nur zum Vergleich) | 7 / 0 % | 24 / 0 % | 55 / 0 % |
| 97er, linke Wand (Rev. 26) | 6 / 26 % | 24 / 82 % | 56 / 100 % |

- Bei gleicher Reichweite lesen beide Antennen in der Wand fast gleich. Gemessen hat das FK-134H 11 cm, die 97er bisher 15 cm (ohne Messart). Stimmt das, liegt die 97er vorn (56 / 100 % gegen 24 / 88 %). Der Vergleich an den Katzen zeigt also vor allem, wie viel die Reichweite ausmacht: **beide Reichweiten vorher messen.**
- Höher liest etwas besser (Mitte 95 mm: 91 %, dann wird die Wand 180 mm hoch), 50 mm vor der Napfmitte fast gleich (85 %), 20 mm deutlich schlechter (73 %), jeweils bei 11 cm mit dem Chip links.
- **Steht die Katze nicht mittig**, ändert sich viel. Nackenmitte 4 cm weg von der Wand: 3 %, 2 cm weg: 45 %, mittig: 88 %, 2 cm näher: 92 %, 4 cm näher: 71 % (11 cm, Chip links). Die 97er bei 11 cm ebenso (4 / 42 / 82 / 85 / 64 %).
- Das Tor liest im Modell weiter am besten. In der Wand muss die Katze aber nicht den Kopf durch einen Ring stecken.

### Tauschen

1. Deckel der Box ab, die drei Litzen der Wand in der Box abziehen und durch das Loch zurückziehen.
2. Die Wand nach oben von den Schwalbenschwänzen ziehen, die andere aufschieben.
3. Ihre Litzen durch das Loch fädeln und anstecken: 8 V über die Sicherung und S1, GND, TXD über die BAT85 an GPIO 26. Beide Module geben dasselbe Format aus, die Firmware merkt keinen Unterschied.
4. Datum und Uhrzeit des Tauschs notieren, damit sich die Besuche zuordnen lassen.
5. Für beide Wände derselbe flache Sockel mit leerer Nut. Die andere Antenne liegt weit weg, nicht in der Station.

### Drucken und Einbauen

1. `SEITE_ANTENNE = 'rund'` und `SOCKEL = 'flach'` (beides Standard seit Rev. 27). `python3 cad/Napfstation/Napfstation.py` muss „Prüfung bestanden“ melden. In Fusion ausführen (Dokument `Napfstation_seite_rund_r27`), `Seitenwand_links_rund` und `Antennendeckel_seite_rund` als STL exportieren.
2. Drucken (PETG, ohne Stützen): die Wand **flach mit der Außenseite aufs Bett**, dann liegen Vertiefung, Ringnut und Tasche unten. Über der Tasche entsteht eine Brücke von ca. 37 mm. Den Deckel flach. 231,5 × 173 mm passen auf den A1.
3. Am FK-134H C1 und Trimmer von Pin 2 nach Pin 8, den Elko mit Plus an Pin 9 und Minus an Pin 8 ([Kondensatoren einlöten](#kondensatoren-einlöten)). Die Antenne bleibt angelötet.
4. Die Wand mit der Außenseite nach oben hinlegen. Den Ring in die Nut legen und so drehen, dass die Zuleitung hinten unten am Kanal herauskommt, den Rest neben den Ring in die Nut. Das FK-134H flach oben in die Tasche, Bauteile und Trimmer nach außen, Pin 1 und 2 zum Kanal. C1, Trimmer und Elko darunter, das Modul mit einem Stück Moosgummi oder Klebeband gegen Klappern sichern. Die drei Litzen durch das Loch im Boden der Tasche.
5. Die Wand aufschieben, die Litzen anschließen. **Trimmer abgleichen:** Deckel der Wand ab, Multimeter in der 8-V-Litze in der Box, auf größten Modulstrom stellen. Dann den Deckel eindrücken. Öffnen an der Kerbe hinten.
6. Reichweite im Gang messen wie bei der 97er-Wand: Testchip längs, 3 cm und 6 cm neben der Wand, auf Höhe der vorderen Kante des Rings und 3 cm davor ([06](06-testplan.md)).

**Sicherheit:** Zum Gang ist die Wand geschlossen (2 mm vor der Antenne), innen glatt. An Pin 1, Pin 2 und C1 liegt im Betrieb hohe Wechselspannung, sie liegen in der Tasche unter dem Deckel. Kein Kabel ist erreichbar. Die Wand ragt 12,5 mm vor den Sockel, ihre Vorderkante ist gerundet wie bisher. Mit `SOCKEL = 'keil'` wäre sie 255 mm lang und passte nicht auf den A1. Der Keil wird aber nicht mehr gebraucht.

## Tor vor dem Napf (Rev. 25)

Am 27.11.2026 hat der Entwickler zwei Fotos geschickt: Der Kater frisst an der Napfstation mit der flachen runden Antenne, sein Chip wird nicht gelesen. **Nur der Kopf steckt zwischen den Seitenwänden.** Der Kater kauert davor, Nacken und linke Schulter, wo der Chip sitzt, bleiben vor den Wänden, grob geschätzt 10–15 cm über dem Boden. Bis zur flachen Antenne sind es so ca. 15 cm, sie liest aber nur 11 cm. Das Modell hatte flach ca. 1 % vorhergesagt ([06](06-testplan.md)).

Deshalb steht die runde Antenne jetzt **senkrecht als Tor direkt vor dem Napf**, ihre Achse in Laufrichtung. Die Katze steckt den Kopf durch die Öffnung, um an den Napf zu kommen. Dann liegt ihr Nacken in der Ringebene statt weit darüber, und der Chip, der längs im Nacken liegt, zeigt in Richtung der Ringachse, wo das Feld am stärksten ist. Im Skript: `SOCKEL = 'tor'` (Standard in Rev. 25 und 26), Höhe der Öffnung `TOR_MITTE_Z`.

![Schnitt und Draufsicht: runde Antenne senkrecht im Tor vor dem Napf](../cad/Napfstation/schnitt_tor.svg)

Maßstäblich aus dem Skript: `python3 cad/Napfstation/Napfstation.py --schnitt` schreibt `cad/Napfstation/schnitt_tor.svg`.

### Aufbau

| Teil | Maße | Bemerkung |
|---|---|---|
| Sockel_tor | Tor 178 × 174 × 7 mm, dahinter Sockel 118 × 178 × 8,5 mm, **ein Teil** | Das Tor steht zwischen den Seitenwänden (1 mm Luft je Seite), 3 mm vor dem oberen Napfrand, und ragt 24 mm über die Wände. Obere Ecken R 30, Umriss R 2. Zwei Knotenbleche an den Seiten (6 mm breit, 40 mm lang, 60 mm hoch) steifen es aus. Gleiche Hinterkante, Taschen und Zapfen für die Laschen der Box wie die anderen Sockel |
| Öffnung | Ø 118 mm, Mitte 95 mm über dem Boden (36–154 mm) | so weit wie die Antenne erlaubt (Antenne innen Ø 129, Ringnut innen Ø 124, Deckel innen Ø 118). Der Rand hinten ist gerundet |
| Antenne | Ø 131 in einer Ringnut von vorn (Ø 124–142, 3,5 mm tief, dahinter 2 mm) | Sie liegt unten in der Nut auf, ihre Mitte dann 89,5 mm über dem Boden und 60 mm vor der Napfmitte |
| Antennendeckel_tor | Ring Ø 148 / 118 × 1,5 mm mit Zunge bis zum Boden | bündig in der Vorderseite, 8 Klemmrippen, Kerbe links zum Heraushebeln. Die Zunge deckt den Kanal der Zuleitung ab |
| Napf | Mulde Ø 76 × 3 mm: Napfboden 5,5 mm, Napfrand 50,5 mm | wie beim flachen Sockel, nach oben herausnehmen |
| Zuleitung | verlässt den Ring unten rechts (y = −25), Kanal 6 × 3,5 mm in der Vorderseite nach unten, Kanal 6 × 4 mm unter dem Sockel zur Box | nötig ca. **188 mm**, vorhanden 110 mm: **um ca. 8–10 cm verlängern**, Trimmer danach neu abgleichen ([Antennenzuleitung](#antennenzuleitung)) |
| Box, Seitenwände, Schieber | bleiben | Die vorhandenen Seitenwände (175 mm) passen. Das Lesemodul geht bei angesetzter Box über den Sockel durch die Montageöffnung |

### Was das Modell sagt

`python3 sim/teststation.py`, Teil 8, gleiche Nackenzonen wie in Teil 3 bis 7. Mit der Freifeld-Reichweite des FK-134H selbst gerechnet (Nacken wie angenommen):

| Anordnung der runden Antenne | 8 cm | 11 cm (gemessen 27.11.2026) | 15 cm |
|---|---|---|---|
| flach unter dem Sockel (Rev. 18) | 0 % | 1 % | 41 % |
| Keil mit Napf im Ring 30° (Rev. 24) | 0 % | 4 % | 41 % |
| Ring um den Napf 30° (Rev. 20) | 4 % | 27 % | 85 % |
| Tor, Öffnung Mitte 85 mm | 71 % | 89 % | 100 % |
| **Tor, Öffnung Mitte 95 mm (Standard)** | **79 %** | **96 %** | **100 %** |
| Tor, Öffnung Mitte 105 mm | 86 % | 99 % | 100 % |

- Im Modell liest das Tor als einzige Anordnung schon mit den gemessenen 11 cm fast immer, auch mit dem Chip links im Nacken und schräg von vorn.
- Höher liest etwas besser. Die Nackenzone im Modell reicht bis 16 cm über dem Napfboden, die Öffnung nur bis 15,4 cm: Ganz oben müsste die Katze den Kopf etwas senken. Wie die Katze wirklich durch die Öffnung frisst, zeigt erst der Versuch.

### Erst testen, dann drucken

1. **Pappe mit einem Loch Ø 118 mm**, Mitte 95 mm über dem Boden, direkt vor den Napf zwischen die Seitenwände stellen. Steckt der Kater den Kopf hindurch und frisst den Napf leer? Die Barthaare streifen vielleicht am Rand, das mögen nicht alle Katzen.
2. Klappt das, die **Antenne selbst** mit Pappe senkrecht dort befestigen (Zuleitung verlängern oder das Modul vorübergehend außen daneben legen, Trimmer neu abgleichen) und lesen lassen.
3. Muss der Kater sich ducken oder kommt er nicht bis zum Napfboden: `TOR_MITTE_Z` ändern, `Sockel_tor` und `Antennendeckel_tor` neu drucken (die Zunge des Deckels ändert sich mit).

### Drucken und Einbauen

1. `SOCKEL = 'tor'`. `python3 cad/Napfstation/Napfstation.py` muss „Prüfung bestanden“ melden. In Fusion ausführen (Dokument `Napfstation_tor_r25`), `Sockel_tor` und `Antennendeckel_tor` als STL exportieren.
2. Drucken (PETG, ohne Stützen): `Sockel_tor` **auf der Vorderseite des Tors liegend**, das Tor flach auf dem Bett (Vertiefung für den Deckel unten), der Sockel steht 118 mm senkrecht nach oben, Grundfläche 178 × 174 mm, Infill 15 %. So braucht die runde Öffnung keine Stützen, die Ringnut wird überbrückt. Den Deckel flach.
3. Zuleitung am Modul ablöten (Pin 1 und 2). `Sockel_tor` auf den Rücken legen, die Antenne von vorn in die Ringnut legen und so drehen, dass die Zuleitung unten rechts (aus Sicht der Katze) in den senkrechten Kanal geht. Sie läuft unten in den Kanal unter dem Sockel und nach hinten zur Box.
4. Antennendeckel_tor eindrücken, bis er bündig ist, seine Zunge deckt den senkrechten Kanal ab. Öffnen: an der Kerbe links heraushebeln.
5. Zuleitung um ca. 8–10 cm verlängern (zwei Litzen verdrillt, die Lötstellen mit Schrumpfschlauch liegen im 4 mm tiefen Kanal unter dem Sockel), ans Lesemodul löten. Das Modul der Länge nach durch die Montageöffnung in die Box, die Zuleitung in die Kerbe des Schiebers. Den Sockel auf die Laschen der Box absenken.
6. Napf in die Mulde hinter dem Tor stellen, Seitenwände wie bisher. Trimmer im eingebauten Zustand auf größten Modulstrom abgleichen, dann die Reichweite mit dem Testchip vor dem Tor messen ([06](06-testplan.md)).

**Sicherheit:** Tor und Sockel sind ein Teil, das Tor kann sich nicht lösen und nicht auf die Katze fallen. Die Öffnung ist viel weiter als der Hals, der Kopf geht immer zurück. Umriss und Öffnung sind gerundet, die Zuleitung liegt verdeckt unter dem Deckel und dem Sockel. Beim ersten Test beobachten, ob der Kater beim Hochnehmen des Kopfs den Sockel anhebt (es hält ihn nur sein Gewicht mit dem Napf): dann den Sockel beschweren.

Der VL53L0X bleibt ausgebaut (`MIT_VL53L0X = False`). Eingebaut würde er ab 80 mm Sensorhöhe durch die Öffnung über den Napf zur Katze schauen.

## Keil mit Napf im Ring (Rev. 24)

**Nicht mehr gebraucht (28.11.2026):** Der Entwickler stellt wieder einen flachen Sockel aus einem früheren Test auf. Der Keil bleibt im Skript (`SOCKEL = 'keil'`), Standard ist seit Rev. 27 wieder `'flach'`.

Wunsch des Entwicklers (27.11.2026): **den VL53L0X erst einmal weglassen**, um sich auf das Chiplesen zu konzentrieren, und die runde Antenne **versteckt im Sockel**, Winkel bleibt (30°, einstellbar). Nach einer ersten Fassung mit dem Keil vor dem Napf (Rev. 23, siehe unten) hat er mit einem Bild aus Fusion vorgegeben: **Der Napf steht mitten im schrägen Ring auf einer flachen Ablage, und Keil und Napf sitzen zusammen zwischen den Seitenwänden.** Im Skript: `SOCKEL = 'keil'` (Standard in Rev. 23 und 24), Winkel `KEIL_NEIGUNG`, `MIT_VL53L0X = False`.

Die Firmware läuft ohne Sensor weiter („VL53L0X nicht gefunden, weiter ohne“, sie sucht ihn alle 30 s), der Schacht in der Box bleibt für später. Mit dem Keil bis an die Box sähe der Sensor ohnehin nur den Kamm.

![Schnitt und Draufsicht: runde Antenne versteckt im Keil, Napf mitten im Ring](../cad/Napfstation/schnitt_keil.svg)

Maßstäblich aus dem Skript: `python3 cad/Napfstation/Napfstation.py --schnitt` schreibt `cad/Napfstation/schnitt_keil.svg`.

### Aufbau bei 30°

| Teil | Maße | Bemerkung |
|---|---|---|
| Sockel_keil | 136 × 157 mm, Kamm 81 mm hoch | Die Schräge steigt mit 30° von vorn bis an die Box, Kamm R 5 gerundet. Gleiche Hinterkante, Taschen und Zapfen für die Laschen der Box wie die anderen Sockel. Zu den Seitenwänden je 11,5 mm |
| Antenne | Ø 131 in einer Ringnut von oben in der Schräge, Mitte 38 mm über dem Boden | Ringnut Ø 124–142 mm wie beim runden Sockel (Rev. 18), 3,5 mm tief unter dem Deckel, darunter vorn 1,6 mm. Die Antenne liegt unten in der Nut |
| Antennendeckel_keil | Ring Ø 148 / 118 × 1,5 mm | bündig in einer Vertiefung der Schräge, 8 Klemmrippen, Kerbe vorn zum Heraushebeln. Von außen sieht man nur den Deckel |
| Ablage und Napf | Ablage Ø 82 mm, 14 mm über dem Boden, Mulde Ø 76 × 3 mm: Napfboden 11 mm, Napfrand 56 mm | **mitten im Ring**, Napfmitte 11 mm vor der Ringmitte. Vorn steht die Ablage knapp über der Schräge, hinten liegt sie in einem **Napfraum** (Kegel wie der Napf, 2 mm Luft), der nach oben offen ist: Der Napf lässt sich herausheben. Zwischen Napfraum und Antennendeckel bleiben mindestens 2 mm |
| Zuleitung | verlässt den Ring hinten rechts (y = −25), Schacht 4 × 4 mm im Keil senkrecht nach unten, Kanal 6 × 4 mm unter dem Sockel zur Box | nötig ca. **125 mm**, vorhanden 110 mm: **um ca. 2–4 cm verlängern** (der Ring liegt jetzt hinten an der Box). Trimmer danach neu abgleichen |
| Seitenwände | **199 mm** lang (bisher 175), vom vorderen Ende des Keils bis 62 mm hinter die Vorderkante der Box | Keil und Napf liegen zwischen den Wänden. Neu drucken |
| Lesemodul | bei **abgenommener Box** durch die Montageöffnung | der Keil steht hinten 81 mm hoch vor der Öffnung |

Wie hoch die Ablage liegt, rechnet `keil()` aus: so tief wie möglich, ohne dass der Napfraum näher als 2 mm (`KEIL_WAND`) an Antennendeckel oder Ringnut kommt. Hinten steigt die Schräge an, deshalb muss der Napf etwas vor der Ringmitte stehen. `KEIL_NAPF_VERSATZ = None` wählt dafür 0–30 mm so, dass die Ablage am tiefsten liegt (bei 30°: 11 mm). Genau mittig (0 mm) müsste die Ablage auf 45 mm, der Napfrand auf 87 mm.

### Andere Winkel

`KEIL_NEIGUNG` ändern und das Skript laufen lassen, dann `Sockel_keil` und die Seitenwände neu drucken, der Deckel passt bei jedem Winkel. Es gehen 20–45°.

| Winkel | Sockel lang | Kamm | Napf vor der Ringmitte | Napfboden / Napfrand | Zuleitung nötig | Seitenwände | Modell bei 11 / 15 cm |
|---|---|---|---|---|---|---|---|
| 20° | 148 mm | 57 mm | 3 mm | 2 / 47 mm | 107 mm (reicht) | 210 mm | – |
| 25° | 142 mm | 69 mm | 8 mm | 2 / 47 mm | 116 mm | 205 mm | 7 / 50 % |
| **30°** | **136 mm** | **81 mm** | **11 mm** | **11 / 56 mm** | **125 mm** | **199 mm** | **4 / 41 %** |
| 35° | 129 mm | 91 mm | 15 mm | 16 / 61 mm | 134 mm | 199 mm | 2 / 38 % |
| 40° | 120 mm | 102 mm | 16 mm | 30 / 75 mm | 141 mm | 196 mm | 1 / 27 % |
| 45° | 110 mm | 111 mm | 11 mm | 64 / 109 mm | 148 mm | 186 mm | 0 / 9 % |

Je steiler, desto höher muss der Napf stehen, und desto schlechter liest es. Ab 35° steht der Napfrand vorn über den Keil hinaus.

### Was das Modell sagt

`python3 sim/teststation.py --reichweite 15`, Teil 7, gleiche Nackenzonen wie in Teil 3, 5 und 6. Mit der Freifeld-Reichweite des FK-134H selbst gerechnet (Nacken wie angenommen):

| Anordnung der runden Antenne (30°) | 11 cm (gemessen 27.11.2026) | 15 cm |
|---|---|---|
| flach unter dem Sockel (Rev. 18) | 1 % | 41 % |
| **Keil mit Napf im Ring (Rev. 24)** | **4 %** | **41 %** |
| Keil vor dem Napf (Rev. 23) | 33 % | 66 % |
| Ring um den Napf, offen (Rev. 20) | 27 % | 85 % |

- **Mit dem Napf mitten im Ring liest die Antenne im Modell kaum besser als flach.** Der Ring liegt dann unter und hinter dem Napf, der Nacken der Katze ist beim Fressen vor dem Napfrand. Beim Keil vor dem Napf (Rev. 23) lag der Ring genau dort, beim offenen Ring um den Napf (Rev. 20) lag er höher und reichte über den Napf.
- Dafür liest diese Anordnung **aus allen Richtungen fast gleich** (bei gleichem Strom: von vorn 59 %, schräg 60–61 %, von der Seite 69 %), der Keil vor dem Napf las schräg und von der Seite kaum.
- Das Modell rechnet mit einer angenommenen Nackenzone. Wie gut es wirklich liest, zeigt erst der Versuch an den Katzen. Die anderen Anordnungen sind im Skript noch da (`SOCKEL = 'ring'`) bzw. im Git-Verlauf (Rev. 23, Keil vor dem Napf).

### Drucken und Einbauen

1. `SOCKEL = 'keil'`, `KEIL_NEIGUNG = 30`, `MIT_VL53L0X = False`. `python3 cad/Napfstation/Napfstation.py` muss „Prüfung bestanden“ melden. In Fusion ausführen (Dokument `Napfstation_keil30_r24`), `Sockel_keil`, `Antennendeckel_keil`, `Seitenwand_links` und `Seitenwand_rechts` als STL exportieren.
2. Drucken (PETG, ohne Stützen): den Sockel wie modelliert, Unterseite aufs Bett. Schräge, Ringnut, Vertiefung und Napfraum zeigen nach oben, Infill 10–15 %. Den Deckel flach, im Modell liegt er schräg, im Slicer auf die große Fläche legen. Die Seitenwände wie bisher flach.
3. Zuleitung am Modul ablöten (Pin 1 und 2). Antenne von oben in die Ringnut legen, so drehen, dass die Zuleitung hinten rechts (aus Sicht der Katze) am Schacht liegt. Die Zuleitung von oben durch den Schacht fädeln und im Kanal unter dem Sockel nach hinten zur Box legen.
4. Antennendeckel_keil eindrücken, bis er bündig ist.
5. Zuleitung um ca. 2–4 cm verlängern (zwei Litzen verdrillt, Lötstellen mit Schrumpfschlauch, sie liegen im 4 mm tiefen Kanal), ans Lesemodul löten. Box abnehmen, das Modul der Länge nach durch die Montageöffnung legen, die Zuleitung in die Kerbe des Schiebers. Box hinter den Sockel stellen, den Sockel auf die Laschen absenken.
6. Napf in den Napfraum auf die Ablage stellen. Seitenwände von oben auf die Schwalbenschwänze schieben. VL53L0X abziehen (oder stecken lassen, die Firmware stört er nicht). Trimmer neu abgleichen.

### Erste Fassung: Keil vor dem Napf (Rev. 23)

Der Ring lag versteckt in einem Keil ganz vor dem Napf, die hohe Kante direkt vor dem oberen Napfrand, der Napf flach dahinter auf der alten Stelle. Bei 30°: Sockel 246 mm lang, Kamm 81 mm (30 mm über dem Napfrand), Zuleitung nötig ca. 235 mm. Im Modell 33 % bei 11 cm, 66 % bei 15 cm, aber nur von vorn. Die Seitenwände begannen erst am Kamm, der Keil lag davor. Der Entwickler wollte stattdessen Keil und Napf zusammen zwischen den Seitenwänden und den Napf im Ring (Rev. 24).

## Ring um den Napf (Rev. 20)

Wunsch des Entwicklers (27.11.2026): Mit der flach liegenden runden Antenne reicht die Reichweite nicht. Sie soll **an der Seite der Elektronikbox angehoben** werden (30–45°), weil die Katze beim Fressen den Kopf senkt und ihre Schulter dann in diese Richtung zeigt. **Der Napf bleibt flach**, der Winkel soll zum Ausprobieren einstellbar sein, Start 30°.

Unter den Napf passt der gekippte Ring nicht: Bei 30° steigt er auf 65 mm. Als Keil ganz vor dem Napf stünde dort ein 80–110 mm hoher Kamm, den der VL53L0X sieht, und die Zuleitung bräuchte 12–15 cm mehr. Deshalb liegt der Ring **um den Napf**: vorn (Katze) tief, an der Box hoch, der Napf steht flach in seiner Mulde und ragt durch die Ringöffnung. So hat es der Entwickler gewählt (27.11.2026). Im Skript: `SOCKEL = 'ring'` (seit Rev. 20 Standard), Winkel `RING_NEIGUNG`.

![Schnitt und Draufsicht: runde Antenne schräg um den Napf](../cad/Napfstation/schnitt_ring.svg)

Maßstäblich aus dem Skript: `python3 cad/Napfstation/Napfstation.py --schnitt` schreibt `cad/Napfstation/schnitt_ring.svg`.

### Aufbau bei 30°

| Teil | Maße | Bemerkung |
|---|---|---|
| Sockel_ring | 158 × 171 × 8,5 mm, vorn halbrund (R 86), Stützen bis 51 mm hoch | Napfmulde Ø 76 wie beim flachen Sockel, Napfboden 5,5 mm. Gleiche Hinterkante, Taschen und Zapfen für die Laschen der Box. Zu den Seitenwänden bleiben je 4,5 mm |
| Antennentraeger | Ring Ø 153 / 113 × 7 mm, zwei Ohren bis 84 mm neben der Mitte | Ringnut Ø 124–142 mm und Vertiefung für den Deckel von unten wie beim runden Sockel (Rev. 18), darüber 2 mm. In jedem Ohr ein Sackloch Ø 5,2 von unten. **Hängt nicht vom Winkel ab** |
| Antennendeckel_ring | Ring Ø 148 / 118 × 1,5 mm | 8 Klemmrippen wie beim runden Deckel, Loch Ø 5 für die Zuleitung. Kerbe vorn im Träger zum Heraushebeln |
| Antenne | 30°, Mitte 13 mm vor der Napfmitte und 50 mm über dem Boden | liegt auf dem Deckel in der Ringnut. Der Träger reicht von 9,5 bis 92 mm über dem Boden, hinten bis 1 mm vor die Box |
| Stützen | links und rechts 12 × 10,5 mm, 44–51 mm hoch, oben ein Stift Ø 5 × 4,5 mm senkrecht zum Träger; vorn 10 × 10 mm, 15–20 mm hoch | Der Träger steckt mit den Ohren auf den Stiften (klemmen leicht, `STIFT_SPIEL` 0,2) und liegt vorn auf. Durch die vordere Stütze geht die Zuleitung (Durchgang 4 × 4 mm) |
| Zuleitung | verlässt den Ring vorn rechts (y = −25), geht durch Deckel und vordere Stütze nach unten und im Kanal 6 × 4 mm unter dem Sockel zur Box | nötig ca. **183 mm**, vorhanden 110 mm: **um ca. 12 cm verlängern**, dann reicht sie für jeden Winkel von 20 bis 45° ([Antennenzuleitung](#antennenzuleitung)). Der Kanal ist 4 mm tief, damit die Lötstellen hineinpassen |
| Napf | flach in der Mulde, mindestens 3,9 mm Luft zum Träger | Hinten liegt der Träger über dem Napf: bis 47 mm vor den hinteren Rand, an den Seiten 9 mm über dem Rand, in der Mitte höher. Zum Herausnehmen den Träger abziehen |
| VL53L0X | beide Distanzstücke, Sensormitte 100 mm | schaut über den Träger hinweg. Ab 35° schaut er auf 80 mm durch die Ringöffnung |

### Andere Winkel

`RING_NEIGUNG` ändern und das Skript laufen lassen, dann **nur `Sockel_ring` neu drucken**: Träger und Deckel passen bei jedem Winkel. `ring()` sucht für jeden Winkel die Lage des Trägers: so tief wie möglich, dann so weit hinten wie möglich, mit mindestens 3 mm Luft zum Napf, 1 mm über dem Sockel und 1 mm vor der Box. Der VL53L0X muss auf mindestens einer Höhe frei über Napf und Träger sehen. Hinten darf der Träger höchstens 50 mm über die Napföffnung ragen und muss dort mindestens 8 mm über dem Rand liegen (`RING_UEBER_NAPF`, `RING_LUFT_RAND`, Annahmen für Kopf und Schnurrhaare der Katze). Flacher als 20° läge er sonst 3–5 mm über dem Rand quer über drei Viertel des Napfs. **Es gehen 20–45°**, für 15° und 50° meldet die Prüfung einen Fehler.

| Winkel | Träger oben | Mitte vor der Napfmitte / über dem Boden | Seitenstützen | hinten über dem Napf: wie weit / wie hoch über dem Rand | VL53L0X | Zuleitung nötig | Sockel lang | Modell bei 15 / 11 cm |
|---|---|---|---|---|---|---|---|---|
| 20° | 83 mm | 18 / 53 mm | 48–53 mm | 50 / 8 mm | 90 oder 100 mm | 205 mm | 164 mm | 91 / 36 % |
| 25° | 88 mm | 16 / 51 mm | 46–52 mm | 49 / 8 mm | 100 mm | 194 mm | 162 mm | 87 / 32 % |
| **30°** | **92 mm** | **13 / 50 mm** | **44–51 mm** | **47 / 9 mm** | **100 mm** | **183 mm** | **158 mm** | **85 / 27 %** |
| 35° | 104 mm | 10 / 57 mm | 50–59 mm | 45 / 18 mm | 80 mm | 178 mm | 155 mm | 88 / 31 % |
| 40° | 113 mm | 6 / 61 mm | 54–63 mm | 43 / 26 mm | 80 mm | 171 mm | 151 mm | 88 / 31 % |
| 45° | 123 mm | 10 / 66 mm | 58–69 mm | 48 / 30 mm | 80 oder 90 mm | 172 mm | 154 mm | 94 / 38 % |

Ab 35° liegt der Träger an der Box höher als der Sensor, der VL53L0X schaut dann durch die Ringöffnung über den Napf. Bei 35° lässt sich der Napf auch schräg nach vorn oben durch die Ringöffnung herausziehen (3,4 mm Luft), sonst den Träger abziehen. Mit 12 cm Verlängerung (zusammen ca. 230 mm) reicht die Zuleitung für jeden dieser Winkel, nötig sind höchstens ca. 205 mm.

### Was das Modell zum Ring um den Napf sagt

`python3 sim/teststation.py --reichweite 15`, Teil 6, gleiche Nackenzonen wie in Teil 3 und 5. Bei gleichem Strom wie die 97er:

| Antenne | wie angenommen | 3 cm weiter vorn | 3 cm höher | 3 cm tiefer | Chip links |
|---|---|---|---|---|---|
| Ø 131 flach unter dem Sockel (Rev. 18) | 53 % | 44 % | 17 % | 91 % | 47 % |
| **Ø 131 um den Napf, 30°** | **96 %** | **73 %** | **63 %** | **100 %** | **91 %** |
| Ø 131 um den Napf, 45° | 99 % | 82 % | 77 % | 100 % | 97 % |

Mit der Freifeld-Reichweite des FK-134H selbst gerechnet (Anteil, Nacken wie angenommen):

| Freifeld-Reichweite | 4 cm | 8 cm | 11 cm (Händler) | 15 cm |
|---|---|---|---|---|
| flach (Rev. 18) | 0 % | 0 % | 1 % | 41 % |
| um den Napf, 30° | 0 % | 4 % | 27 % | 85 % |
| um den Napf, 45° | 0 % | 8 % | 38 % | 94 % |

- **Der Ring um den Napf liest im Modell deutlich besser als flach**, bei jedem Winkel von 20 bis 45° ähnlich gut. Seine Mitte liegt ca. 50 mm höher als flach, also näher am Nacken, und er zeigt schräg nach vorn oben zur Katze.
- Beim ersten Test (ca. 4 cm) las keine Lage. **Seit 27.11.2026 liest das FK-134H ca. 11 cm** ([06](06-testplan.md)): damit liest der Ring um den Napf (30°) im Modell 27 %, flach 1 %. Der [Keil vor dem Napf](#keil-mit-napf-im-ring-rev-24) (Rev. 23) liest bei 30° 33 %.
- Frisst die Katze schräg (30°): 93 % (flach 49 %), mit Chip links je nach Seite 79–95 % (flach 27–55 %). Von der Seite 72 %, die Seitenwände verhindern das aber.

### Drucken und Einbauen

1. `SOCKEL = 'ring'`, `RING_NEIGUNG = 30`. `python3 cad/Napfstation/Napfstation.py` muss „Prüfung bestanden“ melden. In Fusion ausführen (Dokument `Napfstation_ring30_r21`, Rev. 20 nicht drucken: Ihr Sockel ragte hinten in die Box), `Sockel_ring` muss 158 mm lang sein, `Sockel_ring`, `Antennentraeger` und `Antennendeckel_ring` als STL exportieren.
2. Drucken (PETG, ohne Stützen): den Sockel wie modelliert, Unterseite aufs Bett. Die Stützen stehen senkrecht, die Stifte sind nur um den Winkel geneigt. Den Träger mit der glatten Oberseite aufs Bett, Ringnut, Vertiefung und Sacklöcher oben. Den Deckel flach. Träger und Deckel liegen im Modell schräg, im Slicer auf die große Fläche legen.
3. Zuleitung am Modul ablöten (Pin 1 und 2) und um ca. 12 cm verlängern: zwei Litzen verdrillt, Lötstellen mit Schrumpfschlauch ([Antennenzuleitung](#antennenzuleitung)).
4. Antenne einlegen: Träger mit der Oberseite nach unten hinlegen, den Ring in die Ringnut legen und so drehen, dass die Zuleitung vorn rechts (aus Sicht der Katze) herauskommt. Zuleitung durch das Loch im Deckel fädeln, Deckel eindrücken, bis er bündig ist.
5. Zuleitung von oben durch die vordere Stütze und den Sockel in den Kanal fädeln. Den Träger mit den Ohren auf die Stifte drücken, bis er auf allen drei Stützen aufliegt. Zuleitung im Kanal nach hinten, ans Lesemodul löten, ca. 3 cm Reserve in der Box lassen. Dann lässt sich der Träger zum Herausnehmen des Napfs abziehen und nach vorn klappen. Das Modul der Länge nach durch die Montageöffnung in die Box legen, die Zuleitung in die Kerbe des Schiebers.
6. Napf einsetzen (Träger abgezogen), Träger wieder aufstecken. VL53L0X mit beiden Distanzstücken (100 mm). **Trimmer neu abgleichen**: Die Antenne liegt anders, die Zuleitung ist länger.
7. Stifte zu stramm: `STIFT_SPIEL` von 0,2 auf 0,3. Hält der Träger nicht: auf 0,1.

Wie bei den anderen Sockeln ist kein Kabel erreichbar: Die Zuleitung läuft im Deckel, in der Stütze und im Kanal unter dem Sockel. Der Träger hat oben gerundete Kanten, die Ohren runde Ecken.

**An den Katzen beobachten:** Fressen sie unter dem Träger, der hinten über dem Napf liegt? Stoßen sie beim Auslecken an? Ist das ein Problem, einen steileren Winkel probieren: Dort liegt der Träger höher über dem Rand (35°: 18 mm, 45°: 30 mm).

## Geneigter Sockel (Rev. 15)

Wunsch des Entwicklers (26.11.2026): dieselbe Antenne geneigt, und **nur der Sockel wird neu gedruckt**. Box, Seitenwände, Schieber, Distanzstücke, Napf, Antenne und Lesemodul bleiben, der Antennendeckel wird nicht gebraucht. Im Skript baut `SOCKEL = 'geneigt'` den `Sockel_geneigt` (Winkel `NEIGUNG`, 25°), `SOCKEL = 'flach'` den flachen Sockel. Bis Rev. 15 wählte `NEIGUNG` selbst den Sockel. **Offen (26.11.2026):** Der Entwickler wollte die hohe Kante eigentlich weg von der Katze. Mit der vorhandenen Box passen so unter dem Napf nur ca. 12°, im Modell liest das schlechter als flach (21–45 % je nach Nackenhöhe). Gut läse diese Richtung nur als Keil ganz vor dem Napf (30°: ca. 50 %), dafür müsste die Zuleitung ca. 11 cm länger sein und vor dem Napf stünde ein ca. 55 mm hoher Keil. Noch nicht entschieden, zuerst kommt die runde Antenne. **27.11.2026:** Für die runde Antenne entschieden: hohe Kante an der Box, Napf flach, der Ring liegt um den Napf ([Ring um den Napf](#ring-um-den-napf-rev-20)).

![Schnitt durch den geneigten Sockel](../cad/Napfstation/schnitt_geneigt.svg)

Der Schnitt ist maßstäblich und kommt aus dem Skript: mit `SOCKEL = 'geneigt'` schreibt `python3 cad/Napfstation/Napfstation.py --schnitt` die Datei `cad/Napfstation/schnitt_geneigt.svg` (seit Rev. 16 mit Draufsicht).

### Warum 25° und ein höherer Napf

Die vorhandene Box setzt drei Grenzen:

1. **Zuleitung (100 mm, am Lesemodul angelötet):** Die untere Kante der Spule muss nahe an der Box bleiben. Mit dem flachen Sockel sind es ca. 91 mm. Vor dem Napf (wie die verworfenen Keile der Teststation, im Modell die beste Lage) bräuchte die Spule ca. 140–160 mm Zuleitung. Sie muss also unter dem Napf durch und steigt zur Katze hin an.
2. **Napfhöhe und VL53L0X:** Der Napf steht über der ansteigenden Spule. Der Sensor kommt im Schacht höchstens auf 100 mm (beide Distanzstücke), dort geht sein Sichtfeld noch über den Napf, solange der Napfboden höchstens ca. 27 mm hoch steht. Gewählt: **20 mm höher** als auf dem flachen Sockel (Napfboden 25,5 mm). Der Sensor sitzt dann 20 mm höher als bisher (100 statt 80 mm), mit derselben Luft über dem Napfrand (3,8 mm).
3. **Neigung:** Mit der Mitte wie beim flachen Sockel 40 mm vor der Napfmitte passen damit **25°**: Unter der Vorderkante der Mulde bleiben 2,0 mm Material über dem Schlitz. 30° passt nicht mehr unter den Napf. 45° wie in der Teststation ginge nur mit einer neuen Box (Sensor höher) oder einer längeren Zuleitung.

Die hohe Kante liegt **vorn zur Katze**, die untere Kante hinten auf dem Boden. Andersherum käme die Zuleitung oben unter dem Napf heraus und reichte nicht, und der Napf müsste noch höher stehen.

### Aufbau

| Teil | Maße | Bemerkung |
|---|---|---|
| Sockel_geneigt | 148 × 130 mm, vorn 48 mm hoch (Nase), hinten 28,5 mm | gleiche Hinterkante und gleiche Taschen mit Zapfen für die Laschen der Box wie der flache Sockel, die Box steht genauso zum Napf. Von der Nase fällt die Oberseite parallel zur Antenne zum Napf hin ab, ab 43 mm vor der Napfmitte ist sie flach. Zum Napf (er wird oben breiter) bleiben mindestens 4,9 mm. Oberkanten gerundet (R 1,5), senkrechte Ecken R 6 |
| Antenne | 25° geneigt, **hohe Kante vorn** 44 mm hoch, untere Kante hinten auf dem Boden, 5 mm hinter der Napfmitte. Mitte waagerecht 40 mm vor der Napfmitte wie beim flachen Sockel, 22 mm hoch | liegt im Schrägschlitz auf der unteren Schräge und steht mit der unteren Kante auf dem Boden |
| Schrägschlitz | 3,0 mm (Spule 1,8 + 1,2 mm Luft), 103 mm breit (1,5 mm Spiel je Seite), vorn 1,5 mm Spiel, **unten offen** (7 mm breiter Schlitz im Boden) | darüber überall mindestens 2,4 mm Material, unter der Vorderkante der Mulde 2,0 mm, vor dem Schlitzende 6 mm. Reichlich Spiel wie bei der Nut des flachen Sockels (Rev. 14), in der Falle füllt später Silikon die Lücke |
| Napfmulde | Ø 76, 3 mm tief, Napfboden **25,5 mm** über dem Boden | 20 mm höher als beim flachen Sockel, Napfrand bei 70,5 mm |
| Zuleitung | Sammelkanal hinter der unteren Kante (9 mm breit, 3 mm hoch, über die ganze Breite), Kanal 6 × 3 mm bei y = −25 zur Box | nötig ca. **96 von 100 mm** (flacher Sockel ca. 91 mm, reichte ohne Zug), also knapper. Das Modul in der Box ganz nach vorn legen |
| VL53L0X | **beide Distanzstücke, Sensormitte 100 mm** | bei 70, 80 und 90 mm sähe er den höheren Napfrand. Die Nase vorn bleibt 17 mm unter dem Sichtfeld |
| Lesemodul | durch die Montageöffnung **bei abgenommener Box** | der Sockel ist hinten 28,5 mm hoch und steht vor der Öffnung (bis 23,5 mm), über den Sockel geht es nicht mehr |

### Was das Modell zum geneigten Sockel sagt

`python3 sim/teststation.py --reichweite 15`, Teil 4. Anteil der Nackenpositionen mit Feldreserve ≥ 1 wie in Teil 3. Offen ist, wie die Katze am höheren Napf steht: Steigt ihr Nacken mit dem Napf um 20 mm, oder bleibt er auf gleicher Höhe über dem Boden? Die Teststation nimmt für ihren 8 cm hohen Napf an, dass er fast unten bleibt.

| Antenne | wie angenommen | 3 cm weiter vorn | 3 cm höher | 3 cm tiefer | Chip links |
|---|---|---|---|---|---|
| flach (gebaut, Napfboden 5,5 mm) | 41 % | 27 % | 7 % | 78 % | 32 % |
| geneigt 25°, Nacken steigt mit dem Napf | 44 % | 25 % | 8 % | 79 % | 34 % |
| geneigt 25°, Nacken bleibt über dem Boden | **67 %** | 42 % | 31 % | 97 % | 59 % |
| zum Vergleich: flach, Napf 20 mm höher, Nacken steigt mit | 17 % | 10 % | 0 % | 52 % | 8 % |

- **Steigt der Nacken mit**, bringt die Neigung kaum etwas (44 statt 41 %). Sie gleicht dann gerade aus, dass der Nacken 20 mm weiter von der Antenne weg ist; flach mit höherem Napf wären es nur 17 %.
- **Bleibt der Nacken unten**, liest die geneigte Antenne deutlich besser (67 %): Vor ihrer hohen Kante steht das Feld schräg und damit mehr längs zum Chip.
- Andere Winkel an derselben Stelle (steigt mit / bleibt): 15° 33 / 56 %, 20° 37 / 62 %, 25° 44 / 67 %, 30° 46 / 72 %, aber 30° passt nicht unter den Napf.
- Frisst die Katze 30° schräg: 39 % (steigt mit) bzw. 62 % (bleibt), flach 36 %. Mit Chip links je nach Seite 19–40 % bzw. 42–64 %, flach 11–43 %.

Die Messung an den Katzen entscheidet. Damit sie die beiden Annahmen trennt, lohnt ein **Kontrollversuch**: der flache Sockel mit einer 20 mm hohen Unterlage unter dem Napf (Sensor dann ebenfalls bei 100 mm). Fällt die Lesequote dort stark (Modell 17 %), steigt der Nacken mit dem Napf.

### Drucken und Einbauen

1. `SOCKEL = 'geneigt'` setzen, `python3 cad/Napfstation/Napfstation.py` muss „Prüfung bestanden“ melden. In Fusion ausführen (Dokument `Napfstation_geneigt_r16`), nur `Sockel_geneigt` als STL exportieren.
2. **Auf der Seite drucken:** eine der zwei Seitenflächen (148 × 48 mm) aufs Bett, das Teil ist dann 130 mm hoch. So steht der Schrägschlitz senkrecht und braucht keine Stützen. Liegend wäre seine Decke ein Überhang von 65° über 10 × 10 cm, der nicht druckbar ist. Mulde, Taschen, Zapfen und Kanäle sind auf der Seite nur kurze Überhänge (höchstens 3,2 mm). PETG, Brim 5 mm, Infill 15 %.
3. **Antenne einsetzen:** Sockel auf die Seite legen. Die Spule so drehen, dass die Zuleitung an der unteren Kante rechts liegt (aus Sicht der Katze, dort beginnt der Kanal), und von der Unterseite her in den Schlitz schieben, bis sie vorn anstößt. Sockel aufstellen: Die Spule rutscht zurück, bis ihre untere Kante auf dem Boden steht. Zuleitung in den Sammelkanal und durch den Kanal nach hinten legen. Ein Streifen Klebeband quer über den Schlitz im Boden hält die Spule, wenn der Sockel angehoben wird.
4. **Lesemodul:** Box abnehmen, Deckel ab, Schieber heraus. Das Modul auf Höhe des Bodens flach durch die Montageöffnung schieben und ganz nach vorn legen (die Zuleitung ist knapp), Zuleitung in den Durchlass, Schieber einstecken.
5. Box hinter den Sockel stellen, den Sockel hinten anheben und auf die Laschen absenken (Zapfen in die Löcher), dabei die Zuleitung nicht einklemmen.
6. VL53L0X mit beiden Distanzstücken (Sensormitte 100 mm). Seitenwände wie bisher.
7. Zurück zum flachen Sockel: Antenne umsetzen, Antennendeckel einsetzen, Distanzstücke heraus (80 mm), im Skript `SOCKEL = 'flach'`.

Wie beim flachen Sockel ist kein Kabel erreichbar: Spule und Zuleitung liegen im Sockel, der Schlitz im Boden liegt unter dem Sockel.

## Drucken und Zusammenbauen

1. Vor dem Druck: Platzhalter der Elektronik mit den echten Teilen vergleichen. Werte im Skript ändern, `python3 cad/Napfstation/Napfstation.py` muss „Prüfung bestanden“ melden.
2. **Passprobe** drucken und die Spiele einstellen, bevor die große Box läuft ([Passprobe](#passprobe)).
3. In Fusion ausführen, Körper ohne `REF_` als STL exportieren.
4. Drucken in PETG, ohne Stützen: Sockel, Box und Antennendeckel wie modelliert (Unterseite aufs Bett), Deckel der Box mit dem Kragen nach oben, Distanzstücke und Schieber flach. Seitenwände flach mit der Außenseite aufs Bett (das Füllstück steht oben), Infill 10–15 %.
5. Antenne von unten in die Nut legen, so drehen, dass die Zuleitung hinten rechts liegt, wo der Kanal beginnt (y = −25). Zuleitung durch den Kanal zur Box, sie reicht mit diesem Napf ohne Verlängerung ([Antennenzuleitung](#antennenzuleitung)). Das Lesemodul ist schon angelötet und hängt dabei an der Zuleitung, hinter dem Sockel ragen ca. 55 mm heraus. Antenne und Zuleitung müssen ohne Druck ganz in Nut und Kanälen liegen. Das Spiel ist gewollt (Rev. 14: 1,5 mm je Seite, 1 mm Luft): Die Antenne liegt dann lose auf dem Deckel, in der Falle füllt später Silikon die Lücke.
6. **Antennendeckel** von unten eindrücken, bis er bündig ist. Geht er nicht ganz hinein, liegt Antenne oder Zuleitung nicht ganz in der Nut (so am 25.11.2026 mit Rev. 13, deshalb Rev. 14). Zum Öffnen an der Kerbe vorn mit einem Schraubendreher heraushebeln. Klemmt er zu stark oder hält er nicht, `ANT_DECKEL_PRESS` (Start 0,15 mm) ändern und nur den Deckel neu drucken.
7. Box hinter den Sockel stellen, Deckel ab, Schieber heraus. Das Lesemodul auf den Sockel legen und den Sockel auf die Laschen absenken (die Zapfen greifen in die Löcher). Die Zuleitung läuft dabei hinten in die Montageöffnung und von dort über den Sockel zum Modul, nicht zwischen Sockel und Box einklemmen.
8. **Akkuplatte** (Box ab Rev. 19): hochkant an die Rückwand auf die zwei Stützen stellen, von außen M6 × 10 mit Scheibe durch das Loch in ihr Gewinde, handfest. Kabel nach unten oder zur Seite führen ([Akkuplatte an der Rückwand](#akkuplatte-an-der-rückwand-rev-19)).
9. **Lesemodul einsetzen** (Antenne angelötet): Napf heraus. Das Modul flach, Bauteile oben, auf dem Sockel hinter der Mulde nach hinten durch die **Montageöffnung** in die Box schieben und von oben auf den Boden legen. Die Zuleitung unten in den Durchlass legen (die tiefe Aussparung am Rand der Öffnung zur Mitte hin). Dann den **Schieber** von oben in die zwei Führungen stecken und absenken, bis er auf dem Boden steht: Die Kerbe unten sitzt über der Zuleitung, sie wird nicht gequetscht. Herausnehmen: Deckel ab, Schieber am Griffloch hochziehen, Modul über den Sockel herausziehen. Die Box bleibt dabei am Sockel; mit abgenommener Box geht es auch auf Höhe des Bodens.
10. **Seitenwände** von oben auf die Schwalbenschwänze der Box schieben, bis sie auf dem Boden stehen. Zu stramm: `SCHWALBE_SPIEL` (Start 0,2 mm je Flanke) erhöhen und die Wand neu drucken.
11. Stiftleiste an den VL53L0X löten (Stifte nach hinten, siehe [VL53L0X](#vl53l0x)), Dupont-Kabel aufstecken, Platine von oben in den Schacht schieben, bei Bedarf Distanzstücke darunter.
12. Deckel aufsetzen. Sein Kragen hält den Schieber unten. Box ab Rev. 22: vorher die vier Einschmelzgewinde M3 in die Dome einsetzen, den Deckel mit 4 × M3 × 10 festschrauben ([Deckel verschrauben](#deckel-verschrauben-rev-22)).

### Passprobe

Kleine Ausschnitte mit genau den Maßen der Station, damit die Spiele stimmen, bevor die Box (Rev. 13: 91 × 130 × 114 mm) gedruckt wird. Im Skript `PASSPROBE = True` setzen und in Fusion ausführen: Es entsteht ein eigenes Dokument `Napfstation_Passprobe_r11` mit 9 Teilen, zusammen ca. 197 × 100 mm, eine Druckplatte. `python3 cad/Napfstation/Napfstation.py --passprobe` prüft sie ohne Fusion.

Drucken wie die Station: PETG, Schichthöhe 0,2 mm (die Schieberstreifen sind 9, 10 und 11 Schichten dick), ohne Stützen, alle Teile wie modelliert. Nur `Probe_Schwalbe_Wand` im Slicer wie die Seitenwand mit der Außenseite aufs Bett legen.

| Teil | prüft | so soll es sein | sonst im Skript |
|---|---|---|---|
| `Probe_Fuehrung` und drei `Probe_Schieber` (Kerben 1 / 2 / 3 = 1,8 / 2,0 / 2,2 mm) | Schieber in den Führungen, Schlitz 2,4 mm (erste Probe 25.11.2026 mit 2,5 mm: der 2,0er wackelte leicht) | der Streifen mit 2 Kerben (echte Dicke) lässt sich von oben leicht einschieben und klappert nicht | klemmt er: `SCHIEBER_SPIEL` um 0,2 erhöhen. Wackelt er: um 0,1 senken, aber nur, wenn der 2,2er noch leicht geht. Zu viel Luft in der Breite: `SCHIEBER_SPIEL_Y` |
| `Probe_Sensorschacht` | Schacht des VL53L0X mit Fenster, Anschlag 3 mm über dem Boden | die echte HW-843 mit angelöteter Stiftleiste gleitet ohne Kraft bis zum Anschlag, die Lötstellen vorn hängen nicht, der Sensorbaustein liegt frei im Fenster, die Dupont-Stecker passen hinten zwischen die Schienen | Breite: `SENSOR_SPIEL` (0,25 je Seite), Dicke: `SENSOR_SCHLITZ_SPIEL` (0,4) |
| `Probe_Schwalbe_Box` und `Probe_Schwalbe_Wand` | Schwalbenschwanz zwischen Box und Seitenwand | das Wandstück lässt sich von oben mit leichtem Druck aufschieben und wackelt nicht | zu stramm: `SCHWALBE_SPIEL` (0,2 je Flanke) erhöhen, wackelt: senken |
| `Probe_Vertiefung` und `Probe_Antennendeckel` | Klemmrippen des Antennendeckels, Kerbe zum Heraushebeln | der Deckel lässt sich mit dem Daumen bündig eindrücken, hält kopfüber und lässt sich an der Kerbe mit einem Schraubendreher heraushebeln | zu stramm: `ANT_DECKEL_PRESS` von 0,15 auf 0,1, hält nicht: auf 0,2 |

Danach die Ergebnisse in [06](06-testplan.md#napfstation-passprobe) eintragen, die Werte im Skript ändern, `PASSPROBE = False` setzen und die Station erzeugen. Die Probe ist kürzer als die echten Teile: Der 108 mm lange Schieber kann sich beim Druck etwas verziehen, im Zweifel lieber 0,1 mm mehr Spiel.

### Antennenzuleitung

Die Zuleitung der 97er-Antenne ist 100 mm lang (Angabe 24.11.2026). Vom hinteren Rand der Antenne durch den Kanal und den Durchlass bis zu den Anschlüssen im Lesemodul sind es mit dem Napf Ø 105 ca. 91 mm (davon 35 mm im Modul und als Reserve, geschätzt). **Sie reicht also ohne Verlängerung**, mit wenig Luft, beim Zusammenbau bestätigt (26.11.2026: ohne Zug): Die Antenne so drehen, dass die Zuleitung hinten rechts herauskommt, und das Lesemodul vorn in der Box neben den Durchlass legen. Die Antenne ist schon angelötet, das Modul kommt durch die Montageöffnung in die Box ([Drucken und Zusammenbauen](#drucken-und-zusammenbauen), Schritt 9).

Mit dem ersten Napf (oben Ø 160) wären es ca. 160 mm gewesen.

**Ring um den Napf (Rev. 20):** Die runde Antenne hat 110 mm Zuleitung. Aus dem schrägen Ring durch die vordere Stütze und den Kanal unter dem Sockel sind es bei 30° ca. 183 mm, bei 20–45° höchstens ca. 205 mm. Sie muss also verlängert werden, am besten um ca. 12 cm, dann reicht sie für jeden Winkel. Die Lötstellen liegen im Kanal unter dem Sockel (4 mm tief). Danach den Trimmer neu abgleichen.

**Antenne in der Seitenwand (Rev. 26):** Das ZC-134 steckt in einer Tasche im Füllstück der linken Wand. Ab der hinteren unteren Ecke der Spule durch den Kanal bis zu den Anschlüssen im Modul sind es ca. 80 mm, dazu der Weg vom Ausgang der Zuleitung bis zu dieser Ecke. Die 100 mm reichen, wenn die Zuleitung höchstens ca. 2 cm von der Ecke entfernt herauskommt, sonst um 2–3 cm verlängern.

**Runde Antenne in der Seitenwand (Rev. 27):** Das FK-134H liegt in der Tasche im Füllstück der zweiten linken Wand. Vom Ring durch den Kanal bis zu den Anschlüssen sind es ca. 80 mm, die 110 mm reichen ohne Verlängerung. Den Rest neben den Ring in die Nut legen.

Falls verlängert werden muss:

- Zwei Litzen (z. B. 0,25 mm²) **verdrillen**, anlöten, jede Lötstelle mit Schrumpfschlauch isolieren. Hat die Zuleitung einen Stecker, geht auch ein kurzes Verlängerungskabel mit Buchse.
- Elektrisch unkritisch: 10 cm verdrillte Leitung bringen nur wenige pF. Bei ca. 580 µH (Annahme, Induktivität ungemessen) gehören ca. 2,4 nF zum Schwingkreis, die Resonanz verschiebt sich damit um weniger als 0,5 %.
- Danach die Freifeld-Reichweite einmal messen ([06](06-testplan.md)), dann ist sie die Bezugsgröße für die Station.
- Das Lesemodul näher an die Antenne zu setzen geht schlecht: Unter dem 8,5 mm dicken Sockel ist kein Platz. Daneben läge es im Feld der Antenne (seine Platine verstimmt sie) und in Reichweite der Katze.

**Napfgröße und Zuleitung:** Je schmaler der Napf oben, desto weniger weit muss die Antenne nach vorn und desto näher steht die Box. Gerechnet mit `masse()` aus dem Skript und dem Modell aus `sim/teststation.py` (Napf 40 mm hoch, Reichweite 15 cm, jeweils der beste Versatz; neu gerechnet mit Rev. 14):

| Napf oben / unten | Antenne vor der Napfmitte | von vorn / Chip links | Zuleitung nötig | Sockel | Seitenwand | Sensor ab |
|---|---|---|---|---|---|---|
| Ø 80 / 70 | 30 mm | 41 / 32 % | 73 mm | 139 mm | 155 mm | 70 mm |
| Ø 90 / 75 | 40 mm | 40 / 33 % | 84 mm | 150 mm | 160 mm | 70 mm |
| **Ø 100 / 80** | 40 mm | 41 / 32 % | **88 mm** | 154 mm | 170 mm | 80 mm |
| Ø 110 / 85 | 50 mm | 40 / 33 % | 103 mm | 169 mm | 180 mm | 80 mm |
| Ø 120 / 90 | 50 mm | 41 / 32 % | 108 mm | 174 mm | 190 mm | 80 mm |
| **Ø 105 / 75, 45 hoch (gewählt)** | 40 mm | 41 / 32 % | **91 mm** | 157 mm | 175 mm | 80 mm |
| Ø 160 / 100 (erster Napf) | 70–80 mm | 40–41 / 32 % | 148–158 mm | 214–224 mm | 230 mm | 90 mm |

Bis Ø 100 oben reichen die 100 mm (die 35 mm im Modul und als Reserve sind geschätzt). Die Lesequote ändert sich im Modell nicht, weil die Antenne mit dem Nacken nach vorn oder hinten wandert. Für einen anderen Napf `NAPF_FUSS_D`, `NAPF_OBEN_D`, `NAPF_H` und `ANTENNE_VERSATZ` im Skript ändern.

## Messablauf (Vorschlag)

1. **Leer:** USB-Konsole, `tof roh`, 10 min ohne Katze (oder das Diagramm in der App, Tab *Live*). Streuung und Anteil `--` (nichts im Sichtfeld) notieren. Steht die Station vor einer Wand, misst er die Wand.
2. **Mit Hand oder Stofftier** vor und über dem Napf in 3–15 cm: ab welcher Entfernung zuverlässig? Daraus die Schwelle für „Katze am Napf“, mit `tof <mm>` oder in der App (Tab *Live*) einstellen.
3. **Höhe:** dasselbe mit 80, 90 und 100 mm Sensorhöhe (dort geht das Sichtfeld über den Napf hinweg, bei 80 mm knapp). Mit 70 mm zum Vergleich: Misst der Sensor ohne Katze dauernd den Napfrand?
4. **Störung:** Reichweite des Lesemoduls mit und ohne angeschlossenen VL53L0X messen (I²C-Leitungen nahe der Antenne).
5. **Katzen:** Sensorbesuche auswerten (App, Tab *Auswertung*, oder `tofverlauf`). Wie viele haben keine Nummer, also eine Katze am Napf ohne Lesung? Dabei beobachten, aus welcher Richtung die Katzen fressen ([von der Seite](#katze-frisst-von-der-seite) liest die versetzte Antenne schlechter).
6. **Mit und ohne Seitenwände:** je einige Tage, Anteil der Sensorbesuche ohne Lesung vergleichen. Nehmen die Katzen den Gang an?
7. **Runde Antenne gegen 97er:** je einige Tage mit dem [runden Sockel](#runde-antenne-ø-130-rev-16) und dem flachen, Anteil der Sensorbesuche ohne Lesung vergleichen. Vorher die Freifeld-Reichweite beider Module messen.
8. **Tor gegen flach:** erst der Pappring (frisst der Kater durch die Öffnung?), dann einige Tage mit dem [Tor](#tor-vor-dem-napf-rev-25) und einige mit Sockel_rund. Besuche ohne Lesung von Hand oder mit der Kamera zählen.
9. **Seitenwand gegen flach:** dasselbe ZC-134 mit der 97er je einige Tage [in der linken Seitenwand](#antenne-in-der-seitenwand-rev-26) und flach in Sockel_flach. Besuche ohne Lesung von Hand oder mit der Kamera zählen, dabei notieren, wo im Gang die Katze steht (links, mittig, rechts) und ob sie schräg frisst.
10. **Runde gegen 97er in der Seitenwand:** dieselbe Stelle, je einige Tage die [Wand mit der runden Antenne](#runde-antenne-in-der-seitenwand-rev-27) und die mit der 97er, derselbe flache Sockel mit leerer Nut. Vorher beide Reichweiten im Gang messen. Besuche ohne Lesung von Hand oder mit der Kamera zählen, den Zeitpunkt jedes Tauschs notieren, dazu wo im Gang die Katze steht.
11. **Ring flach gegen Keil mit Napf im Ring** (Keil nicht mehr gebraucht, 28.11.2026): je einige Tage mit [Sockel_keil](#keil-mit-napf-im-ring-rev-24) (30°) und Sockel_rund. Ohne VL53L0X fehlen die Sensorbesuche: Besuche ohne Lesung von Hand oder mit der Kamera zählen, oder den Sensor später wieder einsetzen.
12. **Ring flach gegen Ring um den Napf:** je einige Tage mit [Sockel_ring](#ring-um-den-napf-rev-20) (30°, danach andere Winkel) und Sockel_rund, Anteil der Sensorbesuche ohne Lesung vergleichen. Vorher die Freifeld-Reichweite des FK-134H messen: Unter ca. 10 cm liest laut Modell keine Lage.
13. **Flach gegen geneigt:** je einige Tage mit dem flachen und dem [geneigten Sockel](#geneigter-sockel-rev-15) (Sensor bei 100 mm), Anteil der Sensorbesuche ohne Lesung vergleichen. Zur Kontrolle der flache Sockel mit 20 mm Unterlage unter dem Napf: Daran zeigt sich, ob der Nacken mit dem Napf steigt.

Messwerte in [06](06-testplan.md) eintragen.

## Noch offen

1. VL53L0X-Platine: gemessen (Dicke 1,6 mm, Sensormitte 4,35 mm über der Kante gegenüber der Stiftleiste, 24.11.2026). Ob die Platine samt Stiftleiste in den Schacht passt, zeigt die [Passprobe](#passprobe).
2. Napf: Maße da (unten Ø 75, oben Ø 105, 45 mm hoch). Material: Kunststoff oder Keramik, kein Metall ([11](11-teststation-napf.md#metallnapf)). Ein anderer Napf: `NAPF_FUSS_D`, `NAPF_OBEN_D`, `NAPF_H` ändern, die Prüfung zeigt, ob Wände, Box und Sensor noch passen.
3. Antennenzuleitung: 100 mm, nötig ca. 91 mm. Beim Zusammenbau geprüft (26.11.2026): Sie reicht ohne Zug bis zu den Anschlüssen des Moduls ([Antennenzuleitung](#antennenzuleitung)). Das Lesemodul ist 12 mm hoch (gemessen), über dem Sockel bleiben in der Montageöffnung 15 mm: Stehen die angelöteten Drahtenden höher als 3 mm über die Bauteile, `MONTAGE_LUFT` erhöhen.
4. Firmware mit VL53L0X am echten Sensor prüfen. App in Xcode bauen (die Oberfläche ist noch nie übersetzt worden) und mit der Station prüfen.
5. Runde Antenne (Rev. 16/17): Kondensatoren einlöten, Trimmer abgleichen, Freifeld-Reichweite des FK-134H messen (Händler: 11 cm, unter ca. 15 cm bringt der Ring nichts), Dicke des Rings eintragen, dann den runden Sockel drucken ([Runde Antenne](#runde-antenne-ø-130-rev-16)). Geneigter Sockel (Rev. 15): geschrieben, noch nicht gedruckt. Passt die Spule in den Schrägschlitz, reicht die Zuleitung (nötig ca. 96 von 100 mm)? Danach flach gegen geneigt an den Katzen messen ([Geneigter Sockel](#geneigter-sockel-rev-15)).
6. Nehmen die Katzen den Gang an (180 mm breit, 113 mm tief, 150 mm hoch)? Sonst `GANG_B` oder `WAND_H` ändern. Zwischen Napfrand und Wand bleiben je 37 mm.
7. Passungen: mit der [Passprobe](#passprobe) eingestellt (25.11.2026). Sensorschacht, Schwalbenschwanz und Antennendeckel passen mit den Startwerten, der Schieberschlitz ist 2,4 mm (`SCHIEBER_SPIEL` 0,4). Am echten Schieber (108 mm) bestätigt. Antennennut: Mit 0,2 mm Spiel je Seite und 0,3 mm Luft ging die Antenne nicht ganz hinein (25.11.2026), seit Rev. 14 1,5 mm je Seite und 1 mm Luft. Nachgedruckt am 26.11.2026, die Antenne passt ([06](06-testplan.md#napfstation-passprobe)).
8. Tor vor dem Napf (Rev. 25): Erst mit dem Pappring testen, ob der Kater den Kopf durch die Öffnung steckt und den Napf leer frisst, dann in Fusion laufen lassen und drucken. Zuleitung um ca. 8–10 cm verlängern, Trimmer abgleichen. Hebt er beim Hochnehmen des Kopfs den Sockel an? Liest das Modul seinen Chip direkt am Nacken ([Tor vor dem Napf](#tor-vor-dem-napf-rev-25))?
9. Antenne in der Seitenwand (Rev. 26): Freifeld-Reichweite der 97er messen (die 15 cm vom 20.11.2026 sind ohne Messart), dann in Fusion laufen lassen, Wand und Deckel drucken, die Box anbohren. Reicht die Zuleitung bis in die Tasche? Nehmen die Katzen den längeren Gang an, wo stehen sie darin ([Antenne in der Seitenwand](#antenne-in-der-seitenwand-rev-26))?
10. Runde Antenne in der Seitenwand (Rev. 27): in Fusion laufen lassen, Wand und Deckel drucken. Passt das FK-134H mit C1, Trimmer und Elko in die Tasche, klappert es? Trimmer in der Wand abgleichen, Reichweite im Gang messen. Dicke des Rings messen (`RUND_DICKE`, 2,5 mm angenommen, die Nut ist 3,5 mm tief) ([Runde Antenne in der Seitenwand](#runde-antenne-in-der-seitenwand-rev-27)).
11. Keil mit Napf im Ring (Rev. 24, nicht mehr gebraucht seit 28.11.2026, bleibt im Skript): Liest es so an den Katzen, oder doch besser Keil vor dem Napf (Rev. 23) bzw. Ring um den Napf (Rev. 20)? Zuleitung um ca. 2–4 cm verlängern, Trimmer abgleichen, Dicke des Rings messen. Messbedingungen der 11 cm nachtragen ([06](06-testplan.md)).
12. Ring um den Napf (Rev. 20, zurückgestellt für den Keil): Nach dem Druck prüfen: Klemmen die Stifte richtig (`STIFT_SPIEL`), fressen die Katzen unter dem Träger? Zuleitung um ca. 12 cm verlängern, Trimmer neu abgleichen ([Ring um den Napf](#ring-um-den-napf-rev-20)).
13. Deckel verschrauben (Rev. 22, nächste Box): Einsätze M3 × 5,7 und Schrauben M3 × 10 besorgen. Nach dem Druck prüfen: Sitzen die Einsätze gerade, halten die Dome beim Anziehen ([Deckel verschrauben](#deckel-verschrauben-rev-22))?
14. Akkuplatte an der Rückwand (Rev. 19, nächste Box): Lage der Ausgänge und Länge der Stecker, Tiefe des M6-Gewindes, Weg des Akkus beim Abnehmen an den echten Teilen prüfen, ebenso den Platz hinter dem VL53L0X (geschätzt 30 mm). Dann Box und Deckel drucken ([Akkuplatte an der Rückwand](#akkuplatte-an-der-rückwand-rev-19)).

## Quellen

Verwendet: Platine HW-843 (VL53L0XV2) laut Händlerbild, vom Entwickler an seiner Platine geprüft (24.11.2026): 25 mm über die Laschen, Körper 15,7 mm, Höhe 12,6 mm, Stiftleiste 15 mm, Stifte 11,2 mm lang.

Andere VL53L0X-Platinen, Maße uneinheitlich (Abruf 23.11.2026):

- [AZ-Delivery, Datenblatt VL53L0X](https://cdn.shopify.com/s/files/1/1509/1638/files/VL53L0X_Time_of_Flight_Sensor_Datenblatt_AZ-Delivery_Vertriebs_GmbH.pdf): 13 × 18 × 2 mm, Befestigungslöcher Ø 3 mm
- [Pololu 2490](https://www.pololu.com/product/2490): Trägerplatine 0,5 × 0,7 Zoll (12,7 × 17,8 mm)
- [Cirkit Designer, GY-VL53L0XV2](https://docs.cirkitdesigner.com/component/7d798ea5-7a67-47cc-91fc-8e0d234b72f1/gy-vl53l0xv2-laser-tof-sensor): 10 × 13 mm
- [ShillehTek, GY-VL53L0XV2](https://shillehtek.com/blogs/shillehtek-product-manuals/gy-vl53l0xv2-laser-ranging-tof-sensor-module-manual): ca. 25 × 11 mm
