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

## Spulenhalterung

Druckzeit-optimierter, zu 100 % metallfreier und rundum katzensicher geschlossener Hohlrahmen zum Einlegen einer fertig gewickelten Rechteckspule (Rev. 3: Spule 360 × 350 mm = 50,2 cm Diagonale, 2 mm Dicke, Nut 6,5 × 32 mm mit reichlich Spiel, lichter Durchgang 346 × 336 mm) inklusive zwei Fachwerk-Standfüßen für den Bambu Lab A1. Durch das `2,4 mm` dünne U-Profil (= 6 durchgehende Wandlinien, **0 % Infill**) und bündig einrastende `2 mm` Klemmdeckel sinkt das Gesamtgewicht auf ca. **420 g PETG** (~3,5–4,5 h Gesamtdruckzeit). Seit Rev. 4 (02.12.2026) sitzt oben eine **Elektronikbox** (siehe unten, Schalter `ELEKTRONIKBOX`). Seit Rev. 5 (02.12.2026) ist die Nut **12 mm höher, nur die oberen Teile wurden länger** (siehe unten, `OBEN_LAENGER`). `python3 cad/Spulenhalterung/Spulenhalterung.py` prüft Maße, Spiel, Wandstärken, Box und den A1-Bauraum ohne Fusion, `--schnitt` zeichnet die Box als SVG (`Spulenhalterung/schnitt_elektronikbox.svg`).

```
  Querschnitt durch das geschlossene Kastenprofil (11,3 mm schmal, 0 % Infill)

               2,0 mm Klemmdeckel (bündig versenkt, mit Klemmrippen, katzensicher)
                   ▼
       ┌──────────╦═╦──────────┐  z = 36,0 mm
       │ 2,4 mm   ╚╦╝   2,4 mm │
       │ Innenwand ║  Außenwand│  ◄── 6,5 × 32,0 mm Spulennut (für 2 × 30 mm Spule + Spiel)
       │ (glatt)  ▓▓▓          │
       └───────────────────────┘  z = 0,0 mm (2,0 mm geschlossener Boden)
```

| Komponente | Druck (PETG) | Hinweis |
|---|---|---|
| `Rahmen_A_oben` (1 ×, 204,8 × 211,8 × 36,0 mm, ca. 87 g, **neu in Rev. 5**) | flach auf `z = 0`, 6 Wandlinien, ohne Stützen | Oben-Rechts (`0°`), senkrechter Schenkel 12 mm länger als bei `Rahmen_A`, sonst gleich (Zapfen, Bodennasen, Lasche, Ausbrechmembran) |
| `Rahmen_B_oben` (1 ×, 194,8 × 201,8 × 36,0 mm, ca. 87 g, **neu in Rev. 5**) | flach auf `z = 0`, 6 Wandlinien, ohne Stützen | Oben-Links (`0°`), senkrechter Schenkel 12 mm länger als bei `Rahmen_B`, sonst gleich |
| `Deckel_A_oben`, `Deckel_B_oben` (je 1 ×, ~10 g, **neu in Rev. 5**) | lokal bereits glatt auf `z = 0`, ohne Stützen | Deckel der oberen Rahmen, ebenfalls 12 mm länger. Die alten oberen Deckel ließen an den Seiten einen Spalt über der Spule |
| `Rahmen_A` (1 ×, 204,8 × 199,8 × 36,0 mm) | flach auf `z = 0`, 6 Wandlinien, ohne Stützen | Unten-Links (`180°`), wie Rev. 3. Schwalbenschwanz-Zapfen außen, Boden-Puzzlenasen, Außenlasche und `0,45 mm` Ausbrechmembran für die Zuleitung |
| `Rahmen_B` (1 ×, 194,8 × 189,8 × 36,0 mm) | flach auf `z = 0`, 6 Wandlinien, ohne Stützen | Unten-Rechts (`180°`), wie Rev. 3. Passende Schwalbenschwanz-Taschen; im Slicer lassen sich 2–3 L-Segmente ineinander verschachteln |
| `Deckel_A`, `Deckel_B` (je 1 ×, ~10 g) | lokal bereits glatt auf `z = 0`, ohne Stützen | unten, wie Rev. 3. Bündiger `2 mm` Klemmdeckel mit Klemmrippen (`0,15 mm` Spiel, `0,15 mm` Pressung) und feiner Schraubendreher-Hebelkerbe |
| `Standfuss` (2 ×, 136 × 31,6 × 16 mm) | seitlich flach (`z = 0`), ohne Stützen | gewichtsoptimiertes Fachwerk (~18 g), greift an den Außenlaschen an (Spulenkammer bleibt zu) |
| `Verbindungskeil` (4 ×) | flach, ohne Stützen | verriegelt die 4 äußeren Schwalbenschwanz-Muffen bündig |
| `Riegel_Standfuss` (2 ×, mit Box 4 ×) | flach, ohne Stützen | werkzeugloser Steckriegel mit geschlitzter Snap-Fit-Federzunge, hält Standfüße und Box |
| `Elektronikbox` (1 ×, 210 × 90 × 102,9 mm, ca. 224 g) | aufrecht (Klauen unten), Brim, ohne Stützen | Kasten für Akku, ESP32 und Lesemodul oben auf dem Rahmen |
| `Elektronikbox_Deckel` (1 ×, ca. 52 g) | flach, Kragen oben | 4 × M3 in Einschmelzgewinden |
| `REF_Spule`, `REF_Akku` | nicht drucken | Platzhalter der eingelegten `360 × 350 × 30 mm` Spule, Akkuplatte und NP-F750 |

- **Parameter:** Alle Hauptmaße (`coil_width`, `coil_height`, `outer_play`, `slot_width`, `slot_depth`, `corner_radius`, `wall_thick`, `floor_thick`, `lid_thick`, `clearance`, `foot_span`, `foot_drop`) stehen oben im Skript und werden in Fusion unter *Ändern → Parameter ändern* angelegt. Falls die Spule flacher als 30 mm ist (z. B. dünner Drahtstrang), einfach `NUT_TIEFE` (`slot_depth`) kleiner stellen.
- **STL-Export:** `STL_EXPORT = True` oben im Skript schreibt alle Druckteile (mit Box und getrennten oberen Teilen 13) nach `~/Desktop/FusionExport/Spulenhalterung`. Für Rev. 5 nur `1_Rahmen_A_oben_1x`, `2_Rahmen_B_oben_1x`, `3_Deckel_A_oben_1x` und `4_Deckel_B_oben_1x` drucken.

**Nut 12 mm höher, nur oben (Rev. 5, Rückmeldung 02.12.2026: die Breite passt, in der Höhe wird die Spule im gedruckten Rahmen zusammengedrückt; Wunsch: nicht alle vier Rahmenteile neu drucken).** Die Stöße an den Seiten liegen auf halber Höhe (`y = 0`). Deshalb lässt sich die Höhe ändern, indem nur die beiden oberen Teile längere senkrechte Schenkel bekommen: `OBEN_LAENGER = 12` macht `Rahmen_A_oben`, `Rahmen_B_oben`, `Deckel_A_oben` und `Deckel_B_oben` je 12 mm länger, die Nut außen ist dann 364 × 366 mm (vorher 364 × 354), für eine Spule von ca. 360 × 362 mm mit 2 mm Spiel je Seite. Schwalbenschwänze, Bodennasen und Querlöcher an den seitlichen Stößen bleiben an derselben Stelle, die gedruckten unteren `Rahmen_A`, `Rahmen_B`, `Deckel_A`, `Deckel_B`, die Standfüße, Keile und Riegel passen unverändert. Neu drucken: **2 Rahmen (je ca. 87 g) und 2 Deckel (je ca. 10 g)**. Die Deckel müssen mit, weil die alten oberen Deckel an jeder Seite 12 mm zu kurz wären und dort die Spule offen ließen. Die Elektronikbox sitzt 12 mm höher, die Box selbst ist unverändert. `OBEN_LAENGER = 0` baut wieder vier gleiche Teile wie Rev. 3. Im neuen `Rahmen_A_oben` ist die Ausbrechmembran für die Zuleitung noch geschlossen. Gegen eine nachgebaute Fusion-API geprüft (Nut ringsum vom Deckel bedeckt, Stöße, Schwalbenschwänze, Keile und Riegel passen, untere Teile identisch mit Rev. 3/4), noch nicht in Fusion gelaufen, noch nicht gedruckt. Vor dem Druck die Spule nachmessen.

