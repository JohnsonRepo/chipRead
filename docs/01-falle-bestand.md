# 01 – Die Falle: Bestandsaufnahme

Lebendfalle eines Tierschutzvereins zum Einfangen von Streunerkatzen, die danach vermittelt werden. Die Falle gehört dem Verein. Am Bestand wird nur repariert, das Chip-Lesegerät kommt als eigenständiges Modul dazu (siehe [04](04-hardware-konzept.md)).

## Mechanik

| | |
|---|---|
| Außenmaße | **82 × 37 × 37 cm** (L × B × H) |
| Aufbau | Holzrahmen, Stahlgitter mit rechteckigen Maschen (Maße nicht gemessen), Alu-Leisten als Träger für die Sensoren |
| Auslösung | Hubmagnet (blaue Spule, oben auf der Elektronikbox) gibt die Falltür frei |
| Elektronik | Holzbox mit Deckel, auf der Falle montiert |

Koordinaten in der Simulation: x = Länge (Tür bei 0, Köder hinten bei 82 cm), y = Breite, z = Höhe.

## Elektronik in der Box

![Elektronikbox](fotos/01-elektronik-box.jpg)

| Baugruppe | Befund |
|---|---|
| **Funkempfänger** | DieseRC „RF Wireless Remote Control Switch“, 12 V, 10 A, 1 Kanal. Funkmodul mit eingebautem Relaisausgang. Modus 1 (Fernbedienung) **funktioniert**. |
| **Lichtschranken-Auswerteplatine** | Grüne Platine, drei Schraubklemmenleisten, zwei blaue Mehrgang-Trimmer „Y104“ (= 100 kΩ, vermutlich Empfindlichkeit/Schwelle und ggf. Verzögerung), drei ICs im SO-8-Gehäuse, ein Transistor im TO-92-Gehäuse. Ein schwarzer Block oben in der Mitte ist eventuell ein Relais, eher aber eine Spule oder ein Summer, **nicht verifiziert**. Vermutlich schaltet die Platine über einen Transistor. |
| **Versorgung** | 2 × 9-V-Block. Verschaltung (Reihe/parallel) **nicht geprüft**. |
| **Schalter** | Kippschalter oben rechts, Funktion (Ein/Aus oder Moduswahl) **nicht verifiziert** |
| Verkabelung | Kabel unten links (weiß/rot/schwarz) gehen zu den Sensoren |

Offen: Ein Foto der Platinenbeschriftung (Klemmen, IC-Aufdrucke) würde die Schaltung klären. Für das Chip-Upgrade ist das nicht nötig.

## Lichtschranke (Modus 2)

**Einweg-Lichtschranke:** Auf jeder Seite der Falle sitzt ein äußerlich identischer Sensor.

| | Sender | Empfänger |
|---|---|---|
| Bauteil | IR-LED | NPN-Fototransistor |
| Erkennung | leuchtet lila im iPhone-Kamerabild | **schwarze Linse** (Tageslichtfilter) |
| Adern | 2 (Versorgung über die Platine) | 2 (lichtabhängiger Schalter, die Platine wertet die Spannung gegen eine Schwelle aus) |

Kein separates Signalkabel: Der Empfänger ändert seinen Widerstand, die Platine misst das über dieselben zwei Adern.

**Gehäuse:** Chrom-LED-Fassung mit Gewinde **M8** (vermutlich M8 × 0,75 wie handelsübliche Fassungen für 5-mm-LEDs), Front-Ø 10 mm, Nutzerangabe „Transistor 17 mm“. Montiert ist die Fassung in einer Bohrung der Alu-Leiste: Auf der einen Seite drückt eine Mutter, auf der anderen passt das Auge nicht durch die Öffnung. Das Bauteil sitzt zurückgesetzt in der Hülse, der Strahl ist dadurch eng. Die Sensoren müssen deshalb mittig in einer Gittermasche und genau aufeinander ausgerichtet sitzen.

![Sensor am Gitter](fotos/02-sensor-am-gitter.jpg)
![Sensor durch das Gitter](fotos/03-sensor-durch-gitter.jpg)
![Sender im Kamerabild (IR sichtbar)](fotos/05-sender-ir-im-kamerabild.jpg)
![Empfänger ausgebaut, schwarze Linse](fotos/06-empfaenger-ausgebaut.jpg)

Die Reparatur ist in [02](02-lichtschranke-reparatur.md) beschrieben.
