# CAD – Fusion-Skripte

Python-Skripte für Autodesk Fusion. Jedes Skript liegt mit seiner `.manifest`-Datei in einem eigenen Ordner und legt beim Ausführen ein neues Dokument an.

Installation auf dem Mac: Ordner nach `~/Library/Application Support/Autodesk/Autodesk Fusion 360/API/Scripts/` kopieren, dann *Dienstprogramme → Skripte und Zusatzmodule → Ausführen*.

## ChipLeser_Pruefstand

Tischaufbau für FDX-B-Lesemodule (Testplan Schritt 1 und 2, [`docs/06`](../docs/06-testplan.md)). Ab Rev. 5 für das Modul der WL-134-Bauart (ZOCORFID ZC-134) mit der großen Antenne (Händler: 97 × 97 mm, Antennennut ab Rev. 6 **100,5 mm** lang): Die Elektronik sitzt auf einem eigenen Träger, weil die Schiene sonst nicht auf den A1 passt und die Leiterplatten zu dicht an der großen Spule lägen.

```
   Elektroniktraeger (frei stehend)   Pruefstand
  ┌───────────────────┐                 ║ Antenne steht     Schlitten mit Transponder
  │ ESP32       Modul │    Zuleitung    ║ ◄── d ──►  ┌─┐
  │ ▢   ▢      ┌────┐ │ ─────────────── ║            │+│  Kreuznut: längs / quer
  │ ▢   ▢      └────┘ │                 ║            └─┘
  └───────────────────┘                 ║  ════ Skala 15–200 mm ════
```

| Körper | Druck | Hinweis |
|---|---|---|
| `Pruefstand` (250 × 120,5 mm) | flach, PLA | passt auf den A1, Skala ist eingraviert |
| `Schlitten` | **auf der Stirnseite** (Seite zur Antenne) liegend | so braucht der Zeiger keine Stützen |
| `Elektroniktraeger` (81 × 66 mm) | flach, PLA | mit Eckauflagen und Domen, nicht mit dem Prüfstand verbunden |
| `Bohrlehre_ESP32` (ausgeblendet) | nur bei einem anderen Board nötig | Lochbild des ideaspark-Boards ist bestätigt |

**Umbau von Rev. 3:** Neu gedruckt werden `Pruefstand`, `Schlitten` und `Elektroniktraeger`, denn das WL-134 passt nicht in die 26-mm-Tasche der alten Platte. Der ESP32 darf auf der alten Platte bleiben, und das Testmodul mit der 74 × 54-mm-Antenne lässt sich dort weiter messen (Skala bis 145 mm). Stand Rev. 3: `git show a510380:cad/ChipLeser_Pruefstand/ChipLeser_Pruefstand.py`.

**Umbau von Rev. 5:** Neu gedruckt werden `Pruefstand` (Antennennut 100,5 statt 97,4 mm, in der alten bog sich die Antenne) und `Elektroniktraeger` (Modultasche 33,4 statt 36,4 mm). Der `Schlitten` bleibt, Skala und Chiphöhe sind gleich.

**Annahmen, vor dem Druck am Teil prüfen** (alle als Parameter unter *Ändern → Parameter*):

- `ant_d` = 3 mm: **geschätzt, unbedingt messen.** Die Nut wird `ant_d` + 0,4 mm breit.
- `nut_l` = 100,5 mm (Vorgabe 08.11.2026): Länge der Antennennut von Pfosten zu Pfosten. Bei 97,4 mm (Rev. 5) bog sich die Antenne. Halter und Plattenbreite folgen daraus.
- `ant_h` = 97 mm (Händler): bestimmt nur die Chiphöhe (Antennenmitte), nachmessen. Ein Foto des Händlers nennt 100 mm, dann sitzt der Chip 1,5 mm zu tief.
- `mod_b` = 33 mm laut Nutzer (Händler: Text 35 × 36 mm, Foto 33 × 33 mm). Die Tasche ist quadratisch und wird 33,4 × 33,4 mm groß.
- ESP32-Lochbild Mitte zu Mitte: `esp_abst_b` × `esp_abst_l` = **26,8 × 53,8 mm**, mit der Bohrlehre (Rev. 2) am echten Board bestätigt. Rev. 1 hatte 27,0 × 54,0 mm, das war ca. 0,2 mm zu groß.
- `esp_hoehe` = 20 mm: Platz unter dem ESP32 für Stiftleisten mit aufgesteckten Dupont-Buchsen. Ohne Stiftleisten nach unten reichen etwa 5 mm.
- `esp_kernloch` = 2,2 mm für M2,5 selbstschneidend (4 Schrauben, ca. 6 mm lang). Für M3 auf 2,6 mm stellen.