**Elektronikbox (Rev. 4, Wunsch 02.12.2026: Kasten für die Elektronik wie die Box der Napfstation, befestigt wie die Standfüße).** Sie sitzt mittig auf dem oberen Schenkel (ab Rev. 5 auf `Rahmen_A_oben` und `Rahmen_B_oben`) und hält genauso wie ein Standfuß: Zwei Klauen umgreifen die beiden oberen Laschen (x = ±93,7 mm), außen 49,4 mm auseinander wie die Backen des Standfußes. Je ein `Riegel_Standfuss` geht quer durch Klaue, Laschenschlitz und Klaue und rastet ein. Die Box liegt mit zwei Auflagen auf den Laschen; das Riegelloch der Klaue ist unten 0,5 mm länger, damit der Riegel nicht klemmt, falls die Auflage beim Druck etwas durchhängt.

```
  Querschnitt an einer Lasche (Blick entlang des Schenkels)

         ┌──────────────────────────────┐  Deckel mit Kragen, 4 x M3
         │  Akkuplatte ▓  NP-F750 ░░░   │
         │             ▓                │
         └╲                            ╱┘  45°: druckt ohne Stützen
           ╲___________  ____________╱
      Riegel ══╪═══╪══════════╪═══╪══►    Klaue | Lasche mit Schlitz | Klaue
               │   │▒ Lasche ▒│   │
               │   └──────────┘   │       Tunnelwand reicht 5 mm über den Rahmen
```

- **Tunnel:** Unter dem Boden läuft ein Tunnel über den Schenkel (0,3 mm Spalt je Seite, Wände 5 mm tief über die Rahmenflächen), über der Verbindermuffe 1,5 mm Luft. Darüber geht die Box mit 45° auf die volle Tiefe, so druckt sie aufrecht ohne Stützen; die Brücke über dem Tunnel ist 36,6 mm lang.
- **Zuleitung:** Ausbrechmembran bei x = 58 mm in Rahmen_A (ab Rev. 5 `Rahmen_A_oben`) öffnen, die Leitung kommt durch einen Durchlass 12 × 34 mm in der Tunneldecke in die Box. Den Durchlass gibt es auf beiden Seiten, die Box passt in beiden Richtungen.
- **Innen:** 205 × 85 mm, Boden 13,9 mm über dem Rahmen, Oberkante 97,9 mm. Die NP-F-Akkuplatte (92 × 52 × 23 mm, gemessen für die Napfstation) steht hochkant an einer Längswand auf zwei Stützen und wird wie bei der Napfstation mit M6 × 10 von außen verschraubt; vor dem NP-F750 bleiben 14 mm zum Abziehen. ESP32 und Lesemodul kommen auf die andere Hälfte (über dem genutzten Durchlass).
- **Deckel:** Kragen innen, vier Einschmelzgewinde M3 (ruthex RX-M3 × 5,7, Bohrung Ø 4,0, 7,5 tief) in Domen in den Ecken, Schrauben M3 × 10.
- **Spule abgleichen** erst mit aufgesetzter, bestückter Box: Akku und Elektronik sitzen direkt über der Spule.
- **Standsicherheit (Schätzung):** Mit Box und Akku liegt der Schwerpunkt ca. 34 cm hoch, die Halterung kippt quer schon ab ca. 11° (ohne Box 18°). Wenn sie zu leicht umfällt: `FUSS_SPANNWEITE` vergrößern (für 20° ca. 247 mm, braucht neue Standfüße) oder die Füße beschweren.
- Ohne Fusion mit einer nachgebauten API geprüft (02.12.2026: keine Überschneidung mit Rahmen, Deckeln, Keilen, Riegeln und Akku-Platzhaltern), noch nicht in Fusion gelaufen, noch nicht gedruckt.

## Leitwaende

