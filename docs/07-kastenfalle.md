# 07 – Eigene Kastenfalle: Gerüst und Auslösemechanik

**Stand 31.10.2026: erste Planung, Rev. 2 des Modells (Dach aus Polycarbonat).** CAD-Modell: [`cad/Kastenfalle`](../cad/README.md#kastenfalle). Noch nichts gebaut oder gemessen.

Die Falle des Vereins ([01](01-falle-bestand.md)) bleibt unverändert. Hier wird eine **eigene Kastenfalle** geplant.

## Vorgaben

- Innenraum **750 × 250 × 250 mm** (L × B × H)
- Gerüst aus **Spanplatte**, selbst gesägt
- **Dach und Seitenwände aus Polycarbonat** (Zuschnitt bestellen), sie verbinden das Gerüst
- **Kleine Lüftungslöcher in den Polycarbonatteilen**, höchstens Ø 30 mm
- Auslösung mit einem **Elektromagneten**

## Aufbau

```
 Seitenansicht, Tür links

        Hubmagnet + Halter
              │     Tür, gespannt: hängt am Stift
              │     │ Stirnbrett: reicht über das Dach und führt die Tür
              ▼     ▼ ▼
         ┌────┐┌┐   ║ ┃
         │    ├┼┼───╫─┨ ← Riegelstift
         └────┘└┘   ║ ┃
                    ║ ┣━━━━━━━━━━━━ Dach (Polycarbonat, gelocht) ━━━━━━━━━┓
                      ┃▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀ Dachleisten ▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀┃
                     Seitenwände aus Polycarbonat, gelocht               ┃ Rück-
          Öffnung 190 × 220                                              ┃ wand
                                                       Ring   Napf       ┃
                    Schwelle                            ◯     ▄▄▄        ┃
                    ▌ ━━━━━━━━━━━━━━━━ Boden (Spanplatte) ━━━━━━━━━━━━━━━┛
```

**Gerüst aus Spanplatte:** Boden, Stirnbrett und Rückwand, dazu zwei **Dachleisten** (750 × 30 × 19 mm) oben innen in den Ecken. Die Leisten verbinden Stirnbrett und Rückwand oben und geben Dach und Seitenwänden etwas zum Verschrauben.

**Polycarbonat:** Die Seitenwände sitzen außen und decken die Plattenkanten ab, dort werden sie verschraubt (Boden, Stirnbrett, Rückwand, Dachleisten). Das Dach liegt auf Seitenwänden, Dachleisten und Rückwand und wird von oben in die Leisten und die Rückwand geschraubt. So zeigen keine Schraubenspitzen in den Innenraum.

**Dachleisten befestigen:** von hinten durch die Rückwand, vorn durch das Stirnbrett. Vorn je eine Schraube bei 117 mm neben der Mitte und ca. 237 mm Höhe, also unter der Distanzleiste und etwas unterhalb der Schrauben des Magnethalters. Weiter innen als 109 mm läuft die Tür. Diese Schrauben vor der Türführung setzen und den Senkkopf bündig versenken.

## Verschraubung mit Spax

Alle Polycarbonatteile werden mit **Spax 4 mm** in die Kanten des Gerüsts geschraubt, jeweils mittig in die 19-mm-Platte. Die Löcher im Polycarbonat sind **Ø 7 mm**. So bleiben je Seite 1,5 mm Luft, die Seitenwand dehnt sich bei 40 K Erwärmung um ca. 1 mm je Ende. Im CAD-Modell ab Rev. 4 sind alle Löcher gebohrt, der Validierungsbericht prüft Einschraubtiefe, Kreuzungen und Abstände.

| Wo | Stück | Spax | Einschraubtiefe | Spitze bleibt vor der Innenseite |
|---|---|---|---|---|
| Seitenwände in Boden, Stirnbrett, Rückwand und Dachleisten | 36 | 4 × 25 | 21 mm in die Kante | ≥ 9 mm (Dachleiste, Stirnbrett neben der Öffnung) |
| Dach in die Dachleisten | 10 | **4 × 20** | 16 mm | 3 mm (Leiste nur 19 mm dick) |
| Dach hinten in die Rückwandkante | 3 | 4 × 25 | 21 mm | – |
| Deckleisten durch die Distanzleisten ins Stirnbrett | 10 | 4 × 25 | 16 mm | 3 mm |
| Deckleisten unten und Schwelle in die Bodenkante | 5 | 4 × 25 | 21 mm | – |

Einkauf: **54 × Spax 4 × 25, 10 × Spax 4 × 20, 64 Karosseriescheiben 4,3 × 15**, jeweils ein paar mehr. Dazu kommen die Schrauben für Magnethalter und Dachleisten (siehe oben).

- **Halbrund- oder Linsenkopf mit Karosseriescheibe.** Keinen Senkkopf direkt auf das Polycarbonat und die Löcher nicht ansenken: Der Kegel drückt die Platte auseinander, sie kann bei Wärme reißen.
- **Nicht zu fest anziehen.** Die Platte soll sich unter der Scheibe noch bewegen können.
- Die Lochmitte liegt nur 9,5 mm von der Plattenkante (halbe Spanplatte). Löcher sauber bohren und entgraten, dann reicht das für Polycarbonat.
- In Antennennähe sind die Schrauben mindestens 60 mm entfernt. Nach dem Anbau die Antennen abstimmen ([08](08-erkennung-und-chippruefung.md)).

### Bohrplan

Maße in mm, Lochmitte. Die Muster der Seitenwände und des Daches sind vorn und hinten symmetrisch, nur die Lichtschranken- und Lüftungslöcher legen fest, wo vorn ist.

| Teil | Reihe | geht in | ab Vorderkante (Tür) | ab Unterkante |
|---|---|---|---|---|
| Seitenwand (2 ×, 788 × 269) | unten | Bodenkante | 49, 187, 325, 463, 601, 739 | 9,5 |
| | oben | Dachleiste | 79, 205, 331, 457, 583, 709 | 259,5 (9,5 unter der Oberkante) |
| | vorn | Stirnbrettkante | 9,5 | 49, 134,5, 220 |
| | hinten | Rückwandkante | 778,5 (9,5 vor der Hinterkante) | 49, 134,5, 220 |

| Teil | Reihe | geht in | ab Vorderkante | ab Mittellinie (quer) |
|---|---|---|---|---|
| Dach (769 × 258) | links und rechts | Dachleisten | 123, 249, 375, 501, 627 | je 110 (19 vom Rand) |
| | hinten | Rückwandkante | 759,5 (9,5 vor der Hinterkante) | 0 und je 65 |

| Teil | Löcher | ab Unterkante | quer |
|---|---|---|---|
| Deckleiste (2 ×, 509 × 34) | Ø 7 | 9,5 (Bodenkante), 92, 177, 309, 394, 479 | 12 von der Außenkante |
| Distanzleiste (2 ×, 490 × 20) | Ø 4,5 | 73, 158, 290, 375, 460 | 12 von der Außenkante |
| Schwelle (190 × 31) | Ø 7 | 9,5 | Mitte und je 65 daneben |

Dazu kommt in Deckleiste und Distanzleiste das Loch Ø 4,5 für den Magnethalter (245 mm über dem Boden, in der Deckleiste also 264 ab Unterkante). Bei 220–265 mm Höhe sitzt keine Führungsschraube: Dort liegen Magnethalter und die Stirnschrauben der Dachleisten.

**Vorgehen:**

1. Löcher ins Polycarbonat bohren (Stufenbohrer, langsam, Platte unterlegen) und beidseitig entgraten.
2. Erst die Dachleisten an Stirnbrett und Rückwand schrauben, dann die Seitenwände, das Dach, die Distanz- und Deckleisten und die Schwelle.
3. Jedes Teil ausrichten und mit Zwingen halten. Durch jedes Loch **mittig Ø 2,5 mm** ins Holz vorbohren. Kanten von Spanplatte reißen ohne Vorbohrung leicht aus, und mittig bleibt die Luft zum Dehnen in alle Richtungen.
4. Spax mit Karosseriescheibe eindrehen, nur handfest.

**Tür (Fallschieber):** Sie läuft vor dem Stirnbrett in einem Schlitz. Den Schlitz bilden je Seite eine Distanzleiste (5 mm) und eine Deckleiste (4 mm). Unten steht die Tür auf dem Boden, davor liegt eine 12 mm hohe Schwelle, damit die Katze die Tür unten nicht nach außen drücken kann.

## Auslösemechanik: Riegel am Hubmagneten

```
  gespannt                                   zu und verriegelt

  Magnet  Halter     Tür  Stirnbrett          Magnet  Halter     Tür  Stirnbrett
  ┌────┐   ┌─┐        ║    ┃                  ┌────┐   ┌─┐             ┃
  │    ├───┼─┼────────╫────┨ ← Stift im       │    ├───┼─┼─────────────┨ ← Stift 2,5 mm
  └────┘   └─┘        ║    ┃   Sackloch       └────┘   └─┘        ║    ┃   über der Tür
                      ║    ┃                                      ║    ┃
          Tür hängt am Stift, Öffnung frei            Tür unten, lässt sich nicht hochschieben
```

1. **Gespannt:** Ein Stahlstift (Ø 5 mm) steckt durch ein Loch nahe der Türunterkante und greift 4 mm in ein Sackloch im Stirnbrett. Er trägt die Tür an zwei Stellen.
2. **Auslösen:** Der Hubmagnet zieht den Stift um mindestens 9,5 mm zurück, die Tür fällt 230 mm (frei ca. 0,22 s).
3. **Verriegelt:** Der Magnet wird stromlos, seine Feder schiebt den Stift wieder vor. Weil die Tür so hoch ist, dass ihre Oberkante 2,5 mm unter dem Stift liegt, sitzt der Stift jetzt über der Tür. Die Katze kann die Tür nicht hochschieben. Das ist die Aushebelsicherung, ohne weiteres Teil.

**Strom fließt nur beim Auslösen** (mindestens 0,5 s, damit der Stift erst zurückkommt, wenn die Tür unten ist). Fällt der Akku aus, bleibt die Tür offen.

**Hubmagnet (Kaufteil, noch offen):**

- Typ **Zugmagnet mit Rückstellfeder** (stromlos ausgefahren)
- Hub **≥ 9,5 mm**. Bei weniger Hub den Wert `riegel_eintauch` (Tiefe des Sacklochs) verkleinern, aber nicht unter 2–3 mm.
- **Kraft am Hubanfang** (voller Hub, dort ist ein Zugmagnet am schwächsten) laut Kennlinie **≥ ca. 3 N**: Federkraft plus Reibung des Stifts unter der ca. 250 g schweren Tür. Annahme, ungeprüft.
- **Spannung** passend zur Versorgung wählen. Am 2S-Akku des Chip-Lesers (6,0–8,4 V) bringt ein 12-V-Magnet nur einen Teil seiner Kraft, besser ein 6-V-Typ.
- Wie Stift und Anker verbunden werden, hängt vom gewählten Magneten ab (Gewinde im Anker, Klemmhülse, oder der Anker ist selbst der Stift).

**Warum kein Haftmagnet?** Ein Haftmagnet, der die Tür offen hält, braucht dauernd Strom und lässt die Tür bei leerem Akku zufallen. Dann sitzt eventuell eine Katze in der Falle, ohne dass jemand Bescheid weiß.

## Zuschnittliste (Standardparameter)

Die Maße folgen den Parametern im Fusion-Skript. Ändert sich etwas, steht die neue Liste im Validierungsbericht (Körper mit Abmessungen).

| Teil | Stück | Maß in mm | Material | Bearbeitung |
|---|---|---|---|---|
| Boden | 1 | 793 × 250 | Spanplatte 19 | ragt 24 mm vor das Stirnbrett, die Tür steht darauf |
| Stirnbrett | 1 | 490 hoch × 250 | Spanplatte 19 | Ausschnitt 190 × 220 unten mittig, Sackloch Ø 5,5 × 5 tief in 245 mm Höhe |
| Rückwand | 1 | 250 × 250 | Spanplatte 19 | ohne Löcher |
| Dachleiste | 2 | 750 × 30 | Spanplatte 19 | oben innen in den Ecken, Kantholz 30 × 20 geht auch |
| Dach | 1 | 769 × 258 | Polycarbonat 4 | 70 Lüftungslöcher Ø 10 (5 Reihen, Raster 50 × 40), 13 Schraublöcher Ø 7 |
| Seitenwand | 2 | 788 × 269 | Polycarbonat 4 | je 28 Lüftungslöcher Ø 10 (2 Reihen), Lichtschranken A und B je Ø 8,5, 18 Schraublöcher Ø 7 |
| Tür | 1 | 214 breit × 240 hoch | Polycarbonat 4 | Loch Ø 6 mittig, 15 mm über der Unterkante |
| Deckleiste | 2 | 509 × 34 | Polycarbonat 4 | je 6 Schraublöcher Ø 7, Magnethalter Ø 4,5 |
| Schwelle | 1 | 190 × 31 | Polycarbonat 4 | 3 Schraublöcher Ø 7 |
| Distanzleiste | 2 | 490 × 20 × 5 | PETG-Druck (je 2 Stück) oder 5-mm-Platte | je 5 Schraublöcher Ø 4,5, Magnethalter Ø 4,5 |
| Magnethalter | 1 | 250 × 30 × 10 | PETG-Druck, flach | Stiftführung Ø 5,2, Schraublöcher Ø 4,5 |

**Außenmaße** ca. 837 × 258 × 509 mm (mit Magnet und Führung). **Gewicht** ca. 8,4 kg, davon ca. 4,8 kg Spanplatte und 3,4 kg Polycarbonat. Mit 16-mm-Platte ca. 0,7 kg weniger, dann halten Schrauben in der Plattenkante aber schlechter.

## Getroffene Annahmen, bitte bestätigen oder ändern

| Annahme | Grund | Alternative |
|---|---|---|
| **Öffnung 190 × 220 mm** statt voller Querschnitt | Neben der Öffnung brauchen Türüberdeckung, Führung und Schrauben je ca. 30 mm. Die Schrauben liegen bei ±117 mm, je 8 mm vom Türschlitz und von der Stirnbrettkante. | Stirnbrett breiter als der Kasten, dann ist eine breitere Öffnung möglich |
| **Spanplatte 19 mm** | Schrauben in der Plattenkante halten besser | 16 mm, leichter |
| **Lüftungslöcher Ø 10 mm** (Vorgabe: höchstens 30) | Bei ca. 10 mm passt keine Pfote durch. Zwischen etwa 15 und 30 mm kann eine Jungtierpfote durchrutschen und beim Zurückziehen hängen bleiben. Lieber mehr kleine Löcher. | Parameter `lueft_d`, Abstand `lueft_raster`, `lueft_raster_quer` |
| Stift **Ø 5 mm**, Sperrspalt **2,5 mm** | | Parameter `stift_d`, `sperr_spalt` |

## Tierschutz und Bau

- **Lüftung:** 126 Löcher Ø 10 mm, nur im Polycarbonat: je Seitenwand eine Reihe unten und eine knapp unter den Dachleisten, im Dach fünf Reihen. Zusammen ca. 99 cm² offen. Warme Luft zieht durchs Dach ab, frische kommt unten durch die Seiten nach. Die Rückwand bleibt geschlossen, Bohrungen in Spanplatte nehmen Nässe auf.
- **Sonne:** Mit durchsichtigem Dach heizt sich der Kasten in der Sonne schnell auf. Die Falle immer in den Schatten stellen und abdecken, das beruhigt die Katze auch. Die Abdeckung locker auflegen, sie darf die Dachlöcher nicht dicht verschließen.
- **UV-geschütztes Polycarbonat** bestellen (UV-Schutzschicht nach außen). Ohne Schutz vergilbt es im Freien und wird spröde.
- **Schwanz:** Die Lichtschranke liegt 650 mm hinter der Tür. Eine Katze misst ohne Schwanz ca. 45–50 cm, der Schwanz ca. 25–30 cm. Ausgestreckt kann er also unter der Tür liegen. Deshalb an die Türunterkante einen weichen **Kantenschutz** (Gummi-U-Profil) und die Lichtschranke möglichst weit hinten lassen.
- **Kanten:** Alle Polycarbonatkanten entgraten, die Türunterkante runden.
- **Schrauben:** Schrauben nur von außen in die Plattenkanten setzen, sie dürfen nirgends in den Innenraum oder in den Türschlitz ragen. Senkköpfe im Bereich der Tür bündig versenken.
- **Polycarbonat dehnt sich** bei Wärme (ca. 2 mm auf 788 mm bei 40 K). Löcher Ø 7 für Spax 4 mm, mit Karosseriescheiben und nicht zu fest anziehen (siehe [Verschraubung](#verschraubung-mit-spax)).
- **Lüftungslöcher** mit einem scharfen Bohrer (Kunststoff- oder Stufenbohrer) bohren, langsam, Platte unterlegen. Beide Seiten entgraten, damit sich keine Kralle an einem Grat verfängt.
- **Nässe und Urin:** Spanplatte quillt. Beschichtete (melaminharzbeschichtete) Platte verwenden oder alles lackieren, die Schnittkanten besonders gut versiegeln. Auf den Boden eine herausnehmbare Unterlage legen. Langfristig wäre Siebdruckplatte robuster.
- **Tür auf Maß bohren:** Das Riegelloch in der Tür und das Sackloch im Stirnbrett erst nach dem Einbau bohren, und zwar **durch die Stiftführung des Magnethalters**. Die Tür dafür in der gespannten Stellung unterlegen (Unterkante 230 mm über dem Boden). So fluchten alle drei Bohrungen.

## Chip-Leser in dieser Falle

**Neu (31.10.2026): Die Antennen sollen außen sitzen,** der Ring im Innenraum entfällt damit. Konzept mit Simulation, Lichtschranken und Auslösung in [08](08-erkennung-und-chippruefung.md). Im CAD-Modell (ab Rev. 3) sitzen Dach- und Seitenantenne sowie die Lichtschranken A und B als Platzhalter außen, Ring und Rahmenspule sind ausgeblendet. Die Punkte unten gelten für den Ring und bleiben als Vergleich stehen.

- **Kein Stahlgitter:** Die Simulation ([05](05-antenne.md)) rechnet mit Gitterdämpfung k = 0,5–1. Hier gibt es kein Gitter, der Ring um den Napf hat also eher mehr Reserve. Prüfen per Messung (Testplan [06](06-testplan.md)).
- **Ring passt:** Innen Ø 190 mm, außen ca. 214 mm. Seitlich bleiben je 18 mm, oben 31 mm Luft. Die Dachleisten stören nicht, der Ring ist dort, wo sie beginnen (95 mm von der Mitte), nur 161 mm hoch. Ringebene 75 mm vor der Napfmitte, dazwischen 7,5 mm Luft zum Napf.
- **Napf aus Kunststoff oder Keramik**, kein Edelstahl, der verstimmt die Antenne.
- **Magnet und Stift** (Stahl) sitzen 60 cm vom Ring entfernt an der Tür, das stört nicht.
- **Lichtschranke** 650 mm hinter dem Stirnbrett in 100 mm Höhe. Sie liegt gut 3 cm hinter dem Ring und über dem Napf, wird also nicht verdeckt.

## Offene Punkte

1. Annahmen oben bestätigen (Öffnung, Plattenstärke, Lochgröße).
2. **Hubmagnet auswählen** (Spannung, Hub, Kraftkennlinie), dann `mag_*` und `riegel_hub` im Skript anpassen und den Magnethalter passend zum Lochbild machen.
3. **Wer löst aus?** Funk, Lichtschranke oder der ESP32 des Chip-Lesers. Weil die Falle neu ist, kann der ESP32 den Magneten direkt schalten (MOSFET mit Freilaufdiode), ein Optokoppler wie bei der Vereinsfalle ist dann nicht nötig. Damit wäre auch „Lesen vor dem Auslösen“ möglich. Das entscheidet der Verein ([04](04-hardware-konzept.md)).
4. **Entnahme der Katze:** Bisher nur über die Fronttür (Transportbox davorhalten, Riegel ziehen, Tür heben). Eventuell eine zweite Schiebetür in der Rückwand vorsehen.
5. Griff zum Anheben der Tür. **Akku und Elektronik:** in ein eigenes Gehäuse, das auf dem Dach in die Dachleisten geschraubt wird oder außen an der Rückwand sitzt. Die Dachlöcher dürfen dabei nicht zugedeckt werden.
6. **Funktionstest** nach dem Bau: Tür 20-mal auslösen, jedes Mal prüfen, ob der Stift über der Tür einrastet. Mit einem Gegenstand von innen gegen die Tür drücken und hebeln.
