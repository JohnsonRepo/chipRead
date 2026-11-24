# 12 – Napfstation, gedruckt (Planung 23.11.2026)

Ein zweiter Teststand am Napf, diesmal **komplett gedruckt** (keine Spanplatte, kein Laser, keine Fräse). Er hat zwei Aufgaben:

- **Entfernungssensor VL53L0X testen:** Er sitzt hinter dem Napf und schaut über den Napf zur Katze. Damit lässt sich prüfen, ob er einen Besuch am Napf zuverlässig erkennt, auch ohne Chiplesung.
- **Flache Antenne als Ausgangspunkt:** Die 97er-Antenne des ZC-134 liegt flach unter dem Napf. Eine geneigte Fassung kann später folgen, sie nutzt dieselbe Box.

**Stand 24.11.2026:** Fusion-Skript `cad/Napfstation/Napfstation.py` (Rev. 5: für den Napf des Entwicklers, unten Ø 100, oben Ø 160, 40 mm hoch; kurze Seitenwände, Antennendeckel; Schacht für die VL53L0X-Platine HW-843) geschrieben. Getestet sind nur die Maßprüfung ohne Fusion und ein Lauf gegen eine Nachbildung der Fusion-Schnittstelle, nicht in Fusion selbst. Noch nichts gedruckt. Firmware mit VL53L0X (`firmware/teststation`, 23.11.2026): baut, 29 Tests bestanden, am Sensor noch ungeprüft. Die App zeigt die Sensorwerte noch nicht.

## Vorgaben (23.11.2026)

| Punkt | Vorgabe |
|---|---|
| Bauweise | ganze Station gedruckt, einfacher als die Teststation aus [11](11-teststation-napf.md) |
| Antenne | rechteckige Antenne 100 × 100 mm (97er des ZC-134, hohle Drahtspule außen 100, innen 97, 1,8 mm dick, Eckradius 5 mm) |
| Napf | **runde Napfablage** als kleine Vertiefung (zuerst Ø 80 mm). Napf des Entwicklers (Angabe 24.11.2026): **unten Ø 100, oben Ø 160, 40 mm hoch**, die Mulde ist deshalb Ø 101 |
| Seitenwände | Katze frisst von vorn wie in der Kastenfalle (24.11.2026), **Gang nicht zu tief**, damit die Wände kurz bleiben |
| Neigung | erste Fassung **flach**, ohne Neigung der Antenne |
| Sensor | VL53L0X (Time of Flight), vorhanden |

## Aufbau

```
 Schnitt durch die Mitte, Katze links, Maße in mm. Dahinter die Seitenwand (ab x = 55, 150 mm hoch).

                                                              ┌──────────────────┐ ─┬─ 114
                    Sichtfeld ca. 25°                         │ Deckel           │  │
  · · · · · · · · · · · · · · · · · · · · · · · · · · · · ◄─▐█ VL53L0X          │  │
                                                              ▐ (70/80/90/100)   │  │
               ╲          Napf unten Ø 100, oben Ø 160      ╱ ▐                  │  │
                 ╲               40 mm hoch               ╱   ▐ Lesemodul, ESP32,│  │
 ╭─────────────────╲────────────────────────────────────╱─╮   ▐ 9-V, NP-F750     │  │
 │ Sockel 8,5 mm      ╰──────── Mulde Ø 101 ────────╯       │═══╡                  │  │
 └▄▄────────────────────────────────▄▄──────────────────────┘   └──────────────────┘ ─┴─ 0
  ▲ Antenne in der Nut, darunter der Antennendeckel           ▲ Laschen der Box unter dem Sockel
  0           60 = Antennenmitte         140 = Napfmitte     223                     314
```

Koordinaten: x ab der Vorderkante (Seite der Katze) nach hinten, y quer, z ab dem Boden.

