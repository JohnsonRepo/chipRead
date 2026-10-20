# 02 – Reparatur der Lichtschranke (Oktober 2026)

## Fehlerbild

Modus „Lichtschranke“ unbrauchbar: Die Schranke wirkte **dauerhaft belegt**. Funk (Modus 1) lief weiter.

## Diagnose

1. **Sender geprüft:** Im iPhone-Kamerabild leuchtet die IR-LED lila, der Sender funktioniert.
2. **Empfänger ausgebaut:** Blanke, nicht isolierte Lötstelle direkt an der Metallhülse. Verdächtig waren ein Bruch an der Lötstelle und eine enge Kabelschlaufe direkt hinter dem Sensor.

   ![Rückseite mit Lötstellen](fotos/04-sensor-ausgebaut-rueckseite.jpg)

3. **Nachgelötet.** Anschließend Widerstandsmessung am Empfänger: **ca. 15 kΩ** bei Umgebungslicht, der Wert **fällt deutlich**, wenn der leuchtende Sender davorgehalten wird. Damit sind Fototransistor und Lötstellen in Ordnung.
4. **Ergebnis:** Nach dem Wiedereinbau **funktioniert die Falle wieder** (20.10.2026).

![Sensor nach der Reparatur](fotos/07-sensor-nach-reparatur.jpg)

Ursache war mit hoher Wahrscheinlichkeit die gebrochene oder lose Lötstelle am Empfänger.

## Diagnosewissen für das nächste Mal

| Messung | Bedeutung |
|---|---|
| Kamera-Test am Sender, kein Leuchten | Sender, Kabel oder Versorgung defekt, oder Sender und Empfänger an den Klemmen vertauscht |
| Spannung am Sender ca. 1,2–1,6 V | LED arbeitet |
| Spannung am Sender ≈ Batteriespannung | LED defekt, Ader offen oder verpolt |
| Empfänger-Widerstand ändert sich nicht (beide Polungen) | Fototransistor defekt oder Ader gebrochen |
| Empfänger abgedeckt bleibt bei ca. 15 kΩ statt Richtung MΩ/OL | Leckstrom: Feuchtigkeit oder Kontakt zur Hülse |
| Ader gegen Hülse ≠ OL | Kurzschluss zur Hülse, also über Alu-Leiste und Gitter zum anderen Sensor |
| Spannung an den Empfängerklemmen springt, Platine meldet aber weiter „belegt“ | Schwelle per Trimmer nachstellen (vorher Stellung fotografieren) |

**Polung Empfänger:** Beim Widerstandstest mit Sender davor zeigt die Messung nur in einer Polung einen deutlichen Sprung. Die rote Messspitze liegt dann am **Kollektor**. Der Kollektor gehört an die Klemme mit der höheren Spannung gegen Batterie-Minus.

## Ersatzteile Empfänger

Das Bauteil in der Fassung ist ein 5-mm-NPN-Fototransistor mit zwei Beinchen.

| Typ | Eignung |
|---|---|
| **Everlight PT334-6B** | **Empfohlen.** Schwarzes Epoxid (Tageslichtfilter), 940 nm, ca. 0,31 € |
| Osram SFH 300 FA | Gut, 5 mm, empfindlich 730–1120 nm |
| Everlight PT334-6C | Nur Notlösung: **klares** Gehäuse, empfindlich für sichtbares Licht. Bei Sonne kann die Falle dann nicht auslösen. Nur mit Blende (2–3 cm schwarzer Schrumpfschlauch vor der Fassung) und Schwellen-Nachjustage einsetzen. |

Neue M8-Chromfassungen für 5-mm-LEDs gibt es ab ca. 0,60 €.

## Offene Nacharbeiten (Stand 20.10.2026)

- [ ] **Lötstellen isolieren** mit Flüssig-Isolierband. Vorher mit Isopropanol reinigen, Linse abkleben, Beinchen leicht spreizen, 2–3 dünne Schichten je Lötstelle bis 5–10 mm über die Aderisolierung, jede Schicht trocknen lassen, vollständig aushärten (meist über Nacht).
- [ ] **Prüfen** vor dem Vergießen: jede Ader gegen die Hülse = OL, Funktionstest.
- [ ] **Rückseite der Fassung füllen** (erst nach voller Aushärtung der Isolierung): Heißkleber auf das mit dem Föhn angewärmte Metall, Beinchen plus ca. 1 cm Aderisolierung einbetten, über Mutter und Gewindeende ziehen (sichert die Mutter gleich mit) und kegelförmig zum Kabel auslaufen lassen. Bei viel Sonne statt Heißkleber **neutralvernetzendes Silikon** verwenden: Natursteinsilikon, Spiegelsilikon oder Elektronik-RTV. **Kein** essigvernetzendes Bad-Silikon (Essiggeruch), die Säure greift Kupfer und Lot an.
- [ ] **Mutter sichern**, falls nicht schon durch den Heißkleber gesichert: mittelfeste Schraubensicherung (blau, z. B. Loctite 243), ein kleiner Tropfen am Gewinde, nicht an den Kunststoff, 24 h aushärten. Anzug mäßig, ca. 1 Nm (Herstellerangabe einer vergleichbaren Fassung), Front dabei gegenhalten. **Keine** hochfeste rote Sorte.
- [ ] **Zugentlastung:** Kabelbinder 2–3 cm hinter dem Sensor an der Alu-Leiste, mit kleiner lockerer Schlaufe davor.
- [ ] **Adern führen:** Einzeladern verdrillen oder in Spiral-/Gewebeschlauch legen und alle 10–15 cm bis zum dicken Kabel fixieren. Keine enge Schlaufe direkt am Sensor.
- [ ] **Sender genauso behandeln.** Er ist gleich aufgebaut und hat dieselbe Schwachstelle.
- [ ] Prüfen, ob die Einzeladern Litze oder Massivdraht sind. Falls Massivdraht: langfristig durch flexibles, ummanteltes Kabel ersetzen (z. B. LiYY 2 × 0,25 mm²).
