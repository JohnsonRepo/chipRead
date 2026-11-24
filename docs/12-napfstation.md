# 12 – Napfstation, gedruckt (Planung 23.11.2026)

Ein zweiter Teststand am Napf, diesmal **komplett gedruckt** (keine Spanplatte, kein Laser, keine Fräse). Er hat zwei Aufgaben:

- **Entfernungssensor VL53L0X testen:** Er sitzt hinter dem Napf und schaut über den Napf zur Katze. Damit lässt sich prüfen, ob er einen Besuch am Napf zuverlässig erkennt, auch ohne Chiplesung.
- **Flache Antenne als Ausgangspunkt:** Die 97er-Antenne des ZC-134 liegt flach unter dem Napf. Eine geneigte Fassung kann später folgen, sie nutzt dieselbe Box.

**Stand 24.11.2026:** Fusion-Skript `cad/Napfstation/Napfstation.py` (Rev. 3: Seitenwände an der Box, Antennendeckel, Box 90 mm hoch) geschrieben. Getestet sind nur die Maßprüfung ohne Fusion und ein Lauf gegen eine Nachbildung der Fusion-Schnittstelle, nicht in Fusion selbst. Noch nichts gedruckt. Firmware mit VL53L0X (`firmware/teststation`, 23.11.2026): baut, 29 Tests bestanden, am Sensor noch ungeprüft. Die App zeigt die Sensorwerte noch nicht.

## Vorgaben (23.11.2026)

| Punkt | Vorgabe |
|---|---|
| Bauweise | ganze Station gedruckt, einfacher als die Teststation aus [11](11-teststation-napf.md) |
| Antenne | rechteckige Antenne 100 × 100 mm (97er des ZC-134, hohle Drahtspule außen 100, innen 97, 1,8 mm dick, Eckradius 5 mm) |
| Napf | **runde Napfablage Ø 80 mm**, eine kleine Vertiefung |
| Neigung | erste Fassung **flach**, ohne Neigung der Antenne |
| Sensor | VL53L0X (Time of Flight), vorhanden |

## Aufbau

```
 Schnitt durch die Mitte, Katze links, Maße in mm. Dahinter die Seitenwand, 150 mm hoch.

                                                         ┌───────────────────┐ ─┬─ 90
                         Sichtfeld ca. 25°               │ Deckel            │  │
          · · · · · · · · · · · · · · · · · · · · ·  ◄─▐█ VL53L0X           │  │
                       ┌──────────────────────┐          ▐  (45/55/65/75)    │  │
                       │      Napf Ø 80       │          ▐                   │  │
                       │   (40 hoch, Annahme) │          ▐ Lesemodul, ESP32, │  │
 ╭─────────────────────┴──────────────────────┴───────╮  ▐ 9-V-Akku, NP-F750 │  │
 │ Sockel 8,5 mm, Mulde 3 mm                          │══╡                   │  │
 └▄▄────────────────────────────────▄▄────────────────┘  └───────────────────┘ ─┴─ 0
  ▲ Antenne in der Nut, darunter der Antennendeckel  ▲ Laschen der Box unter dem Sockel
  0              60 = Antennenmitte    100 = Napfmitte  150                      241
```

Koordinaten: x ab der Vorderkante (Seite der Katze) nach hinten, y quer, z ab dem Boden.

