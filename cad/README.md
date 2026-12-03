# CAD – Fusion-Skripte

Python-Skripte für Autodesk Fusion. Jedes Skript liegt mit seiner `.manifest`-Datei in einem eigenen Ordner und legt beim Ausführen ein neues Dokument an.

Installation auf dem Mac: Ordner nach `~/Library/Application Support/Autodesk/Autodesk Fusion 360/API/Scripts/` kopieren, dann *Dienstprogramme → Skripte und Zusatzmodule → Ausführen*.

## Standardblöcke: Material und Validierung

Jedes Skript enthält zwei Blöcke, die überall Zeichen für Zeichen gleich sind: `# --- Materialien (Standardblock …)` und `# --- Validierung (Standardblock …)`. Geändert wird nur in einem Skript, dann:

```bash
python3 cad/standardbloecke.py --von cad/Napfstation/Napfstation.py
```

Das übernimmt beide Blöcke in alle Skripte und testet sie mit einem nachgebauten Fusion (englische und deutsche Bibliothek, leere Bibliothek, Material ohne Dichte). Ohne `--von` wird nur verglichen und getestet.

**Materialien** (seit 27.11.2026, vorher blieben in Fusion alle Körper Stahl, weil der alte Block kein Material fand und das nicht meldete):

- Die Tabelle `MATERIALIEN` im Block nennt je Material die Dichte und die Suchnamen in der Fusion-Bibliothek. Fusion zeigt Material- und Eigenschaftsnamen in der Sprache der Oberfläche, deshalb gibt es englische und deutsche Suchnamen. Feste Material-IDs sind in der API-Doku nicht angegeben, nach ihnen wird nicht gesucht.
- PLA, PETG, Polycarbonat und Spanplatte sind Kopien von ABS. Findet sich ein Bibliotheksmaterial nicht (z. B. Ceramic), entsteht es ebenfalls als Kopie. Ist nicht einmal ABS zu finden, wird das bisherige Material des Körpers kopiert.
- Die Dichte wird immer auf den Tabellenwert gestellt. Dazu misst der Block am ersten Körper Masse durch Volumen (laut API in kg und cm³) und skaliert die Dichte im Verhältnis. Die Einheit der Dichte-Eigenschaft spielt dann keine Rolle. So stimmt die Masse auch dann, wenn nur die Optik nicht passt.
- Der Validierungsbericht zeigt je Körper Material und gemessene Dichte. Ganz oben stehen mit `!` Körper ohne Material, falsche Dichten (über 3 % daneben) und Materialien, die gar nicht zugewiesen werden konnten, dazu die geladenen Bibliotheken und einige Materialnamen. Ganz unten steht, aus welchem Bibliotheksmaterial jedes Material stammt. Nach dem ersten Lauf in Fusion diese Zeile prüfen und bei Bedarf die Suchnamen ergänzen.
- Neue Materialien in `MATERIALIEN` eintragen und mit `--von` verteilen. Die Skripte wählen ihr Material weiter über `MATERIAL_PRAEFIX` bzw. `MATERIAL_GRUPPEN`.

## Teststation

Teststation am Napf ([`docs/11`](../docs/11-teststation-napf.md)): `Teststation/laser.py` erzeugt den G-Code für den Diodenlaser (Materialtest, Passprobe, Rechtecknut, Umriss der Fräsnuten und die Stufen der zwei 20 mm tiefen Gruben in der Spanplatte; die Nut selbst fräst die Oberfräse), `Teststation/Teststation.py` die Druckteile (je Kipprichtung eine Abdeckung mit Schrägschlitz für die 45° geneigte Spule und Rand für die Silikonmatte, Elektronikbox). Anleitung in [`Teststation/README.md`](Teststation/README.md).

## Napfstation

Gedruckter Teststand am Napf ([`docs/12`](../docs/12-napfstation.md)): `Napfstation/Napfstation.py` erzeugt für den Napf des Entwicklers (unten Ø 75, oben Ø 105) den Sockel mit Napfmulde Ø 76 und der flach liegenden 97er-Antenne in einer Nut der Unterseite (seit Rev. 14 mit reichlich Spiel), den Antennendeckel (Rahmen mit Klemmrippen), die Elektronikbox hinter dem Napf mit Schacht für den VL53L0X und einer Montageöffnung für das Lesemodul (Antenne außen anlöten, Modul hindurchschieben, Schieber von innen), Deckel, zwei Distanzstücke und zwei kurze Seitenwände (Gang 180 mm breit, 113 mm tief, mit Schwalbenschwänzen an der Box). `python3 cad/Napfstation/Napfstation.py` prüft die Maße ohne Fusion. Mit `PASSPROBE = True` erzeugt das Skript stattdessen eine Passprobe (kleine Ausschnitte der Passungen, ein eigenes Dokument), `--passprobe` prüft sie ohne Fusion. Der Schalter `SOCKEL` wählt den Sockel (Rev. 16): `'flach'` ist seit Rev. 27 wieder Standard (der Keil wird nicht mehr gebraucht). `'tor'` (Rev. 25) stellt die runde Antenne senkrecht als Tor direkt vor den Napf, die Katze steckt den Kopf durch die Öffnung (Ø 118, Höhe `TOR_MITTE_Z`); Tor und flacher Sockel sind ein Teil (`Sockel_tor`, `Antennendeckel_tor`), auf der Vorderseite des Tors liegend drucken. `'keil'` (Rev. 23/24, nicht mehr gebraucht) legt die runde Antenne versteckt in einen Keil von vorn bis an die Box, Winkel `KEIL_NEIGUNG` (30°, 20–45°), der Napf steht seit Rev. 24 mitten im Ring auf einer Ablage, die Seitenwände reichen bis vorn (`Sockel_keil`, `Antennendeckel_keil`); dazu `MIT_VL53L0X = False` (Sensor erst einmal weggelassen). `'ring'` (Rev. 20) legt die runde Antenne Ø 130 schräg um den Napf, an der Box hoch, Winkel `RING_NEIGUNG` (20–45°, Start 30°): `Sockel_ring` mit drei Stützen, `Antennentraeger` und `Antennendeckel_ring` (der Napf steht flach in der Ringöffnung, für einen anderen Winkel nur den Sockel neu drucken). `'rund'` baut `Sockel_rund` und `Antennendeckel_rund` für dieselbe Antenne flach (vorn halbrund, Ringnut von unten), `'flach'` den Sockel der 97er-Antenne, `'geneigt'` den `Sockel_geneigt` (Rev. 15: dieselbe 97er-Antenne 25° geneigt in einem Schrägschlitz, hohe Kante vorn, Napf 20 mm höher, auf der Seite drucken). Alle passen zur gedruckten Box, nur der Sockel wird neu gedruckt. Seit Rev. 19 ist die Box 24 mm länger (innen 110 mm tief, für eine spätere Box): Die NP-F-Akkuplatte steht innen an der Rückwand auf zwei Stützen und wird mit einer M6-Schraube von außen durch die Rückwand verschraubt. Seit Rev. 22 wird der Deckel mit vier M3-Schrauben in Einschmelzgewinden (Dome an den Seitenwänden) festgeschraubt, dazu eine ausgeblendete `Bohrlehre_Deckel`. Unabhängig vom Sockel steckt mit `SEITE_ANTENNE = '97'` (Rev. 26, `True` gilt weiter) die 97er-Antenne senkrecht in der linken Seitenwand (`Seitenwand_links_antenne`, vorn 37 mm länger, Nut von außen, Lesemodul ZC-134 in einer Tasche im Füllstück, Loch Ø 8 zur Box) mit `Antennendeckel_seite`. `SEITE_ANTENNE = 'rund'` (Standard seit Rev. 27) baut stattdessen eine zweite linke Wand zum Tauschen mit der runden Antenne (`Seitenwand_links_rund`, 231,5 × 173 × 7 mm, Ringnut von außen, FK-134H flach in einer Tasche im Füllstück, dasselbe Loch zur Box) mit `Antennendeckel_seite_rund`; `None` die alte Wand. `--schnitt` zeichnet Schnitt und Draufsicht als SVG (`Napfstation/schnitt_<SOCKEL>.svg`, mit der Seitenantenne `schnitt_<SOCKEL>_seite.svg` bzw. `schnitt_<SOCKEL>_seite_rund.svg`).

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

