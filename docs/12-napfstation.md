# 12 – Napfstation, gedruckt (Planung 23.11.2026)

Ein zweiter Teststand am Napf, diesmal **komplett gedruckt** (keine Spanplatte, kein Laser, keine Fräse). Er hat zwei Aufgaben:

- **Entfernungssensor VL53L0X testen:** Er sitzt hinter dem Napf und schaut über den Napf zur Katze. Damit lässt sich prüfen, ob er einen Besuch am Napf zuverlässig erkennt, auch ohne Chiplesung.
- **Flache Antenne als Ausgangspunkt:** Die 97er-Antenne des ZC-134 liegt flach unter dem Napf. Eine geneigte Fassung kann später folgen, sie nutzt dieselbe Box.

**Stand 23.11.2026:** Fusion-Skript `cad/Napfstation/Napfstation.py` (Rev. 2) geschrieben. Getestet sind nur die Maßprüfung ohne Fusion und ein Lauf gegen eine Nachbildung der Fusion-Schnittstelle, nicht in Fusion selbst. Noch nichts gedruckt. Firmware mit VL53L0X (`firmware/teststation`, 23.11.2026): baut, 29 Tests bestanden, am Sensor noch ungeprüft. Die App zeigt die Sensorwerte noch nicht.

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
 Schnitt durch die Mitte, Katze links, Maße in mm

                                                         ┌───────────────────┐ ─┬─ 78
                         Sichtfeld ca. 25°               │ Deckel            │  │
          · · · · · · · · · · · · · · · · · · · · ·  ◄─▐█ VL53L0X           │  │
                       ┌──────────────────────┐          ▐  (35/45/55/65)    │  │
                       │      Napf Ø 80       │          ▐                   │  │
                       │   (40 hoch, Annahme) │          ▐ Lesemodul, ESP32, │  │
 ╭─────────────────────┴──────────────────────┴───────╮  ▐ 9-V-Akku, NP-F750 │  │
 │ Sockel 7 mm, Mulde 3 mm                            │══╡                   │  │
 └▄▄────────────────────────────────▄▄────────────────┘  └───────────────────┘ ─┴─ 0
  ▲ Antenne 100 × 100 flach in der Nut unten      ▲ Laschen der Box unter dem Sockel
  0              60 = Antennenmitte    100 = Napfmitte  150                      241
