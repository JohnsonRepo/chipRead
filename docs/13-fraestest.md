# 13 – Frästest: Antenne in die Platte gefräst, Katze frisst von der Platte

**Nicht mehr aktuell** (Entscheidung des Entwicklers 29.11.2026). Stand 13.11.2026: geplant, nichts gefräst, nichts gedruckt, nichts gemessen. Der Plan bleibt zum Nachlesen im Repo. Alle Zahlen zur Reichweite stammen aus dem Feldmodell mit der ungeprüften Händlerangabe des WL-134 (18 cm).

> Entstand parallel zur [Teststation am Napf](11-teststation-napf.md) in einem eigenen Zweig und hieß dort `docs/11-teststation-fraesen.md`. Beim Zusammenführen (29.11.2026) umbenannt, dazu die Rechnung `sim/teststation.py` in `sim/fraestest.py` und die Testplan-Schritte 14–17 in 19–22.

## Aufgabe

**Vorgabe (12.11.2026):** zwei Spanplatten ohne Falle, in die eine eine rechteckige Antenne 100 × 100 mm gefräst, in die andere eine runde mit Ø 160 mm. Von unten sichern gedruckte Teile oder Klebeband die Antenne. Die eigenen Katzen fressen von der Platte. Nach den Tests kommen die Antennen wieder heraus.