| Teil | Lage, Maße | Bemerkung |
|---|---|---|
| Sockel_flach | 150 × 130 × 8,5 mm | Oberkanten und Ecken gerundet. Unten liegt die Antenne in einer Nut (Form der Spule, 0,2 mm Spiel je Seite, 2,1 mm tief), darunter eine 1,5 mm flache Vertiefung für den Antennendeckel. Oben bleibt die Fläche glatt. Über der Antenne 4,9 mm Material, unter der Mulde 1,9 mm |
| Antennendeckel | Rahmen 110 × 106 × 1,5 mm, dazu eine Zunge über dem Kanal bis zur Hinterkante | wird von unten bündig in die Vertiefung gedrückt und hält Antenne und Zuleitung. 8 Klemmrippen (Ø 1, drücken 0,15 mm in die Wand), kein Metall, keine Schrauben. Vorn eine Kerbe zum Heraushebeln |
| Napfmulde | Ø 80 mm, 3 mm tief, Mitte 100 mm hinter der Vorderkante | Rand gerundet. Der Napffuß darf höchstens ca. Ø 79,5 mm haben |
| Antenne | flach, Mitte 60 mm hinter der Vorderkante, also **40 mm vor der Napfmitte**, 2,8 mm unter dem Napfboden | nicht mittig unter dem Napf, siehe [Was das Modell sagt](#was-das-modell-sagt). Zuleitung hinten in einen Sammelkanal, durch einen Kanal unter dem Sockel (2,5 mm tief, bei y = −25) zur Box |
| Elektronikbox | 91 × 130 × 90 mm direkt hinter dem Sockel, innen 86 × 125 × 88 mm, an jeder Seite zwei Schwalbenschwanz-Leisten | Platzhalter im Modell: Lesemodul 33 × 33, ESP32 58,4 × 31,4, NP-F750 (dahinter 22 mm frei für den USB-Stecker), 9-V-Akku stehend. Alles Schätzungen außer den Platinen |
| Laschen | zwei, 15 × 20 × 3 mm, am Boden der Box | greifen unter den Sockel. Der Sockel hat dort Taschen mit je einem Zapfen Ø 5, die Laschen ein Loch Ø 5,4: Box hinstellen, Sockel darauf absenken. So steht die Box immer gleich zum Napf |
| Sensorschacht | innen an der Vorderwand der Box, Fenster 16 mm breit | die Platine wird von oben eingeschoben, Vorderwand und Schienen greifen je 1 mm über ihre Kanten. Unten ein Anschlag |
| Deckel | Platte mit Kragen | wie bei der Box der Teststation |
| Sensor_Distanz_10, _20 | so breit und dick wie die Platine | unter die Platine in den Schacht, heben den Sensor um 10, 20 oder 30 mm |
| Seitenwand_links, _rechts | 241 × 150 mm, 6 mm dick, **Gang 180 mm breit**, von der Vorderkante des Sockels bis zum Ende der Box | hinten ein Füllstück bis zur Boxseite mit zwei Schwalbenschwanznuten (0,2 mm Spiel je Flanke). Von oben auf die Leisten der Box schieben, bis die Wand auf dem Boden steht; ohne Werkzeug abnehmbar. Obere vordere Ecke R 20, alle Kanten gerundet. Der Gang ist breiter als der Sockel, damit die Schnurrhaare nicht anstoßen (Kastenfalle: 250 mm). Die Wände liegen außerhalb des Sichtfelds des VL53L0X |

### VL53L0X

- Schaut **waagerecht über den Napf zur Katze**, 53 mm hinter der Napfmitte. Ohne Katze sieht er in den Raum oder den Boden davor (bei 75 mm Höhe ab ca. 33 cm vor dem Sensor, weiter als die Schwelle), mit Katze ihren Kopf in ca. 3–10 cm.
- **Sensormitte 45, 55, 65 oder 75 mm über dem Boden** (ohne Distanzstück, mit 10, 20, 10 + 20 mm). Das Sichtfeld (25°) weitet sich über den Napf: 9 cm vor dem Sensor, am vorderen Napfrand, ist es schon ±20 mm hoch. Der Sensor muss so hoch sitzen, dass auch der **vordere** Napfrand unter dem Sichtfeld bleibt, sonst misst er dauernd ca. 9 cm, also „nah“. Mit einem 40 mm hohen Napf (Annahme) geht das erst ab 75 mm. Bis Rev. 2 war nur der hintere Rand geprüft, deshalb ist die Box seit Rev. 3 höher. Bei einem anderen Napf `NAPF_H` und `NAPF_OBEN_D` im Skript ändern, der Bericht nennt dann die passenden Höhen.
- **Platine (Annahme, ungeprüft): 18 × 13 mm**, 6-polige Stiftleiste an einer 18-mm-Kante. Die Angaben im Netz widersprechen sich (13 × 18, 10 × 13, ca. 25 × 11 mm, siehe [Quellen](#quellen)). Vor dem Druck nachmessen und `SENSOR_PLATINE` im Skript eintragen. Die Stiftleiste muss zwischen die Schienen passen (Platinenbreite minus 2 mm ≥ 15,5 mm), das prüft das Skript.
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

`python3 sim/teststation.py --reichweite 15`, Teil 3. Grobes Modell, Reichweite 15 cm wie in [11](11-teststation-napf.md) (noch nicht kalibriert). Die Nackenzone liegt beim kleinen Napf näher an der Napfmitte: 0,5–7,5 cm vor dem Napfrand, 9–16 cm hoch.

| Antennenmitte vor der Napfmitte | wie angenommen | 3 cm weiter vorn | 3 cm höher | 3 cm tiefer | Chip links |
|---|---|---|---|---|---|
| 0 (mittig unter dem Napf) | 29 % | 12 % | 4 % | 64 % | 22 % |
| 2 cm | 39 % | 23 % | 6 % | 77 % | 31 % |
| **4 cm (gebaut)** | **41 %** | **35 %** | **7 %** | **78 %** | **33 %** |
| 6 cm | 34 % | 42 % | 5 % | 68 % | 26 % |

Anteil der Nackenpositionen mit Feldreserve ≥ 1. Eine flache Antenne liest einen längs liegenden Chip direkt über ihrer Mitte schlecht, weil das Feld dort senkrecht steht. Vor ihrem Rand kippt das Feld, deshalb liest sie besser, wenn der Nacken über ihrer vorderen Hälfte liegt. Mit 4 cm Versatz ist das Ergebnis in allen Zonen gut, deshalb `ANTENNE_VERSATZ = 40`. Mittig unter dem Napf wäre es ein Parameter (`ANTENNE_VERSATZ = 0`, der Sockel wird dann 132 mm lang, seit Rev. 2).

Feld 12 cm über der flachen Antenne (Modell, relativ zur Mitte), also ungefähr in Nackenhöhe:

| Abstand von der Antennenmitte | Feldstärke | Richtung (0° = senkrecht) | wirksam für den Chip waagerecht | Chip 30° gesenkt |
|---|---|---|---|---|
| 0 cm | 1,00 | 0° | 0,00 | 0,50 |
| 4 cm | 0,88 | 23° | 0,35 | 0,71 |
| 8 cm | 0,62 | 46° | 0,44 | 0,60 |
| 12 cm | 0,38 | 66° | 0,35 | 0,38 |

Der Chip liest nur den Anteil des Felds längs seiner Achse. Am besten ist es 4–8 cm neben der Antennenmitte. Der Nacken liegt im Mittel ca. 8 cm vor der Napfmitte. Mit 4 cm Versatz liegt er damit 4 cm vor der Antennenmitte, mittig unter dem Napf wären es 8 cm und zum Teil schon über dem Rand der Antenne, wo das Feld schwach wird. Dasselbe Prinzip steckt in der Bodenspule der Kastenfalle (Mitte 4 cm vor der Napfmitte, [07](07-kastenfalle.md)).

### Katze frisst von der Seite

In der Kastenfalle kommt die Katze immer von vorn, der Gang ist nur 25 cm breit. An der Napfstation kann sie auch schräg oder von der Seite fressen, von hinten nicht (dort steht die Box). `python3 sim/teststation.py --reichweite 15`, Teil 3, Anteil mit Reserve ≥ 1, jeweils Nacken wie angenommen / **Chip links im Nacken** (wie bei allen eigenen Katzen):

| Katze frisst | Antenne mittig | 40 mm versetzt (gebaut) |
|---|---|---|
| von vorn | 29 / 22 % | **41 / 33 %** |
| 30° schräg von rechts (von vorn gesehen), Box rechts von ihr | 29 / 22 % | 37 / 45 % |
| 30° schräg von links, Box links von ihr | 29 / 22 % | 37 / 14 % |
| 45° schräg von rechts, Box rechts von ihr | 29 / 22 % | 34 / 47 % |
| 45° schräg von links, Box links von ihr | 29 / 22 % | 34 / 7 % |
| von der rechten Seite, Box rechts von ihr | 29 / 22 % | 22 / 38 % |
| von der linken Seite, Box links von ihr | 29 / 22 % | **22 / 1 %** |

- **Mittig** liest die Antenne aus jeder Richtung gleich, in Nackenhöhe ist ihr Feld fast rund.
- **Versetzt** liest sie von vorn am besten, von der Seite aber schlechter als mittig. Der Nacken liegt dann neben dem Napf, über dem hinteren Teil der Antenne oder schon neben ihr.
- Am schlechtesten von der linken Seite: Der Chip sitzt links im Nacken und zeigt dann zur Box, also weg von der Antenne. Von rechts zeigt er zur Antenne hin und liest sogar besser als von vorn.
- Auch der **VL53L0X** schaut nur schmal über die Napfmitte nach vorn (Sichtfeld 25°, an der Napfmitte ca. ±12 mm breit). Frisst die Katze von der Seite, kann er sie verpassen.

Damit die Messung zur Kastenfalle passt, soll die Katze von vorn fressen. Dafür gibt es seit Rev. 3 die **Seitenwände** an der Box. Ganz von der Seite geht es dann nicht mehr. Leicht schräg bleibt möglich, weil der Nacken beim Fressen schon am vorderen Ende der Wände liegt. Für den Nacken insgesamt kostet das wenig (30° schräg 37 % statt 41 %). Mit Chip links hängt es von der Seite ab: 14 % mit der Box links von der Katze, 45 % mit der Box rechts, von vorn 33 %. Ohne Wände, wenn die Katze aus allen Richtungen fressen darf, ist die mittige Antenne die fairere Wahl (`ANTENNE_VERSATZ = 0`).

Ob eine geneigte Antenne hier mehr bringt, soll die spätere geneigte Fassung zeigen. Die Werte aus [11](11-teststation-napf.md) gelten für einen erhöhten Napf und eine andere Nackenzone und sind nicht direkt vergleichbar. Absolute Werte gelten erst nach der Kalibrierung.

## Drucken und Zusammenbauen

1. Vor dem Druck: VL53L0X-Platine und Napf (Fuß, oben, Höhe) messen, Platzhalter der Elektronik mit den echten Teilen vergleichen. Werte im Skript ändern, `python3 cad/Napfstation/Napfstation.py` muss „Prüfung bestanden“ melden.
2. In Fusion ausführen, Körper ohne `REF_` als STL exportieren.
3. Drucken in PETG, ohne Stützen: Sockel, Box und Antennendeckel wie modelliert (Unterseite aufs Bett), Deckel der Box mit dem Kragen nach oben, Distanzstücke flach. Seitenwände flach mit der Außenseite aufs Bett (das Füllstück steht oben), Infill 10–15 %.
4. Antenne von unten in die Nut legen, so drehen, dass die Zuleitung hinten liegt. Zuleitung durch den Sammelkanal und den Kanal zur Box.
5. **Antennendeckel** von unten eindrücken, bis er bündig ist. Zum Öffnen an der Kerbe vorn mit einem Schraubendreher heraushebeln. Klemmt er zu stark oder hält er nicht, `ANT_DECKEL_PRESS` (Start 0,15 mm) ändern und nur den Deckel neu drucken.
6. Box hinter den Sockel stellen, Sockel auf die Laschen absenken. Die Zuleitung geht unten durch den Durchlass in die Box.
7. **Seitenwände** von oben auf die Schwalbenschwänze der Box schieben, bis sie auf dem Boden stehen. Zu stramm: `SCHWALBE_SPIEL` (Start 0,2 mm je Flanke) erhöhen und die Wand neu drucken.
8. VL53L0X von oben in den Schacht schieben, bei Bedarf Distanzstücke darunter.

## Messablauf (Vorschlag)

1. **Leer:** USB-Konsole, `tof roh`, 10 min ohne Katze. Streuung und Anteil `--` (nichts im Sichtfeld) notieren. Steht die Station vor einer Wand, misst er die Wand.
2. **Mit Hand oder Stofftier** vor und über dem Napf in 3–15 cm: ab welcher Entfernung zuverlässig? Daraus die Schwelle für „Katze am Napf“, mit `tof <mm>` einstellen.
3. **Höhe:** dasselbe mit den Sensorhöhen, bei denen das Sichtfeld über den Napf hinweg geht (Bericht des Skripts, mit 40-mm-Napf nur 75 mm). Darunter zum Vergleich: Misst der Sensor ohne Katze dauernd den Napfrand?
4. **Störung:** Reichweite des Lesemoduls mit und ohne angeschlossenen VL53L0X messen (I²C-Leitungen nahe der Antenne).
5. **Katzen:** Sensorbesuche (`tofverlauf`) auswerten. Wie viele haben keine Nummer, also eine Katze am Napf ohne Lesung? Dabei beobachten, aus welcher Richtung die Katzen fressen ([von der Seite](#katze-frisst-von-der-seite) liest die versetzte Antenne schlechter).
6. **Mit und ohne Seitenwände:** je einige Tage, Anteil der Sensorbesuche ohne Lesung vergleichen. Nehmen die Katzen den Gang an?

Messwerte in [06](06-testplan.md) eintragen.

## Noch offen

1. Maße der VL53L0X-Platine (Breite, Höhe, Lage der Stiftleiste und des Sensors).
2. Napf: Durchmesser des Fußes und oben, Höhe, Material (Kunststoff oder Keramik, kein Metall, siehe [11](11-teststation-napf.md#metallnapf)). Ist er oben breiter als 80 mm, `NAPF_OBEN_D` eintragen: Die Box rückt dann nach hinten, ab ca. 111 mm passen die Seitenwände nicht mehr in einem Stück auf den A1.
3. Länge der Antennenzuleitung: Reicht sie von der Nut bis ins Lesemodul in der Box (ca. 6–10 cm)?
4. Firmware mit VL53L0X am echten Sensor prüfen. App: Live-Wert und Sensorbesuche anzeigen (Nachrichten `tof`, `tbes`, `tende`), bisher ignoriert sie sie.
5. Später: geneigte Fassung des Sockels mit denselben Taschen für die Laschen der Box.
6. Nehmen die Katzen den Gang an (180 mm breit, 150 mm hoch)? Sonst `GANG_B` oder `WAND_H` ändern. Ohne Wände die Antenne mittig ([Katze frisst von der Seite](#katze-frisst-von-der-seite)).
7. Passungen nach dem ersten Druck: Klemmrippen des Antennendeckels (`ANT_DECKEL_PRESS`) und Schwalbenschwänze (`SCHWALBE_SPIEL`).

## Quellen

Maße der VL53L0X-Platinen, uneinheitlich (Abruf 23.11.2026):

- [AZ-Delivery, Datenblatt VL53L0X](https://cdn.shopify.com/s/files/1/1509/1638/files/VL53L0X_Time_of_Flight_Sensor_Datenblatt_AZ-Delivery_Vertriebs_GmbH.pdf): 13 × 18 × 2 mm, Befestigungslöcher Ø 3 mm
- [Pololu 2490](https://www.pololu.com/product/2490): Trägerplatine 0,5 × 0,7 Zoll (12,7 × 17,8 mm)
- [Cirkit Designer, GY-VL53L0XV2](https://docs.cirkitdesigner.com/component/7d798ea5-7a67-47cc-91fc-8e0d234b72f1/gy-vl53l0xv2-laser-tof-sensor): 10 × 13 mm
- [ShillehTek, GY-VL53L0XV2](https://shillehtek.com/blogs/shillehtek-product-manuals/gy-vl53l0xv2-laser-ranging-tof-sensor-module-manual): ca. 25 × 11 mm