**Lesemodul einsetzen (ab Rev. 5):** Die Platine liegt mit der **Bauteilseite nach oben** auf vier Eckauflagen, darunter bleiben 12 mm frei. Rastarme gibt es nicht mehr, weil Tantal-Elkos und Quarz bis an die Platinenkanten reichen (Händlerfotos). Mit kleinen Stücken doppelseitigem Klebeband auf den Auflagen fixieren. ANT1/ANT2 zur Antenne, die vier Anschlüsse (+5-9V, RXD, TXD, GND) zum ESP32. Belegung und Versorgung: [`firmware/tischtest`](../firmware/tischtest/README.md#lesemodul-wl-134-antenne-97--97-mm).

**Messen:**

1. Antenne von oben in die Nut stecken, die Lötstelle der Zuleitung nach oben (die Pfosten halten nur die untere Hälfte). Den Träger so weit hinter die Antenne stellen, wie die Zuleitung reicht, möglichst mindestens 15 cm. Die Zuleitung gehört zum Schwingkreis, also Länge wie geliefert lassen, verdrillt führen und nicht bewegen. Die Kabel vom Modul zum ESP32 dürfen länger sein.
2. Transponder in die Kreuznut legen: **längs** (in Achsrichtung, wie der Chip im Katzennacken) oder **quer**. Ohrmarken liegen laut Händler bei über 36 cm, das geht über die Skala hinaus.
3. Schlitten von weit weg langsam heranschieben, bis die Nummer kommt. Der Wert an der **Hinterkante des Zeigers** ist der Abstand Chipmitte bis Antennenebene.
4. Ergebnis in `docs/06-testplan.md` eintragen. Metall (Schraubendreher, Handy, Messleitungen) beim Messen von der Antenne fernhalten.

## ChipLeser_Katzentest

Halter für den Lesetest an einer Katze (Rev. 1). Ein einziges Druckteil mit dem Antennenhalter und dem Modulhalter vom Prüfstand (Rev. 6) und einem Köcher für einen 9-V-Block. Keine Messschiene, kein ESP32: Das Modul läuft allein an der Batterie, eine Lesung zeigt die LED auf dem Modul.

```
   9-V-Block  Modul        Zuleitung zwischen den Rippen         Antenne   Katze
  ┌──────────────────────────────────────────────────────────┐    ║
  │ ┌──┐   ┌────┐                                            ├────╫───┐
  │ │▒▒│   │    │ ════════════════════════════════════════   │    ║   │  ◄──
  │ └──┘   └────┘                                            ├────╫───┘
  └──────────────────────────────────────────────────────────┘    ║
     ◄──────────────── 150 mm (elek_abst) ─────────────────►
```

| Körper | Druck | Hinweis |
|---|---|---|
| `Katzentest` (243 × 120,5 × 57 mm) | flach, PLA, ohne Stützen | passt auf den A1 |

**Vor dem Druck prüfen** (alle Maße als Parameter):

- `elek_abst` = 150 mm: Abstand von der Antennenebene bis zur Modultasche. Die Zuleitung der Antenne muss so weit reichen, ihre Länge bleibt wie geliefert. Ist sie kürzer, `elek_abst` verkleinern. Modul und Batterie stören die Antenne umso mehr, je näher sie stehen.
- `bat_b`, `bat_t`, `bat_l` = 26,5 × 17,5 × 48,5 mm: Höchstmaße eines 9-V-Blocks. Der Köcher ist 38 mm tief, die Batterie steht aufrecht mit den Kontakten oben und schaut 10,5 mm heraus. Zum Herausnehmen gibt es Griffmulden in den breiten Wänden und ein Loch in der Platte.
- `nut_l`, `ant_d`, `mod_b`: wie am Prüfstand Rev. 6.

**Anschluss:** 9-V-Batterieclip mit Plus an `+5-9V` und Minus an `GND`. `TXD` und `RXD` bleiben frei. Ausgeschaltet wird durch Abziehen des Clips. Beim Aufstecken kann der Clip kurz verkehrt herum Kontakt bekommen. Eine Schottky-Diode (z. B. 1N5817) in der Plusleitung schützt das Modul davor. Laut Händler zieht das Modul 120 mA, ein Alkali-Block hält damit grob zwei Stunden (Schätzung, ungemessen).

**Test an der Katze:**

1. **Sicherheit zuerst:** Nur unter Aufsicht testen, die Katze nicht festhalten. Lötstellen und Antennenanschlüsse mit Schrumpfschlauch oder Isolierband abdecken, dort liegt im Betrieb eine hohe Wechselspannung (geschätzt bis etwa 150 V). Die Zuleitung am Pfosten herunterführen und zwischen den Rippen festkleben, damit kein Kabel lose hängt. Druckkanten entgraten.
2. **Aufstellen:** Der Chip liegt längs zur Wirbelsäule. Die Antenne liest am besten, wenn die Katze auf sie zuläuft. Also den Napf direkt vor die Antenne stellen, Modul und Batterie zeigen von der Katze weg.
3. **Höhe:** Die Antennenmitte liegt 55,5 mm über dem Boden. Sitzt der Nacken beim Fressen höher, den Halter auf einen Holzklotz oder ein Buch stellen, nicht auf Metall.
4. **Abstand:** Nacken und Antenne so nah wie möglich, am besten unter 10 cm. Laut Modell (ungemessen) ist die Feldreserve dort etwa 4,5, bei 15 cm nur noch 1,6.
5. Ergebnis in `docs/06-testplan.md` eintragen: Abstand, Höhe, Haltung der Katze, ob die LED geblinkt hat.

## Kastenfalle

Mechanik-Modell der **eigenen Kastenfalle** (Rev. 13), innen 750 × 250 × 250 mm. Konzept, Zuschnittliste und offene Punkte stehen in [`docs/07`](../docs/07-kastenfalle.md), der Chip-Leser außen am Kasten in [`docs/08`](../docs/08-erkennung-und-chippruefung.md).

```
  Tür  Stirnbrett  Halter  Magnet (auf dem Dach)
   ║    ┃          ┌─┐ ┌──────┐
 ──╫────┨──────────┼─┼─┤      │   gespannt: Stift durch das Stirnbrett ins Loch der Tür
   ║    ┃          └─┴─┴──────┘   zu: Stift liegt 2,5 mm über der Türoberkante
   ║    ┣━━━━━━━━━━━━━━━━━━━━━━━ Dach
```

**Aufbau im Browser** (ab Rev. 11): Jedes Teil ist eine eigene Komponente mit genau einem Körper, gleich benannt. Die Teile liegen in fünf Gruppen: `Geruest_Spanplatte`, `Polycarbonat`, `Druckteile`, `Kaufteile` und `Referenz` (alle `REF_`-Platzhalter). Alle Komponenten sitzen unverschoben im Ursprung der Falle und sind fixiert. Bewegt wird nur über die Parameter.

**STEP-Export:** Oben im Skript `STEP_EXPORT = True` setzen. Dann schreibt der Lauf je Teil eine Datei (`Boden.step`, `Fuehrung_vorn_links_1.step`, …), dazu die ganze Falle als `Kastenfalle.step`, nach `~/Desktop/FusionExport/Kastenfalle` (`EXPORT_ORDNER`). Die `REF_`-Platzhalter bekommen keine eigene Datei, die ausgeblendete Bohrlehre schon. Jedes Teil liegt in seiner Datei dort, wo es in der Falle sitzt, im Slicer also erst auf die Druckfläche legen. Standard ist aus, damit nicht jeder Lauf auf die Festplatte schreibt.

**Zuschnitt-Zeichnungen Polycarbonat:** [`Kastenfalle/zuschnitt/Zuschnitt_Polycarbonat.pdf`](Kastenfalle/zuschnitt/Zuschnitt_Polycarbonat.pdf) (A4 quer, 5 Blätter: Bestellliste, Dach, Seitenwand links, Seitenwand rechts, Tür) und je Teil eine DXF 1:1 für Händler mit CNC. Alle Bohrungen als Koordinaten ab der linken unteren Ecke der Ansicht, Ansicht = Außenseite (UV-Schutz). Die Seitenwände sind Spiegelbilder, bei beidseitig UV-geschützter Platte sind sie gleich. Das Riegelloch der vorderen Tür wird nicht bestellt, sondern beim Einbau gebohrt. **Zuschnitt-Zeichnungen Spanplatte:** [`Kastenfalle/zuschnitt/Zuschnitt_Spanplatte.pdf`](Kastenfalle/zuschnitt/Zuschnitt_Spanplatte.pdf) (6 Blätter: Zuschnittliste, Boden, Boden Unterseite, Stirnbrett, Heckbrett, Oberholm) mit Türöffnung, Nuten (Breite, Tiefe, Seite, gestoppte Enden), Sacklöchern und der Kreisnut der Bodenspule, alle Maße ab dem Nullpunkt der Ansicht. Die Unterseite des Bodens hat ein eigenes Blatt, damit beim Fräsen nichts gespiegelt werden muss. Beide Sätze erzeugt `python3 Kastenfalle/zuschnitt.py` (nur Python, liest Maße, Nuten und Bohrungen direkt aus dem Fusion-Skript). Nach Änderungen am Modell neu erzeugen; das PDF entsteht aus der HTML-Datei über „Drucken → Als PDF“ (A4 quer, ohne Ränder).

| Teil (Komponente) | Material | Hinweis |
|---|---|---|
| `Boden`, `Stirnbrett`, `Heckbrett`, `Oberholm_*` | Spanplatte 19 mm | Gerüst, selbst sägen, mit Nuten für das Polycarbonat. Im Boden unten die Kreisnut der Bodenspule und ihre Zuleitungsnut (`spule_*`, ab Rev. 13) |
| `Dach`, `Seitenwand_*`, `Tuer`, `Tuer_hinten` | Polycarbonat 4 mm | Zuschnitt, im Modell durchsichtig. Seitenwände ringsum in Nuten, ohne Schrauben; Dach eingerückt aufgelegt, Schraublöcher Ø 7 (Bohrplan in [`docs/07`](../docs/07-kastenfalle.md#bohrplan)); beide mit Lüftungslöchern. Jede Tür ist eine einzelne Platte, hinten ohne Riegelloch. Geschlossen steht sie auf dem Anschlag in den Führungen, 25 mm über dem Boden, ohne Schwelle davor ([`docs/07`](../docs/07-kastenfalle.md#schwanzschutz-nachrechnung)) |
| `Fuehrung_vorn_links_1` … `Fuehrung_hinten_rechts_2` | PETG | Führungsschienen mit Schlitz für die Türen, je Seite in Abschnitte geteilt, die auf den A1 passen (Anzahl beim Skriptlauf). Hinten mit Löchern für die Steckbolzen. Flach auf der Rückseite drucken |
| `Magnethalter` | PETG | auf dem Dach hinter dem Stirnbrett |
| `Riegelstift` | Stahl Ø 5 | |
| `Steckbolzen_links`, `Steckbolzen_rechts` | Stahl Ø 5 | Riegel der hinteren Tür per Hand, Stellung `steck_z` |
| `REF_Hubmagnet`, `REF_Napf` | | nur Platzhalter zum Prüfen der Lage |
| `REF_Antenne_Dach` | | Chip-Leser Stufe 1: Antenne 100 × 100 mm außen auf dem Dach, Mitte 500 mm hinter dem Stirnbrett (Simulation `--kasten`) |
| `REF_Bodenspule` | Kupfer | Chip-Leser Stufe 1: Wickelbündel der Ringspule Ø 200 am Grund der Kreisnut in der Unterseite des Bodens (Simulation `--boden`, [`docs/07`](../docs/07-kastenfalle.md#bodenspule)) |
| `REF_Antenne_Seite_links` (ausgeblendet) | | Alternative zur Bodenspule: zweite 100 × 100-mm-Antenne außen an der linken Seitenwand |
| `REF_LS_A_*`, `REF_LS_B_*` | | Röhrchen der Lichtschranken außen vor den Bohrungen: A am Eingang, B am Napf |
| `REF_Rahmenspule` (ausgeblendet) | | Chip-Leser Stufe 2: Drahtführung außen um den Kasten. Ersetzt Dach- und Seitenantenne, im Modell überschneiden sie sich |
| `REF_Ring_Antenne` (ausgeblendet) | | Ring innen, entfällt, weil die Antennen außen sitzen. Nur zum Vergleich |
| `Bohrlehre_Magnethalter` (ausgeblendet) | PLA | Schraublöcher und Stiftmitte an der Rückseite des Stirnbretts zum Anzeichnen |

**Mechanik bewegen** (*Ändern → Parameter*):

- `tuer_unten` = `spalt_unten` schließt die Tür (sie steht dann auf dem Anschlag), `tuer_offen_unten` spannt sie wieder.
- Hintere Tür öffnen: `tuer_hinten_unten` = `tuer_offen_unten` und `steck_z` = `steck_offen_z` (Bolzen halten die Tür offen). Zu: `spalt_unten` und `stift_z`.
- `riegel_zug` = `riegel_hub` zieht den Stift zurück (Magnet bestromt).

Alle Maße sind Parameter und bauen das Modell live um. Die Türhöhe wird so berechnet, dass die geschlossene Tür `sperr_spalt` unter dem Stift endet. Ausnahme: Lüftungs- und Schraublöcher werden beim Skriptlauf verteilt, nach Änderungen das Skript neu ausführen.

**Lüftung:** `lueft_d` = 10 mm (Vorgabe: höchstens 30 mm, der Bericht warnt darüber). Die Löcher liegen in Reihen im Abstand `lueft_raster` (längs) und `lueft_raster_quer` (Dach, quer) und halten `lueft_rand` Abstand zu den Oberholmen. Die obere Reihe der Seitenwände rückt bei größeren Löchern automatisch nach unten.

**Nuten** (ab Rev. 5): `nut_t` (Tiefe), `nut_spiel` (Nutbreite = Plattendicke + Spiel), `nut_luft` (Luft am Nutgrund für die Wärmedehnung), `nut_wand` (Holz außen neben der Nut = Stoßschutz). Die Platten- und Holmmaße folgen daraus. Der Validierungsbericht nennt Nutmaße, Überstand und die Dehnung bei 40 K. Seitenantenne und Lichtschranken-Röhrchen sitzen auf dem Polycarbonat (`pg_aussen`), die Rahmenspule läuft außen ums Holz (`aussen_y`).

**Annahmen, vor dem Bau prüfen:**

- `mag_l`, `mag_b`, `mag_h`, `riegel_hub`: Der Hubmagnet ist noch nicht gewählt, die Werte sind Platzhalter. Nötig sind mindestens `riegel_hub_min` = 7 mm Hub (steht im Validierungsbericht). Die Riegelachse `stift_z` ergibt sich aus Dach, Halterboden und Magnethöhe, die Tür wird so hoch, dass sie geschlossen `sperr_spalt` darunter endet.
- `span_d` = 19 mm, `pg_d` = 4 mm: an die tatsächlich gekauften Platten anpassen.
- `napf_d` = 120 mm: an den echten Napf anpassen.
- `ant_w` = 6 mm, `ant_d` = 3 mm: Wickelbreite und Dicke der 100-mm-Antennen geschätzt, nachmessen. Die Halter kommen erst nach den Messungen am Kasten (Testplan Schritt 11) als eigenes Skript.
- `ant_x` = 500 mm, `ant_seite_z` = 120 mm: Lage aus der Simulation, nach der Messung anpassen. Die Seitenantenne muss zwischen den Lochreihen bleiben, die Dachantenne liegt auf `ant_dach_abst` = 5 mm Abstandshaltern über den Dachlöchern (der Bericht zählt sie).
- `ls_a_x` = 175 mm (A), `ls_abst` = 100 mm vor dem Heckbrett (B): Bohrungen Ø 9 für M8-Fassungen (`ls_loch`). Lässt das Polycarbonat 940 nm gut durch (Kamera-Test), können die Bohrungen entfallen.
- `fuehr_wand_h` = 3 mm, `fuehr_wand_v` = 4 mm, `fuehr_ueberlapp` = 12 mm: Führungsschiene. Für ein Alu-U-Profil die Wandstärken und den Schlitz an das Profil anpassen.
- `spalt_unten` = 25 mm: So viel bleibt unter der geschlossenen Tür frei, dort endet der Schlitz der Führung (`anschlag_z`). Die Tür wird um diesen Wert kürzer, damit der Riegel geschlossen weiter `sperr_spalt` über ihr liegt. Nicht kleiner machen, sonst wird der Schwanz eingeklemmt (`sim/schwanz.py`).
- `steck_d` = 5 mm, `steck_tief` = 8 mm: Steckbolzen der hinteren Tür, `steck_y` und `steck_offen_z` folgen daraus. Der Bericht prüft den Abstand zur Türecke und zu den Schrauben.
- `spax_l` = 25 mm, `spax_l_dach` = 20 mm, `pg_loch` = 7 mm: Spax 4 mm für Dach und Führungsschienen. Das Dach in die Oberholme nur mit 20 mm Länge, der Holm ist nur 19 mm dick. Die Dachschrauben liegen zwischen Holminnenkante und Nut. Der Bericht rechnet Einschraubtiefe und Rest bis zur Innenseite nach. `schraub_abst` = 150 mm ist der größte Abstand, `schraub_rand` = 30 mm der Abstand vom Ende.
- `rahmen_x` = 525 mm: Rahmenspule zwischen zwei Lochspalten der Seitenwände, der Bericht meldet die Luft zum nächsten Loch.