## Chipdosen

Zwei kleine Dosen für die Test-Transponder 2 × 12 mm und 1,4 × 8 mm (Rev. 1, Wunsch 27.11.2026: dicht verschlossen, damit kein Chip herausfällt). `python3 cad/Chipdosen/Chipdosen.py` prüft die Maße ohne Fusion.

```
  Schnitt längs, Deckel eingedrückt (bündig)

  Kerbe ─┐                                  ┌─ Öse Ø 3
         ▼                                  ▼
       ┌─ ┬════════════ Deckel ═════════┬──┬ ┬──┐
       │  │       ┌───── Chip ─────┐     │  │ │  │
       └──┴───────┴────────────────┴─────┴──┴─┴──┘
```

| Körper | Maße | Druck |
|---|---|---|
| `Chipdose_2x12` | 32,8 × 20,3 × 6,0 mm, Tasche 13,5 × 2,6 × 2,4 mm | PETG, Unterseite aufs Bett, ohne Stützen |
| `Deckel_2x12` | 23,5 × 16 × 1,95 mm, 4 Klemmrippen | PETG, Gravur nach oben |
| `Chipdose_1_4x8` | 28,8 × 20,3 × 5,4 mm, Tasche 9,5 × 2,0 × 1,8 mm | wie oben |
| `Deckel_1_4x8` | 19,5 × 16 × 1,95 mm, 4 Klemmrippen | wie oben |
| `REF_Chip_…` | nur Ansicht | nicht drucken |

- **Verschluss:** Der Chip liegt längs in einer eigenen Tasche, der Deckel deckt sie ganz ab und wird bündig in die Vertiefung darüber gedrückt. Er hält mit Klemmrippen wie der Antennendeckel der Napfstation (Spalt 0,15 mm je Seite, Rippen drücken 0,15 mm, dort mit PETG bestätigt). Durch den Spalt passt kein Chip. Kein Metall, keine Schraube.
- **Öffnen:** an der Kerbe mit dem Fingernagel oder einem kleinen Schraubendreher heraushebeln, Chip auf ein Tuch kippen. Zu stramm: `DECKEL_PRESS` auf 0,1, zu lose: auf 0,2.
- **Messen mit Chip in der Dose:** Kunststoff dämpft 134,2 kHz nicht. Der lange Strich der Gravur zeigt Lage und Länge des Chips, der Querstrich die Chipmitte. Chipmitte 2,6 mm (2 × 12) bzw. 2,3 mm (1,4 × 8) über der Unterseite. Für die Kreuznut des Prüfstands den Chip herausnehmen.
- **Öse Ø 3** für eine Schnur, z. B. am Holzstab. Beim Messen keinen Schlüsselring aus Metall daran.
- **Vor dem Druck:** Chips mit der Schieblehre messen. Viele „2 × 12“ sind 2,12 × 12 mm, manche 12,5 mm lang; die Tasche (Ø + 0,6, Länge + 1,5) deckt das ab. Andere Maße in `CHIPS` oben im Skript eintragen.

## Gangstation

Teststand für die eigenen Katzen ([`docs/14`](../docs/14-gangstation.md), Rev. 4, 03.12.2026): Tor mit einer Spule 35 × 35 cm, **direkt in die Nut des Tors gewickelt** (Rev. 4: innere Nutecken R 2,5 `NUT_ECKE_R`, Außenmaß nicht mehr messen), Öffnung 318 × 326, dahinter ein Gang innen 350 × 350 mm und 428 mm lang, am Ende die Napfablage. Dach: die zwei Polycarbonatplatten 214 × 236 × 4 als Fensterstreifen in der Mitte, links und rechts Dachleisten mit Dachnut (Decke 45°, druckt ohne Stützen). Rev. 1/2 (25 cm, Türspule 222 × 244) in der Git-Geschichte, Commit `c5a4149`. `python3 cad/Gangstation/Gangstation.py` prüft Maße, Druckbett und mit numpy alle Teile auf Überschneidungen (ca. 1 min, `--schnell` ohne). `python3 cad/Gangstation/schnitte.py` zeichnet [`schnitte.png`](Gangstation/schnitte.png) (numpy, Pillow).

| Körper | Druck (PETG) | Hinweis |
|---|---|---|
| `Tor_unten_*`, `Tor_oben_*` (je 2, bis 190 × 183 × 30) | auf der Rückseite, Nut oben | acht Holzdübel 6 × 30: senkrecht in den Pfosten, quer in Schwelle und Balken. Vorn Nut 5 × 4,5 (innere Ecken R 2,5, die Spule wird darin gewickelt) und Vertiefung 10 × 1,5, Zuleitung oben rechts (von vorn), hinten Schlitze für die Wände. Kein Metall |
| `Deckel_*` (4) | flach | Klemmrippen wie beim Antennendeckel der Napfstation |
| `Boden_vorn_*`, `Boden_hinten_*` (4) | Platte unten | Randleisten mit Schlitz, hinten auch für die Rückwand |
| `Wand_*` (8, 4 mm) | flach | glatte Platten in Schlitzen. Alternativ je Seite eine zugeschnittene 4-mm-Platte 436 × 351, dann ohne die Seiten-H-Leisten |
| `Verbinder_*` (6) | stehend | H-Leisten zwischen unteren und oberen Platten (Seiten und Rückwand) |
| `Rueckwand_*` (4) | Außenseite unten | Platte mit Eckrippe, in deren Schlitz das Ende der Seitenwand steckt |
| `Dachleiste_*` (4, 70 × 18) | Schlitz nach unten | Wand steckt 15 mm von unten darin, innen die Dachnut (Platte 4,5 mm tief) |
| `Napfablage` | aufrecht | Napfmulde Ø 78 × 3 |
| `REF_*` | nicht drucken | |
| `Bohrlehre_Tor_*` (3, ausgeblendet) | nur bei Bedarf | Lage der Dübellöcher |