Die Antenne sitzt von unten in der Platte wie die frühere [Bodenspule](07-kastenfalle.md#frühere-antennen-bis-rev-22) der Kastenfalle (bis Rev. 22), mit derselben Plattenstärke und Restdicke.

Die Stationen sollen vier Fragen beantworten:

1. **Wie weit liest das Modul wirklich?** Die Lesekarte mit dem Test-Transponder ersetzt die Händlerangabe im Modell.
2. **Liest es beim Fressen,** und an welcher Stelle muss der Napf dafür stehen?
3. **Trägt die selbst gewickelte Ringspule so viel Feld, wie das Modell annimmt?** Alle Empfehlungen zu Ring, Bodenspule und Rahmenspule beruhen auf dieser Annahme, gemessen ist sie nicht.
4. **Klappt das Einfräsen?** 6 mm Restdicke, Tasche gegen Nut, Einbau und Ausbau.

## Die zwei Platten

Beide: Spanplatte 450 × 250 × 19 mm (so breit wie die Kastenfalle innen), Antennenmitte 270 mm hinter der Vorderkante, alles von unten gefräst, oben bleiben 6 mm stehen. Die Oberseite bleibt glatt.

| | Platte R | Platte K |
|---|---|---|
| Antenne | gekaufte Antenne 100 × 100 mm (Händler: 97 × 97) | selbst gewickelte Ringspule Ø 160 mm, Startwert 39 Windungen |
| Fräsen | Tasche 102 × 102 mm, 13 tief | Kreisnut Ø 160 (Nutmitte), 5 breit, 13 tief |
| Druckteil | Füllstück: drückt die Antenne an den Taschengrund und stützt die dünne Stelle | Spulenträger: Ring mit Wickelraum, steckt in der Nut |
| Mitte der Wicklung unter der Oberseite | 7,5 mm | ca. 8 mm |
| Zuleitung | Nut 5 × 6 mm zur rechten Kante, 74 mm | Nut 5 × 6 mm zur rechten Kante, 61 mm |

```
 Draufsicht, Katze kommt von links                     Schnitt Platte K

 ┌───────────────────────────────────────────┐          Oberseite, glatt
 │  links von der Katze                      │        ═══════════════════════  ┐ 6 mm
 │                 ┌ ─ ─ ─ ┐                 │        ════╗ ┌──┐ ╔═══════════  ┘
 │  ──►            │Antenne│ (0) (5) (10)    │ Wand       ║ │▓▓│ ║   Spulenträger mit
 │                 └ ─ ─ ─ ┘   Napfmarken    │            ║ │ ╱  ║   Wicklung ▓, Steg
 │                                           │            ║ │    ║   bis zur Unterseite
 ├──────────────────────────┬────────────────┘        ════╝ │    ╚═══════════
 │ Batterie ═════ Modul ▣   │ Elektronikhalter              Boden
 └──────────────────────────┘ rechts von der Katze
```

- **Füllstück und Spulenträger schließen bündig mit der Unterseite ab.** Liegt die Platte auf dem Boden, drücken sie die Antenne an den Nutgrund. Zwei Streifen Klebeband halten sie beim Tragen. Zum Ausbau das Klebeband abziehen und die Platte anheben.
- **Der Spulenträger statt Draht direkt in der Nut:** Die Spule wird außerhalb der Platte gewickelt und abgeglichen, hat eine feste Form und lässt sich herausnehmen. Dieselbe Spule kann frei auf dem Tisch und eingebaut gemessen werden. Wer lieber direkt in die Nut wickelt wie für die Kastenfalle geplant, lässt den Träger weg und sichert den Draht mit Klebeband.
- **Elektronikhalter an der rechten Plattenkante:** Lesemodul unter einer Haube direkt am Kabelaustritt, 9-V-Block mindestens 15 cm von der Wicklung entfernt (Regel aus [08](08-erkennung-und-chippruefung.md)). Die Zuleitung läuft verdeckt aus der Nut in den Halter. Schrauben 3,5 × 20 in die Plattenkante, am besten aus Messing, mindestens 6 cm von der Wicklung.
- **Napfmarken 0, 5 und 10:** Napfmitte 0, 5 und 10 cm hinter der Antennenmitte. Die Spule liest vor dem Napf, nicht darunter ([08](08-erkennung-und-chippruefung.md#antenne-im-boden-am-napf)).
- **Chipwinkel:** gedruckter Halter für den Test-Transponder. Je nach Auflagefläche liegt der Chip waagerecht, 30°, 60° geneigt oder senkrecht, die Chipmitte immer 10 mm über der Unterlage.

CAD, Druckteile und Fräsplan: [`cad/ChipLeser_Fraestest`](../cad/README.md#chipleser_fraestest), Zeichnung in [`Fraesplan.pdf`](../cad/ChipLeser_Fraestest/fraesplan/Fraesplan.pdf).

## Was das Modell erwartet

Gerechnet mit `python3 fraestest.py` in [`sim/`](../sim/). Antennenmitte im Ursprung, die Katze kommt von vorn. Zonen und Annahmen wie in [08](08-erkennung-und-chippruefung.md): Nacken beim Fressen 8–15 cm vor der Napfmitte und 9–16 cm hoch, Kopf gesenkt.

**Lesekarte:** Höhe der Chipmitte über der Platte, in der der Chip beim Absenken von oben zuerst gelesen wird, in cm. Messpunkte P1 bis P5 auf der Mittellinie (Mitte, halb zum Rand, vorderer Rand, 3 und 6 cm davor), P6 liegt 4 cm links von P1.

| Platte R | P1 | P2 | P3 | P4 | P5 | P6 |
|---|---|---|---|---|---|---|
| X ab Vorderkante (mm) | 270 | 245 | 220 | 190 | 160 | 270 |
| Chip senkrecht | 17,2 | 16,9 | 15,9 | 13,1 | 3,7 | 16,4 |
| längs waagerecht | 0 | 9,9 | 11,9 | 12,5 | 11,7 | 0 |
| längs 30° geneigt | 13,1 | 14,6 | 15,1 | 14,6 | 12,9 | 12,1 |
| quer waagerecht | 0 | 0 | 0 | 0 | 0 | 11,3 |

| Platte K | P1 | P2 | P3 | P4 | P5 | P6 |
|---|---|---|---|---|---|---|
| X ab Vorderkante (mm) | 270 | 230 | 190 | 160 | 130 | 270 |
| Chip senkrecht | 20,2 | 19,6 | 17,3 | 12,8 | 4,2 | 19,6 |
| längs waagerecht | 0 | 12,1 | 14,3 | 14,4 | 13,4 | 0 |
| längs 30° geneigt | 15,2 | 17,3 | 17,5 | 16,6 | 14,5 | 14,4 |
| quer waagerecht | 0 | 0 | 0 | 0 | 0 | 12,1 |

- **Genau über der Mitte steht das Feld senkrecht.** Ein waagerechter Chip wird dort nicht gelesen, ein senkrechter am höchsten. Das ist ein einfacher Gegentest für die Messung.
- **„Geneigt“ heißt:** Das vordere Ende des Chips zeigt zum Napf hin nach unten, wie im Nacken einer Katze mit gesenktem Kopf.
- **Platte R an P1, Chip senkrecht, ist die Freifeld-Reichweite:** gemessene Höhe plus 0,75 cm Einbautiefe. Holz ändert das Feld nicht. Weicht der Wert vom freien Aufbau ab, liegt es an Metall, Untergrund oder Abstimmung.
- **Platte K liest laut Modell rund 17 % höher als Platte R.** Misst sie deutlich weniger, führt der Ring weniger Strom als die Originalantenne (Induktivität, Abstimmung, Drahtwiderstand).

**Napf:** Anteil der Nackenpositionen beim Fressen mit Feldreserve ≥ 1, in Klammern mit dem Chip 3–6 cm links der Körpermitte.

| Napfmarke | Platte R | Platte K |
|---|---|---|
| 0 | 35 % (29 %) | 85 % (79 %) |
| **5** | **69 %** (62 %) | **99 %** (97 %) |
| 10 | 55 % (46 %) | 83 % (77 %) |

Die beste Stelle liegt laut Modell bei 5,5–7 cm, also nahe Marke 5.

**Was ein Messwert bedeutet.** Die Händlerangabe ist ungeprüft, das Modul liest vermutlich weniger weit. Dann schrumpft alles zusammen:

| Platte R an P1, senkrecht | Platte K an P1 (Erwartung) | Fressen R / K (Marke 5) | Nacken wird gelesen bis R / K | Kastenfalle: Dach + Bodenspule Ø 20 |
|---|---|---|---|---|
| 8 cm | 8,6 cm | 0 % / 0 % | 4,5 / 6 cm | 0 % |
| 10 cm | 11,2 cm | 0 % / 4 % | 6,5 / 8,5 cm | 6 % |
| 12 cm | 13,8 cm | 8 % / 30 % | 8,5 / 10,5 cm | 46 % |
| 14 cm | 16,2 cm | 30 % / 59 % | 10,5 / 13 cm | 94 % |
| 16 cm | 18,7 cm | 55 % / 87 % | 12,5 / 15,5 cm | 100 % |
| 17,2 cm (Händlerangabe) | 20,2 cm | 69 % / 99 % | 14 / 17 cm | 100 % |

- **„Nacken wird gelesen bis“:** So hoch darf der Nacken über der Platte liegen, damit noch die Hälfte der Positionen gelesen wird.
- **Folge:** Liest die Platte R den senkrechten Chip über der Mitte nur bis etwa 10 cm, wird beim Fressen laut Modell nichts gelesen. Die Lesekarte zeigt also vorab, ob der Fresstest etwas bringen kann. Sie liefert auch dann ein Ergebnis, wenn keine Katze gelesen wird.
- Die Tabelle gilt für die Chipgröße, mit der gemessen wurde. Mini-Chips (1,4 × 8 mm) reichen weniger weit als 2 × 12 mm.

**Untergrund:** Metall unter der Platte drückt das Feld weg (ungünstigster Fall, geschlossene Fläche).

| Metall unter der Platte | R senkrecht an P1 | K senkrecht an P1 | Fressen R / K (Marke 5) |
|---|---|---|---|
| keins | 17,2 cm | 20,2 cm | 69 % / 99 % |
| 10 cm | 16,6 cm | 19,2 cm | 63 % / 94 % |
| 5 cm | 15,7 cm | 17,9 cm | 52 % / 80 % |
| 2 cm | 14,3 cm | 15,9 cm | 32 % / 56 % |
| 1 cm | 13,2 cm | 14,5 cm | 20 % / 41 % |
| direkt darunter | 11,4 cm | 12,0 cm | 5 % / 12 % |

Stören können Blechtische, Gitterroste und **Alufolie in der Trittschalldämmung** unter Laminat oder Parkett: Sie liegt nur etwa 1 cm unter der Platte. Ob der eigene Boden stört, zeigt Schritt C unten.

## Bauen

Reihenfolge und Maße stehen im [Fräsplan](../cad/ChipLeser_Fraestest/fraesplan/Fraesplan.pdf), die Druckteile in [`cad/README`](../cad/README.md#chipleser_fraestest).

1. **Messen und eintragen:** Antenne (außen, Breite und Dicke der Wicklung, Länge der Zuleitung), Bauhöhe des Moduls, Fräser. Werte oben im Fusion-Skript eintragen, `python3 pruefen.py`, `python3 trockenlauf.py` und `python3 fraesplan.py` laufen lassen.
2. **Originalantenne vermessen:** Gleichstromwiderstand und Induktivität mit Zuleitung (LCR-Meter). Beides fehlt bisher und ist das Ziel für den Ring.
3. **Drucken,** den Spulenträger zuerst.
4. **Ring wickeln:** Spulenträger auf den Wickelkern stecken, mit zwei Streifen Klebeband gegen Verdrehen sichern. Anfang 25 cm stehen lassen, 43 Windungen Kupferlackdraht 0,3 mm locker wickeln, Ende 25 cm. Wicklung an sechs Stellen mit Klebeband sichern, Anfang und Ende verdrillen.
5. **Abgleichen:** Windungen abnehmen, bis die Induktivität der Originalantenne möglichst genau erreicht ist. Eine Windung ändert sie um rund 5 %. Der Widerstand sollte nicht über dem der Originalantenne liegen, sonst dickeren Draht nehmen (`draht_d`, der Bericht prüft den Wickelraum). Ohne LCR-Meter: mit 43 Windungen anfangen, Windung für Windung abnehmen und jedes Mal die Lesehöhe über der Mitte oder die Spannung der Feldsonde ([06](06-testplan.md#magnetfeld-messen-mit-einer-feldsonde)) notieren. Das Maximum ist die beste Abstimmung.
6. **Fräsen** nach Blatt 2 und 3. Vor der Kreisnut eine Probenut in ein Reststück fräsen und den Spulenträger einlegen. Tiefe am Reststück einstellen, lieber 0,5 mm zu tief als zu flach.
7. **Einbauen** nach Blatt 5, Elektronikhalter anschrauben, Zuleitung in Nut und Kabelschlitz legen, Haube aufsetzen, Nuten und Kabelkanal abkleben. Oberseite nach Blatt 4 anzeichnen.

Die Zuleitung der gekauften Antenne muss ca. 14 cm weit reichen. Ist sie kürzer, mit verdrillter Litze verlängern. Die Zuleitung gehört zum Schwingkreis, deshalb die Lesehöhe frei auf dem Tisch vorher und nachher vergleichen. Das ist zugleich ein Messwert für die Kastenfalle, dort wird die Zuleitung der Bodenspule rund 50 cm lang.

## Messen

### Vorbereitung

- **Versorgung nur aus Batterie oder Akku direkt am Modul** (Befund 12.11.2026). Spannung am Modul unter Last zu Beginn und am Ende notieren: Ein 9-V-Block sinkt bei 120 mA schnell, die Reichweite sinkt vermutlich mit. Wenn vorhanden, zusätzlich mit 2S-Akku (7,2 V) messen, so wird die Kastenfalle versorgt.
- **Nur ein Modul eingeschaltet.** Die andere Platte mindestens 1 m entfernt, besser ihre Antenne abgeklemmt.
- **Dasselbe Modul für beide Platten,** wenn sich die Antennen umklemmen lassen. Sonst misst der Unterschied zwischen den Modulen mit. Gegenprobe: Modul 2 an der Originalantenne.
- **Kein Metall im Umkreis von 30 cm,** auch nicht unter der Platte. Napf aus Kunststoff oder Keramik.
- **Anzeige:** die LED des Moduls. Für ein Protokoll mit Zeitstempel den ESP32 mit der [Tischtest-Firmware](../firmware/tischtest/README.md) anschließen (TXD über den Spannungsteiler, GND gemeinsam), im seriellen Monitor `fenster 3600` und `start`. ESP32 an einer Powerbank oder am Laptop im Akkubetrieb, mindestens 50 cm von der Antenne. Einmal prüfen, ob die Lesehöhe mit und ohne angeschlossenen ESP32 gleich ist.
- **Das Modul meldet eine Nummer nur einmal je Annäherung** (Messung 07.11.2026). Vor jedem Versuch muss der Chip das Feld verlassen haben.

### A – Antennen frei auf dem Tisch (Testplan Schritt 19)

Vor dem Einbau, auf Holz oder Karton. Chip senkrecht über der Antennenmitte, langsam von oben absenken (ca. 1 cm/s), Höhe der ersten Lesung notieren, dreimal. Für die Originalantenne ist das die Freifeld-Reichweite, für den Ring der Vergleichswert zu Schritt B.

### B – Lesekarte in der Platte (Schritt 20)

1. Chip in den Chipwinkel legen und mit Klebeband sichern, den Winkel an einen Holzstab oder ein Kunststofflineal kleben. Kein Metall, kein Stahlmaßband.
2. Ein Kunststofflineal senkrecht an den Messpunkt stellen. Den Chip aus mindestens 40 cm Höhe langsam absenken, bis die Lesung kommt. Höhe der Chipmitte ablesen (Unterkante Chipwinkel + 10 mm).
3. Je Messpunkt P1 bis P6 und je Lage dreimal, den mittleren Wert eintragen. Lagen: senkrecht, längs waagerecht, längs 30° geneigt (vorderes Ende nach unten zum Napf), an P6 auch quer.
4. Tabelle in [06](06-testplan.md#frästest-gemessen).

Mindestprogramm, wenn die Zeit knapp ist: P1 senkrecht und P3 längs 30° geneigt, an beiden Platten.

### C – Untergrund und Einflüsse (Schritt 21)

P1 senkrecht an einer Platte, jeweils nur eine Sache ändern:

- auf dem Boden des Testraums und auf einem 20 cm hohen Karton. Gleiche Höhe heißt: Der Boden stört nicht.
- mit frischer und mit gebrauchter Batterie (Spannung notieren).
- mit und ohne ESP32.
- Platte R: gegen den Wert aus Schritt A plus 0,75 cm.

### D – Fresstest mit den Katzen (Schritt 22)

**Nur unter Aufsicht.** Die Katze nicht festhalten und nicht hinschieben.

1. **Je Katze notieren:** Chipnummer, Lage des Chips (ertasten), Nackenhöhe beim Fressen. Dafür ein Foto von der Seite mit einem Kunststofflineal neben dem Napf. Die Annahme 9–16 cm ist ungeprüft.
2. **Aufstellen:** Platte mit der Hinterkante an eine Wand, links und rechts je ein Karton im Abstand der Plattenbreite, damit die Katze von vorn kommt wie in der Falle. Napf auf eine Marke.
3. **Ein Besuch:** Die Katze kommt von vorn und frisst mindestens 30 s. Notieren: gelesen ja oder nein, Zeit vom ersten Bissen bis zur Lesung (Zeitstempel des ESP32 oder Stoppuhr), Haltung (steht, hockt, schräg).
4. **Je Platte und Napfmarke mindestens 5 Besuche je Katze,** Marken in wechselnder Reihenfolge. Kleine Portionen geben viele Besuche.
5. Zusätzlich einmal mit flachem Teller statt Napf: Der Kopf ist dann tiefer.

Kommt keine Lesung, obwohl die Lesekarte passt: Lage und Größe des Chips der Katze prüfen (Handlesegerät, Tierarzt), den Napf in kleinen Schritten verschieben und die Nackenhöhe nachmessen.

## Auswerten

```bash
cd sim
python3 fraestest.py --hoehe 12      # Platte R, P1 senkrecht: gemessene Höhe in cm
python3 fraestest.py --reichweite 13 # oder die Freifeld-Reichweite aus Schritt A
```

Das Skript rechnet Lesekarte, Napftabelle und Nackenhöhe mit dem Messwert neu und zeigt am Ende die Zeilen der Kastenfalle (`vergleich.py --boden`) mit derselben Kalibrierung.

1. **Lesekarte gegen das Modell:** Stimmen die übrigen Punkte und Lagen der Platte R mit der neu gerechneten Karte überein, trägt das Feldmodell. Größere Abweichungen: Chip schief, Metall, Untergrund.
2. **Platte K gegen Platte R:** Liegt K beim Erwartungswert, stimmt die Annahme „gleiche Induktivität, gleicher Strom“. Liegt K klar darunter, zuerst Induktivität, Widerstand und Abstimmung des Rings prüfen. Bleibt es dabei, das Verhältnis in `sim/` als Faktor für selbst gewickelte Spulen eintragen und [05](05-antenne.md) und [08](08-erkennung-und-chippruefung.md) anpassen.
3. **Fresstest gegen die Vorhersage:** Anteil der Besuche mit Lesung je Napfmarke gegen die Napftabelle. Die gemessene Nackenhöhe ersetzt die Annahme in `sim/`.
4. **Für die Kastenfalle:** Die letzte Tabelle des Skripts zeigt, was Dachantenne und Bodenspule mit dem gemessenen Modul leisten. Danach die Antenne wählen (offene Entscheidung 4).
5. Alle Werte in [06](06-testplan.md#frästest-gemessen) eintragen.

## Sicherheit

- **An den Antennenanschlüssen liegt im Betrieb eine hohe Wechselspannung** (geschätzt bis etwa 150 V). Lötstellen isolieren, Haube aufsetzen, Nuten und Kabelkanal abkleben. Kein Kabel darf lose liegen.
- Druckkanten und Plattenkanten entgraten. Die Haube steht 11 mm über die Plattenoberseite.
- Nach dem Test die Batterie abziehen. Die Station nicht unbeaufsichtigt eingeschaltet stehen lassen.
- Futter nicht direkt auf rohe Spanplatte, sie lässt sich nicht reinigen.

## Was der Test nicht zeigt

- **Kein Dach, keine Wände:** In der Kastenfalle duckt sich die Katze unter dem 25 cm hohen Dach, hier nicht. Die Haltung am Napf kann abweichen.
- **Hereinlaufen:** Die Antenne im Boden liest nur am Napf. Was die Dachantenne beim Hereinlaufen leistet, zeigt erst die Messung am Kasten ([06](06-testplan.md), Schritt 11).
- **Chip der eigenen Katzen:** Größe und Lage sind nicht frei wählbar. Der Test-Transponder am Stab bleibt die Referenz.
- **Verguss und Nässe:** Die Bodenspule der Kastenfalle wird vergossen, hier bleibt alles lose.

## Annahmen, vor dem Bau prüfen

- `ant_a`, `ant_w`, `ant_d` (100 × 100, Wicklung 6 × 3 mm): geschätzt, messen. Die Tasche folgt daraus.
- Zuleitung der gekauften Antenne: mindestens ca. 14 cm.
- `nut_b` = 5 mm: Fräser für die Kreisnut. Der Spulenträger ist 4 mm dick und hat 0,5 mm Luft je Seite. Der Radius des Fräszirkels muss auf etwa ±0,4 mm stimmen, deshalb die Probenut.
- `mod_bauhoehe` = 12 mm: Bauteile über der Platine des Moduls, bestimmt die Höhe der Haube.
- Induktivität und Widerstand der Originalantenne: ungemessen. Die 39 Windungen gelten für 580 µH.
- Nacken beim Fressen 9–16 cm hoch und 8–15 cm vor der Napfmitte: Annahme der Simulation, am eigenen Tier nachmessen.