```

Koordinaten: x ab der Vorderkante (Seite der Katze) nach hinten, y quer, z ab dem Boden.

| Teil | Lage, Maße | Bemerkung |
|---|---|---|
| Sockel_flach | 150 × 130 × 7 mm | Oberkanten und Ecken gerundet. Unten liegt die Antenne in einer Nut (Form der Spule, 0,2 mm Spiel je Seite, 2,1 mm tief), oben bleibt die Fläche glatt. Über der Antenne 4,9 mm Material, unter der Mulde 1,9 mm |
| Napfmulde | Ø 80 mm, 3 mm tief, Mitte 100 mm hinter der Vorderkante | Rand gerundet. Der Napffuß darf höchstens ca. Ø 79,5 mm haben |
| Antenne | flach, Mitte 60 mm hinter der Vorderkante, also **40 mm vor der Napfmitte**, 2,8 mm unter dem Napfboden | nicht mittig unter dem Napf, siehe [Was das Modell sagt](#was-das-modell-sagt). Zuleitung hinten in einen Sammelkanal, durch einen Kanal unter dem Sockel (2,5 mm tief, bei y = −25) zur Box |
| Elektronikbox | 91 × 130 × 78 mm direkt hinter dem Sockel, innen 86 × 125 × 76 mm | Platzhalter im Modell: Lesemodul 33 × 33, ESP32 58,4 × 31,4, NP-F750 (dahinter 22 mm frei für den USB-Stecker), 9-V-Akku stehend. Alles Schätzungen außer den Platinen |
| Laschen | zwei, 15 × 20 × 3 mm, am Boden der Box | greifen unter den Sockel. Der Sockel hat dort Taschen mit je einem Zapfen Ø 5, die Laschen ein Loch Ø 5,4: Box hinstellen, Sockel darauf absenken. So steht die Box immer gleich zum Napf |
| Sensorschacht | innen an der Vorderwand der Box, Fenster 16 mm breit | die Platine wird von oben eingeschoben, Vorderwand und Schienen greifen je 1 mm über ihre Kanten. Unten ein Anschlag |
| Deckel | Platte mit Kragen | wie bei der Box der Teststation |
| Sensor_Distanz_10, _20 | so breit und dick wie die Platine | unter die Platine in den Schacht, heben den Sensor um 10, 20 oder 30 mm |

### VL53L0X

- Schaut **waagerecht über den Napf zur Katze**, 53 mm hinter der Napfmitte. Ohne Katze sieht er in den Raum (weit weg oder außer Reichweite), mit Katze ihren Kopf in ca. 3–10 cm.
- **Sensormitte 35, 45, 55 oder 65 mm über dem Boden** (ohne Distanzstück, mit 10, 20, 10 + 20 mm). Der Sensor muss über dem Napfrand liegen, sonst sieht er den Napf. Mit einem 40 mm hohen Napf (Annahme) ist er ab 55 mm frei. Bei einem anderen Napf `NAPF_H` im Skript ändern, der Bericht nennt dann die passenden Höhen.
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
| schräg von rechts (von vorn gesehen), Box rechts von ihr | 29 / 22 % | 34 / 47 % |
| schräg von links, Box links von ihr | 29 / 22 % | 34 / 7 % |
| von der rechten Seite, Box rechts von ihr | 29 / 22 % | 22 / 38 % |
| von der linken Seite, Box links von ihr | 29 / 22 % | **22 / 1 %** |

- **Mittig** liest die Antenne aus jeder Richtung gleich, in Nackenhöhe ist ihr Feld fast rund.
- **Versetzt** liest sie von vorn am besten, von der Seite aber schlechter als mittig. Der Nacken liegt dann neben dem Napf, über dem hinteren Teil der Antenne oder schon neben ihr.
- Am schlechtesten von der linken Seite: Der Chip sitzt links im Nacken und zeigt dann zur Box, also weg von der Antenne. Von rechts zeigt er zur Antenne hin und liest sogar besser als von vorn.
- Auch der **VL53L0X** schaut nur schmal über die Napfmitte nach vorn (Sichtfeld 25°, an der Napfmitte ca. ±12 mm breit). Frisst die Katze von der Seite, kann er sie verpassen.

Damit die Messung zur Kastenfalle passt, soll die Katze von vorn fressen: die Seiten zustellen (Möbel, Karton) oder Seitenwände an die Box. Darf sie aus allen Richtungen fressen, ist die mittige Antenne die fairere Wahl (`ANTENNE_VERSATZ = 0`).

Ob eine geneigte Antenne hier mehr bringt, soll die spätere geneigte Fassung zeigen. Die Werte aus [11](11-teststation-napf.md) gelten für einen erhöhten Napf und eine andere Nackenzone und sind nicht direkt vergleichbar. Absolute Werte gelten erst nach der Kalibrierung.

## Drucken und Zusammenbauen

1. Vor dem Druck: VL53L0X-Platine, Napffuß und Napfhöhe messen, Platzhalter der Elektronik mit den echten Teilen vergleichen. Werte im Skript ändern, `python3 cad/Napfstation/Napfstation.py` muss „Prüfung bestanden“ melden.
2. In Fusion ausführen, Körper ohne `REF_` als STL exportieren.
3. Drucken in PETG, ohne Stützen: Sockel und Box wie modelliert (Unterseite aufs Bett), Deckel mit dem Kragen nach oben, Distanzstücke flach.
4. Antenne von unten in die Nut legen, so drehen, dass die Zuleitung hinten liegt. Zuleitung durch den Sammelkanal und den Kanal zur Box. Die Nut mit 3–4 Streifen Klebeband sichern.
5. Box hinter den Sockel stellen, Sockel auf die Laschen absenken. Die Zuleitung geht unten durch den Durchlass in die Box.
6. VL53L0X von oben in den Schacht schieben, bei Bedarf Distanzstücke darunter.

## Messablauf (Vorschlag)

1. **Leer:** USB-Konsole, `tof roh`, 10 min ohne Katze. Streuung und Anteil `--` (nichts im Sichtfeld) notieren. Steht die Station vor einer Wand, misst er die Wand.
2. **Mit Hand oder Stofftier** vor und über dem Napf in 3–15 cm: ab welcher Entfernung zuverlässig? Daraus die Schwelle für „Katze am Napf“, mit `tof <mm>` einstellen.
3. **Höhe:** dasselbe mit 35, 45, 55 und 65 mm Sensorhöhe.
4. **Störung:** Reichweite des Lesemoduls mit und ohne angeschlossenen VL53L0X messen (I²C-Leitungen nahe der Antenne).
5. **Katzen:** Sensorbesuche (`tofverlauf`) auswerten. Wie viele haben keine Nummer, also eine Katze am Napf ohne Lesung? Dabei beobachten, aus welcher Richtung die Katzen fressen ([von der Seite](#katze-frisst-von-der-seite) liest die versetzte Antenne schlechter).

Messwerte in [06](06-testplan.md) eintragen.

## Noch offen

1. Maße der VL53L0X-Platine (Breite, Höhe, Lage der Stiftleiste und des Sensors).
2. Napf: Durchmesser des Fußes, Höhe, Material (Kunststoff oder Keramik, kein Metall, siehe [11](11-teststation-napf.md#metallnapf)).
3. Länge der Antennenzuleitung: Reicht sie von der Nut bis ins Lesemodul in der Box (ca. 6–10 cm)?
4. Firmware mit VL53L0X am echten Sensor prüfen. App: Live-Wert und Sensorbesuche anzeigen (Nachrichten `tof`, `tbes`, `tende`), bisher ignoriert sie sie.
5. Später: geneigte Fassung des Sockels mit denselben Taschen für die Laschen der Box.
6. Fressen die Katzen auch von der Seite? Dann Seiten zustellen bzw. Seitenwände an die Box, oder die Antenne mittig ([Katze frisst von der Seite](#katze-frisst-von-der-seite)).

## Quellen

Maße der VL53L0X-Platinen, uneinheitlich (Abruf 23.11.2026):

- [AZ-Delivery, Datenblatt VL53L0X](https://cdn.shopify.com/s/files/1/1509/1638/files/VL53L0X_Time_of_Flight_Sensor_Datenblatt_AZ-Delivery_Vertriebs_GmbH.pdf): 13 × 18 × 2 mm, Befestigungslöcher Ø 3 mm
- [Pololu 2490](https://www.pololu.com/product/2490): Trägerplatine 0,5 × 0,7 Zoll (12,7 × 17,8 mm)
- [Cirkit Designer, GY-VL53L0XV2](https://docs.cirkitdesigner.com/component/7d798ea5-7a67-47cc-91fc-8e0d234b72f1/gy-vl53l0xv2-laser-tof-sensor): 10 × 13 mm
- [ShillehTek, GY-VL53L0XV2](https://shillehtek.com/blogs/shillehtek-product-manuals/gy-vl53l0xv2-laser-ranging-tof-sensor-module-manual): ca. 25 × 11 mm