Zwei gedruckte Wände hinter der [Spulenhalterung](#spulenhalterung), die die Katze zwingen, durch den Spulenrahmen zum Napf zu gehen, und ein flacher Kabelkanal, der die Antennenzuleitung vom Rahmen bis zur Box der Napfstation verdeckt (Wunsch des Entwicklers 03.12.2026, nach Fotos vom Aufbau). Entschieden: Wände komplett gedruckt, sie knicken hinter dem Napf ab und treffen sich in der Mitte (geschlossener Gang), ein Dach ist vorbereitet, aber noch nicht gebaut. `python3 cad/Leitwaende/Leitwaende.py` prüft ohne Fusion die Rahmenmaße gegen `Spulenhalterung.py`, den A1-Bauraum, ob jeder Schnitt Material trifft und Überschneidungen aller Teile mit Rahmen, Standfüßen, Box, Napfsockel und den Schrauben (Kopf, Schaft, Mutter, Raster ca. 1 mm); `--zeichnung` schreibt `Leitwaende/ansichten.svg` (Draufsicht, von vorn, von rechts, Schnitt mit dem Weg der Leitung). `python3 cad/Leitwaende/trockenlauf.py` lässt `run()` gegen eine nachgebaute Fusion-API laufen und vergleicht jede Extrusion mit dem Modell.

**Eckadapter ohne Wände (Rev. 4, Wunsch des Entwicklers 04.12.2026, Standard `WAENDE = False`):** Der Kabelkanal ist gedruckt, endet aber vor der unteren rechten Ecke, die Drähte liegen dort offen (Foto). Der `Eckadapter_rechts` ist die untere Rahmenklemme ohne Flansch für die Wand: Er umfasst den senkrechten Schenkel vorn, außen und hinten, deckt die Ecke mit dem Eckschacht ab und hat denselben Schlitz 26 × 10 mm für die Zunge, der gedruckte Kanal passt also. Gehalten wird er mit **einem Kabelbinder** um Adapter und Schenkel auf 95 mm Höhe, dort ist der Schenkel innen schon gerade; zwei Leisten (1,5 mm hoch) außen halten ihn in der Höhe. Klemmrippen oder Schnapphaken wären bei den 8 mm hohen Backen zu steif oder zu unberechenbar. Kabelbinder aus Nylon ohne Metallzunge, mindestens 150 mm lang (Schlinge ca. 110 mm), höchstens 4,8 mm breit, Verschluss außen am Adapter, Ende bündig abschneiden. Den Kanal bis zum Anschlag einschieben (die Rampe von `Kabelkanal_1` stößt an die Außenwand des Adapters): Die Zunge sitzt dann 13 mm tiefer im Eckschacht als im Modell, die Box steht ca. 287 statt 300 mm neben dem Rahmen. Mit `WAENDE = True` baut das Skript wieder Wände, Rahmenklemmen und Schrauben wie in Rev. 3.

```
  Draufsicht (Katze kommt von oben)                       Querschnitt Kabelkanal

  Klemme ##====== Spulenrahmen ======## Klemme ═══ Kanal ═══[Haube]|Box|       ______
         |  Fuß []              [] Fuß  |                                     /  12  \     8 hoch
         |        ( Napfsockel )        |  Seitenwand: Haut 1,6 mm innen,    /        \
         |        (    Napf    )        |  Stege 12 mm außen, Schlitze 10 mm /___┌─┐___\
         |______________________________|                                      Nut 6 × 4
               Rückwand, in der Mitte verschraubt                            ←── 40 ──→
```

| Teil | Druck (PETG) | Hinweis |
|---|---|---|
| `Wand_rechts_seite_unten/_oben`, `Wand_links_seite_unten/_oben` (je 240,8 × 205 × 13,6 mm, ca. 76 g) | flach, glatte Innenseite aufs Bett, ohne Stützen | Seitenwand vom Rahmen bis hinter die Rückwand, zwei Reihen à 205 mm |
| `Wand_rechts_hinten_unten/_oben`, `Wand_links_hinten_unten/_oben` (je 205 × 184,8 × 13,6 mm, ca. 62 g) | wie oben | halbe Rückwand, in der Mitte mit der anderen Hälfte verschraubt |
| `Eckadapter_rechts` (110 × 48,8 × 41,6 mm, ca. 31 g, nur mit `WAENDE = False`) | aufrecht, ohne Stützen | wie `Rahmenklemme_rechts_unten`, aber ohne Flansch und Schraublöcher, dafür außen zwei Leisten für den Kabelbinder (zwischen ihnen 95 mm über dem Boden) |
| `Rahmenklemme_rechts_unten`, `_links_unten` (110 × 58,8 × 41,6 mm, ca. 36 g) | aufrecht, ohne Stützen | umfasst den senkrechten Schenkel vorn, außen und hinten (0,4 mm Spiel, Backen 8 mm über den Rahmenflächen) und deckt die untere Ecke ab (Eckschacht). Rechts mit Schlitz 26 × 10 mm (darüber 45°) für die Zunge des Kanals |
| `Rahmenklemme_rechts_oben`, `_links_oben` (40 × 41,6 × 22 mm, ca. 8 g) | aufrecht | z = 315–355 mm, zwischen Verbindermuffe und oberer Ecke. Zuerst drucken: Passprobe für das Spiel |
| `Kabelkanal_1` (163 × 40 × 8 mm, ca. 33 g) | flach, Unterseite aufs Bett | Zunge durch den Schlitz in den Eckschacht, Rampen ca. 30°, Leitungsnut 6 × 4 mm unten, Schwalbenschwanz zum zweiten Teil |
| `Kabelkanal_2` (153 × 44 × 40 mm, ca. 60 g) | flach, Unterseite aufs Bett | Rampe bis vor die Box, Haube (25 mm breit, 44 hoch) zwischen den Schwalbenschwanzleisten der Box, innen ein Hohlraum 10 mm breit bis zum Loch Ø 8 in der Seitenwand der Box |
| `REF_Rahmen`, `REF_Standfuss_*`, `REF_Box`, `REF_Napfsockel` | nicht drucken | Platzhalter (Spulenhalterung Rev. 5, Box der Napfstation Rev. 13, Sockel_rund) |

- **Gang:** innen 369,6 mm breit (der lichte Durchgang des Rahmens ist 346 mm), 230 mm tief hinter dem Rahmen, Wände 410 mm hoch (Rahmen 402,4 mm). Der Napfsockel 162 × 176 mm passt zwischen die Standfüße direkt hinter den Rahmen, dann liegt der Nacken beim Fressen nah an der Spulenebene (nicht gemessen). Hinter dem Sockel bleiben 48 mm.
- **Sichtschlitze** 10 mm breit, höchstens 40 mm lang (keine Pfote passt durch, wie die Lüftungslöcher der Kastenfalle), die Katze sieht hinaus. `SICHTSCHLITZE = False` macht die Haut geschlossen.
- **Schrauben:** 30 × M4 × 10 aus Polyamid mit Mutter, kein Metall in Spulennähe. 8 Klemme–Wand, 10 im Stoß der Reihen (senkrecht durch die Stege), 8 an den Ecken (durch die Seitenhaut und den Endsteg der Rückwand), 4 hinten in der Mitte. Löcher Ø 4,5.
- **Dach vorbereitet:** In den oberen Stegen sind dieselben Löcher wie im Stoß der Reihen (3 je Seite, 2 je Rückwandhälfte), für spätere Halter.
- **Zuleitung:** Sie kommt aus der Rundung der unteren Ecke (auf den Fotos rechts, `KABEL_SEITE`), fällt im Eckschacht auf den Boden und läuft unter der Zunge durch den Schlitz in die Nut des Kanals. Weg im Kanal ca. 369 mm (Austritt bei 45° angenommen), gespannt ohne Kanal 313 mm. Box und Kanal liegen in der Mitte der Rahmentiefe (y = −18 mm), die Vorderkante der Box 28 mm davor, damit ihr Loch Ø 8 (gemessen 03.12.2026: 28 mm hinter der Vorderkante, 33 mm hoch) auf der Kanalmitte liegt. Die Haube (Rev. 2: 44 mm hoch) sitzt 1 mm hinter der vorderen Leiste.
- **Abstand der Box** (`BOX_ABSTAND`, Rahmenaußenseite bis Seitenwand der Box, seit Rev. 3 300 mm: so steht die Box seit 03.12.2026; die Zuleitung ist lang genug, der Abstand frei wählbar). Steht die Box anders, nur `BOX_ABSTAND` ändern und die beiden Kabelkanäle neu drucken. `python3 sim/boxabstand.py` schätzt zwei Wirkungen: Der Inhalt der Box (Akkuzellen, Akkuplatte, Platinen) verstimmt die große Spule schon ab ca. 10 cm kaum noch (als leitende Kugel r = 3 cm: unter 0,01 %), weil er klein gegen die Spule ist. Störungen der Elektronik koppeln so stark ein, wie das Feld der Spule am Ort der Box ist: neben dem Rahmen bei 10 cm ca. 25 %, 20 cm 8 %, 30 cm 4 %, 40 cm 2 % der Spulenmitte; vor oder hinter der Spule ist es drei- bis viermal so viel. Deshalb: neben den Rahmen, mindestens 20 cm, 30 cm sind gut, mehr bringt wenig. Die Zuleitung selbst verstimmt mehr als die Box (ihre Kapazität liegt parallel zum Schwingkreis): verdrillt lassen, Überlänge in der Box hin und her legen, am endgültigen Platz nachstimmen. Mit zwei Kanalteilen geht das Skript von 15 bis 47 cm. Gemessen wird nach `docs/06`.
- **Aufbau:** Je Seite die beiden Platten am Reihenstoß verschrauben, die Rückwandhälfte an die Seitenwand, dann die Klemmen an den vorderen Steg. Die Leitung flach auf den Boden legen, die Wand von der Seite an den Rahmen schieben, bis die Klemmen den Schenkel umfassen (der Schlitz geht über die Leitung). Hinten in der Mitte verschrauben. Kanal_1 mit der Zunge voran durch den Schlitz schieben, Kanal_2 einhängen, Box an die Haube stellen.
- **Offen:** Die Wände sind oben offen, 41 cm überspringt eine Katze. Unter dem Rahmen bleiben wie bisher 31,6 mm frei. Reichweite nach dem Aufbau mit dem Testchip nachmessen (`docs/06`).
- Ohne Fusion geprüft (03.12.2026: keine Überschneidung, alle Schnitte treffen Material, Trockenlauf in allen vier Achslagen; 04.12.2026 Rev. 4 mit und ohne Wände, dazu der Kanal am Anschlag gegen Adapter, Rahmen und Standfuß), noch nicht in Fusion gelaufen. Gedruckt ist der Kabelkanal (Foto 04.12.2026), Wände, Klemmen und Adapter nicht.

## ChipLeser_Fraestest

**Nicht mehr aktuell** (Entscheidung 29.11.2026), nie gebaut, bleibt im Repo. Zwei Teststationen ohne Falle (Rev. 1, geplant 13.11.2026; Rev. 2 vom 03.12.2026 bringt nur den neuen Materialblock, Geometrie unverändert): Spanplatten 450 × 250 × 19 mm mit von unten eingefräster Antenne, auf denen eine Katze frisst. Aufgabe, Erwartung des Modells und Messablauf stehen in [`docs/13`](../docs/13-fraestest.md).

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

**Prüfen ohne Fusion:** `python3 ChipLeser_Fraestest/pruefen.py` baut das Modell ohne Fusion nach und meldet Überschneidungen, verdrehte Bereiche, Schnitte ins Leere, Teile, die unten oder über der Platte herausschauen, den Überhang des Spulenträgers, den Bauraum des A1 und den Bericht des Skripts. `python3 ChipLeser_Fraestest/trockenlauf.py` führt zusätzlich `run()` vollständig aus, gegen eine Attrappe der Fusion-API: Es findet Tippfehler und falsche Aufrufe im Fusion-Teil, vergleicht jede Extrusion mit dem Prüfmodell und prüft, dass jeder Körper ein Material aus `MATERIALIEN` mit der Dichte der Tabelle bekommt und der Validierungsbericht keine `!`-Zeile hat. Einen Lauf in Fusion ersetzt das nicht. **Fräsplan:** `python3 ChipLeser_Fraestest/fraesplan.py` schreibt `fraesplan/Fraesplan.html` (5 Blätter A4 quer: Übersicht, Platte R und K von unten, Oberseite mit Napfmarken und Messpunkten, Schnitte), das PDF entsteht daraus über „Drucken → Als PDF“ (A4 quer, ohne Ränder). Beide lesen die Maße direkt aus dem Fusion-Skript, nach Änderungen neu laufen lassen. **STL:** `STL_EXPORT = True` oben im Skript schreibt die Druckteile nach `~/Desktop/FusionExport/ChipLeser_Fraestest`.

## Kastenfalle

Modell der **eigenen Kastenfalle** (Rev. 39), innen 750 × 330 × 250 mm (bis Rev. 22 250 mm breit), mit der Elektronik vorn auf dem Dach und der **Napfspule** um den Fallenraum am Futternapf (ab Rev. 28; ab Rev. 29 in einem Wickelrahmen; ab Rev. 30 in Spulennuten oben im Boden und unten in den Oberholmen; ab Rev. 32 Wickelrahmen in zwei Lagen, ohne Stützen druckbar; ab Rev. 33 Wickelkanal 1 mm tiefer; ab Rev. 34 Abdeckstreifen für die Seitenschenkel; ab Rev. 35 Klebezunge, der verklebte Rahmen hält von allein; ab Rev. 36 Spulennuten 18 breit in drei Gängen, Rahmen überall 17,4 mm stark mit Rippe, steifer; ab Rev. 37 Schwalbenschwänze an allen Stößen und Steckstifte zwischen den Lagen, zusätzlich verklebt; ab Rev. 38 die Stöße oben und unten verschraubt, ab Rev. 39 für Senkschrauben M3 × 12; Rev. 23 bis 27 Eingangsspule im Stirnbrett). Konzept, Zuschnittliste und offene Punkte stehen in [`docs/07`](../docs/07-kastenfalle.md), Lesen und Auslösen am Napf in [`docs/08`](../docs/08-erkennung-und-chippruefung.md#lesen-am-napf-rev-28), die Schaltung in [`docs/10`](../docs/10-schaltung.md).

```
  Tür  Stirnbrett  Halter  Magnet (auf dem Dach)
   ║    ┃          ┌─┐ ┌──────┐
 ──╫────┨──────────┼─┼─┤      │   gespannt: Stift durch das Stirnbrett ins Loch der Tür
   ║    ┃          └─┴─┴──────┘   zu: Stift liegt 2,5 mm über der Türoberkante
   ║    ┣━━━━━━━━━━━━━━━━━━━━━━━ Dach
```

**Aufbau im Browser** (ab Rev. 11): Jedes Teil ist eine eigene Komponente mit genau einem Körper, gleich benannt. Die Teile liegen in sechs Gruppen: `Geruest_Spanplatte`, `Polycarbonat`, `Druckteile`, `Kaufteile`, `Elektronik` (Platzhalter der Schaltung, ab Rev. 12) und `Referenz` (übrige `REF_`-Platzhalter). Alle Komponenten sitzen unverschoben im Ursprung der Falle und sind fixiert. Bewegt wird nur über die Parameter.

**Antenne** (ab Rev. 28, [`docs/07`](../docs/07-kastenfalle.md#napfspule-am-futternapf-rev-28)): die **Napfspule**, eine selbst gewickelte Rahmenspule (Startwert 23 Windungen CuL 0,4 für ca. 570 µH, `NS_WINDUNGEN`, `NS_DRAHT_MM`) um den Fallenraum bei `ns_x` = 575 mm, 105 mm vor der Napfmitte. **Ab Rev. 29** ([`docs/07`](../docs/07-kastenfalle.md#wickelrahmen-und-spulennuten-rev-30)) liegt sie in einem gedruckten **Wickelrahmen** aus vier Ecken (`Wickelrahmen_*`, `SR_ECKEN`, `wickelrahmen_bauen()`), zugleich Wickelform: Kanal `ns_t` = 3 mm breit, nach außen offen, Grund `sr_grund`, Wicklung `ns_w` = 3 mm (bis Rev. 32 2 mm), darüber `sr_sil` = 1 mm Silikon, Wände `sr_wand` (ab Rev. 36 die Auflage des Abdeckstreifens), an den Seiten und oben bis Rev. 35 `sr_breit` = 12 mm lang (ab Rev. 36 überall `sr_x0` bis `sr_x1`, 17,4 mm), Ecken des Kanalgrunds mit `sr_radius`. **Ab Rev. 30** steckt der Rahmen unten in der Spulennut oben im Boden (`Spulennut_Boden`) und oben in den Spulennuten unten in den Oberholmen (`Spulennut_Oberholm_*`), beide `bn_b` × `bn_t` = 6 × 14,5 mm (bis Rev. 32 13,5) (`bn_t` abgeleitet, damit der Rahmen 1 mm unter bzw. 0,5 mm über dem Grund der Seitenwandnuten durchgeht), außen gestoppt mit rundem Ende (`bn_y`). In den Nuten ist er schmal (`sr_x1`), in der Vertiefung neben den Seitenwänden und als **Steg** zwischen den Oberholmen 12 mm lang; der Steg reicht bis `sr_z2` = `innen_h`, 1 mm unter dem Dach, Unterkante vorn gefast (`sr_steg_fase`), hinten gerundet (`sr_steg_r`). Füllstücke schließen die Nuten im Fallenraum bis `sr_luft` unter bzw. über die Holzfläche (`sr_fy`, `sr_hy`, `sr_fz0`, `sr_fz1`). Die Spulenenden verlassen den Kanal am rechten Seitenschenkel (`NS_ENDEN_SEITE`) `sr_ende_ab` unter dem Oberholm (`sr_ende_z`) und gehen von unten durch eine Kerbe in den Kabelkanal, der durchläuft. `wickelbrett()` nennt das Wickelbrett. **Ab Rev. 32** ([`docs/07`](../docs/07-kastenfalle.md#zwei-lagen-versetzte-stöße-rev-32)) besteht der Rahmen aus zwei Lagen (`SR_LAGEN`), geteilt an der Rückseite des Kanals (`sr_kx1`): `Wickelrahmen_vorn_*` (Kanalgrund, vordere Wand, Füllstücke, Fase am Steg, oben eine Feder `sr_feder_b` × `sr_feder_h` = 0,6 × 0,4 mm, auch um die Ecken) und `Wickelrahmen_hinten_*` (hintere Wand bis `sr_x1`, Steg bis Rev. 35 bis `sr_x2`, ab Rev. 36 bis `sr_x1`, in der Vorderseite die Nut `sr_nut_b` × `sr_nut_t` = 0,9 × 0,6 mm mit `sr_feder_spiel` 0,15 mm je Seite). Die Stöße der hinteren Lage liegen `sr_versatz` = 30 mm daneben (`sr_stoss()`, `sr_bereich()`, Feder und Nut aus `sr_feder()`, um die Ecke als Vieleck mit `SR_BOGEN` Strecken). Beide Lagen liegen beim Druck mit der Vorderseite auf dem Bett, ohne Überhang; `pruefen.py` prüft das (`wickelrahmen_druck()`: Schnitte quer zu den Schenkeln, höchstens 45°, Brücken bis 2 mm) und dass die Feder frei in der Nut liegt. Die Seitenschenkel sind seit Rev. 32 schmal (5,4 mm), `sr_breit` gilt nur noch für den Steg. **Ab Rev. 33** ([`docs/07`](../docs/07-kastenfalle.md#wickelkanal-mit-spiel-rev-33)) ist der Wickelraum 3 statt 2 mm tief (`ns_w`), die Wicklung hat Spiel; der Rahmen ist 5,5 mm stark (`sr_d`), die Spulennuten 14,5 mm tief, darunter bzw. darüber bleiben 4,5 mm Holz (der Bericht warnt unter 4,5 mm). **Ab Rev. 34** ([`docs/07`](../docs/07-kastenfalle.md#abdeckstreifen-rev-34)) liegt auf jedem Seitenschenkel ein Abdeckstreifen (`Wickelrahmen_Abdeckung_links`, `…_rechts`, `sr_abd_*`): `sr_abd_d` = 1,2 mm über die ganze Außenseite, darunter eine Rippe `sr_abd_rippe` = 0,5 mm in den Kanal (`sr_abd_spiel` je Seite), von `sr_abd_z0` bis `sr_abd_z1`, auf der Seite der Spulenenden bis `sr_abd_ze` (`sr_abd_oben()`); `pruefen.py` prüft ihn flach mit der Außenseite auf dem Bett; `python3 Kastenfalle/abdeckstreifen_stl.py` schreibt beide Streifen ohne Fusion als STL in Drucklage nach `Kastenfalle/stl/`. **Ab Rev. 35** ([`docs/07`](../docs/07-kastenfalle.md#klebezunge-rev-35)) läuft der Kanalgrund der vorderen Lage an den Seitenschenkeln in der Vertiefung (`sr_kz0` bis `sr_kz1`) und unter dem Steg hinter dem Kanal als Klebezunge bis `sr_x2` weiter (`_Zunge_Seite`, `_Zunge_Steg`), die hintere Lage liegt dort mit dem Klebespalt `sr_kl_spiel` = 0,2 mm außen an ihr (`_Lasche_Seite`, `_Falz_Seite`, `_Falz_Steg`); `sr_steg_r` = 1,5 mm rundet jetzt die Zunge. `pruefen.py` misst die Klebeflächen zwischen den Lagen (`klebeflaechen()`): Jede Ecke braucht zwei Brücken von mindestens 150 mm² (`KLEBE_MIN`), alle hängen zusammen. **Ab Rev. 37** ([`docs/07`](../docs/07-kastenfalle.md#steckverbindungen-rev-37)) halten Steckverbindungen den Rahmen zusammen, verklebt wird zusätzlich: an jedem Stoß ein Schwalbenschwanz in der Rahmenebene durch die ganze Lage (`sr_sw_l`, `sr_sw_b0`, `sr_sw_b1`, `sr_sw_spiel`; `sr_schwalben()` nennt die Stöße, `sr_baender()` den Querschnitt einer Lage am Stoß, `sr_schwalbe_form()` Zapfen und Aufnahme, `sr_abschneiden()` beschneidet den Zapfen auf die Bänder, `sr_schwalbe_wand()` die dünnste Wand), dazu 10 lose Steckstifte zwischen den Lagen (`Wickelrahmen_Stift_*`, Achtkant aus `sr_achtkant()`, Lage aus `sr_stifte()`, `sr_stift_*`). Der Steg reicht so tief wie die Füllstücke (`sr_sz0`), `sr_steg_r` und die Zunge unter dem Steg entfallen; die hintere Lage hat an den Seiten eine Rippe hinter dem Abdeckstreifen (`sr_rx2`) und liegt beim Druck mit der Rückseite auf dem Bett. `wickelbrett()` gibt nur noch Breite und Höhe (Rechteck). `pruefen.py` prüft Hinterschnitt und Stifte (`steckverbindungen()`). `python3 Kastenfalle/wickelrahmen_3mf.py` (braucht `pip install manifold3d numpy`) baut alle Druckteile des Rahmens ohne Fusion als Netze nach (CSG aus den Quadern, Zylindern und Prismen des Aufzeichners), dreht sie in Drucklage, verteilt sie auf zwei Platten des A1 und schreibt `Kastenfalle/druck/Wickelrahmen_Druckteile.3mf` (Bambu-Studio-Projekt mit Platten, Stifte mit 100 % Füllung) und die Vorschau `Wickelrahmen_Platten.svg`. Mit `--innen-h 300` entsteht ein zweiter Rahmen, innen 30 statt 25 cm hoch, nur zum Testen (passt nicht in die Falle, 15.12.2026): `Wickelrahmen_30cm_Druckteile.3mf` mit drei Platten, die Abdeckstreifen (278/270,5 mm) diagonal auf der dritten. **Ab Rev. 38** ([`docs/07`](../docs/07-kastenfalle.md#verschraubte-stöße-oben-und-unten-rev-38)) sind die Stöße oben und unten mit je einer Senkschraube M3 × 16 (DIN 963) und Mutter (DIN 934) aus Polyamid verschraubt (`sr_schrauben()`, `sr_schr_*`, `sr_senk_d`, `sr_mu_*`, `sr_schicht`): vorn Loch mit Senkung in Stufen einer Schicht (`sr_senkung_stufen()`), hinten eine Sechskanttasche für die Mutter (`sr_sechskant()`, `sr_mu_x0`) mit zwei Brückenschichten, als Kaufteile `Schraube_Wickelrahmen_*` und `Mutter_Wickelrahmen_*`. Die Stöße der hinteren Lage liegen oben und unten `sr_versatz_ou` = 57 mm daneben (an den Seiten weiter `sr_versatz`), oben hinten trägt die rechte Ecke den Zapfen. `bohrlehre_wickelrahmen()` baut die ausgeblendete `Bohrlehre_Wickelrahmen` (`sr_lehre_*`) für schon gedruckte vordere Ecken. `pruefen.py` prüft die Verschraubung und die Bohrlehre (`verschraubung()`, Druck Schicht für Schicht mit `druck_lokal()`), `wickelrahmen_3mf.py` legt die Bohrlehre auf Platte 2 und lässt die Brücken an Tasche und Senkung zu. **Rev. 31:** lose Flachdübel in nach hinten offenen Taschen an den Stößen (`Wickelrahmen_Duebel_*`, `sr_duebel_*`), nur im Git-Verlauf. **Rev. 29:** unten in einer Nut 6 × 6 unter dem Boden, oben auf zwei Auflagen (`Spulenauflage_*`) über den Dachleisten, von hinten aufgeschoben, Kerbe im Rahmen, Kabelkanäle unterbrochen; nur im Git-Verlauf. **Rev. 28:** Ring aus vier Trägern mit Zungen und vier Deckeln, unten unter dem Boden auf zwei Kufen (`Spulenhalter_*`, `Kufe_*`, `sp_*`, `kufe_*`), nur im Git-Verlauf. `spulenfeld()` und `nacken_feld()` (Biot-Savart wie `sim/napfspule.py`) prüfen im Bericht das Feld am Nacken der fressenden Katze (Grenze 60 % der Spulenmitte) und an Elektronik, Akku und Hubmagnet (Grenze 5 %). Die Außenbreite bleibt 400 mm (`aussen_y = pg_aussen + holz_ueber`). **Rev. 23 bis 27:** gekaufte Rahmenantenne als Eingangsspule in einer U-Nut im Stirnbrett und einer Quernut im Boden, mit Abdeckleisten (`Spulenleiste_*`, `es_*`); Rev. 27 setzte dazu Gehäuse und Hubmagnet ans Heck (Riegelstange aus GFK). Beides nur im Git-Verlauf. Die Schalter `STUFE` und `BODENSPULE` (Rev. 16–22: Dachantenne, Bodenspule, Seitenantenne, Rahmenspule mit Spulenhaltern und Kufen) sind mit diesen Varianten entfallen ([`docs/07`](../docs/07-kastenfalle.md#frühere-antennen-bis-rev-22)).

**STEP-Export:** Oben im Skript `STEP_EXPORT = True` setzen. Dann schreibt der Lauf je Teil eine Datei (`Boden.step`, `Fuehrung_vorn_links_1.step`, …), dazu die ganze Falle als `Kastenfalle.step`, nach `~/Desktop/FusionExport/Kastenfalle` (`EXPORT_ORDNER`). Die `REF_`-Platzhalter bekommen keine eigene Datei, die ausgeblendete Bohrlehre schon. Jedes Teil liegt in seiner Datei dort, wo es in der Falle sitzt, im Slicer also erst auf die Druckfläche legen. Standard ist aus, damit nicht jeder Lauf auf die Festplatte schreibt.

**Zuschnitt-Zeichnungen Polycarbonat:** [`Kastenfalle/zuschnitt/Zuschnitt_Polycarbonat.pdf`](Kastenfalle/zuschnitt/Zuschnitt_Polycarbonat.pdf) (A4 quer, 5 Blätter: Bestellliste, Dach, Seitenwand links, Seitenwand rechts, Tür) und je Teil eine DXF 1:1 für Händler mit CNC. Alle Bohrungen als Koordinaten ab der linken unteren Ecke der Ansicht, Ansicht = Außenseite (UV-Schutz). Die Seitenwände sind Spiegelbilder, bei beidseitig UV-geschützter Platte sind sie gleich. Das Riegelloch der vorderen Tür wird nicht bestellt, sondern beim Einbau gebohrt. **Zuschnitt-Zeichnungen Spanplatte:** [`Kastenfalle/zuschnitt/Zuschnitt_Spanplatte.pdf`](Kastenfalle/zuschnitt/Zuschnitt_Spanplatte.pdf) (7 Blätter: Zuschnittliste, Boden im Maßstab 1:5, Stirnbrett, Heckbrett, ab Rev. 30 Oberholm links und rechts (spiegelbildlich wegen der Spulennut), ab Rev. 26 Dachleiste im Maßstab 1:2) mit Türöffnung, Nuten (Breite, Tiefe, Seite, gestoppte Enden), Sacklöchern und ab Rev. 30 den Spulennuten oben im Boden und unten in den Oberholmen (Rev. 29: in der Unterseite des Bodens), alle Maße ab dem Nullpunkt der Ansicht (Rev. 23 bis 27: Spulennut im Stirnbrett und Quernut im Boden). Bis Rev. 22 gab es ein Blatt für die Unterseite des Bodens (Bodenspule). Beide Sätze erzeugt `python3 Kastenfalle/zuschnitt.py` (nur Python, liest Maße, Nuten und Bohrungen direkt aus dem Fusion-Skript). Nach Änderungen am Modell neu erzeugen; das PDF entsteht aus der HTML-Datei über „Drucken → Als PDF“ (A4 quer, ohne Ränder). **Anleitung für die Holzteile:** [`Kastenfalle/zuschnitt/Holzbearbeitung.pdf`](Kastenfalle/zuschnitt/Holzbearbeitung.pdf) (8 Blätter A4 quer: Übersicht und Arbeitsfolge, Oberfräse einrichten, Boden, Oberholme als Paar, Stirn- und Heckbrett, Dachleisten und Wickelbrett, Kanten/Versiegeln/Trockenaufbau, Prüfliste) mit Aufspannung, Anschlagmaßen, Zustellungen und Schnitten durch die Nuten, erzeugt von `python3 Kastenfalle/holzbearbeitung.py` (nutzt `zuschnitt.py`, prüft die Maße gegen dessen Plattendaten). **Schritt für Schritt:** [`Kastenfalle/zuschnitt/Holzteile_Schritt_fuer_Schritt.pdf`](Kastenfalle/zuschnitt/Holzteile_Schritt_fuer_Schritt.pdf) (A4 hoch, 24 Schritte mit Skizzen und Prüftabellen), erzeugt von `python3 Kastenfalle/holz_schritte.py --pdf` (PDF über Chrome im Headless-Modus).

| Teil (Komponente) | Material | Hinweis |
|---|---|---|
| `Boden`, `Stirnbrett`, `Heckbrett`, `Oberholm_*` | Spanplatte 19 mm | Gerüst, selbst sägen, mit Nuten für das Polycarbonat. Ab Rev. 23 400 mm breit, Oberholme 62 mm. Spulennut und Quernut der Eingangsspule (Rev. 23 bis 27) entfallen ab Rev. 28. Ab Rev. 30 die Spulennuten 6 × 13,5 (ab Rev. 33 6 × 14,5, ab Rev. 36 18 × 14,5 aus drei Gängen mit dem Fräser `bn_fraeser`, runde Enden `…_Ende_*`) für die Napfspule oben im Boden (`Spulennut_Boden`) und unten in beiden Oberholmen (`Spulennut_Oberholm_*`), die Oberholme sind damit spiegelbildlich (Rev. 29: Nut 6 × 6 unten im Boden) |
| `Dachleiste_links_vorn`, `…_hinten`, `Dachleiste_rechts_*` | Spanplatte 19 mm | ab Rev. 26: je Seite zwei Leisten 352,5 × 47 mm, außen bündig auf die Oberholme geschraubt (Spax 4 × 35 Senkkopf). Ein Falz in ihrer Unterseite bildet mit dem Oberholm die Nut für die Längsseite des Daches. Lücken `dl_luecke` = 15 mm vorn, in der Mitte und hinten lassen Regenwasser ab (`DACHLEISTE_TEILE` = 2) |
| `Dach`, `Seitenwand_*`, `Tuer`, `Tuer_hinten` | Polycarbonat 4 mm | Zuschnitt, im Modell durchsichtig. Seitenwände und (ab Rev. 26) Dach ringsum in Nuten, mit Spiel und Dichtband, ohne Schrauben; das Dach ist 32 mm eingerückt und schwebt `nut_spiel / 2` über dem Oberholm (`dach_z0`); beide mit Lüftungslöchern. Jede Tür ist eine einzelne Platte, hinten ohne Riegelloch. Geschlossen steht sie auf dem Anschlag in den Führungen, 25 mm über dem Boden, ohne Schwelle davor ([`docs/07`](../docs/07-kastenfalle.md#schwanzschutz-nachrechnung)) |
| `Fuehrung_vorn_links_1` … `Fuehrung_hinten_rechts_2` | PETG | Führungsschienen mit Schlitz für die Türen, je Seite in Abschnitte geteilt, die auf den A1 passen (Anzahl und Stoß beim Skriptlauf, der Stoß hält Abstand zu den Löchern). Hinten mit Löchern für die Steckbolzen. Flach auf der Rückseite drucken |
| `Magnethalter` | PETG | auf dem Dach hinter dem Stirnbrett |
| `Riegelstift` | Stahl Ø 5 | |
| `Steckbolzen_links`, `Steckbolzen_rechts` | Stahl Ø 5 | Riegel der hinteren Tür per Hand, Stellung `steck_z` |
| `REF_Hubmagnet`, `REF_Napf` | | nur Platzhalter zum Prüfen der Lage |
| `REF_Napfspule` | Kupfer | ab Rev. 28: Wicklung der Napfspule (ab Rev. 29 `ns_t` × `ns_w` = 3 × 2 mm am Kanalgrund des Wickelrahmens, ab Rev. 33 3 × 3 mm), Drahtmitte 347 × 254,5 mm (Rev. 30 bis 32: 346 × 253,5), Mitte 115 mm hoch (Rev. 29: 406 × 294, Mitte 131). Bis Rev. 27 `REF_Eingangsspule` |
| `Wickelrahmen_vorn_oben_links`, `…_vorn_oben_rechts`, `…_vorn_unten_links`, `…_vorn_unten_rechts` | PETG oder ASA | ab Rev. 32: vordere Lage des Wickelrahmens, je ein L bis 192 × 141 × 17,4 mm (ab Rev. 38 unten links und oben rechts mit Loch und Senkung für eine Schraube, ab Rev. 39 am Grund einer Bohrung Ø 6 × 4; Rev. 37 mit Zapfen der Schwalbenschwänze und Stiftlöchern; Rev. 36 186 × 135 × 17,4; Rev. 35 176 × 135 × 12, Rev. 33/34 × 4,6): Kanalgrund, vordere Kanalwand (ab Rev. 36 7,2 mm), Füllstücke, Fase am Steg, oben die Feder, ab Rev. 35 die Klebezunge an Seiten und Steg, ab Rev. 36 die Rippe 10 mm nach außen an den Seitenschenkeln (`sr_rippe`). Mit der Vorderseite auf das Druckbett, ohne Stützen. Bis Rev. 31 eine Ecke `Wickelrahmen_<Ecke>` (ab Rev. 29, ersetzte `Spulenhalter_*`, `Spulenhalter_Deckel_*` und `Kufe_*` der Rev. 28, ab Rev. 30 die `Spulenauflage_*` der Rev. 29) mit Flachdübeln `Wickelrahmen_Duebel_*` (Rev. 31) |
| `Wickelrahmen_hinten_oben_links`, `…_hinten_oben_rechts`, `…_hinten_unten_links`, `…_hinten_unten_rechts` | PETG oder ASA | ab Rev. 32: hintere Lage, je ein L bis 243 × 171 × 7,2 mm (ab Rev. 38 Stöße oben und unten 57 mm versetzt, unten rechts und oben links die Tasche für eine Mutter; Rev. 37 222 × 171 mit Rippe an den Seiten, Schwalbenschwänzen und Stiftlöchern, mit der Rückseite auf das Druckbett; Rev. 36 206 × 146; Rev. 35 × 7,8): hintere Kanalwand (ab Rev. 36 überall 7,2 mm, vorher 1,2), Füllstücke, oben der Steg unter dem Dach, unten die Nut für die Feder; ab Rev. 35 an Seiten und Steg mit Falz und mit 0,2 mm Klebespalt an der Klebezunge der vorderen Lage. Stöße 30 mm (ab Rev. 38 oben und unten 57 mm) neben denen der vorderen Lage. Bis Rev. 36 mit der Vorderseite, ab Rev. 37 mit der Rückseite auf das Druckbett, ohne Stützen; auf dem Wickelbrett mit der vorderen Lage verkleben, ab Rev. 38 oben und unten zusätzlich verschraubt |
| `Wickelrahmen_Stift_unten_1` … `_5`, `Wickelrahmen_Stift_oben_1` … `_5` | PETG oder ASA | ab Rev. 37: Steckstifte zwischen den Lagen, Achtkant Ø 5 × 8 mm, liegend auf einer Fläche drucken, 100 % Füllung, mit Epoxid einsetzen. Alle Druckteile des Rahmens in Drucklage: `Kastenfalle/druck/Wickelrahmen_Druckteile.3mf` (`wickelrahmen_3mf.py`) |
| `Bohrlehre_Wickelrahmen` | PETG | ab Rev. 38, ausgeblendet: Platte 42 × 8 × 7,2 mm mit zwei Zapfen Ø 5 × 4 mm für die Stiftlöcher und einer Führung Ø 3,5 mm, zum Bohren des Schraubenlochs in schon gedruckte vordere Ecken; unten und oben dieselbe (oben um 180° gedreht, ab Rev. 39 liegt die Führung 0,5 mm neben der Mitte). Mit der Oberseite auf das Druckbett, liegt auf Platte 2 der 3MF |
| `Schraube_Wickelrahmen_unten`, `…_oben`, `Mutter_Wickelrahmen_unten`, `…_oben` | Kaufteil (Polyamid) | ab Rev. 38: Senkschraube M3 × 16 DIN 963 (ab Rev. 39 M3 × 12, `sr_schr_l`, Kopf 4,2 mm tief) und Mutter M3 DIN 934, verschrauben die Stöße des Wickelrahmens oben und unten |
| `Wickelrahmen_Abdeckung_links`, `Wickelrahmen_Abdeckung_rechts` | PETG oder ASA | ab Rev. 34: Abdeckstreifen über dem Kanal der Seitenschenkel, 5,4 × 1,2 mm mit Rippe 2,4 × 0,5 im Kanal, links 228, rechts 220,5 mm lang (endet unter den Spulenenden). In das frische Silikon gedrückt. Flach, Außenseite auf dem Bett, ohne Stützen. STL: `Kastenfalle/stl/` (`abdeckstreifen_stl.py`) |
| `REF_LS_A_*`, `REF_LS_B_*` | | Sender bzw. Empfänger der Lichtschranken (5-mm-Bauteil am Ende des Röhrchens in der Abdeckung, ab Rev. 15; davor das Röhrchen selbst): A am Eingang (startet die Videoaufnahme, ab Rev. 13), B am Napf |
| `Bohrlehre_Magnethalter` (ausgeblendet) | PLA | Schraublöcher und Stiftmitte an der Rückseite des Stirnbretts zum Anzeichnen |
| `Gehaeuse_Elektronik` | PETG, besser ASA, hell | ab Rev. 12: vorn auf dem Dach hinter dem Stirnbrett, 90 × 250 × 130 mm, 55 mm über dem Dach (bis Rev. 17: 45 mm). Links Akkufach (NP-F-Akku auf der Akkuplatte), rechts Elektronikfach mit 4 Schraubdomen für Einsätze M3. Löcher für Verschraubungen M12, Druckausgleich, Ablauf. Auf dem Boden stehend drucken |
| `Deckel_Elektronik`, `Klappe_Akkufach` | PETG oder ASA | Deckel mit Taster (Ø 16) und Kippschalter (Ø 6,5). Klappe mit Scharnier vorn: Geöffnet lehnt sie am Stirnbrett, ein Magnet 6 × 3 hält sie zu. Flach drucken |
| `Fuss_Gehaeuse_links`, `Fuss_Gehaeuse_rechts` | PETG oder ASA | ab Rev. 26 auf den vorderen Dachleisten (`fuss_x0` = 20 mm, hinter der Ablauflücke), mit Spax 4 × 45 durch Fuß und Leiste in die Oberholme (statt der vordersten Leistenschraube); bis Rev. 25 mit 4 × 30 durch Dachlöcher. Ab Rev. 23 L-förmig: Die Holme liegen neben dem Gehäuse, ein Arm greift unter den Gehäuseboden, darin je 2 Einsätze M4 |
| `Kamerahaube` | PETG schwarz | unter dem Gehäuse rechts neben dem Magnethalter, hinter dem Stirnbrett, 71 × 70 × 53 mm. Ab Rev. 18 für die Arducam B0423 (Platine 38 × 38 mm, hochkant), die zwei Dachlöcher unter ihr entfallen. Kamerafach mit Spalt für das Flachbandkabel an der linken Wand und Schlitz durch die Kopfplatte, 2 IR-Fächer, Wände bis aufs Dach, geneigte Halteplatten. Auf der Kopfplatte drucken |
| `Scharnierstift` | Edelstahl Ø 3 | Scharnier der Klappe |
| `REF_LS_T_*` | | Sender bzw. Empfänger der Türschranke T, 25 mm hinter dem Stirnbrett, 80 mm hoch (Bohrungen wie A und B) |
| Gruppe `Elektronik`: `REF_Akku_NPF`, `REF_Akkuplatte`, `REF_HAT_SIM7600`, `REF_Pi_Zero`, `REF_Lochraster`, `REF_ESP32_Board`, `REF_Wandler_5V`, `REF_Funkempfaenger`, `REF_LTE_Antenne`, `REF_Taster`, `REF_Kippschalter`, `REF_Kamera`, `REF_IR_LED_*`, `REF_Lesemodul`, `REF_Kabelkanal_*` | | Platzhalter der Schaltung aus [`docs/10`](../docs/10-schaltung.md), nur zur Kontrolle der Lage. Kamera und IR-Strahler sind geneigt. Das Lesemodul sitzt ab Rev. 23 im Elektronikfach, die Zuleitung der Spule kommt durch ein Loch Ø 8 in der Vorderwand |
| `Abdeckung_LS_T_*`, `Abdeckung_LS_A_*`, `Abdeckung_LS_B_*` | PETG schwarz | ab Rev. 15: je Lichtschranke und Seite eine Abdeckung, zugleich das Röhrchen (Lichtkanal `ls_rohr_d`, Fassung für das 5-mm-Bauteil). Strebe zwischen den Lochspalten bis Boden und Oberholm, mit Moosgummi eingeklemmt, Kabelnut zum Kabelkanal. Bei B liegt die Strebe in der Lücke davor, ein Steg verbindet sie. Liegend auf der Wandseite drucken |
| `Bohrlehre_Gehaeuse` (ausgeblendet) | PLA | Lochbild der zwei Schrauben, mit denen das Gehäuse ins Stirnbrett geschraubt wird. Oberkante bündig mit dem Stirnbrett, rechte Kante bündig mit seiner rechten Seite |

**Mechanik bewegen** (*Ändern → Parameter*):

- `tuer_unten` = `anschlag_z` schließt die Tür (sie steht dann auf dem Dämpfer im Anschlag, ab Rev. 25), `tuer_offen_unten` spannt sie wieder.
- Hintere Tür öffnen: `tuer_hinten_unten` = `tuer_offen_unten` und `steck_z` = `steck_offen_z` (Bolzen halten die Tür offen). Zu: `anschlag_z` und `stift_z`.
- `riegel_zug` = `riegel_hub` zieht den Stift zurück (Magnet bestromt).

Alle Maße sind Parameter und bauen das Modell live um. Die Türhöhe wird so berechnet, dass die geschlossene Tür `sperr_spalt` unter dem Stift endet. Ausnahmen: Lüftungs- und Schraublöcher, die geneigte Kamera mit ihren Halteplatten, die Schrauben unter den Füßen und die Stöße der Führungsschienen werden beim Skriptlauf gesetzt, nach Änderungen das Skript neu ausführen.

**Prüfen ohne Fusion** (ab Rev. 12): `python3 Kastenfalle/pruefen.py` baut das Modell ohne Fusion nach und meldet Überschneidungen zwischen den Teilen der Elektronik, den Führungsschienen, dem Wickelrahmen der Napfspule, den Abdeckungen der Lichtschranken und allen anderen Teilen. Ab Rev. 28 prüft es außerdem, dass der Wickelraum der Napfspule frei liegt (bis Rev. 27: die Wicklung der Eingangsspule in den Nuten), ab Rev. 30, dass Seitenwände und Dach von hinten und die Oberholme von oben an ihren Platz kommen, wenn der Wickelrahmen schon in der Bodennut steht (`einsetzen()`; Rev. 29: Aufschieben des Rahmens von hinten). Dazu die Klappe beim Öffnen, den Bauraum des A1, verdrehte Bereiche (groß vor klein, daran scheitert Fusion) und die Berichte zu Napfspule, Elektronik, Führungen und Lichtschranken. Ab Rev. 35 misst es auch die Klebeflächen zwischen den Lagen des Wickelrahmens (ca. 1 min, nur Python), ab Rev. 37 Hinterschnitt der Schwalbenschwänze und Sitz der Steckstifte (`steckverbindungen()`), ab Rev. 38 die Verschraubung der Stöße oben und unten mit Bohrlehre (`verschraubung()`, ab Rev. 39 mit Wänden an Bohrung, Senkung und Kanal und der Lehre oben um 180° gedreht). Ausgeblendete Teile (Bohrlehren) zählen bei den Überschneidungen nicht mit. Die Steifigkeit des Rahmens rechnet `python3 ../sim/wickelrahmen.py` (Balkenmodell, ab Rev. 36). Nach jeder Änderung am Skript laufen lassen.

**Elektronik auf dem Dach** (ab Rev. 12, [`docs/07`](../docs/07-kastenfalle.md#elektronik-auf-dem-dach-rev-12)): Kein Teil liegt auf einem Lüftungsloch, der Bericht zählt nach. Unter der Kamerahaube entfallen ab Rev. 18 zwei Dachlöcher: `dachloecher()` liefert das Raster ohne sie, für Modell, Bericht und Zuschnitt. Die Füße stehen ab Rev. 26 auf den Dachleisten, durch das Polycarbonat geht keine Schraube. Neu im Polycarbonat sind nur die Bohrungen der Türschranke T in den Seitenwänden.

**Lüftung:** `lueft_d` = 10 mm (Vorgabe: höchstens 30 mm, der Bericht warnt darüber). Die Löcher liegen in Reihen im Abstand `lueft_raster` (längs) und `lueft_raster_quer` (Dach, quer) und halten `lueft_rand` Abstand zu den Oberholmen. Die obere Reihe der Seitenwände rückt bei größeren Löchern automatisch nach unten.

**Nuten** (ab Rev. 5): `nut_t` (Tiefe), `nut_spiel` (Nutbreite = Plattendicke + Spiel; ab Rev. 24 2 mm, die Seitenwände sitzen mit je 1 mm Spiel nicht fest, ein weiches Dichtband `sw_band` füllt den Spalt; ab Rev. 26 ebenso das Dach: Nut aus Oberholm und Falz der Dachleiste, `dl_ueber` = 15 mm Eingriff, `dach_nut_z1` = Oberkante der Nut, `hinweise_dach()` im Bericht), `nut_luft` (Luft am Nutgrund für die Wärmedehnung). Ab Rev. 23 bestimmte die Eingangsspule die Außenbreite (`es_rand` Holz außen neben der Spulennut), ab Rev. 28 hält `holz_ueber` = 31 mm sie bei 400 mm. Der Validierungsbericht nennt Nutmaße, Überstand, Stege zwischen den Nuten und die Dehnung bei 40 K. Die Lichtschranken-Abdeckungen sitzen auf dem Polycarbonat (`pg_aussen`).

**Annahmen, vor dem Bau prüfen:**

- `mag_l`, `mag_b`, `mag_h`, `riegel_hub`: Der Hubmagnet ist noch nicht gewählt, die Werte sind Platzhalter. Nötig sind mindestens `riegel_hub_min` = 7 mm Hub (steht im Validierungsbericht). Die Riegelachse `stift_z` ergibt sich aus Dach, Halterboden und Magnethöhe, die Tür wird so hoch, dass sie geschlossen `sperr_spalt` darunter endet.
- `span_d` = 19 mm, `pg_d` = 4 mm: an die tatsächlich gekauften Platten anpassen.
- `napf_d` = 120 mm: an den echten Napf anpassen.
- `napf_abst` = 70 mm: Napfmitte vor dem Heckbrett. `ns_x` = 575 mm: Ebene der Napfspule (zwischen den Lüftungsspalten 550 und 600, `sim/napfspule.py`: 525–625 lesen alle gleich gut). `ns_t`, `ns_w` = 3 mm: Wickelraum, `ns_abst` = 2 mm Kasten bis Wicklung. `NS_WINDUNGEN` = 21, `NS_DRAHT_MM` = 0,4: Startwerte, nach dem Wickeln mit dem LCR-Meter abgleichen (Testplan Schritt 23). `holz_ueber` = 31 mm hält die Außenbreite bei 400 mm (bis Rev. 27 `es_rand`).
- `mod_l`, `mod_b`, `mod_h`, `mod_y`: Lesemodul im Elektronikfach, Typ des Readers noch offen (mit der Steuerplatine liest die Platine selbst).
- `ls_a_x` = 175 mm (A), `ls_abst` = 100 mm vor dem Heckbrett (B): Bohrungen Ø 9 für M8-Fassungen (`ls_loch`). Lässt das Polycarbonat 940 nm gut durch (Kamera-Test), können die Bohrungen entfallen.
- `fuehr_wand_h` = 3 mm, `fuehr_wand_v` = 4 mm, `fuehr_ueberlapp` = 12 mm: Führungsschiene. Für ein Alu-U-Profil die Wandstärken und den Schlitz an das Profil anpassen. `fuehr_stoss_rand` = 5 mm: So viel Material bleibt mindestens zwischen dem Stoß zweier Abschnitte und dem nächsten Loch (ab Rev. 17, mit den Standardmaßen 7,25 mm).
- `spalt_unten` = 25 mm: So viel bleibt unter der geschlossenen Tür mindestens frei, auch wenn der Dämpfer beim Aufprall ganz zusammengedrückt ist. Nicht kleiner machen, sonst wird der Schwanz eingeklemmt (`sim/schwanz.py`). Ab Rev. 25 liegt im Schlitz ein Dämpfer `daempf_d` = 2 mm (`Daempfer_*`, Moosgummi), der Schlitz endet bei `schlitz_unten` = `spalt_unten` − `daempf_min`, die Tür steht zu auf `anschlag_z` = 26,5 mm. Riegelstift und Magnethalter liegen um `daempf_hub` höher, die Tür bleibt gleich hoch. Ab Rev. 26 hängt der Magnethalter an der Oberkante der Dachnut (`halter_z0` = `dach_nut_z1` + `halter_luft` 0,5 mm), gleiche Lage wie in Rev. 25.
- `steck_d` = 5 mm, `steck_tief` = 8 mm: Steckbolzen der hinteren Tür, `steck_y` und `steck_offen_z` folgen daraus. Der Bericht prüft den Abstand zur Türecke und zu den Schrauben.
- `spax_l` = 25 mm, `spax_l_leiste` = 35 mm: Spax 4 mm für Führungsschienen und Dachleisten (ab Rev. 26 statt `spax_l_dach` und `pg_loch`, das Dach hat keine Schrauben mehr). Durch die 19-mm-Leiste 16 mm in den Oberholm, der Holm ist nur 19 mm dick. Die Leistenschrauben liegen bei `dl_schraube_y` mitten im Holz neben dem Falz. Der Bericht rechnet Einschraubtiefe und Rest bis zur Unterseite nach. `schraub_abst` = 150 mm ist der größte Abstand, `schraub_rand` = 30 mm der Abstand vom Ende.
- **Elektronik (Rev. 12), alles Platzhalter:** `platte_*` (Akkuplatte 58 × 75 × 18), `akku_*` (NP-F, Platz bis NP-F970), `hat_*`, `pi_*`, `esp_*` (NULA DeepSleep, Maße geschätzt), `wandler_*`, `funk_*`, `lte_*`, `taster_*`, `kipp_*`, `mod_*` und `mod_bolzen` (Lesemodul im Elektronikfach, ab Rev. 23), `fuss_unter`, `fuss_arm` (Arm der L-förmigen Füße). Erst die Teile kaufen und messen, dann drucken.
- `geh_luft` = 55 mm: Luft zwischen Dach und Gehäuseboden. Darunter liegen Magnethalter (30 mm Luft) und Kamerahaube, die Kamera braucht die Höhe (Rev. 18). `geh_l` = 90 mm endet vor der zweiten Lochspalte im Dach.
- `kam_neigung` = 45°, `kam_ox` = 41 mm: Neigung und Lage der Kamera. Der Bericht rechnet aus, bis zu welchem Winkel sie durch das Dach sieht (Haubenwand), ob der Kopf einer Katze am Napf und Lichtschranke A im Bild sind und wie breit das Bild quer an A ist. Lage beim Skriptlauf fest. `KAMERA_BILDFELD` und `KAMERA_QUER` oben im Skript sind das Bildfeld längs und quer (B0423 hochkant: 80° × 45°, ungeprüft).
- **Kamera (Rev. 18), Platzhalter bis zur Messung:** `kam_pl`, `kam_pb`, `kam_pd` (Platine 38 × 38 × 3), `kam_fb`, `kam_fh` (Block des IR-Sperrfilters 30 mm, bis 11 mm über der Platinenrückseite), `kam_ob`, `kam_oh` (Objektiv 15 mm, Gesamthöhe 27 mm). `kam_fach` = 42 mm mit `kam_kabel` = 2 mm Spalt für das Flachbandkabel, `ir_fach` = 10 mm für die IR-Strahler (`ir_l` × `ir_b` × `ir_d` = 14 × 8 × 10,5, zwei 5-mm-LEDs). `kam_x1` = 72 mm: Bis dorthin reicht die Haube, die Dachlöcher darunter entfallen.
- **Abdeckungen der Lichtschranken (Rev. 15):** `ls_rohr_l` = 30 mm ist das Röhrchen bis zum Ende des Bauteils, `ls_rohr_d` = 5 mm jetzt der Lichtkanal (bis Rev. 14 der Außen-Ø des Röhrchens, 12 mm). `ls_bauteil_d`, `ls_bauteil_l` für die 5-mm-LED bzw. den Fototransistor, `lsh_*` für Gehäuse, Strebe und Kabelnut, `sh_spalt` und `sh_klemm` (bis Rev. 22 bei der Seitenhaube) für die Luft zur Wand und das Moosgummi. Die Strebe sucht sich beim Skriptlauf eine Lücke zwischen den Lochspalten, der Bericht zählt zugedeckte Löcher.
- `ls_t_x` = 25 mm, `ls_t_z` = 80 mm: Türschranke T, laut [`docs/10`](../docs/10-schaltung.md#lichtschranken) 3–5 cm hinter der geschlossenen Tür und 5–10 cm hoch.