- Spiele: Schlitze 0,2 mm je Seite (`STECK_SPIEL`), Deckel wie die Napfstation. Zuerst `Tor_oben_rechts` als Passprobe (ein paar Windungen Draht und Deckel), dazu eine Wandplatte in H-Leiste und Randleiste.
- Teile werden in `teile()` als Listen von Quadern, Zylindern und yz-Profilen beschrieben. Daraus baut Fusion die Körper, und dieselbe Liste nutzt die Prüfung ohne Fusion.

## Wickelschablone

Schablone zum Wickeln selbst gemachter Rechteckspulen (Rev. 2). **`SPULE`** oben im Skript wählt die Spule: `'kastenfalle'` = Spule an der Türöffnung der Kastenfalle (Rev. 1, Wunsch 30.11.2026, [`docs/08`](../docs/08-erkennung-und-chippruefung.md#antenne-an-der-türöffnung)), Drahtmitte 222 × 244 mm, 30 Windungen Kupferlackdraht 0,3 mm, so gedruckt; `'vereinsfalle'` (Standard seit Rev. 2, 30.11.2026) = Spule 350 × 350 mm für ein Brett in der Türführung der Vereinsfalle ([`docs/05`](../docs/05-antenne.md#brett-mit-spule-in-der-türführung-test-ab-30112026)), 24 Windungen, Startwert 21 (für die Gangstation nicht mehr nötig, dort wird seit 03.12.2026 direkt in die Nut des Tors gewickelt). Nabe und Arme gehören zur Spulengröße (die Schlitze der Nabe zeigen zu den Ecken: 48,0° bzw. 45,0°), **die Kappen passen zu beiden**. Für eine andere Spule einen Eintrag in `SPULEN` anlegen. `python3 cad/Wickelschablone/Wickelschablone.py` prüft die Maße ohne Fusion. Taugt auch für die Probespule ([`docs/06`](../docs/06-testplan.md), Schritt 11).

```
  Draufsicht                              Schnitt an einer Ecke

  ┌╮─────────────────────╭┐                Kappe  ┌─────────┐
  ╰╲  Arm_2       Arm_1 ╱╯              Draht ▓▓ │ Pfosten │  Wickelraum 3 mm
    ╲      ┌────┐      ╱                    ══════╧═════════╧══ Arm 6 mm
     ╲─────│Nabe│─────╱       Draht liegt außen an den vier Pfosten,
     ╱─────│ M8 │─────╲       zwischen den Ecken frei (dort abbinden)
    ╱      └────┘      ╲
  ╭╱  Arm_3       Arm_4 ╲╮
  └╯─────────────────────╰┘
```

| Körper | Druck | Hinweis |
|---|---|---|
| `Nabe` (Ø 84 × 12 mm, Vereinsfalle Ø 84 × 16 mm) | Unterseite mit den Mutterntaschen aufs Bett | Achsloch Ø 8,4 für eine M8-Schraube oder Gewindestange, läuft lose. Je Spule eine eigene Nabe |
| `Arm_1` … `Arm_4` (je 109 × 118 × 10,6 mm, Vereinsfalle 172 × 172 × 14,6 mm) | flach, Pfosten nach oben | Arm_1 = Arm_3, Arm_2 = Arm_4, die Paare gespiegelt (bei der quadratischen Spule alle gleich). Ankerloch Ø 3 für den Drahtanfang. Vereinsfalle: Arme 10 statt 6 mm dick, weil sie 217 statt 134 mm lang sind und der Draht außermittig auf die Pfosten drückt |
| `Kappe_1` … `Kappe_4` (26 × 26 × 3,2 mm) | umgedreht, Oberseite aufs Bett | Klemmrippen wie der Antennendeckel der Napfstation (Spalt 0,15, Rippen drücken 0,15) |
| `REF_Spule` | nicht drucken | Drahtbündel ca. 1,4 × 3 mm (Vereinsfalle 1,1 × 3 mm) |
| `Bohrlehre_Nabe` (ausgeblendet) | nur bei Bedarf | Lochbild von Achse und M3-Schrauben |

- **Material:** PLA reicht, die Schablone ist ein Werkzeug für drinnen. Zusammengebaut 229 × 251 mm (Vereinsfalle 357 × 357 mm), jedes Teil einzeln drucken.
- **Kaufteile:** 4 × M3 × 12 mit Mutter (Arme an der Nabe; Vereinsfalle M3 × 16), M8-Schraube (ca. 60 mm) oder Gewindestange mit 2 Muttern und 2 Scheiben als Achse.
- **Zusammenbau:** Muttern von unten in die Nabe, Arme von oben in die Schlitze, M3 von oben. Beim Wickeln drückt der Draht die Arme gegen den Anschlag im Schlitz, die Ecken stehen dann genau.
- **Wickeln:** Achse in den Schraubstock, Schablone dreht sich lose, eine Umdrehung = eine Windung. Drahtanfang 40 cm durch ein Ankerloch und mit Klebeband sichern, Rolle auf einem Stift, leichter gleichmäßiger Zug, Strichliste. Danach zwischen den Pfosten abbinden, Kappen abziehen (Fingernagel unter den inneren Rand), Spule nach oben abheben.
- **Ecken R 2,5 (Bündel innen):** Das Bündel passt auch in die Ecken einer eckig gefrästen 3-mm-Nut im Stirnbrett. Mit `nut` in `SPULEN` prüft das Skript das für eine andere Nut.
- **Klemmrippen:** Kappe zu stramm: `KAPPE_PRESS` auf 0,1, zu lose: auf 0,2.
- **Messen mit dem LCR-Meter:** Erst messen, wenn beide Drahtenden frei sind. Solange der Draht noch an der Rolle hängt, misst man die Rolle mit, und die hat viel mehr Induktivität als die Spule. Den Anfang vor dem Wickeln verzinnen, nach 30 Windungen mit 40 cm Zuleitung abschneiden, das Ende verzinnen, messen (1 kHz wie bei der Originalantenne, 590 µH am 30.11.2026). Nötige Windungen: N_ziel = N · √(590 µH / L_gemessen), eine Windung macht bei 27 etwa 7 % (ca. 40 µH). Dann Windung für Windung abwickeln und nachmessen. Lieber knapp unter 590 µH bleiben: Fehlende Induktivität gleicht ein kleiner Kondensator parallel am Modul aus (100 pF entsprechen ca. 25 µH), zu viel nur, wenn man am Modul Kapazität wegnehmen kann. Die M8-Achse aus Stahl steckt mitten in der Spule und erhöht die Induktivität etwas: für den letzten Wert die Achse herausziehen (oder einmal mit und ohne messen) und Werkzeug, Handy und das LCR-Meter selbst ca. 20 cm entfernt halten. Endgültig abgleichen erst eingebaut, mit der endgültigen Zuleitung. **Neben Metall** (Vereinsfalle: Alu-Führungen, Stahlgitter) bei 100 kHz messen, bei 1 kHz wirken Wirbelströme im Metall kaum; die 97er dann auch bei 100 kHz als Bezug. Bei der 35er macht eine Windung ca. 10 %.

## ChipLeser_Fraestest

**Nicht mehr aktuell** (Entscheidung 29.11.2026), nie gebaut, bleibt im Repo. Zwei Teststationen ohne Falle (Rev. 1, geplant 13.11.2026): Spanplatten 450 × 250 × 19 mm mit von unten eingefräster Antenne, auf denen eine Katze frisst. Aufgabe, Erwartung des Modells und Messablauf stehen in [`docs/13`](../docs/13-fraestest.md).

```
 Platte R, Schnitt                         Platte K, Schnitt durch die Kreisnut

 ════════════════════════════  6 mm        ═══════════════════════  6 mm
 ═══╗ ▓▓ ┌──────────┐ ▓▓ ╔═══              ════╗ ┌──┐ ╔═══════════
    ║ ░░ │   Kern   │ ░░ ║   ▓ Antenne         ║ │▓▓│ ║   ▓ Wicklung im
    ║ ┌──┴──────────┴──┐ ║   ░ Moosgummi       ║ │ ╱  ║     Spulenträger
 ═══╝ └── Füllstück ───┘ ╚═══              ════╝ │    ╚═══════════
```

| Körper | Druck | Hinweis |
|---|---|---|
| `Platte_R`, `Platte_K` | – | Spanplatte, selbst fräsen nach dem [Fräsplan](ChipLeser_Fraestest/fraesplan/Fraesplan.pdf). R: Tasche 102 × 102 mm und Zuleitungsnut. K: Kreisnut Ø 160 × 5 mm, Zuleitungsnut, Zirkelloch. Alles 13 mm tief von unten, oben bleiben 6 mm |
| `Fuellstueck_R` (101 × 101 × 12,7 mm) | Unterseite nach unten, PLA | steckt unter der Antenne in der Tasche, bündig mit der Plattenunterseite. Der Kern im Inneren der Antenne stützt die dünne Stelle, die Ecken sind ausgespart (Fräserradius, Schacht für die Zuleitung) |
| `Spulentraeger_K` (Ø 164 × 12,7 mm) | **flacher Flansch nach unten** (im Modell oben), PLA | Ring mit Wickelraum nach außen, der schräge Flansch ist ein 45°-Überhang. Steckt mit 0,5 mm Luft je Seite in der Kreisnut, der Steg reicht bis zur Plattenunterseite |
| `Wickelkern` (Ø 166 × 14,6 mm) | Lippe nach unten, PLA | Rad zum Wickeln: Spulenträger auf den Kranz stecken, Achse (M8 oder Stift) durch die Nabe, ein Stift im Kurbelloch dreht |
| `Elektronikhalter_R`, `_K` (239 × 46 × 18 mm, **2 × drucken**) | auf dem Boden, PLA | an der Plattenkante rechts von der Katze. Lesemodul auf vier Eckauflagen über dem Kabelschlitz, Kabelkanal, Wanne für den 9-V-Block. Flansch mit 2 Löchern für Schrauben 3,5 × 20 in die Plattenkante |
| `Haube_R`, `_K` (41 × 41 × 27 mm, **2 × drucken**) | auf der Decke, helles PLA | über Lesemodul und Kabelschlitz, damit die Antennenanschlüsse unerreichbar sind. Lose aufgesetzt, mit Klebeband sichern |
| `Chipwinkel` (47 × 27 × 20 mm) | auf einer Dreiecksfläche, PLA | Dreieck 30°/60°/90° mit Kreuznut im Inkreismittelpunkt, oben für 2 × 12 mm, unten für 1,4 × 8 mm. Die Chipmitte liegt auf jeder Auflagefläche 10 mm hoch |
| `Bohrlehre_Elektronikhalter` (ausgeblendet) | bei Bedarf | Streifen so breit wie die Platte dick ist. Das Loch am Ende gehört über die Mitte der Zuleitungsnut, die zwei anderen sind die Schrauben in der Plattenkante (2,5 mm vorbohren) |
| `REF_Antenne_R`, `REF_Spule_K`, `REF_Napf_*`, `REF_Lesemodul_*`, `REF_Batterie_*` | | nur Platzhalter |

**Chipwinkel benutzen:** Lange Kathete unten: Chip waagerecht (in der Quernut senkrecht). Hypotenuse unten: 30° geneigt (Quernut: 60°). Kurze Kathete unten: senkrecht. Chip mit Klebeband sichern.

**Vor dem Fräsen und Drucken messen** (alle Maße als Parameter, oben im Skript eintragen):

- `ant_a`, `ant_w`, `ant_d` = 100, 6 und 3 mm: Antenne außen, Breite und Dicke der Wicklung, alles geschätzt. Die Tasche wird `ant_a` + 2 mm groß.
- **Zuleitung der gekauften Antenne:** Sie muss von der Antennenecke ca. 14 cm weit bis zum Modul reichen, der Bericht nennt den Wert.
- `nut_b` = 5 mm: Fräser für die Kreisnut. Der Spulenträger wird `nut_b` − 1 mm dick. **Erst den Spulenträger drucken, dann eine Probenut fräsen.**
- `rest` = 6 mm, `span_d` = 19 mm: wie beim Boden der Kastenfalle (`spule_rest`).
- `mod_bauhoehe` = 12 mm: Bauteile über der Platine des Lesemoduls, bestimmt die Höhe der Haube. `mod_b`, `modul_hoehe`: wie am Prüfstand Rev. 6.
- `draht_d` = 0,3 mm: Kupferlackdraht. Der Bericht rechnet Windungen (Startwert 39 für 580 µH, 43 wickeln und abnehmen), Drahtlänge und Füllung des Wickelraums.
- `bat_abst` = 170 mm: Die Batterie liegt mindestens 15 cm von der Wicklung, deshalb ist der Halter 239 mm lang. Der Batterieclip muss auf ca. 19 cm verlängert werden.

**Zusammenbau:** Antenne bzw. Spulenträger von unten einlegen, Zuleitung in die Nut, Füllstück einsetzen, Klebeband darüber. Elektronikhalter mit dem Kabelschlitz an den Austritt der Nut halten, die Zuleitung liegt dabei schon im Schlitz, dann anschrauben. Modul mit der Bauteilseite nach oben auf die Eckauflagen, Haube auf, Kabel zur Batterie in den Kanal, abkleben. Die Platte liegt flach auf dem Boden, nichts steht unten über.

**Live an den Parametern** hängen Quader, Zylinder und Ringe. Der Querschnitt des Spulenträgers und der Chipwinkel werden beim Skriptlauf gesetzt: nach Änderungen an `nut_b`, `nut_spalt`, `ring_d`, `rest`, `sp_*` oder `winkel_h` die Werte oben im Skript eintragen und neu ausführen.

**Prüfen ohne Fusion:** `python3 ChipLeser_Fraestest/pruefen.py` baut das Modell ohne Fusion nach und meldet Überschneidungen, verdrehte Bereiche, Schnitte ins Leere, Teile, die unten oder über der Platte herausschauen, den Überhang des Spulenträgers, den Bauraum des A1 und den Bericht des Skripts. `python3 ChipLeser_Fraestest/trockenlauf.py` führt zusätzlich `run()` vollständig aus, gegen eine Attrappe der Fusion-API: Es findet Tippfehler und falsche Aufrufe im Fusion-Teil und vergleicht jede Extrusion mit dem Prüfmodell. Einen Lauf in Fusion ersetzt das nicht. **Fräsplan:** `python3 ChipLeser_Fraestest/fraesplan.py` schreibt `fraesplan/Fraesplan.html` (5 Blätter A4 quer: Übersicht, Platte R und K von unten, Oberseite mit Napfmarken und Messpunkten, Schnitte), das PDF entsteht daraus über „Drucken → Als PDF“ (A4 quer, ohne Ränder). Beide lesen die Maße direkt aus dem Fusion-Skript, nach Änderungen neu laufen lassen. **STL:** `STL_EXPORT = True` oben im Skript schreibt die Druckteile nach `~/Desktop/FusionExport/ChipLeser_Fraestest`.

## Kastenfalle

Modell der **eigenen Kastenfalle** (Rev. 22), innen 750 × 250 × 250 mm, mit der Elektronik auf dem Dach. Konzept, Zuschnittliste und offene Punkte stehen in [`docs/07`](../docs/07-kastenfalle.md), der Chip-Leser außen am Kasten in [`docs/08`](../docs/08-erkennung-und-chippruefung.md), die Schaltung in [`docs/10`](../docs/10-schaltung.md).

```
  Tür  Stirnbrett  Halter  Magnet (auf dem Dach)
   ║    ┃          ┌─┐ ┌──────┐
 ──╫────┨──────────┼─┼─┤      │   gespannt: Stift durch das Stirnbrett ins Loch der Tür
   ║    ┃          └─┴─┴──────┘   zu: Stift liegt 2,5 mm über der Türoberkante
   ║    ┣━━━━━━━━━━━━━━━━━━━━━━━ Dach
```

**Aufbau im Browser** (ab Rev. 11): Jedes Teil ist eine eigene Komponente mit genau einem Körper, gleich benannt. Die Teile liegen in sechs Gruppen: `Geruest_Spanplatte`, `Polycarbonat`, `Druckteile`, `Kaufteile`, `Elektronik` (Platzhalter der Schaltung, ab Rev. 12) und `Referenz` (übrige `REF_`-Platzhalter). Alle Komponenten sitzen unverschoben im Ursprung der Falle und sind fixiert. Bewegt wird nur über die Parameter.

**Antenne wählen** (ab Rev. 16): Oben im Skript `STUFE = 1` baut die Dachantenne mit Haube (Standard), dazu mit `BODENSPULE = True` (Standard, ab Rev. 19) die Bodenspule in der Unterseite des Bodens oder mit `False` die Seitenantenne mit Haube. `STUFE = 2` baut die Rahmenspule mit Spulenhaltern und zwei Kufen unter dem Boden ([`docs/08`](../docs/08-erkennung-und-chippruefung.md#stufe-2-rahmenspule-um-den-kasten)). Beide schließen sich aus, die Wahl fällt nach der Messung. Das Polycarbonat ist in beiden Stufen gleich, die Kreisnut im Boden gibt es nur mit der Bodenspule (auch im Zuschnitt).

**STEP-Export:** Oben im Skript `STEP_EXPORT = True` setzen. Dann schreibt der Lauf je Teil eine Datei (`Boden.step`, `Fuehrung_vorn_links_1.step`, …), dazu die ganze Falle als `Kastenfalle.step`, nach `~/Desktop/FusionExport/Kastenfalle` (`EXPORT_ORDNER`, bei Stufe 2 `Kastenfalle_Stufe2`). Die `REF_`-Platzhalter bekommen keine eigene Datei, die ausgeblendete Bohrlehre schon. Jedes Teil liegt in seiner Datei dort, wo es in der Falle sitzt, im Slicer also erst auf die Druckfläche legen. Standard ist aus, damit nicht jeder Lauf auf die Festplatte schreibt.

**Zuschnitt-Zeichnungen Polycarbonat:** [`Kastenfalle/zuschnitt/Zuschnitt_Polycarbonat.pdf`](Kastenfalle/zuschnitt/Zuschnitt_Polycarbonat.pdf) (A4 quer, 5 Blätter: Bestellliste, Dach, Seitenwand links, Seitenwand rechts, Tür) und je Teil eine DXF 1:1 für Händler mit CNC. Alle Bohrungen als Koordinaten ab der linken unteren Ecke der Ansicht, Ansicht = Außenseite (UV-Schutz). Die Seitenwände sind Spiegelbilder, bei beidseitig UV-geschützter Platte sind sie gleich. Das Riegelloch der vorderen Tür wird nicht bestellt, sondern beim Einbau gebohrt. **Zuschnitt-Zeichnungen Spanplatte:** [`Kastenfalle/zuschnitt/Zuschnitt_Spanplatte.pdf`](Kastenfalle/zuschnitt/Zuschnitt_Spanplatte.pdf) (6 Blätter: Zuschnittliste, Boden, Boden Unterseite, Stirnbrett, Heckbrett, Oberholm) mit Türöffnung, Nuten (Breite, Tiefe, Seite, gestoppte Enden), Sacklöchern und der Kreisnut der Bodenspule, alle Maße ab dem Nullpunkt der Ansicht. Die Unterseite des Bodens hat ein eigenes Blatt, damit beim Fräsen nichts gespiegelt werden muss. Beide Sätze erzeugt `python3 Kastenfalle/zuschnitt.py` (nur Python, liest Maße, Nuten und Bohrungen direkt aus dem Fusion-Skript). Nach Änderungen am Modell neu erzeugen; das PDF entsteht aus der HTML-Datei über „Drucken → Als PDF“ (A4 quer, ohne Ränder).

| Teil (Komponente) | Material | Hinweis |
|---|---|---|
| `Boden`, `Stirnbrett`, `Heckbrett`, `Oberholm_*` | Spanplatte 19 mm | Gerüst, selbst sägen, mit Nuten für das Polycarbonat. Im Boden unten die Kreisnut der Bodenspule und ihre Zuleitungsnut (`spule_*`, ab Rev. 13) |
| `Dach`, `Seitenwand_*`, `Tuer`, `Tuer_hinten` | Polycarbonat 4 mm | Zuschnitt, im Modell durchsichtig. Seitenwände ringsum in Nuten, ohne Schrauben; Dach eingerückt aufgelegt, Schraublöcher Ø 7 (Bohrplan in [`docs/07`](../docs/07-kastenfalle.md#bohrplan)); beide mit Lüftungslöchern. Jede Tür ist eine einzelne Platte, hinten ohne Riegelloch. Geschlossen steht sie auf dem Anschlag in den Führungen, 25 mm über dem Boden, ohne Schwelle davor ([`docs/07`](../docs/07-kastenfalle.md#schwanzschutz-nachrechnung)) |
| `Fuehrung_vorn_links_1` … `Fuehrung_hinten_rechts_2` | PETG | Führungsschienen mit Schlitz für die Türen, je Seite in Abschnitte geteilt, die auf den A1 passen (Anzahl und Stoß beim Skriptlauf, der Stoß hält Abstand zu den Löchern). Hinten mit Löchern für die Steckbolzen. Flach auf der Rückseite drucken |
| `Magnethalter` | PETG | auf dem Dach hinter dem Stirnbrett |
| `Riegelstift` | Stahl Ø 5 | |
| `Steckbolzen_links`, `Steckbolzen_rechts` | Stahl Ø 5 | Riegel der hinteren Tür per Hand, Stellung `steck_z` |
| `REF_Hubmagnet`, `REF_Napf` | | nur Platzhalter zum Prüfen der Lage |
| `REF_Antenne_Dach` | | nur Stufe 1: Antenne 100 × 100 mm außen auf dem Dach, Mitte 500 mm hinter dem Stirnbrett (Simulation `--kasten`) |
| `REF_Bodenspule` | Kupfer | nur Stufe 1 mit `BODENSPULE = True`: Wickelbündel der Ringspule Ø 160 (ab Rev. 20, vorher 200) am Grund der Kreisnut in der Unterseite des Bodens (Simulation `--boden`, [`docs/07`](../docs/07-kastenfalle.md#bodenspule)) |
| `REF_Antenne_Seite_links` | | nur Stufe 1: zweite 100 × 100-mm-Antenne außen an der linken Seitenwand, mit Haube. Mit `BODENSPULE = True` ausgeblendet und ohne Haube (Alternative zur Bodenspule) |
| `REF_LS_A_*`, `REF_LS_B_*` | | Sender bzw. Empfänger der Lichtschranken (5-mm-Bauteil am Ende des Röhrchens in der Abdeckung, ab Rev. 15; davor das Röhrchen selbst): A am Eingang (startet die Videoaufnahme, ab Rev. 13), B am Napf |
| `REF_Rahmenspule` | | nur Stufe 2: die Wicklung der Rahmenspule im Wickelraum der Spulenhalter, ersetzt Dach- und Seitenantenne |
| `REF_Ring_Antenne` (ausgeblendet) | | Ring innen, entfällt, weil die Antennen außen sitzen. Nur zum Vergleich |
| `Bohrlehre_Magnethalter` (ausgeblendet) | PLA | Schraublöcher und Stiftmitte an der Rückseite des Stirnbretts zum Anzeichnen |
| `Gehaeuse_Elektronik` | PETG, besser ASA, hell | ab Rev. 12: vorn auf dem Dach hinter dem Stirnbrett, 90 × 250 × 130 mm, 55 mm über dem Dach (bis Rev. 17: 45 mm). Links Akkufach (NP-F-Akku auf der Akkuplatte), rechts Elektronikfach mit 4 Schraubdomen für Einsätze M3. Löcher für Verschraubungen M12, Druckausgleich, Ablauf. Auf dem Boden stehend drucken |
| `Deckel_Elektronik`, `Klappe_Akkufach` | PETG oder ASA | Deckel mit Taster (Ø 16) und Kippschalter (Ø 6,5). Klappe mit Scharnier vorn: Geöffnet lehnt sie am Stirnbrett, ein Magnet 6 × 3 hält sie zu. Flach drucken |
| `Fuss_Gehaeuse_links`, `Fuss_Gehaeuse_rechts` | PETG oder ASA | über den Oberholmen, mit Spax 4 × 30 durch die vorhandenen Dachlöcher bei 30 mm in die Holme. Oben je 2 Einsätze M4 für das Gehäuse |
| `Kamerahaube` | PETG schwarz | unter dem Gehäuse rechts neben dem Magnethalter, hinter dem Stirnbrett, 71 × 70 × 53 mm. Ab Rev. 18 für die Arducam B0423 (Platine 38 × 38 mm, hochkant), die zwei Dachlöcher unter ihr entfallen. Kamerafach mit Spalt für das Flachbandkabel an der linken Wand und Schlitz durch die Kopfplatte, 2 IR-Fächer, Wände bis aufs Dach, geneigte Halteplatten. Auf der Kopfplatte drucken |
| `Gehaeuse_Lesemodul`, `Deckel_Lesemodul` | PETG oder ASA | am linken Oberholm neben Dach- und Seitenantenne, Platz für zwei Module (Stufe 2: eins, Kabel zur Rahmenspule hinten heraus). Hält an der Dachschraube bei 444 mm (Spax 4 × 25 durch den Sockel) |
| `Scharnierstift` | Edelstahl Ø 3 | Scharnier der Klappe |
| `REF_LS_T_*` | | Sender bzw. Empfänger der Türschranke T, 25 mm hinter dem Stirnbrett, 80 mm hoch (Bohrungen wie A und B) |
| Gruppe `Elektronik`: `REF_Akku_NPF`, `REF_Akkuplatte`, `REF_HAT_SIM7600`, `REF_Pi_Zero`, `REF_Lochraster`, `REF_ESP32_Board`, `REF_Wandler_5V`, `REF_Funkempfaenger`, `REF_LTE_Antenne`, `REF_Taster`, `REF_Kippschalter`, `REF_Kamera`, `REF_IR_LED_*`, `REF_Lesemodul_*`, `REF_Kabelkanal_*` | | Platzhalter der Schaltung aus [`docs/10`](../docs/10-schaltung.md), nur zur Kontrolle der Lage. Kamera und IR-Strahler sind geneigt |
| `Antennenhaube_Dach` | PETG oder ASA | nur Stufe 1, ab Rev. 14: Rahmen mit Nut über der Wicklung der Dachantenne, innen offen, schwebt 4 mm über dem Dach. Arme zu einem Querträger, der zwischen zwei Lochspalten liegt und mit den vorhandenen Dachschrauben bei 582 mm in die Oberholme geschraubt ist (Spax 4 × 25). Stützen vorn, Kabelarm zum Lesemodul-Gehäuse. Flach auf der Oberseite drucken |
| `Antennenhaube_Seite` | PETG oder ASA | nur Stufe 1 mit `BODENSPULE = False`, ab Rev. 14: Fach für die Seitenantenne in der Vertiefung, außen bündig mit dem Holz. Zwei Streben bis Boden und Oberholm, dazwischen mit Moosgummi eingeklemmt, Kabelnut, Ablauf. Auf der Außenseite liegend drucken |
| `Abdeckung_LS_T_*`, `Abdeckung_LS_A_*`, `Abdeckung_LS_B_*` | PETG schwarz | ab Rev. 15: je Lichtschranke und Seite eine Abdeckung, zugleich das Röhrchen (Lichtkanal `ls_rohr_d`, Fassung für das 5-mm-Bauteil). Strebe zwischen den Lochspalten bis Boden und Oberholm, mit Moosgummi eingeklemmt, Kabelnut zum Kabelkanal. Bei B liegt die Strebe in der Lücke davor, ein Steg verbindet sie. Liegend auf der Wandseite drucken |
| `Spulenhalter_oben_links` … `Spulenhalter_unten_rechts` | PETG oder ASA | nur Stufe 2, ab Rev. 16: vier Träger, je ein Viertel des Rings um den Kasten bei `rahmen_x`. Nut nach hinten offen mit dem Wickelraum `rahmen_t` × `rahmen_w`, Ecken gerundet, Zunge in der Vertiefung mit Moosgummi eingeklemmt, oben in der Zunge eine Nut für die Kabel von B. Oben links Loch für die Spulenenden und Kabelarm zum Lesemodul-Gehäuse. Mit der Nut zum Druckbett drucken |
| `Spulenhalter_Deckel_*` | PETG oder ASA | nur Stufe 2: vier L-förmige Deckel mit Feder, die über dem Draht in der Nut klemmt. Ihre Stöße liegen `sp_versatz` neben denen der Träger. Feder nach oben drucken |
| `Kufe_vorn`, `Kufe_hinten` | PETG oder ASA | nur Stufe 2: quer unter dem Boden, damit der Spulenhalter unten nicht trägt. Je 3 Spax 4 × 16 von unten |
| `Bohrlehre_Gehaeuse` (ausgeblendet) | PLA | Lochbild der zwei Schrauben, mit denen das Gehäuse ins Stirnbrett geschraubt wird. Oberkante bündig mit dem Stirnbrett, rechte Kante bündig mit seiner rechten Seite |

**Mechanik bewegen** (*Ändern → Parameter*):

- `tuer_unten` = `spalt_unten` schließt die Tür (sie steht dann auf dem Anschlag), `tuer_offen_unten` spannt sie wieder.
- Hintere Tür öffnen: `tuer_hinten_unten` = `tuer_offen_unten` und `steck_z` = `steck_offen_z` (Bolzen halten die Tür offen). Zu: `spalt_unten` und `stift_z`.
- `riegel_zug` = `riegel_hub` zieht den Stift zurück (Magnet bestromt).

Alle Maße sind Parameter und bauen das Modell live um. Die Türhöhe wird so berechnet, dass die geschlossene Tür `sperr_spalt` unter dem Stift endet. Ausnahmen: Lüftungs- und Schraublöcher, die geneigte Kamera mit ihren Halteplatten, die Schrauben unter Füßen und Lesemodul-Gehäuse, die Stöße der Führungsschienen und die Wahl der Antenne (`STUFE`) werden beim Skriptlauf gesetzt, nach Änderungen das Skript neu ausführen.

**Prüfen ohne Fusion** (ab Rev. 12): `python3 Kastenfalle/pruefen.py` baut das Modell ohne Fusion nach, ab Rev. 16 in beiden Stufen, ab Rev. 19 Stufe 1 mit und ohne Bodenspule, und meldet Überschneidungen zwischen den Teilen der Elektronik, den Antennenhauben, den Spulenhaltern, den Kufen und den Abdeckungen der Lichtschranken und allen anderen Teilen. Außerdem prüft es die Klappe beim Öffnen, den Bauraum des A1, verdrehte Bereiche (groß vor klein, daran scheitert Fusion) und die Berichte zu Chip-Leser, Elektronik, Antenne und Lichtschranken (ca. 1 min, nur Python). Nach jeder Änderung am Skript laufen lassen.

**Elektronik auf dem Dach** (ab Rev. 12, [`docs/07`](../docs/07-kastenfalle.md#elektronik-auf-dem-dach-rev-12)): Kein Teil liegt auf einem Lüftungsloch, der Bericht zählt nach. Unter der Kamerahaube entfallen ab Rev. 18 zwei Dachlöcher: `dachloecher()` liefert das Raster ohne sie, für Modell, Bericht und Zuschnitt. Die Füße und das Lesemodul-Gehäuse nutzen vorhandene Dachlöcher, das Polycarbonat bekommt dafür keine neuen Bohrungen. Neu im Polycarbonat sind nur die Bohrungen der Türschranke T in den Seitenwänden.

**Lüftung:** `lueft_d` = 10 mm (Vorgabe: höchstens 30 mm, der Bericht warnt darüber). Die Löcher liegen in Reihen im Abstand `lueft_raster` (längs) und `lueft_raster_quer` (Dach, quer) und halten `lueft_rand` Abstand zu den Oberholmen. Die obere Reihe der Seitenwände rückt bei größeren Löchern automatisch nach unten.

**Nuten** (ab Rev. 5): `nut_t` (Tiefe), `nut_spiel` (Nutbreite = Plattendicke + Spiel), `nut_luft` (Luft am Nutgrund für die Wärmedehnung), `nut_wand` (Holz außen neben der Nut = Stoßschutz). Die Platten- und Holmmaße folgen daraus. Der Validierungsbericht nennt Nutmaße, Überstand und die Dehnung bei 40 K. Seitenantenne und Lichtschranken-Röhrchen sitzen auf dem Polycarbonat (`pg_aussen`), die Rahmenspule läuft außen ums Holz (`aussen_y`).

**Annahmen, vor dem Bau prüfen:**

- `mag_l`, `mag_b`, `mag_h`, `riegel_hub`: Der Hubmagnet ist noch nicht gewählt, die Werte sind Platzhalter. Nötig sind mindestens `riegel_hub_min` = 7 mm Hub (steht im Validierungsbericht). Die Riegelachse `stift_z` ergibt sich aus Dach, Halterboden und Magnethöhe, die Tür wird so hoch, dass sie geschlossen `sperr_spalt` darunter endet.
- `span_d` = 19 mm, `pg_d` = 4 mm: an die tatsächlich gekauften Platten anpassen.
- `napf_d` = 120 mm: an den echten Napf anpassen.
- `ant_w` = 6 mm, `ant_d` = 3 mm: Wickelbreite und Dicke der 100-mm-Antennen geschätzt, nachmessen. Die Halter kommen erst nach den Messungen am Kasten (Testplan Schritt 11) als eigenes Skript.
- `ant_x` = 500 mm, `ant_seite_z` = 120 mm: Lage aus der Simulation, nach der Messung anpassen. Die Seitenantenne muss zwischen den Lochreihen bleiben, die Dachantenne liegt auf `ant_dach_abst` = 5 mm Abstandshaltern über den Dachlöchern (der Bericht zählt sie).
- `ls_a_x` = 175 mm (A), `ls_abst` = 100 mm vor dem Heckbrett (B): Bohrungen Ø 9 für M8-Fassungen (`ls_loch`). Lässt das Polycarbonat 940 nm gut durch (Kamera-Test), können die Bohrungen entfallen.
- `fuehr_wand_h` = 3 mm, `fuehr_wand_v` = 4 mm, `fuehr_ueberlapp` = 12 mm: Führungsschiene. Für ein Alu-U-Profil die Wandstärken und den Schlitz an das Profil anpassen. `fuehr_stoss_rand` = 5 mm: So viel Material bleibt mindestens zwischen dem Stoß zweier Abschnitte und dem nächsten Loch (ab Rev. 17, mit den Standardmaßen 7,25 mm).
- `spalt_unten` = 25 mm: So viel bleibt unter der geschlossenen Tür frei, dort endet der Schlitz der Führung (`anschlag_z`). Die Tür wird um diesen Wert kürzer, damit der Riegel geschlossen weiter `sperr_spalt` über ihr liegt. Nicht kleiner machen, sonst wird der Schwanz eingeklemmt (`sim/schwanz.py`).
- `steck_d` = 5 mm, `steck_tief` = 8 mm: Steckbolzen der hinteren Tür, `steck_y` und `steck_offen_z` folgen daraus. Der Bericht prüft den Abstand zur Türecke und zu den Schrauben.
- `spax_l` = 25 mm, `spax_l_dach` = 20 mm, `pg_loch` = 7 mm: Spax 4 mm für Dach und Führungsschienen. Das Dach in die Oberholme nur mit 20 mm Länge, der Holm ist nur 19 mm dick. Die Dachschrauben liegen zwischen Holminnenkante und Nut. Der Bericht rechnet Einschraubtiefe und Rest bis zur Innenseite nach. `schraub_abst` = 150 mm ist der größte Abstand, `schraub_rand` = 30 mm der Abstand vom Ende.
- `rahmen_x` = 525 mm: Rahmenspule zwischen zwei Lochspalten der Seitenwände, der Bericht meldet die Luft zum nächsten Loch. `rahmen_t` × `rahmen_w` = 3 × 3 mm ist der Wickelraum (bis Rev. 15 eine Drahtführung 6 × 4), `rahmen_abst` = 2 mm der Abstand Kasten bis Draht.
- **Elektronik (Rev. 12), alles Platzhalter:** `platte_*` (Akkuplatte 58 × 75 × 18), `akku_*` (NP-F, Platz bis NP-F970), `hat_*`, `pi_*`, `esp_*` (NULA DeepSleep, Maße geschätzt), `wandler_*`, `funk_*`, `lte_*`, `taster_*`, `kipp_*`, `mod_*` (Lesemodule bis 36 × 36 mm). Erst die Teile kaufen und messen, dann drucken.
- `geh_luft` = 55 mm: Luft zwischen Dach und Gehäuseboden. Darunter liegen Magnethalter (31 mm Luft) und Kamerahaube, die Kamera braucht die Höhe (Rev. 18). `geh_l` = 90 mm endet vor der zweiten Lochspalte im Dach.
- `kam_neigung` = 45°, `kam_ox` = 41 mm: Neigung und Lage der Kamera. Der Bericht rechnet aus, bis zu welchem Winkel sie durch das Dach sieht (Haubenwand), ob der Kopf einer Katze am Napf und Lichtschranke A im Bild sind und wie breit das Bild quer an A ist. Lage beim Skriptlauf fest. `KAMERA_BILDFELD` und `KAMERA_QUER` oben im Skript sind das Bildfeld längs und quer (B0423 hochkant: 80° × 45°, ungeprüft).
- **Kamera (Rev. 18), Platzhalter bis zur Messung:** `kam_pl`, `kam_pb`, `kam_pd` (Platine 38 × 38 × 3), `kam_fb`, `kam_fh` (Block des IR-Sperrfilters 30 mm, bis 11 mm über der Platinenrückseite), `kam_ob`, `kam_oh` (Objektiv 15 mm, Gesamthöhe 27 mm). `kam_fach` = 42 mm mit `kam_kabel` = 2 mm Spalt für das Flachbandkabel, `ir_fach` = 10 mm für die IR-Strahler (`ir_l` × `ir_b` × `ir_d` = 14 × 8 × 10,5, zwei 5-mm-LEDs). `kam_x1` = 72 mm: Bis dorthin reicht die Haube, die Dachlöcher darunter entfallen.
- `lm_x0` = 396 mm: Lesemodul-Gehäuse. Es muss die Dachschraube bei 444 mm umschließen (sie hält es) und vor dem Spulenhalter enden. Der Bericht prüft beides.
- **Antennenhauben (Rev. 14):** `ah_*` für das Dach (Luft um die Wicklung `ah_luft`, Wände, Arme, Querträger, Stützen, Kabelarm), `sh_*` für die Seite (Rand, Rückwand, Streben bei `ant_x` ± `sh_strebe_x`, `sh_klemm` Luft für Moosgummi). Die Nut folgt `ant_a`, `ant_w` und `ant_d`, also erst die Antennen messen. Der Querträger sitzt auf der ersten Dachschraube hinter der Antenne (beim Skriptlauf gesucht). Die Streben müssen zwischen den Lochspalten der Seitenwand bleiben, der Bericht zählt zugedeckte Löcher.
- **Abdeckungen der Lichtschranken (Rev. 15):** `ls_rohr_l` = 30 mm ist das Röhrchen bis zum Ende des Bauteils, `ls_rohr_d` = 5 mm jetzt der Lichtkanal (bis Rev. 14 der Außen-Ø des Röhrchens, 12 mm). `ls_bauteil_d`, `ls_bauteil_l` für die 5-mm-LED bzw. den Fototransistor, `lsh_*` für Gehäuse, Strebe und Kabelnut. Die Strebe sucht sich beim Skriptlauf eine Lücke zwischen den Lochspalten, der Bericht zählt zugedeckte Löcher.
- **Spulenhalter (Rev. 16, Stufe 2):** `sp_luft` (Luft zum Kasten), `sp_rueck` und `sp_wand` (Wände), `sp_feder`, `sp_deckel`, `sp_feder_spiel` (Feder des Deckels; zu locker: kleiner), `sp_radius` (Ecken), `sp_versatz` (Stöße der Deckel neben denen der Träger), `sp_kabel_*` (Nut für die Kabel von B), `sp_kanal_luft` (Lücke im Kabelkanal), `sp_arm_*` und `sp_draht_loch` (Spulenenden zum Lesemodul-Gehäuse). `kufe_*` für die Kufen, `kufe_frei` ist die Luft unter dem Ring. Erst messen, dann die Stufe wählen und drucken.
- `ls_t_x` = 25 mm, `ls_t_z` = 80 mm: Türschranke T, laut [`docs/10`](../docs/10-schaltung.md#lichtschranken) 3–5 cm hinter der geschlossenen Tür und 5–10 cm hoch.