| Teil | Lage, Maße | Bemerkung |
|---|---|---|
| Sockel_flach | 223 × 130 × 8,5 mm | Oberkanten und Ecken gerundet. Unten liegt die Antenne in einer Nut (Form der Spule, 0,2 mm Spiel je Seite, 2,1 mm tief), darunter eine 1,5 mm flache Vertiefung für den Antennendeckel. Oben bleibt die Fläche glatt. Über der Antenne 4,9 mm Material, unter der Mulde 1,9 mm |
| Antennendeckel | Rahmen 110 × 106 × 1,5 mm, dazu eine Zunge über dem Kanal bis zur Hinterkante | wird von unten bündig in die Vertiefung gedrückt und hält Antenne und Zuleitung. 8 Klemmrippen (Ø 1, drücken 0,15 mm in die Wand), kein Metall, keine Schrauben. Vorn eine Kerbe zum Heraushebeln |
| Napfmulde | Ø 101 mm, 3 mm tief, Mitte 140 mm hinter der Vorderkante | Rand gerundet, 0,5 mm Spiel je Seite um den Napffuß (Ø 100). Der Napf ist oben 160 mm breit und steht seitlich 15 mm über den Sockel; hinten bleiben 3 mm bis zur Box |
| Antenne | flach, Mitte 60 mm hinter der Vorderkante, also **80 mm vor der Napfmitte**, 2,8 mm unter dem Napfboden | nicht mittig unter dem Napf, siehe [Was das Modell sagt](#was-das-modell-sagt). Zuleitung hinten in einen Sammelkanal, durch einen Kanal unter dem Sockel (2,5 mm tief, bei y = −25) zur Box |
| Elektronikbox | 91 × 130 × 114 mm direkt hinter dem Sockel, innen 86 × 125 × 112 mm, an jeder Seite vorn zwei Schwalbenschwanz-Leisten | Platzhalter im Modell: Lesemodul 33 × 33 (vorn neben dem Durchlass der Zuleitung), ESP32 58,4 × 31,4, NP-F750 (dahinter 22 mm frei für den USB-Stecker), 9-V-Akku stehend. Alles Schätzungen außer den Platinen |
| Laschen | zwei, 15 × 20 × 3 mm, am Boden der Box | greifen unter den Sockel. Der Sockel hat dort Taschen mit je einem Zapfen Ø 5, die Laschen ein Loch Ø 5,4: Box hinstellen, Sockel darauf absenken. So steht die Box immer gleich zum Napf |
| Sensorschacht | innen an der Vorderwand der Box, 25,5 mm breit, Fenster 19 mm breit | die Platine wird von oben eingeschoben, Vorderwand und Schienen greifen je 3 mm über ihre Befestigungslaschen. Unten ein Anschlag, das Fenster beginnt 0,8 mm über der Unterkante der Platine |
| Deckel | Platte mit Kragen | wie bei der Box der Teststation |
| Sensor_Distanz_10, _20 | so breit und dick wie die Platine | unter die Platine in den Schacht, heben den Sensor um 10, 20 oder 30 mm |
| Seitenwand_links, _rechts | 230 × 150 mm, 6 mm dick. **Gang 180 mm breit und 168 mm tief**: Die Wände beginnen 5 mm vor dem oberen Napfrand und enden 62 mm hinter der Vorderkante der Box. Kürzer geht nicht, sie müssen den 160 mm breiten Napf seitlich ganz abdecken | hinten ein Füllstück bis zur Boxseite mit zwei Schwalbenschwanznuten (0,2 mm Spiel je Flanke), beide vorn an der Box. Von oben auf die Leisten der Box schieben, bis die Wand auf dem Boden steht; ohne Werkzeug abnehmbar. Obere vordere Ecke R 20, alle Kanten gerundet. Der Gang ist breiter als der Sockel, damit die Schnurrhaare nicht anstoßen (Kastenfalle: 250 mm). Die Wände liegen außerhalb des Sichtfelds des VL53L0X |

### VL53L0X

- Schaut **waagerecht über den Napf zur Katze**, 86 mm hinter der Napfmitte. Ohne Katze sieht er in den Raum oder den Boden davor (bei 90 mm Höhe ab ca. 40 cm vor dem Sensor, weiter als die Schwelle), mit Katze ihren Kopf in ca. 5–17 cm.
- **Sensormitte 70, 80, 90 oder 100 mm über dem Boden** (ohne Distanzstück, mit 10, 20, 10 + 20 mm). Das Sichtfeld (25°) weitet sich über den Napf: Am vorderen Napfrand, 17 cm vor dem Sensor, ist es schon ±37 mm hoch. Der Sensor muss so hoch sitzen, dass auch der **vordere** Napfrand unter dem Sichtfeld bleibt, sonst misst er dauernd ca. 17 cm, also „nah“. Mit dem Napf des Entwicklers (40 mm hoch, oben Ø 160) geht das ab **90 mm**. 90 mm ist die beste Stellung: tief genug, dass er den Kopf im Napf sieht. 70 und 80 mm nur zum Vergleich (dort sieht er den Napfrand). Bei einem anderen Napf `NAPF_H` und `NAPF_OBEN_D` im Skript ändern, der Bericht nennt dann die passenden Höhen.
- **Platine HW-843 (VL53L0XV2)**, Maße vom Händlerbild, vom Entwickler an seiner Platine geprüft (24.11.2026): Körper 15,7 × 12,6 mm, mit den zwei Befestigungslaschen 25 mm breit, 6-polige Stiftleiste (15 mm) an der langen Kante gegenüber dem Sensor. Der Sensor sitzt mittig, ca. 4 mm von der anderen langen Kante (aus dem Bild geschätzt). Die Dicke steht nicht im Bild, angenommen 1,6 mm. Der Schacht hält die Platine an den Laschen, die Stiftleiste passt zwischen die Schienen (19 mm Platz).
- **Eingebaut liegt der Sensor unten** (Stiftleiste oben): Die Sensormitte ist 4 mm über der Unterkante der Platine. Die Höhen 70/80/90/100 mm gelten für die Sensormitte.
- Einbau: Sensor zur Katze, Stiftleiste oben, **gerade Stifte nach hinten** (in die Box), Dupont-Kabel nach hinten und oben.
- **Nichts vor den Sensor kleben** (keine Folie, kein Fenster): Eine Abdeckung spiegelt das Infrarot zurück und verfälscht die Messung. Das Fenster ist deshalb offen und breit.
- Elektrisch: am I²C-Bus des OLED auf dem ideaspark-ESP32 (SDA GPIO 21, SCL GPIO 22, Adresse 0x29), VIN an 3V3. Verkabelung in [`firmware/teststation/README.md`](../firmware/teststation/README.md).

### Firmware

Die Teststation-Firmware wertet den Sensor aus (Einzelheiten in [`firmware/teststation/README.md`](../firmware/teststation/README.md#entfernungssensor-vl53l0x)):

- 10 Messwerte pro Sekunde. Näher als die **Schwelle** (Start 200 mm, einstellbar) heißt „Katze am Napf“.
- **Sensorbesuch:** beginnt nach 0,3 s nah, endet 30 s nach dem letzten nahen Wert (wie die Chipbesuche).
- Chiplesungen im Sensorbesuch (und bis 5 s davor) werden ihm zugeordnet. **Ein Sensorbesuch ohne Nummer ist ein Besuch ohne Lesung.**
- Gespeichert im Flash: Beginn, Ende, Zeit im Sichtfeld, kleinster Abstand, Lesungen, erste Nummer.
- OLED: Messwert unten rechts, Quadrat oben rechts = Katze am Napf. USB-Konsole: `tof`, `tof <mm>`, `tof roh`, `tofverlauf`. BLE: `tof` live, `tbes` je Besuch.
- Die Schwelle hängt von der Sensorhöhe und der Umgebung ab: mit `tof roh` und einer Hand über dem Napf festlegen (Messablauf Schritt 2).

## Was das Modell sagt

`python3 sim/teststation.py --reichweite 15`, Teil 3. Grobes Modell, Reichweite 15 cm wie in [11](11-teststation-napf.md) (noch nicht kalibriert). Die Katze fängt am oberen Napfrand an zu fressen, deshalb liegt die Nackenzone 0,5–7,5 cm vor dem oberen Rand, bei diesem Napf also 8,5–15,5 cm vor der Napfmitte, 9–16 cm hoch.

| Antennenmitte vor der Napfmitte | wie angenommen | 3 cm weiter vorn | 3 cm höher | 3 cm tiefer | Chip links |
|---|---|---|---|---|---|
| 0 (mittig unter dem Napf) | 7 % | 0 % | 0 % | 24 % | 4 % |
| 4 cm | 29 % | 12 % | 4 % | 64 % | 22 % |
| 6 cm | 39 % | 23 % | 6 % | 77 % | 31 % |
| **8 cm (gebaut)** | **41 %** | **35 %** | **7 %** | **78 %** | **33 %** |
| 10 cm | 34 % | 42 % | 5 % | 68 % | 26 % |

Anteil der Nackenpositionen mit Feldreserve ≥ 1. Eine flache Antenne liest einen längs liegenden Chip direkt über ihrer Mitte schlecht, weil das Feld dort senkrecht steht. Vor ihrem Rand kippt das Feld, deshalb liest sie besser, wenn der Nacken über ihrer vorderen Hälfte liegt. Mit 8 cm Versatz ist das Ergebnis in allen Zonen am besten, deshalb `ANTENNE_VERSATZ = 80`. Mittig unter dem breiten Napf läge der Nacken zu weit vor der Antenne (7 %). Mit der Händlerangabe (18 cm) liegen alle Werte höher, 6 und 8 cm sind dann gleich gut (77 und 75 %).

Feld 12 cm über der flachen Antenne (Modell, relativ zur Mitte), also ungefähr in Nackenhöhe:

| Abstand von der Antennenmitte | Feldstärke | Richtung (0° = senkrecht) | wirksam für den Chip waagerecht | Chip 30° gesenkt |
|---|---|---|---|---|
| 0 cm | 1,00 | 0° | 0,00 | 0,50 |
| 4 cm | 0,88 | 23° | 0,35 | 0,71 |
| 8 cm | 0,62 | 46° | 0,44 | 0,60 |
| 12 cm | 0,38 | 66° | 0,35 | 0,38 |

Der Chip liest nur den Anteil des Felds längs seiner Achse. Am besten ist es 4–8 cm neben der Antennenmitte. Der Nacken liegt im Mittel ca. 12 cm vor der Napfmitte. Mit 8 cm Versatz liegt er damit 4 cm vor der Antennenmitte, mittig unter dem Napf wären es 12 cm, schon jenseits des Antennenrands, wo das Feld schwach wird. Dasselbe Prinzip steckt in der Bodenspule der Kastenfalle (Mitte 4 cm vor der Napfmitte, [07](07-kastenfalle.md)).

### Katze frisst von der Seite

In der Kastenfalle kommt die Katze immer von vorn, der Gang ist nur 25 cm breit. An der Napfstation kann sie auch schräg oder von der Seite fressen, von hinten nicht (dort steht die Box). `python3 sim/teststation.py --reichweite 15`, Teil 3, Anteil mit Reserve ≥ 1, jeweils Nacken wie angenommen / **Chip links im Nacken** (wie bei allen eigenen Katzen):

| Katze frisst | Antenne mittig | 80 mm versetzt (gebaut) |
|---|---|---|
| von vorn | 7 / 4 % | **41 / 33 %** |
| 30° schräg von rechts (von vorn gesehen), Box rechts von ihr | 7 / 4 % | 29 / 50 % |
| 30° schräg von links, Box links von ihr | 7 / 4 % | 29 / 1 % |
| 45° schräg von rechts, Box rechts von ihr | 7 / 4 % | 21 / 46 % |
| 45° schräg von links, Box links von ihr | 7 / 4 % | 21 / 0 % |
| von der rechten Seite, Box rechts von ihr | 7 / 4 % | 2 / 7 % |
| von der linken Seite, Box links von ihr | 7 / 4 % | **2 / 0 %** |

Die Werte gelten für den Napf des Entwicklers (oben Ø 160). Bis Rev. 3 (Napf Ø 80 angenommen, Antenne 40 mm versetzt) waren es von vorn ebenfalls 41 / 33 %, von der Seite 22 %.

- **Mittig** liest die Antenne aus jeder Richtung gleich, in Nackenhöhe ist ihr Feld fast rund. Beim breiten Napf ist der Nacken aber zu weit weg.
- **Versetzt** liest sie von vorn am besten, von der Seite kaum noch. Der Nacken liegt dann neben dem breiten Napf, weit hinter der Antenne.
- Am schlechtesten von der linken Seite: Der Chip sitzt links im Nacken und zeigt dann zur Box, also weg von der Antenne. Von rechts zeigt er zur Antenne hin und liest sogar besser als von vorn.
- Auch der **VL53L0X** schaut nur schmal über die Napfmitte nach vorn (Sichtfeld 25°, an der Napfmitte ca. ±12 mm breit). Frisst die Katze von der Seite, kann er sie verpassen.

Damit die Messung zur Kastenfalle passt, soll die Katze von vorn fressen. Dafür gibt es seit Rev. 3 die **Seitenwände** an der Box, seit Rev. 4 nur so lang, wie der Napf es verlangt. Ganz von der Seite geht es dann nicht mehr. Schräg bleibt möglich, weil der Nacken beim Fressen vor dem Anfang der Wände liegt. 30° schräg: 29 % statt 41 %, mit Chip links 1 % (Box links von der Katze) bis 50 % (Box rechts), von vorn 33 %. Beim Messen notieren, aus welcher Richtung die Katzen fressen.

Ob eine geneigte Antenne hier mehr bringt, soll die spätere geneigte Fassung zeigen. Die Werte aus [11](11-teststation-napf.md) gelten für einen erhöhten Napf und eine andere Nackenzone und sind nicht direkt vergleichbar. Absolute Werte gelten erst nach der Kalibrierung.

## Drucken und Zusammenbauen

1. Vor dem Druck: Dicke der VL53L0X-Platine messen (1,6 mm angenommen), Platzhalter der Elektronik mit den echten Teilen vergleichen. Werte im Skript ändern, `python3 cad/Napfstation/Napfstation.py` muss „Prüfung bestanden“ melden.
2. In Fusion ausführen, Körper ohne `REF_` als STL exportieren.
3. Drucken in PETG, ohne Stützen: Sockel, Box und Antennendeckel wie modelliert (Unterseite aufs Bett), Deckel der Box mit dem Kragen nach oben, Distanzstücke flach. Seitenwände flach mit der Außenseite aufs Bett (das Füllstück steht oben), Infill 10–15 %.
4. **Antennenzuleitung verlängern** (siehe [unten](#antennenzuleitung)). Antenne von unten in die Nut legen, so drehen, dass die Zuleitung hinten rechts liegt, wo der Kanal beginnt (y = −25). Zuleitung durch den Kanal zur Box.
5. **Antennendeckel** von unten eindrücken, bis er bündig ist. Zum Öffnen an der Kerbe vorn mit einem Schraubendreher heraushebeln. Klemmt er zu stark oder hält er nicht, `ANT_DECKEL_PRESS` (Start 0,15 mm) ändern und nur den Deckel neu drucken.
6. Box hinter den Sockel stellen, Sockel auf die Laschen absenken. Die Zuleitung geht unten durch den Durchlass in die Box.
7. **Seitenwände** von oben auf die Schwalbenschwänze der Box schieben, bis sie auf dem Boden stehen. Zu stramm: `SCHWALBE_SPIEL` (Start 0,2 mm je Flanke) erhöhen und die Wand neu drucken.
8. VL53L0X von oben in den Schacht schieben, bei Bedarf Distanzstücke darunter.

### Antennenzuleitung

Die Zuleitung der 97er-Antenne ist 100 mm lang (Angabe 24.11.2026). Vom hinteren Rand der Antenne durch den Kanal und den Durchlass bis zu den Anschlüssen im Lesemodul sind es ca. 160 mm, mit dem breiten Napf steht die Box so weit hinten. **Die Zuleitung deshalb um mindestens 60 mm verlängern, besser auf ca. 200 mm**, damit sich der Sockel ohne Zug abnehmen lässt.

- Zwei Litzen (z. B. 0,25 mm²) **verdrillen**, anlöten, jede Lötstelle mit Schrumpfschlauch isolieren. Hat die Zuleitung einen Stecker, geht auch ein kurzes Verlängerungskabel mit Buchse.
- Elektrisch unkritisch: 10 cm verdrillte Leitung bringen nur wenige pF. Bei ca. 580 µH (Annahme, Induktivität ungemessen) gehören ca. 2,4 nF zum Schwingkreis, die Resonanz verschiebt sich damit um weniger als 0,5 %.
- Danach die Freifeld-Reichweite einmal messen ([06](06-testplan.md)), dann ist sie die Bezugsgröße für die Station.
- Das Lesemodul näher an die Antenne zu setzen geht schlecht: Unter dem 8,5 mm dicken Sockel ist kein Platz. Daneben läge es im Feld der Antenne (seine Platine verstimmt sie) und in Reichweite der Katze.

**Mit einem kleineren Napf reicht die Zuleitung.** Je schmaler der Napf oben, desto weniger weit muss die Antenne nach vorn und desto näher steht die Box. Gerechnet mit `masse()` aus dem Skript und dem Modell aus `sim/teststation.py` (Napf 40 mm hoch, Reichweite 15 cm, jeweils der beste Versatz):

| Napf oben / unten | Antenne vor der Napfmitte | von vorn / Chip links | Zuleitung nötig | Sockel | Seitenwand | Sensor ab |
|---|---|---|---|---|---|---|
| Ø 80 / 70 | 30 mm | 42 / 33 % | 71 mm | 136 mm | 153 mm | 70 mm |
| Ø 90 / 75 | 40 mm | 41 / 33 % | 84 mm | 148 mm | 160 mm | 70 mm |
| **Ø 100 / 80** | 40 mm | 42 / 33 % | **88 mm** | 153 mm | 170 mm | 80 mm |
| Ø 110 / 85 | 50 mm | 41 / 33 % | 103 mm | 168 mm | 180 mm | 80 mm |
| Ø 120 / 90 | 50 mm | 42 / 33 % | 108 mm | 173 mm | 190 mm | 80 mm |
| Ø 160 / 100 (vorhanden) | 70–80 mm | 42 / 33 % | 148–158 mm | 213–223 mm | 230 mm | 90 mm |

Bis Ø 100 oben reichen die 100 mm (die 35 mm im Modul und als Reserve sind geschätzt). Die Lesequote ändert sich im Modell nicht, weil die Antenne mit dem Nacken nach vorn oder hinten wandert. Für einen anderen Napf `NAPF_FUSS_D`, `NAPF_OBEN_D`, `NAPF_H` und `ANTENNE_VERSATZ` im Skript ändern.

## Messablauf (Vorschlag)

1. **Leer:** USB-Konsole, `tof roh`, 10 min ohne Katze. Streuung und Anteil `--` (nichts im Sichtfeld) notieren. Steht die Station vor einer Wand, misst er die Wand.
2. **Mit Hand oder Stofftier** vor und über dem Napf in 3–15 cm: ab welcher Entfernung zuverlässig? Daraus die Schwelle für „Katze am Napf“, mit `tof <mm>` einstellen.
3. **Höhe:** dasselbe mit 90 und 100 mm Sensorhöhe (dort geht das Sichtfeld über den Napf hinweg). Mit 70 und 80 mm zum Vergleich: Misst der Sensor ohne Katze dauernd den Napfrand?
4. **Störung:** Reichweite des Lesemoduls mit und ohne angeschlossenen VL53L0X messen (I²C-Leitungen nahe der Antenne).
5. **Katzen:** Sensorbesuche (`tofverlauf`) auswerten. Wie viele haben keine Nummer, also eine Katze am Napf ohne Lesung? Dabei beobachten, aus welcher Richtung die Katzen fressen ([von der Seite](#katze-frisst-von-der-seite) liest die versetzte Antenne schlechter).
6. **Mit und ohne Seitenwände:** je einige Tage, Anteil der Sensorbesuche ohne Lesung vergleichen. Nehmen die Katzen den Gang an?

Messwerte in [06](06-testplan.md) eintragen.

## Noch offen

1. VL53L0X-Platine: Dicke (1,6 mm angenommen) und Lage des Sensors (4 mm über der Unterkante, aus dem Bild geschätzt) an der echten Platine prüfen.
2. Napf: Maße da (unten Ø 100, oben Ø 160, 40 mm hoch). Material: Kunststoff oder Keramik, kein Metall ([11](11-teststation-napf.md#metallnapf)). Ein anderer Napf: `NAPF_FUSS_D`, `NAPF_OBEN_D`, `NAPF_H` ändern, die Prüfung zeigt, ob Wände, Box und Sensor noch passen.
3. Antennenzuleitung: 100 mm, nötig ca. 160 mm, also verlängern ([Antennenzuleitung](#antennenzuleitung)).
4. Firmware mit VL53L0X am echten Sensor prüfen. App: Live-Wert und Sensorbesuche anzeigen (Nachrichten `tof`, `tbes`, `tende`), bisher ignoriert sie sie.
5. Später: geneigte Fassung des Sockels mit denselben Taschen für die Laschen der Box.
6. Nehmen die Katzen den Gang an (180 mm breit, 168 mm tief, 150 mm hoch)? Sonst `GANG_B` oder `WAND_H` ändern. Zwischen Napfrand und Wand bleiben je 10 mm.
7. Passungen nach dem ersten Druck: Klemmrippen des Antennendeckels (`ANT_DECKEL_PRESS`) und Schwalbenschwänze (`SCHWALBE_SPIEL`).

## Quellen

Verwendet: Platine HW-843 (VL53L0XV2) laut Händlerbild, vom Entwickler an seiner Platine geprüft (24.11.2026): 25 mm über die Laschen, Körper 15,7 mm, Höhe 12,6 mm, Stiftleiste 15 mm, Stifte 11,2 mm lang.

Andere VL53L0X-Platinen, Maße uneinheitlich (Abruf 23.11.2026):

- [AZ-Delivery, Datenblatt VL53L0X](https://cdn.shopify.com/s/files/1/1509/1638/files/VL53L0X_Time_of_Flight_Sensor_Datenblatt_AZ-Delivery_Vertriebs_GmbH.pdf): 13 × 18 × 2 mm, Befestigungslöcher Ø 3 mm
- [Pololu 2490](https://www.pololu.com/product/2490): Trägerplatine 0,5 × 0,7 Zoll (12,7 × 17,8 mm)
- [Cirkit Designer, GY-VL53L0XV2](https://docs.cirkitdesigner.com/component/7d798ea5-7a67-47cc-91fc-8e0d234b72f1/gy-vl53l0xv2-laser-tof-sensor): 10 × 13 mm
- [ShillehTek, GY-VL53L0XV2](https://shillehtek.com/blogs/shillehtek-product-manuals/gy-vl53l0xv2-laser-ranging-tof-sensor-module-manual): ca. 25 × 11 mm
